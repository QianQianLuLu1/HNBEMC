"""Read the source .blend in background mode. Never modify or save the original."""
import bpy, sys, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from camera_data import read
scene=bpy.context.scene
lib=next(o for o in scene.objects if o.get('osm_id')=='relation/18092056')
# Four independent prisms in the original shell. Derive the outlines from
# actual wall facets below 1.5 m, each exceeding 20 m in overall height.
polys=[]
for face in lib.data.polygons:
    pts=[lib.matrix_world@lib.data.vertices[i].co for i in face.vertices]
    if len(pts)!=4 or min(p.z for p in pts)<20:continue
    if max(p.z for p in pts)-min(p.z for p in pts)>.003:continue
    if lib.material_slots[face.material_index].name!='MAT_lib':continue
    if face.area<70 or face.normal.z<.9:continue
    polys.append([[round(p.x,4),round(p.y,4)]for p in pts])
info={'原版文件':Path(bpy.data.filepath).name,'物体':len(scene.objects),'网格':len(bpy.data.meshes),
      '网格面数_共享仅一次':sum(len(m.polygons) for m in bpy.data.meshes),'图书馆四翼':polys,
      '原版主视角':read(scene),'分辨率':[scene.render.resolution_x,scene.render.resolution_y]}
print('实际主体',polys)
assert len(info['原版主视角'])==8 and len(polys)==4
(ROOT/'reports'/'原版模型抽查.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')

