"""Library registration. Separate gallery cameras and a single VR station.

The 45_r photo predates the west cladding and sign. It constrains the
recess, opening, steps and pool axis, not the modern pattern on the wall.
"""
import json
from pathlib import Path
from math import radians,cos,sin,tan
import numpy as np
from PIL import Image
from align_courts import solve,project as cube
from align_lida import view
from site_sections import (POOL_CHORD,POOL_TIP,POOL_TOP,POOL_COLUMNS,POOL_COLUMN_X,
        WEST_TREAD,WEST_LANDING,WEST_RISE,WEST_HALF,WEST_CANOPY,WEST_GLASS)

ROOT=Path(__file__).resolve().parents[1]
VR={'library_front':('r','图书馆西门 · 旧门廊与拼花'),
    'library_pond':('l','图书馆西池 · 汀步与石柱'),
    'library_south':('b','西池南侧 · 致美楼北立面'),
    'library_north':('f','西池北侧 · 林下花台')}

def controls():
    east=[];west=[];vr=[]
    def pair(desc,x,d,z,modern,old=(None,None)):
        for sign,name,pt,older in zip((1,-1),('北','南'),modern,old):
            xyz=(x,62+sign*d,z)
            if pt:west.append((desc+name,xyz,pt))
            if older:vr.append(('r',desc+name,xyz,older))
    pair('外框顶角',68.105,30.339,29.4,[(134,234),(1426,222)])
    pair('外檐柱脚',68.105,30.339,.14,[None,None],[None,(743,411)])
    pair('中跨檐底',68.105,11.64,27.58,[(521,274),(1017,268)],[(193,23),(518,53)])
    pair('门廊外缘柱脚',68.14,16.42,.14,[None,None],[(103,422),(588,423)])
    pair('门廊内缘柱脚',68.14,11.93,.14,[None,None],[(175,423),(530,422)])
    pair('门廊柱顶',68.14,11.93,29.4,[None,None],[(179,2),(529,37)])
    pair('玻璃顶角',75.59,7.38,WEST_GLASS,[(625,433),(914,432)],[(276,174),(437,184)])
    pair('雨棚上沿',65.225,11.23,WEST_CANOPY,[(498,563),(1040,563)],[(175,227),(530,241)])
    pair('雨棚下沿',65.24,11.23,WEST_CANOPY-2.04,[(498,617),(1041,617)])
    pair('台阶前缘',WEST_TREAD,WEST_HALF,.153,[(592,888),(935,891)],[(247,426),(466,426)])
    pair('台阶上沿',WEST_LANDING,WEST_HALF,WEST_RISE,[(624,777),(906,781)],[(281,366),(434,366)])
    pair('门框下缘',75.44,3.11,WEST_RISE+.026,[(704,782),(828,782)],[(325,368),(391,368)])
    west.append(('弧池中心线', (POOL_TIP,62,POOL_TOP),(757,936)))
    vr.extend([('l','弧池近缘',(POOL_TIP,62,POOL_TOP),(325,621)),
               ('l','弧池远缘',(POOL_CHORD,62,POOL_TOP),(340,448))])
    for i,(desc,side,sign,j,old,new) in enumerate([
            ('内柱','l',1,0,(519,393),(452,848)),('内柱','l',-1,0,(156,393),(1053,852)),
            ('中柱','l',1,1,(677,405),(162,883)),('中柱','b',-1,1,(766,410),(1347,886)),
            ('外柱','b',-1,2,(645,417),None)]):
        d,z=POOL_COLUMNS[j];xyz=POOL_COLUMN_X,62+sign*d,z
        title=('北' if sign>0 else '南')+desc
        if new:west.append((title,xyz,new))
        vr.append((side,title,xyz,old))
    def book(desc,x,d,z,pts):
        for s,name,p in zip((-1,1),('南','北'),pts):
            east.append((desc+name,(x,62+s*d,z),p))
    book('檐角外',119.16,30.46,29.972,[(688,537),(1265,538)])
    book('檐角内',119.16,11.19,29.972,[(868,537),(1087,538)])
    book('雨棚檐沿',121.7,8.24,7.087,[(901,756),(1055,756)])
    book('雨棚柱脚',121.68,8.12,.17,[(899,823),(1056,823)])
    book('中跨檐沿',112.85,11.19,26.52,[(872,570),(1085,570)])
    east.extend([('雕塑最高处',(171.043,62,7.014),(974,787)),
                 ('雕塑台基前端',(172.015,62,.72),(979,885))])
    book('花坛西端',190,11.44,.436,[(769,930),(1177,930)])
    book('花坛东端',243.5,10.55,.436,[(349,1457),(1607,1454)])
    east.extend([('南侧果皮箱',(229.41,55.236,.123),(722,1177)),
                 ('北侧果皮箱',(234.524,69.283,.123),(1298,1250)),
                 ('花坛南灯',(242.36,56.98,.559),(689,1407)),('花坛北灯',(242.36,66.27,.559),(1215,1403))])
    return west,east,vr

