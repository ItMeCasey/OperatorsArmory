"""Curated 95%-quality sculpted weapon archetype builders for Phase B expansion guns.

Every archetype builds 3 clean articulated parts (root, barrel, mag/tube/cyl)
with welded front sights (on barrel or shroud edge — NEVER floating!),
12-16-sided smooth barrels, convex multi-segment open hollow trigger guards,
curved trigger shoes, contoured ergonomic grips, and centered Panel 04 sights.
"""
from __future__ import annotations

from ..mesh import MeshPart
from .primitives import (
    add_barrel_detailed,
    add_belt_box,
    add_bipod_folded,
    add_box_mag,
    add_curved_mag,
    add_drum_mag,
    add_ergo_grip,
    add_iron_sights,
    add_open_loop_x,
    add_pic_rail,
    add_rail_slots,
    add_revolver_cylinder,
    add_shotgun_double_barrels,
    add_stock_ar,
    add_stock_bullpup_tail,
    add_stock_pdw,
    add_stock_precision,
    add_stock_skeleton,
    add_stock_thumbhole,
    add_stock_triangle,
    add_stock_wood,
    add_trigger_guard_lever,
    add_trigger_guard_std,
)


def make_gun_def(
    gid: str, brand: str, name: str, caliber: str, caliber_label: str,
    modes: list[str], reload: int, durability: int, reliability: float,
    stats: dict, mag_capacity: int, mag_weight: float,
    receiver_fn, barrel_fn, mag_fn,
    barrel_offset: tuple[float, float, float],
    mag_offset: tuple[float, float, float],
    sight: tuple[float, float, float],
    cycle: int | None = None,
    mag_tags: list[str] | None = None,
    barrel_tags: list[str] | None = None,
    root_suffix: str = "receiver",
    barrel_suffix: str = "barrel",
    mag_suffix: str = "mag",
) -> dict:
    d: dict = {
        "id": gid, "brand": brand, "name": name,
        "caliber": caliber, "caliber_label": caliber_label,
        "modes": modes, "reload": reload, "durability": durability, "reliability": reliability,
        "stats": stats, "mag_capacity": mag_capacity, "mag_weight": mag_weight,
        "sight": sight,
        "parts": {
            f"{gid}_{root_suffix}": {"builder": receiver_fn, "role": "root", "title": f"{name} {root_suffix.title()}"},
            f"{gid}_{barrel_suffix}": {"builder": barrel_fn, "role": "barrel", "offset": barrel_offset, "title": f"{name} {barrel_suffix.title()}", **({"tags": barrel_tags} if barrel_tags else {})},
            f"{gid}_{mag_suffix}": {"builder": mag_fn, "role": "mag", "offset": mag_offset, "title": f"{name} {mag_suffix.title()}", **({"tags": mag_tags} if mag_tags else {})},
        },
    }
    if cycle is not None:
        d["cycle"] = cycle
    return d


