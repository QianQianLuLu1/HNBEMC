"""Measure landmark geometry on the reopened final scene, in world metres.

All values are read from the stored vertices, independent of object display
properties. The tolerances detect generation/transform errors, not survey error.
"""
from math import dist
from collections import Counter
import bpy,json
from site_sections import GATE_AXIS
from mathutils import Vector
from pathlib import Path
from site_sections import (GATE_PIER,GATE_X,LIB_AXIS,GATE_ORB,GATE_FLOOR,POOL_WATER,
    POOL_STONES,POOL_COLUMN_X,POOL_COLUMNS,WEST_FLIGHTS,WEST_TREAD,WEST_LANDING,
    WEST_RISE,WEST_HALF,ZHOU_XY,ZHOU_Z,ZHOU_STELE,TRACK_INNER,TRACK_LANE,
    SPORT_FLOOR,oval_geometry,FOOTBALL,TURF_HALF,LAKE_LEVEL,POND_LEVEL,lake_walk,
    LOOKOUT,BOARDWALK)
ROOT=Path(__file__).resolve().parents[1]

def read(file):return json.loads((ROOT/file).read_text('utf8'))

class Part:
    def __init__(self,name):
        self.ob=bpy.data.objects['SM_'+name]
        self.points=[self.ob.matrix_world@v.co for v in self.ob.data.vertices]
    def extent(self,points=None):
        pts=self.points if points is None else points
        return tuple((min(col),max(col))for col in zip(*pts))
    def horizontal(self,mat,sides=4):
        slot=self.ob.data.materials.find('MAT_'+mat)
        assert slot>=0,(self.ob.name,mat)
        for f in self.ob.data.polygons:
            if f.material_index!=slot or len(f.vertices)!=sides:continue
            dims=self.extent([self.points[i] for i in f.vertices])
            if dims[2][1]-dims[2][0]<.00015:
                yield tuple((a+b)/2 for a,b in dims),tuple(b-a for a,b in dims)

