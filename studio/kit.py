"""Ash Parish : metre-space modelling kit. Coordinates east, north, elevation.
Surfaces keep world-scale UVs and are spatially batched, not background plates.
"""
from pathlib import Path
from math import *
from random import Random
import sys, time, os, struct, json, collections, array
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, box as rect, LineString
from shapely.geometry.polygon import orient
import mapbox_earcut as ear
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'world'/'geometry'
start=time.perf_counter()
def info(*a):print('%.1fs'%(time.perf_counter()-start),*a,flush=True)
rng=Random(170049); U=rng.uniform; R=rng.random; pick=rng.choice
X=(1.,0.,0.);Y=(0.,1.,0.);Z=(0.,0.,1.);O=(0.,0.,0.);W=(1.,1.,1.)
def add(a,b):return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,k):return (a[0]*k,a[1]*k,a[2]*k)
def mix(a,b,t):return add(a,mul(sub(b,a),t))
def mad(a,b,k):return (a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k)
def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def length(a):return sqrt(dot(a,a))
def unit(a):return mul(a,1/max(length(a),1.e-10))
def mid(a,b):return mul(add(a,b),.5)
def clamp(x,a=0,b=1):return min(b,max(x,a))
def xy(angle):return (cos(angle),sin(angle),0)
def axes(a=0,b=0,c=0):
 i=xy(a);j=(-i[1],i[0],0.);k=Z
 if b:i,k=add(mul(i,cos(b)),mul(k,sin(b))),sub(mul(k,cos(b)),mul(i,sin(b)))
 if c:j,k=add(mul(j,cos(c)),mul(k,sin(c))),sub(mul(k,cos(c)),mul(j,sin(c)))
 return i,j,k
class Frame:
 def __init__(self,pos=O,a=0,b=0,c=0,base=None):self.o=pos;self.i,self.j,self.k=base or axes(a,b,c)
 def p(self,x=0,y=0,z=0):
  i,j,k=self.i,self.j,self.k;o=self.o;return (o[0]+i[0]*x+j[0]*y+k[0]*z,o[1]+i[1]*x+j[1]*y+k[1]*z,o[2]+i[2]*x+j[2]*y+k[2]*z)
 def box(self,x,y,z,sx,sy,sz,m,t=W,col=False):box(self.p(x,y,z),(sx,sy,sz),m,t,col,base=(self.i,self.j,self.k))
 def rod(self,a,b,r,m,t=W,n=8,r2=None,col=False):tube(self.p(*a),self.p(*b),r,m,t,n,r2,col)
 def beam(self,a,b,w,h,m,t=W,col=False):beam(self.p(*a),self.p(*b),w,h,m,t,col,self.j)
 def plane(self,x,y,z,w,h,m,t=W):
  face([self.p(x-w/2,y,z-h/2),self.p(x+w/2,y,z-h/2),self.p(x+w/2,y,z+h/2),self.p(x-w/2,y,z+h/2)],m,t,uv=[(0,1),(1,1),(1,0),(0,0)])
scale={'brick':2.65,'brick2':1.32,'peel':1.66,'lime':2.9,'stone':2.4,'tile':2.25,'mud':1.85,'dust':2.1,'tin':2.45,'blue':2.8,'cement':2.4,'rock':1.65,'timber':2.2,'plank':2.6,'bark':1.65,'tarnish':1.5,'roof':2.3,'moss':1.68,'red':2.4,'crack':2.1,'black':2.1,'asphalt':3.2,'grass':2.5,'earth':2.0,'grit':2.5,'track':2.6,'iron':1.55,'rubber':1.6,'copper':2.55,'bone':1.74,'stucco':2.72,'flint':1.65,'oldpaint':1.9,'oak':2.,'chipped':2.46}
class Mesh:
 __slots__=('a','f','mat','layer','name')
 def __init__(self,layer,mat):self.layer=layer;self.mat=mat;self.a=array.array('f');self.f=array.array('i')
 def raw(self,verts,inds):
  offset=len(self.a)//12; self.a.frombytes(np.ascontiguousarray(verts,dtype='<f4').tobytes());self.f.frombytes(np.ascontiguousarray(inds,dtype='<i4').tobytes() if not offset else np.ascontiguousarray(inds+offset,dtype='<i4').tobytes())
