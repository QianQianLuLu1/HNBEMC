"""Detailed planted spaces in front of the old teaching blocks."""
from kit import *
from trees import tree,bush
from forecourt import brush,arc_block
from random import Random
from furniture import car
from site_sections import ISLAND,GARDEN_RINGS
from finishes import plain
def ring(x,y,inner,outer,lo,hi,m,rng,k=1.):
    # Rounded, lightly crowned profiles. The dark core is just behind a skin
    # of individual leaves, not a row of identical shrubs on the outside.
    profiles=[(outer-.11,lo),(outer-.022,lo+.062),(outer,hi-.148),
              (outer-.076,hi-.046),(outer-.18,hi-.023),((outer+inner)/2,hi+.015),
              (inner+.18,hi-.033),(inner+.054,hi-.075),(inner,hi-.193),(inner+.036,lo+.056),(inner+.132,lo)]
    def skin(a,r,h):
        r+=.018*sin(11*a+h*4)+.013*cos(17*a)+.008*sin(39*a)
        return (x+r*cos(a),y+k*r*sin(a),h+.012*sin(12*a+r))
    pts=[skin(tau*k/170,r,h)for r,h in profiles for k in range(170)]
    f=[]
    for i in range(len(profiles)-1):
        for j in range(170):
            a=i*170+j;b=i*170+(j+1)%170
            f.append((a,b,b+170,a+170))
    geo(pts,f,'clippedBox',len(f))
    clusters={k:([],[]) for k in ('#537117','#405419','#718D13','#3C4C11','#7D8621')}
    for (r0,z0),(r1,z1) in zip(profiles,profiles[1:]):
        d=hypot(r1-r0,z1-z0)
        for i in range(round(pi*(r0+r1)*d*317)):
            a=rng.uniform(0,tau);t=rng.random()
            r=r0+(r1-r0)*t;z=z0+(z1-z0)*t
            p=Vector(skin(a,r,z))
            tangent=Vector((-sin(a),k*cos(a),0)).normalized()
            bitangent=Vector((cos(a)*(r1-r0),k*sin(a)*(r1-r0),z1-z0)).normalized()
            normal=tangent.cross(bitangent).normalized()
            t=rng.uniform(0,tau)
            u=(cos(t)*tangent+sin(t)*bitangent)*rng.uniform(.018,.041)
            v=normal.cross(u)*rng.uniform(.43,.67)
            p+=normal*rng.uniform(-.005,.019)
            verts,faces=clusters[rng.choice(tuple(clusters))]
            n=len(verts)
            tip=p+u+normal*rng.uniform(.005,.033)
            verts.extend((p-u,p-v,tip,p+v,p+normal*.009))
            faces.extend(((n,n+1,n+2,n+4),(n,n+4,n+2,n+3)))
    for mat,(verts,faces) in clusters.items():geo(verts,faces,mat)

def guang_span():
    from plaza_stations import COURT_SPAN,court_wire
    group('致广楼｜庭院上方三道架空线与两端杆件','校园设施',
          {'依据':'旧全景 55_b 的横担、55_f 和校方近照上缘的三条架空线。西杆按道路外侧布置，东端受树冠遮挡，端点、垂度和杆高均推估。仅作景观参考。'})
    plain('guangPole','#545550','#B4B1A3',1.593,113,.004,.858)
    cable='#292C2F'
    for j,(x,y,h) in enumerate(COURT_SPAN):
        head=h+.691
        cyl(x,y,(head-.07)/2,.192,head+.07,'guangPole',16,.105)
        cyl(x,y,.11,.245,.29,'gateBase',16)
        a,b=(Vector(court_wire(j,s)) for s in (-1,1))
        d=(b-a).normalized()
        for k in (-1,1):
            m=Vector((x,y,h-.919))
            beam(m,m+d*(k*.644)+Vector((0,0,.65)),.024,'metal',6)
        bar(a-d*.174-Vector((0,0,.264)),b+d*.174-Vector((0,0,.264)),.104,.101,'metal')
        cyl(x,y,h-.264,.141,.132,'metal',12)
        for s in (-1,0,1):
            u,v,w=court_wire(j,s)
            cyl(u,v,w-.139,.034,.272,'metal',8)
            for z in (.043,.094,.145):cyl(u,v,w-z,.076,.035,'#364443',12,.039)
            cyl(u,v,w-.014,.048,.068,'metal',8)
    for side in (-1,0,1):
        for i in range(56):
            beam(court_wire(i/56,side),court_wire((i+1)/56,side),.0114,cable,6)
    flush()

