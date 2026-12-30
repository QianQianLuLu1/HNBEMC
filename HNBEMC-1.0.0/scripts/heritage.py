"""南向旧教学楼的石门廊及一教学楼中央高窗。两期影像分别保留。"""
from kit import *
from forecourt import brush
from campus_arch import wire_bundle
from finishes import plain
import random

def fittings():
    if 'tongueGranite' in MAT:return
    plain('tongueGranite','#A6A59B','#D8D1BC',2.4,244,.0027,.51)
    plain('plinthGranite','#2B2728','#625145',3.31,177,.002,.32)
    plain('oldRender','#8F3027','#B94432',.53,129,.0046,.85)
    plain('recessBrown','#160E0B','#4A372B',8.52,193,.004,.46)
    plain('lintelDust','#8F8270','#BEAC95',1.3,93,.004,.72)

def entry(f,first):
    from offices import office_windows
    fittings()
    u=f.L*.5
    def p(x,d,z):return f.pos(u+x,d,z)
    def b(x,*v):f.block(u+x,*v)
    half=4.23 if first else 3.475
    d=2.87
    base=.245 if first else .488
    soffit=3.67 if first else 3.88
    slabtop=4.04 if first else 4.059
    xs=(2.061,3.628)if first else (2.738,)
    mat='tongueGranite' if first else 'paleWall'
    # Three rises on 博达楼, one projecting granite tread on 一教学楼.
    rises=1 if first else 3
    w0=4.167 if first else 3.41
    b(0,1.504,(base-.049)/2,w0*2,3.017,base-.049,'lintelDust')
    b(0,1.552,base-.026,w0*2+.089,3.113,.052,'tongueGranite')
    for i in range(1,rises+1):
        width=2*w0+.236*i
        tread=base-i*(base-.04)/rises
        if i!=rises:
            b(0,2.948+i*.339,tread/2,width,.381,tread,'stone')
            b(0,2.979+i*.339,tread-.021,width+.045,.392,.043,'tongueGranite')
        z=base-(i-1)*(base-.04)/rises
        for k in (0,1):
            b(0,3.059+(i-1)*.339-.046*k,z+.002,width-.231,.013,.004,'#766D60')
        for j in range(-4,5):
            b(j*.787+.012,2.959+(i-1)*.339,z+.001,.005,.293,.003,'#73665C')
    for side in (-1,1):
        for x in xs:
            cx=x*side
            head=3.412 if first else 3.752
            plinth=.573 if first else 1.485
            foot='tongueGranite' if first else 'plinthGranite'
            b(cx,2.47,(head+plinth)/2,.648,.73,head-plinth,mat)
            for z,w,h in [(base+.04,.792,.08),((plinth+base+.033)*.5,.734,plinth-base-.048),
                          (plinth-.027,.755,.071),(plinth+.021,.696,.024)]:
                b(cx,2.47,z,w,w+.087,h,foot)
            for z,width,h in [(head,.67,.042),(head+.047,.686,.056),(head+.097,.711,.041),
                                ((soffit+head+.113)/2,.751,soffit-head-.093)]:
                b(cx,2.47,z,width,width+.087,h,mat)
            for j in range(1,4):
                z=plinth+(head-plinth)*j/4
                b(cx,2.47,z,.651,.734,.008,'#867867')
            if first and side==1 and x==xs[-1]:
                b(cx,2.851,2.19,.479,.031,.206,'#1A3960')
                for j in range(2):b(cx,2.868,2.232-j*.08,.329-j*.101,.007,.024,'#D4D5C8')
        # Deep secondary piers and joints under the canopy.
        b(side*(xs[0]+.121),.4,(base+soffit)/2,.528,.763,soffit-base,mat)
        for j in range(5):
            b(side*(xs[0]+.121),.788,base+.564*j,.533,.016,.008,'#9C8E74')
        for y in (1.136,2.457):
            b(side*1.22,y,soffit-.04,.701,.135,.077,'silver')
            b(side*1.22,y,soffit-.087,.643,.096,.019,'frost')
    b(0,1.461,soffit+.083,half*2-.047,3.191,.166,mat)
    b(0,1.463,(soffit+slabtop+.129)/2,half*2,3.274,slabtop-soffit-.129,mat)
    b(0,3.082,slabtop-.016,2*half+.038,.093,.032,'lintelDust')
    for k in range(1,13):
        b(half*(k/6-1),3.104,soffit+.266,.007,.012,slabtop-soffit-.165,'#847D73')
    for j in range(3):
        b(0,.78+j*.698,soffit-.004,2*half-.324,.009,.012,'#8C877C')
    # A shaded entrance behind the grille or glass door. The back plane
    # represents an unmodelled vestibule, without an invented interior.
    door=1.874 if first else 1.794
    bh=3.417 if first else 3.471
    b(0,.085,1.96,half*2-.251,.189,3.746,'paleWall')
    b(0,.204,(bh+base)/2,door*2+.323,.087,bh-base+.186,'recessBrown')
    b(0,.256,(bh+base)/2,door*2,.057,bh-base,'#100F10')
    if first:
        b(0,2.731,4.364,8.153,.592,.649,'tongueGranite')
        b(0,2.728,4.693,8.225,.633,.058,'lintelDust')
        for j in range(-7,8):b(.533*j,3.031,4.355,.009,.013,.62,'#756F63')
        b(0,3.093,4.389,.744,.082,.415,'darkBronze')
        label('一教学楼',*p(0,3.141,4.389),.149,'gold',f.rot,.008)
        for j,c in enumerate('一教学楼'):
            x=(j-1.5)*1.525
            brush(c,*p(x,3.06,5.382),1.365,'#DAD7CC',f.rot,.063)
            for s in (-1,1):
                b(x+s*.389,2.933,5.257,.033,.044,1.201,'metal')
                bar(p(x+s*.389,2.931,5.742),p(x+s*.389,2.201,4.716),.025,.028,'steel')
                b(x,2.935,5.399+s*.45,.814,.03,.03,'metal')
        # Curved accordion grille and separated upper transom.
        for s in (-1,1):
            b(s*1.782,.85,1.865,.178,1.364,3.22,'tongueGranite')
            for j in range(15):
                x=s*(.666+j*.079)
                b(x,1.24+.023*(j%2),1.464,.028,.049,2.409,'brushed')
                for k in range(3):
                    z=.726+k*.771
                    for a in (-1,1):
                        bar(p(x,1.273,z+a*.178),p(x+.081*s,1.273,z-a*.178),.019,.014,'silver')
                    cyl(*p(x,1.291,z),.017,.033,'brushed',6)
            b(s*.662,1.292,1.406,.056,.088,2.33,'brushed')
            b(s*.703,1.351,1.306,.027,.019,.317,'silver')
        for j in range(-16,17):
            x=j*.102
            b(x,1.255,2.998,.022,.052,.897,'silver')
            if j!=16:
                for s in (-1,1):
                    bar(p(x,1.256,3.21+.112*s),p(x+.102,1.256,3.21-.112*s),.012,.013,'silver')
        for z in (2.573,2.664,3.463):b(0,1.244,z,3.493,.123,.051,'brushed')
    else:
        # Pale stepped reveal behind the three dark raised characters.
        b(0,1.46,4.762,6.583,3.125,1.414,'paleWall')
        b(0,1.46,5.452,6.94,3.32,.104,'tongueGranite')
        b(0,3.033,4.679,6.467,.078,.955,'tongueGranite')
        for z in (4.142,5.197):
            b(0,3.066,z,6.821,.218,.101,mat)
            b(0,3.081,z-.062,6.698,.136,.023,'lintelDust')
        for j in range(-4,5):b(j*.753,3.074,4.676,.008,.008,.971,'#988674')
        for j,c in enumerate('博达楼'):
            brush(c,*p((j-1)*1.468,3.123,4.632),.889,'#5C5148',f.rot,.026)
        for s in (-1,1):
            b(s*1.742,.416,1.997,.273,.448,3.067,'plinthGranite')
            b(s*1.522,.363,1.908,.032,.046,2.794,'darkBronze')
            for x in (.362,1.105):
                b(s*x,.304,1.776,.721,.036,2.506,'glass3')
                for k in (1,2):
                    b(s*x,.341,1.44+k*.154,.706,.016,.042,'#C3AD78')
                b(s*(x+.358),.352,1.812,.037,.042,2.613,'darkBronze')
            for x in (.134,.615,.779):
                beam(p(s*x,.478,1.086),p(s*x,.478,1.933),.021,'brushed')
                for z in (1.159,1.857):beam(p(s*x,.335,z),p(s*x,.475,z),.015,'brushed')
            b(s*2.193,.797,2.46,.391,.046,.582,'#F3E9CF' if s>0 else 'darkBronze')
            for j in range(4):
                b(s*2.193,.824,2.59-.082*j,.279,.013,.014,'steel' if s>0 else 'gold')
        b(0,.407,3.402,3.732,.447,.253,'plinthGranite')
        b(0,.327,3.104,3.193,.063,.231,'brushed')
        # A cable tray and bundled feeders in front of the window line.
        wire_bundle(f,5.952,.684,6,5.826)
        for s in (1,):
            for j in range(4):
                path=[(s*2.32,.684,5.97+j*.041),(s*(2.32+.016*j),2.612,5.621),
                    (s*(2.28+.034*j),3.174,5.461),(s*(2.17+.022*j),3.185,4.798),
                    (s*(2.241+.038*j),3.185,4.204),(s*(2.344+.041*j),3.13,4.081)]
                for a,v in zip(path,path[1:]):beam(p(*a),p(*v),.009 if j else .017,'#292424',6)
        office_windows(f,u)

