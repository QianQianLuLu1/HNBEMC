"""Read-back of paint, drainage and contact surfaces from the saved file."""
from pathlib import Path
from collections import Counter
from itertools import combinations
from math import dist
import json
from road_fittings import UNITS,COVER,STUD
from road_paint import OUTER,FAR_LEVEL
ROOT=Path(__file__).resolve().parents[1]

def read(path):
    return json.loads((ROOT/path).read_bytes())

def inspect(compare,Part):
    from street_audit import ground
    from road_frame import NAMES,GROUND_Z
    from avenue_paint import COLORS
    import numpy as np
    rows=[]
    centres=[]
    design=read('data/grounds.json')['road_fittings']
    for k in UNITS:
        source=Part(k)
        mesh=source.ob.data
        assert not source.ob.hide_render
        sides=32 if k==COVER else (12 if k==STUD else 4)
        bases=[]
        for f in mesh.polygons:
            if f.normal.z>-.9999 or len(f.vertices)!=sides:continue
            pts=np.array([source.points[i]for i in f.vertices])
            w,h,z=np.ptp(pts,axis=0)
            # The lower tray, not the ribs on the tray, bears on the asphalt.
            if min(w,h)<.093:continue
            assert z<.00001
            bases.append(pts)
        compare(k+'实模底面数量',[len(bases)],[len(design[k])],'件',0)
        offset=[]
        for x,y,z,tag in design[k]:
            i=min(range(len(bases)),key=lambda j:dist(bases[j].mean(axis=0),(x,y,z)))
            pts=bases.pop(i)
            centre=pts.mean(axis=0)
            offset.append(dist(centre,(x,y,z)))
            centres.append([*centre[:2],*np.ptp(pts[:,:2],axis=0)])
            rows.append({'对象':k,'地表':tag,'底面XYZ_m':np.round(pts,8).tolist()})
        compare(k+'底心偏差上限',[max(offset)],[0.],eps=.00005)
    # Adjacent pavement measurements include the separate gate stones and
    # sports plaza slabs, not just the seven base pavement categories.
    tops=ground(centres,('校园地块','道路','路缘石','人行道','修业大道｜人行道砖',
        '老教学区｜分区前坪','东广场｜分区石铺','东广场｜南北横向通道与两端顺坡',
        '东门｜四色石铺及弧形嵌带','致美楼｜北广场混凝土接缝与两侧转角绿地',
        '东直道｜树池、灰绿拼砖与导水沟','西看台外｜宿舍路停车带和路沿',*COLORS))
    obj=Part(OUTER)
    compare('远景标线标高',obj.extent()[2],[FAR_LEVEL,FAR_LEVEL])
    ink={'xy':[[round(v.x,3),round(v.y,3)]for v in obj.points],
         'tris':[list(f.vertices)for f in obj.ob.data.polygons]}
    layers={}
    for k,name in NAMES.items():
        scene=Part(name)
        assert not scene.ob.hide_render
        compare(name+'存档标高',scene.extent()[2],[GROUND_Z[k],GROUND_Z[k]],eps=.00001)
        layers[k]={'xyz':[list(p)for p in scene.points],
                   'tris':[list(f.vertices)for f in scene.ob.data.polygons]}
    return {'底面':rows,'邻近顶面':tops,'远景标线':ink,
            '远景铺装':layers}


