"""Turf between Boda's gallery and Xiuyé Avenue, campus panoramas 51 and 54.
Blades at slab edges are individually clipped. Outer groups share a few
meshes with world-space colour variation. All positions are local metres.
"""
from math import cos,sin,tau
from random import Random
from site_sections import SERVICE_ANGLE,SERVICE_STEPS,SERVICE_SLAB,SERVICE_GRADE,nearest_slab


def materials():
    from finishes import reset,ramp,noise,times,bump
    for name,leaf in (('dryLawn',False),('lobbyGrass',True)):
        m,node,sh,link,g=reset(name,'#809035',.87)
        m['依据']='51_f/l/b/r、54_b，向阳草坪斑驳枯黄。按世界米制生成，不含照片光影。'
        p=g.outputs['Position']
        season=noise(node,link,p,-1290,492,.798,6.2,.41)
        grain=noise(node,link,p,-1290,156,10.37,4.6,.31)
        blade=noise(node,link,p,-1280,-223,57,3.38,.24)
        # From intact grass to sparse wear and exposed straw. Use one
        # field for all linked patches to avoid a repeating square pattern.
        a=node('MixRGB',-967,494);a.inputs[0].default_value=.389
        link(season,a.inputs[1]);link(grain,a.inputs[2])
        dry=ramp(node,link,a.outputs[0],-703,487,
                 '#60732A' if leaf else '#617025','#B99C65' if leaf else '#B4A178',.467,.636)
        var=ramp(node,link,grain,-871,132,.43,1.342,.27,.735)
        spots=ramp(node,link,blade,-864,-157,.263,1.641,.297,.703)
        col=times(node,link,-369,341,dry,var,.81)
        link(times(node,link,-65,338,col,spots,.98),sh.inputs['Base Color'])
        link(ramp(node,link,blade,-343,-89,.71,.98),sh.inputs['Roughness'])
        if not leaf:bump(node,link,sh,blade,.025,.51)
        sh.inputs['Specular IOR Level'].default_value=.18 if leaf else .133


def tuft(v,faces,rng,x,y,gap=1,patch=1):
    a=rng.uniform(0,tau)
    for _ in range(rng.choice((2,2,3,3,4))):
        a+=rng.uniform(1.737,2.682);i=len(v)
        lean=min(gap-.005,rng.uniform(.012,.052))
        h=rng.uniform(.039,.105)*patch
        width=rng.uniform(.00215,.00567)
        c,s=cos(a),sin(a)
        u=width*s;q=width*c
        v.extend(((x-u,y+q,-.002),(x+u,y-q,-.002),(x+lean*c,y+lean*s,h)))
        faces.append((i,i+1,i+2))


def edge():
    from kit import geo
    rng=Random(51281)
    c,s=cos(SERVICE_ANGLE),sin(SERVICE_ANGLE)
    w,d,_=SERVICE_SLAB
    v=[];faces=[]
    for _ in range(19100):
        y=rng.uniform(72.28,93.294)
        i=nearest_slab(y)
        ax,ay=SERVICE_STEPS[i]
        x=ax+rng.uniform(-1.887,1.888)
        # The higher end transitions to the threshold. At the far end
        # no blades protrude through the small stone slope to the avenue.
        if y>92.242 and abs(x+296.609)<.789:continue
        if y<72.686 and abs(x-SERVICE_STEPS[-1][0])<.754:continue
        gap=5.
        for cx,cy in SERVICE_STEPS[max(i-1,0):i+2]:
            dx,dy=x-cx,y-cy
            gap=min(gap,max(abs(c*dx+s*dy)-w/2,abs(-s*dx+c*dy)-d/2))
        if gap<.014:continue
        patch=.806+.155*sin(x*4.12+sin(3*y))+.163*cos(5*y-.914*x)+.111*sin(12*x-8*y)
        if rng.random()>patch+.099:continue
        tuft(v,faces,rng,x,y,gap,min(1.071,patch))
    geo([(x,y,z+SERVICE_GRADE) for x,y,z in v],faces,'lobbyGrass')


def scatter():
    import bpy
    from kit import collection,matref
    rng=Random(54051)
    meshes=[]
    for i in range(5):
        v=[];f=[]
        for j in range(446):
            x,y=rng.uniform(-.733,.733),rng.uniform(-.733,.733)
            patch=.721+.209*sin(x*6.12+sin(3.42*y+i))+.156*cos(7.1*y-5.18*x)
            if rng.random()<patch+.144:tuft(v,f,rng,x,y,patch=patch)
        me=bpy.data.meshes.new('ME_草坪散簇_%d'%(i+1))
        me.from_pydata(v,[],f);me.update()
        me.materials.append(matref('lobbyGrass'))
        meshes.append(me)
    col=collection('景观')
    n=0
    for j in range(14):
        y=73.156+1.488*j
        u=SERVICE_STEPS[nearest_slab(y)][0]
        # Limit patches to the uninterrupted interior, including their
        # longest blades. Leave space for the three cabinet footings.
        for side in (-1,1):
            for i in range(14):
                x=u+(2.512+i*1.49)*side
                if not -310.654<x<-278.581:continue
                if 89.45<y<92.21 and -287.4<x<-279.98:continue
                x+=rng.uniform(-.038,.038)
                n+=1
                obj=bpy.data.objects.new('SM_博达楼草坪｜散簇_%03d'%n,rng.choice(meshes))
                obj.location=(x,y,SERVICE_GRADE)
                obj.rotation_euler.z=rng.randrange(4)*tau/4
                obj.scale.z=rng.uniform(.723,1.067)
                col.objects.link(obj)
    print('SERVICE GRASS',n,'patches',sum(len(o.polygons)for o in meshes),'shared blades')
