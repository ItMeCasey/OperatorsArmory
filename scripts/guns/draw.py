"""Paints the parts and draws them without the game: orthographic, depth tested, no smoothing. The icons are drawn with it, from the same
painted faces the 3D models use."""
import math
import zlib

import numpy as np

import armor  # noqa: F401  adds its parts to PARTS
import clothes  # noqa: F401  and its clothing
import carry  # noqa: F401  and its rigs and bags
import goods  # noqa: F401  adds its items to PARTS
from draw_colors import PATTERNS, SMOKES
from parts import PARTS, assemble, turned

PPU = 4  # texture pixels per unit
# color, grain, edge strength, pattern
MATERIALS = {
    "gun": ((104, 110, 124), 5, 1.25, ""), "gun2": ((60, 64, 75), 4, 1.1, ""), "dark": ((52, 54, 64), 3, .8, ""), "black": ((21, 22, 27), 2, .3, ""),
    "steel": ((154, 161, 173), 6, 1.0, ""), "poly": ((62, 63, 68), 3, 1.1, "stipple"), "poly2": ((92, 93, 99), 3, 1.0, ""), "tan": ((172, 150, 111), 5, 1.0, ""), "tan2": ((132, 112, 80), 4, .8, ""),
    "wood": ((158, 88, 42), 5, .8, "wood"), "wood2": ((120, 62, 30), 5, .5, "wood"), "brass": ((214, 172, 84), 7, 1.0, ""), "copper": ((198, 116, 78), 7, 1.0, ""),
    "glass": ((132, 186, 208), 0, 0, "glass"), "lens": ((132, 186, 208), 0, 0, "lens"), "red": ((255, 58, 40), 0, 0, ""), "lamp": ((255, 250, 228), 0, 0, ""),
    "oak": ((172, 134, 82), 6, .8, "wood"), "oak2": ((134, 98, 56), 5, .7, "wood"), "frame": ((92, 96, 104), 7, 1.1, ""), "frame2": ((58, 61, 68), 5, 1.0, ""), "edge": ((206, 213, 222), 4, .8, ""), "mat": ((46, 122, 92), 3, .5, "grid"),
    "peg": ((186, 152, 108), 4, .8, "holes"), "olive": ((98, 108, 62), 5, 1.0, ""), "olive2": ((70, 78, 44), 4, .8, ""), "handle": ((190, 52, 40), 4, .8, ""),
    "blue": ((58, 92, 186), 3, .6, ""), "canvas": ((142, 118, 82), 4, .9, "weave"), "canvas2": ((112, 92, 62), 4, .9, "weave"), "canvas3": ((72, 62, 46), 3, .6, "weave"), "shell": ((132, 114, 82), 5, 1.0, ""),
    "navy": ((50, 58, 78), 3, .9, "weave"), "navy2": ((34, 39, 54), 3, .7, "weave"), "navy3": ((26, 29, 40), 3, .5, "weave"), "ranger": ((92, 100, 70), 4, .9, "weave"), "ranger2": ((70, 78, 52), 4, .9, "weave"), "ranger3": ((46, 52, 36), 3, .6, "weave"), "ranger4": ((88, 97, 68), 5, 1.0, ""),
    "khaki": ((128, 114, 84), 5, .6, "weave"), "khaki2": ((108, 95, 68), 4, .8, "weave"), "khaki3": ((82, 71, 50), 3, .5, "weave"), "suede": ((126, 92, 60), 6, .8, ""), "suede2": ((98, 70, 45), 5, .8, ""),
    "cloth": ((112, 108, 84), 5, .6, "weave"), "cloth2": ((94, 90, 68), 4, .8, "weave"), "cloth3": ((58, 56, 44), 3, .5, "weave"), "scarf": ((172, 150, 111), 5, .8, "weave"), "scarf2": ((132, 112, 80), 4, .8, "weave"), "shade": ((44, 48, 56), 0, 0, "shade"),
    "bone": ((206, 200, 180), 4, .9, ""), "bone2": ((168, 160, 138), 4, .7, ""), "red2": ((206, 62, 40), 3, .6, ""), "paper": ((222, 212, 186), 5, .4, "wood"), "lamp2": ((232, 232, 226), 3, .5, "")}
