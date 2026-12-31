"""World-coordinate checks for the approved drawing, carried out on a reopened save."""
from math import dist,cos,sin
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]

def verify(compare,Part,apt):
    import bpy
    from pond_garden import plaza_polygons,DECK,steps
    def read(f):return json.loads((ROOT/f).read_text('utf8'))
    data=read('data/east_plan.json');a=data['site'];g=data['garden'];d=data['decks']
    note={'量取方式':'重开存档，使用世界坐标顶点、法向、材质及树干原点。容差仅用于模型构建一致性复查。'}
    def short(values):return [round(float(q),5)for q in values]
    def bounds(part):
        (x,u),(y,v),(z,w)=part.extent()
        return short((x,y,u,v,z,w))
    def plan(name):return Part('10号公寓｜'+name)
    def bank(name):return Part('景观湖｜'+name)
    def faces(part,mat,z,axis=None,length=None,sides=4):
        rows=[]
        for p,size in part.horizontal(mat,sides):
            if abs(p[2]-z)>.00023:continue
            if axis is not None and abs(size[axis]-length)>.00033:continue
            rows.append(short((*p[:2],*size[:2])))
        return rows
    def agree(name,actual,reference):
        compare(name+'数量',[len(actual)],[len(reference)],'个',0)
        error=max(max(min(dist(p,q)for q in b) for p in a) for a,b in ((actual,reference),(reference,actual)))
        compare(name+'最大偏移',[error],[0])
    def bottom(part,z):
        out=[]
        for f in part.ob.data.polygons:
            if f.normal.z>-.999:continue
            t=[part.points[i] for i in f.vertices]
            if all(abs(p.z-z)<.0001 for p in t):out.append([short(p.xy)for p in t])
        assert out
        return out
    def measured_area(faces):
        return sum(abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(t,t[1:]+t[:1])))*.5 for t in faces)
    # A closed shell's downward faces identify the external wall without
    # counting balcony overhangs. No Blender custom dimensions are read.
    building=Part(apt.name.removeprefix('SM_'))
    stair=plan('西侧出地面楼梯间')
    rooms=bottom(building,-.14);aux=bottom(stair,-.063)
    agree('10号公寓十角主体的十个基脚',list({tuple(p) for tri in rooms for p in tri}),a['主体'])
    compare('公寓西侧出地面楼梯间基底及外沿高度',[
        min(p[0] for tri in aux for p in tri),min(p[1] for tri in aux for p in tri),
        max(p[0] for tri in aux for p in tri),max(p[1] for tri in aux for p in tri),bounds(stair)[-1]],
        a['楼梯间']+[4.088])
    m=[measured_area(q) for q in (rooms,aux)]
    ref=read('reports/规划总图配准.json')['公寓']
    compare('实模主体与楼梯间各自基底面积',m,[ref['主楼基底_m2'],ref['楼梯间基底_m2']],'平方米',.003)
    note['基底面积_m2']=short(m)
    note['两处之和减图示_m2']=round(sum(m)-ref['图示基底_m2'],4)
    note['基脚面']={'主体':rooms,'楼梯间':aux}
    level=a['室内地坪']
    plinth=faces(building,'apartmentPlinth',level,1,1.443)
    compare('十号首层阳台基台落脚与承托面数',
            [len(faces(building,'apartmentPlinth',.029,1,1.443)),len(plinth)],[4,4],'面',0)
    note['阳台基台']=plinth
    tiers=[]
    for j in range(1,4):
        h=level-(level-.029)*j/4
        f=faces(building,'granite',h,0,6.624)
        compare('公寓南北门第%d级共同踏面数'%j,[len(f)],[2],'面',0)
        tiers.extend(f)
    note['门前踏步']=tiers
    deck={}
    for key,r in {**d,**plaza_polygons(data)}.items():
        if key=='树池':continue
        part=bank(key+'面层')
        bb=bounds(part)
        compare('景观湖'+key+'四边及标高',bb[:4]+[bb[-1]],r+[DECK])
        area=sum(f.area for f in part.ob.data.polygons if f.normal.z>.9999)
        expected=(r[2]-r[0])*(r[3]-r[1])
        if key=='西平台':expected-=4*2.994**2
        if key=='东北角':expected-=4*2.974**2
        compare('景观湖'+key+'扣树池后面层面积',[area],[expected],'平方米',.002)
        deck[key]={'外包':bb,'面层面积_m2':round(area,4)}
    note['平台']=deck
    treads=faces(bank('平台踏步与防滑条'),'stoneCourse',.1005)
    agree('平台过渡踏步中心及尺寸',treads,
        [[x-.5*l*cos(ang),y-.5*l*sin(ang),l if abs(cos(ang))>.5 else w,w if abs(cos(ang))>.5 else l]
         for k,(x,y),ang,w,l in steps(data)])
    note['平台踏步']=treads
    avenue=read('reports/修业大道树池复核.json')['校正后_m']
    trees=[tuple(o.matrix_world.translation) for o in bpy.data.collections['COL_植被_乔木'].objects]
    note['种植']={}
    for label,part,z,span,wanted in (
        ('修业大道',Part('修业大道｜树池与地被'),.106,1.579,avenue),
        ('景观湖环路',bank('环路树池与石材压顶'),.097,1.292,g['环路树池']),
        ('西平台',bank('西平台侧缘与休息设施'),.286,2.386,d['树池']),
        ('东北平台',bank('东北角休息设施'),.311,2.43,g['东北平台树池中心'])):
        soil=faces(part,'dirt',z,0,span)
        if label=='修业大道':
            soil=[q for q in soil if min(dist(q[:2],e) for e in wanted)<.5]
        agree(label+'土面中心',[s[:2] for s in soil],wanted)
        residuals=[min(dist((x,y,z),root)for root in trees)for x,y,*_ in soil]
        compare(label+'树干原点至树池土面中心最大差',[max(residuals)],[0.])
        note['种植'][label]={'土面':soil,'土面标高':z,'树干最大差_mm':round(max(residuals)*1000,5)}
    note['停车']={}
    tires={}
    for ob in bpy.data.objects:
        if not ob.name.startswith('SM_10号公寓｜') or not ob.get('停车位'):continue
        slot=ob.data.materials.find('MAT_tire')
        assert slot>=0
        bottom=min((ob.matrix_world@ob.data.vertices[j].co).z for f in ob.data.polygons if
                   f.material_index==slot for j in f.vertices)
        tires[ob.name]=round(bottom,6)
    compare('公寓停车区六车轮胎最低点与车道顶面',list(tires.values()),[.042]*6)
    note['轮胎最低点']=tires
    chargers=plan('充电设备与防撞柱')
    bases=faces(chargers,'granite',.029,0,.628)
    bollards=faces(chargers,'safetyYellow',.028,sides=10)
    compare('充电机基座与防撞柱截面数',[len(bases),len(bollards)],[12,24],'个',0)
    note['充电机']=bases;note['防撞柱']=bollards
    for name,ev,n in (('充电位',True,12),('普通位',False,7)):
        x,y,u,v=a[name]
        part=plan(name+'白线与挡车器')
        axis=0 if ev else 1
        lines=faces(part,'roadline',.047,axis,.082)
        compare(name+'车位分隔线数',[len(lines)],[n+1],'条',0)
        series=sorted(f[axis] for f in lines)
        compare(name+'车位线两端及等分',series,
            [(x if ev else y)+.045+((u-x if ev else v-y)-.09)*j/n for j in range(n+1)])
        backs=faces(part,'roadline',.047,1-axis,.081)
        centers=[((x+(u-x)*(j+.5)/n,y)if ev else(u,y+(v-y)*(j+.5)/n))for j in range(n)]
        agree(name+'车止线',[f[:2]for f in backs],
            [(h,k+.151)if ev else(h-.151,k)for h,k in centers])
        pads=faces(part,'stopRubber',.042,axis,.458)
        agree(name+'橡胶挡车器',[f[:2]for f in pads],
              [(h+t*.728,k+.782)if ev else(h-.783,k+t*.728)for h,k in centers for t in (-1,1)])
        if ev:agree('充电设备基座',[p[:2]for p in bases],[(h,k-.596)for h,k in centers])
        note['停车'][name]={'车位数':n,'分隔线':lines,'车止线':backs,'挡车器':pads}
    rescue=faces(plan('北侧消防登高场地边线'),'safetyYellow',.047)
    compare('消防场地四周边线数量',[len(rescue)],[4],'条',0)
    note['登高线']=rescue
    tile=faces(plan('室外活动区与坐凳'),'courtPaver',.041)
    x,y,u,v=a['室外活动区']
    agree('公寓活动区铺装',tile,[[(x+u)/2,(y+v)/2,u-x-.064,v-y-.068]])
    note['室外活动区']=tile[0]
    note['车架']={}
    for name,n in [('非机动车区',20),('自行车区',14)]:
        p=plan(name+'与钢制车架')
        rails=faces(p,'steel',.0285,sides=12)
        compare(name+'车架脚数',[len(rails)],[n+2],'个',0)
        note['车架'][name]=rails
    (ROOT/'reports/几何记录/east_audit.json').write_text(json.dumps(note,ensure_ascii=False,indent=1),'utf8')
    return {'环湖和平台树池':sum(len(v['土面']) for k,v in note['种植'].items()if k!='修业大道'),
            '平台及连接段':len(deck),'挡车器':sum(len(v['挡车器']) for v in note['停车'].values()),
            '充电基座':len(bases),'实模基底面积_m2':round(sum(m),4)}
