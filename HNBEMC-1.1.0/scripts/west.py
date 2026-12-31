"""East Lake west gate, park footbridge, and campus commemorative objects."""
from kit import *
from east import between, bench, finish, pane
from random import Random
from forecourt import brush
import identity


def park_bridge():
    # OSM 1372606589 spans the water. 1372606590 continues over the east bank.
    group('东湖公园｜白色人行桥','景观',{'osm_id':'way/1372606589','高度':'航拍照片估计'})
    from site_sections import BRIDGE
    a,b=[Vector((*p,0)) for p in BRIDGE]
    delta=b-a
    side=Vector((-delta.y,delta.x,0)).normalized()
    def point(t,d,h=0):
        return tuple(a+t*delta+d*side+Vector((0,0,.116+1.34*sin(pi*t)+h)))
    def width(t):return 3.42+.95*cos(pi*t)**4
    def under(t):return -.5-.64*cos(pi*t)**6
    n=76
    for i in range(n):
        t=i/n; u=(i+1)/n
        p,q=width(t),width(u)
        face([point(t,-p),point(u,-q),point(u,q),point(t,p)],'pave')
        face([point(t,p,under(t)),point(u,q,under(u)),point(u,-q,under(u)),point(t,-p,under(t))],'bridgePlaster')
        if i%3==0: bar(point(t,-p),point(t,p),.031,.014,'stone')
        for s in [-1,1]:
            w=s*p; v=s*q
            h1,h2=1+.22*sin(pi*3*t),1+.22*sin(pi*3*u)
            wall=[point(t,w,under(t)),point(u,v,under(u)),point(u,v,.16),point(t,w,.16)]
            face(wall if s<0 else wall[::-1],'bridgePlaster')
            bar(point(t,w+.008*s,-.058),point(u,v+.008*s,-.058),.031,.036,'bridgeJoint')
            bar(point(t,w+.031*s,-.103),point(u,v+.031*s,-.103),.093,.042,'railLacquer')
            if i%4==0:
                # Panel seams, drainage slot and small cover plate.
                bar(point(t,w+s*.01,-.124),point(t,w+s*.01,under(t)+.094),.018,.022,'#9B9E97')
                beam(point(t,w-.04*s,-.219),point(t,w+.036*s,-.219),.044,'railFix',14)
                beam(point(t,w+.036*s,-.219),point(t,w+.043*s,-.219),.031,'railBush',14)
                for dz in (-.199,-.294):
                    beam(point(t,w+.019*s,dz),point(t,w+.03*s,dz),.014,'silver',8)
            elif i%4==2:
                bar(point(t,w+.026*s,.147),point(t,w+.026*s,.307),.116,.113,'railLacquer')
            # Two intertwining steel trims express the long shallow arch.
            bar(point(t,w,.1),point(u,v,.1),.24,.22,'white')
            bar(point(t,w,under(t)+.1),point(u,v,under(u)+.1),.25,.15,'white')
            bar(point(t,w,h1),point(u,v,h2),.17,.15,'railLacquer')
            beam(point(t,w,h1+.068),point(u,v,h2+.068),.039,'railFix',12)
            bar(point(t,w+.12*s,h1-.26),point(u,v+.12*s,h2-.26),.08,.16,'white')
            bar(point(t,w+.12*s,.48+.24*sin(t*3*pi)),point(u,v+.12*s,.48+.24*sin(u*3*pi)),.12,.41,'white')
            bar(point(t,w,.05),point(t,w,h1),.064,.091,'white')
            for j in (1,2,3):
                k=(i+j/4)/n
                beam(point(k,s*width(k),.07),point(k,s*width(k),1+.22*sin(pi*3*k)),.022,'white',6)
            bar(point(t,2.73*s,.011),point(u,2.73*s,.011),.13,.015,'silver')
    for t in (.041,.237,.718,.959):
        p=width(t)
        for k in (-1,1):
            bar(point(t+.00071*k,-p+.083,.006),point(t+.00071*k,p-.083,.006),.028,.013,'railFix')
        bar(point(t,-p+.063,.004),point(t,p-.063,.004),.036,.014,'bridgeJoint')
    # Two supports visibly interrupt the opening in the 2025 panorama.
    group('东湖公园｜桥台、支座与水下桩基','景观')
    for t in (.237,.718):
        x,y,z=point(t,0)
        h=z+under(t)
        angle=atan2(delta.y,delta.x)
        box(x,y,h-.243,1.427,6.36,.266,'bridgePlaster',angle)
        for d in (-2.534,-.844,.844,2.534):
            xx,yy,_=point(t,d)
            box(xx,yy,h-.068,.537,.706,.083,'railBush',angle)
            for dz in (-.016,-.114):
                box(xx,yy,h+dz,.662,.775,.034,'railFix',angle)
        for k in (-1,1):
            bar(point(t,-3.17*k,under(t)-.274),point(t,-3.17*k,under(t)-.212),.996,.063,'stone')
        for d in (-2.44,2.44):
            xx,yy,_=point(t,d)
            cyl(xx,yy,(h-2.1)*.5,.457,h+1.8,'pierLime',28,.56)
            cyl(xx,yy,h-.424,.526,.239,'bridgePlaster',28,.688)
            cyl(xx,yy,-1.143,.539,.291,'shoreSlate',32)
            cyl(xx,yy,-1.023,.541,.085,'pierLime',32)
            for dz in (-.713,-.046):
                cyl(xx,yy,dz,.546,.033,'#918F7F',28)
    for t in (.041,.959):
        x,y,z=point(t,0)
        box(x,y,-.85,1.67,7.26,2.41,'stoneCourse',atan2(delta.y,delta.x))
    for s in (-1,1):
        x,y,z=point(0,s*3.95)
        box(x,y,.57,1.69,.57,1.14,'bridgePlaster',atan2(delta.y,delta.x))
        box(x,y,1.156,1.738,.649,.078,'railLacquer',atan2(delta.y,delta.x))
    group('东湖公园｜桥头步道与广场','景观',{'osm_id':'way/1372606590'})
    slab([(-458,57),(-452,58),(-451.8,68.7),(-456,70.4),(-460,69),(-460,59)],.011,.113,'pave')
    from gate_stations import BRIDGE_APRON,BRIDGE_DIVIDE,BRIDGE_POSTS,BRIDGE_LAMPS,BRIDGE_CROSS
    from finishes import course,plain
    course('parkApron','#7B7971','#9C988D','#494740',.678,.457,.011,False,.5)
    course('parkCross','#72706B','#807F79','#56534C',1.21,.606,.011,False,0.)
    plain('postGranite','#ABA79F','#E8E3DC',3.244,143,.004,.698)
    slab(BRIDGE_APRON,-.004,.113,'parkApron')
    # Ease the crossing from the park deck down to the street, with
    # shared end vertices instead of a second slab covering the asphalt.
    cross=[(*p,.113 if i in (0,3) else .042) for i,p in enumerate(BRIDGE_CROSS)]
    geo([(*p,-.004) for p in BRIDGE_CROSS]+cross,
        [quads[0],(4,5,6),(4,6,7),*quads[2:]],'parkCross')
    for s in [-1,1]:
        bar((-410.53,67.65+s*3.74,.124),(-386.84,66.7+s*3.74,.124),.19,.015,'stone')
        for x in (-404,-395.684,-386.829):
            y=67+s*3.46
            bench(x,y)
            cyl(x+2,y,.48,.148,.87,'steel')
            cyl(x+2,y,.91,.153,.15,'frost')
        for i in range(11):
            x=-410+i*2
            yy=67.7-i*.094
            box(x,yy+s*1.84,.124,.038,3.64,.012,'stone',-.04)
    group('东湖公园｜西门桥头分隔柱、花岗岩嵌带与步道灯','景观',
          {'依据':'东湖拼接航拍中白色桥头和灰铺装之间有一列浅色短柱。柱数、样式和分缝按照片与步道宽度推估。'})
    a,b=BRIDGE_DIVIDE
    for dx,width,col in [(-.665,.142,'#5A5754'),(-.326,.531,'granite'),(-.025,.085,'#53524E')]:
        bar((a[0]+dx,a[1],.115),(b[0]+dx,b[1],.115),width,.009,col)
    for i,(x,y) in enumerate(BRIDGE_POSTS):
        cyl(x,y,.143,.183,.083,'stoneCourse',20)
        cyl(x,y,.382,.145,.401,'postGranite',20,.139)
        cyl(x,y,.452,.146,.049,'#797A77',20)
        cyl(x,y,.595,.141,.038,'postGranite',20,.11)
        for z0 in [.491,.531]:cyl(x,y,z0,.144,.008,'#ABA69B',20)
    for x,y in BRIDGE_LAMPS:
        cyl(x,y,.26,.19,.46,'metal',16)
        cyl(x,y,2.32,.073,4.52,'steel',12)
        for z in (.38,.575,4.416):cyl(x,y,z,.109,.051,'brushed',10)
        sphere(x,y,4.84,.29,.29,.32,'frost',16)
        cyl(x,y,5.1,.21,.1,'steel',16,.043)


