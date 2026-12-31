"""Bundle an ordinary file:// viewer. No network calls or background service.

Use --draft only while building the scene. Production mode reads the final
4K images, never the drafts. Old 2560 px proxies remain valid in a copied
package without the parent directory.
"""
import sys,json,argparse,hashlib,csv,math,shutil
from collections import Counter,defaultdict
from pathlib import Path
from project_version import VERSION, BLENDS
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from PIL import Image
from evidence import read,buildings,library,PHOTOS
from check_images import production
from siteplan import pt,path,OX,OY,S as PLAN_SCALE
A=ROOT/'assets';R=ROOT/'reports'
VIEWS={
 1:('全校鸟瞰','沿东湖岸线看向两片教学区。查看球场西南转角、低翼支路、绿地坡面和图书馆东广场。','gate_east'),
 2:('东门广场','从题名石向西看。白球下的弧座、压顶和闸机分别建模。侧路可见挑臂灯、分段花槽与铁栏，南侧留出支路。','gate_east'),
 3:('图书馆东立面','沿中轴对照门廊、格栅、广场拼缝与成排树池。玻璃和门厅的明暗参考秋季近照。','library_east'),
 4:('致美楼','用北门两侧的全景校正折返梯、平台和外扶壁。近照可见幕墙、“體育中心”题名、棕榈绿岛和地面白线断口。','gym'),
 5:('西门与老教学区','对照历史全景复建西门两端、门卫室与校徽墙，重排博达楼和一教学楼门廊。西门周围曾施工，当前形态待核。','gate_west'),
 6:('修业大道','按路缘与树池重估实拍视点，细化树池、球灯金属环、井盖和停车标线。车辆位置与树冠取秋季场景。','avenue'),
 7:('田径场与生活区','按运动会照片修订西看台三跨膜顶、台基与通道。草带与场线共用一层连续草坪，四个球门配有下垂球网。','stand_bays'),
 8:('东湖滨水','沿湖岸追踪慢跑带、观景台和弧形栈桥。卵石和莎草逐组贴合岸坡，水面浅滩随岸线变化。','lake'),
 10:('图书馆西立面','查看入口斜撑、玻璃和格栅。西侧弧池按旧全景布置石柱、双列汀步和石岸，门厅取较新的外观。','library_west'),
 11:('立达楼入口','对照门柱、窗间墙与主入口前的网格线。校训石、红色书页及金色浮雕按照片可辨部分制作。','lida'),
 12:('东湖篮球场','校正场地间的排水沟、矮石阶与相邻下沉球场的高差，处理路面侵入场地的问题。器械可移动。','court_cross'),
 13:('滨水步道','从观景台看向白桥。近处栏杆、立柱底座、桥脚与岸带逐段衔接。远岸楼群只作环境参照。','lake'),
 14:('时新楼候选 · 西入口','依据旧全景 43 调整折板雨棚、台阶与中间坡道。校方资料可确认楼名，具体楼位尚待核对。','shixin')
}
NOTES={
 'gate_east':'按批后图调整两间斜墙门房和门柱轴线。用近、中、远三组共 39 处参照和 41 处石带读数重估机位。另按校名 12 个字的笔画重心校正整行宽度和位置。南侧砖柱与底图支路位置有差异，按道路分段留口。花槽分段，前排挑臂灯低于后排。灯位、墙段长度、前坪进深和坡度待核。',
 'library_east':'东广场按总图和底图布置 13 列、4 排共 52 处树池。28 处可见树根用于校正。银杏落叶程度和树形为模拟。',
 'library_west':'查看浅红色面砖的交错点纹、玻璃和台阶。西檐 12 处设备外形按原片估计，支座和走线为推定。',
 'library_front':'全景 45 右面，旧照片中门廊仍为蓝顶白墙。对照拼花、级差和柱脚。模型采用后来图集中的深色钢桁架和浅红面砖。',
 'library_pond':'全景 45 左面，水池西侧为直边，东侧为弧岸。按照双列圆汀步和三对分节石柱重排池内构件。水位、管线和石材为估计。',
 'library_south':'全景 45 后面，向南看致美楼。用远处挑檐比较两楼的位置，近处树高和池边绿篱按画面估计。',
 'library_north':'全景 45 正面，北侧树池和广场深灰色嵌条。四个方向使用同一站点，树形和校外环境为示意。',
 'avenue':'按路缘、行道树和消失点调整。四对路灯保留顶球中心，每杆补四盏带独立金属环的侧灯。树冠和停车位置会随时间变化。',
 'lida':'根据门前网格调整入口轴线，对照门厅与西侧三层楼翼。右侧红色书页按两页的外角和书脊校正，浮雕沿照片中可见的金色轮廓制作。细小文字未转录。',
 'lida_gate':'旧全景中可见雨棚下穿行的侧道与门前的台阶。和字石的石脊、右缘和题字经四个方向复核，红色笔画取自校方照片。网格角点与旧全景仍有偏差。',
 'stone_front':'全景 47 右面。按原石右起“務本崇實”描摹笔画，保留右肩和凹槽。右侧迎新立字依据 2025 年的校方照片补入。',
 'track':'用中圈、两端球门及禁区线等 23 处读数拟合，再按直道边界调整跑道半径。1 栋屋顶分高低台，致广楼南翼局部六层。训练球门可移动，位置按拍摄时刻估计。',
 'motto':'北弯道王首道题词碑。按灰板接缝校正手书与落款，首行题名采用近似黑体。前后瓦坡、正脊与滴水连成一体。下方被人群挡住的字未补写。碑位、背面、三级台阶和过沟石板待核。',
 'gym':'以檐角、幕墙、红砖翼墙、折梯和绿岛等 20 处特征拟合机位。前四对白线交点和井盖用于校正铺装。照片与全景 30 可辨北门“體育中心”。按三根可见石柱的腰线推定北入口为三开间，西柱和南面待核。',
 'court':'全景 46 左面，沿南北向球场看向水塔。以篮架校正视点，用另一张航拍共同估算塔位。球场高程待核。',
 'court_north':'全景 46 后面，向东看致美楼。低石阶连接球场与北侧树池，活动篮架按照片的配重底座制作。',
 'court_lines':'全景 46 正面。依据近处十二个单打线、双打线和发球线交点核对西侧场线。旧全景已用于构件定位，交点不参与跨版检验。',
 'court_cross':'全景 46 右面，对照两组场地之间的排水沟和北侧低石阶。图中车辆和活动器材会随时间改变。',
 'court_air':'全景 1 后面。可见两组篮球场、南端网球场与致美楼。五面共享同一位置，采用中圈和足球场线联合拟合的方向。水塔沿用两处全景交会的结果。',
 'air_down':'全景 1 底面。核对北半场标线、修业大道绿岛和篮球场。球场标高为估计，食堂屋顶和北侧树冠有年代差异。',
 'air_south':'全景 1 左面。按场线回投两个绿色扇区、圆形投掷圈和跳远沙坑。近期田径场航拍可见助跑道上的三块白色起跳板，其余遮挡处和扇区现状待核。',
 'air_west':'全景 1 正面。越过老教学楼和博达楼看向西门与东湖。照片中西门外道路正在施工，模型参考较新的航拍和地图。',
 'air_north':'全景 1 右面。能看到在建的知新楼和两处内院，右侧远处为图书馆。知新楼南立面、草坪与道路采用校方近期照片的状态。',
 'lake':'用 23 处檐角和水塔参照估计中心柱面投影，另以 10 处水线读数检查。可对照两处临水平台、蓝顶和对岸弧形栈桥。远处红色高楼的楼号无法辨认。',
 'academic2':'斜航拍可见五层外廊、西端楼梯间和东翼扇形窗。楼后遮挡部分采用同类开间。',
 'stone':'对照校训石、绿岛和两侧道路。前景欢迎牌按照片中的年份保留，属于当时的临时布置。',
 'zhiguang':'按北立面、雨棚和双环边界定位。近照用于核对“为时养器”、斜顶题字石和篱边。旧全景 55 补充廊下结构。南翼的局部第六层和临湖一面的退台另参考田径场与东湖航拍。',
 'boda':'校门附近的博达楼。根据近期照片使用新门额，恢复外墙红色涂层、金字与方形柱脚。',
 'boda_yard':'旧全景 54 中门额为“办公楼”，本版采用校方近期照片中的“博达楼”。字架、平屋面与前坪参考旧全景。',
 'service_hall':'校方通知确认阳光服务大厅在博达楼。按旧全景 51 的门洞与外廊定位，以 51_r 的八块石板和 51_l 的十二处汀步中心约束步距。东翼楼位与估算总数待核。',
 'academic1_yard':'旧全景 49 中可见四根门廊方柱和伸缩栅门，楼名和网格线沿用近期照片。',
 'academic1':'以入口、开间和檐口为参照。树冠遮挡部分采用相邻窗列补齐。',
 'zhixin':'用校方照片 29 处特征调整南侧 16 开间、通风孔、楼梯间和楼顶字架。三块轮廓围合两处院井。',
 'bust':'周震鳞铜像面向东侧图书馆。通过背景 24 处知新楼特征与近处碑座、铺地等 14 处特征调整视点和大小。小字仅保留轮廓，人物造型、背面和草坪高差为推估。',
 'pavilion':'全景 50 左面。按门厅、两端球门和水塔反推站点，保留重檐亭的上下檐翼角与宝顶。用浅色石板两侧边线推排步道。匾额文字无法确认，保留空白。',
 'north_path':'全景 50 右面。近段按浅色石铺两侧推排，排水沟、灯柱和座凳位置为估计。远段照片中的石带转向林下，主步道与照片分开，未推定树后的路径。',
 'north_garden':'全景 50 正面。一教学楼位于右侧，林下汀步通往修业大道。照片中的停车情况、灌木和树冠随季节变化。',
 'north_track':'全景 50 后面。对照北弯道、球网和西看台。草坪与场线边界取自航拍，草带按近年合影估排。旧全景与新照片的铺面颜色有差别。',
 'dining':'全景 53 左面。西入口的南侧标语柱、灯具与门窗参照旧全景。编号与公告不完全对应，门头使用通称。',
 'dining_north':'全景 53 后面。西入口北侧的标语、廊柱和台阶，保留历史照片里的横幅。历史编号与现状待核。',
 'track_lane':'全景 53 正面。按围栏和路缘校正树池、排水口及拼砖。旧照中树木茂密，本版采用秋季树色。',
 'track_gate':'全景 53 右面。场门、两侧砖垛与西侧屋面杆塔。直道护栏参照全景，西侧看台另按近期照片更新。',
 'residences':'全景 52 右面。从南弯道西侧路口看向通达楼前，弧形铺装和视点通过公寓墙角推定。',
 'apartment_gables':'全景 52 左面。蓝顶楼的横向腰线、三层山墙和入口。配套服务点采用近期运动会图中可见的蓝色招牌，开间和位置待核。',
 'apartment_court':'全景 52 后面。公寓之间的围合、树池、楼端墙和停车带。楼号沿用底图，旧照字母牌用于原貌参考。',
 'south_fence':'全景 52 正面。对照铁艺栏杆、环场树带、路灯和跑道。树形、车位及照明布置为场景推测。',
 'shixin':'复核南侧墙角、折板雨棚和低层侧翼。入口朝向按全景 43 与图书馆转角拟合，现行楼名位置待核。',
 'shixin_north':'与南侧使用同一站点，转向北侧楼角和台阶栏杆。树丛和车辆为示意。',
 'gym_return_w':'全景 30 后面。西端折梯的挡墙、栏杆与平台转角，以门厅墙角及高窗校正。混凝土缝线与井盖参考四个朝向的共同位置。植物以近照为主。',
 'gym_return_e':'全景 30 右面。与西端位于同一拍摄点，核对东端楼梯、红砖翼墙与檐口。平台后部被遮挡，进深为估计。',
 'gym_bamboo':'全景 30 正面。以花池基脚和两块排水篦子定位支路转角。篦子与路面分别开孔，单块篦子有三列七排槽孔。竹丛株高与冠形为估计。',
 'gym_trees':'全景 30 左面。根据西侧花池从直道转入弯角的石沿检查入口开度。远处树丛和车辆会随年份变化。',
 'guang_ring':'全景 55 正面。南花坛旁的浅色卵石、分块石带与外侧车行边界按可见弧线推估。果皮箱随使用会移位。',
 'guang_drive':'全景 55 后面。车道与深色卵石带交于草坪尖角。上方线缆仅还原可见的一跨，杆高、垂度和东端估计。庭院题字以校方近照为准。',
 'guang_porch':'全景 55 右面。北门雨棚、横窗、柱脚与弧形花坛可见，部分空调外机位置采用旧照。楼名和立面取较新的校方照片。',
 'guang_look':'全景 55 左面。从致广楼门前回望博达楼和西门。用铺装双环和远处门轴检查方位，树冠与停放车辆仅作示意。',
 'gate_west':'全景 56 右面。以底图门线为基准，按旧全景 54、55、56 共同调整历史门楼。路面及校外沿街建筑后续有变化，未将旧商铺招牌当成现状依据。',
 'gate_crest':'全景 56 后面。利用校徽侧墙和门柱接缝核对侧翼转折。校外房屋和电线遮挡部分无法确认，保留简化环境。',
 'stand_front':'校方 2026 年 11 月运动会照片。按通道、两侧高窗和台口核对比例，取左右两块灰砖的纹理周期估排砖缝。未设置临时展板、活动桌椅和人群。',
 'stand_bays':'校方 2026 年 11 月合影。用相邻楼体和三段膜顶推估钢架间距。人群遮挡下部，视距与台口高度仍有不确定性。'
}
REPORTS={
 '新增视角与外景校核':'court_lines gym_return_w gym_return_e gym_bamboo gym_trees guang_porch guang_look guang_ring guang_drive gate_west gate_crest stand_front stand_bays academic1 academic1_yard boda boda_yard academic2 zhiguang avenue',
 '东门广场照片拟合':'gate_east',
 '图书馆两侧照片及全景复核':'library_east library_west library_pond library_front library_south library_north',
 '致美楼照片拟合':'gym',
 '知新楼照片拟合':'zhixin',
 '知新楼草坪与铜像复核':'bust',
 '东湖柱面航拍复核':'lake',
 '北弯道题词碑复核':'motto',
 '服务大厅与汀步复核':'service_hall',
 '田径场航拍复核':'track',
 '时新楼方位复核':'shixin shixin_north',
 '立达楼与校训石方位复核':'lida lida_gate stone stone_front',
 '球场与水塔方位复核':'court court_cross court_north',
 '五向航拍与南弯道复核':'court_air air_down air_south air_west air_north',
 '田径场三处全景复核':'track_lane track_gate pavilion north_path north_garden north_track dining dining_north residences apartment_gables apartment_court south_fence'
}
BY_PHOTO={k:'reports/'+file+'.json' for file,keys in REPORTS.items() for k in keys.split()}
def webp(src,dest,wh,q,force=False):
    if not force and src.is_file() and dest.is_file() and dest.stat().st_mtime_ns>=src.stat().st_mtime_ns:return
    assert src.is_file(),str(src)
    with Image.open(src) as im:
        im.thumbnail(wh,Image.Resampling.LANCZOS)
        im.convert('RGB').save(dest,format='WEBP',quality=q,method=4)
