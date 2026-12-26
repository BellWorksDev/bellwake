"""Bellwake score language: compact note strings, chord-aware accompaniment parts, song assembly and rendering.

Note strings:  c d+ e- f=  notes (key signature applied; + - = override it)   4 8. 16  lengths   ^8 tie   r rest
               o5 octave   > < octave up/down   l8 default length   v0-15 loudness   | bar check
               [ceg]4 chord   {cde}4 tuplet   (..)3 repeat   ! accent   ' after a note = short   `c grace   /c scoop up into note
"""
import re
import zlib
import numpy as np
import synth as S

PC = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)
SHARPS = dict(C=0, G=1, D=2, A=3, E=4, B=5, F=-1, **{'F#': 6, 'C#': 7, 'Bb': -2, 'Eb': -3, 'Ab': -4, 'Db': -5, 'Gb': -6})
MODE = {'': 0, 'm': -3, 'dor': -2, 'phr': -4, 'lyd': 1, 'mix': -1}
NAMES = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']


def nn(m):
    return f"{NAMES[int(m) % 12]}{int(m) // 12 - 1}"


def signature(key):
    root, mode = re.match(r'([A-G][#b]?)(.*)', key).groups()
    n = SHARPS.get(root, {'G#': 8, 'D#': 9, 'A#': 10}.get(root, 0)) + MODE[mode]
    sig = dict.fromkeys('cdefgab', 0)
    for i in range(abs(n)):
        sig['fcgdaeb'[i % 7] if n > 0 else 'beadgcf'[i % 7]] += 1 if n > 0 else -1
    return sig


QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7),
        '7sus': (0, 5, 7, 10), 'dim': (0, 3, 6), 'dim7': (0, 3, 6, 9), 'm7b5': (0, 3, 6, 10), 'aug': (0, 4, 8), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9),
        'add9': (0, 2, 4, 7), 'madd9': (0, 2, 3, 7), '9': (0, 4, 10, 2), 'm9': (0, 3, 10, 2), 'maj9': (0, 4, 11, 2), '5': (0, 7), '7b9': (4, 7, 10, 1),
        'maj7#11': (0, 4, 11, 6), '#11': (0, 4, 6, 7), 'mM7': (0, 3, 7, 11), '13': (0, 4, 10, 9), '7#5': (0, 4, 8, 10), 'b5': (0, 4, 6)}


class Chord:
    def __init__(s, name):
        m = re.match(r'([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?$', name)
        s.name = name
        pc = lambda x: (PC[x[0].lower()] + (x[1:] == '#') - (x[1:] == 'b')) % 12
        s.root = pc(m[1]); s.iv = QUAL[m[2]]; s.bass = pc(m[3]) if m[3] else s.root
        s.pcs = [(s.root + i) % 12 for i in s.iv]


def chords(txt, bar):
    """'G D/F# | Em7:3 A7:1 | %' -> [(start, dur, Chord)]"""
    out = []; t = 0.0; prev = None
    for b in txt.strip().strip('|').split('|'):
        it = b.split()
        if it == ['%']:
            it = prev
        prev = it
        w = [float(x.split(':')[1]) if ':' in x else None for x in it]
        d = [x if x else bar / len(it) for x in w]
        assert abs(sum(d) - bar) < 1e-6, f'chord bar {b!r} does not fill {bar} beats'
        for x, q in zip(it, d):
            out.append((t, q, Chord(x.split(':')[0]))); t += q
    return out


class Ev:
    __slots__ = ('t', 'd', 'm', 'v', 'stac', 'bend', 'k', 'tr')

    def __init__(s, t, d, m, v=.8, stac=False, bend=None, k=None):
        s.t = t; s.d = d; s.m = m; s.v = v; s.stac = stac; s.bend = bend; s.k = k; s.tr = None

    def copy(s, **kw):
        e = Ev(s.t, s.d, s.m, s.v, s.stac, s.bend, s.k)
        for a, b in kw.items():
            setattr(e, a, b)
        return e


