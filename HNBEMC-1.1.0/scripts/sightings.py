"""Additional image measurements, with explicit correspondences between releases.

A row is (landmark, baseline XYZ, current XYZ, measured UV, role). Only fit rows may
enter the camera optimizer. Check and verify rows always stay in the tables,
including errors due to stitching, approximate elevations or old landscaping.
"""
from math import radians, degrees, atan2, dist, hypot, cos, sin, tan
from pathlib import Path
import json
import numpy as np
from projection_audit import expected
from align_courts import solve
from site_sections import *

ROOT=Path(__file__).resolve().parents[1]

def local(b,i):
    from fieldwork import Wall
    f=Wall(b,i)
    return lambda x,d,z:f(f.L/2+x,d,z)

def keep(name,point,uv,kind='outline'):
    return (name,point,point,uv,kind)

def change(name,fn,prev,curr,uv,kind='fit'):
    return (name,fn(*prev),fn(*curr),uv,kind)

def teaching(bs):
    F=local(bs[645821113],4)
    D=local(bs[645821111],0)
    data={k:[] for k in ('academic1','academic1_yard','boda','boda_yard')}
    a,y,b,r=data.values()
    def g(q,name,prev,curr,uv,kind='fit'):
        q.append(change(name,F if q is a or q is y else D,prev,curr,uv,kind))
    for i,s in enumerate([-1,1]):
        side=['西','东'][i]
        g(a,side+'侧中央檐角',(s*6.095,1.205,12.31),(s*6.031,1.205,13.058),[(765,508),(1362,493)][i])
        g(a,side+'侧主翼檐线交点',(s*5.15,.12,10.89),(s*4.839,.12,10.89),[(820,628),(1305,620)][i],'check')
        g(a,side+'雨篷正面转角',(s*4.23,3.10,4.24),(s*4.23,3.10,4.04),[(767,965),(1389,968)][i])
        g(y,side+'雨篷底角',(s*4.23,3.1,3.88),(s*4.23,3.1,3.67),[(109,309),(447,326)][i])
        for j,(lab,x1,x2) in enumerate([('外',3.588,3.628),('内',2.184,2.061)]):
            n=i*2+j
            p=side+lab+'柱'
            g(a,p+'脚',(s*x1,2.835,.49),(s*x2,2.835,.245),[(788,1284),(912,1287),(1370,1291),(1241,1290)][n],
              'fit' if j==0 else 'check')
            g(a,p+'头',(s*x1,2.87,3.69),(s*x2,2.87,3.412),[(810,1016),(924,1019),(1346,1016),(1224,1014)][n],
              'check' if j==0 else 'fit')
            g(y,p+'脚',(s*x1,2.835,.49),(s*x2,2.835,.245),[(136,449),(212,449),(426,449),(371,448)][n],
              'fit' if j==0 else 'check')
        g(b,side+'门柱台基',(s*2.661,2.835,.49),(s*2.738,2.835,.488),[(817,1309),(1299,1314)][i])
        g(b,side+'门柱上端',(s*2.661,2.87,3.69),(s*2.738,2.87,3.752),[(835,1020),(1273,1020)][i],'check')
        g(b,side+'门额底部转角',(s*3.475,3.12,3.88),(s*3.475,3.12,3.88),[(783,1008),(1339,1008)][i])
        g(r,side+'门柱上端',(s*2.661,2.87,3.69),(s*2.738,2.87,3.752),[(368,343),(518,344)][i],'check')
        g(r,side+'门柱台基',(s*2.661,2.835,.49),(s*2.738,2.835,.488),[(368,429),(518,429)][i])
    g(a,'中央屋脊最高点',(0,-2.066,14.171),(0,-2.066,15.723),(1055,473),'check')
    g(a,'黑色门牌中点',(0,3.134,4.631),(0,3.134,4.389),(1070,937),'check')
    g(a,'门头字组中点',(0,3.06,5.675),(0,3.06,5.382),(1069,866),'fit')
    g(a,'中窗三楼下槛',(0,.456,8.8),(0,.456,8.552),(1062,730),'fit')
    g(a,'中窗二楼上槛',(0,.456,8.17),(0,.456,7.019),(1061,812),'check')
    g(a,'中窗三楼上槛',(0,.456,11.555),(0,.456,11.987),(1054,569),'fit')
    g(y,'东侧中央檐角',(6.095,1.205,12.31),(6.031,1.205,13.058),(477,50))
    g(y,'黑色门牌中点',(0,3.134,4.631),(0,3.134,4.389),(296,289),'check')
    g(y,'伸缩门底端中点',(0,1.25,.49),(0,1.25,.245),(295,440),'check')
    from fieldwork import Wall
    wall=Wall(bs[645821113],2)
    for i,uv in enumerate([(90,383),(91,265),(90,150)]):
        y.append(change(str(i+1)+'层西邻窗心',wall,(wall.L*12.5/13,.08,3.6*(.512+i)),
                   (wall.L*12.5/13,.08,(2.229,5.835,9.52)[i]),uv,'fit' if i!=1 else 'check'))
    for j,x in enumerate([-3.76,0,3.76]):
        g(r,'三层第%d窗心'%(j+1),(x,.11,9.076),(x*1.013,.11,9.311),[(348,216),(444,212),(542,207)][j],
          'check' if j==1 else 'fit')
        g(b,'楼名字心 '+str(j+1),((j-1)*1.586,3.123,4.873),((j-1)*1.468,3.123,4.632),
          [(939,954),(1054,954),(1171,954)][j],'check' if j!=1 else 'fit')
    for q,top in [(b,(1332,880)),(r,(540,296))]:
        g(q,'门额东上角',(3.47,3.12,5.595),(3.47,3.12,5.504),top)
    g(b,'三楼东窗',(3.76,.11,9.076),(3.809,.11,9.311),(1279,699))
    g(b,'二楼东窗',(3.76,.11,5.85),(3.809,.11,6.042),(1304,890),'check')
    g(b,'修字下方女儿墙上缘',(2.911,.827,11.17),(2.911,.827,11.463),(1200,561))
    g(b,'修字中心',(2.911,.321,12.012),(2.911,.321,12.366),(1203,526),'check')
    g(r,'建筑中轴女儿墙',(0,.827,11.17),(0,.827,11.463),(443,143))
    g(r,'门额底部东角',(3.475,3.12,3.88),(3.475,3.12,3.88),(539,337),'check')
    g(r,'入口中线门槛',(0,.49,.49),(0,.49,.488),(443,427),'check')
    # Additional features picked after fixing the façade dimensions. These
    # have no effect on camera or geometry parameters.
    for s,(u1,v1),(u2,v2) in [(-1,(895,865),(792,1213)),(1,(1234,863),(1291,1219))]:
        side='西' if s<0 else '东'
        g(a,side+'端楼名字心',(s*2.2875,3.06,5.675),(s*2.2875,3.06,5.382),(u1,v1),'verify')
        # On the west the reading is on the outside edge, east on the axis.
        g(b,side+'门柱深色石基顶线',((2.661+(.355 if s<0 else 0))*s,2.88,1.40),
            ((2.738+(.3775 if s<0 else 0))*s,2.89,1.512),(u2,v2),'verify')
        g(a,side+'上窗侧框与下窗台交接',(s*1.80,.47,8.8),(s*1.692,.456,8.552),
          (977,734) if s<0 else (1146,732),'verify')
        g(b,side+'门框外上角',(s*2.018,.429,3.72),(s*1.879,.63,3.528),
          (919,1066) if s<0 else (1181,1066),'verify')
    g(a,'伸缩门上横梁正中',(0,1.25,3.51),(0,1.244,2.664),(1068,1102),'verify')
    g(y,'伸缩门上横梁正中',(0,1.25,3.51),(0,1.244,2.664),(292,376),'verify')
    g(y,'中央窗与实体墙带接点',(0,.456,8.17),(0,.456,7.019),(291,227),'verify')
    g(b,'三楼东窗顶框右上角',(4.541,.2,10.178),(4.59,.2,10.413),(1311,641),'verify')
    g(b,'二楼东窗底框右下角',(4.541,.2,4.748),(4.59,.2,4.94),(1365,960),'verify')
    g(r,'中窗底框左下角',(-1.686,.2,7.971),(-1.686,.2,8.206),(403,240),'verify')
    g(r,'三楼东窗顶框右上角',(4.541,.2,10.178),(4.59,.2,10.413),(561,177),'verify')
    g(r,'深色柱脚上缘中点',(2.661,2.88,1.40),(2.738,2.89,1.512),(518,407),'verify')
    return data

