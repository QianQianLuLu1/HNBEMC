"""Measure the entry slabs and walls after reopening the Blender file.
The second phase tests these footprints against the read-back street network.
"""
from pathlib import Path
from math import atan, degrees, dist
import json
from site_sections import (GATE_FLOOR as F,GATE_AXIS as Y,GATE_X as X,GATE_SOUTH,GATE_NORTH,
    GATE_END,GATE_PIER,GATE_PITS,GATE_BEDS,GATE_ROOM)
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text('utf8'))
def write(path,obj):(ROOT/path).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')

def measure(compare,Part):
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    def part(n):return Part('东门｜'+n)
    def line(values):return [round(float(i),5)for i in values]
    def contact(item,z,mat=None):
        slot=item.ob.data.materials.find('MAT_'+mat) if mat else -1
        if mat:assert slot>=0,(item.ob.name,mat)
        for f in item.ob.data.polygons:
            if mat and f.material_index!=slot:continue
            pts=[item.points[i] for i in f.vertices]
            if all(abs(p.z-z)<.0001 for p in pts):yield pts
    def centers(item,z,mat):
        return [line((*p[:2],*d[:2])) for p,d in item.horizontal(mat)if abs(p[2]-z)<.0001]
    def vertices(item,mat):
        slot=item.ob.data.materials.find('MAT_'+mat)
        assert slot>=0,mat
        return [item.points[i] for f in item.ob.data.polygons if f.material_index==slot for i in f.vertices]
    def match(label,found,wanted):
        compare(label+'数量',[len(found)],[len(wanted)],'个',0)
        e=max(max(min(dist(p,q)for q in ref)for p in src)for src,ref in ((found,wanted),(wanted,found)))
        compare(label+'最大偏差',[e],[0.])
    spec=read('reports/规划总图配准.json')['东门']
    record={'门房':{},'门柱':{},'闸机':[],'闸机顶板':[],'门外柱':[]}
    for s,tag in ((-1,'南'),(1,'北')):
        room=part(tag+'值班室和过道檐口')
        points=sorted({tuple(line(p.xy))for cap in contact(room,F,'pierPlinth')for p in cap})
        match(tag+'门房四个外墙基脚',points,spec['外墙边界'][int(s>0)])
        pts=sorted(points,key=lambda p:(s*p[1],p[0]))
        a,b,d,c=pts
        w=abs(c[1]-b[1])
        width0,width1=b[0]-a[0],c[0]-d[0]
        lo=min(p.z for p in room.points)
        hi=max(p.z for p in vertices(room,'whiteBand'))
        compare(tag+'门房基脚、外檐白色压顶上缘和高度',[lo,hi,hi-lo],[F,GATE_ROOM[-1],spec['图示高度_m']])
        glass=part(tag+'斜墙窗格与檐缘')
        dx,dy=c[0]-b[0],c[1]-b[1]
        angle=degrees(atan(dx/dy))
        normals=[]
        for f in glass.ob.data.polygons:
            if f.material_index!=glass.ob.data.materials.find('MAT_guardGlass'):continue
            if f.normal.x>.9 and f.area>.9:
                normals.append(degrees(atan(-f.normal.y/f.normal.x)))
        compare(tag+'向东四扇窗与斜墙方位角',normals,[angle]*4,'度',.004)
        record['门房'][tag]={'基脚':[a,b,c,d],'短边长边间距_m':line((width0,width1,w)),
           '窗面法线_正东向南为正_度':line(normals),'面积_m2':round((width0+width1)*w*.5,5),
           '基脚与檐口Z_m':line((lo,hi))}
        main=part(tag+'门柱和白石收口')
        col=centers(main,F,'pierPlinth')
        match(tag+'门柱基座',col,[(X,Y+s*GATE_PIER[0],GATE_PIER[1]+.014,GATE_PIER[1]+.014)])
        orb=part(tag+'柱顶白球')
        center=Vector([(u+v)/2 for u,v in orb.extent()])
        radius=(orb.extent()[2][1]-orb.extent()[2][0])*.5
        cap=part(tag+'柱顶弧形卡座')
        # Include the bevel modifier. The ideal sphere encloses the inscribed
        # facets of the stored globe, so the test is conservative.
        evaluated=cap.ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=evaluated.to_mesh()
        try:
            v=[evaluated.matrix_world@r.co for r in mesh.vertices]
            triangles=[list(r.vertices) for r in mesh.loop_triangles]
            mats=[mesh.materials[r.material_index].name for r in mesh.loop_triangles]
            def space(stone):
                faces=[t for t,m in zip(triangles,mats) if (m!='MAT_brushed')==stone]
                tree=BVHTree.FromPolygons(v,faces,all_triangles=True)
                return tree.find_nearest(center)[3]-radius
            rim,pad=space(True),space(False)
        finally:evaluated.to_mesh_clear()
        compare(tag+'柱顶白球与金属承托垫接触',[pad],[0.])
        compare(tag+'柱顶球与两侧石材保持正净距',[int(rim>.005)],[1],'项',0)
        record['门柱'][tag]={'截面':col[0],'球心':line(center),'半径_m':round(radius,6),
                       '弧形石座至球净距_mm':round(rim*1000,3),'球底至承托垫_mm':round(pad*1000,4)}
        access=part(tag+'人行闸机与栏杆')
        bases=centers(access,F,'steel')
        tops=centers(access,1.182,'silver')
        compare(tag+'门闸机基座和上盖数量',[len(bases),len(tops)],[4,4],'个',0)
        outer=centers(access,F,'gateRed')
        compare(tag+'门外栏杆端柱数量',[len(outer)],[1],'个',0)
        record['门外柱']+=outer
        record['闸机']+=bases
        record['闸机顶板']+=tops
        frame=part(tag+'门房窗格与石板分缝')
        nearest=min(s*(p.y-Y)for p in frame.points if p.z<1.5)
        gap=nearest-max(s*(y-Y)+h*.5 for x,y,w,h in tops)
        compare(tag+'门闸机上盖避让门把手与低窗框',[int(gap>.05)],[1],'项',0)
        record['门房'][tag]['闸机上盖距门把手和低窗框包络_m']=round(gap,5)
    total=sum(r['面积_m2']for r in record['门房'].values())
    compare('东门两间门房首层基底合计',[total],[spec['原图示门房建筑面积合计_m2']],'平方米',.005)
    record['门房合计_m2']=round(total,4)
    pit=part('方树池、北侧木凳和南侧隔离栏')
    soil=centers(pit,.6625,'soil')
    match('东门方树池种植面',soil,[(x,y,2.089,2.107)for x,y,h in GATE_PITS])
    roots=[tuple(o.matrix_world.translation)for o in bpy.data.collections['COL_植被_乔木'].objects]
    err=max(min(dist((x,y,.6625),q)for q in roots)for x,y,*_ in soil)
    compare('东门八株乔木原点距土面中心最大差',[err],[0.])
    record['方树池土面']=soil
    record['树干原点最大差_mm']=round(err*1000,4)
    record['方树池外沿']=[]
    top=[q for ring in contact(pit,.687,'travertine')for q in ring]
    for x,y,*_ in soil:
        arr=[q for q in top if dist(q.xy,(x,y))<2.]
        ((x0,x1),(y0,y1),_)=pit.extent(arr)
        record['方树池外沿'].append(line(((x0+x1)*.5,(y0+y1)*.5,x1-x0,y1-y0)))
    match('东门方树池压顶外沿',record['方树池外沿'],[(x,y,2.389,2.413) for x,y,h in GATE_PITS])
    record['坐凳支脚']=centers(pit,F,'pierPlinth')
    compare('东门北侧四张坐凳支脚',[len(record['坐凳支脚'])],[16],'个',0)
    record['隔离栏底脚']=centers(pit,F,'whiteBand')
    compare('东门两道折角隔离栏支脚',[len(record['隔离栏底脚'])],[9],'个',0)
    record['花槽']=centers(part('边缘花槽与整形灌木'),F,'yellowStone')
    match('门前分隔花槽',record['花槽'],[((a+b)*.5,y,b-a,2.352) for a,b,y,n in GATE_BEDS])
    record['灯座']=centers(part('侧路挑臂灯与红色挂板'),-.0235,'#85817A')
    apron=part('四色石铺及弧形嵌带')
    tiles={}
    for f in apron.ob.data.polygons:
        if f.normal.z<.999:continue
        assert all(abs(apron.points[i].z-F)<.0001 for i in f.vertices)
        name=apron.ob.data.materials[f.material_index].name.removeprefix('MAT_')
        tiles.setdefault(name,[]).append([line(apron.points[i].xy)for i in f.vertices])
    compare('门前四色石材类别',[len(tiles)],[4],'种',0)
    compare('门前各色石材顶面面积和',[sum(f.area for f in apron.ob.data.polygons if f.normal.z>.999)],
            [(GATE_END-X)*(GATE_NORTH-GATE_SOUTH)],'平方米',.012)
    record['铺装顶面']=tiles
    (ROOT/'reports/几何记录/gate_audit.json').write_text(json.dumps(record,ensure_ascii=False,separators=(',',':')),'utf8')
    return {'门房合计_m2':record['门房合计_m2'],'两座门柱':record['门柱'],
           '方树池':len(soil),'树干原点最大差_mm':record['树干原点最大差_mm'],'闸机':len(record['闸机'])}

