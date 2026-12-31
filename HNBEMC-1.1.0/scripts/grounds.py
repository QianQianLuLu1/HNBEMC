"""Meters-based hardscape masks, planting clearance and repeatable distributions."""
from pathlib import Path
import sys,json,random,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box,shape
from shapely.ops import unary_union
from shapely.prepared import prep
from math import cos,sin,pi
from site_sections import (LIDA_AXIS,LIDA_LANE,ISLAND,COURTS,WEST_COURTS,BANK_WIDTH,
    GUANG_COURT,GUANG_PAVING,OLD_APPROACHES,SERVICE_LAWN,oval_geometry,
    TREE_ISLAND,SOUTH_RADIUS,SOUTH_ROAD_WIDTH)
D=ROOT/'data'
def load(n):return json.loads((D/n).read_text(encoding='utf-8'))
def geom(e):return Polygon(e['points'],e['holes'])
s=load('site.json');bs=load('buildings.json')
camp=geom(s['boundary'])
# Retain the historic masks until random sampling is complete. Otherwise a
# single different call to the PRNG in the SE block moves trees campus-wide.
plan=load('east_plan.json')
baseline=load('plan_readings.json')['原公寓参考']
old_buildings=[b if b['id']!=-10 else dict(b,**baseline)for b in bs]
bld=unary_union([geom(b) for b in old_buildings])
current=unary_union([geom(b) for b in bs])
old_water=unary_union([geom(s[n]) for n in ('lake','south','pool_osm')]).buffer(0)
track=Polygon(s['track']['points'])
water=unary_union([geom(s[n]) for n in ('lake','south','pool')]).buffer(0)
pitches=[shape(f['geometry']) for f in load('campus.geojson')['features'] if f['properties'].get('sport') in ('tennis','basketball','volleyball')]
sport=unary_union([track.buffer(3),*[q.buffer(1.1) for q in pitches]])
def polygons(g):
    if g.geom_type=='Polygon':
        if g.area>.001:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from polygons(p)
layers={}
def layer(name,geom,void=None):
    arr=[]
    shape=geom if name=='roadedge' else geom.simplify(.055,preserve_topology=True)
    # Cut the precise circular segment last. A chord of the simplified arc
    # would otherwise expose thin strips of grade across the lowered basin.
    if void is not None:shape=shape.difference(void)
    for p in polygons(shape):
        arr.append(dict(points=list(p.exterior.coords)[:-1],holes=[list(r.coords)[:-1] for r in p.interiors]))
    layers[name]=arr
def path(coords,w):return LineString(coords).buffer(w*.5,quad_segs=4)
roads=[];walks=[];marks=[]
for w in s['ways']:
    k=w['kind'];i=w['id'];p=w['points']
    if i in [1372606590,1372606589,1318424873]:continue
    if k in ('cycleway','footway','pedestrian'):
        walks.append(path(p,3.3));continue
    width={'primary':12,'tertiary':8,'service':5.2,'unclassified':4.5}.get(k,5.5)
    width={1318424864:9.5,684786267:6,684786268:6,677620775:6.5,1318424872:6.5,1318424833:6.3,677620778:5.7,1462851203:4.2}.get(i,width)
    if i==1462851203:p=[(-22 if -100<y<18 else x,y) for x,y in p]
    roads.append(path(p,width))
    if k in ('primary','tertiary') or w['name']:marks.append([p,width])
roads.extend([path([(-359,63.6),(-369,65)],10),path([(-352,127),(-274,127)],4.8),path([(-271,123),(-167,122)],4.8),path([(-347,211),(-346,108)],4.3),path([(113,100),(113,206),(261,206),(261,100)],4.8),path([(245,206),(231,153),(232,102)],4.8),path([(64,-69),(158,-69)],4.5),path([(106.44,-125.27),(106.44,-109),(82,-109),(81,-68)],5.2),path([(18,62),(22.3,62)],6.4),path([(-347,52),(-342,-156),(-329,-206)],4.8)])
for x,y,w in [(-324,94,6),(-220,92,7),(LIDA_AXIS,98,8),(-51,95,11),(-321,15,6),(-289,94,3)]:
    walks.append(path([(x,y),(x,62 if x<-170 or x==-51 else 74)],w))
