"""Derive the finer site geometry and photo registration without touching source data.
Runs with system Python. Only exported local metre coordinates are needed in Blender.
"""
import json,math,sys,random,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely import set_precision
from shapely.geometry import Polygon,LineString,box,Point,shape
from shapely.ops import unary_union
from pyproj import Transformer
from PIL import Image
from site_sections import POOL_CHORD,POOL_TIP,POOL_RADIUS,LIB_AXIS
D=ROOT/'data'
def load(name):return json.loads((D/name).read_text('utf8'))
def write(name,data): (D/name).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def polygon(d):return Polygon(d['points'],d.get('holes',[]))
def pieces(g):
    if g.geom_type=='Polygon':
        if g.area>.003:yield g
    elif hasattr(g,'geoms'):
        for p in g.geoms:yield from pieces(p)
def rings(g):
    def coords(r):return [[round(x,4),round(y,4)] for x,y in list(r.coords)[:-1]]
    return [dict(points=coords(p.exterior),holes=[coords(r) for r in p.interiors]) for p in pieces(g)]
# Anchor poses come from the building axes and perspective in the images.
# DJI compass values are often inconsistent with the avenue/track vanishing point.
# The stitched lake panorama is only a directional reference.
POSES={
 'avenue':('修业大道',(-272.8,63.12,4.3),(-150,63.37,0.57),24.7),
 'track':None,
 'lake':None,
 'zhiguang':('致广楼',(-323.01,60.79,5.043),(-312.621,22.162,4.68),23.76),

}
def register():
    geo=load('campus.geojson')
    trans=Transformer.from_crs(4326,32649,always_xy=True)
    rot=geo['rotation_rad'];c,s=math.cos(rot),math.sin(rot)
    from align_shixin import align
    sx,sy,az=align()
    from align_gate import align as fit_gate
    POSES['gate_east'],gate_settings=fit_gate()
    from align_lake import align as fit_lake
    POSES['lake'],lake_settings=fit_lake()
    from align_field import align as fit_field
    POSES['track'],field_settings=fit_field()
    from align_teaching import register as align_teaching
    teaching=align_teaching()
    POSES.update({k:v[0] for k,v in teaching.items()})
    from align_gym import align as align_gym
    pos,target,lens,roll=align_gym()
    POSES['gym']=('致美楼',pos,target,lens)
    from align_zhixin import align as fit_zhixin
    pos,target,lens,xin_roll=fit_zhixin()
    POSES['zhixin']=('知新楼',pos,target,lens)
    from align_memorial import align as fit_memorial
    pos,target,lens,sculpture_roll=fit_memorial()
    POSES['bust']=('知新楼草坪 · 周震鳞铜像',pos,target,lens)
    for key,face,tag in [('shixin',-90,'西阶南侧'),('shixin_north',-180,'西阶北侧')]:
        rad=math.radians(az+face)
        POSES[key]=('时新楼候选 · '+tag,(sx,sy,1.698),(sx+25*math.sin(rad),sy+25*math.cos(rad),1.698),18.)
    from align_courts import align as align_courts
    POSES.update(align_courts())
    from align_aerial import align as fit_cube
    cube=fit_cube()
    POSES.update({k:v[0] for k,v in cube.items()})
    from align_history import align as align_history
    POSES['motto'],history_settings=align_history()
    from align_track import align as align_track,VIEWS
    POSES.update(align_track())
    from align_lida import align as fit_lida
    lida=fit_lida()
    POSES.update({k:v[0] for k,v in lida.items()})
    from align_library import align as fit_library
    library=fit_library()
    POSES.update({k:v[0] for k,v in library.items()})
    poses={}
    for key,(title,pos,target,lens) in POSES.items():
        path='references/campus_photos/'+key+'.jpg'
        if key in library:path=library[key][1]['path']
        if key in cube:path=cube[key][1]['path']
        elif key.startswith('court'):
            ref={'court':'46_l','court_north':'46_b','court_cross':'46_r','court_lines':'46_f'}[key]
            path='references/panoramas/'+ref+'.jpg'
        if key=='boda_yard':path='references/panoramas/54_r.jpg'
        if key=='academic1_yard':path='references/panoramas/49_l.jpg'
        if key=='service_hall':path='references/panoramas/51_r.jpg'
        if key=='stone_front':path='references/panoramas/47_r.jpg'
        if key=='lida_gate':path='references/panoramas/48_b.jpg'
        if key=='shixin':path='references/panoramas/43_l.jpg'
        if key=='shixin_north':path='references/panoramas/43_b.jpg'
        if key in VIEWS:
            i,side,_=VIEWS[key]
            path=f'references/panoramas/{i}_{side}.jpg'
        with Image.open(ROOT/path) as im:
            raw=im.info.get('xmp',b'')
            exif=im.getexif().get_ifd(34665)
            pose=dict(title=title,path=path,size=im.size,pos=pos,target=target,lens=lens,
                      focal_35mm=exif.get(41989),kind='照片透视估计')
            if b'drone-dji:GpsLatitude' in raw:
                meta={k.split('}')[-1]:v for o in ET.fromstring(raw.decode('utf8').strip().rstrip(chr(0))).iter() for k,v in o.attrib.items()}
                x,y=trans.transform(float(meta['GpsLongitude']),float(meta['GpsLatitude']))
                x-=geo['utm_origin'][0];y-=geo['utm_origin'][1]
                pose.update(kind='航拍初值与地物校正' if key!='lake' else '拼接航拍，仅供方位对照',
                   dji_xyz=[round(c*x-s*y,3),round(s*x+c*y,3),float(meta['RelativeAltitude'])],
                   yaw_pitch=[float(meta['GimbalYawDegree']),float(meta['GimbalPitchDegree'])],
                   gps_status=meta.get('GpsStatus','未知'),captured=exif.get(36867))
            if key in lida:pose.update(lida[key][1])
            if key in teaching:pose.update(teaching[key][1])
            if key in cube:pose.update(cube[key][1])
            elif key.startswith('court'):pose['kind']='旧全景 46，按篮板、篮圈与中圈推估，现状和标高待核'
            if key=='zhiguang':pose.update(roll_degrees=.222,kind='按北立面、门廊与双环绿篱的可见边界估计')
            if key=='gym':pose.update(roll_degrees=roll,kind='校方照片 20 处地物与等效焦距联合拟合，尺寸为估算')
            if key=='zhixin':pose.update(roll_degrees=xin_roll,kind='南立面与两侧楼梯间共 29 处特征，结合广角照片的等效焦距估算')
            if key=='bust':pose.update(roll_degrees=sculpture_roll,kind='以知新楼南立面 24 处特征和铜像、铺装 14 处特征推估，位置、高差待核')
            if key=='gate_east':pose.update(gate_settings)
            if key in VIEWS:pose['kind']=f'校方旧全景 {i}_{side}，四面共享站点，按田径场、楼角或廊柱拟合方向和视点'
            if key.startswith('shixin'):pose['kind']='旧全景 43，按图书馆北侧及入口墙角联合拟合。位置仍待核实'
            if key=='lake':pose.update(lake_settings)
            if key=='track':pose.update(field_settings)
            if key=='motto':pose.update(history_settings)
            if key in library:pose.update(library[key][1])
            poses[key]=pose
    from fieldwork import register as field_stations
    field_stations(poses)
    write('photo_poses.json',poses)

