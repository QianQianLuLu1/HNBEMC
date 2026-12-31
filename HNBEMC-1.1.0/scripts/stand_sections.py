"""Surveyed image planes and extents of the west dais, in local campus metres."""
from site_sections import (DAIS_X as X,DAIS_Y as Y,DAIS_SPAN,DAIS_WIDTH,
                           DAIS_SILL as SILL,DAIS_HEIGHT as H,DAIS_BAY)
from stepped_shell import envelope

L=DAIS_SPAN/2
RISER=(H-.029)/17
DEPTH=.298
LIP=.264
ENDS=(-87.948,-3.530)
BASE='西看台｜灰砖台基、内凹门洞与高窗'
STAIRS='西看台｜南北两梯与分段坐席'
UPPER='西看台｜后墙与斜撑留口'
T='daisTiles'

def banks():
    for i,side in enumerate((-1,1)):
        start=Y+side*(L+4.91)
        stride=(ENDS[i]-start)/4
        for j in range(4):
            yield side,j,start+stride*(j+.5),abs(stride)-.012

def masks():
    """Ground-bearing portions only. The projecting deck spans clear."""
    yield (X-3.655,Y-L,X-LIP,Y+L)
    for side in (-1,1):
        m=Y+side*(L+8*DEPTH)
        yield (X-3.394,m-8*DEPTH,X-1.425,m+8*DEPTH)
    for s,j,m,w in banks():
        yield (X-LIP-3*.732,m-w/2,X-LIP,m+w/2)

def pedestal():
    # The outer 0.35 m of rubber sits 89 mm above the campus zero.
    # Step the concrete footing back before it reaches that return.
    a=DAIS_WIDTH*.5
    half=[a,4.97,6.33,L-.18,L]
    dims=([-i for i in reversed(half)]+half,[-.035,.192,LIP,.421,3.327,3.655],
          [0.,.092,.108,SILL,2.219,SILL+.739,H-.518])
    def material(u,d,z):
        t=abs(u)
        if z<.108:
            if d>LIP or z>.092:return 'oldSteps'
            return
        if t>=L-.18 or not .192<d<3.327:return
        if t<a and z<2.219:return
        if 4.97<t<6.33 and SILL<z<SILL+.739 and d<.421:return
        return T
    def facing(index,k,s,mat):
        i,j,l=index
        if k==0 and (dims[0][i]==a and s<0 or dims[0][i+1]==-a and s>0):
            return 'daisPlaster'
        return mat
    return envelope(dims,material,lambda u,d,z:(X-d,Y+u,z),surface=facing,split_top=True)

def deck():
    # No ceiling face is duplicated between the stone coping and slab.
    edge=[(X-.29,Y-L),(X+.21,Y-L+.52),(X+.21,Y+L-.52),(X-.29,Y+L),
          (X-3.65,Y+L),(X-3.65,Y-L)]
    v=[(x,y,z)for z in (H-.518,H-.06,H)for x,y in edge]
    f=[(5,4,3,2,1,0),(12,13,14,15,16,17)]
    materials=[T,'stepTops']
    for k,m in ((0,T),(6,'stepTops')):
        for i in range(6):
            a=k+i;b=k+(i+1)%6
            f.append((a,b,b+6,a+6));materials.append(m)
    return v,f,materials

def flight(side):
    tops=[H-RISER*k for k in range(1,17)]
    dims=([1.425,3.394],[i*DEPTH for i in range(17)],sorted([0.,*tops]+[t-.042 for t in tops]))
    def fill(x,y,z):
        top=tops[int(y/DEPTH)]
        if z<top:return 'stepTops' if z>top-.042 else 'oldSteps'
    return envelope(dims,fill,lambda d,v,z:(X-d,Y+side*(L+v),z),reverse=side==1)

def bleacher(centre,length):
    tops=[.389,.693,.997]
    levels=sorted([0.,*tops]+[h-d for h in tops for d in (.043,.071,.112)])
    dims=([-.5*length,.5*length],[i*.732 for i in range(4)],levels)
    def fill(u,d,z):
        t=tops[int(d/.732)]
        if z<t:return '#BBBAB1'if z>t-.043 else '#878782'
    def facing(index,k,s,mat):
        i,j,l=index
        if k==1 and s<0 and abs(levels[l]-(tops[j]-.112))<.0001:return '#696F6E'
        return mat
    return envelope(dims,fill,lambda u,d,z:(X-LIP-d,centre+u,z),surface=facing)

def screen():
    # Clearance in the upper return for the four inclined canopy arms.
    cuts=[.5*DAIS_BAY,1.5*DAIS_BAY]
    half=[1.188,1.332,*[t+d for t in cuts for d in (-.213,.213)],L-.144,L]
    dims=([-t for t in reversed(half)]+half,[2.884,2.973,3.148,3.164],
          [H,H+2.408,H+2.52,H+2.944,H+3.031])
    def fill(u,d,z):
        v=abs(u)
        if z>H+2.52 and any(abs(v-t)<.213 for t in cuts):return
        if 1.188<v<1.332 or v>L-.144:return 'canopyWhite'
        if v<1.188 and z<H+2.408:return
        if z>H+2.944:return 'white'
        if 2.973<d<3.148:return 'daisPlaster'
    return envelope(dims,fill,lambda u,d,z:(X-d,Y+u,z),split_top=True)
