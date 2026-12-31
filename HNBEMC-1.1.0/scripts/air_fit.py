"""Constrained placement on existing façade faces. Inputs in metres.

The x axis follows the wall, d is outward, z is up. A support face must
be rectangular, face outwards and belong to a solid wall or apron. A pair
of contiguous coplanar rectangles can jointly carry the two back plates.
Search each allowed displacement rectangle after expanding obstructing
triangle bounds by the whole unit. Try compact shells only when helpful.
All positions are reconstructions, not observations of installed equipment.
"""
import numpy as np
from itertools import product
MATS=set(('eastResidenceRed campusPeach guangMosaic #A34534 peachTile roseBrick brick oldVermilion trainingTile '
    'eastResidenceWhite #C79A89 porcelain xinFaience oldRender #CF8C69 paleWall residenceBase #B44233 cream granite apartmentPlinth').split())
STOCK=(.407,.465,.304,.25,.317,.062)
X=.009;Z=.009

def solution(lo,hi,rects):
    if np.any(hi<lo):return
    # Sweep in increasing squared distance. At fixed x take the nearest
    # endpoint not in any blocked interval, including the zero projection.
    a=np.clip([0.,0.],lo,hi)
    if not len(rects):return a
    l,b,r,t=rects.T
    use=(r>lo[0])&(l<hi[0])&(t>lo[1])&(b<hi[1])
    l,b,r,t=rects[use].T
    x=np.unique(np.clip(np.r_[l,r,a[0]],lo[0],hi[0]))
    loss=float('inf');p=None
    for u in x[np.argsort(abs(x))]:
        if u*u>=loss:break
        hit=(u>l)&(u<r)
        if not np.any(hit&(a[1]>b)&(a[1]<t)):
            z=a[1]
        else:
            y=np.unique(np.clip(np.r_[b[hit],t[hit]],lo[1],hi[1]))
            y=y[~((y>b[hit,None])&(y<t[hit,None])).any(0)]
            if not len(y):continue
            z=y[np.argmin(abs(y))]
        err=u*u+z*z
        if err<loss:
            loss=err;p=np.array([u,z])
    return p
def depth_projection(t,mn,mx,d,end):
    # Only triangles crossing a clipping plane need new bounds.
    ok=(mx[:,1]>d+.00021)&(mn[:,1]<end)
    pts=t[ok]
    uv=mn[ok][:,[0,2]];wx=mx[ok][:,[0,2]]
    cut=((mn[ok,1]<d-.00015)|(mx[ok,1]>end))&((wx-uv).max(1)>.07)
    p=pts[cut]
    if len(p):
        r=np.roll(p,-1,axis=1)-p
        v=np.where(((p[:,:,1]>=d)&(p[:,:,1]<=end))[:,:,None],p,np.nan)
        parts=[v]
        for b in (d,end):
            a=(b-p[:,:,1])/np.where(r[:,:,1]!=0,r[:,:,1],1.)
            q=p+a[:,:,None]*r
            parts.append(np.where(((a<=1)&(a>=0)&(r[:,:,1]!=0))[:,:,None],q,np.nan))
        p=np.concatenate(parts,axis=1)[:,:,[0,2]]
        uv[cut]=np.nanmin(p,axis=1);wx[cut]=np.nanmax(p,axis=1)
    return uv,wx
