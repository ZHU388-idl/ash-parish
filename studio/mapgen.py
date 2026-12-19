"""Produce a readable, north-up survey map from the same continuous world data."""
from pathlib import Path
import sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'studio'))
import land

def font(size,bold=False):
    candidates=['C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/arial.ttf']
    for p in candidates:
        try:return ImageFont.truetype(p,size)
        except OSError:pass
    return ImageFont.load_default()

def main():
    if "H" not in vars(land): land.init()
    n=1024; extent=land.extent; x0=land.X0; y0=land.Y0
    # Sample the continuous metre field; contours and shoreline are therefore not a screen-space backdrop.
    yy,xx=np.mgrid[0:n,0:n]
    wx=x0+xx/(n-1)*extent
    wy=land.Y0+(n-1-yy)/(n-1)*extent
    xi=np.clip(((wx-x0)/land.ds).astype(int),0,land.S-1)
    yi=np.clip(((wy-y0)/land.ds).astype(int),0,land.S-1)
    h=land.H[yi,xi]; fm=land.fieldmap[yi,xi]
    water=(wy>55.0)&(h < -1.54)
    shade=np.clip(.88+(h+1.0)*.045, .65, 1.06)
    noise=land.fieldmap[yi,xi,1]*.06
    dry=np.zeros((n,n,3),dtype=np.float32)
    dry[:]=np.array([106,103,88],dtype='f')
    field=np.array([94,100,82],dtype='f'); soil=np.array([107,91,71],dtype='f')
    fweight=np.clip(fm[:,:,3]*.6,0,.55)[:,:,None]
    dweight=np.clip(fm[:,:,1]*.34,0,.43)[:,:,None]
    dry=dry*(1-fweight-dweight)+field*fweight+soil*dweight
    dry*=shade[:,:,None]
    dry*=1.0-noise[:,:,None]
    water_color=np.zeros_like(dry); water_color[:]=[40,61,67]
    # Gentle water-current striations; this is a cartographic cue, not a rendered river surface.
    ripples=(np.sin(wx*.55+wy*.08)+np.sin(wx*.23-wy*.31))*.035
    water_color*=1+ripples[:,:,None]
    dry[water]=water_color[water]
    img=Image.fromarray(np.uint8(np.clip(dry,0,255)),'RGB').convert('RGBA')
    d=ImageDraw.Draw(img,'RGBA')
    def point(x,y):return (round((x-x0)/extent*(n-1)),round((land.Y0+extent-y)/extent*(n-1)))
    # Elevation contours are subtle enough not to compete with the route.
    for level in [-2,-1,0,1,2,3,4,5,7,10,14,19,25]:
        mask=Image.fromarray(np.uint8(np.abs(h-level)<.035)*255).filter(ImageFilter.GaussianBlur(.55))
        overlay=Image.new('RGBA',(n,n),(181,172,145,0)); overlay.putalpha(mask.point(lambda v:int(v*.16)))
        img=Image.alpha_composite(img,overlay); d=ImageDraw.Draw(img,'RGBA')
    # Water edge and surveyed paths.
    shore=[]
    for ixp in range(0,n,5):
        ys=np.where(water[:,ixp])[0]
        if len(ys): shore.append((ixp,int(ys[0])))
    if len(shore)>2: d.line(shore,fill=(155,165,157,145),width=2)
    for width,fill in [(11,(28,33,31,150)),(7,(119,94,68,235)),(2,(173,139,98,130))]:
        for road_w,points in land.roads:
            xy=[point(x,y) for x,y in points]
            d.line(xy,fill=fill,width=max(2,round(road_w/extent*n*2.5*width/7)),joint='curve')
    # Surveyed landmark pins.
    def pin(x,y,color,label,sub=None,offset=(13,-10)):
        px,py=point(x,y);r=7
        d.ellipse((px-r,py-r,px+r,py+r),fill=color,outline=(227,219,197,230),width=2)
        d.line((px,py+5,px,py+13),fill=(228,217,191,220),width=2)
        d.text((px+offset[0],py+offset[1]),label,font=font(20,True),fill=(229,221,202,245),stroke_width=3,stroke_fill=(24,31,32,220))
        if sub:d.text((px+offset[0],py+offset[1]+23),sub,font=font(13),fill=(196,195,178,230),stroke_width=2,stroke_fill=(24,31,32,220))
    # Settled house clusters are drawn as small roof footprints with irregular spacing.
    homes=[(-27,-7,7,5),(-17,-10,6,5),(16,-11,7,6),(26,-4,6,6),(-33,12,6,5),(-25,18,6,6),(19,13,7,5),(29,18,7,5),(-29,41,6,5),(20,37,7,6),(31,36,7,5),(43,43,6,5),(35,53,6,6),(-37,52,7,5),(33,3,11,8),(20,59,6,5)]
    for x,y,w,h0 in homes:
        px,py=point(x,y);rw=max(5,round(w/extent*n));rh=max(4,round(h0/extent*n))
        d.polygon([(px-rw//2,py-rh//2),(px+rw//2,py-rh//2),(px+rw//2+2,py+rh//2),(px-rw//2,py+rh//2)],fill=(112,78,57,235),outline=(211,181,134,195))
    # Church ground, west belfry, east-facing nave and rounded apse follow their measured footprint.
    church_xy=point(-6.5,40.5);px,py=church_xy
    def rect_world(ax,ay,bx,by,fill,outline=None,width=1):
        p0=point(ax,ay);p1=point(bx,by)
        d.rectangle((min(p0[0],p1[0]),min(p0[1],p1[1]),max(p0[0],p1[0]),max(p0[1],p1[1])),fill=fill,outline=outline,width=width)
    rect_world(-26,23,-14,57,None,(221,198,150,170),2)
    ap0=point(1.2,43.85);ap1=point(4.85,37.15)
    d.ellipse((min(ap0[0],ap1[0]),min(ap0[1],ap1[1]),max(ap0[0],ap1[0]),max(ap0[1],ap1[1])),fill=(118,86,66,248),outline=(235,215,176,230),width=2)
    rect_world(-14.2,35.4,1.2,45.6,(104,80,63,250),(235,215,176,230),2)
    rect_world(-19.28,37.6,-13.62,43.4,(109,78,58,255),(226,207,171,230),2)
    for x,y,w,h0 in [(-11.57,-.72,8.8,8.61),(11.64,6.27,7.83,9.01),(-5.42,52.7,7.15,5.15)]:
        rect_world(x-w/2,y-h0/2,x+w/2,y+h0/2,(102,71,56,255),(201,186,146,230))
    routes=json.loads((ROOT/'world/routes.json').read_text('utf8'))
    def path(key):return [(0,-29)]+[(x,y) for name,x,y,z in routes[key]]
    for key,color in [('orchard',(199,148,129,255)),('block',(172,202,182,255)),('granary',(144,177,199,255))]:
        d.line([point(x,y) for x,y in path(key)],fill=(33,38,37,238),width=8,joint='curve')
        d.line([point(x,y) for x,y in path(key)],fill=color,width=4,joint='curve')
    rect_world(29,110,43,121,(108,75,55,255),(228,189,143,235),2)
    rect_world(37.25,87.4,44.74,90.4,(120,117,103,255),(214,205,182,235),1)
    cross=[point(x,y) for x,y in path('crossing')[27:59]]
    d.line(cross,fill=(28,33,31,255),width=10,joint='curve')
    d.line(cross,fill=(124,214,205,255),width=5,joint='curve')
    pin(29,116,(119,196,184,255),'二号泵房','NORTH PUMP HOUSE',(-137,-22))
    pin(41,88.7,(119,196,184,255),'河心阀台',offset=(22,-14))
    pin(23,106.5,(119,196,184,255),'系船台',offset=(-88,2))
    route=path('main')
    route_xy=[point(x,y) for x,y in route]
    d.line(route_xy,fill=(27,29,28,230),width=10,joint='curve')
    d.line(route_xy,fill=(218,157,76,245),width=5,joint='curve')
    for rx,ry in [(0,-29),(-7.4,21),(-10.9,40.5),(8,52),(39,71.4),(46.2,71.4)]:
        qx,qy=point(rx,ry);d.ellipse((qx-5,qy-5,qx+5,qy+5),fill=(231,184,111,255),outline=(31,34,32,255),width=2)
    pin(-6.5,40.5,(166,133,87,255),'灰潮圣堂','RUINED PARISH CHURCH',offset=(18,-46))
    pin(-19,39,(145,133,103,255),'旧墓园',offset=(-76,-28))
    pin(-7.4,21.9,(162,128,87,255),'旧石门',offset=(14,5))
    pin(13,67,(88,138,151,255),'南岸栈桥',offset=(-86,8))
    pin(31,71,(118,133,137,255),'断裂铁路桥',offset=(-96,-42))
    pin(-11.57,-.72,(128,151,126,255),'旧邮局',offset=(-72,-29))
    pin(11.64,6.27,(128,151,126,255),'河堤公寓',offset=(16,-44))
    pin(-24.5,-34.24,(199,148,129,255),'荒果园',offset=(-90,-34))
    pin(-11.96,-17.17,(176,133,104,255),'被弃卡车',offset=(-101,-28))
    pin(33,3,(144,105,73,255),'粮仓',offset=(13,-26))
    # Start marker and an explorer route; primary approach is drawn brighter than side loops.
    sx,sy=point(0,-29);d.ellipse((sx-11,sy-11,sx+11,sy+11),fill=(207,151,77,255),outline=(245,228,190,255),width=3)
    d.polygon([(sx,sy-19),(sx-7,sy-7),(sx+7,sy-7)],fill=(207,151,77,255))
    d.text((sx+16,sy-15),'起点 / START',font=font(16,True),fill=(239,212,165,255),stroke_width=3,stroke_fill=(25,31,32,230))
    # Compass and scale.
    cx0,cy0=947,87
    d.line((cx0,cy0+35,cx0,cy0-34),fill=(226,220,199,235),width=3)
    d.polygon([(cx0,cy0-49),(cx0-8,cy0-29),(cx0+8,cy0-29)],fill=(218,190,142,245))
    d.text((cx0-9,cy0-74),'N',font=font(19,True),fill=(235,225,205,245))
    sx0,sy0=800,966;d.line((sx0,sy0,sx0+106,sy0),fill=(235,225,205,235),width=4)
    d.line((sx0,sy0-7,sx0,sy0+7),fill=(235,225,205,235),width=3);d.line((sx0+106,sy0-7,sx0+106,sy0+7),fill=(235,225,205,235),width=3)
    d.text((sx0+23,sy0-26),'20 m',font=font(15,True),fill=(235,225,205,235))
    # Editorial border, title and small legend.
    d.rectangle((14,14,n-15,n-15),outline=(216,205,174,100),width=2)
    d.text((33,28),'ASH PARISH',font=font(32,True),fill=(239,225,196,255),stroke_width=3,stroke_fill=(20,27,29,230))
    d.text((35,68),'灰潮镇 · 后坍塌时代低水位区勘测图  ·  EASTERN FLOODPLAIN',font=font(15),fill=(217,211,192,230),stroke_width=2,stroke_fill=(22,28,29,220))
    d.rounded_rectangle((28,884,478,997),radius=8,fill=(23,30,31,195),outline=(210,199,171,100),width=1)
    d.ellipse((47,900,60,913),fill=(207,151,77,255));d.text((70,897),'探索起点',font=font(15),fill=(222,217,198,240))
    d.line((190,907,216,907),fill=(173,139,98,245),width=5);d.text((226,897),'旧道路',font=font(15),fill=(222,217,198,240))
    d.rectangle((47,930,61,944),fill=(112,78,57,235));d.text((70,926),'废弃建筑',font=font(15),fill=(222,217,198,240))
    d.rectangle((190,929,215,944),fill=(40,61,67,255));d.text((226,926),'淹没区',font=font(15),fill=(222,217,198,240))
    d.line((47,968,74,968),fill=(218,157,76,245),width=5);d.text((84,958),'实走主线 · 30 个落地检查点',font=font(15),fill=(239,212,165,250))
    d.line((296,912,321,912),fill=(172,202,182,255),width=4);d.text((330,901),'邮局与公寓',font=font(15),fill=(222,217,198,240))
    d.line((296,938,321,938),fill=(144,177,199,255),width=4);d.text((330,927),'粮仓穿行',font=font(15),fill=(222,217,198,240))
    d.line((296,967,321,967),fill=(199,148,129,255),width=4);d.text((330,956),'荒果园往返',font=font(15),fill=(222,217,198,240))
    d.rounded_rectangle((28,841,288,881),radius=7,fill=(23,30,31,210))
    d.line((47,861,74,861),fill=(124,214,205,255),width=5)
    d.text((84,850),'检修道 · 北岸泵房往返',font=font(15),fill=(188,229,218,250))
    # Save the interactive world map and a design-review-sized copy.
    world_path=ROOT/'world'/'media'/'map.png';world_path.parent.mkdir(parents=True,exist_ok=True)
    img.convert('RGB').save(world_path,optimize=True)
    img.convert('RGB').resize((768,768),Image.Resampling.LANCZOS).save(ROOT/'checks'/'plan.png',quality=95)
    print('map preview saved',world_path)

if __name__=='__main__': main()

