"""East Lake track. The occupied dais in 2026 photos is a permanent three-bay structure.
The large printed board, flags and podium disappear between events and are omitted.
"""
from kit import *
from site_sections import DAIS_X as X, DAIS_Y as Y, DAIS_HEIGHT as H, DAIS_SPAN, DAIS_WIDTH, DAIS_BAY as W, DAIS_SILL, DAIS_EAVES as E
from finishes import course,plain
COL='运动场'
L=DAIS_SPAN/2
T='daisTiles'
M='canopyWhite'
N='brushed'
def railing(x,a,b,z,n):
    for i in range(n+1):
        y=a+(b-a)*i/n
        cyl(x,y,z+.554,.028,1.,N,10)
        cyl(x,y,z+.027,.069,.054,'silver',12)
        if i<n:
            cyl(x,a+(b-a)*(i+.5)/n,z+.373,.014,.738,N,7)
    for h,r in ((.335,.017),(.714,.018),(1.083,.037)):
        beam((x,a,z+h),(x,b,z+h),r,N,10)

def structure():
    # The visible front lip repeats about every 7.4 x 4.9 pixels at
    # 82 pixels per metre in the front view. Dimensions are estimates.
    course(T,'#62676A','#797D80','#BCC1BD',.09,.059,.006,True,0.,.84)
    plain('daisPlaster','#C8C9BF','#F4F0E5',1.57,48,.008,.79)
    plain('tensioned','#E1DBCF','#F9F8F6',1.45,101,.001,.41)
    addmat(M,'#D7DACA',.378,.14)
    from stepped_shell import emit
    from stand_sections import BASE,UPPER,pedestal,deck,screen
    group(BASE,COL,{'依据':'学校第二十届田径运动会开幕，2026年11月。外侧通道后方布置为推估。',
                    '平台标高_m':H,'门洞净宽_m':DAIS_WIDTH})
    emit(pedestal())
    emit(deck())
    # Recessed glazing, jambs and a single row of vertical grilles. The two
    # apertures are part of the solid rather than plates covering the tile.
    roof=H-.518
    for side in (-1,1):
        x=X-.192;y=Y+side*5.65;z=DAIS_SILL+.3695
        box(X-.382,y,z,.078,1.36,.739,'glass3')
        for e in (-1,1):
            box(X-.268,y+e*.656,z,.142,.048,.641,'metal')
            box(X-.268,y,z+.345*e,.142,1.36,.049,'steel')
            box(X-.177,y,z+.345*e,.04,1.36,.049,N)
        for j in range(-4,5):cyl(x+.025,y+.136*j,z,.012,.641,'brushed',8)
        box(x+.046,y,z-.009,.018,1.327,.022,'brushed')
        for d in (3.71,10.16):
            box(X-.035,Y+side*d,roof-.075,.314,.289,.150,'stone')
        # Rear service hatches and louvres seated on the return.
        for y0 in (4.97,9.66):
            q=Y+side*y0
            box(X-3.372,q,1.18,.09,2.45,2.10,'steel')
            for j in range(21):box(X-3.457,q,.185+j*.097,.08,2.326,.085,'#898D91')
            for d in (-1,1):box(X-3.463,q+1.19*d,1.18,.092,.05,2.10,N)
    # Back of the vestibule. Only the shaded face and the small right-hand
    # opening can be identified in the school photograph.
    box(X-3.514,Y-.4,1.1635,.176,2.66,2.111,'#434443')
    box(X-3.482,Y+1.33,1.131,.124,.8,2.046,'#212120')
    for dy in (.953,1.706):box(X-3.385,Y+dy,1.131,.07,.046,2.046,'#454947')
    box(X-3.473,Y+1.33,2.1865,.246,.8,.065,'#4E5250')
    box(X-3.383,Y+1.1,1.151,.074,.027,.323,'brushed')
    box(X-3.38,Y-.40,.233,.092,2.66,.25,'#343439')
    for i in range(6):box(X-3.359,Y-1.19,.477+i*.239,.134,.127,.217,'#393A3A')
    for xx in (-1,-2.62):cyl(X+xx,Y,2.2035,.136,.031,'frost',16)
    # Sliding leaves and centre stops. Preserve the lower centre landmark.
    for s in (-1,1):
        box(X-3.055,Y+s*.594,H+1.204,.063,1.082,2.408,'lobby')
        for d in (.0265,1.1615):box(X-3.036,Y+s*d,H+1.204,.072,.053,2.408,N)
        box(X-2.985,Y+s*.109,H+1.167,.077,.028,.56,'silver')
    group(UPPER,COL,{'依据':'四个主斜撑轴线处留口，墙背及栏板由照片估计。'})
    emit(screen())
    for s in (-1,1):
        for d in (.18,2.76):
            spans=[(1.332,L-.144)]if d<1 else [(1.332,.5*W-.213),(.5*W+.213,1.5*W-.213),(1.5*W+.213,L-.144)]
            for a,b in spans:box(X-2.937,Y+s*(a+b)/2,H+d,.072,b-a,.097,'porcelain')
    railing(X+.129,Y-L+.614,Y+L-.614,H,21)
    for side in (-1,1):
        q=Y+side*(L-.112)
        for h in (.32,.73,1.08):beam((X-.34,q,H+h),(X-1.38,q,H+h),.026,N)
        for x in (-.34,-1.38):cyl(X+x,q,H+.534,.028,1.068,N)
    flights()

