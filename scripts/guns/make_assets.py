"""Writes everything the mod needs from parts.py: 3D models, icon sheets, item definitions, part data and names.

  python scripts/guns/make_assets.py           # writes
  python scripts/guns/make_assets.py --check   # fails when the files in the mod are not what the script would write
"""
import io
import json
import math
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import os

import addon_content
import armor
import bench
import cartons
import icons
from check import CLIP, LOCAL, exists, legal
import goods
import flat
import grenades
import guide
import melee
import placed
import rounds
import sounds
from draw_colors import PATTERNS
import targets
from draw import CORNERS, FACES, GLOWS, bounds, grown, paint, size
from parts import IR, IR_FLOOD, FACE, PARTS, SAMPLES, fits, places, spin, tree
from stats import FIELD, GUNS, MAGAZINES, REQUIRED, SIGHTS, STATS, TAGS

# Parts that are laid out but have no stats yet stay out of the mod.
for _name in [n for n, p in PARTS.items() if p["slot"] != "item" and n not in STATS]:
    del PARTS[_name]
for _name in [k for k, t in SAMPLES.items() if not exists(t)]:
    del SAMPLES[_name]
_known = {"section", "laser", "item", *PARTS, *(p["slot"] for p in PARTS.values())}
icons.ORDER[:] = [k for k in icons.ORDER if k.split()[-1] in _known]

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "version-26.3/src/main/resources/assets/oa"
DATA = ROOT / "common/src/main/resources/data/oa/gun_part"
OUT = {}
# set by addon.py: the mod whose content alone is written, and where
ADDON = os.environ.get("OA_ADDON_ID")
ONLY = set(addon_content.NEW)


def mine(name):
    return not ADDON or name in ONLY


def oa(name):
    return f"oa:{name}"


def put(path, value):
    small = "models" in path.parts or "items" in path.parts
    OUT[path] = (json.dumps(value, separators=(",", ":") if small else None, indent=None if small else 2, ensure_ascii=False) + "\n").encode()


def picture(path, array):
    f = io.BytesIO()
    Image.fromarray(array).save(f, "PNG", optimize=True)
    OUT[path] = f.getvalue()


def pack(sizes):
    """Shelf packing into a square power of two. sizes: {key: (w, h)}. Returns the side and {key: (x, y)}."""
    side = 32
    while True:
        spots, x, y, row = {}, 0, 0, 0
        for key in sorted(sizes, key=lambda k: (-sizes[k][1], -sizes[k][0], str(k))):
            w, h = sizes[key]
            if x + w > side:
                x, y, row = 0, y + row, 0
            spots[key] = (x, y); x += w; row = max(row, h)
        if y + row <= side and max(w for w, _ in sizes.values()) <= side:
            return side, spots
        side *= 2


def n3(v):
    return [round(float(q), 3) for q in v]


def rotation(rx, ry, rz):
    """What the game does with a display rotation: X, then Y, then Z, applied right to left."""
    def m(a, d):
        c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
        i, j = [(1, 2), (2, 0), (0, 1)][a]
        q = np.eye(3); q[i, i], q[i, j], q[j, i], q[j, j] = c, -s, s, c
        return q
    return m(0, rx) @ m(1, ry) @ m(2, rz)


# where the hand holds each gun, in units from the root's seam
HOLD = {"iw4": (0, -4.6, 4.6), "zk47": (0, -4.2, 6.6), "m9c": (0, -3.2, 2.6), "g12": (0, -2.9, 7.6), "m9k": (0, -3.4, 4.7), "ap30": (0, -4.2, 6.4), "iw10": (0, -4.6, 4.6), "iw60": (0, -3.7, 7.0), "r6": (0, -4.4, 7.2), "lm95": (0, -4.2, 4.9), "dh2": (0, -4.6, 4.6), "lm92": (0, -3.4, 2.8), "sg8": (0, -3.4, 4.6), "k9": (0, -3.8, 2.0), "mg51": (0, -3.6, 5.0), "dh7": (0, -4.6, 4.6), "lm9": (0, -4.2, 4.9)}
# how large it is drawn for others and for the holder; a pistol is held out further
SCALE = {"k9": (.46, .58), "m9c": (.5, .62), "lm92": (.5, .62), "r6": (.5, .62), "m9k": (.44, .56)}
PISTOLS = ("m9c", "r6", "lm92", "m45")
for _new, _like in (("sr338", "ap30"), ("ap50", "ap30"), ("vs9", "zk47"), ("iw7", "iw10"), ("k46", "k9"), ("m45", "m9c"), ("hmg12", "mg51")):
    HOLD[_new] = HOLD[_like]
    if _like in SCALE:
        SCALE[_new] = SCALE[_like]


for _new, _like in addon_content.HELD.items():
    HOLD[_new] = HOLD[_like]
    if _like in SCALE:
        SCALE[_new] = SCALE[_like]


def display(name):
    """How the item sits in each view. The root's own values are used for the whole gun."""
    gun, front = PARTS.get(name, {}).get("gun"), 180 if name in cartons.BOXES or "worn" in PARTS[name] else -90
    worn = PARTS.get(name, {}).get("worn")
    front = 0 if worn == "back" else front  # its pockets are behind
    vest = worn in ("chest", "rig", "top")  # as wide as a body, and seen from the front

    def at(rot, scale, point, shift=(0, 0, 0)):
        t = -(rotation(*rot) @ (np.array(point, float) * scale)) + np.array(shift)
        return {"rotation": list(rot), "translation": n3(t), "scale": [scale] * 3}
    if gun:  # the third person turn undoes the inward turn of the arm in the two-handed hold
        lo, hi = bounds(SAMPLES[gun]); mid = (lo + hi) / 2; hold = HOLD[gun]; long = hi[2] - lo[2]
        third, first = SCALE.get(gun, (.42, .54))
        views = {"thirdperson": at((6, -17, 0), third, hold, (0, -1.1, 1.2) if gun not in PISTOLS else (0, 0, -.4)), "firstperson": at((0, 0, 0), first, hold, (0, 1.2, -1.0)),
                 "ground": at((0, 0, 90), .26 if gun not in PISTOLS else .4, mid, (0, 1, 0)), "fixed": at((0, -90, 0), min(.95, 21.0 / long), mid), "gui": at((25, -50, 0), 14.0 / long, mid)}
    else:
        points = cartons.CORNERS[name] if name in cartons.BOXES else CORNERS[name]; lo, hi = points.min(0), points.max(0); mid = (lo + hi) / 2; k = min(.8, 10 / (hi - lo).max())
        if name in melee.HOLDS:
            turn, first, across, third = melee.HOLDS[name]
            views = {"thirdperson": at(across, third, (0, 0, 0), (0, 0, .4)), "firstperson": at(turn, first, (0, 0, 0), (0, 2.2, 0)), "ground": at((0, 0, 90), min(.5, 12 / (hi - lo).max()), mid, (0, 1, 0)),
                     "fixed": at((45, -90, 0), min(1.2, 19 / (hi - lo).max()), mid), "gui": at((25, -50, 0), k, mid)}
            return {("firstperson_righthand" if v == "firstperson" else "thirdperson_righthand" if v == "thirdperson" else v): q for v, q in views.items()}
        views = {"thirdperson": at((0, 0, 0), min(k, .4), mid, (0, 2, 0)), "firstperson": at((0, 160 if vest else -20, 0), min(k, 4.2 / (hi - lo).max() if name in cartons.BOXES else .34 if vest or worn == "back" else .6), mid, (0, 3, 0)), "ground": at((0, 0, 0), min(k, .4), mid, (0, 1, 0)),
                 "fixed": at((0, front, 0), min(1.2, 16 / (hi - lo).max()), mid), "gui": at((25, -50, 0), k, mid)}
        if name in cartons.BOXES or name == "ammo_box":
            corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
            proj = corners @ rotation(25, -50, 0).T
            span = max(proj[:, 0].max() - proj[:, 0].min(), proj[:, 1].max() - proj[:, 1].min())
            k_gui = round(min(0.62, 10.0 / span), 3)
            views["gui"] = at((25, -50, 0), k_gui, mid)
    return {("firstperson_righthand" if k == "firstperson" else "thirdperson_righthand" if k == "thirdperson" else k): v for k, v in views.items()}


