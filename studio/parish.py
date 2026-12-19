"""Masonry, burial court, nave fittings and the west gate. All dimensions in m."""
from kit import *
from land import ground
from floodplain import spill
from erosion import pierce, fissure, creeper, skin
import transept
from random import Random
r=Random(41409); u=r.uniform; choice=r.choice
bone=(.78,.71,.62); dark=(.34,.29,.24); red=(.63,.47,.35); metal=(.39,.35,.31)

def arch_sash(F,x,y,z,w,h,broken=0):
    rad=w*.5; spring=z+h-rad
    for j in [-1,0,1]:
        a=x+.25*w*j
        if j==broken:continue
        F.box(a,y,(z+spring)/2,.038,.056,spring-z,'iron',metal)
    for v in [spring,z+(spring-z)*.46]:F.box(x,y,v,w,.065,.052,'iron',metal)
    for i in range(1,6):
        a=i*pi/6
        if i==broken+3:continue
        F.beam((x,y,spring),(x+cos(a)*rad,y,spring+sin(a)*rad),.028,.035,'iron',metal)
    for j in [-1,1]:F.box(x+j*rad,y,(z+spring)/2,.067,.091,spring-z,'timber',(.43,.36,.31))
    F.box(x,y-.18,z-.062,w+.31,.57,.13,'stone',bone)
    F.box(x,y-.15,z-.17,w+.21,.51,.084,'brick2',red)

def cornice(F,span,y,z,missing=()):
    for i in range(ceil(span/.31)):
        x=-span/2+.145+i*.31
        if any(x>a and x<b for a,b in missing):continue
        if r.random()>.16:F.box(x,y,z-.156,.138,.24,u(.13,.26),'brick2',mul(red,u(.75,1.18)))
        F.box(x,y,z,.308,.275,.124,'peel',mul(bone,u(.78,1.09)))
        if r.random()>.052:F.box(x,y-.029,z+.104,.309,.32,.087,'stone',mul(bone,u(.65,1.09)))

