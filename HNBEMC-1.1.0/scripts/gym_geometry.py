"""East campus court coordinates shared between Blender and photo registration.

This construction frame precedes bilinear mapping to the four OSM eave corners.
The dimensions below are estimates from gym.jpg, not engineering measurements.
"""
from math import cos,pi,floor
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
CX,CY=17.5,-36.5
HALF_WIDTH,HALF_LENGTH=29.35,38.25
WALL_W,WALL_E=CX-HALF_WIDTH,CX+HALF_WIDTH
WALL_N,WALL_S=CY+HALF_LENGTH,CY-HALF_LENGTH
BAY=2*HALF_LENGTH/15
PROJECTION=1.20
WING_WIDTH=13.85
SIDE_LENGTH=2*BAY+PROJECTION
# Joint judgement from gym.jpg and the two orthogonal panels of station 30.
DECK_X,DECK_Y=16.263,8.741
PIER_HALF=DECK_X-.984
PIER_BELT=1.573
PIER_COLS=tuple(CX+PIER_HALF*(2*i/3-1)for i in range(4))
BAL_TOP=6.251
RUN,LOWER_RUN,STAIR_WIDTH=4.691,4.456,6.564
SIGN_HALF,SIGN_TOP=13.67,14.152
# Letter centres are constrained mainly by 30_r and 30_b. The ground
# photograph is oblique and foreshortens the sign at the far corner.
GYM_TITLE='體育中心'
TITLE_NORTH=tuple((21.0224-i*2.43947,WALL_N+.432,11.2335)for i in range(4))
FLARE,DEPTH=1.40,2.74
# Estimated rhythms on gym.jpg. Use the same division across the soffit
# and the flared front, not the eave's upper width for both surfaces.
PANEL_COUNT=331
SIDE_COUNT=520
SCALE_X,SCALE_Y=.975,.955
# Painted lines on the north forecourt, in the world frame. Their
# visible intersections are distinct from the eave/entrance controls.
# One common pitch and two parallel lines. The four nearest pairs of
# painted intersections constrain them. The fifth pair before the break,
# visible near (24,841) and (114,841), is checked separately.
NORTH_COVER=(-15.3195,10.8075)
NORTH_LID=(-15.634,14.617)
NORTH_START,NORTH_PITCH=-10.688,6.63761
def north_mark(x):
    return x,17.7445+.00845*(x-NORTH_START)/NORTH_PITCH
def front_mark(x):
    return x+.56333,north_mark(x)[1]-2.46806
NORTH_BAYS=[north_mark(NORTH_START+NORTH_PITCH*i) for i in range(-1,5)]
FAR_BAYS=[north_mark(26.545+NORTH_PITCH*i) for i in range(5)]
def forecourt_paint():
    for row in (NORTH_BAYS,FAR_BAYS):
        yield (row[0],row[-1],.176)
        yield (front_mark(row[0][0]),front_mark(row[-1][0]),.156)
        for x,y in row:yield ((x,y-.083),front_mark(x),.082)
        # The narrower marks on the north side also stop at the gap.
        n=round((row[-1][0]-row[0][0])/2.752)
        for k in range(n+1):
            x,y=north_mark(row[0][0]+(row[-1][0]-row[0][0])*k/n)
            yield ((x,y+.083),(x,19.791),.059)
def inner(x,y):
    # The dimensions of the hall and the lip were estimated jointly from
    # the two upper roof edges. Scale the long and short spans separately.
    return CX+(x-CX)*SCALE_X,CY+(y-CY)*SCALE_Y
def lower_y(y):
    return CY+(y-CY)*(1-2*FLARE/99)
def lower_x(x):
    return CX+(x-CX)*(1-2*FLARE/63.4)
def eave(y):
    return 19.5+1.44*cos(2*pi*(y-13)/99)
def soffit(y):
    # Interpolate along precisely the same chords as the roof mesh.
    y=CY+(y-CY)*SCALE_Y/(1-2*FLARE/99)
    i=min(55,max(0,floor((y+86)*56/99)))
    a=-86+i*99/56;b=a+99/56
    return eave(a)+(eave(b)-eave(a))*(y-a)/(b-a)
def quadrilateral():
    items=json.loads((ROOT/'data/buildings.json').read_text('utf8'))
    return next(b for b in items if b['kind']=='gym')['points']
def mapped(corners,x,y):
    nw,sw,se,ne=corners
    u=(x+14.2)/63.4;v=(y+86)/99
    return tuple((1-v)*((1-u)*sw[i]+u*se[i])+v*((1-u)*nw[i]+u*ne[i]) for i in (0,1))
def panel_pitch():
    from math import dist
    q=quadrilateral()
    return dist(mapped(q,lower_x(-14.2),lower_y(13)),mapped(q,lower_x(49.2),lower_y(13)))/PANEL_COUNT
# NW flower island, with a recess at the return of the stone plinth.
ISLAND=[(-10.396,12.99),(-12.66,12.99),(-15.5,12.53),(-16.61,11.74),(-17.05,10.42),
        (-17.05,-5.52),(-16.52,-6.53),(-15.23,-6.92),(-13.42,-6.92),
        (-13.42,3.31),(-10.396,3.31)]
# Only the NW garden is in the close photograph. Preserve the less certain
# returns of the other three corners instead of mirroring these observations.
NW_GARDEN=[(-10.329,14.70),(-14.65,14.644),(-15.797,13.24),(-17.09,11.912),
           (-17.806,11.182),(-17.232,-5.52)]+ISLAND[6:]
NW_HYDRANT=(-17.266,8.864)
def northwest():
    corners=quadrilateral()
    return [mapped(corners,*inner(*p)) for p in NW_GARDEN]
def paving_north():
    # The paved approach follows the cut-back island and the foot of the
    # west flight. This is an observed surfacing change, not a new OSM way.
    p=northwest()
    return [(-23.26,6.045),*p[4::-1],(-8.963,12.283),(-2.384,12.31),
            (4.822,11.398),(30.215,11.451),(37.218,12.523),
            (44.372,12.552),(47.485,10.426),(55.523,10.406),(55.523,19.866),(-23.26,19.933)]
def paving_west():
    p=northwest()
    return [(-23.26,6.045),(-23.26,-7.876),(-16.034,-7.876),p[5],p[4]]
def island_stripe():
    q=northwest()
    return [(-15.277,9.909),(-14.567,10.634),(q[1][0]-.124,q[1][1]+.264),
            (q[0][0]-.018,q[0][1]+.288),(-8.96,12.382),(-2.331,12.405),(.128,12.099)]

