"""Prototype gun parts. 1 unit = 15 mm. -Z is the muzzle, +Y up, +X the gun's right side. A part's origin is its mounting seam."""
import math
PARTS = {}

def b(hw, y0, y1, z0, z1, m, rot=None, x=0.0):
    """A box centered on x: half width, bottom, top, front z, rear z, material, optional (degrees, y, z) tilt about X."""
    return dict(a=(x-hw, y0, z0), b=(x+hw, y1, z1), m=m, rot=rot)

def tube(r, z0, z1, m, y=0.0):
    c = r*0.42
    return [b(r, y-r+c, y+r-c, z0, z1, m), b(r-c, y-r, y+r, z0+.01, z1-.01, m)]

def rail(z0, z1, y, m="gun2", hw=.7):
    out = [b(hw-.15, y-.35, y-.12, z0, z1, m)]; z = z0
    while z < z1-.3:
        out.append(b(hw, y-.15, y+.12, z, z+.38, m)); z += .68
    return out

def part(name, slot, boxes, sockets=None, fits=(), **k):
    PARTS[name] = dict(slot=slot, boxes=boxes, sockets=sockets or {}, fits=fits, **k)

mm = lambda v: v/15.0
# ---------------------------------------------------------------- IW-4
part("iw4_lower", "root", [
    b(.72,-3.0,-1.2,-5.4,6.2,"gun"), b(.95,-4.5,-1.2,-5.5,-1.2,"gun"), b(1.02,-4.6,-4.25,-5.6,-1.1,"gun2"),
    b(.3,-4.35,-4.1,-1.2,2.6,"gun2"), b(.3,-4.1,-3.0,2.3,2.7,"gun"), b(.18,-3.9,-2.9,.7,1.05,"steel"),
    b(.8,-3.9,-2.6,2.4,4.6,"gun"), b(.85,-3,.62,5.7,7.0,"gun"), b(.8,-2.1,-1.7,-.6,.1,"steel"), b(.8,-2.3,-1.9,2.6,3.4,"steel")],
    dict(upper=((0,-1.2,0),"iw4_upper"), mag=((0,-4.4,-3.3),"iw4_mag"), grip=((0,-3.7,3.6),"iw4_grip"), tube=((0,0,7),"iw4_tube")))
part("iw4_upper", "iw4_upper", [
    b(.85,0,2.55,-6,6.9,"gun"), b(1.0,.7,1.9,-6,-4.9,"gun2"), b(.9,.75,1.75,-3.6,-.2,"dark"), b(.95,.95,1.35,-2.4,-1.2,"steel"),
    b(1.05,1.0,1.8,.4,1.3,"gun2"), b(.95,.8,1.7,2.2,3.6,"gun2")] + rail(-6,6.6,3.0),
    dict(barrel=((0,1.2,-6),"iw4_barrel"), handguard=((0,1.2,-6),"iw4_handguard"), handle=((0,2.2,6.9),"iw4_handle"),
         optic=((0,3.0,-.6),"optic"), rear_sight=((0,3.0,4.9),"rear_sight")))
part("iw4_handle", "iw4_handle", [b(.35,-.25,.3,-3,.2,"gun2"), b(1.35,-.25,.35,.05,.7,"gun2")])
def iw_barrel(name, inch, gas):
    L = mm(inch*25.4)
    part(name, "iw4_barrel", tube(.75,-1.4,0,"steel")+tube(.52,-L*.55,-1.4,"gun")+tube(.43,-L+.9,-L*.55,"gun")+tube(.33,-L,-L+.9,"steel"),
         dict(muzzle=((0,0,-L+.9),"muzzle"), gas=((0,0,-gas),"iw4_gas")), length=L)
