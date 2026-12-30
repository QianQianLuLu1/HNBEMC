"""Finer-scale entrance stonework and joinery facing the east forecourt."""
from kit import *
from random import Random
from site_sections import GATE_X as X,GATE_PIER,GATE_FLOOR,GATE_ROOM,LIB_AXIS as CY,BED_RADII
from forecourt import trim

def rough_stone(cx,cy):
    # Dressed face with a fixed tilt. Only the shoulder and rear rings are
    # split into irregular facets. Keep the writing clear of the cap surface.
    rim=[(-6.328,.878),(-6.394,1.391),(-6.412,1.941),(-6.246,2.212),
         (-5.889,2.478),(-5.623,2.891),(-5.402,3.138),(-5.193,3.186),
         (-4.579,3.147),(-4.327,3.177),(-3.752,3.214),(-3.591,3.269),
         (-3.316,3.242),(-2.916,3.224),(-2.522,3.251),(-2.029,3.276),
         (-1.527,3.242),(-1.112,3.233),(-.727,3.261),(-.299,3.369),
         (0,3.35),(.291,3.386),(.546,3.337),(.984,3.224),
         (1.633,3.278),(1.816,3.255),(2.41,3.23),(3.262,3.159),
         (3.809,3.181),(4.326,3.197),(4.833,3.145),(5.11,3.128),
         (5.359,2.927),(5.783,2.425),(6.079,2.083),(6.184,1.804),
         (6.241,1.564),(6.282,1.279),(6.342,.878)]
    rng=Random(518317)
    # Midpoint cuts avoid the silhouette of a hewn rectangular slab.
    section=[]
    for i,(p,q) in enumerate(zip(rim,rim[1:])):
        section.append((*p,1))
        steps=ceil(dist(p,q)/.157)
        for k in range(1,steps):
            t=k/steps
            section.append((p[0]+(q[0]-p[0])*t+rng.uniform(-.015,.015),
                           p[1]+(q[1]-p[1])*t+rng.uniform(-.031,.031),0))
    section.append((*rim[-1],1))
    n=len(section)
    vertices=[];faces=[]
    # Each free longitudinal band has its own backbreak and local height.
    bands=[(-1.128,.81,.743,.122),(-.911,.942,.918,.115),(-.704,.996,.995,.096),
           (-.181,.995,1.029,.117),(.397,1.005,1.011,.107),(.863,.999,.992,.074),
           (1.102,1.,1.,.019),(1.156,.975,.949,.006),(1.174,.941,.888,0)]
    for j,(dx,w,scale,shake) in enumerate(bands):
        for i,(u,z,measured) in enumerate(section):
            protected=(j==6 and measured) or j==len(bands)-1
            variation=0 if protected else shake
            zz=.878+(z-.878)*scale
            if i not in (0,n-1):
                zz+=rng.uniform(-variation,variation)*(.192 if abs(u)>5.5 else .599)
            x=cx+dx-.043*(zz-1.96)+rng.uniform(-variation,variation)
            y=cy+u*w+rng.uniform(-variation,variation)*(.697 if abs(u)>5.5 else .139)
            if j==6 and i in (0,n-1):x=314.137
            if j==6 and u==0:x=314.102
            vertices.append((x,y,zz))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                if i%2:faces.extend(((a,b+n,b),(a,a+n,b+n)))
                else:faces.extend(((a,a+n,b),(a+n,b+n,b)))
    geo(vertices,faces+[tuple(range(n)),tuple(reversed(range((len(bands)-1)*n,len(bands)*n)))],'gateGranite')

