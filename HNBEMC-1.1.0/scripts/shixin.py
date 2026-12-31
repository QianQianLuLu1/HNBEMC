"""Visual reconstruction of the west entrance seen in panorama scene 43.
Location inferred from angles only. The actual current use is unconfirmed.
"""
from kit import *
from buildings import Wall
from random import Random
from site_sections import (SHIXIN_FOLD,SHIXIN_EAVE,SHIXIN_STAIR,SHIXIN_STEP_U,SHIXIN_RAMP,
    SHIXIN_FOOT,SHIXIN_FLOOR,SHIXIN_PLAQUE,SHIXIN_POST,shixin_rail)
TILE='trainingTile'
BLUE='trainingBlue'
STONE='trainingStone'
SILVER='brushed'
PLINTH=2.254
COL='教学与实训'
def ribbon(f,u,width,lo,hi,n,grille=False):
    b=f.block
    mid=(lo+hi)*.5
    b(u,.048,mid,width+.177,.118,hi-lo+.144,'inset')
    for k in range(n):
        t=u+width*((k+.5)/n-.5)
        b(t,.098,mid,width/n-.023,.051,hi-lo,'glassSilver' if (k+int(u*10))%7<2 else 'libGlaze')
        if k%7==2 and hi>6:
            b(t,.152,mid-.15,width/n-.032,.068,hi-lo-.39,'dark')
            b(t-.11,.196,mid-.16,width/n-.264,.049,hi-lo-.436,'glass')
    for k in range(n+1):
        b(u+width*(k/n-.5),.166,mid,.049,.089,hi-lo+.044,'silver')
    for z in (lo,hi-.353,hi):b(u,.168,z,width+.124,.095,.051,'silver')
    b(u,.145,lo-.073,width+.24,.294,.095,'#CBC8C1')
    if grille:
        for z in (lo+.094,hi-.046,hi-.539,lo+.31):
            b(u,.225,z,width+.169,.053,.028,'silver')
        n=round(width/.129)
        for j in range(n+1):b(u+width*(j/n-.5),.215,mid,.017,.033,hi-lo,'#97A0A1')
        for k in range(3):
            x=u+width/3*(k-1)
            b(x,.082,1.524,1.861,.144,.46,'inset')
            for j in range(5):b(x,.152,1.352+.084*j,1.842,.103,.031,'silver')

def wing(f,h):
    # Two-storey low wing visible to the right of the entry court.
    b=f.block
    f.band(h+.145,.22,.596,BLUE)
    f.band(h-.238,.235,.139,'white')
    f.band(3.562,.884,.492,TILE)
    f.band(.401,.161,.293,'#343B41')
    n=10;gap=f.L/n
    for i in range(n+1):
        u=gap*i
        b(u,.183,h/2,.345,.449,h,TILE)
        b(u,.24,3.536,.421,.83,.428,TILE)
        if i>=n:continue
        for z,height in ((2.32,.673),(4.403,.617),(6.017,.453)):
            t=u+gap/2
            b(t,.069,z,gap-.39,.169,height,'steel')
            for k in range(6):
                b(t+(k-2.5)*(gap-.51)/6,.162,z,(gap-.57)/6-.046,.03,height-.081,'glass3')
            if z>5.2:
                for k in range(23):
                    b(t+(k-11)*.138,.212,z,.025,.032,height+.06,'white')
    for i in range(5):
        b((i+.5)*f.L/5,.233,h-.4,.24,.283,.184,'metal')

