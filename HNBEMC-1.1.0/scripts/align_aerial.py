"""校方 1 号全景。五面共享刚体姿态，另留局部回投用于推定田赛区。
不改动按中圈估算的原始交会参数及已定位的水塔。单位为工程米和照片像素。
"""
import json
from math import cos, sin, radians, degrees, atan2
from pathlib import Path

import numpy as np
from PIL import Image
from align_courts import solve, project as flat
from align_gate import project as perspective
from site_sections import FOOTBALL, THROWS, JUMP_PIT, RUNWAY, TAKEOFF

ROOT=Path(__file__).resolve().parents[1]
VIEWS={'court_air':('b','球场与致美楼航拍'),'air_down':('d','俯看北弯道与修业大道'),
       'air_south':('l','南弯道与公寓楼群'),'air_west':('f','西门、老教学区与东湖'),
       'air_north':('r','知新楼双院与图书馆')}

def field_lines(k):
    x,y,w,h=FOOTBALL
    n,s=y+h/2,y-h/2
    if k=='d':
        pts=[('中圈',x,y,(65,475)),('西北角',x-w/2,n,(157,218)),('东北角',x+w/2,n,(339,448)),
             ('北大禁区西',x-20.16,n-16.5,(137,308)),('北大禁区东',x+20.16,n-16.5,(247,447)),
             ('北小禁区东',x+9.16,n-5.5,(254,379)),('北小禁区西',x-9.16,n-5.5,(204,317)),
             ('北底线中点',x,n,(248,333)),('北大禁区西底',x-20.16,n,(194,265)),('北大禁区东底',x+20.16,n,(302,401))]
    else:
        assert k=='l'
        pts=[('东南角',x+w/2,s,(86,775)),('西南角',x-w/2,s,(332,660)),
             ('南大禁区东',x+20.16,s+16.5,(160,794)),('南大禁区西',x-20.16,s+16.5,(319,708)),
             ('南小禁区东',x+9.16,s+5.5,(201.5,736)),('南小禁区西',x-9.16,s+5.5,(268,703)),
             ('南底线中点',x,s,(229,707)),('南大禁区东底',x+20.16,s,(150,744)),
             ('南大禁区西底',x-20.16,s,(296,675)),('南小禁区东底',x+9.16,s,(197,723)),
             ('南小禁区西底',x-9.16,s,(262,691))]
    return [(name,(u,v,.109),uv) for name,u,v,uv in pts]

def axes(c,k):
    q,p,r=map(radians,c[3:])
    f=np.array([cos(q)*cos(p),sin(q)*cos(p),sin(p)])
    rt=np.array([sin(q),-cos(q),0])
    up=np.cross(rt,f)
    t,v=rt*cos(r)+up*sin(r),up*cos(r)-rt*sin(r)
    # Image axes right, down, forward. The bottom face's lower
    # edge is the common seam with b, in reversed horizontal order.
    return {'b':(t,-v,f),'d':(-t,f,-v),'l':(-f,-v,t),
            'r':(f,-v,-t),'f':(-t,-v,-f)}[k]

def project(c,k,point):
    u,v,w=np.asarray(axes(c,k))@(np.asarray(point)-c[:3])
    assert w>0
    return 400+400*np.array([u,v])/w

def setup(c,k):
    right,_,fw=axes(c,k)
    level=np.cross(fw,[0,0,1])
    level/=np.linalg.norm(level)
    up=np.cross(level,fw)
    roll=degrees(atan2(right@up,right@level))
    return c[:3].round(8).tolist(),(c[:3]+fw*30).round(8).tolist(),round(roll,8)

