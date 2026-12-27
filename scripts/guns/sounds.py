"""Every sound the mod plays."""

# sound: the game's sound it stands in for, volume, pitch and subtitle. A take chosen on the listening page is a file in the mod and wins over it
SOUNDS = {
    "shot_iw4": ("entity.firework_rocket.blast", 1, .75, "Rifle fires"), "shot_zk47": ("entity.firework_rocket.large_blast", 1, .85, "Rifle fires"), "shot_m9c": ("entity.firework_rocket.blast", .9, 1.25, "Pistol fires"),
    "shot_g12": ("entity.firework_rocket.large_blast", 1, .65, "Shotgun fires"), "shot_m9k": ("entity.firework_rocket.blast", .9, 1.1, "Submachine gun fires"), "shot_ap30": ("entity.firework_rocket.large_blast", 1, .75, "Rifle fires"),
    "shot_iw10": ("entity.firework_rocket.large_blast", 1, .95, "Rifle fires"), "shot_iw60": ("entity.firework_rocket.blast", 1, .65, "Machine gun fires"), "shot_r6": ("entity.firework_rocket.large_blast", .95, 1.2, "Revolver fires"),
    "shot_lm95": ("entity.firework_rocket.blast", 1, .8, "Rifle fires"), "shot_dh2": ("entity.firework_rocket.blast", 1, .72, "Rifle fires"), "shot_lm92": ("entity.firework_rocket.blast", .9, 1.35, "Pistol fires"),
    "shot_sg8": ("entity.firework_rocket.blast", 1, .6, "Shotgun fires"), "shot_k9": ("entity.firework_rocket.blast", .9, 1.3, "Gun fires"), "shot_mg51": ("entity.firework_rocket.blast", 1, .55, "Rifle fires"),
    # one per caliber; the last is for a caliber from a datapack or a script
    **{f"suppressed_{c}": ("entity.breeze.shoot", .8, pitch, "Suppressed shot") for c, pitch in (("5_56x45", 1.7), ("7_62x39", 1.5), ("9x19", 1.9), ("7_62x51", 1.3), ("357_magnum", 1.6), ("12_gauge", 1.1), ("5_8x42", 1.6), ("5_8x21", 2),
                                                                                                  ("338", 1.2), ("45", 1.75), ("12_7x99", 0.95), ("4_6x30", 2.05), ("9x39", 1.45))},
    "shot_suppressed": ("entity.breeze.shoot", .8, 1.7, "Suppressed shot"), "dry": ("block.dispenser.fail", .7, 1.7, "Trigger clicks"), "rack": ("block.iron_trapdoor.open", .7, 1.6, "Action cycles"),
    # 4-layer dry gunshots for all 13 calibers
    **{f"shot_{c}_{l}": (ev, vol, pitch, title) for c in ("5_56x45", "5_8x42", "7_62x39", "9x39", "7_62x51", "338", "12_7x99", "9x19", "45", "4_6x30", "5_8x21", "357_magnum", "12_gauge")
       for l, ev, vol, pitch, title in (
           ("crack", "entity.firework_rocket.blast", 1, 1.4, "Gun fires"),
           ("punch", "entity.firework_rocket.large_blast", 1, .6, "Gun fires"),
           ("mech", "block.iron_trapdoor.open", .7, 1.7, "Action cycles"),
           ("distant", "entity.firework_rocket.blast", .8, .85, "Distant gunshot"),
       )},
    **{f"rack_{g}": ("block.iron_trapdoor.open", .7, pitch, title) for g, pitch, title in (("iw4", 1.6, "Action cycles"), ("zk47", 1.4, "Action cycles"), ("m9c", 1.9, "Slide cycles"), ("m9k", 1.8, "Action cycles"),
                                                                                       ("iw10", 1.3, "Action cycles"), ("iw60", 1.1, "Action cycles"), ("g12", 1.2, "Pump cycles"), ("ap30", 1.5, "Bolt cycles"), ("lm95", 1.5, "Action cycles"), ("dh2", 1.45, "Action cycles"), ("lm92", 2, "Slide cycles"), ("sg8", 1.25, "Action cycles"), ("k9", 1.85, "Action cycles"), ("mg51", 1.05, "Action cycles"))},
    "magazine_out": ("item.crossbow.loading_start", .9, 1.2, "Magazine comes out"), "magazine_in": ("item.crossbow.loading_end", 1, 1.1, "Magazine clicks in"),
    # magazine foley by material (metal, polymer, bakelite, wood, drum, box)
    **{f"mag_out_{m}": ("item.crossbow.loading_start", .9, pitch, title) for m, pitch, title in (("metal", 1.25, "Magazine comes out"), ("polymer", 1.35, "Magazine comes out"), ("bakelite", 1.45, "Magazine comes out"), ("wood", 1.05, "Magazine comes out"), ("drum", .9, "Drum comes out"), ("box", .8, "Ammo box comes off"))},
    **{f"mag_in_{m}": ("item.crossbow.loading_end", 1, pitch, title) for m, pitch, title in (("metal", 1.15, "Magazine clicks in"), ("polymer", 1.25, "Magazine clicks in"), ("bakelite", 1.3, "Magazine clicks in"), ("wood", .95, "Magazine clicks in"), ("drum", .85, "Drum clicks in"), ("box", .7, "Feed cover closes"))},
    **{f"magazine_out_{g}": ("item.crossbow.loading_start", .9, pitch, title) for g, pitch, title in (("m9k", 1.4, "Magazine comes out"), ("ap30", 1.1, "Magazine comes out"), ("iw10", 1, "Magazine comes out"), ("iw60", .8, "Ammo box comes off"))},
    **{f"magazine_in_{g}": ("item.crossbow.loading_end", 1, pitch, title) for g, pitch, title in (("m9k", 1.3, "Magazine clicks in"), ("ap30", 1, "Magazine clicks in"), ("iw10", .9, "Magazine clicks in"), ("iw60", .7, "Feed cover closes"))},
    "cylinder_out": ("item.crossbow.loading_start", .8, 1.5, "Cylinder opens"), "cylinder_in": ("item.crossbow.loading_end", .8, 1.5, "Cylinder closes"),
    "load_round_g12": ("block.chain.place", .7, 1.2, "Shell goes in"), "load_round_r6": ("block.chain.place", .6, 1.9, "Round clicks in"), "load_round": ("block.chain.place", .6, 1.7, "Round clicks in"),
    # an empty case lands
    **{f"case_{k}": ("block.chain.fall", .5, pitch, "Case lands") for k, pitch in (("rifle", 1.9), ("pistol", 2), ("shell", 1.4))},
    "mode": ("block.lever.click", .6, 1.7, "Switch clicks"), "hit": ("entity.arrow.hit", .7, 1.3, "Bullet hits"), "bench_mount": ("item.armor.equip_iron", .9, 1.2, "Part goes on"), "bench_remove": ("item.armor.equip_chain", .9, 1.1, "Part comes off"),
    "pin": ("item.flintandsteel.use", .6, 1.6, "Pin comes out"), "throw": ("entity.snowball.throw", .7, .7, "Grenade is thrown"), "bounce": ("block.copper.step", .8, 1.2, "Grenade bounces"),
    "frag": ("entity.generic.explode", 1, 1.25, "Grenade explodes"), "flash": ("entity.firework_rocket.large_blast", 1, 1.5, "Flashbang goes off"), "smoke": ("block.fire.extinguish", .7, .6, "Smoke hisses"), "smoke_hiss": ("block.fire.extinguish", .3, .7, "Smoke hisses"),
    "brush_leaves": ("block.azalea_leaves.step", 1, .9, "Leaves rustle"), "brush_grass": ("block.grass.step", .8, 1.3, "Grass rustles"),
    "twig": ("block.bamboo_wood.break", .6, 1.6, "Twig snaps"), "wade": ("entity.player.swim", .6, 1.1, "Water splashes"), "glass_clink": ("block.glass.step", 1, 1.2, "Glass crunches"),
    "pant": ("entity.player.breath", 1, .9, "Heavy breathing"), "crack": ("entity.firework_rocket.blast", .7, 2, "Bullet cracks past"),
    "ringing": ("block.amethyst_block.resonate", .8, 2, "Ears ring"),
    "swing": ("entity.player.attack.sweep", .6, 1.1, "Weapon swings"), "swing_heavy": ("entity.player.attack.sweep", .8, .7, "Weapon swings"), "slash": ("entity.player.attack.sweep", .5, 1.5, "Knife slashes"), "cut": ("entity.player.attack.strong", .9, 1.3, "Blade cuts"), "stab": ("entity.player.attack.crit", .9, .9, "Blade hits"),
    "chop": ("entity.player.attack.strong", 1, .8, "Blade hits"), "blunt": ("entity.player.attack.knockback", 1, .8, "Weapon strikes"), "butt": ("entity.player.attack.strong", .9, 1.1, "Gun butt strikes"),
    "pry": ("block.iron_trapdoor.open", 1, .7, "Door is pried open"), "breach": ("entity.zombie.break_wooden_door", .6, 1.1, "Door breaks"),
    "target_steel": ("block.bell.use", 1, 1.7, "Steel target rings"), "target_paper": ("item.book.page_turn", 1, 1, "Paper target is changed"), "target_paint": ("item.book.page_turn", 1, .8, "Steel target is painted"),
    "armor_stop": ("item.shield.block", .9, 1.2, "Plate stops a bullet"), "armor_pierce": ("item.shield.break", .9, 1.2, "Bullet goes through a plate"), "armor_on": ("item.armor.equip_generic", 1, 1, "Armor is put on"),
    "clothes_on": ("item.armor.equip_leather", 1, 1, "Clothes are put on"), "goggles": ("block.lever.click", .6, 1.7, "Goggles switch"),
    "bench_make": ("block.smithing_table.use", .8, 1.1, "Workbench used"), "clean": ("item.brush.brushing.generic", 1, 1, "Gun is cleaned")}
