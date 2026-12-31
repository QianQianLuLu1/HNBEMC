"""Build candidate checkpoints or evaluate externally supplied observations.
No best-fit transform, terrain data download, auto-rejection or pass grade.
"""
import argparse, csv, json, math, statistics, sys
from pathlib import Path
from lawn_grade import ZONES
from project_version import VERSION
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
R=ROOT/'reports'
def load(path):
    return json.loads((ROOT/path).read_text(encoding='utf8'))

def read(path,template=True):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f)
        if not rd.fieldnames or len(set(rd.fieldnames))!=len(rd.fieldnames):
            raise ValueError('缺少表头或列名重复')
        required=(set(OBS)|{'点位ID','版本','模型X_m','模型Y_m','模型本地Z_m','可比维度'}) if template else set()
        if missing:=required.difference(rd.fieldnames):raise ValueError('模板缺少列 '+str(sorted(missing)))
        rows=list(rd)
        if not rows:raise ValueError('没有候选点记录')
    if any(None in r or None in r.values() for r in rows):
        raise ValueError('每行列数需与表头一致')
    return rows

def frame():
    geo=load('data/campus.geojson')
    X,Y=geo['utm_origin']
    a=geo['rotation_rad']
    return X,Y,math.cos(a),math.sin(a)

X,Y,C,S=frame()
def local(e,n):
    x,y=e-X,n-Y
    return x*C-y*S,x*S+y*C
def projected(x,y):
    return X+x*C+y*S,Y-x*S+y*C

# The model's own reference points. High points are to be identified from
# the ground by the surveyor. The named section and side take priority.
POINTS=[
 ('校门','gate_east',[11,12,15,16]),('校门','gate_west',[1,3,6]),
 ('图书馆','library_west',[1,2,11,12]),('图书馆','library_east',[7,8,12]),
 ('教学区','academic1',[4,11]),('教学区','academic2',[1,9]),
 ('教学区','boda',[1,4]),('教学区','lida',[12,20]),('教学区','zhiguang',[19,22]),
 ('教学区','zhixin',[12,13]),('待核楼位','shixin',[6,10]),('教学区','service_hall',[18]),
 ('致美楼','gym',[1,2,16,17,29]),('道路','avenue',[1,3,5,7]),
 ('场地','track',[1,2,3,4]),('场地','air_south',[1,2]),
 ('场地','court_cross',[1,9,10]),('西看台','stand_front',[2,7]),
 ('公共设施','pavilion',[6,8]),('生活区','dining',[1]),('生活区','residences',[3])]
OBS=['平面坐标系','实测东_m','实测北_m','换算后实测本地Z_m','高程换算依据','记录编号','独立检查','备注','原始高程_m','工程零面同基准高程_m']

