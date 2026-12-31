"""Additional readings on shared-station panoramas and the gym courtyard.

These faces share axes with the other panels at their station. No additional
per-face pose is fitted here. The aerial samples use the indexed map eaves
where a particular building is unambiguous at the source resolution.
"""
from math import sin,cos,radians,pi
from pathlib import Path
import json
from site_sections import (WEST_TOPIARY,WEST_BED,WEST_STRIP_X,WEST_STRIP_PITCH,
    WEST_STRIP_WIDTH,WEST_STRIP_INNER,WEST_STRIP_OUTER,LIB_AXIS,POOL_RADIUS,
    POOL_TIP,GARDEN_RINGS,TRACK_TREES,FENCE_X,oval_geometry)
from track_stations import (SOUTH_LAMPS,SOUTH_TREES,POLES,lamp_radius,stem_radius,
                            corner,EAVE_SECTIONS,OLD_EAVES)

def register(bs):
    data={}
    def record(n,p0,p1,uv,mode='detail'):
        rows.append((n,p0,p1,uv,mode))
    def same(n,p,uv):
        record(n,p,p,uv,'outline')
    pt=json.loads((Path(__file__).resolve().parents[1]/'data/site.json').read_text('utf8'))
    cx,cy,rad,straight,_=oval_geometry(pt['track']['points'])
    def at(a,r,z):
        return (cx+r*cos(radians(a)),cy-straight+r*sin(radians(a)),z)
    for k in ('residences','south_fence'):
        rows=[]
        if k=='south_fence':
            trees=[(6,219.48,94,454),(9,231.14,433,468),(10,233.06,554,469),(11,237.2,688,473)]
            lamp=(2,232.14,490,474,290)
            p=at(SOUTH_LAMPS[1],lamp_radius(1),3.171)
            record('杆旁悬球中心',at(221.71,49.396,3.98),(p[0]+.201,p[1]-.034,p[2]),(134,334))
        else:
            trees=[(12,241.05,24,475),(13,244.8,118,455)]
            lamp=(3,247.51,213,440,338)
        for i,a,u,v in trees:
            record('南弯道第%d树根部'%(i+1),at(a,rad+2.71,.124),
                   at(SOUTH_TREES[i],stem_radius(i,rad),.124),(u,v))
        i,a,u,v,t=lamp
        for z,title,h in [(.13,'灯座',v),(3.98,'中心球',t)]:
            record('五球灯'+title,at(a,49.396,z),at(SOUTH_LAMPS[i],lamp_radius(i),z),(u,h))
        data[k]=rows
    rows=[]
    for i,y,uv in [(2,-83.63,(320,538)),(1,-90.94,(123,468))]:
        record('树池 %d 轴心'%(i+1),(-174.151,y,.118),(*TRACK_TREES[i],.118),uv)
    record('路灯杆底',(-173.672,-88.507,.118),(*POLES[0],.118),(141,489))
    same('东南砖垛圆球心',(FENCE_X,cy-straight,2.429),(212,359))
    # Second full post along the south panel run. The division count changed
    # when the panels were aligned to the visible heavy verticals.
    from track_stations import POST_OFFSETS
    def post(bays,z):
        offset=2*(straight-24.91)/bays if bays else POST_OFFSETS[2]
        return FENCE_X,cy-straight+offset,z
    record('第二分格主立柱顶',post(5,.405+1.539*1.0325),post(0,2.037),(518,350))
    record('第二分格主立柱底',post(5,.405),post(0,.405),(518,528),'check')
    data['track_lane']=rows
    rows=[]
    record('攒尖顶宝顶',corner(0,0,7.368,True),corner(0,0,7.368),(501,269))
    for j,title in enumerate(['下层','上层']):
        def tip(i,old):
            _,r,z,_,h=(OLD_EAVES if old else EAVE_SECTIONS)[j]
            return corner(i,r,z+h+.329,old)
        for side,idx,i,u,v in [('左',4,5,430 if not j else 453,326 if not j else 292),
                              ('右',1,1,577 if not j else 551,324 if not j else 289)]:
            record(title+side+'起翘端',tip(idx,True),tip(i,False),(u,v))
    for i,u,v in [(5,459,434),(0,503,435),(1,540,433)]:
        record('前排柱础 %d'%i,corner(i,1.939,.45,True),corner(i,1.939,.45),(u,v),'check')
    def at_bend(a,r,z):
        return (cx+r*cos(a),cy+straight+r*sin(a),z)
    # Use the middle of the top seat surface. The older bar spans a chord.
    record('近侧石凳坐面中点',at_bend(2.096,(rad+4.106)*cos(.019),.538),
           at_bend(2.082,rad+4.142,.5145),(431,490))
    data['pavilion']=rows
    rows=[]
    from track_stations import BEND_CAP,BEND_RADII,FLAG_STATION,FLAG_LEVEL,FLAG_OFFSET
    # Samples of the same visible lip, used only for height adjustment. The
    # baseline support is the field-side edge of a chord. The current model uses paired slabs.
    for a,uv in [(1.953088,(40,776)),(1.9784,(395,712)),(2.005344,(655,661)),(2.022368,(775,639))]:
        step=pi/88
        def chord(r,da):
            return r/cos(a-(int(a/da)+.5)*da)
        old=chord((rad+.78)*cos(step*.5)-.1615,step)
        new=chord((rad+BEND_RADII[0])*cos(step*.25-.000042),step*.5)
        record('北弯内侧压顶边线 · 横像素 '+str(uv[0]),at_bend(a,old,.8055),at_bend(a,new,BEND_CAP),uv)
    record('旗杆与底盘交点（对照版部分遮挡）',at_bend(2.046,rad+.467,.2675),
           at_bend(FLAG_STATION,rad+FLAG_OFFSET,FLAG_LEVEL+.017),(772,621))
    data['north_track']=rows
    rows=[]
    record('棕榈后落叶树脚',(-11.85045,2.92529,.269),(-10.713,2.885,.273),(875,889))
    data['gym']=rows
    rows=[]
    # 45_f is the north face at the shared station by the pool.
    for s,label,pt in [(-1,'左',(330,460)),(1,'右',(580,465))]:
        x,y=WEST_TOPIARY[1]
        record('北花台前缘'+label+'角',(42.5+s*3.56,72.34,.102),
                (x+s*WEST_BED[0]*.5,y-WEST_BED[1]*.5,.102),pt)
    record('北侧桂花树干',(42.5,74.44,1.115),(x-.283,y,1.115),(429,418))
    for j,s,far,u,v in [(0,-1,1,350,499),(0,1,1,391,499),(0,1,0,429,616),(0,-1,0,338,620),
                        (1,-1,1,482,504),(1,-1,0,597,604)]:
        x=WEST_STRIP_X+WEST_STRIP_PITCH*j+s*WEST_STRIP_WIDTH*.5
        y=WEST_STRIP_OUTER if far else WEST_STRIP_INNER
        record('深色铺砖 %d %s%s'%(j+1,'左' if s<0 else '右','远端' if far else '近端'),
             (39.389+j*1.749+s*.39,LIB_AXIS+(7.171 if far else (2.63 if not j else 3.435)),.118),
             (x,LIB_AXIS+y,.118),(u,v))
    def bed(t,w):
        return POOL_TIP-POOL_RADIUS+(POOL_RADIUS+w)*cos(t),LIB_AXIS+(POOL_RADIUS+w)*sin(t),.187
    record('池缘花带内端角',bed(.279,2.873),bed(.267,2.676),(319,540))
    data['library_north']=rows
    rows=[]
    def eave(id,i,uv,title):
        b=bs[id]
        same(title,(*b['points'][i],b['height']),uv)
    for i,uv in [(0,(302,584)),(4,(324,574)),(1,(368,654)),(3,(400,636))]:
        eave(645821111,i,uv,'博达楼檐口 '+str(i))
    for i,uv in [(1,(397,535)),(3,(500,604)),(4,(519,593))]:
        eave(1318424885,i,uv,'二教学楼檐口 '+str(i))
    for i,uv in [(2,(429,696)),(15,(463,666))]:
        eave(645821113,i,uv,'一教学楼西山墙 '+str(i))
    for i,xy in enumerate(GARDEN_RINGS):
        same('致广楼环形花台中心 '+str(i+1),(*xy,.817),[(165,716),(203,700)][i])
    data['air_west']=rows
    rows=[]
    for i,uv in [(0,(403,590)),(2,(484,633)),(16,(535,543)),(7,(489,577)),(13,(582,569))]:
        eave(1318424869,i,uv,'知新楼折角 '+str(i))
    for i,uv in [(1,(316,632)),(2,(349,663)),(3,(443,620))]:
        eave(677620783,i,uv,'知新楼西侧体量 '+str(i))
    for i,uv in [(0,(295,730)),(3,(473,692)),(4,(444,672))]:
        eave(677620780,i,uv,'立达楼檐口 '+str(i))
    eave(18092056,0,(690,517),'图书馆西南角')
    data['air_north']=rows
    return data
