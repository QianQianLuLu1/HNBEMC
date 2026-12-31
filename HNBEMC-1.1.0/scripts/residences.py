"""Architecture around the stadium, interpreted from 1_l, 52, 53 and track.jpg."""
from kit import *
from site_sections import MAST_XY,MAST_TOP
from random import Random
from finishes import course

WEST=1318424889
NORTH_BLUE,SOUTH_BLUE=1318424887,1318424886
SOUTH,ANNEX=1318424842,1318424832
ROW=(1318424866,1318424859,1318424881)
BLUE=(NORTH_BLUE,SOUTH_BLUE)
SEVEN,EIGHT=1318424855,677620788
SOUTH_PAIR=(SEVEN,EIGHT)
BLOCKS=(*BLUE,*ROW,WEST,SOUTH,ANNEX,*SOUTH_PAIR)
PEACH='campusPeach'
EDGE='#CCB3A7'
FRAME='#5B5350'

def finishes():
    course(PEACH,'#D59783','#E0A690','#B77E69',.096,.098,.004)
    course('residenceStripe','#B39A93','#BBA49F','#A18B87',.096,.098,.0036)
    course('residenceBase','#776B65','#857A70','#4D4543',.418,.197,.009,True,.5)
    course('creamParapet','#E6DAC8','#D7CBBA','#ADA490',.234,.091,.0038)

def badge(f,u,z,letter):
    p=f.pos
    beam(p(u,.098,z),p(u,.181,z),.536,'darkBronze',36)
    beam(p(u,.181,z),p(u,.211,z),.5,'#EAE2C3',36)
    f.text(letter,u,.226,z-.074,.533,'#473E32',.013)
    for j in (-1,0,1):
        f.block(u+.135*j,.225,z+.224-.031*abs(j),.095,.021,.026,'#625442')

def window(f,u,z,w,h,mat='glass3',bars=False,cols=2,rng=None):
    b=f.block
    b(u,.031,z,w+.138,.125,h+.138,'inset')
    b(u,.098,z,w,.039,h,mat)
    for side in (-1,1):
        b(u+side*(w*.5+.017),.12,z,.046,.116,h+.083,FRAME)
        b(u,.126,z+side*(h*.5+.016),w+.092,.118,.046,FRAME)
    b(u,.147,z-h*.5-.063,w+.226,.366,.073,'#AE9084')
    for j in range(1,cols):b(u+w*(j/cols-.5),.142,z,.034,.058,h,'#AFAAA2')
    if h>1.22:b(u,.151,z+h*.226,w,.062,.046,'#8C8884')
    if rng and rng.random()<.55:
        count=rng.randint(4,11)
        tint=rng.choice(['#AFB9B3','#C8BFAC','#846E5D','#838F95','#D2C6B1'])
        flip=rng.choice((-1,1))
        for k in range(count):
            b(u+flip*w*(.472-k/15),.122+.002*(k%2),z-.012,w/15.5,.006,h-.09,tint)
    if bars:
        m=max(round(w/.133),3)
        for i in range(m+1):b(u+w*(i/m-.5),.204,z,.017,.018,h+.078,'steel')
        for k in (-1,0,1):b(u,.203,z+.414*k*h,w+.083,.031,.023,'steel')

