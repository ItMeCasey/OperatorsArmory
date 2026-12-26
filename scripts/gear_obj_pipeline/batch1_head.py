"""Batch 1: Helmets, Headsets/Comms, NVGs/Optics, Headlamps/Beacons, Visors/Masks/Flaps.

All brands strictly from BRANDS.md Section 2 (Active Armor/Gear/Optics Brands):
  - Bastion Works, Kestrel Tactical, Orel Defense, Kurogane Gear, Bulwark Foundry
  - Skylight Electro, QuietLine, Varga Optical, ClearGuard
"""
from __future__ import annotations

from gear_obj_pipeline.mesh import GearMesh


def _sq_chamfer_ring(hx, hz, y_base, ch=0.56, cut="high"):
    """Squared-off octagonal chamfer ring guaranteeing 8x8 player head corners stay inside."""
    raw = [
        (-hx + ch, -hz), (hx - ch, -hz),
        (hx, -hz + ch), (hx, hz - ch),
        (hx - ch, hz), (-hx + ch, hz),
        (-hx, hz - ch), (-hx, -hz + ch),
    ]
    pts = []
    for x, z in raw:
        y = y_base
        if cut == "high":
            if abs(x) > hx * 0.85 and -hz * 0.6 < z < hz * 0.55:
                y += 0.95
            elif z > hz * 0.65:
                y -= 1.85
            elif z < -hz * 0.65:
                y += 0.35
        elif cut == "mid":
            if abs(x) > hx * 0.85 and -hz * 0.5 < z < hz * 0.5:
                y += 0.45
            elif z > hz * 0.65:
                y -= 2.05
            elif z < -hz * 0.65:
                y += 0.20
        elif cut == "full":
            if z > hz * 0.55:
                y -= 2.25
            elif z < -hz * 0.65:
                y += 0.15
        elif cut == "bump":
            if abs(x) > hx * 0.85 and -hz * 0.6 < z < hz * 0.6:
                y += 1.05
            elif z > hz * 0.65:
                y -= 1.25
            elif z < -hz * 0.65:
                y += 0.45
        pts.append((x, y, z))
    return pts


def _helmet_shell(name, shell_mat, trim_mat, rail_mat, velcro_mat, hx=4.64, hz=4.72, y0=1.05, y1=3.65, y2=4.62, y3=4.98, cut="high", rails=True, shroud=True, chin=True, vents=False, rim_lip=False, ear_guards=False, mohawk=False):
    m = GearMesh(name)
    r0 = _sq_chamfer_ring(hx, hz, y0, ch=0.52, cut=cut)
    r1 = _sq_chamfer_ring(hx + 0.04, hz + 0.04, y1, ch=0.56, cut="none")
    r2 = _sq_chamfer_ring(hx - 0.36, hz - 0.36, y2, ch=0.68, cut="none")
    r3 = _sq_chamfer_ring(hx - 1.48, hz - 1.46, y3, ch=0.60, cut="none")
    m.add_loft(shell_mat, [r0, r1, r2, r3], uv_scale=0.11)

    # Brow bumper lip
    m.add_box(trim_mat, -(hx - 0.68), y0 + 0.18, -(hz + 0.14), (hx - 0.68), y0 + 0.56, -(hz - 0.18))
    if rim_lip:
        # Classic flared steel-pot brim
        m.add_box(shell_mat, -(hx + 0.25), y0 - 0.05, -(hz + 0.32), (hx + 0.25), y0 + 0.28, (hz + 0.32))

    if shroud:
        m.add_prism_z(
            rail_mat,
            [(-1.05, y0 + 0.90), (1.05, y0 + 0.90), (1.22, y0 + 1.80), (0.82, y0 + 2.40), (-0.82, y0 + 2.40), (-1.22, y0 + 1.80)],
            -(hz + 0.34), -(hz - 0.08),
        )
        m.add_box("anodized_gunmetal", -0.48, y0 + 1.24, -(hz + 0.48), 0.48, y0 + 1.96, -(hz + 0.30))

    if rails:
        for side in (-1, 1):
            rail_yz = [
                (y0 + 0.90, -3.55), (y0 + 1.50, -3.72),
                (y0 + 1.80, -2.25), (y0 + 1.80, 2.45),
                (y0 + 1.10, 2.78), (y0 + 0.80, 1.95),
            ]
            x0, x1 = side * (hx - 0.02), side * (hx + 0.32)
            m.add_prism_x(rail_mat, rail_yz, min(x0, x1), max(x0, x1))

    if vents:
        for z in (-2.4, -0.4, 1.6):
            for side in (-1, 1):
                m.add_box("rubber_matte", side * 1.15 - 0.42, y3 - 0.06, z - 0.48, side * 1.15 + 0.42, y3 + 0.08, z + 0.48)

    if ear_guards:
        for side in (-1, 1):
            x0, x1 = side * (hx + 0.02), side * (hx + 0.56)
            m.add_oct_box(shell_mat, min(x0, x1), y0 - 2.15, -1.65, max(x0, x1), y0 + 0.85, 2.25, c=0.30, taper_dir="+z")
            m.add_box(trim_mat, min(x0, x1), y0 - 1.55, -0.75, max(x0, x1), y0 - 0.25, 1.35)

    if mohawk:
        m.add_box(rail_mat, -0.52, y3 - 0.05, -3.15, 0.52, y3 + 0.22, 3.15)

    if velcro_mat:
        m.add_box(velcro_mat, -2.35, y0 + 0.80, hz - 0.04, 2.35, y0 + 2.30, hz + 0.20)
        m.add_box(velcro_mat, -1.95, y0 - 1.30, hz - 0.04, 1.95, y0 - 0.30, hz + 0.18)

    if chin:
        for side in (-1, 1):
            x0, x1 = side * 4.08, side * 4.30
            m.add_box("webbing_coyote", min(x0, x1), -3.95, -1.35, max(x0, x1), y0 + 0.60, -0.78)
            m.add_box("anodized_gunmetal", min(x0, x1) - 0.04, -2.25, -1.45, max(x0, x1) + 0.04, -1.72, -0.70)
    return m


