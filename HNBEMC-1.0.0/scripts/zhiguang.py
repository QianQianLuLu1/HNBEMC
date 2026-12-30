"""North wing of Zhiguang, based on the February 2026 facade and old scene 55."""
from kit import *
from site_sections import GUANG_PORCH
from finishes import course

ROSE='guangMosaic'
IVORY='porcelain'
ALU='#D8D7CE'
LINTEL='#EDEAE1'
EAST_RECESS=(9.896,27.365,1.914)
LEVELS=(3.971,7.559,11.392,15.041,18.788)
WINDOWS=(2.126,5.918,9.528,13.239,17.075,20.948)
def shell(pts,H):
    from buildings import Wall
    f=Wall(pts[-1],pts[0])
    assert 39.6<f.L<39.8 and f.c<-.99 and len(pts)==8
    course(ROSE,'#BA7768','#BA7162','#B3928B',.115,.078,.0031)
    # The first full prism spans the galleries. The open lower levels are
    # explicitly cut back to the diagonal wing, not painted onto a solid wall.
    east=Wall(pts[3],pts[4])
    lo,hi,depth=EAST_RECESS
    def recessed(outline):
        return outline[:4]+[east.pos(u,d,0)[:2] for u,d in
            [(lo,0),(lo,-depth),(hi,-depth),(hi,0)]]+outline[4:]
    slab(pts,18.341,H-.06,ROSE)
    slab(recessed(pts),10.94,18.341,ROSE)
    a=pts[-2]
    d=(a[0]-f.x)*f.s-(a[1]-f.y)*f.c
    meet=tuple(pt+(end-pt)*(-7.14/d)for pt,end in zip(pts[-1],a))
    recess=[meet]+[f.pos(u,v,0)[:2]for u,v in ((12.24,-7.14),(12.24,-1.58),(29.94,-1.58),(29.94,0))]
    core=pts[:-1]+recess
    porch=recess+[pts[-1]]
    slab(pts,-.14,.567,'granite')
    slab(core,.567,3.866,'trainingTile')
    slab(recessed(core),3.866,10.94,ROSE)
    for z in (3.95,7.55):
        slab(porch,z-.164,z+.10,IVORY)
    # Deep soffit girders run from solid rear wall to the front edge.
    for v in (-2.48,-4.84):
        for z in (3.62,7.18,10.77):
            left=-v*1.072
            f.block(.5*(12.26+left),v,z,12.26-left,.25,.245,'cream')
    for u in (8.4,10.6):
        for z in (3.62,7.18,10.77):f.block(u,-3.544,z,.26,7.11,.24,'cream')
    for z in (2.122,5.916,9.528):
        f.pane(10.1,-7.146,z,2.39,1.625,3,ALU,'glass3')
    b=Wall(f.pos(12.24,-7.14,0)[:2],f.pos(12.24,-1.58,0)[:2])
    for z in (2.122,5.916,9.528):
        b.pane(2.535,.018,z,1.966,1.624,3,ALU,'glass2')
    for z in (3.922,7.55):
        b.band(z,.107,.242,IVORY)

def diagonal(f,H):
    # Upper lights in the return. Keep the bottom of the open gallery clear.
    for z in (13.25,17.04):
        for u in (2.173,7.43,12.334):
            f.pane(u,.009,z,3.52,1.673,5,ALU,'glass2')
    for z in (7.57,3.97,11.4,15.04,H-1.27):f.band(z,.079,.257,IVORY)
    for z in (2.16,5.927,9.5):f.pane(2.01,.009,z,2.39,1.672,3,ALU,'glass')
    for u in (5.13,10.71,14.49):f.block(u,-.109,5.719,.435,.673,10.492,ROSE)

def window(f,u,d,z,w,h,n,rng,curtains=True):
    # Main pairs of sliding sashes, cream fabric and one narrow top light.
    b=f.block
    b(u,d+.015,z,w+.13,.046,h+.13,'inset')
    b(u,d+.052,z,w,.044,h,'glass2' if rng.random()>.45 else 'libGlaze')
    for i in range(n+1):
        b(u+w*(i/n-.5),d+.103,z,.052,.087,h+.063,ALU)
    for a in (-.5,.185,.5):
        b(u,d+.106,z+a*h,w+.066,.095,.057,ALU)
    b(u,d+.069,z-.5*h-.062,w+.16,.231,.071,'sillSand')
    if curtains:
        c=rng.choice(('#A5A29E','#B0B6B1','#8E9896','#C5C6B8'))
        for j in range(n):
            if rng.random()>.75:continue
            for k in range(5):
                a=u-w/2+(j+(k+.5)/5)*w/n
                b(a,d+.079+.004*(k%2),z-.153*h,w/n/5+.002,.006,h*.65,c if k%2 else '#B7B4AE')

