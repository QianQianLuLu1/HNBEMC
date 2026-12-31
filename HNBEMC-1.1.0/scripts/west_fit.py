"""West gate calibration using the existing source photographs, in metres.
The axis and the two campus stations stay fixed. The four back-face
checks, the original check/verify rows and both aerials are never fitted.
"""
from pathlib import Path
import math,json
import numpy as np
from align_courts import project,solve
from projection_audit import expected
from gate_stations import (MAP_GATE,ANG,world,SCALE,RISE,FACE_Y,INNER_Y,LIFT,back_points,GROUND)
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads((ROOT/path).read_text('utf8'))

# x,y,z before the gate transform. The sill belongs to the small pair
# of dark panes on the inside. The outside full-length strip differs.
INTERIOR=[
 ('54','内侧窗台中点',(-356.007,53.98,1.18),(141,405)),
 ('54','内侧镜面上缘中点',(-356.007,53.98,7.568),(141,334)),
 ('54','南墙东南端檐底',(-356.1275,51.003,5.173),(114,361)),
 ('54','南侧细柱轴脚',(-356.461,60.3,GROUND),(226,420)),
 ('54','南侧细柱上端',(-356.461,60.3,5.166),(226,361)),
 ('54','北侧细柱轴脚',(-356.461,68.57,GROUND),(337,421)),
 ('54','北侧细柱上端',(-356.461,68.57,5.166),(338,360)),
 ('55','西门背面北角',(-356.024,75.67,7.686),(231,357))]
AERIAL=[('1','门楣东南',(-356.025,50.79,7.685),(177,622)),
 ('1','门楣东北',(-356.025,75.67,7.685),(252,602)),
 ('lake','门楣西南',(-359.275,50.79,7.685),(603,500)),
 ('lake','门楣西北',(-359.275,75.67,7.685),(569,482))]

