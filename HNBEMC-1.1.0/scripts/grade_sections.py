"""Exchange site triangles and read local height profiles. Standard library only.

All elevations refer to the local Blender scene. Preserve the underlying land
as a layer of its own. It must not be summed with the pavement to infer area.
"""
from pathlib import Path
from math import hypot,dist,fsum
from struct import pack,unpack
import json,hashlib,csv,io
from project_version import VERSION
ROOT=Path(__file__).resolve().parents[1]
CAD='reports/地形与铺装_工程坐标.dxf'
REPORT='reports/地形与铺装断面.json'
TABLE='reports/地形与铺装断面.csv'
FILES=(REPORT,TABLE,CAD)
LAYERS={
    'land':('T_BASE','原地坪',93),'rise':('T_RISE','起伏地形',94),
    'asphalt':('P_ROAD','沥青道路',9),'roadedge':('P_CURB','路缘石',2),
    'walk':('P_WALK','人行道',151),'avenue':('P_AVENUE','修业大道人行道砖',32),
    'east':('P_SQUARE','东广场石铺',11),'pondwalk':('P_LAKE','环水步道',4),
    'apron':('P_APRON','教学区前坪',31),'link':('P_LINK','东广场通道',5)}
def f32(value):return unpack('<f',pack('<f',value))[0]
def flt(p):return [f32(v)for v in p]


def triangles(read):
    # The site's vertex order was checked on reopening the .blend. Blender
    # stored its locations as float32, co-located paved vertices separately.
    land=read('data/lawnTIN.json')
    top=land['faces'][:land['top']]
    v=[flt(p)for p in land['vertices'][:1+max(max(t)for t in top)]]
    sheets={'land':{'v':v,'f':top}}
    hardscape=read('data/hardscapeFinal.json')
    for k,r in read('reports/几何记录/paved.json').items():
        verts=[flt(p)for p in hardscape[k]['vertices']]
        if r['faces']!=hardscape[k]['faces'] or [p[:2]for p in verts]!=r['readback_xy_m'] or \
            [round(p[2],7)for p in verts]!=r['top_z_m']:
            raise ValueError(k+' 铺装与回读不同')
        sheets[k]={'v':verts,'f':r['faces']}
    link=read('reports/几何记录/site_audit.json')['通道']
    sheets['link']={'v':[flt(q)for q in link],
                    'f':[[i,j,k]for n in (0,2,4)for i,j,k in ((n,n+1,n+3),(n,n+3,n+2))]}
    if set(sheets)!=LAYERS.keys()-{'rise'}:raise ValueError('顶面记录不全')
    return sheets


def faces(sheets):
    for k,r in sheets.items():
        for i,face in enumerate(r['f']):
            p,q,s=(r['v'][v] for v in face)
            key='rise' if k=='land' and max(p[2],q[2],s[2])>0 else k
            yield key,i,p,q,s


def compute(sheets):
    summary={k:dict(图层名=LAYERS[k][0],说明=LAYERS[k][1],三角数=0,平面投影_m2=0.,斜面面积_m2=0.,
                    最低_m=99.,最高_m=-99.,最大坡度百分数=0.,最短高_mm=1.e12)for k in LAYERS}
    slopes=0.;volume=0.
    for key,idx,a,b,c in faces(sheets):
        q=summary[key]
        x,y,z=[n-m for n,m in zip(b,a)]
        u,v,w=[n-m for n,m in zip(c,a)]
        i,j,h=y*w-v*z,u*z-w*x,x*v-y*u
        if h<=0:raise ValueError((key,idx,'反向或零面积'))
        q['三角数']+=1
        q['平面投影_m2']+=h/2
        q['斜面面积_m2']+=hypot(i,j,h)/2
        q['最高_m']=max(q['最高_m'],a[2],b[2],c[2])
        q['最低_m']=min(q['最低_m'],a[2],b[2],c[2])
        q['最大坡度百分数']=max(q['最大坡度百分数'],100*hypot(i,j)/h)
        q['最短高_mm']=min(q['最短高_mm'],1000*h/max(hypot(x,y),hypot(u,v),hypot(u-x,v-y)))
        if key=='rise':
            slopes+=h/2
            volume+=h*(a[2]+b[2]+c[2])/6.
    for k,g in summary.items():
        if not g['三角数'] or g['最短高_mm']<2 or g['最大坡度百分数']>=10.5:raise ValueError((k,g))
        for name,value in g.items():
            if isinstance(value,float):g[name]=round(value,7)
    return summary,round(slopes,5),round(volume,5)


