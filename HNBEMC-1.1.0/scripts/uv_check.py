"""Read actual Blender loop triangles and test metric UVs in object world space."""
import bpy,sys,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from mesh_health import array,material_sets

def dot(x,y):return np.einsum('ij,ij->i',x,y)
def length(v):return np.sqrt(dot(v,v))
def inspect(ob,keys,narrow):
    me=ob.data
    layer=me.uv_layers.get('米制展开')
    if layer is None:return
    ids=[i for i,m in enumerate(me.materials) if m and m.name in keys]
    if not ids:return
    faces=np.isin(array(me.polygons,'material_index'),ids)
    if not faces.any():return
    me.calc_loop_triangles()
    parent=array(me.loop_triangles,'polygon_index')
    mask=faces[parent]
    idx=array(me.loop_triangles,'loops',np.int32,3)[mask]
    xyz=array(me.vertices,'co',np.float32,3).astype(float)
    xyz=xyz@np.asarray(ob.matrix_world)[:3,:3].astype(float).T
    tri=xyz[array(me.loops,'vertex_index')[idx]]
    uv=array(layer.uv,'vector',np.float32,2).astype(float)[idx]
    # The transform from an orthonormal coordinate frame on the 3D
    # triangle to the UV triangle. The two singular values are the largest
    # and smallest directional stretch factors, including oblique shear.
    a,b=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
    u,v=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
    area=length(np.cross(a,b))*.5
    den=np.maximum(1e-15,length(a))
    alt=2*area/den
    du=u/den[:,None]
    dv=(v-du*(dot(a,b)/den)[:,None])/np.maximum(1e-15,alt)[:,None]
    upper,lower=np.linalg.svd(np.stack((du,dv),axis=-1),compute_uv=False).T
    err=np.maximum(np.abs(upper-1),np.abs(lower-1))
    signed=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    height=2*area/np.maximum(1e-15,np.maximum.reduce((length(a),length(b),length(a-b))))
    regular=height>=.002
    if not regular.all():
        # Translations cancel out of the distortion metric. Restore them for
        # the locator table so its entries can be pasted into the 3D cursor.
        offset=np.asarray(ob.matrix_world)[:3,3].astype(float)
        faces_used=parent[mask]
        raw_triangles=np.flatnonzero(mask)
        for i in np.flatnonzero(~regular):
            narrow.append({'对象':ob.name,'面索引':int(faces_used[i]),
                           '渲染三角形索引':int(raw_triangles[i]),
                           '中心XYZ_m':np.round(tri[i].mean(axis=0)+offset,7).tolist(),
                           '最短高_mm':round(float(height[i])*1000,7),
                           '面积_mm2':round(float(area[i])*1e6,5),
                           '相对变形%':round(float(err[i])*100,9)})
    tilted=np.abs(np.cross(a,b)[:,2])<.00001*area
    # V follows height on a vertical wall. Compare differences to remove
    # arbitrary origins, including phases that continue over curved masonry.
    slip=np.maximum(abs(u[:,1]-a[:,2]),abs(v[:,1]-b[:,2]))
    t=np.argmax(err)
    return {'对象':ob.name,'展开面':int(faces.sum()),'三角形':len(idx),
        '面积_m2':float(area.sum()),'欠宽2mm':int((~regular).sum()),
        '倒置':int((signed<0).sum()),'坍缩':int((abs(signed)<1e-14).sum()),
        '立面三角形':int(tilted.sum()),'立面V高差异常':int((tilted&(slip>.0002)).sum()),
        '方向偏差超2%':int((err>.02).sum()),
        '方向偏差超2%面积_m2':float(area[err>.02].sum()),
        '高不小于2mm且方向偏差超2%':int((regular&(err>.02)).sum()),
        '最大偏差%':float(err[t])*100,'最差面':int(parent[mask][t]),
        '最差处三角高_mm':float(height[t])*1000,
        '米制面接续数':me.get('曲墙相连段数',0)}

