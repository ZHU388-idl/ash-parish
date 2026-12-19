"""South transept failure: one continuous scar from roof valley to the exterior fan."""
from erosion import *
from random import Random

def roof(cx,cy,z):
    r=Random(38221);u=r.uniform;e=z+7.065;peak=z+10.97
    def field(x,t,s):
        # The south purlins sag in towards a failed bearing at local x=2.2 m.
        # A failed shoe near the aisle dragged the ridge down and swept the split diagonally.
        # The northern pitch still carries most of the load. Both meet without a slit at t=0.
        center=1.32+1.32*t if s<0 else 1.32-.72*t
        sag=exp(-((x-center)/2.24)**2)*(1.52+(.94 if s<0 else -.98)*t)
        curl=exp(-((x+.42)/1.38)**2)*max(0.,t-.33)**1.5*(1.74 if s<0 else .34)
        return cx+x,cy+5.51*t*s,peak+(e-peak)*t-sag-curl-.046*sin(t*pi)*cos(x*2.)
    def lip(t,s,k):
        if s<0:
            return (-.53+1.85*t-1.69*t**3-.47*sin(7.31*t) if k<0 else 1.01+3.76*t+.55*sin(5.33*t))
        return (-.53-.89*t-.39*sin(4.2*t) if k<0 else 1.01+1.33*t-.28*sin(t*5))
    for s in [-1,1]:
        for k in [-1,1]:
            boundary=[lip(j/23,s,k)+(.0 if j==0 else u(-.27,.32)) for j in range(24)]
            for j in range(23):
                t=j/23;tt=(j+1)/23
                l=boundary[j];ll=boundary[j+1];end=k*7.86
                t0,t1=t,tt
                strips=7
                for i in range(strips):
                    a=i/strips;b=(i+1)/strips
                    q=[field(l+(end-l)*a,t0,s),field(l+(end-l)*b,t0,s),field(ll+(end-ll)*b,t1,s),field(ll+(end-ll)*a,t1,s)]
                    if k*s<0:q.reverse()
                    face(q,'roof',mul((.396,.425,.416),u(.87,1.09)),uv=[(v[0]/2.3,v[1]/1.86) for v in q])
                    underside=[mad(v,Z,-.142) for v in q[::-1]];face(underside,'timber',(.322,.30,.248))
                    if j in [0,22]:
                        a0,b0=(0,1) if (j==0)==(k*s>0) else (2,3)
                        beam(mad(q[a0],Z,-.065),mad(q[b0],Z,-.065),.163,.165,'timber',CHAR)
                p=field(l,t0,s);q=field(ll,t1,s)
                beam(mad(p,Z,-.058),mad(q,Z,-.058),.141,.17,'plank',CHAR)
                if j%3==0:
                    q0=field(l+k*.16,t,s);q1=field(l-k*u(.11,1.17),t,s)
                    beam(mad(q0,Z,-.096),mad(q1,Z,-u(.12,.64)),.138,.087,'timber',OAK)
                if j%2==0:
                    for j0 in range(r.randint(1,3)):
                        start=field(l+k*u(.0,.18),t,s);w=u(.135,.36);dh=u(.17,.56)
                        both([start,add(start,(k*w,0,0)),add(start,(k*w*.62,s*.13,-dh)),add(start,(-k*.14,s*.09,-dh*.81))],'roof',(.39,.38,.34))
        if s<0:
            # A folded patch hangs by the nails on the western leaf of the roof. Across
            # the nave its torn underside, not a floating row of tile ends, faces the light.
            for j in range(3,18):
                def fold(i,v):
                    t=i/23;x0=lip(t,s,-1)-.32;pin=field(x0,t,s)
                    d=(.49+1.61*sin((i-2)/17*pi)**2+.175*cos(i*2.35))*v
                    return add(pin,(.83*sin(1.28*d),-.17*d,-.082-d**1.23))
                for k in range(5):
                    l=k/5.;v=(k+1)/5.
                    q=[fold(j,l),fold(j,v),fold(j+1,v),fold(j+1,l)]
                    both(q,'roof' if k<4 else 'plank',mul((.39,.38,.34),u(.66,1.12)))
                    if j%5==0:beam(q[0],q[1],.072,.103,'timber',CHAR)
        # Each rafter is trimmed to the remaining cover and seated in the end wall.
        for x in [-7.52,-6.42,-5.46,-4.27,-3.07,-1.77,3.96,5.01,6.24,7.49]:
            for j in range(5):
                t=j/5;tt=(j+1)/5
                if lip(tt,s,-1)+.04<x<lip(tt,s,1)-.04:continue
                beam(mad(field(x,t,s),Z,-.214),mad(field(x,tt,s),Z,-.214),.159,.173,'timber',CHAR)
    for x in [-7.37,-3.04,5.06,7.38]:
        base=e-.35
        beam((cx+x,cy-5.17,base),(cx+x,cy+5.17,base),.23,.254,'timber',CHAR)
        beam((cx+x,cy,base),(cx+x,cy,peak-.17),.175,.185,'timber',CHAR)
        for s in [-1,1]:
            a=(cx+x,cy+s*4.74,base-.03);b=field(x,.36,s)
            beam(a,b,.15,.161,'timber',CHAR);beam((cx+x,cy,base+.38),field(x,.63,s),.116,.114,'timber',OAK)
            box((cx+x,cy+4.85*s,base-.21),(.56,.66,.309),'peel',LIME)
            beam((cx+x,cy+s*4.86,base-1.49),(cx+x,cy+s*3.31,base),.141,.145,'timber',CHAR)
    # Last truss has torn its masonry shoe out of the wall. The heel now sits in the debris.
    toe=(-3.81,37.01,z+1.87);pivot=(-2.48,35.35,z+4.39)
    beam(pivot,toe,.286,.299,'timber',OAK);beam((-2.56,35.4,z+4.3),(-1.57,37.56,z+6.1),.127,.194,'plank',CHAR)
    beam((-6.67,45.29,e-.41),(-6.67,40.55,e-.43),.207,.227,'timber',CHAR)
    beam((-6.67,40.55,e-.43),(-6.64,35.53,e-1.166),.213,.247,'timber',CHAR)
    for a,b,h in [((-6.68,40.51,e-.39),(-3.78,37.22,z+2.09),1.01),((-9.57,36.35,e-.3),(-6.65,35.57,e-1.18),.62),((-1.42,37.83,e-.33),(-1.36,43.61,e-.27),1.38)]:wire(a,b,h,.018,'iron',.28,18)

