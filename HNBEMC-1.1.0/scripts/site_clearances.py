"""Plan checks on the actual base extents and top triangles read by Blender."""
from pathlib import Path
from itertools import combinations
import json
import shapely as sh
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/name).read_text('utf8'))
def by_rect(row):
    x,y,w,h=row
    return sh.box(x-w/2,y-h/2,x+w/2,y+h/2)

def street(fixtures,obstacles):
    result={'数量':{},'违例':[],'各项最小间距_m':{},'两两交叉':[]}
    all_items=[]
    for key,items in fixtures.items():
        group=[by_rect(q)for q in items]
        result['数量'][key]=len(group)
        all_items.extend((key,row[:2],base)for row,base in zip(items,group))
        union=sh.union_all(group)
        result['各项最小间距_m'][key]={}
        for name,(geom,margin) in obstacles.items():
            delta=union.distance(geom)
            result['各项最小间距_m'][key][name]=round(delta,4)
            if delta<=margin:
                for box,row in zip(group,items):
                    if box.distance(geom)<=margin:
                        result['违例'].append([key,row[:2],name,round(box.intersection(geom).area,5)])
    result['合计']=len(all_items)
    for (k,a,p),(o,b,q) in combinations(all_items,2):
        if p.intersects(q):result['两两交叉'].append([k,a,o,b])
    result['涉及底座数']=len(set((k,tuple(xy))for k,xy,*_ in result['违例']))
    return result

