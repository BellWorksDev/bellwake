"""The small animals of the maps, seen from the side, facing right (the game mirrors them): python tools/art/critters.py [name ...]
Drawn with draw.py like the bosses in beasts.py. DONE is what a plain run builds."""
import math, sys
from draw import Pic
from beasts import P
from pix import sheet, save_meta

FOWL = {'k': '#181428', '1': '#f8f8f0', '2': '#d8dce8', '3': '#a0a8c8', 'g': '#a89c90', 'G': '#7c7078', 'D': '#544c5c', 'o': '#f0a038', 'O': '#b85c20', 'p': '#f0e0b0', 'q': '#c09860', 'w': '#ffffff'}


def goose(hx=19.5, hy=11.5, step=None, dy=0., wing=0., gape=0, hat=0, shut=0, tail=0.):
    """hx, hy: the head; step 0..3: walking; wing 0..1: spread and lifted; gape: beak open; hat: folded out of a poster"""
    p = Pic(40, 34, FOWL); y = 23 + dy; x = 13; B = lambda: p.pose(x, y, .86, .86)
    lift = {None: (0, 0, 0, 0), 0: (2, 0, -2, 0), 1: (0, 0, 0, 2), 2: (-2, 0, 2, 0), 3: (0, 2, 0, 0)}[step]
    for n, c in ((1, 'O'), (0, 'o')):  # the far leg is the darker one
        fx, fy = x - 1 + 3 * n + lift[2 * n], 31 - lift[2 * n + 1]
        p.stroke(c, P((x + 3 * n, y + 3), (fx, fy - 1)), 1.5); p.rows(int(round(fx)), int(fy) - 1, [c + c + '.', c + c + c])
    B()
    if wing:  # the far wing, a step ahead of the near one
        w = wing; p.fill('G', P((x + 7, y - 3), (x + 8, y - 6 - 6 * w), (x + 7, y - 8 - 9 * w, 1), (x + 4, y - 6 - 8 * w), (x + 3, y - 7 - 6 * w, 1), (x + 1, y - 4 - 4 * w), (x, y - 2)))
    body = p.fill('1', P((x + 7.5, y - 2), (x + 7.5, y + 2), (x + 3, y + 5), (x - 4, y + 4.6), (x - 8, y + .5), (x - 10.6, y - 4.4 - tail, 1), (x - 6, y - 3.4), (x, y - 4.6), (x + 5, y - 4.4)))
    p.fill('2', P((x + 8, y + 1.6), (x + 3, y + 3), (x - 4, y + 2.4), (x - 9, y - 1), (x - 9, y + 6), (x + 7, y + 7)), body)
    p.fill('3', P((x + 6, y + 4), (x, y + 4), (x - 5, y + 3), (x - 8, y + .5), (x - 8, y + 7), (x + 6, y + 7)), body)
    p.tf = None; low = hy > y - 5  # upright the neck bends back a little, stretched or down it arches over
    mid = ((x + 5 + hx) / 2 + (-.6 if low else 1.2), (y - 2 + hy) / 2 + (-2. if low else 0))
    neck = p.stroke('1', P((x + 3.6, y), mid, (hx, hy)), 5.6, 3.2, mid=3.8)
    p.stroke('2', P((x + 2.6, y + 1), (mid[0] - 1.5, mid[1] + .8), (hx - 1.5, hy + .6)), 2, 1, neck); B()
    if wing:
        w = wing; m = p.fill('g', P((x + 3.4, y + 1), (x + 3.4, y - 4), (x + .6, y - 5 - 8 * w), (x - 4, y - 7 - 10 * w, 1), (x - 4.6, y - 5 - 6.4 * w), (x - 8, y - 5.6 - 7 * w, 1), (x - 7.4, y - 4 - 3.6 * w), (x - 10.6, y - 3.4 - 4 * w, 1), (x - 7.6, y - .6), (x - 2, y + 2)))
        for q in (((x - .4, y - 1), (x - 4.4, y - 5 - 6.4 * w)), ((x - 2.4, y), (x - 7.2, y - 4 - 3.6 * w))): p.stroke('D', P(*q), .8, 1.1, m)
        for q in (((x - 1.4, y - 3 - 2 * w), (x - 3.6, y - 6 - 9 * w)), ((x - 4, y - 2 - w), (x - 7.6, y - 5 - 6 * w)), ((x - 4.6, y - .6), (x - 10, y - 3 - 3.6 * w))): p.stroke('G', P(*q), 1, 1.6, m)
        p.stroke('1', P((x + 3, y - 2), (x + 2.4, y - 5 - 3 * w), (x - 1, y - 6 - 8.4 * w)), 1.8, 1, m)
    else:
        m = p.fill('g', P((x + 4, y - 2.6), (x + 3, y + 1.4), (x - 3, y + 1.6), (x - 9.6, y - 3.2, 1), (x - 4, y - 3.8), (x + 1, y - 4.4)))
        p.stroke('G', P((x + 3, y + .6), (x - 2, y + .8), (x - 9, y - 2.8)), 1.6, 1, m); p.stroke('1', P((x + 3, y - 1), (x - 1, y - .6), (x - 4, y - 1.4)), .9, .8, m)
        p.stroke('D', P((x - 3, y + 1.4), (x - 9, y - 2.6)), 1, .8, m)
    p.tf = None; p.fill('1', P((hx - 2.4, hy), (hx - .6, hy - 2.5), (hx + 2, hy - 1.8), (hx + 2.8, hy + .4), (hx + 1, hy + 2.2), (hx - 1.4, hy + 2)))
    ix, iy = int(hx), int(hy)
    if gape: p.rows(ix + 2, iy - 2, ['.oo.', 'oooo', 'O...', 'oOO.', '.ooo'][:5])
    else: p.rows(ix + 2, iy - 1, ['oo..', 'oooo', 'OO..'])
    p.rows(ix + 1, iy - 1, ['3' if shut else 'k'])
    if hat: p.rows(ix - 4, iy - 7, ['....w....', '...wpp...', '..wpqpq..', '.wpppqpq.', 'qwwwwwppq', '.qqqqqqq.'])
    return p.tidy().edge('k').out()


