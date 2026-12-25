# Armor: design plan

Operator's Armory is the base for Casey's later military mods: it holds the shared guns, rounds, armor, workbench and damage rules, and add-on mods plug into them (Casey, 2026-12-24).

## Chosen by Casey, 2026-12-24
- Base: a base for add-on mods, not one big mod and not rules for a whole modpack.
- Build: from parts at the workbench, like the guns. Every part shows on the worn model and on the icon.
- Protection: plates rated against rounds. Only the covered part of the body is protected.
- Slots: the four normal armor slots.
- First gear: vests in three weights, helmets in three weights, leg and foot armor.
- Attachments: protection add-ons, pouches, helmet electronics. Looks-only clothing: see Clothing.
- Other damage: about iron level.
- Mobs: never wear it.

Everything below follows from those choices and can be changed.

## Gear

| Piece | Slot | Protection by itself | Takes |
|---|---|---|---|
| Soft vest | chest | level 2, front, back and sides | pouches |
| Plate carrier | chest | none without plates | front and back plate, side plates, neck guard, shoulder pads, pouches |
| Assault vest | chest | level 2, front, back and sides | everything the carrier takes, and a groin guard; slowest |
| Bump helmet | head | level 0 | electronics |
| Ballistic helmet | head | level 2 | electronics, visor, neck flap |
| Heavy helmet | head | level 3 | face shield, headlamp, ear protection |
| Combat trousers | legs | level 0 | knee guards, thigh guards |
| Combat boots | feet | level 0 | none |

**Plates:** steel (level 3, heavy, wears slowly), polyethylene (level 3, light, wears fast), ceramic (level 4, medium weight), heavy ceramic (level 5, heavy).

## Levels
Every round gets a new number, `pierce`, next to its share of armor ignored. That share stays as it is for normal Minecraft armor: it cannot rank rounds, because 9 mm AP ignores more armor (70%) than 7.62x51 FMJ (55%).

| Level | Stops |
|---|---|
| 1 | hollow points from pistols, birdshot |
| 2 | 9 mm FMJ and +P, .357 Magnum, buckshot |
| 3 | 5.56 and 7.62x39 FMJ, 9 mm AP, slugs |
| 4 | 7.62x51 FMJ and match, 5.56 AP, .357 AP |
| 5 | 7.62x39 AP and AP slugs; 7.62x51 AP goes through everything |

- **Stopped** (pierce at or below the level): 15% of the damage gets through as a blunt hit, and the plate wears.
- **Through** (pierce above the level): each level in between takes some of the damage off (half, when the level is nearly as high as the round), and the plate wears more.
- **Worn plates** lose levels: one below half durability, two below a quarter, none left at zero. A plate is never destroyed; it is repaired at the workbench.
- Layers do not add up. The best one covering the spot counts.
- Subsonic rounds pierce one level less. Speed lost over distance lowers pierce.

## Where a round hits
Height on the body and the side it came from decide the zone: head, face, neck, chest front, chest back, sides, groin, thighs, lower legs. Arms count as sides. A round to an uncovered zone does full damage. Headshots keep their extra damage, applied before the helmet.

Normal armor pieces keep today's rule. With mixed sets, the zone's own piece decides.

## Other damage
- Armor points come from the parts: a full heavy set reaches iron's 15, a light one about leather's 7. No toughness.
- Grenades and explosions: the vest and helmet take a share off by level. The flashbang is shorter with ear protection and a visor.

## Weight
Every part has a weight. The total slows walking and sprinting, and slows aiming a little. It uses the guns' weight rule and its config switch.

## Pouches
- Magazine, shell and grenade pouches clip to the front of a vest. The carrier has four places, the soft vest two, the assault vest six.
- A pouch holds its own kind of item. Reloading takes from pouches first and is faster that way.
- A key opens the worn gear, where pouches are filled and plates are swapped in the field. Everything else needs the workbench.

## Helmet electronics
Night vision goggles flip down with a key and show green, brighter in the dark. The headlamp lights the world the way the weapon light does. Ear protection softens gunfire nearby and flashbang ringing. None of them need batteries.

## Keys and rules as built, 2026-12-24
- K opens the worn gear, N swings the goggles, J turns the headlamp on. All can be changed.
- The armor repair kit takes half of the wear off every part, at the workbench.
- Every pouch and rig pocket takes anything but bags with something in them.
- A grenade pouch fills the empty hand after a throw. A pouch keeps what is in it when it or the vest comes off.
- Reloading from a pouch takes 80% of the time, and the old magazine goes back into the same pouch.
- Ear protection leaves 35% of gunfire and of a flashbang's ringing. A visor or face shield leaves 60% of the blinding.
- Weight slows walking by 0.9% for each kilogram, at most 30%.

