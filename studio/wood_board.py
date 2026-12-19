from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
base=Path(__file__).resolve().parents[1];old=base/'cache/restore-v07/checks';new=base/'checks'
rows=[('wood_fork','01   主枝分叉'),('wood_bark','02   树干近景'),('wood_sky','03   逆光轮廓')]
w,h=830,437;frame=Image.new('RGB',(w*2+54,143+h*len(rows)+66),(23,26,25));d=ImageDraw.Draw(frame)
def text(x,y,t,size,ink=(233,225,206),bold=False):d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size),fill=ink)
text(20,16,'灰潮镇   /   枯树与林缘',35,bold=True);text(1265,27,'ASH PARISH      /      FIELD STUDY      08',20,(176,164,137))
text(21,82,'改造前      ·      分段拼接',24,(186,177,159));text(w+35,82,'改造后      ·      连续树干与分叉',24,(217,191,144))
for i,(name,title) in enumerate(rows):
    for j,src in enumerate([old,new]):
        x=20+(w+14)*j;y=133+h*i;p=src/f'route_{name}.png';im=ImageOps.fit(Image.open(p).convert('RGB'),(w,h-12),method=Image.Resampling.LANCZOS);frame.paste(im,(x,y));
        if not j:
            d.rectangle([x,y+h-56,x+196,y+h-12],fill=(25,28,26));text(x+12,y+h-50,title,20)
text(20,143+len(rows)*h,'同一地点、同一朝向与视野   /   Godot 实时场景截图',19,(179,176,161));frame.save(new/'winterwood-before-after.jpg',quality=94,subsampling=0)
