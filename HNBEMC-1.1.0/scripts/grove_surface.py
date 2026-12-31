"""Local material detail around the shaded walk in school panorama 50.
The visual evidence is for ground cover, paint and foliage tone. The
particular blades, patches, bark grooves and leaf veins are illustrative.
"""
from math import cos,sin,tau
from random import Random
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from kit import MAT,geo,group,flush
from finishes import reset,noise,ramp,times,bump

def wood(lime):
    key=('groveBark','groveLime','groveWorn')[lime]
    mat,node,shader,link,world=reset(key,'#594534',.807)
    xyz=world.outputs['Position']
    local=node('TexCoord',-1946,767)
    stretch=node('VectorMath',-1735,770)
    stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(16.,16.,1.083)
    link(local.outputs['Object'],stretch.inputs[0])
    p=stretch.outputs[0]
    # Elongate checks in the trunk frame. Modulate the spacing as well
    # as the depth so that the grooves do not look like painted stripes.
    hills=noise(node,link,p,-1519,873,4.384,4.6,.272)
    warp=node('VectorMath',-1241,783)
    warp.operation='SCALE'
    warp.inputs['Scale'].default_value=.0286
    link(hills.node.outputs['Color'],warp.inputs[0])
    shift=node('VectorMath',-1013,815)
    shift.operation='ADD'
    link(warp.outputs[0],shift.inputs[0]);link(p,shift.inputs[1])
    splits=node('TexVoronoi',-755,896)
    splits.feature='DISTANCE_TO_EDGE'
    splits.inputs['Scale'].default_value=27.26
    link(shift.outputs[0],splits.inputs['Vector'])
    relief=ramp(node,link,splits.outputs['Distance'],-466,834,.142,1.,.012,.128)
    stripes=noise(node,link,p,-1507,477,22.36,5.525,.522)
    grain=ramp(node,link,stripes,-1123,463,'#201713','#966D45',.361,.626)
    bark=times(node,link,-196,538,grain,relief,.563)
    pores=noise(node,link,xyz,-1194,-164,102.73,3.34,.234)
    flakes=ramp(node,link,pores,-882,-261,.41,1.36,.25,.718)
    mod=times(node,link,-141,215,flakes,bark,.93)
    if lime:
        height=node('SeparateXYZ',-1270,-862)
        link(xyz,height.inputs[0])
        scale=noise(node,link,xyz,-1487,-1286,4.771,5.928,.571)
        lip=ramp(node,link,scale,-1105,-1238,.68 if lime==2 else .984,1.172,.252,.707)
        keep=node('Math',-742,-1102)
        keep.operation='LESS_THAN'
        link(height.outputs[2],keep.inputs[0]);link(lip,keep.inputs[1])
        dust=ramp(node,link,pores,-715,-682,.122 if lime==2 else .562,1.,.412,.672)
        worn=times(node,link,-413,-884,keep.outputs[0],dust)
        dry=ramp(node,link,scale,-456,-1347,'#69654D','#DCD8C9',.329,.575)
        white=times(node,link,-115,-974,dry,relief,.613)
        wash=node('MixRGB',138,136)
        link(worn,wash.inputs[0]);link(mod,wash.inputs[1]);link(white,wash.inputs[2])
        mod=wash.outputs[0]
    link(mod,shader.inputs['Base Color'])
    depth=times(node,link,-426,-203,relief,stripes,.863)
    bump(node,link,shader,times(node,link,-72,-127,depth,flakes,.26),.023,.714)
    return mat

