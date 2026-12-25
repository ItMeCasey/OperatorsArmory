# Scripting

ModJS and KubeJS are optional. Both see an `OperatorsArmory` global in startup and server scripts (`global.OperatorsArmory` for KubeJS,
through a helper file written once to `kubejs/startup_scripts/oa.js`). KubeJS has no 26.3 build yet.

## Recipes and loot

Everything made at the Gunsmith Workbench is a recipe of type `oa:gunsmithing`: datapack JSON, so datapacks and script recipe events add,
change and remove it. Chest loot is in the loot tables `oa:chests/armory` and `oa:extra/<chest>`.

```js
ServerEvents.recipes(event => {
    event.remove({ id: 'oa:gunsmithing/scope' })
    event.custom({
        type: 'oa:gunsmithing',
        ingredients: [{ item: 'minecraft:copper_ingot', count: 1 }, { item: 'minecraft:gunpowder', count: 1 }],
        result: { id: 'oa:round_9_fmj', count: 24 }
    }).id('mypack:cheap_9mm')
})
```

## Parts and rounds

The numbers are in `data/oa/gun_part/<part>.json` and `data/oa/round/<round>.json`. A datapack replaces a whole file; a script changes
single fields. Changes apply at once, reach every player, and are dropped when the script reloads.

```js
OperatorsArmory.changeRound('oa:round_556_fmj', { damage: 10 })
OperatorsArmory.changePart('oa:suppressor', { stats: { noise: -80 } })
OperatorsArmory.resetRound('oa:round_556_fmj')
```

An item from a script or another mod becomes a part or a round with a file of its own, in a datapack
(`data/<namespace>/round/<item>.json`) or from a script:

```js
OperatorsArmory.addRound('mypack:round_556_match', { caliber: '5.56x45', damage: 9, speed: 930, penetration: 0.3, drag: 0.0009 })
OperatorsArmory.addPart('mypack:short_suppressor', { ...everything a part's file has })
```

Grenades work the same way, from `data/oa/grenade/<grenade>.json`, with `changeGrenade`, `addGrenade` and `resetGrenade`:

```js
OperatorsArmory.changeGrenade('oa:grenade_frag', { fuse: 50, radius: 10 })
```

| Field of a grenade | Meaning |
|---|---|
| `kind` | `frag`, `flash` or `smoke` |
| `fuse` | ticks from the throw until it goes off |
| `impact` | `true`: it also goes off at the first hard hit |
| `radius`, `damage` | blocks it reaches, and the damage at its center |
| `duration` | ticks a flash or the smoke lasts |
| `noise` | how far monsters hear it, in blocks |
| `speed` | a factor on how hard it is thrown, 1 when left out |
| `color` | the color of the smoke |

Melee weapons do too, from `data/oa/melee/<weapon>.json`, with `changeMelee`, `addMelee` and `resetMelee`:

```js
OperatorsArmory.changeMelee('oa:baton', { damage: 5, heavy: { stun: 40 } })
```

| Field of a melee weapon | Meaning |
|---|---|
| `damage`, `speed`, `reach` | of a quick hit: damage, hits per second, blocks |
| `heavy.blow` | `stab` or `overhead`: how it is swung |
| `heavy.damage`, `heavy.reach` | of a heavy hit |
| `heavy.windup`, `heavy.stun` | ticks |
| `heavy.behind` | a factor on the damage from behind |
| `heavy.pierce` | the share of armor that does nothing, 0 to 1 |
| `heavy.knockback` | how much further than usual it pushes |
| `heavy.doors` | `none`, `pry` (opens what is in the block tag `oa:pried_open`) or `break` (breaks what is in `oa:breached`) |

`durability` and `tool` are fixed when the game starts. An item added with `addMelee` gets the heavy hit; its quick hit stays what the item itself says.

The block tag `oa:fragile` is what frags break, and the entity type tag `oa:flash_immune` is what cannot be dazed or stunned.

