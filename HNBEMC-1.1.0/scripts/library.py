"""Library shell traced from relation 18092056, with two independent entrances.
The XY exterior and the inner ring in the saved mesh are also checked after saving.
"""
import json
from kit import *
def read(name):return json.loads((ROOT/'data'/name).read_text('utf8'))
def tiles(regions,z,h,mat):
    for r in regions:slab(r['points'],z,h,mat,r['holes'])
def shell():
    import buildings
    b=next(b for b in read('buildings.json') if b['kind']=='library')
    layers=read('detail_site.json')['library']
    outline,hole=b['points'],b['holes'][0]
    group('图书馆｜书库主体与折线内院','重点建筑',{'osm_id':'relation/18092056','主体层数':6,
          '依据':'OSM 外环及内环，校方图集东立面、西立面，楼层资料','檐高_m':23.96,
          '高度说明':'女儿墙、屋架和顶部设备另计，按照片估计','轮廓基准':'首层主体截面'})
    slab(outline,.0,3.79,'lib',[hole])
    group('图书馆｜西侧挑空门廊与叠层主体','重点建筑')
    tiles(layers['upper'],3.79,23.96,'lib')
    group('图书馆｜双层压顶与内院花园','重点建筑')
    tiles(layers['upper'],23.96,24.041,'terrace')
    tiles(layers['parapets'],24.04,24.70,'lib')
    tiles(layers['coping'],24.70,24.79,'cream')
    slab(hole,.021,.175,'stone')
    tiles(layers['patio'],.17,.42,'borderLeaf')
    for x,y in [(90,59),(90,64),(99,55),(99,69)]:
        cyl(x,y,.53,1.34,.25,'curb',32)
        cyl(x,y,.674,1.23,.052,'soil',32)
        for i in range(12):
            a=i*tau/12
            sphere(x+.78*cos(a),y+.78*sin(a),1.03,.48,.51,.51+.11*sin(a*3),'hedge',9)
    group('图书馆｜南北翼、内院窗洞与落水管','重点建筑')
    for inner,pts in enumerate([outline,hole]):
        for index,(a,z) in enumerate(zip(pts,pts[1:]+pts[:1])):
            wall=buildings.Wall(a,z);L=wall.L
            # East/west street facades receive their own curtain walls below.
            if not inner and abs(wall.s)>.93 and L>11:continue
            wall.band(1.57,.14,3.12,'stoneCourse')
            if L<3.25: continue
            n=max(1,round(L/(3.85 if not inner else 3.45)))
            bay=L/n
            for j in range(6):
                h=j*3.91+2.11
                wall.band(h+1.57,.167,.105,'cream')
                for k in range(n):
                    u=(k+.5)*bay
                    w=bay*(.765 if inner else .727)
                    wall.pane(u,.11 if j==0 else .067,h,w,2.22,3,ALUMINIUM,
                              ('glass2','glass','glassSilver','glass2')[(2*k+j+index)%4],.735)
                    wall.block(u,.219,h-1.18,w+.21,.394,.12,'cream')
                    wall.block(u,.18,h+1.16,w+.27,.295,.11,'sillSand')
            for j in range(n+1):wall.block(j*bay,.06,12,.248,.22,23.79,'lib')
            if L>6:
                u=.21
                cyl(*wall.pos(u,.224,11.98),.078,23.94,'rainPipe',10)
                for j in range(6):
                    cyl(*wall.pos(u,.224,.64+3.92*j),.088,.066,'metal',10)
    group('图书馆｜双翼楼梯间、机组和检修通道','重点建筑')
    for x in (83,99):
        for y in (41.2,83.0):
            box(x,y,25.36,6.73,4.7,2.6,'lib')
            box(x,y,26.73,7.16,5.13,.2,'cream')
            box(x,y-2.37,25.18,1.62,.13,2.26,'rainPipe')
            for i in range(12):box(x,y-2.453,24.8+.095*i,1.44,.069,.048,'metal')
            for j in range(4):
                xx=x-3+2*j
                box(xx,y-4.21,24.22,1.79,1.31,.34,'stone')
                box(xx,y-4.21,24.87,1.56,1.15,.98,'silver')
                cyl(xx,y-4.21,25.379,.47,.066,'dark',18)
                for a in range(7):
                    box(xx,y-4.21,25.426,.89,.025,.015,'metal',pi*a/7)
            for z in (24.26,24.52):
                beam((x-3.1,y+3.22,z),(x+3.1,y+3.22,z),.086,'metal')
    import roofline
    roofline.roof()

