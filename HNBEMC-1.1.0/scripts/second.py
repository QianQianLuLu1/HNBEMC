"""二教学楼。立面与门窗比例取自校方 2025 年 11 月的斜航拍。
首层台基保留底图外环。主体南面退入台基边缘，走廊从楼板外沿回到教室墙线。
"""
from kit import *
from forecourt import brush
from random import Random
TILE='porcelain'
GREY='#AEB4AD'
GLASS='glassSilver'
FLOOR=.315
WALL=2.137
EDGE=.493
RETURN_TOP=20.096
STAIR=8.738
ROOM=12.104
TOWER=23.329
GALLERY=(.315,3.979,7.658,11.365,15.149)
RIBBON=(15.991,23.761,32.391,42.361)
HIGH_WINDOWS=(15.136,24.873,34.418,43.372)
INK='#AA2031'

def base(pts,H):
    from buildings import Wall
    a,b,c,d,e=pts
    f=Wall(b,c)
    p=lambda u,z:f.pos(u,z,0)[:2]
    # The front passage is open along the south and returns past the east wing.
    slab(pts,-.154,FLOOR,'granite')
    shell=[a,b,p(STAIR,0),p(STAIR,-WALL),p(f.L,-WALL),c,d,e]
    slab(shell,FLOOR-.011,H-.06,TILE)
    slab(pts,H-.06,H+.043,'terrace')
    # The west block wraps stairs that open towards the gallery on each level.
    box_verts=[p(.02,.618),p(ROOM,.618),p(ROOM,-7.964),p(.02,-7.964)]
    slab(box_verts,H-.1,TOWER-.116,TILE)
    slab(box_verts,TOWER-.117,TOWER,'terrace')
    b=f.block
    b(STAIR*.5,.318,H*.5,STAIR,.636,H,TILE)
    b((ROOM+STAIR)*.5,-3,H*.5,ROOM-STAIR,1.76,H,TILE)
    for j in range(6):
        z=(2.009,6.082,9.593,13.324,16.691,21.093)[j]
        f.pane(2.031,.657,z,2.06,1.619,2,GREY,GLASS,.694)
        if j==5:
            for k in range(15):
                b(2.031+.123*(k-7),.776,z-.138,.124,.019,1.093,('#417950','#549467','#3B784F')[k%3])
    f.pane(9.965,.645,21.353,2.724,1.8,5,GREY,GLASS,.734)
    for j,c in enumerate('楼学教二'):
        brush(c,*f.pos(5.796,.682,7.541+j*3.917),1.567,'#383942',f.rot,.047)
    # External condenser brackets on the stair tower are ahead of the tiled wall.
    b(1.222,.982,19.462,.908,.632,.542,'#DFDED4')
    beam(f.pos(1.133,1.296,19.472),f.pos(1.133,1.325,19.472),.208,'metal',12)
    for k in range(6):b(1.133,1.342,19.322+k*.062,.411,.017,.018,'silver')
    for i in range(13):
        def drain(t):return f.pos(1.56+3.361*t,.921,19.39-.808*sin(pi*t))
        beam(drain(i/13),drain((i+1)/13),.047,'rainPipe',6)
    for x,w,h in ((.491,.787,2.416),(4.343,.937,2.682),(6.119,.937,2.793),(10.536,3.904,2.86)):
        y=-1.271 if w<2 else -2.356
        b(x,y,TOWER+h/2,w,1.458 if w<2 else 3.225,h,TILE)
        b(x,y,TOWER+h,w+.078,1.612 if w<2 else 3.336,.119,'stone')
        if w<2:b(x,y+.742,TOWER+h-.241,w*.54,.051,.183,'inset')
        else:
            for z in (0,.303):b(x,y+1.497,TOWER+h+z,w*.96,.037,.046,'brushed')
            for k in range(6):b(x+(k-2.5)*.703,y+1.494,TOWER+h+.147,.031,.039,.291,'metal')
            ladder(f,x-.651,y+1.726,TOWER,TOWER+h+.239)
    b(16.409,-3.179,H+1.327,4.943,3.869,2.654,TILE)
    b(16.409,-3.179,H+2.659,5.197,4.136,.223,'stone')
    f.pane(15.941,-1.168,H+1.301,1.275,1.778,2,'cream','wood',0)
    mast(f,21.086,-2.789,H)
    # Hatch cap rail, weather apron and triangular door hood.
    for s in (-1,1):
        b(16.409+s*2.451,-1.196,H+1.381,.102,.2,2.652,'sillSand')
        bar(f.pos(15.941+s*.79,-.948,21.273),f.pos(15.941+s*.79,-.361,21.668),.041,.036,'brushed')
    b(15.941,-.788,21.725,1.778,1.013,.086,'silver')
    for k in range(9):b(16.854+.153*k,-1.177,21.024,.09,.046,.419,'#8D9592')
    for j in range(5):
        b(10.492,-.717,23.97+j*.314,3.971,.026,.016,'#8C8A81')
    for dx in (-.673,.63):
        b(10.435+dx,-.653,24.722,.064,.044,2.731,'#847F75')
    for x in (4.343,6.119):
        for j in range(5):b(x-.223+.109*j,-.506,25.86,.019,.083,.163,'steel')
    for x in (5.887,6.362):
        bar(f.pos(x,.864,18.168),f.pos(x+.245,1.154,18.482),.056,.053,'metal')
    b(6.19,1.118,18.512,1.174,.288,.157,'silver')
    b(6.19,1.227,18.432,1.096,.213,.069,'frost')

