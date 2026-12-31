"""一教北侧实验楼。校方全景 1_f 可见三层窗列、屋顶转折和一段架空步道。
后檐、东翼、连廊南端及支撑在遮挡区，按同一组建筑的外部尺度推估。
"""
from random import Random
from kit import *

ID=1318424860
from site_sections import LAB_AXIS as AXIS, LAB_PIERS_Y as PIERS_Y, LAB_ACCESS
SOUTH=112.577
NORTH=138.522
LOW=3.909
HIGH=4.346
W=2.575
RED='oldVermilion'
EDGE='#F1DCCD'

def opening(f,x,z,w,h,parts,style,grille=False):
    f.pane(x,.084,z,w,h,parts,'#B8B4AF',style,.743,sill=False)
    b=f.block
    # Fit the plaster surround against the profile. End the jambs on
    # the original sill datum and support the head on both jambs.
    for s in (-1,1):
        b(x+s*(w/2+.1295),.072,z-.0105,.095,.144,h+.179,EDGE)
    b(x,.077,z+h/2+.12875,w+.354,.154,.0995,EDGE)
    b(x,.0395,z-h/2-.0895,w+.164,.079,.021,EDGE)
    b(x,.15425,z-h/2-.154,w+.42,.3085,.108,'#C4B4A4')
    if grille:
        for sign in (-1,0,1):b(x,.243,z+sign*h*.452,w+.174,.044,.032,'steel')
        n=ceil(w/.135)
        for i in range(n+1):
            b(x+w*(i/n-.5),.243,z,.018,.027,h+.089,'steel')

def door(f,u,h,depth,width):
    b=f.block
    b(u,.073,h+1.334,width,.227,2.778,'inset')
    b(u,.196,h+1.195,width-.185,.067,2.347,'glass3')
    for s in (-1,1):
        b(u+s*(width/2+.062),.183,h+1.381,.149,.333,2.773,EDGE)
        b(u+s*.087,.266,h+.971,.033,.108,.494,'brushed')
    b(u,.244,h+1.206,.042,.074,2.354,'brushed')
    b(u,.213,h+2.393,width,.073,.112,'#897568')
    b(u,.183,h+2.817,width+.332,.333,.172,EDGE)
    b(u,.047+depth*.5,h+2.974,width+.65,depth,.094,RED)

def rear_landing(f,H):
    """Northern return of the raised centre of No. 1, clear above the service road."""
    assert f.c<-.99 and 11.5<f.L<13.6, '一教连廊门必须位于中翼的北向长边'
    u=(AXIS-f.x)/f.c
    assert 5.17<u<f.L-5.17
    f.band(.197,.143,.377,'stoneCourse')
    door(f,u,LOW,.723,2.116)
    for j in range(3):
        for sign in (-1,1):
            opening(f,u+sign*3.925,1.923+j*H/3,1.935,1.811,3,'glass',j==0)
        if j!=1:opening(f,u,1.941+j*H/3,2.139,1.832,3,'glass3',j==0)

def front(f,H,index):
    b,p,L=f.block,f.pos,f.L
    rng=Random(4518+index)
    f.band(.204,.21,.411,'stoneCourse')
    f.band(H-.287,.281,.303,RED)
    f.band(H-.073,.411,.118,EDGE)
    if L<3.16:return
    main=index==2
    hinge=(AXIS-f.x)/f.c if main else L*.5
    if main:
        assert f.c>.99 and 20.4<hinge<L-20.4, '实验楼连廊门必须在南向主立面中部'
        door(f,hinge,HIGH,.391,1.979)
        door(f,hinge,.142,1.227,2.226)
        b(hinge,.361,.081,3.179,.878,.134,'granite')
    # Five pairs of framed openings flank an upper-level door in the
    # visible half of the south facade. The opposite half uses its pitch.
    if main:
        centres=[hinge+s*(3.724+3.784*k) for s in (-1,1) for k in range(5)]
    else:
        n=max(1,round((L-.37)/3.689))
        centres=[.41+(i+.5)*(L-.82)/n for i in range(n)]
    for j in range(3):
        z=H*j/3+2.181
        if j==2 and main:opening(f,hinge,z,2.219,1.994,3,'glass2')
        for i,u in enumerate(centres):
            w=2.111 if main else min(2.054,(L-.82)/n-.783)
            opening(f,u,z,w,2.061,3,rng.choice(['glass3','glass','glass','glass2']),j==0)
            if j>0 and (3*i+j*2+index)%9==0 and min(u,L-u)>2.45:
                f.condenser(u,z-1.64)
    for x in ([.325,hinge-2.64,hinge+2.64,L-.343] if main else [.307,L-.307]):
        cyl(*p(x,.143,H*.495),.058,H*.99,'#9D4233')
        for i in range(8):
            cyl(*p(x,.143,.712+i*1.536),.07,.059,'brushed',9)
        beam(p(x,.143,.261),p(x,.299,.155),.058,'#862D21')
    if main:
        for sign in (-1,1):
            for i in range(6):
                xx=hinge+sign*(1.826+3.784*i)
                b(xx,.063,H*.5,.161,.188,H-.416,'#BC5142')
            b(hinge+sign*1.973,.218,6.164,.114,.087,11.917,'#E6D4C2')

