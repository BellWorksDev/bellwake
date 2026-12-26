"""Checks all texts: box fit, names, moods, sounds, flags, items. Run through build_text.py; `--lists` prints marks, fx and flags."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WITH, WITHOUT = 164, 208
FONT = json.load(open(os.path.join(ROOT, 'art', 'font.json'), encoding='utf-8'))['g']
SPR = json.load(open(os.path.join(ROOT, 'art', 'sprites.json'), encoding='utf-8'))
LOOPS = json.load(open(os.path.join(ROOT, 'audio', 'loops.json'), encoding='utf-8'))
MUSIC = {f[:-4] for f in os.listdir(os.path.join(ROOT, 'audio', 'music')) if f.endswith('.ogg')}
SFX = {f[:-4] for f in os.listdir(os.path.join(ROOT, 'audio', 'sfx')) if f.endswith('.wav')}
MOODS = {'n', 'happy', 'sad', 'angry', 'shock', 'shut'}
KIND = {
    'item': 'cob moorline bellows burstfish brinesalt remembrancer'.split(),
    'gear': 'clapper tidefork eelskin songsteel boots lantern iron_moorline storm_bellows twin_burstfish tongue coat'.split(),
    'ribbon': 'gull heron magpie wren thistle ember moss knell'.split(),
    'keep': 'boat pipe watch spoon specs collar letter harmonica ring marble doll shoe'.split(),
    'shard': None, 'thing': None, 'brass': None, 'all': None, 'food': 'bun roll loaf cheese pie'.split()}
NUMS = {'act', 'brass', 'shards', 'clapper', 'given'}
BTN = {'a', 'b', 'r', 'l', 'start', 'select', 'dir'}
NARGS = {'tell': 1, 'say': 3, 'ask': 4, 'if': 3, 'call': 1, 'set': 1, 'add': 2, 'act': 1, 'give': 2, 'return': 1, 'take': (1, 2), 'go': (2, 3),
         'face': 2, 'anim': 2, 'emote': 2, 'show': 2, 'hide': (1, 2), 'hush': 1, 'wake': 1, 'cam': (1, 2), 'wait': 1, 'music': (1, 2), 'jingle': 1,
         'sfx': 1, 'shake': 2, 'flash': 1, 'fade': (2, 3), 'tint': (1, 2), 'map': 2, 'fight': 1, 'tide': 1, 'card': 2, 'fx': (1, 2), 'shop': (1, 2), 'heal': 1}
BUILTIN = {'nell', 'cob'}
# things on the maps that a scene can move, hide or animate, by their id=
MAP_IDS = {i for f in os.listdir(os.path.join(ROOT, 'data', 'maps')) if f.endswith('.txt')
           for i in re.findall(r'^\+ [^\n]*?\bid=(\w+)', open(os.path.join(ROOT, 'data', 'maps', f), encoding='utf-8').read(), re.M)}


def width(t):
    return sum(FONT[c][1] + 1 for c in t)


def plain(t):
    t = re.sub(r'\{(\w+)\}', lambda m: '' if m[1] == 'p' else '\x01' if m[1] in BTN else '\x02', t)
    return t.replace('*', '').replace('~', '')


def wide(w):
    return sum(40 if c == '\x01' else FONT[c][1] + 1 if c in FONT else 0 for c in w)


def wrap(t, W):
    lines, cur = [], ''
    for w in plain(t).split(' '):
        n = cur + ' ' + w if cur else w
        if wide(n) - 1 <= W: cur = n
        else: lines.append(cur); cur = w
    return lines + [cur]


class Check:
    def __init__(s, R, where):
        s.R, s.where, s.bad, s.n, s.words = R, where, [], 0, 0
        s.read, s.sets, s.marks, s.fx, s.seen, s.fights = {}, {}, {}, {}, {}, {}
        s.ext = {}
        p = os.path.join(HERE, 'flags.txt')
        if os.path.exists(p):
            for l in open(p, encoding='utf-8'):
                if ':' in l and not l.startswith('//'): s.ext[l.split(':')[0].strip()] = l.split(':', 1)[1].strip()

    def err(s, at, m): s.bad.append(f'{at}: {m}')

    def text(s, at, t, W, rows=3, dup=True):
        s.n += 1; s.words += len(t.split())
        if not t.strip(): return s.err(at, 'empty text')
        for c in re.sub(r'\{\w+\}', '', t):
            if c not in FONT and c not in '*~': s.err(at, f'the font has no {c!r}')
        if '\x02' in plain(t): s.err(at, f'unknown mark in: {t[:50]}')
        if t.count('*') % 2 or t.count('~') % 2: s.err(at, f'unclosed mark: {t[:50]}')
        if '  ' in t or t != t.strip(): s.err(at, f'stray spaces: {t[:50]}')
        L = wrap(t, W)
        if len(L) > rows: s.err(at, f'{len(L)} lines, {rows} allowed: {t[:60]}')
        for l in L:
            if wide(l) - 1 > W: s.err(at, f'word too wide: {l}')
        if dup and len(t) > 30:
            if t in s.seen and s.seen[t] != at: s.err(at, f'same words as {s.seen[t]}: {t[:50]}')
            s.seen[t] = at

    def cond(s, at, c):
        if not c or c == 'never': return
        for g in c.split(' | '):
            for t in g.split():
                t = t.lstrip('!')
                m = re.fullmatch(r'([a-z_0-9]+)(>=|<=|=|<|>)(-?\d+)', t)
                if m:
                    if m[1] not in NUMS: s.read.setdefault('#' + m[1], at)
                    continue
                m = re.fullmatch(r'(item|gear|ribbon|keep|given|tide):([a-z_]+)', t)
                if m:
                    k = {'given': 'keep'}.get(m[1], m[1])
                    if k == 'tide':
                        if m[2] not in ('low', 'high'): s.err(at, f'bad tide in {c}')
                    elif m[2] not in KIND[k]: s.err(at, f'unknown {k} {m[2]}')
                    continue
                if re.fullmatch(r'[a-z_0-9]+', t): s.read.setdefault(t, at)
                else: s.err(at, f'condition not understood: {t}')

    def who(s, at, w):
        w = str(w).lstrip('&')
        if w not in s.R['talk'] and w not in BUILTIN and w not in MAP_IDS and w != 'self': s.err(at, f'unknown person {w}')

    def goods(s, at, g):
        if g['kind'] not in ('item', 'gear', 'ribbon', 'thing', 'food'): s.err(at, f"cannot sell a {g['kind']}"); return
        if KIND[g['kind']] and g['id'] not in KIND[g['kind']]: s.err(at, f"unknown {g['kind']} {g['id']}")
        if g['id'] not in s.R['items']: s.err(at, f"no item text for {g['id']}")
        elif wide(s.R['items'][g['id']]['name']) - 1 > 80: s.err(at, f"name of {g['id']} too wide for the list (80 pixels)")
        if g['price'] <= 0 or not g['text'] or not g['sold']: s.err(at, f"{g['id']} needs a price, text and sold")
        if g['kind'] == 'thing': s.sets.setdefault(g['id'], at)

    def steps(s, at, L, me):
        for st in L:
            op, a = st[0], st[1:]
            if op not in NARGS: s.err(at, f'unknown step {op}'); continue
            lo, hi = NARGS[op] if isinstance(NARGS[op], tuple) else (NARGS[op],) * 2
            if op not in ('if', 'ask') and not lo <= len(a) <= hi: s.err(at, f'{op} has {len(a)} values, needs {lo}-{hi}'); continue
            if op in ('say', 'ask'):
                w = me if a[0] == 'self' else a[0]
                if w is None: s.err(at, 'self in a scene'); continue
                s.who(at, w)
                T = s.R['talk'].get(w, {})
                por = T.get('portrait') or ('p_' + w if w in BUILTIN else '')
                if por and por not in SPR and not s.ext.get('art_' + por): s.err(at, f'no portrait {por}')
                if por in SPR and a[1] != 'n' and a[1] not in SPR[por].get('a', {}): s.err(at, f'{por} has no mood {a[1]}')
                s.text(at, a[2], WITH if por else WITHOUT)
                if op == 'ask':
                    if not 2 <= len(a[3]) <= 4: s.err(at, 'needs 2 to 4 choices')
                    for name, sub in a[3]: s.text(at, name, 140, 1, False); s.steps(at, sub, me)
            elif op == 'tell': s.text(at, a[0], WITHOUT)
            elif op == 'if': s.cond(at, a[0]); s.steps(at, a[1], me); s.steps(at, a[2], me)
            elif op == 'call':
                if a[0] not in s.R['scenes']: s.err(at, f'no scene {a[0]}')
            elif op == 'shop':
                if a[0] not in s.R['shops']: s.err(at, f'no shop {a[0]}')
            elif op == 'set': s.sets.setdefault(a[0], at)
            elif op == 'add':
                if a[0] != 'brass': s.sets.setdefault('#' + a[0], at)
            elif op == 'return':
                if a[0] not in KIND['keep']: s.err(at, f'unknown keepsake {a[0]}')
            elif op in ('give', 'take'):
                if a[0] not in KIND: s.err(at, f'{op}: unknown kind {a[0]}')
                elif KIND[a[0]] and (len(a) < 2 or a[1] not in KIND[a[0]]): s.err(at, f'{op}: unknown {a}')
                if a[0] == 'thing' and op == 'give': s.sets.setdefault(a[1], at)
                if op == 'give' and a[0] in ('item', 'gear', 'ribbon', 'keep', 'thing') and a[1] not in s.R['items']:
                    s.err(at, f'no item text for {a[1]}')
            elif op in ('go', 'show'): s.who(at, a[0]); s.marks.setdefault(a[1], at)
            elif op in ('face', 'anim', 'emote', 'hide', 'hush', 'wake'): s.who(at, a[0])
            elif op == 'music':
                if a[0] not in MUSIC and a[0] not in ('', 'map'): s.err(at, f'no music {a[0]}')
            elif op == 'jingle':
                if a[0] not in MUSIC: s.err(at, f'no jingle {a[0]}')
            elif op == 'sfx':
                if a[0] not in SFX: s.err(at, f'no sound {a[0]}')
            elif op == 'fight':
                s.fights.setdefault(a[0], at)
                if a[0] not in s.R['bosses']: s.err(at, f'no boss {a[0]}')
            elif op == 'card':
                s.text(at, a[0], 160, 1, False)
                if a[1]: s.text(at, a[1], WITHOUT, 1, False)
            elif op == 'fx': s.fx.setdefault(a[0], at)
            elif op == 'map': s.marks.setdefault(f'{a[0]}/{a[1]}', at)
            elif op == 'cam' and a[0] != 'nell' and a[0] not in s.R['talk']: s.marks.setdefault(a[0], at)

    def run(s):
        R = s.R
        for id, v in R['scenes'].items(): s.steps(f'scene {id}', v['steps'], None)
        for id, v in R['talk'].items():
            at = f'talk {id}'
            s.cond(at, v['hushed']); s.cond(at, v['here'])
            if v['sheet'] and v['sheet'] not in SPR and not s.ext.get('art_' + v['sheet']): s.err(at, f'no figure {v["sheet"]}')
            if v['voice'] not in ('text_a', 'text_b', 'text_c'): s.err(at, f'no voice {v["voice"]}')
            if v['name']: s.text(at, v['name'], 120, 1, False)
            had = set()
            for i, e in enumerate(v['talk']):
                key = frozenset(frozenset(g.split()) for g in e['if'].split(' | '))
                if key in had: s.err(at, f'two entries with the condition "{e["if"]}"')
                had.add(key)
                s.cond(at, e['if']); s.steps(f'{at}:{i}', e['steps'], id); s.steps(f'{at}:{i}+', e.get('again', []), id)
                if not e['steps']: s.err(at, f'entry {i} says nothing')
                if not e['if'] and i < len(v['talk']) - 1: s.err(at, f'entries after {i} can never be reached')
            if v['talk'] and v['talk'][-1]['if'] and not v['here']: s.err(at, 'last entry has a condition: may have nothing to say')
        for id, v in R['items'].items():
            at = f'item {id}'
            for k, W, rows in (('name', 120, 1), ('short', WITHOUT, 2), ('get', WITHOUT, 3), ('how', WITHOUT, 3)):
                if k in v: s.text(at, v[k], W, rows, False)
                elif k != 'how': s.err(at, f'no {k}')
        for i, g in enumerate(R['journal']['main']):
            at = f'goal {i}'; s.cond(at, g.get('if', '')); s.text(at, g.get('title', ''), 160, 1, False); s.text(at, g.get('text', ''), WITHOUT, 4)
        for id, q in R['journal']['quests'].items():
            at = f'quest {id}'; s.text(at, q.get('title', ''), 160, 1, False); s.cond(at, q.get('open', '')); s.cond(at, q.get('done', ''))
            for k in ('open', 'done', 'end'):
                if not q.get(k): s.err(at, f'no {k}')
            for st in q['stages']: s.cond(at, st['if']); s.text(at, st['text'], WITHOUT, 4)
            if q.get('end'): s.text(at, q['end'], WITHOUT, 4)
        for id, v in R['shops'].items():
            for k in ('poor', 'full'):
                if v.get(k): s.text(f'shop {id} {k}', v[k], WITHOUT, 3)
            for g in v['goods']:
                s.goods(f'shop {id}', g); s.text(f'shop {id}', g['sold'], WITHOUT, 3); s.cond(f'shop {id}', g['if']); s.text(f'shop {id}', g['text'], WITHOUT, 3)
        for id, v in R['bosses'].items():
            s.text(f'boss {id}', v['name'], 160, 1, False)
            for k, t in v['lines'].items(): s.text(f'boss {id} {k}', t, WITHOUT, 2)
        for id, v in R['misc'].items():
            for t in (v if isinstance(v, list) else v.values()):
                if t != '-': s.text(f'misc {id}', t, WITHOUT, 3, False)
        for f, at in s.read.items():
            if f not in s.sets and f not in s.ext: s.err(at, f'{f} is read but set nowhere')
        return s


def main(R=None, where=None):
    if R is None:
        import build_text
        R, where = build_text.build()
    c = Check(R, where or {}).run()
    for b in c.bad[:60]: print('BAD', b)
    if len(c.bad) > 60: print(f'... {len(c.bad) - 60} more')
    print(f'{"OK" if not c.bad else "NOT OK"}: {c.n} texts, {c.words} words, {len(R["scenes"])} scenes, {len(R["talk"])} to talk to, {len(c.bad)} faults')
    if '--lists' in sys.argv:
        for name, d in (('marks', c.marks), ('fx', c.fx), ('flags set', c.sets), ('set but never read', {k: v for k, v in c.sets.items() if k not in c.read}), ('fights', c.fights)):
            print(f'-- {name}: ' + ', '.join(f'{k} ({v})' if name != 'flags set' else k for k, v in sorted(d.items())))
    return 1 if c.bad else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