def ac(f,u,v,z,pair=False):
    # Repeated frames and independent stacked condensers with a return pipe.
    from campus_arch import condenser
    class Offset:
        def pos(self,a,b,h):return f.pos(a,b+v,h)
        def block(self,a,b,h,*p):f.block(a,b+v,h,*p)
    g=Offset()
    condenser(g,u,z)
    if pair:
        condenser(g,u,z+.653)
        for d in (-1,1):g.block(u+d*.439,.419,z+.327,.038,.067,1.263,'brushed')
    route=[(u+.402,.29,z+.19),(u+.58,.088,z+.21),(u+.807,.083,z+.445),
           (u+.883,.071,z+.76),(u+.893,.071,z+1.14)]
    for a,b in zip(route,route[1:]):beam(g.pos(*a),g.pos(*b),.022,'rainPipe',7)

def front(f,H,rng):
    b=f.block
    # Two upper floors. The long windows at both ends are wider than the four
    # central bays. Exterior air conditioning follows the visible stacks.
    for j,z in enumerate((13.239,17.075)):
        for i,(u,w) in enumerate(((6.58,5.839),(14.76,2.723),(19.23,2.765),
                                   (23.69,2.787),(28.09,2.812),(34.74,5.817))):
            window(f,u,0,z,w,1.69,8 if i in (0,5) else 3,rng,j==1 or i%3!=2)
    for z in (11.392,15.041,18.788):f.band(z,.073,.272,IVORY)
    for z in (3.971,7.559):
        f.band(z,.22,.303,IVORY)
        b(15.022,-.114,z+.341,30.044,.447,.452,ROSE)
        b(15.022,-.114,z-.241,30.044,.447,.219,ROSE)
    for u,w in ((.648,1.296),(12.621,.762),(21.379,.762),(29.931,.671)):
        b(u,-.284,7.39,w,.591,7.46,ROSE)
        b(u,-.262,2.167,w,.566,3.299,'trainingTile')
        for z in (3.971,7.559):b(u,.025,z,w+.01,.137,.295,IVORY)
    for z in (2.13,5.915,9.513):
        for u in (14.77,19.24,23.69,28.13):
            if z<3 and u<22:continue
            window(f,u,-1.586,z,2.788,1.604,3,rng,z>8)
            if z<7:
                for k in range(15):b(u+(k-7)*.188,-1.394,z,.017,.021,1.593,'steel')
        window(f,34.746,0,z,5.82,1.673,8,rng,z>3)
    # Travertine ledges beside the cooler white tile return.
    for z in (3.971,7.559,11.392,15.041):
        b(34.809,.285,z-.099,9.784,.784,.46,'trainingTile')
        b(34.809,.323,z+.149,9.861,.84,.088,'stone')
    for u,z,dual in [(9.02,11.939,0),(14.062,15.786,0),(19.95,15.74,1),(19.978,11.919,1),
                      (21.307,12.11,0),(24.323,15.807,0),(27.289,15.727,1),(28.891,11.94,1),
                      (32.434,15.938,1),(32.409,12.168,1),(32.388,8.187,1),(31.874,4.558,1)]:
        ac(f,u,.009,z,dual)
    for u,z in ((15.16,8.419),(17.601,9.074),(24.59,8.425),(26.07,9.015),(24.84,4.819),(26.48,4.873),(22.74,1.019)):
        ac(f,u,-1.58,z)
    b(f.L/2,-.08,H+1.374,f.L+.836,1.015,.231,LINTEL)
    b(f.L/2,-.08,H+1.596,f.L+.936,1.098,.216,'granite')
    for i in range(10):
        b(.296+(f.L-.592)*i/9,-.028,H+.876,.335,.319,.994,IVORY)
    b(7.705,-4.321,H+1.479,4.86,3.707,2.963,'trainingStone')
    b(7.705,-4.321,H+2.982,4.966,3.75,.102,LINTEL)
    entry(f)

def south_lights(f,j,rng):
    # The flight survey looking north shows four sets of wide sliding
    # lights above the buff ground floor, with a narrow stair at the end.
    z=WINDOWS[j]
    for i,u in enumerate((6.074,17.759,29.251,40.896)):
        w=6.378 if j else 5.757
        if j==0:
            for s in (-1,1):window(f,u+1.761*s,0,z,2.497,1.761,3,rng,False)
        else:
            window(f,u,0,z,w,1.733,8,rng)
            for s in (-1,1):
                if (i,j,s) in ((1,5,-1),(2,2,1),(3,3,-1),(0,4,-1)):continue
                ac(f,u+s*2.754,.013,LEVELS[j-1]+.514)
    if j==0:
        for u in (1.417,12.227,23.48,35.13,46.063):
            f.block(u,.043,z,.378,.133,3.509,'cream')
    if j==1:
        for u in (1.883,12.274,23.521,34.917,45.884):
            f.block(u,.018,11.324,.071,.048,21.746,'#DAC3AE')

