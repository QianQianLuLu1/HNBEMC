"""博达楼。全景 1_f 中可见平屋顶、相连的东翼、服务大厅外廊与门前草地。"""
from kit import *
from forecourt import brush
from finishes import course
from random import Random
RED='oldVermilion'
WHITE='#F2EFDD'

def parapet(f,H):
    # The red edge in the new photographs belongs to a flat parapet.
    # Scene 54 shows the middle characters 实、修、德 on separate metal frames.
    b,L=f.block,f.L
    b(L/2,.293,H-.023,L+.987,1.572,.174,'sillSand')
    b(L/2,.739,H+.298,L+.926,.175,.546,'#B44233')
    b(L/2,.677,H+.611,L+1.03,.272,.104,'#824036')
    H+=.354
    b(L/2,-12.972,H-.04,L+.46,.378,.801,RED)
    b(L/2,-12.976,H+.385,L+.57,.417,.086,'stone')
    for side in (-1,1):
        x=L/2+side*(L/2-.061)
        b(x,-6.127,H-.023,.275,13.67,.761,RED)
        b(x,-6.131,H+.385,.359,13.798,.098,'stone')
    H-=.354
    # Roof membrane patches in the old panorama.
    for j in range(29):
        x=1.214+j*(L-2.381)/28
        b(x,-6.386,H+.061,.024,12.21,.018,'#706C68')
    for t in (2.934,6.13,10.06):
        b(L/2,-t,H+.067,L-1.082,.027,.017,'#756E69')
    H+=.354
    for j,c in enumerate('务本崇实修德精业'):
        x=L*.5+(j-3.5)*5.822
        for side in (-1,1):
            xu=x+.663*side
            b(xu,.217,H+1.01,.052,.058,2.18,'metal')
            b(x,.22,H+1.206+.865*side,1.388,.058,.045,'metal')
            bar(f.pos(xu,.178,H+1.969),f.pos(xu,-1.16,H+.117),.041,.046,'metal')
        b(x,.236,H+1.189,1.399,.036,.035,'steel')
        brush(c,*f.pos(x,.321,H+1.212),1.907,'gold',f.rot,.045)
        b(x+.985,.44,H+.399,.033,.043,.412,'steel')
        b(x+.985,.471,H+.61,.227,.094,.174,'frost')

def office_windows(f,u):
    b=f.block
    for j,z in enumerate((6.042,9.311)):
        for shift,width in [(-3.809,1.407),(0,3.239),(3.809,1.429)]:
            x=u+shift
            f.pane(x,.022,z,width,2.06,2 if shift else 4,WHITE,'glass2',.766)
            if j==0:
                for i in range(round(width/.174)):
                    b(x-width/2+.107+i*.174,.327,z,.024,.041,2.083,'silver')
                for i in (-.68,0,.68):
                    b(x,.329,z+i,width,.035,.026,'silver')
            else:
                for i in range(19):
                    if i in (7,11,12):continue
                    b(x+(i-9)*width/19.27,.127,z-.238,width/19.79,.007,1.476,
                      ['#D3CBC1','#CDC6B9','#C2B9A7','#B7AA94'][i%4])
            b(x,.166,z-1.104,width+.267,.311,.109,'stone')
            if j==0 and shift:
                for n in range(16):
                    a=n*pi/16
                    bar(f.pos(x+.48*cos(a),.354,z+.433+.48*sin(a)),
                        f.pos(x+.48*cos(a+pi/16),.354,z+.433+.48*sin(a+pi/16)),.019,.021,'silver')
                for k in range(-2,3):
                    bar(f.pos(x,.35,z+.446),f.pos(x+.462*sin(.48*k),.35,z+.438+.462*cos(.48*k)),.021,.023,'silver')
    for s in (-1,1):
        for z in (2.113,8.013):
            f.condenser(u+s*5.08,z-.421)
        if s<0:
            for z in (8.551,9.371):f.condenser(u+s*2.291,z)
        elif s>0:f.condenser(u+s*2.291,8.94)
        cyl(*f.pos(u+s*5.624,.146,5.431),.061,10.862,'rainPipe',9)
        b(u+s*4.457,.191,4.078,2.367,.08,.085,'rainPipe')

def rail(f,x1,x2,z1,z2,d):
    # Vertical balusters trace the short stair flights between landings.
    for y in (.084,.571,.683):
        bar(f.pos(x1,d,z1+y),f.pos(x2,d,z2+y),.051,.049,'brushed')
    count=max(1,round(abs(x2-x1)/.147))
    for k in range(count+1):
        a=k/count
        f.block(x1+(x2-x1)*a,d,z1+(z2-z1)*a+.339,.025,.032,.689,'silver')

