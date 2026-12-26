"""Batch 2B — AK / SMG / PDW families (34 parts) — Hero Quality Pass:
zk47 (14), vs9 (3), m9k (12), k9 (3), k46 (2).

Smooth 12-16 sided barrels/tubes/suppressors/drums, sleek realistic X-widths,
open hollow trigger guards with curved triggers, rivets/dimples/Picatinny slots,
contoured wood & bakelite furniture, zero floating seams.
"""
from __future__ import annotations

import math
from ..mesh import MeshPart


# =============================================================================
# SHARED HERO-DETAIL HELPERS
# =============================================================================

def _add_hollow_trigger_guard_x(
    p: MeshPart,
    z_front: float,
    z_rear: float,
    y_top: float,
    y_bot: float,
    xh: float,
    thick: float = 0.24,
    mat: str = "phosphate",
) -> None:
    """Open hollow trigger guard built from convex segments (guaranteed outward normals)."""
    z_f_bot = z_front + 0.50
    z_r_bot = z_rear - 0.50
    p.add_prism_x([
        (z_front, y_top), (z_f_bot, y_bot),
        (z_f_bot + thick * 0.85, y_bot), (z_front + thick, y_top),
    ], -xh, xh, mat)
    p.add_box(-xh, y_bot, z_f_bot, xh, y_bot + thick, z_r_bot, mat)
    p.add_prism_x([
        (z_r_bot, y_bot), (z_rear, y_top),
        (z_rear - thick, y_top), (z_r_bot - thick * 0.85, y_bot),
    ], -xh, xh, mat)


def _add_curved_trigger_x(
    p: MeshPart,
    z_base: float,
    y_top: float,
    y_bot: float,
    xh: float = 0.13,
    mat: str = "steel",
) -> None:
    """Curved machined trigger shoe seated inside an open trigger guard."""
    ym = (y_top + y_bot) * 0.5
    p.add_prism_x([
        (z_base - 0.15, y_top), (z_base + 0.15, y_top),
        (z_base + 0.08, ym), (z_base - 0.18, ym),
    ], -xh, xh, mat)
    p.add_prism_x([
        (z_base - 0.18, ym), (z_base + 0.08, ym),
        (z_base + 0.28, y_bot), (z_base - 0.02, y_bot),
    ], -xh, xh, mat)


def _add_cyl_x(
    p: MeshPart,
    cy: float,
    cz: float,
    x0: float,
    x1: float,
    r: float,
    mat: str,
    segs: int = 8,
    cap0: bool = True,
    cap1: bool = True,
) -> None:
    """Extrude a circular polygon along the X axis (great for rivets, pins, knobs)."""
    pts = [
        (cz + math.cos(2.0 * math.pi * i / segs) * r,
         cy + math.sin(2.0 * math.pi * i / segs) * r)
        for i in range(segs)
    ]
    p.add_prism_x(pts, x0, x1, mat, cap0=cap0, cap1=cap1)


def _add_rivet_pair(
    p: MeshPart,
    x_surf: float,
    cy: float,
    cz: float,
    r: float = 0.12,
    h: float = 0.07,
    mat: str = "steel",
) -> None:
    """Symmetric stamped-receiver rivet heads on both -X and +X faces."""
    _add_cyl_x(p, cy, cz, x_surf - 0.02, x_surf + h, r, mat, segs=8)
    _add_cyl_x(p, cy, cz, -x_surf - h, -x_surf + 0.02, r, mat, segs=8)


def _add_picatinny_teeth_z(
    p: MeshPart,
    xh: float,
    y_base: float,
    z0: float,
    z1: float,
    pitch: float = 1.15,
    tooth_len: float = 0.56,
    height: float = 0.20,
    mat: str = "phosphate",
) -> None:
    """Crisp machined Picatinny rail lugs with real recessed cross-slots."""
    z = z0
    while z + tooth_len <= z1 + 1e-4:
        p.add_beveled_box_z(-xh, y_base, z, xh, y_base + height, z + tooth_len, 0.05, mat)
        z += pitch


def _add_side_picatinny_z(
    p: MeshPart,
    x_surf: float,
    side: int,
    y_mid: float,
    yh: float,
    z0: float,
    z1: float,
    pitch: float = 1.25,
    tooth_len: float = 0.62,
    depth: float = 0.18,
    mat: str = "phosphate",
) -> None:
    """Side-mounted Picatinny rail lugs (side=+1 for +X, -1 for -X)."""
    x_inner = x_surf - side * 0.03
    x_outer = x_surf + side * depth
    x0, x1 = (x_inner, x_outer) if side > 0 else (x_outer, x_inner)
    z = z0
    while z + tooth_len <= z1 + 1e-4:
        p.add_beveled_box_z(x0, y_mid - yh, z, x1, y_mid + yh, z + tooth_len, 0.04, mat)
        z += pitch


# =============================================================================
# ZARYA ZK-47 (7.62x39mm AKM / AK-74 — Hero Quality Pass)
# =============================================================================

