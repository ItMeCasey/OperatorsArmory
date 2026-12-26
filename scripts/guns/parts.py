"""Every gun part: boxes, sockets and names. The 3D models, the icon sprites and the socket data in the mod all come from this file.

1 unit = 15 mm. -Z is the muzzle, +Y up, +X the gun's right side. A part's origin (0, 0, 0) is its mounting seam, and a socket says where the
origin of the part mounted there goes. Later boxes are drawn a hair larger, so a detail always wins over the plate it lies on.
"""
import math

PARTS = {}
MM = 1 / 15.0
SHORT = .8  # rifle barrels against their real length
# Real proportions look like sticks next to a player whose arm is 4 units wide, so everything is thicker than life.
WIDE, ROUND, DEEP = 1.7, 1.35, 1.35  # DEEP: handguards hang lower under the barrel


def b(hw, y0, y1, z0, z1, m, tilt=None, x=0.0):
    """A box centered on x: half width, bottom, top, front, rear, material. tilt = (degrees, y, z): positive swings the bottom to the rear."""
    return dict(a=(x - hw, y0, z0), b=(x + hw, y1, z1), m=m, rot=("x", -tilt[0], (x, tilt[1], tilt[2])) if tilt else None)


def s(hw, t, y0, y1, z0, z1, m, sides="rl", tilt=None):
    """A plate of thickness t lying on the outside of a body of half width hw, on the right, the left or both."""
    return [b(t / 2, y0, y1, z0, z1, m, tilt, x=(hw + t / 2 - .02) * (1 if side == "r" else -1)) for side in sides]


def tube(r, z0, z1, m, y=0.0, x=0.0):
    """A barrel, can or scope body: one square box, a little narrower than 2r so it carries the same bulk as a round one."""
    w = r * .92
    return [dict(a=(x - w, y - w, z0), b=(x + w, y + w, z1), m=m, rot=None, tube=(x, y))]


def rail(z0, z1, top, m="gun2", hw=.7, down=False):
    """An accessory rail whose teeth end at `top`, on a continuous base strip."""
    k = -1 if down else 1
    def slab(h, lo, hi, a, c):
        y = sorted((top + k * lo, top + k * hi))
        return b(h, y[0], y[1], a, c, m)
    out = [slab(hw - .14, -.55, -.24, z0, z1)]
    z = z0 + .1
    while z + .6 <= z1:
        out.append(slab(hw, -.34, 0, z, z + .6))
        z += 1.1
    return out


PITCH = 1.1  # from one rail position to the next
FACE = {"up": 0, "left": 90, "down": 180, "right": 270}  # turns around the barrel axis


def mounts(face, y, z0, z1, kind, x=0.0):
    """The positions along a rail drawn with rail(z0, z1, ...), numbered from the front. x and y are where a part's seam goes."""
    return dict(at=(x, y, z0 + .4), count=int((z1 - z0 - .7) / PITCH + 1e-6) + 1, pitch=PITCH, face=face, kind=kind)


def part(name, title, slot, boxes, sockets=None, **k):
    slot = (slot,) if isinstance(slot, str) else tuple(slot)
    PARTS[name] = dict(title=title, fits=slot, slot=slot[0], boxes=boxes, sockets=sockets or {}, **{"rails": {}, **k})


# ================================================================= Ironworks IW-4
part("iw4_lower", "Ironworks IW-4 Lower Receiver", "root", [
    b(.68, -2.9, -1.2, -1.4, 5.9, "gun"), b(.84, -4.3, -1.2, -5.3, -1.2, "gun"), b(.78, -3.6, -1.25, -5.55, -5.2, "gun"),
    b(.92, -4.55, -4.15, -5.5, -1.1, "gun2"), b(.76, -1.5, -1.2, -5.4, 6.4, "gun2"),
    *s(.84, .1, -3.9, -1.7, -4.9, -4.5, "gun2"), *s(.84, .1, -3.9, -1.7, -3.5, -3.1, "gun2"), *s(.84, .1, -3.9, -1.7, -2.1, -1.7, "gun2"),
    b(.24, -4.3, -4.08, -1.3, 2.5, "gun2"), b(.24, -4.2, -2.8, 2.2, 2.5, "gun2"),
    b(.13, -3.2, -2.7, .75, 1.1, "steel"), b(.13, -3.75, -3.1, .6, .92, "steel"),
    b(.7, -3.7, -2.5, 2.4, 4.7, "gun"), b(.62, -2.7, -1.2, 4.6, 6.1, "gun"),
    b(.8, -2.6, .55, 5.9, 7.0, "gun"), b(.86, -.5, .5, 6.3, 6.95, "gun2"),
    *s(.68, .16, -2.35, -1.95, -.95, -.35, "steel", "r"), *s(.68, .1, -2.55, -1.75, -1.15, -.15, "gun2", "r"),
    *s(.68, .22, -1.9, -1.55, 2.5, 3.6, "gun2"), *s(.68, .28, -1.98, -1.5, 2.4, 2.85, "steel"),
    *s(.68, .08, -2.3, -2.05, .9, 1.15, "steel"), *s(.68, .08, -1.95, -1.7, 1.6, 1.85, "steel"),
    *s(.68, .2, -2.3, -1.4, -.9, -.45, "gun2", "l"), *s(.84, .06, -1.5, -1.25, -5.0, -4.75, "steel"),
], dict(upper=((0, -1.2, 0), "iw4_upper"), mag=((0, -4.4, -3.3), "iw4_mag"), grip=((0, -3.6, 3.6), "iw4_grip"), tube=((0, 0, 7), "iw4_tube")),
    gun="iw4", gun_title="Ironworks IW-4")
part("iw4_upper", "Ironworks IW-4 Upper Receiver", "iw4_upper", [
    b(.76, 0, 2.3, -5.6, 6.8, "gun"), b(.6, 2.2, 2.55, -5.9, 6.7, "gun"), *tube(1.0, -6, -5.1, "gun2", 1.2), b(.7, .1, .45, -5.5, 6.7, "gun2"),
    *s(.76, .06, .7, 1.75, -3.9, -.1, "black", "r"), *s(.76, .1, .95, 1.5, -3.6, -1.1, "steel", "r"), *s(.76, .12, 1.1, 1.3, -1.0, -.4, "gun2", "r"),
    *s(.76, .2, .28, .68, -3.9, -.1, "gun2", "r"), *s(.76, .12, 1.75, 1.95, -4.0, 0, "gun2", "r"),
    *s(.76, .5, .9, 1.9, .3, .9, "gun", "r"), *s(.76, .3, .8, 1.9, .8, 1.4, "gun", "r"),
    *tube(.36, 2.5, 4.6, "gun2", 1.35, .95), *tube(.42, 4.4, 5.0, "steel", 1.35, .95),
    *s(.76, .1, .5, 1.9, -4.8, -4.3, "gun2", "l"), *s(.76, .06, .75, 1.7, -3.8, 4.8, "gun2", "l"),
    b(.4, -.35, .1, -5.1, -4.4, "gun2"), b(.4, -.35, .1, 5.0, 5.6, "gun2"),
    *rail(-5.9, 6.6, 3.05)],
    dict(barrel=((0, 1.2, -6), "iw4_barrel"), handguard=((0, 1.2, -6), "iw4_handguard"), handle=((0, 2.15, 6.8), "iw4_handle")),
    rails=dict(top=mounts("up", 2.9, -5.9, 6.6, "rail_top")))
part("iw4_handle", "Ironworks IW-4 Charging Handle", "iw4_handle", [
    b(.34, -.22, .24, -3, .3, "gun2"), b(1.2, -.2, .3, .1, .55, "gun2"), b(.5, -.26, .36, .05, .75, "gun"),
    b(.24, -.26, .34, -.35, .7, "steel", x=-1.15), b(.24, -.26, .34, .05, .7, "gun2", x=1.15)])


def iw_barrel(name, title, inches, gas, slot="iw4_barrel", thick=0):
    n = inches * 25.4 * MM * SHORT
    part(name, title, slot, [
        *tube(.72 + thick, -1.3, 0, "steel"), *tube(.82 + thick, -1.0, -.6, "steel"), *tube(.55 + thick, -gas + .6, -1.2, "gun"), *tube(.5 + thick, -gas - .9, -gas + .7, "gun2"),
        *tube(.41 + thick, -n + .9, -gas - .8, "gun"), *tube(.32, -n, -n + 1.0, "steel"), *tube(.36, -n + .2, -n + .3, "gun2"), *tube(.36, -n + .5, -n + .6, "gun2")],
        dict(muzzle=((0, 0, -n + .9), "muzzle"), gas=((0, 0, -gas), "iw4_gas")), length=n)


iw_barrel("iw4_barrel_short", 'Ironworks IW-4 10.3" Barrel', 10.3, 9.2)
iw_barrel("iw4_barrel_long", 'Ironworks IW-4 14.5" Barrel', 14.5, 9.2)
part("iw4_gas_block", "Ironworks IW-4 Gas Block", "iw4_gas", [
    *tube(.62, -.7, .7, "gun2"), b(.3, .3, .82, -.55, .6, "gun2"), b(.1, .56, .76, .5, 9.0, "steel"), b(.2, -.72, -.5, -.4, -.1, "steel"), b(.2, -.72, -.5, .15, .45, "steel")])


def handguard(name, title, mm, quad, slot="iw4_handguard", encloses=("iw4_barrel", "iw4_gas")):
    n = mm * MM
    r = 1.12
    e = [b(r - .3, r - .3, r, -n, 0, "gun"), b(r - .34, -r, -r + .22, -n, 0, "gun")]
    for side in (1, -1):
        x = side * (r - .1)
        e += [b(.1, .52, r - .3, -n, 0, "gun", x=x), b(.1, -.16, .16, -n, 0, "gun", x=x), b(.1, -r + .3, -.52, -n, 0, "gun", x=x),
              b(.16, r - .42, r - .16, -n, 0, "gun2", x=side * (r - .3)), b(.16, -r + .1, -r + .36, -n, 0, "gun2", x=side * (r - .3)),
              b(.06, -.54, .54, -n + .02, -.02, "black", x=side * (r - .2))]
        z = -n
        while z < -.3:
            w = .55 if z > -n else .7
            e.append(b(.1, -.7, .7, z, min(0, z + w), "gun", x=x))
            z += 2.15 if not quad else 2.9
        if quad:
            z = -n + .1
            e.append(b(.1, -.42, .42, -n, -.3, "gun2", x=side * (r + .05)))
            while z + .6 <= -.3:
                e.append(b(.13, -.62, .62, z, z + .6, "gun2", x=side * (r + .14)))
                z += PITCH
    e += [b(r + .03, -.55, .75, -1.1, -.1, "gun2"), *s(r, .1, -.1, .15, -.75, -.45, "steel"), *rail(-n, -.05, 1.85)]
    if quad:
        e += rail(-n, -1.2, -r - .32, down=True)
        rails = dict(left=mounts("left", 0, -n, -.3, "rail_side", -r - .18), right=mounts("right", 0, -n, -.3, "rail_side", r + .18), bottom=mounts("down", -r - .17, -n, -1.2, "rail_under"))
    else:  # slots that rail sections bolt onto
        count = int((n - 1.4) / 2.15) + 1
        e += [b(.3, -r - .02, -r + .1, -n + .7 + 2.15 * i, min(-.3, -n + 2.05 + 2.15 * i), "black") for i in range(count)]
        rails = {f"mount_{k}": dict(at=(x, y, -n + 1.4), count=count, pitch=2.15, face=face, kind="mlok") for k, face, x, y in (("left", "left", -r + .03, 0), ("right", "right", r - .03, 0), ("bottom", "down", 0, -r + .03))}
    part(name, title, slot, e, rails=dict(top=mounts("up", 1.7, -n, -.05, "rail_top"), **rails), length=n, encloses=encloses, hollow=True)


handguard("iw4_handguard_slotted", "MagCore Slotted Handguard", 185, False)
handguard("iw4_handguard_quad", "Ironworks IW-4 Quad Rail", 150, True)
part("iw4_tube", "Ironworks IW-4 Buffer Tube", "iw4_tube", [
    *tube(.58, 0, 8.2, "gun2"), *tube(.6, .02, .5, "gun"), b(.3, -.86, -.4, .5, 8.0, "gun2"), *[b(.18, -.9, -.6, z, z + .3, "black") for z in (2.2, 3.5, 4.8, 6.1, 7.4)],
    b(.86, -.5, .5, .05, .4, "gun2")], dict(stock=((0, 0, 2.6), "iw4_stock")))
part("iw4_stock_adjustable", "MagCore Adjustable Stock", "iw4_stock", [
    b(.68, -.75, .82, 0, 9.0, "poly"), b(.52, .75, 1.0, .5, 9.0, "poly"), b(.74, .0, .5, 1.4, 8.6, "poly2"), *s(.72, .08, .14, .36, 2.0, 4.4, "black"), *s(.72, .08, .14, .36, 5.2, 7.6, "black"),
    b(.44, -1.7, -.7, .2, 3.0, "poly"), b(.5, -2.3, -1.6, 1.2, 2.7, "poly2"), b(.4, -2.5, -1.3, 2.4, 9.3, "poly", (-31, -1.7, 2.5)), b(.46, -1.6, -.7, 3.0, 8.8, "poly"),
    b(.6, -6.0, 1.0, 8.0, 9.3, "poly"), b(.7, -6.15, 1.05, 9.2, 9.75, "black"), *[b(.74, y, y + .22, 9.3, 9.8, "poly2") for y in (-5.5, -4.6, -3.7, -2.8, -1.9, -1.0, -.1)],
    *s(.44, .1, -1.5, -1.1, .9, 1.4, "steel")])
part("iw4_stock_fixed", "Ironworks IW-4 Fixed Stock", "iw4_stock", [
    b(.74, -.95, .95, -2.0, 11.2, "poly"), b(.6, .9, 1.08, -1.6, 11.0, "poly"), b(.7, -2.6, .75, -.9, 11.4, "poly", (-13, -.9, -.9)), b(.7, -2.6, -.9, 5.4, 11.25, "poly"), b(.7, -4.1, -2.5, 8.6, 11.25, "poly"),
    *s(.7, .06, -.6, .55, -.6, 10.4, "poly2"), b(.76, -5.45, 1.1, 11.1, 11.6, "black"), *[b(.79, y, y + .24, 11.2, 11.65, "poly2") for y in (-4.5, -3.5, -2.5, -1.5, -.5, .4)],
    b(.24, -4.9, -4.2, 9.2, 9.9, "steel")])
part("iw4_grip", "MagCore Pistol Grip", "iw4_grip", [
    b(.62, -5.3, .55, -.95, 1.2, "poly", (24, 0, 0)), b(.68, -4.5, -1.0, -.7, .95, "poly2", (24, 0, 0)), *[b(.7, y, y + .16, -.62, .88, "poly", (24, 0, 0)) for y in (-4.2, -3.6, -3.0, -2.4, -1.8, -1.3)],
    b(.5, -.7, 1.0, 1.0, 1.95, "poly"), b(.5, -.2, .9, 1.7, 2.5, "poly"), b(.66, -5.75, -5.2, -1.05, 1.35, "black", (24, 0, 0)), b(.4, -1.3, -.4, -1.2, -.8, "poly", (24, 0, 0))])
part("iw4_magazine", "MagCore IW-4 30-Round Magazine", "iw4_mag", [
    b(.56, -2.4, 1.7, -1.7, 1.7, "poly"), b(.54, -5.2, -2.2, -1.7, 1.7, "poly", (-8, -2.3, 1.7)), b(.53, -8.1, -4.9, -2.12, 1.28, "poly", (-15, -5.0, 1.3)),
    *s(.55, .08, -5.0, -.6, -1.2, -.85, "poly2", tilt=(-6, -2.3, 1.7)), *s(.55, .08, -5.0, -.6, .75, 1.1, "poly2", tilt=(-6, -2.3, 1.7)),
    *[b(.6, y, y + .26, -1.62, 1.62, "poly2", (-8, -2.3, 1.7)) for y in (-2.9, -3.7, -4.5)], *[b(.59, y, y + .26, -2.05, 1.2, "poly2", (-15, -5.0, 1.3)) for y in (-5.7, -6.5, -7.3)],
    b(.66, -8.7, -8.0, -2.35, 1.45, "poly2", (-15, -5.0, 1.3)), b(.3, 1.6, 1.95, -1.5, 1.2, "brass"), b(.2, 1.65, 2.0, -1.7, -1.3, "copper")])

# ================================================================= Zarya ZK-47
part("zk47_receiver", "Zarya ZK-47 Receiver", "root", [
    b(.86, -2.3, .55, -7.5, 9.4, "gun"), b(.92, .3, .58, -7.4, 9.3, "gun2"), b(.88, -2.4, -2.1, -7.3, 9.2, "gun2"), b(.9, -2.2, .7, -7.52, -5.9, "gun2"), b(.9, -2.1, .75, 8.2, 9.5, "gun2"),
    b(.8, .5, 1.95, -7.5, -6.1, "gun2"), b(.5, 1.9, 2.3, -7.3, -6.3, "gun2"), b(.32, 2.2, 2.55, -7.2, -4.6, "gun"), b(.5, 2.4, 2.56, -5.1, -4.7, "steel"), b(.16, 2.5, 2.86, -5.1, -4.7, "steel", x=.34), b(.16, 2.5, 2.86, -5.1, -4.7, "steel", x=-.34),
    *s(.88, .16, -.95, -.55, -.6, 4.4, "gun2", "r"), *s(.88, .2, -1.0, -.2, 4.0, 4.9, "gun2", "r"), *s(.88, .34, -.95, -.65, -1.0, -.4, "steel", "r"),
    *s(.88, .12, -.05, .3, -4.6, 3.8, "black", "r"), *s(.88, .16, .0, .25, -4.2, -1.0, "steel", "r"), *s(.9, .75, .02, .3, -1.3, -.85, "steel", "r"),
    *s(.86, .05, -1.9, -.9, -4.9, -2.3, "gun2"),
    *[r for y, z in ((-.2, -7.0), (-1.6, -7.0), (-1.6, -6.2), (-.4, 8.7), (-1.7, 8.7), (-1.8, 1.2), (-1.8, 6.6)) for r in s(.9, .08, y, y + .3, z, z + .3, "steel")],
    b(.26, -4.25, -3.9, .0, 3.8, "gun2"), b(.26, -4.2, -2.2, -.3, .1, "gun2"), b(.26, -4.2, -2.2, 3.55, 3.9, "gun2"), b(.13, -3.6, -2.2, 1.7, 2.02, "steel"), b(.13, -3.85, -3.4, 1.45, 1.78, "steel"),
    b(.3, -3.5, -2.2, -1.0, -.65, "gun2")],
    dict(barrel=((0, .2, -7.5), "zk47_barrel"), gas_tube=((0, 1.55, -7.5), "zk47_gas_tube"), handguard=((0, 0, -7.5), "zk47_handguard"), cover=((0, .55, -6.0), "zk47_cover"),
         stock=((0, -.75, 9.5), "zk47_stock"), grip=((0, -2.3, 5.6), "zk47_grip"), mag=((0, -2.3, -3.6), "zk47_mag")), gun="zk47", gun_title="Zarya ZK-47")
_n = 415 * MM * SHORT
part("zk47_barrel", "Zarya ZK-47 Barrel", "zk47_barrel", [
    *tube(.6, -2.6, 0, "gun2"), *tube(.42, -_n + .9, -2.5, "gun"), *tube(.32, -_n, -_n + 1, "steel"), *tube(.55, -15.7, -14.1, "gun2"), b(.42, .2, 1.95, -15.5, -14.0, "gun2"), b(.5, .95, 1.85, -14.7, -13.9, "gun2"),
    *tube(.54, -_n + 1.9, -_n + 3.7, "gun2"), b(.3, .3, 1.5, -_n + 2.2, -_n + 3.4, "gun2"), b(.08, 1.4, 2.5, -_n + 2.7, -_n + 2.9, "steel"),
    b(.09, 1.4, 2.75, -_n + 2.3, -_n + 3.2, "gun2", x=.33), b(.09, 1.4, 2.75, -_n + 2.3, -_n + 3.2, "gun2", x=-.33), b(.12, -.75, -.55, -_n + 2.4, -4, "steel")],
    dict(muzzle=((0, 0, -_n + .9), "muzzle")), length=_n)
part("zk47_gas_tube", "Zarya ZK-47 Gas Tube", "zk47_gas_tube", [
    *tube(.42, -13.98, 0, "gun2"), b(.72, -.45, .5, -10.4, -.6, "wood"), b(.6, .42, .72, -10.2, -.7, "wood"), b(.76, -.2, .1, -9.4, -1.6, "wood2"), b(.76, -.5, .74, -10.9, -10.3, "gun2"), b(.76, -.5, .74, -.7, -.2, "gun2"),
    *[b(.46, .2, .46, z, z + .3, "black") for z in (-13.4, -12.6, -11.8)]])
part("zk47_handguard_wood", "Zarya ZK-47 Wood Handguard", "zk47_handguard", [
    b(1.0, -1.5, .75, -11.0, -.3, "wood"), b(1.08, -1.25, .4, -10.4, -.6, "wood"), b(.8, -1.68, -1.4, -10.0, -.5, "wood"), *s(1.08, .1, -.75, -.1, -9.4, -1.6, "wood2"), *s(1.08, .06, .15, .3, -10.2, -.8, "wood2"),
    b(1.04, -1.55, .8, -11.5, -10.9, "gun2"), b(1.04, -1.4, .7, -.4, 0, "gun2")], rails=dict(under=dict(at=(0, -1.6, -8.0), count=1, pitch=3, face="down", kind="rail_under")), length=11.5, encloses=("zk47_barrel",))
