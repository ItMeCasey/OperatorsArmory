"""Batch 4: Melee Weapons (9 items) -> native neoforge:obj.

Real beveled/curved silhouettes in OA local coords (+Y up, -Z cutting edge, grip at origin):
  - baton, crowbar, entrenching_shovel, knife_combat, knife_karambit, knife_push,
    machete, sledgehammer, tomahawk

All brands strictly from BRANDS.md Section 2 (Active Armor/Gear/Tactical Brands).
"""
from __future__ import annotations

import math

from gear_obj_pipeline.mesh import GearMesh


def _blade_loft(mesh: GearMesh, mat_body: str, mat_edge: str, stations: list[tuple[float, float, float, float, float]], bone: str = "body") -> None:
    """Loft a beveled single-edge blade (flat/tapered spine at +Z, diamond edge at -Z).

    Each station: (y, z_edge, z_spine, half_x_body, half_x_spine).
    """
    rings_body = []
    rings_edge = []
    for y, ze, zs, hx, hxs in stations:
        zm = ze + (zs - ze) * 0.28
        rings_body.append([
            (-hxs, y, zs),
            (hxs, y, zs),
            (hx, y, zm),
            (-hx, y, zm),
        ])
        rings_edge.append([
            (-hx, y, zm),
            (hx, y, zm),
            (0.03, y, ze),
            (-0.03, y, ze),
        ])
    mesh.add_loft(mat_body, rings_body, bone=bone, uv_scale=0.14)
    mesh.add_loft(mat_edge, rings_edge, bone=bone, uv_scale=0.16)


def _double_edge_loft(mesh: GearMesh, mat_body: str, mat_edge: str, stations: list[tuple[float, float, float]], bone: str = "body") -> None:
    """Symmetric diamond double-edge dagger blade. Station: (y, half_z, half_x)."""
    rings_l = []
    rings_r = []
    for y, hz, hx in stations:
        zm = hz * 0.42
        rings_l.append([(-hx, y, -zm), (hx, y, -zm), (hx, y, zm), (-hx, y, zm)])
        rings_r.append([(-0.03, y, -hz), (0.03, y, -hz), (hx, y, -zm), (-hx, y, -zm)])
    mesh.add_loft(mat_body, rings_l, bone=bone, uv_scale=0.16)
    mesh.add_loft(mat_edge, rings_r, bone=bone, uv_scale=0.18)
    # Mirror front bevel edge to +Z
    rings_b = []
    for y, hz, hx in stations:
        zm = hz * 0.42
        rings_b.append([(-hx, y, zm), (hx, y, zm), (0.03, y, hz), (-0.03, y, hz)])
    mesh.add_loft(mat_edge, rings_b, bone=bone, uv_scale=0.18)


def _ring_torus_x(mesh: GearMesh, mat: str, cy: float, cz: float, major_r: float, minor_r: float, segs: int = 10, tube_segs: int = 5, bone: str = "body") -> None:
    """Closed finger ring lying in the YZ plane (axis along X)."""
    rings = []
    for i in range(segs):
        theta = 2.0 * math.pi * i / segs
        ct, st = math.cos(theta), math.sin(theta)
        ring = []
        for j in range(tube_segs):
            phi = 2.0 * math.pi * j / tube_segs
            cp, sp = math.cos(phi), math.sin(phi)
            rr = major_r + minor_r * cp
            ring.append((minor_r * sp, cy + rr * st, cz + rr * ct))
        rings.append(ring)
    raw = []
    for i in range(segs):
        ni = (i + 1) % segs
        for j in range(tube_segs):
            nj = (j + 1) % tube_segs
            a, b, c, d = rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]
            raw.append((a, b, c))
            raw.append((a, c, d))
    mesh._add_solid_tris(bone, mat, raw, uv_scale=0.22, check_vol=False)


def _oval_grip(mesh: GearMesh, mat: str, y0: float, y1: float, rx: float, rz: float, segs: int = 8, rings_n: int = 4) -> None:
    rings = []
    for k in range(rings_n + 1):
        t = k / rings_n
        y = y0 + (y1 - y0) * t
        bulge = 1.0 + 0.08 * math.sin(t * math.pi)
        ring = []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ring.append((math.cos(ang) * rx * bulge, y, math.sin(ang) * rz * bulge))
        rings.append(ring)
    mesh.add_loft(mat, rings, uv_scale=0.18)


