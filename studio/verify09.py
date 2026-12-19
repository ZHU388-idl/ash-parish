"""Release checks for v09. Read the saved binaries and actual game logs, including camera files."""
from pathlib import Path
import hashlib,json,math,re,struct
from PIL import Image,ImageDraw,ImageFont,ImageOps
ROOT=Path(__file__).resolve().parents[1]; CHECK=ROOT/'checks'; WORLD=ROOT/'world'
read=lambda path:path.read_text('utf8')
survey=json.loads(read(WORLD/'geometry/survey.json'));routes=json.loads(read(WORLD/'routes.json'))
assets=json.loads(read(CHECK/'assets-09.json'))['totals']
assert survey['occlusion_baked'] and survey['build'].endswith('-09')
assert assets['scene placements']==len(survey['scanned_props'])==177
assert assets['spatial emitters']==13 and survey['woodland']['fused_boles']==30
with (WORLD/'geometry/parish.bin').open('rb') as stream: batches=struct.unpack('<I',stream.read(4))[0]
validation=read(CHECK/'validate-09.log').splitlines()[0];assert validation.startswith(f'VALID: {batches} batches')
assert 'UNSEALED EDGES: 0 | ORIENTATION IMBALANCE: 0' in read(CHECK/'wood-09.log')
assert 'ASSET AUDIT PASS' in read(CHECK/'audit-09.log')
print(validation);print('PASS | 30 fused near trees, no open edges or winding imbalance on wood layers')
print('PASS | 177 scanned placements, 16 model sets, 13 spatial emitters')
def report(name):
    log=read(CHECK/(name+'-09.log'));errors=read(CHECK/(name+'-09-error.log'))
    assert not errors.strip() and 'FAIL |' not in log and 'ERROR:' not in log, name
    assert f'Geometry batches: {batches} | collision triangles: 275609' in log
    assert 'Scan instances: 177 | kits: 16' in log
    return log
assert f'byte for byte: {batches*6+1}' in report('payloads');print('PASS |',batches*6+1,'packed geometry records checked byte for byte')
def check_picture(path,res):
    with Image.open(path) as im:
        assert im.size==res,path;im.load();assert im.convert('L').getextrema()[1]>30,path
for key,n in [('controls-compact',34),('controls',34)]:
    text=report(key);assert 'CONTROL TEST | failures=0' in text and text.count('PASS |')==n
    print('PASS |',key,n,'input and recovery checks')
assert set(routes)=={'main','granary','block','orchard','crossing'}
total=0
for key in routes:
    text=report('granary-cross' if key=='granary' else 'walk-'+key)
    points=re.findall(r'^PASS \| (\d+) ([^|]+?) \| ([.\d]+)m horizontal \| ([-.\d]+)m elevation \| standing=true',text,re.M)
    images=re.findall(r'^SCREENSHOT \| (\d+) .*? \| 0 \| (.+?\.png)',text,re.M)
    assert len(points)==len(images)==len(routes[key]) and 'Walk test PASS:' in text
    for j,((i,title,dx,dz),(idx,file)) in enumerate(zip(points,images)):
        assert int(i)==int(idx)==j+1 and title==routes[key][j][0]
        assert float(dx)<=.19 and abs(float(dz))<=(.13 if key=='crossing' and 26<=j<58 else .36)
        check_picture(CHECK/Path(file).name,(1600,900))
    total+=len(points); path=[(0.,-29.)]+[(p[1],p[2]) for p in routes[key]]
    print('PASS |',key,len(points),'grounded checkpoints and PNGs | %.1f m planned horizontal path'%sum(math.dist(a,b) for a,b in zip(path,path[1:])))
assert total==164
for key,views in [('survey',survey['shots']),('grove',json.loads(read(WORLD/'tests/grove.json')))]:
    names=re.findall(r'^Route view (.+?): 0$',report(key),re.M)
    assert len(set(names))==len(names)==len(views) and names==[a[0].lower().replace(' ','_') for a in views]
    for name in names:check_picture(CHECK/('route_'+name+'.png'),(1920,1080))
    print('PASS |',key,len(views),'survey images')
if (CHECK/'clean-play-09.log').exists():
    copy=report('clean-play');assert 'Walk test PASS:' in copy and copy.count('standing=true')==62
    assert not read(CHECK/'clean-import-09-error.log').strip() and 'ERROR:' not in read(CHECK/'clean-import-09.log')
    print('PASS | clean extraction, headless import and 62 checkpoints in portable build')
if (ROOT/'gallery/Ash-Parish-灰潮镇.mp4').exists():
    assert hashlib.sha256((ROOT/'gallery/Ash-Parish-灰潮镇.mp4').read_bytes()).hexdigest()=='ac5bd302261fe66827aec81624b576bdfd68db12c1032a10f301cd6b9b1ea285'
    print('PASS | original film unchanged')
if (CHECK/'north-film-09.log').exists():
    film=read(CHECK/'north-film-09.log');assert 'PASS 38.00 s' in film and '9 cuts checked' in film
    assert hashlib.sha256((ROOT/'gallery/Ash-Parish-North.mp4').read_bytes()).hexdigest() in film
    print('PASS | North Bank film matches decoded and sampled master')
print('PASS | 5 walking routes, 164 checkpoints including shared sections')
# Keep proof tied to the player rather than the detached film camera.
pts=[(26,'断裂的铁路桥'),(27,'向北的检修口'),(29,'回望坍塌段'),(31,'河心阀台'),(34,'北岸二号泵房'),(38,'穿过南门'),(40,'老机组与吊钩'),(42,'配电柜'),(45,'西侧门洞'),(48,'系船台回望圣堂'),(50,'东角的坍塌面'),(56,'返回铁路桥')]
sheet=Image.new('RGB',(1876,1670),'#101819');draw=ImageDraw.Draw(sheet)
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
draw.text((32,21),'灰潮镇    /    沿检修道到北岸',font=F(36),fill='#efe8db')
draw.text((1840,45),'ASH PARISH     /     62 个检查点     ·     玩家视角',anchor='rm',font=F(21),fill='#dcb985')
for j,(idx,label) in enumerate(pts):
    item=routes['crossing'][idx-1];path=CHECK/('walk_crossing_%02d_%s.png'%(idx,item[0].replace(' ','_')))
    x=32+606*(j%3);y=96+391*(j//3)
    with Image.open(path) as photo:sheet.paste(photo.convert('RGB').resize((600,338),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+2,y+345),'%02d'%idx,font=F(20),fill='#dcb985');draw.text((x+49,y+344),label,font=F(21),fill='#e4e3d7')
sheet.save(CHECK/'north-09.jpg',quality=95,subsampling=0)
