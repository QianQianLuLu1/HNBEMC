"""Read the two west entrance piers, lettering and fascia back from the archive."""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import dining_face as q

def read_back(scene,buildings):
    points=next(b['points'] for b in buildings if b['id']==q.ID)
    p=q.frame(points)
    origin=Vector(p(0,0,0))
    direction=lambda u,d:Vector([a-b for a,b in zip(p(u,d,0),p(0,0,0))]).normalized()
    axis=direction(1,0)
    depth=direction(0,1)
    def frame(a):
        return Vector(((a-origin).dot(axis),(a-origin).dot(depth),a.z))
    target=next(o for o in scene.objects if o.type=='MESH' and str(o.get('osm_id','')).split('/')[-1]==str(q.ID))
    surface=target.data
    local=[frame(target.matrix_world@v.co) for v in surface.vertices]
    tris=surface.loop_triangles
    def mat(i):return target.material_slots[tris[i].material_index].material.name
    def bvh(ids):
        return BVHTree.FromPolygons(local,[tris[i].vertices[:] for i in ids],all_triangles=True)
    wall=bvh(range(len(tris)))
    tags=q.features(points)
    features={}
    for name,xyz in tags.items():
        material='MAT_'+('hallPlinth' if name.endswith('柱脚') else
                         'hallBlueEnamel' if name.endswith('上口') else
                         'salmonTile' if name.endswith('南端') else 'hallBanner')
        ids=[i for i in range(len(tris)) if mat(i)==material]
        tree=bvh(ids)
        a,_,face,gap=tree.find_nearest(frame(Vector(xyz)))
        assert gap<.0001,(name,gap)
        features[name]={'实模U_D_Z_m':[round(x,6)for x in a],
                        '原面序号':tris[ids[face]].polygon_index,'材质':material,'差_mm':round(gap*1000,6)}
    # Only material from the corresponding entrance can count as a support.
    ground=bvh([i for i in range(len(tris)) if mat(i)=='MAT_entryGrid'])
    support=[]
    for sign in (-1,1):
        for du in (-q.PIER_HALF+.004,0,q.PIER_HALF-.004):
            for d in (q.PIER_BACK+.004,(q.PIER_BACK+q.FACE)*.5,q.FACE-.004):
                loc=(sign*q.PIER+du,d,q.GRADE+.06)
                hit=ground.ray_cast(loc,(0,0,-1))[0]
                assert hit is not None
                support.append((loc,hit.z))
    plinth=bvh([i for i in range(len(tris)) if mat(i)=='MAT_hallPlinth'])
    dz=max(abs(z-plinth.ray_cast(loc,(0,0,-1))[0].z) for loc,z in support)
    assert dz<.00002,dz

    roles={'北柱':q.WORDS[-1],'南柱':q.WORDS[1],'门额':q.TITLE,'北侧横幅':q.BANNER}
    letters=[o for o in scene.objects if '食堂标识' in o]
    assert len(letters)==sum(map(len,roles.values()))
    graph=bpy.context.evaluated_depsgraph_get()
    rows=[];total=blocked=0
    for key,text in roles.items():
        objs=sorted([o for o in letters if o['食堂标识']==key],key=lambda o:o['标识序号'])
        assert ''.join(o.data.body for o in objs)==text
        pier=key.endswith('柱')
        if pier:
            c=q.PIER if key=='南柱' else -q.PIER
            x0,x1=c-q.SIGN_HALF,c+q.SIGN_HALF
            low,high,front=q.SIGN_BOTTOM,q.SIGN_TOP,q.FRONT
            cam=scene.objects['REF_dining' if c>0 else 'REF_dining_north']
            eye=frame(cam.matrix_world.translation)
            inverse=cam.matrix_world.inverted()
        else:
            low,high=q.HEAD_BOTTOM,q.HEAD_TOP
            if key=='门额':
                x1=q.PIER-q.PIER_HALF-.010
                x0,front=-x1,q.HEAD_FACE
            else:x0,x1,front=-q.BANNER_END,-q.BANNER_START,q.BANNER_FACE
        last=None
        for i,obj in enumerate(objs,1):
            ev=obj.evaluated_get(graph)
            m=ev.to_mesh()
            try:
                world=[ev.matrix_world @ v.co for v in m.vertices]
                verts=[frame(x) for x in world]
                a,b,z=zip(*verts)
                margin=min(min(a)-x0,x1-max(a),min(z)-low,high-max(z))
                gap=min(b)-front
                assert margin>.005 and .0009<gap<.0011,(key,i,margin,gap)
                if last is not None:
                    assert (last>max(z) if pier else last<min(a)),(key,i,'相邻字交叠')
                last=min(z) if pier else max(a)
                row={'位置':key,'序号':i,'字':obj.data.body,'对象':obj.name,
                     '字面外缘最小余量_mm':round(1000*margin,4),'字背净空_mm':round(1000*gap,4)}
                if pier:
                    # All exposed glyph vertices, in the 800 px square view.
                    checks=hits=0
                    factor=800*cam.data.lens/cam.data.sensor_width
                    projected=[]
                    front_limit=max(b)-.0001
                    for xyz,v in zip(world,verts):
                        if v.y<front_limit:continue
                        screen=inverse@xyz
                        assert screen.z<0
                        projected.append((400-factor*screen.x/screen.z,400+factor*screen.y/screen.z))
                        ray=v-eye
                        if wall.ray_cast(eye,ray.normalized(),ray.length-.00015)[0] is not None:hits+=1
                        checks+=1
                    px,py=zip(*projected)
                    assert min(*px,*py)>0 and max(*px,*py)<800 and checks>2 and hits==0,(key,i,checks,hits)
                    row.update(原片方向=cam.name,字面顶点数=checks,受楼体遮挡顶点数=hits,
                               字框_px=[round(x,3) for x in (min(px),min(py),max(px),max(py))])
                    total+=checks;blocked+=hits
                rows.append(row)
            finally:ev.to_mesh_clear()
    return {'对象':target.name,'标记':features,'标记至指定网格最大差_mm':max(v['差_mm'] for v in features.values()),
            '柱脚采样数':len(support),'柱底至铺装最大差_mm':round(1000*dz,6),
            '标识字符':len(rows),'竖牌字符':sum('字框_px'in row for row in rows),'逐字':rows,
            '字面外缘最小余量_mm':min(row['字面外缘最小余量_mm'] for row in rows),
            '竖牌字面射线数':total,'受楼体遮挡射线数':blocked,'通过':True,
            '范围':'以实拍两面共用站点向竖牌每个字的正面顶点投射，检查食堂主体网格是否挡住文字。仅检查指定网格、文字边框与柱底支承。尺寸依照片估读，门额使用通称。'}