def element(x, seam, spots, unit, texture):
    q = {"from": n3(np.array(x["a"]) + seam), "to": n3(np.array(x["b"]) + seam)}
    assert min(q["from"]) >= -16 and max(q["to"]) <= 32, "outside the model limit"
    if x["rot"]:
        axis, deg, at = x["rot"]
        q["rotation"] = {"origin": n3(np.array(at, float) + seam), "axis": axis, "angle": deg}
    if x["m"] in GLOWS:
        q["light_emission"] = 15
    q["faces"] = {}
    for f in FACES:
        if f != x.get("cut"):
            w, h = size(x, f); u, v = spots[x["m"], w, h]
            q["faces"][f] = {"uv": [round(k * unit, 5) for k in (u, v, u + w, v + h)], "texture": texture}
    return q


def workbench():
    """The bench: a model for each of its two blocks, one for the item, and its block files."""
    name, texture = "gunsmith_workbench", "oa:block/gunsmith_workbench"
    left, right = bench.halves(); whole = grown(bench.boxes())
    side, spots = pack({(x["m"], *size(x, f)): size(x, f) for x in (*left, *right, *whole) for f in FACES})
    sheet = np.zeros((side, side, 4), np.uint8)
    for (m, w, h), (x, y) in spots.items():
        sheet[y:y + h, x:x + w] = paint(m, w, h)
    picture(ASSETS / f"textures/block/{name}.png", sheet)
    for half, e in (("left", left), ("right", right)):
        put(ASSETS / f"models/block/{name}_{half}.json", {"parent": "minecraft:block/block", "textures": {"bench": texture, "particle": texture},
                                                            "elements": [element(x, np.zeros(3), spots, 16 / side, "#bench") for x in e]})
    def at(rot, scale, y=0):
        return {"rotation": rot, "translation": [0, y, 0], "scale": [scale] * 3}
    put(ASSETS / f"models/item/{name}.json", {"parent": "minecraft:block/block", "textures": {"bench": texture, "particle": texture},
        "display": {"gui": at([25, 205, 0], .46, -1.2), "ground": at([0, 0, 0], .22, 2), "fixed": at([0, 180, 0], .45, -1), "thirdperson_righthand": at([75, 45, 0], .28, 2.5),
                    "firstperson_righthand": at([0, 215, 0], .3, 1), "firstperson_lefthand": at([0, 145, 0], .3, 1)},
        "elements": [element(x, np.array([8, 0, 0]), spots, 16 / side, "#bench") for x in whole]})
    put(ASSETS / f"items/{name}.json", {"model": {"type": "minecraft:model", "model": f"oa:item/{name}"}})
    turns = {"north": 0, "east": 90, "south": 180, "west": 270}
    put(ASSETS / f"blockstates/{name}.json", {"variants": {f"facing={d},half={h}": {"model": f"oa:block/{name}_{h}", **({"y": y} if y else {})} for d, y in turns.items() for h in ("left", "right")}})
    data = ROOT / "version-26.3/src/main/resources/data"
    put(data / f"oa/loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "condition": {"type": "minecraft:survives_explosion"}, "entries": [
        {"type": "minecraft:item", "name": oa(name), "condition": {"type": "minecraft:match_block", "blocks": oa(name), "state": {"half": "left"}}}]}], "random_sequence": f"oa:blocks/{name}"})
    put(data / f"oa/recipe/{name}.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": ["IGI", "PPP", "IDI"],
        "key": {"I": "minecraft:iron_ingot", "G": "minecraft:green_carpet", "P": "#minecraft:planks", "D": "minecraft:barrel"}, "result": {"id": oa(name)}})
    put(data / "minecraft/tags/block/mineable/axe.json", {"values": [oa(name)] + [oa(n) for n, t in targets.TARGETS.items() if t[4] == "axe"]})


def firing_range():
    """The targets: a model for each of their two blocks, one for the item, and their block files."""
    data = ROOT / "version-26.3/src/main/resources/data"
    for name, (boxes, _, pattern, key, tool) in targets.TARGETS.items():
        texture, whole = f"oa:block/{name}", grown(boxes()); lower, upper = targets.halves(whole)
        side, spots = pack({(x["m"], *size(x, f)): size(x, f) for x in (*lower, *upper, *whole) for f in FACES})
        sheet = np.zeros((side, side, 4), np.uint8)
        for (m, w, h), (x, y) in spots.items():
            sheet[y:y + h, x:x + w] = paint(m, w, h)
        picture(ASSETS / f"textures/block/{name}.png", sheet)
        for half, e in (("lower", lower), ("upper", upper)):
            put(ASSETS / f"models/block/{name}_{half}.json", {"parent": "minecraft:block/block", "textures": {"target": texture, "particle": texture}, "elements": [element(x, np.zeros(3), spots, 16 / side, "#target") for x in e]})
        def at(rot, scale, y):  # the middle of the target is 8 over the middle of the model
            return {"rotation": rot, "translation": n3(np.array([0, y, 0]) - rotation(*rot) @ np.array([0, 8 * scale, 0])), "scale": [scale] * 3}
        put(ASSETS / f"models/item/{name}.json", {"parent": "minecraft:block/block", "textures": {"target": texture, "particle": texture},
            "display": {"gui": at([25, 205, 0], .46, 0), "ground": at([0, 0, 0], .25, 3), "fixed": at([0, 180, 0], .48, 0), "thirdperson_righthand": at([75, 45, 0], .28, 2.5),
                        "firstperson_righthand": at([0, 215, 0], .3, 3), "firstperson_lefthand": at([0, 145, 0], .3, 3)},
            "elements": [element(x, np.zeros(3), spots, 16 / side, "#target") for x in whole]})
        put(ASSETS / f"items/{name}.json", {"model": {"type": "minecraft:model", "model": f"oa:item/{name}"}})
        turns = {"north": 0, "east": 90, "south": 180, "west": 270}
        put(ASSETS / f"blockstates/{name}.json", {"variants": {f"facing={d},half={h}": {"model": f"oa:block/{name}_{h}", **({"y": y} if y else {})} for d, y in turns.items() for h in ("lower", "upper")}})
        put(data / f"oa/loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "condition": {"type": "minecraft:survives_explosion"}, "entries": [
            {"type": "minecraft:item", "name": oa(name), "condition": {"type": "minecraft:match_block", "blocks": oa(name), "state": {"half": "lower"}}}]}], "random_sequence": f"oa:blocks/{name}"})
        put(data / f"oa/recipe/{name}.json", {"type": "minecraft:crafting_shaped", "category": "misc", "pattern": pattern, "key": key, "result": {"id": oa(name)}})
        if tool != "axe":  # the bench's file has those
            put(data / f"minecraft/tags/block/mineable/{tool}.json", {"values": [oa(name)]})