def hall(pts,H):
    from buildings import Wall
    course('officeApron','#B57260','#C8816E','#9E5A49',.421,.249,.005,True,.5)
    course('officeBand','#8A0B15','#A4151A','#621720',1.483,.066,.004,True,0)
    f=Wall(pts[1],pts[2])
    b,L=f.block,f.L
    p=lambda u,d:f.pos(u,d,0)[:2]
    slab(pts,-.154,.212,'granite')
    # Ground-level opening where the stepping path meets the building.
    for a,c in [(0,.217),(1.693,2.213)]:
        b((a+c)/2,.122,1.978,c-a,.521,3.615,RED)
    b(1.108,.135,3.586,2.206,.511,1.072,RED)
    b(1.103,-.941,7.939,2.201,2.581,7.805,RED)
    for a in (.125,1.865):
        b(a,-1.433,1.82,.201,2.844,3.224,'sillSand')
    b(1.052,-1.413,.196,1.743,3.247,.13,'stone')
    for k in range(2):
        b(.953,.467+k*.298,.159-.069*k,1.624,.329,.141,'stone')
    b(1.054,-1.969,1.566,1.852,.138,2.646,'inset')
    b(1.035,-1.846,1.482,1.255,.124,2.467,'darkBronze')
    for side in (-1,1):
        b(.987+side*.329,-1.761,1.642,.608,.059,1.64,'glass3')
        b(.987+side*.084,-1.691,1.406,.038,.101,.531,'silver')
    # White rear wall recesses into the original footprint.
    slab([p(0,-2.073),p(L-.452,-2.073),p(L-.452,.006),pts[2],pts[3],pts[0]],.21,H-.13,WHITE)
    slab(pts,H-.128,H+.067,'terrace')
    b(L*.5,.152,H-.113,L+.669,1.247,.271,WHITE)
    b(L*.5,.672,H+.228,L+.765,.212,.508,RED)
    for side in (-1,1):
        b(L/2+side*(L/2-.096),-5.546,H+.236,.256,12.438,.491,RED)
        b(L/2+side*(L/2-.101),-5.538,H+.511,.315,12.463,.081,'stone')
    b(L*.5,-11.403,H+.21,L,.296,.414,RED)
    for i in range(16):b(.741+i*1.07,-5.646,H+.079,.024,10.754,.014,'#847C76')
    for j in range(3):
        z=.212+j*4.003
        if j:
            f.pane(1.067,.389,z+1.681,1.786,2.846,2,'#483631','glass3',.78)
            if j==2:rail(f,.147,2.074,z+.036,z+.036,.601)
        # Slab and piers of the recessed gallery.
        for x in (2.417,5.572,9.218,12.284,15.769):
            b(x,-1.91,z+1.953,.321,.44,3.984,'cream')
        b(6.532,-.825,z-.111,8.679,2.497,.243,'sillSand')
        for x,w in [(4.272,1.653),(7.412,2.991),(11.331,1.519)]:
            f.pane(x,-2.045,z+1.66,w,2.357,2 if w<2 else 4,'#51473D','glass3',.714)
            for i in range(int(w/.135)):
                b(x+.089+i*.135-w/2,-1.827,z+1.673,.024,.024,2.472,'steel')
            for s in (-1,1):b(x,-1.811,z+1.676+.676*s,w,.029,.029,'steel')
        for x in (2.894,10.017,14.952):
            b(x,-1.966,z+1.22,.891,.216,2.43,'darkBronze')
            b(x,-1.849,z+2.009,.52,.031,.163,'#533D37')
            b(x+.302,-1.846,z+1.1,.095,.062,.038,'silver')
        tone='officeApron' if j==0 else 'officeBand'
        b(6.49,.283,z+.215,8.564,.256,1.006,tone)
        rail(f,2.208,10.769,z+.714,z+.714,.316)
        for t in range(7):
            x=10.768+t*.306
            b(x+.151,-.871,z-.111+t*.172,.321,2.462,.252,'stone')
        # A short staircase to a covered end landing. Upper floors follow
        # the same line in the old panorama.
        x0,x1=10.762,12.882
        bar(f.pos(x0,.273,z+.278),f.pos(x1,.273,z+1.462),.244,.819,tone)
        rail(f,x0,x1,z+.708,z+1.91,.316)
        b((x1+L)*.5,-.878,z+1.075,L-x1,2.442,.294,'stone')
        b((x1+L)*.5,.28,z+1.463,L-x1,.238,.872,tone)
        rail(f,x1,L,z+1.897,z+1.897,.311)
        for x in (4.28,8.922,13.008):
            cyl(*f.pos(x,-.783,z+3.755),.099,.084,'frost',12)
    from site_sections import HALL_LETTERS
    middle,pitch,h=HALL_LETTERS
    for j,c in enumerate('阳光服务大厅'):
        f.text(c,middle+(j-2.5)*pitch,.462,h,.807,'white',.019)
    from campus_arch import wire_bundle
    wire_bundle(f,6.946,.727,6,5.791)
    for x in (2.179,5.64,9.582,13.057,L-.36):
        b(x,-.803,H-.331,.234,2.462,.636,'cream')
    b(L-.233,-.246,H*.5,.448,.54,H,'#B65142')


