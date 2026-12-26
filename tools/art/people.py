"""Nell, Cob, and everyone on Carrow."""
from doll import *

NELL = look(scarf='#f0e0b8', coat='#b83828', trim='#e0a848', hair='#403878', legs='#484060', boots='#704830')
YESTER = look(scarf='#e0f0f8', coat='#5878a8', trim='#b8d0e8', hair='#8098c0', legs='#485888', boots='#405078', skin='ice', eyes='#3050a0')
SHADE = look(scarf='#a8a8b8', coat='#686878', trim='#9090a0', hair='#505068', legs='#505060', boots='#484858', skin='grey', eyes='#f8f8f8')


# The quick dash, three poses low along the ground: push off, full stretch, brake. The head never rises above the walk.
DASH = {
    'r': [dict(sq=2.0, arm={'r': (-4, 3, 5), 'l': (3, 3, -4)}, dash=dict(top=2.5, head=(1, .5), feet=((-7, 0), (2, 0)), tail=(-5, 2))),
          dict(sq=3.0, arm={'r': (-6, 1.5, 5), 'l': (-5, 0, -4)}, dash=dict(top=3.5, head=(1.6, 1), feet=((-9, -.4), (8, 0)), tail=(-11, -.5))),
          dict(sq=2.2, arm={'r': (3, 3, 5), 'l': (-4, 3, -4)}, dash=dict(top=-1.5, head=(-.3, 0), feet=((-3, 0), (6, 0)), tail=(-4, -3)))],
    'd': [dict(sq=2.2, arm={'r': (2, 4, 4), 'l': (-3, 1, -2)}, dash=dict(top=0, head=(0, .6), feet=((-3, -2.4), (2.4, .3)), tail=(-6, -2))),
          dict(sq=2.6, arm={'r': (5, .5, -3), 'l': (-5, .5, -3)}, dash=dict(top=0, head=(0, 1.5), feet=((-4.6, -3), (2.4, .5)), tail=(-9, -8))),
          dict(sq=1.8, arm={'r': (4, 3, 3), 'l': (-4, 3, 3)}, dash=dict(top=0, head=(0, -.2), feet=((-3.6, 0), (3.4, .4)), tail=(-7, -4)))],
    'u': [dict(sq=2.2, arm={'r': (2, 4, 4), 'l': (-3, 1, -2)}, dash=dict(top=0, head=(0, .4), feet=((-2.8, .3), (2.8, -2)), tail=(2, 6))),
          dict(sq=2.8, arm={'r': (5, 4, 5), 'l': (-5, 4, 5)}, dash=dict(top=0, head=(0, .4), feet=((-4.4, .4), (2.8, -3)), tail=(6, 9))),
          dict(sq=1.8, arm={'r': (4, 3, 3), 'l': (-4, 3, 3)}, dash=dict(top=0, head=(0, .2), feet=((-3.4, .2), (3.4, 0)), tail=(6, 4)))]}


