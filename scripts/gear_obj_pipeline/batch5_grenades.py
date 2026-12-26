"""Batch 5: Grenades & Flares (15 items / 30 models: held + _live) -> native neoforge:obj.

Cylindrical/faceted bodies, tapered necks, stamped spoons, safety pins & pull rings
(removed on _live variant), and distinct color bands on all 7 smoke canisters.

All brands strictly from BRANDS.md Section 2 (Active Armor/Gear/Tactical Brands).
"""
from __future__ import annotations

import math

from gear_obj_pipeline.mesh import GearMesh


def _add_fuze(m: GearMesh, y: float, lever_out: float, lever_low: float, live: bool = False) -> None:
    """Standard spoon/pin grenade fuze assembly standing at height y."""
    # Threaded neck + striker body + cap
    m.add_cylinder("blade_steel", (0, y - 0.15, 0), (0, y + 0.52, 0), 0.72, 0.78, segs=8)
    m.add_cylinder("anodized_gunmetal", (0, y + 0.45, 0), (0, y + 1.48, 0), 0.94, 0.88, segs=8)
    m.add_cylinder("blade_steel", (0, y + 1.44, 0), (0, y + 1.78, 0), 0.50, 0.42, segs=8)
    # Stamped curved safety lever/spoon running down front (-Z)
    spoon_pts = [
        (0.0, y + 1.56, 0.55),
        (0.0, y + 1.62, -lever_out + 0.35),
        (0.0, y + 1.15, -lever_out + 0.08),
        (0.0, (y + lever_low) * 0.52, -lever_out - 0.04),
        (0.0, lever_low + 0.25, -lever_out + 0.04),
        (0.0, lever_low - 0.15, -lever_out + 0.18),
    ]
    m.add_curved_ribbon("spoon_steel", spoon_pts, half_width=0.46, thickness=0.16, fixed_side=(1, 0, 0), uv_scale=0.18)
    if not live:
        # Safety cotter pin + pull ring (removed on _live)
        m.add_cylinder("blade_steel", (-1.15, y + 0.96, 0.0), (1.58, y + 0.96, 0.0), 0.11, 0.11, segs=5)
        cy, cz = y + 0.08, 0.0
        r_maj, r_min = 0.88, 0.10
        segs, tsegs = 10, 4
        rings = []
        for i in range(segs):
            th = 2.0 * math.pi * i / segs
            ct, st = math.cos(th), math.sin(th)
            rings.append([(1.54 + r_min * math.sin(2.0 * math.pi * j / tsegs),
                           cy + (r_maj + r_min * math.cos(2.0 * math.pi * j / tsegs)) * st,
                           cz + (r_maj + r_min * math.cos(2.0 * math.pi * j / tsegs)) * ct) for j in range(tsegs)])
        raw = []
        for i in range(segs):
            ni = (i + 1) % segs
            for j in range(tsegs):
                nj = (j + 1) % tsegs
                raw.append((rings[i][j], rings[ni][j], rings[ni][nj]))
                raw.append((rings[i][j], rings[ni][nj], rings[i][nj]))
        m._add_solid_tris("body", "brass_shell", raw, uv_scale=0.22, check_vol=False)


def _add_egg_body(m: GearMesh, mat_body: str, mat_band: str, mat_bot: str, scale: float = 1.0, segs: int = 10) -> None:
    """Faceted ovoid grenade body with yellow/color identification band."""
    profile = [
        (0.00, 0.98),
        (0.35, 1.55),
        (1.05, 2.15),
        (2.35, 2.40),
        (3.45, 2.15),
        (4.15, 1.55),
        (4.60, 0.92),
    ]
    rings = []
    for py, pr in profile:
        y, r = py * scale, pr * scale
        rings.append([(math.cos(2 * math.pi * i / segs) * r, y, math.sin(2 * math.pi * i / segs) * r) for i in range(segs)])
    m.add_loft(mat_body, rings, uv_scale=0.14)
    # Crimped base cap
    m.add_cylinder(mat_bot, (0, 0.0, 0), (0, 0.34 * scale, 0), 0.98 * scale, 1.08 * scale, segs=segs)
    # Identification band (same angular basis as body so it wraps cleanly flush)
    r_bot = 2.41 * scale
    r_top = 2.37 * scale
    b0 = [(math.cos(2 * math.pi * i / segs) * r_bot, 2.68 * scale, math.sin(2 * math.pi * i / segs) * r_bot) for i in range(segs)]
    b1 = [(math.cos(2 * math.pi * i / segs) * r_top, 3.04 * scale, math.sin(2 * math.pi * i / segs) * r_top) for i in range(segs)]
    m.add_loft(mat_band, [b0, b1], uv_scale=0.14)


