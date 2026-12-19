"""The washed-out railway, keeper's gangway and No. 2 pumping station, in survey metres."""
from kit import *
import land
from land import ground
from floodplain import spill, splinter, tuft

r=Random(198105); u=r.uniform
rust=(.67,.42,.28);steel=(.47,.49,.46);dark=(.32,.33,.31);cream=(.90,.83,.68)
brick=(.88,.74,.61);green=(.39,.62,.57);wood=(.53,.47,.37)
A=43.37; B=38.60; SILL=.82

def pipe(points,radius,t=steel,mat='tarnish',n=12):
    for p,q in zip(points,points[1:]):
        v=unit(sub(q,p));tube(mad(p,v,-.004),mad(q,v,.004),radius,mat,t,n)

def collar(p,axis,R,bolts=8,t=rust):
    i=unit(axis);j=unit(cross(i,Z if abs(i[2])<.9 else X));k=cross(i,j)
    for z in (-1,1):tube(mad(p,i,.003*z),mad(p,i,.044*z),R*1.38,'tarnish',t,16)
    for l in range(bolts):
        a=tau*l/bolts;s=mad(mad(p,j,R*1.16*cos(a)),k,R*1.16*sin(a))
        tube(mad(s,i,-.06),mad(s,i,.061),min(.025,R*.098),'tarnish',cream,6)

def wheel(p,R,vertical=False):
    i=X;j=Z if vertical else Y;k=Y if vertical else Z
    def pt(a):return mad(mad(p,i,R*cos(a)),j,R*sin(a))
    for l in range(24):
        a=l*tau/24;tube(pt(a-.012),pt(a+tau/24+.012),R*.066,'red',(.83,.45,.33),6)
        if l%4==0:tube(p,pt(a),R*.038,'red',rust,6)
    tube(mad(p,k,-.072),mad(p,k,.078),R*.19,'tarnish',rust,9)

def placard(F,w,material):
    F.box(0,0,0,w,.049,w*.195,'tarnish',rust)
    F.plane(0,-.026,0,w*.99,w*.184,material,cream)
    for s in (-1,1):F.rod((s*w*.47,-.024,0),(s*w*.47,-.039,0),.016,'tarnish',steel,6)

def washout():
    # The first severed span twists and sinks, the next bay rests against a sheared pier.
    for side in (-1,1):
        def seat(t):return (48.52+10.35*t,71.4+side*(1.54-.23*t)+.96*t*t,1.095-4.46*t+.82*t*t+side*.81*t)
        for j in range(7):
            a=seat(j/7);b=seat((j+1)/7)
            for dz,w,d in ((-.48,.16,.55),(-.23,.38,.074),(-.79,.37,.078)):
                beam(mad(a,Z,dz),mad(b,Z,dz),w,d,'tarnish',steel)
        # Buckled upper chords and bent webs still meet their torn gussets.
        upper=[(48.2,71.4+side*1.57,4.12),(50.55,71.48+side*1.69,3.46+.24*side),(51.8,72.04+side*1.62,1.55+.43*side),(55.37,72.15+side*1.52,.38+.81*side),(58.88,72.40+side*1.41,-.76+.65*side)]
        for j,(a,b) in enumerate(zip(upper,upper[1:])):
            beam(a,b,.193,.208,'tarnish',steel)
            heel=seat((0,.22,.34,.66)[j]);beam(heel,b,.12,.14,'tarnish',rust)
            if j>0:beam(heel,a,.127,.112,'tarnish',steel)
            box((b[0],b[1],b[2]),(.45,.235,.42),'tarnish',rust,b=-.41)
            for k in (-.13,.13):
                for h in (-.105,.105):tube((b[0]+k,b[1],b[2]+h),(b[0]+k,b[1]-.155*side,b[2]+h),.028,'tarnish',cream,6)
        wire(upper[0],upper[3],1.33,.018,'black',.57)
        for j in range(9):
            def rail(t):return (48.11+t*(4.7+side*.97),71.4+side*(.78+.57*t*t)+.17*sin(t*5),1.15-2.5*t*t+.26*sin(4.4*t)*side)
            a,b=rail(j/9),rail((j+1)/9)
            beam(a,b,.055,.115,'tarnish',rust);beam(mad(a,Z,.045),mad(b,Z,.045),.112,.048,'tarnish',steel)
        for j in (0,1,2,3,4,5,6,7,8):
            px=48.62+u(.02,.63);pz=.23+.068*j
            face([(48.21,71.4+side*1.57,pz),(px,71.4+side*1.65,pz-.14),(48.3,71.4+side*1.58,pz+.11)],'tarnish',rust)
    for j in range(1,31):
        t=j/31
        if j in (4,5,8,11,13,19,20,21):continue
        beam((48.5+10.35*t,69.84+.87*t*t,1.-5.29*t+.82*t*t),(48.5+10.35*t+u(-.18,.18),72.99+.85*t*t,1.-3.66*t+.82*t*t),.266,.18,'timber',mul(wood,u(.66,1.2)))
    for x,off,z in ((59.5,.9,-1.07),(71.8,0,.26),(84.7,0,.18)):
        box((x,71.4+off,z-2.7),(1.33,4.36,5.42),'cement',steel,b=-.12 if off else 0)
        box((x,71.4+off,z),(1.68,4.67,.38),'stone',.58)
        for s in (-1,1):box((x,71.4+off+s*1.55,z+.33),(.52,.75,.31),'tarnish',rust)
    # A snag of damaged rail at the lip stops the player before the folded sleepers.
    for j in range(2):beam((48.11,69.92,1.27+j*.28),(48.32,72.93,1.45+j*.26),.095,.12,'tarnish',rust,True)
    for x in (16,28.88,41.76,48.3,71.8,84.7):
        for s in (-1,1):
            box((x,71.4+s*2.11,-.98),(1.23,.17,1.24),'moss',.47)
            for j in range(7):splinter(x+u(-.84,.84),71.4+s*u(2.,2.43),-1.68,u(.21,.8),'rock',.42)
    placard(Frame((44.94,72.96,2.76),-pi/2),1.56,'pipe_enamel')
    mark('铁路桥 · 断口',(46.3,71.4),5.3)
    shot('north_washout',(46.17,71.49,2.71),(53.7,71.95,1.05),56)

