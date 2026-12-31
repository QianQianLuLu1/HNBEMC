"""Near-field detail of the east entrance roundel, modelled in metres."""
from kit import *
from random import Random
from finishes import plain,reset,noise,ramp,times,bump
from forecourt import arc_block
from site_sections import BED_RADII,GATE_LIGHTS

def topiary():
    """Shared clipped crowns along the gate approaches, with exposed forked stems."""
    from site_sections import GATE_TRIM
    from mathutils import Matrix
    name='COL_植被_灌木'
    def model(variant):
        group('东门｜整形灌木母株 '+str(variant),name,{'依据':'东门广场近照。冠形与间距按近照估算，画外依可见株距延伸。'})
        rng=Random(3602+variant)
        u=rng.uniform
        up=Vector((0,0,1))
        bark='#685034'
        cyl(0,0,.32,.047,.64,bark,12,.032)
        for i in range(7):
            a=tau*(i+u(-.26,.26))/7
            d=Vector((cos(a),sin(a),0))
            joint=d*.13+up*u(.508,.644)
            beam(up*u(.367,.481),joint,.019,bark)
            beam(joint,d*.322+up*u(.736,.875),.012,bark)
        # The shell flares below a shallow dome. Fold individual leaves
        # around the same profile so the cut edge reads at shallow angles.
        profile=((.077,.619),(.222,.642),(.363,.691),(.487,.824),(.584,.979),
                 (.568,1.066),(.485,1.129),(.297,1.172),(.113,1.193))
        n=36
        verts=[];faces=[]
        palette=('#1C3615','#284617','#33501C','#405F1C','#59791C','#6C8827','#8D9828')
        leaves={m:([],[]) for m in palette}
        for j,(r,z) in enumerate(profile):
            for i in range(n):
                a=tau*i/n
                f=r+.009*sin(5*a+variant)+.007*sin(9*a-.6*j)
                verts.append((f*cos(a),f*sin(a),z+u(-.011,.011)))
                if not j:continue
                k=i+(j-1)*n;l=(i+1)%n+(j-1)*n
                faces.append((k,l,l+n,k+n))
            if not j:continue
            r0,z0=profile[j-1]
            for _ in range(round(pi*(r+r0)*hypot(r-r0,z-z0)*790)):
                t=rng.random();a=u(0,tau)
                outward=Vector((cos(a),sin(a),0))
                side=up.cross(outward)
                normal=(outward*(z-z0)+up*(r0-r)).normalized()
                p=outward*(r0+t*(r-r0))+up*(z0+t*(z-z0))+normal*u(-.006,.022)
                for k in range(3):
                    angle=u(0,tau)
                    tangent=side*cos(angle)+normal.cross(side)*sin(angle)
                    tip=p+(normal*u(.34,1.136)+tangent)*u(.029,.061)
                    w=normal.cross(tangent)*u(.011,.021)
                    mid=p.lerp(tip,.56)
                    tint=round(u(-1.65,1.79)+2.4+normal.z*1.61+.5*sin(a*5))
                    v,f=leaves[palette[min(6,max(0,tint))]]
                    b=len(v)
                    v.extend((p,mid-w,tip,mid+w,mid+normal*.006))
                    f.extend(((b,b+1,b+2,b+4),(b,b+4,b+2,b+3)))
        e=len(verts)
        geo(verts,faces+[tuple(reversed(range(n))),tuple(range(e-n,e))],'privetCore',len(faces))
        for key,(vs,fs) in leaves.items():
            if fs:geo(vs,fs,key)
        o=flush()
        # Align the linked mesh origins with the actual trunk centres.
        o.data.transform(Matrix.Translation(o.location))
        return o
    sources=[model(i)for i in range(2)]
    u=Random(7213).uniform
    for i,xyz in enumerate(GATE_TRIM):
        ob=sources[i%2]
        if i>=2:
            ob=ob.copy()
            collection(name).objects.link(ob)
        ob.name='SM_东门整形灌木_%02d'%(i+1)
        ob.location=xyz;ob.rotation_euler.z=u(-pi,pi)
        ob.scale=(u(.946,1.034),u(.926,1.034),u(.948,1.054))

