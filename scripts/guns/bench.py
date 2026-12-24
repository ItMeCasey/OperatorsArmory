"""The Gunsmith Workbench: a steel-framed bench two blocks wide, with a vise, a cutting mat, drawers, a tool board and a lamp.

u runs from the left end to the right end as you stand at the bench, 0 to 32, y up, z from the front edge (0) to the back (16).
"""

def b(u0, u1, y0, y1, z0, z1, m, tilt=None):
    """tilt = (axis, degrees, (u, y, z)). Model x runs from right to left: x = 16 - u."""
    return dict(a=(16 - u1, y0, z0), b=(16 - u0, y1, z1), m=m, rot=(tilt[0], tilt[1], (16 - tilt[2][0], *tilt[2][1:])) if tilt else None)


def drawer(y0, y1):
    return [b(20.4, 29.4, y0, y1, 1.3, 13, "oak2"), b(20.7, 29.1, y0 + .3, y1 - .3, 1.05, 1.5, "oak"), b(23.4, 26.4, (y0 + y1) / 2 - .1, (y0 + y1) / 2 + .25, .5, .8, "steel"),
            b(23.4, 23.8, (y0 + y1) / 2 - .1, (y0 + y1) / 2 + .25, .6, 1.2, "steel"), b(26.0, 26.4, (y0 + y1) / 2 - .1, (y0 + y1) / 2 + .25, .6, 1.2, "steel")]


def boxes():
    e = []
    for u in (.4, 29.6):  # legs with feet
        for z in (.7, 13.3):
            e += [b(u, u + 2, .5, 13, z, z + 2, "frame"), b(u - .2, u + 2.2, 0, .6, z - .2, z + 2.2, "frame2")]
    e += [b(18.4, 20.0, .5, 12, .9, 2.5, "frame"), b(18.4, 20.0, .5, 12, 13.4, 15, "frame"), b(18.2, 20.2, 0, .6, .7, 2.7, "frame2"), b(18.2, 20.2, 0, .6, 13.2, 15.2, "frame2")]
    e += [b(2, 30, 2.2, 3.2, 1.2, 2.2, "frame2"), b(2, 30, 2.2, 3.2, 13.8, 14.8, "frame2"), b(.9, 1.9, 2.2, 3.2, 2.5, 13.5, "frame2"), b(30.1, 31.1, 2.2, 3.2, 2.5, 13.5, "frame2")]
    e += [b(2.2, 18.6, 3.1, 3.6, 1.6, 14.4, "oak2")]  # shelf
    # apron, steel edge and top planks
    e += [b(.5, 31.5, 11.4, 13.2, .8, 1.8, "frame"), b(.5, 31.5, 11.4, 13.2, 14.2, 15.2, "frame"), b(.5, 1.5, 11.4, 13.2, 1.6, 14.4, "frame"), b(30.5, 31.5, 11.4, 13.2, 1.6, 14.4, "frame")]
    e += [b(.1, 31.9, 12.9, 14.0, .1, 15.9, "frame")]
    e += [b(.5, 31.5, 13.6, 14.3, z, z + 2.98, "oak") for z in (.5, 3.5, 6.5, 9.5, 12.5)]
    e += [b(u, u + .5, 11.9, 12.5, .55, .9, "steel") for u in (1.1, 10, 19, 30.4)]
    e += [b(2.2, 3.1, 3.4, 12.2, 1.1, 1.7, "frame2", ("z", 28, (2.6, 7.6, 1.4)))]  # brace
    e += [b(20.0, 29.8, 2.9, 11.5, 1.6, 14.2, "oak2")] + drawer(3.2, 5.8) + drawer(6.0, 8.6) + drawer(8.8, 11.3)
    # ammo can and a crate on the shelf
    e += [b(4.6, 9.6, 3.5, 7.9, 4, 12, "olive"), b(4.4, 9.8, 7.4, 8.4, 3.8, 12.2, "olive2"), b(6.2, 8.0, 5.0, 7.7, 3.6, 4.1, "steel"), b(6.4, 7.8, 8.3, 8.8, 6.8, 9.2, "steel"),
          b(11.4, 17.4, 3.5, 8.3, 4.5, 12.5, "oak"), b(11.2, 12.2, 3.5, 8.5, 4.3, 4.8, "oak2"), b(16.6, 17.6, 3.5, 8.5, 4.3, 4.8, "oak2"), b(12.2, 16.6, 5.6, 6.4, 4.2, 4.6, "oak2")]
    # cutting mat
    e += [b(9.4, 27.6, 14.2, 14.5, 1.6, 12.2, "frame2"), b(9.6, 27.4, 14.3, 14.62, 1.8, 12.0, "mat")]
    # vise on the left
    e += [b(2.0, 7.0, 14.2, 14.9, 2.4, 9.0, "frame2"), b(2.9, 6.1, 14.8, 16.2, 4.0, 8.6, "frame"), b(2.3, 6.7, 16.0, 18.6, 5.6, 8.4, "frame"), b(2.5, 6.5, 18.2, 19.0, 5.4, 6.4, "steel"),
          b(2.3, 6.7, 15.8, 18.6, 1.8, 3.8, "frame"), b(2.5, 6.5, 18.2, 19.0, 3.0, 4.0, "steel"), b(3.8, 5.2, 16.2, 17.4, .6, 6.0, "steel"), b(4.15, 4.85, 13.4, 19.6, .55, 1.15, "steel"),
          b(3.95, 5.05, 13.0, 13.7, .35, 1.35, "frame2"), b(3.95, 5.05, 19.3, 20.0, .35, 1.35, "frame2")]
    # tool board
    e += [b(.8, 1.8, 14.0, 24.2, 14.7, 15.7, "frame"), b(27.0, 28.0, 14.0, 24.2, 14.7, 15.7, "frame"), b(1.6, 27.2, 15.4, 23.6, 15.1, 15.5, "peg"), b(1.0, 27.8, 23.4, 24.3, 14.8, 15.8, "frame"), b(1.0, 27.8, 14.9, 15.7, 14.8, 15.8, "frame")]
    # wrench, hammer, two screwdrivers and a file on the board
    e += [b(3.2, 4.0, 17.4, 21.6, 14.7, 15.1, "steel"), b(2.8, 4.4, 21.3, 22.0, 14.65, 15.12, "steel"), b(2.8, 3.3, 21.9, 22.6, 14.65, 15.12, "steel"), b(3.9, 4.4, 21.9, 22.6, 14.65, 15.12, "steel"), b(2.9, 4.3, 16.6, 17.6, 14.65, 15.12, "steel"),
          b(6.9, 7.6, 16.6, 21.4, 14.6, 15.1, "oak2"), b(5.9, 8.7, 21.2, 22.5, 14.3, 15.12, "frame2"), b(8.5, 9.1, 21.35, 22.35, 14.4, 15.1, "steel"),
          b(10.9, 11.9, 19.6, 22.2, 14.4, 15.1, "handle"), b(11.25, 11.55, 16.8, 19.8, 14.7, 15.0, "steel"), b(13.3, 14.3, 19.9, 22.2, 14.4, 15.1, "handle"), b(13.65, 13.95, 17.6, 20.0, 14.7, 15.0, "steel"),
          b(16.0, 16.8, 17.0, 21.0, 14.8, 15.1, "frame2"), b(16.1, 16.7, 20.8, 22.4, 14.6, 15.12, "oak2")]
    # a barrel and a magazine hung on the right
    e += [b(18.4, 25.6, 20.9, 21.5, 14.5, 15.1, "gun"), b(18.2, 19.0, 20.75, 21.65, 14.4, 15.1, "gun2"), b(19.6, 21.4, 16.6, 19.6, 14.4, 15.1, "poly"), b(19.4, 21.6, 16.4, 16.9, 14.35, 15.12, "poly2"), b(23.0, 24.6, 16.8, 19.6, 14.4, 15.1, "poly"), b(22.8, 24.8, 16.6, 17.0, 14.35, 15.12, "poly2")]
    # lamp
    e += [b(28.6, 31.0, 14.2, 14.8, 11.6, 14.0, "frame2"), b(29.4, 30.2, 14.6, 21.6, 12.4, 13.2, "frame"), b(29.2, 30.4, 21.0, 22.0, 12.2, 13.4, "steel"), b(29.45, 30.15, 21.2, 21.9, 6.4, 12.6, "frame", ("x", 14, (30, 21.5, 12.8))),
          b(28.2, 31.4, 22.0, 23.2, 4.2, 7.4, "olive2"), b(27.8, 31.8, 21.3, 22.2, 3.8, 7.8, "olive"), b(28.4, 31.2, 21.1, 21.45, 4.4, 7.2, "lamp")]
    # oil bottle, and loose rounds behind the vise
    e += [b(28.8, 30.2, 14.2, 16.2, 1.6, 3.0, "handle"), b(29.2, 29.8, 16.1, 16.9, 2.0, 2.6, "steel")]
    e += [r for u, z in ((7.6, 10.4), (8.4, 10.8), (7.9, 11.6)) for r in (b(u, u + .5, 14.25, 15.4, z, z + .5, "brass"), b(u + .1, u + .4, 15.3, 15.8, z + .1, z + .4, "copper"))]
    return e


