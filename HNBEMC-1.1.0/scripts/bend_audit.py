"""Remeasure the northern walk and its bearings on the reopened final model."""
from collections import Counter
from itertools import combinations
import json
import numpy as np
from mathutils.bvhtree import BVHTree
from history_audit import parts,independent_faces
from history_shell import LINK
from bend_strip import WALK,EDGE,CHAIRS,FOUNDATION,STEPS,NORTH_LIGHTS
from bend_walk import LINES,PALE,DARK,GRATE
import bend_readings as survey

def tree(part):
    return BVHTree.FromPolygons(part.points,[tuple(f.vertices)for f in part.ob.data.polygons])

def polygons(part,xyz,compare):
    """Independently evaluate each distance as the area of a triangle
    divided by half its base. Compare the saved CORNER data in metres."""
    mesh=part.ob.data
    names=[m.name.removeprefix('MAT_') for m in mesh.materials]
    faces=[p for p in mesh.polygons if names[p.material_index] in (PALE,DARK,GRATE)]
    counts=Counter(names[p.material_index] for p in faces)
    assert all(len(f.vertices)==4 and f.normal.z>.99999 for f in faces)
    loops=np.array([list(f.loop_indices)for f in faces])
    q=xyz[[list(f.vertices)for f in faces],:2]
    greatest=0.
    for name,side in zip(LINES,[0,2,1,3]):
        channel=mesh.attributes[name]
        assert (channel.domain,channel.data_type)==('CORNER','FLOAT')
        raw=np.empty(len(mesh.loops),'f4')
        channel.data.foreach_get('value',raw)
        saved=raw[loops].astype(float)
        a=q[:,side,:][:,None]
        b=q[:,(side+1)%4,:][:,None]
        twice=(a-q)[:,:,0]*(b-q)[:,:,1]-(a-q)[:,:,1]*(b-q)[:,:,0]
        expected=twice/np.linalg.norm(b-a,axis=2)
        assert expected.min()>-1.e-7 and (saved>.005).sum()==2*len(faces)
        greatest=max(greatest,float(abs(expected-saved).max()))
    compare(part.ob.name[3:]+'四边垂距面角属性最大误差',[greatest],[0.],eps=.00005)
    labels=tuple(sorted(counts))
    for k in labels:
        m=mesh.materials[names.index(k)]
        nodes=m.node_tree.nodes
        assert sorted(n.attribute_name for n in nodes if n.type=='ATTRIBUTE' and
                      n.outputs['Fac'].is_linked)==sorted(LINES)
        assert any(n.type=='UVMAP' and n.uv_map=='米制展开' and n.outputs['UV'].is_linked for n in nodes)
    return {'分材质面数':{k:counts[k] for k in labels},'垂距读数':int(loops.size)*4,
            '最大差_mm':round(greatest*1000,7)}

def bottom(xyz,faces):
    v=xyz[sorted({i for f in faces for i in f})]
    return v[v[:,2]<v[:,2].min()+.00001]

def contact(points,obj,inset=.002):
    middle=points.mean(axis=0)
    errors=[]
    for x,y,z in np.vstack((middle,(1-inset)*points+inset*middle)):
        hit,_,_,_=obj.ray_cast((x,y,.205),(0,0,-1),.3)
        assert hit is not None,(x,y,z)
        errors.append(abs(float(z)-hit.z))
    return len(errors),max(errors)

def benches(geometry,pad,compare):
    xyz,faces=geometry
    feet=0;samples=0;largest=0.
    for seat in faces:
        p=bottom(xyz,seat)
        # The two feet are 1.184 m apart. No diagonal on one foot exceeds 0.44 m.
        distances=np.linalg.norm(p-p[0],axis=1)
        for q in (p[distances<.5],p[distances>.5]):
            assert len(q)>=4 and np.ptp(q[:,2])<.00002
            n,err=contact(q,pad)
            feet+=1;samples+=n;largest=max(largest,err)
    compare('北弯道双人石凳落脚数',[feet],[12],'处',0)
    compare('十二支脚至座凳平台最大承托差',[largest],[0.],eps=.00005)
    return {'支脚数':feet,'测点数':samples,'最大承托差_mm':round(largest*1000,6)}

