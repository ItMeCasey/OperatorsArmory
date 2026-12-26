"""Generates 60 faction-specific clothing items (10 shirts + 10 pants per faction:
Longstone, Rubezh, Kuroshio) tiered across LL1-LL4 with 1 Elite shirt & pants each.

Produces:
  - 3D UV textures:      assets/oa/textures/item/faction/<id>.png
  - 16x16 pixel icons:   assets/oa/textures/item/faction_icon/<id>.png
  - 3D bone models:      assets/oa/models/item/faction/<id>{,_<bone>}.json
  - Icon item models:    assets/oa/models/item/faction_icon/<id>.json
  - Item definitions:    assets/oa/items/<id>.json
  - Part definitions:    common/src/main/resources/data/oa/gun_part/<id>.json
  - Item weights:        version-26.3/src/main/resources/data/oa/item_weight/<id>.json
  - Updates gun_parts.json and en_us.json idempotently.

Run from OperatorsArmory root:
  python scripts/make_faction_clothes.py [--sheet path/to/sheet.png]
"""
from __future__ import annotations

import json
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
COMMON_DATA = ROOT / "common/src/main/resources/data/oa"
ASSETS = ROOT / "version-26.3/src/main/resources/assets/oa"
WEIGHT_DIR = ROOT / "version-26.3/src/main/resources/data/oa/item_weight"
CLOTH_PNG = ASSETS / "textures/item/part/cloth.png"

OUTLINE = (17, 17, 22, 255)


@dataclass(frozen=True)
class ClothingSpec:
    id: str
    title: str
    faction: str          # longstone | rubezh | kuroshio
    kind: str             # shirt | jacket | pants
    tier: int             # 1 | 2 | 3 | 4
    base: tuple[int, int, int]
    sec: tuple[int, int, int]
    trim: tuple[int, int, int]
    pattern: str          # solid | worn | ripstop | arid | desert | multicam | flora | woodland | taiga | urban | maritime | digital | elite_longstone | elite_rubezh | elite_kuroshio
    weight: float
    price: int
    patch: tuple[int, int, int] | None = None
    accent: tuple[int, int, int] | None = None


