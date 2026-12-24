"""Writes everything the mod needs from parts.py: 3D models, icon sheets, item definitions, part data and names.

  python scripts/guns/make_assets.py           # writes
  python scripts/guns/make_assets.py --check   # fails when the files in the mod are not what the script would write
"""
import io
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

import icons
from draw import CORNERS, FACES, GLOWS, bounds, grown, paint, size
from parts import PARTS, SAMPLES, tree

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "version-26.3/src/main/resources/assets/oa"
DATA = ROOT / "common/src/main/resources/data/oa/gun_part"
OUT = {}


def oa(name):
    return f"oa:{name}"


def put(path, value):
    small = "models" in path.parts or "items" in path.parts
    OUT[path] = (json.dumps(value, separators=(",", ":") if small else None, indent=None if small else 2, ensure_ascii=False) + "\n").encode()


def picture(path, array):
    f = io.BytesIO()
    Image.fromarray(array).save(f, "PNG", optimize=True)
    OUT[path] = f.getvalue()


def pack(sizes):
    """Shelf packing into a square power of two. sizes: {key: (w, h)}. Returns the side and {key: (x, y)}."""
    side = 32
    while True:
        spots, x, y, row = {}, 0, 0, 0
        for key in sorted(sizes, key=lambda k: (-sizes[k][1], -sizes[k][0], str(k))):
            w, h = sizes[key]
            if x + w > side:
                x, y, row = 0, y + row, 0
            spots[key] = (x, y); x += w; row = max(row, h)
        if y + row <= side and max(w for w, _ in sizes.values()) <= side:
            return side, spots
        side *= 2


def n3(v):
    return [round(float(q), 3) for q in v]


def rotation(rx, ry, rz):
    """What the game does with a display rotation: X, then Y, then Z, applied right to left."""
    def m(a, d):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
        i, j = [(1, 2), (2, 0), (0, 1)][a]
        q = np.eye(3); q[i, i], q[i, j], q[j, i], q[j, j] = c, -s, s, c
        return q
    return m(0, rx) @ m(1, ry) @ m(2, rz)


# where the hand holds each gun, in units from the root's seam
HOLD = {"iw4": (0, -4.6, 4.6), "zk47": (0, -4.2, 6.6), "m9c": (0, -3.2, 2.6)}


def display(name):
    """How the item sits in each view. The root's own values are used for the whole gun."""
    gun = PARTS[name].get("gun")

    def at(rot, scale, point, shift=(0, 0, 0)):
        t = -(rotation(*rot) @ (np.array(point, float) * scale)) + np.array(shift)
        return {"rotation": list(rot), "translation": n3(t), "scale": [scale] * 3}
    if gun:  # the third person turn undoes the inward turn of the arm in the two-handed hold
        lo, hi = bounds(SAMPLES[gun]); mid = (lo + hi) / 2; hold = HOLD[gun]; long = hi[2] - lo[2]
        third, first = {"iw4": (.42, .54), "zk47": (.42, .54), "m9c": (.5, .62)}[gun]
        views = {"thirdperson": at((6, -17, 0), third, hold, (0, -1.1, 1.2) if gun != "m9c" else (0, 0, -.4)), "firstperson": at((0, 0, 0), first, hold, (0, 1.2, -1.0)),
                 "ground": at((0, 0, 90), .26 if gun != "m9c" else .4, mid, (0, 1, 0)), "fixed": at((0, -90, 0), min(.95, 21.0 / long), mid), "gui": at((25, -50, 0), 14.0 / long, mid)}
    else:
        lo, hi = CORNERS[name].min(0), CORNERS[name].max(0); mid = (lo + hi) / 2; k = min(.8, 10 / (hi - lo).max())
        views = {"thirdperson": at((0, 0, 0), min(k, .4), mid, (0, 2, 0)), "firstperson": at((0, -20, 0), min(k, .6), mid, (0, 3, 0)), "ground": at((0, 0, 0), min(k, .4), mid, (0, 1, 0)),
                 "fixed": at((0, -90, 0), min(1.2, 16 / (hi - lo).max()), mid), "gui": at((25, -50, 0), k, mid)}
    return {("firstperson_righthand" if k == "firstperson" else "thirdperson_righthand" if k == "thirdperson" else k): v for k, v in views.items()}


