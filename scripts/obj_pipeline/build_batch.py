"""Unified batch build driver for OperatorsArmory Stage 2 .obj pipeline.

Usage:
  python scripts/obj_pipeline/build_batch.py <batch_module> [--no-cards] [--no-icons]

Each batch module exposes:
  PARTS: dict[str, Callable[[], MeshPart]]
  WEAPONS: list[dict]  (each with id, brand, name, caliber, build, budget_tris, notes)
"""
from __future__ import annotations

import importlib
import json
import pathlib
import shutil
import subprocess
import sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))

from obj_pipeline.textures import generate_textures, write_mc_mtl, write_viewer_mtl
from obj_pipeline.mesh import write_part_obj, write_neoforge_part_json, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.assembler import load_seam, load_display, blocky_tris_for, resolve_build_layout

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"


def get_part_mesh(part_id: str, registry: dict, cache: dict):
    if part_id in cache:
        return cache[part_id]
    if part_id in registry:
        m = registry[part_id]()
        cache[part_id] = m
        return m
    raise KeyError(f"Part '{part_id}' not found in loaded family registry")


def load_all_family_parts(extra_registry: dict) -> dict:
    """Combine all already-authored family registries so cross-family builds resolve cleanly."""
    reg = {}
    fam_dir = SCRIPT_DIR / "families"
    for py in sorted(fam_dir.glob("*.py")):
        if py.stem.startswith("_"):
            continue
        mod = importlib.import_module(f"obj_pipeline.families.{py.stem}")
        if hasattr(mod, "PARTS"):
            reg.update(mod.PARTS)
    reg.update(extra_registry)
    return reg


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python build_batch.py <batch_module> [--no-cards] [--no-icons]")
        sys.exit(1)

    mod_name = sys.argv[1]
    do_cards = "--no-cards" not in sys.argv
    do_icons = "--no-icons" not in sys.argv

    if not mod_name.startswith("obj_pipeline."):
        mod_name = f"obj_pipeline.families.{mod_name}"
    batch = importlib.import_module(mod_name)

    # 1. Refresh shared textures & MTL (picks up wood, bakelite, od_green, blued_steel)
    tex_files = generate_textures(TEX_DIR)
    write_mc_mtl(MC_OBJ_DIR / "gun_obj.mtl", tex_prefix="oa:item/gun_obj")
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    batch_icons_dir = BUILD_DIR / "_batch_icons"
    if batch_icons_dir.exists():
        shutil.rmtree(batch_icons_dir)
    (batch_icons_dir / "parts").mkdir(parents=True, exist_ok=True)
    (batch_icons_dir / "textures").mkdir(parents=True, exist_ok=True)
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)

    for f in tex_files:
        shutil.copy2(f, viewer_tex_dir / f.name)
        shutil.copy2(f, batch_icons_dir / "textures" / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")
    write_viewer_mtl(batch_icons_dir / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(batch_icons_dir / "parts" / "viewer.mtl", textures_rel="../textures")
    print(f"[1/4] Synced {len(tex_files)} shared 256x256 textures")

    # 2. Export all parts in this batch as native neoforge:obj
    parts_dict: dict = batch.PARTS
    mesh_cache = {}
    print(f"[2/4] Exporting {len(parts_dict)} parts from {mod_name}...")
    for part_id, builder in parts_dict.items():
        part = builder()
        mesh_cache[part_id] = part
        seam = load_seam(part_id)
        display = load_display(part_id)

        mc_obj = MC_OBJ_DIR / f"{part_id}.obj"
        mc_json = MC_PART_JSON_DIR / f"{part_id}.json"
        tris = write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
        write_neoforge_part_json(part_id, mc_json, display=display)
        write_viewer_part_obj(part, viewer_parts_dir / f"{part_id}.obj", mtl_name="viewer.mtl")
        write_viewer_part_obj(part, batch_icons_dir / "parts" / f"{part_id}.obj", mtl_name="viewer.mtl")
        bt = blocky_tris_for(part_id)
        print(f"   {part_id:28s}  {tris:4d} tris  (json: {bt:4d})  seam={[round(x,2) for x in seam]}")

    # 3. Assemble & render showcase cards for each weapon in batch.WEAPONS
    weapons = getattr(batch, "WEAPONS", [])
    if weapons and do_cards:
        full_reg = load_all_family_parts(parts_dict)
        GALLERY_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[3/4] Assembling & rendering {len(weapons)} showcase cards...")
        for w in weapons:
            wid = w["id"]
            build_id = w.get("build", wid)
            layout = resolve_build_layout(build_id)
            placed = []
            missing = []
            for obj_name, pid, off, roll in layout:
                if pid not in full_reg:
                    missing.append(pid)
                    continue
                placed.append((obj_name, get_part_mesh(pid, full_reg, mesh_cache), off, roll))
            if missing:
                print(f"   [WARN] {wid} missing parts for card (skipped those): {sorted(set(missing))}")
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
                "budget_tris": w.get("budget_tris", 1750),
                "total_obj_tris": total_obj_tris,
                "total_blocky_tris": total_blocky,
                "reduction_pct": red_pct,
                "parts": stats_parts,
                "notes": w.get("notes", [
                    "\u2022 Loads natively via neoforge:obj loader (obj + mtl).",
                    "\u2022 17x 256x256 diffuse maps (gunmetal, phosphate,",
                    "  wood, bakelite, OD green, blued steel, lenses).",
                    "\u2022 Exact gun_part socket alignment (0.000 drift).",
                ]),
            }
            stats_path = BUILD_DIR / f"{wid}_stats.json"
            stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
            card_out = GALLERY_DIR / f"{wid}.png"
            print(f"   {wid:10s}  {total_obj_tris:4d} tris vs {total_blocky:4d} JSON ({red_pct:+5.1f}%) -> {card_out.name}")
            subprocess.run(
                ["node", str(SCRIPT_DIR / "render_cards.mjs"), str(obj_out), str(stats_path), str(card_out)],
                check=True,
            )
            # Also stage full weapon icon
            shutil.copy2(obj_out, batch_icons_dir / f"{wid}.obj")

    # 4. Render transparent 128x128 GUI icons for this batch's parts + weapons
    if do_icons:
        ICON_DIR.mkdir(parents=True, exist_ok=True)
        print(f"[4/4] Rendering transparent 128x128 GUI icons for {mod_name}...")
        subprocess.run(
            ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(batch_icons_dir), str(ICON_DIR)],
            check=True,
        )
    print(f"Batch {mod_name} completed successfully!")


if __name__ == "__main__":
    main()
