"""Original stereo score and location mix for Ash Parish. No external music or dialogue."""
from pathlib import Path
import json, math
import numpy as np
from scipy.io import wavfile
from scipy import signal as sig
from functools import lru_cache
R=Path(__file__).resolve().parents[1]; data=json.loads((R/'world/film/track.json').read_text('utf8'))
D=sum(s['frames'] for s in data)/24; rate=24000; N=int(D*rate); tr=np.arange(N)/rate; tau=2*np.pi
rng=np.random.default_rng(391617); rand=rng.uniform
room=np.zeros((N,2)); music=room.copy(); fx=room.copy()

def s_curve(t):
    t=np.clip(t,0.,1.);return t*t*(3-2*t)
def win(t,start,end,rise,fall):return s_curve((t-start)/rise)*s_curve((end-t)/fall)
def place(bus,x,start,amp,pan=0):
    a=round(rate*start);n=min(len(x),N-a);v=x[:n]*amp
    if n>0:
        bus[a:a+n,0]+=v*math.sqrt(1-pan);bus[a:a+n,1]+=v*math.sqrt(1+pan)
@lru_cache(None)
def wav(name):
    sr,x=wavfile.read(R/f'world/sound/{name}.wav');assert sr==rate
    return x.astype(float)/32768

def bed(key,start,end,level,offset,pan,fade=1.8):
    a=wav(key);j=(np.arange(N)+round(rate*offset))%len(a)
    w=win(tr,start,end,fade,fade)*level
    for k in range(2):room[:,k]+=w*(a[j,k] if a.ndim==2 else a[(j+k*9)%len(a)]*math.sqrt(1+pan*(2*k-1)))

def source(key,off,dur,when,amp,pan,stretch=1.):
    v=wav(key)[round(rate*off):round(rate*(off+dur))]
    if stretch!=1.:v=sig.resample_poly(v,round(stretch*100),100)
    t=np.arange(len(v))/rate;v*=win(t,0,len(v)/rate,.036,.20)
    place(fx,v,when,amp,pan)

def colored(n,lo,hi):
    v=sig.sosfilt(sig.butter(2,[lo,hi],fs=rate,btype='band',output='sos'),rng.normal(size=n));return v/(np.std(v)+1e-6)

def reverb(bus,seconds,density,mix):
    t=np.arange(int(seconds*rate))/rate
    for k in range(2):
        ir=rng.normal(size=len(t))*np.exp(-6*t/seconds)*s_curve((t-.017)/.033)
        ir=sig.sosfilt(sig.butter(2,density,fs=rate,output='sos'),ir);ir=ir/np.sqrt(ir@ir)
        cross=.78*bus[:,k]+.22*bus[:,1-k]
        bus[:,k]+=mix*sig.oaconvolve(cross,ir)[:N]

def note(no):return 440*2**((no-69)/12)

def bow(start,end,key,vol,pan):
    # Detuned, slowly bending string harmonics. Bow pressure and vibrato do not share a clock.
    t=np.arange(round((end-start)*rate))/rate;freq=note(key);dur=end-start
    env=win(t,0,dur,min(2.9,dur*.32),min(3.8,dur*.39))*(.87+.10*np.sin(t*1.63+key)+.03*np.sin(t*6.9))
    for lane in range(2):
        base=freq*(1.+(lane-.5)*.0029);phase=tau*base*t+.23*np.sin(.71*t+rand(0,6))+.036*np.sin(27.13*t+.56*np.cos(t))
        a=colored(len(t),550,2300)*.011
        for h,partial in enumerate((1.,.56,.29,.14,.073,.057,.036,.021,.013),1):
            a+=(.78+.22*np.sin(t*(.45+h*.18)+rand(0,6)))*partial*np.sin(phase*h+rand(-2,2)+.037*t*h*h/3)
        place(music,a*env,start,vol*.53,pan+(.17 if lane else -.17))

def felt(start,key,vol,pan):
    t=np.arange(round(rate*8.2))/rate;f=note(key);p=np.zeros_like(t)
    for i,a in enumerate([1,.47,.32,.115,.095,.044,.023,.015,.007],1):
        h=i*f*math.sqrt(1+.00023*i*i);p+=a*np.sin(tau*h*t+.018*np.sin(6*t)+rand(-.7,.7))*np.exp(-(.59+.173*i)*t)
        p+=.54*a*np.sin(tau*(h*1.00094)*t)*np.exp(-(.65+.17*i)*t)
    p+=colored(len(t),220,1300)*.12*np.exp(-37*t)
    place(music,p*win(t,0,8.2,.018,.51),start,vol,pan)

