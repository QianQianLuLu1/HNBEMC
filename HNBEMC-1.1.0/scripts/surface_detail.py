"""Small scale surface response for exterior materials.

Textures are procedural. The paint and splash zones are estimates in world
metres, independent of camera. The base shader is retained at large distance.
"""
from kit import *
from finishes import reset,ramp,times,noise,bump

def axis(node,link,p,x,y,scale):
    n=node('VectorMath',x,y)
    n.operation='MULTIPLY'
    n.inputs[1].default_value=scale
    link(p,n.inputs[0])
    return n.outputs[0]

def remap(node,link,value,x,y,start,end,out0,out1):
    r=node('MapRange',x,y)
    for i,v in enumerate((start,end,out0,out1),1):r.inputs[i].default_value=v
    r.clamp=True
    link(value,r.inputs[0])
    return r.outputs[0]

def mask(node,link,a,b,x,y,op='MULTIPLY'):
    n=node('Math',x,y)
    n.operation=op
    for i,item in enumerate((a,b)):
        if isinstance(item,(float,int)):n.inputs[i].default_value=item
        else:link(item,n.inputs[i])
    return n.outputs[0]

def insert(sh,key):
    s=sh.inputs[key]
    return s.links[0].from_socket if s.is_linked else None

AGED={'trainingTile','porcelain','peachTile','oldVermilion','brick','stoneCourse',
      'red','westStone','roseBrick','residenceBase','trackBrick','stoneSlab',
      'gymBrick','lib','eastPink','libraryMosaic','libraryCream','terracotta'}
def facade(key,node,sh,link,g):
    if key not in AGED:return
    p=g.outputs['Position']
    # Sparse rain streaks and splash deposits follow a ragged water line.
    scale=.45 if key in ('lib','gymBrick','eastPink','libraryMosaic','terracotta') else 1.
    vec=axis(node,link,p,-1432,-982,(2.94,2.94,.159))
    shaft=noise(node,link,vec,-1204,-936,1.1,2.9,.193)
    streak=remap(node,link,shaft,-964,-862,.52,.774,1.,1.-.23*scale)
    height=node('SeparateXYZ',-1196,-1328);link(p,height.inputs[0])
    source=noise(node,link,p,-1224,-1498,.73,3.8,.16)
    z=mask(node,link,height.outputs['Z'],source,-875,-1260,'SUBTRACT')
    dirt=remap(node,link,z,-634,-1153,-.34,.78,1.-.43*scale,1.)
    stain=mask(node,link,streak,dirt,-337,-897)
    colour=times(node,link,361,539,insert(sh,'Base Color'),stain,.856)
    link(colour,sh.inputs['Base Color'])
    sh.inputs['Specular IOR Level'].default_value=.34

def glass(node,sh,link,g,key):
    # Cool sky reflections at low grazing incidence with darker, subtly
    # streaked lower panes. The tint gives the impression of an opaque blind.
    p=g.outputs['Position']
    old=insert(sh,'Base Color')
    layer=node('LayerWeight',-841,-504)
    layer.inputs['Blend'].default_value=.344
    edge=ramp(node,link,layer.outputs['Facing'],-539,-482,'#96A9B8','#CFDCE3',.12,.96)
    film=node('MixRGB',-106,410)
    film.blend_type='SCREEN'
    film.inputs[0].default_value=.033 if key!='glass3' else .014
    link(old,film.inputs[1]);link(edge,film.inputs[2])
    axes=axis(node,link,p,-1264,-772,(2.46,2.46,.323))
    streak=noise(node,link,axes,-1014,-803,1.323,3.81,.28)
    rough=ramp(node,link,streak,-647,-794,.061,.188,.46,.811)
    link(rough,sh.inputs['Coat Roughness'])
    glaze=ramp(node,link,streak,-328,-843,.854,1.075,.241,.83)
    link(times(node,link,131,382,film.outputs[0],glaze,.708),sh.inputs['Base Color'])
    sh.inputs['Coat Weight'].default_value=.832
    sh.inputs['Specular IOR Level'].default_value=.44
    sh.inputs['Coat Tint'].default_value=linear('#EFF6FA')
    if key in ('diningGlass','lobbyReflection','xinSmoked','lidaMirror'):
        # Dark glass reflects the opposite tree line, especially on the ground
        # floor. Keep the tint opaque where no interior has been surveyed.
        sh.inputs['Metallic'].default_value=.59 if key=='diningGlass' else .49
        sh.inputs['Coat IOR'].default_value=1.7
        sh.inputs['Coat Weight'].default_value=.935
        link(ramp(node,link,streak,-636,-1000,.023,.057,.27,.82),sh.inputs['Coat Roughness'])
        link(ramp(node,link,streak,-191,-1083,.043,.082,.24,.786),sh.inputs['Roughness'])

