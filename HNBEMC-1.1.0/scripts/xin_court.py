"""South entrance of Zhixin Hall. Frame tied to the saved south wall and portal.

The rectangular modelled driveway predates the corrected building and door.
Retain its extent only for comparison. The new apron is an image estimate.
"""
from math import hypot
from site_sections import XIN_PORTAL

OLD=(-50.65,99.23,11.43,17.67)
STEP=.34
STAIR_FRONT=XIN_PORTAL[2]+.223+4*STEP+.173
JOINT=.012
APRON_WIDTH=27.36
APRON_FRONT=10.34
RAIL_OFFSET=8.76
RAIL_CENTERS=(-9.528,9.528)
CONTACT_Y=80.74
RAMP_START=83.39
RAMP_END=85.78
SLOPE_WINDOW=(-68.,-39.5)


def grade(x,y):
    """A short linear crossfall to meet the asphalt, inferred from the two levels."""
    from road_skin import LEVELS
    top=LEVELS['apron']
    if SLOPE_WINDOW[0]<x<SLOPE_WINDOW[1] and CONTACT_Y-.001<=y<RAMP_END:
        return LEVELS['asphalt']+(top-LEVELS['asphalt'])*max(0.,y-RAMP_START)/(RAMP_END-RAMP_START)
    return top


def sections():
    import shapely as sh
    return [sh.LineString([(a,y),(b,y)]) for a,b,y in (
        (-59.,-48.60,RAMP_START),(*SLOPE_WINDOW,RAMP_END))]


def layout(buildings):
    south=next(p for p in buildings if str(p['id'])=='1318424868')
    (x,y),(u,v)=south['points'][1:3]
    l=hypot(u-x,v-y)
    tx,ty=(u-x)/l,(v-y)/l
    def world(a,d):
        return x+a*tx+d*ty,y+a*ty-d*tx
    a,w,d,_=XIN_PORTAL
    def area(lo,hi,front,back):
        return [world(i,j) for i,j in ((lo,front),(hi,front),(hi,back),(lo,back))]
    wall=area(a-APRON_WIDTH/2,a+APRON_WIDTH/2,APRON_FRONT,STAIR_FRONT)
    steps=area(a-(w+.537)/2,a+(w+.537)/2,STAIR_FRONT,0.)
    centres=[world(a+side*(5.191+1.91*j),d+2.37) for side in (-1,1) for j in range(4)]
    mouth=area(a-(w+.537)/2,a+(w+.537)/2,STAIR_FRONT,STAIR_FRONT-.345)
    x,y,w,d=OLD
    return {'前坪':wall,'门廊及台阶':steps,'末级':mouth,'石球':centres,
            '旧铺面':[(x-w/2,y-d),(x+w/2,y-d),(x+w/2,y),(x-w/2,y)]}


def seal(f):
    """A flush joint follows the actual millimetre-snapped paving edge."""
    from kit import ROOT,bpy,slab,addmat
    from road_skin import LEVELS
    import json
    phase='Final' if bpy.context.scene.get('构建阶段')=='final' else 'Stage'
    sheet=json.loads((ROOT/'data'/('hardscape'+phase+'.json')).read_text('utf8'))['apron']
    u,w,_,_=XIN_PORTAL
    half=(w+.537)/2
    left,right=[f.pos(u+s*half,STAIR_FRONT-JOINT,0)[:2] for s in (-1,1)]
    line=[]
    for x,y,z in sheet['vertices']:
        a=(x-f.x)*f.c+(y-f.y)*f.s-u
        d=(x-f.x)*f.s-(y-f.y)*f.c
        if abs(a)<=half+.001 and abs(d-STAIR_FRONT)<.001:line.append((a,x,y))
    line.sort()
    assert abs(line[0][0]+half)<.001 and abs(line[-1][0]-half)<.001
    addmat('xinSeal','#79776D',.844)
    slab([(x,y) for a,x,y in line]+[right,left],0.,LEVELS['apron'],'xinSeal')


def guards(f):
    from kit import addmat
    from road_skin import LEVELS
    # Two short white movable fences visible at the outer ends of the
    # entrance. Keep the centre open. Feet bear on the paving.
    z=LEVELS['apron']
    addmat('xinRail','#F2F1E9',.418,.215)
    for side in RAIL_CENTERS:
        u=XIN_PORTAL[0]+side
        for k in (-1,1):
            f.block(u+k*3.124,RAIL_OFFSET,z+.036,.19,.578,.072,'xinRail')
            f.block(u+k*3.124,RAIL_OFFSET,z+.386,.089,.089,.628,'xinRail')
            f.block(u+k*3.124,RAIL_OFFSET,z+.725,.118,.118,.05,'xinRail')
        for h in (.164,.619):
            f.block(u,RAIL_OFFSET,z+h,6.159,.062,.062,'xinRail')
        for j in range(26):
            f.block(u+(j-12.5)*.234,RAIL_OFFSET,z+.3915,.031,.041,.393,'xinRail')


NAME='知新楼｜南门石球与白色短栏'


def build(rows):
    from kit import group,flush
    from buildings import Wall
    from dressed_stone import bollard
    south=next(p for p in rows if str(p['id'])=='1318424868')
    group(NAME,'校园设施',{'依据':'校方 zhixin.jpg。短栏位置和形制结合照片估计。'})
    guards(Wall(*south['points'][1:3]))
    for x,y in layout(rows)['石球']:bollard(x,y,'知新楼')
    flush()


