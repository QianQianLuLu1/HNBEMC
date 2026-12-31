"""Read back the service sign, step supports, tree wells and shared grass.
The secondary readings of vegetation used here do not enter the
historical feature comparison. They describe the fit to the panoramas.
"""
from math import dist
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from site_sections import SERVICE_LAWN,SERVICE_GRADE,SERVICE_STEPS,HALL_LETTERS
from service_detail import TREES,BODA_PIT


def image(camera,p):
    q=camera.matrix_world.inverted() @ Vector(p)
    f=800*camera.data.lens/camera.data.sensor_width
    assert abs(f-400)<.01 and q.z<0
    return [round(400-f*q.x/q.z,4),round(400+f*q.y/q.z,4)]


def sign(scene,buildings):
    a,b=next(t for t in buildings if t['id']==1462851202)['points'][1:3]
    base=Vector((*a,0))
    u=(Vector((*b,0))-base).normalized()
    d=Vector((u.y,-u.x,0))
    def local(p):
        return Vector(((p-base).dot(u),(p-base).dot(d),p.z))
    ob=next(o for o in scene.objects if o.type=='MESH' and str(o.get('osm_id','')).split('/')[-1]=='1462851202')
    pts=[local(ob.matrix_world@v.co) for v in ob.data.vertices]
    faces=ob.data.loop_triangles
    bvh=BVHTree.FromPolygons(pts,[f.vertices[:] for f in faces],all_triangles=True)
    origin=local(scene.objects['REF_service_hall'].matrix_world.translation)
    graph=bpy.context.evaluated_depsgraph_get()
    center,pitch,z=HALL_LETTERS
    items=[]
    for i,c in enumerate('阳光服务大厅'):
        goal=base+u*(center+(i-2.5)*pitch)+d*.462+Vector((0,0,z))
        glyph,=[o for o in scene.objects if o.type=='FONT' and o.data.body==c and (o.location-goal).length<.002]
        ev=glyph.evaluated_get(graph)
        mesh=ev.to_mesh()
        try:
            vertices=[local(ev.matrix_world@v.co)for v in mesh.vertices]
        finally:ev.to_mesh_clear()
        near=max(t.y for t in vertices)
        samples=[t for t in vertices if t.y>=near-.0001]
        blocked=0
        for v in samples:
            vec=v-origin
            if bvh.ray_cast(origin,vec.normalized(),vec.length-.0003)[0] is not None:
                blocked+=1
        # Sample three heights throughout each letter cell. In the old
        # geometry the bottom part of each red panel was behind a slab lip.
        coverage=0
        for du in (-.479,.479):
            for dz in (-.39,0,.39):
                point=(center+(i-2.5)*pitch+du,.645,z+dz)
                hit,_,k,_=bvh.ray_cast(point,(0,-1,0),.31)
                if hit is not None and abs(hit.y-.411)<.0001 and ob.material_slots[faces[k].material_index].material.name=='MAT_officeBand':
                    coverage+=1
        assert samples and not blocked and coverage==6,(c,blocked,coverage)
        items.append({'字':c,'字面射线':len(samples),'楼体遮挡':blocked,'红色饰面采样':coverage})
    return {'门额':items,'门额字面射线数':sum(r['字面射线']for r in items),
            '红色饰面采样数':sum(r['红色饰面采样']for r in items),'楼体遮挡数':sum(r['楼体遮挡']for r in items),
            '说明':'从 51_r 机位投向厅名六字的正面顶点，检查主体网格遮挡。每字两侧各三处复查外露饰面。'}


