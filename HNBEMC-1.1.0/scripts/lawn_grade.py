"""Local planted landforms with shared grade-0 edges and barycentric planting.
No survey DEM is available. Keep frame, pavements and basin levels fixed.
"""
from math import floor
from pathlib import Path
from functools import lru_cache
import json
ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'data/lawnTIN.json'
# window, sample interval, maximum relative height, shoulder length.
ZONES=[
 ('实训区西侧两块草地',(105,159,134,190),.43,.148,3.93,'全景 43_f、43_r 可辨的草坪和硬化边缘'),
 ('实训区北侧林带',(105,190.25,139,203),.87,.245,6.20,'全景 43_b 树下地面，范围由场地边界约束'),
 ('实训区西侧林带',(82,149,100,202),1.1,.331,8.34,'全景 43_r 远景与全景 1，未量测'),
 ('图书馆西北林荫地',(10,108,81,156),1.3,.297,8.66,'俯瞰全景 1_r 中绿地的展示性估计'),
 ('东南池西侧缓坡',(147,-88,170,13),.95,.284,7.43,'底图池岸、步道与周边地块间的估计过渡'),
 ('东南池东侧缓坡',(240,-82,261,10),.95,.262,7.65,'底图池岸、步道与周边地块间的估计过渡'),
 ('东南池北侧缓坡',(174,5,237,21),.96,.206,5.35,'底图池岸、步道与周边地块间的估计过渡'),
 ('公寓活动区北草坡',(69,-80,85,-6),.84,.31,6.41,'总图标出西侧道路坡降，绿地内部采用展示性缓坡'),
 ('公寓西侧庭园',(71,-121,113,-86),.62,.18,4.61,'按批后图步道和活动区外的绿地范围估计，未作竖向联测'),
 ('致美楼东侧林地',(86,-80,115,9),1.05,.229,6.90,'底图路网与校园航拍可见绿地，未量测')]
