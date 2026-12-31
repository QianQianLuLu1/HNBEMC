"""Northern turn of the athletics ground, local metres.

Ground station 50 sees both sides of the tiled walk. The near two runs
constrain the pale centre and its bands. Further away the paving opens
towards the seats. No road is extrapolated through the trees behind them.
"""
from math import pi, sin, cos
from bisect import bisect_right
from site_sections import bend_edge, HISTORY_BOUNDS

WALK='北弯道｜弧形石铺与一体路缘'
EDGE='北弯道｜截水沟与六处座凳平台'
CHAIRS='北弯道｜六座连体双人石凳'
STEPS='北弯道｜两侧入口和林下汀步'
FOUNDATION='北弯道｜步道垫层'
N=380
ANGLE=pi/N
SEATS=(.76,1.31,1.69,2.082,2.321,2.639)
# The old 50_r sightline shows the pale path opening out beside the
# third bench. Widen its landing towards the visible edge, terminating
# short of the tree line rather than assuming a second road behind it.
FAN=(7.94,8.105,7.995,7.811,7.427,7.012,6.513,5.906,5.238,4.782,4.636)
BAYS=tuple((round(a/ANGLE)-4,round(a/ANGLE)+(6 if j==2 else 4))for j,a in enumerate(SEATS))
INNER=.956
FLOOR=.084
TOP=.1045
Z0=.032
LIP=.096
RIM=.122
SIDE=.112
DRAIN=.318
SLOT=.006
PAD=5.372
# Local station angles run east to west. Join the unobserved ends to the
# existing arc. Interior values parameterise the left/right pale edges,
# not the outer kerb. Smooth monotone segments keep paths out of tree wells.
SHAPE=(
    (1.63,1.240,3.021),(1.67,1.302,3.128),(1.696,1.515,3.242),
    (1.737,2.41,3.88),(1.756,2.634,4.13),(1.775,2.546,4.049),
    (1.801,2.252,3.828),(1.825,1.879,3.42),(1.852,1.682,3.14),
    (1.88,1.567,2.921),(1.918,1.471,2.811),(1.946,1.406,2.864),
    (1.981,1.329,2.872),(2.01,1.304,2.793),(2.038,1.267,2.594),
    (2.071,1.244,2.505),(2.117,1.226,2.426),(2.199,1.219,2.436),
    (2.305,1.256,2.709),(2.445,1.24,3.18))
STATIONS=[p[0]for p in SHAPE]

def edges(a):
    if a<=STATIONS[0] or a>=STATIONS[-1]:
        return 1.24,bend_edge(a)-.17
    i=bisect_right(STATIONS,a)-1
    def width(j):return STATIONS[j+1]-STATIONS[j]
    def slope(j,k):return (SHAPE[j+1][k]-SHAPE[j][k])/width(j)
    def derivative(j,k):
        if j==0 or j==len(SHAPE)-1:return 0.
        lo,hi=slope(j-1,k),slope(j,k)
        if lo*hi<=0:return 0.
        return 2*lo*hi/(lo+hi)
    h=width(i)
    t=(a-STATIONS[i])/h
    return tuple((1-t)**2*((1+2*t)*SHAPE[i][k]+t*h*derivative(i,k))+
                 t*t*((3-2*t)*SHAPE[i+1][k]-(1-t)*h*derivative(i+1,k))for k in (1,2))

def course(i):
    """Profile in increasing radius. First and last corners bound the base."""
    a=i*ANGLE
    x,y=edges(a)
    rim=y+SIDE
    # Lay the middle course in three separate stone panels. The lateral
    # widths follow the arc. Do not rotate a rectangular UV grid across it.
    return [(INNER,Z0),(INNER,FLOOR),(x-RIM,FLOOR),(x,FLOOR),
            (x+(y-x)/3,FLOOR),(x+2*(y-x)/3,FLOOR),(y,FLOOR),
            (rim,FLOOR),(rim,TOP),(rim+LIP,TOP),(rim+LIP,Z0)]

def outside(i):
    return course(i)[-1][0]

def point(cx,cy,r,i,d):
    return cx+(r+d)*cos(i*ANGLE),cy+(r+d)*sin(i*ANGLE)

def runs(cx,cy,r):
    """Open the channel at the six seats and at the sixteen crossing slabs."""
    slot,_,end,_=HISTORY_BOUNDS
    start=None
    for j in range(N+1):
        a=(j+.5)*ANGLE
        x=cx+(r+outside(j)+.16)*cos(a)
        active=(.218<a<2.88 and (x<slot-.285 or x>end+.285)
                and not any(i<=j<k for i,k in BAYS))
        if active and start is None:start=j
        if start is not None and not active:
            yield start,j
            start=None