# --- Helmets (8) ---
def build_ballistic_helmet():
    return _helmet_shell("ballistic_helmet", "cordura_coyote", "rubber_matte", "anodized_dark", "velcro_coyote", cut="high")


def build_bump_helmet():
    return _helmet_shell("bump_helmet", "cordura_slate", "rubber_matte", "anodized_dark", "velcro_olive", hx=4.56, hz=4.64, cut="bump", vents=True)


def build_heavy_helmet():
    return _helmet_shell("heavy_helmet", "cordura_ranger", "anodized_dark", "anodized_gunmetal", "velcro_olive", hx=4.92, hz=5.02, y0=0.85, y1=3.85, y2=4.95, y3=5.35, cut="full", ear_guards=True, mohawk=True)


def build_assault_helmet():
    return _helmet_shell("assault_helmet", "cordura_olive", "rubber_matte", "anodized_dark", "velcro_olive", hx=4.74, hz=4.82, y0=0.95, y1=3.75, y2=4.76, y3=5.12, cut="mid")


def build_bastion_helmet():
    return _helmet_shell("bastion_helmet", "cordura_coyote_dark", "rubber_matte", "anodized_gunmetal", "velcro_coyote", hx=4.78, hz=4.86, y0=0.90, y1=3.78, y2=4.80, y3=5.18, cut="full", mohawk=True)


def build_longmen_helmet():
    return _helmet_shell("longmen_helmet", "cordura_navy", "rubber_matte", "anodized_dark", "velcro_olive", hx=4.80, hz=4.88, y0=0.92, y1=3.78, y2=4.82, y3=5.18, cut="mid", ear_guards=True)


def build_steel_helmet():
    return _helmet_shell("steel_helmet", "helmet_steel", "anodized_dark", "anodized_dark", None, hx=4.70, hz=4.78, y0=0.95, y1=3.70, y2=4.72, y3=5.08, cut="full", rails=False, shroud=False, rim_lip=True)


