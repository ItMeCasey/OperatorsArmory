# Escape from Varga / Operator's Armory — Weapon & Magazine Sound Plan

**Goal:** Fresh, **dry** (zero reverb, zero echo, zero baked room/canyon tail) weapon and magazine audio so spatial acoustics and occlusion are handled cleanly at runtime (Minecraft + Barely Heard), and every gun/caliber/muzzle/magazine combination feels distinct.

---

## 1. Dry Asset Rule (Applies to Everything)

Every base recording / generated take must be:
- **Mono, 44.1 kHz, normalized to -1 dBFS peak**, exported to OGG Vorbis (`-q:a 5`).
- **Close-mic'd and completely dry**: no outdoor echo, no indoor reverb, no slapback, no trailing tail past the physical transient + brief mechanical decay.
- **Tight trims**: shots cut cleanly right after the body/crack decay (~0.15–0.45 s depending on caliber); magazine foley cut tight around each latch/slide/seat event.
- **No accidental extra hits**: no double-clicks inside a single `mag_out` or `mag_in` take.
- **Round-robin variants** (`<name>.ogg`, `<name>_2.ogg`, `<name>_3.ogg`) generated via subtle micro-pitch/EQ/transient variation so full-auto fire never sounds robotic.

---

## 2. Caliber Base Library (13 Unsuppressed + 13 Suppressed)

Start fresh with **one dry base boom per caliber** and **one dry suppressed base per caliber** (or baffle-filtered + puff overlay derived from the dry base, auditioned in `sound-review/`).

| Group | Caliber | ID | Dry Target Duration | Character |
|---|---|---|---|---|
| Pistol / PDW | `9x19` | `9x19` | ~0.18 s | Snappy crack, tight punch |
| Pistol / PDW | `.45` | `45` | ~0.22 s | Warmer, fatter mid-low thump |
| Pistol / PDW | `4.6x30` | `4_6x30` | ~0.16 s | High-pitched, needle-like crack |
| Pistol / PDW | `5.8x21` | `5_8x21` | ~0.17 s | Sharp light snap |
| Subsonic / Heavy | `9x39` | `9x39` | ~0.22 s | Low-mid thud, minimal supersonic snap |
| Subsonic / Heavy | `.357 Magnum` | `357_magnum` | ~0.26 s | Barking revolver crack, heavy body |
| Intermediate | `5.56x45` | `5_56x45` | ~0.22 s | Crisp high-velocity crack |
| Intermediate | `5.8x42` | `5_8x42` | ~0.23 s | Tight intermediate snap, slightly fuller than 5.56 |
| Intermediate | `7.62x39` | `7_62x39` | ~0.26 s | Punchier mid-bark |
| Battle / Precision | `7.62x51` | `7_62x51` | ~0.30 s | Heavy chest thump + sharp crack |
| Battle / Precision | `.338` | `338` | ~0.34 s | Deep booming transient, bright snap |
| Anti-Materiel / HMG | `12.7x99` | `12_7x99` | ~0.40 s | Massive low-end punch, wide transient |
| Shotgun | `12 gauge` | `12_gauge` | ~0.28 s | Wide-band booming burst, air displacement |

*Note:* Currently only 6 of 13 calibers have `suppressed_<cal>` (`5_56x45`, `7_62x39`, `9x19`, `7_62x51`, `357_magnum`, `12_gauge`). Missing 7: `338`, `45`, `12_7x99`, `4_6x30`, `5_8x21`, `5_8x42`, `9x39`.

---

## 3. Per-Gun Signature Layering (All 24 Platforms)

Use an offline Python + `ffmpeg` recipe table (`scripts/guns/sound_recipes.py`) to turn each gun's **dry caliber base** into a unique `shot_<gun>.ogg` (plus `_2` / `_3` variants). Zero runtime DSP cost.

