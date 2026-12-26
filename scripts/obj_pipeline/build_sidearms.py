"""Rebuild ONLY the Batch 1 sidearms (m9c, m45, lm92, r6) — 20 parts, 4 cards, icons.

Preserves all explicit neoforge:obj texture slots + particle, validates UV bounds
[0.004, 0.996], signed volume, and normal winding on every exported OBJ.
"""
from __future__ import annotations

import json
import math
import pathlib
import shutil
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.textures import MATERIAL_DEFS, generate_textures, write_mc_mtl, write_viewer_mtl
from obj_pipeline.mesh import write_part_obj, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.assembler import load_seam, blocky_tris_for, resolve_build_layout
from obj_pipeline.families import batch2d

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"

SIDEARM_IDS = ("m9c", "m45", "lm92", "r6")
SIDEARM_PARTS = [
    "m9c_frame", "m9c_slide", "m9c_barrel", "m9c_magazine", "m9c_magazine_long",
    "m45_frame", "m45_magazine",
    "lm92_frame", "lm92_slide", "lm92_barrel", "lm92_magazine", "lm92_magazine_long",
    "r6_frame", "r6_cylinder", "r6_cylinder_heavy",
    "r6_barrel_short", "r6_barrel_medium", "r6_barrel_long",
    "r6_grip_wood", "r6_grip_rubber",
]

MAT_TO_SPRITE = {
    name: f"oa:item/gun_obj/{pathlib.Path(fname).stem}"
    for name, fname, *_ in MATERIAL_DEFS
}


def update_neoforge_part_json(part_id: str, used_mats: list[str], json_path: pathlib.Path) -> None:
    """Update neoforge:obj wrapper JSON keeping display & explicit texture + particle slots."""
    existing = {}
    if json_path.exists():
        existing = json.loads(json_path.read_text(encoding="utf-8"))
    old_textures = existing.get("textures", {})
    sprites = []
    for m in used_mats:
        if m in MAT_TO_SPRITE:
            sp = MAT_TO_SPRITE[m]
            if sp not in sprites:
                sprites.append(sp)
    particle = old_textures.get("particle")
    if not particle or particle not in sprites:
        particle = sprites[0] if sprites else "oa:item/gun_obj/tex_gunmetal"
    textures = {"particle": particle}
    for sp in sorted(sprites):
        textures[sp] = sp

    obj = {
        "loader": "neoforge:obj",
        "model": f"oa:models/item/gun_obj/{part_id}.obj",
        "mtl_override": "oa:models/item/gun_obj/gun_obj.mtl",
        "flip_v": True,
        "automatic_culling": False,
        "shade_quads": True,
        "emissive_ambient": True,
        "textures": textures,
    }
    if "display" in existing:
        obj["display"] = existing["display"]
    json_path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def audit_obj(obj_path: pathlib.Path) -> tuple[int, float, int, int]:
    """Return (tri_count, signed_volume, bad_winding_count, bad_uv_count)."""
    vs: list[tuple[float, float, float]] = []
    vts: list[tuple[float, float]] = []
    vns: list[tuple[float, float, float]] = []
    tris = 0
    signed_vol = 0.0
    bad_wind = 0
    bad_uv = 0

    for line in obj_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            p = line.split()
            vs.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("vt "):
            p = line.split()
            u, v = float(p[1]), float(p[2])
            vts.append((u, v))
            if u < 0.0039 or u > 0.9961 or v < 0.0039 or v > 0.9961:
                bad_uv += 1
        elif line.startswith("vn "):
            p = line.split()
            vns.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("f "):
            p = line.split()[1:]
            idx = [tuple(int(x) - 1 for x in tok.split("/")) for tok in p]
            a, b, c = vs[idx[0][0]], vs[idx[1][0]], vs[idx[2][0]]
            n = vns[idx[0][2]]
            e1 = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            e2 = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
            cx = e1[1] * e2[2] - e1[2] * e2[1]
            cy = e1[2] * e2[0] - e1[0] * e2[2]
            cz = e1[0] * e2[1] - e1[1] * e2[0]
            if cx * n[0] + cy * n[1] + cz * n[2] < -1e-10:
                bad_wind += 1
            signed_vol += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6.0
            tris += 1
    return tris, signed_vol, bad_wind, bad_uv


