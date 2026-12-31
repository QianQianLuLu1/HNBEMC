"""Local street and context masks. Estimates stay distinct from surveyed map features."""
from pathlib import Path
import sys,random
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely.ops import unary_union,polygonize
from shapely import affinity
import os
D=ROOT/'data'
import json,math,numpy as np,shapely as sh
from pyproj import Transformer
from collections import Counter
from shapely.geometry import Polygon,LineString,Point,box
raw=json.load(open(D/'surroundings_osm.json',encoding='utf8'))
geo=json.load(open(D/'campus.geojson',encoding='utf8'))
el=raw['elements']; ways={e['id']:e for e in el if e['type']=='way'}
t=Transformer.from_crs(4326,32649,always_xy=True)
ang=geo['rotation_rad'];c,s=math.cos(ang),math.sin(ang)
X,Y=geo['utm_origin']
def xy(x,y):
 u,v=t.transform(x,y);a=u-X;b=v-Y
 return (round(a*c-b*s,3),round(b*c+a*s,3))
nodes={e['id']:xy(e['lon'],e['lat']) for e in el if e['type']=='node'}
def points(w):return [nodes[i] for i in w['nodes'] if i in nodes]
def at(w):return w.get('tags',{})
camp=Polygon(json.load(open(D/'site.json',encoding='utf8'))['boundary']['points'])

def read(name):return json.loads((D/name).read_text(encoding='utf8'))
site=read('site.json')
g=read('grounds.json')
def geo(p):return Polygon(p['points'],p.get('holes',[]))
def parts(f):
    if f.geom_type=='Polygon':
        if f.area>.055:yield f
    elif hasattr(f,'geoms'):
        for u in f.geoms:yield from parts(u)
def ring(r):return [[round(x,4),round(y,4)]for x,y in list(r.coords)[:-1]]
def patches(f):return [dict(points=ring(q.exterior),holes=[ring(r) for r in q.interiors]) for q in parts(f.simplify(.074))]
def lines(f):
    if f.geom_type=='LineString':
        if f.length>.12:yield f
    elif hasattr(f,'geoms'):
        for u in f.geoms:yield from lines(u)
def layer(k):return unary_union([geo(p) for p in g['layers'][k]])
core=box(-555,-363,512,342)
extent=box(-1210,-1008,1204,1155)
inside=camp.buffer(2.4)
rng=random.Random(202602)
landuse=[];real=[];low=[];boost=[];blue=[];roads=[];paths=[];alleys=[];stripe=[];marks=[];adjacent=[]
for i,w in ways.items():
    pts=points(w);a=at(w)
    if 'highway'in a and len(pts)>=2:
        kind=a['highway']
        if kind in ('steps','construction','services') or float(a.get('layer',0))<0:continue
        ped=kind in ('cycleway','footway','path','pedestrian')
        width={'primary':12,'tertiary':8,'secondary':10,'unclassified':4.5,'trunk':14,'secondary_link':6.8,'residential':5.4,'primary_link':5.5,'service':5.2}.get(kind,3.3 if ped else 5.5)
        line=LineString(pts).intersection(extent)
        for l in lines(line.difference(inside)):
            if not ped and width>=8:
                marks.append((l,width))
            for ls in lines(l.difference(core.buffer(-.09))):
                piece=ls.buffer(width/2,quad_segs=3)
                if ped:paths.append(piece)
                else:roads.append(piece)
                if width>=8:stripe.append([[[round(x,3),round(y,3)] for x,y in ls.coords],width])
    if len(pts)<3 or pts[0]!=pts[-1]:continue
    p=Polygon(pts)
    if not p.is_valid:p=p.buffer(0)
    if p.is_empty or not extent.intersects(p) or p.geom_type!='Polygon':continue
    if 'building' in a and p.area>25 and p.area<23000 and not p.intersects(inside) and extent.contains(p.centroid):
        if p.distance(camp)<36:continue
        level=int(a.get('building:levels') or (rng.choice([1,2,3]) if p.area<280 else rng.choice([4,5,6,6,7])))
        if p.distance(camp)<140:level=min(level,4)
        real.append((p,dict(id=i,floors=level,explicit='building:levels' in a)))
    elif a.get('natural')=='water' and i not in (645821115,645821088):
        blue.append(p)
    elif a.get('landuse') in ('commercial','residential','industrial','construction','farmland','forest','grass','plant_nursery'):
        if not p.intersects(inside) or p.intersection(camp).area<12:
            landuse.append((i,a['landuse'],p.intersection(extent).difference(inside)))
    elif a.get('leisure')=='park' and p.area>2000:
        adjacent.append(p)
