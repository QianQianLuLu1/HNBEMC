"""New field candidates on the updated gate, approved site and lake apron."""
from pathlib import Path
import json,math
from site_sections import GATE_AXIS,GATE_STONE
ROOT=Path(__file__).resolve().parents[1]
def load(k):return json.loads((ROOT/'reports'/k).read_text('utf8'))

def add_new(add):
    east='几何记录/east_audit.json'
    front='几何记录/gate_audit.json'
    back='几何记录/west_audit.json'
    site=load(east)
    new=load(front)
    west=load(back)
    plan=load('规划总图配准.json')
    a=json.loads((ROOT/'data/east_plan.json').read_text('utf8'))['site']
    def vertices(k):
        return sorted({tuple(p)for tri in site['基脚面'][k]for p in tri})
    def point(x,y,group):
        p=min(vertices(group),key=lambda q:math.dist((x,y),q))
        assert math.dist((x,y),p)<.0001
        return p
    # A representative Z is supplied to help with identification. No
    # elevation error can be derived from an arbitrary wall section.
    parts=('主跨西南','主跨东南','主跨东北','北凹口东北','北凹口东南','北凹口西南',
           '北凸段东北','北凸段西北','北凸段与主跨交','主跨西北')
    for label,xy in zip(parts,a['主体'],strict=True):
        add('公寓墙角','新10号公寓',label+'角，取首层主体墙面延长线交点，扣除勒脚',
            '批后总图取形，存档主体截面。Z 仅作识别',(*point(*xy,'主体'),a['室内地坪']),east,'仅平面')
    x0,y0,x1,y1=a['楼梯间']
    for tag,u,v in [('西南',x0,y0),('东南',x1,y0),('东北',x1,y1),('西北',x0,y1)]:
        add('公寓墙角','公寓西侧出地面楼梯间',tag+'角，两墙面延长线交点，扣除勒脚',
            '批后图读线，模型外墙。Z 仅作识别',(*point(u,v,'楼梯间'),1.2),east,'仅平面')
    for label,step in zip(('北','南'),site['门前踏步'][:2],strict=True):
        add('生活区','新10号公寓',label+'侧紧邻平台第一级下行踏面中心，避开防滑条',
            '入口级数和尺寸推估，须先辨认',(*step[:2],a['室内地坪']-(a['室内地坪']-.029)/4),east)
    for label,room in new['门房'].items():
        for tag,xy in zip(('靠通道西','靠通道东','远通道东','远通道西'),room['基脚'],strict=True):
            add('校门','东门'+label+'值班室',tag+'角，立面外沿与地坪相交',
                '存档回读，斜墙按总图及面积推算',(*xy,room['基脚与檐口Z_m'][0]),front)
    for label,dy in [('南',-6.328),('北',6.342)]:
        add('校门','东门校名石',label+'侧毛面与正面收边在下口的交点',
            '照片轮廓推估，非圆形花坛外缘',(GATE_STONE+1.137,GATE_AXIS+dy,.878),'../scripts/entry_detail.py')
    for side in ('南','北'):
        xy=west['立面与底座'][side+'柱']['底部']
        for label,fn in [('校外侧',min),('校内侧',max)]:
            use=fn(xy,key=lambda p:p[0])
            # Give the cardinal direction too so that a slanted plinth
            # cannot be mistaken for its other corner along the same side.
            add('校门','西门'+side+'侧细柱',label+('西北' if fn==min else '东南')+'角，底座下缘',
                '历史全景复建，先确认西门现状',(*use,west['立面与底座'][side+'柱']['基面_m']),back)
    for tag in ('北台','南平台','东平台','西平台','东北角','北岸木台'):
        x,y,u,v,_,z=site['平台'][tag]['外包']
        for side,xy in [('西南',(x,y)),('东北',(u,v))]:
            add('环湖平台','景观湖'+tag,side+'角，完成面上缘，排除栏杆',
               '批后图示意范围，面层高度待联测',(*xy,z),east)
    tree=site['种植']['景观湖环路']
    for name,key in [('西',lambda p:p[0]),('东',lambda p:-p[0]),('北',lambda p:-p[1]),('南',lambda p:p[1])]:
        xy=min(tree['土面'],key=key)
        add('植被','环湖树池','环路最'+name+'侧树池土面中心','按总图区位布置，须核对树池身份',
            (*xy[:2],tree['土面标高']),east)
    for key in ('参与平移的路口','未参与平移的路口'):
        for r in plan[key]:
            add('路口','道路交会点',r['名称']+'，既有中心线延长线交点，现场交会并测路面',
               '底图节点，'+key+'，核对是否改线',(*r['对应底图_m'],.042),'规划总图配准.json')
    for sign,p in zip(('南','北'),site['登高线'][:2],strict=True):
        add('道路','新10号北侧登高场地',sign+'边线中心，长边中点',
             '按图推定划线，未确认是否实施',(*p[:2],.047),east)
    for label in ('充电位','普通位'):
        q=site['停车'][label]['分隔线']
        for dirn,xy in zip(('西','东') if label=='充电位' else ('南','北'),(q[0],q[-1])):
            add('道路','公寓西侧'+label,dirn+'端最外侧分隔线中点',
                '存档停车位边线，核对实际车位与号序',(*xy[:2],.047),east)
    # Extend coverage to the north and south limits. The bottom of a mesh
    # extends below ground and cannot be re-used as a levelling observation.
    cap_file='几何记录/caps_final.json'
    caps=load(cap_file)
    buildings=json.loads((ROOT/'data/buildings.json').read_text('utf8'))
    names={r['id']:r['name']or f"附属建筑 {r['id']}" for r in buildings}
    for uid,side in [(1318424861,'西北'),(1318424884,'西北'),(1324888704,'东北'),(1324888706,'东北'),
        (1318426238,'东北'),(1318426235,'东南'),(1318424818,'东南'),(1318424818,'西北'),
        (1318424831,'西南'),(1318424824,'东南'),(1318424827,'西南'),(677620788,'西南'),
        (1318424855,'东南'),(1318424881,'西南'),(1318424886,'西南'),(1318424889,'西北')]:
        part=caps[str(uid)]
        assert part['基准']=='主体底层墙线'
        sx,sy=1 if '东' in side else -1,1 if '北' in side else -1
        pt=max(part['points'],key=lambda p:sx*p[0]+sy*p[1])
        add('外围墙线',names[uid],side+'向凸角，底层主墙交点，排除装饰层。Z 仅作识别',
            '存档底层墙线，核对楼号和角点 '+str(uid),(*pt,1.2),cap_file,'仅平面')
