"""Check fitted landmarks against a saved Blender camera at the photo size.

Inputs are the features used for photo alignment. No additional points are
picked from the render. A photo residual and a storage mismatch have different
meanings, so the two numbers are always reported separately.
"""
import json
from collections import defaultdict
from math import atan2,cos,dist,hypot,radians,sin
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'

def read(p):return p.read_text(encoding='utf8')
def report(name):return json.loads(read(R/(name+'.json')))

def read_points(poses):
    by_photo=defaultdict(list)
    keys={Path(q['path']).stem:k for k,q in poses.items()}
    def take(key,rows):
        for i,p in enumerate(rows):
            name=next((p[k]for k in ('特征','目标','地物','位置')if k in p),'板缝交点 '+str(i+1))
            xyz=next(p[k]for k in ('工程XYZ_m','位置_m','控制点_m')if k in p)
            xy=next(p[k]for k in ('读图_px','读图点_px','目读_px')if k in p)
            out=next(p[k]for k in ('投影_px','投影点_px')if k in p)
            by_photo[key].append((name,xyz,xy,out,p.get('类别','同图参照')))
    gate=report('东门广场照片拟合')
    for group in ('近景校名石与花池','中景门柱与门房','远景图书馆与水塔'):
        take('gate_east',gate[group]['对照点'])
    take('gate_east',report('东门校名题字复核')['同图特征'])
    lib=report('图书馆两侧照片及全景复核')
    for k in ('library_east','library_west'):take(k,lib[k]['同图拟合记录'])
    for row in lib['全景45']['同图拟合记录']:
        side,label=row['特征'].split(' ',1)
        take(keys['45_'+side],[dict(row,特征=label)])
    for key,name in [('gym','致美楼照片拟合'),('zhixin','知新楼照片拟合'),('bust','知新楼草坪与铜像复核')]:
        take(key,report(name)['同图拟合记录'])
    take('track',report('田径场航拍复核')['对照点'])
    take('gym',report('致美楼照片拟合')['北广场铺装']['对照点'])
    take('gym',report('致美楼照片拟合')['门廊柱距']['对照点'])
    take('service_hall',report('服务大厅与汀步复核')['对照点'])
    take('lake',report('东湖柱面航拍复核')['中心柱面投影']['对照点'])
    take('motto',report('北弯道题词碑复核')['正面读数'])
    for key,info in report('立达楼与校训石方位复核')['机位复核'].items():
        take(key,info['拟合点'])
    take('lida',report('立达楼书页与题刻复核')['同图特征'])
    ring=report('田径场三处全景复核')
    for station in ('50','52','53'):
        for p in ring[station]['特征点']:
            take(keys[station+'_'+p['面']],[p])
    courts=report('球场与水塔方位复核')
    for p in courts['球场拟合']['对照点']:take(keys['46_'+p['面']],[p])
    cube=report('五向航拍与南弯道复核')
    for p in cube['对照点']:take(keys['1_'+p['面']],[p])
    take('track',cube['田赛区']['近照取点'])
    for key,group in report('新增视角与外景校核')['机位'].items():
        for p in group['记录']:
            by_photo[key].append((p['地物'],p['工程XYZ_m'],p['读图_px'],p['投影_px'],p['类别']))
    return by_photo

def cylindrical(x,y,forward,size,bounds):
    u0,u1,v0,v1=bounds
    return (size[0]*(atan2(x,forward)-u0)/(u1-u0),
            size[1]*(v1-y/hypot(x,forward))/(v1-v0))

