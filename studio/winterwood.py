"""Winter wood, in survey metres. Fused tree boles below, swept continuous stems above.
No camera-facing cards or cut-open cylinders. Growth is keyed by location, never by the
call order of ground litter or the count of twigs on another tree.
"""
from kit import *
from land import ground
from functools import lru_cache
from scipy.ndimage import map_coordinates

inventory=collections.Counter()

@lru_cache(None)
def ring_template(n,rows):
    # Duplicate only the bark UV seam. Wrap back to the *same* radial vector there.
    polar=[(cos(tau*i/n),sin(tau*i/n)) for i in range(n)];polar.append(polar[0])
    inds=[]
    for row in range(rows-1):
        base=(n+1)*row
        for j in range(n):
            a=base+j;b=a+n+1
            inds.extend((a,a+1,b+1,a,b+1,b))
    # Sealed ends even on terminal 3 mm twigs. Do not cap each intermediate ring.
    k=(rows-1)*(n+1)
    for j in range(1,n-1):inds.extend((0,j+1,j,k,k+j,k+j+1))
    return polar,inds

def sweep(points,radii,tint,n=5,material='bark',phase=0.):
    """Parallel-transport one shared cross-section along the whole stem, including bends."""
    if len(points)<2:return
    obj=mesh(material,points[0]);origin=len(obj.a)//12
    polar,inds=ring_template(n,len(points))
    directions=[unit(sub(b,a)) for a,b in zip(points,points[1:])]
    tangents=[directions[0]]+[unit(add(a,b)) for a,b in zip(directions,directions[1:])]+[directions[-1]]
    t=tangents[0];axis=unit(cross(t,X if abs(t[0])<.84 else Y))
    length0=0.; last=points[0];us=clamp(radii[0]*tau/.88,.12,1.)
    for j,(p,rad,t) in enumerate(zip(points,radii,tangents)):
        # A rotation-minimising frame avoids rotating one profile through the next at vertical turns.
        axis=unit(mad(axis,t,-dot(t,axis)));side=cross(t,axis)
        length0+=length(sub(p,last));last=p
        lo=max(0,j-1);hi=min(len(points)-1,j+1)
        taper=clamp((radii[lo]-radii[hi])/max(.0001,length(sub(points[lo],points[hi]))),-.5,.5)
        for i,(co,si) in enumerate(polar):
            v=add(mul(axis,co),mul(side,si));norm=unit(mad(v,t,taper))
            obj.a.extend((*mad(p,v,rad),*norm,phase+i/n*us,-length0/.87,*tint,1.))
    obj.f.extend(origin+k for k in inds)
    inventory['continuous_stems']+=1

def hermite(keys,steps):
    out=[]
    for i,(a,b) in enumerate(zip(keys,keys[1:])):
        m=mul(sub(b,keys[max(0,i-1)]),.5);n=mul(sub(keys[min(len(keys)-1,i+2)],a),.5)
        for j in range(steps):
            t=j/steps
            out.append(add(mix(a,b,t*t*(3.-2.*t)),add(mul(m,t*(1.-t)**2),mul(n,-t*t*(1.-t)))))
    return out+[keys[-1]]

def at(path,t):
    f=clamp(t)*(len(path)-1);j=min(int(f),len(path)-2)
    return mix(path[j],path[j+1],f-j)

