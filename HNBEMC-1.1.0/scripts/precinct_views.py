"""Render the additional inspection views, with no edits to the master cameras."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from site_sections import GATE_AXIS
from project_version import PLATE_IDS
VIEWS=(
    ('A_公寓与东南片区',(327.8,-265.4,174.2),(152.,-49.,6.25),41.8,7),
    ('B_公寓北立面',(199.22,-32.81,31.17),(138.,-103.,19.89),31.66,17),
    ('C_公寓与停车区',(47.,-47.,53.),(111.,-104.,14.22),28.81,7),
    ('D_景观湖北平台',(190.,-51.15,6.52),(205.64,7.,3.59),34.,7),
    ('E_湖岸与和实广场',(276.36,-101.,98.),(183.28,14.25,2.88),33.6,1),
    ('F_公寓南面',(196.,-169.52,21.8),(140.,-106.2,20.02),27.94,1),
    ('G_和实广场与图书馆',(311.28,7.46,81.13),(165.197,62.51,4.72),36.34,3),
    ('H_场地图',(154.,-56.,306.),(154.,-56.,0.),0.,7),
    ('I_东门正面与题名石',(338.2,GATE_AXIS,8.44),(251.,GATE_AXIS,6.23),29.7,2),
    ('J_东门斜墙与门房',(296.43,81.91,11.48),(264.51,83.37,2.744),33.,2),
    ('K_西门门额与徽章',(-386.33,65.24,8.83),(-357.53,66.04,4.81),25.24,5),
    ('L_西门内侧与通道',(-338.21,63.81,6.58),(-357.47,64.50,4.57),17.53,11),
    ('M_知新楼南门与前坪',(-56.25,70.36,3.62),(-53.41,92.44,4.19),20.52,11),
    ('N_致广楼庭院与导览台',(-323.91,56.96,2.645),(-322.82,49.27,1.514),26.86,17),
    ('O_致美楼挑檐和北入口',(-8.91,28.32,3.79),(11.94,4.05,11.39),19.35,17),
    ('P_题名石与八段花池',(327.09,57.07,3.86),(304.337,GATE_AXIS,2.16),33.06,2),
    ('Q_西看台与田径场',(-228.14,-79.44,16.81),(-272.53,-45.39,6.106),32.5,18),
    ('R_食堂屋盖与场地',(-207.44,-128.78,42.9),(-142.79,-78.85,13.43),28.56,5),
    ('S_食堂西入口与门廊',(-173.54,-80.10,1.921),(-165.36,-80.14,3.222),16.68,21),
    ('T_阳光服务大厅与草坪',(-298.306,74.08,2.206),(-293.117,94.,5.123),22.7,31),
    ('U_北弯道石铺与座凳',(-249.43,37.323,1.488),(-246.98,40.752,1.117),19.558,35),
    ('V_林下重檐亭',(-257.953,33.408,3.333),(-259.74,42.16,3.471),18.392,36),
    ('W_王首道题词碑',(-217.028,38.663,2.541),(-221.561,46.65,2.384),24.182,11),
    ('X_北侧球门与网绳',(-216.488,3.127,1.361),(-223.112,6.976,1.434),25.466,18),
    ('Y_修业大道树池与长椅',(-231.562,65.562,1.658),(-239.3,69.54,1.778),34,6),
    ('Z_五球环灯与支座',(-265.26,65.15,3.275),(-266.441,68.624,3.042),61.562,11)
)
assert ''.join(k[0]for k,*_ in VIEWS)==PLATE_IDS

def run():
    import bpy,render
    from mathutils import Vector
    args=sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else []
    quick='preview' in args
    keys=[k for k in args if len(k)==1]
    dest=ROOT/('reports/audit/sites' if quick else 'reports/场地详图')
    dest.mkdir(parents=True,exist_ok=True)
    sc=bpy.context.scene
    if '完整精修' in sc.view_layers:bpy.context.window.view_layer=sc.view_layers['完整精修']
    render.optics()
    sc.render.use_persistent_data=True
    sc.cycles.samples=17 if quick else 256
    sc.cycles.adaptive_min_samples=6 if quick else 16
    sc.render.resolution_percentage=100
    cam=bpy.data.objects['CAM_01_校园鸟瞰']
    sc.camera=cam
    for name,eye,look,mm,light in VIEWS:
        if keys and name[0]not in keys:continue
        cam.location=eye;cam.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        cam.data.type='PERSP' if mm else 'ORTHO'
        if mm:cam.data.lens=mm
        else:cam.data.ortho_scale=255
        sc.render.resolution_x,sc.render.resolution_y=(1280,800) if quick else (3840,2400)
        if not mm:sc.render.resolution_y=sc.render.resolution_x
        render.set_sun(light)
        sc.view_settings.exposure+={'G':-.245,'I':-.18,'J':-.13,'M':-.06,'O':.185,'P':-.678,'R':-.102,'S':.531,
                                   'U':-.177,'V':.492,'W':.18,'X':-.068,'Y':.382,'Z':.456}.get(name[0],.11)
        sc.render.filepath=str(dest/(name+'.png'))
        print('SITE',name,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':run()
