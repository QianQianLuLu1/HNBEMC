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
def map_details(svg):
    """Compare coordinates parsed from the finished diagram to scene input."""
    import math,re
    from siteplan import pt,S
    from site_sections import SERVICE_STEPS,PLAZA_GRADE,PLAZA_LEFT,PLAZA_RIGHT
    groups={g.get('id'):list(g) for g in svg.iter() if g.get('id')}
    stems=read(ROOT/'data/detail_site.json')['trees']
    checks=[]
    rings=groups['tree-pits']
    require(len(rings)==len(stems)*2==104,'总图树池数量')
    for node,(x,y) in zip(rings[::2],stems):
        checks.append(math.dist([float(node.get(k)) for k in ('cx','cy')],pt(x,y)))
    steps=groups['service-slabs']
    require(len(steps)==len(SERVICE_STEPS)==33,'汀步数量')
    for i,(node,coord) in enumerate(zip(steps,SERVICE_STEPS),1):
        require(node.get('data-slab')==str(i),i)
        numbers=list(map(float,re.findall(r'[0-9]+[.][0-9]+',node.get('d'))))
        require(len(numbers)==8,node.get('d'))
        centre=[sum(numbers[j::2])*.25 for j in [0,1]]
        checks.append(math.dist(centre,pt(*coord)))
    bands=groups['east-cross-passage']
    require(len(bands)==3 and len(groups['west-stair'])==17*2,'通道或踏步缺漏')
    for node,((y,_),(t,_)) in zip(bands,zip(PLAZA_GRADE,PLAZA_GRADE[1:])):
        checks.append(math.dist([float(node.get(k)) for k in ['x','y']],pt(PLAZA_LEFT,t)))
        checks.append(abs(float(node.get('width'))-S*(PLAZA_RIGHT-PLAZA_LEFT)))
        checks.append(abs(float(node.get('height'))-S*(t-y)))
    require(max(checks)<.075,'图纸坐标超出保留一位小数的范围')
    updates=verify_map_parts(groups)
    return {'树池':len(stems),'汀步':len(steps),'通道分段':len(bands),'双侧踏步级数':len(groups['west-stair'])//2,
            '新增场地':updates,
            '相对输入坐标或尺寸最大差_px':round(max(checks),6),'说明':'图纸按 0.1 px 保留。不表示实地精度。'}

def verify_map_parts(groups):
    """Read final drawing coordinates, compare with saved mesh audits and design extents."""
    import numpy as np,re,math
    import shapely as sh
    from siteplan import S,pt
    from site_sections import GATE_STONE,GATE_AXIS
    gate=read(R/'几何记录/gate_audit.json')
    west=read(R/'几何记录/west_audit.json')
    lake=read(R/'几何记录/east_audit.json')
    apt=read(ROOT/'data/east_plan.json')['site']
    paved=read(R/'几何记录/paved.json')
    diff={}
    def distance(k,v):
        diff[k]=max(diff.get(k,0.),float(v))
    def validate(k,coords):
        nodes=groups[k]
        require(len(nodes)==len(coords),(k,len(nodes),len(coords)))
    def xy(n):
        return [float(n.get(k))for k in ('cx','cy')]
    def path(n):
        return np.asarray(re.findall(r'(-?\d+[.]\d+),(-?\d+[.]\d+)',n.get('d')),float)
    def rect(n):
        return [float(n.get(k))for k in ('x','y','width','height')]
    def station(n):
        x,y,w,h=rect(n)
        return x+w/2,y+h/2
    def boxcheck(k,n,data):
        x,y,u,v=data
        distance(k,max(abs(a-b)for a,b in zip(rect(n),(*pt(x,v),(u-x)*S,(v-y)*S))))
    def compare(k,raw,points):
        a=sh.points(raw)
        b=sh.points([pt(x,y)for x,y,*_ in points])
        for u,v in ((a,b),(b,a)):
            distance(k,sh.STRtree(u).query_nearest(v,return_distance=True)[1].max())
    walls=groups['gate-walls']
    require(len(walls)==len(gate['门房'])==2,'东门门房')
    for n,room in zip(walls,gate['门房'].values()):compare('门房',path(n),room['基脚'])
    g=groups['gate-pits'][1::2]
    require(len(g)==len(gate['方树池土面'])==8,'东门树池')
    compare('东门树池',[xy(n)for n in g],gate['方树池土面'])
    require(len(groups['inscription-stone'])==11,'题名石')
    for n in groups['inscription-stone'][:2]:distance('题名石',math.dist(xy(n),pt(GATE_STONE,GATE_AXIS)))
    w=groups['west-gateway']
    require(len(w)==6,'西门构件')
    for n,k in zip(w[2:],('南侧门房','南柱','北柱','北侧柱座'),strict=True):
        base=west['立面与底座'][k]['底部']
        if k=='南侧门房':
            # The first four vertices stop at the reveal. Include both
            # 140 mm jambs, omitting the thin projecting trim strips.
            from gate_stations import local
            ring=[base[i]for i in (0,1,12,6)]
            coords=np.array([local(p)for p in ring])
            require(max(abs(np.ptp(coords,axis=0)-[3.045,5.756]))<.0002,'西门墙线')
            base=ring
        compare('西门基脚',path(n),base)
    require(len(path(w[0]))==8 and len(path(w[1]))==4,'西门门楣或凹口')
    validate('pond-decks',lake['平台'])
    for n in groups['pond-decks']:boxcheck('平台',n,lake['平台'][n.get('data-place')]['外包'][:4])
    trees=[r for k,v in lake['种植'].items() if k!='修业大道'for r in v['土面']]
    validate('pond-pits',trees)
    compare('环湖树池',[station(n)for n in groups['pond-pits']],trees)
    require(len(groups['apt-amenities'])==5,'公寓附属场地')
    for n in groups['apt-amenities']:boxcheck('附属场地',n,apt[n.get('data-place')])
    stalls=[]
    for k,v in lake['停车'].items():
        x,y,u,t=apt[k];count=v['车位数']
        for i in range(count):
            stalls.append((x+(u-x)*(i+.5)/count,(y+t)*.5) if k=='充电位' else ((x+u)*.5,y+(t-y)*(i+.5)/count))
    validate('apt-stalls',stalls)
    compare('车位中心',[station(n)for n in groups['apt-stalls']],stalls)
    require(len(paved)==7,'铺装分区')
    segments={}
    for k,r in paved.items():
        nodes=groups['pavement-'+k]
        require(len(nodes)>0,k)
        # Test both directions against saved boundary *segments*. Re-opening
        # can split a collinear edge, while SVG coordinate rounding is 0.1 px.
        fs=np.asarray(r['faces'],int)
        edges=np.sort(np.vstack((fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]])),axis=1)
        indices,num=np.unique(edges,axis=0,return_counts=True)
        outline=np.array([pt(*v)for v in r['vertices']])[indices[num==1]]
        rings=[np.asarray(re.findall(r'(-?\d+[.]\d+),(-?\d+[.]\d+)',loop),float)
               for g in nodes for loop in re.findall(r'M([^Z]+)Z',g.get('d'))]
        plotted=np.concatenate([np.stack([c,np.roll(c,-1,axis=0)],axis=1)for c in rings])
        for a,b in [(outline,plotted),(plotted,outline)]:
            grid=sh.STRtree(sh.linestrings(a))
            samples=sh.points(np.vstack([b[:,0],b.mean(axis=1)]))
            distance('铺装边界',grid.query_nearest(samples,return_distance=True)[1].max())
        segments[k]=len(plotted)
    require(max(diff.values())<.125,diff)
    return {'最大差_px':{k:round(v,6)for k,v in diff.items()},'铺装图面边界段':segments,
            '东西门房及柱座':len(walls)+4,'环湖树池':len(trees),'环湖平台':len(lake['平台']),
            '东门方树池':len(g),'车位':len(stalls),'说明':'7 个铺装分区界边端点和中点双向比对。门房、柱座、平台和树池读存档记录，题名石中心、车位外包分格及附属区按建模参数。仅用于图面一致性。'}

