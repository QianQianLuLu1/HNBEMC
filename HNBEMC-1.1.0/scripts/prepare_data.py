"""Convert the two public OSM extracts to local metres and editable footprints."""
import sys, json, math, csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from pyproj import Transformer
from shapely.geometry import Polygon, Point, LineString, mapping, box
from shapely.ops import polygonize, unary_union
from shapely.geometry.polygon import orient
D=ROOT/'data'
def load(f):return json.loads((D/f).read_text(encoding='utf-8'))
def save(f,obj):(D/f).write_text(json.dumps(obj,indent=1,ensure_ascii=False),encoding='utf-8')
raw=load('osm_raw.json')
el={(a['type'],a['id']):a for a in raw['elements']+load('lake.json')['elements']}
lon,lat=113.0883617,28.1888718
t=Transformer.from_crs(4326,32649,always_xy=True)
X,Y=t.transform(lon,lat)
u,v=t.transform(lon+.00001,lat)
ang=math.atan2(v-Y,u-X)
c,s=math.cos(ang),math.sin(ang)
def xy(x,y):
    a,b=t.transform(x,y)
    return [round((a-X)*c+(b-Y)*s,3),round((b-Y)*c-(a-X)*s,3)]
nodes={k:xy(e['lon'],e['lat']) for (p,k),e in el.items() if p=='node'}
def points(w):return [nodes[i] for i in el['way',w]['nodes']]
def polyrel(r):
    def poly(role):
        lines=[LineString(points(m['ref'])) for m in el['relation',r]['members'] if m['role']==role]
        return unary_union(list(polygonize(lines)))
    return poly('outer').difference(poly('inner'))
def polygon(p):return orient(Polygon(p).buffer(0),sign=1.)
def rings(p):
    p=orient(p)
    return dict(points=list(p.exterior.coords)[:-1],holes=[list(r.coords)[:-1] for r in p.interiors])
camp=polygon(points(1213218189))
window=box(-555,-363,512,342)
def kind_of(i,t):
    if i==18092056:return 'library'
    if i==403839815:return 'gym'
    if t['building']=='apartments':return 'dorm'
    if '食堂' in t.get('name',''):return 'canteen'
    if t['building'] in ('school','college') or i in [645821111,1318424885,1318424860,1318424818,1318426232,1318426237,1318426240,1318426236]:return 'academic'
    return 'service'
if not (D/'corrections.json').exists():
    save('corrections.json',{
    '1327434388':{'name':'二教东翼','kind':'academic','floors':4,'height':15.84},
    '403839815':{'name':'致美楼','floors':2,'height':20.8},
    '18092056':{'name':'图书馆','floors':6,'height':26.6},
    '645821111':{'floors':3},'1462851202':{'kind':'academic','floors':3,'height':12.21},'645821113':{'floors':3},'677620780':{'floors':3,'height':10.53},
    '1318424853':{'kind':'academic','floors':3,'height':10.53},
    '1318424858':{'kind':'academic','floors':3,'height':13.2},'677620783':{'floors':4,'height':17.84},'1318424885':{'floors':5},'677620789':{'floors':5},
    '1318424868':{'floors':4,'height':17.9},'1318424869':{'floors':5},'1318424867':{'floors':5},
    '1318424860':{'floors':3,'height':12.48},'1318424889':{'floors':5,'height':17.16},'1318424831':{'floors':7,'height':22.8},'1318424862':{'name':'植物科技学院实训中心（候选）'},
    '1318424842':{'name':'通达楼','floors':4,'height':14.46},
    '1318424832':{'kind':'dorm','floors':4,'height':14.46},
    '1318424886':{'floors':3,'height':10.32},'1318424887':{'floors':3,'height':10.47},
    '1318426232':{'floors':3},
    '1318426240':{'name':'时新楼（位置推测）','floors':2,'height':10.12},'1318426236':{'floors':2,'height':6.83},
    '1318424883':{'name':'食堂附楼（编号待核）'},'677620786':{'name':'食堂（编号待核）','height':9.63,'floors':2},
    '1318424818':{'floors':3},'1318424884':{'floors':2},
    '-10':{'name':'新10号公寓（批后图）','kind':'dorm','source_file':'plan_readings.json'}})