def models():
    """One model per part, all painted into one texture. Returns where each part's seam is inside its model."""
    boxes = {n: grown(n) for n in PARTS}
    patches = {(x["m"], *size(x, f)): None for e in boxes.values() for x in e for f in FACES}
    side, spots = pack({k: k[1:] for k in patches})
    sheet = np.zeros((side, side, 4), np.uint8)
    for (m, w, h), (x, y) in spots.items():
        sheet[y:y + h, x:x + w] = paint(m, w, h)
    picture(ASSETS / "textures/item/part/parts.png", sheet)
    unit, seams = 16 / side, {}
    for name, e in boxes.items():
        lo, hi = CORNERS[name].min(0), CORNERS[name].max(0)
        seam = np.round(8 - (lo + hi) / 2, 2)  # a model may only reach from -16 to 32
        seams[name] = n3(seam); out = []
        for x in e:
            q = {"from": n3(np.array(x["a"]) + seam), "to": n3(np.array(x["b"]) + seam)}
            assert min(q["from"]) >= -16 and max(q["to"]) <= 32, name
            if x["rot"]:
                axis, deg, at = x["rot"]
                q["rotation"] = {"origin": n3(np.array(at, float) + seam), "axis": axis, "angle": deg}
            if x["m"] in GLOWS:
                q["light_emission"] = 15
            q["faces"] = {}
            for f in FACES:
                w, h = size(x, f); u, v = spots[x["m"], w, h]
                q["faces"][f] = {"uv": [round(k * unit, 5) for k in (u, v, u + w, v + h)], "texture": "#parts"}
            out.append(q)
        put(ASSETS / f"models/item/part/{name}.json", {"textures": {"parts": "oa:item/part/parts", "particle": "oa:item/part/parts"}, "display": display(name), "elements": out})
    return seams


def reachable(root):
    """Every part that can end up on a gun."""
    found, todo = [], [root]
    while todo:
        n = todo.pop(0)
        if n not in found:
            found.append(n)
            todo += [c for _, kind in PARTS[n]["sockets"].values() for c in PARTS if kind in PARTS[c]["fits"]]
    return found


def sheet(job):
    """All sprites of one gun (or of the loose parts) at one size. A gun's sprites come as a fill and an outline
    behind it, so a whole gun gets one outline; a loose part is one picture. Each picture is one flat face of the sheet's model."""
    gun, px, trees = job
    if gun == "loose":
        fits = {n: icons.fit([tree(n)], px) for n in PARTS}
    else:
        sc, root = icons.fit(trees, px)
        fits = {n: (sc, root) for n in reachable(trees[0][0])}
    made = {}
    for n, (sc, _) in fits.items():
        s, o = icons.sprite(n, sc)
        fill = np.pad(s, ((1, 1), (1, 1), (0, 0))); line = np.zeros_like(fill); line[icons.dilate(fill[..., 3] > 0)] = icons.OUTLINE
        if gun == "loose":
            made[n, 0] = np.where(fill[..., 3:] > 0, fill, line), o
        else:
            made[n, 0], made[n, 1] = (fill, o), (line, o)
    side, spots = pack({k: (v[0].shape[1], v[0].shape[0]) for k, v in made.items()})
    image, unit, elements = np.zeros((side, side, 4), np.uint8), 16 / side, []
    faces = {}
    for n in fits:
        for layer in (0, 1):
            if (n, layer) not in made:
                continue
            faces.setdefault(oa(n), []).append(len(elements))
            a, o = made[n, layer]; h, w = a.shape[:2]; x, y = spots[n, layer]
            image[y:y + h, x:x + w] = a
            left, top, k = 8 - (o[0] + 1) * 16 / px, 8 + (o[1] + 1) * 16 / px, 16 / px
            z = 8 + (.05 * (1 + icons.order(n)) if layer == 0 else 0)
            elements.append({"from": [left, top - h * k, z], "to": [left + w * k, top, z], "faces": {"south": {"uv": [x * unit, y * unit, (x + w) * unit, (y + h) * unit], "texture": "#sprites"}}})
    info = {"px": px, "sheet": f"oa:item/icon/{gun}_{px}", "sprites": faces}
    if gun != "loose":
        sockets = {n: {k: icons.step(n, k, sc) for k in PARTS[n]["sockets"]} for n in fits if PARTS[n]["sockets"]}
        nudges = {}
        for n in sockets:
            for k, (_, kind) in PARTS[n]["sockets"].items():
                for c in fits:
                    if kind in PARTS[c]["fits"]:
                        m = icons.nudge(n, k, c, sc)
                        if m != (0, 0):
                            nudges[f"{oa(n)}/{k}/{oa(c)}"] = m
        info |= {"at": root, "sockets": {oa(n): v for n, v in sockets.items()}, "nudges": nudges}
    return gun, px, image, elements, info, {n: r for n, (_, r) in fits.items()}


