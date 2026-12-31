"""West façade, stair and basin. XYZ in the same frame as the GIS outline."""
from kit import *
from east import between,pane,block
from finishes import course,plain,water,glazing
from site_sections import (LIB_AXIS as C,POOL_TOP,POOL_WATER,POOL_CHORD,
    POOL_TIP,POOL_RADIUS,POOL_COLUMNS,POOL_COLUMN_X,POOL_STONES,
    WEST_TREAD as A,WEST_LANDING as B,WEST_HALF as R,WEST_RISE as H,
    WEST_CANOPY as T,WEST_GLASS as G,WEST_POTS,WEST_FLIGHTS)
from random import Random

def finishes():
    course('libraryMosaic','#985E5A','#BA7971','#7C504B',.096,.096,.0062,True,.0)
    course('libraryCream','#D2C6B0','#E4DAC4','#AD9D8E',.11,.11,.0046,True,.0)
    course('westSteps','#928B7D','#C4BDAF','#7D766D',1.38,.6,.006,False,.5)
    plain('stepEdge','#7A7368','#BBAA98',1.58,112,.004,.78)
    plain('stepFace','#71685E','#D1C6B6',1.21,63,.0075)
    # Two grades visible at the lower eight risers. Vary the actual cut pieces
    # within each course, with a recessed dark backing exposed at the joints.
    for i,(lo,hi) in enumerate((('#554F45','#B1A694'),('#706557','#C7BCAD'),
                                ('#655B51','#C4B9A3'),('#72675B','#D1C9BC'),
                                ('#897B69','#DAD0BE'),('#635C54','#C2C0B7'))):
        plain('westRiser'+str(i),lo,hi,1.24,85,.007,.762)
    plain('westGrout','#38332F','#70635B',2.14,81,.009)
    plain('westLip','#756F67','#C9BEAD',1.89,103,.0041,.661)
    plain('coolStone','#ADA8A1','#D2CDC5',1.1,98,.007,.561)
    addmat('gateBronze','#AE966B',.287,.583)
    addmat('trussSteel','#3A3C3E',.32,.59)
    addmat('signingGold','#FFDC91',.299,.316)
    glazing('westReflection','#404948','#979B94')
    sh=MAT['westReflection'].node_tree.nodes.get('Principled BSDF')
    sh.inputs['Coat IOR'].default_value=1.72
    sh.inputs['Metallic'].default_value=.395
    sh.inputs['Coat Weight'].default_value=.926
    glazing('westEntrance','#17191A','#4A4741')