def verify(surfaces):
    from itertools import combinations
    import shapely as sh
    import numpy as np
    from east_clearance import rect
    from road_skin import poly
    from site_sections import GATE_STONE,BED_RADII
    data=read('reports/几何记录/gate_audit.json')
    survey=read('data/detail_site.json')['gate_paving']
    rect0=sh.box(X,GATE_SOUTH,GATE_END,GATE_NORTH)
    actual=data['铺装顶面']
    assert sorted(actual)==sorted(survey)
    triangles=sh.polygons(np.array([p for group in actual.values()for p in group]))
    assert sh.coverage_is_valid(triangles)
    cover=sh.coverage_union_all(triangles)
    assert cover.is_valid
    stats={'门房合计_m2':data['门房合计_m2'],'门房':data['门房'],'门柱':data['门柱'],
           '方树池落位数':len(data['方树池外沿']),'树干原点最大差_mm':data['树干原点最大差_mm'],
           '前坪实模三角数':len(triangles),'前坪总面积_m2':round(cover.area,5),
           '前坪外沿对称差_m2':round(cover.symmetric_difference(rect0).area,6),
           '石铺分色':{},'顶面与前坪交叠_m2':{}}
    for key,paths in actual.items():
        tiles=sh.coverage_union_all(sh.polygons(np.array(paths)))
        delta=tiles.symmetric_difference(sh.union_all([poly(p)for p in survey[key]])).area
        assert delta<.018,(key,delta)
        stats['石铺分色'][key]={'面积_m2':round(tiles.area,5),'相对建模输入对称差_m2':round(delta,6)}
    assert stats['前坪外沿对称差_m2']<.002
    for name,p in surfaces.items():
        area=round(p.intersection(cover).area,7)
        assert area==0.,(name,area)
        stats['顶面与前坪交叠_m2'][name]=area
    stone=sh.union_all([cover,surfaces['east']])
    join=round(cover.boundary.intersection(surfaces['east'].boundary).length,5)
    assert join>61
    stats['东西铺装实模公共边长_m']=join
    fixtures={k:[rect(q)for q in data[k]]for k in ('闸机顶板','门外柱','方树池外沿','坐凳支脚','隔离栏底脚','花槽','灯座')}
    fixtures['门房']=[sh.Polygon(v['基脚'])for v in data['门房'].values()]
    fixtures['门柱']=[rect(v['截面'])for v in data['门柱'].values()]
    fixtures['题名石花坛']=[sh.Point(GATE_STONE,Y).buffer(BED_RADII[1]+.055,quad_segs=96)]
    stats['底座及外沿数量']={k:len(v)for k,v in fixtures.items()}
    units=[(k+str(i+1),m)for k,group in fixtures.items()for i,m in enumerate(group)]
    d,k,j=min((a.distance(b),x,y)for (x,a),(y,b)in combinations(units,2))
    assert d>.01,(d,k,j)
    stats['底座及外沿最小间距_m']=[k,j,round(d,5)]
    stats['避让车道路缘及铺装支承']={}
    street=sh.union_all([surfaces['asphalt'],surfaces['roadedge']])
    for name,group in fixtures.items():
        parts=sh.union_all(group)
        gap=parts.distance(street)
        assert gap>.02,(name,gap)
        outside=parts.difference(stone).area
        if name!='灯座':assert outside<.0001,(name,outside)
        stats['避让车道路缘及铺装支承'][name]={'距车道及路缘最小值_m':round(gap,5),'石铺外面积_m2':round(outside,6)}
    stats['说明']='前坪选四种材质的实体上表面，按世界坐标取五位小数。与毫米网格的七个路面分区逐一求交。门柱卡座以倒角后的三角网和白球外接球体求净距。闸机顶板、两侧方树池、隔离栏和坐具按实际截面，灯座跨步道或绿带，题名石花坛采用设计外包圆。门房面积为按图示总量反算后的回读，非外业测量。'
    stats['通过']=True
    write('reports/东门场地实模复核.json',stats)
    return stats