part("zk47_handguard_rail", "Zarya ZK-47 Railed Handguard", "zk47_handguard", [
    b(1.0, -1.5, .75, -11.4, 0, "gun"), *s(1.0, .06, -1.0, .35, -10.9, -5.6, "black"), *s(1.0, .06, -1.0, .35, -4.8, -.7, "black"), *s(1.0, .12, -.5, -.15, -11.0, -.6, "gun2"),
    *[r for z in (-9.6, -7.3, -3.9, -2.2) for r in s(1.0, .12, -1.1, .45, z, z + .4, "gun2")], b(1.05, -1.55, .8, -11.5, -10.9, "gun2"), b(1.05, -1.55, .8, -.5, 0, "gun2"), *rail(-11.3, -.4, -1.95, down=True)],
    rails=dict(bottom=mounts("down", -1.8, -11.3, -.4, "rail_under")), length=11.5, encloses=("zk47_barrel",))
part("zk47_cover", "Zarya ZK-47 Dust Cover", "zk47_cover", [
    b(.82, 0, .95, 0, 15.2, "gun"), b(.66, .85, 1.28, .1, 15.0, "gun"), b(.4, 1.2, 1.42, .2, 14.8, "gun"), *[b(z_[0], z_[1], z_[2], z, z + .3, "gun2") for z in (3.0, 7.0, 11.0) for z_ in ((.85, 0, .98), (.69, .85, 1.31), (.43, 1.2, 1.45))],
    b(.84, 0, .18, .1, 15.1, "gun2"), b(.3, .4, .9, 15.1, 15.4, "steel")])
part("zk47_cover_rail", "Volga Railed Dust Cover", "zk47_cover", [
    b(.82, 0, .95, 0, 15.2, "gun"), b(.68, .85, 1.35, .1, 15.0, "gun"), b(.84, 0, .18, .1, 15.1, "gun2"), *[r for z in (1.4, 5.4, 9.4, 13.2) for r in s(.8, .1, .25, .8, z, z + .7, "gun2")], b(.3, .4, .9, 15.1, 15.4, "steel"),
    *rail(.2, 14.8, 1.85)], rails=dict(top=mounts("up", 1.7, .2, 14.8, "rail_top")))
part("zk47_stock_wood", "Zarya ZK-47 Wood Stock", "zk47_stock", [
    b(.64, -1.0, 1.0, -.5, 2.0, "wood"), b(.68, -1.15, .95, .6, 15.4, "wood", (-5, 0, .6)), b(.68, -2.3, -.6, 1.6, 15.6, "wood", (-10, -.9, 1.6)), b(.66, -3.0, -1.2, 9.4, 15.0, "wood", (-8, -1.0, 6)),
    *s(.68, .06, -.7, -.3, 3.2, 14.2, "wood2", tilt=(-7, 0, .6)), *s(.68, .06, -1.6, -1.3, 5.0, 14.2, "wood2", tilt=(-9, 0, .6)), b(.72, -5.2, -.25, 14.9, 15.7, "gun2"), b(.2, -4.6, -3.9, 11.6, 12.3, "steel")])
part("zk47_stock_folding", "Zarya ZK-47 Folding Stock", "zk47_stock", [
    b(.76, -1.1, 1.0, -.1, 1.3, "gun2"), *tube(.4, .2, 1.1, "steel", 0, .75), b(.26, .1, .8, 1.2, 14.2, "gun"), b(.26, -.7, 0, 1.2, 14.6, "gun", (-19, -.2, 1.2)), b(.24, -2.0, .4, 7.3, 8.0, "gun"),
    b(.4, -4.9, 1.0, 13.7, 14.3, "gun2"), b(.5, -5.05, 1.1, 14.2, 14.6, "black"), *[b(.53, y, y + .2, 14.25, 14.65, "gun2") for y in (-4.3, -3.3, -2.3, -1.3, -.3)]])
part("zk47_grip", "Zarya ZK-47 Grip", "zk47_grip", [
    b(.6, -5.0, .25, -.9, 1.1, "wood", (22, 0, 0)), b(.66, -4.3, -.9, -.6, .85, "wood2", (22, 0, 0)), *[b(.68, y, y + .14, -.5, .75, "wood", (22, 0, 0)) for y in (-3.9, -3.3, -2.7, -2.1, -1.5)],
    b(.66, -.35, .3, -1.05, 1.25, "gun2", (22, 0, 0)), b(.62, -5.2, -4.9, -.95, 1.15, "wood2", (22, 0, 0))])


def _curved(turns=(-10, -19, -28, -37)):
    e = [b(.62, -2.2, 1.3, -2.2, 2.2, "gun")]
    y, z = -2.0, 2.2
    for i, a in enumerate(turns):
        e.append(b(.6 - .006 * i, y - 2.35, y + .25, z - 4.4, z, "gun", (a, y, z)))
        for k in (.5, 1.75, 3.0):
            e += s(.6, .1, y - 2.2, y + .1, z - k - .55, z - k, "gun2", tilt=(a, y, z))
        t = math.radians(-a)
        y, z = y - 2.15 * math.cos(t), z - 2.15 * math.sin(t)
    e += [b(.7, y - .35, y + .1, z - 4.6, z + .15, "gun2", (turns[-1], y, z)), b(.3, 1.2, 1.55, -2.0, 1.6, "steel"), b(.2, 1.25, 1.6, -2.2, -1.7, "copper")]
    return e


part("zk47_magazine", "Zarya ZK-47 30-Round Magazine", "zk47_mag", _curved())
part("zk47_brake", "Zarya ZK-47 Slant Brake", "muzzle", [
    *tube(.52, -1.3, 0, "gun2"), b(.5, -.5, -.05, -2.7, -1.2, "gun2"), b(.42, -.05, .3, -2.0, -1.2, "gun2"), *tube(.58, -.6, -.3, "gun"), b(.3, -.06, .0, -2.5, -1.3, "black")])

# ================================================================= Marek M9C
part("m9c_frame", "Marek M9C Frame", "root", [
    b(.66, -1.5, -.35, -7.5, 3.5, "poly"), b(.7, -.7, -.4, -7.4, 3.3, "poly2"), b(.66, -6.4, -.9, .1, 3.5, "poly", (17, -1, 1.9)), b(.72, -5.7, -1.9, .5, 3.1, "poly2", (17, -1, 1.9)),
    *[b(.74, y, y + .15, .6, 3.0, "poly", (17, -1, 1.9)) for y in (-5.3, -4.8, -4.3, -3.8, -3.3, -2.8, -2.3)], b(.5, -1.5, -.4, 3.2, 4.4, "poly"), b(.34, -1.1, -.55, 4.2, 4.8, "poly"),
    b(.3, -3.9, -3.45, -3.2, .3, "poly"), b(.3, -3.7, -1.3, -3.6, -3.1, "poly"), b(.3, -3.2, -1.4, -.15, .4, "poly"), b(.14, -2.4, -1.3, -1.25, -.95, "steel"), b(.14, -3.0, -2.3, -1.45, -1.1, "steel"),
    *rail(-6.9, -4.1, -1.72, "poly2", .5, True), *s(.66, .1, -1.15, -.9, -1.5, .3, "steel"), *s(.66, .14, -1.35, -.85, .7, 1.3, "black", "l"), *s(.66, .05, -1.2, -1.0, -3.4, -3.2, "steel")],
    dict(slide=((0, -.35, 0), "m9c_slide"), mag=((0, -5.85, 3.3), "m9c_mag")), rails=dict(under=mounts("down", -1.6, -6.9, -4.1, "pistol_rail")), gun="m9c", gun_title="Marek M9C")
part("m9c_slide", "Marek M9C Slide", "m9c_slide", [
    b(.1, 1.75, 2.1, -7.4, -7.0, "black"), b(.45, 1.75, 1.86, 2.9, 3.3, "black"), b(.14, 1.8, 2.12, 2.9, 3.3, "black", x=.31), b(.14, 1.8, 2.12, 2.9, 3.3, "black", x=-.31),
    b(.035, 1.95, 2.05, -7.02, -6.97, "lamp2"), b(.03, 1.94, 2.04, 3.28, 3.33, "lamp2", x=.29), b(.03, 1.94, 2.04, 3.28, 3.33, "lamp2", x=-.29),
    b(.74, 0, 1.55, -7.8, 3.6, "gun"), b(.6, 1.5, 1.8, -7.7, 3.5, "gun"), b(.76, 0, .3, -7.75, 3.55, "gun2"), *s(.74, .06, .75, 1.6, -2.7, -.3, "steel", "r"), b(.5, 1.62, 1.84, -2.7, -.3, "steel"),
    *[r for z in (1.3, 1.75, 2.2, 2.65, 3.1) for r in s(.74, .08, .35, 1.45, z, z + .2, "gun2")], *[r for z in (-7.3, -6.85, -6.4) for r in s(.74, .08, .35, 1.45, z, z + .2, "gun2")],
    b(.5, .2, 1.3, -7.86, -7.78, "black"), *s(.74, .07, 1.1, 1.25, -.2, .8, "steel", "r")],
    dict(optic=((0, 1.7, 1.7), "pistol_optic"), barrel=((0, .8, -1.6), "m9c_barrel")), encloses=("m9c_barrel",))
part("m9c_barrel", "Marek M9C Threaded Barrel", "m9c_barrel", [
    *tube(.4, -7.5, 0, "steel"), b(.44, -.4, .55, -1.1, .9, "steel"), *tube(.44, -7.3, -7.2, "gun2"), *tube(.44, -7.05, -6.95, "gun2"), *tube(.44, -6.8, -6.7, "gun2")], dict(muzzle=((0, 0, -6.6), "muzzle")), length=7.5)
part("m9c_magazine", "Marek M9C 17-Round Magazine", "m9c_mag", [
    b(.46, -.1, 4.9, -.95, .95, "gun2", (17, 0, 0)), *s(.46, .05, .4, 4.4, -.3, .1, "steel", tilt=(17, 0, 0)), b(.76, -.62, -.05, -1.6, 1.5, "poly2", (17, 0, 0)), b(.7, -.75, -.5, -1.45, 1.35, "poly", (17, 0, 0)), b(.24, 4.8, 5.1, -.8, .6, "brass", (17, 0, 0))])

# ================================================================= shared
part("iw4_brake", "HushTech Muzzle Brake", "muzzle", [
    *tube(.6, -2.7, 0, "gun2"), *[r for z in (-2.35, -1.35) for r in s(.58, .06, -.32, .32, z, z + .62, "black")], *[b(.3, .56, .64, z, z + .62, "black") for z in (-2.35, -1.35)], *tube(.66, -.4, -.05, "gun"), *tube(.3, -2.73, -2.6, "black")])
part("suppressor", "HushTech Suppressor", "muzzle", [
    *tube(.68, -8.6, -1.2, "dark"), *tube(.76, -1.7, 0, "gun2"), *tube(.74, -9.0, -8.0, "gun2"), *tube(.72, -2.6, -2.2, "gun"), *tube(.72, -5.4, -5.0, "gun2"),
    *tube(.34, -9.06, -8.9, "black")])
part("holo_sight", "ClearLine Holographic Sight", "rail_top", [
    b(.78, 0, .4, -2.2, 2.0, "gun2"), b(.84, .35, 1.35, -2.2, .7, "gun"), b(.7, 1.25, 1.55, -2.0, .5, "gun"), b(.84, .35, .8, .6, 2.0, "gun"), b(.11, .5, 3.35, -.7, 1.7, "gun", x=.8), b(.11, .5, 3.35, -.7, 1.7, "gun", x=-.8),
    b(.88, 3.2, 3.5, -.8, 1.8, "gun2"), b(.7, 1.3, 3.25, .3, .4, "glass"), b(.7, 1.3, 3.25, -.55, -.45, "glass"), b(.012, 2.24, 2.28, .27, .29, "red"),
    *tube(.34, -1.7, -.9, "gun2", .85, .82), *s(.84, .1, .5, .8, 1.0, 1.3, "black", "r"), *s(.84, .1, .5, .8, 1.45, 1.75, "black", "r"), *s(.78, .3, .02, .3, -.6, .6, "steel", "l")], aim=(0, 2.26, .3), mount="up", grip=(-2.2, 2.0))
part("scope", "ClearLine 1-6x Scope", "rail_top", [
    b(.66, 0, .3, -2.6, 2.6, "gun2"), b(.4, .2, 1.5, -2.2, -1.4, "gun2"), b(.4, .2, 1.5, 1.4, 2.2, "gun2"), *tube(.78, -2.3, -1.3, "gun2", 2.05), *tube(.78, 1.3, 2.3, "gun2", 2.05), *tube(.6, -5.0, 4.6, "gun", 2.05),
    *tube(.86, -7.4, -4.7, "gun", 2.05), *tube(.92, -7.5, -7.0, "gun2", 2.05), *tube(.72, -5.0, -4.4, "gun2", 2.05), *tube(.8, 3.4, 6.4, "gun", 2.05), *tube(.9, 3.7, 4.6, "gun2", 2.05), *tube(.86, 6.1, 6.6, "gun2", 2.05),
    b(.42, 2.6, 3.2, -.42, .42, "gun2"), b(.32, 3.1, 3.4, -.32, .32, "gun"), b(.3, 1.63, 2.47, -.42, .42, "gun2", x=.8), b(.12, 2.8, 3.3, 4.0, 4.3, "steel"),
    b(.6, 1.45, 2.65, -7.53, -7.5, "lens"), b(.55, 1.5, 2.6, 6.6, 6.63, "lens"), *s(.66, .2, .02, .28, -.5, .5, "steel", "l")], aim=(0, 2.05, 6.6), zoom=6, mount="up", grip=(-2.6, 2.6))
part("micro_dot", "ClearLine Micro Red Dot", ("pistol_optic", "rail_top"), [
    b(.66, 0, .3, -1.6, 1.2, "gun2"), b(.62, .25, .62, -1.55, -.1, "gun"), b(.09, .25, 1.75, -.45, .35, "gun", x=.6), b(.09, .25, 1.75, -.45, .35, "gun", x=-.6), b(.68, 1.65, 1.9, -.5, .4, "gun"),
    b(.52, .55, 1.68, -.1, -.02, "glass"), b(.012, 1.11, 1.15, -.015, 0, "red"), b(.16, .6, .7, -1.2, -.8, "black"), *s(.62, .08, .32, .56, -1.3, -.9, "steel"), b(.4, .28, .5, .4, 1.1, "gun")], aim=(0, 1.13, 0), mount="up", grip=(-1.6, 1.2))
part("rear_sight", "ClearLine Rear Sight", "rail_top", [
    b(.66, 0, .4, -.8, .8, "gun2"), b(.4, .3, .75, -.45, .6, "gun"), b(.1, .6, 1.7, -.05, .2, "gun", x=.3), b(.1, .6, 1.7, -.05, .2, "gun", x=-.3), b(.4, 1.6, 1.85, -.05, .2, "gun"), b(.3, .7, .95, 0, .15, "gun2"),
    *s(.4, .2, .4, .7, -.2, .2, "steel", "r")], aim=(0, 1.28, .1), mount="up", grip=(-.8, .8))
part("front_sight", "ClearLine Front Sight", "rail_top", [
    b(.66, 0, .4, -.6, .7, "gun2"), b(.4, .3, .7, -.4, .5, "gun"), b(.08, .6, 1.85, -.1, .25, "gun", x=.36), b(.08, .6, 1.85, -.1, .25, "gun", x=-.36), b(.05, .6, 1.3, 0, .1, "steel")], mount="up", grip=(-.6, .7))
# color: (id, the light)
LASERS = {"red": ("laser", "#ff2a1a"), "yellow": ("laser_yellow", "#ffc41a"), "green": ("laser_green", "#22ff3c"), "cyan": ("laser_cyan", "#1ae2ff"), "blue": ("laser_blue", "#2a50ff"), "purple": ("laser_purple", "#b02aff")}
for color, (name, light) in LASERS.items():
    part(name, f"Beacon {color.title()} Laser", ("rail_top", "rail_side", "rail_under"), [
        b(.74, 0, .35, -1.6, 1.6, "gun2"), b(.9, .3, 1.25, -1.7, 1.7, "tan"), b(.8, 1.2, 1.42, -1.5, 1.5, "tan"), b(.3, .4, 1.1, -1.95, -1.6, "tan2", x=.5), b(.3, .4, 1.1, -1.95, -1.6, "tan2", x=-.5),
        b(.17, .58, .92, -1.98, -1.9, f"beam_{color}", x=.5), b(.17, .58, .92, -1.98, -1.9, "black", x=-.5), b(.24, 1.36, 1.55, -.3, .3, "black"), *s(.9, .08, .55, 1.0, .5, 1.2, "tan2"),
        *s(.9, .06, .5, 1.05, -1.4, .2, f"mark_{color}"), *tube(.26, 1.6, 1.9, "tan2", .75, .45)], mount="up", grip=(-1.6, 1.6), beam=light)
part("foregrip", "MagCore Vertical Grip", "rail_under", [
    b(.58, -.45, .05, -1.1, 1.1, "poly2"), b(.5, -4.8, -.3, -.62, .62, "poly"), b(.42, -4.75, -.4, -.74, .74, "poly"), *[b(.55, y, y + .24, -.8, .8, "poly2") for y in (-4.4, -3.75, -3.1, -2.45, -1.8, -1.15)], b(.56, -5.0, -4.65, -.8, .8, "black")], mount="down", grip=(-1.1, 1.1))
part("weapon_light", "Beacon Weapon Light", ("rail_under", "rail_side", "rail_top"), [
    b(.5, -.5, .05, -.8, .8, "gun2"), *tube(.55, -2.6, 2.4, "gun", -1.05), *tube(.74, -3.8, -2.4, "gun2", -1.05), *tube(.6, -2.5, -1.9, "gun2", -1.05), *tube(.6, 1.7, 2.6, "gun2", -1.05), *tube(.56, -3.84, -3.7, "lamp", -1.05),
    *[b(.58, -1.35, -.75, z, z + .16, "gun2") for z in (-1.2, -.8, .9, 1.3)], b(.2, -1.25, -.85, 2.5, 2.75, "black")], mount="down", grip=(-.8, .8))
part("pistol_light", "Beacon Pistol Light", "pistol_rail", [
    b(.5, -.3, .05, -1.4, 1.4, "gun2"), b(.68, -1.75, -.25, -1.5, 1.3, "gun"), *tube(.74, -2.6, -1.4, "gun2", -1.0), *tube(.56, -2.64, -2.5, "lamp", -1.0), *s(.68, .06, -1.3, -.6, -.9, .4, "gun2"), b(.5, -1.5, -.5, 1.2, 1.6, "black"), *s(.68, .1, -.55, -.3, -.2, .2, "steel")], mount="down", grip=(-.4, .4))


def section(name, title, half):
    part(name, title, "mlok", [b(.5, 0, .45, -half + .1, half - .1, "gun"), b(.62, .1, .42, -half, half, "gun2"), *rail(-half, half, .95), *[b(.16, .3, .66, z, z + .3, "steel") for z in (-half + .85, half - 1.15)]],
         rails=dict(rail=mounts("up", .8, -half, half, "rail")), mount="up", grip=(-half + .1, half - .1))


section("rail_section_short", "MagCore Short Rail Section", 2.7)
section("rail_section_long", "MagCore Long Rail Section", 4.9)


# ================================================================= Garrison G-12
part("g12_receiver", "Garrison G-12 Receiver", "root", [
    b(.78, -2.4, 1.2, -6.5, 6.0, "gun"), b(.62, 1.1, 1.5, -6.4, 5.4, "gun"), b(.7, .3, 1.42, 4.6, 5.9, "gun", (-24, 1.4, 4.7)), b(.82, -2.45, -1.95, -6.4, 5.9, "gun2"), b(.84, -2.3, 1.1, -6.55, -5.7, "gun2"), b(.82, -2.2, .9, 5.3, 6.05, "gun2"),
    *s(.78, .06, -.35, .95, -4.2, .6, "black", "r"), *s(.78, .1, -.1, .75, -3.9, -.5, "steel", "r"), *s(.78, .14, .75, 1.0, -4.3, .7, "gun2", "r"), *s(.78, .12, -.6, -.35, -4.3, .7, "gun2", "r"), *s(.78, .22, .1, .5, -.4, .35, "gun2", "r"),
    *s(.78, .06, -.9, .7, -4.4, 4.2, "gun2", "l"), *[r for y, z in ((-1.5, -4.9), (-1.5, 1.2), (-1.5, 4.7), (.3, 4.4)) for r in s(.78, .08, y, y + .34, z, z + .34, "steel")],
    b(.5, -2.52, -2.3, -5.4, .6, "black"), b(.42, -2.58, -2.3, -4.9, .2, "steel"),
    b(.5, -2.9, -2.3, .9, 5.7, "gun2"), b(.24, -4.35, -4.05, 1.7, 5.0, "gun2"), b(.24, -4.2, -2.6, 1.4, 1.75, "gun2"), b(.24, -4.2, -2.6, 4.9, 5.25, "gun2"), b(.13, -3.5, -2.6, 3.35, 3.7, "steel"), b(.13, -4.0, -3.3, 3.15, 3.5, "steel"),
    b(.8, -2.72, -2.5, 4.55, 4.85, "steel"), b(.2, 1.4, 1.62, 4.0, 4.7, "gun2")],
    dict(barrel=((0, 0, -6.5), "g12_barrel"), shell_tube=((0, -1.65, -6.5), "g12_tube"), stock=((0, -.7, 6.0), "g12_stock"), top=((0, 1.45, 0), "g12_top"), side=((-1.33, -.3, -.4), "g12_side")), gun="g12", gun_title="Garrison G-12")