def north_blocks(bs):
    from fieldwork import Wall
    s=Wall(bs[1318424885],1)
    e=Wall(bs[1327434388],3)
    g=Wall(bs[677620789],-1)
    rows=[]
    def take(f,label,point,uv,kind='fit',prev=None):
        rows.append(change(label,f,prev or point,point,uv,kind))
    take(s,'西楼梯间东上角',(12.104,.618,23.329),(549,551),prev=(12.104,.618,23.188))
    take(s,'楼梯间下檐东端',(8.738,.636,.315),(408,1453))
    take(s,'西楼梯间最上层窗',(2.031,.748,21.093),(98,626),prev=(2.031,.748,20.948))
    take(s,'机房横窗',(9.965,.713,21.353),(460,624),'check')
    take(s,'楼梯间三层窗',(2.031,.748,9.593),(98,1119),'detail',(2.031,.748,9.877))
    take(s,'楼梯间四层窗',(2.031,.748,13.324),(98,958),'fit')
    take(s,'塔架顶中点',(21.086,-2.789,39.476),(825,69))
    take(s,'天线左侧机房檐盖',(16.409,-1.111,22.27),(694,600),'detail',(15.774,-1.111,22.024))
    take(s,'东转角女儿墙上缘',(s.L,.553,20.251),(1562,677))
    take(s,'西侧机房东风帽',(6.119,-.5,26.181),(296,433),'detail',(6.612,-.5,25.821))
    take(s,'西立面竖匾楼字',(5.796,.682,7.541),(281,1172),'fit')
    take(s,'西立面竖匾学字',(5.796,.682,11.458),(281,1019),'check')
    take(s,'西立面竖匾教字',(5.796,.682,15.375),(281,862),'check')
    for j,(x,y) in enumerate([(691,970),(944,949),(1181,926),(1414,911)]):
        take(s,'红字标语组心'+str(j+1),((15.991,23.761,32.391,42.361)[j],.536,11.747),(x,y),'detail',(16.408+j*9.53,.536,12.219))
    for i,uv in enumerate([(642,762),(760,761),(946,754),(1041,753),(1191,750),(1271,748)]):
        x=(15.161,18.782,24.347,27.968,33.523,37.144)[i]
        take(s,'顶层走廊第%d高窗'%(i+1),((15.136,18.687,24.873,28.424,34.418,37.969)[i],-2.047,17.533),uv,'fit' if i in(0,5) else 'detail',(x,-2.047,18.039))
    take(e,'东翼南墙左上檐',(0,.085,16.371),(1714,782),'fit')
    take(e,'东翼南墙右上檐',(e.L,.085,16.371),(1956,774),'fit')
    for j,uv in enumerate([(1869,804),(1875,914),(1869,1017)]):
        take(e,'东翼竖排标语第%d行'%(j+1),(8.727,.15,[15.051,11.246,7.19][j]),uv,'detail',(8.887,.15,[15.051,11.246,7.19][j]))
    second=rows
    rows=[]
    take(g,'北翼东端檐口',(0,.20,21.17),(516,207))
    take(g,'北翼西端檐口',(g.L,.2,21.17),(1306,136))
    take(g,'北翼东端四楼白带',(0,.04,15.041),(516,317),'check')
    take(g,'北翼东端三楼白带',(0,.04,11.392),(516,379))
    for j,(x,y) in enumerate([(626,277),(770,269),(856,262),(945,258),(1034,249),(1191,238)]):
        t=(6.58,14.76,19.23,23.69,28.09,34.74)[j]
        take(g,'五楼第%d连窗'%(j+1),(t,.068,17.075),(x,y),'fit' if j in (0,3,5) else 'check')
    for j,(x,y) in enumerate([(625,343),(771,336),(855,330),(945,325),(1034,322),(1192,316)]):
        t=(6.58,14.76,19.23,23.69,28.09,34.74)[j]
        take(g,'四楼第%d连窗'%(j+1),(t,.068,13.239),(x,y),'check')
    u,w,d,h=GUANG_PORCH
    for i,sign in enumerate((-1,1)):
        side='东' if sign<0 else '西'
        take(g,side+'侧雨篷顶角',(u+sign*w,d+.09,h),[(690,479),(914,478)][i],'fit')
        take(g,side+'侧雨篷下角',(u+sign*w,d+.09,h-1.077),[(690,503),(914,501)][i],'check')
        take(g,side+'侧圆柱底部',(u+sign*(w-.974),d-.584,.551),[(714,583),(897,584)][i],'check')
    for i,n in enumerate('致广楼'):
        take(g,'楼名字心 '+n,(u-.217+(i-1)*2.509,d-.305,6.617),[(743,460),(797,460),(848,459)][i],'detail',(u+(i-1)*2.306,d-.305,6.617))
    for i,(x,y) in enumerate([(-311.92,51.29),(-314.1,52.03),(-323.094,52.145),(-325.544,51.666)]):
        curr=((-311.742,51.921),(-314.124,52.061),(-323.312,52.065),(-325.513,51.714))[i]
        rows.append(('环形广场石球 '+str(i+1),(x,y,.511),(*curr,.511),[(7,839),(145,865),(931,975),(1176,992)][i],'detail' if i%2==0 else 'fit'))
    # A perspective ellipse's extrema are not the cardinal points. Use the
    # actual local markers, not its apparent centre.
    for j,(a,b) in enumerate(GARDEN_RINGS):
        if j:rows.append(keep('北环喷水立管顶端',(a,b,.817),(630,760),'fit'))
    return {'academic2':second,'zhiguang':rows}