def sha(path):
    with path.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()

def point_table(raw,review,stats):
    # Bind each use and baseline result to the specific archived feature by identity.
    result=defaultdict(list)
    with (R/'实景精度逐点.csv').open('r',encoding='utf-8-sig',newline='') as file:
        for row in csv.DictReader(file):
            key=row['机位']
            q=raw[key]
            assert int(row['点号'])==len(result[key])+1
            r=review[key]['特征'][len(result[key])]
            assert (row['地物'],row['原片'],json.loads(row['照片像素']))==(r['地物'],q['path'],r['照片_px'])
            assert math.dist(json.loads(row['当前版坐标']),r['工程坐标_m'])<.00002
            assert math.dist(json.loads(row['当前版像素']),r['复投_px'])<.002
            assert abs(float(row['新偏差px'])-r['图像偏差_px'])<.003
            old=float(row['旧偏差px']) if row['旧偏差px'] else None
            assert (old is None)==(key in stats['新增方向'])
            result[key].append(dict(name=r['地物'],kind=r['类别'],xyz=r['工程坐标_m'],measured=r['照片_px'],
                                    projected=r['复投_px'],delta=r['图像偏差_px'],role=row['用途'],
                                    old=old,err=float(row['新误差‰']),
                                    prevXYZ=json.loads(row['对照版坐标']) if old is not None else None,
                                    prevPixel=json.loads(row['对照版像素']) if old is not None else None))
    assert Counter(r['role'] for group in result.values() for r in group)==stats['用途计数']
    assert result.keys()==review.keys()==raw.keys()
    return result

