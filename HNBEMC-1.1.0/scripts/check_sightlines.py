"""Screen archive sight lines at the unchanged 3-D reference marks.

The point-to-surface and line tests do not identify homologous features.
An axis / centre or a point behind an occluding parapet can be intentional.
Uses the saved mesh triangles, without asking Cycles to evaluate shaders.
"""
from collections import defaultdict,Counter
from pathlib import Path
import bpy
import csv,hashlib,json,sys,math
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'scripts'))
from crown_check import arrays
from project_version import VERSION
from sight_records import stats


def marks(scene,old):
    primary='1.0.0_复投基线.json' if old else '照片特征复投.json'
    data=json.loads((R/primary).read_bytes())['机位']
    def add(k,ref,name,xyz,uv):
        cam=scene.objects.get('REF_'+k) or scene.objects['EX_'+k]
        return {'机位':k,'点号':ref,'地物':name,'机位原点_m':list(cam.matrix_world.translation),
                '工程坐标_m':xyz,'照片_px':uv}
    for key,view in data.items():
        for i,p in enumerate(view['特征'],1):
            yield add(key,'p'+str(i),p['地物'],p['工程坐标_m'],p['照片_px'])
    if not old:
        with (R/'补充方向逐点.csv').open(encoding='utf-8-sig',newline='') as stream:
            for p in csv.DictReader(stream):
                yield add(p['方向'],'s'+p['序号'],p['标志'],json.loads(p['本版XYZ_m']),json.loads(p['读图_px']))


def trace(scene,rows,old,nearest=True):
    # Geometric plant proxies and the layout layer never occlude a check ray.
    source=scene.view_layers['ViewLayer' if old else '完整精修']
    meshes=defaultdict(list)
    for o in sorted(source.objects,key=lambda t:t.name):
        if o.type=='MESH' and not o.hide_render and not o.data.name.startswith('PRX_'):
            meshes[o.data].append(o)
    a=np.array([v['机位原点_m'] for v in rows],dtype=float)
    p=np.array([v['工程坐标_m'] for v in rows],dtype=float)
    delta=p-a
    ray_length=np.linalg.norm(delta,axis=1)
    assert ray_length.min()>.01
    EPS=1.e-6
    starts=np.where(abs(delta)>1.e-12,delta,1.e-12)
    hits=np.full((2,len(rows)),np.inf)
    contact=np.full(len(rows),2.)
    used=Counter()
    count=0
    for m,objects in meshes.items():
        bot=int(m.name.startswith('BOT_'))
        # Mesh-space BVHs can be shared by every differently posed tree.
        tree=None
        for o in objects:
            T=np.asarray(o.matrix_world)
            corners=np.asarray(o.bound_box)@T[:3,:3].T+T[:3,3]
            left=corners.min(0)-.0001
            right=corners.max(0)+.0001
            t0,t1=(left-a)/starts,(right-a)/starts
            lower=np.maximum(0.,np.minimum(t0,t1).max(1))
            upper=np.minimum(1.,np.maximum(t0,t1).min(1))
            in_ray=np.flatnonzero((upper>=lower)&(lower*ray_length<hits[bot]))
            nearby=[] if bot or not nearest else np.flatnonzero(np.all((p>=left-contact[:,None]) &
                                                        (p<=right+contact[:,None]),axis=1))
            if not len(in_ray) and not len(nearby):continue
            count+=1
            if not bot or tree is None:
                vertices,faces=arrays(m)
                if not bot:
                    vertices=vertices@T[:3,:3].T+T[:3,3]
                tree=BVHTree.FromPolygons(vertices.tolist(),faces.tolist(),all_triangles=True)
                del vertices,faces
            def identify(k):
                face=m.loop_triangles[k]
                slot=o.material_slots[face.material_index]
                return o.name,face.polygon_index,slot.material.name if slot.material else ''
            for j in nearby:
                loc,normal,k,d=tree.find_nearest(p[j],contact[j]+EPS)
                if loc is None or d>=contact[j]:continue
                contact[j]=d
                rows[j]['近邻']=identify(k)
            if bot:
                inverse=np.linalg.inv(T)
                start=a[in_ray]@inverse[:3,:3].T+inverse[:3,3]
                move=delta[in_ray]@inverse[:3,:3].T
            else:
                start=a[in_ray]
                move=delta[in_ray]
            for j,x,direction in zip(in_ray,start,move):
                length=float(np.linalg.norm(direction))
                q,normal,k,d=tree.ray_cast(x,direction,length)
                if q is None:continue
                depth=float(d/length*ray_length[j])
                if depth>=hits[bot,j]:continue
                hits[bot,j]=depth
                rows[j]['植物命中' if bot else '场景命中']=identify(k)
            used[bot]+=len(in_ray)
        del tree
    for j,v in enumerate(rows):
        v['机位原点_m']=[round(x,6)for x in v['机位原点_m']]
        v['近邻距离_m']=round(float(contact[j]),5) if '近邻' in v else None
        v['视线长度_m']=round(float(ray_length[j]),5)
        for bot,label in enumerate(['场景','植物']):
            gap=float(ray_length[j]-hits[bot,j])
            v[label+'提前_m']=round(max(0.,gap),5) if label+'命中' in v else None
    return {'可渲染网格对象':sum(map(len,meshes.values())),'候选网格对象':count,
            '场景射线测试':used[0],'植物原型射线测试':used[1]}


