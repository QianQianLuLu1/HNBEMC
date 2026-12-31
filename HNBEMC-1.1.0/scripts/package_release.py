"""Build or verify the portable campus project. Uses only the Python standard library."""
import argparse
import csv
import io
import hashlib
import json
import math
import os
import posixpath
import re
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from project_version import PLATE_IDS, BLENDS, NAME, VERSION

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT.parent/'dist'/(NAME+'.zip')
CHECKSUM = ZIP.with_suffix('.zip.sha256')
MANIFEST = '文件校验.sha256'
# Only --zip-check may read the layout of the original public download.
LEGACY_ROOT = '东湖校区_实景精修版_V3'


def fail_unless(condition, why):
    if not condition:
        raise ValueError(why)


def sha(file):
    with file.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def files():
    # Generated diagnostics, caches, downloads, old experiments and logs stay out.
    result = {'LICENSE','assets/layers.js','assets/layers.css','assets/map-data.js','assets/site.css','assets/site.js','reports/设计标高_工程平面.dxf',
              'reports/场地图册检查.json','reports/独立复建对照.json','reports/规划依据与场地复核.md',
              'assets/revision.css','assets/revision.js','assets/v100/机位.json',
              'reports/补充视角/机位.json','reports/1.0.0_文件基线.sha256','reports/精修与精度复核.md',
              'README.md','requirements.txt','成果对照.html','assets/atlas.css','assets/实拍叠图示例.png',
              'assets/atlas.js','assets/panorama.js','assets/trio.js','assets/atlas-data.js','reports/验收记录.md','reports/实景精度对比.md','reports/白模编号对照.png'}
    result.add('reports/地形与铺装_工程坐标.dxf')
    result.update(('本轮工作总结.md','后续开发规划.md'))
    result.add('assets/sections.js')
    result.update(f'reports/几何记录/wings_{k}.json' for k in ('white','detail','final'))
    result.update('blender/'+f for f in BLENDS)
    result.update('reports/几何记录/'+f+'.json' for f in
                  ('caps_detail','caps_final','caps_white','cars','placements','tree_plan','site_audit','east_audit','gate_audit','west_audit','paved','entry_fixtures'))
    result.update({'references/index.json','references/公寓依据.json','references/近期外景.json'})
    result.update(json.loads((ROOT/'references/index.json').read_text('utf8')))
    for pattern in ('scripts/*.py','data/*.json','data/*.csv','data/*.geojson',
                    'assets/v100/*.png','assets/v100/full/*.png','reports/补充视角/*.png','reports/场地详图/*.png',
                    'reports/白模预览/*.png','reports/建筑预览/*.png','reports/*.geojson','reports/*.md','assets/views/*.webp','assets/baseline/*.png',
                    'renders/*.png','renders/09_校园总平面.svg','reports/*.json','reports/*.csv','reports/GIS/*.geojson',
                    'reports/*.svg','reports/最终预览/*.png','reports/实拍复核/*.png','reports/复建抽查/*.png'):
        result.update(p.relative_to(ROOT).as_posix() for p in ROOT.glob(pattern) if p.is_file())
    for rel in result:
        p = ROOT/rel
        fail_unless(p.resolve().is_relative_to(ROOT) and p.is_file() and p.stat().st_size>0, rel)
    return sorted(result)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        for k,v in attrs:
            if k in ('href','src') and v and not v.startswith('#'):
                self.paths.add(v)