# without a take of its own, a sound uses another one's
SHARED = {"shot_sg8": "shot_g12", "shot_k9": "shot_m9c", "shot_mg51": "shot_ap30", "rack_sg8": "rack_iw4", "rack_k9": "rack_m9c", "rack_mg51": "rack_iw4", "shot_lm95": "shot_iw4", "shot_dh2": "shot_iw4", "shot_lm92": "shot_m9c",
          "suppressed_5_8x42": "suppressed_5_56x45", "suppressed_5_8x21": "suppressed_9x19",
          "suppressed_338": "suppressed_7_62x51", "suppressed_45": "suppressed_9x19", "suppressed_12_7x99": "suppressed_7_62x51", "suppressed_4_6x30": "suppressed_9x19", "suppressed_9x39": "suppressed_7_62x39",
          **{f"mag_out_{m}": "magazine_out" for m in ("metal", "polymer", "bakelite", "wood", "drum", "box")},
          **{f"mag_in_{m}": "magazine_in" for m in ("metal", "polymer", "bakelite", "wood", "drum", "box")},
          "rack_lm95": "rack_iw4", "rack_dh2": "rack_iw4", "rack_lm92": "rack_m9c", "shot_iw10": "shot_ap30", "shot_m9k": "shot_m9c", "shot_iw60": "shot_iw4", "shot_suppressed": "suppressed_5_56x45", "rack": "rack_iw4",
          **{f"{s}_{g}": s for s in ("magazine_out", "magazine_in") for g in ("m9k", "ap30", "iw10", "iw60", "mg51")}}


