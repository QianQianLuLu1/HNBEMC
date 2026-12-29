"""Visual reconstruction of the west entrance seen in panorama scene 43.
Location inferred from angles only. The actual current use is unconfirmed.
"""
from kit import *
from buildings import Wall
from random import Random
from site_sections import SHIXIN_FOLD,SHIXIN_EAVE,SHIXIN_STAIR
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
        geo(verts,quads,'white')
        bar(f.pos(u+a,3.161,z+.08),f.pos(u+c,3.161,t+.08),.045,.172,TILE)
        if i in (1,3,5):
            face([f.pos(u+a,3.16,z),f.pos(u+c,3.16,t),f.pos(u+profile[i+2][0],3.16,z)],'white')
    b(u,2.862,5.779,6.739,.546,.325,'white')
    for k,(x,z) in enumerate(profile):
        beam(f.pos(u+x,.028,z+.146),f.pos(u+x,3.196,z+.146),.039,'#A6A19E',7)
        for j in range(7):
            tint=('#746B5F','#817B70','#9B9282')[j%3]
            b(u+x+.041*(j-3),3.205,z+.025,.014,.017,.122+.047*sin(8.13*j),tint)
    for s in (-1,1):
        # Only the plate and its mounting hardware are clearly readable.
        b(u+s*2.809,2.632,4.157,.471,.042,2.473,'#A1ACB4')
        for n in range(13):
            b(u+s*2.809,2.657,5.191-.17*n,.151+.041*sin(n),.021,.053,'#4C5459')
            b(u+s*2.755,2.664,5.178-.17*n,.022,.019,.094,'#464A4F')
        for i in range(5):
            b(u+s*.111*i,3.221,6.487-.011*i*i,.058,.013,.037,'#5F7882')
    # The original plaque is too small for a reliable transcription.
    b(u,3.172,6.211,1.196,.062,.783,'#A8B7C3')
    # A plain circular relief and perimeter on the unlettered plate.
    for s in (-1,1):
        b(u+s*.59,3.208,6.213,.017,.022,.792,SILVER)
        b(u,3.208,6.211+s*.388,1.194,.023,.017,SILVER)
    beam(f.pos(u,3.206,6.27),f.pos(u,3.22,6.27),.132,'#758C92',20)
    beam(f.pos(u,3.22,6.27),f.pos(u,3.225,6.27),.112,'#C8D0CD',20)
    b(u,3.214,6.018,.677,.017,.017,'#718587')
    for t in (-3.09,3.09):
        cyl(*f.pos(u+t,3.152,5.542),.081,.144,'silver')
        beam(f.pos(u+t,3.141,5.507),f.pos(u+t,3.413,5.403),.063,'white')

