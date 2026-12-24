"""The two targets of the firing range: a paper sheet with a figure on it, and steel plates in the shape of one. Two blocks high, the front to the north."""


def b(x0, x1, y0, y1, z0, z1, m):
    return dict(a=(x0, y0, z0), b=(x1, y1, z1), m=m, rot=None)


def paper():
    e = [b(x, x + 2, 0, .9, 3, 13, "oak2") for x in (1, 13)] + [b(1.4, 14.6, .2, .8, 7.6, 9.6, "oak2")]  # feet
    e += [b(x, x + 1, .6, 31.8, 8.3, 9.3, "oak") for x in (1.7, 13.3)] + [b(1.5, 14.5, y, y + .9, 8.4, 9.1, "oak2") for y in (2.6, 15.4, 30.4)]
    e += [b(2, 14, 2, 31.4, 7.4, 8.2, "paper")]
    figure = [(5, 11, 3, 12.6), (3.5, 12.5, 12.4, 22.6), (4.4, 11.6, 22.4, 23.6), (7, 9, 23.4, 24.6), (5.4, 10.6, 24.4, 30.4)]
    e += [b(x0, x1, y0, y1, 7.37, 7.8, "dark") for x0, x1, y0, y1 in figure]
    # the middle of the chest and of the head
    e += [b(6.2, 9.8, 17.0, 20.8, 7.34, 7.8, "poly2"), b(7.2, 8.8, 18.1, 19.7, 7.31, 7.8, "red2"), b(7.3, 8.7, 26.6, 28.0, 7.34, 7.8, "red2")]
    e += [b(x, x + .5, y, y + .5, 7.2, 7.8, "steel") for x in (2.3, 13.2) for y in (2.4, 30.5)]
    return e


def steel():
    e = [b(x, x + 2, 0, .9, 3, 13, "frame2") for x in (1.5, 12.5)] + [b(1.5, 14.5, .2, 1.0, 7.4, 9.4, "frame2")]
    e += [b(x, x + 1.1, .8, 23, 8.6, 9.7, "frame") for x in (4.4, 10.5)] + [b(4.2, 11.8, y, y + 1, 8.5, 9.6, "frame") for y in (5.6, 13, 21)] + [b(7.4, 8.6, 21.4, 28.4, 8.5, 9.5, "frame")]
    e += [b(3, 13, 8, 23.8, 7.4, 8.4, "lamp2"), b(5.2, 10.8, 24, 30.4, 7.4, 8.4, "lamp2")]
    e += [b(6.2, 9.8, 16.8, 20.4, 7.36, 7.9, "handle"), b(7.0, 9.0, 26.4, 28.4, 7.36, 7.9, "handle")]
    e += [b(x, x + .8, y, y + .8, 7.2, 8.0, "steel") for x in (4.5, 10.7) for y in (9.2, 21.8)]
    return e


TARGETS = {"paper_target": (paper, "Paper Target", ["PP", "PP", "SS"], {"P": "minecraft:paper", "S": "minecraft:stick"}, "axe"),
           "steel_target": (steel, "Steel Target", ["II", "II", "BB"], {"I": "minecraft:iron_ingot", "B": "minecraft:iron_bars"}, "pickaxe")}


def halves(whole):
    """The lower and the upper block, each in its own 0 to 16. A box across the middle is cut in two."""
    lower, upper = [], []
    for x in whole:
        (x0, y0, z0), (x1, y1, z1) = x["a"], x["b"]
        if y0 < 16:
            lower.append(dict(x, b=(x1, min(y1, 16), z1), cut="up" if y1 > 16 else None))
        if y1 > 16:
            upper.append(dict(x, a=(x0, max(y0, 16) - 16, z0), b=(x1, y1 - 16, z1), cut="down" if y0 < 16 else None))
    return lower, upper
