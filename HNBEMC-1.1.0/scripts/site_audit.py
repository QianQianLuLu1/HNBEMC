"""Independent readback of the grade, paved surfaces and fixtures in Blender."""
from math import dist
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]

def verify(compare,Part):
    import bpy
    import numpy as np
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    from road_skin import LABELS,LEFT,RIGHT,PLAZA_GRADE
    from site_sections import PLAZA_PIT_R,PLAZA_SOIL_R,PLAZA_BENCHES,PLAZA_BOLLARDS,PLAZA_BEACONS
    def data(f):return json.loads((ROOT/'data'/f).read_text('utf8'))
    import grates
    record={'排水盖板':grates.verify(compare)}
    def point_delta(label,got,ref):
        assert len(got)==len(ref) and got,(label,len(got),len(ref))
        nearest=[min(dist(p,r)for r in ref)for p in got]
        delta=max(max(nearest),max(min(dist(r,p)for p in got)for r in ref))
        compare(label+'数',[len(got)],[len(ref)],'处',0)
        compare(label+'最大对位差',[delta],[0])
    surfaces={}
    for key,row in data('hardscapeFinal.json').items():
        ob=Part(LABELS[key])
        v=ob.points;m=ob.ob.data
        n=len(row['faces'])
        cap=[list(f.vertices)for f in m.polygons if len(f.vertices)==3]
        assert cap==row['faces'],key
        delta=max(dist(p,q)for p,q in zip(v,row['vertices']))
        compare(LABELS[key]+'成品三角顶点最大偏差',[delta],[0.])
        compare(LABELS[key]+'顶面及立边数',[len(cap),len(m.polygons)-n],[n,len(row['walls'])],'面',0)
        assert all(f.normal.z>.9999 for f in m.polygons[:n]),key
        top=v[:len(row['vertices'])]
        assert tuple(ob.ob.location)==(0.,0.,0.),key
        original=np.asarray(row['vertices'],dtype=np.float32)
        assert np.array_equal(original,np.array([tuple(p)for p in top])),key
        surfaces[key]=dict(vertices=[[round(p.x,3),round(p.y,3)]for p in top],faces=cap,
                           readback_xy_m=[[p.x,p.y] for p in top],
                           top_z_m=[round(p.z,7)for p in top])
        if key=='apron':
            from xin_court import grade,RAMP_END,RAMP_START
            pos=np.array([tuple(p)for p in top])
            error=max(abs(z-grade(x,y))for x,y,z in pos)
            assert error<.000002
            a,b,c=pos[np.array(cap)].transpose(1,0,2)
            normals=np.cross(b-a,c-a)
            slope=np.linalg.norm(normals[:,:2],axis=1)/normals[:,2]
            assert abs(slope.max()-.03/(RAMP_END-RAMP_START))<.00002
            record['知新楼顺坡']={'斜面三角形':int(sum(slope>1.e-6)),
                              '最大坡度%':round(float(slope.max())*100.,6),
                              '顶点最大相对高差_mm':round(float(error)*1000.,6)}
    saved=ROOT/'reports/几何记录'
    (saved/'paved.json').write_text(json.dumps(surfaces,separators=(',',':')),'utf8')
    p=Part('东广场｜南北横向通道与两端顺坡')
    compare('通道三个坡段八角点最大差',[max(dist(p.points[j],(x,y,z))for j,(x,y,z)in
        enumerate((x,y,z)for y,z in PLAZA_GRADE for x in (LEFT,RIGHT)))],[0])
    record['通道']=[[round(v.x,4),round(v.y,4),round(v.z,4)] for v in p.points[:8]]
    land=Part('校园地块')
    mesh=land.ob.data;expected=data('lawnTIN.json')
    d=expected['top']
    triangles=[list(f.vertices)for f in mesh.polygons[:d]]
    assert triangles==expected['faces'][:d]
    compare('完整地形网顶点数、表面三角数',[len(land.points),len(triangles)],
            [len(expected['vertices']),d],'项',0)
    compare('地形网保存前后顶点位置最大差',
            [max(dist(v,q)for v,q in zip(land.points,expected['vertices']))],[0])
    bvh=BVHTree.FromPolygons(land.points,triangles,all_triangles=True)
    by_kind={};worst=0.;cases=[]
    for col in ('COL_植被_乔木','COL_植被_灌木'):
        count=0
        for ob in bpy.data.collections[col].objects:
            v=ob.matrix_world.translation
            hit,_,i,_=bvh.ray_cast(Vector((v.x,v.y,1.)),Vector((0,0,-1)),2.)
            elevated=bool(ob.get('草坡贴地'))
            if not elevated and (hit is None or hit.z<.0001):continue
            assert hit is not None
            error=abs(hit.z-v.z)
            cases.append([ob.name,round(v.z,5),round(hit.z,5),round(error*1000,4)])
            worst=max(worst,error)
            count+=1
        by_kind[col]=count
    assert len(cases)>80
    compare('草坡树灌原点至地面最大竖向差',[worst],[0.])
    record['草坡']={'分组':by_kind,'最大竖向差_mm':round(worst*1000,5),
        '说明':'重开存档，对地形面三角形单独做竖向射线求交。统计升高区内的树灌原点。记录为对象、原点 Z、地面 Z 和差值 mm。','射线明细':cases}
    refs=data('detail_site.json')['trees']
    pit=Part('图书馆东广场｜石砌圆树池与双臂灯')
    def select(part,m,dim,z,n=4):
        out=[]
        for p,size in part.horizontal(m,n):
            x,y,h=p
            if abs(h-z)<.0005 and abs(size[0]-dim)<.0005:
                out.append([round(x,4),round(y,4),round(size[0],4),round(size[1],4)])
        return out
    from roofline import WEST,EAST
    from math import sin
    record['图书馆檐口']={}
    for side,x,base,items,sign in (('西',68.86,29.478,WEST,-1),('东',118.974,29.972,EAST,1)):
        cap=Part('图书馆｜'+side+'檐设备、支座和线槽')
        pads=select(cap,'steel',.288,base)
        point_delta('图书馆'+side+'侧设备支座',[p[:2]for p in pads],
                    [(x-.153*sign,y-.452*h*sin(t))for y,z,w,h,t,*_ in items])
        slot=cap.ob.data.materials.find('MAT_mastCase')
        heads=[]
        for face in cap.ob.data.polygons:
            if face.material_index!=slot or len(face.vertices)!=4:continue
            v=[cap.points[j] for j in face.vertices]
            if face.normal.z>.98 and max(d for d in cap.extent(v)[0])-min(cap.extent(v)[0])>.16:
                heads.append([round(float(i),5) for i in sum(v,Vector((0,0,0)))*.25])
        point_delta('图书馆'+side+'侧板件上沿中心',heads,[(x+.044*sign,y,z)for y,z,*_ in items])
        record['图书馆檐口'][side]=heads
    from approach_plan import READOUT,ACADEMICS,BOARDS,BEDS,board,GLOBE_Z
    front=Part('一教｜行道树根圈、三球灯和双幅展板')
    left=select(front,'soil',1.25,.09)
    uplight=select(front,'steel',.311,.072)
    plaques=select(front,'brushed',.17,.072,14)
    point_delta('一教树池',[p[:2] for p in left],ACADEMICS)
    point_delta('一教灯座',[p[:2] for p in uplight],READOUT)
    point_delta('一教展板三柱',[p[:2] for p in plaques],[board(i,t) for i in range(2) for t in (0,.5,1)])
    point_delta('一教球灯上沿',[tuple(v) for v in front.points if v.z>GLOBE_Z+.176],
                [(x,y,GLOBE_Z+.178)for x,y in READOUT])
    beds=Part('博达楼｜石砌长树池和修剪下木')
    units=[]
    for x,y,w,d in BEDS:
        vs=[v for v in beds.points if abs(v.z-.072)<.0001 and abs(v.x-x)<w/2+.001]
        ((a,b),(c,e),_)=beds.extent(vs)
        units.append([round(q,4)for q in ((a+b)/2,(c+e)/2,b-a,e-c)])
    point_delta('博达两处树池平面中心与宽深',units,BEDS)
    from service_detail import CASE_X,CASE_Y,CASE_PITCH,CASE_WIDTH,CASE_DEPTH,BOARD_X,BOARDS as CASES
    service=Part('服务大厅｜浅色箱体、雨帽和基座')
    posts=Part('服务大厅｜双橱窗和弧形雨棚')
    from site_sections import SERVICE_GRADE
    feet=select(service,'stone',CASE_WIDTH+.093,SERVICE_GRADE)
    display=select(posts,'metal',.236,.072)
    point_delta('服务大厅东侧设备基座',[p[:2]for p in feet],
                [(CASE_X+i*CASE_PITCH+CASE_WIDTH/2,CASE_Y+CASE_DEPTH/2)for i in range(3)])
    point_delta('服务大厅西侧橱窗支座',[p[:2]for p in display],[(BOARD_X,y)for pair in CASES for y in pair])
    record['服务大厅']={'箱座':feet,'宣传栏脚':display}
    record['教学前坪']={'一教树池':[[x,y,1.36,1.58]for x,y,_,_ in left],
                    '一教灯座':uplight,'一教展板柱脚':plaques,'博达树池':units}
    soil=select(pit,'soil',PLAZA_SOIL_R*2,.406,48)
    point_delta('东广场树池种植面', [p[:2] for p in soil],refs)
    rim=np.array([v for v in pit.points if abs(v.z-.447)<.00006])
    assert len(rim)==48*len(refs)
    delta=[]
    for x,y in refs:
        radii=np.linalg.norm(rim[:,:2]-[x,y],axis=1)
        near=radii[radii<2.2]
        assert len(near)==48
        delta.append(max(abs(near-PLAZA_PIT_R)))
    compare('树池外压顶半径最大偏差',[max(delta)],[0])
    lamp=select(pit,'silver',.31,.0785,16)
    group=Part('图书馆东广场｜石带短铺、方灯和休息座椅')
    beacon=select(group,'pitGranite',.271,.079)
    seat=select(group,'pitGranite',.314,.079)
    bins=select(group,'steel',.514,.079)
    stand=select(Part('图书馆东广场｜斜面导览架与框边'),'pitGranite',.29,.079,16)
    point_delta('双臂灯底座',[p[:2] for p in lamp],[(x,62+s*30.84)for s in (-1,1)for x in PLAZA_BEACONS])
    point_delta('方灯底座',[p[:2] for p in beacon],[(x,62+s*16.34)for s in (-1,1)for x in PLAZA_BOLLARDS])
    point_delta('座椅支脚',[p[:2]for p in seat],[(x+t*.831,62+s*24.87)for s in (-1,1)for x in PLAZA_BENCHES for t in (-1,1)])
    point_delta('双格分类箱',[p[:2]for p in bins],[(x+2.44,62+s*24.87)for s in (-1,1)for x in PLAZA_BENCHES])
    point_delta('导览架支脚',[p[:2]for p in stand],[(160.127,62+s*18.2+t*.908)for s in (-1,1)for t in (-1,1)])
    base=Part('图书馆东广场｜银色飘带雕塑与题名台座')
    first=select(base,'stone',26.751,.079)
    assert len(first)==1
    compare('雕塑台阶与通道东沿间净距',[first[0][0]-first[0][2]/2-RIGHT],[.404])
    record['设施']={'银杏树池':[[x,y,PLAZA_PIT_R*2,PLAZA_PIT_R*2] for x,y,w,h in soil],'双臂灯':lamp,
         '方灯':beacon,'座椅支脚':seat,'双格分类箱':bins,'导览架支脚':stand,'雕塑台阶':first}
    from street_audit import inspect
    record['沿路设施'],record['沿路支承']=inspect(Part,compare)
    record['说明']='从存档读取底座的中心 XY 与长宽。树池取整圈压顶核验后的外径，圆形底座采用实际截面外接矩形。'
    (saved/'site_audit.json').write_text(json.dumps(record,ensure_ascii=False,indent=1),'utf8')
    return {'草坡植株':by_kind,'接地最大差_mm':round(worst*1000,5),'设施底座':{k:len(v) for k,v in record['设施'].items()}}


