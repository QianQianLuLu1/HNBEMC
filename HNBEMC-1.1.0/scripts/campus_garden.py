"""Front gardens, forecourt lamps and approach paving."""
from kit import *
from forecourt import brush,trim,inside
from trees import tree,bush
from random import Random
def hatch(x,y,w,d,z=.099,pitch=1.66):
    # Clipped diagonal hatch, including the stop line and two narrow white edges.
    for s in (-1,1):
        box(x+s*w/2,y,z,.089,d+.093,.012,'#DCA846')
        box(x,y+s*d/2,z,w+.091,.09,.012,'#DCA846')
        box(x+s*(w/2+.33),y,z,.088,d+1.03,.012,'roadline')
        for j in range(-10,11):
            off=j*pitch
            u=max(-w*.5,-d*.5-off);v=min(w*.5,d*.5-off)
            if v-u<.136:continue
            bar((x+u,y+s*(off+u),z+.001),(x+v,y+s*(off+v),z+.001),.106,.011,'#E5B34A')

def stone():
    from stonework import lida_stone,plaque
    lida_stone()
    plaque()

def lida_yard():
    from site_sections import LIDA_AXIS as x,LIDA_GRID
    from mobility import sedan
    from ornamental import hedge
    rng=Random(301)
    group('立达楼｜门廊下车道和两侧铺装','道路细节',{'依据':'全景 48、1_d 及校方航拍，门廊下方保留侧向通道'})
    a,b,w=LIDA_GRID
    hatch(x,(a+b)/2,w,b-a,.048)
    for sign in (-1,1):
        for i in range(12):
            y=77.73+.913*i
            box(x+sign*3.614,y,.102,.209,.907,.126,'granite')
        for i in range(2):
            for j in range(27 if sign==1 else 14):
                xx=x+sign*(3.913+j*.868)
                box(xx,77.714+.721*i,.06,.833,.674,.061,'westPaver')
        # Low greens along the lateral drive, curved back at the columns.
        inner=x+sign*3.722
        end=x+(36.78 if sign>0 else -16.21)
        x1,x2=sorted([inner,end])
        box((x1+x2)/2,83.473,.052,x2-x1,9.416,.109,'medianLawn')
        pts=[(x+sign*3.94,87.934),(x+sign*4.182,85.774),(x+sign*4.83,84.74),
             (x+sign*7.19,84.24),(x+sign*10.03,84.23),(x+sign*12.306,84.563)]
        hedge(pts,.868,.097,.769 if sign<0 else .658,rng,False)
        for j in range(8 if sign==-1 else 18):
            x0=x+sign*(4.69+1.517*j)
            bush(x0,87.639,.786,rng.uniform(.627,.948),.095,'green')
        for j in range(4 if sign==-1 else 9):
            xx=x+sign*(4.59+j*2.676)
            # The crown may be turned or offset for the signboard. Retain
            # a continuous trunk from its own planting socket to the crown.
            from planting import plan
            name=f'SM_小叶黄杨_{xx:.1f}_94.2'
            dx,dy=plan()['调整'].get(name,[0.]*5)[3:5]
            cyl(xx+dx,94.153+dy,.563,.046,1.154,'#675342',9)
            bush(xx,94.153,1.182,1.358,.842,'green')['枝托']='#675342'
        # The poster frames on the return wall are kept free of invented text.
        xx=x+sign*5.466
        for d in (-1.371,1.371):
            cyl(xx+d,94.658,1.068,.051,2.04,'metal')
        box(xx,94.655,1.706,2.969,.192,1.328,'steel')
        box(xx,94.55,1.706,2.822,.026,1.22,'#BED3CE')
        box(xx,94.524,2.093,2.464,.024,.097,'white')
    # Split service hatch on the west edge of the box junction.
    bx=x-2.893
    box(bx,79.775,.042,1.193,1.483,.029,'#7D7B70')
    for k in (-1,1):
        yy=79.775+k*.358
        box(bx,yy,.054,1.146,.701,.012,'stone')
        for s in (-1,1):
            box(bx+s*.469,yy,.061,.028,.061,.004,'#847C73')
            box(bx+s*.556,yy,.061,.008,.667,.004,'#BCB19C')
            box(bx,yy+s*.334,.061,1.114,.009,.004,'#BCB19C')
    for i in range(7):
        a=-.545+i*.179
        bar((bx+a,79.161,.063),(bx+a+.052,79.114,.063),.009,.004,'#AB9F88')
    for j in range(13):
        for k in (1,-1):
            xx=x+4.51+(j+.5)*.84
            box(xx,81.84+k*2.294,.127,.804,.341,.053,'westPaver')
    trim('路缘与石板',.007)
    # The west lawn fills the front of 48_b. Keep it continuous around
    # the raised stone bed, with lower grass near the kerb.
    grass=Random(48042)
    v=[];faces=[]
    for n in range(33147):
        dx=grass.uniform(-16.18,-3.811)
        y=grass.uniform(78.814,84.135)
        if (dx+8.806)**2/1.79**2+(y-81.694)**2/1.17**2<.91:continue
        h=grass.uniform(.022,.081)*(.87+.21*sin(dx*1.82+y*3.9)+.13*cos(8.71*dx-y))
        for k in range(3):
            a=2.4*(k+n)
            w=grass.uniform(.002,.005)
            u=w*sin(a);d=w*cos(a);p=len(v)
            v.extend([(x+dx+u,y-d,.104),(x+dx-u,y+d,.104),(x+dx+.034*cos(a),y+.034*sin(a),.108+h)])
            faces.append((p,p+1,p+2))
    geo(v,faces,'medianLawn')
    for i,(xx,col) in enumerate([(x-8.992,'#302F36'),(x+8.25,'glass3'),(x-15.31,'#63616B')]):
        group(f'立达楼｜侧道停车 {i+1}','道路细节',{'停车位':'立达楼侧道'})
        sedan(xx,90.206,col,flip=i!=1,z0=.043)
    group('立达楼｜树冠及宣传栏','校园设施')
    for i in range(9):
        bush(x-15.247+.177*sin(i),79.772+i*.587,.635,.942+.157*sin(i*.58),.108,'green')
    for j,(dx,y,h,k) in enumerate([(-15.61,81.49,14.264,'avenue'),(-12.63,85.212,10.489,'round'),
            (-9.169,86.259,7.441,'round'),(-5.893,85.66,7.617,'round'),
            (5.438,85.71,7.696,'round'),(8.625,86.024,10.66,'round'),
            (11.831,82.624,12.631,'green'),(15.942,85.914,14.113,'green'),
            (20.498,83.141,11.104,'green'),(25.746,85.065,10.733,'round'),
            (30.118,81.445,11.213,'green'),(34.212,84.065,9.326,'green')]):
        t=tree(x+dx,y,h,k,.113)
        if j in (3,4):
            t.scale.x*=.792;t.scale.y*=.917
        if j==0:
            t.scale.x*=1.436;t.scale.y*=1.171
        if j>=6:
            for i in range(9):
                a=tau*i/9
                bush(x+dx+cos(a)*1.29,y+sin(a)*1.29,.896,rng.uniform(.56,.88),.119,'green')
    for j in range(7):
        xx=-121.97+j*3.175;yy=79.493
        for t in (-1,1):
            cyl(xx+t*.868,yy,1.194,.057,2.345,'#942522',8)
            box(xx+t*.873,yy,2.465,.126,.124,.262,'lacquer')
        box(xx,yy,1.609,1.746,.126,1.861,'lacquer')
        box(xx,yy-.069,1.614,1.346,.021,1.426,'#EEE5DA')
        for row in range(6):
            box(xx-.095,yy-.085,2.11-row*.182,1.019 if not row else .856,.012,.068 if not row else .027,'#D4B99A')
    flush()

