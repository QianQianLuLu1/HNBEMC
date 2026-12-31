"""Register the published 2024 post-approval drawing without warping the campus.
Coordinates in the source are *not* assumed to be UTM. X on the plan increases
up the sheet. Only the inner reference frame is used to measure distances.
"""
from pathlib import Path
import json
import numpy as np
from shapely.geometry import Polygon, Point, box, LineString
from shapely.geometry.polygon import orient

ROOT=Path(__file__).resolve().parents[1]

def data():
    return json.loads((ROOT/'data/plan_readings.json').read_text('utf8'))

def write(rel,obj):
    (ROOT/rel).write_text(json.dumps(obj,ensure_ascii=False,indent=1),encoding='utf8')

def ring(coords):
    return np.round(np.array(orient(Polygon(coords)).exterior.coords)[:-1],4).tolist()

def lake_curve(points):
    """Closed non-uniform Catmull-Rom spline. Preserve the picked stations."""
    out=[]
    for i in range(len(points)):
        a,b,c,d=np.take(points,[i-1,i,i+1,i+2],axis=0,mode='wrap')
        l,m,n=np.linalg.norm(np.diff([a,b,c,d],axis=0),axis=1)**.5
        v=(b-a)*(m*m/(l*(l+m)))+(c-b)*l/(l+m)
        w=(c-b)*n/(m+n)+(d-c)*(m*m/(n*(m+n)))
        count=max(2,int(np.ceil(m*m/1.5)))
        for j in range(count):
            t=j/count
            out.append((1-t)**2*((1+2*t)*b+t*v)+t*t*((3-2*t)*c+(t-1)*w))
    return ring(out)

def entrance_reference(gate,point,offset):
    """Reconstruct the two marked axes. Exterior wall allowance uses total GFA."""
    from site_sections import (room_plan,GATE_PIER,GATE_AXIS,GATE_STONE,GATE_X,
        GATE_ROOM,GATE_FLOOR,GATE_PITS)
    from math import dist
    south,north=np.asarray(gate['西南角_东向北向_m'])+offset
    end=np.asarray(gate['南室内角东向北向_m'])+offset
    outer=np.asarray(gate['北室外角东向北向_m'])+offset
    assert abs(end[1]-south[1]-(outer[1]-north[1]))<.001
    def xy(seq):return np.round(seq,4).tolist()
    def ring_axis(start,lo,hi):
        x,y=start
        return Polygon([start,(lo,y),(hi,y+end[1]-south[1]),(x,y+end[1]-south[1])])
    rooms=[ring_axis(south,outer[0],end[0]),ring_axis(north,end[0],outer[0])]
    a,b=.0,.38
    target=gate['两间面积_m2']
    for _ in range(35):
        t=(a+b)/2
        area=sum(room.buffer(t,join_style=2).area for room in rooms)
        if area<target:a=t
        else:b=t
    reference=[r.buffer(t,join_style=2)for r in rooms]
    modeled=[Polygon(room_plan(s))for s in (-1,1)]
    delta=max(r.hausdorff_distance(m)for r,m in zip(reference,modeled))
    assert delta<.001 and abs(GATE_ROOM[2]-GATE_FLOOR-gate['高度_m'])<.0001
    cols=point(gate['门柱柱心_px'])
    pillars=[[GATE_X,GATE_AXIS+i*GATE_PIER[0]] for i in (-1,1)]
    pits=point([[x,y] for x in gate['两侧树池列_px'] for y in gate['两侧树池行_px']])
    anchors=[u[:2]for u in GATE_PITS]
    stone=point(gate['校名石图示线心_px']);bed=point(gate['花坛图示中心_px'])
    return {'原图标注点推定轴线':[xy(r.exterior.coords[:-1]) for r in rooms],
        '原图示门房建筑面积合计_m2':target,'图示高度_m':gate['高度_m'],
        '轴网面积合计_m2':round(sum(q.area for q in rooms),4),'反算单侧外扩_m':round(t,5),
        '反算外墙与建模外墙最大差_m':round(delta,6),'外墙边界':[xy(r.exterior.coords[:-1])for r in modeled],
        '门柱图示中心XY_m':xy(cols),'模型门柱中心XY_m':xy(pillars),
        '门柱中心读图差_m':[round(dist(p,q),4)for p,q in zip(cols,pillars)],
        '八树池图示中心XY_m':xy(pits),'八树池最大读图差_m':round(max(dist(p,q)for p,q in zip(pits,anchors)),5),
        '东门轴线Y_m':GATE_AXIS,'原门柱轴线X_m':276.08,'门柱轴线X变化_m':round(GATE_X-276.08,4),
        '题名石图示线心XY_m':xy(stone),'图示花坛中心XY_m':xy(bed),
        '题名石建模中心XY_m':[GATE_STONE,GATE_AXIS],
        '题名石中心读图差_m':round(dist(stone,[GATE_STONE,GATE_AXIS]),4),
        '说明':'原图四处坐标按两间对称梯形的轴线理解。等距外扩至两间总建筑面积，故面积非独立检核。门柱、树池和题名石图示中心取线宽中点。题名石保留按照片反推的形状和相对前坪位置。'}

