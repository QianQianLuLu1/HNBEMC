"""Export georeferenced readings of the saved scene for offline GIS inspection."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,json,math,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
import shapely as sh
from shapely.geometry import mapping,shape
from pyproj import Transformer
from road_skin import poly,LABELS,LEVELS
from project_version import VERSION
from survey_check import projected,local

R=ROOT/'reports'
OUTPUT=R/'GIS'
TO_GEO=Transformer.from_crs(32649,4326,always_xy=True)
FROM_GEO=Transformer.from_crs(4326,32649,always_xy=True)
SOURCE='© OpenStreetMap contributors, ODbL 1.0 · https://www.openstreetmap.org/copyright'
inputs={}


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def load(name):
    path=ROOT/name
    inputs[name]=digest(path)
    if name.endswith('.csv'):
        with path.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
    return json.loads(path.read_bytes())


def linework():
    """March the actual input TIN using consistent edge interpolation on both sides."""
    terrain=load('data/lawnTIN.json')
    zrows=terrain['vertices']
    levels=range(5,math.ceil(max(x[2] for x in zrows)*100),5)
    levels_by_z=defaultdict(list)
    for triangle in terrain['faces'][:terrain['top']]:
        vertices=sorted((zrows[k] for k in triangle),key=lambda v:v[2])
        for z_cm in levels:
            z=z_cm/100
            if z>vertices[-1][2] or z<=vertices[0][2]:continue
            ends=[]
            for i,j in ((0,1),(0,2),(1,2)):
                x,y,a=vertices[i]
                u,v,b=vertices[j]
                if a<z<=b:
                    s=(z-a)/(b-a)
                    ends.append((round(x+s*(u-x),7),round(y+s*(v-y),7)))
            if len(ends)==2 and ends[0]!=ends[1]:levels_by_z[z_cm].append(ends)
    for level,lines in sorted(levels_by_z.items()):
        for ring in sh.get_parts(sh.line_merge(sh.MultiLineString(lines))):
            if not ring.is_ring:raise ValueError(('等高线未闭合',level,ring.bounds))
            yield ring,{'相对Z_m':level/100,'线长_m':round(ring.length,4),'性质':'模型草坡推估等高线'}


def get_layers():
    site=load('data/site.json')
    boundary=poly(site['boundary'])
    yield '范围与景观湖',[(boundary,{'名称':'底图校园范围','性质':'底图用地范围，非权属线'}),
                     (poly(site['pool']),{'名称':'景观湖','性质':'按批后图内岸插值，平台下方为推估'})]
    caps=load('reports/几何记录/caps_final.json')
    catalogue=load('reports/白模编号与楼栋复核.csv')
    structures=[]
    for v in catalogue:
        k=v['要素ID']
        b=caps[k]
        g=poly(b) if 'holes'in b else sh.MultiPoint(b['points']).convex_hull
        if abs(g.area-float(v['模型投影_平方米']))>.001:raise ValueError(k)
        structures.append((g,{'编号':v['白模编号'],'名称':v['展示名或位置说明'],'要素ID':k,'对象':b['对象'],
                             '投影依据':b['基准'],'用途':v['类别'],'基准面_m2':round(g.area,5),
                             '主体参考高_m':float(v['主体参考高_米']),'层数':int(v['主体参考层数']),
                             '位置依据':v['定位依据'],'高度依据':v['参数来源'],'待核':v['待核项']}))
    yield '楼栋轮廓',structures
    paved=load('reports/几何记录/paved.json')
    polygons=[]
    for k,data in paved.items():
        tris=sh.polygons(np.asarray(data['vertices'])[np.asarray(data['faces'])])
        if not sh.coverage_is_valid(tris):raise ValueError('铺装三角网 '+k)
        z=dict(zip(map(tuple,data['vertices']),data['top_z_m'],strict=True))
        for geom in sorted(sh.get_parts(sh.coverage_union_all(tris)),key=lambda q:q.bounds):
            values=[z[tuple(p)]for p in sh.get_coordinates(geom)]
            tags={'分区':k,'名称':LABELS[k],'面积_m2':round(geom.area,6),
                  '铺装面相对Z_m':max(values)}
            if min(values)!=max(values):
                assert k=='apron'
                tags.update({'铺装面最低Z_m':min(values),'名称':'知新楼｜南门前坪与顺坡',
                            '高差依据':'按模型沥青与前坪相对高差推估，非现场坡度'})
            polygons.append((geom,tags))
    yield '铺装分面',polygons
    names=load('reports/道路分区与连通.json')['底图']['校内有名称道路']
    center=[]
    for line in site['ways']:
        key=str(line['id'])
        if key not in names:continue
        q=sh.LineString(line['points']).intersection(boundary)
        for p in sh.get_parts(q):
            if p.geom_type=='LineString':
                center.append((p,{'底图编号':key,'道路':names[key]['路名'],'长度_m':round(p.length,6),
                              '性质':'按校园范围裁剪的底图中心线'}))
    yield '具名道路',center
    fixtures=load('reports/几何记录/site_audit.json')
    southeast=load('reports/几何记录/east_audit.json')
    locations=[]
    supports={(q['类型'],q['组内序号']):q for q in load('reports/沿路设施承托.json')['逐组']}
    assert len(supports)==97
    for tag,part in [('东广场',fixtures['设施']),('沿路',fixtures['沿路设施']),
                     ('公寓',{'充电机':southeast['充电机'],'防撞柱':southeast['防撞柱']})]:
        for kind,items in sorted(part.items()):
            for i,(x,y,w,h) in enumerate(items,1):
                props={'位置':tag,'类型':kind,'组内序号':i,'X_m':x,'Y_m':y,
                       '底座X跨度_m':w,'底座Y跨度_m':h,'校界内':bool(boundary.covers(sh.Point(x,y)))}
                if tag=='沿路':
                    row=supports[kind,i]
                    props.update({'对象':row['对象'],'共享网格':row['网格'],'底座相对Z_m':row['底标高_m'],
                        '实模支脚数':row['支脚数'],'支承面':'、'.join(sorted({obj.removeprefix('SM_')
                        for leg in row['支脚']for obj,mat in leg['承托面']}))})
                locations.append((sh.Point(x,y),props))
    entries=load('reports/几何记录/entry_fixtures.json')
    more=[(name.split('｜')[0]+('北入口' if '｜北入口' in name else '南入口' if '｜南入口' in name else ''),
           '石球',rows) for name,rows in entries['石球'].items()]
    more.extend([('知新楼','白色短栏支脚',entries['短栏支脚']),('致广楼','导览台',[entries['致广楼导览台']])])
    for tag,kind,items in more:
        for i,row in enumerate(items,1):
            x,y,w,h=row['底座XY及跨度_m']
            locations.append((sh.Point(x,y),{'位置':tag,'类型':kind,'组内序号':i,'X_m':x,'Y_m':y,
                             '底座X跨度_m':w,'底座Y跨度_m':h,'校界内':bool(boundary.covers(sh.Point(x,y))),
                             '底座相对Z_m':row['底标高_m'],'承托检查点数':row['接触点数'],
                             '位置依据':'存档网格底面外包中心，依据影像补绘，待核'}))
    yield '设施底座',locations
    trees=[]
    for v in load('reports/植株位置与承托.csv'):
        x,y=map(float,[v['X_m'],v['Y_m']])
        p=sh.Point(x,y)
        trees.append((p,{'对象':v['对象'],'类型':v['集合'].split('_')[-1],'序号':int(v['集合序号']),
                         '原型':v['共享网格'],'X_m':x,'Y_m':y,'原点相对Z_m':float(v['原点Z_m']),
                         '承托':v['类型'],'承托对象':v['承托对象'],'校界内':bool(boundary.covers(p)),
                         '本轮平移_m':float(v['平移距离_m']),'调整前硬质接触对':int(v['调整前硬质接触对']),
                         '调整后硬质接触对':int(v['调整后硬质接触对'])}))
    yield '乔灌木',trees
    yield '草坡相对等高线',list(linework())
    yield from lane_features()


def lane_features():
    """Use the same physical footprint for picking, GIS and reported gaps.
    An ID indexes a connected patch or one bearing, never a triangle.
    """
    from avenue_paint import LEVEL,COLORS
    from road_fittings import COVER,STUD
    raw=load('reports/几何记录/west_audit.json')
    audit=load('reports/西门场地实模复核.json')['路面标线与排水件']
    shapes=[]
    for label,row in raw['标线网格'].items():
        xy=np.array(row['xy'])
        top=sh.coverage_union_all(sh.polygons(xy[np.array(row['tris'])]))
        for i,p in enumerate(sorted(sh.get_parts(top),key=lambda x:x.bounds),1):
            shapes.append((p,{'对象':'SM_'+label,'组内序号':i,'类型':label.split('｜')[-1],
                '名称':label.replace('｜',' · ')+' '+str(i),'标线相对Z_m':LEVEL,
                '线色':'黄' if COLORS[label]=='warningPaint' else '白',
                '面积_m2':round(p.area,8),'周长_m':round(p.length,6),'内孔数':len(p.interiors)}))
    pads=[]
    counts=Counter()
    for q,t in zip(raw['路面附属']['底面'],audit['部件逐项'],strict=True):
        xy=np.asarray(q['底面XYZ_m'])[:,:2]
        outline=sh.Polygon(xy)
        name=q['对象']
        counts[name]+=1
        a,b=np.ptp(xy,axis=0)
        if not t['通过'] or t['对象']!=name:raise ValueError(name)
        kind='井盖' if name==COVER else ('道钉' if name==STUD else name.split('｜')[-1])
        pads.append((outline,{'对象':'SM_'+name,'组内序号':counts[name],'类型':kind,
            '名称':name.replace('｜',' · ')+' '+str(counts[name]),'支承面':q['地表'],
            '底面相对Z_m':t['中心XYZ_m'][2],'底面面积_m2':round(outline.area,8),
            '底面X跨度_m':round(float(a),5),'底面Y跨度_m':round(float(b),5),
            '最大贴合差_mm':t['最大贴合差_mm'],'标线净距_m':t['标线净距_m']}))
    # The district outside the detailed frame remains display-only.
    lines=np.array([g for g,_ in shapes],dtype=object)
    units=np.array([g for g,_ in pads],dtype=object)
    distances=sh.distance(units[:,None],lines[None,:])
    for i,(pad,t) in enumerate(pads):
        j=int(distances[i].argmin())
        if abs(distances[i,j]-t['标线净距_m'])>.000001:raise ValueError(t)
        t['最近标线号']='m'+str(j+1)
        t['净距端点XY_m']=np.round(sh.get_coordinates(sh.shortest_line(pad,lines[j])),8).tolist()
    for j,(line,t) in enumerate(shapes):
        i=int(distances[:,j].argmin())
        t['最近部件号']='u'+str(i+1)
        t['部件净距_m']=round(float(distances[i,j]),6)
        t['净距端点XY_m']=np.round(sh.get_coordinates(sh.shortest_line(line,units[i])),8).tolist()
    yield '道路标线',shapes
    yield '路面部件',pads


def transform(geoms,fn):
    return sh.transform(geoms,lambda coords:np.column_stack(fn(coords[:,0],coords[:,1])))


def write_layer(name,records):
    if not records:raise ValueError('图层为空 '+name)
    geoms,tags=zip(*records)
    data=sh.orient_polygons(np.asarray(geoms,dtype=object))
    if not sh.is_valid(data).all() or sh.is_empty(data).any():raise ValueError(name)
    mapped=transform(data,lambda x,y:TO_GEO.transform(*projected(x,y)))
    # Keep 12 decimals to maintain topological relationships of narrow dividers.
    # The precision of the references is much lower than this storage precision.
    mapped=sh.transform(mapped,lambda a:a.round(12))
    if not sh.is_valid(mapped).all():raise ValueError('重投影 '+name)
    payload={'type':'FeatureCollection','name':name,'attribution':SOURCE,
             'description':f'{VERSION} · 湖南生物机电职业技术学院东湖校区室外模型 · WGS 84 经纬度，仅供参考。高度属性为工程相对值。',
             'features':[{'type':'Feature','id':index,'properties':p,'geometry':mapping(g)}
                          for index,(p,g)in enumerate(zip(tags,mapped),1)]}
    path=OUTPUT/(name+'.geojson')
    path.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n','utf8')
    parsed=json.loads(path.read_bytes())['features']
    recovered=np.asarray([shape(row['geometry'])for row in parsed],dtype=object)
    if len(recovered)!=len(tags) or not sh.is_valid(recovered).all():raise ValueError(name)
    again=transform(recovered,lambda lon,lat:local(*FROM_GEO.transform(lon,lat)))
    a,b=sh.get_coordinates(data),sh.get_coordinates(again)
    if a.shape!=b.shape:raise ValueError('顶点计数 '+name)
    err=float(np.linalg.norm(a-b,axis=1).max())
    if err>.000001:raise ValueError('工程平面回转偏差 '+name)
    return {'文件':path.relative_to(ROOT).as_posix(),'SHA256':digest(path),'要素数':len(parsed),
            '几何类型':dict(Counter(g.geom_type for g in recovered)),
            '坐标对数':len(a),'最大回转差_mm':round(err*1000,8)}


def run():
    OUTPUT.mkdir(exist_ok=True)
    for name in ('data/campus.geojson','reports/几何记录/placements.json'):
        inputs[name]=digest(ROOT/name)
    source=json.loads((R/'check_final.json').read_bytes())
    planting=json.loads((R/'植被承托与净空.json').read_bytes())
    if planting['存档SHA256']!=source['重开存档SHA256']:raise ValueError('请先核查完整场景')
    report={'版本':VERSION,'存档SHA256':source['重开存档SHA256'],'图层':{},'输入SHA256':inputs,
            '坐标':'二维 WGS 84，经度在前。先逆转校园局部旋转并恢复 UTM 49N 坐标，再转经纬度。Z 单列属性，仅表示模型相对高度。按输出文件实际坐标逐点逆算。回转差只表示数值转换误差。',
            '范围':'楼栋、铺装、设施与乔灌木取自完整存档回读。设施按底座或支脚外接框中心计，非独立设施总数。校界、景观湖、具名路轴和草坡等高线来自对应建模输入，其中草坡 TIN 顶点已与存档核对。草坡为展示推估，未统一高程基准。'}
    from plan_contacts import verify
    checked=dict(get_layers())
    report['分层交叉检查']=verify(checked,load('reports/几何记录/paved.json'),source['致美楼首层墙角_m'],
                                   source['阳光服务大厅'],load('reports/实体尺寸复核.json')['西看台'])
    for name,features in checked.items():
        report['图层'][name]=write_layer(name,features)
        if name=='乔灌木':
            report['按原点分区']={kind:dict(Counter('界内或界上' if tags['校界内'] else '界外'
                        for _,tags in features if tags['类型']==kind)) for kind in ('乔木','灌木')}
    expected={'楼栋轮廓':67,'具名道路':5,'乔灌木':planting['承托']['检查株数'],
              '道路标线':790,'路面部件':104}
    for k,v in expected.items():
        if report['图层'][k]['要素数']!=v:raise ValueError(k)
    report['回转最大差_mm']=max(r['最大回转差_mm'] for r in report['图层'].values())
    (R/'地理图层复核.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n','utf8')
    print('GIS',{k:v['要素数'] for k,v in report['图层'].items()},report['按原点分区'],report['回转最大差_mm'])


if __name__=='__main__':run()
