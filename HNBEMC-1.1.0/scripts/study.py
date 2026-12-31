"""Smaller editable stages. Use the same metres, plan rings and profile stations as the final build."""
from kit import *
from site_sections import *
import json
M='clay'
COL='白模｜主要构筑物'
def mass(b,lib):
    uid=b['id']
    group(str(uid)+'_'+b['name'],'白模',{'osm_id':str(uid),'来源':b['source']})
    height=b['height'];pts=b['points']
    if b['kind']=='library':
        slab(pts,0,3.79,M,b['holes'])
        group('白模｜四翼上部和双门廊',COL)
        for label,a,d in (('upper',3.79,24.041),('parapets',24.041,24.79)):
            for part in lib[label]:slab(part['points'],a,d,M,part['holes'])
        for s in (-1,1):
            for offset,width in ((14.033,4.786),(28.94,2.798)):
                box(68.79,LIB_AXIS+offset*s,25.762,1.37,width,3.938,M)
            box(119.183,LIB_AXIS+13.19*s,13.342,1.045,4.35,26.684,M)
        for x,z in ((68.64,28.49),(119.14,28.535)):
            box(x,LIB_AXIS,z,1.07,60.678,1.82,M)
            for s in (-1,1):box(x,LIB_AXIS+28.4*s,25.89,1.12,2.4,4.212,M)
        box(70.21,LIB_AXIS,3.974,8.59,2*WEST_HALF,.31,M)
        for i in range(WEST_FLIGHTS):
            step=(WEST_LANDING-WEST_TREAD)/WEST_FLIGHTS
            z=.102+(i+1)*(WEST_RISE-.102)/WEST_FLIGHTS
            box(WEST_TREAD+(i+.5)*step,LIB_AXIS,z/2,step,2*WEST_HALF,z,M)
        for s in (-1,1):
            box(70.84,LIB_AXIS+s*11.723,25.248,7.41,.241,5.998,M)
        for j in range(5):
            box(72.283,LIB_AXIS+(j-2)*5.864,27.913,7.67,.316,.454,M)
        return
    if b['kind']=='gym':
        import gym_geometry as G
        # The first loop stays the original eave outline, marked as such.
        B.props['轮廓说明']='校核轮廓为屋檐投影。平面定位取自底图。'
        slab(pts,0,15.37,M)
        group('白模｜致美楼内收体量与波浪屋盖',COL)
        def mapped(x,y,z):return (*G.mapped(pts,x,y),z)
        for j in range(36):
            lo,hi=[13-99*(j+s)/36 for s in (1,0)]
            vv=[mapped(x,y,G.eave(y)+z)for z in (-G.DEPTH,0) for x,y in ((-14.2,lo),(49.2,lo),(49.2,hi),(-14.2,hi))]
            geo(vv,quads,M)
            row=[mapped(x,y,z)for z in (15.277,0.) for x,y in ((-10.33,lo),(45.33,lo),(45.33,hi),(-10.33,hi))]
            for i in range(4,8):row[i]=(*row[i][:2],G.eave(lo if i<6 else hi)-G.DEPTH+.011)
            geo(row,quads,M)
        return
    slab(pts,0,height+b.get('floor_z',0.),M,b['holes'])
    if uid in (1318424887,1318424886):
        group('白模｜'+b['name']+'双坡与通风山墙',COL)
        p,L,half=blue_section(pts,height)
        for s in (-1,1):
            v=s*(half-1.14);m=v*(1-BLUE_CUT)
            for quad in ((p(-.177,v,0),p(L+.177,v,0),p(L-BLUE_EAST,m,BLUE_CUT),p(BLUE_WEST,m,BLUE_CUT)),
                         (p(BLUE_WEST,m,BLUE_CUT),p(L-BLUE_EAST,m,BLUE_CUT),p(L-BLUE_EAST,0,1),p(BLUE_WEST,0,1))):
                face(quad if s>0 else quad[::-1],M)
        for k,(u,v) in enumerate(((-.177,BLUE_WEST),(L+.177,L-BLUE_EAST))):
            q=half-1.14;m=q*(1-BLUE_CUT)
            edges=[p(u,-q,0),p(u,q,0),p(v,m,BLUE_CUT),p(v,-m,BLUE_CUT)]
            face(edges if not k else edges[::-1],M)
            tip=[edges[3],edges[2],p(v,0,1)]
            face(tip if not k else tip[::-1],M)
        slab(pts,height,height+.11,M)
    elif uid==677620786:
        group('白模｜食堂起伏屋盖',COL)
        from dining import roof_point
        for i in range(32):
            for j in range(7):
                vs=[roof_point(2*(i+p),4*(j+q),z) for z in (-.442,0.) for p,q in ((0,0),(0,1),(1,1),(1,0))]
                geo(vs,quads,M)
        slab(pts,height,10.937,M)
    elif uid in (645821111,645821113):
        from buildings import Wall
        first=uid==645821113
        f=Wall(*pts[4:6] if first else pts[:2])
        group('白模｜'+b['name']+'外廊',COL)
        mid=f.L/2
        for s in (-1,1):
            for d in ((2.061,3.628) if first else (2.738,)):
                f.block(mid+s*d,2.47,1.96,.648,.73,3.92,M)
        f.block(mid,1.55,3.956,8.46 if first else 6.95,3.13,.331,M)

