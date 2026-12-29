"""Hardscape, landscape and public art from the East Lake campus photo atlas."""
import json
from kit import *
from random import Random
from east import between,bench,annulus,block,linepath
D=json.loads((ROOT/'data/detail_site.json').read_text('utf8'))
KAI=None
def brush(text,x,y,z,height,mat,angle=0,depth=.023):
    global KAI
    obj=label(text,x,y,z,height,mat,angle,depth)
    if not KAI:
        for n in ('STKAITI.TTF','simkai.ttf','kaiu.ttf'):
            p=Path('C:/Windows/Fonts')/n
            if p.is_file():
                KAI=bpy.data.fonts.load(str(p));KAI.pack();break
    if KAI:obj.data.font=KAI
    obj.data.bevel_depth=.003;obj.data.bevel_resolution=2
    obj.data.resolution_u=8
    return obj

def arc_block(cx,cy,a,b,inner,outer,lo,hi,m,n=24):
    t=between(a,b,n)
    pts=[(cx+outer*cos(u),cy+outer*sin(u)) for u in t]
    pts.extend((cx+inner*cos(u),cy+inner*sin(u)) for u in reversed(t))
    slab(pts,lo,hi,m)
def trim(name,amount=.016,angle=.68):
    ob=flush()
    if not ob:return
    m=ob.modifiers.new(name,'BEVEL')
    m.width=amount;m.segments=2;m.limit_method='ANGLE';m.angle_limit=angle
    m.use_clamp_overlap=True;m.harden_normals=True
    return ob

def inside(x,y,pts):
    return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]
               for a,b in zip(pts,pts[1:]+pts[:1]))%2

def infill(poly,h,rng,m):
    # A clipped hedge has little vertical relief, but the straggling shoots
    # and darker leaves at its sides are conspicuous in the approach view.
    ramp={
        'wine':('#522D20','#734332','#814B35','#A85A3B'),
        'boxLeaf':('#4F5B17','#666E22','#8B8A30','#A49B43'),
        'borderLeaf':('#394B12','#556814','#777F21','#9C962B'),
        'chartreuse':('#62731B','#8D9323','#A8A52C','#BEAD35')
    }[m]
    pts=poly['points'];holes=poly.get('holes',[])
    x0,y0=map(min,zip(*pts)); x1,y1=map(max,zip(*pts))
    parts=[([],[]) for colour in ramp]
    def leaf(x,y,z,dx,dy,dz,tone):
        v,f=parts[tone];i=len(v)
        v.extend(((x,y,z),(x+.455*dx-.302*dy,y+.455*dy+.302*dx,z+.42*dz+.013),
                  (x+dx,y+dy,z+dz),(x+.535*dx+.318*dy,y+.535*dy-.318*dx,z+.68*dz-.008)))
        f.append((i,i+1,i+2,i+3))
    freq=7.093 if x1>185 else 5.84
    for j in range(ceil((y1-y0)*freq)):
        for k in range(ceil((x1-x0)*freq)):
            x=x0+(k+rng.random())/freq;y=y0+(j+rng.random())/freq
            if not inside(x,y,pts) or any(inside(x,y,q) for q in holes):continue
            # A broad warm crown and shorter brown patches at the near fork.
            patch=sin(.862*x+2.42*sin(.55*y))*.5+cos(1.39*y+sin(x*1.09))*.29+.22*sin(4.46*x+.91*y)
            vol=(max(0,1-((x-238.11)/5.92)**2-((y-61.65)/4.41)**2) if m=='boxLeaf' else 0)
            z=h+rng.uniform(-.022,.043)+.061*patch+.129*vol
            a=rng.uniform(0,tau)
            light=.31*patch+rng.uniform(-.8,.81)+.23*vol
            for i in range(4):
                u=a+i*1.571+rng.uniform(-.24,.24)
                r=rng.uniform(.061,.122)
                tone=max(0,min(3,round(1.39+light+rng.uniform(-1.03,1.03))))
                leaf(x,y,z-.021,cos(u)*r,sin(u)*r,rng.uniform(.033,.134),tone)
            if z>h+.031:
                leaf(x,y,h-.013,.014*cos(a),.014*sin(a),z-h+.039,0)
    # Soft transitions on all visible outer and inner faces.
    for ring in [pts,*holes]:
        for (x0,y0),(x1,y1) in zip(ring,ring[1:]+ring[:1]):
            n=ceil(hypot(x1-x0,y1-y0)*17)
            for i in range(n):
                t=(i+rng.random())/n
                x=x0+t*(x1-x0);y=y0+t*(y1-y0);a=rng.random()*tau
                z=rng.uniform(.131,h-.025)
                for j in range(2):
                    r=rng.uniform(.049,.096)*(-1 if j else 1)
                    leaf(x,y,z,r*cos(a),r*sin(a),rng.uniform(.045,.126),rng.randrange(3))
    for (v,f),col in zip(parts,ramp):
        if f:geo(v,f,col)

