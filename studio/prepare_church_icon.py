"""Prepare a restrained, weathered chapel panel from the public-domain Sinai icon source."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
src=ROOT/'world'/'media'/'icon_sinai_source_960.jpg'
out=ROOT/'world'/'media'/'icon_chapel_weathered.jpg'
im=Image.open(src).convert('RGB')
# Preserve the photographed craquelure; only age the color and exposure to sit in the cold interior.
im=ImageEnhance.Color(im).enhance(.76)
im=ImageEnhance.Contrast(im).enhance(.92)
a=np.asarray(im,dtype=np.float32)/255.0
h,w=a.shape[:2]
rng=np.random.default_rng(2468)
# Broad smoke and damp staining, plus the original icon's naturally damaged paint surface.
coarse=rng.normal(0,1,(max(8,h//100),max(8,w//100))).astype(np.float32)
cloud=Image.fromarray(np.uint8(np.clip((coarse-coarse.min())/(coarse.max()-coarse.min()+1e-6)*255,0,255))).resize((w,h),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(22))
c=(np.asarray(cloud,dtype=np.float32)/255.0-.5)
y,x=np.mgrid[0:h,0:w]
edged=np.clip(np.minimum.reduce([x/w,(w-1-x)/w,y/h,(h-1-y)/h])*7,0,1)
stain=0.93+0.12*c-0.12*(1-edged)
a*=stain[...,None]
# Muted warm soot tint in the shadows; retain enough gold to read as a treasured relic.
base=a.mean(axis=2,keepdims=True)
a=np.concatenate([base+(a[:,:,0:1]-base)*.86, base+(a[:,:,1:2]-base)*.77, base+(a[:,:,2:3]-base)*.66],axis=2)
a*=np.array([.92,.88,.82],dtype=np.float32)
# Very light, irregular cracks and abrasion so it does not look like a clean UI image.
out_im=Image.fromarray(np.uint8(np.clip(a*255,0,255)))
d=ImageDraw.Draw(out_im,'RGB')
for _ in range(34):
    xx=int(rng.integers(0,w)); yy=int(rng.integers(0,h))
    if rng.random()<.55: xx=int(rng.choice([rng.integers(0,w//8),rng.integers(7*w//8,w)]))
    length=int(rng.integers(8,42)); dx=int(rng.integers(-8,9)); dy=int(rng.integers(1,max(2,length)))
    tone=int(rng.integers(54,104)); color=(tone,int(tone*.93),int(tone*.82))
    d.line((xx,yy,xx+dx,yy+dy),fill=color,width=int(rng.choice([1,1,2])))
out_im.save(out,quality=94,subsampling=0,optimize=True)
print(f'{out} {out.stat().st_size} bytes')