def check_revision(page, items, read, use):
    """Recheck media, reference provenance and bookmarks using only the archive."""
    get=lambda n:json.loads(read(n))
    from sight_records import checked,compact
    _,trace=checked(read)
    segments={(r['机位'],r['点号']):compact(r) for r in trace['明细']}
    revision=page['revision']
    rows={r['id']:r for r in revision['rows']}
    ledger=get('reports/版本对照图校验.json')
    metrics=get('reports/版本精度对比.json')
    verify=get('reports/本次对照检查.json')
    now='blender/'+BLENDS[-1]
    old='blender/HNBEMC-1.0.0.blend'
    previous='reports/1.0.0_文件基线.sha256'
    index=parse(read(previous))
    keep=get('reports/1.0.0_保留核查.json')
    fail_unless(len(index)==keep['旧工程文件数']==keep['与清单一致数']==481 and
        keep['旧清单SHA256']==items[previous] and keep['旧完整工程SHA256']==index[old] and
        len(keep['新文件至旧文件'])==188 and
        all(items[k]==index[v] for k,v in keep['新文件至旧文件'].items()), '前版副本与原始清单不符')
    fail_unless(revision['pair']==metrics['两版']==['1.0.0',VERSION] and
        metrics['存档SHA256']==[index[old],items[now]] and
        [get(f'reports/{v}_拓扑与贴图.json')['文件SHA256'] for v in metrics['两版']]==metrics['存档SHA256'],
        '相邻两版与复核报告不对应')
    fail_unless(len(rows)==len(revision['rows'])==90 and sum(bool(r['photo']) for r in rows.values())==77 and
        sum(bool(r.get('station')) for r in rows.values())==17 and
        verify['版本']==VERSION and not verify['页面或读取错误'] and not verify['外部请求'],'本次对照覆盖不足')
    proof={r[p]:items[r[p]] for r in rows.values() for p in ('new','old','photo') if r[p]}
    fail_unless(proof==ledger['SHA256'] and len(proof)==ledger['总数']==257,'版本对照文件或哈希不符')
    use.update(proof)
    from verify_surfaces import compare_grids
    frames=get('reports/全幅颜色复查.json')
    records=list(csv.DictReader(io.StringIO(read('reports/全幅颜色逐图.csv').lstrip('\ufeff'))))
    number=compare_grids(frames,rows,records,proof,fail_unless)
    fail_unless(all(rows[k]['grid']=={s:g[s] for s in ('x','y','a','b')}
                    for k,g in frames['逐格数据'].items()) and
                number==verify['实测']['整图色格']==30800 and verify['实测']['色格逐图定位']==77 and
                revision['whole']==frames['分组']['全部']['整图格均色差'] and
                verify['实测']['色格局部图']==231 and
                verify['实测']['色差增幅定位']==len(frames['整图格均色差增加方向']),
                '色格记录与图册不符')
    fails=set()
    photos={p['id']:p for p in page['photos']}
    for row in rows.values():
        key=row['id']
        ids=[p['id']for p in row['points']+row['areas']]
        fail_unless(len(set(ids))==len(ids),'同一方向点号重复 '+key)
        if row.get('station'):
            fail_unless(row['station'] in photos and row['px']==[800,800] and
                row['photo']==f'references/panoramas/{key}.jpg',key)
        elif row['photo']:
            info=photos[key]
            fail_unless(row['photo']==info['photo'] and row['new']==info['preview'] and row['px']==info['px'] and
                items[row['old']]==index[row['new']],key)
            pts=[p for p in row['points'] if p['id'].startswith('p')]
            fail_unless(len(pts)==len(info['points']),key)
            for i,(p,base) in enumerate(zip(pts,info['points']),1):
                fail_unless(p['id']==f'p{i}' and p['name']==base['name'] and p['source']==base['measured'] and
                    p['new']==base['projected'] and p['xyz']==[round(x,6) for x in base['xyz']] and p['use']==base['role'], (key,i))
                if (p['b']-p['a'])*1000000>sum(x*x for x in row['px'])**.5:fails.add((key,i))
        else:
            fail_unless(row['peer'] in photos and row['px']==[3840,2160] and
                items[row['old']]==index[row['new']],key)
    fail_unless(fails=={(q['机位'],q['点号']) for q in metrics['偏差增大']} and
        len(fails)==verify['实测']['退步直达'],'偏差增加的链接不符')
    for kind,total,ui in [('p',820,'特征点'),('s',121,'补读'),('c',56,'取色框')]:
        count=sum(q['id'].startswith(kind)for r in rows.values() for q in r['points']+r['areas'])
        fail_unless(count==total==verify['实测'][ui],ui)
    from patch_surfaces import checked as check_surface
    raw=get('reports/取色区域与存档表面.json')
    probes=check_surface(get('data/photo_poses.json'),raw,items[now])
    fail_unless(probes=={(k,q['id']):q['surface'] for k,r in rows.items() for q in r['areas']} and
                raw['射线数']==verify['实测']['取色区表面格心']==2744,'取色区的表面与存档不匹配')
    use.add('reports/取色区域与存档表面.json')
    fail_unless(all(rows[r['机位']]['origin']==r['机位原点_m'] for r in trace['明细']),'平面视线机位')
    fail_unless(segments=={(k,q['id']):q['trace']for k,row in rows.items() for q in row['points']} and
                len(segments)==verify['实测']['视线']==941 and verify['实测']['部位对读']==6,'视线与图册记录不符')
    survey=get('reports/现场复测位置.geojson')
    fail_unless(len(survey['features'])==get('reports/复测准备.json')['候选点数']==150 and
        len({q['id'] for q in survey['features']})==150,'现场复测候选点数量不符')
    for item in survey['features']:
        path=item['properties']['对照索引']
        if path.startswith('#revision/'):
            _,key,point,_=path.split('/')
            fail_unless(any(v['id']==point for v in rows[key]['points']),path)
        else:use.add(posixpath.normpath('reports/'+path))
    check_site(page,items,read,use,survey,trace['明细'])
    check_map(items,read,use,survey,rows)
    return rows