def include(masks,buildings,walk):
    import shapely as sh
    from site_sections import XIN_BEDS
    p=layout(buildings)
    new,steps,old=[sh.Polygon(p[k]) for k in ('前坪','门廊及台阶','旧铺面')]
    south=sh.Polygon(next(b['points'] for b in buildings if str(b['id'])=='1318424868'))
    beds=sh.union_all([sh.box(x0,y0,x1,y1) for x0,x1,y0,y1 in XIN_BEDS])
    assert new.disjoint(beds) and new.disjoint(south)
    assert new.intersection(steps).area<1.e-8
    assert all(new.covers(sh.Point(xy).buffer(.30))for xy in p['石球'])
    # Tie into the existing street at an unkerbed opening.
    corner0,corner1=p['前坪'][:2]
    left=(corner0[0]+corner1[0])/2
    # Meet the actual southwest pedestrian return tangentially. The
    # western tangent also removes the square nib on the grass.
    edge=sh.LineString([(left-7.,CONTACT_Y),(left-3.,CONTACT_Y)])
    foot=sh.set_precision(walk,.001).intersection(edge)
    start=round(foot.bounds[0],3)
    high=min(corner0[1],corner1[1])+.12
    def west(t):
        s=1.-t
        return (s**3*start+3*s*s*t*(start+.54)+3*s*t*t*(-57.53)+t**3*(-60.07),
                s**3*CONTACT_Y+3*s*s*t*82.247+3*s*t*t*84.946+t**3*high)
    strip=sh.Polygon([(start,CONTACT_Y),(left+4.754,CONTACT_Y),(left+4.754,high)]
                         +[west(k/18) for k in range(18,0,-1)])
    assert strip.intersects(masks['asphalt'])
    masks['roadedge']=masks['roadedge'].difference(strip)
    masks['void']=masks['void'].union(steps)
    masks['apron']=sh.union_all([masks['apron'],new,strip.difference(masks['asphalt'])])
    return {**p,'接道和前坪轮廓':list(strip.union(new).difference(masks['asphalt']).exterior.coords)[:-1],
        '顺坡Y与Z_m':[[y,grade(left,y)] for y in (CONTACT_Y,RAMP_START,RAMP_END)],
        '旧铺面进入楼栋基底_m2':round(old.intersection(south).area,5),
        '旧铺面进入门廊及台阶_m2':round(old.intersection(steps).area,5),
        '新前坪至楼栋_m':round(new.distance(south),5),'新前坪至花坛_m':round(new.distance(beds),5),
        '做法':'北边沿知新楼南门末级踏步，东、西避开两侧花坛。南端接既有车道。旧矩形、侧石和覆盖台阶的网格标线已移除。参考 zhixin.jpg，前坪及白色短栏尺度为影像推估。'}


def verify(saved,record,buildings,report):
    """Compare the as-saved step footprint, grout and street, in plan."""
    from itertools import combinations
    import shapely as sh
    from site_sections import XIN_BEDS
    stair=record['知新楼门廊台阶']
    def outline(key):return sh.coverage_union_all([sh.Polygon(v) for v in stair[key+'底面各片XY']])
    steps,grout=outline('台阶'),outline('填缝')
    nominal=sh.Polygon(report['前坪'])
    apron,=[q for q in sh.get_parts(saved['apron'])if q.contains(nominal.centroid)]
    garden=sh.union_all([sh.box(x,y,u,v)for x,u,y,v in XIN_BEDS])
    assert steps.is_valid and grout.is_valid
    assert steps.intersection(apron).area==0. and apron.disjoint(buildings)
    assert not apron.intersects(garden)
    # A 12 mm joint follows the exact row of grid stations, including
    # intermediate vertices at the ends of other surface masks.
    joint=steps.boundary.intersection(grout.boundary.buffer(.00002))
    # Saved street points are rounded to 1 mm. Retain the more precise
    # seal inside the step assembly and bound its distance to the road grid.
    edge=grout.boundary.intersection(apron.boundary.buffer(.00002))
    assert abs(joint.length-(XIN_PORTAL[1]+.537))<.001 and abs(edge.length-joint.length)<.002
    assert apron.intersection(grout).area<.0004
    assert nominal.buffer(-.002).difference(apron.union(grout)).area<.001
    access=apron.boundary.intersection(saved['asphalt'].boundary)
    assert access.length>7. and sh.line_merge(access).geom_type=='LineString'
    spheres=record['石球'][NAME]
    posts=record['短栏支脚']
    assert len(posts)==4 and len(spheres)==8
    pads=[sh.box(x-w/2,y-h/2,x+w/2,y+h/2)for x,y,w,h in (q['底座XY及跨度_m'] for q in spheres)]
    pads.extend(sh.Polygon(q['支脚XY'])for q in posts)
    assert all(apron.contains(p)for p in pads)
    distance=min(a.distance(b) for a,b in combinations(pads,2))
    assert distance>.01
    return {'旧矩形压楼_m2':report['旧铺面进入楼栋基底_m2'],
            '旧矩形压门廊台阶_m2':report['旧铺面进入门廊及台阶_m2'],
            '新前坪含接道_m2':round(apron.area,5),'压楼_m2':round(apron.intersection(buildings).area,6),
            '压台阶_m2':round(apron.intersection(steps).area,6),'离花坛_m':round(apron.distance(garden),5),
            '接沥青共边_m':round(access.length,5),'收口缝靠台阶边长_m':round(joint.length,5),
            '填缝宽度_m':JOINT,'填缝与取整前坪交叠_m2':round(apron.intersection(grout).area,7),
            '石球底座数':len(spheres),'短栏支脚数':len(posts),
            '底座最小间距_m':round(distance,5),'底座至铺装边最小间距_m':round(apron.boundary.distance(sh.union_all(pads)),5),
            '口径':'旧矩形按旧前坪配置投影到现楼体与门廊参考外包。新前坪取存档铺装顶面，含接道。石球使用底圈外接框，短栏用四角。接道边长不等于通行宽度。','通过':True}