for e in el:
    if e['type']!='relation' or e['id']==22944453 or at(e).get('natural')!='water':continue
    seq=[m['ref'] for m in e.get('members',[]) if m['type']=='way' and m['role']=='outer']
    if not seq or not all(k in ways for k in seq):continue
    blue.extend(p for p in polygonize([LineString(points(ways[k]))for k in seq])if extent.intersects(p))
water=layer('water')
new_water=unary_union(blue).intersection(extent).difference(water.buffer(.4)).difference(inside)
fullwater=water.union(new_water)
park=unary_union(adjacent).intersection(extent).difference(inside)
# No arbitrary buildings in the park. Keep all extrapolated housing within its mapped zoning.
inner_road=layer('asphalt')
independent=[];occluded=[]
for p,d in real:
    if p.intersects(fullwater):
        occluded.append(d['id']);continue
    if p.intersects(inner_road):
        p=p.difference(inner_road.buffer(.19))
        d['road_clip']=True
    if p.is_empty or p.geom_type!='Polygon':continue
    for old,tag in independent:
        if p.intersection(old).area>0:
            p=p.difference(old.buffer(.09))
    if not p.is_empty and p.geom_type=='Polygon':independent.append((p,d))
real=independent
primary=unary_union(roads).difference(fullwater.buffer(.6)).difference(inside)
mapped=unary_union([p for p,d in real])
primary=primary.difference(mapped.buffer(.28))
allroad=primary.union(layer('asphalt'))
hard=unary_union([allroad.buffer(3.4),fullwater.buffer(5.15),mapped.buffer(5.4),inside,park])
allpaths=unary_union(paths).union(primary.buffer(1.62)).difference(fullwater.buffer(.54)).difference(inside).difference(mapped)
surface=allpaths.union(layer('walk')).union(layer('asphalt'))
fields=[];est=[];overlay=[]
for i,kind,p in sorted(landuse,key=lambda t:t[2].area):
    if p.area<420:continue
    ground=p.difference(allroad).difference(fullwater.buffer(3.63)).difference(inside)
    if ground.area>70:overlay.append([kind,patches(ground)])
    if kind not in ('residential','commercial','industrial'):continue
    footprint=p.difference(hard)
    rect=list(p.minimum_rotated_rectangle.exterior.coords)
    if len(rect)<4:continue
    theta=math.atan2(rect[1][1]-rect[0][1],rect[1][0]-rect[0][0])
    theta=(theta+math.pi/4)%(math.pi/2)-math.pi/4
    if kind=='residential' and p.area<3300 and footprint.area>540:
        q=max(parts(footprint),key=lambda x:x.area,default=None)
        if q and q.area>390:
            q=q.buffer(-1.37,join_style=2)
            if not q.is_empty and q.geom_type=='Polygon' and not any(h.intersects(q) for h,d in est):est.append((q,dict(zone=i,floors=6,kind=kind)))
        continue
    if p.area<10600 or p.intersection(mapped).area/p.area>.117:continue
    centre=p.centroid
    local=affinity.rotate(p,-theta,origin=centre,use_radians=True)
    x1,y1,x2,y2=local.bounds
    wt,dt=(rng.uniform(32,41),rng.uniform(13.2,19.5)) if kind=='residential' else (rng.uniform(34,52),rng.uniform(19,30))
    floors=rng.choice([6,8,12,18,22,24]) if kind=='residential' else rng.choice([3,4,5,8,9])
    if kind=='industrial':floors=2
    if i==1292676360:floors=21
    elif i==645821128:floors=8
    elif p.distance(camp)<280:floors=min(floors,7)
    if p.intersection(mapped).area>3000:continue
    for x in np.arange(x1+wt*.61,x2,wt+18):
        for y in np.arange(y1+dt*.93,y2,dt+28+floors*.74):
            if rng.random()<.14:continue
            q=affinity.rotate(box(x-wt/2,y-dt/2,x+wt/2,y+dt/2),theta,origin=centre,use_radians=True)
            if not footprint.contains(q) or any(h.intersects(q) for h,d in est):continue
            k=max(1,floors+rng.choice([0,0,-1,1]))
            # This block beyond the trees is only an estimate. The field
            # view shows a short group of towers, with low roofs between.
            if i==1292676360:
                ux,uy=q.centroid.coords[0]
                if uy<536 or 15<ux<108:k=5+int(abs(ux+uy* .453))%5
                else:k+=round(3.6*math.cos(ux*.031+uy*.015))
            est.append((q,dict(zone=i,floors=k,kind=kind)))
