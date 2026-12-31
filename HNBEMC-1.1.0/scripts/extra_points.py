"""Separate readbacks on remaining cube faces. No original reading is replaced."""
from pathlib import Path
import math,json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.deps' if (Path(__file__).resolve().parents[1]/'.deps').exists() else Path(__file__).resolve().parents[2]/'.deps'))
import numpy as np
from supplement import records
ROOT=Path(__file__).resolve().parents[1]
def axes(p,turn=0):
    pos=np.array(p['pos'])
    f=np.array(p['target'])-pos
    f=f/np.linalg.norm(f)
    r=np.cross(f,[0,0,1])
    r/=np.linalg.norm(r)
    u=np.cross(r,f)
    t=math.radians(p.get('roll_degrees',0.))
    r,u=r*math.cos(t)+u*math.sin(t),u*math.cos(t)-r*math.sin(t)
    for _ in range(turn%4):f,r=r,-f
    return pos,np.array([r,u,f])
class View:
    def __init__(self,key):
        poses=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
        item=next(q for q in records()if q['key']==key)
        self.pos,self.m=axes(poses[item['station']],item['turn'])
    def at(self,v):
        x,y,d=self.m@(np.array(v)-self.pos)
        if d<=0:return (-10000,-10000)
        return 400+400*x/d,400-400*y/d
    def ground(self,u,v,z):
        ray=np.array([(u-400)/400,(400-v)/400,1])@self.m
        assert (z-self.pos[2])*ray[2]>0
        return self.pos+((z-self.pos[2])/ray[2])*ray

