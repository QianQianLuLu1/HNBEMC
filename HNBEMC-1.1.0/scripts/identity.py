"""Inscription reliefs are native Blender 2D curves with bevel and depth."""
from kit import *
import json
paths=json.loads((ROOT/'data/identity.json').read_text(encoding='utf8'))
def relief(name,part,pos,angle,span,thickness,mat):
    c=bpy.data.curves.new('轮廓_'+name,'CURVE')
    c.dimensions='2D';c.fill_mode='BOTH';c.resolution_u=2
    c.extrude=thickness/2;c.bevel_depth=.0015 if part=='title' else .00043;c.bevel_resolution=2
    for pts in paths[part]:
        p=c.splines.new('POLY');p.points.add(len(pts)-1)
        p.points.foreach_set('co',[v for x,y in pts for v in (x*span,y*span,0,1)])
        p.use_cyclic_u=True
    c.materials.append(matref(mat))
    ob=bpy.data.objects.new('标识_'+name,c)
    ob.location=pos;ob.rotation_euler=(pi/2,0,angle)
    ob['依据']=paths['出处'];ob['图样']=paths['source'];ob['说明']=paths['说明']
    collection('校名与徽章').objects.link(ob)
    return ob
def east_title(alternate):
    spec=paths['eastTitle']
    pos=spec['centre']
    ob=relief('东门校名石题字','title',pos,pi/2,spec['span'],.025,'gateCharacters')
    ob.rotation_euler.x=pi/2-spec['lean']
    ob['同幅复核']='reports/东门校名题字复核.json'
    alternate.location=pos
    alternate.rotation_euler.x=ob.rotation_euler.x
    alternate.data.size*=spec['span']/10.46
    alternate['用途']='备用可改字文本。启用前请隐藏校方字形的曲线浮雕。'
    alternate.name='TXT_东门校名_备用可编辑文字'
    alternate.hide_render=True;alternate.hide_viewport=True
def west_crest(x,y,z,scale=1.):
    addmat('badgeGreen','#124B33',.346,.48)
    addmat('badgeOrange','#BA3D19',.33,.33)
    # Preserve a true circle and use the same relief size in both axes.
    # The mesh is repositioned about its local origin without scaling.
    beam((x+.084,y,z),(x-.006,y,z),.612*scale,'gold',80)
    beam((x-.006,y,z),(x-.022,y,z),.569*scale,'#E1BB79',80)
    location=(x+.031-(.053+.01843)/scale,y,z)
    relief('西门校徽_外环、穗与校名','green',location,-pi/2,1.127*scale,.036,'badgeGreen')
    relief('西门校徽_花与齿轮','orange',location,-pi/2,1.127*scale,.036,'badgeOrange')

def inscription(name,key,alternate,span,thickness):
    """Keep the prior font body, but render the editable outlined lettering."""
    part=key if key in ('motto','he') else 'west'
    mat=alternate.data.materials[0]
    ob=relief(name,key,alternate.location.copy(),-pi/2,span,thickness,mat)
    photo=paths['lettering'][part]
    ob['依据']=json.loads((ROOT/'references/index.json').read_text('utf8'))[photo]
    ob['图样']=photo
    ob['说明']='据校方照片目读笔画、转折与粗细后描摹，文字细节有简化。'
    ob['字样']=alternate.data.body
    alternate['用途']='备用可编辑文字，使用时先隐藏对应的标识曲线。'
    alternate.name='TXT_'+name+'_备用可编辑文字'
    alternate.hide_render=True;alternate.hide_viewport=True
    return ob

