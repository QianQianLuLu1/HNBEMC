"""A small double-roofed pavilion and trackside garden from school VR scene 50."""
from kit import *
from trees import tree,bush
from site_sections import PAVILION,oval_geometry,near_history
from random import Random
from grove_roof import assemble as shelter
COL='弯道林荫与重檐亭'

def grove(site):
    from mathutils import Matrix
    import bend_walk,bend_strip
    from finishes import plain
    cx,cy,track_radius,straight,lane=oval_geometry(site['track']['points'])
    cy+=straight
    def v(a,d,z=.084):return (cx+(track_radius+d)*cos(a),cy+(track_radius+d)*sin(a),z)
    outer=bend_walk.build(cx,cy,track_radius)
    seats=bend_strip.SEATS
    bend_walk.benches(cx,cy,track_radius)
    # 50_b. Register the foot of the pole on the visible red plinth, entirely
    # beyond the outside running lane. Approximate joints, cable and cleat.
    group('北弯道｜分缝石材旗座与升降索',COL,{'依据':'全景 50_b 右缘。净空从第八道外线起算，材质与五金据照片推估。'})
    from track_stations import FLAG_STATION,FLAG_OFFSET,FLAG_LEVEL
    a=FLAG_STATION
    x,y,_=v(a,FLAG_OFFSET)
    def mount(u,d,z):
        return (x-u*sin(a)+d*cos(a),y+u*cos(a)+d*sin(a),z)
    plain('poleStone','#662117','#963825',1.284,147,.0026,.285)
    # Longitudinal joint is just to one side of the ferrule.
    box(*mount(.012,0,(FLAG_LEVEL+.04)*.5),.56,1.303,FLAG_LEVEL-.047,'#592B21',a)
    for i in (-1,1):
        for j in (-1,1):
            box(*mount(.012+i*.332,j*.142,FLAG_LEVEL-.018),.282,.662,.036,'poleStone',a)
        box(*mount(.012,i*.281,FLAG_LEVEL*.5+.023),.006,1.307,FLAG_LEVEL-.1,'poleStone',a)
        box(*mount(.012+i*.655,0,FLAG_LEVEL*.5+.023),.558,.012,FLAG_LEVEL-.1,'poleStone',a)
    cyl(x,y,FLAG_LEVEL+.008,.105,.018,'brushed',24)
    cyl(x,y,FLAG_LEVEL+.058,.086,.092,'brushed',24,.076)
    cyl(x,y,(10.39+FLAG_LEVEL)/2,.072,10.39-FLAG_LEVEL,'brushed',24,.039)
    sphere(x,y,10.427,.064,.064,.073,'gold',14)
    for n in (-1,1):
        beam(mount(-.101,.019*n,1.156),mount(-.083,.019*n,10.33),.0039,'#745743',6)
        beam(mount(-.111,0,1.103),mount(-.123,.011*n,1.103+n*.098),.009,'brushed',8)
        beam(mount(-.044,0,1.104+n*.035),mount(-.11,0,1.104+n*.035),.012,'brushed',8)
    beam(mount(-.082,0,10.319),mount(.031,0,10.319),.021,'brushed',8)
    beam(mount(-.111,0,1.108),mount(-.128,.013,.922),.004,'#745743',6)
    sphere(*mount(-.129,.013,.916),.009,.009,.013,'brushed')
    from history_shell import crossing,LINK,link_slab
    from stepped_shell import emit
    group(LINK,COL,{'依据':'按北弯道弧线和首级踢面推排，接缝宽度为建模值。'})
    for outline in crossing(outer):emit(link_slab(outline))
    flush()
    rng=Random(516)
    # Ordered plantings keep the curved path and the pavilion entrance open.
    for i in range(23):
        a=(i+.5)*pi/23
        x,y,z=v(a,rng.uniform(5.66,6.94))
        if dist((x,y),PAVILION)<4.31 or abs(x+220)<4.4 or x<-270 or x>-176 or y>47.76:continue
        if -245<x<-242 and 42<y<45:x,y=-246.38,46.34
        h=rng.uniform(14.56,19.43)
        # 50_l sees the roof between two trunks. A regular planting at this
        # station projected at u=512 and hid the centre of the pavilion.
        if -251<x<-249 and 39<y<42:continue
        obj=tree(x,y,h,'avenue')
        factor=.995 if -259<x<-220 else 1.156
        obj.scale.x*=factor;obj.scale.y*=factor
        if i==13:
            from landscape import whitewash
            obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=whitewash()
        if 1.4<a<2.43:
            obj.rotation_euler=(Matrix.Rotation(.227,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    for x,y,h in [(-263.92,44.25,16),(-257.08,47.21,13.8),(-241.971,46.296,15.3),(-214.42,46.99,16.8),(-188,38.2,14.7),
                  (-199.11,43.28,15.67),(-265,36.2,13.89),(-269.61,23.41,14.45)]:
        obj=tree(x,y,h+2.194,'avenue')
        obj.scale.x*=1.047;obj.scale.y*=1.047
        if x==-241.971:
            # In 50_f the first tree east of the pavers leans to the right.
            obj.rotation_euler=(Matrix.Rotation(.217,3,'Y') @ Matrix.Rotation(.189,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    for j in range(138):
        a=(j+rng.random())*pi/138;d=rng.uniform(4.07,5.12)
        x,y,z=v(a,d)
        if any(abs(t-a)<.043 for t in seats) or dist((x,y),PAVILION)<3.28:continue
        if x<-270.3 or x>-176:continue
        radius,height=rng.uniform(.516,1.01),rng.uniform(.54,1.211)
        if not near_history(x,y,radius+.085):
            bush(x,y,radius,height,.018,'red' if j%9 in (1,2,3) else 'green')
    for x,y,h in [(-252.733,38.752,14.66),(-251.936,43.975,13.327),(-264.382,40.121,15.137),
                (-248.926,40.955,15.26),(-232.016,47.171,13.541),
                (-225.912,47.781,15.11),(-251.266,47.917,13.76)]:
        obj=tree(x,y,h,'avenue')
        obj.scale.x*=.849;obj.scale.y*=.88
        if x==-248.926:
            from landscape import whitewash
            obj.material_slots[0].link='OBJECT';obj.material_slots[0].material=whitewash()
            obj.rotation_euler=(Matrix.Rotation(.416,3,'X') @ Matrix.Rotation(.283,3,'Y') @ obj.rotation_euler.to_matrix()).to_euler()
            obj.scale.x*=1.41;obj.scale.y*=1.34
        elif x in (-232.016,-225.912):
            # Sunlit crowns bend out of the grove over the edge of the oval.
            obj.rotation_euler=(Matrix.Rotation(.319,3,'X') @ obj.rotation_euler.to_matrix()).to_euler()
    # Preserve the later planting sequence while the litter is generated
    # separately against the complete set of pavement meshes.
    for _ in range(1198):
        for j in range(4):rng.random()
        rng.randrange(4)
    for x,y in [(-240.68,44.063),(-241.72,48.388),(-246.142,44.636),(-249.792,41.841),(-253.278,39.288),
                (-254.329,45.18),(-264.111,42.534),(-248.738,44.876),(-239.89,47.642),(-246.843,48.271)]:
        for i in range(6):
            a=tau*i/6
            bush(x+.748*cos(a),y+.748*sin(a),.961,rng.uniform(.757,1.286),.037,'green' if i!=2 else 'red')
    # Higher shrub line around the garden edge of the pavilion. Leave the
    # two open sides and the through path free of hedge stems.
    for x,y,shrub_radius in [(-253.94,43.038,1.341),(-254.982,43.097,1.23),(-253.831,42.21,1.14),
                  (-256.27,40.065,.85),(-250.03,41.28,.91),(-248.13,43.5,.89)]:
        bush(x,y,shrub_radius,rng.uniform(1.065,1.592),.032,'green')

def build(site):
    shelter()
    grove(site)
