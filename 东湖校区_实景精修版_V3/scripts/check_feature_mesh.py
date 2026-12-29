"""Locate the held-out image landmarks on the actual saved V3 objects.

Read-only diagnostic. No nearest point enters the camera fit, construction
parameters, or the calculation of photo residuals. Box centres, axes and glyph
origins are intentionally not snapped to a surface.
"""
from collections import defaultdict
from pathlib import Path
from math import dist, isfinite
import json

from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'reports'


def target(scene, by_osm, key, name, xyz):
    """Select the relevant stored component, never the nearest in the campus."""
    if key in ('academic1', 'academic1_yard'):
        if name.endswith('楼名字心'):
            char = {'西端楼名字心': '一', '东端楼名字心': '楼'}[name]
            signs = [o for o in scene.objects if o.type == 'FONT' and o.data.body == char]
            obj = min(signs, key=lambda o: dist(o.matrix_world.translation, xyz))
            return obj, '楼名排版中心'
        return by_osm['645821113'], '门梁中轴' if '横梁' in name else '窗框交接'
    if key in ('boda', 'boda_yard'):
        kind = '石基上缘' if '石基' in name or '柱脚' in name else '门窗框角'
        return by_osm['645821111'], kind
    if key == 'academic2':
        return by_osm['1318424885'], '高窗中心'
    if key == 'zhiguang':
        return by_osm['677620789'], '连窗中心'
    if key in ('shixin', 'shixin_north'):
        if '扶手' in name:
            return scene.objects['SM_时新楼候选｜花岗石台阶、坡道和金属栏杆'], '扶手端部轴心'
        return scene.objects['SM_时新楼候选｜折板雨棚和下部门厅'], '折板前角'
    if key == 'court_cross':
        if '排水沟' in name:
            return scene.objects['SM_球场｜纵向排水沟与铸铁篦子'], '沟轴与石阶交接'
        return scene.objects['SM_两片羽毛球场｜双打与单打界线'], '球场线交点'
    if key == 'gym':
        kind = '石柱脚中线' if '石柱' in name else '折梯扶壁顶'
        return scene.objects['SM_致美楼｜北入口石柱、门廊与转折楼梯'], kind
    raise KeyError((key, name))


def measure(obj, group):
    if obj.type == 'FONT':
        for row in group:
            at = obj.matrix_world.translation
            assert dist(at, row['坐标_m']) < .001, obj.name
            row.update(依据='文字原点', 字符=obj.data.body, 对照位置_m=list(at))
        return
    assert obj.type == 'MESH' and obj.data.polygons, obj.name
    # Use world-space triangles to handle translated, rotated or scaled objects.
    # Index the stored polygons, independent of the visible render subdivision.
    mesh = obj.data
    triangles = mesh.loop_triangles
    tree = BVHTree.FromPolygons([obj.matrix_world @ v.co for v in mesh.vertices],
                                [t.vertices[:] for t in triangles], all_triangles=True)
    for row in group:
        q, _, face, _ = tree.find_nearest(Vector(row['坐标_m']))
        assert q is not None and face is not None, row
        poly = mesh.polygons[triangles[face].polygon_index]
        material = obj.material_slots[poly.material_index].material
        row.update(依据='指定对象网格', 面序号=poly.index, 材质=material.name, 对照位置_m=list(q))


def audit(scene, by_osm, projected, digest):
    obs = json.loads((R / '新增视角与外景校核.json').read_text('utf8'))['机位']
    groups = defaultdict(list)
    rows = []
    for key, group in obs.items():
        for p in group['记录']:
            if p['用途'] != 'verify':
                continue
            name, xyz = p['地物'], p['工程XYZ_m']
            refs = [i for i, v in enumerate(projected[key]['特征'], 1)
                    if (v['地物'], v['工程坐标_m'], v['照片_px']) == (name, xyz, p['读图_px'])]
            assert len(refs) == 1, (key, name, refs)
            obj, kind = target(scene, by_osm, key, name, xyz)
            assert not obj.hide_render, obj.name
            row = dict(机位=key, 点号=refs[0], 地物=name, 取点部位=kind, 对象=obj.name, 坐标_m=xyz)
            rows.append(row)
            groups[obj].append(row)
    for obj, group in groups.items():
        measure(obj, group)
    for row in rows:
        gap = dist(row['坐标_m'], row['对照位置_m'])
        assert isfinite(gap)
        row['间距_mm'] = round(gap * 1000, 3)
        row['对照位置_m'] = [round(v, 6) for v in row['对照位置_m']]
    assert len({(r['机位'], r['点号']) for r in rows}) == len(rows) >= 40
    mesh = [r for r in rows if r['依据'] == '指定对象网格']
    overview = dict(读数=len(rows), 方向数=len({r['机位'] for r in rows}),
                    不同空间坐标数=len({tuple(r['坐标_m']) for r in rows}),
                    网格读数=len(mesh), 文字读数=len(rows)-len(mesh),
                    对象数=len(groups), 网格最大间距_mm=max(r['间距_mm'] for r in mesh))
    data = {'重开存档SHA256': digest, **overview,
            '方法': '对每个同片留出点，按地物指定对应物件。网格点记录至该物件存档三角面上的最近点，文字中心记录至可编辑文字的排版原点。点号从 1 开始，与离线图册一致。面序号是物件网格中的多边形编号，从 0 开始。',
            '边界': '中心、轴线和交点可能位于构件内部或缝隙。最近面不一定是可见面。间距仅检查模型内的关联，不能推算实地误差。原坐标、机位和像素读数均不作吸附或调整。多张照片可能读取同一空间位置。',
            '逐项': rows}
    (R / '检验点与存档构件.json').write_text(json.dumps(data, ensure_ascii=False, indent=2), 'utf8')
    return overview
