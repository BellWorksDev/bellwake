"""Bosses drawn by hand (docs/ART.md, "the drawing standard"): one body with pose and weight, light from the upper left, every movement drawn anew."""
import sys
from math import sin, pi
from draw import Pic, curve, pts
from pix import sheet, save_meta

S = lambda t: sin(t * pi / 2)


def P(*a): return ' '.join('%.2f,%.2f%s' % (q[0], q[1], '!' if len(q) > 2 else '') for q in a)


def bigmurmur(t=0, atk=0, shut=0, ps=None, eat=0, seed=0):
    """a heap of hushed voices under one shroud: heavy hood with a curl, hollow face turned a little to the right, long sleeves"""
    p = Pic(40, 42, {'1': '#f0f4ff', '2': '#c4cce8', '3': '#8890b8', '4': '#586094', '5': '#343868', 'k': '#141028', 'y': '#f8f0c0', 'm': '#704070'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'k': 'k', 'm': 'k'})
    if ps: p.pose(20, 40, *ps)
    b = S(t) * .9; h = S(t - 1) * .8; q = [S(t - 1 - i * .5) * 2 for i in range(5)]; e = [S(t - i * .8) * 1.3 for i in range(5)]
    if atk: b -= 1.2
    X = [7, 13, 20, 27, 33] if atk else [5.5, 12, 19.5, 27, 34]; Y = [35, 38.5, 40, 38, 35.5] if atk else [37, 39, 40, 38.5, 36.5]
    hem = []
    for i in range(4, -1, -1):
        hem.append((X[i] + q[i], Y[i] + min(e[i], .8), 1))
        if i: hem.append(((X[i] + X[i - 1]) / 2 + .8 + q[i] * .3, 32.5 + i % 2 + e[i] * .4))
    # shroud: from the crown over the shoulders to five torn ends
    s = p.fill('3', P((5.5, 28), (6, 20 + b), (8.5, 12 + b), (13.5, 6 + b), (20, 4 + b), (27, 5.8 + b), (32, 11 + b), (34.5, 19 + b), (35, 28), *hem))
    p.fill('2', P((3, 34), (4, 18 + b), (9, 8 + b), (16, 3 + b), (25, 4 + b), (24, 7.5 + b), (16, 9.5 + b), (11.5, 15 + b), (10.5, 23), (12, 30), (9, 40)), s)
    p.fill('4', P((29.5, 6 + b), (37, 14 + b), (39, 30), (36, 42), (28, 42), (30.5, 33), (32, 25), (31.5, 16 + b)), s)
    # long folds that run from under the face into the torn ends
    for i, x, c, w in ((1, 15, '4', 2.6), (2, 22.5, '4', 3), (3, 28, '5', 2.4)): p.stroke(c, P((x, 26 + b), (x + .5 + q[i] * .2, 31), ((X[i] + X[i - 1]) / 2 + 2 + q[i] * .5, 36)), .7, 1.4, s, mid=w)
    for i, x in ((1, 12.5), (2, 19)): p.stroke('2', P((x, 27), (X[i] - 1 + q[i] * .5, 32.5), (X[i] - .3 + q[i], 37 + e[i])), .8, .6, s, mid=2.6)
    p.stroke('1', P((7, 21 + b), (9, 14 + b), (13, 9 + b), (18, 6.4 + b)), .7, .7, s, mid=2.6)
    # the curl on the hood, its tip swings after the body
    c = p.fill('3', P((13, 8 + b), (16.5, 3 + b), (22, 1 + b), (28 + h, 1.2 + b), (32 + h * 1.6, 4 + b), (32 + h * 2, 8 + b + h * .5, 1), (29 + h * 1.6, 5.8 + b), (25.5, 5.5 + b), (24.5, 8.5 + b)))
    p.fill('2', P((12, 9 + b), (16.5, 2 + b), (22, 0 + b), (28 + h, .5 + b), (25 + h, 3 + b), (20, 4 + b), (18, 8 + b)), c)
    p.stroke('4', P((21.5, 8.5 + b), (24, 5 + b), (28.5 + h, 4.6 + b), (31.5 + h * 1.8, 7 + b)), .7, .6, c, mid=1.5)
    # hollow face: turned to the right, the hood throws its shadow on the brow
    B = b + (-1 if atk else 0); g = 1.5 if atk else 0
    f = p.fill('5', P((11.8, 17.5 + B), (15, 12.3 + B), (21.5, 10.4 + B), (28, 12.4 + B), (31, 17.5 + B), (30.2, 23.5 + B), (26, 28 + B + g), (21, 30 + B + g), (15.5, 27 + B + g), (12.4, 23 + B)))
    p.fill('4', P((13.2, 21 + B), (16, 17.5 + B), (21, 18.6 + B), (23.5, 17 + B), (28.5, 18 + B), (29, 21 + B), (26, 26 + B + g), (21.5, 28.6 + B + g), (16.5, 26 + B + g)), f)
    p.fill('3', P((13, 21.5 + B), (15.5, 21.5 + B), (17.5, 23.6 + B), (18.5, 26.5 + B + g), (16, 26 + B + g)), f)
    p.stroke('3', P((22.6, 16.5 + B), (23.6, 20 + B), (22.4, 21.6 + B)), .9, 1.4, f)
    p.stroke('1', P((11, 20 + B), (12.6, 14 + B), (17, 10.6 + B), (21.5, 9.4 + B)), .8, .8, s, mid=1.7); p.stroke('2', P((21.5, 9.4 + B), (28.5, 11.4 + B), (31.8, 17.5 + B), (31, 24 + B)), 1, .7, s, mid=1.5)
    n = round(B)
    if shut: p.rows(13, 18 + n, ['kk...', '.kkk.', '...kk', '.kkk.', 'kk...']); p.rows(25, 18 + n, ['..kk', 'kkk.', 'k...', 'kkk.', '..kk']); p.rows(19, 25 + n, ['.kkkk.', 'k....k'])
    elif atk:
        p.rows(13, 15 + n, ['kk.....', 'kkkk...', 'kyyykk.', '.kyyykk', '..kkkkk']); p.rows(25, 15 + n, ['...kk', '.kkkk', 'kkyyk', 'kyyk.', 'kkk..'])
        o = .8 * S(t); p.fill('k', P((15.5, 23 + B), (21, 21.6 + B), (27.5, 22.6 + B), (27, 27 + B + o), (22, 31 + B + o), (17, 28 + B + o)), s)
        p.fill('m', P((18, 28 + B + o), (22, 26 + B + o), (25.5, 27 + B + o), (22, 30.2 + B + o)), s); p.rows(17, 23 + n, ['2.2.22.2', '2....2..'])
    else:
        p.rows(13, 16 + n, ['.kkk..', 'kkkkk.', 'kkyykk', 'kkyykk', 'kkkkkk', '.kkkk.']); p.rows(25, 16 + n, ['.kkk.', 'kkkkk', 'kyykk', 'kyykk', 'kkkkk', '.kkk.']); p.rows(20, 24 + n, ['.kk.', 'kmmk', 'kmmk', '.kk.'])
    # sleeves: they fall from the shoulders in one piece with the shroud, or are thrown out with claws for the scream
    w, v = S(t - 1) * .9, S(t - 2) * .9
    if atk:
        for d, c, l, dk in ((-1, '2', '1', '3'), (1, '3', '2', '4')):
            o = lambda x, y: (20.5 + d * x, y); z = w * d * .6
            for G in ((o(15.4, 11 + z), o(14.4, 7.5 + z), o(11.8, 5.6 + z)), (o(17, 10.5 + z), o(17, 6.5 + z), o(14.8, 3.2 + z)), (o(18.4, 11.5 + z), o(19, 8.5 + z), o(18.4, 5.4 + z))): p.stroke(c, P(*G), 1.7, .9)
            a = p.fill(c, P(o(10.5, 21 + b), o(13, 19.5 + b), o(14.4, 15), (*o(14, 11 + z), 1), (*o(18.9, 11.5 + z), 1), o(19.2, 17), o(18.6, 22.5), (*o(17.6, 30), 1), o(14.5, 28.5), o(11.5, 30.5)))
            p.stroke(dk, P(o(12, 29.5), o(13.5, 24), o(15.6, 19), o(15.8, 13 + z)), 2, .7, a, mid=1.8); p.stroke(l, P(o(18.4, 12.5 + z), o(18.2, 17), o(17, 22), o(16.4, 27)), .8, .7, a, mid=1.7)
    else:
        for G in ((5.4, 33 + w, 5, 37 + w), (3.6, 32.5 + w, 2.8, 36 + w), (7.2, 33 + w, 7.4, 36.4 + w)): p.stroke('2', P(G[:2], G[2:]), 1.4, .9)
        for G in ((35, 32 + v, 35.6, 36 + v), (33.3, 32 + v, 33.2, 35.4 + v), (36.6, 31.5 + v, 37.4, 34.6 + v)): p.stroke('3', P(G[:2], G[2:]), 1.4, .9)
        a = p.fill('2', P((8.5, 17 + b), (10.6, 21 + b), (11, 27), (*(10.3 + w * .4, 33.2 + w), 1), (6, 34 + w), (*(1.6 + w * .4, 32 + w), 1), (3, 25 + b), (5.5, 19 + b)))
        p.stroke('4', P((9.6, 20 + b), (10.6, 26), (9.8, 33 + w)), .6, 1.6, a); p.stroke('3', P((7.6, 23 + b), (7.4, 28), (6.4, 33 + w)), .5, 1.9, a); p.stroke('1', P((7.2, 19 + b), (4.8, 24 + b), (3.4, 30 + w)), .8, .8, a, mid=1.8)
        a = p.fill('3', P((33, 17 + b), (31.4, 21 + b), (31, 27), (*(31 + v * .4, 32.5 + v), 1), (35, 33.4 + v), (*(38.3 + v * .4, 31 + v), 1), (37, 24.5 + b), (35.2, 19 + b)))
        p.stroke('5', P((32, 21 + b), (31.4, 26), (32, 32 + v)), .7, 1.6, a); p.stroke('4', P((35.6, 22 + b), (36.6, 27), (37, 31 + v)), .8, 2.2, a); p.stroke('2', P((33.4, 20 + b), (33.4, 25), (34, 30 + v)), .6, .7, a, mid=1.3)
    if eat: p.eat(eat, seed)
    return p.tidy().edge('k').out()


