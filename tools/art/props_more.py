"""Props of the story: Osk's house, Saltry, the Sea Cave, the roads. Run: python tools/art/props_more.py
Same style and measures as props.py (flat furniture, light from the upper left). Names and use: docs/ART.md."""
from pix import *
import random, props, props_nature
from draw import Pic, curve
from props import bell, BR, GD, WD, ST, IR, GY

PAPER, LINE = '#f8f0d8', '#8880a0'
RED = ramp('#c04848', 5)          # the child's coat: faded red, the only warm red in the drawer
SALT = '#f0f0f8'
TF = ramp('#80c8f0', 5, dark=.4, light=1.6)   # the Tidefork: the pale blue of its icon, gold knob


def one(n, im, ox=None, oy=None, **kw):
    sheet(n, {'idle': (0, [im])}, ox=im.w // 2 if ox is None else ox, oy=im.h - 1 if oy is None else oy, **kw)


def S(n, ox, oy, **anims):
    sheet(n, {k: (v if isinstance(v, tuple) else (0, [v])) for k, v in anims.items()}, ox=ox, oy=oy)


# ---------------------------------------------------------------- in Nell's hands
_BK = {'k': INK, 'R': '#e06858', 'r': '#b83838', 'q': '#782838', 'g': '#f8d060', 'L': '#d89858', 'l': '#a86838', 'd': '#683828', 'W': '#d8a868', 'w': '#906038',
       'S': '#f0f0f8', 's': '#a8b0c8', 't': '#606880', 'H': '#f8c8a0', 'h': '#d08868'}
_BD = ('...kkkkkkkkk...', '.kkRRRrRrrqqkk.', 'kHWrrrRgrrrqwHk', 'khhkqrrrrqqkhhk', '.kk.kkkkkkk.kk.')
_BF = (('...kLLLlllddk..', '....kdddddddk..'), ('...kLLLlllddk..', '....kddddddk...'), ('....kLLllddk...', '.....kkkkkk....'))
_BN = ('......kSsk.....', '......kSstk....', '.......kkk.....')
_BU = ('.....kkkkkkkkkkk.....', '..kk.kRRRRrrrqqk.kk..', '.kHHkkrrrrrrrqqkkHhk.', '.kHhwwrrrrrrrqqwwhhk.', '.khhkkqqqqqqqqqkkhhk.', '..kk.kkkkkkkkkkk.kk..')
_BV = ('.........kkk.........', '.........kSsk........', '........kSsstk.......', '.......kkkkkkkk......', '......kLLLllldk......', '......kddddddddk.....') \
    + ('.....kLLLLllllldk....', '.....kddddddddddk....') * 5
_BR = (('.kkk.', 'kRrqk', 'kRrqk', 'kHHhk', 'kHhhk', 'krrqk', 'krqqk', 'kqqqk', '.kkk.'),
       (('kk.', 'Ldk', 'Ldk', 'Ldk', 'ldk', 'ldk', 'ddk', 'kk.', '...'), ('...', 'kk.', 'Ldk', 'Ldk', 'ldk', 'ddk', 'kk.', '...', '...'), ('...', '...', 'kk.', 'Ldk', 'ldk', 'kk.', '...', '...', '...')),
       ('....', '....', 'kkk.', 'SSSk', 'ssk.', 'kk..', '....', '....', '....'))


def nell_bellows(v, f):
    """the Bellows held in the `use` pose, laid on Nell's own origin; f 0 open, 1 half, 2 squeezed: the plate stays in her hands, the nozzle is drawn in"""
    im = Canvas(48, 40)
    if v == 'r':
        x = 33
        for part in _BR[1][f:]: im.stamp(part, _BK, x, 24); x += 2
        im.stamp(_BR[2], _BK, x, 24); im.stamp(_BR[0], _BK, 29, 24)
    elif v == 'd': im.stamp(_BD + sum(_BF[f:], ()) + _BN, _BK, 17, 27)
    else: im.stamp(_BV[:16 - 2 * f], _BK, 14, 9 + 2 * f); im.stamp(_BU, _BK, 14, 25)
    return im


def b_nell_bellows():
    S('nell_bellows', 24, 40, **{v: (0, [nell_bellows(v, f) for f in range(3)]) for v in 'dru'})


# ---------------------------------------------------------------- Galewick: what comes and goes with the story
_GK = {'k': INK, 'G': '#a8d860', 'g': '#58a848', 'e': '#307048', 'B': '#a87848', 'b': '#704830', 'P': '#e89868', 'p': '#c06840', 'q': '#803c30', 's': '#483028', 'c': '#f8f0d8', 'C': '#d0b890',
       'r': '#d84848', 'y': '#f0c050', 'u': '#5878c8', 'm': '#8c6040', 'n': '#583828', 'v': '#8070b8', 'V': '#504088', 'f': '#f8d0a8', 'F': '#d89878', 'w': '#f8f8f8', 'i': '#a8b0c8', 'I': '#606880'}
_TREE = ('.......kkk......', '......kGGgk.....', '...kkkkGggkkk...', '..kGGgkggekGgk..', '..kGggekkkGggek.', '...kgeekbkggek..', '....kkkbbkkek...', '......kkBkbk....', '.......kBbk.....', '.......kBbk.....')
_POT = ('...kkkkkBbkkk...', '..kPPsssbssppk..', '..kPPPppppppqk..', '...kkkkkkkkkk...', '...kPPpppppqk...', '...kPpppcccqk...', '....kPppcccqk...', '....kPppppqk....', '.....kkkkkk.....')
_BED = ('.......kBbk.....', '......kkBbkk....', '..kkkmmmBbmmkkk.', '.kmmmmnmmmmnmmmk', '.knmmmmmnmmmmnnk', '..kknnnnnnnnkkk.')


def young_tree(k):
    """a tree of five leaves: `pot`, `pot_leaf` (one leaf has got as far as the rim), `planted` (a string on two pegs round it, a card)"""
    im = Canvas(24, 24)
    if k != 'planted':
        im.stamp(_TREE, _GK, 4, 2); im.stamp(_POT, _GK, 4, 12)
        if k == 'pot_leaf': im.rect(14, 5, 5, 6, (0, 0, 0), 0); im.stamp(('.kk', 'kGk', 'gek', 'kk.'), _GK, 16, 11); im.put(14, 7, INK); im.put(13, 8, INK)
        return im
    im.stamp(_TREE, _GK, 4, 1); im.stamp(_BED, _GK, 4, 11)
    for x in (1, 20): im.rect(x, 12, 3, 7, INK); im.rect(x + 1, 13, 1, 5, _GK['B'])
    for i in range(4, 20): im.put(i, 16 + (6 < i < 17) + (9 < i < 14), _GK['r'] if i % 5 else _GK['c'])
    im.stamp(('kkkkkk', 'kcccck', 'kcrcCk', 'kccCCk', 'kkkkkk'), _GK, 9, 18)
    return im


def letter_piles():
    """three piles of letters, each tied with kite string, all bows of one size"""
    im = Canvas(28, 18)
    def pile(x, y, n, col):
        im.rect(x, y - 2 * n - 3, 11, 2 * n + 4, INK); im.rect(x + 1, y - 2 * n - 2, 9, 3, _GK['c']); im.rect(x + 1, y - 2 * n, 9, 1, _GK['C'])
        for i in range(n): im.rect(x + 1 + i % 2, y - 2 * i - 1, 8, 1, _GK['c']); im.rect(x + 1, y - 2 * i, 9, 1, _GK['C'])
        im.rect(x + 5, y - 2 * n - 2, 1, 2 * n + 2, _GK[col])
        for dx, dy in ((-2, -1), (-2, 0), (-1, 0), (1, 0), (2, 0), (2, -1), (0, 0)): im.put(x + 5 + dx, y - 2 * n - 2 + dy, _GK[col])
    pile(8, 11, 3, 'u'); pile(1, 16, 2, 'r'); pile(16, 16, 3, 'y')
    return im


_FACE = ('...............k...............', '..............kvk..............', '.............kvvVk.............', '............kvvvvVk............', '...........kvvvvvvVk...........', '..........kvvvvvvvvVk..........',
         '.........kvvvVvvvVvvVk.........', '........kvvVffVvVffVvVk........', '.......kvvVfffffffffVvVk.......', '......kvvVkkfffffffkkVvVk......', '.....kvvVfkkkfffffkkkfVvVk.....', '....kvvVfffkkkfffkkkfffVvVk....',
         '.....kvVffwwkkfffkkwwffVVk.....', '......kVffwkkfffffkkwffVk......', '.......kffwkkfffffkkwffk.......', '........kfffffffffffFFk........', '.........kffffkkkfffFk.........', '..........kffkfffkfFk..........', '...........kffffffFk...........',
         '............kcccck.............', '.............krrk..............', '..............kk...............')


def kite_nell(f=0):
    """Pella's kite of Nell: her cross face, the eyebrows done twice; same measures and the same nod as `kite`"""
    im = Canvas(32, 34); im.stamp(_FACE, _GK, 1, f)
    for i in range(9): im.put(16 + int(3 * math.sin(i * .9 + f * 3)), 23 + f + i, _GK['c'] if i % 3 else _GK['r'])
    return im


def dead_leaves(k):
    """fallen leaves, flat on the ground, blown against somebody's feet; three heaps that differ"""
    im = Canvas(20, 9); c = ('#a88860', '#806048', '#c0a070', '#685048')
    L = {'a': ((2, 5, 0), (6, 6, 1), (9, 4, 2), (13, 6, 0), (16, 4, 3)), 'b': ((1, 3, 1), (5, 5, 2), (10, 6, 0), (15, 5, 1)), 'c': ((3, 6, 2), (7, 4, 3), (11, 6, 0), (14, 3, 2), (17, 6, 1), (9, 1, 0))}[k]
    for i, (x, y, q) in enumerate(L):
        t = (('.LL', 'LLd', 'd..'), ('LL.', 'dLL', '..d'), ('.L.', 'LLd', '.d.'))[(i + len(L)) % 3]
        im.stamp(t, {'L': c[q], 'd': '#483838'}, x - 1, y - 1)
    return im


def man_hat():
    """a man's soft hat hanging by its brim on an iron hook (on a wall)"""
    im = Canvas(16, 15)
    im.stamp(('.......kk.......', '......kIik......', '.....kkIkkk.....', '....kBBBBbbk....', '...kBBBbBbbbk...', '...kBBBbBbbbk...', '...kBBBbbbbbk...', '...krrrrrrrVk...', '..kkVVVVVVVVkk..', '.kBBBBBBbbbbbbk.', '.kbbbbbbbbbbbnk.', '..kknnnnnnnnkk..', '....kkkkkkkk....'), {**_GK, 'V': '#883040'}, 0, 0)
    return im


def oil_can():
    """the oil can for the mills, a red ribbon tied round it"""
    im = Canvas(18, 17)
    im.stamp(('...............kk.', '..............kik.', '.............kik..', '....kkk.....kik...', '...kiIIk...kik....', '...kkiIkk.kik.....', '..kk.kik.kkik.....', '.kIkkkikkkkk......', '.kIkwwiiiIkk......', '.kIkwiiiiiIk......', '..kkrrrrrrrk......', '..krrkrrkrrrk.....',
              '..kkrrkrriIk......', '...krwirriIk......', '...kwiiiiIIk......', '...kkkkkkkkk......'), _GK, 0, 0)
    return im


def b_galewick_things():
    S('young_tree', 12, 21, **{k: young_tree(k) for k in ('pot', 'pot_leaf', 'planted')}); S('letter_piles', 14, 16, idle=letter_piles())
    S('kite_nell', 16, 32, idle=(4, [kite_nell(0), kite_nell(1)])); S('dead_leaves', 10, 6, **{k: dead_leaves(k) for k in 'abc'})
    S('man_hat', 8, 13, idle=man_hat()); S('oil_can', 8, 15, idle=oil_can())


# ---------------------------------------------------------------- the Galeworks: fans in the walls, the high window of the loft
_FW = ('#583020', '#804828', '#a86838', '#c88c50', '#e8b878'); _FC = ('#907060', '#c8a888', '#f0e0b8', '#fff8e0'); _FD = ('#181028', '#282038', '#383050')


def fan_disc(im, cx, cy, rx, ry, ph, blur=False):
    """a wheel with four cloth blades in an iron ring; `ph` 0..1 is a quarter turn; rx < ry shows it from the side"""
    for y in range(im.h if hasattr(im, 'h') else im.a.shape[0]):
        for x in range(im.w if hasattr(im, 'w') else im.a.shape[1]):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry; d = math.hypot(u, v)
            if d > 1: continue
            t = (math.atan2(v, u) / (math.pi / 2) - ph) % 1; px = 1 / min(rx, ry)
            if d > 1 - px: c = INK
            elif d > 1 - 2.2 * px: c = IR[4] if u + v < -.3 else IR[1] if u + v > .5 else IR[2]
            elif d > 1 - 3.2 * px: c = _FD[0]
            else:
                c = _FD[2] if v > .2 else _FD[0]
                w = .56 - .1 * (1 - d)
                if t < w: c = _FW[1] if t < .1 + .05 / max(d, .2) else _FC[0] if t > w - .1 else _FC[1] if u + v > .1 else _FC[2]
                elif blur and t < w + .16: c = IR[1]
            if d < 3.4 / ry: c = INK
            if d < 2.4 / ry: c = GD[4] if u + v < 0 else GD[2]
            im.put(x, y, c)


def wall_fan(ph, blur):
    """in the back wall, blowing towards us: 32x32, as wide and as high as a wall face of two cells"""
    im = Canvas(32, 32); im.rect(0, 0, 32, 32, INK); im.rect(1, 1, 30, 30, _FW[2]); im.rect(1, 1, 30, 1, _FW[4]); im.rect(1, 1, 1, 30, _FW[3]); im.rect(30, 2, 1, 29, _FW[0]); im.rect(2, 30, 29, 1, _FW[0])
    for x, y in ((3, 3), (27, 3), (3, 27), (27, 27)): im.rect(x, y, 2, 2, IR[1]); im.put(x, y, IR[4])
    fan_disc(im, 16, 16, 14, 14, ph, blur); return im


def wall_fan_side(ph, blur, left):
    """in a side wall, two cells high: a wooden drum that stands out of the wall, the wheel in its mouth; `left` = it hangs on the right wall and blows left"""
    im = Canvas(20, 36); a, b = (8, 0) if left else (0, 8)
    im.rect(a, 1, 12, 34, INK); im.rect(a + 1 - (not left), 2, 11 + (not left) - left, 32, _FW[2])
    for i in range(4): im.rect(a, 2 + 8 * i, 12, 1, _FW[3 if i else 4]); im.rect(a, 9 + 8 * i, 12, 1, _FW[1])
    im.rect(a, 33, 12, 1, _FW[0]); im.rect(a + (8 if left else 2), 1, 2, 34, IR[2]); im.rect(a + (8 if left else 2), 1, 1, 34, IR[4])
    fan_disc(im, 7 if left else 13, 18, 6.5, 18, 1 - ph if left else ph, blur); return im


_SKY = {'storm': ('#282848', '#383860', '#505880', '#7880a0', '#a0a8c0'), 'grey': ('#585868', '#686878', '#808090', '#9898a0', '#b0b0b8'), 'clear': ('#4888d8', '#60a8e8', '#88c8f0', '#d8f0f8', '#f8f8f8')}


def high_window(k, f=0, flash=False):
    """the half-round window over Tall Agnes: 128x32, wider than the bell that hangs before it; clouds drift behind the bars"""
    im = Canvas(128, 32); C = _SKY[k]; cx, cy = 64, 31
    for y in range(32):
        for x in range(128):
            dx, dy = x + .5 - cx, cy - y - .5; d = math.hypot(dx / 63, dy / 30.5); e = (1 - d) * 30
            if d > 1 and y < 31: continue
            if y >= 28: c = INK if y == 31 or x in (0, 127) else _FW[4] if y == 28 else _FW[2] if y == 29 else _FW[1]
            elif e < 1: c = INK
            elif e < 2.2: c = _FW[4] if dx < 20 else _FW[3]
            elif e < 3.6: c = _FW[2] if dx < 30 else _FW[1]
            elif e < 4.4: c = INK
            else:
                X = (x + 4 * f) * math.pi / 64; h = math.sin(2 * X + .5) * 2.6 + math.sin(4 * X + y * .1) * 1.8 + math.sin(10 * X) * .8; q = y - 13 - h; q2 = y - 22 - math.sin(2 * X + 3) * 2 - math.sin(6 * X) * 1.5
                if k == 'clear': c = C[4] if 0 < q < 3 else C[3] if 0 < q < 6 + h else C[1] if y < 14 else C[2]
                else: c = C[4 if flash else 3] if 0 < q < 1.5 else C[2] if 0 < q < 6 else C[3 if flash else 1] if q < 0 else C[2] if 0 < q2 < 1.3 else C[1] if q2 > 0 else C[0]
                r = math.hypot(dx / 63, dy / 30.5); a = math.degrees(math.atan2(dy / 30.5, dx / 63))
                bar = min(abs(a - b) for b in (30, 60, 90, 120, 150)) * math.pi / 180 * r * 45
                if r < .3: c = INK if r > .27 else _FW[3] if r > .2 else _FW[2]
                elif bar < .9: c = _FW[2]
                elif bar < 1.9: c = INK
                elif abs(r - .63) < .022: c = _FW[3]
                elif abs(r - .63) < .05: c = INK
            im.put(x, y, c)
    return im


def b_galeworks_things():
    S('wall_fan', 16, 32, spin=(14, [wall_fan(i / 4, True) for i in range(4)]), stop=wall_fan(.15, False))
    S('wall_fan_side', 8, 16, spin_r=(14, [wall_fan_side(i / 4, True, False) for i in range(4)]), stop_r=wall_fan_side(.15, False, False), spin_l=(14, [wall_fan_side(i / 4, True, True) for i in range(4)]), stop_l=wall_fan_side(.15, False, True))
    S('high_window', 64, 32, storm=(3, [high_window('storm', f) for f in range(16)]), grey=high_window('grey'), clear=(2, [high_window('clear', f) for f in range(16)]))


# ---------------------------------------------------------------- Osk's house
def folded_coat(im, x, y, label=True):
    """a small coat, folded square: two sleeves laid across, cuffs white with salt, a pinned label (15x9)"""
    im.rect(x, y, 15, 9, INK); im.rect(x + 1, y + 1, 13, 7, RED[2]); im.rect(x + 1, y + 1, 13, 1, RED[4]); im.rect(x + 1, y + 7, 13, 1, RED[1])
    im.line(x + 4, y + 1, x + 7, y + 4, RED[1]); im.line(x + 10, y + 1, x + 7, y + 4, RED[1])
    im.rect(x + 1, y + 5, 2, 2, SALT); im.rect(x + 12, y + 5, 2, 2, SALT)
    if label: im.rect(x + 5, y + 4, 5, 3, PAPER); im.rect(x + 6, y + 5, 3, 1, LINE)


def fork(im, x, y):
    """the Tidefork lying flat, prongs to the right (22x7)"""
    im.rect(x, y + 1, 12, 5, INK); im.rect(x + 10, y, 12, 3, INK); im.rect(x + 10, y + 4, 12, 3, INK); im.rect(x + 10, y, 3, 7, INK)
    im.rect(x + 3, y + 3, 8, 1, TF[3]); im.rect(x + 1, y + 2, 2, 3, GD[4]); im.rect(x + 11, y + 1, 1, 5, TF[3]); im.rect(x + 11, y + 1, 10, 1, TF[4]); im.rect(x + 11, y + 5, 10, 1, TF[2])


def osk_drawer(out=0, inside=None):
    """out: how far the drawer is pulled, 0 to 8 px"""
    im = Canvas(32, 32)
    im.rect(0, 0, 32, 24, INK); im.rect(1, 1, 30, 9, WD[4]); im.rect(1, 1, 30, 1, WD[5]); im.rect(3, 4, 18, 1, WD[3]); im.rect(12, 7, 16, 1, WD[3])
    im.rect(1, 10, 30, 1, WD[1]); im.rect(1, 11, 30, 11, WD[2]); im.rect(4, 22, 24, 2, INK)
    if out:
        im.rect(2, 11, 28, 11 + out - 1, INK); im.rect(3, 12, 26, 9 + out, WD[0]); im.rect(3, 12, 1, 9 + out, WD[3]); im.rect(28, 12, 1, 9 + out, WD[1])
        if inside == 'spoon': im.ellipse(8, 17.5, 3.6, 2.8, INK); im.rect(10, 16, 15, 3, INK); im.ellipse(8, 17.4, 2.6, 1.8, WD[5]); im.rect(10, 17, 14, 1, WD[5]); im.put(7, 17, WD[3]); im.put(8, 17, WD[3])
        if inside == 'coat': folded_coat(im, 8, 13)
        if inside == 'fork': im.rect(5, 13, 22, 9, RED[2]); im.rect(5, 13, 22, 1, RED[3]); im.rect(5, 21, 22, 1, RED[1]); im.rect(5, 18, 2, 3, SALT); im.rect(25, 18, 2, 3, SALT); fork(im, 5, 14)
    y, h = (14 + out, 10) if out else (12, 9)
    im.rect(2, y - 1, 28, h + 1, INK) if out else im.frame(2, 11, 28, 11, WD[0])
    im.rect(3, y, 26, h - 1, WD[3]); im.rect(3, y, 26, 1, WD[5]); im.rect(3, y + h - 2, 26, 1, WD[1])
    for x in (6, 22): im.rect(x, y + 3, 4, 2, INK); im.rect(x, y + 3, 4, 1, BR[4])
    im.rect(14, y + 1, 5, 6, INK); im.rect(15, y + 2, 3, 4, BR[4]); im.rect(15, y + 2, 3, 1, BR[5]); im.rect(16, y + 3, 1, 2, INK)
    return im


def tiny_coat(k):
    """the coat Nell was found in. folded: on a table or the floor; held: spread out, as somebody holds it up"""
    if k == 'folded':
        im = Canvas(16, 18); folded_coat(im, 0, 8); return im
    im = Canvas(16, 18)
    im.poly([(4, 1), (11, 1), (15, 9), (12, 11), (13, 17), (2, 17), (3, 11), (0, 9)], INK)
    im.poly([(5, 2), (10, 2), (11, 6), (12, 16), (3, 16), (4, 6)], RED[2]); im.line(4, 3, 2, 8, RED[2], 2); im.line(11, 3, 13, 8, RED[1], 2)
    im.rect(1, 8, 3, 2, SALT); im.rect(12, 8, 3, 2, SALT); im.rect(5, 2, 6, 2, PAPER); im.line(8, 4, 8, 16, RED[0]); im.rect(5, 5, 1, 11, RED[3])
    for y in (7, 10, 13): im.put(9, y, GD[4])
    im.rect(4, 12, 3, 1, RED[1]); im.rect(3, 16, 10, 1, RED[1])
    return im


def stove_out():
    """props.stove with the fire out: dark grate, ash, the pot still on it"""
    im = props.stove(0); r = ramp('#585468', 6)
    im.rect(6, 22, 12, 7, WD[0]); im.rect(7, 27, 10, 2, r[3]); im.rect(9, 26, 5, 1, r[4]); im.rect(8, 28, 8, 1, r[2])
    return im


def wall_hook(k):
    """hangs on a wall: a short board with one hook; Osk's flat cap; Nell's tools (hammer and file)"""
    im = Canvas(16, 20); im.rect(2, 1, 12, 5, INK); im.rect(3, 2, 10, 3, WD[3]); im.rect(3, 2, 10, 1, WD[5]); im.rect(7, 4, 2, 5, INK); im.rect(7, 4, 1, 4, IR[4])
    if k == 'cap':          # a flat cap hung by its back edge, peak down
        c = ramp('#506080', 5)
        im.poly([(5, 6), (10, 6), (14, 11), (14, 15), (1, 15), (1, 11)], INK); im.poly([(6, 7), (9, 7), (13, 11), (13, 13), (2, 13), (2, 11)], c[2])
        im.line(6, 7, 3, 11, c[4]); im.line(8, 7, 8, 12, c[1]); im.line(9, 7, 12, 12, c[1]); im.rect(2, 13, 12, 1, c[0])
        im.rect(3, 14, 10, 4, INK); im.rect(4, 15, 8, 2, c[3]); im.rect(4, 16, 8, 1, c[1])
    if k == 'tools':
        im.rect(3, 6, 10, 2, INK); im.rect(4, 6, 8, 1, WD[2])
        im.rect(3, 7, 4, 12, INK); im.rect(4, 11, 2, 7, WD[4]); im.rect(1, 8, 8, 5, INK); im.rect(2, 9, 6, 3, IR[3]); im.rect(2, 9, 6, 1, IR[5])
        im.rect(10, 7, 4, 12, INK); im.rect(11, 8, 2, 7, IR[4]); im.rect(12, 8, 1, 7, IR[2]); im.rect(11, 15, 2, 3, RED[2])
    return im


def door_marks(new):
    """twelve pencil marks up the post beside a door (32 high like `door`), one per spring; new: a thirteenth at the top"""
    im = Canvas(8, 32); im.rect(0, 0, 8, 32, INK); im.rect(1, 1, 6, 30, WD[4]); im.rect(1, 1, 1, 30, WD[5]); im.rect(6, 1, 1, 30, WD[2])
    for i in range(12): im.rect(2, 29 - i * 2, 3 if i % 3 else 4, 1, WD[1])
    if new: im.rect(2, 3, 4, 1, INK); im.put(5, 2, INK)
    return im


def blanket():
    im = Canvas(16, 12); b = ramp('#5878a8', 5); im.rect(0, 1, 16, 11, INK); im.rect(1, 2, 14, 4, b[3]); im.rect(1, 2, 14, 1, b[4]); im.rect(1, 6, 14, 5, b[2])
    for y in (7, 9): im.rect(2, y, 13, 1, b[1])
    for x in (4, 11): im.rect(x, 2, 2, 9, PAPER); im.rect(x, 7, 2, 1, LINE); im.rect(x, 9, 2, 1, LINE)
    im.put(1, 6, INK); return im


def flower_jar():
    im = Canvas(12, 20); g = ramp('#58a050', 4)
    for x0, x1, y in ((6, 3, 5), (6, 6, 3), (6, 9, 6)): im.line(x0, 12, x1, y, g[1])
    im.rect(2, 10, 8, 10, INK); im.rect(3, 11, 6, 8, '#a8d8e8'); im.rect(3, 14, 6, 5, '#68a8c8'); im.rect(3, 11, 1, 7, SALT); im.rect(5, 11, 1, 6, g[2]); im.rect(7, 11, 1, 5, g[1])
    for x, y, c in ((3, 5, '#f8d058'), (6, 2, '#f8f0f8'), (9, 6, '#e87888')):
        im.rect(x - 2, y - 1, 5, 3, INK); im.rect(x - 1, y - 2, 3, 5, INK); im.rect(x - 1, y - 1, 3, 3, c); im.put(x, y, '#c87828')
    return im


def anvil_bell(done):
    """the small bell from the first scene, lying on `anvil`: half made (dull, rough, no clapper) or finished (bright)"""
    im = Canvas(24, 20); b = bell(12, 12, BR if done else ramp('#786858', 6), clap=done); im.blit(b, 7, 0)
    if done: im.put(10, 3, SALT); im.put(9, 4, SALT)
    return im


def chair(k):
    """Osk's chair: down (front), side (pulled up to the bed; flipped for the other side)"""
    im = Canvas(16, 24)
    if k == 'down':
        im.rect(1, 0, 14, 14, INK); im.rect(2, 1, 12, 11, WD[3]); im.rect(2, 1, 12, 2, WD[5])
        for x in (5, 9): im.rect(x, 4, 2, 7, WD[1])
        im.rect(1, 12, 14, 7, INK); im.rect(2, 13, 12, 3, '#6880b0'); im.rect(2, 13, 12, 1, '#88a8d0'); im.rect(2, 16, 12, 2, WD[2])
        for x in (1, 12): im.rect(x, 18, 3, 6, INK); im.rect(x + 1, 18, 1, 5, WD[3])
    else:
        im.rect(1, 0, 4, 24, INK); im.rect(2, 1, 2, 22, WD[3]); im.rect(2, 1, 1, 22, WD[5]); im.rect(3, 11, 12, 7, INK); im.rect(4, 12, 10, 3, '#6880b0'); im.rect(4, 12, 10, 1, '#88a8d0'); im.rect(4, 15, 10, 2, WD[2])
        im.rect(11, 17, 4, 7, INK); im.rect(12, 17, 2, 6, WD[3])
    return im


def log_book(k):
    """the log of a wrecked ship: shut (on the floor or a table), open"""
    c = ramp('#486898', 5)
    if k == 'shut':
        im = Canvas(20, 14); im.rect(3, 1, 14, 13, INK); im.rect(4, 2, 12, 9, c[2]); im.rect(4, 2, 12, 1, c[4]); im.rect(4, 2, 2, 9, c[1]); im.rect(4, 11, 12, 2, PAPER); im.rect(4, 12, 12, 1, LINE); im.rect(8, 5, 6, 3, GD[4]); im.rect(9, 6, 4, 1, c[1]); return im
    im = Canvas(20, 14); im.rect(0, 2, 20, 12, INK); im.rect(1, 3, 18, 10, c[2]); im.rect(2, 2, 16, 10, INK); im.rect(2, 3, 8, 8, PAPER); im.rect(10, 3, 8, 8, PAPER); im.rect(9, 3, 2, 8, '#d0c0a8')
    for y in (4, 6, 8): im.rect(3, y, 5, 1, LINE); im.rect(12, y, 5 if y < 8 else 2, 1, LINE)
    return im


# ---------------------------------------------------------------- Saltry and other towns
def shutters(k):
    """over a 9x9 window of the houses in props_nature.py; the window's centre is at 11,6"""
    im = Canvas(23, 14); c = ramp('#488070', 5)
    def leaf(x, w):
        im.rect(x, 0, w, 13, INK); im.rect(x + 1, 1, w - 2, 11, c[3]); im.rect(x + 1, 1, w - 2, 1, c[4])
        for y in (3, 5, 7, 9): im.rect(x + 1, y, w - 2, 1, c[1])
    if k in ('dark', 'open', 'ajar'):
        im.rect(6, 1, 11, 11, '#583828'); im.rect(7, 2, 9, 9, '#f8d878' if k != 'dark' else '#304868'); im.rect(7, 2, 9, 2, '#f8f0c0' if k != 'dark' else '#486888'); im.rect(11, 2, 1, 9, '#583828'); im.rect(7, 6, 9, 1, '#583828')
    if k == 'dark': return im
    if k == 'open': leaf(0, 6); leaf(17, 6)
    if k == 'closed': leaf(5, 7); leaf(11, 7); im.rect(9, 6, 5, 2, INK); im.rect(10, 6, 3, 1, IR[4])
    if k == 'ajar': leaf(5, 7); leaf(15, 5)
    return im


def poster(k):
    """on a wall, 16x20. bell: Bell-hanging tonight; vane; moustache; over: Vane's over the bell one; torn; thanks"""
    im = Canvas(16, 20); w = PAPER
    def script(y0, n):
        for i in range(n): im.rect(4 + i % 2, y0 + i * 2, 8 - 3 * (i % 2), 1, LINE)
    if k == 'torn':
        im.poly([(1, 1), (14, 1), (14, 6), (11, 5), (9, 8), (6, 6), (4, 9), (1, 7)], INK); im.poly([(2, 2), (13, 2), (13, 4), (11, 4), (9, 6), (6, 5), (4, 7), (2, 6)], w); im.rect(4, 3, 6, 1, LINE); im.rect(12, 14, 3, 4, INK); im.rect(12, 15, 2, 2, w)
        return im
    if k == 'over': im.rect(0, 2, 13, 18, INK); im.rect(1, 3, 11, 16, '#f0c060'); im.rect(1, 17, 5, 1, RED[2])
    im.rect(1, 0, 14, 18, INK); im.rect(2, 1, 12, 16, '#f0c060' if k == 'bell' else w); im.rect(2, 16, 12, 1, '#b87830' if k == 'bell' else '#d0c0a8')
    if k == 'bell':
        im.rect(3, 2, 10, 2, RED[2]); im.poly([(7, 5), (8, 5), (10, 10), (11, 12), (4, 12), (5, 10)], RED[2]); im.rect(7, 12, 2, 2, RED[1]); im.rect(6, 7, 1, 3, RED[4])
    else:
        c = ramp('#506080', 5); im.frame(3, 2, 10, 14, '#d0c0a8')
        if k == 'thanks': im.line(5, 6, 7, 4, c[2]); im.line(7, 4, 10, 6, c[2]); script(8, 3)
        else:           # a sleeping moon face
            im.ellipse(8, 7, 4.6, 4.6, c[1]); im.ellipse(8, 7, 3.7, 3.7, '#f0d890'); im.rect(5, 6, 2, 1, INK); im.rect(9, 6, 2, 1, INK); im.rect(7, 9, 2, 1, RED[1]); script(13, 1)
        if k == 'moustache': im.rect(4, 8, 8, 1, INK); im.rect(3, 7, 2, 1, INK); im.rect(11, 7, 2, 1, INK); im.put(7, 7, INK); im.put(8, 7, INK)
        im.rect(10, 14, 2, 1, RED[2])
    im.put(8, 1, IR[2]); return im


def bunting(f):
    """32 wide, repeats side by side: a string of flags between two points"""
    im = Canvas(32, 16); C = [ramp(c, 4) for c in ('#d85848', '#f0c048', '#4890c0', '#58a868')]
    for x in range(32): im.put(x, 1 + round(3 * math.sin(math.pi * (x + .5) / 32)), INK)
    for i in range(4):
        x = i * 8 + 1; y = 2 + round(3 * math.sin(math.pi * (x + 3) / 32)); s = (0, 1, 0, -1)[(f + i) % 4] if f is not None else 0
        im.poly([(x - 1, y), (x + 6, y), (x + 3 + s, y + 10)], INK); im.poly([(x, y), (x + 5, y), (x + 3 + s, y + 7)], C[i][2]); im.rect(x, y, 6, 1, C[i][3])
    return im


def harbour_bell(sw=0., split=False, empty=False):
    """the big bell of Saltry pier in its frame, 48x56; foot of the posts at y 52"""
    im = Canvas(48, 56)
    for x in (2, 40):
        im.rect(x, 8, 6, 45, INK); im.rect(x + 1, 9, 4, 43, WD[3]); im.rect(x + 1, 9, 1, 43, WD[5]); im.rect(x + 4, 9, 1, 43, WD[1]); im.rect(x - 1, 49, 8, 5, INK); im.rect(x, 50, 6, 3, GY[3]); im.rect(x, 50, 6, 1, GY[5])
    im.line(8, 18, 14, 11, INK, 3); im.line(39, 18, 33, 11, INK, 3); im.line(8, 17, 14, 11, WD[3]); im.line(39, 17, 33, 11, WD[2])
    im.rect(0, 4, 48, 7, INK); im.rect(1, 5, 46, 5, WD[4]); im.rect(1, 5, 46, 1, WD[5]); im.rect(1, 9, 46, 1, WD[2])
    if empty: im.rect(22, 10, 4, 4, INK); im.rect(23, 10, 2, 3, IR[3]); return im
    b = bell(30, 32, ramp('#c08030', 6), sw)
    if split:                 # from crown to rim, with a gap one can see through
        pts = [(15, 3), (13, 8), (16, 13), (13, 18), (16, 23), (14, 29)]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]): b.line(x0, y0, x1, y1, INK, 2)
        for y in range(20, 30):
            for x in (14, 15): b.a[y, x] = rgb(INK) + (255,) if y < 26 else (0, 0, 0, 0)
    im.blit(b, 9, 10); im.rect(21, 9, 6, 4, INK); im.rect(22, 9, 4, 3, IR[3]); return im