def solve_gate(locals56,current,poses):
    old=read('data/v100_poses.json')
    assert np.allclose(read('data/site.json')['west_gate'],MAP_GATE,rtol=0,atol=.00001)
    assert poses['guang_look']['pos']==old['guang_look']['pos']
    matrix=np.array(next(q for q in read('assets/v100/机位.json') if q['key']=='54_f')['matrix'])
    old56=old['gate_crest']
    dx,dy,dz=np.subtract(old56['target'],old56['pos'])
    previous=np.r_[old56['pos'],math.degrees(math.atan2(dy,dx))]
    fit56=[r for r in locals56 if r[4]=='fit']
    assert len(fit56)==13
    def pixel(side,pt,c):
        if side=='54':
            x,y,z=matrix[:3,:3].T@(np.asarray(pt)-matrix[:3,3])
            assert z<0
            return np.array((400-400*x/z,400+400*y/z))
        if side=='55':return np.array(expected(old['guang_look'],pt))
        if side in ('1','lake'):return np.array(expected(poses['air_west' if side=='1' else 'lake'],pt))
        return project(c[:4],side,pt)
    def place(r,q):
        side,name,(x,y,z)=r[:3]
        if '徽' in name:z+=q[5]
        if '装饰带' in name:y+=q[6]
        if name in ('内侧窗台中点','内侧镜面上缘中点'):y+=q[7]
        return world((x,y,z),q[4])
    def errors(rows,q):
        return np.array([pixel(r[0],place(r,q),q)-r[3]for r in rows]).ravel()
    def residual(q):
        return np.r_[(q[4]-1.)*45,(q[2]-1.70)*21,q[5]*5,q[6]*6,q[7]*3,
            errors(fit56,q),errors(INTERIOR[:7],q)/3.,errors(INTERIOR[7:],q)]
    q=solve(residual,np.r_[previous,1.,0.,0.,0.],6.)
    # No lamp observation participates in the solution above.
    offsets=[]
    for r in locals56:
        if r[4]!='detail' or '灯具' not in r[1]:continue
        x,y,z=place(r,q)
        v=pixel(r[0],(x,y,z),q)[1]
        slope=v-pixel(r[0],(x,y,z+1),q)[1]
        offsets.append((v-r[3][1])/slope)
    lift=float(np.median(offsets))
    assert len(offsets)==6
    values=np.r_[q[4:],lift]
    assert np.max(abs(values-[SCALE,RISE,FACE_Y-53.98,INNER_Y-53.98,LIFT]))<.00001,values
    def rows_report(rows):
        result=[]
        for r,p0,p in rows:
            k,name,_,uv=r[:4]
            v0=pixel(k,p0,previous)
            v=pixel(k,p,q)
            result.append({'画面':{'54':'54_f','55':'55_l','1':'1_f','lake':'lake.jpg'}.get(k,'56_'+k),
                '目标':name,'读图_px':uv,'本版测标_m':np.round(p,6).tolist(),
                '原投影_px':v0.round(3).tolist(),'本版投影_px':v.round(3).tolist(),
                '原差_px':round(math.dist(v0,uv),4),'本版差_px':round(math.dist(v,uv),4)})
        def avg(k):return round(sum(r[k]for r in result)/len(result),4)
        return {'读数':len(result),'原均差_px':avg('原差_px'),'本版均差_px':avg('本版差_px'),'明细':result}
    groups={}
    for tag in ('fit','check','detail'):
        items=[]
        for r,t in zip(locals56,current,strict=True):
            if r[4]!=tag:continue
            assert r[:2]==t[:2] and r[3:]==t[3:]
            if tag=='fit':assert math.dist(place(r,q),t[2])<.0001
            items.append((r,r[2],t[2]))
        groups['56_'+tag]=rows_report(items)
    for key,items in [('54_建模',INTERIOR[:7]),('55_北角',INTERIOR[7:]),('1_航拍核对',AERIAL[:2]),
                         ('东湖航拍核对',AERIAL[2:]),('55_下缘核对',[('55','北端下缘',(-356.024,75.67,5.315),(231,376))])]:
        groups[key]=rows_report([(r,r[2],place(r,q))for r in items])
    groups['54_背面核对']=rows_report([(('54',name,None,uv),prior,now)for name,uv,now,prior in back_points()])
    result={'OSM门线编号':1318424843,'三个节点_m':MAP_GATE,'绕竖轴角度':math.degrees(ANG),
        '门楼平面倍率':SCALE,'门楣主体跨度_m':round(SCALE*(75.67-50.79),4),
        '双柱轴距_m':round(SCALE*(68.57-60.3),4),'徽墙顶口与徽心上移_m':RISE,
        '外饰带、内窗相对原中线_m':[round(FACE_Y-53.98,6),round(INNER_Y-53.98,6)],
        '灯心竖向改正候选_m':np.round(offsets,5).tolist(),'六盏统一改正_m':LIFT,
        '西门外侧机位_XYZ与b面东起逆时针角':q[:4].round(9).tolist(),
        '方法':'取门线中点节点和首尾弦方向固定门轴。56 两面同站，水平视角 90°。'
               '保持 54、55 原机位，56 的 13 个 fit、54 新读 7 点（分量权重 1/3）和 55 原北角共同约束平面倍率、徽墙、两面不同饰带及 56 机位。'
               '用弱先验限制尺度和视高，灯心在解算后取六条 detail 竖向差的中位数。'
               '54 补充四点、check、verify 和航拍端点均未输入该解算。',
        '原差口径':'56 原差用第一次细化斜顶后的中间模型和 1.0.0 机位。54 补充四点用 1.0.0 模型。'
                 '54 新读、55 及航拍原差按门楼局部坐标变换前的位置计算，航拍始终用本版机位。版本净对比见版本精度逐点.csv。',
        '限制':'同一旧全景的其他面与航拍只能交叉核对。拍摄年份、拼接畸变与标记同名性有不确定性。'
               '未用历史店铺、电线、广告牌推定现状。门楼高度、进深、伸缩门与门房仍须测量。','分组':groups}
    (ROOT/'reports/西门多向复核.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),'utf8')
    return q[:4]
