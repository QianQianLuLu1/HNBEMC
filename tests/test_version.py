"""Check release naming in a source-only checkout, without Blender or the ZIP."""
from importlib.util import module_from_spec, spec_from_file_location
from collections import defaultdict
import csv
from hashlib import sha256
from io import BytesIO
import json
from math import fsum, dist
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile

REPO = Path(__file__).resolve().parents[1]
TREES = sorted(p.parent for p in REPO.glob('HNBEMC-*/scripts') if p.is_dir())


def load_module(root, name):
    spec = spec_from_file_location(name, root / 'scripts' / (name + '.py'))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class VersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not TREES:
            raise AssertionError('No versioned campus source trees found')

    def test_release_paths(self):
        for root in TREES:
            with self.subTest(project=root.name):
                version = load_module(root, 'project_version')
                # Both projects use a sibling module with the same name.
                with patch.dict(sys.modules, {'project_version': version}):
                    package = load_module(root, 'package_release')
                name = version.NAME
                self.assertEqual(name, f'HNBEMC-{version.VERSION}')
                self.assertEqual(root.name, name)
                self.assertEqual(version.BLENDS[-1], f'{name}.blend')
                self.assertTrue(version.SCENE_NAME.endswith(' ' + version.VERSION))
                self.assertEqual(package.ZIP, REPO / 'dist' / f'{name}.zip')
                self.assertEqual(package.CHECKSUM, REPO / 'dist' / f'{name}.zip.sha256')

    def test_zip_validation_reads_exact_archived_bytes(self):
        root = REPO / 'HNBEMC-1.1.0'
        with patch.dict(sys.modules, {'project_version': load_module(root, 'project_version')}):
            package = load_module(root, 'package_release')
        data = {'references/panoramas/probe.jpg': b'\xff\xd8\xff\x00\xff\xd9',
                'reports/测试.csv': b'\xef\xbb\xbfX,Y\r\n1,2\r\n'}
        hashes = {name: sha256(blob).hexdigest() for name, blob in data.items()}
        buf = BytesIO()
        with ZipFile(buf, 'w') as bundle:
            for name, blob in data.items():
                bundle.writestr(package.NAME + '/' + name, blob)
            bundle.writestr(package.NAME + '/' + package.MANIFEST, package.manifest_text(hashes))
        def inspect(items, read_bytes, *, legacy):
            self.assertFalse(legacy)
            self.assertEqual({name: read_bytes(name) for name in items}, data)
        with patch.object(package, 'check_links', side_effect=inspect) as check:
            self.assertEqual(package.verify_zip(buf), hashes)
            check.assert_called_once()

    def test_photo_pin_preserves_source_precision(self):
        root = REPO / 'HNBEMC-1.1.0'
        with patch.dict(sys.modules, {'project_version': load_module(root, 'project_version')}):
            package = load_module(root, 'package_release')
        source = [-165.37175783732766, -84.09947220492725, 0.2425]
        display = [-165.371758, -84.099472, 0.2425]
        pin = {'点位ID': 'D052', '照片标记_m': source, '工程坐标_m': display,
               '候选减照片标记_m': [0., 0., 0.]}
        package.check_photo_pin(pin, source, display)
        for wrong, visible in [({**pin, '照片标记_m': display}, display),
                                (pin, source),
                                ({**pin, '候选减照片标记_m': [0., 0., 0.001]}, display)]:
            with self.assertRaisesRegex(ValueError, 'D052'):
                package.check_photo_pin(wrong, source, visible)

    def test_atlas_matches_project_and_baseline(self):
        for root in TREES:
            with self.subTest(project=root.name):
                version = load_module(root, 'project_version')
                script = (root / 'assets/atlas-data.js').read_text('utf8')
                atlas = json.loads(script.strip().removeprefix('window.CAMPUS=').removesuffix(';'))
                self.assertEqual(atlas['version'], version.VERSION)
                self.assertEqual(atlas['model'], 'blender/' + version.BLENDS[-1])
                self.assertFalse(atlas['draft'])
                poses = json.loads((root / 'data/baseline_poses.json').read_text('utf8'))
                self.assertEqual({p['id'] for p in atlas['photos'] if p['prior']}, set(poses))
                for photo in atlas['photos']:
                    if photo['prior']:
                        self.assertEqual(photo['prior'], f"assets/baseline/REF_{photo['id']}.png")
                if version.VERSION == '1.1.0':
                    change = atlas['revision']
                    self.assertEqual(change['pair'], ['1.0.0', version.VERSION])
                    self.assertEqual(len(change['rows']), 90)
                    self.assertEqual(sum(change['counts']), 820)
                    self.assertEqual(sum(len(d['areas']) for d in change['rows']), 56)
                    self.assertEqual(version.PLATE_IDS, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                    self.assertEqual([p['id'] for p in atlas['site']['plates']], list(version.PLATE_IDS))
                    traced = [q for row in change['rows'] for q in row['points']]
                    self.assertEqual(len(traced), 941)
                    self.assertTrue(all(q['trace']['range'] > 0 for q in traced))
                    self.assertEqual(sum('alternate' in q['trace'] for q in traced), 6)
                    layers = (root / 'assets/map-data.js').read_text('utf8')
                    geo = json.loads(layers.strip().removeprefix('window.CAMPUS_MAP=').removesuffix(';'))
                    self.assertEqual(geo['version'], version.VERSION)
                    self.assertEqual(set(geo['map']), set('abprfthmud'))
                    self.assertEqual(len(geo['map']['m']['rows']), 790)
                    self.assertEqual(len(geo['map']['u']['rows']), 104)
                    self.assertEqual(len(geo['cross']), 94)
                    self.assertEqual(sum(len(r['组合'])for r in geo['cross']), 124)
                    self.assertEqual({r['p']['编号'] for r in geo['map']['b']['rows']},
                                     {b['tag'] for b in atlas['buildings']})
                    self.assertEqual(len(geo['map']['d']['rows']), 150)
                    self.assertEqual(len(geo['map']['f']['rows']), 291)
                    self.assertEqual(len(geo['map']['t']['rows']), 5463)
                    self.check_paving(root, geo['map']['p'])
                    self.assertEqual(sum(r['chosen'] for r in geo['map']['d']['rows']), 48)
                    self.assertEqual(sum(r['p']['本轮平移_m'] > .001 for r in geo['map']['t']['rows']), geo['moved'])
                    points = atlas['site']['points']
                    self.assertEqual(len({p['id'] for p in points}), 48)
                    self.assertEqual(sum(p['mode'] != '仅平面' for p in points), 34)

    def check_paving(self, root, layer):
        """Keep the source-only test useful even without a packaged GIS folder."""
        tiles = json.loads((root / 'data/hardscapeFinal.json').read_bytes())
        areas = defaultdict(list)
        for row in layer['rows']:
            areas[row['p']['分区']].append(row['p']['面积_m2'])
        self.assertEqual({k: len(v) for k, v in areas.items()},
                         dict(roadedge=69, asphalt=7, east=2, avenue=6,
                              apron=9, pondwalk=2, walk=117))
        self.assertEqual(areas.keys(), tiles.keys())
        for k, section in tiles.items():
            # Reconstruct each polygon from triangles sharing full edges.
            # A point contact alone must not merge separate pieces of paving.
            v = [tuple(p[:2]) for p in section['vertices']]
            sizes, edges = [], {}
            neighbors = defaultdict(list)
            for i, face in enumerate(section['faces']):
                a, b, c = (v[index] for index in face)
                area = ((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*.5
                self.assertGreater(area, 0, (k, i))
                sizes.append(area)
                for x, y in ((a,b), (b,c), (c,a)):
                    self.assertNotIn((x,y), edges, (k, i))
                    edges[x,y] = i
                    if (y,x) in edges:
                        other = edges[y,x]
                        neighbors[i].append(other)
                        neighbors[other].append(i)
            remaining = set(range(len(sizes)))
            parts = []
            while remaining:
                connected = [remaining.pop()]
                for i in connected:
                    for j in neighbors[i]:
                        if j in remaining:
                            remaining.remove(j)
                            connected.append(j)
                parts.append(fsum(sizes[i] for i in connected))
            self.assertEqual(len(parts), len(areas[k]), k)
            for expected, actual in zip(sorted(parts), sorted(areas[k]), strict=True):
                self.assertAlmostEqual(expected, actual, delta=.00000051, msg=k)
            self.assertAlmostEqual(fsum(sizes), fsum(areas[k]), delta=len(areas[k])*.00000051)
        source = root / layer['file']
        if source.exists():
            self.assertEqual(sha256(source.read_bytes()).hexdigest(), layer['sha256'])
            objects = json.loads(source.read_bytes())['features']
            self.assertEqual(len(objects), len(layer['rows']))
            for obj, row in zip(objects, layer['rows'], strict=True):
                for key in ('分区', '面积_m2'):
                    self.assertEqual(obj['properties'][key], row['p'][key])

    def test_paving_quality_and_field(self):
        root = REPO / 'HNBEMC-1.1.0'
        module = load_module(root, 'verify_surfaces')
        for wrong in ([], [[(1, 0), (0, 1), (0, 1)]],
                      [[(0, 0), (0, 3), (3, 0)]]):
            with self.assertRaises(ValueError):
                module.metric(wrong)
        q = module.metric([[(0, 0), (4, 0), (0, 3)], [(0, 0), (1500, 0), (7, 1)]])
        self.assertEqual((q['三角数'], q['最短高不足2mm'], q['超过1000比1']), (2, 1, 1))
        pitch = json.loads((root / 'data/grounds.json').read_bytes())['football']
        v = pitch['xyz']
        top = [[(v[i][0]*1000, v[i][1]*1000) for i in t] for t in pitch['faces']
               if len(t) == 3 and min(v[i][2] for i in t) > .089]
        self.assertEqual(module.metric(top), pitch['report']['顶面设计'])
        self.assertEqual(len(pitch['report']['草带面域_m2']), 17)
        if (root / 'reports/地理图层复核.json').is_file():
            def read(path):
                return json.loads((root / path).read_bytes())
            with patch.object(sys,'path',[str(root/'scripts'),*sys.path]), \
                    patch.dict(sys.modules, {'bend_readings':load_module(root, 'bend_readings')}):
                module.check(read, self.assertTrue, lambda p: sha256((root/p).read_bytes()).hexdigest())
            data = read('reports/实体尺寸复核.json')
            data['足球场']['球网'][0]['交叉点'] -= 1
            with self.assertRaisesRegex(AssertionError, '球门及球网'):
                module.sports(lambda path: data if '实体尺寸复核' in path else read(path),
                              self.assertTrue, {}, {})

    def test_bend_and_pavilion(self):
        root = REPO / 'HNBEMC-1.1.0'
        if not (root / 'reports/实体尺寸复核.json').is_file():
            self.skipTest('Bundled mesh reports are optional in a source-only checkout')
        def read(path):
            return json.loads((root/path).read_bytes())
        module = load_module(root, 'verify_surfaces')
        data = read('reports/实体尺寸复核.json')
        section = data['北弯道石铺']
        panels = section['按板定位']
        mesh = {q['网格']: q for q in read('reports/1.1.0_拓扑与贴图.json')['网格记录']}
        road = read('reports/道路分区与连通.json')
        args = read, self.assertTrue, mesh, data, road
        with patch.dict(sys.modules, {'bend_readings':load_module(root, 'bend_readings')}):
            module.turn(*args)
            for item, key, wrong, msg in (
                (section['两版截线对照']['north_path']['远段_445与460行'], '左右边读数', 0, '石铺回投'),
                (section['原片SHA256'], 'pavilion', '0'*64, '全景源文件'),
                (section['场地灯'][0], '外缘至路缘净距_m', -.01, '灯基承托'),
                (section['林下植被'], '草根测点数', 0, '地被与落叶支承'),
                (section['林下植被'], '落叶逐顶点承托数', 0, '弯道两种支承面'),
                (section['林下植被'], '草叶与土上落叶、步道落叶至八道外缘最短净距_m', [1.95, 1.22], '跑道净距'),
                (section['林下植被'], '草叶与土上落叶、步道落叶至八道外缘最短净距_m', [3., .75], '跑道净距'),
                (section['六角亭'], '柱凳桌椅相交对数', 1, '六角亭承托'),
                (next(iter(panels.values())), '垂距读数', 0, '石板分缝定位'),
                (section['汀步'][0], '最大承托差_mm', 1., '汀步'),
                (road['Final']['植床与根部开口']['北弯道余叠_m2'], '人行道与亭基', .53, '亭基铺装'),
            ):
                with self.subTest(field=key), patch.dict(item, {key:wrong}):
                    with self.assertRaisesRegex(AssertionError, msg):
                        module.turn(*args, digest=lambda p: sha256((root/p).read_bytes()).hexdigest())

    def test_street_support_and_instances(self):
        root = REPO / 'HNBEMC-1.1.0'
        if not (root / 'reports/沿路设施承托.json').is_file():
            self.skipTest('Street geometry is included in the complete package')
        module = load_module(root, 'verify_surfaces')
        files = {}
        def read(path):
            if path not in files:
                files[path] = json.loads((root/path).read_bytes())
            return files[path]
        module.street(read, self.assertTrue)
        data = read('reports/沿路设施承托.json')
        for item,key,val,why in (
            (data['逐组'][0]['支脚'][0], '上穿面积_m2', .01, '沿路底面覆盖'),
            (data['树池'][1]['底部'], '无承托面积_m2', .01, '沿路底面覆盖'),
            (data['逐组'][10], '网格', '未指派', '沿路支脚与 GIS'),
            (data['树池'][7], '根部高差_mm', 1., '树池树根')
        ):
            with self.subTest(key=key), patch.dict(item, {key:val}):
                with self.assertRaisesRegex(AssertionError, why):
                    module.street(read,self.assertTrue)

    def test_road_paint_transition_and_bearings(self):
        root = REPO / 'HNBEMC-1.1.0'
        if not (root / 'reports/西门场地实模复核.json').is_file():
            self.skipTest('Road geometry is included in the complete package')
        module = load_module(root, 'verify_surfaces')
        files = {}
        def read(path):
            if path not in files:
                files[path] = json.loads((root/path).read_bytes())
            return files[path]
        with patch.object(sys,'path',[str(root/'scripts'),*sys.path]):
            data = module.paint(read,self.assertTrue)
            join = data['两区接缝']
            for row, key, wrong, why in (
                    (data['原分段标线'],'部件数',103,'历史和当前部件'),
                    (data['原分段标线'],'压线部件数',28,'历史压线'),
                    (data['原分段标线'],'顶面投影并集_m2',910,'历史顶面数量或面积'),
                    (data['部件逐项'][0],'标线净距_m',.423,'最近标线边距'),
                    (data,'部件间最小净距_m',.087,'部件之间最近边距'),
                    (data,'整组重复覆盖_m2',.1,'标线分组'),
                    (data['逐组']['立达楼｜环道边线'],'沥青外_m2',.01,'标线范围'),
                    (join['毫米网格接缝'],'道路接点数',29,'路网分界接缝'),
                    (join['分区交叠_m2'],'asphalt',.01,'路网分界接缝'),
                    (data['部件逐项'][0],'上穿面积_m2',.1,'道路部件支承'),
                    (data['部件逐项'][0],'标线净距_m',0,'路面部件数量')):
                with self.subTest(key=key), patch.dict(row,{key:wrong}):
                    with self.assertRaisesRegex(AssertionError,why):
                        module.paint(read,self.assertTrue)

    def test_image_ray_intersections_and_exclusions(self):
        root = REPO / 'HNBEMC-1.1.0'
        with patch.object(sys,'path',[str(root/'scripts'),*sys.path]):
            module=load_module(root,'multiview')
        world=(8.,6.,2.)
        cam={'pos':[0.,0.,1.5],'size':[2000,1080],'lens':29.5,'target':[6.,5.,2.],
             'shift_y':.01,'shift_x':-.015,'roll_degrees':11.}
        cyl={'pos':[2.,11.,1.],'size':[2000,808],'target':[7.,6.,2.],
             'panorama':[-2.1,2.1,-.98,.72],'roll_degrees':-.26}
        def view(shot):
            px=module.expected(shot,world)
            point=module.along(shot['pos'],dist(world,shot['pos']),module.direction(shot,px))
            self.assertLess(dist(point,world),1e-10)
            return shot,px
        one,two=view(cam),view(cyl)
        y=module.observe(one,two,world)
        self.assertLess(dist(y['中点_m'],world),1e-6)
        self.assertEqual(y['视线错开_m'],0.)
        self.assertGreater(y['单像素扰动最大位移_m'],0.)
        self.assertNotIn('中点_m',module.observe(one,one,world))
        shallow=view({**cam,'pos':[1.8,1.5,1.6]})
        self.assertEqual(module.observe(one,shallow,world)['判读'],'夹角偏小')
        self.assertIsNone(module.closest((0,0,0),(1,0,0),(1,1,0),(0,1,0)))
        self.assertIsNone(module.closest((0,0,0),(1,0,0),(1,1,0),(-1,0,0)))
        a,b,m=module.closest((0,0,0),(1,0,0),(1,1,2),(0,-1,0))
        self.assertEqual((a,b,m),((1,0,0),(1,0,2),(1,0,1)))
        if not (root/module.REPORT).is_file():
            return
        def load(name):return json.loads((root/name).read_bytes())
        rows=module.make(load)
        for name,data in module.serialize(rows).items():
            self.assertEqual((root/name).read_bytes(),data)
        self.assertEqual(rows['全部组合判读'],{'可对读':95,'夹角偏小':29})
        self.assertEqual(rows['能对读的位置数'],66)

    def test_site_sections_area_reverse_and_shared_edges(self):
        root = REPO / 'HNBEMC-1.1.0'
        with patch.object(sys,'path',[str(root/'scripts'),*sys.path]):
            gs=load_module(root,'grade_sections')
        surface={'land':{'v':[[0,0,0],[1,0,0],[1,1,0],[0,1,.1]],'f':[[0,1,2],[0,2,3]]}}
        # A diagonal through a sloped and a level triangle has zero
        # height. The plateau owns a shared edge in both directions.
        for a,b in [([0,0],[1,1]),([1,1],[0,0])]:
            self.assertEqual(gs.runs(surface,a,b),[['land',0.,1.41421356,0.,0.]])
        self.assertEqual(gs.runs(surface,[-1,.5],[2,.5]),
                         [['rise',1.,1.5,.05,0.],['land',1.5,2.,0.,0.]])
        self.assertEqual(gs.runs(surface,[2,0],[3,3]),[])
        with self.assertRaisesRegex(ValueError,'过近'):
            gs.runs(surface,[1,1],[1,1])
        if not (root/gs.REPORT).exists():
            return
        def load(path):return json.loads((root/path).read_bytes())
        sheets,report,cad=gs.make(load)
        self.assertEqual(report['CAD顶面数'],39499)
        self.assertEqual(cad.count(b'\r\n3DFACE\r\n'),39499)
        self.assertEqual(len(report['断面表']),13)
        self.assertAlmostEqual(report['起伏投影面积_m2'],8241.699,delta=.002)
        self.assertEqual(sum(x['三角数']for x in report['图层'].values()),39499)
        for name,blob in gs.files(report,cad).items():
            self.assertEqual((root/name).read_bytes(),blob)
        for q in report['断面表']:
            with self.subTest(profile=q['id']):
                reverse=list(reversed(gs.runs(sheets,q['b'],q['a'])))
                self.assertEqual(len(q['runs']),len(reverse))
                for top,back in zip(q['runs'],reverse,strict=True):
                    k,m,n,z,w=back
                    self.assertEqual(k,top[0])
                    self.assertLess(dist(top[1:],[q['length']-n,q['length']-m,w,z]),.000001)

    def test_frame_grids_and_provenance(self):
        root = REPO / 'HNBEMC-1.1.0'
        module = load_module(root, 'verify_surfaces')
        script = (root / 'assets/atlas-data.js').read_text('utf8')
        pack = json.loads(script.strip().removeprefix('window.CAMPUS=').removesuffix(';'))
        images = {r['id']: r for r in pack['revision']['rows']}
        reports = root / 'reports'
        if not (reports / '全幅颜色复查.json').exists():
            self.assertEqual(sum(len(r['grid']['b']) for r in images.values() if r['photo']), 30800)
            self.assertTrue(all(len(r['grid']['a']) == len(r['grid']['b']) == 400
                                for r in images.values() if r['photo']))
            return
        frames = json.loads((reports / '全幅颜色复查.json').read_bytes())
        with (reports / '全幅颜色逐图.csv').open(encoding='utf-8-sig', newline='') as f:
            readings = list(csv.DictReader(f))
        ledger = json.loads((reports / '版本对照图校验.json').read_bytes())['SHA256']
        args = frames, images, readings, ledger, self.assertTrue
        self.assertEqual(module.compare_grids(*args), 30800)
        self.assertEqual(pack['revision']['whole'], frames['分组']['全部']['整图格均色差'])
        for key, row in images.items():
            if row['photo']:
                grid = frames['逐格数据'][key]
                self.assertEqual(row['grid'], {t: grid[t] for t in ('x', 'y', 'a', 'b')})
            else:
                self.assertNotIn('grid', row)
        item = frames['逐格数据']['stand_front']
        group = frames['分组']['全部']
        for container, key, value, error in (
            (item['sha'], 'photo', '0'*64, '色格输入图像'),
            (item, 'y', [0]*21, '色格边界'),
            (item, 'b', item['b'][:-1], '本版整幅色差'),
            (item, 'b', item['b'][1:]+[item['b'][0]+1000], '本版整幅色差'),
            (group, '方向数', 76, '全幅格数'),
            (group['整图格均色差'], '下降持平升高', [77, 0, 0], '整图格均色差'),
            (readings[0], '机位改动', 'unknown', '逐图记录'),
        ):
            with self.subTest(error=error), patch.dict(container, {key: value}):
                with self.assertRaisesRegex(AssertionError, error):
                    module.compare_grids(*args)

    def test_facade_joints_follow_input_walls(self):
        root = REPO / 'HNBEMC-1.1.0'
        walls = load_module(root, 'party_walls')
        d = walls.records()
        directed = walls.edges(d)
        joined = walls.joints(d)
        by_corner = defaultdict(list)
        for (a, b), (slope, back) in joined.items():
            by_corner[a].append(slope)
            self.assertGreaterEqual(back, 0.)
        self.assertEqual(sum((b, a) in directed for a, b in directed), 62)
        self.assertEqual(len(by_corner), 44)
        self.assertEqual(len(walls.connected()), 33)
        self.assertEqual(walls.joints(d[::-1]), joined)
        for values in by_corner.values():
            self.assertEqual(len(values), 2)
            self.assertAlmostEqual(*values, places=9)
        # Neighbouring rectangles without a reversed edge must stay independent.
        a = dict(id=1, points=[[0,0],[1,0],[1,1],[0,1]])
        b = dict(id=2, points=[[1,0],[2,0],[2,1],[1,1]])
        self.assertEqual(len(walls.joints([a,b])), 4)
        b['points'] = [[x+.00001,y] for x,y in b['points']]
        self.assertFalse(walls.joints([a,b]))

    def test_window_shell_oriented_manifold(self):
        case = load_module(REPO / 'HNBEMC-1.1.0', 'frame_shell')
        for n in (1, 2, 3, 5, 8):
            for top in (0., .69):
                for style in ({}, {'drops': 5}, {'open_leaf': True}, {'sill': False}):
                    with self.subTest(columns=n, transom=top, style=style):
                        v, faces, mat = case.geometry(2.61,1.72,n,top,'f','glass',**style)
                        self.assertEqual(len(v), len(set(v)))
                        self.assertEqual(len(mat), len(faces))
                        self.assertEqual(mat.count(case.BACK), 1)
                        self.assertEqual(mat.count(case.PANEL), int(style.get('open_leaf',False)))
                        self.assertEqual(mat.count(case.SLAT), n*style.get('drops',0))
                        edges = [(a,b) for f in faces for a,b in zip(f,f[1:]+f[:1])]
                        self.assertEqual(len(set(edges)), len(edges))
                        self.assertEqual(set(edges), {(b,a) for a,b in edges})
                        self.assertEqual(len(v)-len(edges)//2+len(faces), 2)
        with self.assertRaises(ValueError):
            case.geometry(1.,1.,2,.6,'f','glass',drops=4,open_leaf=True)

    def test_lighting_and_colour_sample_rays(self):
        root = REPO / 'HNBEMC-1.1.0'
        sun = load_module(root, 'canopy')
        source = json.loads((root / 'data/photo_poses.json').read_bytes())
        dt = source['avenue']['captured']
        angles = sun.avenue_sun()
        self.assertEqual(dt, angles['原图时间'])
        self.assertAlmostEqual(angles['太阳方位角_deg'], 161.85, places=2)
        self.assertAlmostEqual(angles['高度角_deg'], 39.77, places=2)
        self.assertAlmostEqual(dist(sun.sunlight(dt), (0.,0.,0.)), 1., places=12)
        with patch.object(sys,'path',[str(root/'scripts'),*sys.path]):
            grid = load_module(root, 'patch_surfaces')
        entries = list(grid.windows(source))
        self.assertEqual(len(entries), 56)
        self.assertEqual(entries[24][:3], ('gym','c25','金属檐底'))
        self.assertEqual(len(set(k for k,*_ in entries)), 8)
        for i,(name,code,_,box) in enumerate(entries,1):
            x,y,u,v = box
            w,h = source[name]['size']
            self.assertTrue(0<=x<u<=w and 0<=y<v<=h)
            self.assertEqual(code, 'c'+str(i))
            samples = {grid.pixel(box,j) for j in range(49)}
            self.assertEqual(len(samples),49)
            self.assertTrue(all(x<a<u and y<b<v for a,b in samples))
        raw = grid.encode([('wall','stone',1,3.4)]*34+[('','',None,None)]*15)
        self.assertEqual(raw['材质分组'], [['wall','stone',34],['','',15]])
        self.assertEqual(raw['布点'][34], [1,None,None])

    def test_handover_and_reopened_assemblies(self):
        root = REPO / 'HNBEMC-1.1.0'
        index = load_module(root,'handover_index')
        notes = (root/index.PLAN).read_text('utf8')
        self.assertTrue((root/'本轮工作总结.md').is_file())
        self.assertEqual(notes.count('| 编号与任务 | 当前状态 | 未完成原因 | 建议后续处理方向 | 完成依据 |'),4)
        for phase,size in enumerate((3,7,2)):
            for n in range(1,size+1):
                self.assertEqual(notes.count(f'| P{phase}-{n:02d}　'),1)
        if not (root/index.INDEX).exists():
            return
        read = lambda p:(root/p).read_text('utf8')
        page = json.loads(read('assets/atlas-data.js').strip().removeprefix('window.CAMPUS=').removesuffix(';'))
        version=load_module(root,'project_version')
        with patch.dict(sys.modules, {'project_version':version}):
            package=load_module(root,'package_release')
        stats=index.verify(read,page,package.files())
        self.assertEqual(stats['通用外机'],92)
        self.assertEqual(stats['植株调整'],516)
        with patch.object(sys,'path',[str(root/'scripts'),*sys.path]):
            details=load_module(root,'verify_details')
            for stage in ('detail','final'):
                scene=json.loads(read(f'reports/check_{stage}.json'))
                report=details.inspect_details(stage,scene,lambda p:(root/p).read_bytes(),self.assertTrue)
                self.assertEqual(report['外机']['共享网格'],1)
                self.assertEqual(report['窗组']['闭合窗组'],4813)
                with self.assertRaises(AssertionError):
                    bad={**scene,'窗组与曲面':{**scene['窗组与曲面'],'SHA256':'x'*64}}
                    details.inspect_details(stage,bad,lambda p:(root/p).read_bytes(),self.assertTrue)

    def test_repository_links(self):
        readme = (REPO / '.github/README.md').read_text('utf8')
        for root in TREES:
            with self.subTest(project=root.name):
                version = load_module(root, 'project_version')
                self.assertIn(f'../{version.NAME}/scripts/project_version.py', readme)
                self.assertIn(f'blender/{version.BLENDS[-1]}', readme)
        self.assertNotRegex(readme, r'\bV[1-3]\b|_V[1-3]')


if __name__ == '__main__':
    unittest.main()
