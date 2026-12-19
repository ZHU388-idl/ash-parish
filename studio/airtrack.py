"""Procedural place-based sound beds. No samples or music. Generate once or to revise the mix."""
from pathlib import Path
import numpy as np
import scipy.signal as sig
from scipy.io import wavfile
from math import pi
RATE=24000
OUT=Path(__file__).resolve().parents[1]/'world'/'sound'
r=np.random.default_rng(120834)
u=r.uniform

def noise(n,lo,hi):
    z=sig.sosfilt(sig.butter(3,[lo,hi],fs=RATE,btype='band',output='sos'),r.normal(size=n))
    return z/(np.std(z)+1.e-12)

def save(key,a,level=.72,seam=True):
    if seam:
        # Use the final second as pre-roll for a smooth loop join. Frequencies needn't match the period.
        n=RATE;t=np.linspace(0,1,n)[:,None] if a.ndim==2 else np.linspace(0,1,n)
        a[:n]=a[:n]*np.sin(t*pi/2)+a[-n:]*np.cos(t*pi/2);a=a[:-n]
    a=a-np.mean(a,axis=0);a=a*level/np.max(abs(a));wavfile.write(str(OUT/(key+'.wav')),RATE,np.int16(a*32767))
    print(key,len(a)/RATE,'s rms',round(np.sqrt(np.mean(a*a)),4),'peak',round(np.abs(a).max(),3))

def wind():
    t=np.arange(48*RATE)/RATE;n=len(t);swirl=.53+.22*np.sin(.337*t-.4)+.1*np.sin(.96*t+2.2)+.18*np.sin(.172*t+.64)
    air=noise(n,57,209)*.45+noise(n,197,544)*.121
    channels=[]
    for k in range(2):
        p=air+noise(n,82,364)*.32+noise(n,517,1900)*.113*swirl+noise(n,1800,5401)*.052
        p=p*(.21+swirl)+noise(n,336,405)*.039*(.25+swirl)**2
        channels.append(p)
    save('gale_low',np.stack(channels,1),.6)

def location(key,duration,atoms):
    t=np.arange(int(duration*RATE))/RATE;n=len(t);p=np.zeros(n)
    for start,kind,level in atoms:
        i=int(start*RATE);s=t[:min(n-i,5*RATE)];v=np.zeros_like(s)
        if kind=='chain':
            for h in range(r.integers(2,6)):
                x=np.maximum(0.,s-h*u(.063,.192));env=(1-np.exp(-x*391.))*np.exp(-x*u(5.2,13.))
                for freq,k in [(493,.39),(737,.22),(1311,.38),(1844,.14),(2986,.12)]:v+=np.sin(x*2*pi*freq*u(.992,1.01))*k*env*u(.15,1.)
                v+=noise(len(v),1001,4200)*env*.123
        elif kind=='sheet':
            for h in range(3):
                x=np.maximum(0.,s-h*u(.37,.64));env=(1.-np.exp(-x*83))*np.exp(-x*3.3)
                for freq,k in [(91,.31),(174.4,.34),(257.2,.16),(419.11,.083)]:v+=k*env*np.sin(x*2*pi*freq+1.91*np.sin(20*x))
                v+=noise(len(v),110,737)*env*.2
        elif kind=='drip':
            f=u(632,1410);v=np.sin(2*pi*(f*s+f*3.93*s**2))*np.exp(-s*34.)*.38+noise(len(v),1100,4200)*.19*np.exp(-s*59.)
            for h in [.048,.116,.236,.387,.521,.771]:v+=np.roll(v,int(RATE*h))*.39*np.exp(-h*2.9)
        elif kind=='toll':
            x=s;env=(1.-np.exp(-x*67))*np.exp(-x*.93)
            for freq,k in [(93,.43),(184,.29),(227.7,.24),(279.5,.14),(370.3,.186),(501,.069)]:v+=env*k*np.sin(2*pi*x*freq)*(.65+.35*np.sin(6.1*x+freq))
        else:
            env=np.sin(np.minimum(s*u(1.41,2.12),pi))**2;v=(noise(len(v),459,2415)*.19+noise(len(v),3018,7121)*.03)*env
        p[i:i+len(s)]+=v*level
    if key=='reedwater':p+=noise(n,188,698)*(.014+.008*np.sin(t*1.29))+noise(n,1275,4501)*(.009+.005*np.sin(t*1.881))
    save(key,p,.68)

def feet():
    for k in ['dirt','brick','deck']:
        for i in range(3):
            s=np.arange(int(RATE*.53))/RATE;n=len(s);a=np.zeros(n)
            for dt,amp in [(0,1.),(.073,.46)]:
                x=np.maximum(0,s-dt);env=(1-np.exp(-x*515))*np.exp(-x*30);a+=env*amp*(noise(n,64,147)*.59+noise(n,137,427)*.226)
                if k=='deck':a+=env*amp*(np.sin(2*pi*x*142)+np.sin(2*pi*x*311)*.33)
                if k=='brick':a+=env*amp*noise(n,390,1584)*.216
            for j in range(15 if k=='dirt' else 6):
                x=np.maximum(0,s-u(0,.148));a+=(1-np.exp(-x*627))*np.exp(-x*u(24.,123.))*noise(n,724,4511)*u(.048,.212)
            save(k+str(i),a,.64,False)

if __name__=='__main__':
    OUT.mkdir(exist_ok=True);wind()
    location('chapel_leaks',37,[(u(.3,34),'drip',u(.21,.6)) for i in range(17)])
    location('loose_tin',43,[(3.71,'sheet',.64),(7.8,'chain',.27),(18.16,'sheet',1.),(21.28,'sheet',.46),(36.41,'chain',.28)])
    location('reedwater',32,[(u(.1,29),'wash',u(.071,.41)) for i in range(41)])
    location('tether',29,[(1.44,'chain',.77),(5.66,'chain',.34),(12.17,'sheet',.57),(19.33,'chain',.74),(19.81,'chain',.36),(24.56,'chain',.66)])
    location('toll',67,[(16.72,'toll',.89),(47.54,'toll',.52),(51.28,'toll',.18)])
    feet()