What decides how a gun works:

| Field | On | Meaning |
|---|---|---|
| `modes` | the lower or frame | any of `auto`, `burst` (three shots), `semi`, `pump`, `bolt` and `double`. `pump` and `bolt` are worked after every shot, for `stats.cycle` ticks |
| `tags` | a magazine | `loose`: it stays on the gun and `stats.reload` is the time for one round. `cylinder`: rounds are fired right from it, without a chamber |
| `tags` | any part | `suppressor`, `laser`, `light`, `bipod` (steadies someone who crouches and stands still), `magnifier` (its `sight.zoom` works behind a sight that does not magnify) |
| `stats.pattern`, `stats.heat` | any part | percent wider that pellets spread, percent more that a shot heats the gun |

Optional numbers of a round, all 1 when left out: `velocity`, `recoil`, `accuracy` (lower strays less), `heat`, `wear` and `noise` multiply the gun's own.
`pellets` is how many projectiles it holds, each doing `damage`, and `spread` the angle they fly apart in minutes of angle. `tracer` is a color.

An added magazine is loaded by clicking rounds or an Ammo Box on it in the inventory. An added part changes the gun's numbers, mounts and rails right away. To be drawn on the gun it also needs a resource pack that lists its
model in `assets/oa/items/<receiver>.json`.

Fields inside `stats` are changed one by one. Every other field, lists included, is replaced. A wrong value is logged and the mod's own
number is used.

## Events

`OperatorsArmory.on(name, event => ...)`. A ModJS reload drops the listeners of the scripts being reloaded. In a KubeJS server script,
call `clearListeners()` first.

| Name | When | `target()` | `value()` |
|---|---|---|---|
| `shot` | a gun fires | | |
| `hit` | a bullet hits a mob or player | its entity type | the damage |
| `kill` | one of them is killed by a bullet, a grenade, a heavy hit or a gun butt | its entity type | the damage |
| `reload` | a magazine goes in, or the last loose round | | rounds in the magazine |
| `jam` | a gun jams | `misfire`, `stovepipe` or `double_feed` | |
| `throw` | a grenade is thrown | | |
| `explode` | a grenade goes off | | |
| `strike` | a heavy melee hit or a gun butt lands | the entity type | the damage |
| `armor_hit` | a bullet hits a place the mod's armor covers | the wearer's entity type | the damage that got through |
| `plate_broken` | a plate or other armor part has no condition left | the wearer's entity type | the damage that got through |
| `target_hit` | a bullet hits a paper or steel target | `oa:paper_target` or `oa:steel_target` | the damage a body would have taken, 0 beside the figure |

`player()` is empty when a mob fired the gun.

