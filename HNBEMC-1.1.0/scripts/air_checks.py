"""Measure both historical integrated equipment and the linked assembly on disk."""
import hashlib
import json
import sys
from collections import Counter,defaultdict
from pathlib import Path

import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from mesh_health import array,component_ids
from detail_checks import xyz,stamp

ORIGINAL=ROOT/'reports/1.1.0_外机修改前.json'
EPS=.0001


def triangles(ob,keep=None):
    me=ob.data
    me.calc_loop_triangles()
    v=xyz(ob)
    idx=array(me.loop_triangles,'vertices',np.int32,3)
    if keep is not None:
        idx=idx[keep[array(me.loop_triangles,'polygon_index')]]
    t=v[idx]
    return t,t.min(1),t.max(1)


def select(data,p,axes):
    t,a,b=data
    r=np.array([1.11,1.11,.82])
    loc=((a<=p+r)&(b>=p-r)).all(1)
    return (t[loc]-p)@axes


def enters(t,lo,hi):
    """Triangle vs open box, axes and 9 edge-cross axes plus the face normal."""
    a=np.array(lo)+EPS
    b=np.array(hi)-EPS
    use=((t.min(1)<b)&(t.max(1)>a)).all(1)
    if not use.any():return 0
    q=t[use]-(a+b)/2.
    edge=np.roll(q,-1,axis=1)-q
    tests=[np.cross(edge[:,0:1],edge[:,1:2])]
    tests.extend(np.cross(edge,axis) for axis in np.eye(3))
    axis=np.concatenate(tests,axis=1)
    dist=abs(axis)@((b-a)/2.)
    proj=q@axis.transpose(0,2,1)
    hits=(proj.min(1)<=dist+1.e-12)&(proj.max(1)>=-dist-1.e-12)
    return int(hits.all(1).sum())


