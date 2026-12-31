"""Run on a saved campus .blend with -- 01 02 ... or -- preview 01 02 ..."""
import sys,bpy,math,json,os
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from site_sections import LIDA_AXIS
ROOT=Path(__file__).resolve().parents[1]
shots=[
('01_校园鸟瞰',(-340,-975,733),(-8,-21,2),45),
('02_东门广场',(345,62,10.65),(109,62,9),23),
('03_图书馆',(247,62,13.4),(115,62,9),30),
('04_致美楼',(-37,31,3.35),(0,-1,11.5),21),
('05_西门与老教学区',(-441,27,34),(-304,79,3),37),
('06_修业大道',(-318,63.5,3.15),(-229,63.2,7),29),
('07_田径场与生活区',(-123,135,166),(-209,-60,4),30),
('08_东湖滨水',(-610,-86,121),(-230,26,1),29),
('09_总平面',(0,0,820),(0,0,0),0),
('10_图书馆西立面',(19.7,61.8,3.25),(69.5,62,12.63),25.2),
('11_立达楼入口',(LIDA_AXIS+.116,60.19,5.148),(LIDA_AXIS-.037,96.55,7.417),28.286),
('12_篮球场',(-96.44,25.65,1.019),(-82.24,3.49,4.72),28.27),
('13_滨水步道',(-372.47,14.969,2.30),(-417.,63.,2.56),28.6),
('14_时新楼西入口',(116.36,176.348,2.165),(136.14,176.54,4.83),23.22)]
production=[*range(1,9),10,11,12,13,14]
def register_photos():
    from kit import collection
    poses=json.loads((ROOT/'data/photo_poses.json').read_text(encoding='utf8'))
    for key,rec in poses.items():
        dt=bpy.data.cameras.new('比对_'+rec['title'])
        cam=bpy.data.objects.new('REF_'+key,dt)
        collection('实拍对照机位').objects.link(cam)
        cam.location=rec['pos']
        cam.rotation_euler=(Vector(rec['target'])-Vector(rec['pos'])).to_track_quat('-Z','Y').to_euler()
        if 'roll_degrees' in rec:
            from mathutils import Quaternion
            rot=cam.rotation_euler.to_quaternion() @ Quaternion((0,0,1),math.radians(rec['roll_degrees']))
            cam.rotation_euler=rot.to_euler()
        dt.lens=rec['lens'];dt.clip_end=6000;dt.clip_start=.15
        dt.shift_x=rec.get('shift_x',0);dt.shift_y=rec.get('shift_y',0)
        if 'panorama' in rec:
            dt.type='PANO';dt.panorama_type=rec.get('projection','EQUIRECTANGULAR')
            if dt.panorama_type=='CENTRAL_CYLINDRICAL':
                dt.central_cylindrical_radius=1.
                dt.central_cylindrical_range_u_min,dt.central_cylindrical_range_u_max,dt.central_cylindrical_range_v_min,dt.central_cylindrical_range_v_max=rec['panorama']
            else:dt.longitude_min,dt.longitude_max,dt.latitude_min,dt.latitude_max=rec['panorama']
        cam['参考图']=rec['path'];cam['参考图像素']=rec['size'];cam['标定方式']=rec['kind']
        if 'dji_xyz' in rec:
            cam['航拍定位状态']=rec['gps_status']
            cam['航拍初值_XY_相对高']=rec['dji_xyz'];cam['云台原始航向俯仰']=rec['yaw_pitch']
