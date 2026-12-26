"""IRONWORKS - IW-4 (5.56x45mm) family + Stage 1 shared attachments.

All parts are authored in OperatorsArmory local socket coordinates (1/16 MC block,
forward = -Z, up = +Y, right = +X) matching data/oa/gun_part/*.json sockets exactly.
"""
from __future__ import annotations

from ..mesh import MeshPart


# ---- Core receivers & controls ----

def build_iw4_lower() -> MeshPart:
    p = MeshPart("iw4_lower")
    p.add_beveled_box_z(-1.24, -2.92, -1.35, 1.24, -1.16, 6.20, 0.24, "gunmetal", cap0=False, cap1=False)
    p.add_beveled_box_z(-1.42, -4.32, -5.32, 1.42, -1.16, -1.15, 0.26, "gunmetal", cap0=False, cap1=True)
    # Flared bottom magwell lip
    p.add_prism_z([
        (-1.42, -4.52), (1.42, -4.52), (1.58, -4.16), (-1.58, -4.16)
    ], -5.48, -1.08, "phosphate")
    p.add_beveled_box_z(-1.30, -3.55, -5.60, 1.30, -1.24, -5.22, 0.18, "gunmetal", cap0=True, cap1=False)
    # Rear buffer tower rising cleanly into iw4_tube
    p.add_beveled_box_z(-1.34, -2.55, 5.50, 1.34, 0.56, 7.04, 0.26, "gunmetal", cap0=False, cap1=True)
    # Curved trigger guard loop
    p.add_prism_x([
        (-1.22, -4.08), (-0.40, -4.32), (1.85, -4.30), (2.48, -3.80),
        (2.48, -2.85), (2.18, -2.85), (2.18, -3.65), (1.72, -4.00),
        (-0.35, -4.02), (-1.22, -3.82),
    ], -0.34, 0.34, "phosphate", cap0=True, cap1=True)
    p.add_prism_x([(0.68, -3.65), (0.98, -3.58), (1.06, -2.75), (0.76, -2.75)], -0.19, 0.19, "steel")
    # Ambi selector switches & pins
    p.add_box(1.18, -1.92, 2.45, 1.54, -1.56, 3.45, "steel", skip=("nx",))
    p.add_box(-1.54, -1.92, 2.45, -1.18, -1.56, 3.45, "steel", skip=("px",))
    p.add_box(-1.46, -2.28, -0.92, -1.18, -1.42, -0.45, "steel", skip=("px",))
    p.add_box(1.18, -2.35, -0.92, 1.44, -1.92, -0.35, "steel", skip=("nx",))
    p.add_box(-1.36, -2.28, -5.10, 1.36, -1.96, -4.78, "steel", skip=("py", "ny"))
    p.add_box(-1.36, -2.02, 5.05, 1.36, -1.70, 5.38, "steel", skip=("py", "ny"))
    return p


def build_iw4_upper() -> MeshPart:
    p = MeshPart("iw4_upper")
    p.add_beveled_box_z(-1.30, -0.02, -5.98, 1.30, 2.42, 6.78, 0.34, "gunmetal")
    # Top Picatinny rail spine
    p.add_beveled_box_z(-1.08, 2.28, -5.96, 1.08, 2.74, 6.50, 0.14, "phosphate")
    for z in (-5.50, -3.55, -1.60, 0.35, 2.30, 4.25):
        p.add_box(-1.18, 2.66, z, 1.18, 3.00, z + 1.05, "phosphate", skip=("ny",))
    # Closed recessed ejection port pocket with matte cavity, bolt edge & brass glint
    p.add_box(1.24, 0.62, -3.85, 1.35, 1.78, -0.05, "cavity", skip=("nx",))
    p.add_box(1.30, 0.88, -3.60, 1.40, 1.54, -0.55, "steel", skip=("nx",))
    p.add_box(1.35, 1.04, -2.85, 1.43, 1.36, -1.70, "brass", skip=("nx",))
    p.add_box(1.24, 1.74, -3.90, 1.42, 1.94, 0.02, "gunmetal", skip=("nx",))
    p.add_box(1.24, 0.44, -3.90, 1.42, 0.64, 0.02, "gunmetal", skip=("nx",))
    # Brass deflector wedge behind ejection port
    p.add_prism_x([
        (0.15, 0.78), (0.95, 0.78), (1.32, 1.88), (0.28, 1.92)
    ], 1.20, 2.02, "gunmetal", cap0=False, cap1=True)
    # Forward assist
    p.add_oct_cyl_z(1.62, 1.34, 2.55, 4.75, 0.42, 0.46, "phosphate", segs=6, cap0=True, cap1=True)
    return p