def build_ak_pattern(
    body_mat="blued_steel", cover_mat="gunmetal", hg_mat="wood", stock_kind="wood",
    stock_mat="wood", grip_mat="bakelite", mag_mat="bakelite", mag_style="curved",
    barrel_len=14.8, barrel_r=0.48, muzzle="brake", hg_len=6.4, rail=False,
    bipod=False, hooded=True,
):
    def rec():
        p = MeshPart("ak_rec")
        p.add_beveled_box_z(-1.08, -1.08, -5.8, 1.08, 1.28, 5.6, 0.14, body_mat)
        p.add_beveled_box_z(-1.02, 0.96, -5.4, 1.02, 1.76, 5.4, 0.22, cover_mat)
        p.add_box(0.96, 0.25, -2.2, 1.16, 1.05, 1.2, "cavity")
        p.add_oct_cyl_z(1.42, 0.65, -1.6, -1.1, 0.24, 0.24, "steel", segs=8)
        z_hg = -5.6 - hg_len
        p.add_beveled_box_z(-1.14, -0.94, z_hg, 1.14, 0.44, -5.6, 0.20, hg_mat)
        if rail:
            add_rail_slots(p, 1.14, -0.45, 0.25, z_hg + 0.4, -6.0, n_slots=4)
            add_pic_rail(p, 0.66, 1.72, 2.16, z_hg + 0.4, 4.8, base_mat="phosphate", tooth_mat="gunmetal")
            add_iron_sights(p, 2.12, 4.0, z_hg + 0.8, height=0.80, mat="phosphate", hooded=hooded)
        else:
            p.add_oct_cyl_z(0.0, 1.10, z_hg + 0.2, -5.6, 0.46, 0.46, body_mat, segs=12)
            add_iron_sights(p, 1.70, 3.8, z_hg + 0.6, height=0.80, mat="phosphate", hooded=hooded)
        add_ergo_grip(p, z_top=2.4, y_top=-1.04, length=4.9, rake=1.55, width=1.24, depth=1.95, mat=grip_mat, finger_grooves=(grip_mat == "rubber"))
        add_trigger_guard_std(p, z_front=-0.8, z_back=2.1, y_top=-1.04, depth=1.78, mat=body_mat)
        if stock_kind == "triangle":
            add_stock_triangle(p, z_front=5.4, y_top=1.08, length=9.8, mat="phosphate")
        elif stock_kind == "ar":
            add_stock_ar(p, z_front=5.4, y_top=0.88, length=10.4, mat=stock_mat, tube_mat="gunmetal")
        elif stock_kind == "skeleton":
            add_stock_skeleton(p, z_front=5.4, y_top=0.92, length=10.0, mat=stock_mat)
        else:
            add_stock_wood(p, z_front=5.4, y_top=0.88, length=11.4, drop=1.95, width=1.80, mat=stock_mat, butt_mat="steel")
        if bipod:
            add_bipod_folded(p, z_mount=z_hg + 0.8, y_mount=-0.94, mat="phosphate")
        return p

    def brl():
        p = MeshPart("ak_brl")
        add_barrel_detailed(p, y=0.25, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.82, mat=body_mat, segs=14, muzzle=muzzle)
        return p

    def mag():
        p = MeshPart("ak_mag")
        if mag_style == "drum":
            add_drum_mag(p, z_c=0.0, y_c=-3.4, radius=2.65, thickness=2.55, mat=mag_mat, accent_mat="gunmetal")
        elif mag_style == "box":
            add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.35, width=1.12, mat=mag_mat, accent_mat="phosphate")
        else:
            add_curved_mag(p, z_top=0.0, y_top=0.0, height=6.2, depth=2.55, width=1.18, curve=1.95, mat=mag_mat, rib_mat="phosphate", n_segs=6)
        return p

    sy = 2.58 if rail else 2.16
    return rec, brl, mag, (0.0, 0.0, -5.8), (0.0, -1.04, -2.6), (0.0, sy, 3.8)


def build_bullpup_pattern(
    hull_mat="od_green", top_mat="gunmetal", grip_mat="rubber", mag_mat="phosphate",
    mag_style="curved", barrel_len=12.4, barrel_r=0.52, muzzle="flash_hider",
    carry_handle=False, fluted=False, bipod=False, hull_len=10.8,
    precision_stock=False,
):
    def rec():
        p = MeshPart("bp_rec")
        body_end = hull_len - 2.6
        p.add_beveled_box_z(-1.24, -1.85, -7.8, 1.24, 1.56, body_end, 0.24, hull_mat)
        p.add_beveled_box_z(-1.08, 0.82, -8.2, 1.08, 1.92, body_end - 0.4, 0.16, top_mat)
        p.add_box(1.12, 0.30, 3.0, 1.32, 1.22, min(body_end - 0.6, 7.6), "cavity")
        add_stock_bullpup_tail(
            p, z_front=body_end, y_top=1.54, y_bot=-1.82,
            length=3.8 if precision_stock else 3.2,
            width=2.34, mat=hull_mat, butt_mat="rubber", cheek_mat="rubber",
            precision=precision_stock,
        )
        if mag_style == "top_p90":
            # P90-style recessed magazine bed + elevated crisp sight bridge ABOVE the magazine
            add_open_loop_x(p, [(-7.4, 1.88), (-6.8, 3.28), (-2.6, 3.28), (-2.0, 1.88)], -0.44, 0.44, "phosphate", half_w=0.18)
            add_pic_rail(p, 0.56, 3.28, 3.60, -7.0, -2.4, base_mat="phosphate", tooth_mat="gunmetal")
            add_iron_sights(p, 3.56, -2.8, -6.6, height=0.66, mat="phosphate", hooded=True)
        elif carry_handle:
            add_open_loop_x(p, [(-6.8, 1.88), (-6.0, 3.65), (4.4, 3.65), (5.2, 1.88)], -0.48, 0.48, "phosphate", half_w=0.22)
            add_pic_rail(p, 0.60, 3.74, 4.12, -5.8, 4.2, base_mat="phosphate", tooth_mat="gunmetal")
            add_iron_sights(p, 4.08, 3.6, -5.2, height=0.72, mat="phosphate", hooded=True)
        else:
            add_pic_rail(p, 0.68, 1.88, 2.34, -7.4, 4.2, base_mat="phosphate", tooth_mat="gunmetal")
            add_iron_sights(p, 2.30, 3.6, -6.8, height=0.78, mat="phosphate", hooded=True)
        add_rail_slots(p, 1.24, -1.05, -0.25, -7.2, -3.2, n_slots=3)
        add_ergo_grip(p, z_top=-2.2, y_top=-1.75, length=5.0, rake=1.42, width=1.28, depth=1.96, mat=grip_mat, panel_mat=hull_mat)
        add_trigger_guard_std(p, z_front=-5.4, z_back=-2.0, y_top=-1.78, depth=1.82, mat=hull_mat)
        if bipod:
            add_bipod_folded(p, z_mount=-7.0, y_mount=-1.82, mat="phosphate")
        return p

    def brl():
        p = MeshPart("bp_brl")
        add_barrel_detailed(p, y=0.45, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.78, mat="blued_steel", segs=16, fluted=fluted, muzzle=muzzle)
        return p

    def mag():
        p = MeshPart("bp_mag")
        if mag_style == "top_p90":
            # Sleek lowered/recessed translucent amber P90 top magazine clear of the sight bridge
            p.add_beveled_box_z(-0.88, 0.0, -5.8, 0.88, 0.68, 5.4, 0.12, "amber")
            p.add_beveled_box_z(-0.92, 0.06, -5.6, 0.92, 0.62, -4.0, 0.08, "phosphate")
        elif mag_style == "box":
            add_box_mag(p, z_top=0.0, y_top=0.0, height=5.0, depth=2.55, width=1.18, mat=mag_mat, accent_mat="gunmetal")
        else:
            add_curved_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=2.55, width=1.18, curve=1.55, mat=mag_mat, rib_mat="phosphate")
        return p

    if mag_style == "top_p90":
        return rec, brl, mag, (0.0, 0.0, -7.8), (0.0, 1.88, 0.8), (0.0, 3.96, -2.8)
    sy = 4.52 if carry_handle else 2.74
    mo = (0.0, -1.75, 5.8)
    return rec, brl, mag, (0.0, 0.0, -7.8), mo, (0.0, sy, 3.6)


