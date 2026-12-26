"""Bosses drawn by hand (docs/ART.md, "the drawing standard"): one body with pose and weight, light from the upper left, every movement drawn anew."""
import re
import sys
import math
import numpy as np
from math import sin, pi
from itertools import combinations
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


def burdock(t=0, op=0., up=0., shut=0., calm=0, ps=None, hit=0, sw=0.):
    """a squat old tree grown round its own bell: bark face, moss moustache, two root arms clasped over the hollow. op: arms drawn apart, up: arms lifted to strike, hit: both hands on the ground (2 = the blow itself, clods fly), sw: the bell swings, -1 to 1"""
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
    w = r * .8 * (op > .5) * (not sw); p.stroke('4', P((52, 52), (52, 58)), 2.4, 2, H)
    def V(*q, k=1.):
        # hung at (52, 54): turned as far as it swings
        if not sw: return P(*q)
        c, s = math.cos(.36 * sw * k), math.sin(.36 * sw * k)
        return P(*[(52 + (a[0] - 52) * c + (a[1] - 54) * s, 54 + (a[1] - 54) * c - (a[0] - 52) * s, *a[2:]) for a in q])
    B = p.fill('c', V((49, 58), (52, 56.6), (55, 58), (57.6, 62), (58.4, 68), (61 + w, 73, 1), (52 + w, 74.6), (43 + w, 73, 1), (45.6, 68), (46.4, 62)))
    p.fill('e', V((55, 57), (55.6, 66), (57 + w, 76), (64, 76), (60, 57)), B); p.fill('b', V((49, 58), (47, 63), (46, 70), (49.4, 70), (50, 63), (52, 58)), B); p.stroke('e', V((44, 70.6), (52, 72), (60, 70.6)), .8, .8, B)
    if op > .5: p.stroke('y', V((48.6, 60), (47.8, 68)), 1.4, 1.4, B); p.fill('c' if sw else 'e', V((50 + w, 74), (54 + w, 74), (54.4 + w * 2, 77), (52 + w * 2, 78), (49.8 + w * 2, 77), k=1.4))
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
                      'die': (7, [g(1, .7, 0, 1, ps=(1, .97, .02)), g(0, .85, 0, 1, ps=(1, .95, -.01)), g(0, 1, 0, calm=1, ps=(1, .96, 0)), g(3, 1, 0, calm=1)]), 'rest': (2, [g(t, 1, 0, calm=1) for t in range(4)]),
                      'ring': (10, [g(i // 2, 1, 0, calm=1, sw=v) for i, v in enumerate((0, .7, 1, .7, 0, -.7, -1, -.7))])}, 52, 88)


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


def anvilhead(t=0, low=0., over=0, ps=None, eat=0, seed=0, shut=0):
    """an anvil that got up and walks: iron head with horn and heel, eyes in its waist, its foot is the jaw; a squat clay body with stone fists.
    low: head down for the charge; over: thrown back on its seat, the soft belly bare"""
    p = Pic(58, 52, {'1': '#e4f0f0', '2': '#a0b4c8', '3': '#687890', '4': '#404868', '5': '#282844', 'a': '#e8a068', 'b': '#b86840', 'c': '#803c34', 'd': '#4c2034',
                     'y': '#f8e868', 'o': '#f08030', 'w': '#f8d0a8', 'v': '#e09078', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'a': 'd', 'b': 'd', 'c': 'd', 'd': 'k', 'y': 'd', 'o': 'd', 'w': 'd', 'v': 'd'})
    st = S(t); b = abs(st) * 1.; ps = ps or (1, 1, 0); p.at(5, 5); pose = lambda x, y, *a: p.pose(x + 5, y + 5, *a)

    def foot(x, y, w=5.6):
        p.fill('d', P((x - w - 1, y + 1, 1), (x - w - .4, y - 5.4), (x - 1, y - 8.2), (x + w, y - 5.4), (x + w + 1, y + 1, 1)))
        k = p.fill('b', P((x - w, y, 1), (x - w + .6, y - 4.6), (x - 1, y - 6.6), (x + w - 1, y - 4.6), (x + w, y, 1)))
        p.fill('a', P((x - w, y - 2), (x - w + 1, y - 5), (x - 1, y - 7), (x + 1.4, y - 5.6), (x - 2.6, y - 3.6)), k); p.fill('c', P((x + 1.6, y + 1), (x + 3.4, y - 7), (x + w + 1, y - 6), (x + w + 1, y + 1)), k)
        for i in (-2, 1.8): p.stroke('d', P((x + i, y), (x + i, y - 2.4)), .8, .8, k)

    def fist(x, y, r=5.2):
        z = r + 1.2; p.fill('d', P((x - z, y - 1), (x - z * .6, y - z * .9), (x + z * .5, y - z * .9), (x + z, y - 1), (x + z * .8, y + z * .7), (x, y + z * .9), (x - z * .8, y + z * .7)))
        k = p.fill('b', P((x - r, y - 1), (x - r * .6, y - r * .9), (x + r * .5, y - r * .9), (x + r, y - 1), (x + r * .8, y + r * .7), (x, y + r * .9), (x - r * .8, y + r * .7)))
        p.fill('a', P((x - r, y), (x - r * .6, y - r), (x + r * .4, y - r), (x - r * .1, y - r * .3), (x - r * .5, y + r * .2)), k); p.fill('c', P((x + r * .5, y - r), (x + r * .5, y + r * .2), (x - r * .5, y + r * .7), (x, y + r + 1), (x + r + 1, y + r), (x + r + 1, y - r)), k)
        for i in (-.45, .05, .5): p.stroke('d', P((x + r * i, y + r * .95), (x + r * i, y + r * .2)), .8, .8, k)

    def arm(q, w0=5.4, w1=4.6):
        p.stroke('d', P(*q), w0 + 1.6, w1 + 1.4); k = p.stroke('b', P(*q), w0, w1)
        p.stroke('c', P(*[(x + 1.5, y + 1) for x, y in q]), w0 * .5, w1 * .5, k); p.stroke('a', P(*[(x - 1.2, y - 1.4) for x, y in q]), 1.6, 1.2, k)

    def head(x, y):
        """the anvil; x,y: middle of its flat face"""
        f = lambda *a: P(*[(x + q[0], y + q[1], *q[2:]) for q in a])
        w = p.fill('3', f((-9, 6, 1), (-7, 9.4), (-7.4, 14), (-13.6, 18, 1), (-13, 23.4, 1), (13, 23.4, 1), (13.6, 18, 1), (7.4, 14), (7, 9.4), (9, 6, 1)))  # waist and foot
        p.fill('4', f((3.4, 5), (3, 12), (6, 17), (6.4, 25), (16, 25), (16, 5)), w); p.fill('4', f((-10, 5), (-10, 9), (0, 10), (10, 9), (10, 5)), w)
        p.fill('2', f((-14, 17.4), (-7, 13.6), (-3, 14), (-6, 18.6), (-14, 20.4)), w); p.stroke('1', f((-12.6, 18.4), (-7.4, 15.4)), .8, .8, w)
        p.stroke('5', f((-10, 21), (-4, 20), (4, 20), (10, 21)), .9, .9, w, mid=1.5); p.stroke('2', f((-9, 22.4), (0, 21.6)), .8, .8, w)  # a mouth like a cold weld
        k = p.fill('3', f((-22.4, 1.4, 1), (-15, 0), (-10, 0), (-10, -1), (20.4, -1, 1), (20.4, 6.4, 1), (12, 7.6), (-8, 7.6), (-15, 6), (-20, 3.6)))  # face block, horn to the left, heel to the right
        p.fill('4', f((-23, 3), (-15, 4), (-8, 5.4), (12, 5.4), (21, 4), (21, 9), (-14, 9)), k); p.fill('4', f((14, -2), (14, 9), (22, 9), (22, -2)), k)
        g = p.fill('2', f((-22.4, 1.4, 1), (-15, -2), (-9.4, -3), (-7, -4.6, 1), (16.4, -4.6, 1), (20.4, -.6, 1), (-9.6, -.6, 1), (-14, .6)))
        p.fill('1', f((-20, 1), (-14, -1.6), (-8, -2.4), (-6, -4.2), (7, -4.2), (3, -2.4), (-8, -1.6), (-14, -.4)), g)
        p.stroke('2', f((-9, .6), (13, .6)), .8, .8, k); p.rows(round(x + 11), round(y - 3), ['55', '55'])  # the square hole
        for q in (((-3, 3), (-1, 5), (-1.6, 7)), ((7, 1), (9, 3.4), (8, 5))): p.stroke('5', f(*q), .8, .8, k)  # dents and cracks
        for i in (-1, 1):  # eyes deep in the waist, under the block
            ex, ey = round(x + i * 3.9), round(y + 11)
            if over: p.rows(ex - 2 + (i > 0), ey - 2, ['5555', 'y55y', '5yy5', '5yy5', 'y55y'])
            elif shut: p.rows(ex - 2, ey, ['5555', '.oo.'])
            else: p.rows(ex - 2, ey - 2, ['5555', '5yyo', 'oyyo', '.oo.'] if i < 0 else ['5555', 'oyy5', 'oyyo', '.oo.'])

    if over:
        w = st * 1.; pose(24, 43, *ps)
        arm(((13, 27), (7, 30), (5.6, 35 + w))); arm(((35, 27), (41, 30), (42.4, 35 - w)))
        pose(24, 24, ps[0], ps[1], ps[2] - .2 + .03 * w); head(24.4, 9.4)
        pose(24, 43, *ps)
        k = p.fill('b', P((10, 33), (13, 25), (24, 22.6), (35, 25), (38, 33), (35, 41), (24, 43), (13, 41))); p.fill('c', P((34, 23), (34, 33), (30, 39), (18, 41), (20, 45), (40, 45), (40, 23)), k); p.stroke('a', P((12, 32), (14.6, 27), (21, 24.6)), 1, 1, k, mid=2)
        m = p.fill('v', P((15.4, 34), (17.6, 28.4), (24, 26.6), (30.6, 28.4), (32.6, 34), (30, 39.4), (24, 41), (18, 39.4)), k)
        p.fill('w', P((16, 34), (18, 29), (24, 27.2), (28.6, 29), (28, 33.6), (23, 37.4), (18, 37.6)), m); p.stroke('c', P((23.6, 35.6), (24.8, 35)), 1, 1, m)
        fist(6, 38 + w, 4.8); fist(42, 38 - w, 4.8)
        for x, i in ((13.4, 1), (34.6, -1)):  # soles towards us
            y = 37.4 + w * i; p.fill('d', P((x - 6.2, y), (x - 4.2, y - 6.2), (x + 4.2, y - 6.2), (x + 6.2, y), (x + 4.4, y + 6), (x - 4.4, y + 6))); q = p.fill('b', P((x - 5, y), (x - 3.4, y - 5), (x + 3.4, y - 5), (x + 5, y), (x + 3.6, y + 5), (x - 3.6, y + 5))); p.fill('c', P((x + 2, y - 5), (x + 3, y), (x - 2, y + 3.6), (x - 4, y + 3), (x - 3, y + 6), (x + 6, y + 6), (x + 6, y - 5)), q); [p.stroke('d', P((x + j, y - 5), (x + j, y - 2.6)), .8, .8, q) for j in (-1.6, 1.8)]
            p.stroke('a', P((x - 4.4, y - 1), (x - 3, y - 4.2), (x + 2, y - 4.4)), 1, 1, q)
    else:
        pose(24, 43, *ps)
        l = low * 3
        k = p.fill('b', P((11, 31), (13, 25 + l), (24, 23 + l), (35, 25 + l), (37, 31), (34, 37), (24, 39), (14, 37))); p.fill('c', P((32, 22), (33, 31), (28, 36), (14, 37), (14, 42), (42, 42), (42, 22)), k); p.fill('c', P((8, 27 + l), (24, 31 + l), (40, 27 + l), (40, 20), (8, 20)), k)
        z = p.fill('v', P((19.4, 31, 1), (28.6, 31, 1), (27.4, 34.4), (24, 35.8), (20.6, 34.4)), k); p.fill('w', P((19, 30), (25.4, 30), (25, 33), (21, 34)), z)  # the soft bit just shows
        foot(17, 43 - max(0, st) * (1.6 + low * 1.4)); foot(31, 43 - max(0, -st) * (1.6 + low * 1.4)); u = st * (1 + low * 1.4)
        arm(((12.6, 26 + l), (7, 27.4 + l), (6, 32 + l * .8 - u))); arm(((35.4, 26 + l), (41, 27.4 + l), (42, 32 + l * .8 + u)))
        fist(6.2, 33.6 + l * .8 - u, 4.6); fist(41.8, 33.6 + l * .8 + u, 4.6)
        pose(24, 30, ps[0], ps[1], ps[2] + st * .025 * (1 + low) - low * .13); head(24, 6.6 + b + low * 5.4)
    if eat: p.eat(eat, seed)
    return p.tidy().edge('k').out()


def b_anvilhead():
    g = anvilhead
    sheet('anvilhead', {'idle': (6, [g(t) for t in range(4)]), 'charge': (14, [g(t, 1) for t in range(4)]), 'stun': (6, [g(t, 0, 1) for t in range(4)]),
                        'hurt': (12, [g(0, .5, shut=1, ps=(1.02, .95, -.05)), g(0, .2, shut=1, ps=(.99, .98, .04))]),
                        'die': (8, [g(0, .4, shut=1, ps=(1, .97, .08)), g(0, 0, 1), g(0, 0, 1, ps=(1, .94, 0)), g(0, 0, 1, ps=(1, .88, 0), eat=.3, seed=1), g(0, 0, 1, ps=(1, .8, 0), eat=.65, seed=2)])}, 29, 50)


def gallowind(t=0, wing=0., blow=0, down=0, shut=0, ps=None, tear=0., lost=0, slack=0., bare=0, fly=()):
    """every lost kite sewn into one: a kite for a hood with torn eye holes, wings of patched sails on snapped spars, a body of wound string, a tail of bows.
    wing: turn of the wings (radians, + = tips down); blow: 1 cheeks full, 2 mouth wide open; down: lies on the ground; tear: how deep the rags go;
    lost: how many of the six sails are gone; slack: the string runs out (0..1); bare: the hood's cloth is gone too; fly: loose sails in the air (x, y, size, colour, turn)"""
    p = Pic(124, 98, {'e': '#f0e4c0', 'f': '#c8b088', 'g': '#8c7068', 'r': '#d86858', 's': '#a83848', 't': '#682840', 'b': '#78a8b8', 'c': '#487090', 'l': '#343c68',
                      'o': '#e0a848', 'q': '#a86838', 'h': '#704030', 'd': '#2c1834', 'y': '#f8e868', 'k': '#160c1a'},
            {'e': 'h', 'f': 'h', 'g': 'd', 'r': 't', 's': 't', 't': 'd', 'b': 'l', 'c': 'l', 'l': 'd', 'o': 'h', 'q': 'h', 'h': 'd', 'd': 'k', 'y': 'd'})
    st = S(t); p.at(62, 50); ps = ps or (1, 1, 0); hy = down * 15 + st * (.4 if down else 1.2); p.pose(62, 92, *ps)
    HUE = {'e': 'efg', 'r': 'rst', 'b': 'bcl', 'o': 'oqh'}
    mix = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    def sail(root, a, b, hue, n, fold=.5):
        """one sail between two spars: lit along the upper one, in shadow above the lower one, its free edge in rags"""
        hi, md, lo = HUE[hue]; e = []
        for i, d in enumerate(((.1, .2, .06, .16), (.18, .05, .2, .1), (.06, .19, .12, .2))[n]):
            u = (i + 1) / 5; e.append((*mix(mix(a, b, u), root, d + .07 * (1 - abs(2 * u - 1)) + tear * (.55 if i % 2 else .2)), 1))
        k = p.fill(md, P((*root, 1), (*a, 1), *e, (*b, 1)))
        p.fill(hi, P((*root, 1), (*a, 1), (*mix(a, b, .34), 1), mix(root, mix(a, b, .3), .55)), k)
        p.fill(lo, P((*root, 1), mix(root, mix(a, b, .62), .5), (*mix(a, b, .8), 1), (*b, 1)), k)
        return k

    def side(s):
        w = (wing + st * .1) * 1.; cw, sw = math.cos(w), math.sin(w); rx, ry = 7, -6 + hy
        f = lambda x, y: (s * (rx + x * cw - y * sw), ry + x * sw + y * cw)
        root = f(0, 0); A, B, C, D = f(40, -20), f(42, 4), f(29, 23), f(9, 27)
        hue = 'rbe' if s < 0 else 'ber'
        gone = lambda n: ((-1, 1), (1, 3), (1, 1), (-1, 2), (1, 2), (-1, 3)).index((s, n)) < lost
        if not gone(3): sail(root, C, D, 'o' if s < 0 else 'r', 2)
        k2 = None if gone(2) else sail(root, B, C, 'e' if s < 0 else 'o', 1); k1 = None if gone(1) else sail(root, A, B, 'b' if s < 0 else 'e', 0)
        # patches with their stitches
        for k, (x, y), hu in ((k1, (25, -7), 'r' if s < 0 else 'b'), (k2, (21, 9), 'b' if s < 0 else 'r')):
            if k is None: continue
            q = p.fill(HUE[hu][1], P((*f(x - 4, y - 3.6), 1), (*f(x + 3.4, y - 4.4), 1), (*f(x + 4.4, y + 3), 1), (*f(x - 3, y + 4), 1)), k)
            p.fill(HUE[hu][0], P((*f(x - 4, y - 3.6), 1), (*f(x + 3.4, y - 4.4), 1), (*f(x - 3, y + 2), 1)), q)
            for a, b in (((-5, -1), (-3, -1)), ((0, -5), (0, -3)), ((3.4, 0), (5.4, 0)), ((1, 2.6), (1, 4.6))): p.stroke('d', P(f(x + a[0], y + a[1]), f(x + b[0], y + b[1])), .8, .8, k)
        for tip, u in ((D, 1.02), (C, 1.05), (B, 1.04), (A, 1.07)):  # spars, a little longer than the cloth
            e = mix(root, tip, u); p.stroke('d', P(root, e), 2.6, 1.8); p.stroke('q', P(root, e), 1.4, 1.); 
        z = mix(root, A, .62); p.stroke('e', P((z[0] - 1.6, z[1] - 2), (z[0] + 1.6, z[1] + 2)), 2.2, 2.2); p.stroke('g', P((z[0] - .6, z[1] - 2), (z[0] + 1, z[1] + 1.6)), .8, .8)  # broken once, bound with string

    # tail
    if down: q = ((4, 34), (14, 39), (26, 38), (34, 40.4)); bows = ((14, 38.6), (25, 38), (34, 40))
    else: q = ((0, 20), (st * 2, 27), (-st * 3 + 1, 34), (st * 3, 40)); bows = ((st * 2, 27), (-st * 2.4 + 1, 33.4), (st * 3, 39.4))
    p.stroke('g', P(*q), 1.4, 1.2)
    side(-1); side(1)
    for i, (x, y) in enumerate(bows):
        hi, md, lo = HUE['rbo'[i]]; r = 5 - i * .6
        for s in (-1, 1): k = p.fill(md, P((x, y, 1), (x + s * r, y - 2.6, 1), (x + s * r, y + 2.6, 1))); p.fill(hi if s < 0 else lo, P((x, y - 1), (x + s * r, y - 3), (x + s * r, y)), k)
        p.stroke('d', P((x, y - 1), (x, y + 1)), 1.4, 1.4)
    # body: a ball of string
    y = 14 + hy + slack * 7; z = 1 - slack * .5; w = 1 + slack * .5
    if slack: p.stroke('g', P((-16, 32), (-9, 28), (0, 31), (10, 28), (17, 33), (9, 37), (-4, 35), (-13, 38)), 1.4, 1.4)
    k = p.fill('f', P((-9 * w, y), (-6 * w, y - 8 * z), (6 * w, y - 8 * z), (9 * w, y), (6 * w, y + 7 * z), (0, y + 9 * z), (-6 * w, y + 7 * z)))
    p.fill('g', P((3, y - 9), (5, y), (-2, y + 5), (-9, y + 5), (-4, y + 11), (11, y + 9), (11, y - 9)), k)
    for a in (((-9, y + 1), (-2, y + 3), (8, y - 3)), ((-8, y + 4), (0, y + 6), (8, y + 1)), ((-3, y - 7), (-5, y), (-1, y + 8)), ((3, y - 7), (4, y + 2), (1, y + 9))): p.stroke('h', P(*a), .9, .9, k)
    p.stroke('e', P((-7, y - 1), (-1, y + 1), (5, y - 3)), .9, .9, k); p.stroke('e', P((-6, y + 4), (-4, y - 4)), .9, .9, k)
    # hood: one great kite, bent forward over the ball
    hx = st * .6; Y = lambda y: y + hy - 8 + (3 if down else 0); T, L, R, B, M = (hx, Y(-28), 1), (hx - 19, Y(-7), 1), (hx + 19, Y(-7), 1), (hx, Y(22 + (blow == 2) * 2), 1), (hx, Y(-8), 1)
    for a, b, hue, sh in () if bare else ((T, L, 'e', 0), (T, R, 'r', 1), (L, B, 'r', 1), (R, B, 'e', 1)):
        hi, md, lo = HUE[hue]; out = ((a[0] + b[0]) / 2 * (1.1 if blow else .96), (a[1] + b[1]) / 2 + (1 if b is B else 0))
        k = p.fill(hi if (a is T and not sh) else md, P(M, a, out, b))
        if a is T: p.fill(md if not sh else hi, P(a, (*mix(a, b, .5), 1), (*mix(M, b, .5), 1), (*M[:2], 1)) if sh else P((*mix(M, a, .1), 1), (*mix(M, b, 1), 1), (*mix(a, b, .8), 1), (*mix(M, a, .25), 1)), k)
        else: p.fill(lo, P((*mix(M, b, .5), 1), (*mix(a, b, .5), 1), b, (*mix(M, b, .4), 1)), k)
    p.stroke('h', P(L[:2], M[:2], R[:2]), 2.2, 2.2); p.stroke('q', P((L[0], L[1] - .6), (M[0], M[1] - .6), (R[0], R[1] - .6)), .9, .9)
    p.stroke('h', P(T[:2], B[:2]), 2.2, 2.); p.stroke('o', P((hx - .5, T[1]), (hx - .5, Y(-9))), .9, .9)
    for s in (-1, 1):  # torn eye holes and what glows in them
        x = hx + s * 8; y = Y(-1.6)
        if bare: continue
        if shut or down: p.stroke('d', P((x - 4, y + (s > 0) * 2 - 1), (x, y + 1), (x + 4, y + (s < 0) * 2 - 1)), 2.4, 2.4); continue
        k = p.fill('d', P((x - s * 5.4, y + 2.4, 1), (x + s * 5.6, y - 5, 1), (x + s * 6, y, 1), (x + s * 2.6, y + 4.6), (x - s * 3, y + 4.6)))
        p.fill('y', P((x - s * 2.6, y + 1.8), (x + s * 2.8, y - 1.6), (x + s * 3, y + 1.6), (x, y + 3.2)), k); p.stroke('d', P((x - s * .3, y - 1), (x - s * .3, y + 4)), 1., 1.)
    y = Y(9)
    if bare: pass
    elif blow == 2: k = p.fill('d', P((hx - 5.4, y + 1), (hx - 2, y - 3), (hx + 2, y - 3), (hx + 5.4, y + 1), (hx + 3, y + 6), (hx - 3, y + 6))); p.fill('t', P((hx - 3, y + 4), (hx, y + 2.4), (hx + 3, y + 4), (hx, y + 7)), k)
    elif blow: k = p.fill('d', P((hx - 2.4, y + 2), (hx, y), (hx + 2.4, y + 2), (hx, y + 4)))
    else:
        p.stroke('d', P((hx - 7, y - 1), (hx - 3, y + 2), (hx + 3, y + 2), (hx + 7, y - 1)), 1.4, 1.4)
        for i in (-5, -1.8, 1.8, 5): p.stroke('d', P((hx + i, y - 1.4), (hx + i, y + 3.6)), .9, .9)
    p.pose(62, 92)
    for x, y, r, hue, a in fly:  # small sails, free again
        c, d = math.cos(a), math.sin(a); f = lambda u, v: (x + (u * c - v * d) * r, y + (u * d + v * c) * r); hi, md, lo = HUE[hue]
        p.stroke('g', P(f(0, 1.2), f(.5, 1.8), f(-.1, 2.3)), 1., 1.)
        p.fill(hi, P((*f(0, -1), 1), (*f(-.8, -.1), 1), (*f(0, 1.3), 1))); p.fill(md, P((*f(0, -1), 1), (*f(.8, -.1), 1), (*f(0, 1.3), 1))); p.stroke('d', P(f(-.7, -.1), f(.7, -.1)), .8, .8)
    return p.tidy().edge('k').out()


def b_gallowind():
    g = gallowind
    sheet('gallowind', {'idle': (6, [g(t) for t in range(4)]), 'gust': (6, [g(0, -.3, 1), g(1, -.4, 1), g(0, .35, 2), g(1, .3, 2)]), 'stun': (6, [g(t, .42, down=1) for t in range(4)]),
                        'hurt': (12, [g(0, .15, shut=1, ps=(1.02, .97, -.05)), g(0, -.1, shut=1, ps=(.98, 1, .04))]),
                        'die': (7, [g(0, .1, shut=1, tear=.3, lost=1, fly=((-40, -34, 6, 'b', -.4),)),
                                    g(1, .3, shut=1, tear=.4, lost=2, slack=.2, ps=(1, .97, .05), fly=((-30, -42, 5, 'b', .3), (42, -18, 6, 'r', .4))),
                                    g(0, .42, down=1, tear=.4, lost=4, slack=.5, fly=((36, -34, 5.4, 'r', -.2), (46, -8, 6, 'e', .5), (-44, -12, 6, 'e', -.5))),
                                    g(0, .42, down=1, lost=6, slack=.8, fly=((38, -38, 5, 'e', .2), (-36, -30, 5.4, 'e', .3), (48, -6, 6, 'o', .5), (-46, -2, 6, 'o', -.4))),
                                    g(0, .42, down=1, lost=6, slack=1, bare=1, ps=(1, .7, .03), fly=((-22, -36, 5, 'o', -.3), (40, -30, 5.4, 'o', .2), (-9, -14, 6.4, 'e', -.4), (14, -20, 6.4, 'r', .4))),
                                    g(0, .42, down=1, lost=6, slack=1, bare=1, ps=(1.02, .42, .02), fly=((-14, -40, 5, 'e', .3), (20, -39, 5, 'r', -.3)))])}, 62, 94)


def barnking(t=0, op=.5, small=0., spit=0, lean=0., ps=None, crown=(0, 0, 0), shut=0, dead=0, look=0):
    """a heap of barnacles that sat down on a locker and stayed: one great shell with a face behind its two doors, a crowd of small shells round it, on top the ship's chandelier.
    op: how far the great doors stand open; small: the small ones (each has one eye); crown: how far the chandelier is off (x, y, turn); dead: how many small shells have shut for good"""
    p = Pic(124, 92, {'1': '#f4e8dc', '2': '#c4b0cc', '3': '#9480a8', '4': '#64547c', '5': '#3c3058', 'i': '#241430', 'p': '#e88c94', 'q': '#a44c70',
                      'y': '#f8e060', 'o': '#d89030', 'n': '#84482c', 'f': '#fffce0', 'g': '#54987c', 'h': '#2c5c60', 'k': '#160c1a'},
            {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'i': 'k', 'p': 'q', 'q': '5', 'y': 'n', 'o': 'n', 'n': 'k', 'f': 'o', 'g': 'h', 'h': 'k'})
    st = S(t); p.at(62, 82); ps = ps or (1, 1, 0); base = lambda: p.pose(62, 82, *ps); base()

    def shell(x, y, W, R, H, rot=0., o=0., eye=1, seed=0):
        """one barnacle: a cone of fluted plates with two doors in its top"""
        c, s = math.cos(rot), math.sin(rot); f = lambda *a: P(*[(x + u * c + v * s, y + u * s - v * c, *q) for u, v, *q in a]); r = R * .62
        p.fill('5', f((-W - 1.2, -1.4), (-W * .86 - 1, H * .4), (-R - 1.4, H), (0, H + r + 1), (R + 1.4, H), (W * .86 + 1, H * .4), (W + 1.2, -1.4), (0, -2.6)))
        k = p.fill('3', f((-W, -.4), (-W * .8, H * .4), (-R, H), (0, H + r), (R, H), (W * .8, H * .4), (W, -.4), (0, -1.6)))
        p.fill('2', f((-W - 1, -1), (-W, H * .5), (-R - 1, H + 2), (-R * .2, H + 2), (-W * .3, -2)), k); p.fill('4', f((R * .45, H), (W * .42, -3), (W + 2, -3), (W + 2, H * .5), (R + 2, H + 1)), k)
        p.stroke('1', f((-R * .9, H - 1), (-W * .78, H * .3)), 1.3, .8, k)
        for u in (-.42, .12, .6): p.stroke('5' if u > .5 else '4', f((R * u, H - r * .6), (W * u * 1.05, -2)), .8, 1.5 if W > 9 else 1, k)
        p.fill('1', f((-R - .3, H), (-R * .6, H + r * .85), (0, H + r + .5), (R * .6, H + r * .85), (R + .3, H), (R * .6, H - r * .85), (0, H - r - .3), (-R * .6, H - r * .85)))
        p.fill('2', f((0, H + r + 1), (R + 1, H + r), (R + 1, H - r - 1), (0, H - r - 1), (R * .5, H)), None, '1')
        a = R - 1.1; b = r - .8; m = p.fill('i', f((-a, H), (-a * .6, H + b * .85), (0, H + b), (a * .6, H + b * .85), (a, H), (a * .6, H - b * .85), (0, H - b), (-a * .6, H - b * .85)))
        if o > .3 and eye:
            q = p.fill('y', f((-a * .62, H), (0, H + b * .8), (a * .62, H), (0, H - b * .8)), m); p.stroke('k', f((look * .8, H + b * .5), (look * .8, H - b * .5)), 1.1, 1.1, q)
        if o < .95:
            z = a * o; p.fill('2', f((-a - 1, H + r, 1), (-z, H + r, 1), (-z, H - r, 1), (-a - 1, H - r, 1)), m); p.fill('4', f((a + 1, H + r, 1), (z, H + r, 1), (z, H - r, 1), (a + 1, H - r, 1)), m)
            if o < .15: p.stroke('k', f((.4, H + r), (-.3, H), (.4, H - r)), 1, 1, m)

    def feather(q, w=1.8, c='p'):
        """a barnacle's feathery leg"""
        p.stroke('q', P(*q), w + 1.2, 1.4); p.stroke(c, P(*q), w, .8)

    def lamp(x, y, rot, part):
        """the chandelier; part 0: what is behind the shell, 1: what is in front"""
        c, s = math.cos(rot), math.sin(rot); f = lambda *a: P(*[(x + u * c - v * s, y + u * s + v * c, *q) for u, v, *q in a])
        def candle(u, v, h=5.4):
            p.stroke('n', f((u, v + .6), (u, v - h)), 3.4, 3.4); p.stroke('1', f((u, v), (u, v - h)), 2, 2); p.stroke('o', f((u - 2.2, v + .4), (u + 2.2, v + .4)), 1.6, 1.6)
            if not dead or part and dead < 4: w = .5 * S(t + u); p.fill('y', f((u - 1.5, v - h - 1), (u + w, v - h - 5.4), (u + 1.5, v - h - 1), (u, v - h + .6))); p.stroke('f', f((u, v - h - .4), (u, v - h - 2.4)), 1, 1)
        if not part:
            p.stroke('n', f((-15, 0), (-10, -4), (0, -5.4), (10, -4), (15, 0)), 3, 3, mid=3); p.stroke('o', f((-15, 0), (-10, -4), (0, -5.4), (10, -4), (15, 0)), 1.4, 1.4)
            for u in (-8, 8): candle(u, -4.4)
            p.stroke('n', f((0, -4), (0, -14)), 3.6, 2.6); p.stroke('o', f((-.4, -4), (-.4, -14)), 1.6, 1.2); p.fill('n', f((-3, -16), (0, -19), (3, -16), (0, -13))); p.fill('o', f((-2, -16), (0, -18), (1.4, -16.4), (-.4, -14)))
            for i in (-1, 1): p.stroke('n', f((0, -12), (i * 8, -9), (i * 14.6, -1)), 2, 1.6)
        else:
            q = ((-15.4, -.6), (-10, 3.6), (0, 5.2), (10, 3.6), (15.4, -.6)); p.stroke('n', f(*q), 4.6, 4.6); p.stroke('o', f(*q), 3, 3); p.stroke('y', f((-14, -.4), (-9, 2.6), (0, 4.2), (5, 3.6)), 1, 1)
            for u, v in ((-15, 0), (0, 4.4), (15, 0)): candle(u, v, 6)
            for u, v in ((-11, 6), (-5, 7.6), (5, 7.6), (11, 6)): p.fill('n', f((u - 2, v - 1), (u, v + 5), (u + 2, v - 1))); p.fill('f', f((u - 1, v - .6), (u, v + 3.6), (u + 1, v - .6)))

    e = lambda i: 0 if i < dead else max(0., min(1., small + (.18 * S(t + i) if 0 < small < 1 else 0)))
    b = st * .7; X, Y, Z = crown; on = abs(X) < 9
    p.pose(62, 82, ps[0], ps[1], ps[2] + lean * .5)
    shell(-19, -27, 9, 5, 14, -.62, e(7)); shell(20, -26, 10, 5.4, 14, .66, e(4)); shell(-30, -10, 10, 5.4, 13, -.95, e(2)); shell(31, -10, 9.4, 5, 12, .98, e(6))
    if on: lamp(X, -56 + b + Y, lean * .6 + Z, 0)
    # the great shell
    f = lambda *a: P(*[(q[0], q[1] + b * (q[1] < -12), *q[2:]) for q in a])
    p.fill('5', f((-27, 0), (-24.6, -20), (-19, -44), (-11, -56), (0, -58.4), (11, -56), (19, -44), (24.6, -20), (27, 0)))
    k = p.fill('3', f((-25.6, 0), (-23.2, -20), (-17.6, -43.4), (-10, -54.6), (0, -57), (10, -54.6), (17.6, -43.4), (23.2, -20), (25.6, 0)))
    p.fill('2', f((-28, 0), (-26, -22), (-18, -46), (-9, -58), (0, -58), (-7, -48), (-14, -24), (-15, 0)), k); p.fill('4', f((8, -58), (13, -44), (13, -20), (15, 2), (30, 2), (30, -30), (20, -56)), k)
    p.stroke('1', f((-9, -54), (-15.6, -43), (-20.6, -24)), 1.4, 1, k, mid=2.2)
    for q in (((-5, -56), (-14, -40), (-17, -4)), ((5, -56), (14, -42), (16, -4)), ((13, -50), (20, -32), (22, -8)), ((-2, -20), (-3, -4)), ((7, -20), (8, -4))): p.stroke('5' if q[0][0] > 4 else '4', f(*q), .8, 1.7, k)
    for q in (((-21, -24), (-16, -22.6)), ((15, -46), (18, -44)), ((17, -22), (22, -23.4))): p.stroke('5', f(*q), 1, 1, k)
    # the doorway
    cy = -34 + b; el = lambda a, c, y=0.: P((-a, cy + y), (-a * .72, cy - c * .74 + y), (0, cy - c + y), (a * .72, cy - c * .74 + y), (a, cy + y), (a * .72, cy + c * .74 + y), (0, cy + c + y), (-a * .72, cy + c * .74 + y))
    p.fill('5', el(16.4, 13.2, .6)); r = p.fill('1', el(15.2, 12)); p.fill('2', P((3, cy - 14), (18, cy - 14), (18, cy + 14), (-6, cy + 14), (6, cy + 6)), r); m = p.fill('i', el(12.8, 9.8))
    if spit:
        p.fill('q', el(10.6, 8, 1), m); z = p.fill('p', el(9.4, 6.6, 1.6), m); p.fill('i', el(6.4, 4.4, 1.6), z)
        for i in (-1, 1): p.stroke('y', P((i * 9, cy - 7), (i * 4, cy - 5)), 1.6, 1.2, m)
    elif op > .3:
        for i in (-1, 1):
            u, v = round(i * 4.4 - 2.5), round(cy - 4)
            if shut: p.rows(u, v + 1, ['y...y', '.yyy.'] if op < .9 else ['y..y.', '.yy..', 'y..y.'])
            else: p.rows(u, v, (['oo...', 'yyyo.', 'ykky.', 'ykky.', '.yy..'] if i < 0 else ['...oo', '.oyyy', '.ykky', '.ykky', '..yy.']) if op < .9 else ['.yyy.', 'yyyyy', 'yykyy', 'yykyy', '.yyy.'])
    if op < .95 and not spit:
        z = 12.8 * op; p.fill('2', P((-15, cy - 12, 1), (-z - .6, cy - 12, 1), (-z + .8, cy, 1), (-z - .6, cy + 12, 1), (-15, cy + 12, 1)), m); p.fill('4', P((15, cy - 12, 1), (z + .6, cy - 12, 1), (z - .8, cy, 1), (z + .6, cy + 12, 1), (15, cy + 12, 1)), m)
        for i in (-1, 1): [p.stroke('4' if i < 0 else '5', P((i * u, cy - 11), (i * (u + .6), cy + 11)), .8, .8, m) for u in (z + 4, z + 8) if u < 12]
        if op >= .1: p.stroke('1', P((-z - .9, cy - 12), (-z + .3, cy), (-z - .9, cy + 12)), 1.5, 1.5, m); p.stroke('5', P((z + .9, cy - 12), (z - .3, cy), (z + .9, cy + 12)), 1.4, 1.4, m); p.stroke('3', P((z + 2.2, cy - 12), (z + 1, cy), (z + 2.2, cy + 12)), 1.2, 1.2, m)
        else: p.stroke('k', P((0, cy - 11), (.9, cy - 4), (-.6, cy + 3), (0, cy + 11)), 1.2, 1.2, m)
    if op > .3 or spit:  # his beard and moustache: the feathery legs
        w = st * 1.2; l = 1 if op < .9 and not spit else 1.35
        for i in (-1, 1):
            feather(((i * 4, cy + 7), (i * 8 * l, cy + 12 + w * i), (i * 10 * l, cy + 19), (i * 7 * l, cy + 21 + w))); feather(((i * 5, cy + 5), (i * 12 * l, cy + 7 - w), (i * 18 * l, cy + 5 + w * i), (i * 18.6 * l, cy + .6)))
        feather(((0, cy + 7), (-1 + w, cy + 14), (1.4, cy + 21), (-1.6 + w, cy + 24)), 2.2)
    if on: lamp(X, -55 + b + Y, lean * .6 + Z, 1)
    base()
    shell(-35, 0, 9, 4.8, 9, -.3, e(1)); shell(36, 0, 8.4, 4.4, 8, .3, e(8)); shell(-19, 1, 12, 6.6, 13, -.14, e(3)); shell(20, 1, 12.4, 6.8, 14, .12, e(5)); shell(1, 2, 9, 5, 7.4, 0, e(0))
    p.stroke('h', P((-29, -3), (-31, -9), (-27.6, -14)), 2.6, 1.4); p.stroke('g', P((-29, -3), (-31, -9), (-27.6, -14)), 1.4, .8)
    p.stroke('h', P((9, 0), (10.6, -5), (8, -10)), 2.4, 1.2); p.stroke('g', P((9, 0), (10.6, -5), (8, -10)), 1.2, .8)
    if not on: p.tf = None; lamp(X, Y, Z, 0); lamp(X, Y, Z, 1)
    return p.tidy().edge('k').out()


def b_barnking():
    g = barnking
    sheet('barnking', {'idle': (5, [g(t, .74, look=(0, 1, 0, -1)[t]) for t in range(4)]), 'shut': (5, [g(t, 0) for t in range(4)]),
                       'spit': (8, [g(0, .3, ps=(1.05, .92, 0)), g(1, 1, spit=1, ps=(.96, 1.05, 0))]), 'open': (6, [g(t, 1, 1, look=(0, 1, 0, -1)[t]) for t in range(4)]),
                       'slide': (8, [g(0, 1, .6, lean=.2, crown=(-2, 0, -.2)), g(2, 1, .6, lean=.13, crown=(-1, -1, -.1))]),
                       'hurt': (12, [g(0, 1, 1, shut=1, ps=(1.03, .95, -.03), crown=(1, -3, .1)), g(0, .8, shut=1, ps=(.98, 1.02, .02), crown=(-1, -1, -.08))]),
                       'die': (7, [g(0, 1, 1, shut=1, lean=.1, crown=(3, -4, .25)), g(1, .8, 1, shut=1, lean=-.08, dead=3, crown=(8, 0, .5)), g(0, .6, 1, shut=1, dead=5, lean=-.05, crown=(27, -42, 1.)),
                                   g(0, .3, 1, shut=1, dead=7, ps=(1.02, .97, 0), crown=(38, -15, 1.7)), g(0, 0, dead=9, ps=(1.03, .93, 0), crown=(33, -10, 1.2)), g(0, 0, dead=9, ps=(1.04, .87, 0), crown=(36, -10, 1.45))])}, 62, 82)



UNPOURED = {'1': '#fff4b8', '2': '#ffc850', '3': '#f08830', '4': '#c84c24', '5': '#7c2828', 'k': '#180e18', 'm': '#b49880', 'n': '#7c6458', 'o': '#4c3a40',
            'w': '#dce8ec', 'x': '#a4b4c4', 'y': '#74849c', 'z': '#4c5878', 'u': '#303450'}
SET = dict(zip('12345', 'wxyzu'))  # the same metal, gone cold


def unpoured(t=0, arms=(0., 0.), op=.5, sing=0., cool=0., crack=0, lean=0., ps=None, shut=0, glow=0, off=0, piv=0, low=0):
    """a bell cast from stolen voices, turned out of its mould too early: soft glowing metal that slumps, the broken clay still on its shoulders, small singing faces in its skirt.
    arms: 0 hanging .. 1 raised (left, right); op: the big mouth; sing: the small ones; cool: how far up the salt has set it (1: a true bell, grey and stiff); crack 0..2; glow: light in the cracks; off, piv, low: a half that tips aside (moved by off, turned about piv, sunk by low)"""
    p = Pic(124, 100, UNPOURED, {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'm': 'o', 'n': 'k', 'o': 'k', 'w': 'z', 'x': 'u', 'y': 'u', 'z': 'k', 'u': 'k'})
    st, s2 = S(t), S(t - 1); hard = cool >= 1
    if hard: st = s2 = 0
    p.at(62 + off, 88 + low); ps = ps or (1, 1, 0); p.pose(62 + off + piv, 88 + low, ps[0], ps[1], ps[2] + lean)
    b = st * 1.1
    # the mould behind: two halves of burnt clay, broken open, with an iron band
    for i, q in ((-1, ((-31, -22), (-34, -46), (-31, -66, 1), (-25, -62, 1), (-22, -74, 1), (-15, -70, 1), (-10, -30))), (1, ((32, -20), (35, -42), (33, -58, 1), (27, -55, 1), (25, -68, 1), (19, -64, 1), (10, -30)))):
        k = p.fill('n', P(*q)); p.fill('m' if i < 0 else 'o', P(*((-30, -20), (-38, -46), (-32, -70), (-27, -64), (-29, -46), (-26, -20)) if i < 0 else ((28, -18), (30, -44), (28, -62), (40, -60), (40, -20))), k)
        p.stroke('o', P((i * 36, -43), (i * 24, -40.6), (i * 10, -41)), 4.4, 4.4, k); p.stroke('n' if i > 0 else 'm', P((i * 36, -44), (i * 24, -41.6), (i * 10, -42)), 1.2, 1.2, k)
        p.stroke('o', P((i * 27, -58), (i * 29, -52), (i * 26, -47)), 1, 1, k)

    def arm(i, up):
        """a rope of thick metal with a heavy dripping hand"""
        w = st * i * 1.2 + s2 * .6
        a = (i * 17, -46 + b); e = (i * (37 + 3 * up), -42 - 14 * up + w); h = (i * (45 - 5 * up), -20 - 52 * up + w * 1.4)
        p.stroke('5', P(a, e, h), 11.4, 9.6, mid=9); p.stroke('4', P(a, e, h), 9.4, 7.6, mid=7); d = -1.2
        p.stroke('3', P((a[0] + d, a[1] - 1), (e[0] + d, e[1] - 1), (h[0] + d, h[1])), 6, 4.6, mid=4.4); p.stroke('2', P((a[0] + d - .6, a[1] - 2.4), (e[0] + d - .4, e[1] - 2.2), (h[0] + d - 1, h[1])), 2, 1.4)
        x, y = h; v = -1 if up > .6 else 1
        for u, l in ((-5, 8), (0, 10.5), (5, 8)):
            l += 0 if hard else S(t + u) * 1.1; p.stroke('5', P((x + u * .6, y), (x + u * 1.15, y + v * l)), 6, 4.2); p.stroke('3' if u < 4 else '4', P((x + u * .6, y), (x + u * 1.15, y + v * l)), 4.2, 2.4)
        g = p.fill('3', P((x - 6.4, y), (x - 4, y - 5), (x + 3, y - 5.4), (x + 6.4, y), (x + 4, y + 4.6), (x - 4, y + 4.6))); p.fill('4', P((x + 1, y + 6), (x + 3.4, y - 6), (x + 8, y - 5), (x + 8, y + 6)), g); p.stroke('2', P((x - 4, y + 1), (x - 3, y - 3), (x + 1, y - 3.6)), 1.8, 1.2, g)
    arm(-1, arms[0]); arm(1, arms[1])
    # crown: the loop a bell hangs by
    q = P((-8, -73 + b), (-7.4, -80 + b), (0, -83 + b), (7.4, -80 + b), (8, -73 + b)); p.stroke('5', q, 5.4, 5.4); p.stroke('3', q, 3.4, 3.4); p.stroke('4', P((3, -81.6 + b), (7.6, -79 + b), (8.4, -73 + b)), 2, 2.4); p.stroke('1', P((-6.8, -78 + b), (-4, -81.4 + b), (0, -82.6 + b)), 1, 1)
    # the body
    top = lambda e: [(x, y + b * (y < -20)) for x, y in ((-28 - e, -22), (-21.4 - e, -40), (-20 - e, -58), (-15 - e, -70), (-7, -76 - e), (7, -76 - e), (15 + e, -70), (20 + e, -58), (21.4 + e, -40), (28 + e, -22))]
    if hard: rim = lambda e: [(35 + e, -9), (41 + e, -4), (41 + e, 1 + e), (20, 4 + e), (-20, 4 + e), (-41 - e, 1 + e), (-41 - e, -4), (-35 - e, -9)]
    else: rim = lambda e: [(37 + e, -9), (45 + e + st, -1), (41 + e, 4 + e), (31, 2 + e), (24, 6 + e + s2 * .8), (13, 3 + e), (3, 6.4 + e - st * .8), (-8, 3 + e), (-19, 6 + e + st * .8), (-29, 2.4 + e), (-40 - e, 5 + e), (-46 - e - s2, -1), (-37 - e, -9)]
    p.fill('5', P(*top(1.2), *rim(1))); k = p.fill('3', P(*top(0), *rim(0)))
    p.fill('2', P((-50, 8), (-40, -10), (-30, -24), (-23, -44), (-22, -62), (-10, -80), (2, -80), (-9, -66), (-12, -44), (-17, -22), (-24, -6), (-26, 8)), k)
    p.fill('4', P((10, -80), (13, -62), (13.6, -42), (18, -22), (27, -6), (28, 10), (52, 10), (30, -30), (24, -62)), k); p.fill('5', P((18, -72), (18.6, -42), (25, -21), (36, -7), (38, 9), (54, 8), (32, -30), (26, -66)), k)
    p.stroke('1', P((-9, -72 + b), (-16.6, -62 + b), (-18, -44 + b), (-23, -25)), 1.6, 1, k, mid=2.4)
    if hard:
        p.stroke('5', P((-46, -8.6), (-20, -5.6), (0, -5), (20, -5.6), (46, -8.6)), 1.4, 1.4, k); p.stroke('1', P((-40, -5.6), (-20, -3), (2, -2.6)), 1.4, 1, k)
        p.stroke('5', P((-24, -67), (0, -64.6), (24, -67)), 1.2, 1.2, k); p.stroke('2', P((-15, -64.6), (0, -63), (8, -63.4)), 1, 1, k)
    else:
        for x, y, l, c in ((-31, -20, 15, '3'), (-14, -27, 13, '4'), (12, -28, 14, '5'), (34, -14, 12, '4'), (-5, -4, 7, '4'), (-40, -6, 7, '3')): p.stroke(c, P((x * .8, y), (x * .95, y + l * .5), (x, y + l + S(t + x) * 1.2)), 1.4, 3, k)
        for x in (-38, -19, 3): p.stroke('1', P((x - 3, 1.4), (x, 3), (x + 3, 1.8)), 1.2, 1, k)

    def face(x, y, i):
        """one of the voices: a round sleeping face pressed into the metal, singing"""
        o = 0 if hard else max(0, min(2, round(sing * 2 + (.9 + S(t + i)) * .7)))
        q = lambda e: P((x - 7 - e, y - 1), (x - 5 - e, y - 6.4 - e), (x, y - 8 - e), (x + 5 + e, y - 6.4 - e), (x + 7 + e, y - 1), (x + 5 + e, y + 5), (x, y + 8.4 + e), (x - 5 - e, y + 5))
        p.fill('5' if i > 1 else '4', q(1.1), k); g = p.fill('3' if i > 1 else '2', q(0), k); p.fill('4' if i > 1 else '3', P((x + 2, y + 9), (x + 4, y), (x + 2.6, y - 9), (x + 10, y - 8), (x + 10, y + 9)), g)
        p.stroke('2' if i > 1 else '1', P((x - 5, y - 2.4), (x - 3.4, y - 5.4), (x, y - 6.6)), 1.2, 1, g)
        x, y = round(x), round(y)
        p.rows(x - 5, y - 2, ['5..5..5..5', '.55....55.']); p.rows(x - 2, y + 2, [['.55.', '.55.'], ['.kk.', 'kkkk', '.kk.'], ['.kk.', 'kkkk', 'kkkk', '.55.']][o])
    face(-26, -9, 0); face(1, -7, 1); face(26, -9, 2)
    # the great face: brows that run down like wax, white-hot eyes, a mouth with strings of metal
    Y = -50 + b
    for i in (-1, 1):
        p.fill('5', P((i * 2.6, Y + 3.6, 1), (i * 13.6, Y - 5, 1), (i * 14.4, Y + 1), (i * 11, Y + 5.4), (i * 5, Y + 6)), k); e = p.fill('k', P((i * 3.6, Y + 3.4, 1), (i * 12.6, Y - 3.4, 1), (i * 13, Y + 1), (i * 10, Y + 4.4), (i * 6, Y + 5)), k)
        if shut: p.stroke('3', P((i * 4, Y + 3), (i * 12, Y + 1.4)), 1.4, 1.4, e)
        elif not hard: p.fill('2', P((i * 5.6, Y + 3.6), (i * 9.6, Y - 1.4), (i * 11, Y + 1), (i * 9, Y + 4)), e); p.rows(round(i * 8.5 - 1), round(Y + 1), ['11', '11'])
        p.stroke('2' if i < 0 else '3', P((i * 1.6, Y + 1), (i * 7, Y - 3.6), (i * 14.6, Y - 7.6)), 3.4, 2, k); p.stroke('1' if i < 0 else '2', P((i * 3, Y - .6), (i * 8, Y - 4.8), (i * 13, Y - 7.6)), 1, 1, k)
    p.stroke('4', P((0, Y + 3), (-1.4, Y + 8), (1.6, Y + 9)), 1.4, 1.6, k)
    M = Y + 17 + op * 2; h = 2 + op * 8; w = 11.4 - op * 1.4
    q = lambda e: P((-w - e, M - h * .5), (-w * .5, M - h * .72 - e), (0, M - h * .5 - e), (w * .5, M - h * .72 - e), (w + e, M - h * .5), (w * .8 + e, M + h * .5), (0, M + h + e), (-w * .8 - e, M + h * .5))
    p.fill('5', q(1.6), k); g = p.fill('k', q(0), k); p.stroke('2', P((-w * .7, M + h * .8 + 2), (0, M + h + 2.6), (w * .5, M + h * .9 + 2)), 1.5, 1.2, k)
    if not hard: p.fill('4', P((-w, M + h * .5), (0, M + h * .3), (w, M + h * .5), (0, M + h + 3)), g); p.fill('2', P((-w * .5, M + h * .8), (0, M + h * .56), (w * .5, M + h * .8), (0, M + h + 2)), g)
    if op > .3:
        for x, v in ((-6, .3), (-1.4, 1), (4.6, .6)): p.stroke('3', P((x, M - h), (x + .4, M - h + h * (.6 + v))), 2.4, 1.2, g)
        if op < .9: p.stroke('3', P((-1, M - h), (-.6, M + h + 2)), 1.6, 1.6, g)
    if cool > 0:
        import numpy as np
        yy, xx = np.mgrid[:p.h, :p.w]; line = 95 - cool * 98 + np.round(1.6 * np.sin(xx * .55) + 1.2 * np.sin(xx * 1.3 + 2)); m = yy > line
        old = p.a.copy()
        for a, z in SET.items(): p.a[m & (old == a)] = z
        if not hard: r = (yy > line) & (yy <= line + 2) & np.isin(old, list('12345')); p.a[r] = 'w'
        if hard:  # salt that stayed in the folds
            for x, y in ((-38, 1), (-33, 2), (-30, 1), (-12, 2), (9, 2), (12, 2), (31, 1), (-13, -75), (4, -77), (-24, -28), (23, -36), (-44, -26), (41, -27)): p.rows(x, y, ['.w.', 'www'])
    C = CRACK
    if crack:
        n = 6 if crack < 2 else len(C); z = P(*[(*c, 1) for c in C[:n]]); f = '1' if glow else '3'
        p.stroke('k', z, 3 if crack < 2 else 4.6, 2 if crack < 2 else 4); p.stroke(f, z, 1, .8 if crack < 2 else 1.6)
        if crack > 1:
            for q in (((-12, -62), (-18, -57), (-17, -50)), ((3, -38), (12, -34), (15, -27), (21, -24)), ((6, -20), (14, -14), (13, -6)), ((-4, -28), (-13, -24), (-16, -14))): p.stroke('k', P(*[(*c, 1) for c in q]), 2.6, 1.2); p.stroke(f, P(*[(*c, 1) for c in q[:-1]]), .9, .7)
    return p


CRACK = ((-9, -77), (-4, -69), (-12, -62), (-3, -55), (-7, -46), (3, -38), (-4, -28), (6, -20), (1, -10), (5, 5))  # the line the bell breaks along


def voice(p, x, y, s=1., i=0):
    """a freed voice: a small bright head with a tail that waves, drifting up"""
    d = 1 if i % 2 else -1
    p.stroke('3', P((x, y), (x + d * 3.6 * s, y + 7 * s), (x - d * 2 * s, y + 13 * s), (x + d * 2.4 * s, y + 19 * s)), 7 * s, 1); p.stroke('2', P((x, y), (x + d * 3 * s, y + 7 * s), (x - d * 1.6 * s, y + 13 * s)), 5 * s, 1)
    o = lambda e: P((x - 4.4 * s - e, y), (x, y - 5 * s - e), (x + 4.4 * s + e, y), (x, y + 4.6 * s + e)); p.fill('3', o(.9)); p.fill('1', o(0))
    if s > .8: p.rows(round(x) - 3, round(y) - 1, ['4.4.4.4' if s > 1.3 else '.4...4.', '...5...', '...5...'])


def unpoured_end(k):
    """0, 1: the halves part and tip aside, light between them; 2, 3: the heap of shards, the voices leave"""
    p = Pic(124, 100, UNPOURED, {'1': '3', '2': '4', '3': '5', '4': '5', '5': 'k', 'm': 'o', 'n': 'k', 'o': 'k', 'w': 'z', 'x': 'u', 'y': 'u', 'z': 'k', 'u': 'k'}); p.at(62, 88)
    if k < 2:
        import numpy as np
        a, o = ((.06, 1), (.24, 4))[k]
        for c, e in (('3', 2.4), ('2', 0), ('1', -2.6)):  # light in tongues, brightest in the middle
            if k == 0: p.fill(c, P((-6 - e, 1), (-6 - e, -40), (-13 - e, -62), (-11, -80 - e, 1), (-4, -66), (2, -75 - e, 1), (2 + e, -44), (8 + e, -22), (7 + e, 1)))
            else: p.fill(c, P((-10 - e, 1), (-9 - e, -22), (-19 - e, -46), (-20, -62 - e, 1), (-9, -44), (-1, -56 - e, 1), (6, -42), (16, -60 - e, 1), (17 + e, -42), (9 + e, -20), (11 + e, 1)))
        top = (-81.4, -75.4)[k]
        for i in (-1, 1):
            h = unpoured(0, cool=1, crack=1, lean=i * a, off=i * o, piv=i * 38, shut=1, op=.7)
            side = h.mask(P(*[(*c, 1) for c in CRACK], (5, 30, 1), (i * 90, 30, 1), (i * 90, top, 1), (-9, top, 1)))
            m = side & (h.a != ' '); m[92:] = False  # what turns under the floor is out of sight
            p.a[m] = h.a[m]; p.safe[m] = h.safe[m]
            c = m & ~np.roll(side, i, 1); p.a[c] = 'z'  # the broken edge, thick metal
            c = m & side & ~np.roll(side, 2 * i, 1); p.a[c] = 'z'
        x, y = ((-24, -1), (0, 0))[k]  # the crown loop breaks off
        q = P((38 + x, -66 + y), (34 + x, -74 + y), (41 + x, -80 + y), (49 + x, -76 + y), (48 + x, -68 + y)); p.stroke('u', q, 6, 6); p.stroke('y', q, 4, 4); p.stroke('w', P((35 + x, -73 + y), (40 + x, -78.4 + y), (45 + x, -77.6 + y)), 1.2, 1)
        for i, q in enumerate((((-3, -50), (3, -30)), ((-9, -66), (2, -50), (10, -70)))[k]): voice(p, *q, 1., i)
        return p
    # the heap: the rim lies broken, plates of the wall on it, clay behind
    p.fill('n', P((-44, 2), (-40, -14, 1), (-30, -20, 1), (-22, -12, 1), (-12, -24, 1), (-2, -16), (0, 2))); p.fill('m', P((-42, 2), (-38, -12), (-31, -18), (-32, -6), (-34, 2)))
    p.fill('o', P((8, 2), (14, -18, 1), (24, -24, 1), (30, -14, 1), (40, -16, 1), (45, 2)))

    def plate(q, l, c='x', d='z'):
        """a piece of the bell's wall: lit upper edge, dark broken side"""
        p.fill('u', P(*[(x + 1, y + 2.6, *z) for x, y, *z in q])); m = p.fill(c, P(*q)); p.stroke(d, P(*l[0]), 3.4, 2, m); p.stroke('w', P(*l[1]), 1.6, 1, m); return m
    plate(((-30, 0, 1), (-26, -16, 1), (-14, -25), (-2, -23, 1), (-5, -15, 1), (1, -10, 1), (-6, 0, 1)), (((-8, 0), (0, -10), (-4, -16)), ((-26, -13), (-15, -22), (-4, -21))))
    plate(((4, 0, 1), (1, -12, 1), (8, -17, 1), (11, -27, 1), (24, -22), (32, -8), (33, 0, 1)), (((33, 0), (29, -10), (22, -20)), ((4, -11), (11, -17), (14, -24))), 'y')
    # the crown loop has rolled aside
    q = P((38, 2), (35, -6), (41, -11), (48, -7), (47, 2)); p.stroke('u', q, 6, 6); p.stroke('y', q, 4, 4); p.stroke('w', P((36, -5), (40, -9.6), (44, -9.6)), 1.2, 1)
    # one face of the skirt, asleep and silent
    m = plate(((-19, 5, 1), (-20, -8), (-12, -14), (-2, -12), (3, -5, 1), (0, 5, 1)), (((-1, 6), (3, -4), (-2, -11)), ((-18, -6), (-12, -12), (-5, -11.6))))
    p.rows(-14, -6, ['u..u..u..u', '.uu....uu.', '..........', '..........', '....uu....'])
    # the rim in two bent pieces
    for q, l in ((((-50, 1), (-44, -5), (-30, -3), (-20, 1, 1), (-23, 6, 1), (-38, 5), (-49, 5)), ((-47, 0), (-42, -3.4), (-31, -1.4))), (((6, 6, 1), (4, 1, 1), (18, -3), (34, 0), (40, 5, 1), (24, 6)), ((8, 2), (18, -1.2), (32, 1)))):
        p.fill('u', P(*[(x, y + 1.4, *z) for x, y, *z in q])); m = p.fill('y', P(*q)); p.stroke('w', P(*l), 1.6, 1, m)
    for x, y, r in ((-55, 3, ['.x.', 'xyy', 'yzz']), (-3, 4, ['.w..', 'xxy.', 'yyzz']), (52, 4, ['xy', 'yz']), (-39, -23, ['.m', 'mn'])): p.rows(x, y, r)
    if k == 2:
        p.stroke('3', P((-1, -14), (3, -11), (2, -4)), 2, 1.4); p.stroke('1', P((-1, -14), (3, -11), (2, -5)), 1, 1)
        for i, (x, y) in enumerate(((-22, -58), (3, -44), (25, -64))): voice(p, x, y, 1.1, i)
    if k == 3:
        for i, (x, y) in enumerate(((-28, -79), (6, -68), (33, -81))): voice(p, x, y, .7, i + 1)
    return p


ECHO = {'1': '#8cd8cc', '2': '#50a0a4', '3': '#30708a', '4': '#204a68', '5': '#162c48', 'k': '#0a1222', 'w': '#f0fff4', 'x': '#b4e4d4', 'y': '#78b4b4',
        'e': '#f4ff8c', 'g': '#f8e08c', 'h': '#c8984c', 'i': '#7a5438', 'r': '#b4605c', 's': '#703a4c'}
ELINE = {'1': '4', '2': '4', '3': '5', '4': 'k', '5': 'k', 'w': '3', 'x': '3', 'y': '4', 'e': '3', 'g': 'i', 'h': 'i', 'i': 'k', 'r': 's', 's': 'k'}


def e_blade(p, x, y, a, n=23, glint=0):
    """the captain's cutlass: guard at x,y, the blade n long at the angle a (0 = right, 90 = up), bent a little"""
    a = math.radians(a); c, d = math.cos(a), -math.sin(a); q = lambda u, v: (x + c * u - d * v, y + d * u + c * v)
    x, y = x + c * 2.4, y + d * 2.4
    p.fill('y', P((*q(0, -1.6), 1), q(n * .5, -.4), (*q(n, 3.4), 1), q(n * .55, 3), (*q(0, 1.6), 1)))
    p.fill('w', P((*q(0, -1.6), 1), q(n * .5, -.4), (*q(n, 3.4), 1), q(n * .5, 1.3), (*q(0, 0), 1)))
    p.stroke('h', P(q(.3, -3.6), q(.9, 0), q(.3, 3.6)), 2); p.stroke('g', P(q(.3, -3.6), q(.7, -1)), 1.4)
    if glint:
        gx, gy = (round(v) for v in q(n * .8, 1.5)); p.rows(gx - 3, gy - 3, ['...w...', '...w...', '..www..', 'wwwwwww', '..www..', '...w...', '...w...'])


def e_arm(p, sh, el, ha, body, dark=0, fist=1):
    """sleeve from the shoulder over the elbow to the hand: a dark seam on the body, light along the upper edge, wide cuff with gold, pale hand"""
    m, l, hi = ('4', '3', '2') if dark else ('3', '2', '1')
    dx, dy = ha[0] - el[0], ha[1] - el[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n; w = (ha[0] - dx * 2.6, ha[1] - dy * 2.6); w2 = (ha[0] - dx * 6, ha[1] - dy * 6)
    p.stroke('5', P(sh, el, w), 8.5, 9.5, body)
    p.fill('y', P((ha[0] - 2.6, ha[1]), (ha[0], ha[1] - 2.6), (ha[0] + 2.6, ha[1]), (ha[0], ha[1] + 2.6))); p.fill('x', P((ha[0] - 2.4, ha[1] - .4), (ha[0] - .4, ha[1] - 2.4), (ha[0] + 1.4, ha[1] - .6), (ha[0] - .6, ha[1] + 1.2)))
    a = p.mask('0,0 0,0 0,0') | p.stroke('5' if dark else '4', P(sh, el, w), 6.6, 7)
    p.stroke(m, P((sh[0] - .7, sh[1] - .6), (el[0] - .8, el[1] - .8), (w[0] - .6, w[1] - .6)), 5.4, 5.6, a)
    p.stroke(l, P((sh[0] - 1.6, sh[1] - 1), (el[0] - 2, el[1] - 1.4), (w[0] - 1.6, w[1] - 1.4)), 2.6, 2.4, a)
    p.stroke(hi, P((sh[0] - 2.2, sh[1] + 1), (el[0] - 2.8, el[1] - 1.6)), 1, .8, a)
    c = p.stroke(m, P(w2, w), 7.6, 8.4); p.stroke(l, P((w2[0] - 1.6, w2[1] - 1), (w[0] - 1.8, w[1] - 1.2)), 3, 3, c)
    p.stroke('h', P((w2[0] - dy * 4.4, w2[1] + dx * 4.4), (w2[0] + dy * 4.4, w2[1] - dx * 4.4)), 1.3, None, c)


def e_pic(ps):
    p = Pic(108, 96, ECHO, ELINE).at(12, 12)
    return p.pose(54, 76, *ps) if ps else p


EPL = ['..gggg..', '.gggghh.', 'ggghhhhi', 'hhhhhhii', 'hihihihi', 'i.i.i.i.']
EPR = ['..gghh..', '.gghhhh.', 'gghhhhhi', 'hhhhhiii', 'ihihihii', '.i.i.i.i']


def echo_d(t=0, right=((29, 38), (24.5, 45), (27, 52)), left=((54, 38), (58.5, 45), (57, 52)), sword=-62, look=0, mouth=0, sway=0., b=None, ps=None, glint=0, front=1, eat=0, hat=(0, 0, 0), log=0):
    """the Captain's Echo from the front: old, upright, seen through; the sea stands inside his coat. right/left: shoulder, elbow, hand (his sword hand is on the right of the picture)"""
    p = e_pic(ps)
    b = S(t) * .7 if b is None else b; q = [S(t - i * .7) * 1.4 + sway for i in range(7)]; e = [S(t - 1 - i) for i in range(7)]
    if sword is not None and not front: e_blade(p, *left[2], sword, glint=glint)
    # inside of the coat: dark lining behind, then the sea with its crest
    hx = [24.4, 30, 36, 42, 48, 54, 59.6]; hem = []
    for i in range(6, -1, -1):
        hem.append((hx[i] + q[i], 64.5 + e[i] * .8 - abs(i - 3) * .5, 1))
        if i: hem.append(((hx[i] + hx[i - 1]) / 2 + q[i] * .6, 59 + i % 2 * 1.6 + e[i] * .5))
    c = p.fill('4', P((31.5, 34 + b), (37, 32 + b), (47, 32 + b), (52.5, 34 + b), (52, 41 + b), (50.5, 47 + b), (54.5, 54), (59.5 + q[6], 61), *hem, (24.5 + q[0], 61), (29.5, 54), (33.5, 47 + b), (32, 41 + b)))
    sea = p.fill('5', P((40, 45 + b), (45, 45 + b), (49.5, 53), (52 + q[5], 66), (32 + q[1], 66), (35, 53)), c)
    w = [53 + S(t - i * .9) * 1.3 for i in range(5)]
    p.fill('3', P((30, w[0] + 1), (36, w[1] - .6), (42, w[2] + .8), (48, w[3] - .6), (55, w[4] + 1), (55, 60), (47, 62 + e[3]), (41, 59.5), (30, 62)), sea)
    p.fill('2', P((30, w[0] + 1), (36, w[1] - .6), (42, w[2] + .8), (48, w[3] - .6), (55, w[4] + 1), (50, 57), (44, 56.5), (38, 58), (30, 57)), sea)
    p.thin('w', P((32, w[0] + 1), (36, w[1] - .4), (42, w[2] + 1), (48, w[3] - .4), (53, w[4] + 1)), sea)
    # the two fronts of the coat, light on the left one
    lf = p.fill('3', P((31.5, 34 + b), (37.5, 32 + b), (39, 38 + b), (40.5, 46 + b), (36.5, 53), (33.5 + q[2] * .7, 59), (32 + q[2], 66), (20, 68), (20, 58), (29, 53), (33, 47 + b), (31.5, 41 + b)), c)
    p.fill('2', P((31, 33 + b), (37, 32 + b), (37.5, 39 + b), (37.5, 47 + b), (33.5, 55), (30 + q[1], 66), (18, 66), (27, 55), (33, 47 + b)), lf)
    p.stroke('1', P((34, 49 + b), (30.5, 54.5), (27 + q[0] * .8, 60)), 2.4, 1, lf); p.stroke('1', P((33.5, 36 + b), (34.5, 43 + b)), 2.2, .8, lf)
    p.stroke('4', P((34.6, 49 + b), (31.4, 55), (29 + q[1], 63)), .8, 1.8, lf)
    rf = p.fill('3', P((52.5, 34 + b), (46.5, 32 + b), (45.5, 38 + b), (44.5, 46 + b), (48, 53), (51 + q[4] * .7, 59), (52 + q[4], 66), (64, 68), (64, 58), (55, 53), (51, 47 + b), (53, 41 + b)), c)
    p.fill('4', P((56, 34 + b), (49.5, 37 + b), (49.5, 46 + b), (53, 54), (56.5 + q[5], 66), (68, 66), (58, 52), (52, 46 + b)), rf)
    p.stroke('4', P((48, 49 + b), (50.6, 55), (52.4 + q[4], 63)), .8, 1.8, rf)
    for m, x, y in ((lf, (38.8, 40.2, 36, 32.6), 0), (rf, (45.6, 44.8, 48.5, 51.9), 4)):
        p.stroke('h' if y else 'g', P((x[0], 38 + b), (x[1], 46 + b), (x[2], 53), (x[3] + q[2 if not y else 4] * .8, 62)), 1.5, 1.2)
    # waistcoat, sash
    v = p.fill('y', P((38.6, 33 + b), (46, 33 + b), (45.2, 40 + b), (44.4, 46 + b), (40.4, 46 + b), (39.4, 40 + b))); p.fill('x', P((38, 33 + b), (42.6, 33 + b), (42, 46 + b), (40, 46 + b)), v)
    z = p.fill('s', P((33.4, 44.6 + b), (42, 46 + b), (50.8, 44.6 + b), (51, 48 + b), (42, 49.8 + b), (33, 48 + b)))
    p.fill('r', P((33, 44.4 + b), (42, 45.8 + b), (47, 45.6 + b), (46, 47.4 + b), (40, 47.8 + b), (33, 46.4 + b)), z)
    p.fill('s', P((37, 48 + b), (40, 48.6 + b), (39.6 + q[1] * .3, 56), (37.6 + q[1] * .5, 57.5, 1), (35.4 + q[1] * .4, 55))); p.stroke('r', P((38, 48.5 + b), (37.2 + q[1] * .4, 55.5)), 1.8, 1.4)
    p.rows(40, round(45 + b), ['.ggh.', 'ghhhi', 'hi.hi', 'hhhii', '.iii.'])
    # arms and shoulders
    body = p.a != ' '; up = lambda a: [(x, y + b) for x, y in a]
    e_arm(p, *up(right), body); e_arm(p, *up(left), body, 1)
    p.rows(27, round(32 + b), EPL); p.rows(50, round(32 + b), EPR)
    if sword is not None and front: e_blade(p, left[2][0], left[2][1] + b, sword, glint=glint); hx, hy = left[2][0], left[2][1] + b; p.fill('y', P((hx - 2.4, hy), (hx, hy - 2.2), (hx + 2.2, hy), (hx, hy + 2.4)))
    # head
    h = b * 1.15
    p.fill('5', P((36, 31 + h), (49, 31 + h), (48, 40 + b), (42.6, 43 + b), (37, 39 + b)), p.a != ' ')
    f = p.fill('y', P((35.6, 20 + h), (48.6, 20 + h), (48.6, 27 + h), (46.6, 32 + h), (42, 34 + h), (37.6, 32 + h), (35.6, 27 + h)))
    p.fill('x', P((34, 24 + h), (41, 24 + h), (41, 28 + h), (34, 30 + h)), f); p.fill('3', P((46.4, 20 + h), (50, 20 + h), (50, 34 + h), (46, 34 + h), (47.4, 28 + h)), f); p.fill('3', P((34, 18 + h), (50, 18 + h), (50, 21.6 + h), (42, 22.6 + h), (34, 21.6 + h)), f)
    r = round(h)
    eye = {0: ['...ww.ww...', '.wwkk.kkww.', '.4eek.eek4.', '..444.444..'], 1: ['...ww.ww...', '.wwyy.yyww.', '.4444.4444.', '...........'], 2: ['..www.www..', '.wkkk.kkkw.', '.4kee.kee4.', '..4ee.4ee..']}[look]
    p.rows(37, 21 + r, eye); p.rows(41, 24 + r, ['.x.', 'xx3', 'xy3'])
    bd = p.fill('y', P((35.2, 26 + h), (37.6, 29.5 + h), (42.2, 29 + h), (46.8, 29.5 + h), (49, 26 + h), (49.6, 32 + h), (47.4 + q[4] * .2, 37 + b), (45.6 + q[3] * .4, 38 + b, 1), (44.6, 37 + b), (42.6 + q[3] * .5, 42.5 + b, 1), (40, 37.6 + b), (38 + q[2] * .4, 39 + b, 1), (35.6, 34 + h)))
    p.fill('x', P((34, 25 + h), (37.6, 29 + h), (42.4, 28.8 + h), (47, 29.4 + h), (47, 34 + h), (43.6, 36 + b), (42.6 + q[3] * .5, 42 + b), (39, 38 + b), (34, 36 + h)), bd)
    p.fill('w', P((34, 25 + h), (37.8, 30 + h), (42, 29 + h), (41, 33 + h), (40.6, 37 + b), (37, 37 + b), (34, 33 + h)), bd)
    p.stroke('y', P((38.4, 32.4 + h), (39.4, 37 + b)), 1, .6, bd); p.stroke('4', P((44.6, 33 + h), (44, 38 + b)), 1, .6, bd)
    p.stroke('w', P((42, 29.6 + h), (39, 30 + h), (36.6, 32 + h)), 2.4, 1); p.stroke('w', P((42.6, 29.6 + h), (45.4, 30 + h), (47.6, 31.6 + h)), 2, .8)
    if mouth: p.rows(41, 31 + r, ['kkk', '.k.'] if mouth == 1 else ['kkk', 'k5k', '.k.'])
    if 1:
        e_hat(p, h, *hat)
        p.rows(39 + round(hat[0]), 12 + r + round(hat[1]), ['.wxx.', 'wrrsy', 'xrgsy', 'xrssy', '.yyy.'])
    if log: e_log(p, 42, round(49 + b))
    if eat: p.eat(eat, t)
    e_drips(p, t, q)
    return p


def echo_u(t=0, right=((54.5, 38), (59, 45), (57, 52)), left=((29.5, 38), (25, 45), (27, 52)), sword=-118, sway=0., b=None, ps=None, glint=0, front=1):
    """the Captain's Echo from behind: half belt with two buttons, the vent of the coat open on the sea, white hair tied with a red ribbon; the sword is on the left of the picture"""
    p = e_pic(ps); b = S(t) * .7 if b is None else b; q = [S(t - i * .7) * 1.4 + sway for i in range(7)]; e = [S(t - 1 - i) for i in range(7)]; up = lambda a: [(x, y + b) for x, y in a]
    if sword is not None and not front: e_blade(p, left[2][0], left[2][1] + b, sword, glint=glint)
    hx = [24.4, 30, 36, 42, 48, 54, 59.6]; hem = []
    for i in range(6, -1, -1):
        hem.append((hx[i] + q[i], 64.5 + e[i] * .8 - abs(i - 3) * .5, 1))
        if i: hem.append(((hx[i] + hx[i - 1]) / 2 + q[i] * .6, 59 + i % 2 * 1.6 + e[i] * .5))
    c = p.fill('3', P((31.5, 34 + b), (37, 32 + b), (47, 32 + b), (52.5, 34 + b), (52, 41 + b), (50.5, 47 + b), (54.5, 54), (59.5 + q[6], 61), *hem, (24.5 + q[0], 61), (29.5, 54), (33.5, 47 + b), (32, 41 + b)))
    p.fill('2', P((30, 32 + b), (40, 32 + b), (39, 40 + b), (37, 47 + b), (34, 55), (31 + q[1], 67), (18, 67), (27, 55), (33, 47 + b), (30, 40 + b)), c)
    p.fill('4', P((49, 32 + b), (58, 32 + b), (54, 46 + b), (60, 56), (68, 67), (53 + q[5], 67), (50.4, 55), (47.6, 47 + b), (48.6, 40 + b)), c)
    p.stroke('1', P((34.4, 49 + b), (30.5, 55), (27 + q[0] * .8, 61)), 2.4, 1, c); p.stroke('1', P((34, 37 + b), (34.6, 43 + b)), 2.2, .8, c)
    p.stroke('4', P((37, 49 + b), (34.6, 55), (32.6 + q[1], 63)), .8, 2, c); p.stroke('5', P((49, 49 + b), (51.4, 55), (53.4 + q[5], 63)), .8, 1.8, c)
    p.stroke('4', P((42.6, 35 + b), (42.2, 45 + b)), 1, 1, c)
    # the vent: the same sea
    sea = p.fill('5', P((42, 49 + b), (44.4 + q[3] * .4, 55), (47.4 + q[4], 67), (37 + q[2], 67), (39.8 + q[3] * .4, 55)), c)
    p.fill('3', P((34, 56.4 + e[1] * .8), (42, 55 + e[2] * .8), (50, 56.4 + e[3] * .8), (50, 61.5), (42, 60), (34, 61.5)), sea); p.thin('w', P((34, 56.4 + e[1] * .8), (42, 55.4 + e[2] * .8), (50, 56.4 + e[3] * .8)), sea)
    p.stroke('g', P((41.4, 49 + b), (39.4 + q[3] * .4, 55), (36.4 + q[2], 64)), 1.4, 1.1, c); p.stroke('h', P((42.8, 49 + b), (44.8 + q[3] * .4, 55), (47.8 + q[4], 64)), 1.4, 1.1, c)
    # sash
    z = p.fill('s', P((33.4, 44.6 + b), (42, 46 + b), (50.8, 44.6 + b), (51, 48 + b), (42, 49.8 + b), (33, 48 + b))); p.fill('r', P((33, 44.4 + b), (42, 45.8 + b), (47, 45.6 + b), (46, 47.4 + b), (40, 47.8 + b), (33, 46.4 + b)), z)
    r = round(b); p.rows(37, 46 + r, ['gh', 'hi']); p.rows(46, 46 + r, ['hh', 'hi'])
    body = p.a != ' '
    e_arm(p, *up(right), body, 1); e_arm(p, *up(left), body)
    p.rows(27, round(32 + b), EPL); p.rows(50, round(32 + b), EPR)
    if sword is not None and front: x, y = left[2][0], left[2][1] + b; e_blade(p, x, y, sword, glint=glint); p.fill('x', P((x - 2.4, y), (x, y - 2.2), (x + 2.2, y), (x, y + 2.4)))
    # high collar, hair and hat
    h = b * 1.15; r = round(h)
    k = p.fill('4', P((35.6, 28 + h), (49, 28 + h), (49.4, 35 + b), (42, 37 + b), (35, 35 + b))); p.fill('3', P((34, 28 + h), (41, 28 + h), (40, 37 + b), (34, 36 + b)), k); p.thin('h', P((35.6, 34 + b), (42, 36 + b), (49, 34 + b)), k)
    f = p.fill('x', P((35.4, 18 + h), (48.8, 18 + h), (49.2, 26 + h), (47.6, 31 + h), (42.4, 32.4 + h), (37, 31 + h), (35, 26 + h)))
    p.fill('w', P((34, 18 + h), (41, 18 + h), (40, 26 + h), (41, 31 + h), (34, 31 + h)), f); p.fill('y', P((46, 18 + h), (52, 18 + h), (52, 32 + h), (43, 33 + h), (46, 27 + h)), f)
    p.stroke('y', P((38, 24 + h), (40.6, 30.4 + h)), 1, .7, f); p.stroke('4', P((46.4, 24 + h), (44, 30.4 + h)), 1, .7, f); p.fill('3', P((34, 17 + h), (50, 17 + h), (50, 23.4 + h), (42, 24.4 + h), (34, 23.4 + h)), f)
    p.fill('x', P((40.4, 32 + h), (44.6, 32 + h), (45.4 + q[2] * .3, 38 + b), (42.4 + q[2] * .6, 43.6 + b, 1), (39.8 + q[2] * .3, 38 + b))); p.stroke('w', P((41.2, 33 + h), (41.4 + q[2] * .4, 39.6 + b)), 1.8, .8); p.stroke('y', P((44.4, 33 + h), (44.2 + q[2] * .4, 39.6 + b)), 1.4, .8)
    p.rows(39, 31 + r, ['.rrrss.', 'rr.r.ss', 'r..s..s'])
    e_hat(p, h)
    e_drips(p, t, q)
    return p


def e_hat(p, h, dx=0, dy=0, tilt=0):
    """the two-pointed hat across the head, gold along its edge; dx, dy, tilt = slipped"""
    P_ = lambda *a: P(*[(x + dx, y + dy + (x - 42) * tilt, *c) for x, y, *c in a])
    a = p.fill('4', P_((25.4, 24.4 + h, 1), (27.4, 18 + h), (33, 12.4 + h), (42, 9 + h), (51, 12.4 + h), (56.6, 18 + h), (58.6, 24.4 + h, 1), (51, 22.6 + h), (42, 20.8 + h), (33, 22.6 + h)))
    p.fill('3', P_((25, 24 + h), (27, 17 + h), (34, 11 + h), (42, 8 + h), (45, 11 + h), (38, 14.6 + h), (32.6, 18.4 + h), (30, 23 + h)), a); p.stroke('2', P_((29, 18.6 + h), (33.6, 14.2 + h), (39.6, 11.6 + h)), 1.8, .8, a)
    p.fill('5', P_((60, 26 + h), (51, 23 + h), (42, 21.4 + h), (36, 22.4 + h), (43, 19 + h), (50, 18 + h), (52.6, 13 + h), (59, 17 + h)), a)
    p.stroke('g', P_((26.4, 23 + h), (28.4, 17.8 + h), (33.6, 12.8 + h), (42, 9.8 + h)), 1.6, 1.6); p.stroke('h', P_((42, 9.8 + h), (50.4, 12.8 + h), (55.6, 17.8 + h), (57.6, 23 + h)), 1.6, 1.6)


def e_drips(p, t, q):
    """what drips out of the coat"""
    for i, (x, y) in enumerate(((31, 66), (45, 67), (55, 65.5))):
        if (t + i) % 4 < 3: p.rows(round(x + q[i + 1]), round(y + (t + i) % 4 * 1.4), ['1', '2'] if i < 2 else ['2'])


def echo_r(t=0, near=((41, 38), (38, 45.5), (43, 51)), far=((49, 38), (55, 43), (59, 48)), sword=-40, look=0, mouth=0, sway=0., b=None, ps=None, glint=0, front=0):
    """the Captain's Echo from the side, to the right: coat tails trail behind, the beard goes before him; near = the free arm, far = the sword arm"""
    p = e_pic(ps); b = S(t) * .7 if b is None else b; q = [S(t - i * .7) * 1.4 + sway * (1.5 - i * .25) for i in range(6)]; e = [S(t - 1 - i) for i in range(6)]; up = lambda a: [(x, y + b) for x, y in a]
    x, y = far[2][0], far[2][1] + b
    e_arm(p, *up(far), p.a != ' ', 1)
    if sword is not None: e_blade(p, x, y, sword, glint=glint); p.fill('y', P((x - 2.4, y), (x, y - 2.2), (x + 2.2, y), (x, y + 2.4)))
    p.rows(47, round(32.6 + b), ['.ghh.', 'hhhii', 'hihii', 'i.i.i'])
    hx = [23, 29.5, 36, 42.4, 48.4, 53]; hem = []
    for i in range(5, -1, -1):
        hem.append((hx[i] + q[i], 64.5 + e[i] * .8 - abs(i - 3) * .5, 1))
        if i: hem.append(((hx[i] + hx[i - 1]) / 2 + q[i] * .6, 59 + i % 2 * 1.6 + e[i] * .5))
    c = p.fill('3', P((35, 35 + b), (39, 32 + b), (47, 32 + b), (50.5, 35 + b), (51.4, 41 + b), (49.6, 47 + b), (51.6, 54), (53 + q[5] * .7, 61), *hem, (25 + q[0], 60), (30.5, 53), (35, 46 + b), (34, 41 + b)))
    p.fill('2', P((33, 33 + b), (40, 32 + b), (38.6, 40 + b), (39, 47 + b), (35, 54), (32 + q[1], 67), (16, 67), (28, 53), (35, 46 + b), (32, 40 + b)), c)
    p.stroke('1', P((35.4, 48 + b), (31, 54), (26.6 + q[0] * .8, 60.6)), 2.4, 1, c); p.stroke('4', P((38, 49 + b), (35, 55), (32.6 + q[1], 63)), .8, 2, c); p.stroke('4', P((42, 49 + b), (40.6, 55), (39.6 + q[2], 63)), .8, 2, c)
    # waistcoat and the sea at the open front
    v = p.fill('y', P((47.4, 32 + b), (53, 34 + b), (53, 46 + b), (47.6, 46 + b), (48.4, 40 + b)), c); p.stroke('h', P((47.2, 33 + b), (48.2, 40 + b), (47.2, 46 + b)), 1.4, 1.2, c)
    sea = p.fill('5', P((47.4, 48 + b), (56, 48 + b), (60, 67), (45 + q[4], 67), (45.6, 57)), c)
    p.fill('2', P((42, 54.6 + e[2]), (49, 53 + e[3]), (58, 54 + e[4]), (58, 57.6), (50, 57), (42, 58.6)), sea); p.fill('3', P((42, 58.6), (50, 57), (58, 57.6), (58, 61), (50, 62), (42, 61)), sea); p.thin('w', P((42, 54.6 + e[2]), (49, 53.4 + e[3]), (58, 54.4 + e[4])), sea)
    p.stroke('g', P((47, 48 + b), (45.4, 56), (44.8 + q[4], 64)), 1.5, 1.2, c)
    z = p.fill('s', P((34.6, 44.4 + b), (42, 46 + b), (50.4, 45 + b), (50.6, 48.4 + b), (42, 49.8 + b), (34, 47.6 + b))); p.fill('r', P((34, 44 + b), (42, 45.8 + b), (47, 45.6 + b), (46, 47.4 + b), (40, 47.8 + b), (34, 46 + b)), z)
    p.rows(47, round(45 + b), ['ggh', 'ghh', 'hhi', 'ii.'])
    # head
    h = b * 1.15; r = round(h)
    k = p.fill('4', P((37, 29 + h), (47, 30 + h), (48.6, 35 + b), (43, 37 + b), (36.6, 35 + b))); p.thin('h', P((37, 34 + b), (43, 36 + b), (48.6, 34 + b)), k)
    f = p.fill('y', P((37, 18 + h), (50.4, 18 + h), (50.6, 23 + h), (53, 26.4 + h), (50.8, 27.4 + h), (50, 32 + h), (44, 33 + h), (38, 31 + h)))
    p.fill('3', P((36, 18 + h), (52, 18 + h), (52, 21.6 + h), (36, 22 + h)), f); p.fill('x', P((49.8, 23 + h), (53.6, 26.6 + h), (47, 28 + h), (45, 24.6 + h)), f)
    ha = p.fill('x', P((35, 20 + h), (41, 20 + h), (42, 26 + h), (39.6, 31 + h), (36, 31.6 + h), (34, 27 + h))); p.fill('w', P((34, 20 + h), (38, 20 + h), (38, 26 + h), (36.4, 30 + h), (33, 28 + h)), ha); p.stroke('y', P((40.6, 22 + h), (40, 27 + h), (38, 30.6 + h)), 1.2, .8, ha)
    p.fill('x', P((37, 30.6 + h), (34, 31 + h), (31.4 + q[1] * .3, 36 + b), (31 + q[1] * .5, 40.6 + b, 1), (35, 38 + b), (37.4, 33.6 + h))); p.stroke('w', P((35, 32 + h), (32.6 + q[1] * .3, 37 + b)), 1.6, .8); p.rows(34, 30 + r, ['.rr', 'rss'])
    eye = {0: ['wwk', 'eek', '44.'], 1: ['ww.', '444', '...'], 2: ['wwk', 'kee', '4ee']}[look]
    p.rows(47, 22 + r, ['.ww'] if look != 2 else ['www']); p.rows(47, 23 + r, eye); p.rows(43, 25 + r, ['y4', '4y'])
    bd = p.fill('y', P((41, 26 + h), (44.6, 29.4 + h), (50.4, 28 + h), (53.6, 30 + h), (54, 34 + h), (52.6 + q[5] * .4, 37.6 + b), (53.4 + q[5] * .5, 42 + b, 1), (49.6, 38.4 + b), (47.4 + q[4] * .4, 40 + b, 1), (44, 36 + b), (41.4, 32 + h)))
    p.fill('x', P((44.6, 29.4 + h), (50.6, 27.6 + h), (54, 30 + h), (54, 36 + b), (54 + q[5] * .5, 42 + b), (49, 37 + b), (46, 35 + b)), bd); p.fill('w', P((47, 29 + h), (51, 27.6 + h), (55, 30 + h), (53.4, 34 + h), (52.4, 38 + b), (49.6, 35 + b)), bd)
    p.stroke('4', P((46.4, 31.6 + h), (48.6, 37 + b)), 1, .7, bd); p.stroke('w', P((52.6, 28.6 + h), (49, 28.8 + h), (46.4, 31 + h)), 2.2, 1)
    if mouth: p.rows(50, 30 + r, ['kkk', '.kk'] if mouth == 1 else ['kkk', '5kk', '.kk'])
    # the hat, seen from its narrow side
    a = p.fill('4', P((31.6, 23.8 + h, 1), (33, 17 + h), (37, 11.6 + h), (43.4, 8.8 + h), (50, 11.4 + h), (54.6, 16.8 + h), (57, 22.4 + h, 1), (50, 21.6 + h), (43, 20.4 + h), (37, 22 + h)))
    p.fill('3', P((31, 24 + h), (32.6, 16 + h), (37, 10 + h), (43, 8 + h), (46, 10.6 + h), (40.6, 14 + h), (37, 18 + h), (35, 23 + h)), a); p.stroke('2', P((34.6, 18.4 + h), (37.6, 14 + h), (41.8, 11.4 + h)), 1.8, .8, a)
    p.fill('5', P((58, 24 + h), (50, 22 + h), (43, 21 + h), (39, 21.6 + h), (45, 18.6 + h), (50.4, 17.6 + h), (52, 13 + h), (57, 16 + h)), a)
    p.stroke('g', P((32.4, 22.6 + h), (34, 17 + h), (37.8, 12.2 + h), (43.4, 9.6 + h)), 1.6, 1.6); p.stroke('h', P((43.4, 9.6 + h), (49.4, 12 + h), (53.8, 17 + h), (56, 21.4 + h)), 1.6, 1.6)
    p.rows(47, 12 + r, ['wxx.', 'wrsy', 'xgsy', 'xsy.'])
    body = p.a != ' '; e_arm(p, *up(near), body); p.rows(37, round(32 + b), EPL)
    e_drips(p, t, q)
    return p


def e_log(p, x, y):
    """the log of the Ismere, held out in both hands"""
    p.rows(x - 7, y - 5, ['.hggggggggggh.', 'hghhhhhhhhhhgi', 'hhhwwwwwwwhhhi', 'hhhwxxxxxwhhhi', 'hhhwwwwwwwhhhi', 'hhhhhhhhhhhhhi', 'hhhhhhhhhhhhii', '.wxwxwxwxwxwy.', '.iiiiiiiiiiii.'])


def b_echo_captain():
    f = lambda v, *a, **k: {'d': echo_d, 'u': echo_u, 'r': echo_r}[v](*a, **k).tidy().edge('k').out(); A = {}; sh = (29, 38); sl = (54, 38); sb = (29.5, 38); sf = (49, 38)
    salute = (sh, (20, 38), (28.5, 27.5))
    wind = {'d': [dict(left=(sl, (62, 38), (62, 29)), sword=62, ps=(1, .98, .02)), dict(left=(sl, (62.5, 33), (59, 23)), sword=100, look=2, ps=(.98, 1.03, .03))],
            'u': [dict(left=(sb, (22, 38), (22, 29)), sword=118, ps=(1, .98, -.02)), dict(left=(sb, (21.5, 33), (25, 23)), sword=80, ps=(.98, 1.03, -.03))],
            'r': [dict(far=(sf, (57, 38), (59, 30)), sword=68, ps=(1, .98, -.03)), dict(far=(sf, (59, 34), (59.5, 24)), sword=104, look=2, near=((41, 38), (45, 45), (51, 45)), ps=(.98, 1.03, -.06))]}
    slash = {'d': [dict(left=(sl, (58, 45), (49, 50)), sword=-112, mouth=2, b=1, ps=(1.03, .97, 0)), dict(left=(sl, (52, 47), (38, 51)), sword=-158, mouth=1, b=1.4, ps=(1.03, .96, -.04))],
             'u': [dict(left=(sb, (21, 31), (27, 19)), sword=88, front=0, ps=(.98, 1.03, 0)), dict(left=(sb, (23, 27), (47, 13)), sword=24, front=0, ps=(1, 1.01, .04))],
             'r': [dict(far=(sf, (56, 39), (62, 37)), sword=12, mouth=2, near=((41, 38), (35, 44), (32, 49)), sway=-1.5, ps=(1.03, .98, .05)), dict(far=(sf, (56, 43), (61, 46)), sword=-32, mouth=1, near=((41, 38), (34, 43), (31, 48)), sway=-2, b=1.2, ps=(1.04, .96, .07))]}
    for v in 'dur':
        A['idle_' + v] = (5, [f(v, t) for t in range(4)])
        A['walk_' + v] = (8, [f(v, t, **(dict(sway=-1.8, ps=(1, 1 + S(t) * .015, .05)) if v == 'r' else dict(sway=S(t) * 1.6, ps=(1, 1 + abs(S(t)) * .02, S(t) * .025)))) for t in range(4)])
        A['wind_' + v] = (0, [f(v, 0, **k) for k in wind[v]]); A['slash_' + v] = (0, [f(v, 1, **k) for k in slash[v]])
    A['salute'] = (0, [f('d', 0, right=(sh, (21.5, 42), (22, 34)), sword=-80), f('d', 0, right=salute, sword=-84, b=-.6), f('d', 1, right=salute, sword=-84, b=-.6, look=2, glint=1)])
    A['order'] = (0, [f('d', 0, left=(sl, (62, 36), (62, 27)), sword=78, mouth=1), f('d', 1, left=(sl, (62, 32), (60, 22)), sword=92, mouth=2, look=2, b=-.8), f('d', 2, right=(sh, (21, 37), (13, 35)), sword=-74, mouth=2, look=2, b=0)])
    A['stun'] = (4, [f('d', t, right=(sh, (25, 46), (26, 54)), left=(sl, (58, 46), (57, 54)), sword=-82, look=1, b=3 + S(t) * .6, hat=(-3 - S(t), 2.4, -.17 - S(t) * .04), ps=(1.01, .95, S(t) * .04)) for t in range(4)])
    A['hurt'] = (0, [f('d', 1, right=(sh, (20, 40), (15, 34)), left=(sl, (63, 40), (67, 34)), sword=38, look=1, mouth=2, b=-1, hat=(1.5, -1.6, .09), ps=(.97, 1.02, .07))])
    A['give'] = (3, [f('d', t * 2 + 1, right=(sh, (25, 46), (34, 50)), left=(sl, (58, 46), (50, 50)), sword=None, look=1, b=1.4 + t * .5, log=1) for t in (0, 1)])
    A['fade'] = (5, [f('d', t, right=salute, sword=None, look=1, b=-.6, eat=q) for t, q in enumerate((0, .22, .42, .62, .82))])
    sheet('echo_captain', A, 54, 78)


def b_unpoured():
    g = lambda *a, **k: unpoured(*a, **k).tidy().edge('k').out()
    sheet('unpoured', {'idle': (5, [g(t) for t in range(4)]), 'spit': (8, [g(0, op=.1, ps=(1.05, .93, 0)), g(1, op=1.3, sing=1, ps=(.97, 1.03, 0))]),
                       'slam': (7, [g(0, (.6, .6), .2), g(1, (1, 1), 1, 1), g(2, (.1, .1), 1.1, ps=(1.05, .93, 0))]), 'cooling': (8, [g(1, cool=.25, shut=1), g(2, cool=.5, op=.9, shut=1), g(3, cool=.78, op=.8, shut=1)]),
                       'cold': (0, [g(0, cool=1), g(0, cool=1, crack=1), g(0, cool=1, crack=2, glow=1)]),
                       'hurt': (12, [g(0, cool=1, crack=1, shut=1, op=.9, ps=(1.04, .95, -.05)), g(0, cool=1, crack=1, shut=1, op=.3, ps=(.98, 1.01, .04))]),
                       'die': (10, [g(0, cool=1, crack=2, glow=1, op=1.1, shut=1, ps=(1.03, .96, 0)), g(0, cool=1, crack=2, glow=1, op=1.2, shut=1, ps=(.98, 1.01, -.03)), *[unpoured_end(k).tidy().edge('k').out() for k in range(4)]])}, 62, 88)


# ------------------------------------------------------------------ Sexton Crake: grey robe, square cap, round spectacles, a bell-rope for a whip
VERGER = {'1': '#acacd0', '2': '#8080aa', '3': '#5e5c88', '4': '#443c64', '5': '#2e2648', 'k': '#181226', 'a': '#f4d4b4', 'b': '#d4a084', 'c': '#94646a',
          'w': '#fcf4d8', 'x': '#d0bc98', 'y': '#8a7468', 'g': '#fcd868', 'h': '#c08838', 'r': '#bc4850'}
VLINE = {'1': '4', '2': '4', '3': '5', '4': 'k', '5': 'k', 'a': 'c', 'b': 'c', 'c': 'k', 'w': 'y', 'x': 'y', 'y': '5', 'g': 'h', 'h': '5', 'r': '5'}


def c_rope(p, q, sally=None, w=2.8, tail=1, steps=14):
    """his bell-rope through the points q (from the feet): strands twisted round each other; sally: from, to in shares of its length = the thick red and white grip"""
    z = curve(p._p(P(*q)), False, steps); L = [0.]
    for a, b in zip(z, z[1:]): L.append(L[-1] + math.dist(a, b))
    n = L[-1] or 1; tf, dx, dy = p.tf, p.dx, p.dy; p.tf = None; p.dx = p.dy = 0; body = p.a != ' '
    cut = lambda u, v: [k for k, l in zip(z, L) if u <= l / n <= v]
    line = lambda c, k, w, i=None: p.stroke(c, P(*[(x, y) for x, y in k[::2] + k[-1:]]), w, w, i)
    line('5', z, w + 2, body); parts = [(line('x', z, w), 0)]
    if sally and len(cut(*sally)) > 3: k = cut(*sally); line('5', k, w + 4.2, body); parts.append((line('r', k, w + 2.2), 1))
    for m, s in parts:
        for y, x in zip(*m.nonzero()):
            i = min(range(len(z)), key=lambda i: (z[i][0] - x - .5) ** 2 + (z[i][1] - y - .5) ** 2); a, b = z[max(i - 1, 0)], z[min(i + 1, len(z) - 1)]; d = math.dist(a, b) or 1
            o = ((x + .5 - z[i][0]) * (b[1] - a[1]) - (y + .5 - z[i][1]) * (b[0] - a[0])) / d; f = (L[i] + o * 1.1) % (7 if s else 4)
            p.a[y, x] = ('r' if f < 3.6 else 'w' if f < 5.6 else 'x') if s else ('w' if f < 1.7 else 'x' if f < 3 else 'y'); p.safe[y, x] = True
    if tail:
        a, b = z[-4], z[-1]; d = math.dist(a, b) or 1; u, v = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        for o in (-1.8, 0, 1.8): p.stroke('w' if o < 1 else 'x', P((b[0] - u, b[1] - v), (b[0] + u * 3.4 - v * o, b[1] + v * 3.4 + u * o)), 1.6, .9)
        p.stroke('h', P((b[0] - v * 1.8 - u, b[1] + u * 1.8 - v), (b[0] + v * 1.8 - u, b[1] - u * 1.8 - v)), 1.6)
    p.tf, p.dx, p.dy = tf, dx, dy


def c_hand(p, x, y, up=0):
    p.fill('b', P((x - 2.8, y), (x, y - 2.7), (x + 2.8, y), (x, y + 2.8))); p.fill('a', P((x - 2.6, y - .4), (x - .4, y - 2.5), (x + 1.6, y - .6), (x - .6, y + 1.4)))
    if up: p.stroke('a', P((x + .4, y - 1), (x + .8, y - 6)), 2, 1.6)


def c_arm(p, q, dark=0, hand=1):
    """wide sleeve from shoulder over elbow to hand, a gold edge at its mouth"""
    sh, el, ha = q; m, l, d = ('3', '2', '4') if dark else ('2', '1', '3'); body = p.a != ' '
    dx, dy = ha[0] - el[0], ha[1] - el[1]; n = math.hypot(dx, dy) or 1; dx, dy = dx / n, dy / n; w = (ha[0] - dx * 2.2, ha[1] - dy * 2.2)
    p.stroke('5', P(sh, el, w), 8, 11.4, body); a = p.stroke(d, P(sh, el, w), 6.4, 9.6)
    p.stroke(m, P((sh[0] - .8, sh[1] - .5), (el[0] - .9, el[1] - .9), (w[0] - .9, w[1] - .8)), 5, 7.2, a); p.stroke(l, P((sh[0] - 1.8, sh[1] - .8), (el[0] - 2.2, el[1] - 1.6), (w[0] - 2.6, w[1] - 1.8)), 2, 2.6, a)
    p.stroke(d, P((el[0] + .5, el[1] + .8), (w[0] + .6, w[1] + .8)), .8, 1.4, a)
    e = lambda k, o: (w[0] + dx * k - dy * o, w[1] + dy * k + dx * o)
    p.stroke('g', P(e(-.6, -5), e(-.6, 5)), 1.8, None, a); p.stroke('h', P(e(-.6, 0) if dy > -.5 else e(-.6, 1), e(-.6, 5)), 1.8, None, a); p.fill('5', P(e(.2, -3.4), e(1, 0), e(.2, 3.4), e(-.4, 0)))
    if hand: c_hand(p, *ha, up=hand == 2)


def c_lamp(p, x, y, lit=1):
    """the Vigil Lantern, its ring at x,y"""
    x, y = round(x), round(y)
    p.rows(x - 4, y, ['...khk...', '..khhhk..', '.khgghhk.', 'khhhhhhhk', '.kwgkghk.' if lit else '.khykyhk.', '.kwwkggk.' if lit else '.kyykyyk.', '.kwwkwgk.' if lit else '.kyykyyk.', '.kwgkggk.' if lit else '.khykyhk.', 'khhhhhhhk', '.kkkkkkk.'])


def c_book(p, x, y, r=0):
    """the shut rule book, its middle at x,y"""
    p.rows(round(x) - 6, round(y) - 7, ['.kkkkkkkkkk..', 'kggrrrrrrggk.', 'kgrrrrrrrrgk.', 'krrrrggrrrrkk', 'krrrghhgrrrkw', 'krrgh55hgrrkw', 'krrgh55hgrrkx', 'krrrghhgrrrkw', 'krrrrggrrrrkw', 'kgrrrrrrrrgkx', 'kggrrrrrrggkw', '.kkkkkkkkkkwx', '..kwxwwxwwxxk', '...kkkkkkkkk.'])


GLASS = {1: ['.555...555.', '5wxx5.5wxx5', '5xkx555xkx5', '5xxx5.5xxx5', '.555...555.'], 0: ['.555...555.', '5bbb5.5bbb5', '5kkk555kkk5', '5bbb5.5bbb5', '.555...555.'],
         2: ['.555...555.', '5www5.5www5', '5wwg555wwg5', '5wgg5.5wgg5', '.555...555.'], 3: ['.555...555.', '5www5.5www5', '5wkw555wkw5', '5www5.5www5', '.555...555.']}


def c_cap(p, x=0, y=0, rot=0, back=0):
    """square cap: a stiff box that widens upward, gold band, one sees a little of its top"""
    c, s = math.cos(rot), math.sin(rot); q = lambda *a: P(*[(x + u[0] * c - (u[1] + 53) * s, y - 53 + u[0] * s + (u[1] + 53) * c, *u[2:]) for u in a])
    m = p.fill('4', q((-7.6, -53, 1), (-8, -58), (-10.4, -65, 1), (-4, -67.4), (0, -68, 1), (4, -67.4), (10.4, -65, 1), (8, -58), (7.6, -53, 1), (0, -51.4)))
    p.fill('3', q((-9, -52, 1), (-12, -66, 1), (-2, -63, 1), (-2.4, -51, 1)), m); p.stroke('2', q((-8.6, -63), (-6.8, -57)), 1.6, 1, m)
    p.fill('5', q((4, -51, 1), (4.6, -63.4, 1), (12, -66, 1), (10, -52, 1)), m)
    p.fill('3', q((-10.4, -65.4, 1), (0, -68.4, 1), (10.4, -65.4, 1), (0, -62.4, 1)), m); p.fill('2', q((-9.6, -65.4, 1), (0, -68.2, 1), (3, -67, 1), (-3.6, -64, 1)), m)
    b = p.stroke('h', q((-8.2, -54.4), (0, -52.8), (8.2, -54.4)), 3, None, m); p.stroke('g', q((-8.2, -55), (-3, -53.8), (3, -53.6)), 1.8, None, b)
    if not back: p.fill('g', q((-2, -54.5), (0, -57.5), (2, -54.5), (0, -51.8))); p.fill('h', q((0, -54.5), (.6, -56.5), (1.8, -54.5), (.4, -52.6)))


def c_coil(p, x, y):
    """the rope rolled up on his belt"""
    p.rows(round(x) - 4, round(y) - 5, ['..kkkkk..', '.kwwxwyk.', 'kwxkkkwyk', 'kxwk.kxxk', 'kwxk.kwyk', 'kxyk.kxyk', 'kwxkkkwyk', '.krrrrrk.', '.kwwxwyk.', '..kkkkk..'])


def c_open(p, x, y):
    """the open rule book seen from the front: covers, a white edge of paper above them"""
    p.rows(round(x) - 9, round(y) - 6, ['.kkkkkkk.kkkkkkk.', 'kwwwwwxxkwwwwwxxk', 'krrrrrrryrrrrrrrk', 'krgggggr5rgggggrk', 'krrrrrrr5rrrrrrrk', 'krrrgrrr5rrrgrrrk', 'krrghgrr5rrghgrrk', 'krrrgrrr5rrrgrrrk', 'krrrrrrr5rrrrrrrk', 'krgggggr5rgggggrk', '.kkkkkkkkkkkkkkk.'])


def c_glow(p, x, y, lit):
    """the lifted Vigil Lantern hanging from x,y; lit 2 = it flares"""
    if lit == 2:
        for i in range(12):
            a = i * math.pi / 6 + .13; r = 15 if i % 2 else 11; c, s = math.cos(a), math.sin(a); p.stroke('g' if i % 2 else 'w', P((x + c * 7.6, y + 5 + s * 7.6), (x + c * r, y + 5 + s * r)), 2.2, .9)
    c_lamp(p, x, y, lit)


def crake_d(t=0, L=((-9, -34), (-14.5, -26), (-8, -24)), R=((9.5, -34), (17.5, -28), (17, -17)), rope=((17, -17), (18, -8), (22, 0), (29, 2), (34, -2), (40, -3), (44, 1)), sally=(.05, .36), book=1, lamp=1, eyes=1, mouth=0, cap=(0, 0, 0),
            step=0, hd=(0, 0), b=None, ps=None, fL=1, fR=1, kn=0, coil=0, grip=()):
    """Sexton Crake from the front. L, R: shoulder, elbow, hand on the left / right of the picture, measured from between his feet; hd: head moved; cap None = lost;
    kn=1 on his knees (b is then about 13); coil = rope hung on his belt; lamp=(x, y, lit) lifts the lantern (lit 2 = flares); book=2 open; grip: hands drawn over the rope"""
    p = Pic(112, 116, VERGER, VLINE).at(56, 78); b = S(t) * .6 if b is None else b
    if ps: p.pose(56, 78, *ps)
    q = [S(t - i * .8) * .5 - step * 1.2 for i in range(3)]; mv = lambda a: [(x, y + b) for x, y in a]; W = lambda *a: [(x * (1.35 if kn else 1), y * (.5 if kn else 1), *c) for x, y, *c in a]
    for s in () if kn else (-1, 1): u = max(0, s * step) * 2; p.fill('5', P((s * 5.4 - 4.4, -1.4 - u), (s * 5.4, -4.6 - u), (s * 5.4 + 4.4, -1.4 - u), (s * 5.4, .6 - u))); p.stroke('4', P((s * 5.4 - 3, -1.6 - u), (s * 5.4 + .4, -.6 - u)), 1.2)
    r = p.fill('2', P((-8.6, -38 + b), (8.6, -38 + b), (9.4, -31 + b), (8.4, -23.4 + b), *W((10.8, -13), (13.8 + q[1], -2.6, 1), (7 + q[1], -1.6), (0, -1.2), (-7 + q[0], -1.6), (-13.8 + q[0], -2.6, 1), (-10.8, -13)), (-8.4, -23.4 + b), (-9.4, -31 + b)))
    p.fill('3', P((3.4, -40 + b), (12, -40 + b), (12, -22 + b), *W((17, 1), (7.6 + q[1], 1), (5.4, -14)), (4, -24 + b)), r); p.stroke('4', P((9.4, -36 + b), (8, -24 + b), *W((10.6, -12), (13.6 + q[1], -2))), 1.4, 3, r)
    p.stroke('1', P((-6.4, -21 + b), *W((-8.4, -13), (-10.6 + q[0], -5))), 2, 2.6, r); p.stroke('3', P((-4.6, -20 + b), *W((-6, -12), (-7 + q[0], -5))), .8, 1.8, r); p.stroke('4', P((6.6, -20 + b), *W((7.6, -12), (9.4 + q[1], -5))), .8, 1.6, r); p.stroke('4', P((-8.6, -31 + b), (-7.4, -26 + b)), 1.6, 1, r)
    h = p.stroke('h', P(*W((-15 + q[0], -5), (-7 + q[0], -3.9), (0, -3.5), (7 + q[1], -3.9), (15 + q[1], -5))), 3.2, None, r); p.stroke('g', P(*W((-15 + q[0], -5.6), (-7 + q[0], -4.5), (2, -4))), 2, None, h)
    f = p.fill('4', P((-3, -38 + b, 1), (3, -38 + b, 1), (3, -24 + b), *W((4.6 + q[2], -3, 1), (-4.6 + q[2], -3, 1)), (-3, -24 + b)), r); p.fill('5', P((.8, -38 + b, 1), (4, -38 + b, 1), *W((6 + q[2], -2, 1), (1.4 + q[2], -2, 1))), f)
    p.stroke('g', P((-3, -37 + b), (-3, -24 + b), *W((-4.4 + q[2], -4))), 1.1); p.stroke('h', P((3, -37 + b), (3, -24 + b), *W((4.4 + q[2], -4))), 1.1)
    for y in (-5,) if kn else (-18, -13, -8): p.rows(-1, round(y if kn else y + b * .4), ['gh', 'h5'])
    z = p.fill('5', P((-9, -25 + b, 1), (0, -23.8 + b), (9, -25 + b, 1), (9, -21.6 + b, 1), (0, -20.4 + b), (-9, -21.6 + b, 1)), r); p.rows(-2, round(-24 + b), ['gggh', 'g55h', 'ghhh'])
    if lamp == 1: c_lamp(p, 8 + q[1] * .4, -21 + b)
    if coil: c_coil(p, -9, -17 + b)
    late = []
    for a, k, fi in ((L, 0, fL), (R, 1, fR)):
        a = mv(a)
        if a[2][1] < -37: late.append((a, k, fi))
        else: c_arm(p, a, k, fi)
    # shoulder cape
    m = p.fill('4', P((-5, -40.4 + b), (5, -40.4 + b), (10, -38 + b), (12.6, -33 + b), (13, -29.6 + b, 1), (6, -28.2 + b), (0, -27.6 + b, 1), (-6, -28.2 + b), (-13, -29.6 + b, 1), (-12.6, -33 + b), (-10, -38 + b)))
    p.fill('3', P((-6, -41 + b), (-2, -41 + b), (-4.4, -34 + b), (-5.6, -27 + b), (-14, -28 + b), (-13, -36 + b)), m); p.stroke('2', P((-8, -37.6 + b), (-10.6, -34 + b), (-11.4, -31 + b)), 1.8, 1.2, m); p.fill('5', P((6, -41 + b), (14, -38 + b), (14, -28 + b), (7, -27 + b), (7, -34 + b)), m)
    p.stroke('g', P((-13, -29.8 + b), (-6, -28.6 + b), (0, -28 + b)), 1.2, None, m); p.stroke('h', P((0, -28 + b), (6, -28.6 + b), (13, -29.8 + b)), 1.2, None, m)
    if rope and rope[0][1] > -37: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally); c_hand(p, R[2][0], R[2][1] + b) if fR else 0
    if book == 2: c_open(p, L[2][0] + 5, L[2][1] - 3 + b); c_hand(p, L[2][0], L[2][1] + b)
    if book == 1: c_book(p, L[2][0] + 3.4, L[2][1] - 1 + b); p.rows(round(L[2][0]) - 4, round(L[2][1] - 1 + b), ['caaa', 'cbbb', 'caab', '.cbb'])
    # neck, white bands
    H = b * 1.2 + hd[1]; x = hd[0]
    p.fill('c', P((-3.6 + x * .5, -43 + H), (3.6 + x * .5, -43 + H), (3.8, -38 + b), (-3.8, -38 + b)))
    p.rows(-4, round(-39 + b), ['.xw55wx.', 'wwwkkwxx', '.wwk5wx.', '.wwk5wx.', '..xk5x..'])
    # head: long and narrow, thin grey hair at the temples
    k = p.fill('b', P((-6.4 + x, -54 + H), (6.4 + x, -54 + H), (6.8 + x, -48 + H), (5.2 + x, -42.6 + H), (2.2 + x, -39 + H), (-2.2 + x, -39 + H), (-5.2 + x, -42.6 + H), (-6.8 + x, -48 + H)))
    p.fill('a', P((-7 + x, -54 + H), (2 + x, -54 + H), (1.6 + x, -46 + H), (1 + x, -39 + H), (-3 + x, -39 + H), (-7 + x, -46 + H)), k); p.fill('c', P((5 + x, -54 + H), (8 + x, -54 + H), (7 + x, -42 + H), (2.6 + x, -38 + H), (4.4 + x, -43 + H)), k)
    p.fill('b', P((-7 + x, -46 + H), (-4 + x, -44 + H), (-3.4 + x, -40 + H), (-6 + x, -41 + H)), k); p.stroke('c', P((-7 + x, -52.6 + H), (0 + x, -51.6 + H), (7 + x, -52.6 + H)), 2, None, k)
    for s, c, d in ((-1, 'w', 'x'), (1, 'x', 'y')):
        p.fill(d, P((s * 5.6 + x, -54 + H), (s * 8.4 + x, -53 + H), (s * 8.8 + x, -47 + H), (s * 7 + x, -43 + H, 1), (s * 6.4 + x, -47 + H))); p.stroke(c, P((s * 7.2 + x, -53 + H), (s * 7.6 + x, -46 + H)), 1.6, .8)
    X, Y = round(x), round(H)
    p.rows(X - 6, Y - 51, ['.55.....55..', '...55.55....'] if eyes == 2 else ['............', '.yyy...yyy..'] if eyes != 3 else ['.yyy...yyy..']); p.rows(X - 5, Y - 49, GLASS[eyes])
    p.rows(X - 1, Y - 46, ['ab', 'ab', 'aac', '.c.'])
    p.rows(X - 2, Y - 42, [['.....', 'ccck.', '.bb..'], ['.ckc.', '.ckc.', '..b..'], ['ckkkc', 'ckrkc', '.ccc.'], ['.kkk.', '.krk.', '.kkk.']][mouth])
    if cap is not None: c_cap(p, x + cap[0], H + cap[1], cap[2])
    else:
        k = p.fill('b', P((x - 7, -52.4 + H), (x - 6.4, -56.6 + H), (x - 3, -59 + H), (x + 3, -59 + H), (x + 6.4, -56.6 + H), (x + 7, -52.4 + H), (x, -51 + H))); p.fill('a', P((x - 6, -52 + H), (x - 5, -57 + H), (x - 2, -58.6 + H), (x + 2, -58 + H), (x + 2, -52 + H)), k); p.stroke('w', P((x - 3.6, -56.6 + H), (x - 1.4, -57.2 + H)), 1.4, .8, k)
        for o in (-1, 1): p.stroke('w' if o < 0 else 'x', P((x + o * 7.4, -50 + H), (x + o * 7.8, -54 + H), (x + o * 6, -57 + H)), 2.4, 1)
    if rope and rope[0][1] <= -37: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally)
    if type(lamp) is tuple: c_glow(p, *lamp)
    for a, k, fi in late: c_arm(p, a, k, fi)
    for g in grip: c_hand(p, *g)
    return p


def crake_r(t=0, F=((3, -34), (7, -26), (11, -26)), N=((-1, -34), (-6, -26), (2, -18)), rope=((2, -18), (4, -8), (-1, 0), (-10, 2.6), (-18, 0), (-26, 1)), sally=(.05, .36), book=1, eyes=1, mouth=0, cap=(0, 0, 0), step=0, hd=(0, 0), b=None, ps=None, back=0):
    """Crake from the side, facing right. F far arm (book), N near arm (rope); back=1: the rope swings behind him"""
    p = Pic(112, 116, VERGER, VLINE).at(56, 78); b = S(t) * .6 if b is None else b
    if ps: p.pose(56, 78, *ps)
    q = [S(t - i * .8) * .6 - abs(step) * .8 for i in range(3)]; mv = lambda a: [(x, y + b) for x, y in a]
    if back and rope: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally)
    for s, c in ((-1, 'k'), (1, '5')): o = 2 + s * step * 5; u = max(0, s * step) * 1.6; p.fill(c, P((o - 4, -.6 - u), (o - 3, -4 - u), (o + 3, -4 - u), (o + 6.4, -1.4 - u), (o + 5.4, .4 - u), (o - 3, .4 - u)))
    if F[2][1] >= -37: c_arm(p, mv(F), 1); c_book(p, F[2][0] + 2, F[2][1] - 1 + b) if book else 0
    r = p.fill('2', P((-5.6, -38 + b), (5.4, -38 + b), (7.4, -31 + b), (6.4, -23.4 + b), (8.6, -13), (11.6 + q[1], -2.6, 1), (4 + q[1], -1.4), (-4 + q[0], -1.4), (-12.4 + q[0], -2.6, 1), (-9, -13), (-6.6, -23.4 + b), (-7.4, -31 + b)))
    p.fill('3', P((2, -40 + b), (9, -40 + b), (9, -22 + b), (15, 1), (3.6 + q[1], 1), (2.6, -14), (2, -24 + b)), r); p.fill('4', P((5, -40 + b), (9, -40 + b), (9, -22 + b), (15, 1), (8 + q[1], 1), (5.8, -14), (4.8, -24 + b)), r); p.stroke('g', P((5, -38 + b), (4.4, -24 + b), (5.8, -13), (8 + q[1], -4)), 1.1, None, r)
    p.stroke('1', P((-5, -21 + b), (-6.8, -13), (-9.4 + q[0], -5)), 2, 2.6, r); p.stroke('3', P((-3, -20 + b), (-4, -12), (-5 + q[0], -5)), .8, 1.8, r); p.stroke('3', P((-.6, -20 + b), (-.4, -12), (-.6 + q[0], -5)), .8, 1.8, r)
    h = p.stroke('h', P((-14 + q[0], -4.6), (-4 + q[0], -3.6), (4 + q[1], -3.6), (13 + q[1], -4.6)), 3.2, None, r); p.stroke('g', P((-14 + q[0], -5.2), (-4 + q[0], -4.2), (3, -4.2)), 2, None, h)
    p.fill('5', P((-8, -25 + b, 1), (0, -24 + b), (8, -25 + b, 1), (8, -21.6 + b, 1), (0, -20.6 + b), (-8, -21.6 + b, 1)), r); p.rows(4, round(-24 + b), ['gh', 'gh', 'hh'])
    c_lamp(p, -7 + q[0] * .4, -21 + b)
    if N[2][1] >= -37: c_arm(p, mv(N))
    m = p.fill('4', P((-3.6, -40.4 + b), (4, -40.4 + b), (7.4, -37 + b), (8.6, -30 + b, 1), (3, -28 + b), (-3, -27.6 + b), (-9.4, -29.6 + b, 1), (-9, -34 + b), (-7, -38 + b)))
    p.fill('3', P((-8, -41 + b), (1, -41 + b), (0, -34 + b), (-.6, -27 + b), (-10, -28 + b), (-10, -36 + b)), m); p.stroke('2', P((-5, -38 + b), (-7.4, -34 + b), (-8, -31 + b)), 1.8, 1.2, m); p.fill('5', P((5, -41 + b), (9, -38 + b), (10, -28 + b), (5.4, -27 + b), (5.6, -34 + b)), m)
    p.stroke('g', P((-9.4, -29.8 + b), (-3, -28 + b), (1, -28 + b)), 1.2, None, m); p.stroke('h', P((1, -28 + b), (4, -28.6 + b), (8.6, -30.4 + b)), 1.2, None, m)
    if F[2][1] < -37: c_arm(p, mv(F), 1)
    if rope and not back and rope[0][1] > -37: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally); c_hand(p, N[2][0], N[2][1] + b)
    H = b * 1.2 + hd[1]; x = hd[0]
    p.fill('c', P((-3 + x * .5, -44 + H), (3 + x * .5, -43 + H), (3, -38 + b), (-3.4, -38 + b))); p.rows(0, round(-39 + b), ['.wwx', 'wwkw', '..wx', '..wx'])
    k = p.fill('b', P((-6.4 + x, -54 + H), (5.4 + x, -54 + H), (5.8 + x, -50 + H), (8.6 + x, -46.4 + H, 1), (6 + x, -45 + H), (6.4 + x, -43 + H), (5.4 + x, -39.6 + H), (2.4 + x, -38.8 + H), (-2 + x, -41 + H), (-6.4 + x, -46 + H)))
    p.fill('a', P((0 + x, -54 + H), (6 + x, -54 + H), (6 + x, -50 + H), (8 + x, -47 + H), (5 + x, -46 + H), (5.4 + x, -40 + H), (3 + x, -41 + H), (1 + x, -46 + H)), k); p.fill('c', P((-4 + x, -45 + H), (0 + x, -42.4 + H), (4 + x, -39.4 + H), (2 + x, -37 + H), (-6 + x, -40 + H)), k); p.stroke('c', P((-7 + x, -52.6 + H), (7 + x, -52.4 + H)), 2, None, k)
    g = p.fill('x', P((-7.6 + x, -54 + H), (-.6 + x, -54 + H), (.4 + x, -47 + H, 1), (-1.4 + x, -48 + H), (-3 + x, -44.6 + H), (-5.4 + x, -41.8 + H, 1), (-8 + x, -45 + H), (-8.6 + x, -50 + H))); p.stroke('w', P((-6.8 + x, -53 + H), (-7.2 + x, -48 + H), (-6 + x, -44 + H)), 2, 1, g); p.stroke('y', P((-3 + x, -53 + H), (-3.6 + x, -48 + H), (-5 + x, -43.6 + H)), 1, 1, g)
    X, Y = round(x), round(H); p.rows(X - 2, Y - 50, ['bb', 'bc', '.b'])
    p.rows(X + 2, Y - 51, ['5555'] if eyes == 2 else ['.yyy']); p.rows(X, Y - 50, {1: ['..555.', '55wxk5', '..wxk5', '..555.'], 0: ['..555.', '55bbb5', '..kkk5', '..555.'], 2: ['..555.', '55wwg5', '..wgg5', '..555.'], 3: ['..555.', '55wwk5', '..www5', '..555.']}[eyes])
    p.rows(X + 3, Y - 43, [['.cc', '...'], ['.kk', '...'], ['ckk', 'crk'], ['.kk', '.kk']][mouth])
    if cap is not None: c_cap(p, x + cap[0], H + cap[1], cap[2], 1); c, s = math.cos(cap[2]), math.sin(cap[2]); p.fill('g', P(*[(x + cap[0] + u * c - v * s, H - 53 + cap[1] + u * s + v * c) for u, v in ((4, -1.6), (5.8, -4.6), (7.4, -1.8), (5.8, .6))]))
    if rope and not back and rope[0][1] <= -37: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally)
    if N[2][1] < -37: c_arm(p, mv(N))
    return p


