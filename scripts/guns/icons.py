"""Gun icons from one sprite per part, each placed at its socket's pixel, the way Tinkers-style tools are layered.

A slot is exactly 16 x GUI scale pixels wide, so there is a set of sprites for each scale and one sprite pixel is one screen pixel.

  python scripts/guns/icons.py 64 [out.png]    # checks every build at that size, and draws the sample guns
"""
import sys
from functools import cache

import numpy as np

from draw import corners_at, render, view
from parts import FACE, PARTS, SAMPLES, assemble, socket, spin, turned

SIZES = (32, 48, 64, 80, 96, 128)
VIEW = view(0, 0, 45)  # guns: from the side, on the diagonal
REAR = view(135, 30)  # a backpack from the side its pockets are on
LOOSE = view(-45, 30)  # a part on its own and armor: at the angle of a block item
OUTLINE = (17, 17, 22, 255)
# back to front
ORDER = ["g12_side", "k9_barrel", "mg51_barrel", "sg8_mag", "mg51_box", "sg8_handguard", "far laser", "far weapon_light", "far section", "lm95_barrel", "dh2_barrel", "lm92_barrel", "lm95_mag", "lm92_mag", "lm95_handle", "dh2_top", "dh2_stock", "lm95_handguard", "dh2_handguard", "lm92_slide", "g12_barrel", "m9k_barrel", "iw10_barrel", "iw60_barrel", "ap30_barrel", "shotgun_muzzle", "g12_tube", "iw4_barrel", "zk47_barrel", "m9c_barrel", "r6_barrel", "iw4_mag", "m9k_mag", "iw10_mag", "iw60_box", "ap30_mag", "zk47_mag", "m9c_mag", "iw4_gas", "iw4_tube", "iw4_handle", "muzzle", "zk47_gas_tube", "root", "r6_cylinder", "r6_grip", "g12_top", "ap30_chassis", "ap30_bolt", "ap30_stock", "g12_stock", "m9k_stock", "iw4_grip", "zk47_grip", "iw4_upper", "iw10_upper", "iw60_cover", "m9c_slide", "zk47_cover",
         "iw4_stock", "zk47_stock", "iw4_handguard", "zk47_handguard", "g12_pump", "m9k_handguard", "iw10_handguard", "iw60_handguard", "section", "foregrip", "weapon_light", "pistol_light", "scope", "holo_sight", "micro_dot", "rear_sight", "front_sight", "laser",
         "near section", "near weapon_light", "near laser", "plate", "side_plate", "neck_guard", "shoulder_pads", "groin_guard", "pouch", "goggles", "headlamp", "ear_protection", "visor", "face_shield", "neck_flap", "thigh_guards", "knee_guards", "item"]
_sprites, _nudge = {}, {}


def angle(name):
    return REAR if PARTS[name].get("worn") == "back" else LOOSE


def look(name):
    return LOOSE if "armor" in PARTS[name] else VIEW


def order(name, roll=0):
    """Where the part is in the stack. What is on the gun's left side is behind it, what is on the right is in front."""
    if "mount" not in PARTS[name]:
        return ORDER.index(PARTS[name].get("layer", PARTS[name]["slot"]))
    side = {90: "far ", 270: "near "}.get((FACE[PARTS[name]["mount"]] + roll) % 360, "")
    return ORDER.index(side + ("section" if PARTS[name]["slot"] == "mlok" else "laser" if name.startswith("laser") else PARTS[name].get("like", name)))


def dilate(m):
    q = m.copy()
    q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]
    return q


def piece(m):
    """The pixels that hang together with the first one. Spreads a whole row or column of touching pixels at a time."""
    m = np.pad(m, 1); down = m.T
    rows, columns = np.cumsum(~m).reshape(m.shape), np.cumsum(~down).reshape(down.shape)  # the same number along a run of pixels
    seen = np.zeros_like(m); seen[tuple(np.argwhere(m)[0])] = True
    while True:
        g = (np.bincount(rows[seen], minlength=rows[-1, -1] + 1) > 0)[rows] & m
        h = ((np.bincount(columns[g.T], minlength=columns[-1, -1] + 1) > 0)[columns] & down).T
        if (h == seen).all():
            return seen[1:-1, 1:-1]
        seen = h