def square():
    group('图书馆东广场｜花岗石铺装、嵌石和排水带','景观')
    from site_sections import GATE_X,GATE_FLOOR
    block(118.75,GATE_X,30,94,.0,GATE_FLOOR,'pave')
    for material,regions in D['gate_paving'].items():
        for area in regions:
            slab(area['points'],.0,GATE_FLOOR,material,area['holes'])
    for sign in (-1,1):
        for i,d in enumerate([11.98,12.52,13.14,28.5,29.43]):
            box((GATE_X+118.95)*.5,62+sign*d,.083,GATE_X-118.95,.225 if i!=1 else .108,.006,'inlay')
        for x in range(129,274,8):
            box(x,62+sign*21.5,.085,.145,15.72,.007,'inlay')
            for y in (62+sign*12.57,62+sign*17):
                box(x,y,.088,.47,.42,.008,'metal')
                for j in range(8):box(x-.192+j*.055,y,.094,.024,.39,.006,'dark')
        for x in range(134,275,8):
            yy=62+sign*15.38
            box(x,yy,.836,.164,.177,1.536,'brushed')
            box(x,yy,1.871,.16,.17,.535,'frost')
            box(x,yy,2.16,.185,.201,.059,'brushed')
            for i in (-1,1):box(x,yy+i*.084,1.875,.174,.011,.557,'silver')
        for x in range(138,280,24):
            y=62+sign*25
            bench(x,y)
            cyl(x+2.6,y,.69,.26,1.18,'metal')
            cyl(x+2.6,y,1.3,.29,.076,'silver')
            cyl(x+2.6,y,1.34,.185,.017,'screen')
    group('图书馆东广场｜石砌圆树池与双臂灯','景观')
    leaves=Random(84157)
    for (x,y) in D['trees']:
        cyl(x,y,.186,1.38,.213,'curb',24)
        cyl(x,y,.324,1.485,.121,'stone',32)
        cyl(x,y,.385,1.234,.043,'soil',32)
        for j in range(8):
            a=tau*j/8
            box(x+1.34*cos(a),y+1.34*sin(a),.39,.25,.012,.014,'inlay',a)
        for j in range(172):
            theta=leaves.uniform(0,tau);r=leaves.uniform(.05,1.198)
            p=Vector((x+r*cos(theta),y+r*sin(theta),leaves.uniform(.406,.417)))
            phi=leaves.uniform(0,tau);l=leaves.uniform(.047,.139)
            d=Vector((cos(phi),sin(phi),leaves.uniform(-.033,.184)))*l
            f=Vector((-sin(phi),cos(phi),.024))*l
            m=leaves.choice(['#C69335','#DEAC39','#D5A551','#A9783E','#E1BB6A'])
            face([p,p+d*.635-f*.455,p+d*.93-f*.238,p+d*.866],m)
            face([p,p+d*.866,p+d*.957+f*.206,p+d*.659+f*.436],m)
    for x in range(136,273,16):
        for sign in (-1,1):
            y=62+sign*30.84
            cyl(x,y,.43,.155,.703,'silver')
            cyl(x,y,3.98,.076,7.79,'silver',10,.047)
            for k in (-1,1):
                beam((x,y,6.83),(x+1.31*k,y,7.6),.041,'silver')
                box(x+1.46*k,y,7.63,.754,.24,.085,'white')
            if x%32==8:
                box(x,y-sign*.455,4.69,.078,.83,1.98,'#367F9A')
                for j,c in enumerate('修德' if sign<0 else '精业'):
                    label(c,x+.062,y-sign*.455,5.02-j*.65,.395,'white',pi/2,.008)
    # The steps align with the end of the walks; the low planting maintains sight lines.
    group('图书馆东广场｜双折线步道与分色绿篱','景观',{'依据':'library_east.jpg，透视反投影后按广场轴线拟合'})
    bed=D['outline']
    slab(bed['points'],.08,.116,'soil')
    rng=Random(1374)
    planting=[]
    for key,h in [('rosePave',.134),('borderLeaf',.436),('wine',.408),('chartreuse',.389),('boxLeaf',.336),('soil',.123)]:
        for poly in D['patches'][key]:
            slab(poly['points'],.116,h,key,poly['holes'])
            if h>.2:planting.append((poly,h,key))
    for x,y in D['bins']:
        box(x,y,.652,.52,.51,.952,'oak')
        box(x,y,1.15,.56,.53,.085,'brushed')
        box(x,y,1.196,.372,.345,.02,'dark')
        for k in (-1,1):box(x,y+k*.22,1.212,.53,.063,.185,'brushed')
    for x,y in D['lights']:
        for t in (-1,1):box(x,y+.19*t,.274,.069,.04,.36,'steel')
        box(x,y,.155,.295,.627,.086,'#423B32')
        box(x,y,.559,.21,.588,.458,'steel')
        box(x+.118,y,.56,.04,.501,.382,'frost')
    for y in (55.2,68.8):
        box(141.3,y,.23,8.5,8.88,.30,'wine')
        planting.append(({'points':[[137.05,y-4.44],[145.55,y-4.44],[145.55,y+4.44],[137.05,y+4.44]]},.38,'wine'))
    trim('花池压边',.005)
    for key in ('wine','boxLeaf','borderLeaf','chartreuse'):
        group('东广场｜'+dict(wine='红叶带',boxLeaf='中央灌木',borderLeaf='修剪边篱',chartreuse='金叶带')[key]+'枝叶','景观')
        for poly,h,m in planting:
            if m==key:infill(poly,h,rng,m)
    west_square()