def unroll(s):
    while True:
        m = re.search(r'\(([^()]*)\)(\d+)', s)
        if not m:
            return s
        s = s[:m.start()] + ' '.join([m[1]] * int(m[2])) + s[m.end():]


def parse(txt, key, bar, oct0=5):
    sig = signature(key); s = unroll(re.sub(r'#[^\n]*\n', '\n', txt)); i = 0; t = 0.0; o = oct0; L = .5; v = 12; ev = []
    acc = scoop = grace = False

    def num(i):
        m = re.compile(r'\d+').match(s, i)
        return (int(m[0]), m.end()) if m else (None, i)

    def length(i):
        n, i = num(i); d = 4 / n if n else L
        q = d
        while i < len(s) and s[i] == '.':
            q /= 2; d += q; i += 1
        while i < len(s) and s[i] == '^':
            n, j = num(i + 1); e = 4 / n if n else L; q = e; i = j
            while i < len(s) and s[i] == '.':
                q /= 2; e += q; i += 1
            d += e
        return d, i

    def pitch(i):
        c = s[i]; i += 1; a = sig[c]
        if i < len(s) and s[i] in '+-=':
            a = 0
            while i < len(s) and s[i] in '+-=':
                a += {'+': 1, '-': -1, '=': 0}[s[i]]; i += 1
        return 12 * (o + 1) + PC[c] + a, i
    while i < len(s):
        c = s[i]
        if c.isspace():
            i += 1
        elif c == '|':
            assert abs(t / bar - round(t / bar)) < 1e-6, f'bar check failed at beat {t} (bar {t / bar:.3f}): ...{s[max(0, i - 40):i + 1]}'
            i += 1
        elif c == 'o':
            o, i = num(i + 1)
        elif c == 'v':
            v, i = num(i + 1)
        elif c == 'l':
            L, i = length(i + 1)
        elif c == '>':
            o += 1; i += 1
        elif c == '<':
            o -= 1; i += 1
        elif c == '!':
            acc = True; i += 1
        elif c == '/':
            scoop = True; i += 1
        elif c == '`':
            m, i = pitch(i + 1); grace = m
        elif c == 'r':
            d, i = length(i + 1); t += d
        elif c in 'abcdefg[{':
            ms = []; tup = False
            if c in '[{':
                tup = c == '{'; save = o; i += 1
                while s[i] not in ']}':
                    if s[i] == '>':
                        o += 1; i += 1
                    elif s[i] == '<':
                        o -= 1; i += 1
                    elif s[i] == 'r':
                        ms.append(None); i += 1
                    elif s[i].isspace():
                        i += 1
                    else:
                        m, i = pitch(i); ms.append(m)
                i += 1
                if not tup:
                    o = save
            else:
                m, i = pitch(i); ms = [m]
            d, i = length(i)
            st = i < len(s) and s[i] == "'"
            i += st
            vv = (v / 15) ** 1.4 * (1.25 if acc else 1)
            if tup:
                for j, m in enumerate(ms):
                    if m is not None:
                        ev.append(Ev(t + d * j / len(ms), d / len(ms), m, vv, st))
            else:
                g = 0
                if grace:
                    g = .09; ev.append(Ev(t, g, grace, vv * .8))
                for m in ms:
                    ev.append(Ev(t + g, d - g, m, vv, st, (-1.2, .035) if scoop else None))
            t += d; acc = scoop = grace = False
        else:
            raise ValueError(f'bad character {c!r} in ...{s[max(0, i - 20):i + 10]}')
    return ev, t


# ------------------------------------------------------------------ parts
class Ctx:
    def __init__(s, beats, ch, key, bar):
        s.beats = beats; s.ch = ch; s.key = key; s.bar = bar

    def at(s, t):
        for a, d, c in reversed(s.ch):
            if a <= t + 1e-6:
                return a, d, c
        return s.ch[0]


class Part:
    def ev(s, c):
        raise NotImplementedError


def P(x):
    return Line(x) if isinstance(x, str) else x


