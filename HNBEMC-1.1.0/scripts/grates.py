"""Cast court drains. Linked, editable, closed meshes with genuine slots."""
from math import dist,cos,sin,atan2,pi
from site_sections import BADMINTON_PAD,COURT_DRAIN,NORTH_STAIR,WEST_COURTS,COURT_DATUM
y=BADMINTON_PAD[1]
top=NORTH_STAIR[0]
PATHS=[((COURT_DRAIN,y+.17),(COURT_DRAIN,top-.028),21.177-(y+.17)),
       ((-97.72,-90.92),(-97.72,-54.38),None),
       ((-97.72,-51.3),(-97.72,y-2.918),None),
       ((-61.809,-91.02),(-61.809,top-.031),None),
       ((WEST_COURTS[0]+.27,27.871),(-105.023,27.871),None)]
def pieces():
    for run,(a,b,opening) in enumerate(PATHS):
        span=dist(a,b)
        n=max(1,round(span/.99))
        length=span/n
        angle=atan2(b[1]-a[1],b[0]-a[0])
        for i in range(n):
            start=length*i
            skip=next((j for j in range(11)if opening is not None and
                        abs(start+(j+1)*length/12-opening)<length/24),-1)
            s=start+.5*length
            name='SM_篦板_%02d_%03d'%(run+1,i+1)
            yield name,run,i,length,skip,(a[0]+s*cos(angle),a[1]+s*sin(angle)),angle
def panel(length,skip):
    a=length/2-.0017
    points=[(-a,-.1625),(a,-.1625),(a,.1625),(-a,.1625)]
    holes=[]
    j=0
    while j<12:
        s=(j+.5)*length/12-length/2
        if skip==j:
            holes.append([(s+t,u)for t,u in ((-.027,-.117),(.104,-.117),(.104,.117),(-.027,.117))])
            j+=2
            continue
        holes.append([(s+.016*cos(phi),c+.016*sin(phi)) for c,offset in
                     ((.103,0),(-.103,pi)) for phi in (offset+k*pi/4 for k in range(5))])
        j+=1
    return points,holes
def build(col):
    import bpy
    from kit import collection,matref,bar,addmat
    from surface_mesh import extrude
    cavity=addmat('drainCavity','#0C110E',1.)
    cavity.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.004
    for a,b,_ in PATHS:bar((*a,.094),(*b,.094),.322,.003,'drainCavity')
    template={}
    for name,run,i,length,skip,xy,angle in pieces():
        key=(run,skip)
        if key not in template:
            p,holes=panel(length,skip)
            v,f=extrude(p,0,.0063,holes)
            me=bpy.data.meshes.new('ME_篦板_%02d_'%(run+1)+('开孔' if skip>=0 else '标准'))
            me.from_pydata(v,[],f);me.materials.append(matref('drainGreen'))
            me.update()
            me['排水孔']=len(holes)
            me['净长_m']=length-.0034
            template[key]=me
        ob=bpy.data.objects.new(name,template[key])
        ob.rotation_euler.z=angle;ob.location=(*xy,.0957)
        collection(col).objects.link(ob)
def verify(compare):
    import bpy
    from mathutils import Vector
    groups={};count=0;total=0;holes=0;delta=[];centres=[];distances=[]
    for name,run,i,length,skip,(x,y),a in pieces():
        ob=bpy.data.objects[name]
        me=ob.data
        key=(run,skip)
        if key not in groups:groups[key]=me
        assert groups[key]==me
        # Euler characteristic of the closed, pierced plate independently
        # recovers the number of through openings, including the wide slot.
        genus=1-(len(me.vertices)-len(me.edges)+len(me.polygons))//2
        assert genus==12-int(skip>=0)
        holes+=genus
        count+=1;total+=len(me.polygons)
        m=ob.matrix_world
        ext=length*.5-.0017
        for t in (-ext,ext):
            for w in (-.1625,.1625):
                world=(x+t*cos(a)-w*sin(a),y+t*sin(a)+w*cos(a),COURT_DATUM+.102)
                delta.append(min(dist(world,m@v.co)for v in me.vertices))
        lo=m@Vector((-ext,0,.0063));hi=m@Vector((ext,0,.0063))
        if i:distances.append(dist(prev,lo))
        prev=hi
    unique=sum(len(m.polygons)for m in set(groups.values()))
    compare('球场排水沟盖板数量、原型数',[count,len(set(groups.values()))],[sum(round(dist(a,b)/.99)for a,b,_ in PATHS),6],'项',0)
    compare('球场排水盖板顶角点最大差',[max(delta)],[0.])
    compare('球场连续篦板间最小、最大板缝',[min(distances),max(distances)],[.0034,.0034])
    return dict(盖板数=count,独立原型数=len(groups),贯通孔数=holes,按实例计面数=total,原型面数=unique,
                共享减少独立面数=total-unique,最大角点误差_mm=round(max(delta)*1000,4),
                最小板缝_mm=round(min(distances)*1000,4),最大板缝_mm=round(max(distances)*1000,4))
