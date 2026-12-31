"""Connect coincident half edges of procedural flat patches before unwrapping.

No epsilon weld. Both faces must have wholly private vertices. No branches,
stacked edges, smooth shading, modifier stacks, UVs or authored data. Check
every corner and render triangle, then re-check the stored patches on load.
"""
import hashlib
import json
from pathlib import Path
import numpy as np

from mesh_health import array,component_ids,rows

ROOT=Path(__file__).resolve().parents[1]
TAG='共边拼合片'
HALL='ME_致美楼｜白色波浪挑檐与屋面肋'
DINING='ME_南侧食堂｜起伏金属屋盖与西檐吊顶'
ROOFS={HALL:(226,452),DINING:(3768,7536)}


def following(sizes):
    end=np.cumsum(sizes)
    nxt=np.arange(int(end[-1]),dtype='i4')+1
    nxt[end-1]-=sizes
    return nxt


def pair_edges(a,b):
    k=rows(np.column_stack((np.minimum(a,b),np.maximum(a,b))))
    order=np.argsort(k,kind='stable')
    same=k[order[1:]]==k[order[:-1]]
    hit=np.flatnonzero(same&~np.r_[same[1:],False]&~np.r_[False,same[:-1]])
    return order[hit],order[hit+1]


def endpoints(a,nxt,i,j):
    return np.concatenate((np.column_stack((a[i],a[nxt[j]])),np.column_stack((a[j],a[nxt[i]]))))


def inspect(me):
    """Reconstruct the marked patches from mesh indices, independent of pair selection."""
    mask=array(me.attributes[TAG].data,'value',np.bool_)
    sizes=array(me.polygons,'loop_total')
    keep=np.repeat(mask,sizes)
    corners=array(me.loops,'vertex_index')
    xyz=array(me.vertices,'co',np.float32,3)
    selected=corners[keep]
    distinct,vi=np.unique(selected,return_inverse=True)
    assert not np.isin(corners[~keep],distinct).any(),me.name
    vi=vi.ravel().astype('i4')
    xyz=xyz[distinct]
    nxt=following(sizes[mask])
    b=vi[nxt]
    assert np.all(vi!=b)
    i,j=pair_edges(vi,b)
    assert np.all((vi[i]==b[j])&(vi[j]==b[i])),me.name
    boundary=np.ones(len(vi),bool)
    boundary[i]=boundary[j]=False
    # If an undirected edge occurs three or more times pair_edges omits it.
    # Confirm that all remaining half-edges are true boundary edges.
    k=rows(np.column_stack((np.minimum(vi,b),np.maximum(vi,b))))
    assert len(np.unique(k))==len(vi)-len(i),me.name
    # Corner links have degree <=2. There must be exactly one fan (chain
    # or cycle) per vertex, with either zero or one outgoing boundary edge.
    ids=np.arange(len(vi),dtype='i4')
    fans=component_ids(len(vi),endpoints(ids,nxt,i,j))
    assert len(np.unique(fans))==len(xyz) and np.all(vi[fans]==vi),me.name
    assert np.bincount(vi[boundary]).max(initial=0)<=1,me.name
    roots=component_ids(len(xyz),np.column_stack((vi,b)))
    components=np.unique(roots)
    closed=np.zeros(len(xyz),bool)
    closed[components]=True
    closed[roots[vi[boundary]]]=False
    me.calc_loop_triangles()
    owner=array(me.loop_triangles,'polygon_index')
    tri=array(me.loop_triangles,'vertices',np.int32,3)[mask[owner]]
    tri=np.searchsorted(distinct,tri)
    idx=roots[tri[:,0]]
    a,b,c=xyz[tri].astype(float).transpose((1,0,2))
    normal=np.cross(b-a,c-a)
    assert np.all(np.any(normal!=0,axis=1))
    signed=np.einsum('ij,ij->i',a-xyz[roots[tri[:,0]]],normal)/6.
    volume=np.bincount(idx,weights=signed,minlength=len(xyz))
    assert np.all(volume[closed]>1.e-14),(me.name,volume[closed][volume[closed]<=1.e-14][:6])
    digest=hashlib.sha256()
    for buf in (np.flatnonzero(mask).astype('<i4'),sizes[mask],vi,xyz,tri.astype('<i4'),
                array(me.polygons,'material_index')[mask],array(me.polygons,'use_smooth',np.bool_)[mask]):
        digest.update(np.ascontiguousarray(buf).tobytes())
    result={'面':int(mask.sum()),'原顶点':len(vi),'拼合顶点':len(xyz),'减少顶点':len(vi)-len(xyz),
            '反向共边':len(i),'外露边':int(boundary.sum()),'连通片':len(components),
            '闭合件':int(closed.sum()),'闭合有向体积_m3':round(float(volume[closed].sum()),8),
            '三角片':len(tri),'片面几何SHA256':digest.hexdigest()}
    if me.name in ROOFS:
        assert ROOFS[me.name]==(result['面'],len(i)) and len(components)==1 and closed.sum()==1,me.name
        assert not boundary.any() and len(xyz)-len(i)+result['面']==2,me.name
        if me.name==DINING:
            # Same plan and chord on both skins. Use vertical thickness,
            # not normal thickness, for the independent volume integral.
            expected=43.40*46.73*.442
            result['平面乘竖厚_m3']=round(expected,8)
            result['体积差_m3']=round(abs(result['闭合有向体积_m3']-expected),8)
            assert result['体积差_m3']<.001
    return result