def b_bigmurmur():
    g = bigmurmur
    sheet('bigmurmur', {'idle': (5, [g(t) for t in range(4)]), 'atk': (7, [g(t, 1) for t in range(4)]),
                        'hurt': (12, [g(0, shut=1, ps=(1.0, .78, -.1)), g(1, shut=1, ps=(.92, .98, .09))]),
                        'die': (7, [g(1, shut=1, ps=(.96, .92), eat=.12), g(2, shut=1, ps=(.84, .88, .04, 3), eat=.34, seed=1),
                                    g(3, shut=1, ps=(.66, .78, -.05, 6), eat=.56, seed=2), g(0, shut=1, ps=(.5, .62, .04, 10), eat=.76, seed=3)])}, 20, 42)


def fathom(t=0, o=0., stun=0, ps=None, eat=0, seed=0):
    """old angler mother, turned a little to the right: humped back with spines, heavy brows over milky eyes, pale underbite. o: how far the jaw hangs"""
    p = Pic(104, 76, {'1': '#98b8d0', '2': '#6088b0', '3': '#405888', '4': '#2c3868', '5': '#1c2048', 'a': '#e8e8c8', 'b': '#b0b898', 'c': '#788878',
                      'y': '#fff8c0', 'o': '#f0c048', 'm': '#c04868', 'n': '#802848', 'k': '#100c20', 'g': '#508860'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'a': 'c', 'b': '5', 'c': '5', 'y': 'o', 'o': 'n', 'm': 'n', 'g': '5'})
    if ps: p.pose(52, 72, *ps)
    b = S(t) * .9; j = S(t - 1) * .7; f = S(t - 1) * 3; r = S(t - 2) * 1.2; u = -2.5 * o; d = 15 * o + j
    # spines of the back with ragged skin between them, far ones first
    p.fill('4', P((74, 22 + b), (84, 9 + b + r, 1), (85, 17 + b), (94, 17 + b + r, 1), (91, 25 + b), (97, 29 + b + r, 1), (88, 38 + b)))
    for q in (((76, 22 + b), (84, 9.5 + b + r)), ((83, 27 + b), (93.4, 17.6 + b + r)), ((87, 33 + b), (96, 29.4 + b + r))): p.stroke('3', P(*q), 2, .8)
    k = p.fill('4', P((16, 40 + b), (4, 29 + b + r, 1), (11, 28 + b), (8, 15 + b + r, 1), (17, 18 + b), (21, 5 + b + r, 1), (27, 12 + b), (36, 2.5 + b + r, 1), (39, 10 + b), (44, 18 + b)))
    p.fill('5', P((14, 36 + b), (12, 29 + b), (18, 22 + b), (27, 15 + b), (39, 13 + b), (44, 20 + b), (24, 32 + b)), k)
    for q in (((17, 36 + b), (11, 32 + b), (4.6, 29.4 + b + r)), ((20, 28 + b), (14, 21 + b), (8.5, 15.6 + b + r)), ((28, 21 + b), (24, 13 + b), (21.3, 5.8 + b + r)), ((39, 18 + b), (37.4, 10 + b), (36, 3.3 + b + r))): p.stroke('2', P(*q), 2.6, .9)
    # far side fin
    k = p.fill('4', P((86, 48 + b), (94, 45 + f), (102, 49 + f, 1), (99, 53 + f), (101, 58 + f, 1), (96, 59 + f), (95, 64 + f, 1), (84, 58 + b)))
    for q in ((101, 49.4 + f), (100, 57.6 + f), (94.6, 63 + f)): p.stroke('5', P((86, 53 + b), q), .9, .9, k)
    # body: hump at the back left, heavy head
    B = p.fill('3', P((11, 46 + b), (13.5, 33 + b), (23, 22 + b), (37, 15.5 + b), (54, 14 + b), (70, 17 + b), (83, 26 + b), (91, 39 + b), (90, 53 + b), (82, 62 + b), (60, 67), (40, 67), (22, 62 + b), (13, 55 + b)))
    p.fill('2', P((13, 46 + b), (15, 33 + b), (24, 22.5 + b), (38, 15 + b), (54, 13 + b), (66, 16 + b), (56, 20 + b), (43, 21.5 + b), (33, 26 + b), (25, 35 + b), (22, 46 + b), (18, 52 + b)), B)
    p.fill('4', P((80, 22 + b), (94, 36 + b), (94, 58 + b), (78, 68), (56, 70), (80, 58 + b), (85, 48 + b), (83, 36 + b)), B)
    p.fill('4', P((12, 54 + b), (20, 57 + b), (30, 60 + b), (40, 68), (22, 68)), B)
    p.stroke('1', P((17, 37 + b), (21, 28.5 + b), (29, 22 + b), (38, 18 + b)), .8, .8, B, mid=2.6); p.stroke('1', P((44, 16.6 + b), (52, 15.4 + b), (59, 15.6 + b)), .7, .7, B, mid=1.8)
    # gill folds and mottled skin
    for i in range(3): p.stroke('4', P((17.5 + i * 3.4, 43 + b + i), (16.5 + i * 3.4, 49 + b + i), (19 + i * 3.4, 54.5 + b + i)), .7, .7, B, mid=1.7)
    for x, y, w in ((28, 27, 2.4), (33.5, 23, 1.8), (24.5, 33, 1.8), (46, 19.5, 2), (41, 24, 1.6)): p.fill('3', P((x - w, y + b), (x, y - w * .7 + b), (x + w, y + b), (x, y + w * .7 + b)), B)
    for x, y, w in ((76, 24, 2), (82, 32, 2.2), (86, 41, 1.8), (57, 22, 1.8), (81, 50, 2)): p.fill('4' if x < 80 else '5', P((x - w, y + b), (x, y - w * .7 + b), (x + w, y + b), (x, y + w * .7 + b)), B)
    # mouth: dark throat between the upper lip and the jaw
    U = [(24, 51 + b), (30, 45 + b + u * .5), (42, 40.5 + b + u), (57, 39 + b + u), (72, 40.5 + b + u), (83, 45 + b + u * .5), (88, 51 + b)]
    L = [(88, 52 + b), (83, 47.5 + b + d * .55), (72, 44 + b + d), (57, 43 + b + d * 1.1), (42, 44 + b + d), (30, 47.5 + b + d * .55), (24, 52 + b)]
    C = [(27, 60 + b + d * .4), (38, 68 + d * .35), (56, 71.5 + d * .24), (74, 68.5 + d * .35), (85, 61 + b + d * .4)]
    J = p.fill('b', P((*L[0], 1), *L[1:-1], (*L[-1], 1), *C))
    p.fill('a', P((25, 52 + b), (31, 48 + b + d * .55), (43, 44 + b + d), (57, 43 + b + d), (66, 44 + b + d), (56, 49 + b + d), (44, 52 + b + d * .9), (36, 59 + b + d * .6), (31, 62 + b + d * .4)), J)
    p.fill('c', P((90, 50 + b), (84, 50 + b + d * .55), (79, 57 + b + d * .6), (66, 64 + d * .4), (50, 67 + d * .3), (36, 65 + d * .35), (40, 74), (70, 76), (90, 64)), J)
    for x, y, w in ((38, 61, 2), (47, 57, 1.6), (54, 64, 2), (64, 58, 2.2), (72, 53, 1.7), (31, 56, 1.5), (76, 60, 1.6)): p.fill({'a': 'b', 'b': 'c', 'c': '4'}, P((x - w, y + d * .6), (x, y - w * .7 + d * .6), (x + w, y + d * .6), (x, y + w * .7 + d * .6)), J)
    M = p.fill('k', P((*U[0], 1), *U[1:-1], (*U[-1], 1), *L[1:-1]))
    if o > .25:
        p.fill('n', P((34, 60 + d * .3), (42, 48 + d * .55), (57, 45 + d * .5), (72, 48 + d * .55), (80, 60 + d * .3), (57, 66 + d)), M)
        p.fill('m', P((44, 56 + d * .7), (50, 48.5 + d * .65), (57, 50 + d * .65), (64, 48.5 + d * .65), (71, 56 + d * .7), (57, 62 + d)), M); p.stroke('n', P((57, 50 + d * .65), (57.4, 60 + d)), 1, 1, M)
        for i, (x, l) in enumerate(((33, 4), (39, 6), (45, 5), (52, 7), (60, 5), (67, 7), (74, 5), (80, 4))):
            y = 39 + b + u + abs(x - 57) ** 2 * .0125; p.fill('b' if x < 62 else 'c', P((x - 1.9, y, 1), (x + 1.9, y, 1), (x + .3, y + l, 1)))
    # upper lip rolls over the throat
    p.stroke('4', P(*U), 1, 1, mid=3); p.stroke('2', P(*[(x, y - 1) for x, y in U[:5]]), .8, .7, B, mid=1.6)
    # needle teeth of the underbite, uneven
    for x, l, s in ((31, 6, -1), (38, 10, -1), (45.5, 6.5, 0), (53, 11, -1), (61.5, 7, 1), (69, 10.5, 1), (76, 6, 0), (82, 7.5, 1)):
        y = 46 + b + d * (1.08 - abs(x - 57) ** 2 * .0009) + abs(x - 57) ** 2 * .0085; n = 'a' if x < 72 else 'b'
        p.fill('k', P((x - 3.7, y, 1), (x + 3.7, y, 1), (x + s * 1.5 + 1.2, y - l - .6, 1), (x + s * 1.5 - .8, y - l - 1.4, 1))); p.fill(n, P((x - 2.7, y + 1, 1), (x + 2.7, y + 1, 1), (x + s * .8 + 1.2, y - l * .55), (x + s * 1.5 + .4, y - l - .2, 1), (x + s * 1.5 - .6, y - l - .2, 1), (x + s * .8 - 1.6, y - l * .55)))
        p.stroke('c', P((x + 2, y + .6), (x + s * .8 + 1.1, y - l * .5), (x + s * 1.5 + .3, y - l * .8)), 1.2, .6, on=n)
    # lower lip rolls over the roots of the teeth, creases run round the chin
    I = [(26, 53 + b), *[(x, y + 2.6) for x, y in L[1:-1][::-1]], (87, 53 + b)]
    p.stroke('c', P(*[(x, y + 2.4) for x, y in I[1:-1]]), .8, .8, J, mid=1.8); p.stroke('b', P(*I), 1.6, 1.6, J, mid=3.2); p.stroke('a', P(*[(x, y - .8) for x, y in I[:5]]), 1, .8, J, mid=1.8)
    p.stroke('c', P((36, 58 + b + d * .6), (43, 63.4 + d * .4), (54, 65.6 + d * .3), (63, 64.6 + d * .3)), .7, .8, J, mid=1.5); p.stroke('4', P((60, 68.6 + d * .2), (70, 66.4 + d * .3), (78, 61.4 + d * .5)), .7, .7, J, mid=1.5)
    p.stroke('a', P((40, 65 + d * .3), (48, 67.6 + d * .25), (56, 68.4 + d * .2)), .7, .7, J, mid=1.2)
    for q in (((24, 50 + b), (33, 53 + b + d * .5), (29, 57 + b + d * .5), (32, 63 + b + d * .3), (24, 60 + b)), ((90, 49 + b), (82, 54 + b + d * .5), (85, 58 + b + d * .5), (80, 63 + b + d * .3), (90, 62 + b))): p.fill('3' if q[0][0] < 50 else '4', P(*q), J, on='abc')
    # eyes under heavy brows
    for x, y, w, h, s in ((40, 31, 6.4, 5.2, 1), (71.5, 30.5, 5.6, 5.2, -1)):
        y += b + u * .5; e = p.fill('5', P((x - w - 1.6, y + 1), (x, y - h - 1), (x + w + 1.6, y + 1), (x, y + h + 1.8)))
        e = p.fill('c' if stun else 'b', P((x - w, y), (x, y - h), (x + w, y), (x, y + h)))
        if not stun: p.fill('a', P((x - w, y), (x - 1, y - h), (x + w * .6, y - 1), (x - 1, y + h * .6)), e); p.rows(round(x) - 1 + (s < 0), round(y - 1), ['ckk', 'kkk', 'ckc']); p.rows(round(x) - 3, round(y) - 2, ['y'])
        else: p.stroke('4', P((x - w, y + .6), (x, y + 1.6), (x + w, y + .6)), 1.2, 1.2, e)
        p.stroke('4', P((x - s * (w + 3), y - 4), (x, y - h + .6), (x + s * (w + 3), y + (2.4 if not stun else -3))), 2, 3, mid=4.4)
        p.stroke('2' if s > 0 else '3', P((x - s * (w + 3), y - 6), (x, y - h - 1.6), (x + s * (w + 3), y - (-.2 if not stun else 5))), 1.2, 1.6, mid=2.8)
        p.stroke('1' if s > 0 or not stun else '2', P((x - w - 1, y - h - (1.6 if s > 0 else -1)), (x, y - h - 2.6), (x + 4, y - h - 1.4 - (s < 0))), .8, .7, mid=1.4)
        p.stroke('2' if s > 0 else '3', P((x - w, y + h - .5), (x, y + h + 2.4), (x + w, y + h - .5)), .8, .8)
    p.stroke('2', P((50, 34 + b + u), (55, 31 + b + u), (61, 33.6 + b + u)), .8, .8, B, mid=2); p.rows(51, round(35 + b + u), ['55....55', '.5....5.'])
    # lure on its arched stalk, lights the brow beneath
    q = S(t - 1) * 1.4; z = 5 * stun
    if not stun: p.fill({'2': '1', '3': '2', '4': '3'}, P((57, 15 + b), (66, 14 + b), (77, 19 + b), (82, 25 + b), (72, 24 + b), (66, 27 + b), (59, 22 + b)), B)
    p.stroke('4', P((54, 21 + b), (52, 13 + b), (55, 5 + b * .5), (62, 2.4 + z * .4), (67 + q, 6 + z)), 4.4, 1.6, mid=2.2); p.stroke('2', P((52.6, 20 + b), (51, 13 + b), (54.4, 5 + b * .5), (61, 2 + z * .4)), 1.6, .8)
    x, y = 68 + q, 10.5 + z
    p.fill('c' if stun else 'o', P((x - 4, y), (x, y - 4), (x + 4, y), (x, y + 4.2)))
    p.fill('b' if stun else 'y', P((x - 3, y - .4), (x - .6, y - 3), (x + 1.8, y - .4), (x - .6, y + 2)))
    for i in (-2, 0, 2): p.stroke('c' if stun else 'o', P((x + i, y + 3.4), (x + i * 1.4 - q * .5, y + 6.4)), 1, .8)
    # barnacles on the hump, weed that drifts behind them
    for x, y in ((25, 38), (30, 34.5), (21.5, 33)): p.rows(int(x) - 2, round(y + b) - 2, ['.ab.', 'abbc', 'akkc', '.cc.'])
    for x, y, l, w in ((20, 57, 11, 2.4), (24, 59, 8, 2), (84, 59, 9, 2)): p.stroke('g', P((x, y + b), (x - 1 + r, y + l * .5), (x + r * 1.6, min(y + l + b, 74))), w, 1)
    # near side fin in front of the flank
    k = p.fill('2', P((25, 55 + b), (15, 51 + f * .5), (4, 53 + f, 1), (5.5, 57 + f), (1.8, 61.5 + f, 1), (7.5, 62.6 + f), (8, 67.6 + f, 1), (15, 66 + f * .7), (24, 62 + b)))
    p.fill('3', P((25, 58 + b), (14, 61 + f * .7), (5, 64 + f), (8, 70 + f), (26, 66 + b)), k)
    for q in ((4.4, 53.4 + f), (2.4, 61 + f), (8.2, 67 + f)): p.stroke('4', P((23, 58.5 + b), q), 1.2, .8, k)
    p.stroke('1', P((22, 55 + b), (14, 52.4 + f * .5), (5, 53.6 + f)), .7, .7, k, mid=1.5)
    if eat: p.eat(eat, seed)
    return p.tidy().edge('k').out()


