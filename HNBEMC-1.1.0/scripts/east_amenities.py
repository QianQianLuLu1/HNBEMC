"""Building 10 forecourt and the four public lakeside platforms.
The positions and capacities follow the approved plan. Fixtures are indicative.
"""
from kit import *
import json
from random import Random
COL='和实广场南｜景观湖与公寓场地'
SRC={'图示位置':'data/plan_readings.json','标注':'按批后图读线，设施外观、用材、车位标识、种植和高度均为估计。'}

def building(n):return '10号公寓｜'+n
def site(n):return '景观湖｜'+n
def rectangle(r):
    a,b,c,d=r
    return [(a,b),(c,b),(c,d),(a,d)]

def bay_limits(foot,count,horizontal):
    x,y,u,v=foot
    for i in range(count):
        if horizontal:yield [x+i*(u-x)/count,y,x+(i+1)*(u-x)/count,v]
        else:yield [x,y+i*(v-y)/count,u,y+(i+1)*(v-y)/count]

def plank(x,y,z,w,h,d,m,rot=0):
    box(x,y,z+d/2,w,h,d,m,rot)

def yard(data,stage):
    from buildings import Wall
    from apartment import R,T
    a=data['site'];r=a['楼梯间']
    group(building('西侧出地面楼梯间'),COL,{**SRC,'基底面积_m2':19.84,'设计地上层数':1})
    slab(rectangle(r),-.063,3.535,R)
    slab(rectangle(r),3.535,3.68,'terrace')
    for i,(p,q) in enumerate(zip(rectangle(r),rectangle(r)[1:]+rectangle(r)[:1])):
        f=Wall(p,q);m=f.L/2
        f.band(.24,.086,.44,'granite')
        f.band(3.578,.326,.22,T)
        f.band(3.84,.171,.32,R)
        f.band(4.044,.219,.088,'creamParapet')
        if not i:
            f.pane(m,.056,1.438,1.882,2.298,2,'brushed','glass3')
            f.block(m,.528,2.826,2.407,1.132,.131,'silver')
            for j in range(3):f.block(m,.155+j*.317,.029+(3-j)*.046,2.458,.315,(3-j)*.092,'granite')
        elif i==2:
            for j in range(11):f.block(m,.059,1.411+j*.106,2.12,.129,.069,'steel')
        else:
            for h in (-1,1):f.pane(m+h*1.496,.061,2.083,1.545,1.071,3,'brushed','glass2')
    # A paved outdoor pad with low seatwalls. Keep the middle and entry clear.
    x,y,u,v=a['室外活动区'];cx=(x+u)*.5;cy=(y+v)*.5
    group(building('室外活动区与坐凳'),COL,SRC)
    plank(cx,cy,.029,u-x-.064,v-y-.068,.012,'courtPaver')
    for j in range(3):
        xx=x+(j+1)*(u-x)/4
        box(xx,cy,.043,.016,v-y-.122,.004,'inlay')
    for j in range(2):
        yy=y+(j+1)*(v-y)/3
        box(cx,yy,.043,u-x-.127,.017,.004,'inlay')
    for xx,yy in ((x+2.71,y+.605),(u-2.71,y+.605),(u-2.71,v-.605)):
        bench(xx,yy,.041,0)
    group(building('北侧消防登高场地边线'),COL,SRC)
    x,y,u,v=a['登高场地']
    for yy in (y+.174,v-.174):
        box((x+u)/2,yy,.0445,u-x-.248,.107,.005,'safetyYellow')
    for xx in (x+.174,u-.174):
        box(xx,(y+v)/2,.0445,.107,v-y-.46,.005,'safetyYellow')
    for i in range(35):
        p=x+.68+i*(u-x-1.77)/34
        for s in (-1,1):
            bar((p,(v-.23 if s==1 else y+.23),.044),(p+.46,(v-.76 if s==1 else y+.76),.044),
                .084,.004,'safetyYellow')
    # Charger cabinets stand behind the curb on the pedestrian surface.
    # Painted lines are separate from the paved top and raised by 2.5 mm.
    for ev,name,num in ((True,'充电位',12),(False,'普通位',7)):
        x,y,u,v=a[name]
        group(building(name+'白线与挡车器'),COL,{**SRC,'规划车位数':num})
        for j in range(num+1):
            if ev:
                box(x+.045+(u-x-.09)*j/num,(y+v)/2,.0445,.082,v-y-.136,.005,'roadline')
            else:
                box((x+u)/2,y+.045+(v-y-.09)*j/num,.0445,u-x-.136,.082,.005,'roadline')
        bays=list(bay_limits(a[name],num,ev))
        for j,(l,b,r,t) in enumerate(bays):
            mid=(l+r)*.5;center=(b+t)*.5
            if ev:
                box(mid,b+.151,.0445,r-l-.19,.081,.005,'roadline')
                # White lightning flash in the centre of a green disc.
                cyl(mid,t-.807,.045,.485,.006,'bayGreen',24)
                bolt=[(-.052,.332),(.164,.332),(.018,.073),(.191,.073),(-.183,-.335),
                      (-.043,-.014),(-.205,-.014)]
                slab([(mid+dx,t-.807+dy)for dx,dy in bolt],.048,.052,'roadline')
            else:box(r-.151,center,.0445,.081,t-b-.19,.005,'roadline')
            for s in (-1,1):
                xx,yy=(mid+s*.728,b+.782)if ev else(r-.783,center+s*.728)
                box(xx,yy,.094,.458,.144,.104,'stopRubber',0 if ev else pi/2)
                for sign in (-1,1):
                    a0=.114*sign
                    box(xx+a0*ev,yy+a0*(not ev),.148,.102,.118,.008,'safetyYellow',0 if ev else pi/2)
        if ev:
            group(building('充电设备与防撞柱'),COL,{**SRC,'充电车位':num,'充电设备':'一位一台示意，数量与型号待核'})
            for j,(l,b,r,t) in enumerate(bays):
                charger((l+r)*.5,b-.596)
        if stage=='final':
            from mobility import sedan
            for j,color in ([(0,'#233441'),(5,'white'),(7,'#647679'),(8,'white')]if ev else[(1,'#B7C1BE'),(4,'#6E2428')]):
                l,b,r,t=bays[j]
                group(building(name+str(j+1)+'配景车辆'),COL,{**SRC,'停车位':name+str(j+1)})
                sedan((l+r)/2-(0 if ev else .18),(b+t)/2+(.184 if ev else 0),color,yaw=pi/2 if ev else pi,z0=.040)
    for key,n in (('非机动车区',20),('自行车区',14)):
        x,y,u,v=a[key];y+=.42
        group(building(key+'与钢制车架'),COL,SRC)
        for yy in (y+.12,v-.138):box((x+u)/2,yy,.032,u-x-.193,.068,.006,'roadline')
        for j in range(n+1):
            xx=x+.284+(u-x-.568)*j/n
            box(xx,(y+v)*.5,.032,.069,v-y-.361,.006,'roadline')
            if j%2==0:
                for yy in (y+.666,v-.405):
                    cyl(xx,yy,.406,.028,.754,'brushed',10)
                    cyl(xx,yy,.051,.081,.045,'steel',12)
                beam((xx,y+.666,.783),(xx,v-.405,.783),.028,'brushed',10)
    flush()

