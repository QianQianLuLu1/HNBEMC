"""Self-contained, metre-scale finishes for the campus. Local colour, relief and gloss."""
from kit import *
def reset(key,hexcol,rough,metal=0):
    m=addmat(key,hexcol,rough,metal)
    m.diffuse_color=linear(hexcol)
    nt=m.node_tree;nt.nodes.clear()
    def node(typ,x,y):
        obj=nt.nodes.new('ShaderNode'+typ);obj.location=(x,y);return obj
    link=nt.links.new
    sh=node('BsdfPrincipled',580,170)
    sh.inputs['Base Color'].default_value=m.diffuse_color
    sh.inputs['Roughness'].default_value=rough
    sh.inputs['Metallic'].default_value=metal
    out=node('OutputMaterial',926,170);link(sh.outputs[0],out.inputs['Surface'])
    coord=node('NewGeometry',-1510,150)
    return m,node,sh,link,coord

def noise(node,link,vec,x,y,scale,detail=3,distort=.0):
    n=node('TexNoise',x,y);link(vec,n.inputs[0])
    for k,v in [('Scale',scale),('Detail',detail),('Roughness',.65),('Distortion',distort)]:
        n.inputs[k].default_value=v
    return n.outputs['Fac']

def ramp(node,link,fac,x,y,a,b,low=.23,high=.77):
    r=node('ValToRGB',x,y)
    for elem,pos,col in zip(r.color_ramp.elements,(low,high),(a,b)):
        elem.position=pos;elem.color=linear(col) if isinstance(col,str) else (col,col,col,1)
    link(fac,r.inputs[0]);return r.outputs[0]

def times(node,link,x,y,a,b,weight=1):
    n=node('MixRGB',x,y);n.blend_type='MULTIPLY'
    n.inputs[0].default_value=weight
    link(a,n.inputs[1]);link(b,n.inputs[2]);return n.outputs[0]
def bump(node,link,sh,fac,z,strength=.33):
    b=node('Bump',289,-220);link(fac,b.inputs['Height'])
    b.inputs['Distance'].default_value=z;b.inputs['Strength'].default_value=strength
    link(b.outputs[0],sh.inputs['Normal'])
    return b

def plain(key,a,b,scale,fine,relief,rough=.78):
    m,node,sh,link,g=reset(key,a,rough)
    p=g.outputs['Position']
    base=noise(node,link,p,-1195,310,scale,4.1,.135)
    f=noise(node,link,p,-1195,-81,fine,3.1)
    col=ramp(node,link,base,-862,312,a,b,.25,.78)
    value=ramp(node,link,f,-859,-61,.63,1.26,.245,.775)
    link(times(node,link,-306,355,col,value,.7),sh.inputs['Base Color'])
    link(ramp(node,link,f,-381,-40,rough-.18,min(1,rough+.14)),sh.inputs['Roughness'])
    bump(node,link,sh,f,relief)
    return m

def course(key,a,b,mortar,w,h,joint,wall=True,offset=.0,rough=.73):
    m,node,sh,link,g=reset(key,a,rough)
    m['按面米制']='立面' if wall else '地面'
    m['砖宽高及灰缝_m']=[float(w),float(h),float(joint)]
    channel=node('UVMap',-914,353)
    channel.uv_map='米制展开'
    channel.label='沿墙与铺装 · 1 UV = 1 m'
    vec=channel.outputs['UV']
    brick=node('TexBrick',-618,407);link(vec,brick.inputs['Vector'])
    brick.offset=offset;brick.offset_frequency=2
    for k,v in [('Color1',linear(a)),('Color2',linear(b)),('Mortar',linear(mortar)),('Scale',1.0),('Mortar Size',joint*.5),('Mortar Smooth',.085),('Brick Width',w),('Row Height',h)]:
        brick.inputs[k].default_value=v
    f=noise(node,link,g.outputs['Position'],-710,-204,37,3)
    base=noise(node,link,g.outputs['Position'],-1010,-491,.59,5,.15)
    vid=ramp(node,link,f,-401,-241,.64,1.25,.26,.74)
    pat=ramp(node,link,base,-690,-558,.8,1.125)
    col=times(node,link,-108,317,brick.outputs[0],vid,.54)
    link(times(node,link,132,306,col,pat),sh.inputs['Base Color'])
    b=bump(node,link,sh,brick.outputs[1],min(.008,joint*.46),.59)
    b.invert=True
    cam=node('CameraData',-813,-866)
    fade=node('MapRange',-608,-860)
    fade.clamp=True
    fade.inputs[1].default_value=max(6.,min(w,h)*135.)
    fade.inputs[2].default_value=max(26.,min(w,h)*610.)
    fade.inputs[3].default_value=.48
    fade.inputs[4].default_value=.075
    link(cam.outputs['View Distance'],fade.inputs[0]);link(fade.outputs[0],b.inputs['Strength'])
    bb=node('Bump',42,-364)
    bb.inputs['Distance'].default_value=.0042;bb.inputs['Strength'].default_value=.28
    link(f,bb.inputs['Height']);link(bb.outputs[0],b.inputs['Normal'])
    link(ramp(node,link,f,-175,22,rough-.112,min(1.,rough+.136)),sh.inputs['Roughness'])
    if wall:
        from surface_detail import facade
        facade(key,node,sh,link,g)
    return m