def hero(name, L):
    A = {}
    for v in 'dur':
        s = {'d': 1, 'u': -1, 'r': 1}[v]
        A['idle_' + v] = (1.6, [person(L, v), person(L, v, sq=.5)])
        A['walk_' + v] = (9, walk(L, v))
        A['push_' + v] = (6, [person(L, v, st, lean=2 if v == 'r' else 0, arm={'r': (4, 2, 5), 'l': (4, 3, 3)} if v == 'r' else {'r': (0, 3 if v == 'd' else -2, 6 if v == 'd' else -4), 'l': (0, 3 if v == 'd' else -2, 6 if v == 'd' else -4)}, sq=1) for st in (.8, 0, -.8, 0)])
        if v == 'r':
            sw = [dict(arm={'r': (-3, -4, 5)}, lean=-1), dict(arm={'r': (4, -1, 6)}, lean=1.5, step=.9), dict(arm={'r': (2, 5, 6)}, lean=2, step=1)]
            use = dict(arm={'r': (5, 0, 6)}, lean=.8)
            ch = dict(arm={'r': (-3, -3, 5)}, sq=.8)
        elif v == 'd':
            sw = [dict(arm={'r': (3, -4, 3)}, lean=.6), dict(arm={'r': (0, 5, 7)}, step=.8, sq=.6), dict(arm={'r': (-6, 4, 8)}, lean=-1, step=1)]
            use = dict(arm={'r': (-1, 4, 8)}, sq=.5)
            ch = dict(arm={'r': (3, -3, 4)}, sq=.8)
        else:
            sw = [dict(arm={'r': (3, 2, 3)}, lean=.6), dict(arm={'r': (0, -6, -3)}, step=.8), dict(arm={'r': (-6, -5, -3)}, lean=-1, step=1)]
            use = dict(arm={'r': (0, -5, -3)}, sq=.5)
            ch = dict(arm={'r': (3, 1, 4)}, sq=.8)
        A['swing_' + v] = (0, [person(L, v, **k) for k in sw])
        A['use_' + v] = (0, [person(L, v, **use)])
        A['charge_' + v] = (8, [person(L, v, st, **ch) for st in (0, .7, 0, -.7)])
        A['hop_' + v] = (0, [person(L, v, **k) for k in DASH[v]])
        def cut(im, d=9):
            o = im.copy()
            o.a[im.h - d:] = 0
            f = Canvas(im.w, im.h).blit(o, 0, d - 3)
            m = f.a[im.h - 3 - 1, :, 3] > 0
            for x in range(im.w):
                if m[x] or (0 < x < im.w - 1 and (m[x - 1] or m[x + 1])):
                    f.put(x, im.h - 3, '#c0e0f0')
            return f
        A['swim_' + v] = (4, [cut(person(L, v, arm={'r': (4, 3, 3), 'l': (-4, 3, 3)})), cut(person(L, v, arm={'r': (5, 1, 3), 'l': (-5, 1, 3)}, dy=.8))])
    A['up'] = (0, [person(L, 'd', arm={'r': (-1, -8, 6)}, look_up=True)])
    A['ring'] = (6, [person(L, 'd', arm={'r': (2, -7, 5)}), person(L, 'd', arm={'r': (4, -6, 5)}, lean=.4)])
    A['hurt'] = (0, [person(L, 'd', blink=True, arm={'r': (4, -2, 3), 'l': (-4, -2, 3)}, lean=-1, dy=-1)])
    A['sad'] = (0, [person(L, 'd', blink=True, sq=1.4)])
    k = person(L, 'd', blink=True, sq=2)
    lie = k.rot90(1)
    o = Canvas(24, 32)
    A['dead'] = (0, [person(L, 'd', blink=True, sq=3), Canvas(32, 32).blit(lie, 0, 9)])
    base = person(L, 'd', arm={'r': (4, -4, 3), 'l': (-4, -4, 3)})
    fall = []
    for q in (.8, .55, .3):
        im = base.img().resize((int(24 * q), int(32 * q)), Image.NEAREST)
        f = Canvas(24, 32); f.blit(Canvas(im.width, im.height, np.array(im)), 12 - im.width // 2, 28 - im.height)
        fall.append(f)
    A['fall'] = (8, fall)
    A['blink'] = (0, [person(L, 'd', blink=True)])
    sheet(name, A)


def cob_frame(step=0, up=0, claw=0, hide=False, crack=False, view='d'):
    c = Clay(20, 18)
    br = ramp('#c89030', 5); leg = ramp('#d86848', 4); cl = ramp('#38a8a0', 4)
    bx = 10
    if not hide:
        for s in (-1, 1):
            for i in range(3):
                a = math.sin(step + i * 2.1) * 1.2
                c.group().limb((bx + s * 3, 12, 0), (bx + s * (5 + i * .9), 15.5 + (a > .6) * -1, i - 1), .9, .6, leg)
            c.group().limb((bx + s * 3, 12, 4), (bx + s * 6.5, 11 - claw * 3, 5), 1, 1, cl)
            c.ball(bx + s * 7, 10 - claw * 4, 6, 2.0 + claw * .3, 1.8, 2, cl)
    y = 11 + (2.5 if hide else 0) - up
    c.group().cone(bx, y - 7, y + 2, 2.6, 5.4, 2, br, curve=-.12)
    c.cone(bx, y + .8, y + 2.6, 5.6, 6.2, 2.4, br)
    c.group().ball(bx, y - 7.4, 3, 1.5, 1.5, 1.5, br)
    if not hide:
        for s in (-1, 1):
            c.group().limb((bx + s * 2, y + 1, 9), (bx + s * 2.4, y - 1.5, 9), .8, .8, leg)
    im = c.render()
    if not hide:
        for s in (-3, 2):
            im.put(bx + s, y - 2, '#f8f8f8'); im.put(bx + s + (0 if s > 0 else 0), y - 1, INK)
    # the crack in the bell; hidden it is the very one of `cob_bell` (props_more.py), which changes into this pose. `crack`: it has run on to the other side
    if hide: marks = [(10, 7), (10, 8), (11, 9), (11, 10), (10, 11), (11, 12), (12, 13), (12, 14)]
    else: marks = [(bx + dx, y + dy) for dx, dy in ((0, -6), (0, -5), (1, -4), (0, -3)) + (((-1, -4), (-2, -3), (2, -3)) if crack else ())]
    for px, py in marks: im.put(px, py, INK)
    return im


def cob():
    sheet('cob', {'idle': (2, [cob_frame(), cob_frame(up=.6)]), 'walk': (10, [cob_frame(i * 1.6, up=(i % 2) * .7) for i in range(4)]),
                  'pinch': (8, [cob_frame(claw=1), cob_frame()]), 'hide': (0, [cob_frame(hide=True)]),
                  'talk': (6, [cob_frame(claw=.6), cob_frame(claw=0, up=1)]), 'crack': (2, [cob_frame(crack=True), cob_frame(crack=True, up=.6)])})


def monkey(v='d', walk=None, L=None, R=None, up=0, lean=0, tilt=0, mouth=0, eyes=1, bath=None, snow=None, coin=None, breath=0):
    """A snow monkey, 32x32, feet at y 28. Sits and stands on two legs, walks on four. v: d u r. walk: phase of the step, or None. L, R: its hands
    measured from the middle of the chest. eyes: 0 shut, 1 open, 2 cross. mouth: 0 shut, 1 open. bath: phase of the water it sits in up to the chest.
    snow, coin: a snowball or a coin in the right hand."""
    c = Clay(32, 32)
    fu = ramp('#887c74', 5); fa = ramp('#d04c40', 3); pw = ramp('#705848', 3)
    X = 16 + lean; s = math.sin
    side = 1 if v == 'r' else 0; back = v == 'u'
    if walk is not None:                                          # on all fours
        a = s(walk); b = -a; h = abs(math.cos(walk)) * .8
        if side:
            for x, k, z in ((-6, a, -4), (6, b, -4), (-5, b, 4), (5, a, 4)):
                lift = max(0, math.cos(walk + (0 if k == a else math.pi))) * 1.6
                c.group().limb((X + x, 20 - h, z), (X + x + k * 3.2, 26 - lift, z), 2.4, 1.6, fu, bias=-.1 if z < 0 else 0); c.ball(X + x + k * 3.2 + .8, 26.6 - lift, z + 1, 1.9, 1.3, 1.5, pw)
            c.group().ball(X - 1, 18.5 - h, 0, 8.5, 5.6, 5, fu); c.ball(X - 9, 16 - h, 0, 1.8, 1.6, 1.6, fu)
            hx, hy, hz = X + 7, 13.5 - h, 5
        else:
            for x, k in ((-4.2, a), (4.2, b)):
                c.group().limb((X + x, 20, -4), (X + x * 1.1, 24.5 - max(0, -k) * 1.6, -4), 2.6, 2, fu, bias=-.15)
                f = max(0, k) * 1.8
                c.group().limb((X + x * 1.25, 18 - h, 5), (X + x * 1.35, 26 - f, 8), 2.3, 1.7, fu); c.ball(X + x * 1.35, 26.8 - f, 9, 2, 1.4, 1.5, pw)
            c.group().ball(X, 18.5 - h, 0, 7, 6.4, 6, fu)
            if back: c.group().ball(X, 21 - h, 7, 2.4, 1.8, 2, fa); c.group().ball(X, 17.6 - h, 8, 1.6, 2, 1.8, fu)
            hx, hy, hz = X, (12 if back else 14.5) - h, (-3 if back else 9)
    else:
        y = -up
        if bath is None:
            for x in (-1, 1):
                if side: c.group().limb((X - 1 + x, 22 + y, x * 4), (X + 2.5 + x, 25.5 + y, x * 4 + 1), 3, 2.4, fu); c.ball(X + 4 + x, 26.6 + y, x * 4 + 2, 2.4, 1.4, 1.8, pw)
                else: c.group().limb((X + x * 4, 22 + y, 3), (X + x * 5.2, 25 + y, 5), 3, 2.6, fu); c.ball(X + x * 5.2, 26.6 + y, 7 if not back else 1, 2.4, 1.5, 2, pw)
        c.group().ball(X - side, 20.5 + y, 0, 6.6 + breath * .3, 6.6, 6, fu)
        if not back and not side: c.ball(X, 21.5 + y, 4, 4, 4.6, 3, fu, bias=.28)
        hx, hy, hz = X + side * 1.5 + tilt, 11.5 + y - breath * .4, 3
        L = L or ((-4.6, 5.4) if not side else (4, 6)); R = R or ((4.6, 5.4) if not side else (6, 5))
        for k, (h, z) in enumerate(((L, -5 if side else 6), (R, 7 if side else 6))):
            sx = X + ((-5.6, 5.6)[k] if not side else 0); z = -6 if back else z
            tx, ty = X + h[0], 18 + y + h[1]
            c.group().limb((sx, 17 + y, z - 3), ((sx + tx) / 2 + ((-1.6, 1.6)[k] if not side else 0), (17 + y + ty) / 2 + 1, z), 2.4, 2, fu); c.limb(((sx + tx) / 2 + ((-1.6, 1.6)[k] if not side else 0), (17 + y + ty) / 2 + 1, z), (tx, ty, z + 2), 2, 1.6, fu)
            c.ball(tx, ty, z + 3, 1.9, 1.8, 1.8, pw)
            if k and snow: c.group().ball(tx, ty - 3, z + 5, 3.2, 3.2, 3, ramp('#d8e8f0', 3))
            if k and coin: c.group().ball(tx, ty - 3, z + 5, 2.2, 2.4, 1, ramp('#e8b838', 3))
    # head: a thick ruff, small ears, a bare red face
    for x in ((-1, 1) if not side else (-1,)): c.group().ball(hx + (x * 6 if not side else -1), hy - .5, hz + (0 if not side else 6), 1.7, 1.9, 1.4, fa if not back else fu, bias=.2)
    c.group().ball(hx, hy, hz, 6.2, 5.8, 5.4, fu)
    for x in ((-1, 1) if not side else (-.5,)): c.ball(hx + x * 4.2, hy + 2.6, hz + 1, 2.8, 2.8, 3, fu, bias=.12)
    if not back:
        fx = hx + side * 3.6
        c.group().ball(fx, hy + .9, hz + 5, 4.2 - side * .6, 4, 2.4, fa, bias=.22); c.ball(fx + side * 1.4, hy + 2.7, hz + 6.4, 2.4, 1.7, 2, fa, bias=.4)
    im = c.render()
    if not back:
        fx, fy = int(hx + side * 4), int(hy)
        for x in ((-2, 2) if not side else (1,)):
            if eyes: im.put(fx + x, fy, INK); im.put(fx + x, fy + 1, INK)
            else: im.put(fx + x, fy + 1, INK); im.put(fx + x + (-1 if x < 0 else 1) * (0 if side else 1), fy + 1, INK)
            if eyes == 2: im.put(fx + x + (1 if x < 0 else -1), fy - 1, INK); im.put(fx + x, fy - 1, INK)
        for x in (range(-1, 2) if not side else range(1, 3)):
            im.put(fx + x, fy + 3, INK)
            if mouth: im.put(fx + x, fy + 4, INK)
    if bath is not None:                                          # everything under the water line goes; rings and steam round it
        im.a[23:] = 0
        for r, col in ((10, '#58a0b8'), (8, '#d8e8f0')):
            for k in range(60):
                an = k * math.tau / 60; x, y = X + math.cos(an) * (r + s(bath)), 23 + s(an) * (r + s(bath)) * .3
                if (s(an) > -.1 or r == 10) and (k + int(bath * 2)) % 9 > 1 and not im.a[int(round(y)), int(round(x)), 3]: im.put(int(round(x)), int(round(y)), col)
    return im


def snow_monkey():
    T = [i * math.tau / 4 for i in range(4)]; A = {}
    for v in 'dur':
        A['idle_' + v] = (3, [monkey(v), monkey(v, breath=1), monkey(v, breath=1), monkey(v, eyes=0)])
        A['walk_' + v] = (8, [monkey(v, walk=t) for t in T])
    A['ask'] = (3, [monkey(R=(9, 0), lean=-1, mouth=1), monkey(R=(10, -1), lean=-1, tilt=1)])
    A['take'] = (0, [monkey(R=(2, 2), coin=1, eyes=0), monkey(L=(-6, -5), R=(6, -7), up=3, coin=1, mouth=1)])
    A['cheer'] = (7, [monkey(L=(-6, 0), R=(6, 0), mouth=1), monkey(L=(-7, -7), R=(7, -7), up=3, mouth=1)])
    A['cross'] = (7, [monkey(L=(-7, 2), R=(7, 2), eyes=2, mouth=1), monkey(L=(-7, -2), R=(7, -2), up=2, eyes=2, mouth=1)])
    A['throw'] = (0, [monkey(R=(7, -6), snow=1, eyes=2, lean=-1), monkey(R=(2, 4), eyes=2, lean=1, mouth=1)])
    A['hurt'] = (0, [monkey(L=(-7, -4), R=(7, -4), eyes=0, mouth=1, up=2, tilt=-1)])
    A['bathe'] = (3, [monkey(bath=t, eyes=0, L=(-5, 4), R=(5, 4)) for t in T])
    sheet('snow_monkey', A, 16, 28)


RACERS = {'nip': (32, 32, 16, 27), 'thunder': (56, 32, 28, 27), 'widow': (40, 40, 20, 35)}


def racer(kind, step=None, claw=(0, 0), up=0, eyes=1, low=0, tilt=0):
    """The three crabs Cob races on the Strand, seen from the front; crabs run sideways, so one set of pictures serves every direction.
    nip: small and upright, with a monocle and white whiskers. thunder: wide and flat, barnacles on his back. widow: a dark hermit crab that lives
    in the race's cup. step: phase of the run. claw: how far each claw is raised, 0..1. eyes: 0 shut, 1 open. low: sunk down, 0..1."""
    W, H, X, Y = RACERS[kind]; c = Clay(W, H); s = math.sin
    rx, ry, col, leg, cl = {'nip': (6.5, 4.6, '#c83c38', '#d86848', '#d8483c'), 'thunder': (16, 6.4, '#4878a0', '#6890b0', '#3c6890'), 'widow': (7, 4.6, '#583868', '#785088', '#483058')}[kind]
    sh, lg, cw = ramp(col, 5), ramp(leg, 3), ramp(cl, 4)
    hop = abs(s(step)) * 1.2 if step is not None else 0
    y = Y - (9.5 if kind == 'nip' else 8.5) - up - hop + low * 3.5; n = 4 if kind == 'thunder' else 3
    for q in (-1, 1):
        for i in range(n):
            a = s(step + i * 2.1 + q) if step is not None else 0; lift = max(0, math.cos(step + i * 2.1 + q)) * 2 if step is not None else 0
            x0 = X + q * rx * (.45 + i * .16); x1 = X + q * (rx * .72 + 2.5 + i * (2.2 if n == 3 else 2.6)) + a * 1.6
            c.group().limb((x0, y + 1, -i), ((x0 + x1) / 2 + q * 1.5, y - .5 + low * 2, 1 - i), 1.4, 1.2, lg); c.limb(((x0 + x1) / 2 + q * 1.5, y - .5 + low * 2, 1 - i), (x1, Y - .8 - lift - up, 1 - i), 1.2, .7, lg)
    if kind == 'widow':                                           # the cup lies on its foot behind her, its mouth is her door
        gd = ramp('#d8a838', 5); t = tilt * 2
        c.group().cone(X + t, y - 19, y - 17, 5.5, 5, -6, gd); c.cone(X + t, y - 17, y - 13, 1.8, 2.4, -6, gd); c.cone(X + t, y - 13, y + 1, 5.5, 10, -6, gd, curve=.2)
        c.group().cone(X + t * .5, y - .5, y + 2, 10.8, 10.8, -5, gd)
        for q in (-1, 1): c.group().limb((X + t + q * 8, y - 10, -5), (X + t + q * 12.5, y - 8, -5), 1.2, 1.2, gd); c.limb((X + t + q * 12.5, y - 8, -5), (X + t + q * 10, y - 3, -5), 1.2, 1.2, gd)
    c.group().ball(X, y, 2 if kind != 'widow' else 5, rx, ry, 5, sh, rot=tilt * .12)
    if kind == 'thunder':
        for x, r in ((-9, 2.4), (-3, 1.8), (6, 2.6), (11, 1.7)): c.group().cone(X + x, y - 6.4 + abs(x) * .16, y - 3.6 + abs(x) * .16, r * .5, r, 6, ramp('#c8c8b8', 3))
    big = {'nip': 2.4, 'thunder': 4.2, 'widow': 3}[kind]
    for q, k in zip((-1, 1), claw):
        ex, ey = X + q * (rx + big * .7), y - 1 - k * 5; hx, hy = X + q * (rx + big * (.7 - k * .3)), y - 1 - k * 9 + (1 - k) * 2.5
        c.group().limb((X + q * rx * .8, y + 1, 5), (ex, ey + 1, 7), 1.5, 1.5, lg)
        c.group().ball(hx, hy, 10, big, big * .82, 3, cw); c.ball(hx - q * big * .5, hy - big * .8, 10, big * .42, big * .7, 2, cw, rot=q * .5); c.ball(hx + q * big * .5, hy - big * .8, 10, big * .4, big * .8, 2, cw, rot=-q * .3)
    ew = {'nip': 2.6, 'thunder': 3.6, 'widow': 2.8}[kind]; eh = 4.6 if kind != 'thunder' else 3
    for q in (-1, 1): c.group().limb((X + q * ew, y - ry + 2, 8), (X + q * ew, y - ry - eh + 2.6 + low * 2, 9), .9, 1.1, lg)
    im = c.render(); e = int(round(y - ry - eh + 2 + low * 2)); m = int(round(y))
    for q in (-1, 1):
        x = int(round(X + q * ew)) - (q > 0)
        for i in (0, 1):
            for j in (0, 1): im.put(x + i, e + j, '#f8f0d8' if eyes else INK)
        if eyes: im.put(x + (q < 0), e + 1, INK)
        if kind == 'widow': im.put(x + (q < 0) * 1, e - 1, INK); im.put(x + (q > 0), e - 1, INK)
    if kind == 'nip':
        for q in (-1, 1):
            for i, j in ((1, 1), (2, 1), (3, 2), (4, 1)): im.put(X + q * i - (q > 0), m + j, '#f8f0d8')
        for i, j in ((2, -1), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2)): im.put(X + int(ew) + i - 1, e + j, '#d8a838')
        for j in range(3, 7): im.put(X + int(ew) + 1 + (j > 4), e + j, '#d8a838')
    else:
        for i in range(-2, 2): im.put(X + i, m + 2 + (i in (-2, 1)) * (1 if kind == 'thunder' else -1), INK)
    return im