def remains(cx,cy,z):
    group('inside');floor=z+.77;r=Random(617);u=r.uniform
    a=apron(-4.51,36.56,2.46,2.04,1.56,-.26,floor,252)
    b=apron(-6.36,37.16,1.68,1.59,.68,-.5,floor,109)
    apron(-6.89,44.44,2.15,1.02,.94,.17,floor,122)
    apron(-12.96,44.12,1.13,1.44,.45,.11,floor,54)
    apron(-2.32,44.13,1.47,.83,.53,.34,floor,62)
    collapsed_panel((-2.43,35.42,z+4.34),a(-.51,.51),1.85,roll=.49)
    collapsed_panel((-5.91,35.93,z+1.81),b(-.46,.28),1.36,slate=False,roll=-.38)
    beam((-7.08,35.72,z+1.66),(-4.5,38.57,floor+.073),.174,.258,'timber',CHAR)
    beam((-3.26,36.78,floor+.46),(-6.19,39.36,floor+.061),.136,.18,'timber',OAK)
    # Fallen wedge-shaped arch blocks; each was cut to the radius of the missing window head.
    for i in range(7):
        t=i*.4;pos=a(.59*cos(t),.69*sin(t));F=Frame(mad(pos,Z,.12),a=t+.45,b=u(-.42,.36),c=u(-.42,.36))
        extrude(F,Polygon([(-.135,-.123),(.135,-.123),(.173,.121),(-.178,.121)]),.327,'peel',mul(LIME,u(.67,1.1)),False,edge='stone')
    # Roofing and leaf fragments trace where rain is now falling across the nave.
    for i in range(243):
        x=u(-9.7,-1.08);y=u(37.73,44.5)
        if (y-40.45)**2+(x+5.15)**2>u(5.5,19):continue
        s=u(.031,.213)*(1.0 if abs(y-40.7)>.84 else .53)
        shard((x,y,floor+.012),(s,s*u(.31,.86),u(.008,.042)),r.choice(['roof','lime','plank','brick2']),mul(LIME,u(.51,1.14)),r,.21)
    # Ragged cloth high at the north opening, mineral-black damp line at the foot of the choir.
    N=Frame((cx,cy+5.1,z+.7),pi)
    for xx in [-6.94,-3.41,.42,3.65,6.53]:creeper(N,xx,.372,4.88,u(1.73,3.4),.86,6)
    curtain(N,3.35,.46,4.63,.66,2.97,(.41,.19,.131))
    group('chapel')
    front=Frame((cx,cy-5.1,z+.7))
    for x,length in [(-7.15,2.5),(-3.19,3.67),(-.24,2.44),(4.83,2.51),(6.61,4.04)]:
        creeper(front,x,-.58,5.95 if x<0 or x>4.6 else 4.28,length,.95,9)
    # The same collapse spills beyond the plinth and buries the southern buttress base.
    outside=apron(-4.23,34.56,2.62,2.19,1.79,.19,None,284)
    apron(-6.29,34.22,1.81,1.28,.87,-.19,None,126)
    apron(-1.62,34.70,1.37,1.69,.71,.15,None,86)
    collapsed_panel((-3.37,35.34,z+3.18),outside(-.58,-.49),1.61,roll=-.53)
    beam((-5.44,35.37,z+2.44),outside(-.62,-.35),.231,.208,'timber',OAK)
    # The lower half of a detached shaft still has its stone base and brick core.
    F=Frame(outside(.46,-.27),a=-.63,b=-.45,c=.38)
    F.box(.22,0,.05,1.61,.52,.46,'brick',(.74,.69,.55))
    for x0 in [.82,1.0]:F.box(x0,0,.07,.154,.71,.68,'peel',LIME)
    # A north-side scar is visible when walking back from the aid post.
    apron(-6.73,46.18,2.42,1.37,1.04,-.11,None,139)
    shot('breach_lane',(-6.27,30.64,1.91),(-4.47,36.92,3.72),62)
    shot('breach_inside',(-9.83,41.21,2.74),(-4.57,36.55,3.13),61)
    shot('rain_in_nave',(-1.22,41.49,2.76),(-8.38,40.63,3.31),62)

