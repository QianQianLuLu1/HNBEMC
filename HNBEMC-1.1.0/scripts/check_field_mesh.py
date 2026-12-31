"""Blender-side distance checks for the proposed field locations, without snapping."""
from pathlib import Path
import hashlib
import json
import math
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'scripts'))
from crown_check import surface
from project_version import VERSION
from survey_check import candidates
from field_corners import SHORT


def xyz(record):
    return [record['模型'+k+'_m'] for k in ('X','Y','本地Z')]


def nearest(scene, rows):
    coords=np.asarray([v['工程坐标_m'] for v in rows])
    radius=np.full(len(rows),2.)
    picked=0
    for obj in sorted(scene.view_layers['完整精修'].objects,key=lambda t:t.name):
        if obj.type!='MESH' or obj.hide_render or obj.data.name.startswith(('BOT_','PRX_')):
            continue
        transform=np.asarray(obj.matrix_world)
        box=np.asarray(obj.bound_box)@transform[:3,:3].T+transform[:3,3]
        nearby=np.flatnonzero(np.all((coords>=box.min(axis=0)-radius[:,None]-.0001)&
                                     (coords<=box.max(axis=0)+radius[:,None]+.0001),axis=1))
        if not len(nearby):
            continue
        vertices,faces=surface(obj)
        if not len(faces):
            continue
        tree=BVHTree.FromPolygons(vertices.tolist(),faces.tolist(),all_triangles=True)
        picked+=1
        del vertices,faces
        for i in nearby:
            loc,_,f,d=tree.find_nearest(coords[i],radius[i]+.0001)
            if loc is None or d>=radius[i]:
                continue
            tri=obj.data.loop_triangles[f]
            radius[i]=d
            row=rows[i]
            row['近邻对象']=obj.name
            row['面索引']=tri.polygon_index
            row['材质']=obj.material_slots[tri.material_index].material.name
            # Report distances at double precision against the stored candidate
            # even though Blender uses floats for the spatial search.
            row['最近位置_m']=[round(x,8) for x in loc]
            row['间距_mm']=round(math.dist(row['工程坐标_m'],loc)*1000,6)
        del tree
    if not all('近邻对象' in r for r in rows):
        raise ValueError('两米内无候选网格 '+str([v['点位ID'] for v in rows if '近邻对象'not in v]))
    return picked


def audit():
    scene=bpy.context.scene
    traced=json.loads((R/(VERSION+'_特征视线.json')).read_bytes())
    with Path(bpy.data.filepath).open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert scene['精修版本']==VERSION and traced['存档SHA256']==digest
    trace={(m['机位'],m['点号']):m for m in traced['明细']}
    result=[]
    for rec in candidates():
        name=rec['点位ID']
        ref=rec['对照索引']
        p=xyz(rec)
        row={k:rec[k] for k in ('点位ID','位置','部位','可比维度','对照索引','模型依据')}
        row['工程坐标_m']=p
        row['建议点']=int(name[1:]) in SHORT
        if ref.startswith('#revision/'):
            _,view,pick,_=ref.split('/')
            mark=trace[view,pick]
            source=mark['工程坐标_m']
            row['照片标记_m']=source
            row['照片标记至近邻_mm']=round(mark['近邻距离_m']*1000,4)
            row['候选减照片标记_m']=[round(a-b,6) for a,b in zip(p,source,strict=True)]
            row['不同取点']=math.dist(p,source)>.000002
            assert row['不同取点']==('另取' in rec['模型依据']),name
        result.append(row)
    count=nearest(scene,result)
    changed=[r for r in result if r.get('不同取点')]
    near=[r for r in result if r['间距_mm']<=1.]
    assert len(result)==150 and len(changed)==17 and len(near)==150
    west=next(v for v in changed if v['点位ID']=='D005')
    assert west['候选减照片标记_m']==[0.,0.,-.001] and '西门' in west['近邻对象']
    report={'版本':VERSION,'存档SHA256':digest,'候选点数':len(result),'筛选后网格对象':count,
            '照片关联数':sum('照片标记_m' in v for v in result),'另取位置数':len(changed),
            '近邻1mm内':len(near),'近邻超过1mm':[r['点位ID'] for r in result if r['间距_mm']>1.],
            '最大间距_mm':max(v['间距_mm'] for v in result),
            '说明':'按工程 XYZ 查找重开存档中完整精修层的最近可渲染网格三角片，排除 BOT_ 植物原型及布局代理。面索引从 0 开始。候选点未吸附。照片标记继续使用原始复投坐标，位置差是取点定义不同造成的，不能当作精度提升。',
            '限制':'就近三角片可能属于相邻构件。这里只检查空间关联，不证明同名、可见或可测。仅平面点的 Z 仅辅助识别，轴心与延长线交点可能在实体内部。1 mm 是报告分组阈值，非现场限差。',
            '逐点':result}
    (R/'复测候选点与网格.json').write_text(json.dumps(report,ensure_ascii=False,indent=1,allow_nan=False)+'\n','utf8')
    print('FIELD MESH',len(result),len(changed),len(near),report['最大间距_mm'],report['近邻超过1mm'],flush=True)


if __name__=='__main__':
    audit()
