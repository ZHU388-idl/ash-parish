"""The second winter. Worn footpaths, windrows of leaf litter and dead grasses colonise
fence lines, old drains and masonry seams. Nothing is parented to the camera."""
from erosion import *
from random import Random
import land
from windfall import verges, clearing
from winterwood import sweep, hermite

def wash(x,y,rx,ry,angle,count,seed,floor=None):
    r=Random(seed);u=r.uniform;F=Frame((x,y,0),angle)
    for i in range(count):
        a=u(0,tau);dist=r.random()**.69;xx,yy,_=F.p(rx*cos(a)*dist,ry*sin(a)*dist);zz=ground(xx,yy) if floor is None else floor
        # Surface-height envelope follows uneven ruts, not a flat decal.
        p=(xx,yy,zz+u(.003,.026));w=u(.055,.213)*(1.-.48*dist);v=xy(u(-pi,pi));n=cross(v,Z)
        if i%8==0:
            q=mad(p,v,w*u(1.2,3.2));tube(p,q,w*.053,'bark',OAK,3,.002,cap=False);continue
        d1=mad(p,v,w*.41);d2=mad(p,v,w*.69);d3=mad(p,v,w);k=r.choice([(.61,.43,.22),(.44,.37,.24),(.39,.335,.198),(.57,.515,.38)])
        face([p,mad(d1,n,w*.31),mad(d2,n,w*.19),d3,mad(d2,n,-w*.22),mad(d1,n,-w*.29)],'plank',mul(k,u(.58,1.47)),ind=[0,1,5,1,2,5,2,4,5,2,3,4]);

def screen(x,y,ang,span,height,seed):
    """Stone garden wall: returns, missing coping, wet buttress and a side-fall into weeds."""
    F=Frame((x,y,ground(x,y)),ang);r=Random(seed);u=r.uniform
    pts=[(-.5,.87),(-.42,1.),(-.32,.92),(-.26,.58),(-.13,.36),(.01,.24),(.17,.37),(.31,.79),(.5,.88)]
    q=pierce(F,[(a*span,v*height) for a,v in pts],.386,[],'moss',(.694,.667,.587),'stone',rough=.115,low=-.52)
    fissure(F,q,.386,(-.31*span,.93*height),(-.38*span,.08),.022)
    for k in [-1,1]:
        h=height*u(.88,1.13);F.box(span*k*.5,0,h/2-.13,.519,.598,h+.29,'brick',CLAY,True)
        F.box(span*k*.5,0,h,.70,.757,.177,'peel',LIME)
        F.box(span*k*.5,0,h+.127,.56,.631,.108,'stone',ASH)
        if k==1:creeper(F,span*k*.5,-.31,h,h*.9,.64,5)
    px,py,_=F.p(.03*span,-.42);apron(px,py,span*.274,.938,.415,ang,None,48)

