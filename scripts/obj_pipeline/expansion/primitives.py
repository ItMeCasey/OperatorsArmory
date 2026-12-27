"""High-detail 95%-quality sculpted geometry primitives for OperatorsArmory expansion guns.

Coordinate system: Forward = -Z, Up = +Y, Right = +X (1 unit = 15 mm).
All helpers emit positive-volume, outward-wound triangles with clean box UVs.
"""
from __future__ import annotations

import math
from ..mesh import MeshPart


def add_open_loop_x(
    p: MeshPart,
    pts_zy: list[tuple[float, float]],
    x0: float,
    x1: float,
    mat: str,
    half_w: float = 0.16,
    closed: bool = False,
) -> None:
    """Convex multi-segment open loop in the YZ plane (trigger guards, lever loops, carry handles).

    NEVER uses concave fan wedges — each segment is an independent outward-wound quad bar.
    """
    n = len(pts_zy)
    seg_count = n if closed else n - 1
    for i in range(seg_count):
        z0, y0 = pts_zy[i]
        z1, y1 = pts_zy[(i + 1) % n]
        dz = z1 - z0
        dy = y1 - y0
        length = math.hypot(dz, dy)
        if length < 1e-5:
            continue
        # Unit outward normal in YZ plane
        nz = -dy / length
        ny = dz / length
        # Slightly overlap ends for watertight miter corners
        ez = dz / length * (half_w * 0.48)
        ey = dy / length * (half_w * 0.48)
        a = (z0 - ez, y0 - ey)
        b = (z1 + ez, y1 + ey)
        corners_2d = [
            (a[0] - nz * half_w, a[1] - ny * half_w),
            (b[0] - nz * half_w, b[1] - ny * half_w),
            (b[0] + nz * half_w, b[1] + ny * half_w),
            (a[0] + nz * half_w, a[1] + ny * half_w),
        ]
        p.add_prism_x(corners_2d, x0, x1, mat)


def add_curved_trigger(
    p: MeshPart,
    z_top: float,
    y_top: float,
    drop: float = 1.45,
    sweep: float = 0.25,
    mat: str = "steel",
    half_x: float = 0.14,
) -> None:
    """Sleek curved machined trigger shoe hanging from (z_top, y_top)."""
    pts = [
        (z_top, y_top),
        (z_top - sweep * 0.7, y_top - drop * 0.52),
        (z_top + sweep * 0.55, y_top - drop),
    ]
    add_open_loop_x(p, pts, -half_x, half_x, mat, half_w=0.11, closed=False)


def add_trigger_guard_std(
    p: MeshPart,
    z_front: float,
    z_back: float,
    y_top: float,
    depth: float = 1.85,
    mat: str = "phosphate",
    half_x: float = 0.34,
    trig_mat: str = "steel",
) -> None:
    """Classic rounded open hollow trigger guard with curved trigger shoe inside."""
    pts = [
        (z_front, y_top),
        (z_front + 0.14, y_top - depth * 0.78),
        (z_front + 0.52, y_top - depth),
        (z_back - 0.52, y_top - depth),
        (z_back - 0.14, y_top - depth * 0.74),
        (z_back, y_top),
    ]
    add_open_loop_x(p, pts, -half_x, half_x, mat, half_w=0.16, closed=False)
    add_curved_trigger(p, (z_front + z_back) * 0.50, y_top + 0.05, drop=depth * 0.72, mat=trig_mat)


def add_trigger_guard_lever(
    p: MeshPart,
    z_front: float,
    z_back: float,
    y_top: float,
    depth: float = 2.05,
    mat: str = "blued_steel",
    half_x: float = 0.28,
    trig_mat: str = "brass",
) -> None:
    """Western big-loop lever-action trigger guard + under-grip finger loop."""
    pts = [
        (z_front, y_top),
        (z_front + 0.18, y_top - depth * 0.80),
        (z_front + 0.75, y_top - depth),
        (z_back - 0.65, y_top - depth * 0.96),
        (z_back + 1.15, y_top - depth * 1.18),
        (z_back + 2.55, y_top - depth * 0.92),
        (z_back + 3.05, y_top - depth * 0.32),
        (z_back + 2.35, y_top + 0.12),
    ]
    add_open_loop_x(p, pts, -half_x, half_x, mat, half_w=0.17, closed=False)
    add_curved_trigger(p, z_front + 1.15, y_top + 0.02, drop=depth * 0.66, mat=trig_mat)