def g12_barrel(name, title, inches, rib):
    n = inches * 25.4 * MM * SHORT
    e = [*tube(.7, -1.4, 0, "gun2"), *tube(.58, -n, -1.2, "gun"), *tube(.62, -n, -n + .5, "gun2"), *tube(.4, -n - .03, -n + .2, "black"), b(.42, -2.0, -.5, -17.0, -16.0, "gun2"), b(.46, -1.95, -1.3, -16.8, -16.2, "steel")]
    if rib:
        e += [b(.24, 1.0, 1.22, -n + .1, -.6, "gun2"), *[b(.16, .6, 1.05, -z, -z + .5, "gun2") for z in range(2, int(n), 3)], b(.08, 1.2, 1.45, -n + .3, -n + .55, "brass")]
    else:
        e += [b(.3, .6, .95, -n + .5, -n + 1.7, "gun2"), b(.09, .9, 1.5, -n + .7, -n + 1.2, "gun2"), b(.05, 1.3, 1.44, -n + 1.18, -n + 1.24, "lamp2")]
    part(name, title, "g12_barrel", e, dict(muzzle=((0, 0, -n + .2), "shotgun_muzzle")), length=n, encloses=("g12_tube",))


g12_barrel("g12_barrel_short", 'Garrison G-12 18.5" Barrel', 18.5, False)
g12_barrel("g12_barrel_long", 'Garrison G-12 26" Vent Rib Barrel', 26, True)


def g12_tube(name, title, n):
    part(name, title, "g12_tube", [*tube(.56, -n + .9, 0, "gun2"), *tube(.64, -n, -n + 1.1, "gun"), *tube(.5, -n - .2, -n + .1, "gun2"), *[b(.52, -.66, .66, z, z + .12, "steel") for z in (-n + .3, -n + .6)],
         *([b(.72, -.5, .5, -n + 1.4, -n + 2.3, "gun"), b(.3, .5, 1.05, -n + 1.45, -n + 2.25, "gun")] if n > 20 else [])], dict(pump=((0, 0, -1.9), "g12_pump")), length=n)


g12_tube("g12_tube_standard", "Garrison G-12 5-Shell Tube", 16.0 + 1.9)
g12_tube("g12_tube_extended", "Garrison G-12 8-Shell Tube", 24.4)


def g12_pump(name, title, m, m2, railed=False):
    n = 9.4
    e = [b(1.0, -1.35, -.72, -n, 0, m)]
    for side in (1, -1):
        e += [b(.26, -1.2, .95, -n, 0, m, x=side * .74), b(.2, .9, 1.12, -n + .3, -.3, m, x=side * .72), *[b(.1, -.85, .7, -n + .9 + 1.1 * i, -n + 1.45 + 1.1 * i, m2, x=side * 1.0) for i in range(7)],
              b(.08, -.95, .8, -n + .5, -n + .75, "gun2", x=side * 1.0), b(.08, -.95, .8, -.75, -.5, "gun2", x=side * 1.0)]
    e += [b(.06, -.3, .3, -.2, 1.6, "steel", x=.62), b(.06, -.3, .3, -.2, 1.6, "steel", x=-.62), b(.5, -.6, -.5, -.3, 1.5, "steel")]
    if railed:
        e += rail(-n + .2, -.2, -1.85, down=True)
    part(name, title, "g12_pump", e, rails=dict(bottom=mounts("down", -1.7, -n + .2, -.2, "rail_under")) if railed else {}, hollow=True)


g12_pump("g12_pump_poly", "Garrison G-12 Pump", "poly", "poly2")
g12_pump("g12_pump_wood", "Garrison G-12 Wood Pump", "wood", "wood2")
g12_pump("g12_pump_rail", "Garrison G-12 Railed Pump", "gun", "gun2", True)


def g12_stock(name, title, m, m2):
    part(name, title, "g12_stock", [
        b(.66, -1.6, 1.0, -.15, 1.0, "gun2"), b(.62, -1.75, .85, .4, 3.4, m), b(.6, -2.6, -.6, .5, 3.4, m, (14, -.6, 1.6)), b(.63, -2.2, -1.2, 1.0, 3.2, m2, (14, -.6, 1.6)),
        b(.66, -1.7, .75, 1.6, 14.2, m, (-5, .7, 1.6)), b(.68, -3.0, -.9, 3.4, 14.2, m, (-9, -.9, 3.4)), b(.67, -3.6, -1.9, 9.6, 14.0, m, (-7, -.9, 5)), b(.5, .7, .92, 5.0, 13.6, m, (-4, .7, 3)),
        *s(.68, .06, -1.1, -.7, 5.0, 13.0, m2, tilt=(-7, .7, 1.6)), *s(.68, .06, -2.3, -2.0, 6.4, 13.0, m2, tilt=(-8, -.9, 3.4)), b(.74, -5.5, .1, 13.9, 14.3, "gun2"), b(.78, -5.6, .2, 14.2, 15.0, "black"),
        *[b(.8, y, y + .22, 14.3, 15.06, "poly2") for y in (-4.9, -4.0, -3.1, -2.2, -1.3, -.4)], b(.2, -5.0, -4.3, 11.4, 12.1, "steel")])


g12_stock("g12_stock_poly", "Garrison G-12 Stock", "poly", "poly2")
g12_stock("g12_stock_wood", "Garrison G-12 Wood Stock", "wood", "wood2")
part("g12_stock_adapter", "MagCore G-12 Stock Adapter", "g12_stock", [
    b(.7, -1.6, 1.1, 0, 2.0, "gun"), b(.66, -.5, 1.2, 1.8, 3.5, "gun"), b(.76, -.05, 1.3, 2.7, 3.6, "gun2"), b(.6, -2.05, -1.2, -.1, 2.4, "gun2"), b(.5, -1.5, -.3, 1.8, 3.2, "gun2", (-30, -1.4, 1.9)), *s(.7, .1, -.7, -.2, .7, 1.2, "steel"), *s(.7, .06, -1.4, -1.1, .2, 1.8, "gun2")],
    dict(grip=((0, -2.0, 1.35), "iw4_grip"), tube=((0, .7, 3.6), "iw4_tube")))
part("g12_top_rail", "Garrison G-12 Receiver Rail", "g12_top", [b(.5, -.1, .3, -6.0, 5.0, "gun2"), *rail(-6.1, 5.1, .75)], rails=dict(top=mounts("up", .6, -6.1, 5.1, "rail_top")))
part("g12_shell_carrier", "Garrison G-12 Shell Carrier", "g12_side", [
    b(.06, -.75, .75, -3.3, 3.3, "gun2", x=-.03), b(.2, -.45, .25, -3.3, 3.3, "poly", x=-.24), *[q for i in range(6) for q in (b(.2, -.8, 1.5, -3.1 + 1.06 * i, -2.3 + 1.06 * i, "red2", x=-.36), b(.22, -1.3, -.75, -3.14 + 1.06 * i, -2.26 + 1.06 * i, "brass", x=-.36))]])
part("choke_breacher", "HushTech Breacher Choke", "shotgun_muzzle", [
    *tube(.74, -2.6, 0, "gun2"), *tube(.8, -.6, -.2, "gun"), *[r for z in (-1.0, -1.7) for r in s(.74 * .73, .14, -.4, .4, z - .3, z, "black")], *[b(.16, y, y + .4, -3.1, -2.5, "gun2", x=x) for x in (-.42, .42) for y in (-.88, -.2, .48)], *tube(.45, -2.64, -2.5, "black")])
part("suppressor_shotgun", "HushTech Shotgun Suppressor", "shotgun_muzzle", [
    *tube(.76, -1.0, 0, "gun2"), b(.78, -.95, 1.75, -11.5, -.8, "dark"), b(.82, -1.0, 1.8, -1.8, -.9, "gun2"), b(.82, -1.0, 1.8, -11.6, -10.8, "gun2"), *[b(.8, -.98, 1.78, z, z + .3, "gun") for z in (-8.6, -6.3, -4.0)], *tube(.42, -11.64, -11.4, "black"),
    b(.09, 1.75, 2.1, -11.3, -10.9, "gun2")])


# ================================================================= Marek M9K
part("m9k_receiver", "Marek M9K Receiver", "root", [
    b(.76, -1.0, 1.15, -6.0, 6.8, "gun"), b(.6, 1.05, 1.4, -5.95, 6.7, "gun"), b(.8, -.95, -.65, -5.95, 6.75, "gun2"), *rail(-5.95, 6.6, 1.85),
    b(.7, -2.35, -.9, -4.4, 6.3, "poly"), b(.8, -4.1, -.95, -5.1, -1.3, "poly"), b(.86, -4.3, -3.85, -5.25, -1.15, "poly2"), b(.72, -3.6, -1.6, -5.4, -4.9, "poly", (-10, -1.6, -5.1)), *s(.8, .08, -3.6, -1.3, -4.5, -4.15, "poly2"), *s(.8, .08, -3.6, -1.3, -3.4, -3.05, "poly2"), *s(.8, .08, -3.6, -1.3, -2.3, -1.95, "poly2"),
    *s(.76, .06, -.35, .8, -4.2, -.7, "black", "r"), *s(.76, .1, -.1, .55, -3.9, -1.5, "steel", "r"), *s(.76, .12, .8, 1.0, -4.3, -.6, "gun2", "r"), *s(.76, .06, -.4, .75, -4.0, 4.6, "gun2", "l"), *s(.76, .06, .1, .7, .4, 5.4, "gun2", "r"),
    b(.24, -3.95, -3.68, -1.2, 2.6, "poly2"), b(.24, -3.85, -2.3, 2.3, 2.6, "poly2"), b(.13, -3.0, -2.2, .85, 1.2, "steel"), b(.13, -3.5, -2.9, .68, 1.02, "steel"),
    b(.72, -2.5, -.95, 2.4, 5.2, "poly"), b(.8, -2.2, 1.1, 6.2, 7.0, "gun2"), b(.5, -1.4, .6, 6.9, 7.12, "gun"),
    *s(.7, .22, -1.75, -1.4, 2.5, 3.6, "gun2"), *s(.7, .28, -1.82, -1.35, 2.4, 2.85, "steel"), *s(.7, .1, -2.0, -1.5, -.9, -.3, "steel"), *[r for z in (.6, 5.4) for r in s(.7, .08, -1.6, -1.3, z, z + .3, "steel")]],
    dict(barrel=((0, 0, -6), "m9k_barrel"), handguard=((0, 0, -6), "m9k_handguard"), handle=((0, .95, 6.8), "iw4_handle"), mag=((0, -4.1, -3.2), "m9k_mag"), grip=((0, -2.35, 3.7), "iw4_grip"), stock=((0, -.2, 7.0), "m9k_stock")),
    rails=dict(top=mounts("up", 1.7, -5.95, 6.6, "rail_top")), gun="m9k", gun_title="Marek M9K")


def m9k_barrel(name, title, inches):
    n = inches * 25.4 * MM * SHORT
    part(name, title, "m9k_barrel", [*tube(.6, -1.2, 0, "steel"), *tube(.48, -n + .9, -1.0, "gun"), *tube(.36, -n, -n + 1.0, "steel"), *tube(.4, -n + .2, -n + .3, "gun2"), *tube(.4, -n + .5, -n + .6, "gun2")], dict(muzzle=((0, 0, -n + .9), "muzzle")), length=n)


m9k_barrel("m9k_barrel_short", 'Marek M9K 6" Barrel', 6)
m9k_barrel("m9k_barrel_long", 'Marek M9K 9" Barrel', 9)
part("m9k_barrel_silent", "Marek M9K Silenced Barrel", "m9k_barrel", [
    *tube(.6, -1.2, 0, "steel"), *tube(.5, -6.6, -1.0, "gun"), *tube(.98, -15.6, -6.5, "dark"), *tube(1.03, -7.3, -6.45, "gun2"), *tube(1.03, -15.7, -15.0, "gun2"), *[q for z in (-9.6, -11.5, -13.4) for q in tube(1.01, z, z + .3, "gun")], *tube(.36, -15.74, -15.6, "black")], length=15.7)
part("m9k_handguard_poly", "Marek M9K Handguard", "m9k_handguard", [
    b(1.0, -1.05, 1.0, -6.2, 0, "poly"), b(.8, -1.3, -1.0, -6.0, -.2, "poly"), b(.8, .95, 1.3, -6.1, -.1, "poly"), b(1.05, -1.1, 1.05, -6.35, -5.8, "poly2"), b(1.05, -1.1, 1.05, -.5, 0, "poly2"), b(.56, -.56, .56, -6.4, -6.2, "black"),
    b(.8, -2.3, -1.2, -6.3, -5.5, "poly", (-14, -1.2, -5.9)), *[r for z in (-5.1, -3.9, -2.7, -1.5) for r in s(1.0, .06, .2, .55, z, z + .8, "black")], *[r for y in (-.8, -.45, -.1) for r in s(1.0, .1, y, y + .16, -5.5, -.8, "poly2")], *rail(-6.2, -.1, 1.85)],
    rails=dict(top=mounts("up", 1.7, -6.2, -.1, "rail_top")), length=6.35, encloses=("m9k_barrel",), hollow=True)
handguard("m9k_handguard_slotted", "MagCore M9K Slotted Handguard", 95, False, "m9k_handguard", ("m9k_barrel",))
handguard("m9k_handguard_quad", "Marek M9K Quad Rail", 95, True, "m9k_handguard", ("m9k_barrel",))
part("m9k_stock_folding", "Marek M9K Folding Stock", "m9k_stock", [
    b(.78, -1.6, .85, 0, .9, "gun2"), *tube(.42, -.1, .9, "steel", 0, .72), b(.4, -.35, .75, .8, 11.6, "poly"), b(.46, .0, .4, 1.4, 11.0, "poly2"), b(.36, -1.7, -.9, .8, 11.6, "poly", (-17, -1.2, .9)), b(.3, -2.9, -.2, 6.4, 7.1, "poly"),
    b(.56, -5.0, .95, 11.3, 12.3, "poly"), b(.64, -5.15, 1.05, 12.2, 12.8, "black"), *[b(.67, y, y + .22, 12.3, 12.85, "poly2") for y in (-4.4, -3.5, -2.6, -1.7, -.8, .1)]])
part("m9k_stock_pdw", "Marek M9K Collapsing Stock", "m9k_stock", [
    b(.82, -1.5, .85, 0, 1.6, "gun2"), b(.7, -1.2, .6, 1.5, 2.1, "gun"), b(.13, -.3, .15, 1.4, 7.6, "steel", x=.55), b(.13, -.3, .15, 1.4, 7.6, "steel", x=-.55),
    b(.72, -3.9, .7, 7.4, 8.3, "gun"), b(.76, -4.1, .8, 8.2, 8.7, "black"), *[b(.79, y, y + .22, 8.3, 8.75, "gun2") for y in (-3.5, -2.6, -1.7, -.8, .1)], *s(.82, .12, -.9, -.4, .5, 1.1, "steel")])
part("m9k_stock_adapter", "MagCore M9K Stock Adapter", "m9k_stock", [
    b(.76, -1.4, .85, 0, .8, "gun"), b(.7, -.7, .8, .7, 1.3, "gun2"), *s(.76, .08, -.9, -.5, .2, .6, "steel")], dict(tube=((0, .2, 1.3), "iw4_tube")))


def m9k_mag(name, title, n):
    part(name, title, "m9k_mag", [
        b(.5, -2.0, 1.5, -1.25, 1.25, "gun"), b(.49, -n, -1.8, -1.25, 1.25, "gun", (-6, -1.9, 1.25)), *s(.49, .07, -n + .3, -.2, -.75, -.45, "gun2", tilt=(-5, -1.9, 1.25)), *s(.49, .07, -n + .3, -.2, .3, .6, "gun2", tilt=(-5, -1.9, 1.25)),
        *[r for i in range(int(n / 1.3) - 1) for r in s(.49, .04, -1.3 - 1.3 * i, -1.05 - 1.3 * i, -.15, .1, "brass", tilt=(-5, -1.9, 1.25))], b(.62, -n - .5, -n + .05, -1.45, 1.4, "poly2", (-6, -1.9, 1.25)), b(.24, 1.4, 1.75, -1.0, .8, "brass")])


m9k_mag("m9k_magazine", "Marek M9K 30-Round Magazine", 7.4)
m9k_mag("m9k_magazine_short", "Marek M9K 20-Round Magazine", 4.8)


# ================================================================= Apex AP-30
part("ap30_action", "Apex AP-30 Action", "root", [
    b(.74, -1.0, 1.1, -5.5, 6.0, "gun"), b(.6, 1.0, 1.4, -5.45, 5.9, "gun"), b(.6, -1.25, -.9, -5.4, 5.9, "gun2"), b(.8, -1.05, 1.15, -5.6, -4.5, "gun2"), b(.8, -1.05, 1.15, 5.0, 6.05, "gun2"), *rail(-5.45, 5.9, 1.85),
    *s(.74, .06, -.1, 1.0, -3.7, 1.4, "black", "r"), *s(.74, .1, .1, .8, -3.4, .9, "steel", "r"), *s(.74, .12, -.35, -.1, -3.9, 1.6, "gun2", "r"), *s(.74, .06, -.5, .6, -3.8, 4.2, "gun2", "l"), *s(.74, .2, .1, .5, 4.1, 4.8, "steel", "l"),
    b(.4, -2.5, -1.1, .9, 3.9, "gun2"), b(.13, -3.0, -2.3, 2.3, 2.65, "steel"), b(.13, -3.75, -2.9, 2.1, 2.45, "steel"), *[r for z in (-4.2, 2.2, 4.4) for r in s(.8 if z < -4 else .74, .08, -.75, -.45, z, z + .3, "steel")]],
    dict(barrel=((0, 0, -5.5), "ap30_barrel"), bolt=((0, 0, 6.0), "ap30_bolt"), chassis=((0, -1.2, 0), "ap30_chassis")), rails=dict(top=mounts("up", 1.7, -5.45, 5.9, "rail_top")), gun="ap30", gun_title="Apex AP-30")
part("ap30_bolt", "Apex AP-30 Bolt", "ap30_bolt", [
    *tube(.52, -1.0, 1.4, "steel"), *tube(.64, .3, 1.9, "gun2"), *tube(.5, 1.8, 2.3, "gun"), b(.1, .5, .8, .6, 1.7, "steel"), b(.24, -.45, .2, -1.5, -.75, "steel", x=.98), b(.14, -1.9, .1, -1.45, -.8, "steel", (12, 0, -1.1), x=1.2), b(.32, -2.7, -1.6, -1.35, -.35, "gun2", (12, 0, -1.1), x=1.24),
    b(.35, -2.5, -1.8, -1.45, -.25, "black", (12, 0, -1.1), x=1.24)])


def ap30_barrel(name, title, inches):
    n = inches * 25.4 * MM * SHORT
    part(name, title, "ap30_barrel", [*tube(.76, -2.2, 0, "gun2"), *tube(.64, -n * .55, -2.0, "gun"), *tube(.56, -n + 1.0, -n * .55 + .1, "gun"), *tube(.42, -n, -n + 1.1, "steel"), *tube(.46, -n + .2, -n + .3, "gun2"), *tube(.46, -n + .5, -n + .6, "gun2"),
         *s(.467, .06, -.16, .16, -n * .52, -3.0, "gun2"), *s(.41, .06, -.14, .14, -n + 2.0, -n * .58, "gun2")], dict(muzzle=((0, 0, -n + .9), "muzzle")), length=n)


ap30_barrel("ap30_barrel_short", 'Apex AP-30 20" Barrel', 20)
ap30_barrel("ap30_barrel_long", 'Apex AP-30 24" Match Barrel', 24)
part("ap30_chassis", "Apex AP-30 Chassis", "ap30_chassis", [
    b(.86, -1.35, .15, -17.2, -5.4, "tan"), b(.7, -1.6, -1.2, -17.0, -5.4, "tan2"), *[q for x in (.8, -.8) for q in (b(.1, .1, 1.25, -17.2, -5.6, "tan", x=x), b(.12, -1.3, 1.35, -17.4, -16.7, "tan2", x=x))], *[r for i in range(5) for r in s(.9, .06, -.35, .4, -16.2 + 2.1 * i, -14.7 + 2.1 * i, "black")],
    *rail(-17.0, -6.0, -2.0, "gun2", down=True), b(.84, -1.75, .2, -5.6, 6.6, "tan"), b(.88, -3.0, -1.0, -5.4, -.2, "tan"), b(.92, -3.15, -2.75, -5.5, -.1, "tan2"), *s(.88, .08, -2.6, -.9, -4.7, -4.3, "tan2"), *s(.88, .08, -2.6, -.9, -1.3, -.9, "tan2"),
    *s(.84, .06, -1.0, -.6, .6, 5.6, "tan2"), b(.24, -3.4, -3.12, -.2, 3.9, "gun2"), b(.24, -3.3, -1.7, 3.6, 3.9, "gun2"), b(.2, -2.9, -2.2, .0, .3, "steel"), b(.74, -2.0, -.1, 3.7, 8.1, "tan"), b(.8, -1.55, .25, 7.4, 8.4, "gun2"),
    *[r for z in (-5.0, .3, 6.0) for r in s(.84, .1, -.5, -.2, z, z + .3, "steel")]],
    dict(mag=((0, -2.95, -2.8), "ap30_mag"), grip=((0, -1.95, 5.4), "iw4_grip"), stock=((0, -.55, 8.4), "ap30_stock")), rails=dict(bottom=mounts("down", -1.85, -17.0, -6.0, "rail_under")))
