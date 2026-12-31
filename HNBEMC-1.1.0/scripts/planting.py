"""Reserve measured-in-model root space before paving and apply the checked instance edits.

plant_care.json contains art-directed transforms in the unmodified prototype frames.
The points are estimates from the project, not survey control. Trees remain linked.
"""
from pathlib import Path
import json
import math
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
@lru_cache(None)
def plan():
    return json.loads((DATA/'plant_care.json').read_bytes())

def avenue_pits():
    """Centre each opening on its assigned *final* tree, except at the
    two fitted lamp bases. Adjust the opening there, retaining both the
    image-derived lamp positions and the assigned stems. Sizes estimated.
    """
    lawn={(a,b) for _,_,a,b in plan()['全景51沿路树池']}
    moves={(-239.5,57.2):-.326,(-183.04,70.26):.076}
    out={}
    for name,x,y,r,z in plan()['步道预留']:
        if not (-353<x<-167 and 55.8<y<71):continue
        assert z==0 and r>=.75
        small=(x,y) in lawn
        out[x,y]=(x+moves.get((x,y),0.),y,.854 if small else .86,small)
    assert len(out)==36 and len(lawn)==8 and set(moves)<=set(out)
    return out


def prepare(masks):
    import shapely as sh
    from collections import defaultdict
    from court_beds import NORTH,RIM,CUT
    from site_sections import TRACK_TREES
    bed=defaultdict(list)
    avenue=avenue_pits()
    for name,x,y,r,z in plan()['步道预留']:
        if (x,y) in avenue:continue
        if name.startswith(('SM_小叶黄杨','SM_红叶石楠','SM_杜鹃')):
            ring=sh.Point(x,y).buffer(r,quad_segs=4)
        else:
            ring=sh.box(x-r,y-r,x+r,y+r)
        bed[z].append(ring)
    # Keep existing paving on the roads. A tree on a planting terrace retains
    # its original soil surface, and only the concealed paving is removed.
    road=sh.union_all([masks[k] for k in ('asphalt','roadedge','pondwalk')])
    court=sh.union_all([sh.box(x-RIM-CUT,y-RIM-CUT,x+RIM+CUT,y+RIM+CUT)for x,y in NORTH])
    from site_beds import east_width,band
    from site_sections import oval_geometry
    cx,cy,r,t,_=oval_geometry(json.loads((DATA/'site.json').read_bytes())['track']['points'])
    sockets=[sh.box(x-r,y-r,x+r,y+r) for i,(x,y) in enumerate(TRACK_TREES)for r in [east_width(i)]]
    # The stone collar and soil now have a common underside. The 2 mm
    # joint leaves the edges distinct after snap rounding and float storage.
    avenue_cut=sh.union_all([sh.box(x-r-.002,y-r-.002,x+r+.002,y+r+.002)
                            for x,y,r,_ in avenue.values()])
    assert road.disjoint(avenue_cut) and masks['void'].disjoint(avenue_cut)
    sockets.append(avenue_cut)
    sockets.append(sh.Polygon(band(cx,cy-t,r)))
    # A rectangular placeholder walk crossed the fitted northern turn
    # beneath the tablet and its approach. Keep the adjacent walk intact.
    from site_sections import HISTORY_BOUNDS
    left,front,right,rear=HISTORY_BOUNDS
    tablet=sh.box(left,front-.423,right,rear)
    hidden=masks['walk'].intersection(tablet)
    sockets.append(tablet)
    # A separate soil footing now carries the curved northern walk, drain
    # and stepping stones. Clip the old straight walk and tree sockets there.
    from bend_strip import layer_plan,pavilion_outline,steps
    strip=sh.Polygon(layer_plan(cx,cy+t,r))
    assert strip.is_valid and strip.contains(tablet) and road.distance(strip)>.7
    buried=masks['walk'].intersection(strip)
    sockets.append(strip.buffer(.002,quad_segs=1,join_style=2))
    pavilion=sh.Polygon(pavilion_outline())
    hidden_hex=masks['walk'].intersection(pavilion)
    stones=[(sh.Polygon(p),z)for p,z in steps()]
    assert len(stones)==39 and sum(bool(z) for _,z in stones)==23
    for q,z in stones:
        assert (strip.contains(q) if z else strip.disjoint(q)) and q.distance(strip.boundary)>.055
    socks=sh.union_all([q for q,z in stones])
    assert socks.is_valid and len(sh.get_parts(socks))==39 and socks.disjoint(pavilion)
    sockets.extend([pavilion.buffer(.003,join_style=2),socks.buffer(.003,join_style=2)])
    from site_sections import WEST_PINES
    for x,y,_ in WEST_PINES:
        sockets.append(sh.Point(x,y).buffer(2.265,quad_segs=12))
    for x in (54.,60.):
        for y in (35.,89.):
            sockets.append(sh.Point(x,y).buffer(2.834,quad_segs=12))
    # Paving terminates at the perimeter of the raised planters.
    from service_detail import BODA_PIT,BODA_BEDS
    sockets.extend(sh.box(x-1.8445,y-1.8425,x+1.8445,y+1.8425)for x,y in BODA_BEDS)
    for x,y,r,n in [(-231.07,83.61,1.26,9),(-211.64,83.32,1.26,9),(-332.18,84.02,1.26,9),
                    (*BODA_PIT,1.26,9),*((124.,y,2.711,12)for y in(35.,42.,82.,89.)),
                    *((x,y,2.35,9)for x,y in ((-14.84,-27.57),(-14.74,-36.56),(-14.76,-45.67),
                                               (49.74,-27.57),(49.71,-36.56),(49.77,-45.67)))]:
        sockets.append(sh.Point(x,y).buffer(r,quad_segs=n))
    special=sh.union_all([court,*sockets,sh.box(-162.18,43.15,-58.12,44.519),sh.box(-114.824,45.3785,-61.658,47.7575)])
    protected=sh.set_precision(sh.union_all([road,masks['void']]),.001)
    reserved=special.difference(protected)
    pieces=[]
    for z,polygons in sorted(bed.items(),reverse=True):
        joined=sh.union_all(polygons)
        if z:
            # Consolidate rows of low planting and remove narrow wedges.
            joined=joined.buffer(.087,join_style=2).buffer(-.087,join_style=2)
        clipped=sh.set_precision(joined.difference(protected).difference(reserved),.001)
        reserved=reserved.union(clipped)
        if z:
            for p in sh.get_parts(clipped):
                if p.geom_type!='Polygon' or p.area<.002:continue
                pieces.append({'z':z,'points':list(p.exterior.coords)[:-1],
                               'holes':[list(h.coords)[:-1]for h in p.interiors]})
    (DATA/'planting_beds.json').write_text(json.dumps(pieces,separators=(',',':')),'utf8')
    # The first priority masks cannot lose usable road. Cut the pedestrian
    # mask flush to them, without creating a narrow wall inside a tree socket.
    cut=sh.union_all([reserved,protected],grid_size=.001)
    for k in ('walk','apron','avenue','east'):
        masks[k]=sh.difference(masks[k],cut,grid_size=.001)
    # Remove isolated millimetre fragments cut off by two tangent openings.
    for k in ('walk','apron'):
        keep=[p for p in sh.get_parts(masks[k]) if p.area>.0001]
        masks[k]=sh.union_all(keep)
    assert masks['walk'].intersection(tablet).area<1e-6
    assert masks['walk'].intersection(strip).area<1e-8
    soil=sh.union_all([sh.Polygon(q['points'],q['holes'])for q in pieces])
    clearances={layer+'与'+key:round(float(g.intersection(footprint).area),8)
                for layer,g in [('种植土',soil),('人行道',masks['walk']),('修业大道',masks['avenue'])]
                for key,footprint in [('北弯道垫层',strip),('亭基',pavilion),('林下汀步',socks)]}
    assert not any(clearances.values()),clearances
    return {'亭基下原人行道_m2':round(hidden_hex.area,6),'北弯道余叠_m2':clearances,
            '林下汀步在垫层及原地面_块':[sum(bool(z)==covered for p,z in stones)for covered in (True,False)],
            '按树木位置预留':len(plan()['步道预留']),'新增种植土块':len(pieces),
            '北弯道垫层下原人行道_含题词碑_m2':round(buried.area,6),
            '北弯道垫层下保留人行道_m2':round(masks['walk'].intersection(strip).area,8),
            '题词碑与过沟带下原人行道_m2':round(hidden.area,6),
            '题词碑与过沟带下保留人行道_m2':round(masks['walk'].intersection(tablet).area,6),
            '铺装预留投影面积_m2':round(reserved.area,5)}