def prepare(layers,bs,shore):
    import shapely as sh
    import numpy as np
    from training_yard import ANNEX,SPURS,EDGE
    from road_skin import poly
    def polygons(seq):return sh.union_all([poly(p) for p in seq])
    def layer(k):return polygons(layers[k])
    land=layer('landFinal')
    buildings=polygons(bs).buffer(2.57)
    pads=sh.union_all([layer(k)for k in ('asphalt','roadedge','walkFinal','pondwalk','pitch','squares')])
    canals=sh.union_all([layer('water').buffer(4.25),polygons(shore['promenade']+shore['decks']+shore['blue']).buffer(2)])
    a,b,y,w=EDGE
    fixed=sh.union_all([buildings,pads,canals,sh.Polygon(ANNEX).buffer(.38),sh.box(a-.47,y-.27,b+.44,w+.25),
        *[sh.Point(x,y).buffer(.306)for x,y in SPURS],sh.box(117.6,183.64,122.31,189.35).buffer(.28),
        sh.box(116.,161.48,119.69,163.06)])
    # Work on disjoint topological patches within the land polygon. Internal
    # vertices are dense on changing grade only, flat strips stay coarse.
    zones=[];tracked=[];patches=[];raised=[]
    def positive(tri):
        q=sh.get_coordinates(sh.get_parts(tri)).reshape(-1,4,2)[:,:3,:].copy()
        v=q[:,1]-q[:,0];w=q[:,2]-q[:,0]
        det=v[:,0]*w[:,1]-v[:,1]*w[:,0]
        assert np.all(np.abs(det)>1e-10)
        q[det<0]=q[det<0,::-1,:]
        return q
    def pack(q,z):
        p,ix=np.unique(np.concatenate([q,z[:,:,None]],axis=2).reshape(-1,3),axis=0,return_inverse=True)
        return {'vertices':p.tolist(),'faces':ix.reshape(-1,3).tolist()}
    for name,extent,step,hmax,width,evidence in ZONES:
        rect=sh.box(*extent)
        assert land.contains(rect) and all(rect.disjoint(r) for r in patches),name
        patches.append(rect)
        x0,y0,x1,y1=extent
        grid=np.stack(np.meshgrid(np.arange(x0+step,x1-step*.63,step),
                                  np.arange(y0+step,y1-step*.63,step)),axis=-1).round(4)
        xx,yy=grid[:,:,0],grid[:,:,1]
        local=fixed.intersection(rect.buffer(width+1))
        if local.is_empty:d=np.full_like(xx,width)
        else:d=sh.distance(sh.points(grid),local)
        edge=np.minimum.reduce((xx-x0,x1-xx,yy-y0,y1-yy))
        t=np.clip(np.minimum(d-step*1.47,edge-step*1.25)/width,0.,1.)
        # The crest position follows the planting strip. Vary the height
        # gently towards the natural low end, maintaining a zero border.
        z=hmax*(3-2*t)*t*t*(.88+.12*(yy-y0)/(y1-y0))
        z=np.where(z<.001,0,z.round(5))
        z[0,:]=z[-1,:]=0
        z[:,0]=z[:,-1]=0
        mask=z>0
        flag=np.pad(mask,1)
        keep=np.logical_or.reduce([flag[j:j+len(yy),i:i+xx.shape[1]]for j in range(3)for i in range(3)])
        # A complete interior ring of zero samples prevents the unconstrained
        # hull corners from drawing a long diagonal across a curved walkway.
        keep[0,:]=keep[-1,:]=True
        keep[:,0]=keep[:,-1]=True
        levels=dict(zip(map(tuple,grid[keep].tolist()),z[keep].tolist()))
        levels.update({pt:0. for pt in list(rect.exterior.coords)[:-1]})
        q=positive(sh.delaunay_triangles(sh.MultiPoint(list(levels))))
        heights=np.array([levels[tuple(p)]for p in q.reshape(-1,2)]).reshape(-1,3)
        hot=heights.max(axis=1)>0
        u=np.concatenate([q,heights[:,:,None]],axis=-1)
        n=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
        assert np.all(n[:,2]>0) and abs(n[:,2].sum()/2-rect.area)<1e-6
        grades=np.linalg.norm(n[:,:2],axis=1)/n[:,2]
        a,b=q[hot],heights[hot]
        area=n[hot,2].sum()/2
        assert area>0 and grades.max()<.105,(name,area,grades.max())
        active=sh.union_all(sh.polygons(a))
        assert active.disjoint(fixed),(name,active.intersection(fixed))
        raised.append(active)
        tracked.append(dict(名称=name,依据=evidence,变化区面积_m2=round(area,3),最高点_m=round(float(b.max()),5),
                 最大坡度百分数=round(float(grades.max()*100),4),三角数=len(q),变化区三角数=len(a),
                 距固定区最小净距_m=round(float(active.distance(fixed)),4)))
        zones.append(dict(name=name,bounds=extent,**pack(q,heights)))
    rest=land.difference(sh.union_all(patches))
    q=positive(sh.constrained_delaunay_triangles(rest))
    zones.append(dict(name='原地坪',**pack(q,np.zeros((len(q),3)))))
    # Reuse all coincident perimeter indices. Flat and graded areas share
    # those edges and normals. Retain the outer skirt down to the foundation.
    ids={};v=[];faces=[];border={}
    for zone in zones:
        for pt in zone['vertices']:
            p=tuple(pt)
            if p not in ids:ids[p]=len(v);v.append(pt)
        key=[ids[tuple(p)]for p in zone['vertices']]
        for a,b,c in zone['faces']:
            a,b,c=(key[i]for i in (a,b,c))
            faces.append([a,b,c])
            for i,j in ((a,b),(b,c),(c,a)):
                if (j,i) in border:del border[j,i]
                else:
                    assert (i,j) not in border
                    border[i,j]=1
    assert abs(sum(sh.Point(*v[a][:2]).distance(sh.Point(*v[b][:2])) for a,b in border)-land.length)<1.e-5
    assert all(v[a][2]==0 for a,b in border)
    top=len(faces)
    corners=sorted(set(a for a,b in border))
    bottom={p:len(v)+i for i,p in enumerate(corners)}
    v.extend([[*v[p][:2],-.025]for p in corners])
    faces.extend([[j,i,bottom[i],bottom[j]]for i,j in border])
    # Keep the near-camera grass planting envelope with the actual patch,
    # clipped to the same kerbs and fixed facilities as the triangles.
    grass=sh.box(106.26,156.32,134.22,189.63).difference(fixed.buffer(.019))
    blades=[dict(points=list(p.exterior.coords)[:-1],holes=[list(i.coords)[:-1] for i in p.interiors])
            for p in sh.get_parts(grass)if p.area>.25]
    FILE.write_text(json.dumps(dict(vertices=v,faces=faces,top=top,grass=blades),separators=(',',':')),'utf8')
    out={'说明':'工程零高程是相对基准。仅为草地排水与形态展示进行的缓坡推估，未使用 DEM 或实测高程。场地外缘、道路、场坪、岸坡与建筑周边保持标高。树木取所在三角形重心插值。',
         '草坡':tracked,'起伏总面积_m2':round(sh.union_all(raised).area,3),'表面三角数':top,'边界段数':len(border),
         '当前用地投影_m2':round(land.area,4),'固定区相交_m2':round(sh.union_all(raised).intersection(fixed).area,6)}
    (ROOT/'reports/草坡与接地.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
    print('GRADE',top,out['起伏总面积_m2'],flush=True)

class Surface:
    def __init__(self,vertices,faces):
        self.index={}
        for a,b,c in faces:
            p,q,r=vertices[a],vertices[b],vertices[c]
            if max(p[2],q[2],r[2])<=0.:continue
            x,y,z=p
            u,v=q[0]-x,q[1]-y
            i,j=r[0]-x,r[1]-y
            det=u*j-i*v
            assert det>0
            record=(x,y,z,j/det,-i/det,-v/det,u/det,q[2]-z,r[2]-z)
            for k in range(floor(min(x,q[0],r[0])),floor(max(x,q[0],r[0]))+1):
                for l in range(floor(min(y,q[1],r[1])),floor(max(y,q[1],r[1]))+1):
                    self.index.setdefault((k,l),[]).append(record)
    def __call__(self,x,y):
        for a,b,z,u,v,i,j,h,k in self.index.get((floor(x),floor(y)),()):
            s=(x-a)*u+(y-b)*v;t=(x-a)*i+(y-b)*j
            if s>=-1e-7 and t>=-1e-7 and s+t<=1.0000001:return max(0.,z+h*s+k*t)
        return 0.

@lru_cache(None)
def read():return json.loads(FILE.read_text('utf8'))
@lru_cache(None)
def surface():
    d=read()
    return Surface(d['vertices'],d['faces'][:d['top']])
def build():
    from kit import geo,group,flush
    d=read()
    group('校园地块','地形与路网',{'局部草坡':'相对工程地坪的低幅度估计，非实测 DEM。见草坡与接地.json'})
    geo(d['vertices'],d['faces'],'grass',d['top'])
    obj=flush()
    obj['地表三角数']=d['top']
def settle():
    import bpy
    from kit import collection
    h=surface()
    for c in ('COL_植被_乔木','COL_植被_灌木'):
        for ob in collection(c).objects:
            if abs(ob.location.z)>.0001:continue
            z=h(ob.location.x,ob.location.y)
            if z>.000001:
                ob.location.z=z;ob['草坡贴地']=True