def crake_u(t=0, L=((-9.5, -34), (-17.5, -28), (-17, -17)), R=((9, -34), (15, -26), (9, -24)), rope=((-17, -17), (-18, -8), (-22, 0), (-29, 2), (-34, -2), (-40, -3), (-44, 1)), sally=(.05, .36), step=0, hd=(0, 0), cap=(0, 0, 0), b=None, ps=None):
    """Crake from behind. L: the arm with the rope (picture left), R: the arm with the book, hidden before him"""
    p = Pic(112, 116, VERGER, VLINE).at(56, 78); b = S(t) * .6 if b is None else b; up = L[2][1] < -37
    if ps: p.pose(56, 78, *ps)
    q = [S(t - i * .8) * .5 - step * 1.2 for i in range(3)]; mv = lambda a: [(x, y + b) for x, y in a]
    if rope and up: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally)
    c_arm(p, mv(R), 1)
    for s in (-1, 1): u = max(0, s * step) * 2; p.fill('5', P((s * 5.4 - 4.4, -1.4 - u), (s * 5.4, -4.6 - u), (s * 5.4 + 4.4, -1.4 - u), (s * 5.4, .6 - u)))
    r = p.fill('2', P((-8.6, -38 + b), (8.6, -38 + b), (9.4, -31 + b), (8.4, -23.4 + b), (10.8, -13), (13.8 + q[1], -2.6, 1), (7 + q[1], -1.6), (0, -1.2), (-7 + q[0], -1.6), (-13.8 + q[0], -2.6, 1), (-10.8, -13), (-8.4, -23.4 + b), (-9.4, -31 + b)))
    p.fill('3', P((3, -40 + b), (12, -40 + b), (12, -22 + b), (17, 1), (5.6 + q[1], 1), (4, -14), (3, -24 + b)), r); p.stroke('4', P((9.4, -36 + b), (8, -24 + b), (10.6, -12), (13.6 + q[1], -2)), 1.4, 3, r)
    p.stroke('1', P((-6.4, -21 + b), (-8.4, -13), (-10.6 + q[0], -5)), 2, 2.6, r); p.stroke('3', P((-3.6, -20 + b), (-4.6, -12), (-5.4 + q[0], -5)), .8, 1.8, r); p.stroke('4', P((0, -20 + b), (.3 + q[2] * .5, -12), (.4 + q[2], -4)), 1, 2.2, r); p.stroke('1', P((-1.4, -19 + b), (-1.6 + q[2], -5)), 1, 1.2, r); p.stroke('4', P((5, -20 + b), (6, -12), (7.4 + q[1], -5)), .8, 1.6, r)
    h = p.stroke('h', P((-15 + q[0], -5), (-7 + q[0], -3.9), (0, -3.5), (7 + q[1], -3.9), (15 + q[1], -5)), 3.2, None, r); p.stroke('g', P((-15 + q[0], -5.6), (-7 + q[0], -4.5), (2, -4)), 2, None, h)
    p.fill('5', P((-9, -25 + b, 1), (0, -23.8 + b), (9, -25 + b, 1), (9, -21.6 + b, 1), (0, -20.4 + b), (-9, -21.6 + b, 1)), r)
    if not up: c_arm(p, mv(L))
    m = p.fill('4', P((-5, -40.4 + b), (5, -40.4 + b), (10, -38 + b), (12.6, -33 + b), (13, -28.6 + b, 1), (6, -26.6 + b), (0, -25.8 + b), (-6, -26.6 + b), (-13, -28.6 + b, 1), (-12.6, -33 + b), (-10, -38 + b)))
    p.fill('3', P((-8, -41 + b), (2, -41 + b), (1.4, -34 + b), (1, -25 + b), (-14, -26 + b), (-13, -36 + b)), m); p.stroke('2', P((-8, -37.6 + b), (-10.6, -34 + b), (-11.4, -30 + b)), 1.8, 1.2, m); p.stroke('2', P((-3, -37 + b), (-4.4, -29 + b)), 1.6, 1.8, m); p.fill('5', P((6, -41 + b), (14, -38 + b), (14, -26 + b), (8, -25 + b), (7, -34 + b)), m)
    p.stroke('g', P((-13, -28.8 + b), (-6, -27 + b), (0, -26.4 + b)), 1.2, None, m); p.stroke('h', P((0, -26.4 + b), (6, -27 + b), (13, -28.8 + b)), 1.2, None, m)
    H = b * 1.2 + hd[1]; x = hd[0]
    p.fill('c', P((-3.6 + x * .5, -44 + H), (3.6 + x * .5, -44 + H), (4.4, -38.4 + b), (-4.4, -38.4 + b))); p.stroke('5', P((-5, -39.6 + b), (0, -38.4 + b), (5, -39.6 + b)), 1.8)
    p.fill('b', P((-8 + x, -51 + H), (8 + x, -51 + H), (8 + x, -47 + H), (5 + x, -43 + H), (-5 + x, -43 + H), (-8 + x, -47 + H)))
    k = p.fill('x', P((-7.4 + x, -54 + H), (7.4 + x, -54 + H), (7.4 + x, -47 + H), (5.6 + x, -42 + H), (2.4 + x, -41.4 + H), (0 + x, -40.4 + H), (-2.4 + x, -41.4 + H), (-5.6 + x, -42 + H), (-7.4 + x, -47 + H)))
    p.fill('y', P((4 + x, -54 + H), (9 + x, -54 + H), (8 + x, -44 + H), (4 + x, -40 + H), (4.4 + x, -46 + H)), k)
    for o, w in ((-5.4, 2), (-2, 1.4), (1.6, 1)): p.stroke('w', P((o + x, -52 + H), (o * .9 + x, -46 + H), (o * .8 + x, -43 + H)), w, .8, k)
    for o in (-3.6, 0, 3): p.stroke('y', P((o + x, -50 + H), (o * .8 + x, -42 + H)), .8, 1, k)
    if cap is not None: c_cap(p, x + cap[0], H + cap[1], cap[2], 1)
    if rope and not up: c_rope(p, [(rope[0][0], rope[0][1] + b), *rope[1:]], sally); c_hand(p, L[2][0], L[2][1] + b)
    if up: c_arm(p, mv(L))
    return p


