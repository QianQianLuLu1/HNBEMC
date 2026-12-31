"""Graded banks and riverside planting. The shoreline remains in map coordinates."""
from kit import *
import json,random
from trees import tree,bush
from finishes import plain,course

COL='东湖｜岸线与步道'
BIO='东湖｜滨水植物与岸石'
def linked(key,idx,create,x,y,z,angle,size):
    name='ME_岸线_'+key+str(idx)
    m=bpy.data.meshes.get(name)
    if m is None:
        group(key+str(idx),BIO);create(random.Random(2157+181*idx));obj=flush();m=obj.data
        from mathutils import Matrix
        m.transform(Matrix.Translation(obj.location.copy()));m.name=name
    else:
        obj=bpy.data.objects.new(key,m);collection(BIO).objects.link(obj)
    obj.name=f'岸_{key}_{x:.2f}_{y:.2f}'
    obj.location=(x,y,z);obj.scale=size;obj.rotation_euler.z=angle
    return obj

def tuft(rng):
    u=rng.uniform
    for n in range(64):
        t=2.4*n;d=u(.04,.30);x,y=d*cos(t),d*sin(t)
        ang=t+u(-.6,.6);ux,uy=cos(ang),sin(ang)
        height=u(.39,1.04)*(1.27-d);reach=u(.18,.59)
        width=u(.009,.021)
        col=rng.choice(['reed','reed','#6A7D2E','#A4A442','#B69A4A','#697238','#919C3D'])
        v=[]
        for i in range(6):
            a=i/5;w=width*(1-a*.978)
            xx=x+reach*a*a*ux;yy=y+reach*a*a*uy
            z=height*(a*1.44-.67*a*a)-.07
            v.extend([(xx+uy*w,yy-ux*w,z),(xx-uy*w,yy+ux*w,z)])
        geo(v,[(i,i+1,i+3,i+2)for i in range(0,10,2)],col)
        if n%6==0:
            end=(x+ux*.125,y+uy*.125,height*.845)
            beam((x,y,-.06),end,.005,'reed',4)
            beam(end,(end[0]+ux*.065,end[1]+uy*.065,end[2]+.147),.0165,'#9E7239',6)
            if n%12==0:
                for k in range(11):
                    a=2.399*k
                    beam((end[0]+ux*.028,end[1]+uy*.028,end[2]+.073),
                         (end[0]+.06*cos(a)+ux*.11,end[1]+.06*sin(a)+uy*.11,end[2]+u(.13,.22)),.005,'seed',4)

def rock(rng):
    u=rng.uniform
    # Irregular angular quartz blocks with small worn shoulders.
    n=rng.randint(11,17);v=[]
    rings=[(-.427,.53),(-.346,.827),(-.19,.966),(.064,1),(.243,.926),(.368,.794),(.461,.524),(.473,.33)]
    radii=[u(.84,1.25) for k in range(n)]
    for h,r in rings:
        for k in range(n):
            ang=(k/n)*tau+u(-.09,.09)
            p=r*radii[k]*u(.951,1.049)
            v.append((p*cos(ang)*.726+h*.23,p*sin(ang)*.55,h+u(-.043,.041)))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    f += [tuple(reversed(range(n))),tuple(range(n*(len(rings)-1),n*len(rings)))]
    geo(v,f,rng.choice(['shoreRock','shoreSlate','shoreRock','shoreChalk']),len(f)-2)

def pads(rng):
    for j in range(7):
        a=rng.uniform(0,tau);d=rng.uniform(.06,.65);x,y=d*cos(a),d*sin(a)
        r=rng.uniform(.074,.174);z=.002*j
        v=[(x,y,z)]+[(x+r*cos(a+5.95*k/16),y+r*sin(a+5.95*k/16),z+.012+.006*cos(5*k)) for k in range(17)]
        geo(v,[(0,i,i+1) for i in range(1,17)],rng.choice(['#67732F','#869040','#5D7426','#596D3D']))

