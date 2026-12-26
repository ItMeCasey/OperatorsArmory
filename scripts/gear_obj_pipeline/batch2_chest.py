"""Batch 2: Vests, Plate Carriers, Armored Rigs, Plates, Side Plates, Add-ons & Pouches.

All brands strictly from BRANDS.md Section 2 (Active Armor/Gear Brands):
  - Bastion Works, Kestrel Tactical, Orel Defense, Kurogane Gear, Bulwark Foundry
  - Redwood Nylon, Seam & Steel
"""
from __future__ import annotations

from gear_obj_pipeline.mesh import GearMesh


def _sapi_carrier(
    name: str,
    body_mat: str,
    dark_mat: str,
    web_mat: str,
    velcro_mat: str | None = None,
    pouch_mat: str | None = None,
    mag_count: int = 0,
    side_grenades: bool = False,
    admin_panel: bool = True,
    heavy_collar: bool = False,
    groin_flap: bool = False,
    wide_cummerbund: bool = True,
    belly_coverage: float = -4.25,
    plate_thick: float = 1.15,
    rear_pouch: bool = False,
    radio_on_chest: bool = False,
    slick: bool = False,
):
    m = GearMesh(name)
    z_f0, z_f1 = -(2.05 + plate_thick), -2.05
    z_b0, z_b1 = 2.05, 2.05 + plate_thick

    sapi_xy = [
        (-3.82, belly_coverage), (3.82, belly_coverage),
        (4.02, belly_coverage + 1.20), (4.02, 3.15),
        (2.85, 5.55), (-2.85, 5.55),
        (-4.02, 3.15), (-4.02, belly_coverage + 1.20),
    ]
    m.add_prism_z(body_mat, sapi_xy, z_f0, z_f1, uv_scale=0.14)
    m.add_prism_z(body_mat, sapi_xy, z_b0, z_b1, uv_scale=0.14)

    # Drag handle on upper back
    m.add_box(web_mat, -1.45, 4.45, z_b1 - 0.04, 1.45, 4.95, z_b1 + 0.28)

    # Contoured shoulder straps + padded covers
    for side in (-1, 1):
        sx = side * 2.55
        m.add_curved_ribbon(
            web_mat,
            [
                (sx, 5.10, z_f0 + 0.52),
                (sx * 1.03, 6.26, -1.35),
                (sx * 1.03, 6.26, 1.35),
                (sx, 5.10, z_b1 - 0.52),
            ],
            half_width=0.88 if not slick else 0.72,
            thickness=0.40 if not slick else 0.28,
            fixed_side=(1, 0, 0),
        )
        if not slick:
            m.add_box("rubber_matte", sx - 1.02, 6.28, -1.45, sx + 1.02, 6.66, 1.45)

    # Side cummerbund
    if wide_cummerbund:
        for side in (-1, 1):
            x0, x1 = min(side * 3.98, side * 4.58), max(side * 3.98, side * 4.58)
            m.add_box(dark_mat, x0, belly_coverage + 0.30, -2.55, x1, -0.35, 2.55)
            m.add_box("anodized_gunmetal", x0 - (0.12 if side < 0 else 0), -2.85, -2.42, x1 + (0.12 if side > 0 else 0), -1.95, -1.78)
    else:
        for side in (-1, 1):
            x0, x1 = min(side * 3.98, side * 4.34), max(side * 3.98, side * 4.34)
            m.add_box(web_mat, x0, -3.45, -2.35, x1, -2.35, 2.35)
            m.add_box(web_mat, x0, -1.55, -2.35, x1, -0.55, 2.35)

    if heavy_collar:
        m.add_box(body_mat, -3.45, 5.10, z_f0 - 0.10, 3.45, 6.25, z_f1 + 0.15)
        m.add_box(body_mat, -3.45, 5.10, z_b0 - 0.15, 3.45, 6.25, z_b1 + 0.10)
        for side in (-1, 1):
            m.add_box(dark_mat, min(side * 3.35, side * 3.92), 5.05, -2.65, max(side * 3.35, side * 3.92), 6.20, 2.65)

    if groin_flap:
        m.add_prism_z(
            body_mat,
            [(-2.75, -4.15), (2.75, -4.15), (2.25, -6.95), (1.35, -7.85), (-1.35, -7.85), (-2.25, -6.95)],
            z_f0 - 0.08, z_f0 + 0.58,
        )
        m.add_box(web_mat, -2.15, -5.65, z_f0 - 0.18, 2.15, -5.15, z_f0 + 0.02)

    if mag_count > 0:
        pm = pouch_mat or body_mat
        span = 4.64 if mag_count == 3 else 5.20 if mag_count == 4 else 2.20
        xs = [0.0] if mag_count == 1 else [-span * 0.5 + i * (span / (mag_count - 1)) for i in range(mag_count)]
        pw = 0.96 if mag_count <= 3 else 0.78
        for cx in xs:
            m.add_oct_box(pm, cx - pw, -3.95, z_f0 - 0.98, cx + pw, -0.35, z_f0 + 0.06, c=0.28)
            m.add_box(web_mat, cx - pw * 0.80, -1.15, z_f0 - 1.14, cx + pw * 0.80, -0.25, z_f0)
            m.add_box("rubber_matte", cx - 0.22, -1.55, z_f0 - 1.22, cx + 0.22, -1.10, z_f0 - 1.04)

    if side_grenades:
        pm = pouch_mat or dark_mat
        for side in (-1, 1):
            cx = side * 3.45
            m.add_oct_box(pm, cx - 0.58, -3.65, z_f0 - 0.95, cx + 0.58, -1.05, z_f0 + 0.08, c=0.22)
            m.add_box("cordura_olive_dark", cx - 0.42, -1.12, z_f0 - 0.78, cx + 0.42, -0.45, z_f0 - 0.18)

    if admin_panel:
        pm = pouch_mat or dark_mat
        m.add_oct_box(pm, -2.65, 1.35, z_f0 - 0.42, 2.65, 3.85, z_f0 + 0.06, c=0.26)
        if velcro_mat:
            m.add_box(velcro_mat, -2.15, 1.85, z_f0 - 0.56, 2.15, 3.35, z_f0 - 0.36)
    elif velcro_mat:
        m.add_box(velcro_mat, -1.85, 2.15, z_f0 - 0.16, 1.85, 3.35, z_f0 + 0.02)

    if velcro_mat:
        m.add_box(velcro_mat, -2.25, 2.05, z_b1 - 0.04, 2.25, 3.65, z_b1 + 0.16)

    if rear_pouch:
        m.add_oct_box(dark_mat, -3.05, -3.85, z_b1 - 0.04, 3.05, 0.25, z_b1 + 1.15, c=0.35, taper_dir="+z")
        m.add_box(web_mat, -2.85, -1.15, z_b1 + 0.92, 2.85, -0.35, z_b1 + 1.24)

    if radio_on_chest:
        m.add_box("cordura_charcoal", -3.45, 1.25, z_f0 - 0.78, -2.42, 3.45, z_f0 + 0.04)
        m.add_cylinder("rubber_matte", (-2.95, 3.42, z_f0 - 0.38), (-3.05, 5.85, z_f0 - 0.32), 0.13, 0.08, segs=4, cap0=False)

    return m


