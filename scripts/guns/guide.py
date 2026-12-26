"""The guide book: chapters, words and which picture goes with them. Recipe pages are made from the recipe files, two to a page."""
import goods
from parts import PARTS

# chapter: title, item on its button, pages of (key, title, picture, words). {headshot} is filled in from the config
CHAPTERS = {
    "start": ("Start", "guide_book", [
        ("start.1", "Operator's Armory", "bench", "Every gun is built from parts. Put one on a Gunsmith Workbench to change them, and to make parts and ammunition."),
        ("start.2", "Your First Gun", "craft", "The workbench has two tabs: Build and Craft. Make a receiver or frame, then the parts that fit it, and mount them until nothing is missing."),
        ("start.3", "Found in Chests", None, "Ammunition, loose parts and now and then a worn gun turn up in dungeons, mineshafts, outposts, strongholds, temples and other chests all over the world.")]),
    "guns": ("Guns", "iw4_lower", [
        ("guns.iw4", "Ironworks IW-4", "iw4", "Fires 5.56x45mm, automatic or one shot at a time. Fast, flat and easy to control, with room for the most attachments."),
        ("guns.zk47", "Zarya ZK-47", "zk47", "Fires 7.62x39mm, automatic or one shot at a time. Hits harder, kicks harder and takes neglect better than the others."),
        ("guns.m9c", "Marek M9C", "m9c", "Fires 9x19mm, one shot at a time. Light and quick to aim. A small sight goes on the slide and a light under the frame."),
        ("guns.g12", "Garrison G-12", None, "Fires 12 gauge shells, one for each stroke of the pump. Buckshot is deadly up close and scatters with distance. Shells go into the tube one at a time."),
        ("guns.m9k", "Marek M9K", None, "Fires 9x19mm, automatic, in bursts of three or one shot at a time. Little recoil and quick to aim. It takes 20 and 30-round magazines and can have a silenced barrel."),
        ("guns.ap30", "Apex AP-30", None, "Fires 7.62x51mm. The bolt is worked after every shot, and nothing shoots straighter. Its chassis holds the magazine, the grip and the stock."),
        ("guns.iw10", "Ironworks IW-10", None, "Fires 7.62x51mm, one shot at a time. Hits like the AP-30 without a bolt to work. It shares its grip, stocks and charging handle with the IW-4."),
        ("guns.iw60", "Ironworks IW-60", None, "Fires 5.56x45mm, automatic, from a belt box of 100 or 200 rounds. Heavy, slow to reload and slow to heat."),
        ("guns.r6", "Marek R6", None, "Fires .357 Magnum from a cylinder of six. It never catches a case. Rounds go in one at a time."),
        ("guns.lm95", "Longmen LM-95", None, "Fires 5.8x42mm, automatic or one shot at a time. A bullpup: the magazine sits behind the grip, so the gun is short for its barrel. It takes a 75-round drum."),
        ("guns.dh2", "Daehan DH-2", None, "Fires 5.56x45mm, automatic, in bursts of three or one shot at a time. It takes the IW-4's magazines and grip, and its stock folds."),
        ("guns.lm92", "Longmen LM-92", None, "Fires 5.8x21mm, one shot at a time. Twenty rounds in the grip, and they go through more than 9x19."),
        ("guns.sg8", "Volga SG-8", None, "Fires 12 gauge, one shot for each pull, from a box of five or a drum of twelve. It takes the barrels of the G-12."),
        ("guns.k9", "Karst K-9", None, "Fires 9x19mm, automatic or one shot at a time. The magazine goes up through the grip, the same as the M9C's."),
        ("guns.dh7", "Daehan DH-7", None, "Fires 7.62x51mm, automatic or one shot at a time. An IW-10 that does not stop firing, and kicks much harder for it."),
        ("guns.lm9", "Longmen LM-9", None, "Fires 5.8x42mm, one shot at a time. An LM-95 built for distance."),
        ("guns.sr338", "Nordvik SR-338", None, "Fires .338 from five rounds, one bolt stroke a shot. Hits half again as hard as the AP-30 and is far heavier."),
        ("guns.ap50", "Apex AP-50", None, "Fires 12.7x99mm, one bolt stroke a shot, five rounds. Goes through cover. Very heavy and very loud."),
        ("guns.vs9", "Zarya VS-9", None, "Fires 9x39mm, automatic or one shot at a time. The suppressor is its barrel. Quiet and hard hitting, for short range."),
        ("guns.iw7", "Ironworks IW-7", None, "Fires 7.62x51mm, automatic or one shot at a time. Kicks less than the DH-7."),
        ("guns.k46", "Karst K-46", None, "Fires 4.6x30mm, automatic or one shot at a time, from forty rounds in the grip. Small rounds that go through armor."),
        ("guns.m45", "Marek M45", None, "Fires .45, one shot at a time. Hits harder than the M9C and is quieter."),
        ("guns.hmg12", "Longmen HMG-12", None, "Fires 12.7x99mm, automatic. Far too heavy and hard kicking to fire well without a bipod."),
        ("guns.mg51", "Nordvik MG-51", None, "Fires 7.62x51mm from a belt box, automatic only. Very heavy: rest it on its bipod.")]),
    "building": ("Building", "iw4_upper", [
        ("building.1", "Sockets", "socket", "Click a socket or a mounted part in the view to choose it. The list shows what you carry that fits. Point at a part to see how the numbers change."),
        ("building.2", "Rails", "rails", "A rail has numbered positions. Choose a part from the list and click where it goes. Click it again to choose it, and another position to slide it there."),
        ("building.3", "Field Strip", "strip", "The Field Strip key opens the gun in your hand. Sights, muzzle devices, magazines and what sits on the rails can be changed anywhere. The rest needs the workbench."),
        ("building.5", "Saved Builds", None, "The third tab of the workbench keeps builds under a name. Saves are yours alone and work in every world.\n\nPut a gun of the same kind on the bench and choose a save to see which parts it still needs. Assemble swaps them all at once."),
        ("building.4", "The Numbers", None, "Ergonomics: quicker aiming and reloading, tighter fire from the hip.\n\nRecoil: how far a shot moves your view up and to the side.\n\nVelocity: faster bullets fall less and hit harder.\n\nAccuracy: how far shots stray, in minutes of angle. Lower is better.\n\nWeight: slows you down.\n\nNoise: how far away monsters hear a shot.")]),
    "ammo": ("Ammunition", "round_556_fmj", [
        ("ammo.1", "Magazines", "magazine", "Click a magazine with rounds to load them, or hold the magazine and hold the use button. Right click it with an empty hand to take rounds out."),
        ("ammo.2", "Mixed Loads", None, "A magazine takes any rounds of its caliber, in any order. The last one in is the first one out, so a few tracers at the bottom tell you when it is nearly empty.\n\nRounds are made loose or in a box of 128, and an Ammo Box holds 512 of one kind. Both fill magazines the same way."),
        ("ammo.3", "Kinds of Rounds", None, "FMJ: the plain round.\n\nAP: goes through armor, does a little less damage, and heats and wears the gun more.\n\nJHP: very hard on bare skin, very little against armor.\n\nMatch: strays less and keeps its speed over a distance."),
        ("ammo.4", "More Kinds", None, "Subsonic: slow and quiet, with less recoil. With a suppressor hardly anything hears it.\n\nTracer: leaves a bright line.\n\n+P: faster and harder, with more recoil, heat and wear."),
        ("ammo.5", "Shells", None, "Buckshot: a handful of heavy pellets. No. 4 has more and lighter ones.\n\nBirdshot: many tiny pellets with a wide spread, for small targets up close.\n\nSlug: one heavy bullet. The AP slug goes through armor.\n\nFlechette: steel darts that go through armor.")]),
    "shooting": ("Shooting", "holo_sight", [
        ("shooting.1", "Firing and Aiming", "aim", "The attack button fires, the use button aims. Crouch and stand still to shoot straighter. A hit to the head does {headshot} times the damage."),
        ("shooting.2", "Scopes", "scope", "Turn the mouse wheel while aiming to change how far a scope magnifies. Bullets take time to arrive and fall on the way."),
        ("shooting.3", "Reloading", None, "Reload puts in the fullest magazine you carry and gives the old one back. A round stays in the chamber, so reload before the gun is empty.\n\nTubes and cylinders are filled round by round. Fire to stop early.\n\nCrouch or hold Shift with the Reload key to work the action by hand.\n\nFire Mode changes between automatic, bursts and single shots, where the gun has them."),
        ("shooting.4", "Lights and Lasers", "laser", "The Light and Laser key turns on what is mounted. A laser makes fire from the hip tighter. Lasers come in six colors, and a gun takes as many as fit on it."),
        ("shooting.7", "Leaning and Resting", None, "Hold Lean Left or Lean Right to look and shoot around a corner. Only what you show can be hit.\n\nStand still with something right under the front of the gun, like a wall one block high or a window sill, and it shoots straighter."),
        ("shooting.8", "Legs and Arms", None, "Sprinting and jumping tire your legs. When they give out you cannot sprint until they have rested.\n\nAiming and heavy hits tire your arms. Tired arms shake, and hit weakly.\n\nHeavy guns and armor tire both faster. Resting the gun spares your arms."),
        ("shooting.9", "Rounds Left", None, "Check Magazine looks at how full the magazine is. The number is shown for a moment, and after every reload.\n\nQuick Grenade and Quick Melee take one out of the hotbar and put it back."),
        ("shooting.10", "Cover", None, "Strong rounds go through wood, wool, leaves and thin metal, and do less behind it. Weak ones stay in a block of planks.\n\nGlass breaks. Stone, earth and solid metal stop everything."),
        ("shooting.11", "Firing Range", None, "Paper and steel targets show where a shot landed, what it would do to someone without armor, how far it flew and how close together the hits are. Use a target to clean it."),
        ("shooting.6", "Bipods and Magnifiers", None, "A bipod steadies the gun while you stand still and crouch or rest it on something.\n\nA magnifier behind a sight that does not magnify makes it three times as strong."),
        ("shooting.5", "Noise", None, "Monsters that hear a shot come to see what it was. A suppressor makes a gun much quieter, and subsonic rounds more so.")]),
    "grenades": ("Grenades", "grenade_frag", [
        ("grenades.1", "Throwing", None, "Hold a grenade in your hand. Hold the attack button to pull the pin and take aim, and let go to throw. The use button does the same with a short toss from below.\n\nThe fuse starts when it leaves your hand. Choosing another item puts the pin back."),
        ("grenades.2", "Blast Grenades", None, "Walls stop the blast. It breaks glass, plants and other fragile things.\n\nFrag: three and a half seconds, deadly up close.\n\nMini Frag: two seconds, a small blast, and flies the farthest.\n\nHeavy Stick: five seconds and the largest blast. Hard to throw far.\n\nImpact: goes off where it hits."),
        ("grenades.4", "Flashbangs", None, "A flashbang blinds and deafens whoever sees it go off. Turn away or get behind a wall. Monsters lose sight of you for a while."),
        ("grenades.3", "Smoke", None, "Smoke pours out for eighteen seconds. Monsters cannot see through it.\n\nIt comes in white, red, orange, yellow, green, blue and purple.")]),
    "melee": ("Melee", "knife_combat", [
        ("melee.1", "Quick and Heavy", None, "The attack button is a quick hit. Hold the use button to wind up, and let go for a heavy one.\n\nChoosing another item takes the weapon down again."),
        ("melee.2", "Knives", None, "Fast and short. A heavy stab from behind does far more damage.\n\nCombat Knife: a bit of everything.\n\nKarambit: the fastest, and the worst from behind.\n\nPush Dagger: goes through armor."),
        ("melee.3", "Tools", None, "Tactical Tomahawk: chops wood, and hits hard.\n\nMachete: long, and sweeps through several enemies.\n\nEntrenching Shovel: digs, and knocks enemies back."),
        ("melee.4", "Breaching", None, "Crowbar: a heavy hit opens any door, trapdoor or gate, iron ones too.\n\nSledgehammer: slow, and a heavy hit breaks doors and glass.\n\nTelescoping Baton: a heavy hit stuns."),
        ("melee.5", "Gun Butt", None, "The Gun Butt Strike key hits with the gun in your hands. It does little damage, but it pushes back and stuns for a moment. It also stops a reload.")]),
    "armor": ("Armor", "plate_carrier", [
        ("armor.1", "Levels", None, "Every plate has a level, and every round pierces up to one. A plate stops rounds at or below its level: only a blunt hit gets through. Other rounds go through with less force.\n\n1: pistol hollow points, birdshot.\n2: 9x19mm and .357 FMJ, buckshot.\n3: 5.56mm and 7.62x39mm FMJ, slugs.\n4: 7.62x51mm FMJ, 5.56mm AP.\n5: 7.62x39mm AP."),
        ("armor.2", "Covered Places", None, "Only the part of the body behind the armor is protected. A plate carrier with one plate leaves the back open, and no vest covers the legs.\n\nThe workbench shows the level over each place."),
        ("armor.3", "Vests", None, "Soft Vest: level 2 all around, light, two pouches.\n\nPlate Carrier: as good as the plates in it, four pouches.\n\nAssault Vest: level 2 all around and plates on top, six pouches, room for every guard, and heavy."),
        ("armor.4", "Plates", None, "Steel: level 3, heavy, lasts long.\n\nPolyethylene: level 3, light, wears fast.\n\nCeramic: level 4.\n\nHeavy Ceramic: level 5, heavy.\n\nPlates also go on the sides. A neck guard, shoulder pads and a groin guard close the gaps."),
        ("armor.5", "Helmets", None, "Bump Helmet: stops nothing, holds goggles, a headlamp and ear protection.\n\nBallistic Helmet: level 2, and takes a visor and a neck flap too.\n\nHeavy Helmet: level 3, and takes a face shield."),
        ("armor.6", "Helmet Gear", None, "The Night Vision Goggles key swings the goggles down and up. The Headlamp key turns the lamp on.\n\nEar protection makes gunfire and flashbangs quieter. A visor or face shield makes a flash shorter."),
        ("armor.7", "Worn Gear", None, "The Worn Gear key shows what you wear. Plates can be swapped and pouches filled there.\n\nReloading takes from the pouches first, and is faster that way. A grenade pouch fills your hand again after a throw."),
        ("armor.8", "Wear and Weight", None, "Plates wear with every hit, more when a round goes through. Below half condition a plate loses a level, below a quarter two.\n\nPut the armor on the workbench with an Armor Repair Kit in your inventory and choose the kit from the list. One kit restores half.\n\nWeight slows you down.")]),
    "clothing": ("Clothing", "field_cap", [
        ("clothing.1", "Clothing", None, "Clothing is for looks. It stops nothing and weighs nothing.\n\nUse a piece to put it on, or place it in its slot on the Worn Gear screen: hat, eyes, face, top and hands.\n\nIt is worn under armor. A hat does not show under a helmet."),
        ("clothing.2", "Colors", None, "Put clothing or armor on the workbench and choose a color or camouflage from the row under it. It costs nothing, and the first one brings the original colors back.\n\nWhat is mounted on armor gets the same color.")]),
    "carrying": ("Carrying", "assault_pack", [
        ("carrying.1", "Rigs", None, "A rig is worn over a vest without pouches, or alone. Any pocket holds anything.\n\nLight Chest Rig: 6 slots.\n\nAssault Chest Rig: 10 slots.\n\nShotgunner's Rig: 8 slots."),
        ("carrying.2", "Armored Rigs", None, "An armored rig is a vest and a rig in one. It is worn in place of a vest, and no other rig goes over it.\n\nPatrol Armored Rig: as good as its front and back plate, with the pockets of the light rig.\n\nBreacher Armored Rig: level 2 all around, more plates and guards, and the pockets of the assault rig."),
        ("carrying.3", "Backpacks", None, "Sling Bag: 9 slots.\nDay Pack: 18 slots.\nAssault Pack: 27 slots.\nField Rucksack: 36 slots.\n\nWhat you pick up goes into the backpack when your inventory is full. A bag keeps what is in it when you take it off, but a bag with something in it does not go into another."),
        ("carrying.4", "Secure Containers", None, "A secure container stays with you when you die, with everything in it. Rigs and backpacks are dropped.\n\nSecure Pouch: 2 slots.\nSecure Case: 4 slots.\nSecure Container: 6 slots.\n\nWeapons, armor and bags do not go in."),
        ("carrying.5", "Reaching Things", None, "The Worn Gear key opens everything you carry.\n\nReloading and throwing grenades take from the pockets of a rig first, and a reload from there is faster. Nothing is taken from a backpack or a secure container by itself.")]),
    "care": ("Care", "cleaning_kit", [
        ("care.1", "Heat", None, "Firing heats the gun. A hot gun strays more and can jam. It cools by itself when you stop."),
        ("care.2", "Wear", None, "Every shot wears the gun a little. Below 90% condition it can jam, and the lower it gets the more often.\n\nPut the gun on the workbench with a Cleaning Kit in your inventory and choose the kit from the list. One kit restores half."),
        ("care.3", "Jams", None, "Misfire: the round did not go off.\n\nStovepipe: an empty case is stuck.\n\nBoth are cleared with the Reload key.\n\nDouble feed: two rounds are stuck. The first press takes the magazine out, the second clears the gun and the third loads it again.")]),
    "recipes": ("Recipes", "gunsmith_workbench", [])}

