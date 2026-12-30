"""Rounded river-stone inlays and weathered edging in the old college court."""
from math import cos,sin,tau,pi
from random import Random
from kit import box,slab,geo,face,cyl,bar,group,B,Vector
from finishes import plain,noise,reset,bump,ramp,times
from plaza_stations import (GUANG_PAVING,GUANG_COURT,GUANG_DARK,GUANG_BLOCK,
    GUANG_AXIS_RATIO,GUANG_BOX,GUANG_LAWN,border)

def aggregate(key,limestone):
    # In a 2D cellular field use both nearest distances. Rounded cell corners
    # leave open pockets of mortar rather than regular polygonal outlines.
    col=('#A38F77','#F8EEDA') if limestone else ('#403D3A','#93887C')
    base=('#3E3427','#695A49') if limestone else ('#7A7364','#A79E8A')
    m,n,sh,link,g=reset(key,col[0],.674)
    p=g.outputs['Position']
    axes=n('VectorMath',-1310,433);axes.operation='MULTIPLY'
    link(p,axes.inputs[0]);axes.inputs[1].default_value=(1.06,.971,0)
    fac=noise(n,link,p,-1174,-320,2.63,4,.26)
    grain=noise(n,link,p,-1162,-675,114.5,3.6,.108)
    def cells(feature,y):
        v=n('TexVoronoi',-1056,y);v.voronoi_dimensions='2D'
        v.feature=feature;v.distance='EUCLIDEAN'
        link(axes.outputs[0],v.inputs['Vector'])
        v.inputs['Scale'].default_value=24.8 if limestone else 31.45
        v.inputs['Randomness'].default_value=.88
        return v
    v=cells('F1',845);v2=cells('F2',296)
    def mathnode(x,y,op,u,t):
        a=n('Math',x,y);a.operation=op
        for q,vv in enumerate((u,t)):
            if isinstance(vv,(float,int)):a.inputs[q].default_value=vv
            else:link(vv,a.inputs[q])
        return a.outputs[0]
    delta=mathnode(-759,311,'SUBTRACT',v2.outputs['Distance'],v.outputs['Distance'])
    radius=mathnode(-754,104,'SUBTRACT',.555,v.outputs['Distance'])
    roundness=mathnode(-513,198,'MINIMUM',delta,radius)
    stone=ramp(n,link,roundness,-255,13,0.,1.,.033,.101)
    chips=ramp(n,link,v.outputs['Color'],-683,791,*col,.14,.83)
    cement=ramp(n,link,fac,-690,-286,*base,.22,.768)
    fill=n('MixRGB',-147,492)
    link(stone,fill.inputs[0]);link(cement,fill.inputs[1]);link(chips,fill.inputs[2])
    patina=ramp(n,link,grain,-624,-598,.54,1.192,.212,.718)
    link(times(n,link,175,495,fill.outputs[0],patina,.65),sh.inputs['Base Color'])
    link(ramp(n,link,fac,11,-724,.446,.838),sh.inputs['Roughness'])
    top=ramp(n,link,roundness,-257,-241,.013,1.,.015,.371)
    b=bump(n,link,sh,top,.0062,.695)
    grain_bump=n('Bump',-9,-466)
    grain_bump.inputs['Distance'].default_value=.0013
    grain_bump.inputs['Strength'].default_value=.335
    link(grain,grain_bump.inputs['Height']);link(grain_bump.outputs[0],b.inputs['Normal'])