def road(bs):
    rows=[]
    for n,(x,old,uvs) in enumerate([(-266.68,-253,[(410,1282),(424,925),(1694,1304),(1675,940)]),
        (-238.723,-235,[(834,946),(839,825),(1224,940),(1220,815)])]):
        for i,sign in enumerate((1,-1)):
            for j in (0,1):
                label=('北' if sign==1 else '南')+'侧第%d组灯'%(n+1)+('中心球' if j else '座')
                rows.append((label,(old,63.5+sign*5.53,3.98 if j else .13),
                        (*lamp_station(x,sign),3.289 if j else .125),uvs[i*2+j],'fit'))
    from avenue_fit import readings,HOME,UV,Z
    for j,(p,v,uv) in enumerate(zip(HOME,readings()['校正后_m'],UV)):
        rows.append(('树池近照顺序 '+str(j+1),(*p,Z),(*v,Z),uv,'fit'))
    for i,x in enumerate((-211.12,-184.08)):
        for j,sign in enumerate((1,-1)):
            rows.append(('第%d排球灯顶心'%(i+3)+('北' if not j else '南'),
              ((-217,-199)[i],63.5+sign*5.53,3.98),(*lamp_station(x,sign),3.289),
              [(914,812),(1141,816),(949,801),(1114,801)][2*i+j],'check'))
    for i,x in enumerate((-266.993,-248.423)):
        old=(-261.1,-242.)[i]
        def bumper(v):return (v-2.292,62.948+.01166*(v+273)-3.41,.278)
        rows.append(('车头下缘 '+str(i+1),bumper(old),bumper(x),[(1556,1430),(1190,1005)][i],'mobile'))
    return {'avenue':rows}

