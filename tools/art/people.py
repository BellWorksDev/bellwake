"""Nell, Cob, and everyone on Carrow."""
from doll import *

NELL = look(scarf='#f0e0b8', coat='#b83828', trim='#e0a848', hair='#403878', legs='#484060', boots='#704830')
YESTER = look(scarf='#e0f0f8', coat='#5878a8', trim='#b8d0e8', hair='#8098c0', legs='#485888', boots='#405078', skin='pale', eyes='#3050a0')
SHADE = look(scarf='#a8a8b8', coat='#686878', trim='#9090a0', hair='#505068', legs='#505060', boots='#484858', skin='grey', eyes='#f8f8f8')


def hero(name, L):
    A = {}
    for v in 'dur':
        s = {'d': 1, 'u': -1, 'r': 1}[v]
        A['idle_' + v] = (1.6, [person(L, v), person(L, v, sq=.5)])
        A['walk_' + v] = (9, walk(L, v))
        A['push_' + v] = (6, [person(L, v, st, lean=2 if v == 'r' else 0, arm={'r': (4, 2, 5), 'l': (4, 3, 3)} if v == 'r' else {'r': (0, 3 if v == 'd' else -2, 6 if v == 'd' else -4), 'l': (0, 3 if v == 'd' else -2, 6 if v == 'd' else -4)}, sq=1) for st in (.8, 0, -.8, 0)])
        if v == 'r':
            sw = [dict(arm={'r': (-3, -4, 5)}, lean=-1), dict(arm={'r': (4, -1, 6)}, lean=1.5, step=.9), dict(arm={'r': (2, 5, 6)}, lean=2, step=1)]
            use = dict(arm={'r': (5, 0, 6)}, lean=.8)
            ch = dict(arm={'r': (-3, -3, 5)}, sq=.8)
        elif v == 'd':
            sw = [dict(arm={'r': (3, -4, 3)}, lean=.6), dict(arm={'r': (0, 5, 7)}, step=.8, sq=.6), dict(arm={'r': (-6, 4, 8)}, lean=-1, step=1)]
            use = dict(arm={'r': (-1, 4, 8)}, sq=.5)
            ch = dict(arm={'r': (3, -3, 4)}, sq=.8)
        else:
            sw = [dict(arm={'r': (3, 2, 3)}, lean=.6), dict(arm={'r': (0, -6, -3)}, step=.8), dict(arm={'r': (-6, -5, -3)}, lean=-1, step=1)]
            use = dict(arm={'r': (0, -5, -3)}, sq=.5)
            ch = dict(arm={'r': (3, 1, 4)}, sq=.8)
        A['swing_' + v] = (0, [person(L, v, **k) for k in sw])
        A['use_' + v] = (0, [person(L, v, **use)])
        A['charge_' + v] = (8, [person(L, v, st, **ch) for st in (0, .7, 0, -.7)])
        A['hop_' + v] = (0, [person(L, v, 0, sq=2.2), person(L, v, 1, dy=-2, arm={'r': (3, -1, 3), 'l': (-3, -1, 3)}, cape_sway=2), person(L, v, 0, sq=1.6)])
        def cut(im, d=9):
            o = im.copy()
            o.a[im.h - d:] = 0
            f = Canvas(im.w, im.h).blit(o, 0, d - 3)
            m = f.a[im.h - 3 - 1, :, 3] > 0
            for x in range(im.w):
                if m[x] or (0 < x < im.w - 1 and (m[x - 1] or m[x + 1])):
                    f.put(x, im.h - 3, '#c0e0f0')
            return f
        A['swim_' + v] = (4, [cut(person(L, v, arm={'r': (4, 3, 3), 'l': (-4, 3, 3)})), cut(person(L, v, arm={'r': (5, 1, 3), 'l': (-5, 1, 3)}, dy=.8))])
    A['up'] = (0, [person(L, 'd', arm={'r': (-1, -8, 6)}, look_up=True)])
    A['ring'] = (6, [person(L, 'd', arm={'r': (2, -7, 5)}), person(L, 'd', arm={'r': (4, -6, 5)}, lean=.4)])
    A['hurt'] = (0, [person(L, 'd', blink=True, arm={'r': (4, -2, 3), 'l': (-4, -2, 3)}, lean=-1, dy=-1)])
    A['sad'] = (0, [person(L, 'd', blink=True, sq=1.4)])
    k = person(L, 'd', blink=True, sq=2)
    lie = k.rot90(1)
    o = Canvas(24, 32)
    A['dead'] = (0, [person(L, 'd', blink=True, sq=3), Canvas(32, 32).blit(lie, 0, 9)])
    base = person(L, 'd', arm={'r': (4, -4, 3), 'l': (-4, -4, 3)})
    fall = []
    for q in (.8, .55, .3):
        im = base.img().resize((int(24 * q), int(32 * q)), Image.NEAREST)
        f = Canvas(24, 32); f.blit(Canvas(im.width, im.height, np.array(im)), 12 - im.width // 2, 28 - im.height)
        fall.append(f)
    A['fall'] = (8, fall)
    A['blink'] = (0, [person(L, 'd', blink=True)])
    sheet(name, A)


def cob_frame(step=0, up=0, claw=0, hide=False, crack=False, view='d'):
    c = Clay(20, 18)
    br = ramp('#c89030', 5); leg = ramp('#d86848', 4); cl = ramp('#38a8a0', 4)
    bx = 10
    if not hide:
        for s in (-1, 1):
            for i in range(3):
                a = math.sin(step + i * 2.1) * 1.2
                c.group().limb((bx + s * 3, 12, 0), (bx + s * (5 + i * .9), 15.5 + (a > .6) * -1, i - 1), .9, .6, leg)
            c.group().limb((bx + s * 3, 12, 4), (bx + s * 6.5, 11 - claw * 3, 5), 1, 1, cl)
            c.ball(bx + s * 7, 10 - claw * 4, 6, 2.0 + claw * .3, 1.8, 2, cl)
    y = 11 + (2.5 if hide else 0) - up
    c.group().cone(bx, y - 7, y + 2, 2.6, 5.4, 2, br, curve=-.12)
    c.cone(bx, y + .8, y + 2.6, 5.6, 6.2, 2.4, br)
    c.group().ball(bx, y - 7.4, 3, 1.5, 1.5, 1.5, br)
    if not hide:
        for s in (-1, 1):
            c.group().limb((bx + s * 2, y + 1, 9), (bx + s * 2.4, y - 1.5, 9), .8, .8, leg)
    im = c.render()
    if not hide:
        for s in (-3, 2):
            im.put(bx + s, y - 2, '#f8f8f8'); im.put(bx + s + (0 if s > 0 else 0), y - 1, INK)
    im.put(bx + 2, y - 5, INK); im.put(bx + 3, y - 4, INK)
    if crack:
        for p in ((1, -6), (1, -5), (0, -4), (1, -3), (3, -3)):
            im.put(bx + p[0], y + p[1], INK)
    return im


def cob():
    sheet('cob', {'idle': (2, [cob_frame(), cob_frame(up=.6)]), 'walk': (10, [cob_frame(i * 1.6, up=(i % 2) * .7) for i in range(4)]),
                  'pinch': (8, [cob_frame(claw=1), cob_frame()]), 'hide': (0, [cob_frame(hide=True)]),
                  'talk': (6, [cob_frame(claw=.6), cob_frame(claw=0, up=1)]), 'crack': (2, [cob_frame(crack=True), cob_frame(crack=True, up=.6)])})


VERGER = dict(robe=True, coat='#585070', trim='#a08848', hat='hood', hatc='#403858', skin='#282040', hs='bald', eyes='#f8d048', size=1.05, boots='#282038')
PEOPLE = {
    'osk': dict(hs='bald', beard='#d8d0c8', coat='#48688c', apron='#a88058', skin='tan', wide=1.12),
    'maud': dict(hs='bun', hair='#909098', coat='#385878', trim='#c8b078', hat='cap', hatc='#283850', skin='brown'),
    'vane': dict(hs='long', hair='#d8d8e8', coat='#302848', trim='#c0a048', cape='#483068', robe=True, skin='pale', size=1.18, eyes='#582038'),
    'tamsin': dict(hs='braid', hair='#a05028', coat='#588040', hat='hood', hatc='#486830', boots='#584028'),
    'wren': dict(hs='spiky', hair='#a05028', coat='#90a848', size=.82),
    'aldous': dict(robe=True, coat='#786050', hs='bald', skin='tan', beard='#a09890', trim='#584030'),
    'hesper': dict(hs='curly', hair='#c87830', coat='#4890a8', hat='band', hatc='#e8c040', skin='brown', trim='#f0e8d0'),
    'marl': dict(hs='bun', hair='#282030', coat='#883028', apron='#584838', skin='dark', wide=1.18),
    'ione': dict(hat='knit', hatc='#c04858', coat='#7090b8', glasses=True, hs='long', hair='#282838'),
    'pim': dict(hs='spiky', hair='#e0b048', coat='#50a068', size=.82),
    'dorrit': dict(hat='wide', hatc='#c8a860', hs='bob', hair='#704028', coat='#b86888', apron='#f0e8d8', wide=1.1),
    'wick': dict(hat='top', hatc='#403850', beard='#a8a0a8', hair='#a8a0a8', coat='#604878', trim='#e0b048'),
    'fisher1': dict(hat='wide', hatc='#d0b870', beard='#785038', hair='#785038', coat='#e0b838', skin='tan'),
    'fisher2': dict(hs='bob', hair='#c0a068', coat='#6090a0', hat='knit', hatc='#406080'),
    'sailor': dict(hs='bald', hat='cap', hatc='#e8e8e8', beard='#c06830', coat='#385088', skin='fair', trim='#e8e8e8'),
    'granny': dict(hs='bun', hair='#e0e0e0', coat='#805878', size=.92, apron='#d8c8b0', glasses=True),
    'gramps': dict(hs='bald', beard='#f0f0f0', coat='#706850', size=.94, skin='fair'),
    'girl': dict(hs='braid', hair='#382830', coat='#e0a0a0', size=.8, skin='brown'),
    'boy': dict(hs='bob', hair='#603828', coat='#7088c0', size=.8, skin='tan'),
    'farmer': dict(hat='wide', hatc='#b89850', hs='bob', hair='#483020', coat='#a07848', skin='tan', legs='#405878'),
    'farmwife': dict(hs='bun', hair='#b05828', coat='#689058', apron='#f0e8d8', robe=True),
    'woodsman': dict(hs='spiky', hair='#583828', beard='#583828', coat='#a04030', legs='#404838', wide=1.12),
    'kiteboy': dict(hs='curly', hair='#302028', coat='#e8a838', skin='dark', size=.85, scarf='#4890c8'),
    'kitegirl': dict(hs='bob', hair='#d08038', coat='#58a8b8', size=.85, scarf='#e05858'),
    'miller': dict(hat='cap', hatc='#f0e8d8', beard='#d8a860', coat='#c8b898', wide=1.15),
    'smith1': dict(hs='bald', coat='#604038', apron='#a07850', skin='dark', beard='#282028', wide=1.2),
    'smith2': dict(hs='bob', hair='#c04830', coat='#706878', apron='#604838', hat='band', hatc='#e0d0b0', wide=1.05),
    'merchant': dict(hat='band', hatc='#8048a0', hs='long', hair='#382838', coat='#38805c', trim='#e8c050', robe=True, skin='brown'),
    'monk': dict(robe=True, coat='#605850', hat='hood', hatc='#504840', hs='bald'),
    'watcher': dict(hat='hood', hatc='#d8e0f0', coat='#8898c0', trim='#f0f0f8', hs='bob', hair='#805838', legs='#606888'),
    'watcher2': dict(hat='knit', hatc='#487898', coat='#a0a8b8', hs='spiky', hair='#d8d0c0', beard='#d8d0c0'),
    'bard': dict(hs='long', hair='#d8a048', coat='#985878', trim='#f0d070', hat='cap', hatc='#985878'),
    'pernel': dict(hs='bob', hair='#403878', coat='#e0e0f0', trim='#a0b8d8', scarf='#f0e0b8', size=.8, skin='pale'),
    'verger': VERGER,
    'chanter': dict(VERGER, coat='#704858', hatc='#583048', trim='#d0c0a0'),
    'captain': dict(VERGER, coat='#383050', trim='#d8a840', cape='#803048', size=1.15, wide=1.1),
}


def build():
    hero('nell', NELL)
    hero('yesternell', YESTER)
    hero('shade', SHADE)
    cob()
    for k, v in PEOPLE.items():
        npc(k, **v)
    # Vane gets a few of his own
    L = look(**PEOPLE['vane'])
    a = SPRITES['vane']
    fr = {}
    for v in 'dur':
        fr['idle_' + v] = (1.4, [person(L, v), person(L, v, sq=.5)]); fr['walk_' + v] = (6, walk(L, v))
        fr['cast_' + v] = (4, [person(L, v, arm={'r': (5, -5, 4), 'l': (-5, -5, 4)}, cape_sway=1), person(L, v, arm={'r': (6, -6, 4), 'l': (-6, -6, 4)}, cape_sway=-1)])
    fr['take'] = (0, [person(L, 'd', arm={'r': (0, -2, 8)})])
    fr['kneel'] = (1.4, [person(L, 'd', sq=4), person(L, 'd', sq=4.6, blink=True)])
    fr['up'] = fr['cast_d']; fr['blink'] = (1, [person(L, 'd', blink=True)])
    fr['smite'] = (0, [person(L, 'd', arm={'r': (3, -7, 4), 'l': (-3, -7, 4)}, cape_sway=2), person(L, 'd', arm={'r': (1, 6, 6), 'l': (-1, 6, 6)}, sq=1.5)])
    sheet('vane', fr)


if __name__ == '__main__':
    build(); save_meta()