if __name__=='__main__':
    # Outdoor wind narrows and drops through each doorway. No walking sounds on the crane.
    bed('gale_low',-.9,D+.4,.55,7.0,0)
    room *= (1-.62*win(tr,20.8,24.97,.66,.8)-.46*win(tr,31.4,35.55,.72,.63)-.81*win(tr,42.4,57.72,2.3,1.55))[:,None]
    bed('chapel_leaks',41.35,57.68,.38,3.15,-.26,1.5)
    bed('reedwater',55.8,76.6,.26,8.26,-.26,2.2)
    bed('reedwater',60.73,74.1,.17,16.3,.47,1.43)
    # Distinct sync points: loose metal, a single sheet, the granary cable, bridge ties and bell.
    source('loose_tin',7.47,2.4,9.31,.37,-.37,.96)
    source('loose_tin',3.49,3.1,17.38,.28,.28,1.06)
    source('tether',1.20,2.25,25.41,.23,.50,1.31)
    source('loose_tin',17.94,3.14,28.88,.28,-.41,1.14)
    source('tether',5.48,2.19,32.06,.29,-.42,1.27)
    source('tether',19.1,3.6,61.57,.31,.41,.95)
    source('tether',1.23,2.34,66.18,.31,-.45,1.37)
    for a,v,p in [(6.12,.13,.3),(35.55,.48,-.28),(40.19,.24,-.19),(54.09,.20,.12),(70.37,.33,-.22)]:
        source('toll',16.54,5.3,a,v,p,1.26)
    for i,(a,k,d,v,pan) in enumerate([(12.88,'dirt',.84,.13,-.09),(13.68,'dirt',.78,.13,.09),(14.46,'dirt',.81,.114,-.06),(15.32,'dirt',.86,.10,.08),(21.45,'brick',.79,.086,-.14),(22.31,'brick',.76,.09,.17),(23.12,'brick',.8,.075,-.12)]):
        source(k+str(i%3),0.,.51,a,v,pan,1.10)
    # A five-note theme opens out across the water. Leave the altar almost unscored.
    for row in [( .35,14.3,38,.073,-.06),(2.1,12.96,45,.027,.23),(9.51,21.66,34,.06,.1),(13.0,23.1,41,.042,-.28),(17.12,26.89,48,.027,.36),(21.86,30.81,33,.044,-.10),(24.46,36.02,40,.032,.24),(27.21,37.86,46,.033,-.37),(31.26,43.7,38,.058,.10),(35.21,45.62,45,.035,-.14),(38.67,49.8,53,.028,.36),(41.73,50.54,50,.029,-.32),(48.7,57.64,38,.021,.03),(52.65,63.4,41,.046,-.13),(54.95,65.49,48,.035,.31),(58.2,68.75,34,.074,-.11),(59.63,68.37,53,.038,-.37),(61.38,69.97,57,.026,.21),(63.01,70.62,52,.032,.32),(65.21,76.35,38,.065,.04),(67.42,76.24,45,.032,-.26),(69.40,76.30,50,.041,.19)]:bow(*row)
    for a,k,v,p in [(3.91,69,.043,-.17),(6.29,64,.035,.17),(8.13,62,.043,-.14),(14.29,65,.034,.22),(16.12,60,.031,-.18),(22.34,57,.035,-.17),(24.68,64,.023,.16),(29.45,62,.038,.11),(32.77,58,.029,-.34),(37.21,69,.049,-.16),(39.81,64,.036,.21),(41.88,62,.034,-.17),(44.4,53,.032,.29),(46.35,57,.026,-.23),(50.66,74,.022,.29),(56.84,65,.035,-.25),(58.37,69,.034,.24),(61.26,72,.046,-.13),(62.76,69,.034,.21),(65.6,64,.033,-.33),(69.37,62,.053,.1),(72.64,57,.024,-.14)]:felt(a,k,v,p)
    reverb(fx,3.85,3080,.30);reverb(music,5.6,2670,.43)
    combined=room*.87+fx+music*1.10
    combined=sig.sosfilt(sig.butter(2,33,fs=rate,btype='highpass',output='sos'),combined,axis=0)
    combined*=win(tr,0.,D-.02,.99,2.87)[:,None]
    combined*=.101/np.sqrt(np.mean(combined**2));combined=.887*np.tanh(combined/.887)
    combined=sig.resample_poly(combined,2,1,axis=0)
    print('duration',D,'rms',20*np.log10(np.sqrt((combined**2).mean())),'peak',20*np.log10(np.max(abs(combined))))
    for second in range(0,int(D),5):
        chunk=combined[second*48000:(second+5)*48000];print(second,'s rms %.1f dB, peak %.1f dB'%(20*np.log10(np.sqrt((chunk**2).mean())),20*np.log10(np.max(abs(chunk)))))
    wavfile.write(R/'cache/parish-stereo.wav',48000,np.int16(32767*combined))