def access(f,u):
    b=f.block
    landing,foot=2.687,9.743
    n=17;h=(PLINTH-.058)/n;run=(foot-landing)/n
    b(u,landing*.5,(PLINTH-.032)*.5,6.871,landing,PLINTH+.022,'#7B7972')
    b(u,landing*.5,PLINTH-.029,6.984,landing+.049,.076,STONE)
    for j in range(n):
        z=.061+(j+1)*h
        v=foot-j*run
        for s in (-1,1):
            b(u+s*2.048,v-.5*run,z/2,2.644,run+.002,z-.05,'#9B9491')
            b(u+s*2.048,v-.5*run+.014,z-.021,2.667,run+.031,.046,STONE)
            b(u+s*2.048,v+.016,z-.033,2.661,.036,.023,'#53504A')
            for k in range(3):b(u+s*2.048,v-.013-k*.017,z+.003,2.647,.007,.004,'#675F56')
    # Rest the ramp on a triangular masonry core.
    for s in (-1,1):
        X=u+s*.746
        face([f.pos(X,v,z) for v,z in [(foot,.056),(landing,.056),(landing,PLINTH+.033)]],'stone')
        bar(f.pos(X,foot,.029),f.pos(X,landing,PLINTH+.01),.036,.057,'#595750')
        for j in range(6):
            frac=j/5
            v=foot-.076-(foot-landing-.134)*frac
            z=.215+(PLINTH-.167)*frac
            x=u+s*SHIXIN_STAIR
            cyl(*f.pos(x,v,z+.474),.041,.973,'brushed',10)
            cyl(*f.pos(x,v,z+.004),.067,.122,'steel')
            if j<5:
                for k in range(1,11):
                    t=(j+k/11)/5
                    vv=foot-.076-(foot-landing-.134)*t
                    zz=.215+(PLINTH-.167)*t
                    cyl(*f.pos(x,vv,zz+.526),.014,.739,'silver',6)
                for k in (3,6,9):
                    t=(j+k/11)/5
                    vv=foot-.076-(foot-landing-.134)*t
                    zz=.215+(PLINTH-.167)*t
                    loop=[f.pos(x,vv+.089*cos(i*tau/12),zz+.596+.144*sin(i*tau/12))for i in range(12)]
                    for a,c in zip(loop,loop[1:]+loop[:1]):beam(a,c,.009,'brushed',4)
        for zz,r in ((.972,.041),(.844,.023),(.2,.024)):
            beam(f.pos(x,foot-.076,.215+zz),f.pos(x,landing+.058,PLINTH+.048+zz),r,'brushed')
            beam(f.pos(x,landing+.058,PLINTH+.048+zz),f.pos(x,1.2,PLINTH+.048+zz),r,'brushed')
        for v in (1.22,2.07):
            cyl(*f.pos(x,v,PLINTH+.54),.036,1.058,'brushed',10)
    for sign in (-1,1):
        for j in range(17):
            z=.061+(j+1)*h
            v=foot-j*run
            b(u+sign*2.654,v-.195,z+.003,.01,.393,.006,'#716A62')
            b(u+sign*1.423,v-.195,z+.003,.009,.393,.006,'#817769')
            b(u+sign*1.423,v+.002,z-.068,.008,.008,.11,'#87766A')
    for j in range(9):
        v=foot-j*(foot-landing)/9
        z=.058+j*(PLINTH+.028-.058)/9
        w=foot-(j+1)*(foot-landing)/9
        zz=.058+(j+1)*(PLINTH+.028-.058)/9
        face([f.pos(u+x,vv,t) for x,vv,t in ((-.751,v,z),(.751,v,z),(.751,w,zz),(-.751,w,zz))],'granite')
        bar(f.pos(u-.744,v,z+.003),f.pos(u+.744,v,z+.003),.011,.006,'#8D837B')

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
    box(125.935,176.689,.047,16.54,8.413,.031,'shixinCourt')
    box(125.64,176.928,.044,13.067,14.00,.029,'shixinCourt')
    box(121.09,186.402,.034,3.114,5.553,.021,'shixinCourt')
    for x in (119.002,123.78,128.435,132.203):box(x,176.675,.064,.009,8.3,.003,'#97938B')
    for y in (172.524,176.43,180.791):box(125.81,y,.064,16.283,.009,.003,'#97938B')
    for s in (-1,1):
        x=127.91;y=176.691+5.035*s
        cyl(x,y,.461,.739,.846,'#673526',32,.846)
        for z in (.102,.793,.202):cyl(x,y,z,.752+.123*z,.039,'#5D2D20',32)
        cyl(x,y,.872,.864,.14,'#9C492B',24)
        cyl(x,y,.948,.744,.036,'soil',24)
        cyl(x,y,1.29,.114,.73,'#67503D',12)
        bush(x,y,1.35,2.051,1.141)
        bush(x-.286,y+.181,1.031,1.659,1.401)
        x-=.733;y-=s*.848
        box(x,y,.535,.479,.479,.915,'silver')
        box(x,y,.994,.529,.529,.103,'steel')
        box(x,y,1.052,.364,.364,.037,'dark')
        for dy in (-.246,.246):box(x,y+dy,.544,.51,.037,.979,'#494442')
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
                  (133.46,191.386,9.31),(118.321,162.09,6.89)]:
        t=tree(x,y,h,'round' if h<8 else 'green')
        if h>8:t.scale.x*=1.23;t.scale.y*=1.16
    rng=Random(5841)
    for x0,x1,y0,y1 in [(122.4,132.15,157.13,169.78),(122.62,134.34,184.21,189.33),(132.36,134.18,166.61,172.18)]:
        for _ in range(round((x1-x0)*(y1-y0)*37)):
            x=rng.uniform(x0,x1);y=rng.uniform(y0,y1);z=rng.uniform(.09,.239)
            for k in range(4):
                a=2.399*k+z*118
                up=z*rng.uniform(.4,.99)
                x1a,y1a=x+.09*cos(a),y+.09*sin(a)
                face([(x-.014,y-.013,0),(x1a,y1a,up),(x+.014,y+.013,0)],
                    rng.choice(('#556D22','#5D732A','#809939','#9B9E47')))
    for j in range(9):
        bush(124.46+1.344*j,187.96+rng.random(),rng.uniform(.82,1.38),rng.uniform(.917,1.44))
    group('时新楼候选｜北侧停车','道路细节',{'停车位':'训练楼西侧','参考':'旧全景 43_b，车辆及位置为示意'})
    from mobility import sedan
    sedan(121.067,186.231,'white',yaw=pi/2+.071,z0=.044)
    flush()
