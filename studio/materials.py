from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fetch import textures,meta,cache,media,ROOT
from concurrent.futures import ThreadPoolExecutor
rng=np.random.default_rng(773)
def rgb(s):return np.array(s,dtype='f')
def noise(size,rate):
 step=(rate,rate) if isinstance(rate,int) else rate
 return zoom(rng.normal(size=step).astype('f'),(size/step[0],size/step[1]),order=3,mode='grid-wrap')
def noise_map(n):
 layers=[sum(noise(n,(rate,max(4,int(rate*ratio))))*f for rate,f in [(6,.32),(14,.22),(35,.19),(75,.12),(161,.09),(340,.07),(720,.05)]) for ratio in [1,1,6]]
 layers[1]=noise(n,170)*.26+noise(n,420)*.15+noise(n,811)*.14+noise(n,57)*.22
 Image.fromarray(np.uint8(np.clip(np.stack(layers,axis=-1)*69+128,0,255))).save(media/'weather.jpg',quality=97,subsampling=0)
def prep(k):
 if meta[textures[k]]['type']==0: return
 im=Image.open(cache/(k+'_base.jpg')).convert('RGB'); n=im.size[0]; n=min(n,2048)
 if im.size!=(n,n): im=im.resize((n,n),Image.Resampling.LANCZOS)
 a=np.float32(im)/255; m=a.mean(axis=(0,1),dtype=np.float64)
 arm=np.float32(Image.open(cache/(k+'_arm.jpg')).convert('RGB').resize((n,n)))/255
 l=a.mean(2,keepdims=True)
 a=l+(a-l)*dict(brick=.7,brick2=.6,red=.7,track=.37,plank=.2,tin=.52,blue=.68,grass=.53,earth=.5).get(k,.84)
 a*=(1-(1-arm[:,:,0:1])*.8)
 a*=dict(brick=1.05,brick2=.98,rock=1.48,moss=1.42,tarnish=.76,grass=.76,cement=.86,lime=.97,mud=1.30,asphalt=1.38,dust=.92,earth=1.08,black=1.28,track=1.25,blue=.81).get(k,1)
 a=(a-a.mean((0,1)))*dict(grit=1.6,grass=1.2,track=1.4,dust=1.3,brick=1.16,stone=1.26).get(k,1.08)+a.mean((0,1))
 Image.fromarray(np.uint8(np.clip(a*255,0,255))).save(media/(k+'.jpg'),quality=92,subsampling=0)
 normal=np.array(Image.open(cache/(k+'_normal.jpg')).convert('RGB').resize((n,n)))
 Image.fromarray(normal).save(media/(k+'_n.jpg'),quality=95,subsampling=0)
 for channel,suffix in [(0,'_ao.jpg'),(1,'_rough.jpg'),(2,'_metal.jpg')]:
  Image.fromarray(np.uint8(np.clip(arm[:,:,channel]*255,0,255))).save(media/(k+suffix),quality=92,subsampling=0)
def hdr(k):
 import io
 f=io.BytesIO((cache/(k+'.hdr')).read_bytes());
 while not (s:=f.readline()).startswith(b'-Y '):
  if not s:raise RuntimeError('invalid hdr')
 h,w=map(int,s.split()[1::2]);print(k,w,h,flush=True)
 a=np.empty((h,w,4),'u1');b=f.read();i=0
 for y in range(h):
  assert b[i]==2 and b[i+1]==2;i+=4
  for ch in range(4):
   x=0; row=bytearray()
   while x<w:
    n=b[i];i+=1
    if n>128:n-=128;row.extend(b[i:i+1]*n);i+=1
    else:row.extend(b[i:i+n]);i+=n
    x+=n
   a[y,:,ch]=np.frombuffer(row,'u1')
 lin=np.float32(a[:,:,:3])*np.exp2(a[:,:,3:].astype('f')-136)
 print('range',np.percentile(lin[:h//2],[5,30,50,80,98,99.95]),np.unravel_index(lin.argmax(),lin.shape),flush=True)
 lin/=np.median(lin[:h//2]);lin=lin*.44+.56*lin.mean(axis=-1,keepdims=True)
 lin*=np.array([.92,.98,1.04]);lin=lin**1.25
 # Filmic compression, with detail left in the cloud edges for the sky shader.
 img=Image.fromarray(np.uint8(np.clip((lin/(lin+2.55))**.45*255,0,255)))
 img.save(media/(k+'.jpg'),quality=96,subsampling=0);img.resize((1100,550)).crop((0,0,1100,290)).save(ROOT/'checks'/(k+'.jpg'))
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(prep,textures))
 noise_map(1024)
 for k in ['dawn','gale','sky']:hdr(k)