def fuse(segments,origin,step,tone,phase):
    """Surface nets of a local, smooth union of tapered wood. The fork, trunk and roots
    share a single skin. Work on each segment's small bounding box, never the whole valley."""
    ps=np.array([p for a,b,ra,rb in segments for p in (a,b)])
    pad=max(max(s[2:]) for s in segments)+step*4
    start=ps.min(0)-pad;shape=np.ceil((ps.max(0)+pad-start)/step).astype(int)+1
    field=np.full(tuple(shape),1.0,'f')
    previous=None
    for a,b,ra,rb in segments:
        # Only a branch collar needs a broad fillet. Blending every consecutive span
        # identically would produce a string of swellings at regular intervals.
        blend=min(.119,max(.021,min(ra,rb)*.83)) if previous!=a else min(.023,rb*.135)
        previous=b
        a=np.asarray(a);b=np.asarray(b);d=b-a
        pad=max(ra,rb)+blend+2*step
        lo=np.maximum(0,np.floor((np.minimum(a,b)-pad-start)/step).astype(int));hi=np.minimum(shape,np.ceil((np.maximum(a,b)+pad-start)/step).astype(int)+1)
        window=tuple(slice(i,j) for i,j in zip(lo,hi));grid=field[window]
        x,y,z=[(np.arange(i,j,dtype='f')*step+float(v-p)).reshape(sh) for i,j,v,p,sh in zip(lo,hi,start,a,[(-1,1,1),(1,-1,1),(1,1,-1)])]
        t=np.clip((x*d[0]+y*d[1]+z*d[2])/max(1e-9,d@d),0.,1.)
        dist=np.sqrt((x-d[0]*t)**2+(y-d[1]*t)**2+(z-d[2]*t)**2)-(ra+t*(rb-ra))
        grid[:]=np.minimum(grid,dist)-.25*blend*np.maximum(0.,1.-np.abs(grid-dist)/blend)**2
    # Eroded ridges and lopsided swellings vary down the bole. Only perturb the narrow band.
    idx0=np.where(np.abs(field)<step*2.5);x,y,z=[i*step+p-o for i,p,o in zip(idx0,start,origin)]
    field[idx0]+=step*(.114*np.sin(x*31+y*12+z*2+phase)*np.cos(y*28-z*2.8)+.09*np.sin(15*y-17*x+4*z)+.067*np.sin(43*x-27*y+7*z))
    inside=field<0; cells=[];cuts=[]
    for ax in range(3):
        piv=np.transpose(np.nonzero(np.diff(inside,axis=ax)))
        stepv=np.eye(3,dtype=int)[ax];l=field[tuple(piv.T)];h=field[tuple((piv+stepv).T)]
        offs=np.roll(np.array([[0,-1,-1],[0,0,-1],[0,0,0],[0,-1,0]],'i'),ax,axis=1)
        q=piv[:,None,:]+offs; q[l>0]=q[l>0,::-1,:]
        cells.append(np.ravel_multi_index(q.transpose(2,0,1),shape));cuts.append(piv+stepv*(l/(l-h))[:,None])
    corners,ind=np.unique(np.vstack(cells).ravel(),return_inverse=True);quads=ind.reshape(-1,4)
    centroid=np.vstack(cuts);counts=np.bincount(ind);v=np.stack([np.bincount(ind,weights=col.repeat(4))/counts for col in centroid.T],axis=1)
    # Relax the dual cells slightly; the shared vertex is never split by face or UV island.
    neighbours=quads[:,[1,2,3,0]].reshape(-1)
    v=.72*v+.28*np.column_stack([np.bincount(ind,weights=col[neighbours])/counts for col in v.T])
    grad=np.stack([map_coordinates(np.gradient(field,axis=ax),v.T,order=1,mode='nearest') for ax in range(3)],axis=1)
    grad/=np.maximum(np.linalg.norm(grad,axis=1)[:,None],1e-9)
    v=start+v*step;uv=np.column_stack((v[:,0]+.34*v[:,1],.29*v[:,1]-v[:,2]))
    col=np.ones((len(v),4),'f');col[:,:3]=tone
    triangles=quads[:,[0,1,2,0,2,3]].reshape(-1,3)
    mesh('bole',origin).raw(np.column_stack((v,grad,uv,col)),triangles)
    inventory['fused_boles']+=1;inventory['fused_faces']+=len(triangles)

def direction(a,p):return (cos(a)*cos(p),sin(a)*cos(p),sin(p))

