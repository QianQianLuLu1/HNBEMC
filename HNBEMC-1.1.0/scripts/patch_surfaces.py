"""Identify the saved surfaces at 49 sample locations in each colour window.

Use the input pixel rays. Never move a crop, camera or sample to make the
dominant geometry agree with the label. The colour metric uses every pixel
and does not use the grid labels as masks.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'scripts'))
from multiview import direction,along
from sample_areas import PATCHES

N=7
RANGE=1500.


def windows(poses):
    n=0
    for k,(width,areas) in PATCHES.items():
        for name,*coords in areas:
            n+=1
            box=[round(t*poses[k]['size'][0]/width) for t in coords]
            yield k,'c'+str(n),name,box


def pixel(box,index):
    a,b,c,d=box
    return a+(index%N+.5)*(c-a)/N,b+(index//N+.5)*(d-b)/N


def identify(rows):
    result=[]
    for r in rows:
        fields=[(r[k+'提前_m'],r[k+'命中'])for k in ('场景','植物') if r.get(k+'命中')]
        if fields:
            gap,(name,poly,material)=max(fields)
            result.append((name,material,poly,round(r['视线长度_m']-gap,5)))
        else:result.append(('','',None,None))
    return result


def encode(hits):
    counts=Counter((name,mat) for name,mat,_,_ in hits)
    ordered=sorted(counts,key=lambda m:(-counts[m],m))
    index={q:j for j,q in enumerate(ordered)}
    return {'材质分组':[[*key,counts[key]]for key in ordered],
            '布点':[[index[a,b],p,d]for a,b,p,d in hits]}


def checked(poses,data,digest):
    if not (data['存档SHA256']==digest and data['区域数']==56 and data['方向数']==8
            and data['网格边长']==N and data['射线数']==56*N*N and data['回投最大分量差_px']<.01):
        raise ValueError('取色表面与存档不符')
    result={}
    for (k,code,label,box),area in zip(windows(poses),data['区域'],strict=True):
        groups,hits=area['材质分组'],area['布点']
        if (area['机位'],area['编号'],area['区域'],area['原片像素范围'])!=(k,code,label,box):
            raise ValueError(('取色范围或编号',code))
        counts=Counter(h[0]for h in hits)
        if (len(hits)!=N*N or set(counts)!=set(range(len(groups))) or
                any(counts[i]!=q[2]for i,q in enumerate(groups))):
            raise ValueError(('表面分组与样点数',code))
        for idx,f,d in hits:
            if groups[idx][0]:
                if not (isinstance(f,int) and f>=0 and 0<d<=RANGE):
                    raise ValueError(('交点距离或面号',code))
            elif f is not None or d is not None:raise ValueError(('无交点',code))
        result[k,code]={'groups':groups,'hits':hits}
    if len(result)!=56:raise ValueError('缺少取色区')
    return result


def run(test=False):
    import bpy
    from check_sightlines import trace
    from projection_audit import blender_camera
    scene=bpy.context.scene
    poses=json.loads((ROOT/'data/photo_poses.json').read_bytes())
    areas=list(windows(poses))
    rows=[]
    dims=scene.render.resolution_x,scene.render.resolution_y
    last=None
    errors=[]
    try:
        for key,code,label,box in areas:
            pose=poses[key]
            origin=list(scene.objects['REF_'+key].matrix_world.translation)
            if key!=last:
                project=blender_camera(scene,key,pose['size'])
                last=key
            for j in range(N*N):
                xy=pixel(box,j)
                aim=along(origin,RANGE,direction(pose,xy))
                back=project(aim)
                errors.append(max(abs(a-b)for a,b in zip(xy,back,strict=True)))
                rows.append({'机位原点_m':origin,'工程坐标_m':aim})
    finally:scene.render.resolution_x,scene.render.resolution_y=dims
    assert max(errors)<.01,max(errors)
    print('PATCHES',len(rows),max(errors),flush=True)
    stats=trace(scene,rows,False,nearest=False)
    entries=[]
    for j,(key,code,label,box) in enumerate(areas):
        block=rows[j*N*N:(j+1)*N*N]
        data=encode(identify(block))
        entries.append({'机位':key,'编号':code,'区域':label,'原片像素范围':box,**data})
        print(key,label,*data['材质分组'][0],flush=True)
    with Path(bpy.data.filepath).open('rb')as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    report={'存档SHA256':sha,'方向数':len(PATCHES),'区域数':len(entries),'网格边长':N,'射线数':len(rows),
            '回投最大分量差_px':round(max(errors),8),'范围_m':RANGE,'统计':stats,
            '说明':'以原片左上为原点，矩形分为 7 行 7 列，从存档相机向格心发射视线，按逐行顺序记录首个网格面。未相交时名称为空。忽略透光、曲线文字、反射和渲染修改器。标签沿用照片部位名。结果不用于遮罩或修改取色框，色差按框内完整像素计算。',
            '分组字段':['对象','材质','首交格心数'],'布点字段':['分组序号','存档面号','距离_m'],
            '序号':'分组、面号从 0 起。逐行自左至右。','区域':entries}
    path=R/('audit/取色区试算.json' if test else '取色区域与存档表面.json')
    checked(poses,report,sha)
    path.write_bytes((json.dumps(report,ensure_ascii=False,indent=1,allow_nan=False)+'\n').encode())


if __name__=='__main__':
    run('trial' in sys.argv)
