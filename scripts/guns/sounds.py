"""Every sound the mod plays."""

# sound: the game's sound it stands in for, volume, pitch and subtitle. A take chosen on the listening page is a file in the mod and wins over it
SOUNDS = {
    "shot_iw4": ("entity.firework_rocket.blast", 1, .75, "Rifle fires"), "shot_zk47": ("entity.firework_rocket.large_blast", 1, .85, "Rifle fires"), "shot_m9c": ("entity.firework_rocket.blast", .9, 1.25, "Pistol fires"),
    "shot_g12": ("entity.firework_rocket.large_blast", 1, .65, "Shotgun fires"), "shot_m9k": ("entity.firework_rocket.blast", .9, 1.1, "Submachine gun fires"), "shot_ap30": ("entity.firework_rocket.large_blast", 1, .75, "Rifle fires"),
    "shot_iw10": ("entity.firework_rocket.large_blast", 1, .95, "Rifle fires"), "shot_iw60": ("entity.firework_rocket.blast", 1, .65, "Machine gun fires"), "shot_r6": ("entity.firework_rocket.large_blast", .95, 1.2, "Revolver fires"),
    "pump": ("block.piston.extend", .6, 1.8, "Pump cycles"), "bolt": ("block.iron_trapdoor.close", .7, 1.8, "Bolt cycles"),
    "shot_suppressed": ("entity.breeze.shoot", .8, 1.7, "Suppressed shot"), "dry": ("block.dispenser.fail", .7, 1.7, "Trigger clicks"), "rack": ("block.iron_trapdoor.open", .7, 1.6, "Action cycles"),
    "magazine_out": ("item.crossbow.loading_start", .9, 1.2, "Magazine comes out"), "magazine_in": ("item.crossbow.loading_end", 1, 1.1, "Magazine clicks in"), "load_round": ("block.chain.place", .6, 1.7, "Round clicks in"),
    "mode": ("block.lever.click", .6, 1.7, "Switch clicks"), "hit": ("entity.arrow.hit", .7, 1.3, "Bullet hits"), "bench_mount": ("item.armor.equip_iron", .9, 1.2, "Part goes on"), "bench_remove": ("item.armor.equip_chain", .9, 1.1, "Part comes off"),
    "bench_make": ("block.smithing_table.use", .8, 1.1, "Workbench used"), "clean": ("item.brush.brushing.generic", 1, 1, "Gun is cleaned")}


def index(chosen):
    """sounds.json: the take in the mod's sounds folder where there is one, else the game's own sound."""
    def entry(name, event, volume, pitch):
        if (chosen / f"{name}.ogg").is_file():
            return {"name": f"oa:{name}"}
        return {"name": f"minecraft:{event}", "type": "event", "volume": volume, "pitch": pitch}
    return {n: {"subtitle": f"subtitles.oa.{n}", "sounds": [entry(n, *v[:3])]} for n, v in SOUNDS.items()}