def check_map(items,read,use,survey,revision):
    source='assets/map-data.js'
    pack=json.loads(read(source).strip().removeprefix('window.CAMPUS_MAP=').removesuffix(';'))
    layers=pack['map']
    check=json.loads(read('reports/分层地图检查.json'))
    geo=json.loads(read('reports/地理图层复核.json'))
    repeat=json.loads(read('reports/独立复建对照.json'))
    import multiview
    import grade_sections as gs
    sheets,report,cad=gs.make(lambda name:json.loads(read(name)))
    fail_unless(pack['sections']==gs.atlas(sheets,report) and check['断面数']==len(report['断面表'])==13 and
                check['断面顶面数']==report['CAD顶面数']==39499,'地形与铺装断面')
    for path,blob in gs.files(report,cad).items():
        fail_unless(items[path]==hashlib.sha256(blob).hexdigest(),'地形断面交换文件 '+path)
    pairs=multiview.make(lambda name:json.loads(read(name)))
    fail_unless(pack['cross']==pairs['逐处'] and pairs['全部组合数']==check['双向视线组合数']==124 and
                pairs['多方向同坐标']==94 and pairs['能对读的位置数']==66,'多方向照片交会汇总')
    for path,blob in multiview.serialize(pairs).items():
        fail_unless(items[path]==hashlib.sha256(blob).hexdigest(),'未通过交会复算 '+path)
    for q in pairs['逐处']:
        for row in q['读数']:
            mark=next(p for p in revision[row['机位']]['points'] if p['id']==row['点号'])
            fail_unless(mark['source']==row['照片_px'] and math.dist(mark['xyz'],q['工程坐标_m'])<.00001,
                        q['号']+' 交会点号或位置')
    fail_unless(pack['version']==check['版本']==VERSION and list(layers)==list('abprfthmud') and
        items[source]==repeat['分层地图SHA256']==check['分层地图SHA256'] and
        all(items[k]==v for k,v in check['程序SHA256'].items()) and
        not check['外部请求'] and not check['页面或读取错误'] and len(check['视口'])>=11 and
        check['视线点号']==sum(len(r['points']) for r in revision.values())==941,'分层图版本或检查结果不符')
    all_ids=set()
    chosen={p['id'] for p in survey['features'] if p['id'] in
            json.loads(read('reports/复测布点建议.json'))['图内位置']}
    for key,layer in layers.items():
        path=layer['file']
        use.add(path)
        raw=json.loads(read(path))['features']
        expected='reports/现场复测位置.geojson' if key=='d' else geo['图层'][layer['title']]['文件']
        fail_unless(path==expected and items[path]==layer['sha256'] and
                    len(layer['rows'])==len(raw)==check['图层'][layer['title']],path)
        for feat,record in zip(layer['rows'],raw,strict=True):
            n=record['id']
            tag='b'+record['properties']['编号'] if key=='b' else (n if key=='d' else key+str(n))
            fail_unless(feat['id']==tag and tag not in all_ids and n==feat['n'] and feat['p']==record['properties'],tag)
            if key=='d':
                ref=feat['p']['对照索引']
                fail_unless(feat['chosen']==(tag in chosen) and
                    feat['ref']==(ref if ref.startswith('#') else posixpath.normpath('reports/'+ref)),tag+' 链接')
            all_ids.add(tag)
    fail_unless(len(all_ids)==check['要素数'] and len(chosen)==48 and
                sum(row['p']['本轮平移_m']>.001 for row in layers['t']['rows'])==pack['moved'],'分层图要素')


def check_site_fragment(page,fragment):
    group,_,ref=fragment.partition('/')
    if group=='precinct':
        fail_unless(ref in {r['id'] for r in page['site']['plates']},fragment)
    else:
        fail_unless(group=='survey' and (ref in ('plan','surface','field') or
            ref in {'field/'+r['id'] for r in page['site']['points']}),fragment)


def check_photo_pin(pin, source, display):
    # The scene retains the original coordinate. Only atlas coordinates and
    # candidate offsets are rounded to six decimal places in the export.
    fail_unless(len(source)==3 and pin['照片标记_m']==source and
                display==[round(x,6) for x in source] and
                pin['候选减照片标记_m']==[round(a-b,6) for a,b in zip(pin['工程坐标_m'],source,strict=True)],
                pin['点位ID']+' 照片与模型位置不符')


def check_site(page,items,read,use,survey,trace):
    get=lambda name:json.loads(read('reports/'+name+'.json'))
    site=page['site']
    check=get('场地图册检查')
    plates=site['plates']
    records={f['id']:f['properties'] for f in survey['features']}
    def sheet(name):
        return list(csv.DictReader(io.StringIO(read('reports/'+name+'.csv').lstrip('\ufeff'))))
    all_rows=sheet('现场复测清单')
    chosen=sheet('复测建议点')
    locations=get('复测布点建议')['图内位置']
    ids=[p['id'] for p in site['points']]
    fail_unless(check['版本']==VERSION and not check['外部请求'] and not check['页面或读取错误'] and
        len(check['视口'])>=11 and [r['id'] for r in plates]==list(PLATE_IDS)==list(check['详图与缩略图']) and
        len(check['图纸'])==3,'详图或复核图纸测试缺漏')
    fail_unless(len(ids)==len(set(ids))==48 and ids==list(locations)==[v['点位ID'] for v in chosen]
        ==check['点击点号']==list(reversed(check['下拉选点'])) and sum(r['mode']=='平面及高程' for r in site['points'])==34 and
        len(all_rows)==150 and set(records)=={r['点位ID'] for r in all_rows} and
        get('复测准备')['有观测点数']==0,'复测点表或图纸不符')
    pins=get('复测候选点与网格')
    overlay=get('实拍叠图检查')
    fail_unless(pins['版本']==VERSION and pins['存档SHA256']==items['blender/'+BLENDS[-1]]
        and len(pins['逐点'])==pins['候选点数']==overlay['复测候选点定位']==len(records)
        and overlay['复测与原片关联']==pins['照片关联数']==59 and overlay['候选点游标最大舍入差_m']<.0001
        and [q['点位ID'] for q in pins['逐点'] if q['建议点']]==ids
        and [q['点位ID'] for q in pins['逐点']]==[r['点位ID'] for r in all_rows],
        '复测清单和三维面板记录不符')
    photo_marks={(v['id'],p['id']):p['xyz'] for v in page['revision']['rows'] for p in v['points']}
    sources={(r['机位'],r['点号']):r['工程坐标_m'] for r in trace}
    for q in pins['逐点']:
        record=records[q['点位ID']]
        fail_unless(q['工程坐标_m']==[record[k] for k in ('模型X_m','模型Y_m','模型本地Z_m')]
            and all(q[k]==record[k] for k in ('位置','部位','可比维度','对照索引','模型依据'))
            and q['近邻对象'] and q['面索引']>=0 and q['间距_mm']>=0, q['点位ID']+' 复测部位')
        if q['对照索引'].startswith('#revision/'):
            _,view,pick,_=q['对照索引'].split('/')
            check_photo_pin(q,sources[view,pick],photo_marks[view,pick])
    for row in all_rows+chosen:
        src=records[row['点位ID']]
        for k,v in row.items():
            if k in src:
                fail_unless(str(src[k])==v or (k.endswith('_m') and float(v)==src[k]),row['点位ID']+' '+k)
            elif k!='选点类别':
                fail_unless(not v,'含现场填写记录 '+row['点位ID'])
    for r in site['points']:
        k=r['id'];src=records[k];ref=src['对照索引']
        fail_unless(r['ref']==(ref if ref.startswith('#') else posixpath.normpath('reports/'+ref)) and
            [r['name'],r['part'],r['mode'],r['basis']]==[src['位置'],src['部位'],src['可比维度'],src['模型依据']] and
            r['xyz']==[src[n] for n in ('模型X_m','模型Y_m','模型本地Z_m')] and
            r['box']==locations[k]['标签'] and r['xy']==locations[k]['点心'],k+' 点位不符')
    use.update('reports/'+n+'.svg' for n in check['图纸'])
    photos={r['id']:r for r in page['revision']['rows']}
    for ref in {r['ref'] for r in plates+site['points']}:
        fail_unless(ref in check['不同关联目标'],ref)
        if ref.startswith('#revision/'):
            _,k,p,mode=ref.split('/')
            fail_unless(photos[k]['photo'] and mode=='photo' and
                (p=='all' or any(q['id']==p for q in photos[k]['points'])),ref)
        elif ref.startswith('#map/'):
            fail_unless(ref[5:] in {b['tag'] for b in page['buildings']},ref)
        elif ref.startswith('#'):
            check_site_fragment(page,ref[1:])
        else:
            use.add(ref)
    proof=get('成图检查')
    for r in plates:
        use.update((r['file'],r['thumb']))
        fail_unless(r['file'].startswith('reports/场地详图/'+r['id']+'_') and
            r['px']==proof['场地详图'][posixpath.basename(r['file'])]['尺寸'] and
            r['thumb']=='assets/views/detail-'+r['id']+'.webp',r['id']+' 详图不符')