def solve(t,l,s,n,prev,sc=1.,limit=1.91):
    W,DH,ZB,ZT,PX,PZ=np.array(STOCK)*sc
    mn=t.min(1);mx=t.max(1);size=mx-mn
    e=(n-1)*.653
    face=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,1])
    ok=(size[:,1]<.00021)&(size[:,0]>2*PX)&(size[:,2]>ZB+PZ+e)&(face[:,1]<-.1)&(mn[:,1]>=-.22)&(mx[:,1]<=1.7)
    supports={}
    for i in np.flatnonzero(ok):
        if l[i][4:]not in MATS:continue
        supports.setdefault(int(s[i]),[]).append(i)
    for ix,v in tuple(supports.items()):
        a=mn[v].min(0);b=mx[v].max(0)
        for j,other in tuple(supports.items()):
            if j<=ix or l[v[0]]!=l[other[0]]:continue
            if np.max(np.abs(np.array([a[2],b[2]])-[mn[other,2].min(),mx[other,2].max()]))>.00007:continue
            x=mn[other].min(0)
            if abs(b[0]-x[0])<.00006 and abs(b[1]-x[1])<.00006:
                supports[-ix-1]=v+other
            elif abs(mx[other,0].max()-a[0])<.00006 and abs(b[1]-x[1])<.00006:
                supports[-ix-1]=other+v
    best=99.;out=None
    for ix,v in supports.items():
        a=mn[v].min(0);b=mx[v].max(0)
        d=round(float(a[1]+b[1])/2,4)
        if d*d>best:continue
        if abs(face[v,1].sum()/2+(b[0]-a[0])*(b[2]-a[2]))>.001:continue
        lo=np.maximum(a[[0,2]]+[PX+.008,ZB+.008],-limit)
        hi=np.minimum(b[[0,2]]-[PX+.008,PZ+e+.008],limit)
        if np.any(hi<lo):continue
        uv,wx=depth_projection(t,mn,mx,d,d+DH+.012)
        rects=np.hstack([uv-[W+X,ZT+Z+e],wx+[W+X,ZB+Z]])
        if len(prev):
            prior=[[* (v.min(0)[[0,2]]-[W+.03,ZT+e+.036]),*(v.max(0)[[0,2]]+[W+.03,ZB+.036])]for v in prev if v[:,1].max()>d-.03 and v[:,1].min()<d+DH+.03]
            if prior:rects=np.vstack([rects,prior])
        b=solution(lo,hi,rects)
        if b is None:continue
        err=float(b@b+d*d)
        if err<best:
            best=err;out=([round(float(b[0]),5),d,round(float(b[1]),5)],str(l[v[0]][4:]),round(err**.5,4),sc)
    return out


def locations(host,requests):
    """Evaluate against the Blender mesh before final surface finishes."""
    from mesh_health import array
    me=host.data
    me.calc_loop_triangles()
    tri=array(me.loop_triangles,'vertices',np.int32,3)
    v=array(me.vertices,'co',np.float32,3).astype(float)+np.asarray(host.location)
    mat=array(me.loop_triangles,'material_index')
    faces=array(me.loop_triangles,'polygon_index')
    names=np.array([ma.name for ma in me.materials])
    pts=v[tri]
    mn=pts.min(1)
    mx=pts.max(1)
    prior=[]
    for i,(base,a,n,j) in enumerate(requests,1):
        if j:continue
        c=np.asarray(base)
        f,g=np.cos(a),np.sin(a)
        m=np.array([[f,g,0.],[g,-f,0.],[0.,0.,1.]])
        ok=((mn<c+[3.1,3.1,2.0])&(mx>c-[3.1,3.1,2.0])).all(1)
        t=(pts[ok]-c)@m
        prev=[(p-c)@m for centre,p in prior if np.linalg.norm(c-centre)<5.9]
        options=[]
        for scale in (1.,.91,.86,.81):
            result=solve(t,names[mat[ok]],faces[ok],n,prev,scale)
            if result:options.append(result)
            if result and result[2]<.30:break
        if not options:raise ValueError((host.name,i,'无可用支承面'))
        # Penalise a 10% size change as much as a 26.2 cm displacement.
        delta,surface,_,scale=min(options,key=lambda r:r[2]+(1-r[3])*2.62)
        centre=c+m@delta
        w,d,z0,z1,_,_=np.array(STOCK)*scale
        points=np.array(list(product([-w,w],[0.,d],[-z0,z1+.653*(n-1)])))
        prior.append((centre,points@m.T+centre))
        for level in range(n):
            yield (i+level,centre+np.array([0.,0.,.653*level]),a,scale,surface,delta,n,level)