def facade():
    group('图书馆｜西外墙、窗楣和两翼门洞','重点建筑',{'依据':'校方近照，现状浅红小面砖、浅色窗间墙和灰色首层勒脚。'})
    for k in (-1,1):
        def y(d):return C+k*d
        block(68.62,69.14,min(y(16.32),y(30.24)),max(y(16.32),y(30.24)),.038,23.98,'libraryMosaic')
        box(68.334,y(29.167),12.13,.458,2.34,24.26,'libraryMosaic')
        box(68.42,y(22.56),.644,.313,12.53,1.217,'stoneCourse')
        box(68.372,y(22.48),23.551,.531,12.30,.951,'libraryMosaic')
        box(68.302,y(14.174),11.976,.334,4.49,23.952,'libraryMosaic')
        box(68.656,y(14.174),11.976,.438,4.436,23.948,'libraryMosaic')
        box(68.242,y(20.395),11.81,.445,.547,23.46,'libraryMosaic')
        for j in range(6):
            z=2.136+j*3.842
            # Upper lights and slightly projecting sills. The thin shutters
            # and contrasting spandrel panels run only across the glazed bays.
            for off,n,w in ((18.234,3,2.39),(24.545,4,5.791)):
                u=y(off)
                pane(68.442,u,z,w,2.118,False,n,1,'westReflection','darkBronze',.061)
                box(68.321,u,z+.474,.083,w,.061,'darkBronze')
                if j>0:
                    box(68.48,u,z-1.901,.322,w+.054,1.686,'libraryCream')
                    box(68.281,u,z-1.486,.196,w+.114,.056,'sillSand')
                box(68.324,u,z-1.09,.327,w+.125,.068,'granite')
                box(68.172,u,z-1.121,.041,w+.125,.038,'libJoint')
                box(68.392,u,z+1.122,.226,w+.114,.069,'libJoint')
                for s in (-1,1):
                    box(68.412,u+s*(w*.5+.061),z,.389,.124,2.187,'libraryMosaic')
                for q in range(n):
                    yy=u-w/2+(q+.5)*w/n
                    if w>5 and q in (1,2):
                        box(68.357,yy,z-.284,.066,.041,1.534,'darkBronze')
                    if (q+j+k)%4==1:
                        box(68.375,yy,z-.278,.039,w/n-.089,1.398,'glassSilver')
                        box(68.339,yy,z+.437,.028,w/n-.09,.038,'darkBronze')
                    if (q+j+k)%5==2:
                        for i in range(5):
                            box(68.368,yy-.274+i*.089,z-.264,.049,.032,1.382,'#9A9C9D')
            if j<5:
                box(68.254,y(20.437),z+1.64,.237,2.041,.067,'libJoint')
        # Return walls inside the portal. The window and its sill face inward.
        box(72.199,y(12.017),13.896,7.546,.09,20.149,'libraryMosaic')
        for j in range(1,6):
            h=2.154+j*3.846
            pane(72.216,y(11.904),h,4.507,2.159,True,4,1,'glass','darkBronze')
            box(72.216,y(11.813),h+.56,4.527,.093,.047,'darkBronze')
            box(72.216,y(11.774),h-1.127,4.619,.326,.105,'cream')
        # The original ground-floor mass is retained behind the lower doors.
        yy=y(9.708)
        box(68.546,yy,1.89,.418,4.174,3.787,'inset')
        for s in (-1,1):
            pane(68.307,yy+1.338*s,1.83,1.109,3.274,False,1,1,'glass3','steel')
            box(68.34,yy+.599*s,1.699,.067,1.117,2.96,'lobby')
            box(68.289,yy+.601*s,1.479,.074,1.167,.077,'steel')
            cyl(68.234,yy+.135*s,1.709,.022,.793,'silver',10)
        for z in (.195,3.197):box(68.263,yy,z,.157,2.37,.089,'steel')
        for u in (-.17,1.67):
            box(68.234,yy+u,3.346,.043,.875,.206,'#51636B')
        pane(73.09,y(11.89),1.7,3.57,1.493,True,4,1,'glass3','darkBronze')
        for u in (11.784,):
            cyl(69.343,y(u),11.787,.069,22.912,'rainPipe',12)
            for h in range(2,24,3):cyl(69.343,y(u),h,.094,.066,'metal',12)

def header():
    group('图书馆｜西檐外框、透空格栅和内顶梁','重点建筑')
    box(68.64,C,28.49,1.07,60.678,1.82,'libraryMosaic')
    box(68.642,C,29.439,1.156,60.81,.078,'coolStone')
    for k in (-1,1):
        def y(d):return C+k*d
        for v,w in ((14.033,4.786),(28.94,2.798)):
            box(68.79,y(v),25.762,1.37,w,3.938,'libraryMosaic')
            box(72.567,y(v),25.746,6.281,w-.136,3.935,'libraryMosaic')
        # Recessed off-white posts behind the narrow vertical steel fins.
        for v in between(16.546,27.456,28):
            box(68.967,y(v),25.853,.25,.083,3.662,'trussSteel')
        for v in (18.619,21.643,24.657):
            box(68.841,y(v),25.861,.611,.592,3.853,'libraryCream')
            box(72.406,y(v),27.94,7.059,.29,.449,'cream')
        for x in (70.999,73.923):
            box(x,y(22.006),27.925,.228,12.784,.372,'cream')
        for z in (25.15,26.314):box(69.162,y(22.074),z,.073,11.691,.039,'steel')
    for y in between(C-11.48,C+11.48,64):
        if min(abs(y-u) for u in between(C-8.67,C+8.67,4))<.262:continue
        box(75.414,y,24.886,.199,.079,3.431,'trussSteel')
    for y in between(C-8.67,C+8.67,4):box(75.386,y,24.886,.424,.418,3.431,'libraryCream')
    for h in (23.231,24.127,26.521):box(75.585,C,h,.088,23.503,.043,'metal')
    box(75.674,C,27.073,1.306,23.808,1.101,'libraryCream')
    box(75.704,C,23.087,.511,23.808,.217,'libraryMosaic')
    box(75.855,C,27.661,1.668,24.006,.421,'cream')
    for y in between(C-11.57,C+11.57,6):
        box(72.344,y,27.682,7.155,.218,.495,'cream')
    for x in (70.993,73.612):box(x,C,27.665,.237,23.487,.384,'cream')

