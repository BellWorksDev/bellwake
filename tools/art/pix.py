"""Bellwake pixel-art library.

Two ways of drawing, mixed freely:
  * Canvas: plain pixels, ASCII stamps, lines, fills.
  * Clay:   little 3D shapes lit from the top left, quantised to a short colour ramp and outlined. This is how many
            handheld games of the era made their sprites (pre-rendered, then reduced to a palette).
All colours are snapped to 15-bit (each channel a multiple of 8) on save.
"""
import math, os, json, colorsys, time, contextlib
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'art')


# ---------------------------------------------------------------- colour
def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c[:3])


def snap(c):
    return tuple(min(248, (int(v) + 4) // 8 * 8) for v in rgb(c))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(base, n=5, dark=0.34, light=1.45, cool=0.06, warm=0.04):
    """dark -> light, darks drift to blue/purple, lights to yellow"""
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in rgb(base)])
    out = []
    mid = (n - 1) * 0.6
    for i in range(n):
        if i <= mid:
            t = 1 - i / mid if mid else 0
            nv = v * (1 - t * (1 - dark))
            ns = min(1, s * (1 + 0.25 * t) + 0.05 * t)
            target = 0.70
            d = ((target - h + 0.5) % 1) - 0.5
            nh = h + max(-cool, min(cool, d)) * t
        else:
            t = (i - mid) / (n - 1 - mid)
            nv = min(1, v * (1 + t * (light - 1)) + 0.04 * t)
            ns = s * (1 - 0.42 * t)
            target = 0.14
            d = ((target - h + 0.5) % 1) - 0.5
            nh = h + max(-warm, min(warm, d)) * t
        out.append(snap([x * 255 for x in colorsys.hsv_to_rgb(nh % 1, ns, nv)]))
    return out


INK = snap('#181028')


# ---------------------------------------------------------------- saving (several sessions build at the same time)
def replace_file(p, write):
    """write(f) fills a temporary file, which then takes the place of p in one step: a reader never sees half a file"""
    tmp = os.path.join(os.path.dirname(p), f'.{os.path.basename(p)}.{os.getpid()}.tmp')
    try:
        with open(tmp, 'wb') as f:
            write(f)
        for i in range(200):
            try:
                os.replace(tmp, p)
                return
            except PermissionError:      # Windows: somebody is reading p at this moment
                if i == 199:
                    raise
                time.sleep(0.05)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


