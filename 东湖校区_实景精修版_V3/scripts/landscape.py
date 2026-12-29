"""Landscape design derived from the school photographs, with repeatable spacing."""
from kit import *
from trees import tree,bush
import random,furniture,west,context

def green(g,site):
    rng=random.Random(9371);rr=rng.uniform
    group('修业大道｜树池与地被','校园设施')
    import district
    from site_sections import TOWER,WEST_COURTS,near_history
    def inside_west(x,y):
        a,b,c,d=WEST_COURTS
        return a-.19<x<c and b-.12<y<d
    excluded=set(map(tuple,district.read()['excludedTrees']))
    # The closest pair is visible above the bins on avenue.jpg. Their feet
    # back-project to the outer sidewalk, beyond the first pair of lamps.
    extra=[(-268.339,70.486,14.885,'green'),(-267.91,55.94,15.222,'green')]
    for x,y,h,k in [*g['trees'],*extra]:
        if (x,y) in excluded:continue
        if -40<x<-21 and 7<y<38:continue
        if inside_west(x,y) or dist((x,y),TOWER)<4.19 or (-161.65<x<-101 and 74<y<98):continue
        avenue=-353<x<-167 and 55.8<y<78
        boulevard=avenue and y<71 and -343<x<-182
        if avenue and y<71:
            box(x,y,.094,1.64,1.59,.035,'dirt')
            for sign in (-1,1):
                box(x,y+sign*.819,.124,1.78,.088,.11,'stone')
                box(x+sign*.837,y,.124,.095,1.57,.11,'stone')
        tree_type='avenue' if avenue else k
        if -266<x<-178 and 49.9<y<51:tree_type='avenue';h*=1.295
        if -175<x<-173 and -104<y<21:tree_type='avenue';h*=1.28
        if boulevard:tree_type='boulevard'
        a=tree(x,y,h,tree_type)
        if avenue:
            if boulevard:
                # X in the local mesh always points toward the road. Preserve
                # the root positions used by the photograph registration.
                a.rotation_euler[2]=(pi/2 if y<63 else -pi/2)+.289*sin(x*1.612)
                a.scale.x=14.92+1.037*sin(x*.417+1.51*y)
                a.scale.y=14.526+1.116*cos(x*2.7)
                a.scale.z=14.136+(h-12.8)*.853
                a['树形']='高干分叉，向路心舒展'
            else:
                a.scale.x*=1.18
                a.scale.y*=1.41 if y<71 else 1.20
                a.scale.z*=1.076
            if -216<x<-215 and y>76:
                # No canopy in front of the raised central roof on 49_l.
                a.scale.x*=.689;a.scale.y*=.8
            a['涂白']='石灰防护'
            a.material_slots[0].link='OBJECT'
            a.material_slots[0].material=whitewash()
    for x,y,r,h,k in g['bushes']:
        if inside_west(x,y) or dist((x,y),TOWER)<3.66:continue
        if not (-161.65<x<-101 and 73<y<98):bush(x,y,r,h,0,k)
    import forecourt,campus_garden
    campus_garden.library(forecourt.D)
    import entry_verges
    entry_verges.build()
    for y in (53.8,73.8):
        for x in range(-346,-176):
            if min(abs(x-t) for t in (-347,-324,-320,-274,-220,-289))<6.2:continue
            v,r,h=y+rr(-.15,.15),rr(.75,1.23),rr(.56,1.1)
            if y>70 and abs(x+298.28)<r+.741:continue
            bush(x,v,r,h,0,'red' if x%21<4 else 'green')
    import old_garden
    old_garden.guang()
    old_garden.island()
    old_garden.second()
    old_garden.gym()
    group('致美楼｜东西侧棕榈树池','景观')
    for x,y in ((-14.84,-27.57),(-14.74,-36.56),(-14.76,-45.67),(49.74,-27.57),(49.71,-36.56),(49.77,-45.67)):
        tree(x,y,rr(4.65,6.51),'palm',.412)
        cyl(x,y,.172,2.35,.37,'stone',24)
        cyl(x,y,.368,2.18,.11,'dirt',24)
        for k in range(11):
            a=k*tau/11;bush(x+1.55*cos(a),y+1.55*sin(a),.85,rr(.64,1.03),.37,'green' if k%4 else 'flower')
    for x,y in [(-343,87),(-302,82),(-181,79),(-18,86.5),(12.4,85),(25,43),(34,40),(46,79),(-337.7,38),(-299.66,34.2),(-335.9,46),(-185,48)]:
        h=rr(9.6,14.5)
        if (x,y)==(-18,86.5):
            # Small tree at the east end of the window band in zhixin.jpg.
            tree(-14.96,86.614,9.134,'green')
        elif (x,y) not in ((25,43),(34,40),(46,79)):
            tree(x,y,h)
    from mobility import sedan
    group('球场北侧｜树列外铺装及停车带','道路细节',{'依据':'东湖旧全景 1_d、46_r、46_b。停放车辆为示意。'})
    box(-88.241,46.568,.016,53.166,2.379,.047,'sidewalk')
    for i,(x,y,color) in enumerate([(-110.37,46.54,'#31598B'),(-89.72,46.55,'silver'),(-78.31,46.569,'#6F3A32')]):
        group('球场北侧｜停放车辆'+str(i+1),'道路细节',{'停车位':'北缘石阶外侧'})
        sedan(x,y,color,flip=i!=0,z0=.041)
    import pavilion
    pavilion.build(site)
    for i in range(76):
        x=rr(-250,-188);y=rr(49.2,53.3)
        if abs(x+204)>2:
            r,h=rr(.68,1.35),rr(.5,1.26)
            if not near_history(x,y,r+.078):bush(x,y,r,h)
    for x in range(-48,12,5):
        if -45<x<0:continue
        h=rr(5.4,9.2)
        if x!=7:tree(x,30.5,h,'pine')
    for x,y in [(-49,32.97),(-49.4,61),(-49.7,70.8),(12.7,74.82),(10,33.43)]:
        if x<-48 and y<38:continue
        h=rr(8.92,12.75)
        if (x,y) not in ((12.7,74.82),(10,33.43)):tree(x,y,h,'green')
    flush()