def fixed(bs):
    data={}
    f=local(bs[1318426240],3)
    for k,s,i in [('shixin',1,0),('shixin_north',-1,1)]:
        r=[]
        def add(n,old,new,pix,role='detail'):
            r.append(change(n,lambda x,d,z:f(s*x,d,z),old,new or old,pix[i],role))
        add('外挑屋面前缘角',(12.278,1.865,10.393),(12.104,1.865,SHIXIN_EAVE),[(428,186),(466,183)])
        add('蓝角条顶端',(11.181,.117,10.12),None,[(390,224),(508,221)],'outline')
        add('雨篷外侧上挑尖角',(3.97,3.161,6.746),(4.634,3.161,7.141),[(277,221),(633,198)])
        add('雨篷外谷',(3.294,3.161,6.074),(3.368,3.161,5.858),[(235,254),(694,234)])
        add('外折峰',(2.196,3.161,7.162),(2.258,3.161,7.256),[(194,194),(751,157)])
        add('外侧下栏杆立柱脚',(3.231,9.667,.215),(s*shixin_rail(s,0),SHIXIN_POST,SHIXIN_FLOOR),[(353,502),(551,513)])
        add('楼梯最上一根立柱顶',(3.231,2.745,3.274),(SHIXIN_STAIR,2.745,3.274),[(233,348),(693,339)])
        add('梯旁扶手前端',(3.231,9.667,1.187),(s*shixin_rail(s,0),SHIXIN_POST,1.187),[(353,440),(551,441)],'verify')
        add('门廊方柱底',(2.808,2.577,2.254),None,[(221,380),(711,377)],'outline')
        add('中间坡道外角',(.746,9.743,.056),(SHIXIN_RAMP+s*SHIXIN_STEP_U,SHIXIN_FOOT,SHIXIN_FLOOR),[(166,539),(791,566)],'outline')
        if i==0:
            add('前缘中央铭牌',(0,3.162,6.211),(0,3.172,SHIXIN_PLAQUE),[(82,235),None],'check')
            add('中央折板尖角',(0,3.161,7.162),(0,3.161,7.241),[(83,161),None],'verify')
        data[k]=r
    r=[]
    def ground(n,old,new,uv,role='detail'):
        r.append((n,(*old,SPORT_FLOOR),(*new,SPORT_FLOOR),uv,role))
    ground('羽毛球北端双打角',(-98.48,34.913),(-99.612,26.094),(232,576))
    ground('羽毛球北端单打线',(-98.94,34.913),(-100.072,26.094),(195,568),'verify')
    ground('双打后发球线东侧',(-98.48,34.153),(-99.612,25.334),(147,618),'verify')
    ground('双打后发球线单打交点',(-98.94,34.153),(-100.072,25.334),(104,604),'verify')
    ground('中线与北端线交点',(-101.53,34.913),(-102.662,26.094),(34,529),'verify')
    ground('北排球场东南角',(-104.27,31.168),(-102.3225,30.1045),(290,486))
    ground('北排球场东北角',(-104.27,40.278),(-102.3225,39.8275),(431,443))
    ground('排水沟近处暗盖',(-98.13,24.517),(COURT_DRAIN,24.517),(188,764))
    ground('排水沟石阶交点',(-98.13,41.082),(COURT_DRAIN,41.082),(527,439),'verify')
    ground('篮球场西北角',(-95.8665,37.641),(-88.6415-BASKET_W/2,23.841+BASKET_L/2),(591,450),'outline')
    data['court_cross']=r
    return data