def west_square():
    from site_sections import (LIB_AXIS as cy,WEST_TOPIARY,WEST_BED,WEST_PANELS,
        WEST_GRID,WEST_TREAD,POOL_CHORD,POOL_TIP,POOL_RADIUS)
    from finishes import plain,course
    from site_sections import (WEST_STRIP_X,WEST_STRIP_PITCH,WEST_STRIP_WIDTH,
        WEST_STRIP_INNER,WEST_STRIP_OUTER)
    from ornamental import hedge
    import west_library
    group('图书馆西广场｜中轴拼花与深灰条石','景观',{'依据':'校方全景 45_r、45_b、45_f 与楼前图集。按上下两色对角拼石重排。'})
    course('peachCourt','#C8A882','#E3C49E','#958569',.223,.355,.005,False,.5)
    plain('stonePanel','#99959B','#DCD9DE',2.661,82,.014,.61)
    plain('oliveGranite','#283B37','#77837B',3.26,32,.01,.612)
    plain('sandGranite','#AC7846','#F3E1B7',3.48,41,.01,.609)
    plain('slateStrips','#333D4B','#747D86',.96,78,.009,.56)
    # The slab is pierced around the recessed basin, with the warmer brick
    # terrace continuing behind both rows of shaped trees.
    slab([(23,44),(68.59,44),(68.59,80),(23,80)],.01,.102,'peachCourt',[D['pool']['points']])
    block(37.064,WEST_TREAD,cy-7.421,cy+7.421,.102,.113,'stonePanel')
    for i in range(22):
        x=37.41+i*.974
        if x>WEST_TREAD:break
        box(x,cy,.114,.006,14.82,.002,'#92897F')
    for j in range(-10,11):
        box(47.8,cy+j*.687,.114,21.428,.006,.002,'#92897F')
    # Core four wedges, with an inset stone band around each motif. Offset
    # half a panel in the flanks to carry the zigzag between squares.
    def triangle(a,b,c,m,z=.116):
        pts=[(*p,z)for p in (a,b,c)]
        if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):pts.reverse()
        face(pts,m)
    for x,w in WEST_PANELS:
        h=w*.4485
        for s in (-1,1):
            triangle((x-h,cy+s*h),(x+h,cy+s*h),(x,cy),'sandGranite')
            triangle((x+s*h,cy-h),(x+s*h,cy+h),(x,cy),'oliveGranite')
            a,b=cy+s*(w*.5+.047),cy+s*w*.985
            triangle((x-w*.5,a),(x+w*.5,a),(x,b),'oliveGranite')
            for n in (-1,1):
                bar((x+n*w*.5,a,.118),(x,b,.118),.008,.002,'joint')
        box(x,cy,.118,.009,2*h,.002,'#9A8E7A')
        box(x,cy,.118,2*h,.008,.002,'#9A8E7A')
        for s in (-1,1):
            box(x+s*.5*h,cy,.118,.005,2*h,.002,'#A4917E')
    for side in (-1,1):
        # Transverse bands measured from 45_f and mirrored to the opposite
        # flank. A separate narrow strip follows the crescent planting bed.
        box(38.224,cy+side*2.431,.116,.595,4.283,.004,'slateStrips')
        for j in range(10):
            x=WEST_STRIP_X+j*WEST_STRIP_PITCH
            y0=WEST_STRIP_INNER
            y1=WEST_STRIP_OUTER
            w=WEST_STRIP_WIDTH
            box(x,cy+side*(y0+y1)*.5,.116,w,y1-y0,.004,'slateStrips')
            for t in range(1,5):
                box(x,cy+side*(y0+(y1-y0)*t/5),.119,w,.007,.002,'joint')
            for t in (0,2,4):
                y=y0+(y1-y0)*(t+.34)/5
                if (j+t)%4==1:continue
                for shift in (-.043,.012):
                    bar((x-w/2,cy+side*(y+shift),.119),(x+w/2,cy+side*(y+.122+shift),.119),.014,.0018,'#919393')
        # Diagonal stone joints follow the central panel grid, terminating
        # on the band instead of passing through the pool curb.
        for j in range(18):
            x=37.893+j*1.137
            for k in range(3):
                a=cy+side*(.058+k*.988);b=a+.988*side
                for s in (-1,1):
                    bar((x-.568*s,a,.1195),(x+.568*s,b,.1195),.005,.0013,'#7D7774')
        y=cy+side*6.755
        box(47.8,y,.118,21.464,.715,.105,'westPaver')
        for j in range(33):box(37.34+j*.651,y,.171,.012,.716,.004,'joint')
    west_library.pool(D['pool']['points'])
    group('图书馆西广场｜池缘草缝、花台和树池压边','景观')
    w,d=WEST_BED
    for x,y in WEST_TOPIARY:
        box(x,y,.185,w,d,.176,'coolStone')
        box(x,y,.126,w+.088,d+.088,.064,'stoneCourse')
        for side in (-1,1):
            box(x,y+side*(d*.5-.061),.289,w+.04,.171,.052,'westPaver')
            box(x+side*(w*.5-.061),y,.289,.161,d-.287,.052,'westPaver')
            for j in range(-3,4):
                box(x+j*.906,y+side*(d*.5-.061),.316,.009,.172,.003,'joint')
        box(x,y,.276,w-.276,d-.269,.039,'soil')
        for s in (-1,1):
            for i in range(7):box(x+(i-3)*.954,y+s*(d*.5-.072),.232,.007,.166,.113,'joint')
    # Crescent beds follow the curved coping with a small planted joint.
    x0=POOL_TIP-POOL_RADIUS
    for s in (-1,1):
        a,b=.267,1.093
        def edge(t,r):return (x0+r*cos(t),cy+s*r*sin(t))
        arc_block(x0,cy,min(s*a,s*b),max(s*a,s*b),POOL_RADIUS+.268,POOL_RADIUS+2.676,.098,.187,'coolStone',40)
        arc_block(x0,cy,min(s*(a+.006),s*(b-.006)),max(s*(a+.006),s*(b-.006)),POOL_RADIUS+.375,POOL_RADIUS+2.581,.182,.213,'soil',40)
    trim('花台磨边',.009)
    rng=Random(32211)
    group('图书馆西广场｜弧池边黄杨和红花檵木','景观')
    for x,y in WEST_TOPIARY:
        for k in (-1,1):
            edge=y+k*(d/2-.605)
            hedge([(x-w/2+.235,edge),(x,edge),(x+w/2-.235,edge)],.985,.278,.769,rng)
            u=x+k*(w/2-.599)
            hedge([(u,y-1.19),(u,y),(u,y+1.19)],.935,.278,.777,rng)
    for s in (-1,1):
        def edge(t,r):return (x0+r*cos(t),cy+s*r*sin(t))
        for j in (0,1):
            r=POOL_RADIUS+.989+1.012*j
            hedge([edge(t,r) for t in between(.274,1.081,10)],1.187,.204,.722,rng,False)
    for s in (-1,1):
        # Grass rooted along the drain seam between bed and paving.
        for i in range(189):
            t=.269+.824*rng.random()
            px,py=edge(t,POOL_RADIUS+rng.uniform(2.635,2.798))
            for j in range(6):
                a=t+j*2.397
                dr=rng.uniform(.043,.170)
                q=Vector((px,py,.108))
                v=Vector((cos(a),sin(a),0))*dr
                h=Vector((0,0,rng.uniform(.072,.218)))
                w0=Vector((-sin(a),cos(a),0))*.009
                geo([q-w0,q+w0,q+.47*v+h*.81+w0,q+.47*v+h*.81-w0,q+v+h*.53],
                    [(0,1,2,3),(3,2,4)],rng.choice(['#697338','#7B833A','#717634','#5E7336']))
    for c in ('#546327','#70752F','#69682B','#444D21'):
        vs=[];fs=[]
        for i in range(486):
            a=rng.uniform(-1.125,1.125)
            u,v=edge(a,POOL_RADIUS+rng.uniform(.211,.359));h=rng.uniform(.055,.249)
            for j in range(5):
                theta=j*2.4+a
                dx=cos(theta);dy=sin(theta);k=len(vs)
                vs.extend([(u-.006*dy,v+.006*dx,.098),(u+.006*dy,v-.006*dx,.098),
                    (u+dx*h*.651,v+dy*h*.651,.101+h*.76),(u+dx*h*.358,v+dy*h*.358,.102+h*.57)])
                fs.append((k,k+1,k+2,k+3))
        geo(vs,fs,c)
    flush()