def glazing(key,low,high):
    m,node,sh,link,g=reset(key,low,.146)
    # Coated tinted safety glass in front of an opaque reveal. A spatial value
    # field mimics shading behind groups of bays, with light pane undulation.
    sh.inputs['Coat Weight'].default_value=.86
    sh.inputs['Coat Roughness'].default_value=.045
    sh.inputs['Coat IOR'].default_value=1.51
    sh.inputs['IOR'].default_value=1.50
    s=node('VectorMath',-1265,199);s.operation='MULTIPLY';s.inputs[1].default_value=(.34,.34,.26)
    link(g.outputs['Position'],s.inputs[0])
    tone=node('TexNoise',-914,256);link(s.outputs[0],tone.inputs[0])
    tone.inputs['Scale'].default_value=.65;tone.inputs['Detail'].default_value=2.0
    colour=ramp(node,link,tone.outputs[0],-611,205,low,high,0,1)
    f=noise(node,link,g.outputs['Position'],-889,-143,.48,2.1,.04)
    bump(node,link,sh,f,.016,.32)
    link(colour,sh.inputs['Base Color'])
    link(ramp(node,link,tone.outputs[0],-475,-135,.085,.232,.05,.96),sh.inputs['Roughness'])
    from surface_detail import glass
    glass(node,sh,link,g,key)

def water(key,lo,hi,detail):
    m,node,sh,link,g=reset(key,lo,.09)
    s=node('VectorMath',-1206,98);s.operation='MULTIPLY';s.inputs[1].default_value=(1.14,3.8,1.)
    link(g.outputs['Position'],s.inputs[0])
    wave=noise(node,link,s.outputs[0],-956,-139,detail,3.36,.29)
    cloud=noise(node,link,g.outputs['Position'],-967,245,.021,5)
    link(ramp(node,link,cloud,-540,275,lo,hi),sh.inputs['Base Color'])
    bump(node,link,sh,wave,.020 if key=='water' else .005,.36)
    sh.inputs['IOR'].default_value=1.333
    sh.inputs['Coat Weight'].default_value=.32
    sh.inputs['Coat IOR'].default_value=1.333
    sh.inputs['Coat Roughness'].default_value=.075
    if key=='libPool':
        from surface_detail import pool
        pool(node,sh,link,g)

