"""Read the actual scanned surfaces in survey space. Only the standalone CC0
library objects placed on the ground are considered here, never the town kit."""
from functools import lru_cache
import json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.ndimage import map_coordinates
from kit import ROOT,info
import land

@lru_cache(maxsize=24)
def local(asset,piece):
    path=next((ROOT/'world/models/polyhaven'/asset).glob('*.gltf'))
    g=json.loads(path.read_text('utf8'))
    def values(idx):
        a=g['accessors'][idx];v=g['bufferViews'][a['bufferView']]
        kind={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        return np.fromfile(path.parent/g['buffers'][v['buffer']]['uri'],dtype=kind,
            offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*(3 if a['type']=='VEC3' else 1))
    result=[]
    for obj in g['nodes']:
        if piece and obj['name']!=piece: continue
        if 'mesh' not in obj:continue
        assert not any(k in obj for k in ('matrix','children')),obj['name']
        for surf in g['meshes'][obj['mesh']]['primitives']:
            v=values(surf['attributes']['POSITION']).reshape(-1,3)
            if not piece:
                v*=obj.get('scale',[1,1,1])
                if 'rotation' in obj:v=Rotation.from_quat(obj['rotation']).apply(v).astype('f')
                v+=obj.get('translation',[0,0,0])
            result.append((v,values(surf['indices']).reshape(-1,3)))
    assert result,(asset,piece)
    return result

def transform(spec,vertices):
    rx,ry,rz=spec['rotation_degrees']
    mat=Rotation.from_euler('YXZ',[ry,rx,rz],degrees=True).as_matrix().astype('f')
    p=vertices@mat.T*spec['scale']
    return p[:,[0,2,1]]*np.array([1,-1,1],'f')+np.asarray(spec['position'],'f')

def seat_logs(props):
    # Some scans have a low broken root far from the centre of the stem. Fit the
    # underside of the wood, not the asset origin or its lowest stray vertex.
    for spec in props:
        if spec['asset'] not in ('dead_tree_trunk','dead_tree_trunk_02'):continue
        v=local(spec['asset'],'')[0][0];x,y,_=spec['position'];s=spec['scale']
        spec['position'][2]=land.ground(x,y);spec['rotation_degrees'][2]=0.
        # Cover the heavier 80% of the log; tips and broken toes can overhang.
        bins=np.linspace(*np.quantile(v[:,0],[.07,.96]),14)
        masks=[(v[:,0]>=lo)&(v[:,0]<hi) for lo,hi in zip(bins,bins[1:])]
        masks=[m for m in masks if m.sum()>=8]
        def support():
            p=transform(spec,v);h=map_coordinates(land.H,[(p[:,1]-land.Y0)/land.ds,(p[:,0]-land.X0)/land.ds],order=1)
            return np.array([(v[m,0].mean()*s,np.quantile(p[m,2]-h[m],.035)) for m in masks]).T
        t,h=support();angle=np.clip(-np.degrees(np.arctan(np.polyfit(t,h,1)[0])),-13,13)
        spec['rotation_degrees'][2]=round(float(angle),3)
        _,h=support();spec['position'][2]-=float(np.quantile(h,.54))+.033
        if spec['asset']=='dead_tree_trunk_02':
            spec['collider_center_y']=.313
            spec['collider_size']=[3.46,.476,.56]
        _,h=support();info('seated',spec['asset'],x,'pitch',round(angle,1),'contact intervals',int((h<.025).sum()),'/',len(h))
        assert (h<.025).sum()>=len(h)//2

@lru_cache(maxsize=24)
def reduced(asset,piece):
    # A 4 cm proxy is sufficient for diffuse visibility at 25 cm ground spacing.
    out=[]
    for v,ind in local(asset,piece):
        cell=np.round(v/.04).astype('i');_,keep,remap=np.unique(cell,axis=0,return_index=True,return_inverse=True)
        f=remap.reshape(-1)[ind];f=f[(f[:,0]!=f[:,1])&(f[:,0]!=f[:,2])&(f[:,1]!=f[:,2])]
        out.append((v[keep],f))
    return out

def occluders(props):
    for spec in props:
        name=spec['asset']
        if name not in ('tree_stump_01','tree_stump_02','pine_roots','dead_tree_trunk_02','dead_tree_trunk','rock_moss_set_02'):continue
        for pts,ind in reduced(name,spec.get('piece','')):
            yield np.ascontiguousarray(transform(spec,pts)[ind],dtype='f')

def fit_stones(props):
    """Use a small, closed convex solid for walk-height boulders only. The shape
    is derived from the selected rock, not from the bounding box of the whole kit."""
    from scipy.spatial import ConvexHull
    from kit import coll
    count=0
    for spec in props:
        if spec['asset'] not in ('rock_moss_set_01','rock_moss_set_02'):continue
        x,y,z=spec['position']
        if not (-60<x<55 and -48<y<126):continue
        v=transform(spec,local(spec['asset'],spec['piece'])[0][0]);h=map_coordinates(land.H,[(v[:,1]-land.Y0)/land.ds,(v[:,0]-land.X0)/land.ds],order=1)
        if np.quantile(v[:,2]-h,.99)<.34:continue
        # Approximately 10 cm chord error, with a small inset to avoid snagging.
        a=np.linspace(0,2*np.pi,11,endpoint=False);b=np.linspace(-1.44,1.44,7)
        dirs=np.float32([(np.cos(t)*np.cos(p),np.sin(t)*np.cos(p),np.sin(p)) for p in b for t in a])
        pts=v[np.unique(np.argmax((v-v.mean(axis=0))@dirs.T,axis=0))];pts+=.067*(pts.mean(axis=0)-pts)
        hull=ConvexHull(pts);f=pts[hull.simplices];n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);flip=(n*(f[:,0]-pts.mean(axis=0))).sum(axis=1)<0
        f[flip]=f[flip,::-1,:];coll.frombytes(np.ascontiguousarray(f,dtype='f').tobytes());count+=1
    info('solid boulders',count)