# the guns made on another platform: a shot and an action of their own name, with a take that is there
for _new, _shot, _rack in (("dh7", "ap30", "iw4"), ("lm9", "iw4", "iw4"), ("sr338", "ap30", "ap30"), ("ap50", "ap30", "ap30"), ("vs9", "m9k", "zk47"), ("iw7", "ap30", "iw4"), ("k46", "m9c", "m9c"), ("m45", "m9c", "m9c"), ("hmg12", "ap30", "iw4")):
    for _kind, _like in (("shot", _shot), ("rack", _rack)):
        SOUNDS[f"{_kind}_{_new}"] = SOUNDS[f"{_kind}_{_like}"]
        SHARED[f"{_kind}_{_new}"] = SHARED.get(f"{_kind}_{_like}", f"{_kind}_{_like}")


def index(chosen):
    """sounds.json: the take in the mod's sounds folder where there is one, else the game's own sound. With name_2.ogg and so on beside it, each time one of them plays."""
    def entries(name, event, volume, pitch):
        for take in (name, SHARED.get(name)):
            if take and (chosen / f"{take}.ogg").is_file():
                return [{"name": f"oa:{f}"} for f in (take, *(f"{take}_{i}" for i in range(2, 10))) if (chosen / f"{f}.ogg").is_file()]
        return [{"name": f"minecraft:{event}", "type": "event", "volume": volume, "pitch": pitch}]
    return {n: {"subtitle": f"subtitles.oa.{n}", "sounds": entries(n, *v[:3])} for n, v in SOUNDS.items()}
