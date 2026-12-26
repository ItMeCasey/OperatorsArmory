"""Reusable low-poly beveled mesh builder and NeoForge 26.3 OBJ exporter."""
from __future__ import annotations

import json
import math
import pathlib


def _v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _v_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    if l < 1e-8:
        return (0.0, 1.0, 0.0)
    return (a[0] / l, a[1] / l, a[2] / l)


def _box_uv(p, n, scale=0.09):
    ax, ay, az = abs(n[0]), abs(n[1]), abs(n[2])
    if ax >= ay and ax >= az:
        return (p[2] * scale + 0.5, p[1] * scale + 0.5)
    elif ay >= ax and ay >= az:
        return (p[0] * scale + 0.5, p[2] * scale + 0.5)
    else:
        return (p[0] * scale + 0.5, p[1] * scale + 0.5)


class MeshPart:
    """Low-poly beveled weapon part in OperatorsArmory 1/16-block local coordinates.

    Forward = -Z, Up = +Y, Right = +X.
    """

    def __init__(self, name: str, offset=(0.0, 0.0, 0.0)):
        self.name = name
        self.offset = offset
        self.tris: list[tuple] = []

    def _add_tri_checked(self, a, b, c, mat, center, uv_override=None, uv_scale=0.09):
        n = _v_norm(_v_cross(_v_sub(b, a), _v_sub(c, a)))
        fc = ((a[0] + b[0] + c[0]) / 3.0, (a[1] + b[1] + c[1]) / 3.0, (a[2] + b[2] + c[2]) / 3.0)
        if _v_dot(n, _v_sub(fc, center)) < 0.0:
            b, c = c, b
            n = (-n[0], -n[1], -n[2])
            if uv_override is not None:
                uv_override = (uv_override[0], uv_override[2], uv_override[1])
        if uv_override is not None:
            uv0, uv1, uv2 = uv_override
        else:
            uv0 = _box_uv(a, n, uv_scale)
            uv1 = _box_uv(b, n, uv_scale)
            uv2 = _box_uv(c, n, uv_scale)
        self.tris.append((a, b, c, uv0, uv1, uv2, n, mat))

    def add_box(self, x0, y0, z0, x1, y1, z1, mat, uv_scale=0.09, skip=()):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if z0 > z1:
            z0, z1 = z1, z0
        c = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5)
        p = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        quads = [
            ("nz", p[0], p[3], p[2], p[1]),
            ("pz", p[4], p[5], p[6], p[7]),
            ("nx", p[0], p[4], p[7], p[3]),
            ("px", p[1], p[2], p[6], p[5]),
            ("ny", p[0], p[1], p[5], p[4]),
            ("py", p[3], p[7], p[6], p[2]),
        ]
        for tag, a, b, d, e in quads:
            if tag in skip:
                continue
            self._add_tri_checked(a, b, d, mat, c, uv_scale=uv_scale)
            self._add_tri_checked(a, d, e, mat, c, uv_scale=uv_scale)

    def add_prism_z(self, pts_xy, z0, z1, mat, cap0=True, cap1=True, uv_scale=0.09):
        n = len(pts_xy)
        cx = sum(p[0] for p in pts_xy) / n
        cy = sum(p[1] for p in pts_xy) / n
        center = (cx, cy, (z0 + z1) * 0.5)
        for i in range(n):
            j = (i + 1) % n
            a = (pts_xy[i][0], pts_xy[i][1], z0)
            b = (pts_xy[j][0], pts_xy[j][1], z0)
            d = (pts_xy[j][0], pts_xy[j][1], z1)
            e = (pts_xy[i][0], pts_xy[i][1], z1)
            self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)
            self._add_tri_checked(a, d, e, mat, center, uv_scale=uv_scale)
        if cap0:
            for i in range(1, n - 1):
                a = (pts_xy[0][0], pts_xy[0][1], z0)
                b = (pts_xy[i][0], pts_xy[i][1], z0)
                d = (pts_xy[i + 1][0], pts_xy[i + 1][1], z0)
                self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)
        if cap1:
            for i in range(1, n - 1):
                a = (pts_xy[0][0], pts_xy[0][1], z1)
                b = (pts_xy[i][0], pts_xy[i][1], z1)
                d = (pts_xy[i + 1][0], pts_xy[i + 1][1], z1)
                self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)

    def add_prism_x(self, pts_zy, x0, x1, mat, cap0=True, cap1=True, uv_scale=0.09):
        n = len(pts_zy)
        cz = sum(p[0] for p in pts_zy) / n
        cy = sum(p[1] for p in pts_zy) / n
        center = ((x0 + x1) * 0.5, cy, cz)
        for i in range(n):
            j = (i + 1) % n
            a = (x0, pts_zy[i][1], pts_zy[i][0])
            b = (x0, pts_zy[j][1], pts_zy[j][0])
            d = (x1, pts_zy[j][1], pts_zy[j][0])
            e = (x1, pts_zy[i][1], pts_zy[i][0])
            self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)
            self._add_tri_checked(a, d, e, mat, center, uv_scale=uv_scale)
        if cap0:
            for i in range(1, n - 1):
                a = (x0, pts_zy[0][1], pts_zy[0][0])
                b = (x0, pts_zy[i][1], pts_zy[i][0])
                d = (x0, pts_zy[i + 1][1], pts_zy[i + 1][0])
                self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)
        if cap1:
            for i in range(1, n - 1):
                a = (x1, pts_zy[0][1], pts_zy[0][0])
                b = (x1, pts_zy[i][1], pts_zy[i][0])
                d = (x1, pts_zy[i + 1][1], pts_zy[i + 1][0])
                self._add_tri_checked(a, b, d, mat, center, uv_scale=uv_scale)

    def add_beveled_box_z(self, x0, y0, z0, x1, y1, z1, ch, mat, cap0=True, cap1=True, uv_scale=0.09):
        pts = [
            (x0 + ch, y0), (x1 - ch, y0),
            (x1, y0 + ch), (x1, y1 - ch),
            (x1 - ch, y1), (x0 + ch, y1),
            (x0, y1 - ch), (x0, y0 + ch),
        ]
        self.add_prism_z(pts, z0, z1, mat, cap0=cap0, cap1=cap1, uv_scale=uv_scale)

    def add_oct_cyl_z(self, cx, cy, z0, z1, r0, r1, mat, segs=8, cap0=True, cap1=True,
                      rot=math.pi / 8.0, lens_cap0=None, lens_cap1=None):
        center = (cx, cy, (z0 + z1) * 0.5)
        ring0 = [(cx + math.cos(rot + 2 * math.pi * i / segs) * r0,
                  cy + math.sin(rot + 2 * math.pi * i / segs) * r0, z0) for i in range(segs)]
        ring1 = [(cx + math.cos(rot + 2 * math.pi * i / segs) * r1,
                  cy + math.sin(rot + 2 * math.pi * i / segs) * r1, z1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self._add_tri_checked(ring0[i], ring0[j], ring1[j], mat, center)
            self._add_tri_checked(ring0[i], ring1[j], ring1[i], mat, center)
        if cap0:
            m = lens_cap0 or mat
            for i in range(1, segs - 1):
                uvs = None
                if lens_cap0:
                    uvs = tuple(
                        (0.5 + (p[0] - cx) / (2 * max(r0, 1e-4)), 0.5 + (p[1] - cy) / (2 * max(r0, 1e-4)))
                        for p in (ring0[0], ring0[i], ring0[i + 1])
                    )
                self._add_tri_checked(ring0[0], ring0[i], ring0[i + 1], m, center, uv_override=uvs)
        if cap1:
            m = lens_cap1 or mat
            for i in range(1, segs - 1):
                uvs = None
                if lens_cap1:
                    uvs = tuple(
                        (0.5 + (p[0] - cx) / (2 * max(r1, 1e-4)), 0.5 + (p[1] - cy) / (2 * max(r1, 1e-4)))
                        for p in (ring1[0], ring1[i], ring1[i + 1])
                    )
                self._add_tri_checked(ring1[0], ring1[i], ring1[i + 1], m, center, uv_override=uvs)

    def add_oct_cyl_y(self, cx, cz, y0, y1, r0, r1, mat, segs=8, cap0=True, cap1=True, rot=math.pi / 8.0):
        center = (cx, (y0 + y1) * 0.5, cz)
        ring0 = [(cx + math.cos(rot + 2 * math.pi * i / segs) * r0, y0,
                  cz + math.sin(rot + 2 * math.pi * i / segs) * r0) for i in range(segs)]
        ring1 = [(cx + math.cos(rot + 2 * math.pi * i / segs) * r1, y1,
                  cz + math.sin(rot + 2 * math.pi * i / segs) * r1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            self._add_tri_checked(ring0[i], ring0[j], ring1[j], mat, center)
            self._add_tri_checked(ring0[i], ring1[j], ring1[i], mat, center)
        if cap0:
            for i in range(1, segs - 1):
                self._add_tri_checked(ring0[0], ring0[i], ring0[i + 1], mat, center)
        if cap1:
            for i in range(1, segs - 1):
                self._add_tri_checked(ring1[0], ring1[i], ring1[i + 1], mat, center)

    def add_quad_lens_z(self, x0, y0, x1, y1, z, nx_dir, mat):
        a = (x0, y0, z)
        b = (x1, y0, z)
        c = (x1, y1, z)
        d = (x0, y1, z)
        center = ((x0 + x1) * 0.5, (y0 + y1) * 0.5, z - nx_dir * 0.5)
        self._add_tri_checked(a, b, c, mat, center, uv_override=((0, 0), (1, 0), (1, 1)))
        self._add_tri_checked(a, c, d, mat, center, uv_override=((0, 0), (1, 1), (0, 1)))

    def add_swept_rect_x(self, sections, mat):
        rings = []
        for zf, zb, y, xh in sections:
            rings.append([(-xh, y, zf), (xh, y, zf), (xh, y, zb), (-xh, y, zb)])
        cy = sum(s[2] for s in sections) / len(sections)
        cz = sum((s[0] + s[1]) * 0.5 for s in sections) / len(sections)
        center = (0.0, cy, cz)
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            for i in range(4):
                j = (i + 1) % 4
                self._add_tri_checked(r0[i], r0[j], r1[j], mat, center)
                self._add_tri_checked(r0[i], r1[j], r1[i], mat, center)
        r0, rn = rings[0], rings[-1]
        self._add_tri_checked(r0[0], r0[1], r0[2], mat, center)
        self._add_tri_checked(r0[0], r0[2], r0[3], mat, center)
        self._add_tri_checked(rn[0], rn[1], rn[2], mat, center)
        self._add_tri_checked(rn[0], rn[2], rn[3], mat, center)

    def add_swept_chamfer_x(self, sections, mat, ch=0.22):
        rings = []
        for zf, zb, y, xh in sections:
            c = min(ch, xh * 0.35, (zb - zf) * 0.25)
            rings.append([
                (-xh + c, y, zf), (xh - c, y, zf),
                (xh, y, zf + c), (xh, y, zb - c),
                (xh - c, y, zb), (-xh + c, y, zb),
                (-xh, y, zb - c), (-xh, y, zf + c),
            ])
        cy = sum(s[2] for s in sections) / len(sections)
        cz = sum((s[0] + s[1]) * 0.5 for s in sections) / len(sections)
        center = (0.0, cy, cz)
        n = 8
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            for i in range(n):
                j = (i + 1) % n
                self._add_tri_checked(r0[i], r0[j], r1[j], mat, center)
                self._add_tri_checked(r0[i], r1[j], r1[i], mat, center)
        r0, rn = rings[0], rings[-1]
        for i in range(1, n - 1):
            self._add_tri_checked(r0[0], r0[i], r0[i + 1], mat, center)
            self._add_tri_checked(rn[0], rn[i], rn[i + 1], mat, center)

    def add_closed_frame_z(self, x0, y0, x1, y1, ix0, iy0, ix1, iy1, z0, z1, mat):
        self.add_box(x0, iy1, z0, x1, y1, z1, mat)
        self.add_box(x0, y0, z0, x1, iy0, z1, mat)
        self.add_box(x0, iy0, z0, ix0, iy1, z1, mat, skip=("py", "ny"))
        self.add_box(ix1, iy0, z0, x1, iy1, z1, mat, skip=("py", "ny"))


def _rotate_z(pt, deg: float):
    if abs(deg) < 1e-6:
        return pt
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    return (pt[0] * c - pt[1] * s, pt[0] * s + pt[1] * c, pt[2])


def _normalize_tri_uvs(uv0, uv1, uv2, lo=0.004, hi=0.996):
    span = hi - lo
    def norm_axis(vals):
        mn, mx = min(vals), max(vals)
        if mx - mn > span:
            s = span / (mx - mn)
            return [lo + (v - mn) * s for v in vals]
        if mn < lo:
            return [v + (lo - mn) for v in vals]
        if mx > hi:
            return [v - (mx - hi) for v in vals]
        return list(vals)
    nu = norm_axis((uv0[0], uv1[0], uv2[0]))
    nv = norm_axis((uv0[1], uv1[1], uv2[1]))
    return (nu[0], nv[0]), (nu[1], nv[1]), (nu[2], nv[2])


def write_part_obj(part: MeshPart, seam, out_path: pathlib.Path, mtl_name: str = "gun_obj.mtl") -> int:
    """Export one part as a NeoForge 26.3 .obj (1 unit = 1 MC block, shifted by seam/16)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sx, sy, sz = seam
    lines = [
        f"# OperatorsArmory part: {part.name} (NeoForge 26.3 neoforge:obj)",
        f"# Seam: [{sx}, {sy}, {sz}]  |  Scale: 1/16 MC block",
        f"mtllib {mtl_name}",
        f"o {part.name}",
    ]
    v_idx = 1
    vt_idx = 1
    vn_idx = 1
    cur_mat = None
    for (a, b, c, uv0, uv1, uv2, n, mat) in part.tris:
        if mat != cur_mat:
            lines.append(f"usemtl {mat}")
            cur_mat = mat
        for vx, vy, vz in (a, b, c):
            lines.append(f"v {(vx + sx) / 16.0:.5f} {(vy + sy) / 16.0:.5f} {(vz + sz) / 16.0:.5f}")
        nuv0, nuv1, nuv2 = _normalize_tri_uvs(uv0, uv1, uv2)
        for u, v in (nuv0, nuv1, nuv2):
            lines.append(f"vt {u:.4f} {v:.4f}")
        lines.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}")
        lines.append(f"f {v_idx}/{vt_idx}/{vn_idx} {v_idx+1}/{vt_idx+1}/{vn_idx} {v_idx+2}/{vt_idx+2}/{vn_idx}")
        v_idx += 3
        vt_idx += 3
        vn_idx += 1
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(part.tris)


def write_neoforge_part_json(part_id: str, json_path: pathlib.Path, display: dict | None = None) -> None:
    """Write the neoforge:obj model wrapper JSON preserving display transforms."""
    obj = {
        "loader": "neoforge:obj",
        "model": f"oa:models/item/gun_obj/{part_id}.obj",
        "mtl_override": "oa:models/item/gun_obj/gun_obj.mtl",
        "flip_v": True,
        "automatic_culling": False,
        "shade_quads": True,
        "emissive_ambient": True,
        "textures": {
            "particle": "oa:item/gun_obj/tex_gunmetal",
        },
    }
    if display:
        obj["display"] = display
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(obj, separators=(",", ":")) + "\n", encoding="utf-8")


def write_viewer_part_obj(part: MeshPart, out_path: pathlib.Path, mtl_name: str = "viewer.mtl") -> int:
    """Export one part centered in local 1/16-block units for Three.js icon rendering."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Viewer part: {part.name}",
        f"mtllib {mtl_name}",
        f"o {part.name}",
    ]
    v_idx = 1
    vt_idx = 1
    vn_idx = 1
    cur_mat = None
    for (a, b, c, uv0, uv1, uv2, n, mat) in part.tris:
        if mat != cur_mat:
            lines.append(f"usemtl {mat}")
            cur_mat = mat
        for vx, vy, vz in (a, b, c):
            lines.append(f"v {vx:.4f} {vy:.4f} {vz:.4f}")
        for u, v in (uv0, uv1, uv2):
            lines.append(f"vt {u:.4f} {v:.4f}")
        lines.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}")
        lines.append(f"f {v_idx}/{vt_idx}/{vn_idx} {v_idx+1}/{vt_idx+1}/{vn_idx} {v_idx+2}/{vt_idx+2}/{vn_idx}")
        v_idx += 3
        vt_idx += 3
        vn_idx += 1
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(part.tris)


def write_assembled_obj(placed: list[tuple[str, MeshPart, tuple[float, float, float], float]],
                        out_path: pathlib.Path, mtl_name: str = "viewer.mtl") -> tuple[int, dict[str, int]]:
    """Export an assembled multi-object .obj at 1/16 scale for Three.js showcase cards.

    placed: list of (object_name, MeshPart, (ox, oy, oz), roll_z_deg)
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# OperatorsArmory assembled showcase OBJ",
        f"mtllib {mtl_name}",
        "",
    ]
    v_idx = 1
    vt_idx = 1
    vn_idx = 1
    total = 0
    counts: dict[str, int] = {}
    for obj_name, part, (ox, oy, oz), roll_deg in placed:
        lines.append(f"o {obj_name}")
        cur_mat = None
        for (a, b, c, uv0, uv1, uv2, n, mat) in part.tris:
            if mat != cur_mat:
                lines.append(f"usemtl {mat}")
                cur_mat = mat
            for pt in (a, b, c):
                rx, ry, rz = _rotate_z(pt, roll_deg)
                lines.append(f"v {rx + ox:.4f} {ry + oy:.4f} {rz + oz:.4f}")
            for u, v in (uv0, uv1, uv2):
                lines.append(f"vt {u:.4f} {v:.4f}")
            nx, ny, nz = _rotate_z(n, roll_deg)
            lines.append(f"vn {nx:.4f} {ny:.4f} {nz:.4f}")
            lines.append(f"f {v_idx}/{vt_idx}/{vn_idx} {v_idx+1}/{vt_idx+1}/{vn_idx} {v_idx+2}/{vt_idx+2}/{vn_idx}")
            v_idx += 3
            vt_idx += 3
            vn_idx += 1
        counts[obj_name] = len(part.tris)
        total += len(part.tris)
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return total, counts
