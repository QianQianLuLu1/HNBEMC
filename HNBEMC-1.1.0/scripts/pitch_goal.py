"""Goal frames with mitred elbows and sagging nets on the Donghu field."""
from math import pi,tau,sin,cos
from kit import Vector,geo,beam,matref,collection,bpy
from pitch_surface import LINE,SOD
MARK='#F6F5E8'

def tube(path,r,axis,sides=16,material=MARK):
    # At a mitre both runs use the very same ellipse. Moving the junction
    # alters the two adjoining tubes together without an internal cap.
    p=list(map(Vector,path))
    tangent=[(b-a).normalized()for a,b in zip(p,p[1:])]
    verts=[];faces=[]
    u=Vector(axis).normalized()
    for i,q in enumerate(p):
        before=tangent[max(0,i-1)];after=tangent[min(i,len(tangent)-1)]
        t=(before+after).normalized()
        v=t.cross(u)/t.dot(before)
        for j in range(sides):
            phi=j*tau/sides
            verts.append(q+r*(cos(phi)*u+sin(phi)*v))
            if i:
                a=(i-1)*sides+j;b=(i-1)*sides+(j+1)%sides
                faces.append((a,b,b+sides,a+sides))
    n=len(faces)
    faces.extend((tuple(reversed(range(sides))),tuple(range(len(verts)-sides,len(verts)))))
    geo(verts,faces,material,n)

def goal(x,y,side,mobile):
    w,h,r,reach,deep,n,m,label=((2.49,2.104,.045,.595,1.191,34,14,'训练门'+('东'if side==1 else'西'))
        if mobile else (3.66,2.544,.059,.75,1.917,50,18,('北门' if side==1 else'南门')))
    u,v=((0,1,0),(side,0,0)) if mobile else ((1,0,0),(0,side,0))
    origin=Vector((x,y,0))
    def point(a,d,z):return origin+Vector(u)*a+Vector(v)*d+Vector((0,0,z))
    foot=SOD if mobile else LINE
    tube([point(a,0,z)for a,z in ((-w,foot),(-w,h),(w,h),(w,foot))],r,v,20)
    br=.028 if mobile else .035
    low=SOD+br
    for s in (-1,1):
        tube([point(s*w,d,z)for d,z in ((r,h),(reach,h),(deep,low),(r,low+foot-SOD+.001))],br,u,12)
    for d,z,radius in ((deep,low,br),(reach,h,br*.764)):
        beam(point(-w+br,d,z),point(w-br,d,z),radius,MARK,12)
    # Longitudinal, transverse and side cords all pass through shared
    # knot positions. Sag vanishes at the end uprights and at the base.
    name='球网｜'+label
    data=bpy.data.curves.new('网绳_'+label,'CURVE')
    data.dimensions='3D';data.bevel_depth=.00262;data.bevel_resolution=0
    data.resolution_u=1;data.use_fill_caps=True
    data.materials.append(matref('net'))
    def cord(seq):
        path=[(*tuple(p-origin),1.)for p in seq]
        spline=data.splines.new('POLY')
        spline.points.add(len(path)-1)
        spline.points.foreach_set('co',[v for p in path for v in p])
    def knot(i,j):
        t=i/n;f=j/m
        sag=sin(pi*t)
        d=deep+(reach-deep)*f+.129*sag*sin(pi*f)
        z=low+(h-low)*f-.107*sag*f
        return point(w*(2*t-1),d,z)
    top=5 if mobile else 6
    def lid(i,j):
        t=j/top
        return point(w*(2*i/n-1),r+(reach-r)*t,h-.107*sin(pi*i/n)*t)
    for i in range(1,n):
        cord([lid(i,j)for j in range(top)]+[knot(i,j)for j in range(m,-1,-1)])
    for j in range(1,top):cord(lid(i,j)for i in range(n+1))
    for j in range(1,m):cord(knot(i,j)for i in range(n+1))
    for i in (0,n):
        def flank(k,j):
            # Use the identical boundary node at each change of plane.
            if k==top:return knot(i,j)
            if j==m:return lid(i,k)
            return point(-w if i==0 else w,r,low+(h-low)*j/m).lerp(knot(i,j),k/top)
        for j in range(1,m):cord(flank(k,j)for k in range(top+1))
        for k in range(1,top):cord(flank(k,j)for j in range(m+1))
    ob=bpy.data.objects.new(name,data);ob.location=origin
    collection('运动场').objects.link(ob)
    ob['依据']='track.jpg、50_b。网格节距、支架和松弛量依常用形式估绘。'
    ob['网绳规格_m']=[.00524,2*w/n,(h-low)/m]
    ob['门柱轴距_m']=2*w
    ob['球网挂点排数']=[n+1,m+1]
    return ob
