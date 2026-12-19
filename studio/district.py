"""The split block, the postal yard and the flood ward. Each starts with a complete
floor plan. A shear plane runs through the same corner of the walls and each deck.
"""
from erosion import *
from random import Random

def window(F,x,z,w,h,r,variant,depth=.41):
    y=-depth*.5;hw=w/2
    for k in [-1,1]:
        F.box(x+hw*k,y+.042,z+h*.5,.078,.124,h+.065,'timber',OAK)
        F.box(x+(hw+.074)*k,y-.04,z+h*.5,.089,.11,h+.12,'peel',LIME)
    F.box(x,y-.093,z-.068,w+.38,.42,.123,'stone',LIME)
    F.box(x,y-.08,z+h+.115,w+.47,.34,.187,'brick2',(.64,.49,.38))
    F.box(x,y-.076,z+h+.198,w+.52,.326,.063,'peel',LIME)
    F.box(x,y+.034,z+h*.72,w,.069,.063,'timber',OAK)
    F.box(x,y+.033,z+h*.5,.055,.064,h,'timber',OAK)
    if variant==1:
        # A casement is still on its hinges, not a board placed across a void.
        G=Frame(F.p(x-hw,y-.07,z),atan2(F.i[1],F.i[0])-r.uniform(.5,1.62))
        for dx in [0,hw]:G.box(dx,0,h*.36,.058,.065,h*.72,'timber',OAK)
        for v in [0,h*.35,h*.72]:G.box(hw/2,0,v,hw,.063,.058,'plank',OAK)
        G.beam((0,0,.02),(.21,0,.17),.03,.062,'iron',IRON)
    if variant==2 or variant==5:
        tint=(.78,.68,.51) if variant==2 else (.53,.26,.195)
        curtain(F,x-.17,y+.138,z+h-.021,w*.67,h*r.uniform(.92,1.42),tint)
        F.rod((x-hw-.09,y+.13,z+h+.006),(x+hw+.08,y+.13,z+h+.006),.023,'iron',IRON)
    if variant==3:
        for j in [0,1]:
            F.beam((x-hw-.16,y-.153,z+.19+j*.26),(x+hw+.17,y-.153,z+.4+j*.31),.066,.134,'plank',OAK)
    if variant==4:
        G=Frame(F.p(x+hw+.1,y-.19,z+h-.05),atan2(F.i[1],F.i[0])+.13,b=-.37)
        for i in range(5):G.box(.067+i*.117,0,-h*.49,.11,.075,h*r.uniform(.92,1.04),'timber',(.43,.48,.40))
        for v in [-.17,-h*.86]:G.box(.27,-.056,v,.61,.037,.071,'iron',IRON)
    if variant in [0,1,4]:
        for k in [-1,1]:
            u=x+k*(hw-.039);v=z+h-.027
            both([F.p(u,y+.092,v),F.p(u-k*.07,y+.092,v-.196),F.p(u-k*.28,y+.092,v-.058),F.p(u-k*.42,y+.092,v)],'glass',(.59,.67,.65))
    if r.random()<.35:creeper(F,x+hw*.63,y-.22,z-.06,r.uniform(.59,1.45),.52,4)

def folded_balcony(F,m):
    # The free end broke away at the cold joint. Rebar droops between two pieces.
    def p(x,d=0,z=0):
        fall=.54*max(0,1-x/.85)*d*.73
        return F.p(m*x,-.18-d,3.275+z-fall)
    for l,r in [(-.82,.78),(.88,3.52)]:
        for j in range(5):
            a=l+(r-l)*j/5;b=l+(r-l)*(j+1)/5
            vs=[p(a),p(b),p(b,1.24),p(a,1.24)];bottom=[sub(v,(0,0,.175)) for v in vs]
            if m>0:vs.reverse();bottom.reverse()
            face(vs,'cement',(.59,.53,.46));face(bottom[::-1],'peel',(.59,.53,.46))
            for i in range(4):face([vs[i-1],bottom[i-1],bottom[i],vs[i]],'cement',(.49,.448,.38))
        for j in range(2 if l<0 else 3):
            x=l+.12+(r-l-.24)*j/(1 if l<0 else 2);beam(F.p(m*x,-.20,2.26),p(x,1.15,-.17),.077,.123,'iron',IRON)
        last=None
        for i in range(round((r-l)/.16)+1):
            t=i/round((r-l)/.16);x=l+(r-l)*t
            curl=max(0,.8-x);end=p(x+.074*curl,1.196+curl*.33,.92-.17*curl)
            beam(p(x,1.196),end,.027,.03,'iron',IRON)
            if last:beam(last,end,.055,.06,'iron',IRON)
            last=end
    for d in [.12,.39,.62,.99,1.14]:wire(p(.54,d,-.06),p(1.05,d,-.06),.19,.012,'iron',.34,6)
    creeper(F,2.77*m,-1.45,3.26,1.82,1.34,10)

