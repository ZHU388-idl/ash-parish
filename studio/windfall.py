"""Abandoned hay ground beyond the lorry. Winter stalks are not miniature trees.
All grass takes root individually; each seed head continues a curved culm. The
central, exposed crest is left open. Height and shade follow lee and soil."""
from kit import *
import land
from land import ground
from random import Random

# Coordinates refer to the centre of a *single* stone in the source scan library.
def stone(x,y,index,size,yaw,burial=.16):
    from streets import placements
    placements.append(dict(asset='rock_moss_set_02',piece='rock_moss_set_02_rock%02d'%index,
        position=[x,y,ground(x,y)-burial*size],rotation_degrees=[0,yaw,0],scale=size))

def straw(x,y,z,height,amount,seed,shelter=.4,on_ground=True):
    """Stragglers with bent leaves and occasional feathered seed heads, never a radial cage."""
    r=Random(seed);u=r.uniform;pick=r.choice;h=min(.72,height)
    lean=.13+.26*(1.-shelter);tone=pick([(.424,.317,.157),(.532,.425,.258),(.37,.321,.188),(.398,.295,.161),(.551,.41,.246)])
    wind=u(-.7,.57);base=xy(wind)
    for j in range(amount):
        # Distribute origins along the seam of the bank; no common point above ground.
        t=u(-1.,1.);m=u(-1.,1.);px=x+.14*t;py=y+.087*m;root=(px,py,(ground(px,py) if on_ground else z)-.048)
        a=u(-pi,pi);along=xy(a);across=cross(along,Z);extent=h*u(.42,1.16)
        color=mul(tone,u(.63,1.21));seedhead=j==0 and h>.26 and r.random()<.61
        arch=u(.13,.57) if not seedhead else u(.015,.12);reach=extent*u(.18,.78) if not seedhead else extent*u(.08,.22)
        if seedhead:extent*=1.24
        def pt(t):
            p=mad(mad(root,along,reach*t**1.63),base,lean*extent*t*t)
            return mad(p,Z,extent*(t-arch*t**3))
        width=clamp(extent*u(.009,.027),.0028,.012) if not seedhead else .0027
        q=[pt(t) for t in [0,.32,.65,.86,1.]];verts=[];uv=[]
        for k,t in enumerate([0,.32,.65,.86]):
            v=mul(across,width*(1.-t*.64));verts.extend([add(q[k],v),sub(q[k],v)]);uv.extend([(0,t),(1,t)])
        verts.append(q[4]);uv.append((.5,1.))
        face(verts,'sedge',color,n=(0.,.6,.8),uv=uv,ind=[0,1,3,0,3,2,2,3,5,2,5,4,4,5,7,4,7,6,6,7,8])
        if seedhead:
            q0=q[-1];v0=unit(sub(q[-1],q[-2]));length0=u(.043,.112)
            for k in range(5):
                t=k/5;stem=mad(q0,v0,length0*t);tip=mad(stem,v0,length0*u(.27,.64))
                tip=mad(tip,across,(-1 if k%2 else 1)*length0*.13*(1-t));wide=mul(across,.005*(1.-t*.57))
                face([stem,add(mid(stem,tip),wide),tip,sub(mid(stem,tip),wide)],'sedge',mul(color,1.16),n=(0.,.6,.8),uv=[(.5,1),(1,1.03),(.5,1.12),(0,1.03)])

def drift(cx,cy,rx,ry,height,count,seed,angle=0,indoor=None):
    r=Random(seed);u=r.uniform;f=Frame((cx,cy,0.),angle);phase=u(-pi,pi)
    for k in range(count):
        a=u(-pi,pi);d=r.random()**.64;t=cos(a)*d;b=sin(a)*d
        x,y,_=f.p(rx*t,ry*(b+.19*sin(4*t+phase)))
        z=ground(x,y) if indoor is None else indoor
        if indoor is None and (z<-1.29 or land.sample(land.road,x,y)>.57):continue
        height0=height*(1.-.42*d)*u(.44,1.26)*(.85+.21*cos(a+phase))
        straw(x,y,z,height0,r.randint(6,13),k*11329+seed,.37+.52*d,indoor is None)

