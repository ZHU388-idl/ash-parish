"""Ash Parish: walkable roadside settlement, collapsed church and drowned rail approach.

All coordinates are metre-space in the survey frame: x east, y north, z elevation.
The central road, church mound and low-water shoreline are authored in land.py.
"""
from kit import *
import land, parish, streets, district
import math
import random
import numpy as np
from shapely.geometry import Polygon


def ground(x,y): return land.ground(x,y)
def base_frame(x,y,angle=0): return Frame((x,y,ground(x,y)),a=angle)
def tint(v,k): return (v[0]*k,v[1]*k,v[2]*k)
def floor_slab(x,y,w,d,z,material='tile',tone=(.72,.68,.58),angle=0,collision=False):
    box((x,y,z),(w,d,.20),material,tone,collision,a=angle)

def broken_wall(F,w,h,depth,material='brick',tone=(.72,.66,.56),damage=.28,low=-.38,holes=(),collision=True,back=None):
    return ragwall(F,w,h,depth,material,tone,ruin=damage,low=low,cut=holes,col=collision,back=back)

def arch_trim(F,x,y,z,w,h,t=.13,d=.20,material='stone',tone=(.78,.73,.63),curve=None):
    archband(F,x,y,z,w,h,t,d,material,tone,curve=curve,blocks=True)


def doorway_foundation(cx,cy,w,d,z,h,entry_x,entry_width,front_y,material,tone):
    """Keep the church plinth solid except for a short, aligned south entry notch."""
    x0,x1=cx-w/2,cx+w/2
    y0,y1=cy-d/2,cy+d/2
    gx0,gx1=cx+entry_x-entry_width/2,cx+entry_x+entry_width/2
    left_w=gx0-x0; right_w=x1-gx1
    if left_w>0.05:
        box(((x0+gx0)/2,cy,z),(left_w,d,h),material,tone,True)
    if right_w>0.05:
        box(((gx1+x1)/2,cy,z),(right_w,d,h),material,tone,True)
    rear_d=y1-front_y
    if rear_d>0.05:
        box(((gx0+gx1)/2,(front_y+y1)/2,z),(entry_width,rear_d,h),material,tone,True)


def church_entry_ramp(cx,cy,z,front_y,local_x=-4.4,width=2.70):
    """A worn stone causeway rises continuously from the churchyard to the nave floor."""
    x=cx+local_x
    y0=front_y-2.05; y1=front_y
    z0=ground(x,y0)+.012; z1=z+.77
    half=width/2-.15
    x0,x1=x-half,x+half
    face([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],'stone',(.67,.62,.53),True)
    # Exposed brick-and-mortar edges make the sloped fill read as masonry, not a hidden ramp.
    face([(x0,y0,z0-.16),(x0,y0,z0),(x0,y1,z1),(x0,y1,z1-.16)],'brick2',(.55,.48,.40),False)
    face([(x1,y0,z0),(x1,y0,z0-.16),(x1,y1,z1-.16),(x1,y1,z1)],'stone',(.58,.53,.45),False)
    # Uneven flagstone panels interrupt the ramp into hand-laid, traversable treads.
    run=y1-y0; panel_count=5; joint=.045
    panel_len=(run-(panel_count+1)*joint)/panel_count
    for row in range(panel_count):
        ya=y0+joint+row*(panel_len+joint); yb=ya+panel_len
        za=z0+(z1-z0)*(ya-y0)/run+.018
        zb=z0+(z1-z0)*(yb-y0)/run+.018
        offset=.045 if row%2 else 0.0
        split=x+offset
        for xa,xb in ((x0+.055,split-.025),(split+.025,x1-.055)):
            tone=pick([(.61,.57,.49),(.73,.67,.56),(.55,.51,.44),(.67,.61,.51)])
            face([(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb)],'tile',tone,False)


