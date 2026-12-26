"""Fails when parts would not slot together: a gap at a socket, unrelated parts running into each other, or a part too big for one model.

  python scripts/guns/check.py [gun ...]
"""
import functools
import itertools
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import addon_content
from armor import ARMORS
from draw import quads, turn
from parts import CHOICES, PARTS, SAMPLES, assemble, fits, iw4, m9c, places, socket, spin, turned, zk47

GAP, CLIP = .35, .16  # clamps sit .15 deep in their rail
ROLLS = (0, 90, 180, 270)


def distance(p, x):
    """From a point to a box, its own rotation included."""
    m, at = turn(x)
    q = m.T @ (np.array(p, float) - at) + at
    return float(np.linalg.norm(np.maximum(np.maximum(np.array(x["a"]) - q, q - np.array(x["b"])), 0)))


def aabb(x):
    p = np.array([c for o, u, v, _, _ in quads(x) for c in (o, o + u, o + v, o + u + v)])
    return p.min(0), p.max(0)


LOCAL = {n: [aabb(x) for x in p["boxes"]] for n, p in PARTS.items()}
_seen, _turned = {}, {}


def solid(name, roll):
    """The part's boxes when it is turned around the barrel axis."""
    if (name, roll) not in _turned:
        ends = [[np.array(turned(p, roll)) for p in x] for x in LOCAL[name]]
        _turned[name, roll] = [(np.minimum(*e), np.maximum(*e)) for e in ends]
    return _turned[name, roll]


def reach(name):
    """How far a part's origin is from its own metal. A hollow part goes around its neighbor, so only its rear face counts."""
    p = PARTS[name]
    return min(max(0, -x["b"][2]) if p.get("hollow") else distance((0, 0, 0), x) for x in p["boxes"])


def clash(a, ar, c, cr, d):
    """Whether two parts, turned by ar and cr, run into each other when c is moved by d."""
    key = (a, ar, c, cr, tuple(np.round(d, 4)))
    if key not in _seen:
        (al, ah), (cl, ch) = ((np.array([q[0] for q in s]), np.array([q[1] for q in s])) for s in (solid(a, ar), solid(c, cr)))
        _seen[key] = bool(((np.minimum(ah[:, None], ch[None] + d) - np.maximum(al[:, None], cl[None] + d)).min(-1) > CLIP).any())
    return _seen[key]


def clipping(t, added=None):
    """Which parts of a gun run into each other. added: only look at this last part, when the rest is known to be clear."""
    rows, hit = assemble(t), set()
    for r, q in itertools.combinations(rows, 2) if added is None else ((r, added) for r in rows):
        if q[3] == r[0] or r[3] == q[0] or q[1] in PARTS[r[0]].get("encloses", ()) or r[1] in PARTS[q[0]].get("encloses", ()):
            continue
        if clash(r[0], r[5], q[0], q[5], np.array(q[2], float) - np.array(r[2], float)):
            hit.add((r[0], q[0]))
    return hit


def sockets():
    """Every legal socket or rail position and part pair. Both sides must reach the socket point."""
    bad, pairs = [], 0
    for pn in PARTS:
        for key in places(pn):
            at = socket(pn, key)[0]
            dp = min(distance(at, x) for x in PARTS[pn]["boxes"])
            for cn in PARTS:
                if any(fits(pn, key, cn, roll) for roll in ROLLS):
                    pairs += 1
                    if dp > GAP or reach(cn) > GAP:
                        bad.append(f"{pn}.{key} -> {cn}: gap parent {dp:.2f}, part {reach(cn):.2f}")
    return pairs, bad


def spots(t, roll=0, path=()):
    """Every socket and rail position on a gun: (path, parent, how far the parent is turned, what is there)."""
    for key in places(t[0]):
        on = t[1].get(key)
        yield (*path, key), t[0], roll, on
        if on:
            yield from spots(on, (roll + spin(t[0], key, on[0])) % 360, (*path, key))


def put(t, path, sub):
    return t[0], {**t[1], path[0]: sub if len(path) == 1 else put(t[1][path[0]], path[1:], sub)}


def exists(t):
    """Whether every part of a build is there. The mod's files are written without the parts that have no stats yet."""
    return t[0] in PARTS and all(exists(v) for v in t[1].values())


def bare(gun):
    """The guns that extra parts are tried on: every rail there is, with nothing on it."""
    make, choices = CHOICES[gun]
    out = [strip(make(**{k: v[min(i, len(v) - 1)] for k, v in choices.items()})) for i in range(max(map(len, choices.values()), default=1))]
    return [t for i, t in enumerate(out) if t not in out[:i]]