def abutting_roof(pts,H,index):
    """Tie each low hip to the plan's party line. Replace the gutter on
    the high wall by an upstand and flashing. Keep the opposite fascia
    and eave. The cover and drainage detail are estimates.
    """
    from buildings import Wall,_pitched_roof
    side=Wall(pts[index+1],pts[index])
    run=[(x-side.x)*side.c+(y-side.y)*side.s for x,y in pts]
    depth=max((x-side.x)*side.s-(y-side.y)*side.c for x,y in pts)
    start,end=min(run),max(run)
    # Allow the sloping hip battens to return without piercing the high wall.
    off=.574
    at=lambda v:side.pos(v,off,0)[:2]
    frame=Wall(at(start),at(end))
    _pitched_roof(frame,depth-off,H,'oldRoof',True,True)
    mid=(start+end)/2
    side.block(mid,.075,H+.063,end-start+.864,.146,.054,'rainPipe')
    side.block(mid,.014,H+.162,end-start+.864,.024,.216,'rainPipe')
    side.block(mid,.068,H+.247,end-start+.864,.108,.026,'rainPipe')


def roof(record):
    from buildings import Wall,_pitched_roof
    H=record['height'];points=record['points']
    B.props.update({'影像':'全景 1_f 与 2024 年校方考场示意图','楼层依据':'旧照南立面可见三排窗，按三层估计',
                    '不确定性':'天际线受旧全景畸变和年代影响，后部、屋顶高差与连廊北端尺寸待核'})
    # The western end cap in 1_f reflects the sky. The remainder has a warm
    # red pitched roof and a shorter intersecting gable at its west return.
    origin=Wall((-241.39,152.889),(-184.18,152.657))
    _pitched_roof(origin,14.31,H,'oldRoof',True)
    # A local axis facing north has positive depth toward the east.
    _pitched_roof(Wall((-197.761,133.371),(-197.726,145.24)),13.55,H,'oldRoof',True)
    # Small triangular bay above the westernmost classroom window bank.
    f=Wall(points[2],points[3])
    c=4.191
    v=[f.pos(c+u,d,H+z) for u,d,z in ((-4.19,.437,.098),(4.19,.437,.098),(0,-4.22,2.513),(0,-.153,1.823))]
    # Close the sloping triangular return into the main hipped roof. Its
    # valley used to be open where the higher cap meets the lower tile run.
    geo(v,[(0,1,3),(1,2,3),(2,0,3),(0,2,1)],'oldRoof')
    base=[(x,y,H+.047)for x,y,z in v[:3]]
    geo(base+v[:3],[(0,2,1),(0,1,4,3),(1,2,5,4),(2,0,3,5)],RED)
    for i in (0,1):
        bar(v[i],v[2],.114,.094,'#984232')
    bar(v[0],v[1],.179,.141,EDGE)
    for j in range(1,11):
        a=j/11
        e=Vector(v[0]).lerp(Vector(v[3]),a)
        d=Vector(v[1]).lerp(Vector(v[3]),a)
        bar(e,d,.021,.018,'#8B3927')
    for j in range(3):bar(v[3],v[j],.151,.124,'#AD4835')
    f=Wall(points[0],points[1])
    b=f.block
    b(f.L*.5,-8.624,H+.194,f.L+.54,17.843,.194,'#A8ACA9')
    for i in range(27):
        b(i*.482+.153,-8.624,H+.324,.048,17.837,.067,'#C9D1CF')
    for i in (-1,0,1):
        b(f.L*.5,-8.624+i*4.477,H+.363,f.L+.536,.075,.054,'#ADB9BB')
    b(6.84,-8.027,H+1.486,3.453,1.645,2.447,'#945846')
    b(6.84,-8.027,H+2.742,3.72,1.83,.111,'#CEC3AC')
    for i in (-1,0,1):
        b(6.84+i*.936,-7.178,H+2.1,.613,.092,.642,'inset')
        for j in range(6):
            b(6.84+i*.936,-7.106,H+1.85+.099*j,.672,.082,.047,'brushed')