def ladder(f,x,d,lo,hi):
    for s in (-1,1):f.block(x+s*.237,d,(lo+hi)*.5,.045,.041,hi-lo,'steel')
    for j in range(int((hi-lo)/.295)):f.block(x,d,lo+.168+j*.295,.52,.053,.039,'steel')

def mast(f,u,d,H):
    # Triangular lattice with offset panel racks, diagonal stays and a ladder.
    h=19.976
    x,y,_=f.pos(u,d,0)
    b=f.block
    b(u,d,H+.207,2.241,2.237,.321,'stone')
    for k in range(3):
        ang=k*tau/3+.219
        nx,ny=cos(ang),sin(ang)
        dx,dy=cos(ang+tau/3),sin(ang+tau/3)
        cyl(x+nx*.461,y+ny*.461,H+h/2,.052,h,'steel',8)
        for j in range(24):
            z=H+j*h/24
            beam((x+nx*.461,y+ny*.461,z),(x+dx*.461,y+dy*.461,z+h/24),.028,'steel',6)
            beam((x+nx*.461,y+ny*.461,z),(x+dx*.461,y+dy*.461,z),.029,'metal',6)
        for j,z in enumerate((4.64,9.63,14.931,18.77)):
            xx=x+nx*1.132;yy=y+ny*1.132
            box(xx,yy,H+z,.199,.384,1.342 if j!=1 else 1.619,'#E4E2D8',ang)
            cyl(xx-nx*.195,yy-ny*.195,H+z,.069,1.742,'brushed',10)
            for offset in (-.516,.516):
                beam((x+nx*.391,y+ny*.391,H+z+offset),(xx,yy,H+z+offset),.035,'metal')
        foot=f.pos(u+8.08*nx,min(-.45,max(-7.136,d-7.42*ny)),H+.164)
        beam((x+nx*.461,y+ny*.461,H+h*.847),foot,.014,'steel',5)
        b(u+8.08*nx,min(-.45,max(-7.136,d-7.42*ny)),H+.141,.453,.49,.19,'stone')
    ladder(f,u,d+.484,H+.3,H+h)

