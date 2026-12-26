"""Icons, HUD pieces, frames, touch buttons, title art, app icon."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from pix import *
R = ramp
BR, SI, GO = R('#d09838', 5, dark=.35, light=1.6), R('#a8b0c8', 5, dark=.35, light=1.5), R('#e8b840', 5, dark=.4, light=1.6)
WO, LE, RD, BL = R('#986038', 5), R('#a86038', 4), R('#d04838', 5), R('#4888c8', 5)
GL = R('#80c8f0', 5, dark=.4, light=1.6)
ink = INK

def I(fn, w=16, h=16, **k):
    c = Clay(w, h); post = fn(c); o = c.render(**k)
    if callable(post): post(o)
    return o

def bell(c, x, y, s, r, clap=None, depth=1):
    """bell with its lip centre at x, y and height s"""
    c.cone(x, y - s * .8, y, s * .26, s * .46, 0, r, curve=.5); c.ball(x, y - s * .78, 0, s * .27, s * .2, r=r)
    c.group(); c.ball(x, y, 2, s * .54, s * .13, s * .3, r)
    c.group(); c.ball(x, y - s, 0, s * .1, r=r)
    if clap: c.group(); c.ball(x, y + s * .17, 1, s * .13, r=clap)

# ---- items ----
def i_cob(c):
    bell(c, 8, 10.5, 9.5, BR); c.group(); c.ball(8, 12, 5, 4.5, 2.6, r=RD)
    for s in (-1, 1): c.group(); c.ball(8 + s * 5.4, 12.4, 7, 2.4, 2.1, r=RD)
    def p(o):
        for x in (6, 9): o.rect(x, 9, 2, 3, '#f8f8f8'); o.put(x + (x == 6), 10, ink); o.put(x + (x == 6), 11, ink)
    return p
def i_moor(c):
    rp = R('#d8b878', 4)
    for rr in (5.4, 3.0):
        for a in range(0, 360, 24): c.ball(6.6 + math.cos(math.radians(a)) * rr, 9 + math.sin(math.radians(a)) * rr * .9, rr, 1.5, r=rp)
    c.group(); c.limb((11, 6, 9), (13.5, 2.6, 9), 1, 1, SI); c.limb((13.5, 2.6, 9), (15, 5, 9), .9, .5, SI); c.limb((13.5, 2.6, 9), (10.6, 1.6, 9), .9, .5, SI)
def i_bellows(c):
    c.limb((8, 9, 0), (8, 15, 0), 1.3, .8, SI); c.group()
    for i in range(3): c.ball(8, 5 + i * 1.7, 0 - i, 6 - i * .8, 3.6, 4, r=LE)
    c.group(); c.ball(8, 5, 4, 5, 3.6, 2.4, r=RD); c.group(); c.ball(8, 5, 8, 1.4, r=GO); c.group(); c.limb((3, 2.5, 3), (1.2, 1, 3), 1, 1.2, WO); c.limb((13, 2.5, 3), (14.8, 1, 3), 1, 1.2, WO)
def i_fish(c):
    y = R('#f0a040', 5)
    for a in range(0, 360, 45): c.limb((8, 8.5, 0), (8 + math.cos(math.radians(a)) * 7.4, 8.5 + math.sin(math.radians(a)) * 7, 0), 1.6, .4, y)
    c.group(); c.ball(8, 8.5, 2, 5.4, 5.2, r=y); c.group(); c.ball(8, 11.5, 5, 3.6, 1.8, r=R('#f8e8c0', 3))
    def p(o):
        for x in (5, 9): o.rect(x, 6, 2, 2, '#f8f8f8'); o.put(x + 1, 7, ink)
        o.rect(7, 10, 2, 1, ink)
    return p
def i_salt(c):
    c.ball(8, 10.6, 0, 5.8, 4.8, r=R('#8878a8', 4)); c.group(); c.limb((5, 6.4, 5), (11, 6.4, 5), 1.1, 1.1, GO)
    w = R('#d8f0f8', 4, dark=.6, light=1.2)
    for x, y, a in ((5.5, 3.4, -.3), (8.2, 2, 0), (11, 3.6, .3)): c.group(); c.slab([(x - 1.6, 6), (x - 1.8 + a * 2, y), (x + a * 3, y - 2), (x + 1.8 + a * 2, y), (x + 1.6, 6)], 3, w, (-.4 + a, -.3, 1))
def i_rem(c): bell(c, 8, 11.5, 10, GL, SI)
def i_clap(r):
    def f(c): c.limb((4, 13, 0), (9.4, 6.4, 0), 1.3, 1.3, WO); c.group(); c.ball(11, 4.6, 3, 3.6, 3.6, r=r); c.group(); c.ball(3.4, 13.6, 1, 1.5, r=r)
    return f
def i_fork(c):
    for s in (-1, 1): c.limb((8 + s * 3, 2.6, 0), (8 + s * 3, 7.4, 0), 1.3, 1.3, GL)
    c.limb((5, 7.4, 0), (8, 9.6, 0), 1.3, 1.3, GL); c.limb((11, 7.4, 0), (8, 9.6, 0), 1.3, 1.3, GL); c.limb((8, 9.6, 0), (8, 13.4, 0), 1.3, 1.3, GL); c.group(); c.ball(8, 13.8, 1, 1.6, r=GO)
def i_eel(c):
    e = R('#408878', 5); c.cone(8, 3, 14, 4, 5.4, 0, e); c.limb((4.5, 4.4, 0), (2.4, 9.6, 0), 1.7, 1.3, e); c.limb((11.5, 4.4, 0), (13.6, 9.6, 0), 1.7, 1.3, e); c.group(); c.limb((8, 5, 6), (8, 13.6, 6), .9, .9, R('#c0e8a0', 3))
def i_boots(c):
    for x in (4.4, 11): c.group(); c.cone(x, 3, 11, 2, 2.3, 0, LE); c.ball(x + 1, 11, 1, 3, 2, r=LE); c.group(); c.limb((x - 1.6, 13.4, 2), (x + 3, 13.4, 2), 1.1, 1.1, SI)
def i_coat(c):
    e = R('#b83828', 5); c.cone(8, 3, 14, 4, 6, 0, e); c.limb((4.5, 4.4, 0), (2, 10, 0), 2, 1.6, e); c.limb((11.5, 4.4, 0), (14, 10, 0), 2, 1.6, e); c.group(); c.ball(8, 3.4, 4, 3.6, 1.8, r=R('#f0e0b8', 4)); c.group(); c.limb((8, 5.6, 7), (8, 13.6, 7), .8, .8, GO)
def i_lantern(c):
    c.limb((8, 1.5, 0), (8, 4, 0), 1.6, 3, GO); c.limb((4, 13.6, 0), (12, 13.6, 0), 1.2, 1.2, GO); c.group(); c.ball(8, 8.8, 1, 4, 4.4, r=R('#90b8f8', 4, dark=.6, light=1.4)); c.group(); c.ball(8, 9.2, 6, 1.6, 2.4, r=R('#f8f8d0', 3, dark=.8))
def i_shard(c):
    c.group(); c.slab([(4, 12), (6, 4), (10, 2.6), (12.4, 6), (9.6, 8), (11, 12.6)], 0, GO, (-.4, -.4, 1), 1); c.slab([(6, 4), (10, 2.6), (12.4, 6), (9.6, 8)], .1, GO, (.3, -.6, 1), 1)
def i_key(c):
    for a in range(0, 360, 30): c.ball(5.4 + math.cos(math.radians(a)) * 2.6, 5 + math.sin(math.radians(a)) * 2.6, 0, 1.3, r=SI)
    c.limb((7.4, 7, 0), (12.8, 12.6, 0), 1.2, 1.2, SI); c.limb((10.4, 10.4, 0), (12.2, 8.8, 0), 1, 1, SI); c.limb((12.6, 12.4, 0), (14.2, 10.8, 0), 1, 1, SI)
def i_great(c):
    # the great key: a small bell for a handle, a thick shaft and a red glass in it
    bell(c, 5.6, 7.4, 6.6, GO); c.group()
    c.limb((7.4, 8, 0), (13, 13.2, 0), 1.5, 1.5, GO); c.limb((10, 11, 0), (12.4, 8.4, 0), 1.2, 1.2, GO); c.limb((12.6, 13, 0), (14.6, 10.6, 0), 1.2, 1.2, GO)
    return lambda o: (o.rect(5, 4, 2, 2, '#d04838'), o.put(5, 4, '#f8b0a0'))
def i_plan(c):
    # the founder's plan: a sheet of blue drawing paper with rooms on it, rolled at both ends
    c.slab([(2.4, 3.4), (13.6, 3.4), (13.6, 12.8), (2.4, 12.8)], 0, R('#4878b8', 5), (-.2, -.3, 1)); c.group()
    for y in (3, 13): c.limb((2.6, y, 2), (13.4, y, 2), 1.4, 1.4, R('#e8d098', 5)); c.group()
    def q(o):
        w = '#e8f8f8'; o.rect(3, 4, 10, 8, '#305890')
        for x, y, a, h in ((4, 5, 3, 3), (9, 5, 4, 2), (5, 9, 6, 2)): o.rect(x, y, a, 1, w); o.rect(x, y + h - 1, a, 1, w); o.rect(x, y, 1, h, w); o.rect(x + a - 1, y, 1, h, w)
        o.rect(7, 6, 2, 1, w); o.put(5, 8, w)
        o.rect(12, 9, 1, 2, '#f8d860')
    return q
def i_needle(c):
    # the bell needle: a glass bowl in a brass ring, a red and white needle on a tiny bell
    for a in range(0, 360, 20): c.ball(8 + math.cos(math.radians(a)) * 5.6, 8.6 + math.sin(math.radians(a)) * 5.4, 0, 1.3, r=BR)
    c.group(); c.ball(8, 8.6, 0, 4.6, r=R('#d8e8e8', 4, dark=.75)); c.group(); c.ball(8, 1.8, 2, 1.7, r=GO)
    def q(o):
        for i, k in enumerate(('#a02828', '#d04838', '#e86850')): o.put(11 - i, 5 + i, k); o.put(11 - i, 6 + i, k)
        for i, k in enumerate(('#787898', '#9898b0', '#585878')): o.put(7 - i, 9 + i, k); o.put(7 - i, 10 + i, k)
        o.rect(7, 8, 2, 2, '#e8b840'); o.put(8, 9, '#885020')
    return q
def i_tongue(c): c.limb((8, 2, 0), (8, 9, 0), 1.2, 1.6, BR); c.group(); c.ball(8, 11, 2, 3.8, 3.6, r=BR); c.group(); c.ball(8, 2.2, 1, 1.8, r=BR)
def i_map(c):
    p = R('#e8d098', 4); c.slab([(2, 4), (6, 2.6), (6, 12.6), (2, 14)], 0, p, (-.5, -.2, 1)); c.slab([(6, 2.6), (10, 4), (10, 14), (6, 12.6)], 0, p, (.5, -.1, 1)); c.slab([(10, 4), (14, 2.6), (14, 12.6), (10, 14)], 0, p, (-.5, -.2, 1))
    def q(o):
        for x, y in ((4, 10), (5, 9), (7, 9), (8, 8), (9, 8)): o.put(x, y, '#a05838')
        o.put(11, 5, '#d03030'); o.put(13, 5, '#d03030'); o.put(12, 6, '#d03030'); o.put(11, 7, '#d03030'); o.put(13, 7, '#d03030')
    return q
def ribbon(a, b):
    ra, rb = R(a, 5), R(b, 4)
    def f(c):
        c.limb((8, 6, 0), (4, 14, 0), 1.6, 1.8, ra); c.limb((8, 6, 0), (12, 14, 0), 1.6, 1.8, ra); c.group(); c.ball(4.4, 4.8, 2, 3.8, 2.8, r=ra, rot=.3); c.ball(11.6, 4.8, 2, 3.8, 2.8, r=ra, rot=-.3); c.group(); c.ball(8, 5.6, 5, 2, 2, r=rb)
    return f
RIB = {'gull': ('#a8b8d0', '#f0f0f8'), 'heron': ('#4878b8', '#e8e0a0'), 'magpie': ('#404058', '#f0c848'), 'wren': ('#a06840', '#f0e0c0'),
       'thistle': ('#9850a8', '#70b048'), 'ember': ('#d85028', '#f8d050'), 'moss': ('#588838', '#c0e080'), 'knell': ('#782848', '#d0d8e8')}
# ---- keepsakes ----
def k_shoe(c): c.cone(6, 5, 11, 2.6, 3, 0, LE); c.ball(9, 11, 1, 4.6, 2.4, r=LE); c.group(); c.limb((3.4, 13, 0), (13, 13, 0), .8, .8, WO); c.group(); c.ball(8, 8.6, 5, 1.2, r=GO)
def k_specs(c):
    for s in (-1, 1):
        for a in range(0, 360, 24): c.ball(8 + s * 3.7 + math.cos(math.radians(a)) * 2.7, 8.6 + math.sin(math.radians(a)) * 2.7, 0, .9, r=GO)
    c.limb((1, 8, 0), (.6, 5, 0), .7, .7, GO); c.limb((15, 8, 0), (15.4, 5, 0), .7, .7, GO)
    def p(o):
        for x in (3, 11): o.rect(x, 7, 3, 3, '#a8d8f0'); o.put(x, 7, '#f8f8f8')
    return p
def k_boat(c): c.slab([(1, 10), (15, 10), (12, 14.4), (4, 14.4)], 0, WO, (0, -.2, 1), 1); c.group(); c.limb((8, 1, 0), (8, 10, 0), .7, .7, WO); c.group(); c.slab([(9, 2), (14, 9), (9, 9)], 0, R('#f0e8d8', 4), (.2, -.3, 1), 1); c.slab([(7, 3), (3, 9), (7, 9)], 0, R('#d86858', 4), (-.3, -.3, 1), 1)
def k_watch(c): c.ball(8, 9, 0, 5.8, 5.8, r=GO); c.group(); c.ball(8, 2, 0, 1.6, r=GO); c.group(); c.ball(8, 9, 5, 4.2, 4.2, 2, r=R('#f0f0e8', 3, dark=.8), ); return lambda o: (o.line(8, 9, 8, 6, ink), o.line(8, 9, 10, 10, ink))
def k_mouth(c): c.slab([(1, 6), (15, 6), (14, 11), (2, 11)], 0, SI, (-.2, -.4, 1), 1); return lambda o: [o.rect(x, 8, 1, 2, ink) for x in range(3, 14, 2)]
def k_letter(c): c.slab([(1.5, 4), (14.5, 4), (14.5, 13), (1.5, 13)], 0, R('#f0e8d0', 4), (-.1, -.2, 1), 1); return lambda o: (o.line(2, 5, 8, 9, '#a89878'), o.line(13, 5, 8, 9, '#a89878'), o.rect(7, 8, 3, 3, '#c83838'), o.put(7, 8, '#f08070'))
def k_pipe(c): c.cone(5, 6, 12, 3, 2.6, 0, WO); c.limb((5, 12, 0), (14, 5, 0), 1.6, .9, WO); c.group(); c.ball(5, 6, 4, 2.6, 1, r=R('#403030', 3))
def k_collar(c):
    for a in range(0, 360, 20): c.ball(8 + math.cos(math.radians(a)) * 5.4, 6.4 + math.sin(math.radians(a)) * 3.4, math.sin(math.radians(a)) * 3, 1.4, r=RD)
    c.group(); c.ball(8, 12.4, 6, 2.6, r=GO)
def k_ring(c):
    for a in range(0, 360, 18): c.ball(8 + math.cos(math.radians(a)) * 4.4, 10 + math.sin(math.radians(a)) * 4.2, 0, 1.2, r=GO)
    c.group(); c.slab([(5.4, 3.4), (8, 1), (10.6, 3.4), (8, 6.6)], 3, GL, (-.4, -.4, 1), 1)
def k_spoon(c): c.limb((13.5, 13.5, 0), (7, 7, 0), 1.1, 1.1, WO); c.group(); c.ball(5, 5, 1, 3.8, 3, r=WO, rot=.78); c.group(); c.ball(5, 5, 4, 2, 1.5, r=R('#704020', 3), rot=.78)
def k_marble(c): c.ball(8, 8.6, 0, 5.4, r=R('#58a878', 5, light=1.7)); return lambda o: [o.put(x, y, '#f0e070') for x, y in ((6, 11), (7, 10), (8, 9), (9, 9), (10, 8), (11, 7))]
def k_doll(c): c.cone(8, 7, 14.4, 2, 5, 0, R('#6888c8', 4)); c.group(); c.ball(8, 4.8, 2, 3.4, r=R('#e8c8a0', 4)); c.group(); c.ball(8, 3.4, 3, 3.8, 2.6, r=R('#c87038', 4), clip=lambda X, Y: Y < 4.4); return lambda o: (o.put(6, 5, ink), o.put(9, 5, ink))
KEEP = dict(shoe=k_shoe, specs=k_specs, boat=k_boat, watch=k_watch, harmonica=k_mouth, letter=k_letter, pipe=k_pipe, collar=k_collar, ring=k_ring, spoon=k_spoon, marble=k_marble, doll=k_doll)

def icons():
    A = {'cob': i_cob, 'moorline': i_moor, 'bellows': i_bellows, 'burstfish': i_fish, 'brinesalt': i_salt, 'remembrancer': i_rem,
         'clapper1': i_clap(BR), 'clapper2': i_clap(R('#d85840', 5, light=1.6)), 'clapper3': i_clap(GL), 'tidefork': i_fork, 'eelskin': i_eel, 'boots': i_boots, 'coat': i_coat,
         'lantern': i_lantern, 'shard': i_shard, 'key': i_key, 'bosskey': i_great, 'founders_plan': i_plan, 'bell_needle': i_needle, 'tongue': i_tongue, 'map': i_map}
    out = {k: (1, [I(f)]) for k, f in A.items()}
    for k, v in RIB.items(): out['r_' + k] = (1, [I(ribbon(*v))])
    for k, f in KEEP.items(): out['k_' + k] = (1, [I(f)])
    b = Canvas(16, 16); b.rect(6, 7, 4, 2, '#6868a0'); out['none'] = (1, [b])
    import props_more; out.update({k: (1, [v]) for k, v in props_more.icons_more().items()})
    sheet('icon', out, 0, 0, colors=0)

# ---- HUD ----
CH = ["....x.....", "...xxx....", "..xxxxx...", "..xxxxx...", ".xxxxxxx..", ".xxxxxxx..", ".xxxxxxx..", "xxxxxxxxx.", "xxxxxxxxx.", "...xxx...."]
def chime(f, col='gold'):
    r = R('#f0b838', 5, dark=.45, light=1.5) if col == 'gold' else BL
    c = Canvas(12, 12)
    for y, row in enumerate(CH):
        for x, p in enumerate(row):
            if p != 'x': continue
            full = y >= (10, 7, 5, 3, 0)[f]
            k = 4 if x in (2, 3) else 3 if x < 5 else 2 if x < 7 else 1
            c.put(x + 1, y + 1, r[k] if full else '#403858' if x < 5 else '#302848')
    c.outline(ink); return c
def small(rows, key): 
    c = Canvas(max(map(len, rows)) + 2, len(rows) + 2); c.stamp(rows, {k: rgb(v) for k, v in key.items()}, 1, 1); c.outline(ink); return c
def pad(c, w, h):
    o = Canvas(w, h); o.blit(c, 0, 0); return o
def hud():
    P = {'y': '#f8d860', 'o': '#d89830', 'w': '#f8f8f8', 'g': '#a8b0c8', 'd': '#606888', 'r': '#e04838', 'b': '#58a8f0', 'n': '#383058'}
    a = {'chime': (1, [chime(i) for i in range(5)])}
    a['brass'] = (1, [pad(small(["..yy..", ".ywwy.", "ywyyoo", "yyyyoo", ".yooo.", "..oo.."], P), 12, 12)])
    a['bosskey'] = (1, [pad(small([".yyyy..", "yy..yo.", "y.rr.o.", "yo..oo.", ".yooo..", "..yo...", "..yooo.", "..yo...", "..yoooo"], P), 12, 12)])
    a['key'] = (1, [pad(small([".www...", "w...w..", "w...w..", ".www...", "..g....", "..gg...", "..g....", "..ggg.."], P), 12, 12)])
    a['cursor'] = (6, [pad(small(r, P), 12, 12) for r in (["yy.....", "yyyy...", "wyyyyy.", "wwyyyyo", "yyyyoo.", "yyoo...", "oo....."], [".......", "yyyy...", "wyyyyy.", "wwyyyyo", "yyyyoo.", "yyoo...", "......."])])
    a['more'] = (4, [pad(small(["yyyyyyy", ".yyyyo.", "..yyo..", "...o..."], P), 12, 12), pad(small([".......", "yyyyyyy", ".yyyyo.", "..yyo..", "...o..."], P), 12, 12)])
    a['left'] = (1, [pad(small(["...yy", ".yyyy", "yyyyo", ".oooo", "...oo"], P), 12, 12)]); a['right'] = (1, [pad(small(["yy...", "yyyy.", "yyyyo", "oooo.", "oo..."], P), 12, 12)])
    a['on'] = (1, [pad(small(["......w", ".....ww", "w...ww.", "ww.ww..", ".www...", "..w...."], {'w': '#90e070'}), 12, 12)])
    a['mark_nell'] = (3, [pad(small([".rrr.", "rrrrr", "rwwwr", ".www.", "..w.."], {'r': '#d04838', 'w': '#f8e0b0'}), 12, 12), pad(small([".rrr.", "rrrrr", "rwwwr", ".www.", "..w.."], {'r': '#f88868', 'w': '#f8f8f8'}), 12, 12)])
    st = ["...y...", "...y...", "yyyyyyy", ".yywyy.", "..yyy..", ".yy.yy.", ".y...y."]
    a['mark_goal'] = (4, [pad(small(st, P), 12, 12), pad(small(st, {'y': '#f8f8f8', 'w': '#f8d860'}), 12, 12)])
    a['mark_bell'] = (1, [pad(small(["..y..", ".yyy.", ".yyo.", "yyyoo", "..o.."], P), 12, 12)]); a['mark_belloff'] = (1, [pad(small(["..g..", ".ggg.", ".ggd.", "gggdd", "..d.."], P), 12, 12)])
    a['mark_chest'] = (1, [pad(small(["yyyyy", "ooooo", "yywoy", "yyyyy"], P), 12, 12)]); a['mark_boss'] = (1, [pad(small([".www.", "wnwnw", "wwwww", ".wnw."], P), 12, 12)]); a['mark_door'] = (1, [pad(small(["bbb", "bnb", "bnb"], P), 12, 12)])
    sheet('hud', a, 0, 0, colors=0)
    # frames, nine-patch with 8 px corners, 24 x 24
    def fr(fill, fill2, l1, l2, l3, dots=True):
        c = Canvas(24, 24); c.rect(0, 0, 24, 24, ink)
        c.frame(1, 1, 22, 22, l1); c.frame(2, 2, 20, 20, l2); c.frame(3, 3, 18, 18, ink); c.rect(4, 4, 16, 16, fill); c.frame(4, 4, 16, 16, fill2)
        for x in range(3, 21): c.put(x, 2, l3); 
        for y in range(3, 21): c.put(2, y, l3)
        for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)): c.put(x, y, ink, 0)
        if dots:
            for X in (0, 18):
                for Y in (0, 18):
                    c.rect(X + 1, Y + 1, 4, 4, l2); c.put(X + 1, Y + 1, l3); c.put(X + 2, Y + 1, l3); c.put(X + 1, Y + 2, l3); c.put(X + 4, Y + 4, l1); c.rect(X + 2, Y + 2, 2, 2, '#f8f8d8' if X + Y < 18 else l3); c.frame(X, Y, 6, 6, ink)
        for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)): c.a[y, x] = 0 if hasattr(c, 'a') else c.a[y, x]
        return c
    F = {'talk': fr('#282850', '#202040', '#805020', '#c08830', '#f0d070'), 'menu': fr('#303868', '#283058', '#486098', '#80a0d0', '#c8e0f8'), 'grey': fr('#303038', '#282830', '#505060', '#808090', '#b0b0c0'),
         'slot': fr('#202040', '#181830', '#805020', '#c08830', '#f0d070', False), 'slotb': fr('#202040', '#181830', '#384878', '#6880b0', '#a8c0e0', False), 'paper': fr('#e8d8a8', '#d8c890', '#785030', '#a87848', '#d0a870', False)}
    sheet('frame', {k: (1, [v]) for k, v in F.items()}, 0, 0, colors=0)
    # touch buttons
    T = {}
    def btn(col, press):
        c = Clay(40, 40); c.ball(20, 21, -3, 18.6, 18.4, 8, R('#404868', 4)); c.group(); c.ball(20, 20 if press else 18.6, 2, 16, 16, 7 if press else 10, R(col, 5, light=1.3 if press else 1.6), flat=1.7); return c.render()
    for n, col in (('a', '#d05040'), ('b', '#4878c0'), ('c', '#58a060'), ('s', '#9088a8')): T[n] = (1, [btn(col, 0), btn(col, 1)])
    sheet('touch', T, 20, 20, colors=0)
    def dpad(d):
        c = Clay(72, 72); g = R('#687090', 5); c.ball(36, 37, -6, 34, 34, 6, R('#383c58', 4), flat=2); c.group()
        c.slab([(26, 6), (46, 6), (46, 66), (26, 66)], 6, g, (-.2, -.3, 1), 2); c.slab([(6, 26), (66, 26), (66, 46), (6, 46)], 6, g, (-.2, -.3, 1), 2); o = c.render()
        for i, (x, y, dx, dy) in enumerate(((36, 13, 0, -1), (59, 36, 1, 0), (36, 59, 0, 1), (13, 36, -1, 0))):
            for k in range(6):
                for j in range(-k, k + 1):
                    X = x + (j if dy else dx * (3 - k)); Y = y + (dy * (3 - k) if dy else j); o.put(X, Y, '#f8e088' if d == i else '#282c48')
        return o
    sheet('dpad', {'idle': (1, [dpad(-1)]), 'on': (1, [dpad(i) for i in range(4)])}, 36, 36, colors=0)

# ---- title ----
def logo():
    S = 8; W, H = 216, 56; im = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(im)
    def poly(p): d.polygon([(x * S, y * S) for x, y in p], fill=255)
    def stem(x, y0=8, y1=42, w=6.4, fl=2.2):
        poly([(x - fl, y0), (x + w + fl, y0), (x + w, y0 + 3.4), (x + w - .5, (y0 + y1) / 2), (x + w, y1 - 3.4), (x + w + fl, y1), (x - fl, y1), (x, y1 - 3.4), (x + .5, (y0 + y1) / 2), (x, y0 + 3.4)])
    def bowl(x, y0, y1, r):
        d.ellipse([(x - r) * S, y0 * S, (x + r) * S, y1 * S], fill=255); 
    def cut(x0, y0, x1, y1): d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], fill=0)
    def B(x):
        t = Image.new('L', im.size, 0); q = ImageDraw.Draw(t)
        q.ellipse([(x - 2) * S, 8 * S, (x + 19) * S, 25.6 * S], fill=255); q.ellipse([(x - 4) * S, 22.4 * S, (x + 21.6) * S, 42 * S], fill=255)
        q.ellipse([(x + 3) * S, 11.8 * S, (x + 12.6) * S, 22 * S], fill=0); q.ellipse([(x + 2) * S, 26.6 * S, (x + 14.6) * S, 38.4 * S], fill=0); q.rectangle([0, 0, (x + 5) * S, H * S], fill=0)
        im.paste(255, (0, 0), t); stem(x)
    def E(x, big=0):
        stem(x)
        for y, w in ((8, 17), (23, 12.6), (38, 18.4 + big)): poly([(x + 4, y), (x + w, y), (x + w + 1, y - 1.2 + (y > 30) * -2), (x + w + 1, y + 6.6 - (y > 30) * 1.2), (x + w - 2, y + 4), (x + 4, y + 4)])
    def L(x): stem(x); poly([(x + 4, 38), (x + 13, 38), (x + 17.4, 33.4), (x + 16.4, 42), (x + 4, 42)])
    def Wd(x):
        for a, b, w in ((0, 9, 6.6), (18, 27, 6.6)): poly([(x + a, 8), (x + a + w, 8), (x + b + 2.4, 42), (x + b - 2, 42)])
        for a, b, w in ((18.4, 9, 4), (36, 27, 4)): poly([(x + a, 8), (x + a + w, 8), (x + b + 2.4, 42), (x + b - 1, 42)])
        poly([(x - 2.4, 8), (x + 9, 8), (x + 8, 10.4), (x - 1, 10.4)]); poly([(x + 32.6, 8), (x + 43, 8), (x + 41.6, 10.4), (x + 34, 10.4)])
    def Ad(x):
        poly([(x + 11.6, 6), (x + 14.6, 6), (x + 5, 42), (x + 1, 42)]); poly([(x + 11.6, 6), (x + 16, 6), (x + 27.4, 42), (x + 20.4, 42)]); poly([(x - 2, 42), (x + 8, 42), (x + 6.6, 39.6), (x - 1, 39.6)]); poly([(x + 18, 42), (x + 30, 42), (x + 28.6, 39.6), (x + 19, 39.6)])
        poly([(x + 6, 28.6), (x + 21, 28.6), (x + 22, 32.4), (x + 5, 32.4)])
    def K(x):
        stem(x); poly([(x + 5, 26), (x + 17, 8), (x + 21.6, 8), (x + 9, 27)]); poly([(x + 8, 23), (x + 12.6, 19.6), (x + 24, 42), (x + 16.4, 42)]); poly([(x + 13.4, 8), (x + 24, 8), (x + 22.6, 10.4), (x + 15, 10.4)]); poly([(x + 14, 42), (x + 27, 42), (x + 25.4, 39.6), (x + 15, 39.6)])
    B(6); E(33); L(57); L(80); Wd(101); Ad(142); K(174); E(202, -8)
    big = Image.new('L', (240 * S, H * S), 0); big.paste(im, (0, 0)); 
    # last E needs its own room
    im = big; d = ImageDraw.Draw(im); d.rectangle([199 * S, 0, 240 * S, H * S], fill=0); K(174) if False else None
    im2 = Image.new('L', (240 * S, H * S), 0); 
    globals()['_x'] = 0
    d = ImageDraw.Draw(im2)
    im_main = im; im = im2
    def P2(p): d.polygon([(x * S, y * S) for x, y in p], fill=255)
    x = 205; 
    P2([(x - 2.2, 8), (x + 8.6, 8), (x + 6.4, 11.4), (x + 5.9, 25), (x + 6.4, 38.6), (x + 8.6, 42), (x - 2.2, 42), (x, 38.6), (x + .5, 25), (x, 11.4)])
    for y, w in ((8, 17), (23, 12.6), (38, 19)): P2([(x + 4, y), (x + w, y), (x + w + 1, y - 1.2 + (y > 30) * -2), (x + w + 1, y + 6.6 - (y > 30) * 1.2), (x + w - 2, y + 4), (x + 4, y + 4)])
    M = np.maximum(np.array(im_main), np.array(im2)); k = Image.new('L', (240 * S, H * S), 0); dd = ImageDraw.Draw(k)
    # K's leg clipped at 199: repaint
    dd.polygon([(q * S, y * S) for q, y in [(182, 23), (186.6, 19.6), (198, 42), (190.4, 42)]], fill=255); dd.polygon([(q * S, y * S) for q, y in [(188, 42), (201, 42), (199.4, 39.6), (189, 39.6)]], fill=255)
    M = np.maximum(M, np.array(k))
    m = np.array(Image.fromarray(M).resize((240, H), Image.BOX)) / 255. > .5
    c = Canvas(240, H); g = [snap(x) for x in ('#f8f8d8', '#f8f0a0', '#f8d860', '#f0b840', '#d89030', '#b06828', '#884828')]
    for y in range(H):
        for x in range(240):
            if not m[y, x]: continue
            t = (y - 7) / 35.; q = int(np.clip(t * 6.4 + ((x + y) % 2) * .5, 0, 6)); up = y == 0 or not m[y - 1, x]; lf = x == 0 or not m[y, x - 1]; dn = not m[y + 1, x]; rt = x == 239 or not m[y, x + 1]
            if up or lf: q = max(0, q - 2)
            elif dn or rt: q = min(6, q + 2)
            c.put(x, y, g[q])
    c.outline(snap('#502018')); c.outline(ink)
    o = Canvas(240, H); o.blit(c, 0, 2)
    for y in range(H - 1, 1, -1):
        for x in range(240):
            if o.get(x, y)[3] == 0 and o.get(x, y - 2)[3] and o.get(x, y - 1)[3] == 0: pass
    return o

def isle():
    W, H = 220, 84; c = Canvas(W, H); rng = np.random.default_rng(5)
    def ridge(base, amp, col, lo, hi, seed, dark):
        r = np.random.default_rng(seed); ph = r.random(6) * 9
        for x in range(lo, hi):
            t = (x - lo) / (hi - lo); e = min(1, t * 5, (1 - t) * 5) ** .6
            h = (base + amp * sum(math.sin(x * f + ph[i]) / (i + 1.4) for i, f in enumerate((.05, .11, .23, .41, .83)))) * e
            for y in range(int(H - h), H): c.put(x, y, col if (y - (H - h)) > 1.6 else dark)
    ridge(40, 9, '#283068', 44, 176, 3, '#4858a0'); ridge(24, 6, '#202458', 14, 208, 8, '#384088'); ridge(11, 3, '#181838', 0, 220, 1, '#283068')
    # the Carillon
    t0 = '#101030'; t1 = '#3848a0'
    def tower(x, w, top, bot):
        c.rect(x - w, top, 2 * w + 1, bot - top, t0); c.rect(x - w, top, 1, bot - top, t1)
        for i in range(w + 5): c.rect(x - max(0, w + 1 - abs(w + 1 - 0) + 0) if False else x - min(i // 2, w + 1), top - (w + 5) * 1 + i, 2 * min(i // 2, w + 1) + 1, 1, t0); 
    tower(108, 5, 14, 56); tower(96, 3, 28, 56); tower(121, 3, 26, 56); c.rect(90, 46, 38, 14, t0)
    for x, y in ((107, 20), (107, 21), (109, 20), (109, 21), (108, 30), (108, 38), (96, 35), (121, 33), (100, 50), (116, 50)): c.put(x, y, '#f8d870')
    for x, y in ((30, 76), (36, 74), (41, 77), (170, 75), (176, 77), (183, 74), (60, 70), (150, 68)): c.put(x, y, '#f8c860'); c.put(x + 1, y, '#d89040')
    # lighthouse
    c.rect(198, 58, 3, 20, '#383868'); c.rect(197, 56, 5, 2, '#f8f0a0'); c.rect(198, 54, 3, 2, t0)
    return c

def moon():
    c = Canvas(44, 44)
    for y in range(44):
        for x in range(44):
            dd = math.hypot(x - 21.5, y - 21.5)
            if dd < 20: c.put(x, y, '#f8f0c8' if dd < 17 - ((x * 7 + y * 3) % 3) else '#f0e0a8')
    for x, y, r in ((14, 14, 4), (27, 12, 2.4), (29, 26, 5), (15, 29, 3), (22, 20, 1.6), (21, 35, 2)): c.ellipse(x, y, r, r * .9, '#e0c890'); c.ellipse(x + .8, y + .8, r * .75, r * .65, '#e8d8a0')
    return c
def clouds():
    out = []
    for s in range(3):
        r = np.random.default_rng(40 + s); c = Canvas(160, 28); bl = [(20 + r.random() * 120, 16 + r.random() * 5, 8 + r.random() * 18, 3 + r.random() * 6) for _ in range(12)]
        for k, (dy, col) in enumerate(((0, '#384078'), (1.6, '#485898'), (3.4, '#5870b0'))):
            for x, y, a, b in bl[::-1] if k else bl:
                if k and a < 12: continue
                c.ellipse(x - k, y - 5 + dy * (-1 if k else 1) + (4 if k else 5) - k * .6, a - k * 3, max(1, b - k * 1.6), col)
        for x in range(160): 
            for y in range(23, 28): c.a[y, x] = 0
        out.append(c)
    return out
def icon():
    c = Canvas(64, 64)
    for y in range(64):
        t = y / 40.; c.rect(0, y, 64, 1, mix(rgb('#181848'), rgb('#5870c0'), min(1, t)) if y < 42 else mix(rgb('#305898'), rgb('#182050'), (y - 42) / 22.))
    c.map(lambda p: p) if False else None
    m = moon(); c.blit(m.crop(0, 0, 44, 44), 10, 4)
    r = np.random.default_rng(2)
    for _ in range(16): c.put(int(r.random() * 64), int(r.random() * 24), '#f8f8f8')
    for i in range(26): x = int(r.random() * 58); y = int(44 + r.random() * 19); c.rect(x, y, 3 + int(r.random() * 7), 1, '#80b8e8' if i % 2 else '#f0e0a8' if 14 < x < 44 else '#5888c8')
    k = Clay(64, 64); bell(k, 32, 49, 34, BR, RD); b = k.render(); fg = Canvas(64, 64); fg.blit(b, 0, 0)
    for x, y in ((22, 26), (23, 28), (22, 30), (24, 32), (23, 34), (24, 36)): fg.put(x, y, '#402010'); fg.put(x + 1, y, '#805020')
    bg = Canvas(64, 64); bg.blit(c, 0, 0); c.blit(fg, 0, 0)
    c.img().convert('RGB').resize((512, 512), 0).save(os.path.join(OUT, 'icon.png'))
    a = Image.new('RGBA', (432, 432)); a.paste(fg.img().resize((256, 256), 0), (88, 84)); a.save(os.path.join(OUT, 'icon_fg.png')); bg2 = bg.img().convert('RGB').resize((448, 448), 0).crop((8, 8, 440, 440)); bg2.save(os.path.join(OUT, 'icon_bg.png'))
    c.img().convert('RGB').resize((192, 192), 0).save(os.path.join(OUT, 'icon_192.png'))

def title():
    sheet('logo', {'idle': (1, [logo()])}, 120, 28, colors=0); sheet('isle', {'idle': (1, [isle()])}, 110, 84, colors=0)
    sheet('moon', {'idle': (1, [moon()])}, 22, 22, colors=0); sheet('cloud', {'idle': (1, clouds())}, 80, 14, colors=0); icon()

if __name__ == '__main__':
    icons(); hud(); title(); save_meta()