def apron(i):
    low=outside(i)+SLOT
    wide=200<=i<=210
    high=FAN[i-200] if wide else PAD
    count=7 if wide else 3
    return [(low,Z0),(low,.1085)]+[(low+(high-low)*k/count,.1085)for k in range(1,count+1)]+[(high,Z0)]

def drain(i):
    low=outside(i)+SLOT
    return [(low,Z0),(low,.083),(low+.037,.083),(low+.037,.078),
            (low+DRAIN-.047,.078),(low+DRAIN-.047,.083),(low+DRAIN,.083),
            (low+DRAIN,Z0)]

def base(i):
    # Keep the broad grove between the field and the two planting belts.
    # The footings and drain trough rest on this surface, including the
    # six short, wider bench bays. The outer two courses taper at the ends.
    width=outside(i)+.355
    if 159<=i<=302:
        width=9.3
        # Place the edge of the 32 mm soil bed in the joints between
        # consecutive stepping stones, keeping the entire bearing level.
        if 279<=i<=282:width=9.15+.106*(i-279.45)
        if 255<=i<=259:width=9.741-.223*(i-256.155)
        if 236<=i<=239:width=8.64+.414*(i-236.10)
        if i==235:width=8.76
    elif any(a<=i<=b for a,b in BAYS):width=PAD+.028
    return [(INNER,0.),(INNER,Z0),(2.064,Z0),(width,Z0),(width,0.)]

def layer_plan(cx,cy,r):
    return [point(cx,cy,r,i,base(i)[-1][0]) for i in range(N+1)]+[
        point(cx,cy,r,i,INNER)for i in range(N,-1,-1)]

def shapes(cx,cy,r):
    """Plan shells for the pedestrian area and its adjoining facilities."""
    def strip(first,last,profile):
        rows=[(i,profile(i))for i in range(first,last+1)]
        return [point(cx,cy,r,i,row[-1][0])for i,row in rows]+[
            point(cx,cy,r,i,row[0][0])for i,row in reversed(rows)]
    yield strip(0,N,course)
    for a,b in BAYS:yield strip(a,b,apron)
    for a,b in runs(cx,cy,r):yield strip(a,b,drain)

# The older floodlight feet sat in the paving. Their placement remains
# illustrative, with the two northern mounts outside the walk on hard soil
# and on the outer pavement. Preserve lighting height and field orientation.
NORTH_LIGHTS=((-272.380,5.26,.029),(-173.80,3.70,0.))

def pavilion_outline(radius=2.91):
    from site_sections import PAVILION
    from track_stations import PAVILION_PHASE
    cx,cy=PAVILION
    return [(cx+radius*cos(PAVILION_PHASE+i*pi/3),cy+radius*sin(PAVILION_PHASE+i*pi/3))
            for i in range(6)]

# Terminate before the existing crosswalk and Xiūyè Avenue. The final
# four slabs of the first fit were entirely over the avenue sidewalk.
# Ends meet the edges of the existing pavements. At the two oblique
# junctions, cut adjoining plates to their shared angular bisector.
# First and last numbers are half-open ranges of stones on the soil bed.
LINES=(
    (((-262.14,39.93),(-261.722,37.922),(-258.44,34.09)),1.064,5,11),
    (((-257.339,43.241),(-256.19,44.112)),1.03,0,0),
    (((-253.053,44.114),(-251.991,43.266),(-250.101,42.831),(-248.279,42.417),(-247.424,42.255)),.945,1,9),
    (((-246.816,42.042),(-245.237,43.35),(-243.343,50.053),(-242.988,52.616)),1.03,0,9))

def steps():
    import numpy as np
    for points,width,first,last in LINES:
        line=np.array(points)
        vectors=np.diff(line,axis=0)
        length=np.linalg.norm(vectors,axis=1)
        normal=np.column_stack((-vectors[:,1],vectors[:,0]))/length[:,None]
        joints=[normal[0],*[(a+b)/(1+a@b)for a,b in zip(normal,normal[1:])],normal[-1]]
        number=0
        for i,(a,b)in enumerate(zip(line,line[1:])):
            n=round(length[i]/.664)
            for j in range(n):
                def side(k):
                    p=a+k*.5*width*joints[i]
                    delta=b+k*.5*width*joints[i+1]-p
                    half=.0675*delta/np.linalg.norm(delta)
                    return [p+(j/n)*delta+half,p+((j+1)/n)*delta-half]
                shape=side(-1)+side(1)[::-1]
                yield [tuple(float(t)for t in p)for p in shape],Z0 if first<=number<last else 0.
                number+=1
