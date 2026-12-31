"""Independent projected clearance check for the portable delivery.

Only convex pieces enter the separation and distance tests. Historical panels,
pads and individual marking triangles retain their original ordering. Bounds
reject distant pieces, never substitute for the actual polygons.
"""
from itertools import combinations
from math import fsum, hypot, isclose


class Piece:
    __slots__=('pts','edges','bounds','area')

    def __init__(self,ring):
        self.pts=q=[(float(p[0]),float(p[1])) for p in ring]
        x,y=zip(*q)
        self.bounds=(min(x),min(y),max(x),max(y))
        self.edges=[]
        for (x,y),(u,v)in zip(q,q[1:]+q[:1]):
            dx,dy=u-x,v-y
            self.edges.append((x,y,dx,dy,dx*dx+dy*dy))
        z=fsum(x*dy-y*dx for x,y,dx,dy,_ in self.edges)
        self.area=abs(z)/2
        # The normal and orientation can differ for a top and a bottom.
        if self.area<1e-10 or any(
            z*(dx*ey-dy*ex)<=0 for (_,_,dx,dy,_),(_,_,ex,ey,_) in
            zip(self.edges,self.edges[1:]+self.edges[:1])):
            raise ValueError('路面核验需逐片读取非退化凸多边形')

    def crosses(self,other):
        """Positive area intersection, ignoring boundary-only contacts."""
        l,b,r,t=self.bounds
        m,c,s,h=other.bounds
        if s<=l or r<=m or t<=c or h<=b:return False
        for source in (self,other):
            for x,y,dx,dy,n in source.edges:
                a=[(u-x)*dy-(v-y)*dx for u,v in self.pts]
                e=[(u-x)*dy-(v-y)*dx for u,v in other.pts]
                if min(max(a),max(e))-max(min(a),min(e))<=1e-10*n**.5:return False
        return True

    def vertex_gap(self,other):
        result=float('inf')
        for x,y,dx,dy,n in self.edges:
            for u,v in other.pts:
                k=min(1.,max(0.,((u-x)*dx+(v-y)*dy)/n))
                result=min(result,hypot(u-x-k*dx,v-y-k*dy))
        return result

    def gap(self,other):
        if self.crosses(other):return 0.
        return min(self.vertex_gap(other),other.vertex_gap(self))

    def nearest(self,others,bound):
        # Visit all polygons in the expanded box. When the claimed distance
        # is too small, no valid match is found. This is a failure as well.
        l,b,r,t=self.bounds
        best=float('inf')
        for q in others:
            m,c,s,h=q.bounds
            if m<=r+bound and s>=l-bound and c<=t+bound and h>=b-bound:
                best=min(best,self.gap(q))
                bound=min(bound,best)
        return best


def compare(read,require,record,bases,measured,units,digest=None):
    file='reports/1.1.0_路面修改前.json'
    old=read(file)
    prior=record['原分段标线']
    require(old['存档SHA256']==prior['存档SHA256'] and len(old['存档SHA256'])==64 and
            (digest is None or digest(file)==prior['修改前记录SHA256']),'路面历史记录摘要')
    def pieces(group):
        return [Piece(p)for rings in old[group].values()for p in rings]
    boxes=pieces('分段标线')
    stripes=boxes+pieces('修业大道与西门')
    before=pieces('部件底面')
    require(len(boxes)==prior['分段数']==935 and len(old['修业大道与西门'])==5 and
            all(len(p.pts)==4 for p in boxes) and
            abs(fsum(p.area for p in boxes)-prior['顶面投影并集_m2']-prior['重复覆盖_m2'])<.0000011,
            '路面历史顶面数量或面积')
    order=('停车侧雨水口','沿线排水篦子','道钉','东直道排水篦子','西看台排水篦子','井盖')
    require(len(before)==prior['部件数']==record['底面数']==104 and
            {k:len(old['部件底面'][n])for k,n in zip(units,order,strict=True)}==record['部件数'],
            '路面历史和当前部件种类或数量')
    require(sum(any(p.crosses(s)for s in stripes)for p in before)==prior['压线部件数']==32 and
            sum(a.crosses(b) for a,b in combinations(before,2))==prior['相交部件对数']==6,
            '路面历史压线或重叠')
    triangles=[Piece([mesh['xy'][i]for i in f]) for mesh in measured.values()for f in mesh['tris']]
    pads=[Piece(row['底面XYZ_m'])for row in bases['底面']]
    distances=[]
    for i,(p,row) in enumerate(zip(pads,record['部件逐项'],strict=True)):
        stated=row['标线净距_m']
        actual=p.nearest(triangles,stated+1.e-6)
        require(isclose(actual,stated,rel_tol=0,abs_tol=5.1e-7),f'部件 u{i+1} 最近标线边距')
        distances.append(p.nearest(pads[i+1:],record['部件间最小净距_m']+1.e-6))
    require(isclose(min(distances),record['部件间最小净距_m'],rel_tol=0,abs_tol=5.1e-7),
            '路面部件之间最近边距')