def b_sexton_crake():
    """the bell-ringer who was elsewhere: rope, rule book and the Vigil Lantern"""
    def f(v, *a, add=None, **k):
        p = {'d': crake_d, 'u': crake_u, 'r': crake_r}[v](*a, **k)
        if add: add(p)
        return p.tidy().edge('k').out()
    l, r = (-9, -34), (9.5, -34); floor = lambda p: (c_cap(p, 27, 51, .16), c_book(p, -28, -4)); A = {}
    rest = [(17, -17), (18, -8), (22, 0), (29, 2), (34, -2), (40, -3), (44, 1)]; drag = lambda q, s: [(x + (s * 1.4 if i > 2 else 0), y - (s if i % 2 else 0)) for i, (x, y) in enumerate(q)]
    side = [(2, -18), (4, -8), (-1, 0), (-10, 2.6), (-18, 0), (-26, 1)]; back = [(-x, y) for x, y in rest]
    for v, q in (('d', rest), ('u', back), ('r', side)):
        A['idle_' + v] = (4, [f(v, t) for t in range(4)])
        A['walk_' + v] = (7, [f(v, t, step=S(t), b=-abs(S(t)) * 1.2, rope=drag(q, S(t)), ps=(1, 1, S(t) * .03 if v != 'r' else .04)) for t in (1, 2, 3, 4)])
    bk = (l, (-15, -27), (-9, -25)); one = dict(rope=None, coil=1)
    A['read'] = (0, [f('d', 0, L=bk, R=(r, (16, -27), (9, -22)), book=2, hd=(0, 1), **one), f('d', 0, L=bk, R=(r, (18, -38), (18, -48)), book=2, fR=2, mouth=1, **one), f('d', 0, L=bk, R=(r, (18.4, -40), (18, -52)), book=2, fR=2, mouth=2, eyes=2, b=-1, **one)])
    A['snap'] = (0, [f('d', 0, L=(l, (-15, -26), (-5, -26)), R=(r, (15.5, -26), (6, -25)), eyes=2, b=1, hd=(0, .6), **one)])
    A['guard'] = (4, [f('d', t, L=(l, (-20, -30), (-24, -26 + k)), R=(r, (20, -30), (24, -25 + k)), book=0, eyes=2, rope=[(-29, -12), (-27, -19 + k), (-24, -26 + k), (0, -25.6 + k), (24, -25 + k), (27, -18 + k), (29, -11)], sally=(.36, .64), grip=((-24, -26 + k), (24, -25 + k)), b=k * .6) for t, k in ((0, 0), (2, 1.2))])
    A['wind_d'] = (0, [f('d', 0, L=bk, R=(r, (18, -38), (22, -47)), rope=[(22, -47), (31, -49), (37, -38), (34, -26), (28, -20)]),
                       f('d', 0, L=bk, R=(r, (18.6, -41), (20, -54)), eyes=2, b=-1, rope=[(20, -54), (24, -66), (36, -68), (46, -56), (44, -42), (38, -34)], ps=(1, 1.01, .05))])
    A['lash_d'] = (0, [f('d', 0, L=bk, R=(r, (20, -34), (26, -36)), mouth=2, eyes=2, b=1, rope=[(26, -36), (34, -26), (32, -8), (20, 6), (8, 14)], ps=(1.01, .98, -.02)),
                       f('d', 0, L=bk, R=(r, (17, -26), (15, -14)), mouth=2, eyes=2, b=2, hd=(0, 1), rope=[(15, -13), (12, 0), (5, 12), (1, 29)], ps=(1.02, .96, -.04)),
                       f('d', 0, L=bk, R=(r, (18, -26), (17, -14)), mouth=1, b=1.4, rope=[(17, -13), (19, -2), (8, 5), (12, 14), (4, 23)], ps=(1.01, .98, -.02))])
    ul = (-9.5, -34)
    A['wind_u'] = (0, [f('u', 0, L=(ul, (-19, -28), (-23, -19)), rope=[(-23, -19), (-28, -8), (-24, 2), (-14, 6)]), f('u', 0, L=(ul, (-19, -26), (-22, -14)), b=1.4, rope=[(-22, -13), (-24, 2), (-10, 12), (4, 14), (14, 9)], ps=(1.01, .98, .04))])
    A['lash_u'] = (0, [f('u', 0, L=(ul, (-19, -38), (-24, -46)), b=-1, rope=[(-24, -46), (-30, -58), (-20, -68), (-6, -70)]), f('u', 0, L=(ul, (-17, -40), (-16, -52)), b=2, hd=(1, 2), rope=[(-16, -53), (-15, -63), (-9, -71), (1, -73)], ps=(1.02, .95, .03)),
                       f('u', 0, L=(ul, (-19, -39), (-22, -48)), b=-.6, rope=[(-22, -48), (-24, -58), (-15, -62), (-19, -70)])])
    far = ((3, -34), (8, -27), (9, -24)); n = (-1, -34)
    A['wind_r'] = (0, [f('r', 0, F=far, N=(n, (-9, -36), (-16, -41)), rope=[(-16, -41), (-26, -42), (-33, -30), (-29, -16)], ps=(1, 1, -.03)), f('r', 0, F=far, N=(n, (-10, -38), (-17, -46)), eyes=2, b=-1, step=-.5, rope=[(-17, -46), (-30, -52), (-44, -42), (-44, -26), (-34, -18)], ps=(1, 1, -.08))])
    A['lash_r'] = (0, [f('r', 0, F=far, N=(n, (8, -38), (17, -45)), eyes=2, mouth=1, rope=[(17, -45), (24, -56), (34, -53), (41, -41)], ps=(1, 1, .02)), f('r', 0, F=((3, -34), (-4, -27), (-9, -24)), book=0, N=(n, (9, -30), (19, -27)), eyes=2, mouth=2, b=1, step=1, rope=[(19, -27), (30, -25), (44, -21)], ps=(1, 1, .09)),
                       f('r', 0, F=far, N=(n, (8, -28), (16, -22)), mouth=1, b=.6, step=.6, rope=[(16, -22), (22, -10), (32, -5), (42, -4)], ps=(1, 1, .05))])
    A['toll'] = (0, [f('d', 0, L=bk, R=(r, (18.6, -42), (17, -56)), b=-1, hd=(1, 0), rope=[(17, -80), (17, -56), (19, -34), (23, -20)], sally=(.28, .62), grip=((17, -57),)),
                     f('d', 0, L=(l, (1, -30), (14.6, -40)), R=(r, (19, -42), (16, -56)), book=0, eyes=2, b=-1.6, hd=(-1, 0), rope=[(16, -80), (16, -56), (15, -46), (19, -30), (22, -16)], sally=(.24, .6), grip=((16, -57), (15, -41))),
                     f('d', 0, L=(l, (-4, -24), (12, -26)), R=(r, (20, -30), (15, -34)), book=0, mouth=2, b=3.4, hd=(-1, 1), rope=[(16, -90), (15, -34), (13, -26), (17, -10), (24, 0)], sally=(.48, .75), grip=((15, -34), (12.6, -26)), ps=(1.02, .97, .03))])
    ra = (r, (16, -26), (11, -20)); lf = lambda x, y, lit, k, **z: f('d', 0, L=(l, (x + 3 + k, y + 10), (x, y - 1)), R=ra, book=0, lamp=(x, y, lit), **one, **z)
    A['lamp'] = (0, [lf(-21, -34, 0, 0, hd=(-.6, 0)), lf(-21, -50, 1, 0, eyes=1, b=-.6), lf(-21, -53, 2, 0, eyes=2, mouth=2, b=-1)])
    A['shock'] = (0, [f('d', 0, L=(l, (-18, -40), (-19, -52)), R=(r, (18, -40), (19, -52)), book=0, eyes=3, mouth=3, b=-3, cap=(1, -3, .1), add=lambda p: c_book(p, -26, -20), **one), f('d', 0, L=(l, (-17, -37), (-11, -47)), R=(r, (17, -37), (11, -47)), book=0, eyes=3, mouth=2, cap=(2, -.4, .16), add=lambda p: c_book(p, -26, -3), **one)])
    A['stun'] = (5, [f('d', t, L=(l, (-17, -37), (-11 + S(t), -47)), R=(r, (17, -37), (11 + S(t), -47)), book=0, eyes=0 if t == 3 else 3, mouth=1, b=2, hd=(S(t), 1), cap=(3 + S(t), 0, .2 + S(t) * .04), ps=(1.01, .97, S(t) * .04), add=lambda p: c_book(p, -28, -4), **one) for t in range(4)])
    A['hurt'] = (0, [f('d', 0, L=(l, (-19, -34), (-23, -27)), R=(r, (19, -35), (23, -29)), book=0, eyes=0, mouth=2, b=-1, hd=(-1.4, 0), cap=(-3, -2, -.14), ps=(.98, 1.02, -.08), **one)])
    kl, kr = (l, (-14.5, -27), (-7, -22)), (r, (15, -27), (7, -22)); kn = dict(rope=None, kn=1, cap=None, book=0, add=floor)
    A['fall'] = (6, [f('d', 0, L=(l, (-19, -32), (-22, -24)), R=(r, (19, -33), (22, -25)), book=0, eyes=3, mouth=2, b=1, hd=(1.4, 0), cap=(3, -2, .22), ps=(1, .97, .07), **one), f('d', 0, L=(l, (-17, -28), (-18, -19)), R=(r, (17, -28), (18, -19)), eyes=0, mouth=1, b=10, hd=(0, 1), **kn), f('d', 0, L=kl, R=kr, eyes=0, b=13, hd=(0, 2), **kn)])
    A['beaten'] = (3, [f('d', 0, L=kl, R=kr, eyes=0, b=13 + k, hd=(0, 2 + k * .4), **kn) for k in (0, 1)])
    A['give'] = (3, [f('d', 0, L=(l, (-16, -33), (-19, -43)), R=kr, eyes=e, mouth=m, b=13, hd=(-.6, .4), lamp=(-19, -29 + e * .6, 1), **kn) for e, m in ((1, 0), (0, 0))])
    sheet('sexton_crake', A, 56, 78)


