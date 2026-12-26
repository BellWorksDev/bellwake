"""The later bosses: Captain's Echo, Sexton Crake, the Ringer, the Keeper, the Undertow, the First Toll. See docs/ART.md."""
import math, sys
import numpy as np
from pix import *

S = math.sin
T4 = [i * math.pi / 2 for i in range(4)]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def dissolve(im, q, rise=0):
    """Take away a share q of the pixels in an even pattern, more at the bottom; what is left drifts up."""
    o = im.copy()
    ys, xs = np.mgrid[0:im.h, 0:im.w]
    lim = q * 1.5 - (1 - ys / im.h) * .5
    o.a[(BAYER[ys % 4, xs % 4] < lim)] = 0
    return Canvas(im.w, im.h).blit(o, 0, -rise) if rise else o


def star(im, x, y, c, r=2):
    im.line(x - r, y, x + r, y, c); im.line(x, y - r, x, y + r, c)


# ------------------------------------------------------------------ the Captain's Echo
def echo(t=0, v='d', sword=(9, 6, .5), left=(-9, 7), lean=0, dy=0, hat=0, eyes=1, mouth=0, log=0, bow=0, glow=0, el_out=0):
    """v: view d u r. sword: hand x, y from the shoulder line and blade angle (0 = right, up is negative). left: the other hand."""
    c = Clay(64, 56)
    co = ramp('#2f7088', 6); dk = ramp('#205068', 4); sk = ramp('#98d0a8', 5); wh = ramp('#d8f0e8', 4)
    gd = ramp('#c8b060', 4); st = ramp('#b8d0d8', 4)
    cx = 32 + lean * .4
    y = S(t) * 1.2 + dy
    sh = 27 + y + bow * 1.5
    hx, hy = 32 + lean * 1.3, 18.5 + y + bow * 4
    side = v == 'r'
    sw = S(t + 1) * 1.5 - lean * .8
    # the coat ends in mist instead of legs
    for i, k in enumerate((-1, 0, 1)):
        q = S(t + i * 1.9) * 1.6
        c.group().limb((cx + k * (5 if not side else 3.4), 44 + y * .5, -2 + (k == 0)), (cx + k * (8 if not side else 5) + q + sw, 52 + (k == 0) * 1.5 - abs(q) * .5, -2), 3.6, .7, co)
    c.group().cone(cx, sh - 1, 47 + y * .5, 6.6 if not side else 5, 11 if not side else 8, 0, co, curve=.05, skew=sw * .4)
    if v == 'd':       # open coat, pale waistcoat, belt
        c.slab([(cx - 2.6, sh), (cx + 2.6, sh), (cx + 3.4, sh + 17), (cx - 3.4, sh + 17)], 14, dk, n=(-.2, -.2, .9))
        c.group().limb((cx - 6.6, sh + 10, 12), (cx + 6.6, sh + 10, 12), 1.2, 1.2, dk)
        c.ball(cx, sh + 10, 15, 1.9, 1.7, 1, gd)
    elif v == 'u':
        c.limb((cx, sh + 9, 10), (cx + sw * .5, sh + 19, 11), .8, .8, dk)
        c.group().limb((cx - 6.6, sh + 9, 11), (cx + 6.6, sh + 9, 11), 1.1, 1.1, dk)
    else:
        c.group().limb((cx - 5, sh + 10, 10), (cx + 5.6, sh + 10, 10), 1.1, 1.1, dk)
    # arms: the sword hand, the other hand
    def arm(s, hand, z):
        sx = cx + s * (7.4 if not side else 1.0)
        a = (sx, sh + 1.6, z)
        h = (cx + hand[0], sh + hand[1], z + 4)
        el = ((a[0] + h[0]) / 2 + s * (1.6 if not side else 0), (a[1] + h[1]) / 2 + 1.4, z + 2)
        if el_out and s < 0:
            el = (a[0] - 7, a[1] - 1.5, z + 2)
        c.group().limb(a, el, 2.9, 2.6, co); c.limb(el, h, 2.6, 2.3, co)
        c.limb((h[0], h[1], h[2] + 1), (h[0], h[1], h[2] + 1), 2.7, 2.7, gd)
        d = math.atan2(h[1] - el[1], h[0] - el[0])
        g = (h[0] + math.cos(d) * 2.4, h[1] + math.sin(d) * 2.4, h[2] + 2)
        c.group().ball(*g, 2.2, 2.2, 2, sk)
        c.group().ball(sx, sh + .2, z + 5, 3.5, 2, 3, gd)          # epaulette
        return g
    back = v == 'u'
    fz = 8 if side else (4 if not back else 2)
    lz = -9 if side else (4 if not back else 2)
    g = arm(1, sword[:2], fz)
    l = arm(-1, left, lz)
    if sword[2] is not None:
        a = sword[2]; ux, uy = math.cos(a), math.sin(a); z = g[2] + 1
        c.group()
        P = [(g[0] + ux * k - uy * b, g[1] + uy * k + ux * b, z, r) for k, b, r in ((2, 0, 1.3), (8, -.4, 1.5), (13, .6, 1.3), (17, 2.2, .5))]
        for p, q in zip(P, P[1:]):
            c.limb(p[:3], q[:3], p[3], q[3], st)
        c.group().limb((g[0] - uy * 2.6 + ux * 1.6, g[1] + ux * 2.6 + uy * 1.6, z + 2), (g[0] + uy * 2.6 + ux * 1.6, g[1] - ux * 2.6 + uy * 1.6, z + 2), .9, .9, gd)
    # head, beard, hat
    c.group().ball(hx + (1 if side else 0), hy, 6, 6.6, 6.3, 6, sk, flat=2.2, bias=.05)
    if not back:
        bx = hx + (3 if side else 0)
        c.group().ball(bx, hy + 5, 10, 5.4 if not side else 4.4, 4.0, 4, wh)
        c.limb((bx, hy + 7, 12), (bx + sw * .5, hy + 12, 12), 3.4, 1, wh)
    else:
        c.group().ball(hx, hy + 2.6, 8, 6.4, 4.4, 5, wh); c.limb((hx, hy + 5, 12), (hx + sw * .5, hy + 11, 12), 2, 1, wh)
    if side:
        c.group().ball(hx + 8, hy + 1.4, 9, 1.8, 1.6, 2, sk)
        c.ball(hx - 4, hy + 2, 7, 3.4, 4.6, 4, wh)
    ty = hy - 4.6 - (hat > 0) * 1.5
    tl = hat * .22
    c.group()
    if not side:
        zz = 14
        c.slab([(hx - 13, ty + 2.4 - tl * 13), (hx - 9, ty - 3 - tl * 9), (hx, ty - 7.4), (hx + 9, ty - 3 + tl * 9), (hx + 13, ty + 2.4 + tl * 13), (hx + 6, ty + 1.2 + tl * 6), (hx, ty + .6), (hx - 6, ty + 1.2 - tl * 6)], zz, dk, n=(-.3, -.5, .7))
        c.ball(hx, ty - 2.4, zz, 7, 4.8, 2, dk)
        c.limb((hx - 12.4, ty + 2.4 - tl * 13, zz + 3), (hx, ty + .6, zz + 4), .8, .9, gd); c.limb((hx, ty + .6, zz + 4), (hx + 12.4, ty + 2.4 + tl * 13, zz + 3), .9, .8, gd)
        if not back:
            c.group().ball(hx, ty - 2.8, zz + 6, 1.9, 1.9, 1, gd)
    else:
        c.slab([(hx - 9, ty + 2.6 - tl * 9), (hx - 7, ty - 4), (hx - 1, ty - 8), (hx + 5, ty - 5.4), (hx + 12, ty + 2.4 + tl * 12), (hx + 5, ty + 1.2), (hx - 3, ty + 1.2)], 14, dk, n=(-.3, -.5, .7))
        c.ball(hx, ty - 2.8, 14, 6.4, 4.8, 2, dk)
        c.limb((hx - 8.4, ty + 2.4 - tl * 9, 17), (hx + 1, ty + .8, 18), .8, .9, gd); c.limb((hx + 1, ty + .8, 18), (hx + 11.4, ty + 2.4 + tl * 11, 17), .9, .8, gd)
        c.group().ball(hx + 1, ty - 3, 20, 1.7, 1.7, 1, gd)
    im = c.render()
    ex, ey = int(round(hx)), int(round(hy)) + 1
    E = '#f8f8c0'
    if v == 'd':
        for s in (-4, 2):
            if eyes == 1:
                im.rect(ex + s, ey - 1, 3, 3, INK); im.rect(ex + s + 1, ey - 1, 1, 2, E)
            elif eyes == 2:
                im.rect(ex + s, ey - 1, 3, 3, E); im.rect(ex + s + 1, ey, 1, 1, INK)
            else:
                im.rect(ex + s, ey, 3, 1, INK)
        if mouth:
            im.rect(ex - 2, ey + 4, 4, 1 + mouth, INK)
    elif side:
        if eyes:
            im.rect(ex + 4, ey - 1, 2, 3, INK); im.rect(ex + 4, ey - 1, 1, 2, E)
        else:
            im.rect(ex + 3, ey, 3, 1, INK)
        if mouth:
            im.rect(ex + 5, ey + 4, 3, 1 + mouth, INK)
    if log:
        x, yy = int(cx) - 7, int(sh + 6)
        im.rect(x - 1, yy - 1, 15, 13, INK); im.rect(x, yy, 13, 9, gd[1]); im.rect(x, yy, 13, 1, gd[2]); im.rect(x, yy, 2, 9, gd[0])
        im.rect(x + 1, yy + 9, 12, 2, wh[-1]); im.rect(x, yy + 9, 1, 2, gd[0])
        im.rect(x + 6, yy + 2, 3, 3, gd[3]); im.rect(x + 5, yy + 5, 5, 1, gd[3]); im.rect(x + 7, yy + 6, 1, 1, gd[3])
        for k in (-2, 14):
            im.rect(x + k, yy + 4, 2, 4, sk[-2]); im.rect(x + k, yy + 8, 2, 1, INK)
    if el_out == 2:
        star(im, int(l[0]) - 3, int(l[1]) - 3, '#f8f8f8', 3)
    if glow:
        star(im, int(g[0]) + 1, int(g[1]) - 2, '#f8f8f8', glow)
    return im


