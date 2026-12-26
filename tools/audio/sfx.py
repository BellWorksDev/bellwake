"""Every sound effect, built from the same parts as the music: PSG squares, the 4-bit wave channel, LFSR noise,
8-bit samples from synth.py, plus a swept noise filter. Each effect is one small function; make(name) finishes it
(cartridge grain, trimming, level) at 22050 Hz mono."""
import numpy as np
from scipy.signal import resample_poly
import synth as S

SR = 22050; FS = S.OUT; TAU = 2 * np.pi
ALL = {}                       # name -> (function, level): level = loudness of the loudest 80 ms, in LUFS-like dB
BIG, MID, LOW, TINY = -13., -17., -21., -25.


LOOP = {}                      # name -> length in seconds, for the few effects that run round without a seam


def fx(level=MID, tail=0., loop=0.):
    def d(f):
        ALL[f.__name__.rstrip('_')] = (f, level, tail)
        if loop:
            LOOP[f.__name__.rstrip('_')] = loop
        return f
    return d


# ---- parts ---------------------------------------------------------------------------------------------------

def T(d):
    return np.arange(int(d * FS)) / FS


def path(p, d):
    """A pitch or filter path: a number, (from, to), or [(time, value), ...]; glides evenly to the ear."""
    t = T(d)
    if np.isscalar(p):
        return np.full(len(t), float(p))
    if isinstance(p, tuple):
        p = [(0, p[0]), (d, p[1])]
    a = np.array(p, float)
    return np.exp(np.interp(t, a[:, 0], np.log(a[:, 1])))


def env(d, a=.001, dec=None, hold=0., rel=.006):
    """Attack, optional hold, then exponential decay (dec = time constant); always closes in `rel` seconds."""
    t = T(d); y = np.minimum(1, t / a) if a else np.ones(len(t))
    if dec:
        y = y * np.exp(-np.maximum(0, t - a - hold) / dec)
    return y * np.clip((d - t) / rel, 0, 1)


def swell(d, peak=.5, p=1.5):
    t = T(d) / d
    return np.where(t < peak, (t / peak), np.clip((1 - t) / (1 - peak), 0, 1)) ** p


def osc(kind, f, d, vib=(0, 0)):
    f = path(f, d)
    if vib[0]:
        f = f * 2 ** (vib[0] / 1200 * np.sin(TAU * vib[1] * T(d)))
    up = 4; fr = np.repeat(f, up); ph = np.cumsum(fr / (FS * up)) % 1
    if kind == 'sin':
        return np.sin(TAU * ph[::up])
    if kind == 'saw':
        y = 2 * ph - 1
    elif kind.startswith('sq'):
        w = int(kind[2:]) / 100; y = np.where(ph < w, 1., -1.) - (2 * w - 1)
    else:
        w = np.array(S.WAVES[kind]) / 7.5 - 1; w = w - w.mean(); y = w[(ph * 32).astype(int) % 32]
    return y.reshape(-1, up).mean(1)


def nz(d, fc, q=1.5, kind='bp', seed='n'):
    """White noise through a resonant filter whose centre follows a path."""
    x = S.rng('sfx' + seed).uniform(-1, 1, len(T(d))); g = np.tan(np.pi * np.minimum(path(fc, d), 14500) / FS)
    k = 1 / q; a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2; i1 = i2 = 0.; y = np.zeros(len(x))
    lp = kind == 'lp'; hp = kind == 'hp'
    for i, (v, A1, A2, A3) in enumerate(zip(x.tolist(), a1.tolist(), a2.tolist(), a3.tolist())):
        v3 = v - i2; v1 = A1 * i1 + A2 * v3; v2 = i2 + A2 * i1 + A3 * v3; i1 = 2 * v1 - i1; i2 = 2 * v2 - i2
        y[i] = v2 if lp else (v - k * v1 - v2 if hp else v1 * k)
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * .35


