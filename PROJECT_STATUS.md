# Project Status
<!-- status-format: 1 -->
Updated: 2026-12-25
Summary: Build modular firearms part by part, with real ballistics, magazines and handling.
Spend: PixelLab subscription (item pictures), ElevenLabs credits (sound takes)

## Foundation
- [x] Repository, pinned scaffold and Command Center entry (w:1)

## First iteration
- [x] Prototype outside the game: parts, sockets, assembled guns and icons, with checks (w:3)
- [x] Final part models and textures for the 47 parts, with icon sprites for every GUI scale (w:5)
- [x] Assembled gun model and icon seen working in the client (w:4)
- [x] Part data, sockets, clearance and stats from datapack JSON (w:4)
- [x] Gunsmith Workbench, its screen and field strip (w:5)
- [x] Rails with mount positions, bolt-on rail sections, and moving parts along them (w:4)
- [x] Magazines, ammo, reloading and controls (w:4)
- [x] At least five kinds of round for every caliber, loose and boxed, seen in game (w:3)
- [x] Ballistics, recoil, damage, headshots and noise (w:5)
- [x] Aiming: sights and scopes (w:4)
- [x] Lasers in six colors, several on one gun, drawn from each lens along the barrel (w:2)
- [x] Heat, wear, jams and repair (w:3)
- [x] Recipes, chest loot and config (w:3)
- [x] Server option that blocks players' own resource packs, checked with a real client on a dedicated server (w:2)
- [x] Sounds: Casey picked every gun and workbench sound; throwing, a bouncing grenade and the gun butt keep the game's own by choice (w:2)
- [x] Guide book (w:2)
- [x] Unit tests and headless self test pass locally (w:2)
- [ ] Casey has played it and approved it (w:1)

## More platforms and attachments
- [x] Lineup chosen by Casey and written in PLAN.md (w:1)
- [x] Six platforms laid out with sockets, rails and sample builds (w:5)
- [x] Attachments, magazines and IW-4 furniture laid out (w:3)
- [x] Rounds: 12 gauge, 7.62x51 and .357 Magnum pictures and numbers (w:2)
- [x] Stats, required parts, sights, hold points and tags for the new parts (w:3)
- [x] Recipes, chest loot, socket names and guide book pages for the new parts (w:2)
- [x] Pump and bolt action, seen in the client (w:3)
- [x] Shell-by-shell and loose-round loading, tube magazine and cylinder, seen in the client (w:4)
- [x] Shotgun pellets, seen in the client (w:2)
- [x] Burst fire (w:1)
- [x] Belt box and its reload, seen in the client (w:2)
- [x] Long scope zoom, flip magnifier and bipod effect (w:3)
- [x] Firing code for the new guns compiled, unit tests and server self test passed (w:2)
- [x] Moving parts animated: pump, bolt, cylinder, feed cover, seen in the client firing and reloading (w:3)
- [x] Sounds for the new guns picked by Casey; the AP-30 magazine coming out is a real recording (freesound.org 263513, CC0) (w:2)
- [x] Empty cases fly out, land and lie on the ground, seen in the client (w:2)
- [x] Case landing sounds picked by Casey (w:1)
- [x] New platforms and attachments seen working in the client: all six platforms, burst fire, the flip magnifier and the bipod (w:3)
- [~] Asian platforms: LM-95 bullpup, DH-2 rifle, LM-92 pistol, with 5.8x42 and 5.8x21 rounds; self test and one client look done, sounds picked (w:3)
- [~] SG-8 shotgun, K-9 SMG, MG-51 machine gun and shared attachments (compiled and unit tested, not run in game) (w:3)
- [~] Bigger workbench screen with named places, unowned parts and template rename/empty-bench/partial builds (not run in game) (w:4)
- [~] Flak vest, steel and level 4 helmets, four rigs, ballistic and gas masks (not run in game) (w:3)
- [~] Night gear: goggle tiers, thermal and fused, thermal scope and clip-on, IR lasers, light and flare (view effects not seen in game) (w:4)
- [~] IR strobe and patch, road, parachute and IR flares, flare gun, rangefinder, night clip-on, anti-thermal poncho (not seen in game) (w:3)
- [~] Screen overlays and vignettes for every night device, gas mask and visors (not seen in game) (w:3)
- [~] Flashlights, headlamps and flares light the world on the client (not seen in game, cost unmeasured) (w:4)
- [~] Level 3 gear: DH-7, LM-9, Longmen carrier and helmet, radio pack (not seen in game) (w:3)
- [~] Level 4 gear: seven guns, five calibers, level 5 light plates, assault helmet, juggernaut armor, smuggler's rig (not seen in game; reuses platform models) (w:5)
- [~] Gear gaps left: expedition pack (45 slots, added) and active ear protection (`ear_plugs`/`ear_protection`/`headset_top`, already wired) done; precision upgrade sets (beyond `iw4_stock_precision`) and engraved display guns still left (w:3)

