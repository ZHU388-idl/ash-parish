"""Structural/integrity checks for the generated Ash Parish mesh bundle."""
from pathlib import Path
import struct
import numpy as np
P=Path(__file__).resolve().parents[1]/'world'/'geometry'/'parish.bin'
SIZE={32:4,35:8,36:12,37:16}
TYPE_SHAPE={35:(-1,2),36:(-1,3),37:(-1,4),32:(-1,4)}
with P.open('rb') as f:
    def u32():
        b=f.read(4)
        if len(b)!=4: raise AssertionError('unexpected EOF')
        return struct.unpack('<I',b)[0]
    batches=u32(); tris=verts=0; layers={}; max_index=0
    for i in range(batches):
        key=f.read(u32()).decode('ascii'); data=[]
        for j in range(5):
            declared=u32(); kind=u32(); count=u32(); raw=declared-8
            assert kind in SIZE and raw==count*SIZE[kind],(i,key,j,kind,count,raw)
            buf=f.read(raw); assert len(buf)==raw
            dtype='<f4'; value=np.frombuffer(buf,dtype=dtype).reshape(TYPE_SHAPE[kind])
            assert np.isfinite(value).all(),(i,key,j,'non-finite')
            data.append(value)
        pos,norm,uv,color,tangent=data
        assert len(pos)==len(norm)==len(uv)==len(color) and len(tangent)==len(pos),(i,key,'vertex-array mismatch')
        assert len(pos)>0
        norm_len=np.linalg.norm(norm,axis=1)
        tang_len=np.linalg.norm(tangent[:,:3],axis=1)
        assert np.percentile(np.abs(norm_len-1),99)<0.015,(i,key,'bad normals')
        assert np.percentile(np.abs(tang_len-1),99)<0.02,(i,key,'bad tangents')
        index_bytes=u32(); assert index_bytes%4==0
        indices=np.frombuffer(f.read(index_bytes),dtype='<i4'); assert len(indices)%3==0
        if len(indices): assert indices.min()>=0 and indices.max()<len(pos),(i,key,'index bounds')
        max_index=max(max_index,int(indices.max()) if len(indices) else 0)
        tri_count=len(indices)//3; tris+=tri_count; verts+=len(pos)
        layer=key.split(':',1)[0];layers[layer]=layers.get(layer,0)+tri_count
    declared=u32();kind=u32();count=u32(); raw=declared-8
    assert kind==36 and raw==count*12 and count%3==0
    collision=np.frombuffer(f.read(raw),dtype='<f4').reshape(-1,3)
    assert np.isfinite(collision).all() and len(collision)==count
    assert f.tell()==P.stat().st_size
print(f'VALID: {batches} batches, {verts:,} vertices, {tris:,} visible triangles, {count//3:,} collision triangles')
print('Layers:',', '.join(f'{k} {v:,}' for k,v in sorted(layers.items())))
print(f'File size: {P.stat().st_size/1e6:.1f} MB')
