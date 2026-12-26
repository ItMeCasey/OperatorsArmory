"""Stage 1 build driver for OperatorsArmory low-poly beveled .obj pipeline.

Generates:
1. Shared 256x256 diffuse textures in assets/oa/textures/item/gun_obj/
2. Shared NeoForge 26.3 material library assets/oa/models/item/gun_obj/gun_obj.mtl
3. All 20 iw4_* parts + 5 Stage-1 attachments as native neoforge:obj .obj + .json
4. Staging viewer bundle in scripts/obj_pipeline/_build/ for render_cards.mjs & render_icons.mjs
5. Runs render_cards.mjs -> gallery/weapons/iw4.png
6. Runs render_icons.mjs -> assets/oa/textures/item/gun_obj_icon/*.png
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

from obj_pipeline.textures import generate_textures, write_mc_mtl, write_viewer_mtl
from obj_pipeline.mesh import write_part_obj, write_neoforge_part_json, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.families import iw4 as iw4_fam

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
DATA_PART_DIR = REPO_ROOT / "common/src/main/resources/data/oa/gun_part"
ITEMS_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/items"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
BUILD_DIR = SCRIPT_DIR / "_build"


def load_seam(part_id: str, iw4_parts_map: dict) -> list[float]:
    if f"oa:{part_id}" in iw4_parts_map:
        return iw4_parts_map[f"oa:{part_id}"]["seam"]
    item_path = ITEMS_DIR / f"{part_id}.json"
    if item_path.exists():
        data = json.loads(item_path.read_text(encoding="utf-8"))
        return data["model"]["parts"][f"oa:{part_id}"]["seam"]
    raise KeyError(f"Could not find seam for part '{part_id}'")


def load_display(part_id: str) -> dict | None:
    json_path = MC_PART_JSON_DIR / f"{part_id}.json"
    if json_path.exists():
        data = json.loads(json_path.read_text(encoding="utf-8"))
        return data.get("display")
    return None


def blocky_tris_for(part_id: str) -> int:
    gp = DATA_PART_DIR / f"{part_id}.json"
    if gp.exists():
        data = json.loads(gp.read_text(encoding="utf-8"))
        return len(data.get("solid", [])) * 12
    return 0


def main() -> None:
    # 1. Shared textures & NeoForge 26.3 MTL
    tex_files = generate_textures(TEX_DIR)
    write_mc_mtl(MC_OBJ_DIR / "gun_obj.mtl", tex_prefix="oa:item/gun_obj")
    print(f"[1/5] Generated {len(tex_files)} textures in {TEX_DIR}")

    # Clean/prepare viewer staging dir
    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)
    for f in tex_files:
        shutil.copy2(f, viewer_tex_dir / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")

    # 2. Load seams from assets/oa/items/iw4_lower.json
    iw4_item = json.loads((ITEMS_DIR / "iw4_lower.json").read_text(encoding="utf-8"))
    iw4_parts_map = iw4_item["model"]["parts"]

    built_parts = {}
    part_manifest = []
    print(f"[2/5] Exporting {len(iw4_fam.PARTS)} Stage-1 parts as native neoforge:obj...")
    for part_id, builder in iw4_fam.PARTS.items():
        part = builder()
        built_parts[part_id] = part
        seam = load_seam(part_id, iw4_parts_map)
        display = load_display(part_id)

        mc_obj = MC_OBJ_DIR / f"{part_id}.obj"
        mc_json = MC_PART_JSON_DIR / f"{part_id}.json"
        tris = write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
        write_neoforge_part_json(part_id, mc_json, display=display)
        write_viewer_part_obj(part, viewer_parts_dir / f"{part_id}.obj", mtl_name="viewer.mtl")
        part_manifest.append({"id": part_id, "tris": tris, "blocky_tris": blocky_tris_for(part_id)})
        print(f"   {part_id:24s}  {tris:4d} tris  (json: {blocky_tris_for(part_id):4d})  seam={seam}")

    # 3. Export assembled iw4_rails for showcase card & icon
    placed = [
        (obj_name, built_parts[part_id], offset, roll)
        for (obj_name, part_id, offset, roll) in iw4_fam.IW4_RAILS_LAYOUT
    ]
    total_obj_tris, counts = write_assembled_obj(placed, BUILD_DIR / "iw4_rails.obj", mtl_name="viewer.mtl")
    stats_parts = []
    total_blocky = 0
    for obj_name, part_id, offset, _ in iw4_fam.IW4_RAILS_LAYOUT:
        bt = blocky_tris_for(part_id)
        total_blocky += bt
        stats_parts.append({
            "name": obj_name,
            "part_id": part_id,
            "obj_tris": counts[obj_name],
            "blocky_tris": bt,
            "offset": list(offset),
        })

    stats = {
        **iw4_fam.SHOWCASE_META,
        "total_obj_tris": total_obj_tris,
        "total_blocky_tris": total_blocky,
        "reduction_pct": round((1.0 - total_obj_tris / max(total_blocky, 1)) * 100.0, 1),
        "parts": stats_parts,
    }
    stats_path = BUILD_DIR / "iw4_stats.json"
    stats_path.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    (BUILD_DIR / "stage1_parts.json").write_text(json.dumps(part_manifest, indent=2), encoding="utf-8")
    print(f"[3/5] Assembled iw4_rails: {total_obj_tris} tris vs {total_blocky} JSON ({stats['reduction_pct']}% reduction)")

    # 4. Render 1600x900 showcase card -> gallery/weapons/iw4.png
    GALLERY_DIR.mkdir(parents=True, exist_ok=True)
    card_out = GALLERY_DIR / "iw4.png"
    print(f"[4/5] Rendering showcase card -> {card_out}")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_cards.mjs"), str(BUILD_DIR / "iw4_rails.obj"), str(stats_path), str(card_out)],
        check=True,
    )

    # 5. Render transparent 128x128 GUI icons -> assets/oa/textures/item/gun_obj_icon/*.png
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[5/5] Rendering transparent 128x128 GUI icons -> {ICON_DIR}")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(BUILD_DIR), str(ICON_DIR)],
        check=True,
    )
    print("Stage 1 asset pipeline completed successfully!")


if __name__ == "__main__":
    main()