def garden(site):
    group('景观｜池岸与紫拱幽径','景观')
    pts=site['pool']['points']
    for a,b in zip(pts,pts[1:]+pts[:1]):
        bar((*a,-.382),(*b,-.382),.19,.237,'stoneCourse')
    # Planted arcade on the southern approach to the garden.
    box(210,-97,.054,34,4.15,.106,'tile')
    rng=random.Random(340)
    for x in range(194,228,3):
        for sign in (-1,1):
            cyl(x,-97+sign*1.85,1.315,.098,2.53,'wood')
            cyl(x,-97+sign*1.85,.37,.19,.57,'stone')
            bush(x,-97+sign*2.35,.68,.97,.04,'flower')
        for j in range(12):
            a=j*pi/12;b=(j+1)*pi/12
            beam((x,-97+1.85*cos(a),2.55+1.39*sin(a)),(x,-97+1.85*cos(b),2.55+1.39*sin(b)),.079,'wood')
        for i in range(25):
            a=rng.uniform(0,pi)
            sphere(x+rng.uniform(-1,1),-97+1.85*cos(a),2.63+1.39*sin(a),.39,.31,.32,rng.choice(['hedge','hedge','grass2','#885B91']),7)
    for j in range(7):
        a=j*pi/6;box(210.5,-97+1.85*cos(a),2.55+1.39*sin(a),34.7,.09,.079,'wood')
    # Keep the chord, curved hedge and both square planters clear.
    for y in (43.89,80.43):
        for x in (45.84,53.31):furniture.bench(x,y)
    for x,y in [(-132,68.796),(-114,68.326),(-91,67.926),(-72,67.672)]:
        furniture.bench(x,y,-1)
    flush()
def build(site,g,bs):
    furniture.lines(g);furniture.fences(site)
    west.build();garden(site);green(g,site)
    import campus_garden
    campus_garden.classrooms()
    import shixin
    shixin.garden()
    import laboratory
    laboratory.court()
    context.build();flush()

def whitewash():
    name='MAT_行道树_石灰'
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials['MAT_树皮_纵纹'].copy();m.name=name
    t=m.node_tree;n=t.nodes;l=t.links.new
    # The sunlit lime should read separately from the shaded bark.
    tones=next(a for a in n if a.type=='VALTORGB').color_ramp.elements
    tones[0].color=(.018,.013,.007,1)
    tones[1].color=(.114,.081,.049,1)
    from finishes import ramp,noise,times
    def node(typ,x,y):
        a=n.new('ShaderNode'+typ);a.location=(x,y);return a
    co=node('NewGeometry',-1550,903)
    xyz=node('SeparateXYZ',-1323,987);l(co.outputs['Position'],xyz.inputs[0])
    tex=next(a for a in n if a.type=='VALTORGB')
    application=noise(node,l,co.outputs['Position'],-1351,680,3.71,4.3,.31)
    # Slight variation in the brush edge and lime opacity. Preserve the bark grain.
    rough=ramp(node,l,application,-1056,724,1.084,1.219,.253,.732)
    fac=node('Math',-751,953);fac.operation='LESS_THAN'
    l(xyz.outputs[2],fac.inputs[0]);l(rough,fac.inputs[1])
    bark=next(a for a in n if a.type=='TEX_NOISE' and a.inputs['Scale'].default_value>200)
    patina=ramp(node,l,bark.outputs['Fac'],-718,649,'#A7A69E','#FCFAF1',.248,.641)
    thin=ramp(node,l,application,-663,420,.617,1.052,.27,.66)
    paint=times(node,l,-376,705,patina,thin,.84)
    tint=node('MixRGB',-86,667)
    l(fac.outputs[0],tint.inputs[0]);l(tex.outputs[0],tint.inputs[1]);l(paint,tint.inputs[2])
    l(tint.outputs[0],next(a for a in n if a.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    return m
