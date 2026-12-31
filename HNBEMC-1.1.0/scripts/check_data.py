"""Offline preflight for topology, camera references and approximations."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely.geometry import Polygon, Point, LineString,box
from shapely.ops import unary_union
def load(path):return json.loads((ROOT/path).read_text(encoding='utf-8'))
def polygon(b):return Polygon(b['points'],b['holes'])
site=load('data/site.json')
g=load('data/grounds.json')
b=load('data/buildings.json')
p={o['id']:polygon(o) for o in b}
bound=polygon(site['boundary'])
checks={}
def check(subject,ok):
    checks[subject]='通过' if ok else '待核实'
def layer(l):return unary_union([polygon(r) for r in g['layers'][l]])
check('66 个地图建筑要素与 1 个按批后总图重建的公寓轮廓',len(p)==len(b)==67 and -10 in p)
check('四个附加构件单独记录',len(site['parts'])==4)
check('全部轮廓有效且位于界内',all(q.is_valid and bound.covers(q) for q in p.values()))
apt=load('references/公寓依据.json')
from site_sections import PLAZA_LEFT,PLAZA_RIGHT
from east_ground import sections
plan=load('data/east_plan.json')
permits=load('data/plan_readings.json')
registration=load('reports/规划总图配准.json')
spec=permits['公寓']
area=plan['site']
main=next(o for o in b if o['id']==-10)
stairs=box(*area['楼梯间'])
candidate=polygon(site['construction10'])
apt_check={'历史施工范围_OSM':apt['推测范围OSM编号'],'设计地上建筑面积_m2':apt['地上建筑面积_m2'],
    **registration['公寓'],'历史施工图斑内占比':round(p[-10].intersection(candidate).area/p[-10].area,6),
    '说明':'历史施工范围和平均层面积仅作背景参考。核对批后总图主体标注、北侧凹凸口和西侧出地面楼梯间。'}
check('批后总图十层、设计高度和主跨尺寸',main['floors']==spec['地上层数']==10 and main['height']==spec['高度_m']==39.2 and
      len(main['points'])==10 and all(abs(LineString(main['points'][i:i+2]).length-v)<.001 for i,v in enumerate(spec['主跨标注_m'])))
check('公寓两处基底合计与批后标注相差不超过1平方米',abs(p[-10].area+stairs.area-spec['基底面积_m2'])<1 and
    abs(stairs.area-spec['楼梯间面积_m2'])<.001 and bound.covers(stairs) and all(stairs.disjoint(g)for g in p.values()))
check('图面八注记轮流留出检查及三路口刚性平移',len(registration['图面8点'])==8 and registration['图面轮流留出最大差_m']<.35 and
      registration['配准路口RMS_m']<1. and len(registration['未参与平移的路口'])==2)
check('和实广场通道宽度符合图示',abs(PLAZA_RIGHT-PLAZA_LEFT-permits['广场通道宽_m'])<.001)
street=layer('asphalt')
check('南路、西侧路、登高场地和景观湖环路轴线全段位于路内',all(street.covers(LineString(seg))for seg in sections(plan).values()))
check('消防登高区及车位位于沥青分区，退让建筑',all(box(*area[m]).buffer(-.08).within(street)
      and box(*area[m]).disjoint(p[-10]) for m in ['登高场地','普通位','充电位']))
check('景观湖岸线有效，四处平台和接引均避开路面、保持主水面连通',polygon(site['pool']).is_valid and
      polygon(site['pool']).equals(polygon(plan['pond'])) and polygon(site['pool']).disjoint(street) and
      all(box(*coords).disjoint(street) for n,coords in plan['decks'].items()if n!='树池') and
      polygon(site['pool']).difference(box(*plan['decks']['北台'])).geom_type=='Polygon')
check('普通位和充电位在图示19位处总数一致',spec['普通车位']+spec['充电车位']==19 and box(*area['普通位']).disjoint(box(*area['充电位'])))
u=unary_union(list(p.values()))
check('无建筑基底面积重叠',abs(sum(q.area for q in p.values())-u.area)<.001)
for l,n in [('asphalt','车道'),('water','水域'),('pitch','运动场')]:
    check('无建筑基底与'+n+'面积重叠',u.intersection(layer(l)).area<.001)
for key,title in [('asphalt','道路'),('roadedge','路缘石'),('landStage','前两版地面'),('walkStage','前两版步道'),('landFinal','完整版地面'),('walkFinal','完整版步道')]:
    check(title+'避开下沉球场及羽毛球场南沿',layer('courtCut').intersection(layer(key)).area<.001)
check('图书馆和跑道均保留内环',len(p[18092056].interiors)==len(site['track']['holes'])==1)
check('知新楼合围两处院井',len(unary_union([p[k] for k in (1318424867,1318424868,1318424869)]).interiors)==2)
check('从西门向东，北侧依次为博达、一教、立达、知新',all(p[a].centroid.x<p[d].centroid.x and p[a].centroid.y>64 for a,d in [(645821111,645821113),(645821113,677620780),(677620780,1318424869)]))
check('体育馆在图书馆西南',p[403839815].centroid.y<0 and p[403839815].centroid.x<p[18092056].centroid.x)
from site_sections import GATE_STONE,GATE_AXIS,room_plan
check('东门视线轴与图书馆入口相交',LineString([(GATE_STONE,GATE_AXIS),(93,62)]).intersects(p[18092056]))
check('致美楼类型修正为体育馆',any(f['properties']['id']==403839815 and f['properties'].get('leisure')=='sports_centre' and 'amenity' not in f['properties'] for f in load('data/campus.geojson')['features']))
check('本地索引中的参考文件可读取',all((ROOT/s).is_file() and (ROOT/s).stat().st_size>128 for s in load('references/index.json')))
from site_sections import page_point
pages=load('data/identity.json')['book']
q=pages['params']
page=Polygon([page_point(q,a,v)[:2] for a,v in ((0,-q[6]),(q[4],-q[6]),(q[4],q[6]),(0,q[6]))])
forms=[Polygon(f[0],f[1:]) for f in pages['gold']]
carrier=box(0,-q[6],q[4],q[6])
check('立达楼书页四角在校内，避开建筑且金色题刻均在页内',
      page.is_valid and bound.contains(page) and page.disjoint(u) and len(forms)>20 and
      all(f.is_valid and carrier.contains(f) for f in forms) and
      abs(unary_union(forms).area-sum(f.area for f in forms))<.000001)
garden=load('data/detail_site.json')
from site_sections import (GATE_X,GATE_END,GATE_SOUTH,GATE_NORTH,GATE_PITS,GATE_WALKS,GATE_PIER,
    GATE_TABLET,GATE_LIGHTS,GATE_ORB,BED_RADII,LIB_AXIS,GATE_RAILS)
sections=[box(x-.411,y-.411,x+length+.411,y+.411)for x,y,_,length,n in GATE_RAILS]
rails=unary_union(sections)
check('东门三段围墙共十六根端柱与中柱，南侧支路保留开口',
      len(sections)==3 and len(rails.geoms)==3 and sum(t[-1]+1 for t in GATE_RAILS)==16
      and rails.disjoint(box(285.87,18.,294.89,23.)) and bound.contains(rails))
check('东门围墙含压顶避开人行道、道路和建筑轮廓',
      rails.distance(layer('walkFinal'))>.1 and rails.distance(layer('asphalt'))>2 and rails.disjoint(u))
from plaza_stations import COURT_SPAN,court_wire
poles=unary_union([Point(x,y).buffer(.245) for x,y,z in COURT_SPAN])
check('致广楼庭院架空线两端杆脚落在绿地，避开道路与建筑',
      layer('landFinal').contains(poles) and all(poles.disjoint(layer(k))
      for k in ('asphalt','walkFinal','roadedge','water')) and poles.disjoint(u))
from site_sections import GATE_BEDS,GATE_TRIM,GATE_ROAD_LIGHTS
boxes=unary_union([box(a,y-1.176,b,y+1.176)for a,b,y,_ in GATE_BEDS])
bases=unary_union([box(x-.149,y-.155,x+.149,y+.155)for x,y,_ in GATE_ROAD_LIGHTS])
check('东门两侧共四段花槽，留通口，三十四株整形灌木均位于种植槽内',
      len(boxes.geoms)==4 and boxes.disjoint(layer('asphalt')) and bound.contains(boxes)
      and len(GATE_TRIM)==34 and all(boxes.contains(Point(x,y).buffer(.74)) for x,y,z in GATE_TRIM)
      and all(boxes.distance(Point(x,y))>1.7 for x,y,_ in GATE_PITS))
check('东门侧路十二个挑臂灯座位于花槽外，保留路口',
      len(bases.geoms)==12 and bases.disjoint(boxes) and bases.distance(layer('asphalt'))>.5
      and bases.disjoint(rails) and bases.disjoint(u))
gate_rooms=[Polygon(room_plan(s)) for s in (-1,1)]
gate_info=registration['东门']
check('门房外墙的轴线外扩和图示合计建筑面积',
      all(m.is_valid and m.disjoint(street) for m in gate_rooms)
      and abs(sum(m.area for m in gate_rooms)-gate_info['原图示门房建筑面积合计_m2'])<.005
      and gate_info['反算外墙与建模外墙最大差_m']<.001)
check('东门柱中心及方树池中心与总图图面读数的对位',
      max(gate_info['门柱中心读图差_m'])<.25 and gate_info['八树池最大读图差_m']<.002)
gate_domains=[polygon(q) for pieces in garden['gate_paving'].values() for q in pieces]
gate_union=unary_union(gate_domains)
check('东门四种石材覆盖前坪且无面积重叠',all(m.is_valid for m in gate_domains) and
      abs(sum(m.area for m in gate_domains)-gate_union.area)<.001 and
      gate_union.symmetric_difference(box(GATE_X,GATE_SOUTH,GATE_END,GATE_NORTH)).area<.001)
inlay=unary_union([polygon(m)for m in garden['gate_paving']['redInlay']])
check('连续弧带接入门柱且避开八座方树池',len(GATE_PITS)==8 and
      any(all(m.covers(Point(GATE_X,GATE_AXIS+s*GATE_WALKS[0])) for s in (-1,1))for m in inlay.geoms)
      and all(inlay.distance(Point(x,y))>1.704 for x,y,_ in GATE_PITS))
check('碑在伸缩门东侧且六盏灯落入圆形草坪',GATE_TABLET[0]-.934>GATE_X+.34 and
      len(GATE_LIGHTS)==6 and all(Point(GATE_STONE,GATE_AXIS).distance(Point(x,y))<BED_RADII[0]-.119 for x,y in GATE_LIGHTS))
check('白球与门柱顶托相接',abs(GATE_ORB[0]-GATE_ORB[1]-GATE_PIER[2]-.156)<.055)
from site_sections import POOL_STONES,POOL_COLUMN_X,POOL_COLUMNS,LIB_AXIS,WEST_TOPIARY
basin=polygon(garden['pool'])
check('西池凹槽不被地形、道路或步道穿过',all(layer(k).intersection(basin).area<1e-5 for k in
      ('foundation','land','landFinal','walk','walkFinal','asphalt','roadedge')))
check('西池二十处汀步及六根石柱均在池内',len(POOL_STONES)==20 and len(POOL_COLUMNS)==3 and
      all(basin.contains(Point(x,y).buffer(.544)) for x,y in
          POOL_STONES+[(POOL_COLUMN_X,LIB_AXIS+s*d)for s in (-1,1) for d,h in POOL_COLUMNS]))
check('两对西庭树池与池岸分离',len(WEST_TOPIARY)==4 and all(basin.distance(Point(x,y))>4.35 for x,y in WEST_TOPIARY))
areas=[polygon(q) for group in garden['patches'].values() for q in group]
check('东广场种植分区和步道多边形均有效',all(m.is_valid for m in areas))
check('东广场分色绿篱与步道分区不重叠',abs(sum(m.area for m in areas)-unary_union(areas).area)<.01)
from site_sections import SERVICE_STEPS,SERVICE_SLAB,SERVICE_ANGLE
from shapely.affinity import rotate
sw,sd,sz=SERVICE_SLAB
stones=[rotate(box(x-sw/2,y-sd/2,x+sw/2,y+sd/2),SERVICE_ANGLE,use_radians=True) for x,y in SERVICE_STEPS]
hall=load('reports/服务大厅与汀步复核.json')
from site_sections import service_threshold
import shapely as sh
hs=load('data/hardscapeFinal.json')['avenue']
avenue=sh.coverage_union_all([Polygon([hs['vertices'][j][:2]for j in f]) for f in hs['faces']])
thresh=Polygon([p[:2] for p in service_threshold()])
check('服务大厅汀步末块经顺坡接入实模步道，整排不被步道遮挡、不进入车道',
    stones[-1].distance(thresh)<.0001 and all(avenue.boundary.distance(sh.Point(*p[:2]))<.001 for p in service_threshold()[:2]) and
    len(stones)==33 and not avenue.union(layer('asphalt')).intersects(unary_union(stones)) and
    all(.171<m.distance(n)<.331 for m,n in zip(stones,stones[1:])))
check('服务大厅外廊、门洞和八块石板同图复核',hall['对照点数']==21 and len(hall['汀步'])==8 and
      hall['平均像面偏差_px']<hall['调整机位前平均像面偏差_px'] and hall['石板边缘调整后平均像面差_px']<3)
from site_sections import PRACTICE_NETS,FOOTBALL,LIDA_AXIS
fx,fy,fw,fh=FOOTBALL
check('训练小球门位于足球场内',len(PRACTICE_NETS)==2 and all(abs(x-fx)+1.23<=fw/2 and abs(y-fy)+2.55<=fh/2 for x,y,s in PRACTICE_NETS))
from site_sections import (LOOKOUT,BOARDWALK,oval_geometry,turf_outline,TRACK_INNER,FENCE_X,
                           SOUTH_RADIUS,SOUTH_ROAD_WIDTH)
ring=site['track']['points']
cx,cy,rad,t,lane=oval_geometry(ring)
turf=Polygon(turf_outline(ring))
lines=box(fx-fw/2-.07,fy-fh/2-.07,fx+fw/2+.07,fy+fh/2+.07)
axis=LineString([(cx,cy-t),(cx,cy+t)])
check('草坪四角含整条边线并与内道排水沟保持间距',turf.is_valid and turf.covers(lines) and
      axis.buffer(TRACK_INNER-.20,quad_segs=56).contains(turf))
from site_sections import THROWS,sector,JUMP_PIT,RUNWAY
start,centre,width=RUNWAY
events=[box(*JUMP_PIT),box(start,centre-width-.028,JUMP_PIT[0],centre+width+.028)]
for row in THROWS:events.extend([Polygon(sector(row)),Point(*row[:2]).buffer(1.178)])
check('南弯道两片扇区和双助跑道位于内道以内，不与足球草皮重叠',
      all(g.is_valid and g.distance(turf)>.2 and axis.buffer(TRACK_INNER-.25,quad_segs=64).contains(g)
          and all(g.intersection(other).area<.001 for other in events[:i]) for i,g in enumerate(events)))
check('跑道及看台避让车道和两侧围墙',cx+rad+.78<FENCE_X and rad+1.01<SOUTH_RADIUS-SOUTH_ROAD_WIDTH/2 and
      not layer('asphalt').intersects(axis.buffer(rad+.35).union(box(cx-rad-4.04,cy-15.75,cx-rad,cy+15.75))))
field=load('reports/田径场航拍复核.json')
check('足球场航拍特征与直道内外缘按各自参照复核',field['对照点数']==23 and field['平均像面偏差_px']<4 and
      all(field[k]['回投平均绝对差_m']<field[k]['调整前回投平均绝对差_m'] for k in ('直道内缘','直道外缘')))
lake=load('reports/东湖柱面航拍复核.json')
check('东湖两种投影以另取的十个水线点比较',lake['中心柱面投影']['水线另取点数']==10 and
      lake['中心柱面投影']['水线平均图面距离_m']<lake['等距柱状投影']['水线平均图面距离_m'])
bank=load('data/bank.json')
path=unary_union([polygon(g) for k in ('blue','promenade') for g in bank[k]])
ends=[LineString(pair) for deck in (LOOKOUT,BOARDWALK) for pair in (deck[0],deck[-1])]
check('两处滨水平台的四个端口中点接路并有两米以上铺装衔接',all(
    e.interpolate(.5,normalized=True).distance(path)<.01 and e.intersection(path.buffer(.01)).length>2 for e in ends))
from gate_stations import BRIDGE_APRON,BRIDGE_POSTS,BRIDGE_CROSS,BRIDGE_LAMPS
from site_sections import LAB_AXIS,LAB_PIERS_Y,LAB_ACCESS
landing=Polygon(BRIDGE_APRON)
cross=Polygon(BRIDGE_CROSS)
check('西门桥头两色铺装沿嵌带相连且分隔柱均落在步行侧',
      landing.is_valid and cross.is_valid and landing.intersection(cross).length>24.
      and not landing.intersection(cross).area and all(landing.contains(Point(q).buffer(.19))for q in BRIDGE_POSTS))
asphalt=layer('asphalt')
check('桥头栏柱、灯位避开校门进出车道',all(Point(q).distance(asphalt)>.37 for q in BRIDGE_LAMPS+tuple(BRIDGE_POSTS)))
access=Polygon(LAB_ACCESS)
pads=unary_union([box(LAB_AXIS+i*.918-.265,y-.336,LAB_AXIS+i*.918+.265,y+.336)
                  for y in LAB_PIERS_Y for i in (-1,1)])
check('实验楼南口步道落在铺装范围内且穿过支撑之间',access.is_valid and access.distance(pads)>.079
    and layer('walkFinal').buffer(.003).covers(access) and layer('asphalt').distance(pads)>3.)
from site_sections import lake_walk,WEST_WALK_ID,WEST_WALK_WIDTH
west=lake_walk(site)
walk=layer('walkFinal').buffer(.012)
water=polygon(site['lake'])
route=LineString(next(w['points'] for w in site['ways'] if w['id']==WEST_WALK_ID))
check('湖西弧桥跨水且两端全宽接入公园步道',route.intersection(water).length>80 and all(
    LineString(e).intersection(walk).length>WEST_WALK_WIDTH-.01 for e in (west[0],west[-1])))
decks=[polygon(p) for p in bank['decks']]
east_decks=[p for p in decks if p.intersects(path)]
west_decks=[p for p in decks if not p.intersects(path)]
check('东岸两平台与蓝道连为一片，西岸弧桥另接两端步道',
    len(east_decks)==2 and len(west_decks)==1 and all(p.is_valid for p in decks) and
    unary_union([path,*east_decks]).geom_type=='Polygon' and
    all(sum(p.buffer(.001).covers(e) for p in east_decks)==1 for e in ends) and
    all(west_decks[0].buffer(.001).covers(LineString(e)) and walk.covers(LineString(e))
        for e in (west[0],west[-1])))
check('滨水步道分材质后铺装范围一致',
    unary_union([polygon(p) for k in ('trailStone','shoulder')for p in bank[k]]).symmetric_difference(
        unary_union([polygon(p) for p in bank['promenade']])).area<.002)
from collections import Counter
for name,field,shape in [('东湖','shoal',water),('校内景观湖','pool_shoal',polygon(site['pool']))]:
    shoal=bank[field]
    edges=Counter(tuple(sorted(e)) for f in shoal['faces']for e in zip(f,f[1:]+f[:1]))
    check(name+'水面分网面积一致，单侧边仅出现在岸线',abs(shoal['area']-shape.area)<.05 and all(
        n==2 or n==1 and max(shoal['vertices'][i][2] for i in edge)<.001 for edge,n in edges.items()))
from pond_garden import square,plaza_polygons
pits=[box(*square(q)) for q in plan['garden']['环路树池']]
check('环路树池完整且与路缘和车道分开',len(pits)==34 and all(
    min(q.distance(street),q.distance(layer('roadedge')))>.01 for q in pits) and
    abs(sum(q.area for q in pits)-unary_union(pits).area)<.0001)
check('东北平台与横桥不压入水域和道路',all(box(*r).disjoint(street) and
    box(*r).disjoint(polygon(site['pool'])) for r in plaza_polygons(plan).values()))
registered=load('reports/时新楼方位复核.json')['最吻合的候选']
check('时新楼推测楼名与旧全景方位复核一致',next(row['id'] for row in b if row['name'].startswith('时新楼'))==registered['轮廓'] and registered['假定入口']=='西')
# Report connected paved approaches, allowing short sections across entrances and lawns.
flow=unary_union([layer(l) for l in ('walk','asphalt','squares','pondwalk')]+[polygon(site['track'])]).buffer(.4)
samples=[(-269,-47),(-98,5),(-22,-40),(65,-126),(211,-97),(GATE_X,62),(-51,84),(LIDA_AXIS,85)]
islands=list(flow.geoms) if flow.geom_type=='MultiPolygon' else [flow]
main=max(islands,key=lambda poly:poly.area)
dist=[round(main.distance(Point(x,y)),2) for x,y in samples]
check('八处步行路线参考点均在连续铺装范围或距其3米内',max(dist)<3)
from plaza_stations import (BAMBOO_EDGE,WEST_EDGE,EAST_PATCH,WEST_PATCH,GRATES,
    BAMBOO_ORIGIN,NORTH_LINK,apron,GUANG_COURT,GUANG_PAVING,GUANG_BLOCK,GUANG_AXIS_RATIO,GUANG_POT_ASPECT,GUANG_POT_R)
from site_sections import GARDEN_RINGS
from math import sin,cos,tau
corner_beds=unary_union([Polygon(BAMBOO_EDGE+EAST_PATCH),Polygon(WEST_EDGE+WEST_PATCH[::-1])])
apron_polygon=Polygon(apron())
from plaza_stations import APRON_JOINTS,APRON_COVERS
joint_lines=unary_union([LineString(q).buffer(.022)for q in APRON_JOINTS])
check('致美楼两向板缝及支路错缝位于混凝土面内，避开井盖和排水篦子',
    apron_polygon.covers(joint_lines) and all(joint_lines.disjoint(Polygon(q))for q in GRATES)
    and all(joint_lines.disjoint(Point(x,y).buffer(r))for x,y,r,a in APRON_COVERS))
check('致美楼北广场花池避开车道、步道和混凝土前坪',
    corner_beds.is_valid and apron_polygon.is_valid and
    corner_beds.intersection(apron_polygon).area<.0001 and
    all(corner_beds.intersection(layer(k)).area<.0001 for k in ('asphalt','walkStage','walkFinal')))
check('两处排水篦子与竹丛分别位于前坪和花池内',
    all(apron_polygon.contains(Polygon(q)) and Polygon(q).distance(corner_beds)>.28 for q in GRATES)
    and corner_beds.contains(Point(*BAMBOO_ORIGIN[:2]).buffer(1.14)))
check('致美楼广场接入口与两端道路连续',layer('asphalt').covers(LineString(NORTH_LINK).buffer(2.46)))
from gym_geometry import (northwest,paving_north,paving_west,island_stripe,forecourt_paint,NORTH_COVER,
                          NORTH_LID,NORTH_BAYS,FAR_BAYS,NW_HYDRANT,inner,mapped,quadrilateral)
green_nw=Polygon(northwest())
new_drive=Polygon(paving_north())
old_lane=Polygon(paving_west())
markings=unary_union([LineString((a,b)).buffer(t/2,cap_style=2)for a,b,t in forecourt_paint()])
lids=unary_union([Point(NORTH_COVER).buffer(.349),Point(NORTH_LID).buffer(.351)])
turn=LineString(island_stripe()).buffer(.058)
check('致美楼北侧沥青和西侧旧混凝土对缝，旧路缘不穿过入口、白线与井盖',
      new_drive.is_valid and old_lane.is_valid and new_drive.touches(old_lane)
      and new_drive.intersection(old_lane).length>6 and
      new_drive.union(old_lane).disjoint(layer('roadedge')))
check('北门两行白线及绿岛前收边均在沥青面内，近侧两处井盖避开标线',
      new_drive.contains(markings.union(turn).union(lids)) and lids.distance(markings)>.2 and lids.distance(turn)>.2)
check('两行白线均在近照对应位置留出断口',
      markings.disjoint(box(NORTH_BAYS[-1][0]+.742,14.8,FAR_BAYS[0][0]-.161,19.692)))
check('致美楼西北绿岛与两种铺装均不重叠，消防栓在花池内',
      green_nw.is_valid and green_nw.intersection(new_drive.union(old_lane)).area<.00001 and
      green_nw.disjoint(layer('asphalt')) and green_nw.contains(Point(mapped(quadrilateral(),*inner(*NW_HYDRANT))).buffer(.31)))
def oval(c,r,k):
    return Polygon([(c[0]+r*cos(i*tau/192),c[1]+k*r*sin(i*tau/192))for i in range(192)])
from plaza_stations import sign_lawn,GUANG_SIGNS,back_shrubs
from site_sections import GUANG_HEDGE
lawn=Polygon(sign_lawn())
check('致广楼东侧草坪容纳四处字牌及绿篱，避开车道和步道',
    lawn.is_valid and lawn.disjoint(layer('walkFinal')) and lawn.disjoint(layer('asphalt'))
    and all(lawn.contains(Point(xy).buffer(.362))for xy in GUANG_SIGNS)
    and lawn.covers(LineString(GUANG_HEDGE).buffer(.53)))
check('致广楼后排灌木树冠避开四字牌，灌木落点避让步道',
    all(Point(p).distance(Point(xy))>2.25 for p in back_shrubs()for xy in GUANG_SIGNS)
    and layer('walkFinal').distance(LineString(back_shrubs()))>1.413)
frame=oval(GUANG_COURT,GUANG_PAVING[1]-GUANG_BLOCK,GUANG_AXIS_RATIO)
check('致广楼南北两环花台完整落在深色弧形压边内侧',
      all(frame.contains(oval(c,GUANG_POT_R+.016,GUANG_POT_ASPECT)) for c in GARDEN_RINGS))
report={'新10号公寓设计复核':apt_check,'校界面积_m2':round(bound.area,1),'OSM建筑数量':len(p)-1,'补绘':1,'主路附近锚点至连续铺装估算距离_m':dist,'说明':'按俯视几何计算。未测试导航、通行权、楼梯净空或碰撞。','检查':checks}
(ROOT/'reports'/'地理数据检查.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(report,indent=2,ensure_ascii=False))
if '待核实' in checks.values():raise SystemExit(1)
