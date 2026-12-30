"""Additional test readings frozen after fixing dimensions and matching poses.

These observations use the same photographs as the construction set, but are
never given to the solver or used to revise the component dimensions. They
test extrapolation to other points, not absolute geodetic accuracy.
"""
from site_sections import *

def register(bs):
    from fieldwork import Wall
    from gym_geometry import (CX,WALL_N,PIER_HALF,quadrilateral,mapped,inner,
        STAIR_WIDTH,DECK_X,DECK_Y,RUN,LOWER_RUN)
    from sightings import change,keep
    groups={}
    # Fourth-storey high lights. Registration used centres on the top storey.
    s=Wall(bs[1318424885],1)
    h=(bs[1318424885]['height']-.315)/5
    q=[]
    for i,uv in enumerate([(641,891),(758,882),(944,871),(1039,864),(1189,859),(1272,854)]):
        x=(15.161,18.782,24.347,27.968,33.523,37.144)[i]
        u=(15.136,18.687,24.873,28.424,34.418,37.969)[i]
        q.append(change('四层连廊第%d高窗中心'%(i+1),s,(x,-2.047,.315+3*h+2.384),
                        (u,-2.047,11.365+2.384),uv,'verify'))
    groups['academic2']=q
    # The recessed third floor and second-floor return are distinct from the
    # measured upper window strips at the plane of the outer wall.
    g=Wall(bs[677620789],-1)
    q=[]
    for i,uv in enumerate([(775,403),(858,399),(944,398),(1029,394),(1189,391)]):
        x=(14.77,19.24,23.69,28.13,34.746)[i]
        q.append(keep('北翼三层第%d连窗中心'%(i+1),g(x,-1.534 if i<4 else .052,9.513),uv,'verify'))
    groups['zhiguang']=q
    pts=quadrilateral()
    def f(x,y,z):return (*mapped(pts,*inner(CX+x,WALL_N+y)),z)
    q=[]
    for i,uv in enumerate([(363,820),(481,827)]):
        q.append(change(['西折梯下口内扶壁顶','西折梯下口外扶壁顶'][i],f,
              (-16.467-4.08-i*6.053,8.793+4.08,1.32),
              (-DECK_X-RUN-i*STAIR_WIDTH,DECK_Y+LOWER_RUN,1.32),uv,'verify'))
    for i,uv in enumerate([(253,825),(288,829),(343,837)]):
        c=1-2*i/3
        q.append(change('门廊东起第%d石柱外脚'%(i+1),f,
              (c*15.483,8.793,.112),(c*PIER_HALF,DECK_Y,.112),uv,'verify'))
    groups['gym']=q
    return groups
