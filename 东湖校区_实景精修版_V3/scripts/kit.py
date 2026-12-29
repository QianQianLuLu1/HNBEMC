"""Campus construction kit. One editable mesh per logical element, local origin."""
import bpy, math, os
from math import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MAT={}
def linear(color):
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in bytes.fromhex(color.lstrip('#')))+(1.,)
def addmat(name,hexcolor,rough=.6,metal=0):
    if name in MAT:return MAT[name]
    m=bpy.data.materials.new('MAT_'+name)
    m.use_nodes=True
    m.diffuse_color=linear(hexcolor)
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=m.diffuse_color
    sh.inputs['Roughness'].default_value=rough
    sh.inputs['Metallic'].default_value=metal
    MAT[name]=m
    return m
def matref(m):
    if isinstance(m,bpy.types.Material):return m
    if m not in MAT:
        if m.startswith('#'):return addmat(m,m)
        raise ValueError('Unknown material '+m)
    return MAT[m]
def collection(name):
    if name in bpy.data.collections:return bpy.data.collections[name]
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col);return col
class Batch:
    def __init__(self):
        self.verts=[];self.faces=[];self.indices=[];self.mats={};self.smooth=[]
        self.col='建筑';self.name='校园';self.props={}
B=Batch()
def flush():
    if not B.verts:return
    m=bpy.data.meshes.new('ME_'+B.name)
    m.from_pydata(B.verts,[],B.faces)
    for ma in B.mats:m.materials.append(matref(ma))
    m.polygons.foreach_set('material_index',B.indices)
    if B.smooth:
        for i in B.smooth:m.polygons[i].use_smooth=True
    m.update()
    ob=bpy.data.objects.new('SM_'+B.name,m);collection(B.col).objects.link(ob)
    for k,v in B.props.items():ob[k]=v
    mn,ma=ob.bound_box[0],ob.bound_box[6]
    origin=Vector(((mn[0]+ma[0])/2,(mn[1]+ma[1])/2,mn[2]))
    from mathutils import Matrix
    m.transform(Matrix.Translation(-origin));ob.location=origin
    B.verts=[];B.faces=[];B.indices=[];B.mats={};B.smooth=[]
    return ob
def group(name,collection='建筑',props=None):
    flush()
    B.name=str(name);B.col=collection;B.props=props or {}
def geo(v,f,mat,smooth=0):
    start=len(B.verts)
    if smooth:B.smooth.extend(range(len(B.faces),len(B.faces)+smooth))
    B.verts.extend(v);B.faces.extend(tuple(start+i for i in p) for p in f)
    B.indices.extend([B.mats.setdefault(mat,len(B.mats))]*len(f))
def face(verts,mat):
    geo(verts,[tuple(range(len(verts)))],mat)
quads=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(x,y,z,sx,sy,sz,mat,rot=0):
    a,b,d=abs(sx)/2,abs(sy)/2,abs(sz)/2
    co,si=cos(rot),sin(rot)
    pts=[(x+u*co-v*si,y+u*si+v*co) for u,v in [(-a,-b),(a,-b),(a,b),(-a,b)]]
    geo([(u,v,k) for k in (z-d,z+d) for u,v in pts],quads,mat)
def cyl(x,y,z,r,h,mat,n=16,r2=None):
    n=int(n)
    if r2 is None:r2=r
    v=[(x+rad*cos(i*tau/n),y+rad*sin(i*tau/n),k) for k,rad in [(z-h/2,r),(z+h/2,r2)] for i in range(n)]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))]
    geo(v,f,mat,n)
def sphere(x,y,z,rx,ry,rz,mat,n=12):
    j=max(3,int(n)//2)
    v=[(x+rx*sin(a*pi/j)*cos(i*tau/n),y+ry*sin(a*pi/j)*sin(i*tau/n),z-rz*cos(a*pi/j)) for a in range(1,j) for i in range(n)]
    lo=len(v);v.extend([(x,y,z-rz),(x,y,z+rz)])
    f=[(i,(i+1)%n+a*n,(i+1)%n+(a+1)*n,i+n) for a in range(j-2) for i in range(a*n,(a+1)*n)]
    for i in range(n):f.extend([(lo,(i+1)%n,i),(lo+1,lo-n+i,lo-n+(i+1)%n)])
    geo(v,f,mat,len(f))
def vectors(a,b):
    a,b=Vector(a),Vector(b);d=(b-a).normalized()
    u=Vector((-d.y,d.x,0)).normalized() if abs(d.z)<.99999 else Vector((1,0,0))
    return a,b,u,d.cross(u)
def beam(a,b,r,mat,n=8):
    a,b,u,v=vectors(a,b)
    vs=[tuple(p+u*(r*cos(i*tau/n))+v*(r*sin(i*tau/n))) for p in (a,b) for i in range(n)]
    geo(vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))],mat,n)
def bar(a,b,w,h,mat):
    a,b,u,v=vectors(a,b)
    geo([tuple(p+u*(i*w/2)+v*(j*h/2)) for p in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],quads,mat)
def slab(points,z0,z1,mat,holes=()):
    rings=[];pts=[];edges=[]
    for j,p in enumerate([points,*holes]):
        r=list(p)
        if len(r)>2 and r[0]==r[-1]:r.pop()
        if len(r)<3:continue
        if (sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(r,r[1:]+r[:1]))<0) != (j>0):r.reverse()
        i=len(pts);edges.extend((k,i+(k-i+1)%len(r)) for k in range(i,i+len(r)))
        pts.extend(r);rings.append([Vector((x,y,0)) for x,y in r])
    if not pts:return
    n=len(pts);faces=[]
    for a,b,c in tessellate_polygon(rings):
        x,y=pts[a];u,v=pts[b];p,q=pts[c]
        if (u-x)*(q-y)<(v-y)*(p-x):b,c=c,b
        faces.append((a+n,b+n,c+n))
        if z0!=z1:faces.append((c,b,a))
    if z0!=z1:faces.extend((a,b,b+n,a+n) for a,b in edges)
    geo([(x,y,z) for z in (z0,z1) for x,y in pts],faces,mat)
font=None
def label(text,x,y,z,height,mat,angle=0,depth=.035):
    global font
    if not font:
        for path in ('C:/Windows/Fonts/simhei.ttf','C:/Windows/Fonts/msyh.ttc','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'):
            if os.path.isfile(path):
                font=bpy.data.fonts.load(path);font.pack();break
    f=bpy.data.curves.new('CN_'+text,'FONT');f.body=text
    if font:f.font=font
    f.align_x='CENTER';f.align_y='CENTER';f.size=height*1.12;f.extrude=depth;f.resolution_u=4
    f.materials.append(matref(mat))
    obj=bpy.data.objects.new('TXT_'+text,f);collection(B.col).objects.link(obj)
    obj.location=(x,y,z);obj.rotation_euler=(pi/2,0,angle)
    return obj
