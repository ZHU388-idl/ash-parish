"""Railway settlement: one continuous heightfield, roads from actual surveyed polylines."""
from kit import *
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
from materials import noise
# paths: road, cut through to the ruined gate, west cloister, sandbar and depot loop
roads=[(2.48,[(-5,-52),(-3,-29),(-1.7,-17),(.5,-8),(1.8,2),(2.25,9),(.3,15),(-4.8,20),(-6.5,26)]),
 (2.01,[(.3,14),(4,18),(7.5,24),(7.9,37),(6,45),(8,52),(13,58),(14,65),(11,70)]),
 (1.63,[(-4.8,20),(-16,18.6),(-21,22),(-23.6,32),(-21.8,44),(-19.5,50),(-13.5,58),(-3.2,60),(7.8,55.8)]),
 (2.1,[(-2.2,-19),(-14,-18),(-25,-14),(-27,-3),(-24,10),(-21,22)]),
 (2.65,[(1,-5),(11,-8),(22,-6),(25,4),(24,17),(25,25),(27,39),(23.5,53),(13,58)]),
 (1.55,[(6.5,35),(13,33),(19,31),(26,33)]),(1.55,[(-28,-4),(-42,-3),(-46,12),(-40,17),(-21,22)]),
 (1.84,[(-22,42),(-34,44),(-43,50),(-44,58)]),(1.38,[(-.3,46),(7,45)]),
 (1.74,[(-6.5,26),(-9.1,29),(-10.9,33.6)]),(1.48,[(-9.1,29),(-3,32),(1,35),(6.7,43)]),
 (1.49,[(-9.1,29),(-15,30),(-16.45,35.8)]),(1.18,[(7.7,47),(1,48),(-12,51),(-19.5,50)])]
S=1536;X0=-94.;Y0=-62.;extent=192.;ds=extent/S
coords=np.arange(S,dtype='f')*ds
x=coords[None,:]+X0;y=coords[:,None]+Y0
sat=lambda a:np.clip(a,0,1)
def smooth(t):t=sat(t);return t*t*(3-2*t)
def blurrect(cx,cy,w,h,edge):return smooth((np.minimum(w/2-np.abs(x-cx),h/2-np.abs(y-cy)))/edge+.5)
def line_dist(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];t=sat(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy));return np.hypot(x-a[0]-dx*t,y-a[1]-dy*t)
def far_rise(x,y):
 # Behind the old impoundment the factory district stands on the same alluvial bench.
 old=-3.1+smooth((y-116.-7*np.sin(x*.064)-4*np.cos(x*.18))/27.)*(6.5+1.7*np.sin(x*.085)+np.cos(y*.13)+.56*np.sin(x*.29+y*.15))
 shoulder=smooth((31-np.abs(x-33))/12)*smooth((y-121)/10)*smooth((159-y)/24)
 return old+shoulder*np.maximum(0,3.25+.46*np.sin(.4*x)-old)