# ---------------------------------------------------------------------------
# 60 Faction Clothing Items (3 factions x 20 items = 60)
# ---------------------------------------------------------------------------
SPECS: list[ClothingSpec] = [
    # ======================= LONGSTONE (US/UK) =======================
    # LL1 Field (3 shirts + 3 pants)
    ClothingSpec("longstone_shirt_field_tan",      "Longstone Field Shirt (Tan)",          "longstone", "shirt",  1, (168, 142, 102), (132, 109, 76),  (86, 70, 50),   "worn",            0.45, 220),
    ClothingSpec("longstone_shirt_field_khaki",    "Longstone Field Shirt (Khaki)",        "longstone", "shirt",  1, (152, 136, 98),  (118, 104, 72),  (78, 68, 48),   "worn",            0.45, 240),
    ClothingSpec("longstone_shirt_field_coyote",   "Longstone Work Jacket (Coyote)",       "longstone", "jacket", 1, (144, 108, 72),  (110, 82, 54),   (72, 54, 38),   "worn",            0.65, 300),
    ClothingSpec("longstone_pants_field_tan",      "Longstone Field Trousers (Tan)",       "longstone", "pants",  1, (162, 138, 98),  (126, 105, 72),  (82, 68, 48),   "worn",            0.75, 240),
    ClothingSpec("longstone_pants_field_khaki",    "Longstone Field Trousers (Khaki)",     "longstone", "pants",  1, (146, 130, 94),  (112, 98, 68),   (74, 64, 46),   "worn",            0.75, 260),
    ClothingSpec("longstone_pants_field_coyote",   "Longstone Utility Pants (Coyote)",     "longstone", "pants",  1, (138, 102, 68),  (104, 76, 50),   (68, 50, 34),   "worn",            0.80, 300),
    # LL2 Tactical (3 shirts + 3 pants)
    ClothingSpec("longstone_shirt_tac_sand",       "Longstone Tactical Shirt (Sand)",      "longstone", "shirt",  2, (182, 162, 122), (130, 114, 84),  (84, 74, 56),   "ripstop",         0.55, 480, patch=(196, 168, 104)),
    ClothingSpec("longstone_shirt_tac_slate",      "Longstone Tactical Shirt (Slate)",     "longstone", "shirt",  2, (104, 106, 110), (146, 124, 90),  (62, 60, 56),   "ripstop",         0.55, 520, patch=(182, 152, 92)),
    ClothingSpec("longstone_shirt_tac_coyote",     "Longstone Ripstop Jacket (Coyote)",    "longstone", "jacket", 2, (150, 114, 78),  (98, 76, 54),    (58, 46, 36),   "ripstop",         0.78, 620, patch=(196, 168, 104)),
    ClothingSpec("longstone_pants_tac_sand",       "Longstone Tactical Trousers (Sand)",   "longstone", "pants",  2, (176, 156, 116), (124, 108, 80),  (74, 66, 50),   "ripstop",         0.88, 500),
    ClothingSpec("longstone_pants_tac_slate",      "Longstone Tactical Trousers (Slate)",  "longstone", "pants",  2, (98, 100, 106),  (138, 118, 86),  (54, 54, 56),   "ripstop",         0.88, 540),
    ClothingSpec("longstone_pants_tac_coyote",     "Longstone Ripstop Pants (Coyote)",     "longstone", "pants",  2, (144, 108, 72),  (92, 70, 50),    (52, 42, 32),   "ripstop",         0.92, 640),
    # LL3 Operator (3 shirts + 3 pants)
    ClothingSpec("longstone_shirt_op_arid",        "Longstone Operator Shirt (Arid)",      "longstone", "shirt",  3, (186, 164, 120), (142, 112, 74),  (92, 74, 48),   "arid",            0.62, 920,  patch=(212, 178, 96)),
    ClothingSpec("longstone_shirt_op_desert",      "Longstone Operator Shirt (Desert)",    "longstone", "shirt",  3, (198, 178, 138), (148, 118, 82),  (96, 76, 52),   "desert",          0.62, 1050, patch=(212, 178, 96)),
    ClothingSpec("longstone_shirt_op_multicam",    "Longstone Combat Jacket (Multicam)",   "longstone", "jacket", 3, (166, 150, 108), (114, 104, 68),  (82, 66, 46),   "multicam",        0.85, 1250, patch=(212, 178, 96)),
    ClothingSpec("longstone_pants_op_arid",        "Longstone Operator Trousers (Arid)",   "longstone", "pants",  3, (180, 158, 116), (136, 108, 70),  (86, 70, 46),   "arid",            0.95, 960),
    ClothingSpec("longstone_pants_op_desert",      "Longstone Operator Trousers (Desert)", "longstone", "pants",  3, (192, 172, 132), (142, 112, 78),  (90, 72, 48),   "desert",          0.95, 1100),
    ClothingSpec("longstone_pants_op_multicam",    "Longstone Combat Pants (Multicam)",    "longstone", "pants",  3, (160, 144, 102), (108, 98, 64),   (78, 62, 44),   "multicam",        1.00, 1300),
    # LL4 Elite (1 shirt + 1 pants)
    ClothingSpec("longstone_shirt_elite_command",  "Longstone Vanguard Shirt (Elite)",     "longstone", "jacket", 4, (54, 52, 48),    (164, 138, 96),  (214, 174, 72), "elite_longstone", 0.72, 2400, patch=(232, 194, 88), accent=(214, 174, 72)),
    ClothingSpec("longstone_pants_elite_command",  "Longstone Vanguard Trousers (Elite)",  "longstone", "pants",  4, (48, 46, 42),    (152, 128, 88),  (214, 174, 72), "elite_longstone", 1.05, 2600, accent=(214, 174, 72)),

    # ======================= RUBEZH (SLAVIC) =======================
    # LL1 Field (3 shirts + 3 pants)
    ClothingSpec("rubezh_shirt_field_olive",       "Rubezh Field Shirt (Olive)",           "rubezh",    "shirt",  1, (96, 104, 66),   (70, 78, 48),    (46, 52, 34),   "worn",            0.45, 180),
    ClothingSpec("rubezh_shirt_field_moss",        "Rubezh Field Shirt (Moss)",            "rubezh",    "shirt",  1, (82, 96, 62),    (60, 72, 46),    (40, 48, 32),   "worn",            0.45, 210),
    ClothingSpec("rubezh_shirt_field_pine",        "Rubezh Border Jacket (Pine)",          "rubezh",    "jacket", 1, (64, 84, 58),    (46, 62, 42),    (32, 42, 30),   "worn",            0.65, 280),
    ClothingSpec("rubezh_pants_field_olive",       "Rubezh Field Trousers (Olive)",        "rubezh",    "pants",  1, (90, 98, 62),    (66, 74, 46),    (44, 50, 32),   "worn",            0.75, 200),
    ClothingSpec("rubezh_pants_field_moss",        "Rubezh Field Trousers (Moss)",         "rubezh",    "pants",  1, (76, 90, 58),    (56, 68, 44),    (38, 46, 30),   "worn",            0.75, 230),
    ClothingSpec("rubezh_pants_field_pine",        "Rubezh Border Pants (Pine)",           "rubezh",    "pants",  1, (60, 78, 54),    (42, 58, 40),    (30, 40, 28),   "worn",            0.80, 290),
    # LL2 Tactical (3 shirts + 3 pants)
    ClothingSpec("rubezh_shirt_tac_forest",        "Rubezh Tactical Shirt (Forest)",       "rubezh",    "shirt",  2, (62, 86, 56),    (44, 60, 40),    (30, 38, 28),   "ripstop",         0.55, 440, patch=(154, 148, 92)),
    ClothingSpec("rubezh_shirt_tac_charcoal",      "Rubezh Tactical Shirt (Charcoal)",     "rubezh",    "shirt",  2, (68, 72, 66),    (82, 92, 60),    (40, 42, 40),   "ripstop",         0.55, 480, patch=(162, 134, 82)),
    ClothingSpec("rubezh_shirt_tac_olive",         "Rubezh Ripstop Jacket (Olive)",        "rubezh",    "jacket", 2, (88, 96, 58),    (58, 64, 40),    (36, 40, 28),   "ripstop",         0.78, 580, patch=(154, 148, 92)),
    ClothingSpec("rubezh_pants_tac_forest",        "Rubezh Tactical Trousers (Forest)",    "rubezh",    "pants",  2, (58, 80, 52),    (40, 56, 38),    (28, 36, 26),   "ripstop",         0.88, 460),
    ClothingSpec("rubezh_pants_tac_charcoal",      "Rubezh Tactical Trousers (Charcoal)",  "rubezh",    "pants",  2, (64, 68, 62),    (76, 86, 56),    (36, 38, 36),   "ripstop",         0.88, 500),
    ClothingSpec("rubezh_pants_tac_olive",         "Rubezh Ripstop Pants (Olive)",         "rubezh",    "pants",  2, (82, 90, 54),    (54, 60, 38),    (34, 38, 26),   "ripstop",         0.92, 600),
    # LL3 Operator (3 shirts + 3 pants)
    ClothingSpec("rubezh_shirt_op_flora",          "Rubezh Operator Shirt (Flora)",        "rubezh",    "shirt",  3, (98, 108, 68),   (58, 68, 44),    (112, 88, 56),  "flora",           0.62, 880,  patch=(184, 72, 58)),
    ClothingSpec("rubezh_shirt_op_woodland",       "Rubezh Operator Shirt (Woodland)",     "rubezh",    "shirt",  3, (88, 98, 58),    (46, 54, 36),    (102, 74, 48),  "woodland",        0.62, 1000, patch=(184, 72, 58)),
    ClothingSpec("rubezh_shirt_op_taiga",          "Rubezh Combat Jacket (Taiga)",         "rubezh",    "jacket", 3, (62, 82, 56),    (42, 52, 38),    (116, 108, 76), "taiga",           0.85, 1200, patch=(196, 152, 68)),
    ClothingSpec("rubezh_pants_op_flora",          "Rubezh Operator Trousers (Flora)",     "rubezh",    "pants",  3, (92, 102, 64),   (54, 64, 42),    (106, 82, 52),  "flora",           0.95, 920),
    ClothingSpec("rubezh_pants_op_woodland",       "Rubezh Operator Trousers (Woodland)",  "rubezh",    "pants",  3, (82, 92, 54),    (42, 50, 34),    (96, 70, 44),   "woodland",        0.95, 1050),
    ClothingSpec("rubezh_pants_op_taiga",          "Rubezh Combat Pants (Taiga)",          "rubezh",    "pants",  3, (58, 76, 52),    (38, 48, 34),    (108, 102, 72), "taiga",           1.00, 1250),
    # LL4 Elite (1 shirt + 1 pants)
    ClothingSpec("rubezh_shirt_elite_spetsnaz",    "Rubezh Red-Line Shirt (Elite)",        "rubezh",    "jacket", 4, (36, 52, 40),    (28, 36, 30),    (184, 52, 44),  "elite_rubezh",    0.72, 2300, patch=(204, 62, 50), accent=(184, 52, 44)),
    ClothingSpec("rubezh_pants_elite_spetsnaz",    "Rubezh Red-Line Trousers (Elite)",     "rubezh",    "pants",  4, (32, 46, 36),    (24, 32, 26),    (184, 52, 44),  "elite_rubezh",    1.05, 2500, accent=(184, 52, 44)),

    # ======================= KUROSHIO (ASIAN) =======================
    # LL1 Field (3 shirts + 3 pants)
    ClothingSpec("kuroshio_shirt_field_navy",      "Kuroshio Field Shirt (Navy)",          "kuroshio",  "shirt",  1, (50, 62, 92),    (36, 44, 68),    (26, 30, 46),   "worn",            0.45, 220),
    ClothingSpec("kuroshio_shirt_field_slate",     "Kuroshio Field Shirt (Slate)",         "kuroshio",  "shirt",  1, (76, 86, 102),   (56, 64, 78),    (38, 42, 52),   "worn",            0.45, 240),
    ClothingSpec("kuroshio_shirt_field_storm",     "Kuroshio Deck Jacket (Storm)",         "kuroshio",  "jacket", 1, (88, 96, 108),   (60, 68, 80),    (40, 44, 52),   "worn",            0.65, 300),
    ClothingSpec("kuroshio_pants_field_navy",      "Kuroshio Field Trousers (Navy)",       "kuroshio",  "pants",  1, (46, 56, 86),    (32, 40, 62),    (24, 28, 42),   "worn",            0.75, 240),
    ClothingSpec("kuroshio_pants_field_slate",     "Kuroshio Field Trousers (Slate)",      "kuroshio",  "pants",  1, (70, 80, 96),    (52, 60, 72),    (34, 38, 48),   "worn",            0.75, 260),
    ClothingSpec("kuroshio_pants_field_storm",     "Kuroshio Deck Pants (Storm)",          "kuroshio",  "pants",  1, (82, 90, 102),   (56, 62, 74),    (36, 40, 48),   "worn",            0.80, 300),
    # LL2 Tactical (3 shirts + 3 pants)
    ClothingSpec("kuroshio_shirt_tac_midnight",    "Kuroshio Tactical Shirt (Midnight)",   "kuroshio",  "shirt",  2, (36, 46, 74),    (54, 62, 78),    (24, 28, 42),   "ripstop",         0.55, 480, patch=(112, 162, 198)),
    ClothingSpec("kuroshio_shirt_tac_steel",       "Kuroshio Tactical Shirt (Steel)",      "kuroshio",  "shirt",  2, (92, 102, 118),  (48, 56, 74),    (34, 38, 48),   "ripstop",         0.55, 520, patch=(132, 178, 206)),
    ClothingSpec("kuroshio_shirt_tac_cobalt",      "Kuroshio Ripstop Jacket (Cobalt)",     "kuroshio",  "jacket", 2, (48, 70, 112),   (36, 46, 68),    (26, 32, 48),   "ripstop",         0.78, 620, patch=(112, 162, 198)),
    ClothingSpec("kuroshio_pants_tac_midnight",    "Kuroshio Tactical Trousers (Midnight)","kuroshio",  "pants",  2, (34, 42, 68),    (50, 58, 74),    (22, 26, 38),   "ripstop",         0.88, 500),
    ClothingSpec("kuroshio_pants_tac_steel",       "Kuroshio Tactical Trousers (Steel)",   "kuroshio",  "pants",  2, (86, 96, 112),   (44, 52, 68),    (30, 34, 44),   "ripstop",         0.88, 540),
    ClothingSpec("kuroshio_pants_tac_cobalt",      "Kuroshio Ripstop Pants (Cobalt)",      "kuroshio",  "pants",  2, (44, 64, 104),   (32, 42, 62),    (24, 28, 44),   "ripstop",         0.92, 640),
    # LL3 Operator (3 shirts + 3 pants)
    ClothingSpec("kuroshio_shirt_op_urban",        "Kuroshio Operator Shirt (Urban)",      "kuroshio",  "shirt",  3, (112, 118, 128), (64, 70, 82),    (158, 166, 178),"urban",           0.62, 920,  patch=(98, 186, 214)),
    ClothingSpec("kuroshio_shirt_op_maritime",     "Kuroshio Operator Shirt (Maritime)",   "kuroshio",  "shirt",  3, (46, 62, 94),    (76, 94, 124),   (30, 38, 56),   "maritime",        0.62, 1050, patch=(98, 186, 214)),
    ClothingSpec("kuroshio_shirt_op_digital",      "Kuroshio Combat Jacket (Digital)",     "kuroshio",  "jacket", 3, (58, 68, 92),    (102, 114, 134), (36, 42, 56),   "digital",         0.85, 1250, patch=(98, 186, 214)),
    ClothingSpec("kuroshio_pants_op_urban",        "Kuroshio Operator Trousers (Urban)",   "kuroshio",  "pants",  3, (106, 112, 122), (60, 66, 78),    (150, 158, 170),"urban",           0.95, 960),
    ClothingSpec("kuroshio_pants_op_maritime",     "Kuroshio Operator Trousers (Maritime)","kuroshio",  "pants",  3, (42, 58, 88),    (70, 88, 118),   (28, 34, 52),   "maritime",        0.95, 1100),
    ClothingSpec("kuroshio_pants_op_digital",      "Kuroshio Combat Pants (Digital)",      "kuroshio",  "pants",  3, (54, 64, 86),    (96, 108, 128),  (32, 38, 52),   "digital",         1.00, 1300),
    # LL4 Elite (1 shirt + 1 pants)
    ClothingSpec("kuroshio_shirt_elite_abyss",     "Kuroshio Tidebreaker Shirt (Elite)",   "kuroshio",  "jacket", 4, (24, 30, 44),    (58, 72, 96),    (72, 202, 228), "elite_kuroshio",  0.72, 2500, patch=(88, 214, 238), accent=(72, 202, 228)),
    ClothingSpec("kuroshio_pants_elite_abyss",     "Kuroshio Tidebreaker Trousers (Elite)","kuroshio",  "pants",  4, (20, 26, 38),    (52, 66, 88),    (72, 202, 228), "elite_kuroshio",  1.05, 2700, accent=(72, 202, 228)),
]