def street_bases(Part):
    record={}
    def select(part,m,dim,z,n=4):
        out=[]
        for p,size in part.horizontal(m,n):
            x,y,h=p
            if abs(h-z)<.0005 and abs(size[0]-dim)<.0005:
                out.append([round(x,4),round(y,4),round(size[0],4),round(size[1],4)])
        return out
    main=Part('修业大道｜路灯 座椅 分类桶')
    globes=select(main,'#69665F',.407,.0615)
    lamps=select(main,'steel',.43,.025)
    high=select(main,'metal',.38,.005,16)
    seats=select(main,'wood',2.,.4715)
    cans=select(main,'silver',1.04,1.06)
    boards=select(main,'red',.16,0.)
    posts=select(main,'steel',.13,.005)
    assert len(seats)%6==0 and sorted(set(p[0]for p in seats))
    seatframes=[]
    for i in range(0,len(seats),6):
        x,y,*_=seats[i]
        assert all(q[0]==x for q in seats[i:i+6])
        seatframes.append([x,round(y+.237,4),2,.77])
    record['沿路设施']={'五球环灯':globes,'庭院灯':lamps,'高杆灯':high,
        '分类桶':cans,'长椅':seatframes,'公告栏立柱':boards,'方向牌立柱':posts}
    assert all(record['沿路设施'].values()),record['沿路设施']
    return record['沿路设施']

if __name__=='__main__':
    import sys,bpy
    sys.path.insert(0,str(ROOT/'scripts'))
    from check_landmarks import Part
    if '--baseline' in sys.argv:
        assert Path(bpy.data.filepath).name=='HNBEMC-1.0.0.blend'
        (ROOT/'reports/1.0.0_沿路底座.json').write_text(json.dumps(street_bases(Part),ensure_ascii=False,indent=1),'utf8')
    else:
        def compare(name,v,t,units='m',eps=.001):
            assert len(v)==len(t) and all(abs(a-b)<=eps for a,b in zip(v,t)),(name,v,t)
        print(verify(compare,Part))