def high_lights(f,H):
    """Raised centre front, borrowed from two independent views of the façade."""
    u=f.L/2
    def p(x,d,z):return f.pos(x+u,d,z)
    def b(x,*v):f.block(u+x,*v)
    fittings()
    top=12.769
    b(0,-2.631,(H+top-.104)/2,9.678,5.498,top-H+.104,'oldRender')
    b(0,.072,top*.5,9.676,.102,top,'oldRender')
    for s in (-1,1):
        b(s*2.089,.237,7.691,.59,.414,9.939,'oldRender')
        b(s*1.692,.323,8.667,.103,.197,7.394,'cream')
        b(s*1.776,.39,8.675,.073,.08,7.288,'sillSand')
        for z in (5.084,9.524):
            f.condenser(u+s*5.086,z)
            bar(p(s*5.081,.143,z-.212),p(s*5.509,-.067,z-.235),.073,.059,'rainPipe')
        cyl(*p(s*4.75,.203,7.565),.042,10.062,'#AB4129',9)
    for j,(bottom,cap) in enumerate(((4.947,7.019),(8.552,11.987))):
        mid=(bottom+cap)/2
        b(0,.235,mid,3.423,.218,cap-bottom+.14,'inset')
        b(0,.362,mid,3.338,.051,cap-bottom,'glass2')
        for z in (bottom,cap):b(0,.392,z,3.428,.128,.166,'cream')
        for z in ([5.44,6.419] if not j else [9.929,11.006]):
            b(0,.432,z,3.318,.07,.059,'#824039')
        for x in (-1.561,-.796,0,.797,1.564):
            b(x,.433,mid,.043,.068,cap-bottom-.061,'#884139')
        if j:
            for s in (-1,1):
                for i in range(23):
                    t=i/22
                    x=s*(.191+1.389*t)
                    d=.392+.021*cos(i*2.68)
                    # Gathered fabric behind the red frames. Vary the hem and
                    # split the upper curtains at their ties.
                    xmid=s*(.517+1.012*t)
                    for x1,x2,z,z1 in [(x,xmid,bottom+.111+.012*sin(i*3),9.92),(xmid,x,9.92,11.8)]:
                        face([p(x1-.034,d,z),p(x1+.034,d,z),p(x2+.034,d,z1),p(x2-.034,d,z1)],
                              ['#E6DFC9','#C8BDAC','#D7D0BD','#D5C9B7'][i%4])
            b(-1.032,.536,8.643,.296,.242,.192,'#B2AF95')
            b(-1.032,.667,8.671,.249,.026,.126,'frost')
        else:
            for i in range(-14,15):b(i*.111,.518,mid,.021,.026,cap-bottom,'brushed')
            for z in (5.244,5.822,6.347,6.876):b(0,.51,z,3.323,.038,.029,'silver')
    for z,w,d,h,m in [(12.674,11.476,5.98,.18,'cream'),(12.878,12.005,6.567,.239,'tongueGranite'),
                       (13.033,12.062,6.621,.05,'#77382E')]:
        b(0,1.205-d/2,z,w,d,h,m)
    pts=[p(x,d,13.058)for x,d in [(-5.966,1.17),(5.966,1.17),(5.966,-5.391),(-5.966,-5.391)]]
    peak=p(0,-2.066,15.723)
    for j,q in enumerate(pts):
        r=pts[(j+1)%4]
        face([q,r,peak],'oldRoof')
        beam(q,peak,.051,'#923F30',8)
        for i in range(1,15):
            t=i/15
            a=[v*(1-t)+k*t for v,k in zip(q,peak)]
            c=[v*(1-t)+k*t for v,k in zip(r,peak)]
            bar(a,c,.046,.037,'#843B2A')
    wire_bundle(f,5.018,.733,3,7.512)