def stadium_side(f,H,rng):
    b=f.block
    f.band(.265,.181,.537,'stone')
    if f.s>.99:
        lo,hi,depth=EAST_RECESS
        span=hi-lo
        mid=(lo+hi)/2
        for z in LEVELS:
            if 4.31<z<18.25:
                for u,w in ((lo/2,lo),(hi+(f.L-hi)/2,f.L-hi)):
                    b(u,.037,z,w+.023,.13,.284,IVORY)
                b(mid,-depth+.048,z,span,.164,.266,IVORY)
                for u in (lo,hi):b(u,-depth/2,z,.108,depth,.269,IVORY)
            else:f.band(z,.124,.282,IVORY)
        b(mid,-depth/2,3.97,span,depth+.117,.229,'sillSand')
        b(mid,-depth/2,18.321,span+.06,depth+.273,.212,IVORY)
        for j,z in enumerate(WINDOWS[:5]):
            d=-depth if j else 0
            for i in (0,1):
                u=lo+(i+.5)*span/2
                window(f,u,d,z,4.637,1.766,6,rng)
                if j:
                    b(u,d+.451,z-1.541,6.918,1.01,.137,'sillSand')
                    for t in (-1,1):ac(f,u+t*2.782,d+.072,z-1.164,j==2 and i!=1)
        for u in (lo+.188,hi-.188):
            cyl(*f.pos(u,-depth+.145,11.264),.077,14.195,'rainPipe',8)
    else:
        for z in LEVELS:f.band(z,.119,.287,IVORY)
        if f.c>.99 and f.L>40:
            for j in range(5):south_lights(f,j,rng)
        else:
            # Broad western windows above the lower ledges, facing East Lake.
            f.band(H+.264,.22,.587,ROSE)
            f.band(H+.566,.31,.115,'sillSand')
            if f.s<-.99:
                for j,z in enumerate(WINDOWS[:5]):
                    for i,u in enumerate((4.62,14.328,23.705)):
                        window(f,u,0,z,5.655 if i!=1 else 4.992,1.713,7,rng)
                    if j:
                        for u in (8.722,10.046,18.706):
                            ac(f,u,.02,LEVELS[j-1]+.556,j==3 and u==8.722)
                for z in LEVELS[:3]:f.band(z,.613,.242,'trainingTile')
            else:
                for j,z in enumerate(WINDOWS[:5]):
                    window(f,4.509,0,z,3.737,1.546,5,rng)
                    window(f,10.425,0,z+.334,3.897,.782,4,rng)
                    if j:ac(f,6.711,.01,z-1.267)
    for u in (.349,f.L-.314):
        cyl(*f.pos(u,.137,H/2),.054,H,'rainPipe',9)
        for z in LEVELS:cyl(*f.pos(u,.137,z+.165),.072,.086,'brushed',9)

def sixth(upper,H,rng):
    # The roof perimeter on the stadium wing is the mapped building:part.
    # Its west edge steps back from the five-storey front on the lake.
    from buildings import Wall
    slab(upper,H+.046,H+3.361,ROSE)
    slab(upper,H+3.361,H+3.496,'terrace')
    for a,c in zip(upper,upper[1:]+upper[:1]):
        f=Wall(a,c)
        f.band(H+3.032,.112,.302,IVORY)
        f.band(H+3.805,.167,.697,ROSE)
        f.band(H+4.187,.291,.102,'sillSand')
        if f.c>.99 and f.L>40:
            south_lights(f,5,rng)
        elif f.s>.99 and f.L>30:
            for u in (13.86,23.461):
                window(f,u,0,WINDOWS[5],5.118,1.755,6,rng)
                for t in (-1,1):ac(f,u+t*2.839,.036,19.324)
        elif f.L>6.1:
            n=max(1,round(f.L/8.74))
            for j in range(n):
                window(f,(j+.5)*f.L/n,.0,WINDOWS[5],min(5.591,f.L/n-.984),1.642,6,rng)
    # One white access core and a short vent, visible above the long façade.
    x,y=-300.674,-5.932
    box(x,y,H+5.194,5.713,3.832,3.393,'plaster')
    box(x,y,H+6.962,6.023,4.081,.179,'trainingTile')
    box(x,y-1.944,H+4.748,1.237,.092,2.381,'steel')
    for i in range(8):
        box(x,y-2.008,H+5.364-i*.067,.932,.07,.034,'metal')
    for u in (-303.268,-297.986):
        cyl(u,y+.533,H+6.147,.186,5.348,'brushed',12)
        cyl(u,y+.533,H+8.814,.27,.119,'steel',12)

