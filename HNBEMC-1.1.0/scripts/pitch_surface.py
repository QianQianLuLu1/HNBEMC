"""Single, stitched playing surface including the paint and cut side strips.

In system Python, node all lines and strip limits before triangulation. Blender
only reads the indexed shell, so precision and point correspondence are the
same in the intermediate and final files.
"""
from math import pi,cos,sin,acos
from site_sections import FOOTBALL,turf_outline

COLOURS=('field','fieldLight','pitchWhite')
SOD=.104
LINE=.109
BED=.089
BAND=FOOTBALL[3]/16
PITCH='足球场_人造草坪'
EQUIPMENT='足球场｜两端球门与角旗'

def components():
    import shapely as sh
    x,y,w,h=FOOTBALL
    features=[]
    def line(u,v,b,d):
        features.append(sh.box(u-b/2,v-d/2,u+b/2,v+d/2))
    def arc(a,b,r,width,phi=0,theta=2*pi,count=48):
        def path(radius):
            return [(a+radius*cos(t),b+radius*sin(t))
                    for t in (phi+(theta-phi)*i/count for i in range(count+1))]
        inner=path(r-width/2);outer=path(r+width/2)
        if theta-phi>6.28:features.append(sh.Polygon(outer[:-1],[inner[:-1]]))
        else:features.append(sh.Polygon(outer+inner[::-1]))
    line(x,y,w,.145)
    arc(x,y,9.15,.14,count=120)
    features.append(sh.Point(x,y).buffer(.2,quad_segs=9))
    for s in (-1,1):
        line(x+s*w/2,y,.14,h+.14)
        by=y+s*h/2
        line(x,by,w+.14,.14)
        for b,d in ((40.32,16.5),(18.32,5.5)):
            for t in (-1,1):line(x+t*b/2,by-s*d/2,.14,d)
            line(x,by-s*d,b+.14,.14)
        features.append(sh.Point(x,by-s*11).buffer(.16,quad_segs=7))
        a=acos(5.5/9.15)
        arc(x,by-s*11,9.15,.14,-s*pi/2-a,-s*pi/2+a,count=40)
        for t in (-1,1):
            aim=-s*pi/4 if t<0 else -s*3*pi/4
            arc(x+t*w/2,by,1,.1,aim-pi/4,aim+pi/4,count=16)
    return features

def prepare(track):
    import shapely as sh
    import numpy as np
    from collections import defaultdict
    from verify_surfaces import metric
    x,y,w,h=FOOTBALL
    # Preserve coordinates to 0.01 mm at the paint junctions.
    scale=100000
    def planar(q):return sh.set_precision(q,1/scale)
    surface=planar(sh.Polygon(turf_outline(track)))
    features=components()
    white=planar(sh.union_all(features))
    assert surface.contains(white)
    borders=[y+(i+.5)*BAND for i in range(-8,8)]
    lines=[surface.boundary,white.boundary]
    lines.extend(sh.LineString([(x-40,a),(x+40,a)])for a in borders)
    merged=sh.union_all(lines,grid_size=1/scale)
    merged=planar(sh.segmentize(merged,3.8))
    pieces=[p for p in sh.get_parts(sh.polygonize(sh.get_parts(merged))) if surface.covers(p.representative_point())]
    assert sh.coverage_is_valid(pieces)
    shapes=sh.coverage_union_all(pieces)
    assert shapes.symmetric_difference(surface).area<.001
    xyz=[];faces=[];indices=[];index={}
    def vertex(p,z):
        key=(p[0],p[1],z)
        if key not in index:
            index[key]=len(xyz)
            xyz.append([*p,z])
        return index[key]
    def face(q,k):
        faces.append(q);indices.append(k)
    def cap(g):
        # The same order on both sides of a cut makes every residual
        # directed edge either a paint step or an exterior wall.
        triangles=sh.get_parts(sh.constrained_delaunay_triangles(g))
        assert sh.coverage_union_all(triangles).equals(g)
        for t in triangles:
            yield list(sh.orient_polygons(t).exterior.coords)[:3]
    sides={};base=[];top=[];paint=[];bands=defaultdict(float)
    for p in pieces:
        ref=p.representative_point()
        i=sum(ref.y>d for d in borders)
        k=2 if white.covers(ref) else (1-i%2)
        if k==2:paint.append(p)
        else:bands[i]+=p.area
        z=LINE if k==2 else SOD
        for tri in cap(p):
            top.append([(a*1000,b*1000)for a,b in tri])
            face([vertex(t,z)for t in tri],k)
            for a,b in zip(tri,tri[1:]+tri[:1]):
                if (b,a)in sides:
                    q,_=sides.pop((b,a))
                    if z==q:continue
                    if q>z:a,b=b,a
                    # a -> b is the oriented border at the higher elevation.
                    face([vertex(b,LINE),vertex(a,LINE),vertex(a,SOD),vertex(b,SOD)],2)
                else:
                    assert (a,b) not in sides
                    sides[a,b]=z,k
    # Recover the complete noded perimeter, including every end of a sod strip.
    successor={a:b for a,b in sides}
    assert len(successor)==len(sides) and set(successor)==set(successor.values())
    a=min(successor)
    while not base or a!=base[0]:
        base.append(a);b=successor[a]
        z,k=sides[a,b]
        assert z==SOD
        face([vertex(b,z),vertex(a,z),vertex(a,BED),vertex(b,BED)],k)
        a=b
    assert len(base)==len(sides)
    for tri in cap(sh.Polygon(base)):face([vertex(t,BED)for t in reversed(tri)],0)
    painted=sh.coverage_union_all(paint)
    assert painted.symmetric_difference(white).area<.001 and len(bands)==17
    # Check both the intended surface and the single-precision vertex table.
    stored=np.array(xyz,dtype='f4').astype(float)
    actual=metric((stored[q,:2]*1000).tolist() for q in faces if len(q)==3 and min(xyz[j][2]for j in q)>BED)
    assert actual['最短高_mm']>=2. and not actual['超过1000比1']
    report={'边界面积_m2':round(shapes.area,6),'外缘剖分对称差_m2':round(shapes.symmetric_difference(surface).area,8),
            '草带宽_m':BAND,'草带面域_m2':[round(bands[j],6)for j in range(17)],
            '线形与点原始_m2':round(sum(p.area for p in features),6),
            '白线并集_m2':round(painted.area,6),
            '交叉处合并_m2':round(sum(p.area for p in features)-painted.area,6),
            '顶面设计':metric(top),'顶面单精度模拟':actual}
    return {'xyz':xyz,'faces':faces,'colours':indices,'report':report}
