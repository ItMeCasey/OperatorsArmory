"""Batch 3: Chest Rigs (bone-split front/rear/straps), Backpacks (bone-split), & Secure Containers.

All brands strictly from BRANDS.md Section 2 (Active Rigs/Packs/Load-Bearing Brands):
  - Redwood Nylon, Seam & Steel, Vektora, Kestrel Tactical
  - Northline Pack Co., Harborline, Bulwark Foundry
"""
from __future__ import annotations

from gear_obj_pipeline.mesh import GearMesh


def _rig_harness(m: GearMesh, web_mat: str, x: float = 2.42, hw: float = 0.50):
    """Add H-harness split cleanly across front, rear, and straps bones with Z-overlap."""
    for side in (-1, 1):
        # Front strap segment
        m.add_box(web_mat, side * x - hw, 0.15, -2.86, side * x + hw, 6.26, -2.42, bone="front")
        m.add_box("anodized_gunmetal", side * x - hw - 0.08, 1.85, -3.02, side * x + hw + 0.08, 2.55, -2.38, bone="front")
        # Rear strap segment
        m.add_box(web_mat, side * x - hw, -2.75, 2.42, side * x + hw, 6.26, 2.78, bone="rear")
        # Shoulder bridge (straps bone stretches dynamically for Thick.of())
        m.add_box(web_mat, side * x - hw, 6.18, -2.65, side * x + hw, 6.54, 2.65, bone="straps")
        # Side waist bridge
        xs0, xs1 = min(side * 4.14, side * 4.44), max(side * 4.14, side * 4.44)
        m.add_box(web_mat, xs0, -3.18, -2.65, xs1, -2.42, 2.65, bone="straps")

    # Rear H-cross & waist buckle
    m.add_box(web_mat, -2.38, 3.25, 2.42, 2.38, 3.95, 2.74, bone="rear")
    m.add_box(web_mat, -4.32, -3.18, 2.44, 4.32, -2.42, 2.74, bone="rear")
    m.add_box("anodized_gunmetal", -0.66, -3.32, 2.68, 0.66, -2.28, 2.98, bone="rear")


def _rig_placard(m: GearMesh, body_mat: str):
    placard_xy = [
        (-4.15, -3.75), (4.15, -3.75),
        (4.32, -0.85), (3.45, 0.45),
        (-3.45, 0.45), (-4.32, -0.85),
    ]
    m.add_prism_z(body_mat, placard_xy, -2.85, -2.20, bone="front")


def _add_mag_shingle(m: GearMesh, cx: float, mat: str, hw: float = 0.76, tall: float = 3.30):
    m.add_oct_box(mat, cx - hw, -3.65, -3.95, cx + hw, -3.65 + tall, -2.82, c=0.26, bone="front")
    m.add_box("cordura_charcoal", cx - hw * 0.72, -3.65 + tall - 0.08, -3.72, cx + hw * 0.72, -3.65 + tall + 0.92, -3.06, bone="front")


def _add_flap_pouch(m: GearMesh, cx: float, y0: float, hw: float, h: float, d: float, mat: str, web_mat: str):
    m.add_oct_box(mat, cx - hw, y0, -2.82 - d, cx + hw, y0 + h, -2.76, c=0.24, bone="front")
    m.add_box(web_mat, cx - hw * 0.88, y0 + h * 0.58, -2.92 - d, cx + hw * 0.88, y0 + h + 0.08, -2.82, bone="front")


# --- Chest Rigs (6, bone-split) ---
def build_light_rig():
    m = GearMesh("light_rig")
    _rig_harness(m, "webbing_coyote")
    _rig_placard(m, "cordura_coyote_dark")
    for cx in (-1.75, 0.0, 1.75):
        _add_mag_shingle(m, cx, "cordura_coyote")
    _add_flap_pouch(m, -3.55, -3.60, 0.82, 3.10, 1.15, "cordura_olive", "webbing_olive")
    _add_flap_pouch(m, 3.45, -3.45, 0.74, 3.15, 1.12, "cordura_olive_dark", "webbing_olive")
    m.add_cylinder("rubber_matte", (3.65, 0.70, -3.22), (3.82, 4.45, -3.15), 0.14, 0.08, segs=4, bone="front", cap0=False)
    return m


