"""Remeasure the inscription wall, its covered steps and points on the saved roof."""
from collections import defaultdict
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np
from mesh_health import array,component_ids
from structural_seams import closed_fan,volume
from site_sections import HISTORY_XY,HISTORY_BOUNDS,HISTORY_FOOT,HISTORY_PANEL
from history_shell import BASE,ROOF,LINK

def parts(part):
    mesh=part.ob.data
    idx=component_ids(len(part.points),array(mesh.edges,'vertices',np.int32,2))
    faces=defaultdict(list)
    for p in mesh.polygons:faces[idx[p.vertices[0]]].append(tuple(p.vertices))
    xyz=np.asarray(part.points,dtype=float)
    for ff in faces.values():
        assert closed_fan(ff) and volume(ff,xyz)>0
    return xyz,sorted(faces.values(),key=len,reverse=True)

def independent_faces(part,groups):
    # Exclude actual neighbours, not merely close vertices. Opposed seat
    # contacts between independently editable fascia pieces are intentional.
    faces=[f for sub in groups for f in sub]
    tree=BVHTree.FromPolygons(part.points,faces)
    return sum(a<b and set(faces[a]).isdisjoint(faces[b]) for a,b in tree.overlap(tree))

def roof_intervals(part,compare):
    # For each depth section take actual local peaks of the saved profile.
    # This does not read the number of rolls or the pitch from the generator.
    x,y=HISTORY_XY
    rows=defaultdict(list)
    for point in part.points:
        d=y-point.y
        if .12<d<1.10 and point.z>4.262:
            rows[round(d,5)].append(point)
    cam=bpy.data.objects['REF_motto']
    matrix=cam.matrix_world.normalized().inverted()
    c=cam.data
    def pixel(p):
        u,v,w=matrix@p
        f=-2000*c.lens/(c.sensor_width*w)
        return (1000-c.shift_x*2000+u*f,750+c.shift_y*2000-v*f)
    curves=[]
    # The return lip behind the drip has a partial section in this
    # elevation range. Only complete profiles traverse the entire pitch.
    span=max(map(len,rows.values()))
    for t,row in sorted(rows.items()):
        if len(row)<span:continue
        profile=sorted(row,key=lambda v:v.x)
        crests=[b for a,b,c1 in zip(profile,profile[1:],profile[2:]) if a.z<b.z>c1.z]
        if not curves:curves=[[]for _ in crests]
        for line,point in zip(curves,crests,strict=True):line.append(pixel(point))
    compare('题词碑前坡多道截面连续筒瓦数量',[len(curves)],[26],'垄',0)
    assert all(len(q)>=13 for q in curves)
    # X of twenty reflections in the 2000 x 1500 source, from the left
    # visible roll. The left-hand three lie behind the old trunk.
    scans=[]
    for v,obs in ((300,[477,537,605,670,743,801,867,933,994,1053,1112,1174,1230,1290,1348,1408,1468,1522,1579,1632]),
                  (320,[476,542,612,677,743,807,872,932,994,1066,1127,1188,1241,1305,1361,1420,1482,1529,1589,1643])):
        predicted=[]
        for line in curves[3:23]:
            choices=[a+(b-a)*(v-j)/(k-j)for (a,j),(b,k) in zip(line,line[1:]) if j<=v<k]
            predicted.append(round(choices[-1],3)if choices else None)
        residual=[round(b-a,3)for a,b in zip(obs,predicted) if b is not None]
        assert residual and len(residual)>=16
        scans.append({'行Y_px':v,'亮带X_px':obs,'实模瓦背投影X_px':predicted,'可比数':len(residual),
                      '平均绝对横差_px':round(sum(map(abs,residual))/len(residual),3),
                      '最大绝对横差_px':max(map(abs,residual))})
    return scans

