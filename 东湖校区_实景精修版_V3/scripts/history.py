"""The Wang Shoudao inscription wall on the north bend of the grounds."""
from kit import *
from random import Random
from forecourt import trim
from finishes import plain,course
from site_sections import HISTORY_XY,HISTORY_FOOT,HISTORY_PANEL,curve_points

COL='景观'
x,y=HISTORY_XY
w,h,m,d=HISTORY_PANEL

def base():
    plain('stoneSlab','#6F6864','#A3A19A',2.04,39,.004,.38)
    plain('historyBorder','#602E28','#874F46',1.336,32,.003,.324)
    course('terraceClay','#A8756B','#B58070','#785C58',.384,.233,.007,False)
    addmat('incisedRed','#8E251F',.48,.079)
    addmat('eaveClay','#894232',.341,.113)
    addmat('eaveGlaze','#743D31',.29,.119)
    addmat('eaveRim','#4D3027',.396,.106)
    group('王首道题词碑｜铺装、台基和石材边框',COL,{'参考':'motto.jpg、1_d、50_r','位置':'北弯道林下，台阶、位置及高程依影像推估'})
    # Three low treads lead from the curve of the stone walk.
    for i in range(3):
        z=.084+(i+1)*(HISTORY_FOOT-.084)/3
        a=y-2.492+i*.335
        box(x,(a+y+1.062)/2,(z+.032)/2,8.081-i*.216,y+1.062-a,z-.032,'terraceClay')
        box(x,a-.008,z-.021,8.116-i*.216,.078,.046,'sillSand')
        for k in range(2):box(x,a+.045+.036*k,z+.001,8.062-i*.216,.009,.002,'metal')
    box(x,y,HISTORY_FOOT+.058,7.532,1.097,.127,'sillSand')
    box(x,y,2.385,7.373,.902,3.583,'historyBorder')
    # Central panel is grey stone with one long upper joint, another
    # below the brush lettering and varying upright joints.
    for k in (-1,1):
        u=x+k*3.373
        for i in range(5):
            top=.598+.714*(i+1)
            box(u,y-.469,top-.357,.618,.063,.712,'historyBorder')
    for z,t in ((.646,.097),(3.971,.401)):box(x,y-.469,z,6.124,.063,t,'historyBorder')
    starts=[m-h/2,m-.567,m+.913,m+h/2]
    for j,(a,b) in enumerate(zip(starts,starts[1:])):
        for i in range(8):
            box(x-w/2+w*(i+.5)/8,y-d+.024,(a+b)/2,w/8-.0027,.048,b-a-.0034,'stoneSlab')
    box(x,y,4.155,7.562,1.134,.169,'sillSand')
    box(x,y,4.223,7.752,1.697,.183,'historyBorder')
    box(x,y,4.128,7.771,1.891,.074,'sillSand')
    trim('青石倒角',.0039)

def inscription():
    import json
    from identity import paths,relief
    photo=paths['lettering']['wall']
    for key,nm,s,dx,dz,size in (
        ('historyTitle','纪念题名','湖南省长沙农业学校九十周年纪念',-.56,1.237,.231),
        ('historyText','手书','严谨勤奋求实创新',0,.128,.655),
        ('historySign','落款','王首道题',1.88,-.743,.237),
        ('historySeal','印迹','',2.63,-.769,.252)):
        ob=relief('北弯道题词碑_'+nm,key,(x,y-d-.003,m),0,w,.0054,'incisedRed')
        ob['图样']=photo
        ob['依据']=json.loads((ROOT/'references/index.json').read_text('utf8'))[photo]
        ob['说明']='按校方活动照片中的石材拼缝展平后提取。下排文字被遮挡，未作转录。印迹只保留大致外轮廓。'
        if s:
            ob['字样']=s
            alt=label(s,x+dx,y-d-.004,m+dz,size,'incisedRed',0,.0036)
            if key=='historyTitle':
                # The compressed photo merges several strokes in the small
                # typeset heading. Keep its trace and fit a live text copy
                # to the observed ink box. The hand and seal remain curves.
                ob.hide_render=ob.hide_viewport=True
                ob['用途']='原片小字轮廓，笔画局部粘连。启用前请隐藏同名文字。'
                alt.name='TXT_北弯道题词碑_纪念题名'
                alt['图样']=photo
                alt['用途']='照录原碑首行小字，字形按近似黑体排印。'
                alt.data.space_character=1.053
                alt.data.extrude=.0027
                alt.data.bevel_depth=.00078
                bpy.context.view_layer.update()
                lo=Vector(alt.bound_box[0]);hi=Vector(alt.bound_box[6])
                alt.scale.x=3.818/(hi.x-lo.x)
                alt.scale.y=.232/(hi.y-lo.y)
                alt.location=(x-.571-alt.scale.x*(hi.x+lo.x)/2,y-d-.003,
                              m+1.207-alt.scale.y*(hi.y+lo.y)/2)
                continue
            alt.name='TXT_北弯道题词碑_'+nm+'_备用文字'
            alt.hide_render=True;alt.hide_viewport=True
            alt['用途']='备用可编辑文字。启用前请隐藏同名原碑曲线。'

