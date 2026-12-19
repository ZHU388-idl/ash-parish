"""Two real shutter samples per delivered frame. Use --proof to inspect the grade and titles before muxing."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
import json, sys, math, subprocess, os, time
from functools import lru_cache
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import imageio_ffmpeg
R=Path(__file__).resolve().parents[1];C=R/'cache';G=R/'gallery';G.mkdir(exist_ok=True)
T=json.loads((R/'world/film/track.json').read_text('utf8'));N=sum(s['frames'] for s in T); F=24; W,H=1920,1080;D=N/F
filmpath=G/'Ash-Parish-灰潮镇.mp4'
ff=imageio_ffmpeg.get_ffmpeg_exe()
assets=C/'film-frames';FONT=Path('C:/Windows/Fonts'); starts={}; keys=[]
for item in T:
    starts[item['id']]=len(keys);keys.extend([item['id']]*item['frames'])

def ease(x):
    x=min(1,max(0,x));return x*x*(3-2*x)

def env(t,a,b,r,s):return ease((t-a)/r)*ease((b-t)/s)

def tracked(d,x,y,text,font,gap,fill,sw=0):
    for i,c in enumerate(text):
        d.text((round(x),round(y)),c,fill,font=font,anchor='ls',stroke_width=sw,stroke_fill=fill)
        x+=font.getlength(c)+gap
    return x-gap

def font(key,size):return ImageFont.truetype(str(FONT/key),size)

def text_card(cn,en,mode='small'):
    # Supersampled Song typography. Shadows fall on the plate, not on the typesetting.
    S=3;wide=mode in ('main','poster'); sz=150 if mode=='poster' else 103 if wide else 48
    w,h=(980,380) if mode=='poster' else (700,268) if wide else (785,189)
    im=Image.new('RGBA',(w*S,h*S));draw=ImageDraw.Draw(im)
    body=font('simsun.ttc',sz*S); latin=font('times.ttf',(36 if mode=='poster' else 27 if wide else 20)*S)
    xx=38*S;y=(218 if mode=='poster' else 146 if wide else 94)*S
    ink=(244,239,220,255); brass=(231,202,154,255)
    end=tracked(draw,xx,y,cn,body,(sz*.23 if wide else 8)*S,ink,3 if mode=='poster' else 2 if wide else 1)
    if wide:
        top=y+(76 if mode=='poster' else 55)*S
        spacing=(end-xx-6*S-sum(latin.getlength(c) for c in en))/(len(en)-1)
        tracked(draw,xx+4*S,top,en,latin,spacing,brass,0)
    else:
        yy=y+36*S
        draw.line((xx+3*S,yy-7*S,xx+49*S,yy-7*S),fill=brass,width=4)
        tracked(draw,xx+64*S,yy,en,latin,4.15*S,brass,0)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    alpha=im.getchannel('A');sh=Image.new('RGBA',im.size,(9,11,12,0))
    sh.putalpha(alpha.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5)).point(lambda x:min(142,int(1.08*x))))
    wide_shadow=Image.new('RGBA',im.size,(13,16,16,0));wide_shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(17)).point(lambda v:min(95,int(v*1.1))))
    result=Image.alpha_composite(Image.alpha_composite(wide_shadow,sh),im)
    return result.convert('RGB'),result.getchannel('A')

y,x=np.mgrid[-1:1:complex(H),-1:1:complex(W)]
def mono(array):return Image.fromarray(np.uint8(np.round(255*np.clip(array,0,1)))).convert('RGB')
falloff=mono(1.0-.087*((x*x+.87*y*y)/1.87)**1.38)
fade=mono(1-.62*np.exp(-((x+.89)/.52)**2-((y-.64)/.39)**2))
smallfade=mono(1-.52*np.exp(-((x+.91)/.41)**2-((y-.72)/.30)**2))
del x,y
black=Image.new('RGB',(W,H),(2,4,5))

# Per-camera printer lights. No synthetic sky, extra image planes or black bars.
inside={'sorting':1.,'flats':.37,'mill':.58,'hopper':.61,'breach':.91,'nave':.84,'choir':.66,'votive':.14,'truck':.19,'post':.22}
@lru_cache(None)
def grade(key):
    pixels=[0,10,26,47,75,105,151,195,229,255]
    stops=[ [3,8,22,45,77,111,162,204,233,251], [6,12,28,51,82,113,158,200,231,249], [8,15,31,52,81,109,151,192,224,243] ]
    lift=np.array([0,1,5,10,12,11,6,2,0,0])*inside.get(key,0.)
    if key=='parish':lift=np.array([0,-1,-3,-5,-5,-3,3,5,3,0])
    if key=='shore':lift=np.array([0,0,0,0,-1,-2,-3,-5,-5,-4])
    return [int(round(i)) for c in stops for i in np.interp(np.arange(256),pixels,np.array(c)+lift)]

labels=[('orchard',.06,5.29,'灰潮镇','ASH PARISH','main'),
    ('post',.18,3.88,'旧邮局','THE POST OFFICE','small'),
    ('mill',.09,3.40,'东村粮仓','EAST GRANARY','small'),
    ('gates',.42,4.74,'灰潮圣堂','THE PARISH CHURCH','small'),
    ('shore',.17,4.08,'南岸旧站','SOUTH BANK STATION','small')]
cards={key:(a,b,mode,text_card(cn,en,mode)) for key,a,b,cn,en,mode in labels}

def expose(n):
    with Image.open(assets/f'{2*n:06d}.jpg') as a,Image.open(assets/f'{2*n+1:06d}.jpg') as b:
        im=Image.blend(a,b,.5)
    return ImageChops.multiply(im.point(grade(keys[n])),falloff)

def composite(n,im):
    t=(n+.5)/F;k=keys[n]
    if k in cards:
        a,b,mode,(pic,mask)=cards[k];main=mode=='main';local=t-starts[k]/F
        gain=env(local,a,b,.85 if main else .48,.74 if main else .5)
        if gain>0:
            im=Image.blend(im,ImageChops.multiply(im,fade if main else smallfade),gain)
            xy=(91,683) if main else (81,794)
            im.paste(pic,xy,mask if gain>=1 else mask.point(lambda v:round(v*gain)))
    alpha=env(t,.05,D-.25,1.07,1.82)
    if alpha<1:im=Image.blend(black,im,alpha)
    return im

def image(n):return composite(n,expose(n))
def paint(n):return image(n).tobytes()

def proof():
    sheet=Image.new('RGB',(1536,6*289),(18,21,20));dr=ImageDraw.Draw(sheet)
    for j,s in enumerate(T):
        name=s['id']; n=starts[name]+s['frames']//2
        im=image(n);im.save(C/f'pl_{name}.jpg',quality=96,subsampling=0)
        sheet.paste(im.resize((510,287),Image.Resampling.LANCZOS),((j%3)*512,(j//3)*289))
    sheet.save(C/'grade-proof.jpg',quality=96)

def timecode(t):
    ms=round(t*1000);s,ms=divmod(ms,1000);m,s=divmod(s,60);return f'00:{m:02d}:{s:02d},{ms:03d}'

def subtitles():
    # Optional subtitle track for viewers who want the story. The establishing names are in the picture.
    lines=[(.54,3.28,'荒果园里，树桩上长出了苔。'),(9.11,12.39,'有人把轮胎和油桶留在了车头。'),(12.89,16.65,'从这里往北，沿着电线就能看见钟楼。'),(17.72,20.68,'邮局的外墙塌了一半。'),(21.26,24.30,'分拣室的两扇门还通着。'),(24.76,28.05,'街对面，公寓的楼板斜插在砖堆里。'),(28.85,31.53,'粮仓的屋顶陷了下去。'),(32.02,34.82,'料斗还悬在原处。'),(35.87,39.59,'穿过石门，钟声近了。'),(40.34,43.78,'南墙的缺口一直裂到屋脊。'),(44.43,48.95,'两排长椅之间，留着通向祭台的路。'),(50.55,53.05,'谁来点过这些蜡烛？'),(53.7,56.72,'风小了，能听见滴水声。'),(57.5,61.06,'绕过圣堂东墙，就是河边的旧站。'),(61.8,65.51,'木栈道把人引上了铁路桥。'),(66.08,69.1,'信号灯还亮着。铁轨到这里就断了。'),(70.63,74.74,'隔着河水，又传来一声钟响。')]
    (C/'story-zh.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{s}\n\n' for i,(a,b,s) in enumerate(lines,1)),encoding='utf-8-sig')
    chapters=[('roots','荒果园与南侧旧路'),('post','旧邮局与河堤公寓'),('mill','东村粮仓'),('gates','灰潮圣堂'),('shore','南岸旧站与断桥'),('parish','回望灰潮镇')]
    out=[';FFMETADATA1','title=灰潮镇 | Ash Parish','comment=Original 3D environment film · Ash Parish']
    for i,(name,title) in enumerate(chapters):
        end=starts[chapters[i+1][0]] if i+1<len(chapters) else N
        out+=['[CHAPTER]','TIMEBASE=1/24','START='+str(starts[name]),'END='+str(end),'title='+title]
    (C/'chapters.ffmeta').write_text('\n'.join(out)+'\n',encoding='utf8')

def encode(north=False):
    assert N==(912 if north else 1830) and all((assets/f'{i:06d}.jpg').is_file() for i in range(2*N))
    if not north:subtitles()
    tmp=C/('north-master-new.mp4' if north else 'master-new.mp4')
    args=[ff,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','24','-i','pipe:0','-channel_layout','stereo','-i',str(C/('north-stereo.wav' if north else 'parish-stereo.wav')),'-i',str(C/('north-zh.srt' if north else 'story-zh.srt')),'-f','ffmetadata','-i',str(C/('north-chapters.ffmeta' if north else 'chapters.ffmeta')),'-map','0:v','-map','1:a','-map','2:s','-map_metadata','3','-map_chapters','3','-c:v','libx264','-preset','medium','-crf','16','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','48','-force_key_frames',','.join(str(starts[k]/F) for k in starts),'-c:a','aac','-b:a','256k','-ar','48000','-metadata:s:a:0','handler_name=Stereo','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','handler_name=灰潮镇 · 中文导览','-disposition:s:0','0','-movflags','+faststart+write_colr',str(tmp)]
    started=time.monotonic()
    with (R/('checks/north-encode-error.log' if north else 'checks/film-encode-error.log')).open('w',encoding='utf8') as log:
        p=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            with ThreadPoolExecutor(max_workers=4) as pool:
                pending=deque();m=0
                for n in range(N):
                    while m<N and len(pending)<8:
                        pending.append(pool.submit(paint,m));m+=1
                    p.stdin.write(pending.popleft().result())
                    if n%96==0:print(f'{n}/{N}  {keys[n]}  {time.monotonic()-started:.1f} s',flush=True)
        finally:
            p.stdin.close();code=p.wait()
    if code:raise RuntimeError('See checks/film-encode-error.log')
    os.replace(tmp,filmpath)
    print(f'ENCODE OK | {N} frames | {D:.2f} s | {filmpath.stat().st_size:,} bytes',flush=True)

if __name__=='__main__':
    if '--proof' in sys.argv:proof()
    else:encode()
