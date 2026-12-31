"""Continuous walls, soffits and roofs for three buildings with stepped plans.

Plans here are simple counterclockwise rings. At each change in plan there
are only disjoint notches. Reject disconnected, crossing or nested interfaces
instead of silently extrapolating to a different building type.
"""
import math
import numpy as np
from kit import B
from structural_seams import closed_fan,volume
from surface_mesh import tessellate


def area(ring):
    return .5*sum(x*v-y*u for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1]))


def shell(layers, reference=0):
    """Each input is (outline, z0, z1, facade finish), in ascending order."""
    layers=[([tuple(p) for p in plan],z0,z1,m) for plan,z0,z1,m in layers]
    assert not B.verts and all(b[1]==a[2] for a,b in zip(layers,layers[1:]))
    assert all(area(pts)>0 and hi>lo for pts,lo,hi,m in layers)
    points=sorted({p for pts,lo,hi,m in layers for p in pts})

    def split(a,b):
        # Insert the same junctions at both ends of a wall. No rounding of XY.
        x,y=a
        dx,dy=b[0]-x,b[1]-y
        length=math.hypot(dx,dy)
        assert length>1.e-5
        q=[]
        for p in points:
            u,v=p[0]-x,p[1]-y
            t=(u*dx+v*dy)/length
            if 0<t<length and p!=a and p!=b and abs(u*dy-v*dx)<1.e-8*length:
                q.append((t,p))
        return [a]+[p for _,p in sorted(q)]

    verts={}
    faces=[]
    materials=[]
    def vertex(p,h):
        return verts.setdefault((*p,h),len(verts))
    def add(ids,m):
        faces.append(tuple(ids))
        materials.append(m)

    # Preserve the paired footprint rings used by the archive read-back.
    ring,bot,top,_=layers[reference]
    for z in (bot,top):
        for p in ring:vertex(p,z)
    pending={}
    for ring,lo,hi,mat in layers:
        chain=[p for a,b in zip(ring,ring[1:]+ring[:1]) for p in split(a,b)]
        for a,b in zip(chain,chain[1:]+chain[:1]):
            add([vertex(a,lo),vertex(b,lo),vertex(b,hi),vertex(a,hi)],mat)
            # Equal, oppositely directed edges are internal to the shell.
            for z,x,y in ((lo,b,a),(hi,a,b)):
                e=pending.setdefault(z,{})
                if (y,x) in e:del e[y,x]
                else:
                    assert (x,y) not in e
                    e[x,y]=mat

    ledges=0
    for z,edges in sorted(pending.items()):
        edges_out={a:b for a,b in edges}
        assert len(edges)==len(edges_out) and set(edges_out)==set(edges_out.values())
        while edges_out:
            a=start=next(iter(edges_out))
            boundary=[]
            while True:
                boundary.append(a)
                a=edges_out.pop(a)
                if a==start:break
            upward=area(boundary)>0
            # Horizontal reveal takes the finish of the solid immediately
            # below (sill) or above (soffit) the exposed patch.
            material=next(m for _,lo,hi,m in layers if z==(hi if upward else lo))
            if z not in (layers[0][1],layers[-1][2]):ledges+=1
            xy,tri,_=tessellate([boundary if upward else boundary[::-1]])
            assert set(xy)==set(boundary)
            for t in tri:
                add([vertex(xy[i],z) for i in (t if upward else t[::-1])],material)
    assert closed_fan(faces),B.name
    expected=sum(area(pts)*(hi-lo) for pts,lo,hi,_ in layers)
    actual=volume(faces,np.array(list(verts)))
    assert abs(actual-expected)<1.e-10*max(expected,1.),(B.name,expected,actual)
    B.verts.extend(verts)
    B.faces.extend(faces)
    B.indices.extend(B.mats.setdefault(m,len(B.mats)) for m in materials)
    B.props.update({'阶梯壳体过渡面组':ledges,'阶梯壳体分段':len(layers),
                    '阶梯壳体理论体积_m3':expected,'阶梯壳体计算体积_m3':actual,
                    '阶梯壳体顶点':len(verts),'阶梯壳体面':len(faces)})


def read_back(scene):
    """Audit the shell itself using Blender's stored vertices and triangles."""
    details={}
    for ob in scene.objects:
        if '阶梯壳体顶点' not in ob:continue
        mesh=ob.data
        n,k=int(ob['阶梯壳体顶点']),int(ob['阶梯壳体面'])
        pts=np.array([tuple(mesh.vertices[i].co) for i in range(n)],dtype=np.float64)
        faces=[tuple(mesh.polygons[i].vertices) for i in range(k)]
        assert closed_fan(faces) and {i for q in faces for i in q}==set(range(n)),ob.name
        mesh.calc_loop_triangles()
        nt=sum(len(f)-2 for f in faces)
        triangles=[tuple(mesh.loop_triangles[i].vertices) for i in range(nt)]
        assert closed_fan(triangles),ob.name
        actual=volume(triangles,pts)*ob.matrix_world.to_3x3().determinant()
        expected=ob['阶梯壳体理论体积_m3']
        delta=abs(actual/expected-1)*1.e6
        assert delta<5.,(ob.name,delta)
        details[ob.name]={'顶点':n,'面':k,'渲染三角形':nt,'闭合单环':True,
                          '分段':ob['阶梯壳体分段'],'过渡面组':ob['阶梯壳体过渡面组'],
                          '分层面积乘高之和_m3':round(expected,6),'存档有向体积_m3':round(actual,6),
                          '相对差_ppm':round(delta,6)}
    assert len(details)==(0 if scene['构建阶段']=='white' else 3)
    return details
