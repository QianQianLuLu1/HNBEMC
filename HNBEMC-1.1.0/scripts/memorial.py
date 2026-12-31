"""Sculpted bronze, inscription and terrace seen across the east end of the lawn."""
from kit import *
from site_sections import (ZHOU_XY,ZHOU_Z,ZHOU_STELE,ZHOU_BASE,ZHOU_HEIGHT,
        ZHOU_PAVING,LAWN_LEVEL as lawn,LAWN_SIGN,XIN_LAWN)
from forecourt import brush,trim
from finishes import reset,noise,ramp,bump,course,plain
from random import Random
from identity import relief
import json

def alloy():
    m,node,sh,link,pos=reset('oxidisedBronze','#AA7344',.469,.688)
    f=noise(node,link,pos.outputs['Position'],-1135,150,15.7,5.21,.561)
    q=noise(node,link,pos.outputs['Position'],-1164,-124,188.,3.267,.125)
    link(ramp(node,link,f,-579,217,'#764730','#C88E5A',.176,.816),sh.inputs['Base Color'])
    link(ramp(node,link,f,-561,-69,.307,.573),sh.inputs['Roughness'])
    bump(node,link,sh,q,.0014,.727)
    addmat('bronzeGroove','#754423',.567,.557)
    addmat('brassInlay','#E3B66D',.344,.52)
    plain('steleBlack','#19191E','#373338',6.31,85,.001,.243)
    course('plinthApron','#ADA493','#D9D2C3','#8A8071',.714,.522,.005,False)
    course('edgeRose','#A16855','#B87E62','#855A49',.781,.417,.008)
    plain('curbRose','#AF7154','#DFB69B',1.05,121,.006,.655)

def stone():
    x,y=ZHOU_XY
    d,w,b=ZHOU_BASE
    s,l,t=ZHOU_STELE
    floor=ZHOU_Z
    q,r,u,v=ZHOU_PAVING
    group('周震鳞铜像｜石砌台座、台地与地灯','景观',{'依据':'校方校史地标照片 bust.jpg。碑面朝向图书馆。','估计台面_m':floor})
    box((q+u)/2,(r+v)/2,floor-.084,u-q,v-r,.168,'plinthApron')
    box(x,y,floor+b/2,2*d,2*w,b,'steleBlack')
    box(x,y,floor+(b+t)/2,2*s,2*l,t-b,'steleBlack')
    for off in (-1,1):
        a=y+off*3.728
        # Tilted low uplights at either side of the inscription.
        xx=12.367
        bar((xx-.137,a,lawn+.068),(xx+.125,a,lawn+.172),.267,.097,'trussSteel')
        bar((xx-.137,a,lawn+.122),(xx+.11,a,lawn+.218),.241,.013,'frost')
    trim('碑座磨边',.009)
    brush('周震鳞',x+s+.004,y,floor+t-.133,.073,'brassInlay',pi/2,.003)
    mark=relief('周震鳞铜像_碑面金色刻痕','plaque',
       (x+s+.002,y,floor+t-.761),pi/2,1.044,.0021,'brassInlay')
    mark['图样']='references/campus_photos/bust.jpg'
    mark['依据']=json.loads((ROOT/'references/index.json').read_text(encoding='utf8'))[mark['图样']]
    mark['说明']='按低分辨率照片提取的金色笔画分布。碑文模糊处未作文字转录。'