def check_repeat(items,read_bytes):
    from grade_sections import FILES
    def read(path):
        return read_bytes(path).decode('utf8')
    r=json.loads(read('reports/独立复建对照.json'))
    fail_unless(r['版本']==VERSION and r['拓扑、纹理变形与实体尺寸一致'] and r['取色区首交面一致'] and
                r['封口、植被和地理图层一致'] and r['视线与叠图一致'] and r['候选点与网格一致'],'复建记录与版本不符')
    fail_unless(r['沿路设施承托SHA256']==items['reports/沿路设施承托.json'] and
        r['地形与铺装断面SHA256']=={p:items[p]for p in FILES} and
        r['照片视线交会SHA256']=={ext:items['reports/照片视线交会.'+ext]for ext in ('csv','json')} and
        r['西门与路面附属SHA256']==items['reports/西门场地实模复核.json'] and
        r['路面修正对照SVG']==items['reports/路面修正对照.svg'] and
        r['楼翼与支座修正对照SVG']==items['reports/楼翼与支座修正对照.svg'] and
        r['北弯道石铺截线SVG']==items['reports/北弯道石铺截线.svg'] and
        r['总平面SVG']==items['renders/09_校园总平面.svg'] and
        len(r['复测位置与图纸逐字节一致'])==11 and
        all(items['reports/'+name]==v for name,v in r['复测位置与图纸逐字节一致'].items()),'复建图纸和外业模板不符')
    sources=r['复建输入文件一致']
    fail_unless(all(items[k]==v for k,v in sources.items()) and
                all(k in sources for k in items if k.startswith(('scripts/','references/'))) and
                sum(k.startswith('data/') for k in sources)==12, '复建的源文件或脚本有改变')
    for key,base in [('数据逐字节一致','data/'),('几何记录逐字节一致','reports/几何记录/'),
                     ('GIS逐字节一致','reports/GIS/')]:
        fail_unless(r[key] and {n:h for n,h in items.items() if n.startswith(base)}==r[key],key)
    for key,file in zip(('white','detail','final'),BLENDS):
        path='blender/'+file
        stat=r['存档'][path]
        report=json.loads(read('reports/check_'+key+'.json'))
        if key!='white':
            from verify_details import inspect_details
            inspect_details(key,report,read_bytes,fail_unless)
            fail_unless(stat['窗组记录SHA256']==report['窗组与曲面']['SHA256'],key+' 复建窗组')
        seam='reports/封口接合_'+key+'.json'
        wing='reports/楼翼接缝复核_'+key+'.json'
        check=json.loads(read(wing))
        current=check['当前']
        fail_unless(items[wing]==stat['楼翼接缝SHA256'] and
            check['几何SHA256']==items['reports/几何记录/wings_'+key+'.json']==report['楼翼邻面']['SHA256'] and
            current['阶段']==key and current['横穿三角对']==current['同向近共面交叠三角对']==0 and
            current['共墙端点']['端点按主体对去重']==56 and current['共墙端点']['坐标不一致']==0 and
            (key=='white' or (current['闭合四坡顶']==5 and all(p['完全承托'] for p in current['顶棚支座']['柱脚']))),
            wing)
        if key=='final':
            fail_unless(check['历史几何SHA256']==items['reports/1.1.0_楼翼修改前.json'],'楼翼调整前的邻面记录')
        patch='reports/共边拼合_'+key+'.json'
        patches=json.loads(read(patch))
        fail_unless(items[patch]==stat['共边记录SHA256'] and
            report['共边拼合复核']=={k:v for k,v in patches.items() if k!='做法'} and
            len(patches['屋盖'])==(0 if key=='white' else 2) and
            all(p['闭合件']==p['连通片']==1 and p['闭合有向体积_m3']>0 and not p['外露边']
                for p in patches['屋盖'].values()),patch)
        join=json.loads(read(seam))
        fail_unless(items[seam]==stat['封口记录SHA256'] and join['阶段']==key and
                    {v['网格']:v['焊合封口对'] for v in join['明细']}==report['接合封口对数'] and
                    sum(report['接合封口对数'].values())*2==join['减少面'],seam)
        fail_unless(items[path]==stat['交付SHA256'] and stat['轮廓表SHA256']==items['reports/轮廓复核_'+key+'.csv']
            and stat['独立面']==report['faces_unique_meshes'] and stat['网格']==report['mesh_count'] and
            stat['对象']==report['object_count'],path+' 复建记录不符')
    digest=items['blender/'+BLENDS[-1]]
    panel=json.loads(read('reports/致美楼排板复核.json'))
    fail_unless(panel['存档SHA256']==digest and panel['版本']==VERSION and
        len(panel['样线'])==12 and panel['重开存档']['UV最大断差_mm']<1. and
        panel['重开存档']==report['致美楼排板']==json.loads(read('reports/check_detail.json'))['致美楼排板'] and
        all(items[k]==v for k,v in panel['输入SHA256'].items()),'挑檐排板、原片与存档不符')
    plant=json.loads(read('reports/植被承托与净空.json'))
    geo=json.loads(read('reports/地理图层复核.json'))
    uv=json.loads(read('reports/纹理面内变形.json'))
    cross=geo['分层交叉检查']
    from verify_surfaces import check as check_surfaces,fascia
    fascia(json.loads(read('reports/全幅颜色复查.json'))['西看台台口纹理'],items.__getitem__,fail_unless)
    check_surfaces(lambda p:json.loads(read(p)),fail_unless,items.__getitem__)
    import bend_sheet
    fail_unless(read_bytes(bend_sheet.PATH)==bend_sheet.draw(read_bytes),'两版北弯道截线图')
    count=geo['图层']['设施底座']['要素数']
    fail_unless(cross['设施']['数量']==count and cross['设施']['互查对数']==count*(count-1)//2
        and cross['设施']['最小间隔_m']>0 and cross['楼栋']['轮廓数']==geo['图层']['楼栋轮廓']['要素数']
        and all(t['毫米网格交叠_m2']==t['内缩0.75mm后交叠_m2']==0 for t in cross['楼栋']['交界'])
        and all(r['在沥青外_m']==0 for r in cross['具名道路']['分段']), '分层交叉检查不符')
    fail_unless(all(d['版本']==VERSION and d['存档SHA256']==digest for d in (plant,geo,uv)) and
        not uv['接缝']['保存后']['近共面超1mm'] and not uv['接缝']['保存后']['共边超1mm'] and
        not uv['接缝']['未标记切口边数'],'三维复核与存档未对应')
    fail_unless(len(uv['细三角形'])==uv['统计']['欠宽2mm']==sum(t['欠宽2mm'] for t in uv['逐对象'])==0
        and all(0<t['最短高_mm']<=2 and len(t['中心XYZ_m'])==3 and t['面积_mm2']>0 and
                0<=t['相对变形%']<=2 for t in uv['细三角形'])
        and not any(uv['统计'][k] for k in ('倒置','坍缩','方向偏差超2%','立面V高差异常')),
        '纹理面内复核或细三角形定位表不符')
    fail_unless(all(items[n]==v for record in (geo['输入SHA256'],plant['来源SHA256'])
        for n,v in record.items()),'GIS、植被复核数据摘要不一致')
    csv_path='reports/植株位置与承托.csv'
    plants=list(csv.DictReader(io.StringIO(read(csv_path).lstrip('\ufeff'))))
    fail_unless(r['植株表SHA256']==items[csv_path] and plant['通过'] and not plant['调整后']['硬质接触对'] and
        not plant['承托']['异常'] and plant['承托']['检查株数']==len(plants)==len({t['对象'] for t in plants})==
        sum(plant['种植组'].values())==geo['图层']['乔灌木']['要素数'] and
        all(sum(int(t[k+'硬质接触对']) for t in plants)==plant[k]['硬质接触对'] for k in ('调整前','调整后')),
        '植被承托、净空记录与逐株表不一致')
    fail_unless(len(geo['图层'])==9 and {v['文件']:v['SHA256'] for v in geo['图层'].values()}==r['GIS逐字节一致']
        and all(len(json.loads(read(v['文件']))['features'])==v['要素数'] for v in geo['图层'].values()),
        '交付 GIS 图层不一致')
    fail_unless(len(r['抽查'])==3 and all(row['复建预览SHA256']==items[name] and
        row['交付预览SHA256']==items['reports/最终预览/'+posixpath.basename(name)] for name,row in r['抽查'].items()),'复建抽查图不符')