def candidates():
    rows=[]
    def add(group,name,part,source,xyz,ref,mode='平面及高程'):
        x,y,z=map(float,xyz)
        e,n=projected(x,y)
        assert math.dist([x,y],local(e,n))<1e-7
        row={'点位ID':'D%03d'%(len(rows)+1),'版本':VERSION,'分组':group,'位置':name,
              '部位':part,'模型依据':source,'对照索引':ref,'可比维度':mode,
              '模型X_m':round(x,6),'模型Y_m':round(y,6),'模型本地Z_m':round(z,6),
              '模型UTM49东_m':round(e,4),'模型UTM49北_m':round(n,4)}
        row.update(dict.fromkeys(OBS,''));rows.append(row)
    original={(r['机位'],int(r['点号'])):r for r in read(R/'版本精度逐点.csv',False)}
    from field_corners import location
    for group,key,numbers in POINTS:
        for n in numbers:
            p=original[key,n]
            add(group,p['方向名称'],*location(key,n,p),
                '#revision/'+key+'/p'+str(n)+'/photo')
    extra={int(r['序号']):r for r in read(R/'补充方向逐点.csv',False)}
    for n in (32,43,80,90,94,107):
        p=extra[n]
        add('植被' if n>=80 else '汀步','东广场' if n>=80 else '服务大厅',p['标志'],
            '补读模型点，先核对实物身份',json.loads(p['本版XYZ_m']),'#revision/'+p['方向']+'/s'+str(n)+'/photo')
    audit=load('reports/几何记录/site_audit.json')
    for i,p in enumerate(audit['通道']):
        add('道路','东广场通道',('南端','南坡顶','北坡顶','北端')[i//2]+('西','东')[i%2]+'角',
            '重开模型通道边缘',p,'几何记录/site_audit.json')
    verts=load('data/lawnTIN.json')['vertices']
    record=load('reports/草坡与接地.json')['草坡']
    for i,(name,bounds,*_) in enumerate(ZONES):
        x0,y0,x1,y1=bounds
        q=max((p for p in verts if x0<p[0]<x1 and y0<p[1]<y1),key=lambda t:t[2])
        assert record[i]['名称']==name and abs(q[2]-record[i]['最高点_m'])<.0001
        add('草坡',name,'按模型平面位置采集地表高程','推绘坡顶采样点，无固定实物',q,'草坡与接地.json','仅高程')
    from survey_targets import add_new
    add_new(add)
    assert len({(r['模型X_m'],r['模型Y_m'],r['模型本地Z_m']) for r in rows})==len(rows)
    return rows

def make():
    from pyproj import Transformer
    transform=Transformer.from_crs(32649,4326,always_xy=True)
    backward=Transformer.from_crs(4326,32649,always_xy=True)
    rows=candidates()
    features=[]
    errors=[]
    for r in rows:
        e,n=projected(r['模型X_m'],r['模型Y_m'])
        xy=[round(v,9) for v in transform.transform(e,n)]
        errors.append(math.dist(local(*backward.transform(*xy)),[r['模型X_m'],r['模型Y_m']]))
        # The third GeoJSON ordinate would imply ellipsoidal heights. Retain
        # the unreferenced Z as an attribute, never as real-world altitude.
        props={k:v for k,v in r.items() if k not in OBS}
        props['状态']='模型候选，未实测'
        features.append(dict(type='Feature',id=r['点位ID'],properties=props,
                             geometry=dict(type='Point',coordinates=xy)))
    assert max(errors)<.0002
    template=R/'现场复测清单.csv'
    if template.is_file():
        with template.open(encoding='utf-8-sig',newline='')as f:
            if any((r.get(k) or '').strip()for r in csv.DictReader(f)for k in OBS):
                raise ValueError('清单中已有填写内容，保留已有文件。请先另存实测记录后再更新模板。')
    with template.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]));out.writeheader();out.writerows(rows)
    out=dict(type='FeatureCollection',name='东湖校区模型候选点，未实测',features=features)
    (R/'现场复测位置.geojson').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    status=evaluate(read(R/'现场复测清单.csv'))
    status['坐标数值回转最大差_m']=round(max(errors),8)
    status['数值回转说明']='工程局部 XY 经 EPSG:32649 转 WGS84 经纬度并回算。只检验正反算与保存精度。'
    (R/'复测准备.json').write_text(json.dumps(status,ensure_ascii=False,indent=1),'utf8')
    return status

def stats(rows):
    ans={'记录数':len(rows)}
    for title,key in [('平面','水平差_m'),('高程','dZ_m'),('三维','空间差_m')]:
        pairs=[(r['点位ID'],r[key])for r in rows if key in r]
        if not pairs:
            ans[title]=None;continue
        a=[abs(x)for _,x in pairs]
        ans[title]={'数量':len(a),'RMS_m':round(math.sqrt(statistics.fmean(v*v for v in a)),6),
             '最大绝对值_m':round(max(a),6),'最大值点号':pairs[a.index(max(a))][0],
             '中位绝对值_m':round(statistics.median(a),6),'P95绝对值_m':round(sorted(a)[math.ceil(.95*len(a))-1],6)}
    for key in ('dX_m','dY_m','dZ_m'):
        vals=[r[key]for r in rows if key in r]
        if vals:ans[key+'均值']=round(statistics.fmean(vals),6)
    return ans