def b_goose():
    A = {'idle': (2, [goose(), goose(), goose(hy=12.2, tail=.8), goose(shut=1)]),
         'walk': (7, [goose(20, 11.8, 0, 0), goose(21.2, 11, 1, -1), goose(20, 11.8, 2, 0), goose(19, 11, 3, -1)]),
         'peck': (5, [goose(23.4, 25), goose(24, 28), goose(23.4, 26), goose(24.4, 28, gape=1)]),
         'honk': (6, [goose(21, 12, wing=.4), goose(25.4, 14.4, wing=1, gape=1, dy=-1), goose(26, 15.6, wing=.75, gape=1), goose(25.4, 14.4, wing=1, gape=1, dy=-1)]),
         'hat': (2, [goose(hat=1), goose(hat=1), goose(hy=12.2, tail=.8, hat=1), goose(hat=1, shut=1)])}
    sheet('goose', A, 14, 32)


TABBY = {'k': '#181428', 'g': '#9498a4', 'l': '#bcc0c8', 'G': '#646878', 'D': '#444658', 'w': '#f4f0e8', 'W': '#ccc8d0', 'p': '#e89898', 'e': '#c8d848'}
CAT = {'open': ['.g.....g.', '.gg...gg.', '.gpGgGpg.', 'ggGgGgGgg', 'gekggekgg', 'Gggwwwggg', 'GgwwpwwgG', '.WwwwwwW.'],
       'shut': ['.g.....g.', '.gg...gg.', '.gpGgGpg.', 'ggGgGgGgg', 'ggggggggg', 'GDDwwDDgg', 'GgwwpwwgG', '.WwwwwwW.']}


