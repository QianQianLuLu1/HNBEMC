"""Blender -b -t 8 --factory-startup --python-exit-code 1 -P scripts/build_campus.py -- white|detail|final [preview]"""
import sys, json, os, time
from pathlib import Path
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S))
from kit import *
from project_version import SCENE_NAME, SCENE_NOTES, STEMS, VERSION
import render,materials
stage=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'final'
assert stage in ('white','detail','final')
def read(f):return json.loads((ROOT/'data'/f).read_text(encoding='utf-8'))
bs=read('buildings.json');site=read('site.json');g=read('grounds.json')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
sc.name=SCENE_NAME
sc['origin_lon_lat']='113.0883617,28.1888718';sc['source']='© OpenStreetMap contributors | https://www.openstreetmap.org/copyright'
sc['notes']=SCENE_NOTES
sc['精修版本']=VERSION
sc['构建阶段']=stage
sc['阶段说明']={'white':'简化体量、门楼和主要场地，保留全部基底轮廓','detail':'建筑、关键构筑物、运动场，不含完整园林与街区','final':'全场景、建筑细部与周边环境，待核内容详见楼栋复核表'}[stage]
materials.setup()
render.light()
white=stage=='white'
def grounds():
    group('远景地坪','地形')
    if stage=='final':
        box(0,0,-3.37,7900,7900,.47,'grass2')
        for p in g['layers']['foundation']:slab(p['points'],-3.16,-.025,'grass2',p['holes'])
    else:
        cuts=[r['points']for r in g['layers']['courtCut']]
        if not white:cuts.append(read('detail_site.json')['pool']['points'])
        slab([(-3950,-3950),(3950,-3950),(3950,3950),(-3950,3950)],-1.08,-.025,'#87958A' if white else 'grass2',cuts)
    layers=[('land','校园地块',0,'#BBC4AE' if white else 'grass'),('water','东湖水面',.014,'#8DBDCE' if white else 'water'),('bank','滨水岸线',.019,'gravel')]
    if white:layers.append(('squaresWhite','广场',.079,'#DCCBB7'))
    for key,name,h,m in layers:
        if stage=='final':
            if key in ('water','bank'):continue
            if key=='land':
                import lawn_grade
                lawn_grade.build()
                continue
        if key=='land':key+='Final' if stage=='final' else 'Stage'
        group(name,'地形与路网')
        for p in g['layers'][key]:slab(p['points'],-.018,h,m,p['holes'])
    flush()
grounds()
import road_skin,east_amenities
road_skin.build(stage)
if white:
    road_skin.approach(stage)
    group('图书馆西广场｜弧池示意','地形与路网')
    slab(read('detail_site.json')['pool']['points'],-.023,.022,'#8DBDCE')
    import study
    lib=read('detail_site.json')['library']
    for b in bs:study.mass(b,lib)
    study.gates();study.stadium(site)
    east_amenities.build(stage)
    flush()
else:
    import buildings,east,finishes
    finishes.setup()
    print('ARCH',flush=True);buildings.build(bs);flush()
    import air_units
    air_units.build()
    import xin_court
    xin_court.build(bs)
    print('EAST',flush=True);east.build();flush()
    import yard_detail
    yard_detail.annex();yard_detail.posts()
    east_amenities.build(stage)
    road_skin.approach(stage)
    if stage=='detail':
        import study
        study.detail()
    if stage=='final':
        import sports,landscape,shoreline
        print('SHORE',flush=True);shoreline.build(site,g);flush()
        print('SPORTS',flush=True);sports.build();flush()
        print('SITE',flush=True);landscape.build(site,g,bs);flush()
        east_amenities.grove()
        import lawn_grade,planting
        planting.dress()
        import canopy
        canopy.apply()
        lawn_grade.settle()
        import root_support
        root_support.align()
        import grove_surface
        grove_surface.planting()
        grove_surface.ground()
import structural_seams
structural_seams.apply(sc)
import sheet_seams
sheet_seams.apply(sc)
if not white:
    import metre_uv,photo_materials
    photo_materials.apply()
    metre_uv.apply(sc)
    if stage=='final':
        import edit_layers
        edit_layers.create(sc)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        space=a.spaces.active;space.shading.color_type='MATERIAL';space.clip_end=6000;space.clip_start=.3
        space.region_3d.view_distance=690;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
sc.render.filepath='//../renders/'
name=STEMS[stage]
dest=ROOT/'blender';dest.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
path=dest/(name+'.blend')
if stage=='final':
    previous=Path(sys.argv[sys.argv.index('--carry')+1]).resolve() if '--carry' in sys.argv else path
    if '--carry' in sys.argv and not previous.is_file():raise FileNotFoundError(previous)
    if previous.is_file():
        with bpy.data.libraries.load(str(previous),link=False) as (src,data):
            data.collections=[n for n in src.collections if n=='手工精修']
        for keep in data.collections:
            sc.collection.children.link(keep)
            for obj in keep.all_objects:
                target=bpy.data.objects.get(str(obj.get('替换对象','')))
                if target is not None and target!=obj:
                    target.hide_render=True;target.hide_viewport=True
    # Blender keeps the append source registered until the first save.
    # Release orphan library IDs to keep this scene self-contained.
    for library in list(bpy.data.libraries):
        if not library.users_id:bpy.data.libraries.remove(library)
    collection('手工精修')
    sc['手工精修说明']='将自定义对象放入同名集合。对象自定义属性“替换对象”填写需隐藏的自动对象全名。'
if path.exists() and '--overwrite' not in sys.argv:
    path=dest/(name+time.strftime('_%Y%m%d_%H%M%S')+'.blend')
print('SAVE',path,len(bpy.data.objects),len(bpy.data.meshes),sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
if path.exists():
    # Saving to an opened library path is forbidden in Blender 5.3.
    # Replace the requested version only after a successful compressed save.
    import uuid
    staged=path.with_name('.save_'+uuid.uuid4().hex+'.blend')
    result=bpy.ops.wm.save_as_mainfile(filepath=str(staged),compress=True)
    if 'FINISHED' not in result:raise RuntimeError(result)
    os.replace(staged,path)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if 'preview' in sys.argv:
    render.run({'white':[9,1],'detail':[2,3,4,7],'final':range(1,9)}[stage],True,stage+'_')