def end_blue(f,H,uid):
    """End walls, 52_l, lake.jpg and the 2026 photograph of the west stand."""
    b,L=f.block,f.L
    u=L*.5
    if f.s<0:
        for j in range(3):window(f,u,(j+.513)*H/3,1.227,.837,'glass3',True)
        return
    # The stair stack is about a metre south of the roof centreline.
    u-=.876 if uid==SOUTH_BLUE else .971
    south=uid==SOUTH_BLUE
    if south:
        badge(f,u,4.018,'B')
        b(u,.098,1.421,1.513,.257,2.701,'#614334')
        b(u,.246,1.346,1.231,.083,2.534,'inset')
        b(u+.438,.298,1.34,.327,.036,2.477,'#827C72')
        for k in (-1,1):
            for r in range(8):
                b(u+k*.804,.157,.243+r*.319,.255,.239,.297,'#A07154')
                b(u+k*.804,.164,.397+r*.319,.264,.246,.018,'#C2A080')
            b(u+k*.61,.314,1.438,.049,.044,2.334,'darkBronze')
        b(u,.268,2.47,1.201,.123,.338,'#2C2421')
        for i in range(6):b(u+(i-2.5)*.195,.355,2.477,.026,.038,.32,'brushed')
        b(u,.4,2.918,2.217,.877,.137,'#996551')
        for k in range(12):b(u+(k-5.5)*.182,.399,2.992,.033,.853,.029,'#834337')
        b(u,.848,2.914,2.296,.091,.174,'#833E2D')
        b(u,.592,.119,1.675,1.315,.205,'stoneCourse')
        b(u,1.258,.114,1.732,.144,.073,'granite')
        for s in [-1,1]:
            bar(f.pos(u+s*.731,.082,3.176),f.pos(u+s*.731,.745,2.912),.041,.048,'metal')
        b(u+1.048,.165,2.312,.468,.127,.266,'#1F6087')
        b(u+1.048,.232,2.375,.395,.014,.042,'silver')
        # Display cases, weathered backing and the low electrical riser.
        for dx,z,w,h in ((-4.337,3.236,.958,.768),(-2.547,1.962,.957,.435)):
            b(u+dx,.134,z,w,.113,h,'brushed')
            b(u+dx,.195,z,w-.063,.022,h-.067,'#D7D7BF')
            for i in range(4):
                b(u+dx,.215,z+h*(.329-i*.156),w*(.866-.074*i),.014,.063 if i==0 else .019,'#357199' if i==0 else '#907A6E')
        x=2.692
        b(x,.195,5.223,.825,.158,.087,'#58493B')
        for j in range(3):
            a=f.pos(x-.172+j*.159,.261,5.239)
            for s in range(9):
                t=(s+1)/9
                v=f.pos(x-.172+j*.159-.302*sin(t*tau)+.175*t,.264+(j-1)*.031,5.239-t*3.344)
                beam(a,v,.014,'#463838',6)
                a=v
            cyl(*f.pos(x-.172+j*.159,.266,5.277),.042,.14,'cream',8)
            beam(f.pos(x-.172+j*.159,.261,5.239),f.pos(.018,.147,6.125+j*.124),.014,'#443D3A',6)
        for z in (2.588,2.674):
            b(u+.611,.246,z,L-.383,.025,.031,'#615349')
        rng=Random(573)
        for j in range(53):
            x=rng.uniform(11.487,L-.418)
            b(x,.093,rng.uniform(1.63,2.313),rng.uniform(.046,.223),.01,rng.uniform(.072,.212),rng.choice(('#BC8C78','#DAAD98','#E2BDA5')))
    for j in range(2):
        z=((5.519,9.088) if south else (5.163,8.889))[j]
        window(f,u,z,1.156 if south else 1.02,1.785 if south else 1.731,'glass3',False)
        b(u+.194,.184,z-.195,.609,.029,1.119,'glass2')
        for x in (-.113,.51):b(u+x,.199,z-.195,.031,.039,1.182,'silver')
        b(u+.124,.184,z+.287,1.06,.05,.037,'silver')
        b(u+.573,.214,z-.237,.066,.069,.254,'metal')
        if not south:
            for i in range(5):
                b(u-.511+i*.216,.385,z-.361,.029,.031,1.081,'silver')
            for h in (-.857,.161):b(u,.354,z+h,1.255,.059,.047,'brushed')
            for s in (-1,1):
                b(u+s*.608,.231,z-.352,.04,.316,1.067,'silver')
    for u in (.385,L-.31):
        cyl(*f.pos(u,.177,H/2),.042,H,'rainPipe',9)
        for z in (.421,3.334,6.788,9.914):cyl(*f.pos(u,.177,z),.061,.05,'steel',10)
    b(L*.5,.195,.085,L,.444,.109,'granite')
    if not south:b(L*.5,.107,6.44,L,.05,.314,'#72818B')

def folded_roof(record):
    """Corrugated double pitch over a recessed apron and two raised end vents."""
    from site_sections import blue_section,BLUE_CUT,BLUE_RISE,BLUE_EAST,BLUE_WEST
    from buildings import Wall
    H=record['height']
    p,L,width=blue_section(record['points'],H)
    f=Wall(p(0,0,0)[:2],p(L,0,0)[:2])
    cut=BLUE_CUT
    half=width-1.14
    start,end=-.177,L+.177
    left,right=BLUE_WEST,L-BLUE_EAST
    def sheet(points,material):
        a,b,c=map(Vector,points[:3])
        face(points if (b-a).cross(c-a).z>0 else points[::-1],material)
    f.block(L*.5,0,H-.016,L+.54,2*width+.603,.243,'terrace')
    # The pale service strips are exposed on either side of the blue roof.
    for s in (-1,1):
        def edge(u,q):return p(u,s*half*(1-q),q)
        f.block(L*.5,s*(width-.065),H+.276,L+.291,.208,.385,PEACH)
        f.block(L*.5,s*(width-.038),H+.499,L+.436,.409,.104,'stone')
        f.block(L*.5,s*(width-.017),H+.565,L+.473,.436,.034,'#786A5D')
        f.block(L*.5,s*(width-.561),H+.133,L-.037,.711,.031,'#99908B')
        for i in range(26):
            u=(i+.5)*L/26
            f.block(u,s*(width-.53),H+.157,.031,.659,.018,'#675F58')
            if i%4==0:
                f.block(u,s*(width-.616),H+.203,.215,.323,.091,'steel')
                for k in range(-2,3):
                    f.block(u+.035*k,s*(width-.612),H+.252,.011,.315,.012,'#302F2B')
        sheet([edge(start,0),edge(end,0),edge(right,cut),edge(left,cut)],'blueRoof')
        sheet([edge(left,cut),edge(right,cut),edge(right,1),edge(left,1)],'blueRoof')
        for i in range(1,165):
            u=start+(end-start)*i/165
            m=cut*(u-start)/(left-start) if u<left else cut*(end-u)/(end-right) if u>right else 1.
            bar(edge(u,.001),edge(u,m),.041,.035,'#3D5D89')
        for u,t in ((start,left),(end,right)):
            bar(edge(u,0),edge(t,cut),.171,.126,'#4B6187')
            bar(edge(t,cut),edge(t,1),.218,.165,'#50423B')
        bar(edge(start,0),edge(end,0),.193,.166,'#3A5172')
        # External gutter and its L-brackets.
        f.block(L*.5,s*(half+.089),H+.136,L+.544,.123,.081,'#52575B')
        for k in range(1,27):
            u=k*L/27
            bar(p(u,s*half,.008),p(u,s*(half+.218),-.016),.081,.049,'darkBronze')
    for u,t,crest in ((start,1,left),(end,-1,right)):
        v0=half*(1-cut)
        def apron(v,q):return p(u+(crest-u)*q,v,q*cut)
        sheet([apron(-half,0),apron(half,0),apron(v0,1),apron(-v0,1)],'blueRoof')
        for k in range(-27,28):
            v=half*k/28
            bar(apron(v,0),apron(v,min(1,(1-abs(v)/half)/cut)),.042,.04,'#42638F')
        # Pale triangle, compact rectangular louvres and folded metal reveal.
        # Wall normal faces the nearest end. Both lips return against the roof.
        ends=[apron(-v0,1),apron(v0,1),p(crest,0,1)]
        face(ends if t==1 else ends[::-1],'creamParapet')
        bar(ends[0],ends[1],.206,.112,'#344968')
        for e in (0,1):
            bar(ends[e],ends[2],.193,.139,'#795447')
            v=1 if e else -1
            bar(p(crest-.089*t,v*v0,cut),p(crest-.089*t,0,1),.061,.063,'#462F2B')
        z=H+.109+BLUE_RISE*cut+.539
        f.block(crest-.044*t,0,z,.119,.968,1.093,'darkBronze')
        f.block(crest-.112*t,0,z,.046,.813,.927,'inset')
        for k in range(9):
            f.block(crest-.158*t,0,z+(k-4)*.103,.082,.827,.048,'#645E55')
        for j in (-1,1):
            f.block(crest-.145*t,j*.446,z,.087,.046,1.018,'#4D4840')
            f.block(u,j*width*.965,H+.293,.158,1.455,.41,PEACH)
            f.block(u,j*width*.965,H+.513,.285,1.545,.09,'stone')
        f.block(u,0,H+.061,.309,half*2+.383,.112,'#825144')
    bar(p(left,0,1),p(right,0,1),.236,.174,'#566C90')
    for k in range(2):
        cyl(*p(right-1.43-k*.845,-.113,.993),.028,1.491,'silver',9)