part("ap30_chassis_walnut", "Apex AP-30 Walnut Stock", "ap30_chassis", [
    b(.84, -1.5, .15, -16.0, -5.4, "wood"), b(.7, -1.75, -1.4, -15.4, -5.4, "wood"), b(.88, -1.55, .2, -17.4, -15.9, "gun2"), *s(.84, .06, -1.0, -.5, -14.4, -6.6, "wood2"), b(.88, -1.75, .2, -5.6, 5.2, "wood"), b(.8, -2.5, -1.5, -5.4, .2, "wood"), b(.82, -2.7, -2.4, -5.2, 0, "gun2"),
    *s(.88, .06, -1.2, -.8, .4, 4.8, "wood2"), b(.24, -3.4, -3.12, .0, 4.0, "gun2"), b(.24, -3.3, -1.7, 3.8, 4.1, "gun2"), b(.24, -3.3, -1.7, -.1, .2, "gun2"),
    b(.7, -2.0, .0, 4.6, 9.4, "wood", (-12, -.2, 4.8)), b(.66, -3.3, -1.4, 4.9, 8.6, "wood", (10, -1.5, 6.4)), b(.69, -2.9, -2.0, 5.5, 8.3, "wood2", (10, -1.5, 6.4)),
    b(.7, -2.5, -.1, 8.0, 20.8, "wood", (-3, -.5, 8)), b(.72, -4.2, -1.9, 9.6, 20.8, "wood", (-6, -2.0, 9.6)), b(.6, -.6, .3, 9.4, 19.6, "wood", (-2, -.5, 8)), b(.5, .2, .6, 10.4, 18.6, "wood", (-2, -.5, 8)), *s(.7, .06, -1.9, -1.5, 10.6, 19.6, "wood2", tilt=(-3, -.5, 8)), *s(.72, .06, -3.3, -2.9, 11.0, 19.8, "wood2", tilt=(-6, -2.0, 9.6)),
    b(.76, -5.6, -.45, 20.5, 20.95, "gun2"), b(.8, -5.7, -.35, 20.9, 21.7, "black"), b(.2, -5.3, -4.6, 17.6, 18.3, "steel")], dict(mag=((0, -2.55, -2.6), "ap30_mag")),
    rails=dict(under=dict(at=(0, -1.72, -13.6), count=1, pitch=3, face="down", kind="rail_under")))
part("ap30_stock", "Apex AP-30 Adjustable Stock", "ap30_stock", [
    b(.72, -.42, .8, -.1, 1.2, "gun2"), *tube(.36, -.1, 1.1, "steel", .1, .72), b(.62, -.75, .6, 1.0, 12.4, "tan"), b(.66, -.3, .2, 1.8, 11.4, "tan2"), b(.2, .4, 1.5, 4.6, 5.1, "steel"), b(.2, .4, 1.5, 9.2, 9.7, "steel"), b(.7, 1.1, 1.95, 3.6, 10.8, "poly"), b(.56, 1.85, 2.2, 3.9, 10.5, "poly"),
    b(.56, -3.7, -.6, 8.4, 12.4, "tan"), b(.54, -2.6, -.5, 5.4, 9.2, "tan", (-26, -.7, 5.4)), *s(.56, .06, -3.0, -1.3, 9.2, 11.4, "black"), *s(.62, .16, -.5, .3, 7.0, 7.8, "steel"), b(.7, -4.0, 1.9, 12.3, 13.0, "gun2"), b(.3, -.4, .4, 12.9, 13.4, "steel"), b(.76, -4.3, 2.1, 13.3, 14.2, "black"),
    *[b(.79, y, y + .24, 13.4, 14.26, "poly2") for y in (-3.6, -2.7, -1.8, -.9, 0, .9)], b(.3, -4.5, -3.6, 9.6, 10.4, "gun2"), b(.4, -4.8, -4.4, 9.4, 10.6, "black")])
part("ap30_stock_adapter", "MagCore AP-30 Stock Adapter", "ap30_stock", [b(.78, -.42, .85, 0, .7, "gun"), b(.7, -.4, .75, .6, 1.2, "gun2"), *s(.78, .08, 0, .4, .2, .5, "steel")], dict(tube=((0, 0, 1.2), "iw4_tube")))


def ap30_mag(name, title, n):
    part(name, title, "ap30_mag", [b(.6, -n, 1.3, -2.1, 2.1, "gun"), *s(.6, .08, -n + .2, 0, -1.4, -1.0, "gun2"), *s(.6, .08, -n + .2, 0, 1.0, 1.4, "gun2"), *s(.6, .06, -n + .5, -.3, -.3, .3, "gun2"), b(.7, -n - .45, -n + .05, -2.3, 2.3, "poly2"), b(.32, 1.2, 1.55, -1.8, 1.2, "brass"), b(.2, 1.25, 1.55, -2.05, -1.7, "copper")])


ap30_mag("ap30_magazine", "Apex AP-30 10-Round Magazine", 4.0)
ap30_mag("ap30_magazine_short", "Apex AP-30 5-Round Magazine", 1.7)


# ================================================================= Ironworks IW-10
part("iw10_lower", "Ironworks IW-10 Lower Receiver", "root", [
    b(.72, -3.0, -1.2, -1.6, 5.9, "gun"), b(.9, -4.7, -1.2, -7.1, -1.4, "gun"), b(.94, -4.95, -4.5, -7.3, -1.3, "gun2"), b(.82, -4.0, -1.25, -7.35, -7.0, "gun"), b(.8, -1.5, -1.2, -7.2, 6.4, "gun2"),
    *[q for z in (-6.7, -5.5, -4.3, -3.1) for q in s(.9, .1, -4.2, -2.6, z, z + .45, "gun2")], *s(.9, .08, -2.35, -1.75, -6.6, -2.2, "gun2"),
    b(.24, -4.4, -4.15, -1.4, 2.5, "gun2"), b(.24, -4.3, -2.8, 2.2, 2.5, "gun2"), b(.13, -3.3, -2.7, .75, 1.1, "steel"), b(.13, -3.85, -3.2, .6, .92, "steel"),
    b(.74, -3.7, -2.5, 2.4, 4.7, "gun"), b(.66, -2.8, -1.2, 4.6, 6.1, "gun"), b(.84, -2.7, .55, 5.9, 7.0, "gun"), b(.9, -.5, .5, 6.3, 6.95, "gun2"),
    *s(.72, .16, -2.35, -1.95, -.95, -.35, "steel", "r"), *s(.72, .1, -2.6, -1.75, -1.15, -.15, "gun2", "r"), *s(.72, .22, -1.9, -1.55, 2.5, 3.6, "gun2"), *s(.72, .28, -1.98, -1.5, 2.4, 2.85, "steel"),
    *s(.72, .08, -2.4, -2.1, .9, 1.2, "steel"), *s(.72, .08, -1.95, -1.65, 1.6, 1.9, "steel"), *s(.72, .2, -2.3, -1.4, -.9, -.45, "gun2", "l"), *s(.9, .06, -1.55, -1.25, -6.8, -6.5, "steel")],
    dict(upper=((0, -1.2, 0), "iw10_upper"), mag=((0, -4.8, -4.25), "iw10_mag"), grip=((0, -3.6, 3.6), "iw4_grip"), tube=((0, 0, 7), "iw4_tube")), gun="iw10", gun_title="Ironworks IW-10")
part("iw10_upper", "Ironworks IW-10 Upper Receiver", "iw10_upper", [
    b(.82, 0, 2.35, -7.4, 6.8, "gun"), b(.64, 2.25, 2.55, -7.7, 6.7, "gun"), *tube(1.06, -7.8, -6.7, "gun2", 1.2), b(.76, .1, .45, -7.3, 6.7, "gun2"),
    *s(.82, .06, .7, 1.8, -5.7, -.4, "black", "r"), *s(.82, .1, .95, 1.55, -5.4, -1.5, "steel", "r"), *s(.82, .12, 1.1, 1.35, -1.4, -.7, "gun2", "r"), *s(.82, .2, .28, .68, -5.7, -.4, "gun2", "r"), *s(.82, .12, 1.8, 2.0, -5.8, -.3, "gun2", "r"),
    *s(.82, .5, .8, 1.95, .1, .9, "gun", "r"), *s(.82, .3, .7, 1.95, .8, 1.5, "gun", "r"), *tube(.36, 2.5, 4.6, "gun2", 1.35, 1.0), *tube(.42, 4.4, 5.0, "steel", 1.35, 1.0),
    *s(.82, .1, .5, 1.95, -6.5, -6.0, "gun2"), *s(.82, .06, .75, 1.75, -5.4, 4.8, "gun2", "l"), b(.4, -.35, .1, -6.9, -6.2, "gun2"), b(.4, -.35, .1, 5.0, 5.6, "gun2"), *rail(-7.7, 6.6, 3.05)],
    dict(barrel=((0, 1.2, -7.8), "iw10_barrel"), handguard=((0, 1.2, -7.8), "iw10_handguard"), handle=((0, 2.15, 6.8), "iw4_handle")), rails=dict(top=mounts("up", 2.9, -7.7, 6.6, "rail_top")))
iw_barrel("iw10_barrel_short", 'Ironworks IW-10 16" Barrel', 16, 9.2, "iw10_barrel", .06)
iw_barrel("iw10_barrel_long", 'Ironworks IW-10 20" Barrel', 20, 9.2, "iw10_barrel", .06)
handguard("iw10_handguard_slotted", "MagCore IW-10 Slotted Handguard", 285, False, "iw10_handguard", ("iw10_barrel", "iw4_gas"))
handguard("iw10_handguard_quad", "Ironworks IW-10 Quad Rail", 210, True, "iw10_handguard", ("iw10_barrel", "iw4_gas"))


def iw10_mag(name, title, n):
    part(name, title, "iw10_mag", [
        b(.64, -2.0, 1.7, -2.35, 2.35, "poly"), b(.63, -n, -1.8, -2.35, 2.35, "poly", (-5, -1.9, 2.35)), *[q for z in (-1.7, -.2, 1.3) for q in s(.63, .08, -n + .3, -.4, z, z + .4, "poly2", tilt=(-4, -1.9, 2.35))],
        *[b(.68, y, y + .28, -2.28, 2.28, "poly2", (-5, -1.9, 2.35)) for y in (-n + .9, -n + 1.8)], b(.76, -n - .55, -n + .1, -2.6, 2.5, "poly2", (-5, -1.9, 2.35)), b(.34, 1.6, 1.98, -2.0, 1.6, "brass"), b(.22, 1.65, 2.0, -2.3, -1.9, "copper")])


iw10_mag("iw10_magazine", "MagCore IW-10 20-Round Magazine", 6.6)
iw10_mag("iw10_magazine_short", "MagCore IW-10 10-Round Magazine", 3.4)


# ================================================================= Ironworks IW-60
part("iw60_receiver", "Ironworks IW-60 Receiver", "root", [
    b(.94, -2.3, 1.0, -8.5, 9.0, "gun"), b(.98, -2.4, -1.95, -8.4, 8.9, "gun2"), b(.98, .7, 1.05, -8.4, 5.0, "gun2"), b(1.0, -2.35, 1.0, -8.6, -7.7, "gun2"), b(.9, .9, 1.5, 4.6, 8.9, "gun"), b(1.0, -2.3, 1.3, 8.2, 9.6, "gun2"), b(.6, -.6, .6, 9.5, 9.72, "gun"),
    *s(.94, .06, -.55, .35, -6.8, 3.6, "gun2", "r"), *s(.94, .14, -.3, .05, -6.4, 3.0, "black", "r"), *s(.94, .55, -.32, .1, -.6, .1, "steel", "r"), *s(1.2, .45, -.42, .2, -.75, .25, "gun2", "r"), *s(.94, .06, -1.75, -.9, -6.0, -2.6, "black", "r"), *s(.94, .1, -1.6, -1.05, -5.7, -3.2, "steel", "r"),
    *s(.94, .06, -1.6, -.2, -5.4, 4.0, "gun2", "l"), *s(.94, .2, .35, 1.02, -5.0, -1.0, "gun2", "l"), *s(.94, .24, .5, .95, -4.6, -1.4, "black", "l"),
    *[r for y, z in ((-.2, -7.5), (-1.6, -7.5), (.2, 4.6), (-1.6, 4.6), (.2, 7.3), (-1.6, 7.3), (-1.6, .6), (-1.6, 2.6)) for r in s(.94, .1, y, y + .34, z, z + .34, "steel")],
    b(.8, -2.75, -2.2, 1.6, 8.2, "gun2"), b(.24, -4.4, -4.12, .6, 4.6, "gun2"), b(.24, -4.3, -2.3, .4, .75, "gun2"), b(.24, -4.3, -2.5, 4.4, 4.75, "gun2"), b(.13, -3.4, -2.5, 3.0, 3.35, "steel"), b(.13, -3.95, -3.3, 2.82, 3.16, "steel"),
    b(1.02, -2.7, -2.3, -6.8, -.2, "gun2")],
    dict(cover=((0, 1.0, 5.0), "iw60_cover"), barrel=((0, 0, -8.5), "iw60_barrel"), handguard=((0, 0, -8.5), "iw60_handguard"), mag=((0, -2.65, -3.4), "iw60_box"), grip=((0, -2.65, 6.0), "iw4_grip"), tube=((0, 0, 9.7), "iw4_tube")), gun="iw60", gun_title="Ironworks IW-60")
part("iw60_cover", "Ironworks IW-60 Feed Cover", "iw60_cover", [
    b(.9, 0, .8, -12.9, 0, "gun"), b(.72, .7, 1.12, -12.7, -.2, "gun"), b(.94, 0, .25, -12.8, -.1, "gun2"), *[b(z_[0], z_[1], z_[2], z, z + .35, "gun2") for z in (-11.4, -8.0, -4.6) for z_ in ((.93, 0, .84), (.75, .7, 1.16))], *s(.9, .1, .3, .6, -10.6, -8.6, "steel"),
    b(.6, 1.05, 1.4, -3.4, -1.2, "gun2"), b(.1, 1.3, 2.3, -1.7, -1.35, "gun2", x=.3), b(.1, 1.3, 2.3, -1.7, -1.35, "gun2", x=-.3), b(.4, 1.3, 1.65, -1.75, -1.3, "gun2"), *tube(.3, -.4, .3, "steel", .3, .78), *tube(.3, -.4, .3, "steel", .3, -.78)])
part("iw60_cover_rail", "Ironworks IW-60 Railed Feed Cover", "iw60_cover", [
    b(.9, 0, .8, -12.9, 0, "gun"), b(.72, .7, 1.05, -12.8, -.1, "gun"), b(.94, 0, .25, -12.8, -.1, "gun2"), *[r for z in (-11.6, -8.2, -4.8, -1.4) for r in s(.9, .08, .2, .7, z, z + .6, "gun2")], *tube(.3, -.4, .3, "steel", .3, .78), *tube(.3, -.4, .3, "steel", .3, -.78), *rail(-12.8, -.3, 1.6)],
    rails=dict(top=mounts("up", 1.45, -12.8, -.3, "rail_top")))


def iw60_barrel(name, title, inches):
    n = inches * 25.4 * MM * SHORT
    part(name, title, "iw60_barrel", [
        *tube(.8, -2.2, 0, "gun2"), *tube(.66, -n * .62, -2.0, "gun"), *tube(.54, -n + 1.0, -n * .62 + .1, "gun"), *tube(.4, -n, -n + 1.1, "steel"), *tube(.44, -n + .2, -n + .3, "gun2"), *tube(.44, -n + .5, -n + .6, "gun2"), *[q for z in (-4.2, -5.4, -6.6, -7.8) for q in tube(.7, z, z + .4, "gun2")],
        *tube(.76, -13.6, -12.2, "gun2"), b(.36, -1.7, -.5, -13.4, -12.3, "gun2"), *tube(.42, -13.8, 0, "gun2", -1.35), *tube(.5, -14.2, -13.2, "steel", -1.35),
        b(.3, .6, 1.3, -13.3, -12.5, "gun2"), b(.07, 1.2, 2.5, -13.0, -12.75, "steel"), b(.08, 1.2, 2.7, -13.25, -12.55, "gun2", x=.3), b(.08, 1.2, 2.7, -13.25, -12.55, "gun2", x=-.3),
        b(.22, .6, 1.8, -2.0, -1.4, "gun2"), b(.22, .6, 1.8, -7.0, -6.4, "gun2"), b(.32, 1.7, 2.35, -7.4, -1.0, "poly"), *[b(.35, 1.66, 2.38, z, z + .25, "poly2") for z in (-6.3, -5.3, -4.3, -3.3, -2.3)]],
        dict(muzzle=((0, 0, -n + .9), "muzzle")), length=n)


iw60_barrel("iw60_barrel_short", 'Ironworks IW-60 14" Barrel', 14)
iw60_barrel("iw60_barrel_long", 'Ironworks IW-60 18" Barrel', 18)


def iw60_handguard(name, title, m, m2, railed):
    n = 11.4
    e = [b(1.0, -1.85, -1.5, -n, 0, m), b(.8, -2.0, -1.8, -n + .2, -.2, m), b(.95, -1.5, -.5, -n - .02, -n + .4, "gun2")]
    for side in (1, -1):
        e += [b(.12, -1.6, .55, -n, 0, m, x=side * .92), b(.16, .4, .75, -n + .2, -.1, m2, x=side * .92), b(.14, -1.7, .7, -n - .1, -n + .7, m2, x=side * .94), b(.14, -1.7, .7, -.7, 0, m2, x=side * .94)]
        if railed:
            e += [b(.08, -.62, .3, -n + .3, -.9, "gun2", x=side * 1.05), *[b(.13, -.78, .46, z, z + .6, "gun2", x=side * 1.16) for z in (-n + .8 + PITCH * i for i in range(9))]]
        else:
            e += [b(.06, -.75, .1, -n + 1.1 + 2.0 * i, -n + 2.5 + 2.0 * i, "black", x=side * 1.02) for i in range(5)] + [b(.08, -1.35, -1.05, -n + .9, -.9, m2, x=side * 1.02)]
    r = dict(bottom=mounts("down", -2.17, -n + .1, -.4, "rail_under"))
    if railed:
        r |= dict(left=mounts("left", -.16, -n + .7, -.7, "rail_side", -1.2), right=mounts("right", -.16, -n + .7, -.7, "rail_side", 1.2))
    part(name, title, "iw60_handguard", e + rail(-n + .1, -.4, -2.32, down=True), rails=r, length=n, encloses=("iw60_barrel",), hollow=True)


iw60_handguard("iw60_handguard_poly", "Ironworks IW-60 Handguard", "poly", "poly2", False)
iw60_handguard("iw60_handguard_rail", "Ironworks IW-60 Railed Handguard", "gun", "gun2", True)


def iw60_box(name, title, n, z0, z1):
    belt = [q for i in range(8) for q in (b(.13, -.5 + .42 * i, -.18 + .42 * i, -1.6, .9, "brass", x=-1.2), b(.09, -.46 + .42 * i, -.22 + .42 * i, -2.3, -1.55, "copper", x=-1.2), b(.15, -.52 + .42 * i, -.16 + .42 * i, -.9, -.6, "gun2", x=-1.2))]
    part(name, title, "iw60_box", [
        b(1.1, -n, -.4, z0, z1, "olive"), b(1.16, -1.1, -.3, z0 - .1, z1 + .1, "olive2"), b(1.16, -n - .15, -n + .5, z0 - .1, z1 + .1, "olive2"), b(.8, -.5, .1, -2.6, 2.4, "gun2"), *[r for z in (z0 + .5, (z0 + z1) / 2 - .2, z1 - .9) for r in s(1.1, .08, -n + .4, -1.0, z, z + .4, "olive2")],
        *s(1.1, .06, -n + 1.4, -n + 2.3, z0 + 1.1, z1 - 1.1, "tan", "r"), *s(1.1, .16, -1.6, -.7, z1 - .5, z1 - .1, "steel"), b(.34, -1.2, -.2, -1.8, 1.1, "gun2", x=-1.1), *belt])


iw60_box("iw60_box", "Ironworks IW-60 100-Round Belt Box", 5.4, -2.9, 2.7)
iw60_box("iw60_box_large", "Ironworks IW-60 200-Round Belt Box", 7.4, -3.3, 3.1)


# ================================================================= Marek R6
part("r6_frame", "Marek R6 Frame", "root", [
    b(.52, -2.95, 1.35, -.9, .1, "gun"), b(.48, .84, 1.4, -.85, 6.0, "gun"), b(.36, 1.35, 1.52, -.8, 5.6, "gun2"), b(.5, -2.95, -2.38, -.85, 6.2, "gun"), b(.86, -2.5, .8, 4.0, 4.9, "gun"), b(.6, -2.7, 1.3, 4.6, 6.4, "gun"), b(.52, -2.6, .6, 6.0, 7.2, "gun", (-14, .6, 6.2)),
    b(.4, -5.0, -2.2, 5.0, 7.0, "gun2", (18, -2.4, 6.0)), b(.28, -4.75, -4.35, 1.2, 4.1, "gun2"), b(.28, -4.55, -2.8, .75, 1.2, "gun2", (-8, -2.9, .9)), b(.28, -4.55, -2.8, 4.0, 4.4, "gun2"), b(.15, -3.7, -2.7, 2.7, 3.1, "steel"), b(.15, -4.2, -3.4, 2.45, 2.85, "steel"),
    b(.26, .0, 1.75, 6.2, 7.0, "gun2", (-16, .4, 6.6)), b(.3, 1.3, 1.75, 6.8, 7.7, "steel", (-16, .4, 6.6)), b(.42, 1.45, 1.75, 4.9, 5.7, "black"), b(.13, 1.7, 2.05, 5.2, 5.6, "black", x=.28), b(.13, 1.7, 2.05, 5.2, 5.6, "black", x=-.28),
    *s(.6, .16, -1.3, -.6, 5.0, 5.8, "steel", "l"), *s(.52, .06, -2.8, -2.5, .6, .9, "steel"), *s(.6, .07, -2.2, -1.9, 5.0, 5.3, "steel"), *s(.6, .07, .5, .8, 5.7, 6.0, "steel"), *s(.86, .05, -2.1, .5, 4.2, 4.5, "gun2")],
    dict(barrel=((0, 0, -.9), "r6_barrel"), cylinder=((0, -.76, .12), "r6_cylinder"), grip=((0, -2.7, 6.0), "r6_grip"), optic=((0, 1.5, 2.0), "pistol_optic")), gun="r6", gun_title="Marek R6")


