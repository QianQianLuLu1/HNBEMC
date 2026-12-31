"""Check stored profiled window components after all joining operations."""
from collections import Counter,defaultdict
import json
import numpy as np
from mathutils.bvhtree import BVHTree
from mesh_health import component_ids,array
from structural_seams import closed_fan
from frame_shell import BACK,PANEL,SLAT

def check_object(ob,prior):
    from detail_checks import xyz
    me=ob.data
    edges=array(me.edges,'vertices',np.int32,2)
    owner=component_ids(len(me.vertices),edges)
    slots=array(me.polygons,'material_index')
    vi=array(me.loops,'vertex_index')
    start=array(me.polygons,'loop_start')
    count=array(me.polygons,'loop_total')
    anchor=me.materials.find('MAT_'+BACK)
    assert anchor>=0,ob.name
    marks=np.flatnonzero(slots==anchor)
    assert len(marks)==len(prior) and (count[marks]==4).all(),(ob.name,len(marks),len(prior))
    part=owner[vi[start]]
    groups=part[marks]
    lookup={key:[]for key in groups}
    assert len(lookup)==len(marks)
    for i in np.flatnonzero(np.isin(part,groups)):lookup[part[i]].append(i)
    v=xyz(ob)
    old=np.asarray(prior)
    me.calc_loop_triangles()
    all_tri=array(me.loop_triangles,'vertices',np.int32,3)
    tgroup=owner[all_tri[:,0]]
    keep=np.isin(tgroup,groups)
    tri=all_tri[keep]
    sel=tgroup[keep]
    faces=defaultdict(list)
    for j,idx in enumerate(sel):faces[idx].append(j)
    a,b,c=v[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    alt=area/np.maximum.reduce([np.linalg.norm(x-y,axis=1)for x,y in [(a,b),(a,c),(b,c)]])
    barcode=[me.materials.find('MAT_'+name)for name in (SLAT,PANEL,'sillSand')]
    taken=set()
    rows=[]
    for mid,key in zip(marks,groups,strict=True):
        fs=lookup[key]
        outline=[tuple(vi[start[i]:start[i]+count[i]].tolist())for i in fs]
        face=vi[start[mid]:start[mid]+4]
        cuts=tri[faces[key]]
        ids=np.unique(cuts)
        assert closed_fan(outline) and len(ids)-sum(map(len,outline))//2+len(fs)==2,(ob.name,mid)
        p=v[ids]
        # The rear face is oriented inwards. The outside top two points on
        # its jambs reconstruct the front of the 100 mm datum box.
        corners=v[face]
        origin=corners.mean(0)
        axis=(corners[1]-corners[0]+corners[2]-corners[3])*.5
        width=float(np.linalg.norm(axis));height=float(np.ptp(corners[:,2]))
        axis/=width
        outside=np.array([axis[1],-axis[0],0])
        top=np.abs(p[:,2]-corners[:,2].max())<.00008
        rim=p[top& (np.abs(abs((p-origin)@axis)-width*.5)<.00008)]
        assert len(rim)==4,(ob.name,mid,len(rim))
        normal=(rim-origin)@outside
        datum=origin+outside*(float(normal.max())-.05)
        ds=np.linalg.norm(old[:,1:4]-datum,axis=1)
        i=ds.argmin()
        wd=abs(width-old[i,4]);hd=abs(height-old[i,5])
        assert i not in taken and max(ds[i],wd,hd)<.0001,(ob.name,mid,datum,old[i],ds[i])
        taken.add(i)
        # Independent triangle self-contact test. Localising the vertices to
        # the middle of the window avoids loss of precision in the BVH.
        local=p-origin
        ts=np.searchsorted(ids,cuts)
        tree=BVHTree.FromPolygons(local.tolist(),ts.tolist(),all_triangles=True)
        contacts=[(j,k)for j,k in tree.overlap(tree) if j<k and not (ts[j][:,None]==ts[k]).any()]
        r,s,t=local[ts].transpose(1,0,2)
        volume=np.einsum('ij,ij->',np.cross(r,s),t)/6
        assert volume>0,(ob.name,mid,volume)
        features=[int((slots[fs]==index).any())for index in barcode]
        rows.append([int(old[i,0]),int(mid),len(fs),len(ids),len(ts),len(contacts),
                     round(float(ds[i])*1000,6),round(float(max(wd,hd))*1000,6),
                     round(float(min(alt[faces[key]]))*1000,6),*features])
        if contacts and len(rows)<10:print('CROSS',ob.name,mid,contacts[:2])
    return rows

def readback(scene,subset=False):
    from detail_checks import ARCHIVE
    old=json.loads(ARCHIVE.read_bytes())['窗组']
    candidates={ob.name:ob for ob in scene.objects if ob.type=='MESH' and ob.data.materials.find('MAT_'+BACK)>=0}
    assert candidates and set(candidates)<=set(old['逐组']),set(candidates)-set(old['逐组'])
    if not subset:
        missing={k for k in old['逐组'] if k not in candidates}
        assert not missing or (scene['构建阶段']=='detail' and missing=={'SM_学生社区｜服务窗与蓝色挑檐'}),missing
    rows={name:check_object(candidates[name],old['逐组'][name])for name in sorted(candidates)}
    items=np.array([r for group in rows.values()for r in group])
    totals=items.sum(0).astype(int).tolist()
    out={'对象':len(rows),'闭合窗组':len(items),'面':totals[2],'顶点':totals[3],'三角形':totals[4],
         '内部非邻面相交三角对':totals[5],'基准中心最大差_mm':float(items[:,6].max()),
         '宽高最大差_mm':float(items[:,7].max()),'三角形最短高_mm':float(items[:,8].min()),
         '带百叶':totals[9],'带开启扇':totals[10],'带一体窗台':totals[11],
         '对应改前六件间穿入对数':sum(r[-1]for k in rows for r in old['逐组'][k])}
    print('SASH',out,flush=True)
    if not subset:
        assert not totals[5] and out['三角形最短高_mm']>0
    return {**out,'逐组字段':['改前起始面','本版后衬面','面','顶点','三角形','内部非邻面相交三角对',
                    '基准中心差_mm','宽高差最大值_mm','三角形最短高_mm','百叶','开启扇','一体窗台'],
            '逐组':rows,'说明':'按专用后衬面找到网格连通件，核对每边双向成对、每点邻面成环、欧拉示性数 2、正体积及无共同顶点三角形的相交。按原后衬前面向后 50 毫米恢复定位中心，按对象一一匹配。修改前统计盒体对，本版检验连续壳体，计数口径不同。只查通用窗组内部，未覆盖与外墙、空调、其他窗及专用幕墙间的相交。'}
