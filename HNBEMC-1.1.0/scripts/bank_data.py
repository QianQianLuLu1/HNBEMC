"""Compute shore grades and the two promenade sections with system Shapely."""
from site_sections import LAKE_LEVEL,POND_LEVEL,BANK_WIDTH,LOOKOUT,BOARDWALK,JOG_LANE
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
import shapely as sh
import math,json,random
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'data'

def shoal(poly):
    """Horizontal water, carrying distance from the same perimeter as the bank.
    Coarse in open water. Shared adjacent contours prevent shading seams."""
    strips=[poly]
    for d in (1.62,4.2,9.3,16.6,26.4):
        strips.append(poly.buffer(-d,quad_segs=3))
    strips=[s.segmentize(5.11 if i<3 else 9.66) for i,s in enumerate(strips)]
    coords={};points=[];tri=[]
    for i,p in enumerate(strips):
        mask=p.difference(strips[i+1]) if i<len(strips)-1 else p
        for t in sh.get_parts(sh.constrained_delaunay_triangles(mask)):
            idx=[]
            for x,y in list(t.exterior.coords)[:-1]:
                key=(round(x,5),round(y,5))
                if key not in coords:
                    coords[key]=len(points)
                    points.append([*key,round(poly.exterior.distance(Point(key)),4)])
                idx.append(coords[key])
            if len(set(idx))==3:tri.append(idx if t.exterior.is_ccw else idx[::-1])
    faces=sh.polygons(sh.get_coordinates(sh.points(points)).take(tri,axis=0))
    area=float(sh.area(faces).sum())
    assert abs(area-poly.area)<.05 and sh.is_valid(faces).all()
    return dict(vertices=points,faces=tri,area=round(area,4))

def bankside(out,water,roads,walk,routes,decks):
    """Place planting at the triangulated grade. Projected vegetation is a
    guide to patches of foliage, never a survey of individual trees."""
    from align_lake import back
    from shapely import STRtree
    cam=json.loads((D.parent/'reports/东湖柱面航拍复核.json').read_text('utf8'))['中心柱面投影']
    c=next(v for k,v in cam.items() if k.startswith('机位_XYZ'))
    observations=[(680,611,'autumn',4.17),(720,633,'green',4.69),(752,653,'autumn',4.16),
        (792,693,'autumn',5.78),(827,707,'round',4.981),(876,743,'gold',6.723),
        (907,748,'green',6.02),(940,763,'green',5.16),(962,748,'autumn',5.39),
        (1006,781,'round',4.67),(1030,775,'green',6.56),(1080,765,'autumn',3.91),
        (1108,736,'gold',5.33),(1137,772,'autumn',4.12),(1173,748,'autumn',4.42),
        (1212,735,'green',5.37),(1243,718,'autumn',5.72),(1278,735,'green',6.47),
        (1341,712,'autumn',4.92),(1419,691,'green',6.43),(1479,620,'autumn',6.372),
        (564,542,'round',3.919),(496,545,'round',3.15)]
    prof=out['slopes']['lake']
    verts=prof['vertices']
    faces=prof['faces']
    polys=[Polygon([verts[i][:2] for i in t])for t in faces]
    index=STRtree(polys)
    def grade(p):
        for k in index.query(p,predicate='intersects'):
            (a,b,h0),(u,v,h1),(x,y,h2)=(verts[i]for i in faces[k])
            det=(v-y)*(a-x)+(x-u)*(b-y)
            if abs(det)<1e-10:continue
            t=((v-y)*(p.x-x)+(x-u)*(p.y-y))/det
            s=((y-b)*(p.x-x)+(a-x)*(p.y-y))/det
            return t*h0+s*h1+(1-t-s)*h2
        return -.025
    shore=Polygon(out['waters']['lake']['points'])
    restricted=unary_union([water.buffer(1.032),roads.buffer(.719),walk.buffer(.147),
                            routes.buffer(.713),*(p.buffer(.869) for p in decks)])
    sh.prepare(restricted)
    previous=[Point(x,y)for x,y,h in out['groves']]+[Point(x,y) for x,y in
        [(-363.4,19.43),(-380.78,45.1),(-392.22,53.5),(-361.6,34.66),(-363.25,10.2),
         (-364.04,13.2),(-398.1,82.1),(-473.83,29.7),(-471.6,19)]]
    rng=random.Random(50043)
    shrubs=[]
    def patch(p,count):
        for j in range(count):
            a=rng.random()*6.2832;d=rng.uniform(.67,2.758)
            q=Point(p.x+d*math.cos(a),p.y+d*math.sin(a))
            if (restricted.intersects(q) or shore.distance(q)>14.83 or
                    any(q.distance(old)<.598 for old in shrubs)):continue
            shrubs.append(q)
            out['understory'].append([round(q.x,3),round(q.y,3),round(grade(q)-.041,4),
                round(rng.uniform(.418,.954),3),round(rng.uniform(.402,.915),3),
                'red' if rng.random()<.291 else 'green'])
    out['saplings']=[];out['understory']=[]
    for u,v,kind,h in observations:
        x,y=back(c,(u,v),-.40)
        for i in range(151):
            t=2.39996*i;d=.284*math.sqrt(i)
            p=Point(round(x+d*math.cos(t),3),round(y+d*math.sin(t),3))
            if (not restricted.intersects(p) and shore.distance(p)<13.61 and
                    all(p.distance(old)>2.93 for old in previous)):
                z=grade(p)
                previous.append(p)
                out['saplings'].append([p.x,p.y,round(z-.044,4),h,kind,[u,v]])
                patch(p,3+i%5)
                break
    for i,(x,y,a,k,focus)in enumerate(out['drifts']['lake']):
        if focus and i%3!=0:patch(Point(x+math.sin(a)*2.32,y-math.cos(a)*2.32),7)
    # Add low cover near the bridge and the opposite bank below the bend.
    for x,y in [(-380,45),(-383.75,47.7),(-389.94,50.95),(-393.41,50.4),(-396.482,53.42),
                (-399.08,54.47),(-403.72,55.82),(-406.22,57.03),(-410.74,58.75)]:patch(Point(x,y),12)

