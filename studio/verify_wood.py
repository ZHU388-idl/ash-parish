"""Measure actual holes in the shipped tree surfaces, independently of the generation code.
Tree bark tubes have a duplicate UV seam, so weld by exact exported position first.
"""
from pathlib import Path
from collections import Counter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import numpy as np
import json,struct,sys
BASE=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'world/geometry'
counts=Counter();report={}
with (root/'parish.bin').open('rb') as f:
    def word():return struct.unpack('<I',f.read(4))[0]
    def skip():f.seek(word(),1)
    for _ in range(word()):
        key=f.read(word()).decode();layer,mat=key.split(':')
        if layer not in ('tree','trees_far','thicket') or mat not in ('timber','bole','limb','bark'):
            for i in range(6):skip()
            continue
        v=np.frombuffer(f.read(word())[8:],dtype='<f4').reshape(-1,3)
        for i in range(4):skip()
        tri=np.frombuffer(f.read(word()),dtype='<i4').reshape(-1,3)
        _,weld=np.unique(v.view('V12').reshape(-1),return_inverse=True)
        triangles=weld[tri];edges=np.vstack((triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]))
        lo=edges.min(axis=1);hi=edges.max(axis=1);tags=lo.astype('int64')*len(v)+hi
        unique,rev,tally=np.unique(tags,return_inverse=True,return_counts=True)
        unsealed=int((tally==1).sum());balance=np.bincount(rev,weights=np.sign(edges[:,1]-edges[:,0]))
        stats=report.setdefault(key,Counter());stats['faces']+=len(tri);stats['open_edges']+=unsealed;stats['winding_imbalance']+=int(np.count_nonzero(balance))
        if mat=='bole':
            n=int(weld.max())+1
            net=coo_matrix((np.ones(len(lo),dtype=np.uint8),(lo,hi)),shape=(n,n))
            stats['unified_trunks']+=connected_components(net,directed=False,return_labels=False)
        counts['boundary']+=unsealed;counts['winding']+=int(np.count_nonzero(balance))
for group,row in sorted(report.items()):print(group,dict(row))
print('UNSEALED EDGES:',counts['boundary'],'| ORIENTATION IMBALANCE:',counts['winding'])
survey=json.loads((root/'survey.json').read_text('utf8'))
if len(sys.argv)==1:
    assert counts['boundary']==0 and counts['winding']==0
    assert report['tree:bole']['unified_trunks']==survey['woodland']['fused_boles']>=24
    print('PASS | Closed stems and one connected basal shell per foreground tree')