def drifts(data):
    rng=random.Random(987);u=rng.uniform
    from forecourt import inside
    from bank_finish import Grade,fringe
    grades={k:Grade(row) for k,row in data['slopes'].items()}
    def place(key,i,make,x,y,z,angle,scale):
        if -471<x<-347 and -231<y<67 and any(inside(x,y,p['points']) and
               not any(inside(x,y,ring) for ring in p['holes']) for p in data['clearance']):return
        if key in ('驳岸石','芦苇'):
            surface=grades[name](x,y)
            if surface is not None:
                z=surface-(.035*scale[2] if key=='驳岸石' else .038)
        obj=linked(key,i,make,x,y,z,angle,scale)
        if name=='pool' and key in ('卵石','驳岸石'):
            for slot in obj.material_slots:
                m=slot.material.name.removeprefix('MAT_')
                if 'pond_'+m in MAT:
                    slot.link='OBJECT'
                    slot.material=MAT['pond_'+m]
    for name,grid in data['drifts'].items():
        level=data['waters'][name]['level']
        for x,y,a,i,focus in grid:
            def pos(d,k=0):return x+sin(a)*d+k*cos(a),y-cos(a)*d+k*sin(a)
            if i%3 or focus or rng.random()<.69:
                for j in range(rng.randint(1,5 if focus else 3)):
                    d=u(-.22,1.18);xx,yy=pos(d,u(-1.34,1.34))
                    r=u(.34,1.43) if j==0 else u(.17,.76)
                    z=level+max(0,d)*abs(level)*.294+.031
                    place('驳岸石',rng.randrange(10),rock,xx,yy,z,a+u(-.86,.86),(r,r*u(.68,1.16),r*u(.52,1.28)))
            if i%4!=0 or focus:
                for j in range(rng.randint(1,6 if focus else 3)):
                    d=u(-.28,1.19);xx,yy=pos(d,u(-1.79,1.79))
                    r=u(.36,1.21);z=level+max(0,d)*abs(level)*.31-.086
                    place('芦苇',rng.randrange(6),tuft,xx,yy,z,a+u(0,6),(r,r,r*u(.66,1.26)))
            if i%7==0 or name=='pool':
                xx,yy=pos(u(-2.7,-.76));r=u(.59,1.43)
                place('浮叶',rng.randrange(4),pads,xx,yy,level+.015,a+u(-2,2),(r,r,1))
            if focus and (y<19 or 38<y<49):
                for j in range(5):
                    d=u(1.48,2.64);xx,yy=pos(d,u(-1.34,1.34))
                    r=u(.43,1.03)
                    place('芦苇',rng.randrange(6),tuft,xx,yy,level+abs(level)*.335*d-.133,u(0,6),(r,r,r*.54))
    from bank_finish import pond_fringe
    name='pool'
    pond_fringe(data,place,grades['pool'],tuft)
    name='lake'
    fringe(data,place,grades['lake'],tuft)
    for i,(x,y,h) in enumerate(data['groves']):
        if x>-380 and 3<y<41:continue
        kind=['green','autumn','willow','green','gold','pine'][i%6]
        if y<0 and x>-400 and kind=='pine':kind='autumn'
        if x>-400 and -156<y<-68:h*=.788
        tree(x,y,h,kind,-.065)
        for j in range(2):
            a=u(0,tau);bush(x+.8*cos(a),y+.8*sin(a),u(.47,.99),u(.48,1.12),-.075,'red' if i%6==0 else 'green')
    for x,y,h,k in ((-363.4,19.43,9.7,'willow'),(-380.78,45.1,9.7,'autumn'),(-392.22,53.5,7.7,'willow'),
                    (-361.6,34.66,12.4,'green'),(-363.25,10.2,6.45,'autumn'),(-364.04,13.2,4.85,'gold'),
                    (-398.1,82.1,10.3,'willow'),(-473.83,29.7,9.1,'willow'),(-471.6,19,6.65,'autumn')):
        tree(x,y,h,k,-.04)
    for x,y,z,h,k,uv in data['saplings']:
        ob=tree(x,y,h,k,z)
        ob['航拍植被分组读数_px']=uv
        ob['放置方式']='按岸坡三角网放置，个体树种、位置及高度估计'
    for x,y,z,r,h,k in data['understory']:bush(x,y,r,h,z,k)
    flush()