def flights():
    from stand_sections import STAIRS,flight,banks,bleacher,DEPTH,RISER,LIP
    from stepped_shell import emit
    group(STAIRS,COL,{'依据':'全景及运动会照片。两侧踏步等分，梯段和坐席下缘沿场边留缝。'})
    for side in (-1,1):emit(flight(side))
    for side,j,cy,span in banks():emit(bleacher(cy,span))
    group('西看台｜梯段扶手、座面与展板',COL)
    for side in (-1,1):
        for u in (-3.29,-1.498):
            for i in range(0,16,3):
                y=Y+side*(L+DEPTH*(i+.5))
                z=H-RISER*(i+1)
                cyl(X+u,y,z+.024,.052,.048,'silver',12)
                cyl(X+u,y,z+.515,.029,.934,N,10)
            for d in (.48,.98):
                def post(t):
                    return X+u,Y+side*(L+DEPTH*t),H-RISER*(t+.5)+d
                beam(post(-.018),post(16.018),.033,N,12)
    for side,j,cy,span in banks():
        for k in range(3):
            xx=X-LIP-.732*(k+.5)
            z=.389+.304*k
            for offset in (-.25,.25):
                box(xx,cy+offset*span,z+.02,.457,span*.423,.04,'#848986')
        if j==1:
            for d in (-1.415,1.415):cyl(X-2.394,cy+d,1.398,.029,.802,N,10)
            box(X-2.394,cy,2.0645,.058,3.28,.531,'white')
            box(X-2.3515,cy,2.0645,.027,3.12,.398,'#3C7B93')