def build_ar_pattern(
    body_mat="gunmetal", hg_mat="polymer_tan", stock_mat="polymer_tan", stock_kind="ar",
    grip_mat="rubber", mag_mat="phosphate", mag_style="curved",
    hg_len=10.6, barrel_len=12.4, barrel_r=0.48, muzzle="flash_hider",
    bipod=False, fluted=False, mag_depth=2.45,
):
    def rec():
        p = MeshPart("ar_rec")
        p.add_beveled_box_z(-1.14, -1.52, -5.2, 1.14, 1.32, 4.8, 0.18, body_mat)
        p.add_beveled_box_z(-1.20, -2.35, -4.6, 1.20, -1.25, -1.2, 0.12, "phosphate")
        p.add_box(1.02, -0.05, -2.8, 1.22, 0.85, 0.8, "cavity")
        z_hg = -5.0 - hg_len
        p.add_beveled_box_z(-1.10, -1.18, z_hg, 1.10, 1.18, -5.0, 0.22, hg_mat)
        add_rail_slots(p, 1.10, -0.52, 0.25, z_hg + 0.6, -5.8, n_slots=max(3, int(hg_len / 2.1)))
        add_pic_rail(p, 0.66, 1.24, 1.72, z_hg + 0.4, 4.4, base_mat=body_mat, tooth_mat="phosphate")
        add_iron_sights(p, 1.68, 3.6, z_hg + 0.9, height=0.80, mat="phosphate", hooded=False)
        add_ergo_grip(p, z_top=2.4, y_top=-1.45, length=5.0, rake=1.65, width=1.28, depth=2.0, mat=grip_mat, panel_mat=hg_mat if grip_mat == "rubber" else None)
        add_trigger_guard_std(p, z_front=-1.1, z_back=2.1, y_top=-1.48, depth=1.78, mat="phosphate")
        if stock_kind == "pdw":
            add_stock_pdw(p, z_front=4.6, y_top=0.82, length=8.8, mat="steel")
        elif stock_kind == "skeleton":
            add_stock_skeleton(p, z_front=4.6, y_top=0.82, length=10.2, mat=stock_mat)
        elif stock_kind == "precision":
            add_stock_precision(p, z_front=4.6, y_top=0.92, length=11.6, mat=stock_mat, accent_mat=body_mat)
        else:
            add_stock_ar(p, z_front=4.6, y_top=0.82, length=10.4, mat=stock_mat, tube_mat="gunmetal")
        if bipod:
            add_bipod_folded(p, z_mount=z_hg + 1.4, y_mount=-1.18, mat="phosphate")
        return p

    def brl():
        p = MeshPart("ar_brl")
        add_barrel_detailed(p, y=0.35, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.78, mat="blued_steel", segs=16, fluted=fluted, muzzle=muzzle)
        return p

    def mag():
        p = MeshPart("ar_mag")
        if mag_style == "box":
            add_box_mag(p, z_top=0.0, y_top=0.0, height=5.4, depth=mag_depth, width=1.18, mat=mag_mat, accent_mat="gunmetal")
        elif mag_style == "stick":
            add_box_mag(p, z_top=0.0, y_top=0.0, height=6.4, depth=1.72, width=0.98, mat=mag_mat, accent_mat="gunmetal")
        else:
            add_curved_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=mag_depth, width=1.16, curve=1.25, mat=mag_mat, rib_mat="gunmetal")
        return p

    return rec, brl, mag, (0.0, 0.0, -5.0), (0.0, -2.0, -2.9), (0.0, 2.12, 3.6)