def race_crabs():
    T = [i * math.tau / 4 for i in range(4)]
    for k, (w, h, x, y) in RACERS.items():
        sheet('crab_' + k, {
            'idle': (3, [racer(k), racer(k, up=.6), racer(k, up=.6, claw=(.15, 0)), racer(k, eyes=0)]),
            'ready': (0, [racer(k, low=.6, claw=(.3, .3))]),
            'run': (12, [racer(k, step=t, claw=(.25, .25), tilt=math.sin(t)) for t in T]),
            'bump': (0, [racer(k, eyes=0, claw=(.8, .8), tilt=1, up=1)]),
            'win': (6, [racer(k, claw=(1, .4), up=1), racer(k, claw=(.4, 1), up=0)]),
            'lose': (0, [racer(k, eyes=0, low=1)])}, x, y)


VERGER = dict(robe=True, coat='#585070', trim='#a08848', hat='hood', hatc='#403858', skin='#282040', hs='bald', eyes='#f8d048', size=1.05, boots='#282038')
PEOPLE = {
    'osk': dict(hs='bald', beard='#d8d0c8', coat='#48688c', apron='#a88058', skin='tan', wide=1.12),
    'maud': dict(hs='bun', hair='#909098', coat='#385878', trim='#c8b078', hat='cap', hatc='#283850', skin='brown'),
    'vane': dict(hs='long', hair='#d8d8e8', coat='#302848', trim='#c0a048', cape='#483068', robe=True, skin='pale', size=1.18, eyes='#582038'),
    'tamsin': dict(hs='braid', hair='#a05028', coat='#588040', hat='hood', hatc='#486830', boots='#584028'),
    'wren': dict(hs='spiky', hair='#a05028', coat='#90a848', size=.82),
    'aldous': dict(robe=True, coat='#786050', hs='bald', skin='tan', beard='#a09890', trim='#584030'),
    'hesper': dict(hs='curly', hair='#c87830', coat='#4890a8', hat='band', hatc='#e8c040', skin='brown', trim='#f0e8d0'),
    'marl': dict(hs='bun', hair='#282030', coat='#883028', apron='#584838', skin='dark', wide=1.18),
    'ione': dict(hat='knit', hatc='#c04858', coat='#7090b8', glasses=True, hs='long', hair='#282838'),
    'pim': dict(hs='spiky', hair='#e0b048', coat='#50a068', size=.82),
    'dorrit': dict(hat='wide', hatc='#c8a860', hs='bob', hair='#704028', coat='#b86888', apron='#f0e8d8', wide=1.1),
    'wick': dict(hat='top', hatc='#403850', beard='#a8a0a8', hair='#a8a0a8', coat='#604878', trim='#e0b048'),
    'fisher1': dict(hat='wide', hatc='#d0b870', beard='#785038', hair='#785038', coat='#e0b838', skin='tan'),
    'fisher2': dict(hs='bob', hair='#c0a068', coat='#6090a0', hat='knit', hatc='#406080'),
    'sailor': dict(hs='bald', hat='cap', hatc='#e8e8e8', beard='#c06830', coat='#385088', skin='fair', trim='#e8e8e8'),
    'granny': dict(hs='bun', hair='#e0e0e0', coat='#805878', size=.92, apron='#d8c8b0', glasses=True),
    'verger_mum': dict(hs='bun', hair='#d8d4dc', coat='#a05868', size=.92, wide=1.06, trim='#5868b0', hat='best', hatc='#e0c070', glasses=True, boots='#483040'),
    'gramps': dict(hs='bald', beard='#f0f0f0', coat='#706850', size=.94, skin='fair'),
    'girl': dict(hs='braid', hair='#382830', coat='#e0a0a0', size=.8, skin='brown'),
    'boy': dict(hs='bob', hair='#603828', coat='#7088c0', size=.8, skin='tan'),
    'farmer': dict(hat='wide', hatc='#b89850', hs='bob', hair='#483020', coat='#a07848', skin='tan', legs='#405878'),
    'farmwife': dict(hs='bun', hair='#b05828', coat='#689058', apron='#f0e8d8', robe=True),
    'woodsman': dict(hs='spiky', hair='#583828', beard='#583828', coat='#a04030', legs='#404838', wide=1.12, sit=8.4),
    'kiteboy': dict(hs='curly', hair='#302028', coat='#e8a838', skin='dark', size=.85, scarf='#4890c8'),
    'kitegirl': dict(hs='bob', hair='#d08038', coat='#58a8b8', size=.85, scarf='#e05858'),
    'miller': dict(hat='cap', hatc='#f0e8d8', beard='#d8a860', coat='#c8b898', wide=1.15),
    'smith1': dict(hs='bald', coat='#604038', apron='#a07850', skin='dark', beard='#282028', wide=1.2),
    'smith2': dict(hs='bob', hair='#c04830', coat='#706878', apron='#604838', hat='band', hatc='#e0d0b0', wide=1.05),
    'merchant': dict(hat='band', hatc='#8048a0', hs='long', hair='#382838', coat='#38805c', trim='#e8c050', robe=True, skin='brown'),
    'monk': dict(robe=True, coat='#605850', hat='hood', hatc='#504840', hs='bald'),
    'watcher': dict(hat='hood', hatc='#d8e0f0', coat='#8898c0', trim='#f0f0f8', hs='bob', hair='#805838', legs='#606888'),
    'watcher2': dict(hat='knit', hatc='#487898', coat='#a0a8b8', hs='spiky', hair='#d8d0c0', beard='#d8d0c0'),
    'bard': dict(hs='long', hair='#d8a048', coat='#985878', trim='#f0d070', hat='cap', hatc='#985878'),
    'pernel': dict(hs='bob', hair='#403878', coat='#e0e0f0', trim='#a0b8d8', scarf='#f0e0b8', size=.8, skin='pale'),
    'crake': dict(hs='bob', hair='#b0a490', coat='#74749a', trim='#d0a040', cape='#48405c', robe=True, hat='square', hatc='#585074', skin='#e0c0a8', glasses=True, size=1.14, wide=.92, boots='#383048'),
    'tailor': dict(hs='curly', hair='#8c8490', coat='#8c3c68', scarf='#f0d050', skin='brown', legs='#403850', wide=.94, trim='#e0c8d0'),
    'arena_master': dict(hs='curly', hair='#a85828', beard='#a85828', hat='band', hatc='#f0c840', coat='#c03828', trim='#e8b840', cape='#385878', skin='tan', wide=1.22, size=1.1, legs='#383048'),
    'bath_keeper': dict(hs='bald', hat='towel', hatc='#e8f0f0', coat='#50a8a0', trim='#e8f0f0', robe=True, skin='fair', wide=1.12, hair='#805038'),
    'pim_older': dict(hs='spiky', hair='#d0a040', coat='#506890', scarf='#58a868', size=.96, trim='#c8b078', sword='#b88850', legs='#585060'),
    'verger': VERGER,
    'chanter': dict(VERGER, coat='#704858', hatc='#583048', trim='#d0c0a0'),
    'captain': dict(VERGER, coat='#383050', trim='#d8a840', cape='#803048', size=1.15, wide=1.1),
}