class Line(Part):
    def __init__(s, txt, key=None):
        s.txt = txt; s.key = key

    def ev(s, c):
        e, t = parse(s.txt, s.key or c.key, c.bar)
        assert abs(t - c.beats) < 1e-6, f'line lasts {t} beats ({t / c.bar:.2f} bars), section {c.beats} ({c.beats / c.bar:.0f} bars): {s.txt.strip()[:50]}'
        return e


class Mod(Part):
    """Change a part: tr semitones, g gain, shift beats (wraps nothing, drops what falls off), stretch."""

    def __init__(s, p, tr=0, g=1.0, shift=0.0, only=None):
        s.p = P(p); s.tr = tr; s.g = g; s.shift = shift; s.only = only

    def ev(s, c):
        r = []
        for e in s.p.ev(c):
            q = e.copy(t=e.t + s.shift, m=e.m + s.tr, v=e.v * s.g)
            if 0 <= q.t < c.beats - 1e-6 and (not s.only or s.only[0] <= q.t < s.only[1]):
                q.d = min(q.d, c.beats - q.t); r.append(q)
        return r


class Join(Part):
    def __init__(s, *p):
        s.p = [P(x) for x in p]

    def ev(s, c):
        return [e for x in s.p for e in x.ev(c)]


class Under(Part):
    """Harmony below a tune: the nearest chord tone 3-9 semitones under each note (or above with up=True)."""

    def __init__(s, p, lo=3, hi=9, up=False, g=1.0, mind=0):
        s.p = P(p); s.lo = lo; s.hi = hi; s.sg = 1 if up else -1; s.g = g; s.mind = mind

    def ev(s, c):
        r = []; sig = signature(c.key); scale = {(PC[k] + a) % 12 for k, a in sig.items()}
        for e in s.p.ev(c):
            if e.d < s.mind:
                continue
            pcs = c.at(e.t)[2].pcs
            opts = [e.m + s.sg * k for k in range(s.lo, s.hi + 1)]
            q = [m for m in opts if m % 12 in pcs]
            if e.m % 12 not in pcs and e.d <= .5:      # passing note: move in parallel thirds
                q = [m for m in opts[:2] if m % 12 in scale] or q
            if q:
                r.append(e.copy(m=q[0], v=e.v * s.g))
        return r


def tones(ch, base, n):
    r = []; m = base
    while len(r) < n:
        if m % 12 in ch.pcs:
            r.append(m)
        m += 1
    return r


class Arp(Part):
    """Pattern of chord-tone numbers counted up from base: '0 2 4 2' ; '-' hold '.' rest 'x' whole chord '!' accent."""

    def __init__(s, pat, step=.5, base=55, root=False, g=1.0, bars=None, n=3):
        s.pat = pat.replace(' ', '').replace('|', ''); s.step = step; s.base = base; s.root = root; s.g = g; s.n = n

    def ev(s, c):
        toks = re.findall(r'!?.', s.pat); r = []; k = 0; t = 0.0; last = []
        while t < c.beats - 1e-6:
            q = toks[k % len(toks)]; k += 1; a = 1.25 if q[0] == '!' else 1; q = q[-1]
            _, _, ch = c.at(t); b = s.base
            if s.root:
                while b % 12 != ch.root:
                    b += 1
            if q == '-':
                for e in last:
                    e.d += s.step
            elif q == '.':
                last = []
            else:
                ms = tones(ch, b, s.n) if q == 'x' else [tones(ch, b, int(q, 36) + 1)[-1]]
                last = [Ev(t, s.step, m, .7 * a * s.g) for m in ms]; r += last
            t += s.step
        return r


