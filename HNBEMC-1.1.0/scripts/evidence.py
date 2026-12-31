"""Create the crosswalk, original file check and outline diagram from stored data."""
from pathlib import Path, PureWindowsPath
from project_version import VERSION
import sys,csv,hashlib,json,math,html,argparse,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union,polygonize
R=ROOT/'reports'
def read(path):return json.loads(path.read_text('utf8'))
def save(path,d):path.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf8')
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def originals():
    files=read(R/'原版文件校验.json')
    assert len(files)==33 and len({q['file'] for q in files})==33
    details=[]
    for rec in files:
        rel=PureWindowsPath(rec['file'])
        assert not rel.is_absolute() and '..' not in rel.parts
        p=ROOT.parent.joinpath(*rel.parts)
        actual=sha(p).upper() if p.is_file() else ''
        details.append({'文件':rel.as_posix(),'当前SHA256':actual,'与基线一致':actual==rec['Hash'].upper()})
    result={'核对文件数':len(details),'一致数':sum(q['与基线一致'] for q in details),
            '范围':'原目录下三份工程、成图、总图及构建脚本等已记录基线的文件。','逐项结果':details}
    assert result['一致数']==len(files), '请在原目录内核对原始工程。独立复建不需要 --originals。'
    save(R/'原工程保留核查.json',result)
    print('原工程基线',result['一致数'],'/',len(files))
    return result

def verify_baseline():
    """Run explicitly beside the original releases. An extracted copy can use the archive."""
    base=read(R/'对照版_文件基线.json')
    folder=base['来源目录']
    assert folder=='东湖校区_实景精修版'
    prev=base['对照版文件']
    other=base['源交付包与清单']
    assert len(prev)==358 and len(other)==3
    manifest=ROOT.parent/folder/'文件校验.sha256'
    if not manifest.is_file():
        raise FileNotFoundError('未找到对照版目录，请在原工程旁核对旧目录。独立复建不需要 --originals。')
    parsed={}
    for line in manifest.read_text('utf8').splitlines():
        h,n=line.split('  ',1)
        assert n not in parsed
        parsed[n]=h
    assert prev==parsed
    def measure(table,root):
        rows=[]
        for name,h in sorted(table.items()):
            rel=PureWindowsPath(name)
            assert not rel.is_absolute() and '..' not in rel.parts and not rel.drive
            p=root.joinpath(*rel.parts)
            val=sha(p) if p.is_file() else ''
            rows.append({'文件':rel.as_posix(),'当前SHA256':val,'与基线一致':val==h})
        return rows
    rows=measure(prev,ROOT.parent/folder)
    zips=measure(other,ROOT.parent)
    all_items=rows+zips
    bad=[x['文件'] for x in all_items if not x['与基线一致']]
    if bad:raise ValueError('原始文件有变化 '+str(bad))
    result={'来源目录':folder,'核对文件数':len(rows),'一致数':len(rows),
        '另核对交付包与清单':len(zips),'范围':'交付时只读复算对照版清单中每个文件、清单自身和两份旧压缩包的 SHA-256。解压到其他目录后此表是随包存档。',
        '逐项结果':rows,'源交付包与清单':zips}
    save(R/'对照版_保留核查.json',result)
    print('对照版清单与文件',len(rows),'项，旧压缩包与清单另核查',len(zips),'项')
    return result

KINDS={'academic':'教学实训','canteen':'食堂配套','service':'附属设施','gym':'体育馆','dorm':'学生公寓','library':'图书馆'}
NAMES={1318424832:'通达楼西侧楼体',1462851202:'博达楼东翼 · 阳光服务大厅',677620783:'立达楼以北连窗楼体',1318424858:'连窗楼体西侧低翼',1318424853:'立达楼西侧相连楼翼',1318424867:'知新楼东翼',1318424868:'知新楼南翼',1318426236:'东北组团低翼',1318426232:'东北组团东翼',
       1318426237:'东北组团南翼'}