def west_span(f):
    # The end window and projecting stair are enclosed. Recess only the
    # four exposed galleries. Both the wall cut and its trim use this span.
    return (.054,f.L-4.228) if f.L<16 else (4.339,f.L-.067)

def west_shell(pts,H):
    from buildings import Wall
    assert len(pts)==10
    from layered_shell import shell
    plan=[]
    for i,pt in enumerate(pts):
        plan.append(pt)
        if i not in (1,5):continue
        f=Wall(pt,pts[i+1])
        l,r=west_span(f)
        plan.extend([f.pos(u,v,0)[:2]for u,v in ((l,0),(l,-1.554),(r,-1.554),(r,0))])
    shell([(pts,-.14,H/5-.07,PEACH),(plan,H/5-.07,H-.06,PEACH),
           (pts,H-.06,H+.05,'terrace')])

def west_screen(f,H):
    # Paired pierced brick vents of the stair tower. The recesses in the
    # light ceramic screens stay readable from the edge of the grounds.
    b=f.block
    for u in (1.282,f.L-1.282):
        for j in range(5):
            z=H/5*(j+.502)
            b(u,.045,z,1.81,.088,3.023,'inset')
            for k in range(14):
                h=z+(k-6.5)*.217
                b(u,.132,h,1.922,.161,.055,'creamParapet')
                for i in range(8):
                    x=u+(i-3.5)*.221
                    bar(f.pos(x-.113,.121,h-.1),f.pos(x+.113,.121,h+.1),.042,.127,'creamParapet')
                    bar(f.pos(x-.113,.121,h+.1),f.pos(x+.113,.121,h-.1),.042,.127,'creamParapet')
    # The southern stair stack projects above the lower parapet.
    f.band(H+1.969,.52,.379,'#3A7289')
    f.band(H+2.198,.565,.082,'#76A3AB')
    b(f.L/2,-2.063,H+1.013,f.L-.185,4.194,1.963,PEACH)
    b(f.L/2,-2.069,H+2.046,f.L+.12,4.34,.211,'#356B82')

def west_linen(f,l,r,z,rng):
    # Folded hanging cloth on a real rail. Intermittent short shirts and
    # longer darker pieces break the repetition without blocking the doors.
    bar(f.pos(l,-.309,z+2.738),f.pos(r,-.309,z+2.738),.033,.039,'brushed')
    shades=['#DFE6E6','#E0DFD4','#D1D9E9','#C6B6B3','#F6F5E9','#4A4854',
            '#3A4450','#747780','#4A657D','#683336','#27282E','#F2F0EF']
    u=l+.124
    while u<r-.43:
        w=rng.uniform(.309,.568)
        if rng.random()<.84:
            x=u+w/2
            h=rng.uniform(.66,1.328)
            top=z+2.536
            col=rng.choice(shades)
            for k in (-1,1):
                beam(f.pos(x,-.31,top+.182),f.pos(x+k*w*.465,-.31,top-.057),.011,'silver',5)
            beam(f.pos(x,-.31,top+.152),f.pos(x,-.31,top+.216),.011,'silver',5)
            phase=rng.uniform(0,tau)
            tilt=rng.uniform(-.09,.092)
            def p(i,j):
                s=i/8-.5;t=j/3
                a=phase+s*17+t
                return f.pos(x+w*s*(1+.096*t)+tilt*t,-.309+.036*sin(a)-.128*t*t,
                             top-h*t-.127*abs(s)+.027*cos(a))
            for i in range(8):
                for j in range(3):face([p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j)],col)
            if h<.962 and w>.36:
                for s in (-1,1):
                    bar(f.pos(x+s*w*.431,-.316,top-.119),f.pos(x+s*w*.789,-.32,top-.286),.199,.076,col)
        u+=w+rng.uniform(.082,.222)

