"""The still pictures of the story, 432x240. The game shows their middle: always 240x160 (x 96 to 335, y 40 to 199), at most about 400x180;
the text box covers the bottom third of that, so what matters lies between y 40 and y 146. Build: python tools/art/stories.py [name ...]"""
import sys
import numpy as np
from draw import Pic
from pix import Canvas, sheet, save_meta, rgb, snap

W, H = 432, 240


class Scene(Pic):
    """a Pic of the full size, with skies, seas and light"""
    def __init__(self, pal): super().__init__(W, H, pal); self.light = []

    def bands(self, y0, y1, steps, on=None):
        """steps: [(y, letter)] from the top; two neighbours meet in three rows of loose dots, set by hand-like rule"""
        for i, (y, c) in enumerate(steps):
            end = steps[i + 1][0] if i + 1 < len(steps) else y1
            m = np.zeros((H, W), bool); m[max(y, y0):end] = True
            for r, (step, off) in enumerate(((8, 0), (4, 2), (2, 1))):
                yy = y - 3 + r
                if i and y0 <= yy < y1: m[yy, off::step] = True
            self.a[m if on is None else m & on] = c
        return self

    def dash(self, c, cells, on=''):
        """cells: [(x, y, length)], flat strokes one pixel high with nothing round them"""
        for x, y, n in cells:
            for i in range(int(n)):
                if 0 <= x + i < W and 0 <= y < H and (not on or self.a[y, x + i] in on): self.a[y, x + i] = c
        return self

    def glow(self, x, y, r, col, share, flat=1., on=None):
        """light in clear steps: the inner disc takes `share` of the colour, the ring round it half of that"""
        self.light.append((x, y, r, rgb(col), share, flat, on)); return self

    def paint(self):
        """the letters as colours, with the light laid over them"""
        out = np.zeros((H, W, 3)); yy, xx = np.mgrid[:H, :W]
        for k in np.unique(self.a): out[self.a == k] = rgb(self.pal[k])
        base = self.a.copy()
        for x, y, r, col, share, flat, on in self.light:
            d = np.hypot(xx + .5 - x, (yy + .5 - y) * flat) / r
            for lim, s, dots in ((1., share * .5, True), (.72, share * .5, False), (.42, share * .5, False)):
                m = (d < lim) & ~np.isin(base, list('kFrMNLlBYyi')) if on is None else (d < lim) & on
                if dots: m &= (xx + yy) % 2 == 0
                out[m] += (np.array(col) - out[m]) * s
        out = np.minimum(248, (out + 4) // 8 * 8).astype(np.uint8)
        c = Canvas(W, H); c.a[..., :3] = out; c.a[..., 3] = 255
        return c


def down(m, n):
    o = np.zeros_like(m); o[n:] = m[:H - n] if n else m; return o


# ---------------------------------------------------------------- the island of Carrow
DUSK = {'0': '#201848', '1': '#302060', '2': '#483078', '3': '#704080', '4': '#a05080', '5': '#d06c70', '6': '#f09468', '7': '#f8bc70', '8': '#f8e098',
        'c': '#583878', 'C': '#c06078', 'D': '#f8a878',                                      # clouds: body, lit belly, lit rim
        'a': '#e09878', 'b': '#b06c80', 'd': '#785090', 'e': '#503c80', 'f': '#383070', 'g': '#282458', 'h': '#1c1a44',      # sea, far to near
        'k': '#201838', 'G': '#a8b060', 'm': '#78985c', 'n': '#507850', 'o': '#345850', 'O': '#28404c',                 # land, light to dark
        'R': '#c89080', 'r': '#906470', 'q': '#604868', 'Q': '#403054', 's': '#e8c090', 'S': '#c09078', 'w': '#f8e8d0',
        'T': '#6c9058', 't': '#406850', 'u': '#2c4848', 'p': '#e0b888', 'P': '#b08870',
        'E': '#d8a868', 'F': '#a86058', 'B': '#f8f0b0', 'Y': '#f8c848', 'y': '#c08030', 'i': '#784828', 'l': '#f8a848',
        'M': '#c8b0a8', 'N': '#907c90', 'L': '#605070', 'j': '#5078a0'}
SHORE = ('....k....', '...kFk...', '..kFFrk..', '.kFFFrrk.', 'kFFFFrrrk', 'kkkkkkkkk', '.kMlllLk.', '.kMlYlLk.', '.kMBYylk.', '.kMBYylk.', '.kBYYyik.', '.kkkikkk.',
         '.kMlllLk.', '.kMNlNLk.', 'kMNNNNLLk', 'kkkkkkkkk')
MERCY = ('......k......', '......k......', '.....kFk.....', '....kFFrk....', '...kFFFrrk...', '..kFFFFrrrk..', '.kFFFFFrrrrk.', '.kkkkkkkkkkk.', '..kMlllllLk..',
         '..kMllYllLk..', '..kMlBYylLk..', '..kMlBYylLk..', '..kMBYYyyLk..', '..kMBYYyyLk..', '..kkkkikkkk..', '..kMlllllLk..', '..kMNNNLLLk..', '..kMNkkkLLk..',
         '..kMNkkkLLk..', '.kMNNkkkLLLk.', '.kkkkkkkkkkk.')
BELLS = [(140, 88), (143, 122), (214, 128), (287, 121), (299, 91)]          # left upper corner of each belfry on the shore
TOP = ('106,113! 113,109 121,111 126,104 136,101 150,102 158,97 176,95 190,97 230,95 246,92 262,95 274,93 290,97 304,100 318,102 326,108! 317,112 321,117 '
       '316,123 306,125 303,133 288,137 274,133 264,137! 255,131 243,133 238,141 226,144 212,142 203,145! 196,136 184,133 174,137 166,135 160,140! 148,138 134,136 '
       '131,128 121,127 116,120 ')


def puff(s, x, y, big=False):
    s.rows(x, y, ('..uuuu..', '.uTGTtu.', 'uTGTttuO', 'uTTtttuO', 'uTttuuuO', '.uuuuuO.', '..OOOO..') if big else ('.uuu.', 'uGTtu', 'uTtuO', 'uttuO', '.OOO.'))


def hut(s, x, y): s.rows(x, y, ('..kkkk..', '.kFFFrk.', 'kFFFFrrk', 'kkkkkkkk', '.kMMNLk.', '.kMkNLk.', '.kkkkkk.'))


def island(s):
    top = s.mask(TOP); body = top.copy()
    for d in range(1, 9): body |= down(top, d)
    foot = down(body, 1) | down(body, 2)
    for pts in ('238,140 246,134 256,133 266,139 262,150 246,152 236,149', '170,136 180,134 192,137 200,144 192,150 176,149 166,145', '312,112 322,112 330,117 326,126 314,126'):   # coves with a beach
        m = s.mask(pts) & ~top; body &= ~m; s.a[m] = 's'; s.a[m & ~down(m, 3)] = 'S'; foot = (foot & ~m) | (down(m, 1) & ~m & ~body) | (down(m, 2) & ~m & ~body)
    s.a[foot & ~body & (s.a != 's') & (s.a != 'S')] = 'w'
    sand = s.a == 's'                                                           # low rock behind each beach, wet sand before the water
    s.a[sand & (down(top, 3) | down(top, 4))] = 'q'; s.a[sand & (down(top, 1) | down(top, 2))] = 'r'
    for x, y in ((98, 118), (333, 113), (277, 146)):                             # stacks standing off the shore
        s.rows(x, y - 9, ('...kk...', '..kRrk..', '..kRrk..', '.kRRrqk.', '.kRrrqk.', '.kRrqQk.', 'kRRrqQQk', 'kRrrqQQk', '.wwwwww.'))
    cliff = body & ~top & ~np.isin(s.a, ['s', 'S'])
    facet = 'RrrqqRRrqQrrqRrqqQRrqrRrrqQq'                                      # the rock face in upright slabs, light on their left sides
    ys = np.argmax(cliff, 0)
    for x in range(W):
        for y in np.nonzero(cliff[:, x])[0]:
            c = facet[(x + (y - ys[x]) // 4) % len(facet)]
            s.a[y, x] = 'Q' if y - ys[x] >= 7 and c != 'R' else c
    s.a[top] = 'm'
    rim = top & ~down(top, 1); s.a[rim] = 'G'
    lip = top & ~np.roll(top, -1, 0); s.a[lip] = 'n'
    # meadows, moor and shade
    s.fill('G', '112,116 124,108 146,104 160,106 150,112 128,118', top); s.fill('n', '262,102 300,106 318,114 306,121 280,116 262,110', top)
    s.fill('n', '170,120 200,118 236,121 262,124 250,131 214,129 184,130', top); s.fill('G', '232,132 248,128 262,130 250,134', top)
    # fields
    for i, x in enumerate((236, 243, 250, 257)): s.fill('pGPm'[i], f'{x},124! {x + 6},124! {x + 9},131! {x + 3},131!', top)
    # the hill: three shoulders one over the other, each lit on its left
    s.fill('o', '158,117 172,104 184,97 200,92 232,92 252,98 268,109 276,118 250,122 214,124 180,122', None)
    s.fill('n', '158,117 172,104 184,97 200,92 226,92 240,102 246,116 232,122 206,123 180,121', None)
    s.fill('m', '160,116 173,104 185,97 200,92 214,93 218,104 208,117 186,120', None)
    s.fill('G', '172,107 186,97 200,93 202,97 190,103 178,113', None)
    s.fill('O', '184,96 196,82 205,74 216,70 229,74 238,83 250,97 238,102 214,105 196,102', None)
    s.fill('n', '184,96 196,82 205,74 216,70 224,73 228,86 226,101 212,104 196,101', None)
    s.fill('m', '185,96 196,83 205,75 215,71 215,82 206,95 196,100', None); s.fill('G', '193,88 205,76 211,74 206,83 197,92', None)
    for x, y in ((224, 82), (233, 89), (189, 97)): s.rows(x, y, ('..RRq..', '.RRrqq.', 'RRrrqQq', 'rrqqQQ.', '.qQQ...'))
    # the way up to the bell
    s.stroke('p', '205,139 200,130 208,124 224,119 222,113 206,110 200,104 210,99 219,94 216,88 211,84 215,78', 3.2, 1.2)
    wood = [(157, 99, 0), (163, 98, 1), (171, 98, 1), (150, 102, 1), (158, 102, 1), (166, 102, 1), (174, 102, 1), (153, 106, 1), (161, 106, 1), (169, 106, 1), (177, 107, 0), (149, 110, 0),
            (157, 110, 1), (165, 110, 1), (173, 111, 0), (163, 115, 0), (245, 102, 0), (250, 104, 1), (258, 106, 1), (254, 108, 1), (263, 110, 0), (272, 124, 1), (279, 125, 0), (267, 128, 1),
            (190, 126, 0), (184, 128, 1), (296, 109, 0), (300, 111, 0), (124, 107, 0), (182, 100, 0)]
    for x, y, b in sorted(wood, key=lambda q: q[1]): puff(s, x, y, b)
    rng = np.random.default_rng(5)                                               # tufts of grass on the open land
    for x, y in zip(rng.integers(112, 320, 150), rng.integers(97, 138, 150)):
        if (s.a[y, x:x + 3] == 'm').all(): s.rows(x, y, (('G.G', '.n.') if rng.random() < .6 else ('nnn',)))
    for x, y in ((222, 121), (184, 122), (273, 110), (281, 114), (122, 113)): hut(s, x, y)
    for x, y in BELLS: s.rows(x, y, SHORE)
    s.rows(209, 51, MERCY)
    return foot


def sea(s, y0, steps, seed, bright, dark, still=False):
    s.bands(y0, H, steps)
    rng = np.random.default_rng(seed)
    for y in range(y0 + 2, H - 2):                                              # flat strokes, short and close far off, long and loose near by
        near = (y - y0) / (H - y0); n = int(9 - 6 * near)
        if still and y % 5: continue
        for x in rng.integers(0, W, n): s.dash(dark if rng.random() < .55 else bright, [(int(x), y, 2 + int(rng.integers(0, 3 + int(14 * near))))])


CLOUDS = (('0,37! 20,33 46,34 60,30 84,31 98,35 122,36 140,40! 96,41 40,42 0,43!', 'c'), ('60,60! 82,56 96,57 108,53 130,54 142,58 166,61! 130,63 84,63', 'C'),
          ('432,30! 404,27 384,29 366,25 344,28 330,32 300,35! 340,38 390,38 432,40!', 'c'), ('300,56! 322,52 340,53 352,49 372,51 388,55 420,58! 380,61 330,60', 'C'),
          ('10,76! 34,73 58,74 84,77! 50,79', 'D'), ('330,74! 356,71 384,72 412,75! 370,77', 'D'), ('190,30! 214,27 236,28 262,31! 226,33', 'c'))
LIT = {'c': 'C', 'C': 'D', 'D': '8'}


def clouds(s, birds=True):
    for p, c in CLOUDS:
        m = s.mask(p); s.a[m] = c
        s.a[m & ~np.roll(m, -1, 0)] = LIT[c]                                    # the sun is under the horizon: it lights them from below
    for x, y in ((118, 46), (131, 49), (296, 44)) if birds else (): s.rows(x, y, ('k...k', '.k.k.', '..k..'))


UP = {'b': 'a', 'd': 'b', 'e': 'd', 'f': 'e', 'g': 'f'}


def ripple(s, x, y, rs):
    """rings on the sea, seen flat: each stroke one step lighter than the water"""
    yy, xx = np.mgrid[:H, :W]; d = np.hypot(xx - x, (yy - y) * 3.2); b = s.a.copy()
    for r in rs:
        m = (abs(d - r) < 1.7) & ((xx // 6 + yy) % 5 != 0)
        for k, v in UP.items(): s.a[m & (b == k)] = v


def island_scene(pal, phase=None):
    s = Scene(pal)
    s.bands(0, 94, [(0, '0'), (20, '1'), (36, '2'), (48, '3'), (59, '4'), (68, '5'), (77, '6'), (84, '7'), (90, '8')])
    clouds(s, phase is not None)
    for x, y in ((66, 14), (110, 8), (158, 18), (208, 10), (276, 16), (322, 9), (372, 17), (30, 22), (404, 12), (240, 20)): s.a[y, x] = 'M'
    sea(s, 94, [(94, 'a'), (97, 'b'), (105, 'd'), (120, 'e'), (144, 'f'), (176, 'g'), (212, 'h')], 3, 'd', 'f', phase is None)
    if phase is not None:
        for x, y in BELLS: ripple(s, x + 4, y + 20, [q + phase * 6 for q in (34, 58, 82, 106)])
    under = down(s.mask(TOP), 17); yy, xx = np.mgrid[:H, :W]
    s.a[under & ((yy < 152) | ((xx // 7 + yy) % 3 > 0))] = 'g'                    # the island's own dark on the water
    island(s)
    return s


def story_bells():
    """four frames: the rings of sound run out over the listening sea"""
    out = []
    for k in range(4):
        s = island_scene(DUSK, k)
        for x, y in BELLS: s.glow(x + 4.5, y + 9, 17, '#f8c060', .5)
        s.glow(215.5, 62, 24, '#f8d070', .5); out.append(s)
    return out


def quiet(pal):
    """the same colours with the life gone out of them"""
    lo, mid, hi = np.array(rgb('#141428')), np.array(rgb('#586078')), np.array(rgb('#c0c8d0')); out = {}
    for k, c in pal.items():
        c = np.array(rgb(c), float); v = (c @ (.3, .59, .11)) / 255
        g = lo + (mid - lo) * v / .5 if v < .5 else mid + (hi - mid) * (v - .5) / .5
        out[k] = snap((g * .74 + c * .26) * .92)
    out.update({'l': snap('#303048'), 'Y': snap('#686c80'), 'B': snap('#808898'), 'y': snap('#484c60'), 'i': snap('#282c40'),
                '(': snap('#b0b8c0'), '[': snap('#949cac'), ')': snap('#7c8498'), ']': snap('#606880'), 'W': snap('#f0f0d0'), 'v': snap('#a8c0b8')})
    return out


def fog(s, y, lumps, foot, fade=8):
    """a bank of fog: lumps (x, radius, lift) on the line y, lit along their upper left; below `foot` rows it thins out into the sea in strokes"""
    yy, xx = np.mgrid[:H, :W]
    for x, r, up in lumps:
        d = np.hypot(xx + .5 - x, (yy + .5 - (y - up)) * 1.8); m = (d < r) & (yy < y + foot)
        e = np.hypot(xx + .5 - x - 2.2, (yy + .5 - (y - up) - 2.) * 1.8)
        s.a[m] = '['; s.a[m & (e >= r - 1.2) & (yy < y - up + 1)] = '('
        f = np.hypot(xx + .5 - x + r * .3, (yy + .5 - (y - up) + r * .4) * 1.8); s.a[m & (f > r * 1.02)] = ')'
    x0, x1 = min(x - r for x, r, _ in lumps), max(x + r for x, r, _ in lumps); rng = np.random.default_rng(int(y + x0) % 997)
    for k in range(foot + fade):
        yk = y + k - 1; inset = 3 + k * 2.4
        for x in range(int(x0 + inset), int(x1 - inset), 1):
            if 0 <= x < W and yk < H and (k < foot or ((x // 7 + yk * 3 + (x // 23)) % 5) >= 1 + (k - foot) // 2): s.a[yk, x] = ')' if k < foot else ']'


WAITING = [(118, 150), (141, 158), (204, 156), (222, 163), (300, 152), (318, 160), (168, 168), (262, 169), (92, 160), (346, 156)]          # the small lights that no tide takes


def story_silent():
    """one frame: nothing moves any more"""
    s = island_scene(quiet(DUSK))
    fog(s, 100, [(20, 17, 0), (44, 14, 3), (66, 16, 1), (88, 12, 0), (106, 9, 0)], 2, 3)
    fog(s, 101, [(326, 9, 0), (344, 14, 1), (368, 17, 3), (394, 15, 0), (420, 18, 2)], 2, 3)
    fog(s, 132, [(10, 20, 2), (38, 18, 5), (64, 20, 2), (90, 17, 4), (110, 14, 1), (128, 10, -1)], 3, 7)
    fog(s, 134, [(312, 10, 0), (330, 15, 2), (354, 19, 4), (382, 18, 1), (410, 21, 4)], 3, 7)
    for x, y in WAITING: s.rows(x - 1, y - 2, ('.v.', 'vWv', '.v.')); s.dash('v', [(x - 1, y + 3, 3)])
    fog(s, 153, [(150, 9, 0), (166, 13, 2), (186, 11, 0), (232, 10, 0), (250, 15, 3), (272, 12, 1), (290, 8, 0)], 2, 7)
    for x, y in WAITING: s.glow(x + .5, y - .5, 7, '#c8d8c0', .4)
    return s


NIGHT = {'0': '#101030', '1': '#181840', '2': '#202458', '3': '#303070', '4': '#484088', '5': '#705098', '6': '#a868a0', '7': '#d88898', '8': '#f0b8a0',
         'a': '#b87898', 'b': '#705090', 'd': '#483c80', 'e': '#303068', 'f': '#202458', 'g': '#181c48', 'h': '#101438', 'M': '#a8a8d0', 'm': '#585890',
         'W': '#f8f8e0', 'w': '#f8e8a0', 'y': '#e8b868', 'o': '#a87868', 'O': '#605078',                     # the lights and what they throw on the water
         'k': '#0c0c24', 'S': '#8c7890', 's': '#584c70', 'q': '#383458', 'Q': '#242444',                      # strand
         'A': '#a85868', 'B': '#683858', 'C': '#402448', 'D': '#5880a0', 'E': '#345078', 'F': '#203058', 'G': '#a08868', 'H': '#685058', 'I': '#403048',
         'J': '#d0c0c0', 'K': '#887c98', 'L': '#585078', 'N': '#d89878', 'P': '#905868'}
FOLK = {   # seen from behind, looking out to sea; lit from the left by the lights
    'maud': (278, 122, ('....kkkk.....', '...kJJKKk....', '..kJJKKKLk...', '..kJKKLLLk...', '..kKKKLLLk...', '...kKLLLk....', '..kDDEEEFk...', '.kDDEEEEFFk..', '.kDEDEEEFFk..', 'kDDEEDEEFFFk.', 'kDDEEEDEFFFk.',
                        'kDEEEEEFFFFk.', '.kkBBBBCCkk..', '..kABBBBCk...', '..kABBBBCk...', '..kABBBCCk...', '..kABBBBCCk..', '.kAABBBBCCk..', '.kABBBBBCCk..', '.kABBBBBCCCk.', '.kkkkkkkkkkk.')),
    'man': (299, 113, ('....kkkkk....', '...kGGHHIk...', '...kGHHHIk...', '.kkGGHHHIIkk.', 'kGGGHHHHIIIIk', '.kkkHHIIIkkk.', '...kNPPIk....', '..kkkPPkkk...', '.kGGHHHHIIk..', 'kGGHHHHHIIIk.', 'kGHHHHHHIIIk.', 'kGHkHHHHIkIk.',
                       'kGHkHHHHIkIk.', 'kGHkHHHHIkIk.', 'kGHkHHHHIkIk.', 'kGHkHHHHIkIk.', 'kNPkHHHHIkPk.', '.kkGHHHHIIk..', '..kGHHkHIIk..', '..kkkkkkkkk..', '..kEEFkEFFk..', '..kEEFkEFFk..', '..kEFFkEFFk..', '..kEFFkFFFk..',
                       '..kHIIkHIIk..', '..kkkkkkkkk..')),
    'child': (315, 128, ('..kkkkk..', '.kHHHIIk.', 'kGHHHIIIk', 'kGHHIIIIk', 'kHHHIIIIk', '.kHIIIIk.', '.kkNPPkk.', '.kAABBCk.', 'kAABBBBCk', 'kABBBBCCk', 'kNABBBCPk', '.kABBBCk.', '.kkkkkkk.', '..kPkPk..', '..kIkIk..', '..kkkkk..')),
    'two': (334, 116, ('...kkkkk.....', '..kNAABBk....', '..kAABBBCk...', '..kABBBCCk...', '..kABBBCCk...', '...kBBCCk....', '..kkkBCkkk...', '.kKKLLLLLQk..', 'kJKKLLLLLQQk.', 'kKKLLLLLLQQk.', 'kKLkLLLLLkQk.', 'kKLkLLLLLkQk.',
                       'kKLkLLLLLkQk.', 'kNPkKLLLLkPk.', '.kkKKLLLLQk..', '..kKKLLLLQk..', '.kKKLLLLLQk..', '.kKKLLLLLQQk.', '.kKLLLLLLQQk.', '.kKLLLLLLQQk.', '.kkkkkkkkkkk.', '...kHIkHIk...', '...kkkkkkk...'))}


def story_wake():
    """four frames: the lights rise and sink on the tide"""
    rng = np.random.default_rng(11); lights = []
    for i in range(46):                                                         # from the strand out in one long bend, smaller and closer the farther off
        u = (i + .5) / 46; y = 90 + 72 * (1 - u) ** 1.7; x = 156 + 26 * np.sin(u * 5.2 + .6) + 62 * (1 - u) ** 1.2 + rng.uniform(-1, 1) * (52 * (1 - u) + 5)
        lights.append((round(x), round(y), (y - 90) / 72, int(rng.integers(0, 4))))
    out = []
    for k in range(4):
        s = Scene(NIGHT)
        s.bands(0, 88, [(0, '0'), (18, '1'), (36, '2'), (50, '3'), (62, '4'), (71, '5'), (78, '6'), (83, '7'), (86, '8')])
        q = np.random.default_rng(4)
        for x, y in zip(q.integers(0, W, 90), (q.random(90) ** 1.6 * 66).astype(int)): s.a[y, x] = 'M' if q.random() < .4 else 'm'
        for x, y in ((92, 22), (196, 47), (262, 30), (331, 52), (44, 50), (388, 26)): s.rows(x, y, ('.m.', 'mWm', '.m.'))
        for pts, c in (('0,72! 26,69 60,70 88,68 126,73! 70,75', '4'), ('236,66! 262,63 300,64 340,61 382,65 432,67! 340,70', '3'), ('190,79! 220,77 262,78 290,80! 240,82', '5')): s.fill(c, pts)
        sea(s, 88, [(88, 'a'), (90, 'b'), (96, 'd'), (108, 'e'), (128, 'f'), (156, 'g'), (196, 'h')], 8, 'd', 'e')
        for x, y, near, ph in lights:                                           # what they throw on the water, then the lights themselves
            n = 1 + int(near * 7); wob = (0, 1, 0, -1)[(k + ph) % 4]
            for j in range(1, n + 1):
                w = max(1, round((1 - j / (n + 1)) * (1 + near * 5))); s.dash('y' if j < n * .4 else 'o' if j < n * .75 else 'O', [(x - w // 2 + (wob if j % 2 else -wob), y + 1 + j + (near > .25), w)])
        # the strand
        shore = '176,240! 206,222 236,204 250,186 246,170 238,158 250,149 274,144 304,142 336,137 372,135 432,130! 432,240!'
        land = s.mask(shore); foam = (down(land, 1) | np.roll(land, -1, 1) | np.roll(land, -2, 1)) & ~land
        s.a[foam & ((np.add.outer(np.arange(H) * 3, np.arange(W)) // 4) % 5 > 0)] = 'S'
        s.a[land] = 's'; s.fill('q', '190,240! 222,222 250,205 263,187 259,170 252,161 262,153 284,149 310,147 338,142 374,140 432,135! 432,240!', land)
        s.fill('Q', '222,240! 256,222 280,206 300,184 330,172 372,166 432,158! 432,240!', land)
        g = np.random.default_rng(2)
        for x, y in zip(g.integers(180, W, 260), g.integers(134, H, 260)):
            if land[y, min(x + 3, W - 1)] and land[y, x]: s.dash({'s': 'S', 'q': 's', 'Q': 'q'}[s.a[y, x]], [(x, y, 1 + int(g.integers(0, 3)))], s.a[y, x])
        for x, y in ((262, 168), (292, 176), (352, 158), (270, 206), (372, 162), (240, 226), (330, 196)): s.rows(x, y, ('.kkkk..', 'kSsqqk.', 'ksqqQQk', '.kkkkk.'))
        for x, y in ((362, 143), (378, 141), (394, 146), (318, 186), (350, 180)): s.rows(x, y, ('s...s..', '.s.s..s', '.qsq.s.', '..qqq..'))
        s.fill('Q', '432,84! 414,88 404,100 392,104 384,118 370,126 364,137 432,133!'); s.fill('k', '432,96! 420,104 412,120 400,126 392,136 432,134!')
        s.stroke('q', '431,84 414,88 404,100 392,104 384,118 370,126 364,136', 1.4)
        for x, y, rows in FOLK.values():
            s.dash('k', [(x, y + len(rows) - 1, 15), (x + 2, y + len(rows), 14)]); s.rows(x, y, rows)
        for x, y, near, ph in lights:
            if land[y, max(0, x - 6):x + 7].any(): continue
            y -= (0, 0, 1, 1)[(k + ph) % 4] if near > .12 else 0
            if near > .5: s.rows(x - 2, y - 3, ('..w..', '.wWw.', 'wWWWw', 'wWWWw', '.www.'))
            elif near > .25: s.rows(x - 1, y - 2, ('.w.', 'wWw', 'wWw', '.y.'))
            elif near > .1: s.rows(x - 1, y - 1, ('wW', 'yw'))
            else: s.a[y, x] = 'w' if (k + ph) % 4 else 'y'
            if near > .1: s.glow(x + .5, y, 4 + 7 * near, '#f8d080', .36, 1.2)
        out.append(s)
    return out


SALTRY = dict(NIGHT, T='#404878', t='#303460', u='#383864', U='#282850', X='#20244c', x='#181c3c', Z='#303868', l='#f8c860', n='#d87838', i='#482030', c='#787898', C='#585c84', v='#40466c')
SMITH = {   # Osk in the window, dark against the forge: hammer up, hammer coming, hammer down
    'up': ('....ii........................', '...iiii.......................', '...iiii.......................', '....ii...iiii.................', '.....i..iiiiii................', '.....ii.iiiiiii...............',
           '......i.iiiiiin...............', '......ii.iiiii................', '.......iiiiiii................', '.......iiiiiiiii..............', '........iiiiiiiii.............', '........iiiiiiiiiii...........',
           '........iiiiiii.iiin..........', '........iiiiiii...iin.........', '........iiiiiii....ii.nWWn....', '........iiiiiii..iiiiiiiiiiii.', '.......iiiiiiii...iiiiiiiiii..', '.......iiiiiiii.....iiiiii....', '.......iiiiiiii......iiii.....'),
    'mid': ('..............................', '..............................', '...............iiii...........', '.........iiii..iiii...........', '........iiiiii.iiii...........', '........iiiiiii.ii............',
            '........iiiiiin.i.............', '.........iiiii.ii.............', '........iiiiiiiii.............', '.......iiiiiiiii..............', '.......iiiiiiii...............', '.......iiiiiiiiiii............',
            '........iiiiiii.iiin..........', '........iiiiiii...iin.........', '........iiiiiii....ii.nWWn....', '........iiiiiii..iiiiiiiiiiii.', '.......iiiiiiii...iiiiiiiiii..', '.......iiiiiiii.....iiiiii....', '.......iiiiiiii......iiii.....'),
    'down': ('..............................', '..............................', '..............................', '..............................', '..........iiii................', '.........iiiiii...............',
             '.........iiiiiii..............', '.........iiiiiin..............', '........iiiiiii...............', '.......iiiiiiiii..............', '.......iiiiiiiiiiiiiiiiii.....', '.......iiiiiiiiiii...iiii.....',
             '........iiiiiii.iiin.iiii.....', '........iiiiiii...iiniiii.....', '........iiiiiii....iiWWWWn....', '........iiiiiii..iiiiiiiiiiii.', '.......iiiiiiii...iiiiiiiiii..', '.......iiiiiiii.....iiiiii....', '.......iiiiiiii......iiii.....')}


def house(s, x, y, w, wall, roof, cols, windows=(), door=None, slope=.35):
    """a front seen from the harbour; y = foot, cols = roof light, roof, roof dark, wall, wall shade, line"""
    hi, mid, lo, wa, sh, k = cols; y1 = y - wall; y0 = y1 - roof
    s.a[y1:y, x:x + w] = wa; s.a[y1:y1 + 3, x:x + w] = sh; s.a[y1:y, x + w - 4:x + w] = sh; s.a[y1:y, x] = k; s.a[y1:y, x + w - 1] = k
    for r in range(roof):                                                       # shingles: five rows high, every other row set off by half
        yy = y0 + r; ins = round((roof - r) * slope) - 4; a, b = x + ins, x + w - ins
        row = r // 5
        for xx in range(a, b):
            c = lo if r % 5 == 4 else mid
            if r % 5 < 4 and (xx + row * 4) % 8 == 0: c = lo
            elif r % 5 == 0 and (xx * 7 + row * 5) % 11 < 5: c = hi
            if xx > b - 6 and c == mid: c = lo
            s.a[yy, xx] = c
        s.a[yy, a] = k; s.a[yy, b - 1] = k
        if r > 1: s.a[yy, a + 1] = hi
    a = x + round(roof * slope) - 4; b = x + w - round(roof * slope) + 4
    s.a[y0 - 1, a:b] = k; s.a[y0, a + 1:b - 1] = hi; s.a[y0 + 1, a + 1:b - 1] = hi if hi != 'T' else mid
    s.a[y1, x - 4:x + w + 4] = k
    for wx, wy, ww, wh in windows:                                              # dark panes, one pale edge from the sky
        s.a[y1 + wy - 1:y1 + wy + wh + 1, x + wx - 1:x + wx + ww + 1] = k; s.a[y1 + wy:y1 + wy + wh, x + wx:x + wx + ww] = 'x'
        s.a[y1 + wy, x + wx:x + wx + ww // 2] = 'Z'; s.a[y1 + wy:y1 + wy + wh, x + wx + ww // 2] = k
    if door: s.a[y - door[2]:y, x + door[0] - 1:x + door[0] + door[1] + 1] = k; s.a[y - door[2] + 1:y, x + door[0]:x + door[0] + door[1]] = 'x'; s.a[y - door[2] + 1:y, x + door[0]:x + door[0] + 1] = 'X'


def chimney(s, x, y, h, cols): s.a[y - h:y, x:x + 9] = cols[3]; s.a[y - h:y, x + 5:x + 9] = cols[4]; s.a[y - h:y, [x, x + 8]] = cols[5]; s.a[y - h, x - 1:x + 10] = cols[5]; s.a[y - h + 1, x - 1:x + 10] = cols[0]; s.a[y - h + 2, x - 1:x + 10] = cols[5]


def story_saltry():
    """six frames, one blow of the hammer: up, up, down with sparks, sparks falling, lifting, lifting"""
    far = ('T', 't', 'U', 'u', 'U', 'x'); near = ('v', 'q', 'Q', 's', 'q', 'k'); own = ('D', 'E', 'F', 'K', 'L', 'k'); out = []
    for k in range(6):
        s = Scene(SALTRY)
        s.bands(0, 138, [(0, '0'), (34, '1'), (66, '2'), (96, '3'), (120, '4'), (133, '5')])
        q = np.random.default_rng(9)
        for x, y in zip(q.integers(0, W, 110), (q.random(110) ** 1.4 * 104).astype(int)): s.a[y, x] = 'M' if q.random() < .4 else 'm'
        for i, (x, y) in enumerate(((52, 30), (128, 50), (166, 26), (288, 44), (372, 34), (104, 78))): s.rows(x, y, ('.m.', 'mWm', '.m.') if (k + i) % 6 else ('...', '.M.', '...'))
        sea(s, 138, [(138, 'b'), (140, 'd'), (146, 'e'), (158, 'f'), (178, 'g'), (208, 'h')], 5, 'd', 'e')
        # the grey quiet out at sea
        s.fill('v', '0,112! 10,108 22,111 34,106 48,110 60,117 74,116 86,123 98,127 108,134 118,138! 0,138!'); s.fill('C', '0,115! 10,111 20,115 32,109 44,114 56,121 70,120 82,127 92,131 60,132 30,129 0,131!')
        s.fill('c', '0,119! 8,115 16,120 30,113 38,118 28,121 14,124 0,124!'); s.dash('C', [(4, 141, 44), (30, 144, 50), (70, 141, 26), (0, 147, 22)])
        # the slope the town stands on
        s.fill('X', '122,150! 128,138 140,128 158,114 176,104 206,94 240,84 276,76 312,64 346,58 384,46 432,34! 432,150!')
        land = s.a == 'X'; s.a[land & ~down(land, 1)] = 'Z'
        s.fill('x', '250,150! 270,112 300,92 336,82 370,66 400,62 432,50! 432,150!', land)
        for x, y in ((228, 80), (238, 77), (350, 50), (361, 48), (394, 38), (408, 35), (420, 30)): s.rows(x, y, ('...kkk...', '..kXXkk..', '.kXXxxkk.', 'kXXxxxxkk', 'kXxxxxxxk', '.kxxxxxk.', '..kkkkk..', '....k....', '....k....', '....k....'))
        for x, y, w, wa, ro, win in ((262, 104, 34, 13, 13, ((6, 5, 6, 5), (21, 5, 6, 5))), (306, 92, 30, 12, 12, ((11, 4, 6, 5),)), (346, 84, 34, 13, 13, ((6, 5, 6, 5), (21, 5, 6, 5))), (396, 74, 30, 12, 12, ((10, 4, 6, 5),)),
                                     (150, 128, 30, 13, 13, ((8, 5, 6, 5),))): chimney(s, x + w - 13, y - wa - ro + 6, 11, far); house(s, x, y, w, wa, ro, far, win)
        # the row along the quay
        for x, w, wa, ro, win, door, ch in ((280, 50, 24, 22, ((7, 9, 8, 8), (35, 9, 8, 8)), (21, 9, 16), 32), (342, 44, 27, 20, ((6, 9, 8, 8),), (24, 9, 16), 8), (394, 33, 23, 20, ((6, 8, 8, 8), (19, 8, 8, 8)), None, 6)):
            chimney(s, x + ch, 150 - wa - ro + 8, 15, near); house(s, x, 150, w, wa, ro, near, win, door)
        # smoke: one bending ribbon, thinner and paler as it climbs, moving up
        for y in range(4, 51):
            u = (50 - y) / 46; mid = 243 + 26 * u ** 1.4 + (1 + 3 * u) * np.sin(y / 5.5 + k * np.pi / 3); half = 1.6 + 2.4 * np.sin(min(1, u * 2.2) * np.pi * .75) + .9 * np.sin(y / 2.7 + k * np.pi / 3)
            half *= 1 - .55 * u; x0, x1 = round(mid - half), round(mid + half)
            if u > .72 and (y + k) % 6 < 2: continue
            s.a[y, x0:x1 + 1] = '5' if u < .16 else '4' if u < .6 else '3'; s.a[y, x0] = 'O' if u < .4 else '4'
        chimney(s, 238, 72, 20, own); house(s, 172, 150, 90, 46, 36, own, (), None, .3)
        # quay
        s.a[150:170, 126:] = 's'; s.a[150, 126:] = 'S'; s.a[153, 126:] = 'k'; s.a[151:153, 126:] = 's'
        for r in range(4):
            yy = 154 + r * 4; s.a[yy:yy + 3, 126:] = 'q'; s.a[yy, 126:] = 's' if r < 2 else 'q'; s.a[yy + 3, 126:] = 'Q'
            for x in range(126 + (r % 2) * 7, W, 14): s.a[yy:yy + 3, x] = 'Q'
        s.a[150:170, 126] = 'k'; s.a[170, 126:] = 'k'; s.dash('e', [(x, 171, 5) for x in range(128, W, 9)])
        for x in (134, 270, 336, 392): s.rows(x, 143, ('.kkkkk.', '.kSsqk.', '..ksk..', '..ksk..', '..ksk..', '..ksk..', '.kSsqk.'))
        # window, door, sign
        wx, wy = 182, 113
        s.a[wy - 3:wy + 22, wx - 3:wx + 33] = 'k'; s.a[wy - 2:wy + 21, wx - 2:wx + 32] = 'P'; s.a[wy - 2, wx - 2:wx + 32] = 'N'; s.a[wy - 1:wy + 20, wx - 1:wx + 31] = 'k'
        s.a[wy:wy + 19, wx:wx + 30] = 'l'; s.a[wy:wy + 4, wx:wx + 30] = 'y'; s.a[wy + 5:wy + 19, wx + 14:wx + 29] = 'w'; s.a[wy + 13:wy + 19, wx:wx + 6] = 'y'
        pose = ('up', 'up', 'down', 'down', 'mid', 'mid')[k]; s.rows(wx, wy, SMITH[pose])
        if k == 2: s.rows(wx + 15, wy + 6, ('.W......W....', '....W......W.', 'W............', '...W......W..', '.....W...W...'))
        if k == 3: s.rows(wx + 14, wy + 5, ('n......... ..n'.replace(' ', ''), '.............', '.n.........n.', '.............', '...n......n..'))
        s.a[wy + 21, wx - 5:wx + 35] = 'P'; s.a[wy + 22, wx - 5:wx + 35] = 'k'
        s.a[122:150, 230:247] = 'k'; s.a[123:150, 231:246] = 'H'; s.a[123:150, [235, 240]] = 'I'; s.a[123:150, 245] = 'I'; s.a[137, 242:244] = 'y'; s.a[149, 231:246] = 'y'
        s.rows(217, 113, ('kkkkkkkkkkk', '.k.......k.', 'kkkkkkkkkkk', 'kHHHHkHHHIk', 'kHHHkykHHIk', 'kHHkyyokHIk', 'kHHkyyokHIk', 'kHkyyoookIk', 'kHkkkkkkkIk', 'kIIIIkIIIIk', 'kkkkkkkkkkk'))
        # its light on the wall, the stones and the water
        lit = (s.a != 'k') & (s.a != 'i'); box = np.zeros((H, W), bool); box[106:150, 173:262] = True; box[150:170, 126:262] = True; box[wy:wy + 19, wx:wx + 30] = False; power = .5 if k in (2, 3) else .38
        s.glow(wx + 17, 128, 44, '#f8b860', power, 1.15, lit & box)
        for j in range(1, 27):
            w = round((15 if j < 6 else 11) * (1 - j / 34) * (1. if j % 3 else .55)) + 2; x = wx + 16 + (0, 1, 2, 1, 0, -1)[(j + k) % 6]
            if j % 4 != 3: s.dash('y' if j < 8 else 'o' if j < 18 else 'O', [(x - w, 172 + j * 2, w * 2 - (j * 5) % 7)])
        out.append(s)
    return out


FPS = {'story_bells': 4, 'story_wake': 3, 'story_silent': 1, 'story_saltry': 6}


def build(names):
    for n in names:
        f = globals()[n](); f = f if isinstance(f, list) else [f]
        sheet(n, {'idle': (FPS[n], [s.paint() for s in f])}, 0, 0, colors=0)
    save_meta()


if __name__ == '__main__':
    build(sys.argv[1:] or list(FPS))