def b_fathom():
    g = fathom
    sheet('fathom', {'idle': (4, [g(t) for t in range(4)]), 'open': (4, [g(t, 1) for t in range(4)]), 'stun': (4, [g(0, .45, 1), g(1, .4, 1)]),
                     'hurt': (12, [g(0, .6, 1, ps=(1.02, .9, -.05)), g(1, .3, 1, ps=(.98, .97, .04))]),
                     'die': (7, [g(1, .7, 1, ps=(.99, .93, -.05)), g(2, .5, 1, ps=(1, .82, .05)), g(3, .3, 1, ps=(1, .7, .02)), g(3, .15, 1, ps=(1, .6))])}, 52, 76)


def frond(p, q, n, l, c='2', d='3', v='4', s0=1., inside=None):
    """a fern leaf along the points q: n pairs of leaflets up to l long, lit ones c, shaded ones d, rib v; the leaflets lean towards the tip"""
    k = curve(pts(P(*q)), False)
    for i in range(n):
        t = (i + .6) / n; j = min(int(t * (len(k) - 1)), len(k) - 2); (x, y), (u, w) = k[j], k[j + 1]; e = ((u - x) ** 2 + (w - y) ** 2) ** .5 or 1; a, b = (u - x) / e, (w - y) / e
        m = l * sin(pi * (.2 + .72 * t)) * s0
        for s in (1, -1):
            nx, ny = -b * s, a * s; g = c if ny < .25 and nx < .8 else d
            p.stroke(g, P((x, y), (x + nx * m * .6 + a * m * .2, y + ny * m * .6 + b * m * .2), (x + nx * m + a * m * .7, y + ny * m + b * m * .7)), 2.4, .8, inside)
    p.stroke(v, P(*q), 1.5, .8)


