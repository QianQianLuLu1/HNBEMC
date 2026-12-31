"""Measure the football field from stored faces and the four net lattices."""
from math import dist
import bpy
import numpy as np
from history_audit import parts,independent_faces
from pitch_surface import PITCH,EQUIPMENT,COLOURS
from site_sections import FOOTBALL,PRACTICE_NETS
from verify_surfaces import metric
from structural_seams import volume

def intervals(tri,axis,station):
    """Union of the painted intervals on a transverse section."""
    cuts=[]
    for f in tri:
        if not min(f[:,axis])<=station<max(f[:,axis]):continue
        stations=[]
        for a,b in zip(f,(f[1],f[2],f[0])):
            if (a[axis]<=station)==(b[axis]<=station):continue
            p=a+(b-a)*((station-a[axis])/(b[axis]-a[axis]))
            stations.append(float(p[1-axis]))
        cuts.append((min(stations),max(stations)))
    merged=[]
    for a,b in sorted(cuts):
        if merged and a<=merged[-1][1]+1e-6:
            merged[-1][1]=max(merged[-1][1],b)
        else:merged.append([a,b])
    return merged

def nets(Part,compare):
    x,y,w,h=FOOTBALL
    goals=[(x,y+k*h/2,'北门' if k>0 else '南门',3.66,2.544,EQUIPMENT)
           for k in (-1,1)]
    for a,b,s in PRACTICE_NETS:
        k='东' if s>0 else '西'
        goals.append((a,b,'训练门'+k,2.49,2.104,'田径场｜南半场训练小球门·'+k))
    rows=[]
    for u,v,name,r,height,obj in goals:
        mobile=r<3
        pole=Part(obj)
        feet=[p for p,d in pole.horizontal('#F6F5E8',20)if abs(p[1]-v)<3 and p[2]<.2]
        expected=sorted([(u,v+s*r) if mobile else(u+s*r,v) for s in (-1,1)])
        compare(name+'两根门柱脚坐标差',[max(dist(p[:2],q)for p,q in zip(sorted(feet),expected,strict=True))],[0.])
        compare(name+'门柱脚标高',[p[2] for p in feet],[.104 if mobile else .109]*2)
        ob=bpy.data.objects['球网｜'+name]
        assert not ob.hide_render and ob.type=='CURVE' and ob.data.bevel_depth>0
        compare(name+'网绳对象原点',tuple(ob.matrix_world.translation),(u,v,0))
        curves=ob.data.splines
        ends=[]
        from collections import Counter
        knots=Counter()
        for path in curves:
            assert path.type=='POLY'
            if len(path.points)>=20 and abs(path.points[0].co.z-height)<.0001:
                ends.append(max(path.points,key=lambda p:abs(p.co[0 if mobile else 1])if p.co.z>height-.13 else -1))
            knots.update(tuple(round(a,5) for a in p.co[:3])for p in path.points)
        # Measure the upper back edge at the centre knot, not at its header.
        centre=next(v for v in ends if abs(v.co[1 if mobile else 0])<.0001)
        compare(name+'后网上缘中点下垂量',[height-centre.co.z],[.107])
        shared=sum(t>1 for t in knots.values())
        n,m,depth=(34,14,5)if mobile else(50,18,6)
        # The side webs also meet both ends of the cross-field cords.
        expected_nodes=(n+1)*(depth-1+m-1)+2*(m-1)*(depth-1)
        compare(name+'横纵网交叉处共点数',[shared],[expected_nodes],'点',0)
        rows.append({'名称':name,'门柱轴距_m':round(dist(*feet),6),'绳数':len(curves),'交叉点':shared,
                     '上缘中点下垂_m':round(height-centre.co.z,5)})
    return rows

def inspect(Part,compare,record):
    x,y,w,h=FOOTBALL
    field=Part(PITCH)
    xyz,groups=parts(field)
    mesh=field.ob.data
    compare('球场草皮与全部场线闭合件数',[len(groups)],[1],'件',0)
    hits=independent_faces(field,groups)
    compare('球场壳体非邻接面相交对数',[hits],[0],'对',0)
    slots=[mesh.materials.find('MAT_'+s)for s in COLOURS]
    assert min(slots)>=0
    top=[(f,slots.index(f.material_index))for f in mesh.polygons if f.normal.z>.99]
    painted=np.array([xyz[list(f.vertices)]for f,k in top if k==2])
    for q in (-1,1):
        a=intervals(painted,1,y+q*h/4)
        b=intervals(painted,0,x+q*w*.383)
        compare(('南'if q<0 else'北')+'半场白色边线中心横坐标',[(l+r)/2 for l,r in a],[x-w/2,x+w/2])
        compare(('西'if q<0 else'东')+'侧白色底线与中线纵坐标',[(l+r)/2 for l,r in b],[y-h/2,y,y+h/2])
        compare('白线截宽，'+('左侧'if q<0 else'右侧'),[r-l for l,r in a+b],[.14,.14,.14,.145,.14])
    cut=intervals(painted,0,x)
    compare('南北底线、小禁区、大禁区、罚球点、罚球弧、中圈和中心点',
            [(l+r)/2 for l,r in cut],sorted([y]+[y+s*t for s in (-1,1)
            for t in (9.15,h/2-20.15,h/2-16.5,h/2-11,h/2-5.5,h/2)]))
    bands=[];areas=[0.]*17
    surface=[]
    for f,k in top:
        q=xyz[list(f.vertices)]
        assert len(q)==3
        surface.append((q[:,:2]*1000).tolist())
        if k==2:continue
        j=round((q[:,1].mean()-y)/(h/16))+8
        assert k==1-j%2
        areas[j]+=f.area
    compare('十七条草带含两端裁切带的逐带净面积',areas,record['草带面域_m2'],'m²',.003)
    for k in (0,1):
        faces=[xyz[list(f.vertices)]for f,slot in top if slot==k]
        for lo,hi in intervals(faces,0,x-24.44):
            if hi-lo>.37:bands.append((lo,hi,k))
    edges=sorted(set(round(b,4)for a,b,k in bands if .2<abs(b-y)<50))
    compare('实模深浅色带十六道分界',edges,[y+(i+.5)*h/16 for i in range(-8,8)])
    actual=metric(surface)
    compare('足球场顶面短高不足2毫米或长高比超过1000的三角数',
            [actual['最短高不足2mm'],actual['超过1000比1']],[0,0],'面',0)
    white=sum(f.area for f,k in top if k==2)
    compare('白线与草带覆盖面积',[white,sum(areas)+white],
            [record['白线并集_m2'],record['边界面积_m2']],'m²',.004)
    v=volume(groups[0],xyz)
    compare('球场壳体与两层高度计算体积',[v],[record['边界面积_m2']*.015+record['白线并集_m2']*.005],'m³',.001)
    return {'闭合壳体数':len(groups),'非邻接面相交对数':hits,'草带界线Y_m':edges,'白线并集_m2':round(white,6),
            '顶面面积_m2':round(sum(areas)+white,6),'体积_m3':round(v,6),'实模顶面':actual,'球网':nets(Part,compare),
            '说明':'草坪外缘与场线参考 2025 年航拍。以 2026 年运动会照片的可见明暗带推估铺向，等间距布置，边缘裁切。两期的颜色不同。规格和位置为建模估计。网绳点数按三维坐标取至 0.01 mm 比较，未作比赛场地认证。'}