def check_privacy(items,read):
    """Refuse accidental machine paths, API parameters or response caches in the hand-off."""
    secret=re.compile(r'(?i)restapi[.]amap[.]com|[?&](?:key|api_key|secret)=|securityJsCode\s*[:=]|'
                      r'(?<![a-z])(?:[a-z]:[\\/]+(?:Users|项目)[\\/])|\b[a-f\d]{32}\b')
    registry=re.compile(r'https://std\.samr\.gov\.cn/(?:hb|db|gb)/search/\w+Detailed\?id=[a-fA-F0-9]{32}')
    for path in items:
        fail_unless(not any(t in path.lower() for t in ('/audit/','/cache/','__pycache__','amap','/pilot.','/credentials','/.env')),
                    '含非交付文件 '+path)
        if path.lower().endswith(('.md','.csv','.geojson','.json','.svg','.dxf','.js','.html','.py','.txt','.css')):
            content=registry.sub('',read(path))
            fail_unless(not secret.search(content),'需复核凭据或个人路径 '+path)


def check_links(items, read_bytes, *, legacy=False):
    """Resolve paths from the archive itself, including browser-generated links."""
    def read(path):
        return read_bytes(path).decode('utf8')
    html = Links()
    html.feed(read('成果对照.html'))
    html.close()
    use = html.paths
    get = lambda name: json.loads(read(name))
    page = json.loads(read('assets/atlas-data.js').strip().removeprefix('window.CAMPUS=').removesuffix(';'))
    fail_unless(page['draft'] is False, '图册尚为预稿')
    photo_ids = {row['id'] for row in page['photos']}
    checks=get('reports/实景精度对比.json')
    if legacy:
        blends = (*BLENDS[:2], LEGACY_ROOT+'.blend')
        label, files_key, poses_path = 'V2', 'V2版本文件', 'data/v2_poses.json'
        version = 'V3'
    else:
        blends = BLENDS
        label, files_key, poses_path = '对照版', '对照版文件', 'data/baseline_poses.json'
        version = VERSION
        fail_unless(page['model']=='blender/'+blends[-1], '图册中的完整场景路径不符')
        use.add(page['model'])
    fail_unless(page['version']==checks['版本']==version, '图册或精度报告的工程版本不符')
    original=get(f'reports/{label}_文件基线.json')[files_key]
    proxies=get(f'reports/{label}_对照图来源.json')
    poses=get('data/photo_poses.json')
    baseline=set(get(poses_path))
    use.add(poses_path)
    fail_unless(len(photo_ids)==checks['方向数']>=60 and photo_ids==set(poses),'实拍机位覆盖')
    fail_unless(sorted(int(r['id']) for r in page['views'])==[*range(1,9),10,11,12,13,14] and
                len(proxies)==13 and len(baseline)==47 and baseline<photo_ids,'对照版机位基线')
    fail_unless(len(page['buildings'])==len({r['id'] for r in page['buildings']})==67,'楼栋表')
    for row in page['views']:
        use.update((row['full'], row['img'],row['old'], 'assets/views/s'+row['id']+'.webp'))
        proxy=proxies[row['id']]
        fail_unless(proxy[label+'成图']==row['full'] and original[row['full']]==proxy[label+'成图SHA256'] and
                    items[row['old']]==proxy['预览SHA256'],'对照版成图代理 '+row['id'])
        fail_unless(row['ref'] in photo_ids, row['title'])
    fail_unless(len(page['stages'])==2 and len(page['recent'])>=8,'阶段展示或校方照片缺漏')
    fail_unless(len(page['tours'])==8 and len({k for r in page['tours'] for k in r['faces']})==32,
        '全景站点不完整')
    for row in page['tours']:
        fail_unless(row['start'] in row['faces'] and len(row['faces'])==4 and
             [poses[k]['path'] for k in row['faces']]==[f"references/panoramas/{row['station']}_{s}.jpg" for s in 'blfr'],
             '全景方向排序错误')
    for row in page['stages']:
        fail_unless(len(row['parts'])==3, row['title'])
        use.update(p['img'] for p in row['parts'])
    for row in page['recent']:
        use.add(row['img'])
        fail_unless(not row['ref'] or row['ref'] in photo_ids,row['img'])
    for row in page['photos']:
        use.update((row['photo'],row['preview'],row['report']))
        if row['id'] in baseline:
            use.add(row['prior'])
            fail_unless(items[row['prior']]==original[row['preview']],row['id']+' 对照版同幅原图')
        else:
            fail_unless(row['prior'] is None and row['added'],row['id'])
        fail_unless(len(row['points'])==checks['逐方向'][row['id']]['读数'] and row['photo']==poses[row['id']]['path'],row['id'])
    fail_unless(sum(len(r['points']) for r in page['photos'])==checks['全部点数']>=820 and
                sum(r['role']=='verify' for a in page['photos'] for r in a['points'])==checks['独立检验']['点数']>=40,
                '特征点或独立检验点缺少')
    photos={row['id']:row for row in page['photos']}
    audit=get('reports/检验点与存档构件.json')
    markers={(r['机位'],r['点号']):r for r in audit['逐项']}
    fail_unless(audit['重开存档SHA256']==items['blender/'+blends[-1]] and
                len(markers)==audit['读数']==checks['独立检验']['点数'] and
                audit['不同空间坐标数']==page['pointLocations']==checks['检验点不同空间位置数'],
                '检验点与存档对应关系')
    for k,photo in photos.items():
        for i,point in enumerate(photo['points'],1):
            ref=markers.get((k,i))
            fail_unless((ref is not None)==('part' in point)==(point['role']=='verify'),(k,i))
            if ref:
                fail_unless(ref['地物']==point['name'] and ref['坐标_m']==point['xyz'] and
                            ref['对象']==point['part']['name'] and ref.get('面序号')==point['part']['face'],(k,i))
    series=[('directions','独立检验','verify'),('baseline','沿用读数','legacy'),('shared','共同方向全部点',None)]
    for key,summary,role in series:
        rows=page['measure'][key]
        fail_unless(len(rows)==len({r['id'] for r in rows})==checks[summary]['方向数'] and
                    sum(len(r['indices']) for r in rows)==checks[summary]['点数'],summary)
        for row in rows:
            pts=photos[row['id']]['points']
            indices=[j for j,p in enumerate(pts) if p['old'] is not None and (role is None or p['role']==role)]
            if role!='verify':indices.sort(key=lambda i:-pts[i]['delta'])
            fail_unless(indices==row['indices'] and len(indices)==row['n'],row['id'])
    for row in page['buildings']:
        use.add(row['src'])
        fail_unless(set(row['references'])<=photo_ids, row['obj'])
    use.update(get('references/index.json'))
    use.update(prefix+ext for prefix in ('renders/09_校园总平面','reports/白模编号对照') for ext in ('.svg','.png'))
    docs=['README.md','reports/验收记录.md','reports/实景精度对比.md']
    if not legacy:
        revision=check_revision(page, items, read, use)
        from handover_index import verify as verify_index
        verify_index(read,page,items)
        docs.extend(['本轮工作总结.md','后续开发规划.md'])
        docs += sorted(n for n in items if n.startswith('reports/') and n.endswith('.md') and n not in docs)
    links = {posixpath.normpath(unquote(urlsplit(u).path)) for u in use if u and urlsplit(u).path and not urlsplit(u).scheme}
    for doc in docs:
        for s in re.findall(r'\]\(([^)]+)\)', read(doc)):
            url = urlsplit(s)
            if url.scheme or not url.path:
                continue
            links.add(posixpath.normpath(posixpath.join(posixpath.dirname(doc),unquote(url.path))))
            if url.fragment.startswith('photos/'):
                key,_,point=url.fragment[7:].partition('/')
                fail_unless(key in photo_ids,s)
                if point=='pan':
                    fail_unless(any(key in v['faces'] for v in page['tours']),s)
                elif point=='trio':
                    fail_unless(key in baseline,s)
                elif point:
                    match = re.fullmatch(r'p([1-9][0-9]*)(/baseline|/v2)?',point)
                    fail_unless(match and int(match[1])<=len(photos[key]['points']) and
                                (not match[2] or key in baseline),s)
            elif url.fragment.startswith('revision/') and not legacy:
                key,*parts=url.fragment[9:].split('/')
                fail_unless(key in revision and len(parts)<=2,s)
                if parts:
                    row=revision[key]
                    choices={'all',*[p['id'] for p in row['points']+row['areas']]}
                    if row['areas']:choices.add('colors')
                    if 'grid' in row:choices.update(['cells',*('g'+str(i+1)for i in range(400))])
                    fail_unless(parts[0] in choices,s)
                    if len(parts)==2:fail_unless(parts[1]=='old' or (row['photo'] and parts[1] in ('photo','prior')),s)
            elif not legacy and url.fragment.startswith(('survey/','precinct/')):
                check_site_fragment(page,url.fragment)
            elif not legacy and url.fragment.startswith('layers/'):
                parts=url.fragment.split('/')[1:]
                if parts[0]=='ray':
                    fail_unless(len(parts)==3 and parts[1] in revision and
                                parts[2] in {o['id'] for o in revision[parts[1]]['points']},s)
                elif parts[0]=='cross':
                    points=json.loads(read('reports/照片视线交会.json'))['逐处']
                    fail_unless(len(parts)==3 and parts[2].isdecimal() and
                                any(q['号']==parts[1] and 1<=int(parts[2])<=len(q['组合'])for q in points),s)
                elif parts[0]=='section':
                    sections=json.loads(read('reports/地形与铺装断面.json'))['断面表']
                    fail_unless(len(parts)==2 and parts[1] in {q['id']for q in sections},s)
                else:
                    layer_pack=json.loads(read('assets/map-data.js').strip().removeprefix('window.CAMPUS_MAP=').removesuffix(';'))
                    fail_unless(len(parts)==1 and parts[0] in {f['id']for g in layer_pack['map'].values()for f in g['rows']},s)
            elif url.fragment.startswith('measure/'):
                fail_unless(url.fragment in ('measure/common','measure/legacy'),s)
            elif url.fragment.startswith('map/'):
                fail_unless(url.fragment[4:] in {b['tag'] for b in page['buildings']},s)
            elif url.fragment.startswith('compare/'):
                fail_unless(url.fragment[8:] in {v['id'] for v in page['views']},s)
    fail_unless(links<=set(items), '包内缺失 '+str(sorted(links-set(items))))
    for stage, name in zip(('white','detail','final'),blends):
        checked=get('reports/check_'+stage+'.json')
        fail_unless(legacy or checked['版本']==version, '存档版本不符 '+name)
        fail_unless(checked['reopened']==name and checked['重开存档SHA256']==items['blender/'+name],
                    '交付工程与重开核查不一致 '+name)
    images = get('reports/成图检查.json')
    expected = {'reports/白模编号对照.png':images['白模编号对照']}
    for k,base in [('正式成果','renders/'),('展示预览','reports/最终预览/'),('实拍机位预览','reports/实拍复核/')]:
        expected.update((base+name,val) for name,val in images[k].items())
    for name,val in images['矢量图'].items():
        expected[('reports/' if name.startswith('白模') else 'renders/')+name]=val
    count=30+len(photo_ids)
    if not legacy:
        for k,base,total in [('补充机位渲染','reports/补充视角/',17),('场地详图','reports/场地详图/',len(PLATE_IDS)),('复核图纸','reports/',3)]:
            fail_unless(len(images[k])==total,k+' 数量不符')
            expected.update((base+name,val) for name,val in images[k].items())
            count+=total
        check_repeat(items,read_bytes)
        check_privacy(items,read)
    fail_unless(len(expected)==count and all(items[n]==v['SHA256'] for n,v in expected.items()), '成图与验收报告不符')
    fail_unless(not any(n.startswith('reports/audit/') or '试拍/' in n or '__pycache__' in n for n in items),'含临时检查文件')
    print(f'核对 {len(links)} 个本地链接目标和 {len(expected)} 份图像或图纸校验值。')


