"""West-gate as-built mesh checks in two steps (Blender then GEOS)."""
import json
from math import dist
from pathlib import Path
from gate_stations import (world,local,GROUND,WALK,SCALE,LOCAL_X,AXIS_X,AXIS_Y,
    SOUTH_PYLON,NORTH_PYLON,BOLLARDS,FOLDS,CHECKPOINTS,BOX_X,CREST_Z)
ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'reports/几何记录/west_audit.json'

def measure(compare,Part):
    def part(name):return Part('西门｜'+name)
    def pairs(points):return [[round(float(x),5)for x in p[:2]] for p in points]
    def ring(p):
        return list(dict.fromkeys(tuple(q) for q in pairs(p)))
    def bases(obj,level):
        return ring(v for v in obj.points if abs(v.z-level)<.0001)
    def measure_unit(obj,level,label,under=9.):
        compare('西门'+label+'落地高程',[obj.extent()[2][0]],[level])
        return {'底部':bases(obj,level),'外沿':ring(v for v in obj.points if v.z<under),'基面_m':level}
    def mid(points):return tuple((min(axis)+max(axis))/2 for axis in zip(*points))
    def rectangle(obj):
        pts=[local(p) for p in obj.points]
        return [max(c)-min(c) for c in zip(*pts)]
    data={};posts=[]
    main=part('老校门、门楼与门房')
    material=main.ob.data.materials.find('MAT_westBack')
    lintel=[local(main.points[i])for f in main.ob.data.polygons if f.material_index==material
            for i in f.vertices if abs(main.points[i].z-5.315)<.0001]
    compare('西门门额主体长度和宽度',[v*SCALE for v in (max(c)-min(c) for c in zip(*lintel))][:2],[3.25*SCALE,24.88*SCALE])
    for side,y in zip(('南','北'),(SOUTH_PYLON,NORTH_PYLON)):
        p=part(side+'侧细柱与石座')
        r=measure_unit(p,GROUND,side+'侧细柱')
        xy=mid(r['底部'])
        compare('西门'+side+'柱基座平面中心',xy,world((LOCAL_X,y)))
        compare('西门'+side+'柱截面与高度',rectangle(p),[2.53,.958,5.173-GROUND])
        posts.append(xy);data[side+'柱']=r
    compare('西门双柱连线中点与门线节点',mid(posts),[AXIS_X,AXIS_Y])
    compare('西门柱距',[dist(*posts)],[(NORTH_PYLON-SOUTH_PYLON)*SCALE])
    disk=part('校徽圆盘')
    compare('西门圆徽水平、竖直直径及中心高程',
            [rectangle(disk)[1]*SCALE,rectangle(disk)[2],sum(disk.extent()[2])/2],
            [1.224*SCALE,1.224*SCALE,CREST_Z])
    for j,y in enumerate(CHECKPOINTS,1):
        key='闸机 '+str(j)
        p=part(key)
        r=measure_unit(p,GROUND,key)
        compare('西门'+key+'的底座中心',mid(r['底部']),world((BOX_X,y)))
        data[key]=r
    for a,b,name in FOLDS:
        k=name+'侧不锈钢伸缩门'
        p=part(k)
        data[k]=measure_unit(p,GROUND,k)
        compare('西门'+name+'伸缩门含导轨局部跨度',[rectangle(p)[1]],[b-a+.129+.103])
    data['立杆']=measure_unit(part('道闸立杆'),GROUND,'道闸立杆')
    data['南侧门房']=measure_unit(part('南侧门房、门洞与内墙'),WALK,'南侧门房')
    data['北侧柱座']=measure_unit(part('北侧门柱与石座'),WALK,'北侧柱座')
    room=part('北门房和道闸')
    data['北侧门房']=measure_unit(room,WALK,'北侧门房',3.49)
    # The roof has two stacked courses, both notched around the pillar.
    roofs=[]
    for mat,h in [('westStone',4.38),('metal',4.52)]:
        slot=room.ob.data.materials.find('MAT_'+mat)
        faces=[[room.points[i]for i in f.vertices]for f in room.ob.data.polygons if f.material_index==slot]
        roofs.append([pairs(f) for f in faces if all(abs(v.z-h)<.0001 for v in f)])
        assert roofs[-1]
    top=part('车道外侧警示短柱')
    roots=[p for p,s in top.horizontal('steel',16) if abs(p[2]-WALK)<.0001]
    compare('西门车道边缘短柱数量',[len(roots)],[len(BOLLARDS)],'个',0)
    compare('西门十个警示短柱原点误差',[max(min(dist(p[:2],q)for p in roots)for q in BOLLARDS)],[0])
    for i,p in enumerate(roots):
        v=ring(q for q in top.points if abs(q.z-WALK)<.0001 and dist(q[:2],p[:2])<.2)
        assert len(v)==16
        data['警示短柱 '+str(i+1)]={'底部':v,'外沿':v,'基面_m':WALK}
    from avenue_paint import COLORS,LEVEL
    stripes={}
    for name in COLORS:
        obj=Part(name)
        compare(name+'标线层标高',obj.extent()[2],[LEVEL,LEVEL])
        stripes[name]={'xy':[[round(v.x,3),round(v.y,3)]for v in obj.points],
                       'tris':[list(f.vertices) for f in obj.ob.data.polygons]}
    mark=part('网状禁停标线')
    deck=Part('东湖公园｜桥头步道与广场')
    profiles=[]
    for mat in ('parkApron','parkCross'):
        slot=deck.ob.data.materials.find('MAT_'+mat)
        cap=[]
        for f in deck.ob.data.polygons:
            if f.material_index!=slot:continue
            p=[deck.points[i]for i in f.vertices]
            if len(p)==3 and min(q.z for q in p)>.039:cap.append(pairs(p))
        assert cap
        profiles.extend(cap)
    import road_check
    record={'立面与底座':data,'柱脚轴距_m':round(dist(*posts),6),'柱轴中点':mid(posts),
       '路面附属':road_check.inspect(compare,Part),
       '北门房檐口':roofs,'桥头面':profiles,'标线':ring(mark.points),'标线网格':stripes}
    PATH.write_text(json.dumps(record,ensure_ascii=False,separators=(',',':')),'utf8')
    return {'双柱轴距_m':record['柱脚轴距_m'],'设施与构件':len(data)}

