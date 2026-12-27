"""Build +20 high-detail OperatorsArmory weapon attachments (NeoForge 26.3).

Exports:
  - assets/oa/models/item/gun_obj/<id>.obj
  - assets/oa/models/item/part/<id>.json   (explicit textures + particle + display)
  - assets/oa/items/<id>.json              (oa:assembled root wrapper)
  - data/oa/gun_part/<id>.json             (slots, clamp, solid, stats, sight/beam/tags)
  - Updates data/oa/gun_parts.json         (idempotently)
  - Updates assets/oa/lang/en_us.json      (idempotently)
  - Viewer OBJs + stats.json in art/obj_work/attachments_expansion/
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "obj_pipeline"))

from mesh import MeshPart, _normalize_tri_uvs, _v_cross, _v_dot, _v_norm, _v_sub, write_part_obj, write_viewer_part_obj

GUN_OBJ_DIR = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "models" / "item" / "gun_obj"
PART_JSON_DIR = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "models" / "item" / "part"
ITEMS_JSON_DIR = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "items"
DATA_PART_DIR = ROOT / "common" / "src" / "main" / "resources" / "data" / "oa" / "gun_part"
GUN_PARTS_INDEX = ROOT / "common" / "src" / "main" / "resources" / "data" / "oa" / "gun_parts.json"
LANG_EN_US = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "lang" / "en_us.json"
ICON_OUT_DIR = ROOT / "version-26.3" / "src" / "main" / "resources" / "assets" / "oa" / "textures" / "item" / "gun_obj_icon"
WORK_DIR = ROOT / "art" / "obj_work" / "attachments_expansion"

MAT_TO_TEX = {
    "gunmetal": "oa:item/gun_obj/tex_gunmetal",
    "phosphate": "oa:item/gun_obj/tex_phosphate",
    "cavity": "oa:item/gun_obj/tex_cavity",
    "steel": "oa:item/gun_obj/tex_steel_accent",
    "polymer_fde": "oa:item/gun_obj/tex_polymer_fde",
    "polymer_tan": "oa:item/gun_obj/tex_polymer_tan",
    "rubber": "oa:item/gun_obj/tex_rubber",
    "brass": "oa:item/gun_obj/tex_brass",
    "optic_front": "oa:item/gun_obj/tex_optic_front",
    "optic_rear": "oa:item/gun_obj/tex_optic_rear",
    "light_lens": "oa:item/gun_obj/tex_light_lens",
    "laser_lens": "oa:item/gun_obj/tex_laser_lens",
    "amber": "oa:item/gun_obj/tex_amber_accent",
    "wood": "oa:item/gun_obj/tex_wood",
    "bakelite": "oa:item/gun_obj/tex_bakelite",
    "od_green": "oa:item/gun_obj/tex_od_green",
    "blued_steel": "oa:item/gun_obj/tex_blued_steel",
}


def add_rot_tris(part: MeshPart, extra_tris: list[tuple], axis: str, deg: float, pivot=(0.0, 0.0, 0.0)):
    """Rotate a list of tris around axis ('x','y','z') passing through pivot, then append to part."""
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    px, py, pz = pivot

    def rot_pt(pt):
        x, y, z = pt[0] - px, pt[1] - py, pt[2] - pz
        if axis == "z":
            return (x * c - y * s + px, x * s + y * c + py, z + pz)
        elif axis == "x":
            return (x + px, y * c - z * s + py, y * s + z * c + pz)
        else:
            return (x * c + z * s + px, y + py, -x * s + z * c + pz)

    def rot_n(n):
        x, y, z = n
        if axis == "z":
            return (x * c - y * s, x * s + y * c, z)
        elif axis == "x":
            return (x, y * c - z * s, y * s + z * c)
        else:
            return (x * c + z * s, y, -x * s + z * c)

    for a, b, d, uv0, uv1, uv2, n, mat in extra_tris:
        part.tris.append((rot_pt(a), rot_pt(b), rot_pt(d), uv0, uv1, uv2, rot_n(n), mat))


def add_cyl_any(part: MeshPart, p0, p1, r0, r1, mat, segs=12, cap0=True, cap1=True, lens_cap0=None, lens_cap1=None):
    """Cylinder/frustum between arbitrary 3D points p0 and p1."""
    d = _v_sub(p1, p0)
    length = math.sqrt(_v_dot(d, d))
    if length < 1e-6:
        return
    ax = _v_norm(d)
    ref = (0.0, 1.0, 0.0) if abs(ax[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = _v_norm(_v_cross(ax, ref))
    v = _v_cross(ax, u)
    center = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.5)
    ring0, ring1 = [], []
    for i in range(segs):
        ang = 2.0 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        dir_r = (u[0] * ca + v[0] * sa, u[1] * ca + v[1] * sa, u[2] * ca + v[2] * sa)
        ring0.append((p0[0] + dir_r[0] * r0, p0[1] + dir_r[1] * r0, p0[2] + dir_r[2] * r0))
        ring1.append((p1[0] + dir_r[0] * r1, p1[1] + dir_r[1] * r1, p1[2] + dir_r[2] * r1))
    for i in range(segs):
        j = (i + 1) % segs
        part._add_tri_checked(ring0[i], ring0[j], ring1[j], mat, center)
        part._add_tri_checked(ring0[i], ring1[j], ring1[i], mat, center)
    if cap0:
        m = lens_cap0 or mat
        for i in range(1, segs - 1):
            part._add_tri_checked(ring0[0], ring0[i], ring0[i + 1], m, center)
    if cap1:
        m = lens_cap1 or mat
        for i in range(1, segs - 1):
            part._add_tri_checked(ring1[0], ring1[i], ring1[i + 1], m, center)


def add_rail_clamp(part: MeshPart, z0: float, z1: float, up: bool = True, width: float = 1.06,
                   height: float = 0.42, mat: str = "gunmetal", teeth: int = 3):
    """Crisp Picatinny rail clamp with side cross-bolts and undercut jaws."""
    if up:
        y0, y1 = 0.0, height
        part.add_beveled_box_z(-width, y0, z0, width, y1, z1, 0.08, mat)
        # Left locking bar
        part.add_box(-width - 0.14, y0 + 0.04, z0 + 0.16, -width + 0.02, y1 - 0.04, z1 - 0.16, "phosphate")
        # Cross-bolts / hex nuts
        for i in range(teeth):
            zt = z0 + (z1 - z0) * (i + 0.5) / max(teeth, 1)
            part.add_oct_cyl_x_approx if False else part.add_box(-width - 0.24, y0 + 0.08, zt - 0.16, -width - 0.10, y1 - 0.08, zt + 0.16, "steel")
            part.add_box(width - 0.02, y0 + 0.08, zt - 0.16, width + 0.14, y1 - 0.08, zt + 0.16, "steel")
        # Inner lug teeth
        for i in range(teeth):
            zt = z0 + (z1 - z0) * (i + 0.5) / max(teeth, 1)
            part.add_box(-0.75, -0.02, zt - 0.14, 0.75, 0.10, zt + 0.14, "cavity")
    else:
        y0, y1 = -height, 0.0
        part.add_beveled_box_z(-width, y0, z0, width, y1, z1, 0.08, mat)
        part.add_box(-width - 0.14, y0 + 0.04, z0 + 0.16, -width + 0.02, y1 - 0.04, z1 - 0.16, "phosphate")
        for i in range(teeth):
            zt = z0 + (z1 - z0) * (i + 0.5) / max(teeth, 1)
            part.add_box(-width - 0.24, y0 + 0.08, zt - 0.16, -width - 0.10, y1 - 0.08, zt + 0.16, "steel")
            part.add_box(width - 0.02, y0 + 0.08, zt - 0.16, width + 0.14, y1 - 0.08, zt + 0.16, "steel")


def add_knurled_ring_z(part: MeshPart, cx, cy, z0, z1, r, mat="rubber", ribs=12, rib_h=0.06):
    """Knurled adjustment ring/collar along Z axis."""
    part.add_oct_cyl_z(cx, cy, z0, z1, r, r, mat, segs=max(12, ribs))
    for i in range(ribs):
        ang = 2.0 * math.pi * i / ribs
        rx = cx + math.cos(ang) * (r + rib_h * 0.45)
        ry = cy + math.sin(ang) * (r + rib_h * 0.45)
        add_cyl_any(part, (rx, ry, z0 + 0.04), (rx, ry, z1 - 0.04), rib_h * 0.55, rib_h * 0.55, mat, segs=6)


def add_turret_y(part: MeshPart, cx, cz, y0, y1, r, mat="gunmetal", cap_mat="steel", knurls=10):
    part.add_oct_cyl_y(cx, cz, y0, y1, r, r, mat, segs=12)
    part.add_oct_cyl_y(cx, cz, y1 - 0.06, y1 + 0.08, r * 0.94, r * 0.88, cap_mat, segs=12)
    part.add_oct_cyl_y(cx, cz, y0, y0 + 0.14, r * 1.12, r * 1.06, "phosphate", segs=12)
    for i in range(knurls):
        ang = 2.0 * math.pi * i / knurls
        px = cx + math.cos(ang) * (r + 0.03)
        pz = cz + math.sin(ang) * (r + 0.03)
        add_cyl_any(part, (px, y0 + 0.16, pz), (px, y1 - 0.08, pz), 0.045, 0.045, "phosphate", segs=6)


def add_turret_x(part: MeshPart, cy, cz, x0, x1, r, mat="gunmetal", cap_mat="steel", knurls=10):
    add_cyl_any(part, (x0, cy, cz), (x1, cy, cz), r, r, mat, segs=12)
    add_cyl_any(part, (x1 - 0.06, cy, cz), (x1 + 0.08, cy, cz), r * 0.94, r * 0.88, cap_mat, segs=12)
    add_cyl_any(part, (x0, cy, cz), (x0 + 0.14, cy, cz), r * 1.12, r * 1.06, "phosphate", segs=12)
    for i in range(knurls):
        ang = 2.0 * math.pi * i / knurls
        py = cy + math.cos(ang) * (r + 0.03)
        pz = cz + math.sin(ang) * (r + 0.03)
        add_cyl_any(part, (x0 + 0.16, py, pz), (x1 - 0.08, py, pz), 0.045, 0.045, "phosphate", segs=6)


def add_scope_ring(part: MeshPart, cy, z0, z1, r_inner, mat="gunmetal"):
    """Twin-bolt tactical scope mount ring resting on cantilever rail."""
    r_out = r_inner + 0.24
    part.add_oct_cyl_z(0.0, cy, z0, z1, r_out, r_out, mat, segs=14)
    # Split clamp ears left/right
    part.add_box(-r_out - 0.18, cy - 0.18, z0 + 0.06, r_out + 0.18, cy + 0.18, z1 - 0.06, mat)
    # Steel ring cap screws
    for sx in (-1, 1):
        for sz in (z0 + 0.22, z1 - 0.22):
            part.add_oct_cyl_y(sx * (r_out + 0.06), sz, cy + 0.12, cy + 0.26, 0.08, 0.08, "steel", segs=8)


# ─────────────────────────────────────────────────────────────────────────────
# 1. OPTICS & SCOPES (+7)
# ─────────────────────────────────────────────────────────────────────────────

def build_lpvo_1_6() -> tuple[MeshPart, dict]:
    p = MeshPart("lpvo_1_6")
    cy = 2.15
    # Cantilever mount base
    add_rail_clamp(p, -2.5, 2.7, up=True, width=1.08, height=0.40, mat="gunmetal", teeth=3)
    # Cantilever riser arms angled forward
    p.add_beveled_box_z(-0.78, 0.36, -2.4, 0.78, 1.35, -1.35, 0.08, "gunmetal")
    p.add_beveled_box_z(-0.78, 0.36, 1.25, 0.78, 1.35, 2.35, 0.08, "gunmetal")
    p.add_box(-0.72, 0.42, -1.5, 0.72, 0.92, 1.4, "gunmetal")
    # Scope rings
    add_scope_ring(p, cy, -2.55, -1.45, 0.80, "gunmetal")
    add_scope_ring(p, cy, 1.15, 2.25, 0.80, "gunmetal")
    # Main 30mm FDE tube
    p.add_oct_cyl_z(0.0, cy, -4.6, 3.8, 0.78, 0.78, "polymer_fde", segs=16)
    # Objective bell (tapered + hood)
    p.add_oct_cyl_z(0.0, cy, -5.8, -4.6, 1.02, 0.78, "polymer_fde", segs=16)
    p.add_oct_cyl_z(0.0, cy, -7.2, -5.8, 1.05, 1.02, "polymer_fde", segs=16)
    p.add_oct_cyl_z(0.0, cy, -7.35, -7.0, 1.10, 1.08, "phosphate", segs=16)
    # Front glass lens (gleaming past rim)
    p.add_oct_cyl_z(0.0, cy, -7.38, -7.12, 0.90, 0.90, "cavity", segs=16, lens_cap0="optic_front")
    # Ocular bell + magnification ring + throw lever
    p.add_oct_cyl_z(0.0, cy, 3.8, 4.6, 0.78, 1.02, "polymer_fde", segs=16)
    add_knurled_ring_z(p, 0.0, cy, 4.5, 5.25, 1.06, "rubber", ribs=14, rib_h=0.06)
    # Prominent throw lever sticking up-left
    add_cyl_any(p, (-0.82, cy + 0.65, 4.88), (-1.42, cy + 1.28, 4.88), 0.11, 0.08, "polymer_fde", segs=8)
    add_cyl_any(p, (-1.42, cy + 1.28, 4.88), (-1.42, cy + 1.28, 4.62), 0.10, 0.10, "steel", segs=8)
    # Eyepiece housing + rear lens
    p.add_oct_cyl_z(0.0, cy, 5.25, 6.75, 1.06, 1.02, "polymer_fde", segs=16)
    p.add_oct_cyl_z(0.0, cy, 6.65, 6.90, 1.08, 1.04, "rubber", segs=16)
    p.add_oct_cyl_z(0.0, cy, 6.72, 6.92, 0.88, 0.88, "cavity", segs=16, lens_cap1="optic_rear")
    # Center saddle block + capped turrets
    p.add_beveled_box_z(-0.88, cy - 0.86, -0.58, 0.88, cy + 0.86, 0.58, 0.14, "polymer_fde")
    add_turret_y(p, 0.0, 0.0, cy + 0.82, cy + 1.48, 0.52, "phosphate", "amber", knurls=10)
    add_turret_x(p, cy, 0.0, 0.82, 1.48, 0.50, "phosphate", "steel", knurls=10)
    add_turret_x(p, cy, 0.0, -0.82, -1.32, 0.44, "phosphate", "brass", knurls=10)
    meta = {
        "name": "ClearLine 1-6x LPVO",
        "category": "OPTIC",
        "caliber": "1-6x VARIABLE",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -2.5, "to": 2.7},
        "stats": {"weight": 0.52, "ergonomics": -3, "accuracy": -0.08},
        "sight": {"at": [0.0, cy, 6.85], "zoom": 6},
    }
    return p, meta


def build_acog_4x() -> tuple[MeshPart, dict]:
    p = MeshPart("acog_4x")
    cy = 2.02
    add_rail_clamp(p, -2.0, 2.0, up=True, width=1.08, height=0.42, mat="gunmetal", teeth=2)
    # Angled ACOG mounting pedestal
    p.add_beveled_box_z(-0.80, 0.38, -1.75, 0.80, 1.15, 1.75, 0.12, "gunmetal")
    # Classic stepped combat prism body
    p.add_oct_cyl_z(0.0, cy, -1.9, 1.8, 1.04, 1.00, "phosphate", segs=12)
    # Forward tapered objective hood
    p.add_oct_cyl_z(0.0, cy, -4.4, -1.9, 1.24, 1.04, "phosphate", segs=14)
    p.add_oct_cyl_z(0.0, cy, -4.75, -4.3, 1.28, 1.24, "gunmetal", segs=14)
    p.add_oct_cyl_z(0.0, cy, -4.78, -4.42, 1.08, 1.08, "cavity", segs=14, lens_cap0="optic_front")
    # Rear ocular tapered eyepiece + rubber collar
    p.add_oct_cyl_z(0.0, cy, 1.8, 3.6, 1.00, 0.92, "phosphate", segs=14)
    p.add_oct_cyl_z(0.0, cy, 3.55, 3.95, 0.98, 0.96, "rubber", segs=14)
    p.add_oct_cyl_z(0.0, cy, 3.72, 3.98, 0.78, 0.78, "cavity", segs=14, lens_cap1="optic_rear")
    # Signature top fiber-optic collector spine & glowing amber tube
    p.add_beveled_box_z(-0.34, cy + 0.92, -3.5, 0.34, cy + 1.24, 0.8, 0.08, "gunmetal")
    p.add_oct_cyl_z(0.0, cy + 1.20, -3.25, 0.55, 0.13, 0.13, "amber", segs=10)
    # Steel protective bridge caps over fiber tube
    for zt in (-3.25, -2.0, -0.75, 0.50):
        p.add_box(-0.36, cy + 1.10, zt - 0.12, 0.36, cy + 1.38, zt + 0.12, "phosphate")
    # Turret bosses (lanyard-tethered style)
    add_turret_y(p, 0.0, 1.1, cy + 0.90, cy + 1.42, 0.42, "gunmetal", "steel", knurls=8)
    add_turret_x(p, cy, 0.0, 0.96, 1.48, 0.42, "gunmetal", "steel", knurls=8)
    # Side reinforcement ribs
    for sx in (-1, 1):
        p.add_box(sx * 1.00, cy - 0.65, -1.6, sx * 1.14, cy - 0.35, 1.5, "gunmetal")
    meta = {
        "name": "ClearLine 4x Prism",
        "category": "OPTIC",
        "caliber": "4x FIXED PRISM",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -2.0, "to": 2.0},
        "stats": {"weight": 0.36, "ergonomics": -2, "accuracy": -0.04},
        "sight": {"at": [0.0, cy, 3.88], "zoom": 4},
    }
    return p, meta


def build_acog_4x_dot() -> tuple[MeshPart, dict]:
    p, meta = build_acog_4x()
    p.name = "acog_4x_dot"
    cy = 2.02
    # Piggyback micro-dot mount plate on rear top of prism
    p.add_beveled_box_z(-0.74, cy + 0.94, 1.05, 0.74, cy + 1.24, 2.75, 0.06, "gunmetal")
    # Micro-dot body base
    p.add_beveled_box_z(-0.68, cy + 1.22, 1.15, 0.68, cy + 1.52, 2.65, 0.06, "phosphate")
    # Open curved hood pillars & top bar
    p.add_box(-0.66, cy + 1.50, 1.38, -0.50, cy + 2.28, 1.72, "phosphate")
    p.add_box(0.50, cy + 1.50, 1.38, 0.66, cy + 2.28, 1.72, "phosphate")
    p.add_beveled_box_z(-0.66, cy + 2.20, 1.36, 0.66, cy + 2.40, 1.74, 0.06, "phosphate")
    # Tinted window & glowing red emitter dot
    p.add_quad_lens_z(-0.50, cy + 1.52, 0.50, cy + 2.20, 1.56, 1.0, "optic_rear")
    p.add_box(-0.10, cy + 1.50, 2.38, 0.10, cy + 1.62, 2.58, "laser_lens")
    meta.update({
        "name": "ClearLine 4x + Piggyback Dot",
        "caliber": "4x / 1x COMBO",
        "stats": {"weight": 0.42, "ergonomics": -1, "accuracy": -0.05},
    })
    return p, meta


def build_sniper_scope_25x() -> tuple[MeshPart, dict]:
    p = MeshPart("sniper_scope_25x")
    cy = 2.45
    # Heavy monolithic twin-ring base
    add_rail_clamp(p, -3.4, 3.2, up=True, width=1.18, height=0.46, mat="gunmetal", teeth=4)
    p.add_beveled_box_z(-0.88, 0.42, -3.2, 0.88, 1.08, 3.0, 0.08, "gunmetal")
    # Twin thick tactical rings
    add_scope_ring(p, cy, -3.05, -1.75, 0.88, "gunmetal")
    add_scope_ring(p, cy, 1.45, 2.75, 0.88, "gunmetal")
    # Heavy 34mm tube
    p.add_oct_cyl_z(0.0, cy, -5.2, 4.4, 0.86, 0.86, "gunmetal", segs=16)
    # Huge 56mm objective bell + extended sunshade
    p.add_oct_cyl_z(0.0, cy, -6.9, -5.2, 1.42, 0.86, "gunmetal", segs=16)
    p.add_oct_cyl_z(0.0, cy, -10.2, -6.9, 1.48, 1.42, "phosphate", segs=16)
    p.add_oct_cyl_z(0.0, cy, -10.45, -10.05, 1.54, 1.50, "gunmetal", segs=16)
    p.add_oct_cyl_z(0.0, cy, -10.48, -9.98, 1.30, 1.30, "cavity", segs=16, lens_cap0="optic_front")
    # Ocular bell + magnification knurl + eyepiece
    p.add_oct_cyl_z(0.0, cy, 4.4, 5.2, 0.86, 1.15, "gunmetal", segs=16)
    add_knurled_ring_z(p, 0.0, cy, 5.15, 6.05, 1.20, "rubber", ribs=16, rib_h=0.07)
    p.add_oct_cyl_z(0.0, cy, 6.05, 7.65, 1.16, 1.12, "phosphate", segs=16)
    p.add_oct_cyl_z(0.0, cy, 7.55, 7.85, 1.18, 1.14, "rubber", segs=16)
    p.add_oct_cyl_z(0.0, cy, 7.64, 7.88, 0.96, 0.96, "cavity", segs=16, lens_cap1="optic_rear")
    # Heavy saddle + tall exposed target turrets + side parallax
    p.add_beveled_box_z(-1.02, cy - 1.00, -0.82, 1.02, cy + 1.00, 0.82, 0.16, "gunmetal")
    add_turret_y(p, 0.0, 0.0, cy + 0.96, cy + 2.02, 0.68, "phosphate", "steel", knurls=14)
    add_turret_x(p, cy, 0.0, 0.96, 1.90, 0.60, "phosphate", "steel", knurls=12)
    add_turret_x(p, cy, 0.0, -0.96, -1.78, 0.62, "phosphate", "amber", knurls=12)
    # Bubble level ring near rear turret
    p.add_box(-0.92, cy + 0.92, 0.95, 0.92, cy + 1.12, 1.35, "steel")
    p.add_box(-0.28, cy + 1.06, 1.02, 0.28, cy + 1.18, 1.28, "amber")
    meta = {
        "name": "ClearLine 10-25x Sniper Scope",
        "category": "OPTIC",
        "caliber": "10-25x LONG RANGE",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -3.4, "to": 3.2},
        "stats": {"weight": 0.92, "ergonomics": -9, "accuracy": -0.18},
        "sight": {"at": [0.0, cy, 7.80], "zoom": 12},
    }
    return p, meta


def build_enclosed_dot() -> tuple[MeshPart, dict]:
    p = MeshPart("enclosed_dot")
    cy = 1.92
    # Picatinny clamp + sleek skeletonized mid-riser
    add_rail_clamp(p, -1.15, 1.15, up=True, width=0.96, height=0.38, mat="gunmetal", teeth=2)
    p.add_beveled_box_z(-0.74, 0.36, -0.98, 0.74, 1.16, 0.98, 0.10, "gunmetal")
    # Lightening pocket accent on riser sides
    p.add_box(-0.76, 0.56, -0.45, -0.70, 0.94, 0.45, "cavity")
    p.add_box(0.70, 0.56, -0.45, 0.76, 0.94, 0.45, "cavity")
    # ACRO mailbox enclosed emitter housing (hollowed frame!)
    p.add_closed_frame_z(-0.86, cy - 0.76, 0.86, cy + 0.76, -0.58, cy - 0.48, 0.58, cy + 0.48, -1.25, 1.25, "phosphate")
    # Outer beveled edge trims
    p.add_box(-0.90, cy - 0.62, -1.18, -0.84, cy + 0.62, 1.18, "gunmetal")
    p.add_box(0.84, cy - 0.62, -1.18, 0.90, cy + 0.62, 1.18, "gunmetal")
    p.add_box(-0.72, cy + 0.74, -1.18, 0.72, cy + 0.84, 1.18, "gunmetal")
    # Recessed lenses front & rear
    p.add_quad_lens_z(-0.56, cy - 0.46, 0.56, cy + 0.46, -1.10, -1.0, "optic_front")
    p.add_quad_lens_z(-0.56, cy - 0.46, 0.56, cy + 0.46, 1.10, 1.0, "optic_rear")
    # Side battery cap (right side) & windage/elevation screws
    add_cyl_any(p, (0.86, cy - 0.08, -0.25), (1.10, cy - 0.08, -0.25), 0.36, 0.34, "steel", segs=12)
    add_turret_y(p, 0.0, 0.15, cy + 0.78, cy + 0.96, 0.22, "steel", "steel", knurls=8)
    add_turret_x(p, cy + 0.20, 0.55, 0.86, 1.02, 0.18, "steel", "steel", knurls=8)
    # Brightness buttons on left side
    for zb in (-0.32, 0.16):
        p.add_box(-1.00, cy - 0.18, zb - 0.14, -0.88, cy + 0.18, zb + 0.14, "rubber")
    meta = {
        "name": "ClearLine Enclosed Micro-Dot",
        "category": "OPTIC",
        "caliber": "1x ENCLOSED RED DOT",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -1.15, "to": 1.15},
        "stats": {"weight": 0.11, "ergonomics": 2},
        "sight": {"at": [0.0, cy, 1.18], "zoom": 1.5},
    }
    return p, meta


def build_open_dot() -> tuple[MeshPart, dict]:
    p = MeshPart("open_dot")
    cy = 1.10
    add_rail_clamp(p, -1.05, 1.05, up=True, width=0.90, height=0.34, mat="gunmetal", teeth=1)
    # Slim beveled deck base plate
    p.add_beveled_box_z(-0.84, 0.32, -1.25, 0.84, 0.64, 1.25, 0.08, "gunmetal")
    # Arched SRO/RMR-style window frame
    segs = 10
    rx, ry = 0.78, 0.88
    yc = 0.62
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        x0, y0 = math.cos(a0) * rx, yc + math.sin(a0) * ry
        x1, y1 = math.cos(a1) * rx, yc + math.sin(a1) * ry
        add_cyl_any(p, (x0, y0, -0.68), (x1, y1, -0.68), 0.12, 0.12, "phosphate", segs=8)
        add_cyl_any(p, (x0, y0, -0.34), (x1, y1, -0.34), 0.12, 0.12, "phosphate", segs=8)
    # Connecting shroud hood bars
    p.add_box(-0.82, 0.62, -0.78, -0.66, 0.92, -0.24, "phosphate")
    p.add_box(0.66, 0.62, -0.78, 0.82, 0.92, -0.24, "phosphate")
    # Clear tinted glass lens inside arch
    p.add_quad_lens_z(-0.62, 0.64, 0.62, 1.38, -0.51, 1.0, "optic_rear")
    # Emitter housing rear bump & tiny glowing diode
    p.add_beveled_box_z(-0.24, 0.62, 0.70, 0.24, 0.84, 1.15, 0.06, "phosphate")
    p.add_box(-0.08, 0.68, 0.62, 0.08, 0.80, 0.74, "laser_lens")
    # Top elevation & side windage screw heads
    p.add_oct_cyl_y(0.0, 0.35, 0.60, 0.70, 0.16, 0.16, "steel", segs=8)
    add_cyl_any(p, (0.80, 0.48, 0.35), (0.92, 0.48, 0.35), 0.13, 0.13, "steel", segs=8)
    # Side rubber brightness pads
    p.add_box(-0.92, 0.38, -0.22, -0.82, 0.58, 0.28, "rubber")
    meta = {
        "name": "ClearLine Open Reflex Dot",
        "category": "OPTIC",
        "caliber": "1x OPEN REFLEX",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -1.05, "to": 1.05},
        "stats": {"weight": 0.06, "ergonomics": 4},
        "sight": {"at": [0.0, cy, 0.60], "zoom": 1.3},
    }
    return p, meta


def build_pso_4x() -> tuple[MeshPart, dict]:
    p = MeshPart("pso_4x")
    cy = 2.48
    add_rail_clamp(p, -2.1, 2.1, up=True, width=1.08, height=0.40, mat="od_green", teeth=2)
    # Eastern-style offset swept riser bracket (slightly left-offset look but optical center aligned for gameplay ADS)
    p.add_beveled_box_z(-0.82, 0.36, -1.9, 0.82, 0.92, 1.9, 0.10, "od_green")
    p.add_box(-0.96, 0.86, -1.5, -0.42, 1.85, 1.5, "od_green")
    p.add_box(-0.96, 1.35, -0.9, 0.48, 1.85, 0.9, "od_green")
    # Classic stepped olive/hammer-grey tube
    p.add_oct_cyl_z(0.0, cy, -3.4, 3.2, 0.72, 0.72, "od_green", segs=14)
    p.add_oct_cyl_z(0.0, cy, -6.2, -3.4, 0.96, 0.72, "od_green", segs=14)
    p.add_oct_cyl_z(0.0, cy, -7.8, -6.2, 1.00, 0.96, "gunmetal", segs=14)
    p.add_oct_cyl_z(0.0, cy, -7.84, -7.52, 0.84, 0.84, "cavity", segs=14, lens_cap0="optic_front")
    # Rear ocular + signature ribbed accordion rubber eyecup
    p.add_oct_cyl_z(0.0, cy, 3.2, 4.4, 0.72, 0.92, "od_green", segs=14)
    for k in range(3):
        zr = 4.4 + k * 0.48
        p.add_oct_cyl_z(0.0, cy, zr, zr + 0.28, 0.94, 0.82, "rubber", segs=14)
        p.add_oct_cyl_z(0.0, cy, zr + 0.28, zr + 0.48, 0.82, 0.96, "rubber", segs=14)
    p.add_oct_cyl_z(0.0, cy, 5.84, 6.28, 1.04, 1.12, "rubber", segs=14)
    p.add_oct_cyl_z(0.0, cy, 4.25, 4.38, 0.74, 0.74, "cavity", segs=14, lens_cap1="optic_rear")
    # Large exposed Russian turret drums
    p.add_beveled_box_z(-0.84, cy - 0.82, -0.58, 0.84, cy + 0.82, 0.58, 0.14, "od_green")
    add_turret_y(p, 0.0, 0.0, cy + 0.80, cy + 1.56, 0.56, "gunmetal", "steel", knurls=12)
    add_turret_x(p, cy, 0.0, 0.80, 1.56, 0.56, "gunmetal", "steel", knurls=12)
    # Battery cylinder underneath side bracket
    p.add_oct_cyl_z(-0.82, 1.38, 0.7, 2.35, 0.30, 0.30, "gunmetal", segs=10)
    p.add_oct_cyl_z(-0.82, 1.38, 2.30, 2.48, 0.32, 0.32, "brass", segs=10)
    meta = {
        "name": "ClearLine PSO-4x Offset Scope",
        "category": "OPTIC",
        "caliber": "4x EASTERN OFFSET",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -2.1, "to": 2.1},
        "stats": {"weight": 0.58, "ergonomics": -4, "accuracy": -0.07},
        "sight": {"at": [0.0, cy, 4.4], "zoom": 4},
    }
    return p, meta


# ─────────────────────────────────────────────────────────────────────────────
# 2. RIFLE LASER/LIGHT COMBOS (+2)
# ─────────────────────────────────────────────────────────────────────────────

def _build_peq_variant(part_id: str, name: str, body_mat: str, accent_mat: str) -> tuple[MeshPart, dict]:
    p = MeshPart(part_id)
    add_rail_clamp(p, -1.65, 1.65, up=True, width=1.12, height=0.38, mat="gunmetal", teeth=2)
    # Main low-profile rectangular housing (slightly stepped top)
    p.add_beveled_box_z(-1.58, 0.34, -2.05, 1.58, 1.32, 2.05, 0.14, body_mat)
    # Elevated left-side laser turret pod
    p.add_beveled_box_z(-1.38, 1.24, -1.65, -0.25, 1.62, 0.75, 0.10, body_mat)
    # Right-side illuminator pod
    p.add_beveled_box_z(0.28, 1.24, -1.78, 1.44, 1.56, 0.55, 0.10, body_mat)
    # Front emitter bezels
    p.add_oct_cyl_z(-0.82, 0.92, -2.42, -2.00, 0.42, 0.46, accent_mat, segs=12, lens_cap0="laser_lens")
    p.add_oct_cyl_z(0.84, 0.92, -2.42, -2.00, 0.44, 0.48, accent_mat, segs=12, lens_cap0="light_lens")
    # Center IR port
    p.add_oct_cyl_z(0.0, 0.84, -2.26, -2.00, 0.22, 0.24, "cavity", segs=10)
    # Flipped rubber lens covers tucked at side
    p.add_oct_cyl_z(-1.72, 0.92, -1.95, -1.65, 0.36, 0.36, "rubber", segs=10)
    p.add_oct_cyl_z(1.72, 0.92, -1.95, -1.65, 0.38, 0.38, "rubber", segs=10)
    # Rear activation mode selector dial + plug jack
    p.add_oct_cyl_y(0.0, 1.42, 1.28, 1.62, 0.38, 0.36, "steel", segs=12)
    p.add_box(-0.08, 1.58, 1.10, 0.08, 1.68, 1.56, accent_mat)
    # Fire button on top front
    p.add_oct_cyl_y(0.0, -0.95, 1.28, 1.48, 0.28, 0.28, "rubber", segs=10)
    # Rear pressure switch port
    p.add_oct_cyl_z(0.82, 0.84, 2.00, 2.28, 0.22, 0.20, "steel", segs=10)
    # Windage / elevation brass screws
    p.add_oct_cyl_y(-0.82, -0.35, 1.58, 1.72, 0.14, 0.14, "brass", segs=8)
    p.add_oct_cyl_y(0.86, -0.35, 1.52, 1.66, 0.14, 0.14, "brass", segs=8)
    meta = {
        "name": name,
        "category": "LASER/LIGHT",
        "caliber": "VIS + IR COMBO",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -1.65, "to": 1.65},
        "stats": {"weight": 0.21, "ergonomics": -1},
        "beam": {"at": [-0.82, 0.92, -2.42], "color": "#ff2a1a"},
        "tags": ["laser", "light"],
    }
    return p, meta


def build_peq_combo():
    return _build_peq_variant("peq_combo", "Beacon PEQ Laser/Light (FDE)", "polymer_fde", "phosphate")


def build_peq_combo_black():
    return _build_peq_variant("peq_combo_black", "Beacon PEQ Laser/Light (Black)", "gunmetal", "steel")


# ─────────────────────────────────────────────────────────────────────────────
# 3. MUZZLE DEVICES (+5)
# ─────────────────────────────────────────────────────────────────────────────

def build_suppressor_k() -> tuple[MeshPart, dict]:
    p = MeshPart("suppressor_k")
    # Tapered QD mount collar with hex flats
    p.add_oct_cyl_z(0.0, 0.0, -1.25, 0.0, 0.94, 0.82, "phosphate", segs=14)
    p.add_oct_cyl_z(0.0, 0.0, -0.65, -0.15, 0.98, 0.98, "gunmetal", segs=6)
    # Compact main K-can tube (14-sided smooth)
    p.add_oct_cyl_z(0.0, 0.0, -5.85, -1.25, 0.92, 0.92, "gunmetal", segs=14)
    # Subtle welded baffle rings
    for zw in (-2.4, -3.55, -4.7):
        p.add_oct_cyl_z(0.0, 0.0, zw - 0.14, zw + 0.14, 0.96, 0.96, "phosphate", segs=14)
    # Front flash-reducing end cap
    p.add_oct_cyl_z(0.0, 0.0, -6.25, -5.80, 0.86, 0.94, "phosphate", segs=14)
    p.add_oct_cyl_z(0.0, 0.0, -6.30, -6.18, 0.44, 0.44, "cavity", segs=12)
    meta = {
        "name": "HushTech Short K-Suppressor",
        "category": "MUZZLE",
        "caliber": "5.56 / 7.62 K-CAN",
        "slots": ["muzzle"],
        "stats": {"weight": 0.30, "ergonomics": -4, "recoil": -7, "velocity": 5, "noise": -42},
        "tags": ["suppressor"],
    }
    return p, meta


def build_suppressor_heavy() -> tuple[MeshPart, dict]:
    p = MeshPart("suppressor_heavy")
    # Heavy QD ratchet base collar
    p.add_oct_cyl_z(0.0, 0.0, -1.65, 0.0, 1.24, 1.05, "phosphate", segs=16)
    add_knurled_ring_z(p, 0.0, 0.0, -1.25, -0.45, 1.26, "gunmetal", ribs=12, rib_h=0.07)
    # Long thick 16-sided .338/.50 body
    p.add_oct_cyl_z(0.0, 0.0, -10.8, -1.65, 1.22, 1.22, "gunmetal", segs=16)
    # Fluted heat-dissipation ribs running longitudinally
    for i in range(8):
        ang = 2.0 * math.pi * i / 8
        rx = math.cos(ang) * 1.22
        ry = math.sin(ang) * 1.22
        add_cyl_any(p, (rx, ry, -9.8), (rx, ry, -2.5), 0.12, 0.12, "phosphate", segs=6)
    # Circumferential baffle reinforcement bands
    for zb in (-3.6, -6.1, -8.6):
        p.add_oct_cyl_z(0.0, 0.0, zb - 0.20, zb + 0.20, 1.28, 1.28, "phosphate", segs=16)
    # Heavy muzzle cap + dark deep bore
    p.add_oct_cyl_z(0.0, 0.0, -11.4, -10.75, 1.12, 1.24, "phosphate", segs=16)
    p.add_oct_cyl_z(0.0, 0.0, -11.48, -11.30, 0.56, 0.56, "cavity", segs=14)
    meta = {
        "name": "HushTech Heavy .338/.50 Can",
        "category": "MUZZLE",
        "caliber": ".338 / .50 HEAVY",
        "slots": ["muzzle"],
        "stats": {"weight": 0.78, "ergonomics": -12, "recoil": -16, "velocity": 14, "noise": -62},
        "tags": ["suppressor"],
    }
    return p, meta


def build_muzzle_brake_tank() -> tuple[MeshPart, dict]:
    p = MeshPart("muzzle_brake_tank")
    # Heavy crush washer & hex lock nut
    p.add_oct_cyl_z(0.0, 0.0, -0.75, 0.0, 0.86, 0.76, "steel", segs=6)
    # Aggressive boxy multi-port brake spine
    p.add_beveled_box_z(-0.56, -0.82, -3.95, 0.56, 0.82, -0.72, 0.14, "gunmetal")
    # Side chevron baffle plates (3 chambers)
    for zb in (-1.35, -2.35, -3.35):
        p.add_beveled_box_z(-1.18, -0.76, zb - 0.24, 1.18, 0.76, zb + 0.24, 0.10, "phosphate")
        # Dark recessed vent slots between baffles
        p.add_box(-0.96, -0.44, zb + 0.22, 0.96, 0.44, zb + 0.56, "cavity")
    # Top compensation ports
    for zp in (-1.75, -2.75):
        p.add_box(-0.26, 0.74, zp - 0.18, 0.26, 0.86, zp + 0.18, "cavity")
    # Recessed muzzle bore
    p.add_oct_cyl_z(0.0, 0.0, -4.02, -3.88, 0.46, 0.46, "cavity", segs=12)
    meta = {
        "name": "Ironwork Tank Muzzle Brake",
        "category": "MUZZLE",
        "caliber": "MULTI-PORT BRAKE",
        "slots": ["muzzle"],
        "stats": {"weight": 0.26, "ergonomics": -3, "recoil": -22, "noise": 24},
    }
    return p, meta


def build_flash_hider_prong() -> tuple[MeshPart, dict]:
    p = MeshPart("flash_hider_prong")
    # Threaded collar with wrench flats
    p.add_oct_cyl_z(0.0, 0.0, -1.05, 0.0, 0.68, 0.64, "phosphate", segs=12)
    p.add_oct_cyl_z(0.0, 0.0, -0.65, -0.22, 0.74, 0.74, "gunmetal", segs=6)
    p.add_oct_cyl_z(0.0, 0.0, -1.12, -0.98, 0.42, 0.42, "cavity", segs=10)
    # 3 sleek open tapered prongs spaced 120° apart
    for i in range(3):
        ang = math.radians(90 + i * 120)
        cx = math.cos(ang) * 0.56
        cy = math.sin(ang) * 0.56
        add_cyl_any(p, (cx, cy, -1.00), (cx * 0.96, cy * 0.96, -3.15), 0.16, 0.10, "gunmetal", segs=8)
        # Beveled inner tip highlight
        add_cyl_any(p, (cx * 0.96, cy * 0.96, -3.15), (cx * 0.92, cy * 0.92, -3.32), 0.10, 0.05, "steel", segs=8)
    meta = {
        "name": "Ironwork 3-Prong Flash Hider",
        "category": "MUZZLE",
        "caliber": "3-PRONG OPEN",
        "slots": ["muzzle"],
        "stats": {"weight": 0.11, "ergonomics": 0, "recoil": -5, "noise": -4},
    }
    return p, meta


def build_flash_hider_a2() -> tuple[MeshPart, dict]:
    p = MeshPart("flash_hider_a2")
    # Classic crush washer + wrench flats
    p.add_oct_cyl_z(0.0, 0.0, -0.80, 0.0, 0.66, 0.62, "phosphate", segs=12)
    p.add_oct_cyl_z(0.0, 0.0, -0.58, -0.18, 0.72, 0.72, "gunmetal", segs=6)
    # Cylindrical cage body
    p.add_oct_cyl_z(0.0, 0.0, -2.55, -0.80, 0.68, 0.68, "phosphate", segs=12)
    # 5 dark recessed birdcage slots around upper half
    for i in range(5):
        ang = math.radians(-10 + i * 50)
        sx = math.cos(ang) * 0.62
        sy = math.sin(ang) * 0.62
        add_cyl_any(p, (sx, sy, -2.28), (sx, sy, -1.08), 0.12, 0.12, "cavity", segs=6)
    # Crown ring + recessed bore
    p.add_oct_cyl_z(0.0, 0.0, -2.72, -2.50, 0.66, 0.68, "gunmetal", segs=12)
    p.add_oct_cyl_z(0.0, 0.0, -2.76, -2.62, 0.40, 0.40, "cavity", segs=12)
    meta = {
        "name": "Ironwork A2 Birdcage",
        "category": "MUZZLE",
        "caliber": "BIRDCAGE FLASH HIDER",
        "slots": ["muzzle"],
        "stats": {"weight": 0.09, "ergonomics": 0, "recoil": -4, "noise": -2},
    }
    return p, meta


# ─────────────────────────────────────────────────────────────────────────────
# 4. FOREGRIPS & HANDSTOPS (+3)
# ─────────────────────────────────────────────────────────────────────────────

def build_vfg_skeleton() -> tuple[MeshPart, dict]:
    p = MeshPart("vfg_skeleton")
    add_rail_clamp(p, -1.15, 1.15, up=False, width=0.98, height=0.44, mat="gunmetal", teeth=2)
    # Top neck & bottom cap
    p.add_beveled_box_z(-0.72, -0.88, -0.88, 0.72, -0.40, 0.88, 0.10, "gunmetal")
    p.add_beveled_box_z(-0.70, -4.85, -0.82, 0.70, -4.35, 0.82, 0.12, "gunmetal")
    # Front and rear sculpted vertical pillars (creating hollow skeletonized core!)
    p.add_beveled_box_z(-0.56, -4.40, -0.80, 0.56, -0.84, -0.42, 0.08, "phosphate")
    p.add_beveled_box_z(-0.56, -4.40, 0.42, 0.56, -0.84, 0.80, 0.08, "phosphate")
    # Diagonal truss struts crisscrossing through center cutout
    add_cyl_any(p, (0.0, -1.05, -0.48), (0.0, -2.55, 0.48), 0.16, 0.16, "gunmetal", segs=8)
    add_cyl_any(p, (0.0, -2.55, -0.48), (0.0, -1.05, 0.48), 0.16, 0.16, "steel", segs=8)
    add_cyl_any(p, (0.0, -2.65, -0.48), (0.0, -4.20, 0.48), 0.16, 0.16, "gunmetal", segs=8)
    add_cyl_any(p, (0.0, -4.20, -0.48), (0.0, -2.65, 0.48), 0.16, 0.16, "steel", segs=8)
    # Front serrated finger ribs
    for yr in (-1.45, -2.15, -2.85, -3.55):
        p.add_box(-0.62, yr - 0.10, -0.86, 0.62, yr + 0.10, -0.76, "steel")
    meta = {
        "name": "MagCore Skeletonized VFG",
        "category": "FOREGRIP",
        "caliber": "CNC ALUMINUM VFG",
        "slots": ["rail_under"],
        "clamp": {"faces": "down", "from": -1.15, "to": 1.15},
        "stats": {"weight": 0.07, "ergonomics": 7, "recoil": -5},
    }
    return p, meta


def build_grip_rk_canted() -> tuple[MeshPart, dict]:
    p = MeshPart("grip_rk_canted")
    add_rail_clamp(p, -1.1, 1.1, up=False, width=0.98, height=0.44, mat="phosphate", teeth=2)
    # Canted mounting collar
    p.add_beveled_box_z(-0.74, -0.88, -0.82, 0.74, -0.40, 0.82, 0.10, "gunmetal")
    # Build upright stubby ribbed RK body, then cant it 18° forward
    body = MeshPart("body_tmp")
    body.add_oct_cyl_y(0.0, 0.0, -3.25, -0.60, 0.68, 0.74, "gunmetal", segs=12)
    for yr in (-1.05, -1.55, -2.05, -2.55):
        body.add_oct_cyl_y(0.0, 0.0, yr - 0.10, yr + 0.10, 0.78, 0.78, "phosphate", segs=12)
    # Flared rubber storage plug at bottom
    body.add_oct_cyl_y(0.0, 0.0, -3.52, -3.18, 0.76, 0.68, "rubber", segs=12)
    add_rot_tris(p, body.tris, axis="x", deg=-18.0, pivot=(0.0, -0.65, 0.0))
    meta = {
        "name": "MagCore RK Canted Stubby",
        "category": "FOREGRIP",
        "caliber": "CANTED STUBBY GRIP",
        "slots": ["rail_under"],
        "clamp": {"faces": "down", "from": -1.1, "to": 1.1},
        "stats": {"weight": 0.10, "ergonomics": 6, "recoil": -7},
    }
    return p, meta


def build_barricade_stop() -> tuple[MeshPart, dict]:
    p = MeshPart("barricade_stop")
    add_rail_clamp(p, -1.2, 1.2, up=False, width=0.92, height=0.38, mat="gunmetal", teeth=2)
    # Sleek curved barricade hook swept profile
    pts_zy = [
        (-1.10, -0.34), (1.10, -0.34),
        (1.05, -0.68), (0.35, -1.15),
        (-0.25, -1.78), (-0.75, -2.18),
        (-1.05, -2.18), (-1.08, -1.55),
        (-1.10, -0.82),
    ]
    p.add_prism_x(pts_zy, -0.64, 0.64, "phosphate", uv_scale=0.14)
    # Aggressive steel front barricade teeth
    for yt in (-0.82, -1.22, -1.62, -1.98):
        p.add_box(-0.62, yt - 0.08, -1.22, 0.62, yt + 0.08, -1.04, "steel")
    # Recessed side lightening pockets
    p.add_box(-0.66, -1.18, -0.45, -0.58, -0.58, 0.45, "cavity")
    p.add_box(0.58, -1.18, -0.45, 0.66, -0.58, 0.45, "cavity")
    meta = {
        "name": "MagCore Barricade Stop",
        "category": "HANDSTOP",
        "caliber": "LOW-PROFILE STOP",
        "slots": ["rail_under"],
        "clamp": {"faces": "down", "from": -1.2, "to": 1.2},
        "stats": {"weight": 0.05, "ergonomics": 5, "recoil": -3},
    }
    return p, meta


# ─────────────────────────────────────────────────────────────────────────────
# 5. BIPODS (+2)
# ─────────────────────────────────────────────────────────────────────────────

def build_bipod_heavy() -> tuple[MeshPart, dict]:
    p = MeshPart("bipod_heavy")
    add_rail_clamp(p, -1.4, 1.4, up=False, width=1.16, height=0.46, mat="gunmetal", teeth=2)
    # Heavy wide yoke saddle
    p.add_beveled_box_z(-1.72, -1.35, -0.92, 1.72, -0.42, 0.92, 0.14, "phosphate")
    p.add_oct_cyl_z(0.0, -1.05, -1.25, 1.25, 0.48, 0.48, "gunmetal", segs=12)
    # Wide-stance telescoping legs + external return springs + heavy ski feet
    for sx in (-1, 1):
        # Pivot trunnion
        p.add_beveled_box_z(sx * 1.45, -1.48, -0.58, sx * 2.05, -0.55, 0.58, 0.08, "gunmetal")
        # Upper heavy leg tube splayed wide outward
        top = (sx * 1.78, -1.10, 0.0)
        mid = (sx * 3.15, -5.80, -0.15)
        bot = (sx * 4.25, -9.60, -0.30)
        add_cyl_any(p, top, mid, 0.34, 0.30, "gunmetal", segs=10)
        # Telescoping collar + release latch
        add_cyl_any(p, (sx * 2.95, -5.15, -0.12), (sx * 3.30, -6.30, -0.18), 0.40, 0.38, "phosphate", segs=10)
        # Lower chrome/steel extension shaft
        add_cyl_any(p, mid, bot, 0.24, 0.22, "steel", segs=10)
        # External coil spring bands
        sp0 = (sx * 1.15, -1.25, 0.52)
        sp1 = (sx * 2.38, -4.10, 0.32)
        add_cyl_any(p, sp0, sp1, 0.15, 0.15, "steel", segs=8)
        for k in range(5):
            t = 0.15 + k * 0.18
            kx = sp0[0] + (sp1[0] - sp0[0]) * t
            ky = sp0[1] + (sp1[1] - sp0[1]) * t
            kz = sp0[2] + (sp1[2] - sp0[2]) * t
            add_cyl_any(p, (kx, ky + 0.06, kz), (kx, ky - 0.06, kz), 0.20, 0.20, "phosphate", segs=8)
        # Heavy flat ski foot with traction claws
        p.add_beveled_box_z(bot[0] - 0.46, bot[1] - 0.48, bot[2] - 1.15, bot[0] + 0.46, bot[1] + 0.06, bot[2] + 0.85, 0.10, "rubber")
        p.add_box(bot[0] - 0.34, bot[1] - 0.62, bot[2] - 0.95, bot[0] + 0.34, bot[1] - 0.46, bot[2] - 0.65, "steel")
    meta = {
        "name": "Apex Heavy Wide-Stance Bipod",
        "category": "BIPOD",
        "caliber": "HEAVY .50 / LMG",
        "slots": ["rail_under"],
        "clamp": {"faces": "down", "from": -1.4, "to": 1.4},
        "stats": {"weight": 0.62, "ergonomics": -7},
        "tags": ["bipod"],
    }
    return p, meta


def build_grip_pod() -> tuple[MeshPart, dict]:
    p = MeshPart("grip_pod")
    add_rail_clamp(p, -1.25, 1.25, up=False, width=1.02, height=0.44, mat="gunmetal", teeth=2)
    # Thick vertical housing body
    p.add_oct_cyl_y(0.0, 0.0, -5.05, -0.40, 0.88, 0.92, "phosphate", segs=12)
    # Ribbed grip bands
    for yr in (-1.2, -1.9, -2.6, -3.3, -4.0):
        p.add_oct_cyl_y(0.0, 0.0, yr - 0.14, yr + 0.14, 0.96, 0.96, "rubber", segs=12)
    # Steel deploy button on left side
    add_cyl_any(p, (-0.86, -1.45, 0.0), (-1.08, -1.45, 0.0), 0.24, 0.22, "steel", segs=10)
    # Partially deployed stubby twin bipod legs emerging from base collar
    p.add_oct_cyl_y(0.0, 0.0, -5.25, -4.85, 0.82, 0.88, "gunmetal", segs=12)
    for sx in (-1, 1):
        add_cyl_any(p, (sx * 0.42, -5.10, 0.0), (sx * 1.42, -7.85, -0.15), 0.24, 0.20, "steel", segs=10)
        p.add_oct_cyl_y(sx * 1.42, -0.15, -8.25, -7.75, 0.34, 0.28, "rubber", segs=10)
    meta = {
        "name": "Apex Vertical Grip-Pod",
        "category": "BIPOD",
        "caliber": "VFG + DEPLOYABLE BIPOD",
        "slots": ["rail_under"],
        "clamp": {"faces": "down", "from": -1.25, "to": 1.25},
        "stats": {"weight": 0.28, "ergonomics": 2, "recoil": -4},
        "tags": ["bipod"],
    }
    return p, meta


# ─────────────────────────────────────────────────────────────────────────────
# 6. OFFSET SIGHT (+1)
# ─────────────────────────────────────────────────────────────────────────────

def build_canted_dot() -> tuple[MeshPart, dict]:
    p = MeshPart("canted_dot")
    add_rail_clamp(p, -1.15, 1.15, up=True, width=0.96, height=0.38, mat="gunmetal", teeth=2)
    # Swept 45° canted wing arm extending right & slightly up
    wing_pts = [
        (0.52, 0.32), (1.02, 0.32),
        (2.42, 1.52), (1.96, 1.98),
    ]
    p.add_prism_z(wing_pts, -0.92, 0.92, "gunmetal", uv_scale=0.14)
    # Lightening slot accent
    p.add_box(1.18, 0.72, -0.96, 1.62, 1.12, 0.96, "cavity")
    # Build upright micro-dot, rotate 45° around Z onto wing tip
    dot = MeshPart("dot_tmp")
    dot.add_beveled_box_z(-0.72, 0.0, -1.05, 0.72, 0.32, 1.05, 0.06, "phosphate")
    dot.add_closed_frame_z(-0.70, 0.30, 0.70, 1.32, -0.52, 0.42, 0.52, 1.16, -0.32, 0.22, "phosphate")
    dot.add_quad_lens_z(-0.50, 0.42, 0.50, 1.14, -0.05, 1.0, "optic_rear")
    dot.add_box(-0.10, 0.30, 0.72, 0.10, 0.46, 0.92, "laser_lens")
    dot.add_oct_cyl_y(0.0, 0.52, 0.30, 0.40, 0.14, 0.14, "steel", segs=8)
    add_rot_tris(p, dot.tris, axis="z", deg=-45.0, pivot=(0.0, 0.0, 0.0))
    # Translate rotated dot onto the wing face
    shift = 2.02
    sy = 1.62
    moved = []
    for a, b, d, uv0, uv1, uv2, n, mat in p.tris[-len(dot.tris):]:
        moved.append(((a[0] + shift, a[1] + sy, a[2]), (b[0] + shift, b[1] + sy, b[2]), (d[0] + shift, d[1] + sy, d[2]), uv0, uv1, uv2, n, mat))
    p.tris[-len(dot.tris):] = moved
    meta = {
        "name": "ClearLine 45° Canted Dot",
        "category": "OPTIC",
        "caliber": "45° OFFSET MICRO-DOT",
        "slots": ["rail_top"],
        "clamp": {"faces": "up", "from": -1.15, "to": 1.15},
        "stats": {"weight": 0.08, "ergonomics": 2},
        "sight": {"at": [2.25, 2.05, 0.25], "zoom": 1.25},
    }
    return p, meta


BUILDERS = [
    ("lpvo_1_6", build_lpvo_1_6),
    ("acog_4x", build_acog_4x),
    ("acog_4x_dot", build_acog_4x_dot),
    ("sniper_scope_25x", build_sniper_scope_25x),
    ("enclosed_dot", build_enclosed_dot),
    ("open_dot", build_open_dot),
    ("pso_4x", build_pso_4x),
    ("peq_combo", build_peq_combo),
    ("peq_combo_black", build_peq_combo_black),
    ("suppressor_k", build_suppressor_k),
    ("suppressor_heavy", build_suppressor_heavy),
    ("muzzle_brake_tank", build_muzzle_brake_tank),
    ("flash_hider_prong", build_flash_hider_prong),
    ("flash_hider_a2", build_flash_hider_a2),
    ("vfg_skeleton", build_vfg_skeleton),
    ("grip_rk_canted", build_grip_rk_canted),
    ("barricade_stop", build_barricade_stop),
    ("bipod_heavy", build_bipod_heavy),
    ("grip_pod", build_grip_pod),
    ("canted_dot", build_canted_dot),
]


def part_bounds(part: MeshPart):
    xs = [pt[0] for t in part.tris for pt in t[:3]]
    ys = [pt[1] for t in part.tris for pt in t[:3]]
    zs = [pt[2] for t in part.tris for pt in t[:3]]
    return (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))


def compute_display(part: MeshPart):
    mn, mx = part_bounds(part)
    cx = (mn[0] + mx[0]) * 0.5
    cy = (mn[1] + mx[1]) * 0.5
    cz = (mn[2] + mx[2]) * 0.5
    span = max(mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2], 1.0)
    gui_scale = min(1.8, 12.0 / span)
    return {
        "thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [round(-cx * 0.4, 3), round(2.0 - cy * 0.4, 3), round(-cz * 0.4, 3)], "scale": [0.45, 0.45, 0.45]},
        "firstperson_righthand": {"rotation": [0, -20, 0], "translation": [round(-cx * 0.6, 3), round(3.0 - cy * 0.6, 3), round(-cz * 0.6, 3)], "scale": [0.65, 0.65, 0.65]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, round(0.5 - mn[1] * 0.4, 3), 0], "scale": [0.45, 0.45, 0.45]},
        "fixed": {"rotation": [0, -90, 0], "translation": [round(-cz * 0.8, 3), round(-cy * 0.8, 3), 0], "scale": [round(gui_scale * 1.1, 3)] * 3},
        "gui": {"rotation": [25, -50, 0], "translation": [0, round(-cy * gui_scale * 0.35, 3), 0], "scale": [round(gui_scale, 3)] * 3},
    }


def write_part_json_explicit(part_id: str, part: MeshPart, out_path: pathlib.Path):
    used_mats = sorted({t[7] for t in part.tris})
    textures = {"particle": MAT_TO_TEX.get(used_mats[0], "oa:item/gun_obj/tex_gunmetal")}
    for m in used_mats:
        if m in MAT_TO_TEX:
            tex = MAT_TO_TEX[m]
            textures[tex] = tex
    obj = {
        "loader": "neoforge:obj",
        "model": f"oa:models/item/gun_obj/{part_id}.obj",
        "mtl_override": "oa:models/item/gun_obj/gun_obj.mtl",
        "flip_v": True,
        "automatic_culling": False,
        "shade_quads": True,
        "emissive_ambient": True,
        "textures": textures,
        "display": compute_display(part),
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def write_item_def(part_id: str, part: MeshPart, out_path: pathlib.Path):
    mn, mx = part_bounds(part)
    # Match OA assembled seam format centered around [8, 8, 8]
    sx = round(8.0 - (mn[0] + mx[0]) * 0.5, 2)
    sy = round(8.0 - (mn[1] + mx[1]) * 0.5, 2)
    sz = round(8.0 - (mn[2] + mx[2]) * 0.5, 2)
    obj = {
        "model": {
            "type": "oa:assembled",
            "root": f"oa:{part_id}",
            "parts": {
                f"oa:{part_id}": {
                    "model": f"oa:item/part/{part_id}",
                    "seam": [sx, sy, sz],
                }
            },
            "alone": [
                {"px": 128, "sheet": f"oa:item/gun_obj_icon/{part_id}", "sprites": {f"oa:{part_id}": [128]}, "at": [64, 64]}
            ],
        }
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(obj, separators=(",", ":")) + "\n", encoding="utf-8")
    return [sx, sy, sz]


def write_data_gun_part(part_id: str, part: MeshPart, meta: dict, out_path: pathlib.Path):
    mn, mx = part_bounds(part)
    solid = [[round(mn[0], 3), round(mn[1], 3), round(mn[2], 3), round(mx[0], 3), round(mx[1], 3), round(mx[2], 3)]]
    data = {
        "slots": meta["slots"],
        "sockets": {},
    }
    if "clamp" in meta:
        data["clamp"] = meta["clamp"]
    data["solid"] = solid
    data["stats"] = meta["stats"]
    if "sight" in meta:
        data["sight"] = meta["sight"]
    if "beam" in meta:
        data["beam"] = meta["beam"]
    if "tags" in meta:
        data["tags"] = meta["tags"]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def audit_obj(obj_path: pathlib.Path) -> tuple[int, int, int, int]:
    verts, uvs, norms = [], [], []
    uv_oob = 0
    bad_vn = 0
    degen = 0
    tris = 0
    for line in obj_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            verts.append(tuple(float(x) for x in line.split()[1:4]))
        elif line.startswith("vt "):
            u, v = (float(x) for x in line.split()[1:3])
            uvs.append((u, v))
            if u < 0.004 or u > 0.996 or v < 0.004 or v > 0.996:
                uv_oob += 1
        elif line.startswith("vn "):
            norms.append(tuple(float(x) for x in line.split()[1:4]))
        elif line.startswith("f "):
            toks = line.split()[1:]
            idx = [tuple(int(p) - 1 for p in t.split("/")) for t in toks]
            a, b, c = verts[idx[0][0]], verts[idx[1][0]], verts[idx[2][0]]
            fn = _v_cross(_v_sub(b, a), _v_sub(c, a))
            area2 = math.sqrt(_v_dot(fn, fn))
            tris += 1
            if area2 < 1e-8:
                degen += 1
            else:
                vn = norms[idx[0][2]]
                if _v_dot(fn, vn) < 0:
                    bad_vn += 1
    return tris, uv_oob, bad_vn, degen


def write_viewer_mtl(out_path: pathlib.Path):
    """Write viewer.mtl pointing to relative PNG textures in assets/oa/textures/item/gun_obj/."""
    src_mtl = (GUN_OBJ_DIR / "gun_obj.mtl").read_text(encoding="utf-8")
    tex_dir = "../../../version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
    lines = []
    for line in src_mtl.splitlines():
        if line.startswith("map_Kd oa:item/gun_obj/"):
            fname = line.split("/")[-1] + ".png"
            lines.append(f"map_Kd {tex_dir}/{fname}")
        else:
            lines.append(line)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    parts_work = WORK_DIR / "parts"
    parts_work.mkdir(parents=True, exist_ok=True)
    write_viewer_mtl(parts_work / "viewer.mtl")
    write_viewer_mtl(WORK_DIR / "viewer.mtl")

    index_data = json.loads(GUN_PARTS_INDEX.read_text(encoding="utf-8"))
    existing_ids = set(index_data["parts"])
    lang_data = json.loads(LANG_EN_US.read_text(encoding="utf-8"))

    manifest = []
    total_tris = 0
    total_uv_oob = 0
    total_bad_vn = 0

    for part_id, fn in BUILDERS:
        part, meta = fn()
        obj_out = GUN_OBJ_DIR / f"{part_id}.obj"
        mn, mx = part_bounds(part)
        seam = [round(8.0 - (mn[0] + mx[0]) * 0.5, 2), round(8.0 - (mn[1] + mx[1]) * 0.5, 2), round(8.0 - (mn[2] + mx[2]) * 0.5, 2)]
        tri_count = write_part_obj(part, seam, obj_out)
        write_part_json_explicit(part_id, part, PART_JSON_DIR / f"{part_id}.json")
        write_item_def(part_id, part, ITEMS_JSON_DIR / f"{part_id}.json")
        write_data_gun_part(part_id, part, meta, DATA_PART_DIR / f"{part_id}.json")
        write_viewer_part_obj(part, parts_work / f"{part_id}.obj", mtl_name="viewer.mtl")

        t, uv_oob, bad_vn, degen = audit_obj(obj_out)
        total_tris += t
        total_uv_oob += uv_oob
        total_bad_vn += bad_vn

        fqid = f"oa:{part_id}"
        if fqid not in existing_ids:
            index_data["parts"].append(fqid)
            existing_ids.add(fqid)
        lang_data[f"item.oa.{part_id}"] = meta["name"]

        manifest.append({
            "id": part_id,
            "name": meta["name"],
            "category": meta["category"],
            "caliber": meta["caliber"],
            "tris": t,
            "stats": meta["stats"],
            "slots": meta["slots"],
            "bounds_min": [round(x, 2) for x in mn],
            "bounds_max": [round(x, 2) for x in mx],
        })
        print(f"  {part_id:22s} tris={t:4d} uv_oob={uv_oob} bad_vn={bad_vn} degen={degen}  [{meta['name']}]")

    GUN_PARTS_INDEX.write_text(json.dumps(index_data, indent=2) + "\n", encoding="utf-8")
    LANG_EN_US.write_text(json.dumps(lang_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (WORK_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"\nDONE: {len(BUILDERS)} attachments, {total_tris} total tris, uv_oob={total_uv_oob}, bad_vn={total_bad_vn}")
    if total_uv_oob or total_bad_vn:
        sys.exit(1)


if __name__ == "__main__":
    main()