# ------------------------------------------------------------------ The Ringer: a bell-ringer's empty clothes, hung up on four bell-ropes
RINGER = {'w': '#f8ecc8', 'x': '#d4bc98', 'y': '#94787c', 'R': '#d8785c', 'r': '#a84848', 'q': '#682c44', 'g': '#e8b058', 'h': '#b07438', '3': '#7470a0', '4': '#4c4474', '5': '#2c2040', 'k': '#181226', 'a': '#f4ffff', 'b': '#90dcec', 'c': '#4484b0'}
RLINE = {'w': 'y', 'x': '5', 'y': '5', 'R': 'q', 'r': '5', 'q': 'k', 'g': 'q', 'h': '5', '3': '5', '4': 'k', '5': 'k', 'a': 'c', 'b': 'c', 'c': '5'}
R_LIMP = ['..kkkkkkkk...', '.kggggghhqk..', '.kgghhhhhqk..', '..kqqqqqqk...', '..kggghhhk...', '.kgggghhhqk..', '.kgggghhhhqk.', 'kggghhhhhhhk.', 'kgghhhhhhkhhk', 'kghhhhhhqkqhk', 'kgqghqhqqk.kk', 'kgqghqhqk....', 'kgqghqhqk....', 'khqghqqk.....', '.kkghqk......', '...kkk.......']
R_FIST = ['..kkkkkkkk...', '.kggggghhqk..', '.kgghhhhhqk..', '..kqqqqqqk...', '.kggggghhhk..', 'kggggghhhhqk.', 'kgggghhhhhqkk', 'kgghhhhhhqkhk', 'kgkghkghkqhhk', 'kgkghkghkqhqk', 'kqkqqkqqkqqk.', '.kkkkkkkkkk..']


