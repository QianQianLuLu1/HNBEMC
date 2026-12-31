"""Paved edges of the athletics field from the school panorama faces 52 / 53.
Current meet photographs take precedence for the blue and white rail.
"""
import json
from random import Random
from kit import *
from finishes import course
from mobility import sedan
from site_sections import FENCE_X,TRACK_TREES
from track_stations import POLES

def service_desk():
    # The dark blue fascia is legible in track_west.jpg. Its exact bay
    # is uncertain, so make it easy to move or turn off as a single collection.
    col='宿舍路｜社区服务点（位置估算）'
    group('学生社区｜服务窗与蓝色挑檐',col,{'参考':'track_west.jpg / 52_l.jpg','定位':'根据西看台、护栏和公寓相对关系推估。学生社区服务中心及中国农业银行处按 2026 年 11 月可见招牌，长度、相邻关系和侧面做估计。'})
    from buildings import Wall
    x,y=-282.035,-90.483
    for j,w in enumerate((Wall((x,y),(x-.039,y+9.38)),Wall((x-10.129,y-.036),(x,y)))):
        L=w.L;b=w.block
        d=.177 if not j else 1.283
        b(L/2,d*.49,.104,L+.46,d+.27,.201,'granite')
        b(L/2,d*.5,1.716,L,d,3.068,'peachTile')
        for i in range(3):
            u=(i+.5)*L/3
            width=L/3-.32
            ground=.234 if i==1 else .763
            height=2.935-ground
            w.pane(u,d+.066,ground+height/2,width,height,3 if i!=1 else 2,'brushed','glass3',.78,
                   sill=False,back=d)
            if i==1:
                for sign in (-1,1):
                    b(u+sign*.104,d+.208,1.49,.026,.075,.632,'silver')
                b(u,d+.182,1.34,width,.013,.107,'#BA452A')
            else:
                b(u,d+.16375,ground-.1155,width+.18,.3275,.073,'cream')
        b(L/2,d*.5+.147,3.277,L+.54,d+.547,.195,'stone')
        for k in range(4):
            cyl(*w.pos((k+.5)*L/4,d+.312,3.174),.079,.032,'frost',12)
        b(L/2,d+.404,3.818,L+.56,.152,1.121,'#13548E')
        b(L/2,d+.418,4.412,L+.62,.207,.116,'#327CBA')
        b(L/2,d+.422,3.267,L+.61,.188,.079,'silver')
        for k in range(1,8):
            b(L*k/8,d+.483,3.825,.014,.011,1.062,'#255F9C')
        if not j:
            w.text('社区服务中心',2.053,d+.515,3.8,.534,'white',.019)
            b(6.839,d+.525,3.776,5.417,.173,1.076,'#E7E4DC')
            b(6.839,d+.614,3.254,5.431,.079,.083,'#138779')
            for t in (4.171,9.515):b(t,d+.619,3.785,.095,.173,1.082,'#148A7C')
            w.text('ABC',4.944,d+.644,3.777,.466,'#202D30',.024)
            w.text('中国农业银行',7.487,d+.65,3.784,.511,'#212C2A',.021)
            for k in range(24):
                a0=k*pi/12;a1=(k+1)*pi/12
                beam(w.pos(5.846+.237*cos(a0),d+.653,3.778+.237*sin(a0)),
                     w.pos(5.846+.237*cos(a1),d+.653,3.778+.237*sin(a1)),.029,'#157567',6)
            b(5.846,d+.658,3.765,.061,.063,.401,'#157567')
            for t in (4.211,6.241,8.239):
                b(t,.241,.813,.078,.333,1.143,'#B8CAC3')
                b(t,.236,1.364,.112,.349,.043,'brushed')
        else:
            for k in range(3):
                b(1.013+k*.891,d+.493,3.83,.748,.03,.826,'#2B8C99')
                for s in (-1,1):b(1.013+k*.891+.091*s,d+.526,3.83,.048,.033,.326,'#ABCCC7')
            w.text('社区服务中心',L*.611,d+.513,3.842,.442,'#EBF5EF',.017)
            for k in (2.054,5.821,9.13):
                b(k,d+.248,1.992,.612,.031,.89,'#9A4650')
                for r in range(4):
                    b(k,d+.265,2.244-.098*r,.495,.012,.046,'#EBD7C7')
            b(.311,d+.461,1.642,.214,.154,3.324,'#DA9E61')
        # Close off the soffits and ends of the split-depth awning.
        for u in (-.245,L+.245):
            b(u,(d+.39)*.5,3.843,.093,d+.457,1.164,'#174F81')
    box(x+.161,y-.588,1.74,.341,1.37,3.31,'peachTile')
    box(x+.254,y-.666,3.815,.647,1.859,1.12,'#13548E')
    box(x+.302,y-.707,4.39,.886,1.919,.13,'#327CBA')
    flush()