def build_echo():
    A = {}
    R = {'d': dict(sword=(10, 8, .9), left=(-10, 8)), 'u': dict(sword=(10, 8, .6), left=(-10, 8)), 'r': dict(sword=(5, 8, .5), left=(2, 8))}
    W = {'d': [dict(sword=(12, -3, -1.9), left=(-9, 5), lean=1), dict(sword=(13, -6, -2.2), left=(-8, 3), lean=2, dy=-1, eyes=2)],
         'u': [dict(sword=(12, -1, -1.1), left=(-9, 5), lean=1), dict(sword=(13, -4, -.7), left=(-8, 5), lean=2, dy=-1)],
         'r': [dict(sword=(-4, -3, -2.2), left=(5, 5), lean=-1.5), dict(sword=(-7, -5, -2.7), left=(7, 4), lean=-3, eyes=2)]}
    H = {'d': [dict(sword=(5, 9, 1.4), left=(-11, 4), lean=0, dy=2, mouth=2), dict(sword=(-7, 10, 2.5), left=(-10, 2), lean=-2, dy=2, mouth=1)],
         'u': [dict(sword=(6, -4, -1.5), left=(-10, 6), dy=-2), dict(sword=(-5, -3, -2.5), left=(-10, 8), lean=-2, dy=-2)],
         'r': [dict(sword=(10, 0, -.5), left=(-3, 6), lean=3, mouth=2), dict(sword=(10, 7, .8), left=(-4, 5), lean=4, dy=1, mouth=1)]}
    for v in 'dur':
        A['idle_' + v] = (5, [echo(t, v, **R[v]) for t in T4])
        ln = 2 if v == 'r' else 0
        A['walk_' + v] = (8, [echo(t, v, lean=ln, dy=-1 if v != 'd' else 1, **R[v]) for t in T4])
        A['wind_' + v] = (0, [echo(0, v, **k) for k in W[v]])
        A['slash_' + v] = (0, [echo(1, v, **k) for k in H[v]])
    A['salute'] = (0, [echo(0, sword=(10, 8, 1.4), left=(-11, 0)), echo(0, sword=(10, 9, 1.5), left=(-8, -7), dy=-1, el_out=1), echo(1, sword=(10, 9, 1.5), left=(-8, -7), dy=-1, eyes=2, el_out=2)])
    A['order'] = (0, [echo(0, sword=(8, -7, -1.5), left=(-9, 6), dy=1, mouth=1), echo(0, sword=(8, -8, -1.4), left=(-9, 5), dy=0, eyes=2, mouth=2, glow=3), echo(1, sword=(5, 5, 1.5), left=(-12, 2), dy=1, eyes=2, mouth=3)])
    A['stun'] = (4, [echo(t, sword=(10, 11, 1.4), left=(-10, 11), hat=s, eyes=0, bow=1, lean=s) for t, s in ((0, 1), (1.5, .4), (3, 1), (4.5, 1.5))])
    A['hurt'] = (0, [echo(0, sword=(13, 2, -.4), left=(-13, 2), lean=-1.5, dy=-2, eyes=0, mouth=2, hat=1)])
    A['give'] = (3, [echo(t, sword=(5, 10, None), left=(-5, 10), log=1, bow=.6, eyes=0) for t in (0, 1.6)])
    last = [echo(t, sword=(10, 10, None), left=(-8, -7), eyes=0, dy=-1, el_out=1) for t in (0, 1, 2, 3, 4)]
    A['fade'] = (5, [dissolve(f, q, r) for f, q, r in zip(last, (0, .22, .42, .62, .82), (0, 0, 1, 2, 4))])
    sheet('echo_captain', A, 32, 53)