def add_pic_rail(
    p: MeshPart,
    x_hw: float,
    y_base: float,
    y_top: float,
    z0: float,
    z1: float,
    n_teeth: int | None = None,
    base_mat: str = "phosphate",
    tooth_mat: str = "gunmetal",
) -> None:
    """Slotted Picatinny rail with crisp machined recoil teeth."""
    if z0 > z1:
        z0, z1 = z1, z0
    if n_teeth is None:
        n_teeth = max(2, int(round((z1 - z0) / 0.95)))
    mid_y = y_base + (y_top - y_base) * 0.48
    p.add_beveled_box_z(-x_hw, y_base, z0, x_hw, mid_y, z1, 0.06, base_mat)
    span = max(0.4, z1 - z0 - 0.24)
    step = span / max(n_teeth, 1)
    tw = step * 0.56
    for i in range(n_teeth):
        tz = z0 + 0.12 + i * step
        p.add_box(-x_hw - 0.06, mid_y - 0.04, tz, x_hw + 0.06, y_top, tz + tw, tooth_mat)


def add_iron_sights(
    p: MeshPart,
    y_base: float,
    z_rear: float,
    z_front: float,
    height: float = 0.85,
    mat: str = "phosphate",
    accent_mat: str = "steel",
    hooded: bool = False,
) -> None:
    """Clean centered rear aperture / notch + front post/blade for crisp Panel 04 sight lines."""
    # Rear sight base & twin protective ears leaving a crisp centered sight notch
    p.add_beveled_box_z(-0.56, y_base, z_rear - 0.42, 0.56, y_base + height * 0.34, z_rear + 0.42, 0.06, mat)
    for s in (-1.0, 1.0):
        x0, x1 = sorted((s * 0.17, s * 0.50))
        p.add_box(x0, y_base + height * 0.28, z_rear - 0.24, x1, y_base + height * 0.96, z_rear + 0.24, mat)
    p.add_box(-0.19, y_base + height * 0.28, z_rear - 0.22, 0.19, y_base + height * 0.52, z_rear + 0.22, accent_mat)
    # Front sight base, centered blade, and optional circular hood
    p.add_beveled_box_z(-0.42, y_base, z_front - 0.40, 0.42, y_base + height * 0.32, z_front + 0.40, 0.06, mat)
    p.add_box(-0.08, y_base + height * 0.28, z_front - 0.16, 0.08, y_base + height * 0.88, z_front + 0.16, accent_mat)
    if hooded:
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 0.36, s * 0.48))
            p.add_box(x0, y_base + height * 0.28, z_front - 0.28, x1, y_base + height * 1.06, z_front + 0.28, mat)
        p.add_box(-0.48, y_base + height * 0.98, z_front - 0.28, 0.48, y_base + height * 1.10, z_front + 0.28, mat)
    else:
        for s in (-1.0, 1.0):
            x0, x1 = sorted((s * 0.26, s * 0.40))
            p.add_box(x0, y_base + height * 0.28, z_front - 0.20, x1, y_base + height * 0.92, z_front + 0.20, mat)


def add_ergo_grip(
    p: MeshPart,
    z_top: float,
    y_top: float,
    length: float = 5.2,
    rake: float = 1.65,
    width: float = 1.38,
    depth: float = 2.05,
    mat: str = "rubber",
    panel_mat: str | None = None,
    cap_mat: str = "phosphate",
    finger_grooves: bool = True,
) -> None:
    """Contoured ergonomic pistol grip with tapered profile, palm swell, grooves, and basecap."""
    hw = width * 0.5
    segs = 6
    for i in range(segs):
        t0 = i / segs
        t1 = (i + 1) / segs
        tm = (t0 + t1) * 0.5
        # Slight palm swell in the middle, tapered near top tang
        swell = 1.0 + 0.14 * math.sin(tm * math.pi)
        w0 = hw * (0.86 + 0.14 * math.sin(t0 * math.pi))
        w1 = hw * (0.86 + 0.14 * math.sin(t1 * math.pi))
        wm = max(w0, w1)
        y0 = y_top - t0 * length
        y1 = y_top - t1 * length
        zf0 = z_top + t0 * rake
        zb0 = zf0 + depth * (0.94 + 0.10 * math.sin(t0 * math.pi))
        zf1 = z_top + t1 * rake
        zb1 = zf1 + depth * (0.94 + 0.10 * math.sin(t1 * math.pi))
        p.add_prism_x([(zf0, y0), (zb0, y0), (zb1, y1), (zf1, y1)], -wm, wm, mat)
        if finger_grooves and 1 <= i <= 4:
            gm_y = (y0 + y1) * 0.5
            gm_z = (zf0 + zf1) * 0.5 - 0.12
            p.add_beveled_box_z(-wm * 0.88, gm_y - 0.18, gm_z, wm * 0.88, gm_y + 0.18, gm_z + 0.34, 0.05, mat)
        if panel_mat and 1 <= i <= 4:
            for s in (-1.0, 1.0):
                x0, x1 = sorted((s * (wm - 0.04), s * (wm + 0.07)))
                p.add_prism_x(
                    [(zf0 + 0.32, y0 - 0.02), (zb0 - 0.30, y0 - 0.02), (zb1 - 0.30, y1 + 0.02), (zf1 + 0.32, y1 + 0.02)],
                    x0, x1, panel_mat,
                )
    # Grip tang / beaver tail blend into receiver
    p.add_beveled_box_z(-hw * 0.78, y_top - 0.55, z_top + 0.45, hw * 0.78, y_top + 0.42, z_top + depth + 0.42, 0.12, mat)
    # Base floorplate cap
    yb = y_top - length
    zb = z_top + rake
    p.add_beveled_box_z(-hw * 0.96, yb - 0.36, zb - 0.06, hw * 0.96, yb + 0.08, zb + depth + 0.12, 0.08, cap_mat)