PHOTOS={403839815:'gym',645821111:'boda boda_yard',1462851202:'service_hall',645821113:'academic1 academic1_yard',677620780:'lida stone',1318424853:'lida lida_gate',677620783:'lida stone',1318424858:'lida',677620789:'zhiguang',677620786:'dining',
 1318424885:'academic2',1327434388:'academic2',1318424869:'zhixin',1318424867:'zhixin',1318424868:'zhixin',
 1318426240:'shixin',1318426236:'shixin',18092056:'library_east library_west',1318424889:'track track_gate north_track',
 1318424887:'apartment_gables lake',1318424886:'apartment_gables lake',677620785:'track',1318424832:'apartment_court residences',
 1318424842:'residences apartment_court',1318424866:'apartment_court',1318424859:'apartment_court',1318424881:'apartment_court'}
PHOTOS[677620786]='dining dining_north track'
PHOTOS[18092056]='library_east library_west library_front library_pond library_south library_north'
PHOTOS[403839815]='gym library_south court_north'
PHOTOS[677620780]='lida lida_gate stone stone_front'
PHOTOS[1318424868]='zhixin bust'
PHOTOS[1318424869]='zhixin bust'
PHOTOS[677620789]='zhiguang track lake'
PHOTOS[1318424889]='track lake track_gate north_track'
PHOTOS[-10]='gate_east lake'
PHOTOS[1318426240]='shixin shixin_north'
PHOTOS[403839815]+=' gym_return_w gym_return_e gym_bamboo gym_trees'
PHOTOS[677620789]+=' guang_porch guang_ring guang_drive'
PHOTOS[645821111]+=' guang_look'
PHOTOS[1318424889]+=' stand_bays'
PHOTOS[1318424887]+=' stand_bays'
GROUP_IDS={1318424824,1318424825,1318424826,1318424827}
AERIAL={'air_south','air_west','air_north','air_down','court_air','lake','track'}
for key,ids in [('air_south',[1318424887,1318424886,1318424889,1318424866,1318424859,1318424881,1318424855]),
                ('air_west',[645821111,645821113,1318424885,1327434388,1462851202,1318424860]),
                ('air_north',[1318424867,1318424868,1318424869,18092056,677620780]),
                ('air_down',[645821113,677620786,677620785]),('court_air',[403839815,677620788,*GROUP_IDS])]:
    for uid in ids:PHOTOS[uid]=(PHOTOS.get(uid,'')+' '+key).strip()
def evidence_type(uid):
    if uid==-10:return '批后总图及东门、东湖两处楼影候选'
    if uid==1318424831:return '总图既有宿舍对应候选'
    if uid==1318424862:return '总图周边位置及地图兴趣点辅助，名称待核'
    if uid in GROUP_IDS:return '航拍仅示楼群相对位置'
    if uid not in PHOTOS:return '底图与相邻类型推估'
    if set(PHOTOS[uid].split())<=AERIAL:return '航拍轮廓与位置'
    if uid in (1318426240,1318426236):return '旧全景，楼位待核'
    return '照片或全景可见局部'