def casting():
    x,y=ZHOU_XY;z=ZHOU_Z+ZHOU_STELE[2]
    bronze='oxidisedBronze'
    def v(u,d,h):return Vector((x+d,y+u,z+h))
    def section(profile,n,change=None,material=bronze,sub=4):
        # Loft through x/y radii, using endpoint constraints at the shoulder,
        # chin and crest to keep the silhouette in the registered photograph.
        q=[Vector(p)for p in profile]
        pts=[q[0],*q,q[-1]]
        vs=[];fs=[];rings=[]
        for a,b,c,d in zip(pts,pts[1:],pts[2:],pts[3:]):
            for i in range(sub):
                f=i/sub
                step=b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(3*b-3*c+d-a)))
                rings.append(step)
        rings.append(q[-1])
        for i,(h,offset,depth,width) in enumerate(rings):
            for j in range(n):
                a=tau*j/n
                u=width*sin(a);d=offset+depth*cos(a)
                vs.append(change(u,d,h,a) if change else v(u,d,h))
                if i:
                    k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                    fs.append((k,l,l+n,k+n))
        geo(vs,fs+[tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))],material,len(fs))
    def line(points,r,mat=bronze):
        for p,q in zip(points,points[1:]):beam(v(*p),v(*q),r,mat,10)
    group('周震鳞铜像｜立领长衫与肩褶','景观',{'形态':'正面据校方活动照片推估。侧面、背面与轮廓细节为造型近似。'})
    def gown(u,d,h,a):
        s=h/.522
        fold=(.66*sin(17*a+.3)+.35*cos(31*a+1.3))+sin(41*a)
        dr=.0098*fold*(.15+exp(-((abs(u)-.39)/.117)**2))*(1.18-.82*s)
        return v(u+dr*sin(a),d+dr*cos(a),h-.064*abs(sin(a))**9*(1-s))
    section([(-.004,-.026,.254,.381),(.068,-.024,.288,.426),(.201,-.019,.301,.494),
        (.227,-.019,.304,.531),(.314,-.019,.284,.484),(.417,-.013,.234,.376),
        (.493,-.011,.178,.222),(.548,-.01,.161,.148),(.607,.016,.143,.126)],96,gown)
    section([(.507,-.009,.146,.135),(.529,-.005,.162,.161),(.59,-.008,.17,.145),
             (.676,-.012,.154,.138),(.689,-.008,.152,.135)],64)
    for k in (-1,1):
        line([(k*.135,.067,.648),(k*.102,.115,.608),(k*.069,.151,.579),(0,.165,.543)],.009)
        line([(k*.49,.074,.221),(k*.431,.149,.286),(k*.39,.144,.379)],.009)
        line([(k*.405,.164,.152),(k*.384,.198,.224),(k*.307,.194,.386)],.008,'bronzeGroove')
    line([(.015,.159,.545),(.186,.161,.474),(.276,.191,.366),(.351,.199,.275)],.0045,'bronzeGroove')
    for u,d,h in [(.031,.171,.541),(.193,.163,.46),(.29,.192,.35)]:
        sphere(*v(u,d,h),.011,.014,.013,bronze,12)
    group('周震鳞铜像｜面部、眉弓和须发','景观',{'总顶高估算_m':ZHOU_HEIGHT+ZHOU_Z})
    def face_shape(u,d,h,a):
        if cos(a)<=0:return v(u,d,h)
        def g(centre,b,w,t):return exp(-((abs(u)-centre)/w)**2-((h-b)/t)**2)
        # Eye sockets beneath a raised brow, malar bones, nasal bridge, folds
        # beside the mouth, chin, temple and swept-back forehead.
        add=.021*g(.071,.968,.073,.021)-.026*g(.071,.923,.044,.027)
        add+=.019*g(.084,.868,.047,.037)-.012*g(.105,.79,.032,.051)
        add+=.024*g(0,.914,.024,.067)+.044*g(0,.865,.031,.027)
        add+=.012*g(.033,.858,.016,.014)+.007*g(.009,.836,.009,.02)
        add+=.021*g(.006,.797,.062,.029)+.017*g(.006,.741,.052,.023)
        add-=.009*g(.052+(.843-h)*.323,.807,.007,.041)+.008*g(.122,.974,.04,.059)
        add-=.003*g(.059,1.008,.094,.0027)+.0018*g(.063,1.031,.121,.0026)
        add+=.0011*sin(u*153)*sin(h*79)
        return v(u,d+add*cos(a),h)
    section([(.642,.004,.103,.109),(.674,.016,.124,.111),(.72,.031,.141,.114),
             (.754,.024,.154,.136),(.818,.017,.163,.154),(.892,.006,.17,.166),
             (.979,-.004,.183,.167),(1.031,-.008,.178,.151),(1.082,-.009,.148,.124),
             (1.124,.008,.096,.082),(1.143,.022,.052,.046),(1.148,.026,.012,.012)],128,face_shape,sub=7)
    for k in (-1,1):
        sphere(*v(k*.163,.001,.884),.044,.031,.066,bronze,22)
        sphere(*v(k*.179,.023,.89),.028,.014,.04,'bronzeGroove',18)
        line([(k*.171,.041,.861),(k*.179,.044,.919),(k*.163,.032,.937)],.008)
        sphere(*v(k*.067,.146,.921),.015,.037,.009,bronze,24)
        sphere(*v(k*.063,.161,.921),.003,.007,.005,'bronzeGroove',16)
        line([(k*.03,.177,.924),(k*.056,.172,.934),(k*.076,.156,.935),(k*.099,.14,.925)],.005)
        line([(k*.025,.188,.963),(k*.059,.18,.969),(k*.089,.167,.971),(k*.131,.126,.957)],.007)
        sphere(*v(k*.024,.202,.85),.007,.009,.004,'bronzeGroove',14)
        line([(0,.213,.799),(k*.021,.209,.807),(k*.055,.189,.8)],.006)
        line([(0,.209,.791),(k*.031,.206,.789),(k*.058,.184,.797)],.003,'bronzeGroove')
    # A small tapered beard extends over the mandarin collar.
    section([(.555,.199,.004,.006),(.594,.197,.021,.022),(.648,.182,.031,.04),
             (.707,.171,.032,.064),(.747,.182,.021,.059),(.759,.183,.011,.041)],44)
    for i in range(-4,5):
        line([(.0124*i,.203-.0013*i*i,.735),(.011*i,.214-.0011*i*i,.688),
              (.0068*i,.223-.0007*i*i,.611),(.0017*i,.205,.558)],.0024,'bronzeGroove')
    flush()