# --- Vests, Carriers & Armored Rigs (10) ---
def build_plate_carrier():
    return _sapi_carrier("plate_carrier", "cordura_coyote", "cordura_coyote_dark", "webbing_coyote", "velcro_coyote", admin_panel=True)


def build_assault_vest():
    return _sapi_carrier("assault_vest", "cordura_olive_molle", "cordura_olive_dark", "webbing_olive", "velcro_olive", pouch_mat="cordura_coyote", mag_count=3, admin_panel=True)


def build_soft_vest():
    return _sapi_carrier("soft_vest", "cordura_navy", "cordura_navy", "webbing_navy", None, admin_panel=False, wide_cummerbund=True, plate_thick=0.72, belly_coverage=-4.85, slick=True)


def build_flak_vest():
    return _sapi_carrier("flak_vest", "cordura_ranger", "cordura_ranger_dark", "webbing_ranger", "velcro_olive", admin_panel=False, wide_cummerbund=True, plate_thick=0.92, belly_coverage=-4.95, heavy_collar=True)


def build_juggernaut_vest():
    return _sapi_carrier("juggernaut_vest", "cordura_ranger", "cordura_ranger_dark", "webbing_ranger", "velcro_olive", pouch_mat="cordura_ranger_dark", mag_count=3, side_grenades=True, heavy_collar=True, groin_flap=True, rear_pouch=True, plate_thick=1.35, belly_coverage=-4.95)


