# Operator's Armory

Build modular firearms part by part, with real ballistics, magazines and handling.

- Mod id: `oa`
- First target: NeoForge 26.3, on Barely Core. Other loaders and versions are ported after the first release, when asked.
- License: MIT

# Operator's Armory: design plan

## What it does
A modular firearm framework. Every gun is a tree of real parts on a receiver or frame; each part changes how the gun looks, handles and shoots. Foundation for a Tarkov-style extraction modpack.

The one thing it must do well: building a gun part by part, seeing it change, and feeling the difference when firing it.

Mod id `oa`, repository `OperatorsArmory`, public, MIT.

## Content
**Names.** Fictional brands and invented models; no real model or accessory names anywhere (ids, lang, textures, docs). Calibers stay real.
- Ironworks IW-4 (5.56x45mm rifle), Zarya ZK-47 (7.62x39mm rifle), Marek M9C (9x19mm pistol).

**IW-4 parts (14):** lower receiver (root), upper receiver, charging handle, 10.3" barrel, 14.5" barrel, gas block, buffer tube, slotted handguard, quad-rail handguard, adjustable stock, fixed stock, grip, muzzle brake, 30-round magazine.
**ZK-47 parts (12):** receiver (root), barrel, gas tube, wood handguard, railed handguard, dust cover, railed dust cover, wood stock, folding stock, grip, magazine, muzzle brake.
**M9C parts (4):** frame (root), slide, barrel, magazine.
**Shared parts (9):** iron sights, holographic sight, micro red dot, low-power variable scope, suppressor, vertical foregrip, weapon light, laser module in six colors (red, yellow, green, cyan, blue, purple), pistol light. A gun takes as many lasers as fit.
**Ammo:** every round comes loose and in a box of 128, and an Ammo Box takes 512 of any one kind.
- 5.56x45: FMJ, AP, JHP, subsonic, tracer, match. 7.62x39: FMJ, AP, JHP, subsonic, tracer. 9x19: FMJ, JHP, AP, subsonic, +P, tracer.
- In `rounds.py`, added by themselves once a gun fires them: 7.62x51 (FMJ, AP, JHP, subsonic, tracer, match), .357 Magnum (FMJ, JHP, AP, +P, light load, shotshell), 12 gauge (00 and No. 4 buckshot, birdshot, slug, AP slug, flechette).
- Rounds and boxes are flat pictures, not models. `scripts/guns/flat.py` colors templates drawn in PixelLab; it also has templates for 16 calibers, more shells and more boxes that nothing uses yet.
**Other:** Gunsmith Workbench (two blocks wide), cleaning kit, guide book.

