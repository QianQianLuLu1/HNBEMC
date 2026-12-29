"""Verify full resolution artwork, vector maps, proofs and optional repeat builds."""
from pathlib import Path
import argparse, hashlib, json, sys
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from PIL import Image,ImageChops,ImageStat

R=ROOT/'reports'
def read(path):return json.loads(path.read_text(encoding='utf8'))
def require(value,reason):
    if not value:raise ValueError(str(reason))
def checksum(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def production():
    cams=read(R/'check_final.json')['cameras']
    names=[c[4:] for c in sorted(cams) if c.startswith('CAM_') and not c.startswith('CAM_09_')]
    require([int(x[:2]) for x in names]==[*range(1,9),10,11,12,13,14],names)
    return names

def verify(root,expected):
    actual={p.stem for p in root.glob('*.png')}
    require(actual==set(expected),f'{root} PNG 缺少或多出 {sorted(actual^set(expected))}')
    out={};seen=set()
    for name,size in expected.items():
        path=root/(name+'.png')
        with Image.open(path) as im:
            require(im.format=='PNG' and im.size==size and im.mode in ('RGB','RGBA'),(name,im.size,size,im.mode))
            im.verify()
        # verify() checks file integrity. Load and sample channels separately
        # to reject a valid PNG containing a blank or fully transparent image.
        with Image.open(path) as im:
            im.load()
            if 'A' in im.getbands():require(im.getextrema()[-1]==(255,255),name+' 存在透明区域')
            im.thumbnail((640,480),Image.Resampling.LANCZOS)
            rgb=im.convert('RGB')
            stat=ImageStat.Stat(rgb)
            require(min(stat.stddev)>10,(name,stat.stddev))
            hist=rgb.convert('L').histogram()
            clipping=(sum(hist[:3])+sum(hist[-3:]))/(rgb.width*rgb.height)
            require(clipping<.55,(name,clipping))
        h=checksum(path)
        require(h not in seen,'重复画面 '+name)
        seen.add(h)
        out[path.name]={'尺寸':list(size),'SHA256':h,'预览标准差_RGB':[round(v,2)for v in stat.stddev],
                        '极暗极亮像素占比':round(clipping,5)}
    return out
def map_svg(path):
    svg=ET.parse(path).getroot()
    require(svg.tag.endswith('}svg') and svg.get('viewBox')=='0 0 4320 2520',path)
    require((svg.get('width'),svg.get('height'))==('4320','2520'),path)
    if path.name.startswith('09_'):
        groups={n.attrib.get('id')for n in svg.iter()}
        require({'gym-north-approach','east-gate-beds','east-gate-rails'}<=groups,'总图未同步更新东门与致美楼')
    words=''.join(svg.itertext())
    require(all(label in words for label in ['东湖校区','湖南生物机电职业技术学院','OpenStreetMap']),path)
    require(not any(n.tag.endswith(('}image','}script','}foreignObject')) for n in svg.iter()),path)
    return {'尺寸':[4320,2520],'SVG节点数':sum(1 for n in svg.iter()),'SHA256':checksum(path)}

def match_views(names):
    """Confirm rendered images are paired to the right preview after renaming.
    Samples differ between passes, so use a coarse image for the comparison.
    """
    def overview(file):
        with Image.open(file) as im:
            return im.convert('RGB').resize((240,135),Image.Resampling.BOX)
    previews={name:overview(R/'最终预览'/(name+'.png')) for name in names}
    result={}
    for name in names:
        full=overview(ROOT/'renders'/(name+'.png'))
        distances=[]
        for shot,preview in previews.items():
            channels=ImageStat.Stat(ImageChops.difference(preview,full)).mean
            distances.append((sum(channels)/3,shot))
        first,second,*_=sorted(distances)
        require(first[1]==name and first[0]<second[0],(name,first,second))
        result[name]={'最相近的预览':first[1],'平均绝对差':round(first[0],5),
                      '其次':second[1],'次小平均绝对差':round(second[0],5)}
    return result


def run(repeat=False):
    names=production()
    refs=read(ROOT/'data/photo_poses.json')
    official=verify(ROOT/'renders',{**{n:(3840,2160)for n in names},'09_校园总平面':(4320,2520)})
    svg_paths=[ROOT/'renders/09_校园总平面.svg',R/'白模编号对照.svg']
    svg={p.name:map_svg(p)for p in svg_paths}
    white=R/'白模编号对照.png'
    with Image.open(white) as im:
        require(im.size==(4320,2520) and im.format=='PNG',white)
        im.verify()
    with Image.open(white) as im:
        im.load()
        require(min(ImageStat.Stat(im).stddev[:3])>10,white)
    proofs=verify(R/'最终预览',{n:(960,540)for n in names})
    for key,ref in refs.items():
        with Image.open(ROOT/ref['path'])as im:
            require(im.size==tuple(ref['size']),(key,im.size,ref['size']))
    poses=verify(R/'实拍复核',{'REF_'+k:tuple(v['size']) for k,v in refs.items()})
    from align_title import check_render
    title=check_render(R/'实拍复核/REF_gate_east.png')
    # Shot numbers 02, 07 and 13 span the entrance, athletics site and lakefront.
    tests={}
    if repeat:
        for n in (names[1],names[6],names[-2]):
            path=n+'.png'
            with Image.open(R/'最终预览'/path) as a,Image.open(R/'复建抽查'/path) as b:
                require(a.size==b.size,path)
                diff=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
                tests[path]=[round(x,5)for x in ImageStat.Stat(diff).mean]
                require(max(tests[path])<2,(path,tests[path]))
    result={'正式成果':official,'矢量图':svg,'白模编号对照':{'尺寸':[4320,2520],'SHA256':checksum(white)},'东门题字渲染核对':title,
           '展示预览':proofs,'实拍机位预览':poses,'复建抽查_RGB平均绝对差_0至255':tests,
           '展示机位核对':match_views(names),
           '说明':'13 张透视成图、总图及白模索引均已解码。正式成图和预览各自检查文件完整性、尺寸、色彩变化和重复画面。比较 240 × 135 缩图的 RGB 平均绝对差，检查每张正式透视图是否最接近同名预览。复建抽查只比较同一版本同一预览机位，不评价实景精度。'}
    (R/'成图检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'通过  {len(names)} 张 4K 成图，2 份 PNG 和 SVG 图纸，{len(proofs)} 张展示预览，{len(poses)} 张实拍机位预览。')
    if repeat:print('复建抽查',tests)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repeat',action='store_true',help='检查 reports/复建抽查 下的 02、07 和 13 号预览图')
    run(parser.parse_args().repeat)

