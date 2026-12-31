"""Partition hardscape in plan before triangulation. All positions are metres.
Only a single finished surface is exported at any XY position. An exposed
step connects adjacent finishes at their shared, noded edge. The underlying
GIS masks are kept separately for site planning and the planting exclusions.
"""
from pathlib import Path
import json
from collections import defaultdict
from itertools import combinations
from site_sections import (PLAZA_LEFT as LEFT,PLAZA_RIGHT as RIGHT,PLAZA_SOUTH as SOUTH,
   PLAZA_NORTH as NORTH,PLAZA_GRADE,COURT_TURN,GATE_X,GATE_FLOOR)
ROOT=Path(__file__).resolve().parents[1]
LEVELS={'roadedge':.102,'asphalt':.042,'pondwalk':.033,'walk':.029,'east':GATE_FLOOR,'avenue':.083,'apron':.072}
LABELS={'roadedge':'路缘石','asphalt':'道路','pondwalk':'环水步道','walk':'人行道','east':'东广场｜分区石铺','avenue':'修业大道｜人行道砖','apron':'老教学区｜分区前坪'}
MATERIAL={'roadedge':'curb','asphalt':'asphalt','pondwalk':'tile','walk':'pave','east':'pave','avenue':'sidewalk','apron':'sidewalk'}
def poly(p):
    from shapely.geometry import Polygon
    return Polygon(p['points'],p.get('holes',[]))

def metric(layers,site,buildings):
    import shapely as sh
    def layer(k):return sh.union_all([poly(p) for p in layers[k]])
    road,kerb,walk,pond=map(layer,('asphalt','roadedge','walkFinal','pondwalk'))
    bld=sh.union_all(list(map(poly,buildings)))
    bend=sh.LineString(COURT_TURN)
    named={}
    for w in site['ways']:
        if not w.get('name'):continue
        line=sh.LineString(w['points']).intersection(poly(site['boundary']))
        if line.length<1 or w['kind'] in ('cycleway','footway','pedestrian'):continue
        named[str(w['id'])]={'路名':w['name'],'校内中心线_m':round(line.length,3),
                           '落在车道外_m':round(line.difference(road).length,4)}
    def connected_disk(point_a,point_b):
        # Maximum disk diameter whose eroded asphalt still connects both
        # cross sections. Restrict the test to the corner, preventing detours.
        from shapely import Point,box
        local=road.intersection(box(-127,-19,-94,3.25))
        a,b=Point(point_a),Point(point_b)
        lo,hi=0.,3.
        for _ in range(18):
            r=(lo+hi)/2
            ok=any(h.covers(a) and h.covers(b) for h in sh.get_parts(local.buffer(-r,quad_segs=18)))
            if ok:lo=r
            else:hi=r
        return round(2*lo,3)
    return {'场地底图重叠_m2':{'沥青与步道':round(road.intersection(walk).area,3),
          '路缘与沥青':round(road.intersection(kerb).area,3),'环水与其他步道':round(walk.intersection(pond).area,3)},
          '球场西南转角局部连通直径_m':connected_disk(COURT_TURN[0],COURT_TURN[-1]),
          '新弯道轴线两侧可容纳的最小半径_m':round(bend.distance(road.boundary) if road.covers(bend) else 0.,3),
          '校内有名称道路':named,'道路压入建筑基底_m2':round(road.intersection(bld).area,5),
          '路面分区数_含外围':len(sh.get_parts(road))}