def needle(key,tone):
    mat,node,sh,link,g=reset(key,'#51672F',.48)
    attr=node('VertexColor',-1176,348)
    attr.layer_name='叶色'
    x=node('MixRGB',-873,359)
    x.blend_type='MULTIPLY';x.inputs[0].default_value=1.
    link(attr.outputs[0],x.inputs[1]);x.inputs[2].default_value=(*tone,1.)
    u=node('Attribute',-1211,-87);u.attribute_name='中脉距离'
    mid=ramp(node,link,u.outputs['Fac'],-899,-74,1.36,.86,.01,.057)
    fine=noise(node,link,g.outputs['Position'],-1186,-463,142.,3.619,.382)
    micro=ramp(node,link,fine,-825,-361,.685,1.354,.255,.742)
    variation=times(node,link,-493,-45,mid,micro,.563)
    colour=times(node,link,-211,330,x.outputs[0],variation)
    link(colour,sh.inputs['Base Color'])
    link(ramp(node,link,fine,-495,-510,.293,.591,.238,.652),sh.inputs['Roughness'])
    sh.inputs['Coat Weight'].default_value=.157
    sh.inputs['Coat Roughness'].default_value=.285
    bump(node,link,sh,variation,.0009,.272)
    trans=node('BsdfTranslucent',238,-589)
    link(colour,trans.inputs[0])
    mix=node('MixShader',854,45)
    mix.inputs[0].default_value=.29
    link(sh.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2])
    out=next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(1084,88)
    link(mix.outputs[0],out.inputs[0])
    return mat

def rounded(source):
    """Clip each mid-leaf corner to two shoulders. Both quads remain in
    the original pair of triangles. The midrib has one shared mesh edge."""
    from mesh_health import array
    v=array(source.vertices,'co',np.float32,3).astype(float)
    colour=array(source.color_attributes['叶色'].data,'color_srgb',np.float32,4)
    xyz=list(v);rgba=list(colour)
    ridges=[0.]*len(xyz)
    groups=[];mats=[]
    faces=iter(source.polygons)
    for f in faces:
        if f.material_index==0:
            groups.append(f.vertices[:]);mats.append(0)
            continue
        g=next(faces)
        i,a,b=f.vertices[:]
        j,k,c=g.vertices[:]
        assert i==j and k==b and g.material_index==1
        end=len(xyz)
        for q in (a,c):
            xyz[q]=.719*v[q]+.281*v[i]
            xyz.append(.713*v[q]+.287*v[b])
            ridges[q]=1.;ridges.append(1.)
            rgba.append(colour[q])
        groups.extend([(i,a,end,b),(i,b,end+1,c)])
        mats.extend([1,1])
    me=bpy.data.meshes.new(source.name+'_林下')
    me.from_pydata(xyz,[],groups)
    for m in source.materials:me.materials.append(m)
    me.polygons.foreach_set('material_index',mats)
    me.polygons.foreach_set('use_smooth',bytes(1-q for q in mats))
    col=me.color_attributes.new(name='叶色',type='BYTE_COLOR',domain='POINT')
    col.data.foreach_set('color_srgb',np.array(rgba,'f4').ravel())
    d=me.attributes.new('中脉距离','FLOAT','POINT')
    d.data.foreach_set('value',np.array(ridges,'f4'))
    me.update()
    me['原型']=source.name
    me['叶形依据']='50_f。每片双面片保留同一叶脉边，收拢尖角，叶色与脉纹估计。'
    return me

def planting():
    barks=[wood(k) for k in range(3)]
    cases={}
    for ob in bpy.data.collections['COL_植被_乔木'].objects:
        x,y=ob.location.xy
        if not(-269<x<-220 and 29<y<51.5 and '古樟' in ob.name):continue
        slot=ob.material_slots[0]
        prev=slot.material.name
        if prev not in ('MAT_树皮_纵纹','MAT_行道树_石灰'):continue
        k=2 if -242.1<x<-241.8 and 46<y<46.6 else int(prev.endswith('石灰'))
        slot.link='OBJECT';slot.material=barks[k]
        ob['树皮依据']='50_f 及左右两面可见纵向开裂与涂白。树龄、涂白程度、沟纹形态推估。'
    leaves=[needle('groveEvergreen',(.844,.791,.73)),
            needle('groveWine',(.364,.154,.841)),
            needle('groveRed',(.424,.761,.998))]
    for ob in bpy.data.collections['COL_植被_灌木'].objects:
        x,y=ob.location.xy
        if not(-260<x<-230 and 36<y<50.1):continue
        if not ob.data.name.startswith(('BOT_小叶黄杨_','BOT_红叶石楠_')):continue
        if ob.data not in cases:cases[ob.data]=rounded(ob.data)
        ob.data=cases[ob.data]
        dark=-243.4<x<-242.15 and 42.8<y<43.9
        k=1 if dark else 2 if '石楠'in ob.name else 0
        slot=ob.material_slots[1];slot.link='OBJECT';slot.material=leaves[k]
        ob['林下叶色']='按 50_f 估计近景灌丛明暗，名称沿用原型，树种未核。'
    print('GROVE LEAVES',len(cases),sum(m.users for m in cases.values()),[m.users for m in barks+leaves])