def build_knife_combat() -> GearMesh:
    m = GearMesh("knife_combat")
    # Ergonomic oval rubber grip with recessed ribs
    _oval_grip(m, "rubber_matte", -4.1, 3.0, 0.78, 1.04, segs=8, rings_n=3)
    for y in (-2.9, -1.6, -0.3, 1.0):
        m.add_cylinder("anodized_dark", (0, y, 0), (0, y + 0.34, 0), 0.90, 0.90, segs=8)
    # Chamfered pommel skull-crusher
    m.add_chamfer_box("anodized_gunmetal", -0.78, -5.05, -1.00, 0.78, -4.05, 1.00, c=0.26)
    # Asymmetric crossguard
    m.add_chamfer_box("anodized_gunmetal", -0.96, 2.95, -2.18, 0.96, 3.68, 1.78, c=0.24)
    # Clip-point tactical blade with beveled edge + fuller groove
    stations = [
        (3.62, -1.55, 1.18, 0.34, 0.28),
        (9.20, -1.52, 1.18, 0.33, 0.27),
        (12.10, -1.42, 1.08, 0.31, 0.25),
        (13.85, -1.18, 0.56, 0.25, 0.19),
        (15.50, -0.58, -0.18, 0.10, 0.08),
    ]
    _blade_loft(m, "blade_dark", "blade_steel", stations)
    # Spine saw serrations (4 subtle teeth)
    for i in range(4):
        sy = 4.6 + i * 0.95
        m.add_box("anodized_gunmetal", -0.22, sy, 1.10, 0.22, sy + 0.52, 1.48)
    # Fuller recess bar along both flats
    for sx in (-0.33, 0.33):
        m.add_box("anodized_dark", sx - 0.05, 4.7, 0.08, sx + 0.05, 10.9, 0.54)
    return m


def build_knife_karambit() -> GearMesh:
    m = GearMesh("knife_karambit")
    # Classic retention finger ring at pommel
    _ring_torus_x(m, "anodized_gunmetal", -5.25, 0.0, 1.32, 0.34, segs=10, tube_segs=5)
    # Curved ergonomic tan/coyote scale grip
    rings = []
    grip_pts = [
        (-3.95, 0.10, 0.72, 0.96),
        (-2.20, -0.18, 0.78, 1.04),
        (-0.40, -0.26, 0.80, 1.08),
        (1.40, -0.14, 0.76, 1.02),
        (2.95, 0.08, 0.70, 0.94),
    ]
    for y, cz, rx, rz in grip_pts:
        rings.append([(math.cos(2 * math.pi * i / 8) * rx, y, cz + math.sin(2 * math.pi * i / 8) * rz) for i in range(8)])
    m.add_loft("cordura_coyote", rings, uv_scale=0.18)
    # Rivets + bolster
    for ry in (-2.2, 1.5):
        m.add_cylinder("blade_steel", (-0.84, ry, -0.05), (0.84, ry, -0.05), 0.24, 0.24, segs=6)
    m.add_chamfer_box("anodized_gunmetal", -0.64, 2.85, -1.24, 0.64, 3.55, 1.24, c=0.22)
    # Smoothly swept hawkbill blade curving forward (-Z)
    n_seg = 6
    blade_body, blade_edge = [], []
    y_cur, z_cur = 3.40, 0.0
    segs_spec = [
        (0.0, 1.15, 0.95, 0.30),
        (18.0, 1.08, 0.90, 0.29),
        (36.0, 0.96, 0.82, 0.27),
        (54.0, 0.80, 0.70, 0.24),
        (72.0, 0.56, 0.52, 0.18),
        (88.0, 0.16, 0.18, 0.08),
    ]
    for i, (deg, front, back, hx) in enumerate(segs_spec):
        rad = math.radians(deg)
        ny, nz = math.sin(rad), math.cos(rad)  # normal toward spine (+Z)
        pe = (y_cur - ny * front, z_cur - nz * front)
        ps = (y_cur + ny * back, z_cur + nz * back)
        pm = (pe[0] + (ps[0] - pe[0]) * 0.32, pe[1] + (ps[1] - pe[1]) * 0.32)
        hxs = hx * 0.80
        blade_body.append([(-hxs, ps[0], ps[1]), (hxs, ps[0], ps[1]), (hx, pm[0], pm[1]), (-hx, pm[0], pm[1])])
        blade_edge.append([(-hx, pm[0], pm[1]), (hx, pm[0], pm[1]), (0.03, pe[0], pe[1]), (-0.03, pe[0], pe[1])])
        step = 1.95
        y_cur += step * math.cos(rad)
        z_cur -= step * math.sin(rad)
    m.add_loft("blade_dark", blade_body, uv_scale=0.16)
    m.add_loft("blade_steel", blade_edge, uv_scale=0.18)
    return m


