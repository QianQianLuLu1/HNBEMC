"""A small double-roofed pavilion and trackside garden from school VR scene 50."""
from kit import *
from trees import tree,bush
from site_sections import PAVILION,oval_geometry,bend_edge,near_history,HISTORY_BOUNDS
from random import Random
from forecourt import trim
from track_stations import PAVILION_PHASE,EAVE_SECTIONS
COL='弯道林荫与重檐亭'
def shelter():
    x,y=PAVILION
    n=6;step=tau/n;phase=PAVILION_PHASE
    red='#A12418';iron='#482D24';jade='#153E33';gold='#BC883B'
    def p(i,r,h):
        a=step*i+phase
        return Vector((x+r*cos(a),y+r*sin(a),h))
    group('六角亭｜青石基座、柱础与朱漆柱',COL,{'依据':'校方全景 50 左侧，亭形和位置估算，现状待核','位置参考_m':(x,y)})
    for r,z,h,m in [(2.91,.074,.168,'stoneCourse'),(2.70,.229,.16,'granite'),(2.49,.377,.143,'westPaver')]:
        slab([p(i,r,0).xy[:] for i in range(n)],z-h/2,z+h/2,m)
    for i in range(n):
        a=p(i,1.939,0);u,v=a.xy
        for z,r,h,m in [(.526,.246,.159,'stone'),(.64,.213,.082,'granite'),(.736,.172,.131,'stone'),
                        (2.196,.123,2.838,red),(3.61,.164,.214,red),(3.761,.171,.119,iron)]:
            cyl(u,v,z,r,h,m,18)
        for z,r,h,m in [(.865,.132,.047,'gold'),(3.328,.132,.051,'gold'),(3.528,.136,.042,iron)]:
            cyl(u,v,z,r,h,m,16)
        for z,w,h,m in [(3.347,.158,.231,red),(3.502,.225,.088,iron),(3.661,.325,.213,red)]:
            bar(p(i,1.939,z),p(i+1,1.939,z),w,h,m)
        for j in (-1,1):
            q0=p(i,1.939,3.081);q1=p(i+j,1.939,3.391)
            bar(q0,q0.lerp(q1,.273)+Vector((0,0,.187)),.091,.083,iron)
            # Stepped corbels spread under both sides of each hip rafter.
            for t in range(3):
                scale=.111+.048*t
                a=p(i,1.997+t*.101,3.617+t*.105)
                bar(a,a.lerp(p(i+j,2.056,a.z),scale),.123,.094,red)
        for t in range(3):
            a=p(i,1.94+t*.092,3.639+t*.112)
            bar(a,p(i,2.224+t*.272,a.z),.174,.139,red)
        bar(p(i,2.155,3.817),p(i,3.232,4.343),.147,.158,iron)
        if i==5:
            # Light rectangular panel on the south-east tie. The text on the
            # original panorama is unreadable and is intentionally left blank.
            for z,d,w,m in [(3.284,1.963,.462,iron),(3.284,2.056,.394,'#C3B698')]:
                a,b=p(i,d,z),p(i+1,d,z)
                bar(a.lerp(b,.22),a.lerp(b,.78),.087,w,m)
        for t in (.22,.5,.78):
            a=p(i,1.96,3.677).lerp(p(i+1,1.96,3.677),t)
            b=p(i,2.754,3.842).lerp(p(i+1,2.754,3.842),t)
            bar(a,b,.101,.128,red)
        if i in (0,3):continue
        for z,w,h,m in [(.911,.411,.11,iron),(1.01,.467,.065,'oak'),(1.335,.084,.079,iron)]:
            bar(p(i,1.933,z),p(i+1,1.933,z),w,h,m)
        for k in range(1,10):
            a=p(i,1.933,.443).lerp(p(i+1,1.933,.443),k/10)
            bar(a,a+Vector((0,0,.884)),.047,.041,'#623423')
    cyl(x,y,.708,.239,.512,'granite',12)
    cyl(x,y,1.032,.665,.127,'stone',32)
    for i in range(4):
        a=i*pi*.5+phase
        for z,r,h in ((.638,.156,.397),(.823,.223,.084)):
            cyl(x+1.07*cos(a),y+1.07*sin(a),z,r,h,'stone',12)
    trim('压边和木作倒角',.013)
    group('六角亭｜双重攒尖顶与绿琉璃瓦',COL)
    rng=Random(720)
    for tier,(ri,ro,z,rise,corner) in enumerate(EAVE_SECTIONS):
        for i in range(n):
            def roof(u,v,dz=0):
                r=ri+v*(ro-ri)
                h=z+rise*max(0,1-v)**1.82+corner*abs(2*u-1)**3*v**2.65+dz
                return tuple(p(i,r,h).lerp(p(i+1,r,h),u))
            # Splayed glazed tiles, curved ridge and a paired eave beam.
            count=28 if tier==0 else 20
            for k in range(count):
                u=k/count;w=(k+1)/count
                mat=rng.choice([jade,'#194438','#265445','#133E33'])
                for t in range(11):
                    v=t/11;s=(t+1)/11
                    face([roof(u,v),roof(u,s),roof(w,s),roof(w,v)],mat)
                    face([roof(w,v,-.157),roof(w,s,-.157),roof(u,s,-.157),roof(u,v,-.157)],iron)
                    beam(roof(u,v,.004),roof(u,s,.004),.031,'#296047',7)
                    if not t%2:
                        bar(roof(u,s,.007),roof(w,s,.007),.029,.019,jade)
                    if k%2==0:bar(roof(u,v,-.17),roof(u,s,-.17),.064,.081,red)
                for h,wid,depth,m in [(-.058,.109,.123,jade),(-.164,.099,.091,red),(-.217,.08,.035,iron)]:
                    bar(roof(u,1,h),roof(w,1,h),wid,depth,m)
                beam(roof(u,1.002),roof(u,1.024),.048,'#2B654B',9)
                drop=roof(u,1.026,-.031)
                sphere(*drop,.043,.043,.051,'#224136',7)
            for t in range(12):
                a=t/11;b=(t+1)/11
                def ridge(t):
                    return roof(0,min(1,t),.094+max(0,t-1)*1.97)
                beam(ridge(a),ridge(b),.077,jade,9)
            tip=roof(0,1,.329)
            sphere(*tip,.049,.049,.063,gold,9)
            if not tier:
                for z0,h,w,m in [(4.648,.116,.196,red),(4.772,.066,.137,gold),(5.506,.159,.198,red)]:
                    bar(p(i,1.36,z0),p(i+1,1.36,z0),w,h,m)
                col=p(i,1.36,5.057)
                cyl(*col,.084,1.102,red,12)
                bar(p(i,1.29,5.091),p(i+1,1.29,5.091),.072,.716,'#203528')
                for k in range(1,14):
                    mid=p(i,1.36,5.094).lerp(p(i+1,1.36,5.094),k/14)
                    bar(mid-Vector((0,0,.334)),mid+Vector((0,0,.334)),.026,.025,'#AC6730')
    for z,h,r,R,m in [(6.842,.21,.226,.12,jade),(7.015,.133,.109,.174,gold),(7.202,.332,.127,.01,iron)]:
        cyl(x,y,z,r,h,m,18,R)
    sphere(x,y,7.104,.136,.136,.115,gold,12)
    flush()