def r_glove(p, x, y, s, fist=0, tied=1):
    """leather glove hung up by its wrist; x,y = the middle of the hand, s = -1 left, 1 right in the picture; mirrored, but lit from the left on both"""
    q = R_FIST if fist else R_LIMP
    if s > 0: q = [''.join(m[::-1] if m[0] not in 'k.' else m for m in re.findall(r'[^k.]+|[k.]+', r[::-1])) for r in q]
    x, y = round(x) - 6, round(y) - 6; p.rows(x, y, q)
    if tied: p.rows(x + 1, y + 2, ['.kwxwxwxyk.', 'kwxyxyxyxyk', '.kkkkkkkkk.'])


def r_cap(p, A, D, k):
    """his cap with its middle at A,D, turned by k"""
    c, s = math.cos(k), sin(k); p.tf = lambda x, y: (A + x * c - y * s, D + x * s + y * c)
    p.fill('k', P((-9.6, 2), (0, .4), (9.6, 2), (8, 5.4), (0, 7), (-8, 5.4)))
    m = p.fill('r', P((-10, 2.6), (-14, -2.4), (-12.4, -7), (-6, -10), (1, -10.4), (8, -9.4), (14, -5.6), (15.4, 0), (11.4, 3.4), (0, 4)))
    p.fill('q', P((3, 6), (6, 0), (12, -3), (15, -7), (18, 0), (12, 6)), m); p.fill('R', P((-12.6, -3), (-11, -6.6), (-5, -9.2), (1, -9.4), (-1.4, -6.4), (-7, -4.4), (-10, -.6)), m)
    p.stroke('q', P((0, -9), (-3, -5), (-3.6, 0)), 1, 1.6, m); p.stroke('q', P((3, -9), (8, -6), (9, -1)), .9, 1.8, m); p.stroke('R', P((3, -6.4), (5, -3)), 2, 1.2, m); p.stroke('w', P((-10.4, -5.6), (-7.4, -7.6)), 1.2, .8, m)
    b = p.stroke('4', P((-10.4, 1), (-5, 3.4), (0, 4), (5, 3.4), (10.4, 1)), 4, None); p.stroke('3', P((-10, .4), (-5, 2.6), (1, 3)), 1.6, 1, b); p.stroke('k', P((-9.6, 3), (0, 6), (9.6, 3)), 1, None, b); p.rows(-1, -12, ['.gg.', 'ghhk', '.hk.'])
    p.tf = None


def r_light(p, x, y, r):
    """the little light, all there ever was of him"""
    p.fill('c', P((x - r - 1.6, y), (x - r * .6, y - r - .8), (x + r * .3, y - r * 1.5 - 1.8, 1), (x + r * .8, y - r - .4), (x + r + 1.6, y), (x, y + r + 1.4))); p.fill('b', P((x - r - .4, y), (x, y - r - .8), (x + r + .4, y), (x, y + r + .4))); p.fill('a', P((x - r + .5, y), (x, y - r + .3), (x + r - .5, y), (x, y + r - .7)))


def ringer(t=0, n=4, L=(-31, 14), R=(31, 14), dx=0, dy=0, tilt=0., hat=(0, 0, 0), glow=1, kick=0., snap=0, slack=0, fist=''):
    """n: ropes that still hold (4 all, 3 = the arm on the right cut, 2 both arms cut, 1 = only the left shoulder). L, R: hands, measured from the collar.
    tilt: of the body; snap 1, 2 = the torn ends fly; fist: 'L', 'R'. The ropes leave the top edge at -31, -13, 13, 31 from the origin."""
    X, Y = 64, 120; p = Pic(128, 128, RINGER, RLINE); ox, oy = X + dx + S(t) * 1.2, Y - 66 + dy + S(t * 2) * .6; ca, sa = math.cos(tilt), sin(tilt)
    B = lambda x, y: (ox + x * ca - y * sa, oy + x * sa + y * ca); hl, hr = (ox + L[0], oy + L[1]), (ox + R[0], oy + R[1])
    def tie(x, q): c_rope(p, [(x, -5), (x + (q[0] - x) * .5 + slack * (4 if x > X else -4), q[1] * .5), q], tail=0, steps=48)  # many steps: with few, a long straight rope loses its twist
    tie(X - 13, B(-13, 3))
    if n > 1: tie(X + 13, B(13, 3))
    # legs: two empty trouser legs, the boots pull them straight; they swing a little after the body
    p.tf = B; v = [S(t - .8 - i * .4) * .9 for i in range(3)]
    for s in (-1, 1):
        k = -tilt * .5 + S(t - .8) * .08 + kick * s; a = (s * 6, 30); D = lambda x, y: (a[0] + x * math.cos(k) - y * sin(k), a[1] + x * sin(k) + y * math.cos(k))
        l = p.fill('4', P(D(-4.4, -4), D(4.4, -4), D(4.8, 8), D(4, 14, ), D(-4, 14), D(-4.8, 8))); p.fill('5', P(D(1.4, -4), D(6, -4), D(6, 16), D(1.8, 16), D(2.6, 8)), l); p.stroke('3', P(D(-3, 2), D(-3.4, 8), D(-2.4, 13)), 1.4, 1, l); p.stroke('5', P(D(-4, 9), D(0, 10.4)), 1, 1, l)
        m = p.fill('h', P(D(-4, 12), D(4, 12), D(4, 16), D(3.4 + s * 1.6, 21), D(s * 2.6, 24.6), D(-3.4 + s * 1.6, 21.4), D(-4, 16))); p.fill('q', P(D(1.6, 11), D(6, 11), D(8, 20), D(3, 26), D(s * 2.4, 25), D(1.8 + s * .8, 19)), m)
        p.stroke('g', P(D(-2.8, 15.6), D(-2.6 + s * 1.2, 20)), 1.8, 1.2, m); p.stroke('k', P(D(-4, 11.6), D(4, 11.6)), 1, None, m); p.stroke('g', P(D(-4, 13), D(1, 13)), 1.2, None, m); p.stroke('q', P(D(-4, 14.6), D(4, 14.6)), 1, None, m)
    # smock: hangs from the belt in deep folds, the hem uneven
    m = p.fill('x', P((-10.6, 22), (10.6, 22), (13.4 + v[0] * .4, 30), (16.6 + v[1], 37.6, 1), (11 + v[1], 36.6), (7.4 + v[1], 40.4, 1), (2.6 + v[1], 37.4), (-1.6 + v[2], 40.8, 1), (-6 + v[2], 37.2), (-10 + v[2], 40, 1), (-12.6 + v[2], 36.8), (-16.6 + v[2], 38.4, 1), (-13.4 + v[0] * .4, 30)))
    for a, b, w in ((7.6, 13.4, 3.4), (2.6, 4.4, 2.6), (-3.4, -5, 2.4), (-8, -12, 1.8)): p.stroke('y', P((a, 26), ((a + b) / 2, 32), (b + v[1], 39)), 1, w, m)
    for a, b, w in ((-10, -14.6, 2.4), (-5.6, -8.4, 2.4), (-.4, -1.4, 2.2)): p.stroke('w', P((a, 28), ((a + b) / 2, 33), (b + v[2], 39)), 1.2, w, m)
    p.fill('y', P((-12, 26, 1), (12, 26, 1), (12, 29.4), (0, 28.6), (-12, 28.4)), m)
    # waistcoat: nobody fills it, the cloth sags between the two shoulder ropes
    m = p.fill('r', P((-6, 1), (-13, 0, 1), (-14.4, 5), (-12.4, 12), (-11.4, 25, 1), (0, 26.4), (11.4, 25, 1), (12.4, 12), (14.4, 5), (13, 0, 1), (6, 1), (0, 4)))
    p.fill('q', P((5.4, 0), (16, -1), (16, 27), (7, 27), (8.6, 17), (6.4, 9)), m); p.fill('R', P((-12.6, .4), (-7, 2), (-6.4, 7), (-9.4, 9), (-13.4, 5)), m); p.stroke('R', P((-10.6, 13), (-9.6, 22)), 2.2, 1.4, m)
    for y in (8, 14.6): p.stroke('q', P((-12, y), (-7.6, y + 5), (-1.4, y + 6.2)), 1, 1.7, m); p.stroke('k', P((12, y), (8, y + 5), (2, y + 6.2)), .9, 1.4, m); p.stroke('R', P((-10.4, y - 1), (-7, y + 3), (-3, y + 4.4)), 1, 1.4, m); p.stroke('r', P((11, y - 1.4), (7.4, y + 3)), 1.2, 1, m)
    p.stroke('q', P((.6, 9), (.8, 17), (.6, 26)), 1.6, None, m)
    b = p.stroke('h', P((-12.2, 24.4), (0, 26), (12.2, 24.4)), 4, None); p.stroke('g', P((-12, 23.4), (-4, 24.8), (1, 24.9)), 1.4, None, b); p.stroke('q', P((-12, 26.4), (0, 28), (12, 26.4)), 1.4, None, b); p.stroke('k', P((-11.4, 22), (0, 23.4), (11.4, 22)), 1, None, m)
    p.rows(-3, 23, ['kgggk', 'gk5hg', 'gkkhg', 'khhhk'])
    for y in (9, 13.4, 17.8): p.rows(-2, round(y) - 1, ['gg', 'hk'])
    # the collar stands open like the rim of a jug and nobody is in it: its back seen from inside, the dark, the band in front
    p.fill('y', P((-8.6, 0), (-7.6, -4.4), (0, -6.2), (7.6, -4.4), (8.6, 0), (0, 3))); p.stroke('x', P((-7.4, -4), (-4, -5.2), (0, -5.6), (4, -5.2), (7.4, -4)), 1.2)
    o = p.fill('k', P((-7, -1.4), (-5, -3.4), (0, -4.2), (5, -3.4), (7, -1.4), (4.6, 1.4), (0, 2.4), (-4.6, 1.4)))
    if glow > 1: p.stroke('4', P((-5, -.4), (0, .8), (5, -.4)), 1.6, None, o)
    b = p.fill('x', P((-9, -3.4, 1), (-6, -.6), (0, 1), (6, -.6), (9, -3.4, 1), (9.6, 1.4), (6, 4), (0, 5.4), (-6, 4), (-9.6, 1.4))); p.stroke('w', P((-8.6, -2), (-5, .4), (0, 1.6)), 1.6, 1, b); p.fill('y', P((4, -2), (12, -5), (12, 5), (3, 7), (5, 2.6)), b)
    p.stroke('q', P((-9.6, 2.6), (-6, 5), (0, 6.4), (6, 5), (9.6, 2.6)), 1.2, None, m); p.rows(-1, 2, ['gh', 'hk'])
    for s, c in ((-1, 'R'), (1, 'r')): z = p.fill(c, P((s * 9.8, 1.6, 1), (s * 5.6, 5, 1), (s * 6.4, 11.6, 1), (s * 11.4, 6.6, 1))); p.stroke('q', P((s * 5.6, 5), (s * 6.4, 11.6), (s * 11.6, 6.6)), 1.1, None, z)
    # sleeves and gloves
    for s, h, F, tied in ((-1, hl, 'L', n > 2), (1, hr, 'R', n > 3)):
        p.tf = None; a = B(s * 13, 5); w = (h[0], h[1] - 4); d = math.dist(a, w); g = max(0, 30 - d) * .35; e = ((a[0] + w[0]) / 2 + s * g, (a[1] + w[1]) / 2 + (4 if w[1] < a[1] + 16 else 0)); z = (a, e, w); O = lambda i, j: P(*[(x + i, y + j) for x, y in z])
        p.stroke('5', P(*z), 11.4, 9, mid=13.4, on='wxyRrqghk345'); u = p.stroke('x', P(*z), 9.6, 7.4, mid=11.6); p.stroke('y', O(2.6, 2.6), 4.4, 3.4, u, mid=6); p.stroke('w', O(-2.2, -2.4), 3, 1.8, u, mid=3.4)
        tx, ty = (w[0] - a[0]) / (d or 1), (w[1] - a[1]) / (d or 1)
        for i, r in ((.3, 3.4), (.62, 4)): c = (a[0] + (e[0] - a[0]) * i * 2, a[1] + (e[1] - a[1]) * i * 2) if i < .5 else (e[0] + (w[0] - e[0]) * (i * 2 - 1), e[1] + (w[1] - e[1]) * (i * 2 - 1)); p.stroke('y', P((c[0] - ty * r - tx * 2, c[1] + tx * r - ty * 2), (c[0], c[1]), (c[0] + ty * r - tx, c[1] - tx * r - ty)), 1.6, .8, u)
        p.fill('5', P(*[B(s * i, j) for i, j in ((9.4, 1), (13, -1.6), (17.6, 1.6), (17, 8), (13, 7), (10, 9))])); q = p.fill('r', P(*[B(s * i, j) for i, j in ((9.6, 1), (13, -.8), (16.8, 2), (16, 6.8), (13, 5.8), (10.4, 7.6))])); p.stroke('R' if s < 0 else 'q', P(B(s * 13 - 2, 1), B(s * 13 - 2.6, 5)), 2.4, 1.4, q)
        q = B(s * 13, .6)
        if n > 1 or s < 0: p.rows(round(q[0]) - 3, round(q[1]) - 3, ['.kwwk.', 'kwxxyk', 'kxykxk', '.kyyk.'])
        r_glove(p, *h, s, F in fist, 0)
        if tied: tie(X + s * 31, (h[0], h[1] - 5)); r_glove(p, *h, s, F in fist)
    # torn ropes: one end above, one still on the clothes
    if snap:
        x, q = {3: (31, hr), 2: (-31, hl), 1: (13, B(13, 3))}[n]; s = 1 if x > 0 else -1
        c_rope(p, [(X + x, -5), (X + x * 1.05, 8), (X + x + s * 6, 15 - snap * 3)]); c_rope(p, [(q[0], q[1] - 4), (q[0] + s * 4, q[1] - 14), (q[0] + s * 11, q[1] - 12 + snap * 4)])
    # the cap floats over the collar, dark and empty inside
    A, D = B(0, -20); A += hat[0]; D += hat[1] + S(t * 2 + 1) * .8; k = tilt + hat[2]; r_cap(p, A, D, k)
    if glow: r_light(p, *B(0, -7.4), [0, 1.7, 2.7, 3.8][glow])
    p.tf = None
    return p


