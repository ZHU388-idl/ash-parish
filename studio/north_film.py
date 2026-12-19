"""Second reel. Independently rendered shutters and original sound, keeping the first master intact."""
import film_finish as f
import film_sound as score
from PIL import Image, ImageDraw
import numpy as np
import json, subprocess, re, io, hashlib, sys
from scipy.io import wavfile
from scipy import signal

track=json.loads((f.R/'world/film/north.json').read_text('utf8'))
f.T=track; f.keys=[]; f.starts={}; f.assets=f.C/'north-film-frames'
for shot in track:
    f.starts[shot['id']]=len(f.keys);f.keys += [shot['id']]*shot['frames']
f.N=len(f.keys);f.D=f.N/24;f.filmpath=f.G/'Ash-Parish-North.mp4'
f.inside.update({'slate':.44,'works':.39,'pump':.84,'gauge':.91,'switch':.56})
f.cards={key:(a,b,mode,f.text_card(cn,en,mode)) for key,a,b,cn,en,mode in [
    ('wreck',.25,4.36,'灰潮镇 · 北岸','ASH PARISH   /   NORTH BANK','small'),
    ('works',.18,4.43,'二号泵房','PUMP HOUSE   /   02','small'),
    ('home',.44,4.58,'回望圣堂','ACROSS THE WATER','small')]}

def sound():
    s=score;s.N=int(f.D*s.rate);s.tr=np.arange(s.N)/s.rate;s.room=np.zeros((s.N,2));s.music=s.room.copy();s.fx=s.room.copy()
    s.bed('gale_low',-.3,38.4,.47,3.,.04);s.room*=(1-.78*s.win(s.tr,20.2,32.5,1.1,1.3))[:,None]
    s.bed('reedwater',-.5,19.55,.37,6.4,.25);s.bed('reedwater',31.24,38.35,.31,14.55,-.25,1.2)
    s.bed('chapel_leaks',20.64,32.62,.46,3.7,-.31,1.03)
    for cue in [('tether',1.1,3.,1.2,.39,.33,1.32),('tether',18.9,2.7,8.93,.29,-.24,1.1),('loose_tin',7.47,2.75,17.62,.32,.43,1.17),('toll',16.54,5.19,32.29,.4,-.15,1.16)]:s.source(*cue)
    for j,t in enumerate((5.17,5.98,6.74,7.49,8.19,13.07,13.86,14.7,21.12,21.99,22.87)):
        s.source(('deck' if t<20 else 'brick')+str(j%3),0,.56,t,.089,(-1)**j*.123,1.08)
    for q in [(.04,10.8,38,.064,.09),(2.32,12.4,45,.031,-.31),(7.92,18.7,34,.052,-.21),(11.75,21.4,41,.034,.1),(13.6,22.36,48,.027,.24),(17.31,27.41,36,.041,-.23),(23.5,32.7,43,.021,.29),(26.13,37.86,38,.068,.04),(29.53,38.,45,.036,-.27),(31.83,38.,50,.044,.3)]:s.bow(*q)
    for q in [(3.77,62,.029,.26),(6.42,69,.041,-.21),(9.87,65,.028,.03),(12.33,64,.035,.18),(17.53,57,.038,.12),(21.21,60,.026,-.24),(26.22,69,.024,.18),(29.62,64,.04,.13),(32.28,62,.051,-.16)]:s.felt(*q)
    s.reverb(s.fx,3.5,2600,.28);s.reverb(s.music,5.35,2650,.44)
    v=signal.sosfilt(signal.butter(2,32,fs=s.rate,btype='highpass',output='sos'),s.room+s.fx+s.music*1.07,axis=0)
    v*=s.win(s.tr,0,f.D-.04,1.,2.98)[:,None];v*=.103/np.sqrt(np.mean(v*v));v=.858*np.tanh(v/.858)
    wavfile.write(f.C/'north-stereo.wav',48000,np.int16(32767*signal.resample_poly(v,2,1,axis=0)))

