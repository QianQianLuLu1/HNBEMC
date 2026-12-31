"""The Wang Shoudao inscription wall on the north bend of the grounds."""
from kit import *
from history_shell import BASE,ROOF,RIM,BACK,masonry
from stepped_shell import emit
from finishes import plain,course
from site_sections import HISTORY_XY,HISTORY_PANEL

COL='景观'
x,y=HISTORY_XY
w,h,m,d=HISTORY_PANEL

def base():
    plain('stoneSlab','#555659','#747576',1.475,92,.00086,.484)
    plain('historyBorder','#532E31','#734543',1.336,82,.0012,.389)
    plain('historyCap','#9C968B','#BBB4A9',1.783,83,.00143,.584)
    course('terraceClay','#A8756B','#B58070','#785C58',.384,.233,.007,False)
    addmat('incisedRed','#8E2220',.498,.03)
    # Fired body with a non-metallic clear glaze. Keep the exposed end
    # grain duller than the crown where the sky catches the rounded rolls.
    for key,col,rough,coat in (('eaveClay','#834232',.397,.18),
                               ('eaveGlaze','#965445',.242,.69),
                               ('eaveRim','#512E29',.445,.081),
                               ('eavePan','#87473A',.278,.47),
                               ('eaveRidge','#703C30',.31,.45)):
        mat=addmat(key,col,rough)
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Coat Weight'].default_value=coat
        shader.inputs['Coat Roughness'].default_value=.141
    group(BASE,COL,{'参考':'motto.jpg、1_d、50_r','位置':'北弯道林下。以照片板缝为准。台阶、位置及高程依影像推估。',
                    '做法':'连体踏步与墙芯。红框及灰石面板按前缘单独放样，背面齐墙芯。'})
    emit(masonry())
    # The red border and the grey stone have the same rear datum. Only
    # break the front edge of the slabs, leaving the bearing faces whole.
    def tile(u,a,b,width,front,mat):
        verts=[]
        for v,inset in ((BACK,0),(front-.001,0),(front,.001)):
            l,r=width/2-inset,-width/2+inset
            verts.extend((x+u+t,y-v,z)for t,z in
                         ((r,a+inset),(l,a+inset),(l,b-inset),(r,b-inset)))
        faces=[(3,2,1,0),(8,9,10,11)]
        for k in (0,4):
            for j in range(4):
                p=k+j;q=k+(j+1)%4
                faces.append((p,q,q+4,p+4))
        geo(verts,faces,mat)
    for k in (-1,1):
        for i in range(5):
            p=(RIM-.598)/5;a=.598+p*i
            tile(k*3.373,a+.001,a+p-.001,.618,.5005,'historyBorder')
    for a,b in ((.599,.695),(3.7705,RIM-.001)):
        tile(0,a,b,6.124,.5005,'historyBorder')
    starts=[m-h/2,m-.567,m+.913,m+h/2]
    for a,b in zip(starts,starts[1:]):
        for i in range(8):
            tile(-w/2+w*(i+.5)/8,a+.0017,b-.0017,w/8-.0027,d,'stoneSlab')
    flush()

def inscription():
    import json
    from identity import paths,relief
    photo=paths['lettering']['wall']
    for key,nm,s,dx,dz,size in (
        ('historyTitle','纪念题名','湖南省长沙农业学校九十周年纪念',-.56,1.237,.231),
        ('historyText','手书','严谨勤奋求实创新',0,.128,.655),
        ('historySign','落款','王首道题',1.88,-.743,.237),
        ('historySeal','印迹','',2.63,-.769,.252)):
        ob=relief('北弯道题词碑_'+nm,key,(x,y-d-.00313,m),0,w,.0054,'incisedRed')
        ob['图样']=photo
        ob['依据']=json.loads((ROOT/'references/index.json').read_text('utf8'))[photo]
        ob['说明']='按校方活动照片中的石材拼缝展平后提取。下排文字被遮挡，未作转录。印迹只保留大致外轮廓。'
        if s:
            ob['字样']=s
            alt=label(s,x+dx,y-d-.004,m+dz,size,'incisedRed',0,.0036)
            if key=='historyTitle':
                # The compressed photo merges several strokes in the small
                # typeset heading. Keep its trace and fit a live text copy
                # to the observed ink box. The hand and seal remain curves.
                ob.hide_render=ob.hide_viewport=True
                ob['用途']='原片小字轮廓，笔画局部粘连。启用前请隐藏同名文字。'
                alt.name='TXT_北弯道题词碑_纪念题名'
                alt['图样']=photo
                alt['用途']='照录原碑首行小字，字形按近似黑体排印。'
                alt.data.space_character=1.053
                alt.data.extrude=.0027
                alt.data.bevel_depth=.00078
                bpy.context.view_layer.update()
                lo=Vector(alt.bound_box[0]);hi=Vector(alt.bound_box[6])
                alt.scale.x=3.818/(hi.x-lo.x)
                alt.scale.y=.232/(hi.y-lo.y)
                alt.location=(x-.571-alt.scale.x*(hi.x+lo.x)/2,y-d-.00348,
                              m+1.207-alt.scale.y*(hi.y+lo.y)/2)
                continue
            alt.name='TXT_北弯道题词碑_'+nm+'_备用文字'
            alt.hide_render=True;alt.hide_viewport=True
            alt['用途']='备用可编辑文字。启用前请隐藏同名原碑曲线。'

def roof():
    from history_roof import cover,BAYS
    group(ROOF,COL,{'参照':'motto.jpg。瓦垄按照片中段节距估排。两侧挑檐与背面推估。',
                    '每坡瓦垄数':BAYS+1,'做法':'正脊、板瓦、筒瓦、滴水、瓦当与檐底连续闭合。'})
    mesh,rounded=cover()
    emit(mesh)
    B.smooth.extend(rounded)
    ob=flush()
    ob.data.set_sharp_from_angle(angle=.706)

def build():
    base()
    inscription()
    roof()