def sheep(v='r', step=0, sq=0, head=0, burr=0, shake=0, blink=False, mouth=0, lie=0):
    """v d/u/r; step -1..1; head 0 up .. 1 in the grass; burr number of burrs in the wool; shake sideways twist; lie asleep"""
    c = Clay(36, 32); wl = ramp('#f0e8d8', 5, dark=.6, light=1.06); fc = ramp('#584858', 4, light=1.3); bg = ramp('#70803c', 4)
    cx, gy = 18, 30.4
    top = gy - 11 + sq + lie * 2.6 - abs(step) * .7; x0 = cx + shake
    side = v == 'r'
    if not lie:
        for i, (lx, lz) in enumerate(((-6, 3), (5, 3), (-4, -8), (7, -8)) if side else ((-4.4, 4), (4.4, 4))):
            k = step * (1 if i in (0, 3) else -1)
            if side: a, b = (cx + lx, top + 4, lz), (cx + lx + k * 2.4, gy - 1.2 - max(0, -k) * 1.2, lz)
            else: a, b = (cx + lx, top + 4, lz), (cx + lx, gy - 1.2 - max(0, k) * 1.8, lz)
            c.group().limb(a, b, 1.5, 1.5, fc)
    rx, ry = (11, 7.4) if side else (8.6, 8)
    c.group().ball(x0, top, 0, rx - 1, ry - 1, 7, wl)               # wool: one body with curls on its rim
    n = 11
    for i in range(n):
        a = math.tau * i / n + .3
        c.ball(x0 + math.cos(a) * (rx - 2.2), top + math.sin(a) * (ry - 2), 3, 3.3, 3.0, 3, wl)
    for dx, dy in (((-4, -2), (1, -3), (5, 0), (-1, 2)) if side else ((-3, -2), (3, -2), (0, 1.6))):
        c.ball(x0 + dx, top + dy, 6, 3, 2.6, 3, wl)
    if side: c.group().ball(x0 - rx - .2, top - 1, 1, 2.1, 2.6, 2, wl)
    if v == 'u': c.group().ball(x0, top + 2.2, 12, 2.1, 3, 2, wl)
    hd = head * 8 + lie * 1.5
    if side: hx, hy = cx + 11.4 - head * .4 - shake * .6, top - 4 + hd
    else: hx, hy = cx - shake, top - (3 if v == 'd' else 7) + (hd * .8 if v == 'd' else hd * .3)
    z = 14 if v != 'u' else -9
    for s in ((-1, 1) if not side else (-1,)):                      # ears
        e = (hx + s * 3.2, hy - 1.4, z - 2)
        c.group().limb(e, (e[0] + s * (3.2 if not side else 2.4), e[1] + 1.6, z - 2), 1.5, 1.0, fc)
    if v != 'u':
        c.group().ball(hx + (.8 if side else 0), hy + .8, z, 3.9 if side else 3.7, 4.4 if not side else 3.7, 4, fc)
    else: c.group().ball(hx, hy + .6, z, 3.7, 4, 4, fc)
    c.group().ball(hx - (.8 if side else 0), hy - 3.2, z + 1, 3.5, 2.4, 3, wl)   # woolly fringe
    spots = [(-6, -4), (3, -6), (-1, 0), (6, 1), (-8, 2), (1, 5)] if side else [(-5, -4), (4, -6), (5, 2), (-6, 3), (0, 5), (-1, -7)]
    for x, y in spots[:burr]:
        burrball(c, x0 + x, top + y, 17, 2.7)
    im = c.render()
    if v == 'd':
        for s in (-2, 1):
            x, y = int(round(hx)) + s, int(round(hy))
            if blink or lie: im.put(x, y + 1, '#c8b8b0')
            else: im.put(x, y, '#f8f0d8'); im.put(x, y + 1, '#f8f0d8')
        im.rect(int(round(hx)) - 1, int(round(hy)) + 4, 2, 1 + mouth, '#e8a0a0')
    elif side:
        x, y = int(round(hx)) + 1, int(round(hy))
        if blink or lie: im.put(x, y + 1, '#c8b8b0')
        else: im.put(x, y, '#f8f0d8'); im.put(x, y + 1, '#f8f0d8')
        if mouth: im.rect(x + 1, y + 3, 2, 1, '#e8a0a0')
    return im