def church():
    """An east-facing brick parish church with a cracked bell tower and exposed nave."""
    group('chapel')
    cx,cy=-6.5,40.5; z=ground(cx,cy)
    L,W=15.4,10.2; eave=6.4; ridge=10.3
    # A tall, layered plinth remains intact around the doorway, with a real cut-through at the south nave.
    front_y=cy-W/2
    doorway_foundation(cx,cy,L+1.35,W+1.30,z+.08,.72,-4.4,2.70,front_y,'stone',(.70,.66,.56))
    doorway_foundation(cx,cy,L+.35,W+.38,z+.50,.20,-4.4,2.70,front_y,'lime',(.76,.71,.62))
    # Chapel floor. A broken checker of old flagstones keeps the interior walkable.
    floor_slab(cx,cy,L,W,z+.67,'tile',(.60,.56,.48),collision=True)
    church_entry_ramp(cx,cy,z,front_y)
    south=Frame((cx,cy-W/2,z+.70))
    north=Frame((cx,cy+W/2,z+.70),a=math.pi)
    parish.longwalls(south,north)
    # Gabled west and east walls with upper surviving courses.
    gable=Polygon([(-W/2,-.35),(W/2,-.35),(W/2,eave),(0,ridge),(-W/2,eave)])
    west=Frame((cx-L/2,cy,z+.70),a=math.pi/2)
    east=Frame((cx+L/2,cy,z+.70),a=-math.pi/2)
    for F,side in ((west,'west'),(east,'east')):
        shape=gable
        if side=='west': shape=shape.difference(arch(0,.02,2.0,3.45,.98))
        else:
            shape=shape.difference(arch(0,.02,3.0,4.0,1.50)).difference(Point(0,7.21).buffer(1.139,quad_segs=18))
            parish.transept.choir(F,shape)
        extrude(F,shape,.60,'brick',(.78,.69,.57),True,edge='brick2',back='stone')
        for yy in [-4.45,-2.7,2.7,4.45]:
            F.box(yy,0,3.10,.34,.78,6.2,'brick2',(.63,.56,.46),True)
    arch_trim(west,0,-.34,.02,2.0,3.45,.19,.30,'stone',(.72,.67,.57),.98)
    arch_trim(east,0,-.34,.02,3.0,4.0,.20,.30,'stone',(.73,.67,.56),1.50)
    # Round apse at the altar end, patched by limewash and opened to the weather.
    ex=cx+L/2; ey=cy; r=3.35; az=z+.68
    # A walkable fan of flagstones continues through the newly cut east arch into the apse.
    for i in range(24):
        a=-math.pi/2+i*math.pi/24; b=-math.pi/2+(i+1)*math.pi/24
        p0=(ex,ey,z+.68)
        p1=(ex+r*math.cos(a),ey+r*math.sin(a),z+.68)
        p2=(ex+r*math.cos(b),ey+r*math.sin(b),z+.68)
        face([p0,p1,p2],'tile',(.58,.54,.47),True)
    angles=np.linspace(-math.pi/2,math.pi/2,18)
    ri=r-.55
    for i,(a,b) in enumerate(zip(angles[:-1],angles[1:])):
        xa=ex+r*math.cos(a); ya=ey+r*math.sin(a); xb=ex+r*math.cos(b); yb=ey+r*math.sin(b)
        xia=ex+ri*math.cos(a); yia=ey+ri*math.sin(a); xib=ex+ri*math.cos(b); yib=ey+ri*math.sin(b)
        top_a=az+5.4+.32*math.sin(a*2);top_b=az+5.4+.32*math.sin(b*2)
        top_ia=az+5.4+.32*math.sin(a*2);top_ib=az+5.4+.32*math.sin(b*2)
        tone=pick([(.71,.64,.52),(.82,.75,.62),(.55,.48,.39)])
        mat='peel' if i%4==0 else 'brick'
        # Outer masonry and a reverse-wound inner skin give the apse believable thickness and a visible interior.
        face([(xa,ya,az),(xb,yb,az),(xb,yb,top_b),(xa,ya,top_a)],mat,tone,True)
        face([(xia,yia,az),(xia,yia,top_ia),(xib,yib,top_ib),(xib,yib,az)],mat,tone,True)
        face([(xa,ya,top_a),(xb,yb,top_b),(xib,yib,top_ib),(xia,yia,top_ia)],'brick2',(.57,.49,.40),True)
        if i%3==0:
            xa+=.009*cos(a);ya+=.009*sin(a);xb+=.009*cos(b);yb+=.009*sin(b)
            xia-=.009*cos(a);yia-=.009*sin(a);xib-=.009*cos(b);yib-=.009*sin(b)
            face([(xa,ya,az+1.9),(xb,yb,az+1.9),(xb,yb,az+2.55),(xa,ya,az+2.55)],'lime',(.74,.66,.54),False)
            face([(xia,yia,az+1.9),(xia,yia,az+2.55),(xib,yib,az+2.55),(xib,yib,az+1.9)],'lime',(.68,.60,.50),False)
    parish.transept.roof(cx,cy,z)
    # Stone altar, candle stubs and a faded, hand-painted devotional panel.
    # A compact stone altar leaves clear passage on both sides into the apse.
    box((ex-.76,cy,z+1.08),(.96,1.20,.86),'stone',(.62,.57,.49),True)
    box((ex-.76,cy,z+1.57),(1.12,1.42,.14),'lime',(.73,.66,.54),False)
    # The weathered icon sits on the inner face of the curved apse, backed by a battered painted panel.
    F=Frame((ex+r-.67,cy,az+.1),a=-math.pi/2)
    F.box(0,0,3.48,2.20,.08,3.35,'timber',(.34,.27,.20),False)
    F.box(0,-.055,3.48,1.92,.025,3.05,'red',(.47,.31,.23),False)
    parish.pews(cx,cy,z)
    # The bell tower is structurally legible, but the roof has been torn open.
    tx=cx-L/2-2.25; ty=cy; tz=ground(tx,ty)
    tz=z
    doorway_foundation(tx,ty,5.65,5.80,tz+.22,.85,0,2.47,ty-2.49,'stone',(.66,.61,.52))
    box((tx,ty,tz+.68),(4.85,4.98,.18),'brick2',(.72,.64,.53),True)
    church_entry_ramp(tx,ty,tz,ty-2.49,0,2.46)
    doorpoly=arch(0,-.48,1.92,3.91,.94)
    for F,is_south in [(Frame((tx,ty-2.38,tz+.77),a=0),True),(Frame((tx,ty+2.38,tz+.77),a=math.pi),False)]:
        holes=[doorpoly] if is_south else []
        upper=[arch(-.95,6.85,1.25,2.35,.60),arch(.95,6.85,1.25,2.35,.60)]
        holes+=upper
        broken_wall(F,4.9,10.9,.50,'brick',(.83,.73,.59),.30,-.42,holes,True,'brick2')
        for xx in [-2.05,2.05]:
            F.box(xx,0,4.8,.34,.80,9.4,'stone',(.69,.61,.50),True)
        if is_south:
            arch_trim(F,0,-.29,.03,1.82,3.40,.19,.28,'stone',(.80,.72,.60),.88)
        for xx in [-.95,.95]: arch_trim(F,xx,-.29,6.85,1.25,2.35,.13,.22,'brick2',(.68,.58,.46),.60)
    # Side returns, shaped as ragged slices rather than a clean box.
    for ang,yy in [(math.pi/2,-2.4),(-math.pi/2,2.4)]:
        F=Frame((tx+yy,ty,tz+.77),a=ang)
        holes=[arch(-.7,6.9,1.2,2.30,.58)]
        if yy>0:holes.append(arch(0,-.48,2.07,3.95,1.01))
        broken_wall(F,4.8,10.3,.52,'brick',(.76,.68,.55),.48,-.38,holes,True,'stone')
        arch_trim(F,-.7,-.29,6.9,1.2,2.30,.12,.22,'stone',(.70,.63,.52),.58)
    parish.belfry(tx,ty,tz)
    # A fractured retaining wall, iron cemetery rail, graves and a fallen cross.
    for i in range(11):
        xx=-19.7+i*2.58
        if i in (3,4,7): continue
        F=Frame((xx,26.0,ground(xx,26.0)+.10),a=0)
        broken_wall(F,2.2,1.15,.40,'stone',(.65,.60,.51),.38,-.05,(),True,'brick2')
        beam((xx-.92,26.0,ground(xx,26.0)+1.12),(xx+.92,26.0,ground(xx,26.0)+1.12),.055,.055,'iron',(.34,.30,.25),False)
        for j in [-.68,-.23,.23,.68]:
            beam((xx+j,26.0,ground(xx,26.0)+.82),(xx+j,26.0,ground(xx,26.0)+1.47),.038,.04,'iron',(.35,.31,.25),False)
    parish.transept.cemetery()
    # Displaced graveside paving and the trace of a former processional path.
    for i in range(18):
        yy=28+i*1.45; xx=-14.1+U(-.3,.4)
        g=ground(xx,yy)
        box((xx,yy,g+.013),(U(.5,1.1),U(.65,1.35),.10),'stone',(.68,.62,.51),False,a=U(-.18,.18))
    add_light((cx+1.1,cy,z+3.9),(.96,.63,.30),.85,8.0,True)
    add_light((3.0,cy,z+2.8),(.98,.62,.28),.42,5.5,True)
    mark('灰潮圣堂', (cx,cy),17)
    mark('旧墓园',(-19,39),10)
    mark('钟楼门洞',(tx,ty),7)
    shot('chapel_south',(-8.73,24.21,1.92),(-8.38,40,5.7),61)
    shot('chapel_apse',(8.52,48.94,1.78),(-1.2,39.8,4.3),57)
    shot('gate_approach',(-5.07,9.0,1.84),(-8.4,30.1,4.56),57)
    shot('tower_entry',(-16.45,32.8,2.1),(-16.45,39.8,2.5),58)
    shot('nave_interior',(-12.6,40.52,2.75),(4.32,40.5,4.1),63)
    shot('altar_view',(-4.1,40.5,2.75),(4.32,40.5,4.55),60)
    shot('apse_interior',(1.84,40.5,2.66),(4.32,40.5,4.55),55)
    shot('old_cemetery',(-22.6,32.0,1.66),(-14.0,41.0,4.5),61)