def additional(compare,by_id):
    """Check added features on the reopened mesh. Do not use stored user properties."""
    from math import cos,sin,tau
    from mathutils.kdtree import KDTree
    from site_sections import (DAIS_X as X,DAIS_Y as Y,DAIS_HEIGHT as H,DAIS_EAVES as E,
        DAIS_BAY as W,DAIS_SILL,DAIS_FRONT,BADMINTON,PAVILION,blue_peak,COURT_DATUM)
    from track_stations import EAVE_SECTIONS,PAVILION_PHASE
    from gate_stations import SPOTS,LAMP_X,world,local
    records={q['id']:q for q in read('data/buildings.json')}
    def vertcheck(title,part,targets,eps=.001):
        tree=KDTree(len(part.points))
        for i,v in enumerate(part.points):tree.insert(v,i)
        tree.balance()
        compare(title,[max(tree.find(q)[2]for q in targets)],[0.],eps=eps)
    def mesh(uid):
        obj=by_id[str(uid)]
        assert obj.name.startswith('SM_')
        return Part(obj.name[3:])
    from gate_stations import crest_prism
    from site_sections import wing_end
    vertcheck('西门斜顶徽墙顶角最大偏移',Part('西门｜校徽墙与徽章'),[world(q) for q in crest_prism()[4:]])
    vertcheck('西看台两侧膜角锚点最大偏移',Part('西看台｜三跨白色张拉膜与弧肋'),[wing_end(s) for s in (-1,1)])
    audio=Part('西看台｜双侧吊挂音箱、走线与檐下投光灯')
    boxes=[p for p,d in audio.horizontal('daisAudio') if abs(d[0]-.504)<.001]
    compare('吊装箱体上下表面数',[len(boxes)],[16],'面',0)
    sail=Part('西看台｜三跨白色张拉膜与弧肋')
    posts=[p for p,d in sail.horizontal('stoneCourse',16)
            if abs(d[0]-.534)<.001 and abs(p[2]-H-.2075)<.001]
    compare('西看台膜柱柱础数量',[len(posts)],[4],'座',0)
    compare('西看台四柱沿场地的三个净轴距',
            [b-a for a,b in zip(sorted(p[1]for p in posts),sorted(p[1]for p in posts)[1:])],[W]*3)
    compare('四柱柱础中心至台口基准线',sorted(X-p[0]for p in posts),[2.559]*4)
    canopy=[(X+DAIS_FRONT,Y+(j-1.5)*W,E) for j in range(4)]
    canopy.extend((X+DAIS_FRONT-.54,Y+(j-1)*W,E+.069) for j in range(3))
    vertcheck('三跨膜顶前沿四个接缝及三处跨中最高点的最大位置差',sail,canopy)
    slot=sail.ob.data.materials.find('MAT_tensioned')
    faces=[p for p in sail.ob.data.polygons if p.material_index==slot and len(p.vertices)==4]
    compare('三跨膜顶连续曲面四边形数量',[len(faces)],[3*18*10],'片',0)
    masonry=Part('西看台｜灰砖台基、内凹门洞与高窗')
    glass=[p for p,d in masonry.horizontal('glass3') if abs(p[2]-DAIS_SILL-.739)<.001 and abs(d[1]-1.36)<.001]
    compare('西看台两侧高窗上缘中心纵坐标',sorted(p[1] for p in glass),[Y-5.65,Y+5.65])
    front=Part('图书馆｜西檐外框、透空格栅和内顶梁')
    fins=[p for p,d in front.horizontal('trussSteel') if abs(p[2]-27.684)<.001 and abs(d[1]-.083)<.001]
    compare('图书馆两翼西檐各 29 根格栅',sorted(p[1]for p in fins),
        sorted(LIB_AXIS+s*(16.546+i*(27.456-16.546)/28)for s in (-1,1)for i in range(29)))
    middle=[(p,d) for p,d in front.horizontal('trussSteel') if abs(p[0]-75.414)<.001]
    compare('图书馆门厅后排透空格栅上下沿',[min(p[2]for p,d in middle),max(p[2]for p,d in middle)],[23.1705,26.6015])
    for uid,edge,offsets,z,mat,title in ((645821113,4,[-3.628,-2.061,2.061,3.628],.325,'tongueGranite','一教学楼'),
                                        (645821111,0,[-2.738,2.738],.568,'plinthGranite','博达楼')):
        p,q=map(Vector,records[uid]['points'][edge:edge+2])
        along=(q-p).normalized();out=Vector((along.y,-along.x))
        center=(p+q)*.5+out*2.47
        bases=[xy for xy,size in mesh(uid).horizontal(mat) if abs(xy[2]-z)<.0003 and .782<size[0]<.89]
        compare(title+'门廊前排柱础数',[len(bases)],[len(offsets)],'座',0)
        compare(title+'前排台座最大定位差',[max(min(dist((*tuple(center+along*u),z),a) for a in bases) for u in offsets)],[0.])
    lights=Part('西门｜六座挑臂投光灯、线管与安装座')
    bolts=[local(p) for p,d in lights.horizontal('brushed',6) if abs(p[2]-7.8055)<.001]
    compare('西门六盏投光灯固定座的双螺栓间距及位置',
            sorted(p[1]for p in bolts),sorted(t+s*.088 for t in SPOTS for s in (-1,1)))
    compare('西门六座投光灯安装固定面局部横坐标最大偏移',[max(abs(p[0]-LAMP_X-1.297) for p in bolts)],[0])
    shed=Part('六角亭｜青石基座、柱础与朱漆柱')
    pillars=[p for p,d in shed.horizontal('stone',18)if abs(p[2]-.4485)<.00005 and abs(d[0]-.492)<.00005]
    compare('亭柱下层石础数量',[len(pillars)],[6],'座',0)
    def corners(r,z):
        return [(PAVILION[0]+r*cos(PAVILION_PHASE+i*tau/6),PAVILION[1]+r*sin(PAVILION_PHASE+i*tau/6),z)for i in range(6)]
    compare('六角亭下层柱心至设计位置最大偏移',
            [max(min(dist(p,q)for p in pillars)for q in corners(1.939,.4485))],[0.])
    roof=Part('六角亭｜双重攒尖顶与绿琉璃瓦')
    for s,(_,r,z,_,rise) in zip(('下','上'),EAVE_SECTIONS):
        vertcheck('重檐亭'+s+'檐六个翼角最大空间偏移',roof,corners(r,z+rise))
    compare('重檐亭宝顶标高',[roof.extent()[2][1]],[7.368])
    for uid in (1318424887,1318424886):
        vertcheck(records[uid]['name']+'蓝屋面东端脊尖最大偏移',mesh(uid),[blue_peak(records[uid])])
    court=Part('两片羽毛球场｜双打与单打界线')
    lines=[(p,d)for p,d in court.horizontal('#F6F5E8') if abs(p[2]-COURT_DATUM-.0922)<.0001]
    compare('双打两侧边线及底线面数',[len(lines)],[8],'条',0)
    edges=sorted((round(x,4),round(y,4))for (x,y,z),d in lines if d[1]>13.4)
    expected=sorted((x+s*3.05,y)for x,y in BADMINTON for s in (-1,1))
    compare('两片羽毛球场双打边线中心最大偏移',[max(dist(p,q)for p,q in zip(edges,expected))],[0])
    compare('两片羽毛球场底线中点纵坐标',sorted(p[1]for p,d in lines if d[0]>6),sorted(y+s*6.7 for _,y in BADMINTON for s in (-1,1)))
    from track_stations import POLES
    posts=Part('东直道｜树池、灰绿拼砖与导水沟')
    bases=[p for p,d in posts.horizontal('metal') if abs(d[0]-.406)<.001 and abs(p[2]-.2085)<.001]
    compare('东直道灯座数量',[len(bases)],[len(POLES)],'座',0)
    compare('东直道灯座逐点最大偏移',[max(min(dist(p[:2],q) for p in bases)for q in POLES)],[0.])
    from bank_finish import silt_at
    water=Part('东湖｜水域')
    attr=water.ob.data.attributes['近岸色斑'].data
    compare('东湖色斑属性点数',[len(attr)],[len(water.points)],'点',0)
    compare('东湖浅水色斑最大权值差',[max(abs(silt_at(p.x,p.y)-a.value)for a,p in zip(attr,water.points))],[0.],'权重')
    from mathutils.bvhtree import BVHTree
    for name in ('东湖','校内景观池'):
        slope=Part(name+'｜起伏驳岸')
        test=BVHTree.FromPolygons(slope.points,[tuple(p.vertices) for p in slope.ob.data.polygons],all_triangles=True)
        err=[]
        for o in bpy.data.collections['东湖｜滨水植物与岸石'].objects:
            if not o.name.startswith(('岸_莎草_','岸_卵石_')):continue
            x,y,z=o.matrix_world.translation
            if (x>0)!=(name=='校内景观池'):continue
            p,*_=test.ray_cast((x,y,4.),(0.,0.,-1.),10.)
            if p is None:raise ValueError(o.name+' 无对应岸坡')
            depth=.017 if name=='东湖' else (.021 if o.name.startswith('岸_卵石_')else .015)
            err.append(abs(p.z-depth-z))
        assert len(err)>100
        compare(name+'岸坡 %d 组莎草和卵石根部埋深最大误差'%len(err),[max(err)],[0.],eps=.005)

    # Re-read the building shell, beveled edges and the detached gallery.
    from laboratory import ID,AXIS,SOUTH,NORTH,PIERS_Y,W,LOW,HIGH,RED,EDGE
    from entry_verges import RAILS,LAMPS
    from track_stations import FLAG_STATION,FLAG_OFFSET,FLAG_LEVEL
    from buildings import Wall
    from site_sections import CLASSROOMS,TRACK_TREES
    from streetscape import avenue_y
    import residences as apt
    for uid in apt.SOUTH_PAIR:
        building=mesh(uid);rec=records[uid]
        edges=[Wall(a,b) for a,b in zip(rec['points'],rec['points'][1:]+rec['points'][:1])]
        targets=sorted(f.pos(f.L/2,.262,rec['height']+.662)for f in edges if f.c<-.99 and f.L>3.54)
        caps=sorted(p for p,d in building.horizontal('#5176A5')if abs(p[2]-rec['height']-.662)<.001)
        compare(rec['name']+'北立面分段蓝檐数量',[len(caps)],[len(targets)],'段',0)
        compare(rec['name']+'檐带顶面中点最大偏移',[max(dist(a,b)for a,b in zip(caps,targets))],[0.])
    link=Part('实验楼｜一教北侧架空连廊（推估）')
    supports=[(p,d)for p,d in link.horizontal(RED)if abs(p[2]-.531)<.001 and abs(d[0]-.502)<.001]
    compare('架空廊桥柱脚数量',[len(supports)],[4],'座',0)
    compare('四个柱脚中心最大偏移',[max(min(dist((AXIS+s*.918,y,.531),p)
              for p,d in supports)for y in PIERS_Y for s in (-1,1))],[0])
    compare('四个柱脚截面宽深最大偏移',[max(dist((.502,.621),d[:2])for p,d in supports)],[0])
    vertcheck('两排边柱压顶各十三处的顶角偏移',link,
        [(AXIS+s*(W*.5-.118+.1275),SOUTH+(NORTH-SOUTH)*j/12+.1215,LOW+(HIGH-LOW)*j/12+1.26)
           for s in (-1,1)for j in range(13)])
    for uid,index,y,h,width,title in ((ID,2,NORTH,HIGH,1.979,'实验楼'),(645821113,12,SOUTH,LOW,2.116,'一教')):
        f=Wall(*records[uid]['points'][index:index+2]);u=(AXIS-f.x)/f.c
        compare(title+'门轴与廊桥端点收口偏移（允许嵌入墙体）',
            [abs(f.pos(u,0,h)[1]-y)],[0],eps=.075)
        vertcheck(title+'二层门楣两端与廊桥轴线、踏面高程的相对位置',mesh(uid),
             [f.pos(u+s*(width+.332)*.5,.183+.333*.5,h+2.817+.086)for s in (-1,1)])
    f=Wall(*records[ID]['points'][2:4])
    u=(AXIS-f.x)/f.c
    vertcheck('实验楼正面三排各十处窗台外角',mesh(ID),
        [f.pos(u+s*(3.724+3.784*k)+1.2655,.3085,12.48*j/3+2.181-2.061/2-.154+.054)
           for j in range(3) for s in (-1,1) for k in range(5)])
    rails=Part('东门｜两侧红砖短墙和铁艺栏片')
    columns=[(p,d)for p,d in rails.horizontal('gateBase') if abs(p[2]+.0345)<.001]
    expected=[(x+i*L/n,y) for x,y,sign,L,n in RAILS for i in range(n+1)]
    compare('东门三段铁艺围墙落地柱数',[len(columns)],[len(expected)],'座',0)
    compare('东门铁艺围墙十六处柱脚中心最大偏移',[max(min(dist(q,p[:2])
              for p,d in columns)for q in expected)],[0])
    vertcheck('东门沿路墙柱白球顶点与各柱轴线、顶高的最大偏移',rails,
            [(*q,3.129) for q in expected])
    compare('东门围墙各跨最上层横杆总数',
            [sum(abs(p[2]-2.1345)<.001 and d[0]>3 for p,d in rails.horizontal('#2D3029'))],
            [sum(r[-1] for r in RAILS)],'跨',0)
    tablet=Part('致广楼｜东侧小景石与红字')
    compare('致广楼题字石底部和斜顶的标高',tablet.extent()[2],(-.035,1.339))
    from plaza_stations import COURT_SPAN,court_wire
    span=Part('致广楼｜庭院上方三道架空线与两端杆件')
    feet=[p for p,d in span.horizontal('gateBase',16) if p[2]<0]
    compare('致广楼庭院两处杆座中心及底部标高最大偏移',
            [max(min(dist((x,y,-.035),p)for p in feet)for x,y,_ in COURT_SPAN)],[0])
    vertcheck('致广楼三线两端及四分点处外缘至推估线心的距离',span,
        [court_wire(j/4,s)for s in (-1,0,1)for j in range(5)],eps=.012)
    lamps=Part('东门｜侧路挑臂灯与红色挂板')
    foot=[(p,d)for p,d in lamps.horizontal('#85817A') if p[2]<0]
    compare('东门挑臂灯落地基座数',[len(foot)],[len(LAMPS)],'座',0)
    compare('东门挑臂灯柱与底座最大轴差',[max(min(dist((x,y),p[:2])for p,d in foot)
            for x,y,s in LAMPS)],[0])
    front=[(x,y,s) for x,y,s in LAMPS if x>280]
    vertcheck('东门两排低挑臂灯的灯罩顶点位置',lamps,
        [(x,y+s*1.418,5.068) for x,y,s in front])
    from site_sections import GATE_TRIM,GATE_BEDS
    planters=Part('东门｜边缘花槽与整形灌木')
    soil=[p for p,d in planters.horizontal('soil') if abs(p[2]-.47)<.001]
    compare('东门两侧分隔种植槽数量',[len(soil)],[len(GATE_BEDS)],'段',0)
    compare('东门沿路四处槽土中心偏移',[max(min(dist(p,((a+b)/2,y,.47))for p in soil)
            for a,b,y,_ in GATE_BEDS)],[0])
    shrubs=[o for o in bpy.data.collections['COL_植被_灌木'].objects if o.name.startswith('SM_东门整形灌木_')]
    compare('东门沿路高干修剪灌木数',[len(shrubs)],[len(GATE_TRIM)],'株',0)
    roots=[]
    for o in shrubs:
        # Trunk vertices in the first bottom cap, transformed back to world space.
        ring=[o.matrix_world@v.co for v in o.data.vertices[:12]]
        roots.append(sum(ring,Vector())/12)
    compare('东门沿路高干灌木的根部定位和入土深度偏移',
            [max(min(dist(p,q)for p in roots)for q in GATE_TRIM)],[0])
    from street_audit import globe_points
    avenue=globe_points(Part)
    from site_sections import AVENUE_BALL,AVENUE_ARM,AVENUE_LAMPS,lamp_station
    taps=[lamp_station(x,s) for x in AVENUE_LAMPS for s in (-1,1)]
    vertcheck('修业大道四对路灯顶球顶点',avenue,[(a,b,3.289+AVENUE_BALL)for a,b in taps])
    vertcheck('修业大道八杆各四盏侧球的顶点',avenue,
        [(a+AVENUE_ARM*cos(t),b+AVENUE_ARM*sin(t),2.799+AVENUE_BALL)
         for a,b in taps for t in (0,tau/4,tau/2,3*tau/4)])
    from avenue_paint import LEVEL
    street=Part('修业大道｜导向箭头')
    def at(x):return 62.947+(x+273.077)*(64.009-62.947)/(-182.015+273.077)
    vertcheck('修业大道两侧指路箭头尖端',street,
        [(x,at(x)+d,LEVEL)for x,d in [(-252.23,-1.303),(-254.25,2.121)]])
    lines=Part('老教学区｜门廊广场、网格禁停标线及台阶踏面')
    for (x,y,_,_),sx,w,front,depth,where in zip(CLASSROOMS[:2],[-.099,0],[4.557,4.827],[5.684,4.401],
                                                 [5.003,6.286],['博达楼','一教学楼']):
        vertcheck(where+'禁停区顶点间距与进深',lines,[(x+sx+s*(w+.113)/2,y-front-j*depth+(1-2*j)*.058,.0535)
              for s in (-1,1) for j in (0,1)])
    roots=[o for o in bpy.data.collections['COL_植被_乔木'].objects if o.data.name.startswith('BOT_修业大道高干香樟_')]
    compare('大道两株行道树和东直道场门高干树根部最大偏移',
        [max(min(dist((*p,z),o.matrix_world.translation)for o in roots)
             for p,z in [((-268.339,70.486),.106),((-267.91,55.94),.106),(TRACK_TREES[3],.102)])],[0])
    mast=Part('北弯道｜分缝石材旗座与升降索')
    cx,cy,r,t,_=oval_geometry(read('data/site.json')['track']['points'])
    # bend_audit.garden measures the north bend by supporting surface.
    # Scan all other meshes for vertices above the pitch.
    import numpy as np
    fx,fy,fw,fh=FOOTBALL
    allowed={'SM_足球场_人造草坪','SM_足球场｜两端球门与角旗',
             'SM_田径场｜南半场训练小球门·西','SM_田径场｜南半场训练小球门·东'}
    foreign=0
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob.name in allowed:continue
        m=ob.matrix_world
        bound=[m@Vector(p) for p in ob.bound_box]
        if (max(t.z for t in bound)<=.104 or max(p.x for p in bound)<fx-fw/2 or
            min(p.x for p in bound)>fx+fw/2 or max(p.y for p in bound)<fy-fh/2 or
            min(p.y for p in bound)>fy+fh/2):continue
        coords=np.empty((len(ob.data.vertices),3),dtype=np.float32)
        ob.data.vertices.foreach_get('co',coords.ravel())
        data=coords@np.asarray(m.to_3x3()).T+np.asarray(m.translation)
        count=np.count_nonzero((abs(data[:,0]-fx)<fw/2)&(abs(data[:,1]-fy)<fh/2)&(data[:,2]>.104))
        if count:print('场内其他网格',ob.name,count)
        foreign+=int(count)
    compare('足球白线内高于草面且不属场地标线和球门的其他网格顶点数',[foreign],[0],'顶点',0)
    ferrule=[p for p,d in mast.horizontal('brushed',24)if abs(p[2]-FLAG_LEVEL-.017)<.0001 and abs(d[0]-.21)<.001]
    compare('北弯道旗杆底盘中心',ferrule[0],
        (cx+(r+FLAG_OFFSET)*cos(FLAG_STATION),cy+t+(r+FLAG_OFFSET)*sin(FLAG_STATION),FLAG_LEVEL+.017))
    compare('旗座径向范围完全在第八道外沿与矮墙内缘之间',
        [int(all(.026<dist((cx,cy+t),p.xy)-r<.618 for p in mast.points if p.z<.413))],[1],'判定',0)
    from track_stations import BEND_CAP,BEND_RADII
    kerb=Part('田径场｜内道排水、弯道矮墙及入口')
    tops=[p for p in kerb.points if abs(p.z-BEND_CAP)<.0001 and p.y>cy+t]
    compare('北弯道矮墙内缘至第八道外侧线的径向间距',
            [min(dist(p.xy,(cx,cy+t))-r for p in tops)],[BEND_RADII[0]])
    slot=kerb.ob.data.materials.find('MAT_trackCap')
    coping=[kerb.points[i] for f in kerb.ob.data.polygons if f.material_index==slot for i in f.vertices]
    compare('北弯道石压顶的上下缘标高',[min(p.z for p in coping),max(p.z for p in coping)],
        [BEND_CAP-.0705,BEND_CAP])
    from gate_stations import BRIDGE_POSTS
    boundary=Part('东湖公园｜西门桥头分隔柱、花岗岩嵌带与步道灯')
    heads=[p for p,d in boundary.horizontal('postGranite',20) if abs(p[2]-.614)<.001]
    compare('西门桥头分隔柱数量',[len(heads)],[len(BRIDGE_POSTS)],'根',0)
    compare('西门桥头分隔柱顶点距嵌带中心最大偏移',
        [max(min(dist(p,(*q,.614)) for p in heads)for q in BRIDGE_POSTS)],[0])
    from plaza_stations import (GRATES,GUANG_PAVING,GUANG_DARK,GUANG_AXIS_RATIO,
        GUANG_POT_R,GUANG_POT_ASPECT,GUANG_BLOCK,GUANG_SAGO,border,BAMBOO_EDGE,WEST_EDGE)
    from site_sections import GARDEN_RINGS
    garden=Part('致广楼｜双环绿篱广场')
    vertcheck('致广楼庭院白色卵石带内外圈的轴端',garden,
        [border(rr,tau*k/4) for k in range(4) for rr in (GUANG_PAVING[0],GUANG_PAVING[1]-GUANG_BLOCK)])
    vertcheck('致广楼庭院车行侧深色卵石带的轴端',garden,
        [border(rr,tau*k/4,.112,1.)for rr in (GUANG_DARK,GUANG_PAVING[2]-.078)for k in range(4)])
    vertcheck('致广楼两环花池压顶长、短轴的端点',garden,
        [(x+(GUANG_POT_R+.016)*cos(tau*k/4),y+GUANG_POT_ASPECT*(GUANG_POT_R+.016)*sin(tau*k/4),.253)
         for x,y in GARDEN_RINGS for k in range(4)])
    sago=Part('致广楼｜北门花坛和苏铁')
    x,y,h=GUANG_SAGO
    vertcheck('北门花坛苏铁主茎上缘与花台位置',sago,
        [(x+.121*h*cos(tau*k/13),y+.121*h*sin(tau*k/13),.125+h*(.313+.298)) for k in range(13)])
    from plaza_stations import GUANG_SIGNS,GUANG_KERB,verge_at
    verge=Part('致广楼｜环道东侧弧形草坪与分段路缘')
    ends=[verge_at(GUANG_KERB[0]+(GUANG_KERB[1]-GUANG_KERB[0])*(i+.5)/21,
                   GUANG_PAVING[-1]+.098) for i in range(21)]
    vertcheck('致广楼庭院题字前二十一块弧形路缘的外缘中点',verge,[(*q,.035)for q in ends])
    letters=[bpy.data.objects['TXT_致广楼庭院东侧_'+c]for c in '为时养器']
    compare('致广楼东侧四个独立文字对象中心最大偏移',
          [max(dist(obj.matrix_world.translation,(*q,1.43)) for obj,q in zip(letters,GUANG_SIGNS))],[0])
    grates=Part('致美楼｜北广场两处排水篦子')
    vertcheck('北广场两处排水篦子的八个定位角',grates,[(*q,.0623) for g in GRATES for q in g])
    # Each of the two top plates has four outside edges and 21 real
    # eight-sided openings. Count vertical side walls on the rendered mesh.
    slot=grates.ob.data.materials.find('MAT_drainSteel')
    rims=[f for f in grates.ob.data.polygons if len(f.vertices)==4 and f.material_index==slot
          and min(grates.points[i].z for i in f.vertices)>.062
          and max(grates.points[i].z for i in f.vertices)>.068]
    compare('致美楼两座篦子开孔及外框的竖向边壁数',[len(rims)],[2*(3*7*8+4)],'面',0)
    apron=Part('致美楼｜北广场混凝土接缝与两侧转角绿地')
    vertcheck('北广场混凝土为篦子留孔的八个底角',apron,[(*q,.03)for g in GRATES for q in g])
    vertcheck('致美楼两侧花池道路转角线',apron,[(*p,.06)for p in BAMBOO_EDGE+WEST_EDGE])
    from plaza_stations import APRON_COVERS,APRON_JOINTS
    joints=[p for p,d in apron.horizontal('#6B6156')if p[2]>.062]
    compare('致美楼北广场交叉与错开接缝的主要直线段数',[len(joints)],[len(APRON_JOINTS)],'段',0)
    compare('致美楼北广场分缝中点最大位置差',
        [max(min(dist(((p[0]+q[0])/2,(p[1]+q[1])/2),j[:2])for j in joints)
             for p,q in APRON_JOINTS)],[0])
    covers=[p for p,d in apron.horizontal('#5F5C54',40)if p[2]>.065]
    compare('致美楼北广场两处圆井盖的底盘中心最大位置差',
       [max(min(dist((x,y),p[:2])for p in covers)for x,y,r,a in APRON_COVERS)],[0])
    from gym_geometry import (mapped,inner,quadrilateral,NW_HYDRANT,GYM_TITLE,TITLE_NORTH,
                              northwest,paving_north,paving_west,island_stripe,NORTH_LID)
    pavement=Part('致美楼｜北入口沥青面与西侧混凝土接口')
    vertcheck('致美楼西北两种铺装面在花池转角处平接',pavement,[(*q,.0683)for q in paving_north()+paving_west()])
    stripes=Part('致美楼｜绿岛前白线与近侧井盖')
    lids=[p for p,d in stripes.horizontal('#5F5C54',40) if p[2]>.068]
    compare('致美楼西北近侧井盖中心',lids[0][:2],NORTH_LID)
    top=[p for p,d in stripes.horizontal('roadline')if p[2]>.07]
    route=island_stripe()
    compare('致美楼绿岛前白线各段中点平面偏移',
           [max(min(dist(((a[0]+b[0])/2,(a[1]+b[1])/2),p[:2])for p in top)for a,b in zip(route,route[1:]))],[0])
    garden=Part('致美楼｜转角绿岛、排水槽和消防栓')
    vertcheck('致美楼西北绿岛的外缘折点',garden,[(*q,.277) for q in northwest()])
    hydrant=(*mapped(quadrilateral(),*inner(*NW_HYDRANT)),1.209)
    vertcheck('致美楼西北绿岛消防栓顶点',garden,[hydrant])
    signs=[bpy.data.objects[f'TXT_致美楼北门_{i}_{ch}'] for i,ch in enumerate(GYM_TITLE,1)]
    assert ''.join(q.data.body for q in signs)=='體育中心'
    compare('致美楼北门四字题名中心位置偏移',
           [max(dist(o.matrix_world.translation,(*mapped(quadrilateral(),*inner(x,y)),z))
             for o,(x,y,z) in zip(signs,TITLE_NORTH))],[0])
    # Store actual mesh bases for the separate planar clearance test.
    def footprints(source):
        return [[round(a,5)for a in (*p[:2],*d[:2])]for p,d in source]
    return {'连廊柱础':footprints(supports),'东门墙柱':footprints(columns),'侧路路灯':footprints(foot)}