def align():
    poses={}
    report={'方法':'近期校方照片与旧全景 45 联合判读。旧全景采用同一站点和正交的四个朝向。按照檐底、柱脚、双层雨棚、楼梯、石柱和池岸确定相对位置，东面另按入口和广场对位。',
        '限制':'墙面、屋盖及门头在改造中有变化，以近期照片为准。照片中量取的特征也用于推定模型，拟合偏差只说明图像内的一致性。相机参数为局部米制位置、方位角及可选的俯仰角、水平等效焦距、横滚角、纵横偏移。'}
    west,east,vr=controls()
    def describe(key,cam,rows,fit):
        delta=np.linalg.norm(fit-np.array([q[-1]for q in rows]),axis=1)
        assert delta.mean()<12 and delta.max()<30,(key,delta)
        report[key]={'机位参数':cam.round(7).tolist(),'控制点数':len(delta),'平均像面偏差_px':round(float(delta.mean()),3),
          '最大像面偏差_px':round(float(delta.max()),3),
          '同图拟合记录':[{'特征':' '.join(row[:-2]),'工程XYZ_m':row[-2],'读图_px':row[-1],
                    '投影_px':pt.round(2).tolist(),'差值_px':round(float(e),2)}for row,pt,e in zip(rows,fit,delta)]}
    for key,title,points,init,pri in [
        ('library_west','图书馆西侧',west,[14.6,62,1.97,1.25,14.9,30,0,0,0],[2,10,33,7,4,16,10,400,500]),
        ('library_east','东广场与图书馆',east,[266.8,62,12.9,180,-2.24,25.05,0,0,.011],[12,9,15,7,7,9,5,1040,1127])]:
        path=f'references/campus_photos/{key}.jpg'
        with Image.open(ROOT/path) as photo:size=photo.size
        observed=np.array([p for _,_,p in points])
        def project(c):
            return np.array([view(c[:8],x,size)for _,x,_ in points])-[size[0]*c[8],0]
        def residual(c):
            return np.r_[(project(c)-observed).ravel(),(c-init)*pri]
        cam=solve(residual,init,8.5)
        describe(key,cam,points,project(cam))
        a,b=map(radians,cam[3:5]);pos=cam[:3]
        target=pos+50*np.array([cos(a),sin(a),tan(b)])
        poses[key]=((title,pos.tolist(),target.tolist(),float(cam[5])),
            dict(path=path,kind=f'按近期照片 {len(points)} 处立面与广场特征估计，比例与距离待核',
                 roll_degrees=float(cam[6]),shift_y=float(cam[7]),shift_x=float(cam[8])))
    observed=np.array([q[-1]for q in vr])
    def pano(c):return np.array([cube(c,f,xyz) for f,_,xyz,_ in vr])
    c=solve(lambda p:np.r_[(pano(p)-observed).ravel(),(p[2]-1.714)*42],[39.15,62.15,1.66,-96.1],9)
    describe('全景45',c,vr,pano(c))
    for key,(side,title) in VR.items():
        angle=radians(c[3]+{'l':-90,'r':90,'b':0,'f':180}[side])
        target=c[:3]+35*np.array([cos(angle),sin(angle),0])
        path=f'references/panoramas/45_{side}.jpg'
        with Image.open(ROOT/path) as im:assert im.size==(800,800)
        poses[key]=((title,c[:3].tolist(),target.tolist(),18.),
            dict(path=path,kind=f'旧全景 45_{side}，四面共用池畔视点，建筑外观以改造后的图集为准'))
    (ROOT/'reports/图书馆两侧照片及全景复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    return poses

if __name__=='__main__':print(*align())