def object_links(points,final):
    source=read(R/'检验点与存档构件.json')
    assert source['重开存档SHA256']==final['重开存档SHA256']
    assert all(source[k]==v for k,v in final['检验点与存档构件'].items())
    for row in source['逐项']:
        p=points[row['机位']][row['点号']-1]
        assert p['role']=='verify' and p['name']==row['地物'] and p['xyz']==row['坐标_m']
        assert 'part' not in p
        p['part']=dict(name=row['对象'],kind=row['取点部位'],face=row.get('面序号'),char=row.get('字符'))
    assert all(('part' in p)==(p['role']=='verify') for group in points.values() for p in group)
    return source['不同空间坐标数']


def comparisons(stats,points):
    subset=lambda d:{'n':d['点数'],'views':d['方向数'],'a':d['等权方向对照版均值‰'],'b':d['等权方向当前版均值‰'],
                     'drop':d['等权方向下降%'],'better':d['改善点数'],'worse':d['偏差增加点数']}
    def directions(field,role,total):
        rows=[]
        for k,row in stats['逐方向'].items():
            record=row[field]
            if not record:continue
            items=[i for i,q in enumerate(points[k]) if q['old'] is not None and
                   (role is None or q['role']==role)]
            assert len(items)==record['点数']
            if role!='verify':
                # Open the largest remaining discrepancy first on this direction.
                items.sort(key=lambda i:-points[k][i]['delta'])
            rows.append(dict(id=k,tag=row['标题'],indices=items,**subset(record)))
        if role!='verify':rows.sort(key=lambda r:-r['b'])
        assert len(rows)==stats[total]['方向数'] and sum(row['n']for row in rows)==stats[total]['点数']
        return rows
    return dict(total=stats['全部点数'],fresh=stats['新增方向'],covered=stats['原无测点现已覆盖'],
                overall=subset(stats['独立检验']),other=subset(stats['去除球场横向机位的检验']),
                legacy=subset(stats['沿用读数']),common=subset(stats['共同方向全部点']),
                directions=directions('独立检验','verify','独立检验'),
                baseline=directions('沿用读数','legacy','沿用读数'),
                shared=directions('同点比较',None,'共同方向全部点'))

