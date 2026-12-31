"""Render a publication-size SVG and PNG campus plan from the same XY as Blender.

Run with system Python after prepare_data.py and grounds.py. All artwork is
local SVG geometry. The Chromium session is offline and uses installed fonts.
"""
from pathlib import Path
from html import escape
import json, random, sys, hashlib
from math import pi, sin, cos, atan2
from site_sections import MOTTO_XY,LIDA_AXIS,LIDA_LANE,LIDA_GRID,HE_XY,BOOK_XY,MEDIAN,XIN_BEDS,curve_points,BED_RADII,COURTS,WEST_COURTS,NORTH_STAIR,SIDE_ACCESS,COURT_DRAIN,BADMINTON,court_dims,PRACTICE_NETS,FOOTBALL,TOWER,PAVILION,BRIDGE,GARDEN_RINGS,GUANG_COURT,GUANG_PAVING,GUANG_FLOWER,ISLAND,CLASSROOMS,oval_geometry
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from shapely.geometry import Polygon, Point

def load(name):
    return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))

bs = load('buildings.json')
site = load('site.json')
grounds = load('grounds.json')
bank = load('bank.json')
detail = load('detail_site.json')
layers = grounds['layers']
features = load('campus.geojson')['features']
W,H=4320,2520
LX,LY,RX,RY=957,68,4252,2452
OX,OY,S=2694,1260,3.57
ink,green,orange='#1A3634','#205949','#AF5439'
muted,sep,paper='#556862','#95A79C','#FBF9F1'
pal={
    'academic':'#B86348','library':'#8A402D','service':'#969787',
    'dorm':'#477583','canteen':'#B3883F','gym':'#247366',
    'water':'#ABCFD4','green':'#BCD2A9','court':'#76AE96',
}
items=[]
put=items.append
def text(x,y,t,size,fill=ink,bold=500,align='start',tracking=0,halo=None,rotation=0,extra=''):
    attrs=f'paint-order="stroke" stroke="{halo}" stroke-width="{max(3,size*.218):.2f}" stroke-linejoin="round"' if halo else ''
    put(f'<text transform="translate({x:.1f} {y:.1f}) rotate({rotation})" font-size="{size}" font-weight="{bold}" text-anchor="{align}" letter-spacing="{tracking}" fill="{fill}" {attrs} {extra}>{escape(t)}</text>')