def build_knife_push() -> GearMesh:
    m = GearMesh("knife_push")
    # Transverse T-handle grip
    m.add_cylinder("rubber_matte", (0, 0.0, -3.05), (0, 0.0, 3.05), 0.92, 0.92, segs=8)
    for rz in (-1.9, -0.65, 0.65, 1.9):
        m.add_cylinder("anodized_dark", (0, 0.0, rz - 0.16), (0, 0.0, rz + 0.16), 1.02, 1.02, segs=8)
    # Tang + guard
    m.add_chamfer_box("anodized_gunmetal", -0.58, 0.72, -0.92, 0.58, 2.55, 0.92, c=0.18)
    m.add_chamfer_box("anodized_gunmetal", -0.68, 2.45, -1.78, 0.68, 3.08, 1.78, c=0.20)
    # Symmetric diamond double-edge dagger blade
    stations = [
        (3.02, 1.68, 0.34),
        (5.10, 1.32, 0.30),
        (7.20, 0.88, 0.23),
        (9.05, 0.36, 0.13),
        (9.95, 0.04, 0.04),
    ]
    _double_edge_loft(m, "blade_dark", "blade_steel", stations)
    # Center ridge fuller
    m.add_box("anodized_gunmetal", -0.38, 3.05, -0.20, 0.38, 6.85, 0.20)
    return m


def build_tomahawk() -> GearMesh:
    m = GearMesh("tomahawk")
    # Ergonomic tapered tactical shaft
    m.add_loft("rubber_matte", [
        [(math.cos(2 * math.pi * i / 8) * 0.66, -5.0, math.sin(2 * math.pi * i / 8) * 0.84) for i in range(8)],
        [(math.cos(2 * math.pi * i / 8) * 0.72, 3.5, math.sin(2 * math.pi * i / 8) * 0.90) for i in range(8)],
        [(math.cos(2 * math.pi * i / 8) * 0.64, 14.8, math.sin(2 * math.pi * i / 8) * 0.82) for i in range(8)],
    ], uv_scale=0.16)
    for y in (-4.1, -2.5, -0.9, 0.7, 2.3):
        m.add_cylinder("anodized_dark", (0, y, 0), (0, y + 0.36, 0), 0.84, 0.84, segs=8)
    # Pommel pry cap
    m.add_chamfer_box("anodized_gunmetal", -0.78, -5.75, -1.02, 0.78, -4.85, 1.02, c=0.22)
    # Collar / eye block
    m.add_chamfer_box("anodized_gunmetal", -0.95, 11.75, -1.32, 0.95, 15.25, 1.32, c=0.26)
    # Bearded axe blade forward (-Z)
    blade_rings = [
        [(-0.62, 12.1, -1.25), (0.62, 12.1, -1.25), (0.62, 15.0, -1.25), (-0.62, 15.0, -1.25)],
        [(-0.46, 11.55, -2.85), (0.46, 11.55, -2.85), (0.46, 15.6, -2.85), (-0.46, 15.6, -2.85)],
        [(-0.28, 10.95, -4.25), (0.28, 10.95, -4.25), (0.28, 16.2, -4.25), (-0.28, 16.2, -4.25)],
    ]
    m.add_loft("blade_dark", blade_rings, uv_scale=0.15)
    edge_rings = [
        [(-0.28, 10.95, -4.25), (0.28, 10.95, -4.25), (0.28, 16.2, -4.25), (-0.28, 16.2, -4.25)],
        [(-0.04, 10.62, -5.55), (0.04, 10.62, -5.55), (0.04, 16.58, -5.55), (-0.04, 16.58, -5.55)],
    ]
    m.add_loft("blade_steel", edge_rings, uv_scale=0.18)
    # Rear armor-piercing spike (+Z)
    spike_rings = [
        [(-0.60, 12.70, 1.25), (0.60, 12.70, 1.25), (0.60, 14.70, 1.25), (-0.60, 14.70, 1.25)],
        [(-0.34, 13.05, 3.30), (0.34, 13.05, 3.30), (0.34, 14.35, 3.30), (-0.34, 14.35, 3.30)],
        [(-0.08, 13.52, 5.55), (0.08, 13.52, 5.55), (0.08, 13.92, 5.55), (-0.08, 13.92, 5.55)],
    ]
    m.add_loft("blade_dark", spike_rings, uv_scale=0.16)
    return m


