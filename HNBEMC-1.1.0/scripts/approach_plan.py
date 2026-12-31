"""Paired 49 and 54 cube faces. Coordinates are local image estimates.
At the western teaching entrance a clearance to the modelled road takes
precedence over the uncorrected ray through the near tree trunk."""
ACADEMICS=[(-223.638,76.31),(-214.464,77.333)]
READOUT=[(-223.358,74.101),(-214.136,74.171)]
BOARDS=[((-224.638,75.611),(-227.917,72.092)),
        ((-213.652,76.073),(-210.144,73.252))]
BEDS=[(-329.128,76.315,3.296,2.98),(-318.055,76.243,3.952,2.963)]
GLOBE_Z=3.602
def board(index,t):
    a,b=BOARDS[index]
    return tuple(x+t*(y-x) for x,y in zip(a,b))
