"""Metric UVs for procedural masonry, tile, and paving. One UV unit is 1 m.
This is tiling texture space, so separate surfaces may share the same UVs.
"""
from collections import defaultdict
import bpy
import numpy as np
from mesh_health import array

LAYER='米制展开'

def continuous_segments(xyz,normals,starts,count,materials,eligible,uv):
    # Continue the horizontal coordinate over gently turning, consecutive
    # upright quads. A closed loop has one deliberate seam at the first course.
    ids=np.flatnonzero(eligible & (count==4) & (np.abs(normals[:,2])<.0005))
    if not ids.size:return 0
    ix=starts[ids,None]+np.arange(4)
    ua=uv[ix,0]
    lv=ix[np.arange(len(ix)),ua.argmin(1)]
    rv=ix[np.arange(len(ix)),ua.argmax(1)]
    lo=xyz[ix,2].min(1)
    hi=xyz[ix,2].max(1)
    keys=np.rint(np.column_stack((xyz[lv,:2],xyz[rv,:2],lo,hi))*1000).astype(int)
    begin=defaultdict(list); end=defaultdict(list)
    for k,(x0,y0,x1,y1,z0,z1) in enumerate(keys.tolist()):
        group=(z0,z1,int(materials[ids[k]]))
        begin[(x0,y0,*group)].append(k)
        end[(x1,y1,*group)].append(k)
    nxt={};prev=set()
    for p,items in end.items():
        candidates=begin.get(p,())
        if len(items)!=1 or len(candidates)!=1:continue
        a,b=items[0],candidates[0]
        if a!=b and normals[ids[a]]@normals[ids[b]]>.84:
            nxt[a]=b;prev.add(b)
    seen=set();links=0
    for start in sorted(nxt,key=lambda k:(k in prev,k)):
        if start in seen:continue
        seen.add(start);a=start
        while a in nxt:
            b=nxt[a]
            if b in seen:break
            uv[ix[b],0]+=uv[rv[a],0]-uv[lv[b],0]
            a=b;links+=1;seen.add(b)
    return links

def projection(ob):
    me=ob.data
    slots=[i for i,m in enumerate(me.materials) if m and m.get('按面米制')]
    if not slots or not me.polygons:return
    mats=array(me.polygons,'material_index')
    eligible=np.isin(mats,slots)
    if not eligible.any():return
    transform=np.array(ob.matrix_world,dtype=float)
    linear=transform[:3,:3]
    normals=array(me.polygons,'normal',np.float32,3).astype(float)@np.linalg.inv(linear)
    normals/=np.maximum(1e-12,np.linalg.norm(normals,axis=1)[:,None])
    tangents=np.zeros_like(normals)
    tangents[:,0]=-normals[:,1];tangents[:,1]=normals[:,0]
    level=np.abs(normals[:,2])>.985
    tangents[level]=np.array([1.,0.,0.])-normals[level]*normals[level,:1]
    tangents/=np.maximum(1.e-12,np.linalg.norm(tangents,axis=1)[:,None])
    upward=np.cross(normals,tangents)
    # Keep the same paving phase on upward-facing tops, even across meshes.
    counts=array(me.polygons,'loop_total')
    starts=array(me.polygons,'loop_start')
    p=array(me.vertices,'co',np.float32,3).astype(float)@linear.T+transform[:3,3]
    corners=p[array(me.loops,'vertex_index')]
    fi=np.repeat(np.arange(len(mats)),counts)
    uv=np.stack([np.einsum('ij,ij->i',corners,axis[fi]) for axis in (tangents,upward)],axis=1)
    # Rolled metal at the undulating soffit. Keep U along the actual
    # eave chord. V measures the successive slopes, directed southward
    # so the downward-facing UV orientation stays positive.
    for slot in slots:
        if not me.materials[slot].get('檐底排板节距_m'):continue
        ids=np.flatnonzero(mats==slot)
        assert len(ids)==56 and np.all(counts[ids]==4)
        offset=98.
        for j in ids:
            ix=starts[j]+np.arange(4)
            p=corners[ix]-corners[ix[0]]
            u=p[3]/np.linalg.norm(p[3])
            v=np.cross(normals[j],u)
            uv[ix,0]=p@u
            uv[ix,1]=offset+p@v
            offset=uv[ix[1],1]
        assert offset>0.
    joins=continuous_segments(corners,normals,starts,counts,mats,eligible,uv)
    return (corners,counts,normals,mats,eligible),uv,joins

def unwrap(ob):
    from uv_edges import connect,cuts
    me=ob.data
    if LAYER in me.uv_layers:return
    result=projection(ob)
    if result is None:return
    args,uv,joins=result
    edits=connect(*args,uv,array(me.polygons,'area',np.float32))
    uv=np.ascontiguousarray(uv,dtype=np.float32)
    data=me.uv_layers.new(name=LAYER,do_init=False)
    data.uv.foreach_set('vector',uv.ravel())
    marked=cuts(me,*args,uv.astype(float))
    for edge in marked:me.edges[edge].use_seam=True
    me['纹理接续面数']=edits
    me['弯折面切口边数']=len(marked)
    me['曲墙相连段数']=joins
    me['UV说明']='1 UV 单位等于 1 米。平铺材质可重叠。沿立面及坡面按公共边衔接，闭环转折处保留切口。'
    me.update()

def apply(scene):
    bpy.context.view_layer.update()
    for ob in scene.objects:
        if ob.type=='MESH' and ob.data.name.startswith('ME_'):unwrap(ob)
    print('METRIC UV',sum(bool(m.uv_layers) for m in bpy.data.meshes),
          'CONTINUOUS',sum(m.get('曲墙相连段数',0) for m in bpy.data.meshes),flush=True)