def town_gate(k):
    """two leaves between two posts, 48x40: shut, open, gone (posts only)"""
    im = Canvas(48, 40)
    if k == 'shut':
        for x in (7, 24):
            im.rect(x, 10, 17, 25, INK)
            for i in range(3): im.rect(x + 1 + i * 5, 11, 5, 23, WD[3]); im.rect(x + 1 + i * 5, 11, 1, 23, WD[4]); im.rect(x + 5 + i * 5, 11, 1, 23, WD[1])
            for y in (14, 28): im.rect(x + 1, y, 15, 3, IR[2]); im.rect(x + 1, y, 15, 1, IR[4])
        im.rect(19, 20, 10, 4, INK); im.rect(20, 21, 8, 2, WD[5])
    if k == 'open':
        for x in (7, 36):
            im.rect(x, 10, 5, 29, INK); im.rect(x + 1, 11, 3, 27, WD[3]); im.rect(x + 1, 11, 1, 27, WD[4])
            for y in (14, 30): im.rect(x + 1, y, 3, 3, IR[2])
    for x in (0, 40):
        im.rect(x, 2, 8, 35, INK); im.rect(x + 1, 3, 6, 33, GY[3]); im.rect(x + 1, 3, 6, 2, GY[5]); im.rect(x + 6, 5, 1, 31, GY[1])
        for y in (11, 19, 27): im.rect(x + 1, y, 6, 1, GY[1])
    return im


def town_gate_side(k, end):
    """the same gate in a wall that runs up the screen, walked through left and right: end 'n' = the far post (28x40, foot 36), 's' = the near one (28x64, foot 50).
    Seen from there a leaf shows only its upper edge; open: the far leaf stands square to the wall and shows its face, the near one is folded back along it"""
    n = end == 'n'; im = Canvas(28, 40 if n else 64); top = 2 if n else 16
    def edge(x, y0, y1):                                                             # a leaf from above: plank ends, straps bent over the edge
        im.rect(x, y0, 7, y1 - y0, INK)
        for y in range(y0, y1):
            i = (y - y0) % 5; im.rect(x + 1, y, 5, 1, WD[2] if i == 4 else WD[4]); im.put(x + 1, y, WD[3] if i == 4 else WD[5]); im.put(x + 5, y, WD[1] if i == 4 else WD[3])
    def strap(x, y):
        im.rect(x - 1, y - 1, 9, 5, INK); im.rect(x, y, 7, 3, IR[2]); im.rect(x, y, 7, 1, IR[4]); im.put(x + 1, y + 1, IR[5])
    if k == 'open' and n:                                                            # full face, hinged on the post
        im.rect(1, 10, 17, 25, INK)
        for i in range(3): im.rect(2 + i * 5, 11, 5, 23, WD[3]); im.rect(2 + i * 5, 11, 1, 23, WD[4]); im.rect(6 + i * 5, 11, 1, 23, WD[1])
        im.rect(2, 11, 15, 1, WD[5])
        for y in (14, 28): im.rect(2, y, 15, 3, IR[2]); im.rect(2, y, 15, 1, IR[4]); im.put(4, y + 1, IR[5]); im.put(9, y + 1, IR[5]); im.put(14, y + 1, IR[5])
    if k == 'open' and not n:                                                        # folded back: upper edge, then its narrow end
        edge(11, 24, 40); im.rect(11, 23, 7, 1, INK); im.rect(11, 39, 7, 25, INK); im.rect(12, 40, 5, 23, WD[2]); im.rect(12, 40, 1, 23, WD[3]); im.rect(16, 40, 1, 23, WD[1]); im.rect(12, 40, 5, 1, WD[4])
        for y in (43, 57): im.rect(12, y, 5, 3, IR[2]); im.rect(12, y, 5, 1, IR[4])
    x = 18
    im.rect(x, top, 8, 35, INK); im.rect(x + 1, top + 1, 6, 33, GY[3]); im.rect(x + 1, top + 1, 6, 2, GY[5]); im.rect(x + 6, top + 3, 1, 31, GY[1])
    for y in (9, 17, 25): im.rect(x + 1, top + y, 6, 1, GY[1])
    if k == 'shut' and n: edge(x, 13, 38); im.rect(x, 12, 7, 1, INK); strap(x, 17)
    if k == 'shut' and not n:
        q = Canvas(28, 64); q.blit(im, 0, 0); im.a[:] = 0
        edge(x, 3, 20); strap(x, 11); im.blit(q, 0, 0)
        im.rect(x - 1, 0, 9, 6, INK); im.rect(x, 1, 7, 4, WD[5]); im.rect(x, 4, 7, 1, WD[3]); im.rect(x + 2, 1, 3, 4, IR[3]); im.rect(x + 2, 1, 3, 1, IR[5])     # the bar where the leaves meet
    return im


def cape_far():
    """Lantern Cape far out at sea, 56x30, waterline at y 26: a headland in the haze, so no dark outline; its light is `cape_light`"""
    im = Canvas(56, 30); D, M, L, T = '#48708c', '#5c86a0', '#7ca4b8', '#c8dce4'
    top = [24, 23, 23, 22, 21, 21, 20, 19, 19, 18, 18, 17, 17, 16, 16, 15, 15, 15, 14, 14, 13, 13, 13, 12, 12, 12, 12, 12, 13, 13, 14, 17, 18, 20, 20, 21, 23, 23, 24, 25]
    for i, t in enumerate(top):
        x = i + 7; im.rect(x, t, 1, 26 - t, M); im.put(x, t, L)
        if i > 24: im.rect(x, t + 1, 1, 25 - t, D)
    for x, y, h in ((13, 22, 4), (18, 20, 6), (19, 19, 3), (24, 18, 5), (25, 21, 5), (29, 16, 6), (30, 19, 7)): im.rect(x, y, 1, h, D)     # clefts
    for x, y, h in ((15, 21, 3), (21, 19, 4), (27, 17, 5), (32, 15, 4), (37, 17, 3), (40, 21, 2)): im.rect(x, y, 1, h, L if x < 33 else M)
    im.rect(24, 11, 5, 5, M); im.rect(23, 11, 7, 1, D); im.rect(24, 10, 5, 1, D); im.rect(27, 8, 1, 2, D); im.rect(24, 12, 1, 3, L)                     # the keeper's cottage
    im.rect(31, 5, 5, 8, T); im.rect(35, 5, 1, 8, L); im.rect(34, 6, 1, 7, L); im.rect(30, 12, 7, 1, M)              # the tower
    im.rect(30, 4, 7, 1, D); im.rect(31, 1, 5, 3, D); im.rect(32, 0, 3, 1, D)                                        # gallery, lantern room, roof
    for x, y, n in ((4, 26, 6), (12, 26, 9), (24, 26, 12), (39, 26, 9), (9, 27, 5), (20, 27, 8), (36, 27, 7)): im.rect(x, y, n, 1, '#a8d8f0')   # surf
    return im


