"""Trees, bushes, rocks, houses and landmarks."""
import random, math
from pix import *

def tree(leaf, trunk='#80583c', seed=1, kind='oak', bare=False, cap=None):
    R = random.Random(seed)
    w, h = (36, 42)
    c = Clay(w, h); L = ramp(leaf, 6); T = ramp(trunk, 5)
    if kind == 'pine':
        c.cone(18, 31, 39.5, 3, 4, 0, T)
        for i, (y0, y1, hw) in enumerate(((21, 35, 14), (12, 27, 11.5), (2, 18, 8.5))):
            c.group()
            c.cone(18, y0 - 2, y1 - 2, 1, hw, 2 + i * 4, L, curve=.1)
            for k in range(-2, 3):
                c.ball(18 + k * hw / 2.6, y1 - 3 + (abs(k) % 2), 6 + i * 4, hw / 4, 3, 4, L)
        im = c.render()
        if cap:
            C = ramp(cap, 4)
            for y in range(h):
                for x in range(w):
                    p = im.get(x, y)
                    if p[3] and not im.get(x, y - 1)[3] and y < 30:
                        for d in range(1, 4 + (x * 7 % 3)):
                            if im.get(x, y + d)[3]: im.put(x, y + d, C[3 if d < 3 else 2])
            for (y0, hw) in ((16, 7), (25, 10)):
                for x in range(int(18 - hw), int(18 + hw)):
                    if (x * 5) % 7 > 2: im.put(x, y0 + (x * 3 % 3), C[3]); im.put(x, y0 + 1 + (x * 3 % 3), C[2])
        return im
    c.cone(18, 24, 39, 3.4, 4.6, 0, T, curve=-.2)
    for a, b in (((15, 38), (11, 40.5)), ((21, 38), (25.5, 40)), ((18, 38), (18, 41))):
        c.limb((*a, 0), (*b, 0), 2, 1.2, T)
    if bare:
        for a, b, r0 in (((18, 26), (18, 10), 3), ((18, 22), (7, 12), 2.4), ((18, 18), (29, 8), 2.2), ((10, 15), (4, 14), 1.4),
                         ((9, 14), (9, 5), 1.4), ((26, 11), (33, 13), 1.3), ((25, 11), (24, 3), 1.3), ((18, 11), (14, 3), 1.4)):
            c.limb((*a, 1), (*b, 1), r0, r0 * .45, T)
        return c.render()
    blobs = [(18, 20, 13, 9), (9, 18, 8, 7.5), (27, 18, 8, 7.5), (12, 10, 8, 7.5), (24, 10, 8, 7.5), (18, 7, 8, 6.5), (18, 14, 9, 8)]
    for i, (x, y, rx, ry) in enumerate(blobs):
        c.group().ball(x + R.uniform(-.8, .8), y, 4 + i, rx, ry, 7, L)
    im = c.render(thr=3)
    for _ in range(60):
        x, y = R.randrange(3, 33), R.randrange(3, 28)
        p = im.get(x, y)
        if p[3] and tuple(int(v) for v in p[:3]) in [tuple(q) for q in L[2:]]:
            i = [tuple(q) for q in L].index(tuple(int(v) for v in p[:3]))
            im.put(x, y, L[max(1, i - 1)]); im.put(x + 1, y, L[max(1, i - 1)])
            im.put(x, y - 1, L[min(5, i + 1)])
    return im