def cat_sit(t=0, eyes='open'):
    """t 0..3: where the tip of the tail is"""
    p = Pic(30, 24, TABBY)
    tip = [((4.6, 18.6), (3, 16.4)), ((3.8, 17.4), (4.4, 13.6)), ((4, 16.6), (6, 12.8)), ((3.8, 17.8), (3.2, 14.4))][t]
    p.stroke('g', P((10, 20.6), (6.6, 20.8), *tip), 2.4, 2.); p.stroke('D', P(tip[0], tip[1]), 1, 2.2, on='g')
    b = p.fill('g', P((13, 11), (17.6, 12), (18.6, 15.4), (18, 21.6), (9.4, 21.8), (7.4, 19.4), (8.4, 15.6), (10.8, 12.6)))
    p.fill('l', P((12.4, 12), (10, 14.4), (8.8, 17), (10.4, 16.8), (12.4, 14.4)), b)
    for q in (((9.4, 12.8), (12.8, 14.8)), ((7.8, 15.2), (11.4, 16.6)), ((7.4, 18), (10, 18.8))): p.stroke('D', P(*q), 1.1, .7, b)
    p.fill('w', P((14.8, 11), (18.6, 12), (19, 16.6), (16.8, 17), (15, 14.6)), b)
    p.stroke('G', P((13.4, 16.4), (11.6, 18), (12, 20)), .9, .8, b)  # the thigh
    p.rows(14, 17, ['GgGgg', 'GgGgg', 'GgGgg', 'GgGgg', 'GwGww']); p.rows(10, 21, ['wwW'])
    p.rows(11, 5, CAT[eyes])
    return p.tidy().edge('k').out()


def cat_walk(n):
    p = Pic(30, 24, TABBY); d = n % 2
    F = [(2.6, 0, -2.6, 0), (1, 1, -1, 0), (-2.6, 0, 2.6, 0), (-1, 0, 1, 1)][n]
    y = 14 - d
    for x, a, up, c in ((10.6, F[2], F[3], 'G'), (17, F[0], F[1], 'G')):
        p.stroke(c, P((x, y + 2), (x + a * .4, 19), (x + a, 20.6 - up)), 2.2, 1.8); p.rows(int(x + a), 21 - up, ['WW'])
    p.stroke('g', P((8, y), (5.2, y - 1), (4, y - 4), (4.8 + d, y - 7.6)), 2.4, 2.); p.stroke('D', P((4.2, y - 5), (4.8 + d, y - 7.6)), 1.4, 2.2, on='g')
    b = p.fill('g', P((8, y - 2.6), (12, y - 2), (17, y - 3), (19.6, y), (18, y + 3), (12, y + 2.8), (8.4, y + 3.2), (6.6, y)))
    p.fill('l', P((8, y - 2.6), (12, y - 1.9), (17, y - 2.6), (17, y - 1.2), (12, y - .4), (8, y - 1)), b)
    for x in (9.4, 12, 14.6): p.stroke('D', P((x, y - 3), (x + .7, y + .8)), 1.1, .7, b)
    p.fill('W', P((10.6, y + 2), (16, y + 2), (16, y + 4), (10.6, y + 4)), b)
    for x, a, up in ((8.4, F[0], F[1]), (15.4, F[2], F[3])):
        p.stroke('g', P((x, y + 1), (x + a * .4 - .4, 18.6), (x + a, 20.6 - up)), 2.8, 1.9); p.rows(int(x + a), 21 - up, ['ww'])
    p.rows(16, y - 8, CAT['open'])
    return p.tidy().edge('k').out()