def r_heap(k, light=None):
    """the clothes come down: k 0 falling ... 1 flat on the floor; light: y, radius of the light that leaves them"""
    p = Pic(128, 128, RINGER, RLINE).at(64, 120); h = 1 - k; q = lambda *a: P(*[(x, y - h * u, *c) for x, y, u, *c in a])
    c_rope(p, [(-47, -3), (-40, -7), (-33, -3), (-38, 0), (-45, 0)], steps=30)
    for s in (-1, 1):                       # boots, tipped over outwards
        m = p.fill('h', P((s * 9, -9), (s * 16, -9), (s * 20, -6.6), (s * 27, -4.6), (s * 27.4, -1), (s * 20, 0), (s * 10, -1))); p.fill('q', P((s * 8, -3), (s * 19, -2.4), (s * 29, -2.4), (s * 28, 2), (s * 8, 2)), m); p.stroke('g', P((s * 12, -7.6), (s * 17, -7), (s * 22, -4.8)), 1.8, 1.2, m); p.stroke('k', P((s * 12.6, -10), (s * 12.2, 0)), 1, None, m)
    m = p.fill('x', q((-25, -2, 0), (-22, -7, 6), (-14, -10, 18), (0, -11, 22), (14, -10, 18), (22, -7, 6), (25, -2, 0), (20, 1, 0), (14, -1, 0), (8, 1.4, 0), (1, 0, 0), (-6, 1.6, 0), (-13, -.4, 0), (-20, 1, 0)))
    for a, b, w in ((13, 21, 3.4), (7, 11, 2.8), (-3, -3.4, 2.2), (-10, -16, 2.2)): p.stroke('y', q((a, -8, 14), ((a + b) / 2, -4, 6), (b, 1, 0)), 1.2, w, m)
    for a, b, w in ((-13, -20, 2.4), (-6, -9, 2.4), (2, 4, 2)): p.stroke('w', q((a, -8, 14), ((a + b) / 2, -4, 6), (b, 0, 0)), 1.2, w, m)
    m = p.fill('r', q((-17, -5, 6, 1), (-16, -10, 17), (-11, -14, 24, 1), (-4, -13, 23), (4, -13.6, 23), (12, -14, 24, 1), (16, -10, 17), (17, -5, 6, 1), (9, -3.6, 4), (0, -2.6, 3), (-9, -3.8, 4)))
    p.fill('q', q((6, -15, 26), (20, -14, 24), (20, -3, 3), (9, -2, 3), (11, -7, 10)), m); p.stroke('R', q((-14, -10, 17), (-9, -12.6, 21), (-4, -11.6, 20)), 2.4, 1.4, m)
    for a in (0, 1): p.stroke('q', q((-14, -8 + a * 2.4, 14 - a * 6), (-6, -7 + a * 2, 10 - a * 5), (0, -8.6 + a * 2.4, 12 - a * 6)), 1, 1.8, m); p.stroke('k', q((14, -9 + a * 2.6, 13 - a * 6), (8, -7 + a * 2, 10 - a * 5), (3, -8 + a * 2, 12 - a * 6)), .8, 1.4, m)
    b = p.stroke('h', q((-17, -4.6, 5), (-8, -3.2, 3), (1, -2.4, 3), (9, -3.4, 3), (17, -4.6, 5)), 3.6, None); p.stroke('g', q((-16, -5.6, 5), (-8, -4.2, 3), (1, -3.4, 3)), 1.3, None, b); p.rows(-2, round(-5 - h * 3), ['kgggk', 'gk5hg', 'khhhk'])
    p.fill('y', q((-10, -13, 23), (0, -17, 28), (12, -13, 23), (1, -10.4, 20))); o = p.fill('k', q((-7.6, -13.4, 23), (1, -15.6, 26), (9.4, -13.4, 23), (1, -11.8, 21))); p.stroke('x', q((-9.6, -12.6, 22), (1, -10.6, 19.6), (11.6, -12.6, 22)), 2.6)
    for s in (-1, 1):                       # sleeves and gloves thrown out to the sides
        z = [(s * 14, -9 - h * 20), (s * 22, -9 - h * 22), (s * (29 + k * 3), -4.6 - h * 15)]; O = lambda i, j: P(*[(x + i, y + j) for x, y in z])
        p.stroke('5', O(0, .6), 11, 9, mid=11.6, on='wxyRrqghk345'); u = p.stroke('x', P(*z), 9, 7, mid=9.6); p.stroke('y', O(1, 2.6), 4, 3, u, mid=4.4); p.stroke('w', O(-1, -2.4), 2.6, 1.6, u, mid=3)
        p.stroke('y', P((s * 22 - 2, -13 - h * 22), (s * 21, -8 - h * 21)), 1.6, .8, u)
        x, y = z[-1]; r = ['.kkk....kk..', 'kggwkkkkggk.', 'kghxkgghhhqk', 'kghxkghhhhqk', 'khqykhqqhqk.', '.kkkkkkkqkhk', '........khqk', '.........kk.']; p.rows(round(x) - (9 if s < 0 else 3), round(y) - 4, [v[::-1] for v in r] if s < 0 else r)
    p.at(); r_cap(p, 66 + k * 2, 120 - 19 - h * 34, .24 * k + .06)
    if light: r_light(p, 65, *light)
    return p


def b_ringer():
    """the boss of the Vigil of the Rope: cut loose rope by rope"""
    g = lambda *a, **k: ringer(*a, **k).tidy().edge('k').out(); limp = lambda s, k=0: (s * (17 + k), 33); T = range(4)
    hands = {4: {}, 3: dict(R=limp(1)), 2: dict(L=limp(-1), R=limp(1)), 1: dict(L=(-16, 34), R=(9, 36), tilt=.42, dx=-7, dy=3)}; A = {}
    for n in (4, 3, 2, 1): A['idle%d' % n] = (5, [g(t, n, **{**hands[n], **(dict(tilt=.42 + S(t) * .1) if n == 1 else {})}) for t in T])
    def pose(n, **k): return dict(dict(hands[n], n=n), **k)
    for n in (4, 3, 2, 1):
        A[f'hurt{n}'] = (0, [g(0, **pose(n, tilt=(.42 if n == 1 else 0) - .16, dx=hands[n].get('dx', 0) + 4, dy=-2, hat=(3, -5, .3), glow=3, kick=.25))])
    for n in (3, 2, 1):  # the moment a rope tears
        o = {3: dict(tilt=-.2, dx=-4), 2: dict(tilt=.2, dx=4), 1: dict(tilt=.75, dx=-10, dy=6)}[n]
        A[f'cut{n}'] = (0, [g(0, snap=1, hat=(0, -8, -.3), glow=3, kick=.4, **pose(n, **o)), g(0, snap=2, hat=(2, -3, .2), glow=2, kick=.2, **pose(n, **{k: v * .5 if n > 1 else v * .8 for k, v in o.items()}))])
    up = [((-31, -8), -2), ((-31, -22), -5)]
    A['raise4'] = (0, [g(0, L=h, R=(-h[0], h[1]), dy=d, glow=2 + i, hat=(0, -i * 2, 0)) for i, (h, d) in enumerate(up)])
    A['slam4'] = (0, [g(0, L=(-31, 34), R=(31, 34), dy=4, fist='LR', glow=3, hat=(0, -5, 0), kick=.2), g(0, L=(-31, 47), R=(31, 47), dy=10, fist='LR', glow=2, hat=(0, 3, 0), kick=.3)])
    A['stuck4'] = (5, [g(t, L=(-31, 47 - S(t * 2) * .6), R=(31, 47 - S(t * 2) * .6), dy=10, fist='LR', tilt=S(t) * .07, hat=(S(t) * 2, 2, .15)) for t in T])
    A['raise3'] = (0, [g(0, 3, L=h, R=limp(1, i), dy=d, tilt=-.06 - i * .06, glow=2 + i) for i, (h, d) in enumerate(up)])
    A['slam3'] = (0, [g(0, 3, L=(-31, 34), R=limp(1, 4), dy=4, fist='L', tilt=-.1, glow=3, hat=(0, -5, 0)), g(0, 3, L=(-31, 47), R=limp(1, 0), dy=10, fist='L', tilt=-.16, glow=2, hat=(0, 3, 0), kick=.2)])
    A['stuck3'] = (5, [g(t, 3, L=(-31, 47 - S(t * 2) * .6), R=limp(1), dy=10, fist='L', tilt=-.14 + S(t) * .05, hat=(S(t) * 2, 2, .2)) for t in T])
    A['draw2'] = (0, [g(0, 2, L=(-13, 34), R=(20, 31), dx=8, dy=-2, tilt=-.22, glow=2), g(0, 2, L=(-6, 35), R=(24, 28), dx=16, dy=-6, tilt=-.42, glow=3)])
    A['swing2'] = (0, [g(0, 2, L=(-8, 37), R=(28, 27), dx=9, dy=3, tilt=-.2, glow=3), g(0, 2, L=(-12, 38), R=(30, 24), dy=8, glow=3), g(0, 2, L=(-24, 27), R=(8, 36), dx=-10, dy=3, tilt=.26, glow=3), g(0, 2, L=(-31, 20), R=(4, 36), dx=-17, dy=-5, tilt=.48, glow=2)])
    A['stuck2'] = (5, [g(t, 2, L=(-14, 36), R=(14, 36), dy=12, tilt=S(t) * .2, slack=1, hat=(S(t) * 3, 3, .25)) for t in T])
    A['draw1'] = (0, [g(0, 1, L=(-20, 24), R=(-4, 34), tilt=.2, dx=-8, dy=-3, glow=2), g(0, 1, L=(-12, 20), R=(10, 21), tilt=.1, dx=-10, dy=-8, glow=3, hat=(0, 2, 0))])
    A['whirl1'] = (12, [g(0, 1, L=l, R=r, tilt=q, dx=-9, dy=0, kick=k, glow=3) for l, r, q, k in (((-34, 8), (34, 10), .1, .5), ((-22, 14), (24, 4), .3, .3), ((-9, 20), (10, 18), .42, .1), ((-24, 5), (22, 14), .22, .3))])
    A['stuck1'] = (5, [g(t, 1, L=(-14, 36), R=(6, 38), tilt=.6 + S(t) * .14, dx=-9, dy=12, hat=(-S(t) * 3, 4, .3)) for t in T])
    d = lambda *a: r_heap(*a).tidy().edge('k').out()
    A['fall'] = (8, [g(0, 1, L=(-25, -6), R=(25, -4), dy=6, tilt=.1, kick=.5, hat=(0, -8, .2), glow=3, snap=1), d(0), d(.55), d(1)])
    A['free'] = (6, [d(1, z) for z in ((96, 2.6), (86, 3), (74, 3.2), (60, 3), (44, 2.2), (28, 1.4))]); A['heap'] = (0, [d(1)])
    sheet('ringer', A, 64, 120)


# ------------------------------------------------------------------ the Keeper of the lamp
KEEPER = {'1': '#88b0bc', '2': '#507890', '3': '#38486c', '4': '#262448', 'y': '#f8d078', 'g': '#c08838', 'h': '#744038', 'w': '#ece0c4', 'x': '#ac9890', 'r': '#8c4050', 'a': '#fcfce8', 'b': '#f8e078', 'c': '#e09830', 'k': '#181226'}
KLINE = {'1': '4', '2': '4', '3': 'k', '4': 'k', 'y': 'h', 'g': 'h', 'h': 'k', 'w': '4', 'x': '4', 'r': 'k', 'a': 'c', 'b': 'c', 'c': 'h'}
K_FIST = ['..kkkkk..', '.kwwwwxk.', 'kwwwwwxxk', 'kwwkwxkxk', 'kwxkwxkxk', 'kxxkxxkxk', '.kkkkkkk.']
K_OPEN = ['..kkkkk..', '.kwwwxxk.', 'kwwwwwxk.', 'kwwwwwxxk', 'kwwwwxkxk', 'kwkwxkkk.', 'kwkwxk...', 'kxkxxk...', '.k.kk....']


def k_glove(p, x, y, s, form):
    """form: fist, open (fingers down), up; s = -1 left, 1 right in the picture; lit from the left on both"""
    q = K_FIST if form == 'fist' else K_OPEN
    if form == 'up': q = q[::-1]
    if s > 0: q = [''.join(m[::-1] if m[0] not in 'k.' else m for m in re.findall(r'[^k.]+|[k.]+', r[::-1])) for r in q]
    p.rows(round(x) - 4, round(y) - (3 if form == 'fist' else 4), q)


def k_arm(p, a, h, s, form, bend=1.):
    """sleeve from the shoulder a to the hand h, wide at the cuff, with a brass edge"""
    d = math.dist(a, h); g = max(0, 24 - d) * .42 * bend; e = ((a[0] + h[0]) / 2 + s * g, (a[1] + h[1]) / 2 + (3 if h[1] < a[1] + 14 else 0)); l = math.dist(e, h) or 1; u, v = (h[0] - e[0]) / l, (h[1] - e[1]) / l
    w = (h[0] - u * 3.6, h[1] - v * 3.6); z = (a, e, w); O = lambda i, j: P(*[(x + i, y + j) for x, y in z])
    p.stroke('4', P(*z), 9.6, 13.4, mid=11.4); m = p.stroke('2', P(*z), 7.6, 11.4, mid=9.4); p.stroke('3', O(2, 2.2), 3.6, 5.6, m, mid=4.6); p.stroke('1', O(-1.8, -2), 2, 2.4, m, mid=2.4)
    p.stroke('4', P((e[0] + s * 1, e[1] + 3), (e[0] - s * 1.4, e[1] - .6)), 1.5, .8, m)
    c = lambda i, j: (w[0] + u * i - v * j, w[1] + v * i + u * j)
    q = p.stroke('g', P(c(-1.2, -5.8), c(-.4, 0), c(-1.2, 5.8)), 2.8, None); p.stroke('y', P(c(-1.6, -5.4 if -v < 0 else 5.4), c(-.9, 0)), 1.4, None, q)
    k_glove(p, *h, s, form)


def k_pole(p, h, a):
    """his long pole with the snuffer that hangs from the hook"""
    ux, uy = sin(a), -math.cos(a); T = lambda i, j=0: (h[0] + ux * i - uy * j, h[1] + uy * i + ux * j)
    p.stroke('k', P(T(-24), T(36)), 4.6); p.stroke('h', P(T(-23.6), T(36)), 2.6); p.stroke('g', P(T(-23.4, -.6), T(36, -.6)), 1.3)
    p.stroke('k', P(T(-26), T(-20)), 5); p.stroke('g', P(T(-25.4), T(-21)), 3); p.stroke('k', P(T(28), T(32)), 5.4); p.stroke('y', P(T(29), T(31)), 3.4)
    p.stroke('k', P(T(33), T(39, .4), T(42, 4), T(39.6, 8), T(35.6, 8)), 4, 3.4); p.stroke('g', P(T(34), T(39, .4), T(42, 4), T(39.6, 8), T(36.4, 8)), 2.2, 1.6); p.stroke('y', P(T(38, .2), T(41, 2.6)), 1.2)
    x, y = T(36, 8.4); p.rows(round(x) - 4, round(y) - 1, ['...kkk...', '...kyk...', '..kyghk..', '..kyghk..', '.kyyghhk.', '.kygghhk.', 'kyygghhhk', 'kkkkkkkkk'])


def k_lantern(p, x, y, q, v='d', glow=2, shut=0, crack=0):
    """the lantern he has for a head; x,y = the middle of its foot, q = tilt"""
    c, s = math.cos(q), sin(q); p.tf = lambda i, j: (x + i * c - j * s, y + i * s + j * c)
    p.fill('k', P((-11, 1), (-12.4, -4), (-13, -19), (-15, -20), (-13, -24), (13, -24), (15, -20), (13, -19), (12.4, -4), (11, 1), (0, 4)))
    # the glass is wider at the top; the light in it is a flame and not a lamp
    m = p.fill(('4', 'c', 'c', 'b')[glow], P((-8.4, -2, 1), (-10.4, -17.6, 1), (10.4, -17.6, 1), (8.4, -2, 1)))
    if glow:
        r = (0, .62, .92, 1.06)[glow]; F = lambda *z: P(*[(i * r, -8.6 + (j + 8.6) * r, *k) for i, j, *k in z])
        if glow == 1: p.fill('h', P((-12, -20), (12, -20), (12, 0), (-12, 0)), m); p.fill('c', F((-7, -8), (0, -18), (7, -8), (0, 0)), m)
        p.fill('b' if glow < 3 else 'a', F((-6, -6.4), (-4.6, -11), (-1.6, -13), (.6, -17.4, 1), (3, -13), (5.6, -10), (6, -6), (3, -2.4), (-3, -2.4)), m); p.fill('a', F((-3.2, -5.8), (-2, -9), (.4, -12.6, 1), (3, -8.6), (3, -5.4), (0, -3.4)), m)
    else: p.stroke('3', P((-7, -15), (-6, -6)), 1.6, 1, m); p.stroke('2', P((-3, -15), (-5, -9)), 1, None, m); p.rows(-1, -5, ['kk', 'hh'])
    if shut:
        n = 15.6 * shut; z = p.fill('g', P((-10.8, -17.8, 1), (10.8, -17.8, 1), (10.4 - n * .12, -17.8 + n, 1), (-10.4 + n * .12, -17.8 + n, 1)), m); i = 0
        while i < n: p.stroke('y', P((-10, -17.2 + i), (1, -17.2 + i)), 1, None, z); p.stroke('h', P((-10.6, -15.4 + i), (10.6, -15.4 + i)), 1.2, None, z); i += 3.4
        p.fill('h', P((6.4, -19, 1), (12, -19, 1), (12, 0, 1), (6, 0, 1)), z, on='yg')
    for a in ((-9, 9) if v != 'u' else (-9, 0, 9)): p.stroke('k', P((a * .92, -1.6), (a * 1.13, -18)), 3.2, None, on='kabch4gy32'); p.stroke('g' if a < 5 else 'h', P((a * .92, -1.8), (a * 1.13, -18)), 1.5)
    if v == 'u' and not shut: p.fill('k', P((-3.6, -13, 1), (3.6, -13, 1), (3.6, -6, 1), (-3.6, -6, 1))); p.fill('g', P((-2.6, -12, 1), (2.6, -12, 1), (2.6, -7, 1), (-2.6, -7, 1))); p.rows(-1, -11, ['yh', 'kk'])
    # foot
    b = p.fill('g', P((-10.6, -2.6), (0, -1.4), (10.6, -2.6), (10, 1), (6, 2.8), (0, 3.4), (-6, 2.8), (-10, 1))); p.fill('h', P((4, -3), (12, -4), (12, 5), (-3, 5), (3, 2)), b); p.stroke('y', P((-9.8, -1.4), (-4, -.2), (2, 0)), 1.4, None, b)
    # roof in three steps, vents under the top one, a ring to carry it by
    p.stroke('k', P((-3, -31), (-3.6, -35), (0, -37.4), (3.6, -35), (3, -31)), 3.6); p.stroke('g', P((-3, -31), (-3.4, -34.8), (0, -36.8), (3.4, -34.8), (3, -31)), 1.6); p.stroke('y', P((-3.2, -33), (-2.4, -36), (0, -36.8)), 1.3)
    p.fill('k', P((-14.4, -17.6), (-13, -21.6), (-8, -24), (-6.4, -29), (0, -32.6), (6.4, -29), (8, -24), (13, -21.6), (14.4, -17.6), (0, -15)))
    b = p.fill('g', P((-13.4, -18), (-12, -20.8), (-6, -23), (6, -23), (12, -20.8), (13.4, -18), (0, -16))); p.fill('h', P((3, -24), (14, -24), (15, -15), (-2, -15), (4, -18)), b); p.stroke('y', P((-12.2, -19), (-9, -21), (-3, -21.8)), 1.8, 1, b); p.stroke('k', P((-12.6, -17.2), (0, -15.4), (12.6, -17.2)), .8, None, b)
    b = p.fill('g', P((-7, -22.4), (-6, -27.6), (-3, -30.4), (0, -31.6), (3, -30.4), (6, -27.6), (7, -22.4), (0, -21.4))); p.fill('h', P((1.6, -32), (8, -30), (8, -20), (0, -20), (2.6, -25)), b); p.stroke('y', P((-5, -25.6), (-4, -28.4), (-1, -30.4)), 1.7, 1, b)
    for a in (-4, 0, 4): p.stroke('b' if glow > 2 else 'c' if glow == 2 else 'k', P((a, -25.4), (a * 1.1, -23)), 1.7)
    if crack: p.stroke('k', P((3, -17, 1), (0, -12.6, 1), (4, -9.4, 1), (.6, -5.4, 1), (2.6, -2.4, 1)), 1.4); p.stroke('k', P((0, -12.6, 1), (-5, -10, 1), (-6, -6, 1)), 1.1); p.stroke('k', P((4, -9.4), (7.6, -8)), 1)
    p.tf = None


def lampkeeper(t=0, v='d', L=(-13, 22), R=(17, 12), pole=.06, dx=0, dy=0, lean=0, sway=0, glow=2, shut=0, head=(0, 0, 0), crack=0, sink=0, over=0, flare=0):
    """a lamplighter's long coat with a great lantern where the head should be; nobody is in it. v: d u r. L, R: hands from the neck, pole: its angle in
    the right hand (0 upright, clockwise; None = gone). glow 0 out .. 3 blazing, shut 0..1 shutters, sink 0..1 the coat goes down, over: hands before the glass."""
    X, Y = 72, 104; p = Pic(144, 120, KEEPER, KLINE); nx, ny = X + dx + lean, Y - 45 + dy + S(t) * 1.4 + sink * 26; side = v == 'r'; hl, hr = (nx + L[0], ny + L[1]), (nx + R[0], ny + R[1])
    lit = glow > 1 and shut < 1; H = Y - 1 + dy * .4 - ny
    if flare:
        for k in range(12):
            a = k * pi / 6 + .26; f = flare * (1 if k % 2 else .55); u, w = sin(a), -math.cos(a); C = (nx + head[0], ny - 15 + head[1]); e = max(2, C[1] + w * (22 + f)); p.stroke('b', P((C[0] + u * 18, C[1] + w * 22), (C[0] + u * (18 + f), e)), 3.6 if k % 2 else 2.8, 1.2)
    if sink > .3:
        k_heap(p, nx, ny, Y, sink); c = min(ny, Y - 19)
        for s, h in ((-1, hl), (1, hr)): k_arm(p, (nx + s * 9, min(c + 9, Y - 9)), (h[0] + s * 5, min(h[1], Y - 4)), s, 'open')
        p.tf = lambda x, y: (nx + x, c + y * .84); k_cape(p, v, lit); p.tf = None
    else:
        # body space: 0,0 = neck, 44 = floor; the hem trails behind the way he moves
        B = lambda x, y: (nx + x - (lean * .8 + sway * 4.4) * max(0, y / 44) ** 1.6, ny + y * H / 44); W = [S(t + i * 1.2) * 1.1 for i in range(4)]
        if v == 'u' and pole is not None: k_pole(p, hr, pole)
        if v == 'u':
            for s, h in ((-1, hl), (1, hr)): k_arm(p, (nx + s * 11, ny + 8), h, s, 'fist' if s > 0 and pole is not None else 'up' if h[1] < ny + 5 else 'open')
        if side: k_arm(p, (nx + 3, ny + 8), hl, -1, 'up' if hl[1] < ny + 5 else 'open', .4)
        p.tf = B; (k_coat_r if side else k_coat)(p, v, W, lit)
        if not side and v == 'd' and not over:
            p.tf = None
            if pole is not None: k_pole(p, hr, pole)
            for s, h in ((-1, hl), (1, hr)): k_arm(p, (nx + s * 11, ny + 8), h, s, 'fist' if s > 0 and pole is not None else 'up' if h[1] < ny + 5 else 'open')
        if side:
            p.tf = None
            if pole is not None: k_pole(p, hr, pole)
            k_arm(p, (nx - 1, ny + 9), hr, 1, 'fist' if pole is not None else 'open', -.5)
        p.tf = B; k_cape(p, v, lit); p.tf = None
    k_lantern(p, nx + head[0], ny - 2 + head[1], head[2] + lean * .02, v, glow, shut, crack)
    if over:
        for s, h in ((-1, hl), (1, hr)): k_arm(p, (nx + s * 12, ny + 9), h, s, 'up')
    return p


def k_coat(p, v, W, lit):
    """the coat from the front or the back, down to the torn tails"""
    p.fill('4', P((-13, 30), (13, 30), (14, 41), (6, 42.6), (0, 41.6), (-6, 42.6), (-14, 41)))
    if v == 'd': p.fill('r', P((-6, 28), (6, 28), (9, 41), (4, 41.4), (0, 34), (-4, 41.4), (-9, 41)))
    for s in (-1, 1):
        b, c, d, e = W if s < 0 else W[::-1]; q = 2.2 if v == 'd' else 0
        m = p.fill('2', P((s * -.4, 6, 1), (s * 11, 6), (s * 11.4, 16), (s * 10.6, 25), (s * 14.6, 33), (s * 20 + b, 42.6, 1), (s * 15.6 + b, 41), (s * 13.4 + c, 44.4, 1), (s * 9.4 + c, 41.4), (s * (5 + q) + d, 44.6, 1), (s * (1 + q) + d, 40, 1), (s * (.4 + q * .6), 34), (s * -.4, 27, 1)))
        if s < 0:
            p.stroke('1', P((-9, 26), (-12.4, 34), (-17 + b, 41)), 1.4, 3, m); p.stroke('1', P((-9.4, 9), (-9.6, 16), (-8.4, 23)), 2, 1.4, m); p.stroke('3', P((-6, 27), (-8.4, 35), (-11.6 + c, 43)), 1.2, 3.4, m); p.stroke('3', P((-2, 28), (-3.4, 36), (-4.4 + d, 43)), 1, 2.2, m)
        else:
            p.fill('3', P((5, 5), (13, 5), (13, 25), (17, 33), (24, 45), (12, 46), (9, 35), (5.4, 26), (7, 16)), m); p.stroke('4', P((8.4, 26), (12, 35), (15 + b, 43)), 1, 3, m); p.stroke('4', P((3.6, 27), (5.4, 35), (8 + c, 43)), 1, 2.4, m)
        p.stroke('4', P((s * 3.4, 26), (s * 9, 26.4), (s * 12, 28)), 1.6, 1, m)
    if v == 'd':
        p.stroke('4', P((.4, 6), (.4, 28)), 1.7); p.stroke('g', P((-2.8, 30), (-4 + W[2], 41)), 1.2)
        for y in (18, 22): p.rows(-5, y, ['yg', 'gh']); p.rows(3, y, ['yg', 'hh'])
    else: p.stroke('4', P((0, 20), (.2, 30), (W[2] * .6, 43)), 1.4, 2.8); p.stroke('1', P((-2, 30), (-2.6, 39)), 1, 1.6)
    b = p.stroke('h', P((-11, 25.4), (0, 27.2), (11, 25.4)), 3.8, None); p.stroke('g', P((-11, 24.8), (0, 26.6), (6, 26)), 1.8, None, b); p.stroke('k', P((-11, 27.6), (0, 29.4), (11, 27.6)), 1.1, None)
    if v == 'd': p.rows(-3, 24, ['kkkkkk', 'kyyggk', 'kykkhk', 'kyghhk', 'kkkkkk']); p.rows(-11 + W[1] * .5, 28, ['.kyk...', 'kykhk..', '.kykkk.', '.kgkyhk', '.kgkghk', '.kghkgk', '..kkkhk', '.....k.'])
    else: p.rows(-5, 23, ['yg', 'hk']); p.rows(4, 23, ['yg', 'hk'])


def k_coat_r(p, v, W, lit):
    """the coat from the side, he looks to the right: the front edge falls straight, the tails stream out behind"""
    a, b, c, d = W
    p.fill('4', P((-8, 28), (9, 28), (11, 41), (2, 42.6), (-9, 41))); p.fill('r', P((3, 29), (8, 28), (11.6, 41), (6, 41.6)))
    m = p.fill('2', P((-6, 5), (6, 5), (8.4, 14), (8, 25), (9.4, 33), (10.4 + d, 43.6, 1), (6 + d, 41), (3 + c, 44.4, 1), (-1.6 + c, 41), (-5.4 + b, 44.2, 1), (-9.4 + b, 40.4), (-16 + a, 42.4, 1), (-12.6, 33), (-8.4, 25), (-9, 14)))
    p.fill('3', P((3, 5), (10, 5), (10, 25), (12, 45), (6, 45), (4, 34), (2, 26), (4.6, 16)), m); p.stroke('1', P((-7, 9), (-7.2, 16), (-6, 23)), 2, 1.4, m); p.stroke('1', P((-6.6, 27), (-9.4, 34), (-13 + a, 41)), 1.4, 2.8, m)
    p.stroke('3', P((-3, 27), (-5.4, 35), (-8 + b, 43)), 1.2, 3, m); p.stroke('4', P((1, 27), (.6, 35), (0 + c, 43)), 1, 2.4, m); p.stroke('1', P((-.8, 29), (-2.6, 38)), 1, 1.6, m); p.stroke('4', P((-7, 26.6), (7, 26.6)), 1.4, None, m)
    p.stroke('g', P((8, 28), (8.8, 34), (9.4 + d, 41)), 1.1, None, m); p.rows(5, 18, ['yg', 'hh']); p.rows(5, 22, ['yg', 'hh'])
    b = p.stroke('h', P((-8, 25.2), (0, 26.6), (8, 25.2)), 3.8, None); p.stroke('g', P((-8, 24.6), (0, 26), (4, 25.6)), 1.8, None, b); p.stroke('k', P((-8, 27.4), (0, 28.8), (8, 27.4)), 1.1, None); p.rows(4, 23, ['kkkk', 'kygk', 'kykk', 'kghk', 'kkkk'])
    p.rows(-6 + W[1] * .5, 28, ['.kyk...', 'kykhk..', '.kykkk.', '.kgkyhk', '.kgkghk', '.kghkgk', '..kkkhk', '.....k.'])


def k_heap(p, nx, ny, Y, k):
    """the empty coat folds up on the floor; k .45 half down ... 1 flat"""
    w = 15 + k * 10; t = min(ny + 9, Y - 13); q = lambda *a: P(*[(nx + x * w, t + (Y - t) * y, *c) for x, y, *c in a])
    m = p.fill('2', q((-.44, 0), (.44, 0), (.66, .36), (1, .72), (1.24, .9), (1.2, 1.04, 1), (.84, .96), (.6, 1.1, 1), (.26, 1), (-.02, 1.12, 1), (-.32, 1), (-.62, 1.1, 1), (-.86, .97), (-1.22, 1.05, 1), (-1.2, .88), (-.98, .7), (-.66, .36)))
    p.fill('3', q((.2, -.1), (1.4, .2), (1.5, 1.2), (.5, 1.2), (.46, .7), (.2, .4)), m)
    for a, b, c, u in ((-.3, -.5, '3', 3), (-.02, -.06, '3', 2.6), (.3, .56, '4', 3.4), (.5, .95, '4', 2.6)): p.stroke(c, q((a, .1), ((a + b) / 2, .6), (b, 1.1)), 1, u, m)
    for a, b in ((-.5, -.9), (-.16, -.3), (.12, .22)): p.stroke('1', q((a, .2), ((a + b) / 2 - .04, .6), (b, .98)), 1.4, 2.4, m)
    z = p.stroke('4', q((-.94, .74), (-.5, .62), (0, .74), (.5, .6), (.94, .74)), 1.4, None, m)
    b = p.stroke('h', q((-.7, .5), (-.3, .56), (.1, .5), (.62, .56)), 3.4, None, m); p.stroke('g', q((-.7, .47), (-.3, .52), (.1, .46)), 1.5, None, b)
    p.rows(round(nx - w * .8), Y - 6, ['.kyk...', 'kykhk..', '.kykkkk', '.kgkyhk', '.kghkgk', '..kk.k.'])