def build_rings():
    aggregate('palePebble',True);aggregate('darkPebble',False)
    for i,(a,b) in enumerate([('#4E4A40','#998E7D'),('#534F42','#BDB19D'),
                              ('#6A6050','#A2917C'),('#736E60','#CEC8B9')]):
        plain('rimGranite'+str(i),a,b,1.65,64,.0064,.783)
    plain('bedRain','#3B382D','#968875',3.512,51,.008,.805)
    plain('edgeLime','#6D695C','#B3ABA0',1.39,61,.006,.687)
    plain('rimMoss','#253817','#50612A',8.5,110,.0058)
    inner,outer,edge=GUANG_PAVING
    def annulus(r0,r1,z0,z1,mat,k=GUANG_AXIS_RATIO):
        for j in range(4):
            points=[border(r,a*tau/320,.0,k)[:2] for r,tt in
                    ((r1,range(j*80,j*80+81)),(r0,range(j*80+80,j*80-1,-1))) for a in tt]
            slab(points,z0,z1,mat)
    # East and west views agree on a dark, finer band at the drive. A
    # separate pale strip sits on the inner side of a segmented stone kerb.
    annulus(GUANG_DARK,edge-.078,.089,.112,'darkPebble',1)
    annulus(edge-.078,edge+.008,.088,.123,'edgeLime',1)
    annulus(inner,outer-GUANG_BLOCK,.09,.117,'palePebble')
    annulus(outer-GUANG_BLOCK,outer+.032,.09,.107,'bedRain')
    annulus(outer+.032,outer+.073,.09,.119,'palePebble')
    rng=Random(550013)
    for i in range(112):
        a=tau*i/112+.00067
        b=tau*(i+1)/112-.00073
        m=rng.choices((0,1,2,3),weights=(.36,.28,.3,.06))[0]
        def at(t,r):return border(r,t)[:2]
        h=.121+rng.uniform(-.003,.004)
        q=[at(t,r)for r,tt in ((outer+.032,(a,(a+b)/2,b)),
              (outer-GUANG_BLOCK,(b,(a+b)/2,a))) for t in tt]
        slab(q,.103,h,'rimGranite'+str(m))
        if rng.random()<.53:
            r=outer+.027
            for j in range(rng.randrange(3,10)):
                arc=a-rng.uniform(0,.012)
                x,y=at(arc,r+rng.uniform(-.027,.038))
                bar((x,y,.115),(x+rng.uniform(-.022,.022),y+.015,rng.uniform(.129,.16)),
                    .009,.014,'rimMoss')

def pot(x,y,r,k):
    # A thin outward lip, mottled base and stone joints go all the way round.
    def arc(t,rad):return (x+rad*cos(t),y+rad*k*sin(t))
    for m,h0,h1,rad in (('bedRain',.092,.213,r),('edgeLime',.211,.253,r+.016),
                          ('soil',.251,.281,r-.107),('bankSoil',.279,.307,1.778)):
        slab([arc(tau*i/144,rad) for i in range(144)],h0,h1,m)
    for i in range(72):
        a=tau*i/72
        bar((*arc(a,r-.124),.254),(*arc(a,r+.02),.254),.011,.004,'bedRain')
        bar((*arc(a,r+.002),.097),(*arc(a,r+.002),.216),.009,.009,'bedRain')

def flowers(x,y):
    # Broad-leaf plants inside the clipped southern ring. Heights vary, with
    # a few orange flower spikes visible over the hedge in 55_f and 55_l.
    r=Random(5514);u=r.uniform
    up=Vector((0,0,1))
    for i in range(89):
        a=tau*i*.381966
        d=u(.42,1.244)
        root=Vector((x+d*cos(a),y+.83*d*sin(a),.301))
        h=u(.627,1.214)
        for j in range(6):
            phi=a+j*2.299
            radial=Vector((cos(phi),sin(phi),0))
            tangent=up.cross(radial)
            height=h*(.295+j*.092)
            start=root+up*height
            bar(root,start,.019,.018,'#566524')
            span=u(.240,.512)*(1.107-j*.053)
            rise=u(.226,.556)
            def centre(k):
                return start+radial*span*k+up*(rise*k+.11*sin(pi*k))
            m=r.choice(('#476421','#799523','#689331','#456F1A','#84A53A','#506A1E'))
            w=u(.053,.119)
            for sign in (-1,1):
                def wing(k):
                    return centre(k)+(sign*tangent+up*.337)*(w*sin(pi*k)**.648)
                for l in range(1,7):
                    a1=(l-1)/6;a2=l/6
                    pts=[centre(a1),centre(a2)]
                    if l<6:pts.append(wing(a2))
                    if l>1:pts.append(wing(a1))
                    face(pts[::sign],m)
        if i%8==0:
            q=root+up*(h+.523)
            bar(root,q,.021,.021,'#617329')
            for j in range(10):
                a=j*2.37
                side=Vector((cos(a),sin(a),0))
                o=q-up*j*.018
                tip=o+side*.074+up*u(.072,.116)
                n=up.cross(side)*.034
                face([o,tip-n-up*.042,tip,tip+n-up*.035],r.choice(('#AE3E23','#DA5924','#E99A37')))