def build_bolt_rifle_pattern(
    stock_kind="wood", stock_mat="wood", action_mat="blued_steel",
    barrel_mat="steel", barrel_len=21.5, barrel_r=0.72, fluted=True,
    muzzle="brake", mag_depth=3.1, mag_height=3.8, bipod=False, fore_len=14.8,
):
    def rec():
        p = MeshPart("bolt_rec")
        p.add_oct_cyl_z(0.0, 0.34, -5.6, 5.4, 1.18, 1.18, action_mat, segs=16, cap0=True, cap1=True)
        p.add_box(1.04, -0.14, -3.0, 1.24, 0.84, 1.2, "cavity")
        p.add_oct_cyl_z(0.48, 0.34, -2.8, 1.0, 0.54, 0.54, "steel", segs=12)
        p.add_box(0.84, 0.08, 1.5, 1.92, 0.40, 2.0, "steel")
        if stock_kind == "chassis":
            p.add_beveled_box_z(-1.24, -1.72, -fore_len, 1.24, -0.12, 5.4, 0.22, stock_mat)
            add_rail_slots(p, 1.24, -1.20, -0.52, -fore_len + 0.8, -5.6, n_slots=5)
            add_pic_rail(p, 0.72, 1.38, 1.88, -fore_len + 0.6, 5.0, base_mat="phosphate", tooth_mat="steel")
            add_iron_sights(p, 1.84, 4.2, -fore_len + 1.2, height=0.78, mat="phosphate", hooded=False)
            add_stock_precision(p, z_front=5.2, y_top=0.88, length=11.6, mat=stock_mat, accent_mat="gunmetal")
            add_ergo_grip(p, z_top=2.8, y_top=-1.65, length=5.0, rake=1.45, width=1.30, depth=1.98, mat="rubber")
            add_trigger_guard_std(p, z_front=-0.8, z_back=2.5, y_top=-1.68, depth=1.80, mat="phosphate")
            sy = 2.28
        else:
            p.add_beveled_box_z(-1.18, -1.68, -fore_len, 1.18, 0.18, 5.4, 0.26, stock_mat)
            add_stock_wood(p, z_front=4.6, y_top=0.58, length=12.4, drop=1.75, width=1.84, mat=stock_mat, butt_mat="rubber", cheek_riser=(stock_kind == "monte_carlo"))
            add_iron_sights(p, 1.44, 4.0, -4.6, height=0.72, mat=action_mat, accent_mat="brass")
            add_trigger_guard_std(p, z_front=-0.2, z_back=3.2, y_top=-1.62, depth=1.75, mat=action_mat, trig_mat="brass")
            sy = 1.84
        if bipod:
            add_bipod_folded(p, z_mount=-fore_len + 1.2, y_mount=-1.72, mat="phosphate")
        return p

    def brl():
        p = MeshPart("bolt_brl")
        add_barrel_detailed(p, y=0.36, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.74, mat=barrel_mat, segs=16, fluted=fluted, muzzle=muzzle)
        return p

    def mag():
        p = MeshPart("bolt_mag")
        add_box_mag(p, z_top=0.0, y_top=0.0, height=mag_height, depth=mag_depth, width=1.24, mat="phosphate", accent_mat="gunmetal")
        return p

    sy = 2.28 if stock_kind == "chassis" else 1.84
    return rec, brl, mag, (0.0, 0.0, -5.4), (0.0, -1.65, -2.2), (0.0, sy, 4.0)


