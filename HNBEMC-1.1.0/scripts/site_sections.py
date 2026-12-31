"""Local grades in metres. Shared by the GIS layer builder and Blender."""
from math import sin,pi,sqrt
# East Lake panorama 46 shows the two groups sharing a single green apron.
COURTS = (-98.12,-130.0,-58.12,43.15)
WEST_COURTS = (-162.18,2.175,COURTS[0],COURTS[3])
COURT_DATUM=-.816  # applied to the slab datum, plus .094 m for the finish
SPORT_FLOOR=COURT_DATUM+.094
NORTH_STAIR=(41.11,4)
COURT_DRAIN=-98.32
# A service bend is clipped by the lowered practice courts. Fit a smooth
# return in the available strip without moving the badminton lines or kerbs.
COURT_TURN=((-118.,-.84),(-115.,-1.15),(-113.,-2.12),(-110.,-4.54),
            (-107.60,-5.69),(-105.65,-5.87),(-104.42,-6.50),
            (-103.41,-7.85),(-102.80,-10.39),(-102.75,-14.))
# Align the shared stone surface with the former 1318424873 passage.
# Clear width from the approved 2024 plan. Keep the midpoint of OSM way 1318424873.
PLAZA_LEFT,PLAZA_RIGHT=151.68,158.68
PLAZA_SOUTH,PLAZA_NORTH=29.84,96.06
PLAZA_GRADE=((PLAZA_SOUTH,.042),(31.73,.079),(94.0,.079),(PLAZA_NORTH,.042))
# End lines on 46_r and the two pairs of service courts on 1_d.
BADMINTON=((-102.662,4.973),(-102.662,19.394))
BADMINTON_PAD=(-106.655,-2.688,COURTS[0],WEST_COURTS[1])
def volleyball(id,x,y,w,h):
    # The eastern red surface is wider than the OSM centre rectangle.
    if id==1324927180:return -111.329,34.966,18.013,9.723
    return x,y,w,h
AVENUE_BALL=.139
AVENUE_ARM=.368
AVENUE_LAMPS=(-266.68,-238.723,-211.12,-184.08)
def lamp_station(x,side):
    return x,62.948+.01166*(x+273)+side*5.5816
SHIXIN_FOLD=((-4.634,7.061),(-3.368,5.778),(-2.258,7.135),(-1.127,5.853),
             (0,7.12),(1.127,5.853),(2.258,7.135),(3.368,5.778),(4.634,7.061))
SHIXIN_EAVE=11.227
SHIXIN_STAIR=3.353
# Inverse rays to the entrance paving (+.064 m), using 43_l and 43_b.
# Ramp corners u=+.945 / -.516, d=9.688 / 9.643. Outside corners of
# the stair u=+3.511 / -2.994. These are NOT dimensions from a survey.
SHIXIN_STEP_U=.215
SHIXIN_RAMP=.731
SHIXIN_FOOT=9.69
SHIXIN_OUTER=3.25
SHIXIN_FLOOR=.064
SHIXIN_POST=SHIXIN_FOOT-.064
SHIXIN_PLAQUE=5.594
def shixin_rail(sign,t):
    return SHIXIN_STEP_U*(1-t)+sign*(SHIXIN_OUTER*(1-t)+SHIXIN_STAIR*t)
SIDE_ACCESS=((-123,-118),(-107.25,-102.75),(-90.7,-86.91),(-57.22,-53.72),
             (-27.37,-24.65),(3.0,9.6),(17.1,29.15),(35.65,40.24))
# The eight long pads have 15.8 x 29.6 m drawing envelopes. Use the
# nominal painted court inside each. Retain the three short practice pads.
BASKET_W,BASKET_L=15.,28.
BOARD_SETBACK,RIM_SETBACK=1.20,1.575
def court_dims(x,y,w,h):
    if x>-100:
        assert w>BASKET_W and h>BASKET_L,(x,y,w,h)
        return BASKET_W,BASKET_L
    return min(w-.9,14.45),min(h-.88,2*(y-4.25))

