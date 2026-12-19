"""After the flood. Ground cover follows wheel ruts, masonry margins and water depth."""
from kit import *
import land
from land import ground
from random import Random
r=Random(35367);u=r.uniform;choose=r.choice

def splinter(x,y,z,span,mat='stone',tone=(.58,.54,.48),ratio=.65):
    # Fractured stones with a battered upper rim. Most of their base sits in the soil.
    k=r.randrange(4,8); a=u(0,tau);h=span*u(.25,.63);v=[];w=[]
    for j in range(k):
        q=a+tau*(j+u(-.19,.19))/k; t=span*u(.35,.64)
        dx=t*cos(q);dy=ratio*t*sin(q)
        v.append((x+dx,y+dy,z-h*.38));w.append((x+dx*u(.45,1.),y+dy*u(.57,1.05),z+h*u(.45,1.)))
    for j in range(k):
        face([v[j-1],v[j],w[j],w[j-1]],mat,tone)
        face([w[j-1],w[j],(x,y,z+h*.99)],mat,tone)

def spill(x,y,z=None,spread=1.,n=36):
    for i in range(n):
        a=u(0,tau); d=r.random()**.65;px=x+cos(a)*spread*d;py=y+sin(a)*spread*d*.72
        span=u(.055,.49)*(1.23-d*.89);gz=(z if z is not None else ground(px,py))
        tone=mul((.7,.64,.54),u(.56,1.2))
        if i%5==0:
            box((px,py,gz+span*.13),(span,span*.51,span*.33),'brick2',tone,a=a,b=u(-.26,.29),c=u(-.2,.16))
        else:splinter(px,py,gz,span,choose(['peel','brick2','rock','stone']),tone,u(.56,1.13))

from winterwood import veteran, distant, inventory

def in_house(x,y):
    import settlement
    if -19.4<x<1.7 and 35<y<46 or 1.<x<4.7 and 37<y<44 or 27<x<39 and -1.1<y<7.7 or 17<x<23.5 and 56.3<y<61.2: return True
    if -15<x<-6.9 and -6<y<5 or 7.5<x<15.3 and 1<y<11.6 or -7.5<x<-2.8 and 49.5<y<55.0:return True
    return any(abs(x-a)<w/2+.25 and abs(y-b)<d/2+.25 for a,b,w,d in settlement.plots)

def tuft(x,y,z,h,marsh=False):
    a=u(-pi,pi); n=r.randint(5,10); shade=u(.54,1.15)
    tone=choose([(.6,.49,.29),(.45,.36,.21),(.51,.47,.27),(.55,.49,.34),(.38,.39,.23)])
    for j in range(n):
        a+=2.39; rad=h*u(.06,.39); xx=x+cos(a)*rad;yy=y+sin(a)*rad
        length=h*u(.46,1.14);lean=length*(u(.06,.34) if marsh else u(.21,.76)); tip=(xx+lean*cos(a)+length*.13,yy+lean*sin(a),z+length)
        p=(xx,yy,ground(xx,yy)-.041);q=(xx+lean*.23*cos(a),yy+lean*.23*sin(a),z+length*.61)
        w=clamp(length*(.022 if marsh else .015),.003,.014);cross0=(sin(a)*w,-cos(a)*w,0);cross1=mul(cross0,.65)
        verts=[add(p,cross0),sub(p,cross0),sub(q,cross1),add(q,cross1),tip]
        face(verts,'sedge',mul(tone,shade*u(.73,1.28)),n=(0.,.6,.8),uv=[(0,0),(1,0),(1,.61),(0,.61),(.5,1.)],ind=[0,1,3,1,2,3,3,2,4])
        if j==0 and h>.38 and r.random()<.57:
            a1=add(tip,(.035,.007,length*.21));tube(tip,a1,.012 if marsh else .008,'sedge',mul(tone,.81),4,.003,cap=False)

def groundcover():
    group('herb')
    def add_patch(x,y,rad,h,n,marsh=False):
        for _ in range(n):
            a=u(-pi,pi);d=rad*r.random()**.6;xx=x+cos(a)*d;yy=y+sin(a)*d
            if in_house(xx,yy) or (12.77<xx<15.95 and yy>62.):continue
            v=land.sample(land.road,xx,yy);z=ground(xx,yy)
            if z<-1.92 or (not marsh and (v>.84 or z<-.95)):continue
            tuft(xx,yy,z,h*u(.53,1.2)*(1.-v*.71),marsh)
    for _ in range(970):
        x=u(-56,52);y=u(-37,63)
        if in_house(x,y) or land.sample(land.road,x,y)>.85:continue
        add_patch(x,y,u(.48,2.6),u(.15,.69),r.randint(4,13))
    for width,points in land.roads:
        for p,q in zip(points,points[1:]):
            dx=q[0]-p[0];dy=q[1]-p[1];run=hypot(dx,dy)
            for _ in range(int(run*1.34)):
                side=choose([-1,1])*width*u(.93,1.31);t=r.random()
                add_patch(p[0]+dx*t-dy*side/run,p[1]+dy*t+dx*side/run,u(.26,1.25),u(.18,.56),r.randint(4,9))
    for x in np.arange(-49,53,.53):
        for y in np.arange(55.,75.,1.):
            z=ground(x,y)
            if -.71>z>-1.89 and r.random()>.56:add_patch(float(x),float(y),u(.63,1.5),u(.58,1.65),r.randint(5,10),True)
    for x,y in [(-13.2,34),(-4.5,34.4),(-12.8,27.5),(-6.4,26.2),(2,26.2),(-16.7,29.5),(-19,32),(4.3,-25.4),(-6,-23),(4,-19),(7,49),(15.4,59)]:add_patch(x,y,1.93,.59,63)