def build_pistol_pattern(
    slide_mat="phosphate", frame_mat="polymer_fde", grip_mat="rubber",
    slide_len=6.2, barrel_len=5.8, barrel_r=0.40, barrel_mat="steel",
    mag_h=5.6, mag_d=1.82, mag_w=1.04, cant=1.40, rail=True,
    tubular=False, deagle=False, pocket=False,
):
    def rec():
        p = MeshPart("pst_rec")
        if pocket:
            p.add_beveled_box_z(-0.72, 0.22, -4.4, 0.72, 1.38, 3.2, 0.14, slide_mat)
            p.add_beveled_box_z(-0.68, -0.68, -4.2, 0.68, 0.30, 3.0, 0.12, frame_mat)
            add_iron_sights(p, 1.34, 2.6, -3.9, height=0.42, mat=slide_mat, accent_mat="brass")
            add_ergo_grip(p, z_top=0.8, y_top=-0.62, length=3.8, rake=1.15, width=0.98, depth=1.62, mat=grip_mat, finger_grooves=False)
            add_trigger_guard_std(p, z_front=-1.8, z_back=0.8, y_top=-0.64, depth=1.35, mat=frame_mat)
            return p
        if deagle:
            # Iconic triangular Desert Eagle profile
            p.add_prism_x([(-slide_len - 1.6, 0.35), (4.6, 0.35), (4.6, 2.28), (-slide_len - 1.6, 2.15)], -1.18, 1.18, slide_mat)
            p.add_beveled_box_z(-1.12, -1.05, -slide_len - 1.4, 1.12, 0.42, 4.4, 0.16, frame_mat)
            add_pic_rail(p, 0.78, 2.15, 2.52, -slide_len - 1.0, 0.4, n_teeth=5, base_mat=slide_mat, tooth_mat="phosphate")
            add_iron_sights(p, 2.48, 3.6, -slide_len - 0.6, height=0.62, mat="phosphate", accent_mat="amber")
            add_ergo_grip(p, z_top=1.5, y_top=-0.95, length=5.6, rake=1.52, width=1.52, depth=2.55, mat=grip_mat)
            add_trigger_guard_std(p, z_front=-2.6, z_back=1.4, y_top=-0.98, depth=1.92, mat=frame_mat)
            return p
        if tubular:
            p.add_oct_cyl_z(0.0, 1.15, -slide_len, 4.4, 0.78, 0.78, slide_mat, segs=14, cap0=True, cap1=True)
            p.add_beveled_box_z(-0.76, -0.68, -2.8, 0.76, 0.65, 4.2, 0.12, frame_mat)
            add_iron_sights(p, 1.88, 3.6, -slide_len + 0.6, height=0.52, mat="phosphate", accent_mat="amber")
            add_ergo_grip(p, z_top=1.2, y_top=-0.62, length=5.0, rake=2.15, width=1.18, depth=1.95, mat=grip_mat)
            add_trigger_guard_std(p, z_front=-2.0, z_back=1.1, y_top=-0.64, depth=1.68, mat=frame_mat)
            return p
        p.add_beveled_box_z(-0.92, 0.25, -slide_len, 0.92, 1.82, 4.2, 0.14, slide_mat)
        p.add_box(0.82, 0.90, -2.4, 1.00, 1.76, 0.8, "cavity")
        for zs in (1.6, 2.2, 2.8, 3.4):
            p.add_box(-0.97, 0.45, zs, -0.88, 1.62, zs + 0.22, "cavity")
            p.add_box(0.88, 0.45, zs, 0.97, 1.62, zs + 0.22, "cavity")
        p.add_beveled_box_z(-0.88, -0.92, -slide_len + 0.2, 0.88, 0.34, 4.0, 0.12, frame_mat)
        if rail:
            add_pic_rail(p, 0.58, -1.20, -0.86, -slide_len + 0.4, -2.6, n_teeth=3, base_mat=frame_mat, tooth_mat="rubber")
        add_iron_sights(p, 1.78, 3.5, -slide_len + 0.6, height=0.56, mat="phosphate", accent_mat="amber")
        add_ergo_grip(p, z_top=1.4, y_top=-0.82, length=5.2, rake=cant * 0.95, width=1.32, depth=2.18, mat=grip_mat, cap_mat="rubber")
        add_trigger_guard_std(p, z_front=-2.4, z_back=1.3, y_top=-0.84, depth=1.78, mat=frame_mat)
        return p

    def brl():
        p = MeshPart("pst_brl")
        by = 0.82 if pocket else (1.32 if deagle else 1.15)
        add_barrel_detailed(p, y=by, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.92, mat=barrel_mat, segs=12, muzzle="crown")
        return p

    def mag():
        p = MeshPart("pst_mag")
        add_box_mag(p, z_top=0.0, y_top=0.0, height=mag_h, depth=mag_d, width=mag_w, cant=cant, mat="phosphate", accent_mat="rubber")
        return p

    if pocket:
        return rec, brl, mag, (0.0, 0.0, -0.8), (0.0, -0.62, 1.6), (0.0, 1.62, 2.6)
    if deagle:
        return rec, brl, mag, (0.0, 0.0, -1.4), (0.0, -0.92, 2.8), (0.0, 2.88, 3.6)
    if tubular:
        return rec, brl, mag, (0.0, 0.0, -1.0), (0.0, -0.60, 2.2), (0.0, 2.24, 3.6)
    return rec, brl, mag, (0.0, 0.0, -1.2), (0.0, -0.80, 2.5), (0.0, 2.18, 3.5)