def stair_contacts(compare):
    """Check actual bearing surfaces beneath the rail sockets, including the rim."""
    from mathutils.bvhtree import BVHTree
    from site_sections import SHIXIN_FLOOR
    stair=Part('时新楼候选｜花岗石台阶、坡道和金属栏杆')
    yard=Part('时新楼候选｜西侧门坪、花箱和步道')
    def deck(part,key):
        mesh=part.ob.data
        slot=mesh.materials.find('MAT_'+key)
        polys=[f.vertices[:] for f in mesh.polygons if
               f.material_index==slot and f.normal.z>.99999]
        assert slot>=0 and polys
        return BVHTree.FromPolygons(part.points,polys)
    stone=deck(stair,'trainingStone')
    apron=deck(yard,'shixinCourt')
    mesh=stair.ob.data
    slot=mesh.materials.find('MAT_steel')
    sockets=[f for f in mesh.polygons if f.material_index==slot and len(f.vertices)==12 and f.normal.z<-.99999]
    ends=[]
    for f in sockets:
        rim=[stair.points[k] for k in f.vertices]
        centre=sum(rim,Vector())/len(rim)
        at_grade=abs(centre.z-SHIXIN_FLOOR)<.0001
        errors=[]
        for p in [centre,*rim]:
            # Pick the uppermost stone surface under that XY, independent of
            # the saved post height. A second riser through the base must fail.
            hits=[t.ray_cast(Vector((p.x,p.y,4.)),Vector((0,0,-1)))[0] for t in (stone,apron)]
            assert hits[int(at_grade)] is not None, (f.index,tuple(p))
            errors.append(p.z-max(q.z for q in hits if q is not None))
        ends.append({'底座面号':f.index,'底心_m':[round(x,6) for x in centre],
                     '支承':'地坪' if at_grade else '踏面','底面最大绝对高差_mm':round(max(map(abs,errors))*1000,5)})
    compare('时新楼候选入口两侧栏杆的地坪与踏面支座数',
            [sum(t['支承']==kind for t in ends) for kind in ('地坪','踏面')],[2,10],'处',0)
    compare('时新楼候选栏杆底心和边圈共156处与实模石面的最大高差',
            [max(t['底面最大绝对高差_mm'] for t in ends)],[0],'mm',.10)
    compare('时新楼候选门厅平台基底与栏杆最低标高',
            [stair.extent()[2][0],min(t['底心_m'][2] for t in ends)],[0,SHIXIN_FLOOR])
    return ends

