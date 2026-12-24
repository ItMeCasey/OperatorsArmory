"""Builds gun icons from one sprite per part, each placed at its socket, and checks every build.

  python scripts/guns/icons.py 64            # check all builds
  python scripts/guns/icons.py 128 out.png   # also draw a sample sheet
"""
from draw import *
import check as C
PX=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 64; N=2*PX; K={32:6,64:5,128:3}[PX]; DET=PX>32; VIEWS={"flat":view(0,0),"diagonal":view(0,0,45)}
# pixels per unit and where the root part sits, fixed per gun and angle: a swap never moves or rescales the rest
SET={}
ORDER=["iw4_barrel","zk_barrel","m9_barrel","iw4_mag","zk_mag","m9_mag","iw4_gas","iw4_tube","iw4_handle","muzzle","zk_gastube","root","iw4_grip","zk_grip","iw4_upper","m9_slide","zk_cover","iw4_stock","zk_stock","iw4_handguard","zk_handguard","under","pistol_rail","optic","pistol_optic","rear_sight","front_sight","front_top"]
CACHE={}
def sprite(name,vn,sc):
    """One part on its own: its origin sits on a pixel corner. A pixel is filled when at least 30% is covered, and thin parts are widened to one pixel."""
    key=(name,vn,round(sc,4))
    if key not in CACHE:
        n=N; k=K; im,_=render([(PARTS[name]["boxes"],(0,0,0))],VIEWS[vn],sc*k,(n*k,n*k),(0,0,0),False,DET); a=np.array(im).astype(float).reshape(n,k,n,k,4); cov=(a[...,3]>0).mean((1,3))
        col=(a[...,:3]*(a[...,3:]>0)).sum((1,3))/np.maximum((a[...,3]>0).sum((1,3)),1)[...,None]; on=cov>=.3
        thin=(cov>=.1)&~on   # keep a thin part's strongest pixel per column or row
        for y,x in zip(*np.where(thin)):
            nb=cov[max(0,y-1):y+2,max(0,x-1):x+2]
            if cov[y,x]>=np.sort([cov[max(0,y-1),x],cov[y,x],cov[min(n-1,y+1),x]])[-1] and nb.max()<.55: on[y,x]=True
        out=np.zeros((n,n,4),np.uint8); out[...,:3]=np.clip(col*1.3,0,255); out[...,3]=on*255; CACHE[key]=out
    return CACHE[key]
def setup(builds):
    for vn,V in VIEWS.items():
        for root in ("iw4_lower","zk_receiver","m9_frame"):
            lo=np.full(2,1e9); hi=-lo
            for t in builds:
                if t[0]!=root: continue
                for r in assemble(t):
                    for q in CORN[r[0]]:
                        p=(V@(q+np.array(r[2])))[:2]; lo=np.minimum(lo,p); hi=np.maximum(hi,p)
            sc=(PX-3)/max(hi-lo); SET[root,vn]=(sc,(lo+hi)/2)
CORN={}
def corners():
    for n,p in PARTS.items():
        CORN[n]=[c for bx in p["boxes"] for o,U,V,*_ in quads(bx) for c in (o,o+U,o+V,o+U+V)]
corners()
SNAP={}
def snap(parent,child,vn,sc,d):
    """Each part rounds to whole pixels on its own, so two that touch in 3D can land one pixel apart. Returns the smallest move that makes them touch."""
    key=(parent,child,vn,round(sc,4),d)
    if key not in SNAP:
        h=N//2; p=np.pad(sprite(parent,vn,sc)[...,3]>0,N); near=p.copy(); near[1:]|=p[:-1]; near[:-1]|=p[1:]; near[:,1:]|=p[:,:-1]; near[:,:-1]|=p[:,1:]
        c=np.argwhere(sprite(child,vn,sc)[...,3]>0)+[N+d[1],N+d[0]]
        moves=sorted(((x,y) for x in(-2,-1,0,1,2) for y in(-2,-1,0,1,2)),key=lambda m:(m[0]**2+m[1]**2,m))
        SNAP[key]=next((m for m in moves if near[c[:,0]+m[1],c[:,1]+m[0]].any()),None)
        assert SNAP[key] is not None,f"{child} does not reach {parent} in the {vn} icon"
    return SNAP[key]