def build_longmen_carrier():
    return _sapi_carrier("longmen_carrier", "cordura_navy", "cordura_charcoal", "webbing_navy", "velcro_olive", admin_panel=True, plate_thick=1.10)


def build_patrol_armored_rig():
    return _sapi_carrier("patrol_armored_rig", "cordura_khaki", "cordura_coyote_dark", "webbing_coyote", "velcro_coyote", pouch_mat="cordura_khaki", mag_count=3, side_grenades=True, radio_on_chest=True)


def build_breacher_armored_rig():
    return _sapi_carrier("breacher_armored_rig", "cordura_slate", "cordura_charcoal", "webbing_olive", "velcro_olive", pouch_mat="cordura_slate", mag_count=4, side_grenades=True, rear_pouch=True, heavy_collar=True, plate_thick=1.22)


def build_scout_armored_rig():
    return _sapi_carrier("scout_armored_rig", "cordura_khaki", "cordura_coyote_dark", "webbing_coyote", "velcro_coyote", pouch_mat="cordura_khaki", mag_count=2, wide_cummerbund=False, plate_thick=0.88, admin_panel=False)


def build_siege_armored_rig():
    return _sapi_carrier("siege_armored_rig", "cordura_slate", "cordura_charcoal", "webbing_navy", "velcro_olive", pouch_mat="cordura_charcoal", mag_count=4, side_grenades=True, heavy_collar=True, groin_flap=True, rear_pouch=True, plate_thick=1.38, belly_coverage=-4.95)


# --- Ballistic Plates (5) ---
def _plate(name: str, mat: str, edge_mat: str, label_mat: str | None = None, thick: float = 0.42):
    m = GearMesh(name)
    sapi = [
        (-3.05, -3.70), (3.05, -3.70),
        (3.12, 2.05), (2.25, 3.75), (-2.25, 3.75), (-3.12, 2.05),
    ]
    m.add_prism_z(mat, sapi, -thick, thick)
    m.add_box(edge_mat, -3.14, -3.78, -thick + 0.06, 3.14, -3.35, thick - 0.06)
    if label_mat:
        m.add_box(label_mat, -1.15, 0.95, -thick - 0.06, 1.15, 2.35, -thick + 0.02)
        m.add_box("anodized_dark", -0.85, 1.25, -thick - 0.08, 0.85, 1.55, -thick - 0.02)
    return m


# --- Side Plates (3) ---
def _side_plate(name: str, mat: str, edge_mat: str):
    m = GearMesh(name)
    for side in (-1, 1):
        x0, x1 = min(side * 4.55, side * 5.05), max(side * 4.55, side * 5.05)
        m.add_oct_box(mat, x0, -1.95, -2.15, x1, 1.95, 2.15, c=0.28)
        m.add_box(edge_mat, x0 - 0.04, 1.65, -2.18, x1 + 0.04, 2.02, 2.18)
        m.add_box("webbing_coyote", x0 - 0.05, -1.25, -2.22, x1 + 0.05, -0.75, 2.22)
    return m


# --- Protection Add-ons (3) ---
def build_neck_guard():
    m = GearMesh("neck_guard")
    m.add_box("cordura_coyote", -3.45, -0.55, -1.65, 3.45, 1.05, -0.15)
    m.add_box("cordura_coyote", -3.45, -0.55, 5.45, 3.45, 1.05, 7.05)
    for side in (-1, 1):
        m.add_box("cordura_coyote_dark", min(side * 3.35, side * 4.45), -0.45, -1.55, max(side * 3.35, side * 4.45), 1.65, 6.95)
        m.add_box("webbing_coyote", min(side * 3.45, side * 4.55), 1.45, -1.60, max(side * 3.45, side * 4.55), 1.95, 7.00)
    return m