Every event has `name()`, `player()`, `dimension()`, `x()`, `y()`, `z()`, `gun()` (its lower or frame) and `round()`. For a grenade `gun()` is empty and `round()` is the grenade. For a heavy melee hit `gun()` is empty and `round()` is the weapon; for a gun butt `round()` is empty. `strike`, `hit` and `kill` also
have `distance()` and `headshot()`, and their place is the target's.
`armor_hit` and `plate_broken` have those too, and `armor()` (the part that was hit, such as `oa:plate_steel`), `zone()` (`head`, `face`, `neck`, `chest`, `back`, `sides`, `groin`, `thighs` or `shins`),
`level()` (the part's level before the hit) and `stopped()`.
`target_hit` has `distance()`, `headshot()` and `zone()`, which is empty beside the figure. Every pellet of a shell is a hit of its own.

```js
const points = { head: 10, face: 10, chest: 8, sides: 6, groin: 5 }
OperatorsArmory.on('target_hit', event => {
    console.info(event.player() + ' scored ' + (points[event.zone()] || 1) + ' from ' + Math.round(event.distance()) + ' m')
})
```

`hit` and `kill` have `zone()`, `armor()`, `level()` and `stopped()` too, when a bullet did it: `armor()` is empty where the mod's armor covers nothing, and `stopped()` is false when the
bullet went through. `victim()` is the name of the player who was hit, and empty for a mob.

## Tiring

`OperatorsArmory.affect(playerName, name, effect, ticks)` changes how a player tires for a time, for medicine, food or an injury.

```js
OperatorsArmory.affect(player, 'mypack:pen', { legs: 0.5, arms: 0.5, back: 2 }, 1200)
OperatorsArmory.affect(player, 'mypack:broken_arm', { sway: 2, shake: 0.3 }, 6000)
OperatorsArmory.endEffect(player, 'mypack:broken_arm')
```

| Field | Meaning |
|---|---|
| `legs`, `arms` | multiply what sprinting and jumping, and aiming and heavy hits, cost |
| `back` | multiplies how fast strength returns |
| `sway` | multiplies how far tired arms move the sights |
| `shake` | 0 to 1, moves the sights of rested arms too |

What is left out does not change. Effects with different names work together; the same name again replaces the one before. Both calls give false when the player is not there. Death and leaving the
game end every effect.

## Weight

What a player carries slows them and tires them faster. The mod's parts have their `weight` in `stats`. Any other item gets one, in kilograms for one of it, from
`data/<namespace>/item_weight/<item>.json`:

```json
{ "weight": 0.3 }
```

It counts in the inventory, in the pockets of armor and rigs, in the backpack and in the secure container. Scripts use `changeWeight('minecraft:anvil', 40)`, `resetWeight('minecraft:anvil')` and
`weight('minecraft:anvil')`.

## For other mods

`com.itmecasey.oa.api.Armory` has the same for Java: `onHit(listener)` with who was hit, by whom, the place on the body, whether the bullet went through and the damage; `affect` and `endEffect`;
and `weight(stack)`. Its names and arguments stay as they are.

## Reads

| Call | Gives |
|---|---|
| `events()`, `parts()`, `rounds()`, `grenades()`, `melee()`, `guns()` | the names there are; `guns()` lists the complete guns, such as `iw4` |
| `part(id)`, `round(id)`, `grenade(id)`, `melee(id)` | everything in that file as it is now, or null |
| `statsFor('iw4')` | the numbers of a complete gun |
| `statsFor({part: 'oa:zk47_receiver', parts: {barrel: 'oa:zk47_barrel'}})` | the numbers of any gun, by socket |
| `heldGun(playerName)` | the held gun, or null without one |
| `armor()` | the names of the complete pieces of armor, such as `plate_carrier` |
| `wornArmor(playerName)` | the mod's armor the player wears, by `head`, `chest`, `legs` and `feet`: `part`, `parts`, `condition` (0 to 1), `weight`, `levels` by place, and `pattern` if it was colored |
| `wornClothing(playerName)` | the mod's clothing the player wears, by `hat`, `eyes`, `face`, `top` and `hands`: `part`, and `pattern` if it was colored |
| `carried(playerName)` | what the player carries, by `rig`, `back` and `secure`: `part`, `pattern` if it was colored, and `items`, a list of `item` and `count` |
| `stance(playerName)` | how the player stands: `lean` (-1 left to 1 right), `aiming`, `rested` (the gun lies on something), the strength left in `legs` and `arms` (0 to 1) and `winded` |
| `patterns()` | the names of the colors and camouflage |

Numbers of a gun: `ergonomics`, `verticalRecoil`, `horizontalRecoil`, `velocity`, `accuracy`, `weight`, `noise`, `pattern` and `heating` (both 1 for no change).

`heldGun` gives `gun`, `part` and `parts` (nested, as `statsFor` takes them), `rounds`, `capacity`, `loaded` (the rounds, the next one
last), `chamber` (always empty on a gun with a cylinder), `mode`, `jam`, `heat` (0 to 1), `condition` (0 to 1), `lamp` and `stats`.
