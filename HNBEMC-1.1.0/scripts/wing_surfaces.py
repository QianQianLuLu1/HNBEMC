"""Read the actual rendered triangles near the seams of separate building objects.

The main check uses the open scene. To archive the pre-repair development state
once, run with Blender and give both the old .blend and its check_final.json.
"""
from pathlib import Path
import hashlib
import itertools
import json
import sys
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from mesh_health import array,component_ids

MARGIN=.2
BASE='1.1.0_楼翼修改前.json'


def boxes(extents):
    for i,j in itertools.combinations(sorted(extents),2):
        a,b=(np.array(extents[k]['包围盒_m']) for k in (i,j))
        gaps=np.minimum(a[:,1],b[:,1])-np.maximum(a[:,0],b[:,0])
        if gaps.min()>=-MARGIN:yield i,j


def closed_hips(me,xyz,tri,owners):
    """Count oriented five-face hips, independently of indexing order."""
    edges=array(me.edges,'vertices',np.int32,2)
    labels=component_ids(len(xyz),edges)
    ids=labels[tri[:,0]]
    counts=np.bincount(ids,minlength=len(labels))
    verts=np.bincount(labels,minlength=len(labels))
    result=[]
    for root in np.flatnonzero((counts==8)&(verts==6)):
        loc=np.flatnonzero(ids==root)
        pp=np.unique(owners[loc])
        if len(pp)!=5:continue
        if not all(me.materials[me.polygons[k].material_index].name=='MAT_oldRoof' for k in pp):continue
        fs=tri[loc]
        e=np.column_stack((fs.ravel(),np.roll(fs,-1,axis=1).ravel()))
        directed={tuple(pair) for pair in e.tolist()}
        assert len(directed)==24 and directed=={(b,a) for a,b in directed}
        p=xyz[fs].astype(float)
        a,b,c=(p-p[0,0]).transpose(1,0,2)
        vol=float(np.einsum('ij,ij->',a,np.cross(b,c))/6.)
        assert vol>1
        result.append({'面序号':pp.tolist(),'体积_m3':round(vol,6)})
    return result


def collect(obs,extents,stage):
    peers={i:set() for i in extents}
    for a,b in boxes(extents):
        peers[a].add(b)
        peers[b].add(a)
    checks={}
    patches={}
    hips={}
    total=0
    for i in sorted(extents):
        row=extents[i]
        ob=obs[row['对象']]
        assert ob.type=='MESH' and not (ob.parent or ob.constraints or ob.modifiers),ob.name
        assert ob.rotation_mode=='XYZ' and not any(ob.rotation_euler) and all(s==1 for s in ob.scale)
        assert not any(ob.delta_location) and not any(ob.delta_rotation_euler) and all(s==1 for s in ob.delta_scale)
        me=ob.data
        xyz=array(me.vertices,'co',np.float32,3)+np.array(ob.location,dtype='f4')
        bounds=np.stack([xyz.min(0),xyz.max(0)],axis=1)
        assert np.max(abs(bounds-np.array(row['包围盒_m'])))<.0001,(i,bounds,row)
        me.calc_loop_triangles()
        tri=array(me.loop_triangles,'vertices',np.int32,3)
        owners=array(me.loop_triangles,'polygon_index')
        tag=hashlib.sha256(xyz.tobytes())
        tag.update(tri.tobytes())
        checks[i]={'对象':ob.name,'包围盒_m':row['包围盒_m'],'三角数':len(tri),'顶点与三角索引SHA256':tag.hexdigest()}
        total+=len(tri)
        if stage!='white' and i in ('1318424838','1318424839','1318424860','645821113'):
            hips[i]=closed_hips(me,xyz,tri,owners)
        if not peers[i]:continue
        pts=xyz[tri]
        lo=pts.min(1)
        hi=pts.max(1)
        keep=np.zeros(len(tri),dtype=bool)
        for other in sorted(peers[i]):
            x,y=np.array(extents[other]['包围盒_m']).T
            keep|=((lo<=y+MARGIN)&(hi>=x-MARGIN)).all(axis=1)
        if i in ('677620783','1318424858'):
            # Include the whole projecting frame, even where it is above
            # or in front of the adjacent low roof.
            keep|=((lo<=[-128.90,121.85,18.4])&(hi>=[-137.0,114.29,12.82])).all(axis=1)
        vs,local=np.unique(tri[keep],return_inverse=True)
        ix=array(me.polygons,'material_index')[owners[keep]]
        patches[i]={'顶点_m':xyz[vs].astype(float).round(8).tolist(),
                    '材质槽':{str(k):me.materials[k].name.removeprefix('MAT_') for k in np.unique(ix)},
                    '三角面':np.column_stack((local.reshape(-1,3),np.flatnonzero(keep),owners[keep],ix)).tolist()}
    return {'阶段':stage,'包围盒扩展_m':MARGIN,'主体三角数':total,'主体':checks,'闭合四坡顶':hips,
            '格式':'取邻接对象包围盒外扩 0.20 m 内的候选三角面，另留顶棚。每行按顺序记录三个局部顶点索引、存档三角序号、面序号、材质槽。索引均从 0 起。坐标为校园 XYZ 米。',
            '邻面':patches}


def encode(data):
    return (json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode()


def record(scene,extent,stage):
    data=collect(scene.objects,extent,stage)
    buffer=encode(data)
    out=ROOT/'reports/几何记录'/f'wings_{stage}.json'
    out.write_bytes(buffer)
    return {'记录':out.name,'SHA256':hashlib.sha256(buffer).hexdigest(),'主体三角数':data['主体三角数'],
            '包围盒邻接对数':len(list(boxes(extent))),'四坡顶闭合数':sum(map(len,data['闭合四坡顶'].values()))}


def snapshot(path,check):
    info=json.loads(check.read_bytes())
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    assert info['重开存档SHA256']==sha
    extent=info['建筑对象范围复核']
    names=[v['对象'] for v in extent.values()]
    with bpy.data.libraries.load(str(path),link=False)as(src,dst):
        assert set(names)<=set(src.objects)
        dst.objects=names.copy()
    obs={ob.name:ob for ob in dst.objects}
    data=collect(obs,extent,'final')
    data.update(存档SHA256=sha,基线='1.1.0 内部楼翼收口调整前。只保留与本项检查有关的网格记录。')
    dest=ROOT/'reports'/BASE
    if dest.exists():
        if encode(data)!=dest.read_bytes():raise ValueError('与原有基线不一致')
    else:dest.write_bytes(encode(data))
    print('ARCHIVED',len(data['主体']),len(data['邻面']),dest.stat().st_size)


if __name__=='__main__':
    paths=sys.argv[sys.argv.index('--')+1:]
    assert len(paths)==2
    snapshot(*(Path(p).resolve(strict=True) for p in paths))