def gate_paving():
    # At the outer chord the red bands turn west and finish in the
    # column bases. The east chord continues into the pale paving.
    from site_sections import (GATE_ARC_X as x,GATE_AXIS as y,GATE_ARCS,GATE_WALKS,
        GATE_X,GATE_END,GATE_SOUTH,GATE_NORTH)
    bounds=box(GATE_X,GATE_SOUTH,GATE_END,GATE_NORTH)
    discs=[Point(x,y).buffer(r,quad_segs=96) for r,w in GATE_ARCS]
    # Concentric chords at the same stations. Buffering the polygonal
    # outlines produces hundreds of extremely small corner fillets.
    inset=[Point(x,y).buffer(r+w*.5,quad_segs=96).difference(
        Point(x,y).buffer(r-w*.5,quad_segs=96)) for r,w in GATE_ARCS]
    r,R=(a[0] for a in GATE_ARCS)
    gate,dy1,dy2=GATE_WALKS
    west=x-math.sqrt(R**2-gate**2)
    east=x+2.57
    d=math.sqrt(R**2-(east-x)**2)
    for s in (-1,1):
        def strip(points,w):
            return LineString([(a,y+b*s)for a,b in points]).buffer(w*.5,cap_style=2,join_style=2)
        inset.extend([strip([(GATE_X,gate),(west+.018,gate)],.457),
                      strip([(GATE_X,dy1),(GATE_END,dy2)],.321),
                      strip([(x+1.777,math.sqrt(r*r-1.777**2)),(east,d),(GATE_END,d+1.521)],.427),
                      strip([(x+5.717,math.sqrt(r*r-5.717**2)),(GATE_END,15.085)],.398)])
    band=unary_union(inset).intersection(bounds)
    # The wedge between the outer arc and the plaza edge is filled
    # below the join. Clip the boundary to the same diagonal inlay.
    wing=Polygon([(east,y-d),(GATE_END,y-d-1.521),(GATE_END,y+d+1.521),(east,y+d)])
    outer=discs[1].union(wing)
    areas={'redInlay':band,
           'arcStone':bounds.intersection(outer).difference(discs[0]).difference(band),
           'stoneFan':bounds.intersection(discs[0]).difference(band),
           'goldPave':bounds.difference(outer).difference(band)}
    return {m:rings(set_precision(g,.0001)) for m,g in areas.items()}