def roof():
    group('王首道题词碑｜琉璃筒瓦、滴水与起翘屋脊',COL,
          {'参照':'motto.jpg。两侧挑檐及背面按可见瓦垄推定。'})
    rng=Random(741)
    for s in (-1,1):
        # Flatten the pitch towards the drip edge and lift the last tile
        # progressively at each end. The end rolls return to the ridge.
        def pt(u,v,z=0):
            scale=3.446+.513*v
            bend=.128*max(0,(abs(u)-.824)/.176)**2*(.34+.66*(1-v))
            return (x+u*scale,y+s*(.04+1.019*v),4.933-.877*v+.228*v*v+bend+z)
        def sheet(vs,mat):
            a,b,c=map(Vector,vs[:3])
            face(vs if (b-a).cross(c-a).z>0 else vs[::-1],mat)
        n=26
        for i in range(n+1):
            u=2*i/n-1
            for k in range(5):
                v0=k*.2;v1=v0+.219
                tone='eaveGlaze' if i%5==0 else 'eaveClay'
                a=pt(u,v0,.082);b=pt(u,v1,.082)
                beam(a,b,.073,tone,18)
                beam(pt(u,v1-.034,.082),b,.078,'eaveGlaze',16)
                if i==n:continue
                sheet([pt(u,v0,-.034),pt(u+2/n,v0,-.034),
                       pt(u+2/n,v1,-.034),pt(u,v1,-.034)],'eaveRim')
                # Lapped concave pan tiles between each pair of covers.
                col=rng.choice(('eaveClay','eaveGlaze','#874C40','#985242'))
                def e(j,v):return pt(u+(j/6)*2/n,v,.012+.058*(j/3-1)**2+.018*(v-v0)/.219)
                for j in range(6):
                    sheet([e(j,v0),e(j+1,v0),e(j+1,v1),e(j,v1)],col)
                    bar(e(j,v1),e(j+1,v1),.015,.024,'eaveRim')
            yy=pt(u,1.018,.082)
            p=Vector(yy);v=Vector((0,s,0))
            beam(p-v*.016,p+v*.028,.084,'eaveRim',22)
            beam(p+v*.028,p+v*.034,.071,'eaveClay',18)
            beam(p+v*.034,p+v*.039,.019,'eaveGlaze',12)
            if i<n:
                for k in range(8):
                    def drop(t,dz):return pt(u+2*t/n,1.014,dz-.067*sin(pi*t))
                    a=k/8;b=(k+1)/8
                    quad=[drop(a,.043),drop(b,.043),drop(b,-.055),drop(a,-.055)]
                    face(quad if s>0 else quad[::-1],'eaveGlaze')
                    beam(drop(a,-.055),drop(b,-.055),.013,'eaveRim',6)
        for q in (-1,1):
            for i in range(14):
                def end(t):return pt(q,t,.164+.201*max(0,(t-.877)/.204)**2)
                beam(end(i/13),end((i+1)/13),.058,'eaveGlaze',16)
    # Upright bed and tubular ridge with two tile joints per metre.
    box(x,y,5.028,6.84,.173,.207,'eaveGlaze')
    for i in range(11):
        left=x-3.392+i*.6168
        beam((left,y,5.177),(left+.621,y,5.177),.071,'eaveRim',14)
        beam((left+.011,y,5.177),(left+.614,y,5.177),.076,'eaveGlaze',16)
    for s in (-1,1):
        ends=curve_points([(x+s*u,y,z) for u,z in [(3.148,5.174),(3.335,5.197),
                  (3.455,5.265),(3.555,5.398),(3.558,5.483),(3.531,5.512)]],4)
        for a,b in zip(ends,ends[1:]):beam(a,b,.078,'eaveGlaze',16)
        for j in range(4):
            a=3.319+.069*j
            box(x+s*a,y,5.071+j*.03,.079,.187,.213+.077*j,'eaveRim')
    flush()

def build():
    base()
    inscription()
    roof()