@contextlib.contextmanager
def locked(timeout=60):
    """one process at a time. The system itself drops the lock when its process ends, so it can never go stale"""
    with open(os.path.join(OUT, '.build.lock'), 'a+b') as f:
        end = time.time() + timeout
        while True:
            try:
                f.seek(0)
                if os.name == 'nt':
                    import msvcrt
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.time() > end:
                    raise TimeoutError('art/.build.lock is held by another build')
                time.sleep(0.03)
        try:
            yield
        finally:
            if os.name == 'nt':
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, a=None):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 4), np.uint8) if a is None else a

    def copy(self):
        return Canvas(self.w, self.h, self.a.copy())

    def put(self, x, y, c, alpha=255):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.a[y, x] = (*snap(c), alpha)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.a[y, x]
        return np.zeros(4, np.uint8)

    def rect(self, x, y, w, h, c, alpha=255):
        x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(self.w, int(x + w)), min(self.h, int(y + h))
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = (0, 0, 0, 0) if c is None else (*snap(c), alpha)
        return self

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c); self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c); self.rect(x + w - 1, y, 1, h, c)
        return self

    def line(self, x0, y0, x1, y1, c, th=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n):
            t = i / max(1, n - 1)
            x, y = round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t)
            if th == 1:
                self.put(x, y, c)
            else:
                self.rect(x - th // 2, y - th // 2, th, th, c)
        return self

    def ellipse(self, cx, cy, rx, ry, c, alpha=255):
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1:
                    self.put(x, y, c, alpha)
        return self

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)):
            xs = []
            for i in range(len(pts)):
                (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
                if (y0 <= y + .5) != (y1 <= y + .5):
                    xs.append(x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(math.ceil(a - .5)), int(math.floor(b - .5)) + 1):
                    self.put(x, y, c)
        return self

    def stamp(self, rows, key, x=0, y=0, flip=False):
        if isinstance(rows, str):
            rows = [r for r in rows.strip('\n').split('\n')]
        for j, r in enumerate(rows):
            if flip:
                r = r[::-1]
            for i, ch in enumerate(r):
                if ch in key:
                    self.put(x + i, y + j, key[ch])
        return self

    def blit(self, o, x=0, y=0, flip=False, alpha=None):
        a = o.a[:, ::-1] if flip else o.a
        x, y = int(x), int(y)
        for j in range(o.h):
            yy = y + j
            if not 0 <= yy < self.h:
                continue
            x0, x1 = max(0, x), min(self.w, x + o.w)
            if x1 <= x0:
                continue
            src = a[j, x0 - x:x1 - x]
            m = src[:, 3] > 0
            self.a[yy, x0:x1][m] = src[m]
        return self

    def crop(self, x, y, w, h):
        return Canvas(w, h, self.a[y:y + h, x:x + w].copy())

    def flip(self):
        return Canvas(self.w, self.h, self.a[:, ::-1].copy())

    def flipv(self):
        return Canvas(self.w, self.h, self.a[::-1].copy())

    def rot90(self, k=1):
        a = np.rot90(self.a, -k).copy()
        return Canvas(a.shape[1], a.shape[0], a)

    def outline(self, c=INK, diag=False):
        m = self.a[..., 3] > 0
        p = np.pad(m, 1)
        n = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if diag:
            n |= p[:-2, :-2] | p[2:, 2:] | p[2:, :-2] | p[:-2, 2:]
        self.a[n & ~m] = (*snap(c), 255)
        return self

    def recolor(self, mp):
        out = self.copy()
        for a, b in mp.items():
            a = snap(a)
            m = (self.a[..., 0] == a[0]) & (self.a[..., 1] == a[1]) & (self.a[..., 2] == a[2]) & (self.a[..., 3] > 0)
            out.a[m, :3] = snap(b)
        return out

    def tint(self, c, t):
        out = self.copy()
        m = self.a[..., 3] > 0
        col = np.array(rgb(c), float)
        v = self.a[m][:, :3] * (1 - t) + col * t
        out.a[m, :3] = np.minimum(248, (v.astype(int) + 4) // 8 * 8)
        return out

    def map(self, fn):
        out = self.copy()
        for y in range(self.h):
            for x in range(self.w):
                if self.a[y, x, 3]:
                    r = fn(x, y, tuple(int(v) for v in self.a[y, x, :3]))
                    if r is None:
                        out.a[y, x] = 0
                    else:
                        out.a[y, x, :3] = snap(r)
        return out

    def colors(self):
        m = self.a[..., 3] > 0
        return len(np.unique(self.a[m][:, :3], axis=0)) if m.any() else 0

    def limit(self, n=15):
        """merge nearest colours until at most n remain"""
        m = self.a[..., 3] > 0
        if not m.any():
            return self
        cols, inv, cnt = np.unique(self.a[m][:, :3], axis=0, return_inverse=True, return_counts=True)
        inv = inv.reshape(-1)
        cols = cols.astype(float); cnt = cnt.astype(float)
        parent = list(range(len(cols)))
        alive = set(parent)
        w = np.array([2, 4, 3.])
        while len(alive) > n:
            ids = sorted(alive)
            c = cols[ids]
            d = (((c[:, None] - c[None]) ** 2) * w).sum(-1)
            k = cnt[ids]
            d = d * np.minimum(k[:, None], k[None]) ** 0.5
            np.fill_diagonal(d, 1e18)
            i, j = np.unravel_index(d.argmin(), d.shape)
            i, j = ids[i], ids[j]
            if cnt[i] < cnt[j]:
                i, j = j, i
            cnt[i] += cnt[j]
            alive.remove(j)
            for q in range(len(parent)):
                if parent[q] == j:
                    parent[q] = i
        res = np.array([cols[parent[q]] for q in range(len(parent))], np.uint8)
        self.a[m, :3] = res[inv]
        return self

    def img(self):
        return Image.fromarray(self.a, 'RGBA')

    def save(self, rel):
        p = os.path.join(OUT, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        replace_file(p, lambda f: self.img().save(f, format='PNG', optimize=True))


def hstack(frames, w=None, h=None):
    w = w or max(f.w for f in frames)
    h = h or max(f.h for f in frames)
    c = Canvas(w * len(frames), h)
    for i, f in enumerate(frames):
        c.blit(f, i * w + (w - f.w) // 2, h - f.h)
    return c


# ---------------------------------------------------------------- clay
class Clay:
    """Shapes in screen space: x right, y down, z toward the viewer."""
    L = np.array([-0.50, -0.68, 0.54])

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.z = np.full((h, w), -1e9)
        self.n = np.zeros((h, w, 3))
        self.m = np.full((h, w), -1, int)
        self.g = np.zeros((h, w), int)     # group: outlines are drawn between groups
        self.bias = np.zeros((h, w))
        self.mats = []
        self.X, self.Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
        self._g = 0
        self.L = Clay.L / np.linalg.norm(Clay.L)

    def group(self):
        self._g += 1
        return self

    def mat(self, r):
        r = tuple(tuple(c) for c in r)
        if r not in self.mats:
            self.mats.append(r)
        return self.mats.index(r)

    def _write(self, mask, z, nx, ny, nz, r, bias=0):
        k = mask & (z > self.z)
        self.z[k] = z[k]
        ln = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
        self.n[k, 0] = (nx / ln)[k]; self.n[k, 1] = (ny / ln)[k]; self.n[k, 2] = (nz / ln)[k]
        self.m[k] = self.mat(r); self.g[k] = self._g; self.bias[k] = bias

    def ball(self, x, y, z, rx, ry=None, rz=None, r=None, rot=0, bias=0, clip=None, flat=1.0):
        ry = rx if ry is None else ry
        rz = min(rx, ry) if rz is None else rz
        dx, dy = self.X - x, self.Y - y
        if rot:
            c, s = math.cos(rot), math.sin(rot)
            u, v = dx * c + dy * s, -dx * s + dy * c
        else:
            u, v = dx, dy
        q = 1 - (u / rx) ** 2 - (v / ry) ** 2
        mask = q > 0
        if clip is not None:
            mask &= clip(self.X, self.Y)
        w = np.sqrt(np.maximum(q, 0))
        nu, nv, nz = u / rx ** 2, v / ry ** 2, w / rz * flat
        if rot:
            nx, ny = nu * c - nv * s, nu * s + nv * c
        else:
            nx, ny = nu, nv
        self._write(mask, z + w * rz, nx, ny, nz, r, bias)
        return self

    def limb(self, a, b, r0, r1=None, r=None, bias=0):
        """capsule from a to b (x,y,z), radius r0 -> r1"""
        r1 = r0 if r1 is None else r1
        a, b = np.array(a, float), np.array(b, float)
        d = b[:2] - a[:2]
        L2 = max(1e-6, (d ** 2).sum())
        t = np.clip(((self.X - a[0]) * d[0] + (self.Y - a[1]) * d[1]) / L2, 0, 1)
        cx, cy, cz = a[0] + d[0] * t, a[1] + d[1] * t, a[2] + (b[2] - a[2]) * t
        rr = r0 + (r1 - r0) * t
        dx, dy = self.X - cx, self.Y - cy
        q = rr * rr - dx * dx - dy * dy
        w = np.sqrt(np.maximum(q, 0))
        self._write(q > 0, cz + w, dx, dy, w, r, bias)
        return self

    def cone(self, x, y0, y1, w0, w1, z=0, r=None, bias=0, skew=0, curve=0, depth=1.0):
        """vertical body from y0 (half width w0) to y1 (half width w1), round in section"""
        t = (self.Y - y0) / (y1 - y0)
        tt = np.clip(t, 0, 1)
        hw = w0 + (w1 - w0) * (tt + curve * tt * (1 - tt) * 4)
        cx = x + skew * tt
        u = (self.X - cx) / np.maximum(hw, .01)
        mask = (t >= 0) & (t <= 1) & (np.abs(u) < 1)
        w = np.sqrt(np.maximum(0, 1 - u * u))
        slope = (w1 - w0) / (y1 - y0)
        self._write(mask, z + w * hw * depth, u, np.full_like(u, -slope * .6), w, r, bias)
        return self

    def slab(self, pts, z, r=None, n=(0, 0, 1), bias=0):
        """flat polygon with one normal"""
        c = Canvas(self.w, self.h).poly(pts, (255, 255, 255))
        mask = c.a[..., 3] > 0
        o = np.ones((self.h, self.w))
        self._write(mask, o * z, o * n[0], o * n[1], o * n[2], r, bias)
        return self

    def render(self, outline=True, inner=True, amb=0.30, edge=1.1, gain=0.95, ink=None, thr=2.2):
        c = Canvas(self.w, self.h)
        lit = np.clip((self.n * self.L).sum(-1), 0, 1) * gain + amb * 0.6
        P = np.pad(self.z, 1, constant_values=-1e9)
        G = np.pad(self.g, 1, constant_values=-1)
        M = np.pad(self.m, 1, constant_values=-1)
        dark = np.zeros((self.h, self.w), bool)
        if inner:
            for sl in ((slice(0, -2), slice(1, -1)), (slice(2, None), slice(1, -1)),
                       (slice(1, -1), slice(0, -2)), (slice(1, -1), slice(2, None))):
                dz = P[sl] - self.z
                dark |= (dz > thr) & (M[sl] >= 0)
                dark |= (dz > 0) & (G[sl] != self.g) & (M[sl] >= 0)
        for y in range(self.h):
            for x in range(self.w):
                m = self.m[y, x]
                if m < 0:
                    continue
                r = self.mats[m]
                v = lit[y, x] + self.bias[y, x]
                i = int(v * len(r))
                i = max(0, min(len(r) - 1, i))
                if dark[y, x]:
                    i = max(0, min(i - 1, len(r) // 2 - 1))
                c.a[y, x] = (*r[i], 255)
        if outline:
            m = self.m >= 0
            for y in range(self.h):
                for x in range(self.w):
                    if m[y, x]:
                        continue
                    best = None
                    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                        xx, yy = x + dx, y + dy
                        if 0 <= xx < self.w and 0 <= yy < self.h and m[yy, xx]:
                            d = self.mats[self.m[yy, xx]][0]
                            if best is None or sum(d) < sum(best):
                                best = d
                    if best is not None:
                        c.a[y, x] = (*snap(ink or mix(best, INK, 0.62)), 255)
        return c


# ---------------------------------------------------------------- sprite sheets
SPRITES = {}


def sheet(name, anims, ox=None, oy=None, colors=15, **meta):
    """anims: {anim: (fps, [Canvas...])}; every frame is padded to one size, feet at (ox, oy)."""
    frames, table = [], {}
    w = max(f.w for _, fs in anims.values() for f in fs)
    h = max(f.h for _, fs in anims.values() for f in fs)
    seen = {}
    for a, (fps, fs) in anims.items():
        idx = []
        for f in fs:
            k = f.a.tobytes() + bytes([f.w % 256, f.h % 256])
            if k not in seen:
                g = Canvas(w, h).blit(f, (w - f.w) // 2, h - f.h)
                seen[k] = len(frames)
                frames.append(g)
            idx.append(seen[k])
        table[a] = {'fps': fps, 'f': idx}
    cols = max(1, min(len(frames), 1024 // w))
    rows = (len(frames) + cols - 1) // cols
    c = Canvas(cols * w, rows * h)
    for i, f in enumerate(frames):
        c.blit(f, i % cols * w, i // cols * h)
    if colors:
        c.limit(colors)
    c.save(f'spr/{name}.png')
    SPRITES[name] = {'w': w, 'h': h, 'cols': cols, 'ox': w // 2 if ox is None else ox, 'oy': h if oy is None else oy,
                     'a': table, **meta}


def save_meta():
    p = os.path.join(OUT, 'sprites.json')
    with locked():
        old = {}
        if os.path.exists(p):
            with open(p) as f:
                old = json.load(f)
        old.update(SPRITES)
        text = json.dumps(old, separators=(',', ':'), sort_keys=True)
        replace_file(p, lambda f: f.write(text.encode()))


def preview(items, path, scale=4, bg='#508048', cols=8):
    """contact sheet for looking at the work"""
    w = max(i.w for i in items) + 2
    h = max(i.h for i in items) + 2
    rows = (len(items) + cols - 1) // cols
    c = Canvas(w * cols, h * rows)
    c.rect(0, 0, c.w, c.h, bg)
    for k, i in enumerate(items):
        c.blit(i, k % cols * w + (w - i.w) // 2, k // cols * h + h - 1 - i.h)
    c.img().resize((c.w * scale, c.h * scale), Image.NEAREST).convert('RGB').save(path)
