"""Reopen a saved Blender scene in background and inspect it without saving."""
import bpy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
stage=sys.argv[-1] if sys.argv[-1] in ('white','detail','final') else 'final'
sc=bpy.context.scene
sys.path.insert(0,str(ROOT/'scripts'))
import camera_data
from project_version import SCENE_NAME, SCENE_NOTES, VERSION
assert sc.name==SCENE_NAME and sc.get('精修版本')==VERSION and sc.get('notes')==SCENE_NOTES, '场景版本信息不一致'
expected=json.loads((ROOT/'data'/'buildings.json').read_text(encoding='utf-8'))
ids={str(o.get('osm_id','')).split('/')[-1] for o in sc.objects}
absent=[b['id'] for b in expected if str(b['id']) not in ids]
nonpacked=[f.name for f in bpy.data.fonts if f.users>0 and f.filepath!='<builtin>' and not f.packed_file]
bad=[]
for mesh in bpy.data.meshes:
    if mesh.validate(verbose=False,clean_customdata=False):bad.append(mesh.name)
report={'Blender':bpy.app.version_string,'scene':sc.name,'object_count':len(sc.objects),'mesh_count':len(bpy.data.meshes),'faces_unique_meshes':sum(len(m.polygons) for m in bpy.data.meshes),'collections':{c.name:len(c.objects) for c in bpy.data.collections},'cameras':sorted(o.name for o in sc.objects if o.type=='CAMERA'),'unpacked_fonts':nonpacked,'missing_features':absent,'mesh_validation_changes':bad,'external_libraries':[lib.filepath for lib in bpy.data.libraries],'no_material':[o.name for o in sc.objects if o.type=='MESH' and not len(o.material_slots)],'editable_text':len([o for o in sc.objects if o.type=='FONT']),'resolution':[sc.render.resolution_x,sc.render.resolution_y],'samples_max':sc.cycles.samples}
report['版本']=sc['精修版本']
from layered_shell import read_back
report['分层壳体复核']=read_back(sc)
import sheet_seams
report['共边拼合复核']=sheet_seams.read_back(sc)
if stage!='white':
    from eave_readings import saved_panels
    import placed_details
    report['入口与设施回读']=placed_details.verify(sc,stage)
    report['致美楼排板']=saved_panels(sc)
    import dining_audit
    report['食堂西门廊']=dining_audit.read_back(sc,expected)
    import service_audit
    report['阳光服务大厅']=service_audit.read_back(sc,expected)
report['接合封口对数']={m.name:m['接合封口对数'] for m in bpy.data.meshes if '接合封口对数' in m}
import supplement
report['同站补充方向']=supplement.audit(sc)
with (ROOT/'data/baseline_display.json').open(encoding='utf8') as fp:
    stored=json.load(fp)