LANG = {
    "block.oa.gunsmith_workbench": "Gunsmith Workbench", "container.oa.field_strip": "Field Strip", "key.oa.field_strip": "Field Strip", "key.oa.gear": "Worn Gear", "key.oa.goggles": "Night Vision Goggles", "key.oa.headlamp": "Headlamp", "container.oa.gear": "Worn Gear", "gui.oa.plates": "Plates", "gui.oa.backpack": "Backpack", "gui.oa.secure": "Secure Container", "gui.oa.rig": "Rig", "gui.oa.inventory": "Inventory", "gui.oa.stats": "Stats", "gui.oa.helmet": "Helmet", "gui.oa.vest": "Vest", "gui.oa.trousers": "Legs", "gui.oa.boots": "Boots", "gui.oa.hat": "Hat", "gui.oa.eyes": "Eyes", "gui.oa.face": "Face", "gui.oa.top": "Top", "gui.oa.hands": "Hands", **{f"pattern.oa.{k}": t for k, (t, _) in PATTERNS.items()}, "pattern.oa.none": "Original Colors", "key.oa.reload": "Reload", "key.oa.fire_mode": "Fire Mode", "key.oa.lamp": "Light and Laser", "key.oa.strike": "Gun Butt Strike", "key.oa.zero_up": "Sight Distance Up", "key.oa.zero_down": "Sight Distance Down", "key.oa.windage_left": "Windage Left", "key.oa.windage_right": "Windage Right", "key.category.oa.main": "Operator's Armory",
    "key.oa.lean_left": "Lean Left", "key.oa.lean_right": "Lean Right", "key.oa.check": "Check Magazine", "key.oa.grenade": "Quick Grenade", "key.oa.melee": "Quick Melee", "gui.oa.rested": "Rested", **{f"block.oa.{k}": v[1] for k, v in targets.TARGETS.items()},
    "gui.oa.saved": "Saved Builds", "gui.oa.save": "Save", "gui.oa.name": "Name", "gui.oa.refit": "Assemble", "gui.oa.delete": "Delete", "gui.oa.rename": "Rename", "gui.oa.player": "Player",
    "gui.oa.target.damage": "%s: %s damage", "gui.oa.target.distance": "%s m", "gui.oa.target.group": "%s hits within %s cm",
    **{f"zone.oa.{k}": v for k, v in dict(head="Head", face="Face", neck="Neck", chest="Chest", back="Back", sides="Side", groin="Groin", thighs="Thigh", shins="Shin", none="Miss").items()},
    **{f"socket.oa.{k}": v for k, v in dict(upper="Upper Receiver", mag="Magazine", grip="Grip", tube="Buffer Tube", barrel="Barrel", handguard="Handguard", handle="Charging Handle", optic="Optic",
                                             muzzle="Muzzle", gas="Gas Block", top="Top Rail", bottom="Bottom Rail", left="Left Rail", right="Right Rail", rail="Rail", mount_left="Left Mount", mount_right="Right Mount", mount_bottom="Bottom Mount", under="Underbarrel", stock="Stock", gas_tube="Gas Tube", cover="Dust Cover", slide="Slide", shell_tube="Tube Magazine", pump="Pump", side="Side Mount", bolt="Bolt", chassis="Chassis", cylinder="Cylinder", front="Front Plate", back="Back Plate", sides="Side Plates", neck="Neck Guard", shoulders="Shoulder Pads", groin="Groin Guard", mount="Goggles", lamp="Headlamp", ears="Ear Protection", visor="Visor", nape="Neck Flap", thighs="Thigh Guards", knees="Knee Guards", **{f"pouch_{i}": f"Pouch {i}" for i in range(1, 7)}).items()},
    **{f"stat.oa.{k}": v for k, v in dict(ergonomics="Ergonomics", vertical_recoil="Vertical Recoil", horizontal_recoil="Horizontal Recoil", velocity="Velocity", accuracy="Accuracy", weight="Weight", noise="Noise", armor_level="Armor Level", armor="Armor", zone_head="Head", zone_face="Face", zone_neck="Neck", zone_chest="Chest", zone_back="Back", zone_sides="Sides", zone_groin="Groin", zone_thighs="Thighs", zone_shins="Lower Legs", condition="Condition", damage="Damage", penetration="Armor Penetration", recoil="Recoil", heat="Heat", wear="Wear", fuse="Fuse", radius="Radius", duration="Duration", heavy="Heavy Hit", behind="From Behind", stun="Stun").items()},
    **{f"mode.oa.{k}": v for k, v in dict(auto="Auto", burst="Burst", semi="Semi", pump="Pump", bolt="Bolt", double="Double Action").items()}, **{f"jam.oa.{k}": v for k, v in dict(misfire="Misfire", stovepipe="Stovepipe", double_feed="Double Feed").items()},
    **{f"subtitles.oa.{k}": v[3] for k, v in sounds.SOUNDS.items()}, "death.attack.oa.bullet": "%1$s was shot by %2$s", "death.attack.oa.bullet.item": "%1$s was shot by %2$s using %3$s", "death.attack.oa.grenade": "%1$s was blown up by %2$s", "death.attack.oa.grenade.item": "%1$s was blown up by %2$s using %3$s", "entity.oa.grenade": "Grenade",
    "gui.oa.condition": "%s%%", "gui.oa.build": "Build", "gui.oa.craft": "Craft", "gui.oa.make": "Make", "gui.oa.make_all": "Make All", "gui.oa.guide": "Operator's Armory Guide", "gui.oa.previous": "Previous", "gui.oa.next": "Next", "gui.oa.missing_part": "No %s",
    "gui.oa.velocity": "%s m/s", "gui.oa.accuracy": "%s MOA", "gui.oa.weight": "%s kg", "gui.oa.noise": "%s blocks", "gui.oa.missing": "Missing", "gui.oa.remove": "Remove", "gui.oa.empty": "Empty", "gui.oa.impact": "Impact"}


def held(size):
    """A flat item's usual places in the hand and on the ground, smaller."""
    def at(turn, move, scale):
        return {"rotation": turn, "translation": move, "scale": [round(scale * size, 3)] * 3}
    return {"ground": at([0, 0, 0], [0, 2, 0], .5), "thirdperson_righthand": at([0, 0, 0], [0, 3, 1], .55), "firstperson_righthand": at([0, -90, 25], [1.13, 3.2, 1.13], .68)}


_REPARENT = {
    "tactical_gloves": {"right_arm": "right_forearm", "left_arm": "left_forearm"},
    "combat_boots": {"right_leg": "right_shin", "left_leg": "left_shin"},
    "knee_guards": {"right_leg": "right_shin", "left_leg": "left_shin"},
}
_SPLIT_CUT = {
    "combat_shirt": ("arm", "forearm", 18),
    "field_jacket": ("arm", "forearm", 18),
    "combat_trousers": ("leg", "shin", 6),
    "juggernaut_trousers": ("leg", "shin", 6),
}