def subs():
    cues=[(.57,4.06,'桥断在最后一座完整的桥墩上。'),(4.92,8.7,'从铁轨左侧下去，检修道还在。'),(9.25,12.02,'河心的阀轮已经锈死。'),(12.72,16.94,'沿着水管，就能找到北岸的二号泵房。'),(17.6,20.51,'东角的屋顶砸穿了砖墙。'),(21.16,24.82,'机房里还听得见滴水声。'),(25.37,28.05,'压力表的指针停在了这里。'),(28.7,31.61,'配电柜上方，灯还亮着。'),(32.43,36.87,'从西门绕到岸边，钟声又传了过来。')]
    (f.C/'north-zh.srt').write_text(''.join(f'{i}\n{f.timecode(a)} --> {f.timecode(b)}\n{line}\n\n' for i,(a,b,line) in enumerate(cues,1)),'utf-8-sig')
    text=';FFMETADATA1\ntitle=灰潮镇 · 北岸 | Ash Parish — North Bank\n'
    for a,b,label in [(0,294,'断桥与河心阀台'),(294,768,'二号泵房'),(768,912,'隔河回望')]:text+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={label}\n'
    (f.C/'north-chapters.ffmeta').write_text(text,'utf8')

def verify():
    def run(*args):return subprocess.run([f.ff,'-hide_banner','-nostdin','-i',str(f.filmpath),*args],capture_output=True,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    result=run('-xerror','-map','0:v:0','-map','0:a:0','-af','ebur128=peak=true:framelog=verbose','-f','null','-').stderr.decode('utf8','replace')
    (f.R/'checks/north-decode-09.log').write_text(result,'utf8')
    for a in ['Duration: 00:00:38.00','Video: h264','1920x1080','24 fps','48000 Hz, stereo','Subtitle: mov_text','yuv420p(tv, bt709, progressive)']:assert a in result,a
    assert re.search(r'frame=\s*912\s.*Lsize=',result)
    assert result.split('Stream mapping:')[0].count('Chapter #0:')==3
    subtitles=run('-map','0:s:0','-f','srt','pipe:1').stdout.decode('utf-8-sig')
    assert subtitles.split()==(f.C/'north-zh.srt').read_text('utf-8-sig').split()
    loud=float(re.search(r'I:\s+([\d.-]+) LUFS',result)[1]);peak=float(re.search(r'Peak:\s+([\d.-]+) dBFS',result)[1]);assert -25.<loud<-12. and peak<-.45
    sheet=Image.new('RGB',(1696,1056),(15,22,23));d=ImageDraw.Draw(sheet);d.text((31,19),'灰潮镇  /  北岸',font=f.font('simsun.ttc',44),fill='#e5c590');d.text((1660,45),'ASH PARISH     /     NORTH BANK      •      00:38',font=f.font('times.ttf',22),anchor='rm',fill='#d5d6cb')
    worst=0
    for j,cut in enumerate(track):
        n=f.starts[cut['id']]+cut['frames']//2
        raw=run('-v','error','-ss',str(n/24),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1').stdout
        im=Image.frombytes('RGB',(1920,1080),raw);delta=np.mean(abs(np.array(im.resize((192,108)),dtype='i2')-np.array(f.image(n).resize((192,108)),dtype='i2')));worst=max(worst,delta);assert delta<4.
        sheet.paste(im.resize((542,305),Image.Resampling.LANCZOS),(28+549*(j%3),88+312*(j//3)))
    sheet.save(f.G/'Ash-Parish-North.jpg',quality=95,subsampling=0)
    print('PASS 38.00 s | 912 frames | 1920x1080 H.264 BT.709 24 fps | AAC 48kHz stereo | 3 chapters | 9 recovered subtitles')
    print('9 cuts checked | maximum mean pixel difference',round(worst,3),'| LUFS',loud,'| true peak',peak)
    print('SHA256',hashlib.sha256(f.filmpath.read_bytes()).hexdigest())
if __name__=='__main__':
    if '--check' not in sys.argv:sound();subs();f.encode(north=True)
    verify()
