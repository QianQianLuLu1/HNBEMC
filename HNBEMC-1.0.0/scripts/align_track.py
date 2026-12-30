"""Common ground stations for cube faces 50, 52 and 53.

Original images are the school's 800 px square cubemap tiles. Points are
hand readings. The street views are not surveys and use estimated heights.
"""
from math import cos,sin,radians
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
from PIL import Image
from site_sections import oval_geometry,TOWER,TOWER_RIM,FOOTBALL,PAVILION,MAST_XY,MAST_TOP
from align_courts import solve,project

VIEWS={
    'residences':(52,'r','南弯道 · 通达楼前林荫路'),
    'apartment_gables':(52,'l','西南路口 · 蓝顶公寓与服务点'),
    'apartment_court':(52,'b','公寓院口 · 圆形树池与楼间路'),
    'south_fence':(52,'f','南弯道 · 铁艺围栏与树列'),
    'dining':(53,'l','食堂西入口南侧'),
    'dining_north':(53,'b','食堂西入口北侧'),
    'track_lane':(53,'f','东直道 · 拼砖与场边树池'),
    'track_gate':(53,'r','东直道 · 铁门与砖垛'),
    'pavilion':(50,'l','北弯道重檐亭'),
    'north_path':(50,'r','北弯道 · 石铺步道与看台'),
    'north_garden':(50,'f','林下汀步与一教学楼'),
    'north_track':(50,'b','北弯道 · 场地与西看台')
}

def ground(c,face,u,v,h):
    az=radians(c[3]+{'f':180,'b':0,'l':-90,'r':90}[face])
    return c[:2]+(c[2]-h)/(v-400)*np.array([400*cos(az)+(u-400)*sin(az),400*sin(az)-(u-400)*cos(az)])

def align():
    bs={b['id']:b for b in json.loads((ROOT/'data/buildings.json').read_text('utf8'))}
    site=json.loads((ROOT/'data/site.json').read_text('utf8'))
    x,y,r,t,_=oval_geometry(site['track']['points'])
    fx,fy,_,length=FOOTBALL
    poses={}
    report={'说明':'校方全景 50、52、53，逐面 800 × 800，原片正方形视角约 90 度。站点各自共用 XYZ 与方位，b 面方位角从东向北为正，邻面相隔 90 度。以墙角、开间、球门和步道估算，含视高软约束。',
            '限制':'照片有遮挡、拼接和年代差异，目读位置、假定层高和底图均有误差。像面差衡量所选控制点的一致程度，不能解释为实地位置精度。'}
    def point(uid,k,z):
        return (*bs[uid]['points'][k],z)
    def fit(n,measured,init,regular=1.73):
        def cam(p):
            if n!=50:return p
            a,h,yaw=p
            return np.array([x+(r+2.14)*cos(radians(a)),y+t+(r+2.14)*sin(radians(a)),h,yaw])
        def residual(p):
            c=cam(p)
            return np.hstack([project(c,side,at)-uv for side,title,at,uv in measured]+[[(c[2]-regular)*51]])
        c=cam(solve(residual,init,12 if n==50 else 6))
        assert 1.52<c[2]<2.0
        points=[];errors=[]
        for side,title,at,uv in measured:
            predicted=project(c,side,at)
            distance=float(np.linalg.norm(predicted-uv))
            errors.append(distance)
            points.append({'面':side,'特征':title,'位置_m':at,'目读_px':uv,'投影_px':predicted.round(2).tolist(),'差值长度_px':round(distance,2)})
        report[str(n)]={'站点_XYZ_方位角':c.round(5).tolist(),'特征数':len(points),'特征点':points,
                        '平均像面差_px':round(float(np.mean(errors)),3),'最大像面差_px':round(max(errors),3)}
        for key,(i,side,title) in VIEWS.items():
            if n!=i:continue
            with Image.open(ROOT/f'references/panoramas/{i}_{side}.jpg') as image:assert image.size==(800,800)
            a=radians(c[3]+{'b':0,'l':-90,'r':90,'f':180}[side])
            pos=tuple(float(v) for v in c[:3])
            poses[key]=(title,pos,(pos[0]+30*cos(a),pos[1]+30*sin(a),pos[2]),18.)
        return c
    s=fit(52,[
        ('l','蓝顶南栋东南角',point(1318424886,2,.073),(150,441)),
        ('l','蓝顶南栋东北角',point(1318424886,3,.081),(493,420)),
        ('b','4 栋东北角',point(1318424866,11,.129),(522,443)),
        ('b','通达楼西侧楼体西北角',point(1318424832,1,.051),(109,426)),
        ('b','5 栋东北角',point(1318424859,-1,.079),(305,417)),
        ('b','4 栋东端南角',point(1318424866,10,.092),(404,418)),
        ('b','5 栋东端南角',point(1318424859,-3,.081),(281,422))],
        [-261,-132,1.71,-128])
    report['52']['树池中心反算_m']=ground(s,'b',628,491,.08).round(3).tolist()
    report['52']['蓝顶南栋山墙两端檐高估计_m']=[
        round(float(s[2]+(400-v)*s[2]/(project(s,'l',point(1318424886,k,0))[1]-400)),2)
        for k,v in [(2,209),(3,271)]]
    report['52']['校正说明']='山墙三层由旧全景左面判读，航拍 1_l 和湖面拼接图均有两栋较矮、相近的蓝顶。2 栋下层有商铺，3 栋有门洞。字母牌仅作原貌参照。'
    e=fit(53,[
        ('l','南侧标语柱脚',(-165.371,-84.102,.242),(297,486)),
        ('b','北侧标语柱脚',(-165.371,-76.182,.242),(445,484)),
        ('l','檐口南端',(-165.473,-92.032,3.622),(503,331)),
        ('b','檐口北端',(-165.461,-68.188,3.522),(192,326)),
        ('r','西侧屋面杆塔顶',(*MAST_XY,MAST_TOP),(111,234)),
        ('l','南侧标语柱上口',(-165.411,-84.102,3.967),(297,258)),
        ('b','北侧标语柱上口',(-165.421,-76.18,3.967),(444,262))],[-171,-80,1.71,39])
    report['53']['东直道反算树位_m']=[ground(e,f,u,v,.116).round(3).tolist() for f,u,v in [('f',320,530),('r',270,572)]]
    report['53']['校正说明']='食堂控制点按西侧底图边线及照片中的檐深、柱距估计。标语、立柱、踏步和门窗有简化。编号沿革未确定，旧照门头不能用来确定今天的食堂编号。'
    north=fit(50,[
        ('f','一教学楼门轴',(-219.773,87.66,.442),(675,411)),
        ('r','水塔顶部',(*TOWER,TOWER_RIM),(696,321)),
        ('b','北端球门', (fx,fy+length/2,.12),(254,426)),
        ('b','南端球门', (fx,fy-length/2,.12),(408,407)),
        ('b','西看台后的 1 栋东北低檐',point(1318424889,7,bs[1318424889]['height']+.658),(698,318))],
        [105,1.759,-80],1.75)
    report['50']['校正说明']='以北弯道中心外侧步道定站点，排除亭子后单独将左面亭基中心投到水平面。台基高按 0.222 米估计。'
    report['50']['反算亭心_m']=ground(north,'l',507,436,.222).round(3).tolist()
    report['50']['模型亭心_m']=PAVILION
    report['50']['模型亭基投影_px']=project(north,'l',(*PAVILION,.222)).round(2).tolist()
    (ROOT/'reports/田径场三处全景复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    return poses
if __name__=='__main__':print(align())