def split_limbs(name, elements):
    """Returns worn limb-bone elements with elbow (y=18) / knee (y=6) splits and clean reparenting."""
    whole = name.removesuffix("_live")
    if whole in _REPARENT:
        remap = _REPARENT[whole]
        return [dict(x, bone=remap.get(x["bone"], x["bone"])) if "bone" in x else x for x in elements]
    if whole not in _SPLIT_CUT:
        return elements
    upper, lower, abs_cut = _SPLIT_CUT[whole]
    cut = abs_cut - armor.MIDDLE.get(PARTS[whole].get("worn", ""), 0)
    out = []
    for x in elements:
        bone = x.get("bone", "")
        if not bone.endswith("_" + upper):
            out.append(x)
            continue
        side = bone[: -len(upper)]
        y0, y1 = x["a"][1], x["b"][1]
        if y1 <= cut:
            out.append(dict(x, bone=side + lower))
        elif y0 >= cut:
            out.append(x)
        else:
            out.append(dict(x, a=(x["a"][0], cut, x["a"][2]), bone=side + upper))
            out.append(dict(x, b=(x["b"][0], cut, x["b"][2]), bone=side + lower))
    return out


def limb_bones(name):
    raw = PARTS.get(name, {"boxes": ()})["boxes"]
    split = split_limbs(name, raw)
    return list(dict.fromkeys(x["bone"] for x in split if "bone" in x))


def models():
    """One model per part. Guns are painted into one texture, the boxes of rounds into another, armor and clothing into a third that also comes in every pattern. Returns where each part's seam is inside its model."""
    boxes = {**{n: grown(n) for n in PARTS}, **{f"{n}_live": grown(e) for n, e in grenades.LIVE.items()}}
    worn_split = {n: split_limbs(n, e) for n, e in boxes.items() if "armor" in PARTS.get(n, {})}
    seams = {}
    for texture, mine_ in (("parts", {n: e for n, e in boxes.items() if "armor" not in PARTS.get(n, {})}), ("cloth", {n: e for n, e in boxes.items() if "armor" in PARTS.get(n, {})}), ("cartons", {n: grown(e) for n, e in cartons.BOXES.items()})):
        painted = {n: e for n, e in mine_.items() if mine(n.removesuffix("_live"))}
        all_boxes = [x for e in painted.values() for x in e]
        if texture == "cloth":
            all_boxes += [x for n in painted for x in worn_split[n] if "bone" in x]
        patches = {(x["m"], *size(x, f)): None for x in all_boxes for f in FACES} or {("gun", 1, 1): None}
        side, spots = pack({k: k[1:] for k in patches})
        for colors in (None, *(PATTERNS if texture == "cloth" else ())):
            sheet = np.zeros((side, side, 4), np.uint8)
            for (m, w, h), (x, y) in spots.items():
                sheet[y:y + h, x:x + w] = paint(m, w, h, colors)
            picture(ASSETS / f"textures/item/part/{texture}{'_' + colors if colors else ''}.png", sheet)
        unit, skin = 16 / side, {"parts": f"oa:item/part/{texture}", "particle": f"oa:item/part/{texture}"}
        for name, e in mine_.items():
            whole = name.removesuffix("_live")
            points = cartons.CORNERS[whole] if whole in cartons.BOXES else CORNERS[whole]; lo, hi = points.min(0), points.max(0)
            seam = np.round(8 - (lo + hi) / 2, 2)  # a model may only reach from -16 to 32
            seams[name] = n3(seam)
            if name not in painted:
                continue
            out = [element(x, seam, spots, unit, "#parts") for x in e]
            bone_e = worn_split[name] if texture == "cloth" else e
            for bone in dict.fromkeys(x["bone"] for x in bone_e if "bone" in x):  # armor on limbs is worn in pieces
                put(ASSETS / f"models/item/part/{name}_{bone}.json", {"textures": skin, "elements": [element(dict(x, rot=None) if "clothes" in PARTS[whole] and bone.endswith(("_arm", "_forearm")) else x, seam, spots, unit, "#parts") for x in bone_e if x.get("bone") == bone]})
            put(ASSETS / f"models/item/part/{name}.json", {"textures": skin, "display": display(whole), "elements": out})
    return seams


def glyph(draw):
    """What Barely Core has no glyph for, white like Core's, which the theme colors."""
    k = 8
    big = Image.new("L", (32 * k, 32 * k)); pen = ImageDraw.Draw(big)
    draw(lambda x0, y0, x1, y1, c=255: pen.rectangle((x0 * k, y0 * k, x1 * k - 1, y1 * k - 1), fill=c), lambda *points: pen.polygon([(x * k, y * k) for x, y in points], fill=255))
    out = np.full((32, 32, 4), 255, np.uint8); out[..., 3] = np.asarray(big.resize((32, 32), Image.BOX))
    return out


def rig(box, _):
    for x in (6, 21):  # shoulder straps
        box(x, 2, x + 5, 15)
    box(3, 14, 29, 29); box(3, 17, 29, 18, 0)
    for x in (10, 21):  # three pockets
        box(x, 18, x + 1, 29, 0)


def glove(box, polygon):
    for x, top in ((9, 6), (13, 4), (17, 4), (21, 6)):  # fingers
        box(x, top, x + 3, 16)
    box(9, 15, 24, 23); polygon((3, 14), (6, 12), (10, 17), (10, 22))  # palm and thumb
    box(10, 25, 23, 29)  # cuff


