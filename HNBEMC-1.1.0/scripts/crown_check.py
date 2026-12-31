"""In Blender, test the saved trees against main buildings, stands and selected structures."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import json
import hashlib
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from project_version import VERSION

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
GREEN=('COL_植被_乔木','COL_植被_灌木')
ARCH={'重点建筑','教学与实训','老教学区','食堂及配套','附属建筑','学生公寓',
      '宿舍路｜社区服务点（位置估算）','图书馆｜西门细部','西门｜旧门楼细部'}
BED=('植物','庭树','种植','沥青','树池','近地','绿篱','铺石','花池','花台','步道','草坪','地面','混凝土接缝',
     '井盖','树干','名牌','标线','地砖','庭院','竹丛','广场','绿岛','花境','汀步','红线','铺装','花带')
MORE=('｜西侧出地面楼梯间','｜充电设备与防撞柱','｜非机动车区与钢制车架','｜自行车区与钢制车架',
      '｜倒锥形水塔','｜双重攒尖顶','六角亭｜青石基座','｜白色滨湖长廊','｜白色人行桥','｜双橱窗和弧形雨棚',
      '｜浅色箱体、雨帽和基座','｜石砌台座、台地与地灯','｜铺装、台基和石材边框','｜琉璃筒瓦',
      '｜红色书页景观','｜银色飘带雕塑与题名台座','｜门房雨水管','｜电动伸缩门','｜南人行闸机','｜北人行闸机',
      '｜北门房蓝底标牌','｜门旁护栏','｜黑色斜面和分缝','｜百年辉煌赋斜碑','｜西阶踏面','｜校名石、灯槽',
      '｜斜面导览架','｜斜面导览台','｜弧形花池拼缝','｜弧形石铺与一体路缘','｜截水沟与六处座凳平台','｜六座连体双人石凳','｜两侧入口和林下汀步','田径场_围栏与照明','｜分缝石材旗座')
def obstacles(scene):
    caps=json.loads((R/'几何记录/caps_final.json').read_bytes())
    main={v['对象'] for v in caps.values()}
    result={}
    for o in scene.objects:
        if o.type!='MESH':continue
        tags={c.name for c in o.users_collection}
        k=o.name
        if k in main:group='主体'
        elif tags&ARCH and not any(token in k for token in BED):group='附属建筑与校门'
        elif '运动场' in tags and (k.startswith(('SM_西看台','SM_篮球场','SM_排球场','SM_南区网球场','SM_足球场','SM_田径场｜南半场'))):group='运动场'
        elif '配景车辆' in k or ('道路细节' in tags and any(t in k for t in ('停车','轿车','停放车辆'))):group='停车区与车辆'
        elif '地形与路网' in tags and k!='SM_校园地块':group='铺装与路缘'
        elif k in ('SM_球场｜西侧十三处雪松植床与石砌收边','SM_球场｜北缘十九处树池开口与土面'):group='球场植床'
        elif any(t in k for t in MORE):group='选查构筑物'
        else:continue
        result[o]=group
    assert len(main)==67 and main<={o.name for o in result},'缺少建筑对象'
    return result

def arrays(mesh):
    v=np.empty(len(mesh.vertices)*3,'f4')
    mesh.vertices.foreach_get('co',v)
    mesh.calc_loop_triangles()
    tri=np.empty(len(mesh.loop_triangles)*3,'i4')
    mesh.loop_triangles.foreach_get('vertices',tri)
    return v.reshape(-1,3),tri.reshape(-1,3)

def surface(o):
    a,tri=arrays(o.data)
    mat=np.asarray(o.matrix_world)
    xyz=a@mat[:3,:3].T+mat[:3,3]
    return xyz,tri

def box(o,T):
    b=np.asarray(o.bound_box)@T[:3,:3].T+T[:3,3]
    return np.stack((b.min(0),b.max(0)))

@lru_cache(maxsize=22)
def prototype(mesh):
    v,f=arrays(mesh)
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)

def clashes(objects,plants,transforms):
    low,high=np.array([box(p,T) for p,T in zip(plants,transforms)]).transpose(1,0,2)
    count=0
    pairs=[]
    for obj in objects:
        base,top=box(obj,np.asarray(obj.matrix_world))
        ids=np.flatnonzero(np.all((high>=base)&(low<=top),axis=1))
        if not len(ids):continue
        v,f=surface(obj)
        lo,hi=v[f].min(1),v[f].max(1)
        axis=int((top-base).argmax())
        for i in ids:
            p=plants[i]
            use=np.flatnonzero((hi[:,axis]>=low[i,axis])&(lo[:,axis]<=high[i,axis]))
            if not len(use):continue
            use=use[np.all((hi[use]>=low[i])&(lo[use]<=high[i]),axis=1)]
            if not len(use):continue
            count+=1
            # Move the cropped obstacle into the local frame of each shared prototype.
            # Exact triangle indices are preserved through the vertex subset.
            a,idx=np.unique(f[use].ravel(),return_inverse=True)
            T=np.linalg.inv(transforms[i])
            sub=v[a]@T[:3,:3].T+T[:3,3]
            check=BVHTree.FromPolygons(sub.tolist(),idx.reshape(-1,3).tolist(),all_triangles=True)
            hits=check.overlap(prototype(p.data))
            if not hits:continue
            first,second=zip(*hits)
            targets=np.unique(use[list(first)])
            leaves=sorted(set(second))
            def materials(m,indices):
                return dict(sorted(Counter(m.materials[m.loop_triangles[k].material_index].name for k in indices).items()))
            pairs.append({'植物':p.name,'障碍':obj.name,'类别':objects[obj],'相交三角对':len(hits),
                          '植物三角数':len(leaves),'植物材质':materials(p.data,leaves),'障碍材质':materials(obj.data,targets)})
        del v,f,lo,hi
    prototype.cache_clear()
    return {'逐对检查':count,'涉及植株':len({r['植物'] for r in pairs}),'对象对数':len(pairs),
            '相交三角对':sum(r['相交三角对']for r in pairs),'逐项':pairs}

def members():
    obs=obstacles(bpy.context.scene)
    plants=sorted((o for s in GREEN for o in bpy.data.collections[s].objects if o.type=='MESH'),
                  key=lambda o:o.name)
    T=[np.array(t.matrix_world,dtype='f8') for t in plants]
    return obs,plants,T
