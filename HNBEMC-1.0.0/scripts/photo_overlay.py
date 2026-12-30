"""Blender 5.3 photo registration aid. Registers a session-only 3D View panel.

Run in Blender with the project open. Images are reference backgrounds for
editing, never render textures. The tool does not save any .blend file.
"""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT/'data/photo_poses.json').is_file():
    ROOT = Path(bpy.data.filepath).resolve().parents[1]
poses = json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
# A cylindrical panorama cannot be displayed by Blender's perspective viewport.
keys = [key for key,pose in poses.items() if 'panorama' not in pose]
items = [(key, f"{i:02d}  {poses[key]['title']}", 'REF_'+key) for i,key in enumerate(keys,1)]
# The point order matches the saved projection record and the offline atlas.
# Blender can hold references to the strings returned by a dynamic enum.
# Keep the lists alive for as long as the panel is registered.
points_path = ROOT/'reports/照片特征复投.json'
records = json.loads(points_path.read_text('utf8'))['机位'] if points_path.is_file() else {}
points = {k: records[k]['特征'] for k in keys if k in records and records[k]['幅面']==poses[k]['size']}
menus = {k: [(str(i), f"{i:02d}  {v['地物']}", v['类别']) for i,v in enumerate(seq,1)]
         for k,seq in points.items() if seq}
empty_menu = [('0', '没有特征点记录', '')]
fields = ('resolution_x','resolution_y','resolution_percentage','pixel_aspect_x','pixel_aspect_y','use_border')
state = {}
token = 'hnswjd.photo_overlay.session'


def active(scene):
    return state.get('scene')==scene and state.get('file')==bpy.data.filepath


def point_items(wm, context):
    return menus.get(state.get('key'), empty_menu)


def drop_cursor():
    previous = state.pop('cursor', None)
    state.pop('marked', None)
    if previous is None:
        return
    state['scene'].cursor.location = previous
    for space, visible in state.pop('cursor_views', []):
        try:
            space.overlay.show_cursor = visible
        except ReferenceError:
            pass


def drop_plate():
    drop_cursor()
    plate = state.pop('plate',None)
    if not plate:
        return
    cam,bg,photo,show = plate
    try:
        if any(slot==bg for slot in cam.background_images):
            state['opacity'] = bg.alpha
            # Blender 5.3 keeps the image user when a nonempty slot is removed.
            bg.image = None
            cam.background_images.remove(bg)
        cam.show_background_images = show
    except ReferenceError:
        pass
    try:
        if photo.users==0:
            bpy.data.images.remove(photo)
    except ReferenceError:
        pass


def restore():
    if not state:
        return
    try:
        scene = state['scene']
        if not active(scene):
            return
        drop_plate()
        for prop,value in state['render'].items():
            setattr(scene.render,prop,value)
        scene.camera = state['original']
        for space, lock, local, camera, perspective, overlays, extras in state['views']:
            try:
                space.use_local_camera = local
                if local:
                    space.camera = camera
                space.region_3d.view_perspective = perspective
                space.overlay.show_overlays = overlays
                space.overlay.show_extras = extras
                space.lock_camera = lock
            except ReferenceError:
                pass
    finally:
        state.clear()


def attach(context, key):
    scene = context.scene
    obj = scene.objects.get('REF_'+key)
    if key not in keys or not obj or obj.type!='CAMERA' or obj.data.type!='PERSP':
        raise ValueError('请打开东湖校区工程并选择透视机位')
    pose = poses[key]
    path = (ROOT/pose['path']).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file():
        raise FileNotFoundError(pose['path'])
    # Own a separate ID so that switching views never removes a user image.
    photo = bpy.data.images.load(str(path),check_existing=False)
    if list(photo.size)!=pose['size']:
        bpy.data.images.remove(photo)
        raise ValueError('参考图尺寸与标定记录不一致')
    if bpy.data.filepath:
        photo.filepath = bpy.path.relpath(str(path))
    if state and not active(scene):
        state.clear()
    if not state:
        state.update(scene=scene, file=bpy.data.filepath, original=scene.camera, opacity=.46, views=[],
                     render={prop:getattr(scene.render,prop) for prop in fields})
    drop_plate()
    cam = obj.data
    bg = cam.background_images.new()
    state.update(plate=(cam,bg,photo,cam.show_background_images),key=key)
    bg.source = 'IMAGE'
    bg.image = photo
    bg.display_depth = 'FRONT'
    bg.frame_method = 'FIT'
    bg.alpha = state['opacity']
    bg.show_background_image = True
    cam.show_background_images = True
    for area in context.screen.areas:
        if area.type!='VIEW_3D' or (context.area and context.area.type=='VIEW_3D' and context.area!=area):
            continue
        space = area.spaces.active
        if not any(v[0]==space for v in state['views']):
            state['views'].append((space,space.lock_camera,space.use_local_camera,space.camera,
                                   space.region_3d.view_perspective,space.overlay.show_overlays,space.overlay.show_extras))
        space.lock_camera = False
        space.use_local_camera = False
        space.overlay.show_overlays = True
        space.overlay.show_extras = False
        space.region_3d.view_perspective = 'CAMERA'
        area.tag_redraw()
    scene.camera = obj
    scene.render.resolution_x,scene.render.resolution_y = pose['size']
    scene.render.resolution_percentage = 100
    scene.render.pixel_aspect_x = scene.render.pixel_aspect_y = 1
    scene.render.use_border = False
    context.window_manager.donghu_camera = key
    if key in menus:
        context.window_manager.donghu_point = '1'
    return bg


