"""Only six fit points in avenue.jpg. No changes to the camera or check pixels."""
from pathlib import Path
from math import atan2, radians, cos, sin, hypot, dist
import json
import numpy as np
from projection_audit import expected
ROOT=Path(__file__).resolve().parents[1]
HOME=[(-263.57,57.12),(-262.46,70.01),(-255.18,56.6),(-255.25,70.11),(-247.05,56.71),(-246.78,70.18)]
UV=[(1596,1184),(482,1173),(1424,1065),(643,1053),(1323,993),(746,978)]
Z=.106
def camera():return json.loads((ROOT/'data/v100_poses.json').read_text('utf8'))['avenue']
def inverse(shot,pixel,h):
    x0,y0,z0=shot['pos']
    dx,dy,dz=np.subtract(shot['target'],shot['pos'])
    w,ht=shot['size']
    a=atan2(dy,dx);b=atan2(dz,hypot(dx,dy));t=radians(shot.get('roll_degrees',0))
    fx=w*shot['lens']/36
    rt=(pixel[0]-w*(.5-shot.get('shift_x',0)))/fx
    up=(ht*.5+w*shot.get('shift_y',0)-pixel[1])/fx
    r=rt*cos(t)-up*sin(t);u=rt*sin(t)+up*cos(t)
    z=u*cos(b)+sin(b);f=cos(b)-u*sin(b)
    p=x0+(f*cos(a)+r*sin(a))*(h-z0)/z,y0+(f*sin(a)-r*cos(a))*(h-z0)/z
    assert z<0 and dist(expected(shot,(*p,h)),pixel)<1e-6
    return p

def readings():
    q=camera()
    raw=np.array([inverse(q,uv,Z)for uv in UV])
    # Weaker depth support with increasing distance. Regularize the two rows,
    # their longitudinal pitch and the original planting independently.
    target=[]
    for k in range(2):
        A=[];v=[]
        def add(weights,value,scale):
            A.append([weights.get(i,0.)/scale for i in range(6)])
            v.append(value/scale)
        for i in range(6):
            add({i:1},raw[i,k],(.17+.121*(i//2),.109+.041*(i//2))[k])
            add({i:1},HOME[i][k],(.83,.5)[k])
            if i>=2:add({i:1,i-2:-1},(8.,.09328)[k],(.72,.222)[k])
            if i%2:add({i:1,i-1:-1},(0.,13.04)[k],(.89,.366)[k])
        target.append(np.linalg.lstsq(A,v,rcond=None)[0])
    points=np.array(target).T.round(3)
    def err(pts):
        return [round(dist(expected(q,(*p,Z)),uv),4) for p,uv in zip(pts,UV)]
    return {'照片':q['path'],'方法':'固定 1.0.0 机位。6 条原拟合读数反投至树池土面 +0.106 m，按原种植位置、成对树距、8 m 行距与步道纵向斜率做最小二乘约束。权重为展示性估计。',
        '用途':'仅报告参与调整的拟合点。树池尺度、树种和隐蔽树干待核。','原读数_px':UV,
        '原位置_m':HOME,'直接交点_m':raw.round(4).tolist(),'校正后_m':points.tolist(),
        '原差_px':err(HOME),'本次差_px':err(points),'树池土面_m':Z}

def place(plants):
    out=readings()
    new=dict(zip(HOME,out['校正后_m']))
    assert len(set(tuple(q[:2])for q in plants)&set(HOME))==6
    (ROOT/'reports/修业大道树池复核.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    return [(*new.get((x,y),(x,y)),h,k)for x,y,h,k in plants]