## How it plays
- **Part data.** Stats, sockets, tags and compatibility are datapack JSON. Built-in parts are registered items; new part items come from ModJS, KubeJS or an addon mod.
- **Sockets.** 1 model unit = 15 mm, -Z forward, part origin at its mounting seam. Sockets belong to the part that carries them: the muzzle socket is on the barrel and its position comes from the barrel's length, not a fixed value per gun. The spec's fixed muzzle coordinates are reference only (they give the IW-4 a 12.1" barrel).
- **Clearance.** A handguard longer than the barrel minus 20 mm locks the muzzle slot unless the device is `recessed_fit`.
- **Rails.** A rail is a row of numbered positions, 1.1 units apart, named `top@3` in the part tree. A part clamps to any position where its whole clamp is on the rail and none of its boxes run into another part. Top rails take optics, sights, lights and lasers; side rails take lights and lasers; bottom rails also take foregrips. The slotted handguard has mount points on the left, right and bottom for short and long rail sections, which carry their own rail. A mounted part can be moved without taking it off. Position changes looks and fit, not stats.
- **A gun fires** only with all its required parts. An incomplete gun is still an item that keeps its parts.
- **Controls** (key binds can be changed): left click fires, right click held aims, R reloads, Shift+R racks, V changes fire mode, a key opens field strip. While a gun is held, left click never breaks blocks or punches.
- **Field strip anywhere:** magazine, muzzle device, optic, light, laser, foregrip. Everything else needs the workbench.
- **Magazines** are items holding their rounds in loaded order, mixed types allowed. Reload takes the fullest matching magazine and returns the old one; with a full inventory it drops at the player's feet.
- **Ballistics.** Server-side projectiles with gravity, drag, barrel-length velocity and MOA spread. Bullets stop at unloaded chunks.
- **Damage.** Penetration ignores part of vanilla armor; headshots do extra damage. PvP follows the server's setting.
- **Noise.** Hostile mobs in the audible radius walk to where the shot came from. Suppressors and subsonic rounds shrink it.
- **Heat, wear and jams.** Misfire, failure to eject and double feed, when durability is under 90% or heat over 80%. At zero durability the gun does not fire; it is never destroyed. The cleaning kit repairs it at the workbench.
- **Baseline stats** are the spec's section 4 table; ammo multipliers are its section 5.
- **Getting things.** Parts and ammo are crafted at the workbench from vanilla materials (datapack recipe type) and appear in chest loot. Crafting and loot can each be turned off.
- **Workbench screen.** Rotating 3D gun, clickable sockets, stat bars that preview a swap, parts pulled from the inventory. Picking a rail part lights its free positions; pointing at one previews the gun, clicking mounts or moves it. The gun shows on the bench in the world. Breaking the bench drops the gun.
- **Config** through BarelyCoreConfigs: drop and drag, heat, wear, jams, weight, noise, headshot multiplier, damage multiplier, crafting, loot, aim hold or toggle (client).
- **Player resource packs.** `blockPlayerResourcePacks` (off by default) leaves out every pack a player added while they are in that world; packs of the game, the mods and the server still load. The player's choice stays saved and loads again when they leave. It is enforced by the client, so it stops ordinary x-ray and see-through packs, not a changed client, and it does not cover shader packs.

## How parts slot together (models and icons)
The most important requirement (Casey, 2026-12-24): parts must slot together correctly, in the 3D model and in the icon, the way Tinkers-style tools do.

- **One source.** Each part is one scripted box model at 1 unit = 15 mm with its origin on its mounting seam, plus named sockets. The 3D model, the icon sprite and the sockets in the part JSON are all generated from it. Nothing is placed by eye and no gun has its own offsets.
- **The pack's part sheets are shape and color reference only.** Each part was drawn to fill its own cell (a buffer tube is as wide as a receiver), so they share no scale and cannot be layered. Proportions come from the assembled pictures. The spec's socket coordinates are replaced by measured ones (its IW-4 receiver is 9 units long; the assembled art shows about 13).
- **3D.** One custom item model, `oa:assembled_gun`, walks the part tree and adds each part's baked model as a layer, moved to its socket through the layer's own transform. The same assembly is used in hand, on the ground, in item frames, on the bench and in the workbench screen. Each part stays inside the 48-unit limit for one model; whole guns are longer (up to 71 units), so a gun can never be a single model.
- **Icons.** Built like Tinkers layers: one sprite per part, drawn from the same model, placed at its socket's pixel, stacked in a fixed order per slot type. Every part has an outline layer and a fill layer; all outlines go under all fills, so the finished gun has one clean outline. Zoom and root position are fixed per gun, so a swap never moves or rescales the rest. Thin parts are widened so they never vanish.
- **Snap.** Each sprite rounds to whole pixels on its own, so parts that touch in 3D can land a pixel apart. A sprite that misses its parent moves the smallest distance that makes them touch, and what is mounted on it moves too. The rest of the gun never moves.
- **Icon resolution.** 32 px is too coarse. Sprites are drawn on the diagonal, at 64 px (one to one with a slot at GUI scale 4) and at 128 px for larger GUI scales and larger displays. The workbench shows the live 3D model.
- **Loose parts and other items** (magazines, rounds, boxes, the guide) get their own centered icon from the same model, in upright iso: the angle of a block item, filling the slot. Whole guns stay side-on along the diagonal. This is a rule for every item icon (Casey, 2026-12-24).
- **Checks that fail the build:** every legal socket and part pair touches at the seam; no part runs into an unrelated part in any build; no part exceeds the model limit; every icon is one connected piece inside the slot.
- **Prototype result (2026-12-24, outside the game):** 39 simplified parts and all three guns; 55 socket and part pairs with no gaps, 516 builds with no clipping, 516 icons at 64 px and at 128 px, in two angles, with no loose or cut-off pieces. Run `scripts/guns/check.py` and `scripts/guns/icons.py 64` or `128`. The pack is kept in `art/pack/`, which is not in git. Not yet proven in the game client; that is the first thing built.

## First iteration
Build order: the assembled gun model and icon for all three guns come first and are checked in the client before any shooting code.

NeoForge 26.3: all three guns with every part, round and item listed under Content, workbench, field strip, ballistics, heat, wear, jams, noise, recipes, loot, guide book, config.

Also before the first release: BEI, JEI, REI and EMI where they exist (including the workbench recipe category), SMWTI or Jade for the bench, a ModJS global first and then a KubeJS bridge.

## More platforms and attachments
Chosen by Casey on 2026-12-24: all six platforms and all four attachment groups, new roles first. The models, sockets and sample builds are in `scripts/guns/parts.py`. A part without numbers in `stats.py` stays out of the generated files. All of these have their numbers, recipes and loot.

| Order | Platform | Caliber, modes | Parts on the root | Shared parts it takes | New code |
|---|---|---|---|---|---|
| 1 | Garrison G-12 pump shotgun | 12 gauge, pump | barrel (18.5", 26" vent rib), tube magazine (5, 8 shells), pump on the tube (poly, wood, railed), stock (poly, wood, adapter), receiver rail, shell carrier | rail optics, under-barrel parts on the railed pump, IW-4 grip, tube and stocks through the adapter | pump action, loading shell by shell, pellets, a magazine that stays on the gun |
| 2 | Marek M9K submachine gun | 9x19, auto, burst, semi | barrel (6", 9", silenced), handguard (poly, slotted, quad), stock (folding, collapsing, adapter), magazine (20, 30) | IW-4 grip and charging handle, all rail parts, all muzzle devices, IW-4 stocks through the adapter | burst |
| 3 | Apex AP-30 bolt-action rifle | 7.62x51, bolt | bolt, barrel (20", 24" match), chassis (tactical, walnut); the chassis carries the magazine (5, 10), grip and stock (adjustable, adapter) | IW-4 grip, all rail parts, all muzzle devices, IW-4 stocks through the adapter | bolt action |
| 4 | Ironworks IW-10 marksman rifle | 7.62x51, semi | upper, barrel (16", 20"), handguard (slotted, quad), magazine (10, 20) | IW-4 grip, tube, stocks, charging handle and gas block, all rail parts, all muzzle devices | none |
| 5 | Ironworks IW-60 machine gun | 5.56x45, auto | feed cover (sighted, railed), barrel (14", 18"), handguard (poly, railed), belt box (100, 200) | IW-4 grip, tube and stocks, all rail parts, all muzzle devices | belt box, a longer reload |
| 6 | Marek R6 revolver | .357 Magnum, double action | barrel (2.5", 4", 6" railed), cylinder (6 shots, two kinds), grip (wood, rubber) | micro red dot, everything for the pistol rail | cylinder, loading loose rounds, no ejection |

**How they work** (rules in `Feed.java`)
- The fire mode decides: after a shot in `pump` or `bolt` the chamber stays empty until the action is worked, which starts by itself. `burst` fires three for one pull.
- A magazine tagged `loose` stays on the gun and takes one round at a time, from loose rounds first and boxes second. A pull of the trigger stops loading. The first shell of an empty shotgun goes into the chamber.
- A magazine tagged `cylinder` has no chamber behind it. A round that does not go off is turned past.
- Buckshot is several bullets from one shot. A part's `pattern` widens or tightens them.
- A bipod helps only while crouching and still. A magnifier works only behind a rail sight that does not magnify.

**Attachments**
- Muzzle: flash hider, compensator, compact suppressor. Shotgun only: breacher choke, shotgun suppressor.
- Under-barrel: bipod, angled grip, stubby grip.
- Optics: tube red dot, 4x prism scope, 4-16x scope, flip magnifier.
- Pistol rail: compact laser in six colors, light and laser combo.
- IW-4: 20-round magazine, 60-round drum, 20" barrel, long slotted handguard (only with the 20" barrel), skeleton stock, precision stock. ZK-47: 75-round drum. M9C: 33-round magazine.
- A drum's round faces look forward and back, because the rounds lie along the barrel (Casey, 2026-12-24).

## Grenades

Hold the attack button to pull the pin and wind up, let go to throw overhand. The use button does the same for an underhand toss. The fuse
starts when the grenade leaves the hand. Choosing something else puts the pin back. Numbers are in `data/oa/grenade/`.

| Grenade | Fuse | Radius | Notes |
|---|---|---|---|
| Frag | 3.5 s | 8 | damage 32 |
| Mini Frag | 2 s | 5 | damage 24, flies farthest |
| Heavy Stick | 5 s | 11 | damage 46, hard to throw far |
| Impact | first hard hit | 6 | damage 28 |
| Flashbang | 1.5 s | 16 | blinds and deafens players, dazes monsters |
| Smoke | 1.5 s | 5 | 18 s, seven colors, monsters cannot see through it |

Walls stop a blast. Frags break only blocks in the tag `oa:fragile`, and a config option turns that off.

## Melee

Nine finished weapons, chosen by Casey (2026-12-24). The attack button is the game's own attack, with each weapon's damage, speed and reach, so
enchantments and tool use work as usual. Knives have a slash of their own for it, seen and heard. Holding the use button winds up, and letting go is the heavy hit. Numbers are in `data/oa/melee/`.

| Weapon | Quick | Heavy | Notes |
|---|---|---|---|
| Combat Knife | 5 | 9 stab | 22.5 from behind |
| Karambit | 4, fastest | 7 stab | 24.5 from behind |
| Push Dagger | 4 | 9 stab | ignores 70% of armor |
| Tactical Tomahawk | 7 | 13 | an axe |
| Machete | 6 | 11 | sweeps like a sword |
| Entrenching Shovel | 6 | 10 | a shovel, knocks back |
| Crowbar | 6 | 10 | opens doors, trapdoors and gates, iron ones too |
| Sledgehammer | 10, slowest | 20 | breaks doors and glass |
| Telescoping Baton | 4 | 6 | stuns for 1.5 s |

A stun makes monsters lose their target and slows players. The same one cannot be stunned again for three seconds after it. Blocks are in the tags
`oa:pried_open` and `oa:breached`. The Gun Butt Strike key (G) hits with the held gun: little damage, pushes back, stuns briefly, and stops a reload.

## Armor
The plan is in `ARMOR.md`.

## Movement, cover and builds
Chosen by Casey (2026-12-24) from a list for the extraction series. Mobs with guns, medical, gear and loot, raids and traders are their own mods.

- **Leaning.** Hold Z or C with a gun in hand (keys can be changed). View and shots move to the side, never into a wall. Others see the body lean, and the leaning part can be hit.
- **Stamina.** Legs are used by sprinting and jumping, arms by aiming and heavy hits; a heavier gun uses both faster. Empty legs stop a sprint, empty arms make the aim sway and heavy hits weak. Two bars show while they are not full.
- **Resting.** A gun held still over the edge of a block is steadier, and a bipod works there without crouching.
- **Magazine check.** Y looks at the magazine. The rounds left are shown for a moment after a check or a reload; a config option shows them all the time.
- **Quick keys.** One for grenades and one for melee: it takes the first one in the hotbar, and pressing it again goes back. After a throw it goes back by itself.
- **Through cover.** Bullets go through blocks in the tags `oa:soft_cover`, `oa:wood_cover` and `oa:metal_cover` when they pierce more than the block costs, and come out slower. A block of planks costs 2.5 armor levels, a door .5. Blocks in `oa:fragile` shatter; nothing else breaks.
- **Saved builds.** The workbench keeps builds by name, on the player's own computer, and puts one together from the parts in the inventory.
- **Firing range.** Paper and steel targets show each hit with its damage, distance and place on the body, and how tight the group is.

## Mobs with guns
Asked for by Casey, 2026-12-24, for the enemies of Operator's Theater. Armory gives mobs working guns; who they are and how they fight belongs to the mod that makes them.

- `MobGuns.pull(mob, point, aiming)`: the mob's AI calls it for every tick the trigger is held. The gun in the main hand then does what it does for a player: rate of fire, spread, heat, wear, jams, pump and bolt, cases, noise, flash and sound.
- An empty gun is reloaded and a jam cleared on the next pull. `reload`, `doing` and `out` are there for AI that wants to choose the moment.
- A mob that is an `InventoryCarrier` reloads from its own inventory and runs out. Any other mob never runs out.
- Mobs miss as much as a player with the same gun and stance. Worse aim is a point beside the target.
- Bullets from mobs hurt players and other mobs, scale with the difficulty like other mob damage, and shatter glass only when the `mob_griefing` game rule is on.
- Vanilla mobs that hold a gun do not shoot by themselves.
- Left to the mod with the mob: how its model holds the gun, weapon lights, grenades.

## Later
- The rest of the parts library from the pack.
- Worn surplus parts.
- Limb damage, which would be a separate medical mod. Kitted slots for slings or rigs.
- Ports to other versions and loaders, 26.4 first.

## Calls for other mods
From the series plan, 2026-12-25. Operator's Infirmary, Exchange and Theater need these; players notice nothing without them.

- `com.itmecasey.oa.api.Armory` is what other mods call. Its names and arguments stay as they are, and become `oa-api` with the first release.
- **Tiring:** a named effect changes for a time what effort costs legs and arms, how fast strength returns, and how the sights sway. Death and leaving the game end it; whoever wants it back gives it again.
- **Hits:** who was hit, by whom, the place on the body, whether the bullet went through, and the damage.
- **Weight:** `data/<namespace>/item_weight/<item>.json` gives any item a weight. It counts in the inventory, pockets, backpack and secure container, for speed and for tiring.
- Names other mods look up and that stay unchanged until `oa-api`: `MobGuns`, `GunItem.isGun`, `Shooters.Doing`, `Carry`, `client.ArmorLayer`.
- Setting items down in the world is not built here. Several mods need it, so it is proposed for Barely Core; Armory keeps its sizes in `placed.json`.

## Dependencies
- Required: Barely Core, Arc Effects (muzzle flash, tracers, recoil, impacts).
- Optional: BEI, JEI, REI, EMI, SMWTI, Jade, ModJS, KubeJS.

## Look
- Parts are detailed box models made with the scripted workflow of the `minecraft-model-style` skill, in the pack's shapes and its 16-material palette (gunmetal, polymer, tan, olive, wood, brass, copper). No Arc glow or hazard bands.
- Iron sights, red dots and holographic sights are aimed through on the model, with a glowing reticle. Magnified scopes zoom the view with a scope ring and reticle.
- Workbench: steel frame, wood top, vise and green mat, after the Minecraft-style workshop concept.
- Guide book follows the studio standard (Arc Translocators).
- Sounds: ElevenLabs takes, picked by Casey on a side-by-side page; estimate shown before generating. A shot and a suppressed shot for every caliber, a racking sound for every gun, and own shots, case, magazine, cylinder and loading sounds for the guns that work differently; `scripts/guns/sounds.py` lists them all.
- Many file names in the asset pack do not match their pictures and use real model names. Art is renamed by content, to the fictional names, on import.

## Questions asked
- Q: Public or private repository? A: Public.
- Q: Which Minecraft version? A: NeoForge 26.3 first; 26.4 as a port after the first release.
- Q: What does it build on? A: Arc Effects, required.
- Q: Guide book? A: Yes, craftable and given once on first join.
- Q: Real or fictional gun names? A: Fully fictional; calibers stay real.
- Q: How big is the first build? A: All three guns with core parts.
- Q: How do players get parts and ammo? A: Crafting and chest loot, each can be turned off.
- Q: How realistic by default? A: Full simulation, each system configurable.
- Q: How do magazines work? A: Real magazine items holding their own rounds.
- Q: Controls? A: Shooter style, hold to aim.
- Q: Armor and hit zones? A: Vanilla armor with penetration, plus headshots.
- Q: What does gunfire noise do? A: Hostile mobs investigate.
- Q: How are the models made? A: Detailed boxes in the pack's colors.
- Q: What is the workbench? A: Two blocks wide with a 3D preview screen.
- Q: What happens at zero durability? A: Stops firing, never destroyed, repairable.
- Q: How do optics look? A: In-world sights, zoom for magnified scopes.
- Q: Sounds? A: ElevenLabs, Casey picks.
- Q: What matters most in the art? A: Models and icons must slot together like Tinkers tools (Casey, 2026-12-24).
- Q: Icon resolution? A: Higher than 32 px, to show detail (Casey, 2026-12-24).
- Q: Name and id? A: Operator's Armory, id `oa`, repository `OperatorsArmory` (Casey's choice).
- Q: Which platforms and attachments next, in which order? A: All six platforms and all four groups, new roles first (Casey, 2026-12-24).
- Q: Loose part icons in iso? A: Upright iso, as a rule (Casey, 2026-12-24).
- Q: Create it with this plan, diagonal icons at 64 and 128 px? A: Create it (Casey, 2026-12-24).

## Compatibility (required for the first release)

- [x] (BEI, JEI and REI seen in game; EMI has no 26.3 build) BEI, JEI, REI, EMI (whatever this Minecraft version and loader has), or "adds no items, blocks, fluids or recipes"
- [x] (both seen in game) SMWTI or Jade, or "adds no blocks or entities"
- [x] (ModJS run on a server; the KubeJS bridge is unit tested but has not run: KubeJS has no 26.3 build) ModJS global, then the KubeJS bridge and datapack JSON