def set_sun(k):
    sc=bpy.context.scene
    sun=bpy.data.objects['LGT_秋日阳光']
    sc.view_settings.look='AgX - High Contrast' if k in (2,3,12) else 'AgX - Medium High Contrast'
    # Morning on the eastern walls. Afternoon on the west-facing shots.
    ray=(.87,.555,-.75) if k in (4,5,8,10,13) else (-.84,.582,-.77)
    if k in (6,7,11,12):ray=(.44,.86,-.925)
    if k==11:ray=(-.294,.81,-.867)
    if k==6:ray=(.47,.34,-1.372)
    if k==18:ray=(-.86,.51,-1.029)
    if k==16:ray=(-.416,.862,-.95)
    if k==14:ray=(.91,.58,-.88)
    if k==17:ray=(-.291,-.72,-.996)
    if k==19:ray=(-.716,.641,-.917)
    if k==20:ray=(-.088,.967,-1.272)
    # The dining lobby faces west. Sun from the south-west can reach the
    # porch and the opposite paving through the gap in the camphor crowns.
    if k==21:ray=(-.688,.314,-1.102)
    if k==22:ray=(.946,.368,-1.026)
    if k==23:ray=(-.928,-.246,-1.558)
    if k==24:ray=(.611,.365,-1.405)
    if k==25:ray=(-.616,.263,-1.13)
    if k==26:ray=(-.557,.46,-.955)
    if k==27:ray=(-.2641,.7271,-.6337)
    if k==28:ray=(-.072,-.873,-1.07)
    if k==29:ray=(-.742,.445,-.891)
    if k==30:ray=(.349,.785,-1.535)
    # The two free-standing trees cast nearly overhead shadows onto
    # the lawn in all four faces of panorama 51.
    if k==31:ray=(.095,.189,-1.48)
    # Opposite sides of the sun in two photographs of the west stand.
    if k==33:ray=(1.,.452,-.231)
    if k==34:ray=(-.77,.453,-1.426)
    sun.data.color=(1.,.593,.267)if k==33 else (1.,.895,.772)
    if k==15:ray=(.869,.141,-.825)
    if k in (2,3):ray=(-.95,.51,-.946)
    sun.data.energy=4.96 if k!=6 else 5.21
    if k==4:sun.data.energy=3.94
    sun.data.angle=.0137 if k!=6 else .018
    sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value={4:1.215,6:1.629,17:1.241,11:1.197,5:1.051,10:1.196,7:.978,8:.953,14:.963}.get(k,.901)
    sun.rotation_euler=Vector(ray).to_track_quat('-Z','Y').to_euler()
    sc.view_settings.exposure={2:.37,3:.44,6:.924,4:.346,5:.066,10:.405,11:.455,12:.26,13:.22,14:.297,15:.88,16:.41,18:.34}.get(k,.12)
    if k in (19,20,21,22,23):
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.236
        sc.view_settings.exposure=.524
    if k in (21,22,23):
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.56
        sc.view_settings.exposure={21:.76,22:.926,23:.753}[k]
        sun.data.angle=.014
    if k==16:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.181
        sc.view_settings.exposure=.848
    if k==24:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.227
        sc.view_settings.exposure=.623
        sun.data.angle=.031
    if k==25:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.343
        sc.view_settings.exposure=.749
        sun.data.energy=3.71
        sun.data.angle=.125
    if k==26:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.136
        sc.view_settings.exposure=.411
        sun.data.angle=.028
    if k==27:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.794
        sc.view_settings.exposure=.173
        sun.data.angle=.011
    if k==28:
        # In motto.jpg the face is in shade. The glazed covers catch
        # the light from the opposite side of the ridge.
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.949
        sc.view_settings.exposure=1.076
        sc.view_settings.look='AgX - Base Contrast'
        sun.data.energy=5.73
        sun.data.angle=.168
    if k in (29,30,31):
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value={29:1.028,30:1.281,31:1.239}[k]
        sc.view_settings.exposure={29:.382,30:.612,31:.568}[k]
        sun.data.energy={29:5.23,30:4.32,31:4.13}[k]
        sun.data.angle={29:.018,30:.083,31:.047}[k]
    if k==33:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.087
        sc.view_settings.exposure=.328
        sun.data.energy=4.79
        sun.data.angle=.037
    if k==34:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.754
        sc.view_settings.exposure=.056
        sun.data.energy=5.67
        sun.data.angle=.043
    if k==10:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.276
        sc.view_settings.exposure=.301
        sun.data.energy=2.39
        sun.data.angle=.274
    if k==6:
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.618
        sc.view_settings.exposure=.95
        sun.data.angle=.037
    if k in (35,36):
        # Detail views under the camphors, facing the two benches and the
        # pavilion. These inspection lights do not alter the four VR cameras.
        ray=(.275,.781,-.821) if k==35 else (-.129,.861,-.366)
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=1.781
        sc.view_settings.exposure=1.115
        sun.data.color=(1.,.868,.711)
        sun.data.energy=3.984
        sun.data.angle=.0448
        sun.rotation_euler=Vector(ray).to_track_quat('-Z','Y').to_euler()
    import skylight
    if sc.get('构建阶段')=='white':
        sc.view_settings.look='AgX - High Contrast'
        sc.view_settings.exposure=-.72
        sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.706
        sun.data.energy=4.25
        sun.data.angle=.034
    skylight.lighting(sc.world,ray,sc.view_settings.exposure,k)