def longwalls(S,N):
    for wall,sgn,xs in [(S,1,[-1.65,2.14,5.39]),(N,-1,[-4.78,-1.72,1.83,5.0])]:
        holes=[arch(x,1.19,1.41,2.92,.705) for x in xs]
        if sgn==1:holes.append(arch(-4.4,-.49,1.95,3.75,.975))
        if sgn==1:
            pr=[(-7.7,6.37),(-5.84,6.29),(-3.5,6.38),(-1.66,6.26),(-.92,6.18),(-.12,5.85),(.28,5.03),(.8,3.35),(1.39,2.72),(1.56,1.26),(2.27,.61),(2.76,1.26),(3.36,2.46),(4.06,3.69),(4.54,5.02),(4.86,6.19),(6.48,6.34),(7.7,6.42)]
        else:
            pr=[(-7.7,6.36),(-5.4,6.37),(-3.23,6.23),(-2.38,5.94),(-1.26,4.98),(-.81,3.92),(-.27,3.61),(.61,4.09),(1.14,5.20),(1.77,5.37),(2.21,6.16),(3.67,6.39),(7.7,6.33)]
        def edge(x):return float(np.interp(x,*zip(*pr)))
        masonry=pierce(wall,pr,.62,holes,'brick',(.81,.73,.61),'peel',rough=.103)
        for start,end in ([((.36,5.1),(-.91,3.02)),((4.31,4.64),(6.27,2.1)),((-4.75,3.54),(-6.04,5.97)),((-2.36,1.25),(-2.85,.2))] if sgn==1 else [((-2.23,5.88),(-3.32,3.01)),((.25,4.13),(.98,1.04))]):fissure(wall,masonry,.62,start,end,.026)
        # Remnants of a green-grey splashboard in the nave, eroded to plaster.
        skin(wall,masonry,Polygon([(-7.62,.03),(7.62,.03)]+[(i*.2,1.03+.125*sin(i*.5)+.056*sin(i*2.3)) for i in range(38,-39,-1)]),.62,'lime',(.38,.43,.38),interior=True)
        for i,x in enumerate(xs):
            broken=(i==1 and sgn==1)
            if not broken:archband(wall,x,-.341,1.18,1.41,2.92,.183,.222,'stone',bone,blocks=True)
            if not broken:
                arch_sash(wall,x,-.044,1.19,1.41,2.92,(i%3)-1)
                archband(wall,x,.34,1.18,1.41,2.92,.155,.16,'lime',bone,blocks=True,gaps=[(i*3,i*3+3)])
                if i==0:
                    for j in [-1,1]:wall.beam((x-.8,-.49,1.37+j*.26),(x+.82,-.49,1.69+j*.25),.066,.155,'timber',(.51,.43,.35))
            else:
                wall.box(x-.59,-.36,1.108,.66,.47,.132,'peel',bone)
                wall.beam((x-.7,-.295,1.19),(x+.46,-.41,2.41),.063,.079,'plank',dark)
        cornice(wall,15.36,-.391,6.04,[(-.75,4.84)] if sgn==1 else [(-2.61,2.52)])
        for x in ([-7.37,-3.04,.19,4.02,7.38] if sgn==1 else [-7.37,-3.28,.15,3.43,7.38]):
            v=edge(x)-.36
            wall.box(x,0,v*.5,.41,.94,v,'brick2',(.72,.55,.42),True)
            for z,w,d in [(.19,.66,1.09),(.45,.55,1.01),(v-.24,.51,.96),(v-.06,.62,1.05)]:wall.box(x,0,z,w,d,.16,'peel',bone)
            for j in range(6):wall.box(x,-.532,.27+j*.244,.39,.15,.215,'stone',mul(bone,u(.67,1.04)))
        for j in range(36):
            x=u(-7.42,7.42);v=u(4.6,5.74)
            if v+.14>edge(x):continue
            wall.box(x,-.316,v,.254,.058,.076,'brick2',mul(red,u(.65,1.05)))
    archband(S,-4.4,-.375,.015,1.95,3.245,.254,.39,'peel',bone,blocks=True)
    archband(S,-4.4,-.458,.015,2.51,3.52,.131,.30,'brick2',red,blocks=True,gaps=[(4,7)])
    for k in [-1,1]:
        S.box(-4.4+1.19*k,-.53,2.26,.44,.36,.17,'stone',bone)
        S.box(-4.4+1.19*k,-.53,.29,.46,.37,.48,'stone',bone)
    door=Frame(S.p(-5.34,-.47,.05),a=-1.24)
    for i in range(5):door.box(.061+i*.127,0,1.16,.123,.08,2.39-u(0,.16),'timber',mul((.41,.34,.29),u(.8,1.28)))
    for h in [.39,1.83]:door.box(.32,-.05,h,.64,.06,.12,'iron',dark)
    door.beam((.04,-.057,.47),(.6,-.057,1.72),.04,.1,'plank',dark)
    for h in [.5,.61,.67]:S.box(-4.4,-.376,h+3.25,1.4,.19,.05,'stone',bone)
    for x in [-6.55,6.86]:
        S.rod((x,-.55,.3),(x,-.55,6.28),.056,'tarnish',metal,n=8)
        for h in [.89,2.65,5.23]:S.box(x,-.448,h,.18,.35,.069,'iron',dark)

