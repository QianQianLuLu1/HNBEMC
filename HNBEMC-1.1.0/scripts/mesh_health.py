"""Read-only diagnosis of a saved Blender database, for both delivery versions.
Coincidence is counted per mesh with exact float positions, independently of indices.
"""
import bpy, sys, numpy as np, json, hashlib
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def array(seq,key,dtype=np.int32,n=1):
    a=np.empty(len(seq)*n,dtype=dtype)
    if a.size: seq.foreach_get(key,a)
    return a if n==1 else a.reshape(-1,n)

def rows(a):
    p=np.ascontiguousarray(a)
    return p.view('V'+str(p.dtype.itemsize*p.shape[1])).ravel()

def component_ids(n,edges):
    """Point-connected pieces. Keep split vertices of independent parts apart."""
    idx=np.arange(n,dtype='i4')
    a,b=edges.T
    while len(a):
        x,y=idx[a],idx[b]
        different=x!=y
        if not different.any():break
        x,y=x[different],y[different]
        np.minimum.at(idx,np.maximum(x,y),np.minimum(x,y))
        while np.any(idx[idx]!=idx):
            idx=idx[idx]
        a,b=a[different],b[different]
    return idx

def winding(me,xyz,edges,vi,ei,count,starts):
    """Audit indexed edge directions then signed volume of oriented shells.

    Triangles are taken from Blender's actual tessellation. The reference point
    for each tetrahedron is the first vertex in its own connected part to avoid
    subtracting large, nearly equal values on sub-centimetre hardware.
    """
    n=len(xyz)
    xyz=xyz.astype(float)
    flow=np.bincount(ei,weights=np.where(vi==edges[ei,0],1,-1),minlength=len(edges))
    same=(count==2)&(flow!=0)
    idx=component_ids(n,edges)
    parts=idx[vi[starts]]
    ids=np.unique(parts)
    edgeparts=idx[edges[:,0]]
    closed=np.zeros(n,dtype=bool)
    closed[ids]=True
    closed[edgeparts[count!=2]]=False
    good=closed.copy()
    good[edgeparts[same]]=False
    me.calc_loop_triangles()
    tri=array(me.loop_triangles,'vertices',np.int32,3)
    volume=np.zeros(n)
    flat=0
    for chunk in range(0,len(tri),64000):
        indices=tri[chunk:chunk+64000]
        roots=idx[indices[:,0]]
        a,b,c=xyz[indices].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        flat+=int(np.all(cross==0,axis=1).sum())
        np.add.at(volume,roots,np.einsum('ij,ij->i',a-xyz[roots],cross)/6)
    inside=good & (volume < -1e-14)
    out={'非植被连通件':len(ids),'双面共边同向':int(same.sum()),
         '闭合朝向冲突件':int((closed&~good).sum()),'闭合可判件':int(good.sum()),
         '闭合内翻件':int(inside.sum()),'闭合近零体积件':int((good&(abs(volume)<=1e-14)).sum()),
         '零面积渲染三角形':flat}
    if same.any():out['同向共边例']=np.flatnonzero(same)[:8].tolist()
    if inside.any():out['内翻面例']=np.flatnonzero(inside[parts])[:8].tolist()
    return out

def coincidence(xyz,loops,start,sizes,normals,materials):
    """Exact coincident polygon candidates of every size, including beam caps."""
    xyz[xyz==0]=0.
    ids=np.unique(rows(xyz),return_inverse=True)[1].reshape(-1)
    if not len(ids) or len(ids)==ids.max()+1:return []
    ids=ids[loops]
    result=[]
    for k in np.unique(sizes):
        ix=np.flatnonzero(sizes==k)
        if ix.size<2:continue
        vert=ids[start[ix,None]+np.arange(k)]
        key=rows(np.sort(vert,axis=1).astype('i4'))
        order=np.argsort(key,kind='stable')
        dupe=np.flatnonzero(key[order[1:]]==key[order[:-1]])
        if not dupe.size:continue
        for i,j in zip(ix[order[dupe]],ix[order[dupe+1]]):
            d=float(normals[i]@normals[j])
            side='同向' if d>.9999 else '背向' if d<-.9999 else '退化或其他'
            result.append((side+('同材' if materials[i]==materials[j] else '异材'),int(i),int(j)))
    return result

def material_sets():
    wall=set()
    uv=set()
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for node in m.node_tree.nodes:
            if node.type!='TEX_BRICK' or not node.inputs['Vector'].is_linked:continue
            origin=node.inputs['Vector'].links[0].from_node
            if origin.type=='COMBXYZ' or m.get('按面米制')=='立面':wall.add(m.name)
            if origin.type=='UVMAP' and origin.uv_map=='米制展开':uv.add(m.name)
    return wall,uv