def burrball(c, x, y, z, r, turn=0.):
    g = ramp('#788a38', 4, dark=.55)
    c.group()
    for i in range(7):
        a = turn + math.tau * i / 7
        c.limb((x, y, z), (x + math.cos(a) * r * 1.65, y + math.sin(a) * r * 1.65, z), 1.1, .5, g)
    c.ball(x, y, z + 1, r, r, r, g)


def flock():
    A = {}
    for v in 'dur':
        A['idle_' + v] = (1.4, [sheep(v), sheep(v, sq=.6)])
        A['walk_' + v] = (6, [sheep(v, s) for s in (0, 1, 0, -1)])
        A['burr_' + v] = (3, [sheep(v, burr=6, sq=.4), sheep(v, burr=6, shake=.8), sheep(v, burr=6, sq=.4), sheep(v, burr=6, shake=-.8)])
    for v in 'dr':
        A['graze_' + v] = (2, [sheep(v, head=1), sheep(v, head=.88, mouth=1)])
        A['bleat_' + v] = (4, [sheep(v, sq=.4), sheep(v, sq=-.6, mouth=1), sheep(v, sq=-.6, mouth=1), sheep(v)])
        A['shake_' + v] = (12, [sheep(v, burr=5, shake=1.6), sheep(v, burr=3, shake=-1.8), sheep(v, burr=1, shake=1.6), sheep(v, shake=-1.2), sheep(v, sq=.8)])
    A['blink'] = (1, [sheep('d', blink=True)])
    A['sleep'] = (1, [sheep('r', lie=1, head=.25), sheep('r', lie=1, head=.3, sq=.6)])
    sheet('sheep', A)
    fr = []
    for i, (h, r) in enumerate(((0, 1.), (0, 1.), (2, .94), (2, 1.04))):
        c = Clay(14, 16); burrball(c, 7, 9 - h, 0, 3 * r, turn=i * .45); im = c.render()
        for s in (-2, 1): im.put(7 + s, 8 - h, "#f8d848"); im.put(7 + s, 9 - h, INK)
        fr.append(im)
    sheet('burr', {'idle': (3, fr[:2]), 'jump': (0, fr[2:]), 'roll': (10, fr)})