Each recipe tweaks:
1. **Pitch / speed** (`±2–8%`) based on barrel length and action mass.
2. **EQ shaping** for receiver material (stamped steel bark vs. polymer tight lows vs. heavy chassis sub-bass).
3. **Mechanical overlay** — mix a quiet dry `rack_<gun>` transient (`-10` to `-18 dB`) immediately behind the shot so each platform's bolt/slide/gas system is subtly audible.
4. **Decay shaping** — tighter envelope on SMGs/pistols; slightly fuller body on LMGs/bolt-actions/HMGs.

**Platforms to cover (24):**
- `5.56x45`: `iw4`, `dh2`, `iw60`
- `5.8x42`: `lm95`, `lm9`
- `7.62x39`: `zk47`
- `7.62x51`: `iw10`, `dh7`, `iw7`, `ap30`, `mg51`
- `.338`: `sr338`
- `12.7x99`: `ap50`, `hmg12`
- `9x19`: `m9c`, `m9k`, `k9`
- `.45`: `m45`
- `4.6x30`: `k46`
- `5.8x21`: `lm92`
- `9x39`: `vs9`
- `.357 Magnum`: `r6`
- `12 gauge`: `g12`, `sg8`

All 12 platforms currently aliased in `SHARED` (`ap50`, `dh7`, `hmg12`, `iw7`, `k46`, `k9`, `lm9`, `m45`, `mg51`, `sg8`, `sr338`, `vs9`) get their own unique generated files.

---

## 4. Suppressor & Muzzle Modifiers

Replace the binary `GunStats.has(tree, "suppressor")` check in `Shooters.java` with muzzle-aware playback:

| Muzzle Type | Parts | Audio Behavior |
|---|---|---|
| Full Suppressor | `suppressor` | Dry `suppressed_<cal>` + quiet `rack_<gun>` mechanical overlay |
| Compact Suppressor | `suppressor_compact` | `suppressed_<cal>` pitched slightly brighter/louder (or dedicated `suppressed_<cal>_compact`) + `rack_<gun>` overlay |
| Shotgun Suppressor | `suppressor_shotgun` | Dedicated dry deep-baffle `suppressed_12_gauge` + subtle pump/action layer |
| Subsonic + Suppressor | `round.speed() * round.velocity() < 340` | Even quieter, lower-pitched thump with crack attenuated |
| Brake / Compensator | `iw4_brake`, `zk47_brake`, `compensator`, `choke_breacher` | Gun's `shot_<gun>` slightly louder & sharper/barkier |
| Linear Comp / Flash Hider | `linear_comp`, `flash_hider` | Gun's `shot_<gun>` slightly softer crack (forward-directed gas) |
| Bare Muzzle | *(none)* | Standard `shot_<gun>` |

---

## 5. Magazine Insert & Removal by Material (6 Materials + Tube/Cylinder)

Add an optional `"material"` field to detachable magazine part JSONs in `common/src/main/resources/data/oa/gun_part/*.json`.

**Sound events (both `_in` and `_out`, plus `_2`/`_3` variants):**
- `mag_out_metal` / `mag_in_metal` — stamped steel / aluminum clack & metallic catch
- `mag_out_polymer` / `mag_in_polymer` — lighter, duller plastic slide & crisp lock click
- `mag_out_bakelite` / `mag_in_bakelite` — rigid resonant vintage composite snap (sharper/hollow than polymer, less ringing than steel)
- `mag_out_wood` / `mag_in_wood` — warm, dry wooden-body/well thud + metal latch click (for wood-stocked/vintage rigs)
- `mag_out_drum` / `mag_in_drum` — heavy circular body clunk + internal spring/follower rattle
- `mag_out_box` / `mag_in_box` — LMG/HMG belt-box unlatch, heavy drop, feed-tray cover close

**Initial mapping for all 34 existing feed parts:**

