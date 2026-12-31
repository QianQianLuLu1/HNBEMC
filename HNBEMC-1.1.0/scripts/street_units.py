"""Linked, editable outdoor furniture in the local frame of each mounting.
Coordinates are interpreted from the model, not observations of the site.
"""
from math import sin,cos,pi,tau,acos
from collections import Counter
from kit import B,addmat,box,cyl,geo,group,flush,collection,label
from site_sections import AVENUE_LAMPS,AVENUE_ARM,AVENUE_BALL,lamp_station

COL='沿路设施｜灯具、座椅与标牌'
PREFIX='沿路设施｜'
TYPES=('五球环灯','庭院灯','高杆灯','分类桶','长椅','公告栏立柱','方向牌立柱')

def stepped(sections,materials):
    """Closed horizontal rectangle profiles, from base to cap."""
    v=[(x*a/2,y*b/2,z)for z,a,b in sections for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(3,2,1,0)]
    for j in range(len(sections)-1):
        for i in range(4):
            a=4*j+i;b=4*j+(i+1)%4
            faces.append((a,b,b+4,a+4))
    end=len(v)-4
    geo(v,faces+[tuple(range(end,end+4))],materials[0])
    for i,m in enumerate(materials):
        B.indices[-(len(materials)-i)*4-1:-(len(materials)-i-1)*4-1]=[B.mats.setdefault(m,len(B.mats))]*4
    B.indices[-1]=B.mats.setdefault(materials[-1],len(B.mats))

def turned(x,y,rings,metal,n=16,cap=None):
    """Closed surface of revolution. Each ring sets the following course.
    A pole at the zenith uses triangles with a single shared tip.
    """
    ring=[(z,r,m[0] if m else metal)for z,r,*m in rings]
    v=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z)for z,r,m in ring for i in range(n)]
    faces=[tuple(range(n-1,-1,-1))];slots=[metal];smooth=[]
    for j,((z,r,m),(h,s,_)) in enumerate(zip(ring,ring[1:])):
        assert z<h or (z==h and r!=s)
        for i in range(n):
            a=n*j+i;b=n*j+(i+1)%n
            if h>z:smooth.append(len(faces))
            faces.append((a,b,b+n,a+n));slots.append(m)
    p=len(v)-n
    if cap is not None:
        v.append((x,y,cap))
        for i in range(n):
            smooth.append(len(faces))
            faces.append((p+i,p+(i+1)%n,len(v)-1))
            slots.append(ring[-1][2])
    else:
        faces.append(tuple(range(p,p+n)));slots.append(ring[-1][2])
    start=len(B.faces)
    geo(v,faces,metal)
    B.indices[start:]=[B.mats.setdefault(m,len(B.mats))for m in slots]
    B.smooth.extend(start+j for j in smooth)

def housing(x,y,z,r,angle,metal,opal,ring):
    # The lampshade and the brass socket share the rim of the opening.
    # The hoop wraps around the glass and ends on the support block.
    scale=r/AVENUE_BALL
    floor=z-.195*scale
    mat='brushed'
    rings=[(floor,.048*scale),(floor+.009*scale,.047*scale), (z-1.036*r,.061*scale,mat),
           (z-.978*r,.071*scale,mat),(z-.921*r,.071*scale,mat)]
    a=acos(.88)
    # Only the sixteen near-field posts use the finer profile. Fit the
    # retaining collar and the glass to one continuous turned surface.
    n,bands=(40,18) if ring else (20,10)
    if ring:
        rings[-1:]=[(z-.948*r,.071*scale,mat),(z-.936*r,.073*scale,metal),
                    (z-.91*r,.073*scale,metal),(z-.898*r,.071*scale,mat)]
    for i in range(bands):
        t=a+(pi-a)*i/bands
        rings.append((z-r*cos(t),r*sin(t),opal))
    turned(x,y,rings,metal,n,z+r)
    if not ring:return
    # Side guard with round section and two coplanar bearing cuts.
    u,v=cos(angle),sin(angle)
    rows=56;m=10
    start=.439
    pts=[];fs=[]
    for k in range(rows+1):
        alpha=start+(tau-2*start)*k/rows
        for t in range(m):
            beta=tau*t/m
            rho=(.207+.0107*cos(beta))*scale
            ox=rho*sin(alpha)
            oy=.0107*sin(beta)*scale
            h=floor if k in (0,rows)else z-rho*cos(alpha)
            pts.append((x+u*ox-v*oy,y+v*ox+u*oy,h))
    for i in range(rows):
        for j in range(m):
            l=i*m+j;b=i*m+(j+1)%m
            fs.append((l,b,b+m,l+m))
    fs.extend((tuple(reversed(range(m))),tuple(range(rows*m,rows*m+m))))
    geo(pts,fs,metal,m*rows)

