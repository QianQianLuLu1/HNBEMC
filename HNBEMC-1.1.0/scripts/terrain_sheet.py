"""Draw field reference sheets as self-contained vector documents."""
from html import escape
from terrain_reference import (context,xyz,dsm_grid,poly,NOTICE,load,R,box,
                                sh,Polygon,np)
import math
INK='#133139'
MID='#465f61'
PINE='#006e60'
BLUE='#1d638a'
RUST='#b34727'
RICE='#f6f6f0'
GREY='#cbd6d2'

class Sheet:
    def __init__(self,w,h,view,area,title,subtitle,n):
        self.w,self.h=w,h
        self.view=view
        self.area=box(*area)
        l,t,width,height=view
        west,south,east,north=area
        self.k=min(width/(east-west),height/(north-south))
        self.x=l+(width-self.k*(east+west))*.5
        self.y=t+(height+self.k*(north+south))*.5
        self.src=[]
        self.put('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" lang="zh-CN">'%(w,h,w,h))
        self.put(f'<title>{title}</title><desc>{subtitle}</desc>')
        self.put('<style>text{font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}.name{paint-order:stroke;stroke:#f6f6f0;stroke-width:5;stroke-linejoin:round}</style>')
        self.rect(0,0,w,h,'#fffefa')
        self.rect(0,0,w,8,PINE)
        self.text(55,54,'湖南生物机电职业技术学院    /    东湖校区      •      精度复核',17,PINE,700)
        self.text(55,112,title,42,INK,700)
        self.text(56,150,subtitle,19,MID)
        self.text(w-58,65,f'DH   /   {n:02d}',21,PINE,700,'end')
        self.text(w-58,112,'HNBEMC    1.1.0',17,MID,500,'end')
        self.rect(*view,RICE)
        self.put(f'<defs><clipPath id="zone"><rect x="{l}" y="{t}" width="{width}" height="{height}"/></clipPath></defs>')
        self.put('<g clip-path="url(#zone)">')

    def put(self,v):self.src.append(v)
    def p(self,x,y):return self.x+x*self.k,self.y-y*self.k
    def text(self,x,y,s,size=16,ink=INK,weight=400,align='start',label=False):
        tag=' class="name"' if label else ''
        self.put(f'<text x="{x:.2f}" y="{y:.2f}" fill="{ink}" font-size="{size}" font-weight="{weight}" text-anchor="{align}"{tag}>{escape(str(s))}</text>')
    def label(self,x,y,s,size=16,ink=INK,weight=500):
        self.text(*self.p(x,y),s,size,ink,weight,'middle',True)
    def line(self,x,y,u,v,color=GREY,w=1,dash=''):
        self.put(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
    def dot(self,x,y,r,fill,stroke='none',w=1):
        self.put(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
    def rect(self,x,y,w,h,color):
        self.put(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.3f}" height="{h:.2f}" fill="{color}"/>')
    def shape(self,g,fill,stroke='none',w=1,dash=''):
        def path(r):
            return 'M'+' '.join('%.2f,%.2f'%self.p(x,y) for x,y in r.coords[:-1])+'Z'
        if g.is_empty or not g.intersects(self.area):return
        g=sh.intersection(g,self.area).simplify(.32/self.k)
        for p in sh.get_parts(g):
            if p.geom_type!='Polygon' or p.area*self.k**2<.1:continue
            d=path(p.exterior)+''.join(path(r)for r in p.interiors)
            self.put(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-linejoin="round" stroke-width="{w}" stroke-dasharray="{dash or "none"}"/>')
    def end_map(self,scale,arrow=True):
        self.put('</g>')
        l,t,w,h=self.view
        x,y=l+22,t+h-28
        self.rect(x-11,y-29,scale*self.k+22,44,'#fffefa')
        self.line(x,y,x+scale*self.k,y,INK,3)
        for q in [0,scale//2,scale]:
            self.line(x+q*self.k,y-5,x+q*self.k,y+4,INK,2)
        self.text(x,y-9,'0',14,MID)
        self.text(x+scale*self.k,y-9,f'{scale} m',14,INK,600,'end')
        if arrow:
            x,y=l+30,t+45
            self.text(x,y-15,'+Y',16,INK,700,'middle',True)
            self.put(f'<path d="M{x} {y-6}l-8 29 8 -6 8 6Z" fill="{INK}"/>')
    def save(self,name):
        self.put('</svg>')
        (R/(name+'.svg')).write_text('\n'.join(self.src),'utf8')

def plan_sheet(s):
    m=Sheet(1710,1320,(52,189,1100,966),(12,-162,346,125),'东门至公寓的轮廓与设计标高',
        '图面坐标按三个路口平移接入工程。标高保留图示值，细线连接读数点，弯道按弦长显示。',1)
    site,buildings=context()
    grounds=load('data/grounds.json')
    ref=load('reports/规划总图配准.json')
    east=load('data/east_plan.json')
    trees=load('reports/东广场银杏复核.json')
    actual=load('reports/几何记录/east_audit.json')
    for k,color in [('walkFinal','#e3e6de'),('asphalt','#d1d9d8'),('water','#b1dbe2')]:
        for r in grounds['layers'][k]:m.shape(poly(r),color)
    for uid,b in buildings.items():
        m.shape(b,'#c2cdcb','#738782',1.2)
    for r in ref['东门']['外墙边界']:m.shape(Polygon(r),'#9ac1ae',PINE,2)
    for q in ref['东门']['模型门柱中心XY_m']:m.dot(*m.p(*q),5,PINE)
    for x,y in ref['东门']['八树池图示中心XY_m']:m.dot(*m.p(x,y),4,PINE)
    for x in trees['X_m']:
        for y in trees['Y_m']:m.dot(*m.p(x,y),4.3,'#82ab85','#437951',.8)
    for val in actual['种植'].values():
        for x,y,*_ in val['土面']:m.dot(*m.p(x,y),3.4,'#82ab85','#437951',.8)
    for val in actual['平台'].values():m.shape(box(*val['外包'][:4]),'#d5c7a8','#847044',1)
    for i,(u,v) in enumerate(zip(('充电位','普通位'),(12,7))):
        a,b,c,d=east['site'][u]
        for j in range(v):
            cell=box(a,b+j*(d-b)/v,c,b+(j+1)*(d-b)/v) if i else box(a+j*(c-a)/v,b,a+(j+1)*(c-a)/v,d)
            m.shape(cell,'#eff4eb','#458073',1)
    for k in ('楼梯间','登高场地','室外活动区'):
        m.shape(box(*east['site'][k]),'#e2e9d7','#598575',1.3)
    m.shape(buildings[-10],'#98caba',PINE,3)
    m.shape(poly(site['pool']),'#a8dce2',PINE,3)
    m.shape(poly(site['pool_osm']),'none',RUST,2.4,'7 6')
    m.shape(Polygon(ref['公寓']['旧矩形']),'none',RUST,2.4,'7 6')
    m.label(94,62,'图书馆',22,INK,700)
    m.label(205,61,'和实广场',21,INK,700)
    m.label(293,70,'东门',20,INK,700)
    m.label(282,-85,'植科创业中心',14)
    m.label(133,-15,'实训中心候选',14)
    m.label(204,-42,'景观湖',21,INK,700)
    m.label(204,-51,'4 113 m²',17,MID)
    m.label(141,-106,'新 10 号公寓',17,INK,700)
    m.label(77,-149,'9 栋',18)
    m.label(106,-100,'楼梯间',12)
    m.label(136,-80,'登高场地',13)
    m.label(192,111,'广场北路',16,MID)
    for k,tag in [('题名石建模中心XY_m',PINE),('题名石图示线心XY_m',RUST)]:
        m.dot(*m.p(*ref['东门'][k]),4,tag,'white',1)
    pts=s['读数']
    for a in s['坡段']:
        warn=a['提示']
        m.line(*m.p(*xyz(pts[a['起']])[:2]),*m.p(*xyz(pts[a['止']])[:2]),RUST if warn else BLUE,2,'5 4'if warn else '')
    for q in ref['参与平移的路口']+ref['未参与平移的路口']:
        x,y=m.p(*q['对应底图_m'])
        m.rect(x-4,y-4,8,8,'#653b8c')
    delta=[(-12,-10),(11,-12),(10,-10),(-12,-10),(-12,-9),(-13,20),(-9,24),(10,23),
          (11,-11),(-9,-12),(-11,25),(9,22),(8,26),(14,-9),(-8,20)]
    for j,(row,(dx,dy))in enumerate(zip(pts.values(),delta,strict=True)):
        x,y=m.p(*xyz(row)[:2])
        c=BLUE if j<8 else PINE
        m.dot(x,y,6,c,'white',2)
        m.text(x+dx,y+dy,row['编号']+'  %.2f'%row['图示标高_m'],15,c,700,'end' if dx<0 else 'start',True)
    m.end_map(50)
    l=1190
    m.text(l,216,'图纸与底图',26,INK,700)
    for i,(a,v) in enumerate([('8 点图内拟合均方根',ref['图面拟合RMS_m']),('3 路口平移均方根',ref['配准路口RMS_m']),
         ('西侧路北口差',ref['未参与平移的路口'][0]['平面距离_m']),('西南路口差',ref['未参与平移的路口'][1]['平面距离_m'])]):
        y=265+i*47
        m.text(l,y,a,18,MID)
        m.text(1650,y,f'{v:.4f} m',20,INK,600,'end')
        m.line(l,y+13,1650,y+13)
    m.text(l,483,'坡段对读',26,INK,700)
    m.text(1650,483,'长度与高差单位均为 m',15,MID,400,'end')
    for j,(a,w)in enumerate([('点号',0),('标注长',218),('直距',336),('高差余量',462)]):
        m.text(l+w,527,a,16,MID,500,'start'if not j else 'end')
    for i,r in enumerate(s['坡段']):
        y=566+i*36
        if i%2==0:m.rect(l-8,y-25,482,34,RICE)
        c=RUST if r['提示']else INK
        m.text(l,y,r['起']+' – '+r['止'],16,c,600)
        for offset,val in zip([218,336,462],[f"{r['标注长度_m']:.2f}",f"{r['点间直距_m']:.2f}",f"{r['前者减坡长乘坡率_m']:+.3f}"]):
            m.text(l+offset,y,val,17,c,500,'end')
    m.text(l,1085,'高差余量为两端高差绝对值减去坡长与坡率之积。',16,MID)
    m.text(l,1118,'砖红行需回看弯道、坡段端点或变坡位置。',16,RUST,600)
    m.text(l,1150,'图内拟合与底图差不能替代外业检查。',16,MID)
    for x,c,t in [(65,BLUE,'坐标标注'),(260,PINE,'附加点位估读'),(490,'#653b8c','底图对应路口')]:
        if x==490:m.rect(x-5,1201,10,10,c)
        else:m.dot(x,1206,6,c)
        m.text(x+19,1212,t,17)
    for x,c,t in [(730,PINE,'本版轮廓'),(943,RUST,'旧公寓与湖岸'),(1206,BLUE,'坡段弦线'),(1430,RUST,'待核坡段')]:
        m.line(x,1206,x+33,1206,c,3,'6 4' if c==RUST else '')
        m.text(x+46,1212,t,17)
    m.line(52,1244,1658,1244)
    m.text(54,1284,'由长沙市自然资源和规划局 2024-06-26 批后公布总图读绘     ·     底图 © OpenStreetMap contributors（ODbL）     ·     工程平面，非权属或施工放样图',16,MID)
    m.save('规划总图对照')


def overview(m,site,buildings):
    for geom in ('lake','pool','south'):
        if site.get(geom) and 'points' in site[geom]:m.shape(poly(site[geom]),'#cee1e8','#8eb8c9')
    for r in load('data/grounds.json')['layers']['asphalt']:
        m.shape(poly(r),'#e0e2df')
    m.shape(poly(site['track']),'#e0e7d5','#81a094',1.4)
    for b in buildings.values():m.shape(b,'#c5d2ce','#7a9590',.7)
    m.shape(poly(site['boundary']),'none',PINE,2.4)
    m.shape(buildings[-10],'none',RUST,2.6)

def surface_sheet(s):
    m=Sheet(1740,1190,(52,188,1090,779),(-438,-296,438,330),'校园及周边的地表采样',
        '每个圆点代表一个原始格网节点。点色表示 EGM2008 高程，边界外的点淡显。未对楼顶或树冠做地面改正。',2)
    site,buildings=context()
    overview(m,site,buildings)
    x,y,h=dsm_grid()
    mask=sh.contains_xy(poly(site['boundary']),x,y)
    colors=['#27517c','#267896','#238071','#68823b','#b98926','#bc5a2d','#82335e']
    breaks=[38,40,42,44,46,48]
    steps=np.searchsorted(breaks,h,side='right')
    layers=s['地表']['选区']
    for inside,r in ((False,4.6),(True,8)):
        m.put(f'<g opacity="{1 if inside else .39}">')
        for u,v,k in zip(x[mask==inside],y[mask==inside],steps[mask==inside],strict=True):
            if m.area.contains(sh.Point(u,v)):m.dot(*m.p(u,v),r,colors[k],'white',1)
        m.put('</g>')
    for u,v,name in [(-224,-47,'田径场'),(210,-41,'景观湖'),(-103,227,'东湖'),(211,67,'广场'),(144,-109,'10 号'),(-300,-194,'生活区')]:
        m.label(u,v,name,17,INK,700)
    m.end_map(100)
    left=1184
    m.text(left,218,'各选区地表高程',25,INK,700)
    m.text(left,257,'统计整个局部窗口，选区可重叠。',16,MID)
    for u,name in [(left,'选区'),(1510,'节点数'),(1676,'中位数 / m')]:m.text(u,307,name,16,MID,500,'start' if u==left else 'end')
    for i,((key,rec),name) in enumerate(zip(layers.items(),('校园底图范围','东湖水面内缩 15.5 m','校内景观湖','楼栋轮廓内','田径场外环内缩 14 m','广场中部窗口','新 10 号公寓主体','东门局部窗口'),strict=True)):
        z=349+i*51
        if i%2==0:m.rect(left-8,z-28,510,42,RICE)
        c=RUST if not rec['点数'] else INK
        m.text(left,z,name,18,c,600)
        m.text(1510,z,rec['点数'],18,c,500,'end')
        m.text(1676,z,'—' if not rec['点数'] else '%.2f'%rec['中位'],19,c,600,'end')
    m.line(left,743,1680,743)
    for i,(label,desc)in enumerate([('原采样间距','列 %.2f m   /   行 %.2f m'%tuple(s['地表']['平均列行间距_m'])),
          ('读图限制','公寓内无节点，不能据此推断高度。')]):
        y=796+99*i
        m.text(left,y,label,19,PINE,700)
        m.text(left,y+35,desc,18,INK)
    for i,(color,label) in enumerate(zip(colors,('< 38','38 – 40','40 – 42','42 – 44','44 – 46','46 – 48','≥ 48 m'),strict=True)):
        u=69+i*154
        m.dot(u,1013,8,color)
        m.text(u+19,1019,label,17)
    m.text(left,1019,'红线仅标示 10 号公寓轮廓。',16,RUST)
    m.line(52,1054,1680,1054)
    m.text(55,1095,'Copernicus DEM GLO-30 Public     •     N28 E113     /     WGS 84     /     底图 © OpenStreetMap contributors（ODbL）     /     仅作地表分布对照',16,MID)
    m.text(55,1141,NOTICE,14,MID)
    m.save('地表采样示意')

def run():
    s=load('reports/竖向与地表复核.json')
    plan_sheet(s)
    surface_sheet(s)

if __name__=='__main__':run()