north_path=[(38.6,105.5),(36,108.5),(36,111),(36,116),(29,116),(25,116),(22.5,112),(23,106.5),(28,106.6),(33,107.3),(36,108.5)]
def init(write_maps=True):
 global H,field,road,wet,dirt,rough,inside,fieldmap
 def n(r):return noise(S,r)
 n1=n(7);n2=n(17);n3=n(45);n4=n(106);n5=n(315);n6=n(737);n7=n(1270)
 rough=n3*.66+n4*.33+n5*.22+n6*.12
 dist=np.full((S,S),50,'f');drive=np.full_like(dist,60);rd=np.full_like(dist,60)
 for i,(w,points) in enumerate(roads):
  for a,b in zip(points,points[1:]):
   t=line_dist(a,b);dist=np.minimum(dist,t-w);rd=np.minimum(rd,t/w)
   if i in (0,1,3,4):drive=np.minimum(drive,t)
 road=smooth(.52-dist*.66+rough*.36+n6*.16)
 # Western church knoll, settling embankment, river with a muddy, uneven tidal edge.
 inside=blurrect(-6.5,40.5,18.7,34.3,4.0)
 knoll=blurrect(-6.5,40,31,42,13.);base=.33*knoll+.115*n1+.132*n2+.065*n3
 base+=1.2*smooth((-x-27)/24)*(.4+n1*.5)+.74*smooth((x-27)/22)*(.46+n1*.51)
 outer=smooth(np.maximum.reduce([(-x+0*y-44)/42,(x+0*y-39)/42,(-y+x*0-28)/26]));base+=outer*(2.85+1.55*n2+1.76*n1+.3*n3)
 bank=69+1.6*np.sin(x*.198)+1.85*n2+1.32*n1+.51*n3-4*smooth((x-19)/16)
 base=base*(1-smooth((y-53)/22))-2.22*smooth((y-bank+13)/18.)-2.44*smooth((y-bank-3)/16)
 base+=gaussian_filter(n4,2)*.034+n5*.024+n6*.011+n7*.005
 base=base*(1-inside)+.37*inside
 rut=np.exp(-((drive-1.05+rough*.06)/.28)**2)
 base-=road*.07*(1-inside)+rut*.058
 wet=smooth((n3*.47+n4*.34+n5*.15+n6*.1+n7*.09+.48*rut+.15*road-.62)*3.25)*road
 puddle=smooth((n3*.57+n4*.26+n5*.105+n6*.034+.4*rut+.15*road-.67)*6.5)*road
 # Shallow wheel-worn hollow and gullies where the orchard meets the outer bank.
 # All three (soil colour, eye-level mesh and walk surface) use the same cut.
 shoulder=blurrect(-28,-45,54,31,8.)
 gully=shoulder*np.exp(-((x+21.1-.51*(y+36)+1.36*np.sin(y*.51)+rough*.47)/2.25)**2)
 bench=shoulder*smooth((.26+n3*.49+n4*.25+n5*.13)*1.6)
 base+=shoulder*(n3*.173+n4*.054+n5*.036)-gully*.43+bench*.22
 H=base-wet*.038*(1-inside)
 # Pad elevations at portals designed for a 32 cm capsule radius.
 for cx,cy,w,h,z in [(2.25,7.9,7,3,-.03),(13,67,6,6,-1.08),(-6.5,23,7,5,.31)]:
  alpha=blurrect(cx,cy,w,h,2.4);H=H*(1-alpha)+z*alpha
 # Reclaimed land in front of the north flood wall. Preserve the exact southern random field.
 apron=blurrect(35.65,114,18.8,16.6,3.3)
 landward=smooth((y-94)/10)
 bankline=102.4+1.7*np.sin(x*.25)+1.1*np.sin(.61*x)+.98*n3+.51*n4+.026*(x-33)**2
 bench_n=smooth((y-bankline+5.6)/11.)*smooth((28.-np.abs(x-33)+n2*1.25)/8.)
 gravel=.51+.36*n2+.21*n3+.107*n4+.046*n5+.016*n6+.013*n7
 north=-4.53+bench_n*(4.53+gravel)
 north+=smooth((y-120.9+.61*n3)/5.2)*bench_n*(2.78+.54*n2+.2*n3)
 north=north*(1-apron)+apron*(.59+.061*n4+.018*n5+.016*n6)
 for cx,cy,w,h,z in [(38.6,105.8,4.2,5,.624),(36,108.8,4,4.9,.61),(27.2,116,4.9,3.6,.59),(23,106.5,5.1,4.5,.63)]:
  alpha=blurrect(cx,cy,w,h,1.9);north=north*(1-alpha)+z*alpha
 north=north+(far_rise(x,y)-north)*smooth((y-126.)/3.7)
 H=H*(1-landward)+landward*north
 trail=np.minimum.reduce([line_dist(a,b) for a,b in zip(north_path,north_path[1:])]);road=np.maximum(road,smooth(1.53-trail*.99+.25*rough))
 wet_n=smooth((.51*n4+.34*n5+.35*n3+.33*road-.52)*2)*landward
 puddle=np.maximum(puddle,wet_n);H-=wet_n*.035
 field=sat(1.-road*.96+.43*rough+.24*n5-.16)*sat((H+1.61)*3)
 dirt=smooth(.46+rough*.46+n5*.21+n6*.13-.21*road)
 for cx,cy,w,h in [(-8,-4,6,22),(8,3,5,12),(-8.8,9,16,6),(15,19,10,14),(-7,26,18,6),(-21,21,7,18),(1,39,4,22),(-14,38,5,28),(-9,55,18,5),(-23,-13,15,12)]:
  a=blurrect(cx,cy,w,h,4.8);dirt=sat(dirt+.55*a);field*=1-a*.57
 field*=1.-sat(.91*gully+.49*bench); dirt=sat(dirt+.94*gully+.27*bench)
 puddle=np.maximum(puddle,.79*gully)
 field*=1-inside;fieldmap=np.stack([road,dirt,puddle,field],axis=2)
 if not write_maps:return
 Image.fromarray(np.uint8(fieldmap*255)).save(ROOT/'world/media/survey.png',compress_level=2)
 Image.fromarray(np.uint8(np.stack([dirt,field,road],axis=2)*255)[::-1]).resize((768,768)).save(ROOT/'checks/plan.png')
 info('terrain survey')