def west():
    course('westParking','#969E86','#B6B5A4','#635E58',.239,.119,.006,False,.5)
    # Campus road unit is 5.7 m wide. Bays are inset next to the pink façades.
    group('西看台外｜宿舍路停车带和路沿','道路细节')
    slots=[(-280.478,-86.34),(-280.492,-80.10),(-280.52,-73.84),
           (-280.518,-49.12),(-280.519,-37.11),(-280.446,-21.13)]
    rng=Random(827);u=rng.uniform
    for k,(x,y) in enumerate(slots):
        # Leave a bearing between bays 2 and 3 for the light near the
        # kerb. End each line at its own bay, with the pad on the walk.
        start=y-3.0485+(.253 if k==2 else 0.)
        end=y+3.0485-(.253 if k==1 else 0.)
        mid=(start+end)/2
        box(x,mid,.06,2.477,end-start,.062,'westParking')
        for s in (-1,1):
            box(x,mid+s*((end-start)/2-.060),.095,2.308,.092,.008,'roadline')
            box(x+s*1.108,mid,.095,.088,end-start-.216,.008,'roadline')
        for q in (-1,1):
            box(x+.614*q,y+2.54,.14,.47,.148,.098,'#232629')
            for sign in (-1,1):
                box(x+.614*q+.144*sign,y+2.54,.194,.084,.148,.01,'#CB9937')
    for j,(x,y) in enumerate(slots):
        if j==3:continue
        group(f'宿舍路停车 {j+1:02d}','道路细节',{'停车位':'田径场西侧','参考':'全景 52_r，车位和车辆数量估计'})
        sedan(x+u(-.061,.061),y+u(-.13,.09),['white','#323E42','#8E2D21','white','#76796C','#D7DBD7'][j],
            flip=j in (1,5),yaw=pi/2+u(-.027,.024),z0=.096)
    flush()
    service_desk()

