"""A common, flush interface for the campus and outer OSM windows.
Both road layers keep their own detail, but are split on the same frame.
"""
from pathlib import Path
import json

BOUNDS=(-555.,-363.,512.,342.)
FAR_ROAD='校外远景｜沥青路面'
FAR_WALK='校外远景｜沿线人行道'
GROUND_Z={'asphalt':.042,'walk':.029}
NAMES={'asphalt':FAR_ROAD,'walk':FAR_WALK}
ROOT=Path(__file__).resolve().parents[1]

def edges(site):
    import shapely as sh
    frame=sh.box(*BOUNDS)
    points=[]
    for r in site['ways']:
        if r['kind']in ('footway','cycleway','pedestrian'):continue
        for p in (r['points'][0],r['points'][-1]):
            if frame.boundary.distance(sh.Point(p))<.001:
                points.append((r['id'],p))
    return points

def trim(masks):
    import shapely as sh
    window=sh.box(*BOUNDS)
    for k in ('asphalt','roadedge','walk'):
        if k in masks:masks[k]=masks[k].intersection(window)

def far(rows):
    import shapely as sh
    from road_paint import triangles
    def load(name):return sh.union_all([sh.Polygon(p['points'],p['holes'])for p in rows[name]])
    frame=sh.box(*BOUNDS)
    roads,paths=load('roads'),load('walk')
    baseline=sh.union_all([sh.Polygon(p['points'],p['holes'])for p in
        json.loads((ROOT/'data/grounds.json').read_bytes())['layers']['asphalt']])
    history={'街区沥青与主区底图沥青_m2':round(roads.intersection(baseline).area,6),
             '街区沥青与街区步道_m2':round(roads.intersection(paths).area,6)}
    hard=sh.set_precision(roads.difference(frame),.001)
    walk=sh.set_precision(paths.difference(frame),.001).difference(hard)
    # The context sidewalk used to extend under every asphalt surface.
    # Keep narrow islands only where they have a meaningful width.
    walk=sh.union_all([p for p in sh.get_parts(walk)if p.area>.015 and not p.buffer(-.024).is_empty])
    # Very acute wedges between the two directions of an arterial were
    # assigned sidewalk material. Pair edges within 0.30 m on long strips,
    # without changing the outer footprint or covering new land.
    h,p=sh.set_precision(hard,0),sh.set_precision(walk,0)
    footprint=h.union(p)
    gaps=h.buffer(.15,join_style=2).buffer(-.15,join_style=2).difference(h)
    narrow=[f for f in sh.get_parts(gaps)if f.area>.25 and f.length>21]
    hard=sh.set_precision(h.union(p.intersection(sh.union_all(narrow))),.001)
    walk=sh.set_precision(footprint,.001).difference(hard)
    history['窄缝并入沥青处数']=len(narrow)
    history['窄缝并入沥青_m2']=round(float(hard.difference(h).area),6)
    assert sh.coverage_is_valid(sh.get_parts([hard,walk]))
    assert sh.set_precision(hard.union(walk),0).symmetric_difference(footprint).area<.0001
    faces={}
    for k,v in [('asphalt',hard),('walk',walk)]:
        v=sh.set_precision(v,.001)
        assert v.is_valid
        faces[k]=triangles(v)
    rows['surfaces']=faces
    rows['frame_history']=history
    return hard

def compare(site,near,far):
    import shapely as sh
    whole=near['asphalt'].union(far['asphalt'])
    separation={k:round(far[k].intersection(sh.union_all(list(near.values()))).area,8)
                for k in ('walk','asphalt')}
    separation['外景沥青与步道']=round(far['asphalt'].intersection(far['walk']).area,8)
    assert not any(separation.values()),separation
    points=[]
    for ident,xy in edges(site):
        p=sh.Point(xy)
        d=p.distance(whole.boundary)
        assert near['asphalt'].distance(p)<.0002 and far['asphalt'].distance(p)<.0002 and d>1.,(ident,xy,d)
        points.append({'路段':ident,'窗口交点_m':[round(v,5)for v in xy],'到路面外沿平距_m':round(d,5)})
    assert points and len(points)==len({tuple(q['窗口交点_m'])for q in points})
    return {'道路接点数':len(points),'道路接点':points,'道路接点最小内切半径_m':min(q['到路面外沿平距_m']for q in points),
            '分区交叠_m2':separation,'沥青共边_m':round(near['asphalt'].boundary.intersection(far['asphalt'].boundary).length,6)}
