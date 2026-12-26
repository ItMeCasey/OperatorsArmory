# Add-ons

Another mod can add guns, parts, rounds, armor, rigs, grenades and melee weapons to Operator's Armory. Its jar holds only its own models, icons, data and names. `examples/addon` is a complete small one: a gun platform with its own magazine and round, and a vest.

## The mod

Order it after `oa` in `neoforge.mods.toml` and call from the constructor:

```java
Content.add("mymod", MyMod.class);
```

Every id in the content is registered as an item `mymod:<name>`, with the workbench, the creative tab, datapack overrides and scripting working as for the built-in ones. A new gun sounds like the IW-4 unless `Content.sound("shot_<gun>", event)` gives it its own.

## Making the files

Describe the content in a Python file (`examples/addon/content.py`) and run, from this repository:

```
python scripts/guns/addon.py mymod path/to/content.py path/to/your/src/main/resources
```

It needs Python with numpy and Pillow. It writes the models, icon sheets, item definitions, `data/mymod/oa_content.json`, the part and round data, workbench recipes and English names.

| In content.py | What it makes |
|---|---|
| `part(name, title, like, gun=, slot=, colors=, extra=, stats=)` | a part copied from one of the mod's, then changed. `gun=` makes it the root of a new gun, `slot=` gives it a socket kind of its own, `extra=` adds boxes |
| `takes(name, old, new)` | a socket of that part now takes another kind |
| `round_like(kind, title, like, **numbers)` | `round_<kind>` and its box |
| `gun(name, tree(...))` | the sample build of a new gun |
| `armor(name, tree(...))` | a sample build of armor |

`extra` boxes and new layouts are written like the ones in `scripts/guns/parts.py`, so a part need not look like the one it copies. The data files can also be written or edited by hand; they are the same format as `common/src/main/resources/data/oa`.

To add a part that goes on the mod's own guns, give it the `like` of the attachment it replaces and, in the client constructor, name its model so every gun can show it:

```java
ArmoryModels.part("mymod:my_sight", Identifier.parse("mymod:item/part/my_sight"), x, y, z); // the seam from its item definition
```

## What an add-on cannot do

- Its attachment shows on the model of one of the mod's guns, but not in that gun's inventory icon.
- Names must be new in the whole generator, not only in the add-on.
- A new platform is copied from an existing one; a new action type or animation needs code in the mod.
- No new armor patterns, guide book pages, loot table entries or placed-on-the-ground layout.
- Item sizes and layouts for placing added things as blocks are the default.

## Try the example

```
./gradlew addonJar -PdevTools
./gradlew runClient -PdevTools -PdevAddon
```
