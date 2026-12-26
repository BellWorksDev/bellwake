#!/usr/bin/env python3
"""Walks through a map without Godot: can Nell get to everything, at every stage of the story?
Run: python tools/world/walk.py MAP [STAGE ...]     (no stages: all of them; --at x,y starts there instead of `start`; --doors: also from every door, for rooms that are not joined;
     --tools: as if she had every later tool: cracked walls and locks open, deep water and pits can be crossed)
Uses the reader of tools/mapcheck.py, the boxes in data/kinds.json and her own box (10 x 7 at the feet), on a grid of 4 pixels.
Prints what cannot be reached or stands inside a wall. A plain check: no jumping, no dash, no pushing, tide low.
From the stage "lost" on she has the clapper and Cob: `clear` holds (she can fight), `hollow` walls, bushes and pots break, and Cob fetches what lies
behind a crabhole. What only the Moorline (`post`) or a later tool reaches is still listed: check those by hand."""
import re, sys
from collections import deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import mapcheck as M

BOX = M._k["boxes"]
WET = {"deep", "pit", "lava"}
# story stages: act and the flags that are up by then
S0 = "started"
S1 = S0 + " clapper_lost"
S2 = S1 + " cave_done"
S3 = S2 + " bell_hung osk_taken"
T4 = " stones_heard tune_1 tune_2 tune_3 tune_4"  # the stones of Bellfield, all played back
STAGES = {"new": (0, ""), "morning": (0, S0), "lost": (0, S1), "evening": (1, S2), "taken": (1, S3), "act3": (3, S3 + T4), "act4": (4, S3 + T4), "act5": (5, S3 + T4 + " galeworks_open"), "act7": (7, S3 + T4 + " tidefork_found"),
          "act9": (9, S3 + T4 + " tidefork_found"), "act10": (10, S3 + T4 + " tidefork_found"), "act14": (14, S3 + T4 + " tidefork_found osk_awake"), "hushed": (14, S3 + T4 + " tidefork_found osk_awake saltry_hushed"),
          "act16": (16, S3 + T4 + " tidefork_found osk_awake saltry_hushed pim_moved maud_moved"),
          "after": (20, S3 + T4 + " tidefork_found osk_awake pim_moved maud_moved")}

def holds(c, act, fl):
    def term(t):
        neg = t.startswith("!"); t = t.lstrip("!")
        m = re.fullmatch(r"act(>=|<=|>|<|=)(\d+)", t)
        if m:
            a, b = act, int(m[2]); v = {">=": a >= b, "<=": a <= b, ">": a > b, "<": a < b, "=": a == b}[m[1]]
        elif t.startswith("@"): v = not neg
        elif t in ("tide:low", "clear"): v = True
        else: v = t in fl
        return v != neg if not t.startswith("@") else True
    return not c or any(all(term(t) for t in p.split()) for p in c.split("|"))

def solid_tile(r, c, deep=0):
    if c in r.leg and deep < 4:
        under, w, g, f = ".", "", "", ""
        for e in r.leg[c]:
            under = e["o"].get("on", under)
            if e["k"] == "tile": w, g, f = e["o"].get("w", w), e["o"].get("g", g), f + e["o"].get("f", "")
        if "solid" in f or (w and w != "none"): return True
        if g: return g in WET
        return solid_tile(r, under, deep + 1) if under != c else False
    return c in "#% ~ol"