def k_cape(p, v, lit):
    """two short capes over the shoulders and the brass ring the lantern stands in"""
    f = .74 if v == 'r' else 1; Q = lambda *a: P(*[(x * f, y, *c) for x, y, *c in a])
    p.fill('k', Q((-6, -1), (-14, 3), (-19, 11), (-19.4, 17), (-9, 19.6), (0, 20.8), (9, 19.6), (19.4, 17), (19, 11), (14, 3), (6, -1)))
    m = p.fill('2', Q((-6, 0), (-13.4, 4), (-18, 11), (-18.6, 16.4, 1), (-13, 16.6), (-8.6, 19, 1), (-4, 18), (0, 20, 1), (4, 18), (8.6, 19, 1), (13, 16.6), (18.6, 16.4, 1), (18, 11), (13.4, 4), (6, 0)))
    p.fill('3', Q((3, 8), (20, 4), (21, 20), (5, 21), (7, 14)), m); p.stroke('1', Q((-16.6, 14), (-15, 8), (-11, 5)), 2.6, 1.4, m)
    for x in (-9, 0, 9): p.stroke('4', Q((x * .8, 9), (x, 19)), 1, 1.8, m)
    p.stroke('g', Q((-18.4, 15.8), (-13, 16), (-8.6, 18.2), (-4, 17.2), (0, 19.2), (4, 17.2), (8.6, 18.2)), 1.1, None, m); p.stroke('h', Q((8.6, 18.2), (13, 16), (18.4, 15.8)), 1.1, None, m)
    p.fill('k', Q((-6, -1), (-12, 3), (-14.6, 10), (-7, 12.6), (0, 13.6), (7, 12.6), (14.6, 10), (12, 3), (6, -1)))
    m = p.fill('2', Q((-6, 0), (-11, 3), (-13.6, 9.4, 1), (-9, 9.8), (-6, 12, 1), (0, 11.4), (6, 12, 1), (9, 9.8), (13.6, 9.4, 1), (11, 3), (6, 0)))
    p.fill('3', Q((3, 4), (14, 1), (16, 14), (3, 14), (6, 9)), m); p.stroke('1', Q((-12, 7.6), (-9.6, 3.6), (-5, 2.4)), 2.8, 1.6, m); p.stroke('4', Q((-5, 5), (-6, 12)), 1, 1.6, m); p.stroke('4', Q((5, 5), (6, 12)), 1, 1.6, m)
    if lit: p.stroke('c', Q((-10.4, 3.6), (-7, 2.4), (0, 4), (7, 2.4), (10.4, 3.6)), 1.6, None, m); p.stroke('b', Q((-9, 2.8), (-5, 2.4)), 1.2, None, m)
    b = p.fill('g', Q((-8, -1), (0, .6), (8, -1), (8.4, 1.4), (0, 4), (-8.4, 1.4))); p.stroke('y', Q((-7.6, .4), (-3, 1.8), (1, 2)), 1.2, None, b); p.fill('h', Q((4, -1), (9, -2), (9, 4), (1, 5)), b)


def b_lamp_keeper():
    """the boss of the Vigil of the Lamp"""
    from bosses import faint
    g = lambda *a, **k: lampkeeper(*a, **k).tidy().edge('k').out(); T = range(4); A = {}
    R = {'d': {}, 'u': dict(L=(-14, 20), R=(17, 12)), 'r': dict(L=(4, 20), R=(13, 13), pole=.12)}
    for v in 'dur':
        A['idle_' + v] = (5, [g(t, v, **R[v]) for t in T])
        A['move_' + v] = (6, [g(t, v, **{**R[v], 'lean': 5 if v == 'r' else 0, 'sway': 1.4 if v == 'r' else S(t) * .8, 'dy': -2, 'pole': .34 if v == 'r' else .16}) for t in T])
    A['wind_sweep'] = (0, [g(0, L=(-4, 14), R=(-9, 13), pole=-1., lean=-3, dy=1), g(0, L=(-9, 10), R=(-14, 11), pole=-1.5, lean=-6, dy=2, sway=-1, glow=3)])
    A['sweep'] = (0, [g(0, L=(-2, 18), R=(4, 20), pole=-2.5, sway=-2, glow=3), g(0, L=(4, 18), R=(14, 18), pole=2.4, lean=4, sway=1, glow=3), g(0, L=(4, 12), R=(18, 9), pole=1.5, lean=6, sway=2, glow=3), g(0, L=(-12, 20), R=(17, 8), pole=.7, lean=2, sway=1)])
    A['close'] = (0, [g(0, L=(-12, 6), R=(15, 12), shut=.5), g(0, L=(-11, 2), R=(15, 12), shut=1, dy=2, head=(0, 2, 0)), g(0, L=(-11, 2), R=(15, 12), shut=1, dy=3, head=(-1, 2, -.06))])
    A['blaze'] = (0, [g(0, L=(-18, 2), R=(18, 2), glow=3, dy=-3, head=(0, -2, 0), flare=9), g(0, L=(-19, -2), R=(19, 0), glow=3, dy=-4, head=(0, -3, 0), flare=20), g(0, L=(-19, 0), R=(19, 1), glow=3, dy=-3, head=(0, -2, 0), flare=13)])
    A['snuff'] = (0, [g(0, L=(-10, 12), R=(12, 2), pole=.1, dy=-2, head=(-1, 0, -.1)), g(0, L=(-6, 2), R=(9, -5), pole=0, dy=-5, head=(-2, 0, -.16), glow=1), g(0, L=(-4, 8), R=(12, 8), pole=.9, lean=3, glow=1)])
    A['held'] = (6, [g(t, L=(-6 + k, -7), R=(7 + k, -12), over=1, pole=None, dy=4, glow=3, head=(k, 1, k * .05), lean=-k, sway=k * .4) for t, k in ((0, -1), (1.5, 1), (3, -1), (4.5, 1))])
    A['hurt'] = (0, [g(0, L=(-19, 6), R=(20, 6), pole=.8, lean=-4, dy=-3, head=(-3, -2, -.3), glow=1, sway=-1.5)])
    A['fall'] = (0, [g(0, L=(-18, 2), R=(18, 0), pole=None, dy=-2, head=(-1, -5, -.25), glow=3, crack=1), g(0, L=(-14, 12), R=(15, 12), pole=None, sink=.45, head=(1, -1, .15), glow=2, crack=1), g(0, L=(-17, 13), R=(18, 13), pole=None, sink=.85, head=(3, 1, .3), glow=1, crack=1)])
    A['out'] = (0, [g(0, L=(-19, 12), R=(20, 12), pole=None, sink=1, head=(4, 3, .34), glow=0, crack=1)])
    sheet('lamp_keeper', A, 72, 104)
    sheet('lamp_keeper_faint', {k: (f, [faint(i) for i in q]) for k, (f, q) in A.items() if k not in ('held', 'hurt', 'fall', 'out')}, 72, 104)


# ------------------------------------------------------------------ the Undertow
SEA = {'1': '#a0e0dc', '2': '#50b0c0', '3': '#2c7ca0', '4': '#1e4c7c', '5': '#182850', 'w': '#f4fcf4', 'v': '#b0d0e0', 'a': '#fffce0', 'b': '#f8d060', 'c': '#d08030', 'h': '#a87048', 'i': '#643c3c', 'k': '#181226'}
SLINE = {'1': '4', '2': '5', '3': '5', '4': 'k', '5': 'k', 'w': '4', 'v': '5', 'a': 'c', 'b': 'i', 'c': 'k', 'h': 'k', 'i': 'k'}


def u_froth(p, line, w=4., t=0, seed=0, up=1., inside=None):
    """foam along a line: one ragged mass, its lobes of very different sizes, the shadow on the side away from the light; up: how far the lobes stand out"""
    q = curve([(x, y, 0) for x, y in line], False, 10); d = [0.]
    for a, b in zip(q, q[1:]): d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(s):
        s = min(max(s, 0), d[-1]); i = next(i for i in range(1, len(d)) if d[i] >= s or i == len(d) - 1); a, b = q[i - 1], q[i]; l = d[i] - d[i - 1] or 1
        k = (s - d[i - 1]) / l; return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, (b[1] - a[1]) / l, -(b[0] - a[0]) / l
    size = (9, 5, 12, 7, 4, 10, 6, 13, 5, 8); o, u, cut = [], [], []; s = 0.; i = seed
    while s < d[-1] - 1:
        n = min(size[i % 10], d[-1] - s); e = min(s, d[-1] - s, 12) / 12 * .6 + .4; r = (w * .55 + n * .34 * up + S(t + i * 1.7) * .7) * e
        x, y, nx, ny = at(s); o.append((x + nx * w * .3 * e, y + ny * w * .3 * e, 1)); cut.append((x, y, nx, ny, e))
        for k, f in ((.22, .82), (.52, 1.), (.82, .8)): x, y, nx, ny = at(s + n * k); o.append((x + nx * r * f, y + ny * r * f))
        s += n; i += 1
    s = 0.; i = seed + 4
    while s < d[-1] - 1:
        n = min(size[i % 10] * 1.1, d[-1] - s); e = min(s, d[-1] - s, 12) / 12 * .6 + .4; r = (w * .3 + n * .22 + S(t + i) * .5) * e
        x, y, nx, ny = at(s); u.append((x - nx * w * .2 * e, y - ny * w * .2 * e, 1)); x, y, nx, ny = at(s + n * .5); u.append((x - nx * r, y - ny * r)); s += n; i += 1
    m = p.fill('w', P(*o, (*at(d[-1])[:2], 1), *u[::-1]), inside); sh = m.copy(); sh[:-2, :-1] &= m[2:, 1:]; sh[-2:] = False
    p.a[m & ~sh] = 'v'
    for x, y, nx, ny, e in cut[1:]: p.stroke('v', P((x + nx * w * .4, y + ny * w * .4), (x - nx * w * .1 + .8, y - ny * w * .1 + .6)), 1.2, .8, m)
    return m


def u_lantern(p, x, y, s, eyes):
    """a ferry lantern that looks: its roof is the brow (falls towards the middle), s -1 left, 1 right; eyes 0 out, 1 shut, 2 lit, 3 flaring"""
    x, y = round(x), round(y); f = lambda *a: P(*[(x + s * q[0], y + q[1], *q[2:]) for q in a])
    if eyes > 1:                                # its light on the water round it
        r = 9.5 if eyes > 2 else 7.4; p.fill({'5': '4', 'k': '5'}, P(*[(x + math.cos(i * pi / 4) * r, y + .5 + sin(i * pi / 4) * (r + 1)) for i in range(8)]))
    p.fill('k', f((-6, -5, 1), (6.4, -8, 1), (6, 6), (5, 8.4, 1), (-4, 8.4, 1), (-5.4, 6)))
    g = p.fill('5' if not eyes else 'i' if eyes == 1 else 'b', f((-4.4, -4, 1), (4.6, -6, 1), (4.4, 5, 1), (-3.8, 5, 1)))
    if eyes > 1:
        p.fill('c', f((2.8, -8, 1), (6, -8, 1), (6, 6, 1), (2.6, 6, 1)) if s > 0 else f((-6, -8, 1), (-2.8, -8, 1), (-2.4, 6, 1), (-6, 6, 1)), g); p.fill('a', P((x - 1.5, y - 3.2), (x + 1, y - 3), (x + 1.8, y), (x + .8, y + 3), (x - 1.6, y + 3), (x - 2.6, y)) if eyes == 2 else P((x - 2, y - 4.4), (x + 1.8, y - 4.4), (x + 3, y), (x + 1.6, y + 4.4), (x - 2, y + 4.4), (x - 3.4, y)), g)
        p.stroke('k', P((x, y - 1.6), (x, y + 1.8)), 1.7, 1.5, g)
    elif eyes == 1: p.stroke('c', f((-3.6, 2, 1), (4, 1, 1)), 1.6, None, g)
    m = p.fill('h', f((-6.4, -2.6, 1), (-4.6, -5.6), (0, -8), (5, -9.6), (7, -7, 1), (0, -4.6))); p.fill('i', f((-7, -1, 1), (8, -5.4, 1), (8, -8, 1), (0, -5.8), (-6, -3.8, 1)), m)
    p.stroke('h', f((-4, 6.4, 1), (4.6, 6.4, 1)), 2, None); p.stroke('i', f((-4, 7.4, 1), (4.6, 7.4, 1)), 1)


def undertow(t=0, h=1.0, lip=0, mouth=0, eyes=2, dx=0, swirl=0, droop=0, spray=0, eat=0, seed=0):
    """the wave that took the ferry: h height, lip how far the crest has fallen over the face, mouth the whirl, eyes 0 out .. 3 flaring"""
    p = Pic(144, 112, SEA, SLINE); X, Y = 72 + dx, 100; f = 1 + (1 - h) * .1; b = S(t) * 1.4 * h
    q = lambda *a: P(*[(X + x * f, Y - u * h - b * u / 80, *c) for x, u, *c in a])
    CR = [(-46, 32), (-45, 48), (-37, 63), (-22, 75), (-4, 81), (15, 80), (32, 72), (43, 58), (46, 40)]
    if lip < 0: CR = [(x * (1 - lip * .5), u) for x, u in CR]
    if spray: u_drops(p, [(X + s * (44 + 17 * spray + i * 5), Y - (10 + i * 9) * spray + i * 2, 2.6 - i * .4, s, -.9 + spray * .5) for s in (-1, 1) for i in range(3)])
    body = p.fill('3', q((-63, -2, 1), (-60, 9), (-53, 24), *CR, (52, 26), (59, 10), (63, -2, 1)))
    # the water is drawn up from the floor into the crest, in long streams
    for i, x, m, e, u, c, w in ((0, -59, -52, -42, 46, '2', 6), (1, -50, -45, -36, 60, '2', 5), (2, -55, -48, -40, 52, '1', 2.2), (3, -44, -40, -33, 62, '4', 3), (4, -38, -37, -30, 60, '2', 3), (5, 60, 53, 44, 48, '4', 7), (6, 52, 47, 38, 62, '4', 5),
                                (7, 55, 49, 42, 56, '5', 2.2), (8, 47, 42, 34, 64, '2', 2.4), (9, 40, 38, 30, 62, '5', 3)):
        a = S(t - i * .9) * 1.6; p.stroke(c, q((x, -2), (m + a, u * .42), (e, u)), w * .8, .8, body, mid=w)
    back = p.fill('3', q((-40, 50), (-24, 72), (0, 79), (24, 72), (40, 50), (0, 30)), body) if lip > .2 else None
    if back is not None:                        # the crest has gone forward: its back shows above it
        p.fill('2', q((-44, 44), (-28, 74), (0, 84), (18, 80), (-4, 74), (-20, 62), (-30, 44)), back)
        for x, e, c, w in ((-14, -24, '1', 2.4), (2, 0, '2', 3), (12, 18, '4', 3.4), (21, 32, '4', 4)): p.stroke(c, q((x * .6, 79), (x, 66), (e, 40)), .8, w, back)
    # the hollow: a throat of dark water, its walls ribbed
    fall = lip * 34; o = 1 - .5 * min(lip, 1)
    hol = p.fill('5', q((-31, 3, 1), (-34, 20), (-32, 38 * o + 2), (-23, 56 * o), (-6, 64 * o), (10, 64 * o), (25, 55 * o), (33, 38 * o + 2), (34, 18), (31, 3, 1)), body)
    p.fill('k', q((-19, 6), (-23, 26), (-17, 46), (0, 54), (17, 46), (23, 26), (19, 6)), hol)
    if lip < .7:
        for i, (x, m, e, u) in enumerate(((-30, -31, -20, 52), (-25, -27, -15, 50), (30, 31, 21, 52), (25, 27, 16, 50))): p.stroke('4' if i in (0, 2) else '5', q((x, 4), (m + S(t + i) * .8, 24), (e, u)), 1, .7, hol, mid=2)
        mx, my, r = X, Y - 21 * h - 3 * mouth, S(t) * .5
        if mouth:                               # the whirl: three arms of foam wind into a black eye
            R, V = 9 + 14 * mouth, 5 + 13 * mouth * min(h, 1); c = [(mx + math.cos(i * pi / 5) * R, my + sin(i * pi / 5) * V) for i in range(10)]
            w = p.fill('4', P(*c), hol); p.fill('5', P(*[(mx + (x - mx) * .7, my + (y - my) * .7) for x, y in c]), w)
            for j in range(3):
                g = lambda k, z=0: (mx + math.cos(j * 2.094 + swirl + k * .42) * R * (1.02 - k * .115 - z), my + sin(j * 2.094 + swirl + k * .42) * V * (1.02 - k * .115 - z))
                p.stroke('3', P(*[g(k, .1) for k in range(8)]), 3.4 * mouth + 1, .8, hol); p.stroke('w', P(*[g(k) for k in range(7)]), 2.6 * mouth + .8, .7, hol, mid=2.2 * mouth + .6)
            p.fill('k', P(*[(mx + (x - mx) * .24, my + (y - my) * .24) for x, y in c]), hol)
        else:                                   # at rest: a sullen mouth, a line of light water that sags at the ends
            z = 2 if eyes == 1 or droop else 0
            p.stroke('4', P((mx - 13, my + 5 + z), (mx - 7, my + r), (mx, my - 1.4 + r), (mx + 7, my + r), (mx + 13, my + 5 + z)), 1.4, 1.2, hol, mid=4.6); p.stroke('3', P((mx - 12, my + 3.6 + z), (mx - 6, my - 1.4 + r), (mx, my - 2.6 + r), (mx + 6, my - 1.2 + r)), .8, .7, hol, mid=1.6)
            p.stroke('4', P((mx - 6, my + 8), (mx, my + 7), (mx + 7, my + 8.4)), .8, .7, hol, mid=1.6)
        for s in (-1, 1): u_lantern(p, X + s * 13, Y - (41 - droop * 2) * h - lip * -8 + S(t + s) * .8, s, eyes)
    # the crest: its lip hangs over the face in claws of water
    dn = lambda i: fall * (1 - abs(i - 4) / 5.2) if lip >= 0 else fall * .1
    L = [(x * (1 + .04 * lip), u - dn(i) - (5 if 0 < i < 8 else 0)) for i, (x, u) in enumerate(CR)]; at = lambda k: curve([(x, u, 0) for x, u in L], False, 10)[min(int(k * 80), 79)]
    m = p.fill('3', q(*L, *[(x * .82, u - 11 - 3 * lip) for x, u in L[::-1]]), body if lip <= 0 else None)
    for i, (k, w, l, s) in enumerate(((.1, 7, 15, 3), (.21, 8, 13, 4), (.31, 9, 17, 4), (.42, 7, 9, 3), (.52, 9, 14, 1), (.62, 7, 8, -3), (.71, 9, 16, -4), (.82, 8, 12, -4), (.91, 7, 16, -3))):
        x, u = at(k); l = l + lip * 9 + 6; z = S(t - i * .8) * 1.3; tip = (x * .84 + s + z, max(u - 6 - l, 2)); a = ((x * .9 - w * .62, u - 2, 1), (x * .86 - w * .4, u - 6 - l * .45), (*tip, 1), (x * .88 + w * .3, u - 6 - l * .5), (x * .9 + w * .62, u - 2, 1))
        c = p.fill('3', q(*a)); p.stroke('k' if lip < .6 else '5', q((x * .88 + w * .55, u - 5), (x * .88 + w * .35, u - 6 - l * .5), tip), 1.2, .8, None, on='5k4'); m |= c
        p.stroke('2', q((x * .9 - w * .2, u - 2), (x * .87 - w * .15, u - 6 - l * .4), tip), w * .55, .8, c); p.stroke('1', q((x * .9 - w * .3, u - 4), (x * .87 - w * .3, u - 6 - l * .35)), 1.6, .8, c)
        p.stroke('4', q((x * .9 + w * .5, u - 3), (x * .88 + w * .28, u - 6 - l * .45), (tip[0] + .4, tip[1] + 3)), 1.8, .7, c)
    # the broken plank of the ferry in it
    a = -.92 + (1 - h) * .75 + S(t + 1) * .03; x, y = X + 33 * f, Y - (62 - lip * 14) * h - b; g = lambda *z: P(*[(x + i * math.cos(a) - j * sin(a), y + i * sin(a) + j * math.cos(a), *c) for i, j, *c in z])
    if h > .1:
        m = p.fill('h', g((-9, -5.4, 1), (20, -5, 1), (22, -2.4, 1), (27, -3.6, 1), (24, .4, 1), (28, 2.6, 1), (21, 5, 1), (-9, 5.4, 1))); p.fill('i', g((-9, 2.4, 1), (12, 2.8, 1), (24, 1.6, 1), (30, 6, 1), (-9, 7, 1)), m)
        p.stroke('i', g((-4, -1.6), (6, -.8), (16, -2)), .7, .7, m, mid=1.3); p.stroke('b', g((2, -4.4), (12, -4.2), (19, -4)), .8, .7, m, mid=1.3)
        for i in (4, 15): z = (x + i * math.cos(a), y + i * sin(a)); p.rows(int(z[0]), int(z[1]), ['kv', 'kk'])
    # foam on the crest and where the wave stands on the floor
    k = lambda *z: [(X + x * f, Y - u * h - b * u / 80) for x, u in z]
    top = u_froth(p, k(*L), 5.4, t, 1, 1.15)
    if h > .5 and lip < .8:
        for i, (x, u, r) in enumerate(((-29, 83, 1.5), (-8, 92, 1.8), (7, 90, 1.1), (-41, 73, 1.1))): u += S(t + i * 1.3) * 1.6 - max(h - 1, 0) * 70; c = p.fill('w', P(*[(X + x * f + math.cos(j * pi / 3) * r, Y - u * h + sin(j * pi / 3) * r) for j in range(6)]))
    u_froth(p, k((-64, 0), (-50, 1.6), (-34, -1), (-18, .6), (0, -2), (18, .4), (34, -1.4), (50, 1), (64, 0)), 5, t, 5, .8)
    p.a[108:] = ' '
    return p.eat(eat, seed) if eat else p


def u_drops(p, spots, c='w'):
    """thrown water: (x, y, size, dx, dy) with a tail that shows where it comes from"""
    for x, y, r, dx, dy in spots:
        l = math.hypot(dx, dy) or 1; ux, uy = dx / l, dy / l
        p.fill(c, P((x - ux * r * 3, y - uy * r * 3, 1), (x - uy * r, y + ux * r), (x + ux * r, y + uy * r), (x + uy * r, y - ux * r)))


def u_jet(p, a, b, c, w, lit=True):
    """a tongue of water from a over b to the tip c, foam at the tip"""
    m = p.stroke('3', P(a, b, c), w, w * .3); p.stroke('4', P((a[0] + w * .3, a[1]), (b[0] + w * .3, b[1]), c), w * .4, .7, m)
    if lit: p.stroke('1', P((a[0] - w * .22, a[1]), (b[0] - w * .24, b[1]), c), w * .3, .7, m)
    r = w * .34 + .8; p.fill('w', P((c[0] - r, c[1] + r * .4), (c[0] - r * .5, c[1] - r), (c[0] + r * .7, c[1] - r * .9), (c[0] + r * 1.1, c[1] + r * .5), (c[0], c[1] + r * 1.3))); p.fill('v', P((c[0] + r * .4, c[1] + r * .9), (c[0] + r, c[1]), (c[0] + r, c[1] + r)), None, 'w')


def u_fish(p, x, y, puff, blink=0):
    """the Burstfish in its grip, in this sheet's colours"""
    r = 6.2 + blink * .7 + puff * 3; e = [(x + math.cos(i * pi / 5) * r, y + sin(i * pi / 5) * r * .94) for i in range(10)]
    for i in range(10):
        a = i * pi / 5 + .3; p.stroke('k', P((x + math.cos(a) * (r - 1), y + sin(a) * (r - 1)), (x + math.cos(a) * (r + 2.2), y + sin(a) * (r + 2.2))), 1.8, .8)
    m = p.fill('b', P(*e)); p.fill('c', P((x + r, y - r * .4), (x + r * .55, y + r * .35), (x - r * .4, y + r * .8), (x, y + r * 1.4), (x + r * 1.4, y + r)), m)
    p.fill('w', P((x - r * .5, y + r * .5), (x, y + r * .3), (x + r * .45, y + r * .5), (x, y + r * .95)), m); p.fill('a', P((x - r * .7, y - r * .3), (x - r * .3, y - r * .8), (x, y - r * .75), (x - r * .4, y - r * .35)), m)
    X, Y = round(x), round(y); p.rows(X - 4, Y - 3, ['ww..ww', 'wk..kw', 'ww..ww'] if puff < .5 else ['.w..w.', 'wkwwkw', '.w..w.']); p.rows(X - 1, Y + 1, ['kk'])


def u_folded(p, hx, hy, l, t=0):
    """four fingers of a closed fist, side by side, l long, each with its own light and a dark gap to the next"""
    for k in (3, 0, 2, 1):
        x = hx - 10.4 + k * 7; y = hy + (1.6, 0, .2, 1.8)[k] + S(t + k) * .3; m = p.fill('3', P((x - 3.9, y + 2.4), (x - 2.4, y - .6), (x + 2.2, y - .6), (x + 3.9, y + 2.4), (x + 3.7, y + l - 2.4), (x + 1.8, y + l), (x - 1.8, y + l), (x - 3.7, y + l - 2.4)), None, ' 12345wvk')
        p.fill('4', P((x + 4, y + 1), (x + 1.8, y + 4), (x + 1.6, y + l - 3), (x - 4, y + l - 1.6), (x, y + l + 1), (x + 5, y + l)), m); p.fill('2', P((x - 4, y + 2), (x, y - 1), (x + 2, y + 1.4), (x - 1, y + 3), (x - 1.8, y + l - 3), (x - 4, y + l - 4)), m)
        p.fill('1', P((x - 2.6, y + 2.6), (x - 1, y + .6), (x + 1, y + .8), (x - 1, y + 2.4), (x - 1.8, y + 5)), m)
        if k: p.stroke('5', P((x - 3.6, y + 2.6), (x - 3.5, y + l - 2)), 1.1, 1, None, '1234')


def undertow_hand(t=0, up=1.0, open=.6, bend=0, fish=None, lean=0, puff=0, ring=0):
    """the hand on the right of the picture (mirrored for the other), palm to us, thumb on the inner side. up: how far out of the water; open 0 a fist .. 1 spread;
    bend 0 upright .. 1 the fist on the floor; fish a Burstfish in the palm (0, 1); puff how far it swells; ring 0..1 the spray that runs out"""
    p = Pic(80, 96, SEA, SLINE); X, Y = 40, 78; hx = X + lean * 10 + S(t) * 1.2; up = min(up, 1.18 - max(0, open - .6) * .55); hy = Y - 44 * up + bend * 34 * up + S(t + 1); low = bend * 5
    back = [(X + sin(i * .5236) * 0 + math.cos(i * .5236) * (14 + ring * 20), Y + sin(i * .5236) * (4 + ring * 6) - (1 - ring) * 7, i * .5236) for i in range(12)]
    if ring: u_drops(p, [(x, y - 3 * (i % 2), 2.8 - ring * 1.3 + .5 * (i % 2), math.cos(a), sin(a) * .4 - (1 - ring)) for i, (x, y, a) in enumerate(back) if sin(a) < -.1])
    # the arm: a rope of water that twists up out of the foam
    mx = X + lean * 3 + S(t + 2) * 1.4 + bend * 4; my = Y - 20 * up - bend * 16; q = P((X, Y + 5), (X + S(t) * .6, Y - 5), (mx, my), (hx + bend * 2, hy + 6 - bend * 12))
    arm = p.stroke('3', q, 27, 14, None, mid=15.4) if bend < .8 else p.fill('3', P((hx - 11, hy + 4), (hx - 11, hy - 10), (hx - 5, hy - 20), (hx + 4, hy - 22), (hx + 12, hy - 14), (hx + 13, hy + 4)))
    if bend >= .8:                              # it comes over towards us: we see its back, foreshortened
        for i, (o, c, w) in enumerate(((-8, '2', 5), (-4.4, '1', 2), (-.6, '4', 2.4), (3, '2', 2.4), (8, '4', 6), (11, '5', 2.4))): p.stroke(c, P((hx + 2 + o * .5, hy - 22), (hx + o * .95, hy - 13), (hx + o, hy + 3)), w * .6, w, arm)
    else:
      for i, (o, c, w) in enumerate(((-7, '2', 4), (-3.4, '1', 1.8), (0, '4', 2.4), (3, '2', 2.2), (6.6, '4', 4.6), (8.6, '5', 2))):
        z = S(t - i * 1.1) * 1.4; p.stroke(c, P((X + o * 1.5, Y + 4), (mx + o * .75 + z, my + 7), (hx + o * .5 + 3 - bend * 2, hy + 5 - bend * 12)), w, .8, arm, mid=w * .9)
    # fingers, each in three joints that roll towards us; the far parts first
    cu = (1 - open) ** 1.45; cu = min(cu, .2) if fish is not None else cu; F = []
    for k in range(4):
        a = (k - 1.4) * (.15 + open * .25) + lean * .25 + S(t + k * .8) * .05; L = (19, 23, 21, 16)[k]; x, y = hx + (k - 1.45) * 6.3 * (1 - .06 * bend), hy - 5 - abs(k - 1.4) * -1.1; q = [(x - sin(a) * 3, y + 4), (x, y)]; f = 0
        for j, (part, turn) in enumerate(((.44, .75), (.32, 1.15), (.24, 1.0))):
            f += turn * cu * 1.12; x += sin(a) * L * part * math.cos(f); y -= math.cos(a) * L * part * math.cos(f) - sin(f) * L * part * (.3 + .3 * cu); q.append((x, y))
        F.append((q, k))
    def finger(q, k):
        w = 7.4 if k < 3 else 6.6; m = p.stroke('3', P(*q), w, w * .62, None, mid=w * .98); d = lambda o: P(*[(x + o, y) for x, y in q])
        p.stroke('4', d(w * .3), w * .36, .8, m); p.stroke('2', d(-w * .2), w * .3, .8, m); p.stroke('1', P(*[(x - w * .27, y + .5) for x, y in q[1:4]]), 1.2, .8, m)
        (x, y), (u, v) = q[-1], q[-2]; l = math.hypot(x - u, y - v) or 1; ux, uy = (x - u) / l, (y - v) / l; e = w * .42; g = lambda i, j: (x + ux * i - uy * j, y + uy * i + ux * j)
        
        if cu > .55: p.fill('1', P(g(-1, -e * .6), g(2, -e * .4), g(2, e * .4), g(-1, e * .3)), m); return
        c = p.fill('w', P(g(-2.6, -e), g(-1, -e * 1.25), g(2.4, -e * .7), g(3, e * .5), g(0, e * 1.3), g(-3.4, e), g(-1.4, 0))); s = c.copy(); s[:-1, :-1] &= c[1:, 1:]; p.a[c & ~s] = 'v'
    if bend >= .8:                              # the fist on the floor: back of the hand, four knuckles in front
        m = p.fill('3', P((hx - 14, hy + 6), (hx - 13, hy - 4), (hx - 6, hy - 9), (hx + 5, hy - 9), (hx + 13, hy - 4), (hx + 15, hy + 6), (hx, hy + 10))); p.fill('2', P((hx - 14, hy + 4), (hx - 13, hy - 5), (hx - 5, hy - 10), (hx + 5, hy - 9), (hx - 3, hy - 4), (hx - 8, hy + 4)), m)
        p.stroke('1', P((hx - 11, hy - 1), (hx - 7, hy - 6), (hx + 1, hy - 7.4)), 1.8, .8, m); p.fill('4', P((hx + 15, hy - 4), (hx + 9, hy), (hx + 8, hy + 8), (hx + 16, hy + 8)), m)
        u_folded(p, hx, hy - 1, 12, t)
        finger([(hx - 11, hy - 3), (hx - 14, hy), (hx - 16, hy + 4), (hx - 14, hy + 8)], 3)
    elif cu < .62: [finger(*f) for f in (F if fish is None else F[1:3])]
    w = 13 + open * 1.5 + bend; r = 11 - bend; g = lambda *a: P(*[(hx + x * w / 13, hy + y * r / 11, *c) for x, y, *c in a])
    if bend < .8:
        pal = p.fill('3', g((-11, -7), (-4, -10.4), (6, -10), (12, -6), (12, 2), (8, 9), (0, 11.4), (-8, 9), (-12.4, 2)))
        p.fill('2', g((-12, -8), (0, -12), (8, -9), (0, -6), (-6, 0), (-7, 8), (-13, 4)), pal); p.fill('4', g((13, -6), (7, -1), (6, 6), (-3, 10), (4, 13), (13, 8)), pal)
        p.fill('4', g((-4, -2), (1, -4.6), (6, -2), (5, 3), (0, 5), (-4, 2.6)), pal); p.fill('5', g((-1, -1), (2, -2.4), (4, 0), (2, 2.6), (-1, 2)), pal)
        p.stroke('1', g((-9, -4), (-4, -7.6), (3, -8)), 1.5, .8, pal); p.stroke('1', g((-9.4, 3), (-7.4, 6.4)), 1.4, .8, pal)
        if fish is not None: u_fish(p, hx + 1, hy - 4 + bend * 6, puff, fish)
        for f in (F[0], F[3]) if fish is not None else []:             # the outer fingers close over it
            (x, y), (u, v) = f[0][1], f[0][-1]; d = 1 if f[1] == 0 else -1; finger([(x - d * 3, y + 5), (x - d * 4, y - 2), (x - d * 2.6, y - 9 - puff), (x + d * 3, y - 11 - puff * 2)], f[1])
        if cu >= .62: u_folded(p, hx, hy - 11, 14, t)
        a = .5 + open * .75; x, y = hx - w + 2.4, hy + 5; u, v = x - sin(a) * 9, y - math.cos(a) * 9; k = cu * 13; finger([(x + 3, y + 3), (x, y), (u, v), (u + k * .8 - open * 2, v - 6 + cu * 3)], 3)
    # foam where it stands in the water
    b = 15 + ring * 5; u_froth(p, [(X - b, Y + 1), (X - b * .4, Y + 3), (X + b * .4, Y + 3), (X + b, Y + .6)], 5, t, 2, .9)
    if ring: u_drops(p, [(x, y + 5, 3 - ring * 1.2 + .5 * (i % 2), math.cos(a), sin(a) * .5 - (1 - ring)) for i, (x, y, a) in enumerate(back) if sin(a) >= -.1])
    return p