def views(put, picture):
    """The pictures of night and thermal devices, and the dark edges of what is looked through."""
    def optic(low, mid, high, grain, bloom, pixel=1.0, soft=0.0, eye=0.0, other=0.0, invert=0.0):
        """pixel: how coarse; soft: blur toward the edges; eye and other: the radius of the one eye and how bright the other's view stays outside it."""
        values = [{"name": n, "type": "vec4", "value": [*v, 1.0]} for n, v in (("Low", low), ("Mid", mid), ("High", high))]
        values.append({"name": "Grain", "type": "vec4", "value": [grain, bloom, pixel, soft]})
        values.append({"name": "Side", "type": "vec4", "value": [eye, other, invert, 0.0]})
        picked = {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "oa:post/optic", "inputs": [{"sampler_name": "In", "target": "minecraft:main"}], "output": "swap", "uniforms": {"OpticConfig": values}}
        copy = {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "minecraft:post/blit", "inputs": [{"sampler_name": "In", "target": "swap"}], "output": "minecraft:main", "uniforms": {"BlitConfig": [{"name": "ColorModulate", "type": "vec4", "value": [1.0, 1.0, 1.0, 1.0]}]}}
        return {"targets": {"swap": {}}, "passes": [picked, copy]}

    for name, look in (
            # one tube: bright green, grainy, whites out easily, the other eye keeps its own dim view
            ("night_mono", dict(low=(0, .04, .01), mid=(.1, .66, .16), high=(.8, 1, .75), grain=.17, bloom=1.5, eye=.36, other=.22)),
            ("night_vision", dict(low=(.01, .04, .01), mid=(.24, .55, .2), high=(.85, 1, .78), grain=.11, bloom=1.0)),
            # four tubes: white, wide and clean, soft toward the edges
            ("night_white", dict(low=(.01, .02, .05), mid=(.4, .49, .6), high=(.95, .98, 1), grain=.06, bloom=1.2, soft=1.0)),
            ("thermal", dict(low=(.03, .03, .03), mid=(.33, .33, .35), high=(1, 1, 1), grain=.04, bloom=0.0, pixel=3.0)),
            ("fused", dict(low=(.01, .03, .05), mid=(.24, .53, .56), high=(.88, 1, .97), grain=.05, bloom=.5)),
            ("enhanced", dict(low=(.03, .02, .0), mid=(.55, .46, .2), high=(1, .96, .75), grain=.08, bloom=.35)),
            ("night_sight", dict(low=(.02, .03, .0), mid=(.34, .5, .08), high=(.95, 1, .6), grain=.15, bloom=2.2)),
            ("thermal_clip", dict(low=(.04, .04, .04), mid=(.55, .55, .56), high=(.96, .96, .96), grain=.05, bloom=0.0, pixel=2.0, invert=1.0)),
            ("thermal_sight", dict(low=(.04, 0, .14), mid=(.72, .13, .36), high=(1, .92, .4), grain=.04, bloom=0.0))):
        put(ASSETS / f"post_effect/{name}.json", optic(**look))
    # every mask is as high as the screen and wider than any screen: distances are in screen heights, so round stays round
    wide, high = 1280, 512
    y, x = np.mgrid[0:high, 0:wide]
    px, py = (x + .5 - wide / 2) / high, (y + .5 - high / 2) / high

    def circles(*at):
        return np.min([np.hypot(px - cx, py) - r for cx, r in at], axis=0)

    def mask(name, outside, alpha=1.0, soft=.04, color=(0, 0, 0), marks=None):
        out = np.zeros((high, wide, 4), np.uint8)
        out[..., :3] = color
        out[..., 3] = np.clip((outside + soft * .75) / soft, 0, 1) * alpha * 255
        if marks is not None:
            out[marks] = (20, 20, 24, 220)
        picture(ASSETS / f"textures/gui/view/{name}.png", out)

    ring = circles((0, .36))
    mask("mono", .012 - np.abs(ring), alpha=.95, soft=.012)
    mask("enhanced", circles((-.17, .4), (.17, .4)), soft=.02)
    mask("thermal_clip", np.maximum(np.abs(px) - .42, np.abs(py) - .42), soft=.015)
    mask("dual", circles((-.19, .43), (.19, .43)))
    mask("quad", circles((-.5, .37), (-.21, .45), (.21, .45), (.5, .37)))
    mask("fused", circles((-.3, .47), (.3, .47)))
    mask("thermal", np.maximum(np.abs(px) - .6, np.abs(py) - .41), soft=.015)
    mask("clip", circles((0, .46)), soft=.02)
    ring = circles((0, .47))
    mask("rangefinder", ring, soft=.02, marks=(ring < -.02) & (((np.abs(np.abs(px) - .03) < .014) & (np.abs(py) < .002)) | ((np.abs(np.abs(py) - .03) < .014) & (np.abs(px) < .002))))
    mask("gas_mask", circles((-.34, .55), (.34, .55)), alpha=.82, soft=.3, color=(6, 8, 6))
    mask("visor", np.hypot(px / 1.9, py) - .5, alpha=.4, soft=.25)


def scope(n=512):
    """What is seen through a scope: a round window in black, thin crossed hairs and range marks."""
    y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
    r = np.hypot(x, y) / (n / 2)
    out = np.zeros((n, n, 4), np.uint8)
    out[..., 3] = np.clip((r - .9) / .04, 0, 1) ** 1.5 * 255
    out[r > .94] = (0, 0, 0, 255)
    dark = lambda at: out.__setitem__(at & (r < .94), (8, 8, 10, 235))
    dark((np.abs(x) < 1) & (np.abs(y) > 5)); dark((np.abs(y) < 1) & (np.abs(x) > 5))
    dark((np.abs(x) < 2.6) & (np.abs(y) > n * .3)); dark((np.abs(y) < 2.6) & (np.abs(x) > n * .3))
    for i in range(1, 5):
        d = i * n * .055
        dark((np.abs(y - d) < 1) & (np.abs(x) < (9 if i % 2 == 0 else 5))); dark((np.abs(np.abs(x) - d) < 1) & (np.abs(y) < (9 if i % 2 == 0 else 5)))
    out[(np.abs(x) < 1.2) & (np.abs(y) < 1.2)] = (226, 48, 34, 255)
    return out


def reachable(root):
    """Every part that can end up on a gun, with every way it can be turned."""
    found, todo = [], [(root, 0)]
    while todo:
        n, roll = todo.pop(0)
        if (n, roll) not in found:
            found.append((n, roll))
            todo += dict.fromkeys((c, (roll + spin(n, k, c)) % 360) for k in places(n) for c in PARTS if fits(n, k, c, roll))
    return found


def turned_name(n, roll):
    return f"{oa(n)}/{roll}" if roll else oa(n)


