"""Check ground contacts in the local metre frame, before GIS reprojection.

Use the XY values actually read from the mesh, retaining both the continuous
result and the comparison on the paving construction grid. A rooftop
projection is kept for the outline test and explicitly replaced by the
ground wall for the fixture test.
"""
from itertools import combinations
import numpy as np
import shapely as sh


def require(ok, label):
    if not ok:
        raise ValueError('平面交界复核失败 ' + label)


def surfaces(raw):
    result = {}
    for key, grid in raw.items():
        xy = np.asarray(grid['readback_xy_m'], dtype=float)
        require(np.array_equal(xy.round(3), np.asarray(grid['vertices'])), key+' 顶点取整')
        triangles = sh.polygons(xy[np.asarray(grid['faces'])])
        require(sh.is_valid(triangles).all() and sh.coverage_is_valid(triangles), key+' 组内铺装')
        result[key] = sh.coverage_union_all(triangles)
    overlap = sum(a.intersection(b).area for a,b in combinations(result.values(), 2))
    require(overlap < 1e-8, '不同组铺装发生交叠')
    return result, round(overlap, 10)


def shared_origin(raw):
    """Replay the earlier per-object centring on the very same topology."""
    from paving_quality import status
    from collections import defaultdict
    groups=defaultdict(list)
    separate={}
    actual={}
    for key,part in raw.items():
        v=np.asarray(part['vertices'],dtype=np.float32)
        faces=np.asarray(part['faces'])
        xy=np.asarray(part['readback_xy_m'],dtype=float)
        # Blender's local vertices and the object translation are float32.
        # Two neighbouring objects can otherwise reconstruct the same point
        # with different low bits even when their source positions match.
        center=((v.min(0).astype(float)+v.max(0))*.5).astype(np.float32)
        old=(v-center+center).astype(float)
        require(np.array_equal(v,xy),key+' 共用原点坐标')
        for tag,a,b in zip(part['vertices'],old,xy,strict=True):
            groups[tuple(tag)].append((a,b))
        separate[key]=sh.coverage_union_all(sh.polygons(old[faces]))
        actual[key]=xy[faces]*1000
    same=[rows for rows in groups.values() if len(rows)>1]
    def differences(idx):
        return [max(np.linalg.norm(a[idx]-b[idx]) for a,b in combinations(rows,2)) for rows in same]
    before=differences(0)
    after=differences(1)
    require(same and not max(after),'存档同名节点坐标不一致')
    overlap=sum(x.intersection(y).area for x,y in combinations(separate.values(),2))
    quality=status(actual)
    require(quality['最短高_mm']>=2 and quality['最大长高比']<1000,'成品铺装顶面质量')
    return {'跨区共有平面点':len(same),'不同原点模拟不一致点数':sum(d>0 for d in map(float,before)),
            '不同原点模拟最大差_mm':round(float(max(before))*1000,8),
            '不同原点模拟交叠_m2':round(overlap,10),
            '存档共有点最大差_mm':round(float(max(after))*1000,8),
            '存档铺装顶面':quality,
            '说明':'在本版同一三角网上模拟按各分区包围盒中心分别设原点的单精度减加。与共用校园原点的存档实值对照。共有点指在两个或多个分区出现的相同输入 XY，有高差的交界也计入。模拟值并非上一版本存档的实测值。'}


def structures(layers, areas):
    outlines, tags = zip(*layers['楼栋轮廓'])
    outlines = np.asarray(outlines)
    i,j = sh.STRtree(outlines).query(outlines, predicate='intersects')
    pairs = [(int(a),int(b)) for a,b in zip(i,j) if a < b]
    area = sum(outlines[a].intersection(outlines[b]).area for a,b in pairs)
    require(area < 1e-8, '楼栋轮廓之间')
    edge = []
    # Check for overlaps deeper than a rounding cell's half-diagonal
    # plus the float storage tolerance at the campus's coordinate scale.
    inner = sh.buffer(outlines, -.00075, quad_segs=64)
    require(not sh.is_empty(inner).any(), '楼栋内缩后为空')
    for key, paving in areas.items():
        normal = sh.intersection(outlines, paving)
        snapped = sh.intersection(outlines, paving, grid_size=.001)
        for n in np.flatnonzero((sh.area(normal)>1.e-10) | (sh.area(snapped)>1.e-10)):
            section = normal[n]
            record = {'楼栋':tags[n]['编号'], '分区':key,
                      '交叠_m2':round(section.area,10),
                      '毫米网格交叠_m2':round(snapped[n].area,10),
                      '内缩0.75mm后交叠_m2':round(inner[n].intersection(paving).area,10),
                      '交界外包_m':[round(v,6) for v in section.bounds]}
            require(record['内缩0.75mm后交叠_m2']==0 and record['毫米网格交叠_m2']==0, str(record))
            edge.append(record)
    return {'轮廓数':len(outlines),'轮廓间交叠_m2':round(area,9),
            '轮廓与铺装交叠_m2':round(sum(t['交叠_m2'] for t in edge),9),
            '毫米网格交叠_m2':round(sum(t['毫米网格交叠_m2'] for t in edge),9),
            '交界':edge,
            '说明':'逐建筑按楼栋表中的投影依据检查。保留未对齐到毫米网格时的微小交叠，另以铺装所用的 1 mm 网格叠置，并检查各轮廓内缩 0.75 mm 后的交叠。面积用于几何内检，未比较实地位置。'}


