"""致美楼的门廊、树池和北广场，局部参考 30_b、30_r 及 gym.jpg。"""
from kit import *
from random import Random
from finishes import plain,course
from gym_geometry import CX,DECK_X
import math

def plume(x,y,z,radius,rng,cut=False):
    """Feather palm, with alternating pairs of keeled leaflets."""
    center=Vector((x,y,z))
    up=Vector((0,0,1))
    hues=('#425627','#546A28','#667534','#637C30','#314C21')
    old=('#A88858','#7F663D','#BCA465','#D0AE6A')
    n=27 if cut else 42
    for j in range(n):
        turn=j*2.399963+rng.uniform(-.082,.082)
        spread=(j+.5)/n
        extent=radius*(.211+.796*sin(spread*pi*.733))*rng.uniform(.84,1.07)
        d=Vector((cos(turn),sin(turn),0))
        side=up.cross(d)
        q=center+radius*.056*d-up*spread*.124*radius
        lift=radius*((.683 if cut else .822)-spread*1.466)
        arc=radius*(.078+.415*spread)
        if cut:lift+=.191
        dry=(cut and j>3) or spread>.915
        color=rng.choice(old if dry else hues)
        def at(t):
            return q+extent*d*t+up*(lift*t+arc*sin(pi*.942*t))+side*.031*sin(6*t)
        count=6 if cut else 13
        for k in range(count):
            beam(at(k/count),at((k+1)/count),(.031-.025*k/count)*min(radius/1.52,1.),'#8F733E' if dry else '#788045',5)
        count=13 if cut else 32
        for i in range(count):
            t=.115+i*.868/count
            p=at(t)
            normal=(up*extent-(lift+.942*pi*arc*cos(pi*.942*t))*d).normalized()
            for s in (-1,1):
                p=at(t+.008*s)
                size=radius*(.067+.188*sin(t*pi)**.615)*rng.uniform(.83,1.14)
                v=size*(side*s+d*(.42+t*.42)+normal*rng.uniform(.12,.55))
                middle=p+v*.456
                w=.011 if cut else rng.uniform(.019,.04)
                tip=p+v-up*size*(.258+.626*spread)
                spine=middle+normal*w*.624
                face([p,middle+d*w,tip,spine],color)
                face([p,spine,tip,middle-d*w],color)

def palms(west,east,y):
    group('致美楼｜北门棕榈叶基与两侧树池','景观',
          {'差异':'gym.jpg 近照西株已修剪。仅东株按 30_r 保留展开冠叶，修剪时间待核。'})
    rng=Random(23524)
    plume(west,y,4.697,.697,rng,True)
    # Narrow, dried petiole remnants around the trimmed trunk.
    for j in range(104):
        a=j*2.3999
        d=Vector((cos(a),sin(a),0))
        side=Vector((-sin(a),cos(a),0))
        start=Vector((west,y,rng.uniform(4.26,4.86)))+.247*d
        end=start+d*rng.uniform(.219,.561)+Vector((0,0,rng.uniform(.125,.432)))
        mat=rng.choice(('#A48757','#D5B980','#80613C','#C7A569'))
        face([start-.032*side,start+.037*side,end+.017*side,end-.014*side],mat)
        face([end-.016*side,end+.014*side,end+d*.122-Vector((0,0,.163))],mat)
    box(east,y,.323,4.25,2.172,.519,'stoneCourse')
    box(east,y,.589,4.354,2.234,.109,'granite')
    box(east,y,.65,4.046,1.914,.037,'lawn')
    cyl(east,y,1.759,.314,2.263,'oak',21,.388)
    for i in range(179):
        a=i*2.4
        p=Vector((east,y,.735+.0119*i))
        v=Vector((cos(a),sin(a),0))
        t=Vector((-sin(a),cos(a),0))
        face([p+v*.326-t*.099,p+v*.336+t*.124,p+v*.432+Vector((0,0,.245))],
             rng.choice(('#6A4734','#714F37','#846A46')))
    plume(east,y,2.713,3.153,rng)
    for x in (west,east):
        for s in (-1,1):
            for j in range(-2,3):
                box(x+j*.783,y+s*1.089,.333,.012,.017,.486,'#827E77')
        for i in range(431):
            a,b=rng.uniform(-1.989,1.989),rng.uniform(-.911,.911)
            if a*a+b*b<.191:continue
            p=Vector((x+a,y+b,.661))
            for j in range(6):
                t=i*.79+j*2.3999
                v=Vector((cos(t),sin(t),rng.uniform(.6,1.45)))*rng.uniform(.063,.133)
                side=Vector((-sin(t),cos(t),0))*.012
                face([p-side,p+side,p+v],rng.choice(('#819340','#556520','#3E5624')))