def guang_stone():
    # The angular tablet ends the four white lawn characters. Its front
    # slopes up to the right in zhiguang.jpg. Back and depth are inferred.
    group('致广楼｜东侧小景石与红字','景观',{'依据':'校方致广楼近照可见的斜顶轮廓。厚度和背面依正面推估。'})
    plain('guangStone','#894520','#CA8344',2.77,89,.0087,.863)
    a=pi+.447
    face_centre=Vector((-308.648,34.407,0))
    axis=Vector((cos(a),sin(a),0))
    front=Vector((sin(a),-cos(a),0))
    up=Vector((0,0,1))
    outline=[(-.425,-.035),(.426,-.035),(.456,.376),(.462,1.177),(.406,1.304),
             (.267,1.339),(.037,1.286),(-.368,1.013),(-.457,.892),(-.471,.318)]
    vs=[];fs=[]
    n=len(outline)
    for lift,w,h in [(0,.933,.948),(-.056,1,1),(-.312,1.042,.986),(-.504,.865,.931)]:
        for j,(x,z) in enumerate(outline):
            shift=.013*sin(j*2.114) if lift else 0
            vs.append(face_centre+axis*(x*w+shift)+front*(lift+shift)+up*(z*h))
    fs.append(tuple(range(n)))
    for ring in range(3):
        for j in range(n):
            i=n*ring+j;k=n*ring+(j+1)%n
            fs.append((i,i+n,k+n,k))
    fs.append(tuple(reversed(range(3*n,4*n))))
    geo(vs,fs,'guangStone')
    origin=face_centre+front*.008
    brush('勤',origin.x,origin.y,.706,.537,'lacquer',a,.009)
    flush()