def stone():
    # White feldspar, darker mica flecks and broken veins on the dressed face.
    m,n,sh,link,geom=reset('gateGranite','#B7B1A4',.73)
    vec=geom.outputs['Position']
    wide=noise(n,link,vec,-1263,461,1.77,5.71,1.51)
    small=noise(n,link,vec,-1263,168,13.64,4.63,.79)
    sand=noise(n,link,vec,-1263,-123,91,2.41,.24)
    grain=ramp(n,link,wide,-921,503,'#494837','#FFFEF3',.401,.561)
    mid=ramp(n,link,small,-878,193,.247,1.57,.366,.54)
    fleck=ramp(n,link,sand,-875,-106,.118,1.61,.397,.58)
    a=times(n,link,-569,467,grain,mid,.91)
    # Quartz seams in the granite run oblique to the inscription.
    strata=n('VectorMath',-1482,895);strata.operation='MULTIPLY'
    strata.inputs[1].default_value=(2.52,1.36,1.974)
    link(vec,strata.inputs[0])
    trace=n('TexVoronoi',-1188,946);trace.feature='DISTANCE_TO_EDGE'
    trace.inputs['Scale'].default_value=1.161
    warp=n('VectorMath',-1321,1187);warp.operation='ADD'
    link(strata.outputs[0],warp.inputs[0]);link(wide,warp.inputs[1])
    link(warp.outputs[0],trace.inputs[0])
    seam=ramp(n,link,trace.outputs['Distance'],-866,934,1.,0.,.009,.056)
    mix=n('MixRGB',-38,622)
    link(seam,mix.inputs[0]);link(times(n,link,-245,253,a,fleck,.88),mix.inputs[1])
    mix.inputs[2].default_value=linear('#E6E3D9')
    # Broken mica clusters on the oblique quartz seams and irregular
    # pale inclusions. The dark flecks are cut by larger veins.
    vein=noise(n,link,warp.outputs[0],-995,1458,6.67,3.9,.374)
    talc=ramp(n,link,vein,-687,1403,.18,1.224,.371,.51)
    grains=times(n,link,140,640,mix.outputs[0],talc,.96)
    link(grains,sh.inputs['Base Color'])
    b=bump(n,link,sh,small,.048,.65)
    point=n('Bump',-276,-157);point.inputs['Distance'].default_value=.0063
    point.inputs['Strength'].default_value=.446
    link(sand,point.inputs['Height']);link(point.outputs[0],b.inputs['Normal'])
    link(ramp(n,link,small,-493,-444,.49,.943),sh.inputs['Roughness'])
    plain('roundelTurf','#44681A','#989C2D',.91,72,.029,.89)
    plain('privetCore','#2A4115','#527323',4.37,33,.054,.87)
    addmat('gateCharacters','#CE261C',.382,.062)

def hedging(cx,cy):
    # Generate a nursery section with real foliage on the crown and four faces.
    # The other sections share this editable mesh and use different world-space shading.
    rng=Random(401);u=rng.uniform
    col='东门｜花境与绿篱'
    group('东门｜修剪小叶女贞 01',col)
    r0,r1=BED_RADII
    a,b=r0+.29,r1-.315
    arc_block(0,0,-.232,.232,a+.048,b-.041,1.209,1.383,'privetCore',46)
    arc_block(0,0,-.226,.226,a+.118,b-.123,1.372,1.438,'privetCore',46)
    for k in range(128):
        t=u(-.223,.223);r=u(a+.14,b-.14)
        cyl(r*cos(t),r*sin(t),1.18,.0134,.194,'#544626',5,.009)
    palette=('#284713','#355815','#3A611A','#567821','#476919','#79942B','#607F1F')
    groups={key:([],[]) for key in palette}
    for i in range(7300):
        t=u(-.235,.235)
        r=u(a,b);z=u(1.222,1.392)
        out=Vector((cos(t),sin(t),0))
        if i<3650:
            z=1.376+.067*max(0,min(1,(r-a)/.123,(b-r)/.123,(.235-abs(t))/.017))
            out=Vector((0,0,1))
        elif i<6120:
            if i%2:r=b-.034
            else:r=a+.032;out*=-1
        else:
            t=.231 if i%2 else -.231
            out=Vector((-sin(t),cos(t),0))*(1 if i%2 else -1)
        p=Vector((r*cos(t),r*sin(t),z))+out*u(-.022,.024)
        phi=u(0,tau)
        for j in range(3):
            v=phi+j*2.094
            tip=(Vector((cos(v),sin(v),u(-.47,1.16)))+.84*out)*u(.027,.055)
            wing=Vector((-sin(v),cos(v),u(-.46,.46)))*u(.0091,.023)
            tone=round(u(0,4.8)+1.1*(i<3650))
            verts,faces=groups[palette[tone]]
            k=len(verts)
            crest=p+tip*.531+out*.005
            verts.extend((p,p+tip*.41-wing,p+tip,p+tip*.46+wing,crest))
            faces.extend(((k,k+1,k+2,k+4),(k,k+4,k+2,k+3)))
    for mat,(verts,faces) in groups.items():geo(verts,faces,mat)
    source=flush()
    for i in range(8):
        obj=source if not i else source.copy()
        if i:collection(col).objects.link(obj)
        obj.name=f'SM_东门｜修剪小叶女贞 {i+1:02d}'
        phi=(i+.5)*tau/8
        # Use the same pivot for all arcs, even after editing their radius.
        if i==0:offset=source.location.copy()
        obj.rotation_euler.z=phi
        obj.location=(cx+offset.x*cos(phi)-offset.y*sin(phi),cy+offset.x*sin(phi)+offset.y*cos(phi),offset.z)