def colonnade(s,end,y,columns):
    group('致美楼｜'+('北' if s>0 else '南')+'廊梁格与石柱收口','重点建筑')
    for x in columns:
        box(x,(y+end)*.5,4.568,.54,abs(y-end)-.089,.211,'stone')
        for k in range(1,9):
            if k==3:continue
            z=.059+.474*k
            box(x,end-s*.782,z,1.472,1.472,.007,'#696963')
        for a in (-1,1):
            box(x+a*.764,end-s*.775,.233,.025,1.529,.204,'#9C9589')
    for k in range(8):
        box(CX,y+s*(.293+k*.908),4.63,2*DECK_X,.016,.016,'#897F73')
    for k in range(-8,9):
        box(CX+k*1.798,(y+end)/2,4.63,.014,abs(y-end),.016,'#897F73')
    for x in (CX-DECK_X+.218,CX+DECK_X-.218):
        cyl(x,y+s*.53,2.348,.076,4.628,'rainPipe',10)
        for j in range(5):cyl(x,y+s*.53,.398+.893*j,.085,.054,'brushed',10)
    for x in (CX-6.1,CX+6.1):
        box(x,y+s*.484,2.162,.428,.072,.633,'#2E5466')
        for k in range(3):
            box(x,y+s*.528,2.302-.084*k,.311-.061*k,.019,.027,'#D6D9BD')

def cover(x,y,z,r,angle):
    cyl(x,y,z,r,.007,'#5F5C54',40)
    cyl(x,y,z+.004,r-.014,.009,'#998E7D',40)
    cyl(x,y,z+.009,r-.035,.008,'#6A6761',40)
    cyl(x,y,z+.013,r-.047,.007,'#827B71',40)
    for i in range(8):
        a=angle+i*pi/4
        cyl(x+cos(a)*(r-.023),y+sin(a)*(r-.023),z+.011,.009,.005,'metal',8)
    for i in range(-6,7):
        for j in range(-6,7):
            xx,yy=i*.046,j*.046
            if hypot(xx,yy)>r-.066:continue
            box(x+xx,y+yy,z+.018,.033,.012,.004,'#9D9384',angle+pi*.5*(i%2))

def approach():
    """Resurfaced entrance and older concrete service lane, after the hall transform."""
    from gym_geometry import paving_north,paving_west,island_stripe,northwest,NORTH_LID
    from finishes import reset,noise,ramp,times,bump
    group('致美楼｜北入口沥青面与西侧混凝土接口','道路细节',
          {'依据':'gym.jpg 西北花池底边沥青与混凝土异色，北面白线止于台阶脚。断口以上和画外范围推估。'})
    # Low frequency patches in the old grey asphalt and brighter exposed chips.
    m,node,sh,link,coord=reset('gymApron','#777371',.822)
    vec=coord.outputs['Position']
    a=noise(node,link,vec,-1287,482,.451,5.1,.218)
    b=noise(node,link,vec,-1287,156,7.17,3.86,.531)
    grit=noise(node,link,vec,-1287,-121,97.6,3.71,.61)
    shade=ramp(node,link,a,-962,534,'#565155','#827B7B',.217,.847)
    edge=ramp(node,link,b,-962,208,.77,1.23,.245,.723)
    flake=ramp(node,link,grit,-933,-89,.346,1.796,.304,.699)
    base=times(node,link,-596,448,shade,edge,.693)
    link(times(node,link,-194,454,base,flake,.922),sh.inputs['Base Color'])
    link(ramp(node,link,b,-531,-346,.626,.947),sh.inputs['Roughness'])
    bump(node,link,sh,grit,.012,.594)
    plain('gymOldLane','#6F6051','#AB9D86',.629,44,.021,.864)
    slab(paving_north(),-.011,.0683,'gymApron')
    slab(paving_west(),-.011,.0683,'gymOldLane')
    # Finish only the lawn side, stopping at both paths. Outside the
    # close photograph these curb joints follow the model's existing module.
    for j in range(28):
        box(-23.282,-5.088+(j+.5)*.88,.059,.147,.875,.161,'curb')
    # Fine saw cuts on the older side. Stop short of the forecourt seam.
    for a,b in [((-19.628,-7.827),(-19.391,7.411)),
                ((-23.26,4.182),(-16.175,4.409)),((-23.26,-1.491),(-15.943,-1.267)),
                ((-23.26,-7.529),(-15.802,-7.307))]:
        bar((*a,.069),(*b,.069),.026,.002,'#736553')
    p=northwest()
    group('致美楼｜绿岛前白线与近侧井盖','道路细节',
          {'依据':'白线随绿岛石沿折向西梯。近侧圆井盖在原片下沿仅露一弧，直径和圆心推估。'})
    path=island_stripe()
    for a,b in zip(path,path[1:]):
        bar((*a,.071),(*b,.071),.114,.004,'roadline')
    for x,y in path[1:-1]:cyl(x,y,.071,.057,.0043,'roadline',16)
    cover(*NORTH_LID,.068,.351,.579)
    # Individual stone edging with joints perpendicular to each segment.
    for a,b in zip(p,p[1:6]):
        tangent=Vector((b[0]-a[0],b[1]-a[1],0)).normalized()
        out=Vector((tangent.y,-tangent.x,0))
        m=max(2,round(dist(a,b)/.893))
        for j in range(m):
            c=Vector((*a,.176))+tangent*((j+.5)*dist(a,b)/m)
            span=dist(a,b)/m-.012
            bar(c-tangent*span*.5+out*.084,c+tangent*span*.5+out*.084,.024,.221,'stoneCourse')
            c.z=.304
            bar(c-tangent*span*.5,c+tangent*span*.5,.187,.021,'granite')
    flush()

