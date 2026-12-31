"""Exterior-scale, unbranded cars and campus bicycle racks."""
from kit import *
from random import Random

def paints(col):
    color={'silver':'#B1B6B9','white':'#E1E1DD','glass3':'#283134'}.get(col,col)
    coat=addmat('车漆_'+color[1:],color,.258,.314)
    sh=coat.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Coat Weight'].default_value=.86;sh.inputs['Coat Roughness'].default_value=.093
    for k,v,r,m in [('tire','#171917',.75,0),('doorRubber','#0E1516',.52,0),
                  ('lampRed','#86180E',.18,.26),('plateBlue','#265080',.25,.36),
                  ('automotive','#152B32',.101,.38),('chrome','#BFC7CB',.173,.906),
                  ('turn','#CE732D',.24,.134),('lens','#ADBCC2',.145,.453),
                  ('rim','#949BA1',.276,.814),('intake','#1D2226',.344,.44)]:
        addmat(k,v,r,m)
    sh=MAT['automotive'].node_tree.nodes.get('Principled BSDF')
    sh.inputs['Coat Weight'].default_value=.89;sh.inputs['Coat Roughness'].default_value=.058
    return coat

def sedan(x,y,color,flip=False,yaw=0,z0=.044):
    coat=paints(color);angle=yaw+(pi if flip else 0);c=cos(angle);s=sin(angle)
    def p(u,v,h):return (x+u*c-v*s,y+u*s+v*c,h+z0)
    def cub(u,v,h,a,b,d,m):box(*p(u,v,h),a,b,d,m,angle)
    def strip(ps,r,m,n=6):
        for a,b in zip(ps,ps[1:]):beam(p(*a),p(*b),r,m,n)
    def panel(a,b,d,e,m):
        face([p(*v) for v in (a,b,d,e)],m)
    # Continuous longitudinal sections, with a carved arch at each axle.
    # Each station specifies body width, belt height, shoulder width and roof.
    body=[(-2.32,.715,.684,.618,.771),(-2.256,.824,.782,.727,.884),(-2.071,.881,.831,.783,.927),
          (-1.757,.918,.868,.798,.974),(-1.538,.921,.879,.798,1.01),(-.898,.926,.889,.702,1.388),
          (-.633,.929,.88,.674,1.469),(-.198,.932,.868,.671,1.496),(.354,.929,.862,.67,1.479),
          (.589,.924,.847,.699,1.419),(1.245,.919,.815,.791,.999),(1.697,.911,.802,.791,.93),
          (1.989,.871,.772,.772,.86),(2.197,.816,.709,.702,.793),(2.294,.682,.626,.559,.695)]
    wheels=(-1.438,1.443)
    # Monotone cubic sections keep the continuous bonnet and wheel arch
    # reflection while preventing overshoot at the sill and crown.
    slopes=[]
    for i,row in enumerate(body):
        prev,nxt=body[max(i-1,0)],body[min(i+1,len(body)-1)]
        m=[]
        for j in range(1,5):
            if not i or i==len(body)-1:
                m.append((nxt[j]-prev[j])/(nxt[0]-prev[0]));continue
            a=(row[j]-prev[j])/(row[0]-prev[0])
            b=(nxt[j]-row[j])/(nxt[0]-row[0])
            m.append(2*a*b/(a+b) if a*b>0 else 0.)
        slopes.append(m)
    def section(u):
        for i,(a,b) in enumerate(zip(body,body[1:])):
            if a[0]-.00001<=u<=b[0]+.00001:
                d=b[0]-a[0];t=(u-a[0])/d
                return [(1-t)**2*((1+2*t)*p+t*d*g)+t*t*((3-2*t)*q+(t-1)*d*h)
                        for p,q,g,h in zip(a[1:],b[1:],slopes[i],slopes[i+1])]
        raise ValueError(u)
    stations=[a[0]+(b[0]-a[0])*j/5 for a,b in zip(body,body[1:]) for j in range(5)]+[body[-1][0]]
    for t in wheels:
        stations.extend(t+.377*cos(pi*j/24) for j in range(25))
        stations.extend([t-.382,t+.382])
    def bottom(a):
        d=min(abs(a-t) for t in wheels)
        if d>.37701:return .188
        return .341+math.sqrt(max(0,.377**2-d*d))
    def contour(u):
        w,b,m,h=section(u);lo=bottom(u)
        def side(k):
            return [(u,k*v,z) for v,z in [(w-.044,lo),(w-.009,lo+(b-lo)*.21),(w,(lo+b)*.5+.065),
                    (w,b-.036),(w-.021,b),(w-.057,b+.034),(m,h-.046),
                    (m*.941,h-.026),(m*.752,h-.011),(m*.374,h+.004)]]
        return side(-1)+side(1)[::-1]
    # Vertex sharing across horizontal and vertical spans is essential for paint.
    points=[];faces=[];glazing=[]
    sections=sorted(set(round(v,7) for v in stations))
    for u in sections:
        ring=contour(u);n=len(ring)
        base=len(points);points.extend([p(*q) for q in ring])
        if base:
            for j in range(n-1):
                side=j in (5,13) and -1.538<u<=1.245
                windshield=6<=j<=12 and (-1.538<u<=-.898 or .589<u<=1.245)
                if side or windshield:glazing.append(len(faces))
                a=base+j
                faces.append((a-n,a,a+1,a-n+1))
    idx=len(B.faces)
    geo(points,faces,coat,len(faces))
    for j in glazing:B.indices[idx+j]=B.mats.setdefault('automotive',len(B.mats))
    # Flat end plates have their own normals.
    face(points[:n],coat);face(points[-n:][::-1],coat)
    cub(0,0,.20,4.29,1.405,.149,'tire')
    for side in (-1,1):
        k=side
        for u in wheels:
            # Rubber sidewalls, bead, brake disc and machined double spokes.
            def axis(a,b,r,m,n=24):beam(p(u,a*k,.334),p(u,b*k,.334),r,m,n)
            axis(.681,.899,.332,'tire',32)
            axis(.895,.914,.304,'tire',32)
            axis(.911,.923,.239,'rim',40)
            axis(.921,.928,.222,'chrome',40)
            axis(.925,.931,.209,'intake',40)
            axis(.93,.933,.167,'rim',32)
            axis(.932,.934,.156,'#585B5C',32)
            axis(.932,.937,.093,'intake',24)
            axis(.933,.946,.074,'chrome',24)
            for j in range(10):
                t=j*tau/10
                for f in (-1,1):
                    offset=t+f*.067
                    bar(p(u+.052*cos(t),k*.938,.334+.052*sin(t)),
                        p(u+.222*cos(offset),k*.934,.334+.222*sin(offset)),.019,.022,'rim')
            for j in range(5):
                t=j*tau/5
                beam(p(u+.043*cos(t),k*.945,.334+.043*sin(t)),p(u+.043*cos(t),k*.952,.334+.043*sin(t)),.01,'intake',6)
            curve=[]
            for j in range(21):
                a=pi*j/20
                a0=u+.378*cos(a);h=.34+.378*sin(a)
                val=section(a0)[0]
                curve.append((a0,k*(val-.024),h+.008))
            strip(curve,.017,coat)
            strip([(a,v*.96,b)for a,v,b in curve],.037,'tire')
        # Pinned roof edge, sill, door joints, chrome handles and mirrors.
        rise=[];waist=[]
        for a in body[4:11]:
            u,w,b,m,h=a
            rise.append((u,k*(m+.008),h-.049));waist.append((u,k*(w-.055),b+.031))
        strip(rise,.012,'chrome');strip(waist,.011,'chrome')
        for u,top,width in [(-1.476,-.879,.084),(-.139,-.174,.095),(1.169,.561,.07)]:
            w,b,r,h=section(u);tw,tb,tr,th=section(top)
            bar(p(u,k*(w-.053),b+.027),p(top,k*(tr+.013),th-.051),width,.049,'doorRubber' if u==-.139 else coat)
        for j,(u0,u1) in enumerate([(-1.21,-.934),(-.158,-.208),(1.072,1.02)]):
            w,b,_,_=section(u0)
            strip([(u0,k*(w-.012),b),(u0,k*(w+.003),b-.075),(u1,k*.926,.514),(u1,k*.884,.233)],.006,'doorRubber',4)
        strip([(-1.041,k*.88,.236),(1.046,k*.88,.236)],.024,'chrome')
        for u in (-.924,.103):
            cub(u,k*.932,.794,.18,.026,.031,'chrome')
        bar(p(.904,k*.84,.953),p(.876,k*.993,1.032),.041,.062,'intake')
        sphere(*p(.881,1.024*k,1.037),.126,.089,.061,coat,14)
        cub(.771,1.021*k,1.044,.019,.132,.077,'automotive')
        cub(.962,1.078*k,1.035,.071,.021,.021,'turn')
        # Wrap-around head- and tail lamps, side lenses and fender trim.
        for end in (1,-1):
            coords=([(2.313,.386,.563),(2.317,.651,.573),(2.19,.825,.612),(1.964,.884,.669)] if end==1 else
                    [(-2.337,.394,.598),(-2.333,.682,.61),(-2.241,.842,.639),(-2.04,.896,.717)])
            hi=[(u-.034*end if j>=2 else u,v,z+.118-.023*j)for j,(u,v,z) in enumerate(coords)]
            m='lens' if end==1 else 'lampRed'
            for a,b,d,e in zip(coords,coords[1:],hi,hi[1:]):
                panel(*[(u,k*v,z) for u,v,z in (a,b,e,d)],m)
            strip([(u+.006*end,v*k,z+.008)for u,v,z in coords],.012,'chrome' if end==1 else '#F24F26')
            strip([(u+.008*end,v*k,z)for u,v,z in hi],.009,'#E1DFCD' if end>0 else '#A83A2D')
            for j in range(2):
                xx=2.32 if end==1 else -2.34
                for offset,r,finish in [(0,.046,'intake'),(.004,.041,'chrome'),(.009,.033,'lampRed' if end<0 else '#64859D'),(.013,.016,'#B73521' if end<0 else '#EBF3F6')]:
                    a=xx+end*offset
                    beam(p(a,k*(.488+j*.107),.634),p(a+end*.005,k*(.488+j*.107),.634),r,finish,20)
            cub(2.295*end,side*.562,.298,.043,.246,.072,'intake')
        strip([(2.297,k*.386,.678),(2.075,k*.493,.847),(1.548,k*.566,.963),(1.26,k*.65,.986)],.006,'doorRubber')
    # Grille surround and inset details. Plates are deliberately anonymous.
    cub(2.301,0,.551,.043,.786,.21,'intake')
    for j in range(-8,9):
        cub(2.321,j*.043,.561,.013,.009,.188,'doorRubber')
    for i in range(4):
        span=.32+.021*i
        strip([(2.33-.011*(j/8)**2,j*span/8,.458+i*.055+.024*(j/8)**2) for j in range(-8,9)],.008,'chrome')
    for k in (-1,1):
        strip([(2.33,0,.689),(2.324,k*.395,.681),(2.313,k*.318,.442)],.011,'rim')
        for offset,r,m in [(0,.045,'doorRubber'),(.004,.032,'lens'),(.01,.022,'chrome')]:
            beam(p(2.319+offset,k*.62,.307),p(2.326+offset,k*.62,.307),r,m,20)
        strip([(2.32,.451*k,.278),(2.325,.641*k,.261),(2.289,.699*k,.301)],.008,'rim')
    for i in range(3):cub(2.345,0,.258+i*.029,.014,.782,.009,'#444649')
    for tt in [-1,1]:
        cub(tt*2.302,0,.306,.068,.852,.084,'intake')
        cub(tt*2.341,0,.436,.041,.464,.159,'doorRubber')
        cub(tt*2.365,0,.437,.015,.437,.135,'plateBlue')
        for sign in [-1,1]:beam(p(tt*2.373,sign*.194,.482),p(tt*2.38,sign*.194,.482),.008,'chrome',6)
    cub(-2.334,0,.561,.038,.843,.033,'chrome')
    cub(-2.341,0,.704,.031,.582,.014,'chrome')
    strip([(-2.339,-.687,.331),(-2.349,0,.312),(-2.339,.687,.331)],.022,'chrome')
    for j in [-.39,.27]:
        strip([(1.228,j-.276,1.021),(1.168,j+.211,1.057)],.009,'intake')
    cub(-.126,0,1.492,.746,.84,.022,'automotive')
    cub(-.65,0,1.481,.144,.092,.047,coat)
    beam(p(-.645,0,1.491),p(-.842,0,1.631),.009,'intake',6)
