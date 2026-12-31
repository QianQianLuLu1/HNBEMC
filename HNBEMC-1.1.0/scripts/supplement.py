"""Remaining 17 horizontal faces, each rigidly attached to an existing camera.
The old scene is read only. EX_* cameras there exist for this process only.
"""
from pathlib import Path
from math import pi,dist
import sys,json
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
SITES={43:('shixin',14,'时新楼候选','低翼门廊','西侧草坪',None,None),
       47:('stone_front',30,'校训石','一教东端',None,'球场路口','修业大道'),
       48:('lida_gate',11,'立达楼','中央绿岛','西侧路口',None,'东侧路口'),
       49:('academic1_yard',None,'一教前坪','东侧展板','林荫路口','西侧展板',None),
       51:('service_hall',31,'服务大厅','西侧宣传栏',None,'东侧配电箱','草地汀步'),
       54:('boda_yard',None,'博达楼','西门背面',None,'树池及草地','致广楼')}
def records():
    old=json.loads((BASE/'data/v100_poses.json').read_text('utf8'))
    new=json.loads((BASE/'data/photo_poses.json').read_text('utf8'))
    existing={Path(p['path']).stem for p in new.values()}
    for site,(origin,sun,area,*labels) in SITES.items():
        p=old[origin]
        assert all(p.get(key)==new[origin].get(key) for key in ('pos','target','lens','shift_x','shift_y','roll_degrees'))
        assert p['lens']==18 and p['size']==[800,800]
        phase='frbl'.index(Path(p['path']).stem[-1])
        for j,face in enumerate('frbl'):
            key=f'{site}_{face}'
            if key in existing:continue
            assert labels[j] is not None and (BASE/'references/panoramas'/(key+'.jpg')).is_file()
            yield dict(key=key,title=area+' · '+labels[j],station=origin,light=sun,
                       turn=(j-phase+2)%4-2,path='references/panoramas/'+key+'.jpg')
def rotation(src,turn):
    from mathutils import Quaternion
    return src.rotation_euler.to_quaternion()@Quaternion((0,1,0),-pi*turn/2)
def register():
    import bpy
    from kit import collection
    col=collection('补充复核｜同站侧向')
    for row in records():
        src=bpy.data.objects['REF_'+row['station']]
        dt=src.data.copy();dt.name='补核_'+row['title']
        obj=bpy.data.objects.new('EX_'+row['key'],dt);col.objects.link(obj)
        obj.location=src.location;obj.rotation_euler=rotation(src,row['turn']).to_euler()
        obj['参考图']=row['path'];obj['参考图像素']=[800,800]
        obj['相邻原机位']=src.name;obj['水平旋转_度']=row['turn']*90
        obj['说明']='从原参照机位绕局部竖轴旋转到同站其余方向，未二次拟合。'
def audit(scene):
    import bpy
    bpy.context.view_layer.update()
    rows=[]
    for row in records():
        obj=scene.objects['EX_'+row['key']]
        src=scene.objects['REF_'+row['station']]
        expected=rotation(src,row['turn']).to_matrix()
        actual=obj.matrix_world.to_3x3()
        delta=max(dist(expected.col[j],actual.col[j])for j in range(3))
        assert delta<1e-5 and dist(obj.location,src.location)<1e-5
        assert abs(obj.data.lens-18.)<1e-5 and obj.data.type=='PERSP' and obj['参考图']==row['path']
        assert obj.data.sensor_fit=='AUTO' and obj.data.sensor_width==36 and obj.data.shift_x==obj.data.shift_y==0
        rows.append(dict(**row,rotation_difference=round(delta,9),matrix=[list(line)for line in obj.matrix_world]))
    assert len(rows)==17==sum(o.type=='CAMERA' and o.name.startswith('EX_')for o in scene.objects)
    return rows

def run():
    import bpy,render
    args=sys.argv[sys.argv.index('--')+1:]
    scene=bpy.context.scene
    old='baseline'in args
    if old:assert Path(bpy.data.filepath).name=='HNBEMC-1.0.0.blend'
    else:assert scene['精修版本']=='1.1.0'
    if '完整精修' in scene.view_layers:bpy.context.window.view_layer=scene.view_layers['完整精修']
    if 'EX_43_f' not in scene.objects:
        assert old or 'pilot'in args
        register()
    rows=audit(scene)
    dest=BASE/('assets/v100' if old else 'reports/补充视角' if 'pilot' not in args else 'reports/附加试拍')
    if 'dir=' in ' '.join(args):dest=BASE/'reports'/next(a[4:]for a in args if a.startswith('dir='))
    dest.mkdir(exist_ok=True,parents=True)
    if 'pilot' not in args:
        (dest/'机位.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
    if 'check'in args:return
    render.optics()
    sel=[v.split('=')[1]for v in args if v.startswith('view=')]
    scene.render.resolution_x=scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    scene.render.use_persistent_data=True
    if 'pilot' in args:scene.cycles.samples=12;scene.cycles.adaptive_min_samples=4
    for row in rows:
        if sel and row['key']not in sel:continue
        scene.camera=scene.objects['EX_'+row['key']]
        if row['light'] is None:render.light_in_shade(row['station'])
        else:render.set_sun(row['light'])
        scene.render.filepath=str(dest/('EX_'+row['key']+'.png'))
        print('EXTRA',row['key'],row['title'],flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()