def north_court():
    # World coordinates, *outside* the nonlinear building transform.
    from ornamental import hedge
    from trees import tree
    group('致美楼｜北广场混凝土接缝与两侧转角绿地','道路细节',
          {'依据':'旧全景 30_b、30_l、30_r、30_f 四面可见的混凝土板缝、井盖与花池。远段分缝按间距延伸。gym.jpg 的近侧铺装和新白线优先。'})
    rng=Random(19702)
    from court_garden import concrete,patches
    from plaza_stations import apron,GRATES
    concrete()
    outline=apron()
    slab(outline,.03,.06,'oldCourt',GRATES)
    # Compensate for edge trim on the approach to the former service road.
    for j in range(6,len(outline)-1):
        if outline[j][1]>47 and outline[j+1][1]>47:continue
        a,b=outline[j],outline[j+1]
        bar((*a,.115),(*b,.115),.156,.19,'curb')
        n=max(1,round(dist(a,b)/.791))
        for i in range(1,n):
            x,y=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)
            box(x,y,.213,.022,.161,.006,'joint',atan2(b[1]-a[1],b[0]-a[0]))
    from plaza_stations import APRON_COVERS,APRON_JOINTS
    # Measured joint lines run into the north spur in both reverse views.
    # Leave the round inspection cover and the two grates free.
    for i,(p,q) in enumerate(APRON_JOINTS):
        z=.06155+i*.000047
        bar((*p,z),(*q,z),.017,.0021,'#6B6156')
        u=Vector((*p,.0632))
        v=Vector((*q,.0632))
        across=Vector((u.y-v.y,v.x-u.x,0)).normalized()
        for _ in range(int((v-u).length*5.48)):
            t=rng.uniform(.008,.992)
            a=u.lerp(v,t)
            b=u.lerp(v,min(t+rng.uniform(.027,.25)/(v-u).length,.998))
            a+=across*rng.uniform(-.009,.009)
            b+=across*rng.uniform(-.014,.014)
            bar(a,b,rng.uniform(.009,.033),.0007,rng.choice(('#554939','#C0B4A3','#897461')))
    for i in range(-9,10):
        x=13.857+3.647*i
        if abs(i)<2:continue
        y=19.934 if x>-17 else 21.252
        bar((x,y,.061),(x+.279,28.216,.061),.019,.0029,'#7F776C')
    # Local wear follows the joints, no photo is projected onto the pavement.
    for j in range(33):
        x=rng.uniform(-20,51);y=rng.choice([24.442,20.239,27.401])+rng.uniform(-.19,.19)
        a=rng.uniform(0,tau)
        for i in range(rng.randint(7,29)):
            a+=rng.uniform(-.41,.41)
            step=rng.uniform(.024,.216)
            p=(x,y,.0622)
            x+=cos(a)*step;y+=sin(a)*step
            if not (20.231<y<28.03):break
            bar(p,(x,y,.0622),rng.uniform(.004,.017),.002,rng.choice(('#847F73','#655E50','#9D9686')))
    for x,y,r,angle in APRON_COVERS:cover(x,y,.064,r,angle)
    for x in (-4.141,16.312,38.517):
        box(x,24.192,.069,.635,.246,.017,'metal')
        for i in range(14):box(x-.288+.044*i,24.192,.083,.019,.203,.015,'brushed')
    # The paired bamboo bed and dwarf hedge meet the new cut-through.
    patches()
    group('致美楼｜北广场东面绿篱','景观')
    hedge([(29.181,30.224),(31.778,30.082),(39.287,30.202)],1.337,.048,.652,rng,False)
    for x,y,h,t in [(-13.618,32.114,7.03,'green'),(-3.95,32.328,5.678,'round'),(4.696,35.667,3.376,'round'),
                    (28.075,33.517,8.387,'pine'),(31.95,35.6,11.299,'green'),
                    (41.06,32.349,8.004,'round'),(48.883,32.358,9.486,'green')]:
        tree(x,y,h,t)
    flush()