class Bass(Part):
    """R bass note, 1 root, 3, 5, 7, 8 octave, a step into the next chord, - hold, . rest"""

    def __init__(s, pat, step=.5, base=33, g=1.0, stac=False):
        s.pat = pat.replace(' ', '').replace('|', ''); s.step = step; s.base = base; s.g = g; s.stac = stac

    def ev(s, c):
        toks = re.findall(r'!?.', s.pat); r = []; k = 0; t = 0.0; last = None; sig = signature(c.key)
        scale = {(PC[q] + a) % 12 for q, a in sig.items()}
        low = lambda pc: s.base + (pc - s.base) % 12
        while t < c.beats - 1e-6:
            q = toks[k % len(toks)]; k += 1; a = 1.2 if q[0] == '!' else 1; q = q[-1]
            _, _, ch = c.at(t); R = low(ch.bass); one = low(ch.root)
            iv = lambda *w: next((i for i in ch.iv if i in w), w[0])
            if q == '-':
                if last:
                    last.d += s.step
            elif q == '.':
                last = None
            else:
                if q == 'R': m = R
                elif q == '1': m = one
                elif q == '8': m = R + 12
                elif q == '3': m = one + iv(4, 3, 5, 2)
                elif q == '5': m = one + iv(7, 6, 8)
                elif q == '7': m = one + iv(10, 11, 9)
                elif q == 'a':
                    nx = low(c.at((t + s.step) % c.beats)[2].bass); p = last.m if last else R
                    nx = min((nx, nx + 12, nx - 12), key=lambda z: abs(z - p))
                    m = next((z for z in ((nx - 1, nx - 2) if p <= nx else (nx + 1, nx + 2)) if z % 12 in scale), nx)
                if q in '357' and m - s.base > 15:
                    m -= 12
                last = Ev(t, s.step, m, .8 * a * s.g, s.stac); r.append(last)
            t += s.step
        return r


class Pad(Part):
    """n-voice chords led by smallest movement inside lo..hi. rhythm like Arp ('x--x--'), default: held."""

    def __init__(s, n=3, lo=55, hi=74, rh=None, step=.5, g=1.0, stac=False, omit_root=False, voice=None):
        s.n = n; s.lo = lo; s.hi = hi; s.rh = rh and rh.replace(' ', '').replace('|', ''); s.step = step; s.g = g; s.stac = stac; s.om = omit_root; s.voice = voice

    def voicings(s, c):
        import itertools
        prev = None; out = []
        for t, d, ch in c.ch:
            pcs = [p for p in ch.pcs]
            if len(pcs) > s.n:                         # drop the fifth first, then the root
                for drop in ((ch.root + 7) % 12, ch.root):
                    if len(pcs) > s.n and drop in pcs:
                        pcs.remove(drop)
            ms = [m for m in range(s.lo, s.hi + 1) if m % 12 in pcs]; best = None
            for v in itertools.combinations(ms, s.n):
                if len({m % 12 for m in v}) < min(s.n, len(pcs)):
                    continue
                gaps = [b - a for a, b in zip(v, v[1:])]
                cost = sum(4 for g in gaps if g < 3) + sum(2 for g in gaps if g > 9) + sum(60 for g in gaps if g == 1)
                cost += sum(abs(a - b) for a, b in zip(v, prev)) if prev else abs(sum(v) / s.n - (s.lo + s.hi) / 2)
                cost += .15 * abs(sum(v) / s.n - (s.lo + s.hi) / 2)
                if best is None or cost < best[0]:
                    best = (cost, v)
            if best[0] >= 60 and ch.root in pcs and len(pcs) > 2:      # no clean voicing: leave the root to the bass
                pcs.remove(ch.root); q = [m for m in range(s.lo, s.hi + 1) if m % 12 in pcs]
                best = min(((abs(sum(v) - sum(prev or v)) + sum(60 for a, b in zip(v, v[1:]) if b - a == 1) + sum(b - a for a, b in zip(v, v[1:]) if b - a > 9), v)
                            for v in itertools.combinations(q, min(s.n, len(q))) if len({m % 12 for m in v}) >= min(s.n, len(pcs))), default=best)
            prev = best[1]; out.append((t, d, prev))
        return out

    def ev(s, c):
        vs = s.voicings(c); r = []
        sel = lambda v: v if s.voice is None else [v[s.voice]]
        if not s.rh:
            held = {}
            for t, d, v in vs:
                for m in sel(v):
                    if m in held and abs(held[m].t + held[m].d - t) < 1e-6 and held[m].d < 8:   # common tones tie over
                        held[m].d += d
                    else:
                        held[m] = Ev(t, d, m, .7 * s.g); r.append(held[m])
            return r
        toks = re.findall(r'!?.', s.rh); t = 0.0; k = 0; last = []
        while t < c.beats - 1e-6:
            q = toks[k % len(toks)]; k += 1; a = 1.25 if q[0] == '!' else 1; q = q[-1]
            if q == '-':
                for e in last:
                    e.d += s.step
            elif q == '.':
                last = []
            else:
                v = [x for x in vs if x[0] <= t + 1e-6][-1][2]
                last = [Ev(t, s.step, m, .7 * a * s.g * (.6 if q == 'o' else 1), s.stac) for m in sel(v)]; r += last
            t += s.step
        return r


