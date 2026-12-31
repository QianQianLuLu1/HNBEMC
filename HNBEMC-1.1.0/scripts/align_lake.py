"""Register the DJI mosaic in the same cylindrical projection used by Cycles.

Do not force it into a conventional perspective camera. The contour of the
lake and the suspected new hall of residence are excluded from the camera fit.
"""
import json
from math import sin,cos,atan2,hypot,radians,atan
from pathlib import Path
import numpy as np
from PIL import Image
from shapely.geometry import LineString,Point
from align_courts import solve
from align_gate import project as gate_project
from site_sections import TOWER,TOWER_RIM,LAKE_LEVEL,BRIDGE

ROOT=Path(__file__).resolve().parents[1]
SHORE=[(708,637),(799,708),(901,756),(1015,790),(1099,799),(1180,796),
       (1254,787),(1388,755),(1467,700),(1513,653)]

def load(path):
    return json.loads((ROOT/path).read_text('utf8'))

def controls(g):
    obs=[]
    def block(i,pts,h):
        for j,u,v in pts:
            obs.append((g[i]['name']+'檐角'+str(j),(*g[i]['points'][j],h),(u,v)))
    block(1318424887,[(0,1083,561),(1,1176,561),(2,1157,491),(3,1095,490)],10.57)
    block(1318424886,[(0,1274,549),(1,1359,536),(2,1275,473),(3,1221,484)],10.42)
    block(677620789,[(0,738,471),(1,828,490)],g[677620789]['height']+.62)
    block(677620789,[(3,924,439)],g[677620789]['height']+4.238)
    block(1318424889,[(0,1010,522),(8,950,513),(7,1019,467)],g[1318424889]['height']+.658)
    block(1318424866,[(0,1445,474),(14,1414,482),(11,1311,442)],19.77)
    block(1318424859,[(0,1487,459),(1,1526,448)],19.77)
    obs.extend([('图书馆北翼',(68.105,92.34,29.4),(951,378)),('图书馆南翼',(68.105,31.66,29.4),(1011,378)),
                ('致美楼西北角',(-13.58,12.5,19.0),(1017,388)),('水塔',(*TOWER,TOWER_RIM),(1080,377))])
    return obs

def pano(c,pt,cylinder=True):
    x,y,z,az,sx,sy,center,b,t=c
    a,b,t=np.deg2rad((az,b,t))
    dx,dy,dz=np.array(pt)-c[:3]
    f=dx*cos(a)+dy*sin(a)
    r=dx*sin(a)-dy*cos(a)
    d=f*sin(b)-dz*cos(b)
    v=f*cos(b)+dz*sin(b)
    right,down=r*cos(t)-d*sin(t),r*sin(t)+d*cos(t)
    depth=hypot(right,v)
    return np.array([1000+sx*atan2(right,v),center+sy*(down/depth if cylinder else atan2(down,depth))])

def back(cam,uv,h,cylinder=True):
    x,y,z,a,sx,sy,cy,b,t=cam
    a,b,t=np.deg2rad((a,b,t))
    u=(uv[0]-1000)/sx
    v=(uv[1]-cy)/sy
    if cylinder:v=atan(v)
    d=sin(v);r=sin(u)*cos(v);f=cos(u)*cos(v)
    r,d=r*cos(t)+d*sin(t),-r*sin(t)+d*cos(t)
    s=(h-z)/(f*sin(b)-d*cos(b));q=s*(f*cos(b)+d*sin(b))
    return np.array((x+cos(a)*q+sin(a)*r*s,y+sin(a)*q-cos(a)*r*s))

def test(cylinder,obs,edge):
    init=[-437.78,-74.478,50,13.52,484,484,354,0,0]
    def loss(c):
        fit=[v for _,pt,uv in obs for v in pano(c,pt,cylinder)-uv]
        return np.r_[fit,(c-init)*[.86,.86,3.14,.38,.08,.08,.21,5.4,4.6],(c[4]-c[5])*.78]
    cam=solve(loss,init,6.3)
    errors=[np.linalg.norm(pano(cam,p,cylinder)-uv)for k,p,uv in obs]
    samples=[back(cam,uv,LAKE_LEVEL,cylinder)for uv in SHORE]
    shore=[edge.distance(Point(q))for q in samples]
    return cam,{'机位_XYZ_方位角_水平比例_垂直比例_中心行_俯仰_横滚':cam.round(7).tolist(),
        '对照点数':len(obs),'平均像面偏差_px':round(float(np.mean(errors)),3),
        '对照点':[dict(目标=k,位置_m=np.round(p,4).tolist(),读图_px=uv,
                    投影_px=pano(cam,p,cylinder).round(2).tolist())for k,p,uv in obs],
        '水线另取点数':len(SHORE),'水线平均图面距离_m':round(float(np.mean(shore)),3),
        '水线回投':[dict(读图_px=uv,回投_m=pt.round(3).tolist(),距地图水线_m=round(err,3))
            for uv,pt,err in zip(SHORE,samples,shore)]}

