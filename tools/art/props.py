"""Bells, puzzle pieces, doors, furniture, pickups, projectiles and effects."""
import random, math
from pix import *
from props_nature import wallfill, window

BR, GD, WD, ST, IR = ramp('#c08030', 6), ramp('#e8b030', 6), ramp('#8a5c3c', 6), ramp('#9890a0', 6), ramp('#68708c', 6)
GY = ramp('#8c8894', 6)

def bell(w, h, r, sw=0., clap=True, crack=False):
    """bell shape hanging from top centre of a w*h canvas; sw = swing angle in radians"""
    c = Clay(w, h); cx = w / 2
    s = sw * h * .9
    c.group().cone(cx, 2, h * .30, w * .10, w * .27, 0, r, curve=.35, skew=s * .25)
    c.cone(cx + s * .25, h * .26, h * .68, w * .26, w * .30, 0, r, skew=s * .4)
    c.cone(cx + s * .65, h * .66, h * .84, w * .30, w * .44, 0, r, curve=-.5, skew=s * .2)
    im = c.render()
    y = int(h * .74); 
    for x in range(w):
        p = im.get(x, y)
        if p[3] and tuple(int(v) for v in p[:3]) != tuple(rgb(INK)): im.put(x, y, r[1]); im.put(x, y - 1, r[5])
    y = int(h * .36)
    for x in range(w):
        p = im.get(x, y)
        if p[3] and tuple(int(v) for v in p[:3]) != tuple(rgb(INK)): im.put(x, y, r[2])
    if clap: im.ellipse(cx + s * 1.25, h * .9, max(1.6, w * .09), max(1.6, w * .09), INK); im.ellipse(cx + s * 1.25 - .5, h * .9 - .5, max(.8, w * .06), max(.8, w * .06), r[2])
    if crack:
        x = cx + w * .1
        for i in range(int(h * .5)):
            im.put(int(x + math.sin(i * 1.3) * 1.4 + i * .1), int(h * .38 + i), INK)
    return im

def tidebell(sw, lit):
    im = Canvas(56, 60); r = GD if lit else GY; S = ramp('#8890a8' if lit else '#787484', 5); W = WD if lit else ramp('#686070', 6)
    im.rect(3, 50, 50, 9, INK); wallfill(im, 4, 51, 48, 7, S, 'stone')
    im.rect(7, 45, 42, 7, INK); wallfill(im, 8, 46, 40, 5, S, 'stone')
    for x in (8, 42): im.rect(x, 8, 6, 39, INK); im.rect(x + 1, 8, 4, 38, W[3]); im.rect(x + 1, 8, 1, 38, W[4]); im.rect(x + 4, 8, 1, 38, W[1])
    im.rect(4, 4, 48, 7, INK); im.rect(5, 5, 46, 5, W[3]); im.rect(5, 5, 46, 1, W[5]); im.rect(5, 9, 46, 1, W[1])
    im.poly([(28, 0), (33, 5), (23, 5)], INK); im.put(28, 2, r[4]); im.rect(27, 3, 3, 2, r[3])
    b = bell(34, 36, r, sw); im.blit(b, 11, 10)
    return im

def oldmercy(sw=0, lit=True):
    im = Canvas(92, 96); r = GD if lit else GY; W = ramp('#604858', 6); S = ramp('#686884', 5)
    im.rect(1, 80, 90, 15, INK); wallfill(im, 2, 81, 88, 13, S, 'stone')
    for x in (6, 76): im.rect(x, 10, 10, 72, INK); wallfill(im, x + 1, 10, 8, 71, S, 'stone')
    im.rect(0, 3, 92, 11, INK); im.rect(1, 4, 90, 9, W[2]); im.rect(1, 4, 90, 2, W[4]); im.rect(1, 11, 90, 2, W[1])
    b = bell(60, 68, r, sw, crack=True); im.blit(b, 16, 12)
    return im

def small_bell(sw, r=BR):
    im = Canvas(16, 26); im.rect(7, 2, 3, 23, INK); im.rect(8, 3, 1, 22, WD[4]); im.rect(3, 1, 11, 3, INK); im.rect(4, 2, 9, 1, WD[4]); im.rect(4, 23, 9, 3, INK); im.rect(5, 24, 7, 1, ST[4])
    im.blit(bell(13, 15, r, sw), 2, 4); return im

def tidestone(high):
    c = Clay(24, 34); S = ramp('#7890a8', 6); c.cone(12, 3, 32, 5, 9, 0, S, curve=.3); c.group().cone(12, 27, 33, 11, 11.5, 3, ramp('#687088', 5)); im = c.render()
    g = '#60e8e8' if high else '#d8b060'; d = '#287890' if high else '#786040'
    for y0 in ((9, 14, 19) if high else (16, 21)):
        for x in range(7, 18): im.put(x, int(y0 + 1.4 * math.sin(x * 1.1)), g); im.put(x, int(y0 + 1.4 * math.sin(x * 1.1)) + 1, d)
    im.ellipse(12, 6, 2.2, 2.2, g); im.put(11, 5, '#ffffff'); return im

def sounding(lit, sym=0):
    c = Clay(18, 28); S = ramp('#7880a8' if not lit else '#90a0d0', 6); c.cone(9, 3, 26, 5.6, 7, 0, S, curve=.12); im = c.render()
    g = '#f8e890' if lit else S[1]; q = '#ffffff' if lit else S[1]
    P = ['..xxx..', '.x...x.', 'x.xxx.x', 'x.x.x.x', 'x.xxx.x', '.x...x.', '..xxx..']
    im.stamp(P, {'x': g}, 6, 9)
    if lit: im.put(9, 12, q)
    return im

def lever(on):
    im = Canvas(16, 18); im.rect(1, 10, 14, 7, INK); im.rect(2, 11, 12, 5, IR[3]); im.rect(2, 11, 12, 1, IR[5]); im.rect(5, 12, 6, 2, INK)
    a = (12, 2) if on else (3, 2); im.line(8, 12, a[0], a[1], INK, 4); im.line(8, 12, a[0], a[1], WD[4], 2); im.ellipse(a[0], a[1] + 1, 3, 3, INK); im.ellipse(a[0], a[1] + 1, 2, 2, '#e85848' if not on else '#58c868'); im.put(a[0] - 1, a[1], '#ffffff'); return im

def callbell(lit=0, sw=0):
    """the glass bell that works something: it stands on a stone foot, dark blue when silent, amber and beaming when it rings (lit 1, 2)"""
    c = Clay(20, 26); g = ramp('#f0b038', 5) if lit else ramp('#5888b0', 5); st = ramp('#8c8894', 5)
    c.cone(10, 19, 23.5, 6.6, 7.6, 0, st)
    c.group().cone(10 + sw, 8, 18, 3.4, 6, 0, g, curve=-.1, skew=-sw); c.ball(10 + sw, 8.4, 0, 3.4, 2.4, 3, g); c.cone(10, 16.6, 19, 6, 6.8, 1, g)
    c.group().ball(10 + sw, 5.2, 1, 1.4, 1.4, 1, ramp('#c8a048', 4))
    im = c.render()
    if lit:
        im.ellipse(10 + sw, 13, 2.6, 3.2, '#f8e888'); im.ellipse(10 + sw, 13, 1.3, 1.8, '#fffff0')
        for x, y, u, v in ((1, 12, -1, 0), (18, 12, 1, 0), (3, 5, -1, -1), (16, 5, 1, -1)):
            im.put(x, y, '#f8e888')
            if lit == 2: im.put(x + u, y + v, '#f8e888')
    else: im.rect(9, 12, 2, 4, '#304868'); im.rect(9, 15, 2, 2, '#8c8894')
    return im

