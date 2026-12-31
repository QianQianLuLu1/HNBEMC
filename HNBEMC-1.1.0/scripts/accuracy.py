"""Compare projected landmarks between the baseline and current project. No fitting is done here."""
from pathlib import Path
from project_version import VERSION
from math import hypot,dist
from collections import defaultdict,Counter
from statistics import fmean,median
import sys,csv,json
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from projection_audit import expected,cylindrical
import sightings

def load(p):return json.loads((ROOT/p).read_text('utf8'))
def point(v):return [round(float(z),6) for z in v]
def project(frame,p):
    x,y,z,_=[sum(a*b for a,b in zip(row,(*p,1))) for row in frame['世界到相机矩阵']]
    w,h=frame['幅面']
    if frame['类型']=='PANO':return cylindrical(x,y,-z,(w,h),frame['成像范围'])
    assert z<0
    x0,x1,y0,y1=frame['成像范围']
    return (w*(-x/z-x0)/(x1-x0),h*(y1+y/z)/(y1-y0))

def stats(rows):
    if not rows:return {}
    before,after,fixed=([p[t] for p in rows]for t in ('旧误差‰','新误差‰','旧形新机位‰'))
    group=defaultdict(list)
    for p in rows:group[p['机位']].append(p)
    equal=[fmean(fmean(p[t]for p in v)for v in group.values())for t in ('旧误差‰','新误差‰')]
    m0,m1,m2=map(fmean,(before,after,fixed))
    def pct(a,b):return round(100*(a-b)/a,2) if a else None
    return {'点数':len(rows),'方向数':len(group),'对照版均值‰':round(m0,5),'当前版均值‰':round(m1,5),
            '按点下降%':pct(m0,m1),'对照版中位‰':round(median(before),5),'当前版中位‰':round(median(after),5),
            '等权方向对照版均值‰':round(equal[0],5),'等权方向当前版均值‰':round(equal[1],5),
            '等权方向下降%':pct(*equal),'旧形新机位均值‰':round(m2,5),'同机位几何变化下降%':pct(m2,m1),
            '改善点数':sum(a-b>.001 for a,b in zip(before,after)),
            '基本持平点数':sum(abs(a-b)<=.001 for a,b in zip(before,after)),
            '偏差增加点数':sum(b-a>.001 for a,b in zip(before,after))}

