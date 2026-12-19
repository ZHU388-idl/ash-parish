"""Optional refresh of the CC0 source maps. Cached by asset id and verified against Poly Haven file hashes."""
from pathlib import Path
import hashlib, json, concurrent.futures as cf, time, urllib.request as req, random
ROOT=Path(__file__).resolve().parents[1]
cache=ROOT/'cache'; media=ROOT/'world'/'media'
textures={
 'brick':'church_bricks_02','peel':'rough_plaster_brick_02','lime':'worn_mossy_plasterwall','stone':'old_stone_wall_02','dust':'concrete_debris','mud':'brown_mud_rocks_01','grass':'withered_grass','grit':'gravel_road','plank':'wooden_rough_planks','tarnish':'rusty_metal_02','tin':'rusty_corrugated_iron','cement':'cracked_concrete_wall','bark':'bark_willow_02','brick2':'broken_brick_wall','tile':'monastery_stone_floor','rock':'lichen_rock','red':'rusty_painted_metal','moss':'mossy_brick','crack':'worn_cracked_plaster','asphalt':'worn_asphalt','track':'muddy_tracks','earth':'forest_ground_04','blue':'blue_plaster_weathered','roof':'roof_slates_03','black':'burned_ground_01','timber':'rough_wood',
 'sky':'wasteland_clouds_puresky','dawn':'kloppenheim_06_puresky','gale':'kloofendal_28d_misty_puresky'}
meta=json.loads((ROOT/'assets.json').read_text('utf8'))
hi='brick peel lime stone dust mud track grass tile rock cement'.split()
def get(url,path,md=None):
 if path.is_file() and (not md or hashlib.md5(path.read_bytes()).hexdigest()==md):return path.read_bytes()
 for n in range(5):
  try:
   with req.urlopen(req.Request(url,headers={'User-Agent':'AshParish/1.0 (independent 3D art project)'}),timeout=45) as f:d=f.read()
   if md and hashlib.md5(d).hexdigest()!=md:raise ValueError('incomplete')
   path.write_bytes(d);return d
  except Exception as e:
   if n==0 or n==4:print('Retry',path,str(e),flush=True)
   time.sleep(2**n+random.random())
 raise Exception('failed '+url)
def fetch(k):
 a=textures[k]; spec=json.loads(get('https://api.polyhaven.com/files/'+a,cache/(a+'.json')))
 if meta[a]['type']==0:
  x=spec['hdri']['4k']['hdr']; get(x['url'],cache/(k+'.hdr'),x['md5']); print('sky',k,flush=True);return
 for name,tag in [('diff','base'),('nor_gl','normal'),('arm','arm')]:
  keys=[key for key in spec if key.lower().startswith(name)]
  if not keys: print(k,tag,'missing',spec.keys(),flush=True);continue
  res='2k' if k in hi and tag!='arm' else '1k'
  x=spec[keys[0]][res]['jpg'];get(x['url'],cache/(k+'_'+tag+'.jpg'),x['md5']);print(k,tag,x['size'],flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6) as pool:
  fut=[pool.submit(fetch,k) for k in ['sky','dawn']+[k for k in textures if k not in ('sky','dawn')]]
  for f in cf.as_completed(fut):
   if f.exception(): print(f.exception(),flush=True)
