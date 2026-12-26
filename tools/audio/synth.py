"""Bellwake sound chip: a small software synth in the spirit of a 2001-2004 handheld cartridge.

* "Direct" voices: short 8-bit instrument samples, all synthesised here (no recordings), stored at 13-16 kHz with a loop,
  pitched with linear interpolation and mixed at MIXRATE with a limited number of voices, simple ADSR, vibrato and pitch bend.
* PSG voices: pulse with duty cycle, 32-step 4-bit wave, shift-register noise; 16-step volume envelopes.
* Reverb: the engine's own trick, feeding back what is in the ring buffer from 6 and 7 video frames ago.
"""
import functools
import numpy as np
from scipy.signal import lfilter, butter, sosfilt

OUT = 32000          # file rate
MIXRATE = 16000      # sample-voice mixer rate
FRAME = MIXRATE // 60
TAU = 2 * np.pi


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def q8(x, peak=None):
    p = np.max(np.abs(x)) if peak is None else peak
    return np.round(x / (p + 1e-12) * 127) / 127


# ------------------------------------------------------------------ loudness (ITU-R BS.1770 style)
@functools.lru_cache(None)
def _kw(fs):
    f0, G, Q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    K = np.tan(np.pi * f0 / fs); Vh = 10 ** (G / 20); Vb = Vh ** 0.4996667741545416
    a0 = 1 + K / Q + K * K
    s1 = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0,
          1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    f0, Q = 38.13547087602444, 0.5003270373238773
    K = np.tan(np.pi * f0 / fs); a0 = 1 + K / Q + K * K
    s2 = [1, -2, 1, 1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    return np.array([s1, s2])


def kweight(x, fs):
    return sosfilt(_kw(fs), x, axis=0)


def lufs(x, fs, gate=True):
    y = kweight(x, fs)
    if y.ndim == 1:
        y = np.stack([y, y], 1) * 0.7071
    p = np.sum(y ** 2, 1)
    w, h = int(.4 * fs), int(.1 * fs)
    if len(p) < w:
        return -0.691 + 10 * np.log10(np.mean(p) + 1e-12)
    c = np.concatenate([[0], np.cumsum(p)])
    i = np.arange(0, len(p) - w + 1, h)
    b = (c[i + w] - c[i]) / w
    if not gate:
        return -0.691 + 10 * np.log10(np.mean(b) + 1e-12)
    b = b[b > 10 ** ((-70 + .691) / 10)]
    if not len(b):
        return -99.
    t = np.mean(b) * .1
    return -0.691 + 10 * np.log10(np.mean(b[b > t]) + 1e-12)


# ------------------------------------------------------------------ instrument samples
class Smp:
    __slots__ = ('w', 'f0', 'sr', 'ls', 'gain')

    def __init__(s, w, f0, sr, ls=None):
        s.w = q8(w); s.f0 = f0; s.sr = sr; s.ls = ls; s.gain = 1.0


class Inst:
    """zones: list of (midi, Smp). env: attack s, decay tau s, sustain 0-1, release tau s."""

    def __init__(s, zones, env=(.005, .1, 1, .08), vib=(0, 5.5, .25), oneshot=False, boost=0.0):
        s.zones = zones; s.env = env; s.vib = vib; s.oneshot = oneshot
        for m, z in zones:                      # every sample is levelled to the same loudness
            w = z.w if z.ls is None else np.concatenate([z.w, z.w[z.ls:]])
            k = kweight(np.concatenate([w, np.zeros(400)]), z.sr)
            n = int((.12 if oneshot else .3) * z.sr)
            c = np.convolve(k ** 2, np.ones(n) / n)
            z.gain = .1 / np.sqrt(np.max(c) + 1e-9) * 10 ** (boost / 20)

    def pick(s, m):
        return min(s.zones, key=lambda z: abs(z[0] - m))[1]


def rng(name):
    import zlib
    return np.random.default_rng(zlib.crc32(name.encode()))


def form(f, peaks, floor=.05):
    """Resonance curve: peaks = (centre, bandwidth, gain)."""
    r = np.full_like(f, floor)
    for c, b, g in peaks:
        r = r + g / (1 + ((f - c) / (b / 2)) ** 2)
    return r


def sustain(name, m, amps, sr=13379, tl=1.0, ta=.25, detune=(0,), noise=None, bright=0.0, chiff=0.0, am=0.0):
    """A looped sample. Every partial is snapped to the loop length, so the loop is exact.
    amps(freqs, k) -> amplitude; noise=(lo, hi, level); bright = how much later upper harmonics speak."""
    R = rng(name + str(m)); f0 = hz(m)
    nl = int(round(tl * sr)); tl = nl / sr
    cyc = max(1, round(f0 * tl)); f = cyc / tl
    n = nl + int(ta * sr); t = np.arange(n) / sr
    y = np.zeros(n)
    K = np.arange(1, int(sr * .46 / f) + 1)
    A = amps(K * f, K)
    for c in detune:
        g = R.uniform(.8, 1.2) if len(detune) > 1 else 1
        for k, a in zip(K, A):
            if a < 1e-4:
                continue
            fk = round(k * f * 2 ** (c / 1200) * tl) / tl
            e = 1 - np.exp(-t / (bright * k / 4 + 1e-4)) if bright else 1
            p = np.sin(TAU * fk * t + (R.uniform(0, TAU) if len(detune) > 1 else k * k * .7))
            if am:
                p = p * (1 + am * np.sin(TAU * R.integers(2, 7) / tl * t + R.uniform(0, TAU)))
            y += g * a * e * p
    y /= np.sqrt(np.mean(y[-nl:] ** 2)) + 1e-12
    if noise:
        lo, hi, lv = noise
        X = np.zeros(nl // 2 + 1, complex); fr = np.fft.rfftfreq(nl, 1 / sr)
        s = (fr > lo) & (fr < hi)
        X[s] = np.exp(1j * R.uniform(0, TAU, s.sum()))
        nz = np.fft.irfft(X, nl); nz /= np.sqrt(np.mean(nz ** 2))
        nz = np.resize(nz, n + nl)[nl - (n - nl) % nl:][:n]
        y = y + nz * (lv + chiff * np.exp(-t / .035))
    return Smp(y, f, sr, n - nl)


def struck(name, m, modes, dur, sr=13379, click=0.0, click_t=.006, click_lp=1.0, att=.0008):
    """A decaying one-shot. modes: (ratio, amp, tau)."""
    R = rng(name + str(m)); f0 = hz(m)
    n = int(dur * sr); t = np.arange(n) / sr; y = np.zeros(n)
    for r, a, tau in modes:
        if r * f0 < sr * .47:
            y += a * np.exp(-t / tau) * np.sin(TAU * r * f0 * t + R.uniform(-.4, .4))
    y *= np.minimum(1, t / att)
    if click:
        z = R.normal(size=n) * np.exp(-t / click_t)
        if click_lp < 1:
            z = lfilter([click_lp], [1, click_lp - 1], z)
        y += click * np.max(np.abs(y)) * z / (np.max(np.abs(z)) + 1e-9)
    y *= np.minimum(1, (n - np.arange(n)) / (sr * .03))
    return Smp(y, f0, sr)


def plucked(name, m, pos=.2, p=1.0, tau=1.2, damp=.12, B=0.0002, dur=1.8, body=None, cents=0, **kw):
    f0 = hz(m); modes = []
    tau = tau * (hz(57) / f0) ** .45
    for k in range(1, 40):
        f = k * f0 * np.sqrt(1 + B * k * k)
        a = abs(np.sin(np.pi * k * pos)) / k ** p
        if body:
            a *= form(np.array([f]), body, .35)[0]
        tk = tau / (1 + damp * (k - 1) + (f / 3500) ** 2)
        modes.append((f / f0, a, tk))
        if cents:
            modes.append((f / f0 * 2 ** (cents / 1200), a * .8, tk * .9))
    return struck(name, m, modes, dur, **kw)


def _zones(fn, ms):
    return [(m, fn(m)) for m in ms]


ENS = (-11, -6, -2, 3, 7, 12)
BUILD = {}


def instrument(f):
    BUILD[f.__name__.rstrip('_')] = f
    return f


@instrument
def strings():
    b = [(280, 200, .8), (520, 260, 1), (1150, 600, .7), (2600, 1500, .5)]
    a = lambda f, k: k ** -1.0 * form(f, b, .3) * np.exp(-(f / 4600) ** 2)
    return Inst(_zones(lambda m: sustain('str', m, a, tl=1.5, ta=.05, detune=ENS), (38, 48, 58, 67, 76, 86)),
                (.07, .4, .9, .16), (7, 5.2, .5))


@instrument
def violin():
    b = [(290, 120, 1), (480, 160, .9), (1000, 500, .7), (2700, 1300, 1.0)]
    a = lambda f, k: k ** -.85 * form(f, b, .25) * np.exp(-(f / 5200) ** 2)
    return Inst(_zones(lambda m: sustain('vln', m, a, tl=.6, ta=.2, noise=(1500, 5500, .05), chiff=.35, bright=.012), (55, 63, 71, 79, 88)),
                (.03, .4, .92, .09), (16, 5.6, .22))


@instrument
def cello():
    b = [(180, 100, 1), (300, 160, .9), (620, 300, .8), (1500, 900, .5)]
    a = lambda f, k: k ** -.9 * form(f, b, .22) * np.exp(-(f / 3300) ** 2)
    return Inst(_zones(lambda m: sustain('vlc', m, a, tl=.8, ta=.2, noise=(800, 4000, .04), chiff=.25, bright=.015), (36, 45, 54, 63)),
                (.04, .5, .9, .12), (13, 5.0, .28))


@instrument
def flute():
    a = lambda f, k: np.interp(k, [1, 2, 3, 4, 5, 6, 8], [1, .5, .2, .08, .05, .02, 0.]) * np.exp(-(f / 5200) ** 3)
    return Inst(_zones(lambda m: sustain('flt', m, a, tl=.7, ta=.2, noise=(900, 5500, .06), chiff=.45, bright=.01), (62, 71, 80, 90)),
                (.035, .3, .93, .09), (13, 5.2, .28))


@instrument
def recorder():
    a = lambda f, k: np.interp(k, [1, 2, 3, 4, 5, 6], [1, .12, .22, .05, .07, 0.])
    return Inst(_zones(lambda m: sustain('rec', m, a, tl=.6, ta=.12, noise=(1500, 6000, .05), chiff=.5), (65, 74, 84)),
                (.015, .3, .95, .05), (8, 5.6, .3))


@instrument
def whistle():
    a = lambda f, k: np.interp(k, [1, 2, 3, 4], [1, .3, .1, 0.])
    return Inst(_zones(lambda m: sustain('whi', m, a, tl=.6, ta=.12, noise=(2500, 6200, .07), chiff=.6), (72, 81, 90)),
                (.012, .3, .95, .05), (12, 6.0, .2))


@instrument
def panpipe():
    a = lambda f, k: np.interp(k, [1, 2, 3, 4], [1, .1, .16, 0.])
    return Inst(_zones(lambda m: sustain('pan', m, a, tl=.7, ta=.2, noise=(700, 4500, .16), chiff=1.3), (60, 69, 78)),
                (.02, .35, .8, .12), (9, 4.8, .3))


@instrument
def oboe():
    a = lambda f, k: k ** -.35 * form(f, [(1150, 600, 1), (2950, 900, .45)], .16) * np.exp(-(f / 4800) ** 4)
    return Inst(_zones(lambda m: sustain('obo', m, a, tl=.6, ta=.15, bright=.008, noise=(2000, 5000, .015)), (60, 68, 76, 84)),
                (.025, .3, .93, .07), (11, 5.4, .25))


@instrument
def clarinet():
    a = lambda f, k: np.where(k % 2 == 1, 1.0, np.minimum(.6, k * .035)) * k ** -.95 * np.exp(-(f / 3600) ** 2)
    return Inst(_zones(lambda m: sustain('cla', m, a, tl=.6, ta=.12, bright=.012, noise=(1000, 4000, .015)), (52, 62, 72, 82)),
                (.03, .3, .95, .07), (6, 5.0, .35))


@instrument
def bassoon():
    a = lambda f, k: k ** -.4 * form(f, [(470, 280, 1), (1180, 500, .4), (2300, 900, .16)], .07)
    return Inst(_zones(lambda m: sustain('bsn', m, a, tl=.6, ta=.12, bright=.008), (38, 47, 56, 65)),
                (.02, .3, .9, .06), (7, 5.0, .3))


@instrument
def horn():
    a = lambda f, k: k ** -.3 * form(f, [(420, 500, 1), (900, 700, .4)], .05) * np.exp(-(f / 1900) ** 1.6)
    return Inst(_zones(lambda m: sustain('hrn', m, a, tl=.8, ta=.3, bright=.03, detune=(-3, 4)), (41, 50, 59, 68)),
                (.035, .5, .88, .12), (5, 5.0, .4))


@instrument
def trumpet():
    a = lambda f, k: k ** -.35 * form(f, [(1200, 1100, 1), (2400, 1500, .5)], .16) * np.exp(-(f / 4800) ** 2)
    return Inst(_zones(lambda m: sustain('trp', m, a, tl=.6, ta=.25, bright=.035), (58, 66, 74, 82)),
                (.018, .35, .85, .07), (9, 5.4, .3))


@instrument
def brass():
    a = lambda f, k: k ** -.55 * form(f, [(600, 600, 1), (1500, 1200, .6)], .15) * np.exp(-(f / 3800) ** 2)
    return Inst(_zones(lambda m: sustain('brs', m, a, tl=1.0, ta=.25, bright=.03, detune=(-7, -1, 6)), (36, 45, 54, 63, 72)),
                (.02, .25, .78, .08), (0, 5, .3))


@instrument
def choir():
    a = lambda f, k: k ** -.75 * form(f, [(700, 180, 1), (1150, 200, .65), (2750, 400, .22), (3400, 500, .14)], .035)
    return Inst(_zones(lambda m: sustain('cho', m, a, tl=2.0, ta=.05, detune=(-14, -5, 2, 9, 15), am=.18, noise=(1500, 5000, .02)), (46, 55, 64, 73, 82)),
                (.13, .5, .95, .28), (8, 4.8, .5))


@instrument
def ooh():
    a = lambda f, k: k ** -1.0 * form(f, [(380, 160, 1), (780, 200, .35), (2500, 400, .05)], .03)
    return Inst(_zones(lambda m: sustain('ooh', m, a, tl=2.0, ta=.05, detune=(-10, -3, 5, 11), am=.12, noise=(900, 4000, .03)), (48, 57, 66, 75, 84)),
                (.12, .5, .95, .25), (12, 4.8, .4))


@instrument
def organ():
    d = {1: 1, 2: .75, 3: .42, 4: .55, 5: .1, 6: .28, 8: .34, 10: .06, 12: .12, 16: .1}
    a = lambda f, k: np.array([d.get(int(q), 0.) for q in k]) * np.exp(-(f / 5000) ** 4)
    return Inst(_zones(lambda m: sustain('org', m, a, tl=1.5, ta=.05, detune=(-3, 2.5), noise=(1500, 5000, .02), chiff=.12), (36, 46, 56, 66, 76, 86)),
                (.012, .1, 1, .07))


@instrument
def concertina():
    a = lambda f, k: k ** -.6 * form(f, [(900, 700, 1), (2100, 1000, .55)], .3) * np.exp(-(f / 4800) ** 3)
    return Inst(_zones(lambda m: sustain('con', m, a, tl=1.5, ta=.08, detune=(-6, 6), bright=.006, am=.05), (50, 59, 68, 77, 86)),
                (.025, .2, .92, .05), (4, 5.5, .4))


@instrument
def harp():
    return Inst(_zones(lambda m: plucked('hrp', m, pos=.38, p=1.35, tau=1.3, damp=.25, dur=2.2, click=.05, click_lp=.35), (40, 50, 60, 70, 80, 90)),
                (.001, 9, 1, .35), oneshot=True, boost=2)


@instrument
def lute():
    b = [(220, 130, 1), (450, 250, .8), (1800, 900, .5)]
    return Inst(_zones(lambda m: plucked('lut', m, pos=.14, p=.95, tau=.75, damp=.1, dur=1.5, body=b, click=.12), (40, 49, 58, 67, 76)),
                (.001, 9, 1, .12), oneshot=True, boost=2)


@instrument
def dulcimer():
    return Inst(_zones(lambda m: plucked('dul', m, pos=.11, p=.72, tau=.9, damp=.06, dur=1.6, cents=5, click=.2, click_t=.003), (50, 60, 69, 78, 87)),
                (.001, 9, 1, .25), oneshot=True, boost=1.5)


@instrument
def harpsichord():
    return Inst(_zones(lambda m: plucked('hpc', m, pos=.09, p=.45, tau=.8, damp=.05, dur=1.5, cents=3, click=.15, click_t=.002), (40, 50, 60, 70, 80)),
                (.001, 9, 1, .06), oneshot=True, boost=1.5)


@instrument
def pizz():
    b = [(280, 200, 1), (560, 300, .8), (1500, 900, .4)]
    return Inst(_zones(lambda m: plucked('piz', m, pos=.22, p=1.1, tau=.2, damp=.18, dur=.55, body=b, cents=6, click=.1, click_lp=.4), (38, 48, 58, 68, 78, 88)),
                (.001, 9, 1, .12), oneshot=True, boost=3)


@instrument
def piano():
    return Inst(_zones(lambda m: plucked('pno', m, pos=.12, p=1.35 if m < 60 else 1.6, tau=1.5, damp=.16, B=.0004, dur=2.4, cents=1.5, click=.05, click_lp=.25), (36, 46, 55, 64, 73, 82)),
                (.001, 9, 1, .13), oneshot=True, boost=2)


@instrument
def bass():
    b = [(110, 90, 1), (240, 200, .8), (700, 500, .4)]
    return Inst(_zones(lambda m: plucked('bas', m, pos=.25, p=1.05, tau=.7, damp=.22, dur=1.6, body=b, click=.05, click_lp=.3), (28, 36, 44, 52)),
                (.002, 9, 1, .05), oneshot=True, boost=0)


@instrument
def slap():
    return Inst(_zones(lambda m: plucked('slp', m, pos=.09, p=.6, tau=.55, damp=.13, dur=1.1, click=.35, click_t=.004), (28, 36, 44, 52)),
                (.001, 9, 1, .04), oneshot=True, boost=0)


@instrument
def celesta():
    f = lambda m: struck('cel', m, [(1, 1, .8), (2, .12, .4), (4, .4, .22), (6.8, .08, .06)], 1.5, sr=16000, click=.06, click_t=.003)
    return Inst(_zones(f, (60, 70, 80, 90)), (.001, 9, 1, .4), oneshot=True, boost=2)


@instrument
def musicbox():
    f = lambda m: struck('mbx', m, [(1, 1, .9), (2.01, .28, .5), (3.02, .18, .25), (5.8, .16, .1), (9.1, .05, .04)], 1.6, sr=16000, click=.12, click_t=.002)
    return Inst(_zones(f, (64, 74, 84, 94)), (.001, 9, 1, .5), oneshot=True, boost=2)


@instrument
def glock():
    f = lambda m: struck('glk', m, [(1, 1, .7), (2.76, .35, .25), (5.4, .2, .09)], 1.3, sr=16000, click=.1, click_t=.002)
    return Inst(_zones(f, (72, 82, 92)), (.001, 9, 1, .5), oneshot=True, boost=1)


@instrument
def marimba():
    f = lambda m: struck('mar', m, [(1, 1, .3), (3.93, .3, .08), (9.2, .1, .025)], .8, click=.12, click_lp=.4)
    return Inst(_zones(f, (43, 53, 63, 73, 83)), (.001, 9, 1, .3), oneshot=True, boost=2.5)


@instrument
def kalimba():
    f = lambda m: struck('kal', m, [(1, 1, .5), (2.02, .1, .2), (5.6, .28, .06), (8.1, .1, .03)], 1.0, click=.2, click_t=.004, click_lp=.5)
    return Inst(_zones(f, (55, 65, 75, 85)), (.001, 9, 1, .3), oneshot=True, boost=2.5)


def bellmodes(t, tierce=.4):
    return [(.5, .45, t * 1.5), (1, .8, t), (1.19, tierce, t * .7), (1.5, .16, t * .4), (2, 1, t * .55), (2.52, .22, t * .22),
            (3.01, .4, t * .28), (4.17, .3, t * .18), (5.43, .2, t * .1), (6.8, .13, t * .06)]


@instrument
def bell():        # tower bell, minor-third partial and all
    f = lambda m: struck('bel', m, bellmodes(1.7 * (hz(60) / hz(m)) ** .3), 4.0, sr=16000, click=.12, click_t=.004)
    return Inst(_zones(f, (43, 53, 62, 71, 80)), (.001, 9, 1, .9), oneshot=True, boost=2)


@instrument
def greatbell():   # Old Mercy
    f = lambda m: struck('gbl', m, bellmodes(3.2, .3) + [(.5003, .4, 5), (1.004, .5, 3)], 6.5, sr=13379, click=.15, click_t=.012, click_lp=.4)
    return Inst(_zones(f, (31, 38, 45, 52)), (.002, 9, 1, 1.6), oneshot=True, boost=3)


@instrument
def tubular():
    f = lambda m: struck('tub', m, [(.617, .2, 1.6), (1.0, .25, 1.4), (1.21, .22, 1.3), (2, 1, 1.4), (2.99, .75, 1.0), (4.17, .5, .7), (5.55, .28, .4), (7.1, .15, .2)],
                         3.2, sr=16000, click=.1, click_t=.003)
    return Inst(_zones(f, (50, 60, 70)), (.001, 9, 1, .8), oneshot=True, boost=2)


@instrument
def handbell():    # tuned to fundamental and twelfth, so it sits in any chord
    f = lambda m: struck('hnd', m, [(1, 1, 1.1), (1.003, .3, .9), (3.0, .5, .45), (5.02, .1, .14), (7.4, .12, .07)], 2.4, sr=16000, click=.07, click_t=.002)
    return Inst(_zones(f, (55, 65, 74, 83, 92)), (.001, 9, 1, .7), oneshot=True, boost=2)


@instrument
def glass():       # bowed ice
    a = lambda f, k: np.interp(k, [1, 2, 3, 4, 5], [1, .06, .14, .03, 0.])
    return Inst(_zones(lambda m: sustain('gls', m, a, tl=2.0, ta=.05, detune=(-5, 0, 6), am=.25, noise=(3000, 6000, .015)), (60, 70, 80, 90)),
                (.18, .5, .9, .5), (10, 4.5, .4))


@instrument
def murk():        # breathing fog drone: odd, slightly mistuned partials
    a = lambda f, k: k ** -1.1 * form(f, [(210, 120, 1), (640, 160, .5), (1700, 300, .18)], .08)
    return Inst(_zones(lambda m: sustain('mrk', m, a, tl=3.0, ta=.05, detune=(-24, -9, 5, 19), am=.45, noise=(300, 2500, .12)), (32, 43, 54, 66)),
                (.35, 1, .95, .6), (14, 3.5, .1))


@instrument
def timpani():
    f = lambda m: struck('tim', m, [(1, 1, .7), (1.5, .55, .5), (1.98, .3, .35), (2.44, .18, .2), (.55, .3, .08)], 1.5, sr=11000, click=.25, click_t=.012, click_lp=.25)
    return Inst(_zones(f, (38, 45, 52)), (.001, 9, 1, .5), oneshot=True, boost=1)


# ------------------------------------------------------------------ drum kit (one-shots at fixed pitch)
def _dr(name, dur, fn, sr=14000):
    n = int(dur * sr); t = np.arange(n) / sr
    y = fn(t, rng(name).normal(size=n), sr)
    y = y * np.minimum(1, (n - np.arange(n)) / (sr * .01))
    return Inst([(60, Smp(y, hz(60), sr))], (.0005, 9, 1, .5), oneshot=True)


def _f(z, sr, kind, fc, o=2):
    fc = np.array(fc) / (sr / 2)
    return sosfilt(butter(o, fc, kind, output='sos'), z)


def _sweep(t, f0, f1, tau):
    return np.sin(TAU * (f1 * t + (f0 - f1) * tau * (1 - np.exp(-t / tau))))


def _metal(t, fs, base=(205, 304, 370, 523, 540, 800)):
    return sum(np.sign(np.sin(TAU * f * fs * t + i)) for i, f in enumerate(base)) / 6


DRUMS = {
    'kick': (.32, lambda t, z, sr: _sweep(t, 170, 48, .03) * np.exp(-t / .1) + .25 * _f(z, sr, 'low', 3000) * np.exp(-t / .004)),
    'softkick': (.35, lambda t, z, sr: _sweep(t, 110, 50, .03) * np.exp(-t / .11) + .06 * z * np.exp(-t / .003)),
    'snare': (.26, lambda t, z, sr: .55 * _sweep(t, 260, 180, .02) * np.exp(-t / .06) + .6 * _f(z, sr, 'high', 1200) * np.exp(-t / .07)),
    'brush': (.22, lambda t, z, sr: _f(z, sr, 'band', (1500, 5500)) * (np.minimum(1, t / .015) * np.exp(-t / .055)) + .12 * np.sin(TAU * 190 * t) * np.exp(-t / .03)),
    'march': (.2, lambda t, z, sr: .4 * _sweep(t, 330, 230, .02) * np.exp(-t / .035) + .7 * _f(z, sr, 'band', (1500, 6000)) * (np.exp(-t / .03) + .25 * np.exp(-t / .1))),
    'rim': (.09, lambda t, z, sr: (np.sin(TAU * 1700 * t) + .6 * np.sin(TAU * 830 * t)) * np.exp(-t / .012) + .3 * z * np.exp(-t / .003)),
    'hat': (.07, lambda t, z, sr: _f(z + _metal(t, 4.7), sr, 'high', 4800) * np.exp(-t / .016)),
    'ohat': (.32, lambda t, z, sr: _f(z + _metal(t, 4.7), sr, 'high', 4500) * np.exp(-t / .11)),
    'crash': (1.6, lambda t, z, sr: _f(z + _metal(t, 5.3), sr, 'high', 2500) * (np.exp(-t / .4) + .4 * np.exp(-t / .05))),
    'ride': (.6, lambda t, z, sr: _f(.35 * z + _metal(t, 5.9), sr, 'high', 3500) * (.4 * np.exp(-t / .2) + np.exp(-t / .02))),
    'swell': (1.5, lambda t, z, sr: _f(z + _metal(t, 5.3), sr, 'high', 2500) * (t / 1.5) ** 3),
    'tomh': (.35, lambda t, z, sr: _sweep(t, 260, 170, .04) * np.exp(-t / .1) + .1 * z * np.exp(-t / .005)),
    'tomm': (.4, lambda t, z, sr: _sweep(t, 190, 120, .04) * np.exp(-t / .12) + .1 * z * np.exp(-t / .005)),
    'toml': (.45, lambda t, z, sr: _sweep(t, 140, 82, .05) * np.exp(-t / .14) + .1 * z * np.exp(-t / .006)),
    'taiko': (.7, lambda t, z, sr: _sweep(t, 125, 62, .05) * np.exp(-t / .2) + .35 * _sweep(t, 230, 140, .03) * np.exp(-t / .07) + .3 * _f(z, sr, 'low', 1500) * np.exp(-t / .012)),
    'frame': (.35, lambda t, z, sr: _sweep(t, 150, 92, .03) * np.exp(-t / .09) + .22 * _f(z, sr, 'band', (400, 2500)) * np.exp(-t / .02)),
    'frametap': (.12, lambda t, z, sr: _sweep(t, 420, 330, .02) * np.exp(-t / .025) + .35 * _f(z, sr, 'band', (1000, 4500)) * np.exp(-t / .012)),
    'shaker': (.09, lambda t, z, sr: _f(z, sr, 'high', 4000) * np.minimum(1, t / .02) * np.exp(-t / .022)),
    'tamb': (.2, lambda t, z, sr: _f(.7 * z + _metal(t, 9.1), sr, 'high', 4200) * (np.exp(-t / .015) + .35 * np.exp(-t / .06))),
    'wood': (.1, lambda t, z, sr: (np.sin(TAU * 920 * t) + .4 * np.sin(TAU * 2350 * t)) * np.exp(-t / .016)),
    'woodl': (.12, lambda t, z, sr: (np.sin(TAU * 610 * t) + .4 * np.sin(TAU * 1580 * t)) * np.exp(-t / .02)),
    'clap': (.18, lambda t, z, sr: _f(z, sr, 'band', (900, 3500)) * (np.exp(-t / .05) * .6 + sum(np.exp(-((t - d) / .003) ** 2) for d in (.004, .014, .025)))),
    'anvil': (.8, lambda t, z, sr: sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((1240, 1, .22), (1893, .7, .16), (2917, .6, .1), (4310, .5, .06), (5230, .3, .04))) + .5 * z * np.exp(-t / .002)),
    'anvill': (.7, lambda t, z, sr: sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((730, 1, .2), (1161, .7, .15), (1812, .6, .1), (2950, .4, .05))) + .5 * z * np.exp(-t / .003)),
    'chain': (.25, lambda t, z, sr: _f(z + 1.5 * _metal(t, 7.7), sr, 'band', (2500, 6500)) * sum(np.where(t >= d, np.exp(-(t - d) / .02), 0) * g for d, g in ((0, 1), (.045, .7), (.08, .8), (.13, .45)))),
    'steam': (.45, lambda t, z, sr: _f(z, sr, 'band', (1800, 6000)) * np.minimum(1, t / .02) * np.exp(-t / .12)),
    'triangle': (.9, lambda t, z, sr: sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((2390, .6, .4), (3930, 1, .3), (5610, .7, .2), (6480, .4, .1)))),
    'gong': (3.0, lambda t, z, sr: sum(np.sin(TAU * f * t + f) * np.exp(-t / d) for f, d in ((82, 1.3), (131, 1.1), (187, .9), (241, .8), (322, .6), (441, .5), (613, .35), (870, .25), (1210, .2))) * (1 + 0 * z)),
    'gust': (1.8, lambda t, z, sr: _f(z, sr, 'band', (500, 1600)) * np.sin(np.pi * t / 1.8) ** 2),
}


