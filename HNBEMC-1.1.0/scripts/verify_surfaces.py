"""Portable read-back checks used both in the directory and inside the zip.
These inspect the recorded vertices independently of the NumPy build path.
"""
from collections import defaultdict
import json
from statistics import fmean
from math import dist, isclose
from struct import pack,unpack


def metric(triangles):
    least=float('inf')
    worst=0.
    thin=elongated=count=0
    for a,b,c in triangles:
        twice=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if not twice>0:raise ValueError('铺装反向或零面积三角形')
        span=max(dist(a,b),dist(b,c),dist(c,a))
        h=twice/span
        least=min(h,least)
        worst=max(worst,span/h)
        thin+=h<2
        elongated+=span/h>1000
        count+=1
    if not count:raise ValueError('没有可核对的顶面')
    return {'三角数':count,'最短高_mm':round(least,7),'最短高不足2mm':thin,
            '超过1000比1':elongated,'最大长高比':round(worst,5)}


def same(a,b):
    return a.keys()==b.keys() and all(isclose(a[k],b[k],abs_tol=.000011)for k in a)


def turn(read,require,mesh,details,road,digest=None):
    """Check the saved survey of the paired walk, including the far rows."""
    from bend_readings import compare_frames
    result=details['北弯道石铺']
    prev=read('reports/1.0.0_北弯道石铺.json')
    previous=read('reports/1.0.0_拓扑与贴图.json')
    require(prev['前版存档SHA256']==result['前版存档SHA256']==previous['文件SHA256'],'前版弯道读数来源')
    now=result['本版石铺']
    verify=compare_frames(now,prev,require)
    require(result['两版截线对照']==verify,'北弯道两版石铺回投')
    if digest:
        require({k:digest(v['原片'])for k,v in now['机位'].items()}==result['原片SHA256'],'北弯道全景源文件')
    parts=result['连通闭合件数']
    groups=result['分组相交对数']
    require(sorted(parts.values())==[1,1,6,14,16,39] and len(groups)==9 and not any(groups.values()) and
            result['内部非邻接面相交对数']==dict.fromkeys(parts,0),'北弯道连通件或相交')
    for k,n in parts.items():
        q=mesh['ME_'+k]
        require(q['闭合可判件']==n and q['单面边']==0,'北弯道闭合件 '+k)
    joints=result['按板定位']
    require(now['对象'][3:] in joints and len(joints)==2 and all(
            v['垂距读数']==16*sum(v['分材质面数'].values()) and 0<=v['最大差_mm']<=.05 for v in joints.values())
            and sorted(v for d in joints.values() for v in d['分材质面数'].values())==[190,251,760,1140],
            '北弯道石板分缝定位')
    cover=result['林下植被']
    tuft=mesh['ME_北弯道｜树下覆土与落叶']
    natural=cover['与硬质构件相交对数']
    soil,paved=cover['草叶与土上落叶、步道落叶至八道外缘最短净距_m']
    require(soil>2. and paved>=.956 and
            cover['落叶逐顶点承托数']==7*sum(cover['落叶在步道及覆土上']),'弯道两种支承面和跑道净距')
    require(cover['补纵纹乔木']==20 and cover['局部灌木']==85 and len(cover['局部原型叶片数'])==4 and
            all(k in mesh and n>0 for k,n in cover['局部原型叶片数'].items()) and
            cover['草根测点数']==2*cover['草叶片数']>0 and len(cover['落叶在步道及覆土上'])==2 and
            min(cover['落叶在步道及覆土上'])>0 and len(natural)==6 and not any(natural.values()) and
            3*cover['草叶片数']+6*sum(cover['落叶在步道及覆土上'])==tuft['面'] and
            all(0<=d and abs(d-h)<.02 for d,h in zip(cover['承托最大差_mm'],[.001,.38,.35],strict=True)),
            '地被与落叶支承、林下原型')
    garden=result['六角亭']
    require(garden['亭身与屋盖闭合件数']==[16,1] and garden['各件内部相交对数']==[0,0]
            and garden['柱凳桌椅相交对数']==0 and garden['承托测点数']==[348,108] and
            0<=garden['最大承托差_mm']<.05 and garden['屋盖封闭体积_m3']>0,'六角亭承托')
    for q,n in zip(garden['分件'],[16,1],strict=True):
        t=mesh[q['网格']]
        require(not t['单面边'] and t['闭合可判件']==n and t['面']==q['面数']
                and q['最短高_mm']>2,'六角亭连续屋盖及亭柱')
    r=road['Final']['植床与根部开口']
    require(len(r['北弯道余叠_m2'])==9 and not any(r['北弯道余叠_m2'].values()) and
            r['亭基下原人行道_m2']>0 and r['北弯道垫层下原人行道_含题词碑_m2']>125 and
            r['北弯道垫层下保留人行道_m2']==0,'北弯道和亭基铺装')
    step=result['汀步'];seat=result['座凳'];lights=result['场地灯']
    require([sum(q['承托']==k for q in step)for k in ('垫层','原地坪')]==r['林下汀步在垫层及原地面_块']==[23,16] and
            len(step)==39 and all(v['测点数']==5 and abs(v['底心_m'][2]-(.032 if v['承托']=='垫层'else 0.))<.00005 for v in step)
            and seat['支脚数']==12 and seat['测点数']>=60 and len(lights)==2 and
            all(q['外缘至路缘净距_m']>.35 and q['测点数']==25 for q in lights) and
            all(0<=q['最大承托差_mm']<.05 for q in [*step,seat,*lights]),'北弯道林下汀步、座凳或灯基承托')
    trace=read('reports/1.1.0_特征视线.json')
    tower=[q for q in trace['明细'] if (q['机位'],q['点号'])==('north_path','p1')]
    require(len(tower)==1 and tower[0]['地物']=='水塔顶部' and '倒锥形水塔' in tower[0]['场景命中'][0]
            and not tower[0].get('植物命中'),'北弯道水塔顶至相机的植物遮挡')