def cluster(tall,north,classic=False):
    """Four side globes and a central globe with a common bearing plate."""
    metal='metal' if classic else 'avenueChrome'
    shade='frost' if classic else 'avenueOpal'
    z0=0. if classic else .083
    top=(3.98 if tall else 3.289)-z0
    arm=.38 if classic else AVENUE_ARM
    ball=.157 if classic else AVENUE_BALL
    offset=.54 if classic else .49
    z=top-offset
    plate=.21 if classic else .162-z0
    w,d=(.43,.43) if classic else (.407,.409)
    high='steel' if classic else '#69665F'
    stepped([(0.,w,d),(plate-.033,w,d),(plate-.028,w-.006,d-.003),
             (plate-.028,.393,.402),(plate,.393,.402)],[high,high,high,metal])
    for s in (-1,1):
        for t in (-1,1):
            cyl(s*.153,t*.153,plate+.006,.022,.012,'brushed',12)
            cyl(s*.153,t*.153,plate+.021,.016,.018,metal,6)
    band='brushed'
    foot=z-.195*ball/AVENUE_BALL
    head=top-.195*ball/AVENUE_BALL
    y=plate
    turned(0,0,[(y,.105),(y+.017,.105),(y+.036,.083),(y+.577,.079,band),
                (y+.589,.087,band),(y+.619,.087,band),(y+.651,.054),
                (foot-.158,.041,band),(foot-.146,.056,band),(foot-.123,.056,band),
                (foot-.109,.044),(foot-.064,.044)],metal,20)
    # Closed cross-arm plate, continuous through the post axis. The support
    # dishes for each guard fit completely onto the plate without overlap.
    def pad(x,y,z,a,axial=False):
        length=(.229 if not classic else .166)
        box(x,y,z-.013,length,.112,.026,metal,a)
        if axial:
            turned(x,y,[(foot,.043),(head-.059,.04),(head-.026,.054)],metal,16)
    w=.033
    from kit import slab
    # Carry the arm to the centre line of each pad using a lower bearing.
    def rotate(a,b,c,s):return (a*c-b*s,a*s+b*c)
    path=[rotate(a,b,c,s) for c,s in ((1,0),(0,1),(-1,0),(0,-1)) for a,b in
        ((arm+.031,w),(w,w),(w,arm+.031))]
    slab(path,foot-.064,foot-.026,metal)
    for i in range(4):
        a=i*pi/2;x=arm*cos(a);y=arm*sin(a)
        pad(x,y,foot,a)
        housing(x,y,z,ball,a,metal,shade,not classic)
    box(0,0,foot-.013,.101,.101,.026,metal)
    angle=pi/2 if north else -.094
    pad(0,0,head,angle,True)
    housing(0,0,top,ball,angle,metal,shade,not classic)

def tall_light():
    # The lower sleeve and tapered shaft were previously two volumes
    # enclosing one another. They now form a single closed skin.
    turned(0.,0.,[(0.,.19),(.086,.19),(.118,.152),(1.129,.152),(1.164,.121),
                   (1.181,.121,'silver'),(7.824,.077,'silver')],'metal',16)
    # Oblique bracket, the lower end seats on the cap without poking
    # through the pole. The housing has a central frosted diffuser.
    q=[(-.059,7.824),(.059,7.824),(1.568,8.748),(1.354,8.748)]
    pts=[(x,y,z)for y in (-.044,.044) for x,z in q]
    faces=[(0,1,2,3),(7,6,5,4)]
    for j in range(4):
        k=(j+1)%4;faces.append((j,j+4,k+4,k))
    geo(pts,faces,'silver')
    box(1.617,0,8.81,1.112,.361,.124,'metal')
    box(1.872,0,8.724,.524,.325,.048,'frost')

def seat():
    """Four feet, cross rails, timber laths and two steel standards."""
    for x in (-.73,.73):
        for y in (-.17,.17):
            box(x,y,.192,.1,.075,.384,'steel')
        box(x,.027,.414,.115,.628,.06,'metal')
        box(x,.308,.718,.061,.049,.548,'metal')
    for j in range(6):
        box(0,-.237+j*.095,.473,2.,.085,.058,'wood')
    for j in range(3):
        box(0,.2505,.630+j*.136,2.,.066,.112,'wood')
    for x in (-.73,.73):
        for j in range(3):
            # Fasteners in front of the battens. Two-tone slats are
            # separate boards so the brackets remain accessible.
            from kit import beam
            h=.630+j*.136
            beam((x,.2175,h),(x,.211,h),.011,'brushed',10)