DLEV = dict(kick=0, softkick=0, snare=-2, brush=-4, march=-4, rim=-6, hat=-13, ohat=-12, crash=-5, ride=-11, swell=-4, tomh=-2, tomm=-2, toml=-1, taiko=0, frame=-1,
            frametap=-6, shaker=-13, tamb=-11, wood=-8, woodl=-7, clap=-6, anvil=-7, anvill=-6, chain=-9, steam=-10, triangle=-12, gong=-1, gust=-8,
            nh=-13, no=-13, ns=-6, nk=-4, nm=-12)
PSGN = dict(nh=(45000, .03, False, (.001, .02, 0, .02), None), no=(38000, .16, False, (.001, .09, 0, .03), None),
            ns=(9000, .14, False, (.001, .06, 0, .03), None), nk=(2600, .1, False, (.001, .035, 0, .02), (300, .08)), nm=(26000, .05, True, (.001, .03, 0, .02), None))


class Kit(Part):
    """Drum lanes: 'X' loud 'x' normal 'o' soft '.' nothing."""

    def __init__(s, step=.25, g=1.0, **lanes):
        s.lanes = {k: v.replace(' ', '').replace('|', '') for k, v in lanes.items()}; s.step = step; s.g = g

    def ev(s, c):
        r = []
        for k, p in s.lanes.items():
            for i in range(int(round(c.beats / s.step))):
                q = p[i % len(p)]
                if q in 'Xxo':
                    r.append(Ev(i * s.step, s.step, 60, {'X': 1, 'x': .72, 'o': .4}[q] * s.g, k=k))
        return r


class At(Part):
    """Single drum hits: At('crash@0 swell@28')"""

    def __init__(s, txt, g=1.0):
        s.h = [x.split('@') for x in txt.split()]; s.g = g

    def ev(s, c):
        return [Ev(float(b), .25, 60, .9 * s.g, k=k) for k, b in s.h if float(b) < c.beats]


# ------------------------------------------------------------------ song
RING = dict(harp=.7, handbell=2.2, bell=3.0, tubular=2.6, greatbell=6.0, musicbox=1.2, celesta=.9, glock=.9, dulcimer=.45, kalimba=.6, marimba=.4, piano=.12, timpani=1.0)
PSGI = ('p12', 'p25', 'p50', 'p75')


class Track:
    def __init__(s, name, ins, db=0., pan=0., gate=.94, prio=1, **kw):
        s.name = name; s.ins = ins; s.db = db; s.pan = pan; s.gate = gate; s.prio = prio
        s.vib = kw.pop('vib', None); s.env = kw.pop('env', None); s.tr = kw.pop('tr', 0); s.echo = kw.pop('echo', None)
        s.ring = kw.pop('ring', RING.get(ins, 0.)); s.strum = kw.pop('strum', 0.); s.detune = kw.pop('detune', 0.); s.lead = kw.pop('lead', False)
        s.free = kw.pop('free', False)          # bells and effects: left out of the clash check
        assert not kw, kw
        s.psg = ins in PSGI or ins.startswith('w:')


class Section:
    def __init__(s, chs, parts, key, bpm, rit, g, bar):
        s.bar = bar; s.chs = chs; s.parts = parts; s.key = key; s.bpm = bpm; s.rit = rit; s.g = g