def build_head_strap():
    m = GearMesh("head_strap")
    # Minimalist skull-crusher harness for mounting NVGs without a helmet
    band = [(-4.32, 1.35, -4.32), (4.32, 1.35, -4.32), (4.32, 1.35, 4.32), (-4.32, 1.35, 4.32)]
    m.add_curved_ribbon("webbing_coyote", band + [band[0]], half_width=0.58, thickness=0.22, normal_hint=(0, 1, 0))
    crown = [(-4.26, 1.35, 0.0), (-4.18, 4.22, 0.0), (0.0, 4.44, 0.0), (4.18, 4.22, 0.0), (4.26, 1.35, 0.0)]
    m.add_curved_ribbon("webbing_coyote", crown, half_width=0.50, thickness=0.22, fixed_side=(0, 0, 1))
    m.add_box("anodized_dark", -1.02, 1.05, -4.72, 1.02, 2.75, -4.30)
    m.add_box("anodized_gunmetal", -0.46, 1.45, -4.92, 0.46, 2.25, -4.68)
    m.add_box("rubber_matte", -2.15, 0.85, 4.26, 2.15, 2.15, 4.62)
    return m


# --- Headsets & Comms (3) ---
def build_ear_protection():
    m = GearMesh("ear_protection")
    for side in (-1, 1):
        m.add_cylinder("rubber_matte", (side * 4.04, -0.35, 0.05), (side * 4.62, -0.35, 0.05), 1.52, 1.40, segs=6, cap0=False)
        m.add_cylinder("cordura_olive", (side * 4.58, -0.35, 0.05), (side * 5.20, -0.35, 0.05), 1.38, 1.02, segs=6, cap0=False)
        m.add_box("anodized_gunmetal", min(side * 4.82, side * 5.10), 0.35, -0.14, max(side * 4.82, side * 5.10), 2.35, 0.24)
    m.add_curved_ribbon(
        "anodized_gunmetal",
        [(4.92, -0.95, -0.55), (4.52, -1.95, -2.95), (1.95, -2.42, -4.48)],
        half_width=0.13, thickness=0.13, normal_hint=(0, 1, 0),
    )
    m.add_cylinder("rubber_matte", (2.10, -2.42, -4.48), (1.35, -2.42, -4.55), 0.28, 0.22, segs=6, cap0=False)
    return m


def build_headset_top():
    m = build_ear_protection()
    m.name = "headset_top"
    band_pts = [(-4.82, 0.95, 0.05), (-4.72, 4.15, 0.05), (-3.65, 4.95, 0.05), (3.65, 4.95, 0.05), (4.72, 4.15, 0.05), (4.82, 0.95, 0.05)]
    m.add_curved_ribbon("cordura_charcoal", band_pts, half_width=0.46, thickness=0.30, fixed_side=(0, 0, 1))
    return m


def build_ear_plugs():
    m = GearMesh("ear_plugs")
    for side in (-1, 1):
        m.add_cylinder("amber_tag", (side * 3.92, -0.40, 0.0), (side * 4.46, -0.40, 0.0), 0.34, 0.26, segs=6)
        m.add_cylinder("rubber_matte", (side * 4.42, -0.40, 0.0), (side * 4.62, -0.40, 0.0), 0.24, 0.20, segs=6)
    m.add_curved_ribbon(
        "rubber_matte",
        [(-4.52, -0.40, 0.0), (-4.40, -1.65, 2.25), (0.0, -2.25, 4.45), (4.40, -1.65, 2.25), (4.52, -0.40, 0.0)],
        half_width=0.10, thickness=0.10, normal_hint=(0, 1, 0),
    )
    return m


# --- NVGs & Optics (6) ---
def _nvg_mount(m: GearMesh):
    m.add_box("anodized_dark", -0.56, 2.38, -5.52, 0.56, 3.04, -4.92)
    m.add_box("anodized_gunmetal", -0.30, 1.38, -5.92, 0.30, 2.68, -5.36)


def _nvg_tube(m: GearMesh, x: float, y: float, z0: float, z1: float, r: float, lens_mat: str):
    m.add_cylinder("cordura_charcoal", (x, y, z0), (x, y - 0.05, z1), r, r * 1.08, segs=6)
    m.add_cylinder("anodized_dark", (x, y - 0.05, z1 + 0.06), (x, y - 0.06, z1 - 0.28), r * 1.15, r * 1.02, segs=6, cap0=False, end_mat=lens_mat)