class DONGHU_OT_photo(bpy.types.Operator):
    bl_idname = 'donghu.photo'
    bl_label = '对照实拍'
    bl_description = '切换参考相机和输出画幅，不移动模型或相机'
    step: bpy.props.IntProperty(default=0)

    def execute(self,context):
        key = context.window_manager.donghu_camera
        if self.step:
            key = keys[(keys.index(key)+self.step)%len(keys)]
        try:
            attach(context,key)
        except (ValueError, OSError, RuntimeError) as exc:
            restore()
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class DONGHU_OT_mark(bpy.types.Operator):
    bl_idname = 'donghu.mark'
    bl_label = '定位到模型读数'
    bl_description = '临时把 3D 游标移至本版的特征坐标，机位和物件保持不动'
    step: bpy.props.IntProperty(default=0)

    def execute(self,context):
        key = state.get('key')
        if not active(context.scene) or key not in menus or context.scene.camera != context.scene.objects.get('REF_'+key):
            self.report({'WARNING'},'请先叠放有特征点的透视照片')
            return {'CANCELLED'}
        wm = context.window_manager
        index = (int(wm.donghu_point)-1+self.step) % len(points[key])
        wm.donghu_point = str(index+1)
        if 'cursor' not in state:
            state['cursor'] = context.scene.cursor.location.copy()
            state['cursor_views'] = []
            for space,*_ in state['views']:
                try:
                    state['cursor_views'].append((space,space.overlay.show_cursor))
                    space.overlay.show_cursor = True
                except ReferenceError:
                    pass
        context.scene.cursor.location = points[key][index]['工程坐标_m']
        state['marked'] = wm.donghu_point
        for area in context.screen.areas:
            if area.type=='VIEW_3D':
                area.tag_redraw()
        return {'FINISHED'}


class DONGHU_OT_restore(bpy.types.Operator):
    bl_idname = 'donghu.restore'
    bl_label = '结束对照并恢复画幅'
    bl_description = '移除本次照片，恢复原相机、画幅、视口选项和临时移动的 3D 游标'

    def execute(self,context):
        restore()
        return {'FINISHED'}


class DONGHU_PT_compare(bpy.types.Panel):
    bl_label = '东湖校区  ·  实拍对照'
    bl_idname = 'DONGHU_PT_compare'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = '东湖'

    @classmethod
    def poll(cls,context):
        return 'REF_gate_east' in context.scene.objects

    def draw(self,context):
        ui = self.layout
        ui.prop(context.window_manager,'donghu_camera',text='')
        row = ui.row(align=True)
        row.operator('donghu.photo',text='',icon='TRIA_LEFT').step=-1
        row.operator('donghu.photo',text='叠放所选照片')
        row.operator('donghu.photo',text='',icon='TRIA_RIGHT').step=1
        if active(context.scene) and 'plate' in state:
            try:
                key = state['key']
                w,h = poses[key]['size']
                ui.label(text=poses[key]['title'],icon='CAMERA_DATA')
                ui.label(text=f'REF_{key}     {w} × {h}')
                ui.prop(state['plate'][1],'alpha',text='实拍不透明度',slider=True)
                if key in menus:
                    wm = context.window_manager
                    box = ui.box()
                    box.label(text='特征点复核  ·  '+context.scene['精修版本'],icon='PIVOT_CURSOR')
                    box.prop(wm,'donghu_point',text='')
                    r = points[key][int(wm.donghu_point)-1]
                    row = box.row(align=True)
                    row.operator('donghu.mark',text='',icon='TRIA_LEFT').step=-1
                    row.operator('donghu.mark',text='定位 3D 游标')
                    row.operator('donghu.mark',text='',icon='TRIA_RIGHT').step=1
                    if state.get('marked') == wm.donghu_point:
                        box.label(text='已定位  ·  '+r['地物'])
                    box.label(text=f"照片偏差  {r['图像偏差_px']:.2f} px")
                    if r['类别']=='独立检验点':
                        box.label(text='留出点，仅供核查。',icon='INFO')
                    else:
                        box.label(text=r['类别'])
            except ReferenceError:
                ui.label(text='请重新选择机位')
            ui.operator('donghu.restore',icon='LOOP_BACK')
        ui.separator()
        ui.label(text='保存前请先结束对照。')
        ui.label(text='东湖柱面全景请在离线图册查看。')


classes=(DONGHU_OT_photo,DONGHU_OT_mark,DONGHU_OT_restore,DONGHU_PT_compare)


def unregister():
    restore()
    if hasattr(bpy.types.WindowManager,'donghu_point'):
        del bpy.types.WindowManager.donghu_point
    if hasattr(bpy.types.WindowManager,'donghu_camera'):
        del bpy.types.WindowManager.donghu_camera
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    bpy.app.driver_namespace.pop(token,None)


def register():
    prev = bpy.app.driver_namespace.get(token)
    if prev:
        prev()
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.WindowManager.donghu_camera = bpy.props.EnumProperty(
        name='实拍方向',items=items,default='gate_east',options={'SKIP_SAVE'})
    bpy.types.WindowManager.donghu_point = bpy.props.EnumProperty(
        name='特征点号与地物',items=point_items,options={'SKIP_SAVE'})
    bpy.app.driver_namespace[token] = unregister


if __name__=='__main__':
    register()