iw_barrel("iw4_barrel_103", 10.3, 11.6); iw_barrel("iw4_barrel_145", 14.5, 12.0)
part("iw4_gas", "iw4_gas", [b(.55,-.55,.85,-.6,.6,"gun2"), b(.14,.6,.82,.6,11.4,"steel")])
def handguard(name, L, quad):
    e=[]; r=1.15
    for sx in (-1,1):
        e.append(b(.14,-r+.35,r-.35,-L,0,"dark" if not quad else "gun",x=sx*(r-.14)))
        z=-L+.5
        while z<-1.6 and not quad:
            e.append(b(.1,.32,.62,z,z+1.5,"black",x=sx*(r-.07))); e.append(b(.1,-.62,-.32,z,z+1.5,"black",x=sx*(r-.07))); z+=2.1
    e += [b(r-.32,-r,-r+.28,-L,0,"gun"), b(r-.32,r-.28,r,-L,0,"gun"), b(.1,-r+.3,r-.3,-.8,-.05,"gun2",x=r-.04), b(.1,-r+.3,r-.3,-.8,-.05,"gun2",x=.04-r)]
    e += rail(-L,-.1,1.8)
    if quad:
        z=-L
        while z<-1:
            for sx in (-1,1): e.append(b(.16,-.5,.5,z,z+.4,"gun2",x=sx*(r+.08)))
            e.append(b(.6,-r-.3,-r,z,z+.4,"gun2")); z+=.72
    part(name,"iw4_handguard",e,dict(top=((0,1.8,-L+2.2),"front_top"),front_sight=((0,1.8,-L+.7),"front_sight"),under=((0,-r-(.15 if quad else 0),-L+3.2),"under")),length=L)
handguard("iw4_hg_slotted", mm(228), False); handguard("iw4_hg_quad", mm(178), True)
part("iw4_tube", "iw4_tube", tube(.62,0,8.2,"gun2")+[b(.85,-.85,.85,0,.55,"gun")], dict(stock=((0,0,2.6),"iw4_stock")))
part("iw4_stock_adj", "iw4_stock", [b(.72,-.8,.85,0,9.4,"poly"), b(.8,.2,.85,1.5,9.4,"poly2"), b(.75,-6.2,.95,8.6,9.6,"poly2"),
    b(.55,-2.0,-.8,0.4,2.6,"poly"), b(.5,-3.2,-1.9,2.0,3.0,"poly"), b(.5,-3.05,-2.3,2.6,8.8,"poly",(29,-2.6,2.8)), b(.62,-5.9,-5.3,6.9,8.7,"poly")])
part("iw4_stock_fixed", "iw4_stock", [b(.78,-.9,.95,-1.2,11.4,"poly"), b(.74,-2.4,-.8,3.2,11.4,"poly"), b(.74,-3.8,-2.3,6.2,11.4,"poly"),
    b(.74,-5.0,-3.7,9.0,11.4,"poly"), b(.8,-5.1,1.0,11.3,11.8,"black")])
part("iw4_grip", "iw4_grip", [b(.72,-6.0,.5,-1.0,1.35,"poly",(24,0,0)), b(.78,-4.6,-.9,-.7,1.05,"poly2",(24,0,0)), b(.55,-.5,.9,1.0,2.0,"poly")])
part("iw4_mag30", "iw4_mag", [b(.62,-2.6,1.6,-1.75,1.75,"poly"), b(.6,-5.2,-2.4,-1.75,1.75,"poly",(-8,-2.4,1.75)), b(.6,-8.2,-5.0,-2.15,1.35,"poly",(-14,-5,1.35)),
    b(.7,-8.8,-8.1,-2.35,1.5,"poly2",(-14,-5,1.35))]+[b(.68,y,y+.3,-1.6,1.6,"poly2",(-8,-2.4,1.75)) for y in (-3.0,-3.9,-4.8)])
# ---------------------------------------------------------------- ZK-47
part("zk_receiver","root",[b(.95,-2.4,.6,-7.5,9.5,"gun"),b(1.0,-2.3,-1.9,-7,9,"gun2"),b(1.0,.2,.6,-7.4,9.4,"gun2"),b(1.05,-.4,.1,-1.5,4.2,"steel"),
    b(1.5,-.1,.25,-1.6,-1.0,"steel",x=.7),b(.3,-4.1,-3.8,.2,3.8,"gun2"),b(.3,-3.9,-2.3,.0,.35,"gun2"),b(.18,-3.6,-2.2,2.0,2.35,"steel"),b(1.05,.6,1.9,-7.5,-6.2,"gun2"),
    b(.75,-2.6,-2.2,-6.4,-.6,"dark")],
    dict(barrel=((0,0.2,-7.5),"zk_barrel"),gastube=((0,1.7,-7.5),"zk_gastube"),handguard=((0,0,-7.5),"zk_handguard"),cover=((0,.6,-6.2),"zk_cover"),
         stock=((0,-.8,9.5),"zk_stock"),grip=((0,-2.4,5.6),"zk_grip"),mag=((0,-2.4,-3.6),"zk_mag")))