def west_gallery(f,H,rng):
    l,r=west_span(f);b=f.block
    length=r-l
    n=3 if f.L<16 else 4
    step=H/5
    for j in range(5):
        z=j*step
        x=(r+f.L)/2 if f.L<16 else l*.5
        window(f,x,z+1.873,1.693,1.752,rng.choice(('glass3','glass2','glassSilver')),not j,2,rng)
        b(x,.299,z+2.859,2.286,.656,.097,'residenceStripe')
        if not j:
            for i in range(n):window(f,l+length*(i+.5)/n,1.768,2.032,1.665,'glass2',True,3,rng)
            continue
        b((l+r)/2,-.687,z,length,1.742,.182,'creamParapet')
        b((l+r)/2,-.006,z+.554,length,.201,.977,PEACH)
        b((l+r)/2,.001,z+1.055,length,.256,.061,'creamParapet')
        for i in range(n):
            a=l+length*i/n
            if i:b(a,-.143,z+.521,.172,.259,.995,PEACH)
            b(a+.746,-1.526,z+1.245,1.015,.074,2.425,'inset')
            b(a+.746,-1.476,z+1.23,.911,.047,2.362,'#754C42')
            b(a+.746,-1.446,z+2.139,.765,.039,.398,'glass3')
            f.pane(a+2.313,-1.536,z+1.818,1.58,1.517,3,'silver','glass2')
            b(a+.279,-.302,z+3.091,.048,.061,.728,'steel')
        west_linen(f,l,r,z,rng)
    b((l+r)/2,-.62,H-.115,length,1.965,.253,'creamParapet')
    b((l+r)/2,.108,H-.284,length,.283,.281,'residenceStripe')
    for u in (l,r):
        b(u,-.051,H*.6,.193,.298,H*.8,'creamParapet')
        cyl(*f.pos(u,.162,H/2),.061,H,'rainPipe',8)

def west_terrace(H):
    # A narrow northern service terrace is lower than the blue screened top
    # (views 1_l and 50_b). There is no second stair enclosure at the west.
    from buildings import Wall
    rim=[(-326.842,-53.91),(-297.09,-53.861),(-282.034,-53.814),
         (-282.061,-44.384),(-326.857,-44.534)]
    for a,d in zip(rim,rim[1:]+rim[:1]):
        f=Wall(a,d)
        # The pale, projecting drip edge and the blue metal screen have
        # different offsets. Neither extends to the low northern terrace.
        f.band(H+1.083,.176,2.104,PEACH)
        f.band(H+1.986,.37,.268,'residenceStripe')
        f.band(H+2.171,.514,.119,'#7C7F7E')
        f.band(H+2.514,.123,.594,'#276783')
        f.band(H+2.837,.187,.073,'#6193A0')
        for i in range(1,round(f.L/.78)):
            f.block(f.L*i/round(f.L/.78),.13,H+2.511,.033,.066,.556,'#437F92')
        for i in range(1,round(f.L/.512)):
            f.block(f.L*i/round(f.L/.512),.354,H+1.989,.027,.019,.232,'#716760')
        for u in (.564,f.L-.566):
            f.block(u,.268,H+2.253,.041,.062,.159,'steel')
            beam(f.pos(u,.27,H+2.318),f.pos(u,-.253,H+2.422),.019,'brushed')
    for j in range(10):
        x=-324.85+j*4.32
        box(x,-49.21,H+.069,.148,9.318,.051,'#746967')
    for yy in (-47.34,-52.66):
        box(-303.179,yy,H+.186,40.96,.098,.109,'brushed')

def gallery_grid(length):
    # Alternating open loggias and short windowed cores, seen beyond the
    # basketball court in 52_b. The interval is measured along the north wall.
    pitch=(length-.792)/9
    for k in range(9):
        u=.383+k*pitch
        yield u,u+3.017,u+pitch

def gallery_shell(points,H):
    """Cut the five upper gallery floors right into the north face of No. 5."""
    from buildings import Wall
    from layered_shell import shell
    top=[]
    for a,b in zip(points,points[1:]+points[:1]):
        f=Wall(a,b)
        top.append(a)
        if f.c>-.99 or f.L<50:continue
        for left,right,_ in gallery_grid(f.L):
            for d,t in ((left,0),(left,-1.428),(right,-1.428),(right,0)):
                top.append(f.pos(d,t,0)[:2])
    shell([(points,-.14,H/6-.114,PEACH),(top,H/6-.114,H-.06,PEACH),
           (points,H-.06,H+.05,'terrace')])