def stages(force):
    rows=[]
    for shot in ('01_校园鸟瞰','07_田径场与生活区'):
        parts=[]
        for title,slug,group in [('校园白模','white','白模预览'),('建筑精修','detail','建筑预览'),('完整场景','final','最终预览')]:
            src=R/group/(shot+'.png')
            dest=A/'views'/(slug+shot[:2]+'.webp')
            # Rebuild the portable stage previews from their source PNGs.
            if src.is_file() or slug=='final':
                webp(src,dest,(960,540),91,force)
            elif not dest.is_file():
                raise FileNotFoundError(f'缺少 {dest.name}，请按 README 重新渲染 {group}。')
            with Image.open(dest) as im:
                assert im.size==(960,540) and im.format=='WEBP',dest
                im.load()
            parts.append(dict(title=title,img=dest.relative_to(ROOT).as_posix()))
        rows.append(dict(shot=shot[:2],title=shot[3:],parts=parts))
    return rows

def recent(raw):
    index=read(ROOT/'references/index.json')
    pics=read(ROOT/'references/近期外景.json')
    out=[]
    for name,p in pics.items():
        assert (ROOT/name).is_file() and index[name]==p['url']
        key=next((k for k,r in raw.items() if r['path']==name),None)
        out.append(dict(img=name,page=p['ref'],time=p['活动时段'],caption=p['内容'],ref=key))
    return out

