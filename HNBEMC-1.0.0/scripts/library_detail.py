"""Exterior joinery of the library and pool. Fixed to the façade grid."""
from kit import *
from forecourt import trim
from site_sections import (LIB_AXIS as C,WEST_RISE as H,WEST_LANDING as B,
        WEST_TREAD as A,WEST_HALF as R,WEST_CANOPY as T,WEST_GLASS as G,
        POOL_COLUMNS,POOL_STONES,POOL_TOP,POOL_TIP,POOL_RADIUS,POOL_COLUMN_X,
        POOL_CHORD,POOL_WATER)
from random import Random

def west():
    col='图书馆｜西门细部'
    group('西门幕墙｜分层挂件、下悬窗与边框',col,
          {'依据':'图集西立面及 2026 年 9 月校方门厅近照。亮窗按玻璃及窗框示意。'})
    from finishes import glazing,plain
    glazing('readingRoom','#415963','#A0B2B7')
    plain('westBronze','#887559','#D1BFA3',1.09,127,.002,.249)
    for s in (-1,1):
        y=C+s*7.409
        for z in range(5,22,2):
            box(75.597,y,z,.311,.334,.092,'trussSteel')
            for k in (-1,1):
                beam((75.397,y+k*.116,z),(75.429,y+k*.116,z),.017,'brushed',8)
        box(75.697,C+s*8.124,G+.006,.21,1.241,.119,'libJoint')
        box(75.69,C+s*8.775,(G+H)/2,.193,.088,G-H,'libJoint')
        box(75.351,C+s*4.376,G+.007,.31,.527,.191,'coolStone')
        box(75.295,C+s*3.163,H+1.348,.061,.061,2.694,'westBronze')
        box(75.178,C+s*3.236,H+.091,.414,.181,.179,'coolStone')
        # Flush downlighting under the gallery and a rain outlet to each return.
        for j in range(3):
            x=67.78+3.01*j
            y=C+11.734*s
            box(x,y,T-.712,.18,.126,.314,'trussSteel')
            beam((x-.067,y-.158*s,T-.6),(x-.067,y-.224*s,T-.6),.054,'metal',12)
        u=C+11.494*s
        cyl(74.946,u,H+4.256,.053,8.452,'rainPipe',12)
        for z in (H+.422,H+2.395,H+5.134,H+7.375):
            cyl(74.946,u,z,.069,.052,'brushed',12)
            box(74.946,u+.136*s,z,.036,.252,.036,'steel')
        beam((74.946,u,H+.039),(75.252,u,H+.039),.051,'rainPipe')
        box(75.055,u,H+.018,.429,.251,.034,'metal')
    # Centre hopper window on the upper tier. Recessed dark seal under the
    # opening and a shallow inclination about the top hinge.
    y=C-1.63875
    box(75.581,y,19.937,.067,.996,.697,'inset')
    a=19.642;b=20.302
    for s in (-1,1):
        bar((75.517,y+s*.484,b),(75.218,y+s*.484,a),.038,.043,'darkBronze')
        beam((75.562,y+s*.435,a+.053),(75.276,y+s*.435,a+.089),.011,'brushed',6)
    bar((75.517,y,b),(75.218,y,a),.929,.032,'readingRoom')
    box(75.218,y,a,.071,1.014,.049,'darkBronze')
    box(75.518,y,b,.07,1.012,.053,'darkBronze')
    for j in (-1,1):
        box(75.478,y+j*.303,b,.062,.122,.062,'brushed')
    for j in range(4):
        u=C+(j-1.5)*1.0925-1.597
        box(75.599,u,19.107,.033,.965,.272,'#92A8AD')
        box(75.567,u,19.146,.016,.913,.032,'glassSilver')
    trim('幕墙框边细倒角',.003)
    group('西门｜门楣内衬、深色地垫及踏步止滑边',col)
    box(75.134,C,H+2.821,.782,6.527,.083,'westBronze')
    box(75.012,C,H+2.767,.527,6.142,.045,'darkBronze')
    for i in range(3):
        box(75.024,C+(i-1)*2.002,H+2.722,.064,1.022,.03,'frost')
    for i in range(6):
        y=C+(i-2.5)*1.035
        if i in (0,5):box(75.238,y,H+1.218,.041,.066,2.508,'westBronze')
        for s in (-1,1):
            box(75.249,y+s*.453,H+2.431,.07,.049,.189,'metal')
        box(75.205,y,H+2.585,.061,.792,.084,'westBronze')
    for i in range(3):
        y=C+(i-1)*2.056
        box(74.563,y,H+.01,1.327,2.033,.02,'#383839')
        for k in range(17):
            box(73.971+k*.073,y,H+.023,.017,1.999,.007,'#585858')
    for side in (-1,1):
        x=B+.28
        for j in range(4):
            yy=C+side*(R+.38+j*1.816)
            box(x,yy,H+.089,.157,.157,.162,'trussSteel')
            for a in (-1,1):cyl(x-.058,yy+a*.05,H+.182,.013,.036,'brushed',6)
        bar((B+.138,C+side*(R+.21),H+1.128),(B+.138,C+side*11.768,H+1.128),.101,.079,'metal')
        # Rain channels cut the side lands, clear of the walking route.
        for j in range(3):
            x=A-.235
            y=C+side*(R+.339+.462*j)
            box(x,y,.133,.289,.451,.037,'metal')
            for p in range(7):
                box(x,y+(p-3)*.055,.155,.205,.023,.013,'inset')
    trim('门窗收口',.004)
    group('西雨棚｜压盖、幕墙横档与桁架节点',col)
    for j in range(11):
        y=C+(j-5)*2.231
        box(70.445,y,T+.019,10.391,.065,.052,'silver')
        for x in [65.305,67.881,70.451,73.027,75.591]:
            cyl(x,y,T+.064,.059,.048,'brushed',10)
            cyl(x,y,T+.094,.026,.019,'steel',6)
            if j%2==1:
                for s in (-1,1):
                    beam((x,y+.187*s,T-.109),(x,y+.102*s,T-.239),.021,'steel',6)
    # Drain trough with open top, brackets above a fine stainless drip.
    box(65.225,C,T+.084,.18,22.627,.092,'silver')
    for x in (65.166,65.291):box(x,C,T+.126,.031,22.628,.097,'brushed')
    for j in range(21):
        y=C+(j-10)*1.111
        box(65.165,y,T-.073,.049,.038,.286,'steel')
        box(65.183,y,T-.127,.267,.057,.046,'steel')
    for j in range(6):
        x=65.122;y=C+(j-2.5)*4.227
        box(x,y,T-.067,.045,.112,.106,'brushed')
        beam((x-.042,y,T-.074),(x-.016,y,T-.074),.024,'metal',6)
    flush()