def guang():
    from site_sections import GUANG_COURT,GUANG_PAVING,GUANG_FLOWER
    from mobility import sedan
    from ornamental import cycad,hedge
    from finishes import course
    rng=Random(2519)
    group('致广楼｜双环绿篱广场','景观',{'依据':'zhiguang.jpg，双环可见轮廓、门头与檐线共同估计位置'})
    from plaza_stations import GUANG_POT_ASPECT,GUANG_POT_R,GUANG_SAGO
    from plaza_surface import build_rings,pot,square_details,flowers
    course('greyPlaza','#858174','#A9A597','#616054',.546,.544,.008,False,0,.805)
    x,y=GUANG_COURT
    cyl(x,y,.063,GUANG_PAVING[-1],.066,'greyPlaza',256)
    build_rings()
    # Join the two forecourt corners to the circular inlay without a strip of
    # turf between two hard surfaces.
    box(-318.56,23.48,.052,27.03,18.61,.056,'granite')
    slab([(-333.988,29.244),(-333.917,29.875),(-326.882,34.244),(-325.857,35.33),
          (-311.738,35.594),(-310.317,33.858),(-303.701,31.518),(-304.511,29.063)],.037,.091,'greyPlaza')
    for bx,by in GARDEN_RINGS:
        pot(bx,by,GUANG_POT_R,GUANG_POT_ASPECT)
        ring(bx,by,1.796,3.958,.279,1.075,'boxLeaf',rng,GUANG_POT_ASPECT)
        cyl(bx,by,.527,.017,.58,'brushed',7)
    flowers(*GARDEN_RINGS[0])
    square_details()
    group('致广楼｜北门花坛和苏铁','景观',{'苏铁坐标与尺度':GUANG_SAGO,'依据':'55_r，门廊前红叶绿篱上方露出的苏铁叶冠。'})
    xx,yy=GUANG_FLOWER
    from plaza_stations import planter_profile
    def capsule(w):
        return [planter_profile(tau*i/72,w)for i in range(72)]
    path=capsule(1.862)
    slab(path,.083,.229,'bedRain')
    slab(capsule(1.875),.228,.251,'edgeLime')
    for a,b in zip(path,path[1:]+path[:1]):
        n=max(1,round(dist(a,b)/.593))
        for j in range(n):
            u,v=Vector(a).lerp(Vector(b),j/n)
            dx,dy=b[0]-a[0],b[1]-a[1]
            q=hypot(dx,dy)
            bar((u-dy*.083/q,v+dx*.083/q,.253),(u+dy*.009/q,v-dx*.009/q,.253),.008,.003,'joint')
    slab(capsule(1.781),.25,.276,'bankSoil')
    hedge([planter_profile(tau*i/20,1.003)for i in range(21)],1.444,.272,.751,rng,dense=True)
    cycad(*GUANG_SAGO,rng)
    group('致广楼｜庭院草坪和标识','景观')
    # The two signs at the east lawn follow its curve. Maintain reading order
    # when viewed from the avenue looking south.
    for pts in ([(-298.61,44.51),(-299.84,40.02),(-302.07,36.31),(-304.95,33.68),(-308.01,32.647)],
                [(-332.17,32.47),(-333.78,35.47),(-335.1,40.24),(-335.21,45.48)]):
        hedge(pts,1.13,.025,.597,rng,False)
    # Only the full, legible four-character portion is transcribed.
    from plaza_stations import GUANG_SIGNS,back_shrubs
    for i,(c,(xx,yy)) in enumerate(zip('为时养器',GUANG_SIGNS)):
        a=pi+.889-.148*i
        label(c,xx,yy,1.43,1.206,'white',a,.086).name='TXT_致广楼庭院东侧_'+c
        for k in (-1,1):cyl(xx+k*.217*cos(a),yy+k*.217*sin(a),.637,.031,1.29,'metal')
    # Only this one character on the western strip is completely legible.
    # It is a separate sign on the newer school photograph.
    xx,yy,a=-331.582,33.54,pi-.354
    label('器',xx,yy,1.531,1.224,'white',a,.083).name='TXT_致广楼庭院西侧_器'
    for k in (-1,1):cyl(xx+k*.215*cos(a),yy+k*.215*sin(a),.687,.028,1.396,'metal')
    guang_stone()
    guang_span()
    group('致广楼｜广场两侧石球','校园设施')
    for xx,yy in [(-311.742,51.921),(-314.124,52.061),(-323.312,52.065),(-325.513,51.714)]:
        cyl(xx,yy,.168,.31,.19,'stoneCourse')
        sphere(xx,yy,.511,.286,.286,.286,'granite',20)
    group('致广楼｜斜面导览台和校区缩略图','校园设施')
    # Project the actual local building polygons onto the inclined lectern.
    import json
    a,b=-324.328,51.132
    box(a,b,.677,.815,.254,1.162,'steel')
    box(a,b,.147,1.043,.536,.11,'metal')
    for dx in (-.842,.842):bar((a+dx,b-.564,1.503),(a+dx,b+.564,1.019),.051,.068,'brushed')
    bar((a,b-.567,1.49),(a,b+.567,1.006),1.726,.084,'steel')
    bar((a,b-.52,1.522),(a,b+.52,1.077),1.62,.024,'#9DCBD9')
    def on_board(p,h):
        u,v=p
        return (a-.00193*u,b+.00176*v,1.32+h-.427*.00176*v)
    boundary=json.loads((ROOT/'data/site.json').read_text('utf8'))['boundary']
    shells=json.loads((ROOT/'data/buildings.json').read_text('utf8'))
    def draw(poly,h,m):
        verts=[Vector((*p,0.))for p in poly]
        for i,j,k in tessellate_polygon([verts]):
            face([on_board(poly[a],h)for a in (k,j,i)],m)
    draw(boundary['points'],.0,'#BED484')
    for building in shells:
        draw(building['points'],.003,'#B74C3C' if building['kind']=='academic' else '#EED295')
    for x1,y,h in ((-298.61,37.95,14.16),(-302.26,34.3,11.68),(-304.61,29.32,10.94),(-336.13,35.25,8.93),
                   (-334.81,30.17,9.45),(-338.02,21.71,10.94)):
        plant=tree(x1,y,h,'round' if h<10 else 'green')
        if x1>-306:plant.scale.y*=1.27;plant.scale.x*=1.22
    for xx,yy,ht in [(-296.02,39.23,12.14),(-296.17,32.28,8.7),(-300.63,30.91,8.954),(-298.05,43.83,10.934)]:
        t=tree(xx,yy,ht,'round' if ht<10 else 'avenue')
        t.scale.x*=1.357;t.scale.y*=1.222
    # Put the evergreen backdrop behind the letters without growing
    # through the strokes. The upper crowns in 55_b screen the west wall.
    for u,v in back_shrubs():
        bush(u,v,1.413,rng.uniform(1.71,2.683))
    for u,v,h in [(-339.4,31.121,10.11),(-339.97,41.794,9.284),(-339.214,36.412,8.316)]:
        t=tree(u,v,h,'green')
        t.scale.x*=1.23;t.scale.y*=1.315
    for i in range(15):
        bush(-339.215+.86*sin(i*.54),29.91+i*.985,1.584,1.882+.45*cos(i*1.14))
    t=tree(-303.39,32.551,13.94,'leafless')
    t.scale.x*=1.26;t.scale.y*=1.31
    for j,(u,v) in enumerate([(-302.71,32.16),(-300.98,34.53),(-299.212,36.426),
                              (-297.63,40.614),(-297.98,39.513),(-301.438,33.722)]):
        bush(u,v,1.819,3.422+.676*sin(j*1.486))
    group('致广楼｜白色轿车','道路细节',{'停车位':'致广楼入口东向'})
    sedan(-328.231,28.2,'#E6E5DF',yaw=.85,z0=.082)
    group('致广楼｜廊前红色轿车','道路细节',{'停车位':'致广楼入口北侧'})
    sedan(-321.96,24.89,'#9C2435',yaw=-.097,z0=.082)
    flush()