def r6_cylinder(name, title, fluted, m):
    holes = [(0, .78), (0, -.78), (.44, .4), (-.44, .4), (.44, -.4), (-.44, -.4)]
    part(name, title, "r6_cylinder", [
        *tube(1.24, .05, 3.7, m), *tube(1.27, 2.9, 3.4, "gun2"), *tube(.4, -.1, .1, "steel"), *([r for y in (-.95, .05) for r in s(.905, .05, y, y + .75, .02, 2.5, "gun2")] + [b(w, y, q, .02, 2.5, "gun2") for w in (.3,) for y, q in ((1.5, 1.57), (-1.57, -1.5))] if fluted else [*tube(1.27, .4, .7, "gun2"), *tube(1.27, 1.6, 1.9, "gun2")]),
        *[b(.13, y - .22, y + .22, .0, .3, "black", x=x) for x, y in holes], *[b(.09, y - .15, y + .15, -.04, .3, "copper", x=x) for x, y in holes], *[b(.17, y - .28, y + .28, 3.65, 3.86, "brass", x=x) for x, y in holes], *tube(.34, 3.6, 3.88, "steel")])


r6_cylinder("r6_cylinder", "Marek R6 6-Shot Cylinder", True, "steel")
r6_cylinder("r6_cylinder_heavy", "Marek R6 Heavy Cylinder", False, "gun")


def r6_barrel(name, title, inches, railed=False):
    n = inches * 25.4 * MM
    part(name, title, "r6_barrel", [
        *tube(.58, -n, 0, "gun"), *tube(.62, -n - .02, -n + .35, "gun2"), *tube(.3, -n - .06, -n + .2, "black"), b(.46, -1.75, -.5, -n + (.5 if inches > 3 else .3), 0, "gun"), b(.48, -1.6, -1.05, -n + .8, -.02, "gun2"), b(.2, -1.45, -1.0, -min(n - .5, 4.4), .1, "steel"),
        b(.34, .6, 1.25, -n + .3, 0, "gun"), b(.24, 1.2, 1.38, -n + .4, 0, "gun2"), *([r for i in range(int((n - 1.6) / 1.7)) for r in s(.34, .05, .78, 1.08, -n + 1.0 + 1.7 * i, -n + 2.1 + 1.7 * i, "black")]),
        b(.12, 1.3, 1.95, -n + .5, -n + 1.1, "black"), b(.12, 1.3, 1.65, -n + 1.0, -n + 1.7, "black"), b(.08, 1.6, 1.88, -n + 1.08, -n + 1.16, "red2"), *(rail(-n + .7, -3.2, -2.15, "gun2", .5, True) if railed else [])],
        rails=dict(under=mounts("down", -2.02, -n + .7, -3.2, "pistol_rail")) if railed else {}, length=n)


r6_barrel("r6_barrel_short", 'Marek R6 2.5" Barrel', 2.5)
r6_barrel("r6_barrel_medium", 'Marek R6 4" Barrel', 4)
r6_barrel("r6_barrel_long", 'Marek R6 6" Railed Barrel', 6, True)


def r6_grip(name, title, m, m2, lines):
    part(name, title, "r6_grip", [
        b(.62, -5.6, .3, -1.0, 1.3, m, (20, 0, 0)), b(.66, -5.9, -3.6, -1.35, 1.35, m, (20, 0, 0)), b(.56, -1.7, -.2, -1.5, -.8, m, (20, 0, 0)), b(.69, -4.9, -.9, -.6, .95, m2, (20, 0, 0)), *[b(.71, y, y + .16, -.5, .85, m, (20, 0, 0)) for y in lines],
        b(.68, -6.1, -5.8, -1.45, 1.45, m2, (20, 0, 0)), b(.73, -1.55, -1.2, .0, .35, "brass" if m == "wood" else "steel", (20, 0, 0))])


r6_grip("r6_grip_wood", "Marek R6 Wood Grip", "wood", "wood2", (-4.5, -3.9, -3.3, -2.7, -2.1))
r6_grip("r6_grip_rubber", "MagCore R6 Rubber Grip", "poly", "poly2", (-4.6, -4.2, -3.8, -3.4, -3.0, -2.6, -2.2))


# ================================================================= more attachments
def flat(r):
    """The half width to give s() so that its plates lie on a tube of this radius."""
    return r * .92 * ROUND / WIDE


part("flash_hider", "HushTech Flash Hider", "muzzle", [
    *tube(.56, -1.2, 0, "gun2"), *tube(.62, -.5, -.2, "gun"), *[b(.13, y - .19, y + .19, -2.9, -1.1, "gun2", x=x) for x in (-.3, .3) for y in (-.46, .46)], *tube(.34, -1.35, -1.1, "black"), *tube(.5, -1.75, -1.6, "gun")])
part("compensator", "HushTech Compensator", "muzzle", [
    *tube(.74, -3.6, -.5, "gun2"), *tube(.6, -.7, 0, "gun2"), *tube(.8, -.9, -.5, "gun"), *tube(.78, -3.7, -3.3, "gun"), *[r for z in (-3.1, -2.35, -1.6) for r in s(flat(.74), .06, -.5, .5, z, z + .42, "black")], *[b(.28, .88, .96, z, z + .42, "black") for z in (-3.1, -2.35, -1.6)], *tube(.32, -3.74, -3.6, "black")])
part("suppressor_compact", "HushTech Compact Suppressor", "muzzle", [
    *tube(.78, -4.7, -.7, "dark"), *tube(.72, -1.0, 0, "gun2"), *tube(.84, -1.5, -.8, "gun2"), *tube(.83, -4.9, -4.3, "gun2"), *[q for z in (-3.7, -3.0, -2.3) for q in tube(.81, z, z + .3, "gun")], *tube(.36, -4.94, -4.8, "black")])


def leg(side):
    """A bipod leg, swung out to the side."""
    x, y = side * .42, -.95
    def seg(w, y0, y1, z0, z1, m):
        return dict(a=(x - w, y0, z0), b=(x + w, y1, z1), m=m, rot=("z", side * 17, (x, y, 0)), tube=(x, y))
    return [seg(.3, -4.6, -.6, -.36, .36, "gun"), seg(.22, -7.2, -4.4, -.26, .26, "steel"), seg(.34, -4.9, -4.4, -.42, .42, "gun2"), seg(.36, -7.7, -7.0, -.5, .5, "black")]


part("bipod", "Apex Bipod", "rail_under", [
    b(.58, -.45, .05, -1.2, 1.2, "gun2"), b(.72, -1.25, -.4, -.8, .8, "gun"), b(.4, -1.45, -.6, -1.0, 1.0, "gun2"), *s(.72, .1, -1.0, -.7, -.2, .2, "steel"), *leg(1), *leg(-1)], mount="down", grip=(-1.2, 1.2), like="foregrip")
part("angled_grip", "MagCore Angled Grip", "rail_under", [
    b(.58, -.45, .05, -1.8, 1.8, "poly2"), b(.52, -1.5, -.3, -2.2, 2.2, "poly", (-22, -.4, -2.0)), b(.5, -2.9, -.4, .9, 1.9, "poly"), b(.55, -1.65, -1.35, -1.6, 1.9, "poly2", (-22, -.4, -2.0)), *[b(.54, -1.3, -.7, z, z + .25, "poly2", (-22, -.4, -2.0)) for z in (-.9, -.2, .5, 1.2)]],
    mount="down", grip=(-1.8, 1.8), like="foregrip")
part("stubby_grip", "MagCore Stubby Grip", "rail_under", [
    b(.58, -.45, .05, -1.1, 1.1, "poly2"), b(.5, -2.9, -.3, -.8, .8, "poly"), b(.44, -2.8, -.4, -.92, .92, "poly"), *[b(.55, y, y + .24, -.98, .98, "poly2") for y in (-2.45, -1.85, -1.25)], b(.58, -3.15, -2.8, -.98, .98, "black")], mount="down", grip=(-1.1, 1.1), like="foregrip")
part("tube_dot", "ClearLine Tube Red Dot", "rail_top", [
    b(.68, 0, .4, -1.4, 1.4, "gun2"), b(.46, .3, 1.25, -1.1, 1.1, "gun"), b(.72, 1.05, 1.35, -2.4, 2.0, "gun"), b(.72, 3.1, 3.4, -2.4, 2.0, "gun"), *[b(.09, 1.2, 3.25, -2.4, 2.0, "gun", x=x) for x in (-.66, .66)],
    *[q for z in (-2.6, 1.6) for q in (b(.8, .98, 1.3, z, z + .6, "gun2"), b(.8, 3.15, 3.47, z, z + .6, "gun2"), b(.1, 1.0, 3.45, z, z + .6, "gun2", x=.72), b(.1, 1.0, 3.45, z, z + .6, "gun2", x=-.72))],
    b(.62, 1.3, 3.15, -2.1, -2.0, "glass"), b(.62, 1.3, 3.15, 1.5, 1.6, "glass"), b(.012, 2.21, 2.25, 1.44, 1.46, "red"), *s(.75, .3, 1.8, 2.7, -.6, .4, "gun2", "r"), *s(.75, .38, 2.0, 2.5, -.35, .15, "steel", "r"), b(.34, 3.35, 3.75, -.5, .3, "gun2"), *s(.68, .24, .05, .3, -.5, .5, "steel", "l")],
    aim=(0, 2.23, 1.45), mount="up", grip=(-1.4, 1.4), like="holo_sight")
part("prism_scope", "ClearLine 4x Prism Scope", "rail_top", [
    b(.68, 0, .4, -2.0, 2.0, "gun2"), b(.5, .3, 1.1, -1.7, 1.7, "gun"), b(.74, .9, 2.9, -1.5, 2.0, "gun"), b(.6, 2.8, 3.1, -1.3, 1.8, "gun"), *tube(.92, -4.4, -1.3, "gun", 1.95), *tube(1.02, -4.6, -3.9, "gun2", 1.95), *tube(.8, 1.8, 3.4, "gun2", 1.95), *tube(.86, 3.1, 3.7, "gun", 1.95),
    b(.2, 3.05, 3.25, -3.4, .8, "gun2"), b(.1, 3.2, 3.32, -3.2, .6, "red2"), *s(.74, .24, 1.6, 2.4, -.4, .4, "gun2", "r"), b(.3, 3.05, 3.5, 1.0, 1.6, "gun2"), *s(.74, .06, 1.1, 1.4, -1.2, 1.6, "gun2"), b(.52, 1.1, 2.8, -4.63, -4.6, "lens"), b(.42, 1.25, 2.65, 3.7, 3.73, "lens"),
    *s(.68, .24, .05, .3, -.5, .5, "steel", "l")], aim=(0, 1.95, 3.7), zoom=4, mount="up", grip=(-2.0, 2.0), like="scope")
part("long_scope", "ClearLine 4-16x Scope", "rail_top", [
    b(.68, 0, .35, -3.0, 3.0, "gun2"), b(.42, .25, 1.7, -2.6, -1.7, "gun2"), b(.42, .25, 1.7, 1.7, 2.6, "gun2"), *tube(.84, -2.7, -1.6, "gun2", 2.4), *tube(.84, 1.6, 2.7, "gun2", 2.4), *tube(.64, -6.6, 6.0, "gun", 2.4),
    *tube(.86, -7.4, -6.3, "gun", 2.4), *tube(1.1, -11.4, -7.2, "gun", 2.4), *tube(1.16, -11.6, -10.9, "gun2", 2.4), *tube(1.14, -8.0, -7.6, "gun2", 2.4), *tube(.86, 5.0, 8.6, "gun", 2.4), *tube(.95, 5.4, 6.5, "gun2", 2.4), *tube(.92, 8.2, 8.9, "gun2", 2.4),
    *tube(.76, -.7, .7, "gun2", 2.4), b(.46, 3.1, 4.0, -.5, .5, "gun2"), b(.4, 3.9, 4.3, -.42, .42, "gun"), b(.34, 1.95, 2.85, -.5, .5, "gun2", x=.86), b(.34, 1.95, 2.85, -.5, .5, "gun2", x=-.86), b(.1, 3.3, 3.8, 5.8, 6.1, "steel"),
    b(.78, 1.2, 3.6, -11.63, -11.6, "lens"), b(.6, 1.45, 3.35, 8.9, 8.93, "lens"), *s(.68, .22, .04, .3, -2.4, -1.6, "steel", "l"), *s(.68, .22, .04, .3, 1.6, 2.4, "steel", "l")], aim=(0, 2.4, 8.9), zoom=16, mount="up", grip=(-3.0, 3.0), like="scope")
part("magnifier", "ClearLine Flip Magnifier", "rail_top", [
    b(.68, 0, .4, -1.2, 1.2, "gun2"), b(.4, .3, 1.3, -.7, .7, "gun"), *s(.5, .3, .2, 1.5, -.8, .8, "gun2", "r"), *s(.5, .38, .5, .9, -1.0, 1.0, "steel", "r"), *tube(.84, -1.9, 1.7, "gun", 2.26), *tube(.94, -2.3, -1.6, "gun2", 2.26), *tube(.94, 1.4, 2.1, "gun2", 2.26), *tube(.9, -.4, .4, "gun2", 2.26),
    b(.5, 1.4, 3.1, -2.33, -2.3, "lens"), b(.5, 1.4, 3.1, 2.1, 2.13, "lens")], aim=(0, 2.26, 2.1), zoom=3, mount="up", grip=(-1.2, 1.2), like="scope")
for _color, (_name, _light) in LASERS.items():
    part(f"pistol_{_name}", f"Beacon Compact {_color.title()} Laser", "pistol_rail", [
        b(.5, -.3, .05, -1.2, 1.2, "gun2"), b(.64, -1.4, -.25, -1.6, 1.1, "tan"), b(.5, -1.6, -1.3, -1.4, .9, "tan2"), b(.36, -1.25, -.45, -1.8, -1.5, "tan2"), b(.2, -1.05, -.65, -1.84, -1.75, f"beam_{_color}"), *s(.64, .06, -1.05, -.6, -1.1, .2, f"mark_{_color}"), b(.46, -1.15, -.5, 1.0, 1.35, "black"), *s(.64, .08, -.5, -.3, .4, .8, "steel")],
        mount="down", grip=(-.4, .4), beam=_light, like="pistol_light")
part("pistol_combo", "Beacon Light and Laser Combo", "pistol_rail", [
    b(.5, -.3, .05, -1.4, 1.4, "gun2"), b(.7, -1.75, -.25, -1.5, 1.3, "tan"), *tube(.74, -2.6, -1.4, "tan2", -1.0), *tube(.56, -2.64, -2.5, "lamp", -1.0), b(.5, -2.6, -1.7, -2.3, .9, "tan"), b(.42, -2.45, -1.85, -2.5, -2.2, "tan2"), b(.18, -2.32, -1.98, -2.54, -2.45, "beam_red"),
    *s(.5, .06, -2.4, -2.05, -1.5, -.3, "mark_red"), *s(.7, .06, -1.3, -.6, -.9, .5, "tan2"), b(.5, -1.5, -.5, 1.2, 1.6, "black"), *s(.7, .1, -.55, -.3, -.2, .2, "steel")], mount="down", grip=(-.4, .4), beam=LASERS["red"][1], like="pistol_light")

part("iw4_magazine_short", "MagCore IW-4 20-Round Magazine", "iw4_mag", [
    b(.56, -2.4, 1.7, -1.7, 1.7, "poly"), b(.54, -5.0, -2.2, -1.7, 1.7, "poly", (-8, -2.3, 1.7)), *s(.55, .08, -4.7, -.6, -1.2, -.85, "poly2", tilt=(-6, -2.3, 1.7)), *s(.55, .08, -4.7, -.6, .75, 1.1, "poly2", tilt=(-6, -2.3, 1.7)),
    *[b(.6, y, y + .26, -1.62, 1.62, "poly2", (-8, -2.3, 1.7)) for y in (-3.2, -4.1)], b(.66, -5.5, -4.8, -1.95, 1.85, "poly2", (-8, -2.3, 1.7)), b(.3, 1.6, 1.95, -1.5, 1.2, "brass"), b(.2, 1.65, 2.0, -1.7, -1.3, "copper")])


def drum(name, title, slot, m, m2, neck, depth, y, r):
    """A drum magazine. The rounds lie along the barrel, so its round faces look forward and back: crossed slabs around a hub."""
    d = depth
    def disc(k, a, c, mat):  # stepped corners, k: size against the drum
        q = r * k
        return [b(q * .72 / WIDE, y - q, y + q, a, c, mat), b(q / WIDE, y - q * .72, y + q * .72, a, c, mat), b(q * .87 / WIDE, y - q * .87, y + q * .87, a, c, mat)]
    e = [b(neck[0], y + r - 1.0, neck[1], -d, d, m), b(neck[0] + .05, y + r - .1, y + r + .35, -d - .06, d + .06, m2), *disc(1, -d, d, m), *disc(1.03, -d + .35, -d + .7, m2), *disc(1.03, d - .7, d - .35, m2), *disc(1.02, -.2, .2, m2)]
    for f in (-1, 1):  # both faces: a ring, spokes and the winding key
        def face(k0, k1):
            return sorted((f * (d + k0), f * (d + k1)))
        e += [*disc(.74, *face(-.05, .1), m2), *disc(.56, *face(0, .18), m), b(.16, y - r * .8, y + r * .8, *face(0, .14), m2), b(r * .8 / WIDE, y - .26, y + .26, *face(0, .14), m2), b(.4, y - .65, y + .65, *face(.1, .32), "steel")]
    e += [b(neck[0] * .55, neck[1] - .1, neck[1] + .28, -d + .2, d - .5, "brass"), b(neck[0] * .36, neck[1] - .05, neck[1] + .3, -d, -d + .4, "copper")]
    part(name, title, slot, e)


drum("iw4_drum", "MagCore IW-4 60-Round Drum", "iw4_mag", "poly", "poly2", (.56, 1.7), 1.7, -4.9, 3.3)
drum("zk47_drum", "Zarya ZK-47 75-Round Drum", "zk47_mag", "gun", "gun2", (.62, 1.3), 2.1, -5.2, 3.8)
part("m9c_magazine_long", "Marek M9C 33-Round Magazine", "m9c_mag", [
    b(.46, -4.6, 4.9, -.95, .95, "gun2", (17, 0, 0)), *s(.46, .05, -4.2, 4.4, -.3, .1, "steel", tilt=(17, 0, 0)), b(.74, -.55, -.05, -1.5, 1.4, "poly2", (17, 0, 0)), *[b(.5, y, y + .2, -1.0, 1.0, "gun", (17, 0, 0)) for y in (-3.6, -2.6, -1.6)], b(.62, -5.1, -4.5, -1.25, 1.2, "poly2", (17, 0, 0)),
    b(.56, -5.25, -5.0, -1.1, 1.05, "poly", (17, 0, 0)), b(.24, 4.8, 5.1, -.8, .6, "brass", (17, 0, 0))])
iw_barrel("iw4_barrel_rifle", 'Ironworks IW-4 20" Barrel', 20, 9.2)
handguard("iw4_handguard_long", "MagCore Long Slotted Handguard", 285, False)
part("iw4_stock_skeleton", "MagCore Skeleton Stock", "iw4_stock", [
    b(.68, -.85, .85, 0, 1.9, "gun"), b(.72, -.6, .6, .3, .8, "gun2"), b(.34, .15, .75, 1.7, 9.6, "gun"), b(.38, .32, .56, 2.4, 9.0, "gun2"), b(.32, -1.3, -.65, 1.0, 9.9, "gun", (-24, -.8, 1.0)), b(.28, -2.9, .3, 5.4, 5.9, "gun"), b(.5, -5.2, .95, 9.2, 9.8, "gun2"), b(.62, -5.4, 1.05, 9.7, 10.3, "black"),
    *[b(.65, y, y + .22, 9.8, 10.35, "poly2") for y in (-4.7, -3.8, -2.9, -2.0, -1.1, -.2)], *s(.68, .1, -.5, -.1, 1.1, 1.5, "steel")])
part("iw4_stock_precision", "Apex Precision Stock", "iw4_stock", [
    b(.72, -.95, .9, 0, 9.4, "poly"), *s(.72, .06, -.25, .2, .8, 8.8, "poly2"), b(.2, .8, 1.3, 3.4, 3.9, "steel"), b(.2, .8, 1.3, 7.2, 7.7, "steel"), b(.68, 1.15, 1.75, 2.4, 8.7, "poly"), b(.54, 1.65, 1.95, 2.7, 8.4, "poly2"), b(.66, -4.2, -.8, 5.4, 9.4, "poly"), b(.6, -2.6, -.7, 2.4, 6.4, "poly", (-24, -.8, 2.4)),
    *s(.66, .06, -3.4, -1.5, 6.4, 8.6, "black"), *s(.72, .18, -.5, .1, 4.8, 5.6, "steel"), b(.72, -4.5, 1.2, 9.3, 9.9, "gun2"), b(.3, -2.0, -1.2, 9.8, 10.3, "steel"), b(.76, -4.8, 1.4, 10.2, 11.0, "black"), *[b(.79, y, y + .22, 10.3, 11.06, "poly2") for y in (-4.1, -3.2, -2.3, -1.4, -.5, .4)],
    b(.34, -4.7, -4.1, 6.6, 7.6, "gun2")])


