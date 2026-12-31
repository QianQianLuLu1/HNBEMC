"""Find matching edges of gently turning faces using the same tiling material."""
import numpy as np
from mesh_health import array,rows


def neighbours(xyz,sizes,normals,material,eligible):
    """Opposite traversals on identical line segments within the same object."""
    indices=np.flatnonzero(np.repeat(eligible,sizes))
    if not len(indices):return
    ends=np.cumsum(sizes)
    faces=np.searchsorted(ends,indices,side='right')
    after=indices+1
    closing=after==ends[faces]
    after[closing]-=sizes[faces[closing]]
    points=xyz[indices].copy()
    points[points==0]=0.
    labels=np.unique(rows(points),return_inverse=True)[1].ravel()
    follow=labels[np.searchsorted(indices,after)]
    keys=rows(np.column_stack([np.minimum(labels,follow),np.maximum(labels,follow),material[faces]]).astype('i4'))
    order=np.argsort(keys,kind='stable')
    same=keys[order[1:]]==keys[order[:-1]]
    candidate=np.flatnonzero(same & ~np.r_[same[1:],False] & ~np.r_[False,same[:-1]])
    a,b=order[candidate],order[candidate+1]
    d=np.einsum('ij,ij->i',normals[faces[a]],normals[faces[b]])
    ok=(labels[a]==follow[b])&(d>.97814)
    return indices[a[ok]],after[a[ok]],indices[b[ok]],after[b[ok]],faces[a[ok]],faces[b[ok]]


def gaps(uv,links):
    a,b,c,d,i,j=links
    return np.maximum(np.linalg.norm(uv[a]-uv[d],axis=1),np.linalg.norm(uv[b]-uv[c],axis=1))


def connect(xyz,sizes,normals,material,eligible,uv,areas):
    """Unfold adjoining courses by rigid motions in texture space.

    Keep the largest face of each patch in its original frame. Prefer existing
    joints, near-coplanar segments and the longest remaining connections.
    Let a loop on a closed, curved return have a cut rather than shearing tiles.
    """
    from collections import defaultdict
    from heapq import heappush,heappop
    links=neighbours(xyz,sizes,normals,material,eligible)
    gap=gaps(uv,links)
    changed=np.flatnonzero(gap>5.e-5)
    if not len(changed):return 0
    a,b,c,d,i,j=links
    n=normals
    lengths=np.linalg.norm(xyz[a]-xyz[b],axis=1)
    dot=np.einsum('ij,ij->i',n[i],n[j])
    joins=defaultdict(list)
    for k,(x,y) in enumerate(zip(i.tolist(),j.tolist())):
        joins[x].append((k,y))
        joins[y].append((k,x))
    starts=np.cumsum(sizes)-sizes
    visited=set()
    touched=0
    for seed in i[changed].tolist():
        if seed in visited:continue
        group=[seed]
        visited.add(seed)
        for face in group:
            for k,other in joins[face]:
                if other not in visited:
                    visited.add(other)
                    group.append(other)
        todo=[]
        done=set()
        def enter(f):
            done.add(f)
            for k,g in joins[f]:
                if g not in done:
                    heappush(todo,(dot[k]<=.999999,gap[k]>.00005,-lengths[k],k,f,g))
        enter(max(group,key=lambda f:(areas[f],-f)))
        while todo:
            _,_,_,k,f,g=heappop(todo)
            if g in done:continue
            x,y,u,v=(a[k],b[k],d[k],c[k]) if f==i[k] else (d[k],c[k],a[k],b[k])
            original=uv[v]-uv[u]
            target=uv[y]-uv[x]
            scale=np.linalg.norm(original)*np.linalg.norm(target)
            if scale<=1.e-15:raise ValueError('米制接缝长度不足')
            co=original@target/scale
            si=(original[0]*target[1]-original[1]*target[0])/scale
            dst=uv[starts[g]:starts[g]+sizes[g]]
            dst[:]=(dst-(uv[u]+uv[v])*.5)@np.array([[co,si],[-si,co]])+(uv[x]+uv[y])*.5
            enter(g)
            touched+=1
    return touched


def measure(xyz,sizes,normals,mat,mask,uv):
    links=neighbours(xyz,sizes,normals,mat,mask)
    a,b,c,d,i,j=links
    gap=gaps(uv,links)
    lengths=np.linalg.norm(xyz[a]-xyz[b],axis=1)
    flat=np.einsum('ij,ij->i',normals[i],normals[j])>.999999
    fail=gap>.001
    return {'邻边对':len(a),'邻边总长_m':round(float(lengths.sum()),6),
            '近共面':int(flat.sum()),'近共面超1mm':int((flat&fail).sum()),
            '近共面最大错位_mm':round(float(gap[flat].max(initial=0.)*1000.),6),
            '共边超1mm':int(fail.sum()),'超1mm边长合计_m':round(float(lengths[fail].sum()),6),
            '超限处':[[int(i[k]),int(j[k]),round(float(gap[k])*1000,4),round(float(lengths[k]),4)] for k in np.flatnonzero(fail)]}


def cuts(me,xyz,sizes,normals,mat,mask,uv):
    links=neighbours(xyz,sizes,normals,mat,mask)
    a,_,c,_,_,_=links
    fail=gaps(uv,links)>.001
    return sorted(set(int(me.loops[k].edge_index) for k in np.r_[a[fail],c[fail]]))
