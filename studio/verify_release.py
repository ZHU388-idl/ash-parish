"""Check final mux, decode both streams, read back text, and build a proof sheet from the movie itself."""
from film_finish import *
from PIL import ImageOps
import hashlib,re,io
CHECK=R/'checks'

def run(*args):
    return subprocess.run([ff,'-hide_banner','-nostdin','-y',*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),check=True)

def frame(n):
    res=run('-v','error','-ss',f'{n/F:.7f}','-i',filmpath,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1')
    return Image.frombytes('RGB',(W,H),res.stdout)

def inspect():
    res=run('-xerror','-i',filmpath,'-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-fps_mode','passthrough','-f','null','-')
    text=res.stderr.decode('utf8','replace').replace('\r\n','\n');(CHECK/'film-decode.log').write_text(text,'utf8')
    assert 'UDTA parsing failed' not in text
    for tag in ['Duration: 00:01:16.25','Video: h264','1920x1080','24 fps','Audio: aac','48000 Hz, stereo','Subtitle: mov_text','yuv420p(tv, bt709, progressive)']:
        assert tag in text,tag
    assert re.search(r'frame=\s*1830\s.*Lsize=',text),text[-480:]
    chapter_line=re.findall(r'Chapter #0:\d+: start ([.\d]+), end ([.\d]+)',text.split('Stream mapping:')[0]);assert len(chapter_line)==6
    times=[0.,17.,28.25,35.,57.,69.25,76.25];assert [(float(a),float(b)) for a,b in chapter_line]==list(zip(times,times[1:]))
    stream=run('-v','error','-i',filmpath,'-map','0:s:0','-c:s','srt','-f','srt','pipe:1').stdout.decode('utf-8-sig')
    def clean(s):return [a.strip() for a in s.splitlines() if a.strip()]
    assert clean(stream)==clean((C/'story-zh.srt').read_text('utf-8-sig')) and stream.count('-->')==17
    peak=float(re.search(r'Peak:\s+([\d.-]+) dBFS',text)[1]);lufs=float(re.search(r'I:\s+([\d.-]+) LUFS',text)[1]);assert -25.<lufs<-12. and peak < -.45
    with filmpath.open('rb') as file:
        head=file.read(524288);assert b'nclx\x00\x01\x00\x01\x00\x01' in head;assert 0<head.find(b'moov')<head.find(b'mdat')
    print('PASS: movie decoded end to end; 1920 x 1080 / 24 fps / H.264 BT.709 / 1830 frames / 76.25 seconds')
    print('PASS: stereo AAC 48 kHz, %.1f LUFS, %.1f dBFS true peak; 17 timed Chinese cues recovered; 6 exact chapters; fast-start'% (lufs,peak))
    print('SHA256:',hashlib.sha256(filmpath.read_bytes()).hexdigest())

def art():
    poster=expose(starts['gates']+33)
    y,x=np.mgrid[0:H,0:W];m=.97-.52*np.exp(-((x-224)/693)**2-((y-847)/353)**2)-.19*(y/H)**4
    poster=ImageChops.multiply(poster,mono(m));pic,mask=text_card('灰潮镇','ASH PARISH','poster');poster.paste(pic,(81,542),mask)
    d=ImageDraw.Draw(poster);gold='#dbc098';white='#edeada'
    d.line((133,895,189,895),gold,2);tracked(d,213,903,'一部三维场景短片',font('simsun.ttc',26),5,white)
    tracked(d,513,903,'/   01:16',font('times.ttf',27),3,gold)
    poster.save(G/'Ash-Parish-Poster.jpg',quality=97,subsampling=0)
    poster.resize((1120,630),Image.Resampling.LANCZOS).save(C/'poster-small.jpg',quality=93)
    sheet=Image.new('RGB',(1860,1244),(15,20,20));d=ImageDraw.Draw(sheet)
    tracked(d,43,69,'灰潮镇',font('simsun.ttc',48),7,white);tracked(d,256,68,'ASH PARISH',font('times.ttf',25),6,gold)
    d.text((1816,65),'场景短片   /   01:16',font=font('msyh.ttc',22),fill=gold,anchor='rs')
    chosen=['roots','truck','road','post','mill','gates','nave','votive','choir','shore','rails','parish']
    proof=Image.new('RGB',(1536,1734),(16,20,20));delta=[]
    for j,s in enumerate(T):
        key=s['id'];n=starts[key]+s['frames']//2
        im=frame(n);check=np.array(im.resize((192,108)),dtype=np.int16);ref=np.array(image(n).resize((192,108)),dtype=np.int16)
        difference=float(np.mean(np.abs(check-ref)));delta.append(difference);assert difference<4,(key,difference)
        proof.paste(im.resize((510,287),Image.Resampling.LANCZOS),((j%3)*512,(j//3)*289))
        if key not in chosen:continue
        i=chosen.index(key);x=42+(i%3)*596;y=106+(i//3)*282
        crop=ImageOps.fit(im,(584,270),method=Image.Resampling.LANCZOS,centering=(.5,.73) if key in cards else (.5,.47))
        sheet.paste(crop,(x,y))
    sheet.save(G/'Ash-Parish-ContactSheet.jpg',quality=95,subsampling=0)
    proof.save(C/'movie-readback.jpg',quality=95)
    print('PASS: sampled all 18 camera moves from delivered MP4, mean pixel error range %.2f to %.2f of 255.'%(min(delta),max(delta)))

def orchard():
    compact=Image.new('RGB',(1680,650),(17,23,23));d=ImageDraw.Draw(compact)
    d.text((38,20),'荒果园  /  卡车西南坡',font=font('msyh.ttc',32),fill='#f1e9d9')
    d.text((1636,39),'同机位对照      ASH PARISH',font=font('msyh.ttc',18),fill='#c8b895',anchor='rm')
    for j,(folder,title,note) in enumerate([('cache/orchard-before','修整前','高大的放射状灌木遮住了地形。'),('checks','修整后','倒木、树桩、枯草和残存的石埂沿着坡面分布。')]):
        x=40+j*806;img=Image.open(R/folder/'route_orchard_hill.png').convert('RGB')
        compact.paste(img.resize((794,447),Image.Resampling.LANCZOS),(x,88))
        d.text((x,552),title,font=font('msyh.ttc',24),fill='#e5c397');d.text((x,594),note,font=font('msyh.ttc',20),fill='#dcded9')
    compact.save(CHECK/'orchard-before-after-v08.jpg',quality=96,subsampling=0)

def game():
    routes=json.loads((R/'world/routes.json').read_text('utf8')); seen=0
    def read(label):
        msg=(CHECK/f'{label}.log').read_text('utf8');err=(CHECK/f'{label}-error.log').read_text('utf8');assert not err.strip() and 'FAIL |' not in msg and 'ERROR:' not in msg
        assert 'Geometry batches: 789 | collision triangles: 212387' in msg and 'Scan instances: 154 | kits: 16' in msg
        return msg
    for key,label in [('main','walk-main-08'),('granary','granary-cross-08'),('block','walk-block-08'),('orchard','walk-orchard-08')]:
        msg=read(label); passes=re.findall(r'^PASS \| (\d+) ([^|]+?) \| .*?standing=true',msg,re.M);shots=re.findall(r'^SCREENSHOT \| (\d+) .*? \| 0 \| (.+?\.png)',msg,re.M)
        assert len(passes)==len(shots)==len(routes[key]) and 'Walk test PASS:' in msg
        for j,((index,location),(index2,im)) in enumerate(zip(passes,shots)):
            assert int(index)==int(index2)==j+1 and location==routes[key][j][0]
            with Image.open(CHECK/Path(im).name) as pic:assert pic.size==(1600,900);pic.verify()
        seen+=len(passes);print('PASS:',key,len(passes),'checkpoints with standing contact and valid image')
        im=Image.open(CHECK/f'route-{key}-v08.jpg');im.thumbnail((1032,1550),Image.Resampling.LANCZOS);im.save(C/f'route-{key}-small.jpg',quality=92)
    assert seen==102
    for label in ['controls-compact-08','controls-08']:
        msg=read(label);assert 'CONTROL TEST | failures=0' in msg and msg.count('PASS |')==30; print('PASS:',label,'30 checks')
    for label,count in [('grove-08',23),('survey-08',38)]:
        msg=read(label);ids=re.findall(r'^Route view (.+?): 0$',msg,re.M);assert len(ids)==count
        for name in ids:
            with Image.open(CHECK/f'route_{name}.png') as im:assert im.size==(1920,1080);im.verify()
        print('PASS:',label,count,'survey images')
    assert 'byte for byte: 4735' in read('payloads-08')
    print('PASS: final build / 4735 mesh blocks, controls, 102 route checks and 61 survey images')
if __name__=='__main__':
    game();orchard();inspect();art()
