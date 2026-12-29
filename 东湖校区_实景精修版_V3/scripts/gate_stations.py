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
GATE_SOUTH=50.79
GATE_NORTH=75.67
SOUTH_PYLON=60.30
NORTH_PYLON=68.57
WATCH_END=71.874
SPOTS=(72.599,70.134,66.576,63.493,60.434,57.131)
LAMP_X=-360.155
LAMP_Z=8.155
# Last two characters and the smaller signature lie on the adjacent face.
GOLD_LINE=(72.68,71.28,69.98,68.52,66.998,65.536,64.05,62.535,61.083,59.53,57.947,56.498)
