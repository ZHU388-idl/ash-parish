"""Failure surfaces shared by the parish, houses and industrial buildings.
The debris apron is a height field, not a heap of floating objects. Mesh, fragments
and walk surface use the same local profile. All placements in survey metres.
"""
from kit import *
from land import ground
from random import Random

ASH=(.43,.395,.35); OAK=(.36,.296,.24); CHAR=(.19,.169,.14); LIME=(.78,.735,.64)
OXIDE=(.45,.294,.187); IRON=(.34,.283,.23); CLAY=(.76,.55,.42)

def stream(p,salt=0):
    return Random(round(p[0]*10731)+round(p[1]*751)*371+round(p[2]*63)*2911+salt*5197)

def both(q,m,t):
    face(q,m,t);face(q[::-1],m,t)

def pierce(F,profile,depth,openings,mat='brick',tone=LIME,back='lime',course=.25,low=-.47,rough=.115,edge='brick2'):
    """Stepped courses. Only keep masonry connected to the footing after subtracting windows."""
    r=stream(F.o,1);a,b=profile[0][0],profile[-1][0];n=ceil((b-a)/course);dx=(b-a)/n
    xs,hs=zip(*profile);heights=[];pts=[]
    for i in range(n):
        x=a+dx*i;v=np.interp(x+dx*.5,xs,hs);h=max(.16,round((v+r.uniform(-rough,rough))/.083)*.083)
        pts.extend([(x,h),(x+dx,h)]);heights.append(h)
    q=sh.make_valid(Polygon([(a,low),(b,low)]+pts[::-1]))
    for o in openings:q=q.difference(o)
    q=sh.union_all([s for s in shapes(q) if s.bounds[1]<low+.01 and s.area>.013]);extrude(F,q,depth,mat,tone,True,edge=edge,back=back)
    for i,h in enumerate(heights):
        x=a+(i+.5)*dx
        if not q.covers(Point(x,h-.037)):continue
        for s in [-1,1]:
            if r.random()<.36:continue
            pos=F.p(x,s*depth*.247,h+.025)
            box(pos,(dx*r.uniform(.64,1.04),depth*r.uniform(.34,.51),.083),edge,mul(CLAY if edge=='brick2' else OAK,r.uniform(.58,1.22)),a=atan2(F.i[1],F.i[0])+r.uniform(-.18,.18),b=r.uniform(-.14,.14),c=r.uniform(-.13,.13))
    if edge=='brick2' and depth>.28:patina(F,q,depth,heights,a,dx)
    return q

def fissure(F,q,depth,origin,end,width=.029):
    """Branching cracks, clipped to solid masonry; the broken lime rim has a separate depth."""
    r=stream(F.p(origin[0],depth,origin[1]),31)
    def trace(a,b,w,level):
        n=max(3,round(hypot(b[0]-a[0],b[1]-a[1])/.135));path=[a]
        for i in range(1,n):
            t=i/n;path.append((a[0]+(b[0]-a[0])*t+r.uniform(-.10,.10),a[1]+(b[1]-a[1])*t+r.uniform(-.047,.047)))
        path.append(b);line=LineString(path)
        for s,off,ink,tone in [(1.9,.003,'peel',(.39,.33,.26)),(.79,.007,'black',(.062,.057,.05))]:
            p=q.intersection(line.buffer(w*s,quad_segs=1,join_style='bevel'))
            extrude(F,p,.002,ink,tone,False,-depth/2-off)
        if level:
            for sign in [-1,1]:
                p=r.choice(path[1:-1]);trace(p,(p[0]+sign*r.uniform(.22,.73),p[1]-r.uniform(.21,.86)),w*.43,0)
    trace(origin,end,width,1)

def skin(F,wall,region,depth,mat,tone,offset=.012,interior=False):
    q=sh.make_valid(region).intersection(wall)
    if not q.is_empty:extrude(F,q,.014,mat,tone,False,(depth/2+offset)*(1 if interior else -1),edge='peel')