# Each ring uses a single sun, sky and camera exposure. A change of azimuth
# at a panorama seam must not flip the cast shadow of a railing or a tree.
STATION_50=('north_garden','pavilion','north_path','north_track')
from canopy import avenue_sun
SHADE={
    # direction of the sunlight, energy, angle, sky fill, camera exposure
    **dict.fromkeys(STATION_50,((.321,.134,-1.317),7.832,.01265,2.517,1.407)),
    'gym':((.27,.41,-1.42),1.014,.55,2.177,1.06),
    'library_west':((.68,.125,-1.31),1.206,.728,2.003,1.041),
    **dict.fromkeys(('gym_return_e','gym_return_w','gym_bamboo','gym_trees'),
                    ((.221,.326,-1.54),5.17,.023,1.224,.639)),
    **dict.fromkeys(('guang_porch','guang_drive','guang_look','guang_ring'),
                    ((-.214,-.336,-1.384),5.37,.025,1.738,.564)),
    'zhiguang':((-.538,-.313,-1.41),1.453,.693,2.424,.876),
    'academic1_yard':((-.427,1.032,-1.),4.09,.028,1.965,1.075),
    'academic1':((-.427,1.032,-1.),4.09,.028,1.965,.792),
    'boda_yard':((-.19,.936,-1.),4.51,.029,1.934,1.007),
    'boda':((-.716,.641,-.917),4.57,.024,1.671,.638),
    'avenue':(avenue_sun()['入射方向'],7.25,.0105,1.614,1.083),
    **dict.fromkeys(('residences','apartment_court','apartment_gables','south_fence'),
                    ((-.647,-.325,-1.174),4.922,.019,1.952,.958)),
    **dict.fromkeys(('track_lane','track_gate','dining','dining_north'),
                    ((.657,.398,-1.169),4.57,.018,1.804,.875)),
}
def light_in_shade(key):
    import skylight
    ray,energy,angle,fill,ev=SHADE[key]
    sc=bpy.context.scene
    sun=bpy.data.objects['LGT_秋日阳光']
    sun.rotation_euler=Vector(ray).to_track_quat('-Z','Y').to_euler()
    sun.data.color=(1.,.895,.772)
    sun.data.energy=energy
    sun.data.angle=angle
    sc.view_settings.look='AgX - Base Contrast'
    sc.view_settings.exposure=ev
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=fill
    if key in STATION_50:
        # Bright diffuse sky visible through the high leaves. Match the
        # shadow direction at the base of the flag in 50_b across all four.
        sun.data.color=(1.,.864,.674)
        sc.view_settings.look='AgX - Punchy'
        skylight.lighting(sc.world,ray,ev,37)
    elif key=='avenue':
        skylight.lighting(sc.world,ray,ev,38)
    else:skylight.lighting(sc.world,ray,ev,32 if key in ('gym','library_west','zhiguang') else 23)

def optics():
    sc=bpy.context.scene
    prefs=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA','HIP','METAL'):
        try:
            prefs.compute_device_type=backend;prefs.refresh_devices()
            if not any(d.type==backend for d in prefs.devices):continue
            for d in prefs.devices:d.use=d.type==backend
            sc.cycles.device='GPU';print('DEVICE',backend,flush=True);return
        except Exception:pass
    sc.cycles.device='CPU'