def build_zk47_receiver() -> MeshPart:
    p = MeshPart("zk47_receiver")
    # Slimmer stamped AK sheet-metal receiver body (X: ±1.24, Y: -2.18..0.72, Z: -7.50..9.50)
    p.add_beveled_box_z(-1.24, -2.18, -7.50, 1.24, 0.72, 9.50, 0.20, "phosphate")
    # Lower receiver stiffening crease / rail step
    p.add_box(-1.28, -2.02, -7.35, -1.21, -1.68, 9.35, "blued_steel")
    p.add_box(1.21, -2.02, -7.35, 1.28, -1.68, 9.35, "blued_steel")
    # Magazine dimples (stamped ovals above magwell)
    for side in (-1.0, 1.0):
        x0 = 1.20 if side > 0 else -1.27
        x1 = 1.27 if side > 0 else -1.20
        p.add_beveled_box_z(x0, -1.52, -4.65, x1, -0.96, -2.45, 0.03, "cavity")
    # Front trunnion rivets (3 per side), center support rivet, rear trunnion rivets (2 per side)
    for cy, cz in ((-0.25, -6.70), (-1.20, -6.65), (-0.65, -5.65), (-1.45, -1.35), (-0.25, 8.20), (-1.25, 8.35)):
        _add_rivet_pair(p, 1.24, cy, cz, r=0.13, h=0.07, mat="steel")
    # Front trunnion & rear sight block hump
    p.add_beveled_box_z(-1.18, 0.58, -7.52, 1.18, 2.52, -3.50, 0.22, "blued_steel")
    # Side lightening cuts on rear sight block
    p.add_box(-1.21, 1.25, -6.55, -1.14, 1.85, -4.65, "cavity")
    p.add_box(1.14, 1.25, -6.55, 1.21, 1.85, -4.65, "cavity")
    # Classic AK tangent rear sight ramp + sliding notch leaf + side ears (clean Panel 04)
    p.add_prism_x([(-7.15, 2.48), (-3.65, 2.48), (-4.12, 2.74), (-6.85, 2.74)], -0.58, 0.58, "steel")
    p.add_box(-0.56, 2.68, -4.80, -0.18, 2.94, -4.25, "phosphate")
    p.add_box(0.18, 2.68, -4.80, 0.56, 2.94, -4.25, "phosphate")
    p.add_box(-0.62, 2.66, -6.10, 0.62, 2.86, -5.65, "blued_steel")  # elevation slider
    # Recessed right-side ejection port (+X) with machined steel bolt carrier & hooked charging handle
    p.add_box(1.16, -0.45, -3.85, 1.27, 0.62, 0.85, "cavity", skip=("nx",))
    p.add_beveled_box_z(1.18, -0.34, -3.65, 1.32, 0.52, 0.10, 0.05, "steel")
    p.add_prism_x([(-3.55, -0.10), (-2.80, -0.10), (-2.95, 0.44), (-3.45, 0.44)], 1.28, 2.28, "steel")
    _add_cyl_x(p, 0.18, -3.20, 2.15, 2.52, 0.24, "steel", segs=10)
    # Iconic sweeping AK stamped selector lever (right side +X)
    _add_cyl_x(p, -0.45, 5.75, 1.20, 1.46, 0.28, "steel", segs=10)
    p.add_prism_x([(-1.60, -0.58), (5.85, -0.18), (5.85, 0.34), (-1.45, -0.02)], 1.25, 1.42, "steel")
    # Selector finger shelf
    p.add_beveled_box_z(1.38, -0.56, -1.60, 1.72, -0.36, -0.65, 0.05, "steel")
    # Flared AK magwell / paddle release housing
    p.add_beveled_box_z(-1.18, -2.72, -5.80, 1.18, -2.10, -1.00, 0.16, "phosphate")
    # Mag release catch & guard wings
    p.add_box(-0.56, -2.92, -1.16, -0.36, -2.10, -0.68, "phosphate")
    p.add_box(0.36, -2.92, -1.16, 0.56, -2.10, -0.68, "phosphate")
    p.add_prism_x([(-0.98, -2.12), (-0.72, -2.12), (-0.42, -3.38), (-0.68, -3.44)], -0.32, 0.32, "steel")
    # Open hollow AK trigger guard & curved trigger shoe
    _add_hollow_trigger_guard_x(p, z_front=-0.62, z_rear=3.45, y_top=-2.10, y_bot=-4.02, xh=0.28, thick=0.24, mat="phosphate")
    _add_curved_trigger_x(p, z_base=1.65, y_top=-2.18, y_bot=-3.42, xh=0.13, mat="steel")
    # Side dovetail optic rail bracket (left side -X) with rivets
    p.add_beveled_box_z(-1.42, -1.28, -0.45, -1.20, -0.18, 6.85, 0.07, "gunmetal")
    p.add_box(-1.46, -0.92, 0.55, -1.39, -0.52, 2.35, "cavity")
    p.add_box(-1.46, -0.92, 3.65, -1.39, -0.52, 5.45, "cavity")
    for cz in (0.10, 3.00, 6.15):
        _add_cyl_x(p, -0.72, cz, -1.50, -1.38, 0.12, "steel", segs=8)
    # Rear trunnion tang stub
    p.add_beveled_box_z(-0.88, -1.85, 9.35, 0.88, 0.55, 9.72, 0.14, "blued_steel")
    return p


def build_zk47_cover() -> MeshPart:
    """Ribbed stamped AK dust cover (sleek X width matching receiver)."""
    p = MeshPart("zk47_cover")
    p.add_beveled_box_z(-1.20, -0.02, 0.0, 1.20, 1.32, 15.38, 0.42, "blued_steel")
    for z in (1.9, 4.6, 7.3, 10.0, 12.7):
        p.add_beveled_box_z(-0.98, 1.18, z, 0.98, 1.44, z + 0.62, 0.08, "phosphate")
    # Rear recoil-spring guide button
    p.add_beveled_box_z(-0.46, 0.18, 15.18, 0.46, 0.88, 15.72, 0.08, "steel")
    return p


def build_zk47_cover_rail() -> MeshPart:
    """Railed dust cover (AK-12 / B-33 style) with crisp Picatinny teeth."""
    p = MeshPart("zk47_cover_rail")
    p.add_beveled_box_z(-1.22, -0.02, 0.0, 1.22, 1.32, 15.38, 0.36, "gunmetal")
    p.add_beveled_box_z(-0.96, 1.22, 0.15, 0.96, 1.54, 15.12, 0.10, "phosphate")
    _add_picatinny_teeth_z(p, 1.02, 1.50, 0.45, 14.90, pitch=1.18, tooth_len=0.58, height=0.22, mat="phosphate")
    p.add_beveled_box_z(-0.46, 0.18, 15.18, 0.46, 0.88, 15.72, 0.08, "steel")
    return p