def _make_frag(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_frag_live" if live else "grenade_frag")
    _add_egg_body(m, "olive_drab", "mark_yellow", "olive_drab_dark", scale=1.0, segs=10)
    _add_fuze(m, 4.60, 2.75, 1.85, live=live)
    return m


def _make_mini(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_mini_live" if live else "grenade_mini")
    _add_egg_body(m, "rubber_matte", "mark_yellow", "anodized_dark", scale=0.74, segs=10)
    _add_fuze(m, 3.40, 2.10, 1.30, live=live)
    return m


def _make_heavy(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_heavy_live" if live else "grenade_heavy")
    # Turned wooden stick handle with metal ferrules
    m.add_cylinder("wood_walnut", (0, 0.0, 0), (0, 7.25, 0), 0.74, 0.78, segs=8)
    m.add_cylinder("anodized_gunmetal", (0, 0.0, 0), (0, 0.72, 0), 0.96, 0.92, segs=8)
    m.add_cylinder("anodized_gunmetal", (0, 6.72, 0), (0, 7.35, 0), 0.94, 1.02, segs=8)
    # Heavy cylindrical charge canister
    m.add_cylinder("olive_drab_dark", (0, 7.05, 0), (0, 7.55, 0), 2.14, 2.14, segs=10)
    m.add_cylinder("olive_drab", (0, 7.45, 0), (0, 11.45, 0), 2.02, 2.02, segs=10)
    m.add_cylinder("olive_drab_dark", (0, 11.35, 0), (0, 11.92, 0), 2.14, 2.00, segs=10)
    m.add_cylinder("mark_yellow", (0, 9.85, 0), (0, 10.25, 0), 2.08, 2.08, segs=10)
    _add_fuze(m, 11.90, 2.42, 8.95, live=live)
    return m


def _make_impact(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_impact_live" if live else "grenade_impact")
    _add_egg_body(m, "anodized_gunmetal", "mark_red", "anodized_dark", scale=0.98, segs=10)
    # Ribbed grip bands
    for ry in (1.20, 3.25):
        m.add_cylinder("anodized_dark", (0, ry, 0), (0, ry + 0.30, 0), 2.15, 2.15, segs=10)
    _add_fuze(m, 4.55, 2.38, 1.65, live=live)
    return m


def _make_flash(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_flash_live" if live else "grenade_flash")
    # Faceted flashbang canister with crimped end caps & vent ports
    m.add_cylinder("anodized_gunmetal", (0, 0.0, 0), (0, 0.72, 0), 1.96, 1.92, segs=10)
    m.add_cylinder("anodized_dark", (0, 0.65, 0), (0, 6.18, 0), 1.72, 1.72, segs=10)
    m.add_cylinder("anodized_gunmetal", (0, 6.10, 0), (0, 6.82, 0), 1.96, 1.88, segs=10)
    # High-vis amber band near top
    m.add_cylinder("amber_tag", (0, 5.25, 0), (0, 5.58, 0), 1.77, 1.77, segs=10)
    # Recessed black vent slots around perimeter (4 radial sides)
    for ang_deg in (0, 90, 180, 270):
        rad = math.radians(ang_deg)
        cx, cz = math.cos(rad) * 1.72, math.sin(rad) * 1.72
        for vy in (1.35, 2.75, 4.15):
            m.add_box("rubber_matte", cx - 0.24, vy, cz - 0.24, cx + 0.24, vy + 0.78, cz + 0.24)
    _add_fuze(m, 6.80, 2.35, 3.20, live=live)
    return m


def _make_smoke(color: str, live: bool = False) -> GearMesh:
    name = f"grenade_smoke_{color}_live" if live else f"grenade_smoke_{color}"
    m = GearMesh(name)
    mat_band = f"smoke_{color}"
    m.add_cylinder("olive_drab_dark", (0, 0.0, 0), (0, 0.52, 0), 2.10, 2.08, segs=10)
    m.add_cylinder("olive_drab", (0, 0.48, 0), (0, 7.05, 0), 1.96, 1.96, segs=10)
    # Distinct bold color band + painted top cap
    m.add_cylinder(mat_band, (0, 4.55, 0), (0, 5.75, 0), 2.02, 2.02, segs=10)
    m.add_cylinder(mat_band, (0, 6.98, 0), (0, 7.62, 0), 2.12, 2.02, segs=10)
    # 4 top gas emission ports
    for sx in (-1.15, 1.15):
        for sz in (-0.95, 0.95):
            m.add_cylinder("rubber_matte", (sx, 7.56, sz), (sx, 7.68, sz), 0.28, 0.28, segs=6)
    _add_fuze(m, 7.60, 2.48, 3.40, live=live)
    return m


def _make_ir_flare(live: bool = False) -> GearMesh:
    m = GearMesh("grenade_ir_flare_live" if live else "grenade_ir_flare")
    m.add_cylinder("anodized_dark", (0, 0.0, 0), (0, 0.55, 0), 1.02, 0.98, segs=8)
    m.add_cylinder("anodized_gunmetal", (0, 0.50, 0), (0, 7.35, 0), 0.86, 0.86, segs=8)
    m.add_cylinder("flare_white", (0, 2.40, 0), (0, 6.20, 0), 0.94, 0.94, segs=8)
    m.add_cylinder("rubber_matte", (0, 1.62, 0), (0, 2.12, 0), 1.00, 1.00, segs=8)
    m.add_cylinder("rubber_matte", (0, 7.30, 0), (0, 7.90, 0), 1.02, 0.96, segs=8)
    _add_fuze(m, 7.90, 1.48, 3.40, live=live)
    return m


def _make_flare(name_base: str, mat_body: str, live: bool = False) -> GearMesh:
    m = GearMesh(f"{name_base}_live" if live else name_base)
    m.add_cylinder("brass_shell", (0, 0.0, 0), (0, 0.62, 0), 1.05, 1.02, segs=8)
    m.add_cylinder(mat_body, (0, 0.58, 0), (0, 6.45, 0), 0.90, 0.90, segs=8)
    m.add_cylinder("rubber_matte", (0, 6.40, 0), (0, 7.02, 0), 0.98, 0.92, segs=8)
    _add_fuze(m, 7.00, 1.48, 3.00, live=live)
    return m


def _smoke_entry(color: str) -> dict:
    title = color.capitalize()
    return {
        "id": f"grenade_smoke_{color}",
        "brand": "Bastion Works",
        "name": f"{title} Smoke Grenade",
        "slot": "smoke",
        "weight": 0.54,
        "builder": lambda c=color: _make_smoke(c, False),
        "builder_live": lambda c=color: _make_smoke(c, True),
    }


ITEMS = [
    {"id": "grenade_frag",            "brand": "Orel Defense",     "name": "Frag Grenade",              "slot": "ordnance", "weight": 0.40, "builder": lambda: _make_frag(False), "builder_live": lambda: _make_frag(True)},
    {"id": "grenade_mini",            "brand": "Orel Defense",     "name": "Mini Frag Grenade",         "slot": "ordnance", "weight": 0.24, "builder": lambda: _make_mini(False), "builder_live": lambda: _make_mini(True)},
    {"id": "grenade_heavy",           "brand": "Orel Defense",     "name": "Heavy Stick Grenade",       "slot": "ordnance", "weight": 0.85, "builder": lambda: _make_heavy(False), "builder_live": lambda: _make_heavy(True)},
    {"id": "grenade_impact",          "brand": "Bastion Works",    "name": "Impact Grenade",            "slot": "ordnance", "weight": 0.42, "builder": lambda: _make_impact(False), "builder_live": lambda: _make_impact(True)},
    {"id": "grenade_flash",           "brand": "Bastion Works",    "name": "Flashbang",                 "slot": "tactical", "weight": 0.36, "builder": lambda: _make_flash(False), "builder_live": lambda: _make_flash(True)},
    {"id": "grenade_ir_flare",        "brand": "Skylight Electro", "name": "IR Flare",                  "slot": "flare",    "weight": 0.22, "builder": lambda: _make_ir_flare(False), "builder_live": lambda: _make_ir_flare(True)},
    {"id": "grenade_road_flare",      "brand": "Bastion Works",    "name": "Road Flare",                "slot": "flare",    "weight": 0.28, "builder": lambda: _make_flare("grenade_road_flare", "mark_red", False), "builder_live": lambda: _make_flare("grenade_road_flare", "mark_red", True)},
    {"id": "grenade_parachute_flare", "brand": "Bastion Works",    "name": "Parachute Flare Cartridge", "slot": "flare",    "weight": 0.32, "builder": lambda: _make_flare("grenade_parachute_flare", "mark_yellow", False), "builder_live": lambda: _make_flare("grenade_parachute_flare", "mark_yellow", True)},
    *[_smoke_entry(c) for c in ("blue", "green", "orange", "purple", "red", "white", "yellow")],
]