def sheet(job):
    """All sprites of one gun (or of the loose parts) at one size. A gun's sprites come as a fill and an outline
    behind it, so a whole gun gets one outline; a loose part is one picture. Each picture is one flat face of the sheet's model."""
    gun, px, trees = job
    alone, camo = gun in ("loose", "clothes"), {}
    if alone:
        zoom = {(n, 0): icons.fit_alone(n, px) for n in PARTS if ("clothes" in PARTS[n]) == (gun == "clothes") and mine(n)}
    else:
        sc, root = icons.fit(trees, px)
        zoom = {n: (sc, root) for n in reachable(trees[0][0])}
    made = {}
    worn = trees and "worn" in PARTS[trees[0][0]]
    if worn:  # a part sits inside another, so each has a sprite for each place, of what is seen of it there
        zoom = {n: v for n, v in zoom.items() if n[0] == trees[0][0]}
        for n in [n for n, _ in reachable(trees[0][0])]:
            for k in places(n):
                for c in PARTS:
                    if fits(n, k, c, 0) and (picture := icons.seen(n, k, c, sc, True)):
                        fill = np.pad(picture[0], ((1, 1), (1, 1), (0, 0))); line = np.zeros_like(fill); line[icons.dilate(fill[..., 3] > 0)] = icons.OUTLINE
                        name = (f"{n}/{k}/{oa(c)}", 0)
                        zoom[name], made[name, 0], made[name, 1] = (sc, root), (fill, picture[1]), (line, picture[1])
                        camo[name] = picture
    if gun == "loose":
        for n, picture in ((n, p) for n, p in rounds.PICTURES.items() if mine(n)):
            zoom[n, 0], made[(n, 0), 0] = (0, (0, 0)), (flat.scaled(picture, px), (-1, -1))
    for n, (sc, _) in zoom.items():
        if (n, 0) in made:
            continue
        s, o = icons.sprite(n[0], sc, n[1], alone)
        if worn or gun == "clothes":
            camo[n] = icons.tones(n[0], sc)
        fill = np.pad(s, ((1, 1), (1, 1), (0, 0))); line = np.zeros_like(fill); line[icons.dilate(fill[..., 3] > 0)] = icons.OUTLINE
        if alone:
            made[n, 0] = np.where(fill[..., 3:] > 0, fill, line), o
        else:
            made[n, 0], made[n, 1] = (fill, o), (line, o)
    for n, (_, o, tone, gray) in camo.items():  # the same picture in pieces: what keeps its color, and what the game gives each color of a pattern
        fill, tone = made[n, 0][0].copy(), np.pad(tone, 1, constant_values=-1)
        gray = np.pad(gray, 1)
        for i in range(3):
            if (tone == i).any():
                piece = np.zeros_like(fill); piece[tone == i, :3] = gray[tone == i, None]; piece[tone == i, 3] = 255
                made[n, 3 + i] = piece, o
        fill[tone >= 0] = 0
        made[n, 2] = fill, o
    if not made:  # an add-on with nothing of this kind
        return gun, px, None, [], {}, {}
    side, spots = pack({k: (v[0].shape[1], v[0].shape[0]) for k, v in made.items()})
    image, unit, elements = np.zeros((side, side, 4), np.uint8), 16 / side, []
    faces, colored = {}, {}
    for n in zoom:
        for layer in range(6):
            if (n, layer) not in made:
                continue
            for group in ([faces] if layer == 0 else [faces, colored] if layer == 1 else [colored]):
                if group is faces or n in camo:
                    group.setdefault(turned_name(*n), []).append(len(elements))
            a, o = made[n, layer]; h, w = a.shape[:2]; x, y = spots[n, layer]
            image[y:y + h, x:x + w] = a
            left, top, k = 8 - (o[0] + 1) * 16 / px, 8 + (o[1] + 1) * 16 / px, 16 / px
            z = 8 + (.05 * (1 + (icons.order(*n) if n[0] in PARTS else 25 + icons.nearness(*n[0].split("/")[:2]))) if layer != 1 and not alone else 0)
            assert -16 <= min(left, top - h * k) and max(left + w * k, top) <= 32, f"{n} is too far from its origin for an icon"
            elements.append({"from": [left, top - h * k, z], "to": [left + w * k, top, z], "faces": {"south": {"uv": [x * unit, y * unit, (x + w) * unit, (y + h) * unit], "texture": "#sprites", **({"tintindex": layer - 3} if layer > 2 else {})}}})
    info = {"px": px, "sheet": f"oa:item/icon/{gun}_{px}", "sprites": faces, **({"colored": colored} if colored else {})}
    if not alone:
        sockets, nudges = {}, {}
        for n, roll in reachable(trees[0][0]):
            for k in places(n):
                sockets.setdefault(turned_name(n, roll), {})[k] = icons.step(n, k, sc, roll)
                for c in PARTS:
                    if fits(n, k, c, roll) and (m := icons.nudge(n, k, c, sc, roll)) != (0, 0):
                        nudges[f"{turned_name(n, roll)}/{k}/{oa(c)}"] = m
        info |= {"at": root, "sockets": sockets, "nudges": nudges}
    return gun, px, image, elements, info, {n: r for (n, _), (_, r) in zoom.items()}


PICTURES = ASSETS / "textures/gui/guide"


def addon_files():
    """The rest of another mod's files, and everything moved under its own name."""
    data = ROOT / "version-26.3/src/main/resources/data"
    def saved(t):
        return {"part": oa(t[0]), **({"parts": {k: saved(c) for k, c in t[1].items()}} if t[1] else {})}
    loose = [n for n in rounds.ROUNDS if mine(n)]
    for n in loose:
        put(DATA.parent / f"round/{n}.json", {"caliber": rounds.ROUNDS[n][0], **rounds.ROUNDS[n][1]})
    put(DATA.parent / "oa_content.json", {"parts": [oa(n) for n in PARTS if mine(n)], "rounds": [oa(n) for n in loose],
        "builds": {k: saved(t) for k, t in addon_content.BUILDS.items()}, "armor": {k: saved(t) for k, t in addon_content.ARMORS.items()}})
    for n, (count, cost) in goods.RECIPES.items():
        if mine(n):
            put(data / f"oa/recipe/gunsmithing/{n}.json", {"type": "oa:gunsmithing", "ingredients": [{"item": k, "count": v} for k, v in cost.items()], "result": {"id": oa(n), **({"count": count} if count > 1 else {})}})
    put(ASSETS / "lang/en_us.json", {**{f"item.oa.{n}": p["title"] for n, p in PARTS.items() if mine(n)}, **{f"item.oa.{n}": t for n, t in rounds.TITLES.items() if mine(n)}, **{f"gun.oa.{p['gun']}": p["gun_title"] for n, p in PARTS.items() if mine(n) and "gun" in p}})
    names = "|".join(sorted(map(re.escape, ONLY), key=len, reverse=True))
    ids = re.compile(rf'oa:(item/icon/|item/(?:part|flat)/(?=(?:parts|cloth|cartons)(?:_[a-z0-9_]+)?"|(?:{names})(?:_[a-z_]+)?")|(?=(?:{names})["/]))')
    out = Path(os.environ["OA_ADDON_OUT"])
    # the workbench, the targets and their tags are the mod's own
    ours = [ASSETS / "items", ASSETS / "models/item", ASSETS / "textures/item", ASSETS / "lang", DATA, DATA.parent / "round", DATA.parent / "oa_content.json", data / "oa/recipe/gunsmithing"]
    wanted = {f: v for f, v in OUT.items() if any(f.is_relative_to(d) for d in ours) and f.stem not in ("gunsmith_workbench", *targets.TARGETS)}
    for f, value in wanted.items():
        if f.suffix == ".json":
            value = ids.sub(rf"{ADDON}:\1", value.decode()).replace("item.oa.", f"item.{ADDON}.").encode()
        to = out / "assets" / ADDON / f.relative_to(ASSETS) if f.is_relative_to(ASSETS) else out / "data" / ADDON / f.relative_to(DATA.parent if f.is_relative_to(DATA.parent) else data / "oa")
        to.parent.mkdir(parents=True, exist_ok=True)
        to.write_bytes(value)
    print(f"{len(wanted)} files written for {ADDON}")


