"""Sinuous trimmed hedges, cycad crowns and shaded lawns, in campus metres."""
from kit import *
from trees import tree,bush
from random import Random
from finishes import plain
from site_sections import MOTTO_XY,MEDIAN,XIN_BEDS,curve_points,ISLAND

def hedge(points,w,z0,h,rng,wine=True,dense=False):
    # Fold the crown over softly, then scatter individual shoots along this skin.
    samples=curve_points(points,19 if dense else 10)
    fine=Random(round(points[0][0]*2592+points[0][1]*107))
    path=[Vector((x,y,z0)) for x,y in samples]
    up=Vector((0,0,1))
    profile=[(-.42,.08),(-.498,.24),(-.52,.81),(-.465,.956),(-.37,.994),
             (0,1.022),(.37,.993),(.472,.947),(.514,.766),(.503,.271),(.435,.084)]
    pal=('#431D2A','#672838','#782832','#6B3F3E','#432C38') if wine else ('#486218','#6A8325','#98A737','#354C16','#676E28')
    if dense=='court':
        pal=(('#2D241C','#523033','#3C2828','#49392A','#47373E','#34252C','#5B4228') if wine else
             ('#44521E','#596918','#73822F','#3B4F23','#576322','#686C21'))
    elif dense:
        pal=('#542C36','#6D3241','#5E2530','#41292F','#843240','#783B41','#612836','#703039')
    shoots={c:([],[]) for c in pal}
    vs=[];fs=[];size=len(profile);u=rng.uniform
    for i,p in enumerate(path):
        along=path[min(i+1,len(path)-1)]-path[max(0,i-1)]
        side=up.cross(along).normalized()
        for j,(d,z) in enumerate(profile):
            k=len(vs)
            # Recess the support surface under the terminal shoots.
            off=.084 if dense else .021
            vs.append(p+side*(d*(w-2*off)+u(-.018,.018))+up*(z*(h-off)+u(-.022,.022)))
            if not j or not i:continue
            l=k-size
            fs.append((l-1,k-1,k,l))
            a,b,c,d=vs[l-1],vs[k-1],vs[l],vs[k]
            normal=((b-a).cross(c-a)).normalized()
            for it in range(round((a-b).length*(a-c).length*98)):
                mix=u(0,1);t=u(0,1)
                root=a.lerp(b,mix).lerp(c.lerp(d,mix),t)+normal*u(-.012,.039)
                phi=u(0,tau)
                for j2 in (0,1):
                    phi+=2.26
                    tip=(Vector((cos(phi),sin(phi),u(.05,.83)))+normal*.67)*u(.043,.104)
                    hand=Vector((-sin(phi),cos(phi),u(-.41,.4)))*u(.014,.035)
                    pts,faces=shoots[rng.choice(pal)]
                    n=len(pts);pts.extend((root,root+tip*.61-hand,root+tip,root+tip*.56+hand))
                    faces.append((n,n+1,n+2,n+3))
            if dense:
                # The leaves lie on a folded midrib and overlap the recessed
                # surface. Clusters vary in height along both faces.
                for _ in range(round((a-b).length*(a-c).length*(357 if dense=='court' else 621))):
                    m=fine.random();t=fine.random()
                    root=a.lerp(b,m).lerp(c.lerp(d,m),t)
                    lift=.047+.013*sin(6*root.x+3*root.y)+.019*cos(9*root.y)
                    phi=fine.uniform(0,tau)
                    axis=normal*.76+up*.24+Vector((cos(phi),sin(phi),.17))*.39
                    tip=root+axis*fine.uniform(.046,lift+.058)
                    for k in range(3):
                        phi+=2.131
                        origin=root.lerp(tip,.48+.21*k)
                        axis2=Vector((cos(phi),sin(phi),fine.uniform(-.3,.75)))
                        span=(axis2+normal*.852)*fine.uniform(.028,.065)
                        hand=axis2.cross(normal+up*.271).normalized()*fine.uniform(.011,.023)
                        mid=origin+span*.48
                        ridge=mid+normal*.006
                        vs2,fs2=shoots[fine.choice(pal)]
                        n=len(vs2)
                        vs2.extend((origin,mid-hand,origin+span,ridge,mid+hand))
                        fs2.extend(((n,n+1,n+2,n+3),(n,n+3,n+2,n+4)))
    # Open ends are apparent in the crescent beds (45_b) and both courts (30, 55).
    # Keep the end foliage deterministic without changing the planting seed.
    if dense=='court' or 16<points[0][0]<67:
        rr=Random(round(points[0][0]*1024+points[0][1]*413))
        for p,q in [(path[0],path[1]),(path[-1],path[-2])]:
            out=(p-q).normalized();across=out.cross(up)
            for i in range(round(w*h*628)):
                a=rr.uniform(-.49,.49);t=rr.uniform(.111,.981)
                if t>.93 and abs(a)>.416:continue
                c=p+across*(a*w)+up*(t*h)
                bulge=.031+.099*(1-4*a*a)*(1-2.41*(t-.57)**2)
                root=c+out*rr.uniform(-.017,bulge)
                for k in range(3):
                    phi=rr.uniform(0,tau)
                    edge=across*cos(phi)+up*sin(phi)
                    width=(across*sin(phi)-up*cos(phi))*rr.uniform(.011,.027)
                    tip=out*rr.uniform(.023,.069)+edge*rr.uniform(.035,.091)
                    pts,faces=shoots[rr.choice(pal)]
                    n=len(pts)
                    pts.extend((root,root+tip*.454-width,root+tip,root+tip*.581+width))
                    faces.append((n,n+1,n+2,n+3))
    fs.extend([tuple(range(size)),tuple(range(len(vs)-1,len(vs)-size-1,-1))])
    geo(vs,fs,'clippedLoropetalum' if wine else 'clippedBox',len(fs)-2)
    for col,(pts,faces) in shoots.items():
        if pts:geo(pts,faces,col)