def build_assault_rig():
    m = GearMesh("assault_rig")
    _rig_harness(m, "webbing_ranger", x=2.85)
    _rig_placard(m, "cordura_ranger_dark")
    for cx in (-2.40, -0.80, 0.80, 2.40):
        _add_mag_shingle(m, cx, "cordura_ranger", hw=0.70)
    m.add_box("cordura_ranger", -3.45, 0.35, -2.95, 3.45, 3.25, -2.42, bone="front")
    _add_flap_pouch(m, -1.65, 0.85, 1.25, 2.15, 0.85, "cordura_ranger_dark", "webbing_ranger")
    _add_flap_pouch(m, 1.65, 0.85, 1.25, 2.15, 0.85, "cordura_ranger_dark", "webbing_ranger")
    m.add_box("cordura_charcoal", -3.55, 1.35, -3.65, -2.72, 3.95, -2.85, bone="front")
    m.add_cylinder("rubber_matte", (-3.15, 3.95, -3.25), (-3.25, 6.45, -3.18), 0.13, 0.08, segs=4, bone="front", cap0=False)
    return m


def build_shell_rig():
    m = GearMesh("shell_rig")
    _rig_harness(m, "webbing_coyote", x=2.75)
    _rig_placard(m, "cordura_coyote_dark")
    for i, cx in enumerate((-2.75, -0.92, 0.92, 2.75)):
        col = "shell_blue" if i == 2 else "shell_red"
        m.add_box("cordura_coyote", cx - 0.72, -1.55, -3.05, cx + 0.72, 0.45, -2.78, bone="front")
        for s in (-0.42, 0.0, 0.42):
            m.add_cylinder(col, (cx + s, -1.35, -3.18), (cx + s, 0.25, -3.18), 0.20, 0.20, segs=6, bone="front", end_mat="brass_shell")
    _add_flap_pouch(m, -2.15, -3.75, 1.45, 2.05, 1.15, "cordura_coyote", "webbing_coyote")
    _add_flap_pouch(m, 2.15, -3.75, 1.45, 2.05, 1.15, "cordura_coyote", "webbing_coyote")
    return m


def build_gunner_rig():
    m = GearMesh("gunner_rig")
    _rig_harness(m, "webbing_ranger", x=2.55, hw=0.62)
    _rig_placard(m, "cordura_ranger_dark")
    for cx in (-2.75, 0.0, 2.75):
        _add_flap_pouch(m, cx, -3.85, 1.24, 4.15, 1.62, "cordura_ranger", "webbing_ranger")
    _add_flap_pouch(m, -1.55, 0.65, 1.15, 2.05, 0.78, "cordura_ranger_dark", "webbing_ranger")
    _add_flap_pouch(m, 1.55, 0.65, 1.15, 2.05, 0.78, "cordura_ranger_dark", "webbing_ranger")
    return m


def build_smuggler_rig():
    m = GearMesh("smuggler_rig")
    _rig_harness(m, "webbing_coyote")
    _rig_placard(m, "cordura_coyote_dark")
    for cx in (-2.40, -0.80, 0.80, 2.40):
        _add_mag_shingle(m, cx, "cordura_coyote", hw=0.70)
    for cx in (-2.55, 0.0, 2.55):
        _add_flap_pouch(m, cx, 0.65, 1.08, 2.25, 0.88, "cordura_coyote", "webbing_coyote")
    return m


def build_marksman_rig():
    m = GearMesh("marksman_rig")
    _rig_harness(m, "webbing_coyote")
    _rig_placard(m, "cordura_khaki")
    for cx in (-3.35, -2.0, -0.67, 0.67, 2.0, 3.35):
        _add_mag_shingle(m, cx, "cordura_khaki", hw=0.54, tall=3.05)
    _add_flap_pouch(m, 0.0, 0.65, 2.15, 2.05, 0.72, "cordura_coyote_dark", "webbing_coyote")
    return m


# --- Backpacks (6, bone-split) ---
def _pack_ring(w_bot, w_top, y_bot, y_top, z, ch=0.55):
    return [
        (-w_bot + ch, y_bot, z), (w_bot - ch, y_bot, z),
        (w_bot, y_bot + ch, z), (w_top, y_top - ch, z),
        (w_top - ch, y_top, z), (-w_top + ch, y_top, z),
        (-w_top, y_top - ch, z), (-w_bot, y_bot + ch, z),
    ]


def _pack_straps(m: GearMesh, strap_mat: str, web_mat: str, x: float = 2.95, low: float = -2.45):
    for side in (-1, 1):
        sx = side * x
        m.add_box(strap_mat, sx - 0.68, low, -2.74, sx + 0.68, 6.26, -2.36, bone="front")
        m.add_box(strap_mat, sx - 0.68, 6.18, -2.62, sx + 0.68, 6.56, 2.68, bone="straps")
        m.add_box(web_mat, min(side * 4.18, side * 4.44), low, -2.60, max(side * 4.18, side * 4.44), low + 0.75, 2.65, bone="straps")
    m.add_box(web_mat, -x, 2.55, -2.80, x, 3.10, -2.46, bone="front")
    m.add_box("anodized_dark", -0.56, 2.46, -2.90, 0.56, 3.18, -2.42, bone="front")


