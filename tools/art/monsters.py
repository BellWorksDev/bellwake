"""Everything that wants to stop Nell."""
from doll import *
import random
S, Cc = math.sin, math.cos


# ---------------------------------------------------------------- hurt and defeat
# A pose bends the shapes before they are drawn, so the pictures stay clean at every angle. POSE None = the plain drawing.
POSE = None
PAD = 24
_Clay = Clay


def _fwd(p, w, h, x, y):
    """where a point of the plain drawing lands under pose p"""
    cx, cy = w / 2, h * p.get('pivot', .55)
    u, v = (x - cx) * p.get('sx', 1), (y - cy) * p.get('sy', 1)
    a = p.get('rot', 0)
    return cx + u * Cc(a) - v * S(a), cy + u * S(a) + v * Cc(a)


class Clay(_Clay):
    def __init__(self, w, h):
        if POSE is None:
            super().__init__(w, h); return
        super().__init__(w + PAD * 2, h + PAD * 2)
        self.base = (w, h)
        cx, cy, a = w / 2, h * POSE.get('pivot', .55), POSE.get('rot', 0)
        u, v = self.X - PAD - cx, self.Y - PAD - cy
        self.X = cx + (u * Cc(a) + v * S(a)) / POSE.get('sx', 1)
        self.Y = cy + (-u * S(a) + v * Cc(a)) / POSE.get('sy', 1)

    def slab(self, pts, z, r=None, n=(0, 0, 1), bias=0):
        if POSE is not None:
            pts = [tuple(v + PAD for v in _fwd(POSE, *self.base, *q[:2])) for q in pts]
        return super().slab(pts, z, r, n, bias)

    def render(self, *a, **k):
        im = super().render(*a, **k)
        return im if POSE is None else Posed(im, *self.base)


class Posed(Canvas):
    """details drawn on top follow the pose"""
    def __init__(self, im, w, h):
        super().__init__(im.w, im.h, im.a); self.base = (w, h)

    def at(self, x, y):
        x, y = _fwd(POSE, *self.base, x, y)
        return x + PAD, y + PAD

    def put(self, x, y, c, alpha=255):
        x, y = self.at(int(x) + .5, int(y) + .5); Canvas.put(self, math.floor(x), math.floor(y), c, alpha)

    def get(self, x, y):
        x, y = self.at(int(x) + .5, int(y) + .5); return Canvas.get(self, math.floor(x), math.floor(y))

    def rect(self, x, y, w, h, c, alpha=255):
        x, y, w, h = int(x), int(y), int(w), int(h)
        return self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)

    def ellipse(self, cx, cy, rx, ry, c, alpha=255):
        return self.poly([(cx + Cc(i * .4) * rx, cy + S(i * .4) * ry) for i in range(16)], c)

    def poly(self, pts, c):
        t = Canvas(self.w, self.h, self.a); t.poly([self.at(*q) for q in pts], c); return self

    def line(self, x0, y0, x1, y1, c, th=1):
        t = Canvas(self.w, self.h, self.a); t.line(*self.at(x0 + .5, y0 + .5), *self.at(x1 + .5, y1 + .5), c, th); return self


    def blit(self, o, x=0, y=0, flip=False, alpha=None):
        Canvas(self.w, self.h, self.a).blit(o, x, y, flip, alpha); return self


def blank(w, h):
    return Canvas(w, h) if POSE is None else Posed(Canvas(w + PAD * 2, h + PAD * 2), w, h)


