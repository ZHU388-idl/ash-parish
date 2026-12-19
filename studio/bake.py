"""Sky visibility, offline. Embree is only needed by the generator, not the player."""
from kit import *
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

def refine(o):
 a=vectors(o.a);i=idx(o.f);limit=1.05 if o.layer in ('chapel','gate','inside') else 1.65
 done=[]
 for _ in range(12):
  v=a[i,:3];e=v[:,[1,2,0]]-v;d=(e*e).sum(2);where=d.argmax(1);m=d.max(1)>limit**2
  if not m.any():break
  done.append(i[~m]);v=i[m];j=where[m];k=np.arange(len(v));b=v[k,j];c=v[k,(j+1)%3];d=v[k,(j+2)%3];a0=np.arange(len(v),dtype='i')+len(a)
  a=np.concatenate((a,(a[b]+a[c])*.5));i=np.concatenate((np.column_stack((b,a0,d)),np.column_stack((a0,c,d))))
 if done:
  o.a=array.array('f');o.f=array.array('i');o.raw(a,np.concatenate(done+[i]))
def shade(objs):
 scene=EmbreeScene();scene_geo=[]
 for o in objs:
  if o.layer in ('far','herb','thicket','trees_far','water','glint','particles'):continue
  a=vectors(o.a);iii=idx(o.f);triangles=a[iii,:3]
  if o.layer in ('scatter','detail','tree'):
   size=np.max(np.abs(triangles[:,0]-triangles[:,2]),axis=1);triangles=triangles[size>.11]
  if len(triangles):scene_geo.append(TriangleMesh(scene,np.ascontiguousarray(triangles)))
 from scanbed import occluders
 from streets import placements
 for proxy in occluders(placements):scene_geo.append(TriangleMesh(scene,proxy))
 info('sky visibility structure ready')
 for o in objs:
  if o.layer in ('chapel','gate','inside','town','yard','depot'):refine(o)
 by_layer=collections.defaultdict(list)
 for o in objs:
  if o.layer not in ('far','water','trees_far','glint','herb','thicket','twigs'):by_layer[o.layer].append(o)
 for l,things in by_layer.items():
  arrays=[vectors(o.a) for o in things];num=sum(len(a) for a in arrays);pts=np.vstack([a[:,:6] for a in arrays]);res=np.ones(num,'f')
  count={'scatter':5,'tree':4,'detail':8,'land':10,'chapel':36,'inside':32,'gate':28,'town':18}.get(l,13)
  for start0 in range(0,num,120000):
   v=pts[start0:start0+120000];p=v[:,:3];normal=v[:,3:6];origins=np.ascontiguousarray(p+normal*.037);oc=np.zeros(len(v),'f');weight=oc.copy()
   for k in range(count):
    z=(k+.5)/count*1.52-.52;angle=k*2.39996323;r=sqrt(1-z*z);d=np.array([cos(angle)*r,sin(angle)*r,z],'f');q=np.maximum(np.einsum('ij,j->i',normal,d),0)*(.62+.38*z)
    q+=.062*max(0,z);active=q>.0
    if not active.any():continue
    hit=scene.run(origins[active],np.tile(d,(np.count_nonzero(active),1)),query='DISTANCE');hit=np.minimum(hit,24.)
    oc[active]+=q[active]*(.30*np.exp(-1.78*hit)+.70*np.exp(-.115*hit));weight+=q
   dark=oc/np.maximum(.05,weight)
   res[start0:start0+len(v)]=np.clip(1.-dark*1.20,.12,1)
  k=0
  for a in arrays:a[:,11]=res[k:k+len(a)];k+=len(a)
  info(l,num,'vertices')