def residue(F,shape,depth,span,height,r,inside=False):
    # Surviving, discoloured islands of two generations of paint; brick shows at torn edges.
    for j in range(3):
        cx=r.uniform(-.38,.38)*span;cz=r.uniform(.16,.9)*height;rx=r.uniform(.16,.39)*span;ry=r.uniform(.17,.42)*height
        pts=[]
        for i in range(39):
            a=tau*i/39;k=r.uniform(.67,1.14)*(.85+.14*sin(a*5.0))
            pts.append((cx+rx*cos(a)*k,cz+ry*sin(a)*k))
        patch=Polygon(pts);color=r.choice([(.71,.67,.57),(.54,.565,.49),(.765,.682,.524),(.638,.585,.466)])
        skin(F,shape,patch,depth,'lime',color,.011+j*.004,inside)

def layers(B,w,d,floors,m,fail,r):
    """Ragged floor plan with soffits. The damaged edge is the actual outline of every layer."""
    for j in range(1,floors+1):
        z=3.27*j;apex=j/floors
        cut=-w*.5+fail*w*(.44+.36*apex)
        def edge(x):
            fractured=.34*sin(3.47*x+j*4.05)+.22*sin(6.26*x-j)+.36*sin(1.76*x)
            return min(d*.5-.06,-d*.5+max(0.,cut-x)*1.615+fractured*clamp((cut-x)*1.49))
        def at(x,y,h=0):
            t=clamp((1.3-y)/5)*clamp((cut+.34-x)/1.8)
            return B.p(x*m,y,z+h-(.52+.27*j)*t-.19*t*sin(x*1.6))
        count=ceil(w/.32);dx=w/count
        for i in range(count):
            a=-w*.5+i*dx;b=a+dx-.007;x=mid((a,0,0),(b,0,0))[0]
            y=edge(x);ya=y+(r.uniform(-.26,.16) if y>-.5*d+.02 else 0)
            if ya>d*.5-.38 or (j==floors and x<(-w*.11 if floors==3 else -w*.03)):continue
            end=d*.5;z0=.058 if j==floors else 0
            for bot,top in [(ya,end)]:
                v=[at(a,bot,z0),at(b,bot,z0),at(b,top,z0),at(a,top,z0)];u=[at(a,bot,-.19),at(b,bot,-.19),at(b,top,-.19),at(a,top,-.19)]
                if m<0:v.reverse();u.reverse()
                face(v,'tin' if j==floors else 'plank',mul((.49,.437,.363),r.uniform(.69,1.16)))
                face(u[::-1],'peel',(.55,.54,.474))
                for k in (0,1,2,3):face([v[k-1],u[k-1],u[k],v[k]],'timber',OAK)
            if i%2==0:
                a0=at(x,ya-(r.uniform(.12,.52) if y>-.5*d+.02 else .012),-.097)
                beam(a0,at(x,end,-.10),.146,.241,'timber',CHAR)
                if ya>-.5*d+.23:
                    for k in range(3):beam(mad(a0,Z,.048*k),add(a0,(r.uniform(-.066,.076),-r.uniform(.08,.32),-.07*k)),.03,.044,'plank',OAK)
        # Interior rooms, colored dado, frame of a former connecting door, a pipe riser.
        z-=3.27
        D=Frame(B.p(0,d*.27,z),atan2(B.i[1],B.i[0]))
        hs=[(-w*.5,.56 if m>0 else 3.16),(-w*.29,2.48 if m>0 else 3.13),(-w*.16,3.22),(w*.16,3.22),(w*.29,2.48 if m<0 else 3.14),(w*.5,.67 if m<0 else 3.2)]
        shell=pierce(D,hs,.19,[rect(-.8,-.64,.8,2.39)],'peel',(.71,.66,.55),'peel',rough=.055)
        tint=r.choice([(.28,.41,.38),(.33,.44,.445),(.47,.321,.221),(.526,.482,.33)])
        skin(D,shell,rect(-w,0,w,1.27),.19,'lime',tint)
        skin(D,shell,rect(-w,1.3,w,1.335),.19,'blue',(.34,.31,.26))
        for s in [-1,1]:D.box(s*.824,-.11,1.166,.074,.124,2.39,'timber',OAK)
        D.box(0,-.11,2.426,1.74,.121,.094,'timber',OAK)
        fissure(D,shell,.19,(-m*.78,2.37),(-m*1.83,3.23),.015)
        # Cast-iron radiator with header pipes beneath vanished furnishings.
        if j<floors or floors==1:
            for i in range(10):D.box((1.22+.079*i)*m,-.204,.432,.054,.157,.553,'iron',(.48,.44,.326))
            for k in [.24,.64]:D.rod((m*1.12,-.194,k),(m*2.22,-.194,k),.035,'iron',IRON)
            D.rod((m*2.22,-.194,.07),(m*2.22,-.194,3.26),.038,'iron',IRON)
        if j==2:
            curtain(D,-m*.53,-.121,2.37,.59,1.85,(.56,.39,.32))
            wire(D.p(-m*1.13,-.18,2.88),D.p(m*1.87,-.14,3.05),.73,.012,'black',.36,13)