def curl(p, x, y, s, r=3.4, c='2', d='4'):
    """the rolled up tip of a young fern; s: the side it rolls to"""
    p.fill(c, P((x - r, y), (x, y - r), (x + r, y), (x, y + r))); p.stroke('1', P((x - r + .8, y - .6), (x - .6, y - r + .8), (x + r * .5, y - r + 1.2)), .8, .8)
    p.stroke(d, P((x + s * r * .6, y + r * .5), (x - s * r * .2, y + r * .45), (x - s * r * .4, y - r * .25), (x + s * r * .25, y - r * .3)), .9, .9)


def snaremother(t=0, o=0., tongue=0., dizzy=0, ps=None, eat=0, seed=0):
    """mother of the snare ferns: a heavy trap flower on a root stock, fern hair, two rolled fronds held out for a hug, two buds at her feet. o: how far she opens"""
    p = Pic(57, 57, {'1': '#a8d870', '2': '#58a850', '3': '#307850', '4': '#1c5048', '5': '#143038', 'a': '#f0a0a8', 'b': '#d05c80', 'c': '#98386c', 'd': '#602050',
                     'w': '#f8f0d0', 'v': '#c8a888', 'y': '#f8d850', 'm': '#f07868', 'n': '#b03c50', 'k': '#180c20'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'a': 'd', 'b': 'd', 'c': 'd', 'd': 'k', 'w': 'd', 'v': 'd', 'y': 'd', 'm': 'd', 'n': 'd'})
    if dizzy and not ps: ps = (1 + .012 * S(t - 1), 1 - .02 * abs(S(t)), .06 * S(t))  # she reels from side to side
    ps = ps or (1, 1, 0); p.pose(28, 56, ps[0] * .95, ps[1] * .965, *ps[2:])  # a little room to the edge of the frame
    b = S(t) * .6; r = S(t - 1) * .9; u = -3.4 * o; d = 6.5 * o
    # fern hair behind the head
    for q, n, l in ((((20, 24 + b), (13, 13 + b), (4, 9.5 + r)), 6, 5), (((37, 24 + b), (44, 13 + b), (53, 9.5 - r)), 6, 5), (((25, 20 + b), (21, 9 + b), (14.5, 3 + r)), 6, 4.4), (((32, 20 + b), (36, 9 + b), (42.5, 3 - r)), 6, 4.4)):
        frond(p, q, n, l, *(('2', '3', '4') if q[0][0] < 28 else ('3', '4', '5')))
    # root stock, ribbed, spreading into roots
    k = p.fill('3', P((22, 34), (22.5, 42), (18, 49), (10, 54.4, 1), (20, 53.6), (24, 56, 1), (29, 54), (35, 56, 1), (38, 53.4), (47, 54.6, 1), (39, 48), (35, 42), (35.5, 34)))
    p.fill('4', P((31, 34), (32, 43), (34, 50), (32, 58), (50, 58), (37, 44), (38, 34)), k); p.fill('4', P((20, 34), (28, 42), (38, 34)), k)
    p.stroke('2', P((25, 41), (23.4, 47), (18, 52)), 1.2, .8, k, mid=2); p.stroke('4', P((28, 41), (28, 48), (25, 54)), .8, .8, k); p.stroke('5', P((33.6, 42), (35, 48), (40, 53)), .8, .8, k)
    # broad leaves at her feet
    for s, x in ((-1, 21), (1, 36)):
        k = p.fill('2' if s < 0 else '3', P((x, 50, 1), (x + s * 7, 45.5), (x + s * 15, 47), (x + s * 19.5, 52.5, 1), (x + s * 12, 53), (x + s * 5, 54.4)))
        p.fill('3' if s < 0 else '4', P((x, 51), (x + s * 9, 49.4), (x + s * 20, 52.5), (x + s * 12, 56), (x, 56)), k); p.stroke('4' if s < 0 else '5', P((x + s * 2, 50.8), (x + s * 9, 49), (x + s * 17, 51.8)), .8, .8, k)
    # head: a heavy trap, the lower half hangs like a chin
    y0 = b; J = p.fill('b', P((12.5, 26 + y0), (13, 33 + y0 + d * .7), (19, 38.6 + y0 + d), (28, 40.4 + y0 + d), (37.5, 38.6 + y0 + d), (43.6, 33 + y0 + d * .7), (44.4, 26 + y0), (28, 24 + y0)))
    p.fill('c', P((45, 24 + y0), (39, 33 + y0 + d), (30, 37 + y0 + d), (18, 36.4 + y0 + d), (18, 44 + d), (46, 44 + d)), J)
    p.fill('d', P((46, 30 + y0), (40.5, 37 + y0 + d), (31, 39.4 + y0 + d), (31, 46 + d), (48, 46 + d)), J)
    H = p.fill('b', P((12, 28 + y0 + u * .3), (11, 21 + y0 + u), (15.5, 14 + y0 + u), (23, 11 + y0 + u), (33, 11 + y0 + u), (41, 14 + y0 + u), (45.6, 21 + y0 + u), (44.8, 28 + y0 + u * .3), (37, 30.4 + y0 + u), (28, 31.4 + y0 + u), (19, 30.4 + y0 + u)))
    p.fill('a', P((12.5, 23 + y0 + u), (16, 15.5 + y0 + u), (23, 13 + y0 + u), (29, 14 + y0 + u), (21, 18 + y0 + u), (17, 24 + y0 + u)), H)
    p.fill('c', P((40, 12 + y0 + u), (42, 20 + y0 + u), (40, 27 + y0 + u), (32, 29 + y0 + u), (36, 34 + y0 + u), (48, 32 + y0), (48, 14 + y0)), H)
    # mouth
    U = [(12.6, 25.6 + y0), (18.5, 28.6 + y0 + u), (28, 30 + y0 + u), (38, 28.6 + y0 + u), (44.4, 25.6 + y0)]; L = [(44.4, 26.6 + y0), (38, 30 + y0 + d), (28, 31.4 + y0 + d), (18.5, 30 + y0 + d), (12.6, 26.6 + y0)]
    M = p.fill('k', P((*U[0], 1), *U[1:-1], (*U[-1], 1), *L[1:-1]))
    if o > .3:
        p.fill('d', P((18, 33 + y0 + d * .5), (28, 28 + y0 + u * .2), (39, 33 + y0 + d * .5), (28, 36 + y0 + d)), M)
        p.fill('n', P((20, 34 + y0 + d * .6), (24, 30.5 + y0 + d * .4), (28, 31.6 + y0 + d * .4), (32, 30.5 + y0 + d * .4), (37, 34 + y0 + d * .6), (28, 36 + y0 + d)), M)
        p.fill('m', P((21, 33.6 + y0 + d * .6), (24.4, 31 + y0 + d * .4), (27.6, 32.4 + y0 + d * .4), (27, 36 + y0 + d)), M)
    # lips with thorns: few and broad, upper and lower ones interlock
    p.stroke('d', P(*[(x, y + .4) for x, y in L]), .9, .9, mid=1.6); p.stroke('a', P(*[(x, y + 1.8) for x, y in L[::-1]][:4]), .8, .7, J, mid=1.3)
    for x, l in ((17.5, 3.6), (23, 4.6), (33.6, 4.6), (39, 3.6)):
        y = 31.6 + y0 + d - abs(x - 28) ** 2 * (.018 + .012 * o); p.fill('w' if x < 35 else 'v', P((x - 1.9, y, 1), (x + 1.9, y, 1), (x + (28 - x) * .06, y - l, 1)))
    for x, l in ((20, 4.4), (28.2, 5), (36.6, 4.4)):
        y = 29 + y0 + u - abs(x - 28) ** 2 * .016; p.fill('w' if x < 32 else 'v', P((x - 2, y, 1), (x + 2, y, 1), (x + (28 - x) * .05, y + l, 1)))
    p.stroke('c', P(*[(x, y - .4) for x, y in U]), 1, 1, H, mid=1.8); p.stroke('a', P(*[(x, y - 2.2) for x, y in U[:4]]), .7, .7, H, mid=1.2)
    # the tongue she must not lose
    if tongue:
        w = S(t) * 2 * tongue; e = 34 + y0 + d + 13 * tongue
        k = p.fill('n', P((23.6, 31 + y0 + d * .6), (33, 31 + y0 + d * .6), (33 + w * .4, 38 + d), (34.4 + w, e - 3), (29 + w, e + 1.6), (23.4 + w, e - 3), (23.4 + w * .4, 38 + d)))
        p.fill('m', P((23.6, 31 + y0 + d * .6), (30.6, 31 + y0 + d * .6), (30.4 + w * .4, 38 + d), (31 + w, e - 3), (27.6 + w, e - .4), (23 + w, e - 3), (23 + w * .4, 38 + d)), k); p.stroke('n', P((28, 33 + d * .8), (28 + w * .5, 39 + d), (28.4 + w, e - 2.6)), .9, .9, k); p.stroke('a', P((25, 37 + d), (25 + w * .8, e - 4)), .9, .9, k)
    # eyes under slanting lids
    for x, s in ((20.4, 1), (36, -1)):
        y = 21.4 + y0 + u
        p.fill('d', P((x - 5, y - .6), (x, y - 4.2), (x + 5, y - .6), (x, y + 4)))
        k = p.fill('y', P((x - 3.8, y), (x, y - 3.2), (x + 3.8, y), (x, y + 3)))
        if dizzy: p.fill('d', P((x - 5, y + .8), (x - 5, y - 5), (x + 5, y - 5), (x + 5, y + .8)), k); p.fill('b' if s > 0 else 'c', P((x - 4.4, y + .2), (x, y - 4.2), (x + 4.4, y + .2)), H); p.rows(round(x) - 1, round(y) + 1, ['kk'])
        else:
            p.rows(round(x) - 1 + (s < 0), round(y) - 1, ['kk', 'kk', 'kk']); p.rows(round(x) - 2 + (s < 0), round(y) - 1, ['w'])
            p.stroke('d', P((x - s * 5.4, y - 2.8), (x, y - 2.6), (x + s * 5, y + .4)), 1.4, 1.8, mid=2.4); p.stroke('a' if s > 0 else 'b', P((x - s * 5.4, y - 4.6), (x, y - 4.6), (x + s * 4.8, y - 1.6)), .9, 1.1, mid=1.8)
    # freckled brow, veins that run from the crown to the lips
    for q in (((28, 13), (28.4, 18), (28, 23)), ((13.4, 21), (14, 24), (16, 26.4)), ((42.6, 20), (42.6, 23.4), (41, 26))): p.stroke('c' if q[0][0] < 40 else 'd', P(*[(x, y + y0 + u) for x, y in q]), .8, .7, H)
    # sepals: a green cap with ragged points, laid over the crown
    k = p.fill('2', P((13.6, 18.4 + y0 + u, 1), (15, 12 + y0 + u), (22, 8 + y0 + u), (28, 7 + y0 + u), (35, 8 + y0 + u), (42.4, 12 + y0 + u), (43.8, 18.4 + y0 + u, 1), (38, 14 + y0 + u), (34.4, 17 + y0 + u, 1), (31.6, 13.4 + y0 + u), (28, 18.4 + y0 + u, 1), (25, 13.4 + y0 + u), (21.4, 17 + y0 + u, 1), (18.6, 14 + y0 + u)))
    p.fill('3', P((31, 6 + y0 + u), (33, 12 + y0 + u), (46, 20 + y0 + u), (46, 8 + y0 + u)), k); p.stroke('1', P((16, 13 + y0 + u), (21, 9.8 + y0 + u), (27, 8.6 + y0 + u)), .8, .8, k, mid=1.6)
    for q in (((28, 9), (28, 16)), ((24, 10), (21.6, 15.4))): p.stroke('3', P(*[(x, y + y0 + u) for x, y in q]), .8, .8, k)
    # arms: fronds rolled at the tip, held out for a hug
    for s, x in ((-1, 23), (1, 34)):
        z = 3 * o - 5 * dizzy; w = r * s; c = ('2', '3', '4') if s < 0 else ('3', '4', '5')
        q = ((x, 43), (x + s * 9, 45.4), (x + s * 16, 41 - z * .4), (x + s * 18.4 + w * .4, 33.6 - z))
        p.stroke('5', P(*q), 3.4, 2.4); frond(p, q, 6, 3.8, *c); p.stroke(c[0], P(*q), 2.4, 1.4, mid=2); curl(p, x + s * 16.4 + w * .4, 32 - z, -s, 3.4, c[0], c[2])
    # two buds, her children
    for x, h, s in ((9.6, 48.6, 1), (47, 49, -1)):
        h += S(t + s) * .4; p.stroke('3', P((x, h + 2), (x + s * .4, 55.6)), 1.6, 1.6); p.fill('b', P((x - 3.4, h), (x, h - 3.6), (x + 3.4, h), (x, h + 2.8))); p.stroke('a', P((x - 2.4, h - .6), (x - .4, h - 2.6)), 1, 1); p.stroke('d', P((x - 2.8, h + .6), (x, h + 1.4), (x + 2.8, h + .6)), .8, .8)
        p.rows(round(x) - 2, round(h) - 1, ['y..y'])
    if eat: p.eat(eat, seed)
    return p.tidy().edge('k').out()