def shore_data(s,water,roads,walk):
    geoms={k:Polygon(s[k]['points']) for k in ('lake','south','pool')}
    def poly(f):return [[round(a,4),round(b,4)] for a,b in list(f.coords)[:-1]]
    def resample(p,step):
        line=LineString(p)
        n=math.ceil(line.length/step)
        return [[round(a,4),round(b,4)] for a,b in [line.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]]
    def path(p,w):return LineString(p).buffer(w/2,join_style=1,cap_style=2)
    def polygons(g):
        if g.geom_type=='Polygon':
            if g.area>.0001:yield g
        elif hasattr(g,'geoms'):
            for p in g.geoms:yield from polygons(p)
    def patches(g):return [dict(points=poly(r.exterior),holes=[poly(h) for h in r.interiors]) for r in polygons(g)]
    # White viewing decks and the blue jog lane are picked from the November
    # panorama. Their end stations follow the supplied lake outline and park road.
    lines=[
        [(-366.2,-.65),(-364.15,3.7),(-361.54,9.41),(-360.34,12.26),(-359.50,17.61),(-360.33,22.59),(-362.61,31.17),(-365.91,41.53),(-369.28,48.39),(-376.66,57.45)],
        [(-366.2,-.65),(-367.57,-4.12),(-369.07,-10.88),(-371.50,-26.3),(-371.44,-34.8),(-369.31,-47.11),(-365.64,-65.22),(-362.57,-78.04),(-360.464,-91.91),(-359.481,-102.73),(-359.91,-112.24),(-361.72,-130.82),(-360.466,-150.54),(-357.61,-162.2),(-353.31,-173.5)],
        [(-366.04,5.812),(-367.439,11.31),(-365.731,18.41),(-366.43,22.122),(-368.74,29.1),(-372.42,36.54),(-374.98,39.03)],
    ]
    # Keep deck offsets at both approaches continuous with the main walk.
    spurs=[[lines[2][0],(-362.7,6.44)],[lines[2][-1],(-365.81,41.48)],
           [(-369.16,22.32),(-366.31,22.51),(-360.43,22.62)],[(-367.86,27.17),(-364.33,25.88)]]
    from site_sections import lake_walk
    west=[(a[:2],b[:2]) for a,b in lake_walk(s)]
    decks=[Polygon([p for p,q in parts]+[q for p,q in reversed(parts)]) for parts in (LOOKOUT,BOARDWALK,west)]
    assert all(p.is_valid and not roads.intersects(p) for p in decks)
    park=LineString(next(w['points'][:11] for w in s['ways'] if w['id']==274653925))
    narrow=box(-384,JOG_LANE[0],-350,1.45)
    # A darker shoulder follows the asphalt to the triangular start of
    # the blue lane. The pale paved spur is confined to the lookout.
    turn=[(-366.2,-.65),(-366.057,-3.635),(-369.773,-29.872),(-368.492,-41.833),
          (-362.487,-69.918),(-362.15,-73.69),(-362.57,-78.04)]
    neck=path(turn,1.442).intersection(narrow)
    routes=unary_union([path(lines[0],2.84),neck,path(lines[1],2.84).difference(narrow),
                        path(lines[2],2.47)]+[path(p,2.41) for p in spurs])
    routes=routes.difference(roads.buffer(.45)).difference(unary_union(decks))
    blue=routes.intersection(box(-380,JOG_LANE[1],-351,JOG_LANE[0]))
    trail=routes.difference(blue)
    out={'promenade':patches(trail),'blue':patches(blue),'decks':patches(unary_union(decks)),
         'lines':[resample(p,1.9) for p in lines[:3]],'waters':{},'slopes':{},'drifts':{},'groves':[],
         'source':'lake.jpg 2025-11-22 及 OSM 水域。校内景观湖采用 2024 年批后总图内岸线。水位、坡度、栈道尺寸和岸石位置为图像估算。'}
    out['clearance']=patches(unary_union([routes,*decks]).buffer(.67,quad_segs=4))
    out['shoal']=shoal(geoms['lake'])
    out['pool_shoal']=shoal(geoms['pool'])
    out['shoulder']=patches(trail.intersection(narrow))
    out['trailStone']=patches(trail.difference(narrow))
    out['dashes']=[]
    for side in (-1,1):
        line=park.offset_curve(side*1.979,quad_segs=4)
        for i in range(0,int(line.length*2)-4,4):
            seg=[line.interpolate((i+j)/2)for j in (0,2)]
            if all(-168<v.y<47.31 and roads.contains(v) for v in seg):
                out['dashes'].append([[round(v.x,4),round(v.y,4)]for v in seg])
    # We join every generated section to its neighbouring contour with
    # constrained triangles, to preserve small inlets, corners and holes.
    rng=random.Random(7463)
    no_grove=unary_union([walk.buffer(.71),routes.buffer(1.53),*(d.buffer(1.68) for d in decks)])
    sh.prepare(no_grove)
    for name,g in geoms.items():
        if name=='pool':
            import json
            from pathlib import Path
            decks_local=json.loads((Path(__file__).resolve().parents[1]/'data/east_plan.json').read_text('utf8'))['decks']
            clear_platform=box(*decks_local['北台']).buffer(4.65)
        level=POND_LEVEL if name=='pool' else LAKE_LEVEL
        out['waters'][name]=dict(level=level,points=poly(g.exterior))
        bands=[(-.48,level-.42),(.0,level-.029),(.52,level*.84),(1.75,level*.38),(BANK_WIDTH+.13,-.019)]
        # All elevation assignments use a shared dictionary at each contour.
        profiles=[g.buffer(d,quad_segs=6).segmentize(2.48) for d,z in bands]
        coords={};points=[];tri=[];mats=[]
        for i in range(1,len(profiles)):
            diff=profiles[i].difference(profiles[i-1])
            for p in sh.get_parts(sh.constrained_delaunay_triangles(diff)):
                a=poly(p.exterior);idx=[]
                for q in a:
                    key=tuple(q)
                    if key not in coords:
                        pt=Point(*key)
                        k=i if profiles[i].boundary.distance(pt)<.00018 else i-1
                        z=bands[k][1]
                        if k in (2,3):z+=rng.uniform(-.037,.043)
                        coords[key]=len(points);points.append([*key,round(z,4)])
                    idx.append(coords[key])
                if len(set(idx))<3:continue
                if not p.exterior.is_ccw:idx=idx[::-1]
                tri.append(idx);mats.append(0 if i<=3 else 1)
        out['slopes'][name]=dict(vertices=points,faces=tri,material=mats)
        near=unary_union([routes.buffer(.46),roads.buffer(.72),*decks,box(-464,54,-363,79)])
        ls=g.exterior
        plants=[]
        step=2.02 if name=='lake' else 2.59
        for i in range(round(ls.length/step)):
            d=i*step;point=ls.interpolate(d)
            x,y=point.coords[0]
            if abs(y)>386 or not -531<x<273:continue
            a=ls.interpolate((d-.49)%ls.length);b=ls.interpolate((d+.49)%ls.length)
            theta=math.atan2(b.y-a.y,b.x-a.x)
            def shore(t):return Point(x+math.sin(theta)*t,y-math.cos(theta)*t)
            if near.distance(point)<.38 or (name=='pool' and clear_platform.intersects(point)):continue
            focal=-412<x<-349 and -172<y<55
            if i%3==0 or (focal and rng.random()<.3):
                plants.append([round(x,3),round(y,3),round(theta,4),i%57,focal])
            p=shore(rng.uniform(3.72,6.7))
            if (i%4==0 and not near.intersects(p) and not no_grove.intersects(p)
                and -471<x<-345 and -216<y<244):
                out['groves'].append([round(p.x,3),round(p.y,3),round(rng.uniform(4.9,10.1),2)])
        out['drifts'][name]=plants
    bankside(out,water,roads,walk,routes,decks)
    (D/'bank.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('Shore grade mesh:',sum(len(b['faces']) for b in out['slopes'].values()),'triangles')
    return unary_union([routes,*decks])