def verify(surfaces):
    import shapely as sh
    from itertools import combinations
    data=json.loads(PATH.read_text('utf8'))
    entries=data['立面与底座']
    hull=lambda pts:sh.MultiPoint(pts).convex_hull
    # Do not fill the re-entrant roof notch in this test.
    solids={k:hull(q['外沿'])for k,q in entries.items()}
    boots={k:hull(q['底部'])for k,q in entries.items()}
    assert all(p.area>.003 for p in boots.values())
    for k,q in entries.items():
        s=surfaces['walk' if q['基面_m']==WALK else 'asphalt']
        assert s.buffer(.001).covers(boots[k]),(k,boots[k].difference(s).area)
    widths=sorted((a.distance(b),u,v)for (u,a),(v,b) in combinations(solids.items(),2))
    d,u,v=widths[0]
    assert d>.005,(d,u,v)
    def nearest(filter1,filter2):
        return round(min(w for w,a,b in widths if (filter1 in a and filter2 in b)or(filter1 in b and filter2 in a)),5)
    piers=solids['北侧柱座']
    stem=sh.Polygon([world((LOCAL_X+dx,72.81+dy)) for dx,dy in
                   ((-1.387,-1.032),(1.387,-1.032),(1.387,1.032),(-1.387,1.032))])
    gap=[sh.union_all([sh.Polygon(face)for face in roof]).distance(stem)for roof in data['北门房檐口']]
    assert min(gap)>.01 and piers.covers(stem)
    plate=sh.union_all([sh.Polygon(f)for f in data['桥头面']])
    # Match the millimetre road nodes to avoid false overlaps from a
    # fourth-decimal difference in the original surveyed line.
    snapped=sh.set_precision(plate,.001)
    overlap={key:round(snapped.intersection(sh.set_precision(v,.001)).area,6)for key,v in surfaces.items()}
    assert sum(overlap.values())<.02,overlap
    marked=hull(data['标线'])
    area=marked.difference(surfaces['asphalt']).area
    assert area<.001,area
    guards=sh.union_all([v for k,v in solids.items()if '警示短柱' in k])
    offset=guards.distance(surfaces['asphalt'])
    assert offset>.25
    import numpy as np
    from avenue_paint import PATH as MARKS
    marks=json.loads(MARKS.read_text('utf8'))
    areas={};fills=[]
    assert marks.keys()==data['标线网格'].keys()
    for label,shape in data['标线网格'].items():
        tri=sh.polygons(np.array(shape['xy'])[np.array(shape['tris'])])
        assert sh.coverage_is_valid(tri)
        surface=sh.coverage_union_all(tri)
        assert abs(surface.area-marks[label]['area'])<.0002
        assert surfaces['asphalt'].covers(surface)
        if '斑马线' in label:assert len(sh.get_parts(surface))==30
        areas[label]=round(surface.area,6)
        fills.append(surface)
    spacing=min(a.distance(b)for a,b in combinations(fills,2))
    assert spacing>.003
    report={'柱轴中点':data['柱轴中点'],'双柱轴距_m':data['柱脚轴距_m'],'落地构件数':len(boots),
        '九组标线面积_m2':areas,'不同组标线间最小距离_m':round(spacing,6),'支承面外底座数':0,'最小水平净距_m':[u,v,round(d,5)],'闸机与柱最小间距_m':nearest('闸机','柱'),
        '闸机与伸缩门最小间距_m':nearest('闸机','伸缩门'),'柱与伸缩门最小间距_m':nearest('柱','伸缩门'),
        '两道屋檐凹口距柱身_m':[round(v,5)for v in gap],
        '短柱距车道_m':round(offset,5),'标线在车道外_m2':round(area,7),
        '桥头两色铺装覆盖_m2':round(plate.area,5),'桥头铺装与七分区交叠_m2':overlap,
        '说明':'逐件读取已存档的裸网格，测水平外包凸壳间距。底部按标高切片，核对步道或沥青支承。'
               '北门房主体取檐下 3.49 m 以下外包，另以两层屋檐的实模顶面和柱身设计包络核对凹口。'
               '标线按外包，桥头顶面以 1 mm 网格匹配七分区。距离用于工程自检，不能代表通行规范或实测精度。','通过':True}
    from road_check import verify as road_details
    report['路面标线与排水件']=road_details(data,dict(zip(marks,fills,strict=True)),surfaces)
    (ROOT/'reports/西门场地实模复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    return report
