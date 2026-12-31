"""Donghu planting kit. Shapes grow in a local one-metre vertical envelope.

Each cultivar links a small family of meshes. All receiving surfaces, blades,
petals and branches are actual geometry. No textures or add-ons are required.
"""
import math
import random
from array import array
from math import sin, cos, tau
import bpy
from mathutils import Vector as V


Z = V((0, 0, 1))
SPIRAL = math.pi * (3 - math.sqrt(5))
FAMILY = {'round':3, 'willow':2, 'autumn':2, 'green':5, 'gold':3, 'light':2, 'avenue':4, 'palm':2, 'fan':3, 'pine':2}
NAMES = {'round':'修剪桂花','willow':'垂柳','autumn':'乌桕','light':'疏叶银杏','avenue':'古樟','green': '香樟', 'gold': '银杏', 'palm': '棕榈', 'fan':'蒲葵', 'pine': '雪松'}
FAMILY['gymPalm']=2
NAMES['gymPalm']='致美楼长叶棕榈'
FAMILY['courtPine']=2
NAMES['courtPine']='北广场高干松'
FAMILY['leafless']=1
NAMES['leafless']='致美楼疏枝庭树'
FAMILY['boulevard']=3
NAMES['boulevard']='修业大道高干香樟'
FAMILY['shaped']=2
FAMILY['grove']=2
NAMES['grove']='场边香樟'
NAMES['shaped']='庭院桂花'
LOW = {'green': '小叶黄杨', 'red': '红叶石楠', 'flower': '杜鹃'}
# sRGB colour pairs. Every leaf gets its own tint, biased by branch maturity.
PALETTE = {
    'shaped': ((29,55,34),(132,153,65)),
    'grove': ((35,68,36),(151,181,61)),
    'round': ((38, 68, 28),(141, 166, 63)),
    'willow': ((66, 95, 36),(170, 173, 57)),
    'autumn': ((91, 52, 30),(204, 98, 40)),
    'green': ((47, 82, 44), (148, 174, 75)),
    'gold': ((175, 146, 40), (255, 219, 46)),
    'light': ((174, 149, 46), (248, 197, 39)),
    'boulevard': ((41, 69, 22),(173, 189, 64)),
    'avenue': ((52, 85, 38), (169, 187, 74)),
    'pine': ((35, 67, 51), (95, 133, 78)),
    'courtPine': ((30,44,28),(112,141,66)),
    'fan': ((58,84,21),(147,171,59)),
    'palm': ((48, 76, 35), (119, 154, 57)),
    'gymPalm': ((39,54,24),(116,128,62)),
    'red': ((85, 40, 44), (179, 53, 34)),
    'flower': ((29, 74, 38), (94, 143, 52)),
    'pink': ((174, 27, 53), (251, 148, 146)),
    'yellow': ((237, 148, 44), (255, 222, 100)),
}


def _material(bark):
    name = 'MAT_树皮_纵纹' if bark else 'MAT_叶片_透光'
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (.15, .089, .05, 1) if bark else (.092, .214, .034, 1)
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    nodes.clear()

    def new(typ, x, y):
        n = nodes.new(typ)
        n.location = (x, y)
        return n

    out = new('ShaderNodeOutputMaterial', 620, 80)
    p = new('ShaderNodeBsdfPrincipled', 85, 180)
    p.inputs['Roughness'].default_value = .88 if bark else .53
    p.inputs['Specular IOR Level'].default_value = .18 if bark else .22
    if bark:
        tc = new('ShaderNodeTexCoord', -1110, 140)
        scale = new('ShaderNodeVectorMath', -900, 170)
        scale.operation = 'MULTIPLY'
        scale.inputs[1].default_value = (1, 1, .23)
        n = new('ShaderNodeTexNoise', -675, 150)
        n.inputs['Scale'].default_value = 205
        n.inputs['Detail'].default_value = 3.8
        n.inputs['Roughness'].default_value = .66
        n.inputs['Distortion'].default_value = .22
        ramp = new('ShaderNodeValToRGB', -410, 220)
        e1, e2 = ramp.color_ramp.elements
        e1.position, e1.color = .32, (.034, .023, .017, 1)
        e2.position, e2.color = .67, (.223, .167, .119, 1)
        bump = new('ShaderNodeBump', -225, -90)
        bump.inputs['Strength'].default_value = .58
        bump.inputs['Distance'].default_value = .019
        link(tc.outputs['Object'], scale.inputs[0])
        link(scale.outputs[0], n.inputs['Vector'])
        link(n.outputs['Fac'], ramp.inputs[0])
        link(n.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs[0], p.inputs['Normal'])
        link(ramp.outputs[0], p.inputs['Base Color'])
        link(p.outputs[0], out.inputs[0])
    else:
        attr = new('ShaderNodeVertexColor', -750, 180)
        attr.layer_name = '叶色'
        oi = new('ShaderNodeObjectInfo', -755, -50)
        tint = new('ShaderNodeValToRGB', -523, 0)
        a, b = tint.color_ramp.elements
        a.color = (.65, .79, .83, 1)
        b.color = (1.26, 1.14, .92, 1)
        mul = new('ShaderNodeMixRGB', -200, 210)
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1
        trans = new('ShaderNodeBsdfTranslucent', 83, -510)
        mix = new('ShaderNodeMixShader', 394, 100)
        mix.inputs[0].default_value = .28
        link(oi.outputs['Random'], tint.inputs[0])
        link(attr.outputs[0], mul.inputs[1])
        link(tint.outputs[0], mul.inputs[2])
        link(mul.outputs[0], p.inputs['Base Color'])
        link(mul.outputs[0], trans.inputs[0])
        link(p.outputs[0], mix.inputs[1])
        link(trans.outputs[0], mix.inputs[2])
        link(mix.outputs[0], out.inputs[0])
    return m