def add_barrel_detailed(
    p: MeshPart,
    y: float,
    z_start: float,
    z_end: float,
    r_base: float = 0.46,
    r_muzzle: float = 0.38,
    mat: str = "blued_steel",
    segs: int = 14,
    fluted: bool = False,
    muzzle: str = "crown",
    muzzle_mat: str = "phosphate",
    x: float = 0.0,
) -> None:
    """Smooth 12-16-sided tapered barrel with bore cavity, optional flutes, and muzzle device."""
    if z_start < z_end:
        z_start, z_end = z_end, z_start
    # Main tapered tube (z_end is forward -Z, z_start is breech +Z)
    p.add_oct_cyl_z(x, y, z_end, z_start, r_muzzle, r_base, mat, segs=segs, cap0=True, cap1=True)
    # Breech collar
    p.add_oct_cyl_z(x, y, z_start - 1.15, z_start + 0.25, r_base * 1.18, r_base * 1.24, muzzle_mat, segs=segs, cap0=True, cap1=True)
    if fluted and (z_start - z_end) > 6.0:
        fz0, fz1 = z_end + 1.8, z_start - 2.0
        for ang in (0, 60, 120, 180, 240, 300):
            rad = math.radians(ang)
            fx = x + math.cos(rad) * (r_base * 0.88)
            fy = y + math.sin(rad) * (r_base * 0.88)
            p.add_oct_cyl_z(fx, fy, fz0, fz1, 0.09, 0.09, "cavity", segs=6, cap0=True, cap1=True)
    # Muzzle treatment
    if muzzle == "brake":
        p.add_beveled_box_z(x - r_muzzle * 1.48, y - r_muzzle * 1.32, z_end - 2.35, x + r_muzzle * 1.48, y + r_muzzle * 1.32, z_end + 0.15, 0.10, muzzle_mat)
        for z_port in (z_end - 1.80, z_end - 0.85):
            p.add_box(x - r_muzzle * 1.56, y - r_muzzle * 0.56, z_port - 0.30, x + r_muzzle * 1.56, y + r_muzzle * 0.56, z_port + 0.30, "cavity")
        p.add_oct_cyl_z(x, y, z_end - 2.48, z_end - 2.28, r_muzzle * 0.68, r_muzzle * 0.68, "cavity", segs=12)
    elif muzzle == "wedge_brake":
        p.add_beveled_box_z(x - r_muzzle * 2.15, y - r_muzzle * 1.25, z_end - 3.60, x + r_muzzle * 2.15, y + r_muzzle * 1.25, z_end + 0.25, 0.14, muzzle_mat)
        for z_port in (z_end - 2.85, z_end - 1.85, z_end - 0.85):
            p.add_box(x - r_muzzle * 2.24, y - r_muzzle * 0.68, z_port - 0.34, x + r_muzzle * 2.24, y + r_muzzle * 0.68, z_port + 0.34, "cavity")
        p.add_oct_cyl_z(x, y, z_end - 3.74, z_end - 3.52, r_muzzle * 0.72, r_muzzle * 0.72, "cavity", segs=12)
    elif muzzle == "booster":
        p.add_oct_cyl_z(x, y, z_end - 2.25, z_end + 0.20, r_muzzle * 1.72, r_muzzle * 1.28, muzzle_mat, segs=14, cap0=True, cap1=True)
        p.add_oct_cyl_z(x, y, z_end - 2.34, z_end - 2.16, r_muzzle * 1.18, r_muzzle * 1.18, "cavity", segs=12)
    elif muzzle == "flash_hider":
        p.add_oct_cyl_z(x, y, z_end - 1.95, z_end + 0.20, r_muzzle * 1.24, r_muzzle * 1.18, muzzle_mat, segs=12, cap0=True, cap1=True)
        for ang in (0, 72, 144, 216, 288):
            rad = math.radians(ang)
            sx = x + math.cos(rad) * r_muzzle * 1.16
            sy = y + math.sin(rad) * r_muzzle * 1.16
            p.add_box(sx - 0.08, sy - 0.08, z_end - 1.75, sx + 0.08, sy + 0.08, z_end - 0.35, "cavity")
        p.add_oct_cyl_z(x, y, z_end - 2.04, z_end - 1.88, r_muzzle * 0.68, r_muzzle * 0.68, "cavity", segs=10)
    elif muzzle == "suppressor":
        sup_r = min(r_muzzle * 1.68, 0.92)
        p.add_oct_cyl_z(x, y, z_end - 5.80, z_end + 0.55, sup_r, sup_r, muzzle_mat, segs=16, cap0=True, cap1=True)
        p.add_oct_cyl_z(x, y, z_end + 0.25, z_end + 0.95, sup_r * 1.09, sup_r * 1.09, "gunmetal", segs=16, cap0=True, cap1=True)
        p.add_oct_cyl_z(x, y, z_end - 5.95, z_end - 5.45, sup_r * 0.90, sup_r * 0.98, "phosphate", segs=16, cap0=True, cap1=True)
        p.add_oct_cyl_z(x, y, z_end - 6.02, z_end - 5.88, min(sup_r * 0.36, r_muzzle * 0.72), min(sup_r * 0.36, r_muzzle * 0.72), "cavity", segs=12)
    else:
        # Recessed target bore crown
        p.add_oct_cyl_z(x, y, z_end - 0.08, z_end + 0.06, r_muzzle * 0.64, r_muzzle * 0.64, "cavity", segs=12)