def main():
    old=load('reports/对照版_照片特征复投.json')
    current=load('reports/照片特征复投.json')
    new=load('reports/新增视角与外景校核.json')['机位']
    frames=load('data/baseline_camera_frames.json')['机位']
    q0=load('data/baseline_poses.json')
    q1=load('data/photo_poses.json')
    bs={b['id']:b for b in load('data/buildings.json')}
    assert len(frames)==len(q0)==47 and set(frames)==set(q0)
    assert current['机位数']==len(q1)>=60 and set(current['机位'])==set(q1)
    assert old['特征点数']==428 and len(old['机位'])==30
    assert not set(q0)-set(q1)
    assert all(q0[k]['size']==q1[k]['size']==frames[k]['幅面'] and q0[k]['path']==q1[k]['path'] for k in frames)
    assert current['复投与拟合记录最大差_px']<.05
    labels=Counter()
    rows=[]
    maxdiff=0.
    by_id=defaultdict(list)
    sequence={}
    def tag(k,name,uv):return k,name,tuple(map(float,uv))
    for k,group in current['机位'].items():
        for i,p in enumerate(group['特征'],1):
            by_id[tag(k,p['地物'],p['照片_px'])].append(p)
            sequence[id(p)]=i
    def take(k,name,uv,xyz):
        t=tag(k,name,uv)
        assert by_id[t],('缺少原始读数或标记已改变',t)
        i=min(range(len(by_id[t])),key=lambda j:dist(xyz,by_id[t][j]['工程坐标_m']))
        return by_id[t].pop(i)
    def add(k,role,source,a,p):
        name=p['地物'];px=p['照片_px']
        diag=hypot(*q1[k]['size'])
        current_xyz=p['工程坐标_m']
        new_uv=p['复投_px']
        err=dist(new_uv,px)
        assert abs(err-p['图像偏差_px'])<.002
        assert dist(new_uv,expected(q1[k],current_xyz))<.05
        row={'机位':k,'点号':sequence[id(p)],'名称':q1[k]['title'],'来源组':source,'用途':role,'地物':name,
              '原片':q1[k]['path'],'幅面':q1[k]['size'],'照片像素':px,
              '对照版坐标':None,'当前版坐标':point(current_xyz),'对照版像素':None,'当前版像素':new_uv,
              '旧偏差px':None,'新偏差px':round(err,4),'旧误差‰':None,'新误差‰':round(err*1000/diag,7),
              '旧形新机位‰':None}
        if a is not None:
            before=project(frames[k],a)
            assert dist(expected(q0[k],a),before)<.05,(k,name,before)
            fixed=expected(q1[k],a)
            e=dist(before,px)
            row.update({'对照版坐标':point(a),'对照版像素':point(before),'旧偏差px':round(e,4),
                  '旧误差‰':round(e*1000/diag,7),'旧形新机位‰':round(dist(px,fixed)*1000/diag,7)})
        rows.append(row)
        labels[role]+=1

    for k,group in old['机位'].items():
        for a in group['特征']:
            xyz,px=a['工程坐标_m'],a['照片_px']
            p=take(k,a['地物'],px,xyz)
            assert p['类别']==a['类别']
            maxdiff=max(maxdiff,dist(project(frames[k],xyz),a['复投_px']))
            add(k,'legacy','沿用读数',xyz,p)
    assert labels['legacy']==428 and maxdiff<.05
    links=sightings.paired(bs)
    for k,grp in new.items():
        linked=links.get(k)
        assert bool(linked)==(k in q0),k
        if linked:assert len(linked)==len(grp['记录'])
        for j,rec in enumerate(grp['记录']):
            uv=rec['读图_px'];xyz=rec['工程XYZ_m']
            p=take(k,rec['地物'],uv,xyz)
            assert dist(xyz,p['工程坐标_m'])<.00001
            oldpt=None
            if linked:
                name,oldpt,newpt,obs,purpose=linked[j]
                assert name==rec['地物'] and tuple(obs)==tuple(uv) and dist(newpt,xyz)<.00001
                assert rec['用途']==purpose
            add(k,rec['用途'],'原方向扩测' if linked else '新方向',oldpt,p)
    assert all(not data for data in by_id.values())
    n=len(rows)
    assert n==current['特征点数']>=820 and len(labels)>=6
    using=[p for p in rows if p['旧误差‰'] is not None]
    verify=[p for p in using if p['用途']=='verify']
    assert len(verify)==labels['verify'] and len(verify)>=40
    original=[p for p in rows if p['用途']=='legacy']
    more=set(q0)-set(old['机位'])
    assert len(more)==17 and all(k in current['机位'] for k in more)
    byview={}
    for k in q1:
        points=[p for p in rows if p['机位']==k]
        assert points and [p['点号'] for p in points]==list(range(1,len(points)+1))
        control=[p for p in verify if p['机位']==k]
        group=[p for p in using if p['机位']==k]
        byview[k]={'标题':q1[k]['title'],'读数':len(points),'用途':dict(Counter(p['用途']for p in points)),
                '同点比较':stats(group),'独立检验':stats(control),
                '沿用读数':stats([p for p in group if p['用途']=='legacy']),
                '本版平均偏差px':round(fmean(p['新偏差px'] for p in points),4),
                '本版平均偏差‰':round(fmean(p['新误差‰'] for p in points),5),
                '最大偏差地物':max(points,key=lambda p:p['新偏差px'])['地物'],
                '最大偏差px':max(p['新偏差px'] for p in points)}
    info=stats(verify)
    # The badminton lines in 46_r have large predecessor discrepancies.
    other=stats([p for p in verify if p['机位']!='court_cross'])
    results={'版本':VERSION,'比较范围':'历史对照。基线为 47 个方向的早期对照版。相邻两版请看版本精度对比.json。15% 为早期内部图像目标。','来源':'只读提取的对照版相机成像范围与世界变换、重开当前工程的复投记录、逐点原片读数。',
        '公式':'各点像素欧氏距离除以原片对角线，再乘 1000。主指标为各方向内检验点均值的等权平均，另列按点均值和中位数。下降比例为相对对照版的变化。',
        '边界':'检验点未参与相机拟合和构件调参，来自相同照片的额外读数。同一场景及同一构件的相邻点可能相关，结果只衡量给定图像上的对应程度，不能推算实地米级误差。',
        '分解':'旧形新机位使用对照版的特征坐标和当前版的相机，同本版结果相比可观察构件位置调整的影响。旧误差与新误差各自使用相应版本机位。',
        '复投检查':'相机参数传递误差单独报告。测图误差、拼接、旧照片时点、相互遮挡、标高估计均可能增加图像残差。小于或等于 0.001‰ 的残差变化当作基本持平。',
        '方向数':len(q1),'全部点数':n,'原方向数':len(q0),'新增方向':sorted(set(q1)-set(q0)),
        '原无测点现已覆盖':sorted(more),'原读数完整保留':True,'原机位复投记录最大复算差px':round(maxdiff,5),
        '重开本版相机最大记录差px':current['复投与拟合记录最大差_px'],'用途计数':dict(labels),
        '沿用读数':stats(original),'共同方向全部点':stats(using),'独立检验':info,
        '检验点不同空间位置数':len({tuple(p['当前版坐标']) for p in verify}),
        '去除球场横向机位的检验':other,'目标下降%':15.,'达到目标':info['等权方向下降%']>=15,
        '逐方向':byview,'全部退步检验点':[p for p in verify if p['新误差‰']-p['旧误差‰']>.001]}
    (R/'实景精度对比.json').write_text(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    with (R/'实景精度逐点.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    write_report(results)
    print('照片方向与读数',len(q1),n,'检验点',info,'去掉球场横向机位',other)
    return results

def write_report(results):
    info=results['独立检验']
    other=results['去除球场横向机位的检验']
    legacy=results['沿用读数']
    common=results['共同方向全部点']
    samples=results['检验点不同空间位置数']
    def table(items):
        a=[f'| 范围 | 点数 | 方向 | 对照版等权 ‰ | {VERSION} 等权 ‰ | 等权下降 | 对照版按点 ‰ | {VERSION} 按点 ‰ |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for name,r in items:
            a.append(f"| {name} | {r['点数']} | {r['方向数']} | {r['等权方向对照版均值‰']:.3f} | {r['等权方向当前版均值‰']:.3f} | {r['等权方向下降%']:.2f}% | {r['对照版均值‰']:.3f} | {r['当前版均值‰']:.3f} |")
        return a
    lines=[f'# 东湖校区历史复核 · 早期对照版至 {VERSION}','',
      '> 本表以 47 个方向的早期工程为基线，包含历次修订的累计变化。与 1.0.0 相比的结果见[本次精修与精度复核](精修与精度复核.md)。早期 15% 目标只用于历史图像对比。','',
      f"在相同照片上的 {info['点数']} 个检验点中，按 {info['方向数']} 个方向等权计算，归一化平均偏差由 {info['等权方向对照版均值‰']:.3f}‰ 降至 {info['等权方向当前版均值‰']:.3f}‰，下降 **{info['等权方向下降%']:.2f}%**。",
      '',results['公式'],results['边界'],'',
      f"上述 {info['点数']} 条留出读数对应 {samples} 处不同的模型坐标，同一处可能出现在不同方向。{info['改善点数']} 条偏差减小，{info['偏差增加点数']} 条偏差增大。去掉旧版错位明显的球场横向全景，剩余 {other['方向数']} 个方向的等权偏差下降 {other['等权方向下降%']:.2f}%。",'',
      f"原有 428 个读数逐个核对了机位、地物、像素和类别。原先缺少完整双向读数的 17 个方向均已补测，另加入 {len(results['新增方向'])} 个新方向。全工程共 {results['方向数']} 个方向、{results['全部点数']} 个读数。新方向没有旧版机位，未参与跨版比较。",
      '','## 构成与敏感性','',
      *table([('[同片留出点](../成果对照.html#measure)',info),('去掉球场横向全景',other),('[沿用 428 点](../成果对照.html#measure/legacy)',legacy),('[共同方向全部读数](../成果对照.html#measure/common)',common)]),
      '','中间三列按方向等权计算，负值表示偏差增加。末两列直接按点平均。球场旧版线位错开较多，单列去掉该方向后的结果以显示其影响。原读数和共同方向汇总包含拟合或定位点，不能作为独立检验。',
      '',f"沿用读数中，{legacy['改善点数']} 点改善、{legacy['基本持平点数']} 点基本持平、{legacy['偏差增加点数']} 点偏差增大。放宽到全部共同方向，三项依次为 {common['改善点数']}、{common['基本持平点数']}、{common['偏差增加点数']}。两个范围互有重叠，不能相加。",
      '',results['分解'],f"固定 {VERSION} 机位比较两套构件坐标时，检验点按点平均从 {info['旧形新机位均值‰']:.3f}‰ 变为 {info['当前版均值‰']:.3f}‰。去掉球场横向全景后，按点平均从 {other['旧形新机位均值‰']:.3f}‰ 变为 {other['当前版均值‰']:.3f}‰。",'',
      '## 分方向检验','',*table([(f"{v['标题']} · {k}",v['独立检验'])for k,v in results['逐方向'].items() if v['独立检验']]),
      '','## 偏差增加的检验点','',results['复投检查'],'']
    for p in results['全部退步检验点']:
        lines.append(f"- [{p['名称']} · {p['地物']}](../成果对照.html#photos/{p['机位']}/p{p['点号']})，从 {p['旧偏差px']:.2f} px 变为 {p['新偏差px']:.2f} px。")
    lines+=['','## 核查方式','',
        f"用对照版工程相机复算原表的最大差为 {results['原机位复投记录最大复算差px']:.5f} px。重开 {VERSION} 工程后，Blender 复投与计算记录最大相差 {results['重开本版相机最大记录差px']:.5f} px。两项只检验相机传递与复算。",'',
        '逐点表的点号从 1 开始，每个方向单独编号。可在离线图册与 Blender 的“东湖”面板按点号定位。东湖柱面航拍在图册内查看。[检验点与存档构件](检验点与存档构件.json)另列留出点对应的模型对象。','',
        '逐点表可按用途筛选。legacy 为旧版读数，fit 用于相机解算，detail 用于构件定位，check 未参与对应的相机解算但可能用于建模，outline 核查既有轮廓，mobile 为可移动物，verify 为同一批照片中的留出读数。',
        '','[逐点 CSV](实景精度逐点.csv)　[分方向 JSON](实景精度对比.json)　[复投记录](照片特征复投.json)']
    (R/'实景精度对比.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':main()
