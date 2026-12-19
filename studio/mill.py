"""Farmers' cooperative 04. A split grain elevator, damaged loft and fallen roof.
The line between loading doors is left clear; failed machinery and piles are solid.
"""
from erosion import *
from district import residue, window

def shell(cx,cy,z):
    r=Random(37122);group('depot');B=Frame((cx,cy,z))
    west=Frame(B.p(-4.9,0),-pi/2);east=Frame(B.p(4.9,0),pi/2)
    south=Frame(B.p(0,-3.65));north=Frame(B.p(0,3.65),pi)
    for i,F in enumerate((west,east)):
        pts=([(-3.65,7.05),(-2.73,7.63),(-1.54,8.31),(-.4,9.1),(.13,9.16),(1.28,8.54),(1.79,7.56),(2.34,7.28),(3.1,6.05),(3.65,5.7)] if not i else [(-3.65,1.37),(-2.7,2.24),(-2.32,3.31),(-1.63,4.25),(-.92,4.61),(.04,4.52),(1.02,5.12),(1.67,6.57),(2.48,6.82),(3.64,6.78)])
        holes=[arch(0,-.48,2.18,4.29,1.09)]
        if not i:holes.extend([arch(x,5.13,1.13,1.94,.54) for x in [-1.29,1.29]])
        wall=pierce(F,pts,.45,holes,'brick',(.72,.601,.467),'peel',rough=.135)
        residue(F,wall,.45,7.3,7.72,r)
        for side in [-1,1]:
            archband(F,0,.236*side,.0,2.18,3.81,.18,.26,'stone',LIME,blocks=True)
            for dx in [-1.42,1.42]:F.box(dx,side*.23,1.97,.19,.21,3.89,'brick2',CLAY)
        if not i:
            for xx in [-1.29,1.29]:
                archband(F,xx,-.265,5.13,1.13,1.94,.131,.215,'brick2',CLAY,steps=16,blocks=True)
                F.box(xx,-.241,5.03,1.44,.477,.112,'stone',LIME)
                for a in range(7):
                    if a not in [2,3] or xx<0:F.box(xx,-.088,5.28+a*.21,1.15,.114,.136,'timber',OAK)
            F.box(0,-.407,4.47,3.64,.149,.704,'tarnish',IRON)
            F.plane(0,-.485,4.47,3.56,.67,'store_enamel')
            for xx in [-2.97,2.91]:
                F.box(xx,-.092,2.74,.488,.639,5.82,'brick2',CLAY)
                F.box(xx,-.151,5.49,.708,.714,.158,'peel',LIME)
                for j in range(5):F.box(xx,-.438,.29+.271*j,.539,.117,.218,'stone',LIME)
            for dx,h in [(2.91,4.29),(-1.33,1.72)]:creeper(F,dx,-.47,5.02,h,1.31,8)
            fissure(F,wall,.45,(1.81,7.38),(2.54,1.29),.032)
            # East leaf is gone. One warped barn door survives folded against the west reveal.
            G=Frame(F.p(1.14,-.436,.019),-pi/2-.34)
            for j in range(8):G.box(.08+j*.154,0,1.41,.146,.098,2.76-r.uniform(.02,.21),'timber',mul(OAK,r.uniform(.7,1.26)))
            for h in [.24,2.37]:G.box(.61,-.065,h,1.32,.063,.107,'iron',IRON)
            G.beam((0,-.076,2.37),(1.24,-.076,.23),.062,.123,'timber',CHAR)
        else:fissure(F,wall,.45,(.07,4.56),(-1.64,2.38),.026)
    for i,F in enumerate([south,north]):
        pts=([(-5.,5.7),(-4.27,6.67),(-3.54,6.94),(-2.44,6.47),(-1.82,5.05),(-1.17,4.66),(-.49,2.86),(.1,2.3),(.94,1.55),(1.78,.71),(2.54,.39),(3.56,.81),(4.15,1.15),(5.,1.37)] if not i else [(-5.,6.76),(-4.71,6.51),(-3.11,6.14),(-2.17,5.38),(-1.31,5.76),(-.36,6.66),(.11,6.88),(1.56,6.92),(3.56,7.03),(5.,7.05)])
        holes=[arch(-2.78,1.09,1.37,2.07,.659)]
        if i:holes += [rect(1.77,.34,3.43,3.51)]
        wall=pierce(F,pts,.44,holes,'brick',(.77,.663,.54),'stone',rough=.169)
        residue(F,wall,.44,9.96,6.77,r)
        for k in [-4.68,-1.52,1.52,4.68]:
            top=np.interp(k,*zip(*pts))-.15
            F.box(k,0,top/2,.519,.739,top,'brick2',(.62,.454,.341),True)
            F.box(k,0,top,.61,.84,.157,'peel',LIME)
        archband(F,-2.78,-.224,1.09,1.37,2.07,.124,.236,'stone',LIME,blocks=True)
        F.box(-2.78,-.284,1.04,1.75,.48,.126,'stone',LIME)
        for j in [-1,0,1]:F.box(-2.78+.34*j,-.07,1.99,.043,.046,1.76,'iron',IRON)
        if i:
            F.box(2.6,0,3.71,2.16,.52,.29,'timber',OAK)
            creeper(F,-2.31,-.38,5.51,3.58,1.76,8)
        else:fissure(F,wall,.44,(-1.28,4.71),(-2.07,.91),.035)
    # A corrugated ridge survives over the hoist. The east valley fell in, taking the loft with it.
    for s in [-1,1]:
        for j in range(14):
            t=j/14;tt=(j+1)/14;end=(-1.58-.67*t if s<0 else .16+.77*t)+r.uniform(-.31,.36)
            def pt(x,v):return B.p(x,3.89*s*v,9.22-2.31*v-.29*max(0,x+2)*v-.12*sin(pi*v))
            q=[pt(-5.23,t),pt(end,t),pt(end,tt),pt(-5.23,tt)]
            both(q,'tin',mul((.47,.392,.317),r.uniform(.88,1.01)))
            beam(mad(q[0],Z,-.09),mad(q[1],Z,-.09),.096,.117,'timber',CHAR)
            if j%3==0:beam(mad(q[1],Z,-.113),add(q[1],(r.uniform(.23,.91),s*.06,-.26)),.14,.11,'timber',OAK)
        for x in [-4.79,-3.67,-2.56]:
            beam(B.p(x,0,9.14),B.p(x,3.7*s,6.91),.169,.211,'timber',OAK)
            beam(B.p(x,0,6.77),B.p(x,3.65*s,6.77),.183,.226,'timber',CHAR)
            beam(B.p(x,0,6.78),B.p(x,2.26*s,7.74),.128,.158,'timber',OAK)
    # A buckled corrugated flap still hangs from the cold north edge of the roof.
    for j in range(7):
        y0=.48+j*.415;y1=y0+.418;h0=9.19-.64*y0;h1=9.19-.64*y1
        x1=.18+.19*y0;z1=h0-.54*max(0,x1+2.)*y0/3.89
        for k in range(2):
            def v0(t,y):return B.p(x1-.43+t*.82,y,9.19-.64*y-.29*max(0,x1+2)*y/3.89-t*t*(1.61+.21*sin(y*7.)))
            a=k/2;f=a+.5;both([v0(a,y0),v0(f,y0),v0(f,y1),v0(a,y1)],'tin',(.393,.336,.288))
            beam(v0(a,y0),v0(f,y0),.042,.047,'iron',IRON)
    # Slump and debris follow the rupture in the southern wall, inside and outside.
    a=apron(cx+2.27,cy-2.82,2.51,1.76,1.18,-.19,z,188)
    b=apron(cx+2.1,cy-4.24,2.55,1.83,1.57,.26,None,152)
    apron(cx-4.74,cy-3.31,1.56,2.07,.86,.14,None,103)
    apron(cx-4.88,cy+3.57,1.28,1.42,.763,-.37,None,72)
    apron(cx+4.,cy+2.66,1.36,1.11,.69,.11,z,63)
    collapsed_panel(B.p(4.81,-1.47,3.94),a(.01,.13),1.35,roll=.29)
    collapsed_panel(B.p(-1.31,-3.64,3.12),b(.24,-.53),1.71,slate=False,roll=-.46)
    beam(B.p(-1.41,-3.64,4.12),a(.34,-.14),.264,.289,'timber',CHAR)
    beam(B.p(1.58,3.59,5.38),B.p(4.77,-1.47,3.94),.246,.24,'timber',CHAR)
    # Short mezzanine bears the drum. A hoist hook hangs at a safe head height above the aisle.
    for x in [-4.1,-1.6]:
        for y in [1.51,3.26]:B.box(x,y,2.97,.219,.231,5.96,'timber',OAK,True)
        beam(B.p(x,3.35,4.06),B.p(x,.18,4.06),.179,.188,'timber',CHAR)
        beam(B.p(x,1.5,3.12),B.p(x,.28,4.04),.136,.15,'timber',CHAR)
    for i in range(15):B.box(-4.32+i*.212,1.95,4.22,.203,3.17,.123,'plank',OAK)
    B.box(-2.86,.16,5.62,4.12,.288,.297,'timber',CHAR)
    for x in [-4.21,-1.64]:B.box(x,.22,5.786,.16,.171,2.14,'iron',IRON)
    B.rod((-2.82,.17,5.29),(-2.82,.46,5.29),.364,'iron',IRON,n=18)
    for x in [-3.13,-2.51]:B.rod((x,.231,5.29),(x,.231,2.76),.017,'black',ASH,n=6)
    B.rod((-2.82,.109,2.835),(-2.82,.331,2.835),.322,'tarnish',IRON,n=16)
    for j in range(10):
        def hook(a):return B.p(-2.81+cos(a)*.133,.225,2.417+sin(a)*.143)
        beam(hook(1.5+4.8*j/10),hook(1.5+4.8*(j+1)/10),.038,.037,'iron',IRON)
    shot('hopper',(cx+2.64,cy-.66,z+1.63),(cx-.28,cy+2.72,z+2.27),68)
    shot('mill_floor',(cx-4.08,cy+.07,z+1.66),(cx+1.46,cy-.23,z+2.38),66)
    shot('mill_yard',(cx+5.37,cy-10.1,z+1.48),(cx-.85,cy-1.68,z+3.16),58)