def add_curved_mag(
    p: MeshPart,
    z_top: float,
    y_top: float,
    height: float = 5.8,
    depth: float = 2.6,
    width: float = 1.24,
    curve: float = 1.65,
    mat: str = "bakelite",
    rib_mat: str = "phosphate",
    n_segs: int = 5,
) -> None:
    """Curved rifle/SMG magazine with reinforcement ribs and floorplate."""
    hw = width * 0.5
    for i in range(n_segs):
        t0 = i / n_segs
        t1 = (i + 1) / n_segs
        y0 = y_top - t0 * height
        y1 = y_top - t1 * height
        c0 = -(t0 * t0) * curve
        c1 = -(t1 * t1) * curve
        p.add_prism_x(
            [(z_top + c0 - depth * 0.5, y0), (z_top + c0 + depth * 0.5, y0),
             (z_top + c1 + depth * 0.5, y1), (z_top + c1 - depth * 0.5, y1)],
            -hw, hw, mat,
        )
        if i >= 1:
            ym = (y0 + y1) * 0.5
            cm = (c0 + c1) * 0.5
            p.add_box(-hw - 0.06, ym - 0.14, z_top + cm - depth * 0.44, hw + 0.06, ym + 0.14, z_top + cm + depth * 0.44, rib_mat)
    # Floorplate
    cf = -curve
    p.add_beveled_box_z(-hw - 0.08, y_top - height - 0.34, z_top + cf - depth * 0.54, hw + 0.08, y_top - height + 0.08, z_top + cf + depth * 0.54, 0.08, rib_mat)


def add_box_mag(
    p: MeshPart,
    z_top: float,
    y_top: float,
    height: float = 4.6,
    depth: float = 2.6,
    width: float = 1.24,
    cant: float = 0.0,
    mat: str = "phosphate",
    accent_mat: str = "gunmetal",
) -> None:
    """Clean ribbed box magazine with baseplate."""
    hw = width * 0.5
    p.add_prism_x(
        [(z_top - depth * 0.5, y_top), (z_top + depth * 0.5, y_top),
         (z_top + cant + depth * 0.5, y_top - height), (z_top + cant - depth * 0.5, y_top - height)],
        -hw, hw, mat,
    )
    for t in (0.32, 0.66):
        yc = y_top - height * t
        zc = z_top + cant * t
        p.add_box(-hw - 0.06, yc - 0.16, zc - depth * 0.36, hw + 0.06, yc + 0.16, zc + depth * 0.36, accent_mat)
    p.add_beveled_box_z(-hw - 0.09, y_top - height - 0.34, z_top + cant - depth * 0.54, hw + 0.09, y_top - height + 0.06, z_top + cant + depth * 0.54, 0.08, accent_mat)