def manifest_text(items):
    return ''.join(f'{h}  {n}\n' for n,h in items.items())


def parse(content):
    result = {}
    for line in content.splitlines():
        h,rel = line.split('  ',1)
        path = PurePosixPath(rel)
        fail_unless(re.fullmatch('[0-9a-f]{64}',h) and rel and path.as_posix()==rel and
                    not path.is_absolute() and '..' not in path.parts and '\\' not in rel and ':' not in rel
                    and rel!=MANIFEST and rel not in result, '清单路径错误 '+rel)
        result[rel] = h
    fail_unless(len(result)==len({x.casefold() for x in result}) and len(result)>0, '同名条目或空清单')
    return result


def verify_disk():
    expected = parse((ROOT/MANIFEST).read_text('utf8'))
    bad = []
    for name,digest in expected.items():
        path = ROOT/name
        if not path.resolve().is_relative_to(ROOT) or not path.is_file() or sha(path)!=digest:
            bad.append(name)
    fail_unless(not bad, f'有 {len(bad)} 份文件缺少或已修改：'+', '.join(bad))
    check_links(expected, lambda n: (ROOT/n).read_bytes())
    print(f'解压目录内的 {len(expected)} 份文件均与清单一致。')


def verify_zip(path, source=None):
    with zipfile.ZipFile(path) as z:
        legacy = source is None and LEGACY_ROOT+'/'+MANIFEST in z.namelist()
        prefix = (LEGACY_ROOT if legacy else NAME)+'/'
        fail_unless(prefix+MANIFEST in z.namelist(), '压缩包目录或校验清单不符')
        def read_bytes(rel):
            return z.read(prefix+rel)
        hashes = parse(read_bytes(MANIFEST).decode('utf8'))
        if source is not None:
            fail_unless(source==hashes, '压缩包清单与工程不符')
        names = {prefix+n for n in (*hashes,MANIFEST)}
        fail_unless(len(z.namelist())==len(names) and set(z.namelist())==names, '压缩包成员重复或与清单不符')
        for n,h in hashes.items():
            # Reading each entry to EOF also validates the ZipExtFile CRC-32.
            with z.open(prefix+n) as file:
                fail_unless(hashlib.file_digest(file,'sha256').hexdigest()==h, n)
        check_links(hashes, read_bytes, legacy=legacy)
    print(f'包内 {len(hashes)} 份文件的 SHA-256 和 CRC 校验均通过，另附一份清单。')
    return hashes


