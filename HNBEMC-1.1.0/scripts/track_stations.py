"""Shared image stations for faces 50, 52, 53. Distances in model metres."""
from math import radians,cos,sin,pi,tau
from site_sections import PAVILION

PAVILION_PHASE=-.079
EAVE_SECTIONS=((1.28,3.27,4.039,.675,.548),(.025,2.382,5.693,1.073,.549))
OLD_PAVILION=(-260.19,41.67)
OLD_EAVES=((1.28,3.27,3.68,.87,.472),(.025,2.27,5.424,1.342,.53))
def corner(i,r,h,old=False):
    x,y=OLD_PAVILION if old else PAVILION
    a=tau*i/6+(pi/6-.184 if old else PAVILION_PHASE)
    return x+r*cos(a),y+r*sin(a),h

# Distance outside the eighth line and top of the pole base (scene 50_b).
FLAG_STATION=2.0325
FLAG_OFFSET=.327
FLAG_LEVEL=.381
# Scene 50_b, visible inner lip. An earlier visual estimate of 0.8055 m
# occluded the base. Four additional edge readings constrain the coping.
BEND_CAP=.562
BEND_RADII=(.618,.942)
# The first base is registered in scene 53. The other three remain estimates.
# Keep the second between two tree sockets, clear of the leader branches.
POLES=((-173.524,-87.61),(-173.16,-61.5),(-172.826,-31.322),(-172.485,-12.88))
SW_FLOOD=(-269.52438,-98.70943)
SOUTH_TREES=(186.42,192.56,199.74,205.77,210.26,214.55,219.68,223.83,227.396,230.161,
             233.471,236.57,239.45,243.107,249.04,253.92,259.33,264.26,269.74,275.43,281.2,287.5)
SOUTH_LAMPS=(207.61,222.4,231.554,247.51,264.89,278.92)
# First break on the 53_f panel line measured from the tangent pier.
POST_OFFSETS=(0.,3.173,6.389,10.033,13.712)
def approach(deg):
    # The inside and outside kerb lines ease out and return together. This
    # controls the GIS asphalt polygon, the footpath, lamp row and stall edges.
    def ease(t):
        t=min(1,max(0,t))
        return t*t*(3-2*t)
    return 1.61*ease((deg-232.5)/8.1)*ease((263-deg)/13.4)

def stem_radius(i,rad):
    return rad+2.71+approach(SOUTH_TREES[i])+{11:.045,12:.045,13:.32}.get(i,0)
def lamp_radius(i):
    return 49.396+approach(SOUTH_LAMPS[i])+{1:.55,2:-.115,3:.912}.get(i,0)
parking_start=233.484
def parking_lane(a):
    t=max(0,min(1,(237.94-a)/(237.94-parking_start)))
    return 56.435+approach(a)+4.813*t**2.36
def parking_edge(a):
    # The crescent widens into a rounded nose at the exit from the junction.
    t=max(0,min(1,(237.94-a)/(237.94-parking_start)))
    # Return the unoccupied end to the roadside trees after the last stall.
    s=max(0,min(1,(a-256.1)/4.4))
    return 59.121+approach(a)+2.127*t*t-2.366*s*s*(3-2*s)
