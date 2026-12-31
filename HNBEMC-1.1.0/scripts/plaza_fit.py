"""Read the photographed ginkgo pits back onto the plane of the soil.
The existing GIS points fix the number and order in each of the three
observed blocks. No independent survey elevations are available.
"""
from pathlib import Path
import json,math
from projection_audit import expected
from align_courts import solve
import numpy as np
ROOT=Path(__file__).resolve().parents[1]

# Per row, from west to east. Raw centres are observed at the trunk/soil
# junction. Higher obscuration at the western end makes those pits unsuitable
# for image fitting. The four rows share the same longitudinal stations.
PICKS={
    '南内':[(3,691,869),(4,665,885),(5,638,904),(6,600,923),(7,555,950),
           (8,427,1023),(9,332,1081),(10,194,1164)],
    '南外':[(3,595,872),(5,514,903),(6,466,925),(7,405,952),(8,236,1025),(9,104,1085)],
    '北内':[(3,1261,869),(4,1286,882),(5,1315,902),(6,1352,922),(7,1395,948),
           (8,1519,1020),(9,1610,1077),(10,1747,1159),(11,1942,1277)],
    '北外':[(5,1439,904),(6,1486,924),(7,1540,950),(8,1710,1024),(9,1838,1080)]}
# Consistent column correspondence with the 18 x 4 prior. The two
# unsupported intermediate columns are gaps in the photograph and map.
PRIOR_X=[134.,142.,150.,166.,174.,182.,190.,198.,214.,222.,230.,238.,246.,254.,262.,270.]
NAMES=['南内','南外','北内','北外']
OLD_Y=[42.,34.,82.,90.]
SOIL=.406
RADIUS=1.86
def read(name):return json.loads((ROOT/name).read_text('utf8'))
def measure(cam):
    ref=sorted(read('data/site.json')['trees'],key=lambda p:p[1])
    assert len(ref)==52
    survey=np.array([sorted(ref[j*13:(j+1)*13]) for j in (1,0,2,3)])
    readings=[]
    for row,name in enumerate(NAMES):
        for col,u,v in PICKS[name]:
            def residual(pt):return np.subtract(expected(cam,(*pt,SOIL)),(u,v))
            pt=solve(residual,survey[row,col],12.)
            assert np.linalg.norm(residual(pt))<.002
            readings.append((row,col,(u,v),pt))
    # Fit the lattice with robust loss rather than moving individual trees
    # to noisy inverse rays. One common pitch for each photographed cluster.
    def design():
        for j in range(3):yield [1.,0.,0.,j-1]
        for j in range(5):yield [0.,1.,0.,j-2]
        for j in range(5):yield [0.,0.,1.,j-2]
    mat=np.array(list(design()))
    def residual(p):
        x=mat@p[:4]
        return np.r_[.48*(x-survey[:,:,0]).ravel(),
             [.75*(x[i]-pt[0]) if i<8 else 1.6*(x[i]-pt[0]) for _,i,uv,pt in readings],
             (p[3]-8)*2.7,.21*(p[4:,None]-survey[:,:,1]).ravel(),
             [p[r+4]-pt[1] for r,i,uv,pt in readings],
             (p[4]+p[6]-124.)*2.,(p[5]+p[7]-124.)*2.,(p[4]-p[5]-p[7]+p[6])*1.6]
    p=solve(residual,[137.,180.,228.,8.,40.8,33.4,83.1,90.4],.485)
    xs=list(np.round(mat@p[:4],3))
    ys=list(np.round(p[4:],3))
    assert all(b-a>7.2 for a,b in zip(xs,xs[1:]))
    pits=[[float(x),float(y)]for x in xs for y in ys]
    results=[]
    for row,col,uv,ray in readings:
        point=(xs[col],ys[row],SOIL)
        old=(PRIOR_X[col],OLD_Y[row],SOIL)
        a=math.dist(uv,expected(cam,old))
        b=math.dist(uv,expected(cam,point))
        results.append(dict(排=NAMES[row],列=col+1,读图_px=uv,
            回投XY_m=ray.round(3).tolist(),旧XY_m=old[:2],新XY_m=point[:2],
            旧偏差_px=round(a,3),新偏差_px=round(b,3)))
    def match(xy):
        d=np.linalg.norm(survey.reshape(-1,1,2)-np.asarray(xy)[None,:,:],axis=2)
        m=d.min(axis=1)
        return dict(最近点均距_m=round(float(m.mean()),3),最远_m=round(float(m.max()),3),
                    大于2米=int((m>2.).sum()),唯一对应数=len(set(d.argmin(axis=1))))
    oldp=[[x,y] for x in range(134,276,8) for y in OLD_Y]
    def mean(key):return round(float(np.mean([r[key]for r in results])),3)
    report={'图像':cam['path'],'影像尺寸':cam['size'],'底图树位':52,'估计延伸':0,
        '树池总数':len(pits),'原树池总数':len(oldp),'图中读数':len(results),'树池中心高程_m':SOIL,
        '原影像均差_px':mean('旧偏差_px'),'本版影像均差_px':mean('新偏差_px'),
        '树位底图_原':match(oldp),'树位底图_本版':match(pits),
        '站距_m':round(float(p[3]),3),'X_m':xs,'Y_m':ys,
        '方法':'沿原图书馆东立面机位，将 28 处可读树根回投至种植土面。联合底图 52 个树点拟合四排、三组共用株距，保留两个横穿间隔。2024 年项目批后图与 OSM 都有 13 列。取消东门方向缺少直接树根读数的三列推估树池。树池半径按近处两排透视宽度估为 1.86 m。',
        '口径':'旧阵列按相邻列对应，移除 x=158、206 的两列及门口三列。最近点均距以底图上的 52 处树位为起点，衡量平面一致性。照片和底图都参与定位，未计作留出检验。',
        '读数':results}
    assert report['树位底图_本版']['唯一对应数']==52
    assert report['本版影像均差_px']<report['原影像均差_px']
    (ROOT/'reports/东广场银杏复核.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    return pits
if __name__=='__main__':
    measure(read('data/photo_poses.json')['library_east'])
    print({k:v for k,v in read('reports/东广场银杏复核.json').items() if k!='读数'})