def partition(masks,stage):
    import shapely as sh
    import numpy as np
    # The higher priority pavement wins. Clipping after line noding keeps
    # both sides of a kerb on the exact same vertices. Use a 1 mm snap grid.
    grid=.001
    masks={k:sh.set_precision(v,grid) for k,v in masks.items()}
    import xin_court
    # Keep the two breaks in the grade as constrained edges.
    boundary=sh.union_all([m.boundary for m in masks.values()]+xin_court.sections(),grid_size=grid)
    regions=sh.get_parts(sh.polygonize(sh.get_parts(boundary)))
    interiors=sh.point_on_surface(sh.set_precision(regions,0.))
    available=np.ones(len(regions),dtype=bool)
    rings={}
    ordered=['void','roadedge','asphalt','east','avenue','apron','pondwalk','walk']
    for k in ordered:
        geom=masks[k]
        sh.prepare(geom)
        taken=available & sh.contains(geom,interiors)
        available &= ~taken
        if k!='void':rings[k]=regions[taken]
    # A few independent mask outlines can still enclose slivers at a
    # material change. Reuse the neighbouring finish sharing the longest
    # edge, but retain the same noded faces so no paving is lost.
    panels=sh.get_parts(sh.coverage_union_all(rings['walk']))
    # Allow one extra grid step beyond the 22 mm verification threshold.
    thin=panels[sh.is_empty(sh.buffer(panels,-.023,quad_segs=6))]
    original=sh.STRtree(rings['walk'])
    contacts={k:sh.coverage_union_all(v).boundary for k,v in rings.items()if k!='walk'}
    prior=rings['walk'];keep=np.ones(len(prior),bool)
    fixes=[]
    for p in thin:
        edges_m={k:p.boundary.intersection(v).length for k,v in contacts.items()}
        k=max(edges_m,key=edges_m.get)
        if edges_m[k]<.001:continue
        ids=original.query(p,predicate='covers')
        assert ids.size and abs(p.area-sum(sh.area(prior[ids])))<.00005
        rings[k]=np.concatenate([rings[k],prior[ids]])
        keep[ids]=False
        fixes.append({'外包_m':list(p.bounds),'归入':LABELS[k],'面积_m2':round(p.area,7)})
    rings['walk']=prior[keep]
    # Remove redundant faces inside adjacent areas of the same finish.
    # Simplify shared seams together, never change the outside boundary
    # or the approach to the steps. Explicitly verify the finished area.
    names=[k for k in rings if k!='apron']
    raw=[sh.coverage_union_all(rings[k]) for k in names]
    cleaned=sh.coverage_simplify(raw,.003,simplify_boundary=False)
    assert sh.coverage_is_valid(cleaned)
    assert sh.coverage_union_all(cleaned).equals(sh.coverage_union_all(raw))
    changes={LABELS[k]:round(a.symmetric_difference(b).area,8)
             for k,a,b in zip(names,raw,cleaned)}
    assert sum(changes.values())<.001
    rings.update({k:sh.get_parts(geom) for k,geom in zip(names,cleaned)})
    from paving_quality import condition
    rings,mesh,quality=condition(rings,stage,masks['void'])
    sheets={};edges=defaultdict(list)
    for k,faces in rings.items():
        pts=mesh[k]
        a=pts[:,1]-pts[:,0];b=pts[:,2]-pts[:,0]
        twice=a[:,0]*b[:,1]-a[:,1]*b[:,0]
        assert np.all(twice!=0),(k,'degenerate triangle')
        pts[twice<0]=pts[twice<0][:,::-1,:]
        points,idx=np.unique(pts.reshape(-1,2),axis=0,return_inverse=True)
        coords=list(map(tuple,points.tolist()))
        triangles=idx.reshape(-1,3).tolist()
        sheet=dict(vertices=[[x/1000,y/1000,LEVELS[k]] for x,y in coords],faces=triangles,walls=[])
        if k=='apron':
            for q in sheet['vertices']:q[2]=xin_court.grade(*q[:2])
        sheets[k]=sheet
        assert abs(sum(sh.area(faces))-abs(twice).sum()/2.e6)<.0001,k
        for a,b,c in triangles:
            for i,j in ((a,b),(b,c),(c,a)):
                key=tuple(sorted([coords[i],coords[j]]))
                edges[key].append((k,i,j))
    joins=0;ground=0;level_join=0.
    for key,instances in edges.items():
        assert len(instances)<=2,key
        if len(instances)==2 and instances[0][0]==instances[1][0]:continue
        k,i,j=max(instances,key=lambda t:LEVELS[t[0]])
        if len(instances)>1:
            other,a,b=min(instances,key=lambda t:LEVELS[t[0]])
            low=[sheets[other]['vertices'][q][2]for q in (a,b)]
            high=[sheets[k]['vertices'][q][2]for q in (i,j)]
            assert low[0]==low[1] and min(high)>=low[0],(key,other,k,low,high)
            bottom=low[0];joins+=1
            if max(high)==bottom:
                assert (k,other)==('apron','asphalt')
                from math import dist
                level_join+=dist(*key)*.001
                continue
            assert min(high)>bottom,(k,other,key)
        else:
            bottom=-.025;ground+=1
        sheet=sheets[k]
        sheet['walls'].append([i,j,bottom])
    checks={}
    for k in sheets:
        checks[LABELS[k]]={'顶面三角数':len(sheets[k]['faces']),'立边数':len(sheets[k]['walls']),
          '面积_m2':round(float(sum(sh.area(rings[k]))),4)}
    # Verify disjoint footprints and coverage with the resulting polygons.
    united={k:sh.union_all(v,grid_size=grid) for k,v in rings.items()}
    expected=sh.union_all([masks[k] for k in sheets],grid_size=grid).difference(masks['void'])
    delta=sh.union_all(list(united.values()),grid_size=grid).symmetric_difference(expected).area
    overlap=sum(united[k].intersection(united[o]).area for k,o in combinations(united,2))
    assert overlap<.005 and delta<.2,(overlap,delta)
    return sheets,{'铺装':checks,'细面处理':quality,'材质交界缝合段':joins,'外缘段':ground,
         '分区覆盖对称差_m2':round(delta,6),'分区交叠_m2':round(overlap,6),
         '知新楼前坪平接沥青_m':round(level_join,6),'共边简化分区对称差_m2':changes,
         '合并细碎孤岛':fixes,'内缩22毫米即空的独立步道余片':sum(p.buffer(-.022).is_empty for p in sh.get_parts(united['walk']))}