def sample(M,x,y):
 u=clamp((x-X0)/ds,0,S-1.01);v=clamp((y-Y0)/ds,0,S-1.01);i=int(u);j=int(v);u-=i;v-=j
 return float((M[j,i]*(1-u)+M[j,i+1]*u)*(1-v)+(M[j+1,i]*(1-u)+M[j+1,i+1]*u)*v)
def ground(x,y):return sample(H,x,y)
def at(x,y,h=0):return (x,y,ground(x,y)+h)
def grid_mesh(xs,ys,z,m,collision_on=False):
 h,w=z.shape;xx,yy=np.meshgrid(xs,ys);p=np.stack((xx,yy,z),2);gx,gy=np.gradient(z,ys,xs);nor=np.stack((-gy,-gx,np.ones_like(gy)),2);nor/=np.linalg.norm(nor,axis=2)[:,:,None]
 v=np.concatenate([p,nor,np.stack((xx*.25,-yy*.25),2),np.ones((h,w,4),'f')],2).reshape(-1,12).astype('f')
 row=np.arange(len(v),dtype='i').reshape(h,w)[:-1,:-1].ravel();ind=(row[:,None]+np.array([0,1,w+1,0,w+1,w],'i')).reshape(-1,3)
 mesh(m,v[0,:3]).raw(v,ind)
 if collision_on:coll.frombytes(np.ascontiguousarray(v[ind,:3],dtype='f').tobytes())
def model():
 group('land');
 for j in range(0,S-1,192):
  for i in range(0,S-1,192):
   # nested regular grid; 25 cm samples
   ys=np.arange(j,min(S,j+193),2);xs=np.arange(i,min(S,i+193),2)
   grid_mesh(xs*ds+X0,ys*ds+Y0,H[np.ix_(ys,xs)],'land')
 xs=np.arange(128,1281,4);ys=np.arange(104,1517,4);xx,yy=np.meshgrid(xs,ys);v=np.stack((xx*ds+X0,yy*ds+Y0,H[np.ix_(ys,xs)]),2).reshape(-1,3).astype('f');w=len(xs);r=np.arange(len(v)).reshape(len(ys),w)[:-1,:-1].ravel();ind=r[:,None]+np.array([0,1,w+1,0,w+1,w]);coll.frombytes(v[ind].astype('f').tobytes())
 group('water');wx=np.arange(-330,331,2,dtype='f');wy=np.arange(55,461,2,dtype='f');grid_mesh(wx,wy,np.full((len(wy),len(wx)),-1.59,'f'),'lake')
 group('far');coords=np.arange(-500,501,5,dtype='f');xx,yy=np.meshgrid(coords,coords);d=np.hypot(xx,yy-20);hh=-4.5+smooth((d-84)/110)*(9+4*np.sin(xx*.084+yy*.045)+3*np.sin(xx*.066-yy*.085)+1.7*np.sin(xx*.135+yy*.154)+2.6*np.cos(yy*.091));hh+=smooth((d-145)/160)*(33+8*np.sin(xx*.046+yy*.036)+6*np.sin(yy*.072)+3.5*np.sin(xx*.105));hh-=np.exp(-((yy-114)/30)**2)*7
 hh=-4.7+(hh+4.5)*.48+smooth((d-86)/93)*(1.35*np.sin(xx*.021+yy*.046)+.32*np.cos(xx*.47+yy*.13))
 grid_mesh(coords,coords,hh,'distant')
 # Invisible hard stops live behind rubble cutoffs, or beyond the reed bed.
 for a,b in [((-58,-46),(53,-46)),((53,-46),(53,126)),((53,126),(-58,126)),((-58,126),(-58,-46))]:beam((*a,2),(*b,2),.55,22,None,W,True)
 info('landscape geometry')
