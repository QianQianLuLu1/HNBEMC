"""Visible structure of the old west entrance, shared by mesh and photo audit.
Scene 56 predates the rebuilt promenade. Keep the lake-side streets out.
"""
# The approach to the present park bridge is visible on lake.jpg. The
# diagonal line of short white posts is between the darker paving and the
# pale bridge approach. Edge stations follow OSM 1372606590 and its crossing.
BRIDGE_DIVIDE=((-371.86,54.56),(-382.69,76.945))
BRIDGE_APRON=[(-411.12,72.24),(-410.2,63.09),(-391,61.89),(-385.5,60.91),
              (-380,55),BRIDGE_DIVIDE[0],BRIDGE_DIVIDE[1],(-387,72.4),(-400,71.95)]
BRIDGE_CROSS=[BRIDGE_DIVIDE[0],(-369.1,54.4),(-369,76),BRIDGE_DIVIDE[1]]
BRIDGE_POSTS=[(-372.185-10.83*t,54.56+22.385*t)for i in range(15)for t in [(i+.5)/15]]
BRIDGE_LAMPS=((-381.221,58.36),(-386.915,71.713),(-370.451,73.049),(-370.868,55.998))
# The cap rises to the south across the wall. The oblique top occurs on
# both sides of the lintel in panoramas 56_b (badge) and 54_f (rear).
from math import atan2,cos,sin
# The two end nodes describe an entrance line and do not give the width
# of the lintel. Keep the middle mapped node on the axis of the traffic lane.
MAP_GATE=((-357.795,74.199),(-357.53,63.946),(-357.501,54.991))
AXIS_X,AXIS_Y=MAP_GATE[1]
ANG=atan2(MAP_GATE[2][0]-MAP_GATE[0][0],MAP_GATE[0][1]-MAP_GATE[2][1])
LOCAL_X,LOCAL_Y=-357.65,64.435
# Re-estimated and checked by west_fit.py every time the data are rebuilt.
SCALE=1.09985832
RISE=.44247228
FACE_Y=53.98+.26107589
INNER_Y=53.98-.89703999
LIFT=.18673345
GROUND=.042
WALK=.029
def world(point,scale=SCALE):
    x,y,*tail=point
    dx,dy=(x-LOCAL_X)*scale,(y-LOCAL_Y)*scale
    return (AXIS_X+dx*cos(ANG)-dy*sin(ANG),AXIS_Y+dx*sin(ANG)+dy*cos(ANG),*tail)
def local(point):
    x,y,*tail=point
    dx,dy=x-AXIS_X,y-AXIS_Y
    return (LOCAL_X+(dx*cos(ANG)+dy*sin(ANG))/SCALE,LOCAL_Y+(dy*cos(ANG)-dx*sin(ANG))/SCALE,*tail)
def rectangle(x,y,w,d):
    return [world((x+a*w*.5,y+b*d*.5))for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
def orient(objects):
    from mathutils import Matrix
    h=Matrix.Diagonal((SCALE,SCALE,1.,1.))
    for ob in objects:
        if ob.type=='MESH':
            if '校徽圆盘' not in ob.name:ob.data.transform(h)
            ob.data.update()
        else:assert ob.type in ('CURVE','FONT'),ob
        ob.location=world(ob.location)
        ob.rotation_euler.z+=ANG

CREST_X,CREST_Y,CREST_Z=-358.675,55.092,9.536+RISE
CREST_WIDTH,CREST_DEPTH=2.54,.465
CREST_LOW,CREST_HIGH=10.186+RISE,11.39+RISE
CREST_SOUTH=CREST_Y-CREST_WIDTH*.5
CREST_NORTH=CREST_Y+CREST_WIDTH*.5
def crest_prism():
    west=CREST_X
    east=west+CREST_DEPTH
    return [(x,y,z if top else 7.75) for top in (False,True)
            for x,y,z in ((west,CREST_SOUTH,CREST_HIGH),(east,CREST_SOUTH,CREST_HIGH),
                          (east,CREST_NORTH,CREST_LOW),(west,CREST_NORTH,CREST_LOW))]
GATE_SOUTH=50.79
GATE_NORTH=75.67
SOUTH_PYLON=60.30
NORTH_PYLON=68.57
WATCH_END=71.874
SPOTS=(72.599,70.134,66.576,63.493,60.434,57.131)
LAMP_X=-360.155
LAMP_Z=8.155+LIFT
BOX_X=-357.325
CHECKPOINTS=(59.194,67.53,69.66,70.89)
FOLDS=((57.354,59.545,'南'),(69.315,70.468,'北'))
# Paved gate forecourt tapers into the mapped avenue and promenade.
DRIVE=[(-368.995,58.562),(-365.677,56.809),(-361.151,55.894),(-354.397,55.978),
       (-352.355,57.824),(-349.38,59.553),(-349.372,68.344),(-352.92,69.991),
       (-354.728,71.442),(-360.806,71.532),(-365.441,70.355),(-369.04,69.003)]
WINGS=[(-363.52,53.581),(-361.68,48.437),(-353.662,48.508),(-350.308,56.692),
       (-349.465,69.17),(-352.639,74.776),(-352.826,83.51),(-362.22,83.51),
       (-362.22,76.034),(-365.546,75.278),(-367.461,70.079),(-367.22,56.41)]
BOLLARDS=[(-363.45,55.79),(-362.6,55.62),(-361.75,55.46),(-360.9,55.34),(-360.05,55.35),
          (-367.14,70.63),(-365.76,70.95),(-364.38,71.26),(-363.,71.60),(-361.62,71.96)]
# The 54_f points are for checking the reverse face only.
BACK_CHECKS=(('门额南端上缘',(101,333),(-356.025,50.79,7.685)),
             ('门额南端下缘',(101,361),(-356.025,50.79,5.315)),
             ('南墙内侧柱脚',(170,420),(-356.1275,56.759,.093)),
             ('徽墙高端',(147,281),(-356.625,53.43,10.7)))
def back_points():
    for name,uv,p in BACK_CHECKS:
        v=crest_prism()[5] if name=='徽墙高端' else (*p[:2],WALK) if name=='南墙内侧柱脚' else p
        yield name,uv,world(v),p
# Last two characters and the smaller signature lie on the adjacent face.
GOLD_LINE=(72.68,71.28,69.98,68.52,66.998,65.536,64.05,62.535,61.083,59.53,57.947,56.498)