def lobby():
    group('图书馆｜西门四道石套和分格幕墙','重点建筑',{'连窗宽_m':14.76,'门洞宽_m':6.22,'上沿_m':G})
    box(75.899,C,(H+23.138)*.5,.169,23.859,23.138-H,'libraryMosaic')
    top=(G+H)/2
    for k in (-1,1):
        box(75.686,C+k*8.746,top,.186,.133,G-H,'libJoint')
        box(75.681,C+k*8.007,G,.21,1.385,.106,'libJoint')
    # Sixteen openings, including three narrower lights in each side bay.
    axes=[]
    for lo,hi,n in ((-7.38,-4.37,3),(-4.37,4.37,8),(4.37,7.38,3)):
        axes+=between(lo,hi,n)[:-1]
    axes.append(7.38)
    for i,(lo,hi) in enumerate(zip(axes,axes[1:])):
        u=C+(lo+hi)*.5
        box(75.703,u,top,.112,hi-lo-.015,G-H,'westReflection' if i%5 else 'libGlaze')
        for m in ((2,5,9,11) if i in (1,5,8,12) else ()):
            z=H+(G-H)*(m+.5)/12
            box(75.519,u,z,.074,hi-lo-.023,.061,'darkBronze')
            if (i,m) in ((5,5),(12,2)):
                tilt=z-.522
                for d in (-1,1):
                    y=u+d*((hi-lo)*.5-.061)
                    bar((75.538,y,z+.052),(75.309,y,tilt),.057,.043,'metal')
                bar((75.538,u,z+.052),(75.309,u,tilt),hi-lo-.137,.023,'glassSilver')
                box(75.308,u,tilt,.081,hi-lo-.045,.062,'darkBronze')
    for dx in axes:box(75.603,C+dx,top,.155,.051,G-H,'darkBronze')
    for z in between(H,G,12):box(75.59,C,z,.152,14.791,.053,'darkBronze')
    for dx in (-7.38,-4.37,4.37,7.38):
        box(75.526,C+dx,top,.207,.418,G-H+.122,'coolStone')
        for z in between(H,G,12):box(75.418,C+dx,z,.012,.409,.014,'joint')
    box(75.544,C,G+.09,.249,15.16,.204,'coolStone')
    group('图书馆｜西入口六扇玻璃门、拉手与防撞条','重点建筑')
    pane(75.418,C,H+1.38,6.214,2.744,False,6,1,'westEntrance','gateBronze',.083)
    for dx in (-3.111,3.111):
        box(75.331,C+dx,H+1.366,.31,.239,2.787,'gateBronze')
    box(75.343,C,H+2.678,.333,6.424,.313,'gateBronze')
    for i in range(6):
        y=C+(i-2.5)*1.035
        cyl(75.244,y+(.373 if i%2==0 else -.373),H+1.117,.023,.824,'silver',10)
        box(75.31,y,H+.121,.096,1.016,.197,'gateBronze')
        box(75.282,y,H+1.241,.012,.944,.153,'#335E99')
        for j in (-1,1):
            box(75.236,y+(.373 if i%2==0 else -.373),H+1.121+.326*j,.174,.026,.029,'brushed')

