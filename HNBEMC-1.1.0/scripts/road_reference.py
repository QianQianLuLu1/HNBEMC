"""Archive the local pre-adjustment surface footprints (Blender only).
The standard build reads the saved result and needs no historical .blend.
For replay pass the older, in-development snapshot explicitly after '--'.
"""
import hashlib,json,sys
from pathlib import Path
import bpy
from mathutils import Matrix

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/1.1.0_路面修改前.json'
PAINT=('交通标线与斑马线','立达楼｜环道边线','东直道｜树池、灰绿拼砖与导水沟','西看台外｜宿舍路停车带和路沿')
HARDWARE=('修业大道｜停车侧雨水口','修业大道｜停车位、警示端点和井盖')
SPECIAL=('修业大道｜三处斑马线','修业大道｜导向箭头','修业大道｜边线与停车线','修业大道｜中心标线','西门｜网状禁停标线')

def from_snapshot(path):
    with path.open('rb')as file:
        sha=hashlib.file_digest(file,'sha256').hexdigest()
    names=['SM_'+n for n in PAINT+HARDWARE+SPECIAL+('道路','路缘石')]
    # Selective append in a factory scene. No external script or render scene
    # from the source is executed. Objects have no parent in this snapshot.
    with bpy.data.libraries.load(str(path),link=False)as (src,dst):
        assert set(names)<=set(src.objects),set(names)-set(src.objects)
        dst.objects=names.copy()
    boxes={};plate={};tops={};items={}
    for name,ob in zip(names,dst.objects,strict=True):
        assert ob.name==name and ob.type=='MESH' and not ob.parent
        tag=name[3:]
        me=ob.data
        # Appended objects are deliberately not linked to the scene. The
        # dependency graph has not evaluated their matrix_world yet.
        assert ob.rotation_mode=='XYZ' and not ob.constraints and not ob.modifiers
        transform=Matrix.LocRotScale(ob.location,ob.rotation_euler,ob.scale)
        pts=[transform@v.co for v in me.vertices]
        xyz=[[round(v,8)for v in p]for p in pts]
        def rows(normal,mat=None,z=None,count=4,area=0.):
            result=[]
            for f in me.polygons:
                if len(f.vertices)!=count or normal*f.normal.z<.999 or f.area<area:continue
                if mat is not None and me.materials[f.material_index].name!='MAT_'+mat:continue
                face=[xyz[i]for i in f.vertices]
                if z is not None and max(abs(p[2]-z) for p in face)>.00005:continue
                result.append(face)
            return result
        if tag in PAINT:
            ring=rows(1,'roadline')
            boxes[tag]=[q for q in ring if q[0][2]<.06]
        if tag==PAINT[2]:items['东直道排水篦子']=rows(-1,'steel',.044,area=.16)
        if tag==PAINT[3]:items['西看台排水篦子']=rows(-1,'metal',.0475,area=.16)
        if tag==HARDWARE[0]:items['停车侧雨水口']=rows(-1,'steel',.05,area=.2)
        if tag==HARDWARE[1]:
            items['沿线排水篦子']=rows(-1,'dark',.044,area=.2)
            items['井盖']=rows(-1,'dark',count=28,area=.3)
            items['道钉']=rows(-1,'steel',.046,count=8)
        if tag in SPECIAL:
            plate[tag]=rows(1,z=.044,count=3)
        if tag in ('道路','路缘石'):
            tops[tag]=rows(1,z=.042 if tag=='道路' else .102,count=3)
    print('READBACK',*[[(k,len(a))for k,a in obj.items()] for obj in (boxes,items,plate,tops)],flush=True)
    assert sum(len(q)for q in boxes.values())==935
    assert sorted(map(len,items.values()))==[4,13,14,14,23,36]
    assert all(plate.values()) and all(tops.values())
    return {'来源':'1.1.0 内部路面修改前存档。仅保存对应标线和沥青、路缘的顶面及排水件、井盖与道钉底面。与 1.0.0 历史版分开。坐标为模型 XYZ 米。','存档SHA256':sha,
        '分段标线':boxes,'修业大道与西门':plate,'部件底面':items,'承托与路缘':tops}

if __name__=='__main__':
    p=Path(sys.argv[sys.argv.index('--')+1]).resolve(strict=True)
    result=from_snapshot(p)
    if OUT.exists():
        if json.loads(OUT.read_bytes())!=result:raise ValueError('原始记录已存在，所给存档不同')
    else:OUT.write_bytes((json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n').encode())