def inspect(mesh,wall,uv):
    xyz=array(mesh.vertices,'co',np.float32,3)
    loops=array(mesh.loops,'vertex_index')
    ed=array(mesh.edges,'vertices',np.int32,2)
    el=array(mesh.loops,'edge_index')
    ec=np.bincount(el,minlength=len(ed))
    area=array(mesh.polygons,'area',np.float32).astype(float)
    n=array(mesh.polygons,'normal',np.float32,3).astype(float)
    start=array(mesh.polygons,'loop_start')
    sizes=array(mesh.polygons,'loop_total')
    mats=array(mesh.polygons,'material_index')
    record={'网格':mesh.name,'面':len(area),'顶点':len(xyz),'边':len(ed),'单面边':int((ec==1).sum()),
            '过度共边':int((ec>2).sum()),'孤立边':int((ec==0).sum()),
            '孤立顶点':int((np.bincount(ed.ravel(),minlength=len(xyz))==0).sum()),
            '零面积':int((area<=0).sum()),'无效坐标':int((~np.isfinite(xyz)).sum()),
            '有UV':int(bool(mesh.uv_layers))}
    # Exact overlap within architectural, hardscape or scenery batches. Botanical
    # prototypes deliberately retain double-sided foliage and don't enter this test.
    if not mesh.name.startswith(('BOT_','PRX_')):
        record.update(winding(mesh,xyz,ed,loops,el,ec,start))
        dup=coincidence(xyz,loops,start,sizes,n,mats)
        if dup:
            record.update(Counter(k for k,_,_ in dup))
            record['重合候选']=len(dup)
            record['重合例']=dup[:8]
    for field,allowed in [('垂面',wall),('展开',uv)]:
        mask=np.isin(mats,[i for i,x in enumerate(mesh.materials) if x and x.name in allowed])
        if not mask.any():continue
        if field=='垂面':
            mask&=abs(n[:,2])<.01
            a=area[mask]
            x,y=n[mask,:2].T
            # Width factor of the original world-XY interpolation on a wall tangent.
            speed=abs(abs(x)*x-(1-abs(x))*y)
            record['竖壁毛面积_m2']=float(a.sum())
            record['旧映射缩率超10%_m2']=float(a[speed<.9].sum())
        else:
            record['展开面']=int(mask.sum())
            layer=mesh.uv_layers.get('米制展开')
            if layer is None:
                record['缺映射面']=int(mask.sum())
                continue
            coords=array(layer.uv,'vector',np.float32,2).astype(float)
            record['非有限UV']=int((~np.isfinite(coords)).sum())
            indices=np.flatnonzero(np.repeat(mask,sizes))
            ends=start+sizes-1
            nxt=np.arange(len(loops))+1
            nxt[ends]=start
            j=nxt[indices]
            lengths=np.linalg.norm(xyz[loops[indices]].astype(float)-xyz[loops[j]],axis=1)
            uv_lengths=np.linalg.norm(coords[indices]-coords[j],axis=1)
            sel=lengths>=.02
            errors=np.abs(uv_lengths[sel]/lengths[sel]-1)
            record['展开复核边']=int(len(errors))
            record['边长偏差超2%']=int((errors>.02).sum())
            record['边长偏差超10%']=int((errors>.1).sum())
            record['最大边长偏差']=round(float(errors.max(initial=0)),6)
    return record

def audit():
    scene=bpy.context.scene
    wall,uv=material_sets()
    rec=[inspect(m,wall,uv) for m in bpy.data.meshes]
    total=Counter()
    for row in rec:
        total.update({k:v for k,v in row.items() if isinstance(v,(int,float)) and k!='最大边长偏差'})
    for k in ('同向同材','同向异材','背向同材','背向异材','重合候选','缺映射面','非有限UV','展开面','边长偏差超2%','边长偏差超10%'):total.setdefault(k,0)
    for k,v in total.items():
        if isinstance(v,float):total[k]=round(v,4)
    bylayer={}
    for layer in scene.view_layers:
        objs=[o for o in layer.objects if o.type=='MESH' and not o.hide_viewport]
        bylayer[layer.name]={'渲染':bool(layer.use),'网格对象':len(objs),'实例展开面':sum(len(o.data.polygons) for o in objs),
                              '独立面':sum(len(m.polygons) for m in {o.data for o in objs})}
    info={'版本':scene.get('精修版本'),'源文件':Path(bpy.data.filepath).name,
          '文件SHA256':hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest(),
          '汇总':dict(total),'视图层':bylayer,'材质':{'总数':len(bpy.data.materials),'立面砖材':len(wall),'米制砖材':len(uv)},
          '说明':'零面积、未接边顶点、单边超两面统计全部独立网格。对非 BOT_、PRX_ 网格按面角数和各顶点精确位置排序，比较同一网格内相邻记录。包括三角、四边及多边面。背向面可能为相接构件的端盖。不检测跨网格或部分搭接。单面边包括叶片、水面与开敞细部。面积为未消隐的竖直壁面毛面积。UV 边长按展开材质中 2 cm 以上的面边用米比对。旧映射缩率为在当前几何上模拟 1.0.0 算法的结果。',
          '朝向判读':'除 BOT_ 植被及 PRX_ 预览原型外，逐独立网格按共享顶点划分连通件。检查恰有两个邻面的边是否反向使用，对所有边恰有两个邻面且方向一致的构件按 Blender 渲染三角剖分计算有向体积，负体积筛为内翻候选。近零阈值为 1e-14 局部单位³。零面积渲染三角形按实际浮点坐标叉积为零计数。未应用修改器，不合并相邻构件，未推定内部空腔或单层面的朝向。',
          '网格记录':rec}
    print(json.dumps({k:v for k,v in info.items() if k not in ('网格记录','说明')},ensure_ascii=False),flush=True)
    return info

if __name__=='__main__':
    result=audit()
    path=ROOT/'reports'/(result['版本']+'_拓扑与贴图.json')
    path.write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
    if result['版本']=='1.1.0':
        issues={k:result['汇总'][k]for k in ('零面积','孤立顶点','孤立边','过度共边','无效坐标','双面共边同向',
            '闭合朝向冲突件','闭合内翻件','闭合近零体积件','零面积渲染三角形','同向同材','同向异材',
            '非有限UV','缺映射面','边长偏差超2%') if result['汇总'][k]}
        assert not issues,issues