def verges(sites):
    # A bank of flattened wild oats and seed stems replaces every procedural thorn fan,
    # including the small copies which used to cross sight lines at doors and graves.
    group('herb')
    for i,(x,y,h) in enumerate(sites):
        drift(x,y,1.31,.52,min(.64,.29*h),19,1928+71*i,.61*i)
    for i,(x,y,z) in enumerate([(-4.58,37.88,1.28),(-6.73,44.87,1.36),(-12.99,44.64,1.27),(-8.77,-3.21,.67),(9.25,3.21,.51),(35.16,1.61,.59)]):
        drift(x,y,.20,.23,.34,6,23749+i,indoor=z)
    # The orchards were felled for firewood. The ten former fields are now mostly empty.
    for i,(cx,cy) in enumerate([(-42,16),(-33,28),(-30,53),(-4.5,60.91),(32.,-18.),(43.,13.),(46,33.),(38.,56.),(18.6,-22.8),(-22.,-28.)]):
        r=Random(3185+39*i)
        for j in range(5):
            x=cx+r.uniform(-4.56,4.41);y=cy+r.uniform(-3.71,3.71)
            if land.sample(land.road,x,y)>.36 or ground(x,y)<-.65:continue
            drift(x,y,r.uniform(1.07,2.38),r.uniform(.29,.94),r.uniform(.23,.53),r.randint(8,17),i*817+j*307,angle=r.uniform(-1.18,1.74))

def clearing():
    from streets import prop
    from overgrowth import wash
    from erosion import shard,CLAY
    # Keyed to the ruined truck: one axe-height stump, one fallen log, a lee full of duff.
    prop('tree_stump_02',-19.05,-27.72,-119,1.47,-.037,[.54,.255,.53])
    prop('dead_tree_trunk',-21.38,-27.29,-19.,1.18,-.051,[2.82,.176,.22],rz=-1.8)
    prop('dry_branches_medium_01',-22.93,-27.17,-22.,1.12,-.042)
    prop('dry_branches_medium_01',-19.68,-27.89,67.,.77,-.028)
    prop('pine_roots',-19.12,-27.6,25,.85,-.017)
    prop('tree_stump_01',-27.84,-28.84,34.,1.05,-.055,[.5,.25,.53])
    prop('dead_tree_trunk_02',-27.56,-29.79,117,.78,.083,[3.03,.34,.48],rz=1.1)
    prop('dead_tree_trunk',20.39,-23.82,-34.,1.055,-.023,[2.79,.19,.23])
    prop('tree_stump_01',17.86,-22.93,8.,1.116,-.047,[.49,.27,.47])
    prop('dry_branches_medium_01',17.41,-23.61,82,.97,-.041)
    prop('tree_stump_02',-33.14,25.97,-18.,1.07,-.043,[.52,.23,.53])
    for entry in [(-17.72,-28.61,8,.71,-31,.28),(-17.24,-28.64,10,.4,15,.36),(-20.14,-29.36,12,.57,104,.26),(-22.29,-27.27,9,.83,186,.36),(-22.98,-27.99,10,.45,8,.27),(-23.75,-27.44,11,.72,171,.44),(-25.14,-29.19,8,.58,11,.35),(-30.46,-32.45,10,1.73,39,.34),(-30.86,-32.06,12,1.24,110,.49),(-16.23,-31.42,8,1.46,91,.29),(-15.61,-31.29,11,.81,87,.42),(17.07,-22.14,12,.69,141,.26),(18.12,-25.34,9,.89,71,.29),(22.15,-23.45,10,.68,39,.26),(36.25,55.14,9,.81,23,.37)]:stone(*entry)
    group('scatter');r=Random(39116);u=r.uniform
    for i,(x,y,rx,ry) in enumerate([(-19.01,-27.79,1.24,1.03),(-21.27,-27.09,2.43,.83),(-22.72,-27.58,1.43,.72),(-17.44,-28.58,.98,.61),(-27.81,-29.19,2.13,1.42),(17.98,-22.91,1.62,.83)]):
        wash(x,y,rx,ry,-.27,172,13897+31*i)
        for j in range(45):
            dx=u(-1,1)*rx;dy=u(-1,1)*ry;px=x+dx;py=y+dy;z=ground(px,py);d=u(.025,.16)
            shard((px,py,z+.006),(d,d*u(.34,.83),d*u(.16,.46)),r.choice(['stone','rock','bark','timber']),mul(CLAY,u(.39,.85)),r,.42)
    group('herb')
    for i,(x,y,rx,ry,h,n,a) in enumerate([(-19.15,-27.74,1.24,.93,.43,79,-.22),(-21.83,-27.74,2.15,.69,.56,86,-.53),(-17.63,-28.71,1.65,.56,.51,71,-.31),(-19.37,-29.94,2.15,.81,.49,62,.08),(-23.02,-26.87,2.41,1.04,.47,63,-.42),(-18.38,-26.88,1.06,.43,.25,38,-.21),(-15.31,-29.91,1.61,.49,.39,41,-.5),(-26.72,-30.49,2.71,.68,.57,79,-1.2),(-24.42,-31.61,3.04,.79,.49,51,-.58),(-20.83,-32.48,2.61,.64,.42,46,.24),(-17.69,-24.14,1.23,.51,.47,27,.22),(17.63,-23.43,2.03,.79,.51,58,-.65),(19.99,-23.61,2.56,.71,.44,75,-.54)]):
        drift(x,y,rx,ry,h,n,57191+i,a)
    # A long, faint swale rather than a row of identical skeletal saplings.
    for i in range(39):
        x=u(-36,-12);y=-33.4+1.81*sin(.43*x)+u(-1.12,.95)
        drift(x,y,u(.67,2.01),u(.24,.66),u(.24,.63),r.randint(7,23),7173+31*i,.48*cos(.4*x))
    orchard_bank()
    shot('truck_meadow',(-15.55,-25.31,1.64),(-18.73,-27.69,1.70),58)
    shot('meadow_return',(-22.54,-30.86,1.61),(-13.41,-16.28,2.72),58)