def euler(q):
    x,y,z=np.subtract(q['target'],q['pos'])
    return np.array([*q['pos'],degrees(atan2(y,x)),degrees(atan2(z,hypot(x,y))),
        q['lens'],q.get('roll_degrees',0),q.get('shift_y',0)],float)

def from_parameters(orig,v):
    x,y,z,az,el,lens,t,sy=map(float,v)
    a=radians(az)
    return dict(orig,pos=[x,y,z],target=[x+40*cos(a),y+40*sin(a),z+40*tan(radians(el))],
        lens=lens,roll_degrees=t,shift_y=sy)

def match(q,rows,prior=None):
    ref=euler(q)
    if prior is None:
        prior=[10.,9.,41.,2.7,2.5,8.8,5.4,255.]
    prior=np.asarray(prior)
    free=4 if q['path'].startswith('references/panoramas/') else 8
    def compose(v):
        return from_parameters(q,np.r_[v,ref[free:]])
    def err(v):
        camera=compose(v)
        delta=[np.subtract(expected(camera,p),uv) for _,old,p,uv,r in rows if r=='fit']
        return np.r_[np.ravel(delta),(v-ref[:free])*prior[:free]]
    solved=solve(err,ref[:free],7.25)
    return compose(solved)

def paired(bs):
    import panorama_checks,heldout
    data={**teaching(bs),**north_blocks(bs),**road(bs),**fixed(bs),**panorama_checks.register(bs)}
    for key,rows in heldout.register(bs).items():data.setdefault(key,[]).extend(rows)
    return data

def register(bs,poses):
    add={}
    for key,rows in paired(bs).items():
        q=poses[key]
        if key=='avenue':
            from avenue_fit import camera
            q=camera()
        elif any(r[-1]=='fit' for r in rows):
            q=match(q,rows)
            q['kind']+='。按分组标注的相机拟合点再校正。'
        poses[key]=q
        add[key]=[(label,xyz,uv,role)for label,old,xyz,uv,role in rows]
    return add

def analyze(key,q,rows,after=None):
    pred=match(q,rows) if after is None else after
    print(key,'before',euler(q).round(3),'after',euler(pred).round(3))
    totals={}
    for name,prev,new,uv,role in rows:
        def err(cam,p):return np.subtract(expected(cam,p),uv)
        errors=[err(q,prev),err(q,new),err(pred,new)]
        print(' ' if role=='fit'else '*',name,uv,*[tuple(round(float(x),1) for x in e) for e in errors])
        totals.setdefault(role,[]).append([np.linalg.norm(e)for e in errors])
    for k,v in totals.items():print(k,len(v),np.mean(v,0).round(3))