def build_machete() -> GearMesh:
    m = GearMesh("machete")
    # Walnut contoured slab handle with brass rivets
    m.add_chamfer_box("wood_walnut", -0.82, -4.65, -1.08, 0.82, 3.15, 1.08, c=0.28)
    m.add_chamfer_box("wood_walnut", -0.80, -5.25, -1.52, 0.80, -4.15, 1.05, c=0.22)
    for ry in (-3.0, -0.6, 1.8):
        m.add_cylinder("brass_shell", (-0.90, ry, 0.0), (0.90, ry, 0.0), 0.25, 0.25, segs=6)
    # Bolster collar
    m.add_chamfer_box("anodized_gunmetal", -0.94, 3.08, -1.36, 0.94, 3.72, 1.32, c=0.22)
    # Long swept jungle machete blade widening toward tip
    stations = [
        (3.62, -1.58, 1.16, 0.30, 0.25),
        (11.80, -1.96, 1.20, 0.30, 0.25),
        (19.60, -2.38, 1.16, 0.28, 0.24),
        (24.60, -2.42, 0.98, 0.26, 0.22),
        (26.15, -2.08, 0.34, 0.20, 0.16),
        (27.15, -1.35, -0.45, 0.09, 0.08),
    ]
    _blade_loft(m, "blade_dark", "blade_steel", stations)
    # Spine reinforcing rib
    m.add_box("anodized_gunmetal", -0.34, 5.2, 0.62, 0.34, 23.4, 1.02)
    return m


def build_entrenching_shovel() -> GearMesh:
    m = GearMesh("entrenching_shovel")
    # Cylindrical olive shaft
    m.add_cylinder("olive_drab", (0, -4.4, 0), (0, 19.6, 0), 0.80, 0.80, segs=8)
    for y in (-3.2, -1.8, -0.4, 1.0, 2.4):
        m.add_cylinder("rubber_matte", (0, y, 0), (0, y + 0.42, 0), 0.92, 0.92, segs=8)
    # D-handle frame at bottom (-Y)
    m.add_cylinder("rubber_matte", (-2.25, -5.85, 0), (2.25, -5.85, 0), 0.62, 0.62, segs=8)
    m.add_cylinder("anodized_gunmetal", (-2.15, -5.85, 0), (-0.42, -4.15, 0), 0.42, 0.42, segs=6)
    m.add_cylinder("anodized_gunmetal", (2.15, -5.85, 0), (0.42, -4.15, 0), 0.42, 0.42, segs=6)
    # Locking collar + hinge knuckle
    m.add_cylinder("anodized_gunmetal", (0, 17.5, 0), (0, 19.6, 0), 1.06, 1.06, segs=8)
    m.add_chamfer_box("anodized_gunmetal", -1.24, 19.25, -0.78, 1.24, 20.65, 0.78, c=0.22)
    # Slight cupped pointed steel spade blade
    spade_rings = [
        [(-3.15, 20.4, -0.32), (3.15, 20.4, -0.32), (3.15, 20.4, 0.34), (-3.15, 20.4, 0.34)],
        [(-3.10, 26.8, -0.18), (3.10, 26.8, -0.18), (3.10, 26.8, 0.38), (-3.10, 26.8, 0.38)],
        [(-2.20, 28.8, -0.12), (2.20, 28.8, -0.12), (2.20, 28.8, 0.34), (-2.20, 28.8, 0.34)],
        [(-0.95, 30.5, -0.06), (0.95, 30.5, -0.06), (0.95, 30.5, 0.16), (-0.95, 30.5, 0.16)],
    ]
    m.add_loft("olive_drab_dark", spade_rings, uv_scale=0.14)
    # Sharpened tip edge trim
    m.add_loft("blade_steel", [
        [(-3.28, 21.0, -0.22), (-3.02, 21.0, -0.22), (-3.02, 26.9, -0.14), (-3.28, 26.9, -0.14)],
        [(-2.30, 28.9, -0.14), (-2.05, 28.9, -0.14), (-1.10, 30.65, -0.08), (-1.30, 30.65, -0.08)],
    ], uv_scale=0.18)
    m.add_loft("blade_steel", [
        [(3.02, 21.0, -0.22), (3.28, 21.0, -0.22), (3.28, 26.9, -0.14), (3.02, 26.9, -0.14)],
        [(2.05, 28.9, -0.14), (2.30, 28.9, -0.14), (1.30, 30.65, -0.08), (1.10, 30.65, -0.08)],
    ], uv_scale=0.18)
    # Center stiffening spine
    m.add_chamfer_box("olive_drab", -0.50, 20.4, -0.56, 0.50, 27.6, 0.58, c=0.18)
    return m


