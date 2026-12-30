"""Meter-scaled procedural materials, all colours sRGB."""
from kit import *
palette={
'brick':'B55D45','red':'A7402F','cream':'E9DBC1','white':'E8E9E5','stone':'B8B4A9','plaster':'DBCFC0','roof':'888887','glass':'345264','glass2':'547889','glass3':'203542','metal':'646E73','silver':'B8BFC1','steel':'36434A','dark':'262C2E','wood':'976246','granite':'CEC5B6','pave':'BCB8AE','tile':'CABBA8','hedge':'4F7027','grass':'75904A','gold':'D3A450','water':'287072','asphalt':'55585A','grass2':'5E7D3D','lawn':'8B9E4B','dirt':'857761','gravel':'9E998F','sidewalk':'A29C8D','roadline':'E9E6D5','curb':'CCC9C0','clay':'E9EBE6','field':'5A8037','ceramic':'B64932','frost':'FBFAED'}
def surface(m,scale,amount,depth,bump_scale=0):
    nodes=m.node_tree.nodes;connect=m.node_tree.links.new
    sh=nodes.get('Principled BSDF')
    tc=nodes.new('ShaderNodeTexCoord');tc.location=(-870,110)
    def noise(sc,y):
        n=nodes.new('ShaderNodeTexNoise');n.location=(-655,y)
        n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=4.5
        n.inputs['Roughness'].default_value=.7
        connect(tc.outputs['Object'],n.inputs['Vector']);return n.outputs['Fac']
    a=noise(scale,210)
    r=nodes.new('ShaderNodeValToRGB');r.location=(-375,240)
    for i,(f,p) in enumerate(((1-amount,.27),(1+amount,.73))):
        elem=r.color_ramp.elements[i];elem.position=p;elem.color=tuple(v*f for v in m.diffuse_color[:3])+(1,)
    connect(a,r.inputs[0]);connect(r.outputs[0],sh.inputs['Base Color'])
    if depth:
        b=nodes.new('ShaderNodeBump');b.location=(-285,-110)
        b.inputs['Strength'].default_value=.45;b.inputs['Distance'].default_value=depth
        connect(noise(bump_scale,-130) if bump_scale else a,b.inputs['Height']);connect(b.outputs[0],sh.inputs['Normal'])
def setup():
    for key,color in palette.items():
        rough,met=.68,0
        if key in ('metal','silver','steel','gold'):rough,met=.31,.78
        if key.startswith('glass'):rough,met=.12,.5
        if key=='water':rough,met=.115,.32
        m=addmat(key,'#'+color,rough,met)
        if key in ('grass','grass2','lawn','field','hedge'):surface(m,.35,.46,.038,7.2)
        if key in ('brick','red','plaster','roof','pave','tile','curb','stone','wood','ceramic'):surface(m,1.6,.135,.004,21)
        if key in ('dirt','gravel','sidewalk','asphalt','granite'):surface(m,.82,.22,.009,38)
        if key=='water':
            m.diffuse_color=linear('#365E54')
            m.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.17
            surface(m,.065,.38,.078,1.9)
        if key.startswith('glass'):
            sh=m.node_tree.nodes.get('Principled BSDF')
            sh.inputs['Coat Weight'].default_value=.32;sh.inputs['Coat Roughness'].default_value=.055
            sh.inputs['IOR'].default_value=1.48
        if key=='frost':
            sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Emission Color'].default_value=m.diffuse_color;sh.inputs['Emission Strength'].default_value=.25
