"""Record and measure the loop join of every looping track, as the game itself plays it (silent).

    python tools/audio/joins.py <scratch folder>     needs about 650 MB there for a moment; removes it afterwards

Writes audio/listen/<name>.ogg: the last 20 s, the jump, and 20 s after it, so a join can be judged by ear in any player.
The music comes round again at 0:15; the game jumps back inside the file at 0:20. Godot ignores the folder (.gdignore).
"""
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import imageio_ffmpeg
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SR = 44100
out = ROOT / 'audio' / 'listen'


def one(f):
    x = np.fromfile(f, np.float32).reshape(-1, 2)[:SR * 40].astype(float)
    c = np.abs(np.diff(x, 2, axis=0)).max(1)
    j = 20 * SR
    near = c[j - SR * 60 // 1000:j + SR * 60 // 1000].max()
    c[j - SR // 10:j + SR // 10] = 0
    click = near / c.max()
    w = int(SR * .4)
    s = np.cumsum((x ** 2).sum(1))
    e = ((s[w:] - s[:-w]) / w)[::SR // 20]
    t = np.arange(len(e)) / 20 + .2
    db = 10 * np.log10(e + 1e-12)
    turn = (t > 13) & (t < 22)
    dip = db[turn].min() - db[~turn].min()
    med = db[turn].min() - np.median(db)
    line = (f'{f.stem:14} click {click:5.2f}  dip {dip:6.1f}  under usual {med:6.1f}' + ('  !!' if click > 1 or dip < -3 else ''))
    r = np.minimum(1, np.minimum(np.arange(len(x)) / SR / .5, np.arange(len(x))[::-1] / SR / 2.5))[:, None]
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-ar', '32000',
                    '-c:a', 'libvorbis', '-b:a', '112k', str(out / f'{f.stem}.ogg')], input=(x * r).astype(np.float32).tobytes(), check=True)
    f.unlink()
    return line


if __name__ == '__main__':
    tmp = Path(sys.argv[1]).resolve()
    tmp.mkdir(parents=True, exist_ok=True)
    if '--keep' not in sys.argv:
        subprocess.run([sys.executable, 'tools/g.py', '--headless', '--time', '300', '-s', 'res://tools/audio/joins.gd', '--', tmp.as_posix()],
                       cwd=ROOT, check=True, capture_output=True)
    print('click: sharpest corner within 60 ms of the jump, against the sharpest elsewhere (over 1 = suspicious)')
    print('dip: quietest 0.4 s near the turn (0:13 to 0:22), against the quietest elsewhere, dB (below 0 = a hole)')
    with Pool(6) as pool:
        for line in pool.imap(one, sorted(tmp.glob('*.raw'))):
            print(line, flush=True)
