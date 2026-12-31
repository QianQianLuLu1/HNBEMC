"""Local finish adjustments in linear colour under AgX exposure.
All textures are metre-based procedural fields saved in the scene.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import MAT,linear
import bpy

def road_palette():
    from surface_detail import mask,remap
    m=bpy.data.materials['MAT_asphalt']
    t=m.node_tree;l=t.links.new
    def node(ty,x,y):
        q=t.nodes.new('ShaderNode'+ty);q.location=x,y;return q
    tint=next(q for q in t.nodes if q.label=='表面反射色 · 校园图集对照')
    warm=tuple(tint.inputs[2].default_value)
    geo=node('NewGeometry',-1820,1577)
    p=node('SeparateXYZ',-1554,1629);l(geo.outputs['Position'],p.inputs[0])
    def band(axis,a,b,y):
        mid=(a+b)*.5
        x=mask(node,l,p.outputs[axis],mid,-1287,y,'SUBTRACT')
        x=mask(node,l,x,0,-1077,y,'ABSOLUTE')
        return remap(node,l,x,-869,y,(b-a)*.5-1.,(b-a)*.5+1.,1.,0.)
    def block(a,b,c,d,y):
        return mask(node,l,band('X',a,b,y),band('Y',c,d,y-326),-576,y)
    avenue=block(-304.,-184.,55.7,71.,2365)
    north=block(-42.,69.,5.,33.,1654)
    weight=mask(node,l,avenue,north,-340,1942,'MAXIMUM')
    both=node('MixRGB',-98,1942);both.label='校内铺面 · 林荫大道与致美楼北区'
    l(weight,both.inputs[0]);both.inputs[1].default_value=(.99,.997,1.013,1.)
    both.inputs[2].default_value=warm
    l(both.outputs[0],tint.inputs[2])
    m['分区说明']='大道中段及致美楼北侧保留照片所示的暖色粗骨料，其余路面用中性灰，过渡范围含估计。'
    objs=[ob for ob in bpy.data.objects if ob.name.startswith(('SM_博达楼_','SM_一教学楼_'))]
    for ob in objs:
        i=ob.data.materials.find('MAT_oldVermilion')
        if i<0:continue
        m=bpy.data.materials.get('MAT_西区教学楼_朱红墙砖')
        if m is None:
            m=ob.data.materials[i].copy();m.name='MAT_西区教学楼_朱红墙砖'
            t=m.node_tree;l=t.links.new
            sh=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            p=sh.inputs['Base Color']
            q=node('MixRGB',684,716);q.blend_type='MULTIPLY';q.label='博达楼 · 一教学楼'
            q.inputs[0].default_value=1.;q.inputs[2].default_value=(1.025,.667,.861,1.)
            l(p.links[0].from_socket,q.inputs[1]);l(q.outputs[0],p)
            m['参照']='博达、一教正立面及 49、54 站，旧墙偏红，阴阳面明暗不一。'
        ob.data.materials[i]=m
        MAT['西区教学楼_朱红墙砖']=m

def apply():
    # Coefficients operate on linear reflectance, before lighting and colour
    # management. Leave the original input networks accessible for editing.
    from finishes import noise,ramp,times
    from surface_detail import remap
    def tint(name,factor,*,spec=None,coat=None,metal=None,film=None,relief=None):
        m=MAT.get(name)
        if not m:return
        if m.get('照片取色'):raise RuntimeError(name)
        t=m.node_tree;l=t.links.new
        sh=next(a for a in t.nodes if a.type=='BSDF_PRINCIPLED')
        def node(ty,x,y):
            ob=t.nodes.new('ShaderNode'+ty);ob.location=(x,y);return ob
        p=sh.inputs['Base Color']
        old=p.links[0].from_socket if p.is_linked else None
        c=node('MixRGB',532,625)
        c.label='表面反射色 · 校园图集对照'
        c.blend_type='MULTIPLY';c.inputs[0].default_value=1.
        if old:l(old,c.inputs[1])
        else:c.inputs[1].default_value=p.default_value
        c.inputs[2].default_value=(*factor,1.)
        result=c.outputs[0]
        if film is not None:
            # Retain real Fresnel and sky reflections. The low storeys have
            # a darker interior, and the canopy shields the lower lights.
            g=node('NewGeometry',-965,1165)
            ht=node('SeparateXYZ',-713,1154);l(g.outputs['Position'],ht.inputs[0])
            col=ramp(node,l,ht.outputs['Z'],-434,1166,film[0],film[1],0.,1.)
            z=remap(node,l,ht.outputs['Z'],-690,1411,6.49,13.42,0.,1.)
            l(z,col.node.inputs[0])
            result=times(node,l,819,829,result,col,1.)
            for a in t.nodes:
                if a.type=='BUMP':
                    a.inputs['Strength'].default_value=.17
                    a.inputs['Distance'].default_value=.004
            sh.inputs['Coat Tint'].default_value=linear('#C0D5EC')
        if relief is not None:
            # Avoid colouring a polished recess like the field of a brick.
            # Two independent scales let the pitted stone catch grazing light.
            g=node('NewGeometry',-1013,-1917)
            grit=noise(node,l,g.outputs['Position'],-745,-1926,115,2.65,.082)
            fine=node('Bump',165,-1532)
            fine.inputs['Distance'].default_value=relief
            fine.inputs['Strength'].default_value=.176
            l(grit,fine.inputs['Height'])
            normal=sh.inputs['Normal']
            if normal.is_linked:l(normal.links[0].from_socket,fine.inputs['Normal'])
            l(fine.outputs[0],normal)
            pore=ramp(node,l,grit,-426,-1884,.771,1.079,.252,.574)
            result=times(node,l,846,620,result,pore,.406)
        if name=='libraryMosaic':
            # Fade narrow joints into the areal average reflectance before
            # they get too small to resolve at regular campus viewing angles.
            brick=next(a for a in t.nodes if a.type=='TEX_BRICK')
            cam=next(a for a in t.nodes if a.type=='CAMERA')
            f=remap(node,l,cam.outputs['View Distance'],-1475,1082,84.,188.,0.,1.)
            f.node.interpolation_type='SMOOTHSTEP'
            colour=brick.outputs[0]
            out=[w.to_socket for w in colour.links]
            mix=node('MixRGB',-378,824)
            mix.label='灰缝远景衰减 · 84–188 m'
            mix.inputs[2].default_value=linear('#AD6C67')
            l(f,mix.inputs[0]);l(colour,mix.inputs[1])
            for s in out:l(mix.outputs[0],s)
            brick.inputs['Mortar Size'].default_value=.004
            brick.inputs['Mortar Smooth'].default_value=.27
            m['砖宽高及灰缝_m']=[.096,.096,.008]
        l(result,p)
        for a in t.nodes:
            if a.type=='BSDF_TRANSLUCENT':l(result,a.inputs[0])
        for value,key in ((spec,'Specular IOR Level'),(coat,'Coat Weight'),(metal,'Metallic')):
            if value is not None:sh.inputs[key].default_value=value
        for ob in t.nodes:
            if ob.type in ('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','MIX_SHADER','OUTPUT_MATERIAL'):ob.location.x+=545
        m['照片取色']='学校图集比对。D65 颜色统计见材质照片色差.csv。材质为程序化估计。'
        m.diffuse_color=tuple(min(1.,v*s) for v,s in zip(m.diffuse_color[:3],factor))+(1.,)
    def local(prefix,key,tag,factor,**options):
        mats=[]
        for obj in bpy.data.objects:
            if obj.type!='MESH' or not obj.name.startswith('SM_'+prefix):continue
            i=obj.data.materials.find('MAT_'+key)
            if i>=0:mats.append((obj,i))
        if not mats:return
        m=MAT[key].copy();m.name='MAT_'+tag;MAT[tag]=m
        for obj,i in mats:obj.data.materials[i]=m
        tint(tag,factor,**options)
    local('东门｜南值班室','pierStone','guardSouth',(.47,.909,1.555),spec=.206)
    local('东门｜北值班室','pierStone','guardNorth',(.39,.848,1.258),spec=.206)
    local('致广楼_','glass3','guangEntry',(6.246,4.181,4.494),spec=.372,coat=.66)
    tint('guangDoor',(15.802,6.088,7.294),spec=.372,coat=.66)
    local('致广楼_','porcelain','guangCrown',(1.416,1.39,1.416),spec=.337)
    local('致广楼_','trainingTile','guangBase',(.994,1.109,1.238),spec=.253)
    local('致美楼｜北入口石柱','stoneCourse','northReturns',(.896,.769,.734),spec=.229,relief=.0026)
    local('修业大道｜人行道砖','sidewalk','shadeWay',(.423,.449,.473),spec=.225)
    local('东广场｜分区石铺','pave','yardPaving',(.972,.873,.681),spec=.201,relief=.0023)
    tint('libraryMosaic',(.852,.778,.793),spec=.23,relief=.0017)
    for key,m in MAT.items():
        if key=='libraryMosaic':
            from mosaic import course_detail
            course_detail(m)
        if key.startswith('westRiser') or key in ('westSteps','westLip','stepFace','stepEdge'):
            tint(key,(.744,.659,.559),spec=.226,relief=.0022)
    local('西门｜徽墙挂板','westReflection','westInlay',(1.13,.886,1.581),spec=.346,coat=.774,metal=.446,film=(.425,1.08))
    local('西门｜北门房和道闸','westReflection','westWatch',(.089,.158,.153),spec=.098,coat=.138,metal=.25,film=(.356,.88))
    tint('westReflection',(.506,.74,1.019),spec=.30,coat=.649,metal=.337,film=(.413,1.02))
    tint('westEntrance',(.577,.438,.571),spec=.212,coat=.392,metal=.43,film=(.66,1.))
    # The old gate has dark red polished jambs. Its return, lintel and
    # room walls are different stone from the east gate and library.
    tint('oldMirror',(.603,.463,.406),spec=.094,relief=.0011)
    tint('oldPillar',(.493,.267,.334),spec=.114,relief=.0011)
    tint('oldLintel',(.855,1.211,1.634),spec=.185,relief=.0014)
    tint('oldLintelLight',(.884,1.327,1.907),spec=.185,relief=.0014)
    tint('crestWall',(.513,.584,.536),spec=.195)
    tint('westStone',(.94,1.377,1.551),spec=.245,relief=.0015)
    tint('libPool',(.65,.493,.775),spec=.293)
    tint('eastPink',(1.67,1.892,1.676),spec=.32,relief=.0019)
    tint('lib',(1.791,2.183,1.971),spec=.288,relief=.0013)
    tint('eastGlaze',(.846,.812,.836),spec=.365,coat=.729,metal=.137,film=(3.046,.976))
    tint('eastShade',(.971,1.,1.05),spec=.357,coat=.679,metal=.093,film=(3.612,.876))
    tint('pave',(1.024,.949,.805),spec=.26,relief=.0025)
    tint('goldPave',(1.69,1.214,.423),spec=.213,relief=.0019)
    tint('pierStone',(.731,.926,1.104),spec=.27,relief=.0013)
    tint('poolLiner',(.596,.497,.793),spec=.187)
    tint('gateGranite',(1.303,1.206,1.185),spec=.281,relief=.0027)
    tint('guangMosaic',(.897,1.072,1.19),spec=.287)
    tint('gymApron',(1.038,.968,.908),spec=.259,relief=.0018)
    tint('rock',(1.188,1.111,1.062),spec=.3)
    tint('roundelTurf',(.916,1.078,.482),spec=.171)
    tint('gymGlass',(4.428,2.701,1.692),spec=.356,coat=.741,metal=.036,film=(.785,1.113))
    tint('gymSoffit',(1.528,1.311,1.247),spec=.287)
    tint('gymBrick',(1.389,1.425,1.435),spec=.307,relief=.0018)
    tint('gymSteps',(.914,.791,.718),spec=.204,relief=.0043)
    tint('splitFace',(.826,.668,.598),spec=.227)
    tint('asphalt',(1.106,.944,.769),spec=.244,relief=.0027)
    tint('greyPlaza',(1.546,1.475,1.596),spec=.248,relief=.0025)
    for k in ('clippedBox','#537117','#405419','#718D13','#3C4C11','#7D8621'):
        tint(k,(.465,.518,.227),spec=.046)
    # A narrower range of reflectances keeps small leaves from producing
    # isolated dark and white pixels in the middle of the clipped hedges.
    for k in ('boxLeaf','chartreuse'):tint(k,(.856,.692,1.553),spec=.105)
    for i,k in enumerate(('#4F5B17','#666E22','#8B8A30','#A49B43','#62731B','#8D9323','#A8A52C','#BEAD35')):
        shade=[1.485,1.16,.812,.655][i%4]
        tint(k,(.872*shade,.674*shade,1.727*shade),spec=.089)
    # Distinct garden trees share the original meshes with other stands.
    # Material overrides must be local to each object, including bark.
    col=bpy.data.collections.get('COL_植被_乔木')
    if col:
        def trees(predicate,tag,slot,factor,*,group=col,**options):
            targets=[ob for ob in group.objects if predicate(ob.name,*ob.location[:2])]
            if not targets:return
            old=bpy.data.materials[['MAT_树皮_纵纹','MAT_叶片_透光'][slot]]
            m=old.copy();m.name='MAT_'+tag;MAT[tag]=m
            for obj in targets:
                assert obj.material_slots[slot].material==old
                obj.material_slots[slot].link='OBJECT'
                obj.material_slots[slot].material=m
            tint(tag,factor,**options)
        trees(lambda n,x,y:'致美楼长叶棕榈' in n,'致美楼_羽叶',1,(1.092,1.018,1.514),spec=.296)
        bushes=bpy.data.collections['COL_植被_灌木']
        trees(lambda n,x,y:n.startswith('SM_红叶石楠') and -14<x<-13 and 8<y<10,
              '致美楼_石楠秋叶',1,(.301,.954,1.764),group=bushes,spec=.175)
        test=lambda n,x,y:'银杏' in n and 129<x<269 and 30<y<93
        trees(test,'广场银杏_枝干',0,(2.094,2.029,1.843),spec=.161)
        trees(test,'广场银杏_叶片',1,(1.66,1.885,.056),spec=.039)
        trees(lambda n,x,y:'庭院桂花' in n and x>28,'西庭桂花_叶片',1,(1.264,1.137,1.819),spec=.244)
        trees(lambda n,x,y:'修业大道高干香樟' in n and y<63,'南排香樟_叶片',1,(1.834,1.665,5.982),spec=.187)
        trees(lambda n,x,y:'修业大道高干香樟' in n and y>=63,'北排香樟_叶片',1,(.569,.571,.993),spec=.163)
        from approach_plan import ACADEMICS
        from math import hypot
        trees(lambda n,x,y:any(hypot(x-a,y-b)<.002 for a,b in ACADEMICS),
              '一教香樟_系带',0,(.595,.691,.651),spec=.161)
        m=MAT.get('一教香樟_系带')
        if m:
            # Mount the maintenance ties directly on the two irregular trunks.
            t=m.node_tree;l=t.links.new
            def node(kind,x,y):
                q=t.nodes.new('ShaderNode'+kind);q.location=(x,y);return q
            from surface_detail import mask
            geo=node('NewGeometry',-1461,1068)
            sep=node('SeparateXYZ',-1215,1136);l(geo.outputs['Position'],sep.inputs[0])
            line=mask(node,l,sep.outputs['Z'],mask(node,l,sep.outputs['Y'],.075,-982,1081),-766,1161,'ADD')
            # Relative heights on tree axes, varying with Y across the stem.
            def edge(z,y):
                a=mask(node,l,line,z,-550,y,'SUBTRACT')
                b=mask(node,l,a,0,-334,y,'ABSOLUTE')
                return remap(node,l,b,-102,y,.013,.018,1.,0.)
            u=mask(node,l,edge(8.165,1217),edge(9.024,927),159,1047,'MAXIMUM')
            sh=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
            port=sh.inputs['Base Color']
            red=node('MixRGB',758,923)
            l(u,red.inputs[0]);l(port.links[0].from_socket,red.inputs[1])
            red.inputs[2].default_value=linear('#98251E');l(red.outputs[0],port)
            m['系带依据']='全景 49_f 与 49_b 可见红色细带。沿树干着色，形状与高度估计。'
    road_palette()
    print('TINT',len([m for m in MAT.values()if m.get('照片取色')]),flush=True)

if __name__=='__main__':
    MAT.update({m.name[4:]:m for m in bpy.data.materials if m.name.startswith('MAT_')})
    apply()
    from render import run
    args=sys.argv[sys.argv.index('--')+1:]
    run(args[1:],True,args[0],True)
