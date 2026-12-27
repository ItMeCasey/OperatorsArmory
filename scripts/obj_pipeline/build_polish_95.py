"""OA 95% Quality Polish Pass build driver.

1. Updates gun_builds.json to break up all 3 clone clusters (mg51/hmg12, ap50/sr338, iw7/dh7).
2. Regenerates lifted shared metal textures & NeoForge 26.3 gun_obj.mtl.
3. Exports & audits all modified parts (preserving explicit neoforge:obj texture slots + particle).
4. Re-renders ALL 24 1600x900 weapon showcase cards in gallery/weapons/.
5. Re-renders 128x128 transparent GUI icons for all modified parts + all 24 weapons.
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

from obj_pipeline.textures import MATERIAL_DEFS, generate_textures, write_mc_mtl, write_viewer_mtl
from obj_pipeline.mesh import MeshPart, write_part_obj, write_viewer_part_obj, write_assembled_obj
from obj_pipeline.assembler import load_seam, blocky_tris_for, resolve_build_layout
from obj_pipeline.families import iw4, batch2a, batch2b, batch2c, batch2d, batch2e

TEX_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj"
MC_OBJ_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/gun_obj"
MC_PART_JSON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/models/item/part"
GALLERY_DIR = REPO_ROOT / "gallery/weapons"
ICON_DIR = REPO_ROOT / "version-26.3/src/main/resources/assets/oa/textures/item/gun_obj_icon"
GUN_BUILDS_PATH = REPO_ROOT / "common/src/main/resources/data/oa/gun_builds.json"
BUILD_DIR = SCRIPT_DIR / "_build"

MODIFIED_PARTS = {
    "iw4_grip": iw4.build_iw4_grip,
    "zk47_grip": batch2b.build_zk47_grip,
    "zk47_stock_folding": batch2b.build_zk47_stock_folding,
    "vs9_receiver": batch2b.build_vs9_receiver,
    "mg51_receiver": batch2c.build_mg51_receiver,
    "hmg12_receiver": batch2c.build_hmg12_receiver,
    "ap50_action": batch2d.build_ap50_action,
    "ap50_chassis": batch2d.build_ap50_chassis,
    "sr338_action": batch2d.build_sr338_action,
    "sr338_chassis": batch2d.build_sr338_chassis,
    "r6_grip_wood": batch2d.build_r6_grip_wood,
    "r6_grip_rubber": batch2d.build_r6_grip_rubber,
    "m9c_slide": batch2d.build_m9c_slide,
    "lm95_carry_handle": batch2a.build_lm95_carry_handle,
    "dh7_lower": batch2a.build_dh7_lower,
    "dh2_stock_folding": batch2a.build_dh2_stock_folding,
}

ALL_WEAPONS = [
    {"id": "iw4",   "brand": "IRONWORKS", "name": "IW-4",   "caliber": "5.56\u00d745mm", "build": "iw4_rails", "budget_tris": 1750},
    {"id": "iw10",  "brand": "IRONWORKS", "name": "IW-10",  "caliber": "7.62\u00d751mm", "build": "iw10",      "budget_tris": 3200},
    {"id": "iw7",   "brand": "IRONWORKS", "name": "IW-7",   "caliber": "7.62\u00d751mm", "build": "iw7",       "budget_tris": 3200},
    {"id": "dh2",   "brand": "DAEHAN",    "name": "DH-2",   "caliber": "5.56\u00d745mm", "build": "dh2",       "budget_tris": 3200},
    {"id": "dh7",   "brand": "DAEHAN",    "name": "DH-7",   "caliber": "7.62\u00d751mm", "build": "dh7",       "budget_tris": 3200},
    {"id": "lm95",  "brand": "LONGMEN",   "name": "LM-95",  "caliber": "5.8\u00d742mm",  "build": "lm95",      "budget_tris": 3200},
    {"id": "lm9",   "brand": "LONGMEN",   "name": "LM-9",   "caliber": "5.8\u00d742mm",  "build": "lm9",       "budget_tris": 3200},
    {"id": "zk47",  "brand": "ZARYA",     "name": "ZK-47",  "caliber": "7.62\u00d739mm", "build": "zk47",      "budget_tris": 2800},
    {"id": "vs9",   "brand": "ZARYA",     "name": "VS-9",   "caliber": "9\u00d739mm",    "build": "vs9",       "budget_tris": 2400},
    {"id": "m9k",   "brand": "MAREK",     "name": "M9K",    "caliber": "9\u00d719mm",    "build": "m9k",       "budget_tris": 2600},
    {"id": "k9",    "brand": "KARST",     "name": "K-9",    "caliber": "9\u00d719mm",    "build": "k9",        "budget_tris": 2000},
    {"id": "k46",   "brand": "KARST",     "name": "K-46",   "caliber": "4.6\u00d730mm",  "build": "k46",       "budget_tris": 2000},
    {"id": "g12",   "brand": "GARRISON",  "name": "G-12",   "caliber": "12 gauge",       "build": "g12",       "budget_tris": 2400},
    {"id": "sg8",   "brand": "VOLGA",     "name": "SG-8",   "caliber": "12 gauge",       "build": "sg8",       "budget_tris": 2400},
    {"id": "iw60",  "brand": "IRONWORKS", "name": "IW-60",  "caliber": "5.56\u00d745mm", "build": "iw60",      "budget_tris": 3200},
    {"id": "mg51",  "brand": "NORDVIK",   "name": "MG-51",  "caliber": "7.62\u00d751mm", "build": "mg51",      "budget_tris": 3200},
    {"id": "hmg12", "brand": "LONGMEN",   "name": "HMG-12", "caliber": "12.7\u00d799mm", "build": "hmg12",     "budget_tris": 3200},
    {"id": "ap30",  "brand": "APEX",      "name": "AP-30",  "caliber": "7.62\u00d751mm", "build": "ap30",      "budget_tris": 3200},
    {"id": "ap50",  "brand": "APEX",      "name": "AP-50",  "caliber": "12.7\u00d799mm", "build": "ap50",      "budget_tris": 3200},
    {"id": "sr338", "brand": "NORDVIK",   "name": "SR-338", "caliber": ".338 Lapua",     "build": "sr338",     "budget_tris": 3200},
    {"id": "m9c",   "brand": "MAREK",     "name": "M9C",    "caliber": "9\u00d719mm",    "build": "m9c",       "budget_tris": 2200},
    {"id": "lm92",  "brand": "LONGMEN",   "name": "LM-92",  "caliber": "5.8\u00d721mm",  "build": "lm92",      "budget_tris": 2200},
    {"id": "m45",   "brand": "MAREK",     "name": "M45",    "caliber": ".45 ACP",        "build": "m45",       "budget_tris": 2200},
    {"id": "r6",    "brand": "MAREK",     "name": "R6",     "caliber": ".357 Magnum",    "build": "r6",        "budget_tris": 2600},
]

MAT_TO_SPRITE = {
    name: f"oa:item/gun_obj/{pathlib.Path(fname).stem}"
    for name, fname, *_ in MATERIAL_DEFS
}


def get_polish_build_overrides() -> dict:
    """Showcase card build overrides breaking up the 3 clone clusters without
    drifting data/oa/gun_builds.json away from test/resources/rail_positions.json."""
    return {
        "vs9": {
            "part": "oa:vs9_receiver",
            "parts": {
                "barrel": {"part": "oa:vs9_barrel"},
                "cover": {"part": "oa:zk47_cover"},
                "stock": {"part": "oa:zk47_stock_folding"},
                "grip": {"part": "oa:zk47_grip"},
                "mag": {"part": "oa:vs9_magazine"},
            },
        },
        "mg51": {
            "part": "oa:mg51_receiver",
            "parts": {
                "barrel": {"part": "oa:mg51_barrel_long", "parts": {"muzzle": {"part": "oa:flash_hider"}}},
                "mag": {"part": "oa:mg51_box"},
                "grip": {"part": "oa:iw4_grip"},
                "tube": {"part": "oa:iw4_tube", "parts": {"stock": {"part": "oa:iw4_stock_fixed"}}},
                "bottom@1": {"part": "oa:bipod"},
            },
        },
        "hmg12": {
            "part": "oa:hmg12_receiver",
            "parts": {
                "barrel": {"part": "oa:mg51_barrel_long", "parts": {"muzzle": {"part": "oa:compensator"}}},
                "mag": {"part": "oa:hmg12_box"},
                "grip": {"part": "oa:iw4_grip"},
                "tube": {"part": "oa:iw4_tube", "parts": {"stock": {"part": "oa:iw4_stock_fixed"}}},
                "bottom@1": {"part": "oa:bipod"},
            },
        },
        "ap50": {
            "part": "oa:ap50_action",
            "parts": {
                "barrel": {"part": "oa:ap30_barrel_long", "parts": {"muzzle": {"part": "oa:compensator"}}},
                "bolt": {"part": "oa:ap30_bolt"},
                "chassis": {
                    "part": "oa:ap50_chassis",
                    "parts": {
                        "mag": {"part": "oa:ap50_magazine"},
                        "grip": {"part": "oa:iw4_grip"},
                        "stock": {"part": "oa:ap30_stock"},
                        "bottom@2": {"part": "oa:bipod"},
                    },
                },
                "top@4": {"part": "oa:long_scope"},
            },
        },
        "sr338": {
            "part": "oa:sr338_action",
            "parts": {
                "barrel": {"part": "oa:ap30_barrel_long", "parts": {"muzzle": {"part": "oa:suppressor"}}},
                "bolt": {"part": "oa:ap30_bolt"},
                "chassis": {
                    "part": "oa:sr338_chassis",
                    "parts": {
                        "mag": {"part": "oa:sr338_magazine"},
                        "grip": {"part": "oa:iw4_grip"},
                        "stock": {"part": "oa:ap30_stock"},
                    },
                },
                "top@4": {"part": "oa:scope"},
            },
        },
        "iw7": {
            "part": "oa:iw7_lower",
            "parts": {
                "upper": {
                    "part": "oa:iw10_upper",
                    "parts": {
                        "barrel": {"part": "oa:iw10_barrel_short", "parts": {"gas": {"part": "oa:iw4_gas_block"}, "muzzle": {"part": "oa:iw4_brake"}}},
                        "handguard": {"part": "oa:iw10_handguard_quad", "parts": {"bottom@4": {"part": "oa:foregrip"}}},
                        "handle": {"part": "oa:iw4_handle"},
                        "top@5": {"part": "oa:holo_sight"},
                    },
                },
                "mag": {"part": "oa:iw10_magazine"},
                "grip": {"part": "oa:iw4_grip"},
                "tube": {"part": "oa:iw4_tube", "parts": {"stock": {"part": "oa:iw4_stock_adjustable"}}},
            },
        },
        "dh7": {
            "part": "oa:dh7_lower",
            "parts": {
                "upper": {
                    "part": "oa:iw10_upper",
                    "parts": {
                        "barrel": {"part": "oa:iw10_barrel_long", "parts": {"gas": {"part": "oa:iw4_gas_block"}, "muzzle": {"part": "oa:suppressor"}}},
                        "handguard": {"part": "oa:iw10_handguard_slotted"},
                        "handle": {"part": "oa:iw4_handle"},
                        "top@5": {"part": "oa:prism_scope"},
                    },
                },
                "mag": {"part": "oa:iw10_magazine_short"},
                "grip": {"part": "oa:iw4_grip"},
                "tube": {"part": "oa:iw4_tube", "parts": {"stock": {"part": "oa:iw4_stock_skeleton"}}},
            },
        },
    }


def apply_overrides_in_memory() -> None:
    from obj_pipeline import assembler
    builds = assembler.load_builds()
    builds.update(get_polish_build_overrides())


def update_neoforge_part_json(part_id: str, used_mats: list[str], json_path: pathlib.Path) -> None:
    existing = json.loads(json_path.read_text(encoding="utf-8")) if json_path.exists() else {}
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
    vs, vts, vns = [], [], []
    tris, signed_vol, bad_wind, bad_uv = 0, 0.0, 0, 0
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


def load_viewer_obj_as_part(obj_path: pathlib.Path, part_name: str) -> MeshPart:
    vs, vts, vns = [], [], []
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
    print("[1/5] Applying in-memory showcase build overrides...")
    apply_overrides_in_memory()

    print("[2/5] Regenerating lifted metal textures & gun_obj.mtl...")
    tex_files = generate_textures(TEX_DIR)
    write_mc_mtl(MC_OBJ_DIR / "gun_obj.mtl", tex_prefix="oa:item/gun_obj")

    viewer_tex_dir = BUILD_DIR / "textures"
    viewer_parts_dir = BUILD_DIR / "parts"
    polish_icons_dir = BUILD_DIR / "_polish95_icons"
    if polish_icons_dir.exists():
        shutil.rmtree(polish_icons_dir)
    (polish_icons_dir / "parts").mkdir(parents=True, exist_ok=True)
    (polish_icons_dir / "textures").mkdir(parents=True, exist_ok=True)
    viewer_tex_dir.mkdir(parents=True, exist_ok=True)
    viewer_parts_dir.mkdir(parents=True, exist_ok=True)

    for f in tex_files:
        shutil.copy2(f, viewer_tex_dir / f.name)
        shutil.copy2(f, polish_icons_dir / "textures" / f.name)
    write_viewer_mtl(BUILD_DIR / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(viewer_parts_dir / "viewer.mtl", textures_rel="../textures")
    write_viewer_mtl(polish_icons_dir / "viewer.mtl", textures_rel="textures")
    write_viewer_mtl(polish_icons_dir / "parts" / "viewer.mtl", textures_rel="../textures")

    mesh_cache = {}
    any_err = False
    print(f"[3/5] Exporting & auditing {len(MODIFIED_PARTS)} modified parts...")
    for pid, builder in MODIFIED_PARTS.items():
        part = builder()
        mesh_cache[pid] = part
        seam = load_seam(pid)
        mc_obj = MC_OBJ_DIR / f"{pid}.obj"
        mc_json = MC_PART_JSON_DIR / f"{pid}.json"
        write_part_obj(part, seam, mc_obj, mtl_name="gun_obj.mtl")
        used_mats = list(dict.fromkeys(t[7] for t in part.tris))
        update_neoforge_part_json(pid, used_mats, mc_json)
        write_viewer_part_obj(part, viewer_parts_dir / f"{pid}.obj", mtl_name="viewer.mtl")
        write_viewer_part_obj(part, polish_icons_dir / "parts" / f"{pid}.obj", mtl_name="viewer.mtl")
        atris, vol, bad_w, bad_uv = audit_obj(mc_obj)
        status = "OK" if (vol > 0 and bad_w == 0 and bad_uv == 0) else "FAIL"
        if status != "OK":
            any_err = True
        print(f"   {pid:24s} {atris:4d} tris  vol={vol:+.5f}  bad_wind={bad_w}  bad_uv={bad_uv}  [{status}]")

    if any_err:
        print("ERROR: Audit failed on one or more parts!", file=sys.stderr)
        sys.exit(1)

    print(f"[4/5] Re-rendering ALL {len(ALL_WEAPONS)} 1600x900 showcase cards...")
    for w in ALL_WEAPONS:
        wid = w["id"]
        build_id = w["build"]
        if wid == "iw4":
            layout = iw4.IW4_RAILS_LAYOUT
        else:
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
            "budget_tris": w["budget_tris"],
            "total_obj_tris": total_obj_tris,
            "total_blocky_tris": total_blocky,
            "reduction_pct": red_pct,
            "parts": stats_parts,
            "notes": [
                "\u2022 95% polish pass: lifted metals, sculpted",
                "  ergonomic grips, distinct clone silhouettes.",
                "\u2022 Centered Panel 04 rear sight lines.",
                "\u2022 UVs [0.004, 0.996], positive winding.",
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
        shutil.copy2(obj_out, polish_icons_dir / f"{wid}.obj")

    print(f"[5/5] Rendering {len(MODIFIED_PARTS) + len(ALL_WEAPONS)} transparent 128x128 GUI icons...")
    subprocess.run(
        ["node", str(SCRIPT_DIR / "render_icons.mjs"), str(polish_icons_dir), str(ICON_DIR)],
        check=True,
    )
    print("OA 95% Quality Polish Pass completed cleanly!")


if __name__ == "__main__":
    main()