def three_point(w):
    from math import acos
    r=min(6.75,w/2-.39)
    lateral=min(r,w/2-.90)
    return r,lateral,acos(lateral/r),RIM_SETBACK+sqrt(max(0,r*r-lateral*lateral))

LAKE_LEVEL = -1.16
POND_LEVEL = -.47
# The school panorama 45 looks across a straight west chord and a curved
# east coping. Keep the cut-out, pool fittings, site plan and cameras aligned.
LIB_AXIS=62.
PLAZA_BENCHES=(133.4,168.83,184.87,216.61,232.65,248.83)
PLAZA_BOLLARDS=(133.12,149.1,165.54,181.764,197.878,213.536,229.22,245.381,254.835)
PLAZA_BEACONS=(133.3,149.4,168.85,184.895,200.922,216.618,232.64,248.8,255.86)
PLAZA_PIT_R=1.86
PLAZA_SOIL_R=1.487
POOL_CHORD=28.19
POOL_TIP=36.73
POOL_RADIUS=14.384
POOL_TOP=.324
POOL_WATER=-.394
POOL_COLUMNS=((3.741,1.802),(7.342,1.427),(10.79,1.112))
POOL_COLUMN_X=30.77
POOL_STONES=[(29.001+i*.769,LIB_AXIS+s*(.839-.104*sin(i*pi/9))) for i in range(10) for s in (-1,1)]
WEST_TREAD=58.51
WEST_LANDING=66.01
WEST_RISE=4.13
WEST_HALF=5.62
WEST_CANOPY=12.657
WEST_GLASS=21.881
WEST_TOPIARY=[(x,LIB_AXIS+s*d) for x,d in ((41.622,12.047),(56.2,12.272)) for s in (-1,1)]
WEST_BED=(6.424,4.20)
WEST_STRIP_X=39.379
WEST_STRIP_PITCH=1.91
WEST_STRIP_WIDTH=.658
WEST_STRIP_INNER=3.028
WEST_STRIP_OUTER=6.382
WEST_FLIGHTS=25
WEST_POTS=[(WEST_TREAD+(i+.5)*(WEST_LANDING-WEST_TREAD)/3,LIB_AXIS+s*(WEST_HALF+1.064),
            .634+1.319*i) for i in range(3) for s in (-1,1)]
WEST_GRID=3.428
WEST_PANELS=[(39.54+WEST_GRID*(j+.5),WEST_GRID) for j in range(5)]
WEST_PINES=[(31.884,41.239,16.296),(26.772,42.019,13.513),(30.578,81.537,13.71)]
BANK_WIDTH = 3.15
SHORE_DECK = (-.04,.095)
# Camera readings in 东湖柱面航拍复核.json. Stations run along each
# outer, waterside edge. Pair each with its landside edge for the deck
# boards and rails. Both access ramps meet the park paths.
LOOKOUT=(
    ((-367.61,5.183),(-364.72,7.24)),
    ((-369.91,8.79),(-366.736,10.538)),
    ((-372.842,12.946),(-369.985,15.103)),
    ((-375.426,15.938),(-371.683,16.968)),
    ((-377.578,17.808),(-373.279,18.314)),
    ((-374.012,23.882),(-372.164,20.326)),
    ((-368.401,23.947),(-368.338,20.623)))
BOARDWALK=(
    ((-362.03,-111.92),(-358.074,-111.42)),
    ((-362.622,-116.294),(-358.375,-116.023)),
    ((-363.294,-121.851),(-359.126,-121.532)),
    ((-363.692,-127.255),(-359.506,-127.043)),
    ((-363.922,-134.623),(-359.688,-134.482)),
    ((-363.574,-141.023),(-359.386,-140.952)),
    ((-363.06,-146.708),(-358.866,-146.337)),
    ((-362.563,-151.11),(-358.512,-150.63)))