## Models and icons
The guns' way: one scripted box model per part, at one scale, with named sockets. The worn model, the item icon and the socket data all come from it. Parts are fixed to a body part (head, chest, arms, legs), so they move with the player. Square boxes only.
Checks that fail the build: every part touches its socket, no part runs into another in any build, nothing pokes through the body while walking, crouching or aiming, and every icon is one connected piece.

## Clothing (raised by Casey, 2026-12-24; built the same day)
Looks only: no protection, no weight. It has its own five slots on the worn gear screen, because the four armor slots are taken.

| Slot | Pieces |
|---|---|
| Hat | field cap, boonie hat, beanie; hidden under any helmet |
| Eyes | ballistic glasses, ballistic goggles |
| Face | balaclava, shemagh |
| Top | combat shirt, field jacket |
| Hands | tactical gloves |

- Using a piece puts it on. It is drawn under the armor, on wide and slim bodies, and on the bare arm in first person.
- It is saved with the player and seen by everybody. It drops on death unless the inventory is kept.
- Colors for clothing and armor: black, gray, white, tan, olive, navy, and woodland, desert, urban and winter camouflage. Chosen at the workbench, free. What is mounted on armor gets the same color. Metal, hard plastic and lenses keep theirs.
- `scripts/guns/clothes.py` has the models, `draw_colors.py` the colors. The game reads the colors from `patterns.json`.

## Rigs, backpacks and secure containers (asked for by Casey, 2026-12-24)
Chosen by Casey: normal slots, no grid; the 27-slot inventory stays, with a server option that locks it; finished rigs with fixed pockets; a plain rig goes only over a vest without pouches; no carrier or other vest together with an armored rig.

| Piece | Worn | Holds |
|---|---|---|
| Light Chest Rig | rig | 3 magazines, 1 grenade, 2 of anything |
| Assault Chest Rig | rig | 4 magazines, 2 grenades, 4 of anything |
| Shotgunner's Rig | rig | 4 stacks of rounds, 1 grenade, 3 of anything |
| Patrol Armored Rig | chest | front and back plate; 3 magazines, 1 grenade, 2 of anything |
| Breacher Armored Rig | chest | level 2 by itself; plates in front, back and sides, neck guard, shoulder pads; 4 magazines, 2 grenades, 4 of anything |
| Sling Bag, Day Pack, Assault Pack, Field Rucksack | back | 9, 18, 27, 36 of anything |
| Secure Pouch, Secure Case, Secure Container | secure | 2, 4, 6; no weapons, armor or bags |

- Rig, back and secure are three new places on the worn gear screen (K). An armored rig is a vest: it takes the chest slot, so it replaces every carrier. While one is worn, or a vest with pouches, the rig place is shut and a rig that was there comes off into the inventory.
- What is in a rig, bag or secure container stays in it when it is taken off. A bag with something in it does not go into another bag.
- Reloading and grenades take from rig pockets as they do from pouches. Never from a backpack or secure container.
- Something picked up with a full inventory goes into the backpack.
- On death the rig and backpack drop with what is in them. The secure container stays with its owner, with what is in it. Operator's Theater uses this one instead of its own secure pouches.
- `lockInventory` (off) takes the 27 slots away: the inventory key opens Worn Gear, and chests, bodies and other storage open beside it, on the full height of the right side. More than 55 slots scroll. Nothing goes into the 27 slots; what is already there is shown until it is taken out. Creative players are not locked.
- Other mods show a container that has to be searched there with `GearMenu.open(player, name, menu, known, total, percent)`, when `GearMenu.shows` or `Carry.locked(player)` says so.
- Weight and armor levels are in a window behind the Stats button.
- Others see the rig and backpack, never what is in them. The secure container is not seen.

## For add-on mods
- Armor parts, plates and levels are data files, read the way gun parts and rounds are. A new carrier, plate or helmet needs a JSON file and a model, no code.
- ModJS first, then KubeJS: change any part, and hear `armor_hit` (zone, level, stopped or not) and `plate_broken`.
- Other mods' rounds and guns can set `pierce`. Without it, it is worked out from damage and the share of armor ignored.
- Arc Armor stays its own mod.

## Order of work
1. Levels, zones, wear and `pierce`, with unit tests and self tests.
2. Part models, worn model and icons for the plate carrier and the ballistic helmet. Casey sees pictures before the rest is drawn.
3. Workbench, worn gear screen, recipes, loot, weight.
4. The other vests, helmets, trousers and boots.
5. Protection add-ons, pouches, electronics.
6. Guide pages, BEI, JEI, REI, EMI, Jade, SMWTI, ModJS, KubeJS.
7. Sounds: plate stopped, plate went through, putting on, goggles. Generated takes, picked by Casey.