def steps():
    group('图书馆｜西阶踏面、梯帮和三层花池','重点建筑',
          {'踏步数_估计':WEST_FLIGHTS,'首踏前缘_m':A,'上平台_m':H,'踏步净宽_m':2*R})
    start=.102
    run=(B-A)/WEST_FLIGHTS;rise=(H-start)/WEST_FLIGHTS
    block(B,76,C-R-.24,C+R+.24,0,H-.067,'stoneCourse')
    block(B,75.534,C-11.87,C+11.87,H-.214,H,'westSteps')
    rng=Random(420055)
    for i in range(WEST_FLIGHTS):
        x=A+i*run;z=start+rise*(i+1)
        # The slab bears on a continuous masonry base. Use real risers, with
        # two anti-slip grooves and staggered joints in the honed stone.
        box(x+run*.5+.008,C,(z-.044)*.5,run-.016,2*R,z-.044,'westGrout')
        box(x+run*.5-.007,C,z-.025,run+.014,2*R,.05,'stepFace')
        # The lower nosings show a dark groove and a secondary lip. The
        # joints align across groups of risers on the lower flight.
        box(x-.015,C,z-.036,.006,2*R,.013,'westGrout' if i<8 else 'stepEdge')
        box(x-.016,C,z-.013,.007,2*R,.021,'westLip')
        for off in (.032,.061):box(x+off,C,z+.0015,.012,2*R,.003,'westGrout')
        offset=0 if i<8 or i%2==0 else .5
        pitch=2*R/10
        limits=[-R]+[-R+(j+offset)*pitch for j in range(0 if offset else 1,10)]+[R]
        for a,b in zip(limits,limits[1:]):
            y=C+(a+b)*.5
            shade=rng.choice((0,0,1,2,2,5) if i<8 else (1,2,3,3,3,4,4,5))
            box(x+.009,y,z-(rise+.05)*.5,.025,b-a-.008,rise-.056,'westRiser'+str(shade))
            box(x+.006,y,z-.053,.028,b-a-.009,.012,'westGrout')
            if a>-R+.01:
                box(x+run*.5-.009,C+a,z+.002,run+.005,.008,.004,'westGrout')
                box(x-.018,C+a,z-.023,.005,.008,.047,'westGrout')
    for k in (-1,1):
        y=C+k*(R+.12)
        # Wedge of brickwork below the sloping stone coping.
        sect=[(A,.1),(B,.1),(B,H+.174),(A,.278)]
        q=[(x,y+k2*.131,z)for k2 in (-1,1)for x,z in sect]
        geo(q,[(0,1,2,3),(7,6,5,4)]+[(i,i+4,(i+1)%4+4,(i+1)%4)for i in range(4)],'libraryMosaic')
        for j in range(10):
            a=j/10+.0004;b=(j+1)/10-.0004
            bar((A+(B-A)*a,y,.325+(H-.087)*a),(A+(B-A)*b,y,.325+(H-.087)*b),.336,.116,'coolStone')
        # The thin porch slab extends sideways above a pair of lower doors.
        yy=C+k*8.931
        box(67.548,yy,3.773,3.077,5.994,.664,'libraryMosaic')
        box(66.147,yy,H-.049,.292,6.084,.129,'coolStone')
        for v in between(R+.31,11.756,34):
            cyl(B+.184,C+k*v,H+.563,.017,1.139,'trussSteel',8)
        for h in (.061,.379,1.086):
            box(B+.184,yy,H+h,.068,5.925,.068,'trussSteel')
        for x in between(B+.15,68.32,13):cyl(x,C+k*11.757,H+.564,.017,1.128,'trussSteel',8)
        for h in (.08,1.096):box(67.231,C+k*11.757,H+h,2.192,.056,.052,'trussSteel')
        for j in range(3):
            yy=C+k*(R+.328+j*2.76)
            box(66.182,yy,H+.566,.074,.079,1.126,'trussSteel')
        for v in (R+.271,R+1.886):
            y=C+k*v
            bar((A,y,.666),(B,y,H+.311),.207,.133,'coolStone')
    for x,y,z in WEST_POTS:
        block(x-1.249,x+1.249,y-.821,y+.821,.103,z,'libraryMosaic')
        box(x,y,z+.018,2.332,1.412,.041,'soil')
        box(x-1.196,y,z+.016,.132,1.679,.066,'coolStone')
        for s in (-1,1):
            box(x,y+s*.786,z+.016,2.502,.136,.066,'coolStone')
    from forecourt import trim
    trim('石材切边',.006)

