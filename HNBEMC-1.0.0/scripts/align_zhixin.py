"""Pose of the south lawn photograph from measured details in the three wings."""
from pathlib import Path
from math import cos,sin,tan,atan2,hypot,radians
import json
import numpy as np
from PIL import Image
from align_courts import solve
from align_lida import view
from site_sections import XIN_BAYS,XIN_MARGIN,XIN_COPING,XIN_PORTAL,XIN_EAST
ROOT=Path(__file__).resolve().parents[1]

def measurements():
    buildings={b['id']:b for b in json.loads((ROOT/'data/buildings.json').read_text('utf8'))}
    wall=buildings[1318424868]
    west=buildings[1318424869]['points']
    east=buildings[1318424867]['points']
    def station(a,b):
        dx=b[0]-a[0];dy=b[1]-a[1]
        length=hypot(dx,dy)
        ux=dx/length;uy=dy/length
        return length,lambda u,z,d=0: (a[0]+ux*u+uy*d,a[1]+uy*u-ux*d,z)
    L,point=station(*wall['points'][1:3])
    _,right=station(*east[1:3])
    W,left=station(*west[2:4])
    mid,width,depth,top=XIN_PORTAL
    a=mid-width/2;b=mid+width/2
    features=[
      ('南翼西檐',point(0,XIN_COPING),(536,717)),
      ('南翼东檐',point(L,XIN_COPING),(1383,527)),
      ('西缘近地',point(0,.28),(526,963)),
      ('东缘近地',point(L,.28),(1435,947)),
      ('西楼梯间西上角',left(0,21.85,.281),(509,693)),
      ('西楼梯间东上角',left(W,21.85,.281),(568,677)),
      ('东楼梯间西上角',right(0,XIN_EAST[1],.33),(1376,463)),
      ('东楼梯间东上角',right(XIN_EAST[0],XIN_EAST[1],.33),(1577,412)),
      ('门廊西上角',point(a,top,depth),(610,789)),
      ('门廊东上角',point(b,top,depth),(908,745)),
      ('门廊东侧贴墙',point(b,top),(950,752)),
      ('门廊西柱脚',point(a,.65,depth),(604,964)),
      ('门廊东柱脚',point(b,.65,depth),(914,956))]
    # Midpoints of white lintels distinguish the brick piers from the vertical
    # aluminium mullions. Read the upper row, clear of the projecting portal.
    lintels=[(552,743),(582,737),(613,731),(647,724),(683,716),(726,708),(768,699),(813,690),
             (861,681),(916,670),(975,657),(1038,644),(1109,630),(1177,616),(1253,601),(1330,585)]
    assert len(lintels)==XIN_BAYS
    bay=(L-2*XIN_MARGIN)/XIN_BAYS
    features.extend((f'顶层窗楣 {i+1:02}',point(XIN_MARGIN+(i+.5)*bay,wall['height']-.964,.216),uv)
                    for i,uv in enumerate(lintels))
    return features

def align():
    with Image.open(ROOT/'references/campus_photos/zhixin.jpg') as photo:
        size=photo.size
        assert size==(2000,1331)
        focal=photo.getexif().get_ifd(34665).get(41989,18)
    features=measurements()
    uv=np.array([pt for _,_,pt in features])
    def project(p):
        return np.array([view(np.r_[p,0],at,size) for _,at,_ in features])
    def residual(c):
        return np.r_[(project(c)-uv).ravel(),(c[2]-1.72)*23,(c[5]-focal)*15,c[6]*2]
    cam=solve(residual,[-7,47,1.68,123,14,focal,-2],8)
    az,el=map(radians,cam[3:5])
    target=cam[:3]+np.array([cos(az),sin(az),tan(el)])*45
    fit=project(cam)
    err=np.linalg.norm(fit-uv,axis=1)
    assert 1.16<cam[2]<2.17 and 16<cam[5]<20 and np.mean(err)<13
    report={'照片':'references/campus_photos/zhixin.jpg','原图像素':size,'等效焦距_mm':focal,
        '方法':'按三块底图轮廓、侧翼退距、顶排 16 道白色窗楣和南门柱脚等估算。相机在草坪，方位自东轴逆时针计。高度与等效焦距采用软约束。',
        '相机_XYZ_方位角_仰角_焦距_横滚角':cam.round(6).tolist(),
        '南翼门框_轴距西端_宽_进深_顶高_m':XIN_PORTAL,
        '点数':len(uv),'平均像面偏差_px':round(float(err.mean()),3),'最大像面偏差_px':round(float(err.max()),3),
        '同图拟合记录':[{'特征':desc,'工程XYZ_m':np.round(at,5).tolist(),'读图点_px':pt,'投影点_px':q.round(2).tolist(),
                         '偏差_px':round(float(e),2)} for (desc,at,pt),q,e in zip(features,fit,err)],
        '限制':'侧翼高度、门厅与窗间距来自同张广角照片，植物遮挡和畸变会影响结果。像素仅用于检查同图拟合，不能换算为现场测量误差。'}
    (ROOT/'reports/知新楼照片拟合.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    return (tuple(cam[:3]),tuple(target),float(cam[5]),float(cam[6]))

if __name__=='__main__':print(align())
