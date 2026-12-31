"""Derive the follow-up index from the same readbacks as the released model.

No network, Blender or third-party libraries. Selection thresholds here only
help reviewers locate changes, never classify a field observation as passing.
"""
from collections import Counter
import csv
import io
import json
from pathlib import Path


ROOT=Path(__file__).resolve().parents[1]
INDEX='reports/待复核事项索引.csv'
PLAN='后续开发规划.md'
COLUMNS=('规划编号','类别','定位编号','部位或对象','当前状态与疑点','建议下一步','数值','量纲和含义',
         '模型X_m','模型Y_m','模型Z_m','工程内定位','依据文件')


def export(read):
    def report(name):
        return json.loads(read('reports/'+name+'.json'))
    def table(name):
        return csv.DictReader(io.StringIO(read('reports/'+name+'.csv').lstrip('\ufeff')))
    output=io.StringIO(newline='')
    writer=csv.writer(output,lineterminator='\n')
    writer.writerow(COLUMNS)
    counts=Counter()
    ids=set()
    atlas='成果对照.html'
    plan=read(PLAN)
    def put(code,kind,key,part,status,action,source,place='',value='',meaning='',xyz=()):
        task=f'P1-{code:02d}'
        if task not in plan or (kind,key) in ids or len(xyz)>3:
            raise ValueError((task,kind,key))
        counts[kind]+=1
        ids.add((kind,key))
        link=atlas+place if place.startswith('#') else place
        row=[task,kind,key,part,status,action,value,meaning,*xyz,*(['']*(3-len(xyz))),link,'reports/'+source]
        if len(row)!=len(COLUMNS) or any(isinstance(x,str) and x.startswith(('=','+','@')) for x in row):
            raise ValueError((kind,key))
        writer.writerow(row)

    for r in table('白模编号与楼栋复核'):
        ident=r['白模编号']
        put(1,'楼栋','B'+ident,r['展示名或位置说明'],r['待核项'],'按编号确认实物并留存竣工或现场来源',
            '白模编号与楼栋复核.csv','#map/'+ident,r['主体参考高_米'],'参考高度 m',
            (r['质心X_米'],r['质心Y_米']))
    plan_xy=report('规划总图配准')
    for j,r in enumerate(plan_xy['未参与平移的路口'],1):
        put(2,'路口','R0'+str(j),r['名称'],'图纸与底图不一致，列出底图坐标','复核改线日期，实测同义的路轴交点',
            '规划总图配准.json','#survey/plan',r['平面距离_m'],'图源平面距离 m',r['对应底图_m'])
    gate=plan_xy['东门']
    put(2,'题名石','R03','东门题名石','图示线心与建模中心有差异','分别测定中心、外边及花坛轮廓',
        '规划总图配准.json','#revision/gate_east/all/photo',gate['题名石中心读图差_m'],'图源平面距离 m',gate['题名石建模中心XY_m'])
    for r in report('竖向与地表复核')['坡段']:
        if r['提示']:
            put(3,'图示坡段',r['起']+'-'+r['止'],r['说明'],'、'.join(r['提示']),'核对坡长、坡向与两端水准高差',
                '竖向与地表复核.json','reports/竖向图读数.csv',r['标注坡率_pct'],'图示坡率 %')
    for r in report('地形与铺装断面')['断面表']:
        if r['id'].startswith('G'):
            put(3,'草坡',r['id'],r['name'],'估算起伏，平面坐标为断面起点','补测坡顶坡脚与变坡点',
                '地形与铺装断面.json','#layers/section/'+r['id'],round(r['peak'],5),'模型断面峰值 m',r['a'])
    air=report('窗组与曲面复核_final')['外机']
    for building,r in sorted(((k,q)for k,v in air['逐台'].items()for q in v if q[5]>1.),key=lambda k:-k[1][5]):
        put(4,'通用外机',r[0],building,'本版排布时柜心移动超过 1 m','按实例名定位，补拍并核对设备规格、挂架及层位',
            '窗组与曲面复核_final.json','blender/HNBEMC-1.1.0.blend',r[5],'柜心三维位移 m',r[1:4])
    trees=json.loads(read('reports/GIS/乔灌木.geojson'))['features']
    for f in sorted(trees,key=lambda f:-f['properties']['本轮平移_m']):
        p=f['properties']
        if p['本轮平移_m']>.001:
            ident='t'+str(f['id'])
            put(4,'植株调整',ident,p['对象'],('界内或界上' if p['校界内'] else '界外配景')+'，为避障或承托重排',
                '先确认是否属于范围，再核对植株位置与冠幅','植株位置与承托.csv','#layers/'+ident,p['本轮平移_m'],
                '模型平移 m',(p['X_m'],p['Y_m'],p['原点相对Z_m']))
    put(5,'几何范围','T01','楼翼和附属构件','未穷举同一物体内构件、跨楼附件和完全包含',
        '按连通件补充包含、交叉与有意贴合分类','楼翼接缝复核_final.json','reports/楼翼与支座修正对照.svg')
    for r in report('版本精度对比')['偏差增大']:
        key=r['机位']+'/p'+str(r['点号'])
        put(6,'原读数增大',key,r['方向名称']+' · '+r['地物'],'等权统计中单点增量超过 0.001‰',
            '核查同名点、遮挡和相机，保留旧读数','版本精度逐点.csv','#revision/'+key+'/photo',
            round(-r['减少‰'],7),'像面差增加量 ‰',json.loads(r['本版XYZ_m']))
    for r in table('照片视线交会'):
        ok=bool(r['中点至模型_m'])
        put(6,'双向交会',r['地图索引'].removeprefix('#layers/cross/'),r['地物一']+' / '+r['地物二'],
            '由建模用照片推算，待核对同名部位' if ok else '夹角不足 10°，不报告深度',
            '独立核对视线与部位定义' if ok else '补拍不同站位，增加交会角度',
            '照片视线交会.csv',r['地图索引'],r['中点至模型_m'] if ok else r['交会锐角_deg'],
            '交会中点至模型 m' if ok else '交会锐角 °')
    for r in report('取色区域与存档表面')['区域']:
        if r['材质分组'][0][2]<25:
            key=r['机位']+'/'+r['编号']
            put(7,'混合取色框',key,r['区域'],'没有同一对象与材质组合覆盖过半格心',
                '先看首交表面、遮挡及光照，避免整体偏色','取色区域与存档表面.json','#revision/'+key+'/photo',
                r['材质分组'][0][2],'最大分组格数')
    for i,r in enumerate(table('材质照片色差'),1):
        d=round(float(r['本版色差'])-float(r['前版色差']),5)
        if d>0:
            key=r['机位']+'/c'+str(i)
            put(7,'固定区色差增大',key,r['区域'],'固定取色区与原片的色差增加',
                '核对局部色样、曝光、材质与表面归属','材质照片色差.csv','#revision/'+key+'/photo',d,'ΔE00 增加量')
    frame=report('全幅颜色复查')
    for r in table('全幅颜色逐图'):
        key=r['机位']
        if key not in frame['整图格均色差增加方向']:continue
        d=round(float(r['本版整图格均色差'])-float(r['前版整图格均色差']),5)
        put(7,'整幅色差增大',key,r['名称'],'全幅格均色差增加','检查差值最大区域及光照、遮挡和跨期变化',
            '全幅颜色逐图.csv','#revision/'+key+'/cells/photo',d,'ΔE00 增加量')
    for label,total in [('通用外机',air['柜心位移超1m']),('植株调整',report('植被承托与净空')['平移超过1mm株数']),
            ('原读数增大',66),('双向交会',124),('图示坡段',4),('草坡',10),('楼栋',67),
            ('整幅色差增大',len(frame['整图格均色差增加方向'])),('固定区色差增大',report('材质照片色差')['全部']['升高'])]:
        if counts[label]!=total:raise ValueError((label,counts[label],total))
    return '\ufeff'+output.getvalue(),dict(counts)