def height(y):return 1.095-1.075*clamp((y-72.93)/5.87)+.629*clamp((y-99.5)/6.)

def railing(p,q):
    L=length(sub(q,p));count=ceil(L/2.17)
    for j in range(count+1):
        a=mix(p,q,j/count);tube(mad(a,Z,-.21),mad(a,Z,1.02),.041,'tarnish',rust,7)
        box(mad(a,Z,.09),(.12,.125,.18),'tarnish',steel)
        tube(mad(a,Z,.71),mad(a,Z,.85),.043,'red',(.94,.45,.21),7)
    beam(mad(p,Z,.54),mad(q,Z,.54),.078,1.11,None,W,True)
    tube(mad(p,Z,.98),mad(q,Z,.98),.036,'tarnish',steel,8)
    beam(mad(p,Z,.035),mad(q,Z,.035),.056,.12,'tarnish',rust)
    wire(mad(p,Z,.55),mad(q,Z,.55),min(.32,L*.03),.016,'tarnish',rust,12)

def catwalk():
    # Stepped-down gangway follows the low-pressure main, independently piled below the high truss.
    for x,a,b in ((A,72.93,78.8),(A,78.8,87.4),(B,90.4,99.5),(B,99.5,105.5)):
        ha,hb=height(a),height(b);slope=atan2(hb-ha,b-a)
        collision([(x-1.10,a,ha),(x+1.10,a,ha),(x+1.10,b,hb),(x-1.10,b,hb)])
        count=round((b-a)/.251);length0=(b-a)/count
        for j in range(count):
            y=a+(j+.5)*length0;z=height(y);w=2.26+u(-.045,.049)
            box((x+u(-.024,.024),y,z-.049),(w,length0/cos(slope)-u(.006,.019),.1),'plank' if j%5 else 'timber',mul(wood,u(.76,1.23)),c=slope)
            if j%3==1:
                for s in (-.89,.89):tube((x+s,y,z-.012),(x+s,y,z+.006),.017,'tarnish',rust,6)
        for s in (-1,1):
            xx=x+s*.91
            for dz,w,d in ((-.26,.12,.325),(-.405,.25,.052),(-.122,.25,.053)):
                beam((xx,a,ha+dz),(xx,b,hb+dz),w,d,'tarnish',steel)
            railing((x+s*1.066,a,ha),(x+s*1.066,b,hb))
        # Paired mains, brackets and flange rings.
        for s,R in ((1,.23),(-1,.099)):
            xx=x+1.38*s;tube((xx,a,ha-.31),(xx,b,hb-.31),R,'tarnish',green if s==1 else rust,14)
            for t in (.13,.78):collar(mix((xx,a,ha-.31),(xx,b,hb-.31),t), (0,b-a,hb-ha),R,6)
    for x,y in ((A,73.55),(A,78.8),(A,83.1),(A,87.35),(B,90.5),(B,95.1),(B,99.5),(B,103.5)):
        z=height(y);box((x,y,z-.52),(3.46,.29,.22),'tarnish',steel)
        for s in (-1,1):
            a=x+s*.88;tube((a,y,-5.1),(a,y,z-.54),.183,'tarnish',rust,10)
            tube((a,y,-2.),(a,y,-1.12),.206,'moss',.41,10)
            beam((a,y,z-.65),(x-s*.88,y,-2.1),.12,.12,'tarnish',steel)
            box((x+s*1.39,y,z-.49),(.38,.17,.17),'tarnish',rust)
    # The two decks meet at a concrete valve chamber. Railings leave both mouths clear.
    box((41.,88.9,-2.46),(7.46,3.,4.96),'cement',.59,True)
    for i in range(13):
        x=37.6+i*.56;box((x,88.9,.018),(.553,2.96,.015),'cement',u(.59,.92))
    for p,q in [((37.35,87.47),(42.305,87.47)),((37.35,87.47),(37.35,90.34)),((44.64,87.47),(44.64,90.34)),((39.665,90.34),(44.64,90.34))]:railing((*p,.02),(*q,.02))
    for x,y in ((43.5,89.91),(40.1,87.86)):
        tube((x,y,-.1),(x,y,.73),.217,'tarnish',green,16);collar((x,y,.36),Z,.22)
        tube((x,y,.7),(x,y,1.15),.051,'tarnish',steel,9);wheel((x,y,1.14),.37)
    # Counterweighted service davit and a single loose line over the water.
    for x in (41.23,41.56):
        tube((x,90.15,-.15),(x,90.15,3.36),.098,'tarnish',rust,9, col=True)
        beam((x,90.15,2.02),(x,91.52,3.36),.085,.092,'tarnish',steel)
        beam((x,89.52,3.34),(x,92.18,3.34),.14,.161,'tarnish',steel)
    tube((41.07,92.,3.37),(41.72,92.,3.37),.18,'tarnish',rust,12)
    pipe([(41.4,90.17,.87),(41.4,92,3.52),(41.4,92.09,.38)],.018,dark)
    box((41.4,92.08,.29),(.13,.13,.22),'red',rust)
    # Service line: uneven poles and sagging wire give the low crossing a silhouette.
    prev=None
    for x,y in ((A,73.5),(A,83.1),(B,90.46),(B,99.5),(B,105.45)):
        z=height(y);px=x-1.06;top=(px+u(-.13,.13),y,z+u(3.24,3.91))
        tube((px,y,z-.44),top,.072,'tarnish',steel,8,.051)
        beam(mad(top,X,-.38),mad(top,X,.36),.062,.071,'tarnish',rust)
        for k in (-.28,.23):
            tube(mad(top,X,k),add(top,(k,0,.11)),.056,'glass',green,8)
            if prev:wire(add(prev,(k,0,.1)),add(top,(k,0,.1)),.52,.013,'black',.5)
        prev=top
    # Riveted sill at the northern end, founded below the eroded shore.
    box((B,104.56,-1.71),(3.2,1.8,4.32),'stone',.55)
    mark('北向检修道',(A,79.2),7.4);mark('河心阀台',(41,88.8),6.7);mark('北岸上水管线',(B,99.1),7.1)
    shot('north_descent',(A,72.19,2.705),(42.5,90.25,1.9),57)
    shot('north_valves',(43.43,87.75,1.63),(38.8,90.24,1.18),59)
    shot('north_approach',(38.6,94.31,1.63),(35.38,111.13,4.54),51)
    shot('north_return',(A,81.08,1.63),(47.64,71.5,1.5),58)