def orchard_bank():
    """A field boundary crosses the slope, except at the old cart entrance.
    The buried course follows the slope; shoulders have slumped into the rill."""
    from erosion import shard, OAK, CHAR, IRON
    r=Random(69315);u=r.uniform;pick=r.choice
    group('yard')
    # Limestone emerging along the scarp, then displaced fragments down the fall line.
    for i,(cx,cy,reach,angle) in enumerate([(-29.4,-47.1,6.4,-.31),(-37.8,-41.9,5.1,-.56),(-45.,-34.1,4.85,-.63),(-15.,-45.,4.48,.11),(-53.3,-42.,6.1,-.97),(32.,-39.,6.4,.38),(42.5,-28.1,5.4,1.1)]):
        f=Frame((cx,cy,0),angle)
        for j in range(7):
            x,y,_=f.p((j-3.1)*reach*.22+u(-.53,.28),u(-.98,.87))
            scale0=u(1.3,2.87)*(1.-.115*abs(j-3))
            stone(x,y,pick([8,9,10,11,12]),scale0,u(0,360),u(.29,.46))
        for j in range(34):
            x,y,_=f.p(u(-reach,reach),u(.73,4.3));s=u(.143,.91)
            shard((x,y,ground(x,y)-s*.059),(s,s*u(.38,.84),s*u(.34,.61)),pick(['rock','stone','flint']),mul((.557,.531,.497),u(.68,1.23)),r,.39)
    # The first courses have their long axes parallel to the boundary. A different
    # bond and joint width per course keeps the stones seated on one another.
    F=Frame((-24.5,-34.24,0),-.31)
    def bed(a,b=0):
        xx,yy,_=F.p(a,b+.12*sin(a*.63));return xx,yy,ground(xx,yy)
    # A packed sill carries the upper courses across small erosion pockets. Use
    # a continuous bed line at both ends of every stone, independent of its bond.
    def sill(t):
        return sum(bed(t+off)[2]*w for off,w in [(-.6,.1),(-.3,.2),(0,.4),(.3,.2),(.6,.1)])
    for lo,hi,profile in [(-12.9,-1.52,[.12,.37,.76,.59,.24,.15,.32,.69,.94]),(1.63,8.79,[.59,.47,.18,.06,.11,.42,.25,.08])]:
        for k in range(6):
            a=lo
            while a<hi-.1:
                b=min(hi,a+u(.31,.76));t=(a+b)/2
                height=np.interp((t-lo)/(hi-lo),np.linspace(0.,1.,len(profile)),profile)
                x,y,z=bed(t,u(-.047,.047));w=b-a;a=b
                if k*.163>height:continue
                A=Frame((x,y,sill(t)+.155*k-.057),-.31+u(-.058,.058),atan2(sill(t+w/2)-sill(t-w/2),w),u(-.059,.059))
                d=u(.243,.311)-.012*k;h=.115 if k else .27
                corners=[(-.5,-.62),(-.39,-1.),(.31,-1.),(.49,-.71),(.5,.54),(.34,1.),(-.38,1.),(-.51,.64)]
                bot=[A.p(w*dx,d*dy,-h) for dx,dy in corners];top=[A.p(w*dx*u(.84,1.05),d*dy*u(.86,1.04),u(.076,.108)) for dx,dy in corners]
                tone=mul((.643,.603,.53),u(.56,1.18));m=pick(['stone','rock','moss','flint'])
                for v in range(8):
                    face([bot[v-1],bot[v],top[v],top[v-1]],m,tone)
                    face([top[v-1],top[v],A.p(0,0,.113)],m,tone)
                face(bot[::-1],m,tone,ind=[v for j in range(1,7) for v in (0,j,j+1)])
                if k==0 and height>.18:A.box(0,0,height*.5,w+.023,.386,height+.148,None,W,True)
        group('scatter')
        for j in range(124):
            t=u(lo,hi);x,y,z=bed(t,pick([-1,1])*u(.25,1.87));s=u(.067,.53)
            shard((x,y,z+.009),(s,s*u(.43,.93),s*u(.3,.61)),pick(['rock','moss','stone']),mul((.59,.544,.455),u(.58,1.27)),r,.69)
        group('herb')
        for j in range(18):
            x,y,_=bed(u(lo,hi),u(.28,.93));drift(x,y,u(.59,1.83),u(.23,.58),u(.29,.68),r.randint(9,24),77291+j+round(lo*100),-.34)
        group('yard')
    # Two corroded hinge straps still in a single cracked gatepost. The opposite
    # leaf was pulled off its pintles and lies in the grass, outside the passage.
    x,y,z=bed(-1.64);base=(x,y,z-.26);top=(x+.143,y-.09,z+1.47)
    beam(base,top,.217,.224,'timber',OAK,True,F.j)
    for k in [.41,.83]:
        p=mix(base,top,k);box(p,(.23,.239,.077),'tarnish',IRON,a=-.31,b=-.089)
        p=mad(p,F.i,.098);tube(p,mad(p,F.i,.164),.022,'tarnish',IRON,7)
        p=mad(p,F.i,.153);tube(p,mad(p,Z,.087),.019,'iron',IRON,7)
    for i in range(6):
        p=add(top,(u(-.08,.081),u(-.066,.096),-.09));tube(p,mad(p,Z,u(.116,.264)),.038,'oak',mul(OAK,u(.52,1.25)),4,.004)
    def fallen(t,d,h):
        x,y,z=bed(t,d);return x,y,z+h
    for j in range(7):
        t=1.9+j*.306;beam(fallen(t,.65,.044),fallen(t+u(-.19,.06),u(1.39,1.92),.046),u(.14,.22),.048,'plank',mul(OAK,u(.63,1.13)))
    for j in [.81,1.396]:beam(fallen(1.84,j,.082),fallen(3.79,j,.078),.067,.074,'timber',CHAR)
    group('herb')
    for j in range(93):
        x=u(-47,-12);y=u(-46.7,-33.4);h=u(.21,.57)
        drift(x,y,u(.84,2.56),u(.21,.79),h,r.randint(8,17),778391+j,angle=u(-.8,.31))
    mark('荒果园 · 石埂豁口',(-24.5,-34.24),8.5)
    shot('orchard_pass',(-23.35,-31.01,1.58),(-25.15,-36.11,.86),62)