def add_drum_mag(
    p: MeshPart,
    z_c: float,
    y_c: float,
    radius: float = 2.65,
    thickness: float = 2.95,
    mat: str = "phosphate",
    accent_mat: str = "gunmetal",
) -> None:
    """High-capacity cylindrical drum magazine with feed tower."""
    p.add_oct_cyl_z(0.0, y_c, z_c - thickness * 0.5, z_c + thickness * 0.5, radius, radius, mat, segs=16, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, y_c, z_c - thickness * 0.56, z_c + thickness * 0.56, radius * 0.66, radius * 0.66, accent_mat, segs=14, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, y_c, z_c - thickness * 0.60, z_c + thickness * 0.60, radius * 0.24, radius * 0.24, "steel", segs=10, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.72, y_c + radius * 0.62, z_c - 1.15, 0.72, y_c + radius + 1.45, z_c + 1.15, 0.08, mat)


def add_belt_box(
    p: MeshPart,
    z_c: float,
    y_top: float,
    height: float = 5.4,
    width: float = 4.2,
    depth: float = 3.8,
    mat: str = "od_green",
) -> None:
    """Machine gun ammo drum/box with visible brass cartridge belt linking up to receiver."""
    hw = width * 0.5
    hd = depth * 0.5
    p.add_beveled_box_z(-hw, y_top - height, z_c - hd, hw, y_top - 0.5, z_c + hd, 0.24, mat)
    p.add_beveled_box_z(-hw - 0.08, y_top - 1.1, z_c - hd - 0.08, hw + 0.08, y_top - 0.45, z_c + hd + 0.08, 0.10, "phosphate")
    # Brass cartridge belt rising out the side
    for i in range(4):
        yb = y_top - 0.45 + i * 0.42
        p.add_oct_cyl_z(-hw * 0.72, yb, z_c - 0.72, z_c + 0.72, 0.17, 0.17, "brass", segs=8)
        p.add_box(-hw * 0.78, yb - 0.09, z_c - 0.18, -hw * 0.62, yb + 0.09, z_c + 0.18, "phosphate")


def add_revolver_cylinder(
    p: MeshPart,
    y: float,
    z_c: float,
    length: float = 2.65,
    radius: float = 1.24,
    mat: str = "blued_steel",
    brass_rims: bool = True,
) -> None:
    """6-chamber fluted revolver cylinder with brass cartridge rims."""
    z0, z1 = z_c - length * 0.5, z_c + length * 0.5
    p.add_oct_cyl_z(0.0, y, z0, z1, radius, radius, mat, segs=16, cap0=True, cap1=True)
    for i in range(6):
        ang = math.radians(i * 60.0 + 30.0)
        cx = math.cos(ang) * radius * 0.92
        cy = y + math.sin(ang) * radius * 0.92
        p.add_oct_cyl_z(cx, cy, z0 + 0.35, z1 - 0.35, 0.16, 0.16, "cavity", segs=6)
        if brass_rims:
            rx = math.cos(ang) * radius * 0.58
            ry = y + math.sin(ang) * radius * 0.58
            p.add_oct_cyl_z(rx, ry, z1 - 0.04, z1 + 0.12, 0.24, 0.24, "brass", segs=8)


def add_stock_wood(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 11.2,
    drop: float = 1.85,
    width: float = 1.85,
    mat: str = "wood",
    butt_mat: str = "rubber",
    cheek_riser: bool = False,
) -> None:
    """Classic sculpted walnut rifle stock with comb, wrist, and recoil pad."""
    hw = width * 0.5
    z1 = z_front + length
    p.add_prism_x(
        [
            (z_front, y_top + 0.15),
            (z_front + 2.4, y_top - 0.10),
            (z1, y_top + (0.45 if cheek_riser else 0.05) - drop * 0.22),
            (z1, y_top - 3.65 - drop * 0.55),
            (z_front + 2.2, y_top - 2.35),
            (z_front, y_top - 1.95),
        ],
        -hw, hw, mat,
    )
    if cheek_riser:
        p.add_beveled_box_z(-hw * 0.92, y_top - 0.15, z_front + 4.0, hw * 0.92, y_top + 0.85, z1 - 1.2, 0.18, mat)
    # Recoil pad
    p.add_beveled_box_z(-hw * 1.02, y_top - 3.72 - drop * 0.55, z1 - 0.05, hw * 1.02, y_top + (0.50 if cheek_riser else 0.10) - drop * 0.22, z1 + 0.72, 0.16, butt_mat)