def panoramas(raw,final):
    # Side faces only. Exclude view sets missing even one side. Projecting
    # photos onto the four vertical sides needs neither pole interpolation
    # nor the top/down faces. Clockwise order in the image viewer is b,l,f,r.
    stations=[(55,'致广楼庭院','guang_porch'),(30,'致美楼北广场','gym_return_e'),
              (45,'图书馆西池','library_front'),(50,'北弯道与重檐亭','pavilion'),
              (46,'下沉球场','court'),(52,'生活区与南弯道','residences'),
              (53,'田径场东侧','track_gate'),(1,'校园航拍','court_air')]
    by_path={v['path']:k for k,v in raw.items()}
    out=[]
    for i,title,start in stations:
        key=f'全景{i}'+('五' if i==1 else '四')+'面共点及正交核验'
        assert final['实拍机位核验'][key]=='通过'
        ids=[by_path[f'references/panoramas/{i}_{s}.jpg']for s in 'blfr']
        assert all(raw[t]['size']==[800,800] and raw[t]['lens']==18 for t in ids)
        assert start in ids
        out.append(dict(station=i,title=title,faces=ids,start=start))
    return out

def field_records(force,draft,*,thumbnails=True):
    from precinct_views import VIEWS as details
    from posixpath import normpath
    from field_sheet import choose,kind
    labels=read(R/'复测布点建议.json')['图内位置']
    # Native image coordinates. Do not scale locations to the browser window.
    points=[]
    for row in choose()[0]:
        label=labels[row['点位ID']]
        ref=row['对照索引']
        points.append(dict(id=row['点位ID'],name=row['位置'],role=kind(row),part=row['部位'],
                  xy=label['点心'],box=label['标签'],mode=row['可比维度'],basis=row['模型依据'],
                  xyz=[row[k] for k in ('模型X_m','模型Y_m','模型本地Z_m')],
                  ref=ref if ref.startswith('#')else normpath('reports/'+ref)))
    captions=[
        ('东南片区','沿着消防场地与环湖路核对新公寓、景观湖、图书馆和东门的位置。场地按 2024 年批后图恢复，竣工状态待复核。','#survey/plan'),
        ('北立面','十层主体按图示高度 39.2 米建模。楼梯间外凸 3.5 米，紧邻一处凹口。房间分隔、阳台和屋面设备按可见资料推估。','#map/67'),
        ('西侧庭园','西侧为 7 个普通车位，北侧为 12 个充电位。独立楼梯间南侧为室外活动区，地下设备房未建模。','reports/东南场地实模净距.json'),
        ('景观湖','沿水岸查看北台、接引步道、踏步和浅水边缘。水面由 67 个图面读数插值，树种、水位和栏杆细部为估计。','#survey/plan'),
        ('环湖路','和实广场南缘向下接环湖路。林木沿平台和步道避让，42 个树池分布在路侧及平台。','#survey/plan'),
        ('南立面','主跨为 50.60 × 21.80 米。新楼室内比相邻 9 栋暂定地坪高 0.50 米，南门雨棚与立面分格为推绘。','#map/67'),
        ('校园东轴','和实广场有 52 个银杏树池，横向通道宽 7 米。沿广场中轴可见雕塑、图书馆东入口和前坪。','#revision/library_east/all/photo'),
        ('正投影','正投影宽度 255 米。用于查看公寓、车位、路缘和湖岸的相互位置。规划线和设计标高另列在对读图。','#survey/plan'),
        ('东门前坪','门柱、球形柱帽、校名石、弧形石铺、树池和门房分开建模。题名石与图示线心差约 2.68 米。','#revision/gate_east/all/photo'),
        ('东门门房','按对称梯形轴网和总面积估算外墙，门房高度 5.10 米。檐口、窗格、闸机与室外设施参照照片。','reports/东门场地实模复核.json'),
        ('西门外侧','参照历史全景重建砖石门额、校徽、金字和投光灯。双柱轴距约 9.10 米，实际楼高与现状待测。','#revision/gate_crest/all/photo'),
        ('西门内侧','反看北门房与柱座之间的凹口、伸缩门和人行通道。旧全景背面四点的平均偏差仍约 19 像素。','#revision/54_f/all/photo'),
        ('知新楼','入口前坪按南墙方向旋转，铺面与末级踏步间设收口缝。白色短栏、石球及两侧花坛按校方照片推估。','#revision/zhixin/all/photo'),
        ('致广楼','对照致广楼前的环形绿篱、整体石球与斜面导览台。图面按工程轮廓补绘，原牌小字无法逐字辨认。','#revision/zhiguang/all/photo'),
        ('致美楼','沿北面入口查看波浪挑檐的条形排板、凿面石柱、转折踏步与平台。板距来自近照估读。','#revision/gym/all/photo'),
        ('东门石刻','两级环形踏步、八段弧形花池和草坪共享外壳。校名石底部接到草坪。石肩、植栽与缝线为影像估计。','#revision/gate_east/all/photo'),
        ('田径场','从跑道内场望向西看台。三跨膜顶下的管肋与拉索连续，后墙为四道斜撑留口。可对照门洞、台阶和球场草带。','#revision/stand_bays/all/photo'),
        ('生活区','从西南方向查看食堂折边屋盖及周边道路。屋盖已检查共边和闭合，食堂编号与实际高度尚待核实。','#revision/dining/all/photo'),
        ('食堂门廊','按同站两面旧全景恢复蓝色竖牌、柱脚、三段门头、吊顶与高窗。门额保留通称，竖牌和横幅依据照片中的文字。','#revision/dining_north/all/photo'),
        ('博达楼东翼','汀步穿过草坪与修业大道相接。按 51 站四向与 54 站背面调整外廊、窗前树带和宣传栏。树高、种类与东翼位置为影像估计。','#revision/service_hall/all/photo'),
        ('弯道石铺','主步道的镶条和石板按弧线排布。两侧座凳旁设排水沟，台面支脚逐一接地。座凳位置、缝宽、排水孔数按图像推估。','reports/北弯道石铺截线.svg'),
        ('六角亭','三级青石亭基上设六根朱柱和四跨坐凳。保留上下檐翼角，瓦垄、槛窗、梁枋与宝顶连成一体。两侧入口和遮挡部分为推估。','#revision/pavilion/all/photo'),
        ('题词碑','亭东侧可见碑前踏面和过沟板。按照片恢复红框、灰板、原有题词、印章和瓦垄。碑背及台阶的实际尺寸待核。','#revision/motto/all/photo'),
        ('北侧球门','从门前斜看横梁、撑杆、侧网和场地线。绳网下垂及埋件尺度为估计，场地边线与草坪共用顶面。','#revision/north_track/all/photo'),
        ('沿路设施','从修业大道向西看树池、灯座、长椅和分类桶。铺装按石圈外缘留缝，逐个支脚核对下方承托。树池位置、设备型号和基础做法需现场确认。','reports/沿路设施承托.json'),
        ('五球环灯','从侧面查看四向灯臂、上层球罩和金属护环。灯心按照片估排，灯座、护环截面和表面光泽为近似表现。','reports/沿路设施承托.json')]
    gallery=[]
    for (name,eye,target,lens,_),(group,caption,link) in zip(details,captions,strict=True):
        key=name[0];file='reports/场地详图/'+name+'.png'
        if draft and not (ROOT/file).exists():continue
        thumb='assets/views/detail-'+key+'.webp'
        if thumbnails:webp(ROOT/file,ROOT/thumb,(580,362),86,force)
        gallery.append(dict(id=key,name=name[2:],file=file,thumb=thumb,group=group,note=caption,
            px=[3840,2400 if lens else 3840],ref=link,eye=eye,target=target,lens=lens))
    plan=read(R/'规划总图配准.json')
    vertical=read(R/'竖向与地表复核.json')
    d=vertical['地表']['选区']
    return dict(plates=gallery,points=points,plan=[plan['图面拟合RMS_m'],plan['配准路口RMS_m'],
              *[v['平面距离_m']for v in plan['未参与平移的路口']],vertical['坡段需对读数'],len(vertical['坡段'])],
              surface=[d['校园底图边界内']['点数'],d['东湖水面内缩15.5m_窗口内']['中位'],
              *vertical['地表']['平均列行间距_m'],d['新10号公寓主体']['点数']])

