"""Hand drawing for portraits and bosses: outlines set point by point per light step, tapered strokes, rows of letters.

A picture is a field of letters; each letter is a colour of the picture's own palette. Points are text: "12,20 15,8 30,4!" (a "!" makes a corner,
the other points are joined by a smooth curve). Every shape can be kept `inside` an earlier one, so light and shadow follow the body.
"""
import numpy as np
from PIL import Image, ImageDraw
from pix import Canvas

SS = 8


def pts(s, dx=0., dy=0.):
    if not isinstance(s, str): return s
    out = []
    for q in s.split():
        c = q.endswith('!'); x, y = q.rstrip('!').split(',')
        out.append((float(x) + dx, float(y) + dy, c))
    return out


def curve(p, closed=True, n=8):
    q = []
    for x, y, c in p: q += [(x, y)] * (3 if c else 1)
    if closed: q = [q[-1]] + q + q[:2]
    else: q = [q[0]] + q + [q[-1]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = (np.array(v, float) for v in q[i - 1:i + 3])
        if (b == c).all(): out.append(tuple(b)); continue
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed: out.append(q[-2])
    return out


class Pic:
    def __init__(self, w, h, pal, line=None):
        """pal: {letter: colour}; line: {letter: letter of its outline}"""
        self.w, self.h, self.pal, self.line = w, h, pal, line or {}
        self.a = np.full((h, w), ' ', '<U1'); self.safe = np.zeros((h, w), bool); self.dx = self.dy = 0.; self.tf = None

    def at(self, dx=0., dy=0.):
        self.dx, self.dy = dx, dy; return self

    def pose(self, fx, fy, sx=1., sy=1., rot=0., up=0.):
        """everything drawn from here on is squashed, turned (radians) and lifted about the point fx,fy: the outlines are set anew, so lines stay crisp"""
        c, s = np.cos(rot), np.sin(rot)
        self.tf = lambda x, y: (fx + (x - fx) * sx * c - (y - fy) * sy * s, fy + (x - fx) * sx * s + (y - fy) * sy * c - up); return self

    def _p(self, s):
        p = pts(s, self.dx, self.dy)
        return p if self.tf is None else [(*self.tf(x, y), c) for x, y, c in p]

    def eat(self, share, seed=0):
        """thins the picture out in ragged drifting patches (share 0..1 of it goes)"""
        y, x = np.mgrid[:self.h, :self.w].astype(float); on = self.a != ' '
        v = np.sin(x * .55 + y * .3 + seed) + np.sin(y * .8 - x * .22 + seed * 2.1) + .7 * np.sin(x * .9 + y * .95 + seed * 3.3)
        self.a[on & (v < np.quantile(v[on], share))] = ' '; return self

    def _mask(self, polys):
        im = Image.new('L', (self.w * SS, self.h * SS)); d = ImageDraw.Draw(im)
        for p in polys: d.polygon([(x * SS, y * SS) for x, y in p], fill=1)
        m = np.asarray(im).reshape(self.h, SS, self.w, SS).sum((1, 3))
        return m * 2 >= SS * SS

    def mask(self, s):
        return self._mask([curve(self._p(s))])

    def _lay(self, m, c, inside, on):
        if inside is not None: m = m & inside
        if on: m = m & np.isin(self.a, list(on))
        if isinstance(c, dict):
            b = self.a.copy()
            for k, v in c.items(): self.a[m & (b == k)] = v
        else: self.a[m] = c
        self.safe[m] = False
        return m

    def fill(self, c, s, inside=None, on=''):
        """c: a letter, or {old: new} to shift the colours there (cast shadow, light)"""
        return self._lay(self.mask(s), c, inside, on)

    def stroke(self, c, s, w0=1., w1=None, inside=None, on='', mid=None):
        """a line whose width runs from w0 (over mid) to w1"""
        p = curve(self._p(s), False); w1 = w0 if w1 is None else w1; n = len(p) - 1; L, R = [], []
        for i, (x, y) in enumerate(p):
            t = i / max(n, 1); a = p[max(i - 1, 0)]; b = p[min(i + 1, n)]; ux, uy = b[0] - a[0], b[1] - a[1]; l = (ux * ux + uy * uy) ** .5 or 1
            w = w0 + (w1 - w0) * t if mid is None else (w0 + (mid - w0) * t * 2 if t < .5 else mid + (w1 - mid) * (t * 2 - 1))
            L.append((x - uy / l * w / 2, y + ux / l * w / 2)); R.append((x + uy / l * w / 2, y - ux / l * w / 2))
        return self._lay(self._mask([L + R[::-1]]), c, inside, on)

    def thin(self, c, s, inside=None, on=''):
        """a line exactly one pixel wide, without doubled corners"""
        m = np.zeros((self.h, self.w), bool); q = []
        for x, y in curve(self._p(s), False, 24):
            v = (int(np.floor(x)), int(np.floor(y)))
            if not q or q[-1] != v: q.append(v)
        i = 1
        while i < len(q) - 1:
            if abs(q[i - 1][0] - q[i + 1][0]) == 1 and abs(q[i - 1][1] - q[i + 1][1]) == 1: q.pop(i)
            else: i += 1
        for x, y in q:
            if 0 <= x < self.w and 0 <= y < self.h: m[y, x] = True
        return self._lay(m, c, inside, on)

    def rows(self, x, y, rows, safe=True):
        """placed pixels; '.' leaves what is there"""
        x += round(self.dx); y += round(self.dy)
        if self.tf:
            w, h = max(map(len, rows)) / 2, len(rows) / 2; a, b = self.tf(x + w, y + h); x, y = round(a - w), round(b - h)
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != '.' and 0 <= x + i < self.w and 0 <= y + j < self.h: self.a[y + j, x + i] = c; self.safe[y + j, x + i] = safe
        return self

    def tidy(self):
        """single stray pixels take the colour most of their neighbours have"""
        b = self.a.copy()
        for y in range(self.h):
            for x in range(self.w):
                if self.safe[y, x]: continue
                nb = [b[j, i] for j in range(max(0, y - 1), min(self.h, y + 2)) for i in range(max(0, x - 1), min(self.w, x + 2)) if (i, j) != (x, y)]
                if b[y, x] not in nb: self.a[y, x] = max(sorted(set(nb)), key=nb.count)
        return self

    def edge(self, dark, bottom=False):
        """one pixel round the figure: the colour's own line colour, `dark` where the edge looks away from the light"""
        f = self.a != ' '; b = self.a.copy()
        for y in range(self.h):
            for x in range(self.w):
                if f[y, x]: continue
                for i, j, sh in ((1, 0, 0), (0, 1, 0), (-1, 0, 1), (0, -1, 1)):
                    u, v = x + i, y + j
                    if 0 <= u < self.w and 0 <= v < self.h and f[v, u]:
                        b[y, x] = dark if sh else self.line.get(self.a[v, u], dark); break
        self.a = b; return self

    def out(self):
        c = Canvas(self.w, self.h)
        for k in set(self.a.flat) - {' '}:
            from pix import rgb
            c.a[self.a == k] = (*rgb(self.pal[k]), 255)
        return c