Lz=mm(415)
part("zk_barrel","zk_barrel",tube(.6,-3,0,"gun")+tube(.42,-Lz+.9,-3,"gun")+tube(.33,-Lz,-Lz+.9,"steel")+[b(.5,-.5,1.95,-15.6,-14.0,"gun2"),
    b(.45,-.45,1.0,-Lz+2.0,-Lz+3.3,"gun2"),b(.16,1.0,2.6,-Lz+2.3,-Lz+2.9,"gun2"),b(.55,2.3,2.6,-Lz+2.2,-Lz+3.0,"gun2")],dict(muzzle=((0,0,-Lz+.9),"muzzle")),length=Lz)
part("zk_gastube","zk_gastube",tube(.5,-14.1,0,"gun2")+[b(.85,-.55,.7,-9.4,-1.2,"wood"),b(.7,.6,.85,-9.0,-1.6,"wood2")])
part("zk_hg_wood","zk_handguard",[b(1.15,-1.6,-.5,-10,0,"wood"),b(1.2,-1.4,.75,-9.8,-.2,"wood"),b(1.27,-.6,.1,-8.6,-1.6,"wood2"),b(1.1,-1.5,.8,-10.5,-9.9,"gun2")],
    dict(under=((0,-1.6,-7.4),"under")),length=10.5,encloses=("zk_barrel",))
part("zk_hg_rail","zk_handguard",[b(1.15,-1.6,-1.2,-11,0,"gun"),b(1.18,-1.3,.8,-11,0,"dark"),b(1.24,-.5,.1,-10.4,-6,"black"),b(1.24,-.5,.1,-5.2,-.8,"black")]+
    [b(.6,-1.9,-1.6,-10.8+i*.72,-10.4+i*.72,"gun2") for i in range(14)],dict(under=((0,-1.75,-7.4),"under"),side=((1.24,-.2,-9.4),"side")),length=11,encloses=("zk_barrel",))
part("zk_cover","zk_cover",[b(.9,0,1.0,0,15.6,"gun"),b(.7,.9,1.35,.2,15.2,"gun"),b(.95,.3,.5,1,15,"gun2"),b(.72,1.3,1.45,3,3.4,"gun2"),b(.72,1.3,1.45,9,9.4,"gun2")])
part("zk_cover_rail","zk_cover",[b(.9,0,1.0,0,15.6,"gun"),b(.7,.9,1.4,.2,15.2,"gun")]+rail(.3,15,1.72),dict(optic=((0,1.72,6.0),"optic")))
part("zk_stock_wood","zk_stock",[b(.7,-1.1,.9,0,3.2,"wood"),b(.78,-1.9,.9,3,7,"wood"),b(.82,-2.9,.8,6.8,11,"wood"),b(.85,-4.0,.7,10.8,15.4,"wood"),
    b(.86,-1.2,-.6,4,14,"wood2"),b(.9,-4.1,.8,15.3,15.8,"gun2")])
part("zk_stock_fold","zk_stock",[b(.8,-1.2,1.0,0,1.6,"gun2"),b(.3,.3,.9,1.5,14,"gun"),b(.3,-.5,.1,1.5,14.4,"gun",(-17,-.2,1.5)),b(.45,-4.8,1.1,13.6,14.4,"gun2")])
part("zk_grip","zk_grip",[b(.72,-5.6,.3,-1.0,1.3,"wood",(22,0,0)),b(.78,-4.6,-1.0,-.6,.9,"wood2",(22,0,0))])
part("zk_mag","zk_mag",[b(.72,-2.4,1.2,-2.4,2.2,"gun"),b(.7,-5.0,-2.2,-2.4,2.2,"gun",(-14,-2.2,2.2)),b(.7,-8.0,-4.8,-3.1,1.4,"gun",(-27,-4.8,1.4)),b(.7,-10.6,-7.4,-4.9,-.5,"gun",(-40,-7.4,-.5))]+
    [b(.8,-4.9,-2.3,z,z+.4,"gun2",(-14,-2.2,2.2)) for z in (-1.7,-.4,.9)]+[b(.8,-7.8,-4.9,z,z+.4,"gun2",(-27,-4.8,1.4)) for z in (-2.4,-1.1,.2)])
