"""Residence precinct. Use the 2024 approved footprint and the school photos.
The roof and balconies are a visual reconstruction. No as-built survey is implied.
"""
from kit import *
import json
from random import Random
from finishes import course,plain
from campus_arch import balcony

R='eastResidenceRed'
T='eastResidenceWhite'
P='eastResidenceBase'
S='#395362'
LIP=1.16

def finishes():
    if R in MAT:return
    addmat('inlay','#655D55',.59)
    course(R,'#963632','#A74640','#873734',.231,.075,.005,True,.5)
    course(T,'#DFDFD2','#EEEBDE','#C0C0B9',.241,.081,.004)
    plain(P,'#403A39','#676767',3.331,41,.005,.546)
    addmat('residenceCap','#F1EFE4',.44,.19)
    addmat('apartmentPlinth','#62595A',.6)

def face_from(a,b,height):
    from buildings import Wall
    class OffsetWall(Wall):
        def pos(self,u,d,z):return super().pos(u,d,z+height)
    return OffsetWall(a,b)

def balconies(f,H,n,number,rng):
    """Line the actual wing, keeping the notch open and decks out of the stair core."""
    step=H/n
    b=f.block
    span=f.L-.36
    gap=span/number
    mid=f.L/2
    # The base of a recessed ground-floor gallery meets the apron.
    floor=f.pos(mid,0.,0.)[2]
    if floor>.029:
        thickness=floor-.029
        b(mid,.7425,-thickness/2,span+.084,1.443,thickness,'apartmentPlinth')
    for j in range(n):
        z=step*j
        tone=T if j==n-1 else R
        b(mid,.735,z+.0825,span+.14,1.465,.165,'paleWall')
        if j:
            b(mid,1.356,z+.525,span+.098,.147,.72,tone)
            b(mid,1.356,z+.915,span+.152,.18,.06,'creamParapet')
            b(mid,1.354,z+1.179,span+.128,.053,.066,'silver')
        for k in range(number):
            u=.18+(k+.5)*gap
            f.pane(u-.645,.035,z+1.474,1.337,2.23,2,S,rng.choice(('glass','glass3','glass2')))
            f.pane(u+.852,.038,z+1.828,1.152,1.49,2,S,'glass2')
            balcony(f,u,j,z+step*.5,step,gap,rng)
            if j:
                for a in (-.27,.27):b(u+gap*a,1.354,z+1.048,.027,.038,.225,'brushed')
            if j and (k%2 or j%3):f.condenser(u-.868,z+3.057)
            if j and rng.random()<.253:
                b(u+rng.uniform(-.78,.78),1.459,z+.964,.673,.021,.526,
                    rng.choice(('#C8DBDD','#637698','#9E674F','#F4EDD5','#2C414F')))
        for k in range(number+1):
            u=.18+k*gap
            b(u,.678,z+step*.5+.0825,.121,1.353,step-.165,tone)
    for k in range(1,number,2):
        u=.18+k*gap+.065
        cyl(*f.pos(u,1.491,H*.5),.044,H,'rainPipe',10)
        for j in range(n):cyl(*f.pos(u,1.491,step*j+.28),.062,.049,'silver',10)
    b(mid,1.061,H+.092,span+.305,2.119,.184,'creamParapet')
    b(mid,1.874,H+.514,span+.305,.477,.66,S)
    b(mid,1.908,H+.967,span+.307,.593,.246,T)
    b(mid,1.913,H+1.125,span+.345,.63,.07,'residenceCap')
    for end in (.11,f.L-.11):
        b(end,.886,H+.58,.111,1.63,LIP,'residenceCap')

def gable(f,H,n,east):
    L=f.L;b=f.block;step=H/n
    b(L*.5,.055,H-step*.5,L,.114,step,T)
    for u in (.326,L-.326):
        b(u,.199,(H-step)*.5,.433,.382,H-step,R)
        b(u,.217,H-step*.5,.458,.421,step,T)
    u=L*(.557 if east else .397)
    b(u,.041,(H-step)*.5,4.081,.091,H-step,'#863936')
    for i in range(n):
        z=i*step
        f.pane(u,.117,z+1.823,1.264,1.562,2,S,'glass')
        if east:
            b(u-4.378,.185,z+step-.106,6.069,.367,.208,'creamParapet')
            f.pane(u-4.115,.101,z+1.81,2.143,1.62,3,S,'glass2')
            f.condenser(u-6.087,z+1.382)
        else:b(u,.165,z+.974,1.538,.315,.099,'cream')
    for v in (u-1.893,u+1.893):
        cyl(*f.pos(v,.167,H*.5),.064,H,'rainPipe',10)

