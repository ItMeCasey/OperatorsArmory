"""Flat item pictures: templates drawn in PixelLab, colored here. A new kind of round is a line in rounds.py, a new caliber a line in CASES.

  python scripts/guns/flat.py <picture.png>     every template, plain and colored, the ones no gun uses yet included

A cartridge lies from the lower left to the upper right, so the place along it is x - y + 63. CASES says where its bullet starts.
The other templates are drawn in signal colors: a red hull, and boxes with a green stripe, a purple bullet and white card.
"""
import colorsys
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image

FOLDER = Path(__file__).parent / "templates"
SIZE = 64
# dark to light
COLORS = {k: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in v.split()] for k, v in {
    "copper": "5a2a1e 8f4a33 c27550 e0986f f8cfa8", "brass": "5a3f14 8a6420 b98f35 dfbd55 fff0a0", "steel": "2c3138 4c5560 737e8a 9ea9b3 d6dde2", "silver": "4c525c 8d959f c2c9d0 e8ecef ffffff",
    "black": "0c0c10 1b1b21 2f2f38 4e4e5a 82828f", "olive": "24271a 3b402b 565c3f 757c57 a0a67d", "white": "6d7074 a9adb0 d2d5d6 ecedec ffffff", "red": "4a0c0c 8a1616 c32a24 e4483a ff8a70",
    "orange": "7a1c06 c23a0c f2601a ff8c3a ffd08a", "green": "0c3a18 14682a 219a3c 46c95c 9df5a0", "lime": "1c5a0c 34a018 5fe02c 98ff5a dcffb8", "blue": "101f52 1f3a8a 2f5bc4 5a88e8 a6c6ff", "cyan": "083f4a 0f7483 1caebf 58dbe6 c0fbff",
    "purple": "34104a 5c1d80 8a34b8 b562dc e6b4ff", "yellow": "5c4004 9a7008 d9a814 f6cf3a fff2a0", "kraft": "4e3420 7a5434 a47648 c0935f dcb888", "navy": "141a30 232e52 364878 4e659c 8098c8", "slate": "343a40 565e66 7c858d a0a9b0 ccd3d8", "cream": "6a5c40 a08f68 cdbd92 e6dab4 fbf5dc"}.items()}
# by caliber and shape: the template and where the bullet starts
CASES = {
    "5.56x45": {"pointed": ("556_pointed", 96), "hollow": ("556_hollow", 98), "blunt": ("556_blunt", 96)},
    "7.62x39": {"pointed": ("762x39_pointed", 86), "hollow": ("762x39_hollow", 86), "blunt": ("762x39_blunt", 86)},
    "7.62x51": {"pointed": ("762x51_pointed", 86), "hollow": ("762x51_hollow", 91), "blunt": ("762x51_blunt", 89)},
    "9x19": {"pointed": ("9_round", 79), "hollow": ("9_hollow", 79), "blunt": ("9_flat", 78), "sharp": ("9_sharp", 77)},
    ".357 Magnum": {"pointed": ("357_round", 92), "hollow": ("357_hollow", 89), "blunt": ("357_flat", 89), "sharp": ("357_sharp", 89), "capsule": ("357_capsule", 90)},
    "5.8x42": {"pointed": ("545_pointed", 84), "hollow": ("545_hollow", 85), "blunt": ("545_blunt", 88)},
    "5.8x21": {"pointed": ("57_pointed", 90), "hollow": ("57_hollow", 87), "blunt": ("57_blunt", 87)},
    # not fired by any gun yet
    **{caliber: {"pointed": (f"{n}_pointed", p), "hollow": (f"{n}_hollow", h), "blunt": (f"{n}_blunt", b)} for caliber, n, p, h, b in (
        (".22 LR", "22", 82, 78, 83), (".45 ACP", "45", 79, 79, 81), ("10mm Auto", "10mm", 87, 85, 85), (".50 AE", "50ae", 86, 79, 84), (".44 Magnum", "44", 92, 93, 94), (".38 Special", "38", 91, 89, 92),
        ("5.7x28", "57", 90, 87, 87), ("4.6x30", "46", 87, 84, 87), (".300 Blackout", "300", 77, 78, 75), ("5.45x39", "545", 84, 85, 88), ("7.62x54R", "762x54", 93, 88, 95), (".30-06", "3006", 95, 96, 95),
        ("6.5 Creedmoor", "65", 87, 90, 95), (".338 Lapua", "338", 91, 94, 94), (".50 BMG", "50bmg", 92, 92, 94), ("9x39", "9x39", 78, 79, 82))}}
SHELLS = ("crimp", "slug", "sabot", "darts", "balls", "rubber", "fire", "crimp_20", "crimp_410", "slug_410", "crimp_10", "slug_10", "crimp_long", "crimp_short", "grenade", "grenade_flat", "grenade_shot", "autocannon")
BOXES = ("slender", "short", "tall", "pistol", "revolver", "shell", "small", "big", "grenade", "narrow", "rifle_three", "pistol_three", "shell_three", "crate", "can", "revolver_three")