def gate_and_roadside():
    group('gate')
    # Checkpoint is an old parish boundary gate, not a clean fantasy arch.
    gx,gy=-7.4,21.9; z=ground(gx,gy)
    F=Frame((gx,gy,z),a=0)
    for x in [-4.48,4.48]:
        # Squat piers and a layered footing carry a narrower road arch; the center stays walkable.
        box(F.p(x,0,2.03),(1.02,.95,4.06),'brick',(.70,.61,.48),True)
        box(F.p(x,0,.26),(1.28,1.16,.48),'stone',(.62,.58,.50),True)
        box(F.p(x,0,4.07),(1.34,1.18,.24),'stone',(.63,.58,.49),False)
        beam(F.p(x-.43,-.61,4.12),F.p(x+.43,-.61,4.12),.08,.09,'iron',(.30,.28,.24),False)
    parish.boundary(F)
    # road shrine / abandoned notice board to give the approach a human scale.
    bx,by=-1.2,11.3; bz=ground(bx,by)
    box((bx,by,bz+1.0),(1.35,.27,2.0),'timber',(.30,.28,.24),True)
    box((bx,by-.17,bz+1.15),(1.08,.035,1.55),'blue',(.26,.30,.30),False)
    for i in range(6):
        box((bx,by-.20,bz+.65+i*.18),(.82,.025,.022),'lime',(.42,.38,.30),False)
    beam((bx,by-.24,bz+1.8),(bx,by-.24,bz+2.10),.035,.04,'iron',(.31,.29,.24),False)
    add_light((bx,by,bz+2.4),(.87,.52,.24),.35,5.5,True)
    streets.lorry()
    mark('公路检查哨',(-7,22),10)
    mark('被弃卡车',(-14,-17),9)
    shot('south_road',(0,-29,ground(0,-29)+1.61),(-6.75,30,2.71),58)