def rect(x,y,w,h,col,extra=''):
    put(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" {extra}/>')
def line(x,y,X,Y,col=ink,width=2,extra=''):
    put(f'<path d="M{x:.1f} {y:.1f}L{X:.1f} {Y:.1f}" fill="none" stroke="{col}" stroke-width="{width}" {extra}/>')
def circ(x,y,r,col,extra=''):
    put(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{col}" {extra}/>')
def pt(x,y):
    return OX+S*x,OY-S*y
def box(x1,y1,x2,y2,col,extra=''):
    rect(*pt(x1,y2),(x2-x1)*S,(y2-y1)*S,col,extra)
def path(p,holes=None):
    return ' '.join('M'+' '.join('%.1f,%.1f'%pt(x,y) for x,y in ring)+'Z' for ring in [p,*(holes or [])])
def poly(obj,col,stroke='none',width=1,extra=''):
    d=path(obj['points'],obj.get('holes',[]))
    put(f'<path d="{d}" fill="{col}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round" {extra}/>')
def area(p,col,stroke='none',width=1,extra=''):
    poly({'points':p},col,stroke,width,extra)
def symbol(x,y,textval,size=27,col=ink,halo=paper,rot=0,bold=650,spacing=.8):
    xx,yy=pt(x,y)
    text(xx,yy+size*.35,textval,size,col,bold,'middle',spacing,halo,rot)
def main_head(mono):
    put(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, Microsoft YaHei, Noto Sans CJK SC, sans-serif">')
    from project_version import VERSION
    put(f'<title>湖南生物机电职业技术学院 东湖校区 · {VERSION}</title>')
    put(f'<defs><clipPath id="map"><rect x="{LX}" y="{LY}" width="{RX-LX}" height="{RY-LY}"/></clipPath>')
    put('<pattern id="ripples" width="71" height="28" patternUnits="userSpaceOnUse"><path d="M0 1H25M40 15H58" stroke="#E1F0EE" stroke-width="1.8" opacity=".64"/></pattern>')
    put('<pattern id="estimate" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 0L14 14 M-7 7L7 21 M7 -7L21 7" stroke="#F8EFD7" stroke-width="4" opacity=".47"/></pattern></defs>')
    rect(0,0,W,H,paper)
    line(76,69,879,69,ink,5)
    line(76,69,218,69,orange,6)
    text(76,167,'湖南生物机电职业技术学院',53,ink,700,tracking=1.1)
    text(71,327,'东湖校区',117,green,700,tracking=2.8)
    text(590,318,'白模索引' if mono else '总平面图',57,ink,650,tracking=4)
    text(78,405,'DONGHU  CAMPUS     /     '+('BUILDING  INDEX' if mono else 'SITE  PLAN'),29,muted,600,tracking=4.8)
    text(877,406,VERSION,27,muted,600,'end',1.5)
    line(76,468,879,468,sep)

def library_sketch():
    """Elevation of the library facing the east gate, in the drawing margin."""
    put('<g id="library-elevation">')
    terr,deep,glass='#C57C5E','#824B38','#425E62'
    for x in (166,598):
        rect(x,561,188,278,terr)
        rect(x+5,622,178,200,'#F0CDAB')
        for j in range(6):
            for i in range(4):
                u=x+24+i*41
                rect(u,626+32*j,15,20,glass)
                line(u+1,632+32*j,u+15,632+32*j,'#9EAE9F',1.7)
        for i in range(5):
            rect(x+5+i*40,617,11,211,terr)
        for j in range(9):
            rect(x+18+j*17,577,11,28,paper)
        for j in (0,4,9):
            rect(x+14+j*16,574,7,34,deep)
        rect(x,555,188,7,deep)
        rect(x+7,822,174,17,deep)
    rect(354,584,244,256,deep)
    for j in range(4):
        rect(354,611+j*38,244,20,glass)
        for i in range(17):
            rect(355+i*14,611+j*38,1,20,'#A8BCBA')
        rect(354,631+j*38,244,15,terr)
    rect(368,758,214,81,'#9B5E47')
    rect(380,772,190,67,'#254544')
    for i in range(9):rect(389+i*21,773,2,66,'#577577')
    for j in range(4):rect(360-j*4,838+j*5,232+j*8,4,'#A48969')
    for x in [108,146,805,849]:
        h=75+(x%10)*4
        circ(x,828-h,26,'#BECBA9')
        circ(x-15,854-h,25,'#9CB495')
        circ(x+11,855-h,29,'#A4B89A')
        line(x,832-h,x,857,green,3)
        line(x,875-h,x+21,850-h,green,3)
        line(x,889-h,x-19,867-h,green,3)
    line(76,858,878,858,green,3)
    text(476,928,'图书馆东立面示意',27,muted,500,'middle',4.2)
    put('</g>')

def legend():
    library_sketch()
    text(76,1063,'用地与建筑',40,ink,700)
    text(875,1063,'LEGEND',24,muted,600,'end',4)
    line(76,1096,878,1096,sep,1.8)
    labels=[
        ('academic','教学与实训'), ('library','图书馆'),
        ('dorm','学生公寓'), ('gym','体育馆'),
        ('canteen','餐饮服务'), ('service','其他配套'),
        ('green','校园绿地'), ('water','水域'),
        ('court','室外运动场'), ('road','车行道路'),
        ('boundary','校园边界'), ('estimate','待现场复核'),
    ]
    for i,(cat,t) in enumerate(labels):
        x,y=78+(i%2)*427,1184+(i//2)*92
        if cat=='boundary':
            line(x,y-12,x+63,y-12,green,4,'stroke-dasharray="11 6"')
        else:
            rect(x,y-32,64,39,pal.get(cat,'#AAB9B9' if cat=='road' else '#888477'))
            if cat=='estimate':rect(x,y-32,64,39,'url(#estimate)')
        text(x+93,y,t,35,ink,550)
    text(76,1795,'图纸说明',40,ink,700)
    text(875,1795,'NOTES',24,muted,600,'end',4)
    line(76,1830,878,1830,sep,1.8)
    for i,t in enumerate(['校界及 66 项建筑取自公开地图。','东门、景观湖与新公寓参照 2024 批后总图。','斜线标出楼名待核或按规划重建的建筑。','树冠及局部铺装为估计。仅供展示与复核。']):
        text(78,1904+62*i,t,32,ink,500)
    line(76,2174,878,2174,ink,2.5)
    text(78,2249,'长沙市 · 芙蓉区',32,green,650)
    text(877,2249,'2026',34,green,650,'end',3)

def white_index():
    text(76,534,'白模编号与 OSM 要素编号',35,ink,700)
    for j,rec in enumerate(bs):
        x,y=77+(j//34)*410,606+(j%34)*46
        i=rec['id']
        text(x,y,'%02d'%(j+1),24,orange,700)
        text(x+49,y,str(i) if i>0 else '批后图 -10',23,ink,550)
        name=rec['name'].split('（')[0]
        text(x+196,y,name or '—',min(23,187//max(1,len(name))),muted)
    line(76,2175,878,2175,ink,2)
    text(76,2248,'斜线表示楼名或竣工情况待核，详见楼栋表。',31,muted,550)

def common_note():
    text(78,2336,'底图  © OpenStreetMap contributors  ·  ODbL',26,muted,500)
    text(78,2396,'www.openstreetmap.org/copyright',24,muted,500,tracking=.7)
    line(76,2452,878,2452,ink,3)

def training_entrance():
    # The west wall uses the same local coordinates as shixin.access.
    from site_sections import (SHIXIN_RAMP,SHIXIN_STEP_U,SHIXIN_FOOT,
                               SHIXIN_STAIR,shixin_rail)
    from training_yard import SPURS,ANNEX,EDGE,LOBBY
    from math import hypot
    put('<g id="training-west">')
    area(LOBBY,'#DFD9C7')
    a,b,c,d=EDGE
    box(a,c,b,d,'#B5B6AF')
    area(ANNEX,'#939989','#F3EBDC',.8)
    area(ANNEX,'url(#estimate)')
    for p in SPURS:circ(*pt(*p),1.18,'#574738')
    coords=next(b['points'] for b in bs if b['id']==1318426240)
    a,b=coords[-1],coords[0]
    length=hypot(b[0]-a[0],b[1]-a[1])
    c,s=(b[0]-a[0])/length,(b[1]-a[1])/length
    def pos(u,d):
        return a[0]+c*(u+length/2)+s*d,a[1]+s*(u+length/2)-c*d
    def edge(t,side,inner=False):
        u=SHIXIN_STEP_U*(1-t)+side*SHIXIN_RAMP if inner else shixin_rail(side,t)+side*.067
        return pos(u,SHIXIN_FOOT*(1-t)+2.687*t)
    area([edge(0,-1),edge(0,1),pos(SHIXIN_STAIR,0),pos(-SHIXIN_STAIR,0)],'#EDE5D8')
    put('<g id="west-stair">')
    for i in range(17):
        for side in (-1,1):line(*pt(*edge(i/17,side)),*pt(*edge(i/17,side,True)),'#9D917F',.47)
    put('</g>')
    area([edge(t,side,True) for t,side in [(0,-1),(0,1),(1,1),(1,-1)]],'#F7EBD4','#928B77',.68)
    for sign in (-1,1):circ(*pt(127.91,176.691+5.035*sign),.864*S,'#7F994E')
    put('</g>')

def teaching_forecourts():
    from site_sections import SERVICE_LAWN,SERVICE_STEPS,SERVICE_SLAB,SERVICE_ANGLE,service_threshold
    from approach_plan import ACADEMICS,READOUT,BEDS,BOARDS
    from service_detail import CASE_X,CASE_Y,CASE_WIDTH,CASE_PITCH,CASE_DEPTH,BOARD_X,BOARDS as POSTERS
    put('<g id="teaching-forecourts">')
    area(SERVICE_LAWN,'#A9BB7B')
    w,d,_=SERVICE_SLAB
    c,s=cos(SERVICE_ANGLE),sin(SERVICE_ANGLE)
    put('<g id="service-slabs">')
    for i,(x,y) in enumerate(SERVICE_STEPS,1):
        area([(x+u*w*c/2-v*d*s/2,y+u*w*s/2+v*d*c/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],
             '#F9F5E3','#807757',.19,f'data-slab="{i}"')
    put('</g>')
    area([p[:2] for p in service_threshold()],'#EFEBD6')
    for i in range(3):
        x=CASE_X+i*CASE_PITCH
        box(x,CASE_Y,x+CASE_WIDTH,CASE_Y+CASE_DEPTH,'#748675')
    for a,b in POSTERS:line(*pt(BOARD_X,a),*pt(BOARD_X,b),'#90574C',1.66)
    for (x,y),(u,v) in BOARDS:line(*pt(x,y),*pt(u,v),'#92534C',1.99)
    for p in READOUT:circ(*pt(*p),1.26,ink)
    for x,y,w,d in [*BEDS,*[(x,y,1.36,1.58) for x,y in ACADEMICS]]:
        box(x-w/2,y-d/2,x+w/2,y+d/2,'#8AA06A','stroke="#947752" stroke-width=".9"')
    put('</g>')

def cross_passage():
    from site_sections import PLAZA_GRADE,PLAZA_LEFT,PLAZA_RIGHT
    put('<g id="east-cross-passage">')
    for i,((a,_),(b,_)) in enumerate(zip(PLAZA_GRADE,PLAZA_GRADE[1:])):
        box(PLAZA_LEFT,a,PLAZA_RIGHT,b,'#C4BB9F' if i!=1 else '#D6D0BD',
              'stroke="#A89879" stroke-width=".56"')
    put('</g>')

def entrance_square():
    # These outlines, tree pits and beds share the Blender input files.
    put('<g id="library-plazas">')
    from site_sections import GATE_X,GATE_PIER,GATE_ROOM,GATE_PITS,GATE_TABLET,GATE_RAILS,GATE_BEDS,GATE_TRIM
    from site_sections import GATE_AXIS as gy,GATE_STONE as sx,room_plan
    for mat,shade in [('goldPave','#F1D5A8'),('stoneFan','#E9DBC3'),('arcStone','#EDD2AF'),('redInlay','#A95845')]:
        for area0 in detail['gate_paving'][mat]:poly(area0,shade)
    put('<g id="gate-pits">')
    for x,y,_ in GATE_PITS:
        box(x-1.1945,y-1.2065,x+1.1945,y+1.2065,'#A66E49')
        circ(*pt(x,y),5.31,'#748B4E')
    put('</g>')
    put('<g id="east-gate-beds">')
    for a,b,y,_ in GATE_BEDS:
        box(a,y-1.176,b,y+1.176,'#BC9D6C')
        box(a+.178,y-.935,b-.178,y+.935,'#879F54')
    for x,y,_ in GATE_TRIM:circ(*pt(x,y),2.76,'#51743D')
    put('</g>')
    put('<g id="east-gate-rails">')
    for x,y,_,length,n in GATE_RAILS:
        line(*pt(x,y),*pt(x+length,y),'#6C5C50',1.84)
        for i in range(n+1):
            q=x+length*i/n
            box(q-.405,y-.405,q+.405,y+.405,'#9C5740')
    put('</g>')
    x,d,_=GATE_TABLET
    box(x-.92,gy-d,x+.76,gy+d,'#905744')
    put('<g id="gate-walls">')
    for sign in (-1,1):area(room_plan(sign),orange,paper,.82)
    put('</g>')
    for sign in (-1,1):
        for d in (11.98,15.27,30.45):
            line(*pt(119,62+sign*d),*pt(GATE_X,62+sign*d),'#CCA785',1.25)
        for x in [p[0]+3.86 for p in detail['trees'][::4]]:
            line(*pt(x,62+sign*13.65),*pt(x,62+sign*29.35),'#CCBCA2',.65)
        d,w,_=GATE_ROOM
        q,u,_=GATE_PIER
        y=gy+sign*q
        box(GATE_X-u*.5,y-u*.5,GATE_X+u*.5,y+u*.5,orange)
        line(*pt(GATE_X,gy),*pt(GATE_X,gy+sign*(d-w*.5)),orange,3.24)
    poly(detail['outline'],'#D3C8A2')
    for key,shade in [('rosePave','#FFEDDB'),('borderLeaf','#63855F'),('wine','#965747'),('chartreuse','#CEBC68'),('boxLeaf','#8AA05E'),('soil','#9E855A')]:
        for patch in detail['patches'][key]:poly(patch,shade)
    for y in (55.2,68.8):box(137.05,y-4.44,145.55,y+4.44,'#924E43')
    cross_passage()
    training_entrance()
    put('<g id="tree-pits">')
    for x,y in detail['trees']:
        circ(*pt(x,y),1.86*S,'#BDA375')
        circ(*pt(x,y),1.48*S,'#778D51')
    put('</g>')
    put('<g id="inscription-stone">')
    for r,c in [(BED_RADII[1]-.24,'#D3AA76'),(BED_RADII[0]+.083,'#7B9C5D')]:circ(*pt(sx,gy),r*S,c)
    for i in range(8):
        a=(i+.5)*pi/4
        area([(sx+r*cos(a+t),gy+r*sin(a+t)) for r,s in [(BED_RADII[1]-.31,1),(BED_RADII[0]+.29,-1)] for t in [s*(j*.062-.248) for j in range(9)]],'#536D3B')
    box(sx-1.128,gy-6.412,sx+1.174,gy+6.342,'#FEF5D7')
    put('</g>')
    box(23,44,68.59,80,'#F8EDDA')
    from site_sections import (WEST_TOPIARY,WEST_BED,WEST_PANELS,POOL_STONES,
        POOL_COLUMNS,POOL_COLUMN_X,WEST_FLIGHTS,WEST_TREAD,WEST_LANDING,
        WEST_HALF,WEST_POTS,POOL_TIP,POOL_RADIUS)
    for x,y in WEST_TOPIARY:
        w,d=WEST_BED
        box(x-w/2,y-d/2,x+w/2,y+d/2,'#894F48')
        box(x-w/2+.97,y-d/2+.97,x+w/2-.97,y+d/2-.97,'#A4BA7D')
    for s in (-1,1):
        strip=[(POOL_TIP-POOL_RADIUS+r*cos(t),62+s*r*sin(t))
               for r,indices in ((POOL_RADIUS+.28,range(21)),(POOL_RADIUS+2.83,range(20,-1,-1)))
               for seq in indices for t in [.28+seq*.0406]]
        area(strip,'#759258')
    poly(detail['pool'],'#73ABB5','#79938C',1.61)
    for x,y in POOL_STONES:circ(*pt(x,y),.304*S,paper)
    for d,h in POOL_COLUMNS:
        for s in (-1,1):circ(*pt(POOL_COLUMN_X,62+s*d),.298*S,'#60594F')
    for x,w in WEST_PANELS:
        h=.4485*w
        box(x-h,62-h,x+h,62+h,'#CEAC7D')
        for s in (-1,1):
            area([(x,62),(x+s*h,62-h),(x+s*h,62+h)],'#75847A')
            area([(x-w*.5,62+s*w*.5),(x+w*.5,62+s*w*.5),(x,62+s*w*.985)],'#75847A')
    for x,y,z in WEST_POTS:box(x-1.246,y-.79,x+1.246,y+.79,'#899258')
    for i in range(WEST_FLIGHTS):
        x=WEST_TREAD+i*(WEST_LANDING-WEST_TREAD)/WEST_FLIGHTS
        line(*pt(x,62-WEST_HALF),*pt(x,62+WEST_HALF),'#AB937E',.56)
    put('</g>')

def waterfront():
    put('<g id="lakeside">')
    for key,m in [('trailStone','#FAF6E5'),('shoulder','#BAAC91'),('blue','#257A99'),('decks','#EDF2EC')]:
        for patch in bank[key]:poly(patch,m,'#8CA095',.89)
    area([(-458,57),(-452,58),(-451.8,68.7),(-456,70.4),(-460,69),(-460,59)],'#E9DCC0')
    from gate_stations import BRIDGE_APRON,BRIDGE_CROSS,BRIDGE_POSTS
    area(BRIDGE_APRON,'#E9DCC0')
    area(BRIDGE_CROSS,'#A7AFB4')
    for x,y in BRIDGE_POSTS:
        area([(x+.429*cos(i*pi/4),y+.429*sin(i*pi/4)) for i in range(8)],paper,'#748283',.63)
    (x,y),(u,v)=BRIDGE
    a=atan2(v-y,u-x)
    def bridge_side(t,sign):
        w=sign*(3.42+.95*cos(pi*t)**4)
        return x+t*(u-x)-w*sin(a),y+t*(v-y)+w*cos(a)
    area([bridge_side(i/48,sign) for sign in (1,-1) for i in (range(49) if sign>0 else range(48,-1,-1))],paper,'#6C867B',2.13)
    for i in range(2,49,3):line(*pt(*bridge_side(i/48,1)),*pt(*bridge_side(i/48,-1)),'#E2D5B9',.92)
    from gate_stations import LOCAL_X,rectangle,GATE_SOUTH as sw,GATE_NORTH as nw,world
    put('<g id="west-gateway">')
    area([world((LOCAL_X+dx,y)) for dx,y in [(-3.42,71.874),(-1.412,71.874),(-1.412,73.874),
          (1.412,73.874),(1.412,71.874),(3.42,71.874),(3.42,81.36),(-3.42,81.36)]],'#537584')
    area(rectangle(LOCAL_X,(sw+nw)/2,3.37,nw-sw),orange)
    for yy,w,d in ((53.881,3.045,5.756),(60.3,2.53,.958),(68.57,2.53,.958),(72.81,2.97,2.35)):
        area(rectangle(LOCAL_X,yy,w,d),'#884839')
    put('</g>')
    put('</g>')

def gardens():
    put('<g id="old-gardens">')
    inner,outer,edge=GUANG_PAVING
    from plaza_stations import (GUANG_AXIS_RATIO,GUANG_BLOCK,GUANG_DARK,GUANG_SAGO,GUANG_POT_R,
            GUANG_POT_ASPECT,border,EAST_PATCH,WEST_PATCH,BAMBOO_EDGE,WEST_EDGE,apron)
    for r,col in [(edge,'#A69989'),(GUANG_DARK,'#EAE0CC')]:
        circ(*pt(*GUANG_COURT),S*r,col)
    for r,col in [(outer,'#A48F74'),(outer-GUANG_BLOCK,paper),(inner,'#EAE0CC')]:
        area([border(r,j*pi/60)[:2] for j in range(120)],col)
    area(apron(),'#D9D3C4')
    from gym_geometry import northwest,paving_north,paving_west,forecourt_paint,island_stripe
    put('<g id="gym-north-approach">')
    area(paving_west(),'#C8BCAB')
    area(paving_north(),'#A2AAA9')
    area(northwest(),'#96B181')
    for a,b,w in forecourt_paint():
        line(*pt(*a),*pt(*b),'#F5F0E8',max(.51,round(S*w,2)))
    edge_marks=island_stripe()
    for a,b in zip(edge_marks,edge_marks[1:]):line(*pt(*a),*pt(*b),'#F9F7EB',.63)
    put('</g>')
    for band in (BAMBOO_EDGE+EAST_PATCH,WEST_EDGE+WEST_PATCH[::-1]):
        area(band,'#96B181')
    from site_sections import GUANG_HEDGE
    from plaza_stations import sign_lawn
    area(sign_lawn(),'#B0C58C','#9BAE83',.64)
    for a,b in zip(GUANG_HEDGE,GUANG_HEDGE[1:]):line(*pt(*a),*pt(*b),'#76924D',1.03*S)
    circ(*pt(-308.648,34.407),S*.448,'#B47335')
    gx,gy=GUANG_FLOWER
    from plaza_stations import planter_profile
    area([planter_profile(j*pi/24) for j in range(48)],'#92523E')
    circ(*pt(*GUANG_SAGO[:2]),S*1.37,'#537641')
    for x,y in GARDEN_RINGS:
        for r,col in [(GUANG_POT_R,'#B19873'),(3.958,'#688842'),(1.76,'#DAC295')]:
            area([(x+r*cos(t*pi/40),y+GUANG_POT_ASPECT*r*sin(t*pi/40))for t in range(80)],col)
    for x in (-330.22,-307.91):
        box(x-8.35,132.58,x+8.35,138.66,'#77925B')
        box(x-7.8,133.25,x+7.8,137.99,'#ABBE78')
    box(*LIDA_LANE,'#ADBCB6')
    from xin_court import layout as xin_layout
    approach=xin_layout(bs)
    saved_court=json.loads((ROOT/'reports/道路分区与连通.json').read_text('utf8'))['知新楼前坪']
    area(saved_court['接道和前坪轮廓'],'#C8C6B9')
    area(approach['门廊及台阶'],'#CCBBA9')
    for xy in approach['石球']:circ(*pt(*xy),S*.264,'#76736C')
    for x,y,w,d in CLASSROOMS:
        box(x-w/2,y-d,x+w/2,y,'#B0BFB8')
        for s in (-1,1):
            if x==LIDA_AXIS:
                xx=x+s*9.4
                box(xx-5,84.12,xx+5,87.78,'#799452')
            elif x<-100 and x not in (-323.768,-219.773):
                xx=x+s*(w/2+3.143)
                box(xx-2.88,y-6.28,xx+2.88,y-4.52,'#799452')
    teaching_forecourts()
    a,b,d=LIDA_GRID
    box(LIDA_AXIS-d*.5,a,LIDA_AXIS+d*.5,b,'#D3B560')
    box(LIDA_AXIS-d*.5+.31,a+.31,LIDA_AXIS+d*.5-.31,b-.31,'#B0BFB8')
    for k in range(5):
        for side in (-1,1):
            line(*pt(LIDA_AXIS-side*d*.5,a+(b-a)*k/5),*pt(LIDA_AXIS+side*d*.5,a+(b-a)*(k+1)/5),'#F9D583',.76)
    circ(*pt(*HE_XY),S*.95,'#DCBF87')
    circ(*pt(*BOOK_XY),S*1.13,'#B04434')
    area(ISLAND,'#A6C588','#829567',1.44)
    for points,width,height in MEDIAN:
        chain=curve_points(points)
        for a,b in zip(chain,chain[1:]):line(*pt(*a),*pt(*b),'#90545B',width*S)
    for x0,x1,y0,y1 in XIN_BEDS:
        box(x0,y0,x1,y1,'#84A55F')
        box(x0,y0,x1,y0+.67,'#587439')
    from site_sections import XIN_LAWN,ZHOU_XY,ZHOU_PAVING,LAWN_SIGN
    area(XIN_LAWN,'#A0B872','#A99773',.89)
    box(*ZHOU_PAVING,'#EFE1CB')
    x,y=ZHOU_XY
    box(x-.765,y-1.059,x+.765,y+1.059,'#74523F')
    x,y=LAWN_SIGN
    box(x-.24,y-2.37,x+.24,y+2.37,'#EDE6DA')
    circ(*pt(*MOTTO_XY),10,'#C68E65')
    for r,col in [(6.91,'#DFD5B6'),(5.62,'#847C66'),(4.99,paper),(1.9,'#97866B')]:
        circ(*pt(*TOWER),S*r,col)
    box(193,-99.05,227,-94.95,'#967F83')
    for x in range(194,228,3):line(*pt(x,-99.05),*pt(x,-94.95),'#E6D5B8',1.83)
    put('</g>')

def sports():
    put('<g id="athletics">')
    from gym_geometry import forecourt_paint
    for p,q,w in forecourt_paint():line(*pt(*p),*pt(*q),paper,max(w*S,.93))
    x,y,r,straight,lane=oval_geometry(site['track']['points'])
    def oval(radius):
        return [(x+radius*cos(angle),y+side*straight+radius*sin(angle)) for side in (1,-1)
                for angle in [(j/80+(side<0))*pi for j in range(81)]]
    area(oval(r+.35),'#CC8566','#AB614B',1.92)
    for i in range(9):
        area(oval(r-i*lane),'none','#F7E0CA',1.01)
    for i in range(97):
        def bend(k):
            return pt(x+(r+2.22)*cos(k*pi/97),y+straight+(r+2.22)*sin(k*pi/97))
        line(*bend(i),*bend(i+1),paper,2.27*S,'stroke-linecap="round"')
    from site_sections import turf_outline,THROWS,sector,JUMP_PIT,RUNWAY,TAKEOFF
    for row in THROWS:
        area(sector(row),'#86A254')
        circ(*pt(*row[:2]),1.16*S,'#DCDBCC','stroke="#FFFAEA" stroke-width=".92"')
    x0,y0,x1,y1=JUMP_PIT
    start,cy,width=RUNWAY
    for s in (-1,0,1):line(*pt(start,cy+width*s),*pt(x0,cy+width*s),paper,.77)
    for u,s in TAKEOFF:line(*pt(u,cy),*pt(u,cy+width*s),paper,1.54)
    box(x0,y0,x1,y1,'#E6C794','stroke="#FFF3D6" stroke-width=".92"')
    area(turf_outline(site['track']['points']),'#85AB7B')
    fx,fy,w,h=FOOTBALL
    for i in range(16):
        box(fx-w/2,fy+(i-8)*h/16,fx+w/2,fy+(i-7)*h/16,'#80A774' if i%2 else '#8DB27D')
    stroke=f'stroke="{paper}" stroke-width="1.82"'
    box(fx-w/2,fy-h/2,fx+w/2,fy+h/2,'none',stroke)
    line(*pt(fx-w/2,fy),*pt(fx+w/2,fy),paper,1.8)
    circ(*pt(fx,fy),9.15*S,'none',stroke)
    for s in (-1,1):
        by=fy+s*h/2
        for span,depth in [(40.32,16.5),(18.32,5.5)]:
            box(fx-span/2,min(by,by-s*depth),fx+span/2,max(by,by-s*depth),'none',stroke)
        circ(*pt(fx,by-s*11),1.28,paper)
        box(fx-3.66,min(by,by+s*1.8),fx+3.66,max(by,by+s*1.8),paper)
    for gx,gy,sign in PRACTICE_NETS:
        line(*pt(gx,gy-2.5),*pt(gx,gy+2.5),paper,1.99)
        for s in (-1,1):line(*pt(gx,gy+s*2.5),*pt(gx+sign*1.1,gy+s*2.5),paper,1.3)
    from site_sections import DAIS_X,DAIS_Y,DAIS_BAY,DAIS_SPAN,DAIS_FRONT,BADMINTON_PAD,volleyball
    box(DAIS_X-3.46,-88.14,DAIS_X-.2,-3.08,'#BBC1B7')
    box(DAIS_X-3.65,DAIS_Y-DAIS_SPAN/2,DAIS_X+.21,DAIS_Y+DAIS_SPAN/2,'#DCD8CB')
    for i in range(3):
        start=DAIS_Y+(i-1.5)*DAIS_BAY
        box(DAIS_X-4.56,start,DAIS_X+DAIS_FRONT,start+DAIS_BAY,paper,'stroke="#678681" stroke-width="1.45"')
    x0,y0,x1,y1=COURTS
    a,b,c,d=WEST_COURTS
    box(a,b,c,d,'#86A891')
    box(*BADMINTON_PAD,'#86A891')
    box(x0,y0,x1,y1,'#86A891')
    lo,n=NORTH_STAIR
    for j in range(n):
        box(a,lo+j*(y1-lo)/n,x1,lo+(j+1)*(y1-lo)/n,'#A8AFA5' if j%2 else '#D7D5BD')
        for start,end in SIDE_ACCESS:
            box(x1-1.806+j*1.806/n,start,x1-1.806+(j+1)*1.806/n,end,'#A8AFA5' if j%2 else '#D7D5BD')
    line(*pt(COURT_DRAIN,BADMINTON_PAD[1]),*pt(COURT_DRAIN,lo),'#4F7058',1.1)
    for bx,by in BADMINTON:
        box(bx-3.05,by-6.7,bx+3.05,by+6.7,'none',f'stroke="{paper}" stroke-width=".88"')
        for s in (-1,1):
            line(*pt(bx-3.05,by+s*1.98),*pt(bx+3.05,by+s*1.98),paper,.95)
            line(*pt(bx,by+s*1.98),*pt(bx,by+s*6.7),paper,.91)
    mark=f'stroke="{paper}" stroke-width="1.19"'
    for feature in features:
        tags=feature['properties']
        kind=tags.get('sport')
        if tags.get('leisure')!='pitch' or kind not in ('basketball','tennis','volleyball'):continue
        left,low,right,high=Polygon(feature['geometry']['coordinates'][0]).bounds
        u,v=(left+right)/2,(low+high)/2
        w,h=right-left,high-low
        if kind=='basketball':
            w,h=court_dims(u,v,w,h)
            box(u-w/2,v-h/2,u+w/2,v+h/2,'#C57660',mark)
            line(*pt(u-w/2,v),*pt(u+w/2,v),paper,1.05)
            circ(*pt(u,v),1.8*S,pal['court'],mark)
            for s in (-1,1):
                by=v+s*h/2
                box(u-2.45,min(by,by-s*5.8),u+2.45,max(by,by-s*5.8),pal['court'],mark)
                circ(*pt(u,by-s*5.8),1.8*S,'none',mark)
                from site_sections import RIM_SETBACK,three_point
                limit,side,phi,run=three_point(w)
                for direction in [-1,1]:
                    line(*pt(u+side*direction,by),*pt(u+side*direction,by-s*run),paper,.96)
                for i in range(20):
                    def point(k):
                        a=phi+(pi-2*phi)*k/20
                        return pt(u+limit*cos(a),by-s*(RIM_SETBACK+limit*sin(a)))
                    line(*point(i),*point(i+1),paper,.96)
        elif kind=='tennis':
            box(left,low,right,high,'#558C79')
            for side in (-1,1):
                a=u+side*w/4
                box(a-5.485,v-11.885,a+5.485,v+11.885,'#4F849A',mark)
                box(a-4.115,v-6.4,a+4.115,v+6.4,'none',mark)
                line(*pt(a,v-6.4),*pt(a,v+6.4),paper,1.1)
                line(*pt(a-6.41,v),*pt(a+6.41,v),paper,1.3)
        else:
            u,v,w,h=volleyball(tags['id'],u,v,w,h)
            left,right,low,high=u-w/2,u+w/2,v-h/2,v+h/2
            box(left,low,right,high,'#DB9069',mark)
            for d in (-3,0,3):line(*pt(u+d,low),*pt(u+d,high),paper,1.08)
    put('</g>')

def plantings():
    # The saved tree centres also include the individually placed palms and willows.
    # Before a first Blender build, the masking / base rows provide a fallback.
    put('<g id="tree-canopies">')
    rng=random.Random(1903)
    campus=Polygon(site['boundary']['points'])
    data=ROOT/'reports/几何记录/tree_plan.json'
    stems=grounds['trees']
    if data.exists():
        record=json.loads(data.read_text(encoding='utf8'))
        if record['grounds']==hashlib.sha256((ROOT/'data/grounds.json').read_bytes()).hexdigest():
            stems=record['stems']
    for x,y,h,k in stems:
        if not -480<x<435 or not -332<y<333:continue
        if 127<x<308 and 30<y<94:continue
        inner=campus.contains(Point(x,y))
        r=S*h*(.18 if '棕榈' in k else .242)
        c=rng.choice(['#B7CC9E','#AAC88E','#9ABD87','#B3CDA8']) if inner else '#D9E3D1'
        if inner and '银杏' in k:c='#CDB35B'
        if inner and '乌桕' in k:c='#C47B5D'
        px,py=pt(x,y)
        circ(px+1.8,py+2.21,r,'#8EAB84' if inner else '#CBD9C0')
        circ(px,py,r,c)
        circ(px-2,py-2,r*.68,'#E8E7B8' if inner else '#DFE7D7','opacity=".45"')
    put('</g>')

def stone_and_streets(mono):
    """Use the meshed partition, including holes, not overlapping GIS masks."""
    import shapely as sh
    import numpy as np
    scheme={'roadedge':'#A99F8B','asphalt':'#A7B5B3','walk':'#F9F7EA','east':'#EFE6CF',
            'pondwalk':'#FEFAEF','avenue':'#D8D0BE','apron':'#E9D9BF'}
    sheets=load('hardscape'+('Stage' if mono else 'Final')+'.json')
    for key,m in sheets.items():
        col=scheme[key] if not mono else '#BEC5C3' if key=='asphalt' else '#EEEEEB'
        polys=sh.coverage_union_all(sh.polygons(np.array(m['vertices'])[m['faces'],:2]))
        put(f'<g id="pavement-{key}">')
        for item in sh.get_parts(polys):
            poly({'points':list(item.exterior.coords)[:-1],'holes':[list(q.coords)[:-1] for q in item.interiors]},col)
        put('</g>')

def east_grounds():
    from pond_garden import plaza_polygons,square
    plan=load('east_plan.json')
    d,g,a=plan['decks'],plan['garden'],plan['site']
    put('<g id="pond-decks">')
    for key,coords in {**d,**plaza_polygons(plan)}.items():
        if key!='树池':box(*coords,'#D9BD8F',f'stroke="#927C60" stroke-width=".81" data-place="{key}"')
    put('</g>')
    put('<g id="pond-pits">')
    for row,r in [(d['树池'],1.497),(g['环路树池'],.82),(g['东北平台树池中心'],1.487)]:
        for x,y in row:box(*square((x,y),r),'#68844A','stroke="#A99770" stroke-width=".94"')
    put('</g>')
    put('<g id="apt-amenities">')
    for key,shade in [('室外活动区','#D9916D'),('非机动车区','#B6AAA0'),('自行车区','#B6AAA0'),
                      ('登高场地','none'),('楼梯间','#537584')]:
        box(*a[key],shade,f'stroke="#FAF4D5" stroke-width="1.36" data-place="{key}"')
    put('</g>')
    put('<g id="apt-stalls">')
    for key,n in [('充电位',12),('普通位',7)]:
        x,y,u,v=a[key]
        for i in range(n):
            if key=='充电位':r=[x+(u-x)*i/n,y,x+(u-x)*(i+1)/n,v]
            else:r=[x,y+(v-y)*i/n,u,y+(v-y)*(i+1)/n]
            box(*r,'#648D84' if n==12 else '#91A7A4','stroke="#FFFDF2" stroke-width="1"')
    put('</g>')

def geometry(mono):
    put('<g clip-path="url(#map)">')
    rect(LX,LY,RX-LX,RY-LY,'#EBEEE7' if not mono else '#F2F1ED')
    for key,fill in [('land','#DFE8D2'),('water',pal['water']),('bank','#DFD3B9'),
                     ('squaresWhite','#E7DDC4'),('pitch','#CDD2AA')]:
        for geom in layers[key]:
            if mono:
                fill={'asphalt':'#BEC5C3','land':'#DCE2DD','water':'#C3D5D9','pitch':'#C9D0BF'}.get(key,'#EEEEEB')
            if key=='pitch' and not mono:continue
            poly(geom,fill)
            if key=='water' and not mono:poly(geom,'url(#ripples)')
    stone_and_streets(mono)
    if not mono:
        waterfront()
        east_grounds()
        entrance_square()
        gardens()
        sports()
        plantings()
    if not mono:
        x,y=PAVILION
        for r,color in [(3.27,'#174C3E'),(2.29,'#448168'),(.71,'#E9B160')]:
            area([(x+r*cos(k*pi/3+.34),y+r*sin(k*pi/3+.34)) for k in range(6)],color,paper,.86)
    for g in layers['land']:
        poly(g,'none',green,4,'stroke-dasharray="14 6"')
    for b in bs:
        offset=round(min(17,b['height']*.66),1)
        poly(b,'#233F37','none',0,f'opacity=".20" transform="translate({offset*.60:.2f} {offset:.2f})"')
    for b in bs:
        col=pal[b['kind']] if not mono else '#FEFDF9'
        poly(b,col,'#FBF8EC' if not mono else '#435957',1.65)
        if b['id'] in (-10,1318426240,1318424862):
            if mono:poly(b,'#DDD2BD')
            poly(b,'url(#estimate)','#AD6A45',2,'stroke-dasharray="7 5"')
    put('</g>')
    rect(LX,LY,RX-LX,RY-LY,'none',f'stroke="{sep}" stroke-width="2"')


def names():
    # Unambiguous names use the school terminology. No old cafeteria numbers.
    locations=[
        (-323.7,101,'博达楼',25),(-320,149.5,'二教学楼',21),
        (-220,101.5,'一教学楼',31),(-219,145.4,'实验楼',26),
        (-125,102.8,'立达楼',24),(-49.0,101.3,'知新楼',26),
          (-320,1,'致广楼',26),(-145,-30,'学生食堂',25),(-144,-79,'食堂',25),
        (18,-38,'致美楼',37),(94,41,'图书馆',30),
        (283,-87,'植科创业中心',21),(158.79,176.37,'时新楼',25),
        (141.08,-104.42,'新10号公寓',19),(-246,169.7,'物流实训中心',20),
        (-320,199.6,'心理健康中心',17),
    ]
    for x,y,name,sz in locations:
        symbol(x,y,name,sz,'#FFFCF4','#834327' if name=='时新楼' else ('#335660' if name=='新10号公寓' else None),
               0,600,.6)
    for b in bs:
        if b['kind']=='dorm' and b['id']!=-10:
            g=Polygon(b['points']);x,y=g.centroid.coords[0]
            symbol(x,y,b['name'],23,'#F1FAF6',None)
    for x,y,t,s in [(18,-51,'体育馆',23)]:
        symbol(x,y,t,s,'#CDF1E6',None)
    for x,y,t,s in [(-221,-70,'田径场',33),(-80,-24,'篮球场',25),(-81,-110,'网球场',22),(204,-44,'景观湖',24),
                    (202.,62,'和实广场',26),(-273,63.5,'修 业 大 道',30),
                    (-239,-150.6,'求善路',21),(-92,-137,'求真路',21)]:
        symbol(x,y,t,s,ink,paper)
    symbol(-109,226,'东   湖',59,'#3C7680',None,0,600,10)
    symbol(TOWER[0],TOWER[1]-10.42,'水塔',19,muted,paper)
    symbol(-397,-59,'环湖步道',22,green,paper,-77)
    line(*pt(-388,-59),*pt(-367.22,-57.48),green,1.95)
    circ(*pt(-367.22,-57.48),4.92,green,'stroke="#FFFAED" stroke-width="2"')
    symbol(316.5,162,'合 平 路',28,ink,paper,73)
    symbol(-395,95,'西门',38,orange,paper)
    line(*pt(-390,87),*pt(-357.53,63.946),orange,3.8)
    symbol(377,50,'东门',38,orange,paper)
    line(*pt(365,48),*pt(306,43),orange,3.8)
    from site_sections import GATE_X,GATE_AXIS
    line(*pt(306,43),*pt(GATE_X,GATE_AXIS),orange,3.8)
    for x,y in ((GATE_X,GATE_AXIS),(-357.53,63.946)):
        circ(*pt(x,y),10,orange,'stroke="#FFFBEA" stroke-width="3"')


def white_labels():
    # Order matches the CSV and the geometry creation loop in build_campus.py.
    targets=[]
    for j,b in enumerate(bs):
        g=Polygon(b['points'],b['holes'])
        x,y=g.representative_point().coords[0]
        targets.append((j+1,x,y))
    for j,x,y in targets:
        symbol(x,y,'%02d'%j,22,ink,paper,0,700,.1)

def guides():
    # Scale remains valid at any displayed size.
    x,y=RX-550,RY-99
    rect(x-35,y-73,515,129,paper,'opacity=".95"')
    for i in range(4):
        rect(x+i*25*S,y,25*S,15,ink if i%2==0 else paper,f'stroke="{ink}" stroke-width="2"')
    for m in (0,25,50,100):
        text(x+m*S,y-13,str(m),25,ink,600,'middle')
    text(x+100*S+46,y+14,'m',28,ink,600)
    x,y=RX-149,LY+203
    circ(x,y,92,paper,'opacity=".91"')
    text(x,y-100,'N',39,ink,700,'middle',halo=paper)
    put(f'<path d="M{x} {y-79}l-36 129 36 -25Z" fill="{green}"/>')
    put(f'<path d="M{x} {y-79}l36 129 -36 -25Z" fill="{paper}" stroke="{green}" stroke-width="3"/>')
    for i in range(-400,401,50):
        x=pt(i,0)[0];d=15 if i%100==0 else 8
        for y,v in ((LY,d),(RY,-d)):line(x,y,x,y+v,ink,1.8)
    for i in range(-300,301,50):
        y=pt(0,i)[1];d=15 if i%100==0 else 8
        for x,v in ((LX,d),(RX,-d)):line(x,y,x+v,y,ink,1.8)

def draw(mono):
    items.clear()
    main_head(mono)
    (white_index if mono else legend)()
    common_note()
    geometry(mono)
    (white_labels if mono else names)()
    guides()
    put('</svg>')
    pathfile=ROOT/('reports/白模编号对照.svg' if mono else 'renders/09_校园总平面.svg')
    pathfile.parent.mkdir(parents=True,exist_ok=True)
    pathfile.write_text('\n'.join(items),encoding='utf-8')
    return pathfile

def main():
    out=[draw(False),draw(True)]
    if '--svg-only' in sys.argv:return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        options={}
        if not Path(p.chromium.executable_path).is_file():
            options['channel']='chrome'
        browser=p.chromium.launch(headless=True,**options)
        page=browser.new_page(viewport={'width':W,'height':H},offline=True)
        for src in out:
            page.goto(src.as_uri())
            page.evaluate('document.fonts.ready')
            assert not page.locator('parsererror').count(), f'Invalid SVG: {src}'
            page.screenshot(path=str(src.with_suffix('.png')))
            print(src.name)
        browser.close()

if __name__=='__main__':main()
