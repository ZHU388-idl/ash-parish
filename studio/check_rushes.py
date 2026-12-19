from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
import numpy as np
R=Path(__file__).resolve().parents[1]
T=json.loads((R/'world/film/track.json').read_text('utf8'));L=R/'cache/film-frames';N=sum(s['frames'] for s in T)*2
F=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
def intensity(i):
    with Image.open(L/f'{i:06d}.jpg') as img:
        assert img.size==(1920,1080)
        img.draft('L',(192,108));return np.asarray(img.convert('L').resize((192,108)),dtype=np.int16)
if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=5) as pool: frames=np.stack(list(pool.map(intensity,range(N))))
    start=0
    for j in range(0,len(T),6):
        board=Image.new('RGB',(1700,6*216),'#101310');d=ImageDraw.Draw(board)
        for row,s in enumerate(T[j:j+6]):
            count=2*s['frames'];seq=frames[start:start+count];delta=np.abs(np.diff(seq,axis=0)).mean((1,2)); lum=seq.mean((1,2));ids=np.linspace(0,count-1,5).astype(int)
            print('%9s'%s['id'], 'luma %5.1f-%5.1f'%(lum.min(),lum.max()),'delta min/med/max %.2f / %.2f / %.2f at %d'%(delta.min(),np.median(delta),delta.max(),start+np.argmax(delta)))
            assert delta.min()>0 and lum.min()>5 and lum.max()<239
            for col,i in enumerate(ids):
                with Image.open(L/f'{start+i:06d}.jpg') as img:
                    img.draft('RGB',(338,190));board.paste(img.resize((338,190),Image.Resampling.LANCZOS),(col*340,row*216))
            d.text((6,row*216+192),f"{start:04d}    {s['id']}   /  {s['frames']/24:.2f} s",font=F,fill='#dfcfa4')
            start+=count
        board.save(R/f'cache/film-full-{j//6}.jpg',quality=93)
    print('ALL',N,'FRAMES READABLE / NO REPEATS')
