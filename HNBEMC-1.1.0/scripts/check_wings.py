"""Surface tests on the triangles read back by wing_surfaces.py.

No ray sampling. Use proper triangle crossings and projected plane overlaps,
and keep contacts on a common wall separate from overlapping outward faces.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import shapely as sh

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
BASE=R/'1.1.0_楼翼修改前.json'
TOL=.0001
AREA=.000001


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unpack(record):
    data=np.array(record['三角面'],dtype=int).reshape(-1,6)
    vertices=np.array(record['顶点_m'],dtype=float).reshape(-1,3)
    tri=vertices[data[:,:3]]
    return tri,data[:,3:5],np.array([record['材质槽'][str(k)] for k in data[:,5]])


def candidates(p,q):
    """XY spatial index followed by Z intervals, include boundary contacts."""
    if not len(p) or not len(q):return np.array([],int),np.array([],int)
    lo,hi=p.min(1)-TOL,p.max(1)+TOL
    a,b=q.min(1),q.max(1)
    def rect(u,v):
        return sh.box(u[:,0],u[:,1],v[:,0],v[:,1])
    i,j=sh.STRtree(rect(a,b)).query(rect(lo,hi))
    keep=(lo[i,2]<=b[j,2])&(hi[i,2]>=a[j,2])
    i,j=i[keep],j[keep]
    order=np.lexsort((j,i))
    return i[order],j[order]


def unit(q):
    lengths=np.linalg.norm(q,axis=-1,keepdims=True)
    if not (lengths>0).all():raise ValueError('退化的存档三角面')
    return q/lengths


def distances(p,q):
    n=unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    return n,np.einsum('ijk,ik->ij',q-p[:,0:1,:],n)


def chord(tri,dist,axis):
    # A triangle straddling the other plane has two edge intersections.
    # Express their positions along the common line of the planes.
    s=np.einsum('ijk,ik->ij',tri,axis)
    v,w=np.roll(dist,-1,axis=1),np.roll(s,-1,axis=1)
    c=(dist*v<=0)&(dist!=v)
    t=np.divide(s*v-w*dist,v-dist,out=np.zeros_like(v),where=c)
    return np.where(c,t,np.inf).min(1),np.where(c,t,-np.inf).max(1)


def intersect(p,q):
    """Signed area for coplanar faces and shared chord length for crossings."""
    n,b=distances(p,q)
    m,a=distances(q,p)
    cosine=np.einsum('ij,ij->i',n,m)
    plane=(np.abs(a).max(1)<=TOL)&(np.abs(b).max(1)<=TOL)&(abs(cosine)>.99999)
    area=np.zeros(len(p))
    # Project onto the largest normal component, then restore the 3D area.
    for k in (0,1,2):
        ix=np.flatnonzero(plane&(abs(n).argmax(1)==k))
        if not len(ix):continue
        ax=[j for j in (0,1,2) if j!=k]
        def poly(pts):
            return sh.polygons(pts[ix][:,:,ax])
        overlap=sh.intersection(poly(p),poly(q))
        area[ix]=sh.area(overlap)/abs(n[ix,k])*np.sign(cosine[ix])
    ix=np.flatnonzero((np.abs(cosine)<1.-1.e-12)&
                      (a.max(1)>TOL)&(a.min(1)<-TOL)&(b.max(1)>TOL)&(b.min(1)<-TOL))
    direction=unit(np.cross(n[ix],m[ix]))
    l,h=chord(p[ix],a[ix],direction)
    t,v=chord(q[ix],b[ix],direction)
    span=np.zeros(len(p))
    span[ix]=np.maximum(0,np.minimum(h,v)-np.maximum(l,t))
    return area,span


def contacts(patches,i,j):
    x,y=patches[i],patches[j]
    u,v=candidates(x[0],y[0])
    area,span=intersect(x[0][u],y[0][v])
    def witness(k):
        return [{'存档三角':int(source[1][a][0]),'面':int(source[1][a][1]),'材质':str(source[2][a])}
                for source,a in ((x,u[k]),(y,v[k]))]
    crosses=span>TOL
    result={'包围盒候选三角对':len(span),'横穿三角对':int(crosses.sum()),
            '同向近共面交叠三角对':int((area>AREA).sum()),
            '同向近共面交叠分对合计_m2':round(area[area>0].sum().item(),9),
            '反向贴合分对合计_m2':round(-area[area<0].sum().item(),6)}
    if np.any(crosses):
        result.update(最长横穿线段_m=round(span.max().item(),6),最长横穿面=witness(span.argmax()))
    if np.any(area>AREA):
        result.update(最大同向近共面交叠_m2=round(area.max().item(),7),最大同向重叠面=witness(area.argmax()))
    return result


def ends(patches):
    """Compare the lowest stored corners adjacent to each shared input edge."""
    from party_walls import edges,records
    segments=edges(records())
    shared=[(a,b,i,segments[b,a])for (a,b),i in segments.items()
            if (b,a) in segments and i<segments[b,a]]
    samples=sorted({(i,j,p) for a,b,i,j in shared for p in (a,b)})
    def corner(p,i):
        vertices=patches[i][0].reshape(-1,3)
        near=vertices[np.max(np.abs(vertices[:,:2]-p),axis=1)<TOL]
        assert len(near),(p,i)
        return near[near[:,2].argmin(),:2]
    result=[]
    for i,j,p in samples:
        x,y=corner(p,i),corner(p,j)
        result.append({'编号':[i,j],'输入XY_m':list(p),'两侧存档XY_m':[x.tolist(),y.tolist()],
                       '平面差_mm':round(float(np.linalg.norm(x-y))*1000,8)})
    return {'反向共边段数':len(shared),'共边总长_m':round(sum(float(np.linalg.norm(np.subtract(a,b)))for a,b,i,j in shared),6),
            '不同位置':len({p for i,j,p in samples}),'端点按主体对去重':len(samples),
            '坐标不一致':sum(v['平面差_mm']>0 for v in result),
            '最大平面差_mm':max(v['平面差_mm'] for v in result),'记录':result}


def horizontals(source,sgn):
    p,_,material=source
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    ok=(np.ptp(p[:,:,2],axis=1)<.00001)&(n[:,2]*sgn>1.e-8)
    return p[ok],material[ok]


def canopy_shapes(patches,before):
    high,low=patches['677620783'],patches['1318424858']
    base,mat=horizontals(high,-1)
    top,finish=horizontals(low,1)
    def region(p):
        return (p[:,:,0].mean(1)<-136.2)&(p[:,:,1].mean(1)<122.)&(p[:,:,1].mean(1)>114.)
    foot=base[region(base)&(base[:,0,2]>13)&(base[:,0,2]<13.3)&(mat==('steel' if before else 'stone'))]
    deck=top[(finish=='terrace')&(top[:,0,2]>13.)]
    assert len(foot)==4 and len(deck)>=2
    def union(parts):
        return sh.union_all(sh.polygons(parts[:,:,:2]))
    level=float(deck[0,0,2])
    bottom=float(foot[0,0,2])
    assert abs(deck[:,:,2]-level).max()<TOL and abs(foot[:,:,2]-bottom).max()<TOL
    roof=union(deck)
    pads=sorted(sh.get_parts(union(foot)),key=lambda p:p.centroid.y)
    assert len(pads)==2
    return roof,pads,level,bottom,base,region,union


def canopy(patches,before):
    high=patches['677620783']
    roof,pads,level,bottom,base,region,union=canopy_shapes(patches,before)
    rows=[]
    for pad in pads:
        rows.append({'中心XY_m':[round(pad.centroid.x,6),round(pad.centroid.y,6)],
                     '底面_m2':round(pad.area,8),'落在檐外_m2':round(pad.difference(roof).area,8),
                     '板边最近间隔_m':round(pad.distance(roof.boundary),6),
                     '完全承托':pad.covered_by(roof) and abs(bottom-level)<TOL})
    result={'低翼屋顶_m':round(level,6),'柱脚底_m':round(bottom,6),
            '投影覆盖屋面的脚数':sum(p.intersects(roof) for p in pads),'柱脚':rows}
    if not before:
        # Use the saved horizontal faces, excluding diagonals and sloping stays.
        up,_=horizontals(high,1)
        levels=[]
        for k,z in enumerate((13.385,13.411,17.2335,17.4285)):
            roof_faces=up[(abs(up[:,0,2]-z)<TOL)&region(up)] if k<2 else up[abs(up[:,0,2]-z)<TOL]
            down=base[abs(base[:,0,2]-z)<TOL]
            assert len(roof_faces)>0 and len(down)>0
            touching=union(roof_faces).intersection(union(down))
            count=sum(p.area>.00001 for p in sh.get_parts(touching))
            assert count==(3 if k==3 else 2),(z,count)
            levels.append({'界面_m':z,'接触面数':count,'接触面积_m2':round(touching.area,8)})
        result['台座至上部桁架']=levels
    return result


def audit(data,before=False):
    r=data['主体']
    patches={key:unpack(v) for key,v in data['邻面'].items()}
    footprints={str(p['id']):sh.Polygon(p['points'],p['holes']) for p in
                json.loads((ROOT/'data/buildings.json').read_bytes())}
    assert r.keys()==footprints.keys()
    pairs=[]
    total=0
    for i,j in itertools.combinations(sorted(r),2):
        total+=1
        lo,hi=(np.array(r[k]['包围盒_m']) for k in (i,j))
        if (np.minimum(lo[:,1],hi[:,1])-np.maximum(lo[:,0],hi[:,0])).min()<-data['包围盒扩展_m']:continue
        a,b=footprints[i],footprints[j]
        common=a.boundary.intersection(b.boundary)
        pairs.append({'编号':[i,j],'对象':[r[i]['对象'],r[j]['对象']],
                      '输入共墙线_m':round(common.length,6),'输入轮廓间距_m':round(a.distance(b),6),
                      **contacts(patches,i,j)})
    assert set(patches)=={k for v in pairs for k in v['编号']}
    report={'阶段':data['阶段'],'主体数':len(r),'主体三角数':data['主体三角数'],'主体配对':total,
            '包围盒邻接':len(pairs),'有输入共墙线':sum(p['输入共墙线_m']>0 for p in pairs),
            '闭合四坡顶':sum(len(q)for q in data['闭合四坡顶'].values()),
            '横穿涉及主体对':sum(bool(p['横穿三角对']) for p in pairs),
            '同向近共面涉及主体对':sum(bool(p['同向近共面交叠三角对']) for p in pairs),
            '共墙端点':ends(patches),'逐对':pairs}
    for key in ('包围盒候选三角对','横穿三角对','同向近共面交叠三角对','同向近共面交叠分对合计_m2'):
        report[key]=round(sum(p[key] for p in pairs),9)
    if data['阶段']!='white':
        report['顶棚支座']=canopy(patches,before)
    return report


def analyze(stage):
    name=f'几何记录/wings_{stage}.json'
    source=R/name
    scene=json.loads((R/f'check_{stage}.json').read_bytes())
    assert sha(source)==scene['楼翼邻面']['SHA256']
    data=json.loads(source.read_bytes())
    assert data['阶段']==stage
    result=audit(data)
    assert result['包围盒邻接']==scene['楼翼邻面']['包围盒邻接对数']
    out={'当前':result,'几何记录':name,'几何SHA256':sha(source),
         '方法':'按主体对象的包围盒逐轴检查，间距阈值 0.20 m。对邻面先作 XYZ 包围盒筛选，再用存档三角片的交线和投影复核。单位为米。存档三角和面序号从 0 起。',
         '横穿':'两三角各自的顶点都跨到另一片平面两侧超过 0.1 mm，且共用交线段长超过 0.1 mm。接点、贴边不计。',
         '近共面':'各顶点至对方平面在 0.1 mm 内、法线夹角余弦绝对值大于 0.99999。沿最大法向分量投影后换算面积。单对同向重叠大于 1 mm² 列为候选，反向接合另列。面积按三角面对累加，包含阈值以下的小量。',
         '共墙端点':'按输入墙线反向重合的两条边取端点，按两楼编号与端点平面坐标去重。各在对应存档网格 XY 偏差小于 0.1 mm 的顶点中取最低处，两侧回读的 XY 相减。坐标保存至小数点后八位。',
         '范围':'比较不同主体对象的存档三角面。共墙背面、正确支承与楼翼间的连接保留。不检同一对象内部、完全包含、独立命名的雨棚或场地构筑物，也不能判定施工安全或测绘精度。'}
    if stage=='final':
        out['调整前']=audit(json.loads(BASE.read_bytes()),True)
        out['历史几何SHA256']=sha(BASE)
        out['基线']='本版楼翼修改前的内部存档。保留原三角面供复算。顶棚支座、屋面泛水和转角拼接的细部为按模型与影像推估。'
    return out


def confirm(result):
    cur=result['当前']
    assert cur['主体数']==67 and cur['主体配对']==2211 and cur['有输入共墙线']==23
    assert cur['横穿三角对']==cur['同向近共面交叠三角对']==0,cur['阶段']
    assert cur['共墙端点']['端点按主体对去重']==56 and not cur['共墙端点']['坐标不一致']
    if cur['阶段']!='white':
        assert cur['闭合四坡顶']==5 and all(p['完全承托'] for p in cur['顶棚支座']['柱脚'])
    if '调整前' in result:
        assert result['调整前']['横穿涉及主体对']>0 and result['调整前']['同向近共面涉及主体对']>0


def self_test():
    # Known transverse cut, edge touch, plane twins and a parallel offset.
    a=np.array([[0.,0,0],[2,0,0],[0,2,0]])
    b=np.array([[.5,0,-1],[.5,0,1],[.5,2,0]])
    c=np.array([[.5,0,0],[.5,2,0],[.5,0,1]])
    p=np.repeat(a[None],6,axis=0)
    q=np.array([b,c,a,a[::-1],a+[0,0,.01],a+[2,0,0]])
    for lhs,rhs in [(p,q),(q,p),(p[:,::-1],q[:,::-1])]:
        area,span=intersect(lhs,rhs)
        np.testing.assert_allclose(area,[0,0,2,-2,0,0],rtol=0,atol=1.e-9)
        np.testing.assert_allclose(span,[1.5,0,0,0,0,0],rtol=0,atol=1.e-9)
    i,j=candidates(p[:1],q)
    assert list(j)==[0,1,2,3,5] and not i.any()


def run(stage):
    self_test()
    data=analyze(stage)
    dest=R/f'楼翼接缝复核_{stage}.json'
    dest.write_bytes((json.dumps(data,ensure_ascii=False,indent=1,allow_nan=False)+'\n').encode())
    print(dest.name,{k:v for k,v in data['当前'].items() if k not in ('逐对','共墙端点','顶棚支座')},flush=True)
    confirm(data)


if __name__=='__main__':
    for k in sys.argv[1:] or ('white','detail','final'):
        if k not in ('white','detail','final'):raise ValueError(k)
        run(k)