## Grenades
- [x] Four frags, a flashbang and smokes in seven colors: models, icons, numbers, recipes and chest loot (w:3)
- [x] Pin, overhand and underhand throws, bounces, blast, flash and smoke, server self test passed (w:4)
- [x] Seen in the client: slots, in the hand, both wind-ups, in the air, blast, flash and smoke (w:2)
- [x] Grenade sounds picked by Casey: throw and bounce keep the game's own (w:1)
- [ ] Casey has thrown them and approved them (w:1)

## Melee
- [x] Nine weapons: models, icons, numbers, recipes and chest loot (w:3)
- [x] Quick and heavy hits, hits from behind, stuns, doors and the gun butt strike, server self test passed (w:4)
- [x] Seen in the client: slots, in the hand, wound up, slashing and hitting (w:2)
- [x] Knives slash with the attack button, with an animation and sounds of their own (w:2)
- [x] Melee sounds picked by Casey, ten in all; the gun butt keeps the game's own (w:1)
- [ ] Casey has used them and approved them (w:1)

## Movement, cover and builds
- [x] Chosen by Casey and written in PLAN.md (w:1)
- [x] Bullets go through wood, wool, glass and thin metal, server self test passed (w:3)
- [x] Leaning, stamina, gun resting, magazine check and quick keys, unit and server self tests passed (w:4)
- [x] Saved builds in the workbench, server self test passed (w:3)
- [x] Paper and steel targets that show the hits, server self test passed (w:3)
- [x] Seen in the client: leaning, bars, targets and the saved builds screen (w:2)
- [x] Boxes of rounds are 3D models in the hand, on the ground and in frames, 35 in six shapes, seen in the client (w:2)
- [x] Real size and resting position for all items, written to placed.json for setting them down in the world; checked against the exported models (w:1)
- [x] Target sounds picked by Casey: two steel hits that alternate at random, fresh paper and fresh paint (w:1)
- [ ] Casey has used them and approved them (w:1)

## Mobs with guns
- [x] Any mob can fire, work, clear and reload every gun when its AI says so, server self test passed (w:3)
- [x] A mob shooting seen in a client: fire and cases at its gun; sound not checked (w:1)

## Armor
- [x] Plan written with Casey in ARMOR.md (w:1)
- [x] Armor levels, body zones, wear and a piercing number for every round, unit and server self tests passed (w:4)
- [x] Plate carrier, four plates and ballistic helmet: models, icons, worn model, seen in the client (w:4)
- [x] Casey likes the look of the first pieces: "the style was perfect" (w:1)
- [x] Workbench, worn gear screen, repair kit, recipes, loot and weight, self tested and seen in the client (w:4)
- [x] Soft vest, assault vest, bump and heavy helmets, trousers and boots, seen in the client (w:4)
- [x] Protection add-ons, pouches and helmet electronics, self tested and seen in the client (w:5)
- [~] Guide pages, recipe viewers, in-world info, script events: seen in BEI, JEI, SMWTI and Jade, and REI; EMI has no 26.3 build, KubeJS has no 26.3 build (w:3)
- [x] Armor sounds picked by Casey: plate stops, plate pierced, putting on armor and clothes, goggles (w:1)
- [x] Clothing worn under the armor, looks only: ten pieces in five slots, ten colors and camouflage for clothing and armor, self tested and seen in the client (w:4)
- [x] Rigs, armored rigs, backpacks and secure containers with their own pockets, places on the body, drop rules and a server option that locks the inventory, self tested and seen in the client (w:5)

## Calls for other mods
- [x] Change stamina use, stamina return and sway for a time; who was hit, where and whether it went through; weights for other mods' items. Unit, server self and ModJS tests passed (w:3)
- [x] Departures theme for Core's screens, shipped in the mod and seen in the client (w:1)
- [ ] `oa-api` on the Maven, with the first release (w:1)

## Branding and listing
- [ ] Icon picked, banners, description and listing (w:2)
- [ ] CurseForge project created and id recorded (w:1)
- [ ] Wiki built (w:2)
- [ ] Wiki live (w:1)

## Add-ons and aiming
- [~] Shot and noise listeners and the deaf tag: built and unit tested, not run in game (w:1)
- [~] Sight distance, windage and wind: built and unit tested, not run in game (w:3)
- [~] Add-on API, asset generator, test add-on and docs/addons.md: built and unit tested, not run in game (w:4)
- [~] More settings in config (33 added, built and unit tested, not run in game) (w:3)

## Testing and release
- [ ] Shared CI installed and green (w:1)
- [x] Recipe viewer and in-world info integrations (w:3)
- [x] ModJS global: reads and changes for guns, rounds, grenades, melee, armor, clothing and movement, and eleven events; a script that uses every call and event passes on a server (w:3)
- [~] KubeJS bridge: written and unit tested, not run yet because KubeJS has no 26.3 build (w:1)
- [ ] First beta on CurseForge (w:1)
