"""The game's own lettering. Cell: 7 above the baseline, 2 below. Proportional."""
import json, os
from pix import *
G = {}
def g(ch, s): G[ch] = s.split('/')
def many(txt):
    for ln in txt.strip().split('\n'):
        ch, s = ln[0], ln[2:]
        g(ch, s)
many('''
A .xxx./xx.xx/xx.xx/xxxxx/xx.xx/xx.xx/xx.xx
B xxxx./xx.xx/xx.xx/xxxx./xx.xx/xx.xx/xxxx.
C .xxxx/xx.../xx.../xx.../xx.../xx.../.xxxx
D xxxx./xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/xxxx.
E xxxxx/xx.../xx.../xxxx./xx.../xx.../xxxxx
F xxxxx/xx.../xx.../xxxx./xx.../xx.../xx...
G .xxxx/xx.../xx.../xx.xx/xx.xx/xx.xx/.xxxx
H xx.xx/xx.xx/xx.xx/xxxxx/xx.xx/xx.xx/xx.xx
I xxxx/.xx./.xx./.xx./.xx./.xx./xxxx
J ..xxx/...xx/...xx/...xx/xx.xx/xx.xx/.xxx.
K xx.xx/xx.xx/xxxx./xxx../xxxx./xx.xx/xx.xx
L xx.../xx.../xx.../xx.../xx.../xx.../xxxxx
M xx...xx/xxx.xxx/xxxxxxx/xx.x.xx/xx...xx/xx...xx/xx...xx
N xx..xx/xxx.xx/xxx.xx/xx.xxx/xx.xxx/xx..xx/xx..xx
O .xxx./xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/.xxx.
P xxxx./xx.xx/xx.xx/xxxx./xx.../xx.../xx...
Q .xxx./xx.xx/xx.xx/xx.xx/xx.xx/xxxx./.xx.x
R xxxx./xx.xx/xx.xx/xxxx./xx.xx/xx.xx/xx.xx
S .xxxx/xx.../xx.../.xxx./...xx/...xx/xxxx.
T xxxxxx/..xx../..xx../..xx../..xx../..xx../..xx..
U xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/.xxx.
V xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/.xxx./..x..
W xx...xx/xx...xx/xx...xx/xx.x.xx/xxxxxxx/xxx.xxx/xx...xx
X xx.xx/xx.xx/.xxx./..x../.xxx./xx.xx/xx.xx
Y xx..xx/xx..xx/.xxxx./..xx../..xx../..xx../..xx..
Z xxxxx/...xx/..xx./.xxx./.xx../xx.../xxxxx
a ...../...../.xxx./...xx/.xxxx/xx.xx/.xxxx
b xx.../xx.../xxxx./xx.xx/xx.xx/xx.xx/xxxx.
c ..../..../.xxx/xx../xx../xx../.xxx
d ...xx/...xx/.xxxx/xx.xx/xx.xx/xx.xx/.xxxx
e ...../...../.xxx./xx.xx/xxxxx/xx.../.xxxx
f .xxx/xx../xxxx/xx../xx../xx../xx..
g ...../...../.xxxx/xx.xx/xx.xx/xx.xx/.xxxx/...xx/.xxx.
h xx.../xx.../xxxx./xx.xx/xx.xx/xx.xx/xx.xx
i xx/../xx/xx/xx/xx/xx
j .xx/.../.xx/.xx/.xx/.xx/.xx/.xx/xx.
k xx.../xx.../xx.xx/xxxx./xxx../xxxx./xx.xx
l xx/xx/xx/xx/xx/xx/xx
m ......../......../xxxxxxx./xx.xx.xx/xx.xx.xx/xx.xx.xx/xx.xx.xx
n ...../...../xxxx./xx.xx/xx.xx/xx.xx/xx.xx
o ...../...../.xxx./xx.xx/xx.xx/xx.xx/.xxx.
p ...../...../xxxx./xx.xx/xx.xx/xx.xx/xxxx./xx.../xx...
q ...../...../.xxxx/xx.xx/xx.xx/xx.xx/.xxxx/...xx/...xx
r ..../..../xx.x/xxxx/xx../xx../xx..
s ..../..../.xxx/xx../.xx./..xx/xxx.
t .xx./.xx./xxxx/.xx./.xx./.xx./..xx
u ...../...../xx.xx/xx.xx/xx.xx/xx.xx/.xxxx
v ...../...../xx.xx/xx.xx/xx.xx/.xxx./..x..
w ......../......../xx.xx.xx/xx.xx.xx/xx.xx.xx/xxxxxxxx/.xx..xx.
x ...../...../xx.xx/.xxx./..x../.xxx./xx.xx
y ...../...../xx.xx/xx.xx/xx.xx/xx.xx/.xxxx/...xx/.xxx.
z ..../..../xxxx/..xx/.xx./xx../xxxx
0 .xxx./xx.xx/xx.xx/xx.xx/xx.xx/xx.xx/.xxx.
1 .xx./xxx./.xx./.xx./.xx./.xx./xxxx
2 xxxx./...xx/...xx/.xxx./xx.../xx.../xxxxx
3 xxxx./...xx/...xx/.xxx./...xx/...xx/xxxx.
4 ..xxx/.x.xx/x..xx/x..xx/xxxxx/...xx/...xx
5 xxxxx/xx.../xx.../xxxx./...xx/...xx/xxxx.
6 .xxx./xx.../xx.../xxxx./xx.xx/xx.xx/.xxx.
7 xxxxx/...xx/...xx/..xx./.xx../.xx../.xx..
8 .xxx./xx.xx/xx.xx/.xxx./xx.xx/xx.xx/.xxx.
9 .xxx./xx.xx/xx.xx/.xxxx/...xx/...xx/.xxx.
. ../../../../../xx/xx
, ../../../../../xx/xx/.x/x.
! xx/xx/xx/xx/xx/../xx
? xxxx./...xx/...xx/.xxx./.xx../...../.xx..
' xx/xx/.x
" xx.xx/xx.xx/.x..x
: ../../xx/xx/../xx/xx
; ../../xx/xx/../xx/xx/.x/x.
- ..../..../..../xxxx
+ ....../..xx../..xx../xxxxxx/..xx../..xx..
/ ...x/...x/..x./..x./.x../.x../x...
( .xx/xx./xx./xx./xx./xx./.xx
) xx./.xx/.xx/.xx/.xx/.xx/xx.
% xx..x/xx.x./...x./..x../.x.../.x.xx/x..xx
& .xxx../xx.xx./xx.xx./.xxx../xx.x.x/xx..x./.xxx.x
* x.x/.x./x.x
= ..../..../xxxx/..../xxxx
< ...x/..xx/.xxx/xxxx/.xxx/..xx/...x
> x.../xx../xxx./xxxx/xxx./xx../x...
[ xxx/xx./xx./xx./xx./xx./xxx
] xxx/.xx/.xx/.xx/.xx/.xx/xxx
_ ...../...../...../...../...../...../xxxxx
# .x.x./xxxxx/.x.x./.x.x./xxxxx/.x.x.
| x/x/x/x/x/x/x
@ .xxxx./x....x/x.xx.x/x.xx.x/x.xxx./x...../.xxxx.
''')
g('\u2014', '......./......./......./xxxxxxx')
g('\u2026', '......../......../......../......../......../xx.xx.xx/xx.xx.xx')
g('\u2019', 'xx/xx/.x'); g('\u201c', 'x..x./xx.xx/xx.xx'); g('\u201d', 'xx.xx/xx.xx/.x..x')
g('\u00d7', '...../...../x...x/.x.x./..x../.x.x./x...x')
g('\u266a', '..xx./..xxx/..x.x/..x../xxx../xxx../.x...')
g('\u00e9', '..xx./.xx../.xxx./xx.xx/xxxxx/xx.../.xxxx')