def gates():
    from gate_stations import GATE_NORTH,GATE_SOUTH,SOUTH_PYLON,NORTH_PYLON,orient,GROUND,WALK
    group('白模｜西门门额与双柱',COL,{'依据':'旧全景 56，保留历史形态'})
    x=-357.65
    for y,w,d,z in ((53.881,5.756,3.045,WALK),(SOUTH_PYLON,.787,2.361,GROUND),
                    (NORTH_PYLON,.787,2.361,GROUND),(72.81,2.04,2.75,WALK)):
        box(x,y,(5.173+z)*.5,d,w,5.173-z,M)
    box(x,77.393,(3.594+WALK)*.5,5.8,6.768,3.594-WALK,M)
    slab([(x-3.42,71.874),(x-1.412,71.874),(x-1.412,73.874),(x+1.412,73.874),
          (x+1.412,71.874),(x+3.42,71.874),(x+3.42,81.36),(x-3.42,81.36)],3.594,4.52,M)
    box(x,(GATE_NORTH+GATE_SOUTH)/2,(5.173+7.75)*.5,3.25,GATE_NORTH-GATE_SOUTH,7.75-5.173,M)
    from gate_stations import crest_prism
    geo(crest_prism(),quads,M)
    orient([flush()])
    group('白模｜东门柱球与门卫室',COL)
    x=GATE_X;d,w,h=GATE_PIER
    from site_sections import GATE_AXIS,GATE_STONE,room_plan
    offset,span,top=GATE_ROOM
    z,r=GATE_ORB
    for s in (-1,1):
        y=GATE_AXIS+d*s
        box(x,y,h/2,w,w,h,M)
        box(x,y,h+.075,w+.15,w+.15,.153,M)
        sphere(x,y,z,r,r,r,M,18)
        slab(room_plan(s),0.,top-.32,M)
        slab(room_plan(s,.341),top-.32,top,M)
        a,b=d+w/2,offset-span/2
        box(x,GATE_AXIS+s*(a+b)/2,4.249,5.063,b-a,1.004,M)
    for r,h in zip(BED_RADII,(.477,.294)):
        cyl(GATE_STONE,GATE_AXIS,h/2,r,h,M,60)
    box(GATE_STONE,GATE_AXIS,1.468,1.611,10.604,2.123,M)
    bridge()
def bridge():
    group('体量｜东湖人行桥','桥梁简模')
    a,b=map(Vector,BRIDGE)
    cross=Vector((a.y-b.y,b.x-a.x)).normalized()
    for j in range(26):
        def p(t,s,z):
            t/=26
            return (*tuple(a.lerp(b,t)+cross*s*(3.42+.95*cos(pi*t)**4)),.116+1.34*sin(pi*t)+z)
        geo([p(j+k,s,z)for z in (-.647,0.) for k,s in ((0,-1),(1,-1),(1,1),(0,1))],quads,M)
        for s in (-1,1):bar(p(j,s,.469),p(j+1,s,.469),.178,.963,M)
    flush()

def stadium(site):
    from sports import _oval,_stripe,_outline
    group('白模｜田径场与内场',COL)
    x,y,r,s,lane=oval_geometry(site['track']['points'])
    inner=_oval(x,y,TRACK_INNER,s)
    slab(_oval(x,y,r+.35,s),0,.089,'#BF9488',[inner])
    slab(inner,0,.104,'#88A28B')
    fx,fy,w,h=FOOTBALL
    _outline(*FOOTBALL,.284,.11)
    _stripe(fx,fy,w,.223,.11)
    group('白模｜西看台三跨膜顶',COL)
    x,y=DAIS_X,DAIS_Y
    import stand_sections as stand
    for v,f,_ in [stand.pedestal(),stand.deck(),stand.screen(),
                  stand.flight(-1),stand.flight(1),
                  *(stand.bleacher(c,w)for _,_,c,w in stand.banks())]:
        geo(v,f,M)
    for i in range(4):
        cyl(x-2.559,y+(i-1.5)*DAIS_BAY,(6.643+DAIS_HEIGHT)/2,.157,6.643-DAIS_HEIGHT,M,12)
    for i in range(3):
        for k in range(12):
            for m in range(5):
                face([sail(i,(k+u)/12,(m+v)/5)for u,v in ((0,0),(0,1),(1,1),(1,0))],M)
    group('白模｜下沉球场与挡墙',COL)
    for a,b,c,d in (COURTS,WEST_COURTS,BADMINTON_PAD):
        box((a+c)/2,(b+d)/2,SPORT_FLOOR-.097,c-a,d-b,.194,'#748F85')
    for part in json.loads((ROOT/'data/grounds.json').read_text('utf8'))['layers']['courtCut']:
        pts=part['points']
        for p,q in zip(pts,pts[1:]+pts[:1]):
            bar((*p,SPORT_FLOOR*.5),(*q,SPORT_FLOOR*.5),.136,-SPORT_FLOOR+.108,M)
    from sports import _bounds
    features=json.loads((ROOT/'data/campus.geojson').read_text('utf8'))['features']
    for ft in features:
        prop=ft['properties']
        if prop.get('leisure')!='pitch' or prop.get('sport') not in ('basketball','tennis','volleyball'):continue
        x,y,w,h=_bounds(ft['geometry']['coordinates'][0])
        if prop['sport']=='volleyball':x,y,w,h=volleyball(prop['id'],x,y,w,h)
        _stripe(x,y,w,h,SPORT_FLOOR+.009,'#D0B8A2' if prop['sport']!='tennis' else '#9DBAB1')
        _outline(x,y,w,h,.183,SPORT_FLOOR+.017)
    for x,y in BADMINTON:_outline(x,y,6.1,13.4,.117,SPORT_FLOOR+.018)
    flush()

def detail():
    import sports,west,pavilion,trackside
    sports.build(decor=False)
    west.build(with_park=False)
    bridge()
    pavilion.shelter()
    trackside.service_desk()
    flush()