def sports(read,require,cross,road,digest=None):
    """Recheck the field with ordinary doubles and IEEE single precision."""
    details=read('reports/实体尺寸复核.json')
    mesh={v['网格']:v for v in read('reports/1.1.0_拓扑与贴图.json')['网格记录']}
    history=details['北弯道题词碑']
    roof=mesh['ME_王首道题词碑｜琉璃筒瓦、滴水与起翘屋脊']
    require(history['屋盖闭合件数']==roof['闭合可判件']==1 and not roof['单面边'] and
            history['屋盖面数']==roof['面'] and history['屋盖体积_m3']>0 and
            history['非邻接面相交对数']==[0,0,0] and history['挂板背缝最大差_mm']<=.05 and
            [history[k] for k in ('灰板数','红框数','过沟石板数','瓦当数')]==[24,12,16,52] and
            history['承托采样数']==103 and history['承托高差最大值_mm']<=.05 and
            all(abs(d-6)<=.05 for d in history['过沟缝宽范围_mm']),'题词碑台基、挂板与屋盖')
    require([r['行Y_px']for r in history['瓦垄另读']]==[300,320],'瓦垄照片截线')
    for row in history['瓦垄另读']:
        errors=[abs(x-y) for x,y in zip(row['亮带X_px'],row['实模瓦背投影X_px'],strict=True) if y is not None]
        require(len(errors)==row['可比数']==20 and
                abs(sum(errors)/len(errors)-row['平均绝对横差_px'])<.00051 and
                abs(max(errors)-row['最大绝对横差_px'])<.00051,'题词碑瓦垄横差')
    data=read('data/grounds.json')['football']
    report=data['report']
    pitch=details['足球场']
    field=mesh['ME_足球场_人造草坪']
    coords=data['xyz']
    require(field['面']==len(data['faces']) and field['顶点']==len(coords) and not field['单面边'] and
            pitch['闭合壳体数']==field['闭合可判件']==1 and not pitch['非邻接面相交对数'],'球场壳体')
    directed=set()
    tops=[]
    white=0.
    for face,k in zip(data['faces'],data['colours'],strict=True):
        require(len(face) in (3,4) and k in (0,1,2) and
                all(0<=i<len(coords) for i in face) and len(set(face))==len(face),'球场面索引')
        for a,b in zip(face,face[1:]+face[:1]):
            require((a,b) not in directed,'球场共边同向')
            directed.add((a,b))
        if len(face)==3 and min(coords[j][2]for j in face)>.089:
            require(all(coords[i][2]==(.109 if k==2 else .104)for i in face),'球场草面与白线高差')
            tops.append([coords[i][:2] for i in face])
            if k==2:
                a,b,c=tops[-1]
                white+=((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*.5
    require(all((b,a) in directed for a,b in directed),'球场开口边')
    def triangle_quality(transform):
        return metric([tuple(1000*transform(t)for t in p)for p in tr]for tr in tops)
    actual=triangle_quality(lambda x:unpack('<f',pack('<f',x))[0])
    require(same(triangle_quality(float),report['顶面设计']) and same(actual,report['顶面单精度模拟']) and
            same(actual,pitch['实模顶面']) and actual['最短高_mm']>=2 and not actual['超过1000比1'] and
            len(report['草带面域_m2'])==len(pitch['草带界线Y_m'])+1==17 and
            abs(white-report['白线并集_m2'])<.00001 and abs(white-pitch['白线并集_m2'])<.005 and
            abs(white+sum(report['草带面域_m2'])-pitch['顶面面积_m2'])<.005,'足球场草带与标线')
    nets=pitch['球网']
    require(len(nets)==4 and len({r['名称']for r in nets})==4 and
            sum(v['绳数'] for v in nets)==398 and sum(v['交叉点']for v in nets)==3982
            and all(abs(v['上缘中点下垂_m']-.107)<.0001 for v in nets),'球门及球网')
    turn(read,require,mesh,details,road,digest)
    stand=details['西看台']
    pipes=stand['膜下构造']
    contact=cross['西看台']
    require(len(stand['梯面标高_m'])==2 and all(len(set(l))==16 for l in stand['梯面标高_m']) and
            len(stand['坐席标高_m'])==8 and all(len(set(l))==3 for l in stand['坐席标高_m']) and
            stand['台基与跑道地脚净距_mm']>12 and stand['台唇与跑道净隙_mm']>2.9 and
            len(stand['相交面数对'])==6 and not any(stand['相交面数对'].values()) and
            pipes['连续管肋与拉索']==25 and pipes['保留端盖数']==50 and pipes['自交面及穿膜面相交对数']==[0,0],
            '西看台台基、后墙与膜下构造')
    require(contact['落地截面数']==len(stand['落地外包XY_m'])==11 and
            not contact['毫米网格交叠_m2'] and not contact['内缩0.75mm后交叠_m2'] and
            contact['底部与铺装交叠_m2']<.002 and contact['距路缘石_m']>.29 and
            all(road[k]['西看台']['基座与楼梯及坐席底部_剔除步道_m2']>69 for k in ('Stage','Final')),
            '西看台落地及铺装')


def compare_grids(report,records,readings,hashes,require):
    """Compare 30 800 cells against the full-precision table and source images."""
    grids=report['逐格数据']
    require(len(grids)==len(readings)==77 and
            set(grids)=={key for key,r in records.items()if r['photo']}=={r['机位'] for r in readings},
            '整幅色差方向数')
    require(len({r['原片']for r in readings})==77,'原片重复')
    for row in readings:
        k=row['机位'];r=records[k];q=grids[k];w,h=r['px']
        group='同站补充' if r.get('station') else ('校色原片' if r['areas'] else '其他原片')
        require(all(row[field]==r[name] for field,name in [('原片','photo'),('前版','old'),('本版','new')])
                and json.loads(row['幅面'])==[w,h] and row['名称']==r['name']
                and row['组别']==group and row['机位改动']==str(r.get('moved',False)),k+' 逐图记录')
        for key,size in (('x',w),('y',h)):
            edges=q[key]
            require(len(edges)==21 and edges[0]==0 and edges[-1]==size and
                    all(type(x) is int and x==round(i*size/20) for i,x in enumerate(edges)) and
                    all(b>a for a,b in zip(edges,edges[1:])),k+' 色格边界')
        require(q['sha']=={label:hashes[r[label]] for label in ('photo','old','new')},k+' 色格输入图像')
        boxes=[v['box']for v in r['areas']]
        outer=[20*i+j for i,(u,v) in enumerate(zip(q['y'],q['y'][1:]))
               for j,(a,b) in enumerate(zip(q['x'],q['x'][1:]))
               if not any(a<right and b>left and u<bottom and v>top for left,top,right,bottom in boxes)]
        require(len(outer)==int(row['取样框外整格'])>0,k+' 框外格数')
        for name,label in (('a','前版'),('b','本版')):
            values=q[name]
            require(len(values)==400 and all(type(a) is int and 0<=a<1500000 for a in values)
                    and abs(sum(values)/4000000-float(row[label+'整图格均色差']))<.000051 and
                    abs(sum(values[i]for i in outer)/(len(outer)*10000)-float(row[label+'框外格均色差']))<.000051,
                    k+' '+label+'整幅色差')
    require(report['整图格均色差增加方向']==[r['机位']for r in readings
            if float(r['本版整图格均色差'])>float(r['前版整图格均色差'])],'色差增加方向')
    sets={key:[r for r in readings if r['组别']==key]for key in ('校色原片','其他原片','同站补充')}
    sets['全部']=readings
    sets['未设取色区']=[r for r in readings if r['组别']!='校色原片']
    sets['未设取色区且同机位']=[r for r in sets['未设取色区'] if r['机位改动']=='False']
    require(set(sets)==set(report['分组']),'整幅色差分组')
    for label,group in sets.items():
        summary=report['分组'][label]
        require(summary['完整格数']==len(group)*400 and summary['方向数']==len(group)>0 and
                summary['框外格数']==sum(int(r['取样框外整格'])for r in group),label+' 全幅格数')
        for measure in ('整图格均色差','框外格均色差','RGB平均绝对差'):
            old,new=([float(r[v+measure])for r in group]for v in ('前版','本版'))
            a,b=round(fmean(old),5),round(fmean(new),5)
            n=sum(x>y for x,y in zip(old,new))
            m=sum(x<y for x,y in zip(old,new))
            require(summary[measure]=={'1.0.0':a,'1.1.0':b,'下降%':round((a-b)*100/a,3),
                    '下降持平升高':[n,len(group)-n-m,m]},label+' '+measure)
    return len(grids)*400


def fascia(report,digest,require):
    """Check the exact files, sample dimensions and distances used in the report."""
    require(report['机位']=='stand_front' and report['原幅面']==[1280,651] and
            report['两框左上及右下_px']==[[8,386,475,419],[773,388,1234,416]],'看台砖纹取样')
    rows=report['频谱']
    def periods(name,filename):
        data=rows[name]
        require(data['来源']==filename and data['SHA256']==digest(filename),'看台砖纹对应图像')
        values=[r[key][0]['周期_px']for r in data['左及右']for key in ('横向','竖向')]
        require(len(values)==4 and all(3<=t<=20 for t in values),'看台砖纹周期')
        return values
    base=periods('原片','references/campus_photos/stand_front.jpeg')
    for name,path in [('前版','assets/v100'),('本版','reports/实拍复核')]:
        current=periods(name,path+'/REF_stand_front.png')
        error=sum(abs(a-b)for a,b in zip(base,current,strict=True))/4
        require(abs(error-rows[name]['四处主峰周期平均绝对差_px'])<.0000051,'看台砖纹主峰周期平均绝对差')
    return rows


def street(read,require):
    base=read('reports/几何记录/site_audit.json')['沿路支承']
    stats=read('reports/沿路设施承托.json')
    summary=read('reports/路网与公共设施实模.json')['沿路设施承托']
    require(stats['通过'] and all(stats[key]==v for key,v in summary.items()),'沿路支承记录与路网汇总')
    mesh={v['网格']:v for v in read('reports/1.1.0_拓扑与贴图.json')['网格记录']}
    raw=base['原型']
    total=[sum(v['面'] for v in raw.values()),sum(v['面']*v['实例']for v in raw.values())]
    require(stats['独立网格']==len(raw)==11 and stats['实模对象']==sum(v['实例']for v in raw.values())==94
            and total==stats['独立与展开面数'] and all(mesh[k]['闭合可判件']==v['连通闭合件'] and
                mesh[k]['面']==v['面'] and mesh[k]['顶点']==v['顶点'] and not mesh[k]['单面边']
                and not v['件内非邻面相交'] for k,v in raw.items()),'沿路设施原型')
    alltags=[r['properties']for r in read('reports/GIS/设施底座.geojson')['features']]
    tags={(q['类型'],q['组内序号']):q for q in alltags if q['位置']=='沿路'}
    require(len(tags)==len(base['实模'])==len(stats['逐组'])==stats['沿路底座或支脚组']==97,'沿路底座')
    def check_foot(outline,item):
        twice=sum(x*v-y*u for (x,y),(u,v)in zip(outline,outline[1:]+outline[:1]))
        require(item['通过']and item['上穿面积_m2']==0 and item['无承托面积_m2']==0
                and 0<=item['最大贴合差_mm']<=.05 and len(item['承托面'])==1 and
                abs(abs(twice)*.5-item['投影面积_m2'])<1.e-8,'沿路底面覆盖或支承不一致')
    count=0
    for r,v in zip(base['实模'],stats['逐组'],strict=True):
        p=tags[r['类型'],r['组内序号']]
        require(v['通过'] and r['网格']==v['网格']==p['共享网格'] and r['对象']==v['对象']==p['对象'] and
                v['底标高_m']==p['底座相对Z_m']==r['底标高_m'] and
                v['支脚数']==p['实模支脚数']==len(r['底面XY_m'])==len(v['支脚']),'沿路支脚与 GIS')
        for outline,foot in zip(r['底面XY_m'],v['支脚'],strict=True):
            check_foot(outline,foot)
            count+=1
    require(count==stats['实模支脚数']==148 and len(base['树池'])==stats['树池数']==len(stats['树池'])==36
            and stats['偏心超过1mm树池数']==sum(p['偏心_m']>.001 for p in stats['树池'])==2,
            '支脚与树池数量')
    for a,b in zip(base['树池'],stats['树池'],strict=True):
        require(a['乔木']==b['乔木'] and b['通过'] and b['根部高差_mm']<.05,'修业大道树池树根')
        check_foot(a['树池底面XY_m'],b['底部'])


def paint(read,require,digest=None):
    """Validate saved coordinates, triangle quality and actual mounting outlines
    from the release itself, without GEOS, Blender or access to project files.
    """
    from collections import Counter
    from road_paint import OUTER
    from road_frame import GROUND_Z
    from road_fittings import UNITS
    raw=read('reports/几何记录/west_audit.json')
    record=read('reports/西门场地实模复核.json')['路面标线与排水件']
    bases=raw['路面附属']
    district=read('data/district.json')
    join=record['两区接缝']
    for step in (join,join['毫米网格接缝']):
        contacts=step['道路接点']
        require(step['道路接点数']==len(contacts)==len({tuple(q['窗口交点_m'])for q in contacts})==30 and
                step['道路接点最小内切半径_m']==min(q['到路面外沿平距_m']for q in contacts)>2 and
                not any(step['分区交叠_m2'].values()) and step['沥青共边_m']>195,
                '路网分界接缝')
    require(join['原底图与狭缝']==district['frame_history'] and
            set(GROUND_Z)==set(bases['远景铺装'])==set(join['远景顶面']),'远景铺装记录')
    for k,sheet in bases['远景铺装'].items():
        original=district['surfaces'][k]
        v=sheet['xyz']
        require([[round(x,3),round(y,3)]for x,y,z in v]==original['points'] and
                all(abs(z-GROUND_Z[k])<.00001 for x,y,z in v) and
                sheet['tris']==original['faces'],'远景铺装存档 '+k)
        q=metric(([(v[i][0]*1000,v[i][1]*1000)for i in f]for f in sheet['tris']))
        require(same(q,join['远景顶面'][k]) and q['最短高_mm']>2 and q['最大长高比']<1000,'远景铺装形状')
    spec=read('data/avenue_markings.json')
    measured={**raw['标线网格'],OUTER:bases['远景标线']}
    require(len(spec)==9 and set(spec)==set(raw['标线网格']) and
            record['通过'] and measured.keys()==record['逐组'].keys() and
            record['整组重复覆盖_m2']==0,'道路标线分组和重复覆盖')
    total=0.
    for name,row in measured.items():
        src=spec[name] if name!=OUTER else district['paint']
        require(row['xy']==src['points'] and row['tris']==src['faces'],'道路标线存档三角网 '+name)
        shape=record['逐组'][name]
        pts=[(x*1000,y*1000)for x,y in row['xy']]
        q=metric(([pts[i]for i in f]for f in row['tris']))
        require(same(q,{k:shape[k]for k in q}) and q['最短高_mm']>2 and q['最大长高比']<=1000 and
                not shape['沥青外_m2'] and shape['距沥青外沿_m']>0 and
                abs(shape['面积_m2']-src['area'])<.0000011,'道路标线范围或形状 '+name)
        total+=shape['面积_m2']
    prior=record['原分段标线']
    require(abs(total-record['标线总面积_m2'])<.00001 and prior['盒体面数']==prior['分段数']*6
            and prior['沥青外_m2']>prior['路缘上_m2']>0 and prior['重复覆盖_m2']>0
            and prior['盒体面数']>record['新路侧四组面数']==sum(len(spec[k]['faces'])for k in list(spec)[5:]),
            '新旧标线面数与面积')
    soles=bases['底面']
    tally=Counter(q['对象']for q in soles)
    require(tally==record['部件数'] and [tally[k]for k in UNITS]==[14,36,23,13,4,14] and
            record['底面数']==len(record['部件逐项'])==len(soles)==104 and
            record['部件间最小净距_m']>.06 and
            record['最小标线净距_m']==min(q['标线净距_m']for q in record['部件逐项'])>.02,'路面部件数量与净距')
    for base,row in zip(soles,record['部件逐项'],strict=True):
        pts=base['底面XYZ_m']
        twice=sum(x*v-y*u for (x,y,z),(u,v,w)in zip(pts,pts[1:]+pts[:1]))
        require(row['对象']==base['对象'] and row['通过'] and len({ob for ob,mat in row['承托面']})==1 and
                not row['无承托面积_m2'] and not row['上穿面积_m2'] and
                0<=row['最大贴合差_mm']<=.05 and abs(abs(twice)*.5-row['投影面积_m2'])<1e-8
                and dist(row['中心XYZ_m'],[fmean(v)for v in zip(*pts)])<.000001,
                '道路部件支承或底面中心 '+base['对象'])
    from check_road_gaps import compare
    compare(read,require,record,bases,measured,UNITS,digest)
    return record


def check(read,require,digest=None):
    """read() takes a path relative to the project and returns decoded JSON."""
    road=read('reports/道路分区与连通.json')
    cross=read('reports/地理图层复核.json')['分层交叉检查']
    parts=read('reports/几何记录/paved.json')
    origin=cross['铺装原点']
    points=defaultdict(list)
    recovered=[]
    def f32(x):
        return unpack('<f',pack('<f',x))[0]
    for stage in ('Stage','Final'):
        layers=read('data/hardscape'+stage+'.json')
        quality=road[stage]['细面处理']
        faces=[]
        require(len(layers)==len(parts)==7 and layers.keys()==parts.keys(),stage+' 铺装分类')
        for key,part in layers.items():
            verts=part['vertices']
            xy=[(round(x*1000),round(y*1000))for x,y,z in verts]
            faces.extend([[xy[i]for i in f]for f in part['faces']])
            if stage=='Stage':continue
            saved=parts[key]
            raw=saved['readback_xy_m']
            require(saved['faces']==part['faces'] and len(verts)==len(raw)==len(saved['vertices']),key+' 铺装面序号')
            for pt,(x,y,z),tag in zip(raw,verts,saved['vertices'],strict=True):
                require(pt==[f32(x),f32(y)] and tag==[x,y],key+' 共享坐标')
                points[(x,y)].append((key,pt))
            recovered.extend([[(raw[i][0]*1000,raw[i][1]*1000)for i in f]for f in saved['faces']])
        measured=metric(faces)
        require(same(measured,quality['调整后']) and quality['各轮读数'][-1]==quality['调整后'] and
            measured['三角数']==sum(v['顶面三角数']for v in road[stage]['铺装'].values()) and
            measured['最短高_mm']>2 and measured['最大长高比']<=1000 and
            quality['覆盖对称差_m2']<.002 and quality['新增覆盖落入保留区_m2']==0,stage+' 铺装细面检查')
    shared=[g for g in points.values()if len({k for k,p in g})>1]
    actual=metric(recovered)
    require(len(shared)==origin['跨区共有平面点']>0 and all(len({tuple(p)for k,p in g})==1 for g in shared)
            and origin['存档共有点最大差_mm']==0 and not cross['分区交叠_m2'] and
            same(actual,origin['存档铺装顶面']) and not actual['最短高不足2mm'] and not actual['超过1000比1'],
            '七类铺装存档接缝和三角形形状')
    hall=read('reports/check_final.json')['阳光服务大厅']
    detail=read('reports/check_detail.json')['阳光服务大厅']
    site=cross['阳光服务大厅']
    require(hall['通过'] and all(hall[k]==v for k,v in detail.items()) and len(hall['门额'])==6 and
            hall['门额字面射线数']>0 and hall['红色饰面采样数']==36 and hall['楼体遮挡数']==0 and
            hall['汀步块数']==33 and hall['汀步支承采样数']==132 and hall['板底与草面最大差_mm']<.01 and
            len(hall['树池'])==len(site['树干到铺装开口边沿_m'])==8 and hall['树池最大轴差_mm']<.1 and
            len(hall['树带另读'])==7 and site['草皮平面面积_m2']>0 and
            len(site['与铺装交叠_m2'])==7 and not any(site['与铺装交叠_m2'].values()),'阳光服务大厅、汀步和草坪')
    sports(read,require,cross,road,digest)
    street(read,require)
    paint(read,require,digest)
    return origin,site,hall
