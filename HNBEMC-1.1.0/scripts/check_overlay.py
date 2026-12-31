"""Read-only Blender test. Run in background after loading a campus .blend."""
import bpy
import json
from math import dist
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
import photo_overlay as panel


def snapshot():
    sc = bpy.context.scene
    return (sc.camera.name, tuple(sc.cursor.location), tuple(getattr(sc.render,k) for k in panel.fields),
            sorted((i.name,i.users) for i in bpy.data.images),
            [(o.name, tuple(tuple(t) for t in o.matrix_world),o.data.show_background_images,
              len(o.data.background_images)) for o in sc.objects if o.type=='CAMERA'],
            [(a.spaces.active.lock_camera,a.spaces.active.use_local_camera,
              a.spaces.active.region_3d.view_perspective,a.spaces.active.overlay.show_overlays,
              a.spaces.active.overlay.show_extras,a.spaces.active.overlay.show_cursor)
             for a in bpy.context.screen.areas if a.type=='VIEW_3D'])


scene = bpy.context.scene
old = snapshot()
def framing():
    return [(tuple(v.view_location),tuple(v.view_rotation),v.view_distance)
            for a in bpy.context.screen.areas if a.type=='VIEW_3D' for v in [a.spaces.active.region_3d]]


def same_views(original):
    for (x,q,d),(a,r,b) in zip(framing(),original,strict=True):
        assert dist(x,a)<.0001 and min(dist(q,r),dist(q,[-v for v in r]))<.00001 and abs(b-d)<1e-5


