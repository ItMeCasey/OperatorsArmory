"""What another mod's content.py uses to add parts, rounds and armor to the generator. See docs/addons.md.

A new thing starts as a copy of one of the mod's own and is then changed. Nothing here runs when the mod's own assets are made."""
import os
import runpy

from parts import PARTS, SAMPLES, takes, tree  # noqa: F401  for content files

NEW = []  # the names of what was added, in order
BUILDS, ARMORS = {}, {}
HELD = {}  # a new gun is held like the one it was made from


def part(name, title, like, *, gun=None, colors=(), extra=(), stats=(), slot=None):
    """A part made from `like`. gun: it is the root of a new gun. slot: it goes only into a socket of this new kind. colors: materials to swap. stats: numbers to change."""
    from parts import recolored
    from stats import GUNS, MAGAZINES, STATS, TAGS
    from armor import GUARDS
    from goods import RECIPES
    assert name not in PARTS, f"{name} is there already; names are one namespace in the generator"
    made = dict(PARTS[like], title=title, boxes=[*recolored(PARTS[like]["boxes"], dict(colors)), *extra], like=PARTS[like].get("like", like))
    made["sockets"], made["rails"] = dict(made["sockets"]), dict(made["rails"])
    if gun:
        made.update(gun=gun, gun_title=title)
        HELD[gun] = PARTS[like]["gun"]
    if slot:
        made.update(fits=(slot,), slot=slot, layer=PARTS[like].get("layer", PARTS[like]["slot"]))
    PARTS[name] = made
    STATS[name] = dict(STATS[like], **dict(stats))
    for table in (GUNS, MAGAZINES, TAGS, GUARDS, RECIPES):
        if like in table:
            table[name] = table[like]
    NEW.append(name)
    if "worn" in made and "clothes" not in made:
        _alone(name, tree(name))


def _alone(name, build):
    from parts import CHOICES
    CHOICES[name] = lambda **chosen: build, {}


def round_like(kind, title, like, **numbers):
    """A round called round_<kind> and its box, made from the mod's round `like` (such as round_9x19_fmj), with these numbers changed."""
    import rounds
    loose, box = f"round_{kind}", f"box_{kind}"
    liked = like.replace("round_", "box_", 1)
    caliber, base = rounds.ROUNDS[like]
    rounds.ROUNDS[loose] = (numbers.pop("caliber", caliber), dict(base, **numbers))
    rounds.TITLES[loose], rounds.TITLES[box] = title, f"{title} Box"
    for new, old in ((loose, like), (box, liked)):
        from goods import RECIPES
        rounds.PICTURES[new], rounds.RECIPES[new] = rounds.PICTURES[old], rounds.RECIPES[old]
        RECIPES[new] = rounds.RECIPES[old]
    rounds.LIKE[box] = liked
    NEW.extend((loose, box))


def gun(name, build):
    """The sample build of a new gun, as tree(...), under the gun's own name. It is in the creative tab."""
    SAMPLES[name] = BUILDS[name] = build
    _alone(name, build)


def armor(name, build):
    """A sample build of a new piece of armor, under its root part's name."""
    ARMORS[name] = build
    _alone(name, build)


def load():
    if os.environ.get("OA_ADDON") and not NEW:
        runpy.run_path(os.environ["OA_ADDON"], run_name="content")