def block(cx,cy,w,d,angle,floors,ruin,mat,prop):
    group('town');z=ground(cx,cy);B=Frame((cx,cy,z),angle);h=floors*3.27+.39;r=stream(B.o,191)
    m=1 if cx>0 else -1;fail=.93 if floors==3 else .77 if floors==2 else .69
    front=Frame(B.p(0,-d*.5),angle);rear=Frame(B.p(0,d*.5),angle+pi)
    L=Frame(B.p(-w*.5,0),angle-pi/2);R=Frame(B.p(w*.5,0),angle+pi/2)
    damaged=L if m==1 else R; intact=R if m==1 else L
    B.box(0,0,-.29,w+.39,d+.35,.78,'stone',(.56,.53,.46),True)
    for i,(F,span) in enumerate([(front,w),(rear,w),(damaged,d),(intact,d)]):
        if i==0:profile=[(-.5,1.04),(-.38,1.32),(-.28,h*.29),(-.177,h*.26),(-.087,max(3.13,h*.47)),(.024,max(3.32,h*.64)),(.139,h*.87),(.21,h-.28),(.32,h-.03),(.5,h-.31)]
        if i==0 and floors==2:profile=[(-.5,1.26),(-.43,1.95),(-.37,3.04),(-.26,3.19),(-.17,4.36),(-.06,5.25),(.07,6.29),(.23,h-.25),(.5,h-.19)]
        if i==1:profile=[(-.5,h-.4),(-.22,h-.19),(-.03,h-.34),(.25,h-.07),(.47,h*.81),(.5,h*.735)]
        if i==2:profile=[(-.5,h*.735),(-.38,h*.86),(-.27,h*.76),(-.12,h*.45),(-.07,h*.32),(.1,h*.215),(.17,h*.33),(.27,1.84),(.399,.68),(.5,1.04)]
        if i==2 and floors==2:profile=[(-.5,h*.735),(-.4,5.7),(-.29,5.4),(-.12,3.98),(.06,3.51),(.17,2.28),(.28,.71),(.5,1.26)]
        if i==3:profile=[(-.5,h-.32),(-.28,h-.07),(-.1,h-.16),(.18,h-.31),(.32,h-.13),(.5,h-.43)]
        pr=sorted([(v*span*m,hh) for v,hh in profile]);openings=[];windows=[]
        for j in range(floors):
            for k in [-1,0,1]:
                x=k*span*.312;bottom=.94+3.27*j
                if k==0 and j==0 and i<2:
                    openings.append(rect(-.81,-.61,.81,2.57));F.box(0,-.26,2.71,2.19,.37,.224,'peel',LIME)
                    for s in [-1,1]:F.box(.838*s,-.28,1.33,.13,.19,2.52,'timber',OAK)
                    foot=ground(*F.p(0,-1.9)[:2])-z-.042
                    face([F.p(-.94,-1.90,foot),F.p(.94,-1.90,foot),F.p(.94,-.20,.107),F.p(-.94,-.20,.107)],'stone',LIME,True)
                else:
                    if i==0 and j==1 and k==m:bottom=3.34
                    hh=.94+3.27*j+1.58-bottom
                    openings.append(rect(x-.61,bottom,x+.61,bottom+hh));windows.append((x,bottom,hh))
        wall=pierce(F,pr,.41,openings,'brick' if i!=3 or mat=='brick' else 'peel',(.77,.685,.57),'lime',rough=.205)
        residue(F,wall,.41,span,h,r)
        for x,v,hh in windows:
            if wall.covers(Point(x,v+hh+.15)) and wall.covers(Point(x-.64,v+.05)) and wall.covers(Point(x+.64,v+.05)):
                window(F,x,v,1.22,hh,r,r.randrange(6))
                if r.random()<.53:fissure(F,wall,.41,(x+.61,v+hh),(x+1.36,v+hh+.95),.017)
        for j in range(floors):
            hh=3.27*(j+1)-.1
            for t in range(ceil(span/.48)):
                x=-span/2+(t+.5)*.48
                if wall.covers(Point(x,hh+.04)):F.box(x,-.24,hh,.478,.162,.128,'peel',mul(LIME,r.uniform(.62,1.05)))
        if i<3:
            sx=span*(.425 if i==0 else -.423)*m;high=np.interp(sx,*zip(*pr))-.39
            F.rod((sx,-.36,.41),(sx,-.36,high),.061,'iron',IRON,8)
            for hh in np.arange(.54,high,1.81):F.box(sx,-.28,hh,.172,.217,.064,'tarnish',IRON)
            F.rod((sx,-.36,.41),(sx,-.57,.2),.059,'iron',IRON)
            if high>2.2:creeper(F,sx,-.32,high,high*.68,.69,7)
        fissure(F,wall,.41,(m*.15*span,h*.81),(-m*.22*span,1.03),.025)
    layers(B,w,d,floors,m,fail,r)
    if floors==3:folded_balcony(front,m)
    if floors>1:avalanche(B,w,d,m,floors,z)
    # Interior chimney remains structurally continuous despite the loss of the corner.
    x=w*.36*m;B.box(x,d*.317,h*.5+.453,.67,.71,h+1.018,'brick2',(.63,.46,.36),True)
    for dz in [.66,.96]:B.box(x,d*.317,h+dz,.82,.86,.15,'peel',LIME)
    for k in [-1,1]:B.rod((x+.17*k,d*.317,h+1.0),(x+.17*k,d*.317,h+1.43),.118,'tarnish',IRON,9)
    # Slab and ceiling have come to rest in the same corner as the missing wall.
    side=-m;px,py,_=B.p(side*w*.428,-d*.324);gx,gy,_=B.p(side*(w*.5+.49),-d*.279)
    a0=apron(px,py,1.89,2.23,1.37 if floors>1 else .72,angle,z+.10,168)
    a1=apron(gx,gy,1.92,2.85,1.14 if floors>1 else .69,angle,None,145)
    ex,ey,_=B.p(side*(w*.5-.71),-d*.5-.56);apron(ex,ey,2.05,1.47,.83 if floors>1 else .47,angle,None,113)
    if floors==3:
        collapsed_panel(B.p(side*1.83,1.27,3.17),a0(-.05,-.31),1.94,slate=False,roll=-m*.21)
        collapsed_panel(B.p(side*(w*.5-.04),.47,2.69),a1(-m*.19,-.13),1.54,roll=m*.23)
        beam(B.p(side*2.71,-.43,2.84),a0(.41,-.46),.19,.17,'timber',CHAR)
        wire(B.p(side*1.1,1.26,3.12),a0(.06,-.12),.77,.024,'iron',.27,13)
    # Remains of the former use are tied to the building, not scattered uniformly on the road.
    if floors==2:
        front.box(0,-.413,2.946,2.18,.092,.417,'iron',IRON)
        front.plane(0,-.463,2.946,2.15,.399,'post_enamel')
        for dx in [-.984,.984]:front.rod((dx,-.475,2.94),(dx,-.492,2.94),.023,'iron',IRON)
        front.box(-1.36,-.464,1.38,.57,.36,.778,'blue',(.49,.5,.46),True)
        front.box(-1.36,-.672,1.553,.425,.061,.061,'black',.32)
        front.box(-1.36,-.468,1.797,.65,.47,.063,'iron',IRON)
        # Weathered mail sorting cabinet along west wall, collapsed pigeonholes and lower cupboards.
        for j in range(6):B.box(-w/2+.59,.21,.18+j*.31,.65,2.73,.059,'timber',OAK)
        for j in range(8):B.box(-w/2+.59,-1.124+j*.381,.95,.621,.035,1.57,'plank',OAK)
        for i in range(13):
            x=r.uniform(-3.51,-1.06);y=r.uniform(-1.72,1.7)
            box(B.p(x,y,.115+i*.0003),(.211,.143,.004),'lime',mul(LIME,r.uniform(.5,1.14)),a=r.uniform(-pi,pi))
        prop('barrel_stove',*B.p(-2.74,-2.65)[:2],20,z=z+.11,collider=[.52,.77,.52])
    elif floors==3:
        prop('wooden_ladder',*B.p(2.73,.75)[:2],16,1.57,z=z+.12)
        wire(B.p(.8,-d*.48,6.31),B.p(-2.52,1.19,6.36),1.43,.021,'black',.34)
        D=Frame(B.p(2.31,-1.15,.11),angle+.12)
        D.box(0,0,.36,1.59,.89,.7,'tin',(.32,.35,.32),True)
        for side in [-1,1]:D.box(.34*side,-.475,.36,.654,.07,.57,'blue',(.43,.44,.36))
    else:
        prop('old_military_crate',*B.p(-1.88,-1.52)[:2],39,.88,z=z+.11)
        front.box(-1.38,-.284,1.81,.84,.11,.84,'lime',(.67,.59,.47))
        for w0,h0 in [(.53,.152),(.152,.53)]:front.box(-1.38,-.348,1.81,w0,.024,h0,'red',(.59,.29,.23))

