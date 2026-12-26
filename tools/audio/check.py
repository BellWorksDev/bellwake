"""Measure the finished files (decoded from disk, never played).

    python tools/audio/check.py            music + effects summary, problems flagged with !!
    python tools/audio/check.py bellfield  only these names
"""
import json
import subprocess
import sys
import wave
from multiprocessing import Pool
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from scipy.signal import resample_poly

from synth import lufs

ROOT = Path(__file__).resolve().parents[2] / 'audio'
SR = 32000


def decode(path):
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', str(path), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)


def bands(m, sr, edges=(0, 200, 800, 3000, 8000)):
    n = 4096
    k = max(1, len(m) // n)
    f = np.pad(m, (0, max(0, n * k - len(m))))[:n * k].reshape(k, n) * np.hanning(n)
    p = (np.abs(np.fft.rfft(f)) ** 2).mean(0) + 1e-20
    hz = np.fft.rfftfreq(n, 1 / sr)
    e = list(edges) + [sr]
    return [10 * np.log10(p[(hz >= a) & (hz < b)].sum() / p.sum() + 1e-12) for a, b in zip(e, e[1:])], (hz * p).sum() / p.sum()


def music(job):
    name, info = job
    x = decode(ROOT / 'music' / f'{name}.ogg')
    bad = []
    peak = np.abs(x).max()
    if peak >= .999:
        bad.append(f'clips {np.sum(np.abs(x) >= .999)}')
    loud = lufs(x, SR)
    m = x.mean(1)
    w = SR // 4
    r = np.sqrt((m[:len(m) // w * w].reshape(-1, w) ** 2).mean(1) + 1e-12)
    body = r if info['loop'] else r[:int(len(r) * .6)]
    quiet = 20 * np.log10(body.min() / np.median(body))
    if quiet < -26:
        bad.append(f'gap {quiet:.0f} dB at {body.argmin() / 4:.1f}s')
    if abs(len(x) / SR - info['length']) > .02:
        bad.append(f"length {len(x) / SR:.2f} vs {info['length']}")
    seam = ''
    if info['loop']:
        ls = round(info['loop_start'] * SR)
        a, b = m[-SR:], m[ls - SR:ls]
        seam = np.corrcoef(a, b)[0, 1]
        step = np.abs(m[ls] - m[-1])
        typ = np.percentile(np.abs(np.diff(np.r_[m[-800:], m[ls:ls + 800]])), 99) + 1e-4
        if seam < .97 or step > 2.5 * typ:
            bad.append(f'seam corr {seam:.3f} step {step / typ:.1f}x')
        seam = f'{seam:.3f}'
    b, c = bands(m, SR)
    if c < 420:
        bad.append('dull')
    if c > 2600 or b[3] > -7:
        bad.append('harsh')
    side = np.sqrt(((x[:, 0] - x[:, 1]) ** 2).mean() / ((x[:, 0] + x[:, 1]) ** 2).mean())
    return f"{name:12s}{len(x) / SR:6.1f}s {loud:6.1f} LUFS pk {peak:.2f} quiet {quiet:4.0f} seam {seam:5s} side {side:.2f} cen {c:5.0f}  " + ' '.join(f'{v:4.0f}' for v in b) + ('  !! ' + ', '.join(bad) if bad else '')


def feat(x, sr):
    """A small time-by-frequency picture used to see whether two effects are too alike."""
    x = x / (np.sqrt((x ** 2).mean()) + 1e-9)
    n = 512
    k = 12
    out = []
    edges = np.geomspace(90, 10500, 25)
    for i in range(k):                                  # first 0.36 s in 30 ms steps
        s = x[int(i * .03 * sr):][:n]
        p = np.abs(np.fft.rfft(np.pad(s, (0, n - len(s))) * np.hanning(n), 2048)) ** 2
        hz = np.fft.rfftfreq(2048, 1 / sr)
        out += [np.log10(p[(hz >= a) & (hz < b)].sum() + 1e-1) for a, b in zip(edges, edges[1:])]
    return np.array(out)


def effects(names=None):
    fs, rows = {}, []
    for f in sorted((ROOT / 'sfx').glob('*.wav')):
        if names and f.stem not in names:
            continue
        with wave.open(str(f)) as w:
            fmt = (w.getnchannels(), w.getsampwidth(), w.getframerate())
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        bad = []
        if fmt != (1, 2, 22050):
            bad.append(f'format {fmt}')
        pk = np.abs(x).max()
        if pk >= .999:
            bad.append('clips')
        on = np.argmax(np.abs(x) > .04 * pk) / 22050
        if on > .02:
            bad.append(f'late start {on * 1000:.0f} ms')
        tail = np.abs(x[::-1]) > .003
        dead = (np.argmax(tail) if tail.any() else len(x)) / 22050
        if dead > .08:
            bad.append(f'dead tail {dead * 1000:.0f} ms')
        if np.abs(x[-1]) > .02:
            bad.append('ends with a click')
        w = min(len(x), 2205)
        r = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'valid').max())
        b, c = bands(x, 22050)
        fs[f.stem] = feat(x, 22050)
        rows.append((f.stem, len(x) / 22050, 20 * np.log10(r + 1e-9), pk, c, bad))
    return rows, fs


if __name__ == '__main__':
    names = sys.argv[1:]
    L = json.loads((ROOT / 'loops.json').read_text())
    jobs = [(n, i) for n, i in L.items() if (not names or n in names) and (ROOT / 'music' / f'{n}.ogg').exists()]
    with Pool(6) as p:
        for line in p.imap(music, jobs):
            print(line)
    rows, fs = effects(names)
    for n, d, r, pk, c, bad in rows:
        if bad or names:
            print(f'{n:14s}{d:5.2f}s {r:6.1f} dB pk {pk:.2f} cen {c:5.0f}', '!! ' + ', '.join(bad) if bad else '')
    if len(rows) > 9:
        rs = np.array([r[2] for r in rows])
        print(f'{len(rows)} effects, level {rs.min():.1f}..{rs.max():.1f} dB, length {min(r[1] for r in rows):.2f}..{max(r[1] for r in rows):.2f}s')
        k = list(fs)
        v = np.array([fs[n] - fs[n].mean() for n in k])
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        sim = v @ v.T
        close = sorted(((sim[i, j], k[i], k[j]) for i in range(len(k)) for j in range(i)), reverse=True)[:12]
        print('most alike:', ', '.join(f'{a}/{b} {s:.2f}' for s, a, b in close))
