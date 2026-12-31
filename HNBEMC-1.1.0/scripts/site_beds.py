"""Planter sections. Width and depth are exterior dimensions in project metres."""
from math import sin,cos

def rect(x,y,w,d,rot=0):
    c,s=cos(rot),sin(rot)
    return [(x+a*c-b*s,y+a*s+b*c)for a,b in
            [(-w*.5,-d*.5),(w*.5,-d*.5),(w*.5,d*.5),(-w*.5,d*.5)]]


def stone_frame(x,y,w,d,base,top,thick,mat,rot=0,chamfer=.009):
    from kit import geo
    assert 0<=chamfer<min(thick/2,(top-base)/2) and 2*thick<min(w,d)
    steps=[(0.,base),(0.,top-chamfer)]
    if chamfer:steps.extend(((chamfer,top),(thick-chamfer,top)))
    steps.extend(((thick,top-chamfer),(thick,base)))
    vertices=[(u,v,z) for e,z in steps for u,v in rect(x,y,w-e*2,d-e*2,rot)]
    faces=[]
    for i in range(len(steps)):
        j=(i+1)%len(steps)
        for k in range(4):
            a,b=k,(k+1)%4
            faces.append((i*4+a,i*4+b,j*4+b,j*4+a))
    geo(vertices,faces,mat)


def east_width(i):
    return .808 if i in (0,6,10) else .707


def south_pits(cx,cy,r):
    from track_stations import stem_radius,SOUTH_TREES
    from math import radians
    # The twenty-third is planted by the athletics approach on the east return.
    for i,angle in enumerate((*SOUTH_TREES,294.54545454545456)):
        a=radians(angle)
        distance=stem_radius(i,r) if i<len(SOUTH_TREES) else r+2.71
        x,y=cx+distance*cos(a),cy+distance*sin(a)
        w=2*(.796 if i<2 else .653 if i<14 else .996 if i!=22 else .933)
        yield x,y,w,a


def band(cx,cy,r):
    from site_sections import SOUTH_RADIUS,SOUTH_ROAD_WIDTH
    from track_stations import approach
    from math import radians
    edge=SOUTH_RADIUS-SOUTH_ROAD_WIDTH/2-.16
    def xy(j,outer):
        d=181+j*.375
        a=radians(d)
        width=edge+approach(d)if outer else r+1.01
        return cx+width*cos(a),cy+width*sin(a)
    # Extend the landing only around the last tree so its socket remains
    # fully inside the paved surface.
    return [xy(j,True) for j in range(309)]+[xy(j,False)for j in reversed(range(309))]
