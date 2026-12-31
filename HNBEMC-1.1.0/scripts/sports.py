"""Athletic grounds in Donghu campus coordinates.

Map bounds locate the pitches. Racing bends are fitted to the unevenly
sampled map ring. The west covered dais follows track.jpg. Outdoor
court geometry and colours refer to school panoramas 1 and 46, and the June 2026
recruitment fair. Equipment dimensions and ground levels are estimates.
"""
import json
from kit import *
from site_sections import COURT_DATUM,oval_geometry,court_dims,RIM_SETBACK,three_point
from athletics import hoop,track_wall,stair_bank


COL = '运动场'
MARK = '#F6F5E8'
RUBBER = 'rubber'
COURT = 'courtRed'
APRON = 'courtGreen'
TEAL = '#3B9D91'
GRILLE = '#486668'


def _bounds(poly):
    xs, ys = zip(*poly)
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    return (x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0


def _stripe(x,y,w,h,z=.109,colour=MARK):
    # Surface markings are thin pavement paint, drawn as tops only.
    face([(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),
          (x+w/2,y+h/2,z),(x-w/2,y+h/2,z)],colour)


def _outline(x,y,w,h,thick=.083,z=.109):
    for s in (-1,1):
        _stripe(x+s*w/2,y,thick,h+thick,z)
        _stripe(x,y+s*h/2,w-thick,thick,z)


def _arc(x,y,r,w=.085,a=0,b=tau,z=.109,n=48,colour=MARK):
    pairs=[]
    for j in range(n+1):
        t=a+(b-a)*j/n
        pairs.append([(x+r0*cos(t),y+r0*sin(t),z) for r0 in (r-w/2,r+w/2)])
    for p,q in zip(pairs,pairs[1:]):
        face([*p,*reversed(q)],colour)


def _oval(x,y,r,h):
    return [(x+r*cos(j*pi/72),y+s*h+r*sin(j*pi/72))
            for s,k in [(1,0),(-1,72)] for j in range(k,k+73)]


def _football():
    from site_sections import FOOTBALL,PRACTICE_NETS
    from pitch_surface import PITCH,EQUIPMENT,COLOURS
    from pitch_finish import surface
    from pitch_goal import goal
    from stepped_shell import emit
    x,y,w,h=FOOTBALL
    surface()
    sheet=json.loads((ROOT/'data/grounds.json').read_bytes())['football']
    group(PITCH,COL,{'osm_id':'395670321','边界':'航拍草皮外缘与白线分开回投，四角收弧',
                     '条带':'17 段含两端裁切带。色带按 2026 年看台合影估排。场线嵌入同一壳体。',
                     '球场白线宽长_m':[w,h]})
    emit((sheet['xyz'],sheet['faces'],[COLOURS[k] for k in sheet['colours']]))
    group(EQUIPMENT,COL,{'说明':'固定门框、后撑、角旗。四面球网在同集合用独立曲线编辑。'})
    for s in (-1,1):
        by=y+s*h/2
        goal(x,by,s,False)
        for t in (-1,1):
            a=x+t*w/2
            cyl(a,by,(1.74+.109)/2,.028,1.74-.109,MARK,n=8)
            # A short textile return, a dropped tip and a curled free edge.
            rows=[]
            for i in range(7):
                u=i/6
                mid=1.572-.108*u*u
                rows.extend((a+.028+.417*u,by+.096*u+.033*sin(u*6.04),mid+k*(.148-.118*u))
                            for k in (-1,1))
            geo(rows,[(2*i,2*i+2,2*i+3,2*i+1)for i in range(6)],'#EEAF27',6)
    for gx,gy,s in PRACTICE_NETS:
        group('田径场｜南半场训练小球门·'+('东' if s>0 else '西'),COL,
              {'依据':'校方田径场航拍，移动设施位置和大小估算'})
        goal(gx,gy,s,True)
    flush()


def _grandstand(line,y):
    import grandstand
    grandstand.structure()
    grandstand.membrane()


def _flood(x,y,h,s,*,foot=None):
    k=3 if h>10 else 1
    if foot is not None:
        # A single footing reaches its pavement or the soil at grade. The
        # pole starts at the top of the socket, not inside the foundation.
        cyl(x,y,(.9+foot)/2,.22,.9-foot,'#92958F',24)
        cyl(x,y,(.9+h)/2,.128,h-.9,'#E6E6DA',18,r2=.063)
    else:
        cyl(x,y,.48,.22,.84,'#92958F')
        cyl(x,y,h/2,.128 if k>1 else .09,h,'#E6E6DA',r2=.063)
    for row in range(2 if k>1 else 1):
        z=h-.62*row
        box(x,y,z,.15,k*1.27,.105,'#C6CBCE')
        for i in range(k*2):
            yy=y+(i-k+.5)*.6
            box(x+.15*s,yy,z+.25,.34,.48,.42,'#424747')
            box(x+.333*s,yy,z+.25,.036,.429,.36,'#FFF9E4')


def _south_events():
    import random
    from site_sections import THROWS,sector,JUMP_PIT,TAKEOFF,RUNWAY
    for k,row in enumerate(THROWS):
        x,y,r,start,end=row
        group('南弯道｜'+('西' if k==0 else '东')+'投掷区',COL,
              {'依据':'旧航拍 1_l。绿地、圆形投掷圈按足球白线估算，挡板细节与现状待核'})
        slab(sector(row),.089,.097,'throwGrass')
        cyl(x,y,.095,1.177,.012,'throwRing',64)
        _arc(x,y,1.081,.039,z=.105,n=72,colour='brushed')
        # Short curved stop board, with the throwing side opening toward the grass.
        a=(start+end)*pi/360
        def ring(s,t):return (x+s*cos(t),y+s*sin(t))
        turn=[a+.573*(i/12-1) for i in range(25)]
        slab([ring(s,t) for s,angles in ((1.164,turn),(1.069,turn[::-1])) for t in angles],.101,.19,MARK)
        for sign in (-1,1):
            t=a+sign*pi/2
            box(*ring(1.34,t),.099,.61,.054,.006,MARK,t)
    group('南弯道｜双助跑道与沙坑',COL,
          {'依据':'旧全景 1_l 和田径场近年航拍下缘。沙坑朝向和三条纵线可辨，助跑道西端与遮挡起跳板为估计'})
    x0,y0,x1,y1=JUMP_PIT
    start,cy,width=RUNWAY
    for k in (-1,0,1):
        _stripe((start+x0)/2,cy+k*width,x0-start,.053,.094)
    for x,s in TAKEOFF:
        y=cy+s*width*.5
        _stripe(x,y,.427,width-.045,.097,'#793F30')
        _stripe(x,y,.294,width-.078,.099,MARK)
        _stripe(x+.17,y,.036,width-.097,.098,'#C38856')
    def frame(d):
        return [(x0+d,y0+d),(x1-d,y0+d),(x1-d,y1-d),(x0+d,y1-d)]
    slab(frame(0),.001,.108,'throwRing',[frame(.128)])
    # The sand is set inside a real opening cut in the red apron. Small,
    # bounded surface ripples keep the edge below the four concrete returns.
    rng=random.Random(15372)
    cols,rows=53,25
    pts=[];faces=[]
    for j in range(rows+1):
        for i in range(cols+1):
            z=.077+.005*sin(i*1.54+j*.23)+rng.uniform(-.008,.008)
            pts.append((x0+.128+i*(x1-x0-.256)/cols,y0+.128+j*(y1-y0-.256)/rows,z))
            if i and j:
                n=len(pts)-1
                faces.extend([(n-cols-2,n-cols-1,n),(n-cols-2,n,n-1)])
    geo(pts,faces,'jumpSand')


def _track(track,decor=True):
    group('田径场_八道环线',COL,{'osm_relation':'18198930','拟合':'地图中轴、直道长度与两侧分道线航拍回投'})
    x,y,outer,shoulder,lane=oval_geometry(track['points'])
    inner=outer-8*lane
    # True void for the infield. Red event aprons remain visible behind goals.
    slab(_oval(x,y,outer+.35,shoulder),0,.089,RUBBER,[_oval(x,y,inner,shoulder)])
    from site_sections import JUMP_PIT
    a,b,c,d=JUMP_PIT
    slab(_oval(x,y,inner,shoulder),0,.089,'rubberEnd',[[(a,b),(c,b),(c,d),(a,d)]])
    for i in range(9):
        r=inner+i*lane
        for s in (-1,1):
            _stripe(x+s*r,y,.059,2*shoulder,.097)
            _arc(x,y+s*shoulder,r,.059,0 if s>0 else pi,pi if s>0 else tau,.097,112)
    _stripe(x-inner-4*lane,y+shoulder-1.24,8*lane,.135,.098)
    for i in range(8):
        r=inner+(i+.5)*lane
        # Staggered starts along the south turn and exchange-zone ticks.
        t=pi + (i*lane*tau)/r
        qx,qy=x+r*cos(t),y-shoulder+r*sin(t)
        box(qx,qy,.097,lane,.105,.009,MARK,t)
        for s in (-1,1):
            _stripe(x+s*r,y+s*32,lane,.086,.098)
            _stripe(x+s*r,y-s*27,.68*lane,.09,.098,'#E3B749')
    _south_events()
    _grandstand(x-outer,y)
    group('田径场_围栏与照明',COL,{'说明':'北端两座灯柱移出弯道步行区，灯位及高度估计，待现场核实。'})
    from track_stations import SW_FLOOD
    from bend_strip import NORTH_LIGHTS
    for s in (-1,1):
        xx=x+s*(outer+.96)
        for t in (-1,1):
            if t>0:
                xx0,yy0,foot=NORTH_LIGHTS[int(s>0)]
                _flood(xx0,yy0,17,-s,foot=foot)
            else:
                xx0,yy0=SW_FLOOD if s==-1 else (xx,y-51)
                _flood(xx0,yy0,17,-s)
    if decor:track_wall(x,y,outer,shoulder)


def _basket(x,y,w,h):
    w,h=court_dims(x,y,w,h)
    _stripe(x,y,w,h,.094,COURT)
    _outline(x,y,w,h,.05,.0971)
    _stripe(x,y,w,.05,.0975)
    cyl(x,y,.0946,1.79,.0011,APRON,54)
    _arc(x,y,1.8,.059,z=.0972,n=88)
    for s in (-1,1):
        by=y+s*h/2
        _stripe(x,by-s*2.9,4.9,5.8,.0952,APRON)
        _outline(x,by-s*2.9,4.9,5.8,.059,.0964)
        _arc(x,by-s*5.8,1.8,.059,z=.0969,n=82)
        # Free-throw lane marks, a no-charge arc and short parallel returns.
        for t in (-1,1):
            for d,l in ((1.69,.052),(2.56,.32),(3.71,.054),(4.64,.054)):
                _stripe(x+2.46*t,by-s*d,.149,l,.0969)
            _stripe(x+t*1.25,by-s*1.375,.055,.417,.0969)
        _arc(x,by-s*RIM_SETBACK,1.25,.054,0 if s<0 else pi,pi if s<0 else tau,.0969,42)
        r,side,phi,run=three_point(w)
        for t in (-1,1):_stripe(x+t*side,by-s*run/2,.05,run,.0969)
        start=pi if s>0 else 0
        _arc(x,by-s*RIM_SETBACK,r,.05,start+phi,start+pi-phi,.0969,112)
        hoop(x,by,s,x>-100)


def _net(x,y,span,z0,z1,along_y=False):
    def pt(f,z):
        return (x,y+span*f,z) if along_y else (x+span*f,y,z)
    for f in (-.5,.5):
        a,b,c=pt(f,(z1+.3)/2)
        cyl(a,b,c,.052,z1+.24,TEAL)
    for i in range(9):
        z=z0+(z1-z0)*i/8
        bar(pt(-.5,z),pt(.5,z),.019,.037 if i==8 else .012,MARK if i==8 else GRILLE)
    for i in range(61):
        f=i/60-.5
        bar(pt(f,z0),pt(f,z1),.013,.013,GRILLE)


def _tennis(x,y,w,h):
    box(x,y,.048,w,h,.092,'#3A8373')
    for t in (-1,1):
        a=x+t*w/4
        _stripe(a,y,10.97,23.77,.099,'#457B9B')
        _outline(a,y,10.97,23.77,.055,.1012)
        for s in (-1,1):
            _stripe(a+s*4.115,y,.055,23.77,.1012)
            _stripe(a,y+s*6.4,8.23,.055,.1012)
        _stripe(a,y,.055,12.8,.1012)
        _net(a,y,12.81,.105,1.12)


def _court_fence(x0,y0,x1,y1):
    corners=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        n=ceil(dist(a,b)/4.0)
        ux,uy=(b[0]-a[0])/n,(b[1]-a[1])/n
        for j in range(n):
            x,y=a[0]+ux*j,a[1]+uy*j
            cyl(x,y,1.72,.057,3.32,GRILLE,6)
            if j==n//2 and i in (1,3):continue
            for z in (.21,1.75,3.32):
                bar((x,y,z),(x+ux,y+uy,z),.032,.038,GRILLE)
            for k in range(1,13):
                cyl(x+k*ux/13,y+k*uy/13,1.75,.009,3.1,GRILLE,4)


def build(decor=True):
    site=json.loads((ROOT/'data/site.json').read_text(encoding='utf-8'))
    features=json.loads((ROOT/'data/campus.geojson').read_text(encoding='utf-8'))['features']
    _track(site['track'],decor)
    flush()
    for ft in features:
        if ft['properties'].get('leisure')=='pitch' and ft['properties'].get('sport')=='soccer':
            _football()
    flush()
    previous=set(collection(COL).objects)
    for ft in features:
        tags=ft['properties']
        sport=tags.get('sport')
        if tags.get('leisure')!='pitch' or sport not in ('soccer','tennis','basketball','volleyball'):
            continue
        pts=ft['geometry']['coordinates'][0]
        if sport=='soccer':continue
        name={'tennis':'网球场','basketball':'篮球场','volleyball':'排球场'}[sport]
        group(name+'_'+str(tags['id']),COL,{'osm_id':str(tags['id'])})
        x,y,w,h=_bounds(pts)
        if sport=='basketball':
            _basket(x,y,w,h)
        elif sport=='tennis':
            _tennis(x,y,w,h)
        else:
            from site_sections import volleyball
            x,y,w,h=volleyball(tags['id'],x,y,w,h)
            _stripe(x,y,w,h,.094,COURT)
            _outline(x,y,w,h,.058,.0961)
            for offset in (-3,0,3):
                _stripe(x+offset,y,.058,h,.0961)
            _outline(x,y,13.25,6.04,.042,.0966)
            for j in (-1,1):_stripe(x+j*1.98,y,.042,6.04,.0969)
            if tags['id']!=1324927180:_net(x,y,h+.73,1.51,2.51,True)
        obj=flush()
        if obj:obj['场地类型']=name
    from site_sections import BADMINTON
    group('两片羽毛球场｜双打与单打界线',COL,{'依据':'东湖旧全景 1_d、46_f 可见两片附属场线，位置据此估计'})
    for x,y in BADMINTON:
        _outline(x,y,6.1,13.4,.048,.0922)
        for s in (-1,1):
            _stripe(x+2.59*s,y,.042,13.4,.0927)
            _stripe(x,y+s*1.98,6.1,.042,.0931)
            _stripe(x,y+s*5.94,6.1,.042,.0931)
            _stripe(x,y+s*4.34,.042,4.72,.0936)
    group('南区网球场｜金属围网与双向入口',COL)
    _court_fence(-97.57,-129.25,-60.53,-91.67)
    stair_bank(decor)
    group('球场｜背侧补光灯与光伏板',COL)
    for x,s in [(-97.14,1),(-61.395,-1)]:
        for y in (-89.79,-57.31,-24.78,7.38):
            if y>0 and x<-80:continue
            _flood(x,y,7.43,s)
            cyl(x,y,7.925,.043,.546,'brushed')
            panel=(x-.032*s,y,8.19)
            bar((panel[0],y-.468,8.04),(panel[0],y+.468,8.34),.656,.04,'silver')
            for i in range(5):
                xx=x-.032*s+(i-2)*.125
                bar((xx,y-.44,8.069),(xx,y+.44,8.35),.118,.029,'#28435A')
    for xx in (-158.96,-141.28,-122.65):_flood(xx,27.274,7.46,1)
    for x,y in [(-97,-124),(-61.11,-124),(-97,-98),(-61.11,-98)]:_flood(x,y,7.69,1 if x<-80 else -1)
    flush()
    for ob in collection(COL).objects:
        if ob not in previous:
            ob.location.z+=COURT_DATUM
            ob['场地基准偏移_m']=COURT_DATUM

