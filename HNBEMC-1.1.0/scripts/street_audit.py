"""Read individual furniture soles, adjacent surfaces and tree openings.
Runs in a new Blender process. No placement record is used for the tests.
"""
from collections import Counter,defaultdict
import bpy
import numpy as np
from crown_check import surface
from road_fittings import UNITS
from avenue_paint import COLORS
from street_units import TYPES,PREFIX,COL
from history_audit import parts,independent_faces

# Both possible supports and raised surfaces that must not intrude. The
# parking paint, tree surrounds, step edges and medians have separate levels.
TOPS=('远景地坪','校园地块','人行道','修业大道｜人行道砖','路缘石','道路',
      '老教学区｜分区前坪','修业大道｜树池与地被','西看台外｜宿舍路停车带和路沿',
      '立达楼｜门廊下车道和两侧铺装','致广楼｜双环绿篱广场',
      '修业大道｜校训石所在中央绿岛与导流带','路径边缘｜乔灌木根部开口与种植土',
      '博达楼｜东翼草坪与服务大厅汀步','景观湖｜环路树池与石材压顶',
      *COLORS,*UNITS)

def objects():
    units=defaultdict(list)
    for ob in bpy.data.collections[COL].objects:
        if ob.type!='MESH':continue
        assert ob.name.startswith('SM_'+PREFIX) and not ob.hide_render
        tag=ob.name.split('｜',1)[-1].split('_')[0]
        assert tag in TYPES and ob['设施分组']==tag
        units[tag].append(ob)
    return {k:sorted(units[k],key=lambda p:p.name) for k in TYPES}

def globe_points(Part):
    from types import SimpleNamespace
    return SimpleNamespace(points=[p for ob in objects()[TYPES[0]] for p in Part(ob.name[3:]).points])

def sole(ob):
    m=ob.data
    v=np.array([ob.matrix_world@p.co for p in m.vertices],float)
    z=v[:,2].min()
    sections=[v[list(f.vertices)]for f in m.polygons if f.normal.z<-.9999 and
              abs(v[f.vertices[0],2]-z)<.00001]
    assert all(np.max(abs(q[:,2]-z))<.00001 for q in sections)
    return v,sorted(sections,key=lambda q:tuple(q[:,:2].mean(axis=0)))

def table():
    values=objects()
    assert [len(v)for v in values.values()]==[16,42,11,9,11,3,2]
    chart={k:[] for k in values}
    records=[]
    for kind,obs in values.items():
        for ob in obs:
            v,feet=sole(ob)
            count={TYPES[3]:3,TYPES[4]:4,TYPES[5]:2}.get(kind,1)
            assert len(feet)==count and all(len(q)==(16 if kind==TYPES[2] else 4)for q in feet),ob.name
            for section in ([[q]for q in feet]if kind==TYPES[5]else [feet]):
                u=np.vstack(section)
                x,y=(u[:,:2].max(axis=0)+u[:,:2].min(axis=0))*.5
                w,h=np.ptp(u[:,:2],axis=0)
                # Retain the complete bin roof and 770 mm seat reservation,
                # as in the previous edition. Their supports are narrower.
                if kind==TYPES[3]:
                    w,h=np.ptp(v[:,:2],axis=0)
                elif kind==TYPES[4]:
                    w,h=np.ptp(v[:,0]),.77
                    assert max(abs(v[:,1]-y))<.385
                chart[kind].append([float(round(u,4))for u in (x,y,w,h)])
                records.append({'类型':kind,'组内序号':len(chart[kind]),'对象':ob.name,'网格':ob.data.name,
                    '底标高_m':round(float(u[0,2]),7),
                    '底面XY_m':[np.round(q[:,:2],8).tolist() for q in section]})
    assert len(records)==97 and sum(len(t['底面XY_m'])for t in records)==148
    return chart,records

