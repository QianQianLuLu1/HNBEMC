"""Build paint from continuous, offset road axes. Lengths in metres.
GEOS runs offline. Blender loads only the resulting triangulated surfaces.
"""
from math import cos,sin,dist
from site_sections import LIDA_AXIS
TRAFFIC='求善路与求真路｜路侧白线'
LIDA='立达楼｜环道边线'
WEST_EDGE='西看台外｜宿舍路边线'
MAIN='近郊干道｜白色边线与分道线'
OUTER='校外远景｜道路白线'
FAR_LEVEL=.044

def tape(path,width):
    return path.buffer(width*.5,cap_style=2,join_style=2)

def cut_lines(path,area,width,limit=.76):
    import shapely as sh
    for part in sh.get_parts(path.intersection(area)):
        if part.geom_type=='LineString' and part.length>=limit:
            yield tape(part.simplify(.001),width)

def dashes(path,step,ink,start):
    import shapely as sh
    from shapely.ops import substring
    # Continuous stationing. A bend in the source polyline never restarts
    # the dash pattern and no dash overhangs an end of its road.
    for i in range(int(path.length/step)+1):
        u=start+i*step
        if u+ink>path.length:break
        yield tape(substring(path,u,u+ink),.14 if step==7 else .114)

def outer(marks,asphalt,skip=None,far=False):
    import shapely as sh
    band=asphalt.buffer(-.125).difference(asphalt.buffer(-.89))
    if skip is not None:band=band.difference(skip)
    paths=[sh.LineString(ps)for ps,w in marks]
    strokes=[]
    # Truncate sidelines at junctions. Omit the doubled inside lines
    # where adjacent carriageways actually share a single road surface.
    for path,(_,w) in zip(paths,marks,strict=True):
        for sign in (-1,1):
            edge=path.offset_curve(sign*(w/2-(.346 if far else .29)),join_style=2)
            strokes.extend(cut_lines(edge,band,.109 if far else .105,1.1))
    ink=sh.union_all(strokes)
    # Separate paint phases through an intersection in both directions.
    # An intersecting axis reserves a clear zone on each approach. Roads
    # that continue with almost parallel tangents retain their through line.
    cuts=[]
    for i,a in enumerate(paths):
        for j,b in enumerate(paths[:i]):
            if not a.intersects(b):continue
            for pt in sh.get_parts(a.intersection(b)):
                if pt.geom_type!='Point':continue
                def heading(s):
                    d=s.project(pt)
                    p=s.interpolate(max(0,d-4))
                    q=s.interpolate(min(s.length,d+4))
                    v=q.x-p.x,q.y-p.y
                    return (v[0]/p.distance(q),v[1]/p.distance(q)) if p!=q else (0,0)
                x,y=heading(a);u,v=heading(b)
                if abs(x*v-y*u)>.207:
                    cuts.append(pt.buffer(max(marks[i][1],marks[j][1])*.71,quad_segs=8))
    free=asphalt.buffer(-.15).difference(sh.union_all(cuts))
    if skip is not None:free=free.difference(skip)
    free=free.difference(ink.buffer(.092,quad_segs=1))
    sh.prepare(free)
    used=[];pieces=[]
    for path,(_,w) in zip(paths,marks,strict=True):
        new=[]
        for offset in ([0.] if far else [-w/6,w/6]):
            centre=path.offset_curve(offset,join_style=2) if offset else path
            for dash in dashes(centre,9 if far else 7,3.56 if far else 3.4,.42):
                if free.covers(dash) and not any(u.intersects(dash) for u in used):new.append(dash)
        if new:
            pieces.extend(new)
            used.append(sh.union_all(new).buffer(.064,quad_segs=1))
    return sh.union_all([ink,*pieces])

def seal(shape):
    import shapely as sh
    # First eliminate fragments shorter than about a third of a metre,
    # including tiny remnants between adjacent gully frames.
    shape=sh.set_precision(shape,.001)
    parts=[p for p in sh.get_parts(shape) if p.area>.035]
    # Anchor each ring at an extreme corner before simplifying. Otherwise
    # the first vertex on a clipped short end survives as a redundant,
    # nearly collinear point even after topology-preserving simplification.
    full=sh.set_precision(sh.union_all(parts).normalize(),0).simplify(.0014)
    assert full.is_valid and full.area>1
    return sh.set_precision(full.segmentize(16),.001)

def campus(marks,asphalt,busy,primary):
    import shapely as sh
    from road_fittings import near_west
    # A 4.5 cm paint-free surround at inlets, expanded along the road
    # when a line cuts a rectangular grate at a very shallow angle.
    units=[sh.box(*p.bounds).buffer(.045,join_style=2)for p in sh.get_parts(busy)]
    clear=sh.union_all([primary.buffer(.165),*units])
    strip=asphalt.buffer(-.132).difference(asphalt.buffer(-.86)).difference(clear)
    named=[]
    for ps,w in marks:
        if w not in (5.2,6.3):continue
        path=sh.LineString(ps)
        for s in (-1,1):
            edge=path.offset_curve(s*(w/2-.29),join_style=2)
            named.extend(cut_lines(edge,strip,.105))
    # Use the north branch itself as reference for the Lida edge, not
    # an extrapolated straight line at the ends of the curved road.
    arc,=[sh.LineString(p)for p,w in marks if w==6 and p[-1][1]>68]
    side=arc.offset_curve(2.71,join_style=2)
    reserve=sh.union_all([sh.box(l,72,r,80)for l,r in
        [(-155.14,LIDA_AXIS-3.78),(LIDA_AXIS+3.78,-79.75),(-77.48,-60.37)]])
    lida=list(cut_lines(side,strip.intersection(reserve),.113))
    for i in range(19):
        x=-155.734+4.927*i
        for y,length,width,angle in [(73.602-.0087*(x+156),2.733,.112,-.0087),
                                     (51.277+.038*(x+156),2.23,.111,.038)]:
            if y<60 and not 3<i<16:continue
            v=sh.LineString([(x+sign*.5*length*cos(angle),y+sign*.5*length*sin(angle))for sign in (-1,1)])
            if asphalt.buffer(-.12).covers(v):lida.append(tape(v,width))
    west=sh.LineString([(near_west(y)-.417,y)for y in (-113.875,-39.133,-6.78,9.295)])
    bands=[sh.union_all(named),sh.union_all(lida),sh.union_all(list(cut_lines(west,strip,.083))),
           outer([(p,w)for p,w in marks if w in (8,12)],asphalt)]
    return [seal(p.difference(clear))for p in bands]

def triangles(s):
    import numpy as np
    import shapely as sh
    q=sh.get_coordinates(sh.get_parts(sh.constrained_delaunay_triangles(s))).reshape(-1,4,2)[:,:3]
    a=q[:,1]-q[:,0];b=q[:,2]-q[:,0]
    det=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    assert abs(np.abs(det).sum()/2-s.area)<.00001 and np.min(abs(det))>1e-7, (s.area,min(abs(det)))
    q[det<0]=q[det<0,::-1,:]
    xy,ids=np.unique(q.reshape(-1,2),axis=0,return_inverse=True)
    return {'points':xy.round(3).tolist(),'faces':ids.reshape(-1,3).tolist(),'area':round(s.area,6)}

def distant(rows,road):
    import shapely as sh
    ink=seal(outer(rows['markings'],road,far=True))
    assert road.covers(ink)
    return triangles(ink)