JOG_LANE=(-73.69,-112.18)
WEST_WALK_ID=1385786724
WEST_WALK_WIDTH=2.68
def lake_walk(site):
    """West park's separate curved walkway across the bay, north to south."""
    from math import hypot,dist
    axes=next(a['points'] for a in site['ways'] if a['id']==WEST_WALK_ID)
    p=curve_points(axes,18)
    stations=[0.]
    for a,b in zip(p,p[1:]):stations.append(stations[-1]+dist(a,b))
    def at(d):
        if d<=0:return p[0]
        if d>=stations[-1]:return p[-1]
        i=next(j for j,s in enumerate(stations) if s>=d)
        f=(d-stations[i-1])/(stations[i]-stations[i-1])
        return tuple(a+(b-a)*f for a,b in zip(p[i-1],p[i]))
    result=[]
    for i in range(69):
        d=stations[-1]*i/68
        x,y=at(d);a,b=at(d-.43);u,v=at(d+.43)
        t=WEST_WALK_WIDTH*.5/hypot(u-a,v-b)
        # Lower the two approaches onto the existing footpaths.
        z=.046+.244*min(1,d/10.3,(stations[-1]-d)/10.3)
        pair=[(x+sign*(b-v)*t,y+sign*(u-a)*t,z)for sign in (1,-1)]
        result.append(pair)
    return result
# Ground paint and surfacing are distinct. See align_field.py for the
# cross-sections of the two straights in the November 2025 photograph.
FOOTBALL=(-223.33,-45.74,67.68,104.63)
# Checked against the school aerial and the November 2026 west dais photographs.
DAIS_X,DAIS_Y=-269.328,-48.56
DAIS_HEIGHT=2.867
DAIS_SPAN=25.46
DAIS_WIDTH=3.46
DAIS_SILL=1.494
# Bay length is also constrained by the two visible forks in stand_front.
# All four masts are behind the leading edge. Taper the front rim into
# a shallow scallop between junctions as seen from the south (track.jpg).
DAIS_BAY=6.84
DAIS_EAVES=8.31
DAIS_FRONT=1.69
DAIS_MAST=-3.47
DAIS_TIP=11.92
DAIS_TAIL=-5.54
DAIS_FLARE=3.24
DAIS_WING=7.48
def sail(j,t,v):
    arc=sin(pi*t)
    h=DAIS_EAVES-2.48*(1-v)+.48*sin(pi*v)
    rise=.695*(1-v)**.74+.069
    return (DAIS_X-4.56+(DAIS_FRONT+4.56)*v-.54*v**3*arc, DAIS_Y+DAIS_BAY*(j-1.5+t),h+rise*arc)
def wing_end(sign):
    return (DAIS_X+DAIS_TAIL,DAIS_Y+sign*(1.5*DAIS_BAY+DAIS_FLARE),DAIS_WING)
# Entrance path under the elevated laboratory connector. The bearing
# centre-lines and the door alignment use the same local metre system.
LAB_AXIS=-219.656
LAB_PIERS_Y=(116.48,129.293)
LAB_ACCESS=[(LAB_AXIS+s*w,y)for s in (1,-1)
            for y,w in ([(126.681,.57),(129.89,.57),(131.116,1.04),(136.925,1.04)]
                   if s==1 else [(136.925,1.04),(131.116,1.04),(129.89,.57),(126.681,.57)])]
TRACK_INNER=36.14
TRACK_LANE=1.22
TURF_HALF=(35.52,54.32)
# 1_l shows two grass sectors and an east-facing jump pit. The pitch,
# runway and both circles have independent outlines. All positions estimated.
THROWS=((-247.02,-108.37,20.13,-42.0,-2.9),(-201.10,-108.19,19.71,181.7,221.3))
JUMP_PIT=(-202.78,-105.12,-194.29,-101.09)
RUNWAY=(-243.83,-103.07,1.24)
TAKEOFF=((-213.58,-1),(-211.56,-1),(-209.54,-1),(-205.24,1))
def sector(spec):
    from math import cos,sin,radians
    x,y,r,a,b=spec
    arc=[radians(a+(b-a)*i/40) for i in range(41)]
    return [(x+s*cos(p),y+s*sin(p)) for s,angles in ((r,arc),(1.21,arc[::-1])) for p in angles]
