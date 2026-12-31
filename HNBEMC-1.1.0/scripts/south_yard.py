"""Southwest bend. Views 52_f, 52_b and 52_r from a single road junction."""
from kit import *
from site_sections import TREE_ISLAND,SOUTH_RADIUS,SOUTH_ROAD_WIDTH
from random import Random
from trees import tree,bush
from mobility import sedan
from furniture import lamp
from finishes import course

def build(cx,cy,r):
    from landscape import whitewash
    from streetscape import leaf
    rng=Random(6239);u=rng.uniform
    group('西南弯道｜树池、栏边步道与小广场','道路细节',{'参考':'全景 52 四面，圆形树池按树干根部和路缘定位，车辆和灌木为布景'})
    course('southPaths','#9A9B88','#ACAE9B','#635E58',.118,.124,.007,False,0)
    def at(a,d,z):
        a=radians(a)
        return (cx+d*cos(a),cy+d*sin(a),z)
    from track_stations import approach,stem_radius,lamp_radius,SOUTH_LAMPS,SOUTH_TREES,parking_edge
    road=SOUTH_RADIUS-SOUTH_ROAD_WIDTH/2
    def v(a,d,z):
        return at(a,d+approach(a),z)
    def patch(a,b,r0,r1,z,m,fixed=False):
        inner=at if fixed else v
        face([inner(a,r0,z),v(a,r1,z),v(b,r1,z),inner(b,r0,z)],m)
    from site_beds import band,south_pits,rect,stone_frame
    sockets=list(south_pits(cx,cy,r))
    # One continuous paved surface with separate openings. The two rings
    # at each well share dimensions with the void in the path.
    from track_stations import SW_FLOOD
    a,b=SW_FLOOD
    base=[(a+.282*cos(tau*j/24),b+.282*sin(tau*j/24))for j in range(24)]
    slab(band(cx,cy,r),0,.116,'southPaths',[base]+[rect(x,y,w,w,t)for x,y,w,t in sockets])
    from plaza_detail import turned
    from dressed_stone import finish
    turned(a,b,[(.222,0),(.282,0),(.282,.129),(.266,.142),(.222,.142)],finish('lampSeat'),24)
    for x,y,w,t in sockets:
        stone_frame(x,y,w,w,0,.157,.069,'curb',t)
        box(x,y,.06525,w-.138,w-.138,.1305,'soil',t)
    for j in range(308):
        a=181+j*.375;b=a+.375
        bar(v(a,road-.063,.097),v(b,road-.063,.097),.146,.111,'curb')
        if j%14==2 and all(abs(radians(a+.071)-t)>(w*.5+.15)/r for x,y,w,t in sockets):
            patch(a,a+.142,r+1.01,road-.16,.119,'trackRose',True)
        if j%22==4:
            bar(v(a,road+.115,.046),v(a+.75,road+.115,.046),.305,.029,'steel')
            for k in range(9):
                t=a+.079*k+.041
                bar(v(t,road+.03,.064),v(t,road+.235,.064),.034,.023,'inset')
        if 227<a<284:
            bar(v(a,road+.17,.048),v(b,road+.17,.048),.089,.01,'roadline')
    # Curved parking strip with a radiused end and an asphalt transition.
    # Connect the kerb down to the model grade along the full outer edge.
    from track_stations import parking_start,parking_lane
    for j in range(118):
        a=parking_start+j*.296;b=a+.296
        def rim(t,z=.102):
            return at(t,parking_edge(t),z)
        def inside(t,z=.101,off=0):
            return at(t,parking_lane(t)+off,z)
        # At the nose the inside and outside radii coincide. A quad there
        # would carry a zero-length edge into the rendered triangulation.
        segment=[inside(a),rim(b,.101),inside(b)]
        if abs(parking_edge(a)-parking_lane(a))>1e-5:
            segment.insert(1,rim(a,.101))
        face(segment,'westParking')
        bar(rim(a),rim(b),.161,.199,'curb')
        bar(inside(a,.106,.063),inside(b,.106,.063),.089,.012,'roadline')
        face([inside(a),inside(b),inside(b,.038,-.045),inside(a,.038,-.045)],'granite')
        if j%4==0:
            bar(at(a,parking_edge(a)-.078,.204),at(a,parking_edge(a)+.078,.204),.013,.006,'joint')
    for k in range(4):
        a=237.923+k*5.915
        bar(v(a,56.59,.107),v(a,59.009,.107),.065,.009,'roadline')
    # Two canopy heights. The first row sits between the road and the fence.
    for i,a in enumerate(SOUTH_TREES):
        x,y,_=at(a,stem_radius(i,r),0)
        k='pine' if i in (5,6,7) else ('gold' if i in (17,) else 'avenue')
        plant=tree(x,y,u(8.7,12.31) if i<14 else u(13.74,16.36),k,.1305)
        factor=.878 if 3<i<14 else 1.12
        plant.scale.x*=factor;plant.scale.y*=factor
        if i in (12,13,14,15,16,17):
            plant.scale.x*=1.16;plant.scale.y*=1.12
        if i in (12,14,16,18,20):
            plant.material_slots[0].link='OBJECT';plant.material_slots[0].material=whitewash()
    for i,a in enumerate(SOUTH_LAMPS):
        x,y,_=at(a,lamp_radius(i),0)
        if i==1:
            cyl(x,y,.42,.091,.583,'steel')
            cyl(x,y,2.577,.056,4.74,'brushed',12,.043)
            beam((x,y,3.616),(x+.24,y-.034,3.616),.034,'brushed')
            cyl(x+.201,y-.034,3.439,.037,.318,'brushed')
            cyl(x+.201,y-.034,3.279,.124,.151,'cream',16,.059)
            sphere(x+.201,y-.034,3.171,.117,.117,.106,'#46403A',14)
        else:
            lamp(x,y)
    x,y=TREE_ISLAND
    turned(x,y,[(1.612,0),(1.765,0),(1.765,.139),(1.754,.15),(1.612,.15)],finish('kerbBlock'),54)
    cyl(x,y,.0855,1.612,.171,'lawn',54)
    for i in range(29):
        t=i*tau/29
        bar((x+1.61*cos(t),y+1.61*sin(t),.152),(x+1.77*cos(t),y+1.77*sin(t),.152),.013,.008,'joint')
    a=tree(x,y,14.627,'avenue',.173)
    a.scale.x*=1.147;a.scale.y*=1.185
    a.material_slots[0].link='OBJECT';a.material_slots[0].material=whitewash()
    for _ in range(1381):
        z=u(.033,.132);t=u(0,tau);q=u(.4,1.562)
        p=Vector((x+q*cos(t),y+q*sin(t),.165))
        side=Vector((-sin(t),cos(t),0))*.019
        face([p-side,p+side,p+Vector((.035*cos(t),.035*sin(t),z))],rng.choice(['#5F732F','#7C8D32','#6F7636']))
    for x,y,h in [(-256.13,-141.92,6.56),(-252.38,-145.077,14.92),(-243.68,-146.12,12.44),(-234.57,-146.95,14.34),
                   (-228.74,-146.936,15.29),(-219.757,-146.86,14.64),(-212.724,-146.16,11.31),(-263.44,-145.31,3.226),
                   (-271.76,-145.52,3.792),(-283.47,-132.831,7.067),(-292.366,-140.443,8.831)]:
        plant=tree(x,y,h if h<10 else h+1.5,'round' if h<10 else 'avenue')
        factor=.942 if x<-260 else 1.36
        plant.scale.y*=factor;plant.scale.x*=factor
    for x,y in [(-253.53,-145.313),(-244.767,-146.138),(-261.768,-144.711),(-229.64,-146.813),(-214.724,-146.91)]:
        for i in range(13):
            a=i*tau/13;bush(x+cos(a)*1.335,y+sin(a)*1.179,.824,u(.63,1.19),.015,'green')
    for i in range(23):
        a=237.984+i*.426
        x,y,_=at(a,parking_edge(a)+rng.uniform(2.113,2.593),.038)
        bush(x,y,rng.uniform(.531,.836),u(.327,.867),.039,'green')
    # Stepped lettering-free display cases below the blank gable at No. 4.
    for j in range(4):
        x=-277.637;y=-153.504+2.214*j
        box(x,y,1.242,.121,2.182,1.615,'brushed')
        box(x+.081,y,1.246,.042,2.064,1.468,'#B5CBD1' if j%2 else '#F2C56D')
        for d in (-1,1):cyl(x,y+d,.979,.045,1.947,'steel')
        box(x+.183,y,2.149,.594,2.214,.159,'#8E4835')
        for k in range(6):box(x+.111,y,1.735-.181*k,.02,1.781 if k!=5 else 1.423,.079,'#98695D' if not k else '#608492')
    # Service cabinets and cable clips on the B gable.
    for j in range(3):
        x=-279.286;y=(-129.067,-127.723,-126.525)[j]
        box(x,y,1.004,.774,1.063,1.959,('#D3D4C7','#385784','#B1B6A5')[j])
        for s in (-1,1):
            box(x+.394,y+.503*s,1.289,.035,.022,1.329,'brushed')
            box(x+.394,y,1.288+.65*s,.028,1.032,.031,'silver')
        box(x+.415,y+.379,1.193,.067,.046,.189,'metal')
        box(x+.417,y,1.137,.048,.448,.267,'#CFCEAF')
        for d in range(3):box(x+.443,y,1.057+d*.079,.012,.326,.023,'#416079')
        box(x+.39,y,.43,.039,1.053,.646,['#86AD43','#315999','#76827B'][j])
        box(x+.401,y,1.586,.049,.789,.119,'#7D786A')
        for i in range(5):box(x+.42,y,.44+.073*i,.05,.622,.028,'#C5CBC7')
    x,y=-279.458,-125.217
    box(x,y,.927,.539,1.123,1.797,'#AAA998')
    box(x,y,1.87,.637,1.246,.089,'#C5C2B2')
    for s in (-1,1):
        box(x+.283,y+.259*s,.958,.037,.507,1.657,'#B2B5A4')
        for k in range(5):
            box(x+.311,y+.259*s,.463+.049*k,.041,.408,.024,'steel')
    lamp(-278.264,-120.476,lift=1.46)
    # At the street corner a single pale solar lamp replaces the cluster.
    x,y=-278.153,-131.338
    cyl(x,y,.42,.137,.762,'silver')
    cyl(x,y,2.946,.075,5.688,'cream',12,.049)
    beam((x,y,5.396),(x+.673,y-.151,5.872),.036,'silver')
    box(x+.764,y-.16,5.875,.642,.245,.113,'brushed',-.195)
    box(x+.761,y-.16,5.813,.518,.21,.029,'frost',-.195)
    for k in range(8):
        bar((x-.276+.101*k,y-.102,6.037+.031*k),(x-.276+.101*k,y+.722,6.037+.031*k),.097,.042,'#24405A')
    beam((x,y,5.775),(x+.127,y+.283,6.112),.05,'silver')
    for j in range(4):
        p=Vector((-279.56,-127.704+j*.103,5.234+j*.011));q=Vector((-262.62,-157.74,12.084+j*.191))
        def cable(t):return p.lerp(q,t)-Vector((0,0,3.671*t*(1-t)))
        for k in range(22):beam(cable(k/22),cable((k+1)/22),.015,'#352D2C',6)
    # Readable silhouette on the shaded road without baking the cars into it.
    for i in range(892):
        x,y,z=v(u(209.7,264.9),road+u(.19,2.711),.052)
        leaf(x,y,z,u(0,tau),u(.046,.141),rng.choice(['#A68A32','#776123','#868543','#9D663D']))
    cars=[(-277.62,-123.258,.5*pi,'white'),(-277.62,-114.92,.5*pi,'#272628'),
          (-277.57,-109.31,.5*pi,'#CFBFB4'),(-261.603,-140.445,-.039,'#B9B7AE'),
          (-275.359,-149.873,1.58,'#737275'),(-257.913,-126.724,-.879,'#363438')]
    for j,(a,col) in enumerate([(240.824,'#831B25'),(246.81,'#294740'),(252.71,'#CAC6BC')]):
        x,y,z=v(a,57.824,.103);cars.append((x,y,radians(a+90+(4 if a>251 else 0)),col))
    cars.append((-260.586,-137.659,.037,'#302E30'))
    for i,(x,y,ang,col) in enumerate(cars):
        group(f'西南路口｜停车 {i+1:02d}','道路细节',{'停车位':'南侧弯道宿舍区','参照':'52，停放车辆为配景'})
        sedan(x,y,col,yaw=ang,z0=.107 if 6<=i<9 else .049)
    flush()