def lawn(scene):
    obj=scene.objects['SM_博达楼｜东翼草坪与服务大厅汀步']
    geom=obj.data
    def top(material,z):
        k=geom.materials.find('MAT_'+material)
        assert k>=0
        return [[obj.matrix_world@geom.vertices[i].co for i in f.vertices]for f in geom.polygons
                if f.material_index==k and abs((obj.matrix_world@f.center).z-z)<.00002 and abs(f.normal.z)>.9999]
    faces=[v for v in top('dryLawn',SERVICE_GRADE) if len(v)==3]
    points=[p for f in faces for p in f]
    assert faces and all(min(dist((*k,SERVICE_GRADE),p)for p in points)<.00005 for k in SERVICE_LAWN)
    caps=[[[p.x,p.y]for p in f] for f in faces]
    floor=BVHTree.FromPolygons(points,[(i,i+1,i+2)for i in range(0,len(points),3)],all_triangles=True)
    stones=top('stepTops',SERVICE_GRADE)
    assert len(stones)==len(SERVICE_STEPS)
    taps=[]
    for stone in stones:
        for p in stone:
            q=floor.ray_cast(p+Vector((0,0,.1)),(0,0,-1),.11)[0]
            assert q is not None,p
            taps.append(abs(q.z-p.z)*1000)
    assert max(taps)<.01
    patches=[o for o in scene.objects if o.name.startswith('SM_博达楼草坪｜散簇_')]
    shared={o.data for o in patches}
    assert len(patches)>200 and len(shared)==5
    return {'草皮顶面三角XY_m':caps,'汀步块数':len(stones),'汀步支承采样数':len(taps),
            '板底与草面最大差_mm':round(max(taps),6),'草簇实例数':len(patches),'草簇共享网格数':len(shared),
            '共享草叶面数':sum(len(m.polygons)for m in shared),'展开草叶面数':sum(len(o.data.polygons)for o in patches)}

def vegetation(scene):
    from planting import plan
    from check_landmarks import Part
    trees=list(bpy.data.collections['COL_植被_乔木'].objects)
    xyz=np.array([t.matrix_world.translation[:] for t in trees])
    def get(x,y):
        radii=np.hypot(xyz[:,0]-x,xyz[:,1]-y)
        idx=np.flatnonzero(radii<.00006)
        assert len(idx)==1,(x,y,radii.min())
        return trees[idx[0]]
    pits=plan()['全景51沿路树池']
    soil=[p for p,dim in Part('修业大道｜树池与地被').horizontal('dirt') if
          abs(p[2]-.106)<.00002 and abs(dim[0]-1.56)<.0001]
    assert len(soil)==len(pits)==8,len(soil)
    table=[]
    for a,b,x,y in pits:
        t=get(x,y)
        point=t.matrix_world.translation[:]
        diff=min(dist(point,q) for q in soil)
        assert diff<.0001,(t.name,diff)
        table.append({'原配景XY_m':[a,b],'树木':t.name,'树根XYZ_m':list(point),
                      '树根至树池中心_mm':round(1000*diff,6)})
    from math import hypot
    readings=[]
    for direction,x,y,u,v,role in (
            ('51_l',-291.32,69.959,161,432,'大道东侧近排'),
            ('51_l',-297.129,70.038,323,435,'汀步对面'),
            ('51_l',-310.206,70.325,624,436,'近排西树'),
            ('51_l',-317.26,70.204,752,435,'前坪路边'),
            ('54_b',*BODA_PIT,146,458,'左前树池'),
            ('54_b',*TREES[0][:2],336,438,'西侧草坪'),
            ('51_r',-299.7627,92.9091,164,504,'门旁树根')):
        cam=scene.objects['REF_service_hall' if direction=='51_r'else 'EX_'+direction]
        t=get(x,y)
        p=image(cam,t.matrix_world.translation)
        readings.append({'原片':direction,'位置':role,'树木':t.name,'读图_px':[u,v],'投影_px':p,
                         '差_px':round(hypot(p[0]-u,p[1]-v),4)})
    return {'树池':table,'树池最大轴差_mm':max(row['树根至树池中心_mm'] for row in table),
            '树带另读':readings,'范围':'树带只作位置推估。图片取根颈可见处，三维取树木原点。四处行道树及博达楼花池、门旁树根用于布置。西侧草坪同一棵树取 51_f 定位，另从 54_b 查看。均未并入历史 820 点或 121 个补读。'}


def read_back(scene,buildings):
    record=sign(scene,buildings)
    if scene['构建阶段']=='final':
        record.update(lawn(scene))
        record.update(vegetation(scene))
    record['通过']=True
    return record