def pool_edges():
    from finishes import plain
    plain('poolTide','#495348','#637565',1.241,96,.006,.539)
    plain('wetStone','#555855','#928C82',2.032,92,.006,.397)
    group('图书馆西池｜水线、检修阀和汀步倒角','景观')
    for s in (-1,1):
        for d,top in POOL_COLUMNS:
            x=POOL_COLUMN_X;y=C+s*d
            cyl(x,y,POOL_WATER+.021,.276,.099,'wetStone',36)
            cyl(x,y,POOL_WATER-.01,.277,.025,'poolTide',36)
            for j in range(3 if d<9 else 2):
                h=POOL_WATER+(top-POOL_WATER)*j/(3 if d<9 else 2)
                cyl(x,y,h,.274,.023,'wetStone',36,.262)
        for x in (POOL_CHORD+1.113,POOL_TIP-2.745):
            y=C+s*1.124;z=POOL_WATER+.086
            cyl(x,y,z+.046,.047,.099,'copper',12)
            cyl(x,y,z+.132,.014,.104,'steel',12)
            for j in range(12):
                def p(t):return (x+.084*cos(t*tau/12),y+.084*sin(t*tau/12),z+.193)
                beam(p(j),p(j+1),.009,'lacquer',6)
                if not j%4:beam((x,y,z+.182),p(j),.008,'metal',6)
    for x,y in POOL_STONES:
        cyl(x,y,POOL_WATER+.009,.213,.095,'poolTide',30)
        cyl(x,y,.147+.009*sin(x*2.28)-.082,.242,.038,'wetStone',32,.292)
    rng=Random(1246)
    r=POOL_RADIUS-.156
    maxa=acos((POOL_CHORD+.16-(POOL_TIP-POOL_RADIUS))/r)
    for j in range(192):
        def pt(k,h):
            a=(2*k/192-1)*maxa
            return (POOL_TIP-POOL_RADIUS+r*cos(a),C+r*sin(a),POOL_WATER+h)
        bar(pt(j,.019),pt(j+1,.019),.025,rng.uniform(.041,.096),'poolTide')
    bar((POOL_CHORD+.151,C-12.779,POOL_WATER+.019),(POOL_CHORD+.151,C+12.779,POOL_WATER+.019),.023,.085,'poolTide')
    # A few fallen leaves gather against the windward side of the basin.
    from streetscape import leaf
    for i in range(285):
        a=rng.uniform(-.92,1.06)
        d=r-rng.uniform(.046,.879)
        x=POOL_TIP-POOL_RADIUS+d*cos(a);y=C+d*sin(a)
        if abs(y-C)<1.11:continue
        leaf(x,y,POOL_WATER+.014,rng.uniform(0,tau),rng.uniform(.036,.098),
             rng.choice(['#9A7036','#655732','#B09357','#717036']))
    flush()