def dress():
    import bpy
    from kit import group,slab,flush
    slots=json.loads((DATA/'planting_beds.json').read_bytes())
    group('路径边缘｜乔灌木根部开口与种植土','景观',{'说明':'避让铺装开口，保持原有分区和车道。局部土面为几何适配。'})
    for q in slots:
        slab(q['points'],0,q['z'],'soil',holes=q['holes'])
    flush()
    lookup=plan()['调整']
    from service_detail import AVENUE_HEIGHTS
    levels={n:(x,y,z)for n,x,y,_,z in plan()['步道预留']}
    bend=plan()['北弯道题词碑']
    indexed={n:bpy.data.objects[n] for n in set(lookup)|set(levels)}
    for n,args in lookup.items():
        ob=indexed[n]
        mesh,x,y,dx,dy,turn,fx,fy=args
        assert ob.data.name==mesh and math.dist(ob.location.xy,(x,y))<.002,n
        ob['原位对象']=n
        ob['调整前位置_m']=list(ob.location)
        ob['调整前尺度']=list(ob.scale)
        ob['调整前方位_rad']=ob.rotation_euler.z
        ob.location.x+=dx
        ob.location.y+=dy
        ob.rotation_euler.z+=turn
        ob.scale.x*=fx
        ob.scale.y*=fy
        slot=(round(x,2),round(y,2))
        if n==bend['近树']:
            from history_tree import adapt
            adapt(ob)
        if n in bend['后排高度_m']:
            ob.scale.z=bend['后排高度_m'][n]
            ob['树带高度依据']=bend['说明']
        if n==plan()['北弯道水塔视线']['树名']:
            ob.scale.z=plan()['北弯道水塔视线']['垂直倍率_m']
            ob['树带高度依据']=plan()['北弯道水塔视线']['说明']
        if slot in AVENUE_HEIGHTS:
            ob.scale.z=AVENUE_HEIGHTS[slot]
            ob['树带高度依据']='全景 51_l，近排行道树的树顶约在影像上方四分之一处。隐蔽部分为推测。'
    for n,(x,y,z) in levels.items():
        ob=indexed[n]
        assert math.dist(ob.location.xy,(x,y))<.002,n
        if z:
            ob['预留种植面_m']=z
            ob.location.z=z
    for n in lookup:
        ob=indexed[n]
        if math.dist(ob.location.xy,ob['调整前位置_m'][:2])>.0001:
            ob.name=n.rsplit('_',2)[0]+f'_{ob.location.x:.1f}_{ob.location.y:.1f}'