def entrance():
    import gate_garden
    from site_sections import BED_RADII
    inner,outer=BED_RADII
    gate_garden.stone()
    cx,cy=313,62
    group('东门｜分段花岗岩花池与环形踏步','重点建筑',{'依据':'校方东门图集 2026年3月，斜切石框根据正面照片估算'})
    cyl(cx,cy,.233,outer-.32,.307,'yellowStone',128)
    cyl(cx,cy,.39,outer-.24,.122,'travertine',128)
    cyl(cx,cy,.59,inner+.28,.334,'yellowStone',128)
    cyl(cx,cy,.78,inner+.41,.116,'travertine',128)
    cyl(cx,cy,.836,inner+.083,.061,'roundelTurf',160)
    for j in range(8):
        a=(j+.5)*tau/8
        arc_block(cx,cy,a-.293,a+.293,inner,outer,.075,1.012,'yellowStone')
        arc_block(cx,cy,a-.30,a+.3,inner-.06,outer+.05,.99,1.077,'travertine')
        arc_block(cx,cy,a-.266,a+.266,inner+.17,outer-.18,1.076,1.105,'soil')
        for k in range(3):
            u=a+(k-1)*.155
            bar((cx+(inner+.02)*cos(u),cy+(inner+.02)*sin(u),1.075),(cx+(outer+.03)*cos(u),cy+(outer+.03)*sin(u),1.075),.009,.007,'joint')
    trim('石框与压顶磨边',.018)
    group('东门｜校名石、灯槽和花境','重点建筑')
    import entry_detail
    entry_detail.rough_stone(cx,cy)
    name=brush('湖南生物机电职业技术学院',cx+1.177,cy,2.054,1.011,'gateCharacters',pi/2,.0125)
    name.rotation_euler.x=pi/2-.043
    name.data.space_character=1.045
    import identity
    identity.east_title(name)
    flush()
    entry_detail.coping(cx,cy)
    gate_garden.hedging(cx,cy)
    gate_garden.verge(cx,cy)

