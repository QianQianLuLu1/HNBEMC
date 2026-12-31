"""Offline, auditable site-height comparisons. No web calls or changes to the main mesh."""
from pathlib import Path
import argparse,csv,hashlib,json,math,sys
from survey_check import ROOT,R,local
import numpy as np
import shapely as sh
from shapely.geometry import Polygon, Point, LineString, box
from pyproj import Transformer
from PIL import Image

WINDOW=(293,2902,342,2938)
DSM=ROOT/'data/glo30_window.json'
SRC='https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N28_00_E113_00_DEM/Copernicus_DSM_COG_10_N28_00_E113_00_DEM.tif'
PRODUCT='https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM'
REGISTRY='https://registry.opendata.aws/copernicus-dem/'
SHA='faaedee340ff8f249ebd8c3b99011ca52bb6366b16ec70e829a52b394a9d5ba4'
NOTICE='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'

def load(path):
    return json.loads((ROOT/path).read_text('utf8'))

def save(path,record,indent=1):
    path.write_text(json.dumps(record,ensure_ascii=False,indent=indent)+'\n','utf8')

def crop(source):
    """Recreate the local window from the matching public GeoTIFF if supplied."""
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SHA,'原始瓦片校验不符'
    with Image.open(source) as tif:
        scale,origin,keys=[tif.tag_v2[q] for q in (33550,33922,34735)]
        tags={keys[i]:keys[i+3] for i in range(4,len(keys),4)}
        assert tif.size==(3600,3600) and tif.mode=='F' and tags[1025]==2 and tags[2048]==4326
        assert tuple(scale[:2])==(1/3600,1/3600) and tuple(origin[:5])==(0,0,0,113,29)
        elevations=np.asarray(tif.crop(WINDOW))
    save(DSM,{'产品':'Copernicus DEM GLO-30 Public · N28 E113','来源':SRC,'原件SHA256':SHA,'说明':PRODUCT,
        '数据目录':REGISTRY,'署名':NOTICE,'坐标':'WGS 84 / EPSG:4326，格网点，左上起列向东、行向南，步长 1 角秒。',
        '高程':'EGM2008 / EPSG:3855，单位 m，地表模型包含建筑和植被。仅作大范围对照。',
        '原点经纬度':[113,29],'行列范围_左上含右下不含':WINDOW,'地表高程_m':elevations.tolist()},None)

def dsm_grid():
    source=load(DSM)
    assert source['原件SHA256']==SHA and source['署名']==NOTICE
    a,b,c,d=source['行列范围_左上含右下不含']
    assert (a,b,c,d)==WINDOW
    i,j=np.meshgrid(np.arange(a,c),np.arange(b,d))
    lon,lat=source['原点经纬度']
    e,n=Transformer.from_crs(4326,32649,always_xy=True).transform(lon+i/3600.,lat-j/3600.)
    x,y=local(e,n)
    h=np.asarray(source['地表高程_m'])
    assert h.shape==x.shape and np.isfinite(h).all() and 0<h.min()<h.max()<400
    return x,y,h

def poly(r):
    return Polygon(r['points'],r.get('holes'))

def context():
    return load('data/site.json'),{r['id']:poly(r)for r in load('data/buildings.json')}

def surface(site,buildings):
    x,y,h=dsm_grid()
    geom=sh.points(x,y)
    boundary=poly(site['boundary'])
    domain={'校园底图边界内':boundary,'东湖水面内缩15.5m_窗口内':poly(site['lake']).buffer(-15.5),
        '校园内景观湖':poly(site['pool']),'楼栋轮廓内':sh.union_all(list(buildings.values())),
        '田径场外环内缩14m':Polygon(site['track']['points']).buffer(-14),
        '广场中部窗口':box(160,43,240,85),'新10号公寓主体':buildings[-10],
        '东门局部窗口':box(260,40,293,95)}
    rows={}
    for name,region in domain.items():
        select=sh.contains(region,geom)
        v=h[select]
        rows[name]={'点数':int(v.size),'选区范围XY_m':np.round(region.bounds,3).tolist()}
        if v.size:
            q=np.quantile(v,[0,.1,.5,.9,1])
            rows[name].update(dict(zip(('最小','P10','中位','P90','最大'),np.round(q,3).tolist())))
    assert rows['校园底图边界内']['点数']==332 and rows['新10号公寓主体']['点数']==0
    resolution=[float(np.hypot(np.diff(x,axis=i),np.diff(y,axis=i)).mean())for i in (1,0)]
    return {'署名':NOTICE,'窗口SHA256':hashlib.sha256(DSM.read_bytes()).hexdigest(),'产品说明':PRODUCT,
        '窗口格网点数':int(h.size),'平均列行间距_m':np.round(resolution,3).tolist(),'单位':'米，EGM2008',
        '采样口径':'以 WGS84 原采样点投影到工程 XY，严格按点位是否落入选区统计。分区可以相互包含。没有进行半像素偏移、插值或森林建筑改正。',
        '选区':rows,'限制':'DSM 表面与规划设计标高、模型相对标高的基准和时相不同。全图不作高程平移或地形拟合，不能用于判断单体建筑高度、路面或草坡误差。'}

