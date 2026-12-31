"""Read the actual surfaces of two internal snapshots and plot at fixed scales."""
import sys,json,hashlib
from html import escape
from pathlib import Path
from itertools import combinations
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
import shapely as sh
from project_version import VERSION

HISTORY=ROOT/'reports/1.1.0_路面修改前.json'
R=ROOT/'reports'
def read(path):return json.loads(path.read_bytes())
def polygons(rows):return [sh.Polygon(np.asarray(p)[:,:2]) for p in rows]

def prior():
    a=read(HISTORY)
    boxes=[g for rows in a['分段标线'].values()for g in polygons(rows)]
    assert len(boxes)==935 and all(q.is_valid for q in boxes)
    strips=sh.union_all(boxes)
    road,kerb=[sh.union_all(polygons(a['承托与路缘'][k]))for k in ('道路','路缘石')]
    paint={'分段':strips}
    paint.update({k:sh.union_all(polygons(v))for k,v in a['修业大道与西门'].items()})
    pads=[g for rows in a['部件底面'].values()for g in polygons(rows)]
    assert len(pads)==104 and all(p.is_valid for p in pads)
    ink=sh.union_all(list(paint.values()))
    conflict=[p.intersection(ink)for p in pads if p.intersects(ink)]
    contact=[p.intersection(q)for p,q in combinations(pads,2)if p.intersects(q)]
    stats={'存档SHA256':a['存档SHA256'],'修改前记录SHA256':hashlib.sha256(HISTORY.read_bytes()).hexdigest(),
           '分段数':len(boxes),'盒体面数':6*len(boxes),'顶面投影并集_m2':round(strips.area,6),
           '重复覆盖_m2':round(sum(p.area for p in boxes)-strips.area,6),
           '沥青外_m2':round(strips.difference(road).area,6),
           '路缘上_m2':round(strips.intersection(kerb).area,6),'部件数':len(pads),
           '压线部件数':sum(g.area>1e-8 for g in conflict),
           '相交部件对数':sum(g.area>1e-8 for g in contact)}
    assert stats['压线部件数']==32 and stats['相交部件对数']==6
    return road,kerb,paint,pads,stats

def current():
    a=read(R/'几何记录/west_audit.json')
    raw=read(R/'几何记录/paved.json')
    def cover(data,v,f):
        xy=np.array(data[v])[:,:2]
        return sh.coverage_union_all(sh.polygons(xy[np.asarray(data[f])]))
    road,kerb=[cover(raw[k],'readback_xy_m','faces') for k in ('asphalt','roadedge')]
    paint={k:cover(v,'xy','tris')for k,v in a['标线网格'].items()}
    pads=polygons([q['底面XYZ_m'] for q in a['路面附属']['底面']])
    check=read(R/'西门场地实模复核.json')['路面标线与排水件']
    assert len(pads)==check['底面数']==104 and check['通过']
    return road,kerb,paint,pads,check