def cycad(x,y,h,rng):
    # Compact basal rosette with erect young leaves, arching fronds above,
    # and a drooping lower whorl. V-fold each leaflet around its midrib.
    r=Random(rng.randrange(1<<29));u=r.uniform
    cyl(x,y,h*.313+.125,.174*h,h*.596,'#584331',13,.121*h)
    base=Vector((x,y,h*.576+.159));up=Vector((0,0,1))
    for j in range(54):
        t=j*2.39996
        radial=Vector((cos(t),sin(t),0));left=Vector((-sin(t),cos(t),0))
        q=base+radial*h*.124-up*(.069+.0079*j)*h
        p=q+radial*.048*h
        face([q-.048*h*left,p+up*.128*h,q+.049*h*left,p-up*.032*h],'#79613E')
    for j in range(48):
        t=j*2.39996+u(-.058,.058)
        d=Vector((cos(t),sin(t),0));left=Vector((-sin(t),cos(t),0))
        phase=(j+.15)/48
        span=(.54+.55*sin(phase*2.03))*u(.914,1.089)*h
        rise=(.893-1.216*phase)*h
        bend=(.154+.205*phase)*h
        def pt(v):return base+span*d*v+up*(rise*v+bend*sin(v*pi)-.082*phase)
        for k in range(9):beam(pt(k/9),pt((k+1)/9),(.011-.00081*k)*h,'#78813B',5)
        for i in range(31):
            s=.104+.888*i/31
            normal=(d*(-rise-pi*bend*cos(s*pi))+span*up).normalized()
            color=r.choice(['#355D21','#496724','#55792D','#597E27']) if phase<.34 else r.choice(['#1D411D','#425C25','#2F4B18','#344E1D'])
            for sign in (-1,1):
                a=pt(s)
                v=(sign*left+d*(.4+.22*s)+normal*(.35-.261*s))*h*(.043+.171*sin(s*pi)**.667)*u(.9,1.085)
                mid=a+v*.47
                edge=d*(.0175*h)
                spine=mid+normal*.013*h
                face([a,mid+edge,a+v,spine],color)
                face([a,spine,a+v,mid-edge],color)