def stones(geometry,foundation,ground,compare):
    xyz,faces=geometry
    rows=[]
    for island in faces:
        p=bottom(xyz,island)
        assert len(p)==4 and abs(p[0,2]-p[:,2]).max()<.00001
        elevated=p[0,2]>.01
        n,err=contact(p,foundation if elevated else ground)
        center=p.mean(axis=0)
        rows.append({'底心_m':np.round(center,6).tolist(),'测点数':n,
                     '承托':'垫层'if elevated else '原地坪','最大承托差_mm':round(err*1000,6)})
    count=Counter(q['承托']for q in rows)
    compare('林下汀步在垫层和原地坪上的块数',[count['垫层'],count['原地坪']],[23,16],'块',0)
    compare('汀步底心及向内缩进的四角最大承托差',[max(q['最大承托差_mm']for q in rows)],[0.],'mm',.05)
    return rows

def lights(Part,walk,ground,compare):
    part=Part('田径场_围栏与照明')
    footway=tree(Part('人行道'))
    mount=part.ob.data.materials.find('MAT_#92958F')
    discs=[np.array([part.points[i]for i in f.vertices],dtype=float)for f in part.ob.data.polygons
           if f.material_index==mount and len(f.vertices)==24 and f.normal.z<-.999]
    assert len(discs)==2
    # Shortest horizontal distance from the footing centre to any segment
    # of the actual outer kerb. Subtract the measured circumscribing radius.
    xy=walk[9::11,:2];a=xy[:-1];d=xy[1:]-a
    result=[]
    for i,p in enumerate(sorted(discs,key=lambda p:p[:,0].mean())):
        x,y,z=ctr=p.mean(axis=0)
        radius=float(np.linalg.norm(p-ctr,axis=1).max())
        compare(('西北','东北')[i]+'灯柱底盘中心和半径',[x,y,z,radius],[*NORTH_LIGHTS[i],.22],eps=.00005)
        t=np.clip(((ctr[:2]-a)*d).sum(axis=1)/(d*d).sum(axis=1),0,1)
        gap=float(np.linalg.norm(a+d*t[:,None]-ctr[:2],axis=1).min())-radius
        assert gap>.01,gap
        n,err=contact(p,footway if i==0 else ground,0.)
        compare(('西北','东北')[i]+'灯座底盘承托最大差',[err],[0.],eps=.00005)
        result.append({'底心_m':np.round(ctr,6).tolist(),'外缘至路缘净距_m':round(gap,6),
                       '测点数':n,'最大承托差_mm':round(err*1000,6)})
    return result