def paint():
    """Thermoplastic paint. Sparse aggregate and scuffed patches expose the tarmac."""
    for key,painted,base in [('streetPaint','#DEDAC6','#898276'),('warningPaint','#DCA839','#947033')]:
        _,n,sh,link,g=reset(key,painted,.81)
        p=g.outputs['Position']
        grain=noise(n,link,p,-1160,311,91.73,2.38,.27)
        scuff=noise(n,link,p,-1160,-172,3.595,4.1,.41)
        chips=times(n,link,-852,174,grain,scuff,.53)
        paint=ramp(n,link,scuff,-823,-76,base,painted,.176,.511)
        edge=ramp(n,link,chips,-531,297,.087,1.0,.222,.296)
        link(times(n,link,-184,208,paint,edge,.927),sh.inputs['Base Color'])
        link(ramp(n,link,scuff,-363,-155,.576,.889),sh.inputs['Roughness'])
        bump(n,link,sh,grain,.003,.419)

def asphalt():
    _,n,sh,link,g=reset('asphalt','#5C5B5A',.853)
    p=g.outputs['Position']
    old=noise(n,link,p,-1251,586,.143,5.33,.457)
    dust=noise(n,link,p,-1251,211,2.331,5.14,.65)
    sand=noise(n,link,p,-1251,-148,88.28,2.128,.571)
    aggregate=n('TexVoronoi',-1251,-614)
    aggregate.voronoi_dimensions='3D'
    aggregate.inputs['Scale'].default_value=59.43
    aggregate.inputs['Randomness'].default_value=.982
    link(p,aggregate.inputs[0])
    core=ramp(n,link,old,-924,648,'#454549','#85817B',.285,.715)
    tint=ramp(n,link,dust,-894,318,.681,1.334,.283,.741)
    grain=ramp(n,link,sand,-899,-61,.34,1.786,.269,.772)
    gravel=ramp(n,link,aggregate.outputs['Distance'],-875,-438,1.54,.817,.229,.424)
    dirt=times(n,link,-531,467,core,tint,.706)
    mask0=times(n,link,-509,-10,grain,gravel,.724)
    camera=n('CameraData',-731,-840)
    fade=remap(n,link,camera.outputs['View Distance'],-389,-681,6,47,.972,.193)
    out=n('MixRGB',94,416)
    out.blend_type='MULTIPLY'
    link(fade,out.inputs[0]);link(dirt,out.inputs[1]);link(mask0,out.inputs[2])
    link(out.outputs[0],sh.inputs['Base Color'])
    link(ramp(n,link,dust,-229,108,.651,.951,.261,.747),sh.inputs['Roughness'])
    b=bump(n,link,sh,sand,.009,.42)
    rock=n('Bump',-12,-412)
    rock.inputs['Distance'].default_value=.0051
    rock.inputs['Strength'].default_value=.413
    link(aggregate.outputs['Distance'],rock.inputs['Height'])
    link(rock.outputs[0],b.inputs['Normal'])
    sh.inputs['Specular IOR Level'].default_value=.285

def pool(node,sh,link,g):
    # Broken reflections from the recessed basin and a little mottling in
    # the blue-green lining. Brightness falls towards the foot of the wall.
    p=g.outputs['Position']
    pigment=noise(node,link,p,-1418,-556,.606,5.47,.894)
    flecks=noise(node,link,p,-1383,-942,26.29,2.28,.296)
    scour=ramp(node,link,pigment,-1098,-583,'#243B2E','#426D74',.342,.633)
    link(times(node,link,102,429,scour,ramp(node,link,flecks,-737,-762,.539,1.23),.365),sh.inputs['Base Color'])
    link(ramp(node,link,pigment,-387,-626,.055,.126),sh.inputs['Roughness'])
    sh.inputs['Specular IOR Level'].default_value=.434
