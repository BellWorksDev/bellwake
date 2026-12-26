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
    W, H, X, Y = 96, 96, 48, 60
    c = Clay(W, H)
    co = ramp('#80809c', 6); dk = ramp('#48405c', 4); sk = ramp('#e0c0a8', 4); cr = ramp('#d8c8a0', 4); gd = ramp('#d0a040', 4)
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
    A['lash_d'] = (0, [crake(0, R=(12, 2), dy=1, mouth=2, line=['R', (24, -20), (22, 4), (8, 14)], **up), crake(0, R=(8, 8), dy=2, bow=.6, mouth=2, line=['R', (9, -8), (2, 12), (0, 33)], **up), crake(0, R=(9, 9), dy=1, line=['R', (13, -8), (4, 6), (10, 14), (2, 22)], **up)])
    A['wind_u'] = (0, [crake(0, 'u', R=(13, 4), line=['R', (24, -20), (28, -6), (20, 4)], **up), crake(0, 'u', R=(14, 6), dy=1, lean=1, line=['R', (26, -14), (22, 8), (4, 16), (-10, 12)], **up)])
    A['lash_u'] = (0, [crake(0, 'u', R=(13, -4), dy=-1, line=['R', (27, -40), (22, -52), (8, -56)], **up), crake(0, 'u', R=(9, -9), dy=-2, line=['R', (9, -50), (3, -58)], **up), crake(0, 'u', R=(12, -2), line=['R', (18, -46), (10, -50), (16, -56)], **up)])
    sd = dict(L=(3, 8), sally=(.0, .14))
    A['wind_r'] = (0, [crake(0, 'r', R=(-6, -3), lean=-1, line=['R', (-20, -40), (-30, -28), (-26, -14)], **sd), crake(0, 'r', R=(-8, -6), lean=-3, eyes=2, line=['R', (-22, -48), (-40, -40), (-42, -24), (-32, -18)], **sd)])
    A['lash_r'] = (0, [crake(0, 'r', R=(6, -7), lean=1, mouth=1, line=['R', (12, -52), (30, -50), (38, -38)], **sd), crake(0, 'r', R=(12, 2), lean=4, dy=1, step=.8, mouth=1, line=['R', (28, -24), (45, -21)], **sd), crake(0, 'r', R=(10, 6), lean=2, step=.5, line=['R', (22, -14), (32, -6), (42, -4)], **sd)])
    A['toll'] = (0, [crake(0, L=(-10, 8), R=(6, -13), dy=-1, line=[(5, -60), 'R', (9, -34), (12, -26)], sally=(.2, .55), rz=16), crake(0, L=(-2, -13), R=(5, -16), book=0, dy=-2, eyes=2, line=[(4, -60), 'R', (8, -34), (11, -26)], sally=(.0, .5), lz=16, rz=16), crake(0, L=(-3, 6), R=(4, 3), book=0, dy=3, bow=.8, mouth=1, line=[(2, -60), (3, -40), 'R', (6, -12), (12, -4)], sally=(.35, .75), lz=16, rz=16)])
    A['lamp'] = (0, [crake(0, L=(-13, 2), R=(11, 9), book=0, lamp=2, **coil()), crake(0, L=(-12, -8), R=(11, 9), book=0, lamp=2, eyes=2, dy=-1, glow=1, **coil()), crake(0, L=(-12, -8), R=(11, 9), book=0, lamp=2, eyes=2, dy=-1, mouth=2, glow=3, **coil())])
    A['shock'] = (0, [crake(0, L=(-14, -4), R=(14, -4), dy=-3, book=0, eyes=3, mouth=3, cap=1), crake(0, L=(-7, -8), R=(7, -8), dy=0, book=3, eyes=3, mouth=2, cap=2, lz=16, rz=16)])
    A['stun'] = (5, [crake(t, L=(-7 + k, -8), R=(7 + k, -8), book=3, eyes=e, mouth=1, cap=2 + k, lean=k * 2, bow=.6, lz=16, rz=16) for t, k, e in ((0, -1, 3), (1.5, 0, 3), (3, 1, 3), (4.5, 0, 0))])
    A['hurt'] = (0, [crake(0, L=(-14, 1), R=(14, 0), book=3, eyes=0, mouth=2, cap=2, lean=-2, dy=-2)])
    A['fall'] = (6, [crake(0, L=(-13, 0), R=(13, -1), book=3, eyes=3, mouth=2, cap=2, lean=2, dy=-1), crake(0, L=(-11, 6), R=(11, 6), book=3, eyes=0, mouth=1, cap=9, kneel=.5, bow=.6), crake(0, L=(-9, 10), R=(9, 10), book=3, eyes=0, cap=9, kneel=1, bow=1)])
    A['beaten'] = (3, [crake(t, L=(-9, 10), R=(9, 10), book=3, eyes=0, cap=9, kneel=1, bow=1) for t in (0, 2.4)])
    A['give'] = (3, [crake(t, L=(-8, 3), R=(9, 10), book=3, eyes=1, cap=9, kneel=1, lamp=2, glow=0, lz=14) for t in (0, 2.4)])
    sheet('sexton_crake', A, 48, 60)


BUILD = dict(echo=build_echo, crake=build_crake)

if __name__ == '__main__':
    for n in sys.argv[1:] or BUILD:
        BUILD[n]()
    save_meta()