def b_snaremother():
    g = snaremother
    sheet('snaremother', {'idle': (4, [g(t) for t in range(4)]), 'bite': (6, [g(1, 1), g(0)]),
                          'tongue': (4, [g(t, .7, 1) for t in range(4)]), 'dizzy': (4, [g(t, .35, .8, 1) for t in range(4)]),
                          'hurt': (12, [g(0, .5, 0, 1, ps=(1.02, .92, -.05)), g(1, .25, 0, 1, ps=(.98, .97, .04))]),
                          'die': (7, [g(1, .5, .4, 1, ps=(1, .94, .06)), g(2, .3, .3, 1, ps=(.98, .82, .09)), g(3, .2, .2, 1, ps=(.96, .66, .12), eat=.25, seed=1), g(3, .1, .1, 1, ps=(1, .5, .18), eat=.6, seed=2)])}, 28, 57)


def limb(p, q, w0, w1, c, seed=0, mid=None):
    """a root as thick as an arm: c = light, middle, dark, darkest; lit from the upper left, with fibres that twist round it"""
    p.stroke(c[3], P(*[(x + .8, y + 1.2) for x, y in q]), w0 + 1.6, w1 + 1.2, mid=mid and mid + 1.6, on='12345ghijbcoe')
    k = p.stroke(c[1], P(*q), w0, w1, mid=mid)
    p.stroke(c[2], P(*[(x + w0 * .22, y + w0 * .26) for x, y in q]), w0 * .6, w1 * .6, k, mid=mid and mid * .6)
    p.stroke(c[0], P(*[(x - w0 * .22, y - w0 * .26) for x, y in q]), w0 * .24, .8, k, mid=mid and mid * .22)
    z = curve(pts(P(*q)), False); n = len(z)
    for i in range(3):
        a, b = z[int(n * (.12 + .27 * i))], z[min(n - 1, int(n * (.34 + .27 * i)))]; r = w0 * .3
        p.stroke(c[2], P((a[0] - r, a[1] - r), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), (b[0] + r, b[1] + r)), .8, .8, k)
    return k


