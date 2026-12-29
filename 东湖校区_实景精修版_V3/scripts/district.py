"""Build a separate context from OSM and distinguish approximate zone infill."""
from kit import *
from random import Random
import json
from context import _haze
from materials import surface

MAP='校外｜底图轮廓与道路'
INFILL='校外｜分区估算配景'
GROVE='校外｜绿带与街树'
def read():return json.loads((ROOT/'data/district.json').read_text(encoding='utf8'))

def block(b,materials,mode,idx):
    wall,trim,roof,gl,bal=materials
    pts=b['points'];holes=b['holes'];n=b['floors'];step=3.13
    h=step*n+.41
    area=sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(pts,pts[1:]+pts[:1]))/2
    if area<0:pts=pts[::-1]
    slab(pts,-.13,h,wall,holes)
    slab(pts,h,h+.246,roof,holes)
    span=0;main=None
    for a,c in zip(pts,pts[1:]+pts[:1]):
        L=dist(a,c)
        if L<1.18:continue
        t=atan2(c[1]-a[1],c[0]-a[0])
        co,si=cos(t),sin(t)
        def at(u,d,z):
            return a[0]+u*co+d*si,a[1]+u*si-d*co,z
        def build_at(u,d,z,w,depth,height,m):
            box(*at(u,d,z),w,depth,height,m,t)
        if L>span:
            span=L;main=(t,at(L/2,-4.2,h+.261))
        build_at(L/2,.016,h+.44,L+.048,.396,.64,trim)
        if L<3.21:continue
        if mode and n>=16 and b.get('kind')=='residential':
            # A zone-specific skyline. Keep all floor assumptions and footprints
            # from district_data. Windows, mechanical floors and balcony rhythm
            # are only the distant context, never part of campus measurements.
            typ=(b['zone']+b['zone']//3)%3
            if L<10:continue
            front=L>23.
            bays=max(3,round((L-2.214)/(3.11 if front else 3.827)))
            gap=(L-2.214)/bays
            for u in (.539,L-.539):
                build_at(u,.063,h*.508,.415,.364,h*.981,trim)
            for j in range(bays):
                center=1.107+gap*(j+.5)
                balcony=front and (j in (1,bays-2) or (typ==2 and j in (2,bays-3)))
                core=not front and j==bays//2
                if balcony or core:
                    build_at(center,.109,.511*h,gap-.086,.264,h*.972,bal)
                    for u in (center-gap*.459,center+gap*.459):
                        build_at(u,.186,h*.532,.314,.513,h*.939,trim)
                width=gap*(.826 if balcony else (.355 if core else (.496 if not front else .71)))
                for k in range(n):
                    z=step*(k+.548);lo=z-(1.287 if balcony else .92);hi=z+.92
                    d=.252 if core or balcony else .042
                    face([at(center-width/2,d,lo),at(center+width/2,d,lo),at(center+width/2,d,hi),at(center-width/2,d,hi)],gl)
                    if balcony:
                        build_at(center,.431,lo+.027,gap-.118,.907,.137,trim)
                        face([at(center-width/2,.879,lo),at(center+width/2,.879,lo),
                            at(center+width/2,.879,lo+.963),at(center-width/2,.879,lo+.963)],bal)
                        build_at(center,.879,lo+.963,width+.127,.075,.081,trim)
                    elif k%4==2 and j%3==1:
                        build_at(center,d+.179,lo-.076,width+.299,.416,.148,trim)
                if j%3==typ and front:
                    build_at(center+gap*.455,.072,h*.49,.217,.248,h*.962,trim)
            for k in (2,n-2,n):
                build_at(.5*L,.15,k*step+.061,L+.217,.607,.31 if k<n else .428,trim)
                build_at(.5*L,.17,k*step-.193,L+.28,.368,.137,roof)
            if front:
                for v in (.22,.794):
                    build_at(v*L,-.156,h+.976,.218*L,.669,1.732 if typ!=2 else 1.12,wall)
                    build_at(v*L,-.156,h+1.816,.228*L,.814,.218,trim)
                if co<-.32:
                    x=L*(.533 if typ else .491)
                    build_at(x,-6.369,h+2.24,6.04,6.513,4.098,wall)
                    build_at(x,-6.374,h+4.364,6.489,6.917,.316,trim)
                    for k in range(3):build_at(x,-3.046,h+1.576+.535*k,4.645,.172,.235,gl)
                    if typ!=1:
                        build_at(x+.491,-6.374,h+5.262,3.463,3.648,1.483,bal)
                        build_at(x+.497,-6.386,h+6.051,3.831,3.879,.203,trim)
            continue
        south=abs(co)>.72
        bays=max(1,int(L/(4.26 if south else 6.83)))
        width=(L-.85)/bays
        if not south and L>=12:bays=min(3,bays);width=(L-.85)/bays
        for j in range(bays):
            u=.427+(j+.5)*width
            w=min(3.02,width*(.68 if south else .395))
            if j%3==0 and south and n>4:build_at(.42+j*width,.08,h*.47,.32,.39,h*.94,trim)
            for k in range(n):
                z=step*(k+.58)
                lo=z-.87;hi=z+.88
                face([at(u-w/2,.045,lo),at(u+w/2,.045,lo),at(u+w/2,.045,hi),at(u-w/2,.045,hi)],gl)
                if south and (j%4 in (0,1) if not mode else j%5==0) and n>3:
                    build_at(u,.324,lo-.09,w+.59,.774,.19,trim)
                    face([at(u-w/2-.25,.699,lo),at(u+w/2+.25,.699,lo),
                          at(u+w/2+.25,.699,z+.014),at(u-w/2-.25,.699,z+.014)],bal)
        if L>=15:
            for v in (.069,.935):
                build_at(v*L,.047,h*.49,.387,.495,h*.98,trim)
            build_at(.5*L,-.012,.49,L,.29,.89,roof)
    if main and span>13.1:
        t,(x,y,z)=main
        box(x,y,z+1.04,min(span*.38,6.58),4.56,2.17,wall,t)
        box(x,y,z+2.16,min(span*.38,6.58)+.56,4.87,.204,trim,t)

def crown(seed,green):
    rng=Random(7149+seed)
    rngu=rng.uniform
    n=5
    cyl(0,0,.239,.021,.54,'#5D4938',6,.013)
    for i in range(n):
        a=i*tau/n
        dx,dy=.24*cos(a),.24*sin(a)
        z=rngu(.492,.671)
        beam((0,0,.227),(dx,dy,z),.013,'#625341',4)
    # Compact crown assets are reused along the mapped roads. Small irregular
    # foliage lobes break silhouettes at normal campus aerial distances.
    for j in range(19):
        t=(j+.42)/19
        a=j*2.4
        r=.281*math.sqrt(1-t*t)
        x,y=r*cos(a),r*sin(a);h=.428+.44*t+rngu(-.064,.032)
        w=rngu(.137,.226)
        mat=green[(seed+int(rngu(0,2.9)))%len(green)]
        verts=[(x,y,h-w)]
        for k in range(2):
            for m in range(6):
                theta=a+tau*(m+k*.23)/6
                rho=w*rngu(.71,1.17)
                verts.append((x+rho*cos(theta),y+rho*sin(theta),h+w*(k-.51+rngu(-.24,.22))))
        verts.append((x+.032,y-.046,h+w*1.12))
        faces=[]
        for m in range(6):
            p=1+m;q=1+(m+1)%6
            faces.extend([(0,q,p),(p,q,q+6,p+6),(p+6,q+6,13)])
        geo(verts,faces,mat,len(faces))

def trees(data,green):
    from mathutils import Matrix
    rng=Random(128)
    assets={}
    col=collection(GROVE)
    for i,(x,y,h,t) in enumerate(data):
        seed=rng.randrange(12) if t else i%4
        if seed not in assets:
            group('街树原型',GROVE);crown(seed,green)
            ob=flush();mesh=ob.data
            mesh.transform(Matrix.Translation(ob.location.copy()));mesh.name='林冠_'+str(seed)
            assets[seed]=mesh
        else:
            ob=bpy.data.objects.new('街树',assets[seed]);col.objects.link(ob)
        ob.name='BG_树_%04d'%i
        ob.location=(x,y,-.05);r=h*rng.uniform(.74,1.06)
        ob.scale=(r,r,h);ob.rotation_euler.z=rng.random()*tau

def build():
    data=read()
    rng=Random(367)
    def palette(prefix,colors,weight=.91):
        return [_haze(prefix+str(i),c,weight) for i,c in enumerate(colors.split())]
    walls=palette('实底外墙','#9A887D #BAAD96 #A67966 #A1A099 #967464 #B5A489 #B6B1A2 #ACA38D #8D8076')
    trims=palette('实底压顶','#BCB5A6 #CBBA9B #D3CAC4 #9B9F9D')
    roofs=palette('实底屋顶','#71777A #87857D #8F8D80 #6F635C #59809D #84605A')
    windows=palette('实底窗带','#35464F #465762 #354F64 #3A494D #444850')
    balconies=palette('实底阳台','#696661 #747978 #71554C')
    green=palette('湖外绿冠','#39552A #495F2E #53662D #4C6322 #53652D #3F5B31 #637037 #675F26 #566A37 #364523 #426335 #6A7738',.26)
    for m in green:surface(m,9.14,.81,.113,21.4)
    from finishes import plain
    plain('districtYard','#695F51','#9A9883',.024,4.23,.017,.91)
    plain('industrialYard','#5F5B51','#A5A39B',.031,4.83,.018,.89)
    plain('districtVerge','#495525','#879148',.087,3.63,.042,.94)
    materials=dict(residential='grass2',commercial='districtYard',industrial='industrialYard',
                   construction='grass2',farmland='#8C844F',forest='#3D542A',grass='grass',
                   plant_nursery='#75814D')
    group('湖外围｜实标街巷、河湖和用地',MAP,{'来源':data['credits']})
    def plane(arr,z,m):
        for p in arr:slab(p['points'],z,z,m,p['holes'])
    for i,(kind,patches) in enumerate(data['lots']):
        plane(patches,-.022+.00009*i,materials[kind])
    plane(data['lotEdges'],-.009,'districtVerge')
    plane(data['water'],-.008,'water')
    plane(data['paving'],-.004,'terrace')
    plane(data['walk'],.004,'sidewalk')
    plane(data['roads'],.027,'asphalt')
    for p,w in data['markings']:
        for a,b in zip(p,p[1:]):
            length=dist(a,b)
            if length<=.1:continue
            t=atan2(b[1]-a[1],b[0]-a[0]);c,s=cos(t),sin(t)
            for sign in [-1,1]:
                d=sign*(w/2-.346)
                box((a[0]+b[0])/2-s*d,(a[1]+b[1])/2+c*d,.034,length,.109,.005,'roadline',t)
            for j in range(1,int(length),9):
                box(a[0]+c*j,a[1]+s*j,.035,3.56,.114,.006,'roadline',t)
    flush()
    for mode,n in enumerate(['osm','estimates']):
        for i,b in enumerate(data[n]):
            if mode==0:
                group('外围建筑_'+str(b['id']),MAP,{'地图编号':str(b['id']),
                   '轮廓':'校外道路边部分裁切' if b.get('road_clip') else 'OSM 建筑轮廓',
                   '层数':'底图标注' if b['explicit'] else '目视估计'})
            else:
                group('街坊补绘_%03d'%i,INFILL,{'来源地块':str(b['zone']),'精度':'仅据用地边界示意，位置、尺寸与层数均为估算'})
            block(b,[rng.choice(k)for k in (walls,trims,roofs,windows,balconies)],mode,i)
    flush()
    trees(data['trees'],green)