# the light of each laser: its lens, and the plain stripe that shows the color on the body
LASERS = {"red": (255, 58, 40), "yellow": (255, 206, 40), "green": (58, 240, 78), "cyan": (52, 226, 255), "blue": (62, 96, 255), "purple": (186, 74, 255)}
MATERIALS |= {f"beam_{k}": (v, 0, 0, "") for k, v in LASERS.items()} | {f"mark_{k}": (tuple(int(q * .82) for q in v), 3, .5, "") for k, v in LASERS.items()}
MATERIALS |= {f"smoke_{k}": (v, 4, .7, "") for k, (_, v) in SMOKES.items()}
GLOWS = {"red", "lamp", *(f"beam_{k}" for k in LASERS)}
# the materials a pattern colors, and how bright each is next to the pattern's own color. PLAIN ones get its darkest color and no blotches
CLOTH = {"canvas": 1, "canvas2": .82, "shell": 1, "navy": 1, "navy2": .74, "ranger": 1, "ranger2": .82, "ranger4": 1, "khaki": 1, "khaki2": .85, "cloth": 1, "cloth2": .85, "scarf": 1, "scarf2": .8}
PLAIN = {"canvas3": .72, "navy3": .6, "ranger3": .72, "khaki3": .72, "cloth3": .72, "suede": .9, "suede2": .74}
GRAY = 150  # what a color is drawn over in the pictures the game colors by itself
_painted = {}


def blotches(m, w, h):
    """Which of the three colors each pixel of a face has: soft shapes, some six pixels wide."""
    rng = np.random.default_rng(zlib.crc32(f"camo{m}{w}x{h}".encode()))
    total = np.zeros((h, w))
    for cell, weight in ((7, 1), (3.5, .45)):
        gh, gw = int(h / cell) + 3, int(w / (cell * 1.3)) + 3
        grid, y, x = rng.random((gh, gw)), np.arange(h) / cell + rng.random(), np.arange(w) / (cell * 1.3) + rng.random()
        i, j = y.astype(int), x.astype(int); fy, fx = (y - i)[:, None], (x - j)[None]
        total += weight * ((grid[i][:, j] * (1 - fx) + grid[i][:, j + 1] * fx) * (1 - fy) + (grid[i + 1][:, j] * (1 - fx) + grid[i + 1][:, j + 1] * fx) * fy)
    total /= 1.45
    return np.where(total < .47, 0, np.where(total < .58, 2, 1))