def window(F,x,w=2.23,base=1.16,h=4.40):
    # Segmental relieving arch, radial transom and remnants of putty-set panes.
    rise=.67;z=base+h-rise
    archband(F,x,0,base,w,h,.226,.63,'brick2',(.86,.64,.47),curve=rise,steps=18,blocks=True)
    F.box(x,0,base-.095,w+.68,.84,.188,'stone',cream)
    for i in range(5):
        a=pi*i/4;F.beam((x,0,z),(x+.5*w*cos(a),0,z+rise*sin(a)),.042,.043,'tarnish',dark)
        F.box(x+w*(i/4-.5),0,(base+z)/2,.045,.079,z-base,'tarnish',dark)
    for j in range(7):F.box(x,0,base+(z-base)*j/6,w,.076,.044 if j not in (3,6) else .078,'tarnish',dark)
    for i in range(4):
        for j in range(6):
            a=x+w*(i/4-.5);b=a+w*.25;lo=base+j*(z-base)/6;hi=lo+(z-base)/6
            if r.random()<.24:face([F.p(k,.006,h) for k,h in [(a,lo),(b,lo),(b,hi),(a,hi)]],'sash')
            elif r.random()<.31:
                for pts in [[(a,0,lo),(b,0,lo),(a+.14,0,lo+u(.06,.39))],[(b,0,hi),(a,0,hi),(b-.065,0,hi-u(.02,.28))]]:
                    face([F.p(*p) for p in pts],'sash')

def breach(F,path,depth=.51):
    # Whole brick courses tear back; each step exposes the bonded inner and outer leaves.
    steps=[]
    for (x,z),(a,b) in zip(path,path[1:]):
        n=max(2,round(hypot(x-a,z-b)/.17))
        for j in range(n):
            t=j/n;xx=x+(a-x)*t+u(-.11,.11);zz=round((z+(b-z)*t)/.097)*.097
            if steps:steps.append((xx,steps[-1][1]))
            steps.append((xx,zz))
            if j%2==1 and zz<8.85:
                F.box(xx,u(-.13,.13),zz-.067,u(.18,.37),depth*u(.78,1.),.092,'brick2',mul(brick,u(.61,1.1)))
    return steps+[path[-1]]