def letter_verge():
    from plaza_stations import GUANG_KERB,verge_at,sign_lawn
    r=Random(551337)
    start,end=GUANG_KERB
    radius=GUANG_PAVING[-1]
    # Give the turf a thin raised bed with segment joints along the drive.
    plain('guangTurf','#37521D','#91A53C',1.781,36,.018,.891)
    plain('guangKerb','#534D40','#9D9588',2.917,53,.0041,.831)
    slab(sign_lawn(),-.017,.082,'guangTurf')
    for i in range(21):
        a=start+(end-start)*i/21+.00062
        b=start+(end-start)*(i+1)/21-.00062
        strip=[verge_at(t,radius+off)for off,ts in
                ((.006,(a,(a+b)/2,b)),(.098,(b,(a+b)/2,a)))for t in ts]
        slab(strip,.035,r.uniform(.141,.15),'guangKerb')
    # Individual blades in the exposed strip only. Keep all roots within
    # the kerb of the new lawn and outside the lettering stone.
    leaves={name:([],[])for name in ('#536B21','#396125','#6C7727','#917D39','#60782A')}
    for _ in range(4587):
        t=r.uniform(start+.005,end-.004)
        d=r.uniform(.132,1.67)
        if t<-.59:d*=.715
        x,y=verge_at(t,radius+max(.132,d))
        if (x+308.648)**2+(y-34.407)**2<.54:continue
        for i in range(3):
            a=r.random()*tau
            vx,vy=cos(a),sin(a)
            w=r.uniform(.004,.011)
            l=r.uniform(.021,.083)
            s=r.uniform(.017,.074)
            v,f=leaves[r.choice(tuple(leaves))]
            j=len(v)
            v.extend([(x+w*vy,y-w*vx,.081),(x-w*vy,y+w*vx,.081),(x+vx*s,y+vy*s,.081+l)])
            f.append((j,j+1,j+2))
    for col,(v,f)in leaves.items():geo(v,f,col)

def square_details():
    # 55_b shows the turf coming to a point where the drive meets the
    # dark inlay. 55_f shows the opposite edge and a lined litter basket.
    group('致广楼｜车道草坪转角绿篱','校园设施')
    corner=GUANG_LAWN
    end=(-333.914,29.875)
    bank=[corner,(-329.707,36.524),(-331.413,40.236),(-332.911,41.036),end]
    from ornamental import hedge
    from trees import tree,bush
    r=Random(559)
    # Wrap the clipped box around the corner of the driveway as in 55_b.
    # The second run and the shaped shrubs stay on the turf side of the kerb.
    hedge([(-332.983,31.808),(-331.064,32.734),(-329.319,33.62),(-328.779,34.109),
           (-329.036,34.583),(-330.129,35.315),(-330.976,36.624),(-331.704,38.501),
           (-332.134,39.698)],1.041,.133,.592,r,False,dense='court')
    for x,y,radius,h in [(-332.88,33.168,.596,.875),(-332.661,34.789,.666,.839),
                         (-332.5,36.489,.616,.869),(-331.097,34.532,.492,.733)]:
        bush(x,y,radius,h,.136)
    from site_sections import GUANG_HEDGE
    group('致广楼｜环道东侧弧形草坪与分段路缘','景观',
          {'依据':'校方致广楼照片中题字石与白字前方的草坪。外沿转角与绿篱宽度推估。'})
    letter_verge()
    for a,b in zip(GUANG_HEDGE,GUANG_HEDGE[1:]):
        bar((*a,.098),(*b,.098),.866,.107,'bankSoil')
    hedge(GUANG_HEDGE,1.122,.086,.731,r,False,dense='court')
    group('致广楼｜车道草坪压边与果皮箱','校园设施')
    for xx,yy,h in [(-338.33,46.76,10.21),
                    (-334.051,39.903,8.969),(-300.274,47.964,11.163),(-303.64,49.926,10.516)]:
        t=tree(xx,yy,h,'round')
        t.scale.x*=1.282;t.scale.y*=1.169
    # Rounded bushes in the rear of the grass strip, behind the low hedge.
    for i,(u,v,h)in enumerate([(-332.725,34.001,1.294),(-333.476,36.187,1.343),
                (-334.012,38.092,1.291),(-334.646,41.753,1.287),(-334.999,44.057,1.422)]):
        bush(u,v,.781+.047*(i%3),h,.071)
    slab(bank,-.011,.136,'lawn')
    for a,b in zip([end,*bank[:2]],bank[:3]):
        bar((*a,.122),(*b,.122),.102,.121,'edgeLime')
    x,y=GUANG_BOX
    box(x,y,.144,.688,.483,.102,'metal')
    box(x,y,.531,.558,.411,.811,'#BCC0B7')
    for s in (-1,1):
        box(x+s*.281,y,.624,.032,.478,.968,'silver')
        box(x,y+.208*s,.843,.409,.029,.14,'inset')
        box(x,y+s*.208,.433,.29,.019,.111,'#619080')
    box(x,y,1.067,.613,.504,.071,'brushed')
