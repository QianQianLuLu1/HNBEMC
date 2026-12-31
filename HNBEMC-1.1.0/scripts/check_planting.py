"""Read the saved plants, root supports and built surfaces. Never save the scene."""
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'scripts'))
from crown_check import GREEN,clashes,members
from plant_obstacles import hard_materials
from project_version import VERSION
import root_support


def digest(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()


def candidates(scene,primary):
    objects={o:g for o,g in primary.items() if not o.hide_render}
    skip=(*GREEN,'东湖｜滨水植物与岸石','校外｜绿带与街树','预览专用｜植被简模')
    for ob in scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob in objects:continue
        tags=sorted(c.name for c in ob.users_collection)
        if any(t in skip or t.startswith(('校外','远景')) for t in tags):continue
        if ob.name in ('SM_远景地坪','SM_校园地块','SM_东湖｜起伏驳岸','SM_东湖｜水域'):continue
        objects[ob]=tags[0]
    return dict(sorted(objects.items(),key=lambda t:t[0].name))


def describe(data,objects):
    rows=data['逐项']
    bad=[r for r in rows if hard_materials(r)]
    all_pairs=Counter(r['障碍'] for r in rows)
    contacts=Counter(r['障碍'] for r in bad)
    totals=Counter(r['植物'] for r in bad)
    assert data['对象对数']==len(rows)==len({(r['障碍'],r['植物']) for r in rows})
    assert set(all_pairs)<=set(objects) and data['相交三角对']==sum(r['相交三角对'] for r in rows)
    return {'障碍对象':len(objects),'逐对检查':data['逐对检查'],'几何接触对':len(rows),
            '硬质接触对':len(bad),'硬质涉及株':len(totals),'仅种植类接触对':len(rows)-len(bad),
            '逐对象统计字段':['分组','几何接触对','其中硬质接触对'],
            '逐对象统计':{key:[group,all_pairs[key],contacts[key]] for key,group in sorted(objects.items())}},totals


def main():
    scene=bpy.context.scene
    assert scene['精修版本']==VERSION and scene['构建阶段']=='final'
    baseline=R/'树木净空_调整前.json'
    prior=json.loads(baseline.read_bytes())
    before,old_counts=describe(prior,prior['检查对象'])
    assert all(prior[k]==before[k] for k in ('硬质接触对','硬质涉及株'))
    primary,plants,transforms=members()
    obs=candidates(scene,primary)
    groups={k:sum(o.type=='MESH' for o in bpy.data.collections[k].objects) for k in GREEN}
    assert sum(groups.values())==len(plants)==len(set(plants)) and groups==prior['种植组']
    assert not set(plants).intersection(obs) and all(not t.hide_render for t in plants)
    previous={}
    for group in GREEN:
        ordered=[t for t in bpy.data.collections[group].objects if t.type=='MESH']
        for i,(old,t) in enumerate(zip(prior['种植序列'][group],ordered,strict=True),1):
            assert old[0].rsplit('_',2)[0]==t.name.rsplit('_',2)[0],(i,old[0],t.name)
            previous[t]=(i,old)
    assert len({v[1][0]for v in previous.values()})==len(plants)
    assert set(old_counts)<={v[1][0]for v in previous.values()}
    roots=root_support.check(plants)
    print('ROOTS',roots['承托类型'],len(roots['异常']),flush=True)
    current=clashes(obs,plants,transforms)
    for row in current['逐项']:
        row['硬质材质']=hard_materials(row)
    after,new_counts=describe(current,{o.name:group for o,group in obs.items()})
    support={v[0]:v[1:] for v in roots.pop('逐株')}
    fields=roots.pop('字段')
    csv_path=R/'植株位置与承托.csv'
    moves=[]
    with csv_path.open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp)
        writer.writerow(['对象','集合','集合序号','共享网格','X_m','Y_m',*fields[1:],
                         '首轮对象','首轮X_m','首轮Y_m','首轮Z_m','平移距离_m',
                         '调整前硬质接触对','调整后硬质接触对'])
        for tree in plants:
            i,old=previous[tree]
            x,y,z=tree.matrix_world.translation
            shift=round(math.hypot(x-old[2],y-old[3]),5)
            moves.append(shift)
            writer.writerow([tree.name,tree.users_collection[0].name,i,tree.data.name,
                             round(x,5),round(y,5),*support.get(tree.name,['']*(len(fields)-1)),
                             old[0],*old[2:5],shift,old_counts[old[0]],new_counts[tree.name]])
    data={'版本':VERSION,'存档SHA256':digest(Path(bpy.data.filepath)),
          '来源SHA256':{p.relative_to(ROOT).as_posix():digest(p) for p in
                        (baseline,csv_path,ROOT/'data/plant_care.json',ROOT/'data/planting_beds.json',
                         ROOT/'scripts/plant_obstacles.py',ROOT/'scripts/crown_check.py',ROOT/'scripts/root_support.py')},
          '调整前内部存档SHA256':prior['SHA256'],'种植组':groups,'承托':roots,'调整前':before,'调整后':after,
          '调整后几何接触':current['逐项'],
          '同序列对照':'两轮沿用相同的种植生成次序，按集合、序号及名称中的种类核对，允许替换同种共享网格。位置随几何调整。平移统计以 1 mm 为界，只描述工程内改动。',
          '平移超过1mm株数':sum(d>.001 for d in moves),'最大平移_m':max(moves),
          '方法':'两轮均取 1.1.0 开发过程中的存档。按物体和三角片包围盒筛选，再在植株局部空间做 BVH 三角片求交。逐对检查指进入 BVH 的物体对。同株与同一网格对象相交计一对，材质中有任一硬质即计为硬质接触。种植土、绿篱、落叶及枝托单列，原始几何接触全部保留。减少硬质接触用于消除视觉穿插，不代表满足通行或安全距离。',
          '范围':'两组乔灌木含部分校界外植株。障碍含主体、场馆、路面、路缘、构筑物与设施等实际网格，见逐对象统计。两轮保留各自场景对象清单。未筛校外配景集合、独立岸石与水面、校园基础地块、文字曲线、植物之间、完全包含但表面未交或共面贴合等情况。位置、树种、冠幅与标高需现场核对。',
          '通过':not roots['异常'] and not new_counts}
    (R/'植被承托与净空.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n','utf8')
    print('CONTACTS',len(obs),before['硬质接触对'],after['硬质接触对'],after['仅种植类接触对'],flush=True)
    assert data['通过'],(roots['异常'][:5],new_counts.most_common(10))


if __name__=='__main__':main()