from projection_audit import expected
import csv,statistics
def load(f):return json.loads((ROOT/f).read_text('utf8'))
def targets():
    from approach_plan import READOUT,ACADEMICS,GLOBE_Z,BEDS,board
    from site_sections import SERVICE_STEPS,SERVICE_SLAB,SERVICE_GRADE,front_step,GUANG_PORCH
    from gate_stations import back_points
    from fieldwork import Wall,records as buildings
    import service_detail as hall
    # Each item is (direction, landmark, observed pixels, new XYZ, old XYZ if
    # comparable, purpose). Never treat the absence of a counterpart as 0 px.
    for r in load('reports/西侧草坪与低翼.json')['照片补读']:
        yield r['面'],r['标志'],r['读数_px'],r['构建坐标_m'],None,'低翼与草坪建模'
    for i,(k,tree,base,cap,feet) in enumerate((
            ('49_b',(278,569),(46,555),(40,173),[(236,514),(149,487),(90,470)]),
            ('49_f',(262,535),(528,512),(524,245),[(377,512),(442,476),(477,458)]))):
        tag='一教前坪建模'
        yield k,'近树根部',tree,(*ACADEMICS[i],.09),None if i==0 else (-215.51,77.26,0.),tag
        yield k,'三球灯底座中心',base,(*READOUT[i],.072),None,tag
        yield k,'三球灯上球中心',cap,(*READOUT[i],GLOBE_Z),None,tag
        for j,xy in enumerate(feet):
            yield k,'展板第%d柱脚'%(j+1),xy,(*board(i,j*.5),.072),None,tag
    for i,(k,a,b,aa,bb) in enumerate((('54_f',(190,545),(482,555),(189,519),(482,528)),
                                       ('54_b',(788,586),(419,568),(789,550),(419,537)))):
        x,y,w,d=BEDS[i]
        xs=x+(.5 if not i else -.5)*w
        for n,s,uv,top in [('南',-1,a,aa),('北',1,b,bb)]:
            yz=y+s*d*.5
            for p,z,label in [(uv,.072,'底'),(top,.296,'顶')]:
                yield k,'花池近边'+n+'角'+label,p,(xs,yz,z),None,'前坪树池建模'
    for i,(x,y) in enumerate(((355,696),(356,629),(357,587),(358,557),(360,536),(360,519),
                              (360,506),(361,495),(361,487),(361,480),(362,474),(362,470)),15):
        yield '51_l','反向汀步中心 %d（从门廊数）'%(i+1),(x,y),(*SERVICE_STEPS[i],SERVICE_SLAB[2]),(
              *front_step(i),SERVICE_SLAB[2]),'反向汀步校正，序号估计'
    for i,(u,v) in enumerate([(295,436),(350,435),(417,434),(473,435)]):
        yield '51_f','宣传栏立柱下端 '+str(i+1),(u,v),(hall.BOARD_X,hall.BOARDS[i//2][i%2],.072),(
            (-309.877 if i<2 else -309.91),(85.672 if i<2 else 91.512)+1.796*(2*(i%2)-1),.023),'宣传栏建模'
    for i,(x,y,h,k) in enumerate(hall.TREES):
        yield ['51_f','51_b'][i],'草坪乔木根部',[(180,457),(580,456)][i],(x,y,SERVICE_GRADE),None,'草坪建模，未确认单株身份'
    for i,(x,y,h)in enumerate(hall.FACADE_TREES):
        yield '51_f','墙侧小树根部 '+str(i+1),[(512,448),(617,466),(733,499)][i],(x,y,SERVICE_GRADE),None,'草坪建模'
    for side,bt,tp in [(0,(135,468),(136,394)),(1,(96,469),(97,395))]:
        for upper,uv in enumerate((bt,tp)):
            p=(hall.CASE_X,hall.CASE_Y+hall.CASE_DEPTH*side,hall.CASE_HEIGHT if upper else SERVICE_GRADE)
            q=(-285.193,91.11+.754*side,1.7905 if upper else .0585)
            yield '51_b','近箱体'+('北' if side else '南')+('上角' if upper else '下角'),uv,p,q,'箱体建模'
    # Additional readings on the unadjusted 54 station. Account for the
    # full depth of the gate: this is the reverse (east) face.
    for n,uv,w,p in back_points():
        yield '54_f',n,uv,w,p,'补充检查，西门背面'
    g=Wall(buildings()[677620789],-1)
    u,w,d,h=GUANG_PORCH
    for n,uv,p in [('致广西侧檐顶',(548,272),g(g.L,.2,21.17)),
                   ('致广西侧三层腰线',(548,335),g(g.L,.04,11.392)),
                   ('致广雨棚左端',(360,371),g(u-w,d+.09,h)),
                   ('致广雨棚右端',(433,371),g(u+w,d+.09,h))]:
        yield '54_l',n,uv,p,p,'补充检查，致广对侧'

def extra_main():
    from roofline import WEST,EAST
    for side,x,items in [('west',68.86-.044,WEST),('east',118.974+.044,EAST)]:
        for n,(y,z,w,h,t,u,v) in enumerate(items,1):
            yield 'library_'+side,'屋面板件顶边中心 '+str(n),(u,v),(x,y,z),None,'图书馆檐口建模'
    g=load('reports/东广场银杏复核.json')
    for i,r in enumerate(g['读数']):
        yield 'library_east',r['排']+'树根 '+str(r['列']),r['读图_px'],(*r['新XY_m'],g['树池中心高程_m']),(
            *r['旧XY_m'],g['树池中心高程_m']),'银杏阵列建模'
    lookup={Path(v['path']).stem:k for k,v in load('data/photo_poses.json').items()}
    for r in load('reports/五向航拍与南弯道复核.json')['屋面补测']:
        yield lookup['1_'+r['面']],r['目标'],r['读图_px'],r['位置_m'],r['位置_m'],(
            '航拍屋面低权重约束' if r['参与本次解算']else '航拍屋面排除，仍报告')
def run(save=True):
    old,new=load('data/v100_poses.json'),load('data/photo_poses.json')
    oviews={q['key']:q for q in load('assets/v100/机位.json')}
    curr={q['key']:q for q in load('reports/补充视角/机位.json')}
    assert set(curr)==set(oviews)=={s['key']for s in records()} and len(curr)==17
    delta=max(float(np.abs(np.array(curr[k]['matrix'])-oviews[k]['matrix']).max())for k in curr)
    assert delta<.0001,delta
    def project(k,v,prior=False):
        if k not in curr:
            return expected((old if prior else new)[k],v)
        m=np.array((oviews if prior else curr)[k]['matrix'])
        x,y,z=(m[:3,:3].T@(np.asarray(v)-m[:3,3]))
        assert z<0
        uv=(400-400*x/z,400+400*y/z)
        assert math.dist(uv,View(k).at(v))<.01,(k,v,uv)
        return uv
    rows=[]
    def vec(seq):return json.dumps([round(float(v),5)for v in seq],ensure_ascii=False)
    for k,name,read,p,q,tag in [*targets(),*extra_main()]:
        path=(curr if k in curr else new)[k]['path']
        size=[800,800] if k in curr else new[k]['size']
        assert all(0<=v<w for v,w in zip(read,size)),(read,size)
        xy=project(k,p);diff=math.dist(xy,read)
        xy0=project(k,q,True)if q is not None else None
        diff0=math.dist(xy0,read) if xy0 is not None else None
        rows.append({'序号':len(rows)+1,'方向':k,'标志':name,'类别':tag,'原图':path,'幅面':vec(size),
            '读图_px':vec(read),'前版XYZ_m':vec(q)if q is not None else '','本版XYZ_m':vec(p),
            '前版投影_px':vec(xy0)if xy0 is not None else '','本版投影_px':vec(xy),
            '前版偏差_px':round(diff0,4)if diff0 is not None else '',
            '本版偏差_px':round(diff,4),'减少_px':round(diff0-diff,4)if diff0 is not None else '',
            '本版对角线千分比':round(1000*diff/math.hypot(*size),5)})
    def stat(part):
        def avg(f,group):return round(statistics.mean(o[f]for o in group),4) if group else None
        both=[o for o in part if o['前版偏差_px']!='']
        return {'点数':len(part),'前后配对':len(both),'本版均差_px':avg('本版偏差_px',part),
            '仅配对_前版均差_px':avg('前版偏差_px',both),'仅配对_本版均差_px':avg('本版偏差_px',both),
            '退步超0.01px':sum(o['减少_px']<-.01 for o in both)}
    by={}
    for k in curr:
        part=[o for o in rows if o['方向']==k]
        by[k]=dict(名称=curr[k]['title'],**stat(part))
    assert sum(v['点数']>0 for v in by.values())>=9
    data={'补充方向':len(curr),'有读数的补充方向':sum(v['点数']>0 for v in by.values()),
          '补充方向读数':sum(o['方向']in curr for o in rows),'原机位追加读数':sum(o['方向']not in curr for o in rows),
          '两版补充相机矩阵最大分量差':delta,
          '说明':'17 个补充方向采用两版存档相同站点、同样的相对转角和 800 × 800 像素。按存档世界矩阵复投，与双精度设计相机复算须小于 0.01 像素。原机位追加读数以各版的设计相机投影。未计入原来的 820 点。不可视为独立现场真值。',
          '限制':'读数不含相机正下方的插值区。反向汀步编号估计。前版无可认定的同名目标时保留空白。树干按地面中心，影像遮挡、接缝、时相及枝叶均影响读数。屋面与广场新增观测用于设计，补充检查也未做测绘独立性认定。不同分辨率的像素误差不直接合并。',
          '分方向':by,'按用途':{tag:stat([o for o in rows if o['类别']==tag])for tag in sorted(set(o['类别']for o in rows))},
          '大于25像素':[[o['序号'],o['方向'],o['标志'],o['本版偏差_px']]for o in rows if o['本版偏差_px']>25]}
    if save:
        dest=ROOT/'reports'
        with (dest/'补充方向逐点.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        (dest/'补充方向复核.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
    return data
if __name__=='__main__':print(run())