CAVEATS={-10:'主楼与西侧出地面楼梯间按 2024 年总图分建。图示高 39.2 米，楼影候选仅作辅助，阳台及竣工现状待核',
  1318424831:'按相邻路口和范围对应批后图已建宿舍，保留底图墙线，高 22.8 米。七层、楼号和实际檐高待核',
  1318424862:'兴趣点粗对照落在楼内。楼名、当前用途和内部划分待校方核实',
  1318426240:'旧全景43与图书馆角点方位吻合。校方资料可确认有此楼名，具体楼位、层高与入口尺寸待核',
  1318426236:'相邻低翼由旧全景推断，楼名和进深待核',
  1318426232:'原工程时新楼候选，方位复核后撤销该楼名，现用途待核',
  1318424842:'与批后图新楼分开显示。按全景 52_r、52_b 估计四层，现状和坡屋面变化待核',
  1318424832:'与通达楼相接的西侧楼体，按 52_b 西端窗列推定，内部分区及楼名待核',
  1318424886:'按 52_l 与全景 1_l 对照为三层蓝顶楼，门洞、檐口、旧字母牌及现行用途待核',
  1318424887:'按 52_l 对照左侧楼体及 1_l 估计三层，服务点位置和使用现状待核',
  1318424889:'田径场、东湖航拍与旧全景 1_l 和 50_b 对应五层。蓝色高檐、北侧低台和南面晾晒廊的进深及标高待核',
  1318424866:'全景 52_b 的近侧山墙，北面窗列、外廊及立面遮挡部分为估计',
  1318424859:'全景 52_b 的中距离蓝色檐口建筑，部分阳台与层高为估计',
  1318424881:'全景 52_b 中的远处楼体与全景 1_l 交叉比对，楼层和檐高待核',
  677620780:'门厅轴线按全景 1_d 的黄色网格与立达楼正面航拍推定，东段檐高及层数待核',
  677620783:'按校方旧全景 1_r 连续横窗推估四层，楼名和高度待核',
  1318424858:'按全景 1_r 的低层屋面、退台和窗列推估三层，楼名和用途待核',
  1462851202:'校方通知列明阳光服务大厅位于博达楼。东翼外廊与楼位按全景 51 和 1_f 推定，内部用途待核',
  645821111:'沿用近期校方楼名。平屋面与题字架按全景 1_f、54_r 和近照估算',
  1318424885:'五层连廊按 2025 年照片，西端凸起楼梯间和屋顶杆塔均为估计',
  1327434388:'四层东翼按首层台基核对，南端开廊、扇形窗和标语位置为估计',
  1318424853:'按西侧相连三层楼翼处理，底图未注明楼名，楼层和用途待核',
  403839815:'按波浪挑檐投影核验。首层墙面内收，檐高和曲率估计',
  18092056:'馆藏说明为六层，平面保留内院。东西立面按近期照片处理，结合全景 45 推估西阶、池岸和石柱，水深及层高待核',
  677620789:'北翼五层，按五层上沿连续外墙核验。南翼局部第六层范围参考 1324888709 和两幅航拍，东侧凹口、层高和退台待核',
  1318424867:'知新楼东翼按照片校正楼梯窗与南翼交接位置，局部层高待核',
  1318424868:'南翼按照片 29 处特征调整 16 开间、通风孔、门厅与顶部字架，深度及层高估计',
  1318424869:'知新楼保留三片主体围合的两个院井，北翼与院内细部由相邻开间推估'}