def posed(fn, foot=None, lift=0, dx=0, holes=0, **p):
    """fn() drawn in a pose, standing on the same ground line and on a picture of the same size as the plain one"""
    global POSE
    b = fn(); w, h = b.w, b.h
    if foot is None:
        foot = int(np.where(b.a[..., 3].any(1))[0].max())
    POSE = p
    try:
        im = fn()
    finally:
        POSE = None
    a = im.a
    if holes:
        by = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
        yy, xx = np.indices(a.shape[:2]); a[by[yy % 4, xx % 4] < holes] = 0
    ys, xs = np.where(a[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if x1 - x0 >= w or y1 - y0 >= h:       # does not fit: draw it a little smaller (only in the direction that is too long)
        q = dict(p); t = abs(Cc(p.get('rot', 0))) > .7
        for over, ax in ((x1 - x0 >= w, 'sx' if t else 'sy'), (y1 - y0 >= h, 'sy' if t else 'sx')):
            if over:
                q[ax] = q.get(ax, 1) * .95
        return posed(fn, foot, lift, dx, holes, **q)
    ox = min(max(x0 - PAD + dx, 0), max(0, w - 1 - (x1 - x0))); oy = max(0, foot - int(lift) - (y1 - y0))
    out = Canvas(w, h); cut = a[y0:y1 + 1, x0:x1 + 1][:h - oy, :w - ox]
    out.a[oy:oy + cut.shape[0], ox:ox + cut.shape[1]] = cut
    return out


def chips(w, h, foot, rs, k, n=8, size=4, seed=1, rx=None, top=.2, hop=3):
    """a body in pieces: k 0 = just burst, 1 = a heap on the ground"""
    rnd = random.Random(seed); c = _Clay(w, h); rx = rx or w * .3
    for i in range(n):
        q = size * (.65 + rnd.random() * .5); a0 = rnd.random() * 6.3 + k * 2
        x0 = w / 2 + (rnd.random() - .5) * 2 * rx * .8; y0 = h * top + rnd.random() * (foot - h * top)
        x1 = w / 2 + (i - (n - 1) / 2) / max(1, n - 1) * 2 * (w / 2 - q - 1); y1 = foot - q * .6 - (rnd.random() * q * .8 if 0 < i < n - 1 else 0)
        x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k * k - S(k * math.pi) * hop
        m = rnd.choice([3, 4, 5]); pts = [(x + Cc(a0 + j * 6.283 / m) * q, min(foot + .5, y + S(a0 + j * 6.283 / m) * q * .8)) for j in range(m)]
        c.group().slab(pts, i, rs[i % len(rs)], n=(rnd.random() - .7, rnd.random() - .9, .6))
    return c.render(thr=99)


def shut(im, pts, c='#f8f8f8', h=2, k=1, m=None):
    """eyes pressed together: > <"""
    m = sum(p[0] for p in pts) / len(pts) if m is None else m
    for x, y in pts:
        s = -1 if x < m else 1
        dark = sum(int(v) for v in im.get(x, y + h - 1)[:3]) < 300
        for j in (-1, 0, 1):
            for i in range(k):
                im.put(x + s * abs(j) * k, y + h // 2 + j * k + i, c if dark else INK)
                if k > 1:
                    im.put(x + s * abs(j) * k + 1, y + h // 2 + j * k + i, c if dark else INK)


def eyes(im, pts, c='#f8f8f8', p=INK, h=2):
    if POSE is not None:
        return shut(im, pts, c, h)
    for x, y in pts:
        for j in range(h):
            im.put(x, y + j, c)
        if p:
            im.put(x, y + h - 1, p)


def murmur(t, big=1.0, ang=False, col='#8890b8'):
    w = int(20 * big); c = Clay(w, w + 2)
    r = ramp(col, 5); cx = w / 2
    b = big
    c.ball(cx, 9 * b, 0, 7 * b, 6.6 * b, 6 * b, r)
    for i in range(5):
        a = i / 4 * 2 - 1
        q = S(t + i * 1.7)
        c.limb((cx + a * 5 * b, 11 * b, -abs(a)), (cx + a * 6 * b + q * 1.5 * b, (16 + S(t + i) * 1.6) * b, 0), 2.3 * b, .6 * b, r)
    c.limb((cx - 1 * b, 4 * b, 0), (cx + (3 + S(t)) * b, 1.6 * b, 0), 2.6 * b, .7 * b, r)
    im = c.render()
    if POSE is not None:
        shut(im, [(int(cx + s * 2.6 * b - .5), int(8 * b)) for s in (-1, 1)], INK if b > 1 else '#f8f8f8', h=int(3 * b), k=int(b))
        im.rect(cx - 1 * b, 12.5 * b, 2 * b, 2 * b, INK); return im
    for s in (-1, 1):
        ex, ey = int(cx + s * 2.6 * b - (.5 if s > 0 else .5)), int(8 * b)
        k = max(1, int(1.6 * b))
        im.rect(ex, ey, k, int(3 * b), INK)
        im.put(ex, ey, '#f8f0c0')
        if ang:
            im.put(ex - s, ey - 1, INK)
    if ang:
        im.rect(cx - 2 * b, 12.5 * b, 4 * b, 2 * b, INK)
    return im


def thimble(t, flip=False, view='d'):
    c = Clay(20, 18); m = ramp('#a0a8b8', 5); b = ramp('#784838', 4)
    if flip:
        for i in range(3):
            for s in (-1, 1):
                c.limb((10 + s * 3, 10, 2), (10 + s * (6 + S(t + i) * 1), 4 + i * 3, 4), .8, .6, b)
        c.group().ball(10, 11, 0, 6.5, 5, 4, b)
        im = c.render(); eyes(im, [(7, 13), (11, 13)], h=1); return im
    for i in range(3):
        for s in (-1, 1):
            c.limb((10 + s * 4, 12, 0), (10 + s * 7.4, 13 + i * 1.3 - 1 + (S(t + i * 2 + s) > .3), 0), .8, .6, b)
    c.group().ball(10, 13.4, 1, 4.8, 3, 4, b)
    c.group().cone(10, 4, 12.6, 4.2, 6.8, 3, m, curve=.12)
    c.ball(10, 4.4, 4, 4.4, 2.2, 3, m)
    c.group().cone(10, 11.4, 13, 7, 7.4, 3.6, ramp('#d0a848', 4))
    im = c.render()
    for y in (6, 8, 10):
        for x in range(5 + (y // 2) % 2, 16, 2):
            if im.get(x, y)[3]:
                im.put(x, y, mix(tuple(int(v) for v in im.get(x, y)[:3]), INK, .4))
    if view == 'd':
        eyes(im, [(8, 14), (11, 14)], '#f8e060', None, 1)
    return im


def burrback(t, roll=False):
    c = Clay(22, 20); g = ramp('#78883c', 5); br = ramp('#b08050', 4)
    cx, cy = 11, 11
    n = 11
    for i in range(n):
        a = (i / n) * 6.283 + (t if roll else 0)
        if not roll and .6 < a < 2.5:
            continue
        c.limb((cx + Cc(a) * 5, cy + S(a) * 5, 0), (cx + Cc(a) * 9.2, cy + S(a) * 8.2, 0), 1.7, .3, g)
    c.ball(cx, cy, 1, 6.8, 6.4, 6, g)
    for i in range(6):
        a = i * 1.05 + (t if roll else .3)
        x, y = cx + Cc(a) * 3.4, cy + S(a) * 3
        if roll or y < cy + 1:
            c.limb((x, y, 6), (x + Cc(a) * 2, y + S(a) * 2 - .5, 9), 1.2, .3, g, bias=.15)
    if not roll:
        for s in (-1, 1):
            c.group().ball(cx + s * 3.4, 17.6 - (S(t) * s > .3), 3, 2, 1.4, 2, br)
        c.group().ball(cx, 13.4, 5, 4.2, 3.5, 4, br)
    im = c.render()
    if not roll:
        eyes(im, [(9, 12), (12, 12)], INK, None, 2); im.put(10, 15, '#582820'); im.put(11, 15, '#582820')
    return im


def gull(t, dive=False):
    c = Clay(28, 20); w = ramp('#b8b8d0', 5); d = ramp('#585878', 4); o = ramp('#e8a030', 4)
    cx, cy = 14, 12
    f = S(t) * 5
    for s in (-1, 1):
        if dive:
            c.group().limb((cx + s * 3, cy - 2, 0), (cx + s * 7, cy - 8, -1), 2.4, .8, d)
        else:
            c.group().limb((cx + s * 3, cy - 1, 1), (cx + s * 8, cy - 2 - f * .6, 1), 2.2, 1.9, w)
            c.limb((cx + s * 8, cy - 2 - f * .6, 1), (cx + s * 12.5, cy - 1 + f * .7, 1), 1.8, .6, d)
    c.group().ball(cx, cy, 2, 4, 4.6, 4, w)
    c.ball(cx, cy - 3.4, 5, 3.4, 3, 3, w)
    c.group().limb((cx, cy - 2, 9), (cx, cy + 1.4, 9), 1.2, .5, o)
    im = c.render(); eyes(im, [(cx - 3, cy - 5), (cx + 2, cy - 5)], '#d83840', None, 2)
    return im


def barnaclod(o, k=1.0):
    c = Clay(int(22 * k), int(20 * k)); r = ramp('#887870' if k == 1 else '#7a7088', 5); p = ramp('#d07888', 4)
    c.ball(11 * k, 14 * k, 0, 9 * k, 5 * k, 6 * k, r)
    vents = [(4.5, 11, 2.6), (17.5, 11.5, 2.4), (14.6, 15.5, 2)]
    if k > 1:
        vents += [(7, 15.5, 1.8), (2.6, 14.6, 1.5)]
    for x, y, q in vents:
        c.group().cone(x * k, (y - 3) * k, (y + 2) * k, q * .6 * k, q * 1.2 * k, 3, r)
    c.group().cone(11 * k, 4 * k, 14 * k, (3.6 + o * .8) * k, 7 * k, 4, r)
    im = c.render()
    im.ellipse(11 * k, 4.6 * k, (3.4 + o) * k, (1.8 + o * .5) * k, INK)
    if o > .4:
        im.ellipse(11 * k, 4.6 * k, 2.2 * k, 1.2 * k, '#d07888')
    for x, y, q in vents[:3] if k == 1 else vents:
        if k == 1:
            im.put(x, y - 2.6, INK); im.put(x - 1, y - 2.6, INK)
        else:
            im.ellipse(x * k, (y - 2.7) * k, q * .5 * k, q * .25 * k, INK)
    if k == 1:
        eyes(im, [(8, 9), (13, 9)], '#f8e8a0', INK, 2)
    else:
        if POSE is not None:
            shut(im, [(int(8 * k) + 1, int(8.6 * k)), (int(13 * k) + 1, int(8.6 * k))], h=4, k=2)
        for x in (8 * k - 1, 13 * k - 1) if POSE is None else ():
            im.rect(int(x), int(8.6 * k), 5, 5, '#f8e8a0'); im.rect(int(x) + 2, int(8.6 * k) + 1, 2, 3, INK)
            im.line(int(x) - 1, int(8.6 * k) - 1, int(x) + 5, int(8.6 * k) - 1, INK)
        # a crown of broken shell
        for i, h in enumerate((5, 8, 6, 9, 5)):
            x = int(11 * k) - 10 + i * 5
            im.poly([(x - 2, 4 * k - 2), (x, 4 * k - 2 - h), (x + 2, 4 * k - 2)], '#e8d8b0')
    return im


def wick(t, out=False):
    c = Clay(16, 22); wx = ramp('#e8dcc0', 5); f = ramp('#f09028', 5, light=1.6)
    c.cone(8, 10, 20, 3.4, 4.4, 0, wx)
    c.ball(8, 10, 0, 3.6, 1.6, 2, wx)
    c.limb((5, 11, 3), (4.6, 14, 3), 1.2, 1, wx)
    for s in (-1, 1):
        c.ball(8 + s * 3, 20, 2, 1.8, 1.2, 1, wx)
    im = c.render()
    eyes(im, [(6, 13), (9, 13)], INK, None, 2)
    im.rect(7, 16, 2, 1, '#a04838')
    if not out:
        fc = Clay(16, 22)
        q = S(t)
        fc.ball(8, 6.4, 0, 3.4, 3.2, 3, f, bias=.25); fc.limb((8, 5, 0), (8 + q * 1.6, 1, 0), 2.4, .5, f, bias=.25)
        fi = fc.render(ink='#a02818')
        im.blit(fi); im.ellipse(8, 7, 1.6, 1.8, '#f8f8c0')
    else:
        im.rect(8, 7, 1, 2, INK)
    return im


def reedling(st):
    c = Clay(20, 24); g = ramp('#609048', 5); b = ramp('#905830', 4)
    if st == 0:
        for x, h in ((5, 9), (9, 13), (14, 10)):
            c.limb((x, 22, 0), (x + 1, 22 - h, 0), 1, .5, g)
        c.ball(10, 9, 1, 1.6, 3, 2, b)
        return c.render()
    c.ball(10, 16, 0, 5, 5.6, 4, g)
    for s in (-1, 1):
        c.group().limb((10 + s * 4, 15, 0), (10 + s * 8, 11 + (st == 2) * 2, 0), 1.3, .4, g)
        c.limb((10 + s * 2, 11, 0), (10 + s * 4, 4, 0), 1.2, .4, g)
    c.group().ball(10, 6.6, 2, 2.4, 5, 2, b)
    im = c.render(); eyes(im, [(7, 14), (12, 14)], '#f8f0a0', INK, 2)
    im.ellipse(10.5, 18, 1.6, 1.4 if st == 2 else .7, INK)
    return im


def moth(t):
    c = Clay(26, 20); w = ramp('#c8b0d8', 5); d = ramp('#785890', 4); b = ramp('#e8e0d0', 4)
    f = (S(t) + 1) / 2 * .6 + .4
    for s in (-1, 1):
        c.group().ball(13 + s * 6 * f, 7, 0, 6 * f, 5.4, 2, w, rot=s * .4)
        c.group().ball(13 + s * 4.6 * f, 13, -1, 4.4 * f, 4, 2, d, rot=-s * .3)
        c.group().limb((13 + s, 5, 3), (13 + s * 4, 1.5, 3), .7, .5, d)
    c.group().ball(13, 10, 3, 2.6, 5.6, 3, b)
    im = c.render()
    for s in (-1, 1):
        im.ellipse(13 + s * 6 * f, 7, 1.8 * f + .3, 1.8, '#f0d058'); im.put(13 + s * 6 * f, 7, INK)
    eyes(im, [(11, 6), (14, 6)], '#d83840', None, 1)
    return im


def lurk(t, up=1):
    c = Clay(24, 20); r = ramp('#3888a0', 5); f = ramp('#e07858', 4)
    y = 20 - 12 * up
    c.ball(12, y + 3, 0, 8, 6, 5, r)
    for s in (-1, 0, 1):
        c.group().limb((12 + s * 4, y - 1, -1), (12 + s * 6, y - 5 - (s == 0) * 1.5, -1), 1.4, .4, f)
    for s in (-1, 1):
        c.group().limb((12 + s * 7, y + 3, 1), (12 + s * 10.5, y + 5 + S(t) * 1.5, 1), 2, .8, f)
    im = c.render()
    m = im.a[..., 3] > 0
    im.rect(7, y + 4, 10, 3, INK)
    for x in range(7, 17, 2):
        im.put(x, y + 4, '#f8f8f8'); im.put(x + 1, y + 6, '#f8f8f8')
    eyes(im, [(8, y), (15, y)], '#f8e060', INK, 2)
    if POSE is not None:
        return im
    im.a[18:] = 0
    for x in range(3, 21):
        im.put(x, 17 + (x + int(t)) % 3 // 2, '#c0e8f0')
    return im


def slag(t, cold=False):
    c = Clay(22, 20)
    r = ramp('#d85020', 5, light=1.6) if not cold else ramp('#9098a8', 5)
    q = S(t) * .8 if not cold else 0
    c.ball(11, 13 - q * .3, 0, 8 + q * .5, 6 - q, 6, r, bias=0 if cold else .1)
    c.ball(11, 9 - q, 1, 5, 5, 5, r, bias=0 if cold else .1)
    for s, k in ((-1, 0), (1, 2)):
        c.limb((11 + s * 5, 14, 2), (11 + s * 8.4, 17 + S(t + k) * .8, 2), 2, 1.2, r)
    im = c.render()
    eyes(im, [(8, 9), (13, 9)], '#f8f8b0' if not cold else '#585868', INK if not cold else None, 2)
    im.rect(9, 13, 5, 2, INK)
    if not cold:
        im.rect(10, 14, 3, 1, '#f8e060')
    return im


def anvil(t, stun=False, view='d'):
    c = Clay(28, 24); s_ = ramp('#606880', 5); b = ramp('#a05838', 5)
    for s in (-1, 1):
        k = S(t) * s
        c.group().limb((14 + s * 4, 16, 0), (14 + s * 4.6, 21 - max(0, k) * 2, 1), 2.6, 2.2, b)
    c.group().ball(14, 14, 0, 7, 6.4, 5, b)
    for s in (-1, 1):
        c.group().limb((14 + s * 6, 13, 3), (14 + s * 8, 18 + S(t) * s, 4), 2, 1.8, b)
    c.group()
    c.slab([(2, 4), (24, 4), (27, 6), (22, 9.5), (6, 9.5)], 8, s_, n=(-.3, -.8, .5))
    c.slab([(6, 9), (22, 9), (19, 14), (9, 14)], 9, s_, n=(-.1, .1, 1))
    c.slab([(7, 14), (21, 14), (22, 16), (6, 16)], 9.5, s_, n=(-.4, -.5, .7))
    im = c.render(thr=99)
    if stun:
        for x in (10, 16):
            im.put(x, 11, '#f8f8f8'); im.put(x + 1, 12, '#f8f8f8'); im.put(x + 1, 11, INK); im.put(x, 12, INK)
    elif POSE is not None:
        shut(im, [(11, 11), (16, 11)], '#f8a030')
    else:
        eyes(im, [(10, 11), (17, 11)], '#f8a030', None, 2); im.put(11, 11, '#f8a030'); im.put(16, 11, '#f8a030')
    return im


def rime(t, blow=False):
    c = Clay(24, 26); r = ramp('#90c8e8', 5); d = ramp('#5878b0', 4)
    c.cone(12, 9, 22, 4, 7 + S(t) * .6, 0, r, skew=S(t) * 1.4, curve=-.1)
    for i in range(5):
        c.limb((6 + i * 3 + S(t), 21, 0), (6.5 + i * 3 + S(t) * 1.6, 24 + (i % 2), 0), 1.5, .3, r)
    c.group().ball(12, 7.5, 3, 5, 5, 5, r)
    for a in (-.8, -.25, .3, .85):
        c.group().limb((12 + S(a) * 4, 7.5 - Cc(a) * 3.6, 2), (12 + S(a) * 8, 7.5 - Cc(a) * 7.4, 2), 1.4, .3, d)
    for s in (-1, 1):
        c.group().limb((12 + s * 4, 12, 3), (12 + s * 9, 15 + S(t + s) * 1.4 - blow * 5, 4), 1.6, .8, r)
    im = c.render(); eyes(im, [(9, 7), (14, 7)], INK, '#f8f8f8', 2)
    if blow:
        im.ellipse(12, 11, 1.8, 1.4, INK)
    return im


def shard(t, k=1.0):
    n = int(20 * k); c = Clay(n, n + 2); r = ramp('#c078d8', 5); cx = n / 2
    b = S(t) * .8
    for a, l in ((0, 9), (-.7, 7), (.7, 7), (-1.5, 6), (1.5, 6)):
        x, y = cx + S(a) * l * k, (12 - Cc(a) * l) * k - b
        c.group()
        px, py = Cc(a) * 2.2 * k, S(a) * 2.2 * k
        o = (cx, 13 * k - b)
        c.slab([(o[0] - px, o[1] - py), (x, y), (o[0], o[1])], 5 - abs(a), r, n=(-.6, -.6, .4))
        c.slab([(o[0], o[1]), (x, y), (o[0] + px, o[1] + py)], 5 - abs(a), r, n=(.6, .1, .7))
    c.group().ball(cx, 14 * k - b, 4, 4.4 * k, 4 * k, 3, r)
    im = c.render(thr=99)
    if k > .8 and POSE is not None:
        shut(im, [(cx - 3, 12), (cx + 2, 12)])
    elif k > .8:
        eyes(im, [(cx - 3, 13), (cx + 2, 13)], '#f8f8f8', INK, 2)
    else:
        im.put(cx - 2, 13 * k, INK); im.put(cx + 1, 13 * k, INK)
    return im


def hushling(t):
    c = Clay(20, 24); r = ramp('#504868', 5); g = ramp('#a09058', 4)
    y = S(t) * .8
    c.cone(10, 4 + y, 14 + y, 3.4, 6.4, 0, r, curve=-.1); c.ball(10, 4.4 + y, 0, 3.4, 2.4, 3, r)
    c.group().cone(10, 13 + y, 15.4 + y, 6.6, 7.4, .5, g)
    c.group().ball(10, 1.8 + y, 1, 1.4, 1.4, 1, g)
    for i in range(3):
        c.group().limb((7 + i * 3, 15 + y, -1), (7 + i * 3 + S(t + i) * 1.4, 21 + S(t * 1 + i), -1), 1.1, .5, r)
    im = c.render()
    yy = int(8 + y)
    if POSE is not None:
        shut(im, [(7, yy), (12, yy)], h=1)
    else:
        im.rect(6, yy, 3, 1, '#f8f8f8'); im.rect(11, yy, 3, 1, '#f8f8f8')
    im.rect(9, yy + 2, 2, 3, '#d8d0e0')
    return im


def mimic(o):
    c = Clay(20, 22); im = blank(20, 22)
    w = ramp('#a06030', 5); g = ramp('#d8b040', 4)
    y = 12
    im.rect(2, y, 16, 9, w[2]).frame(2, y, 16, 9, INK).rect(3, y + 1, 14, 1, w[3])
    im.rect(4, y, 2, 9, g[2]); im.rect(14, y, 2, 9, g[1])
    lift = int(o * 6)
    ly = y - 6 - lift
    if o > 0:
        im.rect(3, y - lift - 1, 14, lift + 3, INK)
        im.rect(5, y - 1, 10, 3, '#c04058')
        for x in range(4, 16, 3):
            im.put(x, y - lift, '#f8f8f8'); im.put(x + 1, y - lift, '#f8f8f8'); im.put(x, y - lift + 1, '#f8f8f8')
            im.put(x + 1, y, '#f8f8f8'); im.put(x + 2, y, '#f8f8f8')
    im.rect(2, ly, 16, 7, w[3]).frame(2, ly, 16, 7, INK).rect(3, ly + 1, 14, 2, w[4])
    im.rect(4, ly + 1, 2, 5, g[3]); im.rect(14, ly + 1, 2, 5, g[2])
    for x, yy in ((2, ly), (17, ly)):
        im.put(x, yy, None)
        if POSE is None:
            im.a[yy, x] = 0
    if o > 0:
        eyes(im, [(7, ly + 3), (12, ly + 3)], '#f8f060', INK, 2)
    else:
        im.rect(9, y - 1, 2, 3, g[3])
    return im


def fern(st, k=1.0):
    n = int(24 * k); c = Clay(n, n); g = ramp('#40905c', 5); p = ramp('#c04878', 5); cx = n / 2
    for i in range(7):
        a = -1.5 + i * .5
        l = (10 if st == 0 else 7) * k
        c.group().limb((cx, 19 * k, -1), (cx + S(a) * l, (19 - Cc(a) * l * .45) * k ** .2 if k == 1 else 19 * k - Cc(a) * l * .45, -1 + (abs(a) > 1)), 1.8 * k, .5, g)
    c.group().limb((cx, 19 * k, 1), (cx, (12 - st) * k, 1), 1.8 * k, 1.6 * k, g)
    c.group().ball(cx, (9 - st) * k, 3, (5.4 + st * .6) * k, 5 * k, 4 * k, p)
    for s in (-1, 1):
        c.group().limb((cx + s * 4 * k, (8 - st) * k, 2), (cx + s * 7 * k, (4 - st) * k, 2), 1.4 * k, .3, g)
    im = c.render()
    y = int((9 - st) * k)
    im.rect(cx - 4 * k, y, 8 * k, (1 + st * 2) * k, INK)
    for x in range(int(cx - 4 * k), int(cx + 4 * k), 2):
        im.put(x, y, '#f8f8e0')
        if st: im.put(x + 1, y + (1 + st * 2) * k - 1, '#f8f8e0')
    if POSE is not None:
        shut(im, [(cx - 3 * k, y - 3 * k), (cx + 2 * k, y - 3 * k)], INK if k > 2 else '#f8f080', k=1 + (k > 2)); return im
    eyes(im, [(cx - 3 * k, y - 3 * k), (cx + 2 * k, y - 3 * k)], '#f8f080', INK, 2)
    return im


def bat(t):
    c = Clay(24, 16); r = ramp('#684878', 5); b = ramp('#c89030', 4)
    f = S(t)
    for s in (-1, 1):
        x = 12 + s * 3
        c.group()
        c.slab([(x, 6), (12 + s * 7, 3 - f * 3), (12 + s * 11.5, 6 + f * 4), (12 + s * 8, 9 + f * 2), (12 + s * 5, 11)], -1, r, n=(-s * .3, -.5 * (1 + f * .4), .6))
        c.group().limb((12 + s * 2, 4, 1), (12 + s * 3, 1, 1), 1.2, .3, r)
    c.group().ball(12, 7.6, 1, 4, 4, 4, r)
    c.group().ball(12, 13, 1, 1.6, 1.6, 1.5, b)
    im = c.render(); eyes(im, [(9, 6), (14, 6)], '#f8e060', INK, 2); im.put(11, 10, '#f8f8f8'); im.put(12, 10, '#f8f8f8')
    return im


# ------------------------------------------------------------------ bosses
def gallowind(t, st=0, tear=0):
    c = Clay(88, 72); a_ = ramp('#d8ccb0', 5); b = ramp('#a84848', 5); w = ramp('#805030', 4); g = ramp('#d0a040', 4)
    cx, cy = 44, 32
    q = S(t) * 2.4
    c.group()
    top, bot, l, r = (cx, 3), (cx, 60), (6, cy - 6 + q), (82, cy - 6 - q)
    m = (cx, cy - 4)
    def cloth(p0, p1, p2, r_, n):
        # torn: the long edge p1-p2 hangs in rags, cut in towards p0
        pts = [p0, p1, p2]
        if tear:
            pts = [p0, p1]
            for i in range(1, 6):
                u = i / 6; k = tear * ((.5, .1, .7, .2, .4)[i - 1])
                x, y = p1[0] + (p2[0] - p1[0]) * u, p1[1] + (p2[1] - p1[1]) * u
                pts.append((x + (p0[0] - x) * k, y + (p0[1] - y) * k))
            pts.append(p2)
            for i in range(len(pts) - 2):
                c.slab([p0, pts[i + 1], pts[i + 2]], 2, r_, n=n)
            return
        c.slab(pts, 2, r_, n=n)
    cloth(m, l, top, a_, (-.7, -.5, .5)); c.group(); cloth(m, top, r, b, (.2, -.6, .8))
    c.group(); cloth(m, bot, l, b, (-.4, .5, .8)); c.group(); cloth(m, r, bot, a_, (.6, .2, .6))
    c.group().limb((*top, 4), (*bot, 4), 1.6, 1.6, w); c.limb((*l, 4), (*m, 4), 1.4, 1.6, w); c.limb((*r, 4), (*m, 4), 1.4, 1.6, w)
    for s in (-1, 1):
        ex, ey = (l if s < 0 else r)
        for i in range(3):
            c.group().limb((ex, ey, 1), (ex - s * 2 + S(t + i) * 3, ey + 10 + i * 4, 1), 1.8, .7, a_)
        c.group().ball(ex, ey, 6, 3, 3, 3, g)
    for i in range(4):
        x = cx + S(t + i * .8) * (2 + i * 1.5)
        c.group().ball(x - 3, 61 + i * 3, 1, 3, 1.6, 2, b); c.ball(x + 3, 61 + i * 3, 1, 3, 1.6, 2, b)
    im = c.render(thr=99)
    for s in (-1, 1):
        x, y = cx + s * 11, cy - 4
        if POSE is not None:
            shut(im, [(x, y - 1)], INK, h=3, k=2, m=cx)
        elif st:
            im.line(x - 3, y, x + 3, y, INK, 2)
        else:
            im.poly([(x - 6, y - 5 + (s < 0) * 1), (x + 6, y - 5 + (s > 0) * 1), (x + 4, y + 4), (x - 4, y + 4)], INK)
            im.ellipse(x - s * 1, y, 2.2, 2.4, '#f8e858'); im.rect(x - s * 1 - .5, y - 1, 1, 3, INK)
    for i in range(-4, 5):
        x = cx + i * 3; y = cy + 12 + (i % 2) * 3 - abs(i) * .6
        im.line(x, y, x + 3, y + (3 if i % 2 == 0 else -3), INK)
    return im


def fathom(t, mouth=0, st=0):
    c = Clay(104, 76); r = ramp('#405888', 5); bl = ramp('#a8b0a0', 5); f = ramp('#305070', 4); gl = ramp('#f8e070', 4)
    cx, cy = 52, 42
    for s in (-1, 1):
        c.group().ball(cx + s * 40, cy + 6 + S(t) * 3, -3, 12, 8, 4, f, rot=s * (.5 + S(t) * .2))
    for i in range(-3, 4):
        c.group().limb((cx + i * 8, cy - 22 + abs(i) * 3, -3), (cx + i * 11, cy - 34 + abs(i) * 5, -3), 3, .6, f)
    c.group().ball(cx, cy, 0, 38, 28, 22, r)
    c.ball(cx, cy + 13, 10, 31, 16, 15, bl)
    c.group().limb((cx, cy - 25, 8), (cx + 4, cy - 37, 12), 2, 1.4, r); c.limb((cx + 4, cy - 37, 12), (cx + 14 + S(t) * 2, cy - 34, 14), 1.4, 1.2, r)
    c.group().ball(cx + 16 + S(t) * 2, cy - 32, 16, 4, 4, 4, gl, bias=.3)
    im = c.render()
    h = 5 + mouth * 13
    im.ellipse(cx, cy + 9, 27, h, INK)
    if mouth > .5:
        im.ellipse(cx, cy + 12, 16, h * .55, '#802848'); im.ellipse(cx, cy + 14, 9, h * .3, '#c04868')
    for i in range(-5, 6):
        x = cx + i * 4.6; q = (1 - (i / 6) ** 2) ** .5
        im.poly([(x - 2, cy + 9 - h * q), (x + 2.4, cy + 9 - h * q), (x, cy + 9 - h * q + 6)], '#f0f0d8')
        im.poly([(x - 0, cy + 9 + h * q), (x + 4, cy + 9 + h * q), (x + 2, cy + 9 + h * q - 6)], '#d8d8c0')
    for s in (-1, 1):
        x, y = cx + s * 20, cy - 12
        if POSE is not None:
            for j in (-1, 1):
                im.line(x + s * 5, y + j * 4, x - s * 4, y, INK, 2)
            continue
        im.ellipse(x, y, 6, 6, INK); im.ellipse(x, y, 4.6, 4.6, '#d8f0e8' if not st else '#7888a0')
        im.rect(x - 1, y - 2, 3, 4, INK)
    return im


def unpoured(t, cold=0, crack=0):
    c = Clay(80, 80); cx = 40
    hot = ramp('#d04818', 6, light=1.7); irn = ramp('#686c80', 6); g = ramp('#e0a038', 4)
    r = irn if cold else hot
    y = S(t) * 1.5
    c.cone(cx, 14 + y, 58 + y, 15, 29, 0, r, curve=-.16, bias=0 if cold else .08)
    c.ball(cx, 15 + y, 0, 15, 10, 14, r, bias=0 if cold else .08)
    c.group().cone(cx, 56 + y, 64 + y, 29, 33, 2, r)
    c.group().limb((cx - 5, 7 + y, 0), (cx - 5, 5 + y, 0), 2.4, 2.4, irn); c.limb((cx + 5, 7 + y, 0), (cx + 5, 5 + y, 0), 2.4, 2.4, irn); c.limb((cx - 5, 5 + y, 0), (cx + 5, 5 + y, 0), 2.4, 2.4, irn)
    if not cold:
        for i in range(7):
            x = cx - 27 + i * 9
            c.limb((x, 62 + y, 3), (x + S(t + i) * 1.5, 70 + S(t * 1 + i * 2) * 4, 3), 3.4, 1.8, hot, bias=.12)
    for s in (-1, 1):
        k = S(t + s) * 3
        c.group().limb((cx + s * 22, 34 + y, 6), (cx + s * 34, 46 + k, 10), 4, 4, r)
        c.group().ball(cx + s * 34, 50 + k, 12, 5, 5, 5, irn)
    im = c.render()
    yy = int(34 + y)
    for s in (-1, 1):
        x = cx + s * 9
        if POSE is not None:
            for j in (-1, 1):
                im.line(x + s * 5, yy + 1 + j * 4, x - s * 4, yy + 1, INK, 2)
            continue
        im.poly([(x - 6, yy - (3 if s > 0 else -1) - 1), (x + 6, yy - (3 if s < 0 else -1) - 1), (x + 4, yy + 5), (x - 4, yy + 5)], INK)
        if not cold:
            im.ellipse(x, yy + 1.5, 2, 2, '#f8f8c0')
    im.poly([(cx - 12, yy + 11), (cx + 12, yy + 11), (cx + 8, yy + 19), (cx - 8, yy + 19)], INK)
    if not cold:
        im.poly([(cx - 9, yy + 14), (cx + 9, yy + 14), (cx + 6, yy + 18), (cx - 6, yy + 18)], '#f8d048')
    if crack:
        pts = [(cx - 14, 16), (cx - 8, 24), (cx - 15, 32), (cx - 5, 40), (cx - 12, 52), (cx - 6, 62)]
        if crack > 1:
            pts2 = [(cx + 6, 12), (cx + 14, 26), (cx + 8, 38), (cx + 18, 48), (cx + 12, 62)]
            for a, b in zip(pts2, pts2[1:]):
                im.line(*a, *b, INK, 2)
        for a, b in zip(pts, pts[1:]):
            im.line(*a, *b, INK, 2); im.line(a[0] + 1, a[1], b[0] + 1, b[1], '#f88830')
    return im


def coat(t, bells=6, mouth=0, pose=0, bare=0):
    """Vane wearing the Lull"""
    W_, H_ = 144, 120
    c = Clay(W_, H_); f = ramp('#504878', 6); f2 = ramp('#383058', 5); sk = ramp('#d8ccd8', 5); hr = ramp('#c8c8e0', 5); gd = ramp('#c8a048', 4)
    cx = 72
    y = S(t) * 1.5
    for s in (-1, 1):
        for i in range(4):
            q = S(t + i * 1.3 + s)
            c.group().limb((cx + s * (12 + i * 7), 80, -6), (cx + s * (20 + i * 13) + q * 3, 114 + q * 2, -4), 10, 3, f2)
    c.group().cone(cx, 34 + y, 112, 20, 52, 0, f, curve=.05, depth=.7)
    for i in range(7):
        x = cx - 45 + i * 15
        c.limb((x, 104, 12 - abs(i - 3) * 2), (x + S(t + i * 1.7) * 4, 116, 10), 8, 2.5, f)
    for s in (-1, 1):
        k = S(t + s) * 3
        up = -26 if pose == 1 else (20 if pose == 2 else 0)
        el = (cx + s * 44, 54 + k * .5 + up * .4, 10); ha = (cx + s * 56, 74 + k + up, 22)
        c.group().limb((cx + s * 18, 42 + y, 6), el, 11, 8, f); c.limb(el, ha, 8, 6, f)
        if bare:
            continue
        c.group().ball(ha[0], ha[1] + 3, 26, 7, 6, 6, f2)
        for j in range(-1, 3):
            c.group().limb((ha[0] + s * j * 3, ha[1] + 6, 28), (ha[0] + s * j * 4.4, ha[1] + 14, 29), 2.2, .7, sk)
    c.group().ball(cx, 40 + y, 6, 24, 9, 12, f2)
    if bare:        # nobody in it any more
        im = c.render(); im.ellipse(cx, 35 + y, 15, 5, INK); return im
    c.group().ball(cx, 24 + y, 14, 11, 12, 10, sk, flat=1.6, bias=.05)
    c.group().ball(cx, 18 + y, 14.5, 13, 11, 11, hr, clip=lambda X, Y: Y < 16 + y + np.abs(X - cx) * .5)
    for s in (-1, 1):
        c.limb((cx + s * 11, 18 + y, 15), (cx + s * 15, 46 + y + S(t) * 2, 16), 3.6, 2, hr)
    im = c.render()
    yy = int(24 + y)
    for s in (-1, 1):
        x = cx + s * 5
        if POSE is not None:
            im.line(x - 3, yy + 1, x + 2, yy + 1, INK, 2); continue
        im.rect(x - 2, yy, 4, 3, INK); im.rect(x - 1, yy + 1, 2, 1, '#d83850')
        im.line(x - 3, yy - 2 + (s < 0) * -0, x + 2, yy - 2, '#584868')
    im.rect(cx - 3, yy + 7, 6, 1 + mouth * 4, INK)
    return im


def glassbell(full=True, t=0):
    c = Clay(16, 20); g = ramp('#98d0e0', 5); gd = ramp('#c8a048', 4)
    c.cone(8, 5, 15, 3.4, 6, 0, g, curve=-.1); c.ball(8, 5.4, 0, 3.4, 2.4, 3, g); c.group().cone(8, 14, 16.4, 6, 6.8, 1, g)
    c.group().ball(8, 2.4, 1, 1.4, 1.4, 1, gd)
    im = c.render()
    if full:
        im.ellipse(8 + S(t) * 1, 10.5, 2.4, 2.8, '#f8f0a0'); im.ellipse(8 + S(t) * 1, 10.5, 1.2, 1.4, '#f8f8f0')
    return im


def hurt(fn, k=1.0):
    """struck: pressed flat and back up, eyes shut"""
    return 12, [posed(fn, sx=1 + .1 * k, sy=1 - .2 * k), posed(fn, sx=1 - .06 * k, sy=1 - .02 * k, rot=.08 * k)]


def flop(fn, side=1, z=1.0, up=3, flat=.7):
    """thrown over, lands on its back, sinks together"""
    return 10, [posed(fn, rot=.5 * side, sx=.92 * z, sy=.92 * z, lift=up), posed(fn, rot=1.7 * side, sx=.88 * z, sy=.88 * z, lift=up * .7),
                posed(fn, rot=math.pi * side, sx=.98 * z, sy=.9 * z), posed(fn, rot=math.pi * side, sx=1.0 * z, sy=flat * z)]


def keep(old, new):
    """the new pictures take the 15 colours of the old ones, so that no old picture changes when a sheet grows"""
    fs = [f for _, q in old.values() for f in q]; w = max(f.w for f in fs); c = Canvas(w, sum(f.h for f in fs)); y = 0
    for f in fs:
        c.blit(f, 0, y); y += f.h
    c.limit(15); y = 0
    for f in fs:
        f.a[:] = c.a[y:y + f.h, :f.w]; y += f.h
    pal = np.unique(c.a[c.a[..., 3] > 0], axis=0)
    for _, q in new.values():
        for f in q:
            on = f.a[..., 3] > 0; d = (f.a[on][:, None, :3].astype(int) - pal[None, :, :3].astype(int)) ** 2
            f.a[on] = pal[(d * (3, 4, 2)).sum(2).argmin(1)]
    return {**old, **new}


def slow(anim, fps=7):
    return fps, anim[1]


BIG = (.15, .4, .7, .9, 1)       # a large body takes longer to come down


def smash(fn, *cols, n=8, size=4, seed=1, foot=None, rx=None, top=.2, hop=3, ks=(.2, .7, 1)):
    """jumps apart into pieces that fall into a heap"""
    b = fn(); foot = foot or int(np.where(b.a[..., 3].any(1))[0].max()); rs = [ramp(c, 5) if isinstance(c, str) else c for c in cols]
    return 10, [posed(fn, sx=1.04, sy=.88, foot=foot)] + [chips(b.w, b.h, foot, rs, k, n, size, seed, rx, top, hop) for k in ks]


def fade(fn, up=2):
    """made of sound: thins out and drifts away"""
    return 10, [posed(fn, sx=.96, sy=.9, holes=.13), posed(fn, sx=.8, sy=.86, lift=up, holes=.32), posed(fn, sx=.6, sy=.74, lift=up * 2.2, holes=.5),
                posed(fn, sx=.36, sy=.5, lift=up * 4, holes=.5)]


def wilt(fn, side=1):
    """rooted: bends over and goes down where it stands"""
    return 8, [posed(fn, sx=.95, sy=.85, rot=.12 * side), posed(fn, sx=.92, sy=.66, rot=.3 * side), posed(fn, sx=.96, sy=.46, rot=.3 * side), posed(fn, sx=1, sy=.3, rot=.12 * side)]


def melt(fn):
    return 8, [posed(fn, sx=1, sy=.86), posed(fn, sx=1.06, sy=.62), posed(fn, sx=1.12, sy=.4), posed(fn, sx=1.16, sy=.24)]


def build():
    T = [i * math.pi / 2 for i in range(4)]
    sheet('murmur', {'idle': (6, [murmur(t) for t in T]), 'atk': (8, [murmur(t, ang=True) for t in T]),
                     'hurt': hurt(lambda: murmur(0)), 'die': fade(lambda: murmur(0))})
    sheet('thimble', {'idle': (8, [thimble(t) for t in T]), 'back': (8, [thimble(t, view='u') for t in T]), 'flip': (8, [thimble(t, True) for t in T]),
                      'hurt': hurt(lambda: thimble(0)), 'die': flop(lambda: thimble(0))})
    sheet('burrback', {'idle': (6, [burrback(0), burrback(1.6), burrback(0), burrback(-1.6)]), 'roll': (14, [burrback(i * .45, True) for i in range(4)]),
                       'hurt': hurt(lambda: burrback(0)), 'die': flop(lambda: burrback(0))})
    sheet('gloomgull', {'idle': (8, [gull(t) for t in T]), 'dive': (0, [gull(0, True)]),
                        'hurt': hurt(lambda: gull(0)), 'die': flop(lambda: gull(0), z=.85)})
    sheet('barnaclod', {'idle': (2, [barnaclod(0), barnaclod(.3)]), 'spit': (0, [barnaclod(1)]),
                        'hurt': hurt(lambda: barnaclod(0)), 'die': smash(lambda: barnaclod(0), '#887870', '#887870', '#d07888')})
    sheet('wickwisp', {'idle': (8, [wick(t) for t in T]), 'out': (0, [wick(0, True)]),
                       'hurt': hurt(lambda: wick(0)), 'die': melt(lambda: wick(0, True))})
    sheet('reedling', {'hide': (0, [reedling(0)]), 'idle': (0, [reedling(1)]), 'spit': (0, [reedling(2)]),
                       'hurt': hurt(lambda: reedling(1)), 'die': wilt(lambda: reedling(1))})
    sheet('draftmoth', {'idle': (10, [moth(t) for t in T]),
                        'hurt': hurt(lambda: moth(0)), 'die': flop(lambda: moth(0), z=.85)})
    sheet('brinelurk', {'idle': (5, [lurk(t) for t in T]), 'low': (4, [lurk(t, .35) for t in T[:2]]),
                        'hurt': hurt(lambda: lurk(0)), 'die': flop(lambda: lurk(0))})
    sheet('slagling', {'idle': (6, [slag(t) for t in T]), 'cold': (0, [slag(0, True)]),
                       'hurt': hurt(lambda: slag(0)), 'die': smash(lambda: slag(0, True), ramp('#9098a8', 5)[:-1], ramp('#9098a8', 5)[:-1], ramp('#d85020', 5, light=1.6)[:-1], n=9)})
    sheet('anvilhead', {'idle': (6, [anvil(t) for t in T]), 'charge': (14, [anvil(t) for t in T]), 'stun': (0, [anvil(0, True)]),
                        'hurt': hurt(lambda: anvil(0)), 'die': flop(lambda: anvil(0))})
    sheet('rimewight', {'idle': (5, [rime(t) for t in T]), 'blow': (6, [rime(t, True) for t in T[:2]]),
                        'hurt': hurt(lambda: rime(0)), 'die': smash(lambda: rime(0), '#90c8e8', '#90c8e8', '#5878b0', n=10)})
    sheet('shardling', {'idle': (6, [shard(t) for t in T]),
                        'hurt': hurt(lambda: shard(0)), 'die': smash(lambda: shard(0), '#c078d8', n=8)})
    sheet('shardbit', {'idle': (8, [shard(t, .55) for t in T]),
                       'hurt': hurt(lambda: shard(0, .55)), 'die': smash(lambda: shard(0, .55), '#c078d8', n=4, size=2.6)})
    sheet('hushling', {'idle': (5, [hushling(t) for t in T]),
                       'hurt': hurt(lambda: hushling(0)), 'die': fade(lambda: hushling(0))})
    sheet('mimic', {'hide': (0, [mimic(0)]), 'idle': (6, [mimic(.5), mimic(1)]),
                    'hurt': hurt(lambda: mimic(.5)), 'die': smash(lambda: mimic(.5), '#a06030', '#a06030', '#d8b040', n=8)})
    sheet('snarefern', {'idle': (0, [fern(0)]), 'bite': (6, [fern(1), fern(0)]),
                        'hurt': hurt(lambda: fern(0)), 'die': wilt(lambda: fern(0))})
    sheet('clatterbat', {'idle': (12, [bat(t) for t in T]),
                         'hurt': hurt(lambda: bat(0)), 'die': flop(lambda: bat(0), z=.85)})
    sheet('barnking', {'idle': (3, [barnaclod(0, 2.4), barnaclod(.3, 2.4)]), 'spit': (0, [barnaclod(1, 2.4)]),
                       'hurt': hurt(lambda: barnaclod(0, 2.4)), 'die': smash(lambda: barnaclod(0, 2.4), *[ramp('#7a7088', 5)[:4]] * 3, '#e8d8b0', *[ramp('#7a7088', 5)[:3]] * 3, n=22, size=8, rx=27, hop=8, ks=BIG)})
    sheet('gallowind', keep({'idle': (6, [gallowind(t) for t in T]), 'stun': (6, [gallowind(t, 1) for t in T[:2]])}, {
                        'hurt': hurt(lambda: gallowind(0)),
                        'die': (7, [posed(lambda: gallowind(a, tear=q), foot=71, rot=o, sx=x, sy=y, lift=u) for a, q, o, x, y, u in
                                    ((0, .4, .25, .95, .95, 6), (1.6, .7, -.35, .9, .8, 4), (3, .9, .3, .9, .6, 2), (4, 1, .12, .95, .42, 0), (4, 1, .05, 1, .3, 0))])}))
    sheet('unpoured', keep({'idle': (5, [unpoured(t) for t in T]), 'cold': (0, [unpoured(0, 1, 0), unpoured(0, 1, 1), unpoured(0, 1, 2)])}, {
                       'hurt': hurt(lambda: unpoured(0, 1, 1)),
                       'die': smash(lambda: unpoured(0, 1, 2), *[ramp('#686c80', 6)[:5]] * 3, ramp('#d04818', 6, light=1.7)[:4], *[ramp('#686c80', 6)[:4]] * 3, n=26, size=12, rx=30, hop=10, ks=BIG)}))
    sheet('coat', {'idle': (4, [coat(t) for t in T]), 'raise': (4, [coat(t, pose=1, mouth=1) for t in T[:2]]), 'slam': (0, [coat(0, pose=2, mouth=1)]),
                   'hurt': hurt(lambda: coat(0, mouth=1), .6),
                   'die': (7, [posed(lambda: coat(0, mouth=1), sx=.98, sy=.9)] + [posed(lambda: coat(a, bare=1), sx=x, sy=y) for a, x, y in ((0, .97, .85), (1, .97, .6), (2, .98, .38), (3, 1, .2))])})
    sheet('glassbell', {'idle': (4, [glassbell(True, t) for t in T]), 'empty': (0, [glassbell(False)])})


if __name__ == '__main__':
    build(); save_meta()