def build(replace):
    from acceptance import report
    from release_report import build_report
    from previous_release import run
    from site_record import build as site_report
    run()
    fail_unless((ROOT/'reports/规划依据与场地复核.md').read_text('utf8')==site_report(),'请更新规划依据与场地复核记录')
    fail_unless((ROOT/'reports/精修与精度复核.md').read_text('utf8')==build_report(), '请更新精修与精度复核记录')
    fail_unless(replace or not (ZIP.exists() or CHECKSUM.exists()), '同名压缩包或校验文件已存在，更新时请加 --replace')
    fail_unless((ROOT/'reports/验收记录.md').read_text('utf8')==report(), '请先重新生成完整验收记录')
    items = {rel:sha(ROOT/rel) for rel in files()}
    check_links(items, lambda n: (ROOT/n).read_bytes())
    content = manifest_text(items)
    ZIP.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='package_', dir=ZIP.parent) as tmp:
        target = Path(tmp)/ZIP.name
        with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name in items:
                mode = zipfile.ZIP_STORED if name.endswith(('.blend','.jpg','.jpeg','.png','.webp')) else zipfile.ZIP_DEFLATED
                z.write(ROOT/name, NAME+'/'+name, compress_type=mode)
            z.writestr(NAME+'/'+MANIFEST,content.encode('utf8'))
        verify_zip(target,items)
        fail_unless(all(sha(ROOT/f)==h for f,h in items.items()), '打包期间文件已发生变化')
        digest = sha(target)
        (Path(tmp)/CHECKSUM.name).write_bytes(f'{digest}  {ZIP.name}\n'.encode('utf8'))
        (Path(tmp)/MANIFEST).write_bytes(content.encode('utf8'))
        os.replace(target, ZIP)
        os.replace(Path(tmp)/CHECKSUM.name, CHECKSUM)
        os.replace(Path(tmp)/MANIFEST, ROOT/MANIFEST)
    print(ZIP, f'{ZIP.stat().st_size:,} 字节')
    print(CHECKSUM, digest)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=f'东湖校区打包和校验，默认生成 ../dist/{ZIP.name} 及其 SHA-256 文件')
    options = cli.add_mutually_exclusive_group()
    options.add_argument('--verify',action='store_true',help='只校验解压目录，不改动文件')
    options.add_argument('--zip-check',type=Path,metavar='ZIP',help='只校验指定的压缩包')
    options.add_argument('--replace',action='store_true',help='允许替换 dist 内的同名压缩包和校验文件')
    args = cli.parse_args()
    if args.verify:
        verify_disk()
    elif args.zip_check:
        verify_zip(args.zip_check)
    else:
        build(args.replace)