walks.extend([path([(-324,85),(-170,85)],2.8),path([(-348,54),(-179,54)],2.5),path([(-321,63),(-321,49)],10),path([(11,26),(45,45),(45,76),(60,96)],3),path([(120,20),(149,11),(189,10),(233,13),(258,20)],3.3),path([(124,-122),(140.53,-118.58),(171.85,-117.03),(194,-95),(245,-90)],3.2),
              path([(141.49,-92.21),(141.36,-68.82)],4.84),
              path([(117.414,-87.51),(166.15,-89.58),(172.84,-93.418),(173.544,-114.31),(171.85,-117.03)],3.03),path([(190,5),(192,-1)],3)])
libpool=geom(load('detail_site.json')['pool'])
walks.extend([box(23,44,68.59,80).difference(libpool),
              path([(38.2,80),(38.2,96)],3.1),path([(38.2,44),(38.2,25.4)],3.1)])
walks.extend([Point(*GUANG_COURT).buffer(GUANG_PAVING[-1]),box(-332.25,14.16,-305.17,33.24),
              box(-324.42,51.32,-313.95,58.95)])
walks.extend([path([(x,-17),(x,-120)],2.2) for x in (-58,-32)])
for y in (-32,-65,-99,-136,-167,-200):walks.append(path([(-340,y),(-272,y)],3.4))
for a,b in [((-259,-184),(-258,-160)),((-184,-176),(-183,-147)),((-269,-178),(-153,-177)),((-344,-66),(-275,-66)),((-155,-53),(-94,-53)),((-104,-120),(-19,-120)),((-26,-8),(-61,-8)),((-62,-116),(-62,51)),((-277,46),(-167,46)),((-204,47),(-204,63)),((-294,91),(-292,123)),((-124,140),(-124,157)),((-106,143),(-9,145)),((-76,145),(-76,176)),((-4,145),(77,145)),((80,101),(80,185)),((6,100),(6,154)),((114,128),(265,128)),((130,110),(139,126)),((170,185),(170,210)),((260,-27),(304,-27)),((311,-6),(312,-121)),((51,-92),(51,-126)),((0,-126),(0,-96)),((-16,-103),(68,-103)),((125,18),(130,-68))]:
    walks.append(path([a,b],3))
for p in pitches:walks.append(p.buffer(1.35))
# Continuous asphalt passes beneath the Lida canopy and around the island.
island=Polygon(ISLAND)
roads.extend([box(*LIDA_LANE),box(LIDA_AXIS-3.51,75.3,LIDA_AXIS+3.51,94.46),
              Polygon([(-168.245,57.11),(-156.98,49.91),(-144,49.46),(-65,52.27),(-59,56.09),
                       (-57.51,61.65),(-57.47,67.5),(-61.9,73.52),(-156.41,74.05),(-168.735,66.42)]).difference(island)])
for b in old_buildings:
    if b['kind'] in ('gym','library'):continue
    f=geom(b);walks.append(f.buffer(1.7,join_style=2).difference(f.buffer(-.15)))
    if b['kind'] in ('dorm','canteen','service'):
        x,y=f.centroid.x,f.bounds[1]
        walks.append(path([(x,y+.15),(x,y-6)],2.6))
roads=unary_union(roads).difference(bld.buffer(.25)).difference(sport.buffer(-.8)).difference(island).buffer(0)
# The unclassified lakeside road has a painted edge and verge in lake.jpg.
# Keep the wider campus sidewalks off the intervening planted strip.
park=LineString(next(w['points'][:11] for w in s['ways'] if w['id']==274653925))
verge=park.buffer(4.311).intersection(box(-388,-169,-346,47.32))
sidewalk=roads.buffer(1.9,quad_segs=4).difference(verge).union(roads.buffer(.187))
walk=unary_union(walks).union(sidewalk).difference(bld.buffer(.01)).buffer(0)
pads=unary_union([box(118,27,322,98),box(-20,-96,60,20),box(53,41,69,82),box(-368,51,-352,78),box(-168,48,-55,77),box(-170,44,-55,75),box(-332.25,14.16,-305.17,33.24),Point(*GUANG_COURT).buffer(GUANG_PAVING[-1])])
lakebank=water.buffer(BANK_WIDTH,quad_segs=6).difference(water)
from site_sections import BADMINTON_PAD
cut=box(*COURTS).union(box(*WEST_COURTS)).union(box(*BADMINTON_PAD))
from bank_data import shore_data
promenade=shore_data(s,water,roads,walk).buffer(.88)
# Prevent shrubs and trees from growing through either promenade.