def _az(a):
    return V((cos(a), sin(a), 0))


def _tone(kind, t):
    a, b = PALETTE[kind]
    t = max(0, min(1, t))
    return tuple((x + t * (y - x)) / 255. for x, y in zip(a, b)) + (1.,)


class _Plant:
    def __init__(self, seed, species):
        self.points, self.faces = [], []
        self.rgb = array('f')
        self.indices = array('i')
        self.u = random.Random(seed).uniform
        self.kind = species
        self.canopy = False
        self.open_crown = False
        self.blades = 0

    def wood(self, path, radii, sides=5):
        """Tapered polyline with parallel-transported cross sections."""
        n = len(self.points)
        ref = V((1, 0, .08))
        for i, (pt, r) in enumerate(zip(path, radii)):
            d = (path[min(len(path)-1, i+1)] - path[max(0, i-1)]).normalized()
            t = d.cross(ref).normalized()
            ref = t.cross(d).normalized()
            start = len(self.points)
            for j in range(sides):
                a = tau * j / sides
                self.points.append(pt + r * (ref * cos(a) + t * sin(a)))
                if i:
                    f = start + j
                    g = start + (j+1) % sides
                    self.faces.append((f-sides, g-sides, g, f))
                    self.indices.append(0)
        self.rgb.extend((0., 0., 0., 1.) * (len(self.points) - n))
        # Root/shoot caps. Do not add coplanar caps at every branch segment.
        self.faces.append(tuple(range(n+sides-1, n-1, -1)))
        self.faces.append(tuple(range(start, start+sides)))
        self.indices.extend((0, 0))

    def leaf(self, p, v, w, rgb):
        """Small folded blade or fan, with a single ridge."""
        i = len(self.points)
        if self.canopy:
            # A central fold catches sunlight differently on both blade halves.
            droop = Z * (.38 * w.length)
            if self.open_crown:
                # Keep branch RNG and original height. Vary only leaf density
                # at the two distinct tree wells visible in panorama 54.
                self.blades+=1
                if self.blades%3==2:return
                v=v*.788;w=w*.71;droop=droop*.788
            if self.kind in ('gold','light'):
                a, b = .76, .94
            else:
                a, b = .28, .66
            left = p + a*v - droop
            right = p + b*v - droop
            self.points.extend((p, left-w*.88, right-w*.76, p+v,
                                right+w*.76, left+w*.88))
            self.faces.extend(((i,i+1,i+2,i+3), (i,i+3,i+4,i+5)))
            self.indices.extend((1,1))
            self.rgb.extend(rgb * 6)
            return
        a = .71 if self.kind in ('gold','light') else .46
        mid = p + a * v - Z * (.36 * w.length)
        self.points.extend((p, mid-w, p+v, mid+w))
        self.faces.extend(((i, i+1, i+2), (i, i+2, i+3)))
        self.indices.extend((1, 1))
        self.rgb.extend(rgb * 4)

    def branch(self, p, q, r, end_r, sides=4):
        u = self.u
        d = (q-p).length
        bend = p.lerp(q, .48) + d * (u(.01, .1)*_az(u(0,tau)) + u(-.05, .14)*Z)
        self.wood((p, bend, q), (r, .55*(r+end_r), end_r), sides)
        return bend

    def trunk(self, top, base, tip, lean, steps=10):
        shaft, radii = [], []
        drift = lean * _az(self.u(0,tau))
        for i in range(steps + 1):
            t = i/steps
            shaft.append(t * (Z * top + drift + .011*_az(9*t)))
            radii.append((1-t)*base + tip*t)
        # The trunk centre line is also used by the branches. Extra low rings
        # and curved buttresses must leave these nodes and their random seed alone.
        detail = self.kind in ('avenue','boulevard')
        radial = 24 if detail else 14
        self.wood([-Z*.011,shaft[0],shaft[0].lerp(shaft[1],.37)]+shaft[1:],
                  [1.47*base,1.32*base,1.087*base]+radii[1:],radial)
        v0=len(self.points)-radial*(len(shaft)+2)
        for j in range(len(shaft)+2):
            w=base*(.128*math.exp(-j*.86)+.014)
            for k in range(radial):
                a=tau*k/radial
                self.points[v0+j*radial+k]+=_az(a)*w*(.8*cos(5*a+.15*j)+.44*sin(7*a-.19*j))
        rr=random.Random(round(base*184071+top*1047)).uniform
        for k in range(7 if detail else 5):
            phi=k*SPIRAL+rr(-.225,.226)
            d=_az(phi);side=_az(phi+math.pi*.5)
            ext=rr(.82,1.12);tw=rr(-.27,.27)
            # Root tips turn into the soil, including at the raised roadside pits.
            seq=[(.38,2.48),(.64,1.90),(.80,1.29),(1.03,.86),
                 (1.28,.56),(1.58,.34),(1.93,.205),(2.15,.018),(2.42,-.16)]
            path=[base*(Z*h+d*r*(1+(ext-1)*r*.42)+side*tw*r*.48) for r,h in seq]
            self.wood(path,[base*r for r in (.39,.416,.414,.373,.305,.244,.171,.119,.044)],
                      12 if detail else 7)
            if detail and k%2==0:
                self.wood((path[4],path[5]+side*base*.26,path[6]+side*base*.47,
                           path[7]+side*base*.76-Z*base*.125),
                          (base*.19,base*.162,base*.094,base*.037),8)
        return shaft

    def lawn_dome(self):
        """Low fork, high shoulders and dense skirt in campus faces 51_b/f.
        A separate shared plant keeps the clipped forecourt trees unchanged.
        """
        u=self.u
        trunk=self.trunk(.644,.0164,.0045,.0085,14)
        self.canopy=True
        # An inner framework carries radial boughs at staggered heights.
        # Grow out to a rounded envelope, keeping the middle open at foot.
        for i in range(17):
            a=i*SPIRAL+u(-.1,.1)
            lo=(i+.4)/17
            start=trunk[2+int(lo*10)]
            lead=_az(a)*(.277-.133*lo)+Z*(.266+.495*lo)
            knee=self.branch(start,lead,.0098-.004*lo,.0044,6)
            for j in range(13):
                t=(j+u(.03,.99))/13
                z=.188+.758*(.43*lo+.57*t)
                r=.532*math.sqrt(max(.015,1-((z-.488)/.505)**2))
                if t<.215:
                    z=.14+.207*lo+u(-.018,.067)
                    r=.451+u(-.066,.052)
                if t>.865:
                    z=.788+lo*.148+u(-.04,.025)
                    r=.516*math.sqrt(max(.016,1-((z-.472)/.497)**2))
                theta=a+.713*(t-.5)+u(-.104,.104)
                top=_az(theta)*r*u(.934,1.037)+Z*z
                p=knee.lerp(lead,u(.36,1.))
                self.branch(p,top,.0039,.0014)
                for b in range(12):
                    phi=theta+b*SPIRAL
                    tip=top+_az(phi)*u(.045,.123)+Z*u(-.066,.063)
                    self.wood([top,tip],[.00155,.00054],3)
                    shade=.096+.54*z+u(-.063,.096)
                    for k in range(19):
                        phi+=SPIRAL
                        q=top.lerp(tip,(k+u(.2,1.3))/19)
                        length=u(.014,.027)
                        v=(_az(phi)+Z*u(-.79,.53))*length
                        w=(_az(phi+math.pi/2)+Z*u(-.31,.35))*length*u(.24,.373)
                        rgb=_tone(self.kind,shade+u(-.22,.31))
                        if k%7==0:
                            self.leaf(q,v,w,rgb)
                            continue
                        idx=len(self.points)
                        self.points.extend((q,q+.383*v-w,q+v,q+.383*v+w))
                        self.faces.append((idx,idx+1,idx+2,idx+3))
                        self.indices.append(1)
                        self.rgb.extend(rgb*4)

    def round_tree(self):
        """Pruned osmanthus with clustered, dense, uneven evergreen crowns."""
        u=self.u
        trunk=self.trunk(.59,.023,.006,.027,10)
        angle=u(0,tau)
        for j in range(14):
            a=SPIRAL*j+angle
            f=j/13
            base=trunk[5+int(f*5)]
            stem=base*.31+Z*(.343+.26*f)+_az(a)*(.237-.12*f**3)
            joint=self.branch(base,stem,.011,.0045,7)
            for i in range(9):
                h=(j+(i-4)*.44)/14
                z=.406+h*.49
                r=.38*math.sqrt(max(.012,1-((z-.656)/.321)**2))
                v=a+(i-4)*.218
                top=_az(v)*r*u(.923,1.06)+Z*z
                p=stem.lerp(joint,u(0,.59))
                self.branch(p,top,.00381,.00138)
                light=u(.12,.27)+.71*(z-.37)
                for q in range(13):
                    b=q*SPIRAL+a
                    end=top+_az(b)*u(.045,.112)+Z*u(-.084,.087)
                    self.wood((top,end),(.00164,.00062),3)
                    for k in range(18):
                        b+=SPIRAL
                        pt=top.lerp(end,u(.25,1.18))
                        delta=(_az(b)+Z*u(-1,1))*u(.019,.039)
                        self.leaf(pt,delta,(_az(b+math.pi/2)+Z*u(-.41,.41))*.009,
                                  _tone(self.kind,light+u(-.29,.37)))
    def shaped(self):
        """Rounded, sheared evergreens at the four corners of the library forecourt."""
        u=self.u
        trunk=self.trunk(.679,.023,.005,.014,12)
        limbs=[]
        # Underside is cropped up from the path, with a few low laterals.
        for j in range(16):
            t=j/15;a=j*SPIRAL
            foot=trunk[3+round(t*8)]
            tip=_az(a)*(.223-.078*t)+Z*(.369+.402*t)
            self.branch(foot,tip,.0124-.005*t,.004,7)
            limbs.append(tip)
        for j in range(945):
            a=j*SPIRAL
            b=-.961+1.959*(j+.5)/945
            d=_az(a);e=_az(a+math.pi/2)
            r=math.sqrt(1-b*b)
            n=d*r+Z*b
            irregular=1+.026*sin(7*a+b*3.67)+.029*sin(a*4.0-b*9.42)+u(-.031,.04)
            normal=d*r*.391+Z*b*.364
            p=Z*.601+normal*irregular
            q=min(limbs,key=lambda v:(v-p).length_squared)
            start=p-.051*n
            self.branch(q,start,.00241,.00121)
            tone=.165+.241*(b+1)+u(-.168,.135)
            for k in range(5):
                t=SPIRAL*k+a
                tangent=(e*cos(t)+(Z*r-d*b)*sin(t))
                top=start+n*u(.031,.082)+tangent*u(.021,.042)
                self.wood((start,top),(.00128,.0004),3)
                for l in range(9):
                    phi=t+l*SPIRAL
                    pos=start.lerp(top,.28+.09*l)
                    blade=(_az(phi)+Z*u(-.74,1.026)+n*.41).normalized()
                    width=blade.cross(_az(phi+.558)+Z*.51).normalized()
                    self.leaf(pos,blade*u(.016,.031),width*u(.0044,.0072),
                              _tone(self.kind,tone+u(-.198,.256)))

    def willow(self):
        u=self.u
        trunk=self.trunk(.61,.028,.006,.128,10)
        for j in range(12):
            a=SPIRAL*j
            stem=trunk[4+j%7]
            branch=_az(a)*u(.155,.254)+Z*(u(.59,.92)-stem.z)
            root=stem+branch
            self.branch(stem,root,.012,.0037,6)
            for k in range(9):
                direction=_az(a+u(-1.54,1.54))
                foot=root.lerp(stem,u(.0,.31))
                end=root+direction*u(.09,.194)+Z*u(-.075,.102)
                self.branch(foot,end,.0039,.0013)
                for i in range(6):
                    q=end.lerp(foot,u(.0,.45))
                    length=min(q.z-.106,u(.184,.589))
                    d=_az(a+u(-1.71,1.71))
                    path=[q]
                    for f in range(1,8):
                        t=f/7
                        pt=q+d*(.084*sin(2*t)) + direction*.05*t -Z*length*(t**1.46)
                        path.append(pt)
                        for t0 in range(6):
                            p=path[-2].lerp(pt,(t0+1)/6)
                            a0=2.4*t0+f+j
                            v=(_az(a0)*u(.37,.96)-Z)*u(.013,.026)
                            self.leaf(p,v,_az(a0+1.57)*u(.0024,.0046),_tone('willow',u(-.14,.76)+.22*t))
                    self.wood(path,[.00112*(1-i/8) for i in range(8)],3)
    def broadleaf(self):
        u = self.u
        self.canopy = True
        gold = self.kind in ('gold','light')
        shaft = self.trunk(.92, .011 if gold else .021, .00187, u(.008,.021) if gold else u(.022, .062))
        phase = u(0, tau)
        skew = _az(phase) * u(.019,.051)
        count = 17 if gold else 15
        for i in range(count):
            t = i/(count-1)
            theta = SPIRAL*i + phase + u(-.2,.2)
            # Lower branch tiers are older, longer and nearly horizontal.
            reach = .226*math.sqrt(1-t**1.3) if gold else .312*math.sqrt(1-(1.54*t-.58)**2)
            reach *= u(.80, 1.08)
            base = shaft[int(3+6.8*t)]
            tip = base*.85 + Z * (.193 + .04*t + u(-.05,.059)) + reach*_az(theta)
            tip += t*skew
            r = (.0047 if gold else .0091) - (.0034 if gold else .005)*t
            crotch = self.branch(base, tip, r, .0022, sides=7)
            for j in range(5):
                s = .25 * j
                start = crotch.lerp(tip, s)
                a = theta + SPIRAL*j + u(-.47, .47)
                step = (.085 if gold else .103) * u(.61, 1.17)
                end = start + step * _az(a) + Z*u(.028, .097)
                joint = self.branch(start, end, .00255, .00124)
                brightness = .3*end.z + u(.02, .41)
                for k in range(5):
                    a += SPIRAL + u(-.5,.5)
                    centre = joint.lerp(end, .25*k)
                    delta = u(.025,.066)*_az(a) + u(-.028,.068)*Z
                    p = centre + delta
                    self.wood((centre, p), (.00078,.00031) if gold else (.00113,.00046), 3)
                    for b in range(4):
                        angle = a + b*SPIRAL + u(-.24,.24)
                        diff = u(.018,.043)*_az(angle) + u(-.021,.051)*Z
                        a0 = centre.lerp(p, .43+.19*b)
                        self.wood((a0, a0+diff), (.00054, .00021), 3)
                        # Offset alternate pairs around a tapering shoot.
                        tone = brightness + u(-.19,.24)
                        angle0 = angle + u(-.7,.7)
                        if gold and u(0,1)<(.944 if self.kind=='light' else .47):continue
                        for f in range(6 if gold else 12):
                            az = angle0 + SPIRAL*f + u(-.34,.34)
                            origin = a0 + ((f+1)/(6 if gold else 12))*diff
                            length = u(.010,.019) if gold else u(.012,.023)
                            v = (_az(az) + u(-.92,1.1)*Z).normalized()
                            w = (_az(az+math.pi/2) + Z*u(-.62,.62)).normalized()
                            rgb = _tone(self.kind, tone + u(-.24,.24))
                            self.leaf(origin, length*v, length*(.46 if gold else .32)*w, rgb)

    def avenue(self):
        """Open branching camphors with a different fork pattern for each variant."""
        u=self.u;self.canopy=True
        phase=u(0,tau)
        slender=self.kind=='grove'
        girth=.686 if slender else 1
        main=self.trunk(u(.354,.426),u(.0145,.018)*girth,.0102*girth,u(.014,.046),steps=12) if slender else self.trunk(u(.34,.449),u(.0145,.018),.0102,u(.019,.064),steps=12)
        for j in range(4):
            theta=phase+tau*(j+u(-.204,.204))/4
            height=u(.754,.913) if j else .986
            start=main[6+j*2]
            tip=height*Z+_az(theta)*u(.115,.247)+start*.094
            shaft=[start]
            for k in range(1,6):
                t=k/5
                d=start.lerp(tip,t)+_az(theta+u(-.831,.832))*.058*sin(math.pi*t)
                shaft.append(d)
            self.wood(shaft,[girth*r for r in (.012,.0104,.0093,.0075,.0057,.0023)],8)
            for r in range(5):
                joint=shaft[1+r]
                a=theta+(-1)**r*u(.378,1.71)
                p=joint+_az(a)*u(.147,.257)*(1-.115*r)*(1.175 if slender else 1)+Z*u(.083,.161)
                bend=self.branch(joint,p,.0047,.00169,6)
                for k in range(6):
                    b=a+k*SPIRAL+u(-.15,.19)
                    c=bend.lerp(p,k*.2)
                    d=c+_az(b)*u(.044,.132)+Z*u(.023,.103)
                    self.branch(c,d,.00215,.000791,4)
                    sun=.38*d.z+u(-.068,.37)
                    for t in range(6):
                        seed=c.lerp(d,.41+.112*t)
                        end=seed+u(.032,.078)*_az(b+SPIRAL*t)+Z*u(-.035,.086)
                        self.wood([seed,end],[.00079,.000385],3)
                        for l in range(4):
                            dr=b+t*SPIRAL+l*1.39
                            stem=seed.lerp(end,.53+.153*l)
                            shoot=_az(dr)*u(.014,.046)+Z*u(.004,.046)
                            self.wood((stem,stem+shoot),(.00044,.00019),3)
                            for q in range(11):
                                angle=dr+q*SPIRAL+u(-.42,.42)
                                center=stem+shoot*((q+1)/11)
                                L=u(.0079,.0154)
                                self.leaf(center,L*(_az(angle)+Z*u(-.639,.921)),
                                    L*.305*(_az(angle+math.pi/2)+u(-.44,.44)*Z),
                                    _tone(self.kind,sun+u(-.159,.26)))

    def avenue_leader(self):
        """Tall, narrow street trunks. Local +X grows toward the avenue centre.

        The trunk stays clear below the first forks. Outer branches spread into
        the verge, with long irregular horizontal limbs facing the road.
        """
        u=self.u
        self.canopy=True
        lean=u(.018,.053)
        main=self.trunk(u(.551,.613),u(.0083,.0109),.0057,lean,steps=16)
        # Reach is measured in fractions of total height. Each limb carries five
        # lateral sprays, with finer leaves than the outlying camphor meshes.
        for j,(a,reach,h,base) in enumerate([
            (.05,.454,.707,9),(-1.23,.286,.756,10),(1.48,.309,.735,12),
            (2.99,.305,.803,13),(-.38,.148,.957,16)]):
            a+=u(-.29,.29)
            start=main[base]
            side=_az(a+math.pi/2)
            reach*=u(.925,1.086)
            tip=Z*(h+u(-.039,.049))+_az(a)*reach+.57*(start-Z*start.z)
            elbow=start+Z*(tip.z-start.z)*u(.63,.91)+side*u(-.054,.047)+_az(a)*reach*u(.22,.47)
            shaft=[start]
            for k in range(1,8):
                t=k/7
                q=(1-t)**2*start+2*t*(1-t)*elbow+t*t*tip
                q+=u(-.017,.018)*side*sin(math.pi*t)+u(-.016,.014)*Z*sin(math.pi*t)
                shaft.append(q)
            self.wood(shaft,[.0069,.00632,.00562,.00485,.00404,.0031,.00243,.00134],9)
            for k in range(5):
                joint=shaft[2+k]
                angle=a+(-1)**k*u(.44,1.37)
                tip=joint+_az(angle)*u(.108,.194)+Z*u(.063,.122)
                fork=self.branch(joint,tip,u(.00295,.00368),.0012,6)
                for s in range(6):
                    d=angle+s*SPIRAL+u(-.37,.38)
                    p=fork.lerp(tip,.2*s)
                    end=p+_az(d)*u(.056,.123)+u(-.016,.09)*Z
                    mid=self.branch(p,end,.0016,.00072,4)
                    brightness=.49*end.z+u(-.153,.296)
                    for q in range(6):
                        node=mid.lerp(end,q*.2)
                        phi=d+q*SPIRAL
                        twig=node+_az(phi)*u(.039,.083)+Z*u(-.043,.063)
                        self.wood((node,twig),(.00069,.00022),3)
                        for t in range(4):
                            p0=node.lerp(twig,.38+.206*t)
                            chi=phi+t*SPIRAL
                            v=u(.021,.047)*_az(chi)+Z*u(-.012,.044)
                            self.wood((p0,p0+v),(.00032,.00011),3)
                            for i in range(12):
                                theta=chi+SPIRAL*i+u(-.3,.29)
                                root=p0+v*((i+1)/12)
                                l=u(.0066,.0128)
                                self.leaf(root,l*(_az(theta)+u(-.72,.75)*Z),
                                          l*.31*(_az(theta+math.pi/2)+Z*u(-.42,.42)),
                                          _tone(self.kind,brightness+u(-.127,.294)))

    def conifer(self):
        u = self.u
        shaft = self.trunk(.98, .016, .0015, .017, steps=21)
        for i in range(4,22):
            t = (i-4)/17
            radius = (.306*(1-t)**.65 + .019) * u(.85, 1.1)
            for j in range(6):
                theta = i*SPIRAL + tau*(j+u(-.27,.27))/6
                d = _az(theta)
                length = radius*u(.7,1.12)
                tip = shaft[i] + length * d + (.023 - length*u(.1,.29))*Z
                bend = self.branch(shaft[i], tip,.0038*(1-t)+.001,.0008)
                for k in range(14):
                    s = k/13
                    start = shaft[i].lerp(bend, s*2) if s<.5 else bend.lerp(tip, 2*s-1)
                    yaw = theta + (-1)**k * u(.43,1.25)
                    spur = u(.84,1.12)*(.014+length*.29*(1-.75*s))*_az(yaw)
                    spur += u(-.021,.043)*Z
                    self.wood((start, start+spur), (.00108,.00032), 3)
                    shade = u(.23,.72)
                    for idx in range(13):
                        a = yaw + (-1)**idx * u(.28,1.38)
                        q = start + spur * ((idx+1)/13)
                        blade = _az(a)*u(.015,.036)+Z*u(-.014,.021)
                        self.leaf(q,blade,_az(a+math.pi/2)*.006,
                                  _tone(self.kind, shade + u(-.19,.31)))

    def high_pine(self):
        """Open branch tiers above the path, from panorama 30_l."""
        u=self.u
        shaft=self.trunk(.948,.0155,.0034,.039,22)
        for j in range(6,23):
            t=(j-6)/16
            if j in (7,10,13,15,18):continue
            for branch in range(3):
                if j<9 and branch>0 or j in (11,16,20) and branch==2:continue
                angle=SPIRAL*j+branch*tau/3+u(-.4,.37)
                length=u(.691,1.204)*(.18*(1-t)**.518+.033)
                if j<8:length*=.597
                p=shaft[j]
                middle=p+_az(angle)*length*.543+Z*u(.006,.028)
                q=middle+_az(angle+u(-.354,.354))*length*.457+Z*u(.019,.058)
                self.wood([p,middle,q],[.0052*(1-t)+.0016,.0027,.0016],6)
                for k in range(9):
                    a=k/9
                    origin=p.lerp(middle,a*2) if a<.5 else middle.lerp(q,a*2-1)
                    tipdir=angle+(-1)**k*u(.417,1.366)
                    end=origin+_az(tipdir)*u(.018,.072)+Z*u(.028,.071)
                    self.branch(origin,end,.0022,.0008)
                    shade=u(.181,.733)
                    for m in range(8):
                        start=origin.lerp(end,.497+.503*m/8)
                        yaw=tipdir+m*SPIRAL
                        tip=start+_az(yaw)*u(.019,.051)+Z*u(.003,.046)
                        self.wood((start,tip),(.00094,.00025),3)
                        for i in range(9):
                            base=start.lerp(tip,(i+1)/9)
                            alpha=yaw+u(-1.36,1.36)
                            blade=_az(alpha)*u(.009,.029)+Z*u(-.006,.021)
                            self.leaf(base,blade,_az(alpha+1.571)*u(.003,.0068),
                                      _tone(self.kind,shade+u(-.18,.183)))
    def leafless(self):
        """Forked deciduous tree behind the cycads on gym.jpg, bare in the
        photograph. Use separate tapering shoots, with no alpha cutouts."""
        self.canopy=True
        u=self.u
        trunk=self.trunk(.546,.0134,.0069,.0094,13)
        # The tree leans away from the facade. Reduce the envelope facing the
        # wall so only the fine tips reach the edge of the canopy there.
        def stem(p,goal,r0,r1,jitter,sides):
            vs=[p]
            for j in range(1,7):
                t=j/6
                sway=(Z*u(-.48,.47)+_az(u(0,tau)))*jitter*sin(math.pi*t)
                vs.append(p.lerp(goal,t)+sway)
            self.wood(vs,[r1+(r0-r1)*(1-j/6)**.89 for j in range(7)],sides)
            return vs
        for i in range(9):
            a=i*SPIRAL+.478
            base=trunk[7+int(.751*i)]
            arm=V((min(.177,cos(a)),sin(a),0))
            top=Z*u(.659+.028*i,.842+.022*i)+arm*u(.141,.231)+V((-.041,-.077,0))
            axis=stem(base,top,u(.0048,.00699),.00153,.0183,8)
            for j,p in enumerate(axis[2:]):
                turn=a+(-1)**j*u(.537,1.589)
                spread=u(.065,.148)*(.96-.069*j)
                end=p+V((min(.039,cos(turn)*spread),sin(turn)*spread,u(.062,.111)))
                twig=stem(p,end,.00276,.00064,.008,5)
                for k in range(5):
                    q=twig[2+k]
                    t=turn+u(.548,1.686)*(-1)**k
                    s=q+_az(t)*u(.014,.072)+Z*u(.027,.082)
                    off=stem(q,s,.00123,.00031,.0041,4)
                    for l in range(4):
                        a0=t+l*SPIRAL+u(-.41,.53)
                        bud=off[l+2]
                        goal=bud+_az(a0)*u(.007,.033)+Z*u(.009,.043)
                        bend=self.branch(bud,goal,.000538,.000152,4)
                        self.wood([bend,bend+_az(a0+1.48)*.012+Z*u(.006,.021)],[.000324,.000101],3)

    def gym_palm(self):
        """Long pendulous fronds on the pair visible at the NW stair."""
        u=self.u
        # Keep the clustered cut leaf bases centred on the older trunk.
        shaft=[Z*(.643*i/36)+_az(2.51*i)*.002 for i in range(37)]
        self.wood(shaft,[.042+.005*sin(i*.267)+.008*(i/36)**3 for i in range(37)],18)
        self.canopy=True
        for i in range(59):
            t=(i+.4)/59
            angle=SPIRAL*i+u(-.119,.119)
            d=_az(angle);side=Z.cross(d)
            r=(.564-.455*t**3.67)*u(.86,1.075)
            z=.612*t-.295
            arch=.114+.102*(1-t**2)
            curl=u(-.059,.059)
            def point(a):
                return shaft[-1]+d*(.027+r*a)+Z*(.071*t+z*a+arch*sin(math.pi*a*.904))+side*curl*a**2
            stem=[point(j/21) for j in range(22)]
            self.wood(stem,[.0066-.0058*j/21 for j in range(22)],6)
            for j in range(1,56):
                for s in (-1,1):
                    a=.058+(j+s*.242)*.925/56
                    p=point(a)
                    tangent=(point(a+.01)-point(a-.01)).normalized()
                    normal=tangent.cross(side)
                    length=(.062+.064*sin(a*math.pi)**.55)*u(.912,1.107)*(1-.46*a**3)
                    v=length*(side*s+tangent*(.28+.73*a)+normal*u(.13,.54)-Z*(.82-.378*t))
                    w=(tangent-Z*.065)*u(.0037,.0054)
                    color=_tone(self.kind,.31*t+u(.04,.669))
                    self.leaf(p,v,w,color)

    def palm(self):
        u = self.u
        pts = self.trunk(.76, .024, .022, .03, steps=26)
        for i in range(4,26):
            self.wood((pts[i]-.003*Z,pts[i]+.003*Z),(.024,.0255),9)
        for i in range(29):
            t = i/28
            az = SPIRAL*i + u(-.3,.3)
            d, side = _az(az), _az(az+math.pi/2)
            r = (.36-.19*t**4)*u(.86,1.07)
            path = []
            for j in range(18):
                f = j/17
                z = (.5*t-.22)*f + .133*sin(math.pi*f)
                path.append(pts[-1] + r*f*d + z*Z)
            self.wood(path,[.0065-.006*j/17 for j in range(18)])
            for j in range(3,44):
                f = j/44
                idx = int(f*17)
                p = path[idx].lerp(path[idx+1],f*17-idx)
                for sign in (-1,1):
                    length = .092 * (1-f**2.4)*u(.92,1.14)
                    w = (side*sign + d*(.37+.6*f))*length
                    delta = w - length*Z*u(.27,.91)
                    self.leaf(p, delta, d*.0065, _tone(self.kind,.44*t+u(.02,.64)))

    def fan(self):
        # Costapalmate blades: pleated taper, split drooping tips and a fibrous trunk.
        u=self.u
        pts=self.trunk(.712,.026,.022,.031,steps=24)
        for i in range(3,24):
            self.wood((pts[i]-.004*Z,pts[i]+.004*Z),(.025,.0281),10)
        for i in range(58):
            angle=i*SPIRAL+u(-.048,.048)
            a=_az(angle);b=_az(angle+math.pi*.5)
            p=pts[-1]-Z*u(.015,.065)
            self.wood((p,p+a*.041-Z*u(.019,.062)),(.009,.006),4)
        for i in range(36):
            angle=i*SPIRAL+u(-.072,.072)
            d=_az(angle);side=_az(angle+math.pi*.5)
            elev=1.285-1.894*(i/35)+u(-.112,.105)
            direction=d*cos(elev)+Z*sin(elev)
            stem=pts[-1]-Z*.035*(i/36)
            origin=stem+direction*u(.103,.149)
            self.wood((stem,stem.lerp(origin,.5)+Z*.019,origin),(.007,.004,.0027),6)
            radius=u(.147,.191);shade=.78-i*.0139+u(-.174,.147)
            for j in range(34):
                t=1.189*(j-16.5)/17;w=.0346
                length=radius*(1.04-.226*t*t)*u(.87,1.067)
                def point(phi,r,droop=.0):
                    return origin+(direction*cos(phi)+side*sin(phi))*r-Z*droop
                ctr=point(t,length*.686,.009)
                tip=point(t,length,u(.009,.039)+i*.0011)
                left=point(t-w,radius*.612,.012)
                right=point(t+w,radius*.612,.012)
                ix=len(self.points)
                self.points.extend((origin,left,ctr,tip,right))
                self.faces.extend(((ix,ix+1,ix+2),(ix,ix+2,ix+4),(ix+1,ix+3,ix+2),(ix+2,ix+3,ix+4)))
                self.indices.extend((1,1,1,1))
                self.rgb.extend(_tone('fan',shade+u(-.12,.213))*5)

    def shrub(self):
        # Join the elevated fan of twigs to the planting surface. The same
        # prototype and colour samples are shared by all shrubs of this kind.
        self.wood((V((0,0,-.004)),V((0,0,.025)),V((0,0,.062))),(.049,.042,.033),9)
        u = self.u
        for i in range(248):
            f = i/248
            a = SPIRAL*i + u(-.086,.086)
            radius = math.sqrt(1-f**2)*u(.78,.97)
            p = _az(a)*radius + (.07 + .9*f)*Z
            start = p*.67
            base = V((0,0,.04))
            self.wood((base,start,p),(.026,.013,.003),3)
            tone = u(-.13,.43) + f*.52
            for b in range(12):
                aa = a + SPIRAL*b
                loc = p.lerp(start,u(0,.8))
                v = (_az(aa) + u(-.26, 1.1)*Z) * u(.084,.184)
                w = (_az(aa+math.pi/2)+Z*u(-.52,.52))*u(.026,.058)
                self.leaf(loc, v, w, _tone(self.kind,tone+u(-.22,.23)))
            if self.kind == 'flower' and u(0,1)<.43:
                normal = (_az(a)*radius + Z*(.15+f)).normalized()
                tangent = Z.cross(normal).normalized()
                bitangent = normal.cross(tangent)
                c = p + .077*normal
                for b in range(6):
                    aa = tau*b/6
                    v = tangent*cos(aa) + bitangent*sin(aa)
                    self.leaf(c, v*.07 + normal*.025, normal.cross(v)*.038,
                              _tone('pink',u(.14,.9)))
                self.leaf(c, normal*.054, bitangent*.022, _tone('yellow',.65))

    def mesh(self, name, is_bush):
        mesh = bpy.data.meshes.new(name)
        # Preserve the requested dimensions independently of crown asymmetry.
        xy = max(math.hypot(v.x,v.y) for v in self.points) if is_bush else 1
        height = max(v.z for v in self.points)
        mesh.from_pydata([(v.x/xy,v.y/xy,v.z/height) for v in self.points], [], self.faces)
        mesh.materials.append(_material(True))
        mesh.materials.append(_material(False))
        mesh.polygons.foreach_set('material_index', self.indices)
        mesh.polygons.foreach_set('use_smooth',bytes(1-v for v in self.indices))
        tint = mesh.color_attributes.new(name='叶色', type='BYTE_COLOR', domain='POINT')
        tint.data.foreach_set('color_srgb',self.rgb)
        mesh.update()
        return mesh


