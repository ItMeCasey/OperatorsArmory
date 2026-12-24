"""Fails when parts would not slot together: a gap at a socket, unrelated parts running into each other, or a part too big for one model.

  python scripts/guns/check.py
"""
import itertools
import sys

import numpy as np

from draw import quads, turn
from parts import PARTS, SAMPLES, assemble, fits, iw4, m9c, places, socket, spin, turned, zk47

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


def clipping(t):
    rows, hit = assemble(t), set()
    for r, q in itertools.combinations(rows, 2):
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


def moved():
    """The sample guns with one more part on them: every part at every rail position where it fits and is clear."""
    out, used = [], set()
    bare = [iw4("short", "slotted", "adjustable", None, None, None), iw4("long", "quad", "fixed", None, None, None), zk47("wood", "zk47_cover"), zk47("rail", "zk47_cover_rail", "folding"), m9c()]
    bare = [strip(t) for t in bare]
    for base in bare:
        for side in ("mount_left@2", "mount_right@2", "mount_bottom@2"):
            if (("upper", "handguard", side)) in [s[0] for s in spots(base)]:
                bare = bare + [put(base, ("upper", "handguard", side), (f"rail_section_{size}", {})) for size in ("short", "long")]
    for base in bare:
        for path, parent, roll, on in list(spots(base)):
            if "@" not in path[-1] or on:
                continue
            for child in PARTS:
                if fits(parent, path[-1], child, roll):
                    t = put(base, path, (child, {}))
                    if not clipping(t):
                        out.append(t); used.add((parent, path[-1].split("@")[0], child))
    return out, used


def legal(t):
    """Every part that can be added at an empty rail position of this gun. The mod's own rules are tested against this list."""
    return sorted("/".join(path) + " " + c for path, parent, roll, on in spots(t) if "@" in path[-1] and not on for c in PARTS
                  if fits(parent, path[-1], c, roll) and not clipping(put(t, path, (c, {}))))


def strip(t):
    return t[0], {k: strip(v) for k, v in t[1].items() if "@" not in k}


def builds():
    """Every combination of parts, for all three guns."""
    muzzles, under = ("iw4_brake", "zk47_brake", "suppressor"), (None, "foregrip", "weapon_light")
    optics = (None, "holo_sight", "scope", "micro_dot")
    out = [iw4(*c) for c in itertools.product(("short", "long"), ("slotted", "quad"), ("adjustable", "fixed"), (None, *muzzles), optics, (None, "laser"), under) if (c[4] or not c[5])]
    for hg, stock, muzzle, u in itertools.product(("wood", "rail"), ("wood", "folding"), (None, *muzzles), under):
        out.append(zk47(hg, "zk47_cover", stock, muzzle, None, u))
        out += [zk47(hg, "zk47_cover_rail", stock, muzzle, o, u) for o in optics]
    return out + [m9c(*c) for c in itertools.product((None, "micro_dot"), (None, *muzzles), (None, "pistol_light"))] + [SAMPLES["iw4_rails"]] + moved()[0]


if __name__ == "__main__":
    pairs, bad = sockets()
    every = builds()
    for n in PARTS:
        lo, hi = np.min([q[0] for q in LOCAL[n]], 0), np.max([q[1] for q in LOCAL[n]], 0)
        if (hi - lo).max() > 47:
            bad.append(f"{n}: too big for one model (48 units)")
    used = moved()[1]
    for pn, p in PARTS.items():  # every part that a rail takes must have at least one free position on it
        for k, r in p["rails"].items():
            for c in PARTS:
                if any(fits(pn, f"{k}@{i}", c, roll) for i in range(r["count"]) for roll in ROLLS) and (pn, k, c) not in used:
                    bad.append(f"{c} has no free position on {pn}.{k}")
    hits = {}
    for t in every:
        for h in clipping(t):
            hits[h] = hits.get(h, 0) + 1
    bad += [f"{a} runs into {c} in {k} builds" for (a, c), k in hits.items()]
    print(f"{sum(p['slot'] != 'item' for p in PARTS.values())} parts, {pairs} socket pairs, {len(every)} builds, {len(bad)} problems")
    print("\n".join(bad))
    sys.exit(bool(bad))
