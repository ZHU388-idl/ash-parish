"""Roadside repair depot, former post office, ruined flats and the stranded work truck."""
from kit import *
from land import ground
from floodplain import spill
import district
from random import Random
r=Random(39136);u=r.uniform;choose=r.choice
rust=(.38,.29,.22);timber=(.48,.39,.31);dark=(.24,.23,.2);mortar=(.74,.71,.59);ochre=(.61,.42,.26)
placements=[]
def prop(k,x,y,yaw=0,scale=1.,dz=0.,collider=None,z=None,rx=0,rz=0):
    q=dict(asset=k,position=[x,y,(ground(x,y) if z is None else z)+dz],rotation_degrees=[rx,yaw,rz],scale=scale)
    if collider:q.update(collider_size=collider,collider_center_y=collider[1]*.5)
    placements.append(q)

def lorry():
    group('gate');x=-11.96;y=-17.17;z=ground(x,y);F=Frame((x,y,z),a=-.36,b=-.024,c=.048)
    color=(.37,.39,.31)
    F.box(.07,0,.724,6.17,1.69,.346,'black',(.26,.24,.18),True)
    import patina
    patina.wheels(F)
    F.box(-1.21,0,1.07,3.97,2.18,.15,'plank',timber)
    for s in [-1,1]:
        for j in range(4):F.box(-1.23,s*1.04,1.23+.176*j,4.08,.072,.162,'timber',color)
        for j in range(5):
            xx=-3.15+.96*j
            F.box(xx,s*1.12,1.46,.115,.058,1.05,'iron',rust)
            F.beam((xx,s*1.04,1.91),(xx,s*.91,2.72),.052,.05,'iron',rust)
            F.beam((xx,s*.91,2.72),(xx,0,2.96),.05,.058,'iron',rust)
        for k in [.97,1.85]:F.box(-1.21,s*1.095,k,4.11,.093,.069,'iron',rust)
        F.box(1.41,s*.996,1.46,1.34,.12,1.04,'coach',(.84,.81,.71))
        for a in [.84,2.04]:F.box(a,s*.95,2.13,.086,.081,.985,'iron',rust)
        F.box(1.36,s*1.086,1.62,.218,.029,.047,'iron',dark)
        F.box(2.41,s*.98,1.12,1.49,.42,.129,'coach',(.84,.81,.71))
        F.box(1.08,s*1.14,.79,.96,.35,.097,'iron',rust)
        F.rod((2.077,s*.927,2.23),(2.135,s*1.32,2.213),.025,'iron',rust)
        F.box(2.135,s*1.32,2.213,.072,.12,.26,'black',dark)
    F.box(1.43,0,2.65,1.49,2.11,.121,'coach',(.84,.81,.71))
    F.box(.84,0,1.84,.133,2.02,1.61,'coach',(.84,.81,.71))
    F.box(2.05,0,2.225,.064,.067,.821,'iron',rust)
    F.box(2.641,0,1.477,1.21,1.78,.79,'coach',(.84,.81,.71),True)
    patina.cab(F)
    for i in range(4):
        F.box(-3.14,0,1.21+i*.17,.067,2.03,.162,'timber',color)
    for j in [0,1,2]:F.beam((-3.17,j*.84-.84,2.76),(-1.1,j*.84-.84,2.71),.045,.045,'iron',rust)
    prop('old_tyre',-9.06,-19.31,27,1.29,.11,rx=88);prop('rusted_wheel_rim_01',-8.42,-19.26,-15,1.31,.096,rx=85)
    prop('metal_jerrycan',-9.31,-18.91,46,1.07,-.025)
    shot('lorry',(-4.8,-22.35,1.49),(-11.4,-17.7,1.27),48)

def fence(points):
    last=None
    for x,y,h in points:
        z=ground(x,y);top=(x+u(-.15,.15),y+u(-.09,.18),z+h)
        beam((x,y,z-.15),top,.123,.143,'timber',timber,True)
        if last:
            for v in [.29,.73]:beam(mix(last[0],last[1],v),mix((x,y,z),top,v),.061,.11,'timber',timber)
            for j in range(1,13):
                if r.random()<.26:continue
                t=j/13;px,py,_=mix(last[0],(x,y,z),t);p=ground(px,py);ht=mix(last[1],top,t)
                beam((px,py,p+.028),(ht[0],ht[1],ht[2]+u(-.51,.11)),.126,.046,'plank',mul(timber,u(.63,1.4)))
        last=((x,y,z),top)

