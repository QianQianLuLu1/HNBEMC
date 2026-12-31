"""East campus. Metres, east = X. All elevations estimated from the reference album."""
from kit import *
from math import hypot

def between(a, b, n):
    return [a+(b-a)*i/n for i in range(n+1)]

def block(x1,x2,y1,y2,lo,hi,m):
    box(.5*(x1+x2),.5*(y1+y2),.5*(lo+hi),abs(x2-x1),abs(y2-y1),hi-lo,m)

def pane(x,y,z,w,h,along_x,n=2,rows=2,glazing="glass",trim="steel",t=.06):
    """Curtain wall grid or recessed window, including its head and sill."""
    def rect(u,v,du,dv,d,m):
        if along_x: box(x+u,y,z+v,du,d,dv,m)
        else: box(x,y+u,z+v,d,du,dv,m)
    rect(0,0,w,h,.12,glazing)
    for u in between(-w/2,w/2,n): rect(u,0,t,h,.21,trim)
    for v in between(-h/2,h/2,rows): rect(0,v,w,t,.215,trim)

def library():
    import library as traced
    import west_library
    traced.shell()
    traced.east_face()
    west_library.build()

def gym():
    # The OSM quadrilateral traces the eaves. Keep wall measurements independent.
    import gym_geometry as G
    old=set(bpy.data.objects)
    _hall()
    flush()
    corners=G.quadrilateral()
    nw,sw,se,ne=[Vector(pt) for pt in corners]
    for o in bpy.data.objects:
        if o in old or '水塔' in o.name:continue
        if o.type=='MESH' and '致美楼' in o.name:
            x,y,_=o.location
            envelope=any(t in o.name for t in ('白色波浪挑檐','广场分仓'))
            for vert in o.data.vertices:
                a,b=x+vert.co.x,y+vert.co.y
                wx,wy=G.mapped(corners,*( (a,b) if envelope else G.inner(a,b) ))
                vert.co.x=wx-x;vert.co.y=wy-y
            o.data.update()
            if '白色波浪挑檐' in o.name:o['校准基准']='OSM 403839815 屋檐四角'
        elif o.type=='FONT' and o.data.body in '体體育中心致美楼':
            o.location.xy=G.mapped(corners,*G.inner(o.location.x,o.location.y))
            o.rotation_euler.z+=atan2(se.y-sw.y,se.x-sw.x)

def _hall():
    import gym_geometry as G
    import gym_detail
    group("致美楼｜广场分仓与伸缩缝","重点建筑")
    block(-18.8,59,-93.5,20.6,.0,.065,'gymFloor')
    # Medium grey inlaid control joints at apron level, clear of the stepped entries.
    for x in between(-17,58,18):box(x,-36.5,.066,.014,113,.003,'#87847E')
    for y in between(-92,20,25):box(17.5,y,.066,72.2,.014,.003,'#87847E')
    group("致美楼｜体育中心体量与连廊","重点建筑",{"osm_id":"way/403839815",
          "height_source":"校方照片及旧全景估算","平面依据":"屋盖按四角配准，主墙按檐角与幕墙透视推算。见致美楼照片拟合.json"})
    block(G.WALL_W,G.WALL_E,G.WALL_S,G.WALL_N,0,5,'stoneCourse')
    block(G.WALL_W,G.WALL_E,G.WALL_S,G.WALL_N,5,14.84,'gymBrick')
    block(G.WALL_W+.18,G.WALL_E-.18,G.WALL_S+.18,G.WALL_N-.18,14.84,17.9,'glass')
    gym_detail.facades()
    group("致美楼｜白色波浪挑檐与屋面肋","重点建筑",
          {'板缝依据':'校方 gym.jpg 近侧檐底和包边。檐底按展开米制坐标排板，远处降低板缝对比。其余部位延用相同节距，待实测。',
           '横向分格数':G.PANEL_COUNT,'纵向分格数':G.SIDE_COUNT,'檐底排板节距_m':G.panel_pitch()})
    wave,shift_x,shift_y,depth=G.eave,G.lower_x,G.lower_y,G.DEPTH
    def rail(y):
        z=wave(y)
        return [(shift_x(-14.2),shift_y(y),z),(shift_x(49.2),shift_y(y),z),
                (49.2,y,z+depth),(-14.2,y,z+depth)]
    gym_detail.eave_finish()
    sections=between(-86,13,56)
    for a,b in zip(sections,sections[1:]):
        p,q=rail(a),rail(b)
        for i in range(4):
            face([p[i],q[i],q[(i+1)%4],p[(i+1)%4]],'gymRoof' if i==2 else 'gymSoffit' if i==0 else 'gymFascia')
            bar(p[i],q[i],.077,.065,'silver')
        for x in between(-14,49,72):
            bar((x,a,wave(a)+depth+.042),(x,b,wave(b)+depth+.042),.05,.09,'white')
        for x in (-7.5,5.02,17.5,29.98,42.5):
            bar((x,a,wave(a)+depth+.116),(x,b,wave(b)+depth+.116),.171,.082,'#989994')
    for x in (-14.2,49.2):
        for j,y in enumerate(between(-86,13,G.SIDE_COUNT)[1:-1],1):
            k=j*56//G.SIDE_COUNT
            a,b=sections[k:k+2]
            z=wave(a)+(wave(b)-wave(a))*(y-a)/(b-a)
            bar((shift_x(x),shift_y(y),z),(x,y,z+depth),.016,.019,'gymFold')
    for y in [-86,13]:
        p=rail(y)
        face(p if y<0 else p[::-1],'gymFascia')
        for x in between(-14.2,49.2,G.PANEL_COUNT)[1:-1]:
            bar((shift_x(x),shift_y(y),wave(y)),(x,y,wave(y)+depth),.015,.019,'gymFold')
        for a,b in ((0,1),(2,3)):bar(p[a],p[b],.083,.074,'silver')
    # Keep one seal at each corner. Do not stack the last side and end folds.
    for y in (-86,13):
        for x in (-14.2,49.2):
            bar((shift_x(x),shift_y(y),wave(y)),(x,y,wave(y)+depth),.058,.052,'gymFold')
    gym_detail.build()