layer('courtCut',cut)
cut=cut.union(libpool)
# Keep court terraces cut out on all three stages. The two lighter models
# retain flat water. Their land and walk layers do not require the shore TIN.
layer('landStage',camp.difference(cut),libpool)
layer('landFinal',camp.difference(cut).difference(water.buffer(BANK_WIDTH-.01,quad_segs=6)),libpool)
layer('foundation',box(-3910,-3910,3910,3910).difference(cut).difference(water.buffer(BANK_WIDTH-.01,quad_segs=6)),libpool)
# Keep the established seeded planting distribution elsewhere in the campus.
shixin_paving=unary_union([box(115.54,172.37,135.94,180.97),box(118.88,169.9,132.31,184.09),
                          box(119.87,153.52,122.26,189.12),box(119.96,155.35,134.9,156.87)])
approaches=unary_union([box(x-w/2,y-d-.46,x+w/2,y-3.786) for x,y,w,d in OLD_APPROACHES])
aprons=unary_union([box(x-w/2-9.043,y-d,x+w/2+9.043,y-.05) for x,y,w,d in OLD_APPROACHES])
from site_sections import LAB_ACCESS
walk_export=walk.union(Polygon(LAB_ACCESS)).union(shixin_paving).union(aprons).difference(bld.buffer(.01))
# Take the cut under the higher-priority avenue band to avoid an isolated
# strip at the south edge. The lawn itself stops at the brick walk.
walk_export=walk_export.difference(Polygon([(-311.865,71.7),(-277.713,71.7),*SERVICE_LAWN[1:]]))
# The southern forecourt and road follow the stadium arc, not the footprint
# of a rectangular parking area. The island in face 52_b is cut out of both.
cx,cy,rad,leg,_=oval_geometry(s['track']['points'])
sy=cy-leg
from track_stations import approach,parking_lane,parking_start,parking_edge
def south(deg,d=SOUTH_RADIUS):
    d+=approach(deg)
    a=math.radians(deg);return (cx+d*cos(a),sy+d*sin(a))
points=[south(a*.5) for a in range(360,601)]+[(-188.966,-137.179),(-182.813,-141.718)]
arc=path(points,SOUTH_ROAD_WIDTH)
court52=Polygon([(-277.94,-97.78),(-274.281,-97.81),*[
    south(a,SOUTH_RADIUS-SOUTH_ROAD_WIDTH*.5+.143) for a in range(192,234,2)],
    (-257.11,-137.753),(-259.75,-139.702),(-262.86,-139.696),(-276.726,-139.81),(-277.903,-131.758)])
isle=Point(*TREE_ISLAND).buffer(1.773,quad_segs=18)
between=path([(-274.43,-136.753),(-314.91,-136.846),(-340.374,-136.562)],5.37)
corner52=Polygon([south(a*.1,parking_lane(a*.1)-approach(a)+.08) for a in range(2335,2380)]+
                 [south(a*.1,54) for a in range(2379,2334,-1)])
