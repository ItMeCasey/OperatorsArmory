"""Rebuild ONLY the Batch 2 shotguns (g12, sg8) — 18 parts, 2 cards, icons.

Preserves all explicit neoforge:obj texture slots + particle, validates UV bounds
[0.004, 0.996], signed volume, and normal winding on every exported OBJ.
"""
from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.textures import MATERIAL_DEFS, write_viewer_mtl
from obj_pipeline.mesh import write_part_obj, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.assembler import load_seam, blocky_tris_for, resolve_build_layout
from obj_pipeline.families import batch2c

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"

SHOTGUN_IDS = ("g12", "sg8")
SHOTGUN_PARTS = [
    "g12_receiver",
    "g12_barrel_long", "g12_barrel_short",
    "g12_tube_standard", "g12_tube_extended",
    "g12_pump_wood", "g12_pump_poly", "g12_pump_rail",
    "g12_stock_wood", "g12_stock_poly", "g12_stock_adapter",
    "g12_top_rail", "g12_shell_carrier",
    "sg8_receiver",
    "sg8_handguard_poly", "sg8_handguard_rail",
    "sg8_magazine", "sg8_drum",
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


def load_viewer_obj_as_part(obj_path: pathlib.Path, part_name: str):
    """Load an existing exported viewer part OBJ so sg8 can reuse iw4_* parts unmodified."""
    from obj_pipeline.mesh import MeshPart
    vs = []
    vts = []
    vns = []
    cur_mat = "gunmetal"
    part = MeshPart(part_name)
    for line in obj_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("v "):
            p = line.split()
            vs.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("vt "):
            p = line.split()
            vts.append((float(p[1]), float(p[2])))
        elif line.startswith("vn "):
            p = line.split()
            vns.append((float(p[1]), float(p[2]), float(p[3])))
        elif line.startswith("usemtl "):
            cur_mat = line.split()[1]
        elif line.startswith("f "):
            toks = line.split()[1:]
            idx = [tuple(int(x) - 1 for x in t.split("/")) for t in toks]
            a, b, c = vs[idx[0][0]], vs[idx[1][0]], vs[idx[2][0]]
            uv0, uv1, uv2 = vts[idx[0][1]], vts[idx[1][1]], vts[idx[2][1]]
            n = vns[idx[0][2]]
            part.tris.append((a, b, c, uv0, uv1, uv2, n, cur_mat))
    return part


def main() -> None:
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    batch_icons_dir = BUILD_DIR / "_batch_shotguns_icons"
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
    print("[1/3] Exporting & auditing 18 shotgun parts...")
    for pid in SHOTGUN_PARTS:
        part = batch2c.PARTS[pid]()
        mesh_cache[pid] = part
        seam = load_seam(pid)
        mc_obj = MC_OBJ_DIR / f"{pid}.obj"
        mc_json = MC_PART_JSON_DIR / f"{pid}.json"
        write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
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

    print("[2/3] Assembling & rendering 2 shotgun showcase cards...")
    weapons = [w for w in batch2c.WEAPONS if w["id"] in SHOTGUN_IDS]
    for w in weapons:
        wid = w["id"]
        build_id = w.get("build", wid)
        layout = resolve_build_layout(build_id)
        for _, pid, _, _ in layout:
            if pid not in mesh_cache:
                vobj = viewer_parts_dir / f"{pid}.obj"
                if vobj.exists():
                    mesh_cache[pid] = load_viewer_obj_as_part(vobj, pid)
                else:
                    raise FileNotFoundError(f"Missing viewer part OBJ for reused part: {vobj}")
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
            "budget_tris": 2400,
            "total_obj_tris": total_obj_tris,
            "total_blocky_tris": total_blocky,
            "reduction_pct": red_pct,
            "parts": stats_parts,
            "notes": [
                "\u2022 Hero quality pass: 16-sided barrels & drum,",
                "  14-sided mag tubes, hollow trigger guards.",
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

    print("[3/3] Rendering 20 transparent 128x128 GUI icons...")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(batch_icons_dir), str(ICON_DIR)],
        check=True,
    )
    print("Shotguns Batch 2 completed cleanly!")


if __name__ == "__main__":
    main()
