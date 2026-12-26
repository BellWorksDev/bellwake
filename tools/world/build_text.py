"""Builds data/text/*.json from tools/world/text/*.txt, then runs the checker. Format: docs/WORLD.md."""
import json, os, re, shlex, sys, glob
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC, OUT = os.path.join(HERE, 'text'), os.path.join(ROOT, 'data', 'text')
SAY = re.compile(r"^([a-z_0-9]+)(?: (n|happy|sad|angry|shock|shut))?: (.+)$")
errors = []


def num(s):
    return int(s) if re.fullmatch(r'-?\d+', s) else float(s) if re.fullmatch(r'-?\d*\.\d+', s) else s


def words(s):
    lx = shlex.shlex(s, posix=True)
    lx.whitespace_split, lx.commenters, lx.quotes = True, '', '"'
    return list(lx)


def steps(L, i, ind):
    """L = [(where, indent, text)]; reads the block at indentation `ind` -> (steps, next i)"""
    out = []
    while i < len(L):
        w, d, t = L[i]
        if d < ind or t.startswith('- ') or t in ('else', 'again') or t.startswith('?'): break
        if d > ind: errors.append(f'{w}: too far in: {t[:40]}'); i += 1; continue
        i += 1
        if t.startswith('> '):
            a = words(t[2:])
            out.append(a[:1] + [num(x) for x in a[1:]])
        elif t.startswith(': '): out.append(['tell', t[2:]])
        elif t.startswith('if '):
            yes, i = steps(L, i, ind + 1); no = []
            if i < len(L) and L[i][1] == ind and L[i][2] == 'else': no, i = steps(L, i + 1, ind + 1)
            out.append(['if', t[3:], yes, no])
        elif t.startswith('ask '):
            m = SAY.match(t[4:])
            if not m: errors.append(f'{w}: bad ask'); continue
            ch = []
            while i < len(L) and L[i][1] == ind and L[i][2].startswith('- '):
                name = L[i][2][2:]
                s, i = steps(L, i + 1, ind + 1)
                ch.append([name, s])
            out.append(['ask', m[1], m[2] or 'n', m[3], ch])
        else:
            m = SAY.match(t)
            if m: out.append(['say', m[1], m[2] or 'n', m[3]])
            else: errors.append(f'{w}: not understood: {t[:60]}')
    return out, i


def fields(L):
    d = {}
    for w, ind, t in L:
        m = re.match(r'^([a-z_0-9]+): ?(.*)$', t)
        if m: d[m[1]] = m[2]
        else: errors.append(f'{w}: needs "key: value": {t[:50]}')
    return d


def talk(L):
    ents, i = [], 0
    while i < len(L):
        w, ind, t = L[i]
        if not t.startswith('?'): errors.append(f'{w}: a talk entry starts with "?": {t[:40]}'); i += 1; continue
        e = {'if': t[1:].strip()}
        e['steps'], i = steps(L, i + 1, 0)
        if i < len(L) and L[i][2] == 'again': e['again'], i = steps(L, i + 1, 0)
        if i < len(L) and not L[i][2].startswith('?'): errors.append(f'{L[i][0]}: stray line: {L[i][2][:40]}'); i += 1
        ents.append(e)
    return ents


