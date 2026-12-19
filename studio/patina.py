"""Close-range objects in the actual game: the roadside lorry and votive table.
Use local random streams so a chip in the bumper cannot move a tree in the yard.
"""
from kit import *
from random import Random

PATINA=(.64,.55,.43)
DARK=(.19,.18,.16)
OXIDE=(.56,.32,.19)

def wheels(f):
    # Low sidewalls, worn staggered tread, inset hub ring and surviving lug nuts.
    for axle in [2.04,-1.38,-2.57]:
        f.rod((axle,-1.13,.47),(axle,1.13,.47),.088,'iron',DARK,12)
        for side in (-1,1):
            def disc(a,b,r,mat,tint,r2=None):
                f.rod((axle,side*a,.49),(axle,side*b,.49),r,mat,tint,40,r2)
            disc(.79,1.09,.486,'rubber',(.21,.195,.18))
            disc(1.089,1.127,.484,'rubber',(.22,.207,.194),.421)
            disc(1.124,1.139,.421,'rubber',(.23,.212,.19),.324)
            disc(1.135,1.155,.315,'rubber',(.21,.193,.16),.277)
            disc(1.142,1.176,.282,'tarnish',PATINA,.268)
            disc(1.176,1.179,.241,'iron',DARK)
            disc(1.178,1.20,.175,'tarnish',OXIDE,.143)
            disc(1.199,1.241,.093,'tarnish',PATINA,.081)
            for k in range(8):
                a=k*tau/8; x=axle+.122*cos(a); z=.49+.122*sin(a)
                f.rod((x,side*1.194,z),(x,side*1.217,z),.021,'iron',(.46,.40,.34),6)
            for i in range(35):
                for j in [-1,1]:
                    a=(i+j*.18)*tau/35
                    p=f.p(axle+.489*cos(a),side*(.94+.084*j),.49+.489*sin(a))
                    basis=(sub(mul(f.i,sin(a)),mul(f.k,cos(a))),f.j,add(mul(f.i,cos(a)),mul(f.k,sin(a))))
                    box(p,(.059,.15,.031),'rubber',(.235,.22,.20),base=basis)

def cab(f):
    # Pressed bonnet seams, ventilation cuts, windscreen rubber and a missing right pane.
    f.box(2.63,0,1.892,1.32,1.824,.056,'coach',(.92,.91,.82))
    f.box(2.65,0,1.922,1.22,.034,.019,'iron',PATINA)
    f.box(2.087,0,1.936,.104,2.02,.096,'coach')
    f.box(2.067,0,2.56,.081,2.01,.06,'tarnish',PATINA)
    f.box(2.06,-.472,2.24,.012,.876,.565,'glass')
    for p in (((.07,2.51),(.21,2.5),(.146,2.39)),((.90,2.51),(.9,2.24),(.77,2.42)),((.83,1.986),(.91,2.07),(.912,1.986))):
        v=[f.p(2.069,y,z) for y,z in p]; face(v,'glass');face(v[::-1],'glass')
    for s in [-1,1]:
        f.rod((2.11,.83*s,2.015),(2.11,.445*s,2.22),.011,'iron',DARK,6)
        f.rod((2.118,.69*s,2.11),(2.118,.226*s,2.31),.015,'black',DARK,6)
        for k in range(9):
            x=2.25+k*.063
            f.box(x,s*.898,1.554,.036,.026,.27,'black',(.13,.11,.09))
            f.box(x-.016,s*.918,1.56,.016,.024,.261,'coach',(.78,.77,.65))
        f.box(2.707,s*.90,1.76,1.066,.039,.021,'iron',PATINA)
        f.box(1.337,s*1.064,1.823,1.18,.027,.045,'iron',PATINA)
        for a in [.89,1.92]:
            for z in [1.16,1.68]:f.box(a,s*1.077,z,.069,.046,.116,'tarnish',OXIDE)
        f.box(1.26,s*.53,1.26,.59,.66,.19,'black',(.48,.39,.29))
        f.box(.972,s*.53,1.61,.133,.65,.702,'black',(.46,.37,.28))
        f.box(2.13,s*1.32,2.213,.088,.127,.241,'glass')
    # The broken headlamp has a hollow ring and a smaller reflector inside, not a white disk.
    def ring(x,y,z,r,wire,material,tint,count=26,start=0):
        def p(k): return (x,y+r*cos(k*tau/count),z+r*sin(k*tau/count))
        for k in range(start,count): f.rod(p(k),p(k+1),wire,material,tint,7)
    for side in (-1,1):
        y=.761*side;z=1.408 if side>0 else 1.394
        f.rod((3.24,y,z),(3.346,y,z),.186,'tarnish',PATINA,32,.159)
        f.rod((3.344,y,z),(3.355,y,z),.144,'black',(.09,.09,.083),32)
        ring(3.365,y,z,.148,.014,'iron',(.81,.78,.71),32,0 if side>0 else 5)
        if side>0:
            f.rod((3.355,y,z),(3.377,y,z),.131,'glass',1.,32,.108)
            for k in range(-4,5):
                dy=k*.024;h=sqrt(.111**2-dy**2)
                f.rod((3.378,y+dy,z-h),(3.378,y+dy,z+h),.0028,'tarnish',(.88,.80,.65),5)
        else:
            ring(3.36,y,z,.098,.009,'iron',OXIDE,21,7)
            f.rod((3.354,y,z),(3.38,y-.023,z-.014),.031,'iron',PATINA,12,.018)
        for a in (1.18,1.845): f.box(3.32,.013*side,a,.065,1.163,.046,'coach')
        f.box(3.317,.562*side,1.504,.077,.04,.638,'coach')
    # Recesses behind the grille, a bent bumper end and two bolted tow ears.
    f.box(3.295,0,1.5,.044,1.101,.685,'black',(.09,.082,.06))
    for j in range(15):
        y=-.5+j/14;d=.026 if j in (4,5,6) else 0.
        f.beam((3.349,y,1.198),(3.343-d,y+d,1.81),.023,.033,'tarnish',PATINA)
    for z in (1.27,1.53,1.736): f.box(3.325,0,z,.013,1.095,.016,'iron',DARK)
    f.box(3.314,-.218,.957,.178,1.84,.187,'tarnish',(.68,.57,.46))
    f.box(3.408,-.22,.956,.017,1.817,.11,'iron',(.44,.36,.28))
    beam(f.p(3.318,.68,.958),f.p(3.252,1.157,.872),.178,.181,'tarnish',OXIDE)
    for y in (-1.02,-.69,-.38,.37,.633):f.rod((3.403,y,.957),(3.434,y,.957),.023,'iron',PATINA,6)
    for side in (-1,1):
        f.box(3.36,side*.54,.813,.15,.088,.153,'tarnish',OXIDE)
        ring(3.417,.538*side,.755,.069,.019,'iron',OXIDE,14)
    f.box(3.443,0,.887,.026,.501,.164,'iron',DARK)
    f.box(3.458,0,.887,.012,.464,.126,'tarnish',(.75,.72,.6))
    for i in (-1,1):f.rod((3.46,i*.213,.891),(3.472,i*.213,.891),.01,'iron',DARK,6)
    # Two leaf springs, then a broken lead trailing down from the left housing.
    for side in (-1,1):
        for j in range(3):f.box(2.46,side*.738,.439+j*.034,1.26-j*.17,.095,.029,'iron',DARK)
    wire(f.p(3.308,-.8,1.215),f.p(3.369,-.74,.86),.107,.012,'black',DARK,12)