def separate_roof(points,H):
    # Limit the south eave to the flanking classroom wings. Its centre is
    # concealed *behind* the higher stair volume. The baseline crossed the top window.
    from buildings import Wall,_pitched_roof
    face4=Wall(points[4],points[5])
    def at(x):return face4.pos(x+face4.L*.5,-20.012,0)[:2]
    _pitched_roof(Wall(at(-49.625),at(49.1)),18.179,H,'oldRoof',True)
    for s in (-1,1):
        for k in range(4):
            x=face4.L*.5+s*(4.861+.02*k)
            bar(face4.pos(x,-1.395,H+.116),face4.pos(x,-5.317,H+1.459),.032,.064,'#7A4F41')

def wall_services(f,H,is_first):
    # Drainpipes with collars, air conditioner power lines and weepholes.
    rng=random.Random(round(f.x*510))
    for x in [f.L*.158,f.L*.475,f.L*.806] if is_first else [5.815,f.L*.5-4.939,f.L*.5+4.939,f.L-5.855]:
        cyl(*f.pos(x,.189,H/2),.062,H,'#943F34',10)
        for j in range(8):
            z=.658+j*1.313
            cyl(*f.pos(x,.189,z),.072,.047,'#833930',10)
            f.block(x,.087,z,.057,.197,.038,'steel')
        beam(f.pos(x,.187,.266),f.pos(x,.327,.123),.067,'#853C30')
        beam(f.pos(x,.329,.121),f.pos(x,.341,.109),.054,'inset')
    for j in range(round(f.L/3.23)):
        u=(j+.5)*f.L/round(f.L/3.23)
        if not is_first and abs(u-f.L/2)<4.51:continue
        for z in ((.388,4.303,7.733) if is_first else (.429,)):
            f.block(u,.218,z,.234,.083,.131,'#843926')
            f.block(u,.264,z,.192,.021,.09,'inset')
            for dx in (-.057,0,.057):f.block(u+dx,.281,z,.011,.023,.091,'steel')
    if is_first:
        f.block(f.L/2,.164,1.086,f.L,.193,.137,'cream')
        wire_bundle(f,5.018,.563,3,7.51)
    else:
        for s in (-1,1):
            a=f.L/2+s*3.293
            c=f.L/2+s*5.839
            beam(f.pos(a,.274,3.942),f.pos(c,.274,3.942),.034,'rainPipe')
            beam(f.pos(c,.274,3.942),f.pos(c,.274,.13),.034,'rainPipe')
            for j in range(4):cyl(*f.pos(c,.274,.349+j*.915),.044,.041,'steel',9)
        for j in range(round(f.L/.854)):
            x=.411+j*.854
            f.block(x,.11,H-.145,.305,.147,.157,'inset')
            for a in (-1,0,1):
                f.block(x+.077*a,.189,H-.145,.017,.027,.154,'steel')