def build_crowbar() -> GearMesh:
    m = GearMesh("crowbar")
    # Hexagonal red painted steel shaft
    m.add_cylinder("handle_red", (0, -6.4, 0), (0, 22.8, 0), 0.80, 0.80, segs=6)
    for y in (-3.8, -2.1, -0.4, 1.3, 3.0):
        m.add_cylinder("rubber_matte", (0, y, 0), (0, y + 0.45, 0), 0.90, 0.90, segs=6)
    # Machined collar
    m.add_cylinder("anodized_gunmetal", (0, 20.6, 0), (0, 21.6, 0), 0.88, 0.88, segs=6)
    # Lower flat chisel pry wedge
    m.add_loft("blade_steel", [
        [(-0.72, -6.3, -0.64), (0.72, -6.3, -0.64), (0.72, -6.3, 0.64), (-0.72, -6.3, 0.64)],
        [(-0.88, -8.3, -0.22), (0.88, -8.3, -0.22), (0.88, -8.3, 0.48), (-0.88, -8.3, 0.48)],
        [(-0.96, -9.8, -0.08), (0.96, -9.8, -0.08), (0.96, -9.8, 0.08), (-0.96, -9.8, 0.08)],
    ], uv_scale=0.18)
    # Smooth curved gooseneck arc (6 stations)
    pts = []
    y, z = 22.6, 0.0
    for step_len, deg in [(1.5, 12), (1.6, 36), (1.6, 66), (1.6, 98), (1.5, 126)]:
        pts.append((0.0, y, z))
        rad = math.radians(deg)
        y += step_len * math.cos(rad)
        z -= step_len * math.sin(rad)
    pts.append((0.0, y, z))
    m.add_curved_ribbon("handle_red", pts, half_width=0.72, thickness=1.22, fixed_side=(1, 0, 0), uv_scale=0.16)
    # Split steel nail claw prongs
    tip_y, tip_z = pts[-1][1], pts[-1][2]
    dir_y, dir_z = math.cos(math.radians(130)), -math.sin(math.radians(130))
    for sx in (-0.48, 0.48):
        p0 = (sx, tip_y - dir_y * 0.25, tip_z - dir_z * 0.25)
        p1 = (sx, tip_y + dir_y * 2.15, tip_z + dir_z * 2.15)
        m.add_cylinder("blade_steel", p0, p1, 0.34, 0.14, segs=4)
    return m