def garden():
    """The service entrance, lawn stepping path and roofed display boards."""
    from trees import tree,bush
    from ornamental import hedge
    rng=Random(581)
    group('博达楼｜东翼草坪与服务大厅汀步','景观',
          {'参照':'1_f、51_r、51_f。博达楼东翼为推估位置，院内装置按旧全景推定。'})
    from site_sections import SERVICE_LAWN,SERVICE_SLAB,SERVICE_ANGLE,SERVICE_STEPS
    from finishes import plain
    plain('dryLawn','#3E6221','#B3A674',1.31,96,.031,.85)
    plain('lobbyGrass','#41601C','#C1B363',1.99,54,.009,.91)
    x1,y1,x2,y2=SERVICE_LAWN
    box((x1+x2)/2,(y1+y2)/2,.007,x2-x1,y2-y1,.023,'dryLawn')
    w,d,h=SERVICE_SLAB
    a=SERVICE_ANGLE
    for x,y in SERVICE_STEPS:
        box(x,y,h/2,w,d,h,'stepTops',a)
        for side in (-1,1):
            off=side*(d/2-.017)
            box(x-sin(a)*off,y+cos(a)*off,h+.0005,w-.03,.007,.0016,'stone',a)
    box(-296.609,93.011,.031,1.279,1.238,.062,'stepTops',a)
    box(-288.437,94.126,.037,17.762,1.362,.067,'stone')
    for x,y,h,k in [(-299.274,92.187,5.622,'green'),(-303.663,87.497,6.206,'round'),
        (-285.31,80.433,6.412,'round'),(-291.18,74.13,5.81,'round')]:
        obj=tree(x,y,h,k,.031)
        obj.scale.x*=1.21;obj.scale.y*=1.234
        if x==-299.274:
            for side in (-1,1):
                bar((x,y,.023),(x+side*.205,y+.05,1.232),.143,.142,'oak')
                beam((x+side*.205,y+.05,1.232),(x+side*.772,y+.411,2.845),.053,'oak')
    for x,y in ((-301.94,90.46),(-302.822,89.212)):
        for j in range(5):
            a=tau*j/5
            bush(x+cos(a)*.801,y+sin(a)*.703,.653,rng.uniform(.493,.83),.035,'green')
    # Ground tufts with blades either side of the slabs.
    v=[];faces=[]
    cs,sn=cos(SERVICE_ANGLE),sin(SERVICE_ANGLE)
    pitch=SERVICE_STEPS[0][1]-SERVICE_STEPS[1][1]
    # Short, narrow blades in irregular tufts. Preserve the edges of the
    # slabs and the worn path crossing the lawn just behind them.
    grass=Random(21051)
    for j in range(82000):
        if j<7360:
            x=grass.uniform(-301.22,-285.27);y=grass.uniform(76.387,93.253)
        elif j<37800:
            x=grass.uniform(-300.442,-289.906);y=grass.uniform(86.085,93.386)
        else:
            x=grass.uniform(-299.663,-293.268);y=grass.uniform(86.99,90.734)
        i=max(0,min(len(SERVICE_STEPS)-1,round((SERVICE_STEPS[0][1]-y)/pitch)))
        dx=x-SERVICE_STEPS[i][0];dy=y-SERVICE_STEPS[i][1]
        gap=max(abs(cs*dx+sn*dy)-w/2,abs(-sn*dx+cs*dy)-d/2)
        if gap<.014 or (y>92.18 and abs(x+296.615)<.733):continue
        patch=.74+.17*sin(x*4.1+sin(3*y))+.16*cos(5*y-.92*x)+.12*sin(12*x-8*y)
        wear=abs(y-91.02-.072*(x+296.77)-.055*sin(1.4*x))
        if wear<.224:patch*=.24+2.3*wear
        if grass.random()>patch+.145:continue
        base=grass.uniform(0,tau)
        for k in range(grass.choice((2,3,3,4))):
            a=base+2.4*k+grass.uniform(-.51,.51);p=len(v)
            lean=min(gap-.003,grass.uniform(.011,.052))
            z=grass.uniform(.032,.091)*min(1.08,patch)
            r=grass.uniform(.0019,.0046);u=r*sin(a);q=r*cos(a)
            v.extend([(x-u,y+q,.017),(x+u,y-q,.017),(x+lean*cos(a),y+lean*sin(a),.021+z)])
            faces.append((p,p+1,p+2))
    geo(v,faces,'lobbyGrass')
    for n in range(3):
        a=-284.598+1.25*n
        box(a,91.487,.886,1.19,.754,1.655,'#9BA499')
        box(a,91.487,1.741,1.227,.802,.099,'silver')
        for k in (-1,1):
            box(a+.278*k,91.102,.915,.516,.017,1.448,'#A9B1A6')
            box(a+.113*k,91.09,.883,.034,.051,.188,'steel')
        for j in range(5):box(a,91.077,.349+.066*j,.883,.017,.022,'#5B655B')
    group('老教学区｜拱棚橱窗与树池','校园设施',{'参照':'54_r、49_l 与 51_f 的立柱、台阶与橱窗，展示内容简化'})
    for cx,cy,angle in [(-330.764,82.282,.099),(-316.725,82.29,-.076),(-309.877,85.672,pi/2),
                        (-309.91,91.512,pi/2),(-230.785,74.683,0),(-209.653,74.23,0)]:
        def pt(u,d,z):return (cx+u*cos(angle)+d*sin(angle),cy+u*sin(angle)-d*cos(angle),z)
        for q in (-1,1):
            cyl(*pt(1.796*q,0,1.113),.064,2.18,'brushed',10)
            cyl(*pt(1.796*q,0,.36),.121,.613,'steel')
        box(cx,cy,1.451,3.669,.114,1.494,'brushed',angle)
        box(*pt(0,.073,1.451),3.492,.031,1.32,'lacquer',angle)
        box(*pt(0,.096,1.769),1.317,.019,.059,'gold',angle)
        for i in range(4):
            for side in (-1,1):
                box(*pt(side*.809,.096,1.541-.102*i),1.394 if i!=3 else .997,.016,.031,'#DDA481',angle)
        # The shallow barrel-shaped canopy protects each display case.
        for i in range(12):
            a,b=(i-6)*.126,(i-5)*.126
            def edge(t):return (.878*sin(t),1.529+.877*cos(t))
            face([pt(u,*edge(t))for u,t in [(-2.,a),(-2.,b),(2.,b),(2.,a)]],'#CBBC8C')
            for t in (-1.991,0,1.991):
                bar(pt(t,*edge(a)),pt(t,*edge(b)),.043,.052,'brushed')
    for x,y in [(-329.574,85.16),(-317.984,85.232),(-333.071,79.347),(-313.449,79.462)]:
        box(x,y,.126,3.689,3.685,.191,'curb')
        box(x,y,.243,3.47,3.493,.066,'soil')
        pts=[(x-1.427,y-1.421),(x+1.427,y-1.421),(x+1.433,y+1.418),(x-1.436,y+1.418)]
        for j in range(4):hedge([pts[j],pts[(j+1)%4]],.657,.202,.561,rng,False)
    for xx,yy,h in ((-333.071,79.347,8.864),(-313.449,79.462,9.131),(-228.296,81.84,13.131),(-211.552,81.62,12.864)):
        t=tree(xx,yy,h,'avenue' if xx>-245 else 'round',.264 if xx<-245 else .038)
        if xx>-245:
            t.scale.x*=1.06;t.scale.y*=1.209
            for d in (-.82,.82):
                box(xx+d,yy,.112,.134,1.706,.143,'stone')
                box(xx,yy+d,.112,1.542,.134,.143,'stone')
            box(xx,yy,.076,1.54,1.54,.069,'soil')
    for side in (-1,1):
        for x,y,span in [(-219.773,85.284,6.281),(-323.768,90.213,4.303)]:
            near=x+side*4.594
            outer=near+side*span
            box((near+outer)/2,y,.118,span+.52,1.146,.151,'stoneCourse')
            box((near+outer)/2,y,.201,span+.352,.948,.038,'soil')
            hedge([(near,y),(outer,y)],.841,.201,.678 if x<-300 else .507,rng,x>-300)
    flush()

