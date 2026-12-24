"""Fails when parts would not slot together: a gap at a socket, unrelated parts running into each other, or a part over the model limit.

  python scripts/guns/check.py
"""
from draw import *
def dist(p,box,off):
    """Distance from a point to a box (tilt included)."""
    q=np.array(p,float)-np.array(off,float)
    if box["rot"]:
        t=math.radians(box["rot"][0]); M=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]); pv=np.array([0,box["rot"][1],box["rot"][2]]); q=M@(q-pv)+pv
    return float(np.linalg.norm(np.maximum(np.maximum(np.array(box["a"])-q,q-np.array(box["b"])),0)))
LOC={n:[aabb(x) for x in p["boxes"]] for n,p in PARTS.items()}; SEEN={}
def clash(a,c,d):
    key=(a,c,tuple(np.round(d,4)))
    if key not in SEEN: SEEN[key]=any((np.minimum(x[1],y[1]+d)-np.maximum(x[0],y[0]+d)).min()>.15 for x in LOC[a] for y in LOC[c])
    return SEEN[key]
def clipping(tree):
    rows=assemble(tree); hit=set()
    for r,q in itertools.combinations(rows,2):
        if q[3]==r[0] or r[3]==q[0] or PARTS[q[0]]["slot"] in PARTS[r[0]].get("encloses",()) or PARTS[r[0]]["slot"] in PARTS[q[0]].get("encloses",()): continue
        if clash(r[0],q[0],np.array(q[2],float)-np.array(r[2],float)): hit.add((r[0],q[0]))
    return hit
def bounds(tree):
    rows=assemble(tree); return np.min([b_[0]+np.array(r[2]) for r in rows for b_ in LOC[r[0]]],0),np.max([b_[1]+np.array(r[2]) for r in rows for b_ in LOC[r[0]]],0)

def sockets():
    """Every legal socket and part pair. Both sides must reach the socket point."""
    bad=[]; pairs=0
    for pn,p in PARTS.items():
        for s,(at,kind) in p["sockets"].items():
            dp=min(dist(at,x,(0,0,0)) for x in p["boxes"])
            for cn,c in PARTS.items():
                if c["slot"]!=kind: continue
                # a handguard is hollow: only its rear face counts
                pairs+=1; dc=min((max(0,x["a"][2],-x["b"][2]) if kind=="iw4_handguard" else dist((0,0,0),x,(0,0,0))) for x in c["boxes"])
                if dp>.35 or dc>.35: bad.append(f"{pn}.{s} -> {cn}: gap parent {dp:.2f}, part {dc:.2f}")
    return pairs,bad
def builds():
    out=[]
    for ba,hg,st,mu,op,to,un in itertools.product(("iw4_barrel_103","iw4_barrel_145"),("iw4_hg_slotted","iw4_hg_quad"),("iw4_stock_adj","iw4_stock_fixed"),("brake","suppressor"),(None,"holo","scope","micro_riser"),(None,"laser"),(None,"foregrip","light")): out.append(iw4(ba,hg,st,mu,op,to,un))
    for hg,co,st,mu,un in itertools.product(("zk_hg_wood","zk_hg_rail"),("zk_cover","zk_cover_rail"),("zk_stock_wood","zk_stock_fold"),("brake","suppressor"),(None,"foregrip","light")):
        for op in ((None,"holo","scope","micro_riser") if co=="zk_cover_rail" else (None,)): out.append(zk(hg,co,st,mu,op,un))
    for op,mu,li in itertools.product((None,"micro"),(None,"brake","suppressor"),(None,"pistol_light")): out.append(m9(op,mu,li))
    return out
if __name__=="__main__":
    pairs,bad=sockets(); every=builds()
    for n,p in PARTS.items():
        lo=np.min([q[0] for q in LOC[n]],0); hi=np.max([q[1] for q in LOC[n]],0)
        if (hi-lo).max()>48: bad.append(f"{n}: over the 48 unit limit for one model")
    hits={}
    for t in every:
        for h in clipping(t): hits[h]=hits.get(h,0)+1
    bad+=[f"{a} runs into {b_} in {k} builds" for (a,b_),k in hits.items()]
    print(f"{pairs} socket pairs, {len(every)} builds, {len(bad)} problems"); print("\n".join(bad)); sys.exit(bool(bad))
