"""Batch 2B — AK / SMG / PDW families (34 parts):
zk47 (14), vs9 (3), m9k (12), k9 (3), k46 (2).

Authentic silhouettes: curved AK steel/bakelite mags, laminated wood furniture,
integrally suppressed VS-9, MP5 cocking tube & PDW stock, compact Karst PDWs.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# ZARYA ZK-47 (7.62x39mm AK-pattern)
# =============================================================================

def build_zk47_receiver() -> MeshPart:
    p = MeshPart("zk47_receiver")
    # Stamped AK sheet-metal receiver body
    p.add_beveled_box_z(-1.54, -2.32, -7.48, 1.54, 0.72, 9.48, 0.24, "phosphate")
    # Front trunnion & rear sight block hump
    p.add_beveled_box_z(-1.42, 0.65, -7.50, 1.42, 2.72, -3.40, 0.24, "blued_steel")
    # AK tangent rear sight ramp
    p.add_prism_x([(-7.10, 2.65), (-3.55, 2.65), (-4.05, 2.86), (-6.80, 2.86)], -0.78, 0.78, "steel")
    # Large iconic AK stamped selector lever & charging handle (right side)
    p.add_prism_x([(-1.20, -0.45), (5.80, -0.10), (5.80, 0.55), (-1.20, 0.15)], 1.50, 1.72, "steel")
    p.add_box(1.52, 0.15, -3.85, 2.72, 0.78, -2.95, "steel")
    # Flared AK magwell / paddle release housing
    p.add_beveled_box_z(-1.42, -3.05, -5.85, 1.42, -2.20, -0.95, 0.18, "phosphate")
    p.add_box(-0.55, -3.45, -1.15, 0.55, -2.15, -0.55, "steel")
    # AK trigger guard & hooked trigger
    p.add_prism_x([
        (-0.85, -4.18), (2.75, -4.18), (3.45, -3.55), (3.45, -2.25),
        (3.10, -2.25), (3.10, -3.45), (2.60, -3.88), (-0.85, -3.88)
    ], -0.34, 0.34, "phosphate")
    p.add_prism_x([(1.45, -3.58), (1.78, -3.48), (1.88, -2.35), (1.55, -2.35)], -0.18, 0.18, "steel")
    # Side dovetail optic rail bracket (left side)
    p.add_beveled_box_z(-1.63, -1.42, -0.55, -1.48, -0.15, 6.95, 0.08, "gunmetal")
    return p


def build_zk47_cover() -> MeshPart:
    """Ribbed stamped AK dust cover."""
    p = MeshPart("zk47_cover")
    p.add_beveled_box_z(-1.42, -0.02, 0.0, 1.42, 1.38, 15.38, 0.48, "blued_steel")
    for z in (2.2, 5.2, 8.2, 11.2, 13.6):
        p.add_box(-1.12, 1.24, z, 1.12, 1.45, z + 0.65, "phosphate", skip=("ny",))
    return p


def build_zk47_cover_rail() -> MeshPart:
    """Railed dust cover (AK-12 / B-33 style)."""
    p = MeshPart("zk47_cover_rail")
    p.add_beveled_box_z(-1.44, -0.02, 0.0, 1.44, 1.38, 15.38, 0.40, "gunmetal")
    p.add_beveled_box_z(-1.12, 1.28, 0.20, 1.12, 1.62, 15.10, 0.12, "phosphate")
    for z in (0.7, 2.9, 5.1, 7.3, 9.5, 11.7, 13.7):
        p.add_box(-1.18, 1.56, z, 1.18, 1.85, z + 0.98, "phosphate", skip=("ny",))
    return p


def build_zk47_barrel() -> MeshPart:
    p = MeshPart("zk47_barrel")
    p.add_oct_cyl_z(0.0, 0.0, -21.4, 0.1, 0.64, 0.72, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -22.13, -21.4, 0.72, 0.72, "steel", segs=8, cap0=True, cap1=False)
    # Underbarrel cleaning rod
    p.add_oct_cyl_z(0.0, -0.62, -19.8, -1.2, 0.14, 0.14, "steel", segs=6, cap0=True, cap1=False)
    # 45-degree gas block
    p.add_prism_x([(-13.8, 0.0), (-11.9, 0.0), (-11.4, 1.85), (-12.9, 1.85)], -0.68, 0.68, "phosphate")
    # Classic AK front A-frame sight tower
    p.add_prism_x([(-19.8, -0.2), (-18.1, -0.2), (-18.5, 2.75), (-19.4, 2.75)], -0.66, 0.66, "blued_steel")
    p.add_closed_frame_z(-0.56, 2.00, 0.56, 2.75, -0.28, 2.15, 0.28, 2.65, -19.4, -18.5, "phosphate")
    return p


def build_zk47_brake() -> MeshPart:
    """Classic AK slant muzzle brake."""
    p = MeshPart("zk47_brake")
    p.add_oct_cyl_z(0.0, 0.0, -1.55, 0.05, 0.72, 0.72, "blued_steel", segs=8, cap0=True, cap1=False)
    p.add_prism_x([(-2.70, -0.65), (-1.50, -0.65), (-1.50, 0.65), (-2.10, 0.65)], -0.64, 0.64, "phosphate")
    return p


def build_zk47_gas_tube() -> MeshPart:
    p = MeshPart("zk47_gas_tube")
    p.add_oct_cyl_z(0.0, 0.0, -13.95, 0.05, 0.56, 0.56, "blued_steel", segs=8, cap0=True, cap1=False)
    # Upper wooden gas-tube cover
    p.add_beveled_box_z(-1.24, -0.45, -10.8, 1.24, 0.72, -1.4, 0.34, "wood")
    return p


def build_zk47_handguard_wood() -> MeshPart:
    """Classic laminated AK wooden lower handguard with palm swells."""
    p = MeshPart("zk47_handguard_wood")
    p.add_beveled_box_z(-1.82, -2.22, -11.45, 1.82, 0.76, -0.05, 0.54, "wood")
    p.add_beveled_box_z(-1.92, -1.75, -9.20, 1.92, 0.35, -2.80, 0.44, "wood")
    # Front retainer steel cap
    p.add_beveled_box_z(-1.46, -1.85, -11.50, 1.46, 0.78, -10.65, 0.32, "blued_steel")
    return p


def build_zk47_handguard_rail() -> MeshPart:
    p = MeshPart("zk47_handguard_rail")
    p.add_beveled_box_z(-1.60, -2.20, -11.45, 1.60, 0.76, -0.05, 0.34, "gunmetal")
    p.add_beveled_box_z(-1.08, -2.62, -11.30, 1.08, -2.14, -0.25, 0.14, "phosphate")
    p.add_beveled_box_z(1.52, -1.25, -11.30, 1.86, 0.55, -0.25, 0.14, "phosphate")
    p.add_beveled_box_z(-1.86, -1.25, -11.30, -1.52, 0.55, -0.25, 0.14, "phosphate")
    for z in (-10.6, -8.2, -5.8, -3.4):
        p.add_box(1.56, -0.75, z, 1.66, 0.05, z + 1.05, "cavity", skip=("nx",))
        p.add_box(-1.66, -0.75, z, -1.56, 0.05, z + 1.05, "cavity", skip=("px",))
    return p


def build_zk47_grip() -> MeshPart:
    """Slender ribbed bakelite AK pistol grip."""
    p = MeshPart("zk47_grip")
    p.add_swept_chamfer_x([
        (-1.02, 1.38, 0.72, 1.02),
        (-0.55, 1.72, -1.25, 1.06),
        (0.10, 2.28, -3.35, 1.12),
        (0.75, 2.95, -5.16, 1.14),
    ], "bakelite", ch=0.22)
    return p


def build_zk47_magazine() -> MeshPart:
    """Iconic strongly-curved 30-round AK bakelite magazine."""
    p = MeshPart("zk47_magazine")
    sections = [
        (-1.50, 1.98, 1.58, 0.96),
        (-1.75, 1.82, -0.60, 1.06),
        (-2.22, 1.38, -2.90, 1.08),
        (-2.90, 0.72, -5.30, 1.10),
        (-3.75, -0.10, -7.75, 1.12),
        (-4.72, -1.05, -9.85, 1.14),
    ]
    p.add_swept_rect_x(sections, "bakelite")
    p.add_swept_rect_x([
        (-4.88, -1.20, -9.72, 1.18),
        (-5.04, -1.35, -10.12, 1.18),
    ], "phosphate")
    return p


def build_zk47_magazine_long() -> MeshPart:
    """Long 40-round RPK curved steel magazine."""
    p = MeshPart("zk47_magazine_long")
    sections = [
        (-1.50, 1.98, 1.58, 0.96),
        (-1.82, 1.78, -1.10, 1.06),
        (-2.45, 1.18, -3.90, 1.08),
        (-3.35, 0.30, -6.70, 1.10),
        (-4.52, -0.82, -9.45, 1.12),
        (-5.90, -2.15, -11.95, 1.14),
        (-6.90, -3.12, -12.60, 1.16),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    p.add_swept_rect_x([(-7.22, -3.38, -12.48, 1.18), (-7.38, -3.52, -12.82, 1.18)], "phosphate")
    return p


def build_zk47_drum() -> MeshPart:
    """Heavy 75-rd steel AK drum magazine."""
    p = MeshPart("zk47_drum")
    p.add_beveled_box_z(-1.10, -3.20, -1.75, 1.10, 1.58, 1.75, 0.22, "phosphate")
    p.add_oct_cyl_z(0.0, -5.50, -2.36, 2.36, 3.60, 3.60, "blued_steel", segs=12, cap0=True, cap1=True)
    p.add_oct_cyl_z(0.0, -5.50, -2.42, -2.32, 2.15, 2.15, "steel", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, -5.50, 2.32, 2.42, 2.15, 2.15, "steel", segs=10, cap0=False, cap1=True)
    return p


def build_zk47_stock_wood() -> MeshPart:
    """Classic angled laminated wood AK-47 fixed buttstock."""
    p = MeshPart("zk47_stock_wood")
    p.add_prism_x([
        (-0.45, -1.20), (14.85, -4.95), (14.85, 0.85), (-0.45, 0.96)
    ], -1.16, 1.16, "wood")
    p.add_beveled_box_z(-1.20, -5.12, 14.80, 1.20, 0.96, 15.68, 0.24, "blued_steel")
    return p


def build_zk47_stock_folding() -> MeshPart:
    """AKS-74 skeletal side-folding triangle steel stock."""
    p = MeshPart("zk47_stock_folding")
    p.add_beveled_box_z(-1.25, -1.25, -0.05, 1.28, 1.05, 1.15, 0.22, "blued_steel")
    p.add_prism_x([(1.05, 0.25), (14.15, 0.45), (14.15, 1.02), (1.05, 0.92)], -0.45, 0.45, "phosphate")
    p.add_prism_x([(1.05, -1.15), (14.15, -4.85), (14.15, -4.25), (1.05, -0.55)], -0.45, 0.45, "phosphate")
    p.add_beveled_box_z(-1.12, -5.02, 13.85, 1.12, 1.05, 14.65, 0.22, "rubber")
    return p


# =============================================================================
# ZARYA VS-9 (9x39mm integrally suppressed rifle)
# =============================================================================

def build_vs9_receiver() -> MeshPart:
    p = build_zk47_receiver()
    p.name = "vs9_receiver"
    return p


def build_vs9_barrel() -> MeshPart:
    """Fat matte integrally suppressed 9x39mm AS Val barrel shroud."""
    p = MeshPart("vs9_barrel")
    p.add_oct_cyl_z(0.0, 0.0, -12.60, 0.1, 1.20, 1.24, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -12.62, -11.90, 1.26, 1.26, "blued_steel", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_box(-0.34, 1.10, -11.6, 0.34, 1.50, -10.8, "steel")
    return p


def build_vs9_magazine() -> MeshPart:
    p = build_zk47_magazine()
    p.name = "vs9_magazine"
    # Swap bakelite look for matte plum/phosphate by rebuilding slightly shorter straighter curve
    p2 = MeshPart("vs9_magazine")
    sections = [
        (-1.40, 1.95, 1.58, 0.94),
        (-1.58, 1.80, -0.95, 1.02),
        (-1.95, 1.45, -3.55, 1.04),
        (-2.50, 0.90, -6.10, 1.06),
        (-3.20, 0.25, -8.55, 1.08),
    ]
    p2.add_swept_rect_x(sections, "phosphate")
    p2.add_swept_rect_x([(-3.35, 0.10, -8.45, 1.12), (-3.48, -0.05, -8.90, 1.14)], "rubber")
    return p2


# =============================================================================
# MAREK M9K (9x19mm MP5-style SMG)
# =============================================================================

def build_m9k_receiver() -> MeshPart:
    p = MeshPart("m9k_receiver")
    # Tubular MP5 upper receiver spine
    p.add_oct_cyl_z(0.0, 0.55, -5.98, 7.05, 1.38, 1.38, "blued_steel", segs=8, cap0=True, cap1=True)
    # Polymer lower trigger housing
    p.add_beveled_box_z(-1.38, -2.45, -1.60, 1.38, 0.20, 6.95, 0.24, "phosphate")
    # Angled 9mm magwell
    p.add_beveled_box_z(-1.34, -4.18, -5.45, 1.34, -0.25, -1.25, 0.24, "blued_steel")
    # Rounded trigger guard
    p.add_prism_x([
        (-1.10, -3.85), (1.85, -3.85), (2.40, -3.20), (2.40, -2.30),
        (2.08, -2.30), (2.08, -3.05), (1.72, -3.55), (-1.10, -3.55)
    ], -0.34, 0.34, "phosphate")
    p.add_prism_x([(0.65, -3.30), (0.95, -3.22), (1.02, -2.40), (0.72, -2.40)], -0.18, 0.18, "steel")
    # Top weld rail
    p.add_beveled_box_z(-0.98, 1.48, -5.40, 0.98, 1.85, 6.40, 0.14, "phosphate")
    # Ejection port
    p.add_box(1.16, 0.10, -3.80, 1.36, 1.05, -0.50, "cavity", skip=("nx",))
    return p


def build_m9k_barrel_short() -> MeshPart:
    p = MeshPart("m9k_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -7.55, 0.1, 0.62, 0.70, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -8.13, -7.55, 0.72, 0.72, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_m9k_barrel_long() -> MeshPart:
    p = MeshPart("m9k_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -11.45, 0.1, 0.62, 0.70, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -12.19, -11.45, 0.72, 0.72, "steel", segs=8, cap0=True, cap1=False)
    return p


def build_m9k_barrel_silent() -> MeshPart:
    """MP5SD integrally suppressed thick ribbed shroud."""
    p = MeshPart("m9k_barrel_silent")
    p.add_oct_cyl_z(0.0, 0.0, -15.74, 0.1, 1.24, 1.26, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    for z in (-14.8, -13.0, -11.2, -9.4, -7.6):
        p.add_oct_cyl_z(0.0, 0.0, z - 0.55, z, 1.28, 1.28, "rubber", segs=10, cap0=False, cap1=False)
    return p


def build_m9k_handguard_poly() -> MeshPart:
    """Classic curved MP5 tropical wide polymer handguard."""
    p = MeshPart("m9k_handguard_poly")
    p.add_beveled_box_z(-1.68, -2.18, -6.50, 1.68, 1.48, 0.02, 0.60, "phosphate")
    # Hooded upper cocking tube
    p.add_oct_cyl_z(0.0, 1.15, -6.55, 0.02, 0.66, 0.66, "blued_steel", segs=8, cap0=True, cap1=False)
    p.add_box(-1.72, 0.90, -5.8, -0.58, 1.40, -5.0, "steel")
    return p


def build_m9k_handguard_slotted() -> MeshPart:
    p = MeshPart("m9k_handguard_slotted")
    p.add_beveled_box_z(-1.62, -1.48, -6.30, 1.62, 1.42, 0.02, 0.42, "gunmetal")
    p.add_beveled_box_z(-1.06, 1.32, -6.28, 1.06, 1.72, 0.02, 0.14, "phosphate")
    for z in (-5.2, -3.1, -1.4):
        p.add_box(1.56, -0.35, z, 1.66, 0.35, z + 0.9, "cavity", skip=("nx",))
        p.add_box(-1.66, -0.35, z, -1.56, 0.35, z + 0.9, "cavity", skip=("px",))
    return p


def build_m9k_handguard_quad() -> MeshPart:
    p = MeshPart("m9k_handguard_quad")
    p.add_beveled_box_z(-1.60, -1.52, -6.30, 1.60, 1.44, 0.02, 0.34, "gunmetal")
    p.add_beveled_box_z(-1.08, 1.36, -6.28, 1.08, 1.82, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-1.08, -1.94, -6.28, 1.08, -1.48, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(1.52, -0.96, -6.28, 2.18, 0.96, 0.02, 0.14, "phosphate")
    p.add_beveled_box_z(-2.18, -0.96, -6.28, -1.52, 0.96, 0.02, 0.14, "phosphate")
    return p


def build_m9k_magazine() -> MeshPart:
    """Iconic curved 30-rd steel MP5 9mm magazine."""
    p = MeshPart("m9k_magazine")
    sections = [
        (-1.10, 1.15, 1.72, 0.88),
        (-1.22, 1.08, -0.80, 0.96),
        (-1.42, 0.88, -3.40, 0.98),
        (-1.70, 0.60, -5.80, 1.00),
        (-2.02, 0.28, -7.60, 1.02),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    p.add_swept_rect_x([(-2.06, 0.24, -7.52, 1.05), (-2.12, 0.18, -7.88, 1.05)], "rubber")
    return p


def build_m9k_magazine_short() -> MeshPart:
    p = MeshPart("m9k_magazine_short")
    sections = [
        (-1.08, 1.15, 1.72, 0.88),
        (-1.22, 1.05, -0.90, 0.96),
        (-1.46, 0.80, -3.20, 0.98),
        (-1.72, 0.55, -5.05, 1.00),
    ]
    p.add_swept_rect_x(sections, "blued_steel")
    p.add_swept_rect_x([(-1.78, 0.48, -5.00, 1.05), (-1.84, 0.42, -5.30, 1.05)], "rubber")
    return p


def build_m9k_stock_adapter() -> MeshPart:
    p = MeshPart("m9k_stock_adapter")
    p.add_beveled_box_z(-1.38, -1.38, 0.0, 1.38, 0.84, 1.28, 0.28, "phosphate")
    return p


def build_m9k_stock_pdw() -> MeshPart:
    """MP5A3 twin-rail collapsible wire PDW stock."""
    p = MeshPart("m9k_stock_pdw")
    p.add_beveled_box_z(-1.48, -1.32, 0.0, 1.48, 0.84, 1.35, 0.24, "blued_steel")
    # Dual side steel struts
    p.add_box(-1.54, -0.45, 0.95, -1.16, 0.25, 8.20, "steel")
    p.add_box(1.16, -0.45, 0.95, 1.54, 0.25, 8.20, "steel")
    # Compact concave rubber buttplate
    p.add_beveled_box_z(-1.52, -4.08, 7.95, 1.52, 0.82, 8.75, 0.26, "rubber")
    return p


def build_m9k_stock_folding() -> MeshPart:
    """UMP-style side-folding polymer SMG stock."""
    p = MeshPart("m9k_stock_folding")
    p.add_beveled_box_z(-1.30, -1.32, -0.05, 1.35, 1.02, 1.35, 0.24, "phosphate")
    p.add_prism_x([(1.25, -0.25), (12.15, -0.75), (12.15, 0.72), (1.25, 0.85)], -0.82, 0.82, "phosphate")
    p.add_prism_x([(1.25, -1.15), (12.15, -4.85), (12.15, -3.75), (1.25, -0.35)], -0.72, 0.72, "phosphate")
    p.add_beveled_box_z(-1.18, -5.12, 11.95, 1.18, 0.96, 12.85, 0.26, "rubber")
    return p


# =============================================================================
# KARST K-9 & K-46 (Compact polymer PDWs: MP7 / K-9)
# =============================================================================

def build_k9_receiver() -> MeshPart:
    p = MeshPart("k9_receiver")
    # Tall boxy monolithic polymer PDW body
    p.add_beveled_box_z(-1.32, -1.85, -4.28, 1.32, 1.48, 5.08, 0.30, "gunmetal")
    # Top Picatinny rail
    p.add_beveled_box_z(-1.02, 1.42, -4.18, 1.02, 1.84, 4.95, 0.12, "phosphate")
    # Grip-fed pistol grip
    p.add_swept_chamfer_x([
        (-0.20, 2.80, -1.75, 1.12),
        (0.35, 3.25, -3.95, 1.16),
        (0.95, 3.78, -6.10, 1.18),
    ], "phosphate", ch=0.22)
    # Integrated knuckle trigger guard
    p.add_prism_x([
        (-2.85, -1.80), (-2.85, -4.25), (0.65, -4.25), (0.65, -3.85),
        (-2.35, -3.85), (-2.35, -1.80)
    ], -0.45, 0.45, "phosphate")
    # Side mini-rails & ejection port
    p.add_box(1.26, -0.35, -1.65, 1.38, 0.65, 1.45, "cavity", skip=("nx",))
    p.add_box(1.28, -0.75, -3.85, 1.52, 0.25, -2.05, "phosphate", skip=("nx",))
    p.add_box(-1.52, -0.75, -3.85, -1.28, 0.25, -2.05, "phosphate", skip=("px",))
    return p


def build_k46_receiver() -> MeshPart:
    p = build_k9_receiver()
    p.name = "k46_receiver"
    return p


def build_k9_barrel_short() -> MeshPart:
    p = MeshPart("k9_barrel_short")
    p.add_oct_cyl_z(0.0, 0.0, -3.60, 0.1, 0.60, 0.66, "blued_steel", segs=8, cap0=True, cap1=False)
    return p


def build_k9_barrel_long() -> MeshPart:
    p = MeshPart("k9_barrel_long")
    p.add_oct_cyl_z(0.0, 0.0, -7.80, 0.1, 0.62, 0.72, "blued_steel", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -5.20, -4.40, 0.96, 0.96, "phosphate", segs=8, cap0=True, cap1=True)
    return p


def build_k46_magazine() -> MeshPart:
    """Extended 40-rd 4.6x30mm PDW stick magazine feeding through the grip."""
    p = MeshPart("k46_magazine")
    p.add_swept_rect_x([
        (-1.40, 1.10, 5.00, 0.92),
        (-0.85, 1.65, 0.0, 0.98),
        (-0.15, 2.35, -4.95, 1.02),
    ], "phosphate")
    p.add_swept_rect_x([(-0.22, 2.58, -4.90, 1.12), (-0.12, 2.64, -5.34, 1.14)], "rubber")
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
    {"id": "zk47", "brand": "ZARYA", "name": "ZK-47", "caliber": "7.62\u00d739mm", "build": "zk47", "budget_tris": 1750},
    {"id": "vs9",  "brand": "ZARYA", "name": "VS-9",  "caliber": "9\u00d739mm",    "build": "vs9",  "budget_tris": 1700},
    {"id": "m9k",  "brand": "MAREK", "name": "M9K",   "caliber": "9\u00d719mm",    "build": "m9k",  "budget_tris": 1650},
    {"id": "k9",   "brand": "KARST", "name": "K-9",   "caliber": "9\u00d719mm",    "build": "k9",   "budget_tris": 1350},
    {"id": "k46",  "brand": "KARST", "name": "K-46",  "caliber": "4.6\u00d730mm",  "build": "k46",  "budget_tris": 1350},
]