def _scale_mesh(part, sx: float, sy: float = 1.0, sz: float = 1.0) -> None:
    """Scale a MeshPart in-place and re-normalize face normals accurately."""
    new_tris = []
    for (a, b, c, uv0, uv1, uv2, n, mat) in part.tris:
        na = (a[0] * sx, a[1] * sy, a[2] * sz)
        nb = (b[0] * sx, b[1] * sy, b[2] * sz)
        nc = (c[0] * sx, c[1] * sy, c[2] * sz)
        nnx, nny, nnz = n[0] / sx, n[1] / sy, n[2] / sz
        ln = math.sqrt(nnx * nnx + nny * nny + nnz * nnz) or 1.0
        nn = (nnx / ln, nny / ln, nnz / ln)
        new_tris.append((na, nb, nc, uv0, uv1, uv2, nn, mat))
    part.tris = new_tris


def _slim_sidearm_part(pid: str, part) -> None:
    """Proportion-slimming pass (~22-24% narrower X) keeping barrels & cylinder 100% circular."""
    # Pistols: sleek ~0.76x X width on frames, slides, grips, magazines; circular 0.86x barrels
    if pid in (
        "m9c_frame", "m9c_slide", "m9c_magazine", "m9c_magazine_long",
        "m45_frame", "m45_magazine",
        "lm92_frame", "lm92_slide", "lm92_magazine", "lm92_magazine_long",
    ):
        _scale_mesh(part, sx=0.76, sy=1.0, sz=1.0)
    elif pid in ("m9c_barrel", "lm92_barrel"):
        _scale_mesh(part, sx=0.86, sy=0.86, sz=1.0)
    # Revolver: sleek 0.78x frame, 0.76x grips, circular 0.82x cylinder & barrels
    elif pid == "r6_frame":
        # Keep the circular forcing cone collar circular at 0.82x while slimming frame walls to 0.78x
        new_tris = []
        for (a, b, c, uv0, uv1, uv2, n, mat) in part.tris:
            is_cone = (
                mat == "blued_steel"
                and (min(a[2], b[2], c[2]) <= -1.10 or max(a[2], b[2], c[2]) >= 0.10)
                and max(a[2], b[2], c[2]) <= 0.16
                and min(a[2], b[2], c[2]) >= -1.18
                and max(math.hypot(pt[0], pt[1]) for pt in (a, b, c)) <= 1.02
            )
            sx = 0.82 if is_cone else 0.78
            sy = 0.82 if is_cone else 1.0
            na = (a[0] * sx, a[1] * sy, a[2])
            nb = (b[0] * sx, b[1] * sy, b[2])
            nc = (c[0] * sx, c[1] * sy, c[2])
            nnx, nny, nnz = n[0] / sx, n[1] / sy, n[2]
            ln = math.sqrt(nnx * nnx + nny * nny + nnz * nnz) or 1.0
            new_tris.append((na, nb, nc, uv0, uv1, uv2, (nnx / ln, nny / ln, nnz / ln), mat))
        part.tris = new_tris
    elif pid in ("r6_cylinder", "r6_cylinder_heavy"):
        _scale_mesh(part, sx=0.82, sy=0.82, sz=1.0)
    elif pid in ("r6_barrel_short", "r6_barrel_medium", "r6_barrel_long"):
        _scale_mesh(part, sx=0.82, sy=0.82, sz=1.0)
    elif pid in ("r6_grip_wood", "r6_grip_rubber"):
        _scale_mesh(part, sx=0.76, sy=1.0, sz=1.0)