def lake(pond=False):
    """Two shore-distance fields. Only the outer lake has observed silt patches."""
    _,node,sh,link,g=reset('pondWater' if pond else 'eastLake','#344C42' if pond else '#3E4931',.103)
    pos=g.outputs['Position']
    attr=node('Attribute',-1411,822)
    attr.attribute_name='距岸米'
    attr.label='水面距岸距离（米）'
    def mathnode(op,a,b,x,y):
        n=node('Math',x,y);n.operation=op
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:link(v,n.inputs[i])
        return n.outputs[0]
    def blend(f,a,b,x,y):
        n=node('MixRGB',x,y)
        for i,v in enumerate((f,a,b)):link(v,n.inputs[i])
        return n.outputs[0]
    def range_mask(f,a,b,x,y):
        n=node('MapRange',x,y);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
        n.inputs[1].default_value=a;n.inputs[2].default_value=b
        link(f,n.inputs[0]);return n.outputs[0]
    drift=node('VectorMath',-1260,139);drift.operation='MULTIPLY'
    drift.inputs[1].default_value=(1.547,.810,1.)
    link(pos,drift.inputs[0])
    bed=noise(node,link,drift.outputs[0],-1046,511,.078,5.3,.412)
    turbidity=noise(node,link,pos,-1027,127,.022,4.32,.058)
    weed=noise(node,link,drift.outputs[0],-1031,-251,.329,4.11,.134)
    value=mathnode('SUBTRACT',bed,.5,-801,803)
    detail=mathnode('MULTIPLY',value,13.6 if pond else 47.,-570,813)
    depth=mathnode('ADD',attr.outputs['Fac'],detail,-356,796)
    attenuation=range_mask(depth,.23,7.24 if pond else 16.12,-132,859)
    reed=ramp(node,link,weed,-785,488,'#334A3B' if pond else '#343A1F','#52674B' if pond else '#686332',.295,.669)
    soil=ramp(node,link,bed,-782,197,'#46472D' if pond else '#534524','#776541' if pond else '#805933',.316,.667)
    silt=blend(range_mask(attr.outputs['Fac'],0,3.91,-425,570),soil,reed,-106,578)
    deep=ramp(node,link,turbidity,-633,-136,'#19332D' if pond else '#17261E','#36534B' if pond else '#3F4D33',.266,.754)
    estuary=blend(attenuation,silt,deep,137,722)
    if not pond:
        patch=node('Attribute',-1421,1233)
        patch.attribute_name='近岸色斑'
        murk=noise(node,link,drift.outputs[0],-1136,1261,.258,4.78,.344)
        edges=range_mask(murk,.345,.644,-774,1179)
        weight=mathnode('MULTIPLY',patch.outputs['Fac'],edges,-492,1276)
        pigment=ramp(node,link,bed,-367,1456,'#645323','#988034',.325,.731)
        estuary=blend(weight,estuary,pigment,353,1123)
    link(estuary,sh.inputs['Base Color'])
    wave=node('VectorMath',-1013,-625);wave.operation='MULTIPLY'
    wave.inputs[1].default_value=(1.18,3.29,1.)
    link(pos,wave.inputs[0])
    ripple=noise(node,link,wave.outputs[0],-719,-594,2.47,3.34,.32)
    wind=noise(node,link,wave.outputs[0],-464,-596,.247,4.37,.23)
    height=mathnode('ADD',ripple,mathnode('MULTIPLY',wind,2.76,-216,-589),8,-475)
    relief=bump(node,link,sh,height,.014,.32)
    cam=node('CameraData',-351,-836)
    fade=node('MapRange',-96,-777)
    fade.inputs[1].default_value=12;fade.inputs[2].default_value=68
    fade.inputs[3].default_value=.387;fade.inputs[4].default_value=.143 if pond else .086
    fade.clamp=True
    link(cam.outputs['View Distance'],fade.inputs[0]);link(fade.outputs[0],relief.inputs['Strength'])
    link(ramp(node,link,turbidity,-131,181,.042,.103),sh.inputs['Roughness'])
    sh.inputs['IOR'].default_value=1.333
    sh.inputs['Specular IOR Level'].default_value=.34
    sh.inputs['Coat Weight'].default_value=.043
    sh.inputs['Coat Roughness'].default_value=.037
    sh.inputs['Coat IOR'].default_value=1.333