def rail(a,b,z,finish='ivoryRail',compact=False,end=None,join=False):
    if end is None:end=z
    base=z
    close=finish=='ivoryRail'
    if close:finish='railLacquer'
    n=max(1,round(dist(a,b)/1.64))
    tangent=Vector((b[0]-a[0],b[1]-a[1],end-base)).normalized()
    normal=Vector((-tangent.y,tangent.x,0)).normalized()
    angle=atan2(tangent.y,tangent.x)
    for i in range(n+1):
        x,y=[a[j]+(b[j]-a[j])*i/n for j in (0,1)]
        z=base+(end-base)*i/n
        if not (join and i==0):
            cyl(x,y,z+.531,.041,1.064,finish,18 if close else 10)
            cyl(x,y,z+.045,.076,.097,'brushed')
            if close:
                box(x,y,z+.011,.157,.149,.032,'railFix',angle)
                for h,r,t,m in ((.091,.064,.023,'railBush'),(.112,.053,.017,'railFix'),
                                 (.146,.048,.037,finish),(.985,.047,.035,finish),(1.007,.046,.009,'railBush')):
                    cyl(x,y,z+h,r,t,m,18)
                p=Vector((x,y,z))
                for s in (-1,1):
                    for k in (-1,1):
                        q=p+s*.056*tangent+.052*k*normal
                        cyl(q.x,q.y,z+.032,.013,.011,'railBush',12)
                        cyl(q.x,q.y,z+.044,.011,.016,'railFix',6)
                    q=p+normal*s*.041
                    beam(q+Vector((0,0,.078)),q+Vector((0,0,.84)),.004,'#C9CAC0',6)
                q=p+Vector((0,0,1.062))
                beam(q-tangent*.039,q+tangent*.039,.0505,finish,20)
                for s in (-1,1):
                    c=q+tangent*.041*s
                    beam(c-.004*tangent,c+.004*tangent,.0485,'railFix',20)
        if i<n:
            m=max(8,round(dist(a,b)/(n*.144))) if close else 9
            for k in range(1,m):
                f=(i+k/m)/n
                u,v=[a[j]+(b[j]-a[j])*f for j in (0,1)]
                w=base+(end-base)*f
                cyl(u,v,w+.555,.012,.845,finish,10 if close else 5)
                if close:
                    for h in (.158,.951):
                        cyl(u,v,w+h,.016,.014,'railFix',10)
    for h,r in ((.133,.026),(.974,.025),(1.062,.045)):
        beam((*a,base+h),(*b,end+h),r,finish if h<1 or not compact else 'oak',20 if close else 10)