def build_revolver_pattern(
    frame_mat="blued_steel", grip_mat="wood", barrel_len=6.8,
    barrel_r=0.58, underlug=True, snub=False, cyl_len=2.65, cyl_r=1.18,
    vented_rib=False,
):
    """Sleek r6-proportioned revolver builder with slimmed rounded straps, 18-sided fluted cylinder,
    full underlug, ejector rod, optional ventilated rib & low crisp ramp front sight."""
    z_front = -(cyl_len * 0.5 + 0.18)
    z_back = cyl_len * 0.5 + 0.16
    win_top = cyl_r + 0.08
    win_bot = -cyl_r - 0.02

    def rec():
        p = MeshPart("rev_rec")
        # Slim top strap hugging cylinder window cleanly
        p.add_beveled_box_z(-0.74, win_top, z_front - 0.90, 0.74, win_top + 0.54, z_back + 0.65, 0.14, frame_mat)
        # Slim bottom frame strap
        p.add_beveled_box_z(-0.72, win_bot - 0.48, z_front - 0.90, 0.72, win_bot + 0.04, z_back + 0.65, 0.12, frame_mat)
        # Slim forward crane/breech post framing cylinder face
        p.add_beveled_box_z(-0.80, win_bot - 0.44, z_front - 1.05, 0.80, win_top + 0.50, z_front + 0.06, 0.16, frame_mat)
        # Rounded recoil shield curving neatly behind cylinder
        p.add_beveled_box_z(-0.82, win_bot - 0.48, z_back - 0.06, 0.82, win_top + 0.54, z_back + 1.02, 0.22, frame_mat)
        # Exposed contoured hammer spur
        p.add_prism_x([(z_back + 0.42, win_top - 0.10), (z_back + 1.18, win_top + 0.92), (z_back + 1.62, win_top + 0.62), (z_back + 0.92, win_top - 0.35)], -0.22, 0.22, "phosphate")
        # Low adjustable target rear sight notch
        add_iron_sights(p, win_top + 0.50, z_back + 0.18, z_front - 0.65, height=0.42, mat="phosphate", accent_mat="amber")
        # Contoured ergonomic S-curved revolver grip matching r6
        add_ergo_grip(p, z_top=z_back + 0.42, y_top=win_bot + 0.08, length=4.3 if snub else 5.0, rake=1.78, width=1.18, depth=1.86, mat=grip_mat, finger_grooves=(grip_mat == "rubber"))
        add_trigger_guard_std(p, z_front=z_front - 0.15, z_back=z_back - 0.05, y_top=win_bot - 0.42, depth=1.55, mat=frame_mat)
        return p

    def brl():
        p = MeshPart("rev_brl")
        by = 0.46
        # Flush 16-sided barrel tube with recessed bore crown
        add_barrel_detailed(p, y=by, z_start=0.20, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.94, mat=frame_mat, segs=16, muzzle="crown")
        # Full underlug shroud or exposed ejector rod
        if underlug:
            p.add_beveled_box_z(-barrel_r * 0.78, -0.58, -barrel_len + 0.18, barrel_r * 0.78, by - 0.10, 0.20, 0.12, frame_mat)
            rod_z0 = min(-barrel_len + 0.45, -1.5)
            p.add_oct_cyl_z(0.0, -0.34, rod_z0, 0.16, 0.17, 0.17, "steel", segs=10, cap0=True, cap1=True)
        else:
            rod_len = min(barrel_len - 0.45, max(2.2, barrel_len * 0.72))
            p.add_oct_cyl_z(0.0, by - barrel_r - 0.18, -rod_len, 0.18, 0.18, 0.18, "steel", segs=10, cap0=True, cap1=True)
            p.add_oct_cyl_z(0.0, by - barrel_r - 0.18, -rod_len - 0.22, -rod_len + 0.08, 0.22, 0.22, "phosphate", segs=10)
        # Top sight rib (ventilated with open pillars on magnum/long models)
        rib_top = by + barrel_r + (0.34 if vented_rib else 0.18)
        p.add_beveled_box_z(-0.28, rib_top - 0.22, -barrel_len + 0.12, 0.28, rib_top, 0.20, 0.06, frame_mat)
        if vented_rib and barrel_len >= 5.5:
            n_vents = 2 if barrel_len < 8.5 else 3
            step = (barrel_len - 1.2) / n_vents
            for i in range(n_vents + 1):
                pz = -0.35 - i * step
                p.add_box(-0.24, by + barrel_r * 0.60, pz - 0.24, 0.24, rib_top - 0.16, pz + 0.24, frame_mat)
        else:
            p.add_box(-0.24, by + barrel_r * 0.60, -barrel_len + 0.18, 0.24, rib_top - 0.16, 0.18, frame_mat)
        # Low crisp front ramp sight with amber fiber-optic dot
        p.add_beveled_box_z(-0.13, rib_top - 0.02, -barrel_len + 0.18, 0.13, rib_top + 0.36, -barrel_len + 1.15, 0.04, "phosphate")
        p.add_box(-0.07, rib_top + 0.14, -barrel_len + 0.16, 0.07, rib_top + 0.37, -barrel_len + 0.44, "amber")
        return p

    def mag():
        p = MeshPart("rev_cyl")
        add_revolver_cylinder(p, y=0.06, z_c=0.0, length=cyl_len, radius=cyl_r, mat=frame_mat, brass_rims=True)
        return p

    return rec, brl, mag, (0.0, 0.0, z_front - 0.90), (0.0, 0.0, 0.0), (0.0, win_top + 0.80, z_back + 0.18)