# Training nets on the southern half of the field, estimated from track.jpg.
PRACTICE_NETS=((-255.57,-79.86,-1),(-200.38,-82.88,1))
BED_RADII=(7.89,9.74)
# East entrance. The new gate, plaque and stone are deliberately separate
# from the OSM building index. Their relative spacing comes from gate_east.
# The 2024 drawing provides the guard-room reference lines independently
# of the photograph. Preserving that datum offsets the gate from the library.
GATE_AXIS=63.1343
GATE_X=265.048
GATE_FLOOR=.079
GATE_PIER=(11.421,3.517,7.348)
GATE_ORB=(9.019,1.517)
GATE_ROOM=(23.90,10.5316,GATE_FLOOR+5.10)
ROOM_WEST=262.1565
ROOM_IN,ROOM_OUT=267.1211,270.2383
ROOM_MID=(ROOM_IN+ROOM_OUT)*.5
ROOM_SLOPE=(ROOM_OUT-ROOM_IN)/GATE_ROOM[1]
def room_plan(s,offset=0.):
    d,w,h=GATE_ROOM
    y=GATE_AXIS+s*d
    a=y-s*(w/2+offset)
    b=y+s*(w/2+offset)
    dx=offset*(1+ROOM_SLOPE**2)**.5
    pts=[(ROOM_WEST-offset,a),(ROOM_IN+dx-offset*ROOM_SLOPE,a),
         (ROOM_OUT+dx+offset*ROOM_SLOPE,b),(ROOM_WEST-offset,b)]
    return pts if s>0 else pts[::-1]
GATE_TABLET=(266.845,4.461,2.197)
GATE_STONE=304.337
GATE_LIGHTS=[(GATE_STONE+2.79,GATE_AXIS+.18+(k-2.5)*2.072) for k in range(6)]
GATE_PITS=[(x,y,h) for x,h in
           ((277.49,6.368),(287.67,6.769),(294.542,6.849),(304.85,6.427))
           for y in (35.205,91.178)]
# East gate side walls, west end, Y, side, length, clear bays.
# The southern wall is interrupted by a mapped north–south junction.
GATE_RAILS=((295.57,21.69,-1,8.90,2),(265.82,19.655,-1,19.25,4),
            (267.31,106.15,1,28.435,7))
GATE_ARC_X=305.913
GATE_ARCS=((12.344,.531),(16.534,.869))
GATE_WALKS=(9.92,21.704,23.213)
GATE_END=324.
GATE_SOUTH=30.
GATE_NORTH=95.47
# Two runs on each side, broken near the outermost square tree pits.
# Visible topiary spacing and light brackets come from gate_east.jpg.
# The continuation east of the picture and the hidden northern lamps are estimates.
GATE_BEDS=tuple((a,b,y,n) for y in (31.588,94.11)
                for a,b,n in ((276.216,290.53,8),(293.44,307.681,9)))
GATE_TRIM=tuple((a+(k+.5)*(b-a)/n,y,.462) for a,b,y,n in GATE_BEDS for k in range(n))
GATE_ROAD_LIGHTS=((302.642,30.146,-1),(293.612,30.119,-1),(284.10,30.112,-1),
                  (260.63,31.497,-1),(240.36,31.217,-1),(219.21,31.316,-1),
                  (300.23,95.704,1),(291.71,95.767,1),(282.44,95.746,1),
                  (266.128,95.229,1),(240.34,95.03,1),(219.16,94.87,1))
TOWER=(-48.22,-54.61)
TOWER_RIM=36.23
PAVILION=(-259.74,42.16)
HISTORY_XY=(-221.54,48.34)
HISTORY_PANEL=(6.12,3.068,2.234,.503)
HISTORY_FOOT=.487
HISTORY_BOUNDS=(HISTORY_XY[0]-4.058,HISTORY_XY[1]-2.539,
                HISTORY_XY[0]+4.058,HISTORY_XY[1]+1.062)

def near_history(x,y,pad):
    x0,y0,x1,y1=HISTORY_BOUNDS
    return max(x0-x,0,x-x1)**2+max(y0-y,0,y-y1)**2<pad*pad