def arbor(Part,compare):
    """Separate zero-depth bearing contacts from triangle intersections."""
    from grove_roof import SHED,ROOF
    from structural_seams import volume
    shed=Part(SHED);roof=Part(ROOF)
    v,groups=parts(shed);w,caps=parts(roof)
    compare('六角亭亭基柱凳与重檐盖连通闭合件数',[len(groups),len(caps)],[16,1],'件',0)
    intersections=[sum(independent_faces(shed,[q])for q in groups),independent_faces(roof,caps)]
    compare('六角亭亭基柱凳与重檐盖各件内部非邻面相交对数',intersections,[0,0],'对',0)
    def points(g):return v[sorted({p for f in g for p in f})]
    base,=[g for g in groups if min(points(g)[:,2])<.01]
    rest=[g for g in groups if g is not base]
    pillars=[g for g in rest if points(g)[:,2].max()>3]
    benches=[g for g in rest if 1.3<points(g)[:,2].max()<1.4]
    compare('亭柱、连栏坐凳及石桌椅件数',[len(pillars),len(benches),len(rest)-len(pillars+benches)],
            [6,4,5],'件',0)
    compare('亭基及立柱、梁枋相接面标高',
            [max(points(base)[:,2]),min(w[:,2])],[.4485,3.2315],eps=.00005)
    compare('六角亭六根柱础外沿上口高度',
            [max(bottom(v,g)[:,2])+.157 for g in pillars],
            [min(h for h in points(g)[:,2] if h>.5)for g in pillars],eps=.00005)
    face_trees=[BVHTree.FromPolygons(shed.points,g)for g in rest]
    overlap=sum(len(a.overlap(b))for a,b in combinations(face_trees,2))
    compare('六角亭上部十五件柱凳桌椅相交对数',[overlap],[0],'对',0)
    def on_bearing(mesh,nodes,z,direction,contacts):
        faces=[p.vertices[:]for p in mesh.ob.data.polygons if p.normal.z*direction>.9999 and
               np.max(abs(nodes[list(p.vertices),2]-z))<.00005]
        target=BVHTree.FromPolygons(mesh.points,faces)
        errors=[]
        for x,y,h in contacts:
            hit=target.ray_cast((x,y,z+.107*direction),(0,0,-direction),.2)[0]
            assert hit is not None,(mesh.ob.name,x,y,h)
            errors.append(float(abs(h-hit.z)))
        return len(errors),max(errors)
    n,dev=on_bearing(shed,v,.4485,1,np.vstack([bottom(v,g)for g in rest]))
    k,cap=on_bearing(roof,w,3.2315,-1,np.vstack([points(g)[points(g)[:,2]>3.2]for g in pillars]))
    compare('亭内十五件底面至亭基、柱头至梁枋最大承托差',[dev,cap],[0.,0.],eps=.00005)
    compare('六角亭三级踏面相对标高',sorted(set(np.round(points(base)[:,2],5))),[0.,.158,.309,.4485],eps=.00005)
    readings=[]
    for obj,nodes in ((shed,v),(roof,w)):
        mesh=obj.ob.data
        mesh.calc_loop_triangles()
        face=np.array([q.vertices[:]for q in mesh.loop_triangles])
        q=nodes[face]
        d=np.roll(q,-1,axis=1)-q
        twice=np.linalg.norm(np.cross(d[:,0],d[:,1]),axis=1)
        height=twice/np.linalg.norm(d,axis=2).max(axis=1)
        readings.append({'网格':mesh.name,'面数':len(mesh.polygons),'三角数':len(q),
                         '最短高_mm':round(float(min(height))*1000,5)})
        assert min(height)>.002
    return {'分件':readings,'亭身与屋盖闭合件数':[len(groups),len(caps)],'各件内部相交对数':intersections,
            '柱凳桌椅相交对数':overlap,'承托测点数':[n,k],'最大承托差_mm':round(max(dev,cap)*1000,7),
            '屋盖封闭体积_m3':round(volume(caps[0],w),6),
            '解释':'封闭体积包含梁枋、槛窗、宝顶及檐下结构。按网格验证从亭基到柱、座凳、桌椅，以及柱头至梁枋的标高和投影承托。可见翼角保留图像定位，其他曲线和隐蔽结构为推估。'}