def verify(read,page,items):
    content,counts=export(read)
    if content!=read(INDEX):raise ValueError('待复核事项索引须按最新资料刷新')
    urls={'#survey/plan'}
    urls.update('#map/'+b['tag'] for b in page['buildings'])
    urls.update('#layers/section/'+r['id']for r in json.loads(read('reports/地形与铺装断面.json'))['断面表'])
    urls.update('#layers/cross/'+r['号']+'/'+str(j+1) for r in
        json.loads(read('reports/照片视线交会.json'))['逐处'] for j,_ in enumerate(r['组合']))
    layer=json.loads(read('assets/map-data.js').strip().removeprefix('window.CAMPUS_MAP=').removesuffix(';'))
    trees={'#layers/'+f['id']:f['p']['对象'] for f in layer['map']['t']['rows']}
    urls.update(trees)
    for r in page['revision']['rows']:
        parts=['all',*(p['id'] for p in r['points']+r['areas'])]
        if 'grid' in r:parts.append('cells')
        if r['photo']:urls.update(f"#revision/{r['id']}/{key}/photo"for key in parts)
    for row in csv.DictReader(io.StringIO(content.lstrip('\ufeff'))):
        place=row['工程内定位']
        part=place.removeprefix('成果对照.html')
        if row['依据文件'] not in items or (place not in items and (part==place or part not in urls)):
            raise ValueError(('定位或资料缺失',place,row['依据文件']))
        if part in trees and trees[part]!=row['部位或对象']:
            raise ValueError(('植株定位不一致',place))
    return counts


if __name__=='__main__':
    doc,summary=export(lambda s:(ROOT/s).read_text('utf8'))
    (ROOT/INDEX).write_bytes(doc.encode())
    print(INDEX,sum(summary.values()),summary)