def loose(m):
    """True when the gun is not one connected piece."""
    return not (piece(m) == m).all()


def joined(m, cov):
    """Fills the pixels where a thin spot fell between two of them, so that a part is one piece. cov: how much of each pixel it covers."""
    m = m.copy()
    while True:
        p = piece(m); rest = m & ~p; free = (cov > 0) & ~m
        gap = free & dilate(p) & dilate(rest)
        if not gap.any():
            near = free & dilate(p); gap = near & dilate(free & dilate(rest))
            if not gap.any():
                return m
        m[np.unravel_index(np.argmax(np.where(gap, cov, 0)), m.shape)] = True


def sprite(name, sc, roll=0, alone=False):
    """One part at sc pixels per unit: pixels and the pixel its origin is on. Thin parts are kept at least one pixel wide."""
    key, V = (name, round(sc, 5), roll, alone), angle(name) if alone else look(name)
    if key not in _sprites:
        k = max(3, min(8, round(12 / sc)))
        n = 2 * int(np.ceil(np.abs((corners_at(name, roll) @ V.T)[:, :2]).max() * sc) + 3)
        _sprites[key] = pixels(render([(name, (0, 0, 0), roll)], V, sc * k, (n * k, n * k), (0, 0, 0)), n, k)
    return _sprites[key]


def tones(name, sc):
    """Like sprite, for a piece of clothing or armor on its own: also which of a pattern's three colors each pixel has (or -1), and how bright it is."""
    V, k = angle(name), max(3, min(8, round(12 / sc)))
    n = 2 * int(np.ceil(np.abs((corners_at(name, 0) @ V.T)[:, :2]).max() * sc) + 3)
    one = [(name, (0, 0, 0), 0)], V, sc * k, (n * k, n * k), (0, 0, 0), None
    return pixels(render(*one), n, k, True, render(*one, "tones"))


