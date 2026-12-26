"""The later bosses: the First Toll, and the faint look of the Keeper (the others are drawn anew in beasts.py). See docs/ART.md."""
import math, sys
import numpy as np
from pix import *

S = math.sin
T4 = [i * math.pi / 2 for i in range(4)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def faint(im):
    """The Keeper out of the light: cold blue tones, the hem worn away, only an ember left in the lantern."""
    r = [snap(c) for c in ('#202848', '#304068', '#486090', '#7090b8', '#a0c0d8')]
    o = im.copy()
    a = im.a.astype(int); lum = (a[..., 0] * 3 + a[..., 1] * 6 + a[..., 2]) / 10
    for y, x in zip(*np.nonzero(im.a[..., 3])):
        o.a[y, x, :3] = r[int(np.searchsorted((40, 90, 140, 215), lum[y, x]))]
    ys, xs = np.mgrid[0:im.h, 0:im.w]
    o.a[(ys > 82) & (BAYER[ys % 4, xs % 4] < (ys - 82) / 26)] = 0
    return o


# ------------------------------------------------------------------ the First Toll
BRONZE, VERD, COLD = '#94702e', '#4a9078', '#a8f0e8'
BELL_T = (0, .03, .09, .2, .45, .7, .84, .93, 1.0)
BELL_R = (.12, .36, .52, .62, .69, .76, .84, .95, 1.0)


def bell(c, cx, cy, roll=0, pitch=0, yaw=0, crack=.5, glow=1, size=31, high=58, part=0, m=None):
    """A solid old bell worked out point by point, so it can tip any way. cx, cy: its middle. roll: leans to the right. pitch: > 0 tips the mouth to us.
    yaw: turns about its own axis. crack: 0..1 how far it is torn open. part: -1 / 1 only the half left / right of the crack."""
    br, vd, gl, dk = m or (ramp(BRONZE, 5), ramp(VERD, 3), ramp(COLD, 3), ramp('#241c30', 2))
    ids = [c.mat(r) for r in (br, vd, gl, dk)]
    cr, sr, cp, sp = math.cos(roll), S(roll), math.cos(pitch), -S(pitch)
    Z = np.arange(48, -48, -.6)[:, None, None]
    x0 = c.X[None] - cx; y0 = c.Y[None] - cy
    x = x0 * cr + y0 * sr; y1 = -x0 * sr + y0 * cr                 # undo the lean, then the tip
    y = y1 * cp - Z * sp; z = y1 * sp + Z * cp
    x = np.broadcast_to(x, z.shape)
    t = y / high + .5; r = np.hypot(x, z)
    R = np.interp(t, BELL_T, BELL_R) * size
    lip = np.clip((t - .84) / .16, 0, 1) * 2
    wall = (r <= R) & (r > R - 3 - lip) | (r <= R) & (t < .07)
    th = np.arctan2(x, z) + yaw; th = (th + math.pi) % (2 * math.pi) - math.pi
    zig = .16 + .13 * np.abs(((1 - t) * 4.2) % 2 - 1) + (1 - t) * .18
    if part: wall &= ((th - zig) * part > 0) & (np.abs(th) < 3.2)
    else:
        w = np.clip(t - (.86 - .72 * crack), 0, 1) * (.1 + .34 * crack)
        wall &= ~((np.abs(th - zig) < w) & (t > .1))
    hit = wall & (t >= 0) & (t <= 1)
    any_ = hit.any(0); k = hit.argmax(0); J, I = np.nonzero(any_); K = k[J, I]
    g = lambda a: np.broadcast_to(a, hit.shape)[K, J, I]
    X, Y_, ZZ, T, RR, TH, RO = (g(a) for a in (x, y, z, t, r, th, R))
    inner = (RR < RO - 1.7) & (T > .07) & (T < .97)
    dR = (np.interp(T + .03, BELL_T, BELL_R) - np.interp(T - .03, BELL_T, BELL_R)) * size / (.06 * high)
    s = np.where(inner, -1, 1); q = np.maximum(RR, .1)
    n = np.stack([s * X / q, -s * dR, s * ZZ / q], 1)
    rim = T > .975
    n[rim] = (0, 1, 0)
    n /= np.linalg.norm(n, axis=1)[:, None]
    nx, ny, nz = n.T; a = ny * cp + nz * sp; b = -ny * sp + nz * cp
    n = np.stack([nx * cr - a * sr, nx * sr + a * cr, b], 1)
    band = lambda p, h: np.abs(T - p) < h
    bias = np.zeros(len(T))
    for p in (.24, .69, .85): bias += np.where(band(p, .017), .2, 0) - np.where(band(p + .034, .017), .24, 0)
    f = (TH * 8 / math.pi) % 1                                     # old signs between the two low bands: a row of small gates
    bias -= np.where((T > .735) & (T < .825) & (np.abs(f - .5) < .2) & ~((T > .775) & (np.abs(f - .5) < .08)), .26, 0)
    v = np.sin(TH * 5 + 1) * .5 + np.sin(TH * 11 + 2) * .35 + np.sin(TH * 23) * .3   # green rust runs down from the bands
    green = np.zeros(len(T), bool)
    for p, L in ((.24, .3), (.69, .1), (.03, .13)): green |= (T > p) & (T < p + .02 + L * np.clip(v + .1, 0, 1))
    mat = np.where(inner, ids[3], np.where(green, ids[1], ids[0]))
    near = (np.abs(TH - (.16 + .13 * np.abs(((1 - T) * 4.2) % 2 - 1) + (1 - T) * .18)) < np.clip(T - (.86 - .72 * crack), 0, 1) * (.1 + .34 * crack) + .05) & (T > .86 - .72 * crack - .02) & ~inner
    if part or crack: bias += np.where(near, .28, 0); mat = np.where(near, ids[0], mat)
    c.z[J, I] = g(Z); c.n[J, I] = n; c.m[J, I] = mat; c.bias[J, I] = np.where(inner, np.where(T > .72, .1, -1), bias - .13); c.g[J, I] = c._g + 1
    if glow and not part:                                          # cold light in the crack: where the inside shows through it
        fr = z > 0; slot = (r <= R) & (r > R - 3) & fr & (np.abs(th - zig) < np.clip(t - (.86 - .72 * crack), 0, 1) * (.1 + .34 * crack)) & (t > .1) & (t < 1)
        front = slot & (np.cumsum(hit, 0) == 0)
        u = front.any(0); c.m[u] = ids[2]; c.n[u] = (0, 0, 1); c.bias[u] = -.2 + .4 * glow; c.g[u] = c._g + 2
        kk = front.argmax(0); c.z[u] = np.broadcast_to(Z, front.shape)[kk[u], np.nonzero(u)[0], np.nonzero(u)[1]] - 1
    c._g += 2

    def at(lx, ly, lz):                                            # a point of the bell on the screen
        y1 = ly * cp + lz * sp; z1 = -ly * sp + lz * cp
        return cx + lx * cr - y1 * sr, cy + lx * sr + y1 * cr, z1
    return at


def first_toll(lift=5, roll=0, pitch=0, yaw=0, crack=.5, glow=1, dx=0, m=None, part=0):
    """The first bell ever cast: squat, green with age, torn from the lip up. Nobody rings it. lift: height above the floor. Seen a little from
    above, as everything in the game is; pitch 0 is that view, .5 shows the hollow, 1.2 looks straight into it."""
    W, H, X, Y = 128, 128, 64, 114
    c = Clay(W, H); br = (m or (ramp(BRONZE, 5),))[0]
    for h in ((-1, 1) if part else (0,)):                          # part: the two halves lean away from each other
        cx, cy = X + dx + h * part * 15, Y - 34 - lift - abs(h) * part * 8
        at = bell(c, cx, cy, roll + h * part * .95, pitch - .22, yaw, crack, glow, part=h, m=m)
        c.group()
        P = [at(*p) for p in ((-7, -28, 0), (-5.5, -36, 0), (0, -38.5, 0), (5.5, -36, 0), (7, -28, 0))]
        if h: P = P[:3] if h < 0 else P[2:]
        for p, q in zip(P, P[1:]): c.limb(p, q, 2.6, 2.6, br)
    return c.render()


def toll_anims(k, m=None):
    """All its animations with the crack k wide."""
    F = lambda lift=5, roll=0, pitch=0, yaw=0, glow=1, dx=0, ck=k: first_toll(lift, roll, pitch, yaw, ck, glow, dx, m)
    A = {}
    A['idle'] = (5, [F(6 + S(t) * 2, S(t + 1) * .05) for t in T4])
    A['move'] = (7, [F(7 + abs(S(t)) * 3, S(t) * .16, 0, S(t) * .15) for t in T4])
    A['swing_wind'] = (0, [F(8, .12), F(11, .34, dx=-3), F(13, .52, dx=-6), F(13, .5, dx=-5, glow=1.6)])
    A['swing'] = (0, [F(9, .1), F(8, -.45, dx=4, glow=1.6), F(10, -.62, dx=6, glow=1.6), F(8, -.15, dx=2)])
    A['hush_wind'] = (0, [F(7, 0, -.15), F(9, 0, .35), F(11, 0, .8)])
    A['hush'] = (8, [F(12 + S(t), S(t) * .06, 1.2, S(t) * .12, 1.6) for t in T4])
    A['drop_wind'] = (0, [F(9, 0), F(17, -.05), F(22, .06, glow=1.6), F(23, -.05, glow=1.6)])
    A['drop'] = (0, [F(10, 0), F(-2, 0, .08), F(0, 0, 0)])
    A['stuck'] = (6, [F(0, S(t) * .09, 0, S(t) * .1, 1.6) for t in T4])
    A['whirl'] = (14, [F(8 + S(i * .785), .1, 0, i * .785) for i in range(8)])
    A['hurt'] = (0, [F(7, .2, .1, .1, 1.6, 4), F(6, -.1, .05, 0, 1.6, -2)])
    A['stun'] = (4, [F(-2, 1.42 + S(t) * .05, .5, .35 + S(t) * .12, (.4, 1.6)[i % 2], -2) for i, t in enumerate(T4)])
    return A


def toll_ring(q, W=128, H=72):
    """A ring of its cold light on the floor: outwards 0..1; the game plays it backwards for the ring that runs inwards."""
    im = Canvas(W, H); gl = ramp(COLD, 3)
    for y in range(H):
        for x in range(W):
            d = math.hypot((x + .5 - W / 2), (y + .5 - H / 2) * 1.8); r = 12 + 48 * q; w = 3.4 - 1.6 * q
            e = abs(d - r)
            if e < w: im.put(x, y, gl[2] if e < w * .45 else gl[1])
            elif abs(d - r + 9) < 1.2 and q > .1 and BAYER[y % 4][x % 4] < 8: im.put(x, y, gl[1])
    return im


HOT = (ramp('#d86028', 5), ramp('#f0b040', 3), ramp('#fff4b0', 3), ramp('#401018', 2))


def build_toll():
    for n, k in (('first_toll', .3), ('first_toll_2', .6), ('first_toll_3', .85)):
        A = toll_anims(k)
        if n.endswith('3'):
            F = first_toll
            last = F(0, 0, 0, 0, 1, part=1.0)
            A['die'] = (0, [F(4, .08, 0, 0, .9, 1.6, 3), F(2, -.08, 0, 0, .95, 1.6, -3), F(0, .04, 0, 0, 1, 1.6), F(0, 0, 0, 0, 1, part=.2), F(0, 0, 0, 0, 1, part=.6), last])
        sheet(n, A, 64, 114)
    A = toll_anims(.6, HOT)
    sheet('first_toll_hot', {a: A[a] for a in ('idle', 'move', 'swing_wind', 'swing')}, 64, 114)
    A = toll_anims(.6)
    sheet('first_toll_echo', {a: (A[a][0], [faint(f) for f in A[a][1]]) for a in ('idle', 'move', 'swing_wind', 'swing')}, 64, 114)
    sheet('toll_ring', dict(ring=(14, [toll_ring(q) for q in (0, .2, .4, .6, .8, 1)])), 64, 36)


BUILD = dict(toll=build_toll)

if __name__ == '__main__':
    for n in sys.argv[1:] or BUILD:
        BUILD[n]()
    save_meta()