def build_night_vision():
    m = GearMesh("night_vision")
    _nvg_mount(m)
    m.add_box("anodized_dark", -1.82, 1.05, -6.04, 1.82, 1.56, -5.48)
    for side in (-1, 1):
        _nvg_tube(m, side * 1.42, 1.02, -4.45, -6.32, 0.68, "nvg_lens_cyan")
    return m


def build_nvg_quad():
    m = GearMesh("nvg_quad")
    _nvg_mount(m)
    m.add_box("cordura_coyote_dark", -3.15, 0.98, -6.05, 3.15, 1.56, -5.42)
    for tx in (-2.45, -0.95, 0.95, 2.45):
        _nvg_tube(m, tx, 1.00, -4.45, -6.28, 0.60, "nvg_lens_cyan")
    m.add_box("rubber_matte", -1.45, 1.52, -5.82, 1.45, 1.88, -5.44)
    return m


def build_nvg_monocular():
    m = GearMesh("nvg_monocular")
    _nvg_mount(m)
    m.add_box("anodized_dark", -1.25, 1.08, -5.98, 0.45, 1.52, -5.46)
    _nvg_tube(m, -1.22, 1.02, -4.48, -6.30, 0.68, "nvg_lens_green")
    return m


def build_thermal_goggle():
    m = GearMesh("thermal_goggle")
    _nvg_mount(m)
    m.add_oct_box("cordura_charcoal", -1.95, 0.42, -6.25, -0.25, 1.62, -4.60, c=0.24)
    _nvg_tube(m, -1.10, 1.00, -5.80, -6.58, 0.56, "thermal_lens")
    m.add_box("amber_tag", -1.98, 0.72, -5.65, -1.86, 1.28, -5.15)
    return m


def build_fused_goggles():
    m = GearMesh("fused_goggles")
    _nvg_mount(m)
    m.add_box("anodized_dark", -1.95, 1.02, -6.08, 1.95, 1.58, -5.46)
    _nvg_tube(m, -1.35, 1.00, -4.45, -6.32, 0.68, "nvg_lens_cyan")
    _nvg_tube(m, 1.35, 1.00, -4.45, -6.32, 0.68, "thermal_lens")
    m.add_box("amber_tag", -0.35, 1.54, -5.92, 0.35, 1.84, -5.54)
    return m


def build_envg_goggles():
    m = GearMesh("envg_goggles")
    _nvg_mount(m)
    m.add_box("cordura_coyote", -2.15, 0.96, -6.12, 2.15, 1.62, -5.38)
    _nvg_tube(m, -1.42, 0.98, -4.45, -6.42, 0.72, "nvg_lens_cyan")
    _nvg_tube(m, 1.42, 0.98, -4.45, -6.42, 0.72, "nvg_lens_green")
    m.add_box("cordura_charcoal", -0.68, 1.58, -6.15, 0.68, 2.18, -5.25)
    return m


# --- Headlamps & Beacons (3) ---
def build_headlamp():
    m = GearMesh("headlamp")
    m.add_box("anodized_dark", 4.66, 2.05, -2.95, 5.18, 2.95, -1.55)
    m.add_oct_box("cordura_charcoal", 5.05, 1.92, -3.55, 5.82, 3.08, -1.85, c=0.18)
    m.add_cylinder("anodized_gunmetal", (5.44, 2.50, -3.45), (5.44, 2.50, -3.72), 0.48, 0.44, segs=6, end_mat="visor_glass")
    return m


def build_ir_strobe():
    m = GearMesh("ir_strobe")
    m.add_oct_box("cordura_charcoal", -0.82, 4.92, -1.25, 0.82, 5.56, 1.25, c=0.22)
    m.add_box("amber_tag", -0.45, 5.52, -0.55, 0.45, 5.72, 0.55)
    m.add_box("velcro_coyote", -0.92, 4.86, -1.35, 0.92, 5.02, 1.35)
    return m


def build_ir_patch():
    m = GearMesh("ir_patch")
    m.add_box("velcro_coyote", -1.45, 2.15, 4.72, 1.45, 3.25, 4.92)
    m.add_box("anodized_gunmetal", -1.18, 2.34, 4.88, 1.18, 3.06, 5.02)
    m.add_box("amber_tag", -0.32, 2.50, 4.98, 0.32, 2.90, 5.06)
    return m