def east(x,y,r,straight):
    course('besideTrack','#82917F','#B3BFAD','#4A4641',.103,.103,.008,False)
    course('trackRose','#916A5E','#BD937D','#514942',.103,.103,.008,False)
    course('trackBrick','#533A32','#795448','#353330',.211,.064,.009,True,.5)
    addmat('trackIron','#413129',.42,.48)
    group('东直道｜树池、灰绿拼砖与导水沟','运动场',{'依据':'校方旧全景 53_f、53_r 及图集 track.jpg，按路面和栏杆边线适配'})
    # Insert square soil cut-outs at the actual tree axes. All paving edges
    # end just short of the asphalt, which is oblique to the track.
    xx=FENCE_X
    def road(v):return -171.43324+.0170728*v
    lo,hi=y-52.19,y+52.19
    holes=[]
    def collar(a,b,w,tree=False):
        holes.append([(a+q*w,b+p*w) for q,p in [(-1,-1),(-1,1),(1,1),(1,-1)]])
        inner=w-.076
        top=.102 if tree else .105
        box(a,b,top*.5,inner*2,inner*2,top,'dirt')
        for s in (-1,1):
            box(a+s*(inner+.038),b,.0725,.076,w*2,.145,'curb')
            box(a,b+s*(inner+.038),.0725,inner*2,.076,.145,'curb')
    from streetscape import leaf
    rng=Random(4531)
    from site_beds import east_width
    for i,(a,b) in enumerate(TRACK_TREES):
        # Stay inside the existing field fence and adjacent lamp socket.
        collar(a,b,east_width(i),True)
        for i in range(8):
            t=tau*i/8+rng.uniform(-.25,.25)
            q=Vector((a,b,.104))
            v=Vector((cos(t),sin(t),0))
            beam(q+v*.138+Vector((0,0,.076)),q+v*.353,.034,'#5B4635',6)
        for i in range(27):
            leaf(a+rng.uniform(-.348,.349),b+rng.uniform(-.367,.35),.111,
                 rng.uniform(0,tau),rng.uniform(.053,.114),rng.choice(['#806233','#644427','#945732']))
    for i in range(912):
        d=rng.uniform(lo,hi)
        x0=xx+rng.uniform(.187,.662) if i%3==0 else road(d)-rng.uniform(.221,.71)
        leaf(x0,d,.127,rng.uniform(0,tau),rng.uniform(.043,.101),rng.choice(['#976425','#78713A','#594832','#92733F']))
    for a,b in POLES:
        collar(a,b,.294)
        cyl(a,b,.367,.128,.582,'metal',8)
        box(a,b,.161,.406,.396,.095,'metal')
        for i in (-1,1):
            for j in (-1,1):
                cyl(a+i*.148,b+j*.141,.229,.022,.064,'brushed',6)
        for z in (.263,.643,.821,2.881,3.276):
            cyl(a,b,z,.14 if z<.7 else .088,.044,'#3F433E',12)
        box(a+.077,b,.937,.048,.115,.376,'#444642')
        box(a+.104,b,.939,.014,.087,.342,'#9E9B89')
        cyl(a,b,3.572,.079,6.773,'brushed',10,.051)
        beam((a,b,6.846),(a+.94,b,7.127),.051,'brushed')
        box(a+1.197,b,7.151,.72,.295,.106,'metal')
        box(a+1.197,b,7.088,.628,.228,.041,'frost')
    poly=[(xx+.128,lo),(road(lo)-.172,lo),(road(hi)-.172,hi),(xx+.128,hi)]
    slab(poly,.002,.116,'besideTrack',holes)
    a=xx+1.624
    cuts=sorted((h[0][1]-.051,h[1][1]+.051)for h in holes if h[0][0]-.153<a<h[2][0]+.153)
    mark=lo
    for u,v in cuts+[(hi,hi)]:
        if u>mark:box(a,(mark+u)/2,.119,.206,u-mark,.006,'trackRose')
        mark=max(mark,v)
    for i in range(25):
        v=lo+1.06+4.114*i
        if v>=hi-.25:break
        left=xx+.147;right=road(v)-.255
        # Avoid painting through a root collar.
        if any(q[0][1]-.133<v<q[1][1]+.133 for q in holes):continue
        box((left+right)/2,v,.12,right-left,.112,.008,'trackRose')
    bar((road(lo)-.127,lo,.118),(road(hi)-.127,hi,.118),.188,.073,'curb')
    # Edge and grates now share the asphalt stations in road_paint.
    group('东直道｜砖垛与分段开启的铁艺门','运动场')
    for i in (-straight,-32.39,-24.91,-20.91,-11,4,16,23,27,39,straight):
        b=y+i
        box(xx,b,1.11,.303,.296,2.218,'trackBrick')
        box(xx,b,2.225,.317,.324,.064,'trackBrick')
        cyl(xx,b,2.291,.091,.108,'trackIron')
        sphere(xx,b,2.429,.138,.138,.138,'brushed',18)
    # The two sliding leaves park on the field side of the permanent bars.
    # No floating bars across the path or the tree wells.
    for i,t in ((-24.91,-1),(27,1)):
        b=y+i
        for j in range(2):
            u=xx-.221-.093*j; v=b+t*(1.27+j*.216)
            for k in range(15):
                box(u,v+(k-7)*.135,1.198,.039,.044,1.833,'trackIron')
            for k in (-1,1):
                box(u,v+k*.998,1.198,.083,.083,1.891,'trackIron')
                box(u,v,1.198+k*.887,.075,2.046,.076,'trackIron')
                beam((u-.064,v+k*.803,.284),(u+.064,v+k*.803,.284),.067,'metal',10)
        box(xx-.26,b+t*1.42,.137,.226,2.708,.124,'trackBrick')
        box(xx-.26,b+t*1.42,.209,.226,2.708,.038,'metal')
    flush()