court52=unary_union([court52,between,arc,corner52]).difference(sport.buffer(.2)).difference(bld.buffer(.21))
from site_sections import COURT_TURN,PLAZA_LEFT,PLAZA_RIGHT,PLAZA_SOUTH,PLAZA_NORTH
# Keep the historic random planting mask above. Widen the observed pinch at
# the SW corner of the badminton apron using a separate, constrained return.
turn=path(COURT_TURN,5.20)
walk_export=walk_export.union(turn.buffer(1.20,quad_segs=3))
street_export=roads.union(approaches).union(court52).union(turn).difference(isle)
# The two opposing kerbs on 30_f and 30_l put the narrow mouth west of
# the map centre line. Rejoin the OSM line clear of the photographed apron.
# The baseline road set above is retained to keep the seeded tree plan.
from plaza_stations import NORTH_LINK,apron,BAMBOO_EDGE,WEST_EDGE,EAST_PATCH,WEST_PATCH
gym_apron=Polygon(apron())
gym_beds=unary_union([Polygon(BAMBOO_EDGE+EAST_PATCH),Polygon(WEST_EDGE+WEST_PATCH[::-1])])
gym_mask=box(9.2,28.009,25.232,47.217)
# The lower service street ends at y=27.66. Trim the old spur flush there.
street_export=street_export.difference(box(15.98,27.491,25.232,47.217)).union(path(NORTH_LINK,5.2))
walk_export=walk_export.difference(gym_mask).union(gym_apron).difference(gym_beds)
walk_export=walk_export.union(court52.buffer(1.25)).difference(isle).difference(bld.buffer(.01))
import training_yard
street_export,walk_export=training_yard.regrade(street_export,walk_export,s,bld)
# Two rounded returns are visible on 48_l and 48_r just beyond the hatching.
# Closing the inside corners keeps the measured hatch and centreline in place.
turnbox=box(LIDA_AXIS-5.36,76.7,LIDA_AXIS+5.36,78.676)
broad=street_export.intersection(turnbox.buffer(3.41))
corner=broad.buffer(1.09,quad_segs=10).buffer(-1.09,quad_segs=12)
street_export=street_export.union(corner.intersection(turnbox))
# Restore the curved boundaries after simplification, on all three stages.
import east_ground
street_export,walk_export=east_ground.join(street_export,walk_export,plan,current,water)
from gate_stations import DRIVE,WINGS,BOLLARDS
# Integrate the west gate widening into the road mask before generating
# kerbs. The old raised slab used to cover the street and its manhole.
street_export=street_export.union(Polygon(DRIVE))
walk_export=unary_union([walk_export,Polygon(WINGS),Polygon(DRIVE).buffer(.89),
    *[Point(p).buffer(.53,quad_segs=6)for p in BOLLARDS]])
walk_voids=libpool.union(gym_beds)
layer('walkStage',walk_export.difference(cut),walk_voids)
layer('walkFinal',walk_export.difference(cut).difference(water.buffer(.96)),walk_voids)
street_export=street_export.difference(cut)
from gym_geometry import northwest,paving_north,paving_west
# The original road edge crossed the resurfaced northwest approach and
# continued through the parking stripes. Keep the service way open.
gym_bed=Polygon(northwest())
gym_corner=Polygon(paving_north()).union(Polygon(paving_west()))
layer('asphalt',street_export,gym_bed.buffer(.092))
# The service road and the apron run flush in the paired 30 panoramas.
gym_apron=gym_apron.buffer(.036)
parking52=Polygon([south(a*.1,56.33) for a in range(2320,2750)]+
    [south(a*.1,parking_edge(a*.1)-approach(a*.1)+.236) for a in range(2749,2319,-1)])
apron_access=box(PLAZA_LEFT-.04,PLAZA_SOUTH-.06,PLAZA_RIGHT+.04,PLAZA_NORTH+.06)
apron_access=unary_union([apron_access,box(143.75,-85.44,152.76,-84.32),
     box(114.5,-121.81,170.169,-120.94)])
# Simplify the outside of the kerb only. Its inside has the very same
# vertices as the asphalt even on long straights and large-radius corners.
exact_street=unary_union([geom(p) for p in layers['asphalt']])
outer=exact_street.buffer(.19,quad_segs=3).simplify(.022,preserve_topology=True)
layer('roadedge',outer.difference(exact_street).difference(island.buffer(.2)).difference(approaches.buffer(.305)).difference(isle).difference(gym_apron).difference(parking52).difference(cut),
      gym_corner.union(gym_bed).buffer(.16).union(apron_access))