def prepare(layers,site,buildings):
    import shapely as sh
    def layer(k):return sh.union_all(list(map(poly,layers[k])))
    gap=sh.box(LEFT,SOUTH,RIGHT,NORTH)
    bld=sh.union_all(list(map(poly,buildings)))
    # Open the curb returns at the two ends of the shared forecourt.
    masks={k:layer(k)for k in ('asphalt','roadedge','pondwalk')}
    plan=json.loads((ROOT/'data/east_plan.json').read_text('utf8'))
    from pond_garden import square,plaza_polygons
    terraces=sh.union_all([sh.box(*r) for k,r in {**plan['decks'],**plaza_polygons(plan)}.items()if k!='树池']+
           [sh.box(*square(p))for p in plan['garden']['环路树池']]+
           [sh.box(x-.708,-97.245,x+.708,-96.399)for x in range(213,230,3)])
    # All three stages build the gate apron separately (inlaid stone in
    # detail/final). Remove the hidden walk and kerb from this same rectangle.
    from site_sections import GATE_SOUTH,GATE_NORTH,GATE_END
    entrance=sh.box(GATE_X,GATE_SOUTH,GATE_END,GATE_NORTH)
    assert masks['asphalt'].intersection(entrance).area<.00001
    masks['void']=sh.union_all([gap,bld,terraces,sh.box(*plan['site']['楼梯间']),entrance])
    masks['east']=sh.box(118.75,30,GATE_X,94)
    from site_sections import OLD_APPROACHES
    # The independent metre-long sidewalk blocks once bridged both
    # approach streets. Move these into the same street partition.
    bands=[]
    for sign in (-1,1):
        for a,b in ((-349.5,-277.5),(-268.5,-170.5)):
            def y(x,d):
                center=63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
                return center+sign*d
            bands.append(sh.Polygon([(a,y(a,4.955)),(b,y(b,4.955)),(b,y(b,8.865)),(a,y(a,8.865))]))
    masks['avenue']=sh.union_all(bands)
    aprons=[sh.box(x+sign*(w/2+4.518)-4.4735,y-d+.063,x+sign*(w/2+4.518)+4.4735,y-2.509)
            for x,y,w,d in OLD_APPROACHES for sign in (-1,1)]
    masks['apron']=sh.union_all(aprons)
    import xin_court
    court=xin_court.include(masks,buildings,layer('walkFinal'))
    reports={}
    from gate_stations import BRIDGE_APRON,BRIDGE_CROSS
    park=sh.union_all([sh.Polygon(r)for r in (BRIDGE_APRON,BRIDGE_CROSS)])
    # Keep the 12 mm joints between adjacent seating blocks clear.
    # The void ends at the outside of each bank, well short of the kerb.
    import stand_sections
    bases=[sh.box(*r)for r in stand_sections.masks()]
    reserve=sh.union_all(bases[:3]+[sh.union_all(bases[i:i+4]).envelope for i in (3,7)])
    assert reserve.distance(masks['roadedge'])>.29 and reserve.distance(masks['asphalt'])>.48
    openings=masks['void'].union(reserve)
    for stage in ('Stage','Final'):
        masks['void']=openings.union(park) if stage=='Final' else openings
        masks['walk']=layer('walk'+stage)
        from road_frame import trim
        trim(masks)
        cut=masks['walk'].intersection(reserve)
        if stage=='Final':
            import planting
            root_record=planting.prepare(masks)
        sheets,audit=partition(masks,stage)
        if stage=='Final':audit['植床与根部开口']=root_record
        audit['西看台']={'基座与楼梯及坐席底部_剔除步道_m2':round(cut.intersection(sh.union_all(bases)).area,6),
                        '含同侧坐席伸缩缝_剔除步道_m2':round(cut.area,6),
                        '预留范围与路缘净距_m':round(reserve.distance(masks['roadedge']),6)}
        audit['东门前坪另铺_剔除底图交叠_m2']={LABELS[k]:round(masks[k].intersection(entrance).area,5)
                                              for k in ('walk','roadedge','asphalt')}
        if stage=='Final':
            audit['西门桥头独立铺装_剔除交叠_m2']={LABELS[k]:round(masks[k].intersection(park).area,5)
                                               for k in ('walk','roadedge','asphalt')}
        reports[stage]=audit
        (ROOT/'data'/('hardscape'+stage+'.json')).write_text(json.dumps(sheets,separators=(',',':')),'utf8')
    info=metric(layers,site,buildings)
    assert info['球场西南转角局部连通直径_m']>4.7
    assert info['道路压入建筑基底_m2']==0
    assert not any(p['落在车道外_m'] for p in info['校内有名称道路'].values())
    original=next(w['points'] for w in site['ways'] if w['id']==1318424873)
    offset=max(abs((LEFT+RIGHT)*.5-x) for x,y in original)
    assert all(masks['asphalt'].covers(sh.LineString([(LEFT,y),(RIGHT,y)]))for y in (NORTH,SOUTH))
    reports.update({'底图':info,'知新楼前坪':court,'广场通道':{'底图编号':1318424873,'净宽_m':round(RIGHT-LEFT,3),
        '距原路轴最大横偏_m':round(offset,4),'纵断面Y与Z_m':PLAZA_GRADE,
        '两端过渡坡度%':[round(100*abs((z2-z1)/(y2-y1)),3) for (y1,z1),(y2,z2) in zip(PLAZA_GRADE,PLAZA_GRADE[1:]) if z1!=z2]},
        '说明':'保留原道路用地、步道基底层供规划检查。输出摊铺面按 1 mm 网格统一节点，交界按高差补立面。球场弯道在局部裁切窗中逐级内缩，统计仍连通两端中点的最大圆盘直径，仅为几何宽度。广场通道沿底图轴线留连续的石材铺面，使用方式与坡度为估计。'})
    (ROOT/'reports/道路分区与连通.json').write_text(json.dumps(reports,ensure_ascii=False,indent=1),'utf8')
    assert reports['Final']['内缩22毫米即空的独立步道余片']==0
    assert reports['Final']['知新楼前坪平接沥青_m']>7.
    print('ROAD SKIN',reports['Final']['铺装'],'absorbed',len(reports['Final']['合并细碎孤岛']),flush=True)