report['与对照版全部展示和总图机位一致']=camera_data.read(sc,True)==stored and sc.objects['CAM_09_总平面'].data.ortho_scale==1005
assert report['与对照版全部展示和总图机位一致']
anchors=camera_data.read(sc)
report['前八台相机']=anchors
def compare_reference_cameras():
    from mathutils import Vector,Quaternion
    from math import radians, dist
    poses=json.loads((ROOT/'data/photo_poses.json').read_text(encoding='utf8'))
    data=[]
    for key,ref in poses.items():
        ob=sc.objects['REF_'+key]
        cam=ob.data
        assert ob.type=='CAMERA' and ob['参考图']==ref['path'] and list(ob['参考图像素'])==ref['size'],key
        assert (ROOT/ref['path']).is_file() and ob['标定方式']==ref['kind'],key
        aim=(Vector(ref['target'])-Vector(ref['pos'])).normalized()
        roll=Quaternion((0,0,1),radians(ref.get('roll_degrees',0)))
        axes=(aim.to_track_quat('-Z','Y') @ roll).to_matrix()
        saved=ob.matrix_world.to_3x3()
        # Compare world axes directly, avoiding angle wrap and gimbal lock.
        delta=max(dist(saved.col[i],axes.col[i]) for i in range(3))
        pos=dist(ob.matrix_world.translation,ref['pos'])
        shift=max(abs(getattr(cam,a)-ref.get(a,0))for a in ('shift_x','shift_y'))
        focal=abs(cam.lens-ref['lens'])
        assert pos<.0001 and delta<.00001 and shift<.000001 and focal<.00001,(key,pos,delta,shift,focal)
        assert cam.sensor_fit=='AUTO' and abs(cam.sensor_width-36)<.0001,key
        rec={'机位':ob.name,'照片':ref['path'],'投影':cam.type,'位置差_m':round(pos,8),
             '旋转基向量最大差':round(delta,8),'移轴最大差':round(shift,9),'焦距差_mm':round(focal,8)}
        if key=='lake':
            assert cam.type=='PANO' and cam.panorama_type==ref['projection']=='CENTRAL_CYLINDRICAL'
            bounds=[getattr(cam,'central_cylindrical_range_'+k)for k in ('u_min','u_max','v_min','v_max')]
            assert abs(cam.central_cylindrical_radius-1)<.00001 and dist(bounds,ref['panorama'])<.00001
            rec.update(投影=cam.panorama_type,柱面范围=bounds)
        else:assert cam.type=='PERSP' and 'panorama' not in ref,key
        data.append(rec)
    assert len(data)==len([o for o in sc.objects if o.type=='CAMERA' and o.name.startswith('REF_')])
    cube=[sc.objects['REF_'+k].matrix_world for k in ('court_air','air_south','air_west','air_north','air_down')]
    assert all(dist(m.translation,cube[0].translation)<.0001 for m in cube)
    rt,up,back=cube[0].to_3x3().col
    for m,basis in zip(cube[1:],[(back,up,-rt),(-rt,up,-back),(-back,up,rt),(-rt,back,up)]):
        assert all(dist(m.to_3x3().col[i],v)<.00001 for i,v in enumerate(basis)),m
    result={'数量':len(data),'透视':sum(q['投影']=='PERSP'for q in data),'中心柱面':sum(q['投影']=='CENTRAL_CYLINDRICAL'for q in data),
            '说明':'核对重开模型中的参考图路径、像素尺寸、位置、方向、滚转、焦距、移轴与投影参数。误差为相对 photo_poses.json 的存储差异。','全部通过':True}
    result['全景1五面共点及正交核验']='通过'
    for station,names in [(30,('gym_return_w','gym_trees','gym_bamboo','gym_return_e')),
                          (45,('library_south','library_pond','library_north','library_front')),
                          (46,('court_north','court','court_lines','court_cross')),
                          (50,('north_track','pavilion','north_garden','north_path')),
                          (52,('apartment_court','apartment_gables','south_fence','residences')),
                          (53,('dining_north','dining','track_lane','track_gate')),
                          (55,('guang_drive','guang_look','guang_ring','guang_porch'))]:
        frames=[sc.objects['REF_'+key].matrix_world for key in names]
        assert all(dist(m.translation,frames[0].translation)<.0001 for m in frames)
        rt,up,back=frames[0].to_3x3().col
        for m,basis in zip(frames[1:],[(back,up,-rt),(-rt,up,-back),(-back,up,rt)]):
            assert all(dist(m.to_3x3().col[i],v)<.00001 for i,v in enumerate(basis)),station
        result[f'全景{station}四面共点及正交核验']='通过'
    if stage=='final':
        (ROOT/'reports/实拍机位核验.json').write_text(json.dumps({**result,'机位':data},ensure_ascii=False,indent=2),'utf8')
    return result
report['实拍机位核验']=compare_reference_cameras()
baseline=ROOT/'reports'/'原版模型抽查.json'
if baseline.is_file():
    prior=json.loads(baseline.read_text(encoding='utf8'))
    report['与原版前八台机位及镜头一致']=prior['原版主视角']==anchors and prior['分辨率']==report['resolution']
    assert report['与原版前八台机位及镜头一致'],anchors
# Intersect the actual stored wall faces, independently from metadata.
obj=next(o for o in sc.objects if str(o.get('osm_id','')).split('/')[-1]=='18092056')
points=[obj.matrix_world @ v.co for v in obj.data.vertices]
lines=[]
for face in obj.data.polygons:
    coords=[points[i] for i in face.vertices]
    cross=[]
    for a,b in zip(coords,coords[1:]+coords[:1]):
        if (a.z<1.5)!=(b.z<1.5):
            p=a.lerp(b,(1.5-a.z)/(b.z-a.z))
            cross.append([round(p.x,4),round(p.y,4)])
    if len(cross)==2:lines.append(cross)
report['图书馆首层截面_m']=lines
# Read back the bottom cap of the FIRST structural prism in each stored
# campus mesh, before the numerous window/door and roof additions.
# For the gym, derive the projected eaves from the actual wave roof skin.
by_osm={str(ob.get('osm_id','')).split('/')[-1]:ob for ob in sc.objects if ob.type=='MESH' and 'osm_id' in ob}
# A corner, sign or opening can stray far off a valid footprint even if
# the bottom face is perfect. Inspect the complete saved object's bounds.
from mathutils import Vector
import math
caps={}
extent_report={}
# Whole-object envelopes include canopies, stairs and masts. These bounds
# catch misplaced details independently of the footprint section below.
porches={
    '677620780':(8.5,'立达楼南门廊'),
    '677620783':(8.1,'立达楼北侧两翼间的格构顶棚'),
    '1318424868':(7.4,'知新楼门前构筑物'),
    '1318426236':(6.1,'西侧低翼外廊与斜拉杆'),
    '1318426237':(5.6,'东侧长翼外廊与斜拉杆')}
