"""Batch 2A — AR / Battle Rifle / DMR siblings (30 parts):
iw10 (8), iw7 (1), dh2 (9), dh7 (1), lm95 (10), lm9 (1).

All parts use exact local socket coordinates from data/oa/gun_part/*.json.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# IRONWORKS IW-10 & IW-7 (7.62x51mm heavy AR-10 / battle rifle)
# =============================================================================

def build_iw10_lower() -> MeshPart:
    p = MeshPart("iw10_lower")
    # Heavy rear receiver deck
    p.add_beveled_box_z(-1.42, -3.02, -1.65, 1.42, -1.18, 6.10, 0.28, "gunmetal", cap0=False, cap1=False)
    # Elongated 7.62x51 magwell block
    p.add_beveled_box_z(-1.60, -4.68, -7.12, 1.60, -1.18, -1.35, 0.30, "gunmetal", cap0=True, cap1=True)
    # Flared bottom magwell bevel
    p.add_prism_z([
        (-1.60, -4.92), (1.60, -4.92), (1.76, -4.45), (-1.76, -4.45)
    ], -7.28, -1.28, "phosphate")
    # Rear buffer tower rising into iw4_tube
    p.add_beveled_box_z(-1.46, -2.65, 5.45, 1.46, 0.56, 7.04, 0.28, "gunmetal", cap0=False, cap1=True)
    # Trigger guard & flat heavy match trigger
    p.add_prism_x([
        (-1.40, -4.18), (-0.45, -4.44), (1.95, -4.42), (2.55, -3.88),
        (2.55, -2.85), (2.22, -2.85), (2.22, -3.72), (1.76, -4.08),
        (-0.42, -4.10), (-1.40, -3.88),
    ], -0.36, 0.36, "phosphate")
    p.add_prism_x([(0.68, -3.75), (0.98, -3.70), (1.06, -2.82), (0.76, -2.82)], -0.20, 0.20, "steel")
    # Ambi safety & heavy takedown pins
    p.add_box(1.36, -1.96, 2.40, 1.72, -1.58, 3.45, "steel", skip=("nx",))
    p.add_box(-1.72, -1.96, 2.40, -1.36, -1.58, 3.45, "steel", skip=("px",))
    p.add_box(-1.58, -2.30, -6.70, 1.58, -1.96, -6.34, "steel", skip=("py", "ny"))
    p.add_box(-1.58, -2.02, 5.05, 1.58, -1.68, 5.42, "steel", skip=("py", "ny"))
    return p


def build_iw7_lower() -> MeshPart:
    """Heavier flared battle-rifle lower with slab-side lightening ribs."""
    p = build_iw10_lower()
    p.name = "iw7_lower"
    p.add_beveled_box_z(-1.73, -4.10, -7.25, 1.73, -2.05, -2.20, 0.22, "phosphate")
    p.add_box(-1.72, -3.15, -6.40, 1.72, -2.80, -3.10, "steel", skip=("py", "ny"))
    return p


def build_iw10_upper() -> MeshPart:
    p = MeshPart("iw10_upper")
    p.add_beveled_box_z(-1.46, -0.10, -7.78, 1.46, 2.48, 6.78, 0.36, "gunmetal")
    # Full-length heavy Picatinny rail
    p.add_beveled_box_z(-1.14, 2.34, -7.76, 1.14, 2.78, 6.50, 0.14, "phosphate")
    for z in (-7.20, -5.05, -2.90, -0.75, 1.40, 3.55, 5.20):
        p.add_box(-1.22, 2.70, z, 1.22, 3.04, z + 1.05, "phosphate", skip=("ny",))
    # Elongated 7.62 ejection port pocket
    p.add_box(1.38, 0.62, -5.15, 1.50, 1.84, -0.25, "cavity", skip=("nx",))
    p.add_box(1.44, 0.88, -4.85, 1.56, 1.56, -0.75, "steel", skip=("nx",))
    p.add_box(1.50, 1.04, -3.95, 1.58, 1.38, -2.45, "brass", skip=("nx",))
    # Beefy brass deflector & forward assist
    p.add_prism_x([(0.05, 0.72), (1.05, 0.72), (1.42, 1.94), (0.18, 1.98)], 1.34, 2.20, "gunmetal", cap0=False, cap1=True)
    p.add_oct_cyl_z(1.78, 1.32, 2.50, 4.95, 0.46, 0.50, "phosphate", segs=6, cap0=True, cap1=True)
    return p


def build_iw10_barrel_long() -> MeshPart:
    p = MeshPart("iw10_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -10.4, 0.2, 0.98, 1.06, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -26.25, -10.4, 0.70, 0.80, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -27.09, -26.25, 0.82, 0.82, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_iw10_barrel_short() -> MeshPart:
    p = MeshPart("iw10_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -9.6, 0.2, 0.98, 1.06, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -20.85, -9.6, 0.70, 0.80, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.68, -20.85, 0.82, 0.82, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_iw10_handguard_slotted() -> MeshPart:
    p = MeshPart("iw10_handguard_slotted")
    p.add_beveled_box_z(-1.76, -1.52, -18.92, 1.76, 1.48, 0.04, 0.46, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.86, -1.58, -1.45, 1.86, 1.56, 0.08, 0.44, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.14, 1.38, -18.88, 1.14, 1.68, 0.04, 0.14, "phosphate", cap0=True, cap1=False)
    for z in (-18.2, -15.8, -13.4, -11.0, -8.6, -6.2, -3.8):
        p.add_box(-1.24, 1.60, z, 1.24, 1.85, z + 1.05, "phosphate", skip=("ny",))
    for z0, z1 in [(-17.4, -14.8), (-13.6, -11.0), (-9.8, -7.2), (-6.0, -3.4)]:
        p.add_box(1.72, -0.38, z0, 1.82, 0.38, z1, "cavity", skip=("nx",))
        p.add_box(-1.82, -0.38, z0, -1.72, 0.38, z1, "cavity", skip=("px",))
    p.add_beveled_box_z(-1.70, -1.46, -19.00, 1.70, 1.44, -18.45, 0.42, "phosphate", cap0=True, cap1=False)
    return p


def build_iw10_handguard_quad() -> MeshPart:
    p = MeshPart("iw10_handguard_quad")
    p.add_beveled_box_z(-1.72, -1.48, -13.92, 1.72, 1.46, 0.04, 0.38, "gunmetal", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.84, -1.56, -1.45, 1.84, 1.54, 0.08, 0.36, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.14, 1.38, -13.88, 1.14, 1.68, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-1.12, -1.76, -13.88, 1.12, -1.40, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(1.48, -1.10, -13.88, 2.04, 1.10, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    p.add_beveled_box_z(-2.04, -1.10, -13.88, -1.48, 1.10, 0.02, 0.14, "phosphate", cap0=True, cap1=False)
    for z in (-13.3, -10.9, -8.5, -6.1, -3.7):
        p.add_box(-1.22, 1.60, z, 1.22, 1.85, z + 0.98, "phosphate", skip=("ny",))
        p.add_box(-1.20, -1.94, z, 1.20, -1.68, z + 0.98, "phosphate", skip=("py",))
        p.add_box(1.96, -1.00, z, 2.28, 1.00, z + 0.98, "phosphate", skip=("nx",))
        p.add_box(-2.28, -1.00, z, -1.96, 1.00, z + 0.98, "phosphate", skip=("px",))
    return p


def build_iw10_magazine() -> MeshPart:
    """Straight 20-rd waffle-ribbed 7.62x51 magazine."""
    p = MeshPart("iw10_magazine")
    p.add_beveled_box_z(-1.18, -6.82, -2.65, 1.18, 1.98, 2.22, 0.22, "phosphate")
    for y in (-5.2, -3.4, -1.6):
        p.add_box(-1.26, y, -2.35, 1.26, y + 0.42, 1.95, "gunmetal")
    p.add_beveled_box_z(-1.28, -7.14, -2.92, 1.28, -6.66, 2.34, 0.18, "rubber")
    return p


def build_iw10_magazine_short() -> MeshPart:
    """Compact 10-rd DMR 7.62x51 magazine."""
    p = MeshPart("iw10_magazine_short")
    p.add_beveled_box_z(-1.18, -3.66, -2.55, 1.18, 1.98, 2.22, 0.22, "phosphate")
    p.add_box(-1.26, -1.8, -2.25, 1.26, -1.38, 1.95, "gunmetal")
    p.add_beveled_box_z(-1.28, -3.96, -2.74, 1.28, -3.52, 2.34, 0.18, "rubber")
    return p


# =============================================================================
# DAEHAN DH-2 & DH-7 (K2 piston carbine / 7.62 battle rifle)
# =============================================================================

def build_dh2_receiver() -> MeshPart:
    p = MeshPart("dh2_receiver")
    # Rounded stamped upper receiver body
    p.add_beveled_box_z(-1.42, -0.10, -6.08, 1.42, 2.40, 7.12, 0.36, "gunmetal")
    # Flat-back lower & slightly tapered magwell
    p.add_beveled_box_z(-1.38, -2.95, -1.45, 1.38, -0.05, 7.16, 0.28, "phosphate")
    p.add_beveled_box_z(-1.46, -4.18, -5.65, 1.46, -0.10, -1.25, 0.26, "gunmetal")
    # Trigger guard
    p.add_prism_x([
        (-1.28, -3.85), (1.90, -3.85), (2.42, -3.30), (2.42, -2.65),
        (2.12, -2.65), (2.12, -3.22), (1.76, -3.56), (-1.28, -3.56)
    ], -0.34, 0.34, "phosphate")
    p.add_prism_x([(0.65, -3.35), (0.94, -3.28), (1.02, -2.55), (0.72, -2.55)], -0.18, 0.18, "steel")
    # Ejection port & charging handle stalk on right side
    p.add_box(1.36, 0.65, -3.60, 1.48, 1.72, 0.05, "cavity", skip=("nx",))
    p.add_box(1.42, 0.90, -3.35, 1.54, 1.48, -0.45, "steel", skip=("nx",))
    p.add_oct_cyl_z(2.10, 1.32, -2.40, -1.50, 0.34, 0.34, "steel", segs=6, cap0=True, cap1=True)
    p.add_box(1.38, 1.16, -2.25, 2.48, 1.48, -1.65, "phosphate")
    return p


def build_dh7_lower() -> MeshPart:
    p = build_iw10_lower()
    p.name = "dh7_lower"
    p.add_beveled_box_z(-1.73, -5.28, -7.35, 1.73, -4.45, -1.35, 0.24, "od_green")
    p.add_box(-1.58, -3.30, -6.50, 1.58, -2.95, -2.80, "od_green", skip=("py", "ny"))
    return p


def build_dh2_barrel_standard() -> MeshPart:
    p = MeshPart("dh2_barrel_standard")
    p.add_oct_cyl_z(0.0, 0.0, -12.6, 0.1, 0.80, 0.86, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.1, -12.6, 0.58, 0.66, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -24.8, -24.1, 0.70, 0.70, "steel", segs=8, cap0=True, cap1=False)
    # Iconic Daehan front gas block / hooded sight tower
    p.add_prism_x([(-13.8, 0.2), (-12.2, 0.2), (-12.5, 2.90), (-13.5, 2.90)], -0.78, 0.78, "phosphate")
    p.add_oct_cyl_z(0.0, 2.35, -13.7, -12.3, 0.42, 0.42, "cavity", segs=6, cap0=True, cap1=True)
    return p


def build_dh2_barrel_short() -> MeshPart:
    p = MeshPart("dh2_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -9.8, 0.1, 0.80, 0.86, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -16.4, -9.8, 0.58, 0.66, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -17.07, -16.4, 0.70, 0.70, "steel", segs=8, cap0=True, cap1=False)
    p.add_prism_x([(-12.6, 0.2), (-11.0, 0.2), (-11.3, 2.90), (-12.3, 2.90)], -0.78, 0.78, "phosphate")
    return p


def build_dh2_handguard_poly() -> MeshPart:
    """Distinct rounded ribbed Daehan polymer handguard with top cooling vents."""
    p = MeshPart("dh2_handguard_poly")
    p.add_beveled_box_z(-1.68, -1.62, -12.25, 1.68, 1.38, 0.02, 0.56, "od_green")
    for z in (-10.8, -8.4, -6.0, -3.6, -1.6):
        p.add_box(-1.74, -0.85, z, -1.62, 0.65, z + 0.65, "cavity", skip=("px",))
        p.add_box(1.62, -0.85, z, 1.74, 0.65, z + 0.65, "cavity", skip=("nx",))
        p.add_box(-0.78, 1.34, z, 0.78, 1.45, z + 0.55, "cavity", skip=("ny",))
    p.add_beveled_box_z(-1.54, -1.48, -12.36, 1.54, 1.26, -11.75, 0.44, "phosphate")
    return p


def build_dh2_handguard_rail() -> MeshPart:
    p = MeshPart("dh2_handguard_rail")
    p.add_beveled_box_z(-1.58, -1.65, -12.28, 1.58, 1.42, 0.02, 0.36, "gunmetal")
    p.add_beveled_box_z(-1.08, 1.36, -12.20, 1.08, 1.72, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-1.08, -2.18, -12.20, 1.08, -1.58, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(1.42, -0.96, -12.20, 1.92, 0.96, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-1.92, -0.96, -12.20, -1.42, 0.96, 0.02, 0.14, "phosphate")
    for z in (-11.6, -9.3, -7.0, -4.7, -2.4):
        p.add_box(-1.14, 1.66, z, 1.14, 1.85, z + 0.92, "phosphate", skip=("ny",))
        p.add_box(-1.14, -2.34, z, 1.14, -2.10, z + 0.92, "phosphate", skip=("py",))
    return p


def build_dh2_rear_sight() -> MeshPart:
    p = MeshPart("dh2_rear_sight")
    p.add_beveled_box_z(-0.92, 0.0, -2.35, 0.92, 0.95, 2.95, 0.18, "phosphate")
    p.add_closed_frame_z(-0.88, 0.92, 0.88, 2.02, -0.46, 1.18, 0.46, 1.78, -0.25, 0.55, "steel")
    p.add_oct_cyl_z(1.06, 1.25, 0.15, 0.85, 0.26, 0.26, "steel", segs=6, cap0=True, cap1=True)
    return p


def build_dh2_top_rail() -> MeshPart:
    p = MeshPart("dh2_top_rail")
    p.add_beveled_box_z(-1.10, 0.0, -7.58, 1.10, 0.48, 3.58, 0.14, "phosphate")
    for z in (-7.1, -5.1, -3.1, -1.1, 0.9, 2.4):
        p.add_box(-1.18, 0.44, z, 1.18, 0.78, z + 0.95, "phosphate", skip=("ny",))
    return p


def build_dh2_stock_adapter() -> MeshPart:
    p = MeshPart("dh2_stock_adapter")
    p.add_beveled_box_z(-1.32, -1.48, -0.08, 1.32, 1.98, 1.98, 0.26, "phosphate")
    p.add_oct_cyl_y(1.24, 0.95, -1.30, 1.85, 0.28, 0.28, "steel", segs=6, cap0=True, cap1=True)
    return p


def build_dh2_stock_folding() -> MeshPart:
    """Side-folding polymer/alloy Daehan stock with hinge knuckle."""
    p = MeshPart("dh2_stock_folding")
    p.add_beveled_box_z(-1.30, -1.45, -0.08, 1.35, 1.95, 1.55, 0.28, "phosphate")
    p.add_oct_cyl_y(1.42, 0.75, -1.25, 1.80, 0.34, 0.34, "steel", segs=6, cap0=True, cap1=True)
    # Angled folding arm
    p.add_prism_x([
        (1.45, -0.95), (10.55, -1.45), (10.55, 0.95), (1.45, 1.35)
    ], -1.05, 1.05, "od_green")
    p.add_prism_x([
        (1.45, -1.25), (10.55, -4.60), (10.55, -3.55), (1.45, -0.55)
    ], -0.82, 0.82, "od_green")
    # Hollow window cavity
    p.add_beveled_box_z(-1.18, -4.78, 10.45, 1.18, 1.25, 11.46, 0.28, "rubber")
    return p


# =============================================================================
# LONGMEN LM-95 & LM-9 (QBZ-95 bullpup, 5.8x42mm)
# =============================================================================

def build_lm95_receiver() -> MeshPart:
    """Authentic bullpup polymer shell: forward grip, mid trigger, rear magwell & buttpad."""
    p = MeshPart("lm95_receiver")
    # Main sleek bullpup chassis running z=-0.95 to z=21.2
    p.add_beveled_box_z(-1.66, -3.10, -0.95, 1.66, 1.90, 21.30, 0.50, "od_green")
    # Upper dust-cover rib / ejection recess near rear cheek weld
    p.add_box(1.56, -0.60, 12.2, 1.72, 0.85, 16.0, "cavity", skip=("nx",))
    p.add_box(1.62, -0.35, 12.5, 1.74, 0.55, 15.6, "steel", skip=("nx",))
    # Rear molded buttpad
    p.add_beveled_box_z(-1.62, -4.40, 21.15, 1.62, 1.75, 22.16, 0.42, "rubber")
    # Forward pistol grip well ahead of magazine
    p.add_swept_chamfer_x([
        (-0.80, 2.20, -2.20, 1.05),
        (-0.20, 2.45, -4.40, 1.08),
        (0.55, 3.05, -6.45, 1.10),
    ], "od_green", ch=0.22)
    # Integrated full-length trigger guard loop
    p.add_prism_x([
        (-0.40, -6.50), (3.10, -6.50), (3.10, -2.95), (2.55, -2.95),
        (2.55, -5.85), (-0.40, -5.85)
    ], -0.45, 0.45, "phosphate")
    p.add_prism_x([(1.05, -4.25), (1.35, -4.20), (1.42, -3.10), (1.12, -3.10)], -0.20, 0.20, "steel")
    # Rear magazine well lip (behind pistol grip)
    p.add_beveled_box_z(-1.58, -4.55, 8.95, 1.58, -2.95, 13.05, 0.26, "phosphate")
    return p


def build_lm9_receiver() -> MeshPart:
    p = build_lm95_receiver()
    p.name = "lm9_receiver"
    # Raised modernized LM-9 top reinforcement rail boss
    p.add_beveled_box_z(-1.32, 1.78, 0.20, 1.32, 2.28, 17.50, 0.20, "gunmetal")
    return p


def build_lm95_barrel_standard() -> MeshPart:
    p = MeshPart("lm95_barrel_standard")
    p.add_oct_cyl_z(0.0, 0.0, -14.2, 0.1, 0.64, 0.72, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -15.0, -14.2, 0.74, 0.74, "steel", segs=8, cap0=True, cap1=False)
    p.add_box(-0.48, 0.50, -10.8, 0.48, 1.12, -9.2, "phosphate")
    return p


def build_lm95_barrel_short() -> MeshPart:
    p = MeshPart("lm95_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -10.7, 0.1, 0.64, 0.72, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -11.5, -10.7, 0.74, 0.74, "steel", segs=8, cap0=True, cap1=False)
    p.add_box(-0.48, 0.50, -8.2, 0.48, 1.12, -6.8, "phosphate")
    return p


def build_lm95_barrel_long() -> MeshPart:
    p = MeshPart("lm95_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -20.2, 0.1, 0.66, 0.74, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -21.0, -20.2, 0.74, 0.74, "steel", segs=8, cap0=True, cap1=False)
    p.add_box(-0.48, 0.50, -12.6, 0.48, 1.12, -10.8, "phosphate")
    return p


def build_lm95_handguard_poly() -> MeshPart:
    p = MeshPart("lm95_handguard_poly")
    p.add_beveled_box_z(-1.52, -1.78, -8.55, 1.52, 1.46, 0.05, 0.44, "od_green")
    # Distinct forward integrated vertical handstop lip
    p.add_beveled_box_z(-1.12, -2.35, -8.66, 1.12, -1.55, -7.25, 0.24, "od_green")
    for z in (-7.2, -5.0, -2.8):
        p.add_box(1.46, -0.45, z, 1.56, 0.55, z + 1.0, "cavity", skip=("nx",))
        p.add_box(-1.56, -0.45, z, -1.46, 0.55, z + 1.0, "cavity", skip=("px",))
    return p


def build_lm95_handguard_rail() -> MeshPart:
    p = MeshPart("lm95_handguard_rail")
    p.add_beveled_box_z(-1.56, -1.85, -8.55, 1.56, 1.46, 0.05, 0.36, "gunmetal")
    p.add_beveled_box_z(-1.08, -2.85, -8.40, 1.08, -1.78, -0.20, 0.14, "phosphate")
    p.add_beveled_box_z(1.48, -0.88, -8.40, 1.80, 0.88, -0.20, 0.14, "phosphate")
    p.add_beveled_box_z(-1.80, -0.88, -8.40, -1.48, 0.88, -0.20, 0.14, "phosphate")
    return p


def build_lm95_carry_handle() -> MeshPart:
    """High iconic QBZ-95 bullpup carry handle bridge with front/rear iron towers."""
    p = MeshPart("lm95_carry_handle")
    # Front and rear riser pillars
    p.add_prism_x([(-1.20, -0.05), (1.35, -0.05), (2.25, 2.55), (-0.15, 2.55)], -0.78, 0.78, "phosphate")
    p.add_prism_x([(12.60, -0.05), (15.35, -0.05), (14.40, 2.55), (11.80, 2.55)], -0.78, 0.78, "phosphate")
    # Elevated bridge spine
    p.add_beveled_box_z(-0.88, 2.45, -1.10, 0.88, 3.45, 15.20, 0.22, "phosphate")
    # Front hooded sight post & rear sight block
    p.add_closed_frame_z(-0.62, 3.40, 0.62, 4.18, -0.32, 3.55, 0.32, 3.98, -1.55, -0.95, "steel")
    p.add_beveled_box_z(-0.82, 3.40, 13.80, 0.82, 4.12, 15.55, 0.16, "steel")
    return p


def build_lm95_rail_handle() -> MeshPart:
    p = MeshPart("lm95_rail_handle")
    p.add_prism_x([(-1.20, -0.05), (1.35, -0.05), (2.25, 2.55), (-0.15, 2.55)], -0.82, 0.82, "gunmetal")
    p.add_prism_x([(12.60, -0.05), (15.35, -0.05), (14.40, 2.55), (11.80, 2.55)], -0.82, 0.82, "gunmetal")
    p.add_beveled_box_z(-1.14, 2.45, -1.50, 1.14, 3.25, 15.50, 0.18, "phosphate")
    for z in (-1.0, 1.2, 3.4, 5.6, 7.8, 10.0, 12.2, 14.0):
        p.add_box(-1.19, 3.20, z, 1.19, 3.52, z + 0.98, "phosphate", skip=("ny",))
    p.add_closed_frame_z(-0.62, 3.40, 0.62, 4.25, -0.32, 3.60, 0.32, 4.05, -1.55, -0.95, "steel")
    return p


def build_lm95_magazine() -> MeshPart:
    """Strongly curved 5.8x42mm ribbed polymer bullpup magazine."""
    p = MeshPart("lm95_magazine")
    sections = [
        (-1.45, 1.45, 1.68, 0.92),
        (-1.60, 1.38, -0.80, 1.00),
        (-1.95, 1.05, -3.40, 1.04),
        (-2.55, 0.45, -6.00, 1.06),
        (-3.20, -0.20, -8.10, 1.08),
    ]
    p.add_swept_rect_x(sections, "od_green")
    p.add_swept_rect_x([(-3.30, -0.30, -8.00, 1.12), (-3.38, -0.38, -8.46, 1.14)], "rubber")
    return p


def build_lm95_drum() -> MeshPart:
    """Heavy 75-rd LM-95 support drum magazine."""
    p = MeshPart("lm95_drum")
    p.add_beveled_box_z(-1.02, -3.10, -1.45, 1.02, 1.68, 1.45, 0.22, "phosphate")
    p.add_oct_cyl_z(0.0, -5.20, -2.18, 2.18, 3.30, 3.30, "od_green", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -5.20, -2.22, -2.12, 1.85, 1.85, "steel", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -5.20, 2.12, 2.22, 1.85, 1.85, "steel", segs=10, cap0=False, cap1=True)
    return p


PARTS = {
    "iw10_lower": build_iw10_lower,
    "iw7_lower": build_iw7_lower,
    "iw10_upper": build_iw10_upper,
    "iw10_barrel_long": build_iw10_barrel_long,
    "iw10_barrel_short": build_iw10_barrel_short,
    "iw10_handguard_slotted": build_iw10_handguard_slotted,
    "iw10_handguard_quad": build_iw10_handguard_quad,
    "iw10_magazine": build_iw10_magazine,
    "iw10_magazine_short": build_iw10_magazine_short,
    "dh2_receiver": build_dh2_receiver,
    "dh7_lower": build_dh7_lower,
    "dh2_barrel_standard": build_dh2_barrel_standard,
    "dh2_barrel_short": build_dh2_barrel_short,
    "dh2_handguard_poly": build_dh2_handguard_poly,
    "dh2_handguard_rail": build_dh2_handguard_rail,
    "dh2_rear_sight": build_dh2_rear_sight,
    "dh2_top_rail": build_dh2_top_rail,
    "dh2_stock_adapter": build_dh2_stock_adapter,
    "dh2_stock_folding": build_dh2_stock_folding,
    "lm95_receiver": build_lm95_receiver,
    "lm9_receiver": build_lm9_receiver,
    "lm95_barrel_standard": build_lm95_barrel_standard,
    "lm95_barrel_short": build_lm95_barrel_short,
    "lm95_barrel_long": build_lm95_barrel_long,
    "lm95_handguard_poly": build_lm95_handguard_poly,
    "lm95_handguard_rail": build_lm95_handguard_rail,
    "lm95_carry_handle": build_lm95_carry_handle,
    "lm95_rail_handle": build_lm95_rail_handle,
    "lm95_magazine": build_lm95_magazine,
    "lm95_drum": build_lm95_drum,
}

WEAPONS = [
    {"id": "iw10", "brand": "IRONWORKS", "name": "IW-10", "caliber": "7.62\u00d751mm", "build": "iw10", "budget_tris": 1800},
    {"id": "iw7",  "brand": "IRONWORKS", "name": "IW-7",  "caliber": "7.62\u00d751mm", "build": "iw7",  "budget_tris": 1800},
    {"id": "dh2",  "brand": "DAEHAN",    "name": "DH-2",  "caliber": "5.56\u00d745mm", "build": "dh2",  "budget_tris": 1750},
    {"id": "dh7",  "brand": "DAEHAN",    "name": "DH-7",  "caliber": "7.62\u00d751mm", "build": "dh7",  "budget_tris": 1800},
    {"id": "lm95", "brand": "LONGMEN",   "name": "LM-95", "caliber": "5.8\u00d742mm",  "build": "lm95", "budget_tris": 1650},
    {"id": "lm9",  "brand": "LONGMEN",   "name": "LM-9",  "caliber": "5.8\u00d742mm",  "build": "lm9",  "budget_tris": 1700},
]
