"""校方东门正面照。用不同景深的参照点复核广场进深与弧带。
图集没有该照片的焦距记录。坐标、尺寸是图像拟合后的建模参数。
"""
from pathlib import Path
from math import cos,sin,radians,hypot
import json
import numpy as np
from PIL import Image
from align_courts import solve
from align_lida import view
from site_sections import (GATE_X,GATE_PIER,GATE_ORB,GATE_ROOM,GATE_TABLET,GATE_LIGHTS,
    GATE_FLOOR,GATE_ARCS,GATE_ARC_X,LIB_AXIS,TOWER,TOWER_RIM,
    GATE_AXIS,GATE_STONE,ROOM_IN,ROOM_OUT,ROOM_SLOPE)

ROOT=Path(__file__).resolve().parents[1]
SIZE=(2000,1125)
RINGS=(
    ((648,914),(591,930),(534,950),(488,970),(451,990),(427,1005),(408,1020),
     (386,1040),(368,1060),(355,1080),(345,1120),(1390,930),(1452,950),(1498,970),
     (1534,990),(1556,1005),(1575,1020),(1596,1040),(1611,1060),(1622,1080),(1629,1100)),
    ((733,869),(661,880),(610,887),(554,900),(494,914),(436,930),(374,950),
     (318,970),(270,990),(237,1005),(205,1020),(181,1030),(1284,873),(1609,950),
     (1672,970),(1720,990),(1753,1005),(1783,1020),(1801,1030),(1817,1042)))

def controls():
    q,w,h=GATE_PIER
    z,r=GATE_ORB
    guard,width,top=GATE_ROOM
    mx,mw,mh=GATE_TABLET
    near=[];mid=[];far=[]
    inset=.339
    flare=inset*(1+ROOM_SLOPE**2)**.5
    def pair(group,desc,x,d,level,points):
        for s,tag,uv in zip((-1,1),('南','北'),points):
            group.append((desc+tag,(x,(LIB_AXIS if group is far else GATE_AXIS)+s*d,level),uv))
    pair(far,'图书馆双翼外檐',119.16,30.46,29.972,[(887,561),(1165,560)])
    pair(far,'图书馆入口',121.68,8.12,.17,[(987,708),(1061,708)])
    pair(far,'图书馆雨棚',121.7,8.24,7.087,[(987,677),(1061,677)])
    far.append(('水塔',(*TOWER,TOWER_RIM),(733,591)))
    pair(mid,'柱脚外缘',GATE_X+w*.5,q+w*.5,.09,[(809,783),(1227,788)])
    pair(mid,'柱脚内缘',GATE_X+w*.5,q-w*.5,.09,[(864,783),(1172,788)])
    pair(mid,'柱帽内缘',GATE_X+w*.5,q-w*.5,h,[(864,669),(1172,670)])
    pair(mid,'柱帽外缘',GATE_X+w*.5,q+w*.5,h,[(809,669),(1227,670)])
    pair(mid,'白球顶部',GATE_X,q,z+r,[(839,620),(1194,620)])
    pair(mid,'门房外角',ROOM_OUT,guard+width/2,GATE_FLOOR,[(530,790),(1518,793)])
    pair(mid,'门房内角',ROOM_IN,guard-width/2,GATE_FLOOR,[(723,786),(1316,788)])
    pair(mid,'门房外檐',ROOM_OUT+flare+inset*ROOM_SLOPE,guard+width/2+.339,top,[(521,702),(1527,703)])
    pair(mid,'门房内檐',ROOM_IN+flare-inset*ROOM_SLOPE,guard-width/2-.339,top,[(728,702),(1308,701)])
    pair(mid,'赋碑顶',mx-.545,mw-.21,mh,[(948,748),(1086,751)])
    pair(mid,'赋碑底',mx+.758,mw,.092,[(946,784),(1087,786)])
    near.extend([('校名石南端',(GATE_STONE+1.137,GATE_AXIS-6.328,.878),(724,947)),
                 ('校名石北端',(GATE_STONE+1.137,GATE_AXIS+6.342,.878),(1258,953)),
                 ('校名石中心脊',(GATE_STONE+1.102,GATE_AXIS,3.35),(989,840)),
                 ('草坪前缘',(GATE_STONE+7.974,GATE_AXIS,.866),(994,1071))])
    for i,uv in enumerate([(768,965),(862,967),(962,965),(1052,968),(1149,971),(1244,972)]):
        near.append((f'照明灯{i+1}',(*GATE_LIGHTS[i],1.013),uv))
    return near,mid,far