DARK='#153b3c'
MUTE='#4c6865'
ALERT='#f96044'
FIXED='#42b998'
def draw():
    before,after=prior(),current()
    old,now=before[-1],after[-1]
    assert old==now['原分段标线']
    raw=(R/'1.1.0_路面修改前.json').read_bytes()
    stamp=read(R/'check_final.json')['重开存档SHA256']
    assert hashlib.sha256(raw).hexdigest()==old['修改前记录SHA256'] and old['存档SHA256']!=stamp
    width=1600;height=1690
    buf=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
         '<title id="title">东湖校区　道路标线与路面部件复查</title>',
         '<desc id="desc">同一内部版本修正前和重开存档后，四处同框同尺度平面图。按模型尺寸绘制，未进行独立外业检测。</desc>',
         '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}</style>']
    out=buf.append
    def text(x,y,t,size=19,colour=DARK,weight=400,end=False):
        anchor='end' if end else 'start'
        out(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{colour}" text-anchor="{anchor}">{escape(str(t))}</text>')
    def rect(x,y,w,h,c):out(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
    def xyline(x,y,u,v,c,w):
        out(f'<path d="M{x},{y}L{u},{v}" stroke="{c}" stroke-width="{w}" fill="none"/>')
    rect(0,0,width,height,'#faf9f4')
    rect(58,52,6,84,'#c7593b')
    text(86,74,'湖南生物机电职业技术学院    /    东湖校区    ·    现场复核准备',19,MUTE)
    text(84,128,'道路标线与路面部件',42,DARK,700)
    text(1542,78,'工程版本  '+VERSION,21,DARK,600,True)
    text(1542,123,'工程平面    /    上北下南    /    每行左右同尺度',18,MUTE,400,True)
    rect(58,168,1484,123,DARK)
    for i,(label,num,note) in enumerate([
        ('分段标线重复覆盖',f"{old['重复覆盖_m2']:.3f} → 0 m²",'含田径场东侧重复边线'),
        ('分段标线超出沥青',f"{old['沥青外_m2']:.3f} → 0 m²",'按各自存档的沥青顶面'),
        ('压住标线的路面部件',f"{old['压线部件数']} → 0 件",'共检查 104 个底面'),
        ('部件之间的投影重叠',f"{old['相交部件对数']} → 0 对",'底面逐对比较')]):
        x=86+i*365
        if i:xyline(x-25,186,x-25,272,'#517271',1)
        text(x,199,label,17,'#d7e9e2')
        text(x,241,num,29,'#ffffff',600)
        text(x,271,note,16,'#bed5d2')
    text(58,340,'01    局部修正前',26,DARK,600)
    text(807,340,'02    本次存档回读',26,DARK,600)
    for x,t,c in [(370,'标线','#fffef7'),(470,'部件','#233e4a'),(570,'超界或交叠',ALERT),(1155,'已复核标线','#e8fff0'),(1325,'部件底面','#233e4a')]:
        if t in ('标线','已复核标线'):
            rect(x-1,322,20,20,'#1a725f' if t=='已复核标线' else '#8a9899')
        rect(x,323,18,18,c);text(x+27,339,t,17,MUTE)
    def section(model,x,y,cx,cy,span,scale,show_new):
        road,kerb,paint,pads,_=model
        w,h=735,213
        s=w/span
        bounds=sh.box(cx-w/(2*s),cy-h/(2*s),cx+w/(2*s),cy+h/(2*s))
        def path(g,fill):
            if g.is_empty:return
            if g.geom_type!='Polygon':
                if hasattr(g,'geoms'):
                    for p in g.geoms:path(p,fill)
                return
            def pair(u,v):return f'{x+w/2+(u-cx)*s:.3f},{y+h/2-(v-cy)*s:.3f}'
            d=''.join('M'+'L'.join(pair(u,v)for u,v in list(r.coords)[:-1])+'Z' for r in (g.exterior,*g.interiors))
            out(f'<path d="{d}" fill="{fill}" fill-rule="evenodd"/>')
        rect(x,y,w,h,'#e1e7dd')
        path(road.intersection(bounds),'#8a9899')
        path(kerb.intersection(bounds),'#c4cbbf')
        local=[g.intersection(bounds)for g in paint.values()if bounds.intersects(g)]
        ink=sh.union_all(local)
        bodies=sh.union_all([g.intersection(bounds)for g in pads if bounds.intersects(g)])
        path(ink,'#e8fff0' if show_new else '#fffef7')
        path(bodies,'#233e4a')
        outside=ink.difference(road)
        contact=ink.intersection(bodies)
        if show_new:
            assert outside.area<1e-7 and contact.area<1e-7
            # Fine outline follows the measured path, its stroke does not
            # replace the true filled geometry.
            path(ink.difference(ink.buffer(-1.65/s,join_style=2)),'#1a725f')
        else:
            assert contact.area+outside.area>1e-6
            path(outside.union(contact),ALERT)
        unit=scale*s
        a=x+21;b=y+h-21
        rect(a-10,b-21,unit+92,33,'#203b40')
        xyline(a,b-4,a+unit,b-4,'white',2.6)
        for u in (a,a+unit):xyline(u,b-9,u,b+1,'white',2.1)
        text(round(a+unit+11),b+2,str(scale)+' m',15,'white',600)
    rows=[
        ('A    立达楼环道东段','旧直线跨上弯道北侧路缘。','改沿路轴转折，所有边线收在沥青范围内。','m139',-67.72,76.32,16.,2),
        ('B    修业大道东侧斑马线','停车侧雨水口与横道第一排白线相交。','沿路缘移开雨水口，保留横道线的位置。','u14',-179.65,59.826,5.6,1),
        ('C    田径场东直道','白线重复铺设，并穿过路边排水篦子。','合并为一层，在每个篦子前后断开。','u74',-172.834,-95,4.55,.5),
        ('D    修业大道路面箭头','井盖底面与箭头侧边相交。','保留箭头尖端位置，将井盖移出标线。','u93',-252.56,64.867,6.24,1)]
    for i,(head,left,right,idx,cx,cy,span,unit)in enumerate(rows):
        y=389+i*294
        text(58,y,head,20,DARK,600)
        text(793,y,left,17,MUTE,400,True)
        text(807,y,right,18,DARK,600)
        text(1542,y,'分层地图   '+idx,17,MUTE,400,True)
        for n,name in enumerate((before,after)):section(name,58+n*749,y+17,cx,cy,span,unit,n==1)
        if i<3:xyline(58,y+251,1542,y+251,'#c5d0c8',1)
    xyline(58,1538,1542,1538,'#9caeaa',1.5)
    text(58,1575,'判读范围',19,DARK,650)
    text(183,1575,'前两项统计 935 段盒体标线及对应的四组新标线。后两项另含修业大道与西门标线，均不计远景。',18,MUTE)
    text(183,1606,'同版两次存档在相同局部坐标下比较。红色标出越界或部件压线区域，图中省略树冠、车辆及其他上方遮挡。',18,MUTE)
    text(183,1637,'仅作模型内部检查。部件位置、标线及道路断面待实测，不能用作交通组织或施工依据。',18,MUTE)
    text(1542,1637,old['存档SHA256'][:10]+'   /   模型回读',15,MUTE,400,True)
    out('</svg>')
    return ('\n'.join(buf)+'\n').encode('utf8')

def run():
    svg=draw()
    (R/'路面修正对照.svg').write_bytes(svg)
    print('ROAD SHEET',len(svg),flush=True)

if __name__=='__main__':run()
