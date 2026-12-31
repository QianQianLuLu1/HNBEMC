"""Closed rolled clay covering of the inscription wall, in metres.

Both pitches share their ridge and soffit centre lines. The upper arc of each
last cover is also the upper half of a tile end. Its lower arc is shared with
the scalloped drip. Neither embedded cylinders nor coincident sheets are used.
"""
from math import sin,cos,pi
from random import Random
from site_sections import HISTORY_XY
from history_shell import BED

BAYS=25
ARC=8
PAN=4
LAST=1.114
R=.072
CLAY='eaveClay'
GLAZE='eaveGlaze'
RIM='eaveRim'
RIDGE='eaveRidge'

def centre(i,v):
    # Nearly parallel through the middle. Only the two end runs turn
    # towards the shorter ridge. Do not fit the skew at the far right.
    j=i-BAYS/2
    hip=max(0,(abs(j)-9.5)/3)
    return j*(.299+.012*v)-(.286 if j>0 else -.286)*hip**1.65*(1-v)**1.9

def lift(i,v):
    t=max(0,(abs(i-BAYS/2)-10.5)/2)
    return t*t*(.049+.114*max(0,(v-.841)/.159)**2)

def mean_level(v):
    return 4.935-.834*v+.209*v*v

def station(v):
    return .121+v*(LAST-.121)

def profile(v,lap=0.,roll=0.):
    """X, Z and local through/cross position. Keep the arrises of the pan."""
    h=mean_level(v)+.069
    for i in range(BAYS+1):
        x=centre(i,v)
        a,b=lift(i,v),lift(i+1,v)
        r=R+roll
        for j in range(ARC+1):
            angle=pi*j/ARC
            yield x-r*cos(angle),h+a+r*sin(angle),i,0.
        if i==BAYS:continue
        for j in range(1,PAN):
            t=j/PAN;k=4*t*(1-t)
            u=x+r+(centre(i+1,v)-x-2*r)*t
            yield u,h+a+(b-a)*t-k*(.073-lap),i,t

def crown(i):
    # Rounded crest rising to the two tips. The last few sections are
    # steeper, giving the small returned finial in the reference.
    q=max(0.,(abs(i-BAYS/2)-10.7)/1.82)
    return .057*q*q+.122*q**7

def cover():
    x,y=HISTORY_XY
    xyz=[];faces=[];mats=[];smooth=[]
    def vertex(u,d,z):
        xyz.append((x+u,y+d,z))
        return len(xyz)-1
    def face(verts,material,rounding=False):
        if rounding:smooth.append(len(faces))
        faces.append(tuple(verts if s>0 else verts[::-1]));mats.append(material)
    def strip(a,b,mat,rounding=False):
        assert len(a)==len(b)
        for i in range(len(a)-1):
            face((a[i],a[i+1],b[i+1],b[i]),mat(i)if callable(mat) else mat,rounding)
    def line(t,values):
        return [vertex(u,s*t,z)for u,z in values]
    def crest(t,h):
        # Approximately 0.62 m between transverse ridge joints.
        for u,z,i,f in profile(0):
            e=u/3.5235
            yield u,h+crown(e*BAYS/2+BAYS/2)
    m=ARC+PAN
    main=list(profile(1.))
    rng=Random(741)
    s=1
    ridge=line(0,crest(0,5.254))
    def soffit():return ((u*(3.855/(3.8875+R)),BED)for u,*_ in main)
    floor=line(0,soffit())
    for s in (1,-1):
        rows=[ridge]
        def sweep(row,mat,rounding=False):
            strip(rows[-1],row,mat,rounding)
            rows.append(row)
        # The glossy upper ring turns into the bed of the ridge.
        for t,h,tone in ((.038,5.244,RIDGE),(.065,5.221,RIDGE),(.078,5.187,RIDGE),
                         (.081,5.156,RIDGE),(.092,5.146,RIM),(.113,5.135,GLAZE)):
            if tone==RIDGE:
                def segment(k):
                    u,z,i,f=main[k]
                    return RIM if (k-ARC//2+6)%28==0 else RIDGE
                tone=segment
            sweep(line(t,crest(t,h)),tone,True)
        def row(v,lap,roll):
            return line(station(v),((u,z)for u,z,_,_ in profile(v,lap,roll)))
        sweep(row(0.,0.,0.),RIM)
        for j in range(5):
            pans=[rng.choice(('eavePan',CLAY,GLAZE))for _ in range(BAYS)]
            def tiles(k):
                i,p=divmod(k,m)
                if p<ARC:return CLAY if i%4==0 else GLAZE
                return pans[i]
            edge=(j+1)/5
            sweep(row(edge-.024,.012,0.),tiles,True)
            sweep(row(edge,.017,.004 if j<4 else 0.),tiles,True)
            if j<4:sweep(row(edge+.006,0.,0.),RIM)
        upper=rows[-1]
        lower=upper.copy()
        # The outer rim, rolled nose and slightly recessed clay centre
        # are connected around each 16-sided circumference.
        for k in range(BAYS+1):
            a=k*m;u,z,_,_=main[a+ARC//2];z-=R
            for i in range(1,ARC):
                lower[a+i]=vertex(u-R*cos(i*pi/ARC),s*LAST,z-R*sin(i*pi/ARC))
            ring=upper[a:a+ARC+1]+lower[a+1:a+ARC][::-1]
            for d,r,mat,rounded in ((.032,R,RIM,True),(.038,.066,GLAZE,True),
                                    (.038,.059,RIM,False),(.034,.055,CLAY,False)):
                other=[vertex(u-r*cos(i*pi/ARC),s*(LAST+d),z+r*sin(i*pi/ARC))
                       for i in range(2*ARC)]
                strip(ring+ring[:1],other+other[:1],mat,rounded)
                ring=other
            face(ring,CLAY)
        rows[-1]=lower
        # At the shoulders the drip returns to the soffit behind its lip.
        def scallop(depth,delta):
            for u,z,i,t in main:
                a=lift(i,1.);b=lift(i+1,1.)
                yield u,depth-4*t*(1-t)*delta+a+(b-a)*t
        sweep(line(LAST,scallop(4.279,.066)),GLAZE)
        sweep(line(LAST-.009,scallop(4.262,.066)),RIM)
        sweep(line(1.041,scallop(4.262,.066)),RIM)
        sweep(line(.918,soffit()),CLAY)
        sweep(floor,'historyCap')
        # Close the two non-planar cheeks using their exact side profiles.
        # View from the +X end, choosing all diagonals in axial Y/Z space.
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        for idx in (0,-1):
            wall=[r[idx]for r in rows]
            profile_2d=[Vector((s*(xyz[q][1]-y),xyz[q][2],0.))for q in wall]
            triangles=tessellate_polygon([profile_2d])
            assert len(triangles)==len(wall)-2
            for a,b,c in triangles:
                cross=(profile_2d[b]-profile_2d[a]).cross(profile_2d[c]-profile_2d[a]).z
                assert abs(cross)>1e-10
                if (cross>0)!=(idx==-1):b,c=c,b
                face((wall[a],wall[b],wall[c]),RIDGE)
    return (xyz,faces,mats),smooth