def roads(layers, asphalt, boundary):
    roads = layers['具名道路']
    axes = [line for line,_ in roads]
    require(all(t.is_simple and t.length>0 for t in axes), '具名路轴自交或为空')
    # Count components with actual shared coordinates. No distance snapping.
    edges = [(i,j) for i,j in combinations(range(len(axes)),2) if axes[i].intersects(axes[j])]
    component = {0}
    for _ in range(len(axes)):
        for i,j in edges:
            if i in component or j in component:
                component.update((i,j))
    require(len(component)==len(axes), '具名路轴未连成一组')
    whole = list(sh.get_parts(asphalt))
    inside = sorted((p for p in sh.get_parts(asphalt.intersection(boundary)) if p.area>0),
                    key=lambda p:-p.area)
    targets = sh.union_all(axes)
    span = [v for v in whole if v.covers(targets)]
    require(len(span)==1 and inside[0].buffer(1e-7).covers(targets), '路轴未落在同一片沥青上')
    parts = [{'范围_m':[round(x,4) for x in v.bounds], '面积_m2':round(v.area,6),
              '相接路轴':[i+1 for i,g in enumerate(axes) if v.intersects(g)],
              '裁剪前与主面连通':bool(span[0].buffer(1e-7).covers(v))} for v in inside]
    lengths = []
    for i,(line,tag) in enumerate(roads,1):
        outside = line.difference(asphalt).length
        require(outside < .000001, '轴线超出沥青 '+str(i))
        lengths.append({'序号':i, '底图编号':tag['底图编号'], '道路':tag['道路'],
                        '长_m':round(line.length,6),'在沥青外_m':round(outside,8),
                        '到最近沥青边_m':round(line.distance(asphalt.boundary),6)})
    return {'分段':lengths,'相交段号对':[[i+1,j+1] for i,j in edges],
            '合计_m':round(sum(t.length for t in axes),6),
            '铺装连通面数_含界外':len(whole),'校界裁剪后':parts,
            '说明':'底图具名路轴按校界裁剪。逐段核对线线接触和路面覆盖，再按未裁的实模沥青与校界取交。至最近沥青边的距离不代表实际路宽，不含车辆、限高、封路或交通组织判断。'}


def fixtures(layers, areas, gym):
    boxes = []
    for pt,tag in layers['设施底座']:
        a,b = tag['底座X跨度_m']/2, tag['底座Y跨度_m']/2
        require(a>0 and b>0, '底座尺寸')
        boxes.append(sh.box(pt.x-a,pt.y-b,pt.x+a,pt.y+b))
    pairs = np.triu_indices(len(boxes),1)
    boxes = np.asarray(boxes)
    gaps = sh.distance(boxes[pairs[0]], boxes[pairs[1]])
    nearest = int(gaps.argmin())
    require(gaps[nearest]>0, '设施支脚相交')
    gym_shell = sh.Polygon(gym)
    physical = []
    eaves = []
    for outline,tag in layers['楼栋轮廓']:
        if tag['投影依据']=='波浪屋盖水平投影':
            require(outline.covers(gym_shell), '致美楼檐口未覆盖墙角')
            eaves = [int(i)+1 for i in np.flatnonzero(sh.intersects(boxes,outline))]
            physical.append(gym_shell)
        else:
            physical.append(outline)
    expected = [i for i,(_,t) in enumerate(layers['设施底座'],1)
                if t['位置'].startswith('致美楼') and t['类型']=='石球']
    require(len(expected)==12 and eaves==expected, '致美楼檐下设施')
    obstacles = {'沥青':areas['asphalt'], '路缘':areas['roadedge'],
                 '楼栋':sh.union_all(physical), '景观湖':layers['范围与景观湖'][1][0]}
    nearest_fixed = {}
    for name,obstacle in obstacles.items():
        dist = sh.distance(boxes,obstacle)
        i = int(dist.argmin())
        require(dist[i]>0, '设施底座与'+name+'相交 '+str(i+1))
        nearest_fixed[name] = {'序号':i+1,'平距_m':round(float(dist[i]),6)}
    return {'数量':len(boxes),'互查对数':len(gaps),
            '最近一对':[int(u[nearest])+1 for u in pairs],'最小间隔_m':round(float(gaps[nearest]),6),
            '逐类最近':nearest_fixed,'致美楼檐下序号':eaves,
            '说明':'采用底座或支脚的水平外接矩形，序号对应设施底座图层。致美楼 12 个石球在挑檐下，改用首层墙角核对。其余建筑沿用各自的楼栋图层投影。未检查外挑构件的全部净空。'}