def canopy():
    group('图书馆｜双层空间桁架、天沟和分片玻璃','重点建筑',
          {'上沿_m':T,'跨度_m':22.46,'依据':'按图集的外沿和下弦反推，高差与杆件截面为推估'})
    base=T-2.04;high=T-.119
    xs=[65.305,67.881,70.451,73.027,75.591]
    ys=between(C-11.155,C+11.155,10)
    # The triangular truss faces alternate between the upper and lower rows,
    # with the lower chord offset by half a bay in each horizontal direction.
    for x0,x1 in zip(xs,xs[1:]):
        for y0,y1 in zip(ys,ys[1:]):
            x=(x0+x1)*.5;y=.5*(y0+y1)
            box(x,y,T-.042,x1-x0-.026,y1-y0-.027,.084,'clearBoard')
            for u in (x0,x1):
                for v in (y0,y1):
                    beam((u,v,high),(x,y,base),.041,'trussSteel',8)
            sphere(x,y,base,.109,.109,.099,'trussSteel',10)
            if x1<xs[-1]:beam((x,y,base),(x+x1-x0,y,base),.051,'trussSteel',10)
            if y1<ys[-1]:beam((x,y,base),(x,y+y1-y0,base),.055,'trussSteel',10)
    for x in xs:
        box(x,C,high,.117,22.384,.137,'trussSteel')
        for y in ys:
            sphere(x,y,high,.103,.103,.101,'metal',10)
    for y in ys:box(70.444,y,high,10.451,.106,.116,'trussSteel')
    # Duplicated planar web at the perimeter, including the short returns
    # from the bottom joints into each seat on the masonry.
    for x in (xs[0],xs[-1]):
        for y0,y1 in zip(ys,ys[1:]):
            y=.5*(y0+y1)
            for v in (y0,y1):
                beam((x,v,base),(x,y,high),.056,'trussSteel',10)
                beam((x,v,high),(x,y,base),.049,'trussSteel',10)
            beam((x,y,base),(x+1.288*(1 if x<71 else -1),y,base),.068,'trussSteel',10)
            sphere(x,y,base,.089,.089,.09,'brushed',10)
        for z in (base,T-.046):box(x,C,z,.151,22.46,.092,'metal')
    for s in (-1,1):
        y=ys[-1] if s==1 else ys[0]
        for z in (high,base):box(70.453,y,z,10.41,.163,.161,'trussSteel')
        for xx in xs:
            beam((xx,y,base),(xx,y,high),.054,'trussSteel',8)
        for x0,x1 in zip(xs,xs[1:]):
            beam((x0,y,base),(x1,y,high),.056,'trussSteel',8)
            beam((x1,y,base),(x0,y,high),.056,'trussSteel',8)
            x=.5*(x0+x1)
            beam((x,y,base),(x,y-1.1155*s,base),.064,'trussSteel',8)
        for x in xs[1:]:
            box(x,C+11.524*s,base-.117,.312,1.036,.246,'trussSteel')
            box(x,C+11.759*s,base-.282,.511,.667,.249,'terracotta')
    for x in [66.593,69.166,71.739,74.309]:
        for j in (1,3,6,8):
            y=(ys[j]+ys[j+1])*.5
            cyl(x,y,base-.107,.131,.108,'steel',16)
            cyl(x,y,base-.166,.117,.023,'frost',16)
    group('图书馆｜西门三字支架','重点建筑')
    from forecourt import brush
    from identity import inscription
    for i,ch in enumerate("图书馆"):
        yy=C+4.442-i*4.383;mid=T-1.043
        for z in (mid-.321,mid+.344):
            box(65.157,yy,z,.187,1.226,.054,'trussSteel')
        for u in (-.274,.267):box(65.169,yy+u,mid,.157,.043,1.486,'trussSteel')
        alternate=brush(ch,65.023,yy,mid,1.97,"signingGold",-pi/2,.053)
        mark=inscription('图书馆雨棚_'+ch,'west'+str(i),alternate,11.132,.093)
        mark.scale.y=1.064

def build():
    finishes()
    facade()
    header()
    lobby()
    steps()
    canopy()
    flush()
    import library_detail
    library_detail.west()
    library_detail.east()