def entry(f):
    from forecourt import brush
    u,w,d,top=GUANG_PORCH
    b=f.block
    b(u,1.931,.304,31.426,4.226,.563,'granite')
    for j in range(4):
        b(u,4.183+j*.364,.325-j*.054,31.492+j*.256,.373,.517-j*.108,'granite')
        b(u,4.323+j*.364,.587-j*.108,31.446+j*.256,.05,.009,'stone')
    # Exposed edge of the inclined accessible approach at the east end.
    for t in (-.815,.815):
        a=f.pos(.73,4.421+t,1.409);p=f.pos(-5.003,4.421+t,.934)
        beam(a,p,.036,'brushed',8)
        for k in range(6):
            v=Vector(a).lerp(Vector(p),k/5)
            cyl(v.x,v.y,v.z-.41,.034,.829,'brushed',8)
    bar(f.pos(.798,4.421,.451),f.pos(-5.131,4.421,-.024),1.84,.255,'granite')
    start=-1.501
    span=d-start
    # Canopy and recessed coffers, as seen from the older garden panorama.
    b(u,(start+d)/2,top-.402,w*2,span,.781,IVORY)
    for i in range(6):b(u-w+.068+(w*2-.136)*i/5,(start+d)/2,top-.881,.131,span,.21,LINTEL)
    for j in range(5):b(u,start+.074+(span-.148)*j/4,top-.881,w*2,.145,.217,LINTEL)
    for i in range(13):
        b(u-w+(i+.5)*2*w/13,d,top-.53,2*w/13-.01,.186,1.094,IVORY)
    for sign in (-1,1):
        x=u+sign*(w-.974)
        cyl(*f.pos(x,d-.584,2.596),.338,4.086,'#7C4239',20)
        cyl(*f.pos(x,d-.584,.782),.402,.461,'granite',20)
        cyl(*f.pos(x,d-.584,4.492),.393,.325,'#7C4239',20)
    f.pane(u,-1.356,2.173,8.376,3.156,9,'steel','glass3',.735)
    for sign in (-1,1):
        for i in range(24):
            x=u+sign*(.613+i*.146)
            b(x,-1.109,1.873,.027,.049,2.57,'steel')
            if i<23:
                for j in range(6):
                    z=.667+j*.399
                    beam(f.pos(x,-1.104,z),f.pos(x+sign*.146,-1.104,z+.352),.009,'silver',4)
                    beam(f.pos(x,-1.104,z+.352),f.pos(x+sign*.146,-1.104,z),.009,'silver',4)
    for i in range(4):b(u,-1.106,.62+i*.84,8.059,.02,.027,'silver')
    b(u,-.993,3.629,7.751,.08,.714,'#762434')
    for i in range(2):b(u,-.942,3.311+i*.63,7.623,.018,.02,'#DFBC81')
    for j,c in enumerate('致广楼'):
        v=u-.217+(j-1)*2.509
        t=brush(c,*f.pos(v,d-.305,6.617),1.572,'#E1D6BD',f.rot,.037)
        t['楼名依据']='校方 2026-02 航拍。旧全景 55 仅用于核对廊下结构，楼名已更新。'
        for k in (-1,1):
            b(v+k*.397,d-.42,6.39,.041,.043,1.63,'steel')
            beam(f.pos(v+k*.397,d-.42,6.884),f.pos(v+k*.397,d-1.117,5.652),.027,'steel',6)
    for z in (5.767,6.336):b(u-.217,d-.427,z,6.79,.049,.047,'steel')
    # Exposed canopy soffit, stone joints, light fittings and worn column collars.
    for j in range(4):
        for i in range(5):
            x=u+(i-2)*2.103
            t=start+.742+1.518*j
            b(x,t,top-.818,1.974,1.329,.068,'#B9B8AD')
            if j%2 and i%2==0:
                b(x,t,top-.901,.719,.218,.104,'brushed')
                b(x,t,top-.967,.676,.194,.027,'frost')
    for s in (-1,1):
        x=u+s*(w-.974)
        for z,rad,hgt in ((.559,.442,.12),(.957,.394,.104),(1.066,.367,.106),(4.371,.378,.09),(4.478,.411,.11)):
            cyl(*f.pos(x,d-.584,z),rad,hgt,'stoneCourse',24)
        b(u+s*.742,-1.012,1.981,.043,.093,1.128,'brushed')
    for j in range(33):
        b(u+(j-16)*.928,3.764,.588,.012,1.069,.006,'#88776C')
    for x in (1.232,11.816,30.426,39.345):
        b(x,.112,15.166,.042,.084,8.248,'rainPipe')
        for z in (11.68,14.236,15.777,17.516,19.032):
            b(x,.131,z,.092,.097,.051,'steel')