# ---------------------------------------------------------------- M9C
part("m9_frame","root",[b(.75,-1.5,-.35,-7.6,3.6,"poly"),b(.8,-1.0,-.3,-7.4,-2.2,"poly2"),b(.75,-7.0,-1.0,.2,3.6,"poly",(17,-1,1.9)),b(.82,-6.2,-2.0,.7,3.0,"poly2",(17,-1,1.9)),
    b(.35,-3.9,-3.55,-3.4,.2,"poly"),b(.35,-3.7,-1.2,-3.6,-3.2,"poly"),b(.2,-3.1,-1.4,-1.5,-1.15,"steel"),b(.55,-1.75,-1.5,-6.8,-4.4,"poly2")],
    dict(slide=((0,-.35,0),"m9_slide"),mag=((0,-6.4,3.45),"m9_mag"),under=((0,-1.75,-5.6),"pistol_rail")))
part("m9_slide","m9_slide",[b(.82,0,1.75,-7.9,3.7,"gun"),b(.62,1.7,1.9,-7.7,3.5,"gun2"),b(.86,1.0,1.7,-2.6,-.4,"steel")]+[b(.87,.3,1.5,z,z+.22,"gun2") for z in (1.4,1.9,2.4,2.9)]+
    [b(.2,1.9,2.25,-7.5,-7.1,"black")],dict(optic=((0,1.9,2.3),"pistol_optic"),barrel=((0,.8,-1.6),"m9_barrel")),encloses=("m9_barrel",))
part("m9_barrel","m9_barrel",tube(.42,-7.4,0,"steel")+[b(.5,-.42,.6,-1,.9,"steel")],dict(muzzle=((0,0,-6.5),"muzzle")),length=7.4)
part("m9_mag","m9_mag",[b(.55,-.1,4.8,-1.0,.95,"gun2",(17,0,0)),b(.85,-.7,-.05,-1.7,1.6,"poly2",(17,0,0))])
# ---------------------------------------------------------------- shared
part("brake","muzzle",tube(.62,-2.6,0,"gun2")+[b(.66,-.25,.25,-2.1,-1.5,"black"),b(.66,-.25,.25,-1.1,-.5,"black")])
part("suppressor","muzzle",tube(1.05,-11.5,-.9,"dark")+tube(1.12,-1.4,0,"gun2")+tube(.35,-11.55,-11.4,"black"))
part("holo","optic",[b(.9,0,.55,-2.0,2.0,"gun2"),b(.95,.5,1.5,-2.0,.6,"gun"),b(.95,1.4,1.7,-1.0,2.0,"gun"),b(.13,.5,3.5,-.4,1.9,"gun",x=.88),b(.13,.5,3.5,-.4,1.9,"gun",x=-.88),
    b(.95,3.3,3.65,-.5,2.0,"gun2"),b(.75,1.6,3.3,.5,.6,"glass"),b(.08,2.4,2.55,.45,.5,"red")])
part("scope","optic",[b(.55,0,1.4,-2.2,-1.4,"gun2"),b(.55,0,1.4,1.6,2.4,"gun2"),b(.6,0,.35,-2.4,2.6,"gun2")]+tube(.62,-4.6,4.6,"gun",2.1)+tube(.9,-7.2,-4.4,"gun",2.1)+tube(.95,3.6,6.8,"gun",2.1)+
    [b(.4,2.6,3.3,-.6,.6,"gun2"),b(.35,1.7,2.5,-.5,.5,"gun2",x=.85),b(.6,1.5,2.7,-7.25,-7.15,"glass")])