def front(f,H):
    rng=Random(269)
    b=f.block
    h=(H-FLOOR)/5
    span=f.L-STAIR
    centre=STAIR+span/2
    # Approximate pattern of the eight doors. The paired doors fall on opposite
    # sides of a narrow pier. Inset glazing, wire grilles and floor trim follow.
    doors=[13.159,20.947,22.841,30.132,32.02,39.295,41.184,48.575]
    for j in range(5):
        z=GALLERY[j]
        b(centre,(EDGE-WALL)/2,z-.122,span,WALL+EDGE,.245,'granite')
        b(centre,-.88,z+.019,span,2.138,.031,'sillSand')
        b(centre,-WALL+.035,z+.136,span,.098,.232,'sillSand')
        if j:
            b(centre,EDGE-.114,z+.321,span,.26,1.694,TILE)
            b(centre,EDGE-.108,z+1.184,span,.274,.069,'sillSand')
        else:
            for lo,hi in [(12.112,28.931),(33.424,f.L)]:
                b((lo+hi)/2,EDGE-.107,z+.481,hi-lo,.262,1.011,TILE)
                b((lo+hi)/2,EDGE-.108,z+1.02,hi-lo+.031,.269,.056,'sillSand')
            for lo,hi in [(STAIR,12.112),(28.931,33.424)]:
                x=(lo+hi)/2
                for k in range(2):
                    b(x,EDGE+.158+.343*k,.156-.043*k,hi-lo+.167*k,.387,.271-.137*k,'stone')
        for x in doors:
            b(x,-WALL+.036,z+1.142,1.035,.114,2.281,'#3B3330')
            b(x,-WALL+.111,z+1.106,.892,.081,2.155,rng.choice(['#684034','darkBronze','inset']))
            if j==0 or rng.random()>.38:
                for sz in (.534,1.451):
                    b(x,-WALL+.169,z+sz,.736,.024,.716,'#593731')
            b(x+.31,-WALL+.207,z+.974,.121,.051,.034,'silver')
            b(x,-WALL+.069,z+2.426,.347,.051,.107,'lacquer')
        for start in HIGH_WINDOWS:
            for x in (start,start+3.551):
                f.pane(x,-WALL+.011,z+2.384,1.801,.891,4,GREY,'glass',0)
                for t in range(-6,7):b(x+.129*t,-WALL+.222,z+2.38,.021,.031,.894,'steel')
                b(x,-WALL+.223,z+2.386,1.812,.027,.029,'steel')
        for xx in (21.892,31.081,40.235):
            b(xx,-WALL+.044,z+1.887,.613,.097,.916,'#EBE6D8')
            b(xx,-WALL+.096,z+2.253,.563,.016,.071,'lacquer')
            cyl(*f.pos(xx,-.856,z+h-.257),.082,.091,'frost',8)
        # Low treads remain visible at the deep west stair opening.
        for k in range(7):
            b(10.337,-WALL+.026+.247*k,z+.174*(6-k),2.666,.272,.172,'stone')
        if j==3:
            for i,word in enumerate(('学会做人','学会做事','学会求知','学会创新')):
                for k,c in enumerate(word):
                    brush(c,*f.pos(RIBBON[i]+(k-1.5)*1.403,EDGE+.043,z+.382),1.238,INK,f.rot,.025)
        if j==1:
            for k,m in enumerate(('#DCC0C5','#DDDDDD','#91958F','#CDB07F')):
                xx=11.72+k*1.913
                b(xx,EDGE-.129,z+1.246,1.421,.34,.052,m)
                for j0 in range(10):
                    b(xx+.14*(j0-4.5),EDGE+.053+.011*sin(j0*1.72),z+.952,.148,.022,.56+.057*sin(j0*.47),m)
    for j,z in enumerate(GALLERY):
        # Individually weathered pilaster feet, ceiling lights and door closers.
        for x in doors:
            b(x,-WALL+.211,z+2.064,.244,.083,.059,'silver')
            b(x-.293,-WALL+.212,z+1.584,.171,.038,.151,'#877252')
            for k in (-1,1):b(x+k*.419,-WALL+.198,z+1.123,.025,.031,2.141,'#583833')
        for x in (14.291,27.624,36.853,46.325):
            b(x,-.863,z+3.387,.961,.153,.086,'silver')
            b(x,-.862,z+3.344,.875,.121,.024,'frost')
        for x in (8.86,12.015):
            # Handrail climbs towards the west stairwell landing.
            beam(f.pos(x,-.38,z+.801),f.pos(x,-1.99,z+1.901),.031,'brushed')
            for k in range(6):
                cyl(*f.pos(x,-.38-k*.322,z+.487+.219*k),.021,.719,'steel',7)
        for k in range(17):
            x=10.316+2.354*k
            if j or (12.28<x<28.93 or x>33.47):
                b(x,EDGE+.022,z+.318,.011,.014,1.599 if j else .862,'#B1B0A8')
        for x in (11.754,26.759,42.056,49.317):
            if j:
                b(x,EDGE+.042,z+.085,.162,.059,.086,'inset')
                b(x,EDGE+.111,z+.04,.177,.186,.021,'silver')
    b(centre,(EDGE-WALL)/2,H-.197,span,WALL+EDGE,.311,'stone')
    # The miter belongs below the return roof. Above the 20.096 m
    # shoulder it left the end of the main coping cut back by 0.55 m.
    # Seat the continuation on the corner and extend the stone through
    # the end of the upper parapet, including the original drip margin.
    low=H-.845
    b(centre,EDGE-.125,(low+RETURN_TOP)*.5,span,.313,RETURN_TOP-low,TILE)
    underside=H+.6775
    assert underside>RETURN_TOP
    box(*f.pos(centre,EDGE-.125,(RETURN_TOP+underside)*.5),span,.313,underside-RETURN_TOP,TILE,f.rot)
    box(*f.pos(centre,EDGE-.114,H+.714),span+.065,.349,.073,'stone',f.rot)
    for x in (STAIR+.096,f.L-.098):
        cyl(*f.pos(x,-.084,H*.5),.072,H,'rainPipe',10)
    for i in range(39):
        u=10.827+.985*i
        b(u,EDGE-.224,H+.917,.025,.024,.423,'brushed')
    b(29.532,EDGE-.224,H+1.107,37.695,.027,.034,'brushed')