def cemetery():
    r=Random(32169);u=r.uniform
    for i,(x,y) in enumerate([(-18.2,30.3),(-20.6,34.0),(-18.43,35.7),(-20.4,38.6),(-20.35,43.3),(-21,45.4),(-17.6,48.1),(-21.2,50.1),(-18.2,46.18),(-19.23,32.33),(-21.31,31.67)]):
        z=ground(x,y);a=u(-.19,.23);F=Frame((x,y,z-.06),a=a,b=u(-.17,.16),c=u(-.26,.18) if i not in [1,7] else 1.16)
        box((x,y,z+.014),(.81,1.61,.174),'stone',(.593,.55,.47),a=a,b=u(-.15,.06),c=u(-.04,.07))
        F.box(0,0,.211,.764,.477,.371,'moss',(.72,.67,.59),True)
        if i%3==0:
            F.box(0,0,.94,.164,.18,1.36,'peel',LIME,True)
            for h,w in [(1.29,.79),(1.51,.43)]:F.box(0,0,h,w,.179,.113,'stone',LIME)
        else:
            h=u(.67,1.06);w=u(.47,.66)
            extrude(F,arch(0,.281,w,h,w/2),.183,'stone',(.641,.635,.57),True,edge='peel')
            F.box(0,-.115,.28+h*.59,.07,.068,.293,'peel',LIME);F.box(0,-.115,.28+h*.63,.22,.068,.047,'peel',LIME)
        if i%2:apron(x+.31,y-.23,.83,.64,.236,a,None,16)

