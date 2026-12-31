"""Intersect the *measured image rays* of repeated labels without fitting.

Origins and attitudes come from the frozen photo_poses file. The matching
criterion uses only the existing model coordinate, with no nearest-neighbour
association. A mark can represent a centreline, apparent edge or silhouette.
Crossings are an internal consistency diagnostic, never a field observation.
"""
import csv, io, json, math
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
from statistics import median
from project_version import VERSION
from projection_audit import expected

ROOT=Path(__file__).resolve().parents[1]
REPORT='reports/照片视线交会.json'
TABLE='reports/照片视线交会.csv'
ANGLE=10.
def delta(x,y):return tuple(a-b for a,b in zip(x,y,strict=True))
def dot(x,y):return math.fsum(a*b for a,b in zip(x,y,strict=True))
def unit(x):
    n=math.hypot(*x)
    return tuple(z/n for z in x)
def along(x,k,y):return tuple(a+k*b for a,b in zip(x,y,strict=True))
def vector(v):return [round(x,7)for x in v]


def direction(shot,uv):
    """Inverse of the perspective and central-cylinder pixel maps."""
    x,y=uv
    w,h=shot['size']
    if 'panorama' in shot:
        lo,hi,low,high=shot['panorama']
        a=lo+(hi-lo)*x/w
        right,up,forward=math.sin(a),high-(high-low)*y/h,math.cos(a)
    else:
        length=w*shot['lens']/36
        right=(x-w*(.5-shot.get('shift_x',0)))/length
        up=(h*.5+w*shot.get('shift_y',0)-y)/length
        forward=1.
    dx,dy,dz=delta(shot['target'],shot['pos'])
    theta=math.atan2(dy,dx)
    elev=math.atan2(dz,math.hypot(dx,dy))
    roll=math.radians(shot.get('roll_degrees',0))
    c,s=math.cos(roll),math.sin(roll)
    r,u=c*right-s*up,s*right+c*up
    c,s=math.cos(elev),math.sin(elev)
    f,z=c*forward-s*u,s*forward+c*u
    c,s=math.cos(theta),math.sin(theta)
    return unit((f*c+r*s,f*s-r*c,z))


def closest(a,u,b,v):
    """Closest points of two oriented lines. Refuse a backward intersection."""
    d=delta(b,a)
    cosine=dot(u,v)
    det=1.-cosine*cosine
    if det<=1e-12:return None
    x,y=dot(d,u),dot(d,v)
    i,j=(x-cosine*y)/det,(cosine*x-y)/det
    if min(i,j)<=0:return None
    p,q=along(a,i,u),along(b,j,v)
    return p,q,along(p,.5,delta(q,p))


def observe(one,two,target):
    (cam,xy),(other,uv)=one,two
    a,b=cam['pos'],other['pos']
    u=direction(cam,xy);v=direction(other,uv)
    angle=math.degrees(math.acos(min(1.,abs(dot(u,v)))))
    length=math.dist(a,b)
    row={'基线_m':round(length,6),'交会锐角_deg':round(angle,5),
         '同站或过近':length<1.,'小夹角':angle<ANGLE}
    if length<1. or angle<ANGLE:
        return dict(row,判读='机位过近' if length<1. else '夹角偏小')
    result=closest(a,u,b,v)
    if not result:return dict(row,判读='反向或平行')
    p,q,m=result
    if max(abs(dot(delta(q,p),r))for r in (u,v))>.00001:raise ValueError('视线公垂线异常')
    shifts=[]
    # Change one of x1, y1, x2, y2 at a time by -1 and +1 pixel.
    for idx in range(4):
        for step in (-1.,1.):
            w=[*xy,*uv]
            w[idx]+=step
            change=closest(a,direction(cam,w[:2]),b,direction(other,w[2:]))
            if change is None:return dict(row,判读='像素扰动后反向')
            shifts.append(math.dist(change[2],m))
    return dict(row,判读='可对读',两线最近点_m=[vector(p),vector(q)],中点_m=vector(m),
                视线错开_m=round(math.dist(p,q),6),中点减模型_m=vector(delta(m,target)),
                中点至模型_m=round(math.dist(m,target),6),单像素扰动最大位移_m=round(max(shifts),6))


