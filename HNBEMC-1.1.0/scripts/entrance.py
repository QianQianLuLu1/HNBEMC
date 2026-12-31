"""东门石材构筑物、值班室和校名石前坪。尺寸单位为米。"""
from kit import *
from east import between,block
from forecourt import trim,brush
from finishes import plain,glazing
from site_sections import (GATE_X as X,GATE_AXIS as CY,GATE_PIER,GATE_ROOM,GATE_ORB,
    GATE_FLOOR as F,GATE_PITS,GATE_TABLET,GATE_BEDS)
from random import Random

def finishes():
    plain('pierStone','#8D3F33','#B35D4B',5.16,108,.006,.412)
    plain('tableBorder','#773D33','#B67161',13.52,132,.005,.44)
    plain('tabletFace','#252C32','#4A4945',9.53,121,.002,.326)
    plain('pierPlinth','#272627','#484945',6.34,98,.004,.426)
    plain('whiteBand','#DEDADA','#F7F6EF',2.125,94,.004,.421)
    glazing('guardGlass','#173237','#578887')
    addmat('reliefGold','#F8D075',.328,.467)
    addmat('policePanel','#11439B',.262,.13)
    addmat('pearlGlobe','#FAFBF5',.182,.16)
    addmat('pierSeam','#693830',.51)

def pillars(s):
    name='北' if s==1 else '南'
    d,w,h=GATE_PIER
    level,r=GATE_ORB
    y=CY+s*d
    group('东门｜'+name+'门柱和白石收口','重点建筑',
        {'依据':'gate_east.jpg 正面照。详见东门广场照片拟合.json','柱宽估计_m':w})
    def bed(z0,z1,off,mat):
        box(X,y,(z1+z0)/2,w+off,w+off,z1-z0,mat)
    bed(F,.723,.014,'pierPlinth')
    bed(.723,.792,.113,'metal')
    bed(.792,.946,.267,'whiteBand')
    bed(.946,1.015,.107,'pierPlinth')
    bed(1.015,h-.157,0,'pierStone')
    bed(h-.157,h-.083,.087,'pierPlinth')
    bed(h-.083,h+.108,.335,'whiteBand')
    bed(h+.108,h+.142,.213,'silver')
    trim('石材磨边',.012)
    group('东门｜'+name+'门柱板缝','重点建筑')
    for a in (-1,1):
        u=a*(w/2+.001)
        for z in between(1.014,h-.153,8)[1:-1]:
            box(X+u,y,z,.006,w,.016,'pierSeam')
            box(X,y+u,z,w,.006,.016,'pierSeam')
        for j in (-1,1):
            z=(1.015+h-.16)/2
            box(X+u,y+j*w/6,z,.006,.014,h-1.17,'pierSeam')
            box(X+j*w/6,y+u,z,.014,.006,h-1.17,'pierSeam')
    # The ball rests between two side cheeks. Cut a circular recess in
    # their inner edges. Keep the gap open above and behind the globe.
    group('东门｜'+name+'柱顶弧形卡座','重点建筑')
    low=h+.142
    top=level-.039
    for a in (-1,1):
        # Red side blocks flanking the shallow front and back openings.
        for k in (-1,1):
            box(X+k*1.257,y+a*1.423,(low+top-.068)/2,.528,.488,top-low-.068,'pierStone')
            box(X+k*1.275,y+a*1.438,top+.052,.564,.523,.104,'whiteBand')
            box(X+k*1.265,y+a*1.432,top-.034,.544,.506,.068,'pierPlinth')
        # Sweep the inner support in height around the sphere section.
        vs=[];fs=[]
        # Sample in angle. Uniform height samples cut across the globe
        # close to its underside. Leave 15 mm between the two surfaces.
        radius=r+.015
        for j,angle in enumerate(between(acos((level-low)/radius),acos((level-top)/radius),24)):
            z=level-radius*cos(angle)
            t=radius*sin(angle)
            for dx,v in ((-.993,t),(.993,t),(.993,1.686),(-.993,1.686)):
                vs.append((X+dx,y+a*v,z))
            if j:
                i=(j-1)*4
                for k in range(4):fs.append((i+k,i+(k+1)%4,i+4+(k+1)%4,i+4+k))
        fs.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
        geo(vs,[p[::-1]for p in fs] if a==-1 else fs,'pierStone')
        box(X,y+a*1.613,top+.052,1.986,.162,.104,'whiteBand')
    # Small mounting pad between the actual top of the pier and the orb.
    pad=level-r-low
    cyl(X,y,low+pad/2,.096,pad,'brushed',36,.09)
    trim('卡座倒角',.012)
    group('东门｜'+name+'柱顶白球','重点建筑',{'半径估计_m':r,'球心标高估计_m':level})
    sphere(X,y,level,r,r,r,'pearlGlobe',64)