# --- Visors, Face Shields, Masks & Neck Flap (4) ---
def build_visor():
    m = GearMesh("visor")
    # Curved wrap-around ballistic visor mounted to ARC rail hinges
    pts = [
        (-4.72, 1.25, -1.95), (-4.72, 1.25, -4.35), (-3.75, 1.25, -5.22),
        (3.75, 1.25, -5.22), (4.72, 1.25, -4.35), (4.72, 1.25, -1.95),
    ]
    m.add_curved_ribbon("visor_glass", pts, half_width=1.35, thickness=0.22, normal_hint=(0, 1, 0))
    # Top frame rail & side hinges
    m.add_curved_ribbon("anodized_dark", [(x, 2.60, z) for (x, _, z) in pts], half_width=0.28, thickness=0.28, normal_hint=(0, 1, 0))
    for side in (-1, 1):
        m.add_box("anodized_gunmetal", min(side * 4.58, side * 5.08), 1.95, -2.45, max(side * 4.58, side * 5.08), 2.85, -1.45)
    return m


def build_face_shield():
    m = GearMesh("face_shield")
    pts_top = [
        (-4.95, 2.55, -2.45), (-4.95, 2.55, -4.85), (-3.85, 2.55, -5.75),
        (3.85, 2.55, -5.75), (4.95, 2.55, -4.85), (4.95, 2.55, -2.45),
    ]
    pts_mid = [(x, 0.25, z - 0.10) for (x, _, z) in pts_top]
    pts_bot = [(x * 0.96, -2.95, z - 0.15) for (x, _, z) in pts_top]
    m.add_curved_ribbon("visor_glass", pts_mid, half_width=2.65, thickness=0.26, normal_hint=(0, 1, 0))
    m.add_curved_ribbon("anodized_dark", pts_top, half_width=0.38, thickness=0.36, normal_hint=(0, 1, 0))
    m.add_curved_ribbon("anodized_dark", pts_bot, half_width=0.30, thickness=0.32, normal_hint=(0, 1, 0))
    for side in (-1, 1):
        m.add_box("anodized_gunmetal", min(side * 4.78, side * 5.42), 1.85, -3.15, max(side * 4.78, side * 5.42), 3.05, -1.95)
    return m


def build_ballistic_mask():
    m = GearMesh("ballistic_mask")
    # Armored lower mandible / cheek guard
    m.add_prism_z(
        "cordura_ranger",
        [(-3.85, -3.35), (3.85, -3.35), (4.55, -1.65), (4.35, -0.35), (1.85, -0.15), (0.0, -0.55), (-1.85, -0.15), (-4.35, -0.35), (-4.55, -1.65)],
        -5.35, -4.45,
    )
    m.add_box("anodized_dark", -1.95, -2.65, -5.52, 1.95, -1.35, -5.28)
    for y in (-2.35, -1.85):
        m.add_box("rubber_matte", -1.55, y, -5.58, 1.55, y + 0.18, -5.44)
    for side in (-1, 1):
        m.add_box("webbing_olive", min(side * 4.18, side * 4.58), -2.05, -4.65, max(side * 4.18, side * 4.58), -1.15, 0.85)
    return m


def build_neck_flap():
    m = GearMesh("neck_flap")
    r0 = [(-4.15, -3.25, 4.55), (4.15, -3.25, 4.55), (4.15, -3.25, 5.18), (-4.15, -3.25, 5.18)]
    r1 = [(-4.55, -0.35, 4.45), (4.55, -0.35, 4.45), (4.55, -0.35, 5.05), (-4.55, -0.35, 5.05)]
    m.add_loft("cordura_olive", [r0, r1], uv_scale=0.12)
    m.add_box("webbing_olive", -4.25, -3.35, 4.50, 4.25, -2.95, 5.22)
    m.add_box("cordura_olive_dark", -3.95, -1.95, 5.02, 3.95, -1.35, 5.26)
    return m


