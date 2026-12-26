"""Chamfered low-poly rigid gear mesh builder & NeoForge 26.3 OBJ exporter.

Supports squared-off chamfered shells (for helmets, carriers, packs), curved
straps/ribbons, bone-split exports (front/rear/straps, left_arm/right_arm), and
native neoforge:obj model wrapper JSON generation.
"""
from __future__ import annotations

import json
import math
import pathlib


def vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def vadd(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def vscale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def vcross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def vnorm(a):
    l = math.sqrt(vdot(a, a))
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 1.0, 0.0)


def signed_volume(tris) -> float:
    vol = 0.0
    for a, b, c in tris:
        vol += vdot(a, vcross(b, c)) / 6.0
    return vol


def auto_uv(a, b, c, scale=0.14):
    n = vcross(vsub(b, a), vsub(c, a))
    ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
    if ax >= ay and ax >= az:
        return [(p[2] * scale + 0.5, p[1] * scale + 0.5) for p in (a, b, c)]
    elif ay >= ax and ay >= az:
        return [(p[0] * scale + 0.5, p[2] * scale + 0.5) for p in (a, b, c)]
    else:
        return [(p[0] * scale + 0.5, p[1] * scale + 0.5) for p in (a, b, c)]


class GearMesh:
    """Rigid gear mesh in local OA pixel coords (1 unit = 1/16 MC block, -Z forward, +Y up)."""

    def __init__(self, name: str):
        self.name = name
        # list of (bone, mat, a, b, c, uvs)
        self.tris: list[tuple[str, str, tuple, tuple, tuple, list]] = []

    def _add_solid_tris(self, bone: str, mat: str, raw_tris, uv_scale=0.14, custom_uvs=None, check_vol=True):
        if check_vol and signed_volume(raw_tris) < 0:
            raw_tris = [(a, c, b) for (a, b, c) in raw_tris]
            if custom_uvs is not None:
                custom_uvs = [(u[0], u[2], u[1]) for u in custom_uvs]
        for i, (a, b, c) in enumerate(raw_tris):
            uvs = custom_uvs[i] if custom_uvs is not None else auto_uv(a, b, c, uv_scale)
            self.tris.append((bone, mat, a, b, c, uvs))

    def add_oriented_tri(self, bone: str, mat: str, a, b, c, out_dir, uv_scale=0.14, custom_uv=None):
        n = vcross(vsub(b, a), vsub(c, a))
        if vdot(n, out_dir) < 0:
            b, c = c, b
            if custom_uv is not None:
                custom_uv = [custom_uv[0], custom_uv[2], custom_uv[1]]
        uvs = custom_uv if custom_uv is not None else auto_uv(a, b, c, uv_scale)
        self.tris.append((bone, mat, a, b, c, uvs))

    def add_box(self, mat: str, x0, y0, z0, x1, y1, z1, bone: str = "body", uv_scale=0.14):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        pts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        quads = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (3, 7, 6, 2),
            (0, 4, 7, 3),
            (1, 2, 6, 5),
        ]
        raw = []
        for i0, i1, i2, i3 in quads:
            raw.append((pts[i0], pts[i1], pts[i2]))
            raw.append((pts[i0], pts[i2], pts[i3]))
        self._add_solid_tris(bone, mat, raw, uv_scale=uv_scale)

    def add_oct_box(self, mat: str, x0, y0, z0, x1, y1, z1, c=0.22, bone: str = "body", uv_scale=0.14, taper_dir="-z"):
        """Compact front/rear beveled pouch (12 tris with crisp angled bevel edges)."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        s = min(c * 0.45, (x1 - x0) * 0.25, (y1 - y0) * 0.25)
        if taper_dir == "-z":
            p_back = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            p_front = [(x0 + s, y0 + s, z0), (x1 - s, y0 + s, z0), (x1 - s, y1 - s, z0), (x0 + s, y1 - s, z0)]
            self.add_loft(mat, [p_front, p_back], bone=bone, uv_scale=uv_scale)
        else:
            p_back = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
            p_front = [(x0 + s, y0 + s, z1), (x1 - s, y0 + s, z1), (x1 - s, y1 - s, z1), (x0 + s, y1 - s, z1)]
            self.add_loft(mat, [p_back, p_front], bone=bone, uv_scale=uv_scale)

    def add_chamfer_box(self, mat: str, x0, y0, z0, x1, y1, z1, c=0.24, bone: str = "body", uv_scale=0.14):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        hx, hy, hz = (x1 - x0) * 0.5, (y1 - y0) * 0.5, (z1 - z0) * 0.5
        c = min(c, hx * 0.42, hy * 0.42, hz * 0.42)

        def oct_ring(sx, sy, z):
            dx, dy = sx - c, sy - c
            return [
                (cx - dx, cy - sy, z), (cx + dx, cy - sy, z),
                (cx + sx, cy - dy, z), (cx + sx, cy + dy, z),
                (cx + dx, cy + sy, z), (cx - dx, cy + sy, z),
                (cx - sx, cy + dy, z), (cx - sx, cy - dy, z),
            ]

        r0 = oct_ring(hx - c * 0.5, hy - c * 0.5, z0)
        r1 = oct_ring(hx, hy, z0 + c * 0.5)
        r2 = oct_ring(hx, hy, z1 - c * 0.5)
        r3 = oct_ring(hx - c * 0.5, hy - c * 0.5, z1)
        self.add_loft(mat, [r0, r1, r2, r3], bone=bone, uv_scale=uv_scale)

    def add_prism_z(self, mat: str, poly_xy, z0, z1, bone: str = "body", uv_scale=0.14):
        r0 = [(x, y, z0) for (x, y) in poly_xy]
        r1 = [(x, y, z1) for (x, y) in poly_xy]
        self.add_loft(mat, [r0, r1], bone=bone, uv_scale=uv_scale)

    def add_prism_x(self, mat: str, poly_yz, x0, x1, bone: str = "body", uv_scale=0.14):
        r0 = [(x0, y, z) for (y, z) in poly_yz]
        r1 = [(x1, y, z) for (y, z) in poly_yz]
        self.add_loft(mat, [r0, r1], bone=bone, uv_scale=uv_scale)

    def add_prism_y(self, mat: str, poly_xz, y0, y1, bone: str = "body", uv_scale=0.14):
        r0 = [(x, y0, z) for (x, z) in poly_xz]
        r1 = [(x, y1, z) for (x, z) in poly_xz]
        self.add_loft(mat, [r0, r1], bone=bone, uv_scale=uv_scale)

    def add_loft(self, mat: str, rings, bone: str = "body", cap_start=True, cap_end=True, uv_scale=0.14):
        n = len(rings[0])
        raw = []
        for k in range(len(rings) - 1):
            a_ring, b_ring = rings[k], rings[k + 1]
            for i in range(n):
                j = (i + 1) % n
                p0, p1 = a_ring[i], a_ring[j]
                q0, q1 = b_ring[i], b_ring[j]
                raw.append((p0, p1, q1))
                raw.append((p0, q1, q0))
        if cap_start:
            c0 = tuple(sum(p[d] for p in rings[0]) / n for d in range(3))
            for i in range(n):
                j = (i + 1) % n
                raw.append((c0, rings[0][j], rings[0][i]))
        if cap_end:
            c1 = tuple(sum(p[d] for p in rings[-1]) / n for d in range(3))
            for i in range(n):
                j = (i + 1) % n
                raw.append((c1, rings[-1][i], rings[-1][j]))
        self._add_solid_tris(bone, mat, raw, uv_scale=uv_scale, check_vol=(cap_start and cap_end))

    def add_cylinder(self, mat: str, p0, p1, r0, r1=None, segs=6, bone: str = "body", uv_scale=0.16, cap0=True, cap1=True, end_mat=None):
        if r1 is None:
            r1 = r0
        axis = vsub(p1, p0)
        d = vnorm(axis)
        up = (0.0, 1.0, 0.0) if abs(d[1]) < 0.9 else (1.0, 0.0, 0.0)
        u = vnorm(vcross(d, up))
        v = vnorm(vcross(d, u))
        ring0, ring1 = [], []
        for i in range(segs):
            ang = (2.0 * math.pi * i) / segs
            radial = vadd(vscale(u, math.cos(ang)), vscale(v, math.sin(ang)))
            ring0.append(vadd(p0, vscale(radial, r0)))
            ring1.append(vadd(p1, vscale(radial, r1)))
        mid = vscale(vadd(p0, p1), 0.5)
        for i in range(segs):
            j = (i + 1) % segs
            for a, b, c in ((ring0[i], ring0[j], ring1[j]), (ring0[i], ring1[j], ring1[i])):
                tc = vscale(vadd(vadd(a, b), c), 1.0 / 3.0)
                self.add_oriented_tri(bone, mat, a, b, c, vsub(tc, mid), uv_scale=uv_scale)
        if cap0:
            neg_d = vscale(d, -1.0)
            for i in range(segs):
                j = (i + 1) % segs
                self.add_oriented_tri(bone, mat, p0, ring0[j], ring0[i], neg_d, uv_scale=uv_scale)
        if cap1:
            emat = end_mat if end_mat is not None else mat
            for i in range(segs):
                j = (i + 1) % segs
                if end_mat is not None:
                    a0 = (2.0 * math.pi * i) / segs
                    a1 = (2.0 * math.pi * j) / segs
                    uv = [
                        (0.5, 0.5),
                        (0.5 + 0.45 * math.cos(a0), 0.5 + 0.45 * math.sin(a0)),
                        (0.5 + 0.45 * math.cos(a1), 0.5 + 0.45 * math.sin(a1)),
                    ]
                    self.add_oriented_tri(bone, emat, p1, ring1[i], ring1[j], d, custom_uv=uv)
                else:
                    self.add_oriented_tri(bone, emat, p1, ring1[i], ring1[j], d, uv_scale=uv_scale)

    def add_curved_ribbon(self, mat: str, points, half_width, thickness, bone: str = "body", normal_hint=(0, 1, 0), fixed_side=None, uv_scale=0.16):
        rings = []
        npts = len(points)
        for i, p in enumerate(points):
            if i == 0:
                t = vnorm(vsub(points[1], points[0]))
            elif i == npts - 1:
                t = vnorm(vsub(points[-1], points[-2]))
            else:
                t = vnorm(vadd(vsub(points[i], points[i - 1]), vsub(points[i + 1], points[i])))
            if fixed_side is not None:
                side = vnorm(fixed_side)
            else:
                side = vnorm(vcross(t, normal_hint))
                if math.sqrt(vdot(side, side)) < 1e-4:
                    side = (1.0, 0.0, 0.0)
            up = vnorm(vcross(side, t))
            ht = thickness * 0.5
            rings.append([
                vadd(p, vadd(vscale(side, -half_width), vscale(up, -ht))),
                vadd(p, vadd(vscale(side, half_width), vscale(up, -ht))),
                vadd(p, vadd(vscale(side, half_width), vscale(up, ht))),
                vadd(p, vadd(vscale(side, -half_width), vscale(up, ht))),
            ])
        self.add_loft(mat, rings, bone=bone, uv_scale=uv_scale)

    def bones(self) -> list[str]:
        seen = []
        for t in self.tris:
            if t[0] not in seen:
                seen.append(t[0])
        return seen

    def tri_count(self, bone: str | None = None) -> int:
        if bone is None:
            return len(self.tris)
        return sum(1 for t in self.tris if t[0] == bone)


def _write_tris_obj(name: str, tris, seam, out_path: pathlib.Path, mtl_name: str, scale: float = 1.0 / 16.0) -> int:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sx, sy, sz = seam
    lines = [
        f"# OperatorsArmory rigid gear: {name}",
        f"# Triangles: {len(tris)}",
        f"mtllib {mtl_name}",
        f"o {name}",
    ]
    cur_bone = None
    cur_mat = None
    vi = 1
    for bone, mat, a, b, c, uvs in tris:
        if bone != cur_bone:
            lines.append(f"g {bone}")
            cur_bone = bone
        if mat != cur_mat:
            lines.append(f"usemtl {mat}")
            cur_mat = mat
        n = vnorm(vcross(vsub(b, a), vsub(c, a)))
        for vx, vy, vz in (a, b, c):
            lines.append(f"v {(vx + sx) * scale:.5f} {(vy + sy) * scale:.5f} {(vz + sz) * scale:.5f}")
        for u, v in uvs:
            lines.append(f"vt {u:.4f} {v:.4f}")
        lines.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}")
        ni = (vi + 2) // 3
        lines.append(f"f {vi}/{vi}/{ni} {vi+1}/{vi+1}/{ni} {vi+2}/{vi+2}/{ni}")
        vi += 3
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(tris)


def write_mc_part_obj(mesh: GearMesh, seam, out_path: pathlib.Path, bone: str | None = None, mtl_name: str = "gear_obj.mtl") -> int:
    tris = mesh.tris if bone is None else [t for t in mesh.tris if t[0] == bone]
    return _write_tris_obj(mesh.name if bone is None else f"{mesh.name}_{bone}", tris, seam, out_path, mtl_name, scale=1.0 / 16.0)


def write_viewer_obj(mesh: GearMesh, out_path: pathlib.Path, mtl_name: str = "viewer.mtl") -> int:
    return _write_tris_obj(mesh.name, mesh.tris, (0.0, 0.0, 0.0), out_path, mtl_name, scale=1.0)


def write_neoforge_gear_json(model_name: str, json_path: pathlib.Path, display: dict | None = None) -> None:
    obj = {
        "loader": "neoforge:obj",
        "model": f"oa:models/item/gear_obj/{model_name}.obj",
        "mtl_override": "oa:models/item/gear_obj/gear_obj.mtl",
        "flip_v": True,
        "automatic_culling": False,
        "shade_quads": True,
        "emissive_ambient": True,
    }
    if display:
        obj["display"] = display
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")
