"""Generate the Chinese inspection note using the archived Blender and photo checks."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from project_version import VERSION

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'reports'


def read(stem):
    return json.loads((R/(stem+'.json')).read_text('utf8'))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def geometry():
    poses = json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
    models = {k: read('check_'+k) for k in ('white', 'detail', 'final')}
    final = models['final']
    old = read('原版模型抽查')
    baseline=read('对照版_工程基线')
    keep=read('对照版_保留核查')
    saved=read('对照版_文件基线')
    metrics=read('实景精度对比')
    require(metrics['版本']==VERSION and all(m['版本']==VERSION for m in models.values()), '精度报告或工程版本不一致')
    test=metrics['独立检验']
    trim=metrics['去除球场横向机位的检验']
    legacy=metrics['沿用读数']
    prevposes=json.loads((ROOT/'data/baseline_poses.json').read_text('utf8'))
    previous=read('对照版_照片特征复投')
    perspective=len([p for p in poses.values() if p.get('projection','PERSP')=='PERSP'])
    overlay = read('实拍叠图检查')
    require(overlay['通过'] and overlay['透视方向数']==perspective==len(poses)-1 and overlay['工程']==final['reopened'], '实拍叠图检查')
    geo = read('地理数据检查')
    mesh = read('实体尺寸复核')
    space = read('空间核验')
    orig = read('原工程保留核查')
    proj = read('照片特征复投')
    require(orig['一致数']==orig['核对文件数']==len(orig['逐项结果'])==33 and all(q['与基线一致'] for q in orig['逐项结果']), '原版保留核查未通过')
    require(keep['一致数']==keep['核对文件数']==len(keep['逐项结果'])==358 and
            keep['另核对交付包与清单']==len(keep['源交付包与清单'])==3,'旧目录核查记录缺失')
    for path,group in [('逐项结果','对照版文件'),('源交付包与清单','源交付包与清单')]:
        require({t['文件']:t['当前SHA256'] for t in keep[path] if t['与基线一致']}==saved[group],'旧目录哈希核验')
    require(len(geo['检查'])>=65 and set(geo['检查'].values())=={'通过'}, '地理数据检查未通过')
    require(mesh['全部通过'] and mesh['复核项数']==len(mesh['检查'])>=148 and all(q['通过'] for q in mesh['检查']), '实体尺寸复核未通过')
    require(space['通过'] and not any(space['中心点冲突'].values()) and not space['树池未对位'], '空间核验未通过')
    require({k:r['数量'] for k,r in space['实模柱脚复查'].items()}=={'东门墙柱':16,'侧路路灯':12,'连廊柱础':4}
            and space['实模柱脚复查']['东门墙柱']['距人行道最小水平距离_m']>.1
            and min(r['距车道最小水平距离_m']for r in space['实模柱脚复查'].values())>.5, '落地构件与道路')
    require(len(prevposes)==47 and set(prevposes)<set(poses) and len(poses)>=60 and
            set(metrics['新增方向'])==set(poses)-set(prevposes) and len(metrics['新增方向'])>=13 and
            len(metrics['原无测点现已覆盖'])==17 and set(metrics['原无测点现已覆盖'])==set(prevposes)-set(previous['机位']),
            '新增与补齐方向')
    require(len(poses)==proj['机位数']==metrics['方向数'] and set(proj['机位'])==set(poses)==set(metrics['逐方向']) and
            proj['特征点数']==metrics['全部点数']==sum(p['点数'] for p in proj['机位'].values())>=820 and
            all(p['点数']>0 for p in proj['机位'].values()), '实拍复核数据不完整')
    require(proj['复投与拟合记录最大差_px']<.05, '检查模型中的相机参数')
    obj=read('检验点与存档构件')
    require(overlay['游标定位点数']==proj['特征点数']-proj['机位']['lake']['点数'] and
            overlay['游标坐标最大舍入差_m']<.0001,'视口 3D 游标定位')
    held={(k,i) for k,group in proj['机位'].items() for i,p in enumerate(group['特征'],1) if p['类别']=='独立检验点'}
    require(obj['重开存档SHA256']==final['重开存档SHA256'] and
            all(obj[k]==v for k,v in final['检验点与存档构件'].items()) and
            obj['方向数']==test['方向数'] and
            obj['网格读数']+obj['文字读数']==obj['读数']==len(obj['逐项'])==test['点数']==len(held) and
            obj['不同空间坐标数']==metrics['检验点不同空间位置数']==len({tuple(v['坐标_m']) for v in obj['逐项']}) and
            {(v['机位'],v['点号']) for v in obj['逐项']}==held,'检验点与实际存档对象的对应')
    for v in obj['逐项']:
        p=proj['机位'][v['机位']]['特征'][v['点号']-1]
        require(v['地物']==p['地物'] and v['坐标_m']==p['工程坐标_m'] and v['对象'] and
                ((v['依据']=='指定对象网格' and v['面序号']>=0 and v['材质']) or
                 (v['依据']=='文字原点' and v['字符'] in ('一','楼'))),v['地物']+' 存档参照')
    require(metrics['原读数完整保留'] and legacy['点数']==previous['特征点数']==metrics['用途计数']['legacy']==428 and
            test['点数']==metrics['用途计数']['verify']>=40 and test['方向数']>=10 and
            metrics['达到目标'] and test['等权方向下降%']>=metrics['目标下降%']>=15 and
            len(metrics['全部退步检验点'])==test['偏差增加点数'],'核验方法或点数与基线不符')
    with (R/'白模编号与楼栋复核.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    with (R/'对照版_楼栋基线.csv').open(encoding='utf-8-sig',newline='') as f:
        original_rows=list(csv.DictReader(f))
    for group in [rows,original_rows]:
        require(len(group)==67 and len({r['要素ID'] for r in group})==67,'楼栋编号不完整')
    require(all([r[k] for r in rows]==[r[k] for r in original_rows] for k in ('白模编号','要素ID','质心X_米','质心Y_米')),'楼位或编号与对照版不符')
    referenced=sum(bool(r['图像参考']) for r in rows)
    require(referenced>=35 and all(r['待核项'] and r['图像依据范围'] for r in rows),'楼栋图像对应表不完整')
    ids = set()
    t = [f'# 东湖校区实景精修版 {VERSION} · 验收记录', '',
         '[离线对照](../成果对照.html)　·　[总平面](../renders/09_校园总平面.png)　·　[白模编号与楼栋复核](白模编号与楼栋复核.csv)　·　[工程说明](../README.md)', '',
         '本记录核验模型是否保留底图轮廓、能否复现选定照片中的可见位置，以及下载后所需的工程资源是否齐全。适用范围为室外场景展示。资料中没有独立测量控制点。', '',
         '## 存档与构建', '',
         '| Blender 工程 | 对象 | 网格 | 网格面数 | 轮廓核对 | 重开检查 |',
         '|---|---:|---:|---:|---:|---|']
    for stage, info in models.items():
        path = ROOT/'blender'/info['reopened']
        require(path.is_file() and path.stat().st_size==info['重开存档字节数'],path.name)
        with path.open('rb') as archive:
            require(hashlib.file_digest(archive,'sha256').hexdigest()==info['重开存档SHA256'],
                    stage+' 工程已变更，请重新核验该存档')
        for key in ('unpacked_fonts','missing_features','mesh_validation_changes','external_libraries','no_material','资源图像缺失'):
            require(not info[key], stage+' '+key)
        require(info['与原版前八台机位及镜头一致'] and info['与对照版全部展示和总图机位一致'] and
                len(info['cameras'])==14+len(poses) and info['实拍机位核验']['全部通过'] and
                info['实拍机位核验']['数量']==len(poses) and
                all(info['实拍机位核验'][f'全景{n}四面共点及正交核验']=='通过' for n in (30,45,46,50,52,53,55)), stage+' 镜头')
        shapes = info['逐栋核验']
        require(shapes['底图轮廓']==66 and shapes['补绘轮廓']==1 and shapes['核验数量']==67 and
                shapes['交并比最低值']>=.99998 and shapes['最大边界偏差_m']<=.001, stage+' 数量和轮廓一致性')
        with (R/shapes['核验表']).open(encoding='utf-8-sig', newline='') as file:
            rows = list(csv.DictReader(file))
        keys = {r['要素ID'] for r in rows}
        require(len(keys)==len(rows)==67 and (not ids or keys==ids), stage+' 楼栋编号')
        box=info['建筑对象范围复核']
        require(set(box)==keys and all(0<=r['最大平面外扩_m']<r['外扩检查上限_m'] and
                -.5<r['包围盒_m'][2][0]<r['包围盒_m'][2][1]<r['顶点高程检查上限_m'] for r in box.values()),
                stage+' 建筑对象范围')
        if stage=='final':
            require(box==models['detail']['建筑对象范围复核'],'建筑版与完整版主体网格范围不一致')
        ids = keys
        t.append(f"| [{path.stem}](../blender/{path.name}) | {info['object_count']:,} | {info['mesh_count']:,} | "
                 f"{info['faces_unique_meshes']:,} | [67 项]({shapes['核验表']}) | [通过](check_{stage}.json) |")
    outline = final['轮廓核验']
    before, after = outline['原工程书库四翼'], outline['当前工程截面']
    t += ['', f"用 Blender {final['Blender']} 重开三份工程，未发现缺失图像、未打包的外部字体、外部库依赖或待修复的网格。网格面数对共享实例只计一次。[原版存档](原版模型抽查.json)有 {old['物体']:,} 个对象、{old['网格面数_共享仅一次']:,} 个网格面。对象和面数用于评估编辑负载。三份重开记录中的存档字节数及 SHA-256 均与交付文件相符。",
          '', f"[原版的 {orig['核对文件数']} 份文件](原工程保留核查.json)以及[对照版的 {keep['一致数']} 份文件、校验清单和两份历史压缩包](对照版_保留核查.json)均与基线一致。核对在原目录旁完成。解压到其他目录后保留该次记录。", '',
          f"[对照版完整工程](对照版_工程基线.json)有 {baseline['object_count']:,} 个对象、{baseline['faces_unique_meshes']:,} 个独立网格面。本版完整场景有 {final['triangles_unique']:,} 个独立三角面、{final['materials']:,} 种材质和 {final['editable_text']} 个可编辑文字对象。14 台展示相机与对照版一致，含 09 号正交相机。其余 13 个机位均可在离线页比较。", '',
          f"[Blender 实拍叠图检查](实拍叠图检查.json)中，{perspective} 张透视参考图均可加载。逐点检查 {overlay['游标定位点数']} 处 3D 游标位置，核对原片尺寸、不透明度、首尾切换和面板重复加载。切换机位及结束对照后，临时移动的游标恢复到原位置。已检查临时图片清除、原机位与原画幅恢复。", '',
          '## 平面与场地', '',
          '67 项包含 66 个地图建筑要素与 1 个推估的公寓轮廓。同栋楼的分翼可能单列。致美楼按屋盖投影核对，致广楼按五层上沿连续外墙核对，局部外廊或台基的取线基准见逐栋表。', '',
          '三份工程各核对 67 个主体对象的三维包围盒。建筑版与完整版的主体对象范围一致。对立达楼门廊、北翼顶棚、知新楼门前和两座外廊单列外挑限值。1 栋和二教学楼的格构天线按各自的屋顶附加高度检查。限值用于发现错位构件，独立的附属对象另查。', '',
          f"楼栋表有 {referenced} 项关联照片或全景，其中包含航拍远景和楼群定位。其余 {67-referenced} 项按底图与相邻构件估计。图像依据范围逐栋注明。", '',
          f"[图书馆轮廓叠合图](图书馆轮廓对照.svg)对比原存档的四翼投影和本版 {outline['截面高度_m']} 米高处水平截面。交并比为重叠面积除以合并面积，仅表示模型与本地底图的一致性。", '',
          f'| 部位 | 底图面积（平方米） | 原版交并比 | {VERSION} 交并比 |', '|---|---:|---:|---:|']
    for name in ('书库主体','内院'):
        t.append(f"| {name} | {after[name]['底图面积_m2']:,.2f} | {before[name]['交并比']:.2%} | {after[name]['交并比']:.2%} |")
    t += ['', f"- [地理数据](地理数据检查.json)通过 {len(geo['检查'])} 项检查，涵盖用地、路面、广场、田赛区、步道和水岸之间的关系。",
          f"- [实体尺寸](实体尺寸复核.json)通过 {mesh['复核项数']} 项检查。重新打开完整工程后，读取网格顶点、面和标高，与设计输入比对。",
          f"- 从几何面读取实验楼架空廊桥四处柱脚、东门三段围墙的十六处柱脚、十二座挑臂灯座。它们距模型车道最小水平距离依次为 {space['实模柱脚复查']['连廊柱础']['距车道最小水平距离_m']:.2f}、{space['实模柱脚复查']['东门墙柱']['距车道最小水平距离_m']:.2f}、{space['实模柱脚复查']['侧路路灯']['距车道最小水平距离_m']:.2f} 米。这些尺寸只说明模型布局。",
          f"- 东门围墙沿侧路布置，保留南侧支路开口，含压顶的平面包络到人行道最小水平间距为 {space['实模柱脚复查']['东门墙柱']['距人行道最小水平距离_m']:.3f} 米。致广楼庭院最近乔木原点到环形铺装外沿的水平距离为 {space['致广楼庭院乔木根部至圆形铺装外沿最小水平距离_m']:.2f} 米。均按模型读取，未作现场测量。",
          "- 东门前坪两侧各有两段花槽，槽内的 34 株高干整形灌木逐株复核根部位置。遮挡处和照片外的间距为推估。致美楼北广场的两块排水篦子各有 21 个八边形槽孔，另核对混凝土面的预留孔与分缝。",
          "- 北弯道覆土、落叶与草叶顶点在跑道外侧。按足球场白线内的平面范围检查其他网格，排除足球场自身的标线与球门，模型 Z 高于 0.104 米草面的其他网格顶点数为 0。检查不含手工隐藏的物件，不保证每个面均无穿插。",
          f"- [空间核验](空间核验.json)覆盖 {space['数量']['COL_植被_乔木']:,} 株校内乔木、{space['数量']['COL_植被_灌木']:,} 株灌木及滨水和外围配景，所查种植原点未发现冲突。东广场 {space['东广场树池']} 个树池均对位。允许树冠伸出。没有测试整株树的三维碰撞或人员通行净空。", '',
          '## 照片与模型的对应关系', '',
          f"[实景精度对比](实景精度对比.md)保留对照版的 {legacy['点数']} 处原片读数，补齐 {len(metrics['原无测点现已覆盖'])} 个原先缺少双向读数的方向，另加 {len(metrics['新增方向'])} 个实拍方向。[逐点 CSV](实景精度逐点.csv) 分列各点用途、坐标、像素和偏差。", '',
          f"从同批照片中另取 {test['点数']} 个未用于相机或构件调整的检验点。各点的像素距离除以原片对角线后乘 1,000，先按方向求均值，再对 {test['方向数']} 个方向等权平均。对照版为 {test['等权方向对照版均值‰']:.3f}‰，{VERSION} 为 {test['等权方向当前版均值‰']:.3f}‰，偏差下降 {test['等权方向下降%']:.2f}%。{test['改善点数']} 个点改善，{test['偏差增加点数']} 个点偏差增加。", '',
          f"[检验点与存档构件](检验点与存档构件.json)记录 {obj['读数']} 条读数对应的 {obj['不同空间坐标数']} 处不同空间坐标。按地物指定对象后，{obj['网格读数']} 条反查存档网格最近面，{obj['文字读数']} 条核对文字排版原点。窗心、扶手轴线和柱脚中线等可能位于构件内部。核验不移动原有点，最近面不一定是可见面，间距只说明模型内部关系。", '',
          f"去掉旧版偏差最大的球场横向全景后，余下 {trim['方向数']} 个方向下降 {trim['等权方向下降%']:.2f}%。沿用 {legacy['点数']} 个点按方向等权计算，由 {legacy['等权方向对照版均值‰']:.3f}‰ 变为 {legacy['等权方向当前版均值‰']:.3f}‰。沿用点含拟合点。检验点与拟合点来自同批照片，可能相关。以上结果只表示照片对应程度。", '',
          f"[实拍机位](实拍机位核验.json)含 {perspective} 个透视方向与 1 个东湖中心柱面方向。有些方向来自同一全景。下表列出全部 {proj['机位数']} 个方向，共 {proj['特征点数']} 处读数。点击地点可查看实拍和模型，展开“特征点复核”可查逐点读数。", '',
          '平均值和最大值为照片读图位置与模型投影之间的像面距离。部分点直接参与了拟合，各方向画幅、遮挡和取点数不同。单点吻合不能代表整幅照片。', '',
          '| 地点 | 原片像素 | 点数 | 平均差（px） | 最大差（px） |',
          '|---|---:|---:|---:|---:|']
    for key, rec in proj['机位'].items():
        pose = poses[key]
        require(rec['点数']==len(rec['特征']) and rec['幅面']==pose['size'], key)
        w,h = rec['幅面']
        t.append(f"| [{pose['title']}](../成果对照.html#photos/{key}) | {w} × {h} | {rec['点数']} | "
                 f"{rec['图像平均偏差_px']:.2f} | {rec['图像最大偏差_px']:.2f} |")
    track, aerial, lake, walk, gym = map(read, ('田径场航拍复核','五向航拍与南弯道复核','东湖柱面航拍复核','服务大厅与汀步复核','致美楼照片拟合'))
    a, b = aerial['原水平机位平均偏差_px'],aerial['联合解平均偏差_px']
    book = read('立达楼书页与题刻复核')
    pillars = gym['门廊柱距']['假设柱数与平均偏差_px']
    apron = gym['北广场铺装']
    gaps = apron['近端断口外推复核']['各点偏差_px']
    fitted = apron['白线参数复算']
    require(len(gaps)==2 and max(gaps)<3 and fitted['最大参数差_m']<.001 and
            fitted['白线八点平均差_px']<2, '北广场白线拟合或断口落点异常')
    legend = read('东门校名题字复核')
    t += ['', f"将重开模型中各相机的投影与[拟合记录](照片特征复投.json)比较，最大差为 {proj['复投与拟合记录最大差_px']:.4f} px。此值只检查保存、读取和计算过程的参数传递。", '',
          '### 几处调整的判据', '',
          f"- [东门校名题字](东门校名题字复核.json)在机位固定的条件下按 12 个字的笔画重心整体缩放、平移。初次排布与校正后平均像面差分别为 {legend['初次放置均差_px']:.2f} 和 {legend['校正后均差_px']:.2f} px。题字宽度约 {legend['整体宽度_m']:.2f} 米。",
          f"- [田径场](田径场航拍复核.json)采用 {track['对照点数']} 个球场标线等特征校正机位，同图平均差由 {track['调整机位前平均像面偏差_px']:.2f} 降到 {track['平均像面偏差_px']:.2f} px。上表还纳入 3 处起跳板读数。此片的 GPS 标记为无效。",
          f"- [五向航拍](五向航拍与南弯道复核.json)保持各方向共点、正交。32 个点的平均差由 {a['全部32点']:.2f} 降到 {b['全部32点']:.2f} px。单看篮球场的 11 个中圈，平均差由 {a['11个中圈']:.2f} 增至 {b['11个中圈']:.2f} px。这是同时兼顾足球场南北半场后的结果。",
          f"- [致美楼北入口](致美楼照片拟合.json)以三根可见石柱比较同一跨度下的排布。四柱方案平均差 {pillars['4']:.2f} px，七柱方案 {pillars['7']:.2f} px。采用四柱三开间，西端柱仍为推定。",
          f"- [致美楼西北角](../成果对照.html#photos/gym)按近照前四对白线交点估计两行平行线和统一节距，八点平均像面差 {fitted['白线八点平均差_px']:.2f} px。向东外推一格，与近端断口的两处收头相差 {gaps[0]:.2f} 和 {gaps[1]:.2f} px。这两处用于局部核对，未计入 820 处读数。旧全景 30 可辨北门首字为繁体“體”，近照中绿岛旁的沥青和标线优先于旧全景中的水泥面。",
          f"- [立达楼红色书页](立达楼书页与题刻复核.json)按四角和书脊两端校正，六点平均差 {book['平均像面偏差_px']:.2f} px。按照片中可辨的 {book['金色轮廓片数']} 处金色轮廓制作浮雕。部分细小笔画因原图分辨率而相连。",
          f"- [阳光服务大厅](服务大厅与汀步复核.json)的 {walk['对照点数']} 个特征校正后平均差为 {walk['平均像面偏差_px']:.2f} px。近处八块石板依据两侧边缘回投，照片范围外的延伸段按步距推估。",
          f"- [东湖航拍](东湖柱面航拍复核.json)另取 10 个未参与机位拟合的水线点。按估算水位回投后，至地图岸线的平均平面距离从等距柱状投影的 {lake['等距柱状投影']['水线平均图面距离_m']:.2f} 米降至中心柱面的 {lake['中心柱面投影']['水线平均图面距离_m']:.2f} 米。水位、老岸线和拼接误差均影响结果。此片 GPS 也标记为无效。", '']
    return t


def artwork():
    im = read('成图检查')
    atlas = read('图册检查')
    tests = im['复建抽查_RGB平均绝对差_0至255']
    n=read('照片特征复投')
    metrics=read('实景精度对比')
    art = [p for p in im['正式成果'].values() if p['尺寸']==[3840,2160]]
    require((len(art), len(im['正式成果']), len(im['矢量图']), len(im['展示预览']), len(im['实拍机位预览']))==(13,14,2,13,n['机位数']), '图像数量')
    require(len(tests)==3 and max(max(v) for v in tests.values())<2, '复建抽查')
    pairs=im['展示机位核对']
    require(set(pairs)=={Path(name).stem for name in im['展示预览']} and
            all(k==v['最相近的预览'] and v['平均绝对差']<v['次小平均绝对差'] for k,v in pairs.items()),'4K 与预览机位对应')
    require(not atlas['预稿'] and not atlas['外部请求'] and not atlas['载入或脚本异常'], '离线图册')
    c = atlas['测试']
    require(c['总图要素']==67 and c['实拍滑动叠放']==n['机位数'] and c['照片特征点']==n['特征点数'] and len(atlas['视口'])>=6 and
            c['对照版实拍切换']==metrics['原方向数'] and c['同机位对照']==13 and c['独立检验点']==metrics['用途计数']['verify'] and
            c['退步点链接']==metrics['独立检验']['偏差增加点数'] and c['近期外景']>=8 and c['三阶段对照']==2, '图册覆盖范围')
    require(c['当前版特征点定位']==metrics['全部点数'] and c['对照版特征点定位']==metrics['共同方向全部点']['点数'],
            '实拍位置和模型特征点定位')
    require(c['Blender面板点号']==read('实拍叠图检查')['游标定位点数'] and
            c['检验点构件定位']==metrics['独立检验']['点数'],'图册与 Blender 对照点号')
    for label,key in [('沿用读数','沿用读数'),('共同方向','共同方向全部点')]:
        require(c[label+'表行数']==metrics[key]['方向数'] and c[label+'表点数']==metrics[key]['点数'],
                label+'分方向表')
    trio=atlas['三图同看']
    require(c['三图同看']==trio['方向数']==metrics['原方向数'] and len(trio['视口'])>=8,'三图同看')
    tour=atlas['同步环看']
    require(c['同步环看站点']==tour['站点数']==len(tour['分站检查'])==8 and
            c['同步环看方向']==tour['水平方向数']==32 and len(tour['视口'])>=7 and
            len({k for r in tour['分站检查'] for k in r['顺时针方向']})==32 and
            all(len(r['画面抽查RGB平均绝对差'])>=5 and max(r['画面抽查RGB平均绝对差'])<19 and
                all(len(r[name+'接缝RGB平均绝对差'])==4 and max(r[name+'接缝RGB平均绝对差'])<20
                    for name in ('实拍','当前版')) for r in tour['分站检查']), '同步环看检查')
    lettering = im['东门题字渲染核对']
    require(lettering['平均偏差_px']<2 and len(lettering['各字可见重心偏差_px'])==12,'校名题字像面核验')
    lines = ['## 成图与复建', '',
             f"[成图检查](成图检查.json)已解码 {len(art)} 张 3840 × 2160 透视图、两幅 4320 × 2520 图纸、13 张展示预览及 {len(im['实拍机位预览'])} 张与参考照片同尺寸的渲染图，并检查两份 SVG 的画幅及内容。", '',
             f"在最终[东门同幅渲染](实拍复核/REF_gate_east.png)中使用与[原片](../references/campus_photos/gate_east.jpg)相同的红色筛选条件，12 个可见字形重心平均相差 {lettering['平均偏差_px']:.2f} px，最大相差 {lettering['最大偏差_px']:.2f} px。此项包括光照、阴影和抗锯齿的影响。", '',
             '将 13 张正式透视图与 13 张预览缩放至 240 × 135 后逐一交叉比较，按 RGB 平均绝对差寻找最接近的预览，13 张均与同名机位匹配。此项用于排查机位混用或文件错名。', '',
             '用相同输入重新生成完整工程一次。对比两次构建的 960 × 540 预览，逐像素取绝对差再按通道平均，数值范围 0 至 255。此项检验复建稳定性。', '',
             '| 机位 | 红 | 绿 | 蓝 |', '|---|---:|---:|---:|']
    for name,rgb in tests.items():
        lines.append(f"| [{Path(name).stem}](最终预览/{name}) | " + ' | '.join(f'{v:.5f}' for v in rgb) + ' |')
    lines += ['', f"[离线图册检查](图册检查.json)使用 {atlas['浏览器']}，在断网状态下核对 {atlas['本地链接']} 条本地路径和 {len(atlas['视口'])} 种窗口尺寸。已操作 13 组同机位对照、{c['实拍滑动叠放']} 组实拍叠图、{c['对照版实拍切换']} 个方向的对照版实拍机位切换、{c['照片特征点']} 个特征点和 67 个总图要素，核对 {c['楼栋与照片链接']} 个楼栋与照片的关联。核对 {VERSION} 的 {c['当前版特征点定位']} 组及对照版的 {c['对照版特征点定位']} 组机位与特征点定位，检查切换后的位置、坐标和水平距离。另查[沿用读数](../成果对照.html#measure/legacy)的 {c['沿用读数表行数']} 行和[共同方向](../成果对照.html#measure/common)的 {c['共同方向表行数']} 行，核对各行的读数范围、排序和最大偏差点链接。测试中无外部请求或页面报错。", '',
              f"[三图同看](../成果对照.html#photos/gym/trio)核对全部 {trio['方向数']} 组原片和两版图像的尺寸、路径和初始范围，另用 {len(trio['视口'])} 种窗口尺寸抽查同步缩放。平移后从实际画面边界反算三图可见范围，核对是否一致。", '',
              f"[同步环看](../成果对照.html#photos/guang_porch/pan)在 {len(tour['视口'])} 种窗口尺寸下复核，包含手机横屏和竖屏。共 {tour['站点数']} 个站点、{tour['水平方向数']} 个水平朝向。逐站核对实拍和模型的相邻画面连接顺序，并从浏览器截图抽查实际显示的画面、左右旋转和分界线。这里的 RGB 差值检查显示效果，不计入实景精度。", '']
    return lines


def report(scene_only=False):
    lines = geometry()
    if not scene_only:
        lines += artwork()
    lines += ['## 需要现场确认的部分', '',
              '1. [时新楼](时新楼方位复核.json)采用旧全景 43 与图书馆转角方向相符的西入口候选。校方报道有时新楼名称，所在楼体与楼高待核。[新 10 号公寓](../references/公寓依据.json)按方案面积、施工图斑和照片估计，照片中的红色高楼楼号不可辨，位置、朝向及竣工情况尚待确认。',
              '2. 部分楼翼、食堂编号、西门、背立面、亭子与檐下细节依据不同年份资料推估。校外街区和远景、绿植、车辆按展示需要布置，临时标识可能已变化。',
              '3. 高程以工程局部零面为基准，未作现场标高测量。未建立完整室内、管线和地下工程模型。本成果不适用于工程放样、施工、校界测量、通行安全或导航。', '',
              '地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL 1.0　｜　[照片与地图来源](../references/index.json)']
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--scene-only', action='store_true', help='在出图前生成模型部分的记录')
    args = parser.parse_args()
    path = R/'验收记录.md'
    path.write_text(report(args.scene_only), encoding='utf8')
    print('已写入', path.name, '模型部分' if args.scene_only else '含成图、复建与图册检查')
