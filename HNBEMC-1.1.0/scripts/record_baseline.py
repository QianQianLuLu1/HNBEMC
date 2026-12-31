"""Extract the actual camera frame planes of the unmodified predecessor.
Run with Blender on the baseline final project in background mode. Read only.
"""
import bpy,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from camera_data import read
scene=bpy.context.scene
def load(name):return json.loads((ROOT/'data'/name).read_text('utf8'))
baseline=load('baseline_poses.json')
assert len(baseline)==47
assert {o.name[4:] for o in scene.objects if o.name.startswith('REF_')}==set(baseline)
assert read(scene,True)==load('baseline_display.json')
cam=scene.objects['CAM_09_总平面']
assert cam.data.type=='ORTHO' and cam.data.ortho_scale==1005
data={'源工程':Path(bpy.data.filepath).name,'Blender':bpy.app.version_string,
      '总图正交尺度':cam.data.ortho_scale,'说明':'来自只读重开的对照版终版相机。透视边界为相机前方单位距离上的左、右、下、上值。柱面为原始角度及垂向范围。','机位':{}}
r=scene.render
before=(r.resolution_x,r.resolution_y)
try:
    for key,q in baseline.items():
        ob=scene.objects['REF_'+key]
        r.resolution_x,r.resolution_y=q['size']
        assert r.pixel_aspect_x==r.pixel_aspect_y==1
        c=ob.data
        inv=ob.matrix_world.normalized().inverted()
        if c.type=='PANO':
            assert key=='lake' and c.panorama_type=='CENTRAL_CYLINDRICAL'
            bounds=[getattr(c,'central_cylindrical_range_'+i) for i in ('u_min','u_max','v_min','v_max')]
        else:
            assert c.type=='PERSP'
            frame=c.view_frame(scene=scene)
            xs=[-v.x/v.z for v in frame]
            ys=[-v.y/v.z for v in frame]
            bounds=[min(xs),max(xs),min(ys),max(ys)]
        data['机位'][key]={'幅面':q['size'],'类型':c.type,'世界到相机矩阵':[list(row) for row in inv],
                         '成像范围':bounds}
finally:
    r.resolution_x,r.resolution_y=before
(ROOT/'data'/'baseline_camera_frames.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print('Archived baseline camera frames',len(data['机位']),data['总图正交尺度'])