def shard(p,size,material,tint,r,slant=.55):
    """Broken corners, worn bedding face, unequal thickness. Narrow pieces read as roofing slates."""
    u=r.uniform;a=u(-pi,pi);F=Frame(p,a,u(-slant,slant),u(-slant,slant))
    w,d,h=[v*.5 for v in size];xy0=[(-w,-d*u(.53,1)),(-w*u(.34,.89),-d),(w*u(.62,1),-d),(w,d*u(-.6,.87)),(w*u(.15,.88),d),(-w*u(.5,1.),d*u(.76,1.))]
    base=[F.p(x,y,-h) for x,y in xy0];top=[F.p(x*u(.67,1),y*u(.73,1),u(.63,1.12)*h) for x,y in xy0]
    for i in range(6):
        face([base[i-1],base[i],top[i],top[i-1]],material,mul(tint,u(.69,1.05)))
        face([top[i-1],top[i],F.p(0,0,h*1.13)],material,tint)
    face(base[::-1],material,tint,ind=[0,1,2,0,2,3,0,3,4,0,4,5])

def apron(x,y,rx,ry,h,angle=0,floor=None,count=95,kind='brick',solid=True):
    """Rubble cone tapering into a fan of dusty grit, with an eroded toe and clustered courses."""
    r=stream((x,y,h),5);u=r.uniform;C=cos(angle);S=sin(angle);phase=u(-pi,pi)
    def spot(a,b):
        xx=x+C*rx*a-S*ry*b;yy=y+S*rx*a+C*ry*b
        z=ground(xx,yy) if floor is None else (floor(xx,yy) if callable(floor) else floor)
        d=hypot(a,b);q=atan2(b,a);k=1.0+.11*sin(3*q+phase)+.07*cos(7*q)+.045*sin(11*q-.3)
        v=max(0.,1.-d/k)**1.25*(1.+.16*sin(7*a+phase)*sin(6*b)+.088*sin(15*b+3*a)+.09*sin(a*23.-b*11.))
        return xx,yy,z+h*v-.026*clamp((d-.75)*4)
    prev=None;n=23
    for j in range(8):
        ring=[spot(j/6.*cos(i*tau/n),j/6.*sin(i*tau/n)) for i in range(n)]
        if prev:
            for i in range(n):
                quad0=[prev[i-1],ring[i-1],ring[i],prev[i]]
                for tri0 in [quad0[:3], [quad0[0],quad0[2],quad0[3]]][:1 if j==1 else 2]:
                    face(tri0,'dust',mul((.64,.55,.46),u(.81,1.05)),solid and h>.15)
        prev=ring
    for j in range(count):
        t=u(0,tau);d=r.random()**.60*1.33;a,b=d*cos(t),d*sin(t);p=spot(a,b)
        scale0=max(.18,.98-.67*d)*u(.52,1.36)*min(1.,.69+h*.56)
        tint=u(.59,1.18);k=r.random()
        if k<.19 and d<.8:
            s=u(.34,.84)*scale0;mat=r.choice(['lime','stone','brick','cement'])
            shard(add(p,(0,0,s*.051)),(s,s*u(.41,.82),s*u(.32,.65)),mat,mul((.72,.66,.57),tint),r,.79)
        elif k<.55 and kind!='wood':
            s=u(.17,.34)*scale0+.042;shard(add(p,(0,0,s*.055)),(s,s*.51,s*.345),'brick2',mul(CLAY,tint),r,.83)
        elif k<.68:
            s=u(.15,.45)*scale0;shard(add(p,(0,0,.011)),(s,s*.72,.034),'roof',mul((.45,.47,.47),tint),r,.46)
        else:
            s=u(.078,.35)*scale0;shard(p,(s,s*u(.48,1.),s*u(.29,.85)),r.choice(['rock','peel','stone','earth']),mul(LIME,tint),r)
    if h>.38:
        # A few adhering pieces of masonry survived impact as bonded masses, not separate stones.
        for _ in range(max(1,int(h*2.35))):
            a=u(-.49,.49);b=u(-.56,.56);p=spot(a,b);F=Frame(p,angle+u(-1,1),u(-.51,.51),u(-1.04,1.04))
            for i in range(3):
                for j in range(-1,2):
                    if i==2 and r.random()<.51:continue
                    F.box(.249*j+(i%2)*.1,0,.085*i-.047,.243,.232,.079,'brick2',mul(CLAY,u(.59,1.19)))
    for _ in range(max(2,round(h*8))):
        a,b=u(-.56,.49),u(-.63,.53);p=spot(a,b);q=spot(a+u(-.57,.57),b+u(-.85,.89))
        if length(sub(q,p))>.27:beam(p,mad(q,Z,.042),u(.064,.151),u(.051,.095),'timber',mul(OAK,u(.65,1.2)))
    return spot

