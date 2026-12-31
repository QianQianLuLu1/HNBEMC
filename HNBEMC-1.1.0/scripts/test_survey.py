"""Offline input tests. Synthetic residuals exist only during this process."""
import csv,math,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import survey_check as sc

class Survey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=sc.candidates()
        cls.full=next(r for r in cls.rows if r['可比维度']=='平面及高程')
        cls.grass=next(r for r in cls.rows if r['可比维度']=='仅高程')
        cls.wall=next(r for r in cls.rows if r['可比维度']=='仅平面')
    def obs(self,r=None,dx=None,dy=None,dz=None,**changes):
        row=dict(self.full if r is None else r)
        row.update({'独立检查':'是','记录编号':'临时测试'})
        if dx is not None or dy is not None:
            row['平面坐标系']='本地'
            if dx is not None:row['实测东_m']=str(row['模型X_m']-dx)
            if dy is not None:row['实测北_m']=str(row['模型Y_m']-dy)
        if dz is not None:
            row['换算后实测本地Z_m']=str(row['模型本地Z_m']-dz)
            row['高程换算依据']='测试假设'
        row.update(changes)
        return row
    def test_empty(self):
        s=sc.evaluate(self.rows,{'平面':.1})
        self.assertIsNone(s['独立记录']['平面'])
        self.assertEqual(s['有观测点数'],0)
        self.assertIsNone(s['独立记录单点限差对照']['平面']['超出点数'])
        self.assertIn('未计算',s['状态'])
    def test_physical_locations(self):
        from field_corners import SHORT,HIGH
        rows={r['点位ID']:r for r in self.rows}
        self.assertEqual(len(rows),150)
        self.assertEqual(len(SHORT),48)
        self.assertTrue(set(HIGH)<set(SHORT))
        self.assertEqual(sum('另取' in p['模型依据'] for p in self.rows),17)
        # References are stable even where the new physical targets differ.
        self.assertEqual(rows['D003']['对照索引'],'#revision/gate_east/p15/photo')
        self.assertAlmostEqual(rows['D003']['模型本地Z_m'],7.265)
        self.assertAlmostEqual(rows['D005']['模型本地Z_m'],7.685)
        self.assertEqual(rows['D005']['对照索引'],'#revision/gate_west/p1/photo')
        self.assertAlmostEqual(rows['D001']['模型本地Z_m'],.079)
        self.assertAlmostEqual(rows['D003']['模型Y_m']+rows['D004']['模型Y_m'],2*63.1343)
        self.assertAlmostEqual(rows['D045']['模型本地Z_m'],-.7238)
        self.assertEqual(rows['D053']['模型本地Z_m'],.235)
        before=dict(rows['D003'],模型本地Z_m=7.348)
        with self.assertRaisesRegex(ValueError,'模型坐标被改动'):
            sc.evaluate([before])
        for r in self.rows:
            a,b=sc.projected(r['模型X_m'],r['模型Y_m'])
            self.assertLess(math.hypot(a-r['模型UTM49东_m'],b-r['模型UTM49北_m']),.000073)
    def test_transform(self):
        from pyproj import Transformer
        raw=sc.load('data/osm_raw.json')['elements']
        nodes={r['id']:r for r in raw if r['type']=='node'}
        points=next(r['nodes']for r in raw if r['type']=='way' and r['id']==1318424843)
        tf=Transformer.from_crs(4326,32649,always_xy=True)
        for key,xy in zip(points,sc.load('data/site.json')['west_gate'],strict=True):
            point=nodes[key]
            en=tf.transform(point['lon'],point['lat'])
            self.assertLess(math.dist(sc.local(*en),xy),.00072)
            self.assertLess(math.dist(sc.projected(*xy),en),.00072)
    def test_observations(self):
        row=self.obs(dx=.3,dy=-.4,dz=1.2)
        report=sc.evaluate([row],{'平面':.5,'高程':1.1,'三维':1.31})
        part=report['独立记录']
        self.assertEqual(part['平面']['RMS_m'],.5)
        self.assertEqual(part['三维']['RMS_m'],1.3)
        self.assertEqual(part['dY_m均值'],-.4)
        self.assertEqual([v['超出点数']for v in report['独立记录单点限差对照'].values()],[0,1,0])
        self.assertEqual(report['未列入输入的点位数'],len(self.rows)-1)
    def test_projection_and_level(self):
        p=self.full
        e,n=sc.projected(p['模型X_m']+.12,p['模型Y_m']-.16)
        rec=self.obs(平面坐标系='EPSG:32649',实测东_m=str(e),实测北_m=str(n),
             原始高程_m=str(p['模型本地Z_m']+49.86),工程零面同基准高程_m='50',高程换算依据='测试同基准高差')
        s=sc.evaluate([rec])['独立记录']
        self.assertEqual(s['平面']['RMS_m'],.2)
        self.assertEqual(s['dZ_m均值'],.14)
    def test_mixed(self):
        records=[self.obs(self.wall,dx=.2,dy=0),self.obs(self.grass,dz=.11),self.obs(dx=.1,dy=.2,dz=.4,独立检查='否')]
        s=sc.evaluate(records)
        self.assertIsNone(s['独立记录']['三维'])
        self.assertEqual(s['独立记录']['平面']['数量'],1)
        self.assertEqual(s['非独立记录']['高程']['RMS_m'],.4)
    def test_rules(self):
        r=self.obs(dx=.2,dy=.2,dz=.2)
        for group in [[r,r],[self.obs(self.grass,dx=.1,dy=.1)],[self.obs(self.wall,dz=.11)],
                [self.obs(dx=.15)],[self.obs(dy=.15)],[self.obs(dx=0,dy=0,平面坐标系='GCJ-02')],
                [self.obs(dx=float('inf'),dy=0)],[self.obs(dz=float('nan'))],
                [self.obs(dz=0,高程换算依据='')],[self.obs(dz=.01,记录编号='')],[self.obs(dz=0,独立检查='')],
                [self.obs(dx=2001,dy=5000)],[self.obs(原始高程_m='34.0')],
                [self.obs(dz=.2,原始高程_m='35',工程零面同基准高程_m='34')],
                [dict(r,点位ID='Z000')],[dict(r,可比维度='无')],[dict(r,版本='旧版')],[dict(r,模型Y_m='0')]]:
            with self.subTest(row=group[0]):
                with self.assertRaises(ValueError):sc.evaluate(group)
        for value in [-.1,0,float('nan'),float('inf')]:
            with self.assertRaises(ValueError):sc.evaluate([r],{'平面':value})
    def test_standards(self):
        from standard_screen import dimension
        group=[(str(i),.2)for i in range(21)]
        r=dimension(group,.1,'high')
        self.assertTrue(r['中误差超限'])
        self.assertEqual(r['界内数量'],21)
        self.assertAlmostEqual(r['界内中误差绝对值_m'],.2)
        self.assertAlmostEqual(dimension(group,.1,'peer')['界内中误差绝对值_m'],.2/math.sqrt(2))
        for n in [0,1,19,20]:
            self.assertIsNone(dimension(group[:n],.1,'high')['中误差超限'])
        a=group[:19]+[('test',-.201)]
        self.assertFalse(dimension(a,.1,'high')['超界占比大于5%'])
        self.assertTrue(dimension(a[1:],.1,'high')['超界占比大于5%'])
        self.assertFalse(dimension(a,.1,'peer')['超界占比大于5%'])
        self.assertEqual(dimension([('1',.2*math.sqrt(2))],.1,'peer')['界内数量'],1)
        for method,t in [('high',0),('peer',-1),('none',.1),('high',math.inf)]:
            with self.assertRaises(ValueError):dimension(group,t,method)
    def test_standard_readings(self):
        from standard_screen import assess
        from field_sheet import choose
        picks,c=choose()
        self.assertEqual(len(picks),48)
        report=assess(picks,'单元测试','high',.2,.1)
        self.assertIsNone(report['独立记录筛查']['平面']['超界百分数'])
        self.assertEqual(report['构件上下点对读'],[])
        group=[self.obs(r,dx=.03,dy=.04,dz=(.05 if r['点位ID']=='D003' else .01)
                  if r['可比维度']=='平面及高程' else None) for r in picks]
        report=assess(group,'单元测试','high',.2,.1)
        self.assertAlmostEqual(report['独立记录筛查']['平面']['界内中误差绝对值_m'],.05)
        self.assertEqual(report['独立记录筛查']['高程']['界内数量'],34)
        self.assertAlmostEqual(report['构件上下点对读'][0]['高差之差_m'],.04)
        group[0]['高程换算依据']='不同基准'
        self.assertNotIn('高差之差_m',assess(group,'单元测试','high',z=.1)['构件上下点对读'][0])
        group[0]['独立检查']='否'
        self.assertEqual(assess(group,'单元测试','peer',xy=.2)['独立记录筛查']['平面']['界内数量'],47)
        with self.assertRaises(ValueError):assess(group,'','high',.2)
        with self.assertRaises(ValueError):assess(group,'单元测试','high')
    def test_csv(self):
        with TemporaryDirectory() as directory:
            p=Path(directory)/'exercise.csv'
            row=self.obs(dx=.5,dy=.1)
            with p.open('w',encoding='utf-8-sig',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=row.keys())
                writer.writeheader();writer.writerow(row)
            self.assertEqual(sc.evaluate(sc.read(p))['有观测点数'],1)
            for body in ('点位ID,点位ID\n1,2\n','缺少列\n1\n',','.join(row)+'\na,b,c\n'):
                p.write_text(body,encoding='utf8')
                with self.assertRaises(ValueError):sc.read(p)

if __name__=='__main__':unittest.main(verbosity=2)