def weathered_gardens():
    group('yard')
    for i,(x,y,a,w,h) in enumerate([(-12.71,11.84,.08,5.81,1.28),(-18.12,7.33,1.42,6.32,1.59),(7.69,18.93,.13,4.62,1.09),(18.74,18.84,.23,5.71,1.45),(-16.13,24.53,.06,4.45,1.75),(1.83,24.54,.08,4.85,1.42),(-23.75,38.87,1.61,5.81,1.77),(10.94,33.34,-.35,3.69,1.16),(17.29,-3.44,.16,3.91,.98),(-1.67,50.82,1.54,3.94,1.31)]):
        if i==7:continue # this lot is open to the market lane
        screen(x,y,a,w,h,7013+i)
    # A riven stone gutter. Only one edge is continuous; the rest is buried in the old verges.
    r=Random(516);u=r.uniform
    for start,end,n in [((-4.42,-25.6),(-4.94,-13.68),18),((3.38,-17.2),(4.14,-4.6),21),((-4.73,-6.22),(-5.14,4.58),16),((4.66,-2.51),(5.51,8.49),19),((-13.98,26.64),(-13.31,34.13),15),((4.89,29.21),(5.46,39.21),18),((21.88,31.6),(21.17,17.59),24)]:
        for i in range(n):
            a=(i+.5)/n;xx=start[0]+(end[0]-start[0])*a+.12*sin(a*5.4)+u(-.13,.13);yy=start[1]+(end[1]-start[1])*a
            if sin(a*14+start[0])<-.62 or r.random()<.25:continue
            z=ground(xx,yy);box((xx,yy,z+u(-.054,.041)),(.22,u(.391,.694),.21),r.choice(['stone','cement','peel']),mul(LIME,u(.53,.96)),a=u(-.27,.24),b=u(-.22,.22),c=u(-.22,.23))
    # Snapped, heavy timber of an apple tree lies across a garden wall, not on a player route.
    for a,b in [((-16.76,11.26),(-11.27,10.14)),((8.61,19.98),(12.96,18.32)),((-15.71,28.24),(-19.23,29.46)),((4.07,-10.32),(7.61,-12.44))]:
        p=(*a,ground(*a)+.14);q=(*b,ground(*b)+.11);m=add(mid(p,q),(.042,-.19,.251))
        wood=hermite([p,m,q],5)
        sweep(wood,[.20-.136*i/10 for i in range(11)],OAK,9,'limb')
        tube(p,m,.193,None,n=7,r2=.135,col=True);tube(m,q,.146,None,n=7,r2=.059,col=True)
        for i in range(4):
            st=wood[round(5+5*u(.04,.86))];tip=add(st,(u(-.32,.62),u(-1.31,1.32),u(.14,1.22)))
            tube(st,tip,.057,'bark',OAK,6,.014);tube(mid(st,tip),add(tip,(.39,.35,.16)),.024,'bark',CHAR,4,.007)
    # Charred fence footings and a real trench of mixed fines at the gate collapse.
    apron(-11.54,21.57,1.56,1.41,.63,.45,None,108)
    apron(-3.17,22.27,1.75,1.36,.55,.48,None,91)
    apron(-18.26,37.69,1.24,1.03,.74,-.11,None,64)
    apron(-1.21,25.81,1.8,1.12,.63,-.08,None,72)
    apron(-3.88,-22.8,1.63,.986,.36,.11,None,56)
    # Flattened, low growth in the lee of walls and drains.
    sites=[(-4.44,-24.9,.92),(-5.93,-21.7,1.36),(4.6,-23.8,1.26),(4.89,-19.64,1.79),(-6.95,-15.8,.87),(-7.4,-8.01,1.33),(-5.03,-2.05,1.43),(-5.88,2.64,1.67),(-8.9,4.67,1.42),(-14.79,4.8,1.76),(-9.7,12.1,1.35),(6.28,-3.1,1.32),(5.97,.13,.83),(6.21,4.86,1.25),(7.96,10.51,1.51),(13.9,12.47,1.79),(5.99,12.6,1.75),(7.41,18.71,1.26),(-11.71,20.23,1.36),(-3.17,22.78,1.56),(-5.88,26.11,1.33),(-12.86,27.44,1.5),(-4.67,33.41,.97),(-13.5,34.34,1.23),(-1.21,34.8,1.37),(-17.85,29.41,1.75),(-20.38,33.92,1.67),(-21.29,39.74,1.93),(-19.22,46.91,1.82),(-12.25,46.45,1.53),(-.26,45.83,1.47),(3.7,38.91,1.39),(5.09,43.35,1.56),(8.93,52.46,1.76),(17.03,32.62,1.62),(22.02,22.33,1.67),(23.46,7.11,1.64),(26.75,.81,1.19),(30.11,-1.27,1.49),(36.81,-1.68,1.32),(40.05,6.09,1.71),(14.2,56.38,1.14),(20.52,61.48,1.78),(8.96,62.6,1.46)]
    verges(sites)
    # Accumulated detritus in wind shadows. No uniform scattering in the trampled aisle.
    group('scatter')
    for i,(x,y,h) in enumerate(sites):wash(x,y,1.46,2.28,i*.41,63,21719+i)
    for i,(x,y,h) in enumerate([(-6.87,37.91,1.147),(-4.58,38.57,1.147),(-7.14,43.45,1.147),(-12.15,36.76,1.147),(-1.37,40.01,1.147),(-10.41,-3.81,.386),(9.44,5.11,.23),(35.55,2.05,.508)]):wash(x,y,1.87,1.13,.21*i,76,89700+i,h)
    # Windblown litter catches against the exposed roots rather than a uniform tree skirt.
    for i,(x,y) in enumerate([(-6.7,-24),(6.3,-22.5),(-7.2,-13.6),(8.35,-4.2),(-17,6.1),(4.6,13),(-15.3,17.1),(-6.1,27.1),(-19,28.6),(2.8,32.4),(-21.2,37.1),(6,48.7),(-15.5,47.3),(12.2,48.6),(5.1,59.5),(24.5,62.8)]):
        wash(x+.29,y-.18,1.16,.86,i*.68,87,3907+i)
        from floodplain import tuft
        rr=Random(6192+i)
        for j in range(23):
            a=rr.uniform(0,tau);t=rr.uniform(.44,1.14);xx=x+cos(a)*t;yy=y+sin(a)*t
            if sin(3*a+i)>.43:continue
            tuft(xx,yy,ground(xx,yy),rr.uniform(.08,.26))
    # The old upscaled thorns produced impossible spray-like trees. No woody fan generator remains.
    clearing()
    shot('yard_scar',(-3.92,-7.35,1.73),(-9.04,-2.34,2.71),57)
    shot('under_balcony',(6.44,-5.39,1.75),(10.93,3.19,3.21),60)
    shot('blackthorn',(-15.12,28.49,1.95),(-18.86,35.78,2.27),60)