layer('walk',walk_export,walk_voids);layer('water',water);layer('bank',lakebank);layer('land',camp,libpool)
layer('pitch',sport)
from site_sections import GATE_X,GATE_SOUTH,GATE_NORTH,GATE_END
layer('squares',pads.difference(box(118,27,GATE_END,98)).union(box(GATE_X,GATE_SOUTH,GATE_END,GATE_NORTH)))
# Restore the actual deck footprint as an opening in the top paving.
pond=geom(s['pool'])
layer('pondwalk',pond.buffer(6.43).difference(pond.buffer(3.22)))
water=old_water
# Camera corridors and groomed gardens are separately planted.
reserve=unary_union([box(-350,47,-162,92),box(-349,14,-299,49),box(-162,38,131,96),box(-31,-98,64,35),box(80,16,355,111),box(-380,40,-343,85),box(-272,-134,-172,44),box(-106,-131,-57,47)])
forbid=unary_union([water.buffer(BANK_WIDTH+.1),promenade,bld.buffer(2.4),walk.buffer(.95),sport.buffer(1.4),reserve,pads.buffer(1),box(-457,54,-367,78)])
zones=prep(camp.buffer(-2).difference(forbid))
rand=random.Random(1903);rr=rand.uniform
plant=[];bush=[];seen={}
root_clearance=prep(unary_union([roads.buffer(.88),promenade,water.buffer(BANK_WIDTH+.08)]))
# The planted rows by the lower courts and along the water are added separately.
bank=load('bank.json')
grove_stems=[Point(x,y) for x,y,h in bank['groves']]+[Point(x,y) for x,y,*_ in bank['saplings']]
grove_clearance=prep(unary_union([p.buffer(2.55)for p in grove_stems]))
def insert(x,y,h,k,d):
    if root_clearance.intersects(Point(x,y)) or grove_clearance.intersects(Point(x,y)):return
    i,j=int(x//6),int(y//6)
    for a in range(i-2,i+3):
        for b in range(j-2,j+3):
            for u,v in seen.get((a,b),[]):
                if (u-x)**2+(v-y)**2<d*d:return
    plant.append((round(x,2),round(y,2),round(h,2),k))
    seen.setdefault((i,j),[]).append((x,y))
for x,y in s['trees']:
    if zones.contains(Point(x,y)):insert(x,y,rr(6.5,10),'green',3.8)
for i in range(5400):
    x,y=rr(-380,356),rr(-247,248)
    if zones.contains(Point(x,y)):
        if i<3300:insert(x,y,rr(6.2,14.5),rand.choice(['green']*10+['gold','pine']),6.4)
        else:bush.append((x,y,rr(.6,1.85),rr(.48,1.65),rand.choice(['green']*5+['red','flower'])))
outside=prep(box(-540,-340,494,330).difference(camp.buffer(2).union(forbid)))
for i in range(4400):
    x,y=rr(-533,488),rr(-334,327)
    if outside.contains(Point(x,y)):insert(x,y,rr(7.5,18),rand.choice(['green']*12+['gold','pine']),9)
for x in range(-351,-166,8):
    if min(abs(x-u) for u in [-324,-220,-274,-289,-167])>=4.6 and abs(x+321)>4.35:
        for y in (56.9,70.1,77.0):insert(x+rr(-.6,.6),y+rr(-.4,.4),rr(11.5,16.9),'green',3.6)
for y in (44.6,77.9):
    for x in range(-157,-58,9):
        if y<50 and x>-103:continue
        if y<50 and min(abs(x-p) for p in (-131.55,-122.06))<2.85:continue
        if y<50 or abs(x-LIDA_AXIS)>6.8:insert(x,y,rr(9.5,13),'green',4)
for y in range(-129,40,8):
    for x in (-173.7,-280.6,-53.4):
        if x==-53.4 and y>-99:continue
        if not bld.buffer(1.5).contains(Point(x,y)) and not roads.contains(Point(x,y)):insert(x,y,rr(7,13.4),'green',4)
for x in range(-264,-175,8):insert(x,50.4,rr(8,13),'green',3.5)
# Drift planting along the banks, residence yards and school perimeter.
shore=prep(water.buffer(34).union(camp.boundary.buffer(24)))
border=prep(water.buffer(BANK_WIDTH+.1).union(promenade).union(bld.buffer(1.75)).union(walk.buffer(.61)).union(sport.buffer(.85)).union(reserve).union(box(-460,53,-351,80)))
for j in range(5700):
    x,y=rr(-530,372),rr(-357,356);p=Point(x,y)
    if not shore.contains(p) or border.contains(p):continue
    insert(x,y,rr(7,15.2),rand.choice(['green']*9+['pine','gold']),4.75)
for j in range(1900):
    x,y=rr(-335,97),rr(-217,194);p=Point(x,y)
    if not camp.contains(p) or border.contains(p):continue
    if j%3==0:insert(x,y,rr(6.5,11.9),'green',4.3)
    else:bush.append((x,y,rr(.75,1.85),rr(.7,1.75),'green' if j%4 else 'red'))
# In the recent lake panorama there is a second strand of fairly dense planting
# between the residence service road and the park road, with short gaps for entries.
# Pick the middle of the available dry strip instead of sampling its bounding box.
shoreline_clear=unary_union([water.buffer(3.34),promenade,bld.buffer(2.48),roads.buffer(1.37),walk.buffer(.12)])
lining=[]
for idx,y in enumerate(range(-165,14,6)):
    if idx in (3,14,20,24):continue
    v=y+rr(-.62,.62)
    left=-352 if y<-90 else -358.5
    sections=sh.get_parts(LineString([(left,v),(-345.2,v)]).difference(shoreline_clear))
    seg=max((q for q in sections if not q.is_empty),key=lambda q:q.length,default=None)
    if not seg or seg.length<.44:continue
    u=seg.interpolate(rr(.29,.73),normalized=True).x
    h=rr(6.4,10.2) if idx%4==0 else rr(9.72,14.32)
    insert(u,v,h,('green','willow','green','autumn','green','gold')[idx%6],4.61)
    lining.append((u,v))
for x,y in lining:
    for k in range(8):
        v=y+rr(-2.96,2.96);u=x+rr(-1.13,1.13)
        if not shoreline_clear.intersects(Point(u,v)):
            bush.append((u,v,rr(.64,1.18),rr(.54,1.16),'red' if k in (2,4) else 'green'))
# Tighter rows next to the three dormitory gables at the west gate.
for x in (-338.94,-348.81,-335.19):
    for y in range(-154,27,7):
        if 0<y<24 and x>-341:continue
        if not shoreline_clear.intersects(Point(x,y)):
            insert(x,y,rr(8.42,13.41),'green' if y%3 else 'round',4.18)
plant=[t for t in plant if not shixin_paving.buffer(.38).intersects(Point(*t[:2]))]
bush=[t for t in bush if not shixin_paving.buffer(.62).intersects(Point(*t[:2]))]
street_clear=prep(court52.buffer(.683))
plant=[t for t in plant if not street_clear.intersects(Point(*t[:2])) and not (-175<t[0]<-173 and -100<t[1]<2)]
bush=[t for t in bush if not street_clear.intersects(Point(*t[:2])) and not (-269<t[0]<-239 and -148<t[1]<-128)]
plant,bush=training_yard.planting(plant,bush)
import avenue_fit
plant=avenue_fit.place(plant)
# The repeated avenue row continued across the open historic gate throat.
# No OSM tree nodes occur here. In 54_f and 55_l the low foreground and
# both columns are visible. Retain two crown groups behind the open verge.
gate_bay=box(-353,55.9,-332,78.8)
assert not any(gate_bay.contains(Point(p))for p in s['trees'])
plant=[q for q in plant if not gate_bay.contains(Point(*q[:2]))]+[
    (-350.41,77.36,9.54,'green'),(-342.6,76.62,8.77,'green'),
    (-350.25,51.25,8.95,'green'),(-335.03,77.12,7.54,'green')]
plant,bush=east_ground.filter_garden(plant,bush,plan,layers,current)
training_yard.report()
from road_skin import prepare
prepare(layers,s,bs)
import campus_lectern
campus_lectern.prepare(s,bs,layers)
import avenue_paint
road_fittings=avenue_paint.prepare(s,marks)
# In the white stage the uncut plaza proxies used to cover the streets
# beside the gym and the western gate. Keep only the exposed stone.
panels=load('hardscapeStage.json')
roads_and_walks=unary_union([Polygon([m['vertices'][i][:2] for i in tri])
    for m in panels.values() for tri in m['faces']])
layer('squaresWhite',unary_union([geom(t) for t in layers['squares']]),
      current.union(roads_and_walks).union(cut).union(libpool))
import lawn_grade
lawn_grade.prepare(layers,bs,bank)
from pitch_surface import prepare as playing_surface
out=dict(layers=layers,trees=plant,bushes=bush,marks=marks,road_fittings=road_fittings,football=playing_surface(s['track']['points']))
(D/'grounds.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf-8')
print('Trees',len(plant),'shrubs',len(bush),'surfaces',[(k,len(v)) for k,v in layers.items()])