def gateway():
    from gate_stations import (GATE_NORTH,GATE_SOUTH,GOLD_LINE,LOCAL_X,orient,CREST_X as a,CREST_Y as yy,
        CREST_Z as z,CREST_SOUTH as left,CREST_NORTH as right,CREST_HIGH,CREST_LOW,
        CREST_WIDTH,CREST_DEPTH,crest_prism,RISE,SCALE)
    import old_entry
    flush()
    before=set(bpy.data.objects)
    group('西门｜老校门、门楼与门房','重点建筑',{'source':'校方全景 54、55、56，航拍仅作核对',
          'osm_id':'way/1318424843','说明':'门线上取轴。门额长度和徽墙高程按多面影像估计。详见西门多向复核.json。'})
    x=LOCAL_X
    span=GATE_NORTH-GATE_SOUTH
    yc=(GATE_NORTH+GATE_SOUTH)/2
    # The beam is already jointed by the panel edges. A second brick
    # pattern in the shader created a spurious grid on the rear face.
    from finishes import plain
    plain('westBack','#663828','#844D36',3.13,118,.0029,.371)
    box(x,yc,6.5,3.25,span,2.37,'westBack')
    # The bottom band and the coping meet the ends of the stone beam.
    box(x,yc,5.277,3.37,span+.08,.076,'#433A34')
    box(x,yc,7.7175,3.37,span+.08,.065,'#433A34')
    for i in range(1,22):
        y=GATE_SOUTH+i*span/22
        box(x+1.629,y,6.5,.008,.012,2.37,'#70493A')
    for i in (1,2):
        for j in range(22):
            box(x+1.629,GATE_SOUTH+(j+.5)*span/22,5.315+.79*i,.008,span/22-.012,.012,'#70493A')
    old_entry.soffit()
    group('西门｜门额金字与连接销','西门｜旧门楼细部')
    addmat('oldGold','#EBBC70',.293,.61)
    for c,y in zip("湖南生物機電職業技術學院",GOLD_LINE):
        brush(c,x-1.728,y,6.498,1.215,'oldGold',-pi/2,.054)
        for dy in (-.205,.205):
            beam((x-1.659,y+dy,6.49),(x-1.7,y+dy,6.49),.026,'darkBronze')
    group('西门｜校徽墙与徽章','西门｜旧门楼细部',
          {'取形依据':'全景 56_b 外侧、54_f 内侧。南高北低，挂板缝水平。斜率及厚度为影像估值。'})
    plain('crestWall','#653822','#895236',2.823,92,.0024,.456)
    geo(crest_prism(),quads,'crestWall')
    for h in [8.117+.55*i for i in range(7)]:
        end=right-min(CREST_WIDTH,max(0.,h-CREST_LOW+.011)*CREST_WIDTH/(CREST_HIGH-CREST_LOW))
        if end-left<.05:continue
        for xx in (a-.004,a+CREST_DEPTH+.004):
            box(xx,(left+end)/2,h,.008,end-left,.019,'#70493A')
    bar((a+CREST_DEPTH/2,left,CREST_HIGH+.022),(a+CREST_DEPTH/2,right,CREST_LOW+.022),
        CREST_DEPTH+.042,.040,'#523C30')
    for xx in (a-.028,a+CREST_DEPTH+.028):
        for s in (-1,1):box(xx,yy+s*.175,8.544+RISE*.5,.04,.077,1.588+RISE,'#503831')
    for s in (-1,1):
        beam((a-.048,yy+.177*s,z-.408),(a-.135+.031+.053/SCALE,yy+.177*s,z-.408),.035,'brushed',10)
    group('西门｜校徽圆盘','西门｜旧门楼细部')
    identity.west_crest(a-.135,yy,z,SCALE)
    old_entry.panels()
    old_entry.watch_room()
    old_entry.machines()
    flush()
    orient([ob for ob in bpy.data.objects if ob not in before])
    old_entry.paint()
    flush()

def memorials():
    import history
    history.build()
    from memorial import build as founder
    founder()
    from stonework import boulder
    boulder()

def build(with_park=True):
    from finishes import course,plain
    course('westStone','#724735','#97634F','#4F392D',1.205,.746,.01,True,0,.32)
    addmat('polished','#24242B',.23,.11)
    addmat('bronze','#A46B39',.48,.58)
    if with_park:park_bridge()
    gateway()
    if with_park:memorials()
    flush()