def build_iw4_handle() -> MeshPart:
    p = MeshPart("iw4_handle")
    p.add_box(-0.78, -0.18, -2.50, 0.78, 0.24, 0.45, "phosphate", skip=("nz", "pz"))
    p.add_beveled_box_z(-1.35, -0.28, 0.02, 1.35, 0.42, 0.92, 0.14, "phosphate")
    p.add_prism_z([(-2.55, -0.22), (-1.28, -0.26), (-1.28, 0.36), (-2.42, 0.32)], 0.06, 0.96, "steel")
    p.add_prism_z([(1.28, -0.26), (2.55, -0.22), (2.42, 0.32), (1.28, 0.36)], 0.06, 0.96, "steel")
    p.add_box(-2.45, -0.14, 0.94, -1.55, 0.24, 1.12, "phosphate", skip=("nz",))
    p.add_box(1.55, -0.14, 0.94, 2.45, 0.24, 1.12, "phosphate", skip=("nz",))
    return p


# ---- Barrels, gas block, muzzle ----

def build_iw4_barrel_short() -> MeshPart:
    p = MeshPart("iw4_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -8.20, 0.2, 0.78, 0.86, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -13.95, -8.20, 0.56, 0.64, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -13.95, -13.45, 0.68, 0.68, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_iw4_barrel_long() -> MeshPart:
    p = MeshPart("iw4_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -10.0, 0.2, 0.78, 0.86, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -18.85, -10.0, 0.56, 0.64, "phosphate", segs=8, cap0=False, cap1=False)
    return p


def build_iw4_barrel_rifle() -> MeshPart:
    p = MeshPart("iw4_barrel_rifle")
    p.add_oct_cyl_z(0.0, 0.0, -11.5, 0.2, 0.82, 0.90, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -26.55, -11.5, 0.58, 0.66, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -27.09, -26.55, 0.70, 0.70, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_iw4_gas_block() -> MeshPart:
    p = MeshPart("iw4_gas_block")
    p.add_beveled_box_z(-0.80, -0.74, -0.72, 0.80, 0.90, 0.78, 0.22, "phosphate")
    p.add_oct_cyl_z(0.0, 0.68, 0.72, 9.25, 0.19, 0.19, "steel", segs=6, cap0=False, cap1=False)
    return p


def build_iw4_brake() -> MeshPart:
    p = MeshPart("iw4_brake")
    p.add_oct_cyl_z(0.0, 0.0, -0.68, 0.06, 0.78, 0.70, "phosphate", segs=6, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -1.42, -0.68, 0.50, 0.50, "cavity", segs=6, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -1.78, -1.42, 0.82, 0.82, "phosphate", segs=6, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.38, -1.78, 0.50, 0.50, "cavity", segs=6, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.76, -2.38, 0.80, 0.82, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0="cavity")
    return p


# ---- Handguards ----

def build_iw4_handguard_slotted() -> MeshPart:
    p = MeshPart("iw4_handguard_slotted")
    p.add_beveled_box_z(-1.50, -1.36, -12.30, 1.50, 1.38, 0.04, 0.44, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.56, -1.42, -1.25, 1.56, 1.44, 0.08, 0.42, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.08, 1.24, -12.24, 1.08, 1.62, 0.04, 0.14, "phosphate", cap0=True, cap1=False)
    for z in (-11.80, -9.85, -7.90, -5.95, -4.00, -2.05):
        p.add_box(-1.18, 1.54, z, 1.18, 1.84, z + 1.05, "phosphate", skip=("ny",))
    for z0, z1 in [(-11.0, -8.5), (-7.4, -4.9), (-3.8, -1.8)]:
        p.add_box(1.46, -0.34, z0, 1.55, 0.34, z1, "cavity", skip=("nx",))
        p.add_box(-1.55, -0.34, z0, -1.46, 0.34, z1, "cavity", skip=("px",))
    p.add_beveled_box_z(-1.44, -1.30, -12.38, 1.44, 1.32, -11.90, 0.40, "phosphate", cap0=True, cap1=False)
    return p


def build_iw4_handguard_quad() -> MeshPart:
    p = MeshPart("iw4_handguard_quad")
    p.add_beveled_box_z(-1.48, -1.34, -9.96, 1.48, 1.36, 0.04, 0.36, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.58, -1.44, -1.25, 1.58, 1.46, 0.08, 0.34, "phosphate", cap0=True, cap1=False)
    # 4 Picatinny rails (top, bottom, left, right)
    p.add_beveled_box_z(-1.08, 1.24, -9.90, 1.08, 1.62, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.06, -1.62, -9.90, 1.06, -1.24, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(1.24, -1.04, -9.90, 1.72, 1.04, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.72, -1.04, -9.90, -1.24, 1.04, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    for z in (-9.40, -7.45, -5.50, -3.55, -1.60):
        p.add_box(-1.18, 1.54, z, 1.18, 1.84, z + 0.98, "phosphate", skip=("ny",))
        p.add_box(-1.16, -1.84, z, 1.16, -1.54, z + 0.98, "phosphate", skip=("py",))
        p.add_box(1.64, -0.96, z, 1.92, 0.96, z + 0.98, "phosphate", skip=("nx",))
        p.add_box(-1.92, -0.96, z, -1.64, 0.96, z + 0.98, "phosphate", skip=("px",))
    p.add_beveled_box_z(-1.46, -1.32, -10.02, 1.46, 1.34, -9.55, 0.34, "phosphate", cap0=True, cap1=False)
    return p


def build_iw4_handguard_long() -> MeshPart:
    p = MeshPart("iw4_handguard_long")
    p.add_beveled_box_z(-1.50, -1.36, -18.96, 1.50, 1.38, 0.04, 0.44, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.56, -1.42, -1.25, 1.56, 1.44, 0.08, 0.42, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.08, 1.24, -18.90, 1.08, 1.62, 0.04, 0.14, "phosphate", cap0=True, cap1=False)
    for z in (-18.3, -16.1, -13.9, -11.7, -9.5, -7.3, -5.1, -2.9):
        p.add_box(-1.18, 1.54, z, 1.18, 1.84, z + 1.05, "phosphate", skip=("ny",))
    for z0, z1 in [(-17.6, -15.0), (-13.8, -11.2), (-10.0, -7.4), (-6.2, -3.6), (-2.8, -1.6)]:
        p.add_box(1.46, -0.34, z0, 1.55, 0.34, z1, "cavity", skip=("nx",))
        p.add_box(-1.55, -0.34, z0, -1.46, 0.34, z1, "cavity", skip=("px",))
    p.add_beveled_box_z(-1.44, -1.30, -19.02, 1.44, 1.32, -18.50, 0.40, "phosphate", cap0=True, cap1=False)
    return p


# ---- Magazines ----

def build_iw4_magazine() -> MeshPart:
    p = MeshPart("iw4_magazine")
    sections = [
        (-1.86, 1.38, 2.10, 0.90),
        (-2.06, 1.52, 0.40, 1.02),
        (-2.12, 1.46, -1.90, 1.04),
        (-2.42, 1.18, -4.20, 1.05),
        (-2.90, 0.72, -6.40, 1.06),
        (-3.46, 0.18, -8.38, 1.07),
    ]
    p.add_swept_rect_x(sections, "polymer_fde")
    for s0, s1 in [
        ((-2.16, 1.46, -1.60, 1.13), (-2.24, 1.38, -2.20, 1.13)),
        ((-2.44, 1.20, -3.90, 1.13), (-2.56, 1.08, -4.50, 1.13)),
        ((-2.88, 0.76, -6.10, 1.13), (-3.04, 0.60, -6.70, 1.13)),
    ]:
        p.add_swept_rect_x([s0, s1], "polymer_fde")
    p.add_swept_rect_x([
        (-3.62, 0.04, -8.28, 1.18),
        (-3.78, -0.10, -8.90, 1.22),
    ], "rubber")
    return p


def build_iw4_magazine_short() -> MeshPart:
    p = MeshPart("iw4_magazine_short")
    sections = [
        (-1.84, 1.38, 2.00, 0.90),
        (-1.98, 1.50, 0.30, 1.02),
        (-2.06, 1.44, -2.40, 1.04),
        (-2.22, 1.28, -5.05, 1.05),
    ]
    p.add_swept_rect_x(sections, "polymer_fde")
    p.add_swept_rect_x([
        (-2.06, 1.44, -1.90, 1.12),
        (-2.12, 1.38, -2.45, 1.12),
    ], "polymer_fde")
    p.add_swept_rect_x([
        (-2.36, 1.18, -4.98, 1.16),
        (-2.44, 1.10, -5.50, 1.20),
    ], "rubber")
    return p


def build_iw4_drum() -> MeshPart:
    p = MeshPart("iw4_drum")
    # Curved feed tower
    p.add_swept_rect_x([
        (-1.82, 1.38, 2.05, 0.90),
        (-1.96, 1.50, 0.25, 1.04),
        (-1.92, 1.56, -2.60, 1.12),
    ], "phosphate")
    # Twin compact beta-drum lobes
    p.add_oct_cyl_z(-2.05, -5.15, -1.95, 1.95, 1.85, 1.85, "polymer_fde", segs=10, cap0=True, cap1=True)
    p.add_oct_cyl_z(2.05, -5.15, -1.95, 1.95, 1.85, 1.85, "polymer_fde", segs=10, cap0=True, cap1=True)
    # Center saddle bridge & rear reinforcement plate
    p.add_beveled_box_z(-1.55, -6.30, -1.80, 1.55, -2.35, 1.80, 0.30, "phosphate")
    p.add_oct_cyl_z(-2.05, -5.15, -2.06, -1.92, 1.02, 1.02, "steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(2.05, -5.15, -2.06, -1.92, 1.02, 1.02, "steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(-2.05, -5.15, 1.92, 2.06, 1.02, 1.02, "steel", segs=8, cap0=False, cap1=True)
    p.add_oct_cyl_z(2.05, -5.15, 1.92, 2.06, 1.02, 1.02, "steel", segs=8, cap0=False, cap1=True)
    return p


# ---- Grip, buffer tube & stocks ----

def build_iw4_grip() -> MeshPart:
    """Ergonomic curved charcoal AR pistol grip with beavertail backstrap, palm swell,
    finger-groove scallops, and textured rubberized side panels."""
    p = MeshPart("iw4_grip")
    # Swept curved core with pronounced palm swell & contoured rear beavertail curve
    p.add_swept_chamfer_x([
        (-1.16, 2.74, 1.32, 0.94),   # top mating neck + slight beavertail flare
        (-0.88, 2.38, 0.42, 0.92),   # upper web relief
        (-0.56, 2.28, -0.58, 1.04),  # upper palm swell
        (-0.18, 2.52, -1.78, 1.16),  # wide mid palm swell
        (0.24, 2.86, -3.02, 1.14),   # lower palm taper
        (0.68, 3.24, -4.25, 1.08),   # wrist pinch
        (1.06, 3.60, -5.28, 1.12),   # flared base approach
        (1.18, 3.74, -5.66, 1.16),   # bottom lip
    ], "phosphate", ch=0.30)
    # Contoured upper rear beavertail web hugging receiver lower edge
    p.add_prism_x([
        (1.55, 1.30), (3.15, 1.24), (2.98, 0.48), (1.92, -0.18), (1.35, 0.45),
    ], -0.78, 0.78, "phosphate")
    # Sculpted front finger-groove scallops (3 subtle curved ridges)
    for y, z in ((-1.15, -0.34), (-2.42, 0.06), (-3.68, 0.48)):
        p.add_beveled_box_z(-0.74, y - 0.28, z - 0.16, 0.74, y + 0.28, z + 0.22, 0.16, "phosphate")
    # Textured rubberized side grip panels with horizontal anti-slip ribs
    for side in (-1.0, 1.0):
        x0, x1 = min(side * 0.96, side * 1.18), max(side * 0.96, side * 1.18)
        p.add_prism_x([
            (-0.10, -0.95), (1.88, -0.95), (2.92, -4.75), (0.98, -4.75),
        ], x0, x1, "rubber")
        # Subtle recessed panel frame ribs
        rx0, rx1 = min(side * 1.14, side * 1.22), max(side * 1.14, side * 1.22)
        for ry, rz in ((-1.65, 0.85), (-2.65, 1.18), (-3.65, 1.52)):
            p.add_box(rx0, ry - 0.10, rz - 0.78, rx1, ry + 0.10, rz + 0.72, "gunmetal")
    # Contoured rubber backstrap spine rib
    p.add_swept_chamfer_x([
        (1.88, 2.52, -0.10, 0.68),
        (2.38, 2.98, -2.00, 0.76),
        (3.14, 3.74, -4.55, 0.72),
    ], "rubber", ch=0.18)
    # Flared beveled base cap & recessed grip screw head
    p.add_swept_chamfer_x([
        (1.06, 3.82, -5.54, 1.20),
        (1.18, 3.92, -5.92, 1.18),
    ], "rubber", ch=0.22)
    p.add_oct_cyl_y(0.0, 2.55, -5.96, -5.88, 0.24, 0.24, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_iw4_tube() -> MeshPart:
    p = MeshPart("iw4_tube")
    p.add_oct_cyl_z(0.0, 0.0, 0.0, 8.35, 0.78, 0.78, "phosphate", segs=8, cap0=False, cap1=True)
    p.add_oct_cyl_z(0.0, 0.0, -0.10, 0.95, 1.16, 1.16, "steel", segs=8, cap0=False, cap1=True)
    p.add_box(-0.34, -0.92, 0.80, 0.34, -0.60, 8.10, "phosphate", skip=("py",))
    return p


def build_iw4_stock_adjustable() -> MeshPart:
    p = MeshPart("iw4_stock_adjustable")
    p.add_beveled_box_z(-1.56, -0.98, 0.0, 1.56, 1.14, 9.15, 0.48, "polymer_fde", cap0=True, cap1=False)
    p.add_prism_x([
        (0.65, -0.90), (2.85, -0.90), (8.95, -5.25), (9.15, -3.55)
    ], -0.96, 0.96, "polymer_fde")
    p.add_beveled_box_z(-1.18, -5.82, 8.15, 1.18, 1.08, 9.20, 0.28, "polymer_fde", cap0=True, cap1=False)
    p.add_box(1.12, -4.35, 7.25, 1.21, -2.35, 8.20, "cavity", skip=("nx",))
    p.add_box(-1.21, -4.35, 7.25, -1.12, -2.35, 8.20, "cavity", skip=("px",))
    p.add_box(-0.56, -2.55, 2.85, 0.56, -0.90, 5.95, "phosphate", skip=("py",))
    p.add_beveled_box_z(-1.28, -6.16, 9.15, 1.28, 1.12, 9.95, 0.30, "rubber", cap0=False, cap1=True)
    p.add_oct_cyl_z(0.0, -4.70, 8.35, 8.95, 0.34, 0.34, "steel", segs=6, cap0=True, cap1=False)
    return p


def build_iw4_stock_fixed() -> MeshPart:
    p = MeshPart("iw4_stock_fixed")
    # Classic A2 rifle fixed polymer stock (both side caps closed for hero +X view)
    p.add_prism_x([
        (-1.20, -1.10), (10.75, -5.35), (10.75, 1.05), (-1.20, 1.00)
    ], -1.26, 1.26, "phosphate", cap0=True, cap1=True)
    p.add_beveled_box_z(-1.32, -5.45, 10.70, 1.32, 1.10, 11.65, 0.28, "rubber", cap0=True, cap1=True)
    p.add_box(-0.42, -3.55, 7.90, 0.42, -2.85, 8.45, "steel")
    return p


def build_iw4_stock_skeleton() -> MeshPart:
    p = MeshPart("iw4_stock_skeleton")
    # Lightweight minimalist skeletal carbine stock
    p.add_beveled_box_z(-1.12, -0.96, 0.0, 1.12, 1.00, 2.40, 0.26, "phosphate")
    p.add_box(-0.58, 0.28, 2.20, 0.58, 0.96, 9.45, "gunmetal")
    p.add_prism_x([
        (1.60, -0.90), (2.75, -0.90), (9.50, -5.00), (9.50, -4.05)
    ], -0.48, 0.48, "gunmetal")
    p.add_beveled_box_z(-1.18, -5.36, 9.35, 1.18, 1.02, 10.35, 0.26, "rubber", cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -3.55, 8.80, 9.40, 0.26, 0.26, "steel", segs=6, cap0=True, cap1=False)
    return p


def build_iw4_stock_precision() -> MeshPart:
    p = MeshPart("iw4_stock_precision")
    # PRS-style adjustable DMR stock with raised cheek riser & adjustment wheels
    p.add_beveled_box_z(-1.38, -0.96, 0.0, 1.38, 1.16, 10.10, 0.34, "polymer_fde", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.26, 1.12, 1.90, 1.26, 1.96, 8.70, 0.30, "polymer_fde")
    p.add_prism_x([
        (0.80, -0.96), (10.05, -0.96), (10.05, -4.80), (5.80, -4.80), (3.60, -2.50)
    ], -1.16, 1.16, "polymer_fde", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.18, -4.25, 3.60, 1.18, -2.05, 5.20, 0.20, "cavity")
    # Knurled elevation/LOP dial wheels
    p.add_oct_cyl_z(0.0, -2.75, 5.40, 6.25, 0.72, 0.72, "steel", segs=8, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, 0.25, 8.65, 9.40, 0.62, 0.62, "steel", segs=8, cap0=True, cap1=True)
    # Thick rubber recoil pad
    p.add_beveled_box_z(-1.40, -4.90, 10.05, 1.40, 1.18, 11.06, 0.30, "rubber", cap0=False, cap1=True)
    return p


# ---- Stage 1 shared attachments (in exact OA local socket coordinates!) ----

def build_micro_dot() -> MeshPart:
    p = MeshPart("micro_dot")
    p.add_beveled_box_z(-1.04, -0.05, -1.35, 1.04, 0.38, 1.15, 0.14, "phosphate")
    p.add_prism_x([(-1.22, 0.34), (-0.52, 0.34), (-0.36, 1.24), (-0.98, 1.24)], -0.78, 0.78, "phosphate")
    p.add_prism_x([(0.34, 0.34), (1.04, 0.34), (0.86, 1.24), (0.24, 1.24)], -0.78, 0.78, "phosphate")
    p.add_beveled_box_z(-1.14, 1.20, -1.56, 1.14, 2.66, 1.26, 0.30, "gunmetal")
    p.add_closed_frame_z(-1.02, 1.32, 1.02, 2.54, -0.78, 1.54, 0.78, 2.34, -1.82, -1.54, "phosphate")
    p.add_closed_frame_z(-1.02, 1.32, 1.02, 2.54, -0.78, 1.54, 0.78, 2.34, 1.24, 1.54, "phosphate")
    p.add_quad_lens_z(-0.80, 1.52, 0.80, 2.36, -1.58, -1.0, "optic_front")
    p.add_quad_lens_z(-0.80, 1.52, 0.80, 2.36, 1.28, 1.0, "optic_rear")
    p.add_oct_cyl_y(0.0, -0.15, 2.60, 2.88, 0.26, 0.26, "steel", segs=6, cap0=False, cap1=True)
    p.add_box(-1.26, 1.76, -0.25, -1.10, 2.10, 0.15, "amber", skip=("px",))
    return p


def build_rail_section_short() -> MeshPart:
    """Clamp at y=0, rail face pointing +Y (rolls 90=left, 180=bottom, 270=right)."""
    p = MeshPart("rail_section_short")
    p.add_prism_z([
        (-0.96, -0.06), (0.96, -0.06), (0.96, 0.32),
        (0.78, 0.46), (-0.78, 0.46), (-0.96, 0.32)
    ], -2.40, 2.40, "phosphate")
    return p


def build_foregrip() -> MeshPart:
    """Clamp at y=0, grip extends downward (-Y)."""
    p = MeshPart("foregrip")
    p.add_beveled_box_z(-1.08, -0.66, -1.16, 1.08, 0.08, 1.16, 0.22, "phosphate")
    p.add_oct_cyl_y(0.0, 0.0, -3.15, -0.62, 0.90, 1.00, "polymer_fde", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_y(0.0, 0.0, -3.58, -3.05, 1.02, 0.94, "rubber", segs=8, cap0=True, cap1=False)
    return p


def build_laser() -> MeshPart:
    """PEQ laser unit with clamp at y=0, body extending +Y (rolls 90=left, 270=right)."""
    p = MeshPart("laser")
    p.add_beveled_box_z(-0.90, 0.00, -1.96, 0.78, 1.56, 1.84, 0.20, "polymer_tan")
    p.add_box(-0.62, -0.10, -1.72, 0.62, 0.22, 1.56, "phosphate", skip=("py",))
    p.add_box(-1.14, 0.48, -0.62, -0.88, 1.14, 0.82, "rubber", skip=("px",))
    p.add_box(-1.06, 0.74, 1.00, -0.88, 1.06, 1.32, "amber", skip=("px",))
    p.add_oct_cyl_z(-0.08, 1.08, -2.20, -1.90, 0.38, 0.38, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0="laser_lens")
    p.add_oct_cyl_z(-0.08, 0.50, -2.14, -1.90, 0.25, 0.25, "steel", segs=6, cap0=True, cap1=False)
    return p


def build_weapon_light() -> MeshPart:
    """Tactical flashlight with clamp at y=0, body hanging -Y (rolls 90=right, 270=left)."""
    p = MeshPart("weapon_light")
    p.add_beveled_box_z(-0.58, -0.80, -1.20, 0.58, 0.08, 1.20, 0.16, "phosphate")
    p.add_oct_cyl_z(0.0, -1.10, -2.42, 2.30, 0.60, 0.60, "gunmetal", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, -1.10, -3.68, -2.32, 0.88, 0.74, "phosphate", segs=8, cap0=True, cap1=False, lens_cap0="light_lens")
    p.add_oct_cyl_z(0.0, -1.10, 2.24, 2.82, 0.54, 0.60, "rubber", segs=8, cap0=False, cap1=True)
    return p


PARTS = {
    "iw4_lower": build_iw4_lower,
    "iw4_upper": build_iw4_upper,
    "iw4_barrel_short": build_iw4_barrel_short,
    "iw4_barrel_long": build_iw4_barrel_long,
    "iw4_barrel_rifle": build_iw4_barrel_rifle,
    "iw4_gas_block": build_iw4_gas_block,
    "iw4_brake": build_iw4_brake,
    "iw4_handguard_slotted": build_iw4_handguard_slotted,
    "iw4_handguard_quad": build_iw4_handguard_quad,
    "iw4_handguard_long": build_iw4_handguard_long,
    "iw4_handle": build_iw4_handle,
    "iw4_magazine": build_iw4_magazine,
    "iw4_magazine_short": build_iw4_magazine_short,
    "iw4_drum": build_iw4_drum,
    "iw4_grip": build_iw4_grip,
    "iw4_tube": build_iw4_tube,
    "iw4_stock_adjustable": build_iw4_stock_adjustable,
    "iw4_stock_fixed": build_iw4_stock_fixed,
    "iw4_stock_skeleton": build_iw4_stock_skeleton,
    "iw4_stock_precision": build_iw4_stock_precision,
    "micro_dot": build_micro_dot,
    "rail_section_short": build_rail_section_short,
    "foregrip": build_foregrip,
    "laser": build_laser,
    "weapon_light": build_weapon_light,
}

# Exact showcase placement for iw4_rails (matching data/oa/gun_builds.json sockets)
IW4_RAILS_LAYOUT = [
    ("iw4_lower",             "iw4_lower",             (0.0,   0.0,   0.0),    0.0),
    ("iw4_upper",             "iw4_upper",             (0.0,  -1.2,   0.0),    0.0),
    ("iw4_barrel_long",       "iw4_barrel_long",       (0.0,   0.0,  -6.0),    0.0),
    ("iw4_gas_block",         "iw4_gas_block",         (0.0,   0.0, -15.2),    0.0),
    ("iw4_brake",             "iw4_brake",             (0.0,   0.0, -24.743),  0.0),
    ("iw4_handguard_slotted", "iw4_handguard_slotted", (0.0,   0.0,  -6.0),    0.0),
    ("iw4_handle",            "iw4_handle",            (0.0,   0.95,  6.8),    0.0),
    ("micro_dot",             "micro_dot",             (0.0,   1.70, -1.10),   0.0),
    ("iw4_magazine",          "iw4_magazine",          (0.0,  -4.4,  -3.3),    0.0),
    ("iw4_grip",              "iw4_grip",              (0.0,  -3.6,   3.6),    0.0),
    ("iw4_tube",              "iw4_tube",              (0.0,   0.0,   7.0),    0.0),
    ("iw4_stock_adjustable",  "iw4_stock_adjustable",  (0.0,   0.0,   9.6),    0.0),
    ("rail_section_bottom",   "rail_section_short",    (0.0,  -1.32,-14.78), 180.0),
    ("rail_section_left",     "rail_section_short",    (-1.48, 0.0, -14.78),  90.0),
    ("rail_section_right",    "rail_section_short",    (1.48,  0.0, -14.78), 270.0),
    ("foregrip",              "foregrip",              (0.0,  -1.78,-14.78),   0.0),
    ("laser",                 "laser",                 (-1.94, 0.0, -14.78),  90.0),
    ("weapon_light",          "weapon_light",          (1.94,  0.0, -14.78),  90.0),
]

SHOWCASE_META = {
    "id": "iw4",
    "brand": "IRONWORKS",
    "name": "IW-4",
    "caliber": "5.56\u00d745mm",
    "build": "iw4_rails",
    "budget_tris": 1750,
    "out_png": "iw4.png",
    "notes": [
        "\u2022 Loads natively via neoforge:obj loader (obj + mtl).",
        "\u2022 13x 256x256 diffuse maps (satin anodized aluminum,",
        "  flat phosphate steel, coyote FDE, parabolic lens).",
        "\u2022 Front AR sapphire glass / rear 2 MOA red reticle dot.",
        "\u2022 Stage 1 live in OperatorsArmory (25 parts + icons).",
    ],
}