def verify(ground,buildings,stems,water,roads,vehicles):
    from road_skin import LABELS,metric,poly
    top=read('reports/几何记录/paved.json')
    base=read('reports/几何记录/site_audit.json')
    saved={};stats={}
    for k,s in top.items():
        points=np.array(s['vertices'])
        q=points[np.array(s['faces'])]
        tris=sh.polygons(q)
        saved[k]=sh.coverage_union_all(tris)
        assert saved[k].is_valid and sh.coverage_is_valid(tris)
        stats[LABELS[k]]={'面数':len(tris),'面积_m2':round(saved[k].area,4)}
    overlap=sum(a.intersection(b).area for a,b in combinations(saved.values(),2))
    named=read('reports/道路分区与连通.json')['底图']['校内有名称道路']
    center={}
    for w in read('data/site.json')['ways']:
        if str(w['id'])in named:
            ln=sh.LineString(w['points']).intersection(poly(read('data/site.json')['boundary']))
            center[w['id']]=round(ln.difference(saved['asphalt']).length,5)
    # Detect discontinuities introduced at material joins, on the readback
    # polygons themselves. Reuse the road calculation with the saved road.
    actual=[dict(points=list(g.exterior.coords),holes=[list(h.coords)for h in g.interiors])
            for g in sh.get_parts(saved['asphalt'])]
    measured=metric({**ground,'asphalt':actual},read('data/site.json'),read('data/buildings.json'))
    turn=measured['球场西南转角局部连通直径_m']
    edges=base['通道'];xmin,ymin,_=edges[0];xmax,ymax,_=edges[-1]
    lane=sh.box(xmin,ymin,xmax,ymax)
    def joined(y):
        line=sh.LineString([(xmin,y),(xmax,y)])
        return round(line.difference(saved['asphalt'].buffer(.001)).length,5)
    link=[joined(y)for y in (ymin,ymax)]
    obstacles={'车道':(roads,0.),'路缘':(sh.union_all([poly(p)for p in ground['roadedge']]),0.),
               '首层':(buildings,0.),'水面':(water,0.),'车辆':(vehicles,0.),'树干':(sh.MultiPoint([q[1:3]for q in stems]),.28),'横穿通道':(lane,0.)}
    a=street(read('reports/1.0.0_沿路底座.json'),obstacles)
    b=street(base['沿路设施'],obstacles)
    plaza=base['设施'];shapes={}
    for k,values in plaza.items():
        if k=='银杏树池':
            objects=[sh.Point(x,y).buffer(d/2,quad_segs=48)for x,y,d,_ in values]
        elif k=='座椅支脚':
            objects=[sh.box(p[0]-.302,p[1]-.305,q[0]+.302,q[1]+.305) for p,q in zip(values[::2],values[1::2])]
        elif k=='导览架支脚':
            objects=[sh.box(p[0]-.36,p[1]-.31,q[0]+.36,q[1]+.31)for p,q in zip(values[::2],values[1::2])]
        elif k=='双格分类箱':
            objects=[sh.box(x-.298,y-.475,x+.298,y+.475)for x,y,d,e in values]
        else:objects=[by_rect(item)for item in values]
        shapes[k]=sh.union_all(objects)
        assert abs(shapes[k].area-sum(t.area for t in objects))<.001,k
    d={k:{n:round(s.distance(t),4)for n,(t,_)in obstacles.items() if n!='树干'}for k,s in shapes.items()}
    pair=min(f.distance(g)for f,g in combinations(shapes.values(),2))
    passage=max(0,xmax-xmin)
    approach=base['教学前坪']
    rect=lambda k:[by_rect(row)for row in approach[k]]
    boxes=rect('一教树池')+rect('博达树池')
    posts=approach['一教展板柱脚']
    board=[sh.LineString([q[:2]for q in posts[i:i+3]]).buffer(.085)for i in (0,3)]
    lamps=rect('一教灯座')
    elements=[*boxes,*lamps,*board]
    assert len(elements)==8
    outline=sh.union_all(elements)
    checks={k:round(outline.distance(s),5)for k,(s,_)in obstacles.items()if k not in ('树干','横穿通道')}
    checks['树干与展板灯座']=round(sh.union_all(lamps+board).distance(obstacles['树干'][0]),5)
    checks['不同设施']=round(min(f.distance(g)for f,g in combinations(elements,2)),5)
    checks['车道路缘与前坪设施']=round(saved['roadedge'].distance(outline),5)
    checks['前坪设施与沿路底座']=round(outline.distance(sh.union_all([by_rect(row)
         for values in base['沿路设施'].values()for row in values])),5)
    assert all(sum(p.contains(sh.Point(*r[1:3])) for r in stems)==1 for p in boxes)
    report={'一教与博达楼前坪净距_m':checks,'新旧口径':'同一套本版场地障碍范围下，两次分别重开两个存档，按沿路设施集合提取实体底座或水平外接矩形。不同障碍可能重复命中同一底座。树干按原点外扩 0.28 m 筛查。两次均保留旧版同一范围的 7 组设施。东广场另列 7 组，座椅与导览架按成对支脚扩到构件外包。未检查校内所有物体的任意曲面相交。',
        '铺装实模_毫米取整':stats,'实模铺装交叠_m2':round(overlap,6),'实模具名道路中线在沥青外_m':center,
        '实模球场转弯连通直径_m':turn,'通道净宽_m':round(passage,4),'南北衔接缺口_m':link,
        '沿路设施_1.0.0':a,'沿路设施_1.1.0':b,'东广场设施最小间距_m':d,'东广场不同组最近距离_m':round(pair,4)}
    from xin_court import verify as verify_xin
    report['知新楼前坪']=verify_xin(saved,read('reports/几何记录/entry_fixtures.json'),buildings,
                                     read('reports/道路分区与连通.json')['知新楼前坪'])
    heights={k:dict(zip(map(tuple,top[k]['vertices']),top[k]['top_z_m'])) for k in ('asphalt','apron')}
    contact=[p for p in heights['apron'].keys() & heights['asphalt'].keys() if -59<p[0]<-48 and 80<p[1]<84]
    assert len(contact)>5 and all(heights['apron'][p]==heights['asphalt'][p] for p in contact)
    report['知新楼前坪']['平接同高点数']=len(contact)
    report['知新楼前坪'].update(base['知新楼顺坡'])
    from east_clearance import verify as verify_east
    report['东南场地']=verify_east(saved)
    from gate_audit import verify as verify_gate
    gate=verify_gate(saved)
    report['东门场地']={k:v for k,v in gate.items()if k in ('前坪总面积_m2','东西铺装实模公共边长_m','底座及外沿最小间距_m','通过')}
    from west_audit import verify as verify_west
    west=verify_west(saved)
    report['西门场地']={k:v for k,v in west.items()if k in ('双柱轴距_m','落地构件数','最小水平净距_m','通过')}
    from street_support import run as check_feet
    report['沿路设施承托']=check_feet(base)
    report['通过']=bool(report['东南场地']['通过'] and gate['通过'] and west['通过'] and a['数量']==b['数量'] and b['合计']==97 and not b['违例'] and not b['两两交叉']
        and min(checks.values())>.002 and checks['树干与展板灯座']>.28
        and pair>.03 and all(min(row.values())>0 for row in d.values())
        and overlap<.00001 and turn>=5. and not any(link)and not any(center.values()) and passage>5.)
    (ROOT/'reports/路网与公共设施实模.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('PAVED AND EQUIPMENT',report['通过'],turn,link,center,overlap,a['涉及底座数'],b['违例'],pair)
    return report['通过']