# ================================================================= Longmen LM-95, a bullpup: the magazine and the action sit behind the grip
# The seam at z = 0 is the front of the body; the butt ends 22 units behind it.
part("lm95_receiver", "Longmen LM-95 Body", "root", [
    b(.8, -1.6, 1.25, -.2, 20.0, "poly"), b(.86, -1.75, 1.4, -.4, .7, "gun2"), b(.6, 1.2, 1.75, .4, 19.0, "gun"), b(.5, 1.7, 1.95, .9, 3.4, "gun2"), b(.5, 1.7, 1.95, 13.4, 16.0, "gun2"),
    b(.84, -1.85, -1.4, -.2, 9.0, "poly2"),
    b(.86, -4.6, 1.4, 19.4, 21.4, "poly"), b(.9, -4.8, 1.5, 21.3, 22.1, "black"), *[b(.93, y, y + .22, 21.4, 22.16, "poly2") for y in (-4.1, -3.1, -2.1, -1.1, -.1, .9)],
    b(.7, 1.2, 1.9, 14.0, 19.6, "poly2"), b(.74, -3.4, -1.5, 14.6, 19.6, "poly"), b(.6, -4.5, -3.2, 13.0, 19.8, "poly2"), *s(.74, .07, -2.9, -2.0, 15.4, 18.6, "black"),
    b(.78, -3.1, -1.5, 8.4, 13.2, "poly"), b(.84, -3.15, -2.65, 8.3, 13.3, "poly2"), b(.3, -2.9, -2.0, 13.2, 14.0, "steel"),
    b(.6, -6.2, -1.4, 3.4, 5.6, "poly", (20, -1.6, 4.5)), *[b(.66, y, y + .18, 3.6, 5.4, "poly2", (20, -1.6, 4.5)) for y in (-5.4, -4.7, -4.0, -3.3, -2.6)], b(.64, -6.55, -6.0, 3.3, 5.8, "black", (20, -1.6, 4.5)),
    b(.58, -6.75, -5.85, -.4, 4.6, "poly"), b(.58, -6.6, -1.5, -1.0, .1, "poly", (10, -1.5, -.2)), b(.13, -3.3, -1.7, 1.5, 1.85, "steel"), b(.13, -3.8, -3.2, 1.25, 1.6, "steel"),
    *s(.8, .08, -.2, .85, 9.6, 13.4, "black", "r"), *s(.8, .1, .1, .6, 10.0, 13.0, "steel", "r"), *s(.8, .2, .9, 1.15, 9.5, 13.6, "gun2", "r"),
    *s(.8, .2, -1.15, -.65, 15.2, 16.2, "gun2", "l"), *s(.8, .3, -1.05, -.75, 15.6, 17.0, "steel", "l"),
    *[r for z in (1.4, 7.6, 18.2) for r in s(.8, .08, -.4, -.05, z, z + .35, "steel")]],
    dict(barrel=((0, 0, 0), "lm95_barrel"), handguard=((0, 0, 0), "lm95_handguard"), handle=((0, 1.9, 2.0), "lm95_handle"), mag=((0, -3.05, 10.8), "lm95_mag")), gun="lm95", gun_title="Longmen LM-95")


def lm95_barrel(name, title, n):
    g = min(n - 3, 9.6)
    part(name, title, "lm95_barrel", [*tube(.6, -1.4, 0, "steel"), *tube(.46, -n + .9, -1.2, "gun"), *tube(.34, -n, -n + 1.0, "steel"), *tube(.4, -n + .25, -n + .4, "gun2"),
                                      b(.4, -.45, 1.0, -g - .9, -g + .3, "gun2"), *tube(.3, -g, -.5, "gun2", .75), b(.2, -.7, -.4, -g - .7, -g - .1, "steel")], dict(muzzle=((0, 0, -n + .9), "muzzle")), length=n)


lm95_barrel("lm95_barrel_short", "Longmen LM-95 Carbine Barrel", 11.5)
lm95_barrel("lm95_barrel_standard", "Longmen LM-95 Barrel", 15.0)
lm95_barrel("lm95_barrel_long", "Longmen LM-95 Heavy Barrel", 21.0)
part("lm95_handguard_poly", "Longmen LM-95 Handguard", "lm95_handguard", [
    b(.84, -1.5, 1.15, -8.4, 0, "poly"), b(.6, -1.75, -1.4, -8.0, -.2, "poly"), b(.6, 1.1, 1.5, -8.2, -.1, "poly2"), b(.9, -1.6, 1.25, -8.6, -7.9, "poly2"), b(.5, -.5, .5, -8.66, -8.5, "black"),
    *[r for z in (-7.0, -5.6, -4.2, -2.8, -1.4) for r in s(.84, .1, -1.2, .8, z, z + .6, "poly2")]], length=8.6, encloses=("lm95_barrel",), hollow=True)
part("lm95_handguard_rail", "Volga LM-95 Rail Handguard", "lm95_handguard", [
    b(.84, -1.5, 1.15, -8.4, 0, "gun"), b(.6, 1.1, 1.5, -8.2, -.1, "gun2"), b(.9, -1.6, 1.25, -8.6, -7.9, "gun2"), b(.5, -.5, .5, -8.66, -8.5, "black"),
    *[r for z in (-6.6, -4.4, -2.2) for r in s(.84, .06, -.5, .5, z, z + 1.2, "black")], *rail(-8.4, -.3, -2.15, down=True),
    *[q for z in (-7.8, -6.7, -5.6, -4.5, -3.4, -2.3, -1.2) for q in s(.84, .24, -.6, .6, z, z + .6, "gun2")]],
    rails=dict(bottom=mounts("down", -2.0, -8.4, -.3, "rail_under"), left=mounts("left", 0, -8.0, -.4, "rail_side", -1.05), right=mounts("right", 0, -8.0, -.4, "rail_side", 1.05)), length=8.6, encloses=("lm95_barrel",), hollow=True)
_HANDLE = [b(.46, 0, 2.7, -1.0, .8, "gun"), b(.46, 0, 2.6, 12.6, 14.8, "gun"), b(.5, -.05, .5, -1.6, 1.4, "gun2"), b(.5, -.05, .5, 12.0, 15.6, "gun2"), b(.36, 2.0, 2.7, .6, 12.8, "gun"), b(.4, 2.55, 2.85, .2, 13.2, "gun2"),
           b(.2, .5, .95, 3.6, 5.4, "steel"), b(.2, .9, 2.0, 4.0, 4.5, "steel"), *s(.46, .1, .6, 1.8, -.7, .4, "gun2"), *s(.46, .1, .6, 1.8, 13.0, 14.4, "gun2")]
part("lm95_carry_handle", "Longmen LM-95 Carry Handle", "lm95_handle", _HANDLE + [
    b(.34, 2.7, 3.0, -.8, .6, "gun2"), b(.09, 2.9, 4.15, -.6, .3, "gun2", x=.34), b(.09, 2.9, 4.15, -.6, .3, "gun2", x=-.34), b(.05, 2.95, 3.6, -.25, -.05, "steel"),
    b(.34, 2.6, 3.05, 13.4, 14.6, "gun2"), b(.1, 3.0, 4.05, 13.8, 14.3, "gun2", x=.26), b(.1, 3.0, 4.05, 13.8, 14.3, "gun2", x=-.26), b(.34, 3.95, 4.2, 13.8, 14.3, "gun2")])
part("lm95_rail_handle", "Volga LM-95 Rail Handle", "lm95_handle", _HANDLE + [*rail(-1.0, 14.6, 3.35), b(.09, 3.35, 4.3, -.9, -.6, "gun2", x=.34), b(.09, 3.35, 4.3, -.9, -.6, "gun2", x=-.34)],
    rails=dict(top=mounts("up", 3.2, -.6, 14.6, "rail_top")))


def lm95_curve(n30=True):
    return [b(.56, -2.2, 1.4, -1.55, 1.55, "poly"), b(.54, -5.0, -2.0, -1.55, 1.55, "poly", (-10, -2.1, 1.55)), b(.53, -8.0, -4.7, -2.0, 1.1, "poly", (-19, -4.8, 1.1)),
            *s(.55, .08, -4.8, -.6, -.9, -.5, "poly2", tilt=(-7, -2.1, 1.55)), *[b(.6, y, y + .24, -1.48, 1.48, "poly2", (-10, -2.1, 1.55)) for y in (-3.0, -3.9)],
            *[b(.59, y, y + .24, -1.92, 1.02, "poly2", (-19, -4.8, 1.1)) for y in (-5.6, -6.5, -7.3)], b(.66, -8.6, -7.9, -2.25, 1.3, "poly2", (-19, -4.8, 1.1)), b(.3, 1.3, 1.65, -1.35, 1.1, "brass"), b(.2, 1.35, 1.7, -1.55, -1.15, "copper")]


part("lm95_magazine", "Longmen LM-95 30-Round Magazine", "lm95_mag", lm95_curve())

# ================================================================= Daehan DH-2
part("dh2_receiver", "Daehan DH-2 Receiver", "root", [
    b(.78, 0, 2.3, -6.0, 6.8, "gun"), b(.6, 2.2, 2.45, -5.8, 6.6, "gun2"), b(.74, -1.4, .05, -5.5, 6.6, "gun2"), b(.84, -4.0, -1.2, -5.2, -1.2, "gun"), b(.9, -4.2, -3.8, -5.35, -1.05, "gun2"), b(.8, -3.4, -1.2, -5.45, -5.1, "gun2"),
    b(.24, -4.0, -3.75, -1.3, 2.5, "gun2"), b(.24, -3.9, -2.6, 2.2, 2.5, "gun2"), b(.13, -2.7, -1.4, .75, 1.1, "steel"), b(.13, -3.3, -2.6, .6, .92, "steel"),
    b(.7, -3.7, -1.3, 2.4, 4.7, "gun"), b(.62, -2.4, -1.3, 4.6, 6.2, "gun"), b(.82, -1.5, 2.4, 6.5, 7.2, "gun2"), *tube(1.0, -6.1, -5.3, "gun2", 1.2),
    *s(.78, .06, .7, 1.75, -3.9, .2, "black", "r"), *s(.78, .1, .95, 1.5, -3.6, -.9, "steel", "r"), *s(.78, .12, 1.75, 1.95, -4.0, .3, "gun2", "r"), b(.45, .7, 1.2, .9, 1.7, "steel", x=1.05),
    *s(.78, .1, .5, 1.6, .5, .9, "gun2", "r"), *s(.74, .2, -.9, -.45, 3.0, 4.3, "gun2", "l"), *s(.84, .06, -3.0, -1.7, -4.6, -1.8, "gun2"),
    *[r for y, z in ((-.9, -5.0), (-.9, 5.6), (.3, -5.2), (.3, 5.8)) for r in s(.78, .08, y, y + .3, z, z + .3, "steel")]],
    dict(top=((0, 2.35, 2.4), "dh2_top"), barrel=((0, 1.2, -6), "dh2_barrel"), handguard=((0, 1.2, -6), "dh2_handguard"), mag=((0, -4.1, -3.2), "iw4_mag"), grip=((0, -3.6, 3.6), "iw4_grip"), stock=((0, .3, 7.2), "dh2_stock")),
    gun="dh2", gun_title="Daehan DH-2")
part("dh2_rear_sight", "Daehan DH-2 Sight Block", "dh2_top", [
    b(.56, 0, .55, -2.4, 3.0, "gun"), b(.5, .5, .85, -.6, 2.6, "gun2"), b(.1, .6, 2.05, .5, 2.0, "gun", x=.46), b(.1, .6, 2.05, .5, 2.0, "gun", x=-.46), b(.36, .7, 1.05, 1.1, 1.5, "gun2"), b(.07, .95, 1.9, 1.2, 1.4, "gun2", x=.2), b(.07, .95, 1.9, 1.2, 1.4, "gun2", x=-.2),
    b(.26, 1.8, 1.98, 1.2, 1.4, "gun2"), *s(.56, .22, .7, 1.3, .8, 1.5, "steel", "r")])
part("dh2_top_rail", "Daehan DH-2 Top Rail", "dh2_top", [*rail(-7.6, 3.6, .8), b(.56, 0, .3, -7.6, 3.6, "gun")], rails=dict(top=mounts("up", .65, -7.6, 3.6, "rail_top")))


def dh2_barrel(name, title, inches_mm):
    n, g = inches_mm * MM * SHORT, 13.4
    part(name, title, "dh2_barrel", [
        *tube(.7, -1.3, 0, "steel"), *tube(.82, -1.0, -.6, "steel"), *tube(.5, -g, -1.2, "gun"), *tube(.4, -n + .9, -g + .2, "gun"), *tube(.32, -n, -n + 1.0, "steel"), *tube(.37, -n + .3, -n + .45, "gun2"),
        *tube(.34, -g, -.8, "gun2", .95), b(.46, -.55, 1.3, -g - 1.0, -g + .5, "gun2"), b(.24, 1.2, 1.75, -g - .8, -g + .3, "gun2"), b(.09, 1.7, 2.95, -g - .6, -g + .1, "gun2", x=.34), b(.09, 1.7, 2.95, -g - .6, -g + .1, "gun2", x=-.34),
        b(.05, 1.7, 2.55, -g - .35, -g - .15, "steel"), b(.2, -.9, -.5, -g - .7, -g, "steel")], dict(muzzle=((0, 0, -n + .9), "muzzle")), length=n)


dh2_barrel("dh2_barrel_short", "Daehan DH-2 Carbine Barrel", 310 + 10)
dh2_barrel("dh2_barrel_standard", "Daehan DH-2 Barrel", 465)
part("dh2_handguard_poly", "Daehan DH-2 Handguard", "dh2_handguard", [
    b(1.0, -1.0, 1.1, -12.0, 0, "poly"), b(.76, -1.3, -.95, -11.8, -.2, "poly"), b(.76, 1.05, 1.45, -11.8, -.2, "poly"), b(1.05, -1.1, 1.2, -12.3, -11.7, "gun2"), b(1.06, -1.1, 1.2, -.7, 0, "gun2"), b(.6, -.6, .6, -12.36, -12.2, "black"),
    *[r for z in (-10.6, -9.2, -7.8, -6.4, -5.0, -3.6, -2.2) for r in s(1.0, .1, -.8, .8, z, z + .7, "poly2")]], length=12.3, encloses=("dh2_barrel",), hollow=True)
part("dh2_handguard_rail", "Daehan DH-2 Quad Rail", "dh2_handguard", [
    b(.9, -.95, 1.05, -12.0, 0, "gun"), b(1.05, -1.1, 1.2, -12.3, -11.7, "gun2"), b(1.06, -1.1, 1.2, -.7, 0, "gun2"), b(.6, -.6, .6, -12.36, -12.2, "black"), *[r for z in (-9.4, -6.2, -3.0) for r in s(.9, .06, -.5, .5, z, z + 1.6, "black")],
    *rail(-11.7, -.7, 1.85), *rail(-11.7, -.7, -1.75, down=True), *[q for i in range(10) for q in s(.9, .26, -.6, .6, -11.6 + i * 1.1, -11.0 + i * 1.1, "gun2")]],
    rails=dict(top=mounts("up", 1.7, -11.7, -.7, "rail_top"), bottom=mounts("down", -1.6, -11.7, -.7, "rail_under"), left=mounts("left", 0, -11.6, -.8, "rail_side", -1.14), right=mounts("right", 0, -11.6, -.8, "rail_side", 1.14)),
    length=12.3, encloses=("dh2_barrel",), hollow=True)
part("dh2_stock_folding", "Daehan DH-2 Folding Stock", "dh2_stock", [
    b(.78, -1.5, 2.0, -.1, 1.2, "gun2"), *tube(.4, .2, 1.2, "steel", .3, .75), b(.6, .5, 1.7, 1.0, 9.6, "poly"), b(.5, 1.6, 1.95, 3.0, 9.0, "poly2"), b(.5, -1.4, -.5, 1.0, 3.4, "poly"), b(.46, -1.5, -.6, 2.8, 10.2, "poly", (-19, -1.0, 2.8)),
    b(.66, -4.6, 1.8, 9.4, 10.8, "poly"), b(.7, -4.8, 1.9, 10.7, 11.4, "black"), *[b(.73, y, y + .22, 10.8, 11.46, "poly2") for y in (-4.1, -3.1, -2.1, -1.1, -.1, .9)], *s(.6, .06, .8, 1.4, 2.0, 8.6, "poly2"), b(.2, -3.6, -3.0, 8.9, 9.6, "steel")])
part("dh2_stock_adapter", "Daehan DH-2 Stock Adapter", "dh2_stock", [b(.78, -1.5, 2.0, -.1, 1.2, "gun2"), b(.66, -.9, 1.1, 1.0, 2.0, "gun"), *s(.66, .1, -.4, .1, 1.2, 1.7, "steel")], dict(tube=((0, .1, 1.9), "iw4_tube")))

# ================================================================= Longmen LM-92
part("lm92_frame", "Longmen LM-92 Frame", "root", [
    b(.72, -1.7, -.35, -5.8, 3.8, "poly"), b(.77, -.75, -.4, -5.7, 3.6, "poly2"), b(.72, -6.8, -.9, .0, 3.9, "poly", (13, -1, 1.9)), b(.78, -6.1, -2.0, .5, 3.4, "poly2", (13, -1, 1.9)), b(.76, -7.1, -6.6, -.2, 4.1, "black", (13, -1, 1.9)),
    b(.5, -1.6, -.4, 3.4, 4.6, "poly"), b(.48, -4.5, -3.75, -3.9, .3, "poly"), b(.48, -4.4, -1.5, -4.5, -3.6, "poly"), b(.3, -3.4, -1.5, -.1, .5, "poly"), b(.14, -2.6, -1.5, -1.45, -1.15, "steel"), b(.14, -3.3, -2.5, -1.65, -1.3, "steel"),
    *rail(-5.7, -3.0, -1.95, "poly2", .5, True), *s(.72, .1, -1.3, -1.05, -1.8, .4, "steel"), *s(.72, .2, -1.6, -1.05, .9, 1.5, "black", "l"), *s(.78, .06, -5.4, -2.3, .9, 3.0, "black", "l")],
    dict(slide=((0, -.35, 0), "lm92_slide"), mag=((0, -6.3, 3.4), "lm92_mag")), rails=dict(under=mounts("down", -1.85, -5.7, -3.0, "pistol_rail")), gun="lm92", gun_title="Longmen LM-92")
part("lm92_slide", "Longmen LM-92 Slide", "lm92_slide", [
    b(.1, 1.95, 2.35, -5.9, -5.5, "black"), b(.45, 1.95, 2.06, 3.0, 3.5, "black"), b(.14, 2.0, 2.34, 3.0, 3.5, "black", x=.31), b(.14, 2.0, 2.34, 3.0, 3.5, "black", x=-.31),
    b(.8, 0, 1.6, -6.2, 3.9, "gun"), b(.66, 1.55, 2.0, -6.0, 3.7, "gun"), b(.86, 0, .4, -6.3, -1.9, "gun2"), b(.82, 0, .25, -1.9, 3.85, "gun2"), *s(.8, .06, .8, 1.7, -2.4, .0, "steel", "r"), b(.55, 1.82, 2.04, -2.4, .0, "steel"),
    *[r for z in (1.2, 1.8, 2.4, 3.0) for r in s(.8, .1, .35, 1.5, z, z + .26, "gun2")], b(.55, .25, 1.4, -6.34, -6.24, "black"), b(.3, 2.0, 2.2, -4.6, -1.0, "gun2"), *s(.8, .08, 1.0, 1.2, .2, 1.0, "steel", "r")],
    dict(optic=((0, 1.9, 1.7), "pistol_optic"), barrel=((0, .85, -1.0), "lm92_barrel")), encloses=("lm92_barrel",))
part("lm92_barrel", "Longmen LM-92 Barrel", "lm92_barrel", [
    *tube(.42, -6.6, 0, "steel"), b(.46, -.45, .6, -1.1, .9, "steel"), *tube(.46, -6.4, -6.3, "gun2"), *tube(.46, -6.15, -6.05, "gun2"), *tube(.46, -5.9, -5.8, "gun2")], dict(muzzle=((0, 0, -5.7), "muzzle")), length=6.6)
part("lm92_magazine", "Longmen LM-92 20-Round Magazine", "lm92_mag", [
    b(.48, -.1, 5.2, -1.15, 1.15, "gun2", (13, 0, 0)), *s(.48, .05, .4, 4.7, -.4, .1, "steel", tilt=(13, 0, 0)), b(.8, -.7, -.05, -1.9, 1.8, "poly2", (13, 0, 0)), b(.74, -.85, -.6, -1.75, 1.65, "poly", (13, 0, 0)), b(.24, 5.1, 5.4, -1.0, .7, "brass", (13, 0, 0))])

drum("lm95_drum", "Longmen LM-95 75-Round Drum", "lm95_mag", "gun", "gun2", (.56, 1.4), 1.9, -4.9, 3.5)