def verify(data,shapes,surfaces):
    import numpy as np
    import shapely as sh
    from verify_surfaces import metric
    from street_support import bearing_test
    from road_sheet import prior
    from avenue_paint import PATH
    road=surfaces['asphalt']
    raw=data['路面附属']
    previous=prior()[-1]
    design=json.loads(PATH.read_bytes())
    from road_frame import compare,GROUND_Z
    district=read('data/district.json')
    outer=district['paint']
    far={};measured={};profile={}
    def mesh_shape(pts,faces):
        triangles=sh.polygons(pts[np.array(faces)])
        assert sh.coverage_is_valid(triangles) and sh.is_valid(triangles).all()
        return sh.coverage_union_all(triangles)
    for k,mesh in raw['远景铺装'].items():
        v=np.array(mesh['xyz'])
        source=district['surfaces'][k]
        assert mesh['tris']==source['faces'] and np.array_equal(v[:,:2].round(3),source['points'])
        assert np.max(abs(v[:,2]-GROUND_Z[k]))<.00001
        far[k]=mesh_shape(v[:,:2].round(3),mesh['tris'])
        measured[k]=mesh_shape(v[:,:2],mesh['tris'])
        profile[k]=metric((v[np.array(mesh['tris']),:2]*1000).tolist())
        assert profile[k]['最短高_mm']>2 and profile[k]['最大长高比']<1000,(k,profile[k])
    from plan_contacts import surfaces as raw_top
    high,_=raw_top(read('reports/几何记录/paved.json'))
    site=read('data/site.json')
    join=compare(site,high,measured)
    join['毫米网格接缝']=compare(site,surfaces,far)
    join['远景顶面']=profile
    join['原底图与狭缝']=district['frame_history']
    properties={}
    for k,r in {**data['标线网格'],OUTER:raw['远景标线']}.items():
        spec=outer if k==OUTER else design[k]
        assert r['xy']==spec['points'] and r['tris']==spec['faces'],k
        t=np.array(r['xy'])[np.array(r['tris'])]
        prop=metric((t*1000).tolist())
        assert prop['最短高_mm']>2 and prop['最大长高比']<=1000,(k,prop)
        if k==OUTER:
            asphalt=far['asphalt']
            tris=sh.polygons(t)
            assert sh.coverage_is_valid(tris)
            ink=sh.coverage_union_all(tris)
        else:
            asphalt=road
            ink=shapes[k]
        assert asphalt.covers(ink),(k,ink.difference(asphalt).area)
        assert abs(ink.area-spec['area'])<.000005
        properties[k]={**prop,'面积_m2':round(ink.area,6),'距沥青外沿_m':round(asphalt.boundary.distance(ink),6),
                       '沥青外_m2':round(ink.difference(asphalt).area,8)}
    # All paint groups are internally disjoint by the triangle coverage tests.
    # Also check the cross-group overlap on XY, including the district frame.
    total=sh.union_all([*shapes.values(),ink])
    overlap=sum(p.area for p in [*shapes.values(),ink])-total.area
    assert abs(overlap)<.000001,overlap
    # A single coplanar carrier may use two stone inlay materials at
    # the east gate. Still require a single actual supporting object.
    test,_=bearing_test(raw['邻近顶面'],single_material=False)
    attachments=[];outlines=[]
    for entry in raw['底面']:
        k=entry['对象']
        pts=np.array(entry['底面XYZ_m'])
        xy=pts[:,:2]
        assert np.ptp(pts[:,2])<.00001
        poly=sh.Polygon(xy)
        check=test(xy,pts[0,2])
        gap=poly.distance(total)
        assert check['通过'] and gap>.02,(k,entry['地表'],xy.mean(axis=0),check,gap)
        assert entry['地表']!='沥青' or (road.covers(poly)and check['承托面'][0][0]=='SM_道路')
        attachments.append({'对象':k,'中心XYZ_m':np.round(pts.mean(axis=0),6).tolist(),
                            '标线净距_m':round(gap,6),**check})
        outlines.append(poly)
    nearest=min(a.distance(b) for a,b in combinations(outlines,2))
    assert nearest>.06
    count=Counter(q['对象']for q in attachments)
    assert [count[k]for k in UNITS]==[14,36,23,13,4,14]
    return {'原分段标线':previous,'两区接缝':join,'新路侧四组面数':sum(properties[k]['三角数']for k in list(design)[5:]),
            '逐组':properties,'标线总面积_m2':round(total.area,6),'整组重复覆盖_m2':round(max(0.,overlap),7),
            '部件数':dict(count),'底面数':len(attachments),'最小标线净距_m':min(q['标线净距_m']for q in attachments),
            '部件间最小净距_m':round(nearest,6),'部件逐项':attachments,
            '说明':'按存档毫米坐标复核平面标线。校外远景单独匹配外景路面。旧分段取自本版修正前的内部存档顶面，与当时的沥青和路缘对照，含田径场两侧、立达楼环道、求善路、求真路和近郊干道，对应新路侧四组，不含远景。重复覆盖按投影面积之和减去并集。另按存档三维顶点复核雨水口、篦子、井盖、道钉的底面。仅检列明的图层，未覆盖其他停车场及场地局部画线。标线、五金和间距均为展示推估，不用于交通及市政工程设计。','通过':True}
