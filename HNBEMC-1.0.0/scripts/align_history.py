"""田径场北弯道题词碑的两种相对参照。远处树冠遮挡，位置仍为估计。"""
import json
from pathlib import Path
from math import radians,cos,sin
from align_courts import solve,project
from align_lida import back,view
from site_sections import FOOTBALL,HISTORY_PANEL,HISTORY_XY
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
SIZE=(2000,1500)

def align():
    x,y,w,h=FOOTBALL
    n=y+h/2
    cube=json.loads((ROOT/'reports/球场与水塔方位复核.json').read_text('utf8'))
    guess=np.array(cube['航拍拟合']['机位_XYZ_方位角'])
    # Local solution is only used to estimate the marker. Saved cameras
    # share the tilted station fitted in align_aerial.
    from align_aerial import field_lines
    pts=[(p[:2],uv) for name,p,uv in field_lines('d')]
    def down(c):
        return np.r_[[v for t,uv in pts for v in project(c,'d',(*t,.109))-uv],(c-guess)*[.43,.43,.95,1.07]]
    f=solve(down,guess,3)
    rec={'照片':'references/campus_photos/motto.jpg','旧俯视面':'references/panoramas/1_d.jpg',
         '方法':'旧全景下视面以球场十个标线点做局部方向校正，观察红色台地和疑似瓦檐。正面照片按灰石面板及接缝估算机位，展平后分别取红字轮廓。',
         '限制':'近照底边和瓦顶左端有遮挡，板宽、标高取建模估值。俯视面局部解与篮球场全景解有偏差。拟合仅检查同一画面的一致性，不能当作独立实测。',
         '俯视面局部机位_XYZ_方位':f.round(6).tolist(),'控制点数':len(pts),
         '俯视面平均像面差_px':round(float(np.mean(np.linalg.norm(down(f)[:20].reshape(-1,2),axis=1))),3),
         '推测平面中心_m':HISTORY_XY,'板宽高_m':HISTORY_PANEL[:2]}
    for key,uv,h in [('前沿',[(372,218),(398,252)],.38),('红色铺装后缘',[(379,218),(398,240)],.487),
                 ('树下可见檐缘',[(393,218),(395,223),(399,228)],4.63)]:
        rec[key]=[dict(目读_px=p,估计高程_m=h,回投_m=np.round(back(f,p,h),3).tolist())for p in uv]
    x,y=HISTORY_XY
    w,h,z,d=HISTORY_PANEL
    obs=[]
    for dz,points in [(h/2,[(451,496),(1678,501)]),(.913,[(454,627),(1683,622)]),
                      (-.567,[(454,932),(1688,922)])]:
        for s,uv in zip((-1,1),points):obs.append(((x+s*w/2,y-d,z+dz),uv))
    seed=np.array([x-.318,y-8.311,1.726,90.,3.4,28.1,0.,0.])
    def residual(cam):
        return np.r_[[v for pt,uv in obs for v in view(cam,pt,SIZE)-uv],(cam-seed)*[1.2,1.1,7.,1.4,3.5,.86,4.5,591]]
    c=solve(residual,seed,6.36)
    rec['正面机位_XYZ_方位_俯仰_焦距_横滚_纵移']=c.round(7).tolist()
    rec['正面读数']=[dict(目读_px=p,控制点_m=q,投影_px=view(c,q,SIZE).round(2).tolist()) for q,p in obs]
    rec['正面平均像面差_px']=round(float(np.mean([np.linalg.norm(view(c,q,SIZE)-p) for q,p in obs])),3)
    (ROOT/'reports/北弯道题词碑复核.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),'utf8')
    x,y,z,a,b,lens,roll,sy=c
    u,v=radians(a),radians(b)
    target=(x+10*cos(u)*cos(v),y+10*sin(u)*cos(v),z+10*sin(v))
    return (('北弯道 · 王首道题词碑',c[:3].tolist(),target,lens),
            dict(roll_degrees=roll,shift_y=sy,kind='按校史地标照片的石板接缝和旧全景 1 下视面估计，位置、碑后细部及台基待核'))
if __name__=='__main__':print(align())
