"""Two editable viewport layers. The Cycles layer always uses the original trees.
One linked proxy mesh per botanical prototype. Parents carry live transforms.
"""
import bpy,bmesh,numpy as np
from mathutils import Vector
from mesh_health import array

FULL='完整精修'
EDIT='轻量预览'
PROXY='预览专用｜植被简模'
SOURCE=('COL_植被_乔木','COL_植被_灌木')

def shell(dst,cloud,colour,slot):
    if len(cloud)<4:return
    # Choose extreme points in a nearly uniform set of spherical directions.
    # The support planes follow the real asymmetry and height of the foliage.
    a=np.arange(36)*2.39996323
    z=np.linspace(-.95,.95,len(a))
    r=np.sqrt(1-z*z)
    d=np.vstack([np.array([r*np.cos(a),r*np.sin(a),z]).T,np.eye(3),-np.eye(3)])
    subset=np.unique(np.argmax(cloud@d.T,axis=0))
    if len(subset)<4:return
    b=bmesh.new()
    try:
        pts=[b.verts.new(cloud[i]) for i in subset]
        bmesh.ops.convex_hull(b,input=pts,use_existing_faces=False)
        loose=[v for v in b.verts if not v.link_faces]
        if loose:bmesh.ops.delete(b,geom=loose,context='VERTS')
        b.verts.index_update()
        if len(b.faces)<4:return
        verts,faces,indices,colors=dst
        offset=len(verts)
        verts.extend(v.co[:] for v in b.verts)
        colors.extend([tuple(colour)]*len(b.verts))
        faces.extend(tuple(offset+v.index for v in f.verts) for f in b.faces)
        indices.extend([slot]*len(b.faces))
    finally:b.free()

def proxy(me,bush):
    xyz=array(me.vertices,'co',np.float32,3).astype(float)
    loops=array(me.loops,'vertex_index')
    regions=np.repeat(array(me.polygons,'material_index'),array(me.polygons,'loop_total'))
    # East gate topiary uses an opaque clipped core and seven separate leaf materials.
    attr=me.color_attributes.get('叶色')
    rgb=array(attr.data,'color_srgb',np.float32,4) if attr else np.ones((len(xyz),4),dtype=float)
    if not attr:regions=np.minimum(regions,1)
    dst=([],[],[],[])
    # Split the canopy before taking hulls so that the lower edge and gaps
    # remain recognisable from street level.
    for slot in (0,1):
        ix=np.unique(loops[regions==slot])
        if not len(ix):continue
        pos=xyz[ix]
        n=(4 if bush else 8) if slot else 5
        phi=(np.arctan2(pos[:,1],pos[:,0])+np.pi)/(2*np.pi)
        sector=(np.floor(n*phi).astype(int)%n)
        if slot==0:
            low=pos[:,2]<np.quantile(pos[:,2],.14)
            sector[low]=n
        for sector_id in range(n+1):
            h=sector==sector_id
            if h.sum()<4:continue
            shell(dst,pos[h],np.mean(rgb[ix[h]],axis=0),slot)
    verts,faces,indices,colors=dst
    assert faces,me.name
    pm=bpy.data.meshes.new('PRX_'+me.name[4:])
    pm.from_pydata(verts,[],faces)
    for ma in me.materials:pm.materials.append(ma)
    pm.polygons.foreach_set('material_index',indices)
    pm.color_attributes.new(name='叶色',type='BYTE_COLOR',domain='POINT').data.foreach_set(
        'color_srgb',np.asarray(colors,dtype='f4').ravel())
    pm.update()
    assert not pm.validate(clean_customdata=False),me.name
    return pm

def create(sc):
    preview=bpy.data.collections.new(PROXY)
    sc.collection.children.link(preview)
    library={}
    for group in SOURCE:
        for ob in list(bpy.data.collections[group].objects):
            me=ob.data
            if me not in library:library[me]=proxy(me,group==SOURCE[1])
            p=bpy.data.objects.new('PRX_'+ob.name.removeprefix('SM_'),library[me])
            p.parent=ob
            p.hide_render=True
            p.hide_select=True
            preview.objects.link(p)
    full=sc.view_layers[0];full.name=FULL
    light=sc.view_layers.new(EDIT)
    light.use=False
    full.layer_collection.children[PROXY].exclude=True
    for group in SOURCE:light.layer_collection.children[group].exclude=True
    sc.render.use_single_layer=False
    full.use=True
    sc['视图层说明']='右上角切换“轻量预览”和“完整精修”。在完整精修层编辑树木，预览简模自动跟随位置与缩放。正式渲染仅启用完整精修层。'
    bpy.context.window.view_layer=light
    print('LOD',len(library),len(preview.objects),flush=True)

def verify(sc):
    full=sc.view_layers[FULL];lite=sc.view_layers[EDIT]
    assert full.use and not lite.use and not sc.render.use_single_layer
    assert full.layer_collection.children[PROXY].exclude
    fullset={o.name for o in full.objects if o.type=='MESH'}
    liteset={o.name for o in lite.objects if o.type=='MESH'}
    plants={o.name for col in SOURCE for o in bpy.data.collections[col].objects}
    proxyset={o.name for o in bpy.data.collections[PROXY].objects}
    assert fullset-liteset==plants and liteset-fullset==proxyset
    pairs={};diff=0.
    for p in bpy.data.collections[PROXY].objects:
        assert p.parent and p.hide_render and p.parent.name not in pairs
        pairs[p.parent.name]=p.name
        diff=max(diff,max(abs(d) for row in p.matrix_world-p.parent.matrix_world for d in row))
    assert set(pairs)==plants and diff<1.e-4,(len(pairs),len(plants),diff)
    def total(layer):return sum(len(o.data.polygons) for o in layer.objects if o.type=='MESH' and not o.hide_viewport)
    a,b=total(full),total(lite)
    assert b<.25*a,(a,b)
    return {'完整精修面数':a,'轻量预览面数':b,'展开面数降低%':round(100*(1-b/a),3),
            '乔灌木配对':len(pairs),'变换最大差':round(diff,7),'正式渲染包含代理':False,
            '说明':'两个视图层中可见网格的原始多边形按实例展开计数。编辑减负指标，非显存或帧率测量。'}