def cottage(cx,cy,w,d,eave,ruin,angle,material,seed_tag):
    """Whole, sagging and sheared-through cottages. Gables are cut to depth, not width;
    their wall and attic form a single shell with an actual window reveal."""
    group('town');z=ground(cx,cy);B=Frame((cx,cy,z),angle);r=stream(B.o,307);u=r.uniform
    a=w*.5;b=d*.5;front=Frame(B.p(0,-b),angle);back=Frame(B.p(0,b),angle+pi)
    m=-1 if seed_tag in (1,2,4,6,7,9,11,13) else 1
    # m is the intact end. A large loss on one pitch needn't take the opposite slope with it.
    loss=clamp((ruin-.43)/.35);fall=.15+loss*.84;ridge=eave+u(1.21,1.94);kind='wood' if material=='timber' else 'brick'
    tint=(.51,.414,.31) if kind=='wood' else (.756,.659,.544)
    B.box(0,0,.028,w+.37,d+.31,.42,'stone',(.58,.53,.47),True)
    B.box(0,0,.237,w-.126,d-.135,.108,'plank' if kind=='wood' else 'tile',(.56,.495,.417),True)
    # All roof and wall parts share the same deformed section and a single ridge.
    def level(x,t,side):
        end=clamp(1.-(x+a)/w); displacement=(.62+(.23 if side<0 else -.25)*t)*fall
        return ridge-(ridge-eave+.021)*t-.069*sin(pi*t)-end**2*displacement*eave
    def roof(x,t,side):return B.p(x*m,side*(b+.225)*t,level(x,t,side))
    def edge(t,side):
        # Whole ridge tears off further east than the loose ends of the underboards.
        retreat=clamp((loss-.205)/.795)*w*(.305+(.337 if side<0 else -.123)*t)
        return -a-.206+max(0.,retreat+(.29*sin(7*t+seed_tag)+.116*sin(t*17))*clamp((loss-.205)*1.33))
    door=m*u(.07,.48);doorh=2.535
    for i,F in enumerate([front,back]):
        s=m if i==0 else -m;v=fall*(1. if i==0 else .39)
        pr=[(-a,eave*(1.-.77*v)),(-.82*a,eave*(1-.85*v)),(-.63*a,eave*(1-.67*v)),(-.49*a,eave*(1-.34*v)),(-.35*a,eave*(1-.15*v)),(-.26*a,eave-.082),(.1*a,eave+.04),(.63*a,eave-.074),(a,eave)]
        profile=sorted((xx*s,min(hh,level(xx,b/(b+.225),-1 if i==0 else 1)-.13)) for xx,hh in pr)
        windows=[s*a*.614]+([-s*a*.61] if v<.46 else [])
        openings=[rect(x-.463,.99,x+.463,2.29) for x in windows]
        if i==0:openings.append(rect(door-.61,-.52,door+.61,doorh))
        else:openings.append(rect(-.4,1.2,.4,2.22))
        wall=pierce(F,profile,.33,openings,material,tint,'peel' if material=='brick' else 'plank',edge='brick2' if material=='brick' else 'timber',rough=.066)
        if material=='brick':
            residue(F,wall,.33,w,eave,r);fissure(F,wall,.33,(-s*.21*w,eave),(-s*.39*w,.68),.021)
        else:
            for j in range(12):
                h=.36+j*.233
                for seg in shapes(wall.intersection(rect(-a,h,a,h+.03))):
                    l,_,rr,_=seg.bounds;F.box((l+rr)/2,-.174,h,rr-l,.047,.03,'bark',OAK)
        for x in windows:
            if wall.covers(Point(x,2.416)):window(F,x,.99,.926,1.3,r,r.choice([0,1,2,3,4]),.33)
        if i==0:
            for k in [-1,1]:F.box(door+k*.657,-.16,1.4,.097,.15,2.27,'timber',OAK)
            F.box(door,-.187,2.61,1.49,.275,.14,'timber',CHAR)
            F.box(door,-.26,2.74,1.79,.496,.094,'tin',(.447,.397,.313))
            start=ground(*F.p(door,-1.53)[:2])-z-.036
            face([F.p(door-.82,-1.53,start),F.p(door+.82,-1.53,start),F.p(door+.82,-.12,.295),F.p(door-.82,-.12,.295)],'stone',(.51,.46,.41),True)
            G=Frame(F.p(door+m*.61,-.23,.298),angle+1.41*m)
            for j in range(6):G.box(-m*(.08+.164*j),0,1.057,.155,.079,2.08-u(0,.09),'timber',(.42,.424,.328))
            for hh in [.18,1.74]:G.box(-m*.48,0,hh,.99,.128,.094,'plank',CHAR)
            if seed_tag%3:creeper(F,s*(a-.42),-.23,eave-.17,1.85,.69,6)
    for k in [-1,1]:
        F=Frame(B.p(k*a,0),angle+k*pi/2);broken=k!=m
        v=fall if broken else .0
        pr=[]
        for j in range(-9,10):
            t=abs(j)/9;side=1 if j>0 else -1
            h=level(a*k*m,t*b/(b+.225),side)-.126
            if broken:h-=max(0.,loss-.20)*(1.05+.55*cos(j*.48)+.22*sin(j*.98))
            pr.append((k*b*j/9,max(.155,h)))
        pr.sort()
        openings=[rect(-.47,1.,.47,2.34)]
        if v<.29:openings.append(arch(0,pr[9][1]-1.10,.67,.84,.335))
        wall=pierce(F,pr,.33,openings,'brick2' if material=='brick' else 'plank',tint,'peel',rough=.094,edge='timber' if kind=='wood' else 'brick2')
        if wall.covers(Point(0,2.47)):window(F,0,1.,.94,1.34,r,r.choice([1,3,4]),.33)
        if v<.29:
            archband(F,0,-.189,pr[9][1]-1.10,.67,.84,.084,.156,'stone',LIME,steps=12)
            for t in range(4):F.box(0,-.122,pr[9][1]-1.02+t*.158,.64,.09,.117,'timber',OAK)
        if material=='brick':
            residue(F,wall,.33,d,eave,r);fissure(F,wall,.33,(.53,eave+.31),(1.36,.36),.02)
        if not broken or loss<.21:
            for side in [-1,1]:
                hh=level(a*k*m,.96,side)-.18
                F.box(side*(b-.14),-.079,hh*.49,.247,.349,hh*.99,'stone',(.54,.5,.44))
    rows=12;cols=13;end=a+.21
    for side in [-1,1]:
        def grid(i,j):
            t=j/rows;left=edge(t,side)
            return roof(left+(end-left)*i/cols,t,side)
        for j in range(rows):
            for i in range(cols):
                q=[grid(i,j),grid(i+1,j),grid(i+1,j+1),grid(i,j+1)]
                if j in [0,3,7,11]:
                    v=0 if j==0 else 1
                    beam(mad(grid(i,j+v),Z,-.104),mad(grid(i+1,j+v),Z,-.104),.127,.151,'timber',OAK)
                if side*m<0:q.reverse()
                # Local coordinates follow the slope; a slight sag must not rotate the tile pattern.
                uv=[(dot(sub(v,B.o),B.i)/2.3,dot(sub(v,B.o),B.j)/1.99) for v in q]
                face(q,'roof' if seed_tag%4 else 'tin',mul((.47,.47,.435),u(.89,1.09)),uv=uv)
                face([mad(p,Z,-.128) for p in q[::-1]],'plank',OAK)
            for i in (0,cols):
                p0,p1=grid(i,j),grid(i,j+1)
                beam(mad(p0,Z,-.089),mad(p1,Z,-.089),.12,.193,'timber',CHAR)
                if i==cols or loss<.21:
                    beam(mad(p0,Z,-.194),mad(p1,Z,-.194),.129,.164,'plank',OAK)
        for i in range(8):
            x=(a+.12)-(w+.24)*i/7
            for j in range(rows):
                t=j/rows;tt=(j+1)/rows
                if x<max(edge(t,side),edge(tt,side))-.085:continue
                beam(mad(roof(x,t,side),Z,-.177),mad(roof(x,tt,side),Z,-.177),.097,.139,'timber',CHAR)
    # A continuous flue, pot, roof flashing, hooked rainpipe and gathering brash.
    xx=a*.60*m;yy=b*.42;cap=ridge+u(.22,.97)
    B.box(xx,yy,cap*.5,.55,.67,cap,'brick2',(.64,.51,.39),True);B.box(xx,yy,cap,.71,.81,.159,'peel',LIME)
    B.rod((xx,yy,cap),(xx,yy,cap+.44),.14,'tarnish',IRON,n=10)
    B.rod((m*(a-.18),-b-.28,.4),(m*(a-.18),-b-.28,eave-.07),.066,'iron',IRON)
    px,py,_=B.p(-m*(a+.13),-b*.79);outside=apron(px,py,1.56,1.79,.36+.64*loss,angle,None,55+round(loss*38),kind)
    if loss>.36:
        q=B.p(-m*(a-.71),-b*.48);apron(q[0],q[1],1.34,1.59,.38+.61*loss,angle,z+.296,53,kind)
        collapsed_panel(B.p(-m*(a-.08),.26,eave*(1.-.62*fall)),outside(.21*m,-.41),1.18,roll=m*.26)
    return z