def creeper(F,x,y,z,drop,spread=1.,density=7):
    """Woodbine follows the wet edge of a lintel; small clusters of curled dead leaves cling to the forks."""
    r=stream(F.p(x,y,z),16);u=r.uniform
    for j in range(density):
        t=(j+.33)/density-.5;v=x+t*spread;h=drop*u(.48,1.1)*(1.-.68*abs(t));w=u(-.32,.29);phase=u(-4,4)
        p=F.p(v,y+.09,z);n=max(3,int(h/.17))
        for i in range(1,n+1):
            a=i/n;q=F.p(v+w*a+.059*sin(phase+i*1.58),y-u(.0,.082),z-h*a)
            tube(p,q,.014*(1.13-a*.84),'bark',CHAR,4,.011*(1.13-a*.85),cap=False)
            if r.random()<.69:
                d=r.choice([-1,1]);s=F.p(v+w*a+d*u(.085,.26),y-u(.07,.19),z-h*a-u(.02,.22))
                tube(q,s,.006,'bark',OAK,3,.002,cap=False)
                for k in range(r.randint(1,4)):
                    stem=mix(q,s,u(.16,1));l=u(.04,.105);tip=add(stem,(l*u(-.53,.8),l*u(-.68,.78),-l))
                    across=mul(xy(u(-pi,pi)),l*.39);m=mid(stem,tip);tone=r.choice([(.4,.29,.156),(.29,.29,.115),(.34,.29,.125),(.51,.31,.13)])
                    both([stem,sub(m,across),tip,add(m,across)],'bark',tone)
            p=q

def curtain(F,x,y,top,w,h,tint):
    # Fabric hangs from one last length of rod. Lower hem rips into uneven tails.
    r=stream(F.p(x,y,top),7);u=r.uniform;rows=9;n=17;phase=u(0,pi)
    tears=[u(-.087,.054)+(.25 if i in [3,4,11] else .0) for i in range(n+1)]
    def at(i,j):
        a=i/n;b=j/rows
        return F.p(x+w*(a-.5)*(1.-b*.23)+.21*b**2, y-.069*sin(a*27+phase+.43*b)-.06*b-.19*b**3*(.62+.38*sin(a*5)),top-h*b+tears[i]*b**5-.048*sin(pi*a))
    for j in range(rows):
        for i in range(n):
            if j>=rows-2 and i in (4,11):continue
            pts=[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)]
            both(pts,'lime',mul(tint,.8+.23*cos(i*1.54+phase)))
    F.rod((x-w*.57,y,top+.024),(x+w*.57,y,top+.024),.024,'iron',IRON,7)

