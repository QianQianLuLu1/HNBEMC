"""Facade returns between independently editable building wings.

Use reversed *input* edges, never a proximity weld. The outward returns meet
at the exterior angle bisector. Inboard tails stop at the party wall. Leave
a small construction joint in the trim. Keep the survey rings untouched.
"""
from collections import defaultdict
from functools import cache
import json
from math import floor,hypot
from pathlib import Path

# Roof bearing design, in the frame of the taller block's south face.
# Axis, low terrace level, plinth height, shoe, girder depth, two rows.
CANOPY=(-7.562,13.25,.135,.026,.195,(-.583,-5.244))


def edges(records):
    walls={}
    for b in records:
        pts=list(map(tuple,b['points']))
        for a,c in zip(pts,pts[1:]+pts[:1]):
            assert (a,c) not in walls and a!=c
            walls[a,c]=str(b['id'])
    return walls


def joints(records):
    walls=edges(records)
    exposed=defaultdict(list)
    common=defaultdict(set)
    for a,b in walls:
        if (b,a) in walls:
            common[a].add(b)
            common[b].add(a)
        else:
            exposed[a].append(b)
            exposed[b].append(a)
    out={}
    for a,adj in common.items():
        if len(exposed[a])!=2 or len(adj)!=1:continue
        # The tangent points away from the junction. Both exterior normals
        # must describe the same bisector in the local (u, d) coordinates.
        def unit(b):
            x,y=b[0]-a[0],b[1]-a[1]
            h=hypot(x,y)
            return x/h,y/h
        sx,sy=unit(next(iter(adj)))
        for b,c in (exposed[a],exposed[a][::-1]):
            side=1 if (a,b) in walls else -1
            tx,ty=unit(b)
            nx,ny=side*ty,-side*tx
            x,y=unit(c)
            along,depth=tx*x+ty*y,nx*x+ny*y
            slope=depth/(1-along)
            back=nx*sx+ny*sy
            inward=max(0.,(tx*sx+ty*sy)/(-back)) if back<-.1 else 0.
            out[a,b]=(slope,inward)
    return out


@cache
def records():
    return json.loads((Path(__file__).resolve().parents[1]/'data/buildings.json').read_bytes())


@cache
def endpoints():
    return joints(records())


@cache
def connected():
    walls=edges(records())
    return {i for (a,b),i in walls.items() if (b,a) in walls}


def local_origin(lo,hi):
    # At the near end of a long wing, subtracting a distant centre can
    # lose a bit of the original float. Choose a whole metre within twice
    # the nearest coordinate magnitude, so float subtraction round-trips.
    def axis(a,b):
        if a<=0<=b:return 0
        limit=floor(2*min(abs(a),abs(b)))
        return min(limit,max(-limit,round((a+b)/2)))
    return axis(lo[0],hi[0]),axis(lo[1],hi[1]),lo[2]


def limits(a,b):
    a,b=tuple(a),tuple(b)
    ex=endpoints()
    return ex.get((a,b)),ex.get((b,a))


def profile(ends,L,u,d,width,thickness):
    """Miter a single perimeter strip. Coordinates run clockwise in (u,d)."""
    a,b=u-abs(width)*.5,u+abs(width)*.5
    p,q=d-abs(thickness)*.5,d+abs(thickness)*.5
    # A complete run outside this span can be a canopy over the next wing.
    if b<0 or a>L:return None
    def sides(depth):
        def inset(end):
            outer,back=end
            return (max(0.,outer)*depth if depth>=0 else -back*depth)+.0015
        l=max(a,inset(ends[0])) if ends[0] else a
        r=min(b,L-inset(ends[1])) if ends[1] else b
        return l,r
    lo,hi=sides(p)
    l,r=sides(q)
    if lo==l==a and r==hi==b:return None
    if min(hi-lo,r-l)<.004:
        raise ValueError(('检查收口构件的有效宽度',L,u,d,width,thickness))
    # Where an element reaches behind the wall, the setback changes slope
    # at the wall plane. A single chord here would open the return of the
    # deep gallery slabs. Suppress insignificant bends in nearly straight runs.
    left=[];right=[]
    if p<-.004 and q>.004:
        lm,rm=sides(0)
        if (q*lo-p*l)/(q-p)-lm>.003:left=[(lm,0.)]
        if rm-(q*hi-p*r)/(q-p)>.003:right=[(rm,0.)]
    return [(l,q),(r,q),*right,(hi,p),(lo,p),*left]