def audit():
    scene=bpy.context.scene
    _,keys=material_sets()
    objects=[ob for ob in scene.objects if ob.type=='MESH' and ob.data.uv_layers.get('米制展开') is not None]
    narrow=[]
    rows=[record for ob in objects if (record:=inspect(ob,keys,narrow)) is not None]
    agg={k:sum(q[k] for q in rows) for k in rows[0] if k not in ('对象','最大偏差%','最差面','最差处三角高_mm')}
    agg['对象数']=len(rows)
    agg['面积加权超限比例%']=100*agg['方向偏差超2%面积_m2']/agg['面积_m2']
    agg['最大偏差%']=max(q['最大偏差%'] for q in rows)
    def rounded(row):return {k:round(v,9) if isinstance(v,float) else v for k,v in row.items()}
    with Path(bpy.data.filepath).open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert rows and scene.get('精修版本')=='1.1.0'
    joints=check_edges(objects,keys)
    info={'版本':scene['精修版本'],'存档SHA256':digest,'接缝':joints,
        '方法':'重开工程后，从使用米制砖纹、铺装与排板的对象读取实际世界变换及渲染三角形的角点 UV。对面内正交坐标至 UV 的变换求两个奇异值，取与 1 的最大绝对差作为最不利方向的相对变形。面积按未消隐的表面积统计，按对象计入实际实例。另查竖壁上 V 高差与 Z 高差相差超过 0.2 mm 的三角形。',
        '说明':'同时报告全部三角形和最短高不小于 2 mm 的部分。2% 为项目检查阈值。平铺纹理可以重叠。未检测非米制材质的所有纹样，结果不能代替照片或现场核对。',
        '细三角形说明':'最短高不足 2 mm 的位置。索引均从 0 开始，分别对应 Blender 网格的 polygons 和 loop_triangles。中心为工程局部世界坐标下三个角点的算术均值。',
        '细三角形':sorted(narrow,key=lambda q:(q['对象'],q['渲染三角形索引'])),
        '统计':rounded(agg),'逐对象':[rounded(q)for q in sorted(rows,key=lambda q:-q['最大偏差%'])]}
    assert len(narrow)==agg['欠宽2mm']
    (ROOT/'reports/纹理面内变形.json').write_text(json.dumps(info,ensure_ascii=False,indent=1,allow_nan=False),'utf8')
    print(info['统计'],flush=True)
    print('UV links',joints['原投影'],joints['保存后'],flush=True)
    assert not joints['保存后']['近共面超1mm'] and not joints['未标记切口边数'],joints['保存后']
    assert not any(agg[key]for key in ('倒置','坍缩','方向偏差超2%','立面V高差异常')),info['统计']


def check_edges(objects,keys):
    from metre_uv import projection
    from uv_edges import measure,cuts
    rows=[]
    for ob in sorted(objects,key=lambda o:o.name):
        me=ob.data
        if not any(m and m.name in keys for m in me.materials):continue
        args,original,_=projection(ob)
        uv=array(me.uv_layers['米制展开'].uv,'vector',np.float32,2).astype(float)
        marked=cuts(me,*args,uv)
        rows.append({'对象':ob.name,'原投影':measure(*args,original.astype('f4').astype(float)),
                     '保存后':measure(*args,uv),'切口边号':marked,
                     '未标记切口边数':sum(not me.edges[k].use_seam for k in marked)})
    def totals(which):
        records=[row[which]for row in rows]
        return {k:round((max if '最大' in k else sum)(r[k]for r in records),6)
                for k in records[0] if k!='超限处'}
    return {'方法':'同一对象米制材质的两条面边，端点位置精确重合、走向相反且材料相同，排除三面以上重合处。仅查单位法向点积大于 0.97814 的缓折面。点积大于 0.999999 归为近共面。对比接续前的米制投影与重开后的 UV。两者使用本版同一几何。取两端中较大的纹理坐标距离，1 mm 为内部排查值。未按纹样周期取模。保留弯折闭环切口并标记为 Blender UV 缝。',
            '超限处字段':['面一','面二','纹理坐标距离_mm','共边长_m'],
            '对象数':len(rows),'原投影':totals('原投影'),'保存后':totals('保存后'),
            '未标记切口边数':sum(q['未标记切口边数'] for q in rows),
            '有切口或改动的对象':[q for q in rows if q['原投影']!=q['保存后'] or q['切口边号']]}
if __name__=='__main__':audit()