GARDEN='北弯道｜树下覆土与落叶'
TURF='groveBlades'
FALL='groveLitter'

def soil():
    """A break in the moss and litter next to the scraped path edge."""
    mat,node,sh,link,g=reset('groveSoil','#605038',.894)
    p=g.outputs['Position']
    earth=noise(node,link,p,-1304,562,4.38,4.8,.327)
    grit=noise(node,link,p,-1304,232,97.68,3.5,.61)
    pebbles=noise(node,link,p,-1304,-114,26.13,3.87,.591)
    rock=ramp(node,link,grit,-966,124,'#312918','#AB926A',.261,.731)
    moss=ramp(node,link,pebbles,-961,-178,'#202416','#5E632D',.296,.677)
    colour=node('MixRGB',-594,327)
    link(ramp(node,link,earth,-919,538,.02,.85,.387,.61),colour.inputs[0])
    link(rock,colour.inputs[1]);link(moss,colour.inputs[2])
    coeff=ramp(node,link,grit,-889,-482,.272,1.329,.247,.739)
    link(times(node,link,-217,332,colour.outputs[0],coeff,.81),sh.inputs['Base Color'])
    bump(node,link,sh,times(node,link,-224,-58,pebbles,grit,.637),.017,.646)

def grass_shader():
    mat,node,sh,link,g=reset(TURF,'#555931',.738)
    comp=node('SeparateXYZ',-1375,525)
    p=g.outputs['Position']
    link(p,comp.inputs[0])
    factor=node('MapRange',-1176,513)
    factor.inputs[1].default_value=.036
    factor.inputs[2].default_value=.162
    link(comp.outputs[2],factor.inputs[0])
    dark=ramp(node,link,factor.outputs[0],-862,522,'#13160D','#62682C',.021,.936)
    pale=ramp(node,link,factor.outputs[0],-871,245,'#2A2315','#B69858',.03,.94)
    noise_map=noise(node,link,p,-1276,-179,4.731,5.066,.219)
    turn=ramp(node,link,noise_map,-866,-59,0.,1.,.493,.687)
    age=node('MixRGB',-412,542)
    for i,v in enumerate([turn,dark,pale]):link(v,age.inputs[i])
    gloss=noise(node,link,p,-867,-365,135.1,1.79)
    link(times(node,link,-241,258,age.outputs[0],ramp(node,link,gloss,-496,-208,.532,1.242)),sh.inputs['Base Color'])
    bump(node,link,sh,gloss,.0026,.237)
    mat,node,sh,link,g=reset(FALL,'#84643F',.71)
    leaf=noise(node,link,g.outputs['Position'],-1341,265,26.31,3.46)
    hue=ramp(node,link,leaf,-912,312,'#4A341F','#BF9953',.247,.651)
    link(hue,sh.inputs['Base Color'])
    bump(node,link,sh,leaf,.00084,.376)

