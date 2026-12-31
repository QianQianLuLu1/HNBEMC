"""Register the school's official calligraphic outline as a single rigid title."""
from pathlib import Path
from math import sin,cos
import json
import numpy as np
from PIL import Image
from align_courts import solve
from site_sections import GATE_STONE,GATE_AXIS
from projection_audit import expected

ROOT=Path(__file__).resolve().parents[1]
SOURCE='references/maps/school_identity.png'
LEGEND='湖南生物机电职业技术学院'
# Character dividers in the official transparent artwork and in the photograph.
# In two tight gaps a small number of touching pixels may be assigned to either side.
OFFICIAL=[60,214,353,457,605,779,910,1082,1236,1387,1543,1683,1830]
PHOTO=[767,814,847,871,907,949,980,1022,1058,1094,1132,1167,1210]
LEAN=.043
FRONT=.0125+.0015


def centres(mask,offset,partition):
    y,x=np.where(mask)
    x=x+offset[0]+.5
    y=y+offset[1]+.5
    result=[]
    for left,right in zip(partition,partition[1:]):
        char=(x>=left)&(x<right)
        if np.sum(char)<90:
            raise ValueError('题字缺少可见笔画 '+str((left,right)))
        result.append((np.mean(x[char]),np.mean(y[char])))
    return np.array(result)


def red_pixels(file):
    with Image.open(file) as img:
        assert img.size==(2000,1125)
        window=np.asarray(img.convert('RGB'))[870:930,755:1220].astype('int16')
    r,g,b=window.transpose(2,0,1)
    ink=(r>138)&(r-g>52)&(r-b>45)&(r>1.3*g)&(r>1.25*b)
    return centres(ink,(755,870),PHOTO),ink


def fit(out):
    pose=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))['gate_east']
    with Image.open(ROOT/SOURCE) as img:
        alpha=np.asarray(img.convert('RGBA'))[925:,:,3]
    original=centres(alpha>128,(0,925),OFFICIAL)
    measured,_=red_pixels(ROOT/pose['path'])
    unit=(original-[946,1020])/[1760,-1760]
    # Keep the camera, plane, letterforms, spacing and aspect ratio fixed.
    # Fit only the inscription's transverse centre, height and uniform scale.
    def positions(q):
        y,h,w=q
        return [(GATE_STONE+1.177-v*w*sin(LEAN)+FRONT*cos(LEAN),y+u*w,h+v*w*cos(LEAN)+FRONT*sin(LEAN)) for u,v in unit]
    def reproj(q):
        return np.array([expected(pose,xyz) for xyz in positions(q)])
    def diff(q):
        return reproj(q)-measured
    prior=[GATE_AXIS,2.065,10.46]
    q=solve(lambda p:diff(p).ravel(),prior,3).round(7).tolist()
    err0=np.linalg.norm(diff(prior),axis=1)
    err=np.linalg.norm(diff(q),axis=1)
    assert err.max()<1.1 and 9.5<q[2]<10.2
    out['eastTitle']={'centre':[GATE_STONE+1.177,q[0],q[1]],'span':q[2],'lean':LEAN,'front':FRONT}
    rows=[{'特征':'校名石 · '+c,'类别':'红色笔画重心','工程XYZ_m':np.asarray(pt).round(7).tolist(),
           '读图_px':m.round(5).tolist(),'投影_px':r.round(5).tolist(),'偏差_px':round(float(e),4)}
          for c,m,r,pt,e in zip(LEGEND,measured,reproj(q),positions(q),err)]
    record={'原片':pose['path'],'标准字形':SOURCE,'画幅':pose['size'],
            '方法':'以标准图样可见笔画的面积重心比对原片中红色笔画的重心。机位固定，各字共用一组平移和缩放参数。字形及字距比例不变。',
            '限制':'调整前指本精修版首次放置的 10.46 米题字，仅比较校方东门原片。遮挡、抗锯齿、石纹和相邻笔画分界均影响读数。未实测石材或题字尺寸。',
            '初次放置均差_px':round(float(err0.mean()),4),'校正后均差_px':round(float(err.mean()),4),
            '最大偏差_px':round(float(err.max()),4),'题字中心XYZ_m':out['eastTitle']['centre'],
            '整体宽度_m':q[2],'原片分隔横坐标_px':PHOTO,'同图特征':rows}
    (ROOT/'reports/东门校名题字复核.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
    print('东门题字重心',record['初次放置均差_px'],record['校正后均差_px'],'px')


def check_render(path):
    """Measure the actual forms in the rendered image, after lighting and filtering."""
    pose=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))['gate_east']
    target,a=red_pixels(ROOT/pose['path'])
    seen,b=red_pixels(path)
    delta=np.linalg.norm(target-seen,axis=1)
    assert delta.mean()<2 and delta.max()<4,(path,delta)
    def bounds(mask):
        y,x=np.nonzero(mask)
        return [int(x.min()+755),int(y.min()+870),int(x.max()+755),int(y.max()+870)]
    return {'范围':'东门 2000 × 1125 原片与相同尺寸的实际渲染，采用相同的红色筛选条件和分字范围。含光照、遮挡和抗锯齿影响。仅供同图检查。',
            '照片红字包围框_px':bounds(a),'渲染红字包围框_px':bounds(b),
            '各字可见重心偏差_px':dict(zip(LEGEND,delta.round(3).tolist())),
            '平均偏差_px':round(float(delta.mean()),3),'最大偏差_px':round(float(delta.max()),3)}