def halves():
    """The left and the right block of the bench, each in its own 0 to 16. A box across the middle is cut in two."""
    from draw import grown
    left, right = [], []
    for x in grown(boxes()):
        a, c = x["a"], x["b"]
        if x["rot"] or a[0] >= -.1 or c[0] <= .1:
            (left if a[0] + c[0] > 0 else right).append(dict(x, cut=None))
        else:
            left.append(dict(x, a=(0, *a[1:]), cut="west")); right.append(dict(x, b=(0, *c[1:]), cut="east"))
    def shift(x):
        return dict(x, a=(x["a"][0] + 16, *x["a"][1:]), b=(x["b"][0] + 16, *x["b"][1:]), rot=x["rot"] and (x["rot"][0], x["rot"][1], (x["rot"][2][0] + 16, *x["rot"][2][1:])))
    return left, [shift(x) for x in right]


if __name__ == "__main__":  # python bench.py out.png
    import sys

    import numpy as np
    from PIL import Image

    from draw import render, view
    turn = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)  # view() looks at +X; the bench's front looks at -Z
    ims = [render([(boxes(), (0, 0, 0), 0)], view(yaw, pitch) @ turn, 24, (900, 760), (0, 11, 8)) for yaw, pitch in ((0, 0), (-28, 24), (30, 32), (180, 15))]
    sheet = Image.new("RGBA", (1800, 1520), (120, 126, 136, 255))
    for i, im in enumerate(ims):
        sheet.alpha_composite(Image.fromarray(im), (i % 2 * 900, i // 2 * 760))
    sheet.convert("RGB").save(sys.argv[1]); print(len(boxes()), "boxes")
