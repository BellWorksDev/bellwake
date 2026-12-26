"""Terrain atlas: art/tiles.png + art/tiles.json. Everything is 8x8 quarter tiles."""
import json, os, random, math
from pix import *

ANIM, STAT, META = [], [], {'ground': {}, 'fringe': {}, 'wall': {}, 'deco': {}}
WATERY = ('deep', 'shallow', 'lava', 'pit', 'wet')


def add(tiles):
    """register a list of 8x8 canvases (or lists of 4 frames); returns a (list, start) marker"""
    an = isinstance(tiles[0], (list, tuple))
    L = ANIM if an else STAT
    s = len(L); L.extend(tiles)
    return ('a' if an else 's', s)


def quarters(im):
    return [im.crop(x, y, 8, 8) for y in (0, 8) for x in (0, 8)]


def qframes(ims):
    q = [quarters(i) for i in ims]
    return [[q[f][k] for f in range(4)] for k in range(4)]


def dot(im, pts, c):
    for x, y in pts:
        im.put(x % 16, y % 16, c)


# ------------------------------------------------------------------ ground textures
def grassy(base, seed, blade=None, dots=(), n=3, contrast=.16):
    r = random.Random(seed); im = Canvas(16, 16); im.rect(0, 0, 16, 16, base)
    d = mix(base, '#103838', contrast); dd = mix(base, '#103838', contrast * 1.9); l = mix(base, '#f8f8a0', contrast * 1.1)
    spots = [(2, 2), (10, 3), (5, 9), (12, 11), (1, 12), (8, 6)]
    r.shuffle(spots)
    for i, (x, y) in enumerate(spots[:n]):
        k = r.randrange(3)
        if k == 0:
            dot(im, [(x, y), (x + 2, y), (x + 1, y + 1)], d); dot(im, [(x + 1, y + 2)], dd); dot(im, [(x + 3, y + 1)], l)
        elif k == 1:
            dot(im, [(x, y + 1), (x + 1, y), (x + 2, y + 1)], l); dot(im, [(x, y + 2), (x + 1, y + 1), (x + 2, y + 2)], d)
        else:
            dot(im, [(x, y), (x, y + 1), (x + 2, y + 1), (x + 2, y + 2)], d); dot(im, [(x + 1, y + 1)], l)
    for c in dots:
        x, y = r.randrange(1, 14), r.randrange(1, 14)
        dot(im, [(x, y), (x + 1, y)], c); dot(im, [(x, y + 1)], mix(c, base, .4))
    return im


def flowers(base, seed, cols):
    """five quiet cells with one to three flowers, each time in other places; grid.gd sows them in loose groups"""
    out = []; r = random.Random(seed * 7 + 9)
    for n in (1, 2, 3, 2, 1):
        im = grassy(base, seed + len(out), n=1); at = []
        while len(at) < n:
            x, y = r.randrange(0, 13), r.randrange(0, 12)
            if all(abs(x - a) + abs(y - b) > 6 for a, b in at): at.append((x, y))
        for x, y in at:
            c = r.choice(cols)
            dot(im, [(x + 1, y), (x, y + 1), (x + 2, y + 1), (x + 1, y + 2)], c); dot(im, [(x + 1, y + 1)], '#f8f0a0')
            dot(im, [(x + 1, y + 3), (x + 2, y + 3)], mix(base, '#103838', .35))
        out.append(im)
    return out


def pebbly(base, seed, n=3, c=None, big=False):
    r = random.Random(seed); im = Canvas(16, 16); im.rect(0, 0, 16, 16, base)
    d, l = mix(base, '#302040', .18), mix(base, '#fff8e0', .3)
    for i in range(n):
        x, y = r.randrange(1, 13), r.randrange(1, 13)
        if r.random() < .45 or big:
            dot(im, [(x, y), (x + 1, y)], l); dot(im, [(x, y + 1), (x + 1, y + 1), (x + 2, y + 1)], c or d)
        else:
            dot(im, [(x, y), (x + 1, y)], d)
    return im


def ripples(base, seed, l=.3, d=.12):
    r = random.Random(seed); im = Canvas(16, 16); im.rect(0, 0, 16, 16, base)
    for y in (2, 7, 12):
        x = r.randrange(0, 9); n = r.randrange(3, 7)
        for i in range(n):
            im.put(x + i, y + (1 if 0 < i < n - 1 else 0), mix(base, '#403020', d)); 
            if r.random() < .8: im.put(x + i, y + 1 + (1 if 0 < i < n - 1 else 0), mix(base, '#ffffff', l))
    return im


def cobble(base, seed):
    im = Canvas(16, 16); g = mix(base, '#282038', .42); im.rect(0, 0, 16, 16, g); r = random.Random(seed)
    for row, (y, h, off) in enumerate(((0, 5, 0), (5, 5, 4), (10, 6, 1))):
        xs = [0, 5, 11] if row != 1 else [-3, 3, 8, 13]
        for i, x in enumerate(xs):
            w = (xs[i + 1] if i + 1 < len(xs) else (16 if row != 1 else 19)) - x
            c = mix(base, r.choice(['#ffffff', '#605068', '#c0a080']), r.choice([.0, .08, .14]))
            for yy in range(y, y + h - 1):
                for xx in range(x, x + w - 1):
                    if (xx, yy) in ((x, y), (x + w - 2, y), (x, y + h - 2), (x + w - 2, y + h - 2)): continue
                    im.put(xx % 16, yy, mix(c, '#ffffff', .25) if yy == y else mix(c, '#282038', .18) if yy == y + h - 2 else c)
    return im