def charger(x,y):
    plank(x,y,.029,.628,.47,.114,'granite')
    plank(x,y,.143,.225,.179,.752,'steel')
    plank(x,y,.895,.509,.289,.693,'white')
    plank(x,y+.151,.939,.448,.024,.609,'stopRubber')
    plank(x,y+.168,1.29,.309,.022,.153,'glass2')
    plank(x,y+.19,1.182,.104,.026,.019,'bayGreen')
    for s in (-1,1):
        cyl(x+.49*s,y+.194,.363,.059,.67,'safetyYellow',10)
        cyl(x+.49*s,y+.194,.55,.061,.078,'stopRubber',10)
    coords=[(.11,.93),(.19,.54),(.24,.368),(.316,.295),(.391,.366),(.42,.5),(.414,.849),(.30,1.09)]
    for (u,z),(v,h) in zip(coords,coords[1:]):
        beam((x+u,y+.132,z),(x+v,y+.132,h),.021,'stopRubber',7)

def bench(x,y,z,rot):
    def board(u,v,h,w,d,a,m):
        box(x+u*cos(rot)-v*sin(rot),y+u*sin(rot)+v*cos(rot),z+h,w,d,a,m,rot)
    for u in (-.937,.937):
        board(u,0,.169,.212,.46,.338,'granite')
        board(u,0,.369,.196,.591,.062,'steel')
    for k in range(5):board(0,(k-2)*.122,.435,2.44,.109,.07,'wood')