def cases(read,sheets):
    zones=read('reports/草坡与接地.json')['草坡']
    start=0
    # The original zone index is the triangle order in the design and in
    # Blender. Cut through the highest vertex and keep the short horizontal span.
    for i,t in enumerate(zones,1):
        stop=start+t['三角数']
        top=sheets['land']
        used={idx for face in top['f'][start:stop]for idx in face}
        points=[top['v'][j]for j in sorted(used)]
        lo,hi=[(min(q[d]for q in points),max(q[d]for q in points))for d in range(2)]
        x,y,z=max(points,key=lambda q:q[2])
        if abs(z-t['最高点_m'])>.000006:raise ValueError(t['名称'])
        # Traverse a full patch through one of its highest vertices.
        vertical=i in (2,4,7,9)
        a,b=([x,hi[0]],[x,hi[1]])if vertical else ([lo[0],y],[lo[1],y])
        yield {'id':f'G{i:02d}','name':t['名称'],'a':a,'b':b,'peak':z,'basis':t['依据']}
        start=stop
    for key,label,p,q,note in (
        ('P01','修业大道横断面',[-229.12,54.7],[-229.12,72.22],'穿过两侧路缘与步道，查看分区高差。'),
        ('P02','知新楼前坪顺坡',[-53.3,78.],[-53.3,89.0],'由沥青车道进入南门前坪，观察中段线性顺坡。'),
        ('P03','东广场通道纵断面',[155.18,26.],[155.18,100.],'按南北两端接坡和通道八角点核对。')):
        yield {'id':key,'name':label,'a':p,'b':q,'basis':note}


def cut_face(a,b,pts):
    """Clip the horizontal transect to a CCW triangle using edge functions."""
    lower=0.;upper=1.
    for i in range(3):
        x,y,_=pts[i]
        u,v,_=pts[(i+1)%3]
        dx,dy=u-x,v-y
        f=dx*(a[1]-y)-dy*(a[0]-x)
        g=dx*(b[1]-y)-dy*(b[0]-x)
        if f<0 and g<0:return None
        if f<0:lower=max(lower,f/(f-g))
        elif g<0:upper=min(upper,f/(f-g))
        if lower>=upper-1.e-12:return None
    (x,y,z),(r,s,t),(u,v,w)=pts
    det=(r-x)*(v-y)-(s-y)*(u-x)
    slopex=((t-z)*(v-y)-(w-z)*(s-y))/det
    slopey=((r-x)*(w-z)-(t-z)*(u-x))/det
    def h(k):
        return z+slopex*(a[0]+k*(b[0]-a[0])-x)+slopey*(a[1]+k*(b[1]-a[1])-y)
    return lower,upper,h(lower),h(upper)


def runs(sheets,a,b):
    length=dist(a,b)
    if length<1.e-5:raise ValueError('断面两端过近')
    x,y=min(a[0],b[0]),min(a[1],b[1])
    u,v=max(a[0],b[0]),max(a[1],b[1])
    events=set();pieces=[]
    for key,i,p,q,s in faces(sheets):
        if x>max(p[0],q[0],s[0])or u<min(p[0],q[0],s[0])or y>max(p[1],q[1],s[1])or v<min(p[1],q[1],s[1]):continue
        edge=cut_face(a,b,(p,q,s))
        if edge:
            l,h,z,t=edge
            events.update((l,h))
            pieces.append((key,l,h,z,(t-z)/(h-l)))
    cuts=sorted(events)
    result=[]
    for l,h in zip(cuts,cuts[1:]):
        if length*(h-l)<1.e-8:continue
        mid=(l+h)/2.
        cover=[(q0+(mid-i)*slope,k,i,q0,slope)for k,i,j,q0,slope in pieces if i<=mid<=j]
        if not cover:continue
        # On a shared flat edge both incident faces can support the line.
        # Resolve heights within 1 nm by layer name, keeping T_BASE before
        # T_RISE. No averaging across a curb or a step.
        peak=max(row[0]for row in cover)
        _,k,i,q0,slope=min((q for q in cover if q[0]>=peak-1.e-9),key=lambda q:q[1])
        z0=q0+(l-i)*slope;z1=q0+(h-i)*slope
        r=[k,length*l,length*h,z0,z1]
        if result:
            old=result[-1]
            if k==old[0] and abs(old[2]-r[1])<1.e-7 and abs(z0-old[4])<1.e-8 and \
                 abs((old[4]-old[3])/(old[2]-old[1])-slope/length)<1.e-8:
                old[2]=r[2];old[4]=z1
                continue
        result.append(r)
    return [[k,*[round(x,8)for x in rest]]for k,*rest in result]