def window(x,y,z,w,h,s,back=False):
    # Real reveals and a fixed transom. The two narrower end panes
    # are set deeper than the central pair.
    box(x,y,z,.066,w+.097,h+.079,'pierPlinth')
    for j,(k,l) in enumerate(zip((-.50,-.322,0,.322),(-.322,0,.322,.5))):
        box(x+s*(.028 if j in (0,3) else .054),y+(k+l)*w/2,z,.058,(l-k)*w,h,'guardGlass')
    for k in (-.5,-.322,0,.322,.5):
        box(x+s*.101,y+k*w,z,.091,.051,h+.065,'steel')
    for m in (-.5,.158,.5):
        box(x+s*.103,y,z+m*h,.102,w+.061,.055,'steel')
    box(x+s*.074,y,z-h*.5-.057,.24,w+.171,.088,'pierPlinth')
    if back:box(x+s*.275,y,z+h*.5+.142,.774,w+.458,.105,'brushed')

def bench(x,y,along_y=False,span=2.168):
    a=pi/2 if along_y else 0.
    def plank(u,v,z,w,d,h,mat):
        box(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),F+z,w,d,h,mat,a)
    for i in range(5):
        plank(0,(i-2)*.107,.426,span,.096,.056,'wood')
    for u in (-.349*span,.349*span):
        plank(u,0,.364,.096,.557,.069,'steel')
        for v in (-.159,.159):
            plank(u,v,.184,.067,.081,.342,'steel')
            plank(u,v,.023,.143,.124,.046,'pierPlinth')
            plank(u,v,.455,.013,.013,.005,'silver')