part("micro","pistol_optic",[b(.72,0,.35,-1.6,1.2,"gun2"),b(.72,.3,.7,-1.6,-.2,"gun"),b(.1,.3,1.8,-.4,.4,"gun",x=.66),b(.1,.3,1.8,-.4,.4,"gun",x=-.66),b(.72,1.7,1.95,-.4,.4,"gun"),b(.55,.6,1.7,-.05,.02,"glass")])
part("micro_riser","optic",[b(.7,0,1.2,-1.0,1.0,"gun2"),b(.78,1.1,3.0,-1.2,1.2,"gun"),b(.6,1.4,2.8,-1.25,-1.2,"glass"),b(.35,1.6,2.4,-.4,.4,"gun2",x=.85)])
part("iron_rear","rear_sight",[b(.6,0,.5,-.8,.8,"gun2"),b(.35,.5,1.6,-.1,.3,"gun")])
part("iron_front","front_sight",[b(.6,0,.5,-.6,.7,"gun2"),b(.3,.5,1.6,-.1,.3,"gun")])
part("laser","front_top",[b(.95,0,.35,-1.6,1.6,"gun2"),b(1.0,.3,1.4,-1.7,1.7,"tan"),b(.28,.5,1.1,-1.85,-1.7,"red",x=.5),b(.28,.5,1.1,-1.85,-1.7,"black",x=-.5)])
part("foregrip","under",[b(.65,-.5,0,-1.1,1.1,"poly2"),b(.6,-5.0,-.4,-.7,.7,"poly"),b(.66,-4.6,-4.2,-.76,.76,"poly2"),b(.66,-3.6,-3.2,-.76,.76,"poly2"),b(.66,-2.6,-2.2,-.76,.76,"poly2")])
part("light","under",[b(.5,-.6,0,-.8,.8,"gun2")]+tube(.6,-2.4,2.4,"gun",-1.2)+tube(.8,-3.6,-2.2,"gun2",-1.2)+[b(.5,-1.7,-.7,-3.65,-3.55,"lamp")])
part("pistol_light","pistol_rail",[b(.55,-.35,0,-1.4,1.4,"gun2"),b(.75,-2.0,-.3,-1.6,1.3,"gun")]+tube(.8,-2.5,-1.5,"gun2",-1.15)+[b(.5,-1.6,-.7,-2.55,-2.45,"lamp")])

def assemble(tree, pos=(0,0,0), slot="root"):
    """tree = (part, {socket: tree}). Yields (part name, slot, world position, parent, socket name)."""
    name, kids = tree
    out=[(name, slot, pos, None, None)]
    for s, sub in kids.items():
        at, kind = PARTS[name]["sockets"][s]
        assert PARTS[sub[0]]["slot"]==kind, f"{sub[0]} does not fit {name}.{s}"
        rows=assemble(sub, tuple(p+q for p,q in zip(pos,at)), kind)
        rows[0]=(rows[0][0],rows[0][1],rows[0][2],name,s); out+=rows
    return out
def iw4(barrel="iw4_barrel_103",hg="iw4_hg_slotted",stock="iw4_stock_adj",muzzle="suppressor",optic="holo",top="laser",under=None):
    h={}
    if top: h["top"]=(top,{})
    if under: h["under"]=(under,{})
    if not optic: h.pop("top",None); h["front_sight"]=("iron_front",{})
    u={"barrel":(barrel,{"gas":("iw4_gas",{}),**({"muzzle":(muzzle,{})} if muzzle else {})}),"handguard":(hg,h),"handle":("iw4_handle",{})}
    u["optic" if optic else "rear_sight"]=(optic or "iron_rear",{})
    return ("iw4_lower",{"upper":("iw4_upper",u),"mag":("iw4_mag30",{}),"grip":("iw4_grip",{}),"tube":("iw4_tube",{"stock":(stock,{})})})
def zk(hg="zk_hg_wood",cover="zk_cover",stock="zk_stock_wood",muzzle="brake",optic=None,under=None):
    return ("zk_receiver",{"barrel":("zk_barrel",{"muzzle":(muzzle,{})} if muzzle else {}),"gastube":("zk_gastube",{}),"handguard":(hg,{"under":(under,{})} if under else {}),
        "cover":(cover,{"optic":(optic,{})} if optic else {}),"stock":(stock,{}),"grip":("zk_grip",{}),"mag":("zk_mag",{})})
def m9(optic=None,muzzle=None,light=None):
    sl={"barrel":("m9_barrel",{"muzzle":(muzzle,{})} if muzzle else {})}
    if optic: sl["optic"]=(optic,{})
    k={"slide":("m9_slide",sl),"mag":("m9_mag",{})}
    if light: k["under"]=(light,{})
    return ("m9_frame",k)
