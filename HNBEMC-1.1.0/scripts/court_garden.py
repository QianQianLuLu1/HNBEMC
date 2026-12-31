"""Details at the north of Zhimei. Geometry in world metres, after the hall warp."""
from kit import *
from random import Random
from plaza_stations import BAMBOO_EDGE,BAMBOO_ORIGIN,WEST_EDGE,EAST_PATCH,WEST_PATCH,GRATES
from finishes import plain,reset,noise,bump,ramp,times
from ornamental import hedge

def concrete():
    # Continuous broom finish, aggregate, water staining, faint tooling lines.
    m,n,sh,link,g=reset('oldCourt','#A79D8D',.811)
    p=g.outputs['Position']
    clouds=noise(n,link,p,-1200,562,.423,6.3,.35)
    etch=noise(n,link,p,-1200,181,4.9,4.7,.146)
    grit=noise(n,link,p,-1200,-161,114.,2.8,.056)
    base=ramp(n,link,clouds,-874,563,'#766A5D','#D9CEB9',.303,.729)
    stain=ramp(n,link,etch,-873,196,.391,1.391,.287,.686)
    sand=ramp(n,link,grit,-876,-162,.385,1.391,.249,.703)
    col=times(n,link,-571,555,base,stain,.764)
    # Broad, curved broom and wear marks below 30_b. Vary their strength
    # across the aggregate while keeping the bands in campus coordinates.
    r=n('VectorMath',-1274,1002);r.operation='DISTANCE'
    link(p,r.inputs[0]);r.inputs[1].default_value=(7.33,32.16,.06)
    a=n('Math',-1066,1082);a.operation='MULTIPLY'
    link(r.outputs['Value'],a.inputs[0]);a.inputs[1].default_value=17.4
    b=n('Math',-873,1082);b.operation='SINE';link(a.outputs[0],b.inputs[0])
    mask=n('Math',-1066,863);mask.operation='SUBTRACT'
    link(r.outputs['Value'],mask.inputs[0]);mask.inputs[1].default_value=6.623
    d=n('Math',-873,868);d.operation='ABSOLUTE';link(mask.outputs[0],d.inputs[0])
    amp=ramp(n,link,d.outputs[0],-658,919,.96,0.,.486,2.148)
    stripe=ramp(n,link,b.outputs[0],-678,1214,.792,1.175,.063,.901)
    sweep=n('MixRGB',-328,1032);sweep.blend_type='MULTIPLY'
    link(amp,sweep.inputs[0]);link(col,sweep.inputs[1]);link(stripe,sweep.inputs[2])
    grit2=noise(n,link,p,-1212,-859,37.6,2.9,.311)
    chip=ramp(n,link,grit2,-856,-863,.258,1.373,.234,.648)
    fine=times(n,link,-394,-120,chip,sand,.742)
    link(times(n,link,32,551,sweep.outputs[0],fine,.791),sh.inputs['Base Color'])
    link(ramp(n,link,etch,-275,211,.547,.895),sh.inputs['Roughness'])
    wave=n('TexWave',-664,-522);wave.wave_type='BANDS';wave.bands_direction='Y'
    link(p,wave.inputs['Vector'])
    for k,v in [('Scale',18.6),('Distortion',2.69),('Detail',2.46),('Detail Scale',1.022)]:
        wave.inputs[k].default_value=v
    striae=n('Bump',-197,-508)
    striae.inputs['Distance'].default_value=.00113;striae.inputs['Strength'].default_value=.446
    link(wave.outputs['Fac'],striae.inputs['Height'])
    b=bump(n,link,sh,grit,.0057,.391)
    link(striae.outputs[0],b.inputs['Normal'])

def drain(corners):
    # 30_f resolves three columns of seven slots in the near grate. Project
    # the same pattern into the smaller foreshortened far quadrilateral.
    a,b,c,d=(Vector(q) for q in corners)
    def p(s,t):return a.lerp(b,s).lerp(d.lerp(c,s),t)[:]
    cavity=addmat('drainCavity','#0C110E',1.)
    cavity.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.004
    # The concrete itself has a matching cutout. Leave a dark shallow well
    # above the subgrade. No underground run is inferred.
    slab(corners,.041,.045,'drainCavity')
    inner=[p(s,t)for s,t in ((.026,.037),(.974,.037),(.974,.963),(.026,.963))]
    slab(corners,.044,.0623,'drainSteel',[inner])
    slots=[]
    for j in range(7):
        v=.108+j*.13066
        for i in range(3):
            u=.194+.306*i
            slots.append([p(u+s,v+t)for s,t in ((-.119,-.038),(.119,-.038),
                    (.127,-.028),(.127,.028),(.119,.038),(-.119,.038),(-.127,.028),(-.127,-.028))])
    slab(corners,.0623,.069,'drainSteel',slots)
    for s in (.037,.963):
        for t in (.057,.943):
            x,y=p(s,t)
            cyl(x,y,.070,.009,.006,'brushed',8)
            cyl(x,y,.073,.004,.001,'metal',6)