def service(areas, desk):
    from site_sections import SERVICE_LAWN
    tris=sh.polygons(desk['草皮顶面三角XY_m'])
    require(sh.is_valid(tris).all() and sh.coverage_is_valid(tris),'服务大厅草面拼缝')
    lawn=sh.coverage_union_all(tris)
    plan=sh.Polygon(np.asarray(SERVICE_LAWN,dtype=np.float32))
    require(lawn.equals(plan),'服务大厅草皮边界')
    overlap={k:round(lawn.intersection(v).area,10) for k,v in areas.items()}
    require(not any(overlap.values()),'草皮压住硬铺装')
    cavities=[]
    for slot in desk['树池']:
        x,y,h=slot['树根XYZ_m']
        point=sh.Point(x,y)
        width=point.distance(areas['avenue'])
        # The .780 m half-width is the planted core. The pavement starts
        # beyond the .854 m stone surround and its .002 m joint.
        require(abs(width-(.854+.002))<.0001 and abs(h-.106)<.0001,'服务大厅一侧树池开口')
        cavities.append(round(width,6))
    require(len(cavities)==8,'服务大厅道路树池数量')
    return {'草皮平面面积_m2':round(lawn.area,6),'与铺装交叠_m2':overlap,
            '树干到铺装开口边沿_m':cavities,
            '范围':'以存档草面、植株原点与七类铺装进行平面比较。汀步、设备及土面的支承另查。'}


def stand_contacts(areas, stand):
    bases=[sh.box(*q) for q in stand['落地外包XY_m']]
    require(len(bases)==11,'西看台落地构件')
    all_bases=sh.union_all(bases)
    paving=sh.union_all(list(areas.values()))
    overlap=all_bases.intersection(paving).area
    coarsened=sh.intersection(all_bases,paving,grid_size=.001).area
    deep=all_bases.buffer(-.00075).intersection(paving).area
    require(overlap<.002 and coarsened<1e-10 and deep==0,'西看台底部与铺装交界')
    return {'落地截面数':len(bases),'底部与铺装交叠_m2':round(overlap,10),
            '毫米网格交叠_m2':round(coarsened,10),'内缩0.75mm后交叠_m2':round(deep,10),
            '距路缘石_m':round(areas['roadedge'].distance(all_bases),6),
            '说明':'由台基、两梯和八段座席的水平底面恢复矩形，占地不含悬挑台唇和段间缝。'}


def verify(layers, raw, gym, desk, stand):
    areas, overlap = surfaces(raw)
    trees = {}
    for kind in ('乔木','灌木'):
        pts = [p for p,t in layers['乔灌木'] if t['类型']==kind]
        values = {label:round(float(sh.distance(pts,areas[k]).min()),6)
                  for k,label in [('asphalt','距沥青_m'), ('roadedge','距路缘_m')]}
        require(min(values.values())>0, kind+'原点与路面')
        trees[kind] = {'原点数':len(pts), **values}
    return {'楼栋':structures(layers,areas), '西看台':stand_contacts(areas,stand), '阳光服务大厅':service(areas,desk), '分区交叠_m2':overlap,'铺装原点':shared_origin(raw),
            '具名道路':roads(layers,areas['asphalt'],layers['范围与景观湖'][0][0]),
            '设施':fixtures(layers,areas,gym), '植株原点最近平距':trees,
            '范围':'铺装使用存档顶面三角形的未取整工程 XY。楼栋使用各自的重开截面记录，坐标保留位数见 caps_final.json。植株按原点，不代表树冠或树干外沿。均在工程平面检查，不替代三维相交试验和外业。'}