def tuft(p, x, y, w, h, c, d, v):
    """hanging moss: a cushion with three uneven ends"""
    k = p.fill(d, P((x - w, y, 1), (x - w * .5, y - h * .35), (x + w * .3, y - h * .4), (x + w, y, 1), (x + w * .8, y + h * .6, 1), (x + w * .35, y + h * .2), (x, y + h, 1), (x - w * .4, y + h * .3), (x - w * .75, y + h * .7, 1)))
    p.fill(c, P((x - w, y + h * .2), (x - w * .5, y - h * .4), (x + w * .4, y - h * .5), (x + w * .2, y + h * .1), (x - w * .3, y + h * .12), (x - w * .8, y + h * .5)), k)
    p.stroke(v, P((x + w * .7, y), (x + w * .6, y + h * .5)), .8, .8, k)


def burdock(t=0, op=0., up=0., shut=0., calm=0, ps=None, hit=0):
    """a squat old tree grown round its own bell: bark face, moss moustache, two root arms clasped over the hollow. op: arms drawn apart, up: arms lifted to strike, hit: both hands on the ground (2 = the blow itself, clods fly)"""
    p = Pic(104, 88, {'1': '#d8a870', '2': '#a07048', '3': '#704838', '4': '#483038', '5': '#2c1c30', 'g': '#b0c058', 'h': '#688840', 'i': '#3c5840', 'b': '#fce080', 'c': '#d09030', 'e': '#804828',
                      'y': '#fff4b8', 'o': '#f08830', 'p': '#b05c88', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'g': 'i', 'h': 'i', 'i': 'k', 'b': 'e', 'c': 'e', 'e': 'k', 'p': '5', 'y': 'e', 'o': 'e'})
    ps = ps or (1, 1, 0); p.pose(52, 87, *ps)
    b = S(t) * .7; r = S(t - 1) * .9; f = b - 1.5 * up
    # crown: thick broken boughs, the right one behind and darker
    for q, w, c in ((((66, 26 + f), (74, 17 + f), (84, 13 + r), (92, 5 + r)), 8, '2345'), (((80, 15 + f), (89, 15.6 + r), (96, 12 + r)), 4, '2345'), (((73, 18 + f), (73, 11 + r), (77, 4 + r)), 4.4, '2345'),
                    (((39, 27 + f), (32, 17 + f), (22, 13.6 - r), (12, 7 - r)), 9, '1234'), (((27, 15 + f), (28.6, 9 - r), (25, 3 - r)), 4.6, '1234'), (((20, 13.6 + f), (13, 15 - r), (7, 19 - r)), 3.8, '1234')):
        limb(p, q, w, 1.6, c)
    # trunk, wide at the foot, running out into roots
    T = p.fill('3', P((36, 24 + f), (33.4, 34 + f), (29, 45 + f), (26, 58), (20, 71), (12, 77), (4.6, 78.6, 1), (13, 81), (17, 81.6), (12.6, 85.6, 1), (24, 85), (31, 82.4), (37, 85.6), (43, 86.8), (48, 85), (51, 82.6), (58, 83), (66, 86.8, 1), (73, 85.6), (77, 82), (88, 84.4), (99.4, 82.8, 1), (92, 78.6), (85, 71), (78, 58), (75, 45 + f),
                       (71, 34 + f), (69, 23 + f), (67.6, 17 + f, 1), (62.4, 18.4 + f), (59.6, 14.6 + f, 1), (55.6, 17.6 + f), (52.4, 15 + f), (50.4, 5 + f, 1), (47.6, 9 + f, 1), (45.6, 7.6 + f, 1), (43.6, 15.6 + f), (39, 19 + f, 1)))
    p.fill('4', P((60, 8 + f), (62, 30 + f), (68, 46 + f), (66, 62), (74, 76), (70, 90), (104, 90), (80, 40), (74, 8 + f)), T)
    p.fill('5', P((69, 20 + f), (70, 36 + f), (74, 50 + f), (75, 64), (84, 76), (90, 86), (104, 86), (84, 50), (76, 20)), T)
    p.fill('2', P((38, 14 + f), (36, 30 + f), (31, 46 + f), (28, 60), (21, 73), (5, 84), (5, 78), (22, 60), (28, 30)), T); p.fill('2', P((47, 10 + f), (45, 20 + f), (44, 27 + f), (50, 25 + f), (52, 17 + f)), T)
    # bark: long furrows that follow the trunk and fan out into the roots
    for q in (((41, 20), (39, 28), (36, 40)), ((56, 14), (57, 20), (55, 27)), ((63, 18), (66, 27), (69, 38))): p.stroke('4' if q[0][0] < 60 else '5', P(*[(x, y + f) for x, y in q]), .8, .8, T, mid=1.8)
    for q in (((33, 58), (30, 70), (18, 80)), ((38, 70), (35, 78), (28, 84)), ((66, 72), (70, 78), (80, 84)), ((72, 58), (76, 70), (90, 80)), ((46, 78), (46, 82), (45, 86)), ((57, 78), (60, 82), (64, 86))): p.stroke('4' if q[0][0] < 60 else '5', P(*q), .8, .8, T, mid=2)
    p.stroke('1', P((37.4, 22 + f), (34.6, 36 + f), (29.6, 50 + f)), .8, .8, T, mid=1.8); p.stroke('1', P((26, 62), (21.6, 72), (11, 81)), .8, .8, T, mid=1.6)
    # hollow with the bell he grew round
    H = p.fill('5', P((52, 51), (62, 55), (66, 65), (62, 75), (52, 79), (42, 75), (38, 65), (42, 55)), T); p.stroke('2', P((62, 76), (52, 80), (42, 76), (37.4, 65), (41, 55)), .8, .8, T, mid=1.7)
    p.fill('k', P((52, 53), (60.6, 57), (63.6, 66), (60, 74), (52, 77), (45, 74), (41.6, 66), (44, 57)), H)
    if op > .5: p.fill('o', P((52, 52.6), (61, 56.6), (64.4, 65), (61, 74), (52, 77.6), (43, 74), (39.6, 65), (43, 56.6)), H); p.fill('e', P((52, 53.6), (59, 57), (62.6, 66), (59, 74), (52, 76.6), (45, 74), (41.4, 66), (45, 57)), H)
    w = r * .8 * (op > .5); p.stroke('4', P((52, 52), (52, 58)), 2.4, 2, H)
    B = p.fill('c', P((49, 58), (52, 56.6), (55, 58), (57.6, 62), (58.4, 68), (61 + w, 73, 1), (52 + w, 74.6), (43 + w, 73, 1), (45.6, 68), (46.4, 62)))
    p.fill('e', P((55, 57), (55.6, 66), (57 + w, 76), (64, 76), (60, 57)), B); p.fill('b', P((49, 58), (47, 63), (46, 70), (49.4, 70), (50, 63), (52, 58)), B); p.stroke('e', P((44, 70.6), (52, 72), (60, 70.6)), .8, .8, B)
    if op > .5: p.stroke('y', P((48.6, 60), (47.8, 68)), 1.4, 1.4, B); p.fill('e', P((50 + w, 74), (54 + w, 74), (54.4 + w * 2, 77), (52 + w * 2, 78), (49.8 + w * 2, 77)))
    # face: sockets under one heavy brow, a broken twig for a nose, moss moustache
    for x, s in ((43.4, 1), (61, -1)):
        y = 36 + f; p.fill('5', P((x - 6, y - 2), (x, y - 5), (x + 6, y - 2), (x + 4.6, y + 3.4), (x, y + 5), (x - 4.6, y + 3.4)), T)
        if calm: p.stroke('1' if s > 0 else '2', P((x - 4, y + .6), (x, y + 2.4), (x + 4, y + .6)), 1, 1, mid=1.6)
        else:
            k = p.fill('o', P((x - 3.8, y + .6), (x, y - 2.8), (x + 3.8, y + .6), (x, y + 3.6))); p.fill('y', P((x - 2.6, y + .2), (x, y - 2), (x + 2, y), (x - .4, y + 2)), k); p.rows(round(x) - 1, round(y) - 1, ['kk', 'kk', 'kk'])
            if shut: p.fill('3' if s > 0 else '4', P((x - 5, y - 4), (x + 5, y - 4), (x + 5, y + 1.6 * shut), (x - 5, y + 1.6 * shut)), k)
        p.stroke('2' if s > 0 else '3', P((x - 5, y + 5), (x, y + 6.6), (x + 5, y + 4.6)), .8, .8, T, mid=1.4)
        a = -1.6 if calm or shut else 1.6
        p.stroke('5', P((x - s * 8, y - 4.4 - a), (x, y - 4), (x + s * 7, y - 2.6 + a)), 2, 3, T, mid=4.4); p.stroke('2' if s > 0 else '3', P((x - s * 8.4, y - 5.8 - a), (x, y - 5.6), (x + s * 7, y - 4 + a)), 2, 2.4, T, mid=3.6); p.stroke('1' if s > 0 else '2', P((x - 7, y - 6.8 - a * s), (x, y - 6.8), (x + 5, y - 5.6 + a * s * .6)), .8, .8, T, mid=1.4)
    N = p.fill('2', P((49.6, 31 + f), (54.6, 31 + f), (56, 38 + f), (58, 44 + f), (53.4, 47 + f), (47.4, 44.6 + f), (49, 38 + f))); p.fill('4', P((54, 30 + f), (54, 40 + f), (52, 48 + f), (60, 48 + f), (58, 32 + f)), N); p.stroke('1', P((50.6, 32 + f), (50, 39 + f), (49, 43.6 + f)), .8, .8, N, mid=1.6)
    for s, c in ((-1, 'ghi'), (1, 'hii')):
        k = p.fill(c[1], P((52, 46 + f, 1), (52 + s * 6, 44.6 + f), (52 + s * 13, 48 + f), (52 + s * 17, 57 + r, 1), (52 + s * 11.6, 53.6 + f), (52 + s * 10, 58.6 + r, 1), (52 + s * 6, 53 + f), (52 + s * 3, 55 + r, 1)))
        p.stroke(c[0], P((52 + s * 2, 47 + f), (52 + s * 7, 46.6 + f), (52 + s * 13, 50.6 + f)), 1, 1, k, mid=2.4)
        for u in (5, 9): p.stroke(c[2], P((52 + s * u, 48.6 + f), (52 + s * (u + 2.4), 55 + f)), .8, .8, k)
    # the root arms: clasped over the bell, drawn apart, or lifted
    for s in (1, -1):
        c = '1234' if s < 0 else '2345'; m = lambda a, d, e: a + (d - a) * op + (e - a) * up; hug = op < .4 and up < .4 and not hit
        q = [(52 + s * 21, 44 + f), (52 + s * m(37, 40, 41), m(52, 52, 38) + r * .6), (52 + s * m(34, 43, 45), m(67 if s < 0 else 66, 66, 24) + r * .4), (52 + s * m(13 if s < 0 else 15, 38, 40), m(77 if s < 0 else 65, 78, 12) + b * .4)]
        if hit: q[1:] = [(52 + s * 36, 40 + f), (52 + s * 38, 56), (52 + s * 27, 75)]
        if up: v = 1 - min(up, 1); q[1:] = [(52 + s * 38, 50 + v * 4 + f), (52 + s * (45.4 - v), 40 + v * 9 + f), (52 + s * (42 + v * 1.4), 26 + v * 13 + f)]
        if hug and s < 0: q.append((53, 78.6 + b * .2))
        limb(p, q, 10.6, 5.6, c, mid=9.4); hx, hy = q[-1]
        F = (((9, -4.6), (9.6, -.6)) if s < 0 else ((-12, -4.4), (-13.4, .2), (-11, 4.6))) if hug else ((-s * 10, 4), (-s * 5, 9), (s * 2, 10), (s * 8, 7)) if hit else ((-s * 6, 6), (0, 8), (s * 6, 6)) if up < .4 else ((-s * 7, -3), (-s * 3, -8.4), (s * 4, -7))
        for u, v in F: limb(p, ((hx, hy), (hx + u * .6, hy + v * (.5 if not hug else .9) - .6), (hx + u, hy + v)), 4.4 if hit else 3.8, 2 if hug or hit else 1.4, '1234' if hug or hit else c)
        if hit > 1:
            for u, v, z in ((17, 1, 2), (20, -7, 1.6), (13, 8, 1.6), (15.4, -14, 1.3), (-13.6, 10, 1.5)):
                x, y = hx + u * s, hy + v; p.fill('2', P((x - z, y, 1), (x, y - z, 1), (x + z, y, 1), (x, y + z, 1)))
    # moss on boughs and shoulders, burrs that never let go
    for x, y, w, h, c in ((32, 18 + f, 6, 7, 'ghi'), (15, 9.6 - r, 4.4, 6, 'ghi'), (76, 17 + f, 6, 7, 'hii'), (90, 8 + r, 3.8, 6, 'hii'), (28, 45 + f, 6.4, 7, 'ghi'), (77, 45 + f, 6, 7, 'hii')): tuft(p, x, y, w, h, *c)
    for x, y in ((24.6, 5 - r), (7.6, 18 - r), (77, 5 + r), (95, 12.6 + r)): p.fill('p', P((x - 2.6, y), (x, y - 2.6), (x + 2.6, y), (x, y + 2.6))); p.rows(round(x) - 1, round(y) - 2, ['o'])
    return p.tidy().edge('k').out()


