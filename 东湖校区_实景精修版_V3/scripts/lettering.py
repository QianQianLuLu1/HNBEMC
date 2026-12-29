"""Measured brush strokes for two small exterior inscriptions.

The low-resolution JPEGs lose thin strokes and enclosed counters on direct
thresholding. The figures below are manual centre-line readings with local
stroke widths, in the enlarged reference windows noted for each group. Fit
smooth tapered strokes and union them before making native Blender reliefs.
"""
import shapely as sh
from shapely.geometry import Point
import numpy as np

LIBRARY='references/campus_photos/library_west.jpg'
STONE='references/panoramas/47_r.jpg'

def trace(strokes,cx,cy,span):
    geom=[]
    for row in strokes:
        control=np.asarray(row,float).reshape(-1,3)
        for _ in range(3):
            q=.75*control[:-1]+.25*control[1:]
            v=.25*control[:-1]+.75*control[1:]
            control=np.vstack([control[0],np.stack([q,v],axis=1).reshape(-1,3),control[-1]])
        circles=[Point(x,y).buffer(r/2,quad_segs=4) for x,y,r in control]
        geom.extend(sh.union(a,b).convex_hull for a,b in zip(circles,circles[1:]))
    result=[]
    for p in sh.get_parts(sh.union_all(geom).buffer(.63).buffer(-.63).simplify(.5)):
        p=sh.orient_polygons(p)
        if p.area<1.4:continue
        for ring in (p.exterior,*p.interiors):
            if sh.Polygon(ring).area<1.6:continue
            result.append([[round((x-cx)/span,6),round((cy-y)/span,6)]for x,y in list(ring.coords)[:-1]])
    return result

def create():
    # West canopy. Source crop (639,563,267,49), enlarged to 987 x 181.
    # Each character retains a separate centre so letter spacing can be edited.
    lib0=[
        [39,70,3,42,85,13,31,124,9,36,145,10,55,156,7,71,155,4],
        [59,51,4,89,37,15,105,40,17,119,56,13,129,104,11,127,146,16,111,159,17,80,154,5,55,141,2],
        [62,55,2,83,56,12,78,72,15,57,87,7],
        [78,63,6,93,76,9,87,97,12,67,109,6],
        [56,97,4,94,86,10,113,92,13],
        [68,100,9,52,118,4,77,114,10,96,115,12,77,131,6,94,139,13]]
    lib1=[
        [436,81,4,473,60,11,505,68,12,487,77,8,461,115,19,433,129,22,425,145,7],
        [470,33,5,478,45,13,472,83,17,471,125,12,470,165,7],
        [430,83,4,450,93,10,470,83,12,490,71,16],
        [426,137,8,468,111,21,498,105,15,527,115,21,513,133,16,489,148,13,477,137,4],
        [501,44,3,514,36,11,528,48,14]]
    lib2=[
        [829,36,4,843,43,15,824,63,11,807,95,10,791,119,8],
        [811,84,3,844,67,12,850,71,10,839,83,8],
        [823,96,6,832,101,12,831,150,8,842,120,4],
        [875,36,3,894,45,14,884,57,9],
        [855,62,3,849,78,10,848,91,5],
        [855,71,7,889,55,11,924,60,17,906,68,4],
        [889,69,4,868,86,8,875,132,12,883,172,7],
        [872,90,4,898,79,11,905,83,12,892,101,9,875,107,6],
        [880,104,4,901,101,8],
        [877,131,9,907,120,13,912,131,13,899,151,8],
        [882,154,8,899,149,10,918,154,8]]
    # Right-to-left lettering as seen on the west face, 47_r window
    # (500,382,146,50) at 863 x 296. Cross-check fine strokes in stone.jpg.
    rock=[
        [104,65,4,124,74,15,117,85,5],
        [56,91,6,51,109,13],
        [45,95,5,119,80,12,176,85,15,165,103,4],
        [43,121,3,77,126,7,124,114,8,188,111,6],
        [85,104,8,99,127,6,141,125,6,151,101,7,87,105,5],
        [117,98,6,116,131,7],
        [86,143,3,90,166,9,87,191,7],
        [90,145,4,134,138,10,142,144,13,135,198,8],
        [92,159,6,119,154,6],[90,174,5,119,169,6],[91,190,4,119,181,6],
        [114,190,8,90,217,7,74,227,2],[123,198,3,144,213,12,158,215,13],
        [301,68,5,309,76,14,300,110,8],
        [276,81,5,274,107,12,285,100,6,337,96,10,345,75,11],
        [292,111,4,305,122,9],
        [249,125,5,240,149,13],[247,133,9,324,118,12,380,117,12,349,131,5],
        [271,150,7,321,144,9],[263,178,6,315,168,13,341,167,6],
        [302,174,8,302,228,13,284,213,3],
        [273,196,4,256,208,12],[324,195,3,353,206,13],
        [498,78,4,512,87,16,505,135,17,504,211,10],
        [459,129,3,491,119,15,548,106,7],
        [501,124,9,463,168,14,427,199,2],
        [507,128,9,559,162,17,595,173,6,607,175,3],
        [471,185,4,512,177,12,545,177,4],
        [641,102,4,679,99,10,712,76,13,698,100,7,675,123,4],
        [647,141,5,706,128,8,726,120,5],
        [748,69,7,714,121,10],[742,80,6,775,84,13,729,128,11,705,147,3],
        [734,101,8,751,128,14,790,145,11,816,146,4],
        [707,129,5,676,164,11,642,198,4],
        [687,157,5,695,213,11,673,197,4],
        [755,149,4,738,188,11,712,225,4],
        [721,175,4,778,157,11,796,162,12,771,213,14,754,231,9,744,213,3]]
    return {'west0':trace(lib0,79,95,987),'west1':trace(lib1,473,95,987),
            'west2':trace(lib2,862,95,987),'motto':trace(rock,425,147,776)}