def collapsed_panel(a,b,width,tone=OAK,slate=True,roll=.09):
    """A fallen strip of roof survives as a single bent assembly of rafters, sheathing and torn covering."""
    r=stream(a,14);u=r.uniform;v=unit(sub(b,a));w=unit(cross(v,Z));up=unit(cross(w,v));w=add(mul(w,cos(roll)),mul(up,sin(roll)));up=cross(w,v)
    hinge=u(.29,.69);twist=u(-.55,.61);skew=u(-.27,.24);sink=u(.08,.29)
    def at(x,t,z=0):
        crease=max(.0,(t-hinge)/(1.-hinge));q=mix(a,b,t)
        q=mad(q,w,x*cos(twist*crease)+skew*sin(pi*t))
        q=mad(q,up,z+x*sin(twist*crease)-sink*sin(pi*t)+.035*sin(t*9+x*3))
        return mad(q,Z,-.16*crease**2)
    n=max(4,round(width/.173));dw=width/n;notch=u(-width*.35,width*.35)
    for j in range(n):
        x=(j+.5)*dw-width/2;t0=u(-.024,.145);t1=u(.82,1.065)
        if abs(x-notch)<width*.195:t1-=u(.18,.39)
        if j in [0,n-1]:t1*=u(.61,.99)
        q0=at(x,t0);dx=u(-.16,.19);dz=u(-.074,.076)
        for k in range(1,6):
            t=t0+(t1-t0)*k/5;tip=at(x+dx*t**2,t,dz*t)
            beam(q0,tip,dw-.018,.055,'plank',mul(tone,u(.61,1.11)));q0=tip
        for k in range(3):
            pos=mad(q0,w,(k-1)*dw*.247)
            beam(mad(pos,v,-.05),mad(pos,v,u(.056,.284)),.019,.032,'plank',tone)
    for k in [-.31,.29]:
        stop=u(.68,1.025);run=[at(width*k,stop*j/7,-.087) for j in range(8)]
        for p,q in zip(run,run[1:]):beam(p,q,.112,.127,'timber',CHAR)
    for i in range(6):
        t=.097+i*.134
        reach=(.49-.11*i/6)*width;drift=u(-.043,.045)
        beam(at(-reach,t,.043),at(reach,t+drift,.043),.073,.047,'timber',tone)
        if not slate:continue
        for j in range(1,n-1):
            l=-width*.49+dw*j;d=l+dw*.96;ta=t-.084;tb=t+u(.037,.095);height=u(.067,.105)
            if abs(l-notch)<.23 and i>2 or u(0,1)<.27+.39*i/6.:continue
            both([at(l,ta,height),at(d,ta,height-.009),at(d,tb,height+.032),at(l,tb+u(-.06,.043),height+.026)],'roof',mul((.396,.415,.429),u(.58,1.26)))

def patina(F,q,depth,heights,left,dx):
    """Soil, mineral lips and wiry grass root in broad exposed joints. Narrow splinters stay bare."""
    r=stream(F.o,934);u=r.uniform
    for i,h in enumerate(heights):
        x=left+(i+.5)*dx
        if not q.covers(Point(x,h-.031)):continue
        dh=max(abs(h-heights[max(0,i-1)]),abs(h-heights[min(i+1,len(heights)-1)]))
        if dh>.29 and r.random()<.84:
            # Break up the extrusion's stair silhouette with chipped mortar and half bricks.
            for k in range(r.randint(1,4)):
                p=F.p(x+u(-.11,.11),u(-.39,.4)*depth,h+u(-.047,.053));s=u(.08,.286)
                shard(p,(s,s*.759,s*u(.31,.96)),r.choice(['brick2','cement','peel']),mul(CLAY,u(.67,1.03)),r,.57)
        if (dh>.42 or (h>3.1 and r.random()<.62) or sin(x*3.+F.o[1]*1.17)+.56*cos(7.*x+F.o[0])<-.16 or r.random()<.29):continue
        x0=x+u(-.08,.08);y=u(-.19,.19)*depth
        shard(F.p(x0,y,h+.029),(dx*1.68,depth*.85,.133),'earth',(.47,.436,.282),r,.18)
        for j in range(r.randint(5,13)):
            xx=x0+u(-.161,.161);p=F.p(xx,y+u(-.17,.17)*depth,h+.024);a=u(-pi,pi);v=xy(a);w=mul(cross(v,Z),u(.006,.018));hh=u(.07,.31)
            q0=add(mad(p,v,hh*.23),(0,0,hh*.71));tip=add(mad(q0,v,hh*.67),(0,0,hh*u(-.1,.54)))
            tone=mul((.364,.322,.166),u(.54,1.21))
            both([add(p,w),sub(p,w),sub(q0,mul(w,.54)),add(q0,mul(w,.54))],'bark',tone);both([add(q0,mul(w,.54)),sub(q0,mul(w,.54)),tip],'bark',tone)
        if r.random()<.22 and h>1.3:creeper(F,x0,-depth*.56,h+.04,min(u(.34,1.43),h),.45,3)
