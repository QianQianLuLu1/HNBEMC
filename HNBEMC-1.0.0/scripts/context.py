"""Distant city massing only. Not an inventory of buildings outside Donghu.

Street stubs join the site at the crop boundary. Housing and tree groups
are procedurally arranged beyond it and can be toggled as one collection.
"""
import json
import random
from kit import *


COL = '远景城市 · 示意配景'
META = {'精度':'校外示意配景，非实测轮廓'}
ROT = .136
CS, SN = cos(ROT), sin(ROT)


def _world(u,v):
    return u*CS-v*SN,u*SN+v*CS


def _uv(x,y):
    return x*CS+y*SN,y*CS-x*SN


def _haze(name,colour,weight=1.0):
    """Aerial perspective for the backdrop only, no global volume cost."""
    m=addmat('远景_'+name,colour,.8)
    if m.get('distance_haze'):
        return m
    m['distance_haze']=True
    nt=m.node_tree
    def new(typ,x,y):
        n=nt.nodes.new(typ)
        n.location=(x,y)
        return n
    info=new('ShaderNodeCameraData',-620,230)
    factor=new('ShaderNodeMapRange',-379,250)
    factor.inputs['From Min'].default_value=275
    factor.inputs['From Max'].default_value=1960
    factor.inputs['To Min'].default_value=.025*weight
    factor.inputs['To Max'].default_value=min(.91,.776*weight)
    fog=new('ShaderNodeEmission',-42,-260)
    fog.inputs['Color'].default_value=(.592,.751,.917,1)
    fog.inputs['Strength'].default_value=.925
    mix=new('ShaderNodeMixShader',303,180)
    out=nt.nodes.get('Material Output')
    out.location=(566,166)
    nt.links.new(info.outputs['View Distance'],factor.inputs['Value'])
    # Do not bleach nearby districts just because the camera is high.
    direction=new('ShaderNodeNewGeometry',-911,-137)
    elevation=new('ShaderNodeSeparateXYZ',-688,-103)
    fog_weight=new('ShaderNodeMapRange',-421,-99)
    fog_weight.inputs['From Min'].default_value=.024
    fog_weight.inputs['From Max'].default_value=.511
    fog_weight.inputs['To Min'].default_value=1.
    fog_weight.inputs['To Max'].default_value=.123
    mult=new('ShaderNodeMath',-113,278);mult.operation='MULTIPLY'
    nt.links.new(direction.outputs['Incoming'],elevation.inputs[0])
    nt.links.new(elevation.outputs[2],fog_weight.inputs['Value'])
    nt.links.new(fog_weight.outputs['Result'],mult.inputs[0])
    nt.links.new(factor.outputs['Result'],mult.inputs[1])
    nt.links.new(mult.outputs[0],mix.inputs[0])
    nt.links.new(nt.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
    nt.links.new(fog.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    return m


def _inside(x,y,points):
    hit=False
    a,b=points[-1]
    for c,d in points:
        if (b>y)!=(d>y) and x < a+(y-b)*(c-a)/(d-b):
            hit=not hit
        a,b=c,d
    return hit


def _project(x,y,a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((x-a[0])*u+(y-a[1])*v)/max(.01,u*u+v*v)))
    return hypot(a[0]+u*t-x,a[1]+v*t-y)


def _neighbourhood(x,y,w,d,h,theta,wall,trim,roof,wnd,kind):
    c,s=cos(theta),sin(theta)
    def pos(u,v,z):
        return (x+c*u-s*v,y+s*u+c*v,z)
    def part(u,v,z,a,b,t,mat):
        box(*pos(u,v,z),a,b,t,mat,theta)
    part(0,0,h/2-.05,w,d,h+.10,wall)
    part(0,0,h+.10,w+.68,d+.68,.39,trim)
    part(0,0,h+.39,w-1.15,d-1.15,.26,roof)
    part(-.12*w,0,h+2,.21*w,d*.51,3.1,wall)
    part(-.12*w,0,h+3.64,.23*w,d*.53,.32,roof)
    part(.29*w,.11*d,h+1.37,.14*w,d*.29,1.71,trim)
    if h>55:
        part(.06*w,-.04*d,h+2.74,.125*w,d*.58,4.56,trim)
    count=max(2,round(h/3.12))
    step=h/count
    # Continuous glazed strips with projecting window piers and end returns.
    for side in (1,-1):
        for k in range(count):
            z=step*(k+.57)
            a=side*(d/2+.056)
            coords=[pos(-w*.461,a,z-step*.259),pos(w*.461,a,z-step*.259),
                    pos(w*.461,a,z+step*.259),pos(-w*.461,a,z+step*.259)]
            face(coords if side<0 else coords[::-1],wnd)
            a=side*(w/2+.07)
            coords=[pos(a,-d*.29,z-step*.25),pos(a,-d*.12,z-step*.25),
                    pos(a,-d*.12,z+step*.25),pos(a,-d*.29,z+step*.25)]
            face(coords if side>0 else coords[::-1],wnd)
        fac=d/2+.12
        for t in (-1,1):
            part(t*w*(.35 if kind==1 else .28),side*fac,h*.50,
                 min(w*.095,3.8),.62,h,trim)
            part(t*w*.47,side*fac,h*.50,.83,.51,h,wall)
        part(0,side*fac,h*.51,w*(.093 if kind==0 else .035),.67,h*.98,wall)
        for t in (-1,1):
            part(t*w*.14,side*fac,h*.49,.67,.25,h*.979,trim)
        if h>55 and kind!=2:
            for v in (-1,1):
                cap=2.7+1.1*sin(.041*x+.071*y+v)
                if side>0:
                    part(v*w*.319,0,h+.41*cap,w*.144,d*.726,cap,wall)
                    part(v*w*.319,0,h+.94*cap,w*.175,d*.761,.57,trim)
                part(v*w*.333,side*(d/2+.315),h*.58,w*.036,.74,.81*h,trim)
        if kind==0:
            part(side*w*.5,.134*d,h*.496,1.9,d*.28,h*.993,trim)
        if h>40:
            part(0,side*fac,h-.88,w+.24,.93,1.33,trim)


def _crown(x,y,r,h,material,seed):
    """Irregular lobed crowns. The larger distant meshes stand for groves."""
    points,faces=[],[]
    for k in range(3):
        n=len(points)
        angle=seed+k*tau/3
        a=x+.41*r*cos(angle)
        b=y+.41*r*sin(angle)
        ht=h*(1 if not k else .8+.16*sin(5*seed+k))
        points.append((a,b,.14*ht))
        for i in range(10):
            t=angle+i*tau/5
            scale=r*(.52+.17*sin(seed+i*1.864+k)+.088*cos(5.4*seed+k*2.3))
            points.append((a+scale*cos(t),b+scale*sin(t),
                           ht*((.36 if i<5 else .74)+.13*cos(i+angle))))
        points.append((a+.13*r*cos(seed),b+.16*r*sin(seed),ht))
        for i in range(1,6):
            j=n+i%5+1
            f=n+i
            faces.extend([(n,j,f),(f,j,j+5,f+5),(f+5,j+5,n+11)])
    geo(points,faces,material,len(faces))
    if r<11:
        cyl(x,y,.28*h,.209,.6*h,'#635A43',n=4)


def _ridge():
    # A distant low silhouette prevents visibility of the base plane's edge.
    group('城市_远方轮廓',COL,META)
    material=_haze('远山','#9FB5BD',1.53)
    # Airlight at the horizon. The haze must not receive cast shadows from
    # the distant towers. Blend smoothly into the sky at the foot of the ridge.
    nt=material.node_tree
    shade=nt.nodes.new('ShaderNodeEmission');shade.location=(248,-246)
    shade.inputs['Color'].default_value=(.591,.723,.815,1)
    shade.inputs['Strength'].default_value=1.03
    nt.links.new(shade.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    pts=[]
    for k in range(441):
        a=tau*k/440
        r=2397+29*cos(13*a)+40*sin(21*a)
        # At the lake camera's 121 m altitude the outer ground beyond the
        # ridge would otherwise peek out in the gaps along the horizon.
        h=113+.74*(15*sin(7*a)+13*cos(14*a)+9*sin(18*a)
                   +5*cos(46*a)+4*cos(93*a)+2*sin(143*a))
        pts.append([(d*cos(a),d*sin(a),z) for d,z in
                    ((r-127,-2),(r-72,.54*h),(r,h),(r+66,.45*h),(r+110,-2))])
    for a,b in zip(pts,pts[1:]):
        for j in range(4):
            face([a[j],a[j+1],b[j+1],b[j]],material)
    # A second, lower folded horizon masks the meeting of land and sky.
    near=addmat('远景_丘陵','#8D9D9D',.9)
    t=near.node_tree
    sky=t.nodes.new('ShaderNodeEmission')
    sky.inputs[0].default_value=(.469,.608,.717,1)
    sky.inputs[1].default_value=.98
    t.links.new(sky.outputs[0],t.nodes.get('Material Output').inputs[0])
    prev=None
    for i in range(761):
        a=tau*i/760
        r=2074+21*cos(11*a)+33*sin(19*a)
        h=52+9*sin(15*a)+14*cos(7*a)+5*sin(32*a)+5.5*cos(41*a)+1.65*sin(194*a)
        row=[(q*cos(a),q*sin(a),z)for q,z in [(r-138,-1),(r,h),(r+77,-1)]]
        if prev:
            for j in range(2):face([prev[j],prev[j+1],row[j+1],row[j]],near)
        prev=row


def build():
    import district
    district.build()
    data=json.loads((ROOT/'data'/'grounds.json').read_text(encoding='utf8'))
    layers=data['layers']
    # The existing roads, banks and their park strips have priority over the
    # district extension. Never place a synthetic block inside the site mask.
    water=[q['points'] for q in layers['water']]
    xs,ys=zip(*(p for q in layers['walk'] for p in q['points']))
    xmin,xmax,ymin,ymax=-1221,1220,-1017,1165
    def mask(x,y):
        if xmin<x<xmax and ymin<y<ymax:return True
        return (-530<x<260 and -540<y<656 and
                any(_inside(x,y,p) for p in water))

    rng=random.Random(10027)
    pick=rng.choice
    u=rng.uniform
    plaster=[_haze('住宅'+str(i),c) for i,c in enumerate(
        ('#B5AC9D','#B9A799','#AA9488','#A9AAB0','#AB9D8D','#B2AD9D'))]
    trim=[_haze('浅色'+str(i),c) for i,c in enumerate(('#D3CDBC','#C5BEB8','#D4CAB4'))]
    roofs=[_haze('屋面'+str(i),c) for i,c in enumerate(('#898880','#949391','#A5A4A0'))]
    glass=[_haze('窗带'+str(i),c) for i,c in enumerate(('#526779','#627583','#62686B','#6E7A81'))]
    green=[_haze('植被'+str(i),c,.18) for i,c in enumerate(
        ('#527141','#47683B','#536D43','#6D823F','#6B804C','#536742','#70845B'))]
    from materials import surface
    for m in green:
        surface(m,.48,.66,.52,1.56)
    street=_haze('路面','#777A73',.48)
    kerb=_haze('道缘','#9B9B90',.48)
    meadow=_haze('中分带','#6B804C',.27)
    pavement=_haze('街坊','#AAA598',.41)
    # Road segments link to the clipped alignments of Heping Rd and adjoining
    # streets. Further intersections and districts are deliberately approximate.
    links=[]
    group('城市_衔接道路',COL,META)
    for a,b,w in links:
        bar((*a,-.013),(*b,-.013),w+3,.017,kerb)
        bar((*a,-.006),(*b,-.006),w,.017,street)
        if w>=18:
            bar((*a,.013),(*b,.013),2.8,.079,meadow)
    # Irregular block sizes. Densities and façade heights vary by district.
    vx=[-1850,-1600,-1390,-1160,-876,-621,-410,-178,41,263,458,704,963,1158,1416,1611,1830]
    vy=[-1810,-1650,-1477,-1280,-1050,-844,-624,-435,-221,-28,194,398,554,775,993,1212,1414,1673,1870]
    for axis,lines,limits in ((0,vx,vy),(1,vy,vx)):
        for k,q in enumerate(lines[1:-1]):
            major=(k%4)==0
            if not major and rng.random()<.15:continue
            width=22 if major else pick([9,10,13])
            for y0,y1 in zip(limits,limits[1:]):
                x,y=(q,.5*(y0+y1)) if axis==0 else (.5*(y0+y1),q)
                if hypot(x,y)>1900:continue
                a,b=[_world(q,i) if axis==0 else _world(i,q) for i in (y0,y1)]
                if any(mask(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])) for t in (0,.25,.5,.75,1)):continue
                if min(hypot(*a),hypot(*b))<490:continue
                z=-.014+axis*.002
                bar((*a,z),(*b,z),width+4,.014,kerb)
                bar((*a,z+.006),(*b,z+.006),width,.014,street)
                if major:bar((*a,z+.026),(*b,z+.026),2.8,.048,meadow)

    def near_link(x,y,padding):
        return any(_project(x,y,a,b)<w*.5+padding for a,b,w in links)
    lots=[]
    towers=0
    variation=random.Random(57474)
    for row,(j,k) in enumerate(zip(vy,vy[1:])):
        group('城市_住宅组团_%02d'%(row+1),COL,META)
        for p,q in zip(vx,vx[1:]):
            d=hypot((p+q)/2,(j+k)/2)
            if d<475 or d>1915:continue
            if rng.random()<.24:continue
            style=pick([0,1,2])
            ncols=pick([2,3,3]) if q-p>205 else 2
            nrows=pick([1,2,2])
            floors=pick([5,6,7,8,9]) if d<815 else pick([6,8,11,14,18,19,24,26,28,30])
            if d>1200 and rng.random()<.24:floors=pick([22,26,29,31,35])
            wt=u(29,44) if ncols==3 else u(35,53)
            dt=u(15,22)
            wall,body,top,gl=pick(plaster),pick(trim),pick(roofs),pick(glass)
            theta=ROT+u(-.092,.092)
            for n in range(nrows):
                offset=u(-11,11)
                for m in range(ncols):
                    if rng.random()<.068:continue
                    xx=p+17+(q-p-34)*(m+.5)/ncols
                    yy=j+19+(k-j-38)*(n+.5)/nrows+offset
                    x,y=_world(xx,yy)
                    if hypot(x,y)<550 or hypot(x,y)>1876:continue
                    if near_link(x,y,33):continue
                    if any(mask(x+a,y+b) for a in (-33,0,33) for b in (-24,0,24)):continue
                    nstoreys=floors+pick([-1,0,0,0,1])
                    skyline=.88+.108*sin(.012*x+.013*y)+.065*cos(.0083*x-.017*y)
                    floors_built=max(4,round(nstoreys*skyline+variation.uniform(-2.7,2.4)))
                    # Leave low intervals between groups, as in the lake
                    # and field panoramas. Keep the measured edge untouched.
                    if y>373 and -830<x<436 and sin(x*.0094+y*.0061)<.426:
                        floors_built=max(5,round(floors_built*.58))
                    h=floors_built*3.12+.7
                    theta_built=theta+variation.uniform(-.074,.074)
                    _neighbourhood(x,y,wt,dt,h,theta_built,wall,body,top,gl,style)
                    box(x,y,-.017,wt+9,dt+12,.024,pavement,theta_built)
                    lots.append((x,y,wt*.5+4))
                    towers+=1

    # Coarse spatial index for the green belt around the real lake.
    def cell(x,y):return int(x//90),int(y//90)
    occupied={}
    for x,y,r in lots:
        occupied.setdefault(cell(x,y),[]).append((x,y,r))
    def room(x,y,r):
        if mask(x,y) or near_link(x,y,r):return False
        if -540<x<259 and -544<y<662 and any(mask(x+a*r,y+b*r) for a,b in ((1,0),(-1,0),(0,1),(0,-1))):return False
        a,b=_uv(x,y)
        if any(abs(a-v)<r+8 for v in vx) or any(abs(b-v)<r+8 for v in vy):return False
        i,j=cell(x,y)
        for f in range(i-1,i+2):
            for g in range(j-1,j+2):
                if any(hypot(x-u0,y-v0)<r+t for u0,v0,t in occupied.get((f,g),())):return False
        return True
    group('城市_公园绿地过渡',COL,META)
    for i in range(520):
        a,b=u(-1360,1360),u(-1267,1267)
        if mask(a,b):continue
        for j in range(6):
            x,y=a+u(-29,29),b+u(-27,27)
            r=u(4,11)
            if room(x,y,r):_crown(x,y,r,u(6,15),pick(green),u(0,tau))
    group('城市_远景树冠',COL,META)
    for i in range(1280):
        a,b=u(-1900,1900),u(-1900,1900)
        if not 740<hypot(a,b)<1840:continue
        for j in range(4):
            x,y=a+u(-38,38),b+u(-33,33)
            r=u(10,24)
            if room(x,y,r):_crown(x,y,r,u(8,18),pick(green),u(0,tau))
    _ridge()
    flush()
    print('City context blocks:',towers,flush=True)