def sheets():
    from terrain_reference import NOTICE
    records={}
    for name,dimensions,count in [('规划总图对照',(1710,1320),15),('地表采样示意',(1740,1190),332),
                                ('复测布点建议',(1770,1460),48)]:
        path=R/(name+'.svg')
        root=ET.parse(path).getroot()
        require(tuple(int(root.get(d))for d in ('width','height'))==dimensions,name)
        require(not any(n.tag.endswith(('}image','}script','}foreignObject'))for n in root.iter()),name)
        labels=''.join(root.itertext())
        if name=='地表采样示意':
            require(NOTICE in labels and sum(n.tag.endswith('}circle')and n.get('r')=='8' for n in root.iter())==count+7,name)
        else:
            keys=read(R/'复测布点建议.json')['点号'] if count==48 else list(read(R/'竖向与地表复核.json')['读数'])
            require(len(keys)==count and all(labels.count(key)>=1 for key in keys),name)
        records[path.name]={'尺寸':list(dimensions),'点位数':count,'SHA256':checksum(path)}
    return records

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
    return {'尺寸':[4320,2520],'SVG节点数':sum(1 for n in svg.iter()),'SHA256':checksum(path),
            '总图细节':map_details(svg) if path.name.startswith('09_') else None}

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
    extra=read(R/'补充视角/机位.json')
    require(len(extra)==17,'补充方向数')
    other=verify(R/'补充视角',{'EX_'+v['key']:(800,800) for v in extra})
    from precinct_views import VIEWS,PLATE_IDS
    closeups=verify(R/'场地详图',{key:(3840,2400 if mm else 3840)for key,_,_,mm,_ in VIEWS})
    require(len(closeups)==len(PLATE_IDS),'场地详图数量')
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
           '展示预览':proofs,'实拍机位预览':poses,'补充机位渲染':other,'复建抽查_RGB平均绝对差_0至255':tests,
           '展示机位核对':match_views(names),'场地详图':closeups,'复核图纸':sheets(),
           '说明':f'13 张透视成图、{len(PLATE_IDS)} 张场地详图、总图、白模索引、60 张实拍机位及 17 张同站补充渲染均已解码。正式成图和预览各自检查文件完整性、尺寸、色彩变化和重复画面。比较 240 × 135 缩图的 RGB 平均绝对差，检查每张正式透视图是否最接近同名预览。复建抽查只比较同一版本同一预览机位，不评价实景精度。'}
    (R/'成图检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'通过  {len(names)} 张 4K 成图，2 份 PNG 和 SVG 图纸，{len(proofs)} 张展示预览，{len(poses)} 张实拍机位预览。')
    if repeat:print('复建抽查',tests)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repeat',action='store_true',help='检查 reports/复建抽查 下的 02、07 和 13 号预览图')
    run(parser.parse_args().repeat)