ROOM = (72, 64, 36, 48)             # fight sheets of the Vergers: feet at 36, 48


def staffer(L, v, grip, ang, n=22, short=1., step=0, hold='rl', arc=None, z=9, loose=None, **k):
    """a Verger with the snuffer staff. grip: main hand from the middle of the chest; ang: way the staff points (0 right, 90 up); n: length
    in front of the hand; short: foreshortening; hold: hands on the staff; arc: (from, to) angles of the swing; loose: (x, y) from the feet
    when the staff has been dropped"""
    S, wd = L['size'], L['wide']
    cx, foot = ROOM[2], ROOM[3] - 1.6
    lean, sq, dy = k.get('lean', 0), k.get('sq', 0), k.get('dy', 0)
    chx, chy = cx + lean * .6, foot - 11.6 * S - abs(step) * .9 + dy + sq + 1
    a = math.radians(ang)
    ux, uy = math.cos(a) * short, -math.sin(a) * short
    gx, gy = (cx + loose[0], foot + loose[1]) if loose else (chx + grip[0], chy + grip[1])
    arm = dict(k.pop('arm', {}))
    for i, h in enumerate(hold):
        s = {'r': 1, 'l': -1}[h]
        sx = chx + ((0 if s > 0 else .5) if v == 'r' else s * 4 * wd)
        q = -5 * i
        arm[h] = (gx + ux * q - sx, gy + uy * q - chy, z)
    pole, cap = ramp('#6a4a3a', 4), ramp(L['trim'], 4)

    def gear(c):
        P = lambda t: (gx + ux * t, gy + uy * t, z - .5)
        c.group().limb(P(-9), P(n - 5), .85, .85, pole)
        c.group().limb(P(n - 6), P(n - .5), .9, 2.7, cap)
        c.limb(P(n - 6.4), P(n - 6.4), 1.3, 1.3, cap)
    im = person(L, v, step, arm=arm, room=ROOM, gear=gear, **k)
    if arc:
        b0, b1 = arc
        pts = lambda r0, r1: [(gx + math.cos(math.radians(t)) * r * short, gy - math.sin(math.radians(t)) * r * short)
                              for t, r in ((b0 + (b1 - b0) * i / 14, r0 + (r1 - r0) * i / 14) for i in range(15))]
        sw = Canvas(im.w, im.h).poly(pts(n - 1, n + 1) + pts(n - 1, n - 7)[::-1], L['trim'])
        sw.poly(pts(n, n + 1) + pts(n, n - 3)[::-1], '#f0e8d0')
        if v == 'u':
            sw.blit(im, 0, 0); im = sw
        else:
            im.blit(sw, 0, 0)
    return im