def alternatives(scene,rows):
    """Compare explicit alternate features without changing any camera or pick."""
    from site_sections import LIDA_AXIS,LIDA_TOP,LIDA_WIDTH,DAIS_X,DAIS_Y,DAIS_HEIGHT
    from projection_audit import blender_camera
    from buildings import Wall
    bs={str(r['id']):r for r in json.loads((ROOT/'data/buildings.json').read_bytes())}
    meshes={str(o.get('osm_id','')).split('/')[-1]:o for o in scene.objects if 'osm_id' in o and o.type=='MESH'}
    poses=json.loads((ROOT/'data/photo_poses.json').read_bytes())
    by_name={(r['机位'],r['点号']):r for r in rows}
    w=bs['1327434388']
    l=bs['677620780']
    s=Wall(l['points'][2],l['points'][3])
    nw=s.pos((LIDA_AXIS-s.x)/s.c-(LIDA_WIDTH+.205)/2,-12.32,LIDA_TOP+.0595)
    tribune=scene.objects['SM_西看台｜灰砖台基、内凹门洞与高窗']
    import gym_geometry as gym
    wave=scene.objects['SM_致美楼｜白色波浪挑檐与屋面肋']
    west=bs['1318424889']
    targets=[
        ('lake','p22',wave,'致美楼西北角挑檐外上缘',(*gym.quadrilateral()[0],gym.eave(13)+gym.DEPTH)),
        ('lake','p12',meshes['1318424889'],'1 栋西南端屋面板角',(*west['points'][0],west['height']+.05)),
        ('air_west','p6',meshes['1327434388'],'二教东翼四层屋面东南角',(*w['points'][4],w['height']+.034)),
        ('air_west','p7',meshes['1327434388'],'二教东翼四层屋面东北角',(*w['points'][5],w['height']+.034)),
        ('air_north','p9',meshes['677620780'],'立达楼入口上部屋面西北压顶',nw),
        ('stand_bays','p7',tribune,'看台后墙中门接缝下端',(DAIS_X-3.,DAIS_Y,DAIS_HEIGHT))]
    size=scene.render.resolution_x,scene.render.resolution_y
    try:
        for key,ref,obj,label,position in targets:
            row=by_name[key,ref]
            project=blender_camera(scene,key,poses[key]['size'])
            # Snap only this explicit construction corner to its archived
            # counterpart. No image coordinates enter the vertex selection.
            vertices=np.empty(len(obj.data.vertices)*3,'f4')
            obj.data.vertices.foreach_get('co',vertices)
            T=np.asarray(obj.matrix_world)
            xyz=vertices.reshape(-1,3)@T[:3,:3].T+T[:3,3]
            idx=int(np.argmin(np.linalg.norm(xyz-position,axis=1)))
            q=xyz[idx]
            real=project(q)
            err=math.dist(q,position)
            assert err<.06,(key,err,q,position)
            row['部位对读']={'对象':obj.name,'部位':label,'顶点号':idx,
                  '相对原参考点间距_m':round(math.dist(q,row['工程坐标_m']),5),
                  '存档位置_m':[round(float(x),6) for x in q],'构造参考点间距_m':round(err,6),
                  '原位置投影偏差_px':round(math.dist(project(row['工程坐标_m']),row['照片_px']),4),
                  '投影_px':[round(x,4)for x in real],
                  '像面差_px':round(math.dist(real,row['照片_px']),4)}
    finally:
        scene.render.resolution_x,scene.render.resolution_y=size


def run():
    scene=bpy.context.scene
    v=scene['精修版本']
    assert v in (VERSION,'1.0.0')
    old=v=='1.0.0'
    rows=list(marks(scene,old))
    assert len({(r['机位'],r['点号']) for r in rows})==len(rows)==(820 if old else 941)
    geometry=trace(scene,rows,old)
    if not old:alternatives(scene,rows)
    with Path(bpy.data.filepath).open('rb')as source:
        digest=hashlib.file_digest(source,'sha256').hexdigest()
    summary={'版本':v,'存档SHA256':digest,'几何':geometry,
             '原读数':stats(rows[:820]),'补读':stats(rows[820:]),
             '方法':'从存档相机中心向各三维参考点投射线段，记录最先相交的网格以及交点到目标的沿线距离。BOT_ 植物原型与其余可渲染网格分开。近邻在目标 2 m 内的非 BOT_ 网格表面查找，不限定材质或构件。点号 p 代表原读数，s 代表补读。单位为工程米。未吸附三维点或改变影像读数。',
             '限制':'三角片相交不代表目标不可见，叶隙、透明材质、墙角、窗框、檐饰、同一目标的正面、点位定义及历史时相均可影响。未计算光学透明度、厚度和曲线字体。近邻可能属于其他构件。0.2、0.5 与 2 米均为查阅分组，不是测绘精度标准。请结合原片判读。',
             '对象字段':['对象','存档面号','材质'],'明细':rows}
    (R/(v+'_特征视线.json')).write_text(json.dumps(summary,ensure_ascii=False,indent=1,allow_nan=False)+'\n','utf8')
    print('SIGHT LINES',v,geometry,summary['原读数'],summary['补读'],flush=True)


if __name__=='__main__':run()