ALUMINIUM='#505153'
def east_face():
    from east import pane,between
    from finishes import glazing,course
    course('eastPink','#B17064','#CB8677','#8D594E',.103,.103,.006,True,.0)
    glazing('eastGlaze','#2B475C','#7295A9')
    glazing('eastShade','#263945','#4A6271')
    cy=62
    group('图书馆｜东翼浅色窗间墙、窗台和格栅','重点建筑')
    for s in (-1,1):
        def y(v):return cy+s*v
        # Red external riser, six small square windows.
        box(119.183,y(13.19),13.342,1.045,4.35,26.684,'eastPink')
        for j in range(6):
            zz=2.17+3.849*j
            pane(119.763,y(13.22),zz,1.71,2.09,False,2,1,'eastShade','darkBronze')
            box(119.867,y(13.22),zz+.477,.041,1.72,.042,'darkBronze')
            box(119.84,y(13.22),zz-1.11,.33,1.87,.105,'libJoint')
        box(119.08,y(22.36),1.72,.26,14.67,3.37,'stoneCourse')
        for i,u in enumerate([16.717,19.724,23.452,27.844]):
            w=(1.47,1.61,1.84,1.701)[i]
            box(119.065,y(u),12.88,.265,w+.091,19.35,'ivoryPanels')
            for j in range(6):
                zz=2.12+3.735*j
                if not j and i==0:
                    box(119.264,y(u),1.407,.103,w-.274,2.54,'#894837')
                    box(119.581,y(u),2.725,.924,w+.347,.115,'sillSand')
                    box(119.332,y(u)+.437,1.255,.101,.046,.497,'brushed')
                    continue
                pane(119.266,y(u),zz,w,2.13,False,2,1,('eastShade','glassSilver','eastGlaze')[(j+i)%3],'darkBronze',.049)
                box(119.27,y(u),zz+.57,.248,w,.049,'darkBronze')
                box(119.32,y(u),zz-1.095,.356,w+.15,.093,'cream')
                if j>0:box(119.278,y(u),zz-1.29,.244,w+.04,.043,'sillSand')
        for u,w in ((18.208,1.338),(21.455,1.737),(25.67,2.328),(29.619,1.721)):
            box(119.083,y(u),13.373,.334,w,20.085,'eastPink')
            for i in range(4):box(119.265,y(u),7.865+i*3.74,.116,w+.095,.068,'libJoint')
        # Front grid ends at the columns, leaving the top frame visibly open.
        for u in (11.95,29.62):
            box(119.14,y(u),26.65,.91,1.52,5.92,'lib')
        box(119.16,y(20.83),28.86,.998,19.13,2.02,'lib')
        box(119.16,y(20.83),29.92,1.13,19.26,.104,'cream')
        for u in between(12.82,28.79,43):
            box(119.038,y(u),26.26,.236,.092,3.31,'battens')
        for u in (14,18.39,21.49,24.633,28.11):
            box(116,y(u),28.04,5.95,.235,.336,'cream')
            box(118.965,y(u),26.149,.453,.414,3.584,'ivoryPanels')
        for z in (26.422,27.678):
            box(116.396,y(21.07),z,.392,16.731,.205,'cream')
        box(119.078,y(21.13),24.406,.411,16.0,.548,'eastPink')
        box(119.281,y(22.34),23.05,.574,14.55,.68,'lib')
        pane(112.665,y(9.97),12.16,3.0,23.37,False,3,12,'eastGlaze','darkBronze')
        for j in range(4):
            box(112.892,y(10.07),8.656+j*3.84,.556,2.316,.578,'eastPink')
    group('图书馆｜东立面分格玻璃和入口大厅','重点建筑')
    for j in range(4):
        z=9.94+3.846*j
        pane(112.729,cy,z,16.81,2.302,False,16,2,'eastGlaze','darkBronze',.067)
        for i in range(16):
            u=cy+(i-7.5)*16.81/16
            if (j+i*3)%7<3:
                box(112.802,u,z+.561,.044,.974,1.071,'glassSilver' if i%2 else 'eastShade')
            if j in (1,3) and (j+i)%4==1:
                box(112.826,u,z-.536,.049,.966,.968,'eastShade')
        box(112.88,cy,z+1.913,.585,17.91,1.507,'eastPink')
        box(112.95,cy,z+1.135,.841,17.97,.099,'libJoint')
    for s in (-1,1):
        box(112.855,y(8.77),15.6,.71,.71,17.5,'lib')
    box(112.963,cy,7.418,1.23,18.42,2.11,'eastPink')
    box(113.24,cy,8.546,1.056,18.74,.14,'libJoint')
    pane(112.807,cy,3.441,18.7,6.091,False,14,4,'eastGlaze','steel')
    for j in range(4):
        u=cy+(j-1.5)*2.0
        pane(113.1,u,2.114,1.96,3.14,False,2,1,'eastShade','brushed',.071)
        box(113.218,u,1.798,.023,1.88,.121,'#48627B')
        for s in [-1,1]:
            cyl(113.286,u+s*.133,1.81,.023,.85,'silver',8)
    for u in (54.64,69.36):
        box(120.08,u,3.36,3.20,1.52,6.6,'terracotta')
        box(114.26,u,3.34,.85,.72,6.62,'terracotta')
    box(117.25,cy,6.44,8.9,16.35,1.03,'terracotta')
    box(117.25,cy,7.022,8.99,16.48,.13,'cream')
    for i in range(5):
        box(117.46,cy,.148+.085*i,12.4-.84*i,16.25,.093,'granite')
    for u in between(55.7,68.3,6):
        for x in (115.33,119.73):cyl(x,u,5.89,.162,.08,'frost')
    box(112.65,cy,25.642,.67,24.82,1.571,'eastPink')
    box(113.016,cy,24.374,.126,23.276,1.022,'eastShade')
    for u in between(51.1,72.9,64):box(113.128,u,24.416,.109,.064,1.113,'silver')
    for u in between(51.1,72.9,7):box(113.193,u,25.193,.277,.316,2.518,'cream')
    for z in [23.938,24.971,26.47]:box(113.079,cy,z,.567,23.6,.102,'silver')