def infrastructure():
    group('infrastructure')
    anchors=None
    for i,(x,y,h,lean) in enumerate([(-6.3,-32,6.67,-.43),(-5.45,-19.5,6.84,-.04),(-5.81,-6.1,7.38,.44),(-7.21,7.49,7.26,-.24),(-13.53,19.7,7.3,-.52),(-21.28,27.4,6.66,-.42),(-23.96,43.55,7.01,.35),(-19.8,54.21,6.12,.45),(-7.0,58.1,6.88,-.72),(5.42,56.1,6.71,-.47),(17.15,52.6,6.18,.35)]):
        z=ground(x,y);p=(x+lean,y,z+h)
        tube((x,y,z-.13),p,.135,'bark',timber,10,.095,col=True)
        for d in [0,.68]:beam(add(p,(-1.04,0,-.28-d)),add(p,(1.04,0,-.28-d)),.109,.139,'timber',timber)
        a=[]
        for j,(v,w) in enumerate([(-.81,0),(.66,.0),(-.79,-.68),(.89,-.68)]):
            q=add(p,(v,0,w-.024));tube(add(q,(0,0,-.27)),q,.04,'iron',dark,7)
            for dz in [-.125,-.071,-.026]:tube(add(q,(0,0,dz)),add(q,(0,0,dz+.031)),.081,'lime',mortar,8)
            a.append(q)
            if anchors and not (j==3 and i in [2,3,6]):wire(anchors[j],q,.56+j*.167+.13*sin(i*1.65),.0115,'black',.33,25)
        if i in [1,3,6,9]:
            box((x+lean*.64,y,z+h*.62),(.4,.373,.62),'red',(.4,.288,.157));wire(a[3],(x+lean*.64+.14,y-.12,z+h*.55),.62,.022,'black',.39,14)
            beam(add(p,(0,0,-1.5)),add(p,(1.56,.13,-1.61)),.066,.066,'iron',rust)
            lathe(x+lean+1.56,y+.13,[(z+h-1.85,.251),(z+h-1.68,.083),(z+h-1.61,.067)],'tin',.5,n=12)
            if i==1 or i==9:
                tube((x+lean+1.56,y+.13,z+h-1.92),(x+lean+1.56,y+.13,z+h-1.81),.061,'signal',1.,7)
                add_light((x+lean+1.56,y+.13,z+h-2.02),(1.,.47,.167),2.9,6.8,True)
        anchors=a
    for a,b,items in [(4.1,-26,6),(-6.57,-15.45,4),(5.41,-3.41,3),(-13.7,22.,4),(15.6,33.5,6)]:
        fence([(a+.39*sin(i*.76),b+1.96*i,u(.95,1.7)) for i in range(items)])
    # Service drops run from the crossarm to real insulators on the surviving masonry.
    flats=Frame((11.64,6.27,ground(11.64,6.27)),-.09)
    post=Frame((-11.57,-.72,ground(-11.57,-.72)),.068)
    for a,b in [((-5.37,-6.1,ground(-5.81,-6.1)+6.66),flats.p(.91,-4.67,6.52)),
                ((-7.45,7.49,ground(-7.21,7.49)+6.58),flats.p(-4.1,3.29,6.11)),
                ((-5.37,-6.1,ground(-5.81,-6.1)+7.11),post.p(-1.91,-4.48,5.93))]:
        box(b,(.21,.37,.35),'iron',rust);tube(b,add(b,(0,0,.18)),.069,'peel',mortar,7)
        wire(a,b,1.11,.016,'black',.35,24);wire(add(a,(0,0,-.18)),add(b,(0,0,-.16)),1.61,.012,'black',.34,24)
    group('yard')
    for x,y,a in [(-4.5,-23.57,-18),(-6.02,-23.76,-5),(2.67,-21.54,24),(4.12,-20.84,24),(-9.3,17.73,26),(-10.9,17.16,17),(-4.33,17.5,-32),(-2.91,16.63,-23),(6.1,53.38,-18),(4.55,53.87,-15),(24.7,1.36,29)]:
        prop('concrete_road_barrier',x,y,a,1.04,-.081,[1.51,.77,.53]);spill(x,y,None,1.18,17)
    for x,y in [(-3.85,-24.64),(3.69,-20.01),(-6.19,-6.19),(6.08,1.21),(-9.13,18.76),(-4.53,18.44),(17.01,57.33),(15.81,58.42),(27.0,5.2)]:
        prop('barrel_03',x,y,u(0,360),u(.93,1.07),-.04,[.54,.87,.54]);prop('dry_branches_medium_01',x+.24,y-.41,u(0,360),1.,-.035)
    for x,y,a in [(3.12,-22.64,18),(-8.69,18.88,26),(-5.53,18.77,5),(16.84,58.61,-12)]:
        prop('old_military_crate',x,y,a,.89,-.04,[1.29,.27,.61])
    for x,y in [(-4.51,-25.54),(2.57,-23.43),(-7.9,17.85),(16.72,57.97),(16.9,59.18),(-4.75,16.67)]:prop('metal_jerrycan',x,y,u(-45,175),1.06,-.019)
    for x,y in [(-5.23,-24.7),(-3.22,-23.99),(-7.82,17.1),(3.75,-23.4),(16.62,56.35)]:prop('old_tyre',x,y,u(-90,90),1.,.07,rx=u(83,94))
    for x,y in [(-14.4,31),(-12.41,34.37),(-8.3,34),(3.7,36.32),(-19.7,40.32),(8.65,61.3),(-3.6,-26),(2,9),(4.3,18),(-3.4,24.89)]:prop('dry_branches_medium_01',x,y,u(-175,175),u(1.03,1.52),-.04)
    # Roofless ambulance post beyond the choir. North/south doors open onto separate paths.
    district.block(-11.57,-.72,8.8,8.61,.068,2,.92,'brick',prop)
    district.block(11.64,6.27,7.83,9.01,-.09,3,.91,'peel',prop)
    district.block(-5.42,52.7,7.15,5.15,.01,1,1.13,'brick2',prop)
    mark('邮政所遗址',(-11.57,-.72),6);mark('河堤公寓',(11.64,6.27),7);mark('旧救护站',(-5.42,52.7),5)
    shot('post_office',(-4.39,-9.68,1.56),(-11.2,-1.82,2.79),57)
    shot('wharf_flats',(1.53,-2.61,1.64),(10.41,6.82,4.26),60)
    shot('sorting_room',(-11.61,-3.83,1.63),(-14.22,1.38,1.55),63)
    shot('postal_arcade',(-10.42,-11.53,1.58),(-11.57,-4.86,2.75),61)
    shot('fallen_corner',(3.67,5.18,1.59),(10.41,3.12,3.54),63)
    shot('village_lane',(23.85,29.95,1.83),(18.77,36.91,2.43),61)
    shot('aid_post',(-9.62,47.42,2.00),(-4.62,51.88,1.66),55)