def membrane():
    # Three saddle-shaped strips span four inclined tapered supports. At the back,
    # a triangular tension panel reaches a lower corner at each side.
    group('西看台｜三跨白色张拉膜与弧肋',COL,{'实拍':'stand_bays.png / stand_front.jpeg / track.jpg','膜顶开间数':3,'单跨估长_m':W})
    from site_sections import sail,DAIS_MAST,DAIS_TIP,DAIS_FRONT,wing_end
    def lowered(pt,a):return (*pt[:2],pt[2]-a)
    # One connected fabric. Both wings share their entire side edge with
    # the nearest bay. Keep the ridges sharp by splitting the normals there.
    verts=[sail(min(i//18,2),(i-18*min(i//18,2))/18,v/10) for i in range(55) for v in range(11)]
    panels=[(p,p+1,p+12,p+11) for p in range(54*11) if p%11!=10]
    for d,i in [(-1,0),(1,54)]:
        cap=len(verts)
        verts.append(wing_end(d))
        for v in range(10):
            k=i*11+v
            panels.append((cap,k,k+1) if d==1 else (cap,k+1,k))
    geo(verts,panels,'tensioned')
    # Sweep a single closed rib along each polyline. In a span at
    # constant depth both X and Z are affine functions of the rise.
    from pitch_goal import tube
    for j in range(3):
        for depth in (0,.3,.6,1.):
            r=.094 if depth==1 else .059
            curve=[lowered(sail(j,k/18,depth),r*(1.04 if depth==1 else 1.16)) for k in range(19)]
            axis=(Vector(curve[-1])-Vector(curve[0])).cross(Vector(curve[9])-Vector(curve[0]))
            tube(curve,r,axis,8,M)
        for t in (.25,.5,.75):
            tube([lowered(sail(j,t,v/10),.024) for v in range(11)],.014,(0,1,0),5,'#BAAEA0')
    for j in range(4):
        y=Y+(j-1.5)*W
        x=X+DAIS_MAST
        def seam(v):return sail(min(j,2),int(j==3),v)
        tube([lowered(seam(k/10),.077) for k in range(11)],.062,(0,1,0),10,M)
        cyl(X-2.559,y,H+.10375,.267,.2075,'stoneCourse',16)
        base=(X-2.559,y,5.283)
        foot=H+.2075
        cyl(X-2.559,y,(foot+6.643)/2,.159,6.643-foot,M,16,.094)
        head=(x,y,6.32)
        beam(base,head,.139,M,14)
        beam(head,seam(0),.085,M,10)
        beam(base,lowered(seam(1),.047),.108,M,14)
        beam((base[0],y,6.14),lowered(seam(.73),.033),.072,M,10)
        cyl(x,y,(DAIS_TIP+6.32)*.5,.093,DAIS_TIP-6.32,M,14,.072)
        for s in (-1,1):
            if 0<=j+.5*s<=3:
                arm=sail(j if s==1 else j-1,.5,1)
                beam((x,y,DAIS_TIP-1.71),arm,.012,N,6)
                beam((x,y,DAIS_TIP-1.635),(x,y+.45*s,DAIS_TIP-2.06),.027,M,8)
                beam((X-2.559,y,5.71),sail(j if s==1 else j-1,.135 if s==1 else .865,.3),.053,M,8)
        beam((x,y,DAIS_TIP-.196),seam(0),.016,N,7)
        for h in (DAIS_TIP-.157,DAIS_TIP-1.647,7.07):
            cyl(x,y,h,.108,.09,'silver',12)
        for z in (H+.215,5.298,6.089):
            cyl(X-2.559,y,z,.164,.054,'silver',12)
        if j in (0,3):
            d=-1 if j==0 else 1
            q=wing_end(d)
            for p in (seam(0),seam(1),(base[0],y,6.14),(x,y,DAIS_TIP-.048)):
                beam(q,p,.04 if p[2]<8.5 else .017,M,8)
    # The same two black line arrays are visible in the long shot in 2025
    # and the head-on view in November 2026, independently of the backdrop.
    group('西看台｜双侧吊挂音箱、走线与檐下投光灯',COL,
          {'影像依据':'track.jpg / stand_bays.png','估计部分':'箱体分段、支架节点、布线及灯具比例'})
    addmat('daisAudio','#20232A',.53,.14)
    for side in (-1,1):
        y=Y+side*1.5*W
        x=X+.388
        hook=sail(0 if side<0 else 2,0 if side<0 else 1,(x-X+4.56)/(DAIS_FRONT+4.56))
        for s in (-1,1):
            beam(hook,(x,y+.306*s,6.465),.024,N)
            bar((x,y+.309*s,6.508),(x,y+.309*s,4.921),.036,.042,'darkBronze')
        box(x,y,6.45,.514,.684,.076,'steel')
        for k in range(4):
            z=6.243-k*.373
            box(x,y,z,.504,.612,.358,'daisAudio')
            box(x+.261,y,z,.025,.577,.322,'#11181D')
            for t in (-1,1):box(x+.254,y+t*.302,z,.04,.021,.341,'#454649')
            for u in range(5):
                box(x+.276,y,z+.058*(u-2),.009,.542,.008,'#262C33')
        beam((x-.223,y,6.46),lowered(hook,.062),.014,'#303238',6)
        tip=wing_end(side)
        for t in (.153,.815):
            p=tuple(a*t+b*(1-t) for a,b in zip(sail(0 if side<0 else 2,0 if side<0 else 1,1),tip))
            beam(p,lowered(p,.31),.027,N)
            box(*lowered(p,.351),.203,.455,.236,'steel')
            box(p[0]+.105,p[1],p[2]-.351,.025,.408,.198,'frost')
    flush()

def paint(x,y,outer,length,lane):
    # Short triangular exchange marks and run-in dashes, kept off the white dividers.
    group('田径场｜接力黄标、弯道虚线与排水箅',COL,{'实拍':'track_south.jpeg / track_north.jpg','注':'按照片分段设置，非比赛放线图。'})
    for s in (-1,1):
        def arc(r,phi):
            return (x+r*cos(phi),y+s*(length+r*sin(phi)),.102)
        for i in range(8):
            r=outer-lane*(i+.5)
            phi=(.33+i*.086 if s<0 else pi-.32-i*.087)
            a,b=arc(r-.343,phi),arc(r+.346,phi)
            bar(a,b,.047,.006,'#F3C148')
            bar(a,arc(r-.217,phi+.003),.042,.007,'#F6BF35')
            for k in range(8):
                t=.421+.022*k+i*.067
                if s>0:t=pi-t
                bar(arc(r+.27,t),arc(r+.27,t+.011),.044,.006,'#EEECDD')
        for i in range(14):
            theta=pi*(.5+i)/14
            r=outer-8*lane-.14
            for j in range(7):
                mid=theta+(j-3)*.00112
                bar((*arc(r-.047,mid)[:2],.127),(*arc(r+.048,mid)[:2],.127),.021,.006,'#505251')
    flush()