def b_burdock():
    g = burdock
    sheet('burdock', {'idle': (4, [g(t) for t in range(4)]), 'open': (4, [g(t, 1, shut=1) for t in range(4)]), 'slam': (6, [g(0, 0, .5), g(1, 0, 1), g(1, 0, 1), g(0, hit=2, ps=(1.03, .9, 0)), g(0, hit=1, ps=(1.02, .96, 0))]),
                      'hurt': (12, [g(0, 1, .5, 1, ps=(.96, .95, -.03)), g(1, 1, 0, 1, ps=(.98, .98, .02))]),
                      'die': (7, [g(1, .7, 0, 1, ps=(1, .97, .02)), g(0, .85, 0, 1, ps=(1, .95, -.01)), g(0, 1, 0, calm=1, ps=(1, .96, 0)), g(3, 1, 0, calm=1)]), 'rest': (2, [g(t, 1, 0, calm=1) for t in range(4)])}, 52, 88)


def knot(t=0):
    """one of Burdock's knots, 16x16: a pale root drawn tight round itself, two loose ends; t: it strains"""
    p = Pic(16, 16, {'1': '#f0cc90', '2': '#c08850', '3': '#885838', '4': '#503038', 'p': '#b05c88', 'k': '#160c1a'}, {'1': '3', '2': '4', '3': '4', '4': 'k', 'p': '4'})
    if t: p.pose(8, 8, 1.06, .92, .06)
    def rope(q, w=3.6):
        p.stroke('4', P(*q), w + 1.8, w + 1.4); k = p.stroke('2', P(*q), w, w - .6); p.stroke('3', P(*[(x + .9, y + .9) for x, y in q]), 1.4, 1.2, k); p.stroke('1', P(*[(x - .8, y - .9) for x, y in q]), 1, .8, k)
    rope(((1.6, 5), (4, 7), (7, 8)), 3); rope(((14.4, 11), (12, 9.4), (9, 8)), 3)  # the ends run out along the arm
    rope(((4.2, 12), (3.4, 8), (5.4, 4.2)), 3.4); rope(((11, 12.4), (12.8, 8.6), (11.4, 4.6)), 3.4)
    rope(((5, 12.6), (8.6, 9.4), (11.2, 4)), 3.8)
    return p.tidy().edge('k').out()


def b_knot():
    sheet('knot', {'idle': (0, [knot()]), 'strain': (8, [knot(1), knot()])}, 8, 16)


DONE = {'bigmurmur': b_bigmurmur, 'fathom': b_fathom, 'snaremother': b_snaremother, 'burdock': b_burdock, 'knot': b_knot}  # finished: move a name here from DRAFT and take its sheet(...) line out of monsters.py / bosses.py
DRAFT = {}  # begun, built only when named


def build(names=None):
    for n in names or DONE: {**DRAFT, **DONE}[n]()
    save_meta()


if __name__ == '__main__':
    build(sys.argv[1:])