def box(e):
    d = M.KINDS.get(e["k"], {})
    if "solid" in e["o"]:
        m = re.match(r"(\d+)(?:x(\d+))?", e["o"]["solid"]); w, h = int(m[1]), int(m[2] or 0)
        return (w // 2, h) if w else None
    b = d.get("solid")
    if isinstance(b, list): return tuple(b)
    return tuple(BOX[e["a"]]) if e["k"] == "prop" and e["a"] in BOX else None

def feet(e):
    o = M.KINDS.get(e["k"], {}).get("off", [8, 13])
    return e["x"] * 16 + o[0], e["y"] * 16 + o[1]

def walk(name, stage, at=None, doors=False, tools=False):
    stage, *more = stage.split("+")   # act3+mill_pond: the stage and flags that levers have set
    act, fl = STAGES[stage][0], set(STAGES[stage][1].split()) | set(more)
    _, rooms = M.read(name)
    cells, ents, boxes, pits = {}, [], [], set()
    for r in rooms:
        for y, row in enumerate(r.rows):
            for x, c in enumerate(row):
                if c in "~o": pits.add((r.x + x, r.y + y))
                cells[r.x + x, r.y + y] = solid_tile(r, c) and not (tools and c in "~o")
                for e in r.leg.get(c, []):
                    if e["k"] != "tile": ents.append(dict(e, x=r.x + x, y=r.y + y))
        ents += r.ents
    ents = [e for e in ents if holds(e["o"].get("if", ""), act, fl)]
    for e in ents:
        if e["k"] == "swap" and holds(e["o"].get("open", ""), act, fl) and "@" not in e["o"].get("open", ""):
            w, h = map(int, e["o"].get("size", "1x1").split("x"))
            for i in range(w):
                for j in range(h): pits.discard((e["x"] + i, e["y"] + j)); cells[e["x"] + i, e["y"] + j] = solid_tile(rooms[0], e["a"])
        b = box(e)
        if e["k"] in ("hollow", "bush", "pot") and stage not in ("new", "morning"): continue
        if e["k"] in ("crackwall", "lock") and tools: continue
        if e["k"] == "murk":   # a wall, until the Vigil Lantern is won in act 16
            w, h = map(int, e["o"].get("size", "1x1").split("x"))
            if not (tools and act >= 16): boxes.append((e["x"] * 16, e["y"] * 16, (e["x"] + w) * 16, (e["y"] + h) * 16, e))
            continue
        if b and not ("open" in e["o"] and holds(e["o"]["open"], act, fl)):
            x, y = feet(e); boxes.append((x - b[0], y - b[1], x + b[0], y, e))
    def free(x, y):
        l, t, r, b = x - 5, y - 7, x + 5, y
        for cx in range(l // 16, (r - 1) // 16 + 1):
            for cy in range(t // 16, (b - 1) // 16 + 1):
                if cells.get((cx, cy), True): return False
        return not any(l < q[2] and r > q[0] and t < q[3] and b > q[1] for q in boxes)
    if at: sx, sy = at[0] * 16 + 8, at[1] * 16 + 13
    else:
        st = [e for e in ents if e["k"] == "start"] or [e for e in ents if e["k"] == "door"]
        sx, sy = feet(st[0]) if st[0]["k"] == "start" else (st[0]["x"] * 16 + 8, st[0]["y"] * 16 + 13)
    first = [(sx, sy)] + ([(e["x"] * 16 + 8, e["y"] * 16 + 13) for e in ents if e["k"] == "door"] if doors else [])
    seen, q = set(first), deque(first)
    out = [] if free(sx, sy) else [f"start {sx // 16},{sy // 16} is blocked"]
    while q:
        x, y = q.popleft()
        for n in ((x + 4, y), (x - 4, y), (x, y + 4), (x, y - 4)):
            if n not in seen and free(*n): seen.add(n); q.append(n)
    def near(e): x, y = feet(e); return any(abs(x - a) <= 20 and abs(y - c) <= 20 for a, c in seen)
    holes = [e for e in ents if e["k"] == "crabhole"]
    if stage not in ("new", "morning") and any(near(e) for e in holes):   # Cob comes out of the hole named to=
        cob = set()
        for e in holes:
            if near(e) or not any(near(h) and h["o"].get("to") == e["o"].get("id") for h in holes): continue
            hx, hy = feet(e)
            q = deque(n for n in ((hx // 4 * 4 + i, hy // 4 * 4 + 1 + j) for i in range(-24, 25, 4) for j in range(-24, 25, 4)) if free(*n))
            cob |= set(q)
            while q:
                x, y = q.popleft()
                for n in ((x + 4, y), (x - 4, y), (x, y + 4), (x, y - 4)):
                    if n not in cob and free(*n): cob.add(n); q.append(n)
    else: cob = set()
    seen |= cob
    for e in ents:
        x, y = feet(e); b = box(e); where = f'{e["at"]}: {e["k"]} {e["a"]} at {e["x"]},{e["y"]}'
        if e["k"] in ("prop", "start", "light", "swap", "tune"): continue
        if b: ok = any(x - b[0] - 11 < sx < x + b[0] + 11 and y - b[1] - 6 < sy < y + 13 for sx, sy in seen)
        elif e["k"] in ("zone", "door"): ok = any(e["x"] * 16 - 4 <= sx <= e["x"] * 16 + 20 and e["y"] * 16 - 4 <= sy <= e["y"] * 16 + 20 for sx, sy in seen)
        else: ok = any(abs(x - sx) <= 8 and abs(y - sy) <= 8 for sx, sy in seen)
        if not ok and e["k"] != "murk": out.append(where + ": out of reach")
        elif e["k"] == "chest" and ((e["x"], e["y"] + 1) in pits or not any(abs(x - sx) <= 8 and 0 < sy - y <= 14 for sx, sy in seen)):
            out.append(where + ": no room to stand below it (chests open only from below)")
    return out, len(seen)

if __name__ == "__main__":
    a = sys.argv[1:]; at = None; doors = "--doors" in a; tools = "--tools" in a; a = [x for x in a if x not in ("--doors", "--tools")]
    if "--at" in a: i = a.index("--at"); at = M.v2(a[i + 1]); del a[i:i + 2]
    bad = {}
    for s in a[1:] or STAGES:
        o, n = walk(a[0], s, at, doors, tools)
        print(f"{s}: {n} places reached, {len(o)} out of reach")
        for l in o: bad.setdefault(l, []).append(s)
    for l, s in bad.items(): print(f"{l}  [{' '.join(s)}]")
    sys.exit(bool(bad))
