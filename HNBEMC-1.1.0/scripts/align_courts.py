"""Orient two separate cube panoramas and intersect the rays to the tower rim.
All observations are manual readings on the school's 800 px cube faces.
The tower is excluded from both pose solutions.
"""
import json,sys
from pathlib import Path
from math import cos,sin,radians
from site_sections import SPORT_FLOOR,TOWER,TOWER_RIM,BASKET_L,BOARD_SETBACK,RIM_SETBACK
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
from PIL import Image

def solve(fun,initial,scale):
    p=np.array(initial,float)
    for j in range(50):
        e=fun(p)
        jac=np.column_stack([(fun(p+t*1.e-5)-e)*1.e5 for t in np.eye(len(p))])
        w=(1+(e/scale)**2)**(-.25)
        dp=np.linalg.lstsq(jac*w[:,None],e*w,rcond=None)[0]
        p-=dp
        if np.linalg.norm(dp)<1.e-8:break
    return p

def project(c,side,pt):
    x,y,z,yaw=c
    th=radians(yaw+{'b':0,'l':-90,'f':180,'r':90,'d':0}[side])
    dx,dy,dz=np.asarray(pt)-c[:3]
    a=dx*cos(th)+dy*sin(th)
    b=dx*sin(th)-dy*cos(th)
    if side=='d':return 400+400*np.array([-b,a])/(-dz)
    assert a>0
    return 400+400*np.array([b,-dz])/a