def main():
    guns = icons.by_gun(); roots = {trees[0][0]: g for g, trees in guns.items()}
    seams = models()
    def model(n):
        return {"model": f"oa:item/part/{n}", "seam": seams[n]}
    jobs = [(g, px, t) for px in icons.SIZES for g, t in (*guns.items(), ("loose", []))]
    with ProcessPoolExecutor(8) as ex:
        done = list(ex.map(sheet, jobs))
    for gun, px, image, elements, _, _ in done:
        picture(ASSETS / f"textures/item/icon/{gun}_{px}.png", image)
        put(ASSETS / f"models/item/icon/{gun}_{px}.json", {"gui_light": "front", "textures": {"sprites": f"oa:item/icon/{gun}_{px}", "particle": f"oa:item/icon/{gun}_{px}"}, "elements": elements})
    for n, p in PARTS.items():
        show = reachable(n) if n in roots else [n]
        pictures = {"alone": [d[4] | {"at": d[5][n], "sprites": {oa(n): d[4]["sprites"][oa(n)]}} for d in done if d[0] == "loose"]}
        if n in roots:
            pictures["icons"] = [d[4] for d in done if d[0] == roots[n]]
        put(ASSETS / f"items/{n}.json", {"model": {"type": "oa:assembled", "root": oa(n), "parts": {oa(q): model(q) for q in show}, **pictures}})
        data = {"slots": list(p["fits"]), "sockets": {k: {"at": n3(at), "accepts": kind} for k, (at, kind) in p["sockets"].items()}}
        for k in ("gun", "length"):
            if k in p:
                data[k] = round(p[k], 3) if k == "length" else p[k]
        put(DATA / f"{n}.json", data)
    put(DATA.parent / "gun_parts.json", {"parts": [oa(n) for n in PARTS]})
    def saved(t):
        return {"part": oa(t[0]), **({"parts": {k: saved(c) for k, c in t[1].items()}} if t[1] else {})}
    put(DATA.parent / "gun_builds.json", {"builds": {k: saved(t) for k, t in SAMPLES.items()}})
    put(ASSETS / "lang/en_us.json", {"itemGroup.oa": "Operator's Armory", **{f"item.oa.{n}": p["title"] for n, p in PARTS.items()}, **{f"gun.oa.{p['gun']}": p["gun_title"] for p in PARTS.values() if "gun" in p}})
    stale = [f for d in (ASSETS / "models/item", ASSETS / "textures/item", ASSETS / "items", DATA) for f in d.rglob("*") if f.is_file() and f not in OUT]
    if "--check" in sys.argv:
        wrong = [f for f, v in OUT.items() if not f.is_file() or f.read_bytes().replace(b"\r\n", b"\n") != v.replace(b"\r\n", b"\n")] + stale
        print(f"{len(OUT)} files, {len(wrong)} out of date", *wrong[:10], sep="\n"); sys.exit(bool(wrong))
    for f in stale:
        f.unlink()
    for f, v in OUT.items():
        f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(v)
    print(f"{len(OUT)} files written, {sum(map(len, OUT.values())) // 1024} KB")


if __name__ == "__main__":
    main()