def dxf(sheets):
    """R12 ASCII DXF, 1 drawing unit = 1 metre. 4th vertex repeats the 3rd."""
    buf=io.StringIO(newline='')
    def group(*codes):
        for code,v in zip(codes[::2],codes[1::2],strict=True):buf.write(f'{code}\r\n{v}\r\n')
    group(999,'HNBEMC '+VERSION+' / EAST NORTH UP / LOCAL METRES / RELATIVE HEIGHTS ONLY',
          0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$MEASUREMENT',70,1,0,'ENDSEC',0,'SECTION',2,'TABLES')
    group(0,'TABLE',2,'LTYPE',70,1,0,'LTYPE',2,'CONTINUOUS',70,0,3,'Solid line',72,65,73,0,40,0.0,0,'ENDTAB')
    group(0,'TABLE',2,'LAYER',70,len(LAYERS)+1)
    for layer,color in [('0',7)]+[(tag,color)for tag,_,color in LAYERS.values()]:
        group(0,'LAYER',2,layer,70,0,62,color,6,'CONTINUOUS')
    group(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES')
    for key,idx,p,q,s in faces(sheets):
        group(0,'3DFACE',8,LAYERS[key][0])
        for i,r in enumerate((p,q,s,s)):
            group(10+i,format(r[0],'.10f'),20+i,format(r[1],'.10f'),30+i,format(r[2],'.10f'))
    group(0,'ENDSEC',0,'EOF')
    return buf.getvalue().encode('ascii')


def make(read):
    sheets=triangles(read)
    summary,area,volume=compute(sheets)
    scenario=list(cases(read,sheets))
    for rec in scenario:
        a,b=rec['a'],rec['b']
        sections=rec['runs']=runs(sheets,a,b)
        rec['length']=round(dist(a,b),7)
        rec['range']=[min(min(t[3:])for t in sections),max(max(t[3:])for t in sections)]
        if abs(fsum(v-u for k,u,v,h,e in sections)-rec['length'])>.00001:
            raise ValueError((rec['name'],'断面不连续'))
        if 'peak'in rec and abs(rec['peak']-max(max(t[3:])for t in sections if t[0]=='rise'))>1.e-6:
            raise ValueError((rec['name'],rec['range'],rec['peak']))
    cad=dxf(sheets)
    report={'版本':VERSION,'工程坐标':'Blender 本地 XYZ，米。X 东、Y 北。Z 相对工程零面，未接入水准基准。',
         '范围':'地形网只取上表面，含零高底面与推估起伏。铺装取七类实模顶面，另将东广场通道三块四边形沿对角线各分为两片。未输出裙边、侧壁、建筑、运动场、树池、种植、局部铺石、标线及路面部件。地形底面可能位于其他模型之下，各图层面积不能相加作为用地面积。',
         '断面':'按工程平面距离分段，以断线与三角形相交位置为端点，在片内线性插值。若同处有底面及铺装，取高者。沿共边等高时，片内数值差不超过十亿分之一米按面类键名排序取首项。超出网格范围不补零。断面变坡点不代表实地测点，断面下方的体积为模型几何量，不能用于工程量核算。',
         '字段':'a、b 为断面起终点。runs 每段依次为面类、起止平距、起止相对高。共享边突变时保留两侧高度。图中竖向放大。',
         'CAD':CAD,'CAD_SHA256':hashlib.sha256(cad).hexdigest(),'CAD顶面数':sum(t['三角数']for t in summary.values()),
         '图层':summary,'起伏投影面积_m2':area,'高于零面的起伏体积_m3':volume,'断面表':scenario}
    return sheets,report,cad


def files(report,cad):
    dest=io.StringIO(newline='')
    csvout=csv.writer(dest)
    csvout.writerow(['断面','名称','面类','CAD层','起点距_m','终点距_m','起点X_m','起点Y_m','起点Z_m',
                     '终点X_m','终点Y_m','终点Z_m','沿线坡度百分数','图册'])
    for rec in report['断面表']:
        a,b=rec['a'],rec['b']
        def point(t):return [round(x+t*(y-x)/dist(a,b),7) for x,y in zip(a,b)]
        for k,u,v,h,g in rec['runs']:
            csvout.writerow([rec['id'],rec['name'],LAYERS[k][1],LAYERS[k][0],u,v,*point(u),h,*point(v),g,
                             round(100*(g-h)/(v-u),6),'#layers/section/'+rec['id']])
    return {REPORT:(json.dumps(report,ensure_ascii=False,indent=1,allow_nan=False)+'\n').encode(),
            CAD:cad,TABLE:dest.getvalue().encode('utf-8-sig')}


def atlas(sheets,report):
    return {'layers':sheets,'options':report['断面表'],'labels':{k:v['说明']for k,v in report['图层'].items()}}


def run():
    sheets,report,cad=make(lambda name:json.loads((ROOT/name).read_bytes()))
    for path,blob in files(report,cad).items():(ROOT/path).write_bytes(blob)
    print('GRADE PROFILE',report['CAD顶面数'],report['起伏投影面积_m2'],len(report['断面表']))
    return report

if __name__=='__main__':run()