panel.register()
try:
    wm = bpy.context.window_manager
    count=0
    checked=set()
    additional=0
    cursor_max=0.
    for n,key in enumerate(panel.keys):
        wm.donghu_camera = key
        assert bpy.ops.donghu.photo()=={'FINISHED'}
        cam = scene.camera
        assert cam.name==('REF_' if key in panel.primary_keys else 'EX_')+key
        image = cam.data.background_images[-1]
        assert image.display_depth=='FRONT' and image.frame_method=='FIT'
        assert cam.data.show_background_images and image.show_background_image
        assert Path(bpy.path.abspath(image.image.filepath)).resolve()==(ROOT/panel.poses[key]['path']).resolve()
        assert list(image.image.size)==[scene.render.resolution_x,scene.render.resolution_y]==panel.poses[key]['size']
        assert scene.render.resolution_percentage==100 and scene.render.pixel_aspect_x==scene.render.pixel_aspect_y==1
        assert not scene.render.use_border
        if n==0:
            image.alpha=.31
        else:
            assert abs(image.alpha-.31)<1e-6
        assert len(bpy.data.images)==len(old[3])+1, (key,old[3],[(im.name,im.users)for im in bpy.data.images])
        assert tuple(scene.cursor.location)==old[1]
        # The camera and selected image never change when locating a landmark.
        rows = panel.points[key]
        if not rows:
            assert key not in panel.primary_keys and panel.point_items(wm,bpy.context)==panel.empty_menu
            continue
        assert wm.donghu_point=='1'
        assert len(panel.point_items(wm,bpy.context))==len(rows)>0
        for j,p in enumerate(rows,1):
            wm.donghu_point=str(j)
            assert bpy.ops.donghu.mark()=={'FINISHED'}
            assert scene.camera==cam and wm.donghu_camera==key and wm.donghu_point==str(j)
            assert all(space.overlay.show_cursor for space,*_ in panel.state['views'])
            error=dist(scene.cursor.location,p['工程坐标_m'])
            assert error<.0001,(key,j,error)
            checked.add((key,p['点号']))
            additional+=p['点号'].startswith('s')
            cursor_max=max(error,cursor_max)
            count+=1
        assert bpy.ops.donghu.mark(step=1)=={'FINISHED'} and wm.donghu_point=='1'
        assert bpy.ops.donghu.mark(step=-1)=={'FINISHED'} and wm.donghu_point==str(len(rows))
    assert count==len(checked)==918 and additional==121
    assert count-additional==sum(panel.records[k]['点数'] for k in panel.primary_keys)==797
    assert len(panel.keys)==len(panel.poses)-1==76 and set(panel.poses)-set(panel.keys)=={'lake'}
    assert bpy.ops.donghu.photo(step=1)=={'FINISHED'} and scene.camera.name=='REF_'+panel.keys[0]
    assert bpy.ops.donghu.photo(step=-1)=={'FINISHED'} and scene.camera.name=='EX_'+panel.keys[-1]
    assert bpy.ops.donghu.restore()=={'FINISHED'}
    assert snapshot()==old, '结束叠放后未完整恢复场景'
    assert len(panel.targets)==150 and sum(p['建议点'] for p in panel.targets.values())==48
    prior=framing()
    field_max=0.
    pairs=0
    for key,row in panel.targets.items():
        wm.donghu_field=key
        assert bpy.ops.donghu.locate()=={'FINISHED'}
        assert scene.camera.name==old[0] and panel.focus['target']==key
        assert not panel.state
        pos=row['工程坐标_m']
        error=dist(scene.cursor.location,pos)
        assert error<.0001 and all(dist(a,pos)<.0001 for a,_,_ in framing()),key
        field_max=max(field_max,error)
        if pair:=panel.field_photo(row):
            cam,j=pair
            mark=panel.points[cam][int(j)-1]
            assert dist(row['照片标记_m'],mark['工程坐标_m'])<.000002
            pairs+=1
    assert bpy.ops.donghu.locate(step=1)=={'FINISHED'} and wm.donghu_field=='D001'
    assert bpy.ops.donghu.locate(step=-1)=={'FINISHED'} and wm.donghu_field=='D150'
    assert bpy.ops.donghu.restore()=={'FINISHED'} and snapshot()==old
    same_views(prior)
    assert pairs==59
    for key in ('D003','D021','D045','D053','D054','D059'):
        wm.donghu_field=key
        row=panel.targets[key]
        assert bpy.ops.donghu.locate()=={'FINISHED'}
        assert bpy.ops.donghu.locate(photo=True)=={'FINISHED'} and not panel.focus
        assert (wm.donghu_camera,wm.donghu_point)==panel.field_photo(row)
        assert dist(scene.cursor.location,row['照片标记_m'])<.0001
        assert bpy.ops.donghu.locate()=={'FINISHED'} and not panel.state
        assert dist(scene.cursor.location,row['工程坐标_m'])<.0001
        assert bpy.ops.donghu.restore()=={'FINISHED'} and snapshot()==old
        same_views(prior)
    # Running the panel twice should release the previous temporary image.
    wm.donghu_camera='gate_east'
    assert bpy.ops.donghu.photo()=={'FINISHED'}
    assert bpy.ops.donghu.mark()=={'FINISHED'}
    panel.register()
    assert snapshot()==old
    assert bpy.ops.donghu.locate()=={'FINISHED'}
    panel.register()
    assert snapshot()==old
    same_views(prior)
    print(f'叠图检查通过，{len(panel.keys)} 个透视方向，{count} 个特征点定位，跨机位透明度，前后切换，恢复场景，重新注册。')
finally:
    panel.unregister()
assert snapshot()==old
result = {'工程':Path(bpy.data.filepath).name, 'Blender':bpy.app.version_string, '透视方向数':len(panel.keys),
          '原透视方向':len(panel.primary_keys),'原点号数':count-additional,'补读数':additional,
          '逐点编号':{k:[p['点号'] for p in v] for k,v in panel.points.items()},
          '游标定位点数':count,'游标坐标最大舍入差_m':round(cursor_max,8),
          '复测候选点定位':len(panel.targets),'复测与原片关联':pairs,
          '候选点游标最大舍入差_m':round(field_max,8),
          '复测检查':['全部候选点游标与视口中心','点号首尾切换','原片标记关联',
                   '六处模型与照片往返切换','还原相机、游标与视口','面板重载与注销'],
          '检查':['叠图后游标逐点定位','点号首尾切换','切换机位及结束后还原游标','相机名','图片路径和尺寸','前景图层','不透明度保持','首尾机位切换','结束后恢复视口、画幅与相机','重复加载','清除临时图片'],
          '柱面例外':'REF_lake 在离线图册内按柱面渲染对齐，不放入常规透视视口。','通过':True}
(ROOT/'reports/实拍叠图检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