def bins():
    from kit import bar
    for dx in (-.48,0.,.48):
        box(dx,0,.47,.046,.51,.94,'silver')
    for dx,col in ((-.24,'#335D85'),(.24,'#38674E')):
        box(dx,0,.045,.434,.47,.064,'metal')
        box(dx,0,.4085,.426,.461,.663,'metal')
        box(dx,0,.788,.429,.478,.096,col)
        box(dx,0,.887,.414,.25,.102,'dark')
        for side in (-1,1):
            box(dx,side*.236,.471,.356,.011,.286,col)
            box(dx,side*.2445,.398,.223,.006,.019,'white')
            for i in range(3):
                t=i*tau/3
                def p(theta):return dx+.069*sin(theta),side*.2475,.51+.069*cos(theta)
                bar(p(t+.091),p(t+tau/3-.091),.012,.01,'cream')
    box(0.,0.,.98,1.04,.6,.08,'silver')

def notice(small):
    if small:
        for sign in (-1,1):
            x=sign*1.365
            box(x,0,.0415,.16,.21,.083,'red')
            box(x,0,.147,.157,.162,.128,'brushed')
            turned(x,0,[(.211,.056),(.721,.056,'brushed'),(.743,.046,'brushed'),
                        (2.655,.046,'brushed')],'steel',12)
        box(0,0,1.923,2.638,.08,1.138,'brushed')
        box(0,.045,1.923,2.566,.01,1.076,'#B7C3CF')
        for sign in (-1,1):
            box(.644*sign,.055,1.958,1.118,.01,.835,'#D8D8D2')
            box(.644*sign,.063,2.31,1.109,.006,.067,'#829DA3')
        box(0,.069,1.925,.033,.039,1.112,'steel')
        box(0,0,2.687,3.056,.411,.064,'brushed')
    else:
        # The display fits between the posts. The roof rests on both caps.
        for x in (-2.5,2.5):box(x,0,1.325,.16,.21,2.65,'red')
        box(0,.01,1.81,4.84,.324,1.67,'red')
        box(0,-.163,1.8,4.68,.022,1.46,'cream')
        box(0,0,2.72,5.94,.86,.14,'brick')
        for i in range(4):
            c=1.154*(i-1.5)
            box(c,-.187,2.29,1.06,.026,.22,'#A33523')
            box(c-.309,-.189,1.95,.428,.03,.403,'#7B939B')
            for j in range(11):box(c+.237*(j<5),-.189,2.14-j*.089,.52 if j<5 else 1.06,.03,.017,'metal')

def signpost():
    box(0,0,1.615,.13,.13,3.23,'steel')
    for i in range(3):
        box(0,-.1025,3.07-i*.45,2.09,.075,.412,'#294B43')

