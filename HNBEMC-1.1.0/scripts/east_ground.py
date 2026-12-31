"""Plan-based updates to the south-east court. Keep all source OSM paths in site.json.
The painted bays and pedestrian furniture share the same geometry as the road masks.
"""
import math
from pond_garden import plaza_polygons, square, steps
import json
from pathlib import Path
import shapely as sh
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union

ROOT=Path(__file__).resolve().parents[1]

def sections(data):
    a=data['site']
    sx,sy=data['road'][4]
    e,f=data['road'][5]
    x0,y0,x1,y1=a['登高场地']
    # The original west street is about 4 m east of the approved centre.
    # Keep the existing northern approach beside the gym and ease it across.
    west=[(64.44,24.85),(64.28,-25.7),(63.8,-40.2),(61.1,-64.8),(sx,-76.4),(sx,sy),(e,f)]
    north=[(sx,sy),(x0,sy),(151.71,sy),(158.,-82.3),(161.2,-81.21)]
    # South approach and a double return beneath the planted strip east of the residence.
    south=[(64.165,-125.732),(e,f),data['road'][6],data['road'][7],
           (172.6,-124.69),(175.66,-123.12),(178.2,-120.62),(179.93,-117.14),
           (180.66,-114.37),(182.39,-110.41),(184.91,-107.33),(187.63,-105.16),
           (190.49,-103.88),(193.56,-103.68)]
    around=[(155.001,26.768),(155.091,12.),(155.091,-67.85),(155.28,-69.77),(155.84,-71.54),
            (156.68,-73.15),(157.87,-74.57),(171.32,-88.02),(184.28,-100.98),
            (185.74,-102.14),(187.35,-102.98),(189.08,-103.5),(191.03,-103.68),(193.557,-103.68),(237.61,-103.68),(242.52,-102.81),(246.73,-101.745),
            (250.4,-99.91),(252.71,-97.47),(254.35,-94.13),(255.00,-89.42),
            (255.00,-41.8),(255.0,10.54),(254.41,27.069)]
    return {'西侧路':west,'消防场地接入':north,'公寓南路':south,'环景观湖路':around}