def drying_bays(f,H,rng):
    b=f.block
    step=H/6
    for k,(l,r,end) in enumerate(gallery_grid(f.L)):
        w=r-l;u=(l+r)*.5
        for j in range(6):
            z=step*j
            for a in (r+.618,end-.672):
                window(f,a,z+1.85,.586,1.32,'glass3',j==0,1)
                b(a,.156,z+2.653,.741,.29,.074,'residenceStripe')
            if not j:
                window(f,u,1.747,w-.375,1.755,'glass2',True,3,rng)
                continue
            b(u,-.691,z,w+.145,1.59,.197,'creamParapet')
            b(u,-.031,z+.453,w+.05,.184,.937,PEACH)
            b(u,.012,z+.942,w+.118,.223,.078,EDGE)
            b(u,-.062,z+step-.139,w+.016,.213,.269,PEACH)
            b(l+.684,-1.365,z+1.312,1.068,.164,2.497,'#533B34')
            b(l+.684,-1.274,z+2.114,.878,.029,.559,'glass3')
            f.pane(r-.961,-1.396,z+1.952,1.52,1.313,2,FRAME,'glass3',.762)
            for d in (-.393,-1.04):
                b(u,d,z+2.665,w,.041,.036,'brushed')
                for side in (-1,1):
                    b(u+side*1.17,d,z+2.876,.036,.041,.429,'metal')
            for i in range(rng.randint(0,3)):
                x=l+.513+i*.968+rng.uniform(-.073,.058)
                colour=rng.choice(['#495D77','#C0B79D','#913A38','#DED7CC','#747A72','#AB9B8D'])
                a=f.pos(x,-.397,z+2.65)
                for side in (-1,1):
                    beam(a,f.pos(x+side*.227,-.397,z+2.462),.01,'metal',5)
                b(x,-.399,z+2.432,.426,.064,.109,colour)
                b(x,-.399,z+2.182,.418,.049,.449,colour)
                for side in (-1,1):
                    bar(f.pos(x+side*.182,-.397,z+2.431),f.pos(x+side*.307,-.418,z+2.254),.152,.066,colour)
        down=r+1.301
        cyl(*f.pos(down,.203,H*.5),.061,H,'rainPipe',10)
        for j in range(6):
            cyl(*f.pos(down,.203,j*step+1.073),.079,.065,'brushed',10)
            b(down,.135,j*step+1.071,.094,.198,.038,'metal')
        if not k%2:
            for j in (1,3,4):
                f.condenser(down+.011,(j+.148)*step)
    b(f.L*.5,-.496,H-.09,f.L-.124,2.041,.205,'creamParapet')
    b(f.L*.5,.122,H+.328,f.L+.067,.342,.236,'#4D7896')

def court_side(f,uid,H,levels,rng):
    """Windows and equipment of No. 4 and 6, north elevation at the junction."""
    b=f.block
    step=H/levels
    n=11 if uid==ROW[0] else 13
    gap=(f.L-.496)/n
    for k in range(n):
        start=.248+k*gap
        center=start+gap*.493
        if uid==ROW[2] and k==4:continue
        for j in range(levels):
            z=j*step
            if uid==ROW[0]:
                window(f,center-.047,z+1.848,2.644,1.727,rng.choice(('glass','glass2','glass3')),j<2,4,rng)
                for side in (-1,1):window(f,center+side*1.893,z+1.84,.388,1.542,'glass3',j<2,1)
                b(center,.158,z+2.774,2.92,.395,.095,'creamParapet')
            else:
                window(f,center-.668,z+1.795,1.926,1.931,rng.choice(('glass','glassSilver','glass2')),j==0,3,rng)
                window(f,center+.891,z+1.801,.682,1.311,'glass3',j==0,1)
                if j:
                    b(center-.667,.311,z+1.521,2.138,.041,.055,'silver')
                    for s in (-.88,0,.88):
                        b(center-.667+s,.282,z+1.201,.031,.035,.66,'brushed')
                if j and k%3!=2:
                    f.condenser(center+1.57,z+.637)
            if j:
                b(center,.152,z+.085,gap-.012,.267,.08,'#B09A95')
        if k%2==0:
            x=start+.246
            cyl(*f.pos(x,.151,H*.5),.058,H,'rainPipe',10)
            for j in range(levels):
                cyl(*f.pos(x,.151,j*step+.312),.078,.06,'brushed',9)
                b(x,.084,j*step+.312,.14,.174,.057,'steel')
    if uid==ROW[2]:
        # The small headhouse above the near window bank is visible in 52_b.
        x=.248+gap*4.493
        b(x,-1.886,H+1.81,4.211,3.739,3.506,PEACH)
        b(x,-1.822,H+3.601,4.58,4.048,.166,'creamParapet')
        b(x,.111,H+1.186,4.237,.283,.197,'#3A6186')
        b(x+.181,-1.657,H+4.511,.323,.338,1.682,'creamParapet')
        b(x+.181,-1.657,H+5.386,.448,.451,.137,'silver')
        for j in range(levels):
            b(x,.161,(j+.545)*step,3.754,.191,step,PEACH)
            window_a=x-.054
            b(window_a,.285,(j+.721)*step,1.26,.16,.782,'glass2')
            for m in (-1,0,1):b(window_a+m*.627,.376,(j+.721)*step,.053,.061,.819,'silver')
            for m in (-1,1):b(window_a,.364,(j+.721)*step+m*.382,1.328,.087,.047,'silver')