def terrace():
    group('知新楼｜南草坪台地和花岗石收边','景观',{'依据':'bust.jpg 近处花岗石收边和 zhixin.jpg 草坪。东西标高未测。'})
    plain('xinTurf','#37541A','#6D8623',.415,38,.023,.87)
    # The terrace is filled with earth. Only its facing and cap are stone.
    slab(XIN_LAWN,-.006,lawn,'xinTurf')
    for a,b in zip(XIN_LAWN,XIN_LAWN[1:]+XIN_LAWN[:1]):
        n=max(1,round(dist(a,b)/1.203))
        start=Vector((*a,lawn*.5));step=(Vector((*b,lawn*.5))-start)/n
        for i in range(n):
            x,y=start+step*(i+.003),start+step*(i+.997)
            bar(x,y,.154,lawn,'edgeRose')
            dz=Vector((0,0,lawn*.5-.008))
            bar(x+dz,y+dz,.217,.052,'curbRose')
    # Shallow access at the edge near the classroom forecourt.
    for j in range(3):
        h=lawn+.018-(lawn-.049)*j/3
        box(-41.751,75.384+j*.346,h/2,4.311,.363,h,'plinthApron',.039)
    # Stone apron across the road from the visible east edge.
    slab([(13.18,47.82),(16.75,47.82),(16.287,58.869),(15.375,59.539),(14.763,60.627),
          (14.465,62),(14.773,63.412),(15.424,64.438),(16.001,64.913),
          (15.668,73.49),(13.18,73.49)],.015,.053,'plinthApron')
    trim('花岗石细边',.006)

def sign():
    # The reverse face of this freestanding sign can be seen behind the bust.
    group('知新楼｜草坪西侧立字','景观',{'依据':'bust.jpg 背景反字。字形与位置按照片估计，保留为独立构件。'})
    x,y=LAWN_SIGN
    bottom=lawn+.023
    for dy,span in ((2.077,.442),(-1.902,.465)):
        box(x,y+dy,bottom+.689,.224,span,1.378,'white')
    box(x,y-1.72,bottom+.137,.236,.792,.274,'white')
    box(x,y-1.521,bottom+.215,.233,.275,.211,'white')
    s=brush('S',x,y-.953,bottom+.672,1.58,'white',-pi/2,.119)
    s.data.font=bpy.data.fonts.get('Bfont Regular',s.data.font)
    s.data.offset=.034
    def edge(t):
        return (y+.691+.866*sin(t)**3,bottom+.862+.051*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)))
    for i in range(72):
        a,b=edge(i*tau/72),edge((i+1)*tau/72)
        for k in (-1,1):
            d=x+.115*k
            face([(d,y+.691,bottom+.78),(d,*b),(d,*a)][::k],'enamel')
        face([(x-.115,*a),(x+.115,*a),(x+.115,*b),(x-.115,*b)],'enamel')
    for dy in (.31,1.011):
        cyl(x,y+dy,lawn+.128,.038,.273,'steel',10)
    trim('立字圆角',.01)

def build():
    alloy()
    terrace()
    stone()
    casting()
    sign()