def rail(p,q,z):
    n=math.ceil(dist(p,q)/1.51)
    def at(t,h):return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,z+h)
    for i in range(n+1):
        cyl(*at(i/n,.513),.041,1.026,'steel',12)
        cyl(*at(i/n,.029),.084,.058,'brushed',12)
    for h,r,mat in ((.23,.012,'silver'),(.43,.012,'silver'),(.633,.012,'silver'),(.835,.012,'silver'),(1.061,.047,'wood')):
        beam(at(0,h),at(1,h),r,mat,12)

def platforms(data,stage):
    d=data['decks']
    mat='pondBoard' if stage!='white' else 'clay'
    height=.172
    for k in ('北台','北台接引','西平台','东平台','南平台'):
        r=d[k];x,y,u,v=r;xm=(x+u)/2;ym=(y+v)/2
        group(site(k+'面层'),COL,SRC)
        pits=d['树池'] if k=='西平台' else []
        holes=[rectangle((a-1.497,b-1.497,a+1.497,b+1.497))for a,b in pits]
        slab(rectangle(r),.011 if k=='北台' else -.027,height,mat,holes)
        if stage=='white':continue
        group(site(k+'侧缘与休息设施'),COL,SRC)
        if k=='北台':
            # Deck over the water, piles only at the overhanging end.
            for i in range(7):
                xx=x+.64+i*(u-x-1.28)/6
                cyl(xx,y+.727,-.592,.145,1.202,'granite',16)
                box(xx,y+.727,-.089,.504,.504,.20,'stone')
            rail((x+.128,y+.148),(u-.128,y+.148),height)
            for xx in (x+.128,u-.128):rail((xx,y+.43),(xx,v-.35),height)
            for xx in (x+3.43,x+7.394):bench(xx,v-1.53,height,0)
            bench(u-.948,v-2.065,height,pi/2)
        elif k=='西平台':
            for a,b in pits:
                x0,y0=a-1.497,b-1.497
                slab(rectangle((x0,y0,a+1.497,b+1.497)),0.,.356,'stoneCourse',
                     [rectangle((a-1.193,b-1.193,a+1.193,b+1.193))])
                plank(a,b,.0,2.386,2.386,.286,'dirt')
                for sg in (-1,1):
                    plank(a,b+sg*1.343,.356,2.984,.29,.058,'granite')
                    plank(a+sg*1.343,b,.356,.29,2.376,.058,'granite')
            for yy in (y+2.73,v-2.73):bench(u-1.511,yy,height,pi/2)
        elif k=='东平台':
            for yy in (y+3.117,v-3.117):bench(u-1.29,yy,height,pi/2)
        elif k=='南平台':
            for xx in (x+2.41,u-2.41):bench(xx,y+1.428,height,0)
        if k!='北台接引':
            for xx in (x+.373,u-.373):
                for yy in (y+.416,v-.416):
                    plank(xx,yy,height,.139,.139,.574,'steel')
                    plank(xx,yy,height+.574,.146,.146,.116,'frost')
                    plank(xx,yy,height+.69,.167,.167,.034,'steel')
    flush()

def build(stage):
    data=json.loads((ROOT/'data/east_plan.json').read_text('utf8'))
    if stage=='white':
        group(building('西侧出地面楼梯间'),COL,SRC)
        slab(rectangle(data['site']['楼梯间']),0.,4.088,'clay')
    else:
        from finishes import course
        from apartment import finishes
        finishes()
        course('pondBoard','#926F50','#AF8A68','#47352C',2.42,.141,.006,False,.5,.57)
        course('courtPaver','#B99983','#C8B7A4','#786D61',.394,.197,.006,False,.5)
        addmat('safetyYellow','#EEC464',.67)
        addmat('stopRubber','#25292C',.78)
        addmat('bayGreen','#3F8474',.73)
        yard(data,stage)
    platforms(data,stage)
    import pond_garden
    pond_garden.build(data,stage)

def grove():
    from trees import tree,bush
    data=json.loads((ROOT/'data/east_plan.json').read_text('utf8'))
    import pond_garden
    pond_garden.grove(data)
    for i,(x,y) in enumerate(data['decks']['树池']):
        ob=tree(x,y,(8.621,7.567,7.923,8.349)[i],'green',.286)
        ob['依据']='景观湖西平台树池中心。树种、冠幅与高度估计。'
        ob.scale.x*=.8;ob.scale.y*=.79
        for j in range(8):
            a=tau*j/8+.12
            bush(x+.857*cos(a),y+.857*sin(a),.39,.44,.286,'green')