def main() -> None:
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    batch_icons_dir = BUILD_DIR / "_batch_sidearms_icons"
    if batch_icons_dir.exists():
        shutil.rmtree(batch_icons_dir)
    (batch_icons_dir / "parts").mkdir(parents=True, exist_ok=True)
    (batch_icons_dir / "textures").mkdir(parents=True, exist_ok=True)
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)

    for f in sorted(TEX_DIR.glob("*.png")):
        shutil.copy2(f, viewer_tex_dir / f.name)
        shutil.copy2(f, batch_icons_dir / "textures" / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")
    write_viewer_mtl(batch_icons_dir / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(batch_icons_dir / "parts" / "viewer.mtl", textures_rel="../textures")

    mesh_cache = {}
    any_err = False
    print("[1/3] Exporting & auditing 20 sidearm parts...")
    for pid in SIDEARM_PARTS:
        part = batch2d.PARTS[pid]()
        _slim_sidearm_part(pid, part)
        mesh_cache[pid] = part
        seam = load_seam(pid)
        mc_obj = MC_OBJ_DIR / f"{pid}.obj"
        mc_json = MC_PART_JSON_DIR / f"{pid}.json"
        tris = write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
        used_mats = list(dict.fromkeys(t[7] for t in part.tris))
        update_neoforge_part_json(pid, used_mats, mc_json)
        write_viewer_part_obj(part, viewer_parts_dir / f"{pid}.obj", mtl_name="viewer.mtl")
        write_viewer_part_obj(part, batch_icons_dir / "parts" / f"{pid}.obj", mtl_name="viewer.mtl")
        atris, vol, bad_w, bad_uv = audit_obj(mc_obj)
        status = "OK" if (vol > 0 and bad_w == 0 and bad_uv == 0) else "FAIL"
        if status != "OK":
            any_err = True
        print(f"   {pid:22s} {atris:4d} tris  vol={vol:+.5f}  bad_wind={bad_w}  bad_uv={bad_uv}  [{status}]")

    if any_err:
        print("ERROR: Audit failed on one or more parts!", file=sys.stderr)
        sys.exit(1)

    print("[2/3] Assembling & rendering 4 sidearm showcase cards...")
    weapons = [w for w in batch2d.WEAPONS if w["id"] in SIDEARM_IDS]
    for w in weapons:
        wid = w["id"]
        build_id = w.get("build", wid)
        layout = resolve_build_layout(build_id)
        placed = [(obj_name, mesh_cache[pid], off, roll) for obj_name, pid, off, roll in layout]
        obj_out = BUILD_DIR / f"{wid}.obj"
        total_obj_tris, counts = write_assembled_obj(placed, obj_out, mtl_name="viewer.mtl")
        stats_parts = []
        total_blocky = 0
        for obj_name, part, off, _ in placed:
            pid = next(p[1] for p in layout if p[0] == obj_name)
            bt = blocky_tris_for(pid)
            total_blocky += bt
            stats_parts.append({
                "name": obj_name,
                "part_id": pid,
                "obj_tris": counts[obj_name],
                "blocky_tris": bt,
                "offset": list(off),
            })
        red_pct = round((1.0 - total_obj_tris / max(total_blocky, 1)) * 100.0, 1)
        stats = {
            "id": wid,
            "brand": w["brand"],
            "name": w["name"],
            "caliber": w["caliber"],
            "build": build_id,
            "budget_tris": w.get("budget_tris", 2200),
            "total_obj_tris": total_obj_tris,
            "total_blocky_tris": total_blocky,
            "reduction_pct": red_pct,
            "parts": stats_parts,
            "notes": [
                "\u2022 Hero quality pass: real hollow trigger guards,",
                "  16-sided barrels/cylinders, machined controls.",
                "\u2022 UVs normalized [0.004, 0.996], positive winding.",
                "\u2022 Explicit neoforge:obj texture + particle slots.",
            ],
        }
        stats_path = BUILD_DIR / f"{wid}_stats.json"
        stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
        card_out = GALLERY_DIR / f"{wid}.png"
        print(f"   {wid:8s}  {total_obj_tris:4d} tris (prev JSON: {total_blocky:4d}) -> {card_out.name}")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_cards.mjs"), str(obj_out), str(stats_path), str(card_out)],
            check=True,
        )
        shutil.copy2(obj_out, batch_icons_dir / f"{wid}.obj")

    print("[3/3] Rendering 24 transparent 128x128 GUI icons...")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(batch_icons_dir), str(ICON_DIR)],
        check=True,
    )
    print("Sidearms Batch 1 completed cleanly!")


if __name__ == "__main__":
    main()