def fighter(name, **o):
    L = look(**o)
    n = 22 if L['size'] < 1.1 else 25
    A = {}
    T = lambda *a, **k: staffer(L, *a, n=k.pop('n', n), **k)
    carry = {'d': ((-6.5, 5), 'l', 9), 'u': ((6.5, 5), 'r', -9), 'r': ((3.5, 5), 'r', 9)}
    for v, (g, h, z) in carry.items():
        A['idle_' + v] = (1.4, [T(v, g, 90, n=n - 5, hold=h, z=z), T(v, g, 90, n=n - 5, hold=h, z=z, sq=.5)])
        A['walk_' + v] = (7, [T(v, (g[0], g[1] - abs(s) * .5), 90 - s * 4, n=n - 5, hold=h, z=z, step=s, cape_sway=q)
                              for s, q in ((0, 0), (1, .8), (0, 0), (-1, -.8))])
    A['attack_r'] = (10, [T('r', (0, -2), 112, lean=-1), T('r', (-2, -4), 138, lean=-2, dy=-.5), T('r', (6, 1), 8, lean=3, sq=.6, arc=(118, 14)),
                          T('r', (6, 4), -20, lean=3, sq=1), T('r', (4, 3), 35, lean=1)])
    A['attack_d'] = (10, [T('d', (1, -2), 80, z=8), T('d', (2, -5), 62, dy=-.5, z=8, short=.85), T('d', (0, 5), -90, sq=1, short=.78, arc=(35, -84)),
                          T('d', (-1, 6), -104, sq=1.5, short=.72), T('d', (-3, 4), 130, short=.8)])
    A['attack_u'] = (10, [T('u', (3, 2), 30, z=-6), T('u', (4, 3), -5, z=-6, sq=.6), T('u', (0, -5), 92, z=-9, dy=-1, short=.9, arc=(-15, 84)),
                          T('u', (-1, -4), 106, z=-9, short=.85), T('u', (3, 1), 60, z=-6)])
    for v, (g, h, z) in carry.items():
        s = -1 if v == 'r' else 0
        o2 = {'l': 'r', 'r': 'l'}[h]
        fling = {o2: ((-5 if v == 'r' else 5 if o2 == 'r' else -5), -2, 2)}
        A['hurt_' + v] = (12, [T(v, (g[0] * 1.3, g[1] - 5), 70 if g[0] > 0 else 110, n=n - 5, hold=h, z=z, lean=2 * s, head_dx=s, sq=1.6, blink=True, arm=fling),
                               T(v, g, 80 if g[0] > 0 else 100, n=n - 5, hold=h, z=z, lean=s, sq=.4, blink=True)])
    up = {'r': (5, -4, 3), 'l': (-5, -4, 3)}
    low = {'r': (0, 5.5, 5), 'l': (0, 5.5, 5)}
    knee = {'r': (-1.5, 4, 8), 'l': (1.5, 4, 8)}
    A['die'] = (8, [T('d', (0, 0), 120, hold='', loose=(-9, -14), n=n - 5, arm=up, dy=-1, blink=True),
                    T('d', (0, 0), 150, hold='', loose=(-9, -7), n=n - 5, arm=up, sq=1.5, blink=True),
                    T('d', (0, 0), 172, hold='', loose=(-5, 1), n=n - 5, arm=low, sq=4, blink=True),
                    T('d', (0, 0), 184, hold='', loose=(-4, 4), n=n - 5, arm=low, sq=5, head_dy=.6, blink=True),
                    T('d', (0, 0), 180, hold='', loose=(-4, 5), n=n - 5, arm=knee, sq=5.4, head_dy=2, blink=True)])
    sheet(name, A, ROOM[2], ROOM[3])


