"""Local joint corrections in the millimetre construction grid."""
from collections import defaultdict
import numpy as np
import shapely as sh
from math import dist


def fix(rings,final):
    # Millimetre coordinates refer to the noded pavement outlines, not OSM
    # features. No mutation of buildings, survey landmarks or source masks.
    paths={}
    nodes=defaultdict(set)
    for k,areas in rings.items():
        paths[k]=[]
        for part in areas:
            group=[]
            for loop in [part.exterior,*part.interiors]:
                path=list(map(tuple,np.rint(np.asarray(loop.coords)[:-1]*1000).astype('int64').tolist()))
                group.append(path)
                for i,a in enumerate(path):
                    nodes[a].add(path[i-1])
                    nodes[path[i-1]].add(a)
            paths[k].append(group)
    # Where a near-duplicate point would otherwise displace a very long
    # straight edge, add a landing point near it on the previous line.
    replace={}
    def drop(*seq):
        for xy in seq:
            assert len(nodes[xy])==2,(xy,nodes[xy])
            replace[xy]=None
    def taper(point):
        assert len(nodes[point])==2
        near,far=sorted(nodes[point],key=lambda p:dist(point,p))
        assert dist(near,point)<2.1
        dx,dy=np.subtract(far,point).tolist()
        # Pick the nearest integer-mm anchor that preserves the far side
        # of the joint as closely as possible.
        length=dist(point,far)
        assert length>600
        choices=[]
        for n in range(20,min(600,int(length/3))):
            x,y=round(dx*n/length),round(dy*n/length)
            cost=abs(x*dy-y*dx)+abs(x*(near[1]-point[1])-y*(near[0]-point[0]))
            choices.append((cost,n,x,y))
        _,_,x,y=min(choices)
        replace[point]=(point[0]+x,point[1]+y)
    # Four stepped kerb joints. The three-way intersection moves by one
    # grid unit, keeping the long road edge at its original location.
    for p in [(158720,95861),(151640,95896),(-326933,68334),(-216556,68356)]:
        corner=min(nodes[p],key=lambda a:dist(p,a))
        assert len(nodes[corner])==3 and dist(p,corner)==1
        drop(p)
        replace[corner]=p
    # A small pinch where the pedestrian path meets the pond walk.
    taper((239674,-28155))
    drop((-170500,58554),(66347,28300),(198679,-90573))
    insert={}
    def segment(a,b,c):
        assert b in nodes[a],(a,b,nodes[a])
        insert[tuple(sorted((a,b)))]=c
    # The planted scene has additional tree sockets and kerb cuts.
    # Retain the actual Zhiguang and outbuilding corner vertices. Extra
    # anchors limit the change in the adjacent long return to a few cm.
    if final:
        drop((265861,30000),(151680,95895),(125725,-130378),(124645,-129483),
             (-269705,-136773),(-269741,-134126),(-267477,-134119),
             (-245952,54398),(-246054,54397),(-253326,54312),(-254361,54300),
             (-309019,54509),(-111323,-85797),(-201174,-132483),(-312151,54547),
             (97426,184817),(-279836,24785))
        # GEOS may have collapsed both vertices of this short spur while
        # simplifying the common curve. Do not assume they still exist.
        spur=((-99929,-34275),(-99929,-34201))
        if any(p in nodes for p in spur):drop(*spur)
        segment((-279836,24796),(-305842,3971),(-279846,24788))
        replace[(-279836,24796)]=(-279837,24796)
        segment((264554,30107),(265792,29834),(265048,29997))
        segment((-231625,73506),(-231728,73437),(-231676,73471))
    else:
        drop((240841,-26750),(-279835,24785))
        segment((-279835,24796),(-305842,3971),(-279845,24788))
        replace[(-279835,24796)]=(-279837,24796)
        replace[(265039,30000)]=(265048,29997)
        segment((-320863,68262),(-311916,68157),(-320603,68260))
    def run(path):
        out=[]
        for i,a in enumerate(path):
            k=tuple(sorted((path[i-1],a)))
            if k in insert:out.append(insert[k])
            if replace.get(a,a) is not None:out.append(replace.get(a,a))
        return [p for i,p in enumerate(out) if p!=out[i-1]]
    def loop(path):
        out=run(path)
        # A zero-width extension after snapping two sides of a tip is
        # redundant on both sides. Delete its repeated path.
        while len(set(out))<len(out):
            j=next((i for i,x in enumerate(out) if x==out[i-2]),None)
            assert j is not None
            out=out[j:]+out[:j]
            out=out[:-2]
        assert len(out)>=3
        return np.asarray(out)/1000
    result={}
    for k,areas in paths.items():
        result[k]=np.asarray([sh.Polygon(loop(g[0]),[loop(p) for p in g[1:]]) for g in areas])
        assert sh.is_valid(result[k]).all(),(k,sh.is_valid_reason(result[k][~sh.is_valid(result[k])]))
    edits={'取消节点_mm':sorted(xy for xy,y in replace.items() if y is None),
           '调整节点_mm':sorted((xy,y) for xy,y in replace.items() if y is not None),
           '分段_mm':sorted((*e,x) for e,x in insert.items())}
    return result,edits