assert len(SPECS) == 60, f"Expected 60 items, got {len(SPECS)}"


# ---------------------------------------------------------------------------
# Procedural fabric texture generator
# ---------------------------------------------------------------------------
def _rng(seed_str: str) -> np.random.Generator:
    return np.random.default_rng(zlib.crc32(seed_str.encode()))


def _camo_field(w: int, h: int, seed_str: str, scale: float = 5.5, stretch_x: float = 1.3) -> np.ndarray:
    rng = _rng(seed_str)
    total = np.zeros((h, w), float)
    for cell, weight in ((scale, 1.0), (scale * 0.5, 0.45)):
        gh, gw = int(h / cell) + 4, int(w / (cell * stretch_x)) + 4
        grid = rng.random((gh, gw))
        y = np.arange(h) / cell + rng.random()
        x = np.arange(w) / (cell * stretch_x) + rng.random()
        i, j = y.astype(int), x.astype(int)
        fy, fx = (y - i)[:, None], (x - j)[None]
        total += weight * (
            (grid[i][:, j] * (1 - fx) + grid[i][:, j + 1] * fx) * (1 - fy)
            + (grid[i + 1][:, j] * (1 - fx) + grid[i + 1][:, j + 1] * fx) * fy
        )
    return total / 1.45


def paint_fabric(spec: ClothingSpec, role: str, w: int, h: int, seed_tag: str) -> np.ndarray:
    """Paint a w x h RGBA patch for role in {'main', 'sec', 'trim'}."""
    rng = _rng(f"{spec.id}:{role}:{seed_tag}:{w}x{h}")
    base = np.array(spec.base, float)
    sec = np.array(spec.sec, float)
    trim = np.array(spec.trim, float)

    lum = rng.integers(-6, 7, (h, w)).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]

    if role == "trim":
        rgb = np.broadcast_to(trim, (h, w, 3)).copy()
        if spec.tier == 4:
            # Subtle metallic sheen on elite trim
            lum += np.where((xx + yy) % 4 == 0, 14, -4)
        else:
            lum += np.where((yy + xx // 2) % 2 == 0, 4, -4)
    elif role == "sec":
        rgb = np.broadcast_to(sec, (h, w, 3)).copy()
        if spec.pattern == "ripstop" or spec.tier >= 2:
            lum += np.where((xx % 4 == 0) | (yy % 4 == 0), 7, -2)
        else:
            lum += np.where((yy + xx // 2) % 2 == 0, 5, -5)
    else:
        # Main fabric with pattern
        p = spec.pattern
        rgb = np.broadcast_to(base, (h, w, 3)).copy()
        if p == "worn":
            # Weathered twill + soft dust/fade variation
            fade = _camo_field(w, h, f"worn:{spec.id}:{seed_tag}", scale=6.0)
            lum += (fade - 0.5) * 26.0
            lum += np.where((yy + xx // 2) % 2 == 0, 5, -5)
        elif p == "ripstop":
            lum += np.where((xx % 4 == 0) | (yy % 4 == 0), 9, -2)
            lum += np.where((yy + xx) % 2 == 0, 2, -2)
        elif p in ("arid", "desert", "multicam"):
            f = _camo_field(w, h, f"{p}:{spec.id}:{seed_tag}", scale=5.5, stretch_x=1.4)
            c2 = sec
            c3 = np.array((212, 196, 156) if p == "desert" else (96, 108, 70) if p == "multicam" else (112, 86, 56), float)
            rgb = np.where((f < 0.43)[..., None], rgb, np.where((f < 0.60)[..., None], c2, c3))
            lum += np.where((xx % 4 == 0) | (yy % 4 == 0), 5, -2)
        elif p in ("flora", "woodland", "taiga"):
            stretch = 0.7 if p == "flora" else 1.5 if p == "woodland" else 0.9
            f = _camo_field(w, h, f"{p}:{spec.id}:{seed_tag}", scale=5.0, stretch_x=stretch)
            c2 = sec
            c3 = trim
            rgb = np.where((f < 0.45)[..., None], rgb, np.where((f < 0.62)[..., None], c2, c3))
            lum += np.where((yy + xx // 2) % 2 == 0, 4, -4)
        elif p in ("urban", "maritime"):
            f = _camo_field(w, h, f"{p}:{spec.id}:{seed_tag}", scale=4.8, stretch_x=1.2)
            c2 = sec
            c3 = trim if p == "urban" else np.array((116, 134, 158), float)
            rgb = np.where((f < 0.46)[..., None], rgb, np.where((f < 0.64)[..., None], c2, c3))
            lum += np.where((xx % 4 == 0) | (yy % 4 == 0), 5, -2)
        elif p == "digital":
            # Crisp 2x2 digital camo blocks
            bh, bw = max(1, (h + 1) // 2), max(1, (w + 1) // 2)
            grid = rng.random((bh, bw))
            blk = np.repeat(np.repeat(grid, 2, axis=0), 2, axis=1)[:h, :w]
            c2 = sec
            c3 = np.array((144, 156, 174), float)
            rgb = np.where((blk < 0.50)[..., None], rgb, np.where((blk < 0.78)[..., None], c2, c3))
        elif p.startswith("elite_"):
            # Fine diagonal tactical carbon weave with subtle sheen
            lum += np.where(((xx + yy) % 4 == 0), 9, np.where(((xx - yy) % 4 == 0), -4, 0))
            if spec.tier == 4 and h >= 6 and w >= 6:
                # Subtle accent seam line near bottom edge on tall panels
                rgb[h - 2, :] = 0.55 * rgb[h - 2, :] + 0.45 * np.array(spec.accent, float)

    # Edge bevel lighting matching OA's draw.py aesthetic
    if w > 3 and h > 3:
        lum[0, :] += 24
        lum[1:-1, 0] += 10
        lum[-1, :] -= 20
        lum[1:-1, -1] -= 10
    elif h > 2:
        lum[0, :] += 16
        lum[-1, :] -= 12

    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = np.clip(rgb + lum[..., None], 0, 255).astype(np.uint8)
    out[..., 3] = 255
    return out


# ---------------------------------------------------------------------------
# Classify UV rectangles in cloth.png for combat_shirt / field_jacket / combat_trousers
# ---------------------------------------------------------------------------
def _classify_rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, kind: str) -> str | None:
    patch = arr[y0:y1, x0:x1]
    if patch.size == 0:
        return None
    mean = patch[..., :3].reshape(-1, 3).mean(axis=0)
    lum = mean.mean()
    # Keep true black (zippers, belts), steel buckles, and gun2 metal unchanged
    if lum < 36:
        return None  # black
    if abs(mean[2] - mean[0]) > 10 and lum < 75:
        return None  # gun2 bluish-gray metal
    if lum > 142:
        return None  # steel / bright metal
    if kind == "pants":
        # khaki (128,114,84) -> ~108, khaki2 (108,95,68) -> ~90, khaki3 (82,71,50) -> ~67
        if lum >= 100:
            return "main"
        if lum >= 78:
            return "sec"
        return "trim"
    else:
        # cloth (112,108,84) -> ~101, cloth2 (94,90,68) -> ~84, cloth3 (58,56,44) -> ~52
        if lum >= 92:
            return "main"
        if lum >= 68:
            return "sec"
        return "trim"


def collect_uv_rects(base_model_name: str, cloth_arr: np.ndarray, kind: str) -> list[tuple[int, int, int, int, str]]:
    """Collect unique UV pixel rectangles used by a base model and all its bone JSONs."""
    h_img, w_img = cloth_arr.shape[:2]
    part_dir = ASSETS / "models/item/part"
    rects: dict[tuple[int, int, int, int], str] = {}
    for path in sorted(part_dir.glob(f"{base_model_name}*.json")):
        if path.stem != base_model_name and not path.stem.startswith(base_model_name + "_"):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        for el in data.get("elements", []):
            for face in el.get("faces", {}).values():
                u0, v0, u1, v1 = face["uv"]
                x0 = max(0, int(round(min(u0, u1) * w_img / 16)))
                y0 = max(0, int(round(min(v0, v1) * h_img / 16)))
                x1 = min(w_img, int(round(max(u0, u1) * w_img / 16)))
                y1 = min(h_img, int(round(max(v0, v1) * h_img / 16)))
                key = (x0, y0, x1, y1)
                if key not in rects and x1 > x0 and y1 > y0:
                    role = _classify_rect(cloth_arr, x0, y0, x1, y1, kind)
                    if role is not None:
                        rects[key] = role
    return [(x0, y0, x1, y1, role) for (x0, y0, x1, y1), role in rects.items()]


def make_uv_texture(spec: ClothingSpec, cloth_arr: np.ndarray, uv_rects: list[tuple[int, int, int, int, str]]) -> np.ndarray:
    out = cloth_arr.copy()
    for i, (x0, y0, x1, y1, role) in enumerate(uv_rects):
        out[y0:y1, x0:x1] = paint_fabric(spec, role, x1 - x0, y1 - y0, f"uv{i}")
    return out


# ---------------------------------------------------------------------------
# Crisp 16x16 pixel-art item icons with shading, detail, and 1px dark outline
# ---------------------------------------------------------------------------
def _shade(rgb: tuple[int, int, int], factor: float) -> tuple[int, int, int, int]:
    return (
        max(0, min(255, int(round(rgb[0] * factor)))),
        max(0, min(255, int(round(rgb[1] * factor)))),
        max(0, min(255, int(round(rgb[2] * factor)))),
        255,
    )


def _camo_palette(spec: ClothingSpec) -> list[tuple[int, int, int]]:
    p = spec.pattern
    if p == "desert":
        return [spec.base, spec.sec, (212, 196, 156)]
    if p == "multicam":
        return [spec.base, spec.sec, (96, 108, 70)]
    if p == "arid":
        return [spec.base, spec.sec, (112, 86, 56)]
    if p in ("flora", "woodland", "taiga"):
        return [spec.base, spec.sec, spec.trim]
    if p == "urban":
        return [spec.base, spec.sec, spec.trim]
    if p == "maritime":
        return [spec.base, spec.sec, (116, 134, 158)]
    if p == "digital":
        return [spec.base, spec.sec, (144, 156, 174)]
    return [spec.base]


def make_icon_16(spec: ClothingSpec) -> np.ndarray:
    """Draw a shaded 16x16 tactical clothing icon with 1px dark outline."""
    img = np.zeros((16, 16, 4), np.uint8)
    mask = np.zeros((16, 16), bool)
    rng = _rng(f"icon:{spec.id}")
    camo = _camo_palette(spec)
    is_camo = len(camo) > 1

    def pick_main(x: int, y: int) -> tuple[int, int, int]:
        if not is_camo:
            return spec.base
        if spec.pattern == "digital":
            v = rng.random()
            return camo[0] if v < 0.45 else camo[1] if v < 0.78 else camo[2]
        # Coherent blob camo on 16x16
        k = ((x // 2) * 3 + (y // 2) * 5 + int(rng.integers(0, 2))) % 7
        if k < 3:
            return camo[0]
        if k < 5:
            return camo[1]
        return camo[2]

    def put(x: int, y: int, rgb: tuple[int, int, int], light: float = 1.0):
        if 0 <= x < 16 and 0 <= y < 16:
            img[y, x] = _shade(rgb, light)
            mask[y, x] = True

    def dir_light(x: int, y: int) -> float:
        # Top-left primary key light, bottom-right subtle shadow
        l = 1.08 - (x - 4) * 0.022 - (y - 4) * 0.018
        if spec.pattern == "worn":
            l += float(rng.uniform(-0.08, 0.06))
        elif spec.pattern == "ripstop" and ((x + y) % 3 == 0):
            l += 0.05
        return max(0.68, min(1.24, l))

    if spec.kind in ("shirt", "jacket"):
        is_jkt = spec.kind == "jacket"
        # Torso silhouette: rows 3..13 (jacket goes to 14)
        bottom = 14 if is_jkt else 13
        for y in range(3, bottom + 1):
            x0, x1 = (4, 11) if y >= 5 else (3, 12)
            for x in range(x0, x1 + 1):
                col = pick_main(x, y)
                put(x, y, col, dir_light(x, y))
        # Sleeves (left & right angled down slightly)
        for y in range(3, 11 if is_jkt else 10):
            lx = 2 if y <= 7 else 1
            rx = 13 if y <= 7 else 14
            for sx in (lx, lx + 1):
                if 1 <= sx <= 3:
                    col = spec.sec if (spec.tier >= 2 and y in (4, 5)) else pick_main(sx, y)
                    put(sx, y, col, dir_light(sx, y) * 0.96)
            for sx in (rx - 1, rx):
                if 12 <= sx <= 14:
                    col = spec.sec if (spec.tier >= 2 and y in (4, 5)) else pick_main(sx, y)
                    put(sx, y, col, dir_light(sx, y) * 0.90)
        # Collar
        for x in range(5, 11):
            put(x, 2, spec.sec, 1.06 if x < 8 else 0.92)
        put(6, 3, (30, 32, 38), 0.85)
        put(7, 3, (24, 26, 30), 0.78)
        put(8, 3, (24, 26, 30), 0.75)
        put(9, 3, (30, 32, 38), 0.80)
        # Center placket / zipper
        for y in range(4, bottom):
            if is_jkt:
                put(7, y, (34, 36, 42), 0.95)
                put(8, y, spec.sec, 0.90)
            else:
                put(7, y, spec.sec, 0.92 if y % 2 == 0 else 0.82)
        # Chest pockets
        for px in (5, 9):
            put(px, 6, spec.sec, 0.88)
            put(px + 1, 6, spec.sec, 0.82)
            put(px, 7, spec.sec, 1.04)
            put(px + 1, 7, spec.sec, 0.96)
        # Lower jacket pockets
        if is_jkt:
            for px in (5, 9):
                put(px, 11, spec.sec, 0.84)
                put(px + 1, 11, spec.sec, 0.78)
                put(px, 12, spec.sec, 0.98)
                put(px + 1, 12, spec.sec, 0.92)
        # Cuffs & hem
        for x in range(4, 12):
            put(x, bottom, spec.sec, 0.80)
        cuff_y = 10 if is_jkt else 9
        for sx in (1, 2, 13, 14):
            put(sx, cuff_y, spec.trim if spec.tier == 4 else spec.sec, 0.86)
        # Tactical shoulder reinforcement (LL2+)
        if spec.tier >= 2:
            for sx in (3, 4, 11, 12):
                put(sx, 3, spec.sec, 1.06 if sx < 8 else 0.92)
        # Faction sleeve patch (LL2+)
        if spec.patch is not None:
            put(13, 6, spec.patch, 1.08)
            put(13, 7, spec.patch, 0.94)
        # Elite signature trim (LL4)
        if spec.tier == 4 and spec.accent is not None:
            put(5, 2, spec.accent, 1.08)
            put(10, 2, spec.accent, 0.96)
            for y in range(5, bottom):
                put(4, y, spec.accent, 0.98)
                put(11, y, spec.accent, 0.86)
            put(5, 6, spec.accent, 1.05)
            put(10, 6, spec.accent, 0.95)
            put(7, 4, spec.accent, 1.12)
            put(7, 8, spec.accent, 1.02)
            put(7, 11, spec.accent, 0.94)
    else:
        # Pants silhouette: waistband row 2, legs rows 3..13
        for x in range(4, 12):
            put(x, 2, (34, 36, 42), 0.96)  # belt
        put(7, 2, (158, 164, 176), 1.08)  # buckle
        put(8, 2, (112, 118, 130), 0.96)
        for y in range(3, 14):
            if y <= 5:
                xs = range(4, 12)
            else:
                xs = (4, 5, 6, 9, 10, 11)
            for x in xs:
                col = pick_main(x, y)
                put(x, y, col, dir_light(x, y))
        # Fly & crotch seam
        put(7, 3, spec.sec, 0.82)
        put(7, 4, spec.sec, 0.78)
        put(8, 4, spec.sec, 0.72)
        # Cargo pockets on outer thighs
        for py in (6, 7):
            put(4, py, spec.sec, 1.04)
            put(11, py, spec.sec, 0.88)
        # Knee pads (stronger on LL2+)
        if spec.tier >= 2:
            for kx in (5, 6, 9, 10):
                put(kx, 9, spec.sec, 1.08 if kx < 8 else 0.92)
                put(kx, 10, spec.sec, 0.96 if kx < 8 else 0.84)
        else:
            put(5, 9, spec.sec, 0.96)
            put(10, 9, spec.sec, 0.86)
        # Hem cuffs
        for cx in (4, 5, 6, 9, 10, 11):
            put(cx, 13, spec.trim if spec.tier == 4 else spec.sec, 0.80)
        # Elite side stripes & knee trim (LL4)
        if spec.tier == 4 and spec.accent is not None:
            for y in range(3, 13):
                put(4, y, spec.accent, 0.98)
                put(11, y, spec.accent, 0.86)
            put(5, 9, spec.accent, 1.06)
            put(10, 9, spec.accent, 0.94)
            put(7, 2, spec.accent, 1.15)

    # 1px dark outline around the silhouette (matching OA icons.py)
    pad = np.pad(mask, 1, constant_values=False)
    dil = pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:]
    edge = dil & ~mask
    img[edge] = OUTLINE
    return img


# ---------------------------------------------------------------------------
# Write models, items, gun_part, item_weight, gun_parts.json, en_us.json
# ---------------------------------------------------------------------------
def base_model_for(spec: ClothingSpec) -> str:
    if spec.kind == "pants":
        return "combat_trousers"
    if spec.kind == "jacket":
        return "field_jacket"
    return "combat_shirt"


def write_json(path: Path, data: object, compact: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, separators=(",", ":") if compact else None, indent=None if compact else 2, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def save_png(path: Path, arr: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path, "PNG", optimize=True)


def generate_all(sheet_path: Path | None = None) -> None:
    cloth_arr = np.asarray(Image.open(CLOTH_PNG).convert("RGBA"))
    part_model_dir = ASSETS / "models/item/part"
    fac_tex_dir = ASSETS / "textures/item/faction"
    fac_icon_tex_dir = ASSETS / "textures/item/faction_icon"
    fac_model_dir = ASSETS / "models/item/faction"
    fac_icon_model_dir = ASSETS / "models/item/faction_icon"
    items_dir = ASSETS / "items"
    gun_part_dir = COMMON_DATA / "gun_part"

    uv_cache = {
        "combat_shirt": collect_uv_rects("combat_shirt", cloth_arr, "shirt"),
        "field_jacket": collect_uv_rects("field_jacket", cloth_arr, "jacket"),
        "combat_trousers": collect_uv_rects("combat_trousers", cloth_arr, "pants"),
    }
    for k, v in uv_cache.items():
        print(f"UV rects for {k}: {len(v)} cloth faces")

    base_items_cache = {
        "combat_shirt": json.loads((items_dir / "combat_shirt.json").read_text(encoding="utf-8")),
        "field_jacket": json.loads((items_dir / "field_jacket.json").read_text(encoding="utf-8")),
        "combat_trousers": json.loads((items_dir / "combat_trousers.json").read_text(encoding="utf-8")),
    }
    base_parts_cache = {
        "combat_shirt": json.loads((gun_part_dir / "combat_shirt.json").read_text(encoding="utf-8")),
        "field_jacket": json.loads((gun_part_dir / "field_jacket.json").read_text(encoding="utf-8")),
        "combat_trousers": json.loads((gun_part_dir / "combat_trousers.json").read_text(encoding="utf-8")),
    }

    icons_for_sheet: list[tuple[ClothingSpec, np.ndarray]] = []

    for spec in SPECS:
        base_name = base_model_for(spec)
        tex_id = f"oa:item/faction/{spec.id}"
        icon_tex_id = f"oa:item/faction_icon/{spec.id}"

        # 1. Bespoke 3D UV texture
        uv_tex = make_uv_texture(spec, cloth_arr, uv_cache[base_name])
        save_png(fac_tex_dir / f"{spec.id}.png", uv_tex)

        # 2. Crisp 16x16 pixel-art icon
        icon_arr = make_icon_16(spec)
        save_png(fac_icon_tex_dir / f"{spec.id}.png", icon_arr)
        icons_for_sheet.append((spec, icon_arr))

        # 3. 3D root & bone model JSONs
        base_part_info = base_items_cache[base_name]["model"]["parts"][f"oa:{base_name}"]
        bones_map: dict[str, str] = {}
        for suffix in ("", *[f"_{b}" for b in base_part_info["bones"]]):
            src = part_model_dir / f"{base_name}{suffix}.json"
            mdata = json.loads(src.read_text(encoding="utf-8"))
            mdata["textures"] = {"parts": tex_id, "particle": tex_id}
            write_json(fac_model_dir / f"{spec.id}{suffix}.json", mdata, compact=True)
        for b in base_part_info["bones"]:
            bones_map[b] = f"oa:item/faction/{spec.id}_{b}"

        # 4. Icon model JSON (flat 16x16 generated)
        write_json(fac_icon_model_dir / f"{spec.id}.json", {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": icon_tex_id},
        }, compact=True)

        # 5. Item definition JSON (select: GUI -> crisp icon, all else -> 3D worn/held assembled model)
        assembled = {
            "type": "oa:assembled",
            "root": f"oa:{spec.id}",
            "parts": {
                f"oa:{spec.id}": {
                    "model": f"oa:item/faction/{spec.id}",
                    "seam": base_part_info["seam"],
                    "bones": bones_map,
                }
            },
            "alone": [{
                "px": 32,
                "sheet": "oa:item/icon/clothes_32",
                "sprites": {f"oa:{spec.id}": [0]},
                "at": [16, 18],
            }],
        }
        write_json(items_dir / f"{spec.id}.json", {
            "model": {
                "type": "minecraft:select",
                "property": "minecraft:display_context",
                "cases": [{"when": "gui", "model": {"type": "minecraft:model", "model": f"oa:item/faction_icon/{spec.id}"}}],
                "fallback": assembled,
            }
        }, compact=True)

        # 6. gun_part JSON
        write_json(gun_part_dir / f"{spec.id}.json", base_parts_cache[base_name], compact=False)

        # 7. item_weight JSON
        write_json(WEIGHT_DIR / f"{spec.id}.json", {"weight": spec.weight}, compact=False)

    # 8. Update gun_parts.json idempotently
    gp_path = COMMON_DATA / "gun_parts.json"
    gp = json.loads(gp_path.read_text(encoding="utf-8"))
    existing = set(gp["parts"])
    added_parts = 0
    for spec in SPECS:
        oa_id = f"oa:{spec.id}"
        if oa_id not in existing:
            gp["parts"].append(oa_id)
            existing.add(oa_id)
            added_parts += 1
    write_json(gp_path, gp, compact=False)
    print(f"gun_parts.json: added {added_parts} (total {len(gp['parts'])})")

    # 9. Update en_us.json idempotently
    lang_path = ASSETS / "lang/en_us.json"
    lang = json.loads(lang_path.read_text(encoding="utf-8"))
    added_lang = 0
    for spec in SPECS:
        key = f"item.oa.{spec.id}"
        if lang.get(key) != spec.title:
            lang[key] = spec.title
            added_lang += 1
    write_json(lang_path, lang, compact=False)
    print(f"en_us.json: updated/added {added_lang} entries")

    # 10. Optional contact sheet preview (10 cols x 6 rows, 4x scaled icons on neutral slot gray)
    if sheet_path is not None:
        scale = 4
        cell = 16 * scale + 8
        cols, rows = 10, 6
        sheet = Image.new("RGBA", (cols * cell + 8, rows * cell + 8), (139, 139, 139, 255))
        for idx, (spec, arr) in enumerate(icons_for_sheet):
            # Row 0: LS shirts, Row 1: LS pants, Row 2: RZ shirts, Row 3: RZ pants, Row 4: KS shirts, Row 5: KS pants
            fac_idx = ("longstone", "rubezh", "kuroshio").index(spec.faction)
            is_pants = 1 if spec.kind == "pants" else 0
            r = fac_idx * 2 + is_pants
            # Sort within row by tier, then original order
            c = sum(1 for s, _ in icons_for_sheet[:idx] if s.faction == spec.faction and (s.kind == "pants") == bool(is_pants))
            im = Image.fromarray(arr).resize((16 * scale, 16 * scale), Image.NEAREST)
            sheet.alpha_composite(im, (c * cell + 8, r * cell + 8))
        sheet_path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sheet_path)
        print(f"Contact sheet saved to {sheet_path}")


if __name__ == "__main__":
    sheet_arg = None
    if "--sheet" in sys.argv:
        i = sys.argv.index("--sheet")
        sheet_arg = Path(sys.argv[i + 1])
    generate_all(sheet_arg)
