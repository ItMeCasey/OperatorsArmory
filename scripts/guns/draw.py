"""Draws part models without the game: orthographic, depth tested, no smoothing. Used for icons and for looking at a gun."""
import math, itertools, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from parts import *
COL=dict(gun=(72,76,86),gun2=(54,57,66),dark=(46,48,56),black=(22,23,28),steel=(136,142,154),poly=(50,51,55),poly2=(63,64,69),wood=(150,82,38),wood2=(172,100,50),
         tan=(158,136,100),glass=(120,170,190),red=(255,70,50),lamp=(235,240,250))
FACES=[((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(1,0,0),(0,1,0)),((1,0,0),(0,0,1),(0,1,0)),((-1,0,0),(0,0,1),(0,1,0)),((0,1,0),(1,0,0),(0,0,1)),((0,-1,0),(1,0,0),(0,0,1))]
def quads(bx, off=(0,0,0)):
    a=np.array(bx["a"],float); c=np.array(bx["b"],float); s=c-a; off=np.array(off,float)
    M=np.eye(3); piv=np.zeros(3)
    if bx["rot"]:
        t=math.radians(-bx["rot"][0]); M=np.array([[1,0,0],[0,math.cos(t),-math.sin(t)],[0,math.sin(t),math.cos(t)]]); piv=np.array([0,bx["rot"][1],bx["rot"][2]])
    for n,u,v in FACES:
        n,u,v=map(lambda q:np.array(q,float),(n,u,v)); o=a+np.maximum(n,0)*s; U=u*s; V=v*s
        yield M@(o-piv)+piv+off, M@U, M@V, M@n, COL[bx["m"]], bx["m"]
def view(yaw,pitch,roll=0):
    """Screen axes for a camera on the gun's right side: muzzle to the right."""
    base=np.array([[0,0,-1],[0,1,0],[1,0,0]],float)
    y,p,r=map(math.radians,(yaw,pitch,roll))
    Y=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); P=np.array([[1,0,0],[0,math.cos(p),-math.sin(p)],[0,math.sin(p),math.cos(p)]])
    R=np.array([[math.cos(r),-math.sin(r),0],[math.sin(r),math.cos(r),0],[0,0,1]]); return R@P@Y@base
def render(items,V,scale,size,center,grain=True,bevel=True):
    """items: [(boxes, offset)]. center: the world point drawn at the image middle. Orthographic, z-buffered, no smoothing."""
    W,H=size; rgb=np.zeros((H,W,4),np.uint8); zb=np.full((H,W),-1e9); L=np.array([-.25,.75,.6]); L/=np.linalg.norm(L); c0=np.array(center,float)
    for boxes,off in items:
        for bx in boxes:
            for o,U,Vv,n,col,m in quads(bx,off):
                nn=V@n
                if nn[2]<=1e-6: continue
                p=V@(o-c0); u=V@U; v=V@Vv; px=np.array([W/2+p[0]*scale,H/2-p[1]*scale]); ux,uy=u[0]*scale,-u[1]*scale; vx,vy=v[0]*scale,-v[1]*scale
                det=ux*vy-uy*vx
                if abs(det)<1e-9: continue
                xs=[px[0],px[0]+ux,px[0]+vx,px[0]+ux+vx]; ys=[px[1],px[1]+uy,px[1]+vy,px[1]+uy+vy]
                x0,x1=max(0,int(min(xs))),min(W,int(max(xs))+2); y0,y1=max(0,int(min(ys))),min(H,int(max(ys))+2)
                if x0>=x1 or y0>=y1: continue
                X,Y=np.meshgrid(np.arange(x0,x1)+.5-px[0],np.arange(y0,y1)+.5-px[1]); a=(X*vy-Y*vx)/det; b_=(Y*ux-X*uy)/det
                z=p[2]+a*u[2]+b_*v[2]; k=(a>=0)&(a<1)&(b_>=0)&(b_<1)&(z>zb[y0:y1,x0:x1])
                if not k.any(): continue
                li=.62+.5*max(0,float(nn@L)); lu,lv=np.linalg.norm(U),np.linalg.norm(Vv); sh=np.full(a.shape,li)
                if m in("red","lamp"): sh[:]=1
                elif bevel:
                    tu,tv=a*lu,b_*lv; e=.13; sh=np.where((tu<e)|(tv<e),sh*.78,sh); sh=np.where((lv-tv<e)|(lu-tu<e),sh*1.2,sh)
                    if grain:
                        g=(np.sin(np.floor(tu*4)*12.9898+np.floor(tv*4)*78.233+lu*7)*43758.5453)%1; sh=sh*(.94+.12*g)
                c=np.clip(np.array(col)[None,None,:]*sh[...,None],0,255).astype(np.uint8)
                rgb[y0:y1,x0:x1,:3][k]=c[k]; rgb[y0:y1,x0:x1,3][k]=255; zb[y0:y1,x0:x1][k]=z[k]
    return Image.fromarray(rgb),zb
def world(tree): return [(PARTS[n]["boxes"],p) for n,_,p,_,_ in assemble(tree)]
def aabb(bx,off=(0,0,0)):
    pts=[]
    for o,U,V,n,_,_ in quads(bx,off): pts+= [o,o+U,o+V,o+U+V]
    pts=np.array(pts); return pts.min(0),pts.max(0)
def bounds(tree):
    r=[aabb(x,o) for bs,o in world(tree) for x in bs]; return np.min([q[0] for q in r],0),np.max([q[1] for q in r],0)
def outline(im,col=(12,12,16,255)):
    a=im.getchannel("A"); big=a.filter(ImageFilter.MaxFilter(3)); out=Image.new("RGBA",im.size); out.paste(Image.new("RGBA",im.size,col),(0,0),big); out.alpha_composite(im); return out