def build_zk47_barrel() -> MeshPart:
    """16-sided smooth AK barrel, cleaning rod, 45° gas block, A-frame front sight tower."""
    p = MeshPart("zk47_barrel")
    # Smooth 16-sided stepped barrel profile
    p.add_oct_cyl_z(0.0, 0.0, -11.50, 0.12, 0.66, 0.72, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.25, -11.50, 0.58, 0.64, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -22.10, -21.25, 0.64, 0.64, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # Underbarrel cleaning rod (10-sided brushed steel) + jag tip
    p.add_oct_cyl_z(0.0, -0.78, -19.80, -0.80, 0.14, 0.14, "steel", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -0.78, -20.10, -19.65, 0.20, 0.20, "steel", segs=10, cap0=True, cap1=True)
    # 45-degree gas block with bayonet/cleaning-rod lug
    p.add_oct_cyl_z(0.0, 0.0, -13.95, -11.80, 0.76, 0.76, "phosphate", segs=16, cap0=True, cap1=True)
    p.add_prism_x([(-13.85, 0.15), (-11.95, 0.15), (-11.45, 1.82), (-12.85, 1.82)], -0.58, 0.58, "phosphate")
    p.add_beveled_box_z(-0.34, -1.06, -13.65, 0.34, -0.52, -12.35, 0.06, "blued_steel")
    # Barrel collar under front sight base
    p.add_oct_cyl_z(0.0, 0.0, -19.95, -18.00, 0.74, 0.74, "blued_steel", segs=16, cap0=True, cap1=True)
    # Classic AK front A-frame sight tower + protective ears + center post
    p.add_prism_x([(-19.85, -0.25), (-18.10, -0.25), (-18.45, 2.25), (-19.45, 2.25)], -0.56, 0.56, "blued_steel")
    p.add_closed_frame_z(-0.58, 1.98, 0.58, 2.86, -0.32, 2.12, 0.32, 2.74, -19.45, -18.45, "phosphate")
    p.add_oct_cyl_y(0.0, -18.95, 2.02, 2.66, 0.10, 0.08, "steel", segs=8, cap0=False, cap1=True)
    return p


def build_zk47_brake() -> MeshPart:
    """Classic AKM slant muzzle brake (16-sided collar + angled spoon cut)."""
    p = MeshPart("zk47_brake")
    p.add_oct_cyl_z(0.0, 0.0, -1.48, 0.08, 0.70, 0.70, "blued_steel", segs=16, cap0=True, cap1=True, lens_cap0="cavity")
    # Slight collar step / detent groove
    p.add_oct_cyl_z(0.0, 0.0, -0.35, 0.06, 0.74, 0.74, "phosphate", segs=16, cap0=True, cap1=True)
    # Classic angled slant scoop
    p.add_prism_x([(-2.65, -0.62), (-1.42, -0.62), (-1.42, 0.62), (-1.95, 0.62)], -0.58, 0.58, "phosphate")
    p.add_oct_cyl_z(0.0, 0.0, -1.52, -1.42, 0.44, 0.44, "cavity", segs=12, cap0=True, cap1=True)
    return p


def build_zk47_gas_tube() -> MeshPart:
    """12-sided steel gas tube + contoured laminated wood upper handguard."""
    p = MeshPart("zk47_gas_tube")
    p.add_oct_cyl_z(0.0, 0.0, -13.95, 0.12, 0.52, 0.52, "blued_steel", segs=12, cap0=True, cap1=False)
    # Contoured laminated wood upper gas-tube cover
    p.add_beveled_box_z(-1.08, -0.44, -10.85, 1.08, 0.74, -1.35, 0.34, "wood")
    # End retainer steel ferrules
    p.add_beveled_box_z(-1.02, -0.46, -11.15, 1.02, 0.68, -10.75, 0.24, "blued_steel")
    p.add_beveled_box_z(-1.02, -0.46, -1.42, 1.02, 0.68, -1.02, 0.24, "blued_steel")
    return p


def build_zk47_handguard_wood() -> MeshPart:
    """Contoured laminated AKM wooden lower handguard with palm swells & vents."""
    p = MeshPart("zk47_handguard_wood")
    # Sleeker contoured wood lower handguard
    p.add_beveled_box_z(-1.48, -2.08, -11.40, 1.48, 0.72, -0.02, 0.48, "wood")
    # Ergonomic sculpted palm swells
    p.add_beveled_box_z(-1.60, -1.62, -9.20, 1.60, 0.30, -2.65, 0.40, "wood")
    # Dark horizontal cooling vent recesses (3 per side)
    for z in (-9.6, -7.2, -4.8):
        p.add_box(1.42, 0.32, z, 1.54, 0.56, z + 1.55, "cavity", skip=("nx",))
        p.add_box(-1.54, 0.32, z, -1.42, 0.56, z + 1.55, "cavity", skip=("px",))
    # Front retainer steel cap + sling loop
    p.add_beveled_box_z(-1.32, -1.78, -11.55, 1.32, 0.78, -10.65, 0.28, "blued_steel")
    p.add_box(-1.50, -0.82, -11.35, -1.28, -0.30, -10.95, "steel")
    return p


def build_zk47_handguard_rail() -> MeshPart:
    """Sleek tactical aluminum AK handguard with machined Picatinny rails."""
    p = MeshPart("zk47_handguard_rail")
    p.add_beveled_box_z(-1.42, -2.05, -11.45, 1.42, 0.72, -0.02, 0.30, "gunmetal")
    p.add_beveled_box_z(-0.96, -2.35, -11.25, 0.96, -1.98, -0.25, 0.10, "phosphate")
    _add_picatinny_teeth_z(p, 0.98, -2.55, -11.05, -0.45, pitch=1.18, tooth_len=0.58, height=0.22, mat="phosphate")
    _add_side_picatinny_z(p, 1.40, 1, -0.55, 0.42, -10.85, -0.85, pitch=1.35, tooth_len=0.66, depth=0.18, mat="phosphate")
    _add_side_picatinny_z(p, -1.40, -1, -0.55, 0.42, -10.85, -0.85, pitch=1.35, tooth_len=0.66, depth=0.18, mat="phosphate")
    for z in (-10.4, -8.0, -5.6, -3.2):
        p.add_box(1.36, -1.48, z, 1.46, -1.05, z + 1.25, "cavity", skip=("nx",))
        p.add_box(-1.46, -1.48, z, -1.36, -1.05, z + 1.25, "cavity", skip=("px",))
    return p


def build_zk47_grip() -> MeshPart:
    """Slender contoured bakelite AK pistol grip with steel ferrule & base screw."""
    p = MeshPart("zk47_grip")
    p.add_beveled_box_z(-0.92, -0.25, -1.08, 0.92, 0.28, 1.38, 0.18, "phosphate")
    p.add_swept_chamfer_x([
        (-0.95, 1.32, 0.25, 0.88),
        (-0.52, 1.66, -1.45, 0.92),
        (0.08, 2.20, -3.45, 0.96),
        (0.68, 2.84, -5.18, 0.98),
    ], "bakelite", ch=0.22)
    # Grip screw baseplate
    p.add_beveled_box_z(-0.84, -5.28, 0.72, 0.84, -5.06, 2.76, 0.10, "phosphate")
    return p


def build_zk47_magazine() -> MeshPart:
    """Iconic curved 30-rd AK bakelite magazine with molded ribs & steel floorplate."""
    p = MeshPart("zk47_magazine")
    sections = [
        (-1.44, 1.88, 1.55, 0.88),
        (-1.62, 1.76, -0.35, 0.96),
        (-1.98, 1.42, -2.35, 0.98),
        (-2.50, 0.94, -4.40, 1.00),
        (-3.16, 0.30, -6.50, 1.02),
        (-3.95, -0.45, -8.50, 1.04),
        (-4.72, -1.16, -9.90, 1.05),
    ]
    p.add_swept_rect_x(sections, "bakelite")
    # Front/rear steel locking lugs at top
    p.add_beveled_box_z(-0.76, 0.35, -1.78, 0.76, 1.15, -1.28, 0.08, "phosphate")
    p.add_beveled_box_z(-0.76, 0.15, 1.72, 0.76, 0.95, 2.25, 0.08, "phosphate")
    # Molded vertical spine rib along back edge
    spine_secs = [(z0 + 0.08, z1 + 0.22, y, 0.32) for z0, z1, y, _ in sections[1:-1]]
    p.add_swept_rect_x(spine_secs, "bakelite")
    # Stamped steel floorplate
    p.add_swept_rect_x([
        (-4.84, -1.26, -9.82, 1.09),
        (-5.02, -1.42, -10.22, 1.09),
    ], "phosphate")
    return p


def build_zk47_magazine_long() -> MeshPart:
    """Long 40-rd RPK curved steel magazine with longitudinal stiffening ribs."""
    p = MeshPart("zk47_magazine_long")
    sections = [
        (-1.44, 1.88, 1.55, 0.88),
        (-1.68, 1.72, -0.85, 0.96),
        (-2.18, 1.24, -3.35, 0.98),
        (-2.88, 0.56, -5.85, 1.00),
        (-3.78, -0.30, -8.35, 1.02),
        (-4.88, -1.35, -10.65, 1.04),
        (-6.12, -2.52, -12.15, 1.05),
        (-6.88, -3.22, -12.68, 1.06),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    # Steel floorplate
    p.add_swept_rect_x([
        (-7.14, -3.45, -12.56, 1.10),
        (-7.32, -3.60, -12.92, 1.10),
    ], "phosphate")
    return p


def build_zk47_drum() -> MeshPart:
    """Heavy 75-rd steel AK drum (16-sided circular housing with embossed rings)."""
    p = MeshPart("zk47_drum")
    p.add_beveled_box_z(-0.96, -3.20, -1.65, 0.96, 1.58, 1.65, 0.20, "phosphate")
    p.add_oct_cyl_z(0.0, -5.45, -2.26, 2.26, 3.55, 3.55, "blued_steel", segs=16, cap0=True, cap1=True)
    # Embossed concentric rings on front & rear faces
    p.add_oct_cyl_z(0.0, -5.45, -2.38, -2.24, 2.55, 2.55, "phosphate", segs=16, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -5.45, -2.44, -2.34, 1.45, 1.45, "steel", segs=12, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -5.45, 2.24, 2.38, 2.55, 2.55, "phosphate", segs=16, cap0=False, cap1=True)
    p.add_oct_cyl_z(0.0, -5.45, 2.34, 2.44, 1.45, 1.45, "steel", segs=12, cap0=False, cap1=True)
    # Winding key bar on front face
    p.add_beveled_box_z(-0.34, -6.20, -2.56, 0.34, -4.70, -2.40, 0.05, "steel")
    return p


def build_zk47_stock_wood() -> MeshPart:
    """Contoured laminated wood AKM buttstock with sleek comb, wrist & steel buttplate."""
    p = MeshPart("zk47_stock_wood")
    # Wrist transition socket into rear trunnion
    p.add_prism_x([
        (-0.35, -1.18), (2.40, -1.35), (2.40, 0.90), (-0.35, 0.94)
    ], -1.04, 1.04, "wood")
    # Contoured main buttstock body (sleek X: ±1.06)
    p.add_prism_x([
        (2.25, -1.35), (14.85, -4.95), (14.85, 0.80), (2.25, 0.90)
    ], -1.06, 1.06, "wood")
    # Slight lower cheek/comb highlight chamfer
    p.add_beveled_box_z(-0.92, -1.25, 1.60, 0.92, 0.98, 14.55, 0.24, "wood")
    # Stamped blued steel buttplate + trapdoor boss
    p.add_beveled_box_z(-1.10, -5.08, 14.78, 1.10, 0.88, 15.56, 0.22, "blued_steel")
    p.add_beveled_box_z(-0.56, -3.15, 15.48, 0.56, -1.25, 15.68, 0.08, "phosphate")
    # Rear tang mounting screw
    p.add_oct_cyl_y(0.0, 1.15, 0.84, 1.02, 0.16, 0.16, "steel", segs=8)
    # Sling swivel loop on left side
    p.add_box(-1.26, -3.35, 11.40, -1.02, -2.15, 12.15, "steel")
    return p


def build_zk47_stock_folding() -> MeshPart:
    """AKS-74 skeletal side-folding triangle steel stock."""
    p = MeshPart("zk47_stock_folding")
    p.add_beveled_box_z(-1.12, -1.25, -0.05, 1.12, 1.00, 1.20, 0.20, "blued_steel")
    # Hinge pin
    p.add_oct_cyl_y(-1.08, 0.55, -1.32, 1.10, 0.22, 0.22, "steel", segs=10)
    # Tapered upper & lower stamped struts
    p.add_prism_x([(1.05, 0.28), (14.15, 0.42), (14.15, 0.94), (1.05, 0.88)], -0.40, 0.40, "phosphate")
    p.add_prism_x([(1.05, -1.12), (14.15, -4.82), (14.15, -4.22), (1.05, -0.52)], -0.40, 0.40, "phosphate")
    # Mid cross-brace
    p.add_prism_x([(8.20, -2.95), (8.65, -3.10), (8.65, 0.48), (8.20, 0.48)], -0.32, 0.32, "phosphate")
    # Ribbed rubber buttpad
    p.add_beveled_box_z(-1.02, -5.00, 13.85, 1.02, 1.00, 14.68, 0.20, "rubber")
    return p


# =============================================================================
# ZARYA VS-9 (9x39mm AS VAL / VSS Vintorez — Hero Quality Pass)
# =============================================================================

def build_vs9_receiver() -> MeshPart:
    """Dedicated sculpted 9x39mm receiver with prominent dovetail optic rail."""
    p = MeshPart("vs9_receiver")
    # Sleek milled-style receiver body
    p.add_beveled_box_z(-1.22, -2.16, -7.50, 1.22, 0.72, 9.50, 0.24, "phosphate")
    # Milled chamfered lightening panels on both sides
    p.add_box(-1.25, -1.38, -5.85, -1.19, -0.62, -2.35, "cavity")
    p.add_box(1.19, -1.38, -5.85, 1.25, -0.62, -2.35, "cavity")
    # Front trunnion / suppressor mount block
    p.add_beveled_box_z(-1.24, -0.52, -7.54, 1.24, 2.15, -3.55, 0.24, "blued_steel")
    # Low-profile rear sight block & tangent notch leaf
    p.add_prism_x([(-6.95, 2.12), (-3.85, 2.12), (-4.25, 2.40), (-6.70, 2.40)], -0.56, 0.56, "steel")
    p.add_box(-0.54, 2.34, -4.90, -0.18, 2.60, -4.35, "phosphate")
    p.add_box(0.18, 2.34, -4.90, 0.54, 2.60, -4.35, "phosphate")
    # Rivets along receiver
    for cy, cz in ((-0.25, -6.70), (-1.20, -6.65), (-0.30, 8.20), (-1.25, 8.35)):
        _add_rivet_pair(p, 1.22, cy, cz, r=0.12, h=0.06, mat="steel")
    # Right-side ejection port with dark cavity + brushed steel bolt carrier & curved handle
    p.add_box(1.14, -0.45, -3.65, 1.25, 0.62, 0.95, "cavity", skip=("nx",))
    p.add_beveled_box_z(1.16, -0.34, -3.45, 1.30, 0.52, 0.15, 0.05, "steel")
    p.add_prism_x([(-3.35, -0.12), (-2.65, -0.12), (-2.78, 0.42), (-3.25, 0.42)], 1.26, 2.24, "steel")
    _add_cyl_x(p, 0.15, -3.02, 2.12, 2.48, 0.23, "steel", segs=10)
    # Iconic sweeping safety selector lever (right side)
    _add_cyl_x(p, -0.45, 5.75, 1.18, 1.42, 0.26, "steel", segs=10)
    p.add_prism_x([(-1.45, -0.58), (5.85, -0.18), (5.85, 0.34), (-1.35, -0.02)], 1.23, 1.39, "steel")
    # Flared magwell & paddle release
    p.add_beveled_box_z(-1.16, -2.68, -5.75, 1.16, -2.08, -1.00, 0.16, "phosphate")
    p.add_prism_x([(-0.98, -2.10), (-0.72, -2.10), (-0.42, -3.32), (-0.68, -3.38)], -0.30, 0.30, "steel")
    # Open hollow trigger guard & curved steel trigger
    _add_hollow_trigger_guard_x(p, z_front=-0.62, z_rear=3.40, y_top=-2.08, y_bot=-3.98, xh=0.28, thick=0.24, mat="phosphate")
    _add_curved_trigger_x(p, z_base=1.65, y_top=-2.16, y_bot=-3.40, xh=0.13, mat="steel")
    # Prominent left-side Russian dovetail optic rail with lightening cuts
    p.add_beveled_box_z(-1.46, -1.32, -0.75, -1.18, -0.08, 7.15, 0.08, "gunmetal")
    p.add_box(-1.50, -0.94, 0.25, -1.42, -0.48, 2.40, "cavity")
    p.add_box(-1.50, -0.94, 3.80, -1.42, -0.48, 5.95, "cavity")
    for cz in (-0.25, 3.10, 6.55):
        _add_cyl_x(p, -0.70, cz, -1.54, -1.42, 0.12, "steel", segs=8)
    # Rear tang stub
    p.add_beveled_box_z(-0.88, -1.85, 9.35, 0.88, 0.55, 9.72, 0.14, "blued_steel")
    return p


def build_vs9_barrel() -> MeshPart:
    """16-sided large-diameter matte integrally suppressed 9x39mm barrel shroud."""
    p = MeshPart("vs9_barrel")
    # Base mounting collar
    p.add_oct_cyl_z(0.0, 0.0, -1.60, 0.18, 1.24, 1.26, "blued_steel", segs=16, cap0=True, cap1=False)
    # Main 16-sided matte suppressor tube
    p.add_oct_cyl_z(0.0, 0.0, -12.10, -1.60, 1.16, 1.18, "phosphate", segs=16, cap0=False, cap1=False)
    # Subtle machined expansion rings along shroud (low-glare matte contrast)
    for z in (-3.6, -6.2, -8.8):
        p.add_oct_cyl_z(0.0, 0.0, z - 0.14, z + 0.14, 1.19, 1.19, "gunmetal", segs=16, cap0=True, cap1=True)
    # Front endcap with dark recessed bore
    p.add_oct_cyl_z(0.0, 0.0, -12.66, -12.10, 1.20, 1.20, "blued_steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -12.70, -12.60, 0.48, 0.48, "cavity", segs=12, cap0=True, cap1=False)
    # Front sight tower with protective twin ears & center post (clean Panel 04)
    p.add_beveled_box_z(-0.56, 1.02, -11.95, 0.56, 1.52, -10.85, 0.10, "blued_steel")
    p.add_closed_frame_z(-0.54, 1.48, 0.54, 2.38, -0.30, 1.62, 0.30, 2.26, -11.75, -11.05, "phosphate")
    p.add_oct_cyl_y(0.0, -11.40, 1.56, 2.18, 0.09, 0.07, "steel", segs=8, cap0=False, cap1=True)
    # Slim top handguard rib strip near receiver
    p.add_beveled_box_z(-0.76, 1.02, -5.60, 0.76, 1.38, -0.05, 0.16, "phosphate")
    return p


def build_vs9_magazine() -> MeshPart:
    """Curved 20-rd 9x39mm waffle-ribbed matte polymer magazine."""
    p = MeshPart("vs9_magazine")
    sections = [
        (-1.38, 1.88, 1.56, 0.88),
        (-1.54, 1.74, -0.55, 0.94),
        (-1.86, 1.44, -2.75, 0.96),
        (-2.32, 0.98, -5.05, 0.98),
        (-2.88, 0.42, -7.20, 1.00),
        (-3.26, 0.04, -8.55, 1.02),
    ]
    p.add_swept_rect_x(sections, "phosphate")
    # Horizontal waffle stiffening ribs along sides
    for y_rib in (-1.2, -2.6, -4.0, -5.4, -6.8):
        z_shift = -0.18 * abs(y_rib)
        p.add_box(-1.02, y_rib - 0.14, -1.55 + z_shift, -0.94, y_rib + 0.14, 1.35 + z_shift, "gunmetal")
        p.add_box(0.94, y_rib - 0.14, -1.55 + z_shift, 1.02, y_rib + 0.14, 1.35 + z_shift, "gunmetal")
    # Locking lugs at top
    p.add_beveled_box_z(-0.72, 0.35, -1.68, 0.72, 1.15, -1.22, 0.08, "blued_steel")
    # Tapered rubber floorplate
    p.add_swept_rect_x([
        (-3.36, -0.06, -8.46, 1.06),
        (-3.52, -0.22, -8.92, 1.08),
    ], "rubber")
    return p


# =============================================================================
# MAREK M9K (9x19mm MP5-pattern SMG — Hero Quality Pass)
# =============================================================================

def build_m9k_receiver() -> MeshPart:
    """Iconic MP5 stamped tubular upper spine, lower polymer housing, diopter drum sight."""
    p = MeshPart("m9k_receiver")
    # Tubular 16-sided stamped upper receiver spine (sleek r=1.22)
    p.add_oct_cyl_z(0.0, 0.56, -6.02, 7.05, 1.22, 1.22, "blued_steel", segs=16, cap0=True, cap1=True)
    # Recessed right-side ejection port (+X) with brushed steel bolt body
    p.add_box(1.12, 0.10, -3.95, 1.26, 0.98, -0.45, "cavity", skip=("nx",))
    p.add_beveled_box_z(1.14, 0.20, -3.75, 1.29, 0.88, -0.85, 0.05, "steel")
    # Sleek contoured polymer lower trigger housing
    p.add_beveled_box_z(-1.14, -2.42, -1.55, 1.14, 0.20, 6.95, 0.22, "phosphate")
    # Angled chamfered 9mm magwell with flared mouth lip
    p.add_beveled_box_z(-1.12, -4.16, -5.40, 1.12, -0.20, -1.25, 0.20, "blued_steel")
    p.add_beveled_box_z(-1.20, -4.24, -5.50, 1.20, -3.86, -1.16, 0.10, "phosphate")
    # Paddle magazine release behind magwell
    p.add_prism_x([(-1.22, -2.55), (-0.98, -2.55), (-0.75, -3.92), (-1.00, -3.98)], -0.32, 0.32, "steel")
    # Open hollow rounded MP5 trigger guard + curved steel trigger
    _add_hollow_trigger_guard_x(p, z_front=-0.95, z_rear=2.45, y_top=-2.35, y_bot=-3.95, xh=0.28, thick=0.24, mat="phosphate")
    _add_curved_trigger_x(p, z_base=0.82, y_top=-2.42, y_bot=-3.42, xh=0.13, mat="steel")
    # Ambidextrous selector lever (left & right)
    _add_cyl_x(p, -1.55, 4.10, 1.12, 1.32, 0.24, "steel", segs=10)
    p.add_prism_x([(2.85, -1.68), (4.20, -1.68), (4.20, -1.42), (2.85, -1.42)], 1.16, 1.30, "steel")
    _add_cyl_x(p, -1.55, 4.10, -1.32, -1.12, 0.24, "steel", segs=10)
    p.add_prism_x([(2.85, -1.68), (4.20, -1.68), (4.20, -1.42), (2.85, -1.42)], -1.30, -1.16, "steel")
    # Receiver takedown push-pins
    for cy, cz in ((-0.85, -1.15), (-0.85, 6.25)):
        _add_rivet_pair(p, 1.14, cy, cz, r=0.18, h=0.07, mat="steel")
    # Top claw-mount weld rail with machined Picatinny teeth
    p.add_beveled_box_z(-0.90, 1.48, -5.20, 0.90, 1.72, 6.10, 0.10, "phosphate")
    _add_picatinny_teeth_z(p, 0.94, 1.66, -4.95, 4.85, pitch=1.18, tooth_len=0.56, height=0.18, mat="phosphate")
    # Iconic rotating cylindrical MP5 rear diopter drum sight (rear top)
    p.add_oct_cyl_y(0.0, 5.55, 1.72, 2.52, 0.56, 0.56, "blued_steel", segs=14, cap0=False, cap1=True)
    p.add_box(-0.62, 2.02, 5.30, -0.22, 2.68, 5.82, "phosphate")
    p.add_box(0.22, 2.02, 5.30, 0.62, 2.68, 5.82, "phosphate")
    return p


def build_m9k_barrel_short() -> MeshPart:
    """16-sided smooth MP5 9x19mm short barrel with 3-lug muzzle tip."""
    p = MeshPart("m9k_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -7.45, 0.12, 0.56, 0.64, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -8.14, -7.45, 0.64, 0.64, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # 3-lug suppressor adapter bosses
    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0)
        cx = math.cos(ang) * 0.62
        cy = math.sin(ang) * 0.62
        p.add_oct_cyl_z(cx, cy, -7.90, -7.50, 0.12, 0.12, "phosphate", segs=8, cap0=True, cap1=True)
    return p


def build_m9k_barrel_long() -> MeshPart:
    """16-sided smooth MP5 9x19mm long barrel with 3-lug muzzle tip."""
    p = MeshPart("m9k_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -11.40, 0.12, 0.56, 0.64, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -12.18, -11.40, 0.64, 0.64, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    for i in range(3):
        ang = i * (2.0 * math.pi / 3.0)
        cx = math.cos(ang) * 0.62
        cy = math.sin(ang) * 0.62
        p.add_oct_cyl_z(cx, cy, -11.95, -11.55, 0.12, 0.12, "phosphate", segs=8, cap0=True, cap1=True)
    return p


def build_m9k_barrel_silent() -> MeshPart:
    """MP5SD integrally suppressed thick 16-sided ribbed shroud."""
    p = MeshPart("m9k_barrel_silent")
    p.add_oct_cyl_z(0.0, 0.0, -15.72, 0.12, 1.18, 1.22, "phosphate", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    # Ribbed matte rubber suppressor sleeves
    for z in (-14.7, -12.9, -11.1, -9.3, -7.5, -5.7):
        p.add_oct_cyl_z(0.0, 0.0, z - 0.62, z, 1.25, 1.25, "rubber", segs=16, cap0=True, cap1=True)
    # Recessed dark muzzle bore
    p.add_oct_cyl_z(0.0, 0.0, -15.76, -15.66, 0.44, 0.44, "cavity", segs=12, cap0=True, cap1=False)
    return p


def _add_m9k_cocking_tube_and_sight(p: MeshPart, z_end: float = -6.52) -> None:
    """Iconic MP5 tubular cocking handle tube, angled steel knob & hooded circular front sight."""
    # 12-sided tubular cocking handle tube
    p.add_oct_cyl_z(0.0, 1.18, z_end, 0.06, 0.56, 0.56, "blued_steel", segs=12, cap0=True, cap1=False)
    # Cocking slot cutout (left side)
    p.add_box(-0.60, 1.04, z_end + 0.55, -0.46, 1.32, z_end + 3.85, "cavity", skip=("px",))
    # Angled steel cocking handle knob
    p.add_prism_x([(z_end + 0.72, 1.04), (z_end + 1.22, 1.04), (z_end + 1.48, 1.42), (z_end + 0.98, 1.42)], -1.78, -0.52, "steel")
    _add_cyl_x(p, 1.24, z_end + 1.20, -1.96, -1.68, 0.22, "rubber", segs=10)
    # Iconic hooded circular front sight tower (twin ring frame + centered post)
    p.add_beveled_box_z(-0.56, 0.45, z_end - 0.12, 0.56, 1.72, z_end + 0.85, 0.10, "blued_steel")
    p.add_closed_frame_z(-0.58, 1.65, 0.58, 2.75, -0.34, 1.84, 0.34, 2.58, z_end + 0.02, z_end + 0.68, "phosphate")
    p.add_oct_cyl_y(0.0, z_end + 0.35, 1.78, 2.42, 0.09, 0.07, "steel", segs=8, cap0=False, cap1=True)


def build_m9k_handguard_poly() -> MeshPart:
    """Classic contoured MP5 slim/tropical polymer handguard w/ ribs, cocking tube & sight."""
    p = MeshPart("m9k_handguard_poly")
    p.add_beveled_box_z(-1.42, -1.98, -6.48, 1.42, 1.24, 0.04, 0.54, "phosphate")
    # Horizontal molded grip ribs
    for z in (-5.7, -4.5, -3.3, -2.1):
        p.add_box(-1.48, -1.35, z, -1.36, -0.35, z + 0.45, "gunmetal")
        p.add_box(1.36, -1.35, z, 1.48, -0.35, z + 0.45, "gunmetal")
    _add_m9k_cocking_tube_and_sight(p, z_end=-6.50)
    return p


def build_m9k_handguard_slotted() -> MeshPart:
    """Sleek aluminum M-LOK MP5 handguard with vent slots, cocking tube & hooded sight."""
    p = MeshPart("m9k_handguard_slotted")
    p.add_beveled_box_z(-1.38, -1.48, -6.32, 1.38, 1.18, 0.04, 0.36, "gunmetal")
    for z in (-5.2, -3.2, -1.4):
        p.add_box(1.32, -0.62, z, 1.44, 0.08, z + 0.95, "cavity", skip=("nx",))
        p.add_box(-1.44, -0.62, z, -1.32, 0.08, z + 0.95, "cavity", skip=("px",))
    _add_m9k_cocking_tube_and_sight(p, z_end=-6.34)
    return p


def build_m9k_handguard_quad() -> MeshPart:
    """Tactical quad-rail MP5 handguard with real Picatinny slots & hooded front sight."""
    p = MeshPart("m9k_handguard_quad")
    p.add_beveled_box_z(-1.38, -1.52, -6.32, 1.38, 1.18, 0.04, 0.30, "gunmetal")
    _add_picatinny_teeth_z(p, 0.92, -1.86, -6.05, -0.25, pitch=1.18, tooth_len=0.58, height=0.22, mat="phosphate")
    _add_side_picatinny_z(p, 1.36, 1, -0.20, 0.42, -5.95, -0.45, pitch=1.22, tooth_len=0.60, depth=0.20, mat="phosphate")
    _add_side_picatinny_z(p, -1.36, -1, -0.20, 0.42, -5.95, -0.45, pitch=1.22, tooth_len=0.60, depth=0.20, mat="phosphate")
    _add_m9k_cocking_tube_and_sight(p, z_end=-6.34)
    return p


def build_m9k_magazine() -> MeshPart:
    """Sleek curved 30-rd steel MP5 9mm magazine with stiffening ribs & rubber base."""
    p = MeshPart("m9k_magazine")
    sections = [
        (-1.02, 1.12, 1.72, 0.80),
        (-1.14, 1.04, -0.45, 0.88),
        (-1.32, 0.86, -2.65, 0.90),
        (-1.56, 0.62, -4.85, 0.92),
        (-1.86, 0.34, -6.65, 0.94),
        (-2.06, 0.16, -7.62, 0.95),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    # Subtle rubber bumper floorplate
    p.add_swept_rect_x([
        (-2.12, 0.12, -7.54, 0.99),
        (-2.18, 0.06, -7.92, 0.99),
    ], "rubber")
    return p


def build_m9k_magazine_short() -> MeshPart:
    """Compact curved 15-rd steel MP5 9mm magazine."""
    p = MeshPart("m9k_magazine_short")
    sections = [
        (-1.02, 1.12, 1.72, 0.80),
        (-1.14, 1.02, -0.65, 0.88),
        (-1.38, 0.78, -2.95, 0.90),
        (-1.72, 0.46, -5.05, 0.92),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    p.add_swept_rect_x([
        (-1.78, 0.40, -4.96, 0.97),
        (-1.84, 0.34, -5.32, 0.97),
    ], "rubber")
    return p


def build_m9k_stock_adapter() -> MeshPart:
    p = MeshPart("m9k_stock_adapter")
    p.add_beveled_box_z(-1.18, -1.32, 0.0, 1.18, 0.84, 1.24, 0.24, "phosphate")
    p.add_oct_cyl_y(0.0, 0.62, -1.38, 0.90, 0.18, 0.18, "steel", segs=8)
    return p


def build_m9k_stock_pdw() -> MeshPart:
    """MP5A3 twin-rail collapsible wire PDW stock."""
    p = MeshPart("m9k_stock_pdw")
    p.add_beveled_box_z(-1.26, -1.28, 0.0, 1.26, 0.84, 1.32, 0.22, "blued_steel")
    # Twin 10-sided steel guide rods
    p.add_oct_cyl_z(-1.28, -0.10, 0.85, 8.20, 0.22, 0.22, "steel", segs=10, cap0=True, cap1=True)
    p.add_oct_cyl_z(1.28, -0.10, 0.85, 8.20, 0.22, 0.22, "steel", segs=10, cap0=True, cap1=True)
    # Compact contoured rubber buttpad with horizontal ribs
    p.add_beveled_box_z(-1.42, -3.98, 7.98, 1.42, 0.78, 8.76, 0.24, "rubber")
    for y in (-3.2, -2.1, -1.0, 0.1):
        p.add_box(-1.18, y - 0.10, 8.70, 1.18, y + 0.10, 8.84, "cavity")
    return p


def build_m9k_stock_folding() -> MeshPart:
    """Sleek side-folding skeleton polymer SMG stock."""
    p = MeshPart("m9k_stock_folding")
    p.add_beveled_box_z(-1.16, -1.24, -0.05, 1.16, 0.96, 1.28, 0.22, "phosphate")
    # Hinge knuckle
    p.add_oct_cyl_y(1.12, 0.62, -1.28, 1.00, 0.24, 0.24, "steel", segs=10)
    # Slimmer tapered upper & lower struts
    p.add_prism_x([(1.15, -0.12), (12.15, -0.58), (12.15, 0.68), (1.15, 0.80)], -0.56, 0.56, "phosphate")
    p.add_prism_x([(1.15, -1.12), (12.15, -4.65), (12.15, -3.72), (1.15, -0.45)], -0.50, 0.50, "phosphate")
    # Center cross-strut
    p.add_prism_x([(6.65, -2.65), (7.20, -2.85), (7.20, 0.15), (6.65, 0.15)], -0.42, 0.42, "phosphate")
    # Contoured rubber buttpad
    p.add_beveled_box_z(-1.02, -4.98, 11.95, 1.02, 0.92, 12.82, 0.22, "rubber")
    return p


# =============================================================================
# KARST K-9 & K-46 (Compact Tactical PDWs — Hero Quality Pass)
# =============================================================================

def _build_karst_pdw_body(name: str, upper_mat: str, lower_mat: str) -> MeshPart:
    p = MeshPart(name)
    # Sleek tapered polymer PDW upper receiver (X: ±1.14, chamfered)
    p.add_beveled_box_z(-1.14, -1.55, -4.28, 1.14, 1.38, 5.10, 0.28, upper_mat)
    # Lower stepped skirt / grip housing frame
    p.add_beveled_box_z(-1.02, -2.02, -4.15, 1.02, -1.35, 5.02, 0.18, lower_mat)
    # Sculpted nose cap collar around barrel socket
    p.add_beveled_box_z(-1.04, -0.95, -4.38, 1.04, 1.08, -4.05, 0.18, "blued_steel")
    # Full-length top Picatinny rail with crisp teeth
    p.add_beveled_box_z(-0.88, 1.32, -4.18, 0.88, 1.62, 4.95, 0.08, "phosphate")
    _add_picatinny_teeth_z(p, 0.92, 1.56, -3.95, 4.55, pitch=1.12, tooth_len=0.52, height=0.18, mat="phosphate")
    # Integrated low-profile backup front & rear flip-up iron sights (clean Panel 04)
    p.add_box(-0.56, 1.72, -3.85, -0.22, 2.24, -3.32, "phosphate")
    p.add_box(0.22, 1.72, -3.85, 0.56, 2.24, -3.32, "phosphate")
    p.add_oct_cyl_y(0.0, -3.58, 1.72, 2.12, 0.07, 0.06, "steel", segs=8, cap0=False, cap1=True)
    p.add_box(-0.60, 1.72, 4.18, -0.22, 2.26, 4.72, "phosphate")
    p.add_box(0.22, 1.72, 4.18, 0.60, 2.26, 4.72, "phosphate")
    # Recessed right-side ejection port (+X) with brushed steel bolt body
    p.add_box(1.06, -0.32, -1.55, 1.18, 0.68, 1.45, "cavity", skip=("nx",))
    p.add_beveled_box_z(1.08, -0.24, -1.35, 1.16, 0.58, 0.95, 0.04, "steel")
    # Left-side forward charging handle channel + angled steel knob
    p.add_box(-1.18, 0.12, -3.55, -1.06, 0.52, 0.25, "cavity", skip=("px",))
    p.add_beveled_box_z(-1.68, 0.14, -2.55, -1.08, 0.50, -1.92, 0.06, "steel")
    # Side Picatinny mini-rails (left & right of compact forend)
    _add_side_picatinny_z(p, 1.12, 1, -0.42, 0.36, -3.85, -1.65, pitch=1.10, tooth_len=0.52, depth=0.18, mat="phosphate")
    _add_side_picatinny_z(p, -1.12, -1, -0.42, 0.36, -3.85, -1.65, pitch=1.10, tooth_len=0.52, depth=0.18, mat="phosphate")
    # Molded lower handstop lip under forend
    p.add_prism_x([(-4.15, -1.92), (-3.45, -1.92), (-3.75, -2.62), (-4.10, -2.62)], -0.48, 0.48, "phosphate")
    # Sculpted grip-fed pistol grip with flared magwell collar & ribs
    p.add_swept_chamfer_x([
        (-0.18, 2.74, -1.78, 0.96),
        (0.32, 3.22, -3.92, 1.00),
        (0.88, 3.74, -6.08, 1.02),
    ], lower_mat, ch=0.22)
    p.add_beveled_box_z(-1.08, -6.16, 0.78, 1.08, -5.82, 3.84, 0.10, "blued_steel")
    # Open hollow integrated knuckle trigger guard & curved steel trigger
    _add_hollow_trigger_guard_x(p, z_front=-3.10, z_rear=0.45, y_top=-1.85, y_bot=-4.22, xh=0.34, thick=0.28, mat=lower_mat)
    _add_curved_trigger_x(p, z_base=-0.85, y_top=-1.92, y_bot=-3.42, xh=0.13, mat="steel")
    # Ambidextrous selector lever & takedown pins
    for side in (-1.0, 1.0):
        x0 = 1.00 if side > 0 else -1.18
        x1 = 1.18 if side > 0 else -1.00
        _add_cyl_x(p, -1.25, 2.95, x0, x1, 0.22, "steel", segs=10)
    _add_rivet_pair(p, 1.06, -0.95, 4.35, r=0.16, h=0.06, mat="steel")
    _add_rivet_pair(p, 1.06, -0.95, -3.45, r=0.14, h=0.06, mat="steel")
    return p


def build_k9_receiver() -> MeshPart:
    return _build_karst_pdw_body("k9_receiver", upper_mat="gunmetal", lower_mat="phosphate")


def build_k46_receiver() -> MeshPart:
    p = _build_karst_pdw_body("k46_receiver", upper_mat="blued_steel", lower_mat="gunmetal")
    # Subtle FDE tactical chassis strip accent on K-46 to differentiate from K-9
    p.add_box(-1.16, 0.58, -1.25, -1.09, 0.92, 3.65, "polymer_fde")
    p.add_box(1.09, 0.58, 1.65, 1.16, 0.92, 3.85, "polymer_fde")
    return p


def build_k9_barrel_short() -> MeshPart:
    """16-sided smooth PDW short barrel with flash-hider collar & recessed bore."""
    p = MeshPart("k9_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -3.15, 0.14, 0.54, 0.62, "blued_steel", segs=16, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -3.68, -3.15, 0.62, 0.62, "steel", segs=16, cap0=True, cap1=True, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -3.72, -3.60, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=True)
    return p


def build_k9_barrel_long() -> MeshPart:
    """16-sided smooth PDW long barrel with ventilated barrel collar & threaded muzzle."""
    p = MeshPart("k9_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -7.20, 0.14, 0.54, 0.64, "blued_steel", segs=16, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -7.85, -7.20, 0.66, 0.66, "steel", segs=16, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -5.25, -4.35, 0.88, 0.88, "phosphate", segs=16, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -7.89, -7.78, 0.34, 0.34, "cavity", segs=12, cap0=True, cap1=False)
    return p


def build_k46_magazine() -> MeshPart:
    """Extended 40-rd 4.6x30mm tactical PDW magazine with witness ribs & rubber bumper."""
    p = MeshPart("k46_magazine")
    sections = [
        (-1.32, 1.06, 5.02, 0.80),
        (-0.82, 1.56, 0.25, 0.86),
        (-0.18, 2.22, -4.92, 0.90),
    ]
    p.add_swept_rect_x(sections, "phosphate")
    # Molded witness ribs on sides
    for y_rib in (-1.2, -2.5, -3.8):
        z_off = -0.11 * y_rib
        p.add_box(-0.92, y_rib - 0.16, -0.75 + z_off, -0.84, y_rib + 0.16, 1.05 + z_off, "gunmetal")
        p.add_box(0.84, y_rib - 0.16, -0.75 + z_off, 0.92, y_rib + 0.16, 1.05 + z_off, "gunmetal")
    # Slight brass round hint near top feed lip
    p.add_box(-0.42, 4.35, -0.95, 0.42, 4.78, 0.65, "brass")
    # Rubberized floorplate bumper
    p.add_swept_rect_x([
        (-0.24, 2.48, -4.84, 0.98),
        (-0.14, 2.54, -5.36, 1.00),
    ], "rubber")
    return p


PARTS = {
    "zk47_receiver": build_zk47_receiver,
    "zk47_cover": build_zk47_cover,
    "zk47_cover_rail": build_zk47_cover_rail,
    "zk47_barrel": build_zk47_barrel,
    "zk47_brake": build_zk47_brake,
    "zk47_gas_tube": build_zk47_gas_tube,
    "zk47_handguard_wood": build_zk47_handguard_wood,
    "zk47_handguard_rail": build_zk47_handguard_rail,
    "zk47_grip": build_zk47_grip,
    "zk47_magazine": build_zk47_magazine,
    "zk47_magazine_long": build_zk47_magazine_long,
    "zk47_drum": build_zk47_drum,
    "zk47_stock_wood": build_zk47_stock_wood,
    "zk47_stock_folding": build_zk47_stock_folding,
    "vs9_receiver": build_vs9_receiver,
    "vs9_barrel": build_vs9_barrel,
    "vs9_magazine": build_vs9_magazine,
    "m9k_receiver": build_m9k_receiver,
    "m9k_barrel_short": build_m9k_barrel_short,
    "m9k_barrel_long": build_m9k_barrel_long,
    "m9k_barrel_silent": build_m9k_barrel_silent,
    "m9k_handguard_poly": build_m9k_handguard_poly,
    "m9k_handguard_slotted": build_m9k_handguard_slotted,
    "m9k_handguard_quad": build_m9k_handguard_quad,
    "m9k_magazine": build_m9k_magazine,
    "m9k_magazine_short": build_m9k_magazine_short,
    "m9k_stock_adapter": build_m9k_stock_adapter,
    "m9k_stock_pdw": build_m9k_stock_pdw,
    "m9k_stock_folding": build_m9k_stock_folding,
    "k9_receiver": build_k9_receiver,
    "k9_barrel_short": build_k9_barrel_short,
    "k9_barrel_long": build_k9_barrel_long,
    "k46_receiver": build_k46_receiver,
    "k46_magazine": build_k46_magazine,
}

WEAPONS = [
    {"id": "zk47", "brand": "ZARYA", "name": "ZK-47", "caliber": "7.62\u00d739mm", "build": "zk47", "budget_tris": 2800},
    {"id": "vs9",  "brand": "ZARYA", "name": "VS-9",  "caliber": "9\u00d739mm",    "build": "vs9",  "budget_tris": 2400},
    {"id": "m9k",  "brand": "MAREK", "name": "M9K",   "caliber": "9\u00d719mm",    "build": "m9k",  "budget_tris": 2600},
    {"id": "k9",   "brand": "KARST", "name": "K-9",   "caliber": "9\u00d719mm",    "build": "k9",   "budget_tris": 2000},
    {"id": "k46",  "brand": "KARST", "name": "K-46",  "caliber": "4.6\u00d730mm",  "build": "k46",  "budget_tris": 2000},
]