@functools.lru_cache(None)
def inst(name):
    if name in DRUMS:
        d, f = DRUMS[name]
        return _dr(name, d, f)
    return BUILD[name]()


# ------------------------------------------------------------------ voices
def pitch_curve(n, sr, midi, cents, rate, delay, bend, detune=0.):
    """Ratio of frequency over time: bend = (semitones, seconds) scoop from below/above to pitch."""
    f = hz(midi + detune / 100)
    if not cents and not bend:
        return f
    t = np.arange(n) / sr; c = np.zeros(n)
    if cents:
        c += cents * np.clip((t - delay) / .3, 0, 1) * np.sin(TAU * rate * np.maximum(t - delay, 0))
    if bend:
        c += bend[0] * 100 * np.exp(-t / bend[1])
    return f * 2 ** (c / 1200)


def direct(ins, midi, dur, vel, vib=None, bend=None, env=None, cut=None, detune=0., pitchfix=None):
    """Render one sample voice at MIXRATE. dur = key held (s), cut = stolen after (s)."""
    A, D, S, Rl = env or ins.env
    z = ins.pick(midi)
    tot = dur + Rl * 5.5
    if z.ls is None:
        tot = min(tot, len(z.w) / z.sr * z.f0 / hz(midi) + .002)
    if cut is not None:
        tot = min(tot, cut + .008)
    n = max(8, int(tot * MIXRATE))
    v = ins.vib if vib is None else vib
    f = pitch_curve(n, MIXRATE, midi, v[0], v[1], v[2], bend, detune)
    step = f / z.f0 * z.sr / MIXRATE
    pos = np.arange(n) * step if np.isscalar(step) else np.concatenate([[0], np.cumsum(step)[:-1]])
    L = len(z.w)
    if z.ls is not None:
        pos = np.where(pos < L, pos, z.ls + (pos - z.ls) % (L - z.ls))
        w = np.append(z.w, z.w[z.ls])
    else:
        pos = np.minimum(pos, L - 1.001); w = np.append(z.w, 0)
    i = pos.astype(np.int64); fr = pos - i
    y = w[i] * (1 - fr) + w[i + 1] * fr
    t = np.arange(n) / MIXRATE
    e = np.minimum(1, (t + 1e-4) / A)
    if S < 1:
        e = e * (S + (1 - S) * np.exp(-np.maximum(t - A, 0) / D))
    g = int(dur * MIXRATE)
    if g < n:
        e[g:] = e[g] * np.exp(-(t[g:] - t[g]) / Rl)
        k = min(n - g, 160); e[-k:] *= np.linspace(1, 0, k)
    if cut is not None:
        c = int(cut * MIXRATE)
        if c < n:
            e[c:] *= np.linspace(1, 0, n - c)
    return y * e * vel * z.gain