def build(stage):
    from kit import B,geo,group,flush
    phase='Final' if stage=='final' else 'Stage'
    data=json.loads((ROOT/'data'/('hardscape'+phase+'.json')).read_text('utf8'))
    for k,sheet in data.items():
        props={'地物':'道路分区与连通.json','共用原点':'铺装七区共用校园原点，保留交界处相同的浮点坐标。'}
        if k=='apron':
            props.update({'顶面相对高范围_m':[LEVELS['asphalt'],LEVELS['apron']],
                          '顺坡':'知新楼由 0.042 平接沥青，至 0.072 接踏步。高差由模型推绘。'})
        else:props['表面标高_m']=LEVELS[k]
        group(LABELS[k],'地形与路网',props)
        m=MATERIAL[k] if stage!='white' or k!='asphalt' else '#858986'
        v=sheet['vertices'];f=sheet['faces']
        # At junctions the same XY may be shared by multiple heights. Keep
        # separate low vertices for skirts meeting only at an isolated point.
        from collections import Counter
        degree=Counter(q for i,j,h in sheet['walls'] for q in (i,j))
        low={}
        def base(i,z):
            if degree[i]==2 and (i,z) in low:return low[i,z]
            low[i,z]=len(v)
            v.append((*v[i][:2],z))
            return low[i,z]
        first_wall=len(B.indices)+len(f)
        for i,j,bottom in sheet['walls']:f.append((j,i,base(i,bottom),base(j,bottom)))
        geo(v,f,m)
        if stage!='white' and k in ('east','apron','avenue','walk','pondwalk'):
            from dressed_stone import finish,mark_faces
            mark_faces(first_wall,len(sheet['walls']),finish('slabSection'))
        # Centring adjacent meshes separately changes the last bits of
        # formerly identical seam vertices when placed back in world space.
        flush(origin=(0.,0.,0.))

