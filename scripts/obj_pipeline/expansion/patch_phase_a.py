import json
import sys
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

from obj_pipeline.expansion import batch_a1, batch_a2, batch_a3, batch_a4, batch_a5
from obj_pipeline.expansion.engine import GUN_PART_DIR, register_gun_batch

all_a = batch_a1.GUNS + batch_a2.GUNS + batch_a3.GUNS + batch_a4.GUNS + batch_a5.GUNS
for g in all_a:
    gid = g["id"]
    pcfg = g["parts"]
    root_pid = next(pid for pid, c in pcfg.items() if c["role"] == "root")
    barrel_pid = next(pid for pid, c in pcfg.items() if c["role"] == "barrel")
    child_slots = [c.get("slot", f"{gid}_{c['role']}") for c in pcfg.values() if c["role"] != "root"]
    rp = GUN_PART_DIR / f"{root_pid}.json"
    rd = json.loads(rp.read_text(encoding="utf-8"))
    rd["encloses"] = child_slots
    rp.write_text(json.dumps(rd, indent=2) + "\n", encoding="utf-8")
    bp = GUN_PART_DIR / f"{barrel_pid}.json"
    bd = json.loads(bp.read_text(encoding="utf-8"))
    sb = bd["solid"][0]
    bd["length"] = round(max(1.0, sb[5] - sb[2]), 3)
    bd["encloses"] = [f"{gid}_mag"]
    bp.write_text(json.dumps(bd, indent=2) + "\n", encoding="utf-8")

print(f"Patched {len(all_a)} Phase A guns with encloses + barrel length!")
register_gun_batch("batch_a5_fix", [g for g in batch_a5.GUNS if g["id"] == "sk762"])
