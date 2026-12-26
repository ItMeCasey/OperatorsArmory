"""Batch 2E — Remaining Shared Attachments (40 parts):
- Optics: holo_sight, reflex_sight, tube_dot, prism_scope, scope, long_scope,
          thermal_scope, magnifier, night_clip, thermal_clip, front_sight, rear_sight
- Muzzle: suppressor, suppressor_compact, suppressor_shotgun, flash_hider,
          compensator, linear_comp, choke_breacher
- Grips/Rails: angled_grip, stubby_grip, hand_stop, bipod, rail_section_long
- Laser/Light variants: laser_blue, laser_cyan, laser_green, laser_ir, laser_purple,
          laser_yellow, pistol_combo, pistol_light, pistol_laser, pistol_laser_*,
          weapon_light_ir

All parts match exact data/oa/gun_part/*.json socket/rail coordinate spaces.
"""
from __future__ import annotations

from ..mesh import MeshPart


# =============================================================================
# OPTICS & IRON SIGHTS
# =============================================================================

def build_holo_sight() -> MeshPart:
    """EOTech-style boxy hooded holographic sight."""
    p = MeshPart("holo_sight")
    p.add_beveled_box_z(-1.42, 0.0, -2.18, 1.42, 0.88, 1.98, 0.16, "phosphate")
    # Hooded outer protective aluminum arch
    p.add_closed_frame_z(-1.72, 0.82, 1.72, 3.48, -1.28, 1.18, 1.28, 3.12, -1.90, 1.65, "gunmetal")
    p.add_quad_lens_z(-1.28, 1.18, 1.28, 3.12, -1.65, -1.0, "optic_front")
    p.add_quad_lens_z(-1.28, 1.18, 1.28, 3.12, 1.35, 1.0, "optic_rear")
    # Side battery hump & amber button accent
    p.add_beveled_box_z(1.40, 0.82, -1.95, 1.82, 1.65, 0.85, 0.14, "phosphate")
    p.add_box(-1.60, 0.35, 1.05, -1.40, 0.72, 1.65, "amber", skip=("px",))
    return p


def build_reflex_sight() -> MeshPart:
    """Open micro RMR-style reflex sight."""
    p = MeshPart("reflex_sight")
    p.add_beveled_box_z(-1.24, 0.0, -0.98, 1.24, 0.45, 0.98, 0.14, "phosphate")
    p.add_closed_frame_z(-1.34, 0.42, 1.34, 2.12, -1.06, 0.65, 1.06, 1.88, -0.45, 0.25, "gunmetal")
    p.add_quad_lens_z(-1.06, 0.65, 1.06, 1.88, -0.20, -1.0, "optic_front")
    p.add_quad_lens_z(-1.06, 0.65, 1.06, 1.88, 0.05, 1.0, "optic_rear")
    return p


