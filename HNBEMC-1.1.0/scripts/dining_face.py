"""Front of the track-side dining hall. Local U points south, D points west.

Assume a fixed projection depth and estimate heights from the two faces
of station 53. This is a shared centre of perspective, not a stereo pair.
"""
from math import dist

ID=677620786
PIER=3.96
PIER_HALF=.304
PIER_BACK=1.621
FACE=2.211
FRONT=2.246
GRADE=.2425
PIER_TOP=9.539
SOFFIT=3.757
SIGN_BOTTOM=1.070
SIGN_TOP=3.967
SIGN_HALF=.313
HEAD_BOTTOM=3.943
HEAD_TOP=4.929
HEAD_FACE=2.179
SOUTH=12.110
BANNER_END=13.330
BANNER_FACE=2.235
BANNER_START=4.280
TITLE='学生食堂'
BANNER='立足绿色餐饮确保食品安全'
WORDS={-1:'经营餐饮力争先',1:'服务师生真到位'}
# Read at 800 x 800. These 8 end marks are used to estimate the vertical
# plaque spans. The signs can have rounded edges or uneven specular glints.
BADGES={'l':[(282,254),(314,267),(282,435),(314,434)],
        'b':[(428,265),(461,257),(428,433),(461,432)]}


def frame(points):
    a,b=points[:2]
    c,s=[(u-v)/dist(a,b) for u,v in zip(b,a)]
    x,y=[(u+v)/2 for u,v in zip(a,b)]
    def xyz(u,d,z):
        return (x+c*u+s*d,y+s*u-c*d,z)
    return xyz


def features(points):
    p=frame(points)
    return {
        '南侧标语柱脚':p(PIER,FACE,GRADE),'北侧标语柱脚':p(-PIER,FACE,GRADE),
        '檐口南端':p(SOUTH,HEAD_FACE,HEAD_BOTTOM),
        # North edge of the red hanging fascia, not the edge of the glass.
        '檐口北端':p(-BANNER_END,BANNER_FACE,HEAD_BOTTOM),
        '南侧标语柱上口':p(PIER,FRONT,SIGN_TOP),'北侧标语柱上口':p(-PIER,FRONT,SIGN_TOP),
    }


def refine(info,points,station,project):
    position=features(points)
    previous=info['特征点']
    info['站点拟合使用的原构造点']=previous
    info['原构造点平均像面差_px']=info['平均像面差_px']
    rows=[];errors=[]
    for q in previous:
        name=q['特征']
        xyz=position.get(name,q['位置_m'])
        pred=project(station,q['面'],xyz)
        diff=dist(pred,q['目读_px'])
        rows.append({**q,'位置_m':xyz,'投影_px':pred.round(2).tolist(),'差值长度_px':round(diff,2)})
        errors.append(diff)
    info['特征点']=rows
    info['平均像面差_px']=round(sum(errors)/len(errors),3)
    info['最大像面差_px']=round(max(errors),3)
    reads={}
    # Invert the fixed camera on the same trial plane for both sides.
    from math import sin,cos,radians
    a,b=points[:2]
    sx,sy=[(u-v)/dist(a,b) for u,v in zip(b,a)]
    mid=frame(points)(0,0,0)
    east,north,h,theta=station
    for side,marks in BADGES.items():
        az=radians(theta+(-90 if side=='l' else 0))
        samples=[]
        for x,y in marks:
            dx=400*cos(az)+(x-400)*sin(az)
            dy=400*sin(az)-(x-400)*cos(az)
            t=(FRONT-(east-mid[0])*sy+(north-mid[1])*sx)/(dx*sy-dy*sx)
            if t<=0:
                raise ValueError('影像与竖牌平面不相交')
            u=sx*(east+t*dx-mid[0])+sy*(north+t*dy-mid[1])
            z=h+(400-y)*t
            samples.append({'目读_px':[x,y],'沿墙_m':round(u,5),'相对Z_m':round(z,5)})
        reads[side]=samples
    info['竖牌取样']=reads
    info['竖牌读取说明']='按 53_l 和 53_b 逐侧读取上沿、下沿的左右端。保持原站点及姿态，以西立面向外推 2.246 m 的竖直平面求交。蓝底有镜面反光，转角与框边为目估。'
    info['校正说明']='保留七个旧构造点拟合的站点，改用新门廊六处实际模型位置复投同一批像素。柱脚取底座朝外一面中轴的地坪交点，柱顶取蓝牌上口，檐口北端取红色横幅下缘外角，南端取饰面端角。立面尺寸用于影像拟合，不能作为独立检查。门额保留通称，未用旧照认定现行食堂编号。'