def expected(shot,xyz):
    # Offline preflight in double precision, separate from the saved camera.
    p=shot['pos']
    x,y,z=[q-t for q,t in zip(xyz,p)]
    dx,dy,dz=[q-t for q,t in zip(shot['target'],p)]
    width,height=shot['size']
    a=atan2(dy,dx);b=atan2(dz,hypot(dx,dy));t=radians(shot.get('roll_degrees',0))
    f=x*cos(a)+y*sin(a)
    r=x*sin(a)-y*cos(a)
    u=z*cos(b)-f*sin(b)
    fw=f*cos(b)+z*sin(b)
    right,up=r*cos(t)+u*sin(t),u*cos(t)-r*sin(t)
    if 'panorama'in shot:return cylindrical(right,up,fw,shot['size'],shot['panorama'])
    factor=width*shot['lens']/36/fw
    return (width*(.5-shot.get('shift_x',0))+factor*right,
            height*.5+width*shot.get('shift_y',0)-factor*up)

def blender_camera(scene,key,size):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    scene.render.resolution_x,scene.render.resolution_y=size
    obj=scene.objects['REF_'+key]
    if obj.data.type=='PANO':
        c=obj.data
        assert c.panorama_type=='CENTRAL_CYLINDRICAL' and c.central_cylindrical_radius==1.
        ext=[getattr(c,'central_cylindrical_range_'+k)for k in ('u_min','u_max','v_min','v_max')]
        m=obj.matrix_world.inverted()
        def project(p):
            x,y,z=m@Vector(p)
            return cylindrical(x,y,-z,size,ext)
    else:
        def project(p):
            x,y,z=world_to_camera_view(scene,obj,Vector(p))
            assert z>0,(key,p,z)
            return (size[0]*x,size[1]*(1-y))
    return project

def audit(scene=None):
    poses=json.loads(read(ROOT/'data/photo_poses.json'))
    groups=read_points(poses)
    data={}
    if scene:previous=scene.render.resolution_x,scene.render.resolution_y
    try:
        for key,rows in groups.items():
            points=[];residual=[];diff=[]
            ref=poses[key]
            if scene:project=blender_camera(scene,key,ref['size'])
            for name,xyz,xy,fit,kind in rows:
                actual=project(xyz)if scene else expected(ref,xyz)
                err=dist(xy,actual)
                residual.append(err)
                diff.append(dist(fit,actual))
                points.append({'地物':name,'类别':kind,'工程坐标_m':xyz,'照片_px':xy,'复投_px':[round(v,3) for v in actual],
                               '图像偏差_px':round(err,3),'复投与拟合记录差_px':round(diff[-1],4)})
            data[key]={'幅面':ref['size'],'点数':len(rows),'图像平均偏差_px':round(sum(residual)/len(rows),3),
                       '图像最大偏差_px':round(max(residual),3),'复投与拟合记录最大差_px':round(max(diff),4),
                       '特征':points}
    finally:
        if scene:scene.render.resolution_x,scene.render.resolution_y=previous
    summary={'机位数':len(data),'特征点数':sum(v['点数']for v in data.values()),
             '复投与拟合记录最大差_px':max(v['复投与拟合记录最大差_px']for v in data.values())}
    if scene:
        summary.update(场景=scene.name,
              方法='透视图用 Blender 重开相机的世界变换和投影平面复算。东湖按存档相机的中心柱面范围与世界变换解析投影。像素原点均在左上，向右与向下为正。',
              限制='V2 留存读数和 V3 补充读数均在重开后复投。图像偏差反映同图配合程度，复投与记录的差值只检验相机传递和舍入。另见实景精度对比.json 的同片留出点检验。未测量实地坐标。',
              范围='只含与场景机位对应并有完整 XYZ 和双向像素记录的特征。含校方旧全景 1 的联合解及近照另取的三处起跳板。只有横向读数的特征未计入。')
        (R/'照片特征复投.json').write_text(json.dumps({**summary,'机位':data},ensure_ascii=False,indent=2),encoding='utf8')
    return summary,data
if __name__=='__main__':
    stats,by_camera=audit()
    print(stats)
    for k,q in by_camera.items():
        print(k,q['点数'],q['图像平均偏差_px'],q['复投与拟合记录最大差_px'])