def add_stock_thumbhole(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 11.5,
    mat: str = "wood",
    butt_mat: str = "rubber",
) -> None:
    """VSS / SVD style hollow thumbhole skeletonized marksman stock."""
    z1 = z_front + length
    add_open_loop_x(
        p,
        [
            (z_front, y_top - 0.35),
            (z_front + 3.2, y_top - 0.50),
            (z1 - 0.4, y_top - 0.25),
            (z1 - 0.4, y_top - 3.85),
            (z_front + 3.0, y_top - 3.15),
            (z_front + 0.8, y_top - 4.45),
        ],
        -0.78, 0.78, mat, half_w=0.46, closed=False,
    )
    p.add_beveled_box_z(-0.82, y_top - 0.15, z_front + 4.2, 0.82, y_top + 0.75, z1 - 1.4, 0.18, "rubber")
    p.add_beveled_box_z(-0.88, y_top - 4.25, z1 - 0.25, 0.88, y_top + 0.25, z1 + 0.65, 0.16, butt_mat)


def add_stock_triangle(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 9.8,
    mat: str = "phosphate",
) -> None:
    """AK-74U / Krinkov stamped-steel triangle folding stock."""
    z1 = z_front + length
    add_open_loop_x(
        p,
        [
            (z_front, y_top - 0.15),
            (z1, y_top - 0.10),
            (z1, y_top - 3.65),
            (z_front, y_top - 1.65),
        ],
        -0.52, 0.52, mat, half_w=0.26, closed=True,
    )
    p.add_beveled_box_z(-0.62, y_top - 3.95, z1 - 0.10, 0.62, y_top + 0.15, z1 + 0.45, 0.08, "rubber")


def add_stock_ar(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 10.6,
    mat: str = "polymer_fde",
    tube_mat: str = "gunmetal",
    butt_mat: str = "rubber",
) -> None:
    """Modern collapsible AR-style buffer tube & angled tactical stock."""
    z1 = z_front + length
    p.add_oct_cyl_z(0.0, y_top - 0.55, z_front - 0.35, z1 - 0.6, 0.68, 0.68, tube_mat, segs=12, cap0=True, cap1=True)
    p.add_beveled_box_z(-0.92, y_top - 1.05, z_front + 3.2, 0.92, y_top + 0.38, z1 - 0.25, 0.20, mat)
    p.add_prism_x(
        [(z_front + 4.0, y_top - 1.05), (z1 - 0.2, y_top - 1.05),
         (z1 - 0.2, y_top - 4.35), (z_front + 6.4, y_top - 3.45)],
        -0.78, 0.78, mat,
    )
    p.add_beveled_box_z(-0.90, y_top - 4.45, z1 - 0.28, 0.90, y_top + 0.34, z1 + 0.46, 0.14, butt_mat)


def add_stock_pdw(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 8.4,
    mat: str = "steel",
    butt_mat: str = "rubber",
) -> None:
    """Twin-rod telescoping wire PDW stock."""
    z1 = z_front + length
    for s in (-1.0, 1.0):
        rx = s * 0.96
        p.add_oct_cyl_z(rx, y_top - 0.65, z_front - 0.4, z1, 0.18, 0.18, mat, segs=8, cap0=True, cap1=True)
    p.add_beveled_box_z(-1.12, y_top - 2.95, z1 - 0.25, 1.12, y_top + 0.22, z1 + 0.45, 0.12, butt_mat)


def add_stock_precision(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 11.4,
    mat: str = "od_green",
    accent_mat: str = "gunmetal",
) -> None:
    """Skeletonized precision sniper / PRS stock with adjustable cheekpiece & bag rider."""
    z1 = z_front + length
    p.add_beveled_box_z(-0.88, y_top - 0.95, z_front, 0.88, y_top + 0.15, z1 - 0.5, 0.16, accent_mat)
    p.add_beveled_box_z(-0.92, y_top - 0.05, z_front + 2.8, 0.92, y_top + 0.92, z1 - 1.4, 0.18, mat)
    p.add_beveled_box_z(-0.74, y_top - 3.65, z_front + 1.8, 0.74, y_top - 2.85, z1 - 0.5, 0.12, accent_mat)
    p.add_box(-0.28, y_top - 2.95, z_front + 4.8, 0.28, y_top - 0.90, z_front + 5.6, "steel")
    p.add_beveled_box_z(-0.96, y_top - 4.05, z1 - 0.55, 0.96, y_top + 0.45, z1 + 0.42, 0.16, "rubber")