def entrance(f,H,n,floor,north,projection):
    """White roof band, stair glazing and a sheltered landing with four rises."""
    b=f.block;m=f.L/2;step=H/n
    b(m,.041,H-step*.5,f.L,.087,step,T)
    for s in (-1,1):
        b(m+s*3.53,.095,H*.5,.261,.188,H,T if north else R)
    for i in range(1,n):
        z=i*step+.592
        f.pane(m,.025,z,1.768,1.383,2,S,'glass2')
        b(m,.172,z-.809,1.965,.336,.091,'paleWall')
    b(m,.122,1.692,5.42,.241,3.38,P)
    f.pane(m,.246,1.618,4.561,2.973,6,'brushed','glass3')
    for s in (-1,1):
        b(m+2.74*s,projection-.39,1.743,.234,.264,3.486,P)
        b(m+2.74*s,projection-.39,.183,.326,.365,.366,'granite')
    b(m,projection/2,3.61,7.337,projection,.248,S)
    b(m,projection/2,3.807,7.394,projection+.021,.146,T)
    for i in range(8):
        b(m+(i-3.5)*.615,projection-.705,3.477,.112,.142,.019,'frost')
    h=(floor-.029)/4
    landing=projection-.14
    b(m,landing/2,-2*h,6.624,landing,4*h,'stoneCourse')
    for j in range(1,4):
        z=-j*h
        b(m,landing+.312*(j-.5),(-4*h+z)/2,6.624,.312,(4-j)*h,'granite')
        b(m,landing+.312*j-.046,z+.002,6.58,.047,.004,'steel')
    for s in (-1,1):
        u=m+3.075*s
        for j in range(4):
            v=landing-.156+j*.312
            cyl(*f.pos(u,v,.434-j*h),.029,.868,'brushed',10)
        beam(f.pos(u,landing-.156,.868),f.pos(u,landing+.78,.868-3*h),.038,'brushed',12)

def build(rec):
    finishes()
    pts=rec['points']
    floor=rec['floor_z']; n=rec['floors'];height=rec['height']
    H=height-LIP;z=H+floor
    rng=Random(971)
    a=json.loads((ROOT/'data/east_plan.json').read_text('utf8'))['site']
    assert pts==a['主体'] and len(pts)==10
    B.props.update({'参考照片':'gate_east.jpg、lake.jpg。红色高层作为外观参考，楼号不可辨。',
        '楼层与屋面':'图示 H=39.2 m 暂取室内地坪至女儿墙顶。电梯机房高度单独估计。',
        '开间依据':'依据主跨、北面偏东楼梯间和照片窗带估计。开间不代表实际房间数量。',
        '室内地坪_m':floor,'女儿墙标高_m':floor+height})
    slab(pts,-.14,z-.102,R)
    slab(pts,z-.102,z,'terrace')
    x0,y0=pts[0];x1,y1=pts[2]
    west,east=pts[7][0],pts[6][0]
    faces=[face_from(p,q,floor) for p,q in zip(pts,pts[1:]+pts[:1])]
    for j,f in enumerate(faces):
        m=f.L/2
        f.block(m,.038,-.11,f.L,.079,.80,'apartmentPlinth')
        # Blue-grey shadow line under the stepped roof fascia.
        f.block(m,.087,H+.106,f.L,.174,.212,'creamParapet')
        f.block(m,.043,H+.528,f.L,.129,.632,S)
        f.block(m,.057,H+.967,f.L,.175,.246,T)
        f.block(m,.069,H+1.125,f.L,.208,.07,'residenceCap')
        if j in (1,9):gable(f,H,n,j==1)
        if j in (2,8):balconies(f,H,n,{2:3,8:8}[j],rng)
        if j==4:
            for i in range(n):
                f.pane(m,.052,i*H/n+1.91,1.864,1.714,2,S,'glass3')
                f.block(m,.24,(i+1)*H/n-.183,2.936,.491,.194,T)
        if j in (5,7):
            f.block(m,.038,H-H/n*.5,f.L,.081,H/n,T)
    balconies(face_from(pts[0],(west,y0),floor),H,n,8,rng)
    balconies(face_from((east,y0),pts[1],floor),H,n,4,rng)
    entrance(faces[6],H,n,floor,True,2.345)
    entrance(face_from((west,y0),(east,y0),floor),H,n,floor,False,a['南门深度'])
    # Roof drainage, inset stair overrun, vent grilles, two end plant rooms.
    for i in range(1,17):
        x=x0+(x1-x0)*i/17
        length=y1-y0-(2.57 if east<x<pts[3][0] else .29)
        box(x,y0+.128+length*.5,z+.004,.024,length,.008,'inlay')
    for j in range(1,7):
        box((x0+x1)/2,y0+2.878*j,z+.004,(x1-x0)-.292,.02,.008,'inlay')
    m=(west+east)/2
    box(m,y1+.141,z+1.544,east-west-.344,6.288,3.088,T)
    box(m,y1+.141,z+3.201,east-west-.111,6.665,.226,'creamParapet')
    for j in range(10):
        box(m,y1+3.334,z+1.605+j*.117,3.013,.11,.075,S)
    for x in (x0+2.31,x1-2.31):
        box(x,y0+10.84,z+1.027,3.521,5.419,2.054,T)
        box(x,y0+10.84,z+2.138,3.714,5.642,.168,'creamParapet')
        for j in range(9):
            box(x,y0+13.571,z+.757+.104*j,2.373,.067,.058,S)
    for xx in (x0+7.14,x1-8.8):
        for j in range(3):
            u=xx+j*1.6
            box(u,y0+7.17,z+.26,1.092,1.344,.518,'silver')
            cyl(u,y0+7.17,z+.556,.413,.079,'darkBronze',24)
            for k in range(6):
                a=k*pi/6
                box(u,y0+7.17,z+.611,.802,.017,.025,'metal',a)

