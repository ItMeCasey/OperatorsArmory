"""Fails when parts would not slot together: a gap at a socket, unrelated parts running into each other, or a part too big for one model.

  python scripts/guns/check.py
"""
import itertools
import sys

import numpy as np

from draw import quads, turn
from parts import PARTS, assemble, iw4, m9c, zk47

GAP, CLIP = .35, .15


def distance(p, x):
    """From a point to a box, its own rotation included."""
    m, at = turn(x)
    q = m.T @ (np.array(p, float) - at) + at
    return float(np.linalg.norm(np.maximum(np.maximum(np.array(x["a"]) - q, q - np.array(x["b"])), 0)))


def aabb(x):
    p = np.array([c for o, u, v, _, _ in quads(x) for c in (o, o + u, o + v, o + u + v)])
    return p.min(0), p.max(0)


LOCAL = {n: [aabb(x) for x in p["boxes"]] for n, p in PARTS.items()}
_seen = {}


def reach(name):
    """How far a part's origin is from its own metal. A hollow part goes around its neighbor, so only its rear face counts."""
    p = PARTS[name]
    return min(max(0, -x["b"][2]) if p.get("hollow") else distance((0, 0, 0), x) for x in p["boxes"])


def clash(a, c, d):
    key = (a, c, tuple(np.round(d, 4)))
    if key not in _seen:
        _seen[key] = any((np.minimum(x[1], y[1] + d) - np.maximum(x[0], y[0] + d)).min() > CLIP for x in LOCAL[a] for y in LOCAL[c])
    return _seen[key]


def clipping(t):
    rows, hit = assemble(t), set()
    for r, q in itertools.combinations(rows, 2):
        if q[3] == r[0] or r[3] == q[0] or q[1] in PARTS[r[0]].get("encloses", ()) or r[1] in PARTS[q[0]].get("encloses", ()):
            continue
        if clash(r[0], q[0], np.array(q[2], float) - np.array(r[2], float)):
            hit.add((r[0], q[0]))
    return hit


def sockets():
    """Every legal socket and part pair. Both sides must reach the socket point."""
    bad, pairs = [], 0
    for pn, p in PARTS.items():
        for name, (at, kind) in p["sockets"].items():
            dp = min(distance(at, x) for x in p["boxes"])
            for cn, c in PARTS.items():
                if kind in c["fits"]:
                    pairs += 1
                    if dp > GAP or reach(cn) > GAP:
                        bad.append(f"{pn}.{name} -> {cn}: gap parent {dp:.2f}, part {reach(cn):.2f}")
    return pairs, bad


def builds():
    """Every combination of parts, for all three guns."""
    muzzles, under = ("iw4_brake", "zk47_brake", "suppressor"), (None, "foregrip", "weapon_light")
    optics = (None, "holo_sight", "scope", "micro_dot")
    out = [iw4(*c) for c in itertools.product(("short", "long"), ("slotted", "quad"), ("adjustable", "fixed"), (None, *muzzles), optics, (None, "laser"), under) if c[4] or not c[5]]
    for hg, stock, muzzle, u in itertools.product(("wood", "rail"), ("wood", "folding"), (None, *muzzles), under):
        out.append(zk47(hg, "zk47_cover", stock, muzzle, None, u))
        out += [zk47(hg, "zk47_cover_rail", stock, muzzle, o, u) for o in optics]
    return out + [m9c(*c) for c in itertools.product((None, "micro_dot"), (None, *muzzles), (None, "pistol_light"))]


if __name__ == "__main__":
    pairs, bad = sockets()
    every = builds()
    for n in PARTS:
        lo, hi = np.min([q[0] for q in LOCAL[n]], 0), np.max([q[1] for q in LOCAL[n]], 0)
        if (hi - lo).max() > 47:
            bad.append(f"{n}: too big for one model (48 units)")
    hits = {}
    for t in every:
        for h in clipping(t):
            hits[h] = hits.get(h, 0) + 1
    bad += [f"{a} runs into {c} in {k} builds" for (a, c), k in hits.items()]
    print(f"{len(PARTS)} parts, {pairs} socket pairs, {len(every)} builds, {len(bad)} problems")
    print("\n".join(bad))
    sys.exit(bool(bad))
