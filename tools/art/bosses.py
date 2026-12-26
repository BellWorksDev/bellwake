"""The faint look: the Keeper out of the light and the First Toll's echo. The bosses themselves are all drawn in beasts.py. See docs/ART.md."""
import numpy as np
from pix import snap

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def faint(im):
    """The Keeper out of the light: cold blue tones, the hem worn away, only an ember left in the lantern."""
    r = [snap(c) for c in ('#202848', '#304068', '#486090', '#7090b8', '#a0c0d8')]
    o = im.copy()
    a = im.a.astype(int); lum = (a[..., 0] * 3 + a[..., 1] * 6 + a[..., 2]) / 10
    for y, x in zip(*np.nonzero(im.a[..., 3])):
        o.a[y, x, :3] = r[int(np.searchsorted((40, 90, 140, 215), lum[y, x]))]
    ys, xs = np.mgrid[0:im.h, 0:im.w]
    o.a[(ys > 82) & (BAYER[ys % 4, xs % 4] < (ys - 82) / 26)] = 0
    return o