def build_sledgehammer() -> GearMesh:
    m = GearMesh("sledgehammer")
    # Heavy walnut handle
    m.add_cylinder("wood_walnut", (0, -6.6, 0), (0, 31.2, 0), 0.90, 0.96, segs=8)
    for y in (-5.2, -3.7, -2.2, -0.7, 0.8, 2.3, 3.8):
        m.add_cylinder("rubber_matte", (0, y, 0), (0, y + 0.50, 0), 1.03, 1.03, segs=8)
    # Pommel cap & overstrike steel guard sleeve
    m.add_cylinder("anodized_gunmetal", (0, -7.4, 0), (0, -6.4, 0), 1.14, 1.14, segs=8)
    m.add_cylinder("anodized_gunmetal", (0, 27.6, 0), (0, 31.2, 0), 1.22, 1.22, segs=8)
    # Heavy octagonal chamfered sledge head
    m.add_chamfer_box("anodized_dark", -1.95, 31.0, -3.55, 1.95, 35.45, 3.55, c=0.52)
    # Flared striking cheeks + bright machined steel faces
    for sz in (-1, 1):
        z0 = sz * 3.30
        z1 = sz * 4.95
        z2 = sz * 5.45
        m.add_chamfer_box("anodized_gunmetal", -2.22, 30.72, min(z0, z1), 2.22, 35.72, max(z0, z1), c=0.45)
        m.add_chamfer_box("blade_steel", -1.85, 31.10, min(z1, z2), 1.85, 35.35, max(z1, z2), c=0.35)
    # High-vis yellow hazard band across center
    m.add_box("mark_yellow", -2.02, 32.0, -1.9, 2.02, 34.4, 1.9)
    # Exposed handle wedge at top of head
    m.add_chamfer_box("wood_walnut", -0.68, 35.35, -0.58, 0.68, 35.95, 0.58, c=0.12)
    return m


def build_baton() -> GearMesh:
    m = GearMesh("baton")
    # Knurled rubber grip
    m.add_cylinder("rubber_matte", (0, -5.0, 0), (0, 4.6, 0), 0.96, 0.96, segs=10)
    for y in (-4.2, -3.1, -2.0, -0.9, 0.2, 1.3, 2.4, 3.5):
        m.add_cylinder("anodized_dark", (0, y, 0), (0, y + 0.42, 0), 1.04, 1.04, segs=10)
    # Pommel glass-breaker & retention ring
    m.add_cylinder("anodized_gunmetal", (0, -5.85, 0), (0, -4.9, 0), 0.85, 1.12, segs=10)
    m.add_cylinder("anodized_gunmetal", (0, 4.45, 0), (0, 5.25, 0), 1.12, 0.92, segs=10)
    # 2-stage telescoping hardened steel shafts
    m.add_cylinder("anodized_dark", (0, 5.15, 0), (0, 13.7, 0), 0.68, 0.64, segs=10)
    m.add_cylinder("anodized_gunmetal", (0, 12.9, 0), (0, 13.8, 0), 0.75, 0.75, segs=10)
    m.add_cylinder("blade_steel", (0, 13.65, 0), (0, 21.6, 0), 0.50, 0.48, segs=10)
    # Rounded weighted striking tip
    m.add_cylinder("anodized_gunmetal", (0, 21.4, 0), (0, 22.8, 0), 0.82, 0.66, segs=10)
    m.add_cylinder("anodized_gunmetal", (0, 22.8, 0), (0, 23.25, 0), 0.66, 0.28, segs=10)
    return m


ITEMS = [
    {"id": "knife_combat",       "brand": "Kurogane Gear",    "name": "Combat Knife",       "slot": "melee", "weight": 0.45, "builder": build_knife_combat},
    {"id": "knife_karambit",     "brand": "Kurogane Gear",    "name": "Karambit",           "slot": "melee", "weight": 0.25, "builder": build_knife_karambit},
    {"id": "knife_push",         "brand": "Kestrel Tactical", "name": "Push Dagger",        "slot": "melee", "weight": 0.22, "builder": build_knife_push},
    {"id": "tomahawk",           "brand": "Bulwark Foundry",  "name": "Tactical Tomahawk",  "slot": "melee", "weight": 0.85, "builder": build_tomahawk},
    {"id": "machete",            "brand": "Seam & Steel",     "name": "Machete",            "slot": "melee", "weight": 0.72, "builder": build_machete},
    {"id": "entrenching_shovel", "brand": "Seam & Steel",     "name": "Entrenching Shovel", "slot": "melee", "weight": 1.15, "builder": build_entrenching_shovel},
    {"id": "crowbar",            "brand": "Bulwark Foundry",  "name": "Crowbar",            "slot": "melee", "weight": 1.85, "builder": build_crowbar},
    {"id": "sledgehammer",       "brand": "Bulwark Foundry",  "name": "Sledgehammer",       "slot": "melee", "weight": 4.20, "builder": build_sledgehammer},
    {"id": "baton",              "brand": "Bulwark Foundry",  "name": "Telescoping Baton",  "slot": "melee", "weight": 0.58, "builder": build_baton},
]