def build_shoulder_pads():
    m = GearMesh("shoulder_pads")
    for side, bone in ((-1, "right_arm"), (1, "left_arm")):
        x_in = side * 4.25
        x_out = side * 6.95
        x_mid = side * 8.45
        m.add_oct_box("cordura_coyote", min(x_in, x_out), -0.15, -2.45, max(x_in, x_out), 0.85, 2.45, c=0.28, bone=bone)
        m.add_oct_box("cordura_coyote_dark", min(x_out - side * 0.2, x_mid), -4.45, -2.35, max(x_out - side * 0.2, x_mid), 0.35, 2.35, c=0.30, bone=bone)
        for yy in (-3.25, -2.05, -0.85):
            m.add_box("webbing_coyote", min(x_mid - side * 0.05, x_mid + side * 0.22), yy, -1.85, max(x_mid - side * 0.05, x_mid + side * 0.22), yy + 0.42, 1.85, bone=bone)
    return m


def build_groin_guard():
    m = GearMesh("groin_guard")
    m.add_prism_z(
        "cordura_ranger",
        [(-2.55, 0.35), (2.55, 0.35), (2.35, -2.25), (1.35, -4.15), (-1.35, -4.15), (-2.35, -2.25)],
        -0.42, 0.36,
    )
    for yy in (-1.05, -2.15):
        m.add_box("webbing_ranger", -2.15, yy, -0.56, 2.15, yy + 0.48, -0.34)
    return m


# --- Pouches (3) ---
def build_magazine_pouch():
    m = GearMesh("magazine_pouch")
    m.add_oct_box("cordura_coyote", -0.88, -1.95, -0.78, 0.88, 0.95, 0.78, c=0.24)
    m.add_box("anodized_gunmetal", -0.68, 0.85, -0.46, 0.68, 2.05, 0.46)
    m.add_box("webbing_coyote", -0.30, -1.55, -0.88, 0.30, 2.25, 0.88)
    m.add_box("rubber_matte", -0.22, 0.05, -0.96, 0.22, 0.48, 0.96)
    return m


def build_shell_pouch():
    m = GearMesh("shell_pouch")
    m.add_oct_box("cordura_coyote", -0.92, -1.75, -0.64, 0.92, 0.95, 0.64, c=0.22)
    for sx in (-0.54, 0.0, 0.54):
        m.add_cylinder("shell_red", (sx, -0.15, 0.0), (sx, 1.25, 0.0), 0.24, 0.24, segs=6, end_mat="brass_shell")
    m.add_box("webbing_coyote", -0.90, 0.28, -0.82, 0.90, 0.72, 0.82)
    return m


def build_grenade_pouch():
    m = GearMesh("grenade_pouch")
    m.add_oct_box("cordura_olive", -0.82, -1.75, -0.68, 0.82, 1.05, 0.68, c=0.24)
    m.add_cylinder("cordura_olive_dark", (0.0, 0.85, 0.0), (0.0, 1.65, 0.0), 0.62, 0.52, segs=6)
    m.add_box("anodized_gunmetal", -0.18, 1.55, -0.22, 0.18, 2.02, 0.22)
    m.add_box("webbing_olive", -0.24, -0.65, -0.82, 0.24, 1.15, 0.82)
    return m


