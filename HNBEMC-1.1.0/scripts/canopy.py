"""Leaf dimensions, canopy poses and the reference direction of the autumn sun."""
from datetime import datetime
from calendar import isleap
from math import sin,cos,atan2,asin,pi,degrees,radians
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
TALL='BOT_修业大道高干香樟_'
OLD='BOT_古樟_'
# Z rotation (degrees), horizontal scale, height (None preserves Z).
# Refine the shadows cast over the two driving lanes. Do not translate
# roots or move the whitewash boundary to fit a single image.
POSES={
    '修业大道高干香樟_-263.1_56.8':(24,.91,None),
    '修业大道高干香樟_-267.9_55.9':(8,1.,None),
    '修业大道高干香樟_-256.0_56.9':(24,.91,None),
    '古樟_-257.1_47.2':(-150,.76,None),
    '古樟_-264.0_50.4':(15,1.,None),
    '古樟_-256.0_50.4':(-165,.76,None),
    '古樟_-263.9_44.2':(165,.88,None)}
# Visible in the upper left of the newer February facade, cross-checked
# against the skyline in 55_f. Leave the crown under the wires alone.
COURT={'香樟_-298.6_38.0':(0,1.126,16.51),
       '修剪桂花_-303.6_49.9':(0,1.055,11.98),
       '香樟_-302.3_34.3':(0,1.,12.47)}

def sunlight(stamp,lon=113.0883617,lat=28.1888718,zone=8):
    """NOAA fractional-year approximation. Unit incident ray in the ENU frame."""
    d=datetime.strptime(stamp,'%Y:%m:%d %H:%M:%S')
    h=d.hour+d.minute/60+d.second/3600
    g=2*pi/(365+isleap(d.year))*(d.timetuple().tm_yday-1+(h-12)/24)
    eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
    dec=(.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)
         -.002697*cos(3*g)+.00148*sin(3*g))
    ha=radians(h*15-180+eq/4+lon-zone*15)
    p=radians(lat)
    x=cos(dec)*sin(ha)
    y=sin(p)*cos(dec)*cos(ha)-cos(p)*sin(dec)
    z=-sin(p)*sin(dec)-cos(p)*cos(dec)*cos(ha)
    return x,y,z

def avenue_sun():
    t=json.loads((ROOT/'data/photo_poses.json').read_bytes())['avenue']['captured']
    x,y,z=sunlight(t)
    if z>=0:raise ValueError('修业大道照片时间应为白天')
    return {'原图时间':t,'时区假定':'UTC+08:00','太阳方位角_deg':round(degrees(atan2(-x,-y))%360,5),
        '高度角_deg':round(degrees(asin(-z)),5),'入射方向':[x,y,z],
        '依据':'https://gml.noaa.gov/grad/solcalc/solareqns.PDF',
        '说明':'按照片拍摄时刻、校园原点和 NOAA 近似式计算，仅用于 REF_avenue 实拍对照。方位从正北顺时针。未校验相机时钟，地理位置沿用工程原点，未采用图片无效定位。能量、散射和曝光为估计。'}

def indices(me):
    import numpy as np
    from mesh_health import array
    starts=array(me.polygons,'loop_start')
    sel=starts[array(me.polygons,'material_index')==1]
    loops=array(me.loops,'vertex_index')[sel[:,None]+np.arange(4)]
    ids=loops[::2,0]
    assert np.array_equal(loops[::2],ids[:,None]+[0,1,2,3])
    assert np.array_equal(loops[1::2],ids[:,None]+[0,3,4,5])
    return ids[:,None]+np.arange(6)

def leaf_vectors(v,tall):
    """Preserve every leaf root, original azimuth and blade length ranking.
    The two quads meet at a ridge. Across it the fold's drop must be
    proportional to the half-width so that both faces remain planar.
    """
    import numpy as np
    def norm(u):return np.linalg.norm(u,axis=1,keepdims=True)
    root=v[:,0]
    u=v[:,3]-root
    dx=norm(u[:,:2])
    along=u/norm(u)
    w=(v[:,5]-v[:,1])/.88*.5
    half=w-along*np.sum(w*along,axis=1,keepdims=True)
    half/=norm(half)
    normal=np.cross(along,half)
    normal*=np.where(normal[:,2:3]<0,-1.,1.)
    t=np.clip((dx-.0066)/.0062 if tall else (dx-.0079)/.0075,0,1)
    length=.00578+t*.00388
    width=(.252+.019*np.clip(8*(norm(w)/dx-.30),0,1))*length
    p=along*length
    a,b=root+.28*p,root+.66*p
    r=(half-.366*normal)*width
    l=(-half-.366*normal)*width
    return np.stack((root,a+.88*l,b+.76*l,root+p,b+.76*r,a+.88*r),axis=1)

def apply():
    import bpy
    import numpy as np
    from mesh_health import array
    meshes=[m for m in bpy.data.meshes if m.name.startswith((TALL,OLD))]
    assert len(meshes)==7
    for me in meshes:
        ids=indices(me)
        v=array(me.vertices,'co',np.float32,3)
        v[ids]=leaf_vectors(v[ids].astype(float),me.name.startswith(TALL))
        me.vertices.foreach_set('co',v.ravel())
        me['叶片说明']='叶轴按叶根和叶尖定位，叶背折起。种类尺度参见北卡州立大学植物资料，校园树种、修剪和单叶形状为推估。'
        me.update()
    for name,(rot,fac,h)in {**POSES,**COURT}.items():
        ob=bpy.data.objects['SM_'+name]
        ob['枝冠修整前尺度及方位']=list(ob.scale)+[ob.rotation_euler.z]
        ob.rotation_euler.z+=radians(rot)
        ob.scale.x*=fac
        ob.scale.y*=fac
        if h is not None:ob.scale.z=h
        ob['枝冠说明']=('按修业大道原片车道明暗区估计。树根和高度保留。' if name in POSES else
                    '按致广楼二月照片左侧及全景 55_f 的树冠轮廓估计。树根保留。')
    bpy.context.view_layer.update()