# ================================================================= Volga SG-8, a box-fed semi-automatic shotgun on the G-12's barrels
part("sg8_receiver", "Volga SG-8 Receiver", "root", [
    b(.8, -2.4, 1.2, -6.5, 6.0, "gun"), b(.64, 1.1, 1.5, -6.4, 5.8, "gun2"), b(.84, -2.3, 1.1, -6.55, -5.7, "gun2"), b(.82, -2.2, .9, 5.3, 6.05, "gun2"), *rail(-6.3, 5.6, 1.95),
    b(.86, -3.7, -2.3, -4.5, -.6, "poly"), b(.9, -3.9, -3.5, -4.65, -.45, "poly2"), *s(.8, .06, -.5, .7, -3.6, .2, "black", "r"), *s(.8, .14, .1, .5, .3, 1.4, "steel", "r"), *s(.8, .08, -1.9, -1.5, -6.0, 5.2, "tan"),
    b(.24, -4.35, -4.05, .6, 4.6, "gun2"), b(.24, -4.2, -2.3, 4.4, 4.75, "gun2"), b(.13, -3.5, -2.3, 2.6, 2.95, "steel"), *[r for y, z in ((-1.2, -5.2), (-1.2, 4.6), (.3, 4.6)) for r in s(.8, .08, y, y + .34, z, z + .34, "steel")]],
    dict(barrel=((0, 0, -6.5), "g12_barrel"), handguard=((0, 0, -6.5), "sg8_handguard"), mag=((0, -3.7, -2.5), "sg8_mag"), grip=((0, -2.4, 3.6), "iw4_grip"), tube=((0, -.3, 6.0), "iw4_tube")),
    rails=dict(top=mounts("up", 1.95, -6.3, 5.6, "rail_top")), gun="sg8", gun_title="Volga SG-8")
part("sg8_handguard_poly", "Volga SG-8 Handguard", "sg8_handguard", [
    b(1.0, -1.75, -.7, -8.4, 0, "poly"), *s(.8, .24, -.9, .9, -8.2, -.2, "poly"), *[r for z in (-7.2, -5.6, -4.0, -2.4) for r in s(1.02, .08, -1.4, .4, z, z + .6, "poly2")]], length=8.4, hollow=True)
part("sg8_handguard_rail", "Volga SG-8 Rail Handguard", "sg8_handguard", [
    b(.9, -1.5, -.7, -8.4, 0, "gun"), *s(.8, .2, -.9, .9, -8.2, -.2, "gun2"), *rail(-8.3, -.2, -2.05, down=True), *[r for z in (-7.0, -4.8, -2.6) for r in s(1.0, .06, -.4, .2, z, z + 1.0, "black")]],
    rails=dict(bottom=mounts("down", -2.05, -8.3, -.2, "rail_under")), length=8.4, hollow=True)
part("sg8_magazine", "Volga SG-8 5-Shell Magazine", "sg8_mag", [
    b(.66, -4.0, -.05, -1.7, 1.7, "gun2"), *s(.66, .06, -3.6, -.4, -1.1, -.7, "steel"), *s(.66, .06, -3.6, -.4, .7, 1.1, "steel"), b(.76, -4.4, -3.9, -1.85, 1.85, "poly2"), b(.34, -.1, .3, -1.3, 1.3, "brass")])
drum("sg8_drum", "Volga SG-8 12-Shell Drum", "sg8_mag", "gun", "gun2", (.66, 1.7), 1.8, -3.4, 2.7)

# ================================================================= Karst K-9, a compact submachine gun fed through the grip
part("k9_receiver", "Karst K-9 Body", "root", [
    b(.72, -.9, 1.15, -4.2, 4.8, "gun"), b(.58, 1.05, 1.4, -4.15, 4.7, "gun2"), *rail(-4.1, 4.6, 1.85), b(.76, -.85, 1.1, -4.3, -3.8, "gun2"), b(.74, -.8, .95, 4.7, 5.1, "gun2"),
    b(.7, -1.6, -.85, -3.9, 4.0, "poly"), b(.62, -6.0, -1.4, .2, 3.0, "poly", (10, -1.4, 1.6)), *[b(.66, y, y + .16, .4, 2.8, "poly2", (10, -1.4, 1.6)) for y in (-5.2, -4.5, -3.8, -3.1, -2.4)],
    b(.3, -3.5, -3.15, -2.6, .4, "poly"), b(.3, -3.3, -1.5, -2.9, -2.5, "poly"), b(.13, -2.9, -1.5, -.7, -.4, "steel"), *s(.72, .06, -.2, .75, -2.4, .6, "black", "r"), *s(.72, .2, .3, .7, 1.8, 2.8, "steel", "l"),
    b(.66, -2.2, -1.55, -3.9, -2.9, "poly2"), *s(.72, .08, -.6, -.3, -3.6, 4.2, "tan")],
    dict(barrel=((0, 0, -4.2), "k9_barrel"), mag=((0, -5.9, 2.0), "m9c_mag"), stock=((0, -.1, 5.1), "m9k_stock")),
    rails=dict(top=mounts("up", 1.85, -4.1, 4.6, "rail_top")), gun="k9", gun_title="Karst K-9")


def k9_barrel(name, title, n, shroud):
    e = [*tube(.56, -.9, 0, "steel"), *tube(.4, -n, -.8, "gun"), *tube(.44, -n, -n + .4, "steel")]
    if shroud:
        e += [*tube(.78, -n + 1.3, -.1, "poly"), *[q for z in range(1, int(n) - 1) for q in tube(.82, -z - .5, -z - .2, "poly2")]]
    part(name, title, "k9_barrel", e, dict(muzzle=((0, 0, -n + .4), "muzzle")), length=n)


k9_barrel("k9_barrel_short", "Karst K-9 Short Barrel", 3.6, False)
k9_barrel("k9_barrel_long", "Karst K-9 Shrouded Barrel", 7.8, True)

# ================================================================= Nordvik MG-51, a belt-fed machine gun
part("mg51_receiver", "Nordvik MG-51 Receiver", "root", [
    b(.96, -2.1, 1.1, -8.0, 8.0, "gun"), b(.8, 1.0, 1.45, -7.9, 7.6, "gun2"), *rail(-6.6, 5.6, 1.95), b(1.0, -2.2, -1.75, -7.9, 7.9, "gun2"), b(1.02, -2.15, 1.15, -8.15, -7.2, "gun2"), b(1.0, -2.1, 1.0, 7.6, 8.6, "gun2"),
    *s(.96, .06, -.3, .6, -5.6, 1.6, "black", "r"), *s(.96, .5, -.3, .15, 2.6, 3.3, "steel", "r"), *s(.96, .06, -1.5, -.4, -6.4, -2.4, "gun2"), *s(.96, .14, .3, .9, -1.6, 2.6, "gun2", "l"),
    *[r for y, z in ((-1.4, -7.0), (.3, -7.0), (-1.4, 5.0), (.3, 5.0), (-1.4, 7.0)) for r in s(.96, .1, y, y + .34, z, z + .34, "steel")],
    b(.82, -2.6, -2.0, -.6, 6.6, "gun2"), b(.24, -4.3, -4.0, .8, 5.0, "gun2"), b(.24, -4.2, -2.3, 4.7, 5.05, "gun2"), b(.13, -3.5, -2.3, 3.0, 3.35, "steel"),
    b(1.3, -1.9, -1.3, -12.6, -8.0, "olive"), *s(1.3, .06, -1.7, -1.45, -12.2, -8.4, "olive2"), *rail(-12.4, -8.4, -2.5, down=True)],
    dict(barrel=((0, 0, -8.0), "mg51_barrel"), mag=((0, -2.2, -3.4), "mg51_box"), grip=((0, -2.6, 4.0), "iw4_grip"), tube=((0, -.4, 8.6), "iw4_tube")),
    rails=dict(top=mounts("up", 1.95, -6.6, 5.6, "rail_top"), bottom=mounts("down", -2.5, -12.4, -8.4, "rail_under")), gun="mg51", gun_title="Nordvik MG-51")


def mg51_barrel(name, title, n):
    part(name, title, "mg51_barrel", [*tube(.78, -1.6, 0, "gun2"), *tube(.56, -n + 1.4, -1.4, "gun"), *tube(.7, -n, -n + 1.5, "gun2"), *tube(.4, -n - .1, -n + .2, "black"),
         *[q for z in range(5, int(n) - 3) for q in tube(.66, -z - .5, -z - .15, "steel")], b(.12, .5, 2.1, -n + 1.8, -n + 2.2, "gun2")], dict(muzzle=((0, 0, -n + .3), "muzzle")), length=n)


mg51_barrel("mg51_barrel_short", "Nordvik MG-51 Short Barrel", 14.0)
mg51_barrel("mg51_barrel_long", "Nordvik MG-51 Long Barrel", 20.0)


def mg51_box(name, title, n, z0, z1):
    belt = [q for i in range(6) for q in (b(.14, -.4 + .46 * i, -.06 + .46 * i, -1.7, 1.1, "brass", x=-1.25), b(.1, -.36 + .46 * i, -.1 + .46 * i, -2.5, -1.65, "copper", x=-1.25), b(.16, -.42 + .46 * i, -.04 + .46 * i, -.9, -.55, "gun2", x=-1.25))]
    part(name, title, "mg51_box", [b(1.15, -n, -.2, z0, z1, "tan"), b(1.22, -.9, -.1, z0 - .1, z1 + .1, "tan2"), b(1.22, -n - .15, -n + .5, z0 - .1, z1 + .1, "tan2"), b(.8, -.3, .2, -2.4, 2.2, "gun2"),
         *[r for z in (z0 + .5, z1 - .9) for r in s(1.15, .08, -n + .7, -1.0, z, z + .4, "tan2")], *belt])


mg51_box("mg51_box", "Nordvik MG-51 50-Round Box", 4.2, -2.6, 2.4)
mg51_box("mg51_box_large", "Nordvik MG-51 100-Round Box", 5.8, -3.4, 3.2)

# ================================================================= attachments that go on many guns
part("linear_comp", "HushTech Linear Compensator", "muzzle", [
    *tube(.62, -.7, 0, "gun2"), *tube(.82, -3.4, -.6, "gun"), *tube(.88, -3.5, -3.0, "gun2"), *tube(.5, -3.56, -3.4, "black"), *[q for z in (-2.5, -1.8) for q in tube(.85, z, z + .3, "steel")]])
part("reflex_sight", "ClearLine Reflex Sight", "rail_top", [
    b(.68, 0, .35, -1.0, 1.0, "gun2"), b(.6, .3, .55, -.9, .9, "gun"), *[b(.08, .5, 1.95, -.5, -.15, "gun", x=x) for x in (-.72, .72)], b(.8, 1.95, 2.15, -.55, -.1, "gun"), b(.64, .55, 1.95, -.34, -.28, "glass"),
    b(.012, 1.28, 1.32, -.27, -.25, "red"), b(.5, .5, .75, .3, .9, "gun2")], aim=(0, 1.3, -.25), mount="up", grip=(-1.0, 1.0), like="holo_sight")
part("hand_stop", "MagCore Hand Stop", "rail_under", [
    b(.58, -.4, .05, -.8, .8, "poly2"), b(.46, -1.2, -.3, -.6, .3, "poly", (20, -.3, 0)), b(.5, -1.45, -1.15, -.55, .1, "black", (20, -.3, 0))], mount="down", grip=(-.8, .8), like="foregrip")
part("lm92_magazine_long", "Longmen LM-92 30-Round Magazine", "lm92_mag", [
    b(.48, -2.1, 5.2, -1.15, 1.15, "gun2", (13, 0, 0)), *s(.48, .05, -1.6, 4.7, -.4, .1, "steel", tilt=(13, 0, 0)), b(.8, -2.7, -2.05, -1.9, 1.8, "poly2", (13, 0, 0)), b(.74, -.85, -.6, -1.75, 1.65, "poly", (13, 0, 0)), b(.24, 5.1, 5.4, -1.0, .7, "brass", (13, 0, 0))])
part("zk47_magazine_long", "Zarya ZK-47 45-Round Magazine", "zk47_mag", _curved((-10, -19, -28, -37, -46, -55)))

# ================================================================= night fighting: an invisible light shows as this pale color, only through night vision
IR = "#D8FFD8"
IR_FLOOD = "#E8FFE8"


def _infrared(name, title, like, color):
    """The same housing in black with an infrared emitter."""
    e = [dict(x, m="lens" if x["m"].startswith("beam_") or x["m"] == "lamp" else "black" if x["m"].startswith("mark_") else {"tan": "gun", "tan2": "gun2"}.get(x["m"], x["m"])) for x in PARTS[like]["boxes"]]
    PARTS[name] = dict(PARTS[like], title=title, boxes=e, beam=color, **({} if like == "pistol_laser" else {"like": PARTS[like].get("like", like)}))


_infrared("laser_ir", "Beacon Infrared Laser", "laser", IR)
_infrared("pistol_laser_ir", "Beacon Infrared Pistol Laser", "pistol_laser", IR)
_infrared("weapon_light_ir", "Beacon Infrared Light", "weapon_light", IR_FLOOD)
PARTS["thermal_scope"] = dict(PARTS["prism_scope"], title="Halcyon T4 Thermal Scope", like=PARTS["prism_scope"].get("like", "prism_scope"), boxes=[dict(x, m={"gun": "olive", "gun2": "olive2"}.get(x["m"], x["m"])) for x in PARTS["prism_scope"]["boxes"]])
part("thermal_clip", "Halcyon T1 Thermal Clip-On", "rail_top", [
    b(.68, 0, .4, -1.2, 1.2, "olive2"), b(.5, .3, .9, -1.0, 1.0, "gun2"), *tube(.9, -2.2, 1.4, "olive", 1.9), *tube(1.0, -2.5, -2.0, "olive2", 1.9), *tube(.7, -2.55, -2.45, "black", 1.9), *tube(.8, 1.3, 1.9, "gun2", 1.9), b(.35, 2.8, 3.15, -.6, .6, "gun2")],
    mount="up", grip=(-1.2, 1.2), like=PARTS["magnifier"].get("like", "magnifier"))

part("night_clip", "Halcyon N1 Night Clip-On", "rail_top", [
    b(.68, 0, .4, -1.2, 1.2, "gun2"), b(.5, .3, .9, -1.0, 1.0, "gun"), *tube(.95, -2.4, 1.2, "gun", 1.9), *tube(1.05, -2.7, -2.2, "gun2", 1.9), *tube(.72, -2.76, -2.64, "mark_green", 1.9), *tube(.7, 1.1, 1.8, "gun2", 1.9), b(.3, 2.8, 3.1, -.5, .5, "black")],
    mount="up", grip=(-1.2, 1.2), like=PARTS["magnifier"].get("like", "magnifier"))
part("flare_gun", "Halcyon Flare Gun", "item", [
    b(.9, 4.6, 6.6, -5.4, .6, "mark_red"), b(1.0, 4.5, 6.7, -5.6, -5.0, "gun2"), b(.55, 4.9, 6.2, -5.65, -5.6, "black"), b(.85, 3.6, 5.4, -.6, 2.4, "gun"),
    b(.7, .2, 4.0, .4, 2.3, "poly", (16, 4.0, 1.3)), b(.2, 2.6, 3.0, -1.4, .5, "gun2"), b(.2, 2.6, 4.2, -1.6, -1.2, "gun2"), b(.3, 5.4, 6.2, 2.3, 3.0, "steel")])
part("rangefinder", "Halcyon R800 Rangefinder", "item", [
    b(2.6, 0, 3.2, -2.0, 2.0, "olive"), b(2.7, 3.0, 3.4, -1.6, 1.6, "olive2"), *tube(1.0, -2.6, -2.0, "gun2", 1.6, -1.2), *tube(.7, -2.66, -2.6, "lens", 1.6, -1.2), *tube(.7, -2.3, -1.9, "black", 1.6, 1.3), *tube(.9, 1.9, 2.6, "gun2", 1.6, 1.3), b(.6, 3.4, 3.8, -.6, .4, "black")])

# ================================================================= other makers' guns on a platform that is already there: the same sockets and magazines
def recolored(boxes, colors):
    return [dict(x, m=colors.get(x["m"], x["m"])) for x in boxes]


def variant(name, title, like, gun, colors, extra=()):
    PARTS[name] = dict(PARTS[like], title=title, boxes=[*recolored(PARTS[like]["boxes"], colors), *extra], gun=gun, gun_title=title, like=PARTS[like].get("like", like))


variant("dh7_lower", "Daehan DH-7", "iw10_lower", "dh7", {"gun": "tan", "gun2": "tan2"}, [b(.98, -5.3, -4.9, -7.4, -1.2, "black"), *s(.9, .14, -1.1, -.7, -6.9, 4.4, "black")])
variant("lm9_receiver", "Longmen LM-9", "lm95_receiver", "lm9", {"poly": "olive", "poly2": "olive2"}, [b(.8, 1.9, 2.3, 14.4, 19.2, "olive2"), b(.66, -2.7, -1.6, -.3, 3.0, "gun2")])

def own(name, title, like, slot):
    """A magazine, chassis or barrel that goes only into one of these guns, so that another caliber never does."""
    PARTS[name] = dict(PARTS[like], title=title, fits=(slot,), slot=slot, layer=PARTS[like].get("layer", PARTS[like]["slot"]), like=PARTS[like].get("like", like))


def takes(name, old, new):
    PARTS[name]["sockets"] = {key: (at, new if kind == old else kind) for key, (at, kind) in PARTS[name]["sockets"].items()}


variant("sr338_action", "Nordvik SR-338", "ap30_action", "sr338", {"gun": "olive", "gun2": "olive2"})
own("sr338_chassis", "Nordvik SR-338 Chassis", "ap30_chassis", "sr338_chassis")
own("sr338_magazine", "Nordvik SR-338 Magazine", "ap30_magazine_short", "sr338_mag")
takes("sr338_action", "ap30_chassis", "sr338_chassis")
takes("sr338_chassis", "ap30_mag", "sr338_mag")
variant("ap50_action", "Apex AP-50", "ap30_action", "ap50", {"gun": "gun2", "steel": "gun"}, [b(.95, -1.0, 1.9, -5.4, 5.8, "gun2")])
own("ap50_chassis", "Apex AP-50 Chassis", "ap30_chassis", "ap50_chassis")
own("ap50_magazine", "Apex AP-50 5-Round Magazine", "ap30_magazine", "ap50_mag")
takes("ap50_action", "ap30_chassis", "ap50_chassis")
takes("ap50_chassis", "ap30_mag", "ap50_mag")
variant("vs9_receiver", "Zarya VS-9", "zk47_receiver", "vs9", {"wood": "poly", "wood2": "poly2"})
own("vs9_magazine", "Zarya VS-9 Magazine", "zk47_magazine", "vs9_mag")
takes("vs9_receiver", "zk47_mag", "vs9_mag")
takes("vs9_receiver", "zk47_barrel", "vs9_barrel")
part("vs9_barrel", "Zarya VS-9 Suppressor Barrel", "vs9_barrel", [*tube(.6, -1.2, 0, "steel"), *tube(.95, -12.0, -1.0, "gun"), *tube(1.02, -12.4, -11.8, "gun2"), *tube(1.02, -4.0, -3.4, "gun2"), *tube(.3, -12.6, -12.3, "black")],
     layer="zk47_barrel", length=12.4)
variant("iw7_lower", "Ironworks IW-7", "iw10_lower", "iw7", {"gun": "olive", "gun2": "gun2"}, [*s(.9, .14, -3.6, -3.0, -6.9, -2.0, "tan")])
variant("k46_receiver", "Karst K-46", "k9_receiver", "k46", {"poly": "olive", "poly2": "olive2"})
own("k46_magazine", "Karst K-46 40-Round Magazine", "m9c_magazine_long", "k46_mag")
takes("k46_receiver", "m9c_mag", "k46_mag")
variant("m45_frame", "Marek M45", "m9c_frame", "m45", {"poly": "tan", "poly2": "tan2"}, [])
own("m45_magazine", "Marek M45 Magazine", "m9c_magazine", "m45_mag")
takes("m45_frame", "m9c_mag", "m45_mag")
variant("hmg12_receiver", "Longmen HMG-12", "mg51_receiver", "hmg12", {"gun": "olive", "gun2": "olive2"}, [b(1.1, -2.2, 1.4, -7.6, 5.0, "olive2")])
own("hmg12_box", "Longmen HMG-12 Box", "mg51_box", "hmg12_box")
takes("hmg12_receiver", "mg51_box", "hmg12_box")

# ================================================================= bulk


def bulk(box, deep):
    a, c = list(box["a"]), list(box["b"])
    if "tube" in box:
        x, y = box["tube"]
        for i, mid, to in ((0, x, x * WIDE), (1, y, y)):
            a[i], c[i] = to + (a[i] - mid) * ROUND, to + (c[i] - mid) * ROUND
        rot = box["rot"] and ("z", box["rot"][1], (x * WIDE, y, 0))
    else:
        a[0], c[0] = a[0] * WIDE, c[0] * WIDE
        rot = box["rot"] and (box["rot"][0], box["rot"][1], (box["rot"][2][0] * WIDE, *box["rot"][2][1:]))
    if deep and not rot:
        a[1], c[1] = (y * DEEP if y < 0 else y for y in (a[1], c[1]))
    return dict(box, a=tuple(a), b=tuple(c), rot=rot)


for _name in PARTS:
    _deep = "_handguard" in _name
    PARTS[_name]["boxes"] = [bulk(_box, _deep) for _box in PARTS[_name]["boxes"]]
    if _deep:
        for _rail in PARTS[_name]["rails"].values():
            x, y, z = _rail["at"]
            _rail["at"] = (x * WIDE, y * DEEP if y < 0 else y, z)


# ================================================================= rails
def turned(p, roll):
    """A point turned around the barrel axis by a multiple of 90 degrees."""
    x, y, z = p
    return {0: (x, y, z), 90: (-y, x, z), 180: (-x, -y, z), 270: (y, -x, z)}[roll % 360]


def socket(parent, key, face=None):
    """Where a socket or a rail position (such as top@3) is, what it takes, and which way it faces. A rail section takes what its own direction allows."""
    p = PARTS[parent]
    if key in p["sockets"]:
        return (*p["sockets"][key], None)
    name, i = key.split("@")
    r = p["rails"][name]
    assert 0 <= int(i) < r["count"], f"{parent} has no {key}"
    kind = r["kind"]
    return (r["at"][0], r["at"][1], r["at"][2] + int(i) * r["pitch"]), kind, r["face"]