def bamboo():
    group('致美楼｜北广场竹丛与抽枝','景观',{'依据':'30_f 下部可见密集分根。冠顶超出照片，枝高推估。'})
    r=Random(303000);u=r.uniform
    root=Vector(BAMBOO_ORIGIN);up=Vector((0,0,1))
    stem=('#62723F','#777342','#526238','#566238','#808855')
    greens=('#536C2C','#365519','#6D8431','#648231','#334A22','#729135')
    for i in range(46):
        a=i*2.39996323
        rad=(.054+.934*sqrt(i/46))*u(.846,1.179)
        h=u(5.038,8.552)-rad*1.392
        norm=Vector((cos(a),sin(a),0))
        axis=Vector((-sin(a),cos(a),0))
        o=root+norm*rad
        thick=u(.021,.042)
        lean=.198+rad*u(1.125,1.874);drift=u(-.641,.785)
        colour=r.choice(stem)
        def culm(t):
            return o+norm*lean*(.59*t+.41*t**2.8)+axis*(.128*sin(t*pi)+drift*t)+up*h*t
        count=round(h/u(.314,.421))
        for j in range(count):
            t=(j+1)/count
            rr=thick*(1-.751*t**1.83)
            p=culm(t)
            beam(culm(j/count),p,rr,colour,7)
            beam(p-up*.01,p+up*.009,rr*1.179,'#94A05B',7)
            if t<.298:continue
            phase=2.39996*j+a+u(-.35,.35)
            for k in range(2 if j%3!=0 else 1):
                angle=phase+k*1.97
                d=Vector((cos(angle),sin(angle),0))
                b=up.cross(d)
                step=(.443+.639*sin(t*pi))*u(.653,1.19)
                q=p+d*step*.441+up*.289
                end=q+d*step*.627+up*u(.027,.241)
                beam(p,q,.0083,colour,5)
                beam(q,end,.0049,colour,5)
                for k2 in range(4):
                    s=q.lerp(end,k2*.233)
                    tangent=(d+b*u(-1.137,1.137)).normalized()
                    e=s+tangent*.336+up*u(-.192,.146)
                    beam(s,e,.0028,'#809143',4)
                    for k3 in range(7):
                        t0=s.lerp(e,k3/7)
                        side=(-1 if k3%2 else 1)
                        dv=(tangent+b*side*u(.383,.919)).normalized()
                        l=u(.143,.331)
                        dst=t0+dv*l-up*l*u(.122,1.094)
                        mid=t0.lerp(dst,.528)+up*l*.187
                        w=up.cross(dv)*u(.013,.029)
                        m=r.choice(greens)
                        face([t0,mid+w,dst,mid-w],m)
    flush()

def patches():
    group('致美楼｜北广场两处排水篦子','道路细节',{'依据':'30_f 两处排水口边角，近处三列七排开孔，远处排布据此推估。不含地下管线。'})
    plain('drainSteel','#554F48','#9D9488',5.13,87,.0017,.721)
    for ring in GRATES:drain(ring)
    group('致美楼｜通往图书馆的两侧花池','景观')
    r=Random(91012);u=r.uniform
    for j,(edge,tail) in enumerate(((BAMBOO_EDGE,EAST_PATCH),(WEST_EDGE,WEST_PATCH[::-1]))):
        pts=edge+tail
        slab(pts,.005,.122,'bankSoil')
        slab(pts,.117,.139,'lawn')
        # Radius and bedding follow the survey points. The dark hedge is set
        # back so the contrasting top of the stone curb remains visible.
        if j==0:
            controls=[(29.1,30.32),(26.514,30.442),(23.615,31.186),(21.541,32.52),
                      (19.431,34.664),(19.127,36.217),(19.059,38.431)]
            hedge(controls,1.914,.129,.648,r,True,dense='court')
            hedge([(20.011,38.794),(23.436,37.291),(26.63,35.477),(28.461,34.525)],1.116,.129,.715,r,True)
        else:
            controls=[(8.391,38.44),(8.59,36.055),(8.55,33.613),(7.13,31.641),
                      (5.43,30.961),(-2.107,30.715),(-11.102,30.902)]
            hedge(controls,1.632,.119,.494,r,False,dense='court')
            hedge([(7.498,37.74),(6.328,35.774),(4.93,33.017),(1.746,32.782),(-4.47,33.038)],1.573,.126,.732,r,False)
        for a,b in zip(edge,edge[1:]):
            v=Vector(b)-Vector(a)
            count=int(v.length*9.48)
            v.normalize()
            normal=Vector((v.y,-v.x))
            for i in range(count):
                root=Vector(a).lerp(Vector(b),(i+r.random())/count)+normal*u(.073,.169)
                base=Vector((*root,.102))
                h=u(.067,.214)
                for k in range(12):
                    t=r.random()*tau
                    d=Vector((cos(t),sin(t),0))
                    bend=base+d*.036+Vector((0,0,h*u(.584,1.08)))
                    tip=bend+d*u(.041,.112)-Vector((0,0,u(.032,.117)))
                    w=Vector((-d.y,d.x,0))*.009
                    face([base,bend-w,tip,bend+w],r.choice(('#536638','#49552A','#5F7629','#73874A')))
    bamboo()