def assemble(draft=False,force=False):
    A.mkdir(exist_ok=True);(A/'views').mkdir(exist_ok=True)
    raw=read(ROOT/'data/photo_poses.json');sources=read(ROOT/'references/index.json')
    review=read(R/'照片特征复投.json')['机位']
    stats=read(R/'实景精度对比.json')
    final=read(R/'check_final.json')
    assert final['版本']==stats['版本']==VERSION, '工程、报告与图册版本不一致'
    if '轮廓核验' not in final:
        raise RuntimeError('完整场景的轮廓复核尚未结束，请在 rebuild.py 的完整场景检查结束后生成图册。')
    points=point_table(raw,review,stats)
    distinct=object_links(points,final)
    assert distinct==stats['检验点不同空间位置数']
    base=read(R/'对照版_文件基线.json')
    oldroot=ROOT.parent/base['来源目录']
    archive=R/'对照版_对照图来源.json'
    proxies=read(archive) if archive.exists() else {}
    assert NOTES.keys()==raw.keys()
    assert BY_PHOTO.keys()<=raw.keys() and all((ROOT/p).is_file() for p in BY_PHOTO.values())
    oldposes=read(ROOT/'data/baseline_poses.json')
    (A/'baseline').mkdir(exist_ok=True)
    views=[];photos=[]
    for name in production():
        n=int(name[:2]);number=f'{n:02d}';title,caption,key=VIEWS[n]
        src=(R/'最终预览' if draft else ROOT/'renders')/(name+'.png')
        with Image.open(src) as im:assert im.size==((960,540) if draft else (3840,2160))
        img='assets/views/'+number+'.webp'
        webp(src,ROOT/img,(2560,1440),93,force or draft)
        webp(src,A/'views'/('s'+number+'.webp'),(320,180),85,force or draft)
        rel='renders/'+src.name
        old=oldroot/rel
        dest=A/'views'/('old'+number+'.webp')
        if old.is_file():
            assert sha(old)==base['对照版文件'][rel],rel
            if force or not dest.exists() or number not in proxies or proxies[number]['预览SHA256']!=sha(dest):
                webp(old,dest,(2560,1440),93,True)
            proxies[number]={'对照版成图':rel,'对照版成图SHA256':base['对照版文件'][rel],'预览SHA256':sha(dest)}
        with Image.open(dest) as im:assert im.size==(2560,1440)
        # Extraction on another computer has no baseline tree. Keep the supplied proxies.
        assert proxies[number]=={'对照版成图':rel,'对照版成图SHA256':base['对照版文件'][rel],'预览SHA256':sha(dest)}
        views.append(dict(id=number,title=title,caption=caption,ref=key,img=img,full=rel,old='assets/views/'+dest.name))
    assert len(proxies)==len(views)==13
    if not archive.exists() or proxies!=read(archive):
        archive.write_text(json.dumps(proxies,ensure_ascii=False,indent=2),encoding='utf8')
    for key,note in NOTES.items():
        q=raw[key];preview='reports/实拍复核/REF_'+key+'.png'
        if draft:  # newest trial per station, never used in the release
            files=sorted(R.glob('*/REF_'+key+'.png'),key=lambda p:p.stat().st_mtime_ns,reverse=True)
            assert files,key
            preview=files[0].relative_to(ROOT).as_posix()
        assert (ROOT/preview).is_file(),preview
        org=q['path']
        assert review[key]['幅面']==q['size'] and len(points[key])==review[key]['点数']
        prior=None
        if key in oldposes:
            rel='reports/实拍复核/REF_'+key+'.png'
            prior='assets/baseline/REF_'+key+'.png'
            original=oldroot/rel
            h=base['对照版文件'][rel]
            assert oldposes[key]['path']==org and oldposes[key]['size']==q['size']
            if not (ROOT/prior).exists():
                assert sha(original)==h
                shutil.copyfile(original,ROOT/prior)
            assert sha(ROOT/prior)==h
            with Image.open(ROOT/prior) as im:assert list(im.size)==q['size']
        if not draft:
            with Image.open(ROOT/preview) as im:assert list(im.size)==q['size']
        photos.append(dict(id=key,title=q['title'],photo=org,preview=preview,url=sources[org],note=note,
            source='校方旧全景' if 'panoramas' in org else '校方实拍',kind=q['kind'],taken=q.get('captured','')[:10].replace(':','.'),
            lens=q['lens'],px=q['size'],projection=q.get('projection','PERSP'),report=BY_PHOTO.get(key,'reports/实景精度对比.json'),
            points=points[key],mean=review[key]['图像平均偏差_px'],added=key in stats['新增方向'],
            prior=prior,oldLens=oldposes.get(key,{}).get('lens'),camera=q['pos'],
            oldCamera=oldposes.get(key,{}).get('pos')))
    per_id={int(b['要素ID']):b for b in buildings()}
    library()
    items=[]
    for b in read(ROOT/'data/buildings.json'):
        row=per_id[b['id']]
        px,py=pt(float(row['质心X_米']),float(row['质心Y_米']))
        items.append(dict(id=b['id'],tag=row['白模编号'],title=row['展示名或位置说明'],cat=row['类别'],
          obj=row['模型对象'],plan=path(b['points'],b['holes']),x=round(px,2),y=round(py,2),
          height=b['height'],levels=b['floors'],src=row['轮廓或资料'],note=row['待核项'],base=row['重开核对基准'],
          area=row['模型投影_平方米'],basis=row['图像依据范围'],references=PHOTOS.get(b['id'],'').split(),
          certainty=b['id'] not in (1318426240,-10)))
    assert final['与原版前八台机位及镜头一致'] and final['与对照版全部展示和总图机位一致']
    pack={'views':views,'photos':photos,'buildings':items,'stats':final['轮廓核验'],'draft':draft,
          'pointLocations':distinct,'planAxes':[OX,OY,PLAN_SCALE],'tours':panoramas(raw,final),'measure':comparisons(stats,points),'stages':stages(force),'recent':recent(raw),'version':VERSION,'model':'blender/'+BLENDS[-1]}
    pack['site']=field_records(force,draft)
    import edition,layer_map
    layer_map.run()
    pack['revision']=edition.generate(VIEWS,NOTES,draft)
    (A/'atlas-data.js').write_text('window.CAMPUS='+json.dumps(pack,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    print('Offline atlas',len(views),len(photos),len(items),'draft' if draft else 'release')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--draft',action='store_true');cli.add_argument('--force',action='store_true')
    args=cli.parse_args()
    draft=A/'atlas-data.js'
    assemble(args.draft,args.force or (not args.draft and draft.exists() and '"draft":true' in draft.read_text('utf8')))