def stitch(me):
    if not me.name.startswith('ME_') or me.uv_layers or me.has_custom_normals or me.shape_keys or me.color_attributes:return
    if not me.polygons or TAG in me.attributes:return
    sizes=array(me.polygons,'loop_total')
    starts=array(me.polygons,'loop_start')
    vi=array(me.loops,'vertex_index')
    multiplicity=np.bincount(vi,minlength=len(me.vertices))
    smooth=array(me.polygons,'use_smooth',np.bool_)
    single=(np.maximum.reduceat(multiplicity[vi],starts)==1)&~smooth
    if single.sum()<2:return
    xyz=array(me.vertices,'co',np.float32,3)
    xyz[xyz==0]=0
    common=np.unique(rows(xyz),return_inverse=True)[1].ravel()
    if len(xyz)==common.max()+1:return
    nxt=following(sizes)
    a=common[vi].astype('i4')
    b=a[nxt]
    i,j=pair_edges(a,b)
    owner=np.repeat(np.arange(len(sizes),dtype='i4'),sizes)
    candidate=single[owner[i]]&single[owner[j]]&(owner[i]!=owner[j])
    reverse=(a[i]==b[j])&(a[j]==b[i])
    assert not (candidate&~reverse).any(),(me.name,'孤面相邻边同向',int((candidate&~reverse).sum()))
    if not candidate.any():return
    i,j=i[candidate],j[candidate]
    normals=array(me.polygons,'normal',np.float32,3)
    assert np.all(np.einsum('ij,ij->i',normals[owner[i]],normals[owner[j]])>-.999),me.name
    weld=component_ids(len(xyz),endpoints(vi,nxt,i,j))
    assert np.array_equal(xyz,xyz[weld])
    vertices,index=np.unique(weld,return_inverse=True)
    index=index.ravel().astype('i4')
    mapped=index[vi]
    faces=[tuple(p) for p in np.split(mapped,np.cumsum(sizes)[:-1])]
    mids=array(me.polygons,'material_index')
    mask=np.zeros(len(sizes),bool)
    mask[owner[i]]=mask[owner[j]]=True
    me.calc_loop_triangles()
    tri=index[array(me.loop_triangles,'vertices',np.int32,3)]
    source=array(me.loop_triangles,'polygon_index')
    me.clear_geometry()
    me.from_pydata(xyz[vertices].tolist(),[],faces)
    me.polygons.foreach_set('material_index',mids)
    me.polygons.foreach_set('use_smooth',smooth)
    attr=me.attributes.new(TAG,'BOOLEAN','FACE')
    attr.data.foreach_set('value',mask)
    me.update()
    assert np.array_equal(array(me.vertices,'co',np.float32,3)[array(me.loops,'vertex_index')],xyz[vi]),me.name
    assert np.array_equal(array(me.polygons,'loop_total'),sizes)
    assert np.array_equal(array(me.polygons,'material_index'),mids)
    assert np.array_equal(array(me.polygons,'use_smooth',np.bool_),smooth)
    me.calc_loop_triangles()
    assert np.array_equal(array(me.loop_triangles,'vertices',np.int32,3),tri),me.name
    assert np.array_equal(array(me.loop_triangles,'polygon_index'),source)
    record=inspect(me)
    assert record['反向共边']==len(i) and record['减少顶点']==len(xyz)-len(vertices),me.name
    return record


def summarize(stage,items):
    assert (set(items)&set(ROOFS))==(set() if stage=='white' else set(ROOFS)),stage
    return {'阶段':stage,'涉及网格':len(items),
        **{k:sum(r[k] for r in items.values()) for k in ('面','三角片','反向共边','减少顶点','闭合件','外露边')},
        '屋盖':{name:items[name] for name in ROOFS if name in items},
        '明细':dict(sorted(items.items()))}


def apply(scene,write=True):
    stage=scene['构建阶段']
    items={}
    meshes={o.data for o in scene.objects if o.type=='MESH' and (o.modifiers or o.vertex_groups)}
    for ob in scene.objects:
        if ob.type!='MESH' or ob.data in meshes:continue
        me=ob.data
        meshes.add(me)
        value=stitch(me)
        if value:items[me.name]=value
    result=summarize(stage,items)
    result['做法']='只拼接同一生成网格内各自独立、平直着色、整边精确同位、双面反向且仅有一对的面片。没有合并只共用一点、相近但不同位、带修改器或顶点组的构件。逐角检查坐标、面顺序、材质索引、平滑标志与保留三角片。面属性“共边拼合片”标记拼合范围。回读核验单环或开链顶点扇、双面边方向和闭合件有向体积。开放的标线、叶片和面材保留外露边。体积仅指所标闭合片的几何体积。'
    if write:
        path=ROOT/'reports'/('共边拼合_'+stage+'.json')
        path.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('SHEETS',stage,len(items),result['反向共边'],result['减少顶点'],flush=True)
    return result


def read_back(scene):
    items={ob.data.name:inspect(ob.data) for ob in scene.objects
           if ob.type=='MESH' and TAG in ob.data.attributes}
    return summarize(scene['构建阶段'],items)