def choir(F,q):
    """Lost rose light. Cut-through stone oculus, recessed ironwork, coloured glass fragments.
    F points into the nave on its front face. The apse has a shallow, torn zinc conch."""
    r=Random(77181);u=r.uniform;h=7.21
    for k in [-1,1]:
        for n,rad,width,mat in [(28,1.13,.188,'peel'),(32,1.324,.068,'brick2'),(36,1.403,.103,'stone')]:
            for j in range(n):
                if (k>0 and j in [5,6,7]) or (rad>1.3 and j in [17,18]):continue
                a=tau*(j+.026)/n;b=tau*(j+.975)/n
                pts=[(cos(phi)*rr,h+sin(phi)*rr) for rr,phi in [(rad,a),(rad+width,a),(rad+width,b),(rad,b)]]
                extrude(F,Polygon(pts),.188,mat,mul(LIME,u(.69,1.09)),False,k*.326,edge='brick2')
        for side in [-1,1]:
            F.beam((side*4.97,k*.345,6.22),(0,k*.345,10.13),.151,.189,'peel',LIME)
            F.beam((side*4.75,k*.346,6.13),(0,k*.346,9.82),.092,.085,'brick2',CLAY)
            F.box(side*3.66,k*.316,5.486,.383,.285,2.28,'brick2',CLAY)
            for z0,w0 in [(4.38,.607),(6.57,.62),(6.38,.538)]:F.box(side*3.66,k*.359,z0,w0,.312,.124,'peel',LIME)
    def p(a,rad,dep=.044):return F.p(cos(a)*rad,dep,h+sin(a)*rad)
    for rad,wi in [(.221,.044),(.882,.047),(1.119,.063)]:
        for j in range(24):
            if j in [16,17] and rad==.882:continue
            beam(p(tau*j/24,rad),p(tau*(j+1)/24,rad),wi,wi,'iron',IRON)
    for j in range(12):
        a=tau*j/12;b=tau*(j+1)/12
        if j!=9:beam(p(a,.184),p(a,1.139),.046,.038,'iron',IRON)
        if j in [1,2,3,6,10]:
            both([p(a,.91),p(a,1.105),p(b,1.105),p(b,r.uniform(.92,1.08))],'glass',(.27,.35,.29))
        if j in [0,1,3,4,7,11]:
            both([p(a,.867),p(a,u(.42,.74)),p(a+.19,u(.56,.88)),p(b,.86)],'blue' if j%2 else 'red',(.38,.399,.35))
    for a0,e in [((.87,8.01),(2.61,7.35)),((-.89,6.57),(-2.64,4.19)),((1.46,6.68),(2.18,5.32))]:fissure(F,q,.60,a0,e,.024)
    # Ruptured half dome above the sanctuary, standing seams continue over the facets.
    cx,cy,cz=F.o
    def conch(a,t):
        rad=3.59*cos(t*pi*.5);return (cx+cos(a)*rad,cy+sin(a)*rad,cz+5.47+sin(t*pi*.5)*1.01+.144*sin(a*2)*(1-t))
    for j in range(20):
        a=-pi/2+j*pi/20;b=a+pi/20
        for k in range(7):
            if 6<=j<=11 and k>abs(8-j)-1:continue
            t=k/7;tt=(k+1)/7;vs=[conch(a,t),conch(b,t),conch(b,tt),conch(a,tt)]
            if k==6:vs=vs[:3]
            face(vs,'tarnish',mul((.329,.396,.344),u(.85,1.12)));face([mad(v,Z,-.092) for v in vs[::-1]],'peel',(.51,.457,.36))
            beam(vs[0],conch(a,tt),.051,.063,'iron',IRON)
        outer=conch(a,0.);next0=conch(b,0.)
        beam(mad(outer,Z,-.144),mad(next0,Z,-.144),.34,.281,'peel',LIME)
        if j%4==0:
            base=(cx+cos(a)*3.31,cy+sin(a)*3.31,cz-.34)
            beam(base,mad(outer,Z,-.185),.407,.53,'brick2',CLAY)
            for h0 in [.43,1.31,5.18]:
                v=mix(base,outer,h0/5.74);box(v,(.53,.641,.157),'peel',LIME,a=a)
    shot('choir_light',(-8.73,40.46,2.69),(1.64,40.51,5.24),66)
    shot('east_end',(9.35,36.33,1.75),(-1.38,40.05,4.73),66)