def align():
    features=json.loads((ROOT/'data/campus.geojson').read_text('utf8'))['features']
    centre={}
    for f in features:
        if f['properties'].get('sport')!='basketball':continue
        p=np.asarray(f['geometry']['coordinates'][0])
        centre[f['properties']['id']]=(p.max(0)+p.min(0))/2
    assert len(centre)==11
    def match(n,views,initial,scale):
        for k in {r[0] for r in views}:
            with Image.open(ROOT/f'references/panoramas/{n}_{k}.jpg') as im:assert im.size==(800,800)
        def diff(c):
            return np.array([project(c,k,pt)-uv for k,_,pt,uv in views])
        def fun(c):
            e=diff(c).ravel()
            return np.r_[e,(c[2]-SPORT_FLOOR-1.65)*25] if n==46 else e
        cam=solve(fun,initial,scale)
        error=np.linalg.norm(diff(cam),axis=1)
        rec={'全景编号':n,'机位_XYZ_方位角':cam.round(5).tolist(),
             '平均像面偏差_px':round(float(error.mean()),3),'对照点数':len(views),
             '对照点':[dict(面=k,目标=str(i),位置_m=np.round(pt,4).tolist(),读图_px=uv,
             投影_px=project(cam,k,pt).round(2).tolist())for k,i,pt,uv in views]}
        return cam,rec
    sky=[]
    for k,ids,uvs in [
       ('d',[395670324,1318424891,1318424890,395670323,1318424880],[(470,549),(520,611),(568,672),(679,727),(722,783)]),
       ('b',[1318424878,1318424879,1318424876,1318424877,1318424874,1318424875],[(221,740),(234,786),(322,686),(349,719),(399,649),(433,676)])]:
        for i,uv in zip(ids,uvs):sky.append((k,str(i)+' 中圈',(*centre[i],SPORT_FLOOR),uv))
    land=[]
    for k,i,s,b,r in [('b',395670323,1,(99,343),(103,357)),('b',1318424880,1,(359,373),(364,380)),
        ('l',395670323,-1,(314,348),(309,361)),('l',1318424879,1,(384,366),(388,373)),
        ('l',1318424880,-1,(38,369),(36,376)),('l',1318424878,1,(153,373),(157,381))]:
        x,y=centre[i]
        for title,dt,h,uv in [('篮板',1.19,3.48,b),('篮圈',1.58,3.05,r)]:
            land.append((k,str(i)+' '+title,(x,y+s*(13.8-dt),SPORT_FLOOR+h),uv))
    land.append(('b','395670323 中圈',(*centre[395670323],SPORT_FLOOR),(515,472)))
    a,ra=match(1,sky,[-174,62,94,-51],3)
    g,rg=match(46,land,[-98,23,SPORT_FLOOR+1.65,16],6)
    # Keep the original camera centre and bearings. Reproject the new
    # boards and rims, independently of the service lines and drainage.
    rg['初始尺寸拟合平均差_px']=rg['平均像面偏差_px']
    for rec in rg['对照点']:
        tag=rec['目标'].split()[1]
        if tag=='中圈':continue
        pt=rec['位置_m']
        cy=centre[int(rec['目标'].split()[0])][1]
        off=BOARD_SETBACK if tag=='篮板' else RIM_SETBACK
        pt[1]=round(float(cy+np.sign(pt[1]-cy)*(BASKET_L*.5-off)),5)
        rec['投影_px']=project(g,rec['面'],pt).round(2).tolist()
    rg['平均像面偏差_px']=round(float(np.mean([np.linalg.norm(project(g,rec['面'],rec['位置_m'])-rec['读图_px'])
                                                 for rec in rg['对照点']])),3)
    rg['说明']='在 1.0.0 原尺寸上求出共用机位并保持不变。用更新的长场尺寸回投篮板与篮圈，未使用羽毛球和排水沟留出点。'
    assert ra['平均像面偏差_px']<7 and rg['平均像面偏差_px']<15
    def err(pt):
        return np.r_[project(a,'b',pt)-[322,546],.45*(project(g,'l',pt)-[325,244])]
    fit=solve(err,[-45,-51,34],30)
    target=(*TOWER,TOWER_RIM)
    info={'参考资料':'校方旧全景 1 的下、后视面和 46 的左、后视面。图像均为 800 像素正方形。'
              '以地面圈心、篮板与篮圈估算两个不同机位，按 90° 水平视角分别拟合。两次机位估计均未使用水塔。'
              '表中方位对应全景 b 面，东为 0°，向北为正。',
          '航拍拟合':ra,'球场拟合':rg,
          '水塔':{'读图_塔沿中点_px':{'1_b':[322,546],'46_l':[325,244]},
               '方法':'拟合后交会，近景有局部拼接畸变且塔在远处，近景像面残差系数取 0.45。'
                     '选用倒锥形水箱上沿为同一处地物，高度为该处距工程零面的高度。',
               '交会_XYZ_m':fit.round(3).tolist(),'模型_XYZ_m':list(target),
               '模型投影_px':{'1_b':project(a,'b',target).round(2).tolist(),
                                '46_l':project(g,'l',target).round(2).tolist()}},
          '场地估计':{'基面_m':SPORT_FLOOR,'依据':'全景 46_r 有连续低石阶，工程零面上方 0.043 米处至球场按四级估计。'
                      '本校图集「篮球场」中的连排看台与明确标注马坡岭的校内活动照相似，未将其用于东湖场地。'},
          '补充依据':['https://jyw.hnbemc.edu.cn/channel/2135/2026/0617/detail-71535.html',
                 'https://jm.hnbemc.edu.cn/channel/1286/2021/1104/detail-51280.html',
                 'https://dky.hnbemc.edu.cn/channel/172/2023/1018/detail-58817.html',
                 'https://cl.hnbemc.edu.cn/channel/622/2026/1209/detail-73292.html'],
          '限制':'场地以底图外接矩形中心近似，东侧八片在原图斑内按 15 × 28 m 估计，西侧三片保留短场。活动篮架与场地线位可能移动。原图存在拼接误差，球场标高和水塔位置均为照片推定，不能换算成实测精度。'}
    (ROOT/'reports/球场与水塔方位复核.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print('Court poses',a.round(4),g.round(4),'tower',fit.round(2))
    def pose(c,k,title):
        d=radians(c[3]+{'b':0,'l':-90,'r':90,'f':180}[k])
        return (title,c[:3].round(6).tolist(),(c[:3]+[30*cos(d),30*sin(d),0]).round(6).tolist(),18.)
    return {'court':pose(g,'l','篮球场与水塔'),'court_north':pose(g,'b','篮球场北侧与致美楼'),
            'court_cross':pose(g,'r','球场排水沟与石阶'),'court_lines':pose(g,'f','西侧球场 · 羽毛球场与长直道')}
if __name__=='__main__':align()