def light():
    from kit import collection
    sc=bpy.context.scene
    world=bpy.data.worlds.new('长沙 · 秋日');sc.world=world;world.use_nodes=True
    import skylight
    skylight.atmosphere(world)
    sun=bpy.data.lights.new('LGT_秋日阳光','SUN');sun.energy=4.78;sun.angle=.021;sun.color=(1.0,.895,.772)
    ob=bpy.data.objects.new(sun.name,sun);collection('灯光').objects.link(ob)
    ob.rotation_euler=Vector((-.78,.63,-.94)).to_track_quat('-Z','Y').to_euler();ob.location=(180,-130,320)
    for i,(name,pos,target,focal) in enumerate(shots):
        dt=bpy.data.cameras.new(name);cam=bpy.data.objects.new('CAM_'+name,dt)
        collection('相机').objects.link(cam);cam.location=pos;cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        dt.clip_end=6000;dt.clip_start=.25
        if focal:dt.lens=focal
        else:dt.type='ORTHO';dt.ortho_scale=1005
        if i==0:sc.camera=cam
    register_photos()
    import supplement
    supplement.register()
    sc.render.engine='CYCLES';sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    set_sun(1)
    sc.cycles.samples=256;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.026;sc.cycles.adaptive_min_samples=16
    sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=4
    sc.cycles.use_denoising=True;sc.cycles.sample_clamp_indirect=4
    optics()
def run(indices,quick=False,prefix='',match_size=False):
    sc=bpy.context.scene;optics()
    if '完整精修' in sc.view_layers:bpy.context.window.view_layer=sc.view_layers['完整精修']
    sc.render.use_persistent_data=True
    dest=ROOT/('reports' if quick else 'renders')
    if prefix:dest=dest/prefix
    dest.mkdir(exist_ok=True,parents=True)
    final_samples=(sc.cycles.samples,sc.cycles.adaptive_min_samples)
    keys=json.loads((ROOT/'data/photo_poses.json').read_text(encoding='utf8'))
    match={'track_lane':6,'residences':6,'dining':15,'pavilion':6,'zhixin':16,'boda':11,'boda_yard':11,'academic1_yard':11,'service_hall':11,'academic1':11,'gate_east':2,'library_east':3,'library_west':10,'gym':4,'lida':11,'avenue':6,'track':7,'court':12,'court_cross':12,'court_north':12,'court_air':7,'lake':27,'zhiguang':17,'shixin':14,'shixin_north':14,'academic2':11,'stone':5,'stone_front':5,'lida_gate':11}
    match.update({'stand_front':34,'stand_bays':33,'court_lines':12})
    match.update(dict.fromkeys(('air_down','air_south','air_west','air_north'),7))
    for k in indices:
        same=match_size and k in keys
        sc.render.resolution_percentage=25 if quick and not same else 100
        sc.cycles.samples,sc.cycles.adaptive_min_samples=(9,3) if quick and not same else final_samples
        if isinstance(k,str) and k in keys:
            name='REF_'+k
            sc.camera=bpy.data.objects[name]
            w,h=keys[k]['size']
            sc.render.resolution_x,sc.render.resolution_y=(w,h) if same else (4000,round(4000*h/w))
            sunlight={'bust':25,'motto':28,'track':26,'academic1':19,'academic1_yard':19,'boda':19,'boda_yard':19,'service_hall':31,'stone':29,'stone_front':30}
            station={'1':7,'30':4,'55':17,'56':5,'45':24,'46':12,'50':23,'52':21,'53':22}
            if k in SHADE:light_in_shade(k)
            else:set_sun(station.get(Path(keys[k]['path']).stem.split('_')[0],sunlight.get(k,match.get(k,11))))
        else:
            name=shots[int(k)-1][0]
            sc.render.resolution_x=3840;sc.render.resolution_y=2160
            sc.camera=bpy.data.objects['CAM_'+name];set_sun(k)
        sc.render.filepath=str(dest/(name+'.png'))
        print('RENDER',name,flush=True);bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    folder=next((a[4:] for a in args if a.startswith('dir=')),'')
    indices=[int(a) if a.isdigit() else a[4:] for a in args if a.isdigit() or a.startswith('ref=')]
    run(indices or production,'preview' in args,folder,'same-size' in args)