def build_tube_dot() -> MeshPart:
    """CompM4 / Aimpoint PRO-style closed 30mm tube red dot on riser."""
    p = MeshPart("tube_dot")
    p.add_beveled_box_z(-1.12, 0.0, -1.65, 1.12, 1.32, 1.65, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, 2.42, -2.58, 2.18, 1.28, 1.28, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    # Windage/elevation capped turrets
    p.add_oct_cyl_y(0.0, 0.0, 3.35, 3.74, 0.38, 0.38, "phosphate", segs=6, cap0=False, cap1=True)
    p.add_box(1.18, 2.10, -0.38, 1.88, 2.75, 0.38, "phosphate")
    p.add_box(-1.52, 2.15, -0.25, -1.24, 2.65, 0.25, "amber", skip=("px",))
    return p


def build_prism_scope() -> MeshPart:
    """ACOG-style 4x fixed prism combat optic with fiber optic top bar."""
    p = MeshPart("prism_scope")
    p.add_beveled_box_z(-1.05, 0.0, -2.90, 1.05, 1.15, 2.90, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, 2.18, -4.58, 3.68, 1.28, 1.06, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    # Iconic fiber optic light-gathering tube along top
    p.add_beveled_box_z(-0.24, 3.18, -3.40, 0.24, 3.48, 1.80, 0.08, "amber")
    p.add_oct_cyl_y(0.0, -0.80, 3.12, 3.48, 0.36, 0.36, "phosphate", segs=6, cap0=False, cap1=True)
    return p


def build_scope() -> MeshPart:
    """1-6x / 3-9x LPVO tactical variable scope with dual ring mount."""
    p = MeshPart("scope")
    # Cantilever ring mount base
    p.add_beveled_box_z(-1.05, 0.0, -4.20, 1.05, 0.72, 4.20, 0.14, "phosphate")
    p.add_box(-1.12, 0.65, -3.40, 1.12, 2.15, -1.80, "phosphate")
    p.add_box(-1.12, 0.65, 1.80, 1.12, 2.15, 3.40, "phosphate")
    # Main tube + flared objective & ocular bells
    p.add_oct_cyl_z(0.0, 2.02, -4.10, 3.80, 0.88, 0.88, "gunmetal", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 2.02, -7.52, -4.10, 1.32, 0.88, "gunmetal", segs=10, cap0=True, cap1=False, lens_cap0="optic_front")
    p.add_oct_cyl_z(0.0, 2.02, 3.80, 6.62, 0.96, 1.18, "gunmetal", segs=10, cap0=False, cap1=True, lens_cap1="optic_rear")
    # Oversized target turrets
    p.add_oct_cyl_y(0.0, 0.0, 2.75, 3.38, 0.48, 0.48, "phosphate", segs=8, cap0=False, cap1=True)
    p.add_box(0.85, 1.65, -0.46, 1.85, 2.40, 0.46, "phosphate")
    return p


def build_long_scope() -> MeshPart:
    """High-magnification long-range precision sniper scope (5-25x56)."""
    p = MeshPart("long_scope")
    p.add_beveled_box_z(-1.18, 0.0, -5.20, 1.18, 0.85, 4.80, 0.16, "phosphate")
    p.add_box(-1.26, 0.78, -4.20, 1.26, 2.45, -2.40, "phosphate")
    p.add_box(-1.26, 0.78, 2.20, 1.26, 2.45, 4.00, "phosphate")
    p.add_oct_cyl_z(0.0, 2.38, -5.20, 4.40, 1.04, 1.04, "gunmetal", segs=10, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 2.38, -11.62, -5.20, 1.88, 1.04, "gunmetal", segs=12, cap0=True, cap1=False, lens_cap0="optic_front")
    p.add_oct_cyl_z(0.0, 2.38, 4.40, 8.92, 1.14, 1.38, "gunmetal", segs=10, cap0=False, cap1=True, lens_cap1="optic_rear")
    # Tall ballistic elevation & parallax turrets
    p.add_oct_cyl_y(0.0, 0.0, 3.25, 4.28, 0.62, 0.62, "phosphate", segs=8, cap0=False, cap1=True)
    p.add_box(1.00, 1.92, -0.58, 2.02, 2.84, 0.58, "phosphate")
    p.add_box(-1.82, 2.02, -0.45, -1.00, 2.74, 0.45, "phosphate")
    return p


def build_thermal_scope() -> MeshPart:
    """Boxy tactical thermal imaging optic with germanium front lens."""
    p = MeshPart("thermal_scope")
    p.add_beveled_box_z(-1.12, 0.0, -3.10, 1.12, 0.96, 2.90, 0.16, "phosphate")
    p.add_beveled_box_z(-1.50, 0.92, -4.58, 1.50, 3.45, 2.40, 0.28, "gunmetal")
    p.add_oct_cyl_z(0.0, 2.18, -4.62, -3.40, 1.08, 1.08, "amber", segs=10, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 2.18, 2.25, 3.72, 1.12, 0.98, "rubber", segs=10, cap0=False, cap1=True, lens_cap1="optic_rear")
    return p


def build_magnifier() -> MeshPart:
    p = MeshPart("magnifier")
    p.add_beveled_box_z(-1.02, 0.0, -1.25, 1.02, 1.25, 1.25, 0.16, "phosphate")
    p.add_oct_cyl_z(0.0, 2.28, -2.32, 2.12, 1.04, 1.04, "gunmetal", segs=10, cap0=True, cap1=True,
                    lens_cap0="optic_front", lens_cap1="optic_rear")
    return p


def build_night_clip() -> MeshPart:
    p = MeshPart("night_clip")
    p.add_beveled_box_z(-1.08, 0.0, -1.65, 1.08, 0.92, 1.45, 0.16, "phosphate")
    p.add_beveled_box_z(-1.28, 0.88, -2.74, 1.28, 3.18, 1.78, 0.28, "od_green")
    p.add_oct_cyl_z(0.0, 2.02, -2.76, -2.10, 0.94, 0.94, "optic_front", segs=8, cap0=True, cap1=False)
    return p


def build_thermal_clip() -> MeshPart:
    p = MeshPart("thermal_clip")
    p.add_beveled_box_z(-1.08, 0.0, -1.65, 1.08, 0.92, 1.45, 0.16, "phosphate")
    p.add_beveled_box_z(-1.22, 0.88, -2.52, 1.22, 3.12, 1.88, 0.26, "gunmetal")
    p.add_oct_cyl_z(0.0, 2.00, -2.55, -1.95, 0.88, 0.88, "amber", segs=8, cap0=True, cap1=False)
    return p


def build_front_sight() -> MeshPart:
    p = MeshPart("front_sight")
    p.add_beveled_box_z(-1.06, 0.0, -0.58, 1.06, 0.48, 0.68, 0.12, "phosphate")
    p.add_closed_frame_z(-0.78, 0.45, 0.78, 1.82, -0.44, 0.65, 0.44, 1.62, -0.35, 0.35, "steel")
    p.add_box(-0.12, 0.65, -0.12, 0.12, 1.42, 0.12, "amber")
    return p


def build_rear_sight() -> MeshPart:
    p = MeshPart("rear_sight")
    p.add_beveled_box_z(-1.06, 0.0, -0.78, 1.06, 0.48, 0.78, 0.12, "phosphate")
    p.add_closed_frame_z(-0.88, 0.45, 0.88, 1.82, -0.46, 0.68, 0.46, 1.62, -0.32, 0.32, "steel")
    return p


# =============================================================================
# MUZZLE DEVICES & SUPPRESSORS
# =============================================================================

def build_suppressor() -> MeshPart:
    p = MeshPart("suppressor")
    p.add_oct_cyl_z(0.0, 0.0, -9.04, 0.05, 0.90, 0.92, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -1.25, 0.0, 0.94, 0.94, "steel", segs=10, cap0=False, cap1=False)
    return p


def build_suppressor_compact() -> MeshPart:
    p = MeshPart("suppressor_compact")
    p.add_oct_cyl_z(0.0, 0.0, -4.92, 0.05, 0.98, 1.02, "phosphate", segs=10, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -0.95, 0.0, 1.04, 1.04, "steel", segs=10, cap0=False, cap1=False)
    return p


def build_suppressor_shotgun() -> MeshPart:
    """Salvo 12-style tall rectangular offset shotgun suppressor."""
    p = MeshPart("suppressor_shotgun")
    p.add_beveled_box_z(-1.36, -0.98, -11.62, 1.36, 2.08, 0.05, 0.34, "phosphate")
    p.add_oct_cyl_z(0.0, 0.0, -11.64, -11.20, 0.68, 0.68, "cavity", segs=8, cap0=True, cap1=False)
    return p


def build_flash_hider() -> MeshPart:
    p = MeshPart("flash_hider")
    p.add_oct_cyl_z(0.0, 0.0, -1.05, 0.05, 0.72, 0.72, "blued_steel", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.88, -1.05, 0.76, 0.72, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_compensator() -> MeshPart:
    p = MeshPart("compensator")
    p.add_oct_cyl_z(0.0, 0.0, -0.95, 0.05, 0.88, 0.82, "phosphate", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.20, -0.95, 0.56, 0.56, "cavity", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -2.75, -2.20, 0.96, 0.96, "phosphate", segs=8, cap0=True, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -3.35, -2.75, 0.56, 0.56, "cavity", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, 0.0, -3.72, -3.35, 0.94, 0.96, "steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_linear_comp() -> MeshPart:
    p = MeshPart("linear_comp")
    p.add_oct_cyl_z(0.0, 0.0, -3.54, 0.05, 1.06, 0.98, "gunmetal", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    return p


def build_choke_breacher() -> MeshPart:
    p = MeshPart("choke_breacher")
    p.add_oct_cyl_z(0.0, 0.0, -2.15, 0.05, 1.02, 0.96, "blued_steel", segs=8, cap0=True, cap1=False, lens_cap0="cavity")
    p.add_oct_cyl_z(0.0, 0.0, -3.08, -2.15, 1.10, 1.02, "steel", segs=6, cap0=True, cap1=False, lens_cap0="cavity")
    return p


# =============================================================================
# GRIPS, BIPOD & RAIL
# =============================================================================

def build_angled_grip() -> MeshPart:
    p = MeshPart("angled_grip")
    p.add_beveled_box_z(-0.96, -0.58, -2.58, 0.96, 0.05, 1.90, 0.16, "polymer_fde")
    p.add_prism_x([(-2.55, -0.55), (-1.45, -2.98), (0.85, -1.55), (1.88, -0.55)], -0.94, 0.94, "polymer_fde")
    return p


def build_stubby_grip() -> MeshPart:
    p = MeshPart("stubby_grip")
    p.add_beveled_box_z(-0.96, -0.60, -1.08, 0.96, 0.05, 1.08, 0.18, "phosphate")
    p.add_oct_cyl_y(0.0, 0.0, -2.75, -0.58, 0.86, 0.92, "polymer_fde", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_y(0.0, 0.0, -3.12, -2.68, 0.92, 0.86, "rubber", segs=8, cap0=True, cap1=False)
    return p


def build_hand_stop() -> MeshPart:
    p = MeshPart("hand_stop")
    p.add_beveled_box_z(-0.94, -0.45, -0.78, 0.94, 0.05, 0.78, 0.14, "phosphate")
    p.add_prism_x([(-0.55, -0.42), (0.55, -0.42), (0.15, -1.56), (-0.35, -1.56)], -0.72, 0.72, "rubber")
    return p


def build_bipod() -> MeshPart:
    p = MeshPart("bipod")
    p.add_beveled_box_z(-1.55, -1.35, -1.18, 1.55, 0.05, 1.18, 0.22, "phosphate")
    # Deployed splayed legs
    p.add_prism_z([(-1.25, -1.10), (-0.65, -1.10), (-3.15, -9.60), (-3.75, -9.60)], -0.45, 0.45, "blued_steel")
    p.add_prism_z([(0.65, -1.10), (1.25, -1.10), (3.75, -9.60), (3.15, -9.60)], -0.45, 0.45, "blued_steel")
    p.add_beveled_box_z(-3.84, -9.80, -0.72, -3.05, -9.15, 0.72, 0.16, "rubber")
    p.add_beveled_box_z(3.05, -9.80, -0.72, 3.84, -9.15, 0.72, 0.16, "rubber")
    return p


def build_rail_section_long() -> MeshPart:
    p = MeshPart("rail_section_long")
    p.add_prism_z([
        (-1.12, -0.04), (1.12, -0.04), (1.12, 0.48),
        (0.90, 0.72), (-0.90, 0.72), (-1.12, 0.48)
    ], -4.88, 4.88, "phosphate")
    for z in (-4.4, -2.4, -0.4, 1.6, 3.6):
        p.add_box(-1.16, 0.68, z, 1.16, 0.94, z + 0.92, "phosphate", skip=("ny",))
    return p


# =============================================================================
# LASERS & LIGHTS
# =============================================================================

def _make_peq_laser(name: str, body_mat: str, lens_mat: str = "laser_lens") -> MeshPart:
    p = MeshPart(name)
    p.add_beveled_box_z(-0.90, 0.0, -1.96, 0.78, 1.54, 1.84, 0.20, body_mat)
    p.add_box(-0.62, -0.05, -1.72, 0.62, 0.22, 1.56, "phosphate", skip=("py",))
    p.add_box(-1.14, 0.48, -0.62, -0.88, 1.14, 0.82, "rubber", skip=("px",))
    p.add_oct_cyl_z(-0.08, 1.08, -2.18, -1.90, 0.38, 0.38, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0=lens_mat)
    p.add_oct_cyl_z(-0.08, 0.50, -2.12, -1.90, 0.25, 0.25, "steel", segs=6, cap0=True, cap1=False)
    return p


def build_weapon_light_ir() -> MeshPart:
    p = MeshPart("weapon_light_ir")
    p.add_beveled_box_z(-0.58, -0.80, -1.20, 0.58, 0.05, 1.20, 0.16, "phosphate")
    p.add_oct_cyl_z(0.0, -1.10, -2.52, 2.25, 0.62, 0.62, "od_green", segs=8, cap0=False, cap1=False)
    p.add_oct_cyl_z(0.0, -1.10, -3.82, -2.42, 0.90, 0.76, "phosphate", segs=8, cap0=True, cap1=False, lens_cap0="laser_lens")
    p.add_oct_cyl_z(0.0, -1.10, 2.18, 2.74, 0.56, 0.62, "rubber", segs=8, cap0=False, cap1=True)
    return p


def build_pistol_light() -> MeshPart:
    p = MeshPart("pistol_light")
    p.add_beveled_box_z(-1.18, -1.85, -2.62, 1.18, 0.04, 1.58, 0.24, "phosphate")
    p.add_oct_cyl_z(0.0, -0.92, -2.64, -1.60, 0.84, 0.84, "gunmetal", segs=8, cap0=True, cap1=False, lens_cap0="light_lens")
    return p


def build_pistol_combo() -> MeshPart:
    p = build_pistol_light()
    p.name = "pistol_combo"
    p.add_beveled_box_z(-0.92, -2.58, -2.10, 0.92, -1.80, 1.05, 0.18, "phosphate")
    p.add_oct_cyl_z(0.0, -2.20, -2.24, -2.06, 0.30, 0.30, "laser_lens", segs=6, cap0=True, cap1=False)
    return p


def _make_pistol_laser(name: str, body_mat: str, lens_mat: str = "laser_lens") -> MeshPart:
    p = MeshPart(name)
    p.add_beveled_box_z(-1.14, -1.56, -1.82, 1.14, 0.04, 1.32, 0.22, body_mat)
    p.add_oct_cyl_z(0.0, -0.82, -1.84, -1.40, 0.38, 0.38, "phosphate", segs=6, cap0=True, cap1=False, lens_cap0=lens_mat)
    return p


PARTS = {
    "holo_sight": build_holo_sight,
    "reflex_sight": build_reflex_sight,
    "tube_dot": build_tube_dot,
    "prism_scope": build_prism_scope,
    "scope": build_scope,
    "long_scope": build_long_scope,
    "thermal_scope": build_thermal_scope,
    "magnifier": build_magnifier,
    "night_clip": build_night_clip,
    "thermal_clip": build_thermal_clip,
    "front_sight": build_front_sight,
    "rear_sight": build_rear_sight,
    "suppressor": build_suppressor,
    "suppressor_compact": build_suppressor_compact,
    "suppressor_shotgun": build_suppressor_shotgun,
    "flash_hider": build_flash_hider,
    "compensator": build_compensator,
    "linear_comp": build_linear_comp,
    "choke_breacher": build_choke_breacher,
    "angled_grip": build_angled_grip,
    "stubby_grip": build_stubby_grip,
    "hand_stop": build_hand_stop,
    "bipod": build_bipod,
    "rail_section_long": build_rail_section_long,
    "laser_blue": lambda: _make_peq_laser("laser_blue", "gunmetal", "optic_front"),
    "laser_cyan": lambda: _make_peq_laser("laser_cyan", "gunmetal", "optic_front"),
    "laser_green": lambda: _make_peq_laser("laser_green", "od_green", "amber"),
    "laser_ir": lambda: _make_peq_laser("laser_ir", "phosphate", "cavity"),
    "laser_purple": lambda: _make_peq_laser("laser_purple", "blued_steel", "laser_lens"),
    "laser_yellow": lambda: _make_peq_laser("laser_yellow", "polymer_fde", "amber"),
    "weapon_light_ir": build_weapon_light_ir,
    "pistol_light": build_pistol_light,
    "pistol_combo": build_pistol_combo,
    "pistol_laser": lambda: _make_pistol_laser("pistol_laser", "phosphate", "laser_lens"),
    "pistol_laser_blue": lambda: _make_pistol_laser("pistol_laser_blue", "gunmetal", "optic_front"),
    "pistol_laser_cyan": lambda: _make_pistol_laser("pistol_laser_cyan", "gunmetal", "optic_front"),
    "pistol_laser_green": lambda: _make_pistol_laser("pistol_laser_green", "od_green", "amber"),
    "pistol_laser_ir": lambda: _make_pistol_laser("pistol_laser_ir", "phosphate", "cavity"),
    "pistol_laser_purple": lambda: _make_pistol_laser("pistol_laser_purple", "blued_steel", "laser_lens"),
    "pistol_laser_yellow": lambda: _make_pistol_laser("pistol_laser_yellow", "polymer_fde", "amber"),
}

WEAPONS = []