def build_sling_bag():
    m = GearMesh("sling_bag")
    # Cross-body single strap
    m.add_curved_ribbon("webbing_coyote", [(-3.35, 6.20, -2.56), (0.0, 1.25, -2.68), (3.45, -3.55, -2.56)], half_width=0.58, thickness=0.28, bone="front")
    m.add_box("webbing_coyote", -3.95, 6.15, -2.60, -2.75, 6.52, 2.65, bone="straps")
    m.add_box("webbing_coyote", 4.12, -3.75, -2.60, 4.44, -2.85, 2.65, bone="straps")
    r0 = _pack_ring(2.65, 2.25, -3.85, 3.85, 2.35, ch=0.42)
    r1 = _pack_ring(2.75, 2.35, -3.75, 3.95, 4.55, ch=0.52)
    m.add_loft("cordura_slate", [r0, r1], bone="rear", uv_scale=0.12)
    m.add_oct_box("cordura_charcoal", -2.05, -3.15, 4.45, 2.05, 0.85, 5.45, c=0.30, bone="rear", taper_dir="+z")
    return m


def build_day_pack():
    m = GearMesh("day_pack")
    _pack_straps(m, "rubber_matte", "webbing_navy", x=2.75)
    r0 = _pack_ring(3.45, 3.05, -4.45, 4.65, 2.30, ch=0.48)
    r1 = _pack_ring(3.55, 3.15, -4.35, 4.75, 5.45, ch=0.60)
    r2 = _pack_ring(3.05, 2.65, -3.85, 4.15, 6.15, ch=0.58)
    m.add_loft("cordura_navy", [r0, r1, r2], bone="rear", uv_scale=0.11)
    m.add_box("webbing_navy", -1.25, 4.65, 3.35, 1.25, 5.20, 3.95, bone="rear")
    m.add_oct_box("cordura_charcoal", -2.55, -3.75, 5.95, 2.55, 0.95, 6.95, c=0.38, bone="rear", taper_dir="+z")
    return m


def build_assault_pack():
    m = GearMesh("assault_pack")
    _pack_straps(m, "rubber_matte", "webbing_olive", x=2.95)
    r0 = _pack_ring(3.95, 3.65, -4.85, 5.10, 2.25, ch=0.50)
    r1 = _pack_ring(4.15, 3.78, -4.65, 5.28, 5.25, ch=0.65)
    r2 = _pack_ring(3.65, 3.25, -4.15, 4.75, 6.25, ch=0.65)
    m.add_loft("cordura_olive", [r0, r1, r2], bone="rear", uv_scale=0.10)
    m.add_box("webbing_olive", -1.45, 5.15, 3.55, 1.45, 5.75, 4.15, bone="rear")
    m.add_oct_box("cordura_coyote", -2.95, -4.15, 6.08, 2.95, 2.15, 7.12, c=0.45, bone="rear", taper_dir="+z")
    ap_z = 7.13
    a, b, c, d = (-2.65, -3.85, ap_z), (2.65, -3.85, ap_z), (2.65, 1.85, ap_z), (-2.65, 1.85, ap_z)
    m.add_oriented_tri("rear", "admin_pocket_coyote", a, b, c, (0, 0, 1), custom_uv=[(0, 0), (1, 0), (1, 1)])
    m.add_oriented_tri("rear", "admin_pocket_coyote", a, c, d, (0, 0, 1), custom_uv=[(0, 0), (1, 1), (0, 1)])
    m.add_box("velcro_coyote", -1.70, -1.05, 7.10, 1.70, -0.05, 7.22, bone="rear")
    for side in (-1, 1):
        x0, x1 = min(side * 3.92, side * 5.08), max(side * 3.92, side * 5.08)
        m.add_oct_box("cordura_olive_dark", x0, -4.10, 3.15, x1, 0.85, 5.55, c=0.38, bone="rear", taper_dir="+z")
    return m