def cat_sleep(u=0):
    p = Pic(30, 24, TABBY)
    b = p.fill('g', P((6, 18.6), (6.8, 14.8 - u), (11, 12.4 - u), (16, 13 - u), (20, 16), (20, 20.4), (16, 22), (8.6, 21.8)))
    p.fill('l', P((7.6, 14.6 - u), (11, 12 - u), (16, 12.6 - u), (15, 14.4 - u), (11, 14 - u), (8.6, 16 - u)), b)
    for q in (((9, 12 - u), (9.6, 16.4)), ((12.2, 11.6 - u), (12, 16)), ((6.6, 14.6 - u), (7.8, 18))): p.stroke('D', P(*q), 1.2, .8, b)
    p.rows(14, 13, CAT['shut'])
    q = P((6.8, 17.4), (7.8, 20.4), (12, 20.8), (16, 20.8)); p.stroke('D', q, 4, 3.4); p.stroke('g', q, 2.4, 2.); p.stroke('l', P((8, 19.4), (12, 20), (14, 20)), .8, .8, on='g')
    p.stroke('D', P((15.4, 20.8), (17, 20.8)), 2.2, 2.)
    return p.tidy().edge('k').out()


def b_cat():
    A = {'sit': (4, [cat_sit(0), cat_sit(0), cat_sit(1), cat_sit(2), cat_sit(2), cat_sit(3), cat_sit(0), cat_sit(0, 'shut')]),
         'walk': (7, [cat_walk(n) for n in range(4)]),
         'sleep': (1, [cat_sleep(), cat_sleep(1)])}
    sheet('cat', A, 13, 22)


WREN = {'k': '#181428', 'b': '#a8683c', 'B': '#6c4028', 'l': '#d89c60', 'c': '#f4e0b8', 'o': '#e8a840', 'r': '#c84840', 't': '#8c7048', 'T': '#5c4838', 'y': '#c8a868'}
WREN_BODY = ['....bbb...', '...bbbbb..', '...bcccbb.', '..bbbbkbb.', '.bBbbbccc.', 'bbBBbbccc.', 'bbBlBbcc..', '.bbbbccc..', '..bbccc...']


def wren(x=5, y=7, tail=0, beak=0, legs=1, nest=0):
    """x, y: the top left corner of the body; tail 0 slanted, 1 straight up, 2 low; beak 0 shut, 1 open, 2 wide open, lifted; nest: it sits in one"""
    p = Pic(28, 23, WREN); x += 2
    T = [['b.', 'Bb', '.Bb', '..Bb'], ['bB', 'bB', 'lB', 'bB', '.bB'], ['bb..', '.BBbb']][tail]
    p.rows(x - (2 if tail < 2 else 4), y + (5 - len(T) + 1 if tail < 2 else 5), T)
    if legs: p.rows(x + 3, y + 9, ['T.T', 'TT.TT'][:legs])
    p.rows(x, y, WREN_BODY)
    p.rows(x + 9, y + (3 if beak < 2 else 1), [['oo'], ['.o', 'r.', 'oo'], ['.oo', 'rr.', 'ooo']][beak])
    if nest:
        n = p.fill('t', P((5, 14, 1), (9, 15.4), (17, 15.4), (22, 14, 1), (21, 18.6), (17, 20.4), (10, 20.4), (6, 18.6)))
        for q in (((6, 15), (12, 17), (20, 15.6)), ((7, 19), (14, 18), (21, 17))): p.stroke('T', P(*q), 1, 1, n)
        for q in (((6, 17), (11, 19.4), (16, 19.6)), ((12, 16), (17, 17.4), (21, 15)), ((6, 14.6), (9, 16))): p.stroke('y', P(*q), .8, .8, n)
        p.rows(3, 13, ['T', '.t']); p.rows(22, 12, ['.T', 't.']); p.rows(7, 20, ['T', 'T']); p.rows(19, 20, ['T', '.T'])
    return p.tidy().edge('k').out()


def b_wren():
    A = {'idle': (3, [wren(), wren(), wren(tail=1), wren(), wren(y=8, legs=1), wren()]),
         'hop': (8, [wren(y=9, legs=0), wren(y=5, tail=2, legs=2), wren(y=3, tail=2, legs=2), wren(y=8)]),
         'sing': (8, [wren(tail=1, beak=1), wren(y=6, tail=1, beak=2, legs=2), wren(tail=1, beak=1), wren(y=6, tail=1, beak=2, legs=2)]),
         'nest': (2, [wren(7, 7, legs=0, nest=1), wren(7, 7, legs=0, nest=1), wren(7, 7, tail=1, legs=0, nest=1)])}
    sheet('bird_wren', A, 13, 18)


