"""Small enamel signs painted over oxidised iron. Only local, already sourced surface scans."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from kit import ROOT

def signs():
    d=ROOT/'world'/'media'
    for name,letters,color in [('pump_enamel','НАСОСНАЯ  № 2',(44,73,72)),('pipe_enamel','←   НАСОСНАЯ',(44,73,72)),('post_enamel','П О Ч Т А',(41,69,77)),('store_enamel','ЗЕРНО  •  04',(83,50,34))]:
        size=(1024,192);im=Image.new('RGB',size,color);p=ImageDraw.Draw(im)
        ink=(210,198,166);p.rounded_rectangle((12,12,1011,179),8,outline=ink,width=4)
        f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',109 if name=='post_enamel' else 96)
        p.text((511,93),letters,fill=ink,font=f,anchor='mm')
        a=np.float32(im);noise=np.float32(Image.open(d/'weather.jpg').crop((0,0,*size)))/255
        iron=np.float32(Image.open(d/'tarnish.jpg').crop((0,0,*size)))
        ys,xs=np.mgrid[0:size[1],0:size[0]];edge=np.minimum(np.minimum(ys,191-ys),np.minimum(xs,1023-xs))
        k=np.clip((noise[:,:,1]*.66+noise[:,:,0]*.34+.36*np.exp(-edge/14.)-.619)*14.,0,1)[:,:,None]
        a=a*(noise[:,:,2:3]*.54+.54)*(1.-k)+iron*k*np.float32([1.1,.73,.58]);a*=np.clip(.72+np.mean(iron,2,keepdims=True)/330,.54,1.19)
        Image.fromarray(np.uint8(np.clip(a,0,255))).save(d/(name+'.jpg'),quality=95,subsampling=0)