def riverfront_and_bridge():
    group('depot')
    # Water-line landing sits on the surveyed low bank; wet timbers are dark and uneven.
    px,py=10.3,67.0; pz=ground(px,py)
    # Broken wooden quay oriented north toward the drowned rail line.
    for i in range(5):
        x=px-2.0+i*1.0
        for y in [py-.8,py+1.5,py+4.2]:
            top=max(pz-.12,-1.59)+U(-.08,.05)
            tube((x,y,-2.55),(x,y,top),.13,'bark',(.28,.25,.20),n=10,col=True)
    for j in range(7):
        y=py-.25+j*.78; g=max(ground(px,y),-1.59)+.15
        beam((px-2.4,y,g),(px+2.4,y,g),.14,.16,'plank',(.33,.29,.23),True)
    beam((px-2.5,py+4.9,-1.30),(px+2.5,py+4.9,-1.30),.15,.18,'timber',(.29,.25,.20),True)
    # A stranded skiff, flooded, with only a scorched bow above the water.
    bx,by=17.6,64.6
    for i in range(8):
        t=i/7; x=bx+(t-.5)*4.8; width=.12+1.15*math.sin(t*math.pi)
        box((x,by,-1.27),(0.62,width,.16),'plank',(.30,.27,.22),False,a=.035*math.sin(i))
    for side in [-1,1]:
        for i in range(9):
            t=i/8; x=bx+(t-.5)*4.8; width=1.15*math.sin(t*math.pi)
            z=-1.19+.20*math.sin(t*math.pi)
            beam((x,by+side*width*.50,z),(x,by+side*width*.58,z+.52*math.sin(t*math.pi)),.09,.12,'plank',(.30,.27,.22),False)
    # Waterlogged station shed with a faded blue enamel panel, roof peeled back.
    hx,hy=20.3,58.8; h=ground(hx,hy)
    box((hx,hy,h+.12),(5.8,4.5,.42),'stone',(.56,.52,.45),True)
    hf=Frame((hx,hy,h+.33),a=0)
    broken_wall(Frame((hx,hy-2.05,h+.33),a=0),5.7,3.7,.25,'timber',(.47,.40,.31),.58,-.25,[arch(0,.02,1.25,2.20,.6)],True,'plank')
    broken_wall(Frame((hx,hy+2.05,h+.33),a=math.pi),5.7,3.5,.25,'timber',(.40,.36,.30),.78,-.25,[],True,'brick2')
    for xx in [-2.7,2.7]:
        beam((hx+xx,hy-2.0,h+.50),(hx+xx,hy+2.0,h+.50),.10,.13,'timber',(.34,.29,.23),False)
    # broken light roof over just the rear third
    face([(hx-2.8,hy+.1,h+3.8),(hx+2.7,hy+.1,h+3.8),(hx+2.7,hy+2.0,h+3.15),(hx-2.8,hy+2.0,h+3.15)],'tin',(.53,.43,.31),False)
    box((hx,hy-2.18,h+2.30),(2.5,.07,.55),'blue',(.20,.29,.31),False)
    mark('淹没的站棚',(hx,hy),11)
    from trestle import trestle
    trestle()
    mark('断裂的铁路桥',(31,71),18)
    mark('南岸木栈桥',(10.3,67),10)
    shot('river_edge',(7,49,2.0), (28,72,2.0),66)
    shot('bridge_approach',(7.0,52.0,1.7),(14.5,70.5,1.0),65)
    shot('bridge_deck',(22.0,71.4,2.4),(39.5,71.4,3.1),65)
    shot('road_lookback',(0.0,-29.0,1.9),(0.0,-55.0,1.2),65)