@functools.cache
def moved(gun):
    """The sample guns with one more part on them: every part at every rail position where it fits and is clear."""
    out, used = [], set()
    bases = [t for t in map(strip, bare(gun)) if exists(t)]
    for base in list(bases):
        for side in dict.fromkeys(path[:-1] + (path[-1].split("@")[0],) for path, *_ in spots(base) if path[-1].startswith("mount_")):
            at = {path[-1]: parent for path, parent, *_ in spots(base) if path[:-1] == side[:-1] and path[-1].startswith(side[-1] + "@")}
            for size in ("short", "long"):  # a rail section in the middle of where it fits
                keys = [k for k, parent in at.items() if fits(parent, k, f"rail_section_{size}")]
                bases += [put(base, (*side[:-1], keys[(len(keys) - 1) // 2]), (f"rail_section_{size}", {}))] if keys else []
    for base in bases:
        assert not clipping(base), (base, clipping(base))
        where = {r[0]: r[2] for r in assemble(base)}  # a bare gun has each part once
        for path, parent, roll, on in list(spots(base)):
            if "@" not in path[-1] or on:
                continue
            for child in PARTS:
                if fits(parent, path[-1], child, roll):
                    t = put(base, path, (child, {}))
                    point, kind, _ = socket(parent, path[-1])
                    row = (child, kind, tuple(p + q for p, q in zip(where[parent], turned(point, roll))), parent, path[-1], (roll + spin(parent, path[-1], child)) % 360)
                    if not clipping(base, row):
                        out.append(t); used.add((parent, path[-1].split("@")[0], child))
    return out, used


def legal(t):
    """Every part that can be added at an empty rail position of this gun. The mod's own rules are tested against this list."""
    return sorted("/".join(path) + " " + c for path, parent, roll, on in spots(t) if "@" in path[-1] and not on for c in PARTS
                  if fits(parent, path[-1], c, roll) and not clipping(put(t, path, (c, {}))))


def strip(t):
    return t[0], {k: strip(v) for k, v in t[1].items() if "@" not in k}


def combined(make, choices):
    """Every combination when there are few. Otherwise every two choices together: parts only ever meet in pairs."""
    if np.prod([len(v) for v in choices.values()]) <= 400:
        return [make(**dict(zip(choices, c))) for c in itertools.product(*choices.values())]
    out = []
    for i, j in itertools.combinations(choices, 2):
        for a, c in itertools.product(choices[i], choices[j]):
            t = make(**{**{k: v[0] for k, v in choices.items()}, i: a, j: c})
            if t not in out:
                out.append(t)
    return out


def builds(gun, extra=True):
    """Combinations of parts for one gun. The first three guns also have every combination of their first parts."""
    muzzles, under = ("iw4_brake", "zk47_brake", "suppressor"), (None, "foregrip", "weapon_light")
    optics = (None, "holo_sight", "scope", "micro_dot")
    out = []
    if gun == "iw4":
        out = [iw4(*c) for c in itertools.product(("short", "long"), ("slotted", "quad"), ("adjustable", "fixed"), (None, *muzzles), optics, (None, "laser"), under) if (c[4] or not c[5])]
    elif gun == "zk47":
        for hg, stock, muzzle, u in itertools.product(("wood", "rail"), ("wood", "folding"), (None, *muzzles), under):
            out.append(zk47(hg, "zk47_cover", stock, muzzle, None, u))
            out += [zk47(hg, "zk47_cover_rail", stock, muzzle, o, u) for o in optics]
    elif gun == "m9c":
        out = [m9c(*c) for c in itertools.product((None, "micro_dot"), (None, *muzzles), (None, "pistol_light"))]
    out += combined(*CHOICES[gun])
    out += [t for t in SAMPLES.values() if PARTS.get(t[0], {}).get("gun") == gun] + [t for t in ARMORS.values() if t[0] == gun]
    return [t for t in out if exists(t)] + (moved(gun)[0] if extra else [])


def guns():
    """Every gun, and every piece of armor by the name of its root."""
    return [p.get("gun", n) for n, p in PARTS.items() if ("gun" in p or "worn" in p and "clothes" not in p) and (not addon_content.NEW or n in addon_content.NEW)]


def test(gun):
    """How many builds a gun has, which parts run into each other, and which part was seen on which rail."""
    hits, every = {}, builds(gun, False)
    for t in every:
        for h in clipping(t):
            hits[h] = hits.get(h, 0) + 1
    out, used = moved(gun)
    return len(every) + len(out), hits, used


if __name__ == "__main__":
    pairs, bad = sockets()
    for n in PARTS:
        lo, hi = np.min([q[0] for q in LOCAL[n]], 0), np.max([q[1] for q in LOCAL[n]], 0)
        if (hi - lo).max() > 47:
            bad.append(f"{n}: too big for one model (48 units)")
    only = sys.argv[1:] or guns()
    with ProcessPoolExecutor(min(6, len(only))) as ex:
        done = list(ex.map(test, only))
    used, hits = set().union(*(d[2] for d in done)), {}
    if not sys.argv[1:]:
        for pn, p in PARTS.items():  # every part that a rail takes must have at least one free position on it
            for k, r in p["rails"].items():
                for c in PARTS:
                    if any(fits(pn, f"{k}@{i}", c, roll) for i in range(r["count"]) for roll in ROLLS) and (pn, k, c) not in used:
                        bad.append(f"{c} has no free position on {pn}.{k}")
    for gun, (_, found, _) in zip(only, done):
        bad += [f"{gun}: {a} runs into {c} in {k} builds" for (a, c), k in found.items()]
    print(f"{sum(p['slot'] != 'item' for p in PARTS.values())} parts, {pairs} socket pairs, {sum(d[0] for d in done)} builds, {len(bad)} problems")
    print("\n".join(bad))
    sys.exit(bool(bad))
