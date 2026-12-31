"""Panorama 51 right face. Fit the service lobby, then read the lawn path."""
from pathlib import Path
from math import radians,sin,cos,dist
import json
import numpy as np
from align_courts import solve,project
from site_sections import SERVICE_STEPS,SERVICE_SLAB,SERVICE_ANGLE,HALL_LETTERS

ROOT=Path(__file__).resolve().parents[1]
# Left, right edges roughly midway along each visible slab, in native pixels.
EDGES=[((319,507),(395,505)),((317,519),(403,515)),((312,532),(409,529)),
       ((306,548),(416,543)),((298,570),(426,565)),((288,598),(437,593)),
       ((270,641),(453,633)),((242,710),(478,695))]

def marking():
    b=next(q for q in json.loads((ROOT/'data/buildings.json').read_text('utf8')) if q['id']==1462851202)
    p,q=np.array(b['points'][1:3])
    a=(q-p)/np.linalg.norm(q-p)
    obs=[]
    def add(label,u,d,z,x,y):
        pt=[*(p+u*a+np.array([a[1],-a[0]])*d),z]
        obs.append((label,pt,(x,y)))
    for k,u in enumerate([2.208,10.769]):
        for j in range(3):
            z=.212+j*4.003
            name=str(j+1)+'层'+('东'if k else '西')
            add(name+'上缘',u,.411,z+.718,*[[(417,429),(417,268),(417,101)],[(716,431),(716,279),(716,125)]][k][j])
            if j:add(name+'下缘',u,.411,z-.288,*[[(417,311),(417,143)],[(716,317),(716,167)]][k][j-1])
            add(name+'栏顶',u,.316,z+1.397,*[[(417,403),(417,239),(417,70)],[(716,410),(716,260),(716,103)]][k][j])
    for k,u in enumerate([.217,1.693]):
        for j,z in enumerate([.22,3.05]):
            if k==1 or j:add(['门洞西','门洞东'][k]+('上缘'if j else '脚'),u,.382,z,331 if k==0 else 391,466 if j==0 else 341)
    centre,pitch,height=HALL_LETTERS
    for j,x,y in [(0,468,291),(5,670,298)]:
        add('阳光服务大厅'[j]+'字',centre+(j-2.5)*pitch,.462,height,x,y)
    return obs

def ground(c,uv,z):
    u,v=uv
    t=radians(c[3]);a,b=cos(t),sin(t)
    f=400*(c[2]-z)/(v-400)
    r=(u-400)*f/400
    return c[:2]+np.array([f*a+r*b,f*b-r*a])

def align():
    obs=marking()
    init=np.array([-296.964,85.919,1.745,78.603])
    def residual(c):
        return np.r_[np.ravel([project(c,'b',pt)-uv for _,pt,uv in obs]),(c-init)*[8,8,40,2]]
    cam=solve(residual,init,6)
    def mean(c):
        return round(float(np.mean([dist(project(c,'b',p),q) for _,p,q in obs])),3)
    records=[]
    for label,p,uv in obs:
        records.append(dict(特征=label,位置_m=np.round(p,5).tolist(),读图_px=uv,
            投影_px=np.round(project(cam,'b',p),2).tolist()))
    w,d,h=SERVICE_SLAB
    stones=[];errs=[];prior=[]
    for i,pair in enumerate(EDGES):
        a,b=(ground(cam,q,h)for q in pair)
        mid=(a+b)*.5
        x,y=SERVICE_STEPS[i]
        xy=[[x+s*w*.5*cos(SERVICE_ANGLE),y+s*w*.5*sin(SERVICE_ANGLE),h]for s in (-1,1)]
        projected=[project(cam,'b',p)for p in xy]
        errs.extend(dist(u,v)for u,v in zip(pair,projected))
        old=(-296.323-.121*i/26,93.085-.872*i)
        prior.extend(dist(u,project(cam,'b',(old[0]+s*.7665,old[1],h)))for u,s in zip(pair,(-1,1)))
        stones.append(dict(序号=i+1,读图_px=pair,回投中心_m=mid.round(3).tolist(),回投宽_m=round(dist(a,b),3),
            建模中心_m=[x,y],两端投影_px=np.round(projected,2).tolist()))
    data={'照片':'references/panoramas/51_r.jpg','角度':'水平视角 90°，以正东为方位角零点，向北为正。',
          '说明':'按门洞、栏杆顶、廊墙边缘和厅名字位调整站点与方位。用同图可见八块石板的左右边缘回投估算中心线、宽度和步距。',
          '限制':'全景拼接、墙厚和石面高度含误差。另用同站反向 51_l 约束南段，机位下方用插值连接。总数待核。反向读数见补充方向复核。',
          '机位_XYZ_方位角':cam.tolist(),'对照点数':len(obs),'调整机位前平均像面偏差_px':mean(init),'平均像面偏差_px':mean(cam),
          '对照点':records,'石板边缘调整前平均像面差_px':round(float(np.mean(prior)),3),
          '石板边缘调整后平均像面差_px':round(float(np.mean(errs)),3),'石面宽深高_m':SERVICE_SLAB,
          '石板步距_m':round(dist(*SERVICE_STEPS[:2]),3),'南端步距_m':round(dist(*SERVICE_STEPS[-2:]),3),'估计总块数':len(SERVICE_STEPS),'汀步':stones}
    (ROOT/'reports/服务大厅与汀步复核.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    t=radians(cam[3])
    return ('博达楼东翼 · 阳光服务大厅',cam[:3].tolist(),[cam[0]+40*cos(t),cam[1]+40*sin(t),cam[2]],18.),dict(
       kind='旧全景 51 右面，按 21 处门洞、栏杆、廊墙与招牌特征拟合，汀步另按可见边缘校正')
if __name__=='__main__':print(align())