def sack(p,a,r):
    # An irregular stuffed oval with a gathered neck, fabric seams and a slumped base.
    u=r.uniform;F=Frame(p,a,b=u(-.12,.12),c=u(-.065,.065));tint=mul((.685,.532,.315),u(.73,1.1));rings=[];n=15
    for h,w in [(0,.19),(.067,.255),(.32,.29),(.5,.233),(.576,.092),(.602,.051),(.647,.083)]:
        ring=[]
        for i in range(n):
            q=tau*i/n;j=w*(1+.076*sin(q*4+h*8)+u(-.052,.052));ring.append(F.p(cos(q)*j+.087*h,sin(q)*.711*j,h+u(-.012,.013)))
        if rings:
            for i in range(n):face([rings[-1][i-1],rings[-1][i],ring[i],ring[i-1]],'lime',tint)
        rings.append(ring)
    for i in range(n):face([rings[-1][i-1],rings[-1][i],F.p(.054,0,.626)],'plank',OAK)
    for k in [0,7]:
        for ring,following in zip(rings,rings[1:]):tube(ring[k],following[k],.006,'timber',OAK,4,cap=False)

def contents(cx,cy,z,prop):
    r=Random(21563);B=Frame((cx,cy,z))
    for j in range(3):
        for i in range(5):
            if (j==0 and i>=3) or (j==2 and i==4):continue
            sack(B.p(-3.62+i*.606+r.uniform(-.053,.053),1.43+j*.49,.421),r.uniform(-.4,.25),r)
    for i in range(3):sack(B.p(-3.27+i*.59,1.72,1.007),r.uniform(-.44,.48),r)
    box(B.p(-2.61,1.93,.76),(2.99,1.41,.69),None,W,True)
    prop('old_military_crate',cx+3.37,cy+1.55,9,.84,z=z+.002,collider=[1.27,.31,.61])
    prop('barrel_03',cx+3.14,cy+2.47,-19,1.08,z=z,collider=[.56,.83,.54])
    # Corrugated steel gravity bin, throat, gate, diagonal feed and hand wheel.
    x=cx+.89;y=cy+2.41
    for i in [-1,1]:
        for j in [-1,1]:box((x+.79*i,y+.74*j,z+1.87),(.134,.143,3.74),'tarnish',IRON,True)
        beam((x-.79,y+.74*i,z+.29),(x+.79,y+.74*i,z+2.67),.073,.079,'iron',IRON)
    lathe(x,y,[(z+.86,.199),(z+1.12,.235),(z+2.13,1.041),(z+3.73,1.041),(z+4.15,.49)],'red',(.54,.448,.341),n=20)
    for i in range(5):
        h=z+2.12+.395*i;lathe(x,y,[(h-.025,1.077),(h+.025,1.077)],'iron',IRON,n=20)
    for j in range(16):
        a=tau*j/16;xx=x+1.05*cos(a);yy=y+1.05*sin(a);tube((xx,yy,z+2.14),(xx,yy,z+3.74),.022,'iron',IRON,n=5)
    beam((x,y,z+4.02),(x-2.02,y+.03,z+5.17),.48,.37,'tin',(.43,.37,.305))
    tube((x,y,z+.99),(x,y-1.19,z+.99),.044,'iron',IRON,8)
    for i in range(14):
        def wheel(t):return (x+cos(t)*.27,y-1.181,z+.99+sin(t)*.27)
        beam(wheel(i*tau/14),wheel((i+1)*tau/14),.038,.038,'red',OXIDE)
        if i%3==0:beam((x,y-1.181,z+.99),wheel(i*tau/14),.021,.022,'iron',IRON)
    for i in range(57):
        x0=r.uniform(-4.05,4.21);y0=r.uniform(-1.8,1.36)
        shard(B.p(x0,y0,.009),(r.uniform(.039,.227),.077,.038),r.choice(['brick2','peel','timber']),mul(LIME,r.uniform(.5,.86)),r,.28)
