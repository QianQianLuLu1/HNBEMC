"""West entrance. Panel joints, lamp yokes, compressed gates, control booths.
The school VR records the frontage before the park works. Street stalls,
temporary advertisements and crossing overhead utility lines are omitted.
"""
from kit import *
from gate_stations import *
from forecourt import trim

COL='西门｜旧门楼细部'
def soffit():
    from finishes import plain
    plain('oldPillar','#361E20','#60312C',2.2,77,.003,.247)
    plain('oldMirror','#382425','#644139',4.612,48,.004,.201)
    plain('oldLintel','#845A44','#AC785F',2.919,108,.009,.372)
    plain('oldTrim','#715446','#C49F7D',2.5,141,.003,.27)
    addmat('stainlessOld','#9B9C99',.31,.764)
    group('西门｜覆面石板、暗缝和檐底线脚',COL,{'参考':'旧全景 56_r、56_b。门额和灯位按两面共站反推，南侧墙端为估计'})
    L=GATE_NORTH-GATE_SOUTH
    x=-357.65
    grid=22
    for j in range(grid):
        y=GATE_SOUTH+(j+.5)*L/grid
        # Recessed horizontal joints and vertical return edge.
        for i in range(3):
            lo=5.336+i*.779
            mat='oldLintel' if (j*3+i)%11 else 'westStone'
            box(x-1.642,y,lo+.381,.034,L/grid-.009,.768,mat)
        box(x,y,5.241,3.234,L/grid-.014,.136,'ivoryPanels')
        for k in (-1,1):
            box(x+1.436*k,y,5.164,.195,L/grid-.019,.047,'oldTrim')
            box(x+1.576*k,y,5.206,.048,L/grid-.011,.118,'steel')
            if j%3==1:
                cyl(x+.99*k,y,5.166,.129,.038,'oldTrim',18)
                cyl(x+.99*k,y,5.141,.108,.019,'frost',18)
        if j%2==0:box(x,y,7.739,3.295,2*L/grid-.024,.029,'oldTrim')
    for s in (-1,1):
        box(x+s*1.674,63.23,5.328,.044,L,.067,'oldTrim')
        box(x+s*1.671,63.23,7.684,.041,L,.068,'oldTrim')
    for y in [SOUTH_PYLON,NORTH_PYLON]:
        # Narrow, polished face with a wider return at the plinth.
        box(x,y,2.68,2.361,.787,5.016,'oldPillar')
        for s in (-1,1):
            for i in range(6):
                box(x+s*1.189,y,.632+(i+.5)*.753,.028,.777,.742,'oldMirror')
            for k in (-1,1):
                box(x+s*1.195,y+k*.323,2.91,.054,.075,4.507,'oldPillar')
            box(x+s*1.196,y,.581,.031,.817,.078,'oldTrim')
        for z,w,d,h,m in [(.194,2.53,.958,.176,'granite'),(.428,2.461,.903,.29,'oldMirror'),
                          (.617,2.51,.918,.08,'oldTrim'),(5.103,2.466,.861,.146,'oldMirror')]:
            box(x,y,z,w,d,h,m)
    trim('收边圆角',.005)
    group('西门｜六座挑臂投光灯、线管与安装座',COL)
    for i,y in enumerate(SPOTS):
        # Luminaires are pitched towards the plaque and fixed with side trunnions.
        x=LAMP_X; z=LAMP_Z+.029*cos(i*1.21)
        box(x+1.296,y,7.756,.249,.261,.048,'steel')
        for s in (-1,1):
            cyl(x+1.297,y+.088*s,7.791,.017,.029,'brushed',6)
        beam((x+1.306,y,7.782),(x+.02,y,z-.165),.038,'metal',10)
        beam((x+.02,y-.266,z-.164),(x+.02,y+.266,z-.164),.031,'metal',8)
        for s in (-1,1):
            bar((x+.02,y+s*.241,z-.171),(x,y+s*.241,z+.011),.04,.054,'metal')
            beam((x,y+s*.211,z),(x,y+s*.273,z),.042,'brushed',10)
        # Tilt lens, frame and cooling fins on a common axis.
        from mathutils import Matrix
        before=len(B.verts)
        box(x,y,z,.184,.441,.322,'#4C4D47')
        box(x+.096,y,z,.044,.469,.355,'brushed')
        box(x+.121,y,z,.013,.415,.302,'frost')
        for j in range(6):
            box(x-.121,y+(j-2.5)*.068,z,.096,.029,.272,'metal')
        a=Vector((x,y,z));R=Matrix.Rotation(.819,3,'Y')
        for j in range(before,len(B.verts)):
            B.verts[j]=tuple(a+R@(Vector(B.verts[j])-a))
        beam((x-.081,y,z-.112),(x+.247,y+.054,z-.204),.013,'#2D2C27',6)
    flush()