def approach(stage):
    from kit import group,flush,bar,geo,face
    group('东广场｜南北横向通道与两端顺坡','地形与路网',
         {'底图线':'way/1318424873','说明':'与广场同材，路缘断开。按批后总图 7 米宽落位，不表示现状可通车。'})
    pts=[(x,y,z) for y,z in PLAZA_GRADE for x in (LEFT,RIGHT)]
    geo(pts,[(i,i+1,i+3,i+2) for i in (0,2,4)],'pave')
    for s,x in enumerate((LEFT,RIGHT)):
        for (a,z),(b,w) in zip(PLAZA_GRADE,PLAZA_GRADE[1:]):
            if a>31 and b<95:continue
            q=[(x,a,0.),(x,b,0.),(x,b,w),(x,a,z)]
            face(q if s else q[::-1],'curb')
        if stage=='white':continue
        def rise(y):return min(.079,.042+.037*(y-SOUTH)/(31.73-SOUTH),.042+.037*(NORTH-y)/(NORTH-94))
        # Two streams of short stone inserts clearly mark the crossing.
        u=x+(.127 if not s else -.127)
        for j in range(43):
            y=31.93+j*1.44
            bar((u,y,.081),(u,y+1.081,.081),.127,.004,'inlay')
        if s:continue
        for y in (30.37,95.56):
            for dy in (-.086,.086):
                bar((LEFT+.184,y+dy,rise(y+dy)+.003),(RIGHT-.184,y+dy,rise(y+dy)+.003),.029,.006,'steel')
            face([(a,b,rise(b)+.001) for a,b in ((LEFT+.183,y-.091),(RIGHT-.183,y-.091),
                   (RIGHT-.183,y+.091),(LEFT+.183,y+.091))],'#3C4343')
            for j in range(74):
                a=LEFT+.217+j*(RIGHT-LEFT-.434)/73
                bar((a,y-.084,rise(y-.084)+.003),(a,y+.084,rise(y+.084)+.003),.041,.006,'#858984')
    flush()