def room(s):
    """The two eastern walls are oblique in plan. Work in face coordinates."""
    from site_sections import room_plan,ROOM_WEST,ROOM_IN,ROOM_OUT,ROOM_MID,ROOM_SLOPE
    tag='北' if s==1 else '南'
    d,w,h=GATE_ROOM
    y=CY+s*d
    inner=d-w/2
    group('东门｜'+tag+'值班室和过道檐口','重点建筑',
        {'依据':'2024 年批后图门房四角轴线及总面积。斜向东立面以 gate_east.jpg 复核，背侧按正面估计。',
         '墙身高度_m':h-F,'面积口径':'两室对称，标注点连线至外墙按 137.4 平方米合计反算等距外扩 0.1658 米。'})
    for lo,hi,t,m in ((F,1.034,0.,'pierPlinth'),(1.034,3.349,-.012,'pierStone'),
                   (3.349,3.471,.052,'pierPlinth'),(3.471,3.806,.339,'whiteBand'),
                   (3.806,4.804,.136,'pierStone'),(4.804,h,.339,'whiteBand'),
                   (h,h+.032,.374,'brushed')):
        slab(room_plan(s,t),lo,hi,m)
    slab(room_plan(s,.142),h+.032,h+.246,'silver',[room_plan(s,.036)])
    slab(room_plan(s,.036),h+.032,h+.094,'terrace')
    cyl(X-.216,y-s*1.27,h+1.11,.028,2.16,'silver',12,.014)
    box(X-.216,y-s*1.27,h+.253,.237,.255,.317,'metal')
    d0=GATE_PIER[0]+GATE_PIER[1]/2
    join=inner-.136
    mid=CY+s*(d0+join)/2
    xc=(ROOM_WEST+ROOM_IN)*.5
    # Follow the three stepped wall courses at the outer end of the canopy.
    def course(lo,hi,breadth,offset,mat):
        end=inner-offset
        box(xc,CY+s*(d0+end)/2,(lo+hi)/2,breadth,end-d0,hi-lo,mat)
    course(3.687,3.747,4.462,.339,'cream')
    course(3.747,3.806,4.574,.339,'pierStone')
    course(3.806,4.751,4.574,.136,'pierStone')
    course(4.751,4.804,4.714,.136,'pierPlinth')
    course(4.804,4.885,4.714,.339,'pierPlinth')
    trim('门房檐缘倒角',.013)
    group('东门｜'+tag+'门房窗格与石板分缝','重点建筑')
    for z0 in (1.063,1.782,2.526,3.263):
        box(ROOM_WEST+.009,y,z0,.013,w-.026,.014,'pierSeam')
    for u in between(-w/2,w/2,11)[1:-1]:
        box(ROOM_WEST+.009,y+u,2.197,.014,.013,2.296,'pierSeam')
        box(ROOM_WEST-.006,y+u,.558,.017,.017,.924,'#292623')
        box(ROOM_WEST-.137,y+u,4.305,.014,.015,.996,'pierSeam')
    for k in (-1,1):
        for v in range(1,5):
            box(xc+2.288*k,CY+s*(d0+(inner-d0)*v/5),4.25,.015,.017,.975,'pierSeam')
        box(xc+k*1.783,mid,3.654,.288,1.305,.065,'frost')
    for j in range(6):
        box(xc,CY+s*(d0+.43+(inner-d0-.86)*j/5),3.674,4.47,.016,.026,'#857D74')
    window(ROOM_WEST+.007,CY+s*(inner+3.278),2.074,3.84,1.789,-1,True)
    # Entrance on the 4.96 m short edge toward the turnstiles.
    yy=CY+s*(inner-.062)
    span=ROOM_IN-ROOM_WEST-.215
    box(xc,yy,1.714,span,.148,3.228,'guardGlass')
    for t in between(-span/2,span/2,6):box(xc+t,yy-s*.09,1.709,.071,.116,3.26,'steel')
    for z in (.158,2.559,3.296):box(xc,yy-s*.09,z,span+.052,.126,.074,'steel')
    for t in (-1,1):box(xc+.146*t,yy-s*.193,1.271,.038,.051,.72,'silver')
    trim('背墙分缝与门框',.005)
    # Rotate a rigid panel and its local hardware into the sloping facade.
    from mathutils import Matrix,Vector
    length=hypot(ROOM_OUT-ROOM_IN,w)
    angle=-atan(ROOM_SLOPE*s)
    to_world=Matrix.Translation((ROOM_MID,y,0.))@Matrix.Rotation(angle,4,'Z')
    def local_shapes(call):
        assert not B.verts
        call()
        B.verts=[tuple(to_world@Vector(p)) for p in B.verts]
        flush()
    def glazing():
        center=s*(-length/2+3.278)
        window(-.007,center,2.074,3.84,1.789,1)
        for z0 in (1.063,1.782,2.526,3.263):
            box(-.009,0,z0,.012,length-.03,.014,'pierSeam')
        for u in between(-length/2,length/2,11)[1:-1]:
            box(-.009,u,2.197,.013,.013,2.296,'pierSeam')
            box(.006,u,.558,.017,.017,.924,'#292623')
            box(.137,u,4.305,.014,.015,.996,'pierSeam')
        for k in (-1,1):
            box(.143,center+k*1.943,2.084,.102,.057,1.852,'metal')
            box(.141,center+k*.171,1.967,.039,.033,.268,'brushed')
            box(.112,center+k*1.587,1.124,.217,.169,.164,'metal')
        box(.208,center,1.138,.184,4.102,.041,'#575246')
        box(.239,center,1.107,.033,4.094,.046,'brushed')
        for j in range(10):
            box(.340,(j-4.5)*length/10,(h+4.804)/2,.014,.013,h-4.806,'#C7C5C2')
        if s<0:bench(.401,length/2-4.025,True,2.21)
    group('东门｜'+tag+'斜墙窗格与檐缘','重点建筑')
    local_shapes(glazing)
    if s>0:
        group('东门｜北门房蓝底标牌和空调外机','校园设施',
              {'说明':'标牌和格栅按斜墙立面局部坐标布置。只录入校方照片可辨大字。'})
        def lettering(txt,x,y,z,h,m,t,depth):
            return label(txt,*(to_world@Vector((x,y,z))),h,m,t+angle,depth)
        local_shapes(lambda:police(length,lettering))

