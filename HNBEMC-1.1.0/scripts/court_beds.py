"""Shared horizontal limits of the north stair landing and raised west planting beds."""
from site_sections import COURT_DATUM

# Use the existing tree centres, including five planted by the wider site pass.
NORTH=tuple(sorted([(-95.07+4.29*i,44.879) for i in range(9)]+
    [(x,44.65) for x in (-131.55,-122.06,-115.519,-105.411,-101.032)]+
    [(x,44.6) for x in (-157.,-148.,-139.,-112.,-103.)]))
RIM=.616
TOP=.066
CUT=.006
# Distribute the row between three backboards, leaving a wider bay on each axis.
WEST_X=(-160.64,-157.17,-153.70,-148.11,-144.15,-140.19,-136.23,
        -130.57,-126.21,-121.85,-117.49,-111.66,-108.49)
WEST_Y=2.97
WEST_TOP=COURT_DATUM+.3115


def landing(box,left,right,south,north,z,t,mat,north_row=True):
    """Tile an apron as strips, leaving the inside of every socket empty."""
    def tile(x0,x1,y0,y1):
        if x1-x0>.001 and y1-y0>.001:box((x0+x1)/2,(y0+y1)/2,z-t/2,x1-x0,y1-y0,t,mat)
    x0=left
    for x,y in NORTH:
        lo,hi=x-(RIM+CUT),x+(RIM+CUT)
        if hi<=left or lo>=right or y+RIM+CUT<=south or y-RIM-CUT>=north:continue
        tile(x0,max(left,lo),south,north)
        if north_row:
            tile(max(left,lo),min(right,hi),south,y-RIM-CUT)
        else:
            tile(max(left,lo),min(right,hi),y+RIM+CUT,north)
        x0=min(right,hi)
    tile(x0,right,south,north)


def north_soil(box):
    soil=TOP-COURT_DATUM
    outer=RIM
    inner=outer-.073
    for x,y in NORTH:
        box(x,y,soil-.033,2*inner,2*inner,.066,'soil')
        for d in (-1,1):
            off=(inner+outer)*.5*d
            box(x+off,y,soil-.004,outer-inner,2*outer,.113,'curb')
            box(x,y+off,soil-.004,inner*2,outer-inner,.113,'curb')


def western_soil(box,x):
    # Four separate stone shoulders around soil. In the original the trees
    # started below the stone core and the bed intersected the south kerb.
    outer=.718
    inner=.634
    depth=.536
    lip=.071
    for d in (-1,1):
        box(x+d*(inner+outer)*.5,WEST_Y,.218,outer-inner,depth*2,.254,'stoneCourse')
        box(x,WEST_Y+d*(depth-lip*.5),.218,inner*2,lip,.254,'stoneCourse')
    box(x,WEST_Y,.20125,inner*2,(depth-lip)*2,.2205,'soil')
