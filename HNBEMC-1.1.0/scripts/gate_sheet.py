"""The four colours of the east gate are one closed paved slab."""
from site_sections import GATE_ARC_X,GATE_AXIS,GATE_FLOOR as Z,GATE_X,GATE_END,GATE_SOUTH,GATE_NORTH

NAME='东门｜四色石铺及弧形嵌带'


def build(materials):
    from surface_mesh import tessellate
    from stepped_shell import emit
    from dressed_stone import finish
    vertices=[]
    ids={}
    faces=[];mats=[]
    open_edges=set()
    def index(xy,h=Z):
        key=tuple(xy)+(h,)
        if key not in ids:
            ids[key]=len(vertices)
            vertices.append(key)
        return ids[key]
    def top(f,m):
        x,y,z=(vertices[v]for v in f)
        c=(y[0]-x[0])*(z[1]-x[1])-(z[0]-x[0])*(y[1]-x[1])
        assert c
        if c<0:f=f[::-1]
        for i,j in zip(f,f[1:]+f[:1]):
            assert (i,j) not in open_edges
            if (j,i) in open_edges:open_edges.remove((j,i))
            else:open_edges.add((i,j))
        faces.append(f);mats.append(m)

    for material,parts in materials.items():
        for part in parts:
            rings=[part['points']]+part['holes']
            if material=='stoneFan':
                # The centre disc is convex. One central fan prevents
                # shallow triangles between three neighbouring arc points.
                assert len(rings)==len(parts)==1
                c=index((GATE_ARC_X,GATE_AXIS))
                edge=list(map(index,rings[0]))
                for a,b in zip(edge,edge[1:]+edge[:1]):top((c,a,b),material)
                continue
            normalized=[]
            for k,ring in enumerate(rings):
                signed=sum(p[0]*q[1]-q[0]*p[1]for p,q in zip(ring,ring[1:]+ring[:1]))
                normalized.append(ring[::-1] if (k==0)!=(signed>0)else ring)
            v,f,_=tessellate(normalized)
            vv=list(map(index,v))
            for tri in f:top(tuple(vv[i]for i in tri),material)
    # The only exposed edges must be on the four outer sides. Inside the
    # slab there are no stacked back faces, separators or coincident caps.
    c=index(((GATE_X+GATE_END)*.5,(GATE_SOUTH+GATE_NORTH)*.5),0.)
    base=finish('slabSection')
    for i,j in sorted(open_edges):
        a,b=vertices[i][:2],vertices[j][:2]
        assert any(a[k]==b[k]==v for k,v in
                   ((0,GATE_X),(0,GATE_END),(1,GATE_SOUTH),(1,GATE_NORTH))),(a,b)
        p,q=index(a,0.),index(b,0.)
        faces.extend([(j,i,p,q),(c,q,p)])
        mats.extend((base,base))
    emit((vertices,faces,mats))
