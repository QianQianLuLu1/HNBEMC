"""Condition only the very long, thin triangles in the roadway surfaces.

Work on a one-millimetre integer lattice. For an interior site, use a
star-shaped Delaunay cavity and check every signed area with Python integers.
Only a whole undivided patch can be replaced. At constrained edges, insert
the same nearly collinear vertex for both layers. Survey data are untouched.
"""
import numpy as np
import shapely as sh
from collections import defaultdict
from math import dist,hypot
from paving_joints import fix

def cross(a,b,p):
    return (a[0]-p[0])*(b[1]-p[1])-(b[0]-p[0])*(a[1]-p[1])
def incircle(p,t):
    (x,y),(u,v),(a,b)=[(i-p[0],j-p[1])for i,j in t]
    return ((x*x+y*y)*(u*b-v*a)+(u*u+v*v)*(a*y-b*x)+(a*a+b*b)*(x*v-y*u))>0
def bridges(t):
    a,b,c=t
    return [(a,b),(b,c),(c,a)]
def assess(t):
    a,b,c=t
    twice=cross(a,b,c)
    assert twice>0,t
    d=max(dist(i,j)for i,j in bridges(t))
    h=twice/d
    return (d/h if h>=2.05 else max(d/h,1000000/h)),twice,h
def improve(m,target=800,iterations=4):
    # Interior lattice sites only. Never modify a constrained pavement edge.
    neighbor={}
    faces={};info={}
    seq=0
    def add(x):
        nonlocal seq
        for edge in bridges(x):
            assert edge not in neighbor,edge
            neighbor[edge]=seq
        faces[seq]=x;info[seq]=assess(x);seq+=1
    if len(m)==0:return m
    for raw in m.tolist():
        a,b,c=map(tuple,raw)
        add((a,b,c)if cross(a,b,c)>0 else(a,c,b))
    def recommend(i,p):
        cavity=set([i]);todo=[i]
        while todo:
            j=todo.pop()
            for a,b in bridges(faces[j]):
                k=neighbor.get((b,a))
                if k in cavity:continue
                if k is None:
                    if cross(a,b,p)<=0:return
                    continue
                if cross(a,b,p)<=0 or incircle(p,faces[k]):
                    if len(cavity)>96:return
                    todo.append(k);cavity.add(k)
        fringe=[(a,b) for j in sorted(cavity) for a,b in bridges(faces[j]) if neighbor.get((b,a))not in cavity]
        if len(fringe)!=len(cavity)+2 or len(set(a for a,b in fringe))!=len(fringe):return
        if any(cross(a,b,p)<=0 for a,b in fringe):return
        patch=[(a,b,p)for a,b in fringe]
        vals=[assess(t) for t in patch]
        if min(v[2] for v in vals)<2.05:return
        if sum(v[1] for v in vals)!=sum(info[j][1]for j in cavity):return
        before=max(info[j][0] for j in cavity)
        after=max(v[0] for v in vals)
        if after>=before*.95:return
        # A few new triangular faces are acceptable if each contributes
        # material support for the original ill-conditioned patch.
        risk=sum(max(0,v[0]-target)**2 for v in vals)
        old=sum(max(0,info[j][0]-target)**2 for j in cavity)
        if risk>=old:return
        return (risk-old,after,sum(v[0]for v in vals)),cavity,patch
    for step in range(iterations):
        n=0
        for i in sorted([j for j in faces if info[j][0]>target],key=lambda j:-info[j][0]):
            if i not in faces:continue
            a,b=min(bridges(faces[i]),key=lambda ab:dist(*ab))
            c=next(x for x in faces[i] if x not in (a,b))
            dx,dy=b[0]-a[0],b[1]-a[1]
            h=hypot(dx,dy)
            trials=[]
            def guess(x,y):
                p=(round(x),round(y))
                v=recommend(i,p)
                if v:trials.append(v)
            for d in (max(8.,h),24.,72.,180.,520.,1400.,4800.):
                guess((a[0]+b[0])*.5-d*dy/h,(a[1]+b[1])*.5+d*dx/h)
            for f in (.15,.33,.5):
                guess((a[0]+b[0])*.5*(1-f)+f*c[0],(a[1]+b[1])*.5*(1-f)+f*c[1])
            if not trials:continue
            cost,cavity,patch=min(trials,key=lambda x:x[0])
            for j in cavity:
                for edge in bridges(faces[j]):del neighbor[edge]
                del faces[j];del info[j]
            for t in patch:add(t)
            n+=1
        if not n:break
    return np.asarray(list(faces.values()))

def triangles(geom):
    q=sh.get_coordinates(sh.constrained_delaunay_triangles(geom)).reshape(-1,4,2)[:,:3]
    return np.rint(q*1000).astype(np.int64)

def measure(t):
    edges=np.roll(t,-1,axis=1)-t
    twice=abs(edges[:,0,0]*edges[:,1,1]-edges[:,0,1]*edges[:,1,0])
    lengths=np.linalg.norm(edges,axis=-1)
    longest=lengths.max(axis=1)
    return twice/longest,longest**2/twice,lengths

def vertices(loop):
    return list(map(tuple,np.rint(np.asarray(loop.coords)[:-1]*1000).astype('int64').tolist()))