def wing_base(pts,H):
    from buildings import Wall
    a,b,c,d,e,f=pts
    s=Wall(d,e)
    at=lambda x,y:s.pos(x,-y,0)[:2]
    # Open loggia in the first storey. Keep the west and east piers on their
    # original perimeter. The curved lights above are framed in separate pieces.
    slab(pts,-.154,FLOOR,'granite')
    slab([a,b,c,d,at(4.283,0),at(4.283,2.734),at(s.L-.62,2.734),at(s.L-.62,0),e,f],FLOOR-.013,3.914,TILE)
    slab(pts,3.91,H-.06,TILE)
    slab(pts,H-.06,H+.034,'terrace')
    # Roof setback toward the north-west corner.
    slab([a,b,c,(-297.345,142.376),(-293.899,142.328)],H+.031,RETURN_TOP,TILE)
    s.pane(9.024,-2.721,1.969,8.347,2.986,11,'silver','glass3',.81)
    s.block(8.645,-.347,2.096,.394,.421,3.921,TILE)
    for j in range(2):
        s.block(8.744,.22+j*.344,.207-j*.076,9.024+j*.259,.403,.224-j*.114,'stone')

def west_return(f,H):
    # The gallery turns the corner onto the west-facing wall of the lower wing.
    b=f.block
    for j in range(4):
        z=FLOOR+3.833*j
        f.pane(4.543,.02,z+1.788,2.333,1.801,3,'silver','glassSilver',.761)
        f.pane(1.672,.005,z+1.808,1.893,1.826,3,'steel','glass3',.771)
        if j==1:f.condenser(5.374,z+.658)
    f.pane(1.242,.07,H+1.871,1.128,1.483,2,GREY,GLASS,.724)
    b(1.402,.023,H+1.929,2.846,.124,4.263,TILE)
    for j in range(5):
        z=GALLERY[j]
        b(1.098,.186,z+.327,2.254,.396,1.61,TILE)
    cyl(*f.pos(f.L-.186,.131,H*.5),.059,H,'rainPipe',9)

def east_front(f,H):
    b=f.block
    cx=8.727
    # Above the square lights are two sectors of an elliptical fan separated by
    # a solid jamb. Individual mullions end at the measured curve of the head.
    for sign in (-1,1):
        x=cx+2.376*sign
        for z in (5.512,9.093):
            f.pane(x,.013,z,4.071,1.767,6,'silver',GLASS,.733)
            b(x,.136,z-.943,4.356,.351,.131,'stone')
            for k in (-1,1):b(x+k*1.975,.173,z,.076,.352,1.884,TILE)
        def arch(t):
            return (cx+sign*(.872+3.118*sin(t*1.487)),12.367+1.763*cos(t*1.487))
        for i in range(24):
            u,za=arch(i/24);v,zb=arch((i+1)/24)
            face([f.pos(u,.049,12.322),f.pos(v,.049,12.322),f.pos(v,.049,zb),f.pos(u,.049,za)][::sign],GLASS)
            bar(f.pos(u,.135,za),f.pos(v,.135,zb),.154,.119,'stone')
            if not i%3:b(u,.099,(za+12.322)/2,.061,.091,za-12.322,'#BEC4C2')
        b(cx+2.456*sign,.107,12.301,3.258,.205,.121,'stone')
        b(cx+.856*sign,.129,13.187,.147,.224,1.841,TILE)
    for word,z in [('做文明人',7.19),('写规范字',11.246),('说普通话',15.051)]:
        for i,c in enumerate(word):
            f.text(c,cx+(i-1.5)*1.884,.15,z,1.069,INK,.042)
    b(f.L/2,.085,H+.471,f.L+.256,.468,.122,'stone')
    f.condenser(4.078,5.126)
    for x in (3.874,12.581):
        b(x,.351,H+.694,.087,.156,.991,'metal')
        b(x,.48,H+1.165,.652,.368,.113,'dark')
        b(x,.485,H+1.11,.593,.33,.037,'frost')