def postal_front(B,w,d,front):
    # The eaves of this former post house are low and heavy, unlike the tall flats.
    # A collapsed covered arcade is pinned to the surviving stretch of the south wall.
    a=-w*.5+.22;end=.94
    for x in [a,-2.08,.92]:
        base=front.p(x,-1.89);gz=ground(*base[:2]);p=(*base[:2],gz-.17);q=front.p(x+.13,-1.79,3.09)
        beam(p,q,.146,.137,'timber',OAK,True)
        for s in [-1,1]:beam(front.p(x+.12,-1.8,2.46),front.p(x+.51*s,-1.81,3.13),.082,.093,'timber',CHAR)
    front.beam((a-.13,-1.83,3.1),(end+.17,-1.83,3.084),.15,.185,'timber',CHAR)
    for j in range(13):
        x=a-.1+j*.414;z=3.19-.041*sin(j*.83)
        q=[front.p(x,-2.07,z),front.p(x+.412,-2.07,z-.025),front.p(x+.412,-.17,3.57),front.p(x,-.17,3.57)]
        both(q,'tin',(.47,.38,.279));beam(q[0],q[3],.052,.061,'iron',IRON)
    for x in [a,-2.03,.88]:front.beam((x,-.11,3.37),(x,-1.91,3.08),.126,.15,'timber',OAK)
    # Shuttered bay, zinc verge and surviving spandrels.
    for i in range(6):
        x=a+.18+i*.46
        front.box(x,-.279,3.89,.37,.138,.213,'peel',LIME)
    # Roof sheets still folded over the grounded section of the mail hall.
    for j in range(8):
        x=-w*.5-.08+j*.59;v=x+.586
        def tile(t,i):
            return B.p(t,i,6.76+(1.-abs(i)/(d*.5+.19))*1.31-.24*max(0.,t+1.57)**1.37)
        for s in [-1,1]:
            t=s*(d*.5+.19);q=[tile(x,0),tile(v,0),tile(v,t),tile(x,t)]
            both(q,'tin',(.46,.407,.349));beam(q[0],q[3],.072,.096,'iron',IRON)
            beam(q[2],q[3],.161,.193,'timber',CHAR)
    for k in range(3):
        x=-4.31+1.91*k;beam(B.p(x,0,6.48),B.p(x,0,8.-max(0,x+1.57)*.29),.155,.171,'timber',OAK)
    F=Frame(B.p(-w*.5,0),atan2(B.i[1],B.i[0])-pi/2)
    extrude(F,Polygon([(-d*.5,6.13),(d*.5,6.23),(d*.5,6.79),(0,8.04),(-d*.5,6.79)]).difference(arch(0,6.97,.78,.68,.39)),.35,'brick',LIME,False,edge='brick2')
    creeper(front,-3.26,-2.076,3.148,1.13,1.43,8)