def markers(source,plan,design):
    records={}
    offset=np.asarray(plan['图面东向北向到工程XY平移_m'])
    scale=np.asarray(plan['像素转图面_每像素米'])
    base=np.asarray(plan['像素转图面_截距_m'])
    zero=round(source['已建宿舍']['图示正负零_m']-.065,3)
    def put(uid,name,px,en,z,method):
        x,y=np.round(en+offset,4).tolist()
        records[uid]={'编号':uid,'名称':name,'定位依据':method,'列_px':px[0],'行_px':px[1],
            '图面Y东_m':round(float(en[0]),4),'图面X北_m':round(float(en[1]),4),
            '工程X_m':x,'工程Y_m':y,'图示标高_m':z,'假定本地Z_m':round(z-zero,3)}
    for i,r in enumerate(plan['图面8点'],1):
        put(f'P{i:02d}',r['位置'],r['原图_px'],np.asarray(r['图示YX_m']),r['图示标高_m'],'图面坐标标注')
    for k,name,u,v,z in design['补充点']:
        put(k,name,[u,v],np.array([u,v])*scale+base,z,'图像点位估读')
    assert len(records)==15
    return records,zero

def xyz(r):
    return r['工程X_m'],r['工程Y_m'],r['假定本地Z_m']

def slopes(pts,design):
    lines=[]
    for a,b,r,length,title in design['坡段']:
        pa,pb=xyz(pts[a]),xyz(pts[b])
        direct=math.dist(pa[:2],pb[:2])
        dz=abs(pa[2]-pb[2])
        gap=dz-r*length/100.
        # A corridor can curve. A discrepancy is a cue to review the original,
        # never an adjustment to dimensions or a survey acceptance test.
        explanation=[]
        if abs(gap)>.02:explanation.append('标注坡长乘坡率与高差相差逾2cm')
        if abs(length-direct)>1:explanation.append('标注长度与两点直距相差逾1m')
        lines.append({'起':a,'止':b,'说明':title,'标注坡率_pct':r,'标注长度_m':length,
             '点间直距_m':round(direct,4),'两端高差绝对值_m':round(dz,3),
             '前者减坡长乘坡率_m':round(gap,5),'提示':explanation})
    assert any(row['起']=='P07' and row['止']=='P08' and len(row['提示'])==2 for row in lines)
    return lines

def alternative(pts):
    from east_ground import sections
    paths=sections(load('data/east_plan.json'))
    q=LineString(paths['公寓南路'])
    a,b,c=[xyz(pts[k])for k in ('P07','P08','P13')]
    gap=q.distance(Point(c[:2]))
    length=q.length-q.project(Point(a[:2]))
    return {'组合':'P07 经 P08 附近双弯到 P13 方向','建模路轴至该支路末端长_m':round(length,3),
       '支路末端距P13_m':round(math.dist(q.coords[-1],c[:2]),3),'P13距支路轴最小_m':round(gap,3),
       '仅按P07与P13高差除标注长度_pct':round((c[2]-a[2])/67.69*100,4),
       '说明':'两端高差可接近图示坡率与坡长之积，但无法同时解释 P08 的 42.75 m，中间涉及转弯和变坡。未据此推算道路标高。'}

