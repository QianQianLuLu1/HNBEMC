"""校方 2025 年 11 月田径场航拍。保留原始 GPS 状态，按场线解算相机。
另在直道的不同像行回投两侧分道线、草皮边缘和南端边界。
"""
import json
from pathlib import Path
from math import sin,cos,radians
import numpy as np
from PIL import Image
from align_courts import solve
from align_gate import project,ground,SIZE
from site_sections import FOOTBALL,TRACK_INNER,TRACK_LANE,TURF_HALF,oval_geometry,PRACTICE_NETS

ROOT=Path(__file__).resolve().parents[1]
PHOTO='references/campus_photos/track.jpg'
# Crop-free coordinates on the 2000 x 1125 source. The right side of the
# outer four lanes is frequently occluded or in deep shadow.
PAINT=[(827,633,542,1297,None),(841,615,519,1311,None),
       (856,596,496,1325,None),(877,570,464,1345,1450),
       (909,530,413,1376,None),(931,502,381,1398,1519),(952,476,346,1418,1546)]
GRASS=[(803,667,1268),(827,636,1292),(841,620,1305),(856,601,1319),
       (877,577,1340),(909,538,1369),(931,512,1390),(952,485,1411)]

def controls():
    x,y,w,l=FOOTBALL
    out=[]
    def mark(k,pt,uv):out.append((k,pt,uv))
    def pair(k,d,yy,z,pts):
        for s,u in zip((-1,1),pts):mark(k+('东' if s==1 else '西'),(x+s*d,yy,z),u)
    n=y+l/2;s=y-l/2
    pair('北底线',w/2,n,.109,[(726,767),(1220,767)])
    pair('半场',w/2,y,.109,[(614,859),(1307,861)])
    pair('北门上',3.66,n,2.544,[(945,748),(1000,748)])
    pair('北门下',3.66,n,.104,[(945,766),(1000,766)])
    pair('北大禁区',20.16,n-16.5,.109,[(809,790),(1133,790)])
    pair('北小禁区',9.16,n-5.5,.109,[(905,773),(1042,774)])
    pair('南大禁区',20.16,s+16.5,.109,[(664,979),(1224,980)])
    pair('南小禁区',9.16,s+5.5,.109,[(798,1034),(1077,1035)])
    pair('南门横梁',3.66,s,2.544,[(879,1025),(1004,1026)])
    pair('中圈',9.15,y,.109,[(867,859),(1054,861)])
    mark('中圈北',(x,y+9.15,.109),(962,837))
    mark('中圈南',(x,y-9.15,.109),(960,882))
    mark('南底线',(x+9.16,s,.109),(1084,1067))
    return out

def align():
    with Image.open(ROOT/PHOTO) as im:assert im.size==SIZE
    site=json.loads((ROOT/'data/site.json').read_text('utf8'))
    x,y,outer,t,lane=oval_geometry(site['track']['points'])
    old_r=float(np.ptp(np.asarray(site['track']['points'])[:,0])/2)
    obs=controls()
    seed=[-223.20,-180.5,32.6,90.,-1.13,24.65,0.,0.,0.]
    def loss(c):
        return np.r_[[v for _,pt,uv in obs for v in project(c,pt)-uv],
                     (c-seed)*[2.,3.14,6.,7.45,6.76,7.7,7.52,582.,674.]]
    c=solve(loss,seed,6.51)
    err=[np.linalg.norm(project(c,p)-uv) for _,p,uv in obs]
    before=[np.linalg.norm(project([*seed[:3],90.0334,-2.0438,24.65,0.,0.,0.],p)-uv) for _,p,uv in obs]
    rec={'参照':PHOTO,'尺寸_px':SIZE,'GPS状态':'Invalid',
         '方法':'沿用地图中心与直道长度，以两端球门、中圈、大小禁区反算白线间距，固定几何后重新解算相机。另以直道边线的横截面核对半径，按航拍可见范围修整草坪。',
         '限制':'场线及草坪同属这张航拍，部分尺寸参照常见场地。回投值用于建模，不能视为独立测量精度或赛事场地认证。原片 GPS 无效。遮挡处不补读分道线，校外楼宇未参与相机求解。',
         '球场中心与宽长_m':FOOTBALL,'直道长度_m':round(2*t,4),'分道宽_m':TRACK_LANE,
         '白线内外半径_m':[TRACK_INNER,round(outer,4)],'草皮半宽半长_m':TURF_HALF,
         '机位_XYZ_方位_俯仰_焦距_横滚_纵移_横移':c.round(7).tolist(),
         '对照点数':len(obs),'调整机位前平均像面偏差_px':round(float(np.mean(before)),3),
         '平均像面偏差_px':round(float(np.mean(err)),3),'最大像面偏差_px':round(float(max(err)),3),
         '对照点':[dict(目标=name,位置_m=np.round(pt,4).tolist(),读图_px=uv,
                     投影_px=project(c,pt).round(2).tolist(),偏差_px=round(float(e),2)) for (name,pt,uv),e in zip(obs,err)]}
    def measure(lst,z,axis,nominal,prior=None):
        xy=ground(c,lst,z)
        dist=abs(xy[:,axis]-(x,y)[axis])
        res={'取点数':len(lst),'读图_px':lst,'地面回投_m':xy.round(3).tolist(),
             '距中轴均值_m':round(float(np.mean(dist)),3),'采用_m':round(nominal,4),
             '回投平均绝对差_m':round(float(np.mean(abs(dist-nominal))),4)}
        if prior is not None:
            res['调整前_m']=round(prior,4)
            res['调整前回投平均绝对差_m']=round(float(np.mean(abs(dist-prior))),4)
        return res
    for i,key in enumerate(('直道内缘','直道外缘')):
        sample=[(q[j],q[0]) for q in PAINT for j in (1+i,3+i) if q[j] is not None]
        rec[key]=measure(sample,.097,0,outer-(1-i)*8*lane,old_r-(1-i)*8*lane)
    rec['草皮两侧']=measure([(u,v)for v,w,e in GRASS for u in (w,e)],.102,0,TURF_HALF[0])
    rec['草皮南端']=measure([(u,1081) for u in (1085,1100,1117)],.102,1,TURF_HALF[1])
    rec['训练球门']=[{'平面中心_m':[u,v],'朝向':'西侧' if s<0 else '东侧',
                     '门柱脚投影_px':[project(c,(u,v+k*2.49,.104)).round(2).tolist() for k in (1,-1)]} for u,v,s in PRACTICE_NETS]
    (ROOT/'reports/田径场航拍复核.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),'utf8')
    x,y,z,a,b,lens,roll,sy,sx=c
    u,v=radians(a),radians(b)
    target=(x+147*cos(u)*cos(v),y+147*sin(u)*cos(v),z+147*sin(v))
    return (('田径场',c[:3].tolist(),target,lens),
           dict(roll_degrees=roll,shift_y=sy,shift_x=sx,kind='23 处球场特征和两条直道横截面估计，原始 GPS 无效，标高和场地尺寸待核'))
if __name__=='__main__':print(align())
