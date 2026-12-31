"""Fit the folded sign beside Lida and trace the visible gilding, without OCR."""
from pathlib import Path
import json
import numpy as np
import shapely as sh
from PIL import Image
from align_courts import solve
from projection_audit import expected
from site_sections import page_point

ROOT=Path(__file__).resolve().parents[1]
# Manual observations on the original 2000 x 1499 photo, left to right.
CORNERS=[(0,1,1391,1295),(1,1,1542,1342),(2,1,1621,1350),
         (0,-1,1321,1376),(1,-1,1471,1427),(2,-1,1547,1447)]


def targets(p):
    return [page_point(p, (0,p[5],p[4])[i], v*p[6]) for i,v,_,_ in CORNERS]


def trace(pose,p):
    # Crop the sign alone. The flag to the right and the sunlit lawn below
    # are well outside this region. Colour boundaries, not inferred text.
    left,top=1351,1306
    with Image.open(ROOT/pose['path']) as img:
        assert img.size==(2000,1499)
        r,g,b=np.asarray(img.convert('RGB'))[top:1423,left:1591].astype(float).transpose(2,0,1)
    # Green distinguishes the gilt from the red panel. Compare with nearby
    # samples to preserve gaps between strokes in darker parts of the photo.
    mean=np.mean(np.lib.stride_tricks.sliding_window_view(np.pad(g,1,'edge'),(3,3)),axis=(-2,-1))
    signal=np.minimum.reduce([r-111,g-82,g+.91*(g-mean)-128,g-b-37,r-b-64,r-g-4])
    # Interpolate the contour crossing between colour samples; this adds
    # no detail to indistinct glyphs. At the left edge only retain the sign.
    def scale3(grid):
        xp=np.arange(grid.shape[1])+.5
        return np.array([np.interp((np.arange(len(row)*3)+.5)/3,xp,row)for row in grid])
    ink=scale3(scale3(signal).T).T>0
    y,x=np.nonzero(np.diff(np.pad(ink,((0,0),(1,1)))))
    x=x.reshape(-1,2)/3+left
    y=y[::2]/3+top
    gold=sh.union_all(sh.box(x[:,0],y,x[:,1],y+1/3)).buffer(.17,quad_segs=1).buffer(-.17,quad_segs=1).simplify(.27)
    # Invert the camera on the relief surface. Start with a linearized
    # approximation only, then use the same crown profile as the Blender mesh.
    def invert(x,y):
        start=np.linalg.solve([[60.,39.],[16.,-50.]],[x-1356,y-1336])
        def error(uv):
            return np.asarray(expected(pose,page_point(p,*uv,.016)))-[x,y]
        q=solve(error,start,7.)
        assert np.linalg.norm(error(q))<.01
        return q
    patches=[]
    frame=sh.box(.013,-p[6]+.02,p[4]-.013,p[6]-.02)
    for poly in sh.get_parts(gold):
        if poly.area<1.22:continue
        def ring(g):
            return [invert(x,y) for x,y in list(g.coords)[:-1]]
        uv=sh.Polygon(ring(poly.exterior),[ring(i) for i in poly.interiors if sh.Polygon(i).area>.48])
        for form in sh.get_parts(uv.buffer(0).intersection(frame)):
            if form.area<.00028:continue
            assert form.is_valid and (form.bounds[2]<p[5]-.04 or form.bounds[0]>p[5]+.04)
            patches.append([np.asarray(r.coords)[:-1].round(6).tolist() for r in
                            (form.exterior,*form.interiors) if sh.Polygon(r).area>.00004])
    return patches


def create(out):
    pose=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))['lida']
    # The calibrated camera stays fixed. Weak dimension priors bound the
    # single-view depth ambiguity. The curvature away from the fold is estimated.
    observations=np.array([c[2:] for c in CORNERS])
    def diff(p):
        return np.array([expected(pose,pt) for pt in targets(p)])-observations
    prior=np.array([0,0,.817,-.623,3.668,2.405,.787,.561,.106,.043])
    span=np.array([.3,.34,.102,.21,.46,.44,.17,.15,.044,.039])
    p=solve(lambda q:np.r_[diff(q).ravel(),2.5*(q-prior)/span],prior,5.).round(7).tolist()
    gaps=np.linalg.norm(diff(p),axis=1)
    assert max(gaps)<3 and 1.7<p[5]<p[4]-1.
    patches=trace(pose,p)
    out['book']={'params':p,'gold':patches}
    out['lettering']['book']=pose['path']
    rows=[]
    for i,(spot,xyz,pix,err) in enumerate(zip(CORNERS,targets(p),observations,gaps)):
        rows.append({'特征':'红书页'+('左缘','书脊','右缘')[spot[0]]+('上端' if i<3 else '下端'),
                     '类别':'局部同图校正','工程XYZ_m':np.asarray(xyz).round(6).tolist(),
                     '读图_px':pix.tolist(),'投影_px':np.asarray(expected(pose,xyz)).round(5).tolist(),
                     '偏差_px':round(float(err),3)})
    info={'照片':pose['path'],'原图像素':pose['size'],
          '方法':'固定立达楼相机，用左右四角与中缝两端校正支架朝向、板宽、倾角和书脊位置。按金色边界反投到弯曲板面并做浅浮雕。',
          '平均像面偏差_px':round(float(gaps.mean()),3),'最大像面偏差_px':round(float(gaps.max()),3),
          '左页宽与右页宽_m':[round(p[5],3),round(p[4]-p[5],3)],'正面总宽_m':round(p[4],3),
          '书页水平进深_m':round(p[6]*2,3),'书页高差_m':round(p[7]*2,3),
          '金色轮廓片数':len(patches),'同图特征':rows,
          '限制':'依据单张斜拍。轮廓取自原图可辨颜色，局部笔画因分辨率而相连，未推测或转录小字。背面、支架、高度和曲率估计。'}
    (ROOT/'reports/立达楼书页与题刻复核.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    print('立达楼红书页',info['平均像面偏差_px'],'px',len(patches),'处金色轮廓')