plots=[]
def outbuildings():
    # Distinct houses along the surveyed roads, kept off the wheel ruts.
    plan=[
      (-27.5,-7.2,7.2,5.4,3.5,.56,.05,'brick'),(-17.4,-9.8,6.1,5.3,3.2,.73,-.08,'timber'),
      (16.0,-11.2,7.0,5.8,3.5,.47,.03,'brick'),(25.7,-4.0,6.0,5.5,3.4,.63,.11,'brick'),
      (-33.3,11.5,6.1,5.0,3.0,.80,.28,'timber'),(-24.9,17.6,5.8,5.5,3.2,.58,.02,'brick'),
      (19.4,12.5,6.7,5.4,3.3,.52,-.08,'brick'),(28.8,18.4,7.4,5.4,3.6,.70,.12,'brick'),
      (-29.0,40.8,6.2,5.3,3.4,.70,.10,'brick'),(20.0,37.0,7.4,5.8,3.45,.43,-.12,'brick'),
      (31.4,35.7,6.8,5.0,3.1,.76,.08,'timber'),(42.6,42.8,5.7,5.2,3.25,.68,-.18,'brick'),
      (35.4,53.4,6.4,5.5,3.2,.72,.12,'timber'),(-37.2,51.5,6.8,5.3,3.4,.78,-.15,'brick'),
    ]
    plots.extend((x,y,w,d) for x,y,w,d,*_ in plan)
    for i,(x,y,w,d,h,r,a,m) in enumerate(plan): district.cottage(x,y,w,d,h,r,a,m,i)
    # A larger roofless grain store provides the eastern vertical counterweight.
    group('depot')
    sx,sy=33.2,3.3; z=ground(sx,sy)
    box((sx,sy,z+.20),(11.5,8.1,.50),'stone',(.60,.56,.49),True,a=.08)
    import mill
    mill.shell(sx,sy,z+.45)
    platform_center=(sx-1.8,sy+1.95,z+.78)
    box(platform_center,(4.8,1.7,.18),'plank',(.31,.27,.21),True)
    # Four legible posts carry the dock instead of leaving it floating; the west-east floor aisle stays open.
    for dx in [-3.9,-.15]:
        for dy in [1.22,2.68]:
            beam((sx+dx,sy+dy,z+.47),(sx+dx,sy+dy,z+.68),.14,.14,'timber',(.31,.27,.21),True)
    for yy in [1.18,2.70]:
        beam((sx-4.05,sy+yy,z+.60),(sx+.55,sy+yy,z+.60),.12,.16,'timber',(.30,.26,.20),False)
    # A broad, low boarding ramp connects the north opening to the platform without crossing the through-aisle.
    rx=sx-2.6; y_outer=sy+5.4; y_inner=sy+2.68
    rz_outer=ground(rx,y_outer)+.03; rz_inner=z+.88
    ramp=[(rx-.52,y_outer,rz_outer),(rx-.52,y_inner,rz_inner),(rx+.52,y_inner,rz_inner),(rx+.52,y_outer,rz_outer)]
    face(ramp,'plank',(.34,.29,.22),True)
    for side in [-1,1]:
        beam((rx+side*.58,y_outer,rz_outer+.05),(rx+side*.58,y_inner,rz_inner+.05),.09,.13,'timber',(.28,.24,.19),True)
    # Both side doors get low rubble aprons so the raised stone sill is actually walkable.
    for outer_x,inner_x in [(sx-7.0,sx-5.75),(sx+7.0,sx+5.75)]:
        lo=ground(outer_x,sy)+.02; hi=z+.45
        ramp=[(outer_x,sy-.72,lo),(inner_x,sy-.72,hi),(inner_x,sy+.72,hi),(outer_x,sy+.72,lo)]
        if inner_x < outer_x: ramp.reverse()
        face(ramp,'stone',(.52,.48,.40),True)
    mill.contents(sx,sy,z+.45,streets.prop)
    mark('粮仓残垣',(sx,sy),14)
    shot('granary_shell',(20.2,-.42,1.88),(33.2,3.3,4.35),59)


