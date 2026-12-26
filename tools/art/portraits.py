"""Talking pictures, 48 x 48, for the dialogue box. Moods: n happy sad angry shock shut(eyes closed)."""
import math
from pix import *
from people import PEOPLE, NELL, YESTER
from doll import SKIN, look
W = H = 48
MOODS = ['n', 'happy', 'sad', 'angry', 'shock', 'shut']

def face(name, L, mood='n', talk=False):
    c = Clay(W, H)
    skin = ramp(SKIN.get(L['skin'], L['skin']), 4, dark=.66, light=1.06, warm=0, cool=.03)
    hair = ramp(L['hair'], 5, dark=.45, light=1.5)
    coat = ramp(L['coat'], 5, dark=.4, light=1.3)
    trim = ramp(L['trim'] or L['coat'], 4)
    wide = L['wide']; old = name in ('osk', 'aldous', 'wick', 'gramps', 'granny')
    kid = L['size'] < .95 or name in ('nell', 'yesternell', 'pernel')
    hy = 25 if kid else 22; rx = (12.2 if kid else 11.2) * (1.06 if wide > 1.05 else 1); ry = 12 if kid else 13.2
    if name == 'vane': rx, ry = 10.2, 14
    if name == 'crake': hy, rx, ry = 23.5, 9.6, 14.6
    cx = 24; hs, hat = L['hs'], L['hat']
    if name == 'crake': hs = 'bald'
    chin = hy + ry
    # hair behind
    c.group()
    if hs == 'long':
        c.ball(cx, hy + 3, -14, rx + 5, ry + 6, 8, hair); c.cone(cx, hy, 47, rx + 4.5, rx + 6, -14, hair, depth=.5)
    elif hs == 'bob':
        c.ball(cx, hy + 1, -12, rx + 4.4, ry + 3, 8, hair)
    elif hs == 'curly':
        for a in range(0, 360, 30):
            c.ball(cx + math.cos(math.radians(a)) * (rx + 2), hy - 1 + math.sin(math.radians(a)) * (ry + .5), -10, 5.2, r=hair)
    elif hs == 'braid':
        for i in range(5): c.ball(cx + rx + 2.5 + (i % 2), hy + 6 + i * 4.6, 6 - i, 3.3, 3.0, r=hair)
        c.ball(cx + rx + 2.8, hy + 30, 6, 2, 2.6, r=trim)
    elif hs == 'bun':
        c.ball(cx, hy - ry - 2.5, -8, 6.5, 5.6, r=hair)
    # body
    c.group()
    if L['cape'] or name == 'vane':
        cp = ramp(L['cape'] or '#483068', 4)
        c.cone(cx, chin - 3, 49, 9, 23, -6, cp, depth=.4)
        c.group()
    c.cone(cx, chin - 1.5, 50, 7 * wide, (17 if not kid else 14.5) * wide, -3, coat, curve=.25, depth=.55)
    if L['apron']:
        a = ramp(L['apron'], 4); c.group(); c.slab([(cx - 7, chin + 6), (cx + 7, chin + 6), (cx + 8, 49), (cx - 8, 49)], 14, a, (-.2, -.3, 1))
    elif L['trim']:
        c.group(); c.limb((cx, chin + 2, 9), (cx, 49, 14), 1.4, 1.6, trim)
    if L['scarf']:
        s = ramp(L['scarf'], 4); c.group(); c.ball(cx, chin + 2.5, 2, 10.5, 4.4, 9, s); c.group(); c.limb((cx + 6, chin + 4, 11), (cx + 8, 49, 11), 3.2, 3.8, s)
    elif name == 'vane':
        s = ramp('#d8d8e8', 4); c.group(); c.slab([(cx - 6, chin), (cx, chin + 5), (cx - 4, chin + 8), (cx - 9, chin + 2)], 16, s, (-.3, -.3, 1)); c.slab([(cx + 6, chin), (cx, chin + 5), (cx + 4, chin + 8), (cx + 9, chin + 2)], 16, s, (.4, -.2, 1))
    # head
    c.group()
    c.ball(cx, hy, 0, rx, ry, 11, skin, flat=1.6)
    if name == 'vane': c.ball(cx, hy + 6, 1, 7.6, 9, 9, skin, flat=1.6)
    if not (hs in ('long', 'bob') or hat == 'hood'):
        for s in (-1, 1): c.ball(cx + s * (rx + .4), hy + 2, -2, 2.4, 3.4, r=skin)
    if wide > 1.05: c.ball(cx, hy + 5, 0, rx - .4, 8.5, 9, skin, flat=1.6)
    # beard
    if L['beard']:
        b = ramp(L['beard'], 4); c.group()
        big = name in ('osk', 'wick', 'aldous')
        c.ball(cx, hy + 9.5, 3, 10.4, 8 if big else 6, 9.5, b, clip=lambda X, Y: Y > hy + 4.5 + np.abs(X - cx) * -.18 + (np.abs(X - cx) < 4) * 3.4)
        if big: c.cone(cx, hy + 13, hy + 23 if name != 'osk' else hy + 20, 7.5, 2, 4, b)
        c.group(); c.ball(cx - 3.5, hy + 6.4, 9, 4.6, 2.2, 3, b, rot=-.25); c.ball(cx + 3.5, hy + 6.4, 9, 4.6, 2.2, 3, b, rot=.25)
    # front hair
    c.group()
    top = hy - ry
    if hs in ('bob', 'long', 'braid'):
        part = -4 if hs != 'long' else 0
        c.ball(cx, hy - 3, 0, rx + 2, ry + .6, 13, hair, clip=lambda X, Y: Y < hy - 3.5 - (np.abs(X - cx - part) < 2.2) * 2.4 + np.abs(X - cx - part) * .28)
        for s in (-1, 1): c.limb((cx + s * (rx + .4), hy - 5, 6), (cx + s * (rx + .6), hy + (9 if hs != 'braid' else 3), 4), 2.6, 1.7, hair)
    elif hs == 'curly':
        for x, y in ((-10, -7), (-6, -10), (-1, -11), (4, -11), (9, -8), (-12, -2), (12, -2), (-3, -8), (6, -7)): c.ball(cx + x, hy + y, 6, 4.2, r=hair)
    elif hs == 'spiky':
        c.ball(cx, hy - 3, 0, rx + 1.6, ry + .6, 12, hair, clip=lambda X, Y: Y < hy - 4 + np.abs(X - cx) * .25 - ((X.astype(int) // 3) % 2) * 2)
        for a in (-58, -32, -8, 16, 40, 64):
            r = math.radians(a - 90); c.limb((cx + math.cos(r) * rx * .8, hy - 2 + math.sin(r) * ry * .8, 6), (cx + 2 + math.cos(r) * (rx + 6), hy - 3 + math.sin(r) * (ry + 6), 6), 3.4, .8, hair)
    elif hs == 'bun':
        c.ball(cx, hy - 3, 0, rx + 1.6, ry + .4, 12, hair, clip=lambda X, Y: Y < hy - 5.5 + np.abs(X - cx) * .42)
    elif hs == 'bald' and name in ('osk', 'aldous'):
        for s in (-1, 1):
            c.ball(cx + s * (rx + .2), hy - 1, 2, 2.6, 4.6, r=ramp(L['beard'] or L['hair'], 4))
    elif name == 'crake':                 # thin combed hair at the sides, a long nose
        for s in (-1, 1): c.limb((cx + s * (rx + .2), hy - 7, 5), (cx + s * (rx + .9), hy + 4, 4), 2.4, 1.5, hair)
        c.group(); c.limb((cx, hy, 11), (cx + .4, hy + 6, 14), 1.1, 1.9, skin)
    # hats
    if hat:
        h = ramp(L['hatc'], 5, dark=.4, light=1.35); c.group()
        if hat == 'hood':
            c.ball(cx, hy - 1, 2, rx + 5, ry + 4.4, 14, h, clip=lambda X, Y: ((X - cx) / (rx - .5)) ** 2 + ((Y - hy - 2) / (ry - 1.2)) ** 2 > 1)
        elif hat == 'towel':
            c.ball(cx, hy - 6, 2, rx + 3.4, ry - 3, 14, h, clip=lambda X, Y: Y < hy - 4.5)
            c.group(); c.ball(cx + 2, hy - 17, 4, 8, 5.4, 7, h)
            c.group(); c.limb((cx - rx - 1, hy - 5.4, 14), (cx + rx - 2, hy - 13, 15), 2, 3, h)
        elif hat == 'square':
            c.slab([(cx - 11, hy - 8), (cx - 14, hy - 19), (cx + 14, hy - 19), (cx + 11, hy - 8)], 13, h, (-.35, -.25, .85))
            c.group(); c.slab([(cx - 14, hy - 19), (cx, hy - 22), (cx + 14, hy - 19), (cx, hy - 16)], 15, h, (-.5, -.7, .5))
            c.group(); c.limb((cx - 11, hy - 8.4, 17), (cx + 11, hy - 8.4, 17), 1.7, 1.7, trim)
        elif hat == 'knit':
            c.ball(cx, hy - 5, 2, rx + 2.6, ry - .5, 14, h, clip=lambda X, Y: Y < hy - 6); c.group(); c.limb((cx - rx - .5, hy - 6, 13), (cx + rx + .5, hy - 6, 13), 2.6, 2.6, ramp('#e8e0e8', 4)); c.group(); c.ball(cx, hy - ry - 5, 8, 3.8, r=ramp('#f0f0f8', 4))
        elif hat == 'cap':
            c.ball(cx, hy - 6, 2, rx + 3, ry - 2, 14, h, clip=lambda X, Y: Y < hy - 5); c.group(); c.ball(cx + 1, hy - 5, 10, rx + 2, 3, 8, ramp(L['hatc'], 4, dark=.3))
        elif hat == 'wide':
            c.ball(cx, hy - 9, 2, rx, 9.5, 12, h, clip=lambda X, Y: Y < hy - 7); c.group(); c.ball(cx, hy - 7.5, 8, 21, 3.6, 10, h); c.group(); c.limb((cx - rx + 1, hy - 10, 16), (cx + rx - 1, hy - 10, 16), 1.5, 1.5, ramp('#b84848', 3))
        elif hat == 'top':
            c.cone(cx, hy - 24, hy - 9, 10.5, 10, 2, h); c.group(); c.ball(cx, hy - 8.5, 8, 17, 3, 9, h); c.group(); c.limb((cx - 9, hy - 12, 13), (cx + 9, hy - 12, 13), 1.5, 1.5, ramp('#e0b048', 3))
        elif hat == 'band':
            c.limb((cx - rx - 1, hy - 7, 12), (cx + rx + 1, hy - 7, 12), 2.4, 2.4, h)
    o = c.render()
    # features
    ink = INK; ex = 5 if not kid else 5.4; ey = int(hy + (2 if kid else 1)); shade = skin[1]
    iris = snap({'nell': '#3858a0', 'yesternell': '#70c0f0', 'pernel': '#5870b0', 'vane': '#904058', 'tamsin': '#407840', 'wren': '#407840', 'hesper': '#3888a0', 'ione': '#5868a8', 'pim': '#386890', 'pim_older': '#386890'}.get(name, '#503828'))
    white = snap('#f8f8f8')
    lid = mix(skin[0], '#301020', .45); lid = snap(lid)
    brow = hair[1] if hs != 'bald' and hat != 'hood' else (ramp(L['beard'], 4)[1] if L['beard'] else hair[1])
    if name == 'vane': brow = snap('#807890')
    for s in (-1, 1):
        x0 = int(cx + s * ex - (2 if s < 0 else 1)) - (0 if s < 0 else 1)
        # x0..x0+3 eye box
        hgt = 5 if kid else 3
        if mood in ('happy', 'shut'):
            if mood == 'happy':
                for i, dy in enumerate((1, 0, 0, 1)): o.put(x0 + i, ey + dy, ink); 
            else:
                for i, dy in enumerate((0, 1, 1, 0)): o.put(x0 + i, ey + 1 + dy, ink)
        else:
            t = ey - (2 if kid else 1) - (1 if mood == 'shock' else 0)
            hh = hgt + (1 if mood == 'shock' else 0)
            o.rect(x0, t, 4, hh, white)
            for i in range(4): o.put(x0 + i, t, ink)
            px = x0 + 1
            o.rect(px, t + 1, 2, hh - 1, iris)
            o.put(px, t + 1, ink); o.put(px + 1, t + 1, ink)
            if hh > 3: o.put(px + (0 if s > 0 else 0), t + 1, white); o.rect(px, t + 2, 2, 1, ink)
            if mood == 'shock' : o.rect(x0, t + 1, 4, hh - 1, white); o.rect(px, t + 2, 2, 2, ink)
            if name == 'vane': o.rect(x0, t, 4, 1, lid); o.put(x0 + (0 if s < 0 else 3), t + 3, skin[0])
            if old: o.put(x0 + (0 if s < 0 else 3), t + hh, skin[0]); o.put(x0 + 1, t + hh, skin[1]); o.put(x0 + 2, t + hh, skin[1])
        by = ey - (5 if kid else 4) - (1 if mood == 'shock' else 0)
        for i in range(4):
            k = i if s < 0 else 3 - i      # k=3 is the inner end
            d = {'angry': (0, 0, 1, 2), 'sad': (2, 1, 0, 0), 'shock': (0, -1, -1, 0)}.get(mood, (1, 0, 0, 0))[k]
            o.put(x0 + i, by + d, brow)
            if old or name in ('vane', 'marl', 'woodsman'): o.put(x0 + i, by + d + 1, brow)
    # nose and mouth
    ny = ey + (4 if kid else 5)
    if kid: o.put(cx, ny, shade)
    else: o.put(cx - 1, ny - 2, shade); o.put(cx - 1, ny - 1, shade); o.rect(cx - 1, ny, 3, 1, shade); o.put(cx - 1, ny, skin[0])
    my = ey + (7 if kid else 9)
    mc = snap('#803040'); 
    if not (L['beard'] and mood in ('n', 'shut')) or L['beard']:
        if L['beard']: my += 1
        if talk or mood == 'shock':
            o.rect(cx - 1, my - 1, 3, 3, ink); o.rect(cx - 1, my + 1, 3, 1, mc); 
        elif mood == 'happy':
            o.rect(cx - 3, my - 1, 7, 1, ink); o.rect(cx - 2, my, 5, 1, white); o.rect(cx - 1, my + 1, 3, 1, mc)
        elif mood in ('sad',):
            o.rect(cx - 1, my, 3, 1, lid); o.put(cx - 2, my + 1, lid); o.put(cx + 2, my + 1, lid)
        elif mood == 'angry':
            o.rect(cx - 2, my, 5, 1, ink); o.put(cx - 3, my + 1, lid)
        else:
            o.rect(cx - 2, my, 4, 1, lid); o.put(cx + 2, my - 1, lid)
    if kid and mood != 'angry':
        for s in (-1, 1): 
            for i in range(3): o.put(cx + s * 8 - 1 + i, ey + 4, mix(skin[2], '#e86060', .35))
    if L['glasses']:
        for s in (-1, 1):
            x0 = cx + s * 5 - (4 if s < 0 else 3)
            o.frame(x0, ey - 3, 8, 8, snap('#e8c040'))
            if name == 'crake':            # round ones
                for a in (0, 7):
                    for b in (0, 7): o.put(x0 + a, ey - 3 + b, skin[2])
                for a in (1, 6):
                    for b in (1, 6): o.put(x0 + a, ey - 3 + b, snap('#e8c040'))
        o.rect(cx, ey, 1, 1, snap('#e8c040'))
    if name == 'vane':
        o.rect(cx - 6, ey + 4, 1, 4, skin[1]); o.rect(cx + 6, ey + 4, 1, 4, skin[0])
        for i, x in enumerate((9, 14, 34, 39)):   # stolen voices on the coat
            y = 43 + (i in (1, 2)) * 2
            o.rect(x, y - 1, 1, 1, snap('#e0c060')); o.rect(x - 1, y, 3, 3, snap('#90d8f0')); o.put(x - 1, y, white); o.rect(x - 2, y + 3, 5, 1, snap('#5898c0'))
    return o

def verger(mood='n', col='#383050', trim='#8878a8'):
    c = Clay(W, H); h = ramp(col, 5, light=1.6); c.cone(24, 30, 50, 8, 20, -3, h, depth=.5); c.group()
    c.ball(24, 22, 0, 15, 17, 13, h); c.group(); dark = [snap('#080810')] * 3 + [snap('#181828')]
    c.ball(24, 25, 6, 10, 12, 8, dark); o = c.render()
    for s in (-1, 1):
        o.rect(24 + s * 4 - 1, 23, 3, 2, '#f8d048'); o.put(24 + s * 4, 23, '#f8f8c0')
        if mood == 'angry': o.put(24 + s * 4 - s, 22, '#f8d048'); o.put(24 + s * 4 + s, 22, '#080810')
    return o

def cob(mood='n', talk=False):
    c = Clay(W, H); br = ramp('#d09838', 6, dark=.35, light=1.6); red = ramp('#d85838', 5)
    c.cone(25, 8, 34, 8, 16, -4, br, curve=.35); c.ball(25, 9, -4, 8, 5, 8, br); c.group(); c.ball(25, 34, 2, 17.5, 3.6, 12, br); c.group(); c.limb((25, 1, 0), (25, 5, 0), 2.6, 2.6, br)
    c.group(); dark = [snap('#301820')] * 3; c.ball(25, 37, 12, 13, 5, 3, dark)
    c.group(); c.ball(25, 40, 14, 11, 7, 7, red)
    for s in (-1, 1):
        c.group(); c.limb((25 + s * 9, 42, 14), (25 + s * 17, 44, 16), 2.4, 2.6, red); c.group(); c.ball(25 + s * 18, 40 + (s > 0), 20, 5, 4.4, r=red)
        c.group(); c.limb((25 + s * 4, 37, 22), (25 + s * 5, 28, 24), 1.6, 1.6, red); c.group(); c.ball(25 + s * 5, 26, 24, 4.4, r=ramp('#e8e8f0', 4, dark=.7, light=1.05))
    o = c.render()
    for x, y in ((18, 12), (19, 14), (18, 16), (19, 18), (17, 20), (18, 21)): o.put(x, y, '#402010')
    for i, r in enumerate(['x..x.x.x', 'xx.x.x.x', 'x.xx.x.x', 'x..x..x.']):
        for j, p in enumerate(r):
            if p == 'x': o.put(26 + j, 17 + i, br[1])
    for s in (-1, 1):
        x = 25 + s * 5; k = {'shock': 0, 'sad': 1, 'angry': 0}.get(mood, 0)
        if mood in ('happy', 'shut'):
            o.rect(x - 4, 22, 8, 4 if mood == 'happy' else 7, red[2]); o.rect(x - 3, 26 if mood == 'happy' else 28, 7, 1, INK)
        else:
            o.rect(x - 1, 25 + k, 3 if mood != 'shock' else 2, 4 if mood != 'shock' else 2, INK); o.put(x - 1, 25 + k, '#f8f8f8')
            if mood in ('angry', 'sad', 'n'):
                for i in range(-4, 5):
                    d = {'angry': -i * s * .5, 'sad': i * s * .5, 'n': -1}[mood]
                    for yy in range(21, int(24 + d)): 
                        if o.get(x + i, yy)[3]: o.put(x + i, yy, red[2])
    if talk or mood == 'shock': o.rect(23, 40, 5, 3, INK); o.rect(23, 42, 5, 1, '#f08060')
    elif mood == 'angry' or mood == 'sad': o.rect(22, 41, 6, 1, INK); o.put(21, 42, INK); o.put(28, 42, INK)
    else: o.rect(22, 42, 6, 1, INK); o.put(21, 41, INK); o.put(28, 41, INK)
    return o

CAST = ['nell', 'yesternell', 'pernel', 'osk', 'maud', 'vane', 'tamsin', 'wren', 'aldous', 'hesper', 'marl', 'ione', 'pim', 'dorrit', 'wick', 'crake', 'tailor', 'arena_master', 'bath_keeper', 'pim_older']
def build():
    from busts import DONE
    for n in CAST:
        if n in DONE: continue  # redrawn by hand at 64x64
        L = NELL if n == 'nell' else YESTER if n == 'yesternell' else look(**PEOPLE[n])
        an = {}
        for m in MOODS: an[m] = (1, [face(n, L, m)]); an[m + '_t'] = (1, [face(n, L, m, True)])
        sheet('p_' + n, an, 0, 0, colors=0)
    an = {}
    for m in MOODS: an[m] = (1, [cob(m)]); an[m + '_t'] = (1, [cob(m, True)])
    sheet('p_cob', an, 0, 0, colors=0)
    sheet('p_verger', {m: (1, [verger(m)]) for m in ('n', 'angry')}, 0, 0, colors=0)
    sheet('p_captain', {m: (1, [verger(m, '#583048')]) for m in ('n', 'angry')}, 0, 0, colors=0)
    save_meta()
if __name__ == '__main__':
    build()
    import busts; busts.build()
