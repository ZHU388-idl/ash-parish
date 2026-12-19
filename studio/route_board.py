from __future__ import annotations
import argparse, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parents[1]
CHECKS=ROOT/'checks'
LABELS={
    'southern_verge':'南侧路肩',
    'truck_track':'旧车辙',
    'truck_shoulder':'卡车旁',
    'former_thorns':'旧灌丛位置',
    'weathered_stump':'风化树桩',
    'log_approach':'倒木近景',
    'edge_of_furrow':'沟沿侧视',
    'grass_hollow':'枯草洼地',
    'village_sightline':'回望村口',
    'gate_approach':'旧果园入口',
    'stone_gap':'石埂豁口',
    'upper_bank':'坡面背侧',
    'outer_slope':'坡上全景',
    'orchard_return':'下坡折返',
    'through_gap':'穿回石埂',
    'north_of_gate':'门柱北侧',
    'west_of_log':'倒木西端',
    'behind_trunk':'倒木背面',
    'lorry_return':'卡车方向',
    'lorry_rear':'车尾',
    'old_lane':'旧村道',
    'truck_junction':'卡车路口','postal_alley':'邮局侧巷','postal_canopy':'邮局雨棚','postal_sill':'邮局门槛',
    'sorting_room':'分拣室','letters_corridor':'信件走廊','post_rear_door':'邮局后门','post_rear_garden':'荒废后院',
    'alley_return':'后巷回望','burned_lane':'焚毁的侧墙','facing_flats':'隔街望向公寓','flats_corner':'公寓街角',
    'flats_approach':'公寓前场','courtyard_entrance':'入院小径','flats_sill':'公寓门槛','lost_bedroom':'坠落的楼板',
    'heating_riser':'旧暖管','flats_rear_door':'公寓后门','flats_north_yard':'公寓北院','old_garden':'旧花园',
    'parish_return':'教堂方向','gate_crossroad':'石门交叉口','gate_verge':'检查哨路缘', 
    'southern_approach':'南侧旧路 · 起步','road_to_checkpoint':'旧路 · 检查点','checkpoint_gate':'检查站门洞',
    'chapel_approach':'教堂南侧前庭','south_nave_door':'中殿南门','nave_interior':'教堂中殿',
    'apse_approach':'后殿入口','apse_threshold':'后殿门槛','inside_apse':'后殿内部',
    'return_through_arch':'拱门折返','nave_return':'中殿回望','chapel_exit':'礼拜堂出口',
    'south_east_loop':'东南回环','south_churchyard_edge':'南侧墓园边界','east_nave_outer_corner':'中殿东外墙',
    'east_road_north_bend':'东路北弯','east_road_south_bend':'东路南弯','east_road':'东侧旧路',
    'east_village_fork':'东村岔路','eastern_market_lane':'东侧集市路','granary_road_junction':'粮仓道路交汇',
    'north_block_lane':'北侧街巷','village_north_south_road':'村庄南北路','granary_approach':'粮仓前场',
    'granary_west_ramp_toe':'西坡道坡脚','granary_west_threshold':'粮仓西门槛',
    'granary_through_aisle':'粮仓穿行通道','granary_east_threshold':'粮仓东门槛','granary_east_ramp_toe':'东坡道坡脚',
    'river_approach':'河岸接近段','station_causeway':'旧站堤道','low_water_shore':'低水位河滩',
    'bridge_ramp_footing':'桥坡基脚','bridge_ramp_middle':'桥坡中段','bridge_ramp_upper_landing':'桥坡上平台',
    'bridge_deck_center':'铁路桥面','mid_bridge_overlook':'桥上回望','fracture':'断桥缺口',
    'look_back_to_parish':'回望灰潮镇','west_landing':'西岸桥台','down_the_ramp':'下行桥坡','back_on_land':'返回陆地'
}