def build_radio_pack():
    m = GearMesh("radio_pack")
    _pack_straps(m, "webbing_ranger", "webbing_ranger", x=2.75)
    m.add_oct_box("cordura_olive", -3.15, -4.05, 2.35, 3.15, 3.95, 5.45, c=0.36, bone="rear", taper_dir="+z")
    m.add_box("anodized_dark", -3.22, 3.65, 2.30, 3.22, 4.25, 5.52, bone="rear")
    m.add_box("cordura_olive_dark", -2.25, -2.05, 5.38, -0.75, 1.25, 6.12, bone="rear")
    m.add_box("cordura_olive_dark", 0.75, -2.05, 5.38, 2.25, 1.25, 6.12, bone="rear")
    # Tall whip antenna
    m.add_cylinder("anodized_gunmetal", (2.35, 4.15, 4.25), (2.35, 4.95, 4.25), 0.36, 0.28, segs=6, bone="rear")
    m.add_cylinder("rubber_matte", (2.35, 4.90, 4.25), (2.35, 11.20, 4.25), 0.14, 0.08, segs=4, bone="rear", cap0=False)
    return m


def build_field_rucksack():
    m = GearMesh("field_rucksack")
    _pack_straps(m, "rubber_matte", "webbing_coyote", x=3.05, low=-3.65)
    r0 = _pack_ring(4.35, 3.95, -5.65, 5.85, 2.45, ch=0.58)
    r1 = _pack_ring(4.55, 4.15, -5.45, 6.05, 6.55, ch=0.72)
    r2 = _pack_ring(3.95, 3.55, -4.85, 5.45, 7.35, ch=0.68)
    m.add_loft("cordura_coyote", [r0, r1, r2], bone="rear", uv_scale=0.10)
    # Floating top lid
    m.add_oct_box("cordura_coyote_dark", -4.45, 5.55, 2.85, 4.45, 7.25, 7.55, c=0.45, bone="rear", taper_dir="+z")
    # Rear bellows pocket
    m.add_oct_box("cordura_coyote_dark", -3.25, -4.95, 7.05, 3.25, 0.85, 8.65, c=0.42, bone="rear", taper_dir="+z")
    # Side sustainment pouches
    for side in (-1, 1):
        x0, x1 = min(side * 4.35, side * 5.85), max(side * 4.35, side * 5.85)
        m.add_oct_box("cordura_coyote_dark", x0, -4.95, 3.25, x1, 1.25, 6.55, c=0.40, bone="rear", taper_dir="+z")
    # Bottom bedroll cylinder
    m.add_cylinder("cordura_olive", (-4.65, -7.25, 4.85), (4.65, -7.25, 4.85), 1.35, 1.35, segs=8, bone="rear")
    return m


def build_expedition_pack():
    m = GearMesh("expedition_pack")
    _pack_straps(m, "rubber_matte", "webbing_ranger", x=3.15, low=-4.05)
    # External aluminum frame bars
    for side in (-1, 1):
        m.add_box("anodized_gunmetal", side * 4.45 - 0.24, -7.65, 2.55, side * 4.45 + 0.24, 8.55, 3.05, bone="rear")
    m.add_box("anodized_gunmetal", -4.65, 8.15, 2.55, 4.65, 8.65, 3.05, bone="rear")
    m.add_box("anodized_gunmetal", -4.65, -7.85, 2.55, 4.65, -7.35, 3.05, bone="rear")
    r0 = _pack_ring(4.65, 4.25, -6.25, 6.55, 2.85, ch=0.62)
    r1 = _pack_ring(4.85, 4.45, -6.05, 6.75, 7.15, ch=0.75)
    r2 = _pack_ring(4.25, 3.85, -5.45, 6.15, 8.05, ch=0.72)
    m.add_loft("cordura_ranger", [r0, r1, r2], bone="rear", uv_scale=0.10)
    m.add_oct_box("cordura_ranger_dark", -3.55, -5.45, 7.85, 3.55, 1.25, 9.45, c=0.45, bone="rear", taper_dir="+z")
    m.add_oct_box("cordura_ranger_dark", -3.35, 1.85, 7.85, 3.35, 5.65, 9.05, c=0.40, bone="rear", taper_dir="+z")
    # Top sleeping mat + bottom bedroll
    m.add_cylinder("cordura_coyote", (-4.45, 9.15, 5.15), (4.45, 9.15, 5.15), 1.15, 1.15, segs=8, bone="rear")
    m.add_cylinder("cordura_olive", (-4.85, -8.35, 5.15), (4.85, -8.35, 5.15), 1.38, 1.38, segs=8, bone="rear")
    return m