def pews(cx,cy,z):
    # East-facing benches leave two aisles and the west entry clear.
    group('inside')
    floor=z+.77
    for side in [-1,1]:
        for i in range(5):
            x=-9.46+1.68*i; y=cy+side*3.04
            if (i,side) in [(2,-1),(3,-1),(4,1),(2,1)]:continue
            tilt=0.;angle=u(-.06,.04)
            if side==-1 and i==1:tilt=-1.40;angle=-.36;y+=.26
            if side==-1 and i==4:tilt=.24;angle=-.26;y+=.11
            if side==1 and i==3:angle=.41;y+=.24
            if side==1 and i==0:angle=-.156
            F=Frame((x,y,floor+.20*abs(sin(tilt))),a=angle,b=tilt)
            for j in range(3):F.box(-.14+j*.139,0,.424,.132,2.61,.073,'timber',mul((.47,.35,.25),u(.75,1.18)))
            for dy in [-1.18,1.18]:
                F.box(0,dy,.31,.44,.091,.62,'timber',dark,True)
                F.box(-.18,dy,.57,.112,.122,.82,'timber',dark)
                F.box(.006,dy,.69,.52,.128,.075,'timber',dark)
            for j in range(3):F.box(-.182,0,.61+j*.143,.065,2.59,.128,'plank',(.41,.35,.27))
            F.box(-.184,0,.984,.101,2.71,.066,'timber',dark)
            F.box(0,0,.22,.101,2.5,.094,'timber',dark,True)
    transept.remains(cx,cy,z)
    group('inside')
    # A wheeled brass corona hangs from the surviving king-post and holds the last wax stubs.
    for cx0,cy0,base,rad in [(-6.67,cy,4.36,.75),(-9.55,cy,5.63,.55)]:
        tube((cx0,cy0,base+1.2),(cx0,cy0,z+6.71),.018,'iron',dark,6)
        for i in range(16):
            a=i*tau/16;b=a+tau/16
            def edge(t,dz=0):return (cx0+cos(t)*rad,cy0+sin(t)*rad,base+dz)
            beam(edge(a),edge(b),.055,.088,'tarnish',(.57,.41,.22))
            if i%2==0:tube(edge(a),edge(a,u(.14,.29)),.023,'lime',bone,n=6)
            if i%4==0:wire(edge(a),(cx0,cy0,base+1.26),.067,.009,'iron',.37,8)
    # Small, local flames at the altar, real wax and brass bases.
    from patina import votives
    votives(z, floor)
    add_light((.24,40.29,z+2.14),(1.,.45,.12),1.34,3.,True)
    # An inner archivolt, small pilasters and the remains of painted gold trim.
    F=Frame((.89,cy,z+.7),a=-pi/2)
    for j in range(3):archband(F,0,-.078-j*.064,.02,3.41+j*.26,4.22+j*.13,.115,.15,'peel' if j!=1 else 'brick2',bone,blocks=True,gaps=[(4,6)] if j==2 else None)
    for j in [-1,1]:
        F.box(2.12*j,-.34,1.94,.28,.33,3.86,'peel',bone,True)
        for k in [.23,.5,3.51,3.77]:F.box(2.12*j,-.34,k,.43,.46,.16,'stone',bone)
        archband(F,3.4*j,-.155,.58,1.43,2.99,.142,.189,'peel',bone,blocks=True)
    for z0 in [4.96,5.21]:F.box(0,-.055,z0,9.3,.22,.122,'stone',bone)
    for j in range(-14,15):F.box(.31*j,-.151,5.07,.13,.18,.19,'brick2',red)
    group('chapel')