changes=load('corrections.json')
buildings=[];ways=[];fts=[];parts=[];out=[]
def add(i,g,t):
    fts.append(dict(type='Feature',properties={'id':i,**t},geometry=mapping(g)))
def building(i,p,t):
    corr=changes.get(str(i),{})
    name=corr.get('name',t.get('name',''))
    kind=corr.get('kind') or kind_of(i,t)
    n=corr.get('floors',{'academic':3,'dorm':6,'service':2 if p.area>270 else 1,'canteen':2}.get(kind,1))
    h=corr.get('height',round(n*{'dorm':3.2,'academic':3.6 if n<=3 else 3.9,'canteen':4.2}.get(kind,3.5),2))
    if 'points' in corr:p=polygon(corr['points'])
    status='地图轮廓，估计高度'
    if i in (645821111,645821113,677620789,1318424885,1318424868,677620780,403839815,18092056,1318424869,677620785,677620786):status='照片或楼层资料辅助，估计高度'
    if i==1462851202:status='按全景 1_f 与 51_r 推定博达楼东侧的三层服务大厅，房间功能与开间待核'
    if i==645821111:status='依据 1_f 平屋顶、54_r 字架和校方博达楼照片，主楼三层，重建高度推估'
    if i in (1318424885,1327434388):status='按 2025 年 11 月校方照片估计层高和外廊，按共用台基外缘核验'
    if i==1318424860:status='按校方全景 1_f 南面窗列推估三层，红色坡屋顶、西翼及连廊细部含估计'
    if i in (1318424855,677620788):status='按旧航拍全景 1_l 和 1_b 推估六层，北面蓝色檐带和窗列可见，背向开间待核'
    if i==1318424853:status='按立达楼西侧相连楼翼处理，依据全景 1、48 及立达楼正面照片，三层估计'
    if i in (1318424886,1318424887):status='按校方全景 52_l 的蓝顶山墙窗列、1_l 航拍和东湖全景估计三层'
    if i==1318424889:status='田径场与湖面航拍、全景 1_l、50_b。五层估算，蓝色高檐、北侧低台、南面晾晒廊及楼梯间分开处理'
    if i==677620789:status='北翼五层，南翼另有局部第六层，范围据 1324888709 与两幅航拍，开间和高度估计'
    if i in (1318424842,1318424832):status='按校方全景 52_b、52_r 窗列及 1_l 相连屋面估算，层数和分翼用途待核'
    if i==677620780:status='立达楼入口偏西，依据全景 1_d、1_r 及立达楼正面照片，主体层高和东段退台估计'
    if i in (677620783,1318424858):status='按全景 1_r 及校方立达楼照片右上角的连窗楼体推定，层数、高度、用途待核'
    if i==1318426240:status='全景 scene43 与图书馆角点方位拟合，楼名位置待核，高度为估计'
    if i==1318426236:status='全景 scene43 相邻低翼，开间与高度估计'
    if i==1318424831:status='按路口及轮廓对应批后总图既有公寓 H=22.8 m。保留底图墙线，七层为估计。楼号待核'
    if i==1318424862:status='开源地图轮廓。高德校园地点仅作实训中心对应候选，位置、用途、层数待核'
    if i==-10:status='2024 年批后总图。十层，高度 39.2 m，主跨 50.60 × 21.80 m。转角读图，平移配准，竣工状态待核'
    b=dict(id=i,name=name,kind=kind,floors=n,height=h,source=status,**rings(p))
    if i in (-10,1318424831):
        b['floor_z']=plan['site']['室内地坪'] if i==-10 else .065
    buildings.append(b)
    t=dict(t)
    if i==403839815:
        t['osm_amenity']=t.pop('amenity','')
        t['leisure']='sports_centre'
    if i<0:t['origin']='approved-plan-2024'
    add(i,p,{**t,'name':name,'kind':kind,'height_m':h,'levels_est':n,'confidence':status})