def sculpture():
    # Folded satin steel ribbon with a narrow return, visible both edge-on and face-on.
    group('图书馆东广场｜银色飘带雕塑与题名台座','景观',{'依据':'library_east、inscription 交叉比对，背面曲率为视觉估计'})
    for i in range(4):
        box(170.2,62,.174+i*.151,31.27-i*.83,23.45-i*.68,.156,'stone' if i<3 else 'granite')
    for x in (156.46,183.95):
        box(x,62,.726,.17,20.55,.036,'inlay')
    for y in (51.76,72.24):box(170.2,y,.726,27.68,.124,.039,'inlay')
    box(170.5,62,.853,3.03,3.15,.289,'stone')
    box(170.5,62,1.491,2.72,2.91,1.046,'granite')
    box(170.5,62,2.091,2.97,3.047,.158,'cream')
    cyl(170.5,62,2.236,.676,.185,'brushed',40)
    spine=[(.38,-.27,3.87,.034),(.52,-.14,3.39,.14),(.51,.2,2.99,.26),(.19,.69,3.017,.359),
            (-.13,.785,3.55,.359),(-.22,.5,4.313,.339),(-.195,-.32,5.074,.365),(-.091,-.853,5.886,.402),
            (.217,-.73,6.792,.394),(.537,-.185,7.456,.32),(.654,.365,7.402,.21),(.42,.571,6.907,.119),(.44,.312,6.71,.022)]
    pts=[Vector((170.5+x,62-y,z,w)) for x,y,z,w in spine]
    pts=[pts[0]]+pts+[pts[-1]];path=[]
    for j in range(len(spine)-1):
        a,b,c,d=pts[j:j+4]
        for k in range(12):
            u=k/12
            path.append((2*b+u*(-a+c)+(u*u)*(2*a-5*b+4*c-d)+(u**3)*(-a+3*b-3*c+d))*.5)
    path.append(pts[-1])
    vs=[];fs=[];n=14
    for j,p in enumerate(path):
        v=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).to_3d().normalized()
        e=v.cross(Vector((1,0,0))).normalized();f=v.cross(e)
        spin=1.12*sin(2*tau*j/len(path))
        for k in range(n):
            a=k*tau/n
            u=cos(a)*cos(spin)-.44*sin(a)*sin(spin);w=cos(a)*sin(spin)+.44*sin(a)*cos(spin)
            vs.append(tuple(p.to_3d()+p.w*(e*(1.29*u)+f*w)))
            if j:
                i=(j-1)*n
                fs.append((i+k,i+(k+1)%n,i+n+(k+1)%n,i+n+k))
    factor=(7.014-2.261)/(max(z for x,y,z in vs)-2.261)
    def level(z):return 2.261+factor*(z-2.261)
    vs=[(x,y,level(z)) for x,y,z in vs]
    geo(vs,fs+[tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))],'reflector',len(fs))
    beam((170.5,61.851,2.275),(170.66,61.53,level(2.97)),.194,'reflector',24)
    # Four subtly curved, turned leaves. Each has its own folded edge.
    for k in (-1,1):
        for j in range(4):
            def page(t):
                return (170.576+.081*t,62+k*t*(1.263-j*.106),
                        level(5.964+j*.058+.105*sin(t*pi)-.192*t*t-.025*t*j))
            for q in range(11):
                bar(page(q/11),page((q+1)/11),.738-.012*j,.044,'reflector')
    for x in (160.2,180.2):
        for y in (52.8,71.2):
            cyl(x,y,.727,.193,.05,'steel')
            cyl(x,y,.754,.138,.014,'frost')
    flush()