def planks(base, seed, vert=False, gap=4):
    im = Canvas(16, 16); r = random.Random(seed)
    for y in range(16):
        b = y // gap; c = mix(base, '#402010', [0, .08, .03, .12][(b + seed) % 4])
        for x in range(16):
            k = c
            if y % gap == gap - 1: k = mix(base, '#201020', .5)
            elif y % gap == 0: k = mix(c, '#fff0c0', .22)
            im.put(x, y, k)
        if y % gap == 1:
            x = r.randrange(1, 11); n = r.randrange(2, 5)
            for i in range(n): im.put(x + i, y, mix(c, '#402010', .22))
    for b in range(16 // gap):
        x = (b * 7 + seed * 5) % 16
        for y in range(b * gap, b * gap + gap - 1): im.put(x, y, mix(base, '#201020', .4))
        im.put((x + 2) % 16, b * gap + 1, mix(base, '#201020', .5))
    return im.rot90() if vert else im


def flag(base, seed, style='flag', acc=None):
    """dungeon flagstones"""
    im = Canvas(16, 16); r = random.Random(seed); im.rect(0, 0, 16, 16, base)
    l, d, g = mix(base, '#ffffff', .2), mix(base, '#181028', .2), mix(base, '#181028', .42)
    if style == 'flag':
        im.rect(0, 15, 16, 1, g); im.rect(15, 0, 1, 16, g); im.rect(0, 0, 15, 1, l); im.rect(0, 0, 1, 15, l)
        for i in range(2): x, y = r.randrange(3, 12), r.randrange(3, 12); dot(im, [(x, y), (x + 1, y)], d)
        if seed % 4 == 1: dot(im, [(9, 1), (8, 2), (8, 3), (7, 4), (7, 5), (6, 6)], g)
    elif style == 'small':
        for y in (0, 8):
            for x in (0, 8):
                c = mix(base, '#ffffff' if (x + y) % 16 == 0 else '#181028', .08 + .04 * r.random())
                im.rect(x, y, 8, 8, c); im.rect(x, y + 7, 8, 1, g); im.rect(x + 7, y, 1, 8, g); im.rect(x, y, 7, 1, mix(c, '#ffffff', .2))
    elif style == 'plate':
        im.rect(0, 15, 16, 1, g); im.rect(15, 0, 1, 16, g); im.rect(0, 0, 15, 1, l); im.rect(0, 0, 1, 15, l)
        for x, y in ((2, 2), (12, 2), (2, 12), (12, 12)): im.put(x, y, g); im.put(x, y - 1, l)
        for y in range(5, 11, 2):
            for x in range(5 + (y // 2) % 2, 11, 2): im.put(x, y, d)
    elif style == 'check':
        o = acc or d
        for y in (0, 8):
            for x in (0, 8):
                c = base if (x + y) % 16 == 0 else rgb(o)
                im.rect(x, y, 8, 8, c); im.rect(x, y, 8, 1, mix(c, '#ffffff', .2)); im.rect(x, y + 7, 8, 1, mix(c, '#181028', .25))
        if seed % 4 == 2: dot(im, [(3, 2), (4, 3), (4, 4), (5, 5)], mix(base, '#181028', .3))
    elif style == 'facet':
        im.rect(0, 15, 16, 1, d); im.rect(15, 0, 1, 16, d); im.rect(0, 0, 15, 1, l); im.rect(0, 0, 1, 15, l)
        x = 3 + seed % 4
        for i in range(5): im.put(x + i, 9 - i, '#f8f8f8' if i in (1, 2) else l)
        dot(im, [(11, 11), (12, 10)], l)
    return im


def water(base, f, deep=True, seed=0):
    im = Canvas(16, 16); im.rect(0, 0, 16, 16, base)
    l, ll, d = mix(base, '#c0f0ff', .22), mix(base, '#f0ffff', .6), mix(base, '#102058', .22)
    for k, (x, y, n) in enumerate(((1, 2, 5), (9, 5, 4), (4, 10, 6), (12, 13, 4))):
        s = [0, 1, 2, 1][(f + k) % 4]
        for i in range(n):
            up = 0 if 0 < i < n - 1 else 1
            im.put((x + i + s) % 16, (y + up) % 16, l); im.put((x + i + s) % 16, (y + up + 1) % 16, d)
        if k % 2 == seed % 2 and f in (1, 2): im.put((x + 1 + s) % 16, y, ll); im.put((x + 2 + s) % 16, y, ll)
    return im


def lava(f):
    im = Canvas(16, 16); b, l, d = '#e85018', '#f8a030', '#b02818'; im.rect(0, 0, 16, 16, b)
    for k, (x, y, n) in enumerate(((1, 2, 6), (9, 6, 5), (3, 11, 6), (12, 13, 4))):
        s = [0, 1, 1, 0][(f + k) % 4]
        for i in range(n):
            im.put((x + i) % 16, (y + s) % 16, l); im.put((x + i + 1) % 16, (y + s + 2) % 16, d); im.put((x + i) % 16, (y + s + 1) % 16, l if i % 3 else '#f8e070')
    return im


def ice(seed):
    im = Canvas(16, 16); b = rgb('#a8d8f0'); im.rect(0, 0, 16, 16, b); r = random.Random(seed)
    x = r.randrange(2, 8)
    for i in range(6): im.put(x + i, 10 - i, '#e8f8f8'); im.put(x + i + 1, 10 - i, '#c8e8f8')
    for i in range(3): im.put((x + 5 + i) % 16, 14 - i, '#e8f8f8')
    dot(im, [(2, 3), (3, 4), (3, 5)], '#88b8e0')
    return im


G = {}   # name -> (priority, base colour, edge colour)


def ground(name, pri, base, frames, soft=True, edge=None, bloom=0):
    """frames: list of variant canvases, or list of 4-frame lists"""
    ids = []
    for v in frames:
        ids.append(add(qframes(v)) if isinstance(v, list) else add(quarters(v)))
    META['ground'][name] = {'pri': pri, 'v': ids, 'soft': soft, 'bloom': bloom}
    G[name] = (frames, rgb(base), edge)


def grounds():
    W1 = ['#f8f8f0', '#f8d050', '#f090a0']
    g = '#70b850'
    ground('grass', 60, g, [grassy(g, 1), grassy(g, 2, n=2), grassy(g, 3, n=4), grassy(g, 6, n=1)] + flowers(g, 4, W1), edge='#387038', bloom=5)
    g = '#4c8c50'
    ground('forest', 62, g, [grassy(g, 11, n=3), grassy(g, 12, dots=['#90783c'], n=2), grassy(g, 13, dots=['#a08848', '#705838']), grassy(g, 14, n=4)] + flowers(g, 15, ['#c0a8f0', '#e8e0f8']), edge='#28503c', bloom=5)
    g = '#a0a058'
    ground('moor', 58, g, [grassy(g, 21, dots=['#b070b0']), grassy(g, 22, dots=['#b070b0', '#c890c8'], n=2), grassy(g, 23, n=4), grassy(g, 25, n=2)] + flowers(g, 24, ['#b878c0', '#d0a0d8', '#a868a8']), edge='#605838', bloom=5)
    g = '#788c60'
    ground('marsh', 56, g, [grassy(g, 31, dots=['#506858']), grassy(g, 32, n=4), grassy(g, 33, dots=['#a0a870', '#506858'], n=2), grassy(g, 34, n=2)] + flowers(g, 35, ['#e0d890']), edge='#404c40', bloom=5)
    g = '#8c7c80'
    ground('ash', 54, g, [pebbly(g, 41), pebbly(g, 42, 4), pebbly(g, 43, 2, '#b85030'), pebbly(g, 44, 3, big=True), pebbly(g, 45, 1)], edge='#504048')
    g = '#e0e8f8'
    ground('snow', 64, g, [pebbly(g, 51, 2, '#b8c8e8'), pebbly(g, 52, 3, '#b8c8e8'), pebbly(g, 53, 1, '#c0d0f0'), pebbly(g, 54, 2, '#b8c8e8', True), pebbly(g, 55, 1)], edge='#98a8d0')
    g = '#e8d49c'
    ground('sand', 40, g, [ripples(g, 61), pebbly(g, 62, 2), ripples(g, 63), pebbly(g, 64, 3), pebbly(g, 65, 1)], edge='#b89868')
    g = '#d0a870'
    ground('dirt', 44, g, [pebbly(g, 71), pebbly(g, 72, 4), pebbly(g, 73, 2), pebbly(g, 74, 3, big=True), pebbly(g, 75, 1)], edge='#987048')
    g = '#a88858'
    ground('field', 45, g, [planks(g, i, gap=8) for i in (81, 82, 83, 84)], edge='#705030')
    g = '#b0a8a8'
    ground('cobble', 70, g, [cobble(g, i) for i in (91, 92, 93, 94)], soft=False)
    g = '#b08858'
    ground('planks', 90, g, [planks(g, i) for i in (1, 2, 3, 4)], soft=False)
    ground('planksv', 90, g, [planks(g, i, True) for i in (1, 2, 3, 4)], soft=False)
    g = '#b89c78'
    ground('wet', 30, g, [ripples(g, 101, .4, .25), ripples(g, 102, .4, .25), ripples(g, 103, .3, .25), pebbly(g, 104, 3, '#806858')], edge='#806858')
    ground('shallow', 20, '#58b0d0', [[water('#58b0d0', f, False, s) for f in range(4)] for s in (0, 1)], edge='#58b0d0')
    ground('deep', 10, '#3878b8', [[water('#3878b8', f, True, s) for f in range(4)] for s in (0, 1)])
    ground('lava', 12, '#e85018', [[lava(f) for f in range(4)]])
    ground('ice', 32, '#a8d8f0', [ice(i) for i in (1, 2, 3)], edge='#78a8d8')
    p = Canvas(16, 16); p.rect(0, 0, 16, 16, '#181028'); dot(p, [(3, 4), (11, 10)], '#201838')
    ground('pit', 5, '#181028', [p])
    s = lambda n, b, st, seeds, acc=None: ground(n, 25 if n[-1] == 'a' else 72, b, [flag(b, i, st, acc) for i in seeds], soft=False)
    b = '#a08058'
    ground('d1a', 25, b, [pebbly(b, i, 3) for i in (1, 2, 3)] + [grassy(b, 5, n=2)], soft=False)
    b = '#88a058'; ground('d1b', 50, b, [grassy(b, i, n=4) for i in (1, 2, 3)], edge='#506838')
    b = '#b89060'; ground('d2a', 25, b, [planks(b, i, gap=8) for i in (0, 1, 2, 3)], soft=False)
    s('d2b', '#c8a858', 'plate', (0, 2)); s('d3a', '#6c9ca0', 'flag', (0, 1, 2, 3)); s('d3b', '#88b8a8', 'small', (0, 2, 3))
    s('d4a', '#807080', 'plate', (0, 2, 3)); s('d4b', '#a87860', 'small', (0, 2)); s('d5a', '#a8c0e0', 'facet', (0, 1, 2, 3)); s('d5b', '#8098d0', 'small', (0, 2))
    s('d6a', '#c8c0d0', 'check', (0, 1, 2), '#9088a8'); s('d6b', '#a85068', 'small', (0, 0)); s('v1a', '#787890', 'flag', (0, 1, 2, 3)); s('v1b', '#586080', 'small', (0, 2))
    b = '#887870'; ground('cavea', 25, b, [pebbly(b, i, 3) for i in (1, 2, 3, 4)], soft=False)
    b = '#c89860'; ground('housea', 25, b, [planks(b, i) for i in (0, 1, 2, 3)], soft=False); s('houseb', '#c86050', 'check', (0, 0), '#b04840')
    b = '#806850'; ground('hulla', 25, b, [planks(b, i, gap=8) for i in (0, 1, 2, 3)], soft=False)


# ------------------------------------------------------------------ fringes
B8 = [0, 1, 1, 0, -1, 0, 1, 0]
TAPER = [0, 0, 0, 1, 1, 2, 9, 9]                  # how far a ground spills near its outer corner, so that corners are round
CUT = ((0, 0), (1, 0), (0, 1))                    # pixels taken off the higher ground's own corner
ARC = ((2, 0), (1, 1), (0, 2))                    # its edge line there
KERB = {'cobble': '#c8c0b8', 'planks': '#c89c68', 'planksv': '#c89c68', 'd2b': '#e8d088', 'd3b': '#c0e0d0', 'd4b': '#c8a088', 'd5b': '#c0d0f8',
        'd6b': '#e0c080', 'v1b': '#9098b8', 'houseb': '#e8c078'}


def fmask(state, x, y, e, r=0):
    """top-left quarter; states 1=H 2=V 3=both 4=diagonal only (nothing: the corner is round) 5=H 6=V beside an outer corner"""
    ex, ey = e + B8[y], e + B8[x]
    if state == 1: return x < ex
    if state == 2: return y < ey
    if state == 3: return x < ex or y < ey or x + y < e + 5
    if state == 5: return x < min(ex, TAPER[y] + e - 2)
    if state == 6: return y < min(ey, TAPER[x] + e - 2)
    return False


def fringe(name, over):
    """tiles [state-1][quarter]; over: land | water | pit | lava"""
    frames, base, edge = G[name]; hard = edge is None
    tex = frames[0][0] if isinstance(frames[0], list) else frames[0]
    edge = edge or '#403848'; out = []
    n = 4 if over in ('water', 'lava') else 1
    face = mix(edge, '#302028', .35)
    for st in range(1, 7):
        for q in range(4):
            fs = []
            for f in range(n):
                im = Canvas(8, 8); top = q < 2
                e = 0 if hard else 2
                m = [[fmask(st, x, y, e) if not hard else (st in (1, 3, 5) and x < 1) or (st in (2, 3, 6) and y < 1) for x in range(8)] for y in range(8)]
                rnd = not hard and name != 'shallow'          # the higher ground's own corner is cut round: no foam or bank along the missing bit
                def M(x, y):
                    if x < 0: return st in (1, 3) or (st == 5 and (not rnd or y - x > 2))
                    if y < 0: return st in (2, 3) or (st == 6 and (not rnd or x - y > 2))
                    return m[y][x]
                for y in range(8):
                    for x in range(8):
                        X = 7 - x if q % 2 else x; Y = 7 - y if q > 1 else y
                        tx, ty = X + 8 * (q % 2), Y + 8 * (q // 2)
                        up = m[y][x]
                        if up:
                            isedge = (x < 7 and not m[y][x + 1]) or (y < 7 and not m[y + 1][x])
                            if hard: im.put(X, Y, mix(edge, '#ffffff', .12) if top else edge)
                            else: im.put(X, Y, edge if isedge else tex.get(tx, ty)[:3])
                            continue
                        # how far below / beside the land are we
                        dv = next((k for k in range(1, 6) if y - k >= -3 and M(x, y - k)), 9)
                        dh = next((k for k in range(1, 6) if x - k >= -3 and M(x - k, y)), 9)
                        if over == 'land':
                            if (dv == 1 and top) or (dh == 1 and q % 2 == 0): im.put(X, Y, '#181030', 70)
                        elif over == 'pit':
                            if top and dv <= 4: im.put(X, Y, mix(face, '#181028', dv * .2))
                            elif dh <= 1: im.put(X, Y, mix(face, '#181028', .5))
                        else:
                            foam = '#e8f8f8' if over == 'water' else '#f8e080'
                            d2 = [0, 1, 1, 0][f]
                            if top and dv <= 3: im.put(X, Y, mix(face, '#181028', (dv - 1) * .15))
                            elif top and dv == 4 + (d2 if (x + f) % 5 else 0): im.put(X, Y, foam, 200)
                            elif not top and dv == 1 + d2: im.put(X, Y, foam, 160)
                            elif dh == 1 + d2: im.put(X, Y, foam, 170)
                fs.append(im)
            out.append(fs if n > 1 else fs[0])
    return add(out)


def kerb(name):
    """border stones (or a trim board) round a laid floor, drawn on the lower ground beside it: 2 px stone, 1 px outline, shadow"""
    c = rgb(KERB[name]); lit, mid, low, ink = mix(c, '#ffffff', .4), c, mix(c, '#302040', .3), mix(c, '#201030', .72); out = []
    for st in (1, 2, 3, 4, 1, 2):
        for q in range(4):
            im = Canvas(8, 8); right, down = q % 2 == 0, q < 2          # this strip lies right of / below the floor
            for y in range(8):
                for x in range(8):
                    X = 7 - x if q % 2 else x; Y = 7 - y if q > 1 else y
                    h, v = st in (1, 3), st in (2, 3)
                    t = min(x if h else 9, y if v else 9) if st != 4 else max(x, y)
                    if st == 4 and x == y == 2: t = 9
                    side = down if (v and (not h or y <= x)) or (st == 4 and y >= x) else right
                    if t == 0: k = low if side else mid
                    elif t == 1: k = mid if side else lit
                    elif t == 2: k = ink
                    else:
                        near = (v and y == 3 and down) or (h and x == 3 and right) or (st == 4 and ((y == 3 and x < 3 and down) or (x == 3 and y < 3 and right) or (x == y == 2)))
                        if near: im.put(X, Y, '#181030', 80)
                        continue
                    along = X if (v and (not h or y <= x)) else Y
                    if t < 2 and st != 4 and along == 7: k = mix(low, ink, .5)
                    im.put(X, Y, k)
            out.append(im)
    return add(out)


def corners():
    """round outer corners: `cut` = a bit of the lower ground, `arc` = the higher ground's edge line (on land, on water or a drop)"""
    META['cut'], META['arc'] = {}, {}
    def one(q, pix):
        im = Canvas(8, 8)
        for (x, y), c in pix: im.put(7 - x if q % 2 else x, 7 - y if q > 1 else y, c)
        return im
    for k, (frames, base, edge) in G.items():
        v = frames[0]; fs = v if isinstance(v, list) else [v]
        T = lambda im, q: one(q, [((x, y), im.get(8 * (q % 2) + (7 - x if q % 2 else x), 8 * (q // 2) + (7 - y if q > 1 else y))[:3]) for x, y in CUT])
        META['cut'][k] = add([[T(im, q) for im in fs] if len(fs) > 1 else T(fs[0], q) for q in range(4)])
        if k in META['fringe'] and META['ground'][k]['soft'] and k != 'shallow':
            f = mix(edge, '#302028', .35)
            META['arc'][k] = [add([one(q, [(p, edge) for p in ARC]) for q in range(4)]),
                              add([one(q, [(p, edge) for p in ARC] + ([(p, f) for p in CUT] if q > 1 else [])) for q in range(4)])]


def fringes():
    for k in ('grass', 'forest', 'moor', 'marsh', 'ash', 'snow', 'sand', 'dirt', 'field', 'wet', 'ice', 'd1b'):
        META['fringe'][k] = {'land': fringe(k, 'land'), 'water': fringe(k, 'water')}
        if k in ('grass', 'forest', 'moor', 'ash', 'snow', 'dirt', 'sand', 'ice', 'd1b'): META['fringe'][k]['pit'] = fringe(k, 'pit')
        if k in ('ash', 'dirt', 'snow', 'd1b'): META['fringe'][k]['lava'] = fringe(k, 'lava')
    META['fringe']['hard'] = {'water': fringe('planks', 'water'), 'pit': fringe('planks', 'pit'), 'lava': fringe('planks', 'lava')}
    for k in KERB: META['fringe'][k] = dict(META['fringe']['hard'], land=kerb(k))
    # shallow over deep: soft, dithered
    out = []
    for st in range(1, 7):
        for q in range(4):
            im = Canvas(8, 8)
            for y in range(8):
                for x in range(8):
                    X = 7 - x if q % 2 else x; Y = 7 - y if q > 1 else y
                    if fmask(st, x, y, 2): im.put(X, Y, '#58b0d0')
                    elif fmask(st, x, y, 4): im.put(X, Y, '#4890c0')
            out.append(im)
    META['fringe']['shallow'] = {'water': add(out)}
    corners()


# ------------------------------------------------------------------ walls
def wall_tex(style, c, seed):
    """returns (top 16x16, upper face 16x16, lower face 16x16)"""
    r = random.Random(seed); R = ramp(c, 6)
    top, up, lo = Canvas(16, 16), Canvas(16, 16), Canvas(16, 16)
    if style == 'rock':
        t = mix(c, '#ffffff', .16); top.rect(0, 0, 16, 16, t)
        for i in range(4):
            x, y = r.randrange(16), r.randrange(16); dot(top, [(x, y), (x + 1, y), (x + 2, y + 1)], mix(t, R[1], .3)); dot(top, [(x, y + 1)], mix(t, '#ffffff', .3))
        F = Canvas(16, 32); xs = [0, 4, 9, 13]
        for x in range(16):
            for y in range(32):
                k = max(i for i in range(4) if xs[i] <= x); u = (x - xs[k]) / ((xs[k + 1] if k < 3 else 16) - xs[k])
                b = 4 - int(u * 2.6) - (1 if y > 20 else 0) - (1 if y > 28 else 0)
                if (y + k * 7) % 13 == 0: b -= 2
                elif (y + k * 7) % 13 == 1: b += 1
                if x == xs[k]: b = max(1, b - 2)
                F.put(x, y, R[max(0, min(5, b))])
        up, lo = F.crop(0, 0, 16, 16), F.crop(0, 16, 16, 16)
    elif style in ('brick', 'marble', 'ice', 'iron'):
        t = mix(c, '#181028', .45 if style != 'ice' else .1); top.rect(0, 0, 16, 16, t)
        for y in (0, 8):
            for x in range(16): top.put(x, y + 7, mix(t, '#101020', .3)); top.put(x, y, mix(t, '#ffffff', .1))
            for yy in range(8): top.put((y * 1 + 7) % 16, y + yy, mix(t, '#101020', .3))
        bh, bw = {'brick': (5, 8), 'marble': (16, 16), 'ice': (11, 16), 'iron': (16, 16)}[style]
        for F, hh in ((up, 0), (lo, 16)):
            for y in range(16):
                for x in range(16):
                    Y = y + hh; row = Y // bh; xx = (x + (row % 2) * (bw // 2)) % bw; yy = Y % bh
                    b = 3 - (1 if Y > 22 else 0)
                    if yy == bh - 1 or xx == bw - 1: b = 1
                    elif yy == 0 or xx == 0: b += 1
                    if Y == 31: b = 0
                    F.put(x, y, R[max(0, min(5, b))])
            if style == 'marble':
                F.rect(3, 2 if hh == 0 else 0, 10, 14 if hh == 0 else 11, R[2]); F.rect(4, 3 if hh == 0 else 0, 8, 13 if hh == 0 else 10, R[3])
                if hh == 0: F.rect(3, 2, 10, 1, '#e0b048'); F.rect(0, 0, 16, 1, '#e0b048')
                else: F.rect(3, 10, 10, 1, '#e0b048'); F.rect(0, 13, 16, 1, '#a87830')
            if style == 'iron':
                for x, y in ((2, 2), (12, 2), (2, 11), (12, 11)): F.put(x, y, R[5]); F.put(x + 1, y + 1, R[0])
                F.rect(5, 0, 5, 16, R[2]); F.rect(5, 0, 1, 16, R[4]); F.rect(9, 0, 1, 16, R[0])
            if style == 'ice':
                for i in range(5): F.put(4 + i, 9 - i, '#f8f8f8'); F.put(5 + i, 9 - i, R[5])
    elif style == 'root':
        t = mix(c, '#201018', .4); top.rect(0, 0, 16, 16, t)
        for y in range(16):
            for x in range(16):
                if (x * 2 + int(3 * math.sin(y * math.pi / 8))) % 8 == 0: top.put(x, y, mix(t, '#101010', .3))
                elif (x * 2 + int(3 * math.sin(y * math.pi / 8))) % 8 == 2: top.put(x, y, mix(t, '#ffffff', .1))
        for F, hh in ((up, 0), (lo, 16)):
            for y in range(16):
                for x in range(16):
                    Y = y + hh; s = x + 1.6 * math.sin((Y + seed) * math.pi / 8); k = (s % 5.333) / 5.333
                    b = int(5 - k * 4.4) - (1 if Y > 24 else 0)
                    F.put(x, y, R[max(0, min(5, b))])
    elif style == 'plank':
        t = mix(c, '#201018', .5); top.rect(0, 0, 16, 16, t); top.rect(0, 7, 16, 1, mix(t, '#101010', .3)); top.rect(0, 15, 16, 1, mix(t, '#101010', .3))
        for F, hh in ((up, 0), (lo, 16)):
            for y in range(16):
                for x in range(16):
                    b = 3 - (1 if hh else 0) + (1 if x % 8 == 0 else 0) - (2 if x % 8 == 7 else 0)
                    F.put(x, y, R[max(0, min(5, b))])
            if hh == 0: F.rect(0, 0, 16, 3, R[4]); F.rect(0, 3, 16, 1, R[0])
            else: F.rect(0, 11, 16, 4, R[1]); F.rect(0, 11, 16, 1, R[3]); F.rect(0, 15, 16, 1, R[0])
    elif style == 'house':
        t = rgb('#483040'); top.rect(0, 0, 16, 16, t)
        for F, hh in ((up, 0), (lo, 16)):
            F.rect(0, 0, 16, 16, R[4])
            if hh == 0: F.rect(0, 0, 16, 2, '#784830'); F.rect(0, 2, 16, 1, R[2]); dot(F, [(4, 8), (12, 12)], R[3])
            else: F.rect(0, 5, 16, 11, '#a87048'); F.rect(0, 5, 16, 1, '#d8a068'); F.rect(0, 15, 16, 1, '#583028'); [F.rect(x, 7, 1, 8, '#784830') for x in (3, 11)]
    elif style == 'trees':
        # canopy: overlapping leafy balls
        C = Clay(48, 48); 
        for oy in (-16, 0, 16, 32):
            for ox in (0, 16, 32):
                for (x, y, q) in ((4, 3, 6), (12, 7, 6.4), (5, 12, 6)):
                    C.group().ball(ox + x, oy + 16 + y, y * .3 + oy * .2, q, q * .86, 4, R)
        im = C.render(outline=False, ink=mix(R[0], '#101828', .3)); top = im.crop(16, 16, 16, 16)
        for i in range(5):
            x, y = r.randrange(16), r.randrange(16); top.put(x, y, R[5]); top.put(x + 1 if x < 15 else 0, y, R[4])
        up = top.copy(); tr = ramp('#806048', 5); lo.rect(0, 0, 16, 16, mix(R[0], '#081018', .55))
        for y in range(16):
            for x in range(16):
                if y > 9: up.put(x, y, mix(up.get(x, y)[:3] if False else tuple(int(v) for v in up.get(x, y)[:3]), '#101828', (y - 9) * .06))
        for x in range(16):
            h = [5, 6, 6, 5, 3, 4, 5, 6, 6, 5, 4, 3, 4, 5, 5, 4][x]
            for y in range(h): lo.put(x, y, R[1] if y < h - 1 else R[0])
        for x0 in (3, 11):
            for y in range(4, 16):
                w = 4 if y < 13 else 6
                for i in range(w): lo.put(x0 - (1 if w == 6 else 0) + i, y, tr[max(0, 3 - i * 3 // w)] if y > 6 else tr[0])
            for i in range(-1, 6): lo.put(x0 + i, 15, tr[0])
    return top, up, lo


WOB = [0, 0, 1, 1, 0, 0, 1, 0]                    # how a natural cliff's side wanders
RND = [4, 3, 2, 1, 0, 0, 0, 0]                    # and how its corners are rounded off


def wall(name, style, c, edge=None, lip=None):
    """tops (5 states x 4 quarters), fronts (upper/lower x 2 rows x half x end), caps: the narrow top of a wall one or two cells high (half x end).
    Light comes from the upper left: left and back rims are light, the right side is a dark flank."""
    top, up, lo = wall_tex(style, c, sum(map(ord, name))); R = ramp(c, 6)
    lip = lip or (R[5] if style in ('rock', 'ice', 'marble') else R[3]); ink = mix(R[0], INK, .5)
    tree = style == 'trees'; wild = style in ('rock', 'root', 'ice')
    T3 = lambda F, x, y: tuple(int(v) for v in F.get(x, y)[:3])
    side = lambda y: WOB[y % 8] if wild else 0

    def rim(d, right, c0):
        """colour at distance d from the outline"""
        if d == 0: return ink
        if right: return (R[2], R[1], mix(c0, R[1], .45))[d - 1] if d < 4 else c0
        return (lip, mix(c0, lip, .35))[d - 1] if d < 3 else mix(c0, '#181028', .12) if d == 3 else c0

    def tops(st, q):
        im = Canvas(8, 8); qx, qy = q % 2, q // 2; H, V = st in (1, 3), st in (2, 3)
        for y in range(8):
            for x in range(8):
                X = 7 - x if qx else x; Y = 7 - y if qy else y; c0 = T3(top, X + 8 * qx, Y + 8 * qy)
                if tree:
                    d = min(x - 1 - B8[y] if H else 9, y - 1 - B8[x] if V else 9)
                    if st == 3: d = min(d, x + y - 5)
                    if st == 4: d = x + y - 1 if x + y < 3 else 9
                    if d < 0: continue
                    im.put(X, Y, ink if d == 0 else R[4] if d == 1 and not qy else c0); continue
                dh = x - side(Y) if H else 9; dv = y if V else 9
                if st == 3 and wild: dh = min(dh, x - RND[y]); dv = min(dv, y - RND[x])
                if min(dh, dv) < 0: continue
                if st == 4: col = ink if x + y < 1 else rim(max(x, y), qx, c0) if x < 3 and y < 3 else c0
                elif dh <= dv: col = rim(dh, qx, c0)
                else: col = rim(dv, False, c0)
                im.put(X, Y, col)
        return im
    out = [tops(st, q) for st in range(5) for q in range(4)]; ids = {'top': add(out)}

    def front(F, hy, half, end):
        low = F is lo; im = Canvas(8, 8)
        for y in range(8):
            for x in range(8):
                X = 7 - x if half else x; col = T3(F, X + 8 * half, hy + y); Y = hy + y
                if not end: im.put(X, y, col); continue
                if tree:
                    d = x - 1 - B8[y] if not low or Y < 6 else x - 2 - (1 if Y in (9, 10, 14) else 0) - (2 if Y == 15 else 0)
                    if low and Y in (4, 5): d -= Y - 3
                    if d < 0: continue
                    im.put(X, y, ink if d == 0 else col); continue
                d = x - side(y) - ((1 if Y == 14 else 2 if Y == 15 else 0) if low and wild else 0)
                if d < 0: continue
                if d == 0: col = ink
                elif half: col = mix(col, R[0], (.75, .55, .35, .18)[d - 1]) if d < 5 else col
                elif d < 3: col = mix(col, R[5], (.6, .25)[d - 1])
                im.put(X, y, col)
        if F is up and hy == 0 and not tree:
            for x in range(8):
                if im.get(x, 0)[3] and tuple(im.get(x, 0)[:3]) != tuple(rgb(ink)[:3]): im.put(x, 0, lip)
        return im
    fs = [front(F, hy, half, end) for F in (up, lo) for hy in (0, 8) for half in (0, 1) for end in (0, 1)]
    for half in (0, 1):
        for end in (0, 1):
            im = tops(3 if end else 2, half)
            if not tree:
                f = fs[half * 2 + end]
                for y in range(3):
                    for x in range(8): im.a[5 + y, x] = f.a[y, x]
            fs.append(im)
    ids['face'] = add(fs)
    META['wall'][name] = {**ids, 'tree': tree}


def walls():
    wall('cliff', 'rock', '#a88060'); wall('moorc', 'rock', '#988c80'); wall('ashc', 'rock', '#786068'); wall('snowc', 'rock', '#90a0c8', lip='#f0f8f8')
    wall('seac', 'rock', '#b8a088'); wall('trees', 'trees', '#489048'); wall('pines', 'trees', '#2c7058'); wall('gloom', 'trees', '#5c7450'); wall('snowt', 'trees', '#90b0c0')
    wall('d1', 'root', '#a07050'); wall('d2', 'plank', '#c08850'); wall('d3', 'brick', '#609098'); wall('d4', 'iron', '#a06050'); wall('d5', 'ice', '#90b0e0')
    wall('d6', 'marble', '#b0a0c0'); wall('v1', 'brick', '#707098'); wall('cave', 'rock', '#907868'); wall('house', 'house', '#e8d0a0'); wall('hull', 'plank', '#907050')


# ------------------------------------------------------------------ small decorations (16x16, transparent)
def decos():
    META['patch'] = []
    def tall(base, tip, seed):
        """two versions x five edge states (as the wall tops) x four quarters: interlocking blades, the patch has one ragged, rounded outline"""
        out = []; R = ramp(base, 4); sh = mix(R[0], '#102028', .45); r = random.Random(seed); mid = mix(R[0], R[1], .5)
        TOP = (3, 1, 2, 0, 1, 3, 0, 2); BOT = (2, 2, 1, 1, 2, 2, 1, 1); SIDE = (2, 1, 1, 0, 2, 1, 0, 1); ROUND = (5, 3, 2, 1, 0, 0, 0, 0)
        for ver in range(2):
            full = {}
            for k in range(8):
                for n in range(2):
                    root = 7 + 8 * n - (4 if k % 2 else 0) + r.randrange(2); lean = r.randrange(2)
                    for i in range(8):
                        y = (root - i) % 16
                        full[2 * k, y] = tip if i == 7 and not lean else R[2] if i > 1 else mid if i else R[0]
                        full[2 * k + 1, y] = tip if i == 7 and lean else R[1] if i > 2 else R[0] if i < 2 else mid
            for st in range(5):
                for q in range(4):
                    im = Canvas(8, 8); qx, qy = q % 2, q // 2; H, V = st in (1, 3), st in (2, 3)
                    def inside(X, Y):
                        x = 7 - X if qx else X; y = 7 - Y if qy else Y      # distance from the outer sides
                        if H and x < SIDE[(Y + 3 * ver + 5 * qx) % 8]: return False
                        if V and y < (BOT[(X + 2 * ver) % 8] if qy else TOP[(X + 3 * ver) % 8]): return False
                        if st == 3 and (x < ROUND[min(y, 7)] or y < ROUND[min(x, 7)] - 1): return False
                        return not (st == 4 and x + y < 1)
                    for Y in range(8):
                        for X in range(8):
                            if not inside(X, Y):
                                if V and qy and Y > 0 and inside(X, Y - 1): im.put(X, Y, sh)
                                continue
                            c = full.get((X + 8 * qx, Y + 8 * qy), mid)
                            if not qy and V and (Y == 0 or not inside(X, Y - 1)): c = tip
                            elif qy and V and (Y > 6 or not inside(X, Y + 1)): c = R[0]
                            elif H and qx and (X > 6 or not inside(X + 1, Y)): c = mid
                            im.put(X, Y, c)
                    out.append(im)
        return out
    for nm, a in (('tall', ('#50a048', '#b8e070', 1)), ('tallf', ('#3c7c50', '#80b868', 2)), ('tallm', ('#98803c', '#d090d0', 3)), ('tallr', ('#889050', '#d8c880', 4)),
                  ('wheat', ('#d0a040', '#f8e088', 5)), ('talls', ('#90b0c0', '#f0f8f8', 6))):
        META['deco'][nm] = add(tall(*a)); META['patch'].append(nm)
    D = {}
    c = Canvas(16, 16); g = '#386840'
    for x, y in ((3, 13), (5, 12), (8, 14), (11, 12), (13, 13), (6, 6), (12, 5)): c.put(x, y, g); c.put(x, y - 1, '#58a050')
    D['cut'] = c
    c = Canvas(16, 16); c.ellipse(8, 9, 6, 4, '#406080'); D['puddle'] = c
    c = Canvas(16, 16)
    for x, y in ((4, 10), (11, 5)):
        c.ellipse(x, y, 3, 2, '#58a060'); c.put(x + 2, y, '#408050'); c.put(x - 1, y - 1, '#98d088')
    c.put(5, 9, '#f8c0d8'); c.put(4, 8, '#f8f0f8'); D['lily'] = c
    c = Canvas(16, 16); c.ellipse(5, 10, 3.4, 2.6, '#807888'); c.ellipse(5, 9, 2.6, 1.7, '#b0a8b0'); c.ellipse(11, 5, 2, 1.6, '#807888'); c.put(11, 4, '#b0a8b0'); D['stones'] = c
    c = Canvas(16, 16); [c.line(x0, y0, x1, y1, '#e8e0c8') for x0, y0, x1, y1 in ((3, 11, 9, 9), (9, 9, 12, 11), (5, 8, 6, 12))]; D['bones'] = c
    c = Canvas(16, 16); c.stamp(["..o..", ".oyo.", "ooyoo", ".oyo.", "o.o.o"], {'o': '#e88050', 'y': '#f8c070'}, 6, 6); D['star'] = c
    c = Canvas(16, 16); c.stamp([".www.", "wpwpw", "pwpwp", ".ppp."], {'w': '#f8f0e8', 'p': '#e0a8b0'}, 5, 7); D['shell'] = c
    c = Canvas(16, 16); [c.line(8 + int(6 * math.cos(a)), 8 + int(6 * math.sin(a)), 8, 8, '#302838') for a in (.3, 1.4, 2.6, 4, 5.2)]; D['crack'] = c
    fr = []                                                     # shadow of a wall above (1), at the left (2), both (3), above only at the left end (4), x 4 quarters
    for st in range(1, 5):
        for q in range(4):
            c = Canvas(8, 8)
            for y in range(8):
                for x in range(8):
                    X, Y = x + 8 * (q % 2), y + 8 * (q // 2); a = 0
                    if st in (1, 3, 4) and Y < 5 and not (st == 4 and X < Y - 1): a = 110 if Y < 2 else 60
                    if st in (2, 3) and X < 4: a = max(a, 100 if X < 1 else 55)
                    if a: c.put(x, y, '#181030', a)
            fr.append(c)
    META['deco']['shadow'] = add(fr)
    for nm, col in (('mush', '#d05048'), ('mushb', '#8068c0')):
        c = Canvas(16, 16); c.rect(7, 10, 3, 4, '#e8d8c0'); c.ellipse(8, 9, 4, 3, col); c.rect(4, 11, 9, 1, mix(col, INK, .5)); c.put(6, 8, '#f8f0e0'); c.put(9, 7, '#f8f0e0'); D[nm] = c
    c = Canvas(16, 16); c.rect(0, 0, 16, 16, '#606078'); [c.rect(x, 0, 2, 16, '#383850') for x in (3, 7, 11)]; c.frame(0, 0, 16, 16, '#383850'); D['grate'] = c
    for i, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):    # conveyors, 4 frames
        fr = []
        for f in range(4):
            c = Canvas(16, 16); c.rect(0, 0, 16, 16, '#504858')
            for y in range(16):
                for x in range(16):
                    a = (x if dx else y) * (dx + dy); b = abs((y if dx else x) - 7.5)
                    if (a + int(b) - f * 2) % 8 < 2 and b < 6: c.put(x, y, '#d8a048')
                    if b > 6: c.put(x, y, '#302838')
            fr.append(c)
        META['deco']['belt' + 'urdl'[i]] = add(qframes(fr))
    for nm, c in D.items(): META['deco'][nm] = add(quarters(c))


def build():
    grounds(); fringes(); walls(); decos()
    A = len(ANIM); tiles = [ANIM[i][f] for f in range(4) for i in range(A)] + STAT
    # id 0 must be empty: shift everything by one row of blanks inside the animated range is awkward, so store id+1
    rows = (len(tiles) + 31) // 32; im = np.zeros((rows * 8, 256, 4), np.uint8)
    for i, t in enumerate(tiles):
        a = t.a if hasattr(t, 'a') else t.img()
        im[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8] = np.array(t.img().convert('RGBA'))
    Image.fromarray(im).save(os.path.join(OUT, 'tiles.png'), optimize=True)
    fix = lambda v: (v[1] + 1) if v[0] == 'a' else (v[1] + 1 + 4 * A)
    def walk(o):
        if isinstance(o, tuple): return fix(o)
        if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list): return [walk(v) for v in o]
        return o
    M = walk(META); M['anim'] = A
    json.dump(M, open(os.path.join(OUT, 'tiles.json'), 'w'), separators=(',', ':'))
    print('tiles', len(tiles), 'anim', A, im.shape)


if __name__ == '__main__':
    build()