def build():
    chars = sorted(G); W, H = 10, 10
    cols = 16; rows = (len(chars) + 1 + cols - 1) // cols
    c = Canvas(cols * W, rows * H); m = {' ': [0, 3]}
    for i, ch in enumerate(chars, 1):
        r = G[ch]; w = max(len(x) for x in r)
        for y, row in enumerate(r):
            for x, p in enumerate(row):
                if p == 'x': c.put(i % cols * W + x, i // cols * H + y, '#f8f8f8')
        m[ch] = [i, w]
    c.save('font.png')
    json.dump({'cw': W, 'ch': H, 'cols': cols, 'g': m}, open(os.path.join(OUT, 'font.json'), 'w'))

def text(c, x, y, s, col='#f8f8f8', sh='#302848'):
    for ch in s:
        if ch == ' ': x += 4; continue
        r = G[ch]
        for yy, row in enumerate(r):
            for xx, p in enumerate(row):
                if p == 'x':
                    if sh: 
                        for a, b in ((1, 0), (0, 1), (1, 1)):
                            if not (yy+b < len(r) and xx+a < len(r[yy+b]) and r[yy+b][xx+a] == 'x'): c.put(x+xx+a, y+yy+b, sh)
        for yy, row in enumerate(r):
            for xx, p in enumerate(row):
                if p == 'x': c.put(x + xx, y + yy, col)
        x += max(len(q) for q in r) + 1
    return x
if __name__ == '__main__':
    build()
    c = Canvas(300, 74); c.rect(0, 0, 300, 74, '#385080')
    for i, t in enumerate(['The sea around Carrow stopped moving twelve', 'years ago. Nell mends bells for a living.', '"You were never borrowed. You were ours."', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ 0123456789', 'abcdefghijklmnopqrstuvwxyz (!?) x4 50% & more', 'Quick, Jump! Why? Fizz; vex\u2026 \u2014 Cob\u2019s shell']):
        text(c, 4, 3 + i * 12, t)
    import sys; c.img().resize((900, 222), 0).save(sys.argv[1])