def garden(Part,compare,trees):
    """Recheck blade roots, leaf heights and local material assignments."""
    import bpy
    from grove_surface import GARDEN,TURF,FALL
    from history_shell import BASE
    part=Part(GARDEN)
    info=part.ob.data
    grass=info.materials.find('MAT_'+TURF);dry=info.materials.find('MAT_'+FALL)
    assert min(grass,dry)>=0
    obj=tree(part)
    hard={k:len(obj.overlap(t))for k,t in trees.items() if k!=FOUNDATION}
    hard[BASE]=len(tree(Part(BASE)).overlap(obj))
    compare('北弯道地被落叶与石铺、排水、凳台、汀步、过沟板及题词碑相交',
            list(hard.values()),[0]*6,'对',0)
    xyz=np.array(part.points,float)
    blades=[p for p in info.polygons if p.material_index==grass and min(xyz[p.vertices[:],2])<.03205]
    base=xyz[[f.vertices[:2]for f in blades]].reshape(-1,3)
    assert len(base)==2*len(blades)>0
    def height(section,surface):
        errors=[]
        for x,y,z in section:
            pos=surface.ray_cast((x,y,.179),(0,0,-1),.183)[0]
            assert pos is not None,(x,y,z)
            errors.append(abs(float(z-pos.z)))
        return max(errors)
    floor=trees[FOUNDATION]
    ground=height(base,floor)
    drops=[p for p in info.polygons if p.material_index==dry]
    from mesh_health import array,component_ids
    from collections import defaultdict
    ids=component_ids(len(xyz),array(info.edges,'vertices',np.int32,2))
    individual=defaultdict(set)
    for f in drops:
        individual[ids[f.vertices[0]]].update(f.vertices)
    assert all(len(q)==7 for q in individual.values()) and len(drops)==6*len(individual)
    lowest=xyz[[min(q,key=lambda j:(xyz[j,2],j))for q in individual.values()]]
    high=lowest[:,2]>.06
    on_walk=height(lowest[high],trees[WALK])
    on_soil=height(lowest[~high],floor)
    compare('草根至垫层、落叶最低点至步道和覆土面的距离上界',
            [ground,on_walk,on_soil],[.000001,.00038,.00035],eps=.00002)
    # The same object contains litter on two different surfaces. Assign the
    # entire connected leaf by its support, not by the height of each tip.
    # Check each vertex against the saved plane, including the curled rim.
    walk_vertices=np.zeros(len(xyz),bool)
    for above,group in zip(high,individual.values(),strict=True):
        if above:walk_vertices[list(group)]=True
    for above,surface,z in ((True,trees[WALK],.084),(False,floor,.032)):
        for idx,group in enumerate(individual.values()):
            if high[idx]!=above:continue
            for j in group:
                x,y,h=xyz[j]
                hit=surface.ray_cast((x,y,.179),(0,0,-1),.183)[0]
                assert hit is not None and abs(hit.z-z)<.00005 and h>hit.z,(x,y,h,hit)
    from site_sections import oval_geometry
    from bend_strip import INNER
    cx,cy,r,t,_=oval_geometry(json.loads((survey.ROOT/'data/site.json').read_bytes())['track']['points'])
    xy=xyz[:,:2]-[cx,cy+t]
    assert xy[:,1].min()>0
    # The centre is outside every face of this half arc. The nearest point
    # must lie on an edge. Project onto the finite segments in the XY plane.
    edges=array(info.edges,'vertices',np.int32,2)
    assert (walk_vertices[edges[:,0]]==walk_vertices[edges[:,1]]).all()
    start=xy[edges[:,0]]
    vec=xy[edges[:,1]]-start
    sq=(vec*vec).sum(axis=1)
    u=np.clip(np.divide(-(start*vec).sum(axis=1),sq,out=np.zeros_like(sq),where=sq>0),0,1)
    gaps=np.linalg.norm(start+u[:,None]*vec,axis=1)-r
    paved=walk_vertices[edges[:,0]]
    nearest=[float(gaps[~paved].min()),float(gaps[paved].min())]
    compare('北弯道草叶及土上落叶距第八道外缘逾两米，铺面落叶在步道内缘外',
            [int(nearest[0]>2.),int(nearest[1]>=INNER)],[1,1],'判定',0)
    plants=[o for o in bpy.data.collections['COL_植被_灌木'].objects if '林下叶色'in o]
    species={o.data for o in plants}
    bark=[o for o in bpy.data.collections['COL_植被_乔木'].objects if '树皮依据'in o]
    compare('弯道近景补纵纹的乔木、灌木和共享灌木原型数',[len(bark),len(plants),len(species)],[20,85,4],'项',0)
    actual={}
    for me in sorted(species,key=lambda m:m.name):
        assert me.name.startswith('BOT_') and me['原型'] in bpy.data.meshes
        source=bpy.data.meshes[me['原型']]
        leaves=[p for p in me.polygons if p.material_index==1]
        assert len(leaves)%2==0 and len(me.polygons)==len(source.polygons)
        attr=me.attributes['中脉距离']
        assert attr.domain=='POINT' and attr.data_type=='FLOAT'
        val=np.empty(len(me.vertices),'f4')
        attr.data.foreach_get('value',val)
        pairs=np.array([p.vertices[:]for p in leaves]).reshape(-1,2,4)
        assert np.array_equal(pairs[:,0,(0,3)],pairs[:,1,(0,1)])
        assert (val[pairs]==[[0,1,1,0],[0,0,1,1]]).all()
        actual[me.name]=len(pairs)
    return {'补纵纹乔木':len(bark),'局部灌木':len(plants),'局部原型叶片数':actual,
            '草叶片数':len(blades),'草根测点数':len(base),
            '落叶在步道及覆土上': [int(high.sum()),int((~high).sum())],
            '落叶逐顶点承托数':sum(len(g)for g in individual.values()),
            '草叶与土上落叶、步道落叶至八道外缘最短净距_m':[round(v,6) for v in nearest],
            '承托最大差_mm':[round(1000*v,6) for v in (ground,on_walk,on_soil)],
            '与硬质构件相交对数':hard,
            '说明':'地被、落叶计为场地细部。分组核对每片草叶根部两角与垫层，以及每片落叶最低点与支承面的高差。落叶底留约 0.35 到 0.38 毫米渲染偏置。涂白、灌木叶色和密度均为估计。'}

