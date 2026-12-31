"""Strict pairwise check 1.0.0 → 1.1.0. No camera fitting here.
Primary values use the reprojections exported from each reopened Blender
scene. Cross combinations and camera-only tests use projection_audit.expected
in double precision with the same stored 3-D landmarks.
"""
import csv,json,math,statistics as st
from pathlib import Path
from collections import Counter
from projection_audit import expected
from project_version import VERSION
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
def data(p):return json.loads((ROOT/p).read_text(encoding='utf8'))
def table(p):
    with (R/p).open('r',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def pct(a,b):return round(100*(1-b/a),4) if a else None
def mean(rows,k):return st.fmean(r[k]for r in rows)
def group(rows):
    if not rows:return {}
    series=['前版‰','本版‰','旧形旧位‰','新形旧位‰','旧形新位‰','新形新位‰']
    keys=sorted(set(r['机位']for r in rows))
    subsets=[[r for r in rows if r['机位']==k]for k in keys]
    def metrics(equal):
        a={k:round(st.fmean(mean(s,k)for s in subsets) if equal else mean(rows,k),7) for k in series}
        a['下降%']=pct(a['前版‰'],a['本版‰'])
        # Averaging the two possible paths apportions their interaction equally.
        a['几何贡献‰']=round((a['旧形旧位‰']-a['新形旧位‰']+a['旧形新位‰']-a['新形新位‰'])/2,7)
        a['机位贡献‰']=round((a['旧形旧位‰']-a['旧形新位‰']+a['新形旧位‰']-a['新形新位‰'])/2,7)
        return a
    reg=sum(r['减少‰']<-.001 for r in rows)
    up=sum(r['减少‰']>.001 for r in rows)
    lowered=sum(mean(s,'减少‰')>.001 for s in subsets)
    worse=sum(mean(s,'减少‰')<-.001 for s in subsets)
    def quant(k):
        vs=sorted(r[k]for r in rows)
        return [round(st.median(vs),6),round(vs[math.ceil(.95*len(vs))-1],6),round(max(vs),6)]
    return {'点数':len(rows),'方向数':len(keys),'等权方向':metrics(True),'等权点':metrics(False),
        '前版中位P95最大‰':quant('前版‰'),'本版中位P95最大‰':quant('本版‰'),
        '点改善持平增大':[up,len(rows)-up-reg,reg],
        '方向改善持平增大':[lowered,len(keys)-lowered-worse,worse],
        '坐标有改动':sum(r['工程坐标变动_m']>.0001 for r in rows),
        '不同坐标数':len(set(r['本版XYZ_m']for r in rows))}
def run(save=True):
    assert VERSION=='1.1.0'
    poses=[data('data/'+f+'_poses.json')for f in ['v100','photo']]
    old,new=poses
    assert len(new)==60 and old.keys()==new.keys()
    source=[table('1.0.0_逐点基线.csv'),table('实景精度逐点.csv')]
    proof=[data('reports/'+f+'.json')['机位']for f in ['1.0.0_复投基线','照片特征复投']]
    def index(raw):
        indexed={(r['机位'],int(r['点号'])):r for r in raw}
        assert len(indexed)==len(raw)==820
        return indexed
    a,b=map(index,source)
    assert a.keys()==b.keys()
    rows=[];delta=0.
    dump=lambda ar:json.dumps([round(float(x),6)for x in ar])
    for k,i in a:
        x,y=a[k,i],b[k,i]
        for field in ('机位','点号','名称','来源组','地物','照片像素','原片','用途','幅面'):
            assert x[field]==y[field],(k,i,field,x[field],y[field])
        w,h=json.loads(x['幅面'])
        obs=json.loads(x['照片像素'])
        assert old[k]['path']==new[k]['path']==x['原片']
        assert old[k]['size']==new[k]['size']==[w,h]
        scale=1000./math.hypot(w,h)
        pts=[];screen=[];e=[]
        for j,v in enumerate([x,y]):
            p=proof[j][k]['特征'][i-1]
            assert p['照片_px']==obs and p['地物']==v['地物']
            loc=p['工程坐标_m'];uv=p['复投_px']
            assert math.dist(loc,json.loads(v['当前版坐标']))<.000002
            assert math.dist(uv,json.loads(v['当前版像素']))<.000002
            calc=expected(poses[j][k],loc)
            delta=max(delta,math.dist(calc,uv))
            pts.append(loc);screen.append(uv)
            err=math.dist(obs,uv)
            assert abs(err*scale-float(v['新误差‰']))<.000001
            e.append(err)
        q=[expected(poses[j][k],pts[n])for j in (0,1)for n in (0,1)]
        r={'机位':k,'点号':i,'方向名称':y['名称'],'地物':x['地物'],'用途':x['用途'],'原片':x['原片'],
           '幅面':x['幅面'],'照片像素':x['照片像素'],
           '前版XYZ_m':dump(pts[0]),'本版XYZ_m':dump(pts[1]),
           '工程坐标变动_m':round(math.dist(*pts),6),
           '前版投影px':dump(screen[0]),'本版投影px':dump(screen[1]),
           '前版差px':round(e[0],5),'本版差px':round(e[1],5),'减少px':round(e[0]-e[1],5),
           '前版‰':round(e[0]*scale,7),'本版‰':round(e[1]*scale,7),'减少‰':round((e[0]-e[1])*scale,7)}
        for label,uv in zip(('旧形旧位‰','新形旧位‰','旧形新位‰','新形新位‰'),q):
            r[label]=round(math.dist(uv,obs)*scale,7)
        rows.append(r)
    assert delta<.05
    verify=[p for p in rows if p['用途']=='verify']
    common=[p for p in rows if p['用途']not in ('verify','mobile')]
    assert len(common)==776 and len(verify)==40
    def view(k):
        parts=[p for p in rows if p['机位']==k]
        assert [p['点号']for p in parts]==list(range(1,len(parts)+1))
        fields=['pos','target','lens','shift_x','shift_y','roll_degrees','panorama']
        return {'名称':new[k]['title'],'机位改动':any(old[k].get(f)!=new[k].get(f)for f in fields),
          '位置移动_m':round(math.dist(old[k]['pos'],new[k]['pos']),6),
          '前版均差px':round(mean(parts,'前版差px'),5),'本版均差px':round(mean(parts,'本版差px'),5),
          '减少px':round(mean(parts,'减少px'),5),'全部':group(parts),
          '留出':group([p for p in parts if p['用途']=='verify'])}
    axes={k:view(k)for k in new}
    assert max(abs(group(s)['等权方向']['前版‰']-v)for s,v in zip([rows,common,verify],[5.14929824,5.157599,6.066505894]))<.00001
    out={'两版':['1.0.0',VERSION],'存档SHA256':[data('reports/'+p+'.json')['重开存档SHA256']for p in ['1.0.0_场景基线','check_final']],
        '定义':'各点取原片读数与重开存档相机复投的欧氏像素距离，除以原片对角线并乘 1000。同一方向先按点平均，再按方向等权。下降为正。变化在 ±0.001‰ 内记为持平。P95 使用最近秩。',
        '分解':'形为同名三维参照点，位包含相机位置、方向和内参。交叉结果用同一双精度实现，四组合计算不再拟合。按两种修改顺序取平均分摊交互影响，正值表示偏差下降。与主表的微小差别来自存档精度和像素取整。',
        '范围':'820 点原片、像素、地物、用途、点号、方向及幅面全部冻结。40 条 verify 未用作本轮调参目标，均来自已有影像，不能替代独立实测。776 点排除 verify 和 mobile，仍含拟合、定位及轮廓点。增补影像另表。',
        '影像复算最大差px':round(delta,7),'用途计数':dict(Counter(p['用途']for p in rows)),
        '全部':group(rows),'非留出非移动':group(common),'留出':group(verify),
        '留出去球场横向':group([p for p in verify if p['机位']!='court_cross']),
        '机位未改':group([p for p in rows if not axes[p['机位']]['机位改动']]),
        '机位变动':group([p for p in rows if axes[p['机位']]['机位改动']]),
        '相机改动方向数':sum(v['机位改动']for v in axes.values()),'分方向':axes,
        '存疑读数':{'air_west/6、7':'二教檐口 3 与 4 可能指向较低楼翼。两个目标对应关系待核。',
             'air_north/9':'立达楼檐口 0 可能指向入口较高体量。','air_north/12':'原标注图书馆西南角。坐标使用第 0 点，按工程朝向在西北侧。以上均保留原标签与读数。'},
        '偏差增大':sorted([p for p in rows if p['减少‰']<-.001],key=lambda p:p['减少‰'])}
    if save:
        (R/'版本精度对比.json').write_text(json.dumps(out,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
        with (R/'版本精度逐点.csv').open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    return out
if __name__=='__main__':
    result=run()
    print('版本对比',result['全部']['等权方向'],result['留出']['等权方向'])