def grove(site):
    from mathutils import Matrix
    from finishes import course
    course('trackWalk','#87887E','#A5A393','#57544F',.61,.394,.009,False,.5)
    course('trackBorder','#383B36','#655F59','#312F2D',1.091,.294,.007,False,.5)
    group('北弯道｜石铺步道、路缘与双人石凳',COL,{'依据':'校方全景 50 及北弯道照片，估算铺装'})
    cx,cy,track_radius,straight,lane=oval_geometry(site['track']['points'])
    cy+=straight
    def v(a,d,z=.084):return (cx+(track_radius+d)*cos(a),cy+(track_radius+d)*sin(a),z)
    for i in range(190):
        a=i*pi/190;b=(i+1)*pi/190
        ra,rb=bend_edge(a),bend_edge(b)
        ab=[(1.04,1.04),(1.24,1.24),(ra-.17,rb-.17),(ra,rb)]
        for (a0,b0),(a1,b1),m in zip(ab,ab[1:],('trackBorder','trackWalk','trackBorder')):
            face([v(a,a0),v(a,a1),v(b,b1),v(b,b0)],m)
            bar(v(a,a0),v(b,b0),.027,.012,'joint')
        bar(v(a,1.06),v(a,ra-.02),.021,.011,'joint')
        bar(v(a,ra-.01,.056),v(b,rb-.01,.056),.096,.097,'curb')
    # 50_l shows pale granite on two narrow legs and a separated, slightly
    # inclined back. Keep the legs on the small paved bays, clear of the drain.
    seats=(.76,1.31,1.69,2.082,2.321,2.639)
    from finishes import plain
    plain('benchGranite','#89857C','#C7C5BB',2.16,147,.0026,.64)
    for a in seats:
        def seat(u,d,z):
            return Vector(v(a,d,z))+Vector((-sin(a),cos(a),0))*u
        for e,ht,d,depth,m in [(.793,.495,4.142,.512,'benchGranite'),(.763,.461,4.144,.473,'stoneCourse')]:
            bar(seat(-e,d,ht),seat(e,d,ht),depth,.039,m)
        # Independent rear panel with leaned uprights and a visible fixing at
        # either side. The seat height is measured from the paved pad.
        for t in (-1,1):
            u=t*.592
            bar(seat(u,3.954,.278),seat(u,4.343,.278),.089,.341,'benchGranite')
            bar(seat(u,3.965,.136),seat(u,4.361,.136),.109,.055,'stoneCourse')
            bar(seat(u,4.342,.496),seat(u,4.461,.907),.058,.056,'brushed')
            beam(seat(u,4.339,.786),seat(u,4.443,.786),.013,'brushed',10)
        # Two pairs of section corners along the sloped back.
        geo([seat(k,d,h) for k in (.759,-.759)
              for d,h in ((4.339,.675),(4.391,.675),(4.45,.951),(4.398,.951))],
             quads,'benchGranite')
    # Continuous border drain with individual transverse slots and a paver
    # cut-out beside the stone benches. The basin follows the track radius.
    for i in range(149):
        a=.21+i*.018;b=a+.018
        if near_history(*v((a+b)/2,3.636)[:2],.44):continue
        bar(v(a,3.558,.055),v(b,3.558,.055),.41,.068,'trackBorder')
        bar(v(a,3.753,.065),v(b,3.753,.065),.092,.101,'curb')
        for k in range(7):
            t=a+k*.018/7
            bar(v(t,3.393,.095),v(t,3.701,.095),.049,.019,'#474137')
    # A stone sill bridges the drain, meeting the curved curb and the
    # straight first riser without leaving a strip of soil across the approach.
    x0,y0,x1,_=HISTORY_BOUNDS
    for i in range(16):
        u=x0+i*(x1-x0)/16;w=u+(x1-x0)/16
        def edge(x):return cy+sqrt((track_radius+3.305)**2-(x-cx)**2)
        slab([(u+.003,edge(u)),(w-.003,edge(w)),(w-.003,y0+.12),(u+.003,y0+.12)],
             .032,.105,'trackBorder')
    for a in seats:
        for j in range(8):
            for k in range(3):
                s=a+(j-3.5)*.0088
                bar(v(s,3.82+k*.523,.054),v(s,4.322+k*.523,.054),.431,.114,'granite')
    # Footpaths from the pavilion's two open sides. Register the path
    # through the trees with the viewpoint opposite the first teaching block.
    def steps(points,w):
        for (x0,y0),(x1,y1) in zip(points,points[1:]):
            dx,dy=x1-x0,y1-y0
            n=max(1,round(hypot(dx,dy)/.658))
            for j in range(n):
                t=(j+.5)/n
                box(x0+t*dx,y0+t*dy,.038,w,.485,.085,'stepTops',atan2(dy,dx)-pi/2)
    steps([(-261.97,40.978),(-261.43,37.91),(-258.09,34.816),(-255.991,32.507)],1.217)
    steps([(-257.64,43.236),(-255.42,45.717),(-252.03,43.729),(-247.33,41.9),
           (-245.291,43.302),(-243.38,50.11),(-242.83,53.018),(-242.47,57.29)],1.211)
    # 50_b. Register the foot of the pole on the visible red plinth, entirely
    # beyond the outside running lane. Approximate joints, cable and cleat.
    group('北弯道｜分缝石材旗座与升降索',COL,{'依据':'全景 50_b 右缘。净空从第八道外线起算，材质与五金据照片推估。'})
    from track_stations import FLAG_STATION,FLAG_OFFSET,FLAG_LEVEL
    a=FLAG_STATION
    x,y,_=v(a,FLAG_OFFSET)
    def mount(u,d,z):
        return (x-u*sin(a)+d*cos(a),y+u*cos(a)+d*sin(a),z)
    plain('poleStone','#662117','#963825',1.284,147,.0026,.285)
    # Longitudinal joint is just to one side of the ferrule.
    box(*mount(.012,0,(FLAG_LEVEL+.04)*.5),.56,1.303,FLAG_LEVEL-.047,'#592B21',a)
    for i in (-1,1):
        for j in (-1,1):
            box(*mount(.012+i*.332,j*.142,FLAG_LEVEL-.018),.282,.662,.036,'poleStone',a)
        box(*mount(.012,i*.281,FLAG_LEVEL*.5+.023),.006,1.307,FLAG_LEVEL-.1,'poleStone',a)
        box(*mount(.012+i*.655,0,FLAG_LEVEL*.5+.023),.558,.012,FLAG_LEVEL-.1,'poleStone',a)
    cyl(x,y,FLAG_LEVEL+.008,.105,.018,'brushed',24)
    cyl(x,y,FLAG_LEVEL+.058,.086,.092,'brushed',24,.076)
    cyl(x,y,(10.39+FLAG_LEVEL)/2,.072,10.39-FLAG_LEVEL,'brushed',24,.039)
    sphere(x,y,10.427,.064,.064,.073,'gold',14)
    for n in (-1,1):
        beam(mount(-.101,.019*n,1.156),mount(-.083,.019*n,10.33),.0039,'#745743',6)
        beam(mount(-.111,0,1.103),mount(-.123,.011*n,1.103+n*.098),.009,'brushed',8)
        beam(mount(-.044,0,1.104+n*.035),mount(-.11,0,1.104+n*.035),.012,'brushed',8)
    beam(mount(-.082,0,10.319),mount(.031,0,10.319),.021,'brushed',8)
    beam(mount(-.111,0,1.108),mount(-.128,.013,.922),.004,'#745743',6)
    sphere(*mount(-.129,.013,.916),.009,.009,.013,'brushed')
    group('北弯道｜树下覆土与落叶',COL)
    rng=Random(516)
    # Ordered plantings keep the curved path and the pavilion entrance open.
    for i in range(23):
        a=(i+.5)*pi/23
        x,y,z=v(a,rng.uniform(5.66,6.94))
        if dist((x,y),PAVILION)<4.31 or abs(x+220)<4.4 or x<-270 or x>-176 or y>47.76:continue
        if -245<x<-242 and 42<y<45:x,y=-246.38,46.34
        h=rng.uniform(14.56,19.43)
        # 50_l sees the roof between two trunks. A regular planting at this
        # station projected at u=512 and hid the centre of the pavilion.
        if -251<x<-249 and 39<y<42:continue
        obj=tree(x,y,h,'avenue')
        factor=.995 if -259<x<-220 else 1.156
        obj.scale.x*=factor;obj.scale.y*=factor
        if i==13:
            from landscape import whitewash
            obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=whitewash()
        if 1.4<a<2.43:
            obj.rotation_euler=(Matrix.Rotation(.227,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    for x,y,h in [(-263.92,44.25,16),(-257.08,47.21,13.8),(-241.971,46.296,15.3),(-214.42,46.99,16.8),(-188,38.2,14.7),
                  (-199.11,43.28,15.67),(-265,36.2,13.89),(-269.61,23.41,14.45)]:
        obj=tree(x,y,h+2.194,'avenue')
        obj.scale.x*=1.047;obj.scale.y*=1.047
        if x==-241.971:
            # In 50_f the first tree east of the pavers leans to the right.
            obj.rotation_euler=(Matrix.Rotation(.217,3,'Y') @ Matrix.Rotation(.189,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    for j in range(138):
        a=(j+rng.random())*pi/138;d=rng.uniform(4.07,5.12)
        x,y,z=v(a,d)
        if any(abs(t-a)<.043 for t in seats) or dist((x,y),PAVILION)<3.28:continue
        if x<-270.3 or x>-176:continue
        radius,height=rng.uniform(.516,1.01),rng.uniform(.54,1.211)
        if not near_history(x,y,radius+.085):
            bush(x,y,radius,height,.018,'red' if j%9 in (1,2,3) else 'green')
    for x,y,h in [(-252.733,38.752,14.66),(-251.936,43.975,13.327),(-264.382,40.121,15.137),
                (-248.926,40.955,15.26),(-232.016,47.171,13.541),
                (-225.912,47.781,15.11),(-251.266,47.917,13.76)]:
        obj=tree(x,y,h,'avenue')
        obj.scale.x*=.849;obj.scale.y*=.88
        if x==-248.926:
            from landscape import whitewash
            obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=whitewash()
            obj.rotation_euler=(Matrix.Rotation(.416,3,'X') @ Matrix.Rotation(.283,3,'Y') @ obj.rotation_euler.to_matrix()).to_euler()
            obj.scale.x*=1.41;obj.scale.y*=1.34
        elif x in (-232.016,-225.912):
            # Sunlit crowns bend out of the grove over the edge of the oval.
            obj.rotation_euler=(Matrix.Rotation(.319,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    # Thin mineral mulch, leaf-filled drain and uneven pockets of grass.
    plain('groveSoil','#554331','#928369',1.86,63,.027,.94)
    for i in range(98):
        a=1.32+.012*i;b=a+.012
        face([v(a,3.822,.032),v(a,9.3,.032),v(b,9.3,.032),v(b,3.822,.032)],'groveSoil')
    from streetscape import leaf
    for i in range(1198):
        a=rng.uniform(1.234,2.587);d=rng.uniform(2.624,5.571)
        x,y,z=v(a,d)
        leaf(x,y,.04 if d>3.79 else (.112 if d>3.16 else .092),rng.uniform(0,tau),rng.uniform(.036,.093),rng.choice(['#AB873E','#B0984E','#77602F','#968135']))
    for x,y in [(-240.68,44.063),(-241.72,48.388),(-246.142,44.636),(-249.792,41.841),(-253.278,39.288),
                (-254.329,45.18),(-264.111,42.534),(-248.738,44.876),(-239.89,47.642),(-246.843,48.271)]:
        for i in range(6):
            a=tau*i/6
            bush(x+.748*cos(a),y+.748*sin(a),.961,rng.uniform(.757,1.286),.037,'green' if i!=2 else 'red')
    # Higher shrub line around the garden edge of the pavilion. Leave the
    # two open sides and the through path free of hedge stems.
    for x,y,shrub_radius in [(-253.94,43.038,1.341),(-254.982,43.097,1.23),(-253.831,42.21,1.14),
                  (-256.27,40.065,.85),(-250.03,41.28,.91),(-248.13,43.5,.89)]:
        bush(x,y,shrub_radius,rng.uniform(1.065,1.592),.032,'green')
    for i in range(354):
        a=rng.uniform(1.691,2.397)
        if any(abs(a-t)<.04 for t in seats):continue
        p=Vector(v(a,rng.uniform(3.868,4.681),.031))
        for j in range(11):
            t=rng.uniform(0,tau)
            side=Vector((-sin(t),cos(t),0))*.01
            blade=Vector((cos(t),sin(t),0))*rng.uniform(.042,.143)
            mid=p+blade*.48+Vector((0,0,rng.uniform(.048,.138)))
            tip=p+blade+Vector((0,0,rng.uniform(.028,.094)))
            geo([p-side,p+side,mid+side,mid-side,tip],[(0,1,2,3),(3,2,4)],rng.choice(('#6D753C','#A18954','#434E29')))
    flush()
def build(site):
    shelter()
    grove(site)