ITEMS = [
    # Helmets (8)
    {"id": "ballistic_helmet", "brand": "Bastion Works",    "name": "FAST Ballistic Helmet",   "slot": "HEAD",           "builder": build_ballistic_helmet},
    {"id": "bump_helmet",      "brand": "Kestrel Tactical", "name": "Vented Bump Helmet",      "slot": "HEAD",           "builder": build_bump_helmet},
    {"id": "heavy_helmet",     "brand": "Orel Defense",     "name": "Heavy Garrison Helmet",   "slot": "HEAD",           "builder": build_heavy_helmet},
    {"id": "assault_helmet",   "brand": "Bastion Works",    "name": "Mid-Cut Assault Helmet",  "slot": "HEAD",           "builder": build_assault_helmet},
    {"id": "bastion_helmet",   "brand": "Bastion Works",    "name": "Bastion Full-Cut Helmet", "slot": "HEAD",           "builder": build_bastion_helmet},
    {"id": "longmen_helmet",   "brand": "Kurogane Gear",    "name": "Maritime Composite Helmet","slot": "HEAD",          "builder": build_longmen_helmet},
    {"id": "steel_helmet",     "brand": "Orel Defense",     "name": "Surplus Steel Helmet",    "slot": "HEAD",           "builder": build_steel_helmet},
    {"id": "head_strap",       "brand": "Skylight Electro", "name": "NVG Head Harness",        "slot": "HEAD",           "builder": build_head_strap},
    # Headsets & Comms (3)
    {"id": "ear_protection",   "brand": "QuietLine",        "name": "Active Comms Headset",    "slot": "EAR PROTECTION", "builder": build_ear_protection},
    {"id": "headset_top",      "brand": "QuietLine",        "name": "Over-Head Comms Headset", "slot": "EAR PROTECTION", "builder": build_headset_top},
    {"id": "ear_plugs",        "brand": "QuietLine",        "name": "Combat Earplugs",         "slot": "EAR PROTECTION", "builder": build_ear_plugs},
    # NVGs & Optics (6)
    {"id": "night_vision",     "brand": "Skylight Electro", "name": "PVS-31 Dual NVG",         "slot": "GOGGLES",        "builder": build_night_vision},
    {"id": "nvg_quad",         "brand": "Skylight Electro", "name": "GPNVG-18 Quad NVG",       "slot": "GOGGLES",        "builder": build_nvg_quad},
    {"id": "nvg_monocular",    "brand": "Varga Optical",    "name": "PVS-14 Monocular",        "slot": "GOGGLES",        "builder": build_nvg_monocular},
    {"id": "thermal_goggle",   "brand": "Skylight Electro", "name": "Clip-On Thermal Optic",   "slot": "GOGGLES",        "builder": build_thermal_goggle},
    {"id": "fused_goggles",    "brand": "Skylight Electro", "name": "Dual Fused IR/Thermal",   "slot": "GOGGLES",        "builder": build_fused_goggles},
    {"id": "envg_goggles",     "brand": "Skylight Electro", "name": "ENVG-B Enhanced NVG",     "slot": "GOGGLES",        "builder": build_envg_goggles},
    # Headlamps & Beacons (3)
    {"id": "headlamp",         "brand": "Skylight Electro", "name": "ARC Rail Task Light",     "slot": "HEADLAMP",       "builder": build_headlamp},
    {"id": "ir_strobe",        "brand": "Skylight Electro", "name": "IFF Helmet Strobe",       "slot": "HEADLAMP",       "builder": build_ir_strobe},
    {"id": "ir_patch",         "brand": "Skylight Electro", "name": "Reflective IFF Patch",    "slot": "HEADLAMP",       "builder": build_ir_patch},
    # Visors, Face Shields, Masks & Neck Flap (4)
    {"id": "visor",            "brand": "ClearGuard",       "name": "Ballistic Drop Visor",    "slot": "VISOR",          "builder": build_visor},
    {"id": "face_shield",      "brand": "Bulwark Foundry",  "name": "Heavy Armored Shield",    "slot": "FACE SHIELD",    "builder": build_face_shield},
    {"id": "ballistic_mask",   "brand": "Bulwark Foundry",  "name": "Armored Mandible Mask",   "slot": "VISOR / MASK",   "builder": build_ballistic_mask},
    {"id": "neck_flap",        "brand": "Orel Defense",     "name": "Ballistic Nape Flap",     "slot": "NECK FLAP",      "builder": build_neck_flap},
]
