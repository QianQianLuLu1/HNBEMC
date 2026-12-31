"""Court at the inferred scene 43 station. All dimensions in metres.
The previous western loop was estimated. No source OSM way crosses this cut.
Read the grass corners on f/r, independently of the fixed west stair readings.
"""
from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[1]
# Reference boundary of the grassy islands in signed campus coordinates.
OLD=(113.,100.)
LOOP=[(113,100),(113,121),(112.565,126.4),(109.4,134.4),(104.02,145.6),
      (102.01,151.31),(101.681,156.61),(101.681,198.62),(102.191,201.91),
      (103.515,204.2),(105.342,205.446),(108.1,206),(120.1,206)]
# Near field 43_f & 43_r. West return through a continuous concrete crossing.
SOUTH,NORTH=173.076,179.712
WALK_X=119.294
FRONT_TREES=[(108.592,169.891,8.09),(109.219,164.12,5.27),(106.87,183.193,10.55)]
SPURS=[(106.947,172.492),(106.91,188.08)]
EDGE=(113.47,116.64,159.36,162.165)
ANNEX=[(113.47,153.90),(123.935,153.90),(123.935,159.36),(113.47,159.36)]
LOBBY=[(113.33,162.25),(116.91,162.25),(WALK_X,SOUTH),(115.921,SOUTH)]
AXIS=[(104.251,147.97),(106.332,147.97),(106.332,SOUTH),(104.251,SOUTH)]

def regrade(street,walk,site,buildings):
    import shapely as sh
    win=sh.box(94,122.1,118.32,212)
    assert all(not sh.LineString(w['points']).intersects(win) for w in site['ways'])
    assert buildings.disjoint(win)
    arm=sh.LineString(LOOP).buffer(2.4,quad_segs=6)
    at=sh.box(108,120,118.32,206.01)
    street=street.difference(at).union(arm)
    # Discard old western sidewalks, restore the diagonal connection to 128.
    erased=sh.box(108.63,120,117.309,206.01)
    walk=walk.difference(erased).union(arm.buffer(1.88))
    garden=sh.box(106.25,154.,134.2,190.04)
    walk=walk.difference(garden)
    paths=[sh.box(112.41,126.53,118.4,129.48),
        sh.box(103.929,SOUTH,134.65,NORTH),sh.box(WALK_X,166.844,122.26,189.18),
        sh.box(WALK_X,169.90,132.31,184.09),sh.box(122.24,172.37,135.94,180.97),
        sh.box(119.96,155.35,134.9,156.87),sh.Polygon(LOBBY),sh.Polygon(AXIS),
        sh.box(112.892,147.948,114.805,154.0),sh.box(105.64,147.96,120.77,150.21)]
    walk=walk.union(sh.union_all(paths)).difference(sh.Polygon(ANNEX))
    assert arm.disjoint(buildings)
    return street,walk

def planting(plants,bushes):
    # Three procedurally seeded stems sat on the inferred road. Re-site these
    # on the inner return, where the panorama records three young trees.
    move={(102.14,169.97):FRONT_TREES[0],(102.17,190.37):FRONT_TREES[1],
          (104.67,181.05):FRONT_TREES[2]}
    out=[];count=0
    for x,y,h,k in plants:
        if (x,y) in move:
            x,y,h=move[x,y];k='green';count+=1
        # Clear the new outer sidewalk. These are unmeasured stems.
        if (x,y)==(98.7,199.2):x=96.15
        if (x,y)==(107.24,128.58):x=104.88
        out.append((x,y,h,k))
    assert count==3
    return out,[(95.901 if 99.8<x<99.9 and 196.8<y<197. else
                 94.627 if 97.2<x<97.3 and 193.3<y<193.5 else x,y,*vals)
                for x,y,*vals in bushes]

def report():
    import shapely as sh
    x,y,az=json.loads((ROOT/'reports/时新楼方位复核.json').read_text('utf8'))['六点联合拟合_XY及方位角']
    # Coordinates in this table are observations used for design, not tests.
    reads=[('f','南缘近角',320,574,(WALK_X,SOUTH,.029)),('f','南缘通道西角',537,519,(115.921,SOUTH,.029)),
           ('r','北缘近角',577,601,(WALK_X,NORTH,.029)),('r','北缘远角',195,454,(106.45,NORTH,.029)),
           ('f','低翼入口西柱下端',331,443,(113.47,162.165,.122)),
           ('f','低翼入口东柱下端',249,444,(116.64,162.165,.122)),
           ('f','白色灯杆',693,457,(*SPURS[0],0.)),('r','白色灯杆',410,437,(*SPURS[1],0.))]
    reads.extend((k,'树干底端',u,v,(a,b,0.))for (a,b,h),(k,u,v)in zip(FRONT_TREES,[('f',581,454),('f',440,440),('r',308,442)]))
    checks=[]
    for k,name,u,v,p in reads:
        t=math.radians(az+90*'frbl'.index(k))
        s,c=math.sin(t),math.cos(t)
        offset=(1.698-p[2])*400/(v-400)
        raw=[x+(s+c*(u-400)/400)*offset,y+(c-s*(u-400)/400)*offset]
        a,b,z=p
        d=(a-x)*s+(b-y)*c
        uv=[400+400*((a-x)*c-(b-y)*s)/d,400+400*(1.698-z)/d]
        checks.append(dict(面='43_'+k,标志=name,读数_px=[u,v],水平面回投_m=[round(e,3)for e in raw],
            构建坐标_m=p,构建残差_px=round(math.dist((u,v),uv),2)))
    note={'位置':'时新楼候选西侧，图上无道路测线。局部替换上版推绘西支路，东西边界仍与原道路相接。',
          '限制':'全景 43 西入口与图书馆角点共用定姿。可见草地边缘、低檐、支柱、两棵近树及灯杆，地面近似水平。附属房进深、背向构造、植被尺寸及支路线形均为推测。本表用于方案约束，另列于固定 820 点以外。', 
          '新支路线':LOOP,'原推绘线X':113,'照片补读':checks,
          '通道估计宽_m':round(NORTH-SOUTH,3)}
    (ROOT/'reports/西侧草坪与低翼.json').write_text(json.dumps(note,ensure_ascii=False,indent=1),'utf8')