def coping(cx,cy):
    group('东门｜弧形花池拼缝和止滑带','东门｜花境与绿篱')
    inner,outer=BED_RADII
    def p(a,r,z):return(cx+r*cos(a),cy+r*sin(a),z)
    for i in range(8):
        a=(i+.5)*tau/8
        for j in range(6):
            t=a-.294+j*.1176
            bar(p(t,outer+.053,1.076),p(t,outer+.053,.991),.013,.012,'joint')
            bar(p(t,outer+.052,1.079),p(t,outer-.213,1.079),.012,.005,'joint')
            if j not in (0,5):
                bar(p(t,outer+.002,.106),p(t,outer+.002,1.012),.011,.01,'joint')
        # Fine radial joints follow the staircase in each of the eight breaks.
        for j in range(3):
            t=i*tau/8+(j-1)*.059
            bar(p(t,inner+.399,.453),p(t,outer-.247,.453),.009,.006,'joint')
        for s in (-1,1):
            angle=i*tau/8+s*.091
            bar(p(angle,inner+.392,.836),p(angle,outer-.242,.457),.043,.049,'travertine')
        for j in range(3):
            t=i*tau/8-.083+j*.055
            for k in range(2):
                r=outer-.342-k*.063
                bar(p(t,r,.453),p(t+.054,r,.453),.019,.007,'#9E8364')
    flush()

def joinery():
    group('东门｜伸缩门滑轨与双层铰链','校园设施')
    d,w,h=GATE_PIER
    gap=d-w/2-.04
    step=2*gap/45
    for s in (-1,1):
        box(X+s*.222,CY,GATE_FLOOR+.007,.066,gap*2,.016,'steel')
        box(X+s*.222,CY,GATE_FLOOR+.017,.034,gap*2,.009,'silver')
        for j in range(45):
            y=CY-gap+step*(j+.5)
            x=X+s*.232
            beam((x,y-step*.5,.418 if s<0 else 1.522),(x,y+step*.5,1.522 if s<0 else .418),.019,'silver',7)
            for z in (.414,.978,1.531):
                v=y-step/2 if z!=.978 else y
                beam((x,v,z),(x+s*.043,v,z),.041,'brushed',10)
                beam((x+s*.043,v,z),(x+s*.059,v,z),.018,'steel',6)
        u=CY+s*d
        for i in (-1,1):
            for k in (-1,1):
                x=X+i*(w*.5-.178)
                y=u+k*(w*.5-.178)
                box(x,y,h+.173,.123,.142,.061,'steel')
        # Fine recess beneath the white belt around each pier.
        for i in (-1,1):
            for h0 in (.732,h-.106):
                box(X+i*(w/2+.056),u,h0,.022,w+.083,.034,'#342624')
                box(X,u+i*(w/2+.056),h0,w+.083,.022,.034,'#342624')
    trim('导轨倒角',.003)
    group('东门｜门房雨水管、百叶与檐底收口','校园设施')
    offset,width,ht=GATE_ROOM
    for s in (-1,1):
        front=CY+s*offset
        inner=CY+s*(offset-width*.5)
        px=X+3.242
        # Guard windows: inner catches, sash rails and a narrow drip.
        mid=inner+s*3.278
        for k in (-1,1):
            box(px+.081,mid+k*1.943,2.084,.102,.057,1.852,'metal')
            box(px+.079,mid+k*.171,1.967,.039,.033,.268,'brushed')
            box(px+.05,mid+k*1.587,1.124,.217,.169,.164,'metal')
        box(px+.146,mid,1.138,.184,4.102,.041,'#575246')
        box(px+.177,mid,1.107,.033,4.094,.046,'brushed')
        for j in range(10):
            box(X+3.344,front+(j-4.5)*1.164,5.097,.014,.013,.459,'#C7C5C2')
        for j in range(6):
            v=CY+s*(12.75+j*.782)
            box(X,v,3.668,4.98,.016,.026,'#857D74')
        # Back side, kept clear of the main pedestrian opening.
        for t in (-1,1):
            v=front+t*(width*.5-.291)
            x=X-3.349
            cyl(x,v,2.334,.057,4.338,'rainPipe',12)
            beam((x,v,4.489),(x+.202,v,4.848),.059,'rainPipe',10)
            for z in (.501,1.653,2.805,4.037):
                cyl(x,v,z,.078,.056,'brushed',10)
                box(x+.112,v,z,.203,.038,.047,'steel')
        u=front+s*3.724
        box(X-3.199,u,2.569,.094,1.234,.843,'pierPlinth')
        for i in range(10):
            box(X-3.257,u,2.212+.079*i,.097,1.134,.037,'silver')
    trim('五金倒角',.005)
