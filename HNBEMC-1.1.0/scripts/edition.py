"""The current pair, in a dedicated tab of the portable campus atlas."""
from pathlib import Path
import csv, hashlib, json
from collections import Counter
from PIL import Image
from project_version import VERSION
from release_compare import table,data
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def generate(shots,manual,draft=False,*,record=True):
    result=data('reports/版本精度对比.json')
    poses=data('data/photo_poses.json')
    agg=data('reports/补充方向复核.json')
    files={k:v for v,k in (s.split('  ',1)for s in (R/'1.0.0_文件基线.sha256').read_text('utf8').splitlines())}
    assert len(files)==481 and result['存档SHA256'][0]==files['blender/HNBEMC-1.0.0.blend']
    assert result['存档SHA256'][1]==data('reports/check_final.json')['重开存档SHA256']
    records={}
    def add(key,group,title,px,prev,now,ref=None,**extras):
        assert key not in records
        records[key]=dict(id=key,group=group,name=title,px=px,old=prev,new=now,photo=ref,
                          points=[],areas=[],**extras)
    for k,p in poses.items():
        item=result['分方向'][k]
        add(k,'照片对照',p['title'],p['size'],'assets/v100/REF_'+k+'.png',
            'reports/实拍复核/REF_'+k+'.png',p['path'],moved=item['机位改动'],
            a=item['前版均差px'],b=item['本版均差px'],note=manual[k])
    for e in data('reports/补充视角/机位.json'):
        k=e['key'];o=agg['分方向'][k]
        add(k,'同站补充',e['title'],[800,800],'assets/v100/EX_'+k+'.png',
            'reports/补充视角/EX_'+k+'.png',e['path'],station=e['station'],
            note='旧全景 '+k+' 与 '+poses[e['station']]['title']+' 共用站点，转角为 '+str(e['turn']*90)+'°。未另行拟合。'+
            ('补读点单独统计。' if o['点数'] else '此方向只进行图像对照，未取点。'))
    for name in sorted((ROOT/'assets/v100/full').glob('*.png')):
        k=name.name[:2];title,note,peer=shots[int(k)]
        add(k,'展示镜头',title,[3840,2160],'assets/v100/full/'+name.name,
            'renders/'+name.name,note=note,peer=peer)
    for p in table('版本精度逐点.csv'):
        row=records[p['机位']]
        row['points'].append(dict(id='p'+p['点号'],name=p['地物'],use=p['用途'],source=json.loads(p['照片像素']),
              old=json.loads(p['前版投影px']),new=json.loads(p['本版投影px']),a=float(p['前版差px']),
              b=float(p['本版差px']),xyz=json.loads(p['本版XYZ_m'])))
    for p in table('补充方向逐点.csv'):
        records[p['方向']]['points'].append(dict(id='s'+p['序号'],name=p['标志'],use=p['类别'],
            source=json.loads(p['读图_px']),old=json.loads(p['前版投影_px'])if p['前版投影_px'] else None,
            new=json.loads(p['本版投影_px']),a=float(p['前版偏差_px']) if p['前版偏差_px'] else None,
            b=float(p['本版偏差_px']),xyz=json.loads(p['本版XYZ_m'])))
    if not draft:
        from sight_records import checked,compact
        _,sight=checked()
        lookup={(d['机位'],d['点号']):compact(d) for d in sight['明细']}
        for key,row in records.items():
            for p in row['points']:p['trace']=lookup.pop((key,p['id']))
        for d in sight['明细']:
            rec=records[d['机位']]
            assert rec.setdefault('origin',d['机位原点_m'])==d['机位原点_m']
        assert not lookup
        from patch_surfaces import checked as surface_check
        surfaces=surface_check(poses,data('reports/取色区域与存档表面.json'),result['存档SHA256'][1])
        for i,p in enumerate(table('材质照片色差.csv'),1):
            records[p['机位']]['areas'].append(dict(id='c'+str(i),name=p['区域'],box=json.loads(p['取样矩形_px']),
                surface=surfaces.pop((p['机位'],'c'+str(i))),
                a=float(p['前版色差']),b=float(p['本版色差']),
                rgb=[json.loads(p[k+'中位RGB'])for k in ('实拍','前版','本版')],
                gradient=[float(p[k+'平均亮度梯度'])for k in ('实拍','前版','本版')]))
        assert sum(len(q['areas'])for q in records.values())==data('reports/材质照片色差.json')['全部']['区域数']==56
    assert len(records)==90 and sum(len(q['points'])for q in records.values())==941
    assert len(set(k for k in records if len(k)==2))==13
    proof={}
    for k,p in records.items():
        if not draft:
            for f in (p['old'],p['new'],p['photo']):
                if not f:continue
                path=ROOT/f
                with Image.open(path)as im:
                    assert list(im.size)==p['px'],(path,im.size,p['px'])
                    if 'EX_' in f:im.load()
                digest=sha(path)
                if f==p['old']and not 'EX_'in f:
                    assert files[p['new']]==digest,(f,p['new'])
                if f==p['photo']:assert files[f]==digest
                proof[f]=digest
    if not draft:
        assert len(proof)==257
        import verify_surfaces
        frames=data('reports/全幅颜色复查.json')
        def check(ok,detail):
            if not ok:raise ValueError(detail)
        verify_surfaces.compare_grids(frames,records,table('全幅颜色逐图.csv'),proof,check)
        for key,grid in frames['逐格数据'].items():
            records[key]['grid']={k:grid[k]for k in ('x','y','a','b')}
        assert sum(k.startswith('assets/v100/')for k in proof)==90
        assert not any(proof[r['old']]==proof[r['new']]for r in records.values() if r['group']=='展示镜头')
        ledger={
            '口径':'1.0.0 原有 60 张参照方向、13 张 4K 成图和 77 张原片逐文件匹配旧清单。另有 17 幅原工程同站转向补渲。新旧各 90 张渲染，77 组有同幅原片。',
            '总数':len(proof),'SHA256':proof}
        if record:(R/'版本对照图校验.json').write_text(json.dumps(ledger,ensure_ascii=False,indent=1),'utf8')
        else:assert data('reports/版本对照图校验.json')==ledger
    summary={k:result[k]['等权方向']for k in ('全部','留出','非留出非移动','机位未改','机位变动')}
    stats={'same':[result['机位未改'][k] for k in ('方向数','点数')],
           'whole':None if draft else frames['分组']['全部']['整图格均色差'],
           'pair':result['两版'],'summary':summary,'counts':result['全部']['点改善持平增大'],
           'amount':result['全部']['点数'],'held':result['留出']['点改善持平增大'],
           'tones':None if draft else data('reports/材质照片色差.json')['全部']}
    return dict(rows=list(records.values()),**stats)