def votives(z,floor):
    rand=Random(6871); U=rand.uniform
    # Real wax pools, blackened wicks and a ring of brass underneath each group.
    for gx,gy,base,n in [(.258,40.975,z+1.64,4),(.295,40.037,z+1.64,3),(3.34,40.53,floor-.09,4),(-.046,40.237,z+1.64,3)]:
        lathe(gx,gy,[(base,.117),(base+.015,.143),(base+.023,.143),(base+.022,.129),(base+.011,.119)],'tarnish',(.83,.66,.36),32)
        tube((gx,gy,base+.001),(gx,gy,base+.012),.122,'tarnish',(.63,.49,.31),32)
        for j in range(n):
            a=(j+.1)*tau/n;px=gx+.071*cos(a);py=gy+.071*sin(a);b=base+.012
            r=U(.021,.033);v=b+U(.048,.243);wax=(U(.72,.88),U(.52,.68),U(.287,.41))
            tube((px,py,b),(px,py,b+.006),r*1.47,'wax',wax,19,r*1.21)
            lathe(px,py,[(b,r*1.11),(b+.015,r),(v-.009,r*.967),(v,r*.91),(v-.005,r*.48)],'wax',wax,20)
            tube((px,py,v-.009),(px,py,v-.004),r*.52,'wax',wax,15)
            for _ in range(4):
                angle=U(0,tau);dx=px+.925*r*cos(angle);dy=py+.925*r*sin(angle)
                tube((dx,dy,v-U(.012,(v-b)*.85)),(dx,dy,v-.004),.0023,'wax',wax,7,.0059)
            tube((px,py,v-.005),(px+.001,py+.002,v+.013),.0021,'black',.13,6)
            if j==1 or (j==0 and n==4):
                phase=U(0,6.28)
                def point(k,t,rad):return (px+.003*t*t+rad*cos(k*tau/10),py+.002+rad*sin(k*tau/10),v+.006+t*.049)
                profile=[(0.,.002),(.13,.0081),(.35,.0092),(.69,.0052),(1.,.0003)]
                for (a0,r0),(a1,r1) in zip(profile,profile[1:]):
                    for k in range(10):
                        face([point(k,a0,r0),point(k+1,a0,r0),point(k+1,a1,r1),point(k,a1,r1)],'wicklight',1.,uv=[(phase,a0),(phase+.01,a0),(phase+.01,a1),(phase,a1)])