def platform(stations,short):
    # Pairs run across the deck, from the outer rail to the inner rail.
    # In plan the two bends are not parallel. Loft each segment using
    # its own pair of rail positions, so piers and nosings match the deck.
    title='西门临水观景台' if short else '白色滨湖长廊'
    group('环湖公园｜'+title,COL,{'依据':'东湖柱面航拍复核.json。端部及桥下结构为估计。'})
    base=.089
    heights=[base+v for v in ([0,.087,.17,.23,.25,.136,0] if short else [0,.31,.623,.817,.869,.626,.288,0])]
    for j,((a,b),(c,d)) in enumerate(zip(stations,stations[1:])):
        z,w=heights[j:j+2]
        def p(t,u,h=0):
            e=Vector(a).lerp(Vector(c),t)
            f=Vector(b).lerp(Vector(d),t)
            return (*e.lerp(f,u),z+(w-z)*t+h)
        # Upper deck and deep white soffit.
        quad=[p(0,0),p(1,0),p(1,1),p(0,1)]
        if (Vector(quad[1])-Vector(quad[0])).cross(Vector(quad[2])-Vector(quad[0])).z<0:quad.reverse()
        geo([(x,y,h-.265) for x,y,h in quad]+quad,quads,'ivoryRail')
        def panel(start,stop,left,right,m):
            v=[p(start,left,.003),p(stop,left,.003),p(stop,right,.003),p(start,right,.003)]
            if (Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0])).z<0:v.reverse()
            face(v,m)
        if j in (0,len(stations)-2):
            for i in range(4):
                for k in range(4):
                    panel(i/4+.012,(i+1)/4-.012,.095+.2025*k+.009,.095+.2025*(k+1)-.009,
                          'stoneCourse' if (i+k)%2 else 'lakePaver')
        else:
            panel(0,1,.092,.908,'lakePaver')
            n=max(1,round(dist(a,c)/.851))
            for k in range(1,n):bar(p(k/n,.097,.006),p(k/n,.903,.006),.011,.005,'#857F74')
        for i,(u,v) in enumerate(((a,c),(b,d))):
            bar((*u,z-.103),(*v,w-.103),.182,.342,'ivoryRail')
            rail(u,v,z+.012,'ivoryRail',False,w+.012,j>0)
            for s in (.15,.58):
                x,y,level=p(s,.091 if not i else .909)
                low=-2.13
                cyl(x,y,(level-.239+low)/2,.163,level-.239-low,'pierLime',16)
                cyl(x,y,level-.319,.232,.206,'bridgePlaster',16)
                cyl(x,y,level-.413,.192,.034,'railFix',16)
                if level-.43>-.99:
                    cyl(x,y,-1.036,.175,.079,'pierLime',16)
                if not i:bar(p(s,.054,-.343),p(s,.946,-.343),.224,.203,'paleWall')
    flush()

def west_boardwalk(site):
    from site_sections import lake_walk,WEST_WALK_ID
    rows=lake_walk(site)
    group('环湖公园｜对岸弧形白栈桥',COL,{'底图步道':str(WEST_WALK_ID),
        '依据':'lake.jpg 右缘白色弧线与 OSM 步道。宽度、桥面高度、支承与栏杆细部估计。'})
    for j,((a,b),(c,d)) in enumerate(zip(rows,rows[1:])):
        top=[a,b,d,c]
        if (Vector(b)-Vector(a)).cross(Vector(d)-Vector(a)).z<0:top.reverse()
        geo([(x,y,z-.237)for x,y,z in top]+top,quads,'ivoryRail')
        for s,t in ((a,c),(b,d)):
            bar((*s[:2],s[2]-.112),(*t[:2],t[2]-.112),.149,.335,'ivoryRail')
            rail(s[:2],t[:2],s[2]+.029,'#9DACA9',False,t[2]+.029,j>0)
        for k in range(3):
            l,r=Vector(a).lerp(Vector(c),k/3),Vector(b).lerp(Vector(d),k/3)
            bar(l+Vector((0,0,.003)),r+Vector((0,0,.003)),.015,.005,'#ABA798')
        if j%4==2:
            bar((*a[:2],a[2]-.294),(*b[:2],b[2]-.294),.34,.172,'paleWall')
            for f in (.164,.836):
                u,v,z=Vector(a).lerp(Vector(b),f)
                cyl(u,v,(z-.337-2.14)/2,.163,z-.337+2.14,'stone',16)
    flush()

def amenities():
    group('环湖公园｜临水座椅和救生圈',COL)
    for x,y,z,r in ((-370.993,13.41,.237,.6),(-360.206,-127.098,.906,-.057),(-360.416,-134.576,.962,.033)):
        for i in range(5):
            d=.115*(i-2)
            box(x+d*cos(r),y+d*sin(r),z+.449,.103,2.24,.064,'oak',r)
        for sign in (-1,1):
            xx=x-.81*sin(r)*sign;yy=y+.81*cos(r)*sign
            box(xx,yy,z+.204,.36,.125,.437,'fenceFlat',r)
    for x,y,z in [(-372.71,20.328,.239),(-362.372,-116.384,.398)]:
        cyl(x,y,z+.623,.049,1.24,'brushed')
        for j in range(40):
            a,b=tau*j/40,tau*(j+1)/40
            beam((x+.081,y+.316*cos(a),z+.873+.316*sin(a)),
                 (x+.081,y+.316*cos(b),z+.873+.316*sin(b)),.073,'#E75722' if j%10>1 else 'white',8)
    flush()