def island():
    rng=Random(104)
    group('修业大道｜校训石所在中央绿岛与导流带','景观',{'依据':'校方图集 stone.jpg。灌木位置按可见轮廓补植。'})
    pts=ISLAND
    plain('medianLawn','#476421','#839526',1.07,42,.027,.86)
    slab(pts,-.012,.095,'medianLawn')
    for a,b in zip(pts,pts[1:]+pts[:1]):
        bar((*a,.107),(*b,.107),.183,.169,'curb')
    # A closed hatch clipped to the kerb. Draw on the joined asphalt rather than
    # projecting over separate road meshes, so lines stay flush at the corner.
    line=[(-158.367,58.371),(-158.354,66.178),(-158.219,67.045),(-157.858,68.057),
          (-157.421,68.846),(-157.53,69.112),(-157.927,69.115),(-160.972,67.727),
          (-161.201,67.621),(-161.339,67.476),(-161.411,67.214),(-161.735,62.142),(-161.693,61.957),
          (-161.547,61.746),(-158.583,58.278)]
    edges=list(zip(line,line[1:]+line[:1]))
    for a,b in edges:bar((*a,.047),(*b,.047),.122,.009,'roadline')
    for i in range(10):
        # Intersect a family of parallel obliques with the sloping road marking.
        d=59.547+i*1.047;cross=[]
        for (x1,y1),(x2,y2) in edges:
            a=y1-.721*(x1+158.36)-d;b=y2-.721*(x2+158.36)-d
            if (a<0)==(b<0):continue
            t=a/(a-b)
            cross.append((x1+t*(x2-x1),y1+t*(y2-y1),.0472))
        if len(cross)==2:bar(*cross,.132,.009,'roadline')
    for i,(x,y,h) in enumerate([(-147.85,58.96,5.749),(-151.139,66,4.328),(-150.901,63.216,5.41),
          (-135.871,60.393,6.07),(-134.48,65.26,4.13),(-133.11,58.81,5.18),
          (-115.62,62.17,6.47),(-105.82,61.84,7.13),(-91.68,64.71,6.45),(-84.12,59.7,5.64),
          (-75.47,64.22,5.74),(-68.8,60.22,6.3)]):
        t=tree(x,y,h,('round','autumn','willow','green')[i%4],.077)
        if i in (0,3):t.scale.x*=1.43;t.scale.y*=1.37
        if i==2:t.scale.z*=1.052;t.scale.x*=.98;t.scale.y*=.89
    for xx,yy,h in [(-150.293,58.046,4.857),(-146.393,64.936,3.16),(-153.581,65.968,3.196)]:
        t=tree(xx,yy,h,'round',.111)
        t.scale.x*=1.33;t.scale.y*=1.447
    for j in range(11):
        x=-151.68+.44*j
        for sign in [-1,1]:bush(x,62+sign*2.47+.26*sin(j),.66,rng.uniform(.61,1.142),.094)
    # 47_r shows dense planting behind the overhangs and a clear face.
    for x,y,r,h in ((-155.162,66.478,.681,.951),(-154.241,66.815,.929,1.118),
                    (-154.772,60.17,.827,.92),(-153.809,60.035,.958,1.274),
                    (-152.467,66.319,.792,1.327),(-152.072,58.647,.577,.922)):
        bush(x,y,r,h,.089)
    for x,y in ((-154.06,60.912),(-153.31,66.24),(-150.61,60.12),(-148.18,57.802),
                (-155.07,60.509),(-154.12,66.354),(-153.291,62.7)):
        for i in range(20):
            dx=rng.uniform(-.53,.53);dy=rng.uniform(-.53,.53)
            q=Vector((x+dx,y+dy,.097));end=q+Vector((dx,dy,rng.uniform(.704,1.697)))
            beam(q,end,.011,'#64743A',5)
            for k in range(41):
                p=q.lerp(end,.352+.016*k)
                u=2.399*k;t=Vector((cos(u),sin(u),rng.uniform(-.63,.51)))
                v=Vector((-sin(u),cos(u),0))*.033
                face([p,p+.11*t+v,p+.263*t,p+.11*t-v],rng.choice(['#687529','#546526','#909139']))
    flush()
