"""Local detail lines read on the four faces of panoramas 30 and 55.

All coordinates are in the campus frame. The original OSM way remains in
site.json. Only its exit through the visible concrete apron is adjusted.
"""
from math import cos,sin
from site_sections import GUANG_COURT,GUANG_PAVING,GUANG_FLOWER

# White stones inside the dark stone edging, and a second, darker band
# beside the drive. The outer footprint of the plaza is unchanged.
GUANG_AXIS_RATIO=.908
GUANG_BLOCK=.374
GUANG_DARK=11.153
GUANG_SAGO=(GUANG_FLOWER[0]-.882,GUANG_FLOWER[1],1.402)
def planter_profile(t,w=1.875):
    # The long flower bed is curved even along its straighter north edge.
    # Cross-section based on the visible coping in 55_r and 55_b.
    from math import copysign
    def bend(q):return copysign(abs(q)**.915,q)
    return (GUANG_FLOWER[0]+(w+4.131)*bend(cos(t)),GUANG_FLOWER[1]+w*bend(sin(t)))
# The newer facade photo shows a curved verge and a single row of clipped
# bushes in front of the letters. Their supports stand well behind it.
GUANG_SIGNS=((-300.17,42.07),(-301.11,38.78),(-303.06,36.06),(-305.71,33.852))
GUANG_KERB=(-.788,.471)
def verge_at(t,r):
    return GUANG_COURT[0]+r*cos(t),GUANG_COURT[1]+r*sin(t)
def sign_lawn():
    a,b=GUANG_KERB
    return [verge_at(a+i*(b-a)/68,GUANG_PAVING[-1]+.01) for i in range(69)]+[
        verge_at(b,18.35),verge_at(.153,20.52),verge_at(-.276,19.976),
        (-302.109,33.469),(-306.472,33.335),verge_at(a,14.58)]
def back_shrubs():
    from site_sections import curve_points
    return curve_points([(-296.687,44.678),(-297.479,39.615),(-299.781,35.208),
                         (-302.731,32.235),(-303.735,30.784)],17)[::4]
GUANG_POT_R=4.13
GUANG_POT_ASPECT=.851
GUANG_BOX=(-310.433,33.874)
# Phase spacing and height are visual estimates. Only the single visible
# span with three conductors is reproduced, not a utility network.
COURT_SPAN=((-351.75,35.842,15.153),(-294.117,44.828,12.192))
def court_wire(t,side=0):
    from math import hypot
    (x,y,z),(u,v,h)=COURT_SPAN
    length=hypot(u-x,v-y)
    off=side*1.032/length
    return (x+t*(u-x)-off*(v-y),y+t*(v-y)+off*(u-x),
            z+t*(h-z)+(.881 if not side else 0)-4*t*(1-t)*(1.74 if side else 1.292))
GUANG_LAWN=(-326.882,34.244)
def border(r,a,z=.117,ratio=GUANG_AXIS_RATIO):
    return (GUANG_COURT[0]+r*cos(a),GUANG_COURT[1]+ratio*r*sin(a),z)

# World-frame kerbs of the planted corners on either side of the opening.
# Order from east to west including the two curved returns seen on 30_f/l.
BAMBOO_EDGE=((29.186,29.104),(26.811,29.187),(24.772,29.49),(23.138,29.969),
    (21.554,30.713),(20.134,31.955),(19.311,32.884),(18.499,33.756),
    (18.155,34.353),(17.972,35.231),(17.871,36.916),(17.863,39.046))
WEST_EDGE=((9.521,39.046),(9.75,36.225),(9.793,34.748),(9.819,33.258),
    (9.612,32.539),(9.311,31.868),(8.795,31.134),(8.093,30.572),
    (6.996,29.943),(-1.692,29.592),(-11.341,29.766))
BAMBOO_ORIGIN=(21.619,35.167,.116)
GRATES=(((18.819,32.667),(19.338,32.291),(19.06,32.074),(18.609,32.417)),
        ((16.953,38.49),(17.414,38.329),(17.393,37.672),(16.966,37.674)))
# The two continuous forecourt joints are visible across the boundaries
# of 30_b / 30_l and 30_r / 30_f. Shorter saw cuts meet them at a stagger.
APRON_COVERS=((15.505,27.66,.392,.316),(15.094,24.236,.345,.626))
APRON_JOINTS=(((13.987,19.856),(13.521,39.754)),
              ((17.302,19.86),(17.56,37.468)),
              ((-31.164,26.723),(15.075,27.56)),((15.935,27.58),(54.17,28.132)),
              ((9.354,31.626),(13.712,31.673)),((17.458,30.61),(21.061,30.69)),
              ((9.924,34.748),(13.651,34.302)),((13.651,34.302),(17.922,33.906)),
              ((13.599,36.099),(17.747,36.127)))
# Preserve the centre line outside the locally observed junction. The two
# endpoints agree with OSM service way 677620774 to within a centimetre.
NORTH_LINK=((14.122,25.224),(14.035,30.1),(13.929,36.645),(14.3,39.41),
            (15.54,41.255),(18.113,43.472),(19.565,45.686),(19.579,47.217))
WEST_PATCH=((8.6,40.009),(5.8,40.634),(-8.181,39.875),(-11.339,29.801))
EAST_PATCH=((18.324,39.442),(19.21,39.501),(24.557,37.622),
            (27.078,36.525),(30.21,34.802),(30.3,29.337))
def apron():
    return [(-41.92,20.921),(-22.612,19.681),(-17.048,19.721),(57.563,19.571),
        (66.276,21.122),(66.312,28.29),(51.481,28.648),(35.702,28.872),
        *BAMBOO_EDGE,(17.971,39.428),(18.726,40.567),(20.258,42.024),
        (23.272,44.067),(23.69,46.025),(23.826,47.217),(15.236,47.217),
        (15.158,46.513),(14.483,45.712),(11.067,43.035),(9.883,41.253),
        *WEST_EDGE,(-39.565,30.173)]
