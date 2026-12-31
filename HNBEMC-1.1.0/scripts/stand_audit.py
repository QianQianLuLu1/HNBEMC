"""Measure the saved dais sections and clearances in the Donghu local frame."""
from collections import Counter,defaultdict
from math import dist
from mathutils.bvhtree import BVHTree
import numpy as np
from history_audit import parts,independent_faces
from mesh_health import array,component_ids
from structural_seams import closed_fan,volume
import stand_sections as sec


def tree(part,faces=None):
    if faces is None:faces=[tuple(f.vertices)for f in part.ob.data.polygons]
    return BVHTree.FromPolygons(part.points,faces)


def canopy(part,compare):
    me=part.ob.data
    idx=component_ids(len(part.points),array(me.edges,'vertices',np.int32,2))
    fabric=[];cells=defaultdict(list)
    for f in me.polygons:
        target=fabric if me.materials[f.material_index].name=='MAT_tensioned' else cells[idx[f.vertices[0]]]
        target.append(tuple(f.vertices))
    # Only the 25 main swept ribs/cables. The inclined props, end stays and
    # attachment hardware meet the membrane at the anchor nodes.
    pipes=[g for g in cells.values() if len(g)>40]
    compare('看台张拉膜下连续管肋、拉索分组',[Counter(map(len,pipes))[n] for n in (146,52,102)],[12,9,4],'根',0)
    xyz=np.array(part.points,dtype=float)
    assert all(closed_fan(g) and volume(g,xyz)>0 for g in pipes)
    internal=sum(independent_faces(part,[g]) for g in pipes)
    piercing=len(tree(part,fabric).overlap(tree(part,[f for g in pipes for f in g])))
    compare('看台单根管肋与拉索自交、肋索与膜面穿插',[internal,piercing],[0,0],'对',0)
    return {'连续管肋与拉索':len(pipes),'原分段端盖数':sum([12*18,9*10,4*10])*2,
            '保留端盖数':2*len(pipes),'自交面及穿膜面相交对数':[internal,piercing]}


def inspect(Part,compare):
    base=Part(sec.BASE);stairs=Part(sec.STAIRS);screen=Part(sec.UPPER)
    sail=Part('西看台｜三跨白色张拉膜与弧肋')
    rubber=Part('田径场_八道环线')
    xyz,blocks=parts(base)
    land,flights=parts(stairs)
    wall,g=parts(screen)
    # The on-ground sections each cover their bounding rectangle.
    # Reconstruct them exclusively from horizontal faces at z=0.
    def bottom(points,faces):
        points=[points[list(f)] for f in faces if max(abs(points[i,2]) for i in f)<.00001]
        xy=np.vstack(points)[:,:2]
        x,y=xy.min(0);a,b=xy.max(0)
        def signed(q):
            u,v=(q[:,:2]-q[0,:2]).T
            return (u@np.roll(v,-1)-v@np.roll(u,-1))*.5
        assert abs((a-x)*(b-y)+sum(map(signed,points)))<1e-6
        return [float(t) for t in (x,y,a,b)]
    feet=[bottom(xyz,blocks[0])]+[bottom(land,k) for k in flights]
    expect=list(sec.masks())
    compare('西看台地面截面数及各段外包坐标最大差',[len(feet),max(min(dist(q,p) for p in feet)for q in expect)],[11,0])
    compare('西看台南北梯段和分段坐席分离实体数',[len(flights)],[10],'件',0)
    climbs=[]
    for faces in flights:
        heights=[]
        for f in faces:
            q=land[list(f)]
            if np.ptp(q[:,2])<.0001 and min(q[:,2])>.05:
                heights.append(round(float(q[:,2].mean()),6))
        climbs.append(sorted(set(heights)))
    runs=[q for q in climbs if len(q)>3]
    seats=[q for q in climbs if len(q)==3]
    compare('看台两端各16级及八段三级坐席',[len(runs),len(seats)],[2,8],'段',0)
    for label,rows,target in [('梯面',runs,[sec.H-sec.RISER*k for k in range(16,0,-1)]),('坐席',seats,[.389,.693,.997])]:
        compare('西看台'+label+'各级标高最大差',[max(abs(a-b) for r in rows for a,b in zip(r,target,strict=True))],[0.])
    holes=[]
    for i in range(4):
        y=sec.Y+(i-1.5)*sec.DAIS_BAY
        top=tree(screen,g[0]).ray_cast((sec.X-3.06,y,sec.H+4),(0,0,-1))[0]
        holes.append(top.z-sec.H)
    compare('后墙四个斜撑留口下缘距看台面',holes,[2.52]*4)
    # Under the lip the rubber projects 0.35 m beyond the last white
    # lane line. Read both top and foot from the stored geometry.
    west=min(q.x for q in rubber.points)
    gap=west-max(q[2]for q in feet)
    lip=min(p.z for p in base.points if p.x>west)
    road=max(p.z for p in rubber.points if abs(p.x-west)<.001)
    compare('看台落地部分距跑道及台唇下净隙',[gap,lip-road],[.0125,.003])
    ring=tree(rubber)
    hits={'台基自交':independent_faces(base,blocks[:1]),'后墙自交':independent_faces(screen,g[:1]),
          '梯段及坐席自交和互交':independent_faces(stairs,flights),
          '后墙与张拉膜支架':len(tree(screen,g[0]).overlap(tree(sail))),
          '跑道与梯段及坐席':len(ring.overlap(tree(stairs))),'跑道与台基':len(ring.overlap(tree(base,blocks[0])))}
    compare('看台台基、梯段、坐席、后墙与跑道等分项交叉',hits.values(),[0]*len(hits),'对',0)
    return {'落地外包XY_m':feet,'梯面标高_m':runs,'坐席标高_m':seats,
            '斜撑留口下缘距台面_m':[round(x,6)for x in holes],
            '台基与跑道地脚净距_mm':round(gap*1000,6),'台唇与跑道净隙_mm':round((lip-road)*1000,6),
            '相交面数对':hits,'膜下构造':canopy(sail,compare),
            '范围':'台基与后墙检查主壳，坐席及梯段检查十个独立实体。管肋和拉索按整根查自交与穿膜。挂件、连接端及栏杆锚固未作全部互检。踏步及坐席规格由影像估计。'}