def landscape():
    group('tree')
    for x,y,h,l in [(-6.7,-24,8,-.7),(6.3,-22.5,9.5,-.8),(-7.2,-13.6,6.1,.4),(8.35,-4.2,8.3,.85),(-17,6.1,10.2,.4),(4.6,13,7.9,-.55),(-15.3,17.1,9.1,.65),(-6.1,27.1,5.9,.31),(-19,28.6,9.9,-1.05),(2.8,32.4,9,.98),(-21.2,37.1,11.2,.06),(6,48.7,7.9,-.61),(-15.5,47.3,7.9,-.9),(12.2,48.6,6.2,.2),(5.1,59.5,8.6,-.73),(24.5,62.8,9.1,.76),(36,60,7.5,1.3),(1.5,71,6.1,-.65),(-24.1,59,9.6,.74),(18.1,23.8,8.9,1.04),(40.5,13,8.4,-.21),(-32,29,7.2,.62),(-36,-22,9.6,-.44),(12,-30,7.6,-.74)]:veteran(x,y,ground(x,y),h,l)
    group('trees_far')
    forest=Random(933005);u0=forest.uniform
    for i in range(325):
        x=u0(-87,88);y=u0(-54,72)
        if -39<x<41 and -32<y<61:continue
        z=ground(x,y)
        if z< -1.8:continue
        h=u0(3.5,11.4);lean=u0(-1.,1.)
        if -54<x<-8 and y<-25:continue  # exposed truck-bank crest, no telegraph-like trunks
        if abs(x-70)<8.7 and 53<y<72:continue
        # Only scattered remnants of the windbreak survived on the outer ridges.
        # Keep the skyline uneven and leave exposed high points empty.
        if y< -24 or (x< -39 and y< -14):
            f=sin(.37*x+.07*y)+.58*cos(.36*y-.13*x)+.31*sin(.91*x)
            if f<.18 or z>4.8:continue
            h*=.69+.13*sin(.55*y)
        distant(x,y,z,h,lean)
    # Far bank is an actual mesh, with irregular drowned alder stands and industrial silhouettes.
    group('far');xs=np.arange(-170,171,2,dtype='f');ys=np.arange(112,219,2,dtype='f');x,y=np.meshgrid(xs,ys)
    rise=land.far_rise
    land.grid_mesh(xs,ys,rise(x,y)-.21*land.smooth((130.5-y)/2.),'distant')
    group('trees_far')
    for i in range(340):
        x=u0(-156,160);y=u0(133,171);z=rise(x,y);h=u0(4.5,11.9)
        if z<-1.64:continue
        distant(x,y,float(z),h,u0(-.083,.127)*h,remote=True)
    info('wood inventory',dict(inventory))
    for x,y,h in [(-44,144,19),(-39,144,24),(51,151,26),(57,157,15),(63,163,14)]:
        z=rise(x,y)-1
        for j in range(8):
            tube((x,y,z+j*h/8),(x,y,z+(j+1)*h/8),1.18-.077*j,'red' if j%2 else 'cement',.46,10,1.1-.077*j)
        box((x,y,z+2.8),(10,12,8),'cement',.45)
        for dx in (-4,-2,0,2,4):box((x+dx,y-6.05,z+5),(1.54,.12,1.92),'black',.21)
    group('scatter')
    for x,y,sp in [(-11,21,1.65),(-4.3,21.4,1.52),(-6.2,26,1.45),(-2.2,26,1.84),(-13.5,25.6,1.25),(-8,34.3,2.),(-5,34,1.8),(-3,35,1.27),(1.2,36.8,1.71),(-14,34.2,1.59),(-18.8,36.5,1.4),(-5.5,-27,1.72),(3.9,-24.4,2.43),(5,4,1.61),(-6.7,1.1,2.61),(4,17.7,1.19),(9,50.75,1.11),(16,58,1.5)]:spill(x,y,None,sp,61)
    for _ in range(74):
        x=u(-48,49);y=u(-33,62)
        if not in_house(x,y) and land.sample(land.road,x,y)<.75:spill(x,y,None,u(.44,1.33),r.randrange(6,19))
    for _ in range(2050):
        x=u(-14,15);y=u(-32,60)
        if in_house(x,y) or land.sample(land.road,x,y)<.18:continue
        splinter(x,y,ground(x,y),u(.027,.136),'rock',mul((.68,.64,.58),u(.52,1.4)))
    groundcover()