for (typ,i),e in el.items():
    a=e.get('tags',{})
    if typ not in ('relation','way') or not a:continue
    if 'building' in a or 'building:part' in a:
        if typ=='relation' and i!=18092056:continue
        p=polygon(points(i)) if typ=='way' else polyrel(i)
        if not camp.covers(p.representative_point()):out.append(i);continue
        if 'building:part' in a:parts.append(dict(id=i,**rings(p)));continue
        building(i,p,a)
    elif typ=='way' and 'highway' in a:
        g=LineString(points(i)).intersection(window)
        if g.is_empty:continue
        for line in g.geoms if g.geom_type=='MultiLineString' else [g]:
            ways.append(dict(id=i,kind=a['highway'],name=a.get('name',''),points=list(line.coords)))
            add(i,line,a)
    elif a.get('leisure')=='pitch' and typ=='way' and i not in (1318424841,1318424852):
        p=polygon(points(i))
        if camp.contains(p.centroid):add(i,p,a)
from plan_geometry import register
pool_osm=polygon(points(645821115))
plan=register(ways,pool_osm,polygon(next(r['points'] for r in buildings if r['id']==1318424831)))
a=plan['site']
changes['-10'].update(floors=a['楼层数'],height=a['图示高度'],points=a['主体'])
building(-10,polygon(a['主体']),{})
add(-11,box(*a['楼梯间']),{'name':'西侧出地面楼梯间','origin':'approved-plan-2024','kind':'annex'})
add(-12,polygon(plan['pond']['points']),{'name':'景观湖（已建总图读线）','origin':'approved-plan-2024','kind':'water'})
for i,v in [(1213218189,camp),(18198930,polyrel(18198930)),(22944453,polyrel(22944453)),(645821115,polygon(points(645821115))),(645821088,polygon(points(645821088)))]:
    add(i,v,el['relation' if i in [18198930,22944453] else 'way',i]['tags'])
save('buildings.json',buildings)
save('campus.geojson',dict(type='FeatureCollection',name='Donghu local XY metres; custom local CRS, NOT lonlat',origin=[lon,lat],utm_origin=[X,Y],rotation_rad=-ang,features=fts))
save('site.json',dict(boundary=rings(camp),west_gate=points(1318424843),construction10=rings(polygon(points(1385786700))),ways=ways,parts=parts,track=rings(polyrel(18198930)),lake=rings(polyrel(22944453)),pool=plan['pond'],pool_osm=rings(pool_osm),south=rings(polygon(points(645821088))),trees=[nodes[i] for (typ,i),e in el.items() if typ=='node' and e.get('tags',{}).get('natural')=='tree' and camp.contains(Point(nodes[i]))]))
print('Building candidates',len(buildings)-1,'parts',len(parts),'campus area',camp.area,'roads',len(ways),'water',polyrel(22944453).bounds)
with (ROOT/'reports'/'楼栋核对.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['要素ID（负数为补绘）','地图原名','展示名','类型','质心X','质心Y','主体层数参考','主体参考高米','来源','处理'])
    for b in buildings:
        i=b['id'];p=Polygon(b['points'],b['holes']);t=el.get(('way' if i!=18092056 else 'relation',i),{}).get('tags',{})
        w.writerow([i,t.get('name',''),b['name'],b['kind'],round(p.centroid.x,1),round(p.centroid.y,1),b['floors'],b['height'],b['source'],'纳入' if i!=-10 else '批后图读线'])
    for v in parts:w.writerow([v['id'],'','','局部构件','','','','','OSM','归入主体，避免重复挤出'])
    for i in out:w.writerow([i,'','','','','','','','OSM','校界外排除'])
