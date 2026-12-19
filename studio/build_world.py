"""Deterministic, offline Ash Parish scene build. Pass --fast to skip Embree AO baking."""
from pathlib import Path
import sys,json
from kit import *
import land, settlement, mapgen, lettering
lettering.signs()
land.init()
land.model()
settlement.model()
from waterworks import northbank
northbank(settlement.streets)
from scanbed import seat_logs,fit_stones
settlement.streets.placements.extend([
 {'asset':'dead_tree_trunk_02','position':[5.0,-24.6,land.ground(5.0,-24.6)+.28],'rotation_degrees':[0,-22,0],'scale':.82,'collider_size':[3.6,.62,.82],'collider_center_y':.16},
 {'asset':'dead_tree_trunk_02','position':[-31.0,47.0,land.ground(-31.0,47.0)+.24],'rotation_degrees':[0,31,0],'scale':.72,'collider_size':[3.2,.55,.70],'collider_center_y':.15},
])
# The original shoreline scans are a catalogue, not a natural six-rock formation.
for x,y,num,angle,size in [(10.2,61.2,3,18,.55),(9.51,61.24,6,166,.26),(40.6,67.89,2,-26,.63),(41.23,67.78,5,-49,.36)]:
    settlement.streets.placements.append(dict(asset='rock_moss_set_01',piece='rock_moss_set_01_rock%02d'%num,position=[x,y,land.ground(x,y)-.12*size],rotation_degrees=[0,angle,0],scale=size))
seat_logs(settlement.streets.placements)
fit_stones(settlement.streets.placements)
fast='--fast' in sys.argv
dump(fast)
survey=OUT/'survey.json.building'
data=json.loads(survey.read_text('utf8'))
data['schema']=3
data['occlusion_baked']=not fast
data['world']='Ash Parish / 灰潮镇'
data['build']='2026.12.19-world-slice-09'
data['coordinate_system']='survey x=east, y=north, z=up; Godot x=east, z=-north, y=up'
data['spawn']=[0.0,-29.0,land.ground(0.0,-29.0)]
# Scanned CC0 set dressing is placed from the same survey coordinates as the procedural world.
data['icon_panel']={'position':[3.80,40.5,land.ground(-6.5,40.5)+4.26],'size':[1.74,3.12]}
data['scanned_props']=settlement.streets.placements
from winterwood import inventory
data['woodland']=dict(inventory)
data['roads']=land.roads+[(1.1,land.north_path)]
survey.write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
os.replace(survey,OUT/'survey.json')
mapgen.main()