def add_stock_bullpup_tail(
    p: MeshPart,
    z_front: float,
    y_top: float,
    y_bot: float,
    length: float = 3.6,
    width: float = 2.32,
    mat: str = "od_green",
    butt_mat: str = "rubber",
    cheek_mat: str = "rubber",
    precision: bool = False,
) -> None:
    """Rounded ergonomic bullpup buttstock tail with cheek riser, contoured toe sweep & ribbed rubber buttpad.

    Eliminates flat vertical shoebox slabs at the rear of bullpups.
    """
    hw = width * 0.5
    z1 = z_front + length
    ym = (y_top + y_bot) * 0.5
    if precision:
        # Skeletonized precision bullpup chassis tail + adjustable cheek riser + ribbed buttpad
        p.add_beveled_box_z(-hw * 0.78, y_top - 1.15, z_front - 0.3, hw * 0.78, y_top + 0.08, z1 - 0.5, 0.16, "gunmetal")
        # Adjustable raised cheekpiece with steel support pillars
        p.add_beveled_box_z(-hw * 0.82, y_top + 0.12, z_front + 0.25, hw * 0.82, y_top + 0.82, z1 - 0.75, 0.18, mat)
        for zp in (z_front + 0.85, z1 - 1.35):
            p.add_box(-0.22, y_top - 0.15, zp - 0.22, 0.22, y_top + 0.22, zp + 0.22, "steel")
        # Lower angled bag-rider strut + open thumb/shoulder hook cutout
        p.add_prism_x(
            [(z_front - 0.2, y_bot + 0.95), (z_front + 0.6, y_bot + 0.15), (z1 - 0.3, y_bot - 0.35), (z1 - 0.3, y_bot + 0.55), (z_front + 0.5, y_bot + 1.25)],
            -hw * 0.72, hw * 0.72, "gunmetal",
        )
        # Heavy curved rear pillar + ribbed rubber recoil pad
        p.add_beveled_box_z(-hw * 0.84, y_bot - 0.35, z1 - 0.85, hw * 0.84, y_top + 0.10, z1 - 0.15, 0.18, mat)
    else:
        # Rounded contoured ergonomic bullpup tail sweeping cleanly from hull to curved recoil pad
        p.add_prism_x(
            [
                (z_front - 0.25, y_top + 0.05),
                (z_front + length * 0.52, y_top + 0.18),
                (z1 - 0.35, y_top - 0.18),
                (z1 - 0.10, ym),
                (z1 - 0.45, y_bot - 0.42),
                (z_front + length * 0.55, y_bot - 0.12),
                (z_front - 0.25, y_bot + 0.08),
            ],
            -hw, hw, mat,
        )
        # Sculpted rounded cheek rest sitting smoothly along the upper comb
        p.add_beveled_box_z(-hw * 0.88, y_top - 0.18, z_front - 0.15, hw * 0.88, y_top + 0.56, z1 - 0.72, 0.22, cheek_mat)
    # Ribbed rounded rubber recoil buttpad
    pad_top = y_top + (0.28 if precision else 0.04)
    pad_bot = y_bot - (0.52 if precision else 0.58)
    p.add_prism_x(
        [
            (z1 - 0.52, pad_top - 0.12),
            (z1 + 0.42, pad_top - 0.28),
            (z1 + 0.58, ym),
            (z1 + 0.32, pad_bot + 0.18),
            (z1 - 0.58, pad_bot),
        ],
        -hw * 0.94, hw * 0.94, butt_mat,
    )
    # Crisp horizontal recoil pad grip ribs
    n_ribs = 4
    for r in range(n_ribs):
        ry = pad_bot + 0.48 + r * ((pad_top - pad_bot - 0.96) / max(n_ribs - 1, 1))
        p.add_box(-hw * 0.86, ry - 0.10, z1 + 0.38, hw * 0.86, ry + 0.10, z1 + 0.62, "cavity")


