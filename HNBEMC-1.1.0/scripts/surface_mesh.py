"""Polygon caps with holes. CDT on large and pierced slabs keeps collinear sites.
Only a complete closed loop can cut a face. Work in local metres to retain the
small chamfers in the two grates. Imported building ring order stays unchanged.
"""
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon
from math import dist

def tessellate(rings):
    xy=[]; outline=[]
    for ring in rings:
        start=len(xy);end=start+len(ring)
        xy.extend(ring)
        outline.extend((i,i+1 if i+1<end else start) for i in range(start,end))
    def cross(a,b,c):
        x,y=xy[a];u,v=xy[b];p,q=xy[c]
        return (u-x)*(q-y)-(v-y)*(p-x)
    if len(rings)==1 and len(xy)<=48:
        tri=tessellate_polygon([[Vector((x,y,0)) for x,y in xy]])
        # Flipping just one triangle can cover a neighbouring triangle twice.
        # If the ear directions disagree (e.g. at the narrow fan of paving by
        # the east gate), recompute the entire cap in local coordinates.
        def clean_ear(t):
            twice=cross(*t)
            if twice<=1.e-9:return False
            # A nearly collinear turn on a long footprint edge can leave
            # a hairline ear. Keep its survey vertex and change diagonals.
            longest=max(dist(xy[t[k]],xy[t[k-1]])for k in range(3))
            return longest<1. or twice>=longest*.0021
        if len(tri)==len(xy)-2 and all(clean_ear(t) for t in tri):
            return xy,tri,outline
    # Count ring crossings along the dual graph, starting outside the convex
    # hull. Avoid testing the centroid of every triangle against every hole.
    cx,cy=xy[0]
    out,ed,faces,vi,ei,_=delaunay_2d_cdt(
       [Vector((x-cx,y-cy)) for x,y in xy],outline,[],0,1e-6,True)
    key=lambda a,b:(a,b) if a<b else (b,a)
    constrained={key(*e) for e,src in zip(ed,ei) if len(src)%2}
    indexed=[]
    for p,src in zip(out,vi):
        if src:indexed.append(src[0])
        else:indexed.append(len(xy));xy.append((p.x+cx,p.y+cy))
    if not faces:return [],[],[]
    neighbours=defaultdict(list)
    owner={}
    for f,face in enumerate(faces):
        for a,b in zip(face,face[1:]+face[:1]):
            k=key(a,b)
            if k in owner:
                g=owner.pop(k)
                neighbours[f].append((g,k in constrained))
                neighbours[g].append((f,k in constrained))
            else:owner[k]=f
    q=deque((f,k in constrained) for k,f in owner.items())
    used={};tri=[];boundary={}
    while q:
        f,interior=q.popleft()
        if f in used:continue
        used[f]=interior
        for g,switch in neighbours[f]:
            if g not in used:q.append((g,interior!=switch))
        if not interior:continue
        a,b,c=(indexed[i] for i in faces[f])
        size=cross(a,b,c)
        if abs(size)<1e-11:continue
        if size<0:b,c=c,b
        tri.append((a,b,c))
        for p,r in ((a,b),(b,c),(c,a)):
            k=key(p,r)
            if k in boundary:del boundary[k]
            else:boundary[k]=(p,r)
    expected=sum(xy[a][0]*xy[b][1]-xy[b][0]*xy[a][1] for a,b in outline)
    actual=sum(cross(*t) for t in tri)
    if abs(actual-expected)>max(.001,abs(expected)*.00002):
        raise ValueError(('约束三角网面积偏差',expected*.5,actual*.5,xy[:3],len(xy)))
    valid={v for t in tri for v in t}
    idx={i:j for j,i in enumerate(sorted(valid))}
    return ([xy[i] for i in idx],[(idx[a],idx[b],idx[c]) for a,b,c in tri],
            [(idx[a],idx[b]) for a,b in boundary.values()])

def extrude(points,z0,z1,holes):
    rings=[]
    for j,p in enumerate((points,*holes)):
        r=[]
        for q in p:
            x,y=q
            if not r or dist(r[-1],(x,y))>1e-6:r.append((x,y))
        if len(r)>1 and dist(r[0],r[-1])<=1e-6:r.pop()
        if len(r)<3:
            if j==0:return [],[]
            continue
        if (sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(r,r[1:]+r[:1]))<0)!=(j>0):r.reverse()
        rings.append(r)
    xy,cap,edges=tessellate(rings)
    n=len(xy)
    if z0==z1:return [(x,y,z0) for x,y in xy],cap
    faces=[]
    for a,b,c in cap:faces.extend(((a+n,b+n,c+n),(c,b,a)))
    faces.extend((a,b,b+n,a+n) for a,b in edges)
    if z0>z1:faces=[q[::-1] for q in faces]
    return [(x,y,z) for z in (z0,z1) for x,y in xy],faces

def clean_batch(batch,me):
    """Cull stacked same-direction faces in the faulty repeating assemblies.
    Keep all opposing contact faces for separately editable closed parts.
    """
    import numpy as np
    from mesh_health import array,coincidence
    area=array(me.polygons,'area',np.float32)
    drop=set(np.flatnonzero(area<=0).tolist())
    if batch.name.startswith(('田径场｜内道','致广楼｜双环','环湖公园｜步行道','西看台｜','东门｜方树池','时新楼候选｜折板')):
        xyz=array(me.vertices,'co',np.float32,3)
        loops=array(me.loops,'vertex_index')
        start=array(me.polygons,'loop_start')
        sizes=array(me.polygons,'loop_total')
        n=array(me.polygons,'normal',np.float32,3)
        idx=array(me.polygons,'material_index')
        for typ,i,j in coincidence(xyz,loops,start,sizes,n,idx):
            if typ=='同向同材':drop.add(j)
    if not drop:return
    keep=[i for i in range(len(batch.faces)) if i not in drop]
    ids=sorted({v for i in keep for v in batch.faces[i]})
    remap={v:j for j,v in enumerate(ids)}
    smooth=set(batch.smooth)
    batch.verts=[batch.verts[i] for i in ids]
    batch.faces=[tuple(remap[v] for v in batch.faces[i]) for i in keep]
    batch.indices=[batch.indices[i] for i in keep]
    batch.smooth=[j for j,i in enumerate(keep) if i in smooth]
    me.clear_geometry()
    me.from_pydata(batch.verts,[],batch.faces)
    me.polygons.foreach_set('material_index',batch.indices)
    for i in batch.smooth:me.polygons[i].use_smooth=True
    me.update()
    me['构建时移除的重合或退化面']=len(drop)