# --- Secure Containers (3) ---
def build_secure_pouch():
    m = GearMesh("secure_pouch")
    m.add_chamfer_box("cordura_slate", -2.60, 0.0, -0.95, 2.60, 4.05, 0.95, c=0.35)
    m.add_box("anodized_dark", -2.68, 0.0, -1.02, 2.68, 0.45, 1.02)
    m.add_box("zip_metal", -2.35, 2.95, -1.06, 2.35, 3.25, 1.06)
    m.add_box("amber_tag", -1.15, 1.15, -1.08, 1.15, 2.15, -0.92)
    return m


def build_secure_case():
    m = GearMesh("secure_case")
    m.add_chamfer_box("anodized_gunmetal", -3.60, 0.0, -2.40, 3.60, 3.75, 2.40, c=0.40)
    m.add_box("rubber_matte", -3.68, 1.90, -2.48, 3.68, 2.35, 2.48)
    for side in (-1, 1):
        m.add_box("zip_metal", side * 2.35 - 0.48, 1.25, -2.72, side * 2.35 + 0.48, 2.95, -2.36)
    m.add_box("rubber_matte", -1.25, 2.45, -3.15, 1.25, 2.85, -2.75)
    return m


def build_secure_container():
    m = GearMesh("secure_container")
    m.add_chamfer_box("anodized_dark", -4.20, 0.25, -2.90, 4.20, 6.10, 2.90, c=0.48)
    m.add_box("anodized_gunmetal", -4.32, 4.10, -3.02, 4.32, 4.60, 3.02)
    for side in (-1, 1):
        m.add_box("zip_metal", side * 2.65 - 0.46, 3.40, -3.28, side * 2.65 + 0.46, 5.40, -2.85)
    m.add_box("amber_tag", -1.35, 1.40, -3.18, 1.35, 3.85, -2.82)
    m.add_box("rubber_matte", -1.65, 6.85, -0.35, 1.65, 7.25, 0.35)
    for side in (-1, 1):
        m.add_box("zip_metal", side * 1.55 - 0.22, 6.05, -0.30, side * 1.55 + 0.22, 7.20, 0.30)
    return m


ITEMS = [
    # Chest Rigs (6, bone-split)
    {"id": "light_rig",        "brand": "Redwood Nylon",    "name": "Light H-Harness Rig",      "slot": "RIG",    "builder": build_light_rig},
    {"id": "assault_rig",      "brand": "Redwood Nylon",    "name": "Assault Chest Rig",        "slot": "RIG",    "builder": build_assault_rig},
    {"id": "shell_rig",        "brand": "Seam & Steel",     "name": "Shotgunner's Shell Rig",   "slot": "RIG",    "builder": build_shell_rig},
    {"id": "gunner_rig",       "brand": "Seam & Steel",     "name": "Machine Gunner's Rig",     "slot": "RIG",    "builder": build_gunner_rig},
    {"id": "smuggler_rig",     "brand": "Vektora",          "name": "Smuggler's Chest Rig",     "slot": "RIG",    "builder": build_smuggler_rig},
    {"id": "marksman_rig",     "brand": "Kestrel Tactical", "name": "Marksman's 6-Mag Rig",     "slot": "RIG",    "builder": build_marksman_rig},
    # Backpacks (6, bone-split)
    {"id": "sling_bag",        "brand": "Harborline",       "name": "Cross-Body Sling Bag",     "slot": "BACK",   "builder": build_sling_bag},
    {"id": "day_pack",         "brand": "Northline Pack Co.","name": "Tactical Day Pack",       "slot": "BACK",   "builder": build_day_pack},
    {"id": "assault_pack",     "brand": "Northline Pack Co.","name": "27L Assault Pack",        "slot": "BACK",   "builder": build_assault_pack},
    {"id": "radio_pack",       "brand": "Vektora",          "name": "Field Radio Pack",         "slot": "BACK",   "builder": build_radio_pack},
    {"id": "field_rucksack",   "brand": "Northline Pack Co.","name": "Framed Field Rucksack",   "slot": "BACK",   "builder": build_field_rucksack},
    {"id": "expedition_pack",  "brand": "Northline Pack Co.","name": "External-Frame Pack",     "slot": "BACK",   "builder": build_expedition_pack},
    # Secure Containers (3)
    {"id": "secure_pouch",     "brand": "Harborline",       "name": "Sealed Secure Pouch",      "slot": "SECURE", "builder": build_secure_pouch},
    {"id": "secure_case",      "brand": "Harborline",       "name": "Latched Secure Case",      "slot": "SECURE", "builder": build_secure_case},
    {"id": "secure_container", "brand": "Bulwark Foundry",  "name": "Armored Secure Container", "slot": "SECURE", "builder": build_secure_container},
]