def verge(cx,cy):
    rng=Random(1911);u=rng.uniform
    col='东门｜花境与绿篱'
    group('东门｜草坪与秋草',col)
    shades=('#47631A','#667D21','#87922A','#838E26','#99A24A','#BCAB5D')
    groups={k:([],[])for k in shades}
    for j in range(40100):
        theta=u(0,tau);r=sqrt(rng.random())*(BED_RADII[0]+.074)
        dx,dy=r*cos(theta),r*sin(theta)
        if abs(dx)<1.19 and abs(dy)<6.15:continue
        x=cx+dx;y=cy+dy
        dry=(sin(x*3.5)+cos(y*4)+sin(x*2.1-y))*.273
        phi=u(0,tau)
        for i in range(3):
            c=phi+i*2.094
            height=u(.016,.056);s=u(.006,.013);d=u(.011,.057)
            a=cos(c);b=sin(c)
            verts,faces=groups[shades[max(0,min(5,int(2.34+dry+u(-1.89,2.15))))]]
            n=len(verts)
            verts.extend(((x+s*b,y-s*a,.865),(x+d*a,y+d*b,.865+height),(x-s*b,y+s*a,.865)))
            faces.append((n,n+1,n+2))
    for mat,(v,f) in groups.items():geo(v,f,mat)
    group('东门｜沿石花境、陶盆与投光灯',col)
    for j in range(77):
        y=cy+(j-38)*.165
        x=cx+1.37+u(-.035,.039)
        h=u(.121,.258)
        cyl(x,y,.924,.061,.123,'#B6713C',11,.084)
        cyl(x,y,.977,.088,.026,'#C98E50',11)
        cyl(x,y,.992,.076,.007,'soil',11)
        for k in range(38):
            a=tau*k*.382
            r=u(.074,.18);c=cos(a);s=sin(a)
            p=Vector((x,y,.99));t=Vector((r*c,r*s,h*u(.43,.97)))
            v=Vector((-s,c,u(-.462,.466)))*u(.014,.035)
            face([p,p+t*.63-v,p+t,p+t*.5+v],rng.choice(['#375618','#567625','#84A12E','#314B13']))
        for k in range(3 if j%4 else 1):
            a=u(0,tau)
            xx=x+.062*cos(a);yy=y+.067*sin(a)
            zz=.989+h*u(.81,1.174)
            beam((x,y,.986),(xx,yy,zz),.0026,'#587426',4)
            mat=rng.choice(['#EF8429','#D34415','#DDB629','#EAD579'])
            for t in range(6):
                b=t*pi/3
                p=Vector((xx,yy,zz))
                end=Vector((cos(b),sin(b),u(.17,.78)))*.031
                v=Vector((-sin(b),cos(b),0))*.013
                face([p,p+end*.66-v,p+end,p+end*.66+v],mat)
            sphere(xx,yy,zz+.008,.011,.011,.008,'#DE9F1C',6)
    for x,y in GATE_LIGHTS:
        cyl(x,y,.91,.104,.094,'#7A7765',16)
        box(x,y,.977,.179,.22,.072,'#716F63')
        box(x-.068,y,1.013,.036,.178,.057,'frost')
        for s in (-1,1):
            box(x,y+s*.128,.975,.115,.023,.101,'metal')
            beam((x,y+s*.133,.972),(x,y+s*.157,.972),.022,'silver',6)
        for j in range(5):
            box(x+.088,y+.034*(j-2),.989,.057,.011,.063,'#62584B')
    flush()