def existing(rec):
    """Existing block SW of the project boundary. Keep the full OSM perimeter."""
    finishes()
    pts=rec['points'];n=rec['floors'];floor=rec['floor_z'];H=rec['height']
    rng=Random(7388)
    step=(H-.69)/n;roof=floor+step*n
    B.props.update({'图示建筑高度_m':H,'既有楼体判读':'西南既有学生公寓，楼号按底图。层数、红砖、窗列及蓝灰檐带估算。'})
    slab(pts,-.14,roof-.103,R)
    slab(pts,roof-.103,roof,'terrace')
    for j,(p,q) in enumerate(zip(pts,pts[1:]+pts[:1])):
        f=face_from(p,q,floor);b=f.block;L=f.L
        b(L/2,.056,.241,L,.113,.549,P)
        for z,w,d,m in ((H-.592,.196,.476,'creamParapet'),(H-.314,.36,.243,'#365366'),(H-.108,.052,.254,'silver'),(H-.041,.082,.281,T)):
            b(L/2,d*.493,z,L,d,w,m)
        if L<4.75:continue
        count=max(1,int((L-.69)/3.271))
        gap=(L-.6)/count
        for i in range(n):
            z=i*step
            if L>21 and i:
                b(.5*L,.365,z+.065,L-.16,.735,.127,'paleWall')
                b(.5*L,.658,z+.564,L-.249,.108,.847,R)
                b(.5*L,.664,z+1.023,L-.233,.133,.071,'creamParapet')
                b(.5*L,.654,z+1.226,L-.275,.056,.066,'brushed')
            for k in range(count):
                u=.30+(k+.5)*gap
                if not i and j in (2,8,10) and k==count//2:
                    f.pane(u,.124,z+1.39,min(3.,gap-.32),2.534,4,'brushed','glass3')
                    b(u,1.084,z+2.903,gap+.26,2.177,.178,'creamParapet')
                    b(u,1.052,z-.016,gap+.31,2.091,.042,'granite')
                else:
                    f.pane(u,.075,z+1.772,min(2.215,gap-.62),1.593,3,S,rng.choice(('glass','glass2','glass3')))
                    if L>21:
                        b(u-.458*gap,.344,z+step/2,.115,.672,step,R)
                        if i and k%3==1:f.condenser(u+.767,z+2.648)
        for u in (.16,L-.16):cyl(*f.pos(u,.18,n*step*.5),.059,n*step,'rainPipe',10)
    for x,y in ((37.35,-146.74),(77.61,-143.06),(103.38,-144.97)):
        box(x,y,roof+1.089,5.122,3.841,2.178,T)
        box(x,y,roof+2.243,5.424,4.138,.13,'#31556A')
        for j in range(9):box(x,y+1.946,roof+.828+j*.107,2.72,.053,.064,S)