def evaluate(rows,limits=None):
    limits={} if limits is None else {k:float(v)for k,v in limits.items()if v is not None}
    keys={'平面':'水平差_m','高程':'dZ_m','三维':'空间差_m'}
    if any(k not in keys or not math.isfinite(v) or v<=0 for k,v in limits.items()):
        raise ValueError('单点限差应为正的有限米数')
    model={r['点位ID']:r for r in candidates()}
    used=set();values=[]
    for row in rows:
        rid=row['点位ID'].strip()
        if rid in used or rid not in model:raise ValueError('重复或未知点位 '+rid)
        used.add(rid);r=model[rid]
        if row['版本']!=VERSION:raise ValueError('模板版本不一致 '+rid)
        for key in ('模型X_m','模型Y_m','模型本地Z_m'):
            if not math.isclose(float(row[key]),r[key],abs_tol=.00001,rel_tol=0):
                raise ValueError('模型坐标被改动 '+rid)
        if row['可比维度']!=r['可比维度']:raise ValueError('可比维度已修改 '+rid)
        system,a,b,c,datum,ref,flag,note,h,h0=(str(row[k]).strip() for k in OBS)
        if bool(h)!=bool(h0):raise ValueError('原始高程与工程零面同基准高程必须成对填写 '+rid)
        if h and c:raise ValueError('请在外部换算后的本地 Z 与同基准双高程之间只选一种 '+rid)
        if h:c=str(float(h)-float(h0))
        if not(a or b or c):
            if ref or flag or system or datum:raise ValueError('已有观测信息但缺少测值 '+rid)
            continue
        if c and r['可比维度']=='仅平面':raise ValueError('墙面交点不代表固定高程 '+rid)
        if not ref or flag not in ('是','否'):raise ValueError('请记录资料编号及是否独立检查 '+rid)
        if bool(a)!=bool(b):raise ValueError('平面需同时填写东、北值 '+rid)
        if c and not datum:raise ValueError('缺少高程基准换算依据 '+rid)
        q={'点位ID':rid,'位置':r['位置'],'部位':r['部位'],'分组':r['分组'],'记录编号':ref,'独立检查':flag,
           '高程换算依据':datum,'备注':note}
        if any(not math.isfinite(float(v)) for v in (a,b,c) if v):raise ValueError('观测值非有限 '+rid)
        if h:
            q.update({'原始高程_m':float(h),'工程零面同基准高程_m':float(h0)})
        if not a and system:raise ValueError('已填平面坐标系但缺少测值 '+rid)
        if a:
            if system=='本地':x,y=float(a),float(b)
            elif system=='EPSG:32649':x,y=local(float(a),float(b))
            else:raise ValueError('平面坐标系填 本地 或 EPSG:32649 '+rid)
            if max(abs(x),abs(y))>2000:raise ValueError('远离工程范围，请核对坐标系、单位和东北顺序 '+rid)
            if r['可比维度']=='仅高程':
                raise ValueError('推绘坡顶无对应地物。按给定 XY 采高程，只填换算后的本地 Z '+rid)
            q['dX_m']=dx=r['模型X_m']-x
            q['dY_m']=dy=r['模型Y_m']-y
            q['水平差_m']=math.hypot(dx,dy)
        if c:
            q['换算后实测本地Z_m']=float(c)
            q['dZ_m']=r['模型本地Z_m']-float(c)
            if a:q['空间差_m']=math.hypot(q['水平差_m'],q['dZ_m'])
        values.append(q)
    test=[q for q in values if q['独立检查']=='是']
    thresholds={}
    for k,limit in limits.items():
        key=keys[k]
        valid=[q for q in test if key in q]
        over=[q['点位ID']for q in valid if abs(q[key])>limit and not math.isclose(abs(q[key]),limit,abs_tol=1.e-9,rel_tol=0.)]
        thresholds[k]={'单点限差_m':limit,'有值独立点数':len(valid),'超出点数':len(over) if valid else None,
                        '超出点号':over if valid else None}
    return {'版本':VERSION,'候选点数':len(model),'有观测点数':len(values),
        '未列入输入的点位数':len(model)-len(used),'独立记录单点限差对照':thresholds,
        '候选分组':{k:sum(r['分组']==k for r in model.values())for k in sorted({r['分组']for r in model.values()})},
        '维度分布':{k:sum(r['可比维度']==k for r in model.values())for k in sorted({r['可比维度']for r in model.values()})},
        '状态':'已计算所填观测的残差，未判定达标' if values else '待独立实测，未计算现场精度',
        '说明':'残差为模型减实测，按米计。可按同一高程基准做原始高程减工程零面高程。限差如提供仅作单点筛查，不据此判定项目合格。无拟合、平移或剔除。独立性由数据提交者声明。草坡按指定平面位置比高程。无现场基准的观测请留空。',
        '独立记录':stats(test),'非独立记录':stats([q for q in values if q['独立检查']=='否']),
        '独立记录分组':{k:stats([q for q in test if q['分组']==k])for k in sorted({q['分组']for q in test})},
        '逐点':values}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description='生成模型候选点，或读取填好的模板计算残差。')
    cli.add_argument('--template',action='store_true',help='更新 reports 中的空表、GIS 候选点和状态记录')
    cli.add_argument('input',type=Path,nargs='?',help='已填写的现场复测清单副本')
    cli.add_argument('--out',type=Path,help='额外保存为新 JSON 文件，不覆盖已有文件')
    cli.add_argument('--limit-xy',type=float,help='自定平面单点限差，米')
    cli.add_argument('--limit-z',type=float,help='自定高程单点限差，米')
    cli.add_argument('--limit-3d',type=float,help='自定三维单点限差，米')
    args=cli.parse_args()
    limits={'平面':args.limit_xy,'高程':args.limit_z,'三维':args.limit_3d}
    if args.template and (args.input or args.out or any(v is not None for v in limits.values())):cli.error('--template 单独使用')
    try:value=make() if args.template else evaluate(read(args.input or R/'现场复测清单.csv'),limits)
    except (ValueError,KeyError,OSError,OverflowError) as e:cli.error(str(e))
    body=json.dumps(value,ensure_ascii=False,indent=1,allow_nan=False)
    print(body)
    if args.out:
        with args.out.open('x',encoding='utf8') as f:f.write(body+'\n')
