"""Convert a subset of image landmarks to identifiable inspection targets.

The photographic correspondences and their re-projections stay frozen.
No coordinate is fitted or snapped using an observation or a nearest mesh.
"""
from pathlib import Path
import json
import math
from site_sections import GATE_X, GATE_AXIS, GATE_PIER, GATE_FLOOR, LIDA_AXIS, LIDA_PORCH, COURT_DATUM

ROOT=Path(__file__).resolve().parents[1]


def physical_point(view,n,label,xyz):
    x,y,z=xyz
    if view=='gate_west' and n==1:
        # Keep the historical photo tag at +7.686 for the image comparison.
        # The north end of the lintel in west.py is 6.5 + 2.37/2.
        return '北端门楣朝外侧上角，取外墙顶沿',(x,y,6.5+2.37/2)
    if view=='gate_east' and n in (11,12,15,16):
        direction=-1 if n in (11,15) else 1
        side='南' if direction<0 else '北'
        d,w,h=GATE_PIER
        if n in (11,12):
            # See entrance.pillars: the plinth overhangs the shaft by 7 mm.
            r=(w+.014)/2
            return side+'门柱黑石基座朝东外角下缘',(GATE_X+r,GATE_AXIS+direction*(d+r),GATE_FLOOR)
        r=(w+.335)/2
        return side+'门柱白石帽朝东内角下缘',(GATE_X+r,GATE_AXIS+direction*(d-r),h-.083)
    if view=='lida' and n in (12,20):
        # The masonry projection is measured along the actual skew facade.
        walls=json.loads((ROOT/'data/buildings.json').read_bytes())
        a,b=next(v['points'][2:4] for v in walls if v['id']==677620780)
        c,s=[(u-v)/math.dist(a,b) for u,v in zip(b,a)]
        depth,_,offset,_=LIDA_PORCH
        side=-1 if n==12 else 1
        u=(LIDA_AXIS-a[0])/c+side*offset
        d=depth-.445+.925/2
        return ('西' if side<0 else '东')+'前柱石台南边上沿中点',(
            a[0]+c*u+s*d,a[1]+s*u-c*d,.153+.177/2)
    if view=='zhixin' and n in (12,13):
        return label+'外角与门廊平台交点',(x,y,.654)
    if view=='avenue' and n in (1,3,5,7):
        # Top flange, road-facing western corner, clear of the four bolts.
        return label+'上底板临路西角',(x-.393/2,y+(-1 if n in (1,5) else 1)*.402/2,.162)
    if view=='court_cross' and n==1:
        return label+'，线中交点取漆面',(x,y,COURT_DATUM+.0922)
    if view=='pavilion' and n in (6,8):
        return label+'，柱轴与周围台面延长面交点',(x,y,.377+.143/2)
    if view=='residences' and n==3:
        return label+'上面东北角',(x+.215,y+.215,.235)
    return label,xyz


def location(view,n,row):
    label=row['地物']
    original=json.loads(row['本版XYZ_m'])
    new,xyz=physical_point(view,n,label,original)
    if label==new:
        return label,'原片对应模型点',xyz
    return new,'按存档构件尺寸另取复测位置，照片点仅指示同一构件',xyz


# Keep the screenable locations near both gates, the south residences and
# the northern perimeter. Include two roof/ground pairs on fixed structures.
SHORT=(1,3,5,8,12,14,15,18,21,23,26,27,29,30,32,35,39,40,43,44,45,48,
       53,102,108,110,113,114,124,125,126,127,128,129,135,136,137,138,
       139,140,141,143,144,145,146,148,149,150)
HIGH=(3,5,8,18,30)
