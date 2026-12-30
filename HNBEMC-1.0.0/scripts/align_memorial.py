"""Register the separate school photograph with the Zhixin south elevation.
Retain the sculpture, steps and platform as explicit estimates in metres.
"""
import json
from math import sin,cos,tan,radians
import numpy as np
from PIL import Image
from align_courts import solve
from align_lida import view
from align_zhixin import measurements,ROOT
from site_sections import ZHOU_XY,ZHOU_Z,ZHOU_BASE,ZHOU_STELE,ZHOU_HEIGHT,ZHOU_PAVING

def controls():
    data=measurements()
    # The tall foreground camphor obscures the easternmost bay.
    lintels=[(743,612),(760,605),(777,597),(797,589),(818,585),(840,573),(865,565),(892,555),
        (920,545),(953,533),(988,519),(1027,505),(1073,488),(1120,474),(1174,448)]
    indices=[(0,(735,585)),(2,(734,803)),(4,(730,563)),(5,(762,549)),(8,(754,660)),
             (9,(919,614)),(10,(971,619)),(11,(752,798)),(12,(917,801))]
    building=[(*data[i][:2],u)for i,u in indices+list(enumerate(lintels,13))]
    x,y=ZHOU_XY
    depth,half,b=ZHOU_BASE
    s,w,z=ZHOU_STELE
    a,l,c,r=ZHOU_PAVING
    def p(dx,dy,h=0):return (x+dx,y+dy,ZHOU_Z+h)
    statue=[
       ('座脚南',p(depth,-half),(414,932)),('座脚北',p(depth,half),(650,924)),
       ('座背南',p(-depth,-half),(398,916)),
       ('底座南上角',p(depth,-half,b),(414,900)),('底座北上角',p(depth,half,b),(650,894)),
       ('碑面南脚',p(s,-w,b),(471,891)),('碑面北脚',p(s,w,b),(594,888)),
       ('碑面南肩',p(s,-w,z),(474,740)),('碑面北肩',p(s,w,z),(596,741)),
       ('像顶',p(.028,0,ZHOU_HEIGHT),(532,626)),
       ('铺地西南',(a,l,ZHOU_Z-.009),(157,913)),('铺地西北',(a,r,ZHOU_Z-.009),(750,896)),
       ('铺地东南',(c,l,ZHOU_Z-.009),(112,984)),('铺地东北',(c,r,ZHOU_Z-.009),(943,947))]
    return building,statue

def align():
    path='references/campus_photos/bust.jpg'
    with Image.open(ROOT/path) as im:
        assert im.size==(1789,1279)
        size=im.size
    building,statue=controls()
    points=building+statue
    uv=np.array([p[-1]for p in points])
    initial=[22.47,58.45,1.865,153,5,26,0]
    def predict(c):return np.array([view(np.r_[c,0],p,size)for _,p,_ in points])
    def err(c):
        return np.r_[(predict(c)-uv).ravel(),(c-initial)*[1.68,.85,21,0,0,.24,.5]]
    cam=solve(err,initial,6)
    fit=predict(cam)
    delta=np.linalg.norm(fit-uv,axis=1)
    assert delta.mean()<9 and delta.max()<28
    report={'照片':path,'原图像素':size,'铜像位置_m':ZHOU_XY,'正面':'东向',
       '方法':'先以知新楼南翼可见窗楣、门廊和西楼梯间估算机位，再依据碑身、座脚和铺地边缘，按正交台座拟合位置并复算机位。',
       '限制':'地面标高、铜像大小和相机高度互相关联。单张照片不提供实测尺度。原图中的活动人员、旗帜未建模。铭文小字只保留照片可见的金色笔画分布。',
       '相机_XYZ_方位角_仰角_焦距_横滚角':cam.round(6).tolist(),
       '知新楼特征数':len(building),'铜像及铺地特征数':len(statue),
       '平均像面偏差_px':round(float(delta.mean()),3),'最大像面偏差_px':round(float(delta.max()),3),
       '同图拟合记录':[{'特征':desc,'工程XYZ_m':np.round(at,5).tolist(),'读图点_px':pt,'投影点_px':q.round(2).tolist(),
                       '偏差_px':round(float(e),2)} for (desc,at,pt),q,e in zip(points,fit,delta)]}
    (ROOT/'reports/知新楼草坪与铜像复核.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    a,b=map(radians,cam[3:5])
    return cam[:3].tolist(),(cam[:3]+50*np.array([cos(a),sin(a),tan(b)])).tolist(),float(cam[5]),float(cam[6])
if __name__=='__main__':print(align())
