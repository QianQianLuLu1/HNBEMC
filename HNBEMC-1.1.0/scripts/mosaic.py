"""Recurring light accents on the west front. Dimensions describe the
repeated colour field, not a claim about the actual tile module.
"""
from kit import linear
from surface_detail import remap,mask

PITCH_U=.129
PITCH_V=.139
def course_detail(m):
    t=m.node_tree;l=t.links.new
    def node(kind,x,y):
        a=t.nodes.new('ShaderNode'+kind);a.location=(x,y);return a
    brick=next(a for a in t.nodes if a.type=='TEX_BRICK')
    cam=next(a for a in t.nodes if a.type=='CAMERA')
    uv=next(a for a in t.nodes if a.type=='UVMAP')
    colour=brick.outputs[0]
    # On the two facing piers the image repeats at ~2.85 px horizontally.
    # The pair of oblique peaks indicates a staggered vertical repeat.
    axis=node('SeparateXYZ',-2146,1334)
    l(uv.outputs['UV'],axis.inputs[0])
    swap=node('CombineXYZ',-1015,740)
    l(axis.outputs['Y'],swap.inputs[0])
    l(axis.outputs['X'],swap.inputs[1])
    l(swap.outputs[0],brick.inputs[0])
    brick.inputs['Brick Width'].default_value=PITCH_V
    brick.inputs['Row Height'].default_value=PITCH_U
    brick.inputs['Mortar Size'].default_value=.00255
    brick.inputs['Mortar Smooth'].default_value=.24
    brick.inputs['Color1'].default_value=linear('#944F4C')
    brick.inputs['Color2'].default_value=linear('#B06660')
    brick.inputs['Mortar'].default_value=linear('#B38680')
    brick.offset=.5
    m['砖宽高及灰缝_m']=[PITCH_U,PITCH_V,.0051]
    m['色斑节距']='校方图书馆西面照片上可见的明亮点纹，按约 129 × 139 mm 交错重复模拟。缝宽为估计。'
    cols=mask(node,l,axis.outputs[0],PITCH_U,-1932,1386,'DIVIDE')
    rows=mask(node,l,axis.outputs[1],PITCH_V,-1932,1152,'DIVIDE')
    offset=mask(node,l,mask(node,l,cols,0,-1714,1406,'FLOOR'),.5,-1508,1446)
    v=mask(node,l,rows,offset,-1297,1166,'ADD')
    def dist(val,x,y):
        return mask(node,l,mask(node,l,val,0.,x,y,'FRACT'),.5,x+203,y,'SUBTRACT')
    a=dist(cols,-1260,1528);b=dist(v,-1077,1197)
    r=mask(node,l,mask(node,l,a,a,-821,1528),mask(node,l,b,b,-639,1197),-396,1346,'ADD')
    fac=remap(node,l,r,-170,1372,.011,.092,1.,0.)
    fac.node.interpolation_type='SMOOTHSTEP'
    dot=node('MixRGB',76,1150)
    dot.label='交错浅色面砖 · 照片周期估计'
    aa=next(a for a in t.nodes if a.type=='MIX_RGB' and a.label.startswith('灰缝远景'))
    # Reduce shimmer on acute returns and at the uppermost oblique cornice.
    facing=node('LayerWeight',-153,1760)
    face=remap(node,l,facing.outputs['Facing'],66,1794,.021,.135,1.,.541)
    l(mask(node,l,fac,face,265,1632),dot.inputs[0]);l(colour,dot.inputs[1])
    dot.inputs[2].default_value=linear('#D7B1AC')
    l(dot.outputs[0],aa.inputs[1])
    aa.inputs[2].default_value=linear('#AD6963')
    aa.location=(285,1038)
    aa.inputs[0].links[0].from_node.location=(67,1494)