def undertow_burst(n):
    """a hand that bursts: a crown of water that jumps up and falls apart, n 0..3"""
    p = Pic(64, 48, SEA, SLINE); X, Y = 32, 40; J = ((-1., .5), (-.72, .86), (-.36, .74), (.04, 1.), (.4, .78), (.74, .9), (1., .48))
    if n < 2:
        for i in (1, 3, 5, 0, 2, 4, 6):
            a, h = J[i]; r, u = ((13, 19), (21, 33))[n]; u_jet(p, (X + a * 8, Y - 1), (X + a * r * .62, Y - u * h * .66), (X + a * r, Y - u * h), 7.4 - n * 1.6)
        m = p.fill('3', P((X - 13, Y), (X - 9, Y - 7 + n * 3), (X, Y - 9 + n * 4), (X + 9, Y - 7 + n * 3), (X + 13, Y))); p.fill('2', P((X - 13, Y), (X - 9, Y - 8 + n * 3), (X, Y - 9 + n * 3), (X - 5, Y - 3), (X - 7, Y)), m)
    elif n == 2:
        u_drops(p, [(X + a * 25, Y - 34 * h + 3 + abs(a) * 5, (2.2, 1.5)[i % 2] + .4, a, .35) for i, (a, h) in enumerate(J)], 'w'); u_drops(p, [(X + a * 17 + 2, Y - 22 * h, 1.5, a, -.5) for a, h in J[1:6]], '2')
        for a, h in J[1:6:2]: u_jet(p, (X + a * 9, Y), (X + a * 13, Y - 6 * h), (X + a * 17, Y - 11 * h), 4.6, False)
    else: u_drops(p, [(X + a * 27, Y - 10 * h + abs(a) * 4, 1.4 + .5 * (i % 2), a * .5, 1) for i, (a, h) in enumerate(J)], 'w')
    b = (15, 19, 22, 25)[n]
    if n < 3: u_froth(p, [(X - b, Y), (X - b * .4, Y + 2), (X + b * .4, Y + 2.4), (X + b, Y)], (5, 4.6, 3.6)[n], n, 3, .9)
    else:
        for s, e, w in ((-1., -.5, 2.6), (-.3, .25, 3), (.5, .96, 2.4)): u_froth(p, [(X + b * s, Y + 1), (X + b * (s + e) / 2, Y + 2.4), (X + b * e, Y + 1)], w, 1, int(s * 3) + 4, .7)
    return p


def undertow_wave(t):
    """the low wave it sends over the floor, from the front; several stand side by side"""
    p = Pic(64, 40, SEA, SLINE); X, Y = 32, 34; b = S(t) * 1.2; top = [(-29, 9), (-20, 17 + b), (-7, 22 + b), (8, 21.6 - b * .4), (20, 17 - b), (29, 9)]; q = lambda *a: P(*[(X + x, Y - u, *c) for x, u, *c in a])
    m = p.fill('3', q((-31, -1, 1), *top, (31, -1, 1))); h = p.fill('4', q((-24, 0, 1), (-22, 8), (-8, 13), (8, 13), (22, 8), (24, 0, 1)), m); p.fill('5', q((-17, 0, 1), (-14, 5), (0, 9), (14, 5), (17, 0, 1)), h)
    for i in range(7):
        x = -25 + i * 8.3; z = S(t - i * .9) * 1.5; p.stroke('13213244'[i] if i % 2 else '2', q((x * 1.1, 0), (x + z, 7), (x * .86, 19)), 2.6, .8, m)
    for i, (x, w, l) in enumerate(((-22, 7, 7), (-14, 8, 10), (-5, 7, 7), (4, 9, 11), (13, 7, 7), (21, 7, 8))):
        z = S(t - i * .8) * 1.4; u = 20 - abs(x) * .3; c = p.fill('3', q((x - w * .6, u, 1), (x - w * .3, u - l * .5), (x + z - x * .06, u - l - 1.5, 1), (x + w * .35, u - l * .5), (x + w * .6, u, 1)), None, '345k21'); p.stroke('1' if i % 2 else '2', q((x - w * .2, u), (x - w * .1 + z * .5, u - l * .55)), 2, .8, c); p.stroke('4', q((x + w * .4, u), (x + w * .2 + z * .5, u - l * .6)), 1.6, .8, c)
    u_froth(p, [(X + x, Y - u) for x, u in top], 5, t, 2, 1.1); u_froth(p, [(X - 28.5, Y + 1), (X - 12, Y + 1.4), (X + 10, Y + .8), (X + 28.5, Y + 1)], 4.2, t, 6, .8)
    return p


def b_undertow():
    U = lambda *a, **k: undertow(*a, **k).tidy().edge('k').out(); T = range(4); w = pi / 2; A = {}
    A['idle'] = (5, [U(t) for t in T]); A['move'] = (7, [U(t, 1 + .03 * S(t), dx=S(t) * 5) for t in T])
    A['drag_wind'] = (0, [U(0, .97, eyes=1), U(.5, .92, eyes=3, mouth=.25, swirl=.3), U(1, 1.0, eyes=3, mouth=.6, swirl=.7)])
    A['drag'] = (9, [U(t, 1.03 + .02 * S(t), eyes=3, mouth=1, swirl=t * 2.094 / 4) for t in T])
    A['crash_wind'] = (0, [U(0, .9, eyes=1), U(1, 1.04, -.15, eyes=3), U(2, 1.08, -.25, eyes=3), U(3, 1.08, -.2, eyes=3)])
    A['crash'] = (0, [U(0, 1.0, .5, eyes=3), U(1, .74, 1.1, eyes=0, spray=.6), U(2, .6, 1.0, eyes=0, spray=.85), U(3, .72, .5, eyes=1)])
    A['hurt'] = (0, [U(0, .94, dx=3, eyes=1, droop=1), U(2, .97, dx=-2, eyes=1, droop=.5)])
    A['stun'] = (4, [U(t, .8 + .02 * S(t), .25, eyes=1 if t % 2 else 2, droop=2) for t in T])
    A['die'] = (0, [U(0, .9, eyes=1, dx=3, droop=1), U(1, .8, .3, eyes=3, dx=-3), U(2, .62, .5, eyes=1), U(3, .46, .4, eyes=0), U(0, .32, .8, eyes=0), U(1, .2, .8, eyes=0), U(1, .2, .8, eyes=0, eat=.4, seed=2), U(1, .2, .8, eyes=0, eat=.8, seed=4)])
    sheet('undertow', A, 72, 100)
    D = lambda *a, **k: undertow_hand(*a, **k).tidy().edge('k').out(); A = {}
    A['idle'] = (5, [D(t, 1, .6) for t in T]); A['open'] = (6, [D(t, 1.04, 1) for t in T]); A['hold'] = (6, [D(t, 1, .2, fish=t % 2) for t in T])
    A['swell'] = (12, [D(t, 1, .3 + .1 * (t % 2), fish=t % 2, puff=(.3, 1)[t % 2]) for t in T])
    A['slam_wind'] = (0, [D(0, .85, .5), D(1, 1.08, .3, lean=.25), D(2, 1.16, .05, lean=.35), D(3, 1.16, .02, lean=.3)])
    A['slam'] = (0, [D(0, 1.05, .05, bend=.6), D(1, 1, .05, bend=1), D(1, .98, .05, bend=1, ring=.4), D(1, 1, .05, bend=1, ring=1)])
    A['lift'] = (0, [D(2, .9, .3, bend=.55), D(3, .9, .5)]); A['grab_wind'] = (0, [D(0, 1.05, 1, lean=.4), D(1, 1.1, 1, lean=.7)])
    A['grab'] = (0, [D(0, 1, .9, lean=-.3), D(1, .94, .4, lean=-.8), D(2, .92, .05, lean=-.9)])
    A['throw_wind'] = (0, [D(0, .95, .25, fish=0, lean=.4), D(1, .85, .2, fish=1, lean=.8)]); A['throw'] = (0, [D(2, 1.08, .8, lean=-.4), D(3, 1.05, 1, lean=-.8), D(0, 1, .7, lean=-.3)])
    A['hurt'] = (0, [D(0, .95, 1, lean=.5), D(2, .92, .8, lean=-.3)]); A['rise'] = (0, [D(0, .3, .1), D(1, .6, .2), D(2, 1.08, .9), D(3, 1, .7)]); A['sink'] = (0, [D(0, .85, .4), D(1, .55, .15), D(2, .28, .05)])
    sheet('undertow_hand', A, 40, 78)
    F = lambda p: p.tidy().edge('k').out()
    sheet('undertow_burst', {'burst': (0, [F(undertow_burst(n)) for n in T])}, 32, 40); sheet('undertow_wave', {'roll': (9, [F(undertow_wave(t)) for t in T])}, 32, 34)


# ------------------------------------------------------------------ the First Toll
TOLL = {'1': '#f0d078', '2': '#c89848', '3': '#8c6434', '4': '#5c4034', '5': '#38283c', 'g': '#88d0a8', 'h': '#488c80', 'i': '#2c5458', 'w': '#f0fff8', 'e': '#98e8e8', 'f': '#4898b8',
        'o': '#281c38', 'k': '#160c1a', 'm': '#b09c88', 'n': '#6c5458'}
TOLL_HOT = {'1': '#fff4b0', '2': '#f8b848', '3': '#e07028', '4': '#a83c28', '5': '#682030', 'g': '#f8d870', 'h': '#c85428', 'i': '#802c30', 'w': '#ffffff', 'e': '#fff4b0', 'f': '#f8b848',
            'o': '#501828', 'k': '#28101c', 'm': '#80504c', 'n': '#482834'}
TOLL_R = ((0, .05, .11, .2, .34, .5, .7, .82, .9, .96, 1), (31, 30.6, 28, 25.4, 23, 21.8, 21, 20, 17.4, 12.6, 5))
TEAR = ((0, -.02), (.1, .11), (-.07, .2), (.1, .33), (-.05, .43), (.12, .56), (-.02, .67), (.12, .78), (.03, .88), (.1, 1))


def toll(lift=5, roll=0, pitch=0, yaw=0, glow=1, dx=0, crack=.3, stage=1, pal=None, sway=0, half=0):
    """a squat bell, green with age, torn from the lip up; on its crown a broken piece of the beam it hung from. Everything on the metal is set as (angle round the bell, height 0 to 1)
    and laid on by `Q`, so signs, rust and tear turn with it while light and shadow stay. half: -1, 1 = only what is left or right of the tear"""
    p = Pic(128, 128, pal or TOLL, {'1': '4', '2': '4', '3': '5', '4': '5', '5': 'k', 'g': 'i', 'h': 'i', 'i': 'k', 'o': 'k', 'm': 'n', 'n': '5', 'w': 'f', 'e': 'f', 'f': 'i'})
    f = .35 - pitch; cf, sf, cr, sr = math.cos(f), sin(f), math.cos(roll), sin(roll); H = 54

    def V(x, y, z):
        u = y * cf - z * sf; return 64 + dx + x * cr + u * sr, 81 - lift + x * sr - u * cr

    def Y(x, y, z): return V(x * math.cos(yaw) + z * sin(yaw), y, z * math.cos(yaw) - x * sin(yaw))

    def Q(a, h, s=1.):
        r = float(np.interp(h, *TOLL_R)) * s; return V(r * sin(a), (h - .5) * H, r * math.cos(a))

    def lay(c, q, turn=0, inside=None, on='', s=1.):
        z = [(a + turn, h) for a, h in curve([(*v[:2], len(v) > 2) for v in q])]; m = sum(a for a, _ in z) / len(z); k = -2 * pi * round(m / (2 * pi))
        if abs(m + k) > 1.9: return
        return p._lay(p._mask([[Q(max(-1.55, min(1.55, a + k)), h, s) for a, h in z]]), c, inside, on)

    def line(c, q, turn=0, w=0, w1=None, inside=None, on=''):
        z = [(a + turn, h) for a, h in curve([(*v[:2], len(v) > 2) for v in q], False)]; m = sum(a for a, _ in z) / len(z); k = -2 * pi * round(m / (2 * pi))
        z = [Q(a + k, h) for a, h in z if abs(a + k) < 1.5]
        if len(z) > 2: (p.stroke(c, P(*z), w, w1, inside, on) if w else p.thin(c, P(*z), inside, on))
    ring = lambda h, s=1., a=0, b=2 * pi: [Q(a + (b - a) * i / 40, h, s) for i in range(41)]

    def crown():
        # the beam it hung from, broken off at both ends, held by two bronze straps
        near = 1 if math.cos(yaw) * cf >= 0 else -1
        for x in (-6, 6): p.stroke('4', P(Y(x, 24, 0), Y(x, 33, 0)), 6)
        k = p.stroke('3', P(Y(-10, 27.6, 1), Y(10, 27.6, 1)), 6); p.stroke('2', P(Y(-10, 29.4, 1), Y(8, 29.4, 1)), 1.6, None, k); p.stroke('5', P(Y(-9, 25, 1), Y(10, 25, 1)), 1.4, None, k)
        c = [Y(x, y, z) for x in (-17, 13) for y in (31, 39) for z in (-4.5, 4.5)]
        b = p._mask([[c[i] for i in q] for q in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5))] +
                    [[Y(-16, 32, z), Y(-22, 34, z), Y(-16, 35.4, z), Y(-20, 37.6, z), Y(-16, 39, z)] for z in (-3, 3)] + [[Y(12, 31, z), Y(16, 32.4, z), Y(12, 34, z), Y(20, 37, z), Y(12, 39, z)] for z in (-3, 3)])
        p._lay(b, 'n', None, '')
        if sf > 0: p._lay(p._mask([[Y(x, 39, z) for x, z in ((-19, -5), (18, -5), (18, 4.5), (-19, 4.5))]]), 'm', b, '')
        for y, a, d in ((36.6, -15, -3), (34, -9, 9), (36, 3, 12)): p.thin('5', P(Y(a, y, 4.6 * near), Y((a + d) / 2, y - .5, 4.6 * near), Y(d, y, 4.6 * near)), b)
        for x in (-6, 6):
            q = [Y(x, 25, 5.4 * near), Y(x, 33, 5.4 * near), Y(x, 40, 5 * near), Y(x, 40.6, -3 * near)]
            p.stroke('5', P(*q), 7.4, None, b); k = p.stroke('3', P(*q), 5.6); p.stroke('1' if x < 0 else '2', P(*[(X - 1.2, y_) for X, y_ in q]), 1.8, None, k)
            p.stroke('5', P(*[(X + 2.4, y_) for X, y_ in q]), 1.2, None, k)
        x, y = Y(-14, 32, 5 * near); p.stroke('n', P((x, y - 1), (x - 1 + sway * .4, y + 7), (x - .5 + sway, y + 15)), 3.4, 2.6); p.stroke('m', P((x - .6, y - 1), (x - 1.6 + sway * .4, y + 7), (x - 1 + sway, y + 15)), 1.4)
        for e in (-2.6, 0, 2.4): p.stroke('m', P((x + sway - .5, y + 14), (x + sway * 1.3 + e, y + 19 - abs(e) * .6)), 1.2, .8)
    if f < 0: crown()
    # body: all rings of the outline
    hs = np.linspace(0, 1, 34); L = [Q(-pi / 2, h) for h in hs]; R = [Q(pi / 2, h) for h in hs]
    B = p._lay(p._mask([ring(h) for h in hs] + [[L[i], L[i + 1], R[i + 1], R[i]] for i in range(33)]), '3', None, '')
    d = roll * .6 if half > 0 else max(-.35, min(.35, -roll * .45))  # the light stays where it is when the bell leans
    lay('2', ((-1.6, 0), (-.3, 0), (-.42, .14), (-.3, .3), (-.4, .5), (-.24, .7), (-.3, .86), (.5, .95), (.6, 1), (-1.6, 1)), d, B)
    lay('4', ((.62, 0), (.5, .12), (.66, .3), (.52, .5), (.66, .72), (.5, .84), (.9, .95), (1.8, 1), (1.8, 0)), d, B)
    lay('5', ((1.12, 0), (1.0, .14), (1.12, .4), (1.02, .66), (1.1, .84), (1.8, .9), (1.8, 0)), d, B)
    lay('1', ((-1.02, .14), (-.7, .12), (-.74, .26), (-.68, .33), (-.96, .33)), d, B); lay('1', ((-1.0, .41), (-.7, .42), (-.76, .54), (-.66, .62), (-1.0, .62)), d, B)
    lay('1', ((-1.1, .88), (-.5, .87), (-.2, .93), (-.6, .97), (-1.2, .94)), d, B)
    # green of age: from the shoulder down in long runs, and from the lower band
    G = {'1': 'g', '2': 'g', '3': 'h', '4': 'i', '5': 'i'}
    for q in (((-1.0, .99), (-1.1, .84), (-1.02, .7), (-.9, .62, 1), (-.78, .72), (-.62, .8), (-.5, .7), (-.42, .46, 1), (-.28, .68), (-.1, .78), (.06, .72), (.16, .8), (.3, .86), (.2, .99)),
              ((.7, .98), (.62, .84), (.74, .7), (.82, .5), (.92, .4, 1), (1.02, .56), (1.12, .76), (1.3, .7), (1.36, .9), (1.2, .99)),
              ((-1.3, .36), (-1.36, .2), (-1.2, .1, 1), (-1.1, .22), (-.92, .26), (-.8, .12), (-.7, .03, 1), (-.58, .16), (-.36, .24), (-.2, .3), (-.3, .36)),
              ((.6, .35), (.66, .22), (.8, .16), (.88, .05, 1), (1.0, .16), (1.14, .24), (1.26, .35)),
              ((2.0, .98), (1.9, .7), (2.1, .5, 1), (2.3, .7), (2.6, .8), (2.8, .4, 1), (3.0, .74), (3.4, .84), (3.7, .56, 1), (3.9, .8), (4.2, .98)), ((2.2, .36), (2.3, .14, 1), (2.6, .22), (3.1, .06, 1), (3.4, .24), (4.0, .1, 1), (4.2, .36))):
        lay(G, q, yaw, B)
    # raised bands: light on the upper edge, a shadow below
    A = lambda h, a=-1.5, b=1.5: [(a + (b - a) * i / 8, h) for i in range(9)]
    for h, w in ((.36, 2.2), (.66, 2.2), (.85, 1.6)):
        line('5', A(h - .035), 0, 0, None, B); line('3', A(h), 0, w, None, B); line('4', A(h, .5 + d, 1.5), 0, w, None, B); line('1', A(h + .012, -1.5, -.2 + d), 0, 0, None, B)
        line('h', A(h, .7, 1.3), yaw, w, None, B); line('h', A(h, -.62, -.3), yaw, w, None, B)
    line('5', A(.1), 0, 0, None, B); line('1', A(.075, -1.5, .1 + d), 0, 0, None, B); line('2', A(.075, .1 + d, .9), 0, 0, None, B)
    # old signs between the bands, cut in deep
    for i, g in enumerate(((((-.12, .58), (0, .62), (.12, .58), (.12, .5), (0, .45), (-.12, .5), (-.12, .57)), ((-.02, .535), (0, .53), (.02, .525))), (((-.1, .6), (-.1, .45)), ((.02, .6), (.02, .5)), ((.14, .6), (.14, .45))),
                           (((-.14, .5), (-.05, .58), (.04, .5), (.13, .58)),), (((0, .61), (0, .45)), ((-.12, .54), (0, .48), (.12, .54))), (((-.12, .46), (0, .6), (.12, .46)),),
                           (((-.12, .6), (.1, .6), (-.06, .52), (.12, .46)),), (((-.1, .55), (.1, .55)), ((0, .61), (0, .45))), (((.1, .6), (-.1, .56), (.1, .5), (-.1, .45)),))):
        for q in g: line('1', [(a + .05, h - .012) for a, h in q], yaw + i * pi / 4 - .42, 0, None, B, '23gh'); line('5', q, yaw + i * pi / 4 - .42, 1.4, None, B)
    # blows it has taken: bits out of the lip
    for a, w, h, n in ((-.62, .13, .1, 2), (1.0, .16, .12, 3), (-1.05, .1, .07, 3), (3.4, .2, .12, 2)):
        if stage >= n: lay('o', ((a - w, -.03, 1), (a - w * .5, h * .7, 1), (a, h * .6, 1), (a + w * .3, h, 1), (a + w, -.03, 1)), yaw, B)
    # the tear, and the cold light behind it
    n = np.linspace(0, crack, 14); mid = np.interp(n, [h for _, h in TEAR], [a for a, _ in TEAR]) + .28; wid = (.07 + .2 * crack) * (1 - n / crack) ** .7 + .02
    n[0] = -.03
    T = lambda s, e=0: [(a - w * s - e, h, 1) for a, w, h in zip(mid, wid, n)] + [(a + w * s + e, h, 1) for a, w, h in zip(mid, wid, n)][::-1]
    if glow > 1.2: lay({'5': '4', '4': '3', '3': '2', '2': '1', 'i': 'h', 'h': 'g'}, T(1.8, .1), yaw, B)
    if stage > 1: line('o', ((.36, .32), (.52, .38), (.56, .46), (.7, .5)), yaw, 1.6, .8, B)
    if stage > 2: line('o', ((.24, .52), (.06, .56), (.02, .64), (-.14, .7), (-.18, .8)), yaw, 1.8, .8, B); line('o', ((.2, .2), (.04, .26), (-.1, .24)), yaw, 1.6, .8, B)
    lay('o', T(1, .04), yaw, B)
    if glow > .6: lay('f', T(.8), yaw, B); lay('e', T(.55), yaw, B)
    if glow > 1.2: lay('e', T(.9), yaw, B); lay('w', T(.55), yaw, B)
    if f < 0:  # the open mouth: thick lip, dark hollow, the light far up inside
        M = p._lay(p._mask([ring(0)]), '3', None, ''); p._lay(p._mask([ring(0, 1.02, -pi * .95, -.1)]), '2', M, '')
        O = p._lay(p._mask([ring(0, .86)]), 'o', M, ''); p.thin('1', P(*ring(0, .97, -2.9, -.9)[::4]), M)
        I = lambda h, s, a, b, c, w: p.stroke(c, P(*[V(s * sin(a + (b - a) * i / 8), (h - .5) * H, s * math.cos(a + (b - a) * i / 8)) for i in range(9)]), .8, .8, O, mid=w)
        I(.2, 24, .3, 2.4, '5', 4); I(.35, 20, .5, 2.2, 'i', 3)
        if glow > .6: I(.5, 14, -2.6, .4, 'f', 3); I(.62, 9, .6, 3.4, 'f', 3)
        if glow > 1.2: I(.5, 14, -2.2, 0, 'e', 1.8); I(.62, 9, .9, 3, 'e', 2); I(.8, 4, -3, 1.4, 'w', 3)
    else: crown()
    if half:  # one side of the tear only, with the dark of the hollow along the broken edge
        q = [Q(a + yaw, h) for a, h in zip(mid, n)] + [Y(3, 31, 0), Y(-1, 35, 0), Y(4, 39, 0), Y(1, 48, 0)]
        far = [V(half * 70, 48, 0), V(half * 70, -70, 0)]; low = [V(8, -70, 0)]
        keep = lambda e: p._mask([low + [(x + e * cr, y + e * sr) for x, y in q] + far])
        A = keep(half * 3.4); p._lay(B & ~A, 'o', None, ''); p.a[~keep(0)] = ' '
        if glow > .6: p.thin('f', P(*[(x + half * 3.6 * cr, y + half * 3.6 * sr) for x, y in q[:14]]), B)
    return p


def toll_halves(q, stage=3):
    """the bell comes apart along its tear: q 0 = just open, 1 = both halves on the floor, dark"""
    e = q * q; g = (1.6, 1, .4)[min(2, int(q * 2.5))]
    p = toll(5 * sin(q * pi) + 2 * e, -1.28 * e - .05, 0, 0, g, -3 - 15 * q, 1, stage, half=-1); r = toll(3 * sin(q * pi) - 5 * e, 1.62 * e + .05, 0, 0, g, 3 + 14 * q, 1, stage, half=1)
    r.tidy()
    m = r.a != ' '; E = m.copy(); E[1:] |= m[:-1]; E[:-1] |= m[1:]; E[:, 1:] |= m[:, :-1]; E[:, :-1] |= m[:, 1:]
    p.a[E & (p.a != ' ')] = 'k'; p.a[m] = r.a[m]
    for x, y, w, c in ((-6, 0, 4, '3'), (3, 3, 5, 'h'), (10, -2, 3, '2'), (-1, -5, 3, '4')):  # bits that fly out of the break
        X, Y = 64 + x * (1 + q), 110 + y - 34 * sin(min(1, q * 1.0 + .0) * pi) * (.6 + .1 * w)
        k = p.fill(c, P((X - w, Y, 1), (X - w * .2, Y - w * .8, 1), (X + w, Y - w * .1, 1), (X + w * .3, Y + w * .6, 1))); p.fill('1' if c != 'h' else 'g', P((X - w, Y, 1), (X - w * .2, Y - w * .8, 1), (X + w * .3, Y - w * .4, 1), (X - w * .3, Y, 1)), k)
    return p


def toll_ring(q):
    """the blow running out over the floor: a cold wave with a hard bright front that breaks up as it widens, and its fainter echo behind it"""
    p = Pic(128, 72, TOLL); y, x = np.mgrid[0:72, 0:128] + .5; d = np.hypot(x - 64, (y - 36) * 1.8); a = np.arctan2((y - 36) * 1.8, x - 64); r = 12 + 48 * q
    wob = np.sin(a * 7 + q * 5) * 1.2 * q; w = 4.8 - 1.2 * q + np.sin(a * 5 - q * 3) * .8 * q; e = d - r - wob
    p.a[(e < w * .5) & (e > -w)] = 'f'; p.a[(e < w * .5) & (e > -w * .55)] = 'e'; p.a[(e < w * .4) & (e > -w * .2) & ((a < -.6) | (a > 2.2) | (q < .3))] = 'w'
    p.a[(np.sin(a * 6 + 1) + .6 * np.sin(a * 11 + q * 2) > 2.1 - q * 1.15) & (e < w)] = ' '
    i = d - r + 10; p.a[(abs(i) < 1.6) & (np.sin(a * 9 + q * 4) > -.1 + q * .5) & (r > 18)] = 'f'
    return p


def b_first_toll():
    """the First Toll: three states of the same bell, red hot, and its pale answer"""
    from bosses import faint
    s = math.sin; T = [i * pi / 2 for i in range(4)]

    def anims(crack, stage, pal=None):
        F = lambda *a, **k: toll(*a, crack=crack, stage=stage, pal=pal, **k).tidy().edge('k').out(); A = {}
        A['idle'] = (5, [F(6 + s(t) * 2, s(t + 1) * .05, sway=s(t) * 1.5) for t in T]); A['move'] = (7, [F(7 + abs(s(t)) * 3, s(t) * .16, 0, s(t) * .15, sway=s(t - 1) * 4) for t in T])
        A['swing_wind'] = (0, [F(8, .12, sway=-1), F(11, .34, dx=-3, sway=-3), F(13, .52, dx=-6, sway=-4), F(13, .5, dx=-5, glow=1.6, sway=-2)])
        A['swing'] = (0, [F(9, .1, sway=5), F(8, -.45, dx=4, glow=1.6, sway=7), F(10, -.62, dx=6, glow=1.6, sway=2), F(8, -.15, dx=2, sway=-3)])
        return F, A
    for n, c, st in (('first_toll', .34, 1), ('first_toll_2', .6, 2), ('first_toll_3', .86, 3)):
        F, A = anims(c, st)
        A['hush_wind'] = (0, [F(7, 0, -.15), F(9, 0, .35, sway=2), F(11, 0, .8, sway=3)]); A['hush'] = (8, [F(12 + s(t), s(t) * .06, 1.2, s(t) * .12, 1.6, sway=s(t) * 2) for t in T])
        A['drop_wind'] = (0, [F(9), F(17, -.05, sway=2), F(22, .06, glow=1.6, sway=-2), F(23, -.05, glow=1.6, sway=1)]); A['drop'] = (0, [F(10, sway=-2), F(-2, 0, .08, sway=5), F(0, sway=-3)])
        A['stuck'] = (6, [F(0, s(t) * .09, 0, s(t) * .1, 1.6, sway=-s(t) * 3) for t in T]); A['whirl'] = (14, [F(8 + s(i * .785), .1, 0, i * .785, sway=-6) for i in range(8)])
        A['hurt'] = (0, [F(7, .2, .1, .1, 1.6, 4, sway=-5), F(6, -.1, .05, 0, 1.6, -2, sway=4)])
        A['stun'] = (4, [F(-2, 1.42 + s(t) * .05, .5, .35 + s(t) * .12, (.4, 1.6)[i % 2], -2) for i, t in enumerate(T)])
        if st == 3: A['die'] = (0, [F(4, .08, glow=1.6, dx=3, sway=-4), F(2, -.08, glow=1.6, dx=-3, sway=4), F(0, .04, glow=1.6)] + [toll_halves(q).tidy().edge('k').out() for q in (.2, .6, 1)])
        sheet(n, A, 64, 114)
    sheet('first_toll_hot', anims(.6, 2, TOLL_HOT)[1], 64, 114)
    sheet('first_toll_echo', {k: (v[0], [faint(c) for c in v[1]]) for k, v in anims(.6, 2)[1].items()}, 64, 114)
    sheet('toll_ring', {'ring': (14, [toll_ring(q).out() for q in (0, .2, .4, .6, .8, 1)])}, 64, 36)


DONE = {'bigmurmur': b_bigmurmur, 'fathom': b_fathom, 'snaremother': b_snaremother, 'burdock': b_burdock, 'knot': b_knot, 'anvilhead': b_anvilhead, 'gallowind': b_gallowind, 'barnking': b_barnking, 'unpoured': b_unpoured, 'echo_captain': b_echo_captain, 'sexton_crake': b_sexton_crake, 'ringer': b_ringer, 'lamp_keeper': b_lamp_keeper, 'undertow': b_undertow, 'first_toll': b_first_toll}  # finished: move a name here from DRAFT and take its sheet(...) line out of monsters.py / bosses.py
DRAFT = {}  # begun, built only when named


def build(names=None):
    for n in names or DONE: {**DRAFT, **DONE}[n]()
    save_meta()


if __name__ == '__main__':
    build(sys.argv[1:])