def fighters():
    fighter('verger_fight', **PEOPLE['verger'])
    fighter('captain_fight', **PEOPLE['captain'])


def build():
    hero('nell', NELL)
    hero('yesternell', YESTER)
    hero('shade', SHADE)
    cob()
    snow_monkey()
    race_crabs()
    flock()
    for k, v in PEOPLE.items():
        npc(k, **v)
    fighters()
    # Vane gets a few of his own
    L = look(**PEOPLE['vane'])
    a = SPRITES['vane']
    fr = {}
    for v in 'dur':
        fr['idle_' + v] = (1.4, [person(L, v), person(L, v, sq=.5)]); fr['walk_' + v] = (6, walk(L, v))
        fr['cast_' + v] = (4, [person(L, v, arm={'r': (5, -5, 4), 'l': (-5, -5, 4)}, cape_sway=1), person(L, v, arm={'r': (6, -6, 4), 'l': (-6, -6, 4)}, cape_sway=-1)])
    fr['take'] = (0, [person(L, 'd', arm={'r': (0, -2, 8)})])
    fr['kneel'] = (1.4, [person(L, 'd', sq=4), person(L, 'd', sq=4.6, blink=True)])
    fr['up'] = fr['cast_d']; fr['blink'] = (1, [person(L, 'd', blink=True)])
    fr['smite'] = (0, [person(L, 'd', arm={'r': (3, -7, 4), 'l': (-3, -7, 4)}, cape_sway=2), person(L, 'd', arm={'r': (1, 6, 6), 'l': (-1, 6, 6)}, sq=1.5)])
    sheet('vane', fr)


if __name__ == '__main__':
    build(); save_meta()
