"""Physical stone rings, raised soil and street furniture in library_east.jpg."""
from kit import *
from site_sections import (GATE_FLOOR as Z, PLAZA_BENCHES, PLAZA_BEACONS,
                           PLAZA_BOLLARDS, PLAZA_PIT_R, PLAZA_SOIL_R)
COL='景观'
def turned(x,y,section,material,n=48):
    v=[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z) for r,z in section for j in range(n)]
    faces=[]
    for k in range(len(section)):
        a=k*n;b=(k+1)%len(section)*n
        for j in range(n):
            t=(j+1)%n
            faces.append((a+j,a+t,b+t,b+j))
    geo(v,faces,material)

def basin(x,y):
    r=PLAZA_PIT_R;i=PLAZA_SOIL_R
    turned(x,y,[(i,Z),(r-.153,Z),(r-.078,.122),(r-.078,.363),(r,.392),
        (r,.447),(r-.019,.465),(i+.017,.465),(i,.446)],'pitGranite')
    # Soil meets the *inside* edge, below the cap. Full discs used to overlap.
    cyl(x,y,(Z+.406)*.5,i,.406-Z,'soil',48)
    for j in range(8):
        a=tau*j/8
        box(x+(i+r)*.5*cos(a),y+(i+r)*.5*sin(a),.4655,r-i-.035,.01,.002,'#625C4F',a)
    if 220<x<221 and y<35:
        # Three timber ties on the front left outer tree (picture u~104).
        for j in range(3):
            a=tau*j/3+.61
            def p(r,z):return x+r*cos(a),y+r*sin(a),z
            beam(p(1.177,.406),p(.19,3.373),.061,'wood',10)
            beam(p(1.177,.406),p(1.117,.587),.074,'#6B6458',10)
            beam(p(.19,3.366),p(.137,3.2),.028,'#423B2E',8)
        turned(x,y,[(.14,3.16),(.244,3.16),(.244,3.29),(.14,3.29)],'#4A3B2B',16)

def setup():
    from finishes import plain
    plain('pitGranite','#8D8D85','#D2D1C7',3.11,115,.0026,.57)

def fittings(cols):
    group('图书馆东广场｜石带短铺、方灯和休息座椅',COL,
          {'定位':'原片 library_east.jpg 的树池及灯列。座凳依通道宽度安排，灯具背面为推估。'})
    for s in (-1,1):
        for k,x in enumerate(cols):
            # Dark bands are interrupted short runs beside the plaza paths.
            for j,d in enumerate((12.92,13.6,14.29)):
                end=cols[k+1] if k+1<len(cols) else 274.35
                length=min(end-x,8.1)*(.47,.76,.59)[j]
                box(x+length/2+j*.26,62+s*d,.0805,length,.163,.003,'#747873')
        for x in PLAZA_BOLLARDS:
            y=62+s*16.34
            box(x,y,.118,.271,.265,.078,'pitGranite')
            box(x,y,1.221,.193,.201,2.143,'brushed')
            box(x,y,2.318,.206,.211,.062,'silver')
            for side in (-1,1):
                box(x+.098*side,y,1.633,.018,.127,1.173,'frost')
                box(x+.102*side,y,.957,.01,.11,.031,'#5F6B72')
                for t in (-1,1):
                    box(x+.099*side,y+t*.077,1.633,.022,.017,1.217,'silver')
                for t in (-1,1):
                    cyl(x+.107*side,y+t*.103,.169,.014,.026,'steel',8)
        for x in PLAZA_BENCHES:
            y=62+s*24.87
            for sign in (-1,1):
                a=x+sign*.831
                box(a,y,.124,.314,.61,.09,'pitGranite')
                for end in (-1,1):
                    bar((a,y+.211*end,.138),(a,y+.157*end,.483),.082,.086,'steel')
                box(a,y,.468,.142,.598,.067,'steel')
            for k in range(5):
                yy=y+(k-2)*.113
                box(x,yy,.524,2.266,.102,.055,'wood')
                for sign in (-1,1):cyl(x+sign*.831,yy,.554,.011,.007,'brushed',8)
            # Twin waste receptacles as in the forward-looking photo.
            a=x+2.44
            box(a,y,.129,.514,.867,.10,'steel')
            box(a,y,.637,.456,.816,.94,'#704336')
            for j in range(10):
                for t in (-1,1):
                    box(a+t*.234,y+(j-4.5)*.082,.638,.033,.066,.887,'wood')
            box(a,y,1.118,.533,.93,.05,'brushed')
            for t in (-1,1):
                box(a,y+t*.207,1.146,.34,.257,.013,'#181D1F')
                box(a,y+t*.388,1.236,.074,.044,.213,'silver')
            box(a,y,1.362,.596,.949,.051,'silver')
    # Two small notice panels at the library end. The photograph is too
    # distant to identify the printed content reliably.
    group('图书馆东广场｜斜面导览架与框边',COL)
    for s in (-1,1):
        y=62+s*18.20
        x=160.127
        for d in (-.908,.908):
            cyl(x,y+d,.132,.145,.106,'pitGranite')
            cyl(x,y+d,.633,.052,.937,'brushed')
            bar((x+.291,y+d,.923),(x-.266,y+d,1.482),.046,.054,'steel')
        for k in (-1,1):
            bar((x+.312*k,y-1.179,1.211-.307*k),(x+.312*k,y+1.179,1.211-.307*k),.071,.06,'brushed')
            bar((x+.312,y+1.179*k,.905),(x-.312,y+1.179*k,1.518),.068,.065,'brushed')
        face([(x+.312*j,y+1.173*t,1.211-.307*j) for j,t in ((-1,-1),(1,-1),(1,1),(-1,1))],'#8FA9AC')
        for t in (-.556,.556):
            face([(x+.26*j+.009,y+t+.52*k,1.226-.256*j) for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))],'#CDDAD4')

def grove():
    group('图书馆东广场｜西端环形绿地与镶边',COL,
          {'说明':'保留西端四株原有香樟，错开底图中的第一列银杏。花台外缘按树冠估计。'})
    for y in (35.,42.,82.,89.):
        turned(124.,y,[(2.532,0),(2.711,0),(2.711,.182),(2.696,.204),(2.532,.204)],'pitGranite')
        cyl(124.,y,.0585,2.532,.117,'soil',48)
