"""Cross-check the entire projected base polygons against saved terrain.
No design heights or nominal offsets are used to calculate the differences.
"""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations
import json
import numpy as np
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]

def bearing_test(layers,supports=None,single_material=True):
    span=np.vstack([d['三角形_m']for d in layers])
    owners=[(row['对象'],row['材质'])for row in layers for _ in row['三角形_m']]
    xy=sh.polygons(span[:,:,:2])
    idx=sh.STRtree(xy)
    def test(outline,z,skip=None):
        poly=sh.Polygon(outline)
        assert poly.is_valid and poly.area>.001
        errors=[];upper=[];bearing=[];carriers=set()
        for i in idx.query(poly,predicate='intersects'):
            obj,mat=owners[i]
            if obj==skip:continue
            part=xy[i].intersection(poly)
            if part.area<1e-13:continue
            # A planar triangle attains the extreme Z of its intersection
            # with a convex base at one of the clipped polygon vertices.
            tri=span[i]
            v=np.cross(tri[1]-tri[0],tri[2]-tri[0])
            assert v[2]>0
            q=sh.get_coordinates(part)-tri[0,:2]
            dz=tri[0,2]-(q@v[:2])/v[2]-z
            if dz.max()>.00005:upper.append(part)
            if np.max(np.abs(dz))<=.00005 and (supports is None or mat in supports):
                errors.append(float(np.max(np.abs(dz))))
                carriers.add((obj,mat))
                bearing.append(part)
        left=poly.difference(sh.union_all(bearing)).area
        above=sh.union_all(upper).area
        surfaces=carriers if single_material else {ob for ob,mat in carriers}
        return {'投影面积_m2':round(poly.area,10),'无承托面积_m2':round(left,10),
                '上穿面积_m2':round(above,10),'承托面':sorted([list(k)for k in carriers]),
                '最大贴合差_mm':round(1000*max(errors),7) if errors else None,
                '通过':left<1e-8 and above<1e-8 and len(surfaces)==1}
    def at_point(axis,owner):
        hit=[i for i in idx.query(axis,predicate='intersects')if owners[i]==owner]
        assert hit,(axis,owner)
        return span[hit,:,2]
    return test,at_point

def inspect(base):
    section=base['沿路支承']
    trees='SM_修业大道｜树池与地被'
    test,at_point=bearing_test(section['邻近顶面'],{'MAT_grass','MAT_grass2','MAT_pave','MAT_shadeWay','MAT_medianLawn','MAT_westPaver'})
    rows=[]
    for record in section['实模']:
        row={k:v for k,v in record.items()if k!='底面XY_m'}
        feet=[test(p,record['底标高_m'])for p in record['底面XY_m']]
        row.update(支脚数=len(feet),支脚=feet,通过=all(q['通过']for q in feet))
        rows.append(row)
    pits=[]
    shapes=[]
    for record in section['树池']:
        ring=record['树池底面XY_m']
        shapes.append(sh.Polygon(ring))
        x,y,z=record['树根_m']
        under=test(ring,0.,trees)
        u,v=shapes[-1].centroid.coords[0]
        axis=sh.Point(x,y)
        assert shapes[-1].contains(axis)
        diff=float(np.max(abs(at_point(axis,(trees,'MAT_dirt'))-z)))
        pits.append({'乔木':record['乔木'],'偏心_m':round(float(np.hypot(x-u,y-v)),6),
                     '根部高差_mm':round(diff*1000,6),'底部':under,'通过':under['通过']and diff<.00005})
    nearest=min(a.distance(b) for a,b in combinations(shapes,2))
    proto=section['原型']
    feet=[q for row in rows for q in row['支脚']]
    def totals(key):
        return [sum(n[key]for n in proto.values()),sum(n[key]*n['实例']for n in proto.values())]
    out={'沿路底座或支脚组':len(rows),'实模对象':len({q['对象']for q in rows}),'独立网格':len(proto),
         '实模支脚数':len(feet),'独立与展开面数':totals('面'),'独立与展开顶点数':totals('顶点'),
         '支脚投影总面积_m2':round(sum(q['投影面积_m2']for q in feet),7),
         '支脚承托面计数':dict(Counter(m[0] for q in feet for m in q['承托面'])),
         '树池数':len(pits),'树池间最小间距_m':round(nearest,5),
         '偏心超过1mm树池数':sum(q['偏心_m']>.001 for q in pits),
         '支脚与树池无承托面积_m2':round(sum(q['无承托面积_m2']for q in feet+[p['底部']for p in pits]),10),
         '支脚与树池上穿面积_m2':round(sum(q['上穿面积_m2']for q in feet+[p['底部']for p in pits]),10),
         '支脚最大贴合差_mm':max(q['最大贴合差_mm']or 0. for q in feet),
         '通过':all(q['通过']for q in rows+pits)and nearest>0,
         '逐组':rows,'树池':pits,
         '说明':'重开 Blender 存档提取最低平面，按实际四角或十六边形与附近地表三角面相交。在各相交多边形顶点代入三角面方程。上下 0.05 毫米内视为贴合，底面未覆盖或被地物上穿面积须各小于 10⁻⁸ 平方米。计数按实模底面，长椅含四脚，分类桶含三脚，双柱公告栏计两组。独立与展开统计比较同一存档内网格共享前后的存储量。树池核对铺面开口、场地承托与树根，偏心表示树根至树池底心平距。',
         '范围':'仅核对存档中沿路设施的实模支脚和修业大道树池，取邻近朝上的铺装、路缘、标线、种植土与场地等三角形，详见几何记录/site_audit.json。未检查地下基础、承载力、隐蔽工程、实际通行净空或所有构件对。位置、地表高程和设施尺寸均需实测。'}
    return out

def run(base):
    out=inspect(base)
    (ROOT/'reports/沿路设施承托.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,allow_nan=False)+'\n','utf8')
    print('STREET SUPPORT',{k:v for k,v in out.items()if k not in ('说明','范围','逐组','树池')})
    for row in out['逐组']+out['树池']:
        if not row['通过']:print(row)
    assert out['通过']
    return {k:v for k,v in out.items()if k not in ('说明','范围','逐组','树池')}

if __name__=='__main__':
    run(json.loads((ROOT/'reports/几何记录/site_audit.json').read_bytes()))