def setup():
    import residences
    residences.finishes()
    from surface_detail import asphalt,paint
    asphalt();paint()
    for key,col,rough,metal in [('darkBronze','#4A403B',.36,.56),('rainPipe','#B7B4A9',.47,.24),
            ('battens','#845447',.53,.38),('sillSand','#D7CBB6',.72,0),('inset','#29292D',.62,0),
            ('copper','#CE9261',.26,.81),('brushed','#B1BCC2',.24,.87),('reflector','#DDE2DC',.16,.78),
            ('turfDry','#998952',.83,0),('net','#EEEADD',.73,0),('lacquer','#B22620',.38,.08),
            ('pebble','#8A8470',.81,0),('reed','#8F903E',.82,0),('seed','#B3A258',.77,0),
            ('fenceFlat','#394947',.39,.38),('screen','#242B2B',.56,.16),('carmine','#871B19',.26,.58)]:
        addmat(key,col,rough,metal)
    m=addmat('clearBoard','#E1F2EE',.024)
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Transmission Weight'].default_value=.96
    sh.inputs['IOR'].default_value=1.48
    for spec in [('glass','#1D2D33','#42535A'),('glass2','#30464E','#56676A'),('glassSilver','#435963','#738895'),
                 ('libGlaze','#354C54','#71909C'),('glass3','#111817','#242D30'),('lobby','#1A2328','#3D494E'),('gymGlass','#203951','#3A668C')]:
        glazing(*spec)
    curtain=MAT['libGlaze'].node_tree.nodes.get('Principled BSDF')
    curtain.inputs['Coat IOR'].default_value=1.72
    curtain.inputs['Metallic'].default_value=.28
    for spec in [
        ('lib','#AE6859','#B77464','#925844',.245,.077,.0045,True,.5),
        ('terracotta','#B35331','#C1613E','#914529',.762,.405,.005),
        ('gymBrick','#AD6247','#BE7254','#934F38',.23,.074,.004,True,.5),
        ('brick','#AB624E','#BD755E','#925445',.241,.081,.0047,True,.5),
        ('red','#A34432','#AF5239','#8A3E2B',.24,.076,.005,True,.5),
        ('oldVermilion','#A83322','#C34731','#983C29',.252,.078,.0033,True,.5),
        ('trainingTile','#9FA5A6','#CCD0CB','#576268',.109,.108,.0084),
        ('trainingBlue','#566777','#627783','#455160',.102,.101,.007),
        ('trainingStone','#8A837C','#D0C7BC','#655C54',.736,.365,.008,False),
        ('porcelain','#DAD9D2','#EBE9E5','#B5B6AF',.237,.103,.003),
        ('peachTile','#CA8B75','#D7957F','#B27F6E',.205,.089,.0033),
        ('roseBrick','#BA7A68','#D68F80','#A3685E',.23,.094,.004),
        ('stoneCourse','#9E9A8F','#BCB9AF','#686861',.965,.467,.013,True,.5),
        ('ivoryPanels','#E1D4C2','#F2E4C9','#AE9C8C',.865,.75,.006),
        ('gateRed','#914437','#AC604F','#79402E',1.09,.684,.008),
        ('gateBase','#4B4140','#544C47','#362F2D',1.15,.568,.008),
        ('yellowStone','#B48C60','#CDA574','#816344',1.44,.57,.005),
        ('pave','#B1AFA8','#C6C3B9','#807B72',1,.50,.0065,False),
        ('granite','#ABA397','#B9B2A6','#7B746B',.82,.491,.005,False,.5),
        ('goldPave','#D4AD78','#F1D49E','#A07B54',.357,.652,.009,False,.5),
        ('arcStone','#C4B395','#F0D3A5','#90745B',.618,.597,.012,False),
        ('stoneFan','#ABA99B','#DBCEB7','#937960',.577,.597,.011,False),
        ('redInlay','#612D2D','#853E36','#523232',.634,.605,.005,False),
        ('tile','#ACA798','#BFB7AD','#8E8578',.561,.292,.009,False,.5),
        ('rosePave','#CB9C8C','#D6ACA1','#A78275',.295,.295,.006,False),
        ('sidewalk','#9F9E93','#ADAEA6','#64655F',.503,.498,.009,False),
        ('terrace','#8D8982','#999894','#6D6C68',2.51,2.51,.033,False),
        ('westPaver','#ADA9A0','#C9C0AE','#7A7569',.762,.761,.008,False)]:
        course(*spec)
    for spec in [
        ('rock','#726E59','#F2EDE0',2.47,23,.034,.78),
        ('grass','#40551E','#93A13E',.53,29,.019,.89),
        ('grass2','#526134','#818648',.04,4,.066,.88),
        ('clippedBox','#35410D','#6A7D27',3.14,31,.047,.77),
        ('clippedLoropetalum','#221419','#5C2631',12.6,69,.033,.75),
        ('lawn','#597029','#899C42',.68,24,.024,.85),
        ('bankSoil','#594B36','#A28E64',.84,14,.082,.88),
        ('littoral','#553424','#A77045',.52,18,.073,.92),
        ('bankCover','#4C5427','#826B3A',.38,17,.054,.93),

        ('gymFloor','#827E79','#B7B1A8',.47,94,.009,.85),
        ('rubber','#6E2927','#AB4134',.736,133,.005,.843),
        ('rubberEnd','#7B302A','#A43E2F',.56,133,.005,.84),
        ('throwGrass','#526B36','#96A348',.64,36,.021,.89),
        ('jumpSand','#B79B6A','#EDD4A1',1.26,110,.028,.96),
        ('throwRing','#A79D92','#CDC4B5',2.16,93,.016,.88),
        ('oldSteps','#565250','#8E8883',1.54,48,.019,.81),
        ('stepTops','#86817C','#CEC5B9',.75,49,.013,.8),
        ('hoopEnamel','#61AB98','#A7D6B5',2.1,85,.002,.46),
        ('drainGreen','#63775D','#93A586',1.2,43,.008,.88),
        ('paleWall','#BBB3A4','#EDE6D6',.7,21,.007,.78),
        ('courtGreen','#5B7960','#95AB7C',.53,75,.007,.84),
        ('courtRed','#9E4B39','#BC6852',.528,73,.007,.81),
        ('boxLeaf','#485917','#819031',1.65,18,.043,.76),
        ('chartreuse','#798329','#B1AA34',1.85,24,.041,.72),
        ('wine','#522D22','#85453A',1.37,23,.046,.81),
        ('borderLeaf','#476124','#6D7C27',1.54,22,.035,.83),
        ('oak','#714F33','#AA7951',2.8,28,.008,.65),
        ('ashRock','#44433F','#807C72',1.21,12,.021,.76),
        ('oldRoof','#7C3C2A','#A24A36',.57,5,.023,.81),
        ('blueRoof','#203F77','#415F9C',.56,11,.014,.54),
        ('travertine','#AB9170','#E1C59D',1.13,24,.006,.55)]:
        plain(*spec)
    water('water','#243E31','#466350',2.6)
    lake()
    lake(pond=True)