LABELS.update({'service_bay': '检修口', 'upper_catwalk': '上层栈道', 'down_to_the_main': '下行管线', 'pipe_brackets': '管道支架', 'east_valve': '东侧阀门', 'west_valve': '西侧阀门', 'crane_foot': '吊臂下方', 'north_crossing': '水面穿行', 'embankment_ramp': '北岸斜坡', 'north_landing': '北岸桥台', 'pump_approach': '泵房入口', 'pump_threshold': '泵房门槛', 'intake': '进水机组', 'coupling': '传动轴', 'under_crane': '行车下方', 'switchgear': '配电柜', 'hall_return': '机厅回望', 'west_aisle': '西侧通道', 'side_portal': '侧门', 'west_yard': '西院', 'alder_bank': '赤杨岸', 'mooring': '系船台回望', 'quay_return': '沿岸返回', 'spalled_brick': '东角坍塌', 'river_path': '回到水边', 'head_of_ramp': '返回坡顶', 'return_pipe': '沿管道折返', 'chamber_turn': '阀台转角', 'valve_return': '返回东阀', 'south_crossing': '南行栈道', 'climb_to_rails': '登上铁路桥', 'back_through_bay': '回到主跨'})
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--route',choices=['main','granary','block','orchard','crossing'],required=True)
    ap.add_argument('--tag',default='v07')
    ap.add_argument('--log')
    ap.add_argument('--output',default=None)
    args=ap.parse_args()
    ver=args.tag.lstrip('vV')
    log=CHECKS/(args.log or {'main':'walk-main','granary':'granary-cross','block':'walk-block','orchard':'walk-orchard','crossing':'walk-crossing'}[args.route]+'-'+ver+'.log')
    text=log.read_text(encoding='utf-8',errors='replace')
    passes={int(i):(name.strip(),ok=='true') for i,name,ok in re.findall(r'PASS \| (\d+)\s+([^|]+?)\s+\|.*?\| standing=(true|false)',text,re.I)}
    shots={int(i):Path(path.strip().replace('\\','/')).name for i,path in re.findall(r'SCREENSHOT \| (\d+)\s+[^|]+\|\s*\d+\s*\|\s*([^\r\n]+)',text)}
    route=[(i,*passes[i],shots.get(i,'')) for i in sorted(passes) if i in shots]
    if len(route)!=len(passes) or any(not (CHECKS/item[3]).is_file() for item in route): raise SystemExit("Incomplete route images")
    if not route: raise SystemExit(f'No completed route captures parsed from {log}')
    font_path='C:/Windows/Fonts/msyh.ttc'
    try:
        F=lambda size: ImageFont.truetype(font_path,size)
    except OSError:
        F=lambda size: ImageFont.truetype('C:/Windows/Fonts/arial.ttf',size)
    cols=4; tw,th=400,225; label_h=50; gap=16
    margin=36; top=178; bottom=74
    rows=(len(route)+cols-1)//cols
    W=margin*2+cols*tw+(cols-1)*gap
    H=top+rows*(th+label_h)+(rows-1)*gap+bottom
    canvas=Image.new('RGB',(W,H),(17,25,28)); draw=ImageDraw.Draw(canvas)
    draw.rectangle((0,0,W,10),fill=(185,139,75))
    draw.text((margin,27),'灰潮镇  /  ASH PARISH',font=F(34),fill=(236,226,204))
    subtitle=('主线实走  ·  南侧旧路 → 教堂中殿与后殿 → 河岸 → 断桥 → 回返' if args.route=='main' else '粮仓支线实走  ·  村庄旧路 → 西侧坡道 → 仓内通道 → 东侧坡道')
    if args.route=='block':subtitle='街区穿行  ·  旧邮局 → 分拣室 → 后院 → 河堤公寓 → 旧石门 → 圣堂'
    if args.route=='orchard':subtitle='荒果园往返  ·  被弃卡车 → 风化树桩 → 石埂豁口 → 坡顶回望 → 倒木背面 → 旧村道'
    if args.route=='crossing':subtitle='跨河往返  ·  圣堂 → 铁路断口 → 河心阀台 → 泵房机厅 → 系船台回望 → 南岸'
    draw.text((margin,83),subtitle,font=F(21),fill=(186,195,190))
    n=len(route); passed=sum(1 for _,_,ok,_ in route if ok)
    status=f'{args.tag.upper()}   ·   {passed}/{n} CHECKPOINTS   ·   WALK TEST PASS' if 'Walk test PASS:' in text else f'{args.tag.upper()}   ·   {passed}/{n} CHECKPOINTS   ·   INCOMPLETE'
    draw.text((margin,125),status,font=F(17),fill=(226,177,100) if passed==n else (230,120,90))
    for j,(idx,name,ok,filename) in enumerate(route):
        p=CHECKS/filename
        if not p.exists(): continue
        im=Image.open(p).convert('RGB')
        im=ImageOps.fit(im,(tw,th),method=Image.Resampling.LANCZOS,centering=(.5,.48))
        x=margin+(j%cols)*(tw+gap); y=top+(j//cols)*(th+label_h+gap)
        canvas.paste(im,(x,y))
        draw.rectangle((x,y+th,x+tw,y+th+label_h),fill=(30,40,42))
        draw.rectangle((x,y+th,x+5,y+th+label_h),fill=(211,157,83) if ok else (209,83,62))
        slug=re.sub(r'[^A-Za-z0-9]+','_',name.strip()).strip('_').lower()
        label=LABELS.get(slug,name.strip())
        draw.text((x+14,y+th+5),f'{idx:02d}  {label}',font=F(18),fill=(244,239,225))
        draw.text((x+14,y+th+29),('PASS  ·  已站稳' if ok else 'FAIL'),font=F(13),fill=(162,197,169) if ok else (242,130,110))
        draw.rectangle((x,y,x+tw-1,y+th+label_h-1),outline=(81,94,91),width=1)
    footer='真实运行截图按路线顺序排列；路点通过只证明该路线的站立/移动检查，不代表全地图均已开放步行。'
    draw.text((margin,H-48),footer,font=F(14),fill=(142,156,153))
    out=Path(args.output) if args.output else CHECKS/f'route-{args.route}-{args.tag}.jpg'
    if not out.is_absolute(): out=ROOT/out
    out.parent.mkdir(parents=True,exist_ok=True)
    canvas.save(out,quality=93,subsampling=0)
    print(f'Created {out} ({W}x{H}), {passed}/{n} checkpoints')

if __name__=='__main__': main()