def add_stock_skeleton(
    p: MeshPart,
    z_front: float,
    y_top: float,
    length: float = 9.4,
    mat: str = "gunmetal",
) -> None:
    """Minimalist side-folding skeleton chassis stock."""
    z1 = z_front + length
    p.add_beveled_box_z(-0.84, y_top - 2.25, z_front - 0.25, 0.84, y_top + 0.22, z_front + 0.95, 0.12, "phosphate")
    add_open_loop_x(
        p,
        [
            (z_front + 0.8, y_top - 0.20),
            (z1 - 0.2, y_top - 0.20),
            (z1 - 0.2, y_top - 3.55),
            (z_front + 0.8, y_top - 1.85),
        ],
        -0.46, 0.46, mat, half_w=0.28, closed=True,
    )
    p.add_beveled_box_z(-0.68, y_top - 3.78, z1 - 0.22, 0.68, y_top + 0.18, z1 + 0.38, 0.12, "rubber")


def add_bipod_folded(
    p: MeshPart,
    z_mount: float,
    y_mount: float,
    mat: str = "phosphate",
) -> None:
    """Sleek twin-leg folded bipod under the forend."""
    p.add_beveled_box_z(-0.92, y_mount - 0.62, z_mount - 0.85, 0.92, y_mount + 0.12, z_mount + 0.85, 0.10, mat)
    for s in (-1.0, 1.0):
        lx = s * 0.86
        p.add_oct_cyl_z(lx, y_mount - 0.56, z_mount + 0.55, z_mount + 6.45, 0.22, 0.22, mat, segs=8, cap0=True, cap1=True)
        p.add_oct_cyl_z(lx, y_mount - 0.56, z_mount + 6.35, z_mount + 6.95, 0.30, 0.30, "rubber", segs=8, cap0=True, cap1=True)


def add_rail_slots(
    p: MeshPart,
    x_hw: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    n_slots: int = 5,
    mat: str = "cavity",
) -> None:
    """M-LOK side ventilation slots on both left and right sides of a handguard."""
    span = max(0.8, z1 - z0 - 1.2)
    step = span / max(n_slots, 1)
    sw = step * 0.58
    for i in range(n_slots):
        sz = z0 + 0.6 + i * step
        p.add_box(-x_hw - 0.05, y0, sz, -x_hw + 0.18, y1, sz + sw, mat)
        p.add_box(x_hw - 0.18, y0, sz, x_hw + 0.05, y1, sz + sw, mat)


def add_shotgun_double_barrels(
    p: MeshPart,
    y: float,
    z_start: float,
    z_end: float,
    r: float = 0.62,
    over_under: bool = False,
    mat: str = "blued_steel",
    rib_mat: str = "gunmetal",
) -> None:
    """Twin side-by-side or over-under shotgun barrels with mid-rib and brass bead."""
    if over_under:
        p.add_oct_cyl_z(0.0, y + r * 0.96, z_end, z_start, r * 0.96, r * 1.02, mat, segs=14, cap0=True, cap1=True)
        p.add_oct_cyl_z(0.0, y - r * 0.96, z_end, z_start, r * 0.96, r * 1.02, mat, segs=14, cap0=True, cap1=True)
        p.add_box(-0.22, y - 0.18, z_end + 0.2, 0.22, y + 0.18, z_start - 0.2, rib_mat)
        p.add_box(-0.26, y + r * 1.88, z_end, 0.26, y + r * 2.18, z_start, rib_mat)
        p.add_oct_cyl_z(0.0, y + r * 0.96, z_end - 0.08, z_end + 0.06, r * 0.72, r * 0.72, "cavity", segs=12)
        p.add_oct_cyl_z(0.0, y - r * 0.96, z_end - 0.08, z_end + 0.06, r * 0.72, r * 0.72, "cavity", segs=12)
        p.add_box(-0.09, y + r * 2.14, z_end + 0.22, 0.09, y + r * 2.40, z_end + 0.44, "brass")
    else:
        for s in (-1.0, 1.0):
            bx = s * (r * 0.98)
            p.add_oct_cyl_z(bx, y, z_end, z_start, r * 0.96, r * 1.02, mat, segs=14, cap0=True, cap1=True)
            p.add_oct_cyl_z(bx, y, z_end - 0.08, z_end + 0.06, r * 0.72, r * 0.72, "cavity", segs=12)
        p.add_box(-0.24, y + r * 0.56, z_end, 0.24, y + r * 0.98, z_start, rib_mat)
        p.add_box(-0.09, y + r * 0.96, z_end + 0.22, 0.09, y + r * 1.24, z_end + 0.44, "brass")
