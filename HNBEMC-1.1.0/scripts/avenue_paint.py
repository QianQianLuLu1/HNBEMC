"""Single-layer, noded paint surfaces on the campus and approach streets."""
from road_paint import TRAFFIC,LIDA,WEST_EDGE,MAIN
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/'data/avenue_markings.json'
CROSSINGS=(-346.,-281.,-181.)
LEVEL=.044
COLORS={'西门｜网状禁停标线':'warningPaint','修业大道｜三处斑马线':'roadline',
        '修业大道｜中心标线':'warningPaint','修业大道｜边线与停车线':'streetPaint','修业大道｜导向箭头':'streetPaint',
        TRAFFIC:'roadline',LIDA:'roadline',WEST_EDGE:'roadline',MAIN:'roadline'}
def prepare(site,marks):
    import numpy as np
    import shapely as sh
    road=json.loads((ROOT/'data/hardscapeFinal.json').read_text('utf8'))['asphalt']
    asphalt=sh.coverage_union_all(sh.polygons(np.array(road['vertices'])[np.array(road['faces']),:2]))
    route=sh.LineString(next(w['points'] for w in site['ways'] if w['id']==1318424864))
    def coords(x):return (x,route.intersection(sh.LineString([(x,55),(x,70)])).y)
    def seg(a,b,w):return sh.LineString([a,b]).buffer(w/2,cap_style='flat')
    x1,x2=-365.18,-361.89
    y1,y2=57.817,69.758
    border=sh.box(x1,y1,x2,y2)
    bars=[border.boundary.buffer(.042,join_style='mitre')]
    for sign in (-1,1):
        for i in range(-2,11):
            y=y1+1.49*i
            v=seg((x1,y),(x2,y+sign*.84*(x2-x1)),.073).intersection(border)
            if v.area>.008:bars.append(v)
    hatch=sh.union_all(bars)
    bands=[]
    for x in CROSSINGS:
        y=coords(x)[1]
        for i in range(10):
            v=y+(i-4.5)*.887
            bands.append(sh.box(x-1.81,v-.205,x+1.81,v+.205))
    walks=sh.union_all(bands)
    # White edges stop on the two sides of a side street. Reserve blank
    # asphalt at each zebra and in the gate throat shared by pedestrians.
    zebra=sh.union_all([sh.box(x-2.05,54,x+2.05,71)for x in CROSSINGS])
    clear=zebra.union(sh.box(-278.09,53,-268.48,72))
    major=route.intersection(sh.box(-353.15,55,-169.23,70))
    yellow=major.buffer(.0535,cap_style='flat',join_style='mitre').difference(clear)
    edges=[]
    for d,w in ((4.46,.105),(-4.46,.105),(-2.32,.086)):
        stroke=major.offset_curve(d,join_style='mitre').buffer(w/2,cap_style='flat',join_style='mitre')
        if d>0:stroke=stroke.difference(sh.union_all([sh.box(x-r,65,x+r,72)for x,r in [(-324,3.18),(-220,3.76)]]))
        edges.append(stroke)
    for xx,n in [(-336,9),(-269.992,14)]:
        for i in range(n):
            x=xx+6.16*i
            if -282<x<-270.1:continue
            y=coords(x)[1]
            edges.extend([seg((x,y-4.46),(x,y-2.32),.086),sh.box(x-.44,y-4.493,x+.44,y-4.39)])
    white=sh.union_all(edges).difference(clear)
    arrows=[]
    def arrow(x,off,sign,length,head):
        # Match the projected axis on the two straight spans.
        def p(t,d=0.):
            a=x-sign*t
            return a,coords(a)[1]+off+d
        arrows.append(sh.Polygon([p(0),p(head,-.351),p(head,-.093),
                      p(length,-.093),p(length,.093),p(head,.093),p(head,.351)]))
    arrow(-252.23,-1.303,1,3.428,1.223)
    arrow(-254.25,2.121,-1,3.428,1.223)
    for x in (-337.6,-307.3):
        for sign in (-1,1):arrow(x+sign*1.64,-1.15 if sign>0 else 2.21,sign,2.7,.94)
    from road_fittings import design
    from road_paint import campus,triangles
    arrows=sh.union_all(arrows)
    units,busy=design(coords,asphalt,walks,arrows)
    # Recess white lines around the complete outlines of the actual grates.
    exclude=sh.union_all([sh.box(*p.bounds).buffer(.032,join_style=2)for p in sh.get_parts(busy)])
    white=sh.union_all([p for p in sh.get_parts(white.difference(exclude))if p.area>.018])
    # Split the long edges opposite close-set T junctions and hatch
    # vertices. Without the intermediate points the CDT fans out from
    # a far end, producing triangles more than 200,000 times as long as high.
    shapes=[sh.set_precision(v,.001)for v in (hatch,walks,yellow,white,arrows)]
    for i in (0,2,3):
        v=sh.set_precision(shapes[i],0).normalize().simplify(.0018)
        shapes[i]=sh.set_precision(v.segmentize(2. if i!=2 else 16.),.001)
    shapes.extend(campus(marks,asphalt,busy,sh.union_all(shapes)))
    assert min(v.distance(busy)for v in shapes)>.024
    assert sh.union_all(shapes).difference(asphalt).area<.0001
    assert len(sh.get_parts(shapes[1]))==30
    out={}
    for j,(k,s) in enumerate(zip(COLORS,shapes,strict=True)):
        for t in shapes[:j]:assert s.distance(t)>.003,(k,s.distance(t))
        out[k]=triangles(s)
    PATH.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),'utf8')
    return units

def build(west=False):
    from kit import group,geo,flush
    for k,g in json.loads(PATH.read_text('utf8')).items():
        if k.startswith('西门')!=west:continue
        group(k,'道路细节',{'说明':'按底图和照片推排，按沥青边界及井盖、雨水口留空。实际交通组织待核。'})
        geo([(*p,LEVEL)for p in g['points']],g['faces'],COLORS[k])
        flush(origin=(0.,0.,0.))
