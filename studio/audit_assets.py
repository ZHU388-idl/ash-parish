import json, re, hashlib, wave, struct
from pathlib import Path
from collections import Counter
from urllib.parse import unquote
from PIL import Image
import numpy as np
BASE=Path(__file__).resolve().parents[1]
W=BASE/'world'; models=W/'models/polyhaven'; data=json.loads((W/'geometry/survey.json').read_text('utf8'))
manifest=json.loads((models/'manifest.json').read_text('utf8'))
uses=Counter(q['asset'] for q in data['scanned_props']); checks=Counter(); details={}
def require(flag,msg):
    if not flag: raise ValueError(msg)
def read_image(p):
    with Image.open(p) as im:
        im.load();require(im.width>0 and im.height>0 and im.getbbox(),str(p))
for name in sorted(manifest):
    spec=manifest[name];folder=models/name
    src=folder/spec['model_file'];g=json.loads(src.read_text(encoding='utf8'))
    require(g['asset']['version']=='2.0' and g['meshes'] and g['nodes'],name)
    referenced={src};_names=set(d.get('name','') for d in g['nodes']+g['meshes'])
    for prop in data['scanned_props']:
        if prop['asset']==name and 'piece' in prop: require(prop['piece'] in _names,str(prop))
    for buf in g['buffers']:
        target=folder/unquote(buf['uri']);require(target.stat().st_size>=buf['byteLength'],str(target));referenced.add(target);checks['buffers']+=1
    for bv in g['bufferViews']:
        require(bv['byteLength']+bv.get('byteOffset',0)<=g['buffers'][bv['buffer']]['byteLength'],str(src))
    for img in g['images']:
        target=folder/unquote(img['uri']);read_image(target);referenced.add(target);checks['model textures']+=1
    if 'md5' in spec:
        for path in referenced:require(path.relative_to(folder).as_posix() in spec['md5'],str(path))
        for rel,digest in spec['md5'].items():
            path=folder/rel;require(hashlib.md5(path.read_bytes()).hexdigest()==digest,str(path));checks['verified files']+=1
        checks['sets with per-file verification']+=1
    else:
        require('files_hash' in spec and sum(path.stat().st_size for path in referenced)==spec['downloaded_bytes'],name)
        checks['sets with structure+size only']+=1
    require(uses[name]>0 and spec['license']=='CC0 1.0',name)
    details[name]=dict(placed=uses[name],referenced=len(referenced),check='per-file MD5' if 'md5' in spec else 'glTF references, bytes, image decode only')
require(set(uses)==set(manifest),'missing model')
for path in (W/'media').iterdir():
    if path.suffix in ('.jpg','.png'):
        read_image(path);checks['world images']+=1
for path in (W/'sound').glob('*.wav'):
    with wave.open(str(path),'rb') as w:
        require(w.getframerate()==24000 and w.getsampwidth()==2 and w.getnchannels() in [1,2],path)
        vals=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2');require(vals.size==w.getnframes()*w.getnchannels() and np.max(np.abs(vals.astype('i4')))>800,path)
        checks['audio clips']+=1
        if re.match('^(dirt|brick|deck)[0-2]$',path.stem):checks['footsteps']+=1
checks['spatial emitters']=len(re.findall(r'^    spot\("', (W/'ValleySound.gd').read_text('utf8'),re.M))
require(checks['audio clips']==15 and checks['footsteps']==9 and checks['spatial emitters']==13,'audio inventory')
require(data['occlusion_baked'] and len(uses)==16,'build variant')
checks['scene placements']=sum(uses.values());checks['model sets']=len(uses)
for k,v in checks.items():print(k,v)
(BASE/'checks/assets-09.json').write_text(json.dumps(dict(totals=dict(checks),models=details),indent=2),'utf8')
print('ASSET AUDIT PASS')