def dxf(records,links):
    """Portable R12 DXF. Open as metres. Segments are chords, not alignments."""
    data=[]
    def group(*values):
        for code,val in zip(values[::2],values[1::2],strict=True):
            data.extend([str(code),f'{val:.5f}' if isinstance(val,float) else str(val)])
    def point(pos,i=0):
        group(10+i,pos[0],20+i,pos[1],30+i,pos[2])
    group(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$MEASUREMENT',70,1,
          9,'$PDMODE',70,35,9,'$PDSIZE',40,1.25,0,'ENDSEC',0,'SECTION',2,'TABLES')
    group(0,'TABLE',2,'LTYPE',70,1,0,'LTYPE',2,'CONTINUOUS',70,0,3,'Solid line',72,65,73,0,40,0.0,0,'ENDTAB')
    roles={'0':7,'YX_MARK':4,'PIXEL_MARK':3,'GRADE_CHORD':4,'REVIEW':1,'LABEL':7}
    group(0,'TABLE',2,'LAYER',70,len(roles))
    for key,color in roles.items():group(0,'LAYER',2,key,70,0,62,color,6,'CONTINUOUS')
    group(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    for item in links:
        group(0,'LINE',8,'REVIEW' if item['提示'] else 'GRADE_CHORD')
        point(xyz(records[item['起']]))
        point(xyz(records[item['止']]),1)
    def label(pos,s):
        group(0,'TEXT',8,'LABEL')
        point(pos)
        group(40,1.42,1,s)
    for i,(name,r) in enumerate(records.items()):
        x,y,z=xyz(r)
        group(0,'POINT',8,'YX_MARK' if i<8 else 'PIXEL_MARK')
        point((x,y,z))
        label((x+1.6,y+1.9,z),f"{name}  H={r['图示标高_m']:.2f}  Z={z:+.3f}")
    label((58,119,0),'DONGHU   /   2024 PLAN   /   LOCAL XY IN METRES   /   Z = H - 42.435 (ASSUMED)')
    label((58,114,0),'CHORDS ONLY   /   SEE REVIEW LAYER   /   NOT FOR SETTING OUT')
    group(0,'ENDSEC',0,'EOF')
    (R/'设计标高_工程平面.dxf').write_bytes(('\r\n'.join(data)+'\r\n').encode('ascii'))

def run():
    site,buildings=context()
    source=load('data/plan_readings.json')
    plan=load('reports/规划总图配准.json')
    design=load('data/vertical_readings.json')
    assert source['sha256']==plan['原件SHA256']
    pts,zero=markers(source,plan,design)
    entries=slopes(pts,design)
    with (R/'竖向图读数.csv').open('w',encoding='utf-8-sig',newline='') as csvfile:
        writer=csv.DictWriter(csvfile,list(next(iter(pts.values()))))
        writer.writeheader()
        writer.writerows(pts.values())
    dxf(pts,entries)
    z=[r['图示标高_m']for r in pts.values()]
    stats={'工程平面来源':plan['图纸'],'标高说明':design['建模假定'],'图示标高范围_m':[min(z),max(z)],
        '图示减假定本地Z_m':zero,'读数':pts,'坡段':entries,
        '筛查说明':'两点间直距和坡长不同可以源于弯道、所标范围不同或读数误差。高差相差逾 2 cm 或线长相差逾 1 m 仅作读图提醒，不是行业限差。',
        '坡段需对读数':sum(bool(r['提示'])for r in entries),'公寓南路的另一种对读':alternative(pts),
        '地表':surface(site,buildings),'总图指标':design['图内指标'],
        '底图边界面积_m2':round(poly(site['boundary']).area,2),
        '校内67处轮廓面积合计_m2':round(sum(x.area for x in buildings.values()),2),
        '限制':'OSM 边界、67 处建筑轮廓与规划指标的计量口径不同。部分范围为附属设施和历史地块。禁止用总面积反推整校缩放或判定产权用地。'}
    save(R/'竖向与地表复核.json',stats)
    print('PLANNING HEIGHTS',len(pts),len(entries),stats['坡段需对读数'],stats['地表']['平均列行间距_m'])
    return stats

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--source',type=Path,help='可选，按校验值匹配本地 Copernicus 公开瓦片再提取')
    args=cli.parse_args()
    if args.source:crop(args.source)
    run()