def veteran(x,y,z,h,lean=0):
    """Storm-pruned pollards, stripped river willows and open, wind-shaped crowns."""
    seed=round(x*10371+y*37127+h*671);r=Random(seed);u=r.uniform;pick=r.choice
    origin=(x,y,z);phase=u(-pi,pi);wind=u(-.31,.21);style=seed%5
    pollard=style==2;snag=style==3;wide=style in [0,2,4]
    if (x,y) in [(-6.7,-24),(6.3,-22.5),(-19,28.6)]:wide=True;snag=False
    tone=mul((.57,.515,.445),u(.79,1.22));radius=h*u(.021,.029)*(1.18 if wide else .96)
    step=clamp(radius*.195,.031,.052);wood=[]
    def log(a,b,ra,rb):
        wood.append((a,b,ra,rb))
    def darken(f):return mul(tone,f)
    # Growth first veers, then recovers toward the sky. No independent offsets at a junction.
    keys=[]
    for i in range(9):
        t=i/8;w=sin(phase+6.6*t)-sin(phase);v=cos(.8*phase+7.9*t)-cos(.8*phase)
        keys.append((x+lean*t+h*(.027*w+.017*t*sin(16*t+phase)),y+h*(.023*v+.034*t*wind+.011*t*sin(14*t)),z+h*t))
    stem=hermite(keys,3)
    def girth(t):return radius*(.085+.93*(1.-t)**.91+.37*exp(-13*t)+.057*sin(13*t+phase)*(1-t)+(.14*exp(-((t-.35)/.08)**2) if pollard else 0))
    log((x,y,z-.32),stem[0],radius*1.25,girth(0))
    last=0
    for i in range(1,len(stem)):
        t=i/(len(stem)-1);ra=girth((i-1)/(len(stem)-1));rb=girth(t)
        if rb<step*1.52:break
        log(stem[i-1],stem[i],ra,rb);last=i
    # Collision follows the lower trunk, not every strand of wood.
    for j in range(4):
        k=.105*j
        tube(at(stem,k),at(stem,k+.105),girth(k)*.97,None,n=9,r2=girth(k+.105),col=True)
    # Unequal buttresses merge into the trunk then disappear into the actual sloping ground.
    for j in range(r.randint(5,8)):
        ang=phase+j*2.399+u(-.16,.15);length0=radius*u(2.98,6.7);side=cross(Z,xy(ang))
        base=at(stem,u(.051,.149));p=base;rad=radius*u(.48,.73)
        for t in [.22,.46,.72,1.]:
            q=mad(mad(origin,xy(ang),t*length0),side,radius*t*.51*sin(t*5+j))
            level=ground(q[0],q[1]);q=(*q[:2],level+radius*(1.74*exp(-t*5.5)-.65*t**3+.10*sin(t*6+j)))
            nr=max(step*1.13,rad*(1.-t*.59));log(p,q,rad,nr);p=q;rad=nr
            if t==.46:
                # Fine anchoring roots wind away from the buttress, dipping into the soil twice.
                line=[p];s=1 if j%2 else -1
                for k in range(1,8):
                    v=k/7;tip=mad(mad(p,xy(ang+s*.46),radius*v*(3.1+.77*sin(j))),side,s*radius*.39*sin(v*6.9+j)*v)
                    line.append((*tip[:2],ground(*tip[:2])+radius*(.22*sin(8*v+j)-.35*v**2)))
                sweep(line,[rad*.62*(1.-k/8)**1.38+.005 for k in range(8)],tone,6,'limb',phase)
    def twig(root,ang,pitch,span,rad,depth):
        # A continuous leader with alternate lateral growth, not two mirrored forks at every cut.
        count={0:3,1:5,2:7}[depth];q=root;line=[root];delta=u(-.49,.49);rise=u(-.23,.43);side=pick([-1,1])
        for j in range(count):
            t=(j+1)/count;ang+=delta/count+u(-.24,.24);pitch=clamp(pitch+rise/count+u(-.22,.21),-.93,1.50)
            q=mad(q,direction(ang,pitch),u(.75,1.22)*span/count);line.append(q)
        endrad=clamp(rad*u(.12,.24),.0022,.0065)
        widths=[rad*(1.-j/count)**.92+endrad*j/count for j in range(count+1)]
        sweep(line,widths,darken(u(.84,1.08)),3 if depth==0 else 4 if depth==1 else 6,phase=phase)
        if depth:
            for j in ([2,3,5,6] if depth==2 else [2,3,4]):
                if r.random()<.17:continue
                side=-side;d=unit(sub(line[j+1],line[j-1]));a=atan2(d[1],d[0]);p=asin(clamp(d[2],-1,1))
                twig(line[j],a+side*u(.43,1.29),p+u(-.44,.67),span*u(.22,.54),max(.0041,widths[j]*u(.34,.63)),depth-1)
    def bough(path,widths,broken=False):
        # The first non-volumetric ring is embedded in solid wood; subsequent rings share indices.
        k=0
        while k<len(path)-2 and widths[k+1]>step*1.37:
            log(path[k],path[k+1],widths[k],widths[k+1]);k+=1
        start=max(0,k-1)
        sweep(path[start:],widths[start:],tone,9 if widths[start]>.05 else 6,'limb' if widths[start]>.032 else 'bark',phase)
        if broken:
            v=unit(sub(path[-1],path[-2]));rr=widths[-1];u0=unit(cross(v,Y));u1=cross(v,u0)
            tube(mad(path[-1],v,-rr*.31),mad(path[-1],v,.045*rr),rr*.83,'timber',(.67,.52,.362),8,.71*rr)
            for i in range(6):
                t=i*2.4;root=add(path[-1],add(mul(u0,cos(t)*rr*.707),mul(u1,sin(t)*rr*.707)))
                sweep([mad(root,v,-rr*.48),mad(root,v,rr*u(.53,2.51))],[rr*.246,.0023],(.63,.48,.35),4,'timber')
    # The surviving main leader and its crown spray.
    bough(stem[last:],[girth(j/24) if j<24 else (.022 if snag else .005) for j in range(last,25)],snag)
    if not snag:
        for k in [20,22,23]:twig(stem[k],phase+k*2.4,u(.81,1.29),u(.093,.18)*h,.019,1)
    n=r.randint(7,11);rot=phase
    for j in range(n):
        t=.215+.687*(j+u(-.23,.24))/n
        if pollard and j<4:t=.31+j*.029
        t=round(t*48)/48;rot+=u(1.79,2.77)
        base=at(stem,t);diam=girth(t)*u(.37,.62);pitch=u(.19,.76)+t*.45
        if pollard and j<4:pitch=u(.71,1.14);diam=girth(t)*u(.52,.69)
        broken=r.random() < (.53 if snag else .145)
        run=h*u(.25,.49)*(1.2 if wide else .91)*(1.22-.78*t);bend=u(-.77,.77);lift=u(.11,.89)
        if pollard and j<4:run*=1.29
        if broken:run*=u(.17,.39)
        ctrl=[base];a=rot;p=pitch
        for k in range(5):
            f=k/4;a+=bend*.23+u(-.37,.34);p=clamp(p+lift*.19+u(-.32,.28),-.68,1.47)
            ctrl.append(mad(ctrl[-1],direction(a,p),run*u(.16,.235)))
        path=hermite(ctrl,2)
        widths=[diam*((1.-k/10)**.93+.14*exp(-k*1.2))+.006*(k/10) for k in range(11)]
        if broken:widths=[diam*(1.-.38*(k/10)) for k in range(11)]
        bough(path,widths,broken)
        if broken:continue
        flip=pick([-1,1])
        for k in [3,5,6,8,9,10]:
            if k!=10 and r.random()<.185:continue
            flip=-flip;d=unit(sub(path[k],path[k-2]));a=atan2(d[1],d[0]);p=asin(clamp(d[2],-1.,1.))
            if k<10:a+=flip*u(.52,1.3);p+=u(-.61,.52)
            depth=2 if k in [3,5,8] and run>1.35 and not snag else 1
            twig(path[k],a,p,run*u(.24,.58)*(1.18-.042*k),max(.007,widths[k]*u(.44,.73)),depth)
    fuse(wood,origin,step,tone,phase)