def bush(leaf, berry=None, seed=3, cap=None):
    c = Clay(16, 17); L = ramp(leaf, 6)
    for x, y, r in ((4.5, 10, 4), (11.5, 10, 4), (8, 11, 6), (5.5, 6.5, 4), (10.5, 6.5, 4), (8, 5, 3.6)):
        c.group().ball(x, y, 8 - y / 2, r, r * .95, 4, L)
    im = c.render(thr=1.6)
    R = random.Random(seed)
    for _ in range(12):
        x, y = R.randrange(2, 14), R.randrange(3, 14)
        if im.get(x, y)[3]: im.put(x, y, L[5]); im.put(x, y + 1, L[1])
    if berry:
        for x, y in ((4, 7), (9, 5), (12, 9), (7, 11), (3, 11)): im.put(x, y, berry); im.put(x + 1, y, mix(berry, '#ffffff', .4))
    if cap:
        for x in range(2, 14): im.put(x, 2 + abs(x - 8) // 3, cap); im.put(x, 3 + abs(x - 8) // 3, cap)
    return im

def rock(col, w=16, h=16, crack=False, seed=1):
    c = Clay(w, h); r = ramp(col, 6); k = w / 16
    c.ball(8 * k, 9.6 * k, 0, 7.2 * k, 5.6 * k, 6 * k, r)
    c.ball(6 * k, 7 * k, 2, 4.6 * k, 4.6 * k, 4 * k, r); c.group().ball(11.4 * k, 10.6 * k, 4, 3.6 * k, 3.4 * k, 3 * k, r)
    im = c.render()
    if crack:
        pts = [(8, 3), (7, 6), (9, 8), (7, 10), (9, 13)]
        for a, b in zip(pts, pts[1:]): im.line(int(a[0] * k), int(a[1] * k), int(b[0] * k), int(b[1] * k), INK)
        im.line(int(9 * k), int(8 * k), int(12 * k), int(6 * k), INK); im.line(int(7 * k), int(10 * k), int(4 * k), int(11 * k), INK)
    else:
        im.line(int(5 * k), int(8 * k), int(8 * k), int(9 * k), r[1]); im.line(int(10 * k), int(6 * k), int(12 * k), int(7 * k), r[2])
    return im

def stump():
    c = Clay(20, 17); T = ramp('#80583c', 5); W = ramp('#d0a870', 5)
    c.cone(10, 6, 14, 6, 7.4, 0, T)
    for a, b in (((5, 13), (2, 15)), ((15, 13), (18, 15)), ((10, 14), (10, 16))): c.limb((*a, 0), (*b, 0), 2, 1, T)
    im = c.render()
    im.ellipse(10, 5.6, 6.4, 3.4, W[1]); im.ellipse(10, 5.2, 5.6, 2.8, W[3]); im.ellipse(10, 5.2, 3.2, 1.6, W[2]); im.ellipse(10, 5.2, 1.6, .8, W[4])
    return im

def shingles(im, x0, y0, x1, y1, r, slope=0, step=5):
    for y in range(y0, y1):
        row = (y - y0) // step; k = (y - y0) % step
        t = (y - y0) / max(1, y1 - y0)
        ins = int(slope * (1 - t))
        for x in range(x0 + ins, x1 - ins):
            col = (x + (row % 2) * 3) % 6
            v = 3 if k == 0 else 1 if k == step - 1 else 2
            if col == 0 and k > 0: v = 1
            if t < .12: v = min(4, v + 1)
            if x < x0 + ins + 2: v = min(4, v + 1)
            if x > x1 - ins - 3: v = max(0, v - 1)
            im.put(x, y, r[v])

def wallfill(im, x, y, w, h, r, style):
    for j in range(h):
        for i in range(w):
            v = 3
            if style == 'plaster': v = 3 if (i * 7 + j * 13) % 23 else 2
            elif style == 'log': v = [3, 4, 2, 1][j % 4]
            elif style == 'brick': v = 1 if j % 4 == 3 or (i + (j // 4 % 2) * 4) % 8 == 0 else 3 + ((i // 8 + j // 4) % 3 == 0)
            elif style == 'plank': v = 1 if i % 5 == 0 else 3 if i % 5 != 1 else 4
            elif style == 'stone': v = 1 if j % 6 == 5 or (i + (j // 6 % 2) * 5) % 10 == 0 else 2 + ((i // 10 + j // 6) % 2)
            if j < 3: v = max(0, v - 2)
            elif j > h - 3: v = max(1, v - 1)
            im.put(x + i, y + j, r[min(v, len(r) - 1)])

def window(im, x, y, lit=True, w=9, h=9):
    im.rect(x - 1, y - 1, w + 2, h + 2, '#583828'); im.rect(x, y, w, h, '#f8d878' if lit else '#486888')
    im.rect(x, y, w, 2, '#f8f0c0' if lit else '#80a8c0')
    im.rect(x + w // 2, y, 1, h, '#583828'); im.rect(x, y + h // 2, w, 1, '#583828'); im.rect(x - 2, y + h + 1, w + 4, 2, '#a87848')

def house(W, roof, wall, style, door=None, chimney=True, H=26, RH=34, wins=True, sign=None, lit=True, snow=False):
    """W px wide. door = x of door centre. Bottom of image is the front wall's foot."""
    im = Canvas(W + 8, RH + H + 6 + 8); R = ramp(roof, 5); B = ramp(wall, 5)
    top = 8; x0 = 4
    if chimney:
        C = ramp('#a07860', 5); cx = x0 + W - 20
        im.rect(cx - 1, 0, 12, 16, INK); wallfill(im, cx, 1, 10, 15, C, 'brick'); im.rect(cx - 1, 0, 12, 3, C[4]); im.rect(cx - 1, 3, 12, 1, INK)
    wy = top + RH
    im.rect(x0 + 1, wy - 2, W - 2, H + 4, INK); wallfill(im, x0 + 2, wy, W - 4, H + 1, B, style)
    P = ramp('#80583c', 5)
    for x in (x0 + 2, x0 + W - 5): im.rect(x, wy, 3, H + 1, P[2]); im.rect(x, wy, 1, H + 1, P[3])
    im.poly([(x0 + 6, top - 1), (x0 + W - 6, top - 1), (x0 + W + 4, wy + 5), (x0 - 4, wy + 5)], INK)
    shingles(im, x0 - 3, top, x0 + W + 3, wy + 3, R, 9)
    im.rect(x0 - 2, wy + 2, W + 4, 2, R[1]); im.rect(x0 + 7, top - 1, W - 14, 3, R[4]); im.rect(x0 + 7, top + 2, W - 14, 1, R[1])
    if snow:
        for x in range(x0 + 5, x0 + W - 5):
            for y in range(top - 2, top + 9 + (x * 5 % 7 > 3) * 2 + (x // 9 % 2) * 3): im.put(x, y, '#e8f0f8' if y < top + 7 else '#b8c8e0')
        for x in range(x0 - 3, x0 + W + 3): im.put(x, wy + 1, '#e8f0f8'); im.put(x, wy, '#e8f0f8'); im.put(x, wy + 2 + (x % 5 == 0), '#b8c8e0')
    foot = wy + H + 1
    if door is not None:
        dx = x0 + door - 8
        im.rect(dx - 1, foot - 21, 18, 21, P[0]); im.rect(dx + 1, foot - 19, 14, 19, '#281c28')
        im.rect(dx - 2, foot - 22, 20, 3, P[3]); im.rect(dx - 2, foot - 19, 20, 1, P[0])
    if wins:
        for x in range(x0 + 9, x0 + W - 14, 17):
            if door is None or abs(x + 4 - (x0 + door)) > 14: window(im, x, wy + 8, lit)
    if sign:
        sx = x0 + door + 11; im.rect(sx, wy + 5, 13, 12, INK); im.rect(sx + 1, wy + 6, 11, 10, '#d0a870'); im.rect(sx + 1, wy + 6, 11, 1, '#f0d098')
        SG = {'bell': ['...kk...', '..kyyk..', '..kyyk..', '.kyyyyk.', '.kyyyyk.', 'kkkkkkkk', '...kk...'],
              'coin': ['..kkkk..', '.kyyyyk.', 'kyykkyyk', 'kyykyyyk', 'kyykkyyk', '.kyyyyk.', '..kkkk..'],
              'anvil': ['........', 'kkkkkkk.', '.kkkkkkk', '...kkk..', '...kkk..', '..kkkkk.', '........'],
              'kite': ['...kk...', '..krrk..', '.krrrrk.', '..krrk..', '...kk...', '...k....', '..kk....'],
              'star': ['...kk...', '...kk...', 'kkkyykkk', '.kyyyyk.', '..kyyk..', '.kk..kk.', '.k....k.'],
              'bed': ['........', 'k.......', 'kwwkkkkk', 'kwwbbbbk', 'kkkkkkkk', 'k......k', '........']}
        im.stamp(SG[sign], {'k': '#483028', 'y': '#e8b030', 'r': '#c84838', 'w': '#f8f0e0', 'b': '#5878b0'}, sx + 2, wy + 8)
    return im.crop(0, 0, W + 8, foot)

def windmill(f, stopped=False):
    im = Canvas(72, 88); c = Clay(72, 88); B = ramp('#e0d0b0', 5); R = ramp('#4a6aa0', 5)
    c.cone(36, 34, 86, 13, 19, 0, B); im = c.render()
    for y in range(40, 86, 7):
        for x in range(14, 60):
            if im.get(x, y)[3] and (x + y) % 5: im.put(x, y, B[2])
    c = Clay(72, 88); c.cone(36, 14, 37, 2, 17, 0, R, curve=.12); im.blit(c.render())
    window(im, 32, 48, True, 8, 9)
    im.rect(28, 66, 17, 20, '#483028'); im.rect(30, 68, 13, 18, '#281c28'); im.rect(27, 64, 19, 3, '#a87848')
    W, D = '#f0e8d0', '#80583c'
    for k in range(4):
        a = math.radians(f * 22.5 + k * 90 + 10)
        dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
        cx, cy = 36, 33
        quad = [(cx + dx * 8, cy + dy * 8), (cx + dx * 31, cy + dy * 31), (cx + dx * 31 + nx * 8, cy + dy * 31 + ny * 8), (cx + dx * 8 + nx * 6, cy + dy * 8 + ny * 6)]
        im.poly(quad, W)
        for t in (12, 18, 24, 30): im.line(int(cx + dx * t), int(cy + dy * t), int(cx + dx * t + nx * 7), int(cy + dy * t + ny * 7), '#b8a888')
        im.line(int(cx), int(cy), int(cx + dx * 32), int(cy + dy * 32), D, 2)
        im.line(int(quad[1][0]), int(quad[1][1]), int(quad[2][0]), int(quad[2][1]), D); im.line(int(quad[2][0]), int(quad[2][1]), int(quad[3][0]), int(quad[3][1]), D)
    im.ellipse(36, 33, 4, 4, INK); im.ellipse(35.6, 32.6, 3, 3, '#e0a838')
    return im

def tower(f, col='#e8e8f0', band='#b84840', lit=True):
    """lighthouse"""
    c = Clay(44, 100); B = ramp(col, 5); D = ramp(band, 5); G = ramp('#6a7088', 5)
    c.cone(22, 34, 98, 11, 17, 0, B); c.cone(22, 46, 60, 12, 13.6, .5, D); c.cone(22, 72, 86, 14.2, 15.8, .5, D)
    c.group().cone(22, 30, 36, 14, 14, 4, G); c.group().cone(22, 14, 31, 8, 8, 2, ramp('#f8d878' if lit else '#7088a0', 4)); c.group().cone(22, 3, 15, 1, 11, 5, D)
    im = c.render(); im.rect(16, 81, 13, 17, '#483028'); im.rect(18, 83, 9, 15, '#281c28')
    for x in (17, 22, 27): im.rect(x, 16, 1, 14, G[1])
    if lit: im.ellipse(22, 23, 3 + f, 4 + f, '#f8f8e0')
    return im

def dome():
    c = Clay(80, 74); B = ramp('#8890a8', 5); D = ramp('#4a6890', 6)
    c.cone(40, 40, 73, 34, 36, 0, B); c.group().ball(40, 40, 2, 33, 32, 30, D, clip=lambda x, y: y < 41)
    c.group().cone(40, 37, 43, 36, 36, 6, B); im = c.render()
    im.poly([(44, 9), (52, 11), (56, 38), (46, 38)], INK); im.poly([(46, 11), (51, 13), (54, 37), (48, 37)], '#181830')
    im.line(49, 28, 60, 8, '#e0b050', 4); im.line(48, 28, 59, 8, '#f8e8a0', 1)
    for y in range(48, 72, 6):
        for x in range(5, 76):
            if im.get(x, y)[3] and x % 9: im.put(x, y, B[1])
    im.rect(32, 52, 17, 21, '#483028'); im.rect(34, 54, 13, 19, '#201828'); window(im, 14, 52); window(im, 58, 52)
    return im

def wreck():
    c = Clay(128, 76); H = ramp('#705040', 6); D = ramp('#a88860', 5)
    c.slab([(6, 34), (22, 66), (108, 70), (124, 28), (112, 38), (24, 42)], 4, H, n=(0, .5, .8)); im = c.render()
    for y in range(36, 70, 6):
        for x in range(8, 122):
            if im.get(x, y)[3]: im.put(x, y, H[1]); im.put(x, y + 1, H[4])
    im.poly([(6, 33), (24, 41), (112, 37), (124, 27), (110, 30), (24, 33)], D[2])
    for x in range(26, 112, 7): im.line(x, 33, x + 1, 39, D[1])
    M = ramp('#806048', 5)
    im.line(44, 36, 36, 2, M[1], 5); im.line(43, 36, 35, 2, M[3], 2); im.line(22, 16, 58, 8, M[2], 3)
    im.poly([(24, 18), (40, 14), (42, 28), (34, 24), (28, 30)], '#b8b0a0'); im.poly([(28, 20), (38, 16), (39, 24)], '#d8d0c0')
    im.line(84, 37, 90, 20, M[1], 5); im.line(84, 37, 89, 20, M[3], 2)
    im.poly([(60, 48), (76, 46), (80, 58), (70, 69), (58, 68), (56, 58)], '#180f18')
    for x, y in ((57, 50), (78, 52), (62, 47), (74, 66)): im.line(x, y, 68, 58, H[2])
    for x, y in ((14, 50), (100, 60), (110, 48), (36, 62)): im.ellipse(x, y, 2.5, 2, '#d8d0c0'); im.put(x, y, INK)
    for x in range(10, 120):
        n = 66 + int(3 * math.sin(x / 9)); 
        for y in range(n + (x < 22) * -14 * (x < 14), 76):
            if im.get(x, y)[3]: im.put(x, y, mix(H[1], '#d8c088', .6))
    return im.outline()

def well():
    c = Clay(28, 32); S = ramp('#9890a0', 5); R = ramp('#b05840', 5)
    c.cone(14, 19, 30, 11, 11.5, 0, S); im = c.render(); im.ellipse(14, 19, 11, 4.4, S[3]); im.ellipse(14, 19, 8.6, 3, '#182040'); im.ellipse(14, 20, 5, 1.4, '#4878b8')
    for y in (23, 27): 
        for x in range(4, 25): 
            if im.get(x, y)[3] and x % 6: im.put(x, y, S[1])
    for x in (4, 22): im.rect(x, 7, 3, 14, '#80583c'); im.rect(x, 7, 1, 14, '#b08858')
    im.poly([(5, 1), (23, 1), (28, 10), (0, 10)], INK); shingles(im, 1, 2, 27, 9, R, 4, 4)
    return im

def main():
    X = {'oak': tree('#58a048'), 'oak2': tree('#6cb050', seed=9), 'dark': tree('#387850', seed=4), 'gold': tree('#d09838', seed=5), 'rust': tree('#c06038', seed=6),
         'grey': tree('#8890a0', '#605868', seed=7), 'pine': tree('#38785c', kind='pine'), 'spine': tree('#407868', kind='pine', cap='#e8f0f8'),
         'bare': tree('#000000', '#786860', bare=True), 'ash': tree('#000000', '#585060', bare=True)}
    sheet('tree', {k: (0, [v]) for k, v in X.items()}, ox=18, oy=40, colors=16)
    X = {'green': bush('#58a848'), 'berry': bush('#489048', '#d83848'), 'marsh': bush('#80904c'), 'moor': bush('#987098', '#e8a0e0'), 'ash': bush('#806858'), 'snow': bush('#407868', cap='#e8f0f8'),
         'rock': rock('#9890a0'), 'rockm': rock('#a89078'), 'rocka': rock('#786870'), 'rocks': rock('#a0b0c8'), 'crack': rock('#a89078', crack=True)}
    sheet('bush', {k: (0, [v]) for k, v in X.items()}, ox=8, oy=14, colors=16)
    big = {k: rock(c, 32, 30, crack=q) for k, c, q in (('rock', '#9890a0', 0), ('crack', '#a89078', 1), ('ice', '#90c0e0', 0), ('ash', '#786870', 0))}
    sheet('boulder', {k: (0, [v]) for k, v in big.items()}, ox=16, oy=28)
    sheet('stump', {'idle': (0, [stump()])}, ox=10, oy=15)
    HS = {'workshop': house(80, '#4a78b0', '#e8d8b8', 'plaster', 40, sign='bell'),
          'salt1': house(64, '#4a78b0', '#e0d0c0', 'plaster', 32), 'salt2': house(64, '#c06048', '#e8dcc0', 'plank', 20),
          'maud': house(80, '#507888', '#d8d8d8', 'stone', 40, sign='star'), 'shop': house(64, '#d09038', '#e8d8b8', 'plaster', 28, sign='coin'),
          'log1': house(64, '#508050', '#a87850', 'log', 32), 'log2': house(80, '#687838', '#a07048', 'log', 26, sign='bed'),
          'gale1': house(64, '#8868a8', '#e0d8c0', 'plaster', 32), 'gale2': house(80, '#a05880', '#d8c8a8', 'plank', 40, sign='kite'),
          'kiln1': house(64, '#786878', '#c07050', 'brick', 32), 'kiln2': house(96, '#605868', '#b86848', 'brick', 48, sign='anvil'),
          'snow1': house(64, '#486898', '#a08878', 'log', 32, snow=True), 'snow2': house(80, '#785878', '#a0a0b0', 'stone', 40, snow=True, sign='bed')}
    for k, v in HS.items(): sheet('h_' + k, {'idle': (0, [v])}, ox=v.w // 2, oy=v.h, colors=16)
    sheet('windmill', {'idle': (8, [windmill(f) for f in range(4)]), 'stop': (0, [windmill(0)])}, ox=36, oy=86, colors=16)
    sheet('lighthouse', {'idle': (3, [tower(0), tower(1)]), 'off': (0, [tower(0, lit=False)])}, ox=22, oy=98, colors=16)
    sheet('dome', {'idle': (0, [dome()])}, ox=40, oy=73, colors=16)
    sheet('wreck', {'idle': (0, [wreck()])}, ox=64, oy=72, colors=16)
    sheet('well', {'idle': (0, [well()])}, ox=14, oy=29, colors=16)
if __name__ == '__main__':
    main(); save_meta(); print('nature ok')