def prior(scene):
    record={}
    for ob in sorted(scene.objects,key=lambda o:o.name):
        if ob.type!='MESH' or 'osm_id' not in ob:continue
        me=ob.data
        i=me.materials.find('MAT_#C9C7B7')
        if i<0:continue
        names=[m.name for m in me.materials]
        slots=array(me.polygons,'material_index')
        starts=np.r_[array(me.polygons,'loop_start'),len(me.loops)]
        vi=array(me.loops,'vertex_index')
        v=xyz(ob)
        keep=np.ones(len(slots),bool)
        units=[]
        for a in np.flatnonzero((slots==i)&np.r_[True,slots[1:]!=slots[:-1]]):
            if a+124>len(slots) or names[slots[a+6]]!='MAT_#DDDDD4':continue
            assert np.all(slots[a:a+6]==i) and names[slots[a+116]]=='MAT_rainPipe'
            idx=vi[starts[a]:starts[a+124]]
            assert len(set(idx))==172
            keep[a:a+124]=False
            pt=v[vi[starts[a]:starts[a+1]]]
            x=pt[1]-pt[0]
            assert abs(np.linalg.norm(x)-.858)<EPS
            x/=np.linalg.norm(x)
            basis=np.array([x,(x[1],-x[0],0),(0,0,1)]).T
            box=v[np.unique(vi[starts[a]:starts[a+6]])]
            centre=box.mean(0)
            dim=np.ptp((box-centre)@basis,axis=0)
            assert max(abs(dim-[.858,.411,.574]))<EPS
            # Measure the vertical gap between the case and each steel shelf.
            gaps=[float(box[:,2].min()-v[vi[starts[a+r]:starts[a+r+6]],2].max()) for r in (18,36)]
            units.append((int(a),centre,basis,gaps))
        if not units:continue
        body=triangles(ob,keep)
        rows=[]
        for a,centre,basis,gaps in units:
            t=select(body,centre,basis)
            dims=np.array([.429,.2055,.287])
            rows.append([a,*np.round(centre,7).tolist(),*np.round(basis[:2,0],9).tolist(),
                         enters(t,-dims,dims),*np.round(np.array(gaps)*1000,5).tolist()])
        record[ob.name]=rows
    all_rows=sum(record.values(),[])
    assert len(record)==23 and len(all_rows)==907
    result={'存档SHA256':stamp(),'楼栋对象':len(record),'台数':len(all_rows),
            '独立面':124*len(all_rows),'独立顶点':172*len(all_rows),
            '箱体内有主体三角面的台数':sum(a[6]>0 for a in all_rows),
            '托臂与箱底脱开处数':sum(v>.1 for a in all_rows for v in a[7:]),
            '逐台字段':['起始面','旧柜心X_m','旧柜心Y_m','旧柜心Z_m','沿墙方向X','沿墙方向Y',
                    '进入柜内的主体三角面','左托面至柜底_mm','右托面至柜底_mm'],
            '说明':'本版外机拆分前存档。在各主体内剔除同类设备，逐台检索与六面各内缩 0.1 mm 后的长方体相交的主体三角形。托臂只比较横向托面与柜底的高度。只记录生成的通用外机，不含专门建模的机电构件。',
            '逐台':record}
    if ORIGINAL.exists():assert result==json.loads(ORIGINAL.read_bytes())
    else:ORIGINAL.write_bytes((json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n').encode())
    return result


def back_contact(t,plate):
    # Sample the plane within one backing pad and along its four edges.
    flat=t[(abs(t[:,:,1])<EPS).all(1)]
    good=-np.cross(flat[:,1]-flat[:,0],flat[:,2]-flat[:,0])[:,1]>.00001
    p=flat[good][:,:,[0,2]]
    assert len(p),'背板无朝外支承面'
    pts=np.array([[x,z]for x in np.linspace(*plate[:,0],5)for z in np.linspace(*plate[:,2],7)])
    a,b,c=p.transpose(1,0,2)
    matrix=np.stack([b-a,c-a],2)
    q=np.linalg.inv(matrix)@(pts-a[:,None]).transpose(0,2,1)
    r=np.concatenate([(1.-q.sum(1))[:,None],q],axis=1)
    use=(r>=-.000001).all(1)
    assert use.any(0).all(),('背板缺少接触点',plate,use.any(0).sum())
    return float(abs(flat[good][use.any(1),:,1]).max())


def inspect(scene):
    archive=json.loads(ORIGINAL.read_bytes())
    hosts=defaultdict(list)
    for ob in scene.objects:
        if ob.type=='MESH' and ob.name.startswith('AC_'):
            hosts[ob.parent.name].append(ob)
    assert set(hosts)==set(archive['逐台'])
    shared={o.data for group in hosts.values()for o in group}
    assert len(shared)==1
    me=next(iter(shared))
    co=array(me.vertices,'co',np.float32,3).astype(float)
    assert me.name=='ME_外墙设备｜分体式外机'
    # Case, return sleeve, two brackets with four rubber pads. Read
    # component bounds from saved vertices, not the solver dimensions.
    ids=component_ids(len(co),array(me.edges,'vertices',np.int32,2))
    components=[co[ids==k]for k in sorted(set(ids))]
    assert len(components)==28
    def bounds(v):
        v=v*[1,-1,1]
        return np.array([v.min(0),v.max(0)])
    box=bounds(components[0])
    full=bounds(co)
    assert abs(full[0,1])<1.e-7
    plates=[]
    pads=[]
    for k in (2,5):
        back=components[k]
        hit=back[abs(back[:,1])<1.e-7]
        assert len(hit)==4
        plates.append(bounds(hit))
        load_face=back[(back[:,1]<-.04)&(back[:,2]>-.28)]
        assert len(load_face)==4 and np.ptp(load_face[:,2])<.000001
        contact=bounds(load_face)
        for r in (k+1,k+2):
            lo,hi=bounds(components[r])
            assert max(abs(hi[2]-box[0,2]),abs(lo[2]-contact[1,2]))<1.e-6
            assert np.all(lo[:2]>np.maximum(contact[0],box[0])[:2]) and np.all(hi[:2]<np.minimum(contact[1],box[1])[:2])
            pads.append(r)
    used=[]
    rows={}
    for name,objects in sorted(hosts.items()):
        body=triangles(scene.objects[name])
        records=[]
        previous=archive['逐台'][name]
        group=sorted(objects,key=lambda o:o['楼内外机编号'])
        assert len(group)==len(previous)
        for i,(ob,old) in enumerate(zip(group,previous),1):
            assert ob['楼内外机编号']==i and not ob.modifiers
            mat=np.array(ob.matrix_world,dtype=float)
            p=mat[:3,3]
            size=float(ob.scale.x)
            axes=mat[:3,:3]@np.diag([1,-1,1])/size
            assert np.max(abs(axes.T@axes-np.eye(3)))<.000001
            assert np.linalg.norm(axes[:2,0]-old[4:6])<.00008 and np.allclose(axes[:,2],[0.,0.,1.])
            t=select(body,p,axes)
            cab=enters(t,*(box*size))
            all_hits=enters(t,*(full*size))
            assert not all_hits,(name,i,cab,all_hits)
            plane=max(back_contact(t,s*size)for s in plates)
            c=p+axes@box.mean(0)*size
            displacement=np.linalg.norm(c-old[1:4])
            u,v=full*size
            corner=np.array([[x,y,z]for x in (u[0],v[0])for y in (u[1],v[1])for z in (u[2],v[2])])@axes.T+p
            used.append((ob.name,corner,axes))
            records.append([ob.name,*np.round(c,7).tolist(),round(size,4),round(float(displacement),6),
                cab,all_hits,round(plane*1000,6),ob['支承材质代号'],*list(ob['分组与层序'])])
        rows[name]=records
    # Exact SAT for vertical boxes in arbitrary horizontal orientations.
    mn=np.array([a.min(0)for _,a,_ in used])
    mx=np.array([a.max(0)for _,a,_ in used])
    tested=0
    for j,(name,u,frame) in enumerate(used):
        close=np.flatnonzero(((mn[:j]<mx[j])&(mx[:j]>mn[j])).all(1))
        for i in close:
            key,v,other=used[i]
            dirs=np.hstack([frame,other[:,:2]])
            a,b=u@dirs,v@dirs
            sep=np.minimum(a.max(0),b.max(0))-np.maximum(a.min(0),b.min(0))
            assert min(sep)<=EPS,(key,name,sep)
            tested+=1
    result=sum(rows.values(),[])
    return {'旧记录SHA256':hashlib.sha256(ORIGINAL.read_bytes()).hexdigest(),
            '楼栋对象':len(rows),'台数':len(result),'独立面':len(me.polygons),'独立顶点':len(me.vertices),
            '共享网格':len(shared),'每台闭合部件':len(components),'减振垫':len(pads)*len(result),
            '背板数':len(plates)*len(result),'背板平面偏差上界_mm':max(r[8]for r in result),
            '箱体内有主体三角面的台数':sum(r[6]>0 for r in result),'整机包围盒内有主体三角面的台数':sum(r[7]>0 for r in result),
            '柜心位移最大_m':max(r[5]for r in result),'柜心位移超1m':sum(r[5]>1 for r in result),
            '实例候选对':tested,'实例间有向包围盒穿入':0,
            '尺度分布':dict(sorted(Counter(str(r[4])for r in result).items())),
            '逐台字段':['实例名','柜心X_m','柜心Y_m','柜心Z_m','整体尺度','柜心位移_m','进入柜内的主体三角面',
                    '进入整机包围盒的主体三角面','背板平面偏差上界_mm','支承材质代号','叠放组台数','组内层序'],
            '说明':'按同一楼体内的生成顺序配对。通用柜体及整机有向包围盒六面各内缩 0.1 mm 后与本楼主体三角面作分离轴检查，另查实例间有向包围盒。每张背板按 5×7 点核对局部墙面接触，另查四块减振垫上下标高与平面范围。未测现场型号、承载力或通风要求，未排除跨建筑附属件和实体完全包含。柜心位移反映改模幅度。','逐台':rows}


if __name__=='__main__' and 'prior' in sys.argv:
    r=prior(bpy.context.scene)
    print({k:v for k,v in r.items()if k!='逐台'})