def ground(centres,names=TOPS):
    points=np.array(centres,float)
    output=[]
    for name in names:
        ob=bpy.data.objects['SM_'+name]
        assert not ob.hide_render
        v,f=surface(ob)
        p=v[f]
        area=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        keep=(area[:,2]>1.e-10)&(p[:,:,2].min(axis=1)<.27)&(p[:,:,2].max(axis=1)>-.13)
        ids=np.flatnonzero(keep)
        p=p[ids]
        a=p[:,:,:2].min(axis=1);b=p[:,:,:2].max(axis=1)
        use=np.zeros(len(ids),bool)
        for x,y,w,h in points:
            use|=(a[:,0]<x+w/2+.03)&(a[:,1]<y+h/2+.03)&(b[:,0]>x-w/2-.03)&(b[:,1]>y-h/2-.03)
        m=ob.data
        groups=defaultdict(list)
        for i in ids[use]:
            q=v[f[i]]
            key=m.materials[m.loop_triangles[int(i)].material_index].name
            groups[key].append(np.round(q,8).tolist())
        output.extend({'对象':ob.name,'材质':key,'三角形_m':rows}for key,rows in groups.items())
    return output

def inspect(Part,compare):
    chart,records=table()
    pool=Counter(o.data for obs in objects().values()for o in obs)
    meshes={}
    for me,n in sorted(pool.items(),key=lambda s:s[0].name):
        obj=next(o for obs in objects().values() for o in obs if o.data==me)
        part=Part(obj.name[3:])
        v,g=parts(part)
        # Faces on two abutting manufactured parts may touch at a support.
        # Check each distinct closed component against itself.
        crossings=sum(independent_faces(part,[s]) for s in g)
        assert crossings==0,(obj.name,crossings)
        meshes[me.name]={'实例':n,'面':len(me.polygons),'顶点':len(me.vertices),
                         '连通闭合件':len(g),'件内非邻面相交':crossings}
    pits=Part('修业大道｜树池与地被')
    v,g=parts(pits)
    compare('沿路设施对象、共享或独立原型、地脚和修业大道树池',
            [sum(pool.values()),len(pool),sum(len(q['底面XY_m']) for q in records),len(g)],
            [94,11,148,36],'处',0)
    soil=[p for p,d in pits.horizontal('dirt') if abs(p[2]-.106)<.00001]
    # Check the entire underside, including the annular stone bearing.
    feet=[q for q in pits.ob.data.polygons if q.normal.z<-.9999]
    assert len(soil)==36 and len(feet)==5*36 and independent_faces(pits,g)==0
    dirt=pits.ob.data.materials.find('MAT_dirt')
    assert sum(q.material_index==dirt for q in feet)==36
    tree=[o for o in bpy.data.collections['COL_植被_乔木'].objects if o.type=='MESH']
    roots=np.asarray([o.matrix_world.translation for o in tree])
    slots=[]
    for solid in g:
        vertices=v[sorted({i for face in solid for i in face})]
        bottom=vertices[abs(vertices[:,2])<.00002]
        a,b=bottom[:,:2].min(axis=0)
        c,d=bottom[:,:2].max(axis=0)
        xy=np.array([(a,b),(c,b),(c,d),(a,d)])
        assert len(bottom)==8 and np.allclose(np.ptp(vertices[:,:2],axis=0),[c-a,d-b])
        assert all(np.linalg.norm(bottom[:,:2]-p,axis=1).min()<1.e-6 for p in xy)
        mid=xy[:,:2].mean(axis=0)
        ix=np.where((abs(roots[:,:2]-mid)<=.77).all(axis=1)&(abs(roots[:,2]-.106)<.00002))[0]
        assert len(ix)==1,(mid,ix)
        i=ix[0]
        slots.append({'乔木':tree[i].name,'树根_m':np.round(roots[i],7).tolist(),
                      '树池底面XY_m':np.round(xy[:,:2],8).tolist()})
    assert len({r['乔木']for r in slots})==36
    centres=[row for rows in chart.values()for row in rows]
    for q in slots:
        pts=np.array(q['树池底面XY_m'])
        centres.append([*pts.mean(axis=0),*np.ptp(pts,axis=0)])
    return chart,{'原型':meshes,'实模':records,'树池':slots,'邻近顶面':ground(centres)}