def place(t,vn):
    """Pixel position of every part's origin. A nudge moves the part and what is mounted on it, never the rest of the gun."""
    sc,c=SET[t[0],vn]; V=VIEWS[vn]; out=[]
    def px(w): p=(V@np.array(w,float))[:2]-c; return int(np.floor(PX/2+p[0]*sc+.5)),int(np.floor(PX/2-p[1]*sc+.5))
    def go(tree,w,at,shift):
        out.append((tree[0],at))
        for s,sub in tree[1].items():
            q=tuple(a+b_ for a,b_ in zip(w,PARTS[tree[0]]["sockets"][s][0])); x,y=px(q); x+=shift[0]; y+=shift[1]
            m=snap(tree[0],sub[0],vn,sc,(x-at[0],y-at[1])); go(sub,q,(x+m[0],y+m[1]),(shift[0]+m[0],shift[1]+m[1]))
    go(t,(0,0,0),px((0,0,0)),(0,0)); return out
def icon(t,vn):
    sc,_=SET[t[0],vn]; big=np.zeros((PX+2*N,PX+2*N,4),np.uint8); m=np.zeros(big.shape[:2],bool); h=N//2
    for name,(x,y) in sorted(place(t,vn),key=lambda r:ORDER.index(PARTS[r[0]]["slot"])):
        s=sprite(name,vn,sc); k=s[...,3]>0; big[y+h:y+h+N,x+h:x+h+N][k]=s[k]; m[y+h:y+h+N,x+h:x+h+N]|=k
    o=np.zeros_like(big); q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]
    o[q]=(14,14,18,255); o[m]=big[m]; return Image.fromarray(o[N:N+PX,N:N+PX]),m,int(q.sum()-q[N:N+PX,N:N+PX].sum())
def pieces(m):
    """1 when the gun is one connected piece, 2 when something is loose."""
    m=np.pad(m,1); seen=np.zeros_like(m); seen[tuple(np.argwhere(m)[0])]=True
    while True:
        g=seen.copy(); g[1:]|=seen[:-1]; g[:-1]|=seen[1:]; h=g.copy(); h[:,1:]|=g[:,:-1]; h[:,:-1]|=g[:,1:]; h&=m
        if (h==seen).all(): return 1 if (h==m).all() else 2
        seen=h
SAMPLES=[iw4(),iw4("iw4_barrel_145","iw4_hg_quad","iw4_stock_fixed","brake","scope",None,"foregrip"),zk(),zk("zk_hg_rail","zk_cover_rail","zk_stock_fold","suppressor","holo","light"),m9(),m9("micro","suppressor","pistol_light")]
if __name__=="__main__":
    every=C.builds(); setup(every); bad=0
    for vn in VIEWS:
        loose=cut=0
        for t in every:
            _,m,c=icon(t,vn); cut+=c>0; loose+=pieces(m)>1
        print(f"{PX} px {vn}: {len(every)} icons, {loose} with a loose piece, {cut} cut off by the slot"); bad+=loose+cut
    if len(sys.argv)>2:
        o=Image.new("RGBA",(6*266,266),(139,139,139,255))
        for i,t in enumerate(SAMPLES): o.alpha_composite(icon(t,"diagonal")[0].resize((256,256),Image.NEAREST),(i*266+5,5))
        o.save(sys.argv[2])
    print("nudged pairs:",sorted({(k[0],k[1],k[2],v) for k,v in SNAP.items() if v!=(0,0)})); sys.exit(bad>0)