def refined(rings,meshes,target=1000,width=900.,precision=.012):
    sides=defaultdict(list)
    goals=[]
    for k,areas in rings.items():
        for area in areas:
            for loop in [area.exterior,*area.interiors]:
                xy=vertices(loop)
                for i,a in enumerate(xy):
                    b=xy[i-1]
                    if dist(a,b)>750:sides[tuple(sorted((a,b)))].append(k)
        t=meshes[k]
        h,ratio,edges=measure(t)
        for j in np.flatnonzero((ratio>target)|(h<2.05)):
            a,b,c=np.roll(t[j],-int(np.argmin(edges[j])),axis=0)
            goals.append((float(ratio[j]),k,(a+b)*.5,t[j].mean(0),float(max(edges[j])),float(h[j])))
    segs=sorted(sides)
    if not goals:return rings,0
    a,b=np.array(segs).transpose((1,0,2))
    vec=b-a
    L=np.linalg.norm(vec,axis=1)
    D=vec/L[:,None]
    out=defaultdict(list)
    def choose(j,x):
        t=segs[j]
        length=L[j]
        rad=min(width,length*.3)
        candidates=np.arange(max(80.,x-rad),min(length-80.,x+rad),.75)
        if not len(candidates):return False
        loc=np.rint(candidates[:,None]*D[j]).astype(np.int64)
        diff=np.abs(loc[:,0]*vec[j,1]-loc[:,1]*vec[j,0])/length
        valid=diff<=precision
        if not valid.any():return False
        W=np.abs(candidates-x)/rad+2.*diff/precision
        idx=np.argmin(np.where(valid,W,np.inf))
        if any(abs(candidates[idx]-n)<min(460.,length*.15) for n,p in out[t]):return True
        out[t].append((float(candidates[idx]),tuple((a[j]+loc[idx]).tolist())))
        return True
    for loss,k,near,ctr,l,h in sorted(goals,key=lambda e:-e[0]):
        if k=='apron':continue
        for q in (near,ctr):
            u=q-a
            x=np.einsum('ij,ij->i',u,D)
            gap=np.abs(u[:,0]*D[:,1]-u[:,1]*D[:,0])
            ok=(x>50)&(x<L-50)&(gap<min(l*.36,2400))
            allowed=sorted([i for i in np.flatnonzero(ok) if k in sides[segs[i]] and 'apron' not in sides[segs[i]]],key=lambda i:gap[i])
            done=False
            for j in allowed[:2]:
                if choose(j,x[j]):done=True
            if done:break
    def run(loop):
        old=vertices(loop)
        path=[]
        for i,p in enumerate(old):
            z=old[i-1];t=tuple(sorted((p,z)))
            if t in out:path+=[p for _,p in sorted(out[t],reverse=(z>p))]
            path.append(p)
        return np.array(path)/1000
    changed={k:np.array([sh.Polygon(run(p.exterior),[run(l)for l in p.interiors]) for p in v]) for k,v in rings.items()}
    return changed,sum(map(len,out.values()))

def status(surfaces):
    t=np.concatenate(list(surfaces.values()))
    h,ratio,_=measure(t)
    assert h.min()>0
    return {'三角数':len(t),'最短高_mm':round(float(h.min()),7),
            '最短高不足2mm':int((h<2).sum()),
            '超过1000比1':int((ratio>1000).sum()),'最大长高比':round(float(ratio.max()),5)}


def full(regions):
    parts=np.concatenate(list(regions.values()))
    assert sh.is_valid(parts).all() and sh.coverage_is_valid(parts)
    return sh.set_precision(sh.coverage_union_all(parts),0.)


def condition(rings,stage,exclusions):
    pre={k:triangles(v) for k,v in rings.items()}
    baseline=status(pre)
    original=full(rings)
    current,edits=fix(rings,stage=='Final')
    checks=[baseline]
    knots=0
    for step in range(12):
        # Never remove or cross a break in the Zhixin ramp.
        initial={k:triangles(v) for k,v in current.items()}
        m={k:improve(t) if k!='apron' else t for k,t in initial.items()}
        checks.append(status(m))
        if not checks[-1]['超过1000比1'] and not checks[-1]['最短高不足2mm']:break
        next_rings,n=refined(current,m)
        if not n:break
        knots+=n
        current=next_rings
    full_after=full(current)
    assert checks[-1]['最短高_mm']>2.02 and checks[-1]['最大长高比']<1000,checks
    # Require exact coverage of revised rings, even before mm-grid overlay.
    all_triangles=sh.polygons(np.concatenate(list(m.values()))/1000)
    assert sh.is_valid(all_triangles).all() and sh.coverage_is_valid(all_triangles)
    assert sh.coverage_union_all(all_triangles).equals(full_after)
    diff={}
    for k,r in rings.items():
        before=sh.set_precision(sh.coverage_union_all(r),0.)
        after=sh.coverage_union_all(sh.polygons(m[k]/1000))
        assert after.equals(sh.set_precision(sh.coverage_union_all(current[k]),0.)),k
        diff[k]=round(before.symmetric_difference(after).area,10)
    change=original.symmetric_difference(full_after).area
    protection=full_after.difference(original).intersection(sh.set_precision(exclusions,0.)).area
    assert change<.002 and sum(diff.values())<.02 and protection<.00001,(change,diff,protection)
    record={'调整前':baseline,'调整后':checks[-1],'各轮读数':checks[1:],
            '约束边补点数':knots,'分区内补点数':sum((len(m[k])-len(initial[k]))//2 for k in m),
            '覆盖对称差_m2':round(change,10),'分区对称差_m2':diff,
            '新增覆盖落入保留区_m2':round(protection,10),'交界节点':edits,
            '说明':'对比本轮细面处理前后的七类铺装顶面，平面尺寸以毫米网格为准。长高比取最长边除以对应高。对超长窄片先在分区内局部重剖，仍不足时给交界两侧补共用节点。逐类和整体核对修订轮廓与最终三角网完全相等。2 mm 和 1000 比 1 是工程内部筛选值。'}
    return current,m,record