def places(parent):
    """Every socket and rail position of a part."""
    return [*PARTS[parent]["sockets"], *(f"{k}@{i}" for k, r in PARTS[parent]["rails"].items() for i in range(r["count"]))]


ON_SECTION = {90: "rail_side", 180: "rail_under", 270: "rail_side"}


def fits(parent, key, child, roll=0):
    """Whether a part goes there. On a rail, all of its clamp must be on the rail. roll: how far the parent itself is turned."""
    _, kind, face = socket(parent, key)
    if kind == "rail":  # a rail section: it depends on the side it is bolted to
        kind = ON_SECTION.get(roll % 360)
    if kind not in PARTS[child]["fits"]:
        return False
    if face is None:
        return True
    name, i = key.split("@"); r = PARTS[parent]["rails"][name]
    z = int(i) * r["pitch"]; room = r["pitch"] / 2 + .35; lo, hi = PARTS[child]["grip"]
    return z + lo >= -room - 1e-6 and z + hi <= (r["count"] - 1) * r["pitch"] + room + 1e-6


def spin(parent, key, child):
    """How far a part is turned against its parent, so that its clamp faces the rail."""
    face = socket(parent, key)[2]
    return 0 if face is None else (FACE[face] - FACE[PARTS[child]["mount"]]) % 360


# ================================================================= builds
def tree(name, **mounted):
    return name, mounted


def assemble(t, pos=(0, 0, 0), kind=None, parent=None, at=None, roll=0):
    """Rows of (part, slot, world position, parent, socket, turn around the barrel axis), the root first."""
    name, kids = t
    kind = kind or PARTS[name]["slot"]
    out = [(name, kind, pos, parent, at, roll)]
    for k, sub in kids.items():
        assert fits(name, k, sub[0], roll), f"{sub[0]} does not fit {name}.{k}"
        point, want, _ = socket(name, k)
        out += assemble(sub, tuple(p + q for p, q in zip(pos, turned(point, roll))), want, name, k, (roll + spin(name, k, sub[0])) % 360)
    return out


def iw4(barrel="short", hg="slotted", stock="adjustable", muzzle="suppressor", optic="holo_sight", top="laser", under=None, left=None, right=None, mag="iw4_magazine"):
    if hg == "long":  # it would cover the muzzle of the shorter barrels
        barrel = "rifle"
    h = {}
    for side, name in (("bottom", under), ("left", left), ("right", right)):
        if name and hg == "quad":
            h[f"{side}@3"] = tree(name)
        elif name:
            h[f"mount_{side}@1"] = tree("rail_section_short", **{"rail@2": tree(name)})
    if optic and top:
        h["top@2"] = tree(top)
    if not optic:
        h["top@0"] = tree("front_sight")
    up = dict(barrel=tree(f"iw4_barrel_{barrel}", gas=tree("iw4_gas_block"), **(dict(muzzle=tree(muzzle)) if muzzle else {})), handguard=tree(f"iw4_handguard_{hg}", **h), handle=tree("iw4_handle"))
    up["top@4" if optic else "top@10"] = tree(optic or "rear_sight")
    return tree("iw4_lower", upper=tree("iw4_upper", **up), mag=tree(mag), grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{stock}")))


def zk47(hg="wood", cover="zk47_cover", stock="wood", muzzle="zk47_brake", optic=None, under=None, mag="zk47_magazine"):
    return tree("zk47_receiver", barrel=tree("zk47_barrel", **(dict(muzzle=tree(muzzle)) if muzzle else {})), gas_tube=tree("zk47_gas_tube"), handguard=tree(f"zk47_handguard_{hg}", **({"bottom@2" if hg == "rail" else "under@0": tree(under)} if under else {})),
                cover=tree(cover, **({"top@5": tree(optic)} if optic and cover == "zk47_cover_rail" else {})), stock=tree(f"zk47_stock_{stock}"), grip=tree("zk47_grip"), mag=tree(mag))


def m9c(optic=None, muzzle=None, light=None, mag="m9c_magazine"):
    slide = dict(barrel=tree("m9c_barrel", **(dict(muzzle=tree(muzzle)) if muzzle else {})))
    if optic:
        slide["optic"] = tree(optic)
    return tree("m9c_frame", slide=tree("m9c_slide", **slide), mag=tree(mag), **({"under@1": tree(light)} if light else {}))


SAMPLES = {"iw4": iw4(), "iw4_long": iw4("long", "quad", "fixed", "iw4_brake", "scope", None, "foregrip"), "iw4_rails": iw4("long", "slotted", "adjustable", "iw4_brake", "micro_dot", None, "foregrip", "laser", "weapon_light"), "iw4_irons": iw4("long", optic=None, muzzle="iw4_brake"),
           "zk47": zk47(), "zk47_modern": zk47("rail", "zk47_cover_rail", "folding", "suppressor", "holo_sight", "weapon_light"), "m9c": m9c(), "m9c_full": m9c("micro_dot", "suppressor", "pistol_light")}
# for the newer guns: how to build one, and what there is to choose from for each argument. The first of each is the standard
CHOICES = {}
MUZZLES = ("iw4_brake", "zk47_brake", "suppressor", "flash_hider", "compensator", "suppressor_compact", "linear_comp")
OPTICS = ("holo_sight", "scope", "micro_dot", "tube_dot", "prism_scope", "long_scope", "magnifier", "reflex_sight", "thermal_scope", "thermal_clip", "night_clip")
UNDER = ("foregrip", "weapon_light", "bipod", "angled_grip", "stubby_grip", "hand_stop", "laser_ir", "weapon_light_ir")
IW4_STOCKS = ("adjustable", "fixed", "skeleton", "precision")


def g12(barrel="short", tube="standard", pump="poly", stock="poly", muzzle=None, optic=None, under=None, saddle=False, buttstock="adjustable"):
    p = tree(f"g12_pump_{pump}", **({"bottom@3": tree(under)} if under and pump == "rail" else {}))
    end = tree("g12_stock_adapter", grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}"))) if stock == "adapter" else tree(f"g12_stock_{stock}")
    return tree("g12_receiver", barrel=tree(f"g12_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), shell_tube=tree(f"g12_tube_{tube}", pump=p), stock=end,
                **(dict(top=tree("g12_top_rail", **{"top@4": tree(optic)})) if optic else {}), **(dict(side=tree("g12_shell_carrier")) if saddle else {}))


SAMPLES |= {"g12": g12(), "g12_field": g12("long", pump="wood", stock="wood"), "g12_tactical": g12("short", "extended", "rail", "adapter", "choke_breacher", "holo_sight", "foregrip", True)}
CHOICES["g12"] = g12, dict(barrel=("short", "long"), tube=("standard", "extended"), pump=("poly", "rail", "wood"), stock=("poly", "wood", "adapter"), muzzle=(None, "choke_breacher", "suppressor_shotgun"),
                           optic=(None, *OPTICS), under=(None, *UNDER), saddle=(False, True), buttstock=IW4_STOCKS)


def m9k(barrel="short", hg="poly", stock="folding", muzzle=None, optic="micro_dot", under=None, mag="m9k_magazine", buttstock="adjustable"):
    end = tree("m9k_stock_adapter", tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}"))) if stock == "adapter" else tree(f"m9k_stock_{stock}") if stock else None
    return tree("m9k_receiver", barrel=tree(f"m9k_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle and barrel != "silent" else {})), handguard=tree(f"m9k_handguard_{hg}", **({"bottom@2": tree(under)} if under and hg == "quad" else {})),
                handle=tree("iw4_handle"), mag=tree(mag), grip=tree("iw4_grip"), **(dict(stock=end) if end else {}), **({"top@4": tree(optic)} if optic else {}))


SAMPLES |= {"m9k": m9k(), "m9k_silent": m9k("silent", stock="pdw", optic="holo_sight"), "m9k_modern": m9k("long", "quad", "adapter", "iw4_brake", "holo_sight", "foregrip")}
CHOICES["m9k"] = m9k, dict(barrel=("short", "long", "silent"), hg=("poly", "quad", "slotted"), stock=("folding", "pdw", "adapter", None), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("m9k_magazine", "m9k_magazine_short"),
                           buttstock=IW4_STOCKS)


def ap30(barrel="long", chassis="tactical", stock="adjustable", muzzle=None, optic="scope", under=None, mag="ap30_magazine", buttstock="adjustable"):
    if chassis == "walnut":
        body = tree("ap30_chassis_walnut", mag=tree(mag), **({"under@0": tree(under)} if under else {}))
    else:
        end = tree("ap30_stock_adapter", tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}"))) if stock == "adapter" else tree("ap30_stock")
        body = tree("ap30_chassis", mag=tree(mag), grip=tree("iw4_grip"), stock=end, **({"bottom@3": tree(under)} if under else {}))
    return tree("ap30_action", barrel=tree(f"ap30_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), bolt=tree("ap30_bolt"), chassis=body, **({"top@4": tree(optic)} if optic else {}))


SAMPLES |= {"ap30": ap30(optic="long_scope", under="bipod"), "ap30_hunter": ap30("short", "walnut", mag="ap30_magazine_short"), "ap30_quiet": ap30("short", stock="adapter", muzzle="suppressor", under="foregrip", buttstock="fixed")}
CHOICES["ap30"] = ap30, dict(barrel=("long", "short"), chassis=("tactical", "walnut"), stock=("adjustable", "adapter"), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("ap30_magazine", "ap30_magazine_short"), buttstock=IW4_STOCKS)


def iw10(barrel="long", hg="slotted", stock="fixed", muzzle="iw4_brake", optic="scope", under=None, mag="iw10_magazine"):
    h = tree(f"iw10_handguard_{hg}", **({} if not under else {"bottom@4": tree(under)} if hg == "quad" else {"mount_bottom@2": tree("rail_section_short", **{"rail@2": tree(under)})}))
    up = dict(barrel=tree(f"iw10_barrel_{barrel}", gas=tree("iw4_gas_block"), **(dict(muzzle=tree(muzzle)) if muzzle else {})), handguard=h, handle=tree("iw4_handle"))
    return tree("iw10_lower", upper=tree("iw10_upper", **up, **({"top@5": tree(optic)} if optic else {})), mag=tree(mag), grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{stock}")))


SAMPLES |= {"iw10": iw10(), "iw10_short": iw10("short", "quad", "adjustable", "iw4_brake", "holo_sight", "foregrip"), "iw10_quiet": iw10("short", "slotted", "adjustable", "suppressor", "scope", "weapon_light", "iw10_magazine_short")}
CHOICES["iw10"] = iw10, dict(barrel=("long", "short"), hg=("slotted", "quad"), stock=IW4_STOCKS, muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("iw10_magazine", "iw10_magazine_short"))


def iw60(barrel="long", hg="poly", cover="iw60_cover", stock="fixed", muzzle="iw4_brake", optic=None, under=None, mag="iw60_box"):
    return tree("iw60_receiver", cover=tree(cover, **({"top@5": tree(optic)} if optic and cover == "iw60_cover_rail" else {})), barrel=tree(f"iw60_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})),
                handguard=tree(f"iw60_handguard_{hg}", **({"bottom@3": tree(under)} if under else {})), mag=tree(mag), grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{stock}")))


SAMPLES |= {"iw60": iw60(under="bipod"), "iw60_modern": iw60("short", "rail", "iw60_cover_rail", "adjustable", "iw4_brake", "holo_sight", "foregrip"), "iw60_heavy": iw60("long", "rail", "iw60_cover_rail", "fixed", "suppressor", "scope", None, "iw60_box_large")}
CHOICES["iw60"] = iw60, dict(barrel=("long", "short"), hg=("poly", "rail"), cover=("iw60_cover_rail", "iw60_cover"), stock=IW4_STOCKS, muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("iw60_box", "iw60_box_large"))


def r6(barrel="medium", cylinder="r6_cylinder", grip="wood", optic=None, light=None):
    return tree("r6_frame", barrel=tree(f"r6_barrel_{barrel}", **({"under@2": tree(light)} if light and barrel == "long" else {})), cylinder=tree(cylinder), grip=tree(f"r6_grip_{grip}"), **(dict(optic=tree(optic)) if optic else {}))


SAMPLES |= {"r6": r6(), "r6_snub": r6("short", "r6_cylinder", "rubber"), "r6_full": r6("long", "r6_cylinder_heavy", "rubber", "micro_dot", "pistol_light")}
CHOICES["r6"] = r6, dict(barrel=("medium", "short", "long"), cylinder=("r6_cylinder", "r6_cylinder_heavy"), grip=("wood", "rubber"), optic=(None, "micro_dot"), light=(None, "pistol_light"))


def lm95(barrel="standard", hg="poly", handle="carry", muzzle="flash_hider", optic=None, under=None, mag="lm95_magazine"):
    if optic:
        handle = "rail"
    return tree("lm95_receiver", barrel=tree(f"lm95_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), handguard=tree(f"lm95_handguard_{hg}", **({"bottom@3": tree(under)} if under and hg == "rail" else {})),
                handle=tree(f"lm95_{handle}_handle", **({"top@9": tree(optic)} if optic else {})), mag=tree(mag))


def dh2(barrel="standard", hg="poly", top="rear_sight", stock="folding", muzzle="flash_hider", optic=None, under=None, mag="iw4_magazine", buttstock="adjustable"):
    if optic:
        top = "top_rail"
    end = tree("dh2_stock_adapter", tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}"))) if stock == "adapter" else tree(f"dh2_stock_{stock}")
    return tree("dh2_receiver", top=tree(f"dh2_{top}", **({"top@7": tree(optic)} if optic else {})), barrel=tree(f"dh2_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})),
                handguard=tree(f"dh2_handguard_{hg}", **({"bottom@4": tree(under)} if under and hg == "rail" else {})), mag=tree(mag), grip=tree("iw4_grip"), stock=end)


def lm92(optic=None, muzzle=None, light=None, mag="lm92_magazine"):
    slide = dict(barrel=tree("lm92_barrel", **(dict(muzzle=tree(muzzle)) if muzzle else {})))
    if optic:
        slide["optic"] = tree(optic)
    return tree("lm92_frame", slide=tree("lm92_slide", **slide), mag=tree(mag), **({"under@1": tree(light)} if light else {}))


SAMPLES |= {"lm95": lm95(), "lm95_modern": lm95("short", "rail", muzzle="suppressor_compact", optic="holo_sight", under="angled_grip"), "lm95_support": lm95("long", "rail", optic="prism_scope", under="bipod", mag="lm95_drum"),
            "dh2": dh2(), "dh2_modern": dh2("short", "rail", stock="adapter", optic="holo_sight", under="foregrip"), "lm92": lm92(), "lm92_quiet": lm92("micro_dot", "suppressor_compact", "pistol_light")}
CHOICES["lm95"] = lm95, dict(barrel=("standard", "short", "long"), hg=("poly", "rail"), handle=("carry", "rail"), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("lm95_magazine", "lm95_drum"))
CHOICES["dh2"] = dh2, dict(barrel=("standard", "short"), hg=("poly", "rail"), top=("rear_sight", "top_rail"), stock=("folding", "adapter"), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER),
                           mag=("iw4_magazine", "iw4_magazine_short", "iw4_drum"), buttstock=IW4_STOCKS)
CHOICES["lm92"] = lm92, dict(optic=(None, "micro_dot"), muzzle=(None, *MUZZLES), light=(None, "pistol_light", "pistol_combo", "pistol_laser"), mag=("lm92_magazine",))


def sg8(barrel="short", hg="poly", muzzle=None, optic=None, under=None, mag="sg8_magazine", buttstock="adjustable"):
    return tree("sg8_receiver", barrel=tree(f"g12_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), handguard=tree(f"sg8_handguard_{hg}", **({"bottom@3": tree(under)} if under and hg == "rail" else {})),
                mag=tree(mag), grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}")), **({"top@4": tree(optic)} if optic else {}))


def k9(barrel="short", stock="folding", muzzle=None, optic=None, mag="m9c_magazine_long"):
    end = tree("m9k_stock_adapter", tube=tree("iw4_tube", stock=tree("iw4_stock_adjustable"))) if stock == "adapter" else tree(f"m9k_stock_{stock}") if stock else None
    return tree("k9_receiver", barrel=tree(f"k9_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), mag=tree(mag), **(dict(stock=end) if end else {}), **({"top@2": tree(optic)} if optic else {}))


def mg51(barrel="short", muzzle="flash_hider", optic=None, under=None, mag="mg51_box", buttstock="fixed"):
    return tree("mg51_receiver", barrel=tree(f"mg51_barrel_{barrel}", **(dict(muzzle=tree(muzzle)) if muzzle else {})), mag=tree(mag), grip=tree("iw4_grip"), tube=tree("iw4_tube", stock=tree(f"iw4_stock_{buttstock}")),
                **({"top@4": tree(optic)} if optic else {}), **({"bottom@1": tree(under)} if under else {}))


SAMPLES |= {"sg8": sg8(), "sg8_tactical": sg8("short", "rail", "choke_breacher", "reflex_sight", "hand_stop", "sg8_drum"), "k9": k9(), "k9_quiet": k9("long", "adapter", "suppressor_compact", "reflex_sight"),
            "mg51": mg51(), "mg51_support": mg51("long", "linear_comp", "prism_scope", "bipod", "mg51_box_large")}
CHOICES["sg8"] = sg8, dict(barrel=("short", "long"), hg=("poly", "rail"), muzzle=(None, "choke_breacher", "suppressor_shotgun"), optic=(None, *OPTICS), under=(None, *UNDER), mag=("sg8_magazine", "sg8_drum"), buttstock=IW4_STOCKS)
CHOICES["k9"] = k9, dict(barrel=("short", "long"), stock=("folding", "pdw", "adapter", None), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), mag=("m9c_magazine", "m9c_magazine_long"))
CHOICES["mg51"] = mg51, dict(barrel=("short", "long"), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("mg51_box", "mg51_box_large"), buttstock=IW4_STOCKS)


def dh7(**k):
    return "dh7_lower", iw10(**k)[1]


def lm9(barrel="long", optic="prism_scope", **k):
    return "lm9_receiver", lm95(barrel, optic=optic, **k)[1]


SAMPLES |= {"dh7": dh7(), "lm9": lm9()}
CHOICES["dh7"] = dh7, CHOICES["iw10"][1]
CHOICES["lm9"] = lm9, CHOICES["lm95"][1]
def as_gun(root, build, mag=None, chassis=None, barrel=None):
    """A build of the platform it is made on, with its own root and what only it takes."""
    def made(**k):
        kids = dict(build(**k)[1])
        if chassis:
            body = dict(kids["chassis"][1])
            body["mag"] = tree(mag)
            kids["chassis"] = chassis, body
        elif mag:
            kids["mag"] = tree(mag)
        if barrel:
            kids["barrel"] = tree(barrel)
            kids.pop("handguard", None), kids.pop("gas_tube", None)
        return root, kids
    return made


for _name, _made in (("sr338", as_gun("sr338_action", ap30, "sr338_magazine", "sr338_chassis")), ("ap50", as_gun("ap50_action", ap30, "ap50_magazine", "ap50_chassis")),
                     ("vs9", as_gun("vs9_receiver", zk47, "vs9_magazine", barrel="vs9_barrel")), ("iw7", as_gun("iw7_lower", iw10)), ("k46", as_gun("k46_receiver", k9, "k46_magazine")),
                     ("m45", as_gun("m45_frame", m9c, "m45_magazine")), ("hmg12", as_gun("hmg12_receiver", mg51, "hmg12_box"))):
    SAMPLES[_name] = _made()
    CHOICES[_name] = _made, {}
SAMPLES |= {"iw4_night": iw4("short", "quad", "adjustable", "suppressor", "holo_sight", "laser_ir", right="weapon_light_ir"), "iw4_white": iw4("short", "quad", "adjustable", "flash_hider", "holo_sight", "laser", right="weapon_light"),
            "iw4_thermal": iw4("short", "quad", "adjustable", "suppressor", "thermal_scope", "laser_ir"), "iw4_clip": iw4("short", "quad", "adjustable", "suppressor", "holo_sight", "thermal_clip"),
            "iw4_nightclip": iw4("short", "quad", "adjustable", "suppressor", "holo_sight", "night_clip")}
SAMPLES |= {"iw4_marksman": iw4("rifle", "long", "precision", "compensator", "long_scope", None, "bipod", mag="iw4_magazine_short"), "iw4_breacher": iw4("short", "quad", "skeleton", "suppressor_compact", "tube_dot", None, "angled_grip", mag="iw4_drum"),
            "zk47_drum": zk47("rail", "zk47_cover_rail", "folding", "flash_hider", "prism_scope", "stubby_grip", "zk47_drum"), "m9c_laser": m9c(None, None, "pistol_laser_green", "m9c_magazine_long"), "m9c_combo": m9c("micro_dot", "suppressor_compact", "pistol_combo")}
CHOICES |= {
    "iw4": (iw4, dict(barrel=("short", "long", "rifle"), hg=("slotted", "quad", "long"), stock=IW4_STOCKS, muzzle=(None, *MUZZLES), optic=(None, *OPTICS), top=(None, "laser"), under=(None, *UNDER), mag=("iw4_magazine", "iw4_magazine_short", "iw4_drum"))),
    "zk47": (zk47, dict(hg=("wood", "rail"), cover=("zk47_cover", "zk47_cover_rail"), stock=("wood", "folding"), muzzle=(None, *MUZZLES), optic=(None, *OPTICS), under=(None, *UNDER), mag=("zk47_magazine", "zk47_drum"))),
    "m9c": (m9c, dict(optic=(None, "micro_dot"), muzzle=(None, *MUZZLES), light=(None, "pistol_light", "pistol_combo", "pistol_laser"), mag=("m9c_magazine", "m9c_magazine_long")))}