def cape_light(k):
    """the light on it and its path on the water, 56x56 on the same origin; k 0..7: slowly up and down"""
    im = Canvas(56, 56); A, B, C, E = '#fff8d8', '#ffd870', '#f0a040', '#c87838'
    n = (0, 1, 2, 3, 3, 2, 3, 1)[k]; x, y = 33, 2
    im.rect(x - 1, y - 1, 3, 3, B); im.rect(x, y - 1, 1, 3, A)
    if n: im.rect(x - 1, y, 3, 1, A)
    if n > 1: im.rect(x - 2, y - 1, 1, 3, C); im.rect(x + 2, y - 1, 1, 3, C); im.rect(x - 4, y, 2, 1, B); im.rect(x + 3, y, 2, 1, B)
    if n > 2: im.rect(x - 7, y, 2, 1, C); im.rect(x + 6, y, 2, 1, C); im.rect(x - 1, y - 1, 3, 3, A)
    w = (3, 5, 4, 7, 5, 6, 3, 5, 3, 1)                                                                               # strokes, further apart the nearer they come
    for i, b in enumerate(w):
        if i > 5 + n + (n > 1): break
        yy = 28 + i * 2 + i * i // 12; d = (0, 1, -1, 1, 0, -1, 1, 0, -1, 0)[(i + k) % 10]; b = max(1, b + n - 2)
        im.rect(x - b // 2 + d, yy, b, 1, (E, C, B, B)[n] if i < 6 else (E, E, C, C)[n])
        if n > 1 and i < 5 and b > 3: im.rect(x + d, yy, 1 + n % 2, 1, A if n > 2 else B)
    return im


def gate_bench():
    """one leaf of the gate laid over two stones: Garrick's bench"""
    im = Canvas(32, 20)
    for x in (3, 22): im.rect(x, 11, 7, 8, INK); im.rect(x + 1, 12, 5, 6, GY[3]); im.rect(x + 1, 12, 5, 1, GY[5])
    im.rect(0, 1, 32, 13, INK); im.rect(1, 2, 30, 8, WD[4]); im.rect(1, 2, 30, 1, WD[5]); im.rect(1, 10, 30, 3, WD[2])
    for y in (4, 7): im.rect(1, y, 30, 1, WD[2])
    for x in (5, 24): im.rect(x, 2, 3, 11, IR[2]); im.rect(x, 2, 1, 11, IR[4])
    return im


def well_lid():
    """a round plank lid with a stone on it, over `well`"""
    im = Canvas(28, 14); im.ellipse(14, 8, 13.6, 5.8, INK); im.ellipse(14, 7.2, 12.4, 4.6, WD[4])
    for x in (7, 13, 19): im.line(x, 4, x, 10, WD[2])
    im.ellipse(15, 5, 5, 4, INK); im.ellipse(15, 4.6, 4, 3, GY[3]); im.ellipse(14, 3.6, 2, 1.2, GY[5]); return im


def stools_stacked():
    im = Canvas(16, 26); st = props.stool(); im.blit(st.flipv(), 1, 1); im.blit(st, 1, 12)
    return im


def boots(k):
    """pair: Pim's sea boots by his door; one: Joss's lost boot, half in the mud"""
    im = Canvas(16, 14); c = ramp('#c89838' if k == 'pair' else '#588048', 5)
    for x in ((1, 8) if k == 'pair' else (4,)):
        im.rect(x, 0, 6, 10, INK); im.rect(x, 8, 8, 6, INK); im.rect(x + 1, 1, 4, 11, c[2]); im.rect(x + 1, 1, 4, 1, c[0]); im.rect(x + 1, 2, 1, 9, c[4]); im.rect(x + 1, 9, 6, 3, c[2]); im.rect(x + 5, 9, 2, 1, c[4]); im.rect(x + 1, 12, 6, 1, c[0])
    if k == 'one': m = ramp('#887060', 4); im.ellipse(8, 12, 7.4, 2.4, m[1]); im.ellipse(8, 12, 5, 1.4, m[2])
    return im


def burnt_letter():
    im = Canvas(14, 12); im.poly([(1, 2), (12, 1), (13, 6), (10, 7), (9, 10), (6, 8), (3, 10), (1, 8)], INK); im.poly([(2, 3), (11, 2), (11, 5), (8, 6), (7, 8), (5, 7), (3, 8)], PAPER)
    im.rect(3, 4, 7, 1, LINE); im.rect(3, 6, 3, 1, LINE)
    for x, y in ((11, 5), (8, 7), (5, 8), (9, 6)): im.put(x, y, '#a86030')
    return im


def toy_boat(f=None):
    """Tobin's boat; f 0 to 3: on the water, rocking"""
    im = Canvas(18, 20); y = (0, 1, 1, 0)[f] if f is not None else 0
    im.rect(8, 1 + y, 2, 13, INK); im.poly([(9, 1 + y), (16, 11 + y), (9, 11 + y)], INK); im.poly([(10, 4 + y), (14, 10 + y), (10, 10 + y)], SALT); im.poly([(8, 3 + y), (2, 11 + y), (8, 11 + y)], INK); im.poly([(7, 6 + y), (4, 10 + y), (7, 10 + y)], RED[3])
    im.poly([(1, 12 + y), (17, 12 + y), (14, 18 + y), (4, 18 + y)], INK); im.poly([(3, 13 + y), (15, 13 + y), (13, 16 + y), (5, 16 + y)], WD[3]); im.rect(3, 13 + y, 13, 1, WD[5])
    if f is not None: im.rect(0, 17, 18, 3, (0, 0, 0), 0); im.a[17:20] = 0; o = f % 2; im.rect(2 - o, 17, 5, 1, '#a8d8e8'); im.rect(11 + o, 17, 5, 1, '#a8d8e8'); im.rect(6, 18, 6, 1, '#68a8c8')
    return im


def hen(k, f=0):
    """Anwen's chickens; seen from the side, facing right; mirror for left"""
    im = Canvas(18, 18); w = ramp('#e8d8c0', 5); y = 1 if (k == 'walk' and f % 2) or k == 'sit' else 0; hx, hy = {'peck': (14, 11 + f)}.get(k, (12, 5 + y))
    if k != 'sit':
        for i, x in enumerate((7, 10)): dx = (0, 1, 0, -1)[f] * (1 if i else -1) if k == 'walk' else 0; im.rect(x + dx, 13, 1, 4, '#e09030'); im.put(x + dx + 1, 16, '#e09030')
    b = 2 if k == 'sit' else 0
    im.ellipse(8, 10 + b, 6, 4.6, INK); im.poly([(1, 4 + b), (5, 6 + b), (5, 11 + b), (2, 10 + b)], INK); im.ellipse(hx, hy + b, 3.2, 3.2, INK); im.line(10, 9 + b, hx - 1, hy + b, INK, 4)
    im.ellipse(8, 9.8 + b, 4.9, 3.5, w[3]); im.poly([(2, 6 + b), (5, 7 + b), (4, 10 + b)], w[2]); im.line(10, 9 + b, hx - 1, hy + b, w[3], 2); im.ellipse(hx, hy + b, 2, 2, w[4]); im.ellipse(7, 10.4 + b, 3, 1.6, w[2]); im.rect(5, 12 + b, 6, 1, w[1])
    im.put(hx + 1, hy + b, INK); im.rect(hx + 3, hy + b, 2, 1, '#e09030'); im.rect(hx - 1, hy - 4 + b, 3, 2, RED[2]); im.put(hx + 2, hy + 2 + b, RED[2])
    return im


def hen_crate(f):
    """two chickens in a slatted crate"""
    im = Canvas(24, 24); im.rect(1, 6, 22, 17, INK); im.rect(2, 7, 20, 15, WD[0]); h = hen('sit').crop(6, 2, 12, 14)
    im.blit(h, 9, 6 + f); im.blit(h.flip(), 2, 9 - f)
    for y in (7, 13, 19): im.rect(1, y - 1, 22, 4, INK) if y != 13 else None; im.rect(2, y, 20, 2, WD[4] if y != 13 else WD[3]); im.rect(2, y, 20, 1, WD[5])
    for x in (1, 20): im.rect(x, 6, 3, 17, INK); im.rect(x + 1, 7, 1, 15, WD[4])
    return im


def feast_table(k):
    """32x26, repeats side by side: a white cloth; pie: fish pie with a tail out of the crust and mugs; left: half eaten; bare"""
    im = Canvas(32, 28); im.rect(0, 4, 32, 21, INK); im.rect(0, 5, 32, 11, SALT); im.rect(0, 16, 32, 7, '#c0c8e0'); im.rect(0, 16, 32, 1, '#9098b8')
    for x in range(0, 32, 4): im.rect(x, 21, 2, 2, RED[2]); im.rect(x, 5, 2, 1, RED[2])
    for x in (2, 26): im.rect(x, 24, 4, 4, INK); im.rect(x + 1, 24, 2, 3, WD[3])
    if k != 'bare':
        im.ellipse(15, 9.5, 9.4, 5, INK); im.ellipse(15, 9.2, 8.2, 3.8, '#b87830'); im.ellipse(15, 8.6, 6.8, 2.9, '#f0c060')
        if k == 'pie': im.poly([(13, 9), (11, 1), (15, 4), (19, 1), (17, 9)], INK); im.poly([(14, 8), (13, 4), (15, 6), (17, 4), (16, 8)], '#68a8c8')
        else: im.poly([(15, 8), (24, 5), (24, 13), (17, 12)], INK); im.poly([(16, 9), (22, 7), (22, 11), (18, 11)], SALT); im.rect(11, 8, 3, 1, '#b87830')
        for x in (1, 26): im.rect(x, 3, 5, 6, INK); im.rect(x + 1, 4, 3, 4, WD[3]); im.rect(x + 1, 4, 3, 1, PAPER)
    return im


def seaweed():
    im = Canvas(16, 14); g = ramp('#488858', 5)
    for x0, x1, h in ((3, 1, 8), (6, 7, 12), (9, 8, 9), (12, 14, 11)): im.line(x0, 13, x1, 13 - h, INK, 4)
    for x0, x1, h in ((3, 1, 7), (6, 7, 11), (9, 8, 8), (12, 14, 10)): im.line(x0, 12, x1, 13 - h, g[2], 2); im.line(x0, 11, x1, 13 - h, g[4])
    return im


# ---------------------------------------------------------------- asked for by the story: Nell in bed, the inn
def nell_bed(f):
    """Nell asleep in the blue bed of props.bed, seen from above. f 1 = breathing in."""
    im = props.bed('#4870b0'); r = ramp('#4870b0', 5); H = ramp('#403878', 5)
    im.stamp(['....kkkkkk....',
              '..kkaaaabbkk..',
              '.kaaaaabbbbck.',
              'kaaaaabbbbbbck',
              'kaabbbbbbbbbck',
              'kabbcsscbsccck',
              'kabsssssssscck',
              'kbcseesseescck',
              'kbcpssssspccck',
              '.kcssssssssck.'], dict(k=H[0], a=H[4], b=H[3], c=H[1], s='#f8c098', p='#e89080', e='#683848'), 3, 5)
    y = 15 - f
    im.rect(2, y, 16, 28 - y, r[2]); im.rect(2, y, 16, 3, r[4]); im.rect(2, y + 3, 16, 1, r[1])
    im.rect(5 - f, y + 4, 10 + 2 * f, 22 - y, r[3]); im.rect(6, y + 4, 5 + f, 7, r[4]); im.rect(9, 21, 1, 4, r[2])
    im.rect(2, 26, 16, 2, r[1]); im.rect(3, y + 5, 1, 8, r[1]); im.rect(16, y + 5, 1, 8, r[1])
    return im

def inn():
    """the inn at Saltry: as wide and high as h_salt2, the door in the same place"""
    im = props_nature.house(64, '#4a8878', '#f0dcb0', 'plaster', 20, H=26, sign='bed', wins=False)
    props_nature.window(im, 53, 50); G = ramp('#5a9048', 5)
    im.rect(50, 60, 15, 5, INK); im.rect(51, 62, 13, 2, WD[3])                  # flower box
    for i, x in enumerate(range(51, 64, 2)): im.rect(x, 60, 2, 2, G[2 + i % 2]); im.put(x, 59 + i % 2, '#e86858' if i % 2 else '#f8e080')
    return im


def pup(v='r', step=None, dy=0, wag=0, head=0, lie=False, blink=False):
    """Crust, a small brown stray. v d/u/r; step 0..3 = running; wag -1..1; head 0 up .. 1 in the bowl; lie = curled up asleep"""
    c = Clay(26, 22); B = ramp('#965a34', 5, light=1.35); D = ramp('#5c3424', 4); W = ramp('#ecd8b0', 4, dark=.6, light=1.06)
    cx, gy = 13, 20.2; side = v == 'r'
    if lie:
        c.group().ball(cx - 1, gy - 3.6 + dy, 0, 7.4, 4.2 - dy * .4, 4, B)
        c.group().limb((cx - 7, gy - 2.4, 6), (cx - 1, gy - .8, 7), 1.5, 1.1, D)          # tail round the paws
        c.group().ball(cx + 4.4, gy - 3.2, 8, 3.6, 2.9, 3, B); c.ball(cx + 7, gy - 1.9, 9, 2.0, 1.5, 2, W)
        c.group().limb((cx + 3, gy - 5, 11), (cx + 1.6, gy - 2.2, 11), 1.4, 1.1, D)
        im = c.render(); im.rect(int(cx + 5), int(gy - 3), 2, 1, INK); im.put(int(cx + 8), int(gy - 3), INK); return im
    top = gy - 7 + dy
    if side:
        SW = [(-2.6, 2.6), (-.6, .8), (2.4, -2.4), (.4, -.6)]
        a, b = SW[step] if step is not None else (0, 0)
        for lx, k, z in ((-4, a, 3), (4, b, 3), (-3, b * .8, -6), (5, a * .8, -6)):
            up = 1.2 if step is not None and k > 1 else 0
            c.group().limb((cx + lx - 1, top + 2, z), (cx + lx - 1 + k, gy - 1 - up, z), 1.3, 1.1, B if z > 0 else D)
        c.group().limb((cx - 6, top - 1, 0), (cx - 9 + abs(wag), top - 5 - wag, 0), 1.3, .9, B)
        c.group().ball(cx - 1, top, 0, 6, 3.4, 4, B); c.ball(cx + 3, top + .4, 1, 3.4, 3.6, 4, B); c.ball(cx + 4.4, top + 2, 3, 1.8, 1.8, 2, W)
        hx, hy = cx + 6 + head * .6, top - 4 + head * 7
        c.group().ball(hx, hy, 8, 3.4, 3.2, 3, B); c.ball(hx + 3, hy + 1.3, 9, 2.2, 1.6, 2, W)
        fl = 1.4 if step in (1, 3) else 0
        c.group().limb((hx - 1.6, hy - 2, 12), (hx - 2.8 - fl, hy + 1.6 - fl * 1.4, 12), 1.5, 1.2, D)
    else:
        k = 0 if step is None else (1.6, 0, -1.6, 0)[step]
        for i in (-1, 1): c.group().limb((cx + i * 2.6, top + 2, 4), (cx + i * 2.8, gy - 1 - max(0, i * k), 4), 1.4, 1.2, B)
        c.group().ball(cx, top, 0, 4, 4, 4, B)
        if v == 'd':
            c.ball(cx, top + 1.6, 4, 2, 2, 2, W); c.group().limb((cx + 2, top + 1, -8), (cx + 6 + wag * 1.2, top - 2.4 - wag, -8), 1.2, .9, B)
            hx, hy = cx, top - 4 + head * 5; c.group().ball(hx, hy, 9, 3.9, 3.4, 3, B); c.ball(hx, hy + 1.7, 12, 1.9, 1.5, 2, W)
        else:
            hx, hy = cx, top - 5; c.group().ball(hx, hy, -8, 3.8, 3.4, 3, B)
            c.group().limb((cx, top + 1, 8), (cx + wag * 2.6, top - 3.4, 9), 1.3, .9, D)
        for i in (-1, 1): c.group().limb((hx + i * 3, hy - 2, 14 if v == 'd' else -4), (hx + i * 4.6, hy + 1.4, 14 if v == 'd' else -4), 1.4, 1.1, D)
    im = c.render(); x, y = int(round(hx)), int(round(hy))
    if side:
        im.rect(x + 1, y - (0 if blink else 1), 1 + blink, 1 if blink else 2, INK); im.rect(x + 4, y, 2, 1, INK)
    elif v == 'd':
        for ex in (x - 2, x + 1): im.rect(ex, y - (0 if blink else 1), 1, 1 if blink else 2, INK)
        im.rect(x - 1, y + 1, 2, 1, INK)
    return im


def osk_scarf(v, dy=0):
    """a knitted scarf over Osk's own picture (24x32, origin 12,32); it keeps its colour while he is grey"""
    im = Canvas(24, 32); R = ramp('#c84840', 5); k = dict(k=R[0], d=R[1], m=R[2], l=R[4], w='#f8ecd0', s='#c8b090')
    if v == 'd': im.stamp(['.kwwllwwllmk.', 'kwwllwwllmmdk', '.kddsmmdsddk.', '..kkmmmkkkk..', '...kwwsk.....', '...kllmk.....', '...kwwsk.....', '...kllmk.....', '...kwsws.....'], k, 5, 17 + dy)
    elif v == 'u': im.stamp(['.kwwllwwllmk.', 'kwllwwllwmmdk', '.kddssddsddk.', '..kkkkkkkkk..'], k, 5, 17 + dy)
    else: im.stamp(['.kwwllwwlmk.', 'kwllwwllmmdk', '.kddssddsdk.', '..kkmmdkkk..', '...kwwsk....', '...kllmk....', '...kwwsk....', '...kwsws....'], k, 6, 17 + dy)
    return im


# ---------------------------------------------------------------- the Old Road
def milestone(k):
    """18x25, a squat road stone, leaning a little. bell: a bell and the miles; vane: the same stone, a crescent moon cut over the bell; mossy; broken: the top lies beside it"""
    p = Pic(18, 25, dict(a='#d8d8d0', b='#a8a8b0', c='#787890', d='#505068', k='#181028', m='#88b050', n='#507840', w='#f0f0e8'), {'m': 'n'})
    lean = 0 if k == 'broken' else .7
    if k == 'broken':
        st = p.fill('b', '3,24! 2.6,14 5,12.5! 7,14.5! 9,12! 11,14! 14,11.5! 14.6,24!'); p.fill('c', '12,11! 16,11! 16,25! 11.5,25! 12.4,18', st); p.fill('a', '2,12! 5,12.5! 4.6,17 5,23! 3,23!', st)
        p.stroke('a', '5,13.5 7,15.4 9,13 11,15', .8, .8, st)
        p.rows(6, 17, ['d.dd', 'dddd', '.d.d'])
    else:
        st = p.fill('b', '3,24! 2.6,%g 4,5 8,2.6 12.4,4.4 14.4,9 14.8,24!' % (12 + lean)); p.fill('c', '11,3 16,4 16,25! 11.4,25! 12.6,16 12.4,8', st); p.fill('a', '2,12 3.6,5 8,2 10,3.4 6.4,5.6 5,10 5,17 4.4,20 2,20', st); p.rows(5, 4, ['.ww', 'w..'])
        if k == 'vane': p.rows(5, 6, ['..ddd..', '.dad...', 'dad....', 'dad....', 'daad..d', '.daaad.', '..ddd..'])
        else: p.rows(6, 6, ['..d..', '.dcd.', '.dcd.', 'dcccd', 'ddddd', '..d..'])
        p.rows(5, 15, ['d.d.d.d', 'd.d.d.d', 'a.a.a.a']); p.rows(12, 9, ['d', '.d', 'd', '.d'])
    if k in ('mossy', 'broken'):
        if k == 'mossy': p.rows(3, 3, ['....mmmm', '..mmmmnm', '.mmnmmn.', 'mmn.mn..', 'mn..n...', 'n.......'])
        p.rows(3, 19, ['m.......mm.', 'mm.....mmnn', 'mnmm..mmnnm', 'nnmnmmnnmnn'])
    p.rows(2, 21, ['n..........nn.', 'mn.n.....nnmn.', 'nmnmn.n.nmnnmn']) if k != 'broken' else None
    p.tidy().edge('k'); return p.out()


def fallen_top():
    """16x10, the top of the broken milestone in the grass, half the bell on it"""
    p = Pic(16, 10, dict(a='#d8d8d0', b='#a8a8b0', c='#787890', d='#505068', k='#181028', m='#88b050', n='#507840'), {'m': 'n'})
    st = p.fill('b', '2,8! 1.6,5 4,2.4 9,2 13,3.6! 11.6,5.6! 14,7! 13,9!'); p.fill('a', '1,5 4,2 9,1.6 10,3 5,4 3,7', st); p.fill('c', '3,9! 14,6.6! 14,10! 3,10!', st); p.rows(6, 4, ['.dd', 'dcc', 'dcc', '.dd'])
    p.rows(2, 7, ['n....m..n', 'mn.nmn.nmn']); p.tidy().edge('k'); return p.out()


def dead_lamp(k, f=0):
    """20x42, one of Wick's twelve lamps: an old hooked road lamp, crooked, with a round lantern. dead: cracked glass, ivy, a web; catch: the first spark; lit"""
    p = Pic(20, 42, dict(a='#a8b0c0', b='#687088', c='#485068', d='#303450', k='#181028', g='#506878', h='#80a0a8', y='#f8d868', w='#fff8d0', o='#e88838', m='#88b050', n='#507840', r='#a86040'), {'m': 'n'})
    on = k == 'lit'
    # foot, crooked pole, crook with a curl
    p.fill('c', '2,41! 2,38.6! 4,37! 9,37! 11,38.6! 11,41!'); p.fill('b', '3,38! 5,37! 8,37! 8,38.6! 3,39!')
    p.stroke('c', '6.6,37 6,28 6.8,19 5.6,11 6.4,6 9.6,3.6 13,4.6 14,8', 3, 2, mid=2.6); p.stroke('a' if on else 'b', '5.8,37 5.2,28 6,19 4.8,11 5.8,6 9,3.2', .9, .8, mid=1.1)
    p.stroke('c', '6.4,12 9,11 10,8.6 8.6,7.4', 1.2, .8); p.rows(4, 24, ['bbbbb', 'ddddd']); p.rows(6, 31, ['r', 'r', '.r'])
    # lantern: cap, glass between two ribs, bottom ring
    p.rows(10, 9, ['...cc...', '..bccd..', '.bbcccd.', 'bbbccccd', 'dddddddd'])
    gl = {'dead': ['.ghggggd', '.hggkggd', '.hgkgggd', '.gggkggd', '.gggggkd', '.ggggggd', '..ggggd.'],
          'catch': ['.gggggg.', '.ghgggg.', '.ggooggd', '.goyyogd', '.goywogd', '.ggooggd', '..gggg..'],
          'lit': [['.oyyyyo.', '.yywwyyo', '.ywwwwyo', '.ywwwwyo', '.yywwyyo', '.oyyyyoo', '..oooo..'], ['.oyyyyo.', '.yyyyyyo', '.yywwyyo', '.ywwwwyo', '.ywwwwyo', '.oywwyoo', '..oooo..']][f]}[k]
    p.rows(10, 14, gl); p.rows(10, 21, ['.bccccd.', '..dccd..'])
    # ivy on the pole, a web in the crook
    p.rows(3, 26, ['....mm', '...mnm', '.mm.n.', 'mnmn..', '.n.mm.', '..mmnm', '.mnm.n', '.nm...', 'mmn...', 'mnmm..', '.nmnm.'])
    if k == 'dead': p.rows(8, 6, ['h.h.h', '.h.h.', 'h.h..'])
    p.tidy().edge('k'); return p.out()


def poster_post(k):
    """20x32, a poster nailed to a board on a post by the road; k as in poster()"""
    p = Pic(20, 32, dict(a='#d8a468', b='#b07840', c='#805030', d='#583428', k='#181028', m='#88b050', n='#507840'), {'m': 'n'})
    p.fill('b', '8,31! 8,2! 10,.8! 12,2! 12,31!'); p.fill('c', '10.6,1! 12,2! 12,31! 10.6,31!'); p.stroke('a', '8.6,2 8.6,30', .7, .7)
    p.fill('b', '1,3! 19,2.4! 19,21.6! 1,22.4!'); p.fill('c', '17,2! 19,2! 19,22! 1,23! 1,20.6! 17,20!'); p.stroke('a', '1.5,3.8 18,3.2', .9, .9); p.rows(2, 8, ['c', '.', '.', '.', 'c'])
    p.rows(9, 24, ['.d', 'd', '.d']); p.rows(5, 28, ['..m...n..', '.mn...mn.', 'nmnm.nmnm']); p.tidy().edge('k'); im = p.out(); im.blit(poster(k), 2, 3); return im


def barrier(t=0.):
    """40x46, the Vergers' road barrier across a gap of 32 px (x 4..36): a striped boom on a turning post, a round plate with Vane's moon, a forked rest. t: 0 shut .. 1 raised"""
    p = Pic(40, 46, dict(a='#f4ecd8', b='#d8c8b8', c='#a898a0', e='#8c78c8', f='#6450a0', g='#40346c', s='#a8a8b8', t='#787890', u='#505068', y='#f8e0a0', k='#181028', m='#88b050', n='#507840'), {'m': 'n'})
    # forked rest on the right
    p.fill('t', '31.6,44! 32,30! 36,30! 36.4,44!'); p.fill('u', '34.6,30! 36,30! 36.4,44! 34.6,44!'); p.stroke('s', '32.6,31 32.3,43', .7, .7)
    p.rows(30, 26, ['st...tu', 'st...tu', 'stt.ttu', '.sttuu.']); p.rows(31, 42, ['sttttu', 'tttuuu'])
    # turning post on the left: a stout pillar on a stone foot
    p.fill('t', '4,44! 4.4,24! 12,24! 12.4,44!'); p.fill('u', '10,24! 12,24! 12.4,44! 10,44!'); p.stroke('s', '5.2,25 5,43', .9, .9)
    p.rows(3, 21, ['.ssssssttu', 'sssssttttuu', 'uuuuuuuuuuu']); p.rows(3, 41, ['sstttttttuu', 'stttttttuuu', 'uuuuuuuuuuu'])
    # the boom, turned about its bolt
    an = t * 1.42; c, s = np.cos(an), np.sin(an); ox, oy = 8.5, 30.5
    for y in range(46):
        for x in range(40):
            dx, dy = x - ox, oy - y; u, v = dx * c + dy * s, -dx * s + dy * c
            if -6.5 <= u <= -2 and abs(v) <= 3.6: p.a[y, x] = 's' if v > 1.6 else 'u' if v < -1.6 or u > -3 else 't'
            elif -2 < u <= 29 and abs(v) <= 2.9 - (u > 28): p.a[y, x] = ('abc' if (u + v + 41) % 8 < 4 else 'efg')[0 if v > 1 else 1 if v > -1.6 else 2]
    p.rows(7, 29, ['.st.', 'stuu', 'tuuu', '.uu.'])
    # the plate with the moon
    cx, cy = ox + 14 * c, oy - 14 * s
    for y in range(46):
        for x in range(40):
            r = np.hypot(x - cx, y - cy)
            if r <= 5.3: p.a[y, x] = 'k' if r > 4.6 else 'g'
    p.rows(round(cx - 2), round(cy - 3), ['.yy..', 'yy...', 'yy...', 'yyy.y', '.yyyy', '..yy.'])
    p.rows(2, 40, ['m...........', '.m........mn', 'mnm.n...nmnm']); p.rows(30, 41, ['.m......', 'mnn...nm', 'nmnm.mnmn'[:8]])
    p.tidy().edge('k'); return p.out()


def culvert():
    """32x30, the mouth of an old drain in a rock wall, seen from the front: a ring of cut stones about a dark hole 16 px wide; below y 20 the hole is left open, so the water of the map shows"""
    p = Pic(32, 30, dict(a='#d0d0c8', b='#a0a0a8', c='#747488', d='#4c4c64', q='#0c0a1c', r='#1c2040', k='#181028', m='#88b050', n='#507840', y='#d8b870'), {'m': 'n'})
    cx, cy = 15.5, 14.
    joints = [np.radians(j) for j in (18, 48, 76, 104, 132, 162)]
    for y in range(30):
        for x in range(32):
            dx, dy = x - cx, cy - y; r = np.hypot(dx, dy); ax = abs(dx)
            if y <= cy:
                if r > 13.6: continue
                if r < 8: p.a[y, x] = 'r' if r > 6.6 and dx > 0 else 'q'; continue
                an = np.arctan2(dy, dx); j = min(abs(an - q) for q in joints) * r
                li = dx * -.5 + dy * .8
                p.a[y, x] = 'd' if j < .55 or r < 8.8 else 'a' if r > 12 and li > 2 else 'c' if r < 10 or li < -2 else 'b'
            else:
                if ax > 13.6: continue
                if ax < 8:
                    if y < 20: p.a[y, x] = 'r' if dx > 6.6 else 'q'
                    continue
                k = (y - 15) % 6
                p.a[y, x] = 'd' if k == 5 or ax < 8.8 else 'a' if k == 0 and dx < 0 or -13.6 < dx < -12.4 else 'c' if dx > 11 or k == 4 else 'b'
    # keystone with a worn bell
    p.rows(11, 0, ['daaaaaaabd', 'daaaaaabbd', 'daabdbabbd', '.dabdbbbd.', '.dadddbbd.', '.ddddddbd.', '..bbdbbcd.', '..dcccccd.'])
    # a wet edge where the water stands, moss, ivy
    p.rows(3, 27, ['ccddd', 'ddddd', 'ddddd']); p.rows(24, 27, ['ddddd', 'ddddd', 'ddddd'])
    p.rows(22, 1, ['mm....', 'nmmm..', '..nmmm', '...mnm', '....mn', '...nmm', '....nm', '...mm.', '...nmn', '....m.'])
    p.rows(2, 22, ['m...', 'mm..', 'nmm.', 'nmnm']); p.rows(8, 7, ['.m', 'mn', 'n.'])
    p.tidy().edge('k'); return p.out()


def cart_track(glint=-1, shard=True):
    """28x30, flat on the road: two deep ruts that go north, and in the left one a long splinter of blue glass. glint 0..2: a spark on it; shard False: only the ruts"""
    p = Pic(28, 30, dict(e='#a07c50', d='#80603c', c='#604630', l='#d8b880', g='#58a8d8', G='#a8e0f8', h='#306898', w='#ffffff', k='#181028'))
    for s, x0 in enumerate((6, 21)):
        for y in range(30):
            x = x0 + round(.9 * np.sin(y * .23 + s * .6)); n = (y * 7 + s * 3) % 11
            if y in (0, 29) or y in (1, 28) and n < 5: continue
            for i, q in enumerate('eccdl'): p.a[y, x - 2 + i] = q
            if n == 2: p.a[y, x - 3] = 'e'
            if n == 5: p.a[y, x + 3] = 'l'
            if y % 4 == 1: p.a[y, x] = 'd'          # marks of the wheel's nails
            if y < 4 or y > 25: p.a[y, x - 2] = ' ' if n % 2 else 'e'; p.a[y, x + 2] = ' ' if n % 2 else 'l'
    # hoof marks between
    for x, y in ((11, 5), (15, 12), (11, 20), (15, 26)): p.rows(x, y, ['d.d', 'd.d', '.e.'])
    if shard:
        p.rows(3, 9, ['.....kk', '....kGk', '...kGgk', '...kGhk', '..kGgk.', '..kGhk.', '.kGghk.', '.kGgk..', 'kwghk..', 'kGhk...', '.kk....'])
        if glint == 0: p.rows(6, 11, ['w'])
        if glint == 1: p.rows(4, 9, ['..w..', '..w..', 'wwwww', '..w..', '..w..'])
        if glint == 2: p.rows(5, 10, ['w.w', '.w.', 'w.w'])
    return p.out()


DECK = dict(a='#e0b078', b='#b07840', c='#805030', d='#583428', p='#f4ecd8', P='#d0c0b8', v='#9080c8', V='#6858a0', k='#181028', q='#88a8d0', r='#5878a8', s='#405888', t='#304068', w='#ffffff', W='#d8d0d8', f='#f8c8a0', F='#d89878', x='#a8a0b0', m='#88b050', n='#507840')


def deck_chair(k='empty'):
    """24x34, a wooden deck chair of the Quiet House seen from the front, the sling in Vane's violet and cream: empty; back = seen from behind; folded = shut, as it lies on a stack (24x9)"""
    if k == 'folded':
        p = Pic(24, 9, DECK); p.fill('b', '0,2! 23,2! 23,7! 0,7!'); p.rows(1, 2, ['a' * 22]); p.rows(1, 6, ['c' * 22])
        p.rows(4, 3, ['pvvppvvppvvppvv', 'pvvppvvppvvppvv', 'PVVPPVVPPVVPPVV']); p.rows(1, 3, ['bd', 'db', 'cd']); p.rows(20, 3, ['db', 'bd', 'dc']); return p.edge('k').out()
    p = Pic(24, 34, DECK)
    def rail(x, y0, y1, w=2):
        for y in range(y0, y1): p.rows(x, y, [('ab' if w == 2 else 'abc')])
        p.rows(x, y1, ['cd' if w == 2 else 'cdd'])
    if k == 'back':
        rail(2, 7, 30); rail(20, 7, 30)
        p.rows(2, 6, ['a' * 20, 'b' * 20, 'c' * 20])
        for y in range(9, 23): p.rows(4, y, ['PVVVPPVVVPPVVVPP' if y < 11 or y > 20 else 'pvvvppvvvppvvvpp'])
        p.rows(4, 23, ['bbbbbbbbbbbbbbbb', 'dddddddddddddddd'])
        for i in range(6): p.rows(5 + i // 2, 25 + i, ['bc']); p.rows(17 - i // 2, 25 + i, ['bc'])
        return p.tidy().edge('k').out()
    # hind legs, rails, top bar
    p.rows(4, 25, ['cd', 'cd', 'cd', 'cd']); p.rows(18, 25, ['cd', 'cd', 'cd', 'cd'])
    rail(3, 3, 24); rail(19, 3, 24); p.rows(3, 2, ['a' * 18, 'b' * 18, 'c' * 18])
    # the sling hangs through: dark in the deep of the seat, light again to the front bar
    for y in range(5, 28):
        dark = 14 <= y <= 19 or y == 5
        p.rows(5, y, ['PVVPPVVPPVVPPV' if dark else 'pvvppvvppvvppv'])
    # arms, front bar, front legs
    for x in (1, 19): p.rows(x, 15, ['aaab', 'aabb', 'abbb', 'cccc', 'dbcd']); p.rows(x + 1, 20, ['bc'] * 11 + ['dd'])
    p.rows(2, 27, ['a' * 20, 'b' * 20, 'd' * 20]); return p.tidy().edge('k').out()


def sleeper(who, f=0):
    """24x34, a sleeper in a deck chair under the blanket of the house, everyone with the same slip. who 1..6 = the talks rest_1 .. rest_6; f 1: breathed in, the blanket is a pixel higher.
    1 the slip shows on top; 3 hands one upon the other; 4 lips pursed; 5 one stripe of the blanket worn away; 6 seen from behind, the chair faces the wall"""
    import people as P
    L = P.look(**P.PEOPLE[('granny', 'farmwife', 'gramps', 'sailor', 'fisher2', 'miller')[who - 1]])
    im = Canvas(24, 34)
    if who == 6:
        h = P.person(L, 'u').a; top = np.nonzero(h[..., 3])[0].min(); hd = Canvas(24, 9); hd.a[:] = h[top:top + 9]; im.blit(hd, 0, 0)
        im.blit(deck_chair('back'), 0, 0); return im
    im.blit(deck_chair(), 0, 0)
    h = P.person(L, 'd', blink=True).a; top = np.nonzero(h[..., 3])[0].min(); hd = Canvas(24, 17); hd.a[:] = h[top:top + 17]; im.blit(hd, 0, 0)
    if who == 4: im.rect(11, 12, 2, 1, '#a04850')
    p = Pic(24, 34, DECK); y0 = 15 - f
    for y in range(y0, 31):
        u = y - y0; w = 8 if u < 2 else 9 if y < 26 else 8 if y < 29 else 7
        for x in range(12 - w, 12 + w):
            e = x - (12 - w); q = 'q' if u == 1 else 'r'
            if x in (6, 7) or x in (16, 17) and who != 5: q = 'p' if e and x < 17 else 'P'
            if x > 18 or y > 28: q = {'r': 's', 'q': 'r', 'p': 'P'}.get(q, q)
            if y == 24 + (abs(x - 12) > 5): q = {'r': 's', 'p': 'P'}.get(q, q)
            p.a[y, x] = q
    p.rows(5, y0, ['pppppppppppppp', 'PPPPPPPPPPPPPP'])                       # the sheet turned down over it
    for i, x in enumerate((10, 9, 9, 10, 10, 11)): p.rows(x, 19 + i, ['s' if i % 5 else 'r'])      # folds: over the arm, between the legs
    for y in range(22, 30): p.rows(12, y, ['t'])
    p.rows(7, 26, ['.qqq..qqq.', 'qqrrsqqrrs', 'qrrsttrrst', 'rsstt.ssstt'[:10]])      # the feet
    if who == 3: p.rows(8, y0 + 4, ['..ffff..', 'xffFffFx', '.FffffF.'])
    y = y0 + (3 if who != 3 else 8); x = 11 if who != 2 else 9; p.rows(x, y, ['wwwwW', 'wxxxW', 'wwwwW'])
    im.blit(p.edge('k').out(), 0, 0); return im


def chair_stack():
    """24x34, three deck chairs folded and stacked, a slip on top"""
    im = Canvas(24, 34)
    for i, (x, y) in enumerate(((0, 24), (1, 17), (-1, 10))): im.blit(deck_chair('folded'), x, y)
    p = Pic(24, 34, DECK); p.rows(8, 8, ['wwwwwww', 'wxxxxwW', 'wxxxwwW', 'wwwwwWW']); im.blit(p.edge('k').out(), 0, 0); return im


def brush_bucket(f=0):
    """22x18, a bucket of soap water with a scrubbing brush leaning on it, for washing the posters off; f 0, 1: the foam and a bubble"""
    p = Pic(22, 18, dict(a='#c8d0d8', b='#98a0b0', c='#687088', d='#444860', w='#ffffff', W='#c8e8f8', q='#88c0e0', e='#e0b078', f='#b07840', g='#805030', h='#f0e0a0', i='#c8a868', k='#181028'))
    p.fill('b', '2,6! 15,6! 13.4,17! 3.6,17!'); p.fill('c', '11.6,6! 15,6! 13.4,17! 10.6,17!'); p.fill('a', '3.2,7! 5,7! 5.8,16! 4.4,16!')
    p.rows(3, 9, ['cccccccccccc']); p.rows(4, 14, ['cccccccccc']); p.rows(4, 16, ['dddddddddd'])
    p.rows(2, 3, ['...ww.wWw....', '.wwwwWwwwwW..', 'wwwWwwwwwWwwW', 'WqwwwWWwwqWWq'] if not f else ['....wwW.ww...', '.wwwwwwwwWwW.', 'wWwwwWwwwwwwW', 'WwwqWwwwWwwWq'])
    p.rows(1, 8, ['d', 'd', 'd', 'cd'][:3]); p.rows(15, 8, ['d', 'd', 'c'])
    p.stroke('d', '2,8 4,12 9,13.4 13.4,12 15,8', .8, .8)                        # the handle hangs down in front
    # brush, its back to the bucket
    p.rows(15, 7, ['.eef', '.eef', '.effh', 'eefhi', 'eefhi', 'eefih', 'effhi', 'effhi', 'effi.', 'ffg..', 'fg...'][:11])
    im = p.edge('k').out(); im.rect(8 if f else 5, 0 if f else 1, 2, 2, '#c8e8f8'); im.put(8 if f else 5, 0 if f else 1, '#ffffff'); return im


TEA = dict(a='#fff8ec', b='#e8dcd0', c='#c0b0b8', d='#8c7c94', r='#d86858', R='#a84050', t='#58a098', T='#387078', u='#a0d8c8', y='#f0c860', Y='#b88838', o='#c07848', O='#804830', p='#f0a0a8', e='#e0b078', f='#b07840', g='#805030', h='#583428', s='#c8d0d8', S='#8890a8', z='#505870', w='#ffffff', k='#181028', m='#88b050', n='#507840')
TEAPOT = ['...t....', '..uttT..', '.utttTtt', 'tuttttT.', 'T.ttttT.', '.tttTTT.', '..TTTT..']
CUP = ['waaaa', 'aobcb.'[:5], '.bbc.']


def tea_cake():
    return ['...pp.pppp..', '..pppp.pppp.', '.pppp..ooppp', 'bpppp.poOobb', 'oobbbppoOooo', 'ooooooooOooO', '.OOOOOOOOOO.']


def steam(p, x, y, f):
    p.rows(x, y, [['.w.', 'w..', '.w.', '..w', '.w.'], ['..w', '.w.', 'w..', '.w.', '..w'], ['.w.', '..w', '.w.', 'w..', '.w.']][f])


def tea_table(f=0):
    """34x30, the checkpoint table after the ending: a cloth, a teapot, two cups, a cake with one slice gone, a form pinned to the cloth; f 0..2: steam"""
    p = Pic(34, 30, TEA)
    for x in (4, 27): p.rows(x, 24, ['fgh', 'fgh', 'fgh', 'fgh', 'ghh'])
    p.fill('a', '2,10! 32,10! 33,17! 1,17!'); p.rows(1, 17, ['c' * 32])
    for i in range(32):                                                          # the hanging cloth: checked hem, folds
        n = 7 + (i % 8 in (2, 3, 4, 5))
        for j in range(n): p.a[18 + j, 1 + i] = 'r' if j == n - 2 and i % 4 < 2 or j == n - 3 and i % 4 > 1 else 'c' if i % 8 == 7 or j == n - 1 else 'b'
    p.rows(3, 7, ['....']); p.rows(5, 5, TEAPOT); p.rows(13, 12, CUP)
    p.rows(19, 5, tea_cake()); p.rows(18, 12, ['cbbbbbbbbbbbbc', '.cccccccccccc.']); p.rows(5, 13, CUP)
    p.rows(14, 18, ['aawaaa', 'addddb', 'adddab', 'aaaaab', 'abbbbb']); p.rows(16, 18, ['Rr'])
    p.edge('k'); steam(p, 14, 6, f); return p.out()


def tea_stall(f=0):
    """52x58, the tea stall on the Old Road after the ending: a hand cart with a striped awning, urn, cups, a cake under glass, a sign with a cup; f 0..2: steam, the sign swings"""
    p = Pic(52, 58, TEA, )
    # back posts, back wall in the shade with a shelf of cups and tins
    p.fill('h', '6,14! 46,14! 46,36! 6,36!'); p.rows(8, 24, ['g' * 36, 'O' * 36])
    for i, x in enumerate((9, 15, 21)): p.rows(x, 21, ['bbbb', 'bccb', '.cc.'])
    p.rows(28, 18, ['yyyY', 'yRRY', 'yRRY', 'yyyY', 'YYYY', 'YYYY']); p.rows(34, 19, ['tttT', 'taaT', 'taaT', 'tttT', 'TTTT']); p.rows(40, 20, ['rrR', 'ryR', 'rrR', 'RRR'])
    for x in (4, 45): p.rows(x, 13, ['efg'] * 24)
    # urn, cake under glass, cups on the counter
    p.rows(9, 25, ['...zz...', '..sSSz..', '.wsSSSz.', '.wssSSz.', '.wssSSz.', '.wssSSz.', '.wssSSzz', '.sssSSz.', '..zyYz..', '.zzzzzz.'])
    p.rows(33, 28, tea_cake()); p.rows(22, 32, CUP); p.rows(27, 32, CUP)
    # counter, front boards
    p.rows(2, 35, ['e' * 48, 'e' * 47 + 'f', 'g' * 48]); p.fill('f', '4,38! 48,38! 48,50! 4,50!')
    for y in (41, 45, 49): p.rows(4, y, ['g' * 44])
    p.rows(4, 38, ['g' * 44]); p.rows(46, 38, ['g', 'g', 'g', 'h'] * 3)
    p.rows(17, 39, ['aaaaaaaaaaaaaaaaaa', 'aRRR.RR..RR..aaaab'.replace('.', 'a'), 'aaRaaRaaRaaRataaTb', 'aaRaaRRaRRRRattTTb', 'aaRaaRaaRaaRattTab', 'aaRaaRRaRaaRaaaaab', 'abbbbbbbbbbbbbbbbb'])
    # wheel, prop leg, handles
    for y in range(42, 57):
        for x in range(6, 21):
            r = np.hypot(x - 13, y - 49)
            if 5.2 < r <= 7.3: p.a[y, x] = 'e' if x - 13 + y - 49 < -4 else 'f' if x + y < 66 else 'g'
            elif r <= 1.7: p.a[y, x] = 'y'
            elif r <= 5.2: p.a[y, x] = 'f' if x == 13 or y == 49 else 'h'
    p.rows(42, 50, ['fgh', 'fgh', 'fgh', 'fgh', 'fgh', 'ghh'])
    # awning: stripes of six, a scalloped edge
    for x in range(1, 51):
        s = (x - 1) // 5 % 2; top = 3 if 4 < x < 47 else 5
        for y in range(top, 15): p.a[y, x] = ('a' if y < 11 else 'b') if s else ('r' if y < 11 else 'R')
        for y in range(15, 18 - ((x - 1) % 5 in (0, 4))): p.a[y, x] = 'c' if s else 'R'
        p.a[11, x] = 'c' if s else 'R'
        if x % 5: p.a[top, x] = 'w' if s else 'p'
    p.edge('k'); steam(p, 23, 26, f); return p.out()


def quiet_house(k='idle', f=0):
    """The Quiet House: a tall-roofed cottage kept too tidy. idle = every window dark and curtained but one upstairs, ajar = the same with the
    door open, open = every window and the door wide open and the curtains out in the wind (f = 0..3)."""
    W, x0, wy = 80, 4, 42; R = ramp('#806890', 5); B = ramp('#d8d0c0', 5); FR, FD, SL = '#583828', '#40282c', '#a87848'
    im = props_nature.house(W, '#806890', '#d8d0c0', 'plank', None, wins=False); foot = im.h
    air = k == 'open'; wave = [0, 1, 2, 1][f % 4]

    def win(x, y, lit=False, i=0):                       # x, y = the glass, 9 x 10
        im.rect(x - 1, y - 1, 11, 12, FR)
        if air:
            im.rect(x, y, 9, 10, '#f0b858'); im.rect(x, y, 9, 3, '#c88840'); im.rect(x, y + 3, 9, 1, '#e0a048')
            for sx, a, b in ((x - 5, 0, 1), (x + 10, 1, 0)):          # the two casements folded back against the wall
                im.rect(sx, y - 1, 4, 12, FR); im.rect(sx + 1, y, 2, 10, '#a8d0e0'); im.rect(sx + 1, y, 2, 3, '#e0f4f8'); im.rect(sx + 1, y + 5, 2, 1, FR)
            im.rect(x - 2, y + 11, 13, 2, SL); im.rect(x - 2, y + 12, 13, 1, FD)
            v = (wave + i) % 3                                         # the curtains blow out over the sill
            for r in range(10):
                w = 3 if r < 2 else 2; im.rect(x, y + r, w, 1, '#e07868'); im.rect(x + 9 - w, y + r, w, 1, '#e07868'); im.put(x + w - 1, y + r, '#a04858'); im.put(x + 9 - w, y + r, '#f8b8a0')
            bl = [['hwwws......', 'hwwwwws....', '.hwwwwwwws.', '..shwwwwwws', '....sshwws.', '.......ss..'],
                  ['hwwws......', 'hwwwwwwws..', '.hwwwwwwwws', '..shwwwwws.', '....sssss..', '...........'],
                  ['hwwws......', 'hwwwws.....', '.hwwwwws...', '.shwwwwwws.', '..shwwwwwws', '....sssss..']][v]
            im.stamp(bl, {'h': '#f8b8a0', 'w': '#e07868', 's': '#a04858'}, x + 1, y + 7)
        elif lit:
            im.rect(x, y, 9, 10, '#f8d878'); im.rect(x, y, 9, 2, '#f8f0c0'); im.rect(x + 3, y + 3, 3, 5, '#fff8d8')
            im.rect(x, y, 1, 10, '#e8a850'); im.rect(x + 8, y, 1, 10, '#e8a850')
            im.rect(x + 4, y, 1, 10, FR); im.rect(x, y + 5, 9, 1, FR); im.rect(x - 2, y + 11, 13, 2, '#e8b868'); im.rect(x - 2, y + 12, 13, 1, SL)
        else:
            im.rect(x, y, 9, 10, '#384868')
            for r in range(10): im.rect(x, y + r, 3, 1, '#7088a8'); im.rect(x + 6, y + r, 3, 1, '#7088a8')      # drawn curtains
            im.rect(x + 1, y, 1, 10, '#5870a0'); im.rect(x + 7, y, 1, 10, '#5870a0'); im.rect(x, y, 9, 1, '#90a8c0')
            im.rect(x + 4, y, 1, 10, FR); im.rect(x, y + 5, 9, 1, FR); im.rect(x - 2, y + 11, 13, 2, SL); im.rect(x - 2, y + 12, 13, 1, FD)

    for i, cx in enumerate((24, 64)):                    # two gables in the roof: the rooms upstairs
        y = 14
        im.rect(cx - 9, y + 8, 19, 18, INK); props_nature.wallfill(im, cx - 8, y + 8, 17, 17, B, 'plank')
        for r in range(11):
            h = r + 1
            im.rect(cx - h - 1, y + r, 2 * h + 3, 1, INK)
        for r in range(1, 11):
            h = r; im.rect(cx - h, y + r, 2 * h + 1, 1, B[3] if r > 4 else R[2])
            im.rect(cx - h, y + r, min(4, h + 1), 1, R[4] if r < 10 else R[3]); im.rect(cx + max(1, h - 3), y + r, min(4, h), 1, R[2] if r < 10 else R[1])
        im.rect(cx - 10, y + 11, 3, 1, INK); im.rect(cx + 8, y + 11, 3, 1, INK)
        win(cx - 4, y + 11, lit=(i == 0), i=i)
    for i, x in enumerate((14, 65)): win(x, wy + 9, i=i + 1)
    dx = x0 + W // 2 - 8                                  # the door with its two scrubbed steps
    im.rect(dx - 2, foot - 23, 20, 23, FD); im.rect(dx - 1, foot - 22, 18, 2, SL); im.rect(dx, foot - 20, 1, 18, SL)
    if k == 'idle':
        im.rect(dx + 1, foot - 20, 14, 18, '#486078'); im.rect(dx + 1, foot - 20, 14, 1, '#7090a8'); im.rect(dx + 1, foot - 20, 1, 18, '#7090a8')
        for px in (dx + 3, dx + 9):
            for py, ph in ((foot - 18, 6), (foot - 10, 6)): im.rect(px, py, 4, ph, '#304058'); im.rect(px, py + ph - 1, 4, 1, '#7090a8')
        im.rect(dx + 12, foot - 11, 2, 2, '#f0c850')
    else:
        im.rect(dx + 1, foot - 20, 14, 18, '#281c28' if not air else '#a86838')
        if air: im.rect(dx + 1, foot - 20, 14, 4, '#70402c'); im.rect(dx + 4, foot - 8, 8, 6, '#d89850')
        im.rect(dx + 1, foot - 20, 3, 18, '#486078'); im.rect(dx + 1, foot - 20, 1, 18, '#7090a8'); im.rect(dx + 4, foot - 20, 1, 18, FD)
    im.rect(dx - 1, foot - 2, 18, 2, '#c8c0c8'); im.rect(dx - 1, foot - 1, 18, 1, '#888098')
    return im


def pale_crab(k='idle', f=0, legs=0, flip=False):
    """20x14, a very small pale crab, no bigger than Nell's boot. k: idle (f = claws and eyes a little higher), wave (f = claw 0..1), sit (legs folded),
    up (sits, seen from behind), side (sits, looks right; flip = left). legs 0..2 = steps of the walk"""
    p = Pic(20, 14, dict(a='#fff4e0', b='#ecd0b8', c='#c09a94', d='#80647c', e='#e8a090', w='#ffffff', k='#181028'), {'a': 'd', 'b': 'd', 'c': 'd', 'w': 'd', 'e': 'd'})
    R = lambda x, y, r: p.rows(19 - x - max(map(len, r)) + 1, y, [s.ljust(max(map(len, r)), '.')[::-1] for s in r]) if flip else p.rows(x, y, r)
    y = 1 if k in ('sit', 'up', 'side') else 0
    if k == 'side':
        R(5, 6, ['..aaaaa..', '.aaaaaabb', 'aaababbbb', 'bbbbbbbbc', '.cbbbbcc.']); R(10, 3, ['wk.wk', 'kk.kk', '.c..c']); R(13, 9, ['.ae', 'abb', '.bc']); R(5, 11, ['cc.cc.c']); return p.edge('k').out()
    if k == 'up':
        R(6, 5, ['.aaaaaa.', 'aaaaaabb', 'aabaabbb', 'abbbbbbc', 'bcbbbcbc', '.cccccc.']); R(7, 3, ['a....b', 'c....c'])
        R(3, 8, ['.ab', 'abb', 'bc.']); R(14, 8, ['bb.', 'bbc', '.cc']); R(5, 11, ['c.c....c.c']); return p.edge('k').out()
    R(6, 5 + y, ['.aaaaaa.', 'aaaaaabb', 'aababbbb', 'abbbbbbc', '.bccccc.']); u = f if k == 'idle' else 0
    R(6, 2 + y - u, ['wk....wk', 'kk....kk', '.c....c.'] + ['.c....c.'] * u)
    if k == 'sit': R(3, 9, ['.ab', 'ebb', '.ec']); R(14, 9, ['ab.', 'bbe', 'ce.'])
    else:
        R(2, 3 - u, ['e.a.', 'ab.a', 'abbb', '.bb.', '..bc'] + ['..bc'] * u)
        if k == 'wave': R(14, 1 if f else 2, ['.e.a', '.ab.', '.abb', '.bb.', '.b..', 'cb..'] if f else ['..ea', '.ab.', '.bbb', '.bb.', 'cb..'])
        else: R(14, 3 - u, ['.a.e', 'a.bb', 'bbbc', '.bc.', 'cb..'] + ['cb..'] * u)
    if k == 'sit': R(5, 11, ['cc......cc'])
    else: R(3, 9, [['.cc', 'c.c', 'c.c'], ['.cc', '.cc', 'c..'], ['ccc', 'c.c', '..c']][legs]); R(14, 9, [['cc.', 'c.c', 'c.c'], ['ccc', 'c.c', 'c..'], ['cc.', 'cc.', '..c']][legs])
    return p.edge('k').out()


def flat_rock():
    """40x22, a low rock with a flat top: room for the clapper on the left and the handbell on the right"""
    p = Pic(40, 22, dict(a='#a8b8c0', b='#8494a8', c='#5c6888', d='#3c4468', e='#282c4c', k='#181028', m='#70a090', n='#487878', w='#e0dcd0'), {'m': 'n', 'w': 'd'})
    st = p.fill('c', '2,19! 1.5,11 3,7! 8,3! 17,2! 31,2.4! 36.6,5.4! 38.6,11 38,19! 30,21 10,21')
    p.fill('d', '25,13! 31,12! 38.6,8! 40,22! 28,22! 26,18!', st); p.fill('d', '9,14! 14,14.4! 15,18! 12,21! 9,21! 10,17!', st); p.fill('e', '2,19! 14,20.4 26,20.2 38,18! 38,22! 2,22!', st)
    top = p.fill('b', '2,8.6! 4,6! 8.6,3! 17,2! 31,2.4! 36.6,5.4! 38,8! 32,11.6! 24,12.6! 13,12.8! 6,11.4!', st)
    p.stroke('a', '3,9 6.4,11 13,12.2 24,12 31.6,11 37,8.2', .8, .6, st, mid=1); p.fill('a', '7,6! 11,4! 20,3.4! 25,4! 17,5.6! 10,7.4!', st)
    p.stroke('c', '29,3 27.4,5.4 29,7.6 27.6,11', .6, .8, st, mid=1); p.stroke('c', '12,9.4 15,10 17,9.4', .5, .5, st, mid=.9); p.stroke('d', '27.6,12 29,15 27.6,18', .8, .5, st, mid=1)
    p.stroke('b', '17,15 18,18', .8, .5, st); p.stroke('c', '33,14 35,17', .8, .5, st, mid=1.4); p.stroke('b', '4.4,12.6 5,16', .8, .5, st)
    p.rows(3, 16, ['.m..', 'mnm.', 'nnmn', '.nn.']); p.rows(34, 15, ['..m', '.mn', 'mnn']); p.rows(20, 16, ['.w.', 'wcw']); p.rows(23, 18, ['ww'])
    p.tidy().edge('k'); return p.out()


def mound(k='idle'):
    """28x26, a grassy hump of earth in the place of a wall (the cell is x 6..21, y 10..25). idle: whole, with a crack a blast can open; open: blown apart,
    a bank left and right, clods on the ground, the middle free to walk. No bones, no gravestone"""
    p = Pic(28, 26, dict(a='#b8e070', b='#80c050', c='#509848', d='#306848', e='#d8a068', f='#a87048', g='#704830', h='#442838', s='#b8c0c0', t='#707890', k='#181028'), {'s': 't'})
    if k == 'idle':
        m = p.fill('c', '0.6,25! 0.4,20 2.4,13.6 6,8.6 11,5.4 16,5 21,7.6 25.4,13 27.6,20 27.4,25!')
        p.fill('b', '2.4,18 5,12.6 9,8.4 14,6 19,7 20,9.6 15,11 9,13.6 5,18.6', m); p.fill('a', '6.4,11.6 10,8 15,6.6 17.6,7.6 13.6,9.4 9,11.6', m)
        p.fill('d', '23,10.6 27.8,18 27.8,26! 20.4,26! 23.6,18', m)
        p.fill('f', '0,21.4! 2,20.6! 4,21.6! 6,20.4! 9,21.8! 12,20.8! 16,21.8! 19,20.6! 22,21.8! 25,20.8! 28,21.8! 28,26! 0,26!', m); p.fill('g', '0,24 9,23.6 19,24 28,23.2 28,26! 0,26!', m)
        p.stroke('g', '15.6,6 13.6,9 15.8,12 12.6,15.6 14.8,19 13.4,25', 2.2, 3, m, mid=2.6); p.stroke('h', '15,7.4 13.6,9.4 15.4,12 12.8,15.6 14.8,19.4 13.6,25', .8, 1.6, m, mid=1.3)
        p.stroke('h', '15.6,12 19,12.6 21,15 24,15.4', 1.2, .6, m, mid=.9); p.stroke('h', '13,15.6 9,15 7,17.4 4.6,17.6', 1.2, .6, m, mid=.9); p.stroke('e', '12,9.4 13.8,12 11,15', .5, .5, m, mid=.6)
        p.rows(3, 21, ['.ss.', 'sstt', '.tt.']); p.rows(21, 21, ['ss.', 'stt', '.t.']); p.rows(8, 23, ['.e.', 'eff']); p.rows(17, 23, ['ee', 'fg'])
        for x, y in ((5, 14), (18, 9), (9, 18), (18, 17)): p.rows(x, y, ['a.a', '.a.'] if x < 18 or y < 10 else ['b.b', '.b.'])
        for x, y in ((3, 20), (10, 21), (17, 21), (24, 21)): p.rows(x, y, ['c'])
    else:
        l = p.fill('c', '0.4,25! 0.4,20 1.6,15 4,12 6,13! 6.6,16! 8,19! 7.4,22! 9,25!'); r = p.fill('c', '27.6,25! 27.6,19 26,14 23.4,11.4 21.6,12.6! 21,16! 19.6,19! 20.4,22! 18.8,25!')
        p.fill('b', '1,20 2.4,15.6 4.4,13 5.4,14 3.6,18 2,21', l); p.fill('d', '25,14 27.8,19 27.8,26! 25,26!', r); p.stroke('a', '2.4,16 4.6,13.4', .5, .5, l, mid=1); p.stroke('b', '22.4,13 24.6,13.6', .5, .5, r, mid=1)
        p.fill('f', '6,12.6! 5,16! 5.6,19! 3,21.6! 0,22.4! 0,26! 10,26! 9,18!', l); p.fill('g', '21.4,12! 22.6,16! 22,19! 25,21.4! 28,22! 28,26! 18,26! 19,18!', r)
        p.stroke('e', '5.6,14 6,18 7.4,20 6.4,23', .5, .5, l, mid=1); p.fill('g', '0,24.4! 9,24! 10,26! 0,26!', l); p.stroke('f', '22,14 21,18 21.6,22', .5, .5, r, mid=1)
        p.rows(1, 21, ['.ss', 'stt', '.t.']); p.rows(23, 21, ['.ss.', 'sstt', '.tt.']); p.rows(9, 23, ['.e.', 'eff']); p.rows(17, 22, ['.e', 'fg', 'gg'])
    p.tidy().edge('k'); return p.out()


def old_stone(k='still', f=0, broad=False):
    """40x52, a rough old standing stone, foot in the grass (origin 20,48). k: still, hum (its carving glows and it trembles the air), lit (an answered
    stone: a small light on its head), blank (the carving is gone), frost (rime on its head and its far side). broad: a lower, wider one"""
    p = Pic(30, 46, dict(a='#d0c8b8', b='#a8a498', c='#807c80', d='#585468', e='#383450', m='#90a858', n='#587048', g='#f8f0a0', h='#e0b050', w='#f0f8ff', q='#a8c8e0', k='#181028'), {'m': 'n', 'w': 'q'})
    if broad:
        st = p.fill('b', '3.6,42! 3,32 4.4,22 8,17.6 13,18.6! 17,15.6 22.6,17 25.4,23 26.6,33 26,42!')
        p.fill('c', '19,16! 23,17 25.4,23 26.8,42! 19,43! 20.4,32 18.6,24', st); p.fill('d', '23.4,18! 27,26 27,43! 23,43! 24.6,32', st); p.fill('a', '4,30 5.4,22.4 8.6,18.6 12.6,19.6 9,23 6.4,30', st)
        p.fill('d', '3,39.4! 12,41 26,39! 27,44! 3,44!', st); p.stroke('c', '8,40 6.6,35 8.4,31', .6, .5, st, mid=.9); p.stroke('d', '17,16.6 15.6,20 17,22', .6, .4, st, mid=.9)
        cut = ['....x....', '...xxx...', '..x...x..', '..x...x..', '.x.....x.', '.xxxxxxx.', '....x....', '.........', 'xx.xxx.xx', '.........', '.xxx.xx..']; cx, cy, top = 10, 25, (17, 14)
    else:
        st = p.fill('b', '6.6,42! 6.4,30 7.6,17 9.6,7.4 12.6,3.6! 16.6,2.4! 20.6,6 22,15 23,29 23.6,42!')
        p.fill('c', '16,2! 20.6,6 22,15 23.8,42! 17.6,43! 18.6,30 17.6,15', st); p.fill('d', '20,5! 22.6,15 24,43! 21,43! 21.4,28 20.4,14', st); p.fill('a', '7,28 8.4,16 10.6,8 13,4.6 15.4,4 12,10 10,20 8.6,29', st)
        p.fill('d', '6,39.6! 14,41 24,39! 24,44! 6,44!', st); p.stroke('c', '10,40 8.6,36 10,32', .6, .5, st, mid=.9); p.stroke('d', '17.6,3.6 16.4,7 18,10', .6, .4, st, mid=.9)
        cut = ['...x...', '..xxx..', '.x...x.', '.x...x.', 'x.....x', 'xxxxxxx', '...x...', '.......', '.xx.xx.', '.......', 'xxx.xx.', '.......', '.x.xxx.']; cx, cy, top = 11, 13, (16, 1)
    glow = k == 'hum'
    if k != 'blank':
        q = 'e' if not glow else ('h', 'g', 'g', 'h')[f % 4]
        p.rows(cx, cy, [r.replace('x', q) for r in cut])
        if glow and f % 4 in (1, 2): p.rows(cx, cy, [r.replace('x', 'w') for r in cut[:2]])
    if k == 'frost':
        if broad: p.stroke('w', '5,23 8.4,18.4 13,19.4 17,16.4 22.4,17.6 25,22', 2, 1, st, mid=2.4); p.rows(6, 22, ['w', 'w.w', '..w']); p.rows(20, 19, ['w.w', '..w']); p.stroke('q', '5,24.6 8.6,20.6 13,21.6', .5, .5, st, mid=.6)
        else: p.stroke('w', '8.6,11 10.4,6.4 12.8,4 16.6,3 20,6 21.6,11', 1.6, 1, st, mid=2.6); p.rows(10, 8, ['w', 'w.w', '..w']); p.rows(18, 8, ['w.w', '..w']); p.stroke('q', '9.4,11 11.4,7 13.4,5.6 17,5', .5, .5, st, mid=.6)
    elif broad: p.rows(5, 34, ['.mm.', 'mmnn', '.nn.']); p.rows(18, 19, ['mm.', 'mnn']); p.rows(23, 36, ['.m', 'mn', 'nn'])
    else: p.rows(8, 32, ['.m.', 'mmn', 'mnn', '.n.']); p.rows(17, 5, ['mm.', 'mmn', '.nn']); p.rows(20, 35, ['.m', 'mn', 'nn'])
    p.tidy().edge('k')
    x0, x1 = (2, 27) if broad else (5, 24)                      # grass over the foot
    p.rows(x0, 40, ['m...m', 'mm.mn', '.mmn.', '.nn..']); p.rows(x1 - 5, 40, ['...m.', 'm.mm.', 'mmmn.', '.nnn.']); p.rows(13, 41, ['m..m', 'mm.n', '.nnn'])
    im = Canvas(40, 52); im.a[6:52, 5:35] = p.out().a

    def put(x, y, rows):
        for v, r in enumerate(rows):
            for u, c in enumerate(r):
                if c != '.': im.rect(x + u, y + v, 1, 1, dict(g='#f8f0a0', w='#f8f8f0', h='#e0b050')[c])
    if k == 'lit':                                              # a small flame of light, standing free over the head
        put(top[0] + 2, top[1] - 2, [['..g..', '..w..', '.gwg.', '.gwg.', '..h..'], ['.....', '..g..', '.gwg.', 'ggwgg', '..h..'], ['...g.', '..w..', '.gwg.', '.gwg.', '..h..'], ['.....', '..g..', '.gwg.', '.gwg.', '..h..']][f % 4])
    if glow:
        for i, d in enumerate((3, 6)):                          # arcs of sound to both sides, going outward
            if (f + 3 - i) % 4 < 2:
                l, r = (x0 + 6 - d, x1 + 4 + d) if broad else (x0 + 6 - d, x1 + 3 + d)
                for y in range(-4, 5):
                    b = 1 if abs(y) > 2 else 0
                    for x in (l + b, r - b): put(x, cy + 9 + y, ['h' if i else 'g'])
    return im


def cob_bell(k='stand'):
    """20x18, Cob's cracked brass handbell without Cob: stand (the shape of `cob` hide, the crack larger), lie (on its side, mouth to the left)"""
    p = Pic(20, 18, dict(a='#f8f090', b='#f0c058', c='#b07820', d='#783810', e='#481000', k='#281018'), {q: 'k' for q in 'abcde'})
    if k == 'stand':
        p.rows(4, 5, ['.....cc.....', '...aaabcd...', '...aaakcd...', '...aabkcd...', '...aaabkd...', '..aaaabkcd..', '..aaaakbcd..', '..aaaabkcd..', '.caaaabbkcd.', 'aaaaaabbkccd', 'aaaaaabbcccd'])
    else:
        p.rows(2, 4, ['..aa............', '.aeea...........', '.aeeeaa.........', 'aeeeebaaaaaa....', 'aeeeebaaakaaa...', 'beeeebaaakkaabb.', 'beeeebbbbbkbbbac', 'beeecbbbbkkbbbbc', 'beecebcccckccbc.',
                      'ceeebccccccccc..', '.ceebcc.........', '.cccc...........', '..cc............'])
    return p.edge('k').out()


WHEEL = dict(n=48, cx=26, cy=32, r=23.4, deep=8, water=44)   # n frames for one whole turn; water = the water line in front


def wheel_shard(f):
    """middle of the pale board on frame f, from the upper left corner of the frame; None while it is under water"""
    a = math.radians(195 - f * 360 / WHEEL['n']); x = WHEEL['cx'] + 19 * math.cos(a); y = WHEEL['cy'] - 4 + 19 * math.sin(a)
    return (round(x), round(y)) if y < WHEEL['water'] - 5 else None


def waterwheel(f, dry=False):
    """the mill wheel of Millbrook, 52x58, seen from the south, its axle running away from us; it turns against the clock (below, to the right).
    Eight boards between two rims; one board is new, pale and broader. dry: the whole wheel, no water"""
    n, cx, cy, R, D, W = (WHEEL[k] for k in ('n', 'cx', 'cy', 'r', 'deep', 'water')); im = Canvas(52, 58)
    yy, xx = np.mgrid[0:58, 0:52].astype(float); turn = -f * 360 / n
    NEW = ramp('#e0bc78', 5); FOAM, WET = '#f0f8f8', '#a0d0e8'

    def lay(m, c, line=True):
        if line:
            o = np.zeros_like(m); o[1:] |= m[:-1]; o[:-1] |= m[1:]; o[:, 1:] |= m[:, :-1]; o[:, :-1] |= m[:, 1:]
            im.a[o & ~m] = rgb(INK) + (255,)
        im.a[m] = rgb(c) + (255,)

    def at(d): return xx - cx, yy - (cy - d), (yy < 99) if dry else (yy <= W - d)

    def ring(d, r0, r1):
        x, y, up = at(d); r = np.hypot(x, y); return (r >= r0) & (r < r1) & up

    def bar(d, a, r0, r1, th):
        x, y, up = at(d); c, s = math.cos(a), math.sin(a); u = x * c + y * s; v = -x * s + y * c
        return (u >= r0) & (u <= r1) & (np.abs(v) <= th) & up
    lay(ring(D, 14.2, 17.4), WD[1])
    for i in range(1, 9):                                       # the pale board last, so that nothing covers it
        a = math.radians(195 + i * 45 + turn); new = i == 8; r = NEW if new else WD
        m = np.zeros((58, 52), bool)
        for d in range(D + 1): m |= bar(d, a, 11.5, R, 1.3 if new else .9)
        flat = abs(math.cos(a)); lay(m, r[3 if flat > .75 else 2 if flat > .35 else 1] if new else r[3 if flat > .75 else 2])
        lay(bar(0, a, 11.5, R, 1.3 if new else .9), r[4] if new else r[5], False)
    m = ring(0, 14, 17.6)
    for i in range(4): a = math.radians(195 + i * 90 + turn); m |= bar(0, a, 2, 15, 1.1)
    lay(m, WD[3]); x, y, up = at(0); r = np.hypot(x, y)
    lay(ring(0, 16.4, 17.6) & (x + y < 4), WD[5], False); lay(ring(0, 14, 15.2) & (x + y > 0), WD[4], False); lay(ring(0, 16.4, 17.6) & (x + y > 12), WD[2], False)
    foot = 56 if dry else W + 2                                 # the post that carries the axle
    lay((np.abs(x) <= 2) & (y >= 0) & (yy < foot), WD[3]); lay((x == -2) & (y >= 0) & (yy < foot), WD[5], False); lay((x == 2) & (y >= 0) & (yy < foot), WD[1], False)
    lay(r < 4.3, IR[2]); lay((r < 4.3) & (x + y < -2), IR[4], False); lay(r < 1.5, IR[1], False)
    if not dry:
        for i in range(8):
            a = (195 + i * 45 + turn) % 360; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            if s > 0 and cy + s * R > W - 1:                    # a board in the water: foam where it cuts the line
                x0 = round(cx + c * min(R, (W - cy) / s)); im.rect(x0 - 3, W, 7, 1, WET); im.rect(x0 - 2, W - 1, 5, 1, FOAM)
            if 330 < a or a < 30:                               # just out of it on the right: it drips
                k = (30 - a) % 360
                for j, dx in enumerate((14, 18, 21)):
                    y1 = round(cy + dx * math.tan(math.radians(a if a < 90 else a - 360)) + 3 + (k * .35 + j * 4) % 11)
                    if y1 < W - 1: im.rect(cx + dx, y1, 1, 2, WET)
        for j, x0 in enumerate((8, 15, 32, 39)): im.rect(x0 + (f + j) % 3, W + 1 + j % 2, 4, 1, WET if (f // 2 + j) % 2 else FOAM)
    return im


# ---------------------------------------------------------------- Bellfield: the magpie and Mother Tibb's scarf
PIE = {'k': '#181428', 'b': '#30304c', 'u': '#3c6cb4', 'U': '#284880', 'l': '#78b0e0', 'w': '#f8f8f0', 'W': '#c4ccdc', 'g': '#685c74'}


def magpie_feather():
    """one long feather lying still: white vane, black edge and tip with a blue shine (16x9)"""
    p = Pic(16, 9, PIE)
    p.rows(1, 1, ['..........uub.', '.......wwwbbub', '....wwwwggbbu.', '...wwgggwwbb..', '..wggWWWWb....', 'ggg.WWW.......'])
    return p.tidy().edge('k').out()


def magpie(y=0, tail=0, head=0, legs=0, shut=0, shiny=0):
    """facing right, 34x24. tail 0 level, 1 lifted, 2 lowered; head 0 up, 1 forward, 2 pecking at the ground; legs 0 standing, 1 tucked, 2 stretched"""
    P = lambda *q: [(*c, 0) for c in q]; p = Pic(34, 24, PIE); x = 14; y += 10
    dy = (2.6, -2.4, 5)[tail]
    a = p.stroke('b', P((x + 1, y + 4), (x - 5, y + 4 + dy * .5), (x - 12, y + 4 + dy)), 3.6, 2.6); p.stroke('u', P((x - 2, y + 3.4 + dy * .2), (x - 7, y + 3.2 + dy * .6), (x - 11, y + 3.4 + dy)), 1, 1, a)
    if legs != 1:
        n = 3 if legs == 0 else 4
        p.rows(x + 3, y + 8, ['g..g'] * (n - 1) + ['gg.gg'])
    b = p.fill('w', P((x - 1, y + 2), (x + 4, y), (x + 9, y + 1), (x + 10, y + 5), (x + 6, y + 9), (x + 1, y + 8), (x - 2, y + 5)))
    p.fill('W', P((x - 1, y + 6), (x + 5, y + 7), (x + 10, y + 5), (x + 7, y + 10), (x, y + 9)), b)
    hx, hy = ((x + 9, y - 2), (x + 11, y), (x + 12, y + 6))[head]
    p.fill('b', P((x + 4, y - .4), (hx - 1, hy - 2), (hx + 2, hy + 1), (x + 10.4, y + 4), (x + 7, y + 4)))
    p.fill('b', P((hx - 3, hy), (hx - 1, hy - 3), (hx + 2, hy - 2.6), (hx + 3, hy), (hx + 1, hy + 2.4), (hx - 2, hy + 2.4)))
    if head == 2: p.stroke('b', P((x + 4, y + 2), (x + 9, y + 2), (hx, hy)), 5, 4)
    w = p.fill('b', P((x - 4, y + 4.6), (x, y + .6), (x + 5, y + .6), (x + 6, y + 3), (x + 2, y + 5.8)))
    p.stroke('u', P((x - 3, y + 4.6), (x + 1, y + 4.6), (x + 4, y + 3)), 1.4, 1, w); p.rows(x + 2, y + 1, ['www', '.ww'])
    hx, hy = int(hx), int(hy)
    if head < 2: p.rows(hx + 3, hy - 1, ['gg.', 'ggg'])
    else: p.rows(hx + 1, hy + 2, ['.gg', '.gg', '..g'])
    p.rows(hx, hy - 1, ['b' if shut else 'w'])
    im = p.tidy().edge('k').out()
    if shiny: im.rect(hx + 5, hy, 4, 4, INK); im.rect(hx + 6, hy + 1, 2, 2, GD[2]); im.put(hx + 6, hy + 1, GD[4])
    return im


def magpie_nest(glint=-1, pin=True):
    """a hollow stump with a nest of twigs on it, full of shiny things (28x26); glint 0..2: which one flashes; pin: the long bell pin still lies in it"""
    c = Clay(28, 26); T = ramp('#80583c', 5)
    c.cone(14, 10, 22, 8.4, 9.8, 0, T)
    for a, b in (((7, 20), (3, 23)), ((21, 20), (25, 23)), ((14, 21), (15, 24))): c.limb((*a, 0), (*b, 0), 2.4, 1, T)
    im = c.render(); TW = [*T[1:], '#e8cc90']  # few colours: 15 in all
    for x0, y0, y1 in ((9, 15, 20), (13, 16, 21), (18, 15, 19)): im.line(x0, y0, x0, y1, T[1])
    im.ellipse(14, 9, 11.4, 5.6, INK); im.ellipse(14, 8.6, 10.4, 4.8, TW[1]); im.ellipse(14, 7.4, 7.6, 3, INK)
    for q, k in (((4, 9, 11, 13), 3), ((8, 12, 17, 13), 2), ((13, 13, 22, 11), 3), ((18, 12, 24, 8), 2), ((4, 7, 8, 4), 2), ((9, 4, 15, 3), 3), ((16, 3, 22, 5), 2), ((21, 5, 24, 9), 3), ((6, 11, 13, 11), 4), ((16, 11, 22, 9), 4)): im.line(*q, TW[k])
    for q in ((2, 6, 5, 8), (23, 4, 26, 2), (25, 10, 27, 11), (3, 12, 5, 11)): im.line(*q, INK)
    im.rect(8, 7, 3, 3, GD[2]); im.put(8, 7, GD[4]); im.put(10, 9, GD[3])  # a brass button
    im.rect(12, 8, 4, 2, IR[3]); im.put(12, 8, '#a0d8f0'); im.put(15, 9, IR[3])  # a thimble
    im.rect(17, 7, 3, 3, '#4888c0'); im.put(17, 7, '#a0d8f0')  # a bit of blue glass
    if pin: im.line(10, 7, 19, 1, INK, 3); im.line(10, 7, 19, 1, GD[3]); im.rect(18, 0, 3, 3, GD[2]); im.put(18, 0, GD[4])
    if glint >= 0:
        gx, gy = ((8, 7), (19, 1) if pin else (13, 8), (17, 7))[glint]
        for d in (-1, 0, 1): im.put(gx + d, gy, '#f8f8f0'); im.put(gx, max(0, gy + d), '#f8f8f0')
    return im


SCARF = [ramp(c, 5) for c in ('#c04848', '#ecd8a8', '#4c8c88')]


def scarf(shape, wave=1):
    """a piece of Mother Tibb's scarf for one cell, 16x16. across, down; corners by the two sides they join (ne nw se sw);
    ends by the side where the scarf goes on (end_n end_s end_e end_w). Every piece meets the cell's edge in the middle of a red stripe, so all of them join"""
    im = Canvas(16, 16); hw = 4.6
    for y in range(16):
        for x in range(16):
            u, v = x + .5, y + .5; stop = False
            if shape in ('across', 'end_e', 'end_w'): s, d = u, v - 8 - wave * math.sin(u * math.pi / 8) * .8
            elif shape in ('down', 'end_n', 'end_s'): s, d = v, u - 8 - wave * math.sin(v * math.pi / 8) * .8
            else:
                cx, cy = 16 if 'e' in shape else 0, 16 if 's' in shape else 0
                r = math.hypot(u - cx, v - cy); s = math.atan2(abs(v - cy), abs(u - cx)) / (math.pi / 2) * 16; d = r - 8
            if shape.startswith('end'):
                k = s if shape in ('end_e', 'end_s') else 16 - s  # from the open tip to the side where it goes on
                if k < 3: continue
                if k < 6:  # the fringe
                    if abs(d) < hw and int(d + 8) % 2: im.put(x, y, SCARF[1][3 if k > 4 else 2])
                    continue
            if abs(d) > hw: continue
            q = abs((s % 16) - 8); col = SCARF[0] if q > 6 else SCARF[1] if q > 4.4 else SCARF[2] if q > 1.6 else SCARF[1]
            tone = 2 if (int(s) + int(d + 8) // 2) % 2 else 3  # the stitches
            im.put(x, y, col[0] if abs(d) > hw - 1 else col[tone])
    return im


SCARVES = ['across', 'down', 'ne', 'nw', 'se', 'sw', 'end_n', 'end_s', 'end_e', 'end_w']

CROWMAN = dict(k=INK, r='#a84838', R='#d07050', d='#702c34', h='#6c4c38', H='#987048', s='#c8a468', S='#f0d898', t='#e8c050', T='#f8e898', o='#8c6040', q='#38485c', w='#f0f0e8', n='#e87830')


def scarecrow(v='d', wind=0):
    """v d/l/r/u: where it looks (30x41, foot of the post at 15,39). wind 0..2 moves straw, hem and the tip of the hat"""
    if v == 'l': im = scarecrow('r', wind); im.a = im.a[:, ::-1].copy(); return im
    P = lambda *q: [(*c, 0) for c in q]; C = lambda *q: [(*c, 1) for c in q]
    p = Pic(30, 41, CROWMAN); p.at(0, 1); g = wind * .8; side = v == 'r'
    p.fill('o', C((13.6, 26), (16.4, 26), (16.4, 38), (13.6, 38)))
    straw = lambda x, y, a, b: [p.stroke('tT'[i % 2], P((x, y), (x + dx, y + dy)), 1.5, 1) for i, (dx, dy) in enumerate(((a, b), (a * .4, b + 1), (a * 1.2, b - 2)))]
    if side:
        for x in (11, 14, 17, 19): straw(x, 29, -g * .5, 3)
        b = p.fill('r', P((12, 15), (18, 15), (20, 20), (21, 29.6), (16, 30.6), (9.4 - g * .5, 29.6), (10.4, 20)))
        p.fill('d', P((9, 16), (12.4, 16), (12.4, 31), (8, 31)), b); p.fill('R', P((17.4, 16), (20, 20), (21, 28), (18.6, 28)), b)
        p.fill('q', C((19, 19), (21.6, 19), (21.6, 25.6), (19, 25.6))); p.thin('w', P((17.4, 15.6), (20, 19)))
        straw(15, 25, -g * .4, 3)
        a = p.stroke('r', P((14.8, 18), (15, 24.6)), 6, 6.6); p.stroke('R', P((16, 18), (16.4, 24)), 1.6, 1.6, a); p.stroke('d', P((12, 19), (12, 25)), 1.4, 1.4, a)
        h = p.fill('S', P((11, 8), (18, 7), (19.6, 11), (18, 15), (13, 15.6), (10.4, 12))); p.fill('s', P((9, 6), (13, 7), (13.4, 13), (16, 16), (10, 17)), h)
        p.stroke('n', P((19, 11.8), (21.6, 12), (24.4, 12.4)), 2.4, 1)
        p.rows(17, 10, ['q']); p.rows(16, 14, ['qqq'])
        straw(11, 14, -2 - g * .5, 2)
        t = p.fill('h', P((10.6, 8), (12, 3.6), (8, 1.6), (6 - g, 3.4 + g * .4), (9, .8), (15, .8), (18.4, 7.4))); p.stroke('H', P((14.6, 2), (17, 7)), 2, 2, t)
        p.stroke('h', P((7, 8.4), (14, 8.2), (23, 8.8)), 2.6, 2.4); p.stroke('H', P((14, 7.8), (22.4, 8.2)), 1.2, 1)
    else:
        f = v == 'd'
        for x in (9, 12, 15, 18, 20): straw(x, 29, g * .5, 3)
        for i in (-1, 1): straw(15 + i * 11.4, 19.4, i * 2.4 + g * .4, 2.6)
        a = p.stroke('r', P((3.6, 19.4), (9, 17.2), (15, 16.4), (21, 17.2), (26.4, 19.4)), 5.4, 5.4, mid=5)
        p.stroke('R', P((4, 17.6), (9, 15.6), (15, 15)), 1.4, 1.4, a); p.stroke('d', P((3.6, 21.4), (9, 19.4)), 1.4, 1.4, a); p.stroke('d', P((20, 19.2), (27, 21.6)), 2, 2, a)
        b = p.fill('r', P((10, 15), (20, 15), (21, 21), (22.4 + g * .4, 29.6), (18, 30.4), (15, 29.4), (11, 30.6), (7.6 + g * .4, 29.4), (9, 21)))
        p.fill('d', P((18.6, 18), (21, 18), (23, 31), (18.4, 31)), b); p.fill('R', P((9, 17), (11, 17), (10.6, 28), (7.8, 28)), b)
        if f:
            p.thin('w', P((11, 16), (12, 20))); p.thin('w', P((19, 16), (18, 20)))
            p.fill('o', C((10.4, 19.4), (19.6, 19.4), (19.6, 27), (10.4, 27))); p.fill('q', C((11.4, 20.4), (18.6, 20.4), (18.6, 26), (11.4, 26)))
            p.rows(12, 21, ['ww.www', '......', 'www.w.', '......'])
        else:
            p.rows(12, 21, ['tttt', 'tTTt', 'tTTt', 'tttt']); p.thin('d', P((15, 17), (15, 20))); p.rows(17, 26, ['d', 'd', 'd'])
        h = p.fill('S', P((10.4, 9), (15, 6), (19.6, 9), (20, 12.4), (17.6, 15.6), (12.4, 15.6), (10, 12.4))); p.fill('s', P((17.4, 6), (21, 8), (21, 15), (14, 17), (17, 14)), h)
        if f:
            p.rows(12, 10, ['q....q', 'q....q']); p.stroke('n', P((15, 11), (15, 13.2)), 2.2, 1.4); p.rows(13, 14, ['qqqq'])
        else: p.fill('s', P((9, 11), (21, 11), (19, 17), (11, 17)), h); p.rows(13, 14, ['d.d.'])
        for i in (-1, 1): straw(15 + i * 4.4, 14, i * 2 + g * .4, 1.6)
        t = p.fill('h', P((10.4, 8.6), (12.4, 3), (16, 1), (20 + g, 1.6 + g * .4), (18, 4), (19.6, 8.6))); p.stroke('H', P((12, 8), (13.6, 3.4), (16, 2)), 1.8, 1.4, t)
        p.stroke('h', P((6, 9.6 if f else 10.4), (15, 8 if f else 10), (24, 9.6 if f else 10.4)), 2.6, 2.6, mid=3); p.stroke('H', P((6.6, 8.8), (12, 7.6 if f else 8.8)), 1.2, 1)
    return p.tidy().edge('k').out()


CROW = dict(k='#100e1c', b='#2c2c40', B='#44486c', l='#7484b0', g='#5c5c68', G='#8c8c94', w='#f0f0e8', r='#a83c40')


def crow(pose='sit', y=0, head=0, shut=0):
    """a big black crow, facing right (34x30, feet at 16,27). pose sit / caw / bow / fly0..3 (wings up, level, down, level)"""
    P = lambda *q: [(*c, 0) for c in q]; p = Pic(34, 30, CROW); y += 13
    fly = pose.startswith('fly')
    if fly:
        n = int(pose[3]); y += (1, 0, -2, -1)[n]; x = 15
        far = {0: ((14, y - 1), (9, y - 9), (12, y - 12), (18, y - 2)), 1: ((13, y), (8, y - 5), (12, y - 6), (19, y - 1)), 2: ((14, y + 2), (13, y + 8), (17, y + 7), (19, y + 2)), 3: ((13, y), (8, y - 5), (12, y - 6), (19, y - 1))}[n]
        p.fill('b', P(*far))
        p.fill('b', P((10, y), (2, y - 1.6), (1, y + 2), (3, y + 4), (10, y + 4)))
        b = p.fill('b', P((8, y + 1), (14, y - 2), (21, y - 2), (24, y + 1), (19, y + 5), (12, y + 5))); p.stroke('B', P((12, y), (18, y - 1)), 1.4, 1, b)
        hx, hy = 24, y - 1
        near = {0: ((12, y + 1), (6, y - 7), (5, y - 12), (9, y - 11), (15, y - 7), (20, y)), 1: ((11, y + 1), (4, y - 2), (3, y + 2), (6, y + 4), (13, y + 5), (20, y + 1)),
                2: ((11, y), (8, y + 8), (9, y + 14), (13, y + 13), (18, y + 7), (20, y)), 3: ((11, y + 1), (5, y + 3), (4, y + 7), (8, y + 7), (14, y + 6), (20, y + 1))}[n]
        w = p.fill('B', P(*near))
        for i in (1, 2, 3): p.thin('b', P(((near[2][0] + near[3][0]) / 2 + i * 1.6 - 2, (near[2][1] + near[3][1]) / 2), (13 + i * 1.6, y + 1)), w)
        p.stroke('l', P((13, y + 1), (18, y)), 1, 1, w)
    else:
        bow = pose == 'bow'; q = 2 if bow else 0
        p.rows(14, y + 9, ['g.g.', 'g.g.', 'gg.gg'])
        p.stroke('b', P((12, y + 5), (6, y + 7 - q * 2), (2, y + 9 - q * 3)), 4, 3.4)
        b = p.fill('b', P((9, y + 4), (13, y - 1 + q), (19, y - 2 + q), (22, y + 2 + q), (20, y + 7), (14, y + 9.6), (9, y + 7)))
        w = p.fill('B', P((5, y + 7 - q), (10, y + 1), (16, y), (18, y + 3), (14, y + 6.6), (8, y + 8))); p.stroke('b', P((6, y + 7), (12, y + 4.4), (16, y + 4)), 1, 1, w); p.stroke('l', P((10, y + 2), (15, y + 1)), 1, 1, w)
        hx, hy = (24, y + 1) if bow else (21, y - 5 + head)
        if not bow: p.fill('b', P((16, y + 1), (18, hy), (23, hy), (22.6, y + 2)))
    p.fill('b', P((hx - 4, hy), (hx - 2, hy - 3.4), (hx + 2, hy - 3.2), (hx + 3.6, hy), (hx + 1, hy + 3), (hx - 3, hy + 3))); p.stroke('B', P((hx - 2, hy - 2), (hx + 1, hy - 2.4)), 1, 1)
    hx, hy = int(hx), int(hy)
    if pose == 'caw': p.rows(hx + 3, hy - 3, ['..GGg', 'GGgg.', 'rr...', 'ggg..', '.ggg.'])
    else: p.rows(hx + 3, hy - 1, ['GGG..', 'ggggg', 'ggg..'])
    p.rows(hx + 1, hy - 1, ['B' if shut else 'w'])
    return p.tidy().edge('k').out()


def dog_bowl(full=True):
    """the dog's bowl: brown clay with a pale band (16x11, origin 8,9)"""
    im = Canvas(16, 11); C = dict(k=INK, l='#f0c890', c='#c87c4c', d='#a05c38', e='#743c2c', i='#3c1c20', j='#582c28', w='#f0e0c0', f='#7c4430', F='#b87848', H='#e0a870')
    top = ['....kkkkkkkk....', '..kkfFHffFHfkk..', '.kFHffFHFffFHfk.', 'klffFHffFFHffFlk', 'klfFffFHffFHffdk'] if full else ['................', '...kkkkkkkkkk...', '.kkllllllllllkk.', 'kllliiiiiiiillck', 'kliiiiiijjjjiidk']
    for y, r in enumerate(top + ['kcljjjjjjjjjjcdk', '.kccllllllccddk.', '.kwwwwwwwwwwcdk.', '.kcccccccdddeek.', '..kdddddddeeek..', '...kkkkkkkkkk...']):
        for x, c in enumerate(r):
            if c != '.': im.put(x, y, C[c])
    return im


def blackboard(text=True):
    """the school's blackboard on its stand (30x34, feet at 15,32); text: a sentence that stops in the middle"""
    im = Canvas(30, 34); W, S = ramp('#a87848', 5), ramp('#34504c', 4)
    im.line(15, 2, 15, 29, INK, 3); im.line(15, 2, 15, 29, W[1])
    for a, b in ((6, 3), (23, 26)): im.line(a, 20, b, 32, INK, 4); im.line(a, 20, b, 31, W[2], 2); im.line(a, 20, b, 31, W[3])
    im.rect(1, 3, 28, 21, INK); im.rect(2, 4, 26, 19, W[3]); im.rect(2, 4, 26, 1, W[4]); im.rect(2, 22, 26, 1, W[1]); im.rect(27, 5, 1, 18, W[1])
    im.rect(4, 6, 22, 15, S[0]); im.rect(5, 7, 21, 14, S[1]); im.poly([(18, 7), (25, 7), (25, 12), (13, 20), (6, 20)], S[2])
    if text:
        for y, ws in ((9, (4, 2, 5, 3)), (12, (3, 5, 2, 4)), (15, (5, 3))):
            x = 7
            for n in ws:
                im.rect(x, y, n, 1, '#e8ece0'); im.put(x + n // 2, y - 1, '#e8ece0'); x += n + 1
    else: im.line(8, 16, 14, 11, S[3], 2); im.line(15, 17, 22, 11, S[3], 2)
    im.rect(1, 23, 28, 3, INK); im.rect(2, 23, 26, 1, W[4]); im.rect(2, 24, 26, 1, W[2]); im.rect(6, 22, 3, 1, '#f8f8f0'); im.rect(20, 21, 5, 2, '#c85848'); im.rect(20, 21, 5, 1, '#e8c8a0')
    return im


# ---------------------------------------------------------------- Thornwick
FIRE = dict(k=INK, s='#8c8894', S='#c0bcc4', d='#5c5868', w='#a06c40', W='#cc9458', v='#684030', c='#2c2030', r='#d84828', o='#f08830', y='#f8d048', Y='#fff4b0', e='#a83028')


def campfire(f=0, lit=True):
    """a camp fire: a ring of eight stones, four logs leaning together (32x38, middle of the ring at 16,29). f 0..3, four flames that rise and tear off"""
    p = Pic(32, 38, FIRE)
    def stone(x, y, w=4):
        p.fill('k', [(x - w - 1, y, 0), (x - w * .5, y - 3.8, 0), (x + w * .6, y - 3.6, 0), (x + w + 1, y + .4, 0), (x + w * .5, y + 3, 0), (x - w * .6, y + 3, 0)])
        a = p.fill('s', [(x - w, y, 0), (x - w * .5, y - 2.8, 0), (x + w * .6, y - 2.6, 0), (x + w, y + .4, 0), (x + w * .5, y + 2.6, 0), (x - w * .6, y + 2.6, 0)])
        p.stroke('S', [(x - w * .6, y - 1.2, 0), (x + w * .2, y - 1.8, 0)], 1.4, 1, a); p.stroke('d', [(x - w * .4, y + 2.4, 0), (x + w, y + 1.6, 0)], 1.4, 1.4, a)
    p.fill('c', [(4, 28.6, 0), (16, 23, 0), (28, 28.6, 0), (16, 34.6, 0)])
    for x, y, w in ((16, 23.4, 3.4), (9, 24.6, 3.4), (23, 24.6, 3.4)): stone(x, y, w)
    log = lambda a, b, r=3.4: (p.stroke('w', [(*a, 0), (*b, 0)], r, r), p.stroke('W', [(a[0] - .4, a[1] - 1, 0), (b[0] - .4, b[1] - .6, 0)], 1, 1), p.fill('v', [(b[0] - 1.5, b[1] - 1.2, 0), (b[0] + 1.5, b[1] - 1.2, 0), (b[0] + 1.5, b[1] + 1.2, 0), (b[0] - 1.5, b[1] + 1.2, 0)]))
    log((17, 21), (9.4, 29)); log((15, 21), (22.6, 29))
    if lit:
        sway = (0, 1.4, 0, -1.4)[f]; up = (0, -2, 1, -1)[f]; b = 30
        side = ((9, 14), (10, 17), (8, 16), (10, 13))[f]
        o = p.fill('r', [(8, 26, 0), (7.6, 21, 0), (side[0] - sway * .4, side[1], 1), (12, 17.6, 0), (14 + sway * .5, 12, 0), (16 + sway, 3 + up, 1), (19 + sway * .4, 11, 0), (21, 15.6, 0), (24 + sway * .5, 12 - up, 1), (24.6, 20, 0), (24, 26, 0), (16, b, 0)])
        p.fill('o', [(9.6, 25.6, 0), (9.6, 21, 0), (12.4, 20, 0), (14.6 + sway * .4, 14, 0), (16.4 + sway * .8, 8 + up, 1), (18.8, 15, 0), (21, 19, 0), (22.8, 17.4, 0), (22.6, 25, 0), (16, 29.4, 0)], o)
        p.fill('y', [(11.6, 25, 0), (12.6, 21.6, 0), (15.4, 17.4, 0), (16.4 + sway * .5, 13 + up * .6, 1), (18.4, 18.6, 0), (20.6, 21.6, 0), (20.4, 25.4, 0), (16, 28.6, 0)], o)
        p.fill('Y', [(14, 25.4, 0), (14.6, 22.4, 0), (16.2, 19 + up * .4, 1), (18, 22.6, 0), (18.2, 25.4, 0), (16, 27.4, 0)], o)
        for x, y in (((22, 6), (10, 8)), ((21, 3), (11, 11)), ((12, 5), (23, 7)), ((11, 2), (22, 9)))[f]: p.rows(x, y, ['o'])
    else:
        p.rows(12, 27, ['.d..ddd.', 'ddsddsdd']); p.rows(14, 25, ['ccc.', '.ccc'])
    log((10.6, 25.4), (19, 30.4)); log((21.4, 25.4), (13, 30.4))
    if lit: p.rows(14, 27, ['.yoy.', 'oyYyo', '.oyo.'])
    for x, y, w in ((4.8, 28.4, 3.6), (27.2, 28.4, 3.6), (9, 32.6, 4.2), (16.4, 34, 3.8), (23.6, 32.6, 3.8)): stone(x, y, w)
    if lit: p.rows(8, 30, ['oo']); p.rows(23, 30, ['oo']); p.rows(15, 32, ['ooo'])
    return p.tidy().edge('k').out()


ROPE = dict(k=INK, r='#d8b070', R='#f4dca0', d='#987040', w='#80583c', W='#b08050', g='#588848', G='#88b050')


def snare(k='set'):
    """Tamsin's snare: a bent sapling holds a loop of rope flat on the path (34x30, middle of the loop at 11,23). k set / sprung (the sapling is upright, the loop hangs)"""
    p = Pic(34, 30, ROPE)
    P = lambda *q: [(*c, 0) for c in q]
    if k == 'set':
        p.stroke('w', P((30, 28), (30.4, 18), (27, 9), (20, 6), (15.4, 8.6)), 3.4, 1.4); p.stroke('W', P((29, 27), (29.4, 18), (26, 9.4), (20, 5.6)), 1, .8)
        for x, y, s in ((25, 5, 'GGg'), (18, 3, '.GG'), (30, 11, 'GGg')): p.rows(x, y, [s, 'gg.'])
        p.stroke('r', P((15.4, 8.6), (15, 14), (15.6, 18.4)), 1.2, 1.2)
        p.fill('r', P((2, 23), (5, 19.4), (11, 18), (17, 19.4), (20, 23), (17, 26.6), (11, 28), (5, 26.6)))
        p.stroke('R', P((3, 22), (6, 19.6), (11, 18.8), (15, 19.4)), 1, 1); p.stroke('d', P((5, 26.6), (11, 27.6), (17, 26.4), (19.4, 23.4)), 1, 1)
        m = p.mask(P((4.4, 23), (6.6, 20.9), (11, 20), (15.4, 20.9), (17.6, 23), (15.4, 25.1), (11, 26), (6.6, 25.1)))
        p.rows(14, 17, ['dRd', 'RdR'])
    else:
        m = None
        p.stroke('w', P((30, 28), (29.4, 16), (27, 2)), 3.4, 1.4); p.stroke('W', P((29, 27), (28.4, 16), (26.4, 3)), 1, .8)
        for x, y, s in ((23, 4, 'GGg'), (28, 7, '.GG'), (24, 11, 'GGg')): p.rows(x, y, [s, 'gg.'])
        p.stroke('r', P((27, 2), (21, 5), (18, 11), (17.6, 16)), 1.2, 1.2)
        p.stroke('r', P((17, 14), (11.6, 18.6), (11.8, 24), (16.6, 26.6), (21.6, 24), (21.8, 18.6), (17.6, 14)), 1.7, 1.7); p.stroke('d', P((13, 25.4), (17, 27), (21.6, 24.4), (22, 20)), 1, 1)
        p.rows(16, 12, ['dRd', 'RdR'])
    p.rows(27, 27, ['.g.w.G.', 'gG.wgG.'])
    if m is not None: p.a[m] = ' '
    return p.tidy().edge('k').out()


BOXW = dict(k=INK, t='#80583c', T='#a87c54', u='#583828', b='#c89058', B='#e8b87c', d='#8c5c3c', h='#241828', r='#b85038', R='#dc7c50', w='#f8f0e0', g='#e8c050')


def nestbox(k='shut'):
    """Wren's nest box, nailed to a trunk of its own oak (16x24, sits on the trunk of tree 'oak'). k shut / open (the little door swings out: a feather, a list) / fresh (thick new chalk)"""
    p = Pic(16, 24, BOXW)
    P = lambda *q: [(*c, 1) for c in q]
    p.fill('b', P((3, 7), (13, 7), (13, 21), (3, 21))); p.fill('B', P((3, 7), (5, 7), (5, 21), (3, 21))); p.fill('d', P((11.6, 7), (13, 7), (13, 21), (11.6, 21)))
    p.fill('r', P((8, 1), (15, 7), (15, 9), (1, 9), (1, 7))); p.fill('R', P((8, 1), (8, 3), (2.6, 8), (1, 8), (1, 7)))
    if k == 'open':
        p.fill('h', P((5, 11), (11, 11), (11, 20), (5, 20))); p.rows(5, 16, ['..ww..', '.wggw.', 'BwBBwB', 'dBdBdB'])
        p.fill('B', P((12, 11), (15, 12), (15, 21), (12, 20))); p.rows(13, 15, ['w', '.', 'w'])
    else:
        p.rows(6, 10, ['.hh.', 'hhhh', 'hhhh', '.hh.'])
        if k == 'fresh': p.rows(4, 15, ['w.w.ww.', 'www.w..', 'www.ww.', '.......', 'wwwwwww'])
        else: p.rows(4, 15, ['w.w.w..', '.w.w.w.', '.......', '.ww.ww.'])
    return p.edge('k').out()


def nest_tree(k='shut'):
    """an old oak with a high bare trunk, Wren's box on it higher than he can reach alone (36x62, foot at 18,60); k as in nestbox()"""
    o = props_nature.tree('#58a848'); im = Canvas(36, 62)
    im.a[:28] = o.a[:28]; im.a[50:62] = o.a[30:42]
    for y in range(28, 50): im.a[y] = o.a[30 + (y // 3) % 2]
    for x, y, h in ((17, 31, 5), (19, 53, 3), (16, 54, 3)): im.rect(x, y, 1, h, '#583828')
    im.blit(nestbox(k), 10, 24); return im


THIS = dict(k=INK, g='#4c8850', G='#80b060', l='#b0d080', d='#305c48', p='#8c5c90', P='#b880b0', w='#f8f4f0', W='#ffffff', v='#d0c8dc', b='#a08858')


def thistle(bald=False, f=0):
    """a thistle as tall as Nell (30x42, foot at 15,39). bald: the down is picked, the head is a round bare button. f 0/1: the down breathes, one tuft flies off"""
    p = Pic(30, 42, THIS, dict(w='v', W='v', v='p'))
    P = lambda *q: [(*c, 0) for c in q]
    def leaf(x, y, s, n, dy):         # a jagged leaf: spines on both sides
        q = [(x, y - 1.6, 0)]
        for i in range(n): q += [(x + s * (3 + i * 3), y + dy * (i + .4) - 3.6, 1), (x + s * (4 + i * 3), y + dy * (i + .6) - 1.2, 0)]
        q.append((x + s * (n * 3 + 3), y + dy * n - .8, 1))
        for i in reversed(range(n)): q += [(x + s * (4 + i * 3), y + dy * (i + .6) + 1, 0), (x + s * (2.6 + i * 3), y + dy * (i + .4) + 3, 1)]
        q.append((x, y + 1.6, 0)); m = p.fill('g', q)
        p.stroke('G', [(x + s, y - 1, 0), (x + s * n * 3, y + dy * n - 1.2, 0)], 1.4, 1, m); return m
    leaf(15, 35, -1, 3, 1); leaf(15, 35, 1, 3, 1)
    p.stroke('g', P((15, 39.4), (15.6, 30), (15, 17)), 3, 2.4); p.stroke('G', P((14.4, 38), (15, 30), (14.4, 18)), 1, 1)
    leaf(15, 29, -1, 3, -1.4); leaf(15.4, 27, 1, 3, -1.6)
    if bald:
        for x, y, r in ((7.4, 20, 2.6), (23, 18.6, 2.4)): p.stroke('g', P((15, 26), (x, y + 2)), 1.4, 1.4); p.fill('g', P((x - r, y), (x, y - r), (x + r, y), (x, y + r)))
        c = p.fill('g', P((10.6, 14), (12, 10.6), (15, 9.6), (18, 10.6), (19.4, 14), (17, 18), (13, 18))); p.fill('d', P((17, 10), (20, 12), (20, 18), (14, 19), (17, 15)), c)
        p.fill('b', P((11.6, 11.6), (15, 9), (18.4, 11.6), (15, 13))); p.rows(12, 13, ['l..l..', '..l..d', '.l.l..']); p.rows(13, 8, ['b.b', '.b.'])
        p.rows(6, 19, ['bb']); p.rows(22, 17, ['bb'])
    else:
        for x, y, r in ((7.4, 20, 3), (23, 18.6, 2.6)):
            p.stroke('g', P((15, 26), (x, y + 2)), 1.4, 1.4); m = p.fill('w', P((x - r - 1, y - 2), (x, y - r - 2), (x + r + 1, y - 2), (x + r, y + .6), (x - r, y + .6))); p.fill('g', P((x - 2, y), (x + 2, y), (x + 1, y + 3), (x - 1, y + 3)))
        q = .5 * f; c = p.fill('w', [(4.4 - q, 9.6, 0), (6, 5, 0), (10, 2.6 - q, 0), (15, 1.4 - q, 0), (20, 2.6 - q, 0), (24, 5, 0), (25.6 + q, 9.6, 0), (23, 14, 0), (19, 15.4, 0), (11, 15.4, 0), (7, 14, 0)])
        p.fill('v', P((22, 5), (27, 7), (27, 14), (19, 17), (10, 17), (9, 14.4), (17, 13.6), (22, 10.6)), c)
        for x, y in ((8, 6), (13, 4), (18, 5), (11, 9), (16, 8), (20, 9)): p.rows(x, y, ['.v.', 'v.v'])
        g = p.fill('g', P((11, 14.6), (15, 13.4), (19, 14.6), (18, 18.6), (15, 20), (12, 18.6))); p.rows(12, 15, ['l.l.d.', '.l.l.d', '..l.d.'])
        if f: p.rows(27, 2, ['w']); p.rows(2, 4, ['w'])
    return p.tidy().edge('k').out()


LOG = dict(k=INK, t='#80583c', T='#a87c54', u='#583828', y='#d8b078', Y='#f0d4a0', z='#a88050', s='#a8a8b8', S='#e0e4ec', h='#c09058', g='#40a048', G='#78d058', l='#c0f080', d='#286848')


def holt_log(n=0, axe=True):
    """Holt's log on its two props, his axe stuck halfway through (40x46, middle of the foot at 20,43). n 0 no sprout, 1 two leaves, 2 a small shoot, 3 a little tree"""
    p = Pic(40, 46, LOG, dict(g='d', G='d', l='d', d='d'))
    P = lambda *q: [(*c, 0) for c in q]; C = lambda *q: [(*c, 1) for c in q]
    b = p.fill('t', [(6, 32, 0), (35, 32, 0), (37, 35, 0), (37, 40, 0), (35, 43, 0), (6, 43, 0)])
    p.fill('T', P((6, 32), (35, 32), (36, 34.6), (6, 34.6)), b); p.fill('u', P((6, 40.6), (37, 40), (37, 44), (6, 44)), b)
    for y, x0, x1 in ((36, 12, 20), (38, 16, 31), (37, 26, 34), (39, 11, 14)): p.stroke('u', P((x0, y), (x1, y)), 1, 1, b)
    e = p.fill('y', P((3, 37.4), (4.4, 33), (7.4, 31.6), (10.4, 33), (11.8, 37.4), (10.4, 42), (7.4, 43.4), (4.4, 42))); p.fill('Y', P((3, 36), (5, 32.6), (8, 32), (8, 35), (5.4, 38)), e)
    p.rows(5, 35, ['.zzz.', 'z...z', 'z.z.z', 'z...z', '.zzz.'])
    p.fill('u', C((25, 31), (30, 31), (28, 37)));
    if axe: p.stroke('h', P((28, 30), (34, 24), (37, 20)), 2.2, 2); p.fill('s', C((24, 27.4), (29, 26), (31, 30), (27.6, 35))); p.fill('S', C((24, 27.4), (26, 27), (28, 33), (27.6, 35)))
    if n == 1:
        p.stroke('G', P((17, 33), (17, 28)), 1.4, 1.2)
        p.fill('G', P((17, 28.6), (13, 28), (11.6, 24.6), (15.4, 25))); p.fill('l', P((17, 28.6), (18.6, 24.4), (22.4, 23.4), (21, 27.4)))
    elif n == 2:
        p.stroke('g', P((17, 33), (17.4, 26), (16.6, 17)), 1.8, 1.2)
        for x, y, s, c in ((17, 29, -1, 'g'), (17.4, 26.6, 1, 'G'), (17, 23.6, -1, 'G'), (17, 20.6, 1, 'l')): p.fill(c, P((x, y), (x + s * 2.6, y - 3.4), (x + s * 7, y - 3.4), (x + s * 4.6, y + .4)))
        p.fill('l', P((16.6, 18), (14.4, 14.6), (16.6, 11), (18.8, 14.6)))
    elif n == 3:
        p.stroke('t', P((17, 33), (17.4, 26), (17, 17)), 3, 2); p.stroke('T', P((16.4, 33), (16.8, 26), (16.4, 17)), 1, 1); p.stroke('t', P((17, 25), (22, 20)), 1.4, 1.2)
        for x, y, r in ((17, 16.6, 7.6), (10.4, 14.4, 5.6), (24, 14.4, 5.8), (13.4, 8.4, 5.4), (20.8, 8, 5.4), (17, 5.6, 4.2)):
            m = p.fill('g', P((x - r, y), (x - r * .7, y - r * .7), (x, y - r * .9), (x + r * .7, y - r * .7), (x + r, y), (x + r * .7, y + r * .7), (x, y + r * .85), (x - r * .7, y + r * .7)))
            p.stroke('d', P((x + r, y - 1), (x + r * .6, y + r * .6), (x - r * .3, y + r * .8)), 1.6, 1, m)
            p.fill('G', P((x - r * .8, y - .4), (x - r * .4, y - r * .8), (x + r * .4, y - r * .7), (x + r * .1, y), (x - r * .4, y + r * .3)), m); p.stroke('l', P((x - r * .5, y - r * .3), (x + r * .1, y - r * .6)), 1.6, 1, m)
    return p.tidy().edge('k').out()


def poster_ivy(k='vane'):
    """the poster on its board under ivy: only its last line can be read (20x32, like poster_post)"""
    im = poster_post(k); p = Pic(20, 32, dict(g='#3c8048', G='#68b050', l='#a8d870', d='#245040', k=INK))
    seed = [(1, 1), (4, 0), (8, 1), (12, 0), (15, 1), (2, 4), (6, 4), (10, 4), (14, 4), (0, 7), (4, 8), (8, 7), (12, 8), (15, 7), (1, 11), (5, 11), (13, 11), (16, 11), (0, 15), (16, 15), (2, 18), (15, 19), (8, 23), (8, 27)]
    for i, (x, y) in enumerate(seed): p.rows(x, y, (['Gl.', 'gGG', '.gd'], ['.lG', 'GGg', 'dg.'])[i % 2])
    im.blit(p.edge('k').out(), 0, 0); return im


BARK = ramp('#80583c', 5)
CROWN = ramp('#50a048', 5)


def rootbell_tree(t=0.):
    """the Rootbell: a huge old oak, a small bell grown into the trunk over a gateway between its roots (112x100, middle of the sill at 56,90).
    t 0 = roots knotted over the gateway, 1 = drawn aside; the way through is 32 wide"""
    def rope(c, p, z, r0, r1, n=5):                                           # a root: a smooth bent line that thins out
        q = curve([(x, y, 0) for x, y in p], False, n); m = len(q) - 1
        for i in range(m):
            r = lambda j: r0 + (r1 - r0) * (j / m) ** 1.3
            c.limb((q[i][0], q[i][1], z), (q[i + 1][0], q[i + 1][1], z), r(i), r(i + 1), BARK)
    c = Clay(112, 100)
    c.cone(56, 26, 88, 24, 30, 0, BARK, curve=.3)
    for i, (p, r0, r1) in enumerate((                                         # the trunk is grown together of many stems that run out into roots
            (((79, 24), (81, 50), (88, 74), (108, 86)), 7, 1.6), (((33, 24), (31, 50), (24, 74), (4, 86)), 7, 1.6),
            (((72, 24), (76, 48), (82, 78), (96, 94)), 7, 2), (((40, 24), (36, 48), (30, 78), (16, 94)), 7, 2),
            (((50, 24), (47, 40), (38, 60), (33, 82), (27, 97)), 6.5, 2.2), (((64, 24), (66, 40), (75, 60), (79, 82), (86, 97)), 6.5, 2.2),
            (((57, 24), (55, 38), (58, 52)), 5.5, 4))):
        c.group(); rope(c, p, 32 + i * 3, r0, r1)
    for i, (x, y, rx, ry) in enumerate(((56, 10, 17, 10), (34, 12, 14, 10), (78, 12, 14, 10), (16, 20, 13, 10), (96, 20, 13, 10), (46, 18, 13, 9), (67, 18, 13, 9), (29, 23, 12, 9), (84, 23, 12, 9),
                                        (10, 31, 9, 7), (102, 31, 9, 7), (55, 27, 11, 8), (22, 33, 10, 7), (90, 33, 10, 7), (39, 30, 9, 7), (72, 30, 9, 7))):
        c.group().ball(x, y, 60 + i * 2, rx, ry, 8, CROWN)
    im = c.render(thr=3); R = random.Random(4); L = [tuple(q) for q in CROWN]
    hue = lambda x, y: tuple(int(v) for v in im.get(x, y)[:3])
    for _ in range(420):                                                      # leaves, as on the other trees
        x, y = R.randrange(3, 108), R.randrange(2, 40); p = hue(x, y)
        if p in L[2:]:
            i = L.index(p)
            for a, b, j in ((x, y, max(1, i - 1)), (x + 1, y, max(1, i - 1)), (x, y - 1, min(4, i + 1))):
                if hue(a, b) in L[1:]: im.put(a, b, L[j])
    for y in range(56, 91):                                                   # the gateway: a round arch, dark, with a worn sill
        hw = 16 if y >= 70 else 16 * (1 - ((70 - y) / 14.5) ** 2) ** .5
        for x in range(112):
            d = abs(x + .5 - 56)
            if d <= hw: im.put(x, y, INK if y < 87 else BARK[0])
            elif d <= hw + 1.2: im.put(x, y, INK)
    k = Clay(112, 100); e = t * t * (3 - 2 * t)
    for i, (shut, s) in enumerate(((((39, 54), (45, 66), (41, 78), (46, 92)), -1), (((73, 54), (66, 66), (71, 79), (66, 92)), 1), (((46, 51), (56, 62), (50, 76), (56, 92)), -1),
                                   (((67, 51), (55, 64), (63, 78), (60, 93)), 1), (((40, 62), (52, 70), (64, 74), (74, 86)), -1), (((73, 60), (62, 72), (50, 78), (38, 87)), 1))):
        o = i // 2                                                            # drawn aside: along the rim, the tips curled outwards
        away = ((56 + s * (6 + o * 5), 53 + o * 2), (56 + s * (17 + o * 2.4), 62 + o * 3), (56 + s * (19 + o * 2), 78), (56 + s * (24 + o * 3), 91 - o * 4))
        k.group(); rope(k, [(a + (x - a) * e, b + (y - b) * e) for (a, b), (x, y) in zip(shut, away)], 6 + i * 6, 3.6, 1.5)
    im.blit(k.render(), 0, 0)
    for y in range(100):                                                      # one ink for all outlines: 14 colours
        for x in range(112):
            if im.get(x, y)[3] and hue(x, y) in ((32, 16, 32), (24, 32, 32)): im.put(x, y, INK)
    G = {'k': INK, 'Y': '#f8e070', 'G': '#d8a038', 'g': '#885828'}
    for y, r in enumerate(('.....kkkk.....', '....kYGGgk....', '...kYGGGggk...', '...kYGGGggk...', '..kYYGGGGggk..', '..kYGGGGGggk..', '..kYGGGGGggk..', '.kYYGGGGGgggk.', 'kYYGGGGGGGgggk', 'kgggggggggggGk', '.kkkkkGGkkkkk.', '.....kGgk.....', '......kk......')):
        for x, ch in enumerate(r):
            if ch != '.': im.put(49 + x, 42 + y, G[ch])
    return im


def root_gate(t=0.):
    """a doorway grown of roots for the Rootbell Hollow (48x32: the opening is the two cells in the middle, x 8 to 39, the posts stand on the wall beside it).
    t 0 = roots knotted across it, 1 = drawn aside: only the frame stays, the floor shows through and nothing covers the way below the lintel"""
    from beasts import limb, tuft
    p = Pic(48, 32, {'1': '#d8a870', '2': '#a07048', '3': '#704838', '4': '#483038', '5': '#2c1c30', 'g': '#b0c058', 'h': '#688840', 'i': '#3c5840', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'g': 'i', 'h': 'i', 'i': 'k'})
    e = t * t * (3 - 2 * t)
    # the frame: two trunks that reach for each other over the way
    limb(p, ((43.6, 31), (43.4, 20), (44, 11), (41, 4.6), (31, 2.8), (17, 4.2)), 5.6, 2.6, '1234')
    limb(p, ((4, 31), (4.4, 20), (3.6, 11), (7, 4.2), (17, 2.6), (31, 4)), 5.6, 2.6, '1234')
    # shut: three from each side, crossed; drawn aside they lie on the posts
    for q, s, c in ((((8, 7), (18, 11), (28, 18), (41, 22)), -1, '2345'), (((40, 7), (30, 10), (19, 17), (7, 21)), 1, '2345'), (((7, 16), (17, 19), (28, 25), (40, 30)), -1, '1234'),
                    (((41, 15), (31, 19), (19, 25), (8, 30)), 1, '2345'), (((14, 4), (20, 10), (20, 20), (27, 30)), -1, '1234'), (((34, 4), (28, 11), (27, 20), (20, 30)), 1, '1234')):
        x0 = 24 + s * 19.6; y0 = q[0][1] + 2; away = ((x0, y0), (x0 + s * 1.2, y0 + 5), (x0 - s * .6, y0 + 9), (x0 + s * .8, min(30, y0 + 13)))
        z = [(a + (x - a) * (1 - e), b + (y - b) * (1 - e)) for (a, b), (x, y) in zip(away, q)]
        limb(p, z, 4.8 - e * 2.2, 2.4 - e * .9, c)
    for x, y, w, h, c in ((8, 4.6, 5, 5, 'ghi'), (39.6, 5, 4.6, 5, 'ghi')): tuft(p, x, y, w, h, *c)
    return p.tidy().edge('k').out()


def hollow_root():
    """a great root broken open, seen from above: she lets herself drop into the dark inside. Lies flat; the hole fills the cell"""
    from beasts import limb, tuft, P
    p = Pic(32, 28, {'1': '#d8a870', '2': '#a07048', '3': '#704838', '4': '#483038', '5': '#2c1c30', 'g': '#b0c058', 'h': '#688840', 'i': '#3c5840', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'g': 'i', 'h': 'i', 'i': 'k'})
    for q, w, c in ((((22, 6), (27, 4), (31, 1)), 4, '2345'), (((9, 7), (4, 6), (1, 2)), 4, '1234'), (((8, 21), (4, 23), (1, 27)), 3.6, '1234'), (((24, 21), (28, 23), (31, 26)), 3.6, '2345')): limb(p, q, w, 1.2, c)
    # the inside: far wall lit a little, then steps down into black
    p.fill('4', P((16, 5), (24, 8), (26, 14), (23, 21), (16, 23), (9, 21), (6, 14), (8, 8)))
    p.fill('5', P((16, 8.4), (23, 11), (24.6, 16), (22, 21), (16, 22.6), (10, 21), (7.4, 16), (9, 11)))
    p.fill('k', P((16, 11.6), (22, 13.6), (23, 17.4), (21, 21), (16, 22), (11, 21), (9, 17.4), (10, 13.6)))
    for q in (((10.6, 8), (10.8, 10), (11.4, 12)), ((15.4, 6.6), (15.4, 9), (15.6, 11)), ((20.6, 8), (20.4, 10), (20, 12.4))): p.stroke('3', P(*q), .9, .8)
    # the rim: two roots that hold each other
    limb(p, ((25, 21), (27.4, 14), (24, 6.6), (16, 4), (8, 6.4)), 4.2, 3, '2345')
    limb(p, ((7.4, 5.8), (4.6, 13), (7, 20.6), (15, 24.2), (25.6, 21)), 4.2, 3, '1234')
    tuft(p, 8, 5.4, 4, 4, *'ghi'); tuft(p, 24.6, 22, 3.4, 3, *'hii')
    return p.tidy().edge('k').out()


def bog_hat():
    """the Verger's tall black hat in the mud of the Deep, sunk to the brim, a list tucked in the band (24x24, middle of the brim at 12,18)"""
    from beasts import P
    p = Pic(24, 24, {'a': '#707098', 'b': '#484868', 'c': '#302c48', 'd': '#201c30', 'r': '#883848', 'w': '#f0e8d0', 'v': '#b0a088', 'm': '#685040', 'n': '#483830', 'l': '#907058', 'k': '#160c1a'},
            {'m': 'n', 'n': 'n', 'l': 'n', 'w': 'd', 'v': 'd', 'a': 'd', 'b': 'd', 'c': 'k', 'd': 'k', 'r': 'd'})
    p.fill('m', P((1, 19), (4, 16), (12, 14.6), (20, 16), (23, 19), (20, 22), (12, 23.4), (4, 22)))                      # wet mud, pushed up round it
    p.stroke('l', P((2, 18.4), (4.6, 16.4), (8, 15.6)), 1, .8); p.stroke('l', P((9, 22.4), (14, 22.6), (18, 21.6)), .9, .8)
    b = p.fill('c', P((3.6, 18), (6, 15), (13, 14), (20.4, 15.6), (21, 18.4), (17, 20.6), (10, 20.8), (5, 20)))          # brim
    p.stroke('b', P((4.4, 17.6), (6.4, 15.8), (9, 15)), 1.2, 1, b); p.stroke('d', P((8, 20.4), (14, 20.4), (20, 18.6)), 1.2, 1, b)
    p.pose(12, 18, rot=-.1)
    k = p.fill('c', P((7, 17.6), (6.8, 10), (5.8, 2.4), (12, 1), (18.2, 2.4), (17.2, 10), (17, 17.6), (12, 19)))          # crown, wider at the top
    p.fill('b', P((6, 2), (10.4, 1), (10, 10), (10.4, 19), (6.6, 18)), k); p.stroke('a', P((7.8, 4), (8.4, 9), (8.4, 13)), 1.2, 1, k); p.fill('d', P((15.4, 2), (19, 2), (18, 19), (14.8, 19)), k)
    p.fill('r', P((6, 13, 1), (12, 14.6), (18, 13, 1), (18, 16.4, 1), (12, 18), (6, 16.4, 1)), k)
    e = p.fill('b', P((6, 2.6), (12, .8), (18, 2.6), (12, 4.2)), k); p.stroke('a', P((7, 2.4), (11, 1.4), (15, 1.6)), .9, .8, e)
    p.fill('w', P((12.6, 8.6, 1), (16.4, 8, 1), (16.8, 15.4, 1), (13, 16, 1)))
    p.stroke('v', P((13.6, 10.6), (14.6, 10.5), (15.8, 10.4)), .8, .8); p.stroke('v', P((13.8, 12.8), (14.8, 12.7), (15.4, 12.6)), .8, .8)
    p.pose(12, 18)
    p.fill('m', P((6, 21), (9, 19.4), (13, 20.4), (16, 19.6), (19, 20.6), (14, 22.4), (9, 22.4)))                         # mud over the front of the brim
    p.stroke('l', P((7.6, 20.4), (9.4, 19.8), (11, 20.2)), .9, .8)
    return p.tidy().edge('k').out()


def song_seam(f=0, cut=0):
    """the humming seam: blue songsteel in a cave wall, two cells wide (32x28). f 1-5: a glint runs along it; cut: the lump for the clapper is gone"""
    from beasts import P
    p = Pic(32, 28, {'1': '#e8fcff', '2': '#98d8f0', '3': '#5098d0', '4': '#3860a0', '5': '#283868', 'r': '#483848', 's': '#302438', 'k': '#160c1a'},
            {'1': '5', '2': '5', '3': '5', '4': 'k', '5': 'k', 'r': 'k', 's': 'k'})
    p.fill('s', P((0, 11), (5, 5), (11, 6), (17, 2), (24, 4), (31, 9), (30, 17), (24, 19), (21, 25), (13, 24), (8, 19), (2, 18)))   # the split in the rock
    p.stroke('r', P((3, 17), (8, 18.4), (13, 23)), 1, .8); p.stroke('r', P((24, 18), (29, 16), (30, 11)), 1, .8)
    V = [((3, 12), (5, 7), (9, 8), (10, 14), (6, 16)), ((9, 9), (12, 5), (16, 8), (16, 16), (11, 18)), ((15, 7), (19, 3.4), (22, 8), (21, 15), (17, 15)), ((21, 8), (25, 6), (29, 10), (27, 15), (22, 15)), ((12, 16), (17, 14), (21, 16), (19, 22), (14, 22))]
    for i, q in enumerate(V):
        if cut and i == 4:
            m = p.fill('5', P(*q)); p.stroke('4', P((14, 21.4), (17, 22), (19, 21)), 1, .8, m); continue
        x, y = sum(a for a, _ in q) / 5, sum(b for _, b in q) / 5; on = f - 1 == (0, 1, 2, 3, 2)[i] or f - 2 == (0, 1, 2, 3, 2)[i]
        q = [(*c, 1) for c in q]
        m = p.fill('3', P(*q)); p.fill('4', P((x, y, 1), (*q[2][:2], 1), (*q[3][:2], 1), (*q[4][:2], 1)), m)
        p.fill('1' if on and f - 1 == (0, 1, 2, 3, 2)[i] else '2', P((*q[0][:2], 1), (*q[1][:2], 1), (x, y, 1)), m)
        if on: p.fill('2', P((*q[1][:2], 1), (*q[2][:2], 1), (x, y, 1)), m)
    return p.tidy().edge('k').out()


def hollow_log(left=False):
    """a hollow log lying in the wood, its dark end towards us: Cob walks in (36x34). It runs back to the upper right, or the upper left"""
    from beasts import limb, tuft, P
    p = Pic(36, 34, {'1': '#d8a870', '2': '#a07048', '3': '#704838', '4': '#483038', '5': '#2c1c30', 'y': '#f0d4a0', 'g': '#b0c058', 'h': '#688840', 'i': '#3c5840', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'y': '4', 'g': 'i', 'h': 'i', 'i': 'k'})
    b = p.fill('3', P((3, 21), (6, 13), (17, 3), (25, 1), (32, 4), (34, 11), (31, 18), (24, 31), (14, 32), (6, 29)))
    p.fill('2', P((3, 21), (6, 13), (17, 3), (25, 1), (29, 4), (18, 12), (8, 21)), b); p.fill('4', P((34, 9), (30, 11), (22, 24), (22, 32), (28, 27), (34, 17)), b)
    p.stroke('1', P((8, 12.4), (15, 6), (22, 2.6)), 1.8, 1, b)
    for q in (((14, 11), (19, 7), (24, 5.4)), ((21, 14), (26, 9), (31, 7)), ((24, 19), (28, 14), (32, 12))): p.stroke('4', P(*q), .9, .8, b)
    if left: limb(p, ((20, 7), (18, 3), (14, 1.6)), 3, 1.6, '2345')
    else: limb(p, ((28, 12), (32, 9), (34.4, 4.6)), 3, 1.6, '2345')
    e = p.fill('2', P((3, 22), (6, 14.6), (13.6, 12), (21, 14.6), (24, 22), (21.4, 30), (13.6, 32.4), (5.6, 30)))                    # the broken rim
    p.stroke('y', P((4.4, 22), (6.8, 16), (13, 13.4), (19, 15)), 1.8, 1.2, e); p.stroke('3', P((21, 29), (23, 23), (21, 17)), 1.4, 1, e)
    p.fill('4', P((5.6, 23), (8, 17.4), (13.6, 15.4), (19.6, 17.4), (21.6, 23), (19.8, 29.6), (13.6, 31), (7.2, 29.6)))
    p.fill('k', P((7.4, 24.4), (9.4, 19.6), (14, 17.6), (19, 19.8), (20.4, 24.6), (18.8, 29.6), (13.6, 30.6), (8.4, 29.6)))
    tuft(p, 23, 5, 5.4, 5, *'ghi'); tuft(p, 7, 14.6, 3.6, 4, *'ghi')
    for x, y, h in ((3, 32, 4), (5.4, 32.4, 3), (22.6, 32.4, 4.6), (25, 32, 6), (27.4, 31, 4)): p.stroke('h' if x < 24 else 'i', P((x, y), (x + .2, y - h * .5), (x + (1 if x > 14 else -1), y - h)), 1.2, .8)
    im = p.tidy().edge('k').out()
    return im


def singcap(kind='high', f=0):
    """a mushroom that sings (28x34, foot at 14,31). high: tall and slim under a pointed blue cap; low: squat and broad under a flat plum cap.
    f 0 = still, mouth shut; 1..3 = singing: draws breath (squashed), sings (stretched, mouth wide), sinks back"""
    sq = (0, -2, 2, 1)[f]; hi = kind == 'high'
    c = Clay(28, 34); C = ramp('#3c90a8' if hi else '#985070', 5); T = ramp('#d0b888', 4)
    if hi:
        top, rim = 4 - sq, 16 - sq
        c.cone(14, rim - 3, 29, 2.6, 3.6, 0, T, curve=-.2).ball(14, 29, 0, 4.4, 2.4, 3, T)
        c.group().cone(14, top, rim, 1, 7.6 - sq * .4, 6, C, curve=.2).ball(14, rim - .5, 6, 8.2 - sq * .4, 2, 6, C)
    else:
        top, rim = 11 - sq, 20 - sq
        c.cone(14, rim - 3, 29, 6, 7.4, 0, T, curve=-.1).ball(14, 28.6, 0, 8.4, 2.8, 4, T)
        c.group().ball(14, rim - 2, 6, 12.6 - sq * .4, 7 + sq * .5, 7, C)
    im = c.render()
    if not hi:                                                                # the cap is flat underneath, its shadow on the stem
        for y in range(rim + 1, 29):
            for x in range(28):
                d = abs(x - 13.5)
                if not im.get(x, y)[3] or y > 25: continue
                if d > 8: im.a[y, x] = 0
                elif d > 7: im.put(x, y, INK)
                else: im.put(x, y, T[1 if y == rim + 1 or x > 18 else 3 if x < 12 else 2])
        for x in range(28):                                                   # close the outline under the rim
            if im.get(x, rim)[3] and not im.get(x, rim + 1)[3]: im.put(x, rim, INK)
    for x, y, n in (((13, 8, 2), (17, 13, 2), (10, 13, 2)) if hi else ((13, 13, 3), (6, 17, 2), (20, 17, 2))):
        im.rect(x, y - sq, n, 2, '#f8f0d8')
    ey, e = rim + (4 if hi else 3), 1 if hi else 3
    for x in (13 - e, 14 + e):
        im.put(x, ey, INK)
        if f != 2: im.put(x, ey + 1, INK)
    big = ('kkkk', 'kRRk', 'kRRk', '.kk.') if hi else ('.kkkkkk.', 'kRRRRRRk', 'kRRRRRRk', '.kkkkkk.')
    for y, l in enumerate(big if f == 2 else (('kk',) if hi else ('.kkkk.',))):
        for x, ch in enumerate(l):
            if ch != '.': im.put(14 - len(l) // 2 + x, ey + 2 + y, INK if ch == 'k' else '#a03848')
    return im


def road_bell(k='idle', sw=0.):
    """36x44, a wayside bell under its own small roof: two oak posts on a stone step. cracked: dull and split, the rope torn; idle: mended with a bright seam; sw: swing in radians"""
    im = Canvas(36, 44); bad = k == 'cracked'
    b = Pic(36, 44, dict(a='#d8d8d0', b='#a8a8b0', c='#787890', d='#787890', k='#181028', m='#88b050', n='#507840'), {'m': 'n'})
    st = b.fill('b', '4,36! 32,36! 34,38! 34,43! 2,43! 2,38!'); b.fill('a', '4,36! 32,36! 33,38! 3,38!', st); b.fill('c', '2,41! 34,41! 34,43! 2,43!', st); b.fill('c', '30,38! 34,38! 34,43! 30,43!', st)
    for x in (12, 23): b.rows(x, 39, ['d', 'd', 'd', 'd'])
    b.rows(2, 40, ['.m...', 'mmn.m', 'nmnmn', 'nnnnn']); b.rows(28, 40, ['...m..', '.m.mn.', 'mnmnnm', 'nnnnnn'])
    im.blit(b.tidy().edge('k').out())
    w = Pic(36, 44, dict(a='#d8a868', b='#a87048', c='#784830', d='#503028', k='#181028'), {})
    for x in (6, 26):                                                                # the posts, light on the left edge
        q = w.fill('b', '%d,9! %d,9! %d,37! %d,37!' % (x, x + 4, x + 4, x)); w.fill('a', '%d,9! %d,9! %d,37! %d,37!' % (x, x + 1, x + 1, x), q); w.fill('c', '%d,9! %d,9! %d,37! %d,37!' % (x + 3, x + 4, x + 4, x + 3), q)
        w.rows(x + 1, 22, ['.c', '.c', 'c.', 'c.']); w.rows(x + 1, 30, ['c.', '.c', '.c'])
    q = w.fill('b', '4,12! 32,12! 32,15! 4,15!'); w.fill('a', '4,12! 32,12! 32,13! 4,13!', q); w.fill('c', '4,14! 32,14! 32,15! 4,15!', q)   # the beam
    im.blit(w.tidy().edge('k').out())
    # the bell on its iron strap, the rope with its tassel under it (torn off when cracked)
    im.rect(17, 14, 2, 2, '#503028')
    s = int(round(sw * 12))
    if not bad:
        for y in range(28, 32): im.put(18 + s, y, '#b86048' if y % 2 else '#e09068')
        im.rect(17 + s, 32, 3, 1, '#e09068'); im.rect(17 + s, 33, 3, 2, '#b86048'); im.put(18 + s, 34, '#804038')
    o = bell(12, 14, [rgb(c) for c in '#503028 #787890 #787890 #a8a8b0 #d8d8d0 #d8d8d0'.split()] if bad else BR)
    q = np.argwhere(o.a[..., 3] > 0); x0, y0 = 18 - int(round((q[:, 1].min() + q[:, 1].max()) / 2.)), q[:, 0].min()
    for y, x in q: im.put(x + x0 + int(round(sw * (y - y0))), y - y0 + 15, tuple(int(v) for v in o.a[y, x]))   # it hangs from the strap, so each row moves more
    if bad:
        for x, y in ((18, 26), (18, 25), (17, 24), (17, 23), (18, 22), (18, 21), (19, 24)): im.put(x, y, INK)
    elif not sw:
        for x, y in ((18, 25), (17, 24), (17, 23), (18, 22), (18, 21)): im.put(x, y, '#f8f0b0')
    # the roof: two rows of shingles, moss on the shady side
    f = Pic(36, 44, dict(a='#e09068', b='#b86048', c='#804038', d='#582830', k='#181028', m='#88b050', n='#507840'), {'m': 'n'})
    q = f.fill('b', '8,2! 28,2! 34,10! 34,12! 2,12! 2,10!'); f.fill('a', '8,2! 28,2! 29,4! 7,4!', q); f.fill('c', '2,10! 34,10! 34,12! 2,12!', q); f.fill('c', '26,2! 28,2! 34,10! 34,12! 31,12!', q)
    for x in range(6, 32, 5): f.rows(x, 7, ['cc', '.c', '.c'])
    for x in range(9, 28, 5): f.rows(x, 4, ['c', 'c', 'c'])
    f.rows(5, 6, ['ccccccccccccccccccccccccc'][:1])
    f.rows(26, 8, ['..mm..', '.mmnm.', 'mnnnmn', 'n.n..n'])
    if bad: f.rows(11, 9, ['dddd', 'dddd', 'dddd'])
    im.blit(f.tidy().edge('k').out())
    # one small set of colours for the whole thing
    pal = np.array([rgb(c) for c in '#181028 #d8d8d0 #a8a8b0 #787890 #88b050 #507840 #d8a868 #a87048 #784830 #503028 #e09068 #b86048 #f8f0b0 #f0c048 #c08030'.split()], int)
    on = im.a[..., 3] > 0; v = im.a[on][:, :3].astype(int)
    im.a[on, :3] = pal[((v[:, None] - pal[None]) ** 2).sum(2).argmin(1)]
    return im


# ---------------------------------------------------------------- icons, 16x16; ui.py takes them into the sheet `icon`
_IK = {'k': INK, 'W': '#f8f8f0', 'w': '#e0d8d0', 's': '#b0a8b8', 'T': '#d8a868', 't': '#a87848', 'd': '#704838', 'G': '#a8c050', 'g': '#587838', 'P': '#a870b8', 'p': '#784888',
       'B': '#5888b8', 'b': '#385890', 'n': '#283860', 'O': '#f8d868', 'o': '#c08830', 'C': '#f8f0d8', 'c': '#c8b898'}
_IC = {
    # a tied-open sack, the wool swelling out of it, one burr caught in the wool
    'wool': ('.....kkkkk......', '...kkWWWWWkkk...', '..kWWWWwWWWWsk..', '.kWWwWWWWWwWWsk.', '.kWWWWwWWWWWwsk.', '.kwWWWWWwWggksk.', '..ksWwWWWgGGgk..', '..kTkwWWskggkk..',
             '...kTTkkkttkk...', '..kddddddddddk..', '..kTTtttttttdk..', '.kTTTtttttttddk.', '.kTTttttttttddk.', '.kTttttttttdddk.', '..kttttttddddk..', '...kkkkkkkkkk...'),
    # a coat pocket full of down, two seeds already on their way
    'down': ('............W.W.', '...W.W.....WWWWW', '..WWWWW.....sWs.', '...sWs.......s..', '....s........d..', '....d..WW.......', '..kkkkWWWWkWkk..', '.kBBBkwWWwkWwBk.',
             '.kBbbkkkkkkkkbk.', '.kBCbbbbbbbbCnk.', '.kBbbbbbbbbbbnk.', '.kBCbbbbbbbbCnk.', '.kBbbbbbbbbbbnk.', '.kbbCbbbbbbCbnk.', '..kknbCbbCbnkk..', '....kkkkkkkk....'),
    # the log book: blue leather, brass corners and clasp, a bell on the cover
    'ismere_log': ('..kkkkkkkkkkkk..', '.knOObbbbbbOOnk.', '.knOBBBbbbbboOk.', '.knBBBbOobbbbbk.', '.knBBbOOoobbbbk.', '.knBbbOOoobbkkkk', '.knBbbOOoobkOOok', '.knBbOOOooobkook',
                   '.knBbbbkkbbbkkkk', '.knbbbbbbbbbbbk.', '.knobbbbbbbbook.', '.knoobbbbbboonk.', '.kCkkkkkkkkkkkk.', '.kCCCCCCCCCCck..', '.kkcccccccccck..', '..kkkkkkkkkkkk..'),
    # a round bun: shiny sugar top, five currants, pale crumb under the crust
    'bun': ('................', '................', '.....kkkkkk.....', '...kkTTTTTTkk...', '..kTTCCTTTTTtk..', '.kTTCWCTkTTTttk.', '.kTkCCTTTTTkttk.', 'kTTTTTTTTTTTtttk',
           'kTTTTkTTTkTTtttk', 'kTTTTTTTTTTtttdk', 'kttTTTTTTTtttddk', 'kdttttttttttdddk', '.kcCCCCCCCCCcck.', '..kccccccccckk..', '...kkkkkkkkk....', '................'),
    # eel pie in its dish: crimped rim, a slit, the eel looking out of the crust
    'pie': ('................', '.....kkkk.......', '....kGGGgk......', '...kGWkGggk.....', '...kGGGGggk.....', '....kkkkGgkkk...', '..kkTTTkGgkTTkk.', '.kTTCCTkGgkTTTtk',
           '.kTCTTTTkkTTdTtk', 'kOTTTdTTTTTdTTtk', 'kOoOTTdTTTTTTOok', '.kkOoOOoOOoOookk', '.kWkkkkkkkkkkbk.', '..kBWWBBBBbbnk..', '...kkBBbbbnkk...', '.....kkkkkk.....'),
    # a creased sheet, scrawl in lines of uneven length, a shard drawn in the corner, a grease spot from the pie
    'dorrit_list': ('...kkkkkkkkkk...', '..kCWWWWWWWCkk..', '..kWppWpWppWcCk.', '..kWWWWWWWWWkkk.', '..kWpWpppWWWCck.', '..kWWWWWWWWWWck.', '..kCppWppWpWWck.', '..kWWWWWWWWWWck.',
                   '..kWpppWWWBBWck.', '..kWWWWWWBBbWck.', '.kkWppWpWBbbWck.', '.kWWWWWWWWbWCck.', '.kCWTTWWWWWWCck.', '.kcCTTCCCCCCcck.', '..kkkkkkkkkkkk..', '................'),
}


def icons_more():
    """{name: picture} for `icons()` in ui.py"""
    out = {}
    for n, rows in _IC.items():
        im = Canvas(16, 16); im.stamp(rows, _IK); out[n] = im
    return out


def build():
    b_nell_bellows(); b_galewick_things(); b_galeworks_things()
    d = osk_drawer
    rb = road_bell; S('road_bell', 18, 40, idle=rb(), swing=(8, [rb(sw=.18), rb(), rb(sw=-.18), rb()]), cracked=rb('cracked'))
    S('osk_drawer', 16, 20, locked=d(), opening=(8, [d(), d(3), d(6), d(8, 'spoon')]), spoon=d(8, 'spoon'), coat=d(8, 'coat'), fork=d(8, 'fork'), empty=d(8))
    S('tiny_coat', 8, 15, folded=tiny_coat('folded'), held=tiny_coat('held'))
    S('stove_out', 12, 33, idle=stove_out())
    S('wall_hook', 8, 19, empty=wall_hook(0), cap=wall_hook('cap'), tools=wall_hook('tools'))
    S('door_marks', 4, 31, twelve=door_marks(0), new=door_marks(1))
    S('blanket', 8, 10, idle=blanket()); S('flower_jar', 6, 18, idle=flower_jar())
    S('anvil_bell', 12, 17, half=anvil_bell(0), done=anvil_bell(1))
    S('chair', 8, 21, down=chair('down'), side=chair('side'))
    S('log_book', 10, 12, shut=log_book('shut'), open=log_book('open'))
    # Saltry
    S('shutters', 11, 6, **{k: shutters(k) for k in ('closed', 'open', 'ajar', 'dark')})
    S('poster', 8, 19, **{k: poster(k) for k in ('bell', 'vane', 'moustache', 'over', 'torn', 'thanks')})
    S('bunting', 16, 1, wave=(5, [bunting(f) for f in range(4)]), still=bunting(None))
    sw = [0, .12, .2, .12, 0, -.12, -.2, -.12]
    S('harbour_bell', 24, 52, idle=harbour_bell(), swing=(10, [harbour_bell(v) for v in sw]), split=harbour_bell(split=True), empty=harbour_bell(empty=True))
    S('town_gate', 24, 36, shut=town_gate('shut'), open=town_gate('open'), gone=town_gate('gone')); [S('town_gate_side_' + e, 22, 36 if e == 'n' else 50, **{k: town_gate_side(k, e) for k in ('shut', 'open', 'gone')}) for e in 'ns']; S('cape_far', 28, 26, idle=cape_far()); S('cape_light', 28, 26, idle=(3, [cape_light(k) for k in range(8)]))
    S('gate_bench', 16, 17, idle=gate_bench())
    S('well_lid', 14, 8, idle=well_lid()); S('stools_stacked', 8, 23, idle=stools_stacked()); S('boots', 8, 12, pair=boots('pair'), one=boots('one'))
    S('burnt_letter', 7, 9, idle=burnt_letter()); S('toy_boat', 9, 17, idle=toy_boat(), water=(3, [toy_boat(f) for f in range(4)]))
    S('hen', 9, 16, idle=hen('idle'), walk=(8, [hen('walk', f) for f in range(4)]), peck=(5, [hen('peck', 0), hen('peck', 1)]), sit=hen('sit'))
    S('hen_crate', 12, 21, idle=(2, [hen_crate(0), hen_crate(1)])); S('feast_table', 16, 24, pie=feast_table('pie'), left=feast_table('left'), bare=feast_table('bare')); S('seaweed', 8, 12, idle=seaweed())
    # asked for by the story
    S('nell_bed', 10, 30, sleep=(1, [nell_bed(0), nell_bed(1)])); S('h_inn', 36, 69, idle=inn())
    run = lambda v: (11, [pup(v, f, dy=(-1.4, 0, -1.4, 0)[f], wag=(0, 1, 0, -1)[f]) for f in range(4)])
    wag = lambda v: (6, [pup(v, wag=w) for w in (0, 1, 0, -1)])
    S('pup', 13, 21, idle=wag('r'), run=run('r'), sleep=(1.4, [pup(lie=True), pup(lie=True, dy=-.7)]), eat=(5, [pup(head=1), pup(head=.8)]),
      idle_d=wag('d'), run_d=run('d'), idle_u=wag('u'), run_u=run('u'), blink=(1, [pup('d', blink=True)]))
    S('waterwheel', 26, 47, turn=(6, [waterwheel(f) for f in range(48)]), still=waterwheel(0), dry=(0, [waterwheel(f, True) for f in range(0, 48, 6)]))
    S('magpie_feather', 8, 6, idle=magpie_feather()); S('magpie_nest', 14, 24, idle=(4, [magpie_nest(g) for g in (-1, -1, 0, -1, -1, 1, -1, -1, 2, -1)]), taken=(4, [magpie_nest(g, False) for g in (-1, -1, 0, -1, -1, -1, 2, -1)]))
    S('magpie', 17, 21, idle=(3, [magpie(), magpie(), magpie(tail=1), magpie(), magpie(head=1), magpie(shut=1)]), hop=(8, [magpie(y=1, legs=1), magpie(y=-3, tail=2, legs=2), magpie(y=-5, tail=2, legs=1), magpie(tail=1)]),
      peck=(5, [magpie(head=1), magpie(head=2, tail=1), magpie(head=2, tail=1, shut=1), magpie(head=1)]), shiny=(3, [magpie(shiny=1), magpie(shiny=1), magpie(tail=1, shiny=1), magpie(shiny=1, shut=1)]))
    S('scarf', 8, 13, **{k: scarf(k) for k in SCARVES}, across2=scarf('across', -1), down2=scarf('down', -1))
    W = (0, 0, 0, 1, 2, 1); S('scarecrow', 15, 39, idle=(3, [scarecrow('d', i) for i in W]), **{v: (3, [scarecrow(v, i) for i in W]) for v in 'dlru'})
    S('crow', 16, 27, idle=(3, [crow(), crow(), crow(head=1), crow(), crow(shut=1), crow()]), caw=(5, [crow(head=-1), crow('caw', head=-1), crow('caw'), crow()]), peck=(4, [crow(), crow('bow'), crow('bow', shut=1), crow()]),
      fly=(9, [crow(f'fly{i}') for i in range(4)]))
    S('bowl', 8, 9, full=dog_bowl(), empty=dog_bowl(False)); S('blackboard', 15, 31, idle=blackboard(), clean=blackboard(False))
    S('campfire', 16, 29, lit=(8, [campfire(f) for f in range(4)]), out=campfire(0, False)); S('snare', 11, 23, set=snare(), sprung=snare('sprung'))
    S('nest_tree', 18, 60, **{k: nest_tree(k) for k in ('shut', 'open', 'fresh')}); S('thistle', 15, 39, full=(2, [thistle(f=0), thistle(f=1)]), bald=thistle(True))
    S('holt_log', 20, 43, **{k: holt_log(i) for i, k in enumerate(('bare', 'sprout', 'shoot', 'tree'))})
    S('rootbell_tree', 56, 90, shut=rootbell_tree(0), opening=(8, [rootbell_tree(t) for t in (.25, .5, .75, 1)]), open=rootbell_tree(1))
    S('bog_hat', 12, 18, idle=bog_hat())
    S('song_seam', 16, 14, still=song_seam(), glimmer=(8, [song_seam(i) for i in (1, 2, 3, 4, 5, 6)] + [song_seam()] * 14), cut=song_seam(0, 1))
    S('hollow_log', 14, 24, idle=hollow_log(), left=hollow_log(True))
    S('hollow_root', 16, 16, idle=hollow_root())
    S('root_gate', 24, 32, shut=root_gate(0), opening=(8, [root_gate(v) for v in (.3, .55, .8, 1)]), open=root_gate(1))
    for k in ('high', 'low'): S('singcap_' + k, 14, 31, still=singcap(k), sing=(7, [singcap(k, f) for f in (1, 2, 2, 3)]))
    S('milestone', 9, 23, **{k: milestone(k) for k in ('bell', 'vane', 'mossy', 'broken')}); S('milestone_top', 8, 8, idle=fallen_top())
    S('dead_lamp', 7, 40, dead=dead_lamp('dead'), catch=dead_lamp('catch'), lit=(2, [dead_lamp('lit'), dead_lamp('lit', 1)]))
    S('poster_post', 10, 30, **{k: poster_post(k) for k in ('bell', 'moustache', 'over', 'thanks', 'torn', 'vane')}, ivy=poster_ivy())
    S('barrier', 20, 44, shut=barrier(), opening=(10, [barrier(.15), barrier(.45), barrier(.75), barrier(1.04), barrier(.97)]), open=barrier(1))
    S('culvert', 16, 29, idle=culvert())
    S('cart_track', 14, 15, glass=(8, [cart_track(0), cart_track(1), cart_track(2)] + [cart_track()] * 13), idle=cart_track(shard=False))
    S('deck_chair', 12, 31, empty=deck_chair(), back=deck_chair('back'), stack=chair_stack(), **{'sleep_%d' % i: (1, [sleeper(i), sleeper(i, 1)]) for i in range(1, 7)})
    S('brush_bucket', 9, 16, idle=(2, [brush_bucket(), brush_bucket(1)]))
    S('tea_table', 17, 27, idle=(4, [tea_table(i) for i in range(3)]))
    S('tea_stall', 26, 54, idle=(4, [tea_stall(i) for i in range(3)]))
    S('quiet_house', 44, 69, idle=quiet_house(), ajar=quiet_house('ajar'), open=(5, [quiet_house('open', f) for f in range(4)]))
    # the Sea Cave
    pc = pale_crab; walk = lambda: (9, [pc(legs=1), pc(), pc(legs=2), pc()])
    S('pale_crab', 10, 13, idle=(2, [pc(), pc(f=1)]), walk=walk(), wave=(4, [pc('wave'), pc('wave', 1)]), sit=pc('sit'), sit_u=pc('up'), sit_r=pc('side'), sit_l=pc('side', flip=True))
    S('flat_rock', 20, 21, idle=flat_rock()); S('mound', 14, 17, idle=mound(), top=mound(), open=mound('open')); [S(n, 20, 48, still=old_stone(broad=w), hum=(6, [old_stone('hum', f, w) for f in range(4)]), lit=(5, [old_stone('lit', f, w) for f in range(4)]), blank=old_stone('blank', 0, w), frost=old_stone('frost', 0, w)) for n, w in (('old_stone', False), ('old_stone_b', True))]
    S('cob_bell', 10, 17, stand=cob_bell(), lie=cob_bell('lie'))
    S('osk_scarf', 12, 32, **{'idle_' + v: (1.4, [osk_scarf(v), osk_scarf(v, 1)]) for v in 'dur'})


if __name__ == '__main__':
    build(); save_meta(); print('props_more ok')