def north_bays(f,uid,H,levels,rng):
    """The two setback blocks to the south, 1_l and 1_b. No sign text can be resolved."""
    L=f.L
    b=f.block
    step=H/levels
    # Broad paired windows are separated by little square openings. A blue
    # flashing runs only along the facade in the photo, not over the whole roof.
    b(L*.5,.219,H+.289,L+.223,.393,.647,'#2C5C93')
    b(L*.5,.289,H+.053,L+.347,.522,.082,'#164774')
    b(L*.5,.262,H+.616,L+.361,.519,.092,'#5176A5')
    for k in range(1,max(2,round(L/.432))):
        x=k*L/max(2,round(L/.432))
        b(x,.425,H+.311,.019,.031,.544,'#406DA1')
    if uid==EIGHT:
        # Two stair windows stand off the room pattern at unequal offsets.
        design=[(3.31,1),(9.24,2),(4.42,1),(3.67,0),(5.42,1),
                (8.98,2),(9.10,2),(9.19,2),(3.91,0),(4.69,1)]
    elif L>20 and f.y>-190:design=[(8.11,2),(8.53,2),(3.43,0)]
    elif L>20:design=[(8.53,2),(8.03,2),(4.24,1)]
    elif L<5:design=[(3.7,0)]
    else:design=[(4.12,1),(8.32,2)]
    scale=(L-.398)/sum(a for a,t in design)
    edge=.199
    for k,(width,count) in enumerate(design):
        span=width*scale
        u=edge+span/2
        for j in range(levels):
            z=j*step
            if not count:
                if j==0:
                    b(u,.055,1.45,2.473,.142,2.739,'inset')
                    b(u,.136,1.38,2.131,.056,2.522,'glass3')
                    b(u,.189,1.393,.08,.083,2.531,'silver')
                    b(u,.628,2.876,3.124,1.382,.185,PEACH)
                    b(u,1.343,2.877,3.154,.069,.155,'#3D628F')
                    for s in (-1,1):
                        b(u+s*1.176,.137,1.449,.165,.253,2.825,'residenceBase')
                        b(u+s*.128,.218,1.117,.029,.094,.387,'brushed')
                    b(u,.633,.08,2.913,1.328,.154,'granite')
                else:
                    window(f,u,z+1.637,1.518,1.108,'glass3',False,2)
                    b(u,.168,z+1.068,1.81,.276,.072,'creamParapet')
                continue
            bay=span/count
            for i in range(count):
                cx=edge+(i+.5)*bay
                d=-1 if i==0 else 1
                use_slit=bay>3.82
                w=min(bay-1.524,2.718) if use_slit else min(2.43,bay-.693)
                wx=cx-d*(.267 if use_slit else 0)
                window(f,wx,z+1.848,w,1.674,rng.choice(('glass3','glass','glass','glass2')),
                       j==0,4 if w>2.6 else 3,rng)
                if use_slit:
                    sx=cx+d*(bay*.5-.52)
                    window(f,sx,z+1.861,.419,1.227,'glass3',j==0,1)
                b(wx,.174,z+2.789,w+.34,.325,.085,'#D1ACA1')
                if j and (j+2*k+i)%4==0:
                    f.condenser(cx+d*min(1.16,bay*.292),z+.515)
                if j:
                    for sign in (-1,1):b(wx+sign*.4*w,.256,z+1.228,.029,.039,.484,'brushed')
                    b(wx,.262,z+1.41,w+.04,.044,.039,'brushed')
        if not count:
            for side in (-1,1):b(u+side*(span*.5-.079),.076,H*.5,.203,.246,H,'residenceStripe')
        elif k:
            cyl(*f.pos(edge,.169,H*.501),.052,H,'rainPipe',9)
            for j in range(levels):
                b(edge,.107,step*j+.66,.157,.131,.079,'metal')
                cyl(*f.pos(edge,.169,step*j+.66),.067,.055,'brushed',10)
        edge+=span

def east_roofs(record):
    """Shallow flat roof returns. Equipment is simplified at the panorama scale."""
    from buildings import Wall
    pts=record['points']
    H=record['height']
    if record['id']==EIGHT:
        lines=[(3,(4.46,18.58,54.336))]
    else:
        lines=[(4,(18.964,)),(6,(3.675,)),(8,(1.764,))]
    B.props.update({'外观依据':'全景 1_b' if record['id']==EIGHT else '全景 1_l',
                    '估计部分':'北立面分组、外墙小窗、楼梯和屋顶设施按远景推估，背面参考同组楼栋'})
    for j,rooms in lines:
        f=Wall(pts[j],pts[(j+1)%len(pts)])
        b=f.block
        for i in range(1,round(f.L/4.57)):
            b(i*f.L/round(f.L/4.57),-8.341,H+.101,.138,16.162,.097,'#978B81')
        for i,u in enumerate(rooms):
            if u<6:
                # Short metal cylinder on a slightly raised plinth.
                b(u,-4.321,H+.273,2.525,2.423,.456,'#817772')
                cyl(*f.pos(u,-4.321,H+1.137),.843,1.442,'silver',24)
                for z in (.493,.694,1.272,1.781):
                    cyl(*f.pos(u,-4.321,H+z),.884,.073,'metal',24)
                cyl(*f.pos(u,-4.321,H+1.973),.857,.251,'brushed',24,.411)
                cyl(*f.pos(u,-4.321,H+2.124),.269,.103,'steel')
                continue
            b(u,-2.765,H+1.493,3.45,3.776,2.927,PEACH)
            b(u,-2.765,H+3.006,3.725,4.116,.121,'#DDDCD3')
            b(u,-.819,H+1.751,2.36,.113,.778,'glass3')
            for k in range(6):b(u-1.169+.467*k,-.748,H+1.771,.066,.075,.802,'silver')
            b(u,-4.695,H+1.107,1.146,.133,2.184,'steel')
            for s in (-1,1):
                cyl(*f.pos(u+s*1.81,-1.351,H+1.511),.059,2.998,'rainPipe')
                beam(f.pos(u+s*1.81,-1.351,H+.173),f.pos(u+s*1.81,-7.62,H+.173),.052,'rainPipe')