def plaza():
    from plaza_fit import measure
    # Reading the pink walks back onto a horizontal plane through the plaza.
    bed=Polygon([(190,50.56),(243.5,51.45),(243.5,72.55),(190,73.44)])
    # The path elbows were read back through the photo camera at Z=.17 m.
    # The two long hedges have locally worn, unplanted margins beside the walks.
    left=LineString([(188,54.18),(201.86,54.42),(207.12,60.26),
                     (225.45,60.34),(231.27,55.75),(245.4,55.68)])
    right=LineString([(188,66.64),(208.78,66.7),(213.7,64.34),
                      (230.22,64.21),(235.21,68.65),(245.6,68.59)])
    cross=LineString([(229.52,57.12),(221.77,64.32)])
    walks=unary_union([p.buffer(.73,cap_style=2,join_style=2) for p in (left,right,cross)]).intersection(bed)
    field=bed.difference(walks.buffer(.085,join_style=2))
    burgundy=LineString([(188,70.88),(209.66,69.99),(216.21,66.7),
        (222.5,66.91),(228.92,70.62),(245,70.83)]).buffer(.613,join_style=2)
    # Low boxwood band follows the fork and the foot of the central planting.
    edge=bed.difference(bed.buffer(-1.58,join_style=2))
    bare=LineString([(189,52.81),(201.44,53.03),(207.78,58.63),
         (223.7,58.58),(230.48,54.13),(245,54.07)]).buffer(.784,join_style=2)
    bare=bare.union(LineString([(230.98,62.96),(235.92,67.35),(245,67.41)]).buffer(.478,join_style=2))
    bare=bare.intersection(field)
    field=field.difference(bare)
    burgundy=field.intersection(burgundy)
    lime=unary_union([right.buffer(2.4,join_style=2),cross.buffer(2.02,join_style=2),
                     left.buffer(1.65,join_style=2).intersection(box(224,56.07,246,62.31))])
    lime=field.intersection(lime).difference(burgundy)
    edge=field.intersection(edge).difference(lime).difference(burgundy)
    centre=field.difference(unary_union([lime,edge,burgundy]))
    parts={'rosePave':walks,'wine':burgundy,'chartreuse':lime,'borderLeaf':edge,'soil':bare,'boxLeaf':centre}
    # Reserve a footprint at the path edges for the paired bins and sign lights.
    bins=[(229.41,55.236),(234.524,69.283),(197,52.65),(211.39,67.55)]
    lights=[(242.36,56.98),(242.36,66.27)]
    footings=unary_union([box(x-.328,y-.327,x+.328,y+.327) for x,y in bins]+
                         [box(x-.134,y-.333,x+.134,y+.333) for x,y in lights])
    # Keep a narrow joint over the shared soil bed. Shrubs overhang it.
    parts={k:set_precision(v if k=='rosePave' else v.difference(footings).buffer(-.009,join_style=2),.0001)
           for k,v in parts.items()}
    # Each patch is a cut hedge with individually tilted clusters at its surface.
    pool=Point(POOL_TIP-POOL_RADIUS,LIB_AXIS).buffer(POOL_RADIUS,quad_segs=64)
    pool=pool.intersection(box(POOL_CHORD,44,POOL_TIP+1,80))
    return {'gate_paving':gate_paving(),'outline':rings(bed)[0], 'patches':{k:rings(v) for k,v in parts.items()},
            'bins':bins,'lights':lights,
            'trees':measure(load('photo_poses.json')['library_east']),
            'pool':rings(pool)[0]}

def create():
    register()
    fine=plaza()
    lib=next(b for b in load('buildings.json') if b['kind']=='library')
    shell=polygon(lib)
    # Recess above the west landing, beneath the existing lintel grid.
    main=shell
    shell=main.difference(box(60,49.98,75.95,74.02))
    fine['library']={'upper':rings(shell),'parapets':rings(shell.difference(shell.buffer(-.226,join_style=2))),
                     'coping':rings(shell.buffer(.048,join_style=2).difference(shell.buffer(-.257,join_style=2))),
                     'patio':rings(Polygon(lib['holes'][0]).buffer(-1.9,join_style=2))}
    write('detail_site.json',fine)
    print('Registration and plaza ready.',len(fine['trees']),'tree pits')
if __name__=='__main__':create()
