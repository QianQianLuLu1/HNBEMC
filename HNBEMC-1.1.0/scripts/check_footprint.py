"""Check the saved Blender library against the source polygon with holes."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely.geometry import Polygon,LineString,box,MultiPoint
from shapely.ops import polygonize,unary_union
stage=sys.argv[1]
def read(path):return json.loads(path.read_text('utf8'))
key=next(b for b in read(ROOT/'data/buildings.json') if b['id']==18092056)
expected=Polygon(key['points'],key['holes'])
p=ROOT/'reports'/('check_'+stage+'.json')
report=read(p)
faces=list(polygonize([LineString(row) for row in report['图书馆首层截面_m']]))
assert len(faces)==2,(len(faces),stage)
actual=max(faces,key=lambda q:q.area)
assert actual.is_valid and len(actual.interiors)==1
def compare(a,b):
    return dict(底图面积_m2=round(b.area,3),模型面积_m2=round(a.area,3),
                交并比=round(a.intersection(b).area/a.union(b).area,7),
                轮廓最大偏差_m=round(a.boundary.hausdorff_distance(b.boundary),5))
base=unary_union([box(69,32,119,50),box(69,74,119,92),box(76,50,86,74),box(107,50,112,74)])
original=ROOT/'reports'/'原版模型抽查.json'
if original.exists():
    source_model=unary_union([Polygon(q) for q in read(original)['图书馆四翼']])
    assert source_model.symmetric_difference(base).area<.005
    base=source_model
def audit(poly):return {'书库主体':compare(poly,expected),'内院':compare(Polygon(poly.interiors[0]),Polygon(expected.interiors[0]))}
result={'截面高度_m':1.5,'原工程书库四翼':audit(base),'旧版来源':'原版存档四翼投影' if original.exists() else '原工程脚本尺寸','当前工程截面':audit(actual),
        '说明':'按 Blender 存档模型截取水平面与本地底图比较。反映重建一致性，底图本身存在测绘误差。'}
report['轮廓核验']=result
rows=[]
caps=read(ROOT/'reports'/'几何记录'/('caps_'+stage+'.json'))
for b in read(ROOT/'data/buildings.json'):
    expected=Polygon(b['points'],b['holes']);rec=caps[str(b['id'])]
    model=Polygon(rec['points'],rec['holes']) if 'holes' in rec else MultiPoint(rec['points']).convex_hull
    assert model.is_valid and not model.is_empty,rec['对象']
    rows.append({'要素ID':b['id'],'展示名':b['name'],'模型对象':rec['对象'],'比对基准':rec['基准'],
        '范围来源':'2024 批后总图读线' if b['id']==-10 else '底图轮廓',**compare(model,expected)})
import csv
with (ROOT/'reports'/('轮廓复核_'+stage+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader();writer.writerows(rows)
report['逐栋核验']={'核验数量':len(rows),'底图轮廓':len(rows)-1,'批后图轮廓':1,
   '交并比最低值':min(r['交并比'] for r in rows),'最大边界偏差_m':max(r['轮廓最大偏差_m'] for r in rows),
   '核验表':'轮廓复核_'+stage+'.csv','说明':'主体墙线与本地底图比对。精修阶段的致美楼按挑檐，致广楼按五层上沿的连续外墙，二教学楼、二教东翼及博达楼东翼按外廊和首层台基外缘。门廊、台阶、构件、外饰面不计。新公寓使用批后图主楼读线，不含西侧独立出地面楼梯间。'}
assert report['逐栋核验']['交并比最低值']>.999 and report['逐栋核验']['最大边界偏差_m']<.012,report['逐栋核验']
p.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(result['当前工程截面'],ensure_ascii=False))
assert min(x['交并比'] for x in result['当前工程截面'].values())>=.98
