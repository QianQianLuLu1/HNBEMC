"""Reproducible visual audit of the pale paving from school station 50.
Self-contained SVG with the two unaltered source files and 40 paired readings.
"""
import base64,hashlib,json
from html import escape
from pathlib import Path
from bend_readings import compare_frames

ROOT=Path(__file__).resolve().parents[1]
PATH='reports/北弯道石铺截线.svg'
OLD='#ffad45'
NEW='#39e2d1'
READ='#fff'
INK='#142f35'
SLATE='#456367'

def draw(read):
    def require(ok,label):
        if not ok:raise ValueError(label)
    source=json.loads(read('reports/实体尺寸复核.json'))['北弯道石铺']
    before=json.loads(read('reports/1.0.0_北弯道石铺.json'))
    after=source['本版石铺']
    diff=compare_frames(after,before,require)
    require(source['两版截线对照']==diff,'石铺截线与两版读数不符')
    buf=['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1330" viewBox="0 0 1800 1330" role="img" aria-labelledby="heading desc">',
         '<title id="heading">东湖校区北弯道 · 实拍石铺的两侧边线</title>',
         '<desc id="desc">对比两版模型石铺边线与同一原片的横向差值。空心圆为人工估读，三角为前版，菱形为本版。</desc>',
         '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;font-variant-numeric:tabular-nums}</style>']
    out=buf.append
    def words(x,y,name,size=21,fill=INK,bold=False,align='start'):
        out(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{650 if bold else 400}" text-anchor="{align}">{escape(str(name))}</text>')
    def box(x,y,w,h,fill):
        out(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
    def stroke(x,y,u,v,col,width=1):
        out(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{col}" stroke-width="{width}"/>')
    def mark(k,x,y):
        out(f'<g transform="translate({x:.3f} {y:.3f})">')
        if k==0:out(f'<path d="M0 -7 L7 5 H-7 Z" fill="{OLD}" stroke="#382810" stroke-width="1.6"/>')
        if k==1:out(f'<path d="M0 -7 7 0 0 7 -7 0 Z" fill="{NEW}" stroke="#0d3d41" stroke-width="1.7"/>')
        if k==2:
            for colour,width in ((INK,5),(READ,2.5)):
                out(f'<circle r="9" fill="none" stroke="{colour}" stroke-width="{width}"/>')
        out('</g>')
    box(0,0,1800,1330,'#f5f7f4')
    box(0,0,1800,145,INK)
    words(62,53,'湖南生物机电职业技术学院     /     东湖校区     /     全景 50',21,'#a3d9cc')
    words(60,111,'北弯道石铺的两侧边线',44,READ,True)
    for j,label in enumerate(('照片估读','1.0.0 投影','1.1.0 投影')):
        x=1059+j*239
        mark((2,0,1)[j],x,84)
        words(x+24,92,label,25,READ)
    regions=['近段_480行及以下','远段_445与460行','全部']
    for idx,(key,title)in enumerate([('pavilion','左面  ·  重檐亭方向'),('north_path','右面  ·  题词碑方向')]):
        x=60+idx*862;pic=x+59;y=240
        group=after['机位'][key];prior=before['机位'][key]
        photo=read(group['原片'])
        require(hashlib.sha256(photo).hexdigest()==source['原片SHA256'][key],'北弯道原片 '+key)
        image=base64.b64encode(photo).decode('ascii')
        words(x,202,title,28,INK,True)
        words(x+818,201,'校方旧全景   /   '+Path(group['原片']).name,19,SLATE,align='end')
        # Image domain x=35..585, y=380..800. Keep the original aspect.
        s=1.38;w=550*s;h=420*s
        out(f'<svg x="{pic}" y="{y}" width="{w}" height="{h}" viewBox="35 380 550 420" overflow="hidden">')
        out(f'<image width="800" height="800" href="data:image/jpeg;base64,{image}"/>')
        out('</svg>')
        def screen(u,v):return pic+(u-35)*s,y+(v-380)*s
        points=diff[key]['另读左右边_px']
        for v,a,b in points:
            u,t=screen(35,v)
            words(x+48,t+5.6,v,16,SLATE,align='end')
            out(f'<path d="M{u} {t}h{w}" stroke="#fff" stroke-opacity=".64" stroke-dasharray="6 6" fill="none"/>')
        for j,(sequence,col) in enumerate([(prior['截线'],OLD),(group['截线'],NEW)]):
            for axis in (1,2):
                path=' '.join('%.3f,%.3f'%screen(row[axis],row[0]) for row in sequence)
                dash='8 5' if j==0 else 'none'
                out(f'<polyline points="{path}" fill="none" stroke="{INK}" stroke-width="4.7" opacity=".65" stroke-dasharray="{dash}"/>')
                out(f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="2.65" stroke-dasharray="{dash}"/>')
        for q,a,b in zip(points,prior['截线'],group['截线'],strict=True):
            for axis in (1,2):
                title=f'Y {q[0]}   原片 {q[axis]}   前版 {a[axis]:.2f}   本版 {b[axis]:.2f} px'
                out(f'<g class="reading" data-view="{key}" data-y="{q[0]}" data-edge="{axis}"><title>{title}</title>')
                for j,p in enumerate((a,b,q)):
                    mark(j,*screen(p[axis],p[0]))
                out('</g>')
        # Give the bottom points a white margin without losing the Y=798 row.
        x0=x+5
        cols=[x0+12,x0+354,x0+506,x0+657,x0+809]
        for j,name in enumerate(['原片行号 Y','读数','前版均差','本版均差','本版最大差']):
            words(cols[j],887,name,20,SLATE,False,'end' if j else 'start')
        stroke(x,903,x+818,903,'#9bb2ad',1.5)
        for i,(r,label)in enumerate(zip(regions,['近段   480–798','远段   445、460','全部截线'])):
            line=diff[key][r]
            a,b=line['两版平均绝对横差_px']
            values=[label,str(line['左右边读数']),f'{a:.2f}',f'{b:.2f}',f"{line['两版最大绝对横差_px'][1]:.2f}"]
            if i==2:box(x,1015,818,56,'#dcebe5')
            for j,value in enumerate(values):
                ink='#9a4322' if i==1 and idx and j>2 else '#00665d' if j==3 else INK
                words(cols[j],941+i*55,value,22,ink,i==2,'end'if j else 'start')
    stroke(60,1110,1740,1110,'#9bb2ad',1.4)
    words(60,1153,'读图方法',24,INK,True)
    words(201,1153,'原片为 800 × 800 像素，截取下方石铺区域等比放大。纵坐标自上向下增加。均差取横坐标差的绝对值，单位为原片像素。',21)
    words(60,1201,'远段差异',24,INK,True)
    words(201,1201,'右面 445 行的浅色石带向林下转折，模型主步道沿跑道延续，另设座凳平台。两条线在此可能指向不同铺面，仍保留全部读数。',21)
    words(60,1249,'适用范围',24,INK,True)
    words(201,1249,'两版采用相同的相机矩阵。连线只连接截面采样点。近段参与构形，40 个读数单列，不能用来推定实地位置误差。',21)
    words(60,1300,'HNBEMC   /   1.1.0',17,SLATE,True)
    words(1740,1300,'模型局部核对     ·     原始横坐标见《实体尺寸复核》与《1.0.0_北弯道石铺》',17,SLATE,align='end')
    out('</svg>')
    return ('\n'.join(buf)+'\n').encode('utf8')

def run():
    (ROOT/PATH).write_bytes(draw(lambda k:(ROOT/k).read_bytes()))

if __name__=='__main__':run()
