"""Compare a separately rebuilt project with the release without altering the copy."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from project_version import VERSION, STEMS
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from PIL import Image, ImageChops, ImageStat


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check(other,match_review_copy=True):
    other = other.resolve(strict=True)
    if ROOT == other:
        raise ValueError('请提供另一份工程目录')
    def pair(name):
        return ROOT/name, other/name
    def compare_json(name, ignore=()):
        a,b = (json.loads(p.read_bytes()) for p in pair(name))
        diff = {k for k in a.keys()|b.keys() if k not in a or k not in b or a[k]!=b[k]}
        if not diff<=set(ignore):
            raise ValueError((name, sorted(diff)))
        return a,b
    def compare_bytes(name):
        a,b = map(digest,pair(name))
        if a!=b:
            raise ValueError('数据不符 '+name)
        return a
    def folder(name):
        a,b = ({p.relative_to(base).as_posix() for p in (base/name).glob('*') if p.is_file()} for base in (ROOT,other))
        if a!=b or not a:
            raise ValueError((name,a^b))
        return {k:compare_bytes(k) for k in sorted(a)}
    out = {'版本':VERSION,
           '方式':'另设目录从基础资料复建，分别回读三份 Blender 存档并重渲 02、07、13。存档写入时可能改变二进制内容，逐项比较回读记录，排除文件摘要与存档字节数。',
           '数据逐字节一致':folder('data'), '几何记录逐字节一致':folder('reports/几何记录'),
           'GIS逐字节一致':folder('reports/GIS'),
           '分层地图SHA256':compare_bytes('assets/map-data.js'),
           '植株表SHA256':compare_bytes('reports/植株位置与承托.csv'),
           '存档':{}, '抽查':{}}
    from repeat_project import inputs
    out['复建输入文件一致']={name:compare_bytes(name) for name in inputs()}
    for stage,stem in STEMS.items():
        filename = f'blender/{stem}.blend'
        one,two=compare_json(f'reports/check_{stage}.json',['重开存档SHA256','重开存档字节数'])
        for p,d in zip(pair(filename),(one,two)):
            if digest(p)!=d['重开存档SHA256'] or p.stat().st_size!=d['重开存档字节数']:
                raise ValueError('存档与检查记录不符 '+filename)
        out['存档'][filename] = {'交付SHA256':one['重开存档SHA256'],'复建SHA256':two['重开存档SHA256'],
            '对象':one['object_count'],'网格':one['mesh_count'],'独立面':one['faces_unique_meshes'],
            '一致的回读字段':len(one)-2,'轮廓表SHA256':compare_bytes('reports/轮廓复核_'+stage+'.csv'),
            '封口记录SHA256':compare_bytes('reports/封口接合_'+stage+'.json'),
            '楼翼接缝SHA256':compare_bytes('reports/楼翼接缝复核_'+stage+'.json'),
            '共边记录SHA256':compare_bytes('reports/共边拼合_'+stage+'.json')}
        if stage!='white':
            out['存档'][filename]['窗组记录SHA256']=compare_bytes('reports/窗组与曲面复核_'+stage+'.json')
    for key,skip in [(VERSION+'_拓扑与贴图',['文件SHA256']),('纹理面内变形',['存档SHA256']),
                     (VERSION+'_特征视线',['存档SHA256']),('植被承托与净空',['存档SHA256']),('地理图层复核',['存档SHA256']),
                     ('复测候选点与网格',['存档SHA256']),('取色区域与存档表面',['存档SHA256']),('实体尺寸复核',[])]:
        both=compare_json('reports/'+key+'.json',skip)
        if skip and any(d[skip[0]]!=check['重开存档SHA256'] for d,check in zip(both,(one,two),strict=True)):
            raise ValueError('完整场景摘要不符 '+key)
    compare_bytes('reports/实拍叠图检查.json')
    out['复测位置与图纸逐字节一致']={name:compare_bytes('reports/'+name) for name in (
        '现场复测清单.csv','现场复测位置.geojson','复测准备.json','复测建议点.csv','复测布点建议.json',
        '复测布点建议.svg','白模编号对照.svg','地表采样示意.svg','规划总图对照.svg','竖向图读数.csv','设计标高_工程平面.dxf')}
    out['总平面SVG']=compare_bytes('renders/09_校园总平面.svg')
    out['北弯道石铺截线SVG']=compare_bytes('reports/北弯道石铺截线.svg')
    out['沿路设施承托SHA256']=compare_bytes('reports/沿路设施承托.json')
    out['西门与路面附属SHA256']=compare_bytes('reports/西门场地实模复核.json')
    out['路面修正对照SVG']=compare_bytes('reports/路面修正对照.svg')
    out['楼翼与支座修正对照SVG']=compare_bytes('reports/楼翼与支座修正对照.svg')
    out['照片视线交会SHA256']={ext:compare_bytes('reports/照片视线交会.'+ext)for ext in ('csv','json')}
    from grade_sections import FILES
    out['地形与铺装断面SHA256']={p:compare_bytes(p)for p in FILES}
    out['候选点与网格一致']=True
    out['视线与叠图一致']=True
    out['取色区首交面一致']=True
    out['拓扑、纹理变形与实体尺寸一致']=True
    out['封口、植被和地理图层一致']=True
    for n in ('02','07','13'):
        picture, = (other/'reports/复建抽查').glob(n+'_*.png')
        current = ROOT/'reports/最终预览'/picture.name
        name = 'reports/复建抽查/'+picture.name
        with Image.open(current) as a, Image.open(picture) as b:
            if a.size != b.size:
                raise ValueError('渲染尺寸不符 '+name)
            delta=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
            mean=ImageStat.Stat(delta).mean
            if max(mean)>=2:
                raise ValueError('预览图单通道平均绝对差达到 2 或更高 '+name)
            value=compare_bytes(name) if match_review_copy else digest(picture)
            out['抽查'][name]={'交付预览SHA256':digest(current),'复建预览SHA256':value,
                '尺寸':list(a.size),'RGB平均绝对差':[round(x,8) for x in mean],
                'RGB最大绝对差':[k[1] for k in delta.getextrema()],'不同像素数':sum(1 for t in delta.get_flattened_data() if any(t)) if hasattr(delta,'get_flattened_data') else sum(1 for t in delta.getdata() if any(t))}
    out['说明']='按 8 位 RGB 原尺寸逐像素比较。复建测试仅检查输入、流程与输出的一致性。'
    return out


if __name__ == '__main__':
    cli=argparse.ArgumentParser(description='校验另一目录下的完整独立复建结果，先将其 02、07、13 三张抽查图放在本版 reports/复建抽查。')
    cli.add_argument('other',type=Path)
    report=check(cli.parse_args().other)
    (ROOT/'reports/独立复建对照.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print('基础与生成数据',len(report['数据逐字节一致']),'几何记录',len(report['几何记录逐字节一致']),'重开场景',len(report['存档']),'重渲图',len(report['抽查']))