def pixels(a, n, k, whole=True, parts=None):
    """An image of n x n pixels from one drawn k times as large, cut to what is in it, and the pixel its middle is on."""
    a = a.astype(float).reshape(n, k, n, k, 4)
    on = a[..., 3] > 0
    cov, cnt = on.mean((1, 3)), np.maximum(on.sum((1, 3)), 1)
    col = (a[..., :3] * on[..., None]).sum((1, 3)) / cnt[..., None]
    fill = cov >= .34
    p = np.pad(cov, 1)
    c = p[1:-1, 1:-1]
    peak = (c >= np.where(dilate(fill), .2, .12)) & ~fill & ((c >= np.maximum(p[:-2, 1:-1], p[2:, 1:-1])) | (c >= np.maximum(p[1:-1, :-2], p[1:-1, 2:])))
    out = np.zeros((n, n, 4), np.uint8)
    out[..., :3] = np.clip(col * 1.22 + 6, 0, 255); out[..., 3] = (joined(fill | peak, cov) if whole else fill) * 255
    ys, xs = np.where(out[..., 3])
    if not len(ys):
        return None
    y0, x0 = ys.min(), xs.min()
    if parts is not None:
        parts = parts.astype(float).reshape(n, k, n, k, 4)[..., :3]
        cloth = parts.sum(-1) > 0
        much = (parts * on[..., None]).sum((1, 3)); area = (cloth & on).sum((1, 3))
        tone = np.where(area * 2 > cnt, much.argmax(-1), -1); gray = np.clip(much.sum(-1) / np.maximum(area, 1) * 1.45, 0, 255)
        cut = np.s_[y0:ys.max() + 1, x0:xs.max() + 1]
        return out[cut], (n // 2 - int(x0), n // 2 - int(y0)), tone[cut], gray[cut]
    return out[y0:ys.max() + 1, x0:xs.max() + 1], (n // 2 - int(x0), n // 2 - int(y0))


def seen(parent, key, child, sc, colored=False):
    """What the armor part it is mounted on leaves to see of a part, and the pixel its origin is on. None when it is hidden."""
    at, k = socket(parent, key)[0], max(3, min(8, round(12 / sc)))
    if (parent, key, child, sc, colored) not in _sprites:
        n = 2 * int(np.ceil(max(np.abs((corners_at(q, 0) @ LOOSE.T)[:, :2] + (LOOSE @ np.array(p, float))[:2]).max() for q, p in ((parent, (0, 0, 0)), (child, at))) * sc) + 3)
        both = [(parent, (0, 0, 0), 0), (child, at, 0)], LOOSE, sc * k, (n * k, n * k), (0, 0, 0), 1
        found = pixels(render(*both), n, k, False, render(*both, "tones") if colored else None)
        d = step(parent, key, sc)
        _sprites[parent, key, child, sc, colored] = found and (found[0], (found[1][0] + d[0], found[1][1] + d[1]), *found[2:])
    return _sprites[parent, key, child, sc, colored]


@cache
def nearness(parent, key):
    """How near a socket of a piece of armor is to the viewer, in units. What is nearer is drawn over the rest."""
    return float(LOOSE[2] @ np.array(socket(parent, key)[0], float))


@cache
def step(parent, key, sc, roll=0):
    """Whole pixels from the parent's origin to the socket."""
    p = look(parent) @ np.array(turned(socket(parent, key)[0], roll), float)
    return int(np.floor(p[0] * sc + .5)), int(np.floor(-p[1] * sc + .5))


def nudge(parent, socket, child, sc, roll=0):
    """Sprites round to pixels on their own, so parts that touch in 3D can land a pixel apart. The smallest move that makes them touch."""
    if "armor" in PARTS[parent]:
        return 0, 0
    key = (parent, socket, child, round(sc, 5), roll)
    if key not in _nudge:
        (ps, po), (cs, co), d = sprite(parent, sc, roll), sprite(child, sc, (roll + spin(parent, socket, child)) % 360), step(parent, socket, sc, roll)
        near = dilate(np.pad(ps[..., 3] > 0, 1))
        c = np.argwhere(cs[..., 3] > 0) + [d[1] - co[1] + po[1] + 1, d[0] - co[0] + po[0] + 1]
        for m in sorted(((x, y) for x in range(-3, 4) for y in range(-3, 4)), key=lambda m: (m[0] ** 2 + m[1] ** 2, m)):
            q = c + [m[1], m[0]]
            q = q[(q >= 0).all(1) & (q < near.shape).all(1)]
            if len(q) and near[q[:, 0], q[:, 1]].any():
                _nudge[key] = m
                break
        else:
            raise SystemExit(f"{child} does not reach {parent} in the icon")
    return _nudge[key]


def place(t, sc, at=(0, 0), roll=0):
    """(part, pixel of its origin, how far it is turned), from the root out. A nudge moves the part and what is mounted on it, never the rest of the gun."""
    out = [(t[0], at, roll)]
    for k, sub in t[1].items():
        d, m = step(t[0], k, sc, roll), nudge(t[0], k, sub[0], sc, roll)
        out += place(sub, sc, (at[0] + d[0] + m[0], at[1] + d[1] + m[1]), (roll + spin(t[0], k, sub[0])) % 360)
    return out


def extent(trees, sc):
    """The pixels all of them together reach. Most share most of their parts, so every part in one place is looked at once."""
    boxes = []
    for n, (x, y), roll in {r for t in trees for r in place(t, sc)}:
        s, o = sprite(n, sc, roll)
        boxes.append((x - o[0], y - o[1], x - o[0] + s.shape[1], y - o[1] + s.shape[0]))
    boxes = np.array(boxes)
    return boxes[:, :2].min(0), boxes[:, 2:].max(0)


def fit(trees, px):
    """One zoom and one root pixel for a gun, so that every build of it fits the slot with its outline and a swap never moves the rest."""
    spots = {(r[0], tuple(r[2]), r[5]) for t in trees for r in assemble(t)}
    p = np.concatenate([(corners_at(n, roll) + np.array(at)) @ look(n).T for n, at, roll in spots])[:, :2]
    sc = (px - 2) / (p.max(0) - p.min(0)).max()
    while True:
        lo, hi = extent(trees, sc)
        if (hi - lo).max() <= px - 2:
            return sc, tuple(int(v) for v in np.floor((px - (hi - lo)) / 2) - lo)
        sc *= (px - 2) / ((hi - lo).max() + .5)


def fit_alone(name, px):
    """The zoom and the origin's pixel that make a part on its own fill the slot."""
    p = (corners_at(name, 0) @ angle(name).T)[:, :2]
    sc = (px - 2) / (p.max(0) - p.min(0)).max()
    while True:
        s, o = sprite(name, sc, 0, True)
        size = np.array([s.shape[1], s.shape[0]])
        if size.max() <= px - 2:
            return sc, tuple(int(v) for v in np.floor((px - size) / 2) + o)
        sc *= (px - 2) / (size.max() + .5)


def inside(t, sc, at):
    """What is seen of the parts mounted on a piece of armor: pixels, the pixel of the origin in them, and where that goes."""
    out = []
    for k, sub in sorted(t[1].items(), key=lambda q: nearness(t[0], q[0])):
        d = step(t[0], k, sc); there = (at[0] + d[0], at[1] + d[1])
        out += ([(*s, there)] if (s := seen(t[0], k, sub[0], sc)) else []) + inside(sub, sc, there)
    return out


def icon(t, sc, root, px):
    m, img = np.zeros((px, px), bool), np.zeros((px, px, 4), np.uint8)
    rows = [(*sprite(n, sc, roll), at) for n, at, roll in sorted(place(t, sc, root), key=lambda r: order(r[0], r[2]))]
    if "armor" in PARTS[t[0]]:
        rows = [(*sprite(t[0], sc), root)] + inside(t, sc, root)
    for s, o, (x, y) in rows:
        k = s[..., 3] > 0
        y0, x0 = y - o[1], x - o[0]
        img[y0:y0 + s.shape[0], x0:x0 + s.shape[1]][k] = s[k]; m[y0:y0 + s.shape[0], x0:x0 + s.shape[1]] |= k
    img[dilate(m) & ~m] = OUTLINE
    return img, m


def by_gun(ex=None):
    """Every build of every gun, worked out side by side in a pool of processes when there is one."""
    from check import builds, guns
    return dict(zip(guns(), (ex.map if ex else map)(builds, guns())))


def fitted(job):
    """The zoom of one gun, and how many builds there are to look at."""
    gun, px = job
    from check import builds
    trees = builds(gun)
    return gun, len(trees), fit(trees, px)


PIECES = 8


def test(job):
    """How many icons in every eighth build of a gun have a loose piece."""
    gun, px, (sc, root), i = job
    from check import builds
    return gun, sum(loose(icon(t, sc, root, px)[1]) for t in builds(gun)[i::PIECES])


if __name__ == "__main__":  # python icons.py px [out.png [gun ...]]
    from concurrent.futures import ProcessPoolExecutor

    from check import guns
    px, only = int(sys.argv[1]), sys.argv[3:] or guns()
    with ProcessPoolExecutor(8) as ex:
        found = {gun: (count, zoom) for gun, count, zoom in ex.map(fitted, [(g, px) for g in only])}
        fits, bad = {g: z for g, (_, z) in found.items()}, dict.fromkeys(only, 0)
        for gun, n in ex.map(test, [(g, px, fits[g], i) for g in sorted(only, key=lambda g: -found[g][0]) for i in range(PIECES)]):
            bad[gun] += n
    for gun, (count, (sc, _)) in found.items():
        print(f"{px} px {gun}: {count} icons at {sc:.2f} px per unit, {bad[gun]} with a loose piece", flush=True)
    if len(sys.argv) > 2:
        from PIL import Image
        from armor import ARMORS
        shown = [t for t in (*SAMPLES.values(), *ARMORS.values()) if PARTS[t[0]].get("gun", t[0]) in only]
        sheet = Image.new("RGBA", (min(6, len(shown)) * 266, -(-len(shown) // 6) * 266), (139, 139, 139, 255))
        for i, t in enumerate(shown):
            im = Image.fromarray(icon(t, *fits[PARTS[t[0]].get("gun", t[0])], px)[0]).resize((256, 256), Image.NEAREST if px in (32, 64, 128) else Image.BOX)
            sheet.alpha_composite(im, (i % 6 * 266 + 5, i // 6 * 266 + 5))
        sheet.save(sys.argv[2])
    sys.exit(any(bad.values()))