skyline={'1318424889':(28.4,'1 栋格构天线'),
          '1318424885':(20.5,'二教学楼格构天线'),
          '677620789':(9.5,'致广楼六层、屋顶机房及通气管'),
          '1318424868':(7.0,'知新楼屋顶字架与立杆')}
for b in expected:
    key=str(b['id']);ob=by_osm[key]
    spans=list(zip(*(ob.matrix_world@Vector(c)for c in ob.bound_box)))
    outer=[(min(axis),max(axis)) for axis in spans]
    target=[(min(axis),max(axis))for axis in zip(*b['points'])]
    delta=max(max(x0-a,b1-x1)for (a,b1),(x0,x1) in zip(outer,target))
    limit,note=(.002,'白模基底') if stage=='white' else porches.get(key,(4.5,'常规外挑构件'))
    extra,top=(.002,'白模主体') if stage=='white' else skyline.get(key,(6.,'常规屋面构件'))
    extent_report[key]={'对象':ob.name,'包围盒_m':[[round(x,4)for x in e]for e in outer],
                        '最大平面外扩_m':round(max(0.,delta),4),'外扩检查上限_m':limit,'外扩依据':note,
                        '顶点高程检查上限_m':round(b['height']+b.get('floor_z',0.)+extra,4),'高度依据':top}
    assert all(math.isfinite(q) for axis in spans for q in axis)
    assert delta<limit and outer[2][0]>-.5 and outer[2][1]<b['height']+b.get('floor_z',0.)+extra,(key,'请检查楼体飞出构件',outer,target)
    if b['kind']=='gym' and stage!='white':
        roof=next(o for o in sc.objects if '致美楼｜白色波浪挑檐' in o.name)
        vs=sorted({i for q in roof.data.polygons if roof.material_slots[q.material_index].name=='MAT_gymRoof' for i in q.vertices})
        caps[key]={'基准':'波浪屋盖水平投影','对象':roof.name,
          'points':[[round(x,4),round(y,4)]for x,y,z in (roof.matrix_world@roof.data.vertices[i].co for i in vs)]}
    else:
        # Vertices connected to vertex zero by the same bottom edge loop.
        m=ob.data;n=len(b['points'])+sum(len(p) for p in b['holes'])
        lower=[ob.matrix_world@m.vertices[i].co for i in range(n)]
        upper=[ob.matrix_world@m.vertices[n+i].co for i in range(n)]
        assert max(p.z for p in lower)-min(p.z for p in lower)<.002,key
        assert max(abs(a.x-u.x)+abs(a.y-u.y) for a,u in zip(lower,upper))<.002,key
        plinth=key in ('1318424885','1327434388','1462851202') and stage!='white'
        assert min(p.z for p in upper)>min(p.z for p in lower)+(.32 if plinth else 1),key
        curr=0;shapes=[]
        for ring in [b['points'],*b['holes']]:
            shapes.append([[round(p.x,4),round(p.y,4)] for p in lower[curr:curr+len(ring)]])
            curr+=len(ring)
        caps[key]={'基准':'五层上沿连续墙线' if key=='677620789' and stage!='white' else '外廊与主体首层台基' if plinth else '主体底层墙线','对象':ob.name,'points':shapes[0],'holes':shapes[1:],
                  '基底高程_m':round(lower[0].z,4),'首个实体顶面_m':round(upper[0].z,4)}