def ramp(a,b,width):
    d=sub(b,a);j=unit(cross(Z,d));s=mul(j,width/2)
    face([sub(a,s),sub(b,s),add(b,s),add(a,s)],'stone',.77,True)
    for k in (-1,1):
        v=mad(a,s,k);w=mad(b,s,k)
        beam(mad(v,Z,-.104),mad(w,Z,-.104),.155,.23,'brick2',brick)
    for k in range(6):
        p=mix(a,b,(k+.5)/6);beam(mad(p,j,-width*.455),mad(p,j,width*.455),.024,.016,'cement',.43)

def pump_shell():
    group('town')
    box((36,115.5,.19),(14.02,11.02,1.22),'stone',.67,True)
    # Worn floor blocks on the intact foundation. Flush thresholds at both openings.
    for i in range(14):
        for j in range(11):box((29.5+i,110.5+j,.807),(.991,.992,.026),'tile',mul((.68,.66,.56),u(.79,1.09)))
    ramp((36,107.94,.568),(36,110.12,.82),2.43);ramp((26.75,116,.54),(29.08,116,.82),2.32)
    south=Frame((36,110,SILL));north=Frame((36,121,SILL),pi)
    west=Frame((29,115.5,SILL),-pi/2);east=Frame((43,115.5,SILL),pi/2)
    gable=Polygon([(-7.25,-.56),(7.25,-.56),(7.25,6.56),(0,9.54),(-7.25,6.56)])
    notch=breach(south,[(2.31,8.47),(2.82,6.86),(3.46,6.24),(3.13,5.24),(3.88,4.31),(3.58,3.27),(4.54,2.16),(5.82,1.53),(7.48,.47)])
    gap=Polygon(notch+[(8.,.5),(8.,10.),(2.29,10.)]).buffer(0)
    front=gable.difference(gap).difference(arch(0,-.12,2.56,3.88,.54))
    for x in (-4.22,):front=front.difference(arch(x,1.16,2.45,4.4,.67));window(south,x,2.45)
    vent=Point(0,6.94).buffer(.92,quad_segs=26)
    extrude(south,front.difference(vent),.56,'brick',brick,True,edge='brick2',back='peel')
    for i in range(32):
        a=tau*i/32;z=SILL+6.94+1.067*sin(a)
        box((36+1.067*cos(a),110,z),(.278,.689,.198),'brick2',mul(brick,u(.74,1.17)),b=a)
    for k in range(-5,6):
        z=k*.157;box((36,109.99,SILL+6.94+z),(2*sqrt(.92**2-z*z),.147,.063),'tarnish',green,c=-.24)
    archband(south,0,0,0,2.56,3.76,.29,.79,'brick2',brick,curve=.54,blocks=True)
    south.box(0,-.19,3.19,2.57,.16,.136,'tarnish',steel)
    for i in range(7):south.box((i-3)*.35,-.09,3.36,.048,.071,.31,'tarnish',steel)
    placard(Frame((36,109.597,5.61)),3.78,'pump_enamel')
    for s in (-1,1):
        for z in (4.21,5.26):south.box(s*1.49,-.29,z,.079,.19,1.19,'tarnish',steel)
    # Left door hangs on its hinges outside the clear opening.
    leaf=Frame((34.72,109.75,SILL),-2.29)
    leaf.box(.627,0,1.55,1.24,.095,3.05,'blue',green,True)
    for z in (.26,1.43,2.77):leaf.box(.625,.065,z,1.24,.045,.086,'tarnish',rust)
    for j in range(8):leaf.box(.087+.154*j,-.062,1.57,.029,.035,2.96,'tarnish',green)
    back=gable
    for x in (-4.42,0,4.42):back=back.difference(arch(x,1.16,2.23,4.4,.67));window(north,x)
    extrude(north,back,.54,'brick',mul(brick,.84),True,edge='brick2',back='peel')
    for F,side in ((west,-1),(east,1)):
        wall=rect(-5.5,-.52,5.5,6.56)
        if side<0:
            wall=wall.difference(arch(-.5,-.25,2.36,3.62,.51));archband(F,-.5,0,0,2.36,3.37,.27,.72,'stone',cream,curve=.51,blocks=True)
        else:
            pts=breach(F,[(-5.74,.47),(-4.23,.86),(-2.58,.47),(-1.79,1.49),(-1.15,2.51),(-.32,2.68),(.35,4.62),(1.34,5.25),(1.53,6.78)])
            wall=wall.difference(Polygon(pts+[(1.5,7.2),(-6.,7.2),(-6.,.47)]).buffer(0))
        for x in ((-3.76,3.4) if side<0 else (3.44,)):
            wall=wall.difference(arch(x,1.16,2.23,4.4,.67));window(F,x)
        extrude(F,wall,.54,'brick',mul(brick,.91),True,edge='brick2',back='peel')
    # Buttresses and stepped corbel table. No cornice spanning the hole.
    for F,pillars,bays in ((south,[-6.72,-2.11,2.09],[(-7.25,2.75)]),(north,[-6.72,-2.2,2.2,6.72],[(-7.25,7.25)]),(west,[-5.1,-2.18,1.55,5.15],[(-5.5,5.5)]),(east,[1.95,5.12],[(1.68,5.5)])):
        for x in pillars:
            for z,w,d,h,m in ((.34,.98,.91,1.18,'stone'),(1.01,.83,.83,.2,'stone'),(3.63,.67,.76,5.09,'brick2'),(6.22,.82,.87,.25,'stone')):
                F.box(x,0,z,w,d,h,m,mul(brick,.94),True)
        for a,b in bays:
            for z,d,h,m in ((6.33,.74,.19,'brick2'),(6.56,.91,.19,'stone')):F.box((a+b)/2,0,z,b-a,d,h,m,brick)
            for j in range(int((b-a)/.39)):F.box(a+j*.39+.19,-.32,6.13,.22,.17,.23,'brick2',mul(brick,u(.7,1.12)))
    # Independent roof planes terminate on a stepped, wind-torn line. Broken panels rest in the breach.
    for s in (-1,1):
        for j in range(24):
            ya=109.5+j*.5;yb=ya+.5
            far=7.51 if s<0 or ya>117.1 else clamp(2.46+.51*(ya-110)+u(-.49,.39),1.23,6.45)
            if s<0 and 113.1<ya<115.6:far=u(5.2,6.54)
            a=(36,ya+.248,10.52);b=(36+s*far,ya+.248,10.52-far*.411)
            beam(a,b,.493,.118,'roof',mul((.53,.53,.51),u(.68,1.18)))
            if j%2==0:beam(mad(a,Z,-.18),mad(b,Z,-.18),.157,.263,'timber',wood)
    for y in (110.35,113.2,116.0,118.46,120.57):
        q=7.04 if y>=118 else 1.93+.52*(y-110.)
        beam((29,y,7.04),(36+q,y,7.04),.19,.26,'tarnish',steel)
        for x in (-6.93,q):
            beam((36+x,y,7.06),(36,y,10.23),.148,.176,'tarnish',rust)
            beam((36+x*.5,y,7.05),(36+x*.5,y,8.61),.081,.115,'tarnish',steel)
            beam((36+x*.5,y,8.61),(36,y,7.04),.083,.104,'tarnish',steel)
        beam((36,y,7.04),(36,y,10.28),.111,.14,'tarnish',steel)
    beam((36,109.42,10.55),(36,121.62,10.55),.31,.2,'tin',steel)
    # Fallen corner. A wedge of aggregate bears intact chunks of roof and snapped purlins.
    # Model the settlement fan as a continuous irregular bearing surface. Litter and
    # large panels are sampled on it rather than distributed above an arbitrary plane.
    def fan(x,y):
        base=max(ground(x,y)-.09, .77 if x<43.1 and y>109.92 else -3.)
        d=((x-41.56+.28*(y-112.1))/4.24)**2+((y-112.14)/4.33)**2
        c=1.92*max(0.,1-d)**1.64
        return base+c*(.95+.128*sin(x*3.9+y*2.6)+.097*cos(y*6.3-x*2.34))
    xs=np.arange(36.25,46.51,.25);ys=np.arange(107.5,116.76,.25)
    zz=np.array([[fan(x,y) for x in xs] for y in ys])
    land.grid_mesh(xs,ys,zz,'dust',True)
    for _ in range(985):
        x=u(37.1,46.35);y=u(107.85,116.42);z=fan(x,y)
        if z<.55:continue
        if r.random()<.48:box((x,y,z-.018),(u(.18,.44),.159,.119),'brick2',mul(brick,u(.51,1.27)),a=u(0,3),b=u(-.66,.68),c=u(-.51,.49))
        else:splinter(x,y,z-.054,u(.13,.78),'stone',u(.37,.87))
    for x,y,w,d,a,b in [(40.24,110.45,1.57,.92,-.48,.38),(43.6,113.68,1.8,.79,.68,-.56),(41.32,109.93,1.64,1.06,-.17,.39),(39.56,112.62,1.47,.59,-.71,.56),(43.21,111.96,1.43,.7,1.13,-.26)]:
        box((x,y,fan(x,y)),(w,d,.46),'brick2',mul(brick,.74),True,a=a,b=b,c=-.17)
    # A torn panel curls down from a surviving purlin. Detached slate strips lie crosswise in the fan.
    for j in range(8):
        t=j/7;ax=39.29+1.33*t;ay=111.45+2.42*t;az=10.32-(ax-36)*.411
        a=(ax,ay,az);b=(42.31+.68*t,111.66+2.06*t,4.82+u(-.42,.36)+.52*t)
        c=(42.82+1.01*t,111.85+2.03*t,fan(42.82+1.01*t,111.85+2.03*t))
        if j!=2:beam(a,b,.39,.086,'roof',mul(steel,u(.62,1.04)))
        if j in (0,3,7):
            beam(a,c,.17,.19,'timber',wood,True)
            for k in (0,.45,.68):
                d=mix(a,c,k);beam(d,add(d,(.36,.45,-.015)),.092,.068,'timber',wood)
        if j in (0,1,4,5,6):beam(b,c,.398,.09,'roof',mul(steel,u(.59,.93)))
    for a,b in [((38.78,109.11),(42.55,112.7)),((40.57,112.38),(44.28,109.16)),((43.93,115.23),(41.8,110.59)),((38.63,113.12),(41.66,109.68))]:
        beam((*a,fan(*a)+.05),(*b,fan(*b)+.07),.22,.26,'timber',wood,True)
    for p,q in [((39.21,111.25,8.99),(43.08,113.13,1.9)),((41.66,116.0,7.1),(43.9,112.7,1.4)),((36.,113.2,7.01),(41.23,111.94,1.88))]:
        beam(p,q,.163,.218,'tarnish',rust,True)
    for x,y,s in ((40,109.45,2.),(42.8,108.9,2.34),(44.8,111.5,2.2),(45.1,114.3,2.51),(30.21,109.95,1.79),(28.61,113.59,1.58)):
        spill(x,y,None,s,83)
    wire((31.1,110.05,7.2),(35.5,115.88,7.05),2.45,.025,'black',dark)
    wire((36,116,7.06),(41.4,116.1,7.06),3.03,.022,'black',dark)
    mark('北岸 · 二号泵房',(35.9,115.1),9.1)
    shot('north_portal',(33.03,106.67,2.12),(36.74,110.8,4.01),68)
    shot('north_collapse',(45.27,106.83,1.91),(39.85,112.36,4.26),65)

