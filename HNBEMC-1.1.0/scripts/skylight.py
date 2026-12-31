"""Daylight and view-dependent cloud layers. All nodes live in the blend."""
import bpy
from mathutils import Vector

def atmosphere(world):
    graph=world.node_tree
    graph.nodes.clear()
    nodes=graph.nodes
    link=graph.links.new
    def new(typ,x,y,title):
        n=nodes.new('ShaderNode'+typ)
        n.location=(x,y);n.label=title
        return n
    def wire(v,slot):
        if isinstance(v,bpy.types.NodeSocket):link(v,slot)
        else:slot.default_value=v
    def op(x,y,tag,mode,a,b,limit=False):
        n=new('Math',x,y,tag);n.operation=mode;n.use_clamp=limit
        wire(a,n.inputs[0]);wire(b,n.inputs[1])
        return n.outputs[0]
    def vec(x,y,tag,mode,a,b):
        n=new('VectorMath',x,y,tag);n.operation=mode
        wire(a,n.inputs[0]);wire(b,n.inputs[3 if mode=='SCALE' else 1])
        return n.outputs[1 if mode=='DOT_PRODUCT' else 0]
    def ramp(x,y,tag,value,stops):
        n=new('ValToRGB',x,y,tag)
        cr=n.color_ramp;cr.interpolation='B_SPLINE'
        for i,(t,c) in enumerate(stops):
            item=cr.elements[i] if i<2 else cr.elements.new(t)
            item.position=t;item.color=(*c,1.)
        wire(value,n.inputs[0])
        return n.outputs[0]
    def lerp(x,y,tag,w,a,b):
        n=new('MixRGB',x,y,tag)
        wire(w,n.inputs[0]);wire(a,n.inputs[1]);wire(b,n.inputs[2])
        return n.outputs[0]
    def transition(x,y,tag,value,a,b,end=1.):
        n=new('MapRange',x,y,tag)
        n.clamp=True;n.interpolation_type='SMOOTHSTEP'
        wire(value,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b
        n.inputs[3].default_value=0;n.inputs[4].default_value=end
        return n.outputs[0]
    def fbm(x,y,tag,p,scale,detail,grain=.57,dist=.13):
        n=new('TexNoise',x,y,tag)
        wire(p,n.inputs[0])
        for k,v in [('Scale',scale),('Detail',detail),('Roughness',grain),('Distortion',dist)]:
            n.inputs[k].default_value=v
        return n.outputs['Fac']
    tc=new('TexCoord',-2580,534,'天球方向')
    ray=vec(-2370,532,'视线','SCALE',tc.outputs['Normal'],-1.)
    sp=new('SeparateXYZ',-2131,511,'仰角');wire(ray,sp.inputs[0])
    alt=sp.outputs['Z']
    # Background light on diffuse surfaces remains neutral. A distinct
    # visible background is shared by the camera, water and glass.
    fill=ramp(-1562,1171,'天穹漫射照度',alt,[(0,(.89,1.038,1.19)),(.26,(.714,.911,1.167)),
                    (.64,(.523,.73,1.054)),(1.,(.416,.594,.894))])
    sky=ramp(-1607,803,'地平线至天顶',alt,[(0.,(.786,1.141,1.622)),(.084,(.246,.694,1.599)),
             (.241,(.047,.427,1.401)),(.563,(.016,.259,1.035)),(1.,(.011,.13,.619))])
    sun=new('CombineXYZ',-2087,181,'太阳方位');sun.name='太阳方向'
    glow=vec(-1764,185,'前向散射','DOT_PRODUCT',ray,sun.outputs[0])
    halo=transition(-1518,307,'日晕',glow,.654,1.,.169)
    sky=lerp(-1168,774,'朝阳暖色',halo,sky,(2.688,2.536,2.298,1.))
    z0=op(-2065,-108,'地平线衰减','MAXIMUM',alt,.014)
    height=op(-1828,-101,'云底高度','ADD',z0,.081)
    scale=op(-1599,-88,'云层透视','DIVIDE',1.,height)
    q=vec(-1374,-82,'沿视线投射','SCALE',ray,scale)
    plane=vec(-1148,-59,'云底平面','MULTIPLY',q,(1.,1.,0.))
    # Thin cirrus above the cumulus. Its long axis is east-west.
    wind=vec(-878,561,'高空风向','MULTIPLY',plane,(.656,1.481,.14))
    wisp=fbm(-670,610,'卷云细丝',wind,1.224,6.,.603,.91)
    veil=transition(-444,579,'高空薄云',wisp,.549,.687,.143)
    sky=lerp(-147,747,'卷云',veil,sky,(1.433,1.924,2.491,1.))
    # Two samples of the same field seen at different heights, with a
    # directional second lookup for self-shadowing under the cloud.
    up=vec(-929,-278,'积云上部','SCALE',plane,1.113)
    top=vec(-685,-337,'抬高云顶','ADD',up,(0.,0.,.127))
    shift=vec(-908,-626,'投向太阳','SCALE',sun.outputs[0],.237)
    occluder=vec(-677,-815,'迎光侧','ADD',plane,shift)
    mid=vec(-681,47,'底层云团','ADD',plane,(0.,0.,.01))
    a=fbm(-412,96,'近处云底',mid,.756,6.,.603,.053)
    b=fbm(-412,-285,'上部云团',top,.756,6.,.594,.053)
    c=fbm(-412,-686,'云中厚度',occluder,.756,4.7,.532,.049)
    body=transition(-146,143,'云底密度',a,.563,.647)
    cap=transition(-147,-137,'云顶密度',b,.589,.682)
    lower=transition(-146,-468,'积云自遮蔽',c,.479,.691,.872)
    underside=lerp(128,-447,'底部冷色',lower,(3.621,3.733,3.829,1.),(.417,.634,1.042,1.))
    shoulder=lerp(146,409,'边缘透光',cap,sky,(3.232,3.62,4.082,1.))
    clouds=lerp(438,239,'积云',body,shoulder,underside)
    aerial=transition(446,-118,'近地雾霭',alt,.031,.195)
    visible=lerp(717,382,'明空',aerial,sky,clouds)
    bg=new('Background',995,1132,'漫射补光')
    bg.name='Background'
    wire(fill,bg.inputs['Color']);bg.inputs['Strength'].default_value=.75
    plate=new('Background',1011,378,'反射和直视天空');plate.name='可见天光'
    # A diffuse cloud deck can be enabled for overcast reference views. It
    # affects reflections as well as what the camera sees behind the geometry.
    cloud_light=ramp(-112,1052,'层云散射',alt,[(0.,(1.563,1.676,1.755)),(.42,(2.87,2.952,3.091)),
                      (1.,(3.237,3.274,3.436))])
    diffused=lerp(724,1034,'层云覆盖',0.,visible,cloud_light)
    diffused.node.name='层云覆盖率'
    # Light haze at low sun. The strongest amber component follows the
    # light direction, including in reflections from glass and water.
    warm=transition(-831,1470,'低空逆光',glow,.786,.993)
    evening=ramp(-548,1368,'落日薄霭',alt,[(0,(2.324,1.986,1.733)),(.161,(1.614,1.492,1.395)),
                (.483,(.582,.812,1.006)),(1.,(.214,.417,.725))])
    cloud=lerp(-109,1452,'傍晚向阳面',warm,evening,(5.423,3.132,.994,1.))
    last=lerp(716,725,'低空阳光',0.,diffused,cloud)
    last.node.name='晚照'
    wire(last,plate.inputs['Color'])
    info=new('LightPath',579,874,'光线类型')
    visible_ray=op(808,843,'相机及镜面','MAXIMUM',info.outputs['Is Camera Ray'],info.outputs['Is Glossy Ray'])
    mix=new('MixShader',1263,809,'天空照度分配')
    wire(visible_ray,mix.inputs[0]);wire(bg.outputs[0],mix.inputs[1]);wire(plate.outputs[0],mix.inputs[2])
    output=new('OutputWorld',1497,814,'世界环境')
    wire(mix.outputs[0],output.inputs[0])
    lighting(world,(-.84,.582,-.77),.12,1)

def lighting(world,ray,exposure,k):
    n=world.node_tree.nodes
    if not n.get('太阳方向'):return
    towards=-Vector(ray).normalized()
    for i,t in enumerate(towards):n['太阳方向'].inputs[i].default_value=t
    if n.get('晚照'):n['晚照'].inputs[0].default_value=1. if k==33 else 0.
    if n.get('层云覆盖率'):
        n['层云覆盖率'].inputs[0].default_value={38:.066,37:.368,35:.19,36:.19,32:.968,23:.084,25:.19,26:.229,28:.931,31:.198}.get(k,0.)
    strength={35:1.81,36:1.81,37:5.892,32:2.981,2:.899,3:.958,6:1.243,10:1.257,11:.766,16:1.003,25:1.415,28:3.369,31:1.143,33:1.452}.get(k,1.)
    if k==38:strength=1.618
    n['可见天光'].inputs['Strength'].default_value=strength*2.**(-.87*exposure)