def layout():
    """Anchor, finished surface level, variant and optional half turn.
    Keep the order within each class stable for GIS IDs and comparisons.
    """
    for x in AVENUE_LAMPS:
        for sign in (-1,1):
            p=lamp_station(x,sign)
            yield TYPES[0],*p,.083,'标准北' if sign>0 else '标准南',0.
    for x in range(-343,-275,18):
        for s in (1,-1):
            a,b=(-348.47,69.425) if x==-325 and s==1 else (x,63.5+s*5.53)
            if (x,s)==(-289,-1):b=57.936
            yield TYPES[0],a,b,.083,'西段北' if s>0 else '西段南',0.
    # Courtyard lights. Some sit on the green median and others on the
    # walk. Shift only across a local joint where support was discontinuous.
    for x,y in [(-124,68.808),(-105,68.416),(-86,67.916),(-67,67.752)]:
        yield TYPES[1],x,y,.095,'常规',0.
    west={-108:(-279.87,-108),-28:(-279.93,-28),-92:(-280.52,-92.45),
          -76:(-280.02,-76.966),-60:(-280.27,-60),-44:(-280.27,-44),-12:(-279.68,-16.13)}
    for y in range(-124,41,16):
        if y not in (-124,4,20):yield TYPES[1],*west.get(y,(-279.5,y)),.029,'常规',0.
        if y<=-100 or y>5:yield TYPES[1],-174.6,y,.029 if y<0 else 0.,'常规',0.
        if y<0:
            x,b={-124:(-25.32,-124.06),-28:(-25.535,-28)}.get(y,(-25.45,y))
            yield TYPES[1],x,b,0. if y in (-108,-28,-12)else .029,'常规',0.
    for x in range(73,267,22):
        xx={139:140.4,161:165.4,205:196.92,249:243.86}.get(x,x)
        y={95:20.234,161:20.431,183:20.415,205:20.468,227:20.465,249:20.461}.get(x,20.5)
        yield TYPES[1],xx,y,.029 if x==73 else 0.,'常规',0.
        yield TYPES[1],x,{205:105.16,227:104.913}.get(x,105.),.029 if x in (73,95,117,227,249)else 0.,'常规',0.
    for y in range(-112,212,23):
        if 21<y<109:continue
        x=332-(y-62)*.302+(.063 if y==164 else 0.)
        yield TYPES[2],x,y,.029 if y==3 or y>=164 else -.025,'常规',0.
    for i,x in enumerate(AVENUE_LAMPS[:2]):
        for sign in (1,-1):
            p=(x-3.262,lamp_station(x,sign)[1]+sign*.613)
            if i==0 and sign==1:p=(-269.075,69.254)
            yield TYPES[3],*p,.029 if i==0 else .083,'双格',0.
    for x,y in [(-339.8,71.43),(-348.91,71.54),(-316.568,71.887),(-285.8,71.43)]:
        yield TYPES[3],x,y,.083,'双格',0.
    yield TYPES[3],-155.371,78.435,.0905,'双格',0.
    for x in AVENUE_LAMPS[1:]:
        yield TYPES[4],x+1.643,lamp_station(x,1)[1]+2.541,.083,'木面',0.
    for x in range(-343,-275,18):
        for s in (1,-1):
            u,y=x+1.6,63.5+s*8.18
            if x==-325:u,y=(-347.13,71.66) if s==1 else (-323.57,55.863)
            if x==-289 and s==1:y=71.54
            yield TYPES[4],u,y,.083,'木面',0. if s==1 else pi
    yield TYPES[5],-314.86,55.943,.083,'橱窗',0.
    for x in (-197,-246):yield TYPES[5],x,73.94,0.,'红柱',0.
    for x in (-312.15,-208.122):yield TYPES[6],x,69.24,.083,'立杆',0.

def opal_glass():
    """Daytime milk-glass globe. No emissive surface or hidden lamp."""
    from kit import linear
    m=addmat('avenueOpal','#F1F2ED',.364)
    t=m.node_tree
    sh=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    sh.inputs['Coat Weight'].default_value=.109
    sh.inputs['Coat Roughness'].default_value=.212
    sh.inputs['IOR'].default_value=1.489
    sh.inputs['Specular IOR Level'].default_value=.324
    diffuse=t.nodes.new('ShaderNodeBsdfTranslucent')
    diffuse.label='乳白玻璃 · 背面漫透射'
    diffuse.inputs['Color'].default_value=linear('#F7F6EF')
    mix=t.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.188
    mix.label='玻璃罩 · 日间熄灯'
    diffuse.location=(-90,-589)
    mix.location=(340,296)
    out.location=(589,302)
    t.links.new(sh.outputs[0],mix.inputs[1])
    t.links.new(diffuse.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],out.inputs['Surface'])
    m['参照']='修业大道近景可见的浅色球罩和金属护圈。材质、透光率和压圈截面均为估计。'
    return m

def build():
    import bpy
    opal_glass()
    addmat('avenueChrome','#B7B3A6',.229,.874)
    masters={}
    count=Counter()
    flush()
    for k,x,y,h,variant,angle in layout():
        count[k]+=1
        name=PREFIX+k+'_%02d'%count[k]
        key=k,variant
        if key not in masters:
            group(PREFIX+k+'_'+variant,COL)
            if k==TYPES[0]:cluster(variant.startswith('西段'),variant.endswith('北'))
            elif k==TYPES[1]:cluster(True,True,True)
            elif k==TYPES[2]:tall_light()
            elif k==TYPES[3]:bins()
            elif k==TYPES[4]:seat()
            elif k==TYPES[5]:notice(variant=='橱窗')
            else:signpost()
            ob=flush(origin=(0.,0.,0.))
            masters[key]=ob.data
        else:
            ob=bpy.data.objects.new('SM_'+name,masters[key])
            collection(COL).objects.link(ob)
        ob.name='SM_'+name
        ob.location=(x,y,h)
        ob.rotation_euler.z=angle
        ob['设施分组']=k
        ob['定位说明']='按既有街景和铺装估排，底面为局部 Z 零点。单件改形前先将网格设为单用户。'
        if k==TYPES[6]:
            for j,txt in enumerate(['图书馆  →','体育中心  →','←  西门']):
                t=label(txt,0,-.148,3.08-j*.45,.232,'white',0,.006)
                t.parent=ob
    assert [count[k]for k in TYPES]==[16,42,11,9,11,3,2] and len(masters)==11
    print('STREET UNITS',dict(count),len(masters),flush=True)