def bend_edge(a):
    """Narrow the ends of the north footpath around the two tree collars."""
    t=min(1.,max(0.,(min(a,pi-a)-.067)/.132))
    # Ease the outer course inward under the sixteen bridge stones. The
    # previous arc and curb ran beyond the bottom tread at the crown.
    e=min(1.,max(0.,(.168-abs(a-pi/2))/.097))
    return 2.452+.898*t*t*(3-2*t)-.159*e*e*(3-2*e)
MAST_XY=(-302.348,-46.177)
MAST_TOP=44.77
TREE_ISLAND=(-268.591,-135.446)
FENCE_X=-175.183
TRACK_TREES=[(-174.151,-95.91),(-174.035,-90.293),(-173.914,-83.413)]+[(-174.151,y) for y in (-77.91,-69.218,-64.743,
             -58.235,-52.816,-47.22,-41.13,-34.31,-27.9,-20.43,-15.11,-8.784,-2.463)]
SOUTH_RADIUS=53.69
SOUTH_ROAD_WIDTH=5.57
BRIDGE=((-452.510,63.240),(-410.666,67.683))
# Northern plaza at Zhiguang. Coordinates estimated using the two ellipses
# in the February 2026 image, the canopy corners and the north building edge.
GUANG_COURT=(-318.88,43.76)
GUANG_HEDGE=((-302.689,46.302),(-303.067,43.02),(-303.794,40.263),
             (-304.845,37.561),(-306.731,35.182),(-307.641,34.086))
GARDEN_RINGS=tuple((GUANG_COURT[0],GUANG_COURT[1]+s*4.595)for s in (-1,1))
GUANG_PORCH=(16.86,5.33,4.63,5.68)
GUANG_PAVING=(8.014,9.461,12.22)
GUANG_FLOWER=(-318.62,30.868)
# The access grid in panorama 1_d is west of the centroid of way 677620780.
LIDA_AXIS=-141.91
LIDA_EAST=-124.52
LIDA_TOP=13.82
LIDA_FACE=.247
LIDA_WIDTH=10.938
LIDA_PORCH=(8.112,5.166,2.454,2.969) # depth, leading coping, column centres, half-width
LIDA_GRID=(78.812,87.72,5.31)
LIDA_LANE=(-163.65,88.46,-102.17,93.54)
HE_XY=(LIDA_AXIS-8.806,81.694)
HE_FACE=(-150.411,81.097,1.276)
HE_ANGLE=.607
HE_TILT=.156
HE_CREST=(-151.157,81.005,2.384)
HE_END=(-149.51,81.94,.278)
BOOK_XY=(LIDA_AXIS+6.893,81.536)

def page_point(params,u,v,lift=0.):
    """World point on the asymmetric red pages. u starts at the left edge."""
    from math import exp,cos
    dx,dy,h,a,w,left,run,rise,fold,curve=params
    leaf=left if u<=left else w-left
    crown=curve*(leaf/left)*sin(pi*abs(u-left)/leaf)-fold*exp(-abs(u-left)/.117)
    along=u-w*.5
    return (BOOK_XY[0]+dx+cos(a)*along-sin(a)*v,
            BOOK_XY[1]+dy+sin(a)*along+cos(a)*v,h+rise*v/run+crown+lift)

MOTTO_XY=(-154.55,63.468)
MOTTO_RIDGE=(MOTTO_XY[0]+.348,MOTTO_XY[1]+.56,2.532)
MOTTO_SHOULDER=(MOTTO_XY[0]-.508,MOTTO_XY[1]-2.739,1.821)
MOTTO_FACE=(MOTTO_XY[0]-1.056,MOTTO_XY[1]+.273,1.189)
WELCOME=(-155.926,57.901,.502)
ISLAND=[(-158.07,58.47),(-157.83,57.18),(-157.12,56),(-155.34,55.31),(-152.84,54.67),
         (-143.5,54.88),(-121,55.72),(-98,56.49),(-65,56.54),(-60,57.88),(-58.47,59.86),
         (-58.46,64.45),(-59.68,66.95),(-63.41,68.12),(-151.81,69.65),(-154.66,69.58),
         (-156.174,69.36),(-157.133,68.771),(-157.715,67.826),(-157.988,66.973),(-158.07,65.42)]