def fold(a,b,side):
    group('西门｜'+side+'侧不锈钢伸缩门',COL)
    end=-358.943
    n=round((b-a)/.166)
    for i in range(n+1):
        y=a+(b-a)*i/n
        x=end+(i%2)*.028
        for s in (-1,1):
            cyl(x+.21*s,y,1.057,.034,1.465,'stainlessOld',10)
            cyl(x+.207*s,y,.413,.049,.183,'metal',8)
            cyl(x+.207*s,y,1.59,.043,.134,'brushed',8)
            if i<n:
                dy=(b-a)/n
                for j in range(2):
                    z0=.496+.547*j
                    beam((x+.167*s,y,z0),(x+.167*s,y+dy,z0+.583),.019,'stainlessOld',6)
                    beam((x+.151*s,y,z0+.583),(x+.151*s,y+dy,z0),.017,'brushed',6)
            if not i%3:
                beam((x+s*.153,y,.233),(x+s*.264,y,.233),.103,'#333230',12)
                beam((x+s*.251,y,.233),(x+s*.279,y,.233),.042,'brushed',10)
        for k in range(8):
            def p(t):
                return x+.21*cos(pi*t),y,1.789+.221*sin(pi*t)
            beam(p(k/8),p((k+1)/8),.035,'stainlessOld',8)
    d=b if side=='南' else a
    box(end,d,1.119,.593,.258,1.769,'brushed')
    box(end-.308,d,1.457,.031,.228,.761,'#222D37')
    for j in range(4):
        box(end-.326,d,1.205+.149*j,.017,.142,.036,'steel')
    bar((end-.212,a,.161),(end-.212,b,.161),.07,.03,'metal')
    flush()

def panels():
    group('西门｜徽墙挂板与竖向镜面饰带',COL)
    x=-359.346
    for j in range(7):
        y=51.02+(j+.5)*.817
        for i in range(6):
            lo=.162+.83*i
            box(x+.143,y,lo+.419,.195,.807,.82,'oldMirror')
    # A single vertical strip in the VR, with a dark reflective lower run.
    for j in range(9):
        mat='westReflection' if j<6 else 'brushed'
        box(x,53.98,.604+j*.82,.084,1.174,.809,mat)
        for s in (-1,1):
            box(x-.052,53.98+s*.593,.604+j*.82,.035,.026,.818,'stainlessOld')
    for x0 in (-359.12,-356.37):
        for y0 in (51.24,51.83):
            box(x0,y0,2.586,.128,.491,4.907,'ivoryPanels')
            box(x0,y0,.254,.221,.566,.226,'stoneCourse')
    for y in (54.621,55.77):
        cyl(-358.723,y,8.549,.056,1.65,'oldMirror',10)
    trim('墙面压缝',.008)
    fold(56.835,59.863,'南')
    fold(69.188,70.274,'北')
    group('西门｜门旁护栏和地面导向',COL)
    for y in (59.176,60.026,68.977,70.18):
        box(-359.716,y,.253,.362,.344,.172,'#62645D')
        cyl(-359.716,y,.728,.044,.852,'silver',10)
        for h in (.532,.815):cyl(-359.716,y,h,.046,.104,'#3161A4',10)
        sphere(-359.716,y,1.17,.061,.061,.061,'steel',10)
    for y in (62.342,66.225):
        for i in range(3):
            x=-360.733+1.652*i
            box(x,y,.159,.426,.439,.064,'#514F39')
            cyl(x,y,.496,.189,.62,'#E7A732',10,.049)
            cyl(x,y,.624,.105,.106,'white',10,.084)
        for a in range(4):
            bar((-358.945+a*.766,y-.75,.127),(-358.945+a*.766,y+.75,.127),.087,.009,'roadline')
    flush()