def belfry(tx,ty,z):
    for i in range(4):
        a=i*pi*.5;F=Frame((tx+sin(a)*2.39,ty-cos(a)*2.39,z),a=a)
        for v in [4.68,6.87,10.94]:
            F.box(0,-.27,v-.13,5.46,.23,.161,'brick2',red)
            cornice(F,5.5,-.38,v,[(.3,1.41)] if i==1 else [])
        if i!=1:
            archband(F,0,-.34,4.99,1.13,1.35,.094,.15,'peel',bone,blocks=True)
            F.box(0,-.346,5.6,.082,.093,1.09,'iron',dark);F.box(0,-.346,5.79,.62,.093,.077,'iron',dark)
        for dx in [-2.,2.]:
            for j in range(10):F.box(dx,-.312,.9+j*.36,.44,.38,.269,'peel',mul(bone,u(.77,1.04)))
    # An octagonal drum seats the cupola on the masonry. A bell is still suspended inside.
    lathe(tx,ty,[(z+10.96,3.57),(z+11.38,2.14),(z+11.76,1.98),(z+11.9,1.89)],'tin',.54,8)
    lathe(tx,ty,[(z+11.74,1.94),(z+12.03,2.19),(z+12.48,2.33),(z+13.15,1.96),(z+13.91,.92),(z+14.68,.31),(z+14.89,.24)],'tarnish',(.29,.36,.32),n=32,missing=lambda i,j:(j in [1,2,3] and i in [17,18,19,20]))
    for i in range(16):
        a=i*pi/8; pts=[(tx+cos(a)*d,ty+sin(a)*d,z+h) for h,d in [(11.78,1.98),(12.5,2.36),(13.2,1.99),(13.94,.94),(14.75,.27)]]
        for p,q in zip(pts,pts[1:]):beam(p,q,.057,.084,'tarnish',(.33,.34,.27))
    beam((tx,ty,z+14.66),(tx+.13,ty,z+16.98),.083,.081,'iron',dark)
    for v,w in [(16.16,.68),(15.68,.41)]:beam((tx-w,ty,z+v+.067),(tx+w,ty,z+v-.067),.068,.072,'iron',dark)
    beam((tx-2.38,ty,z+10.18),(tx+2.38,ty,z+10.18),.36,.35,'timber',dark)
    lathe(tx,ty,[(z+8.13,.81),(z+8.26,.81),(z+8.41,.69),(z+9.61,.47),(z+9.77,.26),(z+10.1,.14)],'tarnish',(.42,.36,.23),n=24)
    tube((tx,ty,z+7.87),(tx,ty,z+9.2),.085,'iron',.25)
    wire((tx-.67,ty,z+8.17),(tx-1.58,ty-.36,z+.8),.34,.021,'timber',.44,17)

def boundary(F):
    # Blown-out springings stay keyed into the gate piers. Fallen voussoirs lie below.
    archband(F,0,0,.42,8.15,4.23,.56,.8,'brick2',red,curve=3.32,steps=30,blocks=True,gaps=[(6,21)])
    for side in [-1,1]:
        x=side*4.48
        for z,w,d in [(1.05,1.23,1.06),(3.61,1.22,1.19),(4.29,1.42,1.26)]:F.box(x,0,z,w,d,.13,'peel',bone)
        for j in range(8):
            F.box(x+side*.42,-.492,1.28+j*.292,.237,.156,.19,'brick2',mul(red,u(.67,1.1)))
        F.box(x,-.55,2.42,.56,.1,1.52,'peel',bone)
        for j in range(5):F.box(x,-.62,2.09+.135*j,.36,.048,.033,'iron',dark)
        for j in range(4):F.box(x+u(-.42,.42),u(-.4,.4),4.42,.31,.18,.107,'brick2',red)
        for i in range(12):
            px=F.p(x-side*u(.4,1.71),u(-.94,.71),.0); sz=u(.23,.58)
            box((px[0],px[1],ground(px[0],px[1])+sz*.22),(sz,sz*.65,sz*.48),'peel',bone,a=u(0,tau),b=u(-.36,.36))
    # Twisted remains of two hinged iron gates. Top and bottom chords tie the bars together.
    for side in [-1,1]:
        G=Frame(F.p(side*3.96,-.48,.0),a=1.81 if side==1 else -.39)
        for i in range(10):
            x=.158*i
            G.box(x,0,1.32+.079*sin(i*.51),.041,.042,2.45-.058*i,'iron',metal)
        for z in [.39,1.98]:G.beam((-.08,0,z),(1.5,0,z-.16),.071,.083,'iron',metal)
        G.beam((0,0,.4),(1.48,0,1.81),.051,.051,'iron',metal)
    wire(F.p(-4.48,0,4.47),F.p(4.48,.2,4.36),1.09,.018,'iron',dark,25)