def ln(d, rate, short=False):
    """The noise channel: the shift register clocked along a path (short = the metallic 127-step loop)."""
    w = S._lfsr(short); c = np.concatenate([[0], np.cumsum(w)]); n = len(w)
    p = np.concatenate([[0], np.cumsum(path(rate, d) / FS)]); F = lambda x: c[-1] * (x // n) + np.interp(x % n, np.arange(n + 1), c)
    return np.diff(F(p)) / np.maximum(np.diff(p), 1e-9) * .5


def ins(name, m, d=.3, v=1., **k):
    y = S.upsample(np.asarray(S.direct(S.inst(name), m, d, v, **k)))
    return y


def seq(kind, notes, step, d=None, dec=.08, v=1.):
    """A quick run of notes on a square or wave channel. notes = midi numbers, None = rest."""
    d = d or step * 1.6
    return mix(*[(i * step, osc(kind, S.hz(m), d) * env(d, .002, dec) * v) for i, m in enumerate(notes) if m is not None])


def run(name, notes, step, d=.5, v=1.):
    return mix(*[(i * step, ins(name, m, d, v)) for i, m in enumerate(notes) if m is not None])


def mix(*layers):
    L = [(0., x) if isinstance(x, np.ndarray) else x for x in layers]
    n = max(int(t * FS) + len(x) for t, x in L); y = np.zeros(n)
    for t, x in L:
        i = int(t * FS); y[i:i + len(x)] += x
    return y


def clip(x, k):
    return np.tanh(x * k) / np.tanh(k)


def thump(f0, f1, d, dec, tau=.02):
    return S._sweep(T(d), f0, f1, tau) * env(d, .001, dec)


def short(x, tau, hold=.03):
    """Damp a ringing sample, as a hand laid on it."""
    t = np.arange(len(x)) / FS; y = x * np.exp(-np.maximum(0, t - hold) / tau); return y[:int((hold + 6 * tau) * FS)]


def _round(name):
    """An effect that runs for ever: whatever rings past its end is laid over its beginning, and the filters and the
    resampler see it three times over, so the middle copy has no seam. Not trimmed, not faded."""
    f, level, tail = ALL[name]; n = round(LOOP[name] * FS); m = round(LOOP[name] * SR)
    x = np.asarray(f(), float); x = np.concatenate([x, np.zeros(int((tail + .2) * FS))])
    if tail:
        x = S.reverb(np.stack([x, x], 1), min(.6, tail)).mean(1)
    x = np.concatenate([x, np.zeros(-len(x) % n)]).reshape(-1, n).sum(0)
    y = resample_poly(S.treble(np.tile(x, 3)[:, None], .6)[:, 0], 441, 640)[m:2 * m]
    k = np.tile(S.kweight(np.tile(y, 2), SR)[m:] ** 2, 2); w = int(.08 * SR); c = np.concatenate([[0], np.cumsum(k)])
    y = y * 10 ** ((level - 10 * np.log10(np.max(c[w:] - c[:-w]) / w) - (-.691)) / 20); pk = np.max(np.abs(y))
    return np.round(y / pk * 127) / 127 * pk


def make(name):
    if name in LOOP:
        return _round(name)
    f, level, tail = ALL[name]; x = np.asarray(f(), float); x = x / np.max(np.abs(x))
    if tail:
        x = np.concatenate([x, np.zeros(int(tail * FS))]); x = S.reverb(np.stack([x, x], 1), min(.6, tail)).mean(1)
    x = S.treble(x[:, None], .6)[:, 0]
    y = resample_poly(np.concatenate([x, np.zeros(200)]), 441, 640)
    pk = np.max(np.abs(y))
    a = np.argmax(np.abs(y) > pk * .012); b = len(y) - np.argmax(np.abs(y[::-1]) > pk * .012)
    y = y[max(0, a - 6):b]
    fi = min(12, len(y)); y[:fi] *= np.linspace(0, 1, fi); fo = min(int(.012 * SR), len(y) // 4); y[-fo:] *= np.linspace(1, 0, fo)
    k = S.kweight(np.concatenate([y, np.zeros(2000)]), SR) ** 2; w = int(.08 * SR); c = np.concatenate([[0], np.cumsum(k)])
    loud = 10 * np.log10(np.max(c[w:] - c[:-w]) / w + 1e-12) - .691
    y = y * 10 ** ((level - loud) / 20); p = np.max(np.abs(y))
    if p > .92:                                    # squeeze the odd spike rather than turning the whole effect down
        y = np.where(np.abs(y) > .6, np.sign(y) * (.6 + .32 * np.tanh((np.abs(y) - .6) / .32)), y)
    pk = np.max(np.abs(y))
    y = np.round(y / pk * 127) / 127 * pk          # eight bits, as the cartridge stored it
    b = len(y) - np.argmax(np.abs(y[::-1]) > .0034); y = y[:b + 200]; n = min(700, len(y) // 5)
    y[-n:] *= np.linspace(1, 0, n)
    return y


# ---- the clapper ---------------------------------------------------------------------------------------------

def _swing(f0, f1, d, m, seed):
    return mix(nz(d, [(0, f0), (d * .45, f1), (d, f0 * .7)], 2.2, seed=seed) * swell(d, .35, 1.4), (d * .3, short(ins('handbell', m, .1, .10), .05)))


@fx(LOW)
def swing1():
    return _swing(700, 2600, .17, 86, 'a')


@fx(LOW)
def swing2():
    return _swing(900, 3400, .16, 88, 'b')


@fx(MID)
def swing3():
    return mix(nz(.27, [(0, 380), (.13, 2300), (.27, 420)], 1.8, seed='c') * swell(.27, .45, 1.3), (.09, short(ins('handbell', 81, .15, .16), .07)), (.05, osc('tri', (150, 330), .16) * swell(.16) * .3))


@fx(MID)
def hit():
    return mix(ln(.07, (15000, 5000)) * env(.07, .0005, .02), thump(420, 120, .11, .03) * 1.1, (.004, short(ins('handbell', 79, .06, .28), .035)))


@fx(BIG)
def hit_big():
    return mix(ln(.18, (13000, 2500)) * env(.18, .0005, .05), thump(330, 62, .26, .08, .03) * 1.4, (.004, short(ins('tubular', 67, .15, .4), .09)))


@fx(MID)
def clang():
    return mix(ins('anvill', 60, .3, .5), osc('sq12', 1870, .2) * env(.2, .0005, .045) * .25, osc('sq12', 2610, .2) * env(.2, .0005, .03) * .2, ln(.02, 26000) * env(.02, .0003, .006) * .7)


@fx(LOW)
def toll_charge():
    d = .75; t = T(d)
    a = osc('soft', [(0, 146.8), (d, 293.7)], d) + .5 * osc('soft', [(0, 220), (d, 440)], d) + .25 * osc('sq12', [(0, 587), (d, 1174.7)], d)
    return a * (.16 + .84 * (t / d) ** 1.2) * (.72 + .28 * np.sin(TAU * np.cumsum(5 + 17 * t / d) / FS)) * env(d, .01, rel=.03)


def _ring(m, d):
    """The ring of sound going out: a soft filtered wash that opens and falls away."""
    return nz(d, [(0, 500), (d * .25, 2400), (d, 500)], 3, seed='ring') * swell(d, .15, 1.3) * .28


@fx(MID, .35)
def toll():
    return mix(ins('handbell', 74, .7, .8), ins('handbell', 81, .5, .35), ins('tubular', 62, .7, .4), _ring(0, .5), ln(.012, 20000) * env(.012, .0003, .004) * .4)


@fx(BIG, .6)
def toll_big():
    return mix(ins('greatbell', 50, 1.5, .8), ins('tubular', 62, 1.3, .55), ins('tubular', 69, 1.1, .4), _ring(0, 1.1) * 1.6, thump(140, 55, .4, .12) * .7, ln(.03, 12000) * env(.03, .0003, .01) * .5)


# ---- Nell ----------------------------------------------------------------------------------------------------

@fx(LOW)
def hop():
    # the quick ground dash: a scuff of the foot, then low air rushing past. No tone, or it reads as a jump; lower than
    # the swings, or it reads as the clapper
    air = nz(.16, [(0, 1150), (.045, 1250), (.16, 420)], 1.7, 'lp', seed='hop') * swell(.16, .3, 1.1)
    scuff = nz(.04, (2700, 1200), .9, seed='scuff') * env(.04, .001, .014)
    return mix(scuff * .8, thump(140, 80, .035, .01) * .25, air)


@fx(LOW)
def land():
    return mix(thump(210, 80, .09, .025), nz(.08, (1500, 500), .8, seed='land') * env(.08, .001, .02) * .7)


@fx(TINY)
def step_soft():
    return mix(nz(.045, (1700, 800), 1.0, seed='step') * env(.045, .002, .012), thump(170, 95, .04, .012) * .6)


@fx(MID)
def hurt():
    return mix(osc('sq25', [(0, 880), (.05, 620), (.06, 740), (.2, 300)], .2) * env(.2, .001, .11), ln(.06, (9000, 3000)) * env(.06, .0005, .02) * .8)


@fx(MID, .4)
def die():
    a = mix(*[(i * .13, osc('sq50', (S.hz(m), S.hz(m - 1)), .2, (25, 8)) * env(.2, .003, .1) * .5) for i, m in enumerate([74, 70, 67, 62, 58])])
    return mix(a, (.66, ins('tubular', 50, 1.0, .9)), (.66, osc('tri', (110, 70), .8) * env(.8, .01, .3) * .5))


@fx(LOW)
def lowhealth():
    b = lambda m: osc('sq12', S.hz(m), .09) * env(.09, .002, .05)
    return mix(b(81), (.13, b(81) * .8))


@fx(MID, .2)
def pickup():
    return mix(osc('sq50', S.hz(76), .05) * env(.05, .001, .04) * .6, (.05, osc('sq50', S.hz(83), .14) * env(.14, .001, .05) * .6))


@fx(LOW)
def brass():
    # a brass bit: two tiny coin rings a fourth apart
    return mix(ins('triangle', 88, .05, .25), osc('sq25', S.hz(86), .05) * env(.05, .0005, .03) * .5, (.055, osc('sq25', S.hz(91), .22) * env(.22, .0005, .06) * .5), (.055, ins('glock', 91, .2, .3)))


@fx(MID, .3)
def chime():
    return mix(run('glock', [78, 81, 86, 90], .065, .4, .6), run('harp', [66, 69, 74, 78], .065, .4, .4))


@fx(MID, .4)
def shard():
    return mix(run('glass', [74, 81, 86], .09, .5, .6), run('celesta', [86, 93, 98], .09, .4, .4), nz(.6, (3000, 9000), 4, seed='shard') * swell(.6, .3) * .12)


@fx(MID, .2)
def key():
    j = lambda m: ins('glock', m, .12, .5)
    return mix(j(93), (.07, j(98)), (.13, j(95)), (.2, j(101)), ln(.03, 30000, True) * env(.03, .0005, .01) * .2, (.13, ln(.03, 34000, True) * env(.03, .0005, .01) * .2))


# ---- foes ----------------------------------------------------------------------------------------------------

@fx(MID)
def enemy_die():
    return mix(osc('sq25', [(0, 520), (.07, 900), (.3, 140)], .3) * env(.3, .002, .14) * .6, (.05, nz(.34, (3400, 500), 1.0, seed='ed') * env(.34, .02, .1) * 1.0))


@fx(BIG)
def boss_hit():
    return mix(clip(thump(260, 70, .28, .09) * 1.3, 2.), osc('sq50', (190, 85), .22) * env(.22, .001, .09) * .5, ln(.16, (8000, 1800)) * env(.16, .0005, .055) * 1.5, (.004, short(ins('anvill', 55, .2, .35), .06)))


@fx(BIG, .5)
def boss_die():
    p = [mix(ln(.3, (6000 + 900 * (i % 3), 700)) * env(.3, .001, .09), thump(200 - 12 * i, 45, .3, .1)) for i in range(6)]
    return mix(*[(t, x * v) for t, x, v in zip([0, .19, .36, .5, .62, .74], p, [.6, .65, .7, .75, .85, .9])],
               (.95, clip(nz(1.5, (2600, 90), .8, 'lp', 'bd') * env(1.5, .005, .42) * 1.6, 1.5)), (.95, thump(130, 32, 1.2, .4, .08) * 1.2), osc('sq25', (330, 60), 1.0, (60, 11)) * env(1.0, .02, .7) * .25)


@fx(LOW, .3)
def murmur():
    # a voice with the words taken out
    d = .55; t = T(d); src = osc('saw', [(0, 150), (.2, 178), (d, 118)], d, (45, 6))
    y = S._f(src, FS, 'band', (330, 620)) + .5 * S._f(src, FS, 'band', (900, 1250)) * (.5 + .5 * np.sin(TAU * 4.2 * t))
    return y * swell(d, .4, .9) * (.75 + .25 * np.sin(TAU * 9 * t)) + nz(d, 700, 3, seed='mur') * swell(d, .5) * .12


@fx(LOW)
def burr():
    d = .3; t = T(d)
    return mix(ln(d, (5200, 3800), True) * (np.sin(TAU * 34 * t) > 0) * env(d, .004, .2) * .7, osc('sq12', (240, 170), d) * (np.sin(TAU * 34 * t) > 0) * env(d, .004, .2) * .5)


@fx(LOW)
def flap():
    w = lambda s, v: nz(.09, (500, 1500), 1.2, seed=s) * swell(.09, .3) * v
    return mix(w('f1', 1.), (.1, w('f2', .8)), (.2, w('f3', .6)))


@fx(MID)
def spit():
    return mix(osc('sq50', [(0, 260), (.05, 900), (.12, 420)], .12) * env(.12, .001, .06) * .6, nz(.13, (3500, 1200), 1.5, seed='sp') * env(.13, .002, .035) * .9)


@fx(MID)
def growl():
    d = .7; t = T(d); src = osc('saw', [(0, 62), (.25, 88), (d, 54)], d, (70, 13)) + .6 * osc('sq25', [(0, 93), (.25, 130), (d, 80)], d, (50, 17))
    y = S._f(src, FS, 'band', (180, 520)) + .8 * S._f(src, FS, 'band', (650, 1300))
    return clip(y * (1 + .6 * np.sign(np.sin(TAU * 27 * t))) * swell(d, .3, .7), 2.5) + nz(d, 900, 1, seed='gr') * swell(d, .3) * .25


# ---- the world -----------------------------------------------------------------------------------------------

@fx(MID, .5)
def stone():
    return mix(ins('tubular', 57, .9, .7), ins('marimba', 57, .3, .6), ins('glass', 69, .9, .45), thump(180, 110, .1, .03) * .5)


@fx(MID)
def door_open():
    return mix(nz(.42, [(0, 260), (.3, 520), (.42, 300)], 2.5, seed='do') * (.6 + .4 * np.sign(np.sin(TAU * 21 * T(.42)))) * env(.42, .02, rel=.08), osc('saw', [(0, 70), (.42, 96)], .42) * env(.42, .02, rel=.08) * .25, (.4, thump(150, 60, .16, .05) * 1.4))


@fx(MID)
def door_shut():
    return mix(nz(.13, (600, 300), 2, seed='ds') * env(.13, .01) * .6, (.12, thump(170, 48, .3, .08) * 1.6), (.12, ln(.1, (4500, 1200)) * env(.1, .0005, .03) * .9))


@fx(MID)
def unlock():
    c = lambda r, s: ln(.02, r, True) * env(.02, .0003, .005)
    return mix(c(24000, 0) * .7, (.07, c(17000, 0) * .8), (.15, c(11000, 0)), (.15, thump(300, 110, .1, .03)), (.16, ins('anvil', 72, .1, .25)))


@fx(MID, .3)
def chest():
    return mix(nz(.26, (330, 760), 4, seed='ch') * (.5 + .5 * np.sign(np.sin(TAU * 29 * T(.26)))) * env(.26, .01) * .8, (.24, thump(190, 90, .1, .03)), (.27, run('celesta', [74, 78, 81, 86], .055, .35, .7)))


@fx(MID)
def crate():
    # a shove, wood over stone
    d = .3; t = T(d)
    return nz(d, [(0, 300), (.1, 480), (d, 260)], 2, seed='cr') * (.65 + .35 * np.sin(TAU * 38 * t + 3 * np.sin(TAU * 7 * t))) * env(d, .015, rel=.09) + osc('tri', (72, 60), d) * env(d, .01, rel=.09) * .5


@fx(MID)
def plate():
    return mix(ln(.025, (9000, 5000)) * env(.025, .0003, .007) * .6, thump(230, 120, .07, .02), (.075, thump(190, 85, .12, .035) * .8), (.075, ins('woodl', 60, .05, .9)))


@fx(MID)
def lever():
    return mix(ins('woodl', 60, .05, .5), (.05, nz(.09, (900, 1900), 4, seed='lv') * env(.09, .005) * .6), (.14, ins('wood', 60, .05, .6)), (.14, ln(.05, (12000, 5000), True) * env(.05, .0004, .012) * .8), (.14, thump(200, 90, .1, .03)))


@fx(MID, .35)
def secret():
    # the Tidebell shape, very fast: 5 3 2 6 7
    return mix(run('handbell', [81, 78, 76, 83, 85], .085, .3, .6), seq('sq12', [93, 90, 88, 95, 97], .085, .12, .05, .12))


@fx(BIG)
def crack():
    r = S.rng('crack'); y = [(0, ln(.2, (9000, 900)) * env(.2, .0005, .06)), (0, thump(180, 50, .3, .08) * 1.3)]
    for i in range(9):
        t = .1 + .42 * (i / 9) ** 1.1; d = .05; y.append((t, ln(d, (3000 + 5000 * r.random(), 1500)) * env(d, .0005, .014) * (.7 - .055 * i))); y.append((t, thump(260 - 14 * i, 110, .05, .015) * .5))
    return mix(*y)


@fx(BIG, .3)
def explode():
    return mix(clip(nz(1.0, [(0, 6000), (.08, 1800), (1, 110)], .7, 'lp', 'ex') * env(1.0, .001, .24) * 2.2, 1.6), thump(170, 34, .8, .22, .05) * 1.3, ln(.06, 16000) * env(.06, .0003, .02) * .6)


@fx(LOW)
def puffer_place():
    return mix(osc('sq50', (240, 420), .1) * env(.1, .003, .06) * .5, nz(.16, (700, 1500), 1.5, seed='pp') * swell(.16, .4) * .6, (.1, thump(200, 120, .07, .02) * .6))


@fx(MID)
def puffer_hit():
    return mix(osc('tri', [(0, 260), (.06, 620), (.18, 380)], .2) * env(.2, .001, .08), nz(.07, 1300, 1, seed='ph') * env(.07, .001, .02) * .5)


@fx(MID)
def puffer_bounce():
    d = .32
    return osc('soft', [(0, 190), (.1, 640), (.2, 480), (d, 760)], d, (90, 15)) * env(d, .002, .16) + osc('sq25', [(0, 380), (.1, 1280), (d, 1500)], d, (90, 15)) * env(d, .002, .08) * .2


@fx(LOW)
def line_fire():
    return mix(ln(.02, 14000) * env(.02, .0003, .006), nz(.24, (1200, 5200), 3, seed='lf') * env(.24, .004, .1), osc('sq12', (500, 1500), .2) * env(.2, .002, .07) * .2)


@fx(MID)
def line_hit():
    return mix(ins('wood', 60, .05, .8), ins('anvil', 79, .08, .3), thump(330, 150, .06, .018))


@fx(LOW)
def line_reel():
    d = .4; return mix(*[(t, ln(.016, 9000 + 900 * i, True) * env(.016, .0003, .005) * .8) for i, t in enumerate(np.linspace(0, .33, 12))], nz(d, (900, 2600), 4, seed='lr') * swell(d, .7) * .35)


@fx(MID)
def bellows():
    d = .42; return nz(d, [(0, 420), (.12, 1500), (d, 500)], 1.0, seed='be') * env(d, .03, .16) + osc('hollow', (105, 78), d) * env(d, .02, .12) * .45


@fx(MID)
def bellows_jump():
    return mix(nz(.34, [(0, 500), (.08, 2800), (.34, 900)], 1.0, seed='bj') * env(.34, .006, .11), osc('sq25', (200, 880), .26) * env(.26, .003, .14) * .35, thump(170, 70, .12, .04) * .7)


@fx(LOW)
def salt():
    r = S.rng('salt'); return mix(*[(t, ln(.014, 26000 - 9000 * r.random()) * env(.014, .0005, .004) * (.4 + .6 * r.random())) for t in np.sort(r.random(26)) * .24], nz(.28, 6500, 1.5, seed='sa') * swell(.28, .25) * .35)


@fx(MID, .2)
def salt_set():
    return mix(short(run('glass', [86, 93], .05, .2, .5), .15, .1), nz(.2, (3000, 9000), 3, seed='ss') * swell(.2, .7) * .5, (.12, ins('triangle', 90, .1, .3)), (.12, thump(260, 170, .06, .02) * .6))


@fx(MID)
def salt_break():
    r = S.rng('sb'); return mix(ln(.06, (24000, 9000)) * env(.06, .0004, .018), *[(.01 + .24 * r.random(), short(ins('glass', 84 + int(r.integers(0, 16)), .05, .3), .06)) for _ in range(7)], nz(.26, (8000, 3500), 1.5, seed='sbr') * env(.26, .002, .07) * .6)


# ---- the Remembrancer, Cob, water, fire, weather ----------------------------------------------------------------

@fx(MID, .3)
def rem_start():
    return mix(ln(.02, 9000, True) * env(.02, .0005, .006) * .5, run('musicbox', [81, 86, 88], .07, .3, .7), osc('soft', (220, 440), .3) * swell(.3, .7) * .3)


@fx(TINY)
def rem_tick():
    return mix(ins('wood', 72, .03, .5), osc('sq12', 1900, .02) * env(.02, .0005, .006) * .5)


@fx(MID, .2)
def rem_back():
    # the music box again, turned backwards, over a tape-like glide
    a = run('musicbox', [81, 86, 88, 93], .08, .3, .8)[:int(.62 * FS)][::-1]
    return mix(a * np.minimum(1, np.arange(len(a)) / 600), osc('sq25', [(0, 1400), (.6, 210)], .6, (120, 19)) * swell(.6, .6) * .22, nz(.6, (5000, 700), 3, seed='rb') * swell(.6, .6) * .4)


@fx(MID, .3)
def echo_out():
    return mix(ins('ooh', 74, .3, .5), ins('ooh', 81, .3, .35), run('glass', [81, 78, 74], .1, .3, .4), nz(.6, (3500, 700), 4, seed='eo') * env(.6, .02, .2) * .35)


@fx(LOW)
def cob_out():
    # Cob the crab: hollow little clacks and a chirp
    return mix(ins('wood', 74, .03, .5), (.055, ins('wood', 79, .03, .5)), (.1, osc('sq25', (900, 1500), .08) * env(.08, .002, .05) * .4))


@fx(MID)
def cob_pinch():
    return mix(ln(.02, 20000) * env(.02, .0003, .005) * .6, ins('clap', 60, .05, .4), ins('wood', 84, .05, .7), (.035, ins('wood', 88, .05, .6)))


@fx(LOW)
def cob_back():
    return mix(osc('sq25', (1400, 800), .08) * env(.08, .002, .05) * .4, (.08, ins('wood', 79, .03, .5)), (.135, ins('wood', 72, .03, .5)))


@fx(MID)
def water_splash():
    r = S.rng('spl'); y = [nz(.5, [(0, 900), (.06, 3000), (.5, 1100)], .8, seed='ws') * env(.5, .004, .13), thump(210, 90, .12, .04) * .6]
    for i in range(7):
        f = 500 + 900 * r.random(); y.append((.09 + .35 * r.random(), osc('sin', (f, f * 1.8), .05) * env(.05, .003, .02) * .35))
    return mix(*y)


@fx(TINY)
def swim():
    d = .34; return mix(nz(d, [(0, 500), (.15, 1300), (d, 450)], 1.2, seed='sw') * swell(d, .35), (.16, osc('sin', (340, 640), .06) * env(.06, .004, .025) * .4))


@fx(MID)
def lava_hiss():
    return mix(nz(.9, (7000, 2600), .9, seed='lh') * env(.9, .008, .28), *[(t, osc('sin', (f, f * 1.7), .07) * env(.07, .003, .03) * .5) for t, f in [(.03, 130), (.17, 170), (.3, 120), (.47, 150)]])


@fx(MID)
def fall():
    d = .75; return osc('sq25', (1250, 170), d, (18, 9)) * env(d, .004, rel=.25) * .5 + osc('tri', (625, 85), d) * env(d, .004, rel=.25) * .5


@fx(LOW)
def wind_gust():
    d = 1.5; return nz(d, [(0, 320), (.5, 900), (.9, 620), (d, 280)], 3.2, seed='wg') * np.maximum(swell(d, .4, 1.2), .12 * (T(d) < .4)) + nz(d, [(0, 900), (.6, 2100), (d, 800)], 6, seed='wh') * swell(d, .5, 2) * .3


@fx(LOW)
def vane_spin():
    # an iron vane squeaking round
    d = .6; t = T(d); g = np.abs(np.sin(np.pi * np.cumsum(9 - 7 * t / d) / FS))
    return osc('sq12', [(0, 1300), (d, 900)], d, (170, 8)) * g ** 3 * env(d, .004, rel=.12) * .5 + nz(d, (1800, 700), 2, seed='vs') * g * env(d, .01, rel=.15) * .6


def _tide(up):
    d = 2.6; n = nz(d, [(0, 260), (d, 1500)] if up else [(0, 1500), (d, 260)], .8, seed='td' + str(up)) * swell(d, .72 if up else .25, 1.1)
    t = T(d); N = [50, 57, 62, 66, 69] if up else [69, 66, 62, 57, 50]
    return mix(n * (.8 + .2 * np.sin(TAU * 1.7 * t)), run('tubular', N, .3, .7, .38), osc('tri', (55, 110) if up else (110, 55), d) * swell(d, .5) * .4)


@fx(MID, .4)
def tide_low():
    return _tide(False)


@fx(MID, .4)
def tide_high():
    return _tide(True)


@fx(MID, .4)
def warp():
    d = .9; return mix(osc('sq25', [(0, 260), (d, 2100)], d, (260, 13)) * swell(d, .6) * .3, run('celesta', [62, 69, 74, 78, 81, 86, 90, 93], .085, .25, .5), nz(d, (600, 7000), 3, seed='wa') * swell(d, .75) * .4)


# ---- menus and talk ----------------------------------------------------------------------------------------------

@fx(LOW, .15)
def menu_open():
    return mix(ins('harp', 74, .15, .6), (.045, ins('harp', 81, .2, .6)), nz(.09, (1800, 3800), 1.5, seed='mo') * swell(.09, .4) * .35)


@fx(TINY)
def menu_move():
    return osc('sq50', 740, .03) * env(.03, .001, .014) + ins('wood', 66, .03, .25)[:int(.03 * FS)]


@fx(LOW)
def menu_ok():
    return mix(osc('sq50', S.hz(81), .045) * env(.045, .001, .04) * .5, (.045, osc('sq50', S.hz(86), .12) * env(.12, .001, .045) * .5), (.045, ins('glock', 86, .1, .3)))


@fx(LOW)
def menu_back():
    return mix(osc('sq50', S.hz(81), .045) * env(.045, .001, .04) * .5, (.045, osc('sq50', S.hz(74), .1) * env(.1, .001, .04) * .5))


@fx(LOW)
def menu_no():
    b = osc('sq50', 155.6, .075) * env(.075, .001) + osc('sq50', 164.8, .075) * env(.075, .001)
    return mix(b, (.1, b))


@fx(TINY)
def text_a():
    return osc('sq50', (640, 700), .032) * env(.032, .002, .02)


@fx(TINY)
def text_b():
    return osc('tri', (300, 270), .042) * env(.042, .002, .028) + osc('sq50', (300, 270), .042) * env(.042, .002, .015) * .2


@fx(TINY)
def text_c():
    return osc('sq12', (1150, 1320), .028) * env(.028, .002, .017)


@fx(MID, .4)
def save():
    return mix(run('musicbox', [74, 78, 81, 86], .11, .5, .7), (.33, ins('handbell', 74, .6, .35)), ins('strings', 62, .5, .2))


# ---- fire, ice, bells, voices of the end -------------------------------------------------------------------------

@fx(MID)
def fire_lit():
    r = S.rng('fl'); return mix(nz(.6, [(0, 400), (.12, 1900), (.6, 700)], .8, seed='fl') * env(.6, .05, .16), *[(.1 + .45 * r.random(), ln(.012, 15000) * env(.012, .0003, .003) * .6) for _ in range(9)])


@fx(LOW)
def fire_out():
    return mix(nz(.5, (5500, 900), 1.1, seed='fo') * env(.5, .003, .12), thump(150, 80, .1, .03) * .5)


@fx(MID)
def ice_crack():
    r = S.rng('ic'); y = [(0, ln(.05, (30000, 12000), True) * env(.05, .0003, .012)), (0, ins('glass', 91, .1, .5))]
    for i, t in enumerate([.05, .09, .16, .2, .29]):
        y += [(t, ln(.03, (34000 - 3000 * i, 14000)) * env(.03, .0003, .007) * (.9 - .13 * i)), (t, osc('sin', (2600 - 280 * i, 1500), .06) * env(.06, .0005, .015) * .5)]
    return mix(*y)


@fx(LOW, .3)
def bell_small():
    return ins('handbell', 86, .8, .8)


@fx(MID, .5)
def bell_mid():
    return mix(ins('tubular', 69, 1.3, .8), ins('handbell', 69, 1.0, .3))


@fx(MID, .5)
def vane_magic():
    # his conducting: a bell heard backwards, with the wrong third inside it
    b = mix(ins('tubular', 67, .5, .7), ins('tubular', 70, .5, .5), ins('tubular', 73, .5, .4))[:int(.55 * FS)][::-1].copy()
    b[:300] *= np.linspace(0, 1, 300)
    return mix(b * np.exp((T(.55)[:len(b)] - .55) * 3), (.55, ins('handbell', 79, .4, .5)), (.55, thump(120, 60, .2, .06) * .8), osc('reed', (110, 220), .55, (30, 12)) * swell(.55, .8) * .4)


@fx(BIG, .6)
def lull_roar():
    d = 1.8; t = T(d); src = osc('saw', [(0, 48), (.5, 82), (d, 38)], d, (110, 7)) + osc('saw', [(0, 51), (.5, 86), (d, 41)], d, (90, 9)) + .5 * osc('saw', [(0, 143), (.5, 262), (d, 110)], d, (60, 11))
    y = sum(S._f(src, FS, 'band', b) * g for b, g in [((90, 260), 1.), ((420, 800), 1.1), ((1200, 1900), .6)])
    return clip(y * swell(d, .3, .7) * (1 + .4 * np.sin(TAU * 19 * t)), 2.2) + nz(d, [(0, 400), (.5, 1600), (d, 250)], 1, seed='roar') * swell(d, .3) * .6 + mix(ins('murk', 38, 1.2, .6), np.zeros(len(t)))[:len(t)]


@fx(BIG, .4)
def thunder():
    d = 2.4; t = T(d); r = S.rng('th'); k = np.interp(t, np.linspace(0, d, 26), r.uniform(.45, 1, 26))
    return mix(ln(.09, (18000, 5000)) * env(.09, .0005, .03) * .7, clip(nz(d, [(0, 1500), (.3, 420), (d, 80)], .7, 'lp', 'thu') * k * env(d, .003, .62) * 2., 1.5), nz(d, 700, .8, seed='thv') * k ** 2 * env(d, .01, .3) * .5)


@fx(TINY, .4)
def drip():
    return mix(osc('sin', [(0, 1050), (.012, 820), (.05, 1750)], .055) * env(.055, .001, .022), (.06, osc('sin', (1500, 2100), .03) * env(.03, .001, .01) * .35))


@fx(LOW, .2)
def bird():
    c = lambda a, b, d: osc('sin', [(0, a), (d * .4, b), (d, a * .92)], d) * swell(d, .4, .7)
    return mix(c(2600, 3500, .08), (.12, c(2900, 3800, .07)), (.21, osc('sin', 3150, .22, (260, 26)) * swell(.22, .3, .8) * .8))


@fx(MID, .6)
def foghorn():
    d = 1.9; f = [(0, 80), (.2, 87.3), (1.5, 87.3), (d, 76)]; src = osc('reed', f, d) + .7 * osc('saw', [(a, b * 1.498) for a, b in f], d) + .5 * osc('sq50', [(a, b * .5) for a, b in f], d)
    return S._f(src, FS, 'low', 900) * env(d, .16, rel=.45)


# ---- underfoot: one per kind of ground, all short and soft because they repeat -----------------------------------

@fx(TINY)
def step_grass():
    return mix(nz(.06, (3600, 2200), .9, seed='sg1') * swell(.06, .3, 1.2), (.018, nz(.04, 5200, 1.2, seed='sg2') * env(.04, .004, .012) * .4), thump(150, 90, .03, .01) * .25)


@fx(TINY)
def step_stone():
    return mix(ln(.02, (21000, 9000)) * env(.02, .0004, .005) * .8, osc('sin', (980, 700), .03) * env(.03, .0005, .008) * .35, thump(260, 130, .035, .01) * .7)


@fx(TINY)
def step_sand():
    return nz(.085, [(0, 2500), (.03, 4200), (.085, 1900)], .7, seed='sd') * swell(.085, .35, 1.4) + nz(.085, 700, .8, seed='sd2') * env(.085, .006, .02) * .35


@fx(TINY)
def step_snow():
    # the crust gives, then packs: two crunches made of grains
    d = .11; g = np.repeat(S.rng('snow').uniform(0, 1, int(d * 900) + 1) ** 2, int(np.ceil(FS / 900)))[:int(d * FS)]
    return nz(d, [(0, 1500), (.05, 2800), (d, 1700)], 1.1, seed='sn')[:len(g)] * g * (swell(d, .25, 1.2) + .7 * np.roll(swell(d, .3, 2.), int(.05 * FS)))[:len(g)]


@fx(LOW)
def step_boards():
    # hollow, with a loose nail: the sound the Vergers listen for
    return mix(thump(205, 128, .13, .035) * 1.1, osc('tri', (415, 380), .08) * env(.08, .001, .02) * .45, ln(.012, 9000) * env(.012, .0004, .004) * .5,
               (.055, osc('sq12', [(0, 610), (.05, 760), (.11, 690)], .11) * swell(.11, .4) * (.5 + .5 * np.sin(TAU * 62 * T(.11))) * .10))


@fx(TINY - 4)
def step_rug():
    return mix(thump(135, 80, .07, .018), nz(.06, (900, 450), .8, seed='rug') * swell(.06, .3) * .35)


@fx(TINY)
def step_wade():
    return mix(nz(.13, [(0, 700), (.05, 2100), (.13, 900)], 1.4, seed='wa') * swell(.13, .35, 1.2), (.05, osc('sin', (420, 980), .05) * swell(.05, .5) * .3), (.1, osc('sin', (560, 1250), .035) * swell(.035, .5) * .2))


# ---- things that give way, warn, or count ----------------------------------------------------------------------

@fx(LOW)
def cut_grass():
    return mix(nz(.12, [(0, 5200), (.04, 3000), (.12, 1800)], .9, seed='cg') * env(.12, .001, .035), *[(.03 + .028 * i, nz(.035, 4300 - 500 * i, 1.6, seed=f'cg{i}') * swell(.035, .3) * (.5 - .09 * i)) for i in range(4)])


@fx(MID)
def pot():
    r = S.rng('pot'); L = [ln(.03, (24000, 9000)) * env(.03, .0004, .009), thump(480, 210, .08, .02) * .7]
    for i in range(7):
        f = r.uniform(1500, 3600); L.append((r.uniform(.01, .2) + .006 * i, (osc('sin', (f, f * .97), .06) + .4 * osc('sin', f * 1.53, .06)) * env(.06, .0005, r.uniform(.01, .02)) * r.uniform(.25, .5)))
    return mix(*L)


@fx(LOW)
def bump():
    return mix(thump(175, 88, .1, .028), ln(.015, 5000) * env(.015, .0005, .005) * .35)


@fx(MID)
def alert():
    # something has seen you: up a tritone, his interval
    return mix(osc('sq25', S.hz(74), .06) * env(.06, .001) * .6, (.065, (osc('sq25', S.hz(80), .3, (25, 11)) + .5 * osc('sq50', S.hz(68), .3)) * env(.3, .001, .16) * .7), ln(.01, 22000) * env(.01, .0003, .004) * .5)


@fx(LOW)
def tick():
    return mix(ln(.008, 26000) * env(.008, .0002, .002), osc('sin', (2350, 2200), .035) * env(.035, .0005, .008) * .6, thump(620, 480, .025, .006) * .4)


@fx(MID)
def shutter():
    # iron bars dropping: the room is closed until it is won
    return mix(ln(.17, (3800, 6800), True) * swell(.17, .8) * .25, (.16, thump(150, 58, .22, .06, .03) * 1.3), (.16, ln(.09, (9000, 2200)) * env(.09, .0005, .025) * .8), (.165, short(ins('anvill', 48, .2, .45), .07)), (.25, short(ins('anvill', 50, .1, .18), .04)))


@fx(LOW)
def count():
    return osc('sq12', (S.hz(93), S.hz(93)), .035) * env(.035, .0008, .014)


@fx(LOW)
def refill():
    return mix(ins('handbell', 86, .22, .5), osc('sq25', S.hz(86), .07) * env(.07, .001, .03) * .3)


@fx(LOW)
def equip():
    return mix(nz(.06, (1800, 3600), 1.3, seed='eq') * swell(.06, .4) * .6, (.045, osc('sq25', S.hz(79), .05) * env(.05, .001, .03) * .5), (.09, osc('sq25', S.hz(86), .12) * env(.12, .001, .05) * .55), (.09, short(ins('handbell', 86, .1, .3), .05)))


@fx(MID)
def shoot():
    return mix(osc('sq25', (1250, 260), .14) * env(.14, .001, .06) * .55, nz(.14, (4200, 900), 1.4, seed='sh') * env(.14, .001, .04) * .8)


@fx(LOW)
def slide():
    d = .55
    return nz(d, [(0, 2600), (.12, 4300), (d, 2300)], 2.4, seed='sl') * swell(d, .25, .8) + osc('sin', [(0, 1500), (.15, 1900), (d, 1250)], d, (35, 13)) * swell(d, .3) * .12


@fx(MID)
def pour():
    # molten metal running into a mould: thick bubbles under a hiss
    d = 1.3; r = S.rng('pour'); t = T(d)
    L = [nz(d, [(0, 500), (.3, 900), (d, 1500)], .9, seed='po') * swell(d, .4, .7) * .8, osc('saw', (58, 96), d, (60, 9)) * swell(d, .5, .8) * .3]
    for i in range(13):
        f = r.uniform(130, 240) * (1 + .5 * i / 13); L.append((.05 + i * .088 + r.uniform(0, .04), osc('sin', (f, f * 1.9), .08) * swell(.08, .4) * r.uniform(.4, .8)))
    L.append((d - .15, nz(.5, (5200, 2600), .8, seed='poh') * env(.5, .02, .14) * .5))
    return mix(*L)


# ---- places and scenes -------------------------------------------------------------------------------------------

def _creak(d, f, rate, seed):
    """Wood under load: it sticks and slips, so it is a train of clicks ringing in two plank resonances."""
    r = S.rng(seed); n = int(d * FS); ph = np.cumsum(path(rate, d) * (1 + .22 * np.interp(np.arange(n), np.linspace(0, n, 24), r.uniform(-1, 1, 24)))) / FS
    x = np.zeros(n); i = np.flatnonzero(np.diff(np.floor(ph)) > 0); x[i] = r.uniform(.45, 1, len(i))
    fc = path(f, d); y = np.zeros(n)
    for k, g, q in ((1., 1., .010), (2.37, .55, .006), (4.1, .25, .003)):
        w = int(q * 6 * FS); tt = np.arange(w) / FS
        for j in i:
            m = min(w, n - j); y[j:j + m] += x[j] * g * np.sin(TAU * fc[j] * k * tt[:m]) * np.exp(-tt[:m] / q)
    return y


@fx(LOW, .5)
def ship_creak():
    a = _creak(1.15, [(0, 330), (.5, 470), (1.15, 290)], [(0, 24), (.45, 78), (1.15, 15)], 'cr1') * swell(1.15, .45, .7)
    b = _creak(.55, [(0, 520), (.55, 610)], [(0, 40), (.3, 95), (.55, 50)], 'cr2') * swell(.55, .5) * .4
    return mix(a, (.95, b), thump(74, 52, .5, .16, .1) * .25)


@fx(BIG, .5)
def ship_tilt():
    # the whole hull goes over: a long groan sliding down, things rolling across the floor, water after them
    d = 1.9; t = T(d); src = osc('saw', [(0, 92), (.5, 118), (d, 49)], d, (50, 5)) + .6 * osc('saw', [(0, 139), (.5, 171), (d, 73)], d, (60, 6))
    hull = S._f(src, FS, 'band', (110, 420)) * swell(d, .35, .7)
    wood = _creak(1.6, [(0, 380), (.7, 300), (1.6, 210)], [(0, 30), (.6, 110), (1.6, 26)], 'ti') * swell(1.6, .4, .7)
    roll = ln(1.1, (900, 2600)) * swell(1.1, .7) * (.6 + .4 * np.sign(np.sin(TAU * np.cumsum(path((7, 15), 1.1)) / FS))) * .4
    return mix(clip(hull, 2.) * .9, wood * .7, (.45, roll), (1.5, thump(110, 42, .5, .13, .04) * 1.2), (1.5, ln(.12, (8000, 2000)) * env(.12, .0006, .035) * .6), (1.35, nz(1., [(0, 500), (.35, 1700), (1., 500)], .8, seed='tiw') * swell(1., .3, 1.) * .55))


@fx(LOW)
def geyser_warn():
    r = S.rng('gw'); L = [nz(.9, (240, 420), 1.2, seed='gw') * swell(.9, .8, 1.) * .5]
    t = 0.
    for i in range(9):
        f = r.uniform(190, 300) * (1 + i * .06); L.append((t, osc('sin', (f, f * 2.1), .09) * swell(.09, .45) * (.4 + .06 * i))); t += .15 * .9 ** i * r.uniform(.8, 1.2)
    return mix(*L)


@fx(BIG, .3)
def geyser():
    d = 1.5
    return mix(thump(120, 46, .35, .1, .04) * 1.2, clip(nz(d, [(0, 500), (.1, 2600), (.7, 3400), (d, 1500)], .6, seed='ge') * env(d, .02, None, .55, .8) * 1.6, 1.4), nz(d, [(0, 200), (.2, 600), (d, 260)], .8, seed='ge2') * env(d, .015, .5) * .9, osc('sin', [(0, 180), (.35, 720), (d, 420)], d, (80, 15)) * swell(d, .2) * .12,
               *[(.9 + .09 * i, nz(.06, 2900 - 250 * i, 1.8, seed=f'gd{i}') * swell(.06, .3) * (.35 - .04 * i)) for i in range(6)])


@fx(MID, .25)
def rope_snap():
    # fibres going one by one, then the crack and the loose end whipping past
    r = S.rng('rs'); L = [_creak(.3, (420, 760), (45, 170), 'rs') * swell(.3, .8) * .5]
    L += [(.05 + .055 * i, ln(.012, 15000 + 1500 * i) * env(.012, .0003, .004) * r.uniform(.25, .45)) for i in range(4)]
    L += [(.3, ln(.05, (24000, 7000)) * env(.05, .0003, .013) * 1.2), (.3, thump(390, 120, .12, .03) * .9), (.33, nz(.28, [(0, 3400), (.1, 1500), (.28, 700)], 2., seed='rw') * swell(.28, .25, 1.2) * .7)]
    return mix(*L)


@fx(MID, .3)
def book_snap():
    return mix(nz(.09, (1100, 3400), 1.2, seed='bk') * swell(.09, .8, 1.4) * .35, (.085, ln(.035, (17000, 5000)) * env(.035, .0003, .01) * 1.), (.085, thump(255, 96, .16, .042) * 1.3), (.085, nz(.16, (900, 400), .9, seed='bk2') * env(.16, .001, .045) * .7))


@fx(LOW, .3)
def beam_hum():
    # the light swinging past: play it once each time the beam comes round
    d = 1.6; f = [(0, S.hz(50) * .985), (.8, S.hz(50) * 1.01), (d, S.hz(50) * .985)]
    y = osc('soft', f, d) + .6 * osc('sq12', [(a, b * 2) for a, b in f], d, (12, 4)) * .5 + .4 * osc('sin', [(a, b * 6) for a, b in f], d, (18, 5))
    return y * swell(d, .5, 1.2) * (.82 + .18 * np.sin(TAU * 21 * T(d))) + nz(d, [(0, 1500), (.8, 5200), (d, 1500)], 3, seed='bh') * swell(d, .5, 2.) * .22


@fx(LOW)
def sheep():
    d = .72; t = T(d); w = np.sin(TAU * np.cumsum(path((8.5, 7), d)) / FS)
    src = osc('saw', [(0, 300), (.08, 345), (.5, 325), (d, 262)], d, (55, 8)) + .25 * nz(d, 1500, .6, seed='baa')
    y = S._f(src, FS, 'band', (520, 980)) + .75 * S._f(src, FS, 'band', (1500, 2300)) + .15 * S._f(src, FS, 'band', (200, 420))
    return y * (.62 + .38 * w * np.minimum(1, t / .12)) * env(d, .03, rel=.2)


@fx(MID, .4)
def cheer():
    # a village green, not a stadium: sixteen voices, a few whistles, hands
    d = 1.9; r = S.rng('cheer'); L = []
    for i in range(16):
        q = r.uniform(.9, 1.45); f = r.choice([165, 196, 220, 294, 330, 392]) * r.uniform(.96, 1.05); u = r.uniform(1.12, 1.35)
        src = osc('saw', [(0, f), (q * .3, f * u), (q, f * r.uniform(.8, 1.))], q, (r.uniform(20, 60), r.uniform(4, 7)))
        k = r.uniform(.88, 1.15); y = S._f(src, FS, 'band', (560 * k, 960 * k)) + .5 * S._f(src, FS, 'band', (1050 * k, 1500 * k))
        L.append((r.uniform(0, .4), y * swell(q, r.uniform(.2, .4), .8) * r.uniform(.6, 1.)))
    L.append(nz(d, [(0, 900), (.5, 1500), (d, 900)], .7, seed='chn') * swell(d, .3, .8) * .5)
    L += [(a, osc('sin', [(0, 1700), (.12, 2500), (.32, 1900)], .32, (30, 14)) * swell(.32, .4, .7) * .22) for a in (.35, .95)]
    L += [(r.uniform(.25, 1.75), nz(.03, r.uniform(1100, 1900), 1.3, seed=f'cl{i}') * env(.03, .0006, .008) * r.uniform(.5, 1.)) for i in range(26)]
    return mix(*L)


@fx(LOW)
def kite_flutter():
    # taut cloth: a beat that quickens in the gust and lets go
    d = .95; p = np.cumsum(path([(0, 13), (.45, 29), (d, 15)], d)) / FS
    return nz(d, [(0, 700), (.45, 1700), (d, 800)], .9, seed='kf') * (np.abs(np.sin(np.pi * p)) ** 3) * swell(d, .45, .7) + nz(d, (2600, 3600), 2., seed='kf2') * swell(d, .5, 1.3) * .18


# ---- the six voices that break his silence (last fight, movement 3) ---------------------------------------------------
# Each is one person: the instrument of their voice, a sung vowel under it, and a call that comes to rest on the note of
# their own bell. In order they spell the peal: D B A E F# and Old Mercy's G.

def _voice(name, notes, sing=.4, bell=None, under=0):
    L = []
    for t, m, d, v in notes:
        L.append((t, ins(name, m, d, v)))
        if sing and d > .5:
            y = ins('choir', m + under, d, v * sing); L.append((t, y))
    if bell:
        L.append((notes[-1][0], ins(bell[0], bell[1], 2.2, bell[2])))
    return mix(*L)


@fx(MID, .6)
def voice_wren():
    return _voice('recorder', [(0, 71, .16, .6), (.17, 72, .16, .65), (.34, 74, 1.9, .85)])


@fx(MID, .6)
def voice_hesper():
    return _voice('clarinet', [(0, 67, .32, .6), (.34, 69, .3, .65), (.66, 71, 1.9, .85)])


@fx(MID, .6)
def voice_aldous():
    return _voice('glass', [(0, 74, .5, .6), (.5, 71, .45, .6), (.95, 69, 1.9, .9)], .5)


@fx(MID, .6)
def voice_marl():
    # she does not sing, she hammers
    return _voice('dulcimer', [(0, 71, .3, .7), (.22, 74, .3, .75), (.44, 76, 1.6, 1.), (.88, 76, 1.2, .6), (1.1, 76, 1.2, .7), (1.54, 76, 1.4, .9)], .22, under=-12)


@fx(MID, .6)
def voice_maud():
    return _voice('flute', [(0, 74, .4, .6), (.42, 76, .2, .65), (.64, 78, 2., .85)])


@fx(BIG, .6)
def voice_osk():
    return _voice('cello', [(0, 50, .45, .7), (.48, 47, .45, .7), (.96, 43, 2.3, 1.)], .45, ('greatbell', 43, .8), 12)


# ---- found when the design was held against the list of effects -------------------------------------------------

@fx(BIG, .5)
def boss_wake():
    # a boss shows itself: a breath in, then a cry over a struck low bell; play it at another pitch for every boss
    d = 1.5; t = T(d); src = osc('saw', [(0, 70), (.3, 148), (.7, 124), (d, 58)], d, (80, 9)) + .7 * osc('saw', [(0, 105), (.3, 209), (.7, 186), (d, 87)], d, (70, 11))
    y = S._f(src, FS, 'band', (140, 520)) + 1.3 * S._f(src, FS, 'band', (700, 1700))
    cry = clip(y * swell(d, .25, .7) * (1 + .35 * np.sin(TAU * 23 * t)), 2.2)
    return mix(nz(.35, [(0, 500), (.35, 2200)], 1.2, seed='bw') * swell(.35, .85) * .4, (.28, cry), (.28, thump(120, 40, .5, .16) * .9), (.28, ins('tubular', 45, 1.4, .6)))


@fx(MID, .2)
def chain():
    # a weight on a chain moves by one step: four links over a pulley, then the load settles
    link = lambda i: mix(osc('sq25', (1900 + 170 * (i % 2), 1500), .05) * env(.05, .0004, .010) * .4, ln(.03, (15000, 6000), True) * env(.03, .0003, .008) * .7)
    return mix(*[(.075 * i, link(i) * (.7 + .1 * i)) for i in range(4)], (.31, thump(170, 82, .16, .05) * .8), (.31, ins('woodl', 48, .1, .4)))


@fx(MID, .2)
def vane_turn():
    # a wind vane swings round on a dry pin and clicks into its new place
    return mix(_creak(.42, [(0, 900), (.25, 1250), (.42, 1020)], [(0, 50), (.22, 165), (.42, 60)], 'vt') * swell(.42, .5, .8) * .8,
               nz(.4, (700, 1700), 1.5, seed='vt') * swell(.4, .6) * .3, (.4, ln(.03, (12000, 4000)) * env(.03, .0003, .009) * .8), (.4, thump(310, 170, .09, .025) * .6))


@fx(MID, .6)
def mirror():
    # through the glass: a run up, and the same run answered backwards from the other side
    up = [74, 78, 81, 85, 88]
    return mix(run('glass', up, .05, .4, .6), (.27, run('celesta', up[::-1], .05, .35, .4)), nz(.55, [(0, 2500), (.27, 8000), (.55, 2500)], 3, seed='mi') * swell(.55, .5) * .25)


@fx(MID, .1)
def spark():
    # the Ember ribbon throws a spark on the third swing
    return mix(osc('sq12', [(0, 700), (.05, 1900), (.22, 900)], .22, (60, 40)) * env(.22, .002, .08) * .4, nz(.26, [(0, 5200), (.26, 1400)], 1.2, seed='sp') * env(.26, .001, .08) * .9)


# ---- Thornwick: the singing mushrooms ------------------------------------------------------------------------

def _sung(m, d, glide, formants, vib, breath, seed):
    """A small throat: a rich reed through three fixed mouth resonances, so the vowel stays while the note moves."""
    f = [(t, S.hz(m) * 2 ** (c / 12)) for t, c in glide]
    src = osc('saw', f, d, vib) * .7 + osc('sq25', f, d, vib) * .3
    y = sum(S._f(src, FS, 'band', (c * .84, c * 1.19)) * g for c, g in formants)
    y = y / np.sqrt(np.mean(y ** 2)) * .3
    return y + nz(d, formants[1][0], 2, seed=seed) * breath


@fx(LOW, .5)
def singcap_high():
    # the tall blue one: a clear "ee", scooped up into the note, then held; two rounds of its picture
    d = 1.1; t = T(d)
    y = _sung(83, d, [(0, -3), (.09, 0), (d, 0)], [(1000, 1.), (2050, .6), (3100, .4)], (14, 5.6), .02, 'sh')
    y = y + osc('sin', S.hz(83), d, (14, 5.6)) * .12
    return y * env(d, .03, None, 0, .3) * (.8 + .2 * np.exp(-t / .2))


@fx(LOW, .5)
def singcap_low():
    # the squat plum one: a round "oh" that sinks into the note; its body is in the overtones, which a phone can play
    d = 1.1; t = T(d)
    y = _sung(55, d, [(0, 2.5), (.2, 0), (.8, 0), (d, -1.5)], [(480, 1.), (880, .9), (1900, .22)], (16, 3.4), .02, 'sl')
    return y * env(d, .06, None, 0, .32) * (.8 + .2 * np.exp(-t / .25))


# ---- the mill, the crow, the scarecrow -----------------------------------------------------------------------

@fx(TINY, .3, 8.)
def mill_wheel():
    # one turn of the wheel in props.gd: a board goes in every second, the heavy pale one at 1.17 s; loops
    L = []; r = S.rng('mwheel')
    for k in range(8):
        t = 1 / 6 + k; big = k == 1; v = r.uniform(.8, 1.); u = r.uniform(.92, 1.08)
        d = .6 if big else .42
        L.append((t, nz(d, [(0, 900 * u), (.07, 2100 * u), (d, 700 * u)], .9, seed=f'mw{k}') * env(d, .025, .16 if big else .11) * v * (1.25 if big else 1.)))
        if big:
            L.append((t, thump(150, 85, .3, .08) * .5))
        for j in range(3):                         # drops running off the boards that come up
            f = r.uniform(900, 1900)
            L.append((t + r.uniform(.42, .85), osc('sin', [(0, f), (.05, f * 1.5)], .05) * env(.05, .002, .016) * r.uniform(.05, .13)))
    for t, d, a, b, v in ((.62, .5, 520, 610, .95), (2.66, .36, 610, 540, .55), (4.58, .55, 480, 590, .8), (6.64, .4, 570, 500, .6)):
        L.append((t, _creak(d, [(0, a), (d, b)], [(0, 26), (d * .6, 58), (d, 24)], f'mw{t}') * swell(d, .5, .8) * v))
    e = 1.; bed = nz(8 + e, 620, .6, seed='mwbed') * .3; w = int(e * FS); q = np.linspace(0, np.pi / 2, w)
    bed[:w] *= np.sin(q); bed[-w:] *= np.cos(q)    # the end of the water runs under its own beginning
    L.append((0., bed))
    return mix(*L)


def _caw(d, f0, seed):
    f = [(0, f0 * .82), (d * .22, f0), (d * .6, f0 * .94), (d, f0 * .68)]; t = T(d); r = S.rng('caw' + seed)
    jit = np.interp(t, np.linspace(0, d, 60), r.uniform(-1, 1, 60)); rasp = 1 - .55 * (np.sin(TAU * np.cumsum(82 + 16 * jit) / FS) > .1)
    src = clip(osc('saw', f, d, (45, 31)), 2.5) * rasp + nz(d, 1700, .8, seed='caw' + seed) * .5 * rasp
    y = S._f(src, FS, 'band', (900, 1500)) + S._f(src, FS, 'band', (1900, 2700)) * .7 + S._f(src, FS, 'band', (400, 700)) * .25
    return y * env(d, .014, None, 0, d * .35)


@fx(LOW, .15)
def crow():
    # two short caws, the second lower and shorter
    return mix(_caw(.25, 560, 'a'), (.33, _caw(.2, 520, 'b') * .8))


@fx(TINY)
def crow_wing():
    # one beat of a stiff wing: a push of air and the feathers' edge; the game repeats it
    return mix(nz(.17, [(0, 420), (.06, 1150), (.17, 480)], 1.3, seed='cw') * swell(.17, .32, 1.3),
               (.015, nz(.09, (3600, 2200), 1.4, seed='cx') * env(.09, .012, .028) * .35), thump(170, 95, .1, .03) * .3)


@fx(LOW)
def straw():
    # dry stalks: a crowd of tiny snaps, thick at the blow and thinning out, with no note in it
    d = .42; r = S.rng('straw'); n = int(d * FS); x = np.zeros(n + 2000)
    for _ in range(170):
        t = min(d * .97, r.exponential(.1)); i = int(t * FS); w = int(r.uniform(.0012, .006) * FS)
        x[i:i + w] += r.uniform(-1, 1, w) * np.exp(-np.arange(w) / (w * .3)) * r.uniform(.15, 1) * np.exp(-t / .22)
    x = S._f(x[:n], FS, 'band', (1800, 8500))
    return mix(x * 1.5, nz(.3, (3800, 2400), .8, seed='st') * env(.3, .01, .07) * .5)


# ---- weather -------------------------------------------------------------------------------------------------

@fx(-30., .2, 13.)
def rain():
    # steady rain on a road and a moor, to lie under music and speech for minutes; loops. Thousands of drops of nearly the
    # same strength and no big one, so that nothing marks the turn; only a slight breath, which also closes after 13 s
    d = 13.; e = 1.; n = int(d * FS); w = int(e * FS); q = np.linspace(0, np.pi / 2, w)

    def bed(x):                                    # the end runs under the beginning, at even strength
        x = x[:n + w].copy(); x[:w] *= np.sin(q); x[n:] *= np.cos(q); x[:w] += x[n:]; return x[:n]

    def drops(count, lo, hi, a, b, seed):          # short water rings, spread evenly with a little chance
        u = S.rng('rain' + seed); y = np.zeros(n)
        for i in range(count):
            m = int(u.uniform(a, b) * FS); f = np.exp(u.uniform(np.log(lo), np.log(hi))); t = np.arange(m) / FS
            g = np.sin(TAU * f * t + u.uniform(0, TAU)) * np.exp(-t / (m / FS * .28)) * np.minimum(1, t / .0006) * u.uniform(.55, 1)
            y[(int((i + u.uniform(0, 3)) / count * n) + np.arange(m)) % n] += g
        return y

    norm = lambda x: x / np.sqrt(np.mean(x ** 2))
    air = norm(bed(nz(d + e, 1500, .5, seed='rain1')))                              # the whole field of it
    low = norm(bed(nz(d + e, 420, .6, seed='rain2')))                               # wet ground
    chip = norm(bed(S._f(ln(d + e, 15000), FS, 'band', (2500, 6500))))              # the console's own noise channel, as the hiss
    near = norm(drops(int(110 * d), 1300, 4200, .004, .012, 'a')); mud = norm(drops(int(45 * d), 380, 900, .012, .028, 'b'))
    t = np.arange(n) / d / FS; sway = 1 + .05 * np.sin(TAU * 2 * t) + .04 * np.sin(TAU * 5 * t + 1)
    return (air * 1. + low * .45 + chip * .38 * sway + near * .5 + mud * .35) * sway


# ---- the warnings of the later foes --------------------------------------------------------------------------

def _wood(f, d, dec):
    """A dry piece of wood struck: two crooked partials that die at once, and the tick of the blow."""
    return mix((osc('tri', (f * 1.06, f), d) + .55 * osc('sin', f * 2.71, d) * env(d, .0004, dec * .5)) * env(d, .0004, dec),
               ln(.004, 21000) * env(.004, .0002, .0015) * .5)


@fx(LOW)
def clatter():
    # wooden wings knocked together, tock-tick; the game repeats it every 5 to 7 ticks at changing pitch, so it is short and dry
    return mix(_wood(930, .045, .009), (.046, _wood(1240, .05, .008) * .8))


@fx(LOW)
def rattle():
    # a tin cap trembling on the ground: uneven taps, quickening, then it lifts and is still
    r = S.rng('rattle'); L = []; t = 0.
    while t < .4:
        f = r.uniform(.96, 1.05) * (2150 if len(L) % 2 else 1780); d = .05
        x = (osc('sq50', f, d) * .35 + osc('sin', f * 1.52, d) * .6 + osc('sin', f * 2.43, d) * .35) * env(d, .0004, .011)
        L.append((t, mix(x, ln(.006, 30000, True) * env(.006, .0002, .002) * .5) * r.uniform(.75, 1) * (.7 + .3 * np.sin(np.pi * min(1, t / .4 + .15)))))
        t += (.052 - .055 * t) * r.uniform(.88, 1.12)
    return mix(*L)


@fx(MID)
def snap():
    # a plant shuts like a snare: a springy whip upward, then two woody halves meet
    return mix(osc('sq25', (240, 980), .035, (60, 45)) * env(.035, .002) * .3, nz(.035, (1200, 5200), 1.6, seed='sn') * swell(.035, .85, 1.5) * .7,
               (.03, _wood(760, .07, .013)), (.032, nz(.03, 2900, 1.2, seed='so') * env(.03, .0004, .006) * .9),
               (.04, osc('tri', (330, 300), .12, (90, 38)) * env(.12, .002, .036) * .45))


@fx(LOW, .12)
def breath():
    # a small breath drawn in through the mouth: air that rises and brightens, with only a trace of a voice in it, and nothing sharp
    d = .45
    return (nz(d, (700, 1500), 2.2, seed='br1') + nz(d, (1700, 3000), 2.6, seed='br2') * .6 + osc('sin', (392, 587), d, (18, 7)) * .1) * swell(d, .72, 1.)