def build():
    R = {k: {} for k in ('scenes', 'talk', 'items', 'shops', 'bosses', 'misc')}
    R['journal'] = {'main': [], 'quests': {}}
    where = {}
    for path in sorted(glob.glob(os.path.join(SRC, '*.txt'))):
        blocks, cur = [], None
        for n, raw in enumerate(open(path, encoding='utf-8'), 1):
            line = raw.rstrip()
            if not line.strip() or line.startswith('//'): continue
            w = f'{os.path.basename(path)}:{n}'
            if line.startswith('## '):
                cur = (w, line[3:], []); blocks.append(cur); continue
            if cur is None: errors.append(f'{w}: before the first block'); continue
            sp = len(line) - len(line.lstrip(' '))
            if sp % 2: errors.append(f'{w}: odd indentation')
            cur[2].append((w, sp // 2, line.strip()))
        for w, head, L in blocks:
            h = words(head)
            kind, rest = h[0], h[1:]
            id = rest[0] if rest and '=' not in rest[0] else ''
            at = dict(x.split('=', 1) for x in rest if '=' in x)
            if kind != 'goal':
                if not id: errors.append(f'{w}: no id'); continue
                if (kind, id) in where: errors.append(f'{w}: {kind} {id} is already in {where[kind, id]}')
                where[kind, id] = w
            if kind == 'scene':
                s, i = steps(L, 0, 0)
                if i < len(L): errors.append(f'{L[i][0]}: stray line: {L[i][2][:40]}')
                R['scenes'][id] = {'steps': s}
            elif kind == 'talk':
                e = {'name': '', 'sheet': '', 'portrait': '', 'voice': 'text_a', 'hushed': '', 'here': ''}
                for k in at:
                    if k not in e: errors.append(f'{w}: unknown key {k}')
                e.update(at)
                if not e['hushed']: e['hushed'] = 'never'
                e['talk'] = talk(L)
                R['talk'][id] = e
            elif kind == 'item': R['items'][id] = fields(L)
            elif kind == 'goal': R['journal']['main'].append(fields(L) | {'_w': w})
            elif kind == 'quest':
                q = {'stages': []}
                for w2, ind, t in L:
                    m = re.match(r'^([a-z]+): ?(.*)$', t)
                    if not m: errors.append(f'{w2}: needs "key: value"'); continue
                    if m[1] == 'stage': q['stages'].append({'if': m[2], 'text': '', 'goal': ''})
                    elif m[1] in ('text', 'goal'): q['stages'][-1][m[1]] = m[2]
                    else: q[m[1]] = m[2]
                R['journal']['quests'][id] = q
            elif kind == 'shop':
                s = {'owner': at.get('owner', ''), 'goods': []}
                for w2, ind, t in L:
                    m = re.match(r'^([a-z]+): ?(.*)$', t)
                    if not m: errors.append(f'{w2}: needs "key: value"'); continue
                    if m[1] == 'sell':
                        k, i2, p = m[2].split()
                        s['goods'].append({'kind': k, 'id': i2, 'price': int(p), 'if': '', 'text': '', 'sold': ''})
                    elif s['goods']: s['goods'][-1][m[1]] = m[2]
                    elif m[1] in ('poor', 'full'): s[m[1]] = m[2]        # the owner's own words for no brass, for full health
                    else: errors.append(f'{w2}: "{m[1]}" before the first sell:')
                R['shops'][id] = s
            elif kind == 'boss':
                f = fields(L)
                R['bosses'][id] = {'name': f.pop('name', ''), 'title': f.pop('title', ''), 'lines': f}
            elif kind == 'misc':
                R['misc'][id] = [t for _, _, t in L] if at.get('list') else fields(L)
            else: errors.append(f'{w}: unknown block {kind}')
    for g in R['journal']['main']: g.pop('_w')
    return R, where


def main():
    R, where = build()
    for e in errors: print('SYNTAX', e)
    if errors: return 1
    os.makedirs(OUT, exist_ok=True)
    for k, v in R.items():
        p = os.path.join(OUT, k + '.json')
        s = json.dumps(v, ensure_ascii=False, separators=(',', ':'))
        s = re.sub(r'(?<=[\]}]),(?="[a-z_0-9]+":\{)', ',\n', s)
        if os.path.exists(p) and open(p, encoding='utf-8').read() == s: continue
        with open(p + '.new', 'w', encoding='utf-8', newline='\n') as f: f.write(s)
        os.replace(p + '.new', p)
    import check_text
    return check_text.main(R, where)


if __name__ == '__main__': sys.exit(main())