def machinery(streets):
    group('inside')
    # One working line and a stripped mate. The intake, volute, drive and delivery pipe share an axis.
    for x,y,num in [(32.38,113.34,0),(39.7,117.5,1)]:
        box((x,y,1.025),(2.08,3.77,.43),'cement',.69,True)
        box((x,y,1.29),(1.64,3.45,.12),'tarnish',steel,True)
        box((x,y,1.68),(1.07,2.69,.88),None,W,True)
        for s in (-1,1):
            beam((x+s*.42,y-1.44,1.42),(x+s*.42,y+1.47,1.42),.13,.29,'tarnish',rust)
            for k in (-1.43,0,1.43):tube((x+s*.695,y+k,1.3),(x+s*.695,y+k,1.43),.06,'tarnish',cream,6)
        for dy,h,a,b,t in [(-1.31,.16,.48,.71,rust),(-1.15,.38,.71,.7,green),(-.77,.26,.7,.41,green),(-.51,.17,.41,.26,steel),(-.34,.74,.126,.126,steel),(.33,1.06,.586,.586,green),(1.39,.14,.59,.48,steel)]:
            tube((x,y+dy,2.03),(x,y+dy+h,2.03),a,'tarnish',t,26,b)
        for j in range(24):
            a=j*tau/24;box((x+.61*cos(a),y+.87,2.03+.61*sin(a)),(.092,1.02,.032),'tarnish',green,b=a)
        for dy,R in ((-1.12,.57),(.35,.47),(1.35,.46)):collar((x,y+dy,2.03),Y,R,12)
        tube((x,y-1.29,2.03),(x,y-1.91,2.03),.275,'tarnish',steel,16)
        pipe([(x,y-1.90,2.03),(x,y-2.17,1.91),(x,y-2.29,1.67),(x,y-2.29,.69)],.28,green,n=16)
        collar((x,y-2.29,1.21),Z,.28);tube((x,y-2.29,.75),(x,y-2.29,1.96),.27,None,1,8,col=True)
        dx=1 if num else -1
        pipe([(x+dx*.45,y-.96,2.21),(x+dx*.86,y-.96,2.35),(x+dx*1.03,y-.96,2.67),(x+dx*1.03,y-.96,4.29),(x+dx*1.21,y-.96,4.58),(x+dx*1.5,y-.96,4.69),(x+dx*3.73,y-.96,4.69)],.197,green,n=16)
        for z in (2.84,3.51,4.19):collar((x+dx*1.03,y-.96,z),Z,.203)
        tube((x+dx*1.03,y-.96,3.15),(x+dx*1.03,y-1.42,3.15),.078,'tarnish',steel,10)
        wheel((x+dx*1.03,y-1.44,3.15),.327,True)
        xx=x-dx*.22;pipe([(xx,y-.98,2.46),(xx,y-.98,3.12)],.031,cream)
        tube((xx,y-.97,3.22),(xx,y-1.14,3.22),.171,'tarnish',steel,20)
        tube((xx,y-1.14,3.22),(xx,y-1.15,3.22),.146,'lime',cream,20)
        for j in range(15):
            q=-.45+j*.29;beam((xx+.112*cos(q),y-1.157,3.22+.112*sin(q)),(xx+.14*cos(q),y-1.157,3.22+.14*sin(q)),.011,.011,'black',dark)
        beam((xx,y-1.161,3.22),(xx+.092,y-1.161,3.29),.013,.013,'red',rust)
    # Crane lifting block and hanging hook over the rear work area.
    for x in (30.1,41.9):
        start=110.24 if x<36 else 117.21
        beam((x,start,6.25),(x,120.87,6.25),.24,.39,'tarnish',steel)
        for y in (start+.37,120.39):
            beam((x,y,.78),(x,y,6.29),.198,.23,'tarnish',steel,True)
            box((x,y,1.09),(.49,.52,.59),'cement',.66,True)
            beam((x,y,5.16),(x,y+(.91 if y<119 else -.91),6.19),.11,.123,'tarnish',rust)
    for y in (117.91,118.69):
        beam((29.71,y,6.4),(42.24,y,6.4),.28,.39,'red',rust)
        for z in (6.16,6.63):beam((29.71,y,z),(42.24,y,z),.46,.087,'tarnish',steel)
    box((34.4,118.32,6.6),(1.4,1.6,.49),'tarnish',steel)
    for x in (34.13,34.66):tube((x,118.34,6.43),(x,118.34,3.97),.027,'black',steel,7)
    box((34.4,118.34,3.84),(.71,.36,.396),'red',rust)
    pipe([(34.4,118.34,3.67),(34.4,118.34,3.45),(34.23,118.34,3.28),(34.33,118.34,3.04),(34.56,118.34,3.13),(34.63,118.34,3.28)],.046,steel)
    # A dead switchboard. Ceramic fusses, small meters, a lamp and a few torn conduits.
    for j in range(3):
        x=31.1+j*1.017;box((x,120.24,2.09),(.99,.65,2.52),'blue',green,True)
        box((x,119.89,2.25),(.81,.073,1.74),'tarnish',steel)
        box((x,119.838,2.79),(.54,.042,.34),'black',dark)
        for i in (-1,1):
            tube((x+i*.166,119.85,2.79),(x+i*.166,119.787,2.79),.118,'lime',cream,14)
            for z in (1.55,1.82,2.09):tube((x+i*.22,119.88,z),(x+i*.22,119.69,z),.068,'red',rust,9)
        for k in range(5):box((x,119.906,1.01+.056*k),(.69,.074,.026),'black',dark)
        wire((x,120.28,3.29),(x-.53,120.61,5.96),.55,.037,'black',steel)
    tube((31.,119.37,3.96),(31.,119.37,3.81),.29,'tarnish',dark,16,.42)
    tube((31.,119.37,3.85),(31.,119.37,3.57),.105,'signal',cream,12,.06)
    tube((31.,119.37,3.88),(31.,119.37,6.39),.022,'black',dark,8)
    add_light((31.,119.26,3.56),(1.,.56,.28),2.69,6.3,True)
    for x,y,a in [(30.22,112.67,22),(30.42,118.13,174),(41.53,119.42,-52)]:streets.prop('barrel_03',x,y,a,.95,-.018,[.54,.88,.54],z=.82)
    streets.prop('old_military_crate',32.85,118.62,17,.93,-.015,[1.29,.27,.61],z=.82)
    streets.prop('metal_jerrycan',33.97,118.93,9,1.05,-.017,z=.82)
    for x,y in ((30.12,114.13),(31.8,118.24),(38.43,112.33),(37.6,120.12),(41.55,115.8)):spill(x,y,.827,1.28,42)
    shot('north_hall',(36.08,111.53,2.42),(33.13,116.24,3.24),66)
    shot('north_pressure',(34.54,111.82,2.41),(32.12,112.52,2.63),54)
    shot('north_crane',(30.3,116.07,2.43),(39.97,116.89,3.51),62)
    shot('north_doorway',(35.95,114.65,2.43),(35.86,108.,2.24),48)

