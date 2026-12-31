"""Join closed, flush neighbours in procedural mesh batches before UV creation.

Only the two matching internal faces disappear. A vertex can merge only with
its exact counterpart on such a pair. Neither a distance weld nor voxelisation
is used. Materials and smoothing flags of the retained faces are carried over.
"""
from collections import defaultdict,Counter
from pathlib import Path
import json
import numpy as np
from mesh_health import array,component_ids,coincidence

ROOT=Path(__file__).resolve().parents[1]


def closed_fan(faces):
    """Check two opposed half-edges at every edge and a single cycle at each vertex."""
    links=defaultdict(dict)
    edges=set()
    for p in faces:
        if len(set(p))!=len(p):return False
        for i,x in enumerate(p):
            a=p[i-1]
            b=p[(i+1)%len(p)]
            if (x,b) in edges or a in links[x]:return False
            edges.add((x,b))
            links[x][a]=b
    if any((b,a)not in edges for a,b in edges):return False
    for ring in links.values():
        a=x=next(iter(ring))
        for i in range(len(ring)):
            x=ring.get(x)
            if x is None:return False
            if x==a and i+1!=len(ring):return False
        if x!=a:return False
    return bool(faces)


def volume(faces,xyz):
    # A common vertex as fan origin makes the diagonals independent of winding
    # and starting corner. Check Blender's own tessellation separately.
    def ordered(p):
        if len(p)==3:return p
        k=min(range(len(p)),key=lambda i:tuple(xyz[p[i]]))
        return p[k:]+p[:k]
    q=np.asarray([(f[0],f[i-1],f[i])for f in map(ordered,faces) for i in range(2,len(f))])
    v=xyz[q].astype(np.float64)
    a,b,c=(v-v[0,0]).transpose((1,0,2))
    return float(np.einsum('ij,ij->',np.cross(a,b),c)/6.)


def representatives(pairs):
    roots={}
    def root(i):
        while i in roots:
            i=roots[i]
        return i
    for a,b in pairs:
        a,b=root(a),root(b)
        if a!=b:roots[max(a,b)]=min(a,b)
    return {k:root(k)for k in roots}


def plan(me):
    if not me.name.startswith('ME_') or me.shape_keys or me.uv_layers or me.color_attributes or me.has_custom_normals:
        return None
    xyz=array(me.vertices,'co',np.float32,3)
    loops=array(me.loops,'vertex_index')
    start=array(me.polygons,'loop_start')
    sizes=array(me.polygons,'loop_total')
    normals=array(me.polygons,'normal',np.float32,3)
    mids=array(me.polygons,'material_index')
    joins=coincidence(xyz,loops,start,sizes,normals,mids)
    if not joins:return None
    edges=array(me.edges,'vertices',np.int32,2)
    components=component_ids(len(xyz),edges)
    labels=components[loops[start]]
    # A single face cannot participate twice even in a stack of three slivers.
    incidence=Counter(i for _,a,b in joins for i in (a,b))
    def face(i):return loops[start[i]:start[i]+sizes[i]].tolist()
    pairs=[]
    for kind,a,b in joins:
        if not kind.startswith('背向') or labels[a]==labels[b] or incidence[a]+incidence[b]!=2:continue
        p,q=face(a),face(b)
        ids={tuple(xyz[k]):k for k in q}
        correspondence=[ids[tuple(xyz[k])]for k in p]
        pos=q.index(correspondence[0])
        if any(q[(pos-i)%len(q)]!=k for i,k in enumerate(correspondence)):continue
        pairs.append((a,b,list(zip(p,correspondence))))
    if not pairs:return None
    groups=representatives((int(labels[a]),int(labels[b]))for a,b,_ in pairs)
    by_group=defaultdict(list)
    group_parts=defaultdict(set)
    for a,b,mapping in pairs:
        ix=int(labels[a])
        key=groups.get(ix,ix)
        by_group[key].append((a,b,mapping))
        group_parts[key].update([ix,int(labels[b])])
    selected=set().union(*group_parts.values())
    parts=defaultdict(list)
    for i in np.flatnonzero(np.isin(labels,list(selected))):
        parts[int(labels[i])].append(int(i))
    remap={};drop=set();vol0=vol1=0.;used=0;maxerr=0.
    for key,pairs in by_group.items():
        old=[[face(i)for i in parts[c]]for c in sorted(group_parts[key])]
        if not all(closed_fan(c)for c in old):continue
        merge=representatives(p for a,b,mapping in pairs for p in mapping)
        toss={i for a,b,_ in pairs for i in (a,b)}
        new=[tuple(merge.get(k,k)for k in face(i)) for c in sorted(group_parts[key])for i in parts[c]if i not in toss]
        if not closed_fan(new):continue
        before=volume([f for piece in old for f in piece],xyz)
        after=volume(new,xyz)
        err=abs(before-after)
        if min(before,after)<=1.e-11 or err>1.e-9*max(before,1.):continue
        assert all(np.array_equal(xyz[x],xyz[y])for x,y in merge.items())
        remap.update(merge);drop.update(toss)
        vol0+=before;vol1+=after;maxerr=max(maxerr,err);used+=1
    if not drop:return None
    keep=np.ones(len(sizes),dtype=bool);keep[list(drop)]=False
    ids=np.arange(len(xyz))
    ids[list(remap)]=list(remap.values())
    vertices,indices=np.unique(ids[loops[np.repeat(keep,sizes)]],return_inverse=True)
    faces=[tuple(q)for q in np.split(indices.reshape(-1),np.cumsum(sizes[keep])[:-1])]
    smooth=array(me.polygons,'use_smooth',np.bool_)[keep]
    note={'网格':me.name,'成组融合':used,'接合前重合候选':len(joins),'焊合封口对':len(drop)//2,
          '减少顶点':len(xyz)-len(vertices),'减少面':len(drop),'局部最大体积差_m3':maxerr,
          '涉及封闭体积_m3':[round(vol0,9),round(vol1,9)]}
    me.calc_loop_triangles()
    tri=array(me.loop_triangles,'vertices',np.int32,3)
    owner=array(me.loop_triangles,'polygon_index')
    # Sum the oriented volume of the removed pairs using the actual Blender
    # triangles. Non-planar end caps may have chosen different diagonals.
    lost=tri[~keep[owner]]
    p=xyz[lost].astype(float)
    a,b,c=(p-p[0,0]).transpose((1,0,2))
    note['移除三角片有向体积_m3']=float(np.einsum('ij,ij->',np.cross(a,b),c)/6)
    index=np.full(len(xyz),-1,np.int32)
    index[vertices]=np.arange(len(vertices))
    retained=index[ids[tri[keep[owner]]]]
    assert retained.min()>=0
    return note,(xyz[vertices],faces,mids[keep],smooth,retained)