def wall(f,uid,H,levels):
    b,L=f.block,f.L
    step=H/levels
    rng=Random(int(f.x*831+f.y*111))
    if L<.55:return
    b(L/2,.062,.221,L+.087,.149,.422,'residenceBase')
    for j in range(1,levels):
        b(L/2,.031,j*step+.014,L+.053,.08,.298,'residenceStripe')
        b(L/2,.065,j*step-.127,L+.063,.072,.046,EDGE)
    if L>6:
        for u in (f.pipe(True,.268),f.pipe(False,.221)):
            cyl(*f.pos(u,.106,H*.51),.057,H*1.022,'rainPipe',8)
            for j in range(levels):cyl(*f.pos(u,.106,(j+.32)*step),.078,.059,'steel',8)
    if uid not in BLUE:
        b(L*.5,.049,H+.271,L+.13,.217,.578,PEACH)
        b(L*.5,.068,H+.597,L+.213,.296,.122,'creamParapet')
        b(L*.5,.096,H-.108,L+.253,.356,.152,'creamParapet')
        if uid in ROW:b(L*.5,.183,H+.172,L+.196,.366,.174,'#386391')
    if uid in SOUTH_PAIR and f.c<-.99 and L>3.54:
        north_bays(f,uid,H,levels,rng)
        return
    if uid==WEST and f.c>.99 and L>8:
        if L<13:west_screen(f,H)
        else:west_gallery(f,H,rng)
        return
    if uid==ROW[1] and f.c<-.99 and L>50:
        drying_bays(f,H,rng)
        return
    if uid in (ROW[0],ROW[2]) and f.c<-.99 and L>50:
        court_side(f,uid,H,levels,rng)
        return
    if uid==ANNEX and f.c<-.99:
        for i in range(3):
            t=L*(i+.5)/3-.275
            for j in range(levels):
                window(f,t,(j+.567)*step,1.543,1.262,'glass3',j==0,2,rng)
        badge(f,8.893,7.698,'A')
        b(L*.5,.272,H+.234,L+1.118,1.166,.431,'creamParapet')
        return
    if L<2.95:return
    if abs(f.s)>.93:
        if uid in BLUE:end_blue(f,H,uid);return
        if uid==WEST:return
        if uid==ANNEX and f.s<0:
            for k in range(levels):
                window(f,L*.51,(k+.553)*step,1.823,1.104,'glass3',k==0,2,rng)
            b(L*.5,.167,H+.211,L+.813,.656,.419,'creamParapet')
            return
        if uid in ROW and f.s>.9:
            for j in range(levels):
                # The east ends are mostly blind. Vents at the stair head
                # are set to the side of the gable on the fifth block.
                if uid==ROW[1] and L>5.8:
                    window(f,.389*L,(j+.56)*step,L*.422,1.595,'glass3',j<2,2,rng)
                elif uid==ROW[0] and not j and L>10:
                    b(L*.5,.114,.433,L,.235,.811,'residenceBase')
                    b(L*.5,.151,.854,L,.257,.081,'creamParapet')
            return
        if L>8.7:
            for j in range(levels):window(f,L*.52,(j+.527)*step,1.22,1.214,'glass3',j==0,2,rng)
        return
    if abs(f.c)<.94:return
    # The older buildings have grey belt courses and punched openings rather
    # than continuous balconies on both sides. Retain small drying rails.
    n=max(1,round((L-.61)/(3.36 if uid not in (SOUTH,ANNEX) else 3.1)))
    gap=(L-.53)/n
    corridor=uid in ROW and f.c<-.92
    if uid in BLUE and f.c<0:corridor=True
    for i in range(n):
        u=.265+gap*(i+.5)
        w=min(gap*.699,2.269)
        for j in range(levels):
            z=(j+.556)*step
            if uid==NORTH_BLUE and f.c>.99 and not j and u>L-10.34:continue
            if (j==0 and n>=5 and i==n//2 and not corridor):
                b(u,.118,1.589,2.195,.291,2.974,'residenceBase')
                f.pane(u,.259,1.498,1.921,2.58,2,'silver','glass3',.817)
                b(u,.812,3.094,3.165,1.766,.166,'creamParapet')
                b(u,.613,.099,2.72,1.55,.208,'granite')
                for s in (-1,1):b(u+s*.123,.466,1.523,.034,.123,.591,'brushed')
                continue
            m=rng.choice(['glass3','glass2','glass3','glassSilver'])
            h=1.407 if uid in (SOUTH,ANNEX) else 1.71
            window(f,u,z,w,h,m,j==0,3 if w>1.93 else 2,rng)
            if j and corridor:
                b(u,.49,j*step+.52,gap,.158,.76,'#C79A89' if uid in BLUE else PEACH)
                b(u,.251,j*step+.042,gap,.706,.189,'creamParapet')
                b(u,.542,j*step+.973,gap,.048,.052,'silver')
                b(u-gap*.488,.272,j*step+step/2,.119,.553,step,'creamParapet')
                b(u,.48,z+.883,w+.318,.041,.044,'brushed')
                if rng.random()<.5:
                    for k in range(rng.randint(1,3)):
                        dx=rng.uniform(-w*.379,w*.379)
                        b(u+dx,.473,z+.838,.022,.026,.159,'metal')
                        shade=rng.choice(['#38393B','#B0A7A4','#6C8497','#F5DAC7','#884B4D','#4D5145'])
                        b(u+dx,.465,z+.399,.484,.044,.826,shade)
            if uid in BLUE and not corridor and j:
                if i and i%3!=2:
                    a=u-gap*.418
                    f.condenser(a,z-.964)
            elif j and i%3==1 and gap>3.02 and uid not in (SOUTH,ANNEX) and rng.random()<.65:
                f.condenser(u+gap*.496,z-.539)
        if i%3==0 and L>9:
            cyl(*f.pos(u-gap*.48,.263,H/2),.042,H,'rainPipe',8)
    if corridor:b(L*.5,.314,H-.074,L+.266,.84,.198,'creamParapet')

def crown(record):
    uid=record['id'];H=record['height']
    if uid in SOUTH_PAIR:
        east_roofs(record)
        return
    if uid==WEST:
        x,y=MAST_XY
        west_terrace(H)
        # The raised room and straight lattice aerial can be seen from both
        # the cafeteria and the opposite shore. Keep it distinct from No. 2 teaching.
        box(x,y,H+.148,3.16,2.74,.272,'granite')
        for j,(xx,yy) in enumerate([(-284.673,-48.932)]):
            # Raised stair room visible above the east screen in both 2025
            # and 2026. Keep the earlier plan centre and the mast datum.
            box(xx-.14,yy,H+2.323,4.816,4.592,4.635,'paleWall')
            box(xx-.14,yy,H+4.653,5.03,4.94,.134,'stone')
            box(xx-.14,yy,H+4.751,4.941,4.844,.065,'#98978D')
            box(xx,yy-2.379,H+1.158,1.081,.175,2.175,'steel')
            for k in range(4):box(xx,yy-2.476,H+1.768-.099*k,.72,.03,.031,'metal')
            for s in (-1,1):
                u=xx+1.874*s
                box(u,yy-2.342,H+3.574,.656,.139,.861,'inset')
                for k in range(8):
                    box(u,yy-2.441,H+3.236+.095*k,.714,.117,.058,'brushed')
            for t in (-1,1):
                bx,by=-297.253,-56.096+t*1.658
                cyl(bx,by,H+1.193,.038,2.38,'brushed',10)
                for k in range(3):
                    box(bx,by,H+1.435+.355*k,.133,.237,.246,'#DDDDCB')
                    beam((bx,by,H+1.559+.351*k),(bx+.084,by-.064*t,H+1.769+.356*k),.019,'steel')
                beam((bx,by,H+1.846),(bx-.662,by-.561*t,H+.47),.017,'steel')
                beam((bx,by,H+2.224),(x,y,H+14.61),.008,'#4B5051',6)
            for k in range(9):
                cyl(xx-2.941,yy+1.017-.23*k,H+.513,.089,1.009,'brushed',8)
        z0=H+.18;h=MAST_TOP-z0
        def edge(k,t):
            a=k*pi/2+.766;rad=1.151-.668*min(t*2.23,1)
            return x+rad*cos(a),y+rad*sin(a),z0+t*h
        for k in range(4):
            for j in range(23):
                a,b=j/23,(j+1)/23
                beam(edge(k,a),edge(k,b),.052,'brushed',7)
                beam(edge(k,a),edge(k+1,a),.032,'metal',6)
                beam(edge(k,a),edge(k+1,b),.025,'brushed',6)
            a=k*pi/2+.765
            for t in (.527,.829,.949):
                r=1.048
                for dz in (-.532,.53):
                    p=edge(k,t+dz/h)
                    beam(p,(x+r*cos(a),y+r*sin(a),p[2]),.047,'brushed')
                box(x+r*cos(a),y+r*sin(a),z0+t*h,.186,.363,1.527,'#DDE4E1',a)
        for k in range(71):box(x,y-.49,z0+h*k/71,.435,.052,.047,'brushed')
        for s in (-1,1):cyl(x+.209*s,y-.49,z0+h/2,.03,h,'steel',6)
    if uid in ROW or uid==SOUTH:
        # Long rooftop rooms with pale blue metal coping on the later units.
        xs,ys=zip(*record['points'])
        y=(min(ys)+max(ys))/2
        for q in (.284,.726):
            x=min(xs)*(1-q)+max(xs)*q
            from buildings import _inside
            if any(not _inside(x+dx,y+dy,record['points']) for dx in (-2.3,2.3) for dy in (-1.77,1.77)):continue
            box(x,y,H+1.363,4.617,3.647,2.641,PEACH)
            box(x,y,H+2.745,5.026,4.074,.193,'creamParapet')
            box(x,y-1.871,H+1.171,1.277,.166,2.279,'steel')
            for k in range(6):box(x,y-1.968,H+1.897-.088*k,.953,.042,.027,'metal')