def infer_apron(seed):
    rows=field_lines('l')
    def error(c):
        return np.r_[np.array([flat(c,'l',pt)-uv for _,pt,uv in rows]).ravel(),
                     (c-seed)*[.35,.35,.81,.91]]
    c=solve(error,seed,3)
    def back(uv,z=.095):
        ang=radians(c[3]-90)
        dx,d=(np.array(uv)-400)/400
        length=(c[2]-z)/d
        return c[:2]+[length*(cos(ang)+dx*sin(ang)),length*(sin(ang)-dx*cos(ang))]
    sample=[]
    for tag,coords in [('西投掷圈及弧线',[(292,657),(235,655),(230,667),(231,681)]),
                       ('东投掷圈及弧线',[(136,724),(187,675),(204,680),(211,691)]),
                       ('沙坑外缘',[(107,744),(144,728),(146,737),(106,757)]),
                       ('白色起跳板',[(157,729),(174,718),(181,715)])]:
        sample.append(dict(参照=tag,照片_px=coords,回投_m=[back(p).round(3).tolist() for p in coords]))
    # Current image: the northern board and the sector limits are obscured.
    field=json.loads((ROOT/'reports/田径场航拍复核.json').read_text('utf8'))
    cam=field['机位_XYZ_方位_俯仰_焦距_横滚_纵移_横移']
    _,centre,width=RUNWAY
    recent=[]
    for i,((x,s),uv) in enumerate(zip(TAKEOFF,[(1104,1108),(1140,1108),(1176,1108)])):
        pt=(x,centre+width*s*.5,.099)
        recent.append(dict(目标='南侧起跳板 '+str(i+1),位置_m=pt,读图_px=uv,
                    投影_px=perspective(cam,pt).round(2).tolist(),类别='近照另取，参与起跳板定位'))
    return {'说明':'1_l 南半场单独用 11 处场线作局部校正，只用于估计扇区、投掷圈与沙坑。'
               '另参考 track.jpg 下缘的三块白板及纵线约束助跑道。树冠下与画面外的西端为估算。扇区现状待核。',
            '局部机位_XYZ_方位':c.round(6).tolist(),'局部平均像面偏差_px':round(float(np.linalg.norm(error(c)[:-4].reshape(-1,2),axis=1).mean()),3),
            '采用回投面高程_m':.095,'南弯道读图':sample,'投掷圈中心_半径_两端方位':THROWS,
            '沙坑外缘_m':JUMP_PIT,'助跑道西端_中线_单道宽_m':RUNWAY,'近照取点':recent}

def roof_ties():
    """New manually read corners, distinct from the 820 matched observations.
    No control at a changed facade and no original verification mark is fitted.
    Values are roof estimates above the drawing, not ground control.
    """
    bs={b['id']:b['points'] for b in json.loads((ROOT/'data/buildings.json').read_text('utf8'))}
    for side,uid,label,h,points in (
      ('f',1462851202,'阳光服务大厅东端',12.99,[(2,(405,657)),(3,(434,645))]),
      ('f',1318424860,'实验楼浅色西顶',12.79,[(0,(517,637)),(1,(561,660)),(9,(546,620))]),
      ('f',1327434388,'二教东翼西南',16.37,[(3,(464,589))]),
      ('r',1318424858,'连窗楼低翼西端',13.818,[(1,(297,666)),(2,(327,704))]),
      ('r',1318424868,'知新楼南翼屋缘',19.09,[(1,(502,640)),(2,(610,583))]),
      ('r',1318424867,'知新楼东楼梯间',23.074,[(2,(612,565))]),
      ('r',1318424869,'知新楼内院折角',20.12,[(6,(459,587)),(10,(499,571)),(3,(503,623))])):
        for no,uv in points:
            yield (side,f'{label} · {uid}/{no}',(*bs[uid][no],h),uv)

