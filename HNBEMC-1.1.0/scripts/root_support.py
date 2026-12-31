"""Seat planting on the actual soil triangles and re-test the saved mesh.

The row of elevated crowns in front of the teaching halls and the planted
pots have separate woody stems. The clipped red band shares the hedge base.
All levels here are internal design levels in the project's local datum.
"""
from collections import Counter
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from crown_check import GREEN,box,surface

SOIL={'grass','grass2','soil','dirt','lawn','dryLawn','medianLawn','xinTurf','littoral',
      'groveSoil','bankCover','guangTurf'}
STEMS={'#5A4D32','#675342','#67503D'}
BASE='图书馆东广场｜双折线步道与分色绿篱'


def planted():
    return [p for c in GREEN for p in bpy.data.collections[c].objects if p.type=='MESH']


def supports(plants):
    ground=[[]for _ in plants]
    xy=np.asarray([p.matrix_world.translation for p in plants])
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        mats=[m.name.removeprefix('MAT_') if m else '' for m in ob.data.materials]
        valid=SOIL | STEMS | ({'wine'} if BASE in ob.name else set())
        slots=[i for i,key in enumerate(mats) if key in valid]
        if not slots:continue
        lo,hi=box(ob,np.asarray(ob.matrix_world))
        ids=np.flatnonzero(np.all((xy>=lo-(0.,0.,1.))&(xy<=hi+(0.,0.,1.1)),axis=1))
        if not len(ids):continue
        v,t=surface(ob)
        a=np.empty(len(t),dtype='i4')
        ob.data.loop_triangles.foreach_get('material_index',a)
        tri=np.flatnonzero(np.isin(a,slots))
        f=t[tri]
        cut=v[f]
        n=np.cross(cut[:,1]-cut[:,0],cut[:,2]-cut[:,0])
        tri=tri[n[:,2]>.30*np.linalg.norm(n,axis=1)]
        if len(tri)==0:continue
        ix,rev=np.unique(t[tri].ravel(),return_inverse=True)
        bvh=BVHTree.FromPolygons(v[ix].tolist(),rev.reshape(-1,3).tolist(),all_triangles=True)
        for i in ids:
            x,y,z=xy[i]
            pos,normal,k,_=bvh.ray_cast(Vector((x,y,z+1.)),Vector((0,0,-1)),2.2)
            if pos is None:continue
            mat=mats[a[tri[k]]]
            if mat in STEMS and mat!=plants[i].get('枝托'):continue
            if mat=='wine' and not (137.03<x<145.58 and 52.9<y<71.1):continue
            ground[i].append((float(pos.z),mat,ob.name))
    return [sorted(q,reverse=True) for q in ground]


def bearing(o,possible):
    if not possible:return None
    if '枝托' in o:
        return next((a for a in possible if a[1]==o['枝托']),None)
    return possible[0]


def align():
    bpy.context.view_layer.update()
    plants=planted()
    changed=Counter()
    missing=[]
    for p,candidates in zip(plants,supports(plants)):
        row=bearing(p,candidates)
        if not row:
            missing.append(p.name)
            continue
        h,m,owner=row
        if '枝托'in p or m=='wine' or p.name.startswith('SM_东门整形灌木_'):continue
        delta=h-p.location.z
        if abs(delta)<.0001:continue
        p['贴地前Z_m']=p.location.z
        p.location.z=h
        changed[m]+=1
    print('ROOT SUPPORT',sum(changed.values()),changed,'missing',len(missing),missing[:6],flush=True)
    bpy.context.view_layer.update()


def check(plants):
    by_kind=Counter()
    by_material=Counter()
    cases=[]
    bad=[]
    for p,items in zip(plants,supports(plants)):
        z=p.matrix_world.translation.z
        hit=bearing(p,items)
        if hit is None:
            bad.append([p.name,'无承托面'])
            continue
        level,m,owner=hit
        if '枝托' in p:
            kind='枝托'
            ok=0<level-z<.74
        elif m=='wine':
            kind='绿篱'
            ok=0<=level-z<.1
        elif p.name.startswith('SM_东门整形灌木_'):
            kind='东门根颈'
            ok=abs(level-z-.008)<.0001
        else:
            kind='直接落地'
            ok=abs(level-z)<.0001
        if not ok:bad.append([p.name,kind,round(level-z,7)])
        by_kind[kind]+=1
        by_material[m]+=1
        cases.append([p.name,owner,m,kind,round(z,6),round(level,6),round((level-z)*1000,5),
                      round(p.get('贴地前Z_m',z),6)])
    return {'检查株数':len(plants),'承托类型':dict(by_kind),'承托材质':dict(by_material),
            '有竖向调整':sum('贴地前Z_m' in p for p in plants),
            '直接落地最大竖向差_mm':max(abs(q[6])for q in cases if q[3]=='直接落地'),
            '说明':'从各植株原点上方 1 m 竖向投射到存档覆土、草坡和种植面。高冠另核枝托顶高，红叶带核绿篱内嵌，东门沿用 8 mm 入土。直接落地差小于 0.1 mm 为内部数值检查。未计叶片与地面的交叠。',
            '异常':bad,'字段':['对象','承托对象','材质','类型','原点Z_m','支撑顶Z_m','支撑顶减原点_mm','贴地前Z_m'],'逐株':cases}