ITEMS = [
    # Vests & Armored Rigs (10)
    {"id": "plate_carrier",        "brand": "Bastion Works",    "name": "Modular Plate Carrier",   "slot": "CHEST",         "builder": build_plate_carrier},
    {"id": "assault_vest",         "brand": "Bastion Works",    "name": "Heavy Assault Vest",      "slot": "CHEST",         "builder": build_assault_vest},
    {"id": "soft_vest",            "brand": "Kestrel Tactical", "name": "Slick Soft Vest",         "slot": "CHEST",         "builder": build_soft_vest},
    {"id": "flak_vest",            "brand": "Orel Defense",     "name": "Garrison Flak Vest",      "slot": "CHEST",         "builder": build_flak_vest},
    {"id": "juggernaut_vest",      "brand": "Orel Defense",     "name": "Juggernaut Torso Armor",  "slot": "CHEST",         "builder": build_juggernaut_vest},
    {"id": "longmen_carrier",      "brand": "Kurogane Gear",    "name": "Maritime Plate Carrier",  "slot": "CHEST",         "builder": build_longmen_carrier},
    {"id": "patrol_armored_rig",   "brand": "Kestrel Tactical", "name": "Patrol Armored Rig",      "slot": "CHEST / RIG",   "builder": build_patrol_armored_rig},
    {"id": "breacher_armored_rig", "brand": "Bulwark Foundry",  "name": "Breacher Armored Rig",    "slot": "CHEST / RIG",   "builder": build_breacher_armored_rig},
    {"id": "scout_armored_rig",    "brand": "Kestrel Tactical", "name": "Scout Armored Rig",       "slot": "CHEST / RIG",   "builder": build_scout_armored_rig},
    {"id": "siege_armored_rig",    "brand": "Orel Defense",     "name": "Siege Armored Rig",       "slot": "CHEST / RIG",   "builder": build_siege_armored_rig},
    # Ballistic Plates (5)
    {"id": "plate_steel",          "brand": "Bulwark Foundry",  "name": "AR500 Steel Plate",       "slot": "PLATE",         "builder": lambda: _plate("plate_steel", "steel_plate", "anodized_dark", None, 0.36)},
    {"id": "plate_poly",           "brand": "Kurogane Gear",    "name": "UHMWPE Light Plate",      "slot": "PLATE",         "builder": lambda: _plate("plate_poly", "poly_plate", "anodized_dark", "cordura_navy", 0.44)},
    {"id": "plate_ceramic",        "brand": "Bastion Works",    "name": "Level 4 Ceramic Plate",   "slot": "PLATE",         "builder": lambda: _plate("plate_ceramic", "ceramic_plate", "rubber_matte", "cordura_olive", 0.40)},
    {"id": "plate_level5_light",   "brand": "Kurogane Gear",    "name": "Level 5 Composite Plate", "slot": "PLATE",         "builder": lambda: _plate("plate_level5_light", "anodized_gunmetal", "rubber_matte", "shell_red", 0.42)},
    {"id": "plate_ceramic_heavy",  "brand": "Bulwark Foundry",  "name": "Heavy Ceramic Plate",     "slot": "PLATE",         "builder": lambda: _plate("plate_ceramic_heavy", "cordura_olive_dark", "rubber_matte", "amber_tag", 0.50)},
    # Side Plates (3)
    {"id": "side_plates_steel",    "brand": "Bulwark Foundry",  "name": "Steel Side Plates",       "slot": "SIDE PLATE",    "builder": lambda: _side_plate("side_plates_steel", "steel_plate", "anodized_dark")},
    {"id": "side_plates_ceramic",  "brand": "Bastion Works",    "name": "Ceramic Side Plates",     "slot": "SIDE PLATE",    "builder": lambda: _side_plate("side_plates_ceramic", "ceramic_plate", "rubber_matte")},
    {"id": "side_plates_level5",   "brand": "Kurogane Gear",    "name": "Level 5 Side Plates",     "slot": "SIDE PLATE",    "builder": lambda: _side_plate("side_plates_level5", "anodized_gunmetal", "rubber_matte")},
    # Protection Add-ons (3)
    {"id": "neck_guard",           "brand": "Bastion Works",    "name": "Aramid Neck Guard",       "slot": "NECK GUARD",    "builder": build_neck_guard},
    {"id": "shoulder_pads",        "brand": "Bastion Works",    "name": "Deltoid Shoulder Pads",   "slot": "SHOULDERS",     "builder": build_shoulder_pads},
    {"id": "groin_guard",          "brand": "Orel Defense",     "name": "Pelvis Groin Guard",      "slot": "GROIN GUARD",   "builder": build_groin_guard},
    # Pouches (3)
    {"id": "magazine_pouch",       "brand": "Redwood Nylon",    "name": "Double Mag Pouch",        "slot": "POUCH",         "builder": build_magazine_pouch},
    {"id": "shell_pouch",          "brand": "Seam & Steel",     "name": "Shotgun Shell Pouch",     "slot": "POUCH",         "builder": build_shell_pouch},
    {"id": "grenade_pouch",        "brand": "Redwood Nylon",    "name": "Frag Grenade Pouch",      "slot": "POUCH",         "builder": build_grenade_pouch},
]
