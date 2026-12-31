"""Orient campus panorama 43 against two alternative building footprints.

The panorama is a set of 800 px square cube faces. Only horizontal bearings
are used. Facade width comes from the local drawing and the door is assumed
centred. The library points are withheld for the first comparison.
"""
from pathlib import Path
import sys,json,math
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
from math import atan2,atan,radians,degrees,tan,cos,sin,hypot
from PIL import Image

def bearing(point,cam):
    x,y,yaw=cam
    return degrees(atan2(point[0]-x,point[1]-y))-yaw

def residual(cam,obs):
    return np.array([(bearing(xy,cam)-face-degrees(atan((u-400)/400))+180)%360-180
                     for xy,face,u in obs])

def fit(start,obs):
    cam=np.array(start,dtype=float)
    for i in range(35):
        err=residual(cam,obs)
        jac=np.column_stack([(residual(cam+delta*.0001,obs)-err)/.0001 for delta in np.eye(3)])
        step=np.linalg.lstsq(jac,err,rcond=None)[0];cam-=step
        if np.linalg.norm(step)<1e-7:break
    if not np.all(np.isfinite(cam)):raise ValueError('invalid camera')
    return cam

def project(pt,face,cam):
    t=radians(bearing(pt,cam)-face)
    return round(400+400*tan(t),2) if cos(t)>0 else None

def align():
    for name in ('43_f','43_l','43_b'):
        with Image.open(ROOT/('references/panoramas/'+name+'.jpg')) as im:assert im.size==(800,800)
    items={b['id']:b for b in json.loads((ROOT/'data/buildings.json').read_text('utf8'))}
    lib=items[18092056]['points']
    # Four outer/inner returns of the two projecting towers on the north wall.
    north=[(xy,0,u) for xy,u in zip(sorted(sorted(lib,key=lambda p:-p[1])[:4],reverse=True),(108,187,306,357))]
    results=[];fit_data=[]
    for id in (1318426232,1318426240):
        raw=items[id]['points']
        corners=[raw[i] for i in ((0,1,3,4) if id==1318426232 else (0,1,2,3))]
        for p,q in zip(corners,corners[1:]+corners[:1]):
            # OSM rings are counterclockwise. The outside is on the right.
            mid=np.mean([p,q],axis=0)
            dx,dy=np.subtract(q,p)
            start=mid+.7*np.array([dy,-dx])
            az=(degrees(atan2(*(mid-start)))+128)%360
            obs=[(p,-180,507),(q,-90,391),(mid,-90,79)]
            C=fit([*start,az],obs)
            error=residual(C,north)
            side='西' if dy<-abs(dx) else '东' if dy>abs(dx) else '南' if dx>0 else '北'
            results.append({'轮廓':id,'假定入口':side,'拟合相机_XY及正面方位角':C.round(4).tolist(),
                '图书馆四角水平残差_度':error.round(3).tolist(),
                '四角平均绝对残差_度':float(round(np.abs(error).mean(),4))})
            fit_data.append((C,obs))
    idx=min(range(len(results)),key=lambda i:results[i]['四角平均绝对残差_度'])
    best=results[idx]
    assert best['轮廓']==1318426240 and best['假定入口']=='西' and best['四角平均绝对残差_度']<1.0,best
    C,observ=fit_data[idx]
    six=north+observ[:2]
    final=fit(C,six)
    names=['图书馆东北外角','图书馆东北内角','图书馆西北内角','图书馆西北外角','入口楼左端','入口楼右端','入口中轴（复核）']
    data=[]
    for (pt,f,u),err,title in zip(north+observ,residual(final,north+observ),names):
        data.append({'标志':title,'XY_m':list(pt),'全景面':{0:'43_f',-90:'43_l',-180:'43_b'}[f],
                     '读图横坐标_px':u,'投影横坐标_px':project(pt,f,final),'水平残差_度':round(float(err),4)})
    assert max(abs(d['水平残差_度'])for d in data)<1
    result={'来源':'校方 https://www.hnbemc.edu.cn/vr/ 旧全景 scene43，场景标题为时新楼。'
                 '图书馆取 OSM 关系 18092056 北侧两个凸部。坐标为工程局部米制坐标。',
       '方法':'800 像素正方形立方体面，水平视角假设为 90°。逐面读取窗墙转角。'
               '先用入口两端和居中门厅拟合平面相机，再以图书馆四角独立比较东北组团内两栋候选楼的四种入口方向。'
               '最后将入口两端与图书馆四角联合拟合，入口中轴单独复核。正面方位角自北顺时针。',
       '入口朝向假设比较':results,'最吻合的候选':best,'六点联合拟合_XY及方位角':final.round(6).tolist(),
       '对照':data,'限制':'未取得实测控制点。旧全景拼接、地物变化、门厅是否居中、墙体挑檐和地图轮廓都会引入偏差。'
               '比较限于两栋候选楼，不能单独确认现行楼名。楼高、立面转折、入口位置和铺装为视觉估计。'}
    (ROOT/'reports/时新楼方位复核.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('Panorama 43',best,final)
    return final.tolist()

if __name__=='__main__':align()
