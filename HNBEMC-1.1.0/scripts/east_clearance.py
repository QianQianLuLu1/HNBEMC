"""Check the south-east precinct in plan with saved mesh footprints."""
from pathlib import Path
import json
import shapely as sh
import numpy as np
from pond_garden import square
ROOT=Path(__file__).resolve().parents[1]
def read(f):return json.loads((ROOT/f).read_text('utf8'))
def rect(row):
    x,y,w,h=row
    return sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
def join(items):
    return sh.union_all(list(items),grid_size=.001)

def verify(surfaces):
    ea=read('reports/几何记录/east_audit.json')
    plan=read('data/east_plan.json')
    positions=read('reports/几何记录/placements.json')
    labels=read('reports/公寓场地与景观湖.json')
    road=surfaces['asphalt'];curb=surfaces['roadedge']
    walk=join([surfaces['walk'],surfaces['pondwalk']])
    buildings={k:join(sh.Polygon(t) for t in v) for k,v in ea['基脚面'].items()}
    for k,m in buildings.items():assert m.is_valid and m.geom_type=='Polygon',k
    assert abs(sum(h.area for h in buildings.values())-sum(ea['基底面积_m2']))<.007
    gaps={k:round(sh.LineString(t).difference(road).length,5)for k,t in labels['道路中心线_m'].items()}
    assert not any(gaps.values())
    a=plan['site']
    dist=buildings['主体'].distance(road)
    assert dist>1.8 and buildings['楼梯间'].disjoint(road)
    reserve=join([rect(q)for q in ea['登高线']]).convex_hull
    assert road.covers(reserve)
    checks={'公寓至车道_m':round(dist,4),'登高边线至公寓_m':round(reserve.distance(buildings['主体']),4),
        '道路中心线未覆盖_m':gaps,'消防边线内车道覆盖率':round(road.intersection(reserve).area/reserve.area,6)}
    assert not walk.intersects(buildings['楼梯间'].buffer(-.002))
    for key in ('充电机','门前踏步','阳台基台','平台踏步','防撞柱','室外活动区'):
        rows=ea[key] if key!='室外活动区' else [ea[key]]
        mask=join(rect(q)for q in rows)
        assert mask.difference(walk.buffer(.0015)).area<.001,(key,mask.difference(walk.buffer(.0015)).area)
        assert mask.disjoint(curb) and mask.disjoint(road),key
    for key,v in ea['车架'].items():
        mask=join(rect(q)for q in v)
        assert mask.difference(walk).area<.0001 and sh.box(*a[key]).covers(mask)
    car={k:sh.Polygon(v)for k,v in read('reports/几何记录/cars.json').items()if '10号公寓｜' in k}
    assert len(car)==6
    tests={}
    for key,group in ea['停车'].items():
        box=sh.box(*a[key]);count=group['车位数']
        stripes=join(rect(q)for q in group['分隔线']+group['车止线'])
        pads=join(rect(q)for q in group['挡车器'])
        assert road.covers(stripes) and road.covers(pads) and stripes.disjoint(pads)
        stalls=sh.get_parts(box.difference(join(rect(q)for q in group['分隔线']).buffer(.078,join_style=2)))
        stalls=[r for r in stalls if r.area>2]
        assert len(stalls)==count
        for name,auto in car.items():
            if key not in name:continue
            assert box.covers(auto) and auto.disjoint(stripes) and road.covers(auto)
            assert sum(r.contains(auto.centroid) for r in stalls)==1
            tests[name]={'至位线_m':round(auto.distance(stripes),4),'至车位外框_m':round(auto.distance(box.boundary),4)}
    assert len(tests)==6
    checks['停车外包与白线']=tests
    checks['车辆外包至位线最小间距_m']=min(r['至位线_m'] for r in tests.values())
    checks['无车道支承的充电及普通车位标线数']=0
    # Use a common 1 mm grid on both meshes before testing connectivity.
    decks={k:sh.box(*r['外包'][:4]) for k,r in ea['平台'].items()}
    paving=join(decks.values())
    assert paving.distance(road)>.003 and paving.intersection(curb).area<.0001
    assert paving.intersection(walk).area<.0001
    pt=ea['种植']
    islands=join(sh.box(*square(xy[:2],r))for k,r in
        [('西平台',1.497),('东北平台',1.487),('景观湖环路',.82)]for xy in pt[k]['土面'])
    assert walk.intersection(islands).area<.001
    bank=join([walk,paving]).intersection(sh.box(157,-100,252,23.5)).difference(islands)
    # Check a route with a 0.75 m disc radius. This proves plan connectivity
    # only, irrespective of route slope, furniture and wheelchair accessibility.
    biggest=max(sh.get_parts(bank.buffer(-.75)),key=lambda p:p.area)
    connected={k:bool(v.intersects(biggest)) for k,v in decks.items()}
    assert all(connected.values())
    checks['平台与步道投影重叠_m2']=round(paving.intersection(walk).area,6)
    checks['环湖铺装扣树池后内缩0.75m连通']=connected
    checks['树池外沿至路缘最小间距_m']=round(islands.distance(curb),4)
    checks['树池与步道投影重叠_m2']=round(walk.intersection(islands).area,6)
    assert checks['树池外沿至路缘最小间距_m']>.01
    small=sum(v.buffer(-.022,quad_segs=6).is_empty for v in sh.get_parts(surfaces['walk']))
    assert not small
    checks['全校内缩22毫米即空的独立步道余片']=small
    roots={}
    mask=join([road,curb,walk,paving.difference(islands),*buildings.values(),
          *[rect(q)for q in ea['充电机']+ea['门前踏步']+ea['防撞柱']]])
    for kind in ['乔木','灌木']:
        arr=[t[1:3] for t in positions['COL_植被_'+kind] if 53<=t[1]<=260 and -130<=t[2]<=22.67]
        pts=sh.points(arr)
        near=sh.distance(mask,pts)
        roots[kind]={'数量':len(arr),'最小净距_m':round(float(near.min()),4),'中心冲突':int(np.sum(near==0.))}
        assert near.min()>.15,(kind,arr[np.argmin(near)],near.min())
    checks['东南片区树根净空']=roots
    checks['解释']='使用存档回读的铺装顶面、树灌原点、车身平面外包和构件截面。坐标对缝采用 1 mm 网格。树根检查在工程 XY [53,260] × [−130,22.67] m 内避让公寓和楼梯间、车道、路缘、步道、平台、充电设施和门前踏步。内缩连通检查扣除树池，未计座椅、台阶、坡度和通行管理。以上仅检查模型内部关系。'
    checks['通过']=True
    (ROOT/'reports/东南场地实模净距.json').write_text(json.dumps(checks,ensure_ascii=False,indent=1),'utf8')
    return checks
