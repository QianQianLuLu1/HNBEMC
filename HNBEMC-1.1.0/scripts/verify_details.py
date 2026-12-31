"""Portable consistency checks for the per-instance readbacks. No Blender dependency."""
import hashlib,json

def inspect_details(stage,scene,read,check):
    import math
    from canopy import sunlight
    history=read('reports/1.1.0_外装修改前.json')
    src=json.loads(history)
    path='reports/窗组与曲面复核_'+stage+'.json'
    raw=read(path)
    data=json.loads(raw)
    summary=scene['窗组与曲面']
    prior=read('reports/1.1.0_外机修改前.json')
    oldac=json.loads(prior)
    ac=data['外机']
    check(hashlib.sha256(prior).hexdigest()==ac['旧记录SHA256'] and
          len(ac['逐台'])==oldac['楼栋对象']==ac['楼栋对象']==23 and set(oldac['逐台'])==set(ac['逐台']),
          stage+' 通用外机承载对象')
    units=[]
    for name,rs in ac['逐台'].items():
        oldrs=oldac['逐台'][name]
        check(len(rs)==len(oldrs)>0 and all(
              r[0]==f"AC_{name.rsplit('_',1)[1]}_{i:03d}" and
              abs(math.dist(r[1:4],b[1:4])-r[5])<.000002 and
              .8<=r[4]<=1 and r[6]==r[7]==0 and 0<=r[8]<.1 and 1<=r[11]<=r[10]<=2
              for i,(r,b) in enumerate(zip(rs,oldrs),1)),stage+' 外机位置、支承与净空 '+name)
        units.extend(rs)
    initial=[r for rs in oldac['逐台'].values() for r in rs]
    check(len(units)==summary['外机']==ac['台数']==oldac['台数']==907 and
          sum(r[6]>0 for r in initial)==oldac['箱体内有主体三角面的台数']==537 and
          oldac['托臂与箱底脱开处数']==sum(x>.1 for r in initial for x in r[7:])==1814 and
          ac['共享网格']==1 and ac['独立面']==230 and ac['独立顶点']==332 and
          ac['减振垫']==3628 and ac['背板数']==1814 and ac['每台闭合部件']==28 and
          ac['箱体内有主体三角面的台数']==ac['整机包围盒内有主体三角面的台数']==ac['实例间有向包围盒穿入']==0 and
          ac['柜心位移超1m']==sum(r[5]>1 for r in units) and ac['柜心位移最大_m']==max(r[5] for r in units) and
          ac['背板平面偏差上界_mm']==max(r[8] for r in units),stage+' 外机拆分与接触检查')
    check(hashlib.sha256(raw).hexdigest()==summary['SHA256'] and stage==data['阶段'] and
          hashlib.sha256(history).hexdigest()==data['修改前记录SHA256'] and
          data['修改前存档SHA256']==src['存档SHA256']==json.loads(read('reports/1.1.0_楼翼修改前.json'))['存档SHA256'],
          path+' 与重开记录或旧存档不符')
    old=src['窗组'];now=data['窗组']
    check(len(old['逐组'])==old['对象']==now['对象']==66 and
          set(old['逐组'])==set(now['逐组']),stage+' 窗组对象')
    before=after=0
    for name,rows in now['逐组'].items():
        baseline=old['逐组'][name]
        check(len(rows)==len({a[1]for a in rows})==len({a[0]for a in rows})==len(baseline) and
            {a[0]for a in rows}=={a[0]for a in baseline} and all(
            0<r[2] and r[3]>0 and r[4]==r[3]*2-4 and r[5]==0 and 0<=r[6]<.1 and 0<=r[7]<.1 and
            r[8]>=2 and all(x in (0,1)for x in r[9:12]) for r in rows),
            stage+' 对应窗组、闭合三角面或尺寸 '+name)
        before+=sum(r[-1]for r in baseline)
        after+=sum(a[5]for a in rows)
    all_rows=[a for group in now['逐组'].values()for a in group]
    check(len(all_rows)==old['窗组']==now['闭合窗组']==summary['窗组']==4813 and
        old['六件间穿入对数']==now['对应改前六件间穿入对数']==before==62569 and
        now['内部非邻面相交三角对']==summary['内部非邻面相交三角对']==after==0,stage+' 窗组计数')
    for index,key in enumerate(('面','顶点','三角形','内部非邻面相交三角对','基准中心最大差_mm',
                               '宽高最大差_mm','三角形最短高_mm','带百叶','带开启扇','带一体窗台'),2):
        reduce=max if index in (6,7) else min if index==8 else sum
        check(now[key]==reduce(v[index]for v in all_rows),stage+' 窗组汇总 '+key)
    if stage=='final':
        g=data['球罩']
        check(g['灯杆']==16 and g['球罩']==src['球罩']['球罩']==80 and
            g['顶点半径最大差_mm']<.002 and 0<g['弦面内缩上界_mm']<1<src['球罩']['弦面内缩上界_mm'],'五球灯球罩')
        leaves=data['叶片']['两组']
        check(sum(v['株数']for v in leaves.values())==151 and sum(v['网格数']for v in leaves.values())==7 and
            len(data['枝冠调整'])==10,'树木实例与共享原型')
        for key,q in leaves.items():
            prior=src['叶片']['两组'][key]
            check(q['展开叶片数']==prior['展开叶片数'] and q['叶半面离平面上界_mm']<.02 and
                  q['展开叶片数']>=q['长宽均在参考区间的叶片数']>prior['长宽均在参考区间的叶片数'] and
                  76.2<=q['叶长_mm'][2]<=152.4 and 25.4<=q['叶宽_mm'][2]<=76.2,key+' 叶片形态')
        instant=json.loads(read('data/photo_poses.json'))['avenue']['captured']
        solar=data['修业大道太阳方向']
        check(solar['原图时间']==instant and math.dist(solar['入射方向'],sunlight(instant))<1.e-8 and
              abs(solar['高度角_deg']-39.77)<.01,'修业大道太阳模拟')
    return data