def northbank(streets):
    from winterwood import veteran
    pump_shell();machinery(streets)
    group('depot')
    # Retained edge of the reservoir, wraparound wing walls and surviving footing of a lookout.
    prev=None
    for j in range(15):
        x=8.+j*3.12;z=ground(x,124.6);height0=u(1.42,2.38)
        box((x,124.6,z-1.06),(3.11,.72,2.4+height0),'cement',u(.46,.8),True)
        box((x-1.43,124.29,z-.86),(.32,.77,3.31+height0),'stone',.54,True)
        anchor=(x-1.43,124.29,z+.36+height0/2)
        tube(mad(anchor,Z,-.36),mad(anchor,Z,.72),.042,'tarnish',rust,6)
        if prev:
            for k in range(3):wire(mad(prev,Z,k*.28),mad(anchor,Z,k*.28),.21,.012,'tarnish',rust)
        prev=anchor
    for j in range(7):
        x=19.78+j*1.09;box((x,104.57,-1.25),(1.1,.92,3.49),'stone',.63,True,a=u(-.053,.053))
        box((x,104.57,.524),(1.08,1.08,.24),'stone',.75,True,a=u(-.044,.045))
    for x in (20.05,23.83,26.15):
        tube((x,104.54,.63),(x,104.54,1.56),.072,'tarnish',rust,8,col=True)
    for x,x2 in ((20.05,23.83),(23.83,26.15)):wire((x,104.54,1.49),(x2,104.54,1.49),.36,.026,'tarnish',steel)
    # A tapered, banded brick stack. Its flue emerges at the north wall.
    x,y=46.42,118.78;z=ground(x,y)
    box((x,y,z+.97),(3.85,3.84,3.02),'stone',.69,True)
    for j in range(10):
        R=1.65-.067*j;h=z+2.38+j*1.67
        tube((x,y,h),(x,y,h+1.672),R,'brick',mul(brick,u(.72,.94)),26,R-.067,True)
        tube((x,y,h+.11),(x,y,h+.218),R+.025,'tarnish',dark,26)
    lathe(x,y,[(z+19.04,.98),(z+19.52,1.16),(z+19.72,1.17),(z+19.72,.77),(z+17.88,.77)],'brick2',.75,26,lambda i,j:i in (1,2,3,4,5) and j!=3)
    pipe([(42.9,118.77,3.36),(46.1,118.77,3.36)],.72,steel,n=18)
    for x in (43.45,44.71):collar((x,118.77,3.36),X,.73,16)
    for j in range(37):
        z1=z+2.+j*.46;xx=46.42-(1.65-.018*j*1.67)-.12
        tube((xx,118.51,z1),(xx,119.05,z1),.023,'tarnish',steel,7)
        for dy in (-.27,.27):tube((xx,118.78+dy,z1),(xx+.27,118.78+dy,z1),.02,'tarnish',steel,6)
    group('tree')
    for x,y,h,l in [(19.28,110.49,7.5,-.87),(15.67,116.77,9.6,.71),(24.46,120.8,10.1,-1.07),(50.4,112.9,8.66,.78),(48.61,110.12,6.73,.38),(12.54,120.56,7.96,-.85)]:veteran(x,y,ground(x,y),h,l)
    streets.prop('dead_tree_trunk_02',20.06,114.32,-37,.79,.11,[3.46,.476,.56])
    streets.prop('tree_stump_02',26.83,109.17,119,.94,-.032,[.53,.25,.49]);streets.prop('pine_roots',19.25,110.52,33,1.03,-.012)
    for i in range(150):
        x=u(13.,50.);y=u(100.,121.);z=ground(x,y)
        if -1.94<z<-.04 and not (36.6<x<40.6 or 20<x<26):
            size=u(.31,1.21);num=r.randint(1,6)
            streets.placements.append(dict(asset='rock_moss_set_01',piece='rock_moss_set_01_rock%02d'%num,position=[x,y,z-.18*size],rotation_degrees=[0,u(-180,180),0],scale=size))
    group('depot')
    # Broken remnants of a groyne and long pieces of stranded flood timber below the landing.
    for i in range(14):
        x=30.36+.21*i+u(-.11,.12);y=104.83-.36*i;h=u(-1.53,-.59)
        tube((x,y,-4.62),(x+u(-.28,.27),y,h),.111,'timber',wood,8,.077)
    for i in range(85):
        x=u(16.6,48.1);y=u(101.,109.3);z=ground(x,y)
        if -1.77<z<-.65:box((x,y,z+.046),(u(.33,1.39),.081,.09),'timber',mul(wood,u(.5,.9)),a=u(-.24,.91),b=u(-.21,.27))
    group('herb')
    for _ in range(1650):
        x=u(9,54);y=u(101.,125.);z=ground(x,y)
        if z< -1.91 or (28.38<x<43.71 and 109.59<y<121.5) or (x>36.88 and x<40.32 and y<106.5) or land.sample(land.road,x,y)>.65:continue
        if z>-.13 and sin(x*.84+y*.31)+cos(y*1.27-x*.28)<-.65:continue
        marsh=z<-.41
        for k in range(3 if not marsh else 7):
            a=x+u(-.5,.5);b=y+u(-.44,.44);h=ground(a,b)
            if h> -1.92:tuft(a,b,h,u(.47,1.54) if marsh else u(.15,.66),marsh)
    group('scatter')
    for _ in range(980):
        x=u(14.,52.);y=u(101.,123.);z=ground(x,y)
        if (28.8<x<43.6 and 109.81<y<121.6) or z< -1.87:continue
        splinter(x,y,z,u(.05,.19) if z>.15 else u(.16,.57),'rock',u(.38,.78))
    mark('旧系船台 · 回望圣堂',(23.,106.5),7.1);mark('二号泵房 · 西院',(24.5,116.),6.7)
    shot('north_lookback',(23.,106.5,2.24),(-12.4,40.5,6.28),39)
    shot('north_yard',(23.2,112.85,2.37),(30.,115.5,4.11),58)
    info('waterworks',len(meshes),'batches',sum(len(m.f)//3 for m in meshes.values()),'triangles','collider',len(coll)//9)