def canopy(f,u):
    # Concrete folded plates. The free edge is serrated and each valley
    # drains out over the two outer square columns.
    b=f.block
    b(u,1.24,5.789,6.804,2.73,.184,'cream')
    b(u,1.318,5.58,5.853,2.49,.242,'#524C42')
    for s in (-1,1):
        b(u+s*2.808,2.189,3.897,.57,.643,3.309,'stoneCourse')
        b(u+s*2.808,2.208,3.011,.612,.69,1.49,'#635F57')
        b(u+s*2.808,2.237,5.48,.774,.867,.49,'stone')
        b(u+s*2.81,1.127,3.862,.231,2.212,3.059,'glass3')
        for i in range(5):b(u+s*2.906,.18+.414*i,3.87,.065,.072,3.113,'metal')
    b(u,.135,3.829,5.637,.267,3.175,'dark')
    for j in range(6):
        t=u+.905*(j-2.5)
        b(t,.267,3.809,.906,.093,3.032,'lobby')
        b(t,.319,3.575,.889,.018,.051,'lacquer')
        b(t-.45,.312,3.815,.056,.127,3.152,'#303537')
    for h in (2.326,4.741,5.362):b(u,.324,h,5.463,.126,.115,'darkBronze')
    for x in (-.117,.117):
        b(u+x,.436,3.423,.034,.041,.775,'brushed')
        for h in (3.095,3.754):b(u+x,.393,h,.047,.109,.047,'brushed')
    for s in (-1,1):
        b(u+2.808*s,2.576,4.18,.48,.064,2.052,'#B7B6AD')
        for i in range(4):
            cyl(*f.pos(u+2.659*s,2.616,3.26+i*.579),.015,.031,'brushed')
    for k in range(5):cyl(*f.pos(u+(k-2)*1.04,1.912,5.438),.11,.05,'frost',16)
    profile=SHIXIN_FOLD
    for i,((a,z),(c,t)) in enumerate(zip(profile,profile[1:])):
        verts=[f.pos(u+x,y,w+top) for top in (-.109,.121)
            for x,y,w in ((a,.064,z),(c,.064,t),(c,3.165,t),(a,3.165,z))]
        # The wall's outward axis reverses handedness relative to XY.
        geo(verts,[face[::-1] for face in quads],'white')
        bar(f.pos(u+a,3.161,z+.08),f.pos(u+c,3.161,t+.08),.045,.172,TILE)
        if i in (1,3,5):
            face([f.pos(u+a,3.16,z),f.pos(u+c,3.16,t),f.pos(u+profile[i+2][0],3.16,z)],'white')
    b(u,2.862,5.779,6.739,.546,.325,'white')
    for k,(x,z) in enumerate(profile):
        beam(f.pos(u+x,.028,z+.146),f.pos(u+x,3.196,z+.146),.039,'#A6A19E',7)
        for j in range(7):
            tint=('#746B5F','#817B70','#9B9282')[j%3]
            b(u+x+.041*(j-3),3.205,z+.025,.014,.017,.122+.047*sin(8.13*j),tint)
    # The thin fascia continues below the valleys of the folded roof.
    b(u,3.084,5.472,6.674,.157,.823,'white')
    b(u,2.86,5.091,6.678,.589,.078,'#A9A498')
    for s in (-1,1):
        # Only the plate and its mounting hardware are clearly readable.
        b(u+s*2.809,2.632,4.157,.471,.042,2.473,'#A1ACB4')
        for n in range(13):
            b(u+s*2.809,2.657,5.191-.17*n,.151+.041*sin(n),.021,.053,'#4C5459')
            b(u+s*2.755,2.664,5.178-.17*n,.022,.019,.094,'#464A4F')
        for i in range(5):
            b(u+s*.111*i,3.221,SHIXIN_PLAQUE+.276-.011*i*i,.058,.013,.037,'#5F7882')
    # The original plaque is too small for a reliable transcription.
    cz=SHIXIN_PLAQUE
    b(u,3.172,cz,1.196,.062,.783,'#A8B7C3')
    # A plain circular relief and perimeter on the unlettered plate.
    for s in (-1,1):
        b(u+s*.59,3.208,cz+.002,.017,.022,.792,SILVER)
        b(u,3.208,cz+s*.388,1.194,.023,.017,SILVER)
    beam(f.pos(u,3.206,cz+.059),f.pos(u,3.22,cz+.059),.132,'#758C92',20)
    beam(f.pos(u,3.22,cz+.059),f.pos(u,3.225,cz+.059),.112,'#C8D0CD',20)
    b(u,3.214,cz-.193,.677,.017,.017,'#718587')
    for t in (-3.09,3.09):
        cyl(*f.pos(u+t,3.152,5.542),.081,.144,'silver')
        beam(f.pos(u+t,3.141,5.507),f.pos(u+t,3.413,5.403),.063,'white')