def east():
    from site_sections import LIB_AXIS
    group('图书馆东门｜格栅吊顶、壁灯和石材分缝','重点建筑')
    for j in range(11):
        y=LIB_AXIS+(j-5)*1.305
        box(117.391,y,5.91,7.94,.028,.057,'libJoint')
    for i in range(8):
        box(113.49+i*1.091,C,5.904,.037,13.365,.049,'libJoint')
    for s in (-1,1):
        y=C+s*7.36
        box(120.08,y,.363,3.272,1.612,.59,'stoneCourse')
        box(120.08,y,.676,3.328,1.64,.079,'coolStone')
        for j in range(7):
            z=.829+.732*j
            box(121.688,y,z,.023,1.529,.013,'libJoint')
            box(120.08,y-s*.766,z,3.21,.014,.013,'libJoint')
        box(121.727,y,2.899,.131,.273,.762,'darkBronze')
        box(121.816,y,2.893,.084,.182,.635,'frost')
        for j in (-1,1):box(121.837,y,2.895+.317*j,.156,.236,.053,'brushed')
        for i in range(6):
            z=2.17+i*3.849
            box(119.859,C+s*13.22,z+1.112,.224,1.892,.102,'sillSand')
            for j in (-1,1):
                box(119.811,C+s*13.22+j*.899,z,.148,.111,2.243,'eastPink')
        y=C+s*8.004
        cyl(114.238,y,3.028,.063,5.698,'rainPipe',12)
        for i in range(4):
            cyl(114.238,y,.663+1.517*i,.081,.052,'metal',10)
    for j in range(12):
        y=C+(j-5.5)*1.267
        box(121.708,y,6.44,.028,.018,.997,'libJoint')
    for j in range(5):
        x=123.655-.42*j;z=.1945+.085*j
        box(x-.05,C,z+.001,.027,16.049,.005,'#7C766C')
        for i in range(-5,6):box(x-.208,C+i*1.389+(j%2)*.409,z+.002,.391,.008,.004,'joint')
    for y in (58.01,60.003,62.,63.998,65.988):
        box(113.228,y,2.184,.115,.079,3.208,'brushed')
        box(113.291,y,3.81,.122,.143,.209,'metal')
    trim('压盖倒角',.004)