def plate(on, col='#c8a060'):
    im = Canvas(16, 16); r = ramp(col, 5); im.rect(0, 0, 16, 16, r[0]); 
    if on: im.rect(1, 1, 14, 14, r[1]); im.rect(3, 3, 10, 10, r[2]); im.frame(3, 3, 10, 10, r[0])
    else: im.rect(1, 1, 14, 12, r[3]); im.rect(1, 1, 14, 1, r[4]); im.rect(1, 12, 14, 2, r[1]); im.frame(4, 4, 8, 6, r[2])
    return im

def post():
    c = Clay(14, 24); c.cone(7, 8, 22, 4, 4.4, 0, WD); c.group().ball(7, 6, 2, 5.4, 4.8, 5, BR); c.group().cone(7, 12, 15, 4.8, 4.8, 3, IR); return c.render()

def vane(k):
    """weather vane pointing r,d,l,u"""
    im = Canvas(32, 34); im.rect(12, 25, 9, 8, INK); im.rect(13, 26, 7, 6, ST[3]); im.rect(13, 26, 7, 1, ST[5]); im.rect(15, 14, 3, 13, INK); im.rect(16, 14, 1, 12, IR[4])
    dx, dy = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]; cx, cy = 16, 13; dy2 = dy * .8
    f = lambda a, b: (cx + dx * a - dy * b, cy + dy2 * a + dx * b * (1 if dx else 1))
    def P(pts, col): im.poly([f(*p) for p in pts], col)
    P([(-13, -6), (-3, -2), (-3, 2), (-13, 6), (-10, 0)], INK); P([(4, -6), (15, 0), (4, 6)], INK); P([(-12, -2), (6, -2), (6, 2), (-12, 2)], INK)
    P([(-11, -4), (-4, -1), (-4, 1), (-11, 4), (-9, 0)], '#e05848'); P([(5, -4), (13, 0), (5, 4)], GD[4]); P([(-8, -1), (6, -1), (6, 1), (-8, 1)], GD[2])
    im.ellipse(cx, cy, 2.6, 2.6, INK); im.ellipse(cx, cy, 1.4, 1.4, GD[5]); return im

def crabhole():
    im = Canvas(16, 16); im.ellipse(8, 9, 7, 5.4, INK); im.ellipse(8, 9.6, 5.6, 4.2, '#201020'); 
    for x, y in ((1, 8), (3, 4), (8, 3), (12, 4), (14, 8)): im.ellipse(x + .5, y + .5, 2, 1.6, ST[2]); im.put(x, y, ST[4])
    return im

def cracks(paths, wide=()):
    # laid over the wall of the place (src/props.gd, class Hollow): the dark line and a light edge at its right
    im = Canvas(16, 16); K = '#18101c'; H = '#b8a8b0'
    for pts in paths:
        for a, b in zip(pts, pts[1:]): im.line(a[0] + 1, a[1], b[0] + 1, b[1], H, 1)
    for x, y, n in wide: im.rect(x + n, y, 1, 1, H)
    for pts in paths:
        for a, b in zip(pts, pts[1:]): im.line(*a, *b, K, 1)
    for x, y, n in wide: im.rect(x, y, n, 1, K)
    return im

def crackwall(top=False):
    # a wall only a blast opens: a gap one could put a hand in, rubble at its foot
    if top: return cracks([((8, 1), (6, 4), (8, 8), (7, 12), (9, 15)), ((6, 4), (2, 3)), ((8, 8), (13, 10)), ((7, 12), (3, 14))], [(6, 5, 2), (6, 6, 3), (7, 7, 3), (7, 8, 3), (6, 9, 3), (6, 10, 2)])
    im = cracks([((9, 2), (7, 5), (8, 8), (7, 15)), ((7, 5), (3, 3)), ((9, 8), (14, 6)), ((8, 11), (13, 13)), ((6, 11), (2, 10))], [(7, 5, 2), (6, 6, 3), (6, 7, 4), (7, 8, 4), (7, 9, 4), (6, 10, 5), (6, 11, 5), (6, 12, 4), (6, 13, 5), (5, 14, 6), (5, 15, 6)])
    for x, y in ((3, 14), (12, 15)): im.rect(x - 1, y - 1, 4, 2, '#18101c'); im.rect(x, y - 1, 2, 1, ST[4])
    return im

def hollow(top=False):
    # a wall a big swing opens: only hairlines, nothing broken off yet
    if top: return cracks([((8, 3), (7, 6), (9, 9), (8, 12)), ((9, 9), (12, 10))])
    return cracks([((9, 5), (7, 8), (9, 11), (8, 14)), ((7, 8), (4, 9)), ((9, 11), (12, 12))])

def deadtree():
    # `hollow` in a row of trees: a dead, bare trunk between the green ones, split from the top, dark inside
    im = Canvas(22, 30); B = ramp('#9c8878', 6)
    for a, b, c, d, n in ((6, 11, 2, 5, 2), (2, 5, 2, 2, 1), (4, 8, 1, 8, 1), (15, 10, 19, 5, 2), (19, 5, 20, 2, 1), (17, 7, 16, 3, 1)): im.line(a, b, c, d, B[3], n)
    im.poly([(6, 9), (8, 5), (10, 10), (12, 9), (14, 3), (16, 8), (16, 23), (19, 28), (14, 27), (11, 28), (8, 27), (3, 28), (6, 23)], B[3])
    im.poly([(6, 9), (8, 5), (9, 9), (8, 24), (4, 27), (6, 23)], B[4])
    im.line(7, 9, 7, 22, B[5], 1)
    im.poly([(14, 9), (15, 5), (16, 9), (16, 23), (18, 27), (15, 25)], B[2])
    for y in (12, 17, 21): im.line(14, y, 15, y + 1, B[1], 1)
    im.poly([(10, 11), (12, 10), (12, 15), (14, 18), (13, 23), (11, 25), (9, 22), (9, 17)], '#18101c')
    im.line(9, 17, 9, 22, B[1], 1); im.line(13, 17, 13, 22, B[4], 1)
    im.outline()
    return im

def brazier(f, lit=True, blue=False):
    im = Canvas(16, 30); im.rect(6, 19, 5, 8, INK); im.rect(7, 19, 3, 8, IR[3]); im.rect(3, 26, 11, 4, INK); im.rect(4, 27, 9, 2, IR[3]); im.rect(4, 27, 9, 1, IR[4])
    im.poly([(1, 13), (15, 13), (12, 21), (4, 21)], INK); im.poly([(2, 14), (14, 14), (11, 20), (5, 20)], IR[3]); im.rect(2, 14, 13, 1, IR[5]); im.rect(3, 13, 10, 1, '#281418')
    if lit:
        C = ('#e04820', '#f89030', '#f8e060', '#ffffe0') if not blue else ('#2858d0', '#48a0f0', '#a0f0f8', '#ffffff')
        o = (0, 1, 0, -1)[f]; h = (0, 1.4, .4, 1.8)[f]
        im.poly([(3, 14), (2, 9), (5 + o, 6), (7 + o, 1 - 0 + (2 - h)), (10 + o, 6), (13, 9), (12, 14)], C[0]); im.poly([(4, 14), (5, 9), (8 + o, 4 + (2 - h)), (11, 9), (11, 14)], C[1]); im.poly([(6, 14), (6, 11), (8 + o, 8), (10, 11), (10, 14)], C[2]); im.rect(7, 12, 2, 2, C[3])
    return im