WORKBENCH = ("gunsmith_workbench", 1)


def recipes(blocks):
    """Every recipe of the mod as (result, count, nine cells of (item or tag, count))."""
    out = [*blocks, ("guide_book", 1, [("minecraft:book", 1), ("minecraft:gunpowder", 1)])]
    out += [(n, count, list(cost.items())) for n, (count, cost) in goods.RECIPES.items()]
    missing = [n for n in PARTS if n not in [r[0] for r in out]]
    assert not missing, missing
    return [{"result": f"oa:{n}", "count": c, "cells": [{"item": k, "count": v} for k, v in cells]} for n, c, cells in out]


def book(blocks):
    chapters = []
    for key, (_, icon, pages) in CHAPTERS.items():
        shown = [{"key": k, **({"picture": p} if p else {})} for k, _, p, _ in pages]
        if key == "recipes":
            every = recipes(blocks)
            shown = [{"key": "recipes", "recipes": every[i:i + 2]} for i in range(0, len(every), 2)]
        chapters.append({"key": key, "icon": f"oa:{icon}", "pages": shown})
    return {"chapters": chapters}


def words():
    out = {f"book.oa.chapter.{k}": v[0] for k, v in CHAPTERS.items()} | {"book.oa.recipes.title": "Recipes"}
    for _, _, pages in CHAPTERS.values():
        for key, title, _, text in pages:
            out |= {f"book.oa.{key}.title": title, f"book.oa.{key}": text}
    return out


def pictures():
    return [p for _, _, pages in CHAPTERS.values() for _, _, p, _ in pages if p]