blocks=unary_union([p for p,d in real+est])
paving=blocks.buffer(4.16,join_style=2).difference(blocks).difference(allroad).difference(fullwater.buffer(3.52)).difference(inside)
# Generate slotted, discontinuous street tree rows and park groves constrained to dry ground.
for l,w in marks:
    for side in (-1,1):
        off=l.offset_curve(side*(w/2+2.5),quad_segs=3)
        for line in lines(off):
            for j in range(5,int(line.length),10):
                p=line.interpolate(j)
                if p.distance(camp)<4.5 or p.distance(camp)>610:continue
                alleys.append(p)
forbid=unary_union([surface.buffer(.69),blocks.buffer(2.14),fullwater.buffer(4.35),camp.buffer(4.4),paving,box(-474,54,-366,81)])
sh.prepare(forbid)
trees=[];used={}
def plant(p,h,species,spacing):
    x,y=p.x,p.y
    if forbid.intersects(p):return
    i,j=int(x//13),int(y//13)
    if any(math.hypot(x-xx,y-yy)<spacing for a in range(i-1,i+2) for b in range(j-1,j+2) for xx,yy in used.get((a,b),())):return
    used.setdefault((i,j),[]).append((x,y))
    trees.append([round(x,2),round(y,2),round(h,2),species])
for p in alleys:plant(p,rng.uniform(7.2,10.4),0,5.5)
for j in range(2117):
    x,y=rng.uniform(-1165,1170),rng.uniform(-983,1135)
    p=Point(x,y)
    if core.contains(p) or camp.distance(p)<29 or forbid.intersects(p):continue
    if p.distance(park)>12 and rng.random()<.53:continue
    for k in range(rng.randint(6,14)):
        q=Point(x+rng.gauss(0,18),y+rng.gauss(0,16))
        if core.contains(q):continue
        plant(q,rng.uniform(5.7,15.6),rng.randrange(1,5),8.32)
# Soften the transition between the dense campus trees and the coarser
# peripheral groves. Leave open areas in the southern construction lots.
for x,y,h,species in g['trees']:
    if -600<x<550 and -565<y<-275:used.setdefault((int(x//13),int(y//13)),[]).append((x,y))
south=box(-276,-531,460,-303)
edge=[]
offset=len(trees)
for obj,kind,p in landuse:
    if kind not in ('industrial','commercial') or not south.intersects(p):continue
    # Use only the mapped lot as a guide. No invented buildings or roads.
    edge.append(p.buffer(-.43).difference(p.buffer(-5.91)))
    for line in lines(p.buffer(-3.52).boundary):
        for j in range(5,int(line.length)-2,8):
            if rng.random()<.21:continue
            q=line.interpolate(j+rng.uniform(-.64,.64))
            plant(q,rng.uniform(7.1,11.7),0,5.92)
for j in range(153):
    x,y=rng.uniform(-220,433),rng.uniform(-498,-323)
    if math.sin(.033*x-.027*y)+math.cos(.072*y+.017*x)<-.56:continue
    for k in range(rng.randint(3,8)):
        p=Point(x+rng.gauss(0,12.2),y+rng.gauss(0,9.3))
        if south.contains(p):plant(p,rng.uniform(5.57,12.37),rng.randrange(1,5),7.46)
buffers=unary_union(edge).difference(forbid)
assert all(not forbid.contains(Point(x,y)) for x,y,_,_ in trees[offset:])
# Filter only out-of-bounds trees that conflict with previously absent buildings.
excluded=unary_union([blocks.buffer(1.1),new_water.buffer(1.0),primary.buffer(.87)])
out={'omitted_water_conflicts':occluded,'bounds':extent.bounds,'osm':[{**d,'points':ring(p.exterior),'holes':[ring(h) for h in p.interiors]} for p,d in real],
     'estimates':[{**d,**patches(p)[0]} for p,d in est],
     'excludedTrees':[[x,y]for x,y,h,k in g['trees'] if excluded.intersects(Point(x,y))],
     'water':patches(new_water),'lots':overlay,'roads':patches(primary),'walk':patches(allpaths),
     'paving':patches(paving),'trees':trees,'markings':stripe,'lotEdges':patches(buffers),
     'southGroves':len(trees)-offset,
     'credits':'© OpenStreetMap contributors. 校外点景，建筑高度及未标绘街坊的体量为估算。'}
from road_paint import distant
from road_frame import far
outside=far(out)
out['paint']=distant(out,outside)
(D/'district.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('Context',len(real),'mapped outlines;',len(est),'infill blocks;',len(trees),'trees;',len(stripe),'marked roads.')
