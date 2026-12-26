#!/usr/bin/env python3
"""Checks the maps in data/maps against data/kinds.json, the texts, the items and the sheets, without Godot.
Run: python tools/mapcheck.py [map ...]     (no names: every map; a map read as @part of another is checked with it too)
Prints one line per problem, `file:line: what`; exit 1 if there is one."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAPS = ROOT / "data/maps"
def load(p):
    p = ROOT / p
    return json.loads(p.read_text(encoding="utf8")) if p.exists() else {}

_k = load("data/kinds.json")
COMMON, KINDS = _k["common"], _k["kinds"]
SHEETS, TALK, SCENES = load("art/sprites.json"), load("data/text/talk.json"), load("data/text/scenes.json")
ITEMS, BOSSES = load("data/text/items.json"), load("data/text/bosses.json")
GD = (ROOT / "src/maps.gd").read_text(encoding="utf8")
THEMES = set(re.findall(r'^\t"(\w+)": \[', GD, re.M))
FLAGS = {"tide", "float", "nofoe", "solid"}
PLAIN = set(".,:;=|c_ingdFWw*~-tfol^>v<# %")
MAPKEYS = {"unit", "theme", "music", "weather", "dark", "title", "amb", "scroll", "grey", "rain"}
ROOMKEYS = {"at", "size", "cells", "off", "theme", "music", "weather", "dark", "title", "amb", "floor", "grey", "rain"}
WALLS = set("#% ")

_t = load("art/tiles.json")
TILES = {"g": _t["ground"], "w": _t["wall"], "d": _t["deco"]}
SAMPLES = {"test", "pairs", "themes"}      # tile samples, not places: rooms side by side need not match, no `start` needed

LAMPS = {}                                 # number of a dead lamp: where it stands; each only once in the game
out = []
def bad(where, what):
    s = f"{where}: {what}"
    if s not in out: out.append(s)

def opts(s):
    o, words = {}, []
    for tok in re.findall(r'(?:[^\s"]|"[^"]*")+', s):
        raw = tok; tok = tok.replace('"', "")
        i = tok.find("=")
        if i > 0 and not raw.startswith('"'): o[tok[:i]] = tok[i + 1:]
        else: words.append(tok)
    return words, o

def v2(s):
    m = re.fullmatch(r"(-?\d+)[x,](-?\d+)", s or "")
    return (int(m[1]), int(m[2])) if m else None

class Room: pass

def read(name, top=None, seen=()):
    """-> (map options, rooms); parts are read in"""
    f = MAPS / f"{name}.txt"
    if not f.exists():
        bad(name, "no such map file"); return {}, []
    if name in seen:
        bad(name, "is a @part of itself"); return {}, []
    lines = f.read_text(encoding="utf8").replace("\r", "").split("\n")
    o, rooms, cur, i, unit = {}, [], None, 0, (20, 12)
    if top and top.get("unit"): unit = v2(top["unit"]) or unit
    while i < len(lines):
        ln = lines[i]; at = f"{name}.txt:{i + 1}"; i += 1
        if ln.startswith("@map"):
            w, o = opts(ln[4:])
            if w[:1] != [name]: bad(at, f"@map must be named {name}")
            for k in list(o) + w[1:]:
                if k not in MAPKEYS: bad(at, f"unknown map option '{k}'")
            if "unit" in o:
                if v2(o["unit"]): unit = v2(o["unit"])
                else: bad(at, "unit= must be WxH")
            for k in ("grey", "rain"):
                if k in o: cond(at, o[k])
            if "theme" in o and o["theme"] not in THEMES: bad(at, f"unknown theme '{o['theme']}'")
        elif ln.startswith("@part"):
            rooms += read(ln[5:].strip(), top or o, seen + (name,))[1]
        elif ln.startswith("@room"):
            w, ro = opts(ln[5:])
            r = Room(); rooms.append(r); cur = r
            r.name, r.at, r.o, r.leg, r.ents, r.file = (w or ["?"])[0], at, ro, {}, [], name
            for k in ro:
                if k not in ROOMKEYS: bad(at, f"unknown room option '{k}'")
            for k in ("grey", "rain"):
                if k in ro: cond(at, ro[k])
            if ro.get("theme", "town") not in THEMES: bad(at, f"unknown theme '{ro['theme']}'")
            s = v2(ro.get("size", "1x1")) or (1, 1)
            r.w, r.h = v2(ro["cells"]) or (1, 1) if "cells" in ro else (s[0] * unit[0], s[1] * unit[1])
            p = v2(ro.get("at", "0,0")) or (0, 0)
            r.x, r.y = v2(ro["off"]) or (0, 0) if "off" in ro else (p[0] * unit[0], p[1] * unit[1])
            r.rows = lines[i:i + r.h]; r.line = i
            for n, row in enumerate(r.rows):
                if re.match(r"@(map|room|part)\b", row):
                    bad(at, f"room {r.name} has {n} rows, must have {r.h}"); r.rows = r.rows[:n]; break
                if len(row) != r.w: bad(f"{name}.txt:{i + n + 1}", f"row is {len(row)} wide, must be {r.w}")
            i += len(r.rows)
        elif ln.startswith("+ "):
            m = re.match(r"\+ (-?\d+),(-?\d+) (.+)", ln)
            if not m or cur is None: bad(at, "must be `+ x,y kind arg key=val`, below a room"); continue
            x, y = int(m[1]), int(m[2])
            if not (0 <= x < cur.w and 0 <= y < cur.h): bad(at, f"{x},{y} is outside room {cur.name}")
            cur.ents.append(entity(m[3], at, x + cur.x, y + cur.y))
        elif len(ln) > 2 and ln[1] == ":":
            if cur is None: bad(at, "legend line before any room"); continue
            if ln[0] in cur.leg: bad(at, f"'{ln[0]}' is explained twice")
            cur.leg[ln[0]] = [entity(p, at, 0, 0) for p in ln[2:].strip().split(" & ")]
        elif ln.strip() and not ln.startswith("//"):
            bad(at, f"line not understood: {ln[:40]}")
    return o, rooms

def entity(s, at, x, y):
    w, o = opts(s)
    return {"k": w[0] if w else "", "a": w[1] if len(w) > 1 else "", "more": w[2:], "o": o, "at": at, "x": x, "y": y}

def cond(at, c):
    for t in c.replace("|", " ").split():
        t = t.lstrip("!")
        if not re.fullmatch(r"@?[a-z][a-z0-9_]*(:[a-z0-9_]+)?((>=|<=|>|<|=)\d+)?", t): bad(at, f"condition term '{t}' not understood")
        elif t.startswith("item:") and ITEMS and t[5:] not in ITEMS: bad(at, f"no item '{t[5:]}' in items.json")
        elif ":" in t and t.split(":")[0] not in ("item", "gear", "ribbon", "keep", "given", "tide"): bad(at, f"condition term '{t}' not understood")

def value(typ, v, at, what, marks):
    """is v a right value of this type (see `common` and `keys` in kinds.json)?"""
    if typ.endswith("?"):
        if v == "": return
        typ = typ[:-1]
    def need(ok, say):
        if not ok: bad(at, f"{what}: {say}")
    if typ == "" : need(v == "", f"takes no '{v}'")
    elif typ == "name": need(re.fullmatch(r"[a-z][a-z0-9_]*", v), f"'{v}' is not a name (a-z 0-9 _)")
    elif typ == "cond": cond(at, v)
    elif typ in ("look", "sheet"):
        s = v.split(":")
        if v == "none": return
        need(s[0] in SHEETS, f"no sheet '{s[0]}' in art/sprites.json")
        if len(s) > 1 and s[0] in SHEETS: need(s[1] in SHEETS[s[0]]["a"], f"sheet {s[0]} has no '{s[1]}'")
    elif typ == "cells": need(v2(v), "must be WxH in cells")
    elif typ == "pixels": need(v == "0" or v2(v), "must be WxH in pixels, or 0")
    elif typ == "shift": need(re.fullmatch(r"-?\d{1,2},-?\d{1,2}", v), "must be DX,DY in pixels, each -99 to 99")
    elif typ == "flag": need(v in ("0", "1"), "must be 1")
    elif typ == "int": need(re.fullmatch(r"\d+", v), "must be a number")
    elif typ == "char": need(len(v) == 1, "must be one character")
    elif typ == "signal": need(re.fullmatch(r"@?[a-z][a-z0-9_]*", v), f"'{v}' is not a signal name")
    elif typ == "lamp":
        need(re.fullmatch(r"[1-9]|1[0-2]", v), f"'{v}' is not a lamp, 1 to 12")
        need(f"lamp_{v}" in TALK, f"no 'lamp_{v}' in talk.json")
        if "dev_" not in str(at): need(LAMPS.setdefault(v, at) == at, f"lamp {v} stands at {LAMPS[v]} already")
    elif typ == "talk": need(v in TALK, f"no '{v}' in talk.json")
    elif typ == "scene": need(v in SCENES, f"no scene '{v}' in scenes.json")
    elif typ == "boss": need(v in BOSSES, f"no boss '{v}' in bosses.json")
    elif typ == "item":
        n = v.split(":")
        if n[0] in ("brass", "bag"): need(len(n) > 1, f"{n[0]}: needs more, for example brass:20")
        elif len(n) == 1: need(n[0] in ("key", "bosskey", "map", "compass", "shard", "chime", "heart", "none") or n[0] in ITEMS, f"unknown item '{v}'")
        else: need(n[0] in ("item", "gear", "ribbon", "keep", "given") and (n[0] != "item" or n[1] in ITEMS), f"unknown item '{v}'")
    elif typ == "mapmark":
        need("/" in v, "must be MAP/MARK")
        if "/" in v:
            mp, mk = v.split("/", 1)
            if mp not in marks: marks[mp] = names(mp)
            if marks[mp] is None: need(False, f"no map '{mp}'")
            else: need(mk in marks[mp], f"map {mp} has no mark or id '{mk}'")
    elif "|" in typ: need(v in typ.split("|"), f"must be one of {typ}")

def all_ents(rooms):
    for r in rooms:
        yield from ((r, e) for e in r.ents)
        for n, row in enumerate(r.rows):
            for x, c in enumerate(row):
                for e in r.leg.get(c, []):
                    if e["k"] != "tile": yield r, dict(e, x=r.x + x, y=r.y + n, at=f"{r.file}.txt:{r.line + n + 1}")

def names(mp):
    if not (MAPS / f"{mp}.txt").exists(): return None
    keep = list(out)
    s = set()
    for _, e in all_ents(read(mp)[1]):
        if e["k"] in ("start", "mark") and e["a"]: s.add(e["a"])
        if e["k"] == "start": s.add("start")
        if "id" in e["o"]: s.add(e["o"]["id"])
    out[:] = keep
    return s

def tile(e):
    for k, v in e["o"].items():
        if k == "on": continue
        if k == "f":
            for f in v.split(","):
                if f not in FLAGS: bad(e["at"], f"unknown tile flag '{f}'")
        elif k not in ("g", "w", "d"): bad(e["at"], f"unknown tile key '{k}'")
        elif v not in ("", "none") and v not in TILES[k]: bad(e["at"], f"no {dict(g='ground', w='wall', d='deco')[k]} tile '{v}'")

def check(name, part_of_others):
    o, rooms = read(name)
    marks, seen, by, sent, asked = {}, {}, {}, {}, []
    for r in rooms:
        if r.name in by: bad(r.at, f"two rooms named {r.name}")
        by[r.name] = r
        for c, es in r.leg.items():
            if not any(c in row for row in r.rows): bad(es[0]["at"], f"'{c}' is explained but not used in room {r.name}")
            for e in es:
                if e["k"] == "tile": tile(e)
                if "on" in e["o"] and e["o"]["on"] not in PLAIN | set(r.leg): bad(e["at"], f"on={e['o']['on']}: no such tile")
        for n, row in enumerate(r.rows):
            for c in set(row) - PLAIN - set(r.leg): bad(f"{r.file}.txt:{r.line + n + 1}", f"unknown tile '{c}'")
    for i, r in enumerate(rooms):
        for q in rooms[:i]:
            if r.x < q.x + q.w and q.x < r.x + r.w and r.y < q.y + q.h and q.y < r.y + r.h: bad(r.at, f"rooms {r.name} and {q.name} overlap")
    for r, e in all_ents(rooms):
        at, k = e["at"], e["k"]
        if k not in KINDS: bad(at, f"unknown kind '{k}'"); continue
        d = KINDS[k]
        value(d["arg"], e["a"], at, k, marks)
        if e["more"]: bad(at, f"{k}: too many words: {' '.join(e['more'])} (texts with spaces go in quotes)")
        for key, v in e["o"].items():
            typ = d["keys"].get(key, COMMON.get(key))
            if typ is None: bad(at, f"{k} knows no key '{key}'"); continue
            value(typ, v, at, f"{k} {key}=", marks)
            if typ == "cond": asked += [(at, r.name, t) for t in re.findall(r"@\w+", v)]
            if typ == "signal" and v.startswith("@"): sent.setdefault(r.name, set()).add(v)
        nm = [e["o"]["id"]] if "id" in e["o"] else []
        if k in ("start", "mark") and e["a"]: nm.append(e["a"])
        for x in nm:
            if x in seen: bad(at, f"'{x}' is already the name of something at {seen[x]}")
            seen[x] = at
    for at, rn, t in asked:
        if t not in sent.get(rn, set()): bad(at, f"nothing in room {rn} sends {t}")
    if rooms and name not in SAMPLES and name not in part_of_others and not any(e["k"] == "start" for _, e in all_ents(rooms)): bad(name + ".txt", "has no `start`")
    if name in SAMPLES: return len(rooms), sum(1 for _ in all_ents(rooms))
    # where rooms touch, both sides must be open or both shut
    cell = {}
    for r in rooms:
        for n, row in enumerate(r.rows):
            for x, c in enumerate(row): cell[r.x + x, r.y + n] = (r, c)
    def shut(r, c, deep=0):
        if c in r.leg and deep < 4:
            w = [e["o"]["w"] for e in r.leg[c] if e["k"] == "tile" and "w" in e["o"]]
            if w: return w[-1] not in ("", "none")
            on = [e["o"]["on"] for e in r.leg[c] if "on" in e["o"]]
            return shut(r, on[-1], deep + 1) if on and on[-1] != c else False
        return c in WALLS
    for r in rooms:
        for sx, sy, dx, dy, n in ((r.x + r.w - 1, r.y, 1, 0, r.h), (r.x, r.y + r.h - 1, 0, 1, r.w)):
            run = {}
            for j in range(n):
                a = cell.get((sx + dy * j, sy + dx * j)); b = cell.get((sx + dy * j + dx, sy + dx * j + dy))
                if a and b and a[0] is r and b[0] is not r and shut(*a) != shut(*b): run.setdefault(b[0].name, []).append(j)
            for q, js in run.items():
                bad(r.at, f"{r.name} and {q} do not match along the {'right' if dx else 'lower'} edge at {'row' if dx else 'column'} {', '.join(map(str, js[:8]))}{' ...' if len(js) > 8 else ''}")
    return len(rooms), sum(1 for _ in all_ents(rooms))

def main():
    parts = {}
    for f in MAPS.glob("*.txt"):
        for p in re.findall(r"^@part\s+(\S+)", f.read_text(encoding="utf8"), re.M): parts.setdefault(p, f.stem)
    for n in sys.argv[1:] or sorted(f.stem for f in MAPS.glob("*.txt")):
        rooms, ents = check(n, parts)
        print(f"{n}: {rooms} rooms, {ents} things")
    print("\n".join(out[:60]))
    if len(out) > 60: print(f"... and {len(out) - 60} more")
    print(f"{len(out)} problems")
    return 1 if out else 0

if __name__ == "__main__": sys.exit(main())