CAVEATS.update({uid:'旧航拍中与其余三栋相互遮挡，只用于楼群定位，楼号、层数与背立面待核' for uid in GROUP_IDS})
CAVEATS[1318424855]='全景 1_l 中的南部宿舍，屋檐、窗列与楼号对应关系须现场核实'
CAVEATS[677620788]='全景 1_b 近球场的南部宿舍，山墙、窗列与楼号对应关系须现场核实'
CAVEATS[1318424860]='全景 1_f 右下可见南侧三排窗、红色坡顶和部分架空走道。按三层建模，层高、连廊接点、支撑及现状待核'
def buildings():
    bs=read(ROOT/'data/buildings.json')
    poses=read(ROOT/'data/photo_poses.json')
    assert set(PHOTOS)<={b['id'] for b in bs}
    assert all(set(keys.split())<=poses.keys() and len(set(keys.split()))==len(keys.split()) for keys in PHOTOS.values())
    with (R/'轮廓复核_final.csv').open('r',encoding='utf-8-sig',newline='') as f:
        checks={int(r['要素ID']):r for r in csv.DictReader(f)}
    with (R/'楼栋核对.csv').open('r',encoding='utf-8-sig',newline='') as f:
        raw={int(list(r.values())[0]):r for r in csv.DictReader(f)}
    out=[]
    for n,b in enumerate(bs,1):
        uid=b['id'];kind=KINDS[b['kind']];test=checks[uid];old=raw[uid]
        label=b['name'] or NAMES.get(uid,'未命名'+kind)
        source=('OSM 关系' if uid==18092056 else 'OSM 路径') if uid>0 else '2024 年批后总图'
        url='https://www.openstreetmap.org/'+('relation' if uid==18092056 else 'way')+'/'+str(uid) if uid>0 else 'reports/规划依据与场地复核.md'
        pics='、'.join(poses[k]['path']for k in PHOTOS.get(uid,'').split())
        note=CAVEATS.get(uid,'层高、未见立面、屋面及开间估计' if b['name'] else '用途、层数和立面待核')
        if b['kind']=='canteen':note='图名沿用底图。历年公告与楼位不能一一对应，现行编号、层高与后厨外观待核'
        out.append({'白模编号':f'{n:02d}','展示名或位置说明':label,'类别':kind,'要素ID':uid,'地图原名':old['地图原名'],
            '模型对象':test['模型对象'],'定位依据':source,'轮廓或资料':url,'图像参考':pics,
            '图像依据范围':evidence_type(uid),'对照相机':'、'.join('REF_'+s for s in PHOTOS.get(uid,'').split()),
            '质心X_米':old['质心X'],'质心Y_米':old['质心Y'],'主体参考层数':b['floors'],'主体参考高_米':b['height'],
            '参数来源':b['source'],'重开核对基准':test['比对基准'],'输入投影_平方米':test['底图面积_m2'],
            '模型投影_平方米':test['模型面积_m2'],'与输入轮廓交并比':test['交并比'],'待核项':note})
    assert len(out)==len(checks)==67
    with (R/'白模编号与楼栋复核.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
    print('楼栋对照表',len(out))
    return out

def library():
    lib=next(o for o in read(ROOT/'data/buildings.json') if o['id']==18092056)
    target=Polygon(lib['points'],lib['holes'])
    original=unary_union([Polygon(p) for p in read(R/'原版模型抽查.json')['图书馆四翼']])
    final=read(R/'check_final.json')
    actual=max(polygonize(LineString(p) for p in final['图书馆首层截面_m']),key=lambda p:p.area)
    assert len(actual.interiors)==1
    left,top,scale=143,212,8.75
    items=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="954" viewBox="0 0 1440 954" font-family="Microsoft YaHei, PingFang SC, sans-serif" fill="#193e37">',
           '<title>东湖校区图书馆 • 模型平面与底图叠合</title><rect width="1440" height="954" fill="#f7f6f0"/>']
    push=items.append
    def text(x,y,s,size=21,c='#193e37',weight=450,anchor='start'):
        push(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{c}" text-anchor="{anchor}">{html.escape(s)}</text>')
    text(56,72,'图书馆首层与内院',40,weight=700)
    text(58,117,'对照基准为 OpenStreetMap 关系 18092056。两图同尺度，北向上。',21)
    push('<path d="M55 145H1385M55 852H1385" stroke="#a1b5ac" stroke-width="1.4"/>')
    push('<path d="M869 66h48" stroke="#124942" stroke-width="4" stroke-dasharray="8 5"/>')
    text(930,73,'底图边线')
    for x,c,cap in [(1065,'#c6845f','原版'),(1228,'#397a67',VERSION)]:
        push(f'<rect x="{x}" y="50" width="33" height="24" fill="{c}"/>')
        text(x+47,72,cap)
    for j,(p,col,title) in enumerate([(original,'#c6845f','原版四翼'),(actual,'#397a67',f'{VERSION} 首层截面')]):
        ox=left+j*690
        def row(g):
            return ' '.join('M'+'L'.join(f'{ox+(x-68.64)*scale:.2f} {top+(92.74-y)*scale:.2f}' for x,y in r.coords)+'Z'
                            for r in (g.exterior,*g.interiors))
        push(f'<path d="{row(p)}" fill-rule="evenodd" fill="{col}" fill-opacity=".89"/>')
        push(f'<path d="{row(target)}" fill="none" stroke="#154a42" stroke-width="3.3" stroke-dasharray="9 5"/>')
        text(ox,191,title,24,weight=700)
        text(ox+225,483,'内院',23,anchor='middle')
        def iou(a,b):return a.intersection(b).area/a.union(b).area
        body=iou(p,target);void=iou(Polygon(p.interiors[0]),Polygon(target.interiors[0]))
        text(ox,796,f'主体交并比  {body:.2%}',24,weight=650)
        text(ox+259,796,f'内院  {void:.2%}',24,weight=650)
        text(ox,829,f'不含内院的主体投影为 {p.area:,.2f} 平方米',19,'#49665d')
    text(56,895,f'原版取存档四个主体棱柱的水平投影，{VERSION} 取模型 1.5 米高处截面。交并比仅反映模型与底图的一致性。',20)
    text(56,932,'地图数据 © OpenStreetMap contributors  ·  ODbL 1.0  ·  www.openstreetmap.org/copyright',18,'#49665d')
    push('</svg>')
    path=R/'图书馆轮廓对照.svg'
    path.write_text('\n'.join(items),encoding='utf8')
    ET.parse(path)
    print(path.name)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--originals',action='store_true',help='同时检查精修版上一级目录内的原始文件')
    args=parser.parse_args()
    if args.originals:
        verify_baseline()
        originals()
    buildings()
    library()