def make(read):
    poses=read('data/photo_poses.json')
    raw=read('reports/'+VERSION+'_特征视线.json')['明细']
    archive=read('reports/照片特征复投.json')['机位']
    groups=defaultdict(list)
    for q in raw:groups[tuple(q['工程坐标_m'])].append(q)
    if len(raw)!=941 or len(poses)!=60:raise ValueError('照片组或取点数量已变化')
    rows=[];recheck=[];inverse=[]
    for target,refs in groups.items():
        if len(refs)<2:continue
        ident=f"C{len(rows)+1:03d}"
        seen=[];measure=[]
        for q in refs:
            key,pick,uv=q['机位'],q['点号'],q['照片_px']
            shot=poses[key]
            raw_origin=shot['pos']
            if math.dist(raw_origin,q['机位原点_m'])>.0001:raise ValueError('相机存档位置不符 '+key)
            if pick.startswith('p'):
                ref=archive[key]['特征'][int(pick[1:])-1]
                if tuple(ref['工程坐标_m'])!=target or ref['照片_px']!=uv:raise ValueError('照片点号不符 '+key)
                recheck.append(math.dist(expected(shot,target),ref['复投_px']))
            ray=direction(shot,uv)
            inverse.append(math.dist(expected(shot,along(raw_origin,10.,ray)),uv))
            seen.append({'机位':key,'方向':shot['title'],'点号':pick,'地物':q['地物'],'照片_px':uv,
                         '机位原点_m':vector(raw_origin),'读图单位向量':[round(x,12)for x in ray]})
            measure.append((shot,uv))
        pairs=[{'序':[i,j],**observe(measure[i],measure[j],target)}
               for i,j in combinations(range(len(refs)),2)]
        valid=[i for i,r in enumerate(pairs)if r['判读']=='可对读']
        selected=max(valid or range(len(pairs)),key=lambda i:pairs[i]['交会锐角_deg'])
        rows.append({'号':ident,'工程坐标_m':list(target),'读数':seen,'组合':pairs,'代表组合':selected})
    if max(inverse)>1e-6 or max(recheck)>.05:raise ValueError('影像坐标正反算或存档复投不符')
    pairs=[p for q in rows for p in q['组合']]
    accepted=[p for p in pairs if p['判读']=='可对读']
    good=[q['组合'][q['代表组合']] for q in rows if q['组合'][q['代表组合']]['判读']=='可对读']
    keys=('视线错开_m','中点至模型_m','单像素扰动最大位移_m')
    return {'版本':VERSION,'输入读数':len(raw),'不同坐标':len(groups),'多方向同坐标':len(rows),
            '同坐标读数':sum(len(q['读数'])for q in rows),'全部组合数':len(pairs),
            '全部组合判读':dict(Counter(p['判读']for p in pairs)),'能对读的位置数':len(good),
            '代表组合中位数':{k:round(median(p[k]for p in good),6) for k in keys},
            '代表组合最大值':{k:max(p[k]for p in good)for k in keys},
            '全部可对读组合最大值':{k:max(p[k]for p in accepted)for k in keys},
            '涉及读数像素往返最大差_px':round(max(inverse),11),
            '原点复投对存档最大差_px':round(max(recheck),8),'最小夹角_deg':ANGLE,
            '方法':'按原记录的工程 XYZ 完全相等分组。以 photo_poses 相机参数反算原片像素射线，求两条空间射线的最近点及其中点，按中点减模型参考点计算差。三维夹角取锐角或直角。序号从零起。每处以夹角最大的可对读组合汇总，全部组合另列。',
            '筛选':'基线不足 1 米、夹角不足 10 度、交会在后方时不报中点。对两张图的四个像素坐标依次加减 1，报告八次中点变化的最大值。该值只描述敏感性，未估计相机、镜头或特征识别误差。阈值为内部筛查选择。',
            '限制':'这些照片参与过建模或机位求解，部分点是轴线、轮廓与推定角点，同坐标不保证可辨认的同一实物。三维射线间距很小也可能与模型相距很远。未改动点号、相机或模型，不能据此评定实测精度或替代外业。','逐处':rows}


def serialize(data):
    text=(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
    buf=io.StringIO(newline='')
    w=csv.writer(buf)
    w.writerow(['编号','地物一','地物二','方向一','方向二','相机一','点号一','相机二','点号二',
                '基线_m','交会锐角_deg','判读','代表组合','视线错开_m','中点至模型_m','东差_m','北差_m',
                '高差_m','单像素扰动最大位移_m','地图索引'])
    for q in data['逐处']:
        for idx,p in enumerate(q['组合']):
            a,b=[q['读数'][n]for n in p['序']]
            w.writerow([q['号'],a['地物'],b['地物'],a['方向'],b['方向'],a['机位'],a['点号'],b['机位'],b['点号'],
                        p['基线_m'],p['交会锐角_deg'],p['判读'],'是' if q['代表组合']==idx else '否',
                        p.get('视线错开_m'),p.get('中点至模型_m'),*p.get('中点减模型_m',[None]*3),
                        p.get('单像素扰动最大位移_m'),'#layers/cross/'+q['号']+'/'+str(idx+1)])
    return {REPORT:text,TABLE:buf.getvalue().encode('utf-8-sig')}


def run():
    answer=make(lambda name:json.loads((ROOT/name).read_bytes()))
    for name,content in serialize(answer).items():(ROOT/name).write_bytes(content)
    print('MULTIVIEW',{k:v for k,v in answer.items() if k not in ('逐处','方法','筛选','限制')})
    return answer

if __name__=='__main__':run()