meshes={}; coll=array.array('f'); layer='town';lights=[]; camspots=[]; landmarks=[]
def group(l):
 global layer;layer=l
def mesh(m,p):
 grid=18 if layer in ('herb','scatter','detail','thicket') else 36 if layer not in ('far','water','trees_far') else 90
 key=(layer,m,int((p[0]+8)//grid),int((p[1]+6)//grid))
 obj=meshes.get(key)
 if obj is None:obj=meshes[key]=Mesh(layer,m)
 return obj
quad=(0,1,2,0,2,3);tri=(0,1,2)
def collision(v,ind=quad):
 for i in ind:coll.extend(v[i])
def face(v,m,t=W,col=False,uv=None,n=None,ind=None):
 if not m:
  if col:collision(v,ind if ind is not None else quad)
  return
 if ind is None:ind=quad if len(v)==4 else tri
 if n is None:n=unit(cross(sub(v[1],v[0]),sub(v[2],v[0])))
 if dot(n,n)<.1:return
 if col:collision(v,ind)
 if uv is None:
  s=1/scale.get(m,2.)
  if abs(n[2])>.74:uv=[(p[0]*s,-p[1]*s) for p in v]
  elif abs(n[1])>.999:uv=[(p[0]*s,-p[2]*s) for p in v]
  elif abs(n[0])>.999:uv=[(p[1]*s,-p[2]*s) for p in v]
  else:
   i=unit(cross(Z,n));j=cross(n,i);uv=[(dot(p,i)*s,-dot(p,j)*s) for p in v]
 obj=mesh(m,v[0]);f=obj.f;a=obj.a;base=len(a)//12
 if isinstance(t,(float,int)):t=(t,t,t)
 for p,(u,w) in zip(v,uv):a.extend((*p,*n,u,w,*t,1.))
 if ind is quad:f.extend((base,base+1,base+2,base,base+2,base+3))
 elif ind is tri:f.extend((base,base+1,base+2))
 else:f.extend(base+i for i in ind)
boxfs=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def box(p,size,m,t=W,col=False,a=0,b=0,c=0,base=None):
 i,j,k=base or axes(a,b,c);i=mul(i,size[0]*.5);j=mul(j,size[1]*.5);k=mul(k,size[2]*.5)
 q=[sub(sub(p,i),j),sub(add(p,i),j),add(add(p,i),j),add(sub(p,i),j)];v=[sub(r,k) for r in q]+[add(r,k) for r in q]
 for ix in boxfs:face([v[o] for o in ix],m,t,col)
def beam(a,b,w,h,m,t=W,col=False,up=Z):
 d=sub(b,a);i=unit(d);j=unit(cross(up if abs(dot(i,up))<.998 else (X if abs(i[0])<.9 else Y),i));k=cross(i,j)
 box(mid(a,b),(length(d),w,h),m,t,col,base=(i,j,k))
def tube(a,b,r,m,t=W,n=8,r2=None,col=False,cap=True):
 if r2 is None:r2=r
 d=sub(b,a);i=unit(d);j=unit(cross(Z if abs(i[2])<.94 else X,i));k=cross(i,j);u=length(d);s=scale.get(m,1.9)
 ring=[add(mul(j,cos(l*tau/n)),mul(k,sin(l*tau/n))) for l in range(n)];v=[mad(a,q,r) for q in ring];w=[mad(b,q,r2) for q in ring]
 for o in range(n):
  l=(o+1)%n;lo=o*tau*r/s;hi=(o+1)*tau*r/s
  face([v[o],v[l],w[l],w[o]],m,t,col,[(lo,0),(hi,0),(hi,-u/s),(lo,-u/s)])
 if cap:
  indices=tuple(i for o in range(1,n-1) for i in (0,o,o+1));face(v[::-1],m,t,col,ind=indices);face(w,m,t,col,ind=indices)
def wire(a,b,sag,r=.013,m='iron',t=.65,n=17):
 prev=a
 for i in range(1,n+1):
  p=i/n;c=mad(mix(a,b,p),Z,-sag*4*p*(1-p));tube(prev,c,r,m,t,4,cap=False);prev=c

def arch(x,z,w,h,curve=None,steps=24):
 r=w*.5;e=curve if curve is not None else r
 return Polygon([(x-r,z),(x+r,z)]+[(x+r*cos(a*pi/steps),z+h-e+e*sin(a*pi/steps)) for a in range(steps+1)])
def shapes(poly):
 if poly.is_empty:return
 if poly.geom_type=='Polygon':
  if poly.area>1e-5:yield orient(poly,sign=1)
 elif hasattr(poly,'geoms'):
  for subp in poly.geoms:yield from shapes(subp)
def extrude(F,poly,depth,m,t=W,col=True,offset=0,edge=None,back=None):
 # u,v in the local vertical plane, positive depth toward local +y.
 for q in shapes(sh.make_valid(poly.simplify(.0002))):
  pts=[]; curves=[];ends=[]
  for ring in [q.exterior,*q.interiors]:
   vs=list(ring.coords)[:-1];pts+=vs;curves.append(vs);ends.append(len(pts))
  inds=ear.triangulate_float64(np.array(pts),np.array(ends,'u4')).astype(int).tolist()
  if not inds:continue
  front=offset-depth*.5;rear=offset+depth*.5
  for l,normal,mat,idx in [(front,mul(F.j,-1),m,inds),(rear,F.j,back or m,inds[::-1])]:
   s=scale.get(mat,2);face([F.p(x,l,z) for x,z in pts],mat,t,col,[(x/s,-z/s) for x,z in pts],normal,idx)
  for vs in curves:
   for (u,v),(x,z) in zip(vs,vs[1:]+vs[:1]):
    if hypot(x-u,z-v)<.00025:continue
    face([F.p(u,front,v),F.p(u,rear,v),F.p(x,rear,z),F.p(x,front,z)],edge or m,t,col)
def broken_top(w,h,rate=.42,ruin=.25,seed=None):
 n=max(3,int(w/rate));pts=[];phase=U(1,30);ctr=U(-.45,.45)*w
 for i in range(n+1):
  x=w*(i/n-.5);fall=max(0,1-(abs(x-ctr)/(.43*w))**1.5);z=h-(.5+.5*fall)*ruin*(.9+.38*sin(i*.46+phase)+.28*sin(i*.94)+U(-.38,.38))*(.25+fall)
  z=max(.1,round(z/.086)*.086)
  if pts:pts.append((x,pts[-1][1]))
  pts.append((x,z))
 return pts
def ragwall(F,w,h,d,m,t=W,ruin=1,low=-.65,cut=(),col=True,back=None,offset=0):
 pts=broken_top(w,h,ruin=ruin);poly=sh.make_valid(Polygon([(-w/2,low),(w/2,low)]+pts[::-1]));
 for c in cut:poly=sh.make_valid(poly).difference(c)
 extrude(F,poly,d,m,t,col,offset,'brick2' if m in ('stucco','peel','brick') else 'stone',back)
 return pts
def archband(F,x,y,z,w,h,th,depth,m='bone',t=W,curve=None,steps=20,blocks=False,gaps=None):
 r=w/2;e=r if curve is None else curve;spring=z+h-e
 if h>e+.001:
  for s in (-1,1):F.box(x+s*(r+th/2),y,(z+spring)/2,th,depth,h-e,m,t)
 for i in range(steps):
  if gaps and any(start <= i < end for start,end in gaps):continue
  a=pi*(i+(.017 if blocks else 0))/steps;b=pi*(i+1-(.017 if blocks else 0))/steps
  def pts(u):return [(x+(r+u)*cos(q),spring+(e+u)*sin(q)) for q in (a,b)]
  p=pts(0)+pts(th)[::-1];col=mul(t if isinstance(t,tuple) else (t,t,t),U(.75,1.)) if blocks else t
  f=[F.p(v,y-depth/2,k) for v,k in p];g=[F.p(v,y+depth/2,k) for v,k in p];face(f[::-1],m,col);face(g,m,col)
  for j in (0,1,2,3) if blocks else (0,2):
   k=(j+1)%4;face([f[j],f[k],g[k],g[j]],m,col)
def lathe(x,y,profile,m,t=W,n=32,missing=None,cap=False):
 for j,((z,r),(h,s)) in enumerate(zip(profile,profile[1:])):
  for o in range(n):
   if missing and missing(o,j):continue
   a=o*tau/n;b=(o+1)*tau/n;u0=a*r/2;u1=b*r/2
   face([(x+r*cos(a),y+r*sin(a),z),(x+r*cos(b),y+r*sin(b),z),(x+s*cos(b),y+s*sin(b),h),(x+s*cos(a),y+s*sin(a),h)],m,t,uv=None if abs(h-z)<.00001 else [(u0,-z/2),(u1,-z/2),(u1,-h/2),(u0,-h/2)])
def add_light(p,color,energy,radius,flame=False):lights.append([*p,*color,energy,radius,flame])
def shot(name,pos,look,fov=66):camspots.append([name,*pos,*look,fov])
def mark(name,pos,radius=12):landmarks.append({'name':name,'position':list(pos),'radius':radius})
def tangent_data(a,indices):
 v=a[:,:3]; uv=a[:,6:8]; ids=indices
 p0,p1,p2=(v[ids[:,k]] for k in range(3)); u0,u1,u2=(uv[ids[:,k]] for k in range(3))
 e1=p1-p0; e2=p2-p0; d1=u1-u0; d2=u2-u0
 den=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]; inv=np.where(np.abs(den)>1e-9,1./np.where(np.abs(den)>1e-9,den,1.),0.)
 t=(e1*d2[:,1,None]-e2*d1[:,1,None])*inv[:,None]; b=(e2*d1[:,0,None]-e1*d2[:,0,None])*inv[:,None]
 at=np.zeros_like(v); ab=np.zeros_like(v)
 np.add.at(at,ids.reshape(-1),np.repeat(t,3,axis=0)); np.add.at(ab,ids.reshape(-1),np.repeat(b,3,axis=0))
 n=a[:,3:6]; at-=n*np.sum(n*at,axis=1)[:,None]; at/=np.maximum(np.linalg.norm(at,axis=1)[:,None],1e-8)
 sign=np.where(np.sum(np.cross(n,at)*ab,axis=1)<0.,-1.,1.)
 return np.column_stack((at,sign)).astype('<f4')

def vectors(a):return np.frombuffer(a,dtype='f').reshape(-1,12)
def idx(a):return np.frombuffer(a,dtype='i').reshape(-1,3)
def to3(a):return np.column_stack((a[:,0],a[:,2],-a[:,1])).astype('<f4')
def put(f,a,kind):
 b=a.tobytes();f.write(struct.pack('<III',len(b)+8,kind,len(a)));f.write(b)
def dump(fast=False):
 info('groups',len(meshes),'triangles',sum(len(q.f)//3 for q in meshes.values()),'collision',len(coll)//9)
 if not fast:
  from bake import shade
  shade(list(meshes.values()))
 tmp=OUT/'parish.bin.building'
 with tmp.open('wb') as f:
  f.write(struct.pack('<I',len(meshes)))
  for (l,m,x,y),obj in meshes.items():
   a=vectors(obj.a);i=idx(obj.f);key=(l+':'+m).encode('ascii');f.write(struct.pack('<I',len(key)));f.write(key)
   put(f,to3(a),36);put(f,to3(a[:,3:]),36);put(f,a[:,6:8],35);put(f,a[:,8:],37);tg=tangent_data(a,i[:,::-1]);tg=np.column_stack((to3(tg[:,:3]),tg[:,3])).reshape(-1);put(f,tg,32)
   ib=i[:,::-1].astype('<i4').tobytes();f.write(struct.pack('<I',len(ib)));f.write(ib)
  c=np.frombuffer(coll,dtype='f').reshape(-1,3,3)[:,::-1,:].reshape(-1,3);put(f,to3(c),36)
 os.replace(tmp,OUT/'parish.bin')
 (OUT/'survey.json.building').write_text(json.dumps({'lights':lights,'shots':camspots,'landmarks':landmarks},ensure_ascii=False,indent=1),'utf8')
 info('done',round((OUT/'parish.bin').stat().st_size/1e6),'MB')