# South approaches traced back as far as the near kerb of the avenue,
# using 54_r and 49_l. Keep portal, forecourt, and road mask in register.
OLD_APPROACHES=((-323.768,94.225,5.72,26.293),(-219.773,90.532,5.824,22.355))
# Panoramas 51, 54_b and 1_f. A continuous lawn meets the avenue.
# Cut around the two western planters and the paved northern threshold.
SERVICE_GRADE=.0185
SERVICE_LAWN=((-311.865,72.275),(-277.713,71.865),(-277.661,75.774),
              (-277.548,75.774),(-277.548,86.4),(-277.444,94.031),
              (-279.556,94.031),(-279.556,93.445),(-297.318,93.445),
              (-297.318,93.747),(-311.865,93.747),(-311.865,86.106),
              (-311.467,85.708),(-311.467,77.581),(-311.865,77.183))
# Door to avenue, fitted to the eight readable courses on panorama 51_r.
SERVICE_SLAB=(1.244,.349,.058)
SERVICE_ANGLE=-.0995
# From the opposite panorama 51_l the visible southward run has a
# larger pitch. Preserve the eight northern courses measured on 51_r.
# Interpolate under the camera. The last slab ends at a tapered threshold.
def front_step(i):return -296.6812-.04672*i,92.124-.58141*i
def back_step(i):return -297.377-.0656*(i-15),83.688-.6619*(i-15)
def service_step(i):
    if i<8:return front_step(i)
    if i>=14:return back_step(i)
    return tuple(a+(b-a)*(i-7)/7 for a,b in zip(front_step(7),back_step(14)))
SERVICE_STEPS=[service_step(i)for i in range(33)]
def nearest_slab(y):
    from bisect import bisect_left
    i=bisect_left(_mid_y,-y)
    return i
_mid_y=[-(a[1]+b[1])/2 for a,b in zip(SERVICE_STEPS,SERVICE_STEPS[1:])]
def service_threshold():
    from math import cos,sin
    from road_skin import LEVELS
    x,y=SERVICE_STEPS[-1]
    w,d,h=SERVICE_SLAB
    c,s=cos(SERVICE_ANGLE),sin(SERVICE_ANGLE)
    p,q=[(x+sign*w/2*c+d/2*s,y+sign*w/2*s-d/2*c,h)for sign in (-1,1)]
    def kerb(u):
        return (u,63.95-.012*(u+357)+8.865,LEVELS['avenue'])
    return [kerb(p[0]),kerb(q[0]),q,p]
HALL_LETTERS=(6.382,1.142,4.421)
CLASSROOMS=[*OLD_APPROACHES,(LIDA_AXIS,96.62,7.031,20.07)]

def oval_geometry(points):
    xs,ys=zip(*points)
    w,h=max(xs)-min(xs),max(ys)-min(ys)
    # Retain the map's centre and straight length. Refine the radius
    # separately using both boundaries of the west eight-lane straight.
    return ((min(xs)+max(xs))/2,(min(ys)+max(ys))/2,TRACK_INNER+8*TRACK_LANE,(h-w)/2,TRACK_LANE)

def turf_outline(points):
    """Clip the four green corners to the inner turns, leaving a red runoff."""
    x,y,r,t,lane=oval_geometry(points)
    half,end=TURF_HALF
    right=[]
    for i in range(49):
        v=t+(end-t)*i/48
        u=sqrt(half**2-(v-t)**2)
        right.append((u,v))
    right=[(u,-v) for u,v in reversed(right)]+right
    return [(x+u,y+v) for u,v in right]+[(x-u,y+v) for u,v in reversed(right)]