| Category | Parts |
|---|---|
| `metal` | `ap30_magazine`, `ap30_magazine_short`, `ap50_magazine`, `iw10_magazine`, `iw10_magazine_short`, `m45_magazine`, `m9c_magazine`, `m9c_magazine_long`, `m9k_magazine`, `m9k_magazine_short`, `sg8_magazine`, `sr338_magazine`, `zk47_magazine`, `zk47_magazine_long` |
| `polymer` | `iw4_magazine`, `iw4_magazine_short`, `k46_magazine`, `lm92_magazine`, `lm92_magazine_long`, `lm95_magazine`, `vs9_magazine` |
| `bakelite` | *(ready for Bakelite AK/vintage magazine variants & addon packs)* |
| `wood` | *(ready for wood-furniture/vintage magazine wells & addon packs)* |
| `drum` | `iw4_drum`, `lm95_drum`, `sg8_drum`, `zk47_drum` |
| `box` | `hmg12_box`, `iw60_box`, `iw60_box_large`, `mg51_box`, `mg51_box_large` |
| `tube` *(keep existing)* | `g12_tube_standard`, `g12_tube_extended` → `load_round_g12` per shell |
| `cylinder` *(keep existing)* | `r6_cylinder`, `r6_cylinder_heavy` → `cylinder_out` / `cylinder_in` + `load_round_r6` |

**Resolution order in `Shooters.java`:**
1. Per-gun override if present: `magazine_<dir>_<gun>`
2. Magazine material: `mag_<dir>_<material>`
3. Generic fallback: `magazine_<dir>`

*(Optional detail: when a magazine is seated into a rifle with a wooden stock/well like `ap30_chassis_walnut` or `zk47`, `wood` can also be triggered by magazine well material or by a dedicated wood-framed magazine part.)*

---

## 6. Files to Update

1. **`common/src/main/resources/data/oa/gun_part/*.json`** — add `"material"` field to detachable magazine/drum/box parts.
2. **`version-26.3/src/main/java/com/itmecasey/oa/SoundNames.java`** — register new `suppressed_<cal>` (7) and `mag_in_<mat>` / `mag_out_<mat>` (12) events.
3. **`common/src/main/java/com/itmecasey/oa/gun/GunPart.java`** — expose `material()` (nullable/default `"metal"`).
4. **`version-26.3/src/main/java/com/itmecasey/oa/fire/Shooters.java`** — add `magazineSound(...)`, muzzle-aware shot selection, suppressed mechanical overlay, and subsonic attenuation.
5. **`scripts/guns/sound_recipes.py` (new)** — defines the 13 dry caliber bases, 24 gun shot recipes, 13 suppressed recipes, and 6 magazine material profiles for `ffmpeg`.
6. **`scripts/guns/sounds.py` & `sound-review/`** — point generation/auditioning to the fresh dry bases, export approved takes to `version-26.3/src/main/resources/assets/oa/sounds/`.

---

## 7. Rollout Phases

- **Phase 1 — Magazine Materials:** Add `"material"` to magazine JSONs, register `mag_in_<mat>` / `mag_out_<mat>` (all 6 materials including `bakelite` and `wood`), wire `magazineSound(...)` in `Shooters.java`, audition fresh dry takes in `sound-review/`.
- **Phase 2 — Dry Caliber Bases (13 unsuppressed + 13 suppressed):** Source/record/generate zero-reverb, zero-echo base files and lock them in `sound-review/`.
- **Phase 3 — Per-Gun Shot Generator (24 platforms):** Run `scripts/guns/sound_recipes.py` to build unique `shot_<gun>` (+ `_2`/`_3` variants), removing the 12 `SHARED` fallbacks.
- **Phase 4 — Muzzle & Subsonic Tuning:** Differentiate full suppressor, compact suppressor, shotgun suppressor, brakes/comps, flash hider/linear comp, and subsonic loads; tune loudness/falloff with **Barely Heard** and `soundDebug`.

## TODO
- Redo `clothes_on` (`clothing.on`) sound.