def paint(m, w, h, colors=None):
    """One face, h rows by w columns, RGBA. The first row is the top edge. colors: the name of a pattern, or "tones" for how much of each of its colors is where, as red, green and blue."""
    if (m, w, h, colors) in _painted:
        return _painted[m, w, h, colors]
    if colors and m not in CLOTH and m not in PLAIN:
        out = paint(m, w, h).copy()
        if colors == "tones":
            out[..., :3] = 0
        return out
    base, grain, edge, pattern = MATERIALS[m]
    rng = np.random.default_rng(zlib.crc32(f"{m}{w}x{h}".encode()))
    lum = rng.integers(-grain, grain + 1, (h, w)).astype(float)
    if pattern == "wood":  # streaks along the longer side
        n, k = (h, w) if w >= h else (w, h)
        rows = np.repeat(rng.integers(-15, 12, (n, 1)), k, 1) + 7 * np.sin(np.arange(k) / 9.0 + rng.random((n, 1)) * 2)
        lum += rows if w >= h else rows.T
    if pattern == "stipple":
        lum += ((np.add.outer(np.arange(h), np.arange(w)) % 2) * 4) - 2
    if pattern == "weave":  # over and under, two pixels each
        lum += np.where((np.add.outer(np.arange(h) // 1, np.arange(w) // 2) % 2) == 0, 5, -5)
    if pattern == "grid":
        lum[2::8, :] += 22; lum[:, 2::8] += 22
    if pattern == "holes" and w > 12 and h > 12:
        lum[4:-3:6, 4:-3:6] -= 95; lum[5:-3:6, 4:-3:6] -= 60
    if edge and w > 3 and h > 3:
        lum[0, :] += 34 * edge; lum[1:-1, 0] += 14 * edge; lum[-1, :] -= 26 * edge; lum[1:-1, -1] -= 14 * edge
    elif edge and h > 2:
        lum[0, :] += 24 * edge; lum[-1, :] -= 16 * edge
    if m in ("gun", "gun2") and w * h > 200:  # a few scratches on large plates
        for _ in range(w * h // 170):
            lum[rng.integers(1, h - 1), rng.integers(1, w - 1)] += 20
    out = np.zeros((h, w, 4), np.uint8)
    if colors:
        tone, shade = (np.full((h, w), 1), PLAIN[m]) if m in PLAIN else (blotches(m, w, h), CLOTH[m])
        base = np.eye(3)[tone] * GRAY * shade if colors == "tones" else np.array(PATTERNS[colors][1], float)[tone] * shade
        lum = np.eye(3)[tone] * lum[..., None] if colors == "tones" else lum[..., None] * np.clip(base.mean(-1, keepdims=True) / 90, .55, 1.1)
    else:
        lum = lum[..., None]
    out[..., :3] = np.clip(np.array(base) + lum, 0, 255); out[..., 3] = {"lens": 90, "shade": 205}.get(pattern, 255)
    if pattern == "glass":  # clear, with a faint glint in two corners; the game drops anything fainter than 26
        across = np.add.outer((np.arange(h) + .5) / h, (np.arange(w) + .5) / w)
        out[..., 3] = np.where((across < .4) | (across > 1.6), 28, 0)
    _painted[m, w, h, colors] = out
    return out


# face: normal, the axis its texture runs along, the axis it runs up
FACES = {"south": ((0, 0, 1), (1, 0, 0), (0, 1, 0)), "north": ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), "east": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "west": ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
         "up": ((0, 1, 0), (1, 0, 0), (0, 0, -1)), "down": ((0, -1, 0), (1, 0, 0), (0, 0, 1))}


def grown(part):
    """The boxes of a part (its name, or the boxes themselves) with every later box a hair larger than the one before, so no two faces share a plane."""
    out = []
    for i, x in enumerate(PARTS[part]["boxes"] if isinstance(part, str) else part):
        e = 0 if x["m"] == "red" else .0035 * (i % 24)  # a sight's dot keeps the size it is drawn
        out.append(dict(x, a=tuple(v - e for v in x["a"]), b=tuple(v + e for v in x["b"])))
    return out


def size(x, face):
    """Texture pixels of a face: columns, rows."""
    _, u, v = FACES[face]
    s = [c - a for a, c in zip(x["a"], x["b"])]
    return tuple(max(1, round(sum(abs(k) * q for k, q in zip(d, s)) * PPU)) for d in (u, v))


def turn(x):
    """The box's own rotation as a matrix and the point it turns around."""
    if not x["rot"]:
        return np.eye(3), np.zeros(3)
    axis, deg, at = x["rot"]
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    m = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    return np.array(m), np.array(at, float)


def quads(x):
    """For each face: lower left corner, edge along, edge up, normal, face name."""
    a, c = np.array(x["a"], float), np.array(x["b"], float)
    m, p = turn(x)
    for f, (n, u, v) in FACES.items():
        n, u, v = np.array(n, float), np.array(u, float), np.array(v, float)
        k = n + np.where(u != 0, -u, 0) + np.where(v != 0, -v, 0)  # which corner the face starts at
        o = np.where(k > 0, c, a)
        yield m @ (o - p) + p, m @ (u * (c - a)), m @ (v * (c - a)), m @ n, f


def view(yaw, pitch, roll=0):
    """Screen axes for a camera on the gun's right side: the muzzle points right."""
    y, p, r = map(math.radians, (yaw, pitch, roll))
    Y = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    P = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    R = np.array([[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]])
    return R @ P @ Y @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]], float)


LIGHT = np.array([-.25, .75, .6]) / np.linalg.norm([-.25, .75, .6])