def distant(x,y,z,h,lean=0,remote=False):
    # Even at the far shore every limb starts INSIDE the actual inclined leader.
    r=Random(round(x*7113+y*2787+h*31));u=r.uniform;ph=u(-pi,pi);tone=mul((.46,.399,.335),u(.61,1.12));rad=h*u(.012,.027)
    n=6 if remote else 9;curve=[]
    for j in range(n+1):
        t=j/n;curve.append((x+lean*t+h*.036*(sin(ph+5*t)-sin(ph)),y+h*.033*(cos(ph+6*t)-cos(ph)),z+h*t-(.51 if j==0 else 0)))
    sweep(curve,[rad*(1.-j/n)**.9+.008 for j in range(n+1)],tone,5 if remote else 6,phase=ph)
    if not remote and -59<x<54 and -47<y<79:
        for j in range(min(5,n)):
            tube(curve[j],curve[j+1],rad*(1.-j/n)**.9,None,n=6,r2=rad*(1.-(j+1)/n)**.9,col=True)
            if curve[j+1][2]>z+2.5:break
    for i in range(r.randint(5,8) if remote else r.randint(7,11)):
        t=u(.21,.91);a=ph+i*2.39+u(-.41,.39);pitch=u(.22,1.19);seg=h*u(.13,.36)*(1.41-t*.68)
        p=at(curve,t);path=[p];size=rad*u(.31,.55)*(1.-t*.83);split=u(-.42,.59);count=3 if remote else 5
        for k in range(count):
            a+=u(-.32,.38);pitch=clamp(pitch+u(-.17,.32),-.23,1.48);p=mad(p,direction(a,pitch),seg/count);path.append(p)
        sweep(path,[size*(1.-k/count)+.005 for k in range(count+1)],tone,3 if remote else 4,phase=a)
        for k in ([2] if remote else [2,3,4]):
            root=path[k];a2=a+(-1 if k%2 else 1)*u(.59,1.61);q=mad(root,direction(a2,pitch+split),seg*u(.15,.36))
            sweep([root,q,mad(q,direction(a2+.32,pitch+split+.28),seg*u(.12,.31))],[max(.009,size*.45),max(.006,size*.24),.0038],tone,3)
    inventory['far_bank' if remote else 'outer_stands']+=1