def align():
    base=json.loads((ROOT/'reports/球场与水塔方位复核.json').read_text('utf8'))
    aerial=base['航拍拟合']
    init=np.r_[aerial['机位_XYZ_方位角'],0.,0.]
    obs=[(p['面'],p['目标'],p['位置_m'],p['读图_px']) for p in aerial['对照点']]
    for k in ('d','l'):
        obs.extend([(k,*p) for p in field_lines(k)])
    def errors(c):
        basis={k:np.asarray(axes(c,k)) for k in 'bdl'}
        uvw=np.array([basis[k]@(pt-c[:3]) for k,name,pt,uv in obs])
        return 400+400*uvw[:,:2]/uvw[:,2:]-np.asarray([row[3] for row in obs])
    def target(c):
        e=errors(c)
        return np.r_[e[:11].ravel()*np.sqrt(21/11),e[11:].ravel(),c[4:]*4]
    base_pose=solve(target,init,4)
    # A two-percent diagonal pre-fit gate separates ambiguous roof associations
    # from the nominal silhouette. Keep all candidates and both residuals.
    extra=list(roof_ties())
    limit=.02*np.hypot(800,800)
    def supplement(c):
        return np.array([project(c,k,pt)-uv for k,_,pt,uv in extra])
    prior=np.linalg.norm(supplement(base_pose),axis=1)
    accepted=prior<=limit
    def joint(c):
        return np.r_[target(c),.5*supplement(c)[accepted].ravel()]
    c=solve(joint,base_pose,4.)
    post=np.linalg.norm(supplement(c),axis=1)
    audit=[dict(目标=n,面=k,位置_m=pt,读图_px=uv,原解偏差_px=round(float(d),3),
        联合解偏差_px=round(float(e),3),参与本次解算=bool(ok))
        for (k,n,pt,uv),d,e,ok in zip(extra,prior,post,accepted)]
    before,after=[np.linalg.norm(errors(p),axis=1) for p in (init,c)]
    def stats(u):
        return {name:round(float(v.mean()),3) for name,v in (
            ('11个中圈',u[:11]),('10个北半场标线点',u[11:21]),('11个南半场标线点',u[21:]),('全部32点',u))}
    assert len(obs)==32 and after.mean()<6 and after.mean()<before.mean()
    tower=base['水塔']
    checks=[('b','水塔上沿',tower['模型_XYZ_m'],tower['读图_塔沿中点_px']['1_b'])]
    records=[dict(面=k,目标=name,位置_m=pt,读图_px=uv,投影_px=project(c,k,pt).round(2).tolist(),
                  类别='联合拟合' if i<len(obs) else '未参与本次拟合，塔位取自此前交会')
             for i,(k,name,pt,uv) in enumerate(obs+checks)]
    report={'依据':'校方旧全景 1 的 5 个立方体面。以 11 个篮球场中圈、21 个足球场线点和另外读出的西北侧屋面特征联合解算 6 个参数，固定各面正交、共点，视角均为 90°。'
                  '两组目标平方残差初始总权重相同，俯仰、滚转每度约束 4 像素，采用稳健损失。',
            '补测方法':'先重算原 32 点解，再用屋面转角补足另两面的方向约束。按原解筛出偏差在画面对角线 2% 内的候选，檐角残差按场线的一半参与稳健解算。阈值只用于此项目。补测点不计入 820 点版间对照或留出检验。',
            '场线解平均偏差_px':stats(np.linalg.norm(errors(base_pose),axis=1)),
            '屋面补测':audit,'补测采用数':int(accepted.sum()),'补测总数':len(extra),
            '限制':'旧图拼接与底图地物均有误差。调整前后使用同一组读数。水塔只用于对照，其位置也曾参照该图。'
                  '北弯道题词碑及南弯道分别另用局部解，不能将局部偏差视为整张图的误差。',
            '机位_XYZ_方位_俯仰_横滚':c.round(8).tolist(),'原水平机位平均偏差_px':stats(before),
            '联合解平均偏差_px':stats(after),'对照点':records,'田赛区':infer_apron(init[:4])}
    (ROOT/'reports/五向航拍与南弯道复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    out={}
    for key,(k,title) in VIEWS.items():
        path='references/panoramas/1_'+k+'.jpg'
        with Image.open(ROOT/path) as im:assert im.size==(800,800)
        pos,target,roll=setup(c,k)
        out[key]=((title,pos,target,18.),dict(path=path,roll_degrees=roll,
            kind='校方旧全景 1，五面同站，按中圈、足球场线与另外读取的建筑屋面特征联合估计姿态'))
    print('Panorama 1',stats(before),stats(after))
    return out

if __name__=='__main__':align()