def court():
    from trees import tree,bush
    rng=Random(1703)
    group('实验楼｜南门通道与连廊下口','老教学区',
           {'依据':'1_f 门前可见草地及树冠。廊下通道、收边和绿化局部按入口位置补绘。'})
    floor=.033
    # The entrance pavement starts at the east-west footway. It slips
    # between the four footings and broadens outside the pier pair.
    for side in (LAB_ACCESS[:4],LAB_ACCESS[4:]):
        for a,b in zip(side,side[1:]):
            bar((*a,floor),(*b,floor),.054,.011,'stoneCourse')
    for j in range(13):
        y=127.238+j*.756
        w=.551+.458*min(1,max(0,(y-129.89)/1.226))
        box(AXIS,y,.031,2*w,.012,.003,'#7D7569')
    box(AXIS,137.397,.051,2.371,1.113,.071,'granite')
    box(AXIS,137.811,.097,2.469,.426,.044,'stone')
    for s in (-1,1):
        x=AXIS+s*1.428
        cyl(x,137.457,.07,.113,.081,'stoneCourse',12)
        cyl(x,137.457,.331,.054,.504,'steel',12)
        cyl(x,137.457,.586,.067,.169,'frost',12)
        cyl(x,137.457,.682,.076,.041,'metal',12)
        # Downpipe on the inside of the north support. Keep the
        # discharge on the lawn, outside the access strip.
        x=AXIS+s*1.237
        cyl(x,129.294,1.889,.043,3.41,'rainPipe',12)
        for z in (.507,1.812,3.237):
            cyl(x,129.294,z,.059,.055,'brushed',12)
            box(x-s*.051,129.294,z,.103,.068,.037,'brushed')
        beam((x,129.294,.198),(x+s*.241,129.294,.117),.043,'rainPipe',12)
    # Sparse shrub masses immediately in front of the classroom wing, with
    # the red and ochre crowns in the west part of the courtyard in 1_f.
    for x,y,h,kind in [(-238.966,133.319,8.04,'green'),(-235.74,131.93,5.626,'round'),
        (-231.059,132.18,9.227,'palm'),(-227.93,133.383,6.557,'autumn'),
        (-215.933,132.231,7.81,'green'),(-209.883,132.475,8.095,'round'),
        (-201.794,132.692,7.096,'green'),(-236.437,115.201,6.01,'round'),
        (-212.774,115.83,7.84,'round'),(-203.14,114.679,8.241,'green')]:
        t=tree(x,y,h,kind)
        if kind!='palm':t.scale.x*=1.081
    for x,y,n in [(-238,134.93,5),(-226.32,135.11,8),(-215.14,134.712,5),(-207.352,134.068,5),
                 (-204.81,128.713,6),(-229.65,115.31,6),(-215.696,115.774,4)]:
        for i in range(n):
            a=tau*i/n
            bush(x+cos(a)*1.03,y+sin(a)*.551,rng.uniform(.514,.946),rng.uniform(.68,1.474),0.,
                 'red' if (n==8 or i==1) else 'green')
    flush()

def gallery():
    # One short section is legible between the roofs. The hidden end, support
    # locations and bearings are estimates, kept as a separate editable object.
    group('实验楼｜一教北侧架空连廊（推估）','老教学区',
          {'照片':'references/panoramas/1_f.jpg','依据':'实验楼南面上层门洞旁可见红色栏墙和部分走道',
           '推估范围':'南侧接点、桥长、净空及支撑构造。当前状态待核，不作通行依据。'})
    def p(x,t,z):
        return AXIS+x,SOUTH+(NORTH-SOUTH)*t,LOW+t*(HIGH-LOW)+z
    bar(p(0,0,-.119),p(0,1,-.119),W,.245,'stoneCourse')
    bar(p(0,0,.015),p(0,1,.015),W-.167,.035,'granite')
    for s in (-1,1):
        x=s*(W*.5-.118)
        bar(p(x,0,-.286),p(x,1,-.286),.268,.432,RED)
        bar(p(x,0,.224),p(x,1,.224),.184,.468,RED)
        bar(p(x,0,.458),p(x,1,.458),.207,.049,'#CA6552')
        for j in range(13):
            t=j/12
            z=.646
            box(*p(x,t,z),.219,.226,1.103,RED)
            box(*p(x,t,1.223),.255,.243,.074,'#E8C289')
        for z in (.543,1.122):
            beam(p(x,0,z),p(x,1,z),.043,'#8E342A',10)
        for j in range(12):
            for k in range(1,13):
                t=(j+k/13)/12
                beam(p(x,t,.552),p(x,t,1.146),.018,'#9B3A29',6)
    for j in range(1,26):
        bar(p(-1.05,j/26,.035),p(1.05,j/26,.035),.014,.005,'#615B56')
    for y in PIERS_Y:
        t=(y-SOUTH)/(NORTH-SOUTH)
        h=p(0,t,-.498)[2]
        box(AXIS,y,h-.145,W+.08,.569,.318,RED)
        for s in (-1,1):
            x=AXIS+s*.918
            box(x,y,(h-.258)*.5,.348,.434,h-.258,'stoneCourse')
            box(x,y,.254,.502,.621,.554,RED)
            box(x,y,.544,.53,.672,.057,EDGE)
    flush()
