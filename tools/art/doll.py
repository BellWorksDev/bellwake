"""People. One rig, many looks. Frames are 24 x 32, feet at the bottom centre."""
import math
from pix import *

W, H = 24, 32
SKIN = {'fair': '#f0c098', 'tan': '#d89868', 'brown': '#a06840', 'dark': '#784830', 'pale': '#e8d0c0', 'grey': '#a8a8b0'}


def look(**k):
    d = dict(skin='fair', hair='#383058', hs='bob', coat='#b84830', trim=None, legs='#484058', boots='#604030', scarf=None,
             hat=None, hatc='#806040', beard=None, apron=None, robe=False, size=1.0, wide=1.0, eyes='#181028', cape=None,
             glasses=False, hair2=None)
    d.update(k)
    return d


def person(L, view='d', step=0, arm=None, lean=0, dy=0, sq=0, blink=False, extra=None, cape_sway=0, look_up=False, head_dx=0):
    """view d/u/r. step -1..1 walk phase. arm: None or dict(r=(dx,dy,dz), l=(dx,dy,dz)) hand offsets from the shoulder."""
    c = Clay(W, H)
    S = L['size']
    wd = L['wide']
    skin, coat = ramp(SKIN.get(L['skin'], L['skin']), 4, dark=.62, light=1.08, warm=0, cool=.03), ramp(L['coat'], 5, light=1.28)
    hair = ramp(L['hair'], 4, dark=.5)
    legs, boots = ramp(L['legs'], 4), ramp(L['boots'], 4)
    trim = ramp(L['trim'], 4) if L['trim'] else None
    cx = 12
    foot = 30.4
    bob = -abs(step) * 0.9 + dy
    hipy = foot - 5.0 * S
    shy = foot - (11.6 * S) + bob + sq          # shoulder line
    heady = shy - 4.6 + sq * .4
    hx = cx + lean + head_dx
    sgn = {'d': 1, 'u': -1, 'r': 0}[view]
    # legs
    if not L['robe']:
        for s in (-1, 1):
            if view == 'r':
                fx = cx + s * step * 3.2
                fz = -1 if s < 0 else 1
                lift = max(0, -s * step) * 0 + (1.2 if s * step < -0.3 else 0)
                c.group().limb((cx, hipy, fz), (fx, foot - 2.2 - lift, fz), 1.7 * wd, 1.6, legs)
                c.ball(fx + .8, foot - 1.2 - lift, fz + .5, 2.5, 1.6, 2, boots)
            else:
                k = s * step * sgn
                lift = max(0, k) * 1.9
                fx = cx + s * 2.3 * wd
                c.group().limb((fx, hipy, -1), (fx, foot - 2.2 - lift, -1), 1.8 * wd, 1.7, legs)
                c.ball(fx, foot - 1.2 - lift + max(0, -k) * .5, -.5, 2.1, 1.7, 2, boots)
    # cape behind / over
    if L['cape']:
        cp = ramp(L['cape'], 5)
        if view == 'u':
            c.group().cone(cx + lean * .5, shy - .5, foot - 1.5, 3.8 * wd, 6.0 * wd, 5, cp, skew=cape_sway)
        elif view == 'd':
            c.group().cone(cx + lean * .5, shy, foot - 2, 4.2 * wd, 6.4 * wd, -6, cp, skew=cape_sway)
        else:
            c.group().cone(cx - 1.5, shy, foot - 2, 3.0, 4.6, -1, cp, skew=-2 + cape_sway)
    # body
    bot = foot - (0.8 if L['robe'] else 3.6 * S)
    bw = (3.5 if view == 'r' else 4.1) * wd
    fl = (4.6 if view == 'r' else 5.4) * wd
    if L['robe']:
        fl += .4
    c.group().cone(cx + lean * .6, shy - .8, bot, bw * .82, fl, 0, coat, curve=.05, skew=-lean * .3 + (step * .5 if view != 'r' else 0))
    if trim:
        c.cone(cx + lean * .4, bot - 1.6, bot, fl * .95, fl * 1.02, .3, trim, skew=(step * .15 if view != 'r' else 0))
    if L['apron'] and view != 'u':
        ap = ramp(L['apron'], 4)
        ax = cx + (1.6 if view == 'r' else 0)
        c.slab([(ax - 2.6, shy + 3), (ax + 2.6, shy + 3), (ax + 3.4, bot - 1), (ax - 3.4, bot - 1)], 20, ap, n=(-.2, -.3, .8))
    # arms
    ar = 1.55
    for s in (-1, 1):
        nm = 'l' if s < 0 else 'r'
        if view == 'r':
            sx, sz = cx + lean * .6 + (0 if s > 0 else .5), (4 if s > 0 else -4)
            swing = -s * step * 2.6
            hand = (sx + swing + .4, shy + 6.0 - abs(step) * .5, sz)
        else:
            sx, sz = cx + lean * .6 + s * 4.0 * wd, 1.0
            swing = s * step * sgn * 1.6
            hand = (sx + s * .9, shy + 6.0 - swing * .55, 2 + swing)
        sh = (sx, shy + 1.0, sz)
        if arm and nm in arm:
            d = arm[nm]
            hand = (sx + d[0], shy + 1.0 + d[1], d[2])
        mid = tuple(sh[i] + (hand[i] - sh[i]) * .72 for i in range(3))
        c.group().limb(sh, mid, ar * (wd ** .5), ar * .95, coat)
        if trim:
            c.limb(mid, mid, ar * 1.05, None, trim)
        c.ball(hand[0], hand[1], hand[2] + .3, 1.35, 1.35, 1.35, skin)
    # scarf
    if L['scarf']:
        sc = ramp(L['scarf'], 4)
        c.group().ball(hx, shy - .1, 1.5, 4.2 if view != 'r' else 3.6, 1.9, 4, sc)
        t = cape_sway
        if view == 'u':
            c.limb((hx + 1.5, shy, 6), (hx + 3 + t, shy + 5.5 - abs(t), 6), 1.3, 1.6, sc)
        elif view == 'r':
            c.limb((hx - 2.5, shy, 3), (hx - 6.5 - abs(step), shy + 2.5 - t, 3), 1.3, 1.6, sc)
        else:
            c.limb((hx - 2.6, shy + .5, 5.5), (hx - 3.2 + t * .5, shy + 4.6, 5.5), 1.2, 1.4, sc)
    # head
    hr = 5.0
    c.group().ball(hx + (.5 if view == 'r' else 0), heady, 1, hr, 4.7, 4.6, skin, bias=.1, flat=2.6)
    hs = L['hs']
    y = heady
    if L['beard'] and view != 'u':
        bd = ramp(L['beard'], 4, dark=.6)
        bx = hx + (2.0 if view == 'r' else 0)
        c.ball(bx, y + 3.3, 3.4, 3.9 if view == 'd' else 3.0, 3.0, 3, bd)
    # hair
    if hs != 'bald':
        if view == 'd':
            c.group().ball(hx, y - 1.4, 1.2, 5.7, 4.6, 4.9, hair, clip=lambda X, Y: Y < y - .7 + np.abs(X - hx) * .3 + (X < hx) * .7)
            if hs in ('bob', 'long', 'braid', 'curly'):
                ln = {'bob': 3.4, 'long': 7, 'braid': 3, 'curly': 4}[hs]
                for s in (-1, 1):
                    c.limb((hx + s * 4.7, y - 1, 2), (hx + s * 4.9, y + ln, 1), 1.5 if hs != 'curly' else 2.2, 1.2 if hs != 'curly' else 2, hair)
        elif view == 'u':
            c.group().ball(hx, y - .5, 3, 5.7, 5.4, 4.9, hair)
            ln = {'bob': 3.2, 'long': 9, 'braid': 2, 'curly': 4}.get(hs, 0)
            if ln:
                c.cone(hx, y, y + ln, 5.4, 4.8, 3, hair)
            if hs == 'braid':
                c.limb((hx, y + 3, 8), (hx + cape_sway * .5, y + 10, 8), 1.7, 1.1, hair)
            if hs == 'bun':
                c.ball(hx, y - 4, 7, 2.6, 2.4, 2.4, hair)
        else:
            c.group().ball(hx - .8, y - 1.2, 1.4, 5.6, 4.8, 5, hair, clip=lambda X, Y: (X < hx - 1.0) | (Y < y - .7 - (X - hx) * .1))
            ln = {'bob': 3.4, 'long': 8, 'braid': 3, 'curly': 4}.get(hs, 0)
            if ln:
                c.limb((hx - 3.2, y, 2), (hx - 3.6, y + ln, 2), 2.6, 2.0, hair)
            if hs == 'bun':
                c.ball(hx - 5, y - 3, 2, 2.4, 2.4, 2.4, hair)
            if hs == 'braid':
                c.limb((hx - 4.4, y + 3, 5), (hx - 5.5 - abs(step), y + 9, 5), 1.7, 1.1, hair)
        if hs == 'spiky':
            for a in (-.9, -.35, .3, .8):
                c.limb((hx + math.sin(a) * 4, y - 3 - math.cos(a) * 1, 2), (hx + math.sin(a) * 6.6 - 1, y - 3.4 - math.cos(a) * 3.6, 2), 1.7, .5, hair)
    # hats
    hc = ramp(L['hatc'], 5)
    ht = L['hat']
    fx = 1.5 if view == 'r' else 0
    if ht == 'cap':
        c.group().ball(hx - .3, y - 2.6, 3, 5.9, 3.9, 5, hc, clip=lambda X, Y: Y < y - 1.4)
        if view != 'u':
            c.limb((hx - 3 + fx * 2.4, y - 1.6, 7), (hx + 3 + fx * 2.4, y - 1.6, 7), 1.1, 1.1, hc)
    elif ht == 'wide':
        c.group().ball(hx, y - 1.9, 6, 8.2, 2.1, 6, hc)
        c.ball(hx, y - 4, 7, 4.4, 3.6, 4, hc)
    elif ht == 'hood':
        c.group()
        if view == 'd':
            c.ball(hx, y - .4, 2, 6.4, 6.1, 5, hc, clip=lambda X, Y: ((X - hx) / 4.1) ** 2 + ((Y - y - 1.0) / 3.9) ** 2 > 1)
        elif view == 'u':
            c.ball(hx, y - .2, 5, 6.4, 6.2, 5, hc)
        else:
            c.ball(hx - .8, y - .4, 2, 6.2, 6.1, 5.6, hc, clip=lambda X, Y: ((X - hx - 3.6) / 3.2) ** 2 + ((Y - y - 1.0) / 3.9) ** 2 > 1)
    elif ht == 'top':
        c.group().ball(hx, y - 2.8, 6, 6.6, 1.7, 5, hc)
        c.cone(hx, y - 9.5, y - 2.8, 4.2, 4.0, 5, hc)
    elif ht == 'knit':
        c.group().ball(hx, y - 2.4, 3, 6.0, 4.6, 5.2, hc, clip=lambda X, Y: Y < y - .8)
        c.ball(hx, y - 7, 4, 1.7, 1.7, 2, ramp('#e8e0d0', 4))
    elif ht == 'band':
        c.group().limb((hx - 4.6, y - 2.2, 5.4), (hx + 4.6, y - 2.2, 5.4), 1.0, 1.0, hc)
    im = c.render(gain=.9)
    # face
    e = L['eyes']
    ex, ey = int(round(hx)), int(round(y + .6)) - (1 if look_up else 0)
    if view == 'd':
        for s in (-3, 2):
            if blink:
                im.put(ex + s, ey + 1, e)
            else:
                im.put(ex + s, ey, e); im.put(ex + s, ey + 1, e)
        im.put(ex - 4, ey + 2, mix(SKIN.get(L['skin'], L['skin']), '#d05048', .35)); im.put(ex + 3, ey + 2, mix(SKIN.get(L['skin'], L['skin']), '#d05048', .35))
        if L['glasses']:
            for s in (-4, 1):
                im.frame(ex + s, ey - 1, 3, 4, '#d8c878')
    elif view == 'r':
        if blink:
            im.put(ex + 3, ey + 1, e)
        else:
            im.put(ex + 3, ey, e); im.put(ex + 3, ey + 1, e)
        if L['glasses']:
            im.frame(ex + 2, ey - 1, 3, 4, '#d8c878')
    if extra:
        extra(im, view, ex, ey)
    return im


def walk(L, view, **k):
    return [person(L, view, s, cape_sway=q, **k) for s, q in ((0, 0), (1, .8), (0, 0), (-1, -.8))]


def npc(name, **k):
    L = look(**k)
    an = {}
    for v in 'dur':
        an['idle_' + v] = (1.4, [person(L, v), person(L, v, sq=.5)])
        an['walk_' + v] = (7, walk(L, v))
    an['blink'] = (1, [person(L, 'd', blink=True)])
    an['up'] = (1, [person(L, 'd', arm={'r': (2, -7, 3), 'l': (-2, -7, 3)}), person(L, 'd', dy=-1, arm={'r': (2, -7.5, 3), 'l': (-2, -7.5, 3)})])
    sheet(name, an)