@cache
def template(name):
    a = np.array(Image.open(FOLDER / f"{name}.png").convert("RGBA"))
    hsv = np.array([[colorsys.rgb_to_hsv(*(c / 255 for c in p[:3])) for p in row] for row in a])
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    return a, hsv[..., 0] * 360, hsv[..., 1], hsv[..., 2], x - y + SIZE - 1


def paint(out, zone, color):
    """Gives an area another color and keeps its light and shade."""
    if color is None or not zone.any():
        return
    light = out[..., :3] @ (.3, .59, .11)
    lo, hi = np.percentile(light[zone], (4, 98))
    at = np.clip((light[zone] - lo) / max(hi - lo, 40), 0, 1) * 4
    ramp = np.array(COLORS[color], float)
    out[zone, :3] = np.stack([np.interp(at, range(5), ramp[:, c]) for c in range(3)], -1).round()


for _new, _like in ((".338", "7.62x51"), ("12.7x99", "7.62x51"), ("9x39", "7.62x39"), ("4.6x30", "5.8x21"), (".45", "9x19")):
    CASES[_new] = CASES[_like]


def cartridge(caliber, shape, bullet="copper", tip=None, band=None, case=None):
    cases = CASES[caliber]
    name, seam = cases[shape]
    a, _, _, v, along = template(name)
    out = a.copy()
    # the outline and the hole of a hollow point stay dark
    ink = (a[..., 3] > 0) & (v > (.1 if shape == "sharp" else .3))
    end = along[a[..., 3] > 0].max()
    paint(out, ink & (along < seam), case)
    paint(out, ink & (along >= seam), bullet)
    paint(out, ink & (along > end - (end - seam) * .5), tip)
    paint(out, ink & (along >= seam) & (along < seam + 6), band)
    return out


def shell(shape, hull):
    a, h, s, v, along = template(f"shell_{shape}")
    out = a.copy()
    zone = (a[..., 3] > 0) & (v > .2) & (((along > 39) & (along < 97) & (s > .3)) if shape == "darts" else (s > .5) & ((h < 11) | (h > 345)) & ((along < 92) if shape == "fire" else True))
    paint(out, zone, hull)
    return out


def box(shape, card, stripe, bullet="copper"):
    a, h, s, v, _ = template(f"box_{shape}")
    out = a.copy(); on = a[..., 3] > 0
    if shape not in ("crate", "can"):
        paint(out, on & (s < .2) & (v > .4), card)
    paint(out, on & (h > 85) & (h < 150) & (s > .45) & (v > .2), stripe)
    paint(out, on & (h > 255) & (h < 320) & (s > .3) & (v > .2), bullet)
    return out


def scaled(picture, px):
    """The picture for another slot size: whole pixels where it can, else averaged down from a larger one."""
    im = Image.fromarray(picture)
    if px % SIZE == 0:
        return np.array(im.resize((px, px), Image.NEAREST))
    big = np.array(im.resize((px * SIZE // int(np.gcd(px, SIZE)),) * 2, Image.NEAREST)).astype(float)
    n = big.shape[0] // px
    cells = big.reshape(px, n, px, n, 4); on = cells[..., 3:] > 0; cover = on.mean((1, 3))
    color = (cells[..., :3] * on).sum((1, 3)) / np.maximum(on.sum((1, 3)), 1)
    return np.where(cover >= .5, np.concatenate([color.round(), np.full((px, px, 1), 255)], -1), 0).astype(np.uint8)


if __name__ == "__main__":
    rows = [[cartridge(c, *look) for look in (("pointed",), ("pointed", "copper", "black"), ("pointed", "copper", "orange"), ("pointed", "silver"), ("hollow", "copper", None, "green"), ("blunt", "steel", "blue"), ("pointed", "copper", None, "yellow", "silver"), ("pointed", "copper", None, None, "olive"))] for c in CASES]
    shells = [shell(s, c) for s, c in zip(SHELLS, ("red", "green", "black", "yellow", "red", "white", "orange", "yellow", "red", "blue", "green", "white", "purple", "cyan", "olive", "green", "blue", "black"))]
    boxes = [box(s, c, k, b) for s, (c, k, b) in zip(BOXES, (("olive", "copper", "copper"), ("kraft", "red", "lime"), ("navy", "white", "silver"), ("white", "green", "copper"), ("slate", "purple", "purple"), ("cream", "red", "red"), ("white", "blue", "steel"), ("navy", "orange", "orange"),
                                                                 ("olive", "yellow", "yellow"), ("cream", "blue", "blue"), ("olive", "black", "black"), ("white", "yellow", "copper"), ("cream", "green", "green"), (None, "red", "copper"), (None, "yellow", "copper"), ("slate", "cyan", "steel")))]
    rest = shells + boxes
    rows = [a + b for a, b in zip(rows[::2], rows[1::2] + [[]])] + [rest[i:i + 16] for i in range(0, len(rest), 16)]
    sheet = Image.new("RGBA", (16 * 98, len(rows) * 98), (139, 139, 139, 255))
    for y, row in enumerate(rows):
        for x, p in enumerate(row):
            sheet.alpha_composite(Image.fromarray(p).resize((96, 96), Image.BOX), (x * 98, y * 98))
    sheet.save(sys.argv[1])