def police(w,label):
    e=y=0.
    inner=-w/2
    p=e+.293
    box(e+.156,y,4.279,.238,w+.146,.966,'policePanel')
    for z in (3.813,4.75):box(p,y,z,.029,w+.18,.035,'silver')
    label('公   安',p,y-4.481,4.301,.423,'white',pi/2,.009)
    label('POLICE',p,y-1.83,4.31,.475,'white',pi/2,.009)
    label('创文明校园   树文明新风',p,y+2.28,4.307,.395,'white',pi/2,.009)
    # Approximate the gold-edged shield in the photograph. Only the
    # visible colour masses and silhouette survive at the source resolution.
    def shield(t,scale,material):
        coords=[(-.271,.211),(0,.333),(.271,.211),(.255,-.073),(.194,-.203),
                (.093,-.286),(0,-.355),(-.093,-.286),(-.194,-.203),(-.255,-.073)]
        face([(p+t,y-3.197+scale*a,4.367+scale*b) for a,b in reversed(coords)],material)
    shield(.015,1.114,'reliefGold')
    shield(.021,.944,'policePanel')
    beam((p+.023,y-3.197,4.435),(p+.042,y-3.197,4.435),.188,'reliefGold',24)
    beam((p+.041,y-3.197,4.446),(p+.053,y-3.197,4.446),.157,'enamel',24)
    for sign in (-1,1):
        for i in range(7):
            a=.327+i*.232
            sphere(p+.039,y-3.197+sign*.341*sin(a),4.351-.324*cos(a),.019,.049,.061,'reliefGold',8)
    box(p+.069,y-3.197,4.196,.029,.342,.064,'reliefGold')
    for k in (-1,1):
        u=inner+3.278+k*2.242
        box(e+.028,u,2.135,.108,.493,2.077,'policePanel')
        for j in range(11):
            box(e+.087,u,1.318+j*.151,.009,.133 if j%3 else .159,.072,'white')
        for a in (-1,1):box(e+.092,u+a*.221,2.134,.022,.023,2.046,'silver')
    u=w/2-.756
    for k in (-1,1):
        box(e+.266,u+k*.37,F+.044,.461,.074,.088,'steel')
    box(e+.261,u,.552,.361,1.093,.777,'cream')
    beam((e+.422,u-.078,.543),(e+.466,u-.078,.543),.284,'pierPlinth',36)
    for k in range(8):
        a=pi*k/8
        beam((e+.48,u-.078-.272*cos(a),.543-.272*sin(a)),
             (e+.48,u-.078+.272*cos(a),.543+.272*sin(a)),.009,'silver',6)
    for j in range(1,5):
        r=j*.067
        for k in range(24):
            a=k*tau/24;b=(k+1)*tau/24
            beam((e+.484,u-.078+r*cos(a),.543+r*sin(a)),
                 (e+.484,u-.078+r*cos(b),.543+r*sin(b)),.008,'silver',5)
    for z in between(.25,.803,14):box(e+.451,u+.362,z,.033,.182,.014,'silver')

def access(s):
    tag='北' if s>0 else '南'
    d,w,h=GATE_PIER
    g,l,t=GATE_ROOM
    group('东门｜'+tag+'人行闸机与栏杆','校园设施')
    a=d+w/2+.32;b=g-l/2-.501
    for j,y0 in enumerate(between(a,b,3)):
        y=CY+s*y0
        box(X+.491,y,.673,1.774,.244,.862,'brushed')
        box(X+.491,y,1.143,1.788,.268,.078,'silver')
        box(X+.501,y,.1605,1.701,.267,.163,'steel')
        for k in (-1,1):
            x=X+.491+.686*k
            bar((x-.136*k,y,1.242),(x+.136*k,y,1.176),.215,.074,'screen')
            cyl(x,y,1.257,.034,.019,'#75B378',14)
        if j<3:
            for k in (-1,1):
                yy=y+s*((b-a)/6+k*.286)
                box(X+.451,yy,.747,.042,.456,.746,'glass')
                box(X+.451,yy,1.122,.058,.467,.028,'silver')
        if j in (0,2,3):
            cyl(X+1.26,y,2.386,.052,2.56,'brushed')
            box(X+1.352,y,2.917,.11,.293,.462,'screen')
            sphere(X+1.42,y,3.03,.032,.085,.085,'glass',12)
    # A short return beyond the guard rooms closes the edge up to the
    # planting strip, keeping access to the service streets clear.
    outer=g+l/2
    start,end=outer+.044,30.464
    for y in between(start,end,16):
        cyl(X,CY+s*y,1.178,.034,2.19,'steel',8)
        sphere(X,CY+s*y,2.302,.054,.054,.078,'silver')
    for z in (.239,1.819,2.117):
        box(X,CY+s*(start+end)*.5,z,.065,end-start+.136,.054,'silver')
    box(X,CY+s*end,(F+2.4755)*.5,.671,.694,2.4755-F,'gateRed')
    box(X,CY+s*end,2.524,.779,.768,.097,'whiteBand')