def pool(p):
    group('图书馆西池｜弧岸、蓝砖内壁和花岗石压顶','景观',
          {'水面估高_m':POOL_WATER,'池沿_m':POOL_TOP,'圆弧半径_m':POOL_RADIUS,'依据':'旧全景 45_l、45_b 与图集。南北石柱等高对称推定。'})
    course('poolLiner','#337EB4','#479BCE','#3978A1',.192,.096,.004,True)
    plain('poolPost','#807F7B','#BAADA4',.765,87,.004,.624)
    plain('poolCoping','#BFB4A4','#DFD6CD',1.3,76,.005,.513)
    water('libPool','#245371','#4B9FB9',4.2)
    mat=MAT['libPool'].node_tree.nodes.get('Principled BSDF')
    mat.inputs['Transmission Weight'].default_value=.277
    mat.inputs['Coat Weight'].default_value=.292
    low=POOL_WATER-.286
    x0=POOL_TIP-POOL_RADIUS
    slab(p,low-.173,low,'poolLiner')
    # Concentric returns end on the chord. The only long edge in each ring
    # closes the garden side. A continuous inner skin avoids radial cracks.
    def ring(off):
        radius=POOL_RADIUS+off;angle=acos((POOL_CHORD-off-x0)/radius)
        return [(x0+radius*cos(t),C+radius*sin(t))for t in between(-angle,angle,96)]
    def edging(r_in,r_out,lo,hi,m):
        a=ring(r_in);b=ring(r_out)
        for j in range(len(a)):
            geo([(*xy,z)for z in (lo,hi)for xy in (a[j-1],b[j-1],b[j],a[j])],quads,m)
    edging(-.144,.151,low-.102,POOL_TOP-.062,'poolLiner')
    edging(-.207,.225,POOL_TOP-.074,POOL_TOP,'poolCoping')
    for i,(a,b) in enumerate(zip(ring(-.206),ring(.224))):
        if i%3==0:bar((*a,POOL_TOP+.0009),(*b,POOL_TOP+.0009),.0055,.0025,'joint')
    for i in range(-13,14):
        box(POOL_CHORD-.011,C+i*.969,POOL_TOP+.001,.428,.006,.002,'joint')
    group('图书馆西池｜下沉水面','景观')
    slab(ring(-.138),low+.007,POOL_WATER,'libPool')
    group('图书馆西池｜二十块圆汀步和六根分节石柱','景观',
          {'汀步':len(POOL_STONES),'柱数':len(POOL_COLUMNS)*2})
    for x,y in POOL_STONES:
        h=.147+.009*sin(x*2.28)
        cyl(x,y,(low+h)*.5,.211,h-low,'poolPost',32)
        cyl(x,y,h-.024,.294,.089,'stepEdge',40)
        cyl(x,y,h+.017,.304,.031,'poolCoping',40,.296)
        cyl(x,y,h+.037,.296,.013,'coolStone',40,.288)
        cyl(x,y,low+.036,.284,.072,'poolPost',24)
    for s in (-1,1):
        for d,z in POOL_COLUMNS:
            x=POOL_COLUMN_X;y=C+s*d
            # Four dressed drums on the tall posts. Lower section left damp.
            n=3 if d<9 else 2
            cyl(x,y,(low+z)*.5,.251,z-low,'stepEdge',48)
            for h in range(n):
                h1=POOL_WATER+(z-POOL_WATER)*h/n;h2=POOL_WATER+(z-POOL_WATER)*(h+1)/n
                cyl(x,y,(h1+h2)*.5,.272,h2-h1-.017,'poolPost',48)
            cyl(x,y,z-.012,.279,.027,'coolStone',48,.27)
            cyl(x,y,z+.012,.064,.018,'brushed',24)
            cyl(x,y,z+.025,.022,.016,'dark',14)
    group('图书馆西池｜停喷喷头、检修管线及循环泵','景观')
    for x in (POOL_CHORD+1.113,POOL_TIP-2.745):
        span=sqrt((POOL_RADIUS-.36)**2-(x-x0)**2)
        z=POOL_WATER+.085
        for s in (-1,1):
            beam((x,C+s*1.117,z),(x,C+s*span,z),.024,'brushed',10)
            for k in range(2,1+int(span/1.216)):
                y=C+s*k*1.216
                cyl(x,y,(low+z)*.5,.017,z-low,'brushed',10)
                cyl(x,y,z+.174,.011,.343,'brushed',10)
                cyl(x,y,z+.356,.018,.037,'copper',10,.013)
                cyl(x,y,z+.379,.008,.008,'dark',10)
    for u in (2.41,5.47,8.92,11.52):
        for s in (-1,1):
            x=POOL_CHORD+1.088;y=C+s*u;z=POOL_WATER-.084
            cyl(x,y,z,.112,.211,'steel',20)
            cyl(x,y,z+.102,.084,.012,'frost',16)
    for x in (30.618,34.803):
        for s in (-1,1):
            y=C+s*1.429
            z=POOL_WATER+.031
            beam((x-.302,y,z),(x+.302,y,z),.081,'trussSteel',16)
            cyl(x,y,z+.118,.064,.112,'brushed')
            beam((x,y,z+.165),(x,C+s*1.036,z+.165),.038,'brushed',10)
            beam((x,C+s*1.036,z+.165),(x,C+s*1.036,low+.031),.033,'brushed',10)
    flush()
    import library_detail
    library_detail.pool_edges()