class Song:
    def __init__(s, name, bpm, bar=4, key='C', reverb=.3, loop=True, lufs=-17., swing=0., swing_unit=.5, voices=9, tail=3., bright=1.2):
        s.name = name; s.bpm = bpm; s.bar = bar; s.key = key; s.reverb = reverb; s.loop = loop; s.lufs = lufs; s.swing = swing; s.su = swing_unit
        s.voices = voices; s.tail = tail; s.bright = bright; s.tracks = {}; s.secs = {}; s.order = []; s.intro = 0

    def tr(s, name, ins, db=0., pan=0., **kw):
        s.tracks[name] = Track(name, ins, db, pan, **kw)

    def sec(s, name, chs=None, like=None, key=None, bpm=None, rit=None, g=1.0, bar=None, **parts):
        if like:
            b = s.secs[like]; p = dict(b.parts); chs = chs or b.chs; key = key or b.key; bpm = bpm or b.bpm; rit = rit or b.rit; bar = bar or b.bar
        else:
            p = {}
        p.update(parts); p = {k: v for k, v in p.items() if v is not None}
        for k in p:
            assert k in s.tracks, f'{s.name}: no track {k}'
        s.secs[name] = Section(chs, p, key or s.key, bpm or s.bpm, rit, g, bar or s.bar)

    def play(s, *names, intro=0):
        s.order = list(names); s.intro = intro

    # -- flatten to a list of events in beats
    def flat(s):
        evs = []; t = 0.0; marks = []; tempo = [(0., s.bpm)]
        for i, n in enumerate(s.order):
            q = s.secs[n]; ch = chords(q.chs, q.bar); beats = sum(x[1] for x in ch)
            c = Ctx(beats, ch, q.key, q.bar)
            tempo.append((t, q.bpm))
            if q.rit:
                tempo.append((t + beats - q.rit[0] * q.bar, q.bpm)); tempo.append((t + beats - 1e-6, q.rit[1]))
            else:
                tempo.append((t + beats - 1e-6, q.bpm))
            for tn, part in q.parts.items():
                try:
                    E = P(part).ev(c)
                except AssertionError as e:
                    raise AssertionError(f'{s.name}/{n}/{tn}: {e}') from None
                for e in E:
                    e = e.copy(t=e.t + t, v=e.v * q.g); e.m += s.tracks[tn].tr; e.tr = tn; evs.append(e)
            marks.append((t, beats, n, ch)); t += beats
        s.marks = marks; s.beats = t; s.introbeats = marks[s.intro][0] if s.loop else 0
        evs.sort(key=lambda e: (e.t, e.tr, e.m))
        g = np.arange(0, t + 1 / 96, 1 / 96); a = np.array(tempo)
        bpm = np.interp(g, a[:, 0], a[:, 1])
        s._g = g; s._s = np.concatenate([[0], np.cumsum(60 / ((bpm[1:] + bpm[:-1]) / 2) / 96)])
        return evs

    def sec_at(s, b):
        if s.swing:
            u = 2 * s.su; k = np.floor(b / u + 1e-9); f = b / u - k; h = .5 + s.swing / 2
            f = f / .5 * h if f < .5 else h + (f - .5) / .5 * (1 - h); b = (k + f) * u
        return float(np.interp(b, s._g, s._s))

    def where(s, b):
        for t, n, name, ch in reversed(s.marks):
            if t <= b + 1e-6:
                c = [x for x in ch if x[0] <= b - t + 1e-6][-1][2]
                return f'{name}:{int((b - t + 1e-6) // s.secs[name].bar) + 1}.{(b - t) % s.secs[name].bar + 1:g}', c
        return '?', None

    def render(s, stems=False):
        R = S.MIXRATE; evs = s.flat(); r = np.random.default_rng(zlib.crc32(s.name.encode()))
        T1 = int(round(s.sec_at(s.beats) * R)); T0 = int(round(s.sec_at(s.introbeats) * R)); L = T1 - T0
        W = min(L, int(5.0 * R)) if s.loop else int(s.tail * R)
        N = T1 + W
        ds = np.zeros((N, 2)); ps = np.zeros((2 * N, 2)); st = {k: np.zeros(N) for k in s.tracks} if stems else None
        jobs = []
        for e in evs:
            tr = s.tracks[e.tr]; a = s.sec_at(e.t); b = s.sec_at(e.t + e.d); v = e.v * 10 ** (tr.db / 20) * r.uniform(.95, 1.04)
            if e.k is None and abs((e.t % 1)) > .01:
                v *= .93
            jobs.append([int(a * R), b - a, e, tr, v])
        if s.loop:
            jobs += [[j[0] + L, *j[1:]] for j in jobs if j[2].t >= s.introbeats - 1e-6 and j[0] + L < N]
        jobs.sort(key=lambda j: j[0])
        # strummed chords
        last = {}
        for j in jobs:
            if j[3].strum:
                k = (j[2].tr, j[0]); q = last.get(k, 0); last[k] = q + 1; j[0] += int(q * j[3].strum * R)
        # voice limit: steal released voices first, then the oldest of the lowest priority
        act = []; cuts = {}; steals = 0
        for i, j in enumerate(jobs):
            e, tr = j[2], j[3]
            if tr.psg or (e.k and e.k in PSGN):
                continue
            t0 = j[0] / R; ins = S.inst(e.k or tr.ins); hold = .6 if e.k else j[1]
            if e.k:
                end = t0 + len(ins.zones[0][1].w) / ins.zones[0][1].sr
            else:
                z = ins.pick(e.m); end = t0 + hold + tr.ring + (tr.env or ins.env)[3] * 2
                if z.ls is None:
                    end = min(end, t0 + len(z.w) / z.sr * z.f0 / S.hz(e.m))
            act = [x for x in act if x[0] > t0]
            if len(act) >= s.voices:
                x = min(act, key=lambda x: (x[1] > t0, x[2], x[3])); act.remove(x); cuts[x[4]] = t0 - jobs[x[4]][0] / R; steals += x[1] > t0
            act.append((end, t0 + (min(hold, .12) if e.k else hold), 5 if tr.lead else tr.prio, t0, i))
        s.steals = steals
        for i, (p, d, e, tr, v) in enumerate(jobs):
            ang = (np.clip(tr.pan * (1 if tr.lead else 1.9), -.85, .85) + 1) * np.pi / 4; gl, gr = np.cos(ang) * 1.414, np.sin(ang) * 1.414
            if e.k in PSGN and e.k:
                q = PSGN[e.k]; y = S.noise(q[0], q[1], v * 10 ** (DLEV[e.k] / 20) * 1.6, q[2], q[3], sweep=q[4]); hw = True
            elif e.k:
                y = S.direct(S.inst(e.k), 60, 9, v * 10 ** (DLEV[e.k] / 20), cut=cuts.get(i)); hw = False
            else:
                hd = min(.09, d * .5) if e.stac else d * tr.gate
                if tr.psg:
                    if tr.ins in PSGI:
                        y = S.pulse({'p12': .125, 'p25': .25, 'p50': .5, 'p75': .75}[tr.ins], e.m, hd, v, tr.vib or (8, 6, .2), e.bend, tr.env)
                    else:
                        y = S.wave4(tr.ins[2:], e.m, hd, v, tr.vib or (6, 5.5, .3), e.bend, tr.env)
                    hw = True
                else:
                    y = S.direct(S.inst(tr.ins), e.m, hd + (0 if e.stac else tr.ring), v, tr.vib, e.bend, tr.env, cuts.get(i), tr.detune); hw = False
            buf, q = (ps, 2 * p) if hw else (ds, p)
            reps = [(0, 1.)]
            if tr.echo and hw and not e.k:
                reps.append((int(tr.echo[0] * 60 / s.bpm * S.OUT), tr.echo[1]))
            for off, g in reps:
                k = min(len(y), len(buf) - q - off)
                if k <= 0:
                    continue
                buf[q + off:q + off + k, 0] += y[:k] * gl * g; buf[q + off:q + off + k, 1] += y[:k] * gr * g
                if stems:
                    if hw:
                        z = y[:k // 2 * 2].reshape(-1, 2).mean(1); a = (q + off) // 2; st[e.tr][a:a + len(z)] += z[:N - a] * g
                    else:
                        st[e.tr][q:q + k] += y[:k]
        if stems:
            s.stems = {k: S.lufs(v, R) for k, v in st.items()}
        ds = S.reverb(ds, s.reverb)
        g = 10 ** ((s.lufs - S.lufs(S.treble(S.upsample(ds) + ps, s.bright), S.OUT)) / 20)
        for _ in range(3):
            x = S.treble(S.upsample(np.round(np.clip(ds * g, -.99, .99) * 256) / 256) + ps * g, s.bright)      # 9-bit mix
            x, red = S.limiter(x, S.OUT)
            err = s.lufs - S.lufs(x, S.OUT)
            if abs(err) < .15:
                break
            g *= 10 ** (err / 20)
        s.red = 20 * np.log10(red)
        if not s.loop:
            w = S.OUT // 20; e = np.sqrt((x[:len(x) // w * w] ** 2).reshape(-1, w * 2).mean(1)); x = x[:(int(np.nonzero(e > .004)[0][-1]) + 4) * w]; N = len(x) / S.OUT * R
            f = int(.6 * S.OUT); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
        s.info = dict(loop=s.loop, loop_start=round((T0 + W) / R, 6) if s.loop else 0.0, length=round(N / R, 6), bpm=s.bpm)
        s.loopsamp = 2 * (T0 + W)
        return x


# ------------------------------------------------------------------ counterpoint check
def clashes(song, mind=1.0):
    """Semitone rubs a listener would hear as mistakes: both notes longer than a passing eighth, sounding together for mind beats or struck
    together on a beat. Notes that both belong to a major seventh chord are allowed when they lie more than a semitone apart."""
    ev = [e for e in song.flat() if not e.k and not song.tracks[e.tr].free and e.d > .5 and not e.stac]; out = {}
    for i, a in enumerate(ev):
        for b in ev[i + 1:]:
            if b.t >= a.t + a.d - 1e-6:
                if b.t > a.t + 16:
                    break
                continue
            ov = min(a.t + a.d, b.t + b.d) - b.t
            if ov < mind - 1e-6 and not (ov >= .75 and abs(b.t % 1) < .01):
                continue
            lo, hi = sorted((a, b), key=lambda e: e.m); iv = (hi.m - lo.m) % 12
            if iv not in (1, 11):
                continue
            w, ch = song.where(b.t); both = lo.m % 12 in ch.pcs and hi.m % 12 in ch.pcs
            if both and hi.m - lo.m != 1 and (iv == 11 or hi.m - lo.m > 24):
                continue
            if iv == 1 and hi.m - lo.m > 12 and lo.m % 12 in ch.pcs and hi.m % 12 in ch.pcs:
                continue
            out.setdefault((w, lo.m % 12, hi.m % 12), f'{w} {ch.name}: {lo.tr} {nn(lo.m)} x {hi.tr} {nn(hi.m)} ({ov:g}b)')
    return list(out.values())


def tune_stats(song):
    lead = [e for e in song.flat() if song.tracks[e.tr].lead]
    n = c = 0
    for e in lead:
        if e.d >= 1 or abs(e.t % 1) < .01:
            n += 1; c += e.m % 12 in song.where(e.t)[1].pcs
    return len(lead), c / max(n, 1)


def dump(song):
    names = {}
    for e in song.flat():
        if song.tracks[e.tr].lead:
            names.setdefault(song.where(e.t)[0].split('.')[0], []).append(f'{nn(e.m)}:{e.d:g}')
    return '\n'.join(f'{k:8s} {" ".join(v)}' for k, v in names.items())


def leaps(song, big=9):
    """Jumps wider than a major sixth inside a tune: usually a slipped octave mark rather than an idea."""
    out = []
    for n, tr in song.tracks.items():
        if tr.lead:
            ev = sorted((e for e in song.flat() if e.tr == n and not e.k), key=lambda e: e.t)
            out += [f'{n}@bar{a.t / song.bar + 1:.1f}:{b.m - a.m:+.0f}' for a, b in zip(ev, ev[1:]) if abs(b.m - a.m) > big and b.t - a.t - a.d < 1.1]
    return out
