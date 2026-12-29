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
    slab(BRIDGE_CROSS,-.004,.113,'parkCross')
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
    group('西门｜老校门、门楼与门房','重点建筑',{'source':'学校全景 scene56，2026年校方西侧航拍','osm_id':'way/1318424843'})
    # The surviving outline is referenced to the 2026 lakeside photograph.
    # Sign, lighting and column treatment follow the campus historical VR.
    x,y=-357.65,64
    box(-361.08,y,.057,17.86,24.64,.114,'pave')
    slab([(-370.367,58.88),(-367.488,57.326),(-354.284,57.287),(-351.541,59.337),
          (-351.541,69.165),(-353.218,70.739),(-367.411,70.739),(-370.367,69.014)],.103,.124,'asphalt')
    for s in (-1,1):
        for i in range(13):
            xx=-367.136+i*1.041
            box(xx,y+6.779*s,.151,1.031,.191,.084,'stoneCourse')
    for s in (-1,1):
        for i in range(9):
            yy=y-6+1.5*i
            bar((-366.68,yy,.128),(-363.55,yy+s*2.58,.128),.081,.004,'#D9B665')
        box(-365.08,y+6.1*s,.13,3.27,.085,.009,'#D9B665')
    from gate_stations import GATE_NORTH,GATE_SOUTH,GOLD_LINE,WATCH_END
    import old_entry
    # Main post is backed by a closed stone return wall on the south.
    box(x,53.881,2.661,3.045,5.756,5.136,'westStone')
    box(x,53.881,.267,3.217,5.891,.281,'#563931')
    box(x,72.81,2.92,2.75,2.04,5.84,'westStone')
    box(x,72.81,.47,2.97,2.35,.86,'#563931')
    for z in between(.87,5.69,8):
        box(x,72.81,z,2.778,2.061,.022,'#724A3D')
    span=GATE_NORTH-GATE_SOUTH
    yc=(GATE_NORTH+GATE_SOUTH)/2
    box(x,yc,6.5,3.25,span,2.37,'westStone')
    for z in between(5.4,7.66,3):
        box(x,yc,z,3.273,span+.03,.025,'#70493A')
    for yy in between(GATE_SOUTH+.041,GATE_NORTH-.041,22):
        box(x,yy,6.5,3.27,.024,2.31,'#70493A')
    for z in (5.29,7.71):box(x,yc,z,3.37,span+.08,.08,'#433A34')
    old_entry.soffit()
    group('西门｜门额金字与连接销','西门｜旧门楼细部')
    addmat('oldGold','#EBBC70',.293,.61)
    for c,yy in zip("湖南生物機電職業技術學院",GOLD_LINE):
        brush(c,x-1.728,yy,6.498,1.212,'oldGold',-pi/2,.063)
        for dy in (-.205,.205):
            beam((x-1.614,yy+dy,6.49),(x-1.745,yy+dy,6.49),.026,'darkBronze')
    group('西门｜校徽墙与徽章','西门｜旧门楼细部')
    yy=y-8.81
    box(x,yy,9,2.05,3.52,3.4,'westStone')
    for zz in between(7.92,10.46,4):
        box(x,yy,zz,2.07,3.548,.028,'#70493A')
    for u in [-.18,.18]: box(x-1.06,yy+u,8.35,.095,.093,1.45,'#67443B')
    identity.west_crest(x-1.206,yy,9.39)
    old_entry.panels()
    group('西门｜北门房和道闸','重点建筑',{'参照':'全景 56_r 中的北门房檐口、内侧门禁。周围店面状态待核'})
    # The roof projects past the edge of the guard room.
    box(x,(72.952+WATCH_END)*.5,4.029,6.829,72.952-WATCH_END,.752,'westStone')
    box(x,(72.952+WATCH_END)*.5,4.45,6.84,72.952-WATCH_END,.14,'metal')
    box(x-3.416,76.616,3.561,.083,9.427,.132,'oldTrim')
    box(x,77.12,1.93,5.56,6.73,3.86,'westStone')
    box(x,77.12,3.99,6.76,8.34,.8,'westStone')
    box(x,77.12,4.45,6.84,8.48,.14,'metal')
    pane(x-2.86,77.12,2.16,5.49,2.12,False,6,2)
    pane(x,73.67,2.16,4.72,2.12,True,4,2)
    box(x,77.12,.5,5.8,6.9,1,'stone')
    for i in (-1,1):
        box(x-2.993,77.12,2.154+i*1.138,.404,5.677,.112,'oldPillar')
        cyl(x-2.891,77.12+i*3.099,2.182,.039,3.519,'rainPipe',10)
    for i in range(6):
        box(x-2.996,74.84+i*.912,2.416,.04,.033,1.669,'oldMirror')
    box(x-2.999,77.12,2.769,.051,5.503,.038,'brushed')
    for yy in (60.3,67.68,69.46,71.68):
        box(x,yy,.65,1.97,.39,1.2,'silver')
        box(x,yy,1.26,2.09,.43,.125,'steel')
        box(x-.86,yy,1.35,.26,.34,.23,'glass2')
    # Leave the vehicle lane open as in the historic view.
    cyl(-358,67.08,.62,.158,1.2,'steel')
    box(-358,67.08,1.903,.105,.132,1.564,'white')
    for i in range(3):box(-358,67.08,1.457+.471*i,.118,.144,.201,'red')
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