def _plant(x, y, z, radius, height, kind, is_bush, seed_xy=None, sparse=False):
    if not (height>0 and radius>0):
        raise ValueError('Positive planting dimensions required')
    sx,sy=seed_xy or (x,y)
    rng = random.Random(round(sx*100)*75319 + round(sy*100)*53611 + 11308)
    family = LOW if is_bush else NAMES
    variant = rng.randrange(2 if is_bush else FAMILY[kind])
    label = family[kind]
    name = f'BOT_{label}_{variant+1:02d}'
    from service_detail import TREES
    lawn=kind=='round' and not is_bush and (x,y) in {p[:2] for p in TREES}
    if lawn:
        name='BOT_服务大厅｜低分枝圆冠'
        variant=1
    if sparse:
        assert kind=='green' and not is_bush
        name='BOT_博达楼前樟树_疏冠'
        variant=random.Random(round(-329.128*100)*75319 + round(76.315*100)*53611 + 11308).randrange(FAMILY[kind])
    mesh = bpy.data.meshes.get(name)
    if mesh is None:
        plant = _Plant(430295 + 137*variant + ord(label[0]),kind)
        plant.open_crown=sparse
        if is_bush:
            plant.shrub()
        elif lawn:
            plant.lawn_dome()
        elif kind == 'round':
            plant.round_tree()
        elif kind == 'shaped':
            plant.shaped()
        elif kind == 'willow':
            plant.willow()
        elif kind == 'courtPine':
            plant.high_pine()
        elif kind == 'leafless':
            plant.leafless()
        elif kind == 'boulevard':
            plant.avenue_leader()
        elif kind in ('grove','avenue'):
            plant.avenue()
        elif kind == 'gymPalm':
            plant.gym_palm()
        elif kind == 'palm':
            plant.palm()
        elif kind == 'fan':
            plant.fan()
        elif kind == 'pine':
            plant.conifer()
        else:
            plant.broadleaf()
        mesh = plant.mesh(name,is_bush)
        if sparse:
            mesh['修整前叶片数']=plant.blades
            mesh['修整后叶片数']=plant.indices.count(1)//2
            mesh['枝叶依据']='校方全景 54 与博达楼前坪。透光度按窗前枝隙估计。'
    col_name = 'COL_植被_灌木' if is_bush else 'COL_植被_乔木'
    col = bpy.data.collections.get(col_name)
    if col is None:
        col = bpy.data.collections.new(col_name)
        bpy.context.scene.collection.children.link(col)
    obj = bpy.data.objects.new(f'SM_{label}_{x:.1f}_{y:.1f}',mesh)
    obj.location = (x,y,z)
    obj.rotation_euler[2] = rng.random()*tau
    s = radius if is_bush else radius*rng.uniform(.87,1.066)
    obj.scale = (s,s,height)
    if kind=='round' and not is_bush and -334<x<-312 and 79<y<86:
        obj.scale.x*=.916;obj.scale.y*=.918
        obj['树冠']='博达楼前坪，按 54_r 可见窗格和树隙调整冠幅。'
    col.objects.link(obj)
    return obj


def tree(x, y, h, kind='green', z=0, *, seed_xy=None, sparse=False):
    """A linked tree of height h in metres. Kinds: green, gold, pine, palm."""
    return _plant(x,y,z,h,h,kind,False,seed_xy,sparse)


def bush(x, y, r, h, z=0, kind='green'):
    """A linked shrub of radius r and height h. Kinds: green, red, flower."""
    return _plant(x,y,z,r,h,kind,True)