def access(f,u):
    b=f.block
    landing,foot=2.687,SHIXIN_FOOT
    n=17;floor=SHIXIN_FLOOR;h=(PLINTH-floor)/n;run=(foot-landing)/n
    b(u,landing*.5,(PLINTH-.084)/2,6.871,landing,PLINTH-.084,'#7B7972')
    b(u,landing*.5,PLINTH-.042,6.984,landing,.084,STONE)
    # Keep the upper landing centred on the existing doors. Each run tapers
    # very slightly towards the measured foot, with a stone riser under the
    # central slope. A stepped cross section replaces buried, overlapping boxes.
    def point(s,outer,v,z):
        t=(foot-v)/(foot-landing)
        off=shixin_rail(s,t)+s*.067 if outer else SHIXIN_STEP_U*(1-t)+s*SHIXIN_RAMP
        # 43_l and 43_b show the first foot at court level beside the riser.
        # Splay the stone return around its base, ending at the next riser.
        if outer:off-=s*.206*max(0.,1.-(foot-v)/run)
        return f.pos(u+off,v,z)
    for s in (-1,1):
        profile=[(foot,floor)]
        for j in range(n):
            v=foot-j*run;w=v-run;z=floor+h*(j+1)
            profile.extend([(v,z),(w,z)])
            a=point(s,False,v,z-.022)
            c=point(s,True,v,z-.022)
            bar(a,c,.024,.038,STONE)
            for k in range(3):
                y=v-.018-.015*k
                bar(point(s,False,y,z+.002),point(s,True,y,z+.002),.006,.004,'#504B45')
            for t in (.27,.68):
                def seam(y,zz):return tuple(a*(1-t)+c*t for a,c in zip(point(s,False,y,zz),point(s,True,y,zz)))
                bar(seam(v,z+.001),seam(w,z+.001),.008,.003,'#776961')
                bar(seam(v+.002,z-.032),seam(v+.002,z-h),.009,.006,'#706557')
        profile.extend([(landing,floor),(foot-run,floor)])
        length=len(profile)
        verts=[point(s,side,*p) for side in (False,True) for p in profile]
        faces=[(i,(i+1)%length,(i+1)%length+length,i+length) for i in range(length)]
        # Each tread and riser is visible from the heel below the landing.
        # An explicit fan avoids the nearly collinear triangles produced by
        # ear clipping the repeated stair nosings on the two tapered flanks.
        heel=length-2
        sections=[(0,1,2,heel+1),(heel,heel+1,2)]
        sections.extend((heel,i,i+1) for i in range(2,heel-1))
        for side in sections:
            faces.append(side[::-1])
            faces.append(tuple(length+i for i in side))
        if s==1:faces=[a[::-1] for a in faces]
        geo(verts,faces,STONE)
    # Partition the central surface like the double row of granite in 43_l.
    def ramp(t,side,zoff=0):
        return f.pos(u+SHIXIN_STEP_U*(1-t)+side*SHIXIN_RAMP,foot-t*(foot-landing),
                     floor+h+t*(PLINTH-floor-h)+zoff)
    base=[point(s,False,d,floor) for d in (foot,landing) for s in (-1,1)]
    verts=[base[i] for i in (0,1,3,2)]+[ramp(t,d) for t,d in [(0,-1),(0,1),(1,1),(1,-1)]]
    geo(verts,quads,'granite')
    bar(ramp(0,0,.002),ramp(1,0,.002),.009,.004,'#8D837B')
    for j in range(9):
        t=j/9
        bar(ramp(t,-1,.002),ramp(t,1,.002),.008,.004,'#8D837B')
    for s in (-1,1):
        bar(ramp(0,s,.002),ramp(1,s,.002),.014,.009,'#716A62')
        def depth(t):
            return SHIXIN_POST-(SHIXIN_POST-landing-.058)*t
        def rail(t,dz,dv=0):
            return f.pos(u+shixin_rail(s,t),depth(t)+dv,
                         .215+(PLINTH-.167)*t+dz)
        for j in range(6):
            t=j/5
            # Depth is measured in the wall's local frame. A world Y value
            # here would place the bottom of each post far below the grade.
            k=1+int((foot-depth(t))/run)
            assert 1<=k<=n
            low=floor if j==0 else floor+k*h
            top=rail(t,.972)[2]
            x,y,_=rail(t,0)
            cyl(x,y,(low+top)*.5,.041,top-low,'brushed',12)
            # Allow for the 12 mm projection of the next nosing.
            cyl(x,y,low+.058,.052,.116,'steel',12)
            if j==5:continue
            for k in range(1,11):
                t=(j+k/11)/5
                cyl(*rail(t,.526),.014,.739,'silver',6)
                if k in (3,6,9):
                    loop=[rail(t,.596+.144*sin(i*tau/12),.089*cos(i*tau/12))for i in range(12)]
                    for a,c in zip(loop,loop[1:]+loop[:1]):beam(a,c,.009,'brushed',4)
        for zz,r in ((.972,.041),(.844,.023),(.2,.024)):
            beam(rail(0,zz),rail(1,zz),r,'brushed')
            beam(rail(1,zz),f.pos(u+s*SHIXIN_STAIR,1.2,PLINTH+.048+zz),r,'brushed')
        for v in (1.22,2.07):
            cyl(*f.pos(u+s*SHIXIN_STAIR,v,PLINTH+.54),.036,1.058,'brushed',10)