def audit(by_id):
    sc=bpy.context.scene;site=read('data/site.json')
    seen=[]
    def compare(name,actual,expected,unit='m',eps=.001):
        a=[float(i)for i in actual];e=list(expected)
        ok=len(a)==len(e) and len(e)>0 and all(abs(u-v)<=eps for u,v in zip(a,e))
        seen.append({'部位':name,'单位':unit,'网格读数':[round(u,5)for u in a],
                     '预期':[round(u,5)for u in e],'通过':ok})
        assert ok,(name,a,e)
    # The marble shafts are a little slimmer than the coping below the orb.
    for s,word in ((1,'北'),(-1,'南')):
        main=Part('东门｜'+word+'门柱和白石收口')
        z0,z1=main.extent()[2]
        d,w,h=GATE_PIER
        compare(word+'门柱底和压顶上缘',(z0,z1),(GATE_FLOOR,h+.142))
        ob=Part('东门｜'+word+'柱顶白球')
        dims=ob.extent()
        compare(word+'白球球心',[(a+b)/2 for a,b in dims],(GATE_X,GATE_AXIS+s*d,GATE_ORB[0]))
        compare(word+'白球三个方向直径',[b-a for a,b in dims],[GATE_ORB[1]*2]*3)
    title=bpy.data.objects['标识_东门校名石题字']
    profile=read('data/identity.json')['eastTitle']
    compare('校名石曲线浮雕中心',title.matrix_world.translation,profile['centre'])
    abscissa=[p.co.x for spline in title.data.splines for p in spline.points]
    compare('校名石整行笔画宽度和字面凸出量',
        [max(abscissa)-min(abscissa),title.data.extrude+title.data.bevel_depth],
        [profile['span'],profile['front']],eps=.003)
    # Count the top faces of the actual cylinders, not custom properties.
    pool=Part('图书馆西池｜下沉水面')
    compare('西池水面',[pool.extent()[2][1]],[POOL_WATER])
    stones=Part('图书馆西池｜二十块圆汀步和六根分节石柱')
    caps=[p for p,d in stones.horizontal('coolStone',40) if abs(d[0]-.576)<.001]
    posts=[p for p,d in stones.horizontal('coolStone',48) if abs(d[0]-.54)<.001]
    compare('汀步、分节柱数量',[len(caps),len(posts)],[len(POOL_STONES),len(POOL_COLUMNS)*2],'个',0)
    compare('各汀步圆心距设定点最大偏移',[max(min(dist(t,p[:2])for p in caps) for t in POOL_STONES)],[0])
    expect=[(POOL_COLUMN_X,LIB_AXIS+s*d,h+.0015) for s in (-1,1) for d,h in POOL_COLUMNS]
    compare('石柱顶面圆心最大偏移',[max(min(dist(t,p)for p in posts)for t in expect)],[0])
    steps=Part('图书馆｜西阶踏面、梯帮和三层花池')
    run=(WEST_LANDING-WEST_TREAD)/WEST_FLIGHTS
    tread=[p for p,d in steps.horizontal('stepFace') if abs(d[0]-run-.014)<.001 and abs(d[1]-2*WEST_HALF)<.001]
    # Thin nosings have two faces. Select the higher of the two at each X.
    levels=sorted((x,max(p[2] for p in tread if p[0]==x))for x in set(p[0] for p in tread))
    compare('西门踏步数',[len(levels)],[WEST_FLIGHTS],'级',0)
    compare('西阶首末边缘和平台高程',(levels[0][0]-run/2+.007,levels[-1][0]+run/2+.007,levels[-1][1]),
             (WEST_TREAD,WEST_LANDING,WEST_RISE))
    compare('二十五级逐级最大高差误差',[max(abs(h-(.102+(i+1)*(WEST_RISE-.102)/WEST_FLIGHTS))for i,(x,h) in enumerate(levels))],[0])
    # Granite pieces have individual joints on each flight. Count only their top faces.
    stone_tiles=[p for i in range(6)for p,d in steps.horizontal('westRiser'+str(i))
                 if abs(d[0]-.025)<.0001 and d[1]>.5 and
                 abs((p[2]+.053-.102)/((WEST_RISE-.102)/WEST_FLIGHTS)-round((p[2]+.053-.102)/((WEST_RISE-.102)/WEST_FLIGHTS)))<.001]
    compare('图书馆西阶分片石材踢面数',[len(stone_tiles)],[sum(10+(i>=8 and i%2)for i in range(WEST_FLIGHTS))],'片',0)
    ped=Part('周震鳞铜像｜石砌台座、台地与地灯')
    surf=[(p,d) for p,d in ped.horizontal('steleBlack') if abs(d[0]-2*ZHOU_STELE[0])<.001]
    p,d=max(surf,key=lambda e:e[0][2])
    compare('铜像碑身顶面中心及宽深',(*p,*d[:2]),(*ZHOU_XY,ZHOU_Z+ZHOU_STELE[2],2*ZHOU_STELE[0],2*ZHOU_STELE[1]))
    import history_audit
    tablet=history_audit.inspect(Part,compare)
    native=read('data/identity.json')
    inscriptions=[('纪念题名','historyTitle'),('手书','historyText'),('落款','historySign'),('印迹','historySeal')]
    strokes=[sc.objects['标识_北弯道题词碑_'+name] for name,key in inscriptions]
    compare('题名、手书、落款和印迹闭合轮廓数',
            [sum(s.use_cyclic_u for s in o.data.splines)for o in strokes],
            [len(native[key])for name,key in inscriptions],'条',0)
    heading=sc.objects['TXT_北弯道题词碑_纪念题名']
    assert heading.data.body==strokes[0]['字样'] and not heading.hide_render and strokes[0].hide_render
    bounds=[heading.matrix_world@Vector(q)for q in heading.bound_box]
    dims=[(min(a),max(a)) for a in zip(*bounds)]
    compare('题词碑首行题名的宽与高',[dims[i][1]-dims[i][0] for i in (0,2)],[3.818,.232])
    from site_sections import SERVICE_STEPS,SERVICE_SLAB,SERVICE_ANGLE
    from math import cos,sin
    lobby=Part('博达楼｜东翼草坪与服务大厅汀步')
    w,d,h=SERVICE_SLAB
    paving=sorted([(p,dim)for p,dim in lobby.horizontal('stepTops') if abs(p[2]-h)<.0002],
                  key=lambda q:-q[0][1])
    compare('服务大厅汀步石板数',[len(paving)],[len(SERVICE_STEPS)],'块',0)
    compare('服务大厅汀步逐块顶面中心最大偏移',
            [max(dist((*xy,h),p) for xy,(p,dim) in zip(SERVICE_STEPS,paving))],[0])
    expected=(w*cos(SERVICE_ANGLE)-d*sin(SERVICE_ANGLE),d*cos(SERVICE_ANGLE)-w*sin(SERVICE_ANGLE))
    compare('服务大厅汀步水平包围框宽深的最大偏移',
            [max(dist(dim[:2],expected) for p,dim in paving)],[0])
    cs,sn=cos(SERVICE_ANGLE),sin(SERVICE_ANGLE)
    slot=lobby.ob.data.materials.find('MAT_lobbyGrass')
    assert slot>=0
    blades={i for f in lobby.ob.data.polygons if f.material_index==slot for i in f.vertices}
    assert len(blades)>1000
    from site_sections import nearest_slab,service_threshold
    compare('服务大厅南端接缝四角至存档坡面顶点',
            [max(min(dist(p,q) for q in lobby.points)for p in service_threshold())],[0])
    intrusions=0
    for idx in blades:
        gx,gy,gz=lobby.points[idx]
        if gz<h:continue
        i=nearest_slab(gy)
        if not 0<=i<len(SERVICE_STEPS):continue
        dx=gx-SERVICE_STEPS[i][0];dy=gy-SERVICE_STEPS[i][1]
        intrusions+=abs(cs*dx+sn*dy)<w/2 and abs(-sn*dx+cs*dy)<d/2
    compare('汀步踏面内高于石板的草叶顶点数',[intrusions],[0],'个',0)
    from site_sections import MOTTO_RIDGE,MOTTO_SHOULDER,MOTTO_FACE
    rock=Part('校训石｜务本崇实')
    crown=max(q.z for q in rock.points)
    compare('校训石脊顶标高',[crown],[MOTTO_RIDGE[2]],eps=.01)
    compare('校训石脊与右肩至最近石面顶点距离',
            [min(dist(q,p)for p in rock.points) for q in (MOTTO_RIDGE,MOTTO_SHOULDER)],
            [0.,0.],eps=.13)
    compare('校训石手书定位点',sc.objects['标识_校训石_务本崇实'].matrix_world.translation,MOTTO_FACE)
    from site_sections import HE_FACE,HE_CREST,HE_END
    stone=Part('立达楼｜和字景石与草坪')
    compare('和字石脊与右缘至最近石面顶点距离',
            [min(dist(q,p)for p in stone.points)for q in (HE_CREST,HE_END)],[0.,0.],eps=.06)
    glyph=sc.objects['标识_立达楼_和字石']
    compare('和字石手书定位点',glyph.matrix_world.translation,HE_FACE)
    assert len(glyph.data.splines)==1 and len(glyph.data.splines[0].points)>16
    # Track lines: two straight markings per radius. Read their faces
    # and measure field stripes, independently of authoring coordinates.
    x,y,r,t,lane=oval_geometry(site['track']['points'])
    tr=Part('田径场_八道环线')
    rows=sorted(p[0] for p,d in tr.horizontal('#F6F5E8') if abs(d[1]-2*t)<.001)
    compare('东西直道各九条线的中心横坐标',rows,sorted(x+s*(TRACK_INNER+i*TRACK_LANE)for s in (-1,1)for i in range(9)))
    pitch=Part('足球场_人造草坪')
    (l,r),(b,t),(_,z)=pitch.extent()
    compare('草坪中心、半宽和半长',[(l+r)/2,(b+t)/2,(r-l)/2,(t-b)/2],[x,y,*TURF_HALF])
    fx,fy,w,h=FOOTBALL
    import pitch_audit
    football=pitch_audit.inspect(Part,compare,read('data/grounds.json')['football']['report'])
    from site_sections import THROWS,sector,JUMP_PIT,RUNWAY,TAKEOFF
    for tag,row in zip(('西','东'),THROWS):
        part=Part('南弯道｜'+tag+'投掷区')
        centre,span=next(part.horizontal('throwRing',64))
        compare(tag+'投掷圈中心与直径',(*centre[:2],*span[:2]),(*row[:2],2.354,2.354))
        compare(tag+'投掷区弧形绿地轮廓最大平面差',[max(min(dist(p[:2],q) for p in part.points) for q in sector(row))],[0])
    pit=Part('南弯道｜双助跑道与沙坑')
    paint=list(pit.horizontal('#F6F5E8'))
    start,centre,width=RUNWAY
    compare('助跑道三条纵线',sorted(p[1]for p,d in paint if d[0]>40),[centre-width,centre,centre+width])
    compare('起跳板横坐标',sorted(p[0]for p,d in paint if abs(d[0]-.294)<.001),sorted(u for u,s in TAKEOFF))
    sand=[v for v in pit.points if .06<v.z<.091]
    (a,c),(b,d),_=pit.extent(sand)
    compare('沙坑内缘',[a,b,c,d],[v+s for v,s in zip(JUMP_PIT,(.128,.128,-.128,-.128))])
    from gym_geometry import NORTH_COVER,forecourt_paint
    from gym_geometry import PIER_COLS,PIER_BELT,mapped,inner,quadrilateral,WALL_N,WALL_S,DECK_Y
    for side,u,tag in ((1,WALL_N,'北'),(-1,WALL_S,'南')):
        deck=Part('致美楼｜'+tag+'入口石柱、门廊与转折楼梯')
        belt=sorted(p for p,d in deck.horizontal('granite') if abs(p[2]-(PIER_BELT+.0865))<.0002)
        pts=[mapped(quadrilateral(),*inner(x,u+side*(DECK_Y-.783))) for x in PIER_COLS]
        compare('致美楼'+tag+'廊石柱数和柱腰平面中心最大偏差',
                [len(belt),max(dist(p[:2],q) for p,q in zip(belt,pts))],[4,0.],'根、m')
    court=Part('致美楼｜北广场白线与排水盖')
    centres=[p for p,d in court.horizontal('roadline') if p[2]>.07]
    expect=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b,t in forecourt_paint()]
    compare('致美楼北广场白线条数与各段中点最大平面差',
            [len(centres),max(min(dist(p[:2],q)for p in centres)for q in expect)],[len(expect),0],'条、m')
    p,d=next(court.horizontal('#9A887B',48))
    compare('致美楼西北绿岛前井盖中心',p[:2],NORTH_COVER)
    pages=Part('立达楼｜红色书页景观与镀金图案')
    shape=read('data/identity.json')['book']
    marks=read('reports/立达楼书页与题刻复核.json')['同图特征']
    compare('立达楼书页四角与中缝端点的坐标差',
            [min(dist(row['工程XYZ_m'],point) for point in pages.points) for row in marks],[0]*6)
    gilded=pages.ob.data.materials.find('MAT_pageGold')
    assert gilded>=0
    vertices={i for face in pages.ob.data.polygons if face.material_index==gilded for i in face.vertices}
    compare('立达楼金色轮廓挤出顶点数',[len(vertices)],
            [2*sum(len(ring) for patch in shape['gold'] for ring in patch)],'个',0)
    basket=[ob for ob in sc.objects if ob.name.startswith('SM_篮球场_')]
    compare('十一片篮球场地面',[(o.matrix_world@Vector(o.bound_box[0])).z for o in basket],[SPORT_FLOOR]*11)
    from site_sections import BASKET_W,BASKET_L,BOARD_SETBACK,COURT_DATUM
    # Verify real dimensions and AABB gaps of the mobile chassis. Parallel
    # courts sharing the same column are paired by increasing centre Y.
    long=[]
    for ob in basket:
        court=Part(ob.name[3:])
        bounds=court.extent()
        if bounds[0][1]<-100:continue
        planes=[(m,d) for m,d in court.horizontal('#F6F5E8') if abs(m[2]-COURT_DATUM-.0971)<.0001]
        ys=[m[1] for m,d in planes if d[0]>10.]
        xs=[m[0] for m,d in planes if d[1]>20.]
        assert len(xs)==len(ys)==2,(ob.name,xs,ys)
        slot=ob.data.materials.find('MAT_clearBoard')
        points=[court.points[i] for f in ob.data.polygons if f.material_index==slot for i in f.vertices]
        (_, _),(a,b),(c,d)=court.extent(points)
        long.append((sum(xs)*.5,sum(ys)*.5,max(xs)-min(xs),max(ys)-min(ys),b-a-.022,(c+d)*.5,bounds[1]))
    compare('东侧长场数量',[len(long)],[8],'片',0)
    compare('八片长场边线中心宽度',[a[2]for a in long],[BASKET_W]*8)
    compare('八片长场底线中心间距',[a[3]for a in long],[BASKET_L]*8)
    compare('八片长场前后篮板中心距',[a[4]for a in long],[BASKET_L-2*BOARD_SETBACK]*8)
    compare('十六块长场篮板中心平均标高',[a[5]for a in long],[SPORT_FLOOR+3.48]*8)
    gaps=[]
    for side in (True,False):
        col=sorted([a for a in long if (a[0]<-80)==side],key=lambda a:a[1])
        assert len(col)==4
        gaps.extend(b[-1][0]-a[-1][1] for a,b in zip(col,col[1:]))
    assert min(gaps)>.15,gaps
    compare('相向篮架包围盒净距小于15厘米的处数',[sum(g<.15 for g in gaps)],[0],'处',0)
    for nm,z in (('东湖',LAKE_LEVEL),('校内景观池',POND_LEVEL),('南侧水面',LAKE_LEVEL)):
        w=Part(nm+'｜水域')
        compare(nm+'水面高程',[w.extent()[2][1]],[z])
        if nm in ('东湖','校内景观池'):
            field=read('data/bank.json')['shoal' if nm=='东湖' else 'pool_shoal']
            attr=w.ob.data.attributes['距岸米'].data
            compare(nm+'距岸属性点和水面三角形数量',(len(attr),len(w.ob.data.polygons)),
                     (len(field['vertices']),len(field['faces'])),'个',0)
            compare(nm+'水面面积',[sum(f.area for f in w.ob.data.polygons)],[field['area']],'平方米',.05)
            compare(nm+'网格最大三维坐标差和属性差',[max(dist(p,(*q[:2],z)) for p,q in zip(w.points,field['vertices'])),
                    max(abs(a.value-q[2]) for a,q in zip(attr,field['vertices']))],[0,0])
    for title,array in (('西门临水观景台',LOOKOUT),('白色滨湖长廊',BOARDWALK),('对岸弧形白栈桥',lake_walk(site))):
        board=Part('环湖公园｜'+title)
        xy=[p[:2] for row in array for p in row]
        from mathutils.kdtree import KDTree
        tree=KDTree(len(board.points))
        for i,p in enumerate(board.points):tree.insert((p.x,p.y,0.),i)
        tree.balance()
        compare(title+'各节两侧节点最大平面偏移',[max(tree.find((*q,0.))[2]for q in xy)],[0])
    uid=-10
    ref=next(b for b in read('data/buildings.json') if b['id']==uid)
    apt=by_id[str(uid)]
    # Read both elevations from horizontal faces, independently of vertex
    # order. The 10-sided wall and the separate stair are measured below.
    def level(obj,mat,min_span=0.):
        slot=obj.data.materials.find('MAT_'+mat)
        assert slot>=0,(obj.name,mat)
        return max((obj.matrix_world@obj.data.vertices[f.vertices[0]].co).z for f in obj.data.polygons
                   if f.material_index==slot and f.normal.z>.999 and
                   max((obj.data.vertices[j].co-obj.data.vertices[f.vertices[0]].co).length for j in f.vertices)>min_span)
    floor=ref['floor_z']
    roof=ref['height']+floor-1.16
    compare('新10号图示高度对应女儿墙顶及屋面',[level(apt,'residenceCap')-floor,level(apt,'terrace')],[39.2,roof])
    compare('西南既有公寓候选檐顶参考高',[level(by_id['1318424831'],'eastResidenceWhite',8.)-.065],[22.8])
    ledges=Counter()
    sw,se=map(Vector,ref['points'][:2])
    u=(se-sw).normalized()
    normal=Vector((u.y,-u.x))
    slot=apt.data.materials.find('MAT_paleWall')
    for f in apt.data.polygons:
        if f.material_index!=slot or len(f.vertices)!=4:continue
        pts=[apt.matrix_world@apt.data.vertices[i].co for i in f.vertices]
        if max(q.z for q in pts)-min(q.z for q in pts)>.0002:continue
        width=[q.xy.dot(normal) for q in pts]
        if abs(max(width)-min(width)-1.465)>.001:continue
        z=pts[0].z
        if z>.05:ledges[round(z,3)]+=1
    tops=sorted(k for k,v in ledges.items() if v==4)
    compare('新10号南北立面每层四段阳台板上下表面',tops,[floor+i*(roof-floor)/ref['floors']+t for i in range(ref['floors'])for t in (0,.165)])
    bases=additional(compare,by_id)
    sockets=stair_contacts(compare)
    import site_audit
    additions=site_audit.verify(compare,Part)
    import east_audit
    additions['公寓和景观湖']=east_audit.verify(compare,Part,apt)
    import gate_audit
    additions['东门']=gate_audit.measure(compare,Part)
    import west_audit
    additions['西门']=west_audit.measure(compare,Part)
    import stand_audit
    stand=stand_audit.inspect(Part,compare)
    import bend_audit
    turn=bend_audit.inspect(Part,compare)
    return {'北弯道石铺':turn,'西看台':stand,'足球场':football,'北弯道题词碑':tablet,'存档铺装与接地':additions,'时新楼候选栏杆底座':sockets,'落地构件_中心及截面_m':bases,'相邻长场篮架包围盒净距_m':[round(g,5) for g in gaps],'复核项数':len(seen),'全部通过':all(t['通过'] for t in seen),'检查':seen,
       '解释':'从重新打开的 Blender 文件提取顶点、面、标高与距岸属性，比对工程参数。检查模型构建和保存是否一致，不能用于声称实地测量精度。'}