def apply(scene):
    import bpy
    log=[]
    seen=set()
    for ob in scene.objects:
        if ob.type!='MESH' or ob.data in seen:continue
        me=ob.data
        seen.add(me)
        result=plan(me)
        if not result:continue
        note,(xyz,faces,materials,smooth,retained)=result
        me.clear_geometry()
        me.from_pydata(xyz.tolist(),[],faces)
        me.polygons.foreach_set('material_index',materials)
        me.polygons.foreach_set('use_smooth',smooth)
        me.update()
        assert np.array_equal(array(me.vertices,'co',np.float32,3),xyz)
        assert np.array_equal(array(me.polygons,'material_index'),materials)
        assert np.array_equal(array(me.polygons,'use_smooth',np.bool_),smooth)
        me.calc_loop_triangles()
        assert np.array_equal(array(me.loop_triangles,'vertices',np.int32,3),retained),me.name
        me['接合封口对数']=note['焊合封口对']
        log.append(note)
    log.sort(key=lambda r:r['网格'])
    pack={'阶段':scene['构建阶段'],'涉及网格':len(log),'减少面':sum(a['减少面']for a in log),
          '减少顶点':sum(a['减少顶点']for a in log),'逐组最大体积差_m3':max([a['局部最大体积差_m3']for a in log]+[0.]),
          '移除三角片逐网格绝对体积差合计_m3':sum(abs(a['移除三角片有向体积_m3']) for a in log),
          '方法':'仅限同一生成网格内顶点坐标完全相同、反向成对且参与件各自闭合的封口。检查合并前后每条有向边、顶点单环、保留面坐标、材质索引、平滑标记及 Blender 保留三角片的角点顺序。体积检查按最小坐标角点扇形剖分。另计被移除面按 Blender 实际对角线剖分的有向体积，微小非平面端盖可能有差。未焊接相近但不同位的点。',
          '明细':log}
    (ROOT/'reports'/('封口接合_'+scene['构建阶段']+'.json')).write_text(json.dumps(pack,ensure_ascii=False,indent=1),'utf8')
    print('STITCH',pack['阶段'],len(log),pack['减少面'],pack['减少顶点'],flush=True)
    return pack