def vegetation_and_debris():
    # Seeded layout: keep the main route and church approach readable.
    rng=random.Random(77103)
    # A slack, half-dead telegraph line adds a human-scale layer above the roofline.
    group('infrastructure')
    pole_sites=[(-41,-15,8.7,.18),(-43,0,8.2,-.12),(-44,15,8.5,.16),(-43,30,8.9,-.18),(-41,45,8.3,.12),(-39,60,8.6,-.10)]
    previous=[]
    for px,py,height,lean in pole_sites:
        gz=ground(px,py);topx=px+lean;topz=gz+height
        tube((px,py,gz),(topx,py,topz),.16,'bark',(.36,.31,.25),n=10,r2=.10,col=True)
        beam((topx-1.05,py,topz-.30),(topx+1.05,py,topz-.30),.10,.12,'timber',(.34,.29,.23),False)
        anchors=[]
        for side in [-1,1]:
            ax=topx+side*.78
            box((ax,py,topz-.13),(.19,.18,.20),'blue',(.31,.33,.31),False)
            anchors.append((ax,py,topz-.10))
        if previous:
            for wire_index in range(2):
                wire(previous[wire_index],anchors[wire_index],.72,.014,'iron',(.22,.22,.20),15)
        previous=anchors
    from floodplain import landscape
    landscape()


def model():
    church()
    gate_and_roadside()
    riverfront_and_bridge()
    outbuildings()
    streets.infrastructure()
    vegetation_and_debris()
    from overgrowth import weathered_gardens
    weathered_gardens()
    # Scanned root fans hug the exposed high side only; do not repeat a skirt on every tree.
    for x,y,angle,scale,dz in [(6.28,-22.48,123,1.12,-.022),(-6.67,-24,-67,.91,-.026),(-18.95,28.6,21,1.16,-.033),(5.1,59.5,-43,1.08,-.018),(4.59,13.,74,.94,-.021)]:
        streets.prop('pine_roots',x,y,angle,scale,dz+.028)
    for kind,x,y,angle,size in [('01',-4.48,-21.89,56,.87),('02',7.47,-24.67,180,1.31),('01',-16.65,29.04,-38,1.25),('02',4.85,46.29,22,.97),('01',10.91,56.8,98,1.08),('02',17.53,24.96,-81,1.15)]:
        streets.prop('tree_stump_'+kind,x,y,angle,size,-.023,[.53,.25,.49])
    info('settlement geometry',len(meshes),'batches',sum(len(m.f)//3 for m in meshes.values()),'triangles','collider',len(coll)//9)



