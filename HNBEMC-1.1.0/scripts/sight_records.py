"""Bind the archived sight-line results to the unchanged photo observations.

The verifier has no Blender or third-party dependency, including in a ZIP.
"""
from pathlib import Path
import csv, io, json, math
from project_version import VERSION

ROOT=Path(__file__).resolve().parents[1]
CORNERS={('air_west','p6'),('air_west','p7'),('air_north','p9'),
         ('stand_bays','p7'),('lake','p12'),('lake','p22')}


def stats(rows):
    return {'读数':len(rows),'方向数':len(set(v['机位']for v in rows)),
            '附近2m未见场景网格':sum('近邻' not in r for r in rows),
            '20cm内有场景网格':sum(r.get('近邻距离_m') is not None and r['近邻距离_m']<=.2 for r in rows),
            '场景提前半米以上':sum((r['场景提前_m'] or 0)>.5 for r in rows),
            '植物提前半米以上':sum((r['植物提前_m'] or 0)>.5 for r in rows)}


def compact(row):
    """Return the exact subset used when selecting a point in the atlas."""
    def hit(tag,name):
        return [row[name],*row[tag]] if tag in row else None
    result={'near':hit('近邻','近邻距离_m'),'scene':hit('场景命中','场景提前_m'),
            'plant':hit('植物命中','植物提前_m'),'range':row['视线长度_m']}
    v=row.get('部位对读')
    if v:result['alternate']={'name':v['部位'],'id':v['顶点号'],'object':v['对象'],
        'point':v['投影_px'],'error':v['像面差_px'],'xyz':v['存档位置_m'],'offset':v['相对原参考点间距_m']}
    return result


def checked(read=lambda path:(ROOT/path).read_text('utf8')):
    """Independently check indexing, origins and units in both archive reports."""
    def get(path):return json.loads(read(path))
    def ok(condition,key):
        if not condition:raise ValueError(('存档视线记录不符',key))
    checks=get('reports/版本精度对比.json')
    result=[]
    for old,version,digest in zip((True,False),('1.0.0',VERSION),checks['存档SHA256'],strict=True):
        record=get('reports/'+version+'_特征视线.json')
        rows=record['明细']
        ok(record['版本']==version and record['存档SHA256']==digest and
           record['原读数']==stats(rows[:820]) and record['补读']==stats(rows[820:]),version)
        names=get('reports/'+('1.0.0_复投基线' if old else '照片特征复投')+'.json')['机位']
        poses=get('data/'+('v100_poses' if old else 'photo_poses')+'.json')
        origins={k:v['pos'] for k,v in poses.items()}
        points={(k,'p'+str(i)):(p['地物'],p['工程坐标_m'],p['照片_px'])
                for k,v in names.items()for i,p in enumerate(v['特征'],1)}
        if not old:
            for v in get('reports/补充视角/机位.json'):
                origins[v['key']]=[p[3] for p in v['matrix'][:3]]
            extra=csv.DictReader(io.StringIO(read('reports/补充方向逐点.csv').lstrip('\ufeff')))
            points.update({(p['方向'],'s'+p['序号']):(p['标志'],json.loads(p['本版XYZ_m']),json.loads(p['读图_px'])) for p in extra})
            overlay=get('reports/实拍叠图检查.json')
            ids=overlay['逐点编号']
            ok(set(ids)==set(origins)-{'lake'} and
               {(k,i)for k,t in ids.items()for i in t}=={p for p in points if p[0]!='lake'} and
               sum(map(len,ids.values()))==overlay['游标定位点数']==918,'叠图点号')
        ok(len(points)==len(rows)==(820 if old else 941) and
           list(points)==[(r['机位'],r['点号']) for r in rows],version+' 点序')
        for r in rows:
            key=r['机位'],r['点号']
            xyz=r['工程坐标_m']
            origin=r['机位原点_m']
            length=r['视线长度_m']
            ok((r['地物'],xyz,r['照片_px'])==points[key] and math.dist(origin,origins[key[0]])<.0001
               and abs(math.dist(origin,xyz)-length)<.000007 and length>.01,key)
            for label,number,limit in [('近邻','近邻距离_m',2.),('场景命中','场景提前_m',length),('植物命中','植物提前_m',length)]:
                d=r[number]
                ok((d is None)==(label not in r),key)
                if d is None:continue
                name,face,material=r[label]
                ok(0<=d<=limit and name and isinstance(face,int) and face>=0 and isinstance(material,str),key)
            alt=r.get('部位对读')
            ok(bool(alt)==(key in CORNERS and not old),key)
            if alt:
                from projection_audit import expected
                original=names[key[0]]['特征'][int(key[1][1:])-1]
                ok(alt['对象'] and alt['顶点号']>=0 and 0<=alt['构造参考点间距_m']<.06 and
                   abs(alt['原位置投影偏差_px']-original['图像偏差_px'])<.001 and
                   abs(math.dist(alt['存档位置_m'],xyz)-alt['相对原参考点间距_m'])<.000007 and
                   abs(math.dist(alt['投影_px'],r['照片_px'])-alt['像面差_px'])<.00013 and
                   math.dist(expected(poses[key[0]],alt['存档位置_m']),alt['投影_px'])<.01,key)
        result.append(record)
    return result


if __name__=='__main__':
    for d in checked():print(d['版本'],d['原读数'],d['补读'])