def grille():
    group('东门｜电动伸缩门与滑轮','校园设施')
    n=45
    d,w,_=GATE_PIER
    gap=d-w/2-.04
    step=gap*2/n
    for j in range(n+1):
        y=CY-gap+step*j
        for k in (-1,1):
            p=X+k*.222
            box(p,y,.996,.082,.066,1.492,'silver')
            beam((p,y,1.713),(X,y,1.882),.037,'silver')
            if j<n:beam((p,y,.38 if k>0 else 1.551),(p,y+step,1.551 if k>0 else .38),.024,'brushed')
            if j%3==0:
                beam((p-.043,y,.197),(p+.043,y,.197),.114,'dark',16)
                box(p,y,.277,.17,.267,.09,'metal')
    for z in (.423,1.468):
        box(X,CY,z,.24,gap*2,.068,'brushed')
    for s in (-1,1):
        box(X,CY+s*(gap-.27),1.076,.674,.568,1.623,'brushed')
        box(X+.352,CY+s*(gap-.27),1.652,.049,.507,.339,'screen')

def tablet():
    import identity
    x,d,h=GATE_TABLET
    group('东门｜百年辉煌赋斜碑与石座','景观',{'依据':'校方 gate_east.jpg 和 inscription.jpg。正面位于伸缩门以东，金字贴合碑面。'})
    lo=.598
    x1=x+.697;x2=x-.545
    # Solid trapezoidal support. Construct the course joints and letters
    # directly on a common plane with a positive normal offset.
    block(x-.904,x+.758,CY-d,CY+d,F,.522,'tableBorder')
    for j in range(1,11):
        box(x+.759,CY-d+j*2*d/11,.304,.007,.012,.431,'pierSeam')
    block(x-.934,x+.786,CY-d-.053,CY+d+.053,.521,lo,'tableBorder')
    run=x1-x2;rise=h-lo;length=hypot(run,rise)
    span=2*d-.843
    def point(u,v,t=0):
        return (x1-v*run+t*rise/length,CY+u,lo+v*rise+t*run/length)
    # The stone narrows slightly towards its top only at the lower plinth.
    w=d-.21
    geo([(x-.887,CY-w,lo),(x1,CY-w,lo),(x1,CY+w,lo),(x-.887,CY+w,lo),
         (x-.887,CY-w,h),point(-w,1),point(w,1),(x-.887,CY+w,h)],quads,'tableBorder')
    trim('碑边小圆角',.007)
    group('东门｜黑色斜面和分缝','景观')
    for j in range(13):
        for a,b in ((0.,.281),(.281,.746),(.746,1.)):
            u0=span*(-.5+j/13)+.0028
            u1=span*(-.5+(j+1)/13)-.0028
            a+=.0016;b-=.0016
            face([point(u0,a,.006),point(u1,a,.006),point(u1,b,.006),point(u0,b,.006)],'tabletFace')
    for s in (-1,1):
        for j in range(1,4):
            v=j/4
            bar(point(s*span/2,v,.003),point(s*w,v,.003),.006,.007,'pierSeam')
    block(x-.934,x2+.022,CY-w-.018,CY+w+.018,h-.01,h+.061,'pierPlinth')
    for j,c in enumerate('百年辉煌赋'):
        obj=brush(c,*point(span*.461,.665-.08*j,.012),.115,'reliefGold',pi/2,.0019)
        obj.rotation_euler.x=atan2(rise,run)
    ob=identity.relief('百年辉煌赋_近照可辨金线','tablet',point(0,.5,.011),pi/2,span,.0018,'reliefGold')
    ob.rotation_euler.x=atan2(rise,run)
    ob.scale.y=length/span
    ob['图样']='references/campus_photos/inscription.jpg'
    ob['说明']='金色笔画来自近照。前景遮挡、画外和模糊部分仅按远景列距分布，不补写碑文。'
    import json
    ob['依据']=json.loads((ROOT/'references/index.json').read_text('utf8'))[ob['图样']]
    # Sub-pixel stroke groups in the more distant image. Preserve column
    # spacing and density only outside the areas observed in close-up.
    group('东门｜碑面远景金色刻线','景观',{'说明':'不可辨认的小字仅示意金色刻线疏密。'})
    rng=Random(31761)
    for i in range(36):
        u=.04+i*.02455
        if .287<u<.544 or .643<u<.718 or .752<u<.823 or .871<u:continue
        for j in range(24):
            if (i%8==0 and j<6) or (i%5==0 and j<2):continue
            v=.087+.0361*j
            for k in range(4):
                q=v+.0057*k
                p=(u-.5)*span+rng.uniform(-.027,.027)
                length0=rng.uniform(.008,.032)
                face([point(p-length0,q,.009),point(p+length0,q,.009),
                      point(p+length0,q+.0026,.009),point(p-length0,q+.0026,.009)],'reliefGold')
    flush()