def register(ways,old_pool,nine):
    cfg=data()
    west=cfg['已建宿舍']
    rows=cfg['指示点']
    observed=np.array([r[1:5] for r in rows])
    uv,en=observed[:,:2],observed[:,2:]
    def fit(mask):
        return np.array([np.polyfit(uv[mask,i],en[mask,i],1) for i in (0,1)]).T
    k,b=fit(slice(None))
    residual=uv*k+b-en
    left=[]
    for n in range(len(rows)):
        a,c=fit(np.arange(len(rows))!=n)
        left.append(float(np.linalg.norm(a*uv[n]+c-en[n])))
    assert k[0]>0 and k[1]<0 and max(left)<.35
    def from_map(ids):
        return np.array([next(w['points'][n] for w in ways if w['id']==uid) for uid,n in ids])
    targets=from_map(cfg['配准_现场底图线及端点'])
    offset=np.mean(targets-en[:3],axis=0)
    def point(xy):
        return np.asarray(xy)*k+b+offset
    def xyz(p):
        return np.round(p,4).tolist()
    def rect(item,label):
        v=point(item[label+'西北东南_px'])
        return xyz([*v.min(0),*v.max(0)])
    def compare(names,src,dest):
        return [{'名称':s,'图纸转入_m':xyz(u),'对应底图_m':xyz(v),'图减底图_m':xyz(u-v),
                 '平面距离_m':round(float(np.linalg.norm(u-v)),4)} for s,u,v in zip(names,src,dest)]
    fitset=compare([r[0] for r in rows[:3]],en[:3]+offset,targets)
    cross=cfg['西侧路图示线端点']
    extra=compare([rows[j][0] for j in cross],en[cross]+offset,from_map(cfg['西侧路检核_不参与配准']))
    check9=compare(['既有宿舍主跨西南','既有宿舍东北'],point(west['西南与东北角_px']),
                   np.array(nine.exterior.coords)[[0,8]])
    a=cfg['公寓']
    old=cfg['原公寓参考']
    sw,ne=point(a['主跨西南和东北_px'])
    W,D=a['主跨标注_m']
    u,w,d=a['北侧楼梯起点与外挑宽深_估读_m']
    gap,cut=a['北侧缺口宽深_估读_m']
    x,y=np.round((sw+ne-[W,D])*.5,3)
    offsets=[(0,0),(W,0),(W,D),(u+w+gap,D),(u+w+gap,D-cut),(u+w,D-cut),
             (u+w,D+d),(u,D+d),(u,D),(0,D)]
    trace=xyz(np.asarray(offsets)+[x,y])
    tower=Polygon(trace)
    assert tower.is_valid and tower.exterior.is_ccw
    stair=point(a['西侧出地面楼梯间中心_px'])
    depth=a['楼梯间深度_m']
    radius=np.array([a['楼梯间面积_m2']/depth,depth])*.5
    stair_rect=xyz([*(stair-radius),*(stair+radius)])
    stair_box=box(*stair_rect)
    balconies=point(a['南侧门廊底边_px'])
    area=tower.area+stair_box.area
    delta=area-a['基底面积_m2']
    assert abs(delta)<1. and abs(a['地下设备用房_m2']+a['地上建筑面积_m2']-a['总建筑面积_m2'])<.001
    assert abs(a['学生公寓建筑面积_m2']+a['楼梯间面积_m2']-a['地上建筑面积_m2'])<.001
    section={name:rect(a,name)for name in ('充电位','普通位','登高场地','室外活动区','非机动车区','自行车区')}
    section['楼梯间']=stair_rect
    section['南门深度']=round(float(y-balconies[0,1]),2)
    section['主体']=trace
    section['楼层数']=a['地上层数']
    section['图示高度']=a['高度_m']
    section['室内地坪']=round(.065+a['图示正负零_m']-west['图示正负零_m'],3)
    lake=cfg['景观湖']
    shoreline=lake_curve(point(np.asarray(lake['岸线折点'])+lake['水域描边_相对像素原点']))
    water=Polygon(shoreline)
    assert water.is_valid
    terraces={name:rect(lake,name)for name in ('北台','北台接引','西平台','东平台','南平台')}
    terraces={k:np.round(rect,3).tolist()for k,rect in terraces.items()}
    terraces['树池']=np.round(point(lake['西平台四树池中心_px']),3).tolist()
    garden=lake['环湖种植与平台']
    def locate(key):
        return xyz(point(np.asarray(garden[key])+garden['坐标相对像素原点']))
    promenade={}
    for key in ('东北角','北岸横道','北岸中口','北岸东引','北岸木台','东台横桥'):
        v=np.asarray(locate(key+'西北东南_px'))
        promenade[key]=np.round([*v.min(0),*v.max(0)],3).tolist()
    for key in ('东南步道中心','西南斜道中心','东北平台树池中心'):
        promenade[key]=locate(key+'_px')
    promenade['树池原位']={key:xyz(point(np.asarray(q)+garden['坐标相对像素原点']))
                for key,q in garden['道路侧树池分组_px'].items()}
    markers=[dict(位置=r[0],原图_px=r[1:3],图示YX_m=r[3:5],图示标高_m=r[5],
                 工程XY_m=xyz(q+offset),拟合残差_m=round(float(np.linalg.norm(t)),4),
                 单点留出_m=round(e,4))for r,q,t,e in zip(rows,en,residual,left)]
    gate=cfg['已建门房']
    indexed=dict(site=section,garden=promenade,pond={'points':shoreline,'holes':[]},decks=terraces,
        road=[p['工程XY_m']for p in markers],gates=xyz(gate['西南角_东向北向_m']+offset))
    from east_ground import sections
    from pond_garden import square
    from shapely.ops import unary_union
    curve=unary_union([LineString(v)for v in sections(indexed).values()]).buffer(3.5,quad_segs=10)
    curve=curve.union(box(*section['登高场地']))
    curve=curve.buffer(5.8,quad_segs=10).buffer(-5.8,quad_segs=10).union(curve)
    rims=[];shifts=[]
    for edge,group in promenade['树池原位'].items():
        for q in group:
            t=np.asarray(q,dtype=float)
            for i in range(101):
                if box(*square(t)).distance(curve)>.228:break
                assert edge in ('西侧','西南斜段'),edge
                t+=[.01,.01 if edge=='西南斜段' else 0.]
            else:raise ValueError('树池无法避开环路')
            rims.append(np.round(t,3).tolist())
            if i:shifts.append({'读图位置':q,'建模位置':rims[-1],'调整量_m':round(float(np.linalg.norm(np.array(rims[-1])-q)),4)})
    assert len(rims)==34
    promenade['环路树池']=rims
    write('data/east_plan.json',indexed)
    report={
        '来源':cfg['公示'],'图纸':cfg['总图'],'原件SHA256':cfg['sha256'],
        '坐标解释':'图面 X 向北、Y 向东。用标注数值拟合原图列至东、行至北的两个一元线性函数。只据路口平移至工程米制，固定轴向和比例。没有将地方坐标当作 UTM。',
        '像素转图面_每像素米':k.tolist(),'像素转图面_截距_m':b.tolist(),
        '图面东向北向到工程XY平移_m':offset.tolist(),
        '图面8点':markers,'图面拟合RMS_m':round(float(np.mean(np.sum(residual**2,axis=1))**.5),4),
        '图面轮流留出最大差_m':round(max(left),4),'参与平移的路口':fitset,
        '配准路口RMS_m':round(float(np.mean(np.sum((targets-en[:3]-offset)**2,axis=1))**.5),4),
        '未参与平移的路口':extra,'既有宿舍对应候选':check9,
        '已建门房西南角':indexed['gates'],'东门':entrance_reference(gate,point,offset),
        '公寓':{'主跨图上量取_m':xyz(ne-sw),'主跨标注_m':[W,D],'高度标注_m':a['高度_m'],
          '北面转折量取_m':xyz(point(a['北侧楼梯间西北及缺口东南_px'])-[x,y+D]),
          '北面转折建模_m':[[u,d],[round(u+w+gap,3),-cut]],'西南角_m':trace[0],
          '主楼基底_m2':round(tower.area,4),'楼梯间基底_m2':round(stair_box.area,4),
          '两处合计_m2':round(area,4),'图示基底_m2':a['基底面积_m2'],'基底差_m2':round(delta,4),
          '旧矩形对照交并比':round(tower.intersection(Polygon(old['points'])).area/tower.union(Polygon(old['points'])).area,5),
          '旧矩形':old['points'],'室内地坪相对基准_m':section['室内地坪'],
          '范围':'按总图粗线计主楼和西侧出地面楼梯间。南侧细线按出挑门廊处理。凹凸口按线中心估读取整。未据面积反算楼层平面。'},
        '景观湖':{'开源底图面积_m2':round(old_pool.area,2),'图纸内岸线面积_m2':round(water.area,2),
           '底图点数':len(old_pool.exterior.coords)-1,'读图点数':len(lake['岸线折点']),'插值后岸线点数':len(shoreline),
           '两线最大离差_m':round(water.boundary.hausdorff_distance(old_pool.boundary),3),
           '铺装对缝':'平台、道路侧树池按路网 1 mm 平面网格取整，另列弯道避让值。','环湖路侧方框':len(rims),'树池为避让弯道路缘调整':shifts,
           '西平台与东北平台树池':len(terraces['树池'])+len(promenade['东北平台树池中心']),
           '交并比':round(old_pool.intersection(water).area/old_pool.union(water).area,5)},
        '高程限制':'保留图示标高原值。9 栋假设室内地坪为工程 +0.065 m，新楼只使用相邻正负零高差 +0.50 m。道路高程没有统一基准，不用图纸平面配准代替高程联测。',
        '使用限制':'设计图、开源底图和影像来自不同时相。路口有改线，楼号和竣工外形须核对。图面回算差与底图对照差均不能作实测精度。'}
    write('reports/规划总图配准.json',report)
    print('POST-APPROVAL PLAN',report['配准路口RMS_m'],report['公寓']['两处合计_m2'],report['景观湖'])
    return indexed