def build(record):
    H=record['height'];pts=record['points']
    B.props.update({'全景':'校方 scene43，朝向推算见 reports/时新楼方位复核.json','位置推测':True})
    slab(pts,0,H,TILE)
    slab(pts,H,H+.238,'terrace')
    for a,b in zip(pts,pts[1:]+pts[:1]):
        w=Wall(a,b)
        w.block(w.L/2,-.079,(SHIXIN_EAVE+H-.191)/2,w.L+.055,.231,SHIXIN_EAVE-H+.183,TILE)
        w.block(w.L/2,-.074,SHIXIN_EAVE-.083,w.L+.093,.289,.167,'stone')
    sides=[Wall(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]
    front=min(sides,key=lambda f:f.s)
    for f in sides:
        b=f.block
        f.band(.507,.21,1.014,'#706D65')
        f.band(1.065,.34,.111,'#BBBAB1')
        if f is front:
            # Blue corner strips, square ceramic tiling, high ribbon windows.
            u=f.L*.5
            for s in (-1,1):
                b(u+s*11.181,.117,5.19,.301,.265,10.09,BLUE)
                ribbon(f,u+s*7.136,7.437,2.908,4.663,10,True)
                ribbon(f,u+s*7.136,7.437,7.28,9.039,10)
            ribbon(f,u,6.116,7.28,9.039,8)
            b(u,.864,SHIXIN_EAVE-.311,f.L+1.478,1.954,.216,'white')
            b(u,1.795,SHIXIN_EAVE-.132,f.L+1.541,.141,.264,'white')
            b(u,1.812,SHIXIN_EAVE+.014,f.L+1.612,.183,.042,'#AAA8A0')
            for x in (-10.87,-8.96,-6.48,-3.201,.09,3.264,6.48,8.964,10.886):
                b(u+x,.858,SHIXIN_EAVE-.423,.015,1.859,.011,'#A5A59F')
            for x in (-10.78,-3.461,3.461,10.78):
                cyl(*f.pos(u+x,.677,SHIXIN_EAVE-.461),.084,.046,'frost',12)
            for x in (-11.15,11.15):cyl(*f.pos(u+x,.216,5.715),.062,10.178,BLUE,10)
        else:
            units=7 if f.L>30 else 4
            step=f.L/units
            for j in range(units):
                ribbon(f,(j+.5)*step,step-.813,2.88,4.649,7,False)
                ribbon(f,(j+.5)*step,step-.813,7.281,9.043,7)
            for u0 in (.34,f.L-.33):cyl(*f.pos(u0,.211,H*.5),.072,H,'silver',8)
            f.band(H+.205,.34,.31,BLUE)
            f.band(H+.399,.397,.083,'white')
    flush()
    group('时新楼候选｜折板雨棚和下部门厅',COL,{'细部依据':'43_l.jpg、43_b.jpg。墙牌的字只示意排布'})
    canopy(front,front.L*.5)
    group('时新楼候选｜花岗石台阶、坡道和金属栏杆',COL)
    access(front,front.L*.5)
    flush()

def garden():
    from trees import bush,tree
    group('时新楼候选｜西侧门坪、花箱和步道','景观')
    from finishes import plain
    plain('shixinCourt','#746E65','#C8BCB1',.68,69,.018,.844)
    # The apron joins the photographed grass corners on 43_f and 43_r.
    slab([(115.785,173.076),(119.294,173.076),(119.294,169.928),(132.290,169.928),
          (132.290,173.076),(134.205,173.076),(134.205,179.712),(132.290,179.712),
          (132.290,183.928),(119.294,183.928),(119.294,179.712),(115.785,179.712)],
          .029,SHIXIN_FLOOR,'shixinCourt')
    slab([(119.294,183.928),(122.26,183.928),(122.26,189.1785),(119.294,189.1785)],
          .029,.0445,'shixinCourt')
    for x in (119.302,123.78,128.435,132.203):box(x,176.359,.064,.009,6.43,.003,'#97938B')
    for y in (173.174,176.43,179.541):box(125.81,y,.064,16.283,.009,.003,'#97938B')
    for s in (-1,1):
        x=127.91;y=176.691+5.035*s
        cyl(x,y,.474,.739,.82,'#673526',32,.846)
        for z in (.102,.793,.202):cyl(x,y,z,.752+.123*z,.039,'#5D2D20',32)
        cyl(x,y,.872,.864,.14,'#9C492B',24)
        cyl(x,y,.948,.744,.036,'soil',24)
        cyl(x,y,1.29,.114,.73,'#67503D',12)
        beam((x,y,1.112),(x-.286,y+.181,1.49),.059,'#67503D',9)
        bush(x,y,1.35,2.051,1.141)['枝托']='#67503D'
        bush(x-.286,y+.181,1.031,1.659,1.401)['枝托']='#67503D'
        x-=.733;y-=s*.848
        box(x,y,.535,.479,.479,.915,'silver')
        box(x,y,.994,.529,.529,.103,'steel')
        box(x,y,1.052,.364,.364,.037,'dark')
        for dy in (-.246,.246):box(x,y+dy,.549,.51,.037,.97,'#494442')
        box(x-.245,y,.828,.032,.396,.118,'#293435')
        for a in (0,tau/3,2*tau/3):
            def icon(v,w):return (x-.253,y+v*cos(a)-w*sin(a),.571+v*sin(a)+w*cos(a))
            face([icon(v,w)for v,w in [(-.041,.082),(.042,.082),(.042,.099),(.099,.061),(.043,.024),(.043,.043),(-.065,.043)]],'#375F63')
        box(x-.254,y,.386,.013,.245,.014,'#48635F')
        for k in (-1,1):
            box(x+k*.157,y,.117,.071,.296,.106,'#413D36')
    for k in range(27):
        rng=Random(4921+k)
        v=Vector((rng.uniform(119.75,125.90),rng.uniform(173.254,179.877),.066))
        phi=rng.uniform(0,tau)
        for j in range(rng.randint(3,19)):
            phi+=rng.uniform(-.48,.48)
            q=v+Vector((cos(phi),sin(phi),0))*rng.uniform(.031,.154)
            bar(v,q,rng.uniform(.002,.0055),.0013,'#827A70' if j%3 else '#9C9488')
            v=q
    for x,y,h in [(125.5,190.6,13.6),(119.4,196.8,15.24),(130.35,196.11,14.25),
                  (125.8,199.31,11.74),(128.43,191.981,10.42),(134.07,197.93,14.96),(118.01,190.95,11.53),
                  (133.46,191.386,9.31),(122.488,160.192,6.23)]:
        t=tree(x,y,h,'round' if h<8 else 'green')
        if h>8:t.scale.x*=1.23;t.scale.y*=1.16
    import verge_grass
    verge_grass.planted()
    rng=Random(5841)
    for j in range(9):
        bush(124.46+1.344*j,187.96+rng.random(),rng.uniform(.82,1.38),rng.uniform(.917,1.44))
    group('时新楼候选｜北侧停车','道路细节',{'停车位':'训练楼西侧','参考':'旧全景 43_b，车辆及位置为示意'})
    from mobility import sedan
    sedan(121.067,186.231,'white',yaw=pi/2+.071,z0=.044)
    flush()
