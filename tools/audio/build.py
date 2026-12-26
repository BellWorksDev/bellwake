"""Rebuild Bellwake's audio:  python tools/audio/build.py [name...]   (no names = everything)
Options: --check  only analyse the scores, write nothing     --stems  print per-instrument loudness
"""
import json
import os
import struct
import subprocess
import sys
import time
import wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import synth as S
import score
import songs
import sfx

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'audio'))
KBPS = 96


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def encode(x, path):
    pcm = (np.clip(x, -1, 1) * 32767).round().astype('<i2').tobytes()        # piped, so no temporary WAV touches the disk
    subprocess.run([ffmpeg(), '-v', 'error', '-y', '-f', 's16le', '-ar', str(S.OUT), '-ac', '2', '-i', '-', '-fflags', '+bitexact', '-c:a', 'libvorbis',
                    '-b:a', f'{KBPS}k', '-map_metadata', '-1', path], input=pcm, check=True)


def one(job):
    kind, name, opts = job; t = time.time()
    if kind == 'song':
        s = songs.ALL[name]()
        if '--check' in opts:
            c = score.clashes(s); n, r = score.tune_stats(s)
            return name, None, f'{name:11s} {s.sec_at(s.beats):5.1f}s  lead {n:3d} notes, {r:4.0%} chord tones on beats, {len(c)} clashes' + ''.join('\n     ' + q for q in c) + ('\n     leaps ' + ' '.join(score.leaps(s)) if score.leaps(s) else '')
        x = s.render('--stems' in opts); encode(x, f'{ROOT}/music/{name}.ogg'); i = s.info
        m = f'{name:11s} {i["length"]:6.1f}s loop {i["loop_start"]:6.2f}  limiter {s.red:5.1f} dB  steals {s.steals:3d}  ({time.time() - t:.1f}s)'
        if '--stems' in opts:
            m += '\n     ' + '  '.join(f'{k} {v:.0f}' for k, v in sorted(s.stems.items(), key=lambda q: -q[1]))
        return name, i, m
    x = sfx.make(name)
    with wave.open(f'{ROOT}/sfx/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sfx.SR); w.writeframes((x * 32767).round().astype('<i2').tobytes())
    go = name in sfx.LOOP
    if go:                                         # tell the game's import where it runs round: a 'smpl' chunk over the whole sound
        with open(f'{ROOT}/sfx/{name}.wav', 'r+b') as h:
            h.seek(0, 2); h.write(b'smpl' + struct.pack('<16I', 60, 0, 0, round(1e9 / sfx.SR), 60, 0, 0, 0, 1, 0, 0, 0, 0, len(x) - 1, 0, 0))
            z = h.tell(); h.seek(4); h.write(struct.pack('<I', z - 8))
    return name, dict(loop=go, loop_start=0.0, length=round(len(x) / sfx.SR, 4), bpm=0), f'{name:14s} {len(x) / sfx.SR:.2f}s'


def main(argv):
    opts = [a for a in argv if a.startswith('--')]; names = [a for a in argv if not a.startswith('--')]
    os.makedirs(f'{ROOT}/music', exist_ok=True); os.makedirs(f'{ROOT}/sfx', exist_ok=True)
    known = {**{n: 'song' for n in songs.ALL}, **{n: 'sfx' for n in sfx.ALL}}
    for n in names:
        if n not in known:
            sys.exit(f'unknown name: {n}')
    jobs = [(known[n], n, opts) for n in (names or known) if not ('--check' in opts and known[n] == 'sfx')]
    p = f'{ROOT}/loops.json'; info = {}
    if os.path.exists(p):
        info = json.load(open(p))
    if len(jobs) > 2:
        from multiprocessing import Pool
        with Pool(min(4, os.cpu_count() or 1)) as pool:
            res = list(pool.imap(one, jobs))
    else:
        res = [one(j) for j in jobs]
    for n, i, m in res:
        print(m)
        if i:
            info[n] = i
    if '--check' not in opts:
        info = {n: info[n] for n in known if n in info}
        with open(p, 'w', newline='\n') as f:
            f.write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(v)}' for k, v in info.items()) + '\n}\n')


if __name__ == '__main__':
    main(sys.argv[1:])