FROG = {'k': '#181428', 'g': '#58a848', 'G': '#2c6c44', 'l': '#a8d860', 'c': '#f4ecc0', 'C': '#ccbc88', 'w': '#f8f8f0', 'y': '#f0c040', 'r': '#b84858', 'R': '#702844'}
FROG_SIT = ['..........yyy...', '.........gykyg..', '........ggykygg.', '.....gggggggggg.', '...ggllgggggggGG', '..gglgggGgGGGGcc', '.gglgGgggggccccc',
            '.gggggggggccccc.', 'gggGGGgggGcccCC.', 'gGgggGGggGcCCgg.', 'gGggggGgggGg.gG.', '.GGgggG.ggG..gg.', '..gggggg.ggg.ggg']


def frog(puff=0., mouth=0, blink=0, y=7):
    p = Pic(34, 26, FROG); x = 7
    p.rows(x, y, [r[:8] + '.' * 8 if mouth and n < 7 else r for n, r in enumerate(FROG_SIT)])
    if blink: p.rows(x + 10, y, ['ggg', 'GGG', 'ggg'])
    if puff:
        m = p.fill('c', P((x + 9.6, y + 6), (x + 14, y + 5.6), (x + 15 + 2.4 * puff, y + 7 + puff), (x + 14 + 1.6 * puff, y + 9.6 + 1.6 * puff), (x + 10.4, y + 10 + puff), (x + 8.6, y + 8)))
        p.fill('C', P((x + 9, y + 8.6 + puff), (x + 14, y + 8.8 + puff), (x + 17, y + 7 + puff), (x + 17, y + 13), (x + 9, y + 13)), m)
        p.rows(x + 13, y + 7, ['w', 'w'])
    if mouth:  # held wide open, the tongue lies in it
        p.rows(x + 6, y - 3, ['...yyy....', '..gykyggg.', '..gykygggg', '.ggggggggg', 'ggggGRRRRG', 'gggGRRRRR.', 'gggRRrrr..', 'ggGRrrrrr.', 'ggGRrrrrrr', 'gggGcccccc', '..ggcccccc', '..gGcccCC.'])
    return p.tidy().edge('k').out()


def frog_leap(up):
    p = Pic(34, 26, FROG); y = [11, 6, 9][up]
    if up < 2:  # the long hind legs trail behind
        for c, d in (('G', 1.5), ('g', 0)): p.stroke(c, P((12, y + 4 + d), (7, y + 5 + d), (6, y + 8 + d), (2, y + 10 + d)), 3.4, 1.4); p.rows(1, int(y + 9 + d), [c * 3, c + '.' + c])
    else:
        p.stroke('G', P((13, y + 5), (10, y + 8), (14, y + 10)), 3.4, 1.6)
    b = p.fill('g', P((8, y + 3), (13, y - .6), (19, y - 1), (24, y + 1), (24.6, y + 3), (20, y + 6), (13, y + 7), (9, y + 6)))
    p.fill('c', P((25, y + 2.8), (18, y + 3), (13, y + 5), (11, y + 9), (24, y + 9)), b); p.stroke('G', P((24.6, y + 2.6), (19, y + 2.8), (17, y + 3.6)), .9, .8, b)
    p.stroke('l', P((10, y + 1.6), (13, y + .4), (17, y + .2)), 1, .8, b)
    p.stroke('g', P((18, y + 4), (22, y + 7), (25, y + (6 if up < 2 else 9))), 2.4, 1.4); p.rows(24, int(y + (6 if up < 2 else 9)), ['ggg'])
    p.rows(19, y - 3, ['.yyy.', 'gykyg', 'gykyg'])
    return p.tidy().edge('k').out()


