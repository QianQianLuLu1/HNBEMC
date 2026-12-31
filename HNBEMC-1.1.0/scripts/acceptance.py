"""Generate the Chinese inspection note using the archived Blender and photo checks."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from project_version import PLATE_IDS, VERSION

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
    from verify_details import inspect_details
    trims={s:inspect_details(s,models[s],lambda k:(ROOT/k).read_bytes(),require)for s in ('detail','final')}
    pane=trims['final']['窗组']
    ac=trims['final']['外机']
    oldac=read('1.1.0_外机修改前')
    require(ac==trims['detail']['外机'],'两存档外机逐台记录')
    require(trims['detail']['窗组']['闭合窗组']==pane['闭合窗组'] and all(
            [row[2:] for row in v]==[row[2:] for row in trims['detail']['窗组']['逐组'][k]]
            for k,v in pane['逐组'].items()),'建筑与完整存档逐组窗尺寸和几何检查')
    globe=trims['final']['球罩']
    from patch_surfaces import checked as surface_check
    samples=read('取色区域与存档表面')
    surface_check(poses,samples,final['重开存档SHA256'])
    import check_wings
    for stage in models:
        data=check_wings.analyze(stage)
        check_wings.confirm(data)
        require(data==read('楼翼接缝复核_'+stage),stage+' 楼翼接缝复算')
    wing=read('楼翼接缝复核_final')
    from wing_sheet import sheet as wing_sheet,DEST as wing_path
    require(wing_path.read_bytes()==wing_sheet().encode(),'楼翼与支座对照图和邻面记录不符')
    wings,prior_wings=wing['当前'],wing['调整前']
    ends=wings['共墙端点']
    entries=read('几何记录/entry_fixtures')
    approach=read('路网与公共设施实模')['知新楼前坪']
    require(entries==final['入口与设施回读'] and approach['通过'] and
            approach['压楼_m2']==approach['压台阶_m2']==0 and approach['接沥青共边_m']>7,
            '知新楼实际承托与前坪接道')
    for stage,amount in [('detail',20),('final',24)]:
        items=models[stage]['入口与设施回读']
        shell=items['东门花池与踏步']
        stones=[v for rows in items['石球'].values()for v in rows]
        pads=stones+items['短栏支脚']+[shell['题名石']]
        if stage=='final':pads.append(items['致广楼导览台'])
        require(shell==entries['东门花池与踏步'] and shell['四色铺装']['最短三角高_mm']>=2.
                and len(stones)==amount and len(items['短栏支脚'])==4 and
                all(o['闭合'] and o['体积_m3']>0 for o in stones+[
                    shell,shell['题名石'],shell['四色铺装'],items['知新楼门廊台阶']]) and
                all(o['最大承托差_mm']<.02 and o['接触点数']>=5 for o in pads),
                stage+' 入口、花池与石球')
    hall=final['食堂西门廊']
    require(hall==models['detail']['食堂西门廊'] and hall['通过'] and
            len(hall['标记'])==6 and hall['标记至指定网格最大差_mm']<.1 and
            hall['柱脚采样数']==18 and hall['柱底至铺装最大差_mm']<.02 and
            len(hall['逐字'])==hall['标识字符']==30 and hall['竖牌字符']==14 and
            hall['字面外缘最小余量_mm']>5 and hall['竖牌字面射线数']>0 and
            not hall['受楼体遮挡射线数'],'两档食堂西门廊的柱底、标牌和门头')
    panel=read('致美楼排板复核')
    require(panel['存档SHA256']==final['重开存档SHA256'] and
        final['致美楼排板']==models['detail']['致美楼排板']==panel['重开存档'] and
        panel['重开存档']['UV最大断差_mm']<1. and len(panel['样线'])==12 and
        all(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v for k,v in panel['输入SHA256'].items()),'致美楼排板和近景读图')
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
    from sight_records import checked
    _,trace=checked()
    overlay = read('实拍叠图检查')
    pins=read('复测候选点与网格')
    require(pins['存档SHA256']==final['重开存档SHA256'] and
            pins['候选点数']==overlay['复测候选点定位']==len(pins['逐点'])==150 and
            pins['照片关联数']==overlay['复测与原片关联']==59 and
            overlay['候选点游标最大舍入差_m']<.0001 and
            sum(p['建议点'] for p in pins['逐点'])==48 and pins['另取位置数']==17 and pins['近邻1mm内']==150,
            '复测候选点三维定位')
    require(trace['存档SHA256']==final['重开存档SHA256'] and trace['原读数']['读数']==820
            and trace['补读']['读数']==121,'视线记录')
    require(overlay['通过'] and overlay['原透视方向']==perspective==len(poses)-1 and
            overlay['透视方向数']==perspective+len(final['同站补充方向']) and
            overlay['工程']==final['reopened'], '实拍叠图检查')
    geo = read('地理数据检查')
    mesh = read('实体尺寸复核')
    space = read('空间核验')
    vegetation = read('植被承托与净空')
    gis = read('地理图层复核')
    cross=gis['分层交叉检查']
    from verify_surfaces import check as check_surfaces,fascia
    bricks=fascia(read('全幅颜色复查')['西看台台口纹理'],
                  lambda p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest(),require)
    stand=mesh['西看台'];pitch=mesh['足球场'];tablet=mesh['北弯道题词碑']
    markings=read('西门场地实模复核')['路面标线与排水件']
    supports=read('沿路设施承托')
    require(markings['通过'] and supports['通过'],'路面附属或沿路设施支承')
    origin,service,desk=check_surfaces(lambda p:json.loads((ROOT/p).read_bytes()),require,
                                       lambda p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest())
    asphalt=origin['存档铺装顶面']
    foot=cross['设施']
    require(foot['数量']==gis['图层']['设施底座']['要素数'] and
            foot['互查对数']==foot['数量']*(foot['数量']-1)//2 and foot['最小间隔_m']>0 and
            len(foot['致美楼檐下序号'])==12 and not cross['分区交叠_m2'] and
            not cross['楼栋']['毫米网格交叠_m2'] and not cross['楼栋']['轮廓间交叠_m2'] and
            len(cross['具名道路']['分段'])==5 and not any(t['在沥青外_m'] for t in cross['具名道路']['分段']),
            '楼栋、设施和道路平面交界')
    uv = read('纹理面内变形')
    require(vegetation['存档SHA256']==gis['存档SHA256']==uv['存档SHA256']==final['重开存档SHA256'] and
            vegetation['通过'] and not vegetation['承托']['异常'] and
            vegetation['承托']['检查株数']==gis['图层']['乔灌木']['要素数']==sum(vegetation['种植组'].values()) and
            not vegetation['调整后']['硬质接触对'] and not uv['接缝']['保存后']['共边超1mm']
            and not uv['接缝']['未标记切口边数']
            and len(uv['细三角形'])==uv['统计']['欠宽2mm']==0,'植株、地理与 UV 检查')
    for filename,v in {**vegetation['来源SHA256'],**gis['输入SHA256']}.items():
        require(hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==v,filename+' 资料校验值')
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
    require(overlay['原点号数']==proj['特征点数']-proj['机位']['lake']['点数'] and overlay['补读数']==121 and
            overlay['游标定位点数']==overlay['原点号数']+overlay['补读数'] and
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
    require(all([r[k] for r in rows]==[r[k] for r in original_rows] for k in ('白模编号','要素ID')),'楼栋编号与对照版不符')
    changed=[r for r,a in zip(rows,original_rows,strict=True) if any(r[k]!=a[k] for k in ('质心X_米','质心Y_米'))]
    require(len(changed)==1 and changed[0]['要素ID']=='-10' and changed[0]['定位依据']=='2024 年批后总图' and
            float(changed[0]['主体参考高_米'])==read('规划总图配准')['公寓']['高度标注_m'],'仅新公寓质心应变化')
    require(all(read(k)['通过'] for k in ('东南场地实模净距','西门场地实模复核','东门场地实模复核')), '场地实模自检')
    referenced=sum(bool(r['图像参考']) for r in rows)
    require(referenced>=35 and all(r['待核项'] and r['图像依据范围'] for r in rows),'楼栋图像对应表不完整')
    pair=read('版本精度对比')
    curr=pair['全部']['等权方向']
    require(pair['两版']==['1.0.0',VERSION] and pair['存档SHA256'][1]==final['重开存档SHA256'],'相邻两版复核')
    ids = set()
    t = [f'# 东湖校区实景精修版 {VERSION} · 工程交付检查记录', '',
         '[离线对照](../成果对照.html)　·　[总平面](../renders/09_校园总平面.png)　·　[白模编号与楼栋复核](白模编号与楼栋复核.csv)　·　[工程说明](../README.md)', '',
         '本记录核验模型是否保留底图轮廓、能否复现选定照片中的可见位置，以及下载后所需的工程资源是否齐全。适用范围为室外场景展示。尚无独立测量检查点或统一竖向基准。此处为工程内检，不能替代测绘产品验收。参见[现场复核准备](测绘检查说明.md)。', '',
         f"**本次精修**以 1.0.0 为起点。60 个方向 820 点按方向等权的图像偏差由 {curr['前版‰']:.3f}‰ 降至 {curr['本版‰']:.3f}‰，下降 {curr['下降%']:.2f}%。[本次精修与精度复核](精修与精度复核.md)列出几何、纹理、增补、变化较大的点位和现场复测条件。[旧工程保留核查](1.0.0_保留核查.json)记录 481 个文件的比对。以下“对照版”均指 1.0.0 之前的早期 47 方向工程。", '',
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
                len(info['同站补充方向'])==17 and len(info['cameras'])==14+len(poses)+17 and info['实拍机位核验']['全部通过'] and
                info['实拍机位核验']['数量']==len(poses) and
                all(info['实拍机位核验'][f'全景{n}四面共点及正交核验']=='通过' for n in (30,45,46,50,52,53,55)), stage+' 镜头')
        seams=read('封口接合_'+stage)
        patches=read('共边拼合_'+stage)
        require(info['共边拼合复核']=={k:v for k,v in patches.items() if k!='做法'} and
                len(patches['屋盖'])==(0 if stage=='white' else 2) and
                all(not q['外露边'] and q['闭合件']==1 and q['闭合有向体积_m3']>0
                    for q in patches['屋盖'].values()),stage+' 共边拼合与屋盖回读')
        require(seams['阶段']==stage and sum(info['接合封口对数'].values())*2==seams['减少面'] and
                {r['网格']:r['焊合封口对'] for r in seams['明细']}==info['接合封口对数'] and
                len(info['分层壳体复核'])==(0 if stage=='white' else 3),stage+' 封口接合')
        shapes = info['逐栋核验']
        require(shapes['底图轮廓']==66 and shapes['批后图轮廓']==1 and shapes['核验数量']==67 and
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
          f"[Blender 实拍叠图检查](实拍叠图检查.json)中，{overlay['透视方向数']} 张透视参考图均可加载，含 17 张同站补充图。逐点检查 {overlay['游标定位点数']} 处 3D 游标位置，核对原片尺寸、不透明度、首尾切换和面板重复加载。切换机位及结束对照后，临时移动的游标恢复到原位置。已检查临时图片清除、原机位与原画幅恢复。", '',
          f"在[复测候选点与网格](复测候选点与网格.json)中，{pins['候选点数']} 个模型候选点均可在 Blender 定位，{pins['照片关联数']} 处关联到同一构件的照片标记，其中 {pins['另取位置数']} 处改按实体边缘、台面或延长线取点。{pins['近邻1mm内']} 个位置在网格面 1 mm 内。近邻查询不确认地物身份，不能推算现场误差。", '',
          '## 平面与场地', '',
          '67 项包含 66 个地图建筑要素与 1 个依据[批后总图](规划依据与场地复核.md)重建的公寓轮廓。同栋楼的分翼可能单列。致美楼按屋盖投影核对，致广楼按五层上沿连续外墙核对，局部外廊或台基的取线基准见逐栋表。', '',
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
          f"- [王首道题词碑](../成果对照.html#revision/motto/all/photo)的屋盖检查为一个闭合件，{tablet['屋盖面数']:,} 面。三级台阶及墙芯、瓦作屋盖和 {tablet['过沟石板数']} 块过沟板分别检查，未发现非邻接面相交。{tablet['承托采样数']} 处采样与承托面最大差为 {tablet['承托高差最大值_mm']:.6f} mm。",
          f"- [西看台](场地详图/Q_西看台与田径场.png)的台基、两梯与八段座席均有地面截面。与铺装在毫米网格下无面积交叠。{stand['膜下构造']['连续管肋与拉索']} 根连续管肋与拉索未见穿膜。台口灰砖的四处主峰周期与原图平均相差 {bricks['本版']['四处主峰周期平均绝对差_px']:.3f} px，仅作[纹理对照](全幅颜色复查.json)。",
          f"- [足球场](../成果对照.html#revision/track/all/photo)标线与草面共用一个闭合壳体。{pitch['实模顶面']['三角数']:,} 个顶面三角形的最短高为 {pitch['实模顶面']['最短高_mm']:.3f} mm。核对 {len(pitch['球网'])} 面球网的 {sum(g['交叉点']for g in pitch['球网']):,} 处绳线共点。场线、球门和设备以影像估计，未经体育场地认证。",
          "- 北弯道覆土、落叶与草叶顶点在跑道外侧。按足球场白线内的平面范围检查其他网格，排除足球场自身的标线与球门，模型 Z 高于 0.104 米草面的其他网格顶点数为 0。检查不含手工隐藏的物件，不保证每个面均无穿插。",
          f"- [空间核验](空间核验.json)覆盖 {space['数量']['COL_植被_乔木']:,} 株乔木、{space['数量']['COL_植被_灌木']:,} 株灌木及滨水和外围配景，所查种植原点未发现冲突。东广场 {space['东广场树池']} 个树池均对位。两组植株含校界内外。", 
          f"- [逐株承托与净空](植被承托与净空.json)按 {vegetation['调整后']['障碍对象']} 个受检障碍网格筛查三角片接触，涉及硬质的有 {vegetation['调整后']['硬质接触对']} 对。保留种植土、枝托和绿篱接触。未检查人员净空、完全包含、树冠互搭或任意两物体的相交。详见[逐株定位](植株位置与承托.csv)与[地理图层](地理图层复核.json)。",
          f"- [网格接合](封口接合_final.json)已与存档中的 {len(final['接合封口对数'])} 条网格记录核实。另核查三处分层壳体、[纹理面内变形和接缝](纹理面内变形.json)及切口标记。",
          f"- [共边拼合](共边拼合_final.json)复核了 {final['共边拼合复核']['反向共边']:,} 条共用边。食堂和致美楼的屋盖各闭合为一件，三角片有向体积为正。",
          f"- [窗组与曲面](窗组与曲面复核_final.json)中 {pane['闭合窗组']:,} 组通用窗各有一个闭合壳体，内含 {pane['带百叶']} 组百叶与 {pane['带开启扇']} 组开启扇。改前每组只查六件，计 {pane['对应改前六件间穿入对数']:,} 对盒体互穿。本版检查连续壳体，共发现 {pane['内部非邻面相交三角对']} 对无共同顶点的自交三角面。窗组基准中心变化最大 {pane['基准中心最大差_mm']:.4f} 毫米，宽高变化最大 {pane['宽高最大差_mm']:.4f} 毫米。",
          f"- {ac['楼栋对象']} 个楼体的 {ac['台数']} 台通用空调外机共用一个 {ac['独立面']} 面网格。[拆分前](1.1.0_外机修改前.json)进入机柜的本楼三角面涉及 {oldac['箱体内有主体三角面的台数']} 台，拆分和定位后为 {ac['箱体内有主体三角面的台数']} 台。按整机包围盒复查仍为 {ac['整机包围盒内有主体三角面的台数']} 台。检查范围限于对应楼体与外机实例。{ac['柜心位移超1m']} 台柜心移动超过 1 米，最大 {ac['柜心位移最大_m']:.3f} 米。安装位置、设备规格和支承条件须现场核查。",
          f"- {globe['灯杆']} 组环灯共 {globe['球罩']} 个球罩，支承平面至理想球面的最大内缩上界 {globe['弦面内缩上界_mm']:.4f} 毫米。同一检查表记录了两类香樟的 151 个实例，树冠、单叶、间距与照片光照按资料估算。",
          f"- [楼翼接缝](楼翼接缝复核_final.json)按 {wings['主体数']} 个主体网格检查了 {wings['主体配对']:,} 对组合。对 {wings['包围盒邻接']} 对邻近主体进行三角面检查。以本版[内部存档](1.1.0_楼翼修改前.json)为起点，有横穿候选的主体从 {prior_wings['横穿涉及主体对']} 对降至 {wings['横穿涉及主体对']} 对，同向近共面重叠候选从 {prior_wings['同向近共面涉及主体对']} 对降至 {wings['同向近共面涉及主体对']} 对。共墙保留反向贴合。未检完全包含和同一对象内全部构件。",
          f"- 校核 {ends['反向共边段数']} 段共墙，长 {ends['共边总长_m']:.3f} 米。按主体对计 {ends['端点按主体对去重']} 组端点，回读坐标不一致从 {prior_wings['共墙端点']['坐标不一致']} 组降至 {ends['坐标不一致']} 组。共检查 {wings['闭合四坡顶']} 个闭合四坡屋顶，[立达楼以北连窗楼体](楼翼与支座修正对照.svg)的两处顶棚支座在低翼屋面内。支座与屋面泛水按模型和照片推估。",
          f"- [取色框与表面](取色区域与存档表面.json)从存档相机检查 {samples['区域数']} 个矩形内的 {samples['射线数']:,} 个格心。可在[图册](../成果对照.html#revision/library_west/c1/photo)定位第一处网格交点。检查不改变取色范围，也不代表渲染时的透光与反射。",
          f"- [入口与设施回读](几何记录/entry_fixtures.json)检查了东门题名石、花池、四色铺装、知新楼台阶和完整场景的 {len(stones)} 个石球。前坪与楼体及台阶交叠为零，石球底座、导览台和短栏支脚均有铺面支承。", '',
          f"- [阳光服务大厅](check_final.json)的门额按 {desk['红色饰面采样数']} 个点核对红色饰面，{desk['门额字面射线数']:,} 条射线未见楼体挡字。复核 {desk['汀步块数']} 块汀步的 {desk['汀步支承采样数']} 个板底角点，支承最大差 {desk['板底与草面最大差_mm']:.6f} mm。八个树池中心至树根最大差 {desk['树池最大轴差_mm']:.5f} mm，均为存档内部尺寸。",
          f"- [铺装交界](地理图层复核.json)含 {origin['跨区共有平面点']:,} 个跨区共有平面点，重开后最大差 {origin['存档共有点最大差_mm']:.6f} mm。用独立计算复查 {asphalt['三角数']:,} 个铺装顶面，最短高 {asphalt['最短高_mm']:.4f} mm，最长边与对应高的比值最大为 {asphalt['最大长高比']:.2f}。大厅草坪与七组铺装顶面交叠为零。",
          f"- [路面修正对照](路面修正对照.svg)按 1.1.0 内部修正前后存档绘制。主区与远景分界线处的 {markings['两区接缝']['道路接点数']} 个路轴接点连续。{len(markings['逐组'])} 组受检标线投影重复覆盖 {markings['整组重复覆盖_m2']:.4f} m²。{markings['底面数']} 件路面部件与所查标线的[最短净距](../成果对照.html#layers/u15)为 {markings['最小标线净距_m']:.6f} m，部件间最小间隔 {markings['部件间最小净距_m']:.6f} m。",
          f"- [沿路设施](沿路设施承托.json)共 {supports['实模对象']} 件、{supports['独立网格']} 套共享网格。按底面投影检查 {supports['实模支脚数']} 个支脚和 {supports['树池数']} 个树池，未承托面积 {supports['支脚与树池无承托面积_m2']:.6f} m²，所查其他表面上穿面积 {supports['支脚与树池上穿面积_m2']:.6f} m²。均为模型内检。",
          f"- [食堂西门廊](check_final.json)的两根柱脚共查 {hall['柱脚采样数']} 处支承。重开两份带门廊的存档，复核 {hall['标识字符']} 个字和 6 个标记。竖牌字面的 {hall['竖牌字面射线数']:,} 条射线均未受食堂主体网格遮挡。", '',
          '## 历史对照与本版照片复投', '',
          '> 下列降幅包含 1.0.0 以前的改动。对照版仅有 47 个方向。相邻两版的变化参见[本次精修](精修与精度复核.md)。', '',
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
          f"[存档视线](1.1.0_特征视线.json)将 {trace['原读数']['读数']} 处原读数和 {trace['补读']['读数']} 处补读分别回查，记录相机中心、网格面、沿线首个交点与近邻距离。[六处备选部位](精修与精度复核.md)单列，用于查阅点位定义，未替换正式读数。", '',
          '### 几处调整的判据', '',
          f"- [东门校名题字](东门校名题字复核.json)在机位固定的条件下按 12 个字的笔画重心整体缩放、平移。初次排布与校正后平均像面差分别为 {legend['初次放置均差_px']:.2f} 和 {legend['校正后均差_px']:.2f} px。题字宽度约 {legend['整体宽度_m']:.2f} 米。",
          f"- [田径场](田径场航拍复核.json)采用 {track['对照点数']} 个球场标线等特征校正机位，同图平均差由 {track['调整机位前平均像面偏差_px']:.2f} 降到 {track['平均像面偏差_px']:.2f} px。上表还纳入 3 处起跳板读数。此片的 GPS 标记为无效。",
          f"- [五向航拍](五向航拍与南弯道复核.json)保持各方向共点、正交。与最初的水平机位相比，32 个点的平均差由 {a['全部32点']:.2f} 降到 {b['全部32点']:.2f} px。仅用场线解时为 {aerial['场线解平均偏差_px']['全部32点']:.2f} px。单看篮球场的 11 个中圈，平均差由 {a['11个中圈']:.2f} 增至 {b['11个中圈']:.2f} px。这是同时兼顾足球场南北半场后的结果。",
          f"- [致美楼北入口](致美楼照片拟合.json)以三根可见石柱比较同一跨度下的排布。四柱方案平均差 {pillars['4']:.2f} px，七柱方案 {pillars['7']:.2f} px。采用四柱三开间，西端柱仍为推定。",
          f"- [致美楼西北角](../成果对照.html#photos/gym)按近照前四对白线交点估计两行平行线和统一节距，八点平均像面差 {fitted['白线八点平均差_px']:.2f} px。向东外推一格，与近端断口的两处收头相差 {gaps[0]:.2f} 和 {gaps[1]:.2f} px。这两处用于局部核对，未计入 820 处读数。旧全景 30 可辨北门首字为繁体“體”，近照中绿岛旁的沥青和标线优先于旧全景中的水泥面。",
          f"- [立达楼红色书页](立达楼书页与题刻复核.json)按四角和书脊两端校正，六点平均差 {book['平均像面偏差_px']:.2f} px。按照片中可辨的 {book['金色轮廓片数']} 处金色轮廓制作浮雕。部分细小笔画因原图分辨率而相连。",
          f"- [阳光服务大厅](服务大厅与汀步复核.json)的 {walk['对照点数']} 个特征校正后平均差为 {walk['平均像面偏差_px']:.2f} px。近处八块石板依据两侧边缘回投，本版再参考反向全景调整 12 处中心。其余遮挡段按步距推估，板数和序号待核。",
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
    require(len(im['场地详图'])==len(PLATE_IDS) and len(im['复核图纸'])==3,'场地详图或复核图纸')
    require(len(tests)==3 and max(max(v) for v in tests.values())<2, '复建抽查')
    layers=read('分层地图检查')
    import grade_sections as gs
    _,transects,cad=gs.make(lambda name:json.loads((ROOT/name).read_bytes()))
    require(all((ROOT/k).read_bytes()==blob for k,blob in gs.files(transects,cad).items()) and
            layers['断面数']==len(transects['断面表'])==13 and
            layers['断面顶面数']==transects['CAD顶面数']==39499 and
            set(layers['各断面平距及高度最大差_m'])=={q['id']for q in transects['断面表']} and
            max(layers['自选断面最大差_m'],*layers['各断面平距及高度最大差_m'].values())<1.e-6,
            '地形与铺装三角形和断面')
    import multiview
    both=multiview.make(lambda path:json.loads((ROOT/path).read_bytes()))
    require(both['全部组合数']==layers['双向视线组合数']==124 and both['多方向同坐标']==94 and
            all((ROOT/k).read_bytes()==content for k,content in multiview.serialize(both).items()),
            '多方向照片的原片射线交会复核')
    require(layers['版本']==VERSION and not layers['外部请求'] and not layers['页面或读取错误'] and
            len(layers['视口'])>=11 and layers['视线点号']==941 and layers['筛选结果']['chosen']==48 and
            len(layers['图层'])==10 and layers['要素数']==sum(layers['图层'].values()) and
            abs(layers['测距']['平面读数_m']-50.60)<.00001 and layers['双指实测比例']>2 and
            layers['分层地图SHA256']==hashlib.sha256((ROOT/'assets/map-data.js').read_bytes()).hexdigest() and
            all(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v for k,v in layers['程序SHA256'].items()),'分层地图复核')
    field=read('场地图册检查')
    suggested=read('复测布点建议')['图内位置']
    require(field['版本']==VERSION and not field['页面或读取错误'] and not field['外部请求'] and
            len(field['视口'])>=11 and set(field['详图与缩略图'])==set(PLATE_IDS) and
            set(field['图纸'])=={Path(n).stem for n in im['复核图纸']} and
            field['点击点号']==list(reversed(field['下拉选点']))==list(suggested) and
            len(suggested)==48 and read('复测准备')['候选点数']==150,'场地复核与图纸定位')
    repeat=read('独立复建对照')
    require(repeat['地形与铺装断面SHA256']=={k:hashlib.sha256((ROOT/k).read_bytes()).hexdigest()
            for k in gs.FILES},'复建后地形断面与交换文件')
    require(repeat['照片视线交会SHA256']=={ext:hashlib.sha256((R/('照片视线交会.'+ext)).read_bytes()).hexdigest()
            for ext in ('csv','json')},'复建后的照片视线交会复核')
    def all_files(folder):
        return {p.relative_to(ROOT).as_posix() for p in folder.iterdir() if p.is_file()}
    require(repeat['版本']==VERSION and repeat['分层地图SHA256']==layers['分层地图SHA256'] and set(repeat['数据逐字节一致'])==all_files(ROOT/'data') and
            set(repeat['几何记录逐字节一致'])==all_files(R/'几何记录') and
            set(repeat['GIS逐字节一致'])==all_files(R/'GIS') and repeat['封口、植被和地理图层一致'] and repeat['视线与叠图一致'] and
            repeat['拓扑、纹理变形与实体尺寸一致'] and len(repeat['存档'])==3 and repeat['候选点与网格一致'] and repeat['取色区首交面一致'] and
            all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==v for name,v in repeat['复建输入文件一致'].items()) and
            len(repeat['复测位置与图纸逐字节一致'])==11 and
            all(hashlib.sha256((R/name).read_bytes()).hexdigest()==v for name,v in repeat['复测位置与图纸逐字节一致'].items()) and
            set(tests)=={Path(n).name for n in repeat['抽查']} and all(
            max(abs(x-y) for x,y in zip(tests[Path(n).name],row['RGB平均绝对差'],strict=True))<.000006
            for n,row in repeat['抽查'].items()),'独立目录复建核验')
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
    require(c['Blender面板点号']==read('实拍叠图检查')['原点号数'] and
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
    rev=read('本次对照检查')
    require(rev['版本']==VERSION and not rev['页面或读取错误'] and not rev['外部请求'] and len(rev['视口'])>=8 and
            [rev['实测'][k] for k in ['方向','特征点','补读','取色框','退步直达','原片']]==
            [90,820,121,56,len(read('版本精度对比')['偏差增大']),77] and
            rev['实测']['色格逐图定位']==77 and rev['实测']['整图色格']==30800 and
            rev['实测']['色格局部图']==231 and
            rev['实测']['色差增幅定位']==len(read('全幅颜色复查')['整图格均色差增加方向']) and
            rev['实测']['视线']==layers['视线点号'] and rev['实测']['部位对读']==6, '本次精修图册复核')
    lines = ['## 成图与复建', '',
             f"[整幅色差](../成果对照.html#revision/stand_front/cells/photo)核对 {rev['实测']['整图色格']:,} 格的显示色，逐图选取一格，从浏览器反算回原图矩形边界，检查 {rev['实测']['色格局部图']} 张局部对照的取景范围、{rev['实测']['色差增幅定位']} 个色差增加方向的直达链接，另测极值选择、方向键和书签重载。色格按原图位置比较，受光照、遮挡和机位变化影响。", '',
             f"[本次对照检查](本次对照检查.json)逐一载入 90 组对照、77 幅原片，在 {len(rev['视口'])} 种窗口尺寸测试。对 820 个既有点与 121 个补读点、56 个取色框按显示坐标回算，另检查 {rev['实测']['退步直达']} 条偏差增加链接。[图像索引](版本对照图校验.json)保存 257 张图片的 SHA-256。", '',
             f"[成图检查](成图检查.json)已解码 {len(art)} 张 3840 × 2160 透视图、两幅 4320 × 2520 图纸、13 张展示预览及 {len(im['实拍机位预览'])} 张与参考照片同尺寸的渲染图，并检查两份 SVG 的画幅及内容。", '',
             f"在最终[东门同幅渲染](实拍复核/REF_gate_east.png)中使用与[原片](../references/campus_photos/gate_east.jpg)相同的红色筛选条件，12 个可见字形重心平均相差 {lettering['平均偏差_px']:.2f} px，最大相差 {lettering['最大偏差_px']:.2f} px。此项包括光照、阴影和抗锯齿的影响。", '',
             '将 13 张正式透视图与 13 张预览缩放至 240 × 135 后逐一交叉比较，按 RGB 平均绝对差寻找最接近的预览，13 张均与同名机位匹配。此项用于排查机位混用或文件错名。', '',
             f"[场地图册检查](场地图册检查.json)覆盖 [{len(PLATE_IDS)} 张场地详图](../成果对照.html#precinct)、[规划对照](../成果对照.html#survey/plan)、[地表采样](../成果对照.html#survey/surface)和[复测布点](../成果对照.html#survey/field/D127)。在 {len(field['视口'])} 种窗口尺寸下检查显示边界、缩放及点选，逐一核对 48 个建议点的光标和坐标，测试 {len(field['不同关联目标'])} 处关联目标。", '',
             f"[双向视线检查](照片视线交会.json)中，离线浏览器逐组加载 {both['全部组合数']} 对照片，按图像显示范围复核图上圆圈与十字位置。{both['多方向同坐标']} 处共享坐标中，{both['能对读的位置数']} 处至少有一组达到内检选用的夹角，另有 {both['多方向同坐标']-both['能对读的位置数']} 处夹角偏小。交会结果不参与模型调整或现场精度评定。[打开示例](../成果对照.html#layers/cross/C024/2)", '',
             f"[地形与铺装 DXF](地形与铺装_工程坐标.dxf)包含 {transects['CAD顶面数']:,} 个三角面。对 {layers['断面数']} 条[预设断面](地形与铺装断面.csv)和 1 条自选断面，在浏览器中逐段导出，比较分区、起点距、终点距及两端相对高度，最大数值差小于 0.000001 m。仅比较两种计算方法。[图表与读数](../成果对照.html#layers/section/G08)", '',
             f"[分层地图](../成果对照.html#layers)包含九个 GIS 图层和复测候选点，共 {layers['要素数']:,} 个可查要素。[地图检查](分层地图检查.json)核对 {layers['平面坐标对数']:,} 对坐标，在 {len(layers['视口'])} 个视口尺寸测试显示范围。逐类点选，检查内院空洞、植株筛选、同处候选、鼠标和双指缩放。吸附到[新公寓南边](../成果对照.html#layers/b67)两个端点后，平面测距为 {layers['测距']['平面读数_m']:.2f} m，符合模型输入。逐点标注 {rev['实测']['视线']} 个照片视线，图上往返抽查 {len(layers['平面视线与照片往返'])} 组。", '',
             f"[独立目录复建](独立复建对照.json)使用相同输入重建三份工程，{len(repeat['数据逐字节一致'])} 份数据、{len(repeat['几何记录逐字节一致'])} 份几何记录、{len(repeat['GIS逐字节一致'])} 个 GIS 图层、三阶段封口与共边记录、植株表、矢量总图和 {len(repeat['复测位置与图纸逐字节一致'])} 份复测文件及图纸逐字节一致。排除存档摘要与字节数后，三份存档回读记录均一致，逐点视线和面板叠放结果也一致。对比两次构建的 960 × 540 预览，逐像素取绝对差再按通道平均，数值范围 0 至 255。三幅图的单通道最大绝对差为 {max(max(v['RGB最大绝对差']) for v in repeat['抽查'].values())}。此项检验复建稳定性。", '',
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
              '1. [时新楼](时新楼方位复核.json)采用旧全景 43 与图书馆转角方向相符的西入口候选。校方报道有时新楼名称，所在楼体与楼高待核。[新 10 号公寓](../references/公寓依据.json)保留历史方案记录，本版主楼按[批后总图](规划依据与场地复核.md)采用十层、39.2 m 及十角轮廓，红色高楼楼号、竣工外观与使用状态仍需核对。',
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