def join(roads,walk,plan,buildings,water):
    a=plan['site'];decks=plan['decks']
    tower=Polygon(a['主体']);lake=Polygon(plan['pond']['points'])
    stair=box(*a['楼梯间'])
    def strip(coords,width):return LineString(coords).buffer(width/2,quad_segs=8)
    paths=sections(plan)
    axes=unary_union([LineString(r)for r in paths.values()])
    # Preserve the older 9-block return at the branch. Restore the strip
    # removed at the top of the cut so there is no notch in the T.
    removal=unary_union([box(54.34,-121.6,260.33,20.99),box(60.85,-128.4,260.33,-121.6)])
    roads=roads.difference(removal)
    junction=strip([(47.5,-125.94),(64.165,-125.732),(92,-125.3),(131.316,-124.9),(129.88,-132.66)],5.2)
    retained=box(50,-131.6,63.9,-120.5)
    junction=junction.difference(retained)
    road=unary_union([axes.buffer(3.5,quad_segs=10),junction,box(*a['登高场地'])])
    # Kerb returns taper into the service road. Do not reduce clear width
    # inside the recesses for 19 marked stalls.
    road=road.buffer(5.8,quad_segs=10).buffer(-5.8,quad_segs=10).union(road)
    bays=unary_union([box(*a[k])for k in ('充电位','普通位')])
    feeds=unary_union([box(a['充电位'][0],a['充电位'][1],a['充电位'][2],-85.67),
                       box(63.66,a['普通位'][1],a['普通位'][2],a['普通位'][3])])
    new=unary_union([roads,road,feeds]).difference(buildings.buffer(.35))
    # Connect the two differing upper road widths without a transverse lip.
    reserved=unary_union([stair,tower]).buffer(.02)
    # Start with the paths to the two existing training buildings. The
    # earlier OSM-era work roads to the building pad are no longer used.
    walk=walk.difference(box(56.8,-127,259.08,21.52))
    plazas=[box(*a[k])for k in ('室外活动区','非机动车区','自行车区')]
    g=plan['garden']
    pits=[box(*square(p))for p in g['环路树池']]
    assert min(r.distance(new) for r in pits)>.21
    walks=[box(211.98,-97.681,230.02,-92.156),strip([(125,21.76),(127,4.2),(129,-3.81)],3.02),
           strip([(130,-22),(130,-29)],3.2),strip([(128,-58),(128,-67.49),(151.9,-67.49)],2.77),
           strip([(67,-103),(54,-103)],3.),strip([(64.3,-103),(74.1,-103),(74.1,-96.4),
           (82,-96.4),(82,-92.72),(108.1,-92.72),(108.1,-95.01),(114.5,-95.01)],1.38),
           strip([(73.9,-103),(74.2,-113.1),(84.16,-113.1),(84.16,-117.91),
              (92.1,-117.91),(92.1,-121.89)],1.55),
           strip([(92.1,-117.91),(109.63,-117.91),(109.63,-112.62),(114.45,-112.62)],1.61),
           strip([(99.21,-104.00),(99.21,-106.48)],2.34),
           strip([(108.05,-109.16),(114.22,-109.16)],2.4),
           strip([(86.55,-94.71),(86.55,-100.28),(91.44,-100.28),(91.44,-107.77),(98.,-107.77)],1.42),
           strip([(79.83,-102.86),(91.44,-102.86)],1.4),
           strip([(105.94,-94.71),(105.94,-106.24)],1.95),
           strip([(79.83,-102.86),(79.83,-96.4)],1.4),
           strip([(93.98,-117.91),(93.98,-113.82),(98.05,-113.82)],1.55),
           strip([(86.55,-94.71),(86.55,-92.44)],1.42),
           strip([(105.94,-94.71),(105.94,-91.06),(98.31,-91.06)],1.58).difference(bays),
           *[box(*g[k])for k in ('北岸横道','北岸中口','北岸东引')],
           box(204.956,11.22,210.6823,12.11),box(210.21,5.39,219.07,7.81),
           box(226.,7.84,232.45,13.4),box(232.4,4.4,236.71,8.11),
           box(234.5,11.7,240.17,15.02),box(239.83,-32.6,242.71,-26.75),
           strip([(237.9,-29.75),(244.66,-29.75)],3.19),
           strip([(248.65,-21.3),(249.01,-14.71),(248.26,-6.66),(248.26,.34)],2.08),
           strip([(175.61,-52.16),(180.66,-52.16)],4.94),
           strip([(161.29,19.97),(163.01,17.64),(167.42,15.34),(171.96,14.938),(183.21,14.938)],3.03),
           strip([(182.99,12.29),(178.91,11.89),(175.44,10.84),(172.89,8.38),(171.72,4.5),(171.21,1.14),(172.22,-1.11),(174.81,-2.39)],2.66),
           strip([(180.55,13.46),(180.55,8.23),(180.24,3.21)],1.874),
           strip([(235.13,14.13),(238.95,14.13),(244.11,15.89),(249.,20.49)],3.04),
           strip(g['东南步道中心'],2.448),strip(g['西南斜道中心'],2.662),
           strip([(235.15,-86.56),(239.96,-91.52),(243.1,-93.33),(246.25,-91.78),(248.73,-87.91),
                  (248.73,-78.05),(250.92,-78.05)],3.53),
           *[p.buffer(.61,join_style=2) for p in pits]]
    # A continuous margin surrounds each cut-out, without a detached patch of paving.
    walks.extend([new.buffer(2.83).intersection(box(157,-101.,252.,23.31)),
                  box(159.75,-70.,161.71,13.7),box(247.69,-83.16,250.,-1.09),
                  box(165.8,20.73,244.81,22.6)])
    from shapely import affinity
    for _,(x,y),ang,w,d in steps(plan):
        span=box(0.,-w*.5,d,w*.5)
        walks.append(affinity.translate(affinity.rotate(span,ang+math.pi,origin=(0.,0.),use_radians=True),x,y))
    for uid in (1318424862,1318424863):
        b=next(r for r in json.loads((ROOT/'data/buildings.json').read_text('utf8')) if r['id']==uid)
        walks.append(Polygon(b['points']).buffer(1.92,join_style=2))
    # North landing is 5.05 m from the marked rescue area. Southern door
    # and bicycle strips share one continuous apron with non-overlapping tops.
    apron=unary_union([tower.buffer(2.2,join_style=2),box(142.82,-92,153.63,-84.46),
                        box(115.56,-121.46,169.09,-115.22),stair.buffer(.93,join_style=2)])
    terraces=unary_union([box(*q) for k,q in {**decks,**plaza_polygons(plan)}.items()if k!='树池'])
    outside=unary_union([walk,*walks,*plazas,new.buffer(1.58).intersection(box(55.4,-127.5,259.04,22.32)),
                         apron,terraces])
    walk=outside.difference(reserved).difference(buildings.buffer(.01)).difference(lake.buffer(3.18))
    check={k:round(LineString(v).difference(new).length,4)for k,v in paths.items()}
    assert sum(check.values())==0 and road.distance(tower)>1.9 and new.intersection(bays).area>bays.area-.00001
    assert new.intersection(lake).area<.001 and new.distance(terraces)>.01, new.distance(terraces)
    for k in ('西平台','南平台','东平台'):
        assert not box(*decks[k]).intersects(water)
    assert not bays.intersects(stair) and walk.intersection(stair).area<.00001
    report={'道路中心线_m':paths,'道路中心线未覆盖_m':check,'登高与北墙间距_m':round(box(*a['登高场地']).distance(tower),3),
       '车位面积_m2':round(bays.area,2),'新公寓距沥青_m':round(tower.distance(new),3),
       '水面距沥青_m':round(lake.distance(new),3),'步道与西侧楼梯间交叠_m2':round(walk.intersection(stair).area,6),
       '新路至平台最小间距_m':round(new.distance(terraces),3),
       '用途':'批后总图路口和轮廓约束。西路由原图北口过渡至南端，两端保持原网络连接。转弯弧、路缘、步道、地坪和未标尺寸推估。'}
    (ROOT/'reports/公寓场地与景观湖.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    return new,walk

def filter_garden(plant,bush,plan,layers,buildings):
    """Preserve the existing seed sequence and screen movers only in this precinct."""
    a=plan['site'];d=plan['decks']
    tools=[box(*q)for k,q in {**d,**plaza_polygons(plan)}.items() if k!='树池']
    def layer(k):
        return unary_union([Polygon(m['points'],m['holes'])for m in layers[k]])
    mask=box(51.3,-134.2,261.2,23.64)
    places=unary_union([buildings,layer('asphalt'),layer('walkFinal'),layer('pondwalk'),layer('water').buffer(3.34),
             *tools,box(*a['楼梯间']),box(68.73,-116,71.63,-91.31),box(71.14,-95.,104.97,-91.74),
             box(212,-99.21,230.03,-92.11),box(113,-119,171.04,-84.42)]).intersection(mask)
    src=[len(plant),len(bush)]
    def clear(ps,pad):
        m=places.buffer(pad).intersection(mask)
        sh.prepare(m)
        return [q for q in ps if not sh.intersects_xy(m,*q[:2])]
    plant=clear(plant,1.24);bush=clear(bush,.75)
    # Loose tree symbols beyond the south bend are not surveys. Use only
    # points with dry ground, well inside the boundary, and no stem conflicts.
    def stem(x,y,h,style='green'):
        if places.distance(Point(x,y))<1.5 or layer_site.distance(Point(x,y))<1.2:return
        if any(math.hypot(x-u,y-v)<4.6 for u,v,*_ in plant):return
        plant.append((x,y,h,style))
    site=json.loads((ROOT/'data/site.json').read_text('utf8'))
    layer_site=Polygon(site['boundary']['points']).exterior
    for i,(x,y) in enumerate([(191.7,-113.2),(198.9,-111.6),(207.7,-112.3),(217.,-113.4),(226.,-113.9),
                              (237.,-115.6),(246.,-115.3),(252.4,-111.2),(176.36,-101.2),(174.1,-112.4),
                              (79.44,-109.18),(94.99,-113.36),(83.05,-105.63),(88.31,-109.3)]):
        if Polygon(site['boundary']['points']).contains(Point(x,y)):
            stem(x,y,6.6+(i*1.637)%2.21,'green' if i%5 else 'gold')
    print('South-east planting update',src,'to',[len(plant),len(bush)])
    return plant,bush