def build_lever_pattern(
    rec_mat="brass", stock_mat="wood", barrel_len=16.4, barrel_r=0.48,
    octagonal=True, big_loop=True,
):
    def rec():
        p = MeshPart("lev_rec")
        p.add_beveled_box_z(-0.98, -1.32, -3.6, 0.98, 1.30, 3.2, 0.16, rec_mat)
        p.add_box(0.86, 0.15, -2.2, 1.05, 0.98, 1.6, "cavity")
        p.add_beveled_box_z(-0.34, 1.15, 2.2, 0.34, 1.98, 3.2, 0.06, "blued_steel")
        p.add_beveled_box_z(-1.02, -1.24, -12.6, 1.02, 0.16, -3.6, 0.22, stock_mat)
        p.add_beveled_box_z(-1.08, -1.30, -11.8, 1.08, 0.98, -10.8, 0.12, rec_mat)
        add_stock_wood(p, z_front=2.8, y_top=0.58, length=12.4, drop=2.25, width=1.68, mat=stock_mat, butt_mat=rec_mat)
        if big_loop:
            add_trigger_guard_lever(p, z_front=-1.2, z_back=2.6, y_top=-1.26, depth=2.02, mat="blued_steel", trig_mat="brass")
        else:
            add_trigger_guard_std(p, z_front=-1.2, z_back=2.6, y_top=-1.26, depth=1.78, mat="blued_steel", trig_mat="brass")
        add_iron_sights(p, 1.28, 1.4, -11.6, height=0.68, mat="blued_steel", accent_mat="brass")
        return p

    def brl():
        p = MeshPart("lev_brl")
        add_barrel_detailed(p, y=0.60, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.85, mat="blued_steel", segs=8 if octagonal else 14, muzzle="crown")
        p.add_beveled_box_z(-0.10, 0.60 + barrel_r * 0.72, -barrel_len + 0.3, 0.10, 0.60 + barrel_r * 1.65, -barrel_len + 1.1, 0.04, "brass")
        return p

    def mag():
        p = MeshPart("lev_tube")
        p.add_oct_cyl_z(0.0, -0.50, -barrel_len + 0.8, 0.0, barrel_r * 0.82, barrel_r * 0.82, "blued_steel", segs=12, cap0=True, cap1=True)
        p.add_oct_cyl_z(0.0, -0.50, -barrel_len + 0.5, -barrel_len + 1.1, barrel_r * 0.92, barrel_r * 0.92, rec_mat, segs=12, cap0=True, cap1=True)
        return p

    return rec, brl, mag, (0.0, 0.0, -3.6), (0.0, 0.0, -3.6), (0.0, 1.68, 1.4)