def barrier(a,b,n=3,skip_start=False):
    x,y=a;u,v=b
    for z in (.148,.492):
        bar((x,y,z),(u,v,z),.065,.056,'whiteBand')
    count=max(1,ceil(hypot(u-x,v-y)/.202))
    for i in range(count+1):
        box(x+(u-x)*i/count,y+(v-y)*i/count,.318,.027,.024,.317,'whiteBand')
    for j in range(int(skip_start),n+1):
        xx=x+(u-x)*j/n;yy=y+(v-y)*j/n
        cyl(xx,yy,.365,.039,.438,'whiteBand',10)
        box(xx,yy,F+.0335,.334,.177,.067,'whiteBand')
        box(xx,yy,.528,.091,.092,.097,'#265D6F')

def pits():
    group('东门｜方树池、北侧木凳和南侧隔离栏','景观',{'依据':'按批后图两排八座方树池并参照门前照片外缘、座凳和南侧白色护栏。饰面和绿化为估计。'})
    for x,y,h in GATE_PITS:
        box(x,y,(F+.554)/2,2.289,2.32,.554-F,'yellowStone')
        # Cut the nose stone around the soil and seat the two on one plinth.
        def ring(dx,dy):return [(x-dx,y-dy),(x+dx,y-dy),(x+dx,y+dy),(x-dx,y+dy)]
        slab(ring(1.1945,1.2065),.554,.687,'travertine',[ring(1.0445,1.0535)])
        box(x,y,(.554+.6625)/2,2.089,2.107,.6625-.554,'soil')
        if y>CY:bench(x+.126,y-1.573,False,2.146)
    barrier((277.154,36.969),(277.235,39.925),2)
    barrier((277.235,39.925),(279.659,39.964),1,True)
    barrier((294.304,40.024),(296.82,39.896),1)
    barrier((296.82,39.896),(297.153,33.846),3,True)
    for x,y in ((294.394,39.858),(277.584,38.41)):
        cyl(x,y,.737,.023,1.295,'brushed')
        box(x,y,1.392,.046,.712,.332,'#346184')
        for s in (-1,1):box(x+.026,y+s*.319,1.392,.016,.013,.308,'white')
    trim('树池与坐具边缘',.006)
    group('东门｜边缘花槽与整形灌木','景观')
    from ornamental import hedge
    rng=Random(35189)
    for a,end,y,_ in GATE_BEDS:
        box((a+end)/2,y,(F+.416)*.5,end-a,2.352,.416-F,'yellowStone')
        box((a+end)/2,y,.425,end-a-.182,2.119,.09,'soil')
        for d in (-1,1):
            box((a+end)/2,y+d*1.111,.414,end-a,.134,.067,'travertine')
            box((a+end)/2+d*((end-a)/2-.067),y,.414,.134,2.092,.067,'travertine')
        hedge([(a+.18,y),((a+end)/2,y),(end-.18,y)],1.812,.452,.392,rng,False)
    flush()
    import gate_garden
    gate_garden.topiary()

def build():
    finishes()
    for s in (-1,1):
        pillars(s)
        room(s)
        access(s)
    grille()
    import entry_detail
    entry_detail.joinery()
    tablet()
    import forecourt
    forecourt.entrance()
    pits()