def project(c,p):
    return view(c[:8],p,SIZE)-np.array([c[8]*SIZE[0],0])

def ground(c,uv,height=.084):
    x,y,z,az,b,lens,t,shift,dx=c
    a,b,t=np.deg2rad((az,b,t))
    u,v=((np.array(uv)-np.array(SIZE)/2+[2000*dx,-2000*shift])*36/(lens*2000)).T
    r=u*cos(t)+v*sin(t);d=-u*sin(t)+v*cos(t)
    dist=(height-z)/(sin(b)-d*cos(b))
    depth=dist*(cos(b)+d*sin(b))
    return np.column_stack((x+cos(a)*depth+sin(a)*r*dist,y+sin(a)*depth-cos(a)*r*dist))

def arc(c):
    for uv,(radius,_) in zip(RINGS,GATE_ARCS):
        xy=ground(c,uv)
        offset=np.linalg.norm(xy-[GATE_ARC_X,GATE_AXIS],axis=1)-radius
        yield (xy,offset)

def align():
    with Image.open(ROOT/'references/campus_photos/gate_east.jpg') as im:
        assert im.size==SIZE
    groups=controls()
    init=[328.2,63.901,7.44,181.419,.29,17.58,.138,.0503,-.0031]
    def residual(c):
        errors=[(project(c,p)-uv)*w for g,w in zip(groups,(.84,1.,.92)) for _,p,uv in g]
        prior=(c-init)*[6,4,8,2,11,6,6,210,170]
        return np.r_[np.array(errors).ravel(),*[err*17 for xy,err in arc(c)],prior]
    c=solve(residual,init,8.)
    rec={'参照':'references/campus_photos/gate_east.jpg','尺寸_px':SIZE,
        '方法':'以批后总图门卫室、合计面积与门柱位置约束平面，以图书馆外檐、水塔和照片石带估计前坪和镜头。按单独拟合试算结果固定门柱和景石参数，见 site_sections.py。再以同样的 39 处读数和 41 处圆带读数拟合镜头。',
        '限制':'照片无焦距元数据。按广场共面估计，未实测坡度与进深。控制点参与建模，图像偏差不等于独立测绘精度。远端图书馆入口与近处广场不能完全同时对齐。',
        '机位_XYZ_方位_俯仰_焦距_横滚_纵移_横移':c.round(7).tolist()}
    for title,rows in zip(('近景校名石与花池','中景门柱与门房','远景图书馆与水塔'),groups):
        error=[np.linalg.norm(project(c,p)-uv) for _,p,uv in rows]
        rec[title]={'对照点数':len(rows),'平均像面偏差_px':round(float(np.mean(error)),3),
                    '最大像面偏差_px':round(float(max(error)),3),'对照点':[
            dict(目标=name,位置_m=np.round(p,4).tolist(),读图_px=uv,投影_px=project(c,p).round(2).tolist())
            for name,p,uv in rows]}
    for i,(xy,err) in enumerate(arc(c)):
        rec[('内圈','外圈')[i]]={'取点数':len(err),'读图_px':RINGS[i],'地面回投_m':xy.round(4).tolist(),
            '拟合半径_m':GATE_ARCS[i][0],'回投与拟合圆的径向平均差_m':round(float(np.mean(abs(err))),3)}
    (ROOT/'reports/东门广场照片拟合.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),'utf8')
    x,y,z,a,b,lens,roll,sy,sx=c
    u,v=radians(a),radians(b)
    target=(x+120*cos(u)*cos(v),y+120*sin(u)*cos(v),z+120*sin(v))
    return (('东门广场',c[:3].tolist(),target,lens),
            dict(roll_degrees=roll,shift_y=sy,shift_x=sx,kind='校名石、门柱及图书馆等 39 处参照和 41 处石带读数，广场进深与高程待核'))
if __name__=='__main__':
    print(align())
