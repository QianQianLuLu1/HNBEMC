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
panel.register()
try:
    wm = bpy.context.window_manager
    count=0
    cursor_max=0.
    for n,key in enumerate(panel.keys):
        wm.donghu_camera = key
        assert bpy.ops.donghu.photo()=={'FINISHED'}
        cam = scene.camera
        assert cam.name=='REF_'+key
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
        assert tuple(scene.cursor.location)==old[1] and wm.donghu_point=='1'
        # The camera and selected image never change when locating a landmark.
        rows = panel.points[key]
        assert len(panel.point_items(wm,bpy.context))==len(rows)>0
        for j,p in enumerate(rows,1):
            wm.donghu_point=str(j)
            assert bpy.ops.donghu.mark()=={'FINISHED'}
            assert scene.camera==cam and wm.donghu_camera==key and wm.donghu_point==str(j)
            assert all(space.overlay.show_cursor for space,*_ in panel.state['views'])
            error=dist(scene.cursor.location,p['工程坐标_m'])
            assert error<.0001,(key,j,error)
            cursor_max=max(error,cursor_max)
            count+=1
        assert bpy.ops.donghu.mark(step=1)=={'FINISHED'} and wm.donghu_point=='1'
        assert bpy.ops.donghu.mark(step=-1)=={'FINISHED'} and wm.donghu_point==str(len(rows))
    assert count==sum(panel.records[k]['点数'] for k in panel.keys)>=797
    assert len(panel.keys)==len(panel.poses)-1 and len(panel.keys)>=59 and set(panel.poses)-set(panel.keys)=={'lake'}
    assert bpy.ops.donghu.photo(step=1)=={'FINISHED'} and scene.camera.name=='REF_'+panel.keys[0]
    assert bpy.ops.donghu.photo(step=-1)=={'FINISHED'} and scene.camera.name=='REF_'+panel.keys[-1]
    assert bpy.ops.donghu.restore()=={'FINISHED'}
    assert snapshot()==old, '结束叠放后未完整恢复场景'
    # Running the panel twice should release the previous temporary image.
    assert bpy.ops.donghu.photo()=={'FINISHED'}
    assert bpy.ops.donghu.mark()=={'FINISHED'}
    panel.register()
    assert snapshot()==old
    print(f'叠图检查通过，{len(panel.keys)} 个透视方向，{count} 个特征点定位，跨机位透明度，前后切换，恢复场景，重新注册。')
finally:
    panel.unregister()
assert snapshot()==old
result = {'工程':Path(bpy.data.filepath).name, 'Blender':bpy.app.version_string, '透视方向数':len(panel.keys),
          '游标定位点数':count,'游标坐标最大舍入差_m':round(cursor_max,8),
          '检查':['叠图后游标逐点定位','点号首尾切换','切换机位及结束后还原游标','相机名','图片路径和尺寸','前景图层','不透明度保持','首尾机位切换','结束后恢复视口、画幅与相机','重复加载','清除临时图片'],
          '柱面例外':'REF_lake 在离线图册内按柱面渲染对齐，不放入常规透视视口。','通过':True}
(ROOT/'reports/实拍叠图检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