def linepath(points, w, z, h, mat):
    for (x0,y0),(x1,y1) in zip(points,points[1:]):
        bar((x0,y0,z),(x1,y1,z),w,h,mat)

def annulus(x,y,r0,r1,z,m,ba=0,ea=tau,n=96):
    for a,b in zip(between(ba,ea,n),between(ba,ea,n)[1:]):
        face([(x+r*cos(t),y+r*sin(t),z) for r,t in [(r0,a),(r1,a),(r1,b),(r0,b)]],m)

def bench(x,y):
    box(x,y,.34,2,.39,.14,"metal")
    for j in (-1,0,1): box(x,y+.186*j,.457,2.37,.16,.09,'wood')
    for s in (-1,1): box(x+.81*s,y,.23,.14,.42,.4,'steel')

def paving():
    import forecourt
    forecourt.square()
    forecourt.sculpture()

def gate():
    import entrance
    entrance.build()

def finish(name,color,light,scale,rough=.7):
    m=addmat(name,color,rough)
    tree=m.node_tree;df=tree.nodes.get('Principled BSDF')
    def node(typ,x,y):
        n=tree.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
    def link(a,o,b,i):tree.links.new(a.outputs[o],b.inputs[i])
    coord=node('TexCoord',-1140,240)
    noise=node('TexNoise',-910,240)
    noise.inputs["Scale"].default_value=scale
    noise.inputs["Detail"].default_value=4
    noise.inputs["Roughness"].default_value=.65
    link(coord,"Object",noise,"Vector")
    ramp=node('ValToRGB',-660,310)
    for st,col in zip(ramp.color_ramp.elements,(color,light)):
        st.color=linear(col)
    link(noise,'Fac',ramp,'Fac')
    link(ramp,'Color',df,'Base Color')
    bump=node('Bump',-410,60)
    bump.inputs['Strength'].default_value=.34
    bump.inputs['Distance'].default_value=.035 if name!='rock' else .095
    link(noise,'Fac',bump,'Height');link(bump,'Normal',df,'Normal')

def build():
    for name,col,lit,scale in [('lib','#A75F54','#C67962',3.82),('terracotta','#B94428','#D76143',3),
        ('gymBrick','#A95A44','#C77556',1.8),('rock','#787763','#FFFEF3',6),
        ('gateRed','#823F34','#AC6051',2.31),('gateBase','#3D3A3D','#595959',6.2),
        ('axisGrass','#5F7524','#99AD41',3.41),('goldPave','#BF9C79','#E6D6BD',2.84)]:
        if name not in MAT:finish(name,col,lit,scale)
    for name,col,rough,met in [('libJoint','#80473C',.74,0),('gymRoof','#C4C9CD',.39,.28),
        ('joint','#92816F',.8,0),('inlay','#655D55',.59,0),('soil','#86644A',.93,0),
        ('gateJoint','#602A24',.65,0),('rosePave','#D6AEA0',.75,0),('enamel','#C42117',.36,.13),
        ('pearl','#F6F8F4',.265,.37)]:
        addmat(name,col,rough,met)
    library()
    gym()
    import court_planting
    court_planting.approach()
    paving()
    gate()
    flush()