def inspect(Part,compare):
    names=[WALK,EDGE,FOUNDATION,CHAIRS,STEPS,LINK]
    objects={k:Part(k)for k in names}
    data={k:parts(p)for k,p in objects.items()}
    solids={k:len(g) for k,(xyz,g)in data.items()}
    compare('北弯道主铺、沟台、垫层、座凳、汀步、过沟板连通闭合件数',
            list(solids.values()),[1,14,1,6,39,16],'件',0)
    hits={k:independent_faces(p,data[k][1]) for k,p in objects.items()}
    compare('北弯道六组几何内部非邻接面相交对数',list(hits.values()),[0]*6,'对',0)
    trees={k:tree(p)for k,p in objects.items()}
    gaps={a+' / '+b:len(trees[a].overlap(trees[b]))
          for a,b in combinations([WALK,EDGE,CHAIRS,STEPS,LINK],2) if (a,b)!=(EDGE,CHAIRS)}
    compare('北弯道不同组之间的相交对数（不含垫层、支脚与台面接触）',list(gaps.values()),[0]*9,'对',0)
    panels={k:polygons(objects[k],data[k][0],compare)for k in (WALK,EDGE)}
    compare('弯道随板着色浅板、镶条、平台及沟盖数',
            [panels[k]['分材质面数'][m] for k,m in ((WALK,PALE),(WALK,DARK),(EDGE,PALE),(EDGE,GRATE))],
            [1140,760,190,251],'片',0)
    ground=tree(Part('校园地块'))
    support=benches(data[CHAIRS],trees[EDGE],compare)
    slabs=stones(data[STEPS],trees[FOUNDATION],ground,compare)
    lamps=lights(Part,data[WALK][0],ground,compare)
    prior=json.loads(survey.OLD.read_bytes())
    current=survey.extract(objects[WALK],PALE)
    def require(ok,msg):
        if not ok:raise ValueError(msg)
    delta=survey.compare_frames(current,prior,require)
    frames={k:survey.sha(survey.ROOT/v['原片'])for k,v in current['机位'].items()}
    return {'林下植被':garden(Part,compare,trees),'六角亭':arbor(Part,compare),'连通闭合件数':solids,'内部非邻接面相交对数':hits,'分组相交对数':gaps,
            '按板定位':panels,'座凳':support,'汀步':slabs,'场地灯':lamps,
            '前版存档SHA256':prior['前版存档SHA256'],'原片SHA256':frames,
            '本版石铺':current,'两版截线对照':delta,
            '说明':'在校方 50_l、50_r 各取十条水平截线，投影主步道浅色板区两侧。近段参与构形，远段受遮挡、平台分岔和透视影响。保留全部四十个读数，不并入 820 项，也不作独立检查点。平台、汀步、沟盖、灯位和树冠尺寸含推估。沟盖长孔用着色凹槽表示。'}