WAVES = {
    'tri': [min(i, 31 - i) for i in range(32)],
    'saw': [i // 2 for i in range(32)],
    'soft': [int(round(7.5 + 5.5 * np.sin(TAU * i / 32) + 2 * np.sin(TAU * i / 16))) for i in range(32)],
    'reed': [int(round(7.5 + 7.4 * np.sin(TAU * i / 32) ** 3 * (1 if i < 16 else .6))) for i in range(32)],
    'hollow': [int(round(7.5 + 5 * np.sin(TAU * i / 32) + 2.4 * np.sin(3 * TAU * i / 32))) for i in range(32)],
}


def _psgenv(n, sr, dur, vel, env):
    """16 volume steps updated 64 times a second, like the hardware."""
    A, D, S, Rl = env
    m = int(n / sr * 64) + 2
    t = np.arange(m) / 64
    e = np.minimum(1, (t + 1 / 64) / max(A, 1 / 64)) * (S + (1 - S) * np.exp(-np.maximum(t - A, 0) / D))
    g = int(dur * 64)
    if g < m:
        e[g:] = e[g] * np.exp(-(t[g:] - t[g]) / Rl)
    e = np.round(e * 15) / 15
    r = np.repeat(e, int(np.ceil(sr / 64)))[:n]
    r = lfilter(np.ones(24) / 24, 1, r)
    k = min(n, 60); r[-k:] *= np.linspace(1, 0, k)
    return r * vel


PENV = (.002, .25, .55, .04)


def pulse(duty, midi, dur, vel, vib=(8, 6, .2), bend=None, env=None, sr=OUT):
    env = env or PENV
    n = int((dur + env[3] * 3 + .02) * sr)
    f = pitch_curve(n, sr, midi, vib[0], vib[1], vib[2], bend)
    dt = f / sr * np.ones(n); ph = np.cumsum(dt) % 1.0

    def blep(p):
        r = np.zeros(n); a = p < dt; x = p[a] / dt[a]; r[a] = x + x - x * x - 1
        b = p > 1 - dt; x = (p[b] - 1) / dt[b]; r[b] = x * x + x + x + 1
        return r
    y = np.where(ph < duty, 1., -1.) + blep(ph) - blep((ph - duty) % 1.0) - (2 * duty - 1)
    return y * _psgenv(n, sr, dur, vel, env) * .085


def wave4(name, midi, dur, vel, vib=(6, 5.5, .3), bend=None, env=None, sr=OUT):
    env = env or (.002, 1, 1, .03)
    n = int((dur + env[3] * 3 + .02) * sr) * 2
    f = pitch_curve(n, sr * 2, midi, vib[0], vib[1], vib[2], bend) * np.ones(n)
    w = np.array(WAVES[name]) / 7.5 - 1.0; w = w - w.mean()
    y = w[(np.cumsum(f / (sr * 2)) % 1.0 * 32).astype(int) % 32]
    y = .5 * (y[::2] + y[1::2])
    return y * _psgenv(n // 2, sr, dur, vel, env) * .16


@functools.lru_cache(None)
def _lfsr(short):
    n = 127 if short else 32767; r = 0x7f if short else 0x7fff; o = np.empty(n)
    for i in range(n):
        b = (r ^ (r >> 1)) & 1; r = (r >> 1) | (b << (6 if short else 14)); o[i] = 1 - 2 * (r & 1)
    return o


def noise(rate, dur, vel, short=False, env=None, sr=OUT, sweep=None):
    """rate = register clock in Hz; sweep = (end rate, seconds)."""
    env = env or (.001, .05, 0, .02)
    n = int((dur + env[3] * 3 + .01) * sr); t = np.arange(n) / sr
    r = np.full(n, float(rate))
    if sweep:
        r = rate * (sweep[0] / rate) ** np.clip(t / sweep[1], 0, 1)
    w = _lfsr(short); c = np.concatenate([[0], np.cumsum(w)])       # box-filtered so high clocks do not alias
    ph = np.concatenate([[0], np.cumsum(r / sr)])
    N = len(w); tot = c[-1]

    def integ(p):
        k = np.floor(p / N); q = p - k * N; i = q.astype(int)
        return k * tot + c[i] + (q - i) * w[i % N]
    y = np.diff(integ(ph)) / (r / sr)
    return y * _psgenv(n, sr, dur, vel, env) * .16


# ------------------------------------------------------------------ mix bus
def reverb(x, amt):
    """The cartridge engine's reverb: this frame's buffer still holds what was mixed 7 (and 6) frames ago."""
    if not amt:
        return x
    n = len(x); D = 7 * FRAME
    y = np.concatenate([np.zeros((D, 2)), x, np.zeros((FRAME, 2))])
    g = amt / 4
    for s in range(D, D + n, FRAME):
        a = y[s - D:s - D + FRAME]; b = y[s - D + FRAME:s - D + 2 * FRAME]
        m = a + b
        w = .62 * m + 1.38 * m[:, ::-1]      # crossed, so the tail opens out to both sides
        y[s:s + FRAME] += g * w[:len(y[s:s + FRAME])]
    return y[D:D + n]


def upsample(x):
    """16 kHz to 32 kHz by sample-and-hold, then the soft roll-off of the output stage."""
    y = np.repeat(x, 2, axis=0)
    return lfilter([.2, .6, .2], 1, y, axis=0)


def treble(x, k, fc=1500):
    """The tinny little speaker amp: a gentle shelf that lifts everything above fc and trims the deep bass."""
    b, a = butter(1, fc / (OUT / 2), 'high')
    y = x + k * lfilter(b, a, x, axis=0)
    b, a = butter(1, 70 / (OUT / 2), 'high')
    return lfilter(b, a, y, axis=0)


def limiter(x, sr, ceil=.89):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    p = np.max(np.abs(x), 1)
    g = np.minimum(1, ceil / (p + 1e-9))
    if g.min() >= 1:
        return x, 1.0
    w = int(.006 * sr) | 1
    g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1), w)
    return x * g[:, None], g.min()