def avalanche(B,w,d,m,floors,z):
    # Bearer failure kinks a whole second-storey bay down towards the original stairwell.
    # Doorway is on local x=0 and stays open. Any large object below shoulder level is solid.
    r=stream(B.o,128);u=r.uniform;s=-m
    if floors==3:
        collapsed_panel(B.p(-.19,.1,6.44),B.p(-2.4,-1.84,3.01),1.75,slate=False,roll=-.17)
        beam(B.p(-.54,1.5,6.46),B.p(-3.01,-2.17,2.85),.214,.24,'timber',CHAR)
        beam(B.p(-.61,.21,6.39),B.p(-2.36,-2.01,3.08),.118,.161,'iron',IRON)
        wire(B.p(.76,-1.8,6.31),B.p(-1.25,-1.21,3.64),.64,.019,'black',.25)
        # Remains of a sleeping room. Bedstead and bent headboard lie behind the torn facade.
        for x in [1.02,2.95]:
            for y in [-2.88,-1.91]:B.rod((x,y,3.25),(x,y,4.01),.033,'iron',IRON)
            for h in [3.47,3.94]:B.rod((x,-2.88,h),(x,-1.91,h),.034,'iron',IRON)
            for j in range(6):B.box(x,-2.79+j*.151,3.72,.03,.028,.448,'iron',IRON)
        B.box(1.995,-2.395,3.537,1.96,.991,.163,'lime',(.41,.367,.282))
        curtain(Frame(B.p(1.41,-2.94,3.62),atan2(B.i[1],B.i[0])),0,0,0,.8,.31,(.38,.272,.214))
        # Floor-wall junction, broken heater pipe and remnants of a split service partition.
        F=Frame(B.p(.91,.226,3.237),atan2(B.i[1],B.i[0])-pi/2)
        pierce(F,[(-2.1,2.89),(-.72,3.19),(.32,2.42),(.63,1.79),(1.14,1.06),(2.05,.39)],.175,[],'peel',(.635,.572,.49),'brick2',low=-.03,rough=.14)
        for j in range(2):
            a=B.p(.74,-.64+j*.24,6.42);b=B.p(.6,-.95+j*.23,5.81);c=B.p(-.31,-1.29+j*.31,5.61)
            tube(a,b,.054,'iron',IRON);tube(b,c,.054,'iron',IRON)
        # Narrow scar to the road. The old fence lies under the edge of the fall.
        g=apron(6.81,2.17,2.03,2.58,1.45,.58,None,179)
        apron(5.11,1.36,1.76,1.41,.48,-.19,None,111)
        beam(g(.49,.13),g(-.69,.42),.236,.236,'timber',CHAR)
        wire(B.p(-w*.5,1.,2.6),g(-.74,.17),.56,.022,'black',.33)
    else:
        postal_front(B,w,d,Frame(B.p(0,-d*.5),atan2(B.i[1],B.i[0])))
        f=apron(-6.87,-4.07,2.08,2.09,1.21,-.56,None,174)
        apron(-5.26,-3.17,1.77,2.27,.56,-.79,None,105)
        # A snapped window, still mortised together, is wedged in the fallen masonry.
        c=Frame(f(.27,.01),a=.16,b=.25,c=-.88)
        for x in [-.7,0,.7]:c.box(x,0,.66,.059,.114,1.37,'timber',OAK)
        for h in [0,.85,1.33]:c.box(0,0,h,1.45,.09,.069,'timber',OAK)
        # One intact delivery shutter has slumped under the weight of the overhang.
        collapsed_panel(B.p(1.4,-.1,3.17),B.p(3.1,-3.81,.69),1.3,slate=False,roll=.35)