def entrance_hatch(x,y,w,front,depth,pitch,slope,phase,join):
    """Diamond pattern on the 2025 entrance photographs, in ground coordinates."""
    # Use the measured first row of crossings and clip each painted line to
    # the rectangular marking. The historical panoramic views predate it.
    y0=-front-depth
    y1=-front
    half=w*.5
    ink='warningPaint'
    for sign in (-1,1):
        box(x+sign*half,y+(y1+y0)*.5,.048,.113,depth+.081,.011,ink)
        box(x,y+(y1 if sign>0 else y0),.048,w+.113,.116,.011,ink)
        for j in range(-4,5):
            a=phase+j*pitch
            def pos(t):return a+sign*(t+join)/slope
            cuts=[sign*(s*half-a)*slope-join for s in (-1,1)]
            lo=max(y0,min(cuts))
            hi=min(y1,max(cuts))
            if hi-lo<.075:continue
            z=.0487+sign*.0003
            bar((x+pos(lo),y+lo,z),(x+pos(hi),y+hi,z),.142,.011,ink)
    # White pavement boundary to the immediate left and right of the hatch.
    for sign in (-1,1):
        box(x+sign*(half+.261),y+(y1+y0)*.5,.047,.079,depth+.89,.009,'streetPaint')

def classrooms():
    rng=Random(1653)
    group('老教学区｜门廊广场、网格禁停标线及台阶踏面','道路细节')
    from site_sections import CLASSROOMS,LIDA_AXIS
    for x,y,w,depth in CLASSROOMS:
        if x==LIDA_AXIS:continue
        # The asphalt ends at the bottom riser. Keep the short access roads
        # level with the avenue instead of putting a slab across the junction.
        old=x<-169
        if not old:box(x,y-depth/2,.044,w,depth,.098,'asphalt')
        for sign in (-1,1):
            stop=3.876 if old else 0
            box(x+sign*(w/2+.039),y-(depth+stop)/2,.074,.208,depth-stop,.113,'curb')
            box(x+sign*(w/2+.055),y-(depth+stop)/2,.14,.21,depth-stop,.022,'granite')
            for j in range(1,ceil(depth-stop)):
                box(x+sign*(w/2+.055),y-j-stop,.152,.216,.019,.009,'joint')
        if old:
            if x<-300:entrance_hatch(x-.099,y,4.557,5.684,5.003,1.329,3.563,.072,6.55)
            else:entrance_hatch(x,y,4.827,4.401,6.286,1.481,2.567,.092,6.819)
            for sign in (-1,1):
                span=depth-10.941
                box(x+sign*(w*.5-.161),y-depth+.43+span*.5,.047,.067,span,.009,'streetPaint')
        else:hatch(x,y-8.69,w-1.236,6.421)
        if x<-100 and not old:
            for sign in (-1,1):
                for j in range(5):
                    bush(x+sign*(w/2+2.1+j*1.31),y-5.27,.91,.95,.074,'red' if j==1 else 'green')
            for sign in (-1,1):
                box(x+sign*(w/2+3.143),y-5.404,.157,5.77,1.76,.18,'granite')
                box(x+sign*(w/2+3.143),y-5.404,.266,5.48,1.49,.054,'soil')
    trim('路缘微倒角',.009)
    lida_yard()
    stone()
    group('老教学区｜门前树池、路灯与直立式导向牌','校园设施')
    from service_detail import BODA_PIT,BODA_BEDS
    for j,(x,y) in enumerate([(-231.07,83.61),(-211.64,83.32),(-332.18,84.02),BODA_PIT]):
        from plaza_detail import turned
        turned(x,y,[(1.138,0),(1.26,0),(1.26,.336),(1.244,.347),(1.138,.347)],'curb',36)
        cyl(x,y,.17575,1.138,.3515,'soil',36)
        t=tree(x,y,[8.69,10.39,11.72,8.325][j%4],'green',.3515)
        if j==3:
            t['依据']='54_b 左侧树池，51_f 展板右后方的树带。位置为配景估计。'
            t.scale.x*=.753;t.scale.y*=.79
        for i in range(10):
            a=tau*i/10
            bush(x+cos(a)*.843,y+sin(a)*.843,.589,rng.uniform(.47,.76),.3515)
    for sign in (-1,1):
        for x in ([LIDA_AXIS+sign*10.11,-219.78+sign*11.92] if sign==1 else [-219.78+sign*11.92]):
            y=77.907
            cyl(x,y,3.69,.073,7.251,'brushed',10,.047)
            cyl(x,y,.857,.124,1.568,'#1A5894')
            beam((x,y,6.372),(x+sign*1.071,y,7.074),.056,'silver')
            box(x+sign*1.391,y,7.116,.696,.273,.109,'silver')
            box(x+sign*1.391,y,7.067,.617,.231,.043,'frost')
            box(x+sign*.352,y,3.652,.613,.07,1.32,'lacquer')
            box(x+sign*.352,y,4.354,.779,.071,.043,'silver')
    for x,y,h,k in [(*BODA_BEDS[1],8.878,'round'),(-329.574,85.16,9.412,'round'),
        (-231.28,78.85,14.14,'avenue'),(-210.74,79.03,13.71,'avenue')]:
        t=tree(x,y,h,k,.271 if x<-295 else .078)
        if x<-295:
            t.scale.x*=.83
            t.scale.y*=.86
    import ornamental
    ornamental.median()
    ornamental.zhixin()
    from offices import garden
    garden()
    flush()