def main():
    with ProcessPoolExecutor(8) as ex:
        guns = icons.by_gun(ex)
        if ADDON:
            guns = {g: trees for g, trees in guns.items() if trees[0][0] in ONLY}
        roots = {trees[0][0]: g for g, trees in guns.items()}
        rails = [ex.submit(legal, t) for t in SAMPLES.values()]
        slow = sorted(((g, px, t) for px in icons.SIZES for g, t in (*guns.items(), ("loose", []), ("clothes", []))), key=lambda j: -(len(j[2]) + 200 * j[1] * (j[0] == "loose")))  # the longest first
        drawing = [ex.submit(sheet, j) for j in slow]
        seams = models(); workbench(); firing_range()
        done = sorted((f.result() for f in drawing if f.result()[2] is not None), key=lambda d: (d[1], [*guns, "loose", "clothes"].index(d[0])))
        rails = dict(zip(SAMPLES, [f.result() for f in rails]))
    def model(n):
        bones = limb_bones(n)
        return {"model": f"oa:item/part/{n}", "seam": seams[n], **({"bones": {k: f"oa:item/part/{n}_{k}" for k in bones}} if bones else {})}
    for gun, px, image, elements, _, _ in done:
        picture(ASSETS / f"textures/item/icon/{gun}_{px}.png", image)
        put(ASSETS / f"models/item/icon/{gun}_{px}.json", {"gui_light": "front", "textures": {"sprites": f"oa:item/icon/{gun}_{px}", "particle": f"oa:item/icon/{gun}_{px}"}, "elements": elements})
    for n, p in ((n, p) for n, p in PARTS.items() if mine(n)):
        show = list(dict.fromkeys(q for q, _ in reachable(n))) if n in roots else [n]
        group = "clothes" if "clothes" in p else "loose"
        pictures = {"alone": [d[4] | {"at": d[5][n], **{k: {oa(n): d[4][k][oa(n)]} for k in ("sprites", "colored") if k in d[4]}} for d in done if d[0] == group]}
        if n in roots:
            pictures["icons"] = [d[4] for d in done if d[0] == roots[n]]
        whole = {"type": "oa:assembled", "root": oa(n), "parts": {oa(q): model(q) for q in show}, **({"patterns": "oa:item/part/cloth"} if "worn" in p else {}), **pictures}
        if n in grenades.LIVE:
            whole = {"type": "minecraft:condition", "property": "minecraft:has_component", "component": "oa:pulled", "on_true": whole | {"parts": {oa(n): model(f"{n}_live")}}, "on_false": whole}
        put(ASSETS / f"items/{n}.json", {"model": whole})
        if p["slot"] == "item":
            continue
        data = {"slots": list(p["fits"]), "sockets": {k: {"at": n3(at), "accepts": kind, **({"covers": list(p["covers"][k])} if k in p.get("covers", {}) else {}), **({"required": True} if k in REQUIRED.get(n, ()) else {}), **({"field_strip": True} if kind in FIELD else {})} for k, (at, kind) in p["sockets"].items()}}
        if p["rails"]:
            data["rails"] = {k: {"at": n3(r["at"]), "accepts": r["kind"], "faces": r["face"], "count": r["count"], "pitch": r["pitch"], **({"field_strip": True} if r["kind"] in FIELD else {})} for k, r in p["rails"].items()}
        if "mount" in p:
            data["clamp"] = {"faces": p["mount"], "from": p["grip"][0], "to": p["grip"][1]}
        if "encloses" in p:
            data["encloses"] = list(p["encloses"])
        for k in ("gun", "length"):
            if k in p:
                data[k] = round(p[k], 3) if k == "length" else p[k]
        data["solid"] = [n3((*lo, *hi)) for lo, hi in LOCAL[n]]
        data["stats"] = dict(STATS[n])
        if n in GUNS:
            data["caliber"], data["modes"], *numbers = GUNS[n]
            data["stats"] |= dict(zip(("reload", "durability", "reliability", "cycle"), numbers))
            first = display(n)["firstperson_righthand"]
            third = display(n)["thirdperson_righthand"]
            data["view"] = {"at": first["translation"], "scale": first["scale"][0], "third": {"at": third["translation"], "scale": third["scale"][0]}}
        if n in MAGAZINES:
            data["caliber"], data["capacity"] = MAGAZINES[n]
        if n in SIGHTS or "aim" in p:
            data["sight"] = {"at": n3(SIGHTS.get(n) or p["aim"]), **({"zoom": p["zoom"]} if "zoom" in p else {})}
        if "beam" in p:
            lens = next(x for x in p["boxes"] if x["m"].startswith("beam_") or p["beam"] in (IR, IR_FLOOD) and x["m"] == "lens")
            data["beam"] = {"at": n3([(lens["a"][0] + lens["b"][0]) / 2, (lens["a"][1] + lens["b"][1]) / 2, lens["a"][2]]), "color": p["beam"]}
        if "worn" in p:
            data["worn"] = p["worn"]
        if n in armor.GUARDS:
            data["guard"] = dict(zip(("level", "zones", "durability"), armor.GUARDS[n]))
        if n in TAGS:
            data["tags"] = list(TAGS[n])
        put(DATA / f"{n}.json", data)
    for n, image in ((n, p) for n, p in rounds.PICTURES.items() if mine(n)):
        # sharp at every size in a slot. Everywhere else a round is an ordinary flat item and a box is a model
        slot = {"type": "oa:assembled", "root": oa(n), "parts": {}, "alone": [d[4] | {"at": (0, 0), "sprites": {oa(n): d[4]["sprites"][oa(n)]}} for d in done if d[0] == "loose"]}
        solid = n in cartons.BOXES
        if not solid:
            picture(ASSETS / f"textures/item/flat/{n}.png", image)
            put(ASSETS / f"models/item/flat/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"oa:item/flat/{n}"}, "display": held(.5)})
        put(ASSETS / f"items/{n}.json", {"model": {"type": "minecraft:select", "property": "minecraft:display_context", "cases": [{"when": "gui", "model": slot}], "fallback": {"type": "minecraft:model", "model": f"oa:item/{'part' if solid else 'flat'}/{n}"}}})
    if ADDON:
        return addon_files()
    put(DATA.parent / "placed.json", {"items": {oa(n): v for n, v in placed.placed().items()}})
    put(DATA.parent / "gun_parts.json", {"parts": [oa(n) for n in PARTS if PARTS[n]["slot"] != "item"], "touch": CLIP})
    def saved(t):
        return {"part": oa(t[0]), **({"parts": {k: saved(c) for k, c in t[1].items()}} if t[1] else {})}
    put(DATA.parent / "gun_builds.json", {"builds": {k: saved(t) for k, t in SAMPLES.items()}, "armor": {k: saved(t) for k, t in armor.ARMORS.items()}})
    for n, (caliber, numbers) in rounds.ROUNDS.items():
        put(DATA.parent / f"round/{n}.json", {"caliber": caliber, **numbers})
    put(DATA.parent / "rounds.json", {"rounds": [oa(n) for n in rounds.ROUNDS]})
    for n, numbers in grenades.GRENADES.items():
        put(DATA.parent / f"grenade/{n}.json", numbers)
    put(DATA.parent / "grenades.json", {"grenades": [oa(n) for n in grenades.GRENADES]})
    for n, numbers in melee.MELEE.items():
        put(DATA.parent / f"melee/{n}.json", numbers)
    put(DATA.parent / "melees.json", {"melee": [oa(n) for n in melee.MELEE]})
    data = ROOT / "version-26.3/src/main/resources/data"
    for tag, names in melee.TAGS.items():
        put(data / f"minecraft/tags/item/{tag}.json", {"values": [oa(n) for n in names]})
    put(data / "oa/tags/item/not_in_secure_containers.json", {"values": ["#minecraft:enchantable/weapon", "#minecraft:enchantable/bow", "#minecraft:enchantable/crossbow", "#minecraft:enchantable/trident", "#minecraft:enchantable/mace", "#minecraft:enchantable/armor", "minecraft:elytra", "#minecraft:shulker_boxes", "#minecraft:bundles"]})
    put(data / "oa/tags/block/pried_open.json", {"values": ["#minecraft:doors", "#minecraft:trapdoors", "#minecraft:fence_gates"]})
    put(data / "oa/tags/block/breached.json", {"values": ["#oa:pried_open", "#oa:fragile"]})
    for n, (count, cost) in goods.RECIPES.items():
        put(data / f"oa/recipe/gunsmithing/{n}.json", {"type": "oa:gunsmithing", "ingredients": [{"item": k, "count": v} for k, v in cost.items()], "result": {"id": oa(n), **({"count": count} if count > 1 else {})}})
    missing = [n for n in (*PARTS, *rounds.TITLES) if n not in goods.RECIPES and n != "guide_book"]
    assert not missing, missing
    put(data / "oa/recipe/guide_book.json", {"type": "minecraft:crafting_shapeless", "category": "misc", "ingredients": ["minecraft:book", "minecraft:gunpowder"], "result": {"id": "oa:guide_book"}})
    put(data / "oa/loot_table/chests/armory.json", goods.loot(saved, SAMPLES))
    for chest, chance in goods.LOOT_CHESTS.items():
        put(data / f"oa/loot_table/extra/{chest}.json", {"type": "minecraft:chest", "pools": [{"rolls": 1, "condition": {"type": "minecraft:all_of", "terms": [{"type": "oa:loot_enabled"}, {"type": "minecraft:random_chance", "chance": chance}]},
            "entries": [{"type": "minecraft:loot_table", "value": "oa:chests/armory"}]}], "random_sequence": f"oa:extra/{chest}"})
    blocks = []
    for n in ("gunsmith_workbench", *targets.TARGETS):
        grid = json.loads(OUT[data / f"oa/recipe/{n}.json"])
        blocks.append((n, 1, [("", 0) if c == " " else (grid["key"][c], 1) for row in grid["pattern"] for c in row.ljust(3)]))
    put(ASSETS / "guide.json", guide.book(blocks))
    put(ASSETS / "sounds.json", sounds.index(ASSETS / "sounds"))
    picture(ASSETS / "textures/gui/scope.png", scope())
    views(put, picture)
    put(DATA.parent / "patterns.json", {"patterns": [{"name": k, "colors": [r << 16 | g << 8 | b for r, g, b in v]} for k, (_, v) in PATTERNS.items()]})
    picture(ASSETS / "textures/gui/glyph/glove.png", glyph(glove))
    picture(ASSETS / "textures/gui/glyph/rig.png", glyph(rig))
    put(ASSETS / "equipment/worn.json", {"layers": {"wolf_body": [{"texture": "minecraft:armadillo_scute"}]}})  # ArmorLayer.java draws it instead; the game wants some layer, and no wolf wears this
    # Cases.java colors it
    picture(ASSETS / "textures/misc/white.png", np.full((4, 4, 4), 255, np.uint8))
    put(DATA.parent / "loot_chests.json", {"chests": list(goods.LOOT_CHESTS)})
    put(data / "oa/damage_type/bullet.json", {"exhaustion": .1, "message_id": "oa.bullet", "scaling": "when_caused_by_living_non_player"})
    put(data / "oa/damage_type/grenade.json", {"exhaustion": .1, "message_id": "oa.grenade", "scaling": "when_caused_by_living_non_player"})
    for tag in ("bypasses_cooldown", "is_explosion", "no_knockback"):
        put(data / f"minecraft/tags/damage_type/{tag}.json", {"values": ["oa:bullet", "oa:grenade"] if tag != "is_explosion" else ["oa:grenade"]})
    put(data / "oa/tags/block/fragile.json", {"values": ["#c:glass_blocks", "#c:glass_panes", "#minecraft:flowers", "#minecraft:flower_pots", "#minecraft:candles", "#minecraft:saplings", "minecraft:short_grass",
        "minecraft:tall_grass", "minecraft:fern", "minecraft:large_fern", "minecraft:vine", "minecraft:cobweb", "minecraft:decorated_pot", "minecraft:lantern", "minecraft:soul_lantern"]})
    # what bullets go through; tags of other mods count too, and a missing one is no error
    for cover, values in (("soft", ["#minecraft:leaves", "#minecraft:wool", "#minecraft:wool_slabs", "#minecraft:wool_stairs", "#minecraft:wool_carpets", "#minecraft:beds", "minecraft:hay_block", "minecraft:sponge", "minecraft:wet_sponge", "minecraft:melon", "minecraft:pumpkin",
                                    "minecraft:carved_pumpkin", "minecraft:jack_o_lantern", "minecraft:cactus", "minecraft:bamboo", "minecraft:cake", "minecraft:snow", "minecraft:snow_block", "minecraft:honeycomb_block", "minecraft:dried_kelp_block", "oa:paper_target"]),
                          ("wood", ["#minecraft:planks", "#minecraft:logs", "#minecraft:wooden_doors", "#minecraft:wooden_trapdoors", "#minecraft:wooden_stairs", "#minecraft:wooden_slabs", "#minecraft:wooden_fences", "#minecraft:fence_gates",
                                    "#minecraft:all_signs", "#c:bookshelves", "#c:chests/wooden", "#c:barrels/wooden", "minecraft:crafting_table", "minecraft:composter", "minecraft:ladder", "minecraft:loom", "minecraft:lectern",
                                    "minecraft:cartography_table", "minecraft:fletching_table", "minecraft:note_block", "minecraft:jukebox", "minecraft:beehive", "minecraft:bee_nest"]),
                          ("metal", ["#minecraft:doors", "#minecraft:trapdoors", "#c:bars", "minecraft:hopper", "minecraft:cauldron", "minecraft:water_cauldron"])):
        put(data / f"oa/tags/block/{cover}_cover.json", {"values": [{"id": v, "required": False} for v in values]})
    put(data / "oa/tags/entity_type/flash_immune.json", {"values": ["minecraft:warden", "minecraft:wither", "minecraft:ender_dragon"]})
    for tag in ("bypasses_armor",):
        put(data / f"minecraft/tags/damage_type/{tag}.json", {"values": ["oa:bullet"]})
    put(ASSETS / "lang/en_us.json", {"itemGroup.oa": "Operator's Armory", "recipe.oa.gunsmithing": "Gunsmithing", "config.jade.plugin_oa.gunsmith_workbench": "Gunsmith Workbench", "recipe.oa.assembly": "Assembly", "recipe.oa.repair": "Repair", "recipe.oa.loot": "Found in Chests", **LANG, **guide.words(), **{f"item.oa.{n}": p["title"] for n, p in PARTS.items()}, **{f"item.oa.{n}": title for n, title in rounds.TITLES.items()}, **{f"gun.oa.{p['gun']}": p["gun_title"] for p in PARTS.values() if "gun" in p}})
    put(ROOT / "common/src/test/resources/rail_positions.json", rails)
    stale = [f for d in (ASSETS / "models", ASSETS / "textures", ASSETS / "items", ASSETS / "blockstates", DATA, DATA.parent / "round", DATA.parent / "grenade", DATA.parent / "melee", data / "oa/recipe") for f in d.rglob("*") if f.is_file() and f not in OUT and f.parent != PICTURES]
    # scripts/guide_pictures.py cuts these out of the client tour's frames
    lost = [PICTURES / f"{name}.png" for name in guide.pictures() if not (PICTURES / f"{name}.png").is_file()]
    if "--check" in sys.argv:
        wrong = lost + [f for f, v in OUT.items() if not f.is_file() or f.read_bytes().replace(b"\r\n", b"\n") != v.replace(b"\r\n", b"\n")] + stale
        print(f"{len(OUT)} files, {len(wrong)} out of date", *wrong[:10], sep="\n"); sys.exit(bool(wrong))
    for f in stale:
        f.unlink()
    for f, v in OUT.items():
        f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(v)
    print(f"{len(OUT)} files written, {sum(map(len, OUT.values())) // 1024} KB")


if __name__ == "__main__":
    main()