def chest(op, big=False):
    w, h = (32, 28) if big else (16, 18); im = Canvas(w, h); r = ramp('#b83848', 5) if big else WD; t = GD
    ly = h // 2 - (0 if big else 0)
    im.rect(0, ly - 1, w, h - ly + 1, INK); im.rect(1, ly, w - 2, h - ly - 1, r[2]); im.rect(1, ly, w - 2, 1, r[1]); im.rect(1, h - 3, w - 2, 2, r[1])
    for x in ((1, 13) if not big else (1, 9, 21, 29)): im.rect(x, ly, 2, h - ly - 1, t[3]); im.rect(x, ly, 1, h - ly - 1, t[4])
    if op:
        im.rect(0, 1, w, ly - 1, INK); im.rect(1, 2, w - 2, ly - 4, r[1]); im.rect(2, 3, w - 4, ly - 5, '#281420'); im.rect(1, 2, w - 2, 1, t[3]); im.rect(1, ly - 2, w - 2, 3, '#180c18')
    else:
        y0 = 2 if not big else 3; im.rect(1, y0 - 1, w - 2, ly - y0 + 2, INK); im.rect(0, y0, w, ly - y0 + 1, INK); im.rect(1, y0, w - 2, ly - y0, r[3]); im.rect(1, y0, w - 2, 2, r[4])
        for x in ((1, 13) if not big else (1, 9, 21, 29)): im.rect(x, y0, 2, ly - y0, t[4])
        k = 4 if not big else 6; im.rect(w // 2 - k // 2 - 1, ly - 3, k + 2, k + 3, INK); im.rect(w // 2 - k // 2, ly - 2, k, k + 1, t[4]); im.rect(w // 2 - 1, ly, 2, 2, INK)
    return im

def door(kind, op=False):
    im = Canvas(32, 32); r = {'plain': WD, 'lock': WD, 'boss': ramp('#8a3048', 6), 'shut': IR, 'seal': ramp('#4860a0', 6)}[kind]
    im.rect(0, 0, 32, 32, INK); F = ST if kind != 'boss' else GD
    for x in (1, 28): im.rect(x, 1, 3, 31, F[3]); im.rect(x, 1, 1, 31, F[5])
    im.rect(1, 1, 30, 3, F[4]); im.rect(1, 3, 30, 1, F[2])
    if op: im.rect(5, 5, 22, 27, '#100818'); return im
    if kind == 'shut':
        for x in range(5, 27, 4): im.rect(x, 5, 3, 27, r[3]); im.rect(x, 5, 1, 27, r[5]); im.rect(x + 2, 5, 1, 27, r[1])
        for y in (10, 22): im.rect(5, y, 22, 3, r[2]); im.rect(5, y, 22, 1, r[4])
        return im
    im.rect(5, 5, 22, 27, r[2])
    for x in range(5, 27, 5): im.rect(x, 5, 1, 27, r[0]); im.rect(x + 1, 5, 1, 27, r[3])
    im.rect(15, 5, 2, 27, INK)
    for y in (8, 24): im.rect(5, y, 22, 3, IR[3]); im.rect(5, y, 22, 1, IR[5])
    if kind == 'lock': im.rect(10, 12, 12, 11, INK); im.rect(11, 13, 10, 9, GD[3]); im.rect(11, 13, 10, 1, GD[5]); im.rect(15, 15, 2, 5, INK); im.rect(14, 15, 4, 2, INK)
    if kind == 'boss': im.ellipse(16, 17, 8, 8, INK); im.ellipse(16, 17, 6.6, 6.6, GD[3]); im.blit(bell(11, 12, ramp('#802840', 6)), 11, 11)
    if kind == 'seal':
        im.ellipse(16, 17, 8, 8, INK); im.ellipse(16, 17, 6.6, 6.6, '#68b0e8'); im.ellipse(16, 17, 4.4, 4.4, r[1]); im.ellipse(16, 17, 2.4, 2.4, '#c8f0f8')
    return im

def way(F=None):
    # an open gate: only posts and lintel, the floor of the passage shows through
    im = Canvas(32, 32); F = F or ST
    for x in (0, 27): im.rect(x, 0, 5, 32, INK); im.rect(x + 1, 1, 3, 30, F[3]); im.rect(x + 1, 1, 1, 30, F[5])
    im.rect(0, 0, 32, 6, INK); im.rect(1, 1, 30, 3, F[4]); im.rect(1, 3, 30, 1, F[2])
    for x in range(6, 27, 4): im.rect(x, 5, 2, 3, IR[3]); im.rect(x, 7, 2, 1, INK)
    return im

def stairs(up):
    im = Canvas(32, 32); im.rect(0, 0, 32, 32, INK)
    for i in range(6):
        y = i * 5 + 1; k = (5 - i) if up else i; k = i if not up else 5 - i
        r = ramp('#a098a8', 6); v = max(0, min(5, (i if up else 5 - i)))
        ins = (5 - i) if up else i
        im.rect(1 + ins, y, 30 - 2 * ins, 4, r[v]); im.rect(1 + ins, y, 30 - 2 * ins, 1, r[min(5, v + 1)])
    return im

def ladder():
    im = Canvas(16, 16); im.ellipse(8, 8, 7.8, 7.4, INK); im.ellipse(8, 8.6, 6.4, 5.8, '#140a18')
    for x in (4, 10): im.rect(x, 1, 2, 12, WD[4]); im.rect(x + 1, 1, 1, 12, WD[2])
    for y in (4, 8): im.rect(5, y, 6, 2, WD[4]); im.rect(5, y + 1, 6, 1, WD[2])
    return im

def cave(col='#9890a0'):
    c = Clay(48, 40); r = ramp(col, 6)
    for x, y, rx, ry in ((8, 28, 9, 12), (40, 28, 9, 12), (24, 10, 14, 9), (11, 15, 9, 9), (37, 15, 9, 9)): c.group().ball(x, y, 0, rx, ry, 7, r)
    im = c.render(); im.poly([(12, 40), (13, 24), (18, 16), (24, 14), (30, 16), (35, 24), (36, 40)], INK); im.poly([(14, 40), (15, 25), (19, 18), (24, 16), (29, 18), (33, 25), (34, 40)], '#100818'); return im

def crate(metal=False):
    im = Canvas(16, 20); r = WD if not metal else IR; im.rect(0, 1, 16, 19, INK); im.rect(1, 2, 14, 10, r[4]); im.frame(1, 2, 14, 10, r[5]); im.frame(3, 4, 10, 6, r[2]); im.rect(1, 12, 14, 7, r[2]); im.rect(1, 12, 14, 1, r[1])
    for x in (1, 13): im.rect(x, 12, 2, 7, r[3])
    im.rect(4, 5, 8, 4, r[3]); 
    if metal:
        for p in ((2, 3), (13, 3), (2, 10), (13, 10)): im.put(*p, r[1])
    return im
def barrel():
    c = Clay(16, 20); c.cone(8, 4, 11, 5.6, 7, 0, WD, curve=.2); c.cone(8, 11, 18, 7, 5.8, 0, WD, curve=-.2); im = c.render(); im.ellipse(8, 4.6, 5.4, 2.2, WD[4]); im.ellipse(8, 4.8, 4, 1.4, WD[2])
    for y in (8, 14):
        for x in range(1, 15):
            if im.get(x, y)[3]: im.put(x, y, IR[4]); im.put(x, y + 1, IR[2])
    return im
def pot(col='#c87048'):
    c = Clay(14, 16); r = ramp(col, 6); c.ball(7, 9.4, 0, 6, 5.4, 6, r); c.group().cone(7, 2, 5, 3.8, 3.4, 2, r); im = c.render(); im.ellipse(7, 2.8, 3, 1.2, INK)
    for x in range(1, 13): 
        if im.get(x, 8)[3] and x % 3: im.put(x, 8, r[5])
    return im
def iceblock():
    im = Canvas(16, 20); r = ramp('#88c8e8', 6); im.rect(0, 1, 16, 19, r[0]); im.rect(1, 2, 14, 10, r[4]); im.rect(1, 12, 14, 7, r[2]); im.rect(1, 2, 14, 1, '#ffffff'); im.rect(1, 11, 14, 1, r[5]); im.line(3, 9, 8, 4, '#ffffff'); im.line(5, 10, 11, 4, '#ffffff'); im.line(3, 17, 6, 13, r[4]); return im
def saltpillar(st=0):
    c = Clay(18, 28); r = ramp('#e0d8e8', 6, dark=.42); h = (26, 17, 9)[st]
    y = 26 - h
    c.cone(9, y, 26, 4, 7, 0, r); c.group().slab([(3, 26), (4, y + 5), (8, y), (9, 26)], 3, r, n=(-.6, -.2, .7)); c.group().slab([(9, 26), (8, y + 1), (13, y + 4), (15, 26)], 3, r, n=(.6, .1, .7)); return c.render()
def platform(col='#c8a060'):
    im = Canvas(32, 38); r = ramp(col, 6); im.rect(0, 0, 32, 32, INK); im.rect(1, 1, 30, 30, r[3]); im.frame(1, 1, 30, 30, r[5]); im.frame(4, 4, 24, 24, r[1]); im.frame(5, 5, 22, 22, r[4]); im.ellipse(16, 16, 6, 6, r[1]); im.ellipse(16, 16, 4.6, 4.6, r[4]); im.rect(0, 32, 32, 6, INK); im.rect(1, 32, 30, 5, r[1]); return im
def spikes(up):
    im = Canvas(16, 16); im.rect(0, 0, 16, 16, IR[1]); im.frame(0, 0, 16, 16, IR[0])
    for y in (4, 12):
        for x in (4, 12):
            im.ellipse(x, y, 2.6, 2.2, INK)
            if up: im.poly([(x - 2, y + 1), (x, y - 6), (x + 2, y + 1)], INK); im.line(x, y, x, y - 4, '#e8f0f8'); im.put(x + 1, y, IR[3])
    return im
def mirror():
    im = Canvas(28, 40); im.ellipse(14, 17, 12, 16, INK); im.ellipse(14, 17, 11, 15, GD[3]); im.ellipse(13.4, 16.4, 10, 14, GD[4]); im.ellipse(14, 17, 8.6, 12.6, '#304878'); im.ellipse(13, 15, 7, 10.4, '#6898c8'); im.line(9, 18, 16, 8, '#e0f8f8', 2); im.line(13, 22, 19, 13, '#a8d8f0')
    im.rect(7, 33, 15, 6, INK); im.rect(8, 34, 13, 4, GD[2]); im.rect(8, 34, 13, 1, GD[4]); return im
def statue(col='#8890a8'):
    c = Clay(22, 38); r = ramp(col, 6); c.cone(11, 15, 31, 4.6, 7.6, 0, r); c.group().ball(11, 9, 3, 4.8, 5.2, 5, r); c.group().cone(11, 2, 8, 1, 5.4, 4, r, curve=.2); c.group().limb((6, 17, 4), (9, 23, 6), 2.2, 2, r); c.limb((16, 17, 4), (13, 23, 6), 2.2, 2, r); c.group().cone(11, 30, 37, 9.6, 10.4, 2, ramp('#686c84', 5)); im = c.render(); im.blit(bell(9, 10, GD), 7, 20); im.put(9, 10, INK); im.put(13, 10, INK); return im
def gong(f):
    im = Canvas(28, 32); im.rect(1, 2, 4, 29, INK); im.rect(2, 3, 2, 27, WD[4]); im.rect(23, 2, 4, 29, INK); im.rect(24, 3, 2, 27, WD[4]); im.rect(0, 1, 28, 4, INK); im.rect(1, 2, 26, 2, WD[4]); o = (0, 1, -1)[f]; im.line(9, 4, 10 + o, 9, '#e0d0a0'); im.line(18, 4, 17 + o, 9, '#e0d0a0'); im.ellipse(14 + o, 16, 9, 9, INK); im.ellipse(14 + o, 16, 8, 8, GD[2]); im.ellipse(13.5 + o, 15.5, 6.6, 6.6, GD[4]); im.ellipse(14 + o, 16, 3.4, 3.4, GD[3]); im.ellipse(13 + o, 15, 1.4, 1.4, '#ffffd0'); return im

# ---- furnishing
def sign():
    im = Canvas(16, 18); im.rect(6, 9, 4, 9, INK); im.rect(7, 9, 2, 8, WD[3]); im.rect(0, 1, 16, 10, INK); im.rect(1, 2, 14, 8, WD[4]); im.rect(1, 2, 14, 1, WD[5]); im.rect(3, 4, 9, 1, WD[1]); im.rect(3, 6, 10, 1, WD[1]); im.rect(3, 8, 6, 1, WD[1]); return im
def grave():
    c = Clay(16, 20); c.cone(8, 6, 18, 6, 6.6, 0, GY); c.ball(8, 7, 0, 6, 5.4, 5, GY); im = c.render(); im.blit(bell(7, 8, GY), 5, 5); im.rect(4, 14, 8, 1, GY[1]); return im
def fence(v, end=False):
    im = Canvas(16, 18); r = WD
    if v:
        im.rect(6, 0, 4, 18, INK); im.rect(7, 0, 2, 18, r[3]); im.rect(5, 4, 6, 9, INK); im.rect(6, 5, 4, 7, r[4]); im.rect(6, 5, 1, 7, r[5]); return im
    im.rect(0, 6, 16, 4, INK); im.rect(0, 7, 16, 2, r[4]); im.rect(0, 11, 16, 4, INK); im.rect(0, 12, 16, 2, r[3])
    for x in (1, 9): im.rect(x, 2, 6, 15, INK); im.rect(x + 1, 3, 4, 13, r[3]); im.rect(x + 1, 3, 1, 13, r[5]); im.rect(x + 1, 3, 4, 1, r[5])
    return im
def lamp(f, lit=True):
    im = Canvas(16, 36); im.rect(6, 12, 4, 22, INK); im.rect(7, 12, 2, 21, IR[4]); im.rect(4, 32, 8, 4, INK); im.rect(5, 33, 6, 2, IR[3]); im.poly([(8, 0), (14, 4), (2, 4)], INK); im.rect(3, 4, 10, 10, INK); im.rect(4, 5, 8, 8, ('#f8d868', '#f8e898')[f] if lit else '#485868'); 
    if lit: im.rect(6, 7, 4, 5, '#ffffe8')
    im.rect(4, 5, 1, 8, IR[3]); im.rect(11, 5, 1, 8, IR[3]); return im
def flowers(c1, c2):
    im = Canvas(16, 16); im.rect(1, 9, 14, 7, INK); im.rect(2, 10, 12, 5, ramp('#c07048', 5)[3]); im.rect(2, 10, 12, 1, ramp('#c07048', 5)[4]); 
    for x, y, c in ((3, 6, c1), (8, 4, c2), (12, 6, c1), (6, 8, c2), (10, 8, c1)): im.line(x, y, x, 9, '#38783c'); im.ellipse(x + .5, y + .5, 2.2, 2.2, INK); im.ellipse(x + .5, y + .5, 1.6, 1.6, c); im.put(x, y, '#ffffff')
    return im
def bed(col):
    im = Canvas(20, 32); r = ramp(col, 5); im.rect(0, 0, 20, 32, INK); im.rect(1, 1, 18, 5, WD[4]); im.rect(1, 1, 18, 1, WD[5]); im.rect(1, 28, 18, 3, WD[3]); im.rect(2, 6, 16, 22, '#e8e0f0'); im.rect(4, 7, 12, 6, '#ffffff'); im.rect(4, 12, 12, 1, '#b8b0c8'); im.rect(2, 15, 16, 13, r[2]); im.rect(2, 15, 16, 3, r[4]); im.rect(2, 18, 16, 1, r[1]); 
    for x in range(4, 17, 4): im.rect(x, 20, 1, 7, r[3])
    return im
def table(w=32, item=None):
    im = Canvas(w, 24); im.rect(0, 2, w, 14, INK); im.rect(1, 3, w - 2, 9, WD[4]); im.rect(1, 3, w - 2, 1, WD[5]); im.rect(1, 12, w - 2, 3, WD[2]); 
    for y in (6, 9): im.rect(3, y, w - 6, 1, WD[3])
    for x in (2, w - 6): im.rect(x, 16, 4, 8, INK); im.rect(x + 1, 16, 2, 7, WD[3])
    if item == 'food': im.ellipse(10, 7, 4, 2.6, '#f0f0f8'); im.ellipse(10, 6.6, 2.4, 1.6, '#d89040'); im.rect(20, 3, 4, 5, INK); im.rect(21, 4, 2, 3, '#80b8d8')
    if item == 'book': im.rect(9, 4, 13, 7, INK); im.rect(10, 5, 5, 5, '#f8f0d8'); im.rect(16, 5, 5, 5, '#f8f0d8'); im.rect(11, 6, 3, 1, '#8880a0'); im.rect(17, 7, 3, 1, '#8880a0')
    if item == 'tools': im.line(6, 9, 13, 4, IR[4], 2); im.rect(12, 3, 4, 3, IR[2]); im.blit(bell(10, 10, BR), 19, 0)
    return im
def stool(): 
    im = Canvas(14, 14); im.rect(2, 7, 3, 7, INK); im.rect(9, 7, 3, 7, INK); im.ellipse(7, 5, 6.6, 4.4, INK); im.ellipse(7, 4.6, 5.4, 3.2, '#c85848'); im.ellipse(6.4, 4, 3.6, 1.8, '#e88868'); return im
def shelf(k):
    im = Canvas(32, 34); im.rect(0, 0, 32, 34, INK); im.rect(1, 1, 30, 32, WD[2]); im.rect(1, 1, 30, 2, WD[5]); R = random.Random(k)
    for y in (5, 14, 23):
        im.rect(3, y, 26, 8, WD[0]); im.rect(2, y + 8, 28, 1, WD[4]); x = 4
        while x < 27:
            if k == 0:
                w = R.choice((2, 3)); h = R.choice((5, 6, 7)); c = ramp(R.choice(('#c04848', '#4868b0', '#48885c', '#c89838', '#7850a0')), 4); im.rect(x, y + 8 - h, w, h, c[2]); im.rect(x, y + 8 - h, 1, h, c[3]); im.rect(x, y + 10 - h, w, 1, c[1]); x += w + (R.random() < .2)
            elif k == 1: c = R.choice(('#c87048', '#5888b0', '#88a058', '#d0b060')); im.ellipse(x + 2.5, y + 5, 2.6, 3, c); im.rect(x + 1, y + 1, 3, 1, c); im.put(x + 1, y + 4, '#ffffff'); x += 7
            else: im.blit(bell(7, 8, R.choice((BR, GD, GY))), x, y); x += 8
    return im
def stove(f):
    im = Canvas(24, 36); r = ramp('#585468', 6); im.rect(15, 0, 7, 14, INK); im.rect(16, 0, 5, 14, r[3]); im.rect(16, 0, 1, 14, r[5]); im.rect(0, 11, 24, 24, INK); im.rect(1, 12, 22, 6, r[4]); im.rect(1, 12, 22, 1, r[5]); im.rect(1, 18, 22, 16, r[2]); im.ellipse(7, 14, 4, 2, r[1]); im.rect(5, 21, 14, 9, INK); im.rect(6, 22, 12, 7, '#d04818'); im.rect(7 + f, 24, 9, 5, '#f8a030'); im.rect(9 - f, 26, 6, 3, '#f8f080'); im.rect(3, 7, 8, 6, INK); im.rect(4, 8, 6, 4, '#b85038'); im.rect(4, 8, 6, 1, '#e08860'); return im
def counter(): 
    im = Canvas(16, 24); im.rect(0, 2, 16, 22, INK); im.rect(0, 3, 16, 9, WD[4]); im.rect(0, 3, 16, 1, WD[5]); im.rect(0, 12, 16, 11, WD[2]); im.rect(0, 12, 16, 1, WD[1]); im.rect(3, 15, 10, 6, WD[3]); im.frame(3, 15, 10, 6, WD[1]); return im
def anvil():
    im = Canvas(24, 20); im.poly([(0, 3), (22, 2), (23, 7), (16, 10), (16, 14), (20, 19), (5, 19), (9, 14), (9, 10), (4, 7)], INK); im.poly([(2, 4), (21, 3), (21, 6), (15, 8), (14, 14), (18, 18), (7, 18), (11, 14), (10, 8), (5, 6)], IR[3]); im.rect(4, 4, 17, 1, IR[5]); im.rect(11, 9, 2, 5, IR[4]); return im
def rug(col):
    im = Canvas(48, 32); r = ramp(col, 5); im.rect(0, 1, 48, 30, r[1]); im.rect(2, 2, 44, 28, r[3]); im.frame(4, 4, 40, 24, '#f0d890'); im.frame(6, 6, 36, 20, r[1]); im.poly([(24, 8), (36, 16), (24, 24), (12, 16)], '#f0d890'); im.poly([(24, 10), (33, 16), (24, 22), (15, 16)], r[2])
    for y in range(2, 31, 2): im.put(0, y, '#f0e8d0'); im.put(47, y, '#f0e8d0')
    return im
def nets():
    im = Canvas(32, 30); im.rect(1, 2, 3, 28, INK); im.rect(2, 3, 1, 26, WD[4]); im.rect(28, 2, 3, 28, INK); im.rect(29, 3, 1, 26, WD[4]); im.line(3, 4, 28, 4, WD[3], 2)
    for i in range(-24, 30, 5): 
        for t in range(22):
            for s in (1, -1):
                x = i + t if s == 1 else 32 - i - t
                if 3 < x < 28 and t < 19 + 3 * math.sin(x / 4): im.put(x, 5 + t, '#c8c0a0')
    for x, c in ((8, '#e06048'), (16, '#f0c048'), (23, '#e06048')): im.ellipse(x, 24, 2.6, 2.6, INK); im.ellipse(x, 24, 1.8, 1.8, c)
    return im
def buoy(f):
    im = Canvas(16, 26); c = Clay(16, 26); c.cone(8, 4 + f, 21 + f, 2.4, 6.6, 0, ramp('#d84840', 6)); im = c.render(); 
    for y in (11, 12, 13): 
        for x in range(16):
            if im.get(x, y + f)[3]: im.put(x, y + f, '#f0f0f8')
    im.ellipse(8, 4 + f, 2.4, 2.4, INK); im.ellipse(8, 4 + f, 1.6, 1.6, '#f8e070'); im.rect(0, 22, 16, 1, '#b8e8f0'); im.rect(2, 23, 12, 3, '#58a8d8', .6); return im
def boat():
    c = Clay(48, 28); c.slab([(1, 10), (9, 25), (38, 25), (47, 7), (40, 13), (10, 14)], 3, WD, n=(0, .4, .8)); im = c.render(); im.poly([(2, 10), (10, 14), (40, 13), (46, 8), (38, 9), (10, 10)], WD[0]); im.rect(16, 10, 4, 3, WD[4]); im.rect(28, 10, 4, 3, WD[4]); im.line(6, 17, 42, 16, '#e0e0e8'); im.line(4, 13, 12, 15, WD[5]); im.line(20, 9, 40, 2, INK, 3); im.line(20, 9, 40, 2, WD[4]); return im
def kite(f, col='#e05048'):
    im = Canvas(32, 34); o = f; im.poly([(16, 0 + o), (28, 11 + o), (16, 24 + o), (4, 11 + o)], INK); im.poly([(16, 2 + o), (26, 11 + o), (16, 11 + o)], col); im.poly([(16, 2 + o), (6, 11 + o), (16, 11 + o)], '#f8d060'); im.poly([(6, 11 + o), (16, 22 + o), (16, 11 + o)], col); im.poly([(26, 11 + o), (16, 22 + o), (16, 11 + o)], '#5898d8')
    for i in range(9): im.put(16 + int(3 * math.sin(i * .9 + f * 3)), 24 + o + i, '#f8f0e0' if i % 3 else col)
    return im
def stall(col):
    im = Canvas(48, 44); r = ramp(col, 5); im.rect(3, 12, 3, 31, INK); im.rect(4, 12, 1, 30, WD[4]); im.rect(42, 12, 3, 31, INK); im.rect(43, 12, 1, 30, WD[4]); im.rect(2, 26, 44, 17, INK); im.rect(3, 27, 42, 5, WD[5]); im.rect(3, 32, 42, 10, WD[3])
    for x in range(5, 44, 6): im.rect(x, 32, 1, 10, WD[1])
    for i, x in enumerate(range(7, 42, 5)): c = ('#e05848', '#f0b840', '#68b058')[i // 3 % 3]; im.ellipse(x, 26, 2.8, 2.6, INK); im.ellipse(x, 26, 2, 1.8, c); im.put(x - 1, 25, '#ffffff')
    im.poly([(4, 1), (44, 1), (48, 14), (0, 14)], INK)
    for x in range(48):
        for y in range(2, 14):
            if im.get(x, y)[3] and 1 <= x < 47 and x > (14 - y) * .32 and x < 48 - (14 - y) * .32: im.put(x, y, (r[3] if (x // 6) % 2 else '#f8f0e0') if y < 11 else (r[1] if (x // 6) % 2 else '#c8b8a8'))
    return im
def hay():
    c = Clay(24, 20); r = ramp('#e0b850', 6); c.cone(12, 4, 18, 9, 10.6, 0, r); c.ball(12, 6, 2, 9, 4.6, 4, r); im = c.render(); R = random.Random(2)
    for _ in range(40): 
        x, y = R.randrange(2, 21), R.randrange(3, 17)
        if im.get(x, y)[3] and im.get(x + 1, y)[3]: im.line(x, y, x + 1, y + 1, r[R.choice((1, 2, 5))])
    return im
def clothes():
    im = Canvas(48, 28); im.rect(1, 2, 3, 26, INK); im.rect(2, 3, 1, 24, WD[4]); im.rect(44, 2, 3, 26, INK); im.rect(45, 3, 1, 24, WD[4]); im.line(3, 4, 44, 4, '#f0e8d8')
    for x, w, h, c in ((7, 10, 14, '#f0f0f8'), (20, 8, 10, '#e07068'), (31, 11, 13, '#70a0d8')): r = ramp(c, 5); im.rect(x, 4, w, h, INK); im.rect(x + 1, 5, w - 2, h - 2, r[3]); im.rect(x + 1, h, w - 2, 2, r[2]); im.put(x + 1, 4, '#f8d060'); im.put(x + w - 2, 4, '#f8d060')
    return im
def pier(): 
    c = Clay(10, 20); c.cone(5, 3, 19, 3.6, 3.8, 0, WD); im = c.render(); im.ellipse(5, 3.4, 3, 1.4, WD[5]); im.rect(1, 9, 8, 1, '#e0d0a0'); im.rect(1, 11, 8, 1, '#e0d0a0'); return im

# ---- pickups, shots, fx
CH = ['.kkkk..kkkk.', 'kxxxxkkxxxxk', 'kxwwxxxxxxxk', 'kxwwxxxxxxsk', 'kxxxxxxxxxsk', '.kxxxxxxxsk.', '..kxxxxxsk..', '...kxxxsk...', '....kkkk....']
def chime(fill='#f05878'):
    im = Canvas(12, 14); r = ramp(fill, 6); im.blit(bell(12, 13, r), 0, 0); im.put(4, 5, '#ffffff'); im.put(4, 6, '#ffffff'); return im
def coin(r, w):
    im = Canvas(12, 12); im.ellipse(6, 6, w, 5.6, INK)
    if w > 2: im.ellipse(6, 6, w - 1.1, 4.5, r[2]); im.ellipse(5.6, 5.6, w - 1.8, 3.8, r[4]); im.rect(5, 4, 2, 4, r[1]) if w > 4 else None
    else: im.rect(5, 2, 2, 8, r[4])
    return im
def shard():
    im = Canvas(14, 14); r = ramp('#58c8e8', 6); im.poly([(7, 0), (13, 5), (10, 13), (3, 12), (0, 5)], INK); im.poly([(7, 1), (11, 5), (7, 7)], r[5]); im.poly([(7, 1), (2, 5), (7, 7)], r[4]); im.poly([(2, 5), (7, 7), (4, 11)], r[3]); im.poly([(11, 5), (7, 7), (9, 12)], r[2]); im.poly([(7, 7), (4, 11), (9, 12)], r[1]); im.put(6, 3, '#ffffff'); return im
def key(): 
    im = Canvas(10, 16); im.ellipse(5, 4.5, 4.6, 4.4, INK); im.ellipse(5, 4.5, 3.4, 3.2, GD[4]); im.ellipse(5, 4.6, 1.5, 1.5, INK); im.rect(3, 8, 4, 8, INK); im.rect(4, 7, 2, 8, GD[4]); im.rect(5, 10, 4, 2, INK); im.rect(5, 13, 4, 2, INK); im.put(7, 10, GD[3]); im.put(7, 13, GD[3]); im.put(3, 3, '#ffffff'); return im
def tongue(r=None):
    c = Clay(16, 24); r = r or ramp('#d06840', 6); c.cone(8, 3, 16, 1.7, 2.4, 0, r); c.group().ball(8, 18, 2, 5.4, 4.8, 5, r); im = c.render(); im.ellipse(8, 2.6, 3, 2.4, INK); im.ellipse(8, 2.6, 1.8, 1.4, r[4]); im.put(8, 3, INK); return im
def puffer(f):
    c = Clay(18, 18); r = ramp('#f0a838', 6); k = (6, 6.8)[f]; c.ball(9, 9, 0, k, k - .4, 6, r); im = c.render()
    for a in range(0, 360, 45): x, y = 9 + (k + 1) * math.cos(math.radians(a)), 9 + (k + 1) * math.sin(math.radians(a)); im.put(int(x), int(y), INK)
    im.ellipse(9, 12, 4, 2.4, '#f8f0d0'); 
    for x in (6, 11): im.rect(x, 6, 3, 3, '#ffffff'); im.put(x + 1, 7, INK)
    im.rect(8, 11, 3, 1, INK); return im
def bolt(col, n):
    c = Clay(12, 12); c.ball(6, 6, 0, n, n, n, ramp(col, 6)); im = c.render(); im.put(4, 4, '#ffffff'); return im
def gust(f):
    im = Canvas(24, 24); 
    for k, (ro, col) in enumerate(((10, '#ffffff'), (7, '#c8e8f8'), (4, '#ffffff'))):
        for a in range(0, 250, 6): t = math.radians(a + f * 45 + k * 100); im.put(int(12 + ro * math.cos(t)), int(12 + ro * .8 * math.sin(t)), col)
    return im
def hook(): 
    im = Canvas(12, 12); im.line(1, 6, 8, 6, INK, 3); im.line(1, 6, 8, 6, IR[4]); im.poly([(6, 1), (11, 6), (6, 11), (8, 6)], INK); im.poly([(7, 3), (10, 6), (7, 9), (8, 6)], IR[5]); return im
def slash_arc(f, col='#ffffff'):
    pass
def puff(f):
    im = Canvas(24, 24); R = random.Random(4); n = (3, 6, 9, 11)[f]
    for i in range(7): a = i * 2 * math.pi / 7; r = (5, 4.6, 3.4, 1.6)[f]; x, y = 12 + n * .8 * math.cos(a), 12 + n * .7 * math.sin(a); im.ellipse(x, y, r, r, '#b8b0c8'); 
    for i in range(7): a = i * 2 * math.pi / 7; r = (4, 3.6, 2.4, .8)[f]; x, y = 11.5 + n * .8 * math.cos(a), 11.5 + n * .7 * math.sin(a); im.ellipse(x, y, r, r, '#f8f8ff')
    return im
def star(f, c='#fff8c0', d='#f0a030'):
    im = Canvas(24, 24); n = (6, 11, 9)[f]
    for i in range(8):
        a = i * math.pi / 4 + (f == 2) * .39; l = n * (1 if i % 2 == 0 else .6); s = 0 if f < 2 else 5
        im.line(int(12 + s * math.cos(a)), int(12 + s * math.sin(a)), int(12 + l * math.cos(a)), int(12 + l * math.sin(a)), d if f == 2 else c, 2 if f < 2 and i % 2 == 0 else 1)
    if f < 2: im.ellipse(12, 12, 3 + f, 3 + f, '#ffffff')
    return im
def splash(f):
    im = Canvas(24, 18); w = (5, 8, 10, 11)[f]; h = (6, 9, 6, 0)[f]
    im.ellipse(12, 13, w, w * .4, '#e8f8ff'); im.ellipse(12, 13, w - 1.6, w * .4 - 1.2, '#58a8e0')
    if h:
        for s in (-1, 1): im.ellipse(12 + s * w * .7, 13 - h, 1.6, 2, '#e8f8ff'); im.ellipse(12 + s * w * .3, 12 - h * 1.2, 1.2, 1.8, '#a8e0f8')
    return im
def boom(f):
    im = Canvas(48, 48); n = (9, 17, 21, 22)[f]; C = (('#ffffff', '#f8f0a0', '#f8a030'), ('#fff8c0', '#f8a838', '#e05028'), ('#f8b040', '#c85838', '#685868'), ('#a898a8', '#807080', '#584858'))[f]
    for k in range(3):
        for i in range(9):
            a = i * 2 * math.pi / 9 + f * .3; q = n * (.72 if f < 3 else .85); r = n * (.42, .30, .17)[k] * (1, 1, .8, .45)[f]
            im.ellipse(24 + q * math.cos(a), 24 + q * .9 * math.sin(a), r, r, C[2 - k])
    if f < 2: im.ellipse(24, 24, n * .75, n * .7, C[0])
    return im
def splitbit(col, f): 
    im = Canvas(8, 8); im.ellipse(4, 4, 3, 1.6 + f, INK); im.ellipse(4, 4, 2, .8 + f, col); return im
def shards(col='#c87048'):
    # what stays of a pot: the round foot and two pieces
    im = Canvas(14, 8); r = ramp(col, 6)
    im.stamp(['....kkkkkk....', '...kdaaaadk...', '.kkkbdddddckk.', 'kebkkbcccckkek', 'kbak.kkkk.kbbk', '.kk........kk.'], {'k': INK, 'd': r[4], 'a': r[0], 'b': r[1], 'c': r[2], 'e': r[4]}, 0, 1); return im
def stubs(col, tip):
    # what stays of a bush: cut twigs with a few leaves at the foot
    im = Canvas(14, 9); r = ramp(col, 6)
    im.stamp(['...k...kk.....', '..ktk.ktk.kk..', '..kwkkkwkktk..', '.kkwwkwwkwkkk.', 'kblkwwwwwwkblk', 'kabbkkwwkkbbak', '.kaabkkkkbaak.', '..kkkk..kkkk..'], {'k': INK, 't': tip, 'w': '#80583c', 'l': r[5], 'b': r[3], 'a': r[2]}, 0, 0); return im
def note(col): 
    im = Canvas(9, 11); im.stamp(['..kkkkk.', '..kxxxk.', '..kxkkk.', '..kxk...', '..kxk...', '.kkxk...', 'kxxxk...', 'kxxxk...', '.kkk....'], {'k': INK, 'x': col}, 0, 1); return im
def bubble(t):
    im = Canvas(14, 16); im.ellipse(7, 7, 7, 6.6, INK); im.ellipse(7, 7, 5.8, 5.4, '#ffffff'); im.poly([(5, 12), (9, 12), (5, 16)], INK)
    if t == '!': im.rect(6, 3, 2, 5, '#d83838'); im.rect(6, 9, 2, 2, '#d83838')
    elif t == '?': im.rect(5, 3, 4, 2, '#3868c8'); im.rect(8, 4, 2, 2, '#3868c8'); im.rect(6, 6, 2, 2, '#3868c8'); im.rect(6, 9, 2, 2, '#3868c8')
    elif t == '.': [im.rect(x, 7, 2, 2, INK) for x in (3, 6, 9)]
    else: im.stamp(['.xx.xx.', 'xxxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...'], {'x': '#e84868'}, 4, 4)
    return im
def light(r=32):
    im = Canvas(r * 2, r * 2)
    for y in range(r * 2):
        for x in range(r * 2):
            d = math.hypot(x + .5 - r, y + .5 - r) / r
            if d < 1: v = int((1 - d) ** 1.4 * 8) / 8; im.put(x, y, (255, 255, 255), v)
    return im

def one(n, im, ox=None, oy=None, **k): sheet(n, {'idle': (0, [im])}, ox=im.w // 2 if ox is None else ox, oy=im.h - 1 if oy is None else oy, **k)
def states(n, d, ox=None, oy=None, **k):
    f = next(iter(d.values())); f = f if isinstance(f, list) else [f]
    sheet(n, {a: ((v[0], v[1]) if isinstance(v, tuple) else (0, v if isinstance(v, list) else [v])) for a, v in d.items()}, ox=f[0].w // 2 if ox is None else ox, oy=f[0].h - 1 if oy is None else oy, colors=16, **k) if not isinstance(f, tuple) else None

def main():
    def S(n, ox, oy, **a): sheet(n, {k: v if isinstance(v, tuple) else (0, [v]) for k, v in a.items()}, ox=ox, oy=oy, colors=16)
    sw = [0, .16, .24, .16, 0, -.16, -.24, -.16]
    S('tidebell', 28, 57, grey=tidebell(0, 0), idle=tidebell(0, 1), swing=(12, [tidebell(s, 1) for s in sw]), greyswing=(12, [tidebell(s * .4, 0) for s in sw]))
    S('oldmercy', 46, 93, idle=oldmercy(), grey=oldmercy(lit=False), swing=(8, [oldmercy(s * .7) for s in sw]))
    S('smallbell', 8, 24, idle=small_bell(0), swing=(14, [small_bell(s) for s in sw]), grey=small_bell(0, GY))
    S('tidestone', 12, 30, low=tidestone(0), high=tidestone(1)); S('sounding', 9, 25, off=sounding(0), lit=sounding(1))
    S('callbell', 10, 23, off=callbell(), on=(3, [callbell(1), callbell(2)]), swing=(12, [callbell(1, 1), callbell(2), callbell(1, -1), callbell(2)]))
    S('lever', 8, 15, off=lever(0), on=lever(1)); S('plate', 8, 8, off=plate(0), on=plate(1), heavy=plate(0, '#7880a0'), heavyon=plate(1, '#7880a0'))
    one('post', post(), oy=20); S('vane_prop', 16, 31, r=vane(0), d=vane(1), l=vane(2), u=vane(3)); one('crabhole', crabhole(), oy=10); S('crackwall', 8, 8, idle=crackwall(), top=crackwall(True)); S('hollow_tree', 11, 29, idle=deadtree()); S('hollow', 8, 8, idle=hollow(), top=hollow(True))
    S('brazier', 8, 27, lit=(8, [brazier(f) for f in range(4)]), out=brazier(0, False), blue=(8, [brazier(f, True, True) for f in range(4)]))
    S('chest', 8, 16, shut=chest(0), open=chest(1)); S('bigchest', 16, 26, shut=chest(0, True), open=chest(1, True))
    S('door', 16, 32, plain=door('plain'), lock=door('lock'), boss=door('boss'), shut=door('shut'), seal=door('seal'), open=door('plain', True), way=way(), bossopen=door('boss', True), bossway=way(GD))
    S('stairs', 16, 32, up=stairs(1), down=stairs(0)); one('ladder', ladder(), oy=8)
    S('cave', 24, 40, idle=cave(), ash=cave('#786870'), snow=cave('#a0b0c8'), moor=cave('#a89078'))
    S('crate', 8, 18, idle=crate(), iron=crate(True)); one('barrel', barrel(), oy=17); S('pot', 7, 14, idle=pot(), blue=pot('#6888b8')); S('broken', 7, 6, pot=shards(), blue=shards('#6888b8'), green=stubs('#58a048', '#e8c890'), marsh=stubs('#78904c', '#d8c090'), moor=stubs('#907050', '#d8b888'), ash=stubs('#8c8490', '#c8c0c8'), snow=stubs('#c0d8e0', '#f0e8d8')); one('iceblock', iceblock(), oy=18)
    S('saltpillar', 9, 24, idle=saltpillar(0), grow=(16, [saltpillar(2), saltpillar(1)])); S('platform', 16, 16, idle=platform(), blue=platform('#7088b0')); S('spikes', 8, 8, up=spikes(1), down=spikes(0))
    one('mirror', mirror(), oy=36); one('statue', statue(), oy=35); S('gong', 14, 29, idle=gong(0), ring=(16, [gong(0), gong(1), gong(0), gong(2)]))
    one('sign', sign(), oy=15); one('grave', grave(), oy=17); S('fence', 8, 14, h=fence(0), v=fence(1)); S('lamp', 8, 33, lit=(2, [lamp(0), lamp(1)]), off=lamp(0, False))
    S('flowers', 8, 14, red=flowers('#e85058', '#f8d058'), blue=flowers('#6888e8', '#f0f0f8'), pink=flowers('#f090c0', '#a870d8')); S('bed', 10, 30, red=bed('#c04858'), blue=bed('#4870b0'), green=bed('#488858'))
    S('table', 16, 20, idle=table(), food=table(32, 'food'), book=table(32, 'book'), tools=table(32, 'tools')); one('stool', stool(), oy=11); S('shelf', 16, 31, books=shelf(0), jars=shelf(1), bells=shelf(2))
    S('stove', 12, 33, idle=(4, [stove(0), stove(1)])); one('counter', counter(), oy=21); one('anvil', anvil(), oy=17); S('rug', 24, 16, red=rug('#b84050'), blue=rug('#4860a8'), green=rug('#488060')); one('nets', nets(), oy=27)
    S('buoy', 8, 22, idle=(2, [buoy(0), buoy(1)])); one('boat', boat(), oy=22); S('kite', 16, 32, idle=(4, [kite(0), kite(1)]), blue=(4, [kite(0, '#5868d0'), kite(1, '#5868d0')]))
    S('stall', 24, 41, red=stall('#d04848'), blue=stall('#4878c0'), green=stall('#48985c')); one('hay', hay(), oy=17); one('clothes', clothes(), oy=26); one('pier', pier(), oy=17)
    S('drop', 6, 11, chime=chime(), brass=(8, [coin(BR, w) for w in (5.6, 4, 1.6, 4)]), silver=(8, [coin(ramp('#b0b8d0', 6), w) for w in (5.6, 4, 1.6, 4)]), gold=(8, [coin(GD, w) for w in (5.6, 4, 1.6, 4)]))
    S('get', 8, 14, shard=shard(), key=key()); S('tongue', 8, 21, idle=tongue(), song=tongue(ramp('#68b8d8', 6)), mercy=tongue(GD))
    S('shot', 6, 6, burr=bolt('#a87840', 4.5), spit=bolt('#58b8d8', 4), fire=(10, [bolt('#f08030', 4.6), bolt('#f8c040', 5)]), dark=(10, [bolt('#7058a8', 4.6), bolt('#9878d0', 5)]), ice=bolt('#a8e0f8', 4), hook=hook(), salt=bolt('#e8e0f0', 3), seed=bolt('#88a840', 3.6), brass=bolt('#e8b030', 4.4))
    S('puffer', 9, 9, idle=(3, [puffer(0), puffer(1)]), fuse=(12, [puffer(0), puffer(1).tint('#f04030', .55) or puffer(1)])) if False else S('puffer', 9, 9, idle=(3, [puffer(0), puffer(1)]))
    S('gust', 12, 12, idle=(16, [gust(f) for f in range(8)]))
    S('fx', 12, 12, puff=(16, [puff(f) for f in range(4)]), hit=(20, [star(f) for f in range(3)]), clang=(20, [star(f, '#c8f8ff', '#68b0f0') for f in range(3)]))
    S('splash', 12, 13, idle=(12, [splash(f) for f in range(4)])); S('boom', 24, 24, idle=(14, [boom(f) for f in range(4)]))
    B = {'leaf': '#68b050', 'gold': '#e0a040', 'snow': '#ffffff', 'ember': '#f89040', 'dust': '#d0c0a0', 'wood': '#a87848', 'stone': '#a8a0b0', 'ice': '#b0e8f8', 'feather': '#d8d8e8', 'petal': '#f0a0c8', 'clay': '#c87048', 'glaze': '#6888b8', 'ash': '#8c8490', 'moss': '#907050'}
    sheet('bit', {k: (10, [splitbit(c, 0), splitbit(c, 1)]) for k, c in B.items()}, ox=4, oy=4, colors=32)
    S('note', 4, 10, gold=note('#f8d058'), blue=note('#68b8f0'), grey=note('#9890a0'), red=note('#e85868')); S('bubble', 7, 16, ex=bubble('!'), q=bubble('?'), dots=bubble('.'), heart=bubble('h')); 
    sheet('light', {'idle': (0, [light(32)])}, ox=32, oy=32, colors=32)
if __name__ == '__main__':
    main(); save_meta(); print('props ok')
