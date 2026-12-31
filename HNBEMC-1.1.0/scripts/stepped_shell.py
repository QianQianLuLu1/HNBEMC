"""Create continuous finished faces of adjoining steps with common edge indices.

The cells are bounded by actual section stations, not by a voxel resolution.
Along a periodic angle the first and last meridians use the same indices.
A point on the polar axis is shared by the complete fan at that elevation.
"""
from itertools import product
from math import sin,cos,tau
from site_sections import GATE_STONE,GATE_AXIS,GATE_FLOOR,BED_RADII

GROUND=.8665
GATE='东门｜分段花岗岩花池与环形踏步'


def envelope(axes,material,world,*,polar=False,reverse=False,surface=None,split_top=False):
    sizes=[len(q)-1 for q in axes]
    cells={}
    for index in product(*(range(n) for n in sizes)):
        key=material(*[(d[i]+d[i+1])*.5 for d,i in zip(axes,index)])
        if key:cells[index]=key
    coords=[];lookup={};faces=[];mats=[]
    def vertex(q):
        a,b,c=q
        if polar:b=b%sizes[1] if a else 0
        key=(a,b,c)
        if key not in lookup:
            lookup[key]=len(coords)
            coords.append(world(*(d[i] for d,i in zip(axes,key))))
        return lookup[key]
    # Combine coplanar runs in each strip. Keep all endpoints needed by
    # neighbouring strips to prevent T junctions at changes in width/height.
    strips={}
    for index,m in cells.items():
        for k,s in product(range(3),(-1,1)):
            adjacent=list(index)
            adjacent[k]+=s
            if polar:adjacent[1]%=sizes[1]
            if tuple(adjacent) in cells:continue
            if polar and k==0 and s<0 and not index[0]:continue
            along=0 if k==2 else 2
            across=3-k-along
            station=index[k]+int(s>0)
            face=surface(index,k,s,m) if surface else m
            # Keep the bottom of a wide stair on its transverse stations.
            # A long diagonal from one cheek to the other would turn a
            # 29 mm return into a triangle below 0.4 mm in altitude.
            # Inlaid stair treads can have intermediate cross joints on
            # *both* borders of a nosing. Match their stations across the top.
            column=index[along] if not polar and k==2 and (s<0 or split_top) else None
            key=(k,s,station,along,across,index[across],face,column)
            strips.setdefault(key,[]).append(index[along])
    needed=set()
    runs=[]
    for (k,s,station,along,across,j,m,_),ticks in strips.items():
        def columns(t):
            q=[0,0,0];q[k]=station;q[along]=t;q[across]=j
            a=vertex(q);q[across]+=1
            return a,vertex(q)
        start=ticks[0]
        for n,t in enumerate(ticks):
            if n<len(ticks)-1 and ticks[n+1]==t+1:continue
            pairs=[columns(i)for i in range(start,t+2)]
            needed.update(pairs[0]+pairs[-1])
            flip=(s<0)^reverse^(along!=(k+1)%3)
            runs.append((pairs,flip,m))
            if n<len(ticks)-1:start=ticks[n+1]
    for pairs,flip,m in runs:
        left,right=([i for i,p in enumerate(pairs)if p[j] in needed]for j in range(2))
        # Walk from the outside in. At r=0 the final quad is a triangle.
        while len(left)>1:
            a,b=left[-1],right[-1]
            next_tick=max(left[-2],right[-2])
            if left[-2]==next_tick:left.pop()
            if right[-2]==next_tick:right.pop()
            f=tuple(dict.fromkeys((pairs[left[-1]][0],pairs[a][0],
                                   pairs[b][1],pairs[right[-1]][1])))
            assert len(f)>=3 and (len(left)==1)==(len(right)==1)
            faces.append(f[::-1] if flip else f);mats.append(m)
    order=sorted(needed)
    new={old:i for i,old in enumerate(order)}
    coords=[coords[i]for i in order]
    faces=[tuple(new[i]for i in f)for f in faces]
    return coords,faces,mats


def emit(mesh):
    from kit import B,geo
    from structural_seams import closed_fan,volume
    import numpy as np
    xyz,faces,mats=mesh
    assert closed_fan(faces) and volume(faces,np.array(xyz))>0
    geo(xyz,faces,mats[0])
    B.indices[-len(mats):]=[B.mats.setdefault(m,len(B.mats))for m in mats]


def roundel(cx=GATE_STONE,cy=GATE_AXIS):
    r,R=BED_RADII
    radii=sorted([0.,r-.06,r,r+.083,r+.17,r+.28,r+.41,R-.32,R-.24,R-.18,R,R+.05])
    levels=[GATE_FLOOR,.329,.451,.722,.838,GROUND,.99,1.077,1.105]
    sector=tau/8
    # Include exact angular breaks of the soil, upstand and coping.
    half=[0.,(sector*.5-.30)/3,2*(sector*.5-.30)/3,sector*.5-.30,
          sector*.5-.293]+[sector*.5-.266+.0266*j for j in range(10)]
    period=half+[sector*.5]+[sector-x for x in reversed(half[1:])]
    angles=[j*sector+a for j in range(8) for a in period]+[tau]
    def section(d,a,z):
        t=abs(a%sector-sector*.5)
        if t<.266 and r+.17<d<R-.18 and z>1.077:return 'soil'
        if t<.30 and r-.06<d<R+.05 and .99<z<1.077:return 'travertine'
        if t<.293 and r<d<R and z<.99:return 'yellowStone'
        if z<.329 and d<R-.32:return 'yellowStone'
        if .329<z<.451 and d<R-.24:return 'travertine'
        if .451<z<.722 and d<r+.28:return 'yellowStone'
        if .722<z<.838 and d<r+.41:return 'travertine'
        if .838<z<GROUND and d<r+.083:return 'roundelTurf'
    return envelope((radii,angles,levels),section,lambda d,t,z:
                    (cx+d*cos(t),cy+d*sin(t),z),polar=True)


def stair(world):
    from site_sections import XIN_PORTAL
    from road_skin import LEVELS
    from xin_court import STAIR_FRONT,STEP,JOINT
    centre,w,d,_=XIN_PORTAL
    floor=.654
    rise=(floor-LEVELS['apron'])/5
    # Set every tread to a single depth. The change in width behind
    # the first tread is retained. Intermediate risers have no back faces.
    depths=[0.,d+.05]+[STAIR_FRONT-(4-i)*STEP for i in range(5)]
    depths[-1]-=JOINT
    half=[(w+.159)/2]+[(w+.217+i*.08)/2 for i in range(5)]
    heights=[floor]+[floor-i*rise for i in range(5)]
    widths=[-q for q in reversed(half)]+half
    levels=[0.]+sorted(set(heights+[h-.051 for h in heights]))
    def section(x,y,z):
        i=next(k for k,t in enumerate(depths[1:])if t>y)
        if abs(x)>half[i] or z>heights[i]:return None
        return 'xinLanding'
    def facing(index,k,s,m):
        # A darker front arris flush with the riser, not a protruding
        # second box spanning between consecutive steps.
        x,y,z=index
        if k==1 and s>0 and y and levels[z]>=heights[y]-.051:
            return '#8A8A7E'
        return m
    return envelope((widths,depths,levels),section,lambda x,y,z:world(centre+x,y,z),
                    reverse=True,surface=facing)
