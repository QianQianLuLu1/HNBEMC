"""Stone cheeks and stepped cores at the north and south entrances of the hall.

The dimensions of the two flights stay in gym_geometry. The west face in
gym.jpg is the evidence for rough coursing. Other corners are estimates.
"""
from math import ceil,hypot
from random import Random
from kit import Vector,box,geo
from gym_geometry import LOWER_RUN,STAIR_WIDTH


def cross_section(x,y,dx,dy,points,u,v,material):
    """Extrude a profile in (run,height) along the right normal of the run."""
    from surface_mesh import extrude
    if len(points)<=5:
        # Preserve the flat polygon ends on cut blocks. The concave stair
        # profile uses the polygon triangulator below.
        n=len(points)
        vertices=[(t,h,z) for z in (u,v) for t,h in points]
        faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
        faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    else:
        vertices,faces=extrude(points,u,v,())
    geo([(x+t*dx+n*dy,y+t*dy-n*dx,z) for t,z,n in vertices],faces,material)


def stair(a,b,width,z1,z2,n,side):
    length=hypot(b[0]-a[0],b[1]-a[1])
    dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
    run=length/n
    h=(z2-z1)/n
    clear=width-side
    # One sawtooth core per flight. The stone nosing bears on its flat
    # steps. Its leading edge overhangs the riser by 18 mm.
    path=[(0,.055),(length,.055)]
    for j in reversed(range(n)):
        top=z1+(j+1)*h-.056
        path.extend([((j+1)*run,top),(j*run,top)])
    cross_section(*a,dx,dy,path,-clear/2,clear/2,'gymRiser')
    def part(t,width_at,z,w,l,depth,m):
        x=a[0]+dx*t+dy*width_at
        y=a[1]+dy*t-dx*width_at
        box(x,y,z,l if dx else w,w if dx else l,depth,m)
    for j in range(n):
        top=z1+(j+1)*h
        t=j*run
        # A pair of narrow anti-slip bands. Shorter than the stone.
        part(t+run*.5-.009,0,top-.028,clear,run+.018,.056,'gymSteps')
        part(t-.004,0,top-.076,clear-.019,.008,.036,'gymJoint')
        for off in (.018,.059):
            part(t+off,0,top+.0015,clear-.098,.016,.003,'#766E63')
        for k in range(-2,3):
            shift=(k+.246*(j%2))*1.146
            span=run-.067
            part(t+run-.5*span,shift,top+.001,.009,span,.002,'gymJoint')


def clipped(left,right,low,high,zstart,slope):
    """Clip a horizontal course at the inclined coping, in run space."""
    if slope:
        left=max(left,(low-zstart)/slope)
    if right-left<.025:return []
    up=min(high,zstart+right*slope)
    if up-low<.021:return []
    out=[(left,low),(right,low),(right,up)]
    if slope:
        t=(high-zstart)/slope
        if left+.015<t<right-.015:out.append((t,high))
    last=min(high,zstart+left*slope)
    if last-low>.006:out.append((left,last))
    return out


def return_wall(xx,foot,s,outside,z0,z1,extend):
    """Single core continuing into the landing, dressed with staggered stones."""
    from gym_detail import slope as coping
    rng=Random(4473)
    run=LOWER_RUN
    full=run+(STAIR_WIDTH if extend else 0.)
    rail=1.196
    k=(z1-z0)/run
    # In this frame the normal (dy,-dx) equals (-s,0).
    normal=-s*outside
    profile=[(0,.060),(full,.060),(full,z1+rail)]
    if extend:profile.append((run,z1+rail))
    profile.append((0,z0+rail))
    cross_section(xx,foot,0,-s,profile,-.102,.102,'gymJoint')
    for j in range(11):
        bottom=.064+j*.357
        if bottom>z1+rail:break
        upper=min(z1+rail,bottom+.341)
        a=0.
        while a<full-.006:
            b=min(full,a+(.473 if j%2 and not a else .924))
            if full-b<.227:b=full
            for lo,hi,z,slope in ((a+.007,min(run,b)-(.007 if b<=run else 0),z0+rail,k),
                                 (max(run,a)+(.007 if a>=run else 0),b-.007,z1+rail,0.)):
                if hi<=lo:continue
                piece=clipped(lo,hi,bottom,upper,z,slope)
                if not piece:continue
                for d,ma in ((normal,'splitFace'),(-normal,'gymInnerStone')):
                    depth=.156+rng.uniform(-.007,.013) if d==normal else .156
                    u,v=sorted((d*.102,d*depth))
                    cross_section(xx,foot,0,-s,piece,u,v,ma)
            a=b
    for lo,hi in ((0.,run),(run,full)):
        if lo>=hi:continue
        def pos(t):
            z=z0+min(t,run)*k
            return Vector((xx,foot-t*s,z+rail+.0545))
        n=ceil((hi-lo)/.843)
        for j in range(n):
            t=lo+(hi-lo)*j/n
            end=lo+(hi-lo)*(j+1)/n
            coping(pos(t+.003),pos(end-.003),.391,.109,'gymCoping')
    # Vertical dress stone at the foot, including a slightly projecting cap.
    box(xx,foot+s*.023,(z0+rail+.065)*.5,.334,.046,z0+rail-.065,'gymCoping')