def library(fine):
    from site_sections import WEST_TOPIARY,WEST_PINES,WEST_POTS
    rng=Random(21)
    # Nov 15 photograph, viewed west: separate winter outlines and yellow
    # crowns by the projected stems. Heights are visual estimates. A rounded
    # pair of grid coordinates identifies a pit, never its placement.
    dense={34:[197],41:[137,173,181,197,213],83:[129,145,165,173,197,213,229],90:[137,173,189,213]}
    heights={(34,197):13.68,(41,213):13.34,(41,197):10.37,(41,221):13.88,(41,229):11.63,
             (83,197):13.52,(83,213):11.18,(83,229):11.28,(83,221):12.52,(83,237):13.35,(90,221):12.11}
    for x,y in fine['trees']:
        h=rng.uniform(9.71,13.55)
        kind='gold' if rng.random()<.337 else 'light'
        # On gate_east.jpg the westward sightline clears the ginkgo strip
        # and crosses the upper ribbon of the sports hall. Keep every root.
        if y<36 and x>=230:
            h=7.83+.38*(h-9.71)
            if x>=254:kind='light'
        i,k=round(x),round(y)
        if x<=240:
            kind='gold' if i in dense[k] else 'light'
            h=heights.get((k,i),h)
        a=tree(x,y,h,kind,.406)
        width=.779 if kind=='gold' and x<=240 else .808
        a.scale.x*=width;a.scale.y*=width
        a['叶量依据']='图书馆东侧秋季照片的可见轮廓，遮挡及画外为估计。'
    for _ in range(40):rng.random()  # Keep the established seed sequence outside this block.
    from site_sections import GATE_PITS
    for x,y,h in GATE_PITS:
        a=tree(x,y,h,'green',.6625)
        a.scale.x*=.782 if y<62 else .897
        a.scale.y*=.794 if y<62 else .904
        if y<62:a.scale.z*=.918
        # Keep a narrow opening for the trunk inside each raised stone pit.
        for i in range(8):
            t=i*pi/4
            bush(x+.669*cos(t),y+.669*sin(t),.354,.343,.6625)
    for x,y in WEST_TOPIARY:
        t=tree(x-.283 if x<50 else x,y,rng.uniform(6.116,6.976),'shaped',.291)
        t.scale.x*=1.17;t.scale.y*=1.239
        t.scale.z*=1.063 if x<50 else .978
        for k in range(6):
            a=k*tau/6
            bush(x+cos(a)*1.424,y+sin(a)*.649,.611,.498,.294,'green')
    for x,y,h in WEST_PINES:
        t=tree(x,y,h,'pine',.038)
        t.scale.x*=.756;t.scale.y*=.756
        for i in range(12):
            a=i*tau/12
            bush(x+1.416*cos(a),y+1.388*sin(a),.853,rng.uniform(.578,.982),.071,'green')
    for y0 in (35,89):
        for x0 in (54,60,125,130):
            # Avoid the mapped westernmost ginkgos and the new stone rims.
            x,y=(124.,y0 if x0==125 else (42. if y0==35 else 82.)) if x0>100 else (x0,y0)
            tree(x,y,rng.uniform(6.2,8.7),'green',.117 if x0>100 else 0)
            for j in range(13):
                a=j*tau/13
                spread=1.722 if x0>100 else 2.08
                bush(x+spread*cos(a),y+spread*sin(a),.771 if x0>100 else .85,.73,.117 if x0>100 else .1,'green')
    for y in (57.4,66.6):
        for j in range(11):bush(141.42+(j-5)*.758,y,.57,.39,.3,'red')
    for x,y,z in WEST_POTS:
        for dx in (-.608,.516):
            bush(x+dx,y,.619 if z<1 else .694,.498 if z<1 else .952,z+.034,'red' if z<1 else 'green')
    for y in (14,111):
        for x in range(87,301,9):
            if 120<x<152 or 255<x<270 or (y==111 and x in (114,231)):continue
            h=rng.uniform(8,15)
            if y==14 and 159<=x<=249:continue # Read plan tree pits instead
            tree(x,y,h,'green')
    # South planting strip between the access lane and the curving pond walk.
    for x in range(130,287,9):
        if 150<x<161 or 238<x<261:continue
        h=rng.uniform(8,13)
        if 161<=x<261:continue # Same patch, preserve seeded order elsewhere
        tree(x,20.4+.002*(x-130),h,'green')
