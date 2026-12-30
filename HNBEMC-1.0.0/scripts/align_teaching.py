"""Photo poses in the older teaching precinct, based on measured proportions."""
from math import radians,tan,sin,cos
def register():
    views={}
    def add(key,title,x,y,z,a,b,f,roll,shift,method):
        x2=x+40*cos(radians(a));y2=y+40*sin(radians(a));z2=z+40*tan(radians(b))
        views[key]=((title,(x,y,z),(x2,y2,z2),f),dict(roll_degrees=roll,shift_y=shift,kind=method))
    add('academic2','二教学楼',-340.599,107.156,19.643,63.429,-.843,24.062,.221,-.020437,
        '按西侧楼梯间、五道连廊、天线和东翼墙角估计，保留原航拍参数供查阅')
    add('academic1','一教学楼',-220.061,72.943,1.983,92.898,31.873,17.437,.609,-.11368,
        '按檐角、入口四柱和中央窗间墙估计，手机广角照片存在透视差异')
    add('boda','博达楼',-324.11,76.458,1.746,91.494,20.244,20.941,.325,.00633,
        '按近期门额、门柱和窗列取景，楼顶金字结合旧全景 54 重建')
    from align_service import align as hall
    views['service_hall']=hall()
    add('boda_yard','博达楼前坪',-323.55,77.365,1.706,96.331,.03,18,0,0,
        '校方旧全景 54 右面，中央入口和屋顶字架为参照，门额采用近期楼名')
    add('academic1_yard','一教学楼门廊',-219.311,76.418,1.706,77.291,0,18,0,0,
        '校方旧全景 49 左面，按门柱和道路中线估计')
    return views