# Planting on the median. Interpolated centre lines were interpreted from
# the edge silhouette in the school photograph and the older overhead view.
MEDIAN=[
 ([(-150.2,66.73),(-146,66.69),(-143.9,65.18),(-142.32,63.17),(-139.5,62.71),(-137.4,64.21),(-135.1,66.52),(-131.71,66.85)],1.22,.97),
 ([(-147.9,56.08),(-145.05,56.55),(-143.6,57.43),(-141.46,59.61),(-138.93,60.4),(-136.54,59.3),(-134.72,57.3),(-131.54,56.84)],1.35,.94),
 ([(-126.45,57.01),(-122.3,58.25),(-120.36,60.74),(-119.09,63.07),(-117.15,65.23),(-113.21,66.6),(-109.29,66.26),(-106.93,64.71),(-104.04,64.92),(-101.89,66.77)],1.18,.86),
 ([(-114.45,57.31),(-110.89,57.53),(-107.45,59.25),(-104,59.5),(-100.79,58.48),(-98.08,57.62)],1.13,.88),
 ([(-99.09,66.68),(-97.45,65.16),(-96.22,62.13),(-94.8,60.69),(-92.11,60.83),(-90.27,62.18),(-88.19,65.82),(-85.74,66.5)],1.33,.82),
 ([(-85.48,57.97),(-81.75,58.07),(-79.35,59.07),(-76.8,61.38),(-73.19,61.58),(-70.59,59.62),(-67.53,58.25),(-63.85,58.61)],1.24,.91)]
# Zhixin's long south wing is set forward of both end stair towers. The
# glazed flights belong to the side wings, outside the sixteen-bay screen.
XIN_BAYS=16
XIN_MARGIN=.362
XIN_COPING=19.09
XIN_PORTAL=(30.05,25.31,4.362,11.381)  # axis along wall, outer width, depth, top
XIN_EAST=(8.79,23.074)
XIN_BEDS=[(-89.37,-68.12,84.78,91.81),(-39.24,-20.19,85.71,92.18),(-16.89,-7.31,85.84,91.83)]
# East apron of the lawn in the photograph of the founder's memorial.
# The statue looks east, across the road towards the library basin.
ZHOU_XY=(10.428,60.314)
ZHOU_Z=.512
ZHOU_BASE=(.765,1.059,.316)
ZHOU_STELE=(.491,.568,1.735)
ZHOU_HEIGHT=2.883
ZHOU_PAVING=(8.236,57.143,13.181,63.485)
XIN_LAWN=[(-45.26,44.7),(-43.7,42.9),(-11,42.9),(8.08,44.26),(13.181,47.82),
          (13.181,73.49),(10.221,75.913),(-38.36,75.36),(-43.94,75.08),(-45.22,71.06)]
LAWN_LEVEL=.487
LAWN_SIGN=(-44.145,59.105)

# The hipped apron is very short at the east end. 52_l and the November
# meet show the white ventilation gable; lake.jpg shows the recessed west end.
BLUE_RISE,BLUE_CUT=3.252,.369
BLUE_EAST,BLUE_WEST=.656,4.016
def blue_section(points,H):
    from math import dist
    # Midpoints on the two short walls, independent of the OSM starting corner.
    ends=sorted(((a[0]+b[0])/2,(a[1]+b[1])/2,dist(a,b)) for a,b in zip(points,points[1:]+points[:1]) if dist(a,b)<25)
    (x0,y0,w0),(x1,y1,w1)=ends
    L=dist((x0,y0),(x1,y1))
    c,s=(x1-x0)/L,(y1-y0)/L
    half=(w0+w1)/4
    # The returned long wall faces south. Positive v is south of the ridge.
    def pos(u,v,h):return x0+c*u+s*v,y0+s*u-c*v,H+.109+BLUE_RISE*h
    return pos,L,half

def blue_peak(record):
    pos,L,half=blue_section(record['points'],record['height'])
    return pos(L-BLUE_EAST,0,1)

def curve_points(pts,n=8):
    p=[pts[0],*pts,pts[-1]];out=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for i in range(n):
            t=i/n
            out.append(tuple(v+.5*t*((w-u)+t*(2*u-5*v+4*w-z+t*(3*v-3*w+z-u)))
                             for u,v,w,z in zip(a,b,c,d)))
    return out+[tuple(pts[-1])]