def second():
    group('二教学楼｜庭前花坛和台阶','景观')
    rng=Random(95)
    box(-318.76,140.53,.073,42.31,3.32,.132,'granite')
    box(-318.88,135.55,.057,4.28,12.47,.11,'tile')
    for xx in (-330.22,-307.91):
        box(xx,135.62,.159,16.69,6.08,.237,'stoneCourse')
        box(xx,135.62,.262,16.36,5.782,.095,'lawn')
        for i in range(19):
            for s in [-1,1]:
                bush(xx+(i-9)*.849,135.61+s*2.62,.691,rng.uniform(.61,.931),.271,'green' if i%6 else 'red')
        for i in (-1,1):tree(xx+4.83*i,135.36,6.127,'round',.291)
    for x in (-342,-335,-329,-322,-314,-307,-300,-293,-285):
        tree(x,121.54,rng.uniform(7.55,10.3),'round' if x%2 else 'green')
    # East entrance and the descending path in front of the stair tower.
    for x in (-337.112,-316.331):
        box(x,141.015,.084,3.427,7.534,.115,'westPaver')
        for sign in (-1,1):
            box(x+sign*1.756,140.477,.118,.137,6.441,.147,'curb')
    flush()
def gym():
    from gym_geometry import NW_GARDEN as BED,quadrilateral,mapped,inner,SCALE_X,SCALE_Y,CX,CY
    from ornamental import cycad
    from forecourt import inside
    q=quadrilateral()
    group('致美楼｜入口嵌线、棕榈、苏铁与绿岛','景观',{'取景依据':'gym.jpg 按消防栓、树冠与台阶反推地面布置'})
    rng=Random(212)
    u=rng.uniform
    ox,oy=mapped(q,CX,CY)
    def adapt(x,y):return ox+(x-ox)*SCALE_X,oy+(y-oy)*SCALE_Y
    # Landscape coordinates are in the world frame and follow the revised eave setbacks.
    for x,y,h,span in [(-12.22,9.61,5.64,1.143),(-13.229,6.584,5.782,1.026)]:
        x,y=adapt(x,y)
        date=tree(x,y,h,'gymPalm',.275)
        date['形态依据']='gym.jpg 西北角，低处下垂长羽叶与主干成束的老叶基'
        date.scale.x*=span;date.scale.y*=span
        # Old, cut leaf bases build up the trunk just below each live crown.
        old_bases=Random(round(y*1412))
        for k in range(204):
            a=k*2.3999
            z=.358+h*.00328*k
            v=Vector((cos(a),sin(a),.0));t=Vector((-sin(a),cos(a),0))
            p=Vector((x,y,z))
            b=old_bases.uniform(.238,.308)
            end=p+v*old_bases.uniform(.306,.455)+Vector((0,0,old_bases.uniform(.156,.284)))
            base=p+v*b
            mid=base.lerp(end,.486)+v*.023
            mat=old_bases.choice(['#443426','#625040','#7A5D46','#806849','#9A805F'])
            face([base-t*.109,mid-t*.073,end,base+t*.107],mat)
            face([base+t*.107,end,mid+t*.081],mat)
            if k%3==1:
                for j in range(6):
                    a1=end+t*(j-3)*.018
                    face([a1-t*.014,a1+t*.015,a1+v*.048-Vector((0,0,old_bases.uniform(.047,.198)))],mat)
    # gym.jpg: the lower bole is visible between the pair of palms. Root
    # projected near (875,889); the twigs terminate near the light belt.
    bare=tree(-10.713,2.885,11.931,'leafless',.273)
    bare.scale.x=11.629;bare.scale.y=12.762;bare.rotation_euler.z=0.
    bare['依据']='致美楼转角近照，棕榈后方可辨落叶乔木枝梢。树种、分枝及高度为估计。'
    # Retain the short pruned stem to the right of the hydrant. It sits
    # behind the small pointer post instead of growing through it.
    px,py=-13.402,-2.063
    cyl(px,py,1.181,.248,1.914,'oak',18,.309)
    fronds=Random(46518)
    for j in range(118):
        a=2.4*j
        p=Vector((px,py,.367+.0156*j))
        d=Vector((cos(a),sin(a),0))
        t=Vector((-sin(a),cos(a),0))
        near=p+d*(.215+.00068*j)
        face([near-t*.105,near+t*.105,near+d*.109+t*.046+Vector((0,0,.183)),
              near+d*.087-t*.049+Vector((0,0,.143))],fronds.choice(('#6B4833','#7E6446','#59422B')))
    from court_planting import plume
    plume(px,py,2.173,.349,fronds,True)
    cycad(*adapt(-14.86,7.43),1.254,rng)
    cycad(*adapt(-14.15,2.286),.825,rng)
    for x,y,r,h,k in [(-11.17,12.655,.688,.982,'green'),(-12.612,12.329,.684,1.018,'green'),
       (-14.124,11.232,.757,1.216,'red'),(-11.352,11.125,1.022,1.397,'green'),
       (-15.067,1.681,.722,1.25,'green'),(-15.12,-1.27,.991,1.382,'green'),
       (-14.73,-3.97,.784,.803,'green'),(-13.87,-5.36,.665,.76,'green')]:
        bush(*adapt(x,y),r,h,.268,k)
    # The two green cabinets are visible in the gap between the trimmed shrubs.
    for y in (8.47,9.57):
        xx,y=adapt(-10.967,y)
        box(xx,y,.931,.924,1.116,1.41,'#425C48')
        box(xx,y,1.67,1.014,1.179,.087,'#273B2F')
        for k in range(4):box(xx-.465,y,.739+.167*k,.032,.733,.024,'#738475')
    # The thin wayfinding post and hydrant are next to the western kerb.
    x,y=adapt(-16.325,4.693)
    box(x,y,1.53,.099,.105,2.61,'fenceFlat')
    box(x,y,2.523,.146,.518,.512,'steel')
    for j,m in enumerate(['#255741','#50804E','#C59436','#B75334']):
        box(x-.06,y,1.834+j*.124,.038,.142,.117,m)
    for j in range(3):box(x-.08,y,2.641-j*.092,.016,.311 if j==0 else .223,.026,'cream')
    # Short shoots on the lawn. Clip even the outer rows to the cut-back bed.
    outline=[mapped(q,*inner(x,y))for x,y in BED]
    blades={k:([],[])for k in ('#435922','#596D23','#7A8933','#828D36','#8B8947')}
    for k in range(9670):
        x,y=adapt(u(-17.229,-9.46),u(-7.15,14.422))
        if not inside(x,y,outline):continue
        p=Vector((x,y,.273))
        for j in range(4):
            a=u(0,tau);h=u(.026,.116)
            left=Vector((-sin(a),cos(a),0))*u(.004,.009)
            tip=Vector((cos(a)*h*.727,sin(a)*h*.727,h))
            vs,fs=rng.choice(list(blades.values()));i=len(vs)
            vs.extend([p-left,p+left,p+tip]);fs.append((i,i+1,i+2))
    for k,(vs,fs)in blades.items():geo(vs,fs,k)
    # The three other islands inherit the planting type but not a claim of exact placement.
    for x,y in ((46.34,8.86),(-12.2,-81.2),(46.29,-81.17)):
        x,y=adapt(x,y)
        ph=u(4.73,5.48)
        if x<0:
            back=tree(x,y,10.726,'leafless',.273)
            back.rotation_euler.z=-.43
        else:tree(x,y,ph,'palm',.275)
        for k in range(9):
            a=tau*k/9
            bush(x+1.47*cos(a),y+1.41*sin(a),.887,u(.76,1.06),.27,'red' if k==4 else 'green')
        cycad(x+(-1.832 if x<0 else 1.832),y-1.35,.978,rng)
    from gym_geometry import forecourt_paint,NORTH_COVER
    group('致美楼｜北广场白线与排水盖','道路细节',
          {'依据':'gym.jpg 北侧两条平行线、停车分隔线、投影断口和绿岛前井盖。两排的纵向节距不同。远段延伸推定。'})
    for (x0,y0),(x1,y1),width in forecourt_paint():
        z=.071 if width>.15 else .073
        bar((x0,y0,z-.002),(x1,y1,z-.002),width,.004,'roadline')
    x,y=NORTH_COVER
    cyl(x,y,.069,.349,.008,'#655A4B',48)
    cyl(x,y,.073,.329,.008,'#807567',48)
    cyl(x,y,.078,.298,.004,'#9A887B',48)
    for i in range(-4,5):
        for j in range(-4,5):
            if 2<i*i+j*j<22:box(x+.058*i,y+.058*j,.082,.033,.014,.005,'#645B50',.76)
    for i in range(6):
        a=i*pi/3
        cyl(x+.31*cos(a),y+.31*sin(a),.078,.014,.005,'#484342',8)
    for x,y in [(32.4,18.61),(51.57,18.2),(-16.91,-3.89)]:
        cyl(x,y,.083,.31,.017,'metal',24)
        cyl(x,y,.095,.284,.016,'steel',24)
        for k in range(-4,5):box(x,y+k*.048,.107,.36,.014,.012,'metal')
    from court_planting import north_court
    north_court()
    flush()