def ground():
    """Scatter only on saved-upward-facing soil, gravel and paving.
    The selected patch is visible in 50_f and the adjacent side frames.
    All heights are relative to the local support, never the tree origins.
    """
    import bend_strip as plan
    from bend_walk import COL
    from site_sections import oval_geometry,near_history
    from kit import ROOT
    from streetscape import leaf
    import json
    x,y,r,d,_=oval_geometry(json.loads((ROOT/'data/site.json').read_bytes())['track']['points'])
    y+=d
    bpy.context.view_layer.update()
    def acceleration(key,sides=False):
        ob=bpy.data.objects['SM_'+key]
        pts=[ob.matrix_world@v.co for v in ob.data.vertices]
        return BVHTree.FromPolygons(pts,[p.vertices[:]for p in ob.data.polygons if not sides or abs(p.normal.z)<.01])
    base=acceleration(plan.FOUNDATION)
    # Reject the outermost strip wherever a tuft could overhang the soil.
    paver=acceleration(plan.WALK)
    hard=[paver,acceleration(plan.FOUNDATION,sides=True)]
    hard.extend(acceleration(k)for k in (plan.EDGE,plan.STEPS,plan.CHAIRS))
    rng=Random(1418)
    u=rng.uniform
    def xy(a,w):
        return x+(r+w)*cos(a),y+(r+w)*sin(a)
    def on(surface,c):
        return surface.ray_cast((*c,.181),(0,0,-1),.166)[0]
    def soil_only(p,margin):
        return (not near_history(*p,margin+.061) and on(base,p) and
                not any(t.find_nearest((*p,.071),margin+.008)[0]for t in hard))
    # Exclude the opaque centre of shrubs and the space at the trunk.
    centres=[(float(a),float(b),radius**2)
             for kind in ('灌木','乔木')for ob in bpy.data.collections['COL_植被_'+kind].objects
             for a,b in [ob.location.xy] if -266<a<-217 and 28<b<53
             for radius in [min(ob.scale.xy)*.43 if kind=='灌木' else .327]]
    def buried(p):
        return any((p[0]-a)**2+(p[1]-b)**2<rr for a,b,rr in centres)
    grass_shader()
    group(GARDEN,COL,{'说明':'50_f 林下地被和铺面落叶，材质和疏密推估。并入场地细部，未计为独立乔灌木。'})
    for j in range(1528):
        a=u(1.654,2.334)
        edge=plan.outside(a/plan.ANGLE)+plan.DRAIN+plan.SLOT
        q=u(.077,.644) if j%2 else u(.071,4.879)
        p=xy(a,edge+q)
        if buried(p) or not soil_only(p,.074):continue
        leaf(*p,.03235,u(0,tau),u(.036,.102),FALL)
    # A light trail on the path and a denser run of dry leaves near its band.
    for j in range(315):
        a=u(1.628,2.30)
        e,h=plan.edges(a)
        p=xy(a,u(e-.047,h+.023) if j%3==0 else u(h-.102,h+.031))
        hit=on(paver,p)
        if hit is None or abs(hit.z-.084)>.0001:continue
        leaf(*p,.08438,u(0,tau),u(.022,.066),FALL)
    # Place rosettes near the path, and in the gap beside the visible stepping
    # stones. Segments follow a curved, tapering blade with a narrow tip.
    for j in range(1385):
        if j<387:
            a=u(1.688,2.292)
            edge=plan.outside(a/plan.ANGLE)+plan.DRAIN+plan.SLOT
            p=xy(a,edge+u(.187,.989))
        else:
            p=u(-248.92,-236.05),u(42.471,48.155)
        if buried(p) or not soil_only(p,.192):continue
        s=u(.54,1.228)
        theta=u(0,tau)
        for k in range(11):
            angle=theta+2.39996323*k+u(-.184,.184)
            c,t=cos(angle),sin(angle)
            w=u(.004,.01);L=u(.053,.149)*s
            h=u(.052,.158)*s
            root=u(.003,.052)*s
            def point(a,z,q=0.):
                d=root+L*a
                return p[0]+d*c-q*w*t,p[1]+d*t+q*w*c,.032001+h*z
            # Limit the full reach to the tested support circle.
            L=min(L,.187-root)
            tip=u(.204,1.037)
            geo([point(0.,0.,-.68),point(0.,0.,.68),point(.18,.758,1.),point(.18,.758,-1.),
                 point(.528,1.,.669),point(.528,1.,-.669),point(1.,tip)],
                [(0,1,2,3),(3,2,4,5),(5,4,6)],TURF,3)
    flush()