def build_shotgun_pattern(
    style="pump", rec_mat="blued_steel", furn_mat="wood",
    barrel_len=20.0, barrel_r=0.62, tube_len=14.0,
):
    def rec():
        p = MeshPart("sg_rec")
        p.add_beveled_box_z(-1.18, -1.12, -3.6 if style in ("double", "over_under", "sawn") else -5.2, 1.18, 1.28, 3.8, 0.22, rec_mat)
        if style in ("double", "over_under", "sawn"):
            for s in (-1.0, 1.0):
                x0, x1 = sorted((s * 0.62, s * 0.92))
                p.add_prism_x([(0.6, 0.85), (1.3, 2.05), (2.1, 1.68), (1.2, 0.55)], x0, x1, "steel")
            p.add_beveled_box_z(-1.24, -1.18, -10.4 if style != "sawn" else -8.2, 1.24, -0.05, -3.4, 0.24, furn_mat)
            if style == "sawn":
                # Crisp compact English/coach-style wood shoulder stock with brass buttplate
                add_stock_wood(p, z_front=2.8, y_top=0.52, length=9.6, drop=2.15, width=1.72, mat=furn_mat, butt_mat="brass")
            else:
                add_stock_wood(p, z_front=2.8, y_top=0.58, length=12.6, drop=2.45, width=1.80, mat=furn_mat, butt_mat="rubber")
            add_trigger_guard_std(p, z_front=-0.8, z_back=2.4, y_top=-1.05, depth=1.65, mat=rec_mat, trig_mat="brass")
            add_iron_sights(p, 1.28, 1.4, -2.8, height=0.58, mat=rec_mat, accent_mat="brass")
            return p
        p.add_box(1.06, -0.10, -2.6, 1.24, 0.85, 1.4, "cavity")
        p.add_beveled_box_z(-1.18, -1.35, -13.4, 1.18, 0.25, -5.2, 0.26, furn_mat)
        add_stock_wood(p, z_front=3.2, y_top=0.58, length=12.2, drop=2.25, width=1.82, mat=furn_mat, butt_mat="rubber")
        add_trigger_guard_std(p, z_front=-1.0, z_back=2.4, y_top=-1.08, depth=1.78, mat=rec_mat)
        add_iron_sights(p, 1.28, 2.2, -4.8, height=0.68, mat="phosphate", accent_mat="brass")
        return p

    def brl():
        p = MeshPart("sg_brl")
        if style == "double" or style == "sawn":
            add_shotgun_double_barrels(p, y=0.38, z_start=0.0, z_end=-barrel_len, r=barrel_r, over_under=False, mat="blued_steel", rib_mat="gunmetal")
        elif style == "over_under":
            add_shotgun_double_barrels(p, y=0.45, z_start=0.0, z_end=-barrel_len, r=barrel_r, over_under=True, mat="blued_steel", rib_mat="gunmetal")
        else:
            add_barrel_detailed(p, y=0.62, z_start=0.0, z_end=-barrel_len, r_base=barrel_r, r_muzzle=barrel_r * 0.88, mat="blued_steel", segs=14, muzzle="crown")
            p.add_box(-0.22, 0.62 + barrel_r * 0.86, -barrel_len + 0.4, 0.22, 0.62 + barrel_r * 1.18, 0.0, "gunmetal")
            p.add_box(-0.08, 0.62 + barrel_r * 1.16, -barrel_len + 0.3, 0.08, 0.62 + barrel_r * 1.44, -barrel_len + 0.52, "brass")
        return p

    def mag():
        p = MeshPart("sg_mag")
        if style in ("double", "over_under", "sawn"):
            for s in (-1.0, 1.0):
                bx, by = (0.0, 0.45 + s * barrel_r * 0.96) if style == "over_under" else (s * barrel_r * 0.96, 0.38)
                p.add_oct_cyl_z(bx, by, -2.2, 0.0, barrel_r * 0.82, barrel_r * 0.82, "amber", segs=12, cap0=True, cap1=True)
                p.add_oct_cyl_z(bx, by, -0.15, 0.28, barrel_r * 0.88, barrel_r * 0.88, "brass", segs=12, cap0=True, cap1=True)
        elif style == "box":
            add_box_mag(p, z_top=0.0, y_top=0.0, height=5.8, depth=3.6, width=1.42, mat="phosphate", accent_mat="gunmetal")
        else:
            p.add_oct_cyl_z(0.0, -0.58, -tube_len, 0.0, barrel_r * 0.82, barrel_r * 0.82, "phosphate", segs=14, cap0=True, cap1=True)
            p.add_oct_cyl_z(0.0, -0.58, -tube_len - 0.3, -tube_len + 0.4, barrel_r * 0.90, barrel_r * 0.90, "steel", segs=14, cap0=True, cap1=True)
        return p

    bo = (0.0, 0.0, -3.2) if style in ("double", "over_under", "sawn") else (0.0, 0.0, -5.0)
    mo = (0.0, -1.1, -2.8) if style == "box" else bo
    return rec, brl, mag, bo, mo, (0.0, 1.68, 1.4)