def paving(data):
    from site_sections import LOOKOUT,BOARDWALK,JOG_LANE
    group('环湖公园｜步行道及蓝色慢跑带',COL,{'来源':'2025-11 校方滨湖拼接航拍，局部补绘'})
    for k,m in [('trailStone','lakePaver'),('shoulder','shorewalk'),('blue','jog')]:
        for p in data[k]:slab(p['points'],-.086,.063,m,p['holes'])
    for a,b in data['dashes']:bar((*a,.049),(*b,.049),.103,.006,'roadline')
    for j,pts in enumerate(data['lines']):
        if j==2:
            for a,b in zip(pts,pts[1:]):
                if (a[1]+b[1])/2<24.611:continue
                def west(p):return (p[0]-1.04,p[1])
                rail(west(a),west(b),.063,'fenceFlat',True)
        if j==1:
            for a,b in zip(pts,pts[1:]):
                if JOG_LANE[1]+1.02<a[1]<JOG_LANE[0]:
                    for off in (-1.12,1.12):
                        bar((a[0]+off,a[1],.068),(b[0]+off,b[1],.068),.075,.006,'roadline')
            continue
        if j==0:
            for i in range(2,len(pts)-1,7):
                x,y=pts[i];x+=1.13
                cyl(x,y,.411,.089,.731,'steel',12)
                cyl(x,y,.759,.079,.186,'frost',16)
                cyl(x,y,.866,.102,.046,'steel',16)
    platform(LOOKOUT,True)
    platform(BOARDWALK,False)
    amenities()

def build(site,g):
    data=json.loads((ROOT/'data/bank.json').read_text(encoding='utf8'))
    from bank_finish import setup as bank_materials
    bank_materials()
    plain('jog','#13709A','#269BC7',.84,32,.007,.85)
    plain('shorewalk','#584F44','#746F62',.446,49,.01,.93)
    course('lakePaver','#B0A998','#D4CAB8','#676460',.95,.294,.008,False,.5)
    addmat('ivoryRail','#E7E5D9',.37,.18)
    for key,desc in [('lake','东湖'),('pool','校内景观池'),('south','南侧水面')]:
        w=data['waters'][key];z=w['level']
        group(desc+'｜水域',COL,{'估计相对水位_m':z,'范围':'2024 批后总图景观湖内岸线' if key=='pool' else 'OSM 岸线','精度':data['source']})
        if key in ('lake','pool'):
            field=data['shoal' if key=='lake' else 'pool_shoal']
            geo([(x,y,z) for x,y,d in field['vertices']],field['faces'],'eastLake' if key=='lake' else 'pondWater')
            obj=flush()
            a=obj.data.attributes.new('距岸米','FLOAT','POINT')
            a.data.foreach_set('value',[float(d) for x,y,d in field['vertices']])
            if key=='lake':
                from bank_finish import silt_at
                patch=obj.data.attributes.new('近岸色斑','FLOAT','POINT')
                patch.data.foreach_set('value',[silt_at(x,y) for x,y,d in field['vertices']])
                obj['浅水带']='按网格距岸插值。桥南黄褐色斑依据 2025 年 lake.jpg 估算，仅表现颜色，水深未实测。'
            else:obj['浅水带']='依据批后总图内岸线插值。颜色、波纹、水位为估计，距岸不代表水深。'
        else:slab(w['points'],z-.051,z,'water')
        group(desc+'｜起伏驳岸',COL)
        a=data['slopes'][key]
        for k,mat in enumerate(['pondEdge' if key=='pool' else 'littoral','bankCover']):
            f=[tuple(t) for t,i in zip(a['faces'],a['material']) if i==k]
            # Separate material bands share coordinates without loose vertices.
            indices=sorted(set(p for face_ids in f for p in face_ids));index={p:i for i,p in enumerate(indices)}
            geo([a['vertices'][i] for i in indices],[tuple(index[p] for p in r)for r in f],mat,len(f))
        flush()
    paving(data);west_boardwalk(site);drifts(data)