report['主体截取数量']=len(caps)
report['建筑对象范围复核']=extent_report
(root_dir:=ROOT/'reports'/'几何记录').mkdir(exist_ok=True)
from wing_surfaces import record as read_wings
report['楼翼邻面']=read_wings(sc,extent_report,stage)
(root_dir/('caps_'+stage+'.json')).write_text(json.dumps(caps,ensure_ascii=False),encoding='utf8')
if stage=='final':
    (root_dir/'entry_fixtures.json').write_text(json.dumps(report['入口与设施回读'],ensure_ascii=False,indent=1),'utf8')
    library_obj_name=obj.name
    # The court sits under deep cantilevers. Read the first-storey wall prism
    # directly, instead of rejecting the palms below the eave projection.
    gym=by_osm['403839815']
    base=[gym.matrix_world@v.co for v in gym.data.vertices]
    wall=[[round(p.x,4),round(p.y,4)] for i,p in enumerate(base[:-4])
          if abs(p.z)<.002 and abs(base[i+4].z-5)<.002 and (p.xy-base[i+4].xy).length<.002]
    assert len(wall)==4,wall
    report['致美楼首层墙角_m']=wall
    assets={}
    cars={}
    from mathutils import Vector
    for ob in sc.objects:
        if ob.type=='MESH' and ob.get('停车位'):
            cars[ob.name]=[[round(p.x,4),round(p.y,4)] for p in (ob.matrix_world@Vector(ob.bound_box[j]) for j in (0,3,7,4))]
    assert len(cars)==sum(any(slot.name=='MAT_tire' for slot in ob.material_slots) for ob in sc.objects if ob.type=='MESH' and ob.name.startswith('SM_'))
    (root_dir/'cars.json').write_text(json.dumps(cars,ensure_ascii=False),encoding='utf8')
    for name in ('COL_植被_乔木','COL_植被_灌木','东湖｜滨水植物与岸石','校外｜绿带与街树'):
        assets[name]=[[ob.name,*[round(x,3) for x in ob.matrix_world.translation]] for ob in bpy.data.collections[name].objects]
    (root_dir/'placements.json').write_text(json.dumps(assets,ensure_ascii=False),encoding='utf8')
    import hashlib
    tree_plan={'grounds':hashlib.sha256((ROOT/'data/grounds.json').read_bytes()).hexdigest(),
         'stems':[[round(ob.location.x,3),round(ob.location.y,3),round(ob.scale.z,2),ob.data.name.split('_')[1]]
                  for ob in bpy.data.collections['COL_植被_乔木'].objects]}
    (root_dir/'tree_plan.json').write_text(json.dumps(tree_plan,ensure_ascii=False),encoding='utf8')
    import edit_layers
    report['视图层校验']=edit_layers.verify(sc)
    report['校徽校名曲线数']=sum(len(ob.data.splines) for ob in bpy.data.collections['校名与徽章'].objects if ob.type=='CURVE')
    report['全景相机']=[o.name for o in sc.objects if o.type=='CAMERA' and o.data.type=='PANO']
    report['主要场地标高_m']={}
    for obj in sc.objects:
        if obj.name.startswith('SM_篮球场_') or obj.name.endswith('｜水域') or '田径场_八道' in obj.name:
            report['主要场地标高_m'][obj.name]=[round((obj.matrix_world@__import__('mathutils').Vector(obj.bound_box[i])).z,3) for i in (0,6)]
    assert report['校徽校名曲线数']>100 and report['全景相机']==['REF_lake']
    from check_landmarks import audit
    result=audit(by_osm)
    (ROOT/'reports/实体尺寸复核.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),'utf8')
    report['实体尺寸复核']={'项目':result['复核项数'],'通过':result['全部通过'],'报告':'实体尺寸复核.json'}
    from projection_audit import audit as audit_projections
    camera_report,projected=audit_projections(sc)
    assert camera_report['复投与拟合记录最大差_px']<.1,camera_report
    report['照片特征复投']=camera_report
report['资源图像缺失']=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
report['建筑投影检查对象']=library_obj_name if stage=='final' else obj.name
report['手工精修对象']=sorted(o.name for o in bpy.data.collections['手工精修'].all_objects) if stage=='final' else []
report['triangles_unique']=sum(len(m.loop_triangles) for m in bpy.data.meshes)
report['materials']=len(bpy.data.materials)
if stage!='white':
    import detail_checks
    report['窗组与曲面']=detail_checks.audit(sc,stage)
archive=Path(bpy.data.filepath)
report['reopened']=archive.name
# Associate this read-only check with the specific file that was opened.
# Stale measurements must not follow a different same-named Blender file.
import hashlib
with archive.open('rb') as fp:
    report['重开存档SHA256']=hashlib.file_digest(fp,'sha256').hexdigest()
report['重开存档字节数']=archive.stat().st_size
if stage=='final':
    from check_feature_mesh import audit as match_objects
    report['检验点与存档构件']=match_objects(sc,by_osm,projected,report['重开存档SHA256'])
assert not report['资源图像缺失']
print(json.dumps(report,ensure_ascii=False,indent=1))
path=ROOT/'reports'/('check_'+stage+'.json')
path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
assert not absent and not nonpacked and not bad and not report['no_material'] and not report['external_libraries']
assert sum(c.startswith('CAM_') for c in report['cameras'])==14 and {c[4:] for c in report['cameras'] if c.startswith('REF_')}==set(json.loads((ROOT/'data/photo_poses.json').read_text(encoding='utf8'))) and report['resolution']==[3840,2160] and sc.render.resolution_percentage==100
if stage=='final':assert report['editable_text']>18 and report['object_count']>1000