# ------------------------------------------------------------------ Sexton Crake
def rope(c, pts, r=1.25, z=20, sally=None):
    """A twisted bell-rope through the points; sally = (from, to) as shares of its length: the thick red and white grip."""
    P = []
    for i in range(len(pts) - 1):          # smooth curve through the points
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        n = max(2, int(math.dist(p1, p2) / 2.2))
        for k in range(n):
            u = k / n
            P.append(tuple(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3) for a, b, d, e in zip(p0, p1, p2, p3)))
    P.append(pts[-1])
    ro = ramp('#d8c8a0', 4); re = ramp('#b84850', 4)
    c.group()
    n = len(P) - 1
    for i, (a, b) in enumerate(zip(P, P[1:])):
        q = i / n
        if sally and sally[0] <= q <= sally[1]:
            c.limb((*a, z), (*b, z), r + 1.1, r + 1.1, re if (i // 2) % 2 else ro)
        else:
            c.limb((*a, z), (*b, z), r, r, ro, bias=-.28 if i % 2 else 0)


def crake(t=0, v='d', L=(-9, 9), R=(9, 9), step=0, lean=0, dy=0, bow=0, book=1, line=None, sally=None, lamp=1, cap=0, eyes=1, mouth=0,
          finger=0, kneel=0, glow=0, lz=None, rz=None):
    """L, R: hands from the shoulder line. book: 0 none, 1 shut in the left hand, 2 open in front, 3 on the floor. line: rope points from the
    feet. lamp: 0 none, 1 at the belt, 2 in the left hand. cap: how crooked; 9 = fallen off."""
    W, H, X, Y = 96, 108, 48, 72
    c = Clay(W, H)
    co = ramp('#74749a', 6); dk = ramp('#48405c', 4); sk = ramp('#e0c0a8', 4); cr = ramp('#d8c8a0', 4); gd = ramp('#d0a040', 4)
    br = S(t) * .7
    y = br + dy + kneel * 9
    cx = X + lean * .5
    sh = Y - 30 + y + bow * 1.6
    hx, hy = X + lean * 1.4, Y - 39 + y + bow * 4.5
    side, back = v == 'r', v == 'u'
    sw = -step * 1.2
    if not kneel:
        for s in (-1, 1):
            up = max(0, s * step) * 2
            fx = cx + (s * 4.4 if not side else s * step * 4.6)
            c.group().ball(fx + (1.4 if side else 0), Y - 2 - up, 6 - s, 3.6, 2.4, 3, dk)
    hem = Y - 3
    w1 = (13 if not side else 9.5) + kneel * 2.5
    c.group().cone(cx, sh - 1, hem, 6 if not side else 4.8, w1, 0, co, curve=-.10, skew=sw)
    c.group().cone(cx + sw * .92, hem - 3, hem, w1 - .9, w1 + .2, 1.5, gd, skew=sw * .08)
    if not back and not side:              # long front panel with a gold edge
        c.group().slab([(cx - 2.6, sh + 3), (cx + 2.6, sh + 3), (cx + 4 + sw, hem - 3), (cx - 4 + sw, hem - 3)], 15, dk, n=(-.3, -.2, .9))
        for i in range(3):
            c.ball(cx + sw * i * .2, sh + 6 + i * 5, 16, 1, 1, 1, gd)
    elif back:
        c.limb((cx, sh + 9, 10), (cx + sw, hem - 4, 14), .7, .7, dk)
    c.group().cone(cx, sh - 2.5, sh + 7, 4.5, 10 if not side else 7.2, 3, dk, curve=.25)       # shoulder cape
    def arm(s, hand, z):
        sx = cx + s * (7.6 if not side else .8)
        a = (sx, sh + 3.4, z); h = (cx + hand[0], sh + hand[1], z + 5)
        out = 2.6 if not side else -1
        el = ((a[0] + h[0]) / 2 + s * out, (a[1] + h[1]) / 2 + 1.6, z + 2)
        c.group().limb(a, el, 2.6, 2.7, co); c.limb(el, h, 2.8, 3.3, co)
        d = math.atan2(h[1] - el[1], h[0] - el[0])
        g = (h[0] + math.cos(d) * 2.6, h[1] + math.sin(d) * 2.6, h[2] + 2)
        c.limb((h[0] + math.cos(d) * .8, h[1] + math.sin(d) * .8, h[2] + 1), (h[0] + math.cos(d), h[1] + math.sin(d), h[2] + 1), 2.7, 2.7, dk)
        c.group().ball(*g, 2.1, 2.1, 2, sk)
        return g
    fz = 9 if side else (5 if not back else 1)
    r = arm(1, R, fz if rz is None else rz)
    l = arm(-1, L, (-8 if side else fz) if lz is None else lz)
    if finger:
        c.group().limb((r[0], r[1], r[2] + 1), (r[0] + .6, r[1] - 4.4, r[2] + 1), 1, .9, sk)
    if line:
        rope(c, [(r[0], r[1]) if p == 'R' else (l[0], l[1]) if p == 'L' else (X + p[0], Y + p[1]) for p in line], z=22 if not back else -3, sally=sally)
        for g, on in ((r, 'R' in line), (l, 'L' in line)):
            if on:
                c.group().ball(g[0], g[1], 25 if not back else 0, 2.1, 2.1, 2, sk)
    # head: long pale face, grey hair to the collar, tall square cap
    c.group().limb((hx, hy + 5, 6), (cx, sh, 6), 3.4, 3.8, cr)
    c.group().ball(hx + (.8 if side else 0), hy + .8, 8, 5.4, 6.6, 6, sk, flat=2)
    if back:
        c.group().ball(hx, hy, 12, 5.9, 6.4, 5, cr, bias=-.22)
    elif side:
        c.group().ball(hx - 3, hy + .4, 13, 3.4, 5.8, 3, cr, bias=-.22)
        c.group().limb((hx + 5.4, hy + .6, 12), (hx + 7.4, hy + 2.6, 12), 1, 1.3, sk)
    else:
        for s in (-1, 1):
            c.group().limb((hx + s * 5, hy - 2, 13), (hx + s * 5.4, hy + 4.4, 13), 1.6, 1.3, cr, bias=-.22)
        c.ball(hx, hy + 2.2, 15, 1, 1.9, 2, sk, bias=.1)
    if cap != 9:
        tl = cap * .2; q = 6.6 if not side else 6.2
        c.group()
        P = lambda a, b: (hx + a * math.cos(tl) - b * S(tl) + cap, hy - 4 + a * S(tl) + b * math.cos(tl))
        c.slab([P(-q, .6), P(-q - 1.2, -7.6), P(0, -9), P(q + 1.2, -7.6), P(q, .6)], 20, dk, n=(-.35, -.25, .85))
        c.slab([P(-q - 1.2, -7.6), P(0, -10.6), P(q + 1.2, -7.6), P(0, -5.6)], 21, dk, n=(-.5, -.7, .5))
        c.group().limb((*P(-q, 0), 22), (*P(q, 0), 22), 1.1, 1.1, gd)
    elif kneel or book == 3:
        c.group().slab([(X + 15, Y - 7), (X + 26, Y - 8), (X + 25, Y - 1), (X + 16, Y)], 20, dk, n=(-.35, -.25, .85))
        c.group().limb((X + 16, Y - 1, 21), (X + 25, Y - 2, 21), 1, 1, gd)
    im = c.render()
    ex, ey = int(round(hx)), int(round(hy)) + 1
    PG, PD = cr[3], cr[1]
    if v == 'd':                            # round spectacles, thin mouth
        for s in (-5, 1):
            im.rect(ex + s, ey - 2, 4, 4, INK)
            if eyes == 1:
                im.rect(ex + s + 1, ey - 1, 2, 2, PG); im.rect(ex + s + 1 + (s < 0), ey, 1, 1, INK)
            elif eyes == 2:                 # light on the glasses
                im.rect(ex + s + 1, ey - 1, 2, 2, '#f8f8f0')
            elif eyes == 3:                 # wide with fright
                im.rect(ex + s, ey - 3, 4, 5, INK); im.rect(ex + s + 1, ey - 2, 2, 3, '#f8f8f0'); im.rect(ex + s + 1, ey - 1, 1, 1, INK)
            else:
                im.rect(ex + s, ey - 2, 4, 4, sk[1]); im.rect(ex + s, ey, 4, 1, INK)
        im.rect(ex - 1, ey - 1, 2, 1, INK)
        if mouth:
            im.rect(ex - 1, ey + 4, 2 + (mouth > 1), mouth, INK)
        else:
            im.rect(ex - 2, ey + 4, 4, 1, sk[0])
    elif side:
        im.rect(ex + 2, ey - 2, 4, 4, INK)
        im.rect(ex + 3, ey - 1, 2, 2, '#f8f8f0' if eyes else sk[1])
        if eyes == 1:
            im.rect(ex + 4, ey, 1, 1, INK)
        im.rect(ex - 1, ey - 1, 3, 1, INK)
        im.rect(ex + 3, ey + 4, 3, 1 + mouth, INK if mouth else sk[0])
    def shut_book(x, yy):
        im.rect(x - 1, yy - 1, 11, 13, INK); im.rect(x, yy, 9, 11, dk[1]); im.rect(x, yy, 9, 1, dk[2]); im.rect(x + 7, yy + 1, 2, 9, PG)
        im.rect(x + 1, yy + 2, 5, 1, gd[2]); im.rect(x + 1, yy + 8, 5, 1, gd[2]); im.rect(x + 3, yy + 4, 1, 3, gd[3]); im.rect(x, yy, 1, 11, gd[1])
    lx, ly = int(round(l[0])), int(round(l[1]))
    if book == 1 and not back:
        x = lx - 4 if not side else lx - 1
        shut_book(x, ly - 8); im.rect(x + 2, ly + 2, 4, 2, sk[2]); im.rect(x + 2, ly + 4, 4, 1, INK)
    elif book == 1:
        shut_book(lx - 6, ly - 8)
        im.a[:, X - 11:X + 12][Canvas(1, 1).a[0, 0, 3] > 1] = 0
    elif book == 2 and not back:            # open, pages toward him, covers toward us
        x, yy = (int(cx) - 10, int(sh + 5)) if not side else (int(cx) + 6, int(sh + 3))
        w = 9 if not side else 5
        for k in (0, 1):
            x0 = x + k * w
            im.rect(x0 - 1, yy - 1 + (0 if k else 0), w + 2, 13, INK)
        for k in (0, 1):
            x0 = x + k * w
            im.rect(x0 + (k > 0), yy, w - (k > 0), 11, dk[2 - k]); im.rect(x0 + 1, yy - 1, w - 1, 1, PG); im.rect(x0 + 1, yy - 2, w - 2, 1, INK)
            im.rect(x0 + 2, yy + 2, w - 4, 1, gd[2]); im.rect(x0 + 2, yy + 8, w - 4, 1, gd[2])
        im.rect(x + w - 1, yy, 2, 11, gd[1])
        im.rect(x - 2, yy + 5, 3, 3, sk[2]); im.rect(x - 2, yy + 8, 3, 1, INK)
    elif book == 3:
        x, yy = X - 27, Y - 5
        im.poly([(x - 1, yy + 6), (x + 2, yy - 1), (x + 9, yy + 1), (x + 16, yy - 1), (x + 19, yy + 6), (x + 9, yy + 7)], INK)
        im.poly([(x + 1, yy + 4), (x + 3, yy), (x + 8, yy + 2), (x + 8, yy + 5)], PG); im.poly([(x + 10, yy + 5), (x + 10, yy + 2), (x + 15, yy), (x + 17, yy + 4)], PG)
        im.rect(x + 4, yy + 2, 3, 1, PD); im.rect(x + 12, yy + 2, 3, 1, PD)
    if lamp and not (back and lamp == 1):   # the Vigil Lantern
        x, yy = (int(cx) + (7 if not side else 1), int(sh + 14)) if lamp == 1 else (lx - 3, ly + 1)
        im.rect(x + 2, yy - 2, 3, 2, INK); im.rect(x, yy, 7, 9, INK)
        im.rect(x + 1, yy + 1, 5, 1, gd[2]); im.rect(x + 1, yy + 7, 5, 1, gd[1]); im.rect(x + 1, yy + 2, 5, 5, gd[3]); im.rect(x + 2, yy + 3, 3, 3, '#f8f8f0')
        if glow:
            for a in range(8):
                u, w = math.cos(a * math.pi / 4), S(a * math.pi / 4)
                im.line(int(x + 3 + u * 8), int(yy + 4 + w * 8), int(x + 3 + u * (8 + glow * 2)), int(yy + 4 + w * (8 + glow * 2)), gd[3])
    if not back:
        for g, on in ((l, lamp == 2),):
            if on:
                im.rect(lx - 1, ly - 2, 4, 3, sk[2]); im.rect(lx - 1, ly - 3, 4, 1, INK)
    return im


def build_crake():
    A = {}
    coil = lambda k=0: dict(line=['R', (15, -12), (19 + k, -3), (13 + k, -1), (12 + k, -5), (22 + k, -1)], sally=(.05, .35))
    side = lambda k=0: dict(line=['R', (13, -11), (17 + k, -2), (10 + k, -1), (20 + k, 0)], sally=(.05, .35))
    B = {'d': dict(L=(-10, 9), R=(11, 9)), 'u': dict(L=(-10, 9), R=(11, 9)), 'r': dict(L=(3, 9), R=(6, 10))}
    rp = lambda v, k=0: side(k) if v == 'r' else coil(k)
    for v in 'dur':
        A['idle_' + v] = (4, [crake(t, v, **B[v], **rp(v)) for t in T4])
        A['walk_' + v] = (7, [crake(0, v, step=s, dy=d, lean=1.5 if v == 'r' else 0, **B[v], **rp(v, -s)) for s, d in ((1, 0), (0, -1), (-1, 0), (0, -1))])
    A['read'] = (0, [crake(0, L=(-9, 8), R=(9, 8), book=2, bow=.5), crake(0, L=(-9, 8), R=(12, -4), book=2, finger=1, mouth=1), crake(0, L=(-9, 8), R=(12, -6), book=2, finger=1, mouth=2, eyes=2, dy=-1)])
    A['snap'] = (0, [crake(0, L=(-4, 9), R=(5, 9), book=1, bow=.6, eyes=2, lz=8, rz=6)])
    A['guard'] = (4, [crake(t, L=(-13, 4), R=(13, 4), book=0, eyes=2, line=[(-22, -14), 'L', (0, -25.5 + k), 'R', (21, -13)], sally=(.38, .62)) for t, k in ((0, 0), (2, 1))])
    up = dict(L=(-10, 8), sally=(.0, .14))
    A['wind_d'] = (0, [crake(0, R=(12, -4), line=['R', (22, -42), (30, -30), (28, -16)], **up), crake(0, R=(11, -9), dy=-1, lean=1, eyes=2, line=['R', (4, -55), (-18, -52), (-30, -40), (-26, -30)], **up)])
    A['lash_d'] = (0, [crake(0, R=(12, 2), dy=1, mouth=2, line=['R', (24, -20), (22, 4), (8, 14)], **up), crake(0, R=(13, 5), dy=2, bow=.6, mouth=2, line=['R', (14, -8), (5, 12), (1, 33)], **up), crake(0, R=(13, 7), dy=1, line=['R', (17, -6), (7, 6), (11, 14), (3, 22)], **up)])
    A['wind_u'] = (0, [crake(0, 'u', R=(13, 4), line=['R', (24, -20), (28, -6), (20, 4)], **up), crake(0, 'u', R=(14, 6), dy=1, lean=1, line=['R', (26, -14), (22, 8), (4, 16), (-10, 12)], **up)])
    A['lash_u'] = (0, [crake(0, 'u', R=(13, -4), dy=-1, line=['R', (27, -42), (22, -58), (6, -62)], **up), crake(0, 'u', R=(9, -9), dy=-2, line=['R', (11, -54), (3, -70)], **up), crake(0, 'u', R=(12, -2), line=['R', (19, -48), (10, -54), (16, -62)], **up)])
    sd = dict(L=(3, 8), sally=(.0, .14))
    A['wind_r'] = (0, [crake(0, 'r', R=(-6, -3), lean=-1, line=['R', (-20, -40), (-30, -28), (-26, -14)], **sd), crake(0, 'r', R=(-8, -6), lean=-3, eyes=2, line=['R', (-22, -48), (-40, -40), (-42, -24), (-32, -18)], **sd)])
    A['lash_r'] = (0, [crake(0, 'r', R=(6, -7), lean=1, mouth=1, line=['R', (12, -52), (30, -50), (38, -38)], **sd), crake(0, 'r', R=(12, 2), lean=4, dy=1, step=.8, mouth=1, line=['R', (28, -24), (45, -21)], **sd), crake(0, 'r', R=(10, 6), lean=2, step=.5, line=['R', (22, -14), (32, -6), (42, -4)], **sd)])
    A['toll'] = (0, [crake(0, L=(-10, 8), R=(10, -13), dy=-1, line=[(13, -72), (13, -56), 'R', (15, -30), (19, -20)], sally=(.35, .68), rz=16),
                     crake(0, L=(8, -4), R=(10, -16), book=0, dy=-2, eyes=2, line=[(12, -72), (12, -58), 'R', 'L', (13, -26), (18, -16)], sally=(.25, .62), lz=16, rz=16),
                     crake(0, L=(8, 8), R=(10, 2), book=0, dy=3, lean=1, bow=.8, mouth=1, line=[(12, -72), (12, -50), 'R', 'L', (14, -8), (22, -1)], sally=(.5, .8), lz=16, rz=16)])
    A['lamp'] = (0, [crake(0, L=(-13, 2), R=(11, 9), book=0, lamp=2, **coil()), crake(0, L=(-12, -8), R=(11, 9), book=0, lamp=2, eyes=2, dy=-1, glow=1, **coil()), crake(0, L=(-12, -8), R=(11, 9), book=0, lamp=2, eyes=2, dy=-1, mouth=2, glow=3, **coil())])
    A['shock'] = (0, [crake(0, L=(-14, -4), R=(14, -4), dy=-3, book=0, eyes=3, mouth=3, cap=1), crake(0, L=(-7, -8), R=(7, -8), dy=0, book=3, eyes=3, mouth=2, cap=2, lz=16, rz=16)])
    A['stun'] = (5, [crake(t, L=(-7 + k, -8), R=(7 + k, -8), book=3, eyes=e, mouth=1, cap=2 + k, lean=k * 2, bow=.6, lz=16, rz=16) for t, k, e in ((0, -1, 3), (1.5, 0, 3), (3, 1, 3), (4.5, 0, 0))])
    A['hurt'] = (0, [crake(0, L=(-14, 1), R=(14, 0), book=3, eyes=0, mouth=2, cap=2, lean=-2, dy=-2)])
    A['fall'] = (6, [crake(0, L=(-13, 0), R=(13, -1), book=3, eyes=3, mouth=2, cap=2, lean=2, dy=-1), crake(0, L=(-11, 6), R=(11, 6), book=3, eyes=0, mouth=1, cap=9, kneel=.5, bow=.6), crake(0, L=(-9, 10), R=(9, 10), book=3, eyes=0, cap=9, kneel=1, bow=1)])
    A['beaten'] = (3, [crake(t, L=(-9, 10), R=(9, 10), book=3, eyes=0, cap=9, kneel=1, bow=1) for t in (0, 2.4)])
    A['give'] = (3, [crake(t, L=(-8, 3), R=(9, 10), book=3, eyes=1, cap=9, kneel=1, lamp=2, glow=0, lz=14) for t in (0, 2.4)])
    sheet('sexton_crake', A, 48, 72)


# ------------------------------------------------------------------ The Ringer
def ringer(t=0, n=4, L=(-31, 14), R=(31, 14), dx=0, dy=0, tilt=0, hat=(0, 0, 0), glow=1, kick=0, snap=0, slack=0):
    """Empty ringer's clothes on ropes. n: ropes left (4 all, 3 = his arm on the right of the picture cut, 2 both arms cut, 1 = only the left
    shoulder rope). L, R: hands from the collar. tilt: body angle. snap: 1 = torn end flies up. The ropes leave the top edge at -31, -13, 13, 31."""
    W, H, X, Y = 128, 128, 64, 120
    c = Clay(W, H)
    li = ramp('#d8c8a0', 4); rd = ramp('#984840', 4); le = ramp('#a87038', 3); dk = ramp('#483c50', 3)
    ox, oy = X + dx + S(t) * 1.2, Y - 66 + dy + S(t * 2) * .6
    ca, sa = math.cos(tilt), S(tilt)
    P = lambda x, y: (ox + x * ca - y * sa, oy + x * sa + y * ca)
    # ropes
    sl, sr = P(-13, 3), P(13, 3)
    hl, hr = (ox + L[0], oy + L[1]), (ox + R[0], oy + R[1])
    def tie(x, p, z):
        m = (x + (p[0] - x) * .5 + slack * (4 if x > X else -4), p[1] * .5)
        rope(c, [(x, -4), m, p] if slack else [(x, -4), p], r=1.5, z=z)
    tie(X - 13, sl, -6)
    if n > 1: tie(X + 13, sr, -6)
    if n > 2: tie(X - 31, (hl[0], hl[1] - 5), 14)
    if n > 3: tie(X + 31, (hr[0], hr[1] - 5), 14)
    if snap:
        x, p = {3: (31, hr), 2: (-31, hl), 1: (13, sr)}[n]
        rope(c, [(X + x, -4), (X + x * 1.05, 10), (X + x * 1.25, 17 - snap * 3)], r=1.5, z=14)
        rope(c, [(p[0], p[1] - 4), (p[0] + (4 if x > 0 else -4), p[1] - 14), (p[0] + (11 if x > 0 else -11), p[1] - 12 + snap * 4)], r=1.5, z=14)
    # boots swing a little behind the body
    for s in (-1, 1):
        k = tilt * .5 + S(t - .8) * .08 + kick * s
        a = P(s * 6, 34); b = (a[0] - S(k) * 13, a[1] + math.cos(k) * 11)
        c.group().limb((*a, -2), (*b, -2), 4.2, 3.6, dk)
        c.group().ball(b[0] + s * 1.5, b[1] + 3, 1, 5.6, 3.8, 4, le, rot=s * .15)
    # smock
    c.group().slab([P(-12, 1), P(12, 1), P(17, 37), P(9, 40), P(3, 37), P(-4, 40), P(-10, 37), P(-17, 39)], 0, li, n=(-.35, -.2, .9))
    c.limb((*P(5, 24), 3), (*P(7, 37), 3), 1, 1.4, li, bias=-.25); c.limb((*P(-7, 25), 3), (*P(-9, 36), 3), 1, 1.2, li, bias=-.2)
    # waistcoat, open at the neck
    c.group().ball(*P(-6.5, 13), 6, 9, 14, 7, rd, rot=tilt + .1); c.ball(*P(6.5, 13), 6, 9, 14, 7, rd, rot=tilt - .1)
    c.group().limb((*P(-12, 24), 13), (*P(12, 24), 13), 1.7, 1.7, le)
    for i in range(3):
        c.group().ball(*P(0, 9 + i * 5), 16, 1.3, 1.3, 1, li)
    # collar: a ring with nothing in it
    c.group().ball(*P(0, -1), 10, 11, 5.4, 6, li, rot=tilt)
    c.group().ball(*P(0, -2.2), 17, 7.6, 3, 1, dk, rot=tilt, bias=-.6)
    # sleeves and gloves
    for s, h in ((-1, hl), (1, hr)):
        a = P(s * 12, 5)
        d = math.dist(a, h); sag = max(0, 30 - d) * .35
        m = ((a[0] + h[0]) / 2 + s * sag, (a[1] + h[1]) / 2 + (3 if h[1] < a[1] + 16 else 0))
        u = (h[0] + (m[0] - h[0]) * .3, h[1] + (m[1] - h[1]) * .3)
        c.group().ball(a[0], a[1], 7, 5.6, 5.4, 5, li)
        c.limb((*a, 7), (*m, 9), 4.8, 5.4, li); c.limb((*m, 9), (*u, 11), 5.4, 4.2, li)
        c.group().limb((*u, 13), (h[0], h[1], 14), 4.4, 4.4, le)
        c.group().ball(h[0], h[1] + 2, 16, 7, 6.6, 6, le); c.ball(h[0] - s * 5, h[1] - 1, 18, 2.6, 3.6, 2, le)
    # cap, floating over the empty collar
    q = tilt + hat[2]
    hx, hy = P(0, -17); hx += hat[0]; hy += hat[1] + S(t * 2 + 1) * .8
    Q = lambda x, y: (hx + x * math.cos(q) - y * S(q), hy + x * S(q) + y * math.cos(q))
    c.group().ball(*Q(0, -1), 8, 12.5, 6, 8, rd, rot=q); c.group().ball(*Q(0, 3.6), 14, 9.5, 2.4, 4, dk, rot=q); c.group().ball(*Q(0, -7), 9, 1.8, 1.6, 2, li)
    im = c.render()
    if glow:                                # the only thing where a face should be
        x, y = P(0, -7); r = [0, 1.6, 2.6, 4][glow]
        im.ellipse(x, y, r + 1.4, r + 1.4, '#589cb8'); im.ellipse(x, y, r, r, '#c8f8f8')
    return im


def build_ringer():
    A = {}
    limp = lambda s, k=0: (s * (17 + k), 33)
    hands = {4: {}, 3: dict(R=limp(1)), 2: dict(L=limp(-1), R=limp(1)), 1: dict(L=(-16, 34), R=(9, 36), tilt=.42, dx=-7, dy=3)}
    def pose(n, **k):
        d = dict(hands[n], n=n); d.update(k); return d
    for n in (4, 3, 2, 1):
        A[f'idle{n}'] = (5, [ringer(t, **pose(n, **({'tilt': .42 + S(t) * .1} if n == 1 else {}))) for t in T4])
        sg = 1 if n != 2 else -1
        A[f'hurt{n}'] = (0, [ringer(0, **pose(n, tilt=(.42 if n == 1 else 0) - .16, dx=hands[n].get('dx', 0) + 4, dy=-2, hat=(3, -5, .3), glow=3, kick=.25))])
    for n in (3, 2, 1):                     # the moment a rope tears: two frames, then idle
        o = {3: dict(tilt=-.2, dx=-4), 2: dict(tilt=.2, dx=4), 1: dict(tilt=.75, dx=-10, dy=6)}[n]
        A[f'cut{n}'] = (0, [ringer(0, snap=1, hat=(0, -8, -.3), glow=3, kick=.4, **pose(n, **o)), ringer(0, snap=2, hat=(2, -3, .2), glow=2, kick=.2, **pose(n, **{k: v * .5 if n > 1 else v * .8 for k, v in o.items()}))])
    up = [((-31, -8), -2), ((-31, -22), -5)]
    A['raise4'] = (0, [ringer(0, L=h, R=(-h[0], h[1]), dy=d, glow=2 + i, hat=(0, -i * 2, 0)) for i, (h, d) in enumerate(up)])
    A['slam4'] = (0, [ringer(0, L=(-31, 34), R=(31, 34), dy=4, glow=3, hat=(0, -5, 0), kick=.2), ringer(0, L=(-31, 47), R=(31, 47), dy=10, glow=2, hat=(0, 3, 0), kick=.3)])
    A['stuck4'] = (5, [ringer(t, L=(-31, 47 - S(t * 2) * .6), R=(31, 47 - S(t * 2) * .6), dy=10, tilt=S(t) * .07, hat=(S(t) * 2, 2, .15)) for t in T4])
    A['raise3'] = (0, [ringer(0, 3, L=h, R=limp(1, i), dy=d, tilt=-.06 - i * .06, glow=2 + i) for i, (h, d) in enumerate(up)])
    A['slam3'] = (0, [ringer(0, 3, L=(-31, 34), R=limp(1, 4), dy=4, tilt=-.1, glow=3, hat=(0, -5, 0)), ringer(0, 3, L=(-31, 47), R=limp(1, 0), dy=10, tilt=-.16, glow=2, hat=(0, 3, 0), kick=.2)])
    A['stuck3'] = (5, [ringer(t, 3, L=(-31, 47 - S(t * 2) * .6), R=limp(1), dy=10, tilt=-.14 + S(t) * .05, hat=(S(t) * 2, 2, .2)) for t in T4])
    A['draw2'] = (0, [ringer(0, 2, L=(-13, 34), R=(20, 31), dx=8, dy=-2, tilt=-.22, glow=2), ringer(0, 2, L=(-6, 35), R=(24, 28), dx=16, dy=-6, tilt=-.42, glow=3)])
    A['swing2'] = (0, [ringer(0, 2, L=(-8, 37), R=(28, 27), dx=9, dy=3, tilt=-.2, glow=3), ringer(0, 2, L=(-12, 38), R=(30, 24), dy=8, glow=3), ringer(0, 2, L=(-24, 27), R=(8, 36), dx=-10, dy=3, tilt=.26, glow=3), ringer(0, 2, L=(-31, 20), R=(4, 36), dx=-17, dy=-5, tilt=.48, glow=2)])
    A['stuck2'] = (5, [ringer(t, 2, L=(-14, 36), R=(14, 36), dy=12, tilt=S(t) * .2, slack=1, hat=(S(t) * 3, 3, .25)) for t in T4])
    A['draw1'] = (0, [ringer(0, 1, **{k: v for k, v in dict(L=(-20, 24), R=(-4, 34), tilt=.2, dx=-8, dy=-3).items()}, glow=2), ringer(0, 1, L=(-12, 20), R=(10, 21), tilt=.1, dx=-10, dy=-8, glow=3, hat=(0, 2, 0))])
    A['whirl1'] = (12, [ringer(0, 1, L=l, R=r, tilt=q, dx=-9, dy=0, kick=k, glow=3) for l, r, q, k in (((-34, 8), (34, 10), .1, .5), ((-22, 14), (24, 4), .3, .3), ((-9, 20), (10, 18), .42, .1), ((-24, 5), (22, 14), .22, .3))])
    A['stuck1'] = (5, [ringer(t, 1, L=(-14, 36), R=(6, 38), tilt=.6 + S(t) * .14, dx=-9, dy=12, hat=(-S(t) * 3, 4, .3)) for t in T4])
    return A


def heap(k, t=0, cap=1):
    """The clothes come down: k 0 falling ... 1 flat on the floor."""
    c = Clay(128, 128); X, Y = 64, 120
    li = ramp('#d8c8a0', 4); rd = ramp('#984840', 4); le = ramp('#a87038', 3); dk = ramp('#483c50', 3)
    h = 1 - k
    for s in (-1, 1):
        c.group().ball(X + s * 17, Y - 3, 0, 6.5, 3.8, 4, le, rot=s * .3)
        c.group().ball(X + s * (27 + k * 5), Y - 5 - h * 14, 8, 7, 5.4, 5, le); c.limb((X + s * 12, Y - 8 - h * 24, 5), (X + s * (24 + k * 4), Y - 5 - h * 16, 5), 5, 4.4, li)
    c.group().ball(X, Y - 6 - h * 8, 3, 22 - h * 5, 6 + h * 13, 8, li); c.ball(X - 11, Y - 4, 6, 9, 4, 4, li, bias=-.15); c.ball(X + 10, Y - 4, 6, 10, 4, 4, li)
    c.group().ball(X - 5, Y - 9 - h * 15, 9, 11, 5 + h * 7, 6, rd, rot=.15); c.ball(X + 7, Y - 8 - h * 15, 9, 10, 5 + h * 7, 6, rd, rot=-.2)
    c.group().ball(X + 1, Y - 13 - h * 25, 14, 8, 3.2, 4, li); c.group().ball(X + 1, Y - 13.6 - h * 25, 19, 5.4, 1.6, 1, dk, bias=-.6)
    y = Y - 21 - h * 33 + (1 - cap) * 0
    c.group().ball(X + 2 + k * 2, y + k * 3, 20, 12.5, 6, 8, rd, rot=.2 * k); c.group().ball(X + 1.4 + k * 2, y + 4.4 + k * 3, 26, 9.5, 2.4, 4, dk, rot=.2 * k); c.group().ball(X + 3 + k * 3, y - 6 + k * 3, 21, 1.8, 1.6, 2, li)
    rope(c, [(X - 40, Y - 1), (X - 31, Y - 4), (X - 24, Y), (X - 34, Y + 1)], r=1.5, z=24)
    return c.render()


def spark(im, y, r):
    im.ellipse(65, y, r + 1.4, r + 1.4, '#589cb8'); im.ellipse(65, y, r, r, '#c8f8f8')
    return im


def build_all_ringer():
    A = build_ringer()
    A['fall'] = (8, [ringer(0, 1, L=(-25, -6), R=(25, -4), dy=6, tilt=.1, kick=.5, hat=(0, -8, .2), glow=3, snap=1), heap(0), heap(.55), heap(1)])
    A['free'] = (6, [spark(heap(1), y, r) for y, r in ((96, 2.6), (86, 3), (74, 3.2), (60, 3), (44, 2.2), (28, 1.4))])
    A['heap'] = (0, [heap(1)])
    sheet('ringer', A, 64, 120)


# ------------------------------------------------------------------ The Keeper
def keeper(t=0, v='d', L=(-13, 22), R=(17, 12), pole=.06, dx=0, dy=0, lean=0, sway=0, glow=2, shut=0, head=(0, 0, 0), crack=0, sink=0, hz=0, flare=0):
    """A lamplighter's long coat with a great lantern where the head should be. v: d u r. L, R: hands from the neck. pole: angle of the long
    snuffer pole in the right hand (0 = upright, grows clockwise; None = no pole). glow 0 out .. 3 blazing. shut: 0..1 shutters over the glass.
    head: shift and tilt of the lantern. sink: 0..1 the coat goes down. flare: length of the rays."""
    W, H, X, Y = 144, 120, 72, 104
    c = Clay(W, H)
    co = ramp('#40607c', 5); br = ramp('#c08838', 4); gv = ramp('#c8b8a0', 3)
    bob = S(t) * 1.4
    nx, ny = X + dx + lean, Y - 45 + dy + bob + sink * 26          # neck
    hem = Y - 5 + dy * .5
    side = v == 'r'
    wd = 11 if side else 14
    if sink > .4:                                                 # the empty coat folds up on the floor
        w = 15 + sink * 9
        c.group().ball(nx, Y - 6, 2, w, 7 + (1 - sink) * 8, 7, co)
        if ny + 8 < Y - 14: c.cone(nx, ny + 6, Y - 6, 11, w - 3, 1, co)
        for x, y, a, b in ((-.62, -4, 9, 4), (.6, -4, 10, 4), (.05, -3, 11, 3.4)): c.ball(nx + x * w, Y + y, 7, a, b, 4, co, rot=x * .2)
        c.limb((nx - 5, Y - 9, 9), (nx - 12, Y - 2, 9), 1, 1.4, co, bias=-.4); c.limb((nx + 6, Y - 9, 9), (nx + 11, Y - 2, 9), 1, 1.4, co, bias=-.4)
    # coat: a body, then tails that trail behind the movement
    else:
        c.group().cone(nx, ny + 2, hem - 5, 8 if side else 10, wd, 0, co, skew=-lean * .6 - sway * 2, curve=.03)
    for i in range(-2, 3) if sink <= .4 else ():
        x0 = nx + i * (4 if side else 5.2) - lean * .5 - sway * 1.6
        x1 = nx + i * (5.4 if side else 6.8) * (1 + sink * .5) - lean * .6 - sway * (5 + abs(i)) + S(t + i * 1.3) * 1.5
        c.limb((x0, hem - 13, 5 - abs(i)), (x1, hem - (0 if i % 2 else 3), 5 - abs(i)), 4.2, 1.5, co, bias=(-.12 if i % 2 else 0))
    if v == 'd' and sink <= .4:
        c.group().limb((nx, ny + 8, 12), (nx - lean * .5 - sway * 2, hem - 8, 13), .8, .8, co, bias=-.5)
        for k in range(3):
            for s in (-1, 1):
                c.group().ball(nx + s * 4 - lean * k * .1, ny + 13 + k * 5, 16, 1.3, 1.3, 1, br)
    elif v == 'u':
        c.group().limb((nx, ny + 24, 12), (nx - lean * .5 - sway * 3, hem - 5, 13), 1, 1.4, co, bias=-.5)
    # belt with a ring of keys
    by = ny + 27 if v != 'u' else ny + 22
    if sink <= .4:
        c.group().limb((nx - (8 if side else 11), by, 11), (nx + (8 if side else 11), by, 11), 1.4, 1.4, br, bias=-.2)
        if v != 'u':
            kx = nx - (2 if side else 8)
            for k in range(3):
                c.group().limb((kx + k * 2.4 - 2, by + 2, 17), (kx + k * 2.8 - 3 - sway * 2 + S(t) * .6, by + 7 + (k == 1), 17), .8, .9, br)
    # arms
    hl, hr = (nx + L[0], ny + L[1]), (nx + R[0], ny + R[1])
    sh = 5 if side else 10
    for s, h in ((-1, hl), (1, hr)):
        a = (nx + s * sh, ny + 5)
        z = (13 if s > 0 else -4) if side else (15 if v == 'd' else 4)
        z += hz
        d = math.dist(a, h); m = ((a[0] + h[0]) / 2 + s * max(0, 20 - d) * .4, (a[1] + h[1]) / 2 + 2)
        c.group().limb((*a, z), (*m, z + 1), 4.4, 4.6, co); c.limb((*m, z + 1), (*h, z + 3), 4.6, 5.2, co)
        c.group().ball(h[0] + (h[0] - m[0]) * .14, h[1] + (h[1] - m[1]) * .14, z + 7, 3.8, 3.6, 3.4, gv)
    # shoulder cape in two layers and the brass collar
    c.group().ball(nx, ny + 8, 12, 12 if side else 16, 8.5, 9, co, clip=lambda x, y: y < ny + 11 + np.abs(x - nx) * .12)
    c.group().ball(nx, ny + 4.5, 16, 9.5 if side else 12, 6, 8, co, bias=.08)
    c.group().ball(nx, ny - .5, 22, 6.5, 2.8, 5, br)
    # pole with the snuffer
    if pole is not None:
        ux, uy = S(pole), -math.cos(pole)
        px, py = hr[0] + 1, hr[1]
        z = 17 if v != 'u' else 1
        top, low = (px + ux * 34, py + uy * 34), (px - ux * 24, py - uy * 24)
        c.group().limb((*low, z), (*top, z), 1.3, 1.3, br, bias=-.18)
        c.group().limb((*top, z + 3), (top[0] + ux * 8, top[1] + uy * 8, z + 3), 1.6, 1.4, br)
        c.limb((top[0] + ux * 2, top[1] + uy * 2, z + 4), (top[0] - uy * 7 + ux * 1, top[1] + ux * 7 + uy * 1, z + 4), 1.3, 1.3, br)
        q = (top[0] - uy * 7 + ux * 1, top[1] + ux * 7 + uy * 1)      # the snuffer hangs from the hook
        c.group().limb((*q, z + 5), (q[0], q[1] + 7, z + 5), 1.6, 4.2, br)
        c.group().ball(hr[0] + 1, hr[1], z + 6, 3.8, 3.4, 3, gv)
    # the lantern
    hx, hy = nx + head[0], ny - 3 + head[1]
    q = head[2] + lean * .02
    Q = lambda x, y: (hx + x * math.cos(q) - y * S(q), hy + x * S(q) + y * math.cos(q))
    c.group().ball(*Q(0, 0), 26, 11, 3, 6, br, rot=q)
    c.group().slab([Q(-8, -2), Q(-10, -17), Q(10, -17), Q(8, -2)], 26, co, bias=-.5)
    c.group().ball(*Q(0, -18), 30, 13, 3.2, 6, br, rot=q)
    c.group().ball(*Q(0, -22), 28, 9, 5.5, 7, br, rot=q)
    c.group().ball(*Q(0, -28), 28, 3.4, 2.6, 3, br, rot=q)
    im = c.render()
    # light behind the glass, painted after the clay
    lt = ['#f8f8e0', '#f8e078', '#e09830']
    if glow:
        for py in range(int(hy) - 24, int(hy) + 6):               # from the picture back to the lantern: no holes when it tilts
            for px in range(int(hx) - 18, int(hx) + 19):
                u, w = px - hx, py - hy
                xx, yy = u * math.cos(q) + w * S(q), -u * S(q) + w * math.cos(q)
                if not -15.5 <= yy <= -3 or abs(xx) > 7.8 - (yy + 2) * .11: continue
                r = math.hypot(xx * .9, (yy + 8.5) * .85) - (glow - 2) * 2.4
                im.put(px, py, lt[0] if r < 3 else lt[1] if r < 5.6 else lt[2])
    for s in (-5, 0, 5) if shut == 0 else ():
        if s or v == 'u':
            im.line(*Q(s, -3), *Q(s * 1.15, -15), br[1])
    if shut:                                                      # slats come down from the roof
        n = int(round(13 * shut))
        for k in range(n):
            a, b = Q(-8.4 - k * -.05, -15 + k), Q(8.4, -15 + k)
            im.line(*a, *b, br[2] if k % 3 == 0 else br[1] if k % 3 == 1 else INK)
    if crack:
        p = [Q(3, -16), Q(0, -12), Q(4, -9), Q(1, -5), Q(3, -3)]
        for a, b in zip(p, p[1:]): im.line(*a, *b, INK)
    if flare:
        ray = Canvas(W, H)
        for k in range(12):
            a = k * math.pi / 6 + .26; r0 = 17; r1 = r0 + flare * (1 if k % 2 else .55)
            cx, cy = Q(0, -9)
            ray.line(cx + S(a) * r0, cy - math.cos(a) * r0, cx + S(a) * r1, cy - math.cos(a) * r1, lt[1], 2 if k % 2 else 1)
        im = ray.blit(im)
    return im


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


def build_keeper():
    A = {}
    R = {'d': {}, 'u': dict(L=(-14, 20), R=(17, 12)), 'r': dict(L=(4, 20), R=(13, 13), pole=.12)}
    for v in 'dur':
        A['idle_' + v] = (5, [keeper(t, v, **R[v]) for t in T4])
        A['move_' + v] = (6, [keeper(t, v, **{**R[v], 'lean': 5 if v == 'r' else 0, 'sway': 1.4 if v == 'r' else S(t) * .8, 'dy': -2, 'pole': .34 if v == 'r' else .16}) for t in T4])
    A['wind_sweep'] = (0, [keeper(0, L=(-4, 14), R=(-9, 13), pole=-1.0, lean=-3, dy=1), keeper(0, L=(-9, 10), R=(-14, 11), pole=-1.5, lean=-6, dy=2, sway=-1, glow=3)])
    A['sweep'] = (0, [keeper(0, L=(-2, 18), R=(4, 20), pole=-2.5, lean=0, sway=-2, glow=3), keeper(0, L=(4, 18), R=(14, 18), pole=2.4, lean=4, sway=1, glow=3), keeper(0, L=(4, 12), R=(18, 9), pole=1.5, lean=6, sway=2, glow=3), keeper(0, L=(-12, 20), R=(17, 8), pole=.7, lean=2, sway=1)])
    A['close'] = (0, [keeper(0, L=(-12, 6), R=(15, 12), shut=.5), keeper(0, L=(-11, 2), R=(15, 12), shut=1, dy=2, head=(0, 2, 0)), keeper(0, L=(-11, 2), R=(15, 12), shut=1, dy=3, head=(-1, 2, -.06))])
    A['blaze'] = (0, [keeper(0, L=(-18, 2), R=(18, 2), glow=3, dy=-3, head=(0, -2, 0), flare=9), keeper(0, L=(-19, -2), R=(19, 0), glow=3, dy=-4, head=(0, -3, 0), flare=20), keeper(0, L=(-19, 0), R=(19, 1), glow=3, dy=-3, head=(0, -2, 0), flare=13)])
    A['snuff'] = (0, [keeper(0, L=(-10, 12), R=(12, 2), pole=.1, dy=-2, head=(-1, 0, -.1)), keeper(0, L=(-6, 2), R=(9, -5), pole=0, dy=-5, head=(-2, 0, -.16), glow=1), keeper(0, L=(-4, 8), R=(12, 8), pole=.9, dy=0, lean=3, glow=1)])
    A['held'] = (6, [keeper(t, L=(-6 + k, -7), R=(7 + k, -12), hz=22, pole=None, dy=4, glow=3, head=(k, 1, k * .05), lean=-k, sway=k * .4) for t, k in ((0, -1), (1.5, 1), (3, -1), (4.5, 1))])
    A['hurt'] = (0, [keeper(0, L=(-19, 6), R=(20, 6), pole=.8, lean=-4, dy=-3, head=(-3, -2, -.3), glow=1, sway=-1.5)])
    A['fall'] = (0, [keeper(0, L=(-18, 2), R=(18, 0), pole=None, dy=-2, head=(-1, -5, -.25), glow=3, crack=1), keeper(0, L=(-14, 12), R=(15, 12), pole=None, sink=.45, head=(1, -1, .15), glow=2, crack=1), keeper(0, L=(-17, 13), R=(18, 13), pole=None, sink=.85, head=(3, 1, .3), glow=1, crack=1)])
    A['out'] = (0, [keeper(0, L=(-19, 12), R=(20, 12), pole=None, sink=1, head=(4, 3, .34), glow=0, crack=1)])
    sheet('lamp_keeper', A, 72, 104)
    solid = ('held', 'hurt', 'fall', 'out')
    sheet('lamp_keeper_faint', {k: (f, [faint(i) for i in fs]) for k, (f, fs) in A.items() if k not in solid}, 72, 104)


# ------------------------------------------------------------------ the Undertow
WATER, FOAM, LAMP, WOOD = '#3088a0', '#d0e8e8', '#e8b040', '#906040'


def undertow(t=0, h=1.0, lip=0, mouth=0, eyes=2, dx=0, swirl=0, droop=0):
    """The wave that took the ferry, seen from the front: two ferry lanterns for eyes under a curling crest, a broken plank of the ship across
    its brow. h: height. lip: how far the crest hangs forward (it comes down over the face). mouth: 0..1 the whirl opens. eyes 0 out .. 3 wide."""
    W, H, X, Y = 144, 112, 72, 100
    c = Clay(W, H)
    wa = ramp(WATER, 5); fo = ramp(FOAM, 3); la = ramp(LAMP, 3); wo = ramp(WOOD, 3)
    dp = wa[:3]; nails = []
    X += dx
    top = Y - 78 * h + S(t) * 1.5
    below = lambda x, y: y < Y
    # the body: a broad hump, and flanks that run up to the crest
    c.group().ball(X, Y, 0, 54, Y - top - 6, 11, wa, clip=below)
    for i in range(-5, 6):
        if abs(i) < 2: continue
        s = 1 if i > 0 else -1; k = abs(i)
        x0 = X + i * 11 + s * 2; x1 = X + i * 7.6
        y1 = top + 14 + (k - 2) * 7 * h
        a = S(t - k * .9) * 2
        c.limb((x0, Y - 3, 14 - k), (x0 - s * 3 + a, (Y + y1) / 2, 17 - k), 5.5, 5, wa, bias=.1 if k % 2 else -.14)
        c.limb((x0 - s * 3 + a, (Y + y1) / 2, 17 - k), (x1, y1, 16 - k), 5, 4, wa, bias=.1 if k % 2 else -.14)
    # the hollow under the crest
    cy = top + 38 * h
    c.group().ball(X, cy + 7 * h, 16, 29, 34 * h, 3, dp, bias=-.55)
    for r in (1, 2):                                               # light lines that turn in the hollow
        for k in range(5):
            a = k * 1.257 + swirl * r + t * .25; b = a + .7
            f = lambda a: (X + math.cos(a) * (6 + 9 * r), cy + 9 * h + S(a) * (5 + 9 * r) * h, 20)
            c.limb(f(a), f((a + b) / 2), 1.3, 1, wa, bias=-.2); c.limb(f((a + b) / 2), f(b), 1, .5, wa, bias=-.2)
    if mouth:
        c.group().ball(X, cy + 11 * h, 21, 5 + 9 * mouth, 1.5 + 8.5 * mouth, 1, dp, bias=-.9)
        mx, my = 6 + 11 * mouth, 3 + 11 * mouth
        c.group()
        for arm in range(3):                                       # three arms of foam that wind into it
            for k in range(7):
                a = arm * 2.094 + swirl + k * .28; q = 1 - k * .1
                c.ball(X + math.cos(a) * mx * q, cy + 11 * h + S(a) * my * q, 23, 2.7 - k * .28, 2.3 - k * .22, 2, fo)
    # the lanterns
    for s in (-1, 1):
        ex, ey = X + s * 11, cy - 5 * h + droop * 3 + S(t + s) * .8
        c.group().ball(ex, ey - 5, 27, 4.6, 2.2, 3, wo); c.limb((ex, ey - 9, 26), (ex, ey - 6, 26), 1, 1, wo)
        c.group().ball(ex, ey, 26, 4.8, 5, 3, la if eyes else dp); c.group().ball(ex, ey + 5, 27, 3.8, 1.6, 3, wo)
    # the crest: one lip of water that curls over in drips, foam along its back
    P = []
    for i in range(-10, 11):
        k = abs(i) / 2
        P.append((X + i * 4.7, top + 9 + k * k * 1.75 * h + S(t + i / 2) * 1.2 + lip * (22 - k * 3), k))
    c.group()
    for x, y, k in P: c.ball(x, y, 26 - k, 7.5, 8, 8, wa, bias=.05)
    for n, (x, y, k) in enumerate(P):
        if n % 2: continue
        L = (12 + (5 if n % 4 else 0) - k * 1.4) + lip * 8; s = (x > X) - (x < X)
        c.limb((x, y + 3, 28 - k), (x - s * 2 + S(t + n) * 1.5, min(y + L, Y - 1), 28 - k), 4.2, .8, wa, bias=.05)
    c.group()
    for n, (x, y, k) in enumerate(P):
        c.ball(x, y - 4.5 + (n % 3 == 1) * 1.5, 31 - k, 5 + (n % 3 == 0) * 1.2, 3.4 + (n % 3 == 0) * 1.2, 4, fo)
    # a plank of the ferry stuck in it
    a = (X + 25, top + 24 * h + lip * 14); b = (X + 46, top + 1 * h + lip * 10)
    c.group().slab([(a[0] - 3, a[1] - 3), (b[0] - 5, b[1] + 1), (b[0] - 2, b[1] + 1), (b[0] - 1, b[1] - 4), (b[0] + 4, b[1] + 4), (a[0] + 4, a[1] + 4)], 36, wo, bias=-.3)
    for k in (.3, .72): x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k; nails.append((x, y))
    # foam where it meets the floor
    for i in range(-6, 7):
        c.group().ball(X + i * 9 + S(t + i) * 1.4, Y - 1 + (i % 2) * 1.5, 34, 6, 3.4 + S(t * 1 + i * 2) * .6, 4, fo)
    im = c.render()
    for x, y in nails: im.put(int(x), int(y), wo[0])
    if eyes:
        for s in (-1, 1):
            ex, ey = X + s * 11, cy - 5 * h + droop * 3 + S(t + s) * .8
            if eyes == 1: im.rect(ex - 4, ey - 3, 9, 3, wo[0]); continue
            im.ellipse(ex, ey, 1.2 + eyes * .7, 1.4 + eyes * .8, '#f8f8e0')
    return im


def undertow_hand(t=0, up=1.0, open=.6, bend=0, fish=None, lean=0, puff=0, ring=0):
    """One of its two hands, the one on the right of the picture (main mirrors it for the other). up: how far it stands out of the water.
    open: 0 a fist .. 1 spread wide. bend: 0 upright, palm to us .. 1 curled right over, knuckles on the floor. fish: a Burstfish
    in the palm (frame number). puff: the fish swells. ring: 0..1 splash that runs out along the floor."""
    W, H, X, Y = 80, 96, 40, 78
    c = Clay(W, H); wa = ramp(WATER, 5); fo = ramp(FOAM, 3); la = ramp(LAMP, 3)
    below = lambda x, y: y < Y + 1
    hx = X + lean * 10 + S(t) * 1.2; hy = Y - 44 * up + bend * 34 * up + S(t + 1) * 1; z = 16 + bend * 12
    top = Y - 40 * up
    # the arm: a twisted column of water
    mx, my = X + lean * 5, (Y + hy) / 2 if bend < .4 else hy - 18
    c.group().limb((X, Y - 8, 4), (mx, my + 6, 8), 10.5, 8, wa); c.limb((mx, my + 6, 8), (hx, hy + 4, z - 4), 8, 7.5, wa)
    for k in range(3):
        a = k * 2.1 + t; c.limb((X + S(a) * 7, Y - 2, 12), (mx + S(a + 1) * 5, my + 8, 16), 1.8, 1.4, wa, bias=.22)
    # palm and fingers
    pw = 11 + open * 1.5 + bend * 3
    c.group().ball(hx, hy, z, pw, 10.5 - bend * 2, 7, wa); c.ball(hx, hy + 1, z + 4, 6.5, 6, 4, wa, bias=-.22)
    dn = -1 if bend < .5 else 1
    for k in range(4):
        a = (k - 1.35) * (.24 + open * .24) + lean * .25
        L = (17, 20, 18.5, 15)[k] * (.52 + .48 * open) * (1 - abs(bend - .5) * .1); w = S(t + k * .8) * 1.2
        x0, y0 = hx + (k - 1.4) * 6, hy + dn * 6
        x1, y1 = x0 + S(a) * L * .55, y0 + dn * math.cos(a) * L * .55
        x2, y2 = x0 + S(a) * L * (.7 + .3 * open) + w, y0 + dn * math.cos(a) * L * (.35 + .65 * open)
        c.group().limb((x0, y0, z + 1), (x1, y1, z + 4 + (1 - open) * 4), 4, 3.7, wa, bias=.06); c.limb((x1, y1, z + 4 + (1 - open) * 4), (x2, y2, z + 4 + (1 - open) * 8), 3.7, 2.2, wa, bias=.06)
        c.group().ball(x2, y2, z + 6 + (1 - open) * 8, 2.8, 2.6, 2, fo)
    a = .5 + open * .8; x1, y1 = hx - pw + 1 - S(a) * 6, hy + 2 - math.cos(a) * 5
    c.group().limb((hx - pw + 3, hy + 4, z + 3), (x1, y1, z + 6), 4.2, 3.4, wa, bias=.06); c.limb((x1, y1, z + 6), (x1 + (1 - open) * 9, y1 - 7, z + 7 + (1 - open) * 7), 3.4, 2.2, wa, bias=.06)
    c.group().ball(x1 + (1 - open) * 9, y1 - 7.5, z + 9 + (1 - open) * 7, 2.7, 2.6, 2, fo)
    # foam round the wrist and where it comes out of the water
    for k in range(-3, 4): c.group().ball(X + k * 5 + S(t + k), Y + (k % 2) * 1.5, 34, 4.4, 2.8 + S(t + k * 2) * .5, 3, fo)
    if ring:
        for k in range(12):
            a = k * .5236; r = 14 + ring * 20
            c.group().ball(hx + math.cos(a) * r, Y + S(a) * r * .28 - (1 - ring) * 8 * abs(S(a * 2)), 36 + S(a) * 3, 4.4 - ring * 2, 3.6 - ring * 1.6, 3, fo)
    im = c.render()
    if fish is not None:                                           # the Burstfish of props.py, drawn in this sheet's colours
        d = Clay(28, 28); k = (6, 6.8)[fish] + puff * 3; d.ball(14, 14, 0, k, k - .4, 6, ramp(LAMP, 3)); f = d.render()
        for a in range(0, 360, 45): f.put(int(14 + (k + 1) * math.cos(math.radians(a))), int(14 + (k + 1) * math.sin(math.radians(a))), INK)
        f.ellipse(14, 17, 4, 2.4, fo[-1])
        for x in (11, 16): f.rect(x, 11, 3, 3, fo[-1]); f.put(x + 1, 12, INK)
        f.rect(13, 16, 3, 1, INK)
        im.blit(f, int(hx) - 14, int(hy) - 15 + int(bend * 6))
    return im


def splash(n, W=64, H=48, X=32, Y=40):
    """A hand that bursts: a crown of water that jumps up and falls apart. n 0..3."""
    c = Clay(W, H); wa = ramp(WATER, 5); fo = ramp(FOAM, 3); q = n / 3
    if n < 3: c.group().ball(X, Y - 3, 0, 13 - n * 2, 6 - n * 2, 5, wa)
    for k in range(9):
        a = -math.pi * (k + .5) / 9; r = (12, 21, 26, 28)[n] * (1 if k % 2 else .8)
        x, y = X + math.cos(a) * r, Y - 2 + S(a) * r * (1, 1.2, 1.05, .5)[n]
        if n < 2: c.group().limb((X + math.cos(a) * 6, Y - 3, 4), (x, y, 6), 4 - n, 2, wa)
        c.group().ball(x, y, 10, 3.6 - n * .6, 3.6 - n * .6, 3, fo if k % 2 else wa)
    for k in range(-3, 4): c.group().ball(X + k * (5 + n * 1.3), Y + (k % 2) * 1.5, 20, 4.4 - n * .8, 2.8 - n * .5, 3, fo)
    return c.render()


def roller(t):
    """The low wave it sends across the floor, seen from the front as it comes down the screen."""
    W, H, X, Y = 64, 40, 32, 34
    c = Clay(W, H); wa = ramp(WATER, 5); fo = ramp(FOAM, 3)
    for i in range(-5, 6):
        k = abs(i); y = Y - 22 + k * k * .55 + S(t + i) * 1.2
        c.limb((X + i * 5, Y - 2, 4), (X + i * 5, y + 3, 8 - k * .5), 4, 4, wa, bias=.1 if (i + round(t / 1.571)) % 2 else -.12)
        c.limb((X + i * 5, y + 3, 10), (X + i * 5 + S(t + i * 2), y + 10, 12), 3.4, .8, wa)
    c.group()
    for i in range(-5, 6): c.ball(X + i * 5, Y - 23 + abs(i) ** 2 * .55 + S(t + i) * 1.2, 16, 4.6, 3 + (i % 2), 4, fo)
    for i in range(-5, 6): c.group().ball(X + i * 5.2 + S(t + i), Y - 1 + (i % 2), 18, 3.8, 2.6, 3, fo)
    return c.render()


def build_undertow():
    U, D = undertow, undertow_hand
    A = {}
    A['idle'] = (5, [U(t) for t in T4])
    A['move'] = (7, [U(t, 1 + .03 * S(t), dx=S(t) * 5) for t in T4])
    A['drag_wind'] = (0, [U(0, .97, eyes=1), U(.8, .92, eyes=3, mouth=.25, swirl=.3), U(1.6, 1.0, eyes=3, mouth=.6, swirl=.7)])
    A['drag'] = (9, [U(t, 1.03 + .02 * S(t), eyes=3, mouth=1, swirl=t / 3) for t in T4])
    A['crash_wind'] = (0, [U(0, .9), U(1, 1.06, -.15, eyes=3), U(2, 1.12, -.25, eyes=3), U(3, 1.12, -.2, eyes=3)])
    A['crash'] = (0, [U(0, 1.0, .5, eyes=3), U(1, .74, 1.1, eyes=0), U(2, .6, 1.0, eyes=0), U(3, .72, .5, eyes=1)])
    A['hurt'] = (0, [U(0, .94, dx=3, eyes=1, droop=1), U(2, .97, dx=-2, eyes=1, droop=.5)])
    A['stun'] = (4, [U(t, .8 + .02 * S(t), .25, eyes=1 if i % 2 else 2, droop=2) for i, t in enumerate(T4)])
    last = [U(0, .9, eyes=1, dx=3, droop=1), U(1, .8, .3, eyes=3, dx=-3), U(2, .62, .5, eyes=1), U(3, .46, .4, eyes=1), U(4, .32, .2, eyes=0), U(5, .2, .1, eyes=0)]
    A['die'] = (0, last + [dissolve(last[-1], .4, 2), dissolve(last[-1], .8, 4)])
    sheet('undertow', A, 72, 100)
    B = {}
    B['idle'] = (5, [D(t, 1, .6) for t in T4])
    B['open'] = (6, [D(t, 1.04, 1) for t in T4])
    B['hold'] = (6, [D(t, 1, .2, fish=i % 2) for i, t in enumerate(T4)])
    B['swell'] = (12, [D(t, 1, .3 + .1 * (i % 2), fish=i % 2, puff=(.3, 1)[i % 2]) for i, t in enumerate(T4)])
    B['slam_wind'] = (0, [D(0, .85, .5), D(1, 1.08, .3, lean=.25), D(2, 1.16, .05, lean=.35), D(3, 1.16, .02, lean=.3)])
    B['slam'] = (0, [D(0, 1.05, .05, bend=.6), D(1, 1, .05, bend=1), D(1, .98, .05, bend=1, ring=.4), D(1, 1, .05, bend=1, ring=1)])
    B['lift'] = (0, [D(2, .9, .3, bend=.55), D(3, .9, .5)])
    B['grab_wind'] = (0, [D(0, 1.05, 1, lean=.4), D(1, 1.1, 1, lean=.7)])
    B['grab'] = (0, [D(0, 1, .9, lean=-.3), D(1, .94, .4, lean=-.8), D(2, .92, .05, lean=-.9)])
    B['throw_wind'] = (0, [D(0, .95, .25, fish=0, lean=.4), D(1, .85, .2, fish=1, lean=.8)])
    B['throw'] = (0, [D(2, 1.08, .8, lean=-.4), D(3, 1.05, 1, lean=-.8), D(4, 1, .7, lean=-.3)])
    B['hurt'] = (0, [D(0, .95, 1, lean=.5), D(2, .92, .8, lean=-.3)])
    B['rise'] = (0, [D(0, .3, .1), D(1, .6, .2), D(2, 1.08, .9), D(3, 1, .7)])
    B['sink'] = (0, [D(0, .85, .4), D(1, .55, .15), D(2, .28, .05)])
    sheet('undertow_hand', B, 40, 78)
    sheet('undertow_burst', dict(burst=(0, [splash(n) for n in range(4)])), 32, 40)
    sheet('undertow_wave', dict(roll=(9, [roller(t) for t in T4])), 32, 34)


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


BUILD = dict(echo=build_echo, crake=build_crake, ringer=build_all_ringer, keeper=build_keeper, undertow=build_undertow, toll=build_toll)

if __name__ == '__main__':
    for n in sys.argv[1:] or BUILD:
        BUILD[n]()
    save_meta()
