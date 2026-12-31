"""Build a standalone model-space companion to the portable GIS layers.

Write local XY directly. No browser reprojection, request or exposed API key.
"""
from pathlib import Path
import math, json, posixpath
from geo_layers import ROOT,R,VERSION,load,get_layers,digest,sh,poly,projected,TO_GEO
from site_sections import oval_geometry,FOOTBALL,turf_outline,court_dims,volleyball,BADMINTON

OUTPUT=ROOT/'assets/map-data.js'
LAYER_KEYS=('a','b','p','r','f','t','h','m','u')
TYPES={'a':'范围与景观湖','b':'楼栋轮廓','p':'铺装分面','r':'具名道路',
       'f':'设施底座','t':'乔灌木','h':'草坡相对等高线','m':'道路标线','u':'路面部件','d':'复测候选点'}


def pack(geom):
    """Keep closed rings for the planar canvas and all holes of every polygon."""
    def coords(points):return [[round(x,8),round(y,8)] for x,y in points]
    if geom.geom_type=='Point':return list(geom.coords[0])
    if geom.geom_type=='LineString':return [coords(geom.coords)]
    if geom.geom_type=='Polygon':return [coords(t.coords)for t in [geom.exterior,*geom.interiors]]
    raise ValueError(geom.geom_type)


def anchor(geom):
    if geom.geom_type=='LineString':pt=geom.interpolate(.5,normalized=True)
    elif geom.geom_type=='Point':pt=geom
    elif geom.area<.1 or max(geom.bounds[2]-geom.bounds[0],geom.bounds[3]-geom.bounds[1])>300:
        pt=geom.representative_point()
    else:
        # A label in a courtyard or in an adjacent stepped volume is misleading.
        pt=sh.Point(sh.maximum_inscribed_circle(geom,tolerance=.04).coords[0])
        if not geom.covers(pt):pt=geom.representative_point()
    if geom.distance(pt)>1.e-7:raise ValueError('参照点在几何之外')
    return [round(pt.x,8),round(pt.y,8)]


def context():
    land=load('data/grounds.json')['layers']
    track=load('data/site.json')['track']['points']
    x,y,r,t,lane=oval_geometry(track)
    def oval(radius):
        return [[round(x+radius*math.cos(angle),6),round(y+side*t+radius*math.sin(angle),6)]
               for side in (1,-1)for angle in [(j/100+(side<0))*math.pi for j in range(101)]]
    courts=[]
    for f in load('data/campus.geojson')['features']:
        tag=f['properties']
        sport=tag.get('sport')
        if tag.get('leisure')!='pitch' or sport not in ('basketball','volleyball','tennis'):continue
        left,low,right,high=sh.Polygon(f['geometry']['coordinates'][0]).bounds
        u,v=(left+right)/2,(low+high)/2
        w,h=right-left,high-low
        if sport=='basketball':w,h=court_dims(u,v,w,h)
        if sport=='volleyball':u,v,w,h=volleyball(tag['id'],u,v,w,h)
        courts.append([sport,u,v,w,h])
    courts.extend(['badminton',cx,cy,6.1,13.4]for cx,cy in BADMINTON)
    return {'water':[pack(poly(land['water'][i]))for i in (0,2)],'track':[oval(r-i*lane)for i in range(9)],
            'pitch':[pack(poly(p)) for p in land['pitch'][1:]],'turf':turf_outline(track),
            'football':FOOTBALL,'courts':courts}


def build():
    review=load('reports/地理图层复核.json')
    plants=load('reports/植被承托与净空.json')
    first={t['对象']:t for t in load('reports/植株位置与承托.csv')}
    if review['版本']!=VERSION or review['存档SHA256']!=plants['存档SHA256']:
        raise ValueError('先更新存档与地理图层')
    source=load('data/campus.geojson')
    import grade_sections as gs
    stage={'version':VERSION,'map':{},'frame':[*source['utm_origin'],source['rotation_rad']],
           'sections':gs.atlas(gs.triangles(load),load(gs.REPORT)),
           'cross':load('reports/照片视线交会.json')['逐处'],
           'backdrop':context(),'moved':plants['平移超过1mm株数']}
    def assemble(kind,title,path,features):
        layer={'title':title,'file':path,'sha256':digest(ROOT/path),'rows':[]}
        stored=load(path)['features']
        for i,((g,p),item)in enumerate(zip(features,stored,strict=True),1):
            num=item['id']
            if p!=item['properties'] or (kind!='d' and num!=i):
                raise ValueError(('GIS 与图册数据不同',path,i))
            tag='b'+p['编号'] if kind=='b' else (num if kind=='d' else kind+str(i))
            if kind=='u':
                coord=[round(v,8)for v in g.centroid.coords[0]]
            elif kind=='m':
                coord=[round(v,8)for v in g.representative_point().coords[0]]
            else:coord=anchor(g)
            lon,lat=TO_GEO.transform(*projected(*coord))
            feat={'id':tag,'n':num,'xy':coord,'ll':[round(lon,9),round(lat,9)],'p':p}
            if g.geom_type!='Point':
                feat['path']=pack(g)
                feat['bounds']=[round(v,8) for v in g.bounds]
            if kind=='t':
                base=first[p['对象']]
                feat['old']=[float(base[k]) for k in ['首轮X_m','首轮Y_m','首轮Z_m']]
                if abs(math.dist(coord,feat['old'][:2])-p['本轮平移_m'])>.00003:
                    raise ValueError(tag+' 植株平移不同')
            if kind=='d':
                feat['chosen']=num in suggest
                link=p['对照索引']
                feat['ref']=link if link.startswith('#') else posixpath.normpath('reports/'+link)
            layer['rows'].append(feat)
        if kind!='d':
            audit=review['图层'][title]
            if len(layer['rows'])!=audit['要素数'] or layer['sha256']!=audit['SHA256']:raise ValueError(path)
        stage['map'][kind]=layer
    for kind,(title,entries) in zip(LAYER_KEYS,get_layers(),strict=True):
        if TYPES[kind]!=title:raise ValueError(title)
        assemble(kind,title,review['图层'][title]['文件'],entries)
    # Do not put user-entered field sheets or survey results in the atlas.
    suggest={f['点位ID']for f in load('reports/复测建议点.csv')}
    path='reports/现场复测位置.geojson'
    rows=[r['properties']for r in load(path)['features']]
    assemble('d',TYPES['d'],path,[(sh.Point(p['模型X_m'],p['模型Y_m']),p) for p in rows])
    ids=[t['id'] for s in stage['map'].values() for t in s['rows']]
    if len(set(ids))!=len(ids) or len(rows)!=150 or len(suggest)!=48 or not suggest<=set(ids):
        raise ValueError('分层图索引')
    if sum(r['p']['本轮平移_m']>.001 for r in stage['map']['t']['rows'])!=stage['moved']:
        raise ValueError('平移株数')
    return stage


def encode(data):
    return 'window.CAMPUS_MAP='+json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'


def run():
    import road_sheet,multiview,grade_sections
    multiview.run()
    road_sheet.run()
    grade_sections.run()
    data=build()
    OUTPUT.write_bytes(encode(data).encode('utf8'))
    print('分层地图', {v['title']:len(v['rows'])for v in data['map'].values()}, OUTPUT.stat().st_size)


if __name__=='__main__':run()
