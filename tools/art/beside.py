"""Shows drawings beside Nell on real ground, before they are built: python tools/art/beside.py out.png scale columns ground module "call()" "call()" ...
A call is written as in the module (beasts, busts, props_more); "sheet:name" takes the first picture of a built sheet, "small" adds everything at game size."""
import importlib, json, sys
from PIL import Image
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def first(n):
    m = json.load(open(R / 'art/sprites.json')); m = m.get('sheets', m)[n]
    return Image.open(R / f'art/spr/{n}.png').convert('RGBA').crop((0, 0, m['w'], m['h']))


def floor(w, h, g):
    a = Image.open(R / 'art/tiles.png').convert('RGBA'); v = json.load(open(R / 'art/tiles.json'))['ground'][g]['v']; im = Image.new('RGBA', (w, h))
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            n = v[(x * 7 + y * 13) // 16 % len(v)]
            for i in range(4):
                k = n + i; im.paste(a.crop((k % 32 * 8, k // 32 * 8, k % 32 * 8 + 8, k // 32 * 8 + 8)), (x + i % 2 * 8, y + i // 2 * 8))
    return im


if __name__ == '__main__':
    out, sc, cols, g, mod, *calls = sys.argv[1:]; sc, cols = int(sc), int(cols); small = 'small' in calls; ns = vars(importlib.import_module(mod))
    ims = [first(e[6:]) if e.startswith('sheet:') else Image.fromarray(eval(e, ns).a) for e in calls if e != 'small'] + [first('nell')]
    w, h = max(i.width for i in ims) + 4, max(i.height for i in ims) + 4; rows = -(-len(ims) // cols); W = floor(w * cols, h * rows, g)
    for k, i in enumerate(ims): W.alpha_composite(i, (k % cols * w + (w - i.width) // 2, k // cols * h + h - 2 - i.height))
    B = W.resize((W.width * sc, W.height * sc), 0)
    if small: C = Image.new('RGBA', (B.width, B.height + W.height)); C.paste(B, (0, 0)); C.paste(W, (0, B.height)); B = C
    B.save(out); print(B.size)