def render(items, V, scale, wh, center, only=None, colors=None):
    """items: (part name, world offset, turn around the barrel axis). Returns an RGBA array; `center` is the world point in the middle of the image.
    only: the number of the one item to keep, without what the others hide of it."""
    W, H = wh
    img = np.zeros((H, W, 4), np.uint8); zb = np.full((H, W), -1e9); whose = np.zeros((H, W), int); mid = np.array(center, float)
    for i, (name, off, roll) in enumerate(items):
        R = np.array([turned(e, roll) for e in np.eye(3)]).T
        for x in grown(name):
            for o, U, Vv, n, f in ((R @ o, R @ U, R @ Vv, R @ n, f) for o, U, Vv, n, f in quads(x)):
                nn = V @ n
                if nn[2] <= 1e-6 or x["m"] in ("glass", "lens", "shade") and abs(nn[2]) < .2:
                    continue
                p, u, v = V @ (o + np.array(off) - mid), V @ U, V @ Vv
                px, py = W / 2 + p[0] * scale, H / 2 - p[1] * scale
                ux, uy, vx, vy = u[0] * scale, -u[1] * scale, v[0] * scale, -v[1] * scale
                det = ux * vy - uy * vx
                if abs(det) < 1e-9:
                    continue
                xs, ys = (px, px + ux, px + vx, px + ux + vx), (py, py + uy, py + vy, py + uy + vy)
                x0, x1, y0, y1 = max(0, int(min(xs))), min(W, int(max(xs)) + 2), max(0, int(min(ys))), min(H, int(max(ys)) + 2)
                if x0 >= x1 or y0 >= y1:
                    continue
                X, Y = np.arange(x0, x1) + .5 - px, (np.arange(y0, y1) + .5 - py)[:, None]
                s, t = (X * vy - Y * vx) / det, (Y * ux - X * uy) / det
                z = p[2] + s * u[2] + t * v[2]
                k = (s >= 0) & (s < 1) & (t >= 0) & (t < 1) & (z > zb[y0:y1, x0:x1])
                if not k.any():
                    continue
                w, h = size(x, f); tex = paint(x["m"], w, h, colors)
                c = tex[np.clip(((1 - t[k]) * h).astype(int), 0, h - 1), np.clip((s[k] * w).astype(int), 0, w - 1), :3].astype(float)
                if x["m"] not in GLOWS:
                    c *= .66 + .48 * max(0, float(nn @ LIGHT))
                img[y0:y1, x0:x1, :3][k] = np.clip(c, 0, 255); img[y0:y1, x0:x1, 3][k] = 255; zb[y0:y1, x0:x1][k] = z[k]; whose[y0:y1, x0:x1][k] = i
    if only is not None:
        img[whose != only] = 0
    return img


def corners(name):
    return np.array([c for x in PARTS[name]["boxes"] for o, u, v, _, _ in quads(x) for c in (o, o + u, o + v, o + u + v)])


import addon_content  # noqa: E402

addon_content.load()  # another mod's content, when its assets are being made
CORNERS = {n: corners(n) for n in PARTS}


def corners_at(name, roll):
    return CORNERS[name] @ np.array([turned(e, roll) for e in np.eye(3)])


def bounds(t):
    p = np.concatenate([corners_at(r[0], r[5]) + np.array(r[2]) for r in assemble(t)])
    return p.min(0), p.max(0)


if __name__ == "__main__":  # python draw.py out.png [gun or sample ...] : the sample guns from the side and at an angle
    import sys
    from concurrent.futures import ProcessPoolExecutor

    from PIL import Image

    from parts import SAMPLES
    SAMPLES = {k: t for k, t in SAMPLES.items() if not sys.argv[2:] or k in sys.argv[2:] or PARTS[t[0]]["gun"] in sys.argv[2:]}
    jobs = []
    for t in SAMPLES.values():
        lo, hi = bounds(t); k = 780 / max(hi[2] - lo[2], 30)
        for V, q in ((view(0, 0), k), (view(-32, 20), k * 1.05)):
            jobs.append(([(r[0], r[2], r[5]) for r in assemble(t)], V, q, (800, 400), (lo + hi) / 2))
    with ProcessPoolExecutor(6) as ex:
        ims = list(ex.map(render, *zip(*jobs)))
    sheet = Image.new("RGBA", (1600, 400 * len(SAMPLES)), (120, 126, 136, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(Image.fromarray(im), (i % 2 * 800, i // 2 * 400))
    sheet.convert("RGB").save(sys.argv[1])
