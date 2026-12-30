"""Build or verify the portable campus project. Uses only the Python standard library."""
import argparse
import hashlib
import json
import os
import posixpath
import re
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from project_version import BLENDS, NAME, VERSION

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
    result = {'README.md','requirements.txt','成果对照.html','assets/atlas.css','assets/实拍叠图示例.png',
              'assets/atlas.js','assets/panorama.js','assets/trio.js','assets/atlas-data.js','reports/验收记录.md','reports/实景精度对比.md','reports/白模编号对照.png'}
    result.update('blender/'+f for f in BLENDS)
    result.update('reports/几何记录/'+f+'.json' for f in
                  ('caps_detail','caps_final','caps_white','cars','placements','tree_plan'))
    result.update({'references/index.json','references/公寓依据.json','references/近期外景.json'})
    result.update(json.loads((ROOT/'references/index.json').read_text('utf8')))
    for pattern in ('scripts/*.py','data/*.json','data/*.geojson','assets/views/*.webp','assets/baseline/*.png',
                    'renders/*.png','renders/09_校园总平面.svg','reports/*.json','reports/*.csv',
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


def check_links(items, read, *, legacy=False):
    """Resolve paths from the archive itself, including browser-generated links."""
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
    links = {unquote(urlsplit(u).path) for u in use if u and not urlsplit(u).scheme}
    for doc in ('README.md','reports/验收记录.md','reports/实景精度对比.md'):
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
    fail_unless(len(expected)==30+len(photo_ids) and all(items[n]==v['SHA256'] for n,v in expected.items()), '成图与验收报告不符')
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
    check_links(expected, lambda n: (ROOT/n).read_text('utf8'))
    print(f'解压目录内的 {len(expected)} 份文件均与清单一致。')


def verify_zip(path, source=None):
    with zipfile.ZipFile(path) as z:
        legacy = source is None and LEGACY_ROOT+'/'+MANIFEST in z.namelist()
        prefix = (LEGACY_ROOT if legacy else NAME)+'/'
        fail_unless(prefix+MANIFEST in z.namelist(), '压缩包目录或校验清单不符')
        def read(rel):
            return z.read(prefix+rel).decode('utf8')
        hashes = parse(read(MANIFEST))
        if source is not None:
            fail_unless(source==hashes, '压缩包清单与工程不符')
        names = {prefix+n for n in (*hashes,MANIFEST)}
        fail_unless(len(z.namelist())==len(names) and set(z.namelist())==names, '压缩包成员重复或与清单不符')
        for n,h in hashes.items():
            # Reading each entry to EOF also validates the ZipExtFile CRC-32.
            with z.open(prefix+n) as file:
                fail_unless(hashlib.file_digest(file,'sha256').hexdigest()==h, n)
        check_links(hashes, read, legacy=legacy)
    print(f'包内 {len(hashes)} 份文件的 SHA-256 和 CRC 校验均通过，另附一份清单。')
    return hashes


def build(replace):
    from acceptance import report
    fail_unless(replace or not (ZIP.exists() or CHECKSUM.exists()), '同名压缩包或校验文件已存在，更新时请加 --replace')
    fail_unless((ROOT/'reports/验收记录.md').read_text('utf8')==report(), '请先重新生成完整验收记录')
    items = {rel:sha(ROOT/rel) for rel in files()}
    check_links(items, lambda n: (ROOT/n).read_text('utf8'))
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