def tower_check(g,cam):
    gate=load('reports/东门广场照片拟合.json')['机位_XYZ_方位_俯仰_焦距_横滚_纵移_横移']
    new=g[-10]
    def compare(corners,level):
        sw,se,ne,nw=corners
        obs=[]
        for name,projection,c,pt,uv in [('东门近角',gate_project,gate,ne,(90,467)),
            ('东门远角',gate_project,gate,nw,(315,510)),
            ('东湖北缘',pano,cam,nw,(1123,371)),('东湖南缘',pano,cam,sw,(1149,371))]:
            xyz=(*pt,level)
            proj=projection(c,xyz)
            obs.append(dict(目标=name,读图_px=uv,投影_px=proj.round(2).tolist(),
                       误差_px=round(float(np.linalg.norm(proj-uv)),3)))
        return obs
    return {'限制':'两图可能存在广角边缘变形和拼接偏差。参照的是图中红色高层，楼号未能从图中识别。按批后图更新平面与标注，使用主楼四角女儿墙上沿作影像复查。保留前版结果，不用照片反调批后图尺寸。',
            '旧候选':compare([(111,-103.24),(157,-103.24),(157,-78.60),(111,-78.60)],33.8),
            '1.0.0旧矩形':compare(load('data/plan_readings.json')['原公寓参考']['points'],34.46+1.042),
            '本次候选':compare([new['points'][i] for i in (0,1,2,-1)],new['floor_z']+new['height'])}

def align():
    with Image.open(ROOT/'references/campus_photos/lake.jpg') as im:
        assert im.size==(2000,808)
    g={b['id']:b for b in load('data/buildings.json')}
    site=load('data/site.json')
    obs=controls(g)
    edge=LineString([(x,y)for x,y in site['lake']['points'] if -420<x<-330 and -197<y<60])
    rec={'来源':'references/campus_photos/lake.jpg，DJI Mini 3 Pro，2025-11-22，原图 2000 × 808。',
         '方法':'以檐角、水塔等 23 点拟合两种投影。10 处岸线点不参与机位拟合，按假定水位反算平面位置并比较至地图岸线的最短距离，用于比较投影模型。',
         '限制':'原片是拼接影像，GPS 标记为 Invalid。观景台和水位按影像推估，回投差包括读图、岸线年代和坡度变化，不能视作实测精度。'}
    _,rec['等距柱状投影']=test(False,obs,edge)
    cam,rec['中心柱面投影']=test(True,obs,edge)
    rec['新10号公寓候选']=tower_check(g,cam)
    rec['水边设施']={}
    for name,pts in [('短平台',[(608,581),(637,585),(676,592),(610,574),(681,585)]),
            ('长栈道',[(1332,659),(1341,669),(1379,658),(1415,646),(1452,625),(1497,602),(1497,589)]),
            ('蓝色慢跑带',[(1088,694),(1156,689),(1272,675),(1337,663)])]:
        rec['水边设施'][name]=[dict(读图_px=q,回投_m=back(cam,q,.09).round(2).tolist()) for q in pts]
    rec['地图桥端投影_px']=[pano(cam,(*p,.116)).round(2).tolist()for p in BRIDGE]
    from site_sections import WEST_WALK_ID,WEST_WALK_WIDTH
    axis=LineString(next(w['points'] for w in site['ways'] if w['id']==WEST_WALK_ID))
    from shapely.geometry import Polygon
    rec['对岸弧桥']={'原步道编号':WEST_WALK_ID,'地图折线长度_m':round(axis.length,3),
       '其中跨水_m':round(axis.intersection(Polygon(site['lake']['points'])).length,3),
       '采用宽度_m':WEST_WALK_WIDTH,'限制':'护栏、弧度和斜视会影响宽度读数。中心线沿用底图，按可见部分估算宽度。'}
    rec['对岸弧桥']['横截面']=[dict(像行=v,左右列=[a,b],
        估算横截距_m=round(float(np.linalg.norm(back(cam,(a,v),.29)-back(cam,(b,v),.29))),3))
        for a,b,v in [(1886,1896,544),(1883,1893,565),(1883,1894,585),(1886,1903,606),(1899,1916,638)]]
    (ROOT/'reports/东湖柱面航拍复核.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),'utf8')
    x,y,z,az,sx,sy,center,b,t=cam
    a,b=radians(az),radians(b)
    target=(x+cos(a)*cos(b)*200,y+sin(a)*cos(b)*200,z+sin(b)*200)
    return (('滨水全景',cam[:3].tolist(),target,15.5),
        dict(roll_degrees=t,panorama=[-1000/sx,1000/sx,(center-808)/sy,center/sy],
             projection='CENTRAL_CYLINDRICAL',kind='校方拼接航拍，23 处参照估计柱面投影，另以 10 处水线检查。公开地图与影像存在局部偏差'))
if __name__=='__main__':
    print(align())
