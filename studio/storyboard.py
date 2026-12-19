from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
track=json.loads((ROOT/'world/film/track.json').read_text('utf8'))
F=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
def board():
 for index in range(0,len(track),4):
  board=Image.new('RGB',(400*5,252*4),'#121513');d=ImageDraw.Draw(board)
  for j,shot in enumerate(track[index:index+4]):
   for i in range(5):
    name=shot['id'];p=ROOT/f'cache/film-board/{name}_{i:02d}.jpg';x,y=i*400,j*252
    if p.exists():
     with Image.open(p) as im:board.paste(im.resize((398,224),Image.Resampling.LANCZOS),(x,y))
    if not i:d.text((x+6,y+225),f"{index+j+1:02d}  {name}   {shot['name']}   {shot['frames']/24:.2f}s",'#e9dbbb',font=F)
  board.save(ROOT/f'cache/film-board-{index//4}.jpg',quality=93)
 print(sum(s['frames'] for s in track),sum(s['frames'] for s in track)/24)
if __name__=='__main__':board()
