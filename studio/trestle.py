"""The washout: a canted timber gangway, open landing and two surviving riveted spans."""
from kit import *
from land import ground
from random import Random

DECK=1.095
AXIS=71.4
X=14.4
FOOT=64.05
HEAD=69.55
WEST=12.98
START=16.0
END=48.55

def trestle():
    group('depot')
    r=Random(8842); U=r.uniform
    timber=(.55,.46,.36); iron=(.51,.40,.30); rust=(.46,.29,.18)
    y=AXIS; h=DECK; lo=ground(X,FOOT)-.045
    def slope(v):return lo+(h-lo)*(v-FOOT)/(HEAD-FOOT)
    # Continuous contact faces terminate precisely at the junction. No overhead planks on the incline.
    def walk(a,b,c,d):collision([a,b,c,d])
    walk((X-1.2,FOOT,lo),(X+1.2,FOOT,lo),(X+1.2,HEAD,h),(X-1.2,HEAD,h))
    walk((WEST,HEAD,h),(START,HEAD,h),(START,y+1.53,h),(WEST,y+1.53,h))
    walk((START,y-1.53,h),(END,y-1.53,h),(END,y+1.53,h),(START,y+1.53,h))
    for j in range(26):
        ya=FOOT+(HEAD-FOOT)*j/26; yb=ya+(HEAD-FOOT)/26-.009
        a=X-1.23+U(-.1,.045);b=X+1.23+U(-.045,.12)
        box(((a+b)*.5,(ya+yb)*.5,slope((ya+yb)*.5)-.052),(b-a,(yb-ya)*1.077,.095),'plank',mul(timber,U(.74,1.18)),c=atan2(h-lo,HEAD-FOOT))
        for side in [-1,1]:
            k=X+side*.97
            tube((k,ya+.085,slope(ya+.085)-.02),(k,ya+.085,slope(ya+.085)+.004),.014,'tarnish',iron,n=5)
    for dx in [-1,0,1]:beam((X+dx,FOOT,lo-.18),(X+dx,HEAD,h-.18),.16,.19,'timber',timber)
    for side in [-1,1]:
        prev=None; xx=X+side*1.11
        for j in range(5):
            v=mix((0,FOOT+.15,0),(0,HEAD-.05,0),j/4)[1];zz=slope(v)
            top=(xx+U(-.04,.04),v,zz+U(.88,1.02));beam((xx,v,min(ground(xx,v)-.14,zz-.4)),top,.112,.119,'timber',timber,True)
            if prev and (side==-1 or j!=2):
                wire(sub(prev,(0,0,.09)),sub(top,(0,0,.09)),.115,.021,'tarnish',.62,9)
                wire(sub(prev,(0,0,.39)),sub(top,(0,0,.39)),.15,.012,'tarnish',.56,9)
            prev=top
    for j in range(15):
        d=(y+1.53-HEAD)/15
        box(((START+WEST)/2,HEAD+(j+.5)*d,h-.065),(START-WEST,d-.008,.13),'plank',mul(timber,U(.68,1.22)))
    for xx in (WEST+.13,START-.17):
        beam((xx,HEAD,h-.29),(xx,y+1.55,h-.29),.18,.30,'timber',timber)
        for v in (HEAD+.19,y+1.39):beam((xx,v,-3.4),(xx,v,h-.25),.24,.24,'timber',timber,True)
    for a,b in [((WEST,HEAD),(WEST,y+1.52)),((WEST,y+1.52),(START,y+1.52))]:
        for z in [.46,.97]:beam((*a,h+z),(*b,h+z),.074,.072,'timber',timber)
        for t in (0,.5,1):
            p=mix((*a,h),(*b,h),t);beam(p,add(p,(0,0,1.09)),.096,.104,'timber',timber,True)
    # Flush deck on continuous stringers with steel running heads set into the timber.
    for j in range(111):
        dx=(END-START)/111; x=START+dx*(j+.5)
        box((x,y,h-.102),(dx-.012,U(3.05,3.22),.201),'timber',mul(timber,U(.65,1.28)))
        for s in [-1,1]:
            v=y+.78*s
            if j%2==0: box((x,v,h+.009),(.164,.27,.02),'tarnish',iron)
            for offset in (-.116,.116):
                if j%2==0:tube((x,v+offset,h+.014),(x,v+offset,h+.04),.021,'tarnish',rust,n=6)
    for s in [-1,1]:
        v=y+1.57*s
        for z,w,d in [(-.50,.15,.65),(-.23,.4,.075),(-.79,.4,.08)]:
            beam((START-.12,v,h+z),(END+.26,v,h+z-.03),w,d,'tarnish',iron)
        for z,w,d in [(.034,.052,.069),(.078,.09,.044)]:
            beam((START,y+s*.78,h+z),(END-.44,y+s*.78,h+z),w,d,'tarnish',iron)

        for j in range(11):
            x=START+3.22*j; peak=h+3.43-.04*j
            beam((x,v,h-.56),(x,v,peak),.205,.19,'tarnish',iron,True)
            for z in (h+.26,peak-.21):
                box((x,v,z),(.48,.235,.47),'tarnish',rust)
                for p in [-.16,.16]:
                    for q in [-.15,.0,.15]:tube((x+p,v-s*.12,z+q),(x+p,v-s*.144,z+q),.024,'tarnish',(.68,.54,.39),n=6)
            if j==8 and s==1:
                # A framed service bay, with the diagonal loads transferred to the header and two knees.
                beam((x,v,peak),(x+3.22,v,peak-.04),.26,.32,'tarnish',iron)
                for k in (-1,1):
                    px=x+1.61+1.61*k
                    beam((px,v,peak-.95),(px-.74*k,v,peak-.09),.16,.17,'tarnish',rust)
                    box((px,v-.12,h+1.52),(.22,.064,.47),'red',(.91,.60,.37))
                    for step in (-.11,.07):box((px,v-.16,h+1.52+step),(.21,.018,.065),'lime',.84)
            elif j<10:
                beam((x,v,peak),(x+3.22,v,peak-.04),.21,.21,'tarnish',iron)
                beam((x,v,h+.21),(x+3.22,v,peak-.16),.11,.13,'tarnish',iron)
                if j not in (2,7,9):beam((x,v,peak-.12),(x+3.22,v,h+.22),.083,.1,'tarnish',rust)
                beam((x,v,h+.35),(x+3.22,v,h+.35),.069,.085,'tarnish',rust)
            if s==1 and j in (0,1,4,5,7,8,10):
                beam((x,v,peak),(x,v-3.14,peak),.18,.211,'tarnish',iron)
                for k in [-1.,1.]:beam((x,y+1.57*k,peak-.82),(x,y+.54*k,peak),.085,.094,'tarnish',rust)
        for j in range(3):
            wire((START+j*9.66,v,h+2.92),(START+(j+1)*9.66,v,h+2.89),.26 if s==1 and j==2 else .62+.28*j,.018,'black',.56)
        for a,b in ([(START,41.76),(44.98,48.25)] if s==1 else [(START,48.25)]):
            box(((a+b)/2,v,h+.68),(b-a,.098,1.39),None,W,True)
    for xx in [START,START+12.88,START+25.76,END-.25]:
        box((xx,y,-1.59),(1.11,4.2,3.38),'cement',(.52,.49,.41),True)
        box((xx,y,.13),(1.43,4.56,.3),'stone',(.49,.45,.40),True)
    from waterworks import washout,catwalk
    washout();catwalk()
    # Signal and its rain hood, attached to the side of the landing.
    for xx,v in [(15.87,69.76),(47.95,72.83)]:
        tube((xx,v,-1.5),(xx,v,h+1.34),.07,'tarnish',iron,n=9,col=True)
        box((xx,v,h+1.51),(.29,.28,.48),'red',(.58,.33,.19))
        box((xx,v,h+1.8),(.39,.38,.075),'tarnish',iron)
        tube((xx,v-.13,h+1.56),(xx,v-.17,h+1.56),.103,'signal',(.92,.47,.12),n=12)
        add_light((xx,v-.34,h+1.51),(1.,.32,.08),.84,3.4,True)
    shot('landing',(14.16,63.3,.74),(14.57,70.7,1.7),59)
    shot('bridge_reverse',(35.2,71.64,2.705),(-5.4,40.5,5.6),58)