def b_frog():
    A = {'sit': (3, [frog(), frog(.25), frog(), frog(.25), frog(), frog(blink=1)]),
         'croak': (6, [frog(.4), frog(1), frog(1.5), frog(1.4), frog(1.5), frog(.6)]),
         'jump': (8, [frog(y=8), frog_leap(0), frog_leap(1), frog_leap(2), frog(y=8)]),
         'open': (1, [frog(mouth=1)])}
    sheet('frog', A, 15, 20)


MONK = {'k': '#181428', 'F': '#a09890', 'D': '#706860', 'l': '#d0c8c0', 'h': '#e8e0d8', 'r': '#f0a088', 'R': '#b84840', 'v': '#58a0b8', 'V': '#d8e8f0', 't': '#f8f8f0', 'T': '#b8c4dc', 'b': '#4878c0'}
MONK_HEAD = ['....FFFFFF....', '..FFhhhhllFF..', '.FlhhllllllFD.', '.FlllrrrrllFD.', 'RFlrrrrrrrrFDR', 'rFlrkrrrrkrFDr', '.FlrkrrrrkrFD.', '.FFlrrRRrrlFD.', '..FFlrrrrlFD..', '...DFllllFD...']
MONK_SHUT = {5: 'rFlrrrrrrrrFDr', 6: '.FlkkrrrrkkFD.'}
MONK_BODY = ['...FlhhhhlF...', '..FlhhhhhhlFD.', '.FlFhhhhhhFlFD', '.FlFlhhhhlFlFD', '.FFrRlllhRrFDD', '.FlFFDllDFFlFD', '..rrrFDDFrrrD.']


def monk(head=0, shut=0, bath=None, towel=0):
    """the smallest monkey of the hot lakes, from the front; bath 0..3: in the water up to its chin; towel: folded on its head"""
    p = Pic(26, 26, MONK); x = 6; y = 5 if bath is None else 10
    p.rows(x, y + 9, MONK_BODY if bath is None else MONK_BODY[:3])
    p.rows(x, y + head, [MONK_SHUT.get(n, r) if shut else r for n, r in enumerate(MONK_HEAD)])
    if towel: p.rows(x + 2, y + head - 3, ['.ttttttT..', 'tttttttttT', 'bbbbbbbbbT', 'tttttttTTT', '.TTTTTTTT.'][:4])
    p.tidy().edge('k')
    if bath is not None:                                          # under the water line nothing shows; two rings run outward, steam rises
        p.a[22:] = ' '; g = bath / 4
        for r, c in ((9 + 2 * g, 'v'), (7.4 + 2 * g, 'V')):
            for n in range(90):
                t = n * math.tau / 90; i, j = round(12.5 + math.cos(t) * r), round(21 + math.sin(t) * r * .3)
                if (n + bath * 4) % 30 > 7 and p.a[j, i] == ' ': p.a[j, i] = c
        for i, j in ((3, 14), (22, 10)):
            for n in range(3): p.a[j - bath - n, i + (0, 1, 1, 0)[(bath + n) % 4]] = 'V'
    return p.out()


def b_monkey_small():
    A = {'sit': (3, [monk(), monk(), monk(1), monk(1), monk(), monk(shut=1)]),
         'bathe': (3, [monk(bath=0), monk(bath=1), monk(bath=2, shut=1), monk(bath=3, shut=1)]),
         'towel': (3, [monk(bath=0, shut=1, towel=1), monk(bath=1, shut=1, towel=1), monk(bath=2, shut=1, towel=1), monk(bath=3, towel=1)])}
    sheet('monkey_small', A, 13, 21)


DONE = {'cat': b_cat, 'goose': b_goose, 'bird_wren': b_wren, 'frog': b_frog, 'monkey_small': b_monkey_small}
DRAFT = {}  # begun, built only when named


def build(names=None):
    for n in names or DONE: {**DRAFT, **DONE}[n]()
    save_meta()


if __name__ == '__main__':
    build(sys.argv[1:])