def median():
    rng=Random(9124);u=rng.uniform
    group('修业大道｜弧线红花檵木与迎宾草坪','景观',{'依据':'全景 1_d 俯视及石前冠幅，沿绿岛曲线补植'})
    for points,w,h in MEDIAN:
        hedge(points,w,.091,h,rng)
        for endpoint in (points[0],points[-1]):
            bush(*endpoint,w*.61,h*1.052,.087,'red')
    # The line of the outer hedge leaves the west end open in the recent photo.
    hedge([(-147.6,55.31),(-139.3,55.98),(-123.94,56.45),(-112.41,57.02)],.58,.088,.514,rng,False)
    hedge([(-147.39,67.91),(-132.26,67.79),(-113.46,67.63),(-90,67.49),(-68.49,67.29)],.61,.091,.54,rng,False)
    for x,y,h in [(-149.7,62.6,1.32),(-152.12,59.03,.73),(-144.4,60.68,1.62),
                  (-141.37,61.83,1.41),(-133.3,62.6,1.48),(-128.1,63.9,1.22),
                  (-116.83,59.75,1.21),(-99.4,62,1.31),(-79.82,64.83,1.48)]:
        bush(x,y,h*.831,h,.095,'green')
    # Tegument of short grass around the stone, limited to the boundary polygon.
    from forecourt import inside
    for col in ['#556C17','#718625','#8F932D','#657D1A']:
        v=[];f=[]
        for i in range(3723):
            x=u(-157.91,-147.25);y=u(54.85,68.5)
            if not inside(x,y,ISLAND) or (abs(x-MOTTO_XY[0])<.984 and abs(y-MOTTO_XY[1])<2.226):continue
            t=u(0,tau)
            for j in range(3):
                t+=2.094
                a,b=cos(t),sin(t);n=len(v)
                v.extend([(x-.011*b,y+.011*a,.093),(x+.041*a,y+.041*b,u(.147,.205)),(x+.011*b,y-.011*a,.093)])
                f.append((n,n+1,n+2))
        geo(v,f,col)
    flush()