def inspect(Part,compare):
    x,y=HISTORY_XY
    x0,y0,x1,y1=HISTORY_BOUNDS
    wall=Part(BASE);roof=Part(ROOF);link=Part(LINK)
    xyz,blocks=parts(wall)
    profile,cover=parts(roof)
    approach,steps=parts(link)
    compare('题词碑连通闭合件数（墙芯及挂板、瓦檐屋脊、过沟石板）',
            [len(blocks),len(cover),len(steps)],[37,1,16],'件',0)
    self_hits=[independent_faces(p,g) for p,g in ((wall,blocks[:1]),(roof,cover),(link,steps))]
    compare('碑身台基、屋盖与过沟石板非邻接面相交对数',self_hits,[0,0,0],'对',0)
    # Derive each finished tread from the complete upward-facing surface.
    tops=defaultdict(list)
    for f in wall.ob.data.polygons:
        if f.normal.z<.99999:continue
        q=xyz[list(f.vertices)]
        if q[0,2]<.52:tops[round(float(q[0,2]),5)].append((q,float(f.area)))
    z=[.084+(HISTORY_FOOT-.084)*k/3 for k in (1,2,3)]
    compare('北弯道碑前三层台阶顶面',sorted(tops),z)
    widths=[8.116-.216*i for i in range(3)]
    edge=[y0+.335*i for i in range(3)]
    size=[];front=[];tread=[]
    for key,sections in sorted(tops.items()):
        p=np.vstack([q for q,a in sections])
        size.append(float(np.ptp(p[:,0])))
        front.append(float(p[:,1].min()))
        tread.append(sum(a for q,a in sections))
    compare('碑前三层台阶全宽',size,widths)
    compare('碑前三层台阶前沿',front,edge)
    areas=[w*(y1-d) for w,d in zip(widths,edge)]
    compare('碑前三层台阶可见踏面总面积',tread,[a-b for a,b in zip(areas,[*areas[1:],7.532*1.097])],'m²')
    bulk=sum(a*(b-c)for a,b,c in zip(areas,z,[.032,*z[:2]]))
    for a,b,w,d in ((HISTORY_FOOT,.598,7.532,1.097),(.598,4.11,7.373,.906),
                    (4.11,4.169,7.74,1.848),(4.169,4.192,7.614,1.734)):
        bulk+=(b-a)*w*d
    actual=volume(blocks[0],xyz)
    compare('题词碑台阶与墙芯分层计算体积',[actual],[bulk],'m³')
    def island(nodes,group):
        return nodes[sorted({i for f in group for i in f})]
    panels=[island(xyz,g)for g in blocks[1:]]
    w,h,m,d=HISTORY_PANEL
    grey=[q for q in panels if abs(q[:,1].min()-(y-d))<.0001]
    compare('题词碑灰板及红框挂板分块数',[len(grey),len(panels)-len(grey)],[24,12],'块',0)
    compare('题词碑外露石板中心和下上沿',
            [(max(q[:,0].max() for q in grey)+min(q[:,0].min() for q in grey))/2,
             np.mean([q[:,1].min()+q[:,1].max() for q in grey])/2,
             min(q[:,2].min() for q in grey),max(q[:,2].max() for q in grey)],
            [x,y-d+.024,m-h/2+.0017,m+h/2-.0017])
    # Measure all panel backs against the front surface of the core.
    core=island(xyz,blocks[0]);body=core[(core[:,2]>.5979)&(core[:,2]<4.1101)]
    joint=min(float(v) for v in body[:,1] if v>y-.5)
    joint_error=max(abs(q[:,1].max()-joint)for q in panels)
    compare('各块挂板背面与墙芯最大接缝偏差',[joint_error],[0.],eps=.00005)
    compare('碑墙压顶与瓦檐底座接缝',[min(profile[:,2])-max(core[:,2])],[0.],eps=.00005)
    caps=[f for f in roof.ob.data.polygons if len(f.vertices)==16]
    compare('题词碑前坡和后坡瓦当圆心数',
            [sum((profile[list(f.vertices),1].mean()-y)*s>1.1 for f in caps)for s in (-1,1)],[26,26],'个',0)
    # Measure the two plan joints without reusing the bridge builder.
    import bend_strip
    path=Part(bend_strip.WALK)
    points=path.points
    # Outside endpoints of each top kerb segment are read from the saved mesh.
    outer=sorted((p.x,p.y) for p in points[9::11])
    assert len(outer)==381 and all(abs(p.z-.1045)<.0001 for p in points[9::11])
    def kerb(u):
        return next(b+(d-b)*(u-a)/(c-a)for (a,b),(c,d) in zip(outer,outer[1:])if a<=u<=c)
    joints=[];inner=[];samples=[]
    for g in steps:
        q=island(approach,g)
        front=q[q[:,1]<q[:,1].max()-.002]
        joints.extend(float(b-kerb(a))for a,b,c in front)
        inner.append(y0-float(q[:,1].max()))
        for t in (.05,.5,.95):
            a=q[:,0].min()+t*np.ptp(q[:,0])
            samples.append((float(a),(kerb(a)+y0)*.5,float(q[:,2].min())))
    compare('过沟石板与弧形路缘、首级台阶的两道缝宽极值',
            [min(joints),max(joints),min(inner),max(inner)],[.006]*4,eps=.00005)
    compare('过沟石板与路缘顶面高差',[max(approach[:,2])-points[9].z],[0.],eps=.00005)
    bed=Part(bend_strip.FOUNDATION)
    mesh=bed.ob.data
    idx=mesh.materials.find('MAT_groveSoil')
    bvh=BVHTree.FromPolygons(bed.points,[tuple(f.vertices)for f in mesh.polygons if f.material_index==idx])
    samples.extend((a,b,float(core[:,2].min()))for a in np.linspace(x0+.02,x1-.02,11)
                   for b in np.linspace(y0+.02,y1-.02,5))
    err=max(abs(z-bvh.ray_cast((a,b,.078),(0,0,-1),.08)[0].z) for a,b,z in samples)
    compare('题词碑台基与过沟板底至承托面最大高差',[err],[0.],eps=.00005)
    return {'台阶顶高_m':sorted(tops),'台基与墙芯体积_m3':round(actual,6),'灰板数':len(grey),
            '红框数':len(panels)-len(grey),'挂板背缝最大差_mm':round(float(joint_error)*1000,6),
            '承托采样数':len(samples),'承托高差最大值_mm':round(err*1000,6),
            '过沟石板数':len(steps),'过沟缝宽范围_mm':[round(1000*v,4)for v in (min(joints+inner),max(joints+inner))],
            '屋盖闭合件数':len(cover),'屋盖面数':len(cover[0]),'屋盖体积_m3':round(volume(cover[0],profile),6),
            '非邻接面相交对数':self_hits,'瓦当数':len(caps),'瓦垄另读':roof_intervals(roof,compare),
            '说明':'北弯道题词碑。依次检查连体台基及墙芯、整座屋盖、过沟石板。排除共享顶点的相邻面，不计预留接触面。照片取可见中段 20 条亮带，按原机位与网格瓦背截线比较。亮带偏移也受反光和畸变影响。未见交点留空，未计入固定的 820 项照片对照。左右端、背面、树冠、台阶和缝宽均为推测。'}