def zhixin():
    from site_sections import XIN_LAWN,LAWN_LEVEL as grade
    from forecourt import inside
    rng=Random(526);u=rng.uniform
    group('知新楼｜南侧草坪、香樟与沿路灯','景观',{'依据':'zhixin.jpg。树高、铺装与绿篱范围按窗间跨度估算'})
    # The two photographs show a long, open view behind the east-facing
    # memorial. Keep the centre free, with dense lateral crowns over the turf.
    for x,y,h,k in [(-39.43,46.13,15.04,'green'),(-46.62,50.11,12.65,'green'),(-27.19,43.53,13.98,'avenue'),
                    (-8.72,40.73,16.65,'avenue'),(-22.25,46.152,15.16,'round'),
                    (-14.06,44.08,16.8,'avenue'),(5.54,45.619,12.015,'courtPine'),
                    (5.143,74.827,20.623,'avenue'),(-.143,90.724,17.42,'round'),(-11.13,89.04,10.68,'green')]:
        z=grade if inside(x,y,XIN_LAWN) else .018
        if x==5.143:
            from site_beds import stone_frame
            stone_frame(x,y,5.435,3.915,0,.7975,.09,'edgeRose')
            stone_frame(x,y,5.496,3.988,.7975,.8685,.126,'curbRose')
            box(x,y,.44475,5.244,3.735,.8895,'soil')
            z=.889
        t=tree(x,y,h,k,z)
        if x<-20 and k=='round':
            t.scale.x*=1.096;t.scale.y*=1.082
        if x>-10 and y<80:t.scale.x*=1.092;t.scale.y*=1.053
        if x==5.143:t.scale.x*=1.272;t.scale.y*=1.159
    for x,y,h in [(9.676,88.61,12.501),(2.787,86.573,10.338),(-9.292,87.62,5.718),
                  (-13.712,89.531,7.721),(10.874,44.638,11.968),(11.119,50.732,14.364)]:
        t=tree(x,y,h,'courtPine' if x==10.874 else 'shaped' if h<11 else 'green',grade if inside(x,y,XIN_LAWN) else .019)
        if x==11.119:t.scale.x*=.826;t.scale.y*=.821
        if x<0:t.scale.x*=.624;t.scale.y*=.681
    # The near lawn and the kerb form the bottom quarter of the wide-angle
    # photo. Insert sparse blades, longer by the trunks than on the mown strip.
    grass=Random(2410)
    for i in range(7435):
        x=grass.uniform(-34.7,2.1);y=grass.uniform(47.79,65.89)
        q=grass.uniform(.027,.062)
        if hypot(x+21.5,y-49.45)<3.2:q*=1.53
        col=grass.choice(('#577222','#557122','#7B932B','#43611F','#788B21'))
        for j in range(4):
            a=grass.uniform(0,tau)
            p=Vector((x+grass.uniform(-.052,.052),y+grass.uniform(-.052,.052),grade-.002))
            d=Vector((cos(a),sin(a),0));s=Vector((-d.y,d.x,0))*.005
            tip=p+d*(.39*q)+Vector((0,0,q*grass.uniform(.59,1.16)))
            face([p+s,p-s,tip],col)
    from streetscape import leaf
    for j in range(520):
        x=u(-43.56,10.75);y=u(44.78,75.06)
        if x<-12.6 and x>-39 and y>52 and j%5:continue
        if inside(x,y,XIN_LAWN):leaf(x,y,grade+.002,u(0,tau),u(.053,.133),rng.choice(['#BD9C49','#998548','#B46F2B','#95722D']))
    # The slim post and the double head are visible beside the lawn rim.
    cyl(10.659,75.202,2.267,.055,3.998,'#BBBAB5',12)
    box(10.659,75.202,3.242,.193,.357,.373,'#A4A29E')
    box(10.779,75.202,4.245,.474,.051,.048,'metal')
    for k in (-1,1):
        bar((10.783,75.204,4.245),(10.684,75.204+.216*k,4.245),.066,.056,'brushed')
        box(10.678,75.201+.214*k,4.265,.258,.118,.106,'white',k*.75)
        sphere(10.784,75.201+.292*k,4.259,.034,.034,.037,'screen',10)
    for x in (-83.12,-39.91,-13.37,-6.07):
        y=84.85
        cyl(x,y,3.83,.079,7.64,'brushed',12,.045)
        cyl(x,y,.86,.137,1.72,'#195784',12)
        beam((x,y,6.54),(x-.15,y-1.22,7.24),.037,'silver')
        bar((x-.15,y-1.16,7.22),(x-.15,y-2.09,7.312),.23,.073,'frost')
        if x in (-39.91,-83.12):
            for side in (-1,1):
                box(x+side*.393,y,4.16,.638,.052,1.762,'lacquer')
                box(x+side*.393,y,5.09,.816,.056,.046,'brushed')
    group('知新楼｜球形黄杨、苏铁与两翼矮篱','景观')
    for x0,x1,y0,y1 in XIN_BEDS:
        box((x0+x1)/2,(y0+y1)/2,.041,x1-x0,y1-y0,.084,'xinTurf')
        hedge([(x0,y0+.49),((x0+x1)/2,y0+.27),(x1,y0+.41)],.815,.083,.646,rng,False)
        hedge([(x0+.16,y1-.337),(x1-.191,y1-.336)],.773,.083,.587,rng)
        n=round((x1-x0)/3.71)
        for i in range(n):
            x=x0+(i+.5)*(x1-x0)/n
            v=u(1.3,1.829)
            if i%2:cycad(x,y0+2.143,u(1.02,1.345),rng)
            else:bush(x,y0+2.381,v,v*.98,.072,'green')
            for j in range(2):
                b=x+(j-.5)*1.721
                cyl(b,y1-1.629,.493,.064,.846,'#5A4D32',8)
                bush(b,y1-1.629,u(.517,.781),u(.72,.897),.569,'green' if j else 'red')['枝托']='#5A4D32'
    flush()
