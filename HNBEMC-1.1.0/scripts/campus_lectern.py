"""Inclined campus sign in the foreground of the school's zhiguang.jpg.

The red running track at left and the pond at right fix the reading direction.
The outlines and the text are a new schematic, not a transcription of the
small print. Use geographical features already present in the model.
"""
from pathlib import Path
from math import atan,cos,sin,pi
import json

ROOT=Path(__file__).resolve().parents[1]
TABLE=ROOT/'data/lectern.json'
NAME='致广楼｜斜面导览台和校区缩略图'
X,Y=-324.328,51.503
SCALE=.00168
SLOPE=.427
ANGLE=atan(SLOPE)
COLORS={'academic':'#B45646','library':'#A9342D','gym':'#AD5340',
        'dorm':'#D38D65','service':'#AA9473','canteen':'#CC7958',
        'court':'#C9936A','water':'#8AC6CF','track':'#C86152',
        'turf':'#98B572','road':'#F4EFD9','land':'#DCE4AB',
        'plaza':'#E9DAB9','lane':'#F7D5B0','line':'#FFFCDA'}


def prepare(site,buildings,layers):
    import numpy as np
    import shapely as sh
    from site_sections import oval_geometry,FOOTBALL
    def combined(entries):
        return sh.union_all([sh.Polygon(item['points'],item.get('holes',[]))for item in entries])
    def simple(g,tol=.61):
        return sh.set_precision(g.simplify(tol),.25)
    mask=simple(combined([site['boundary']]),1.16)
    xs,ys,r,t,w=oval_geometry(site['track']['points'])
    axis=sh.LineString([(xs,ys-t),(xs,ys+t)])
    def oval(k):return axis.buffer(r-k*w,quad_segs=14)
    fx,fy,fw,fh=FOOTBALL
    field=sh.box(fx-fw/2,fy-fh/2,fx+fw/2,fy+fh/2)
    touchlines=sh.union_all([field.boundary,sh.Point(fx,fy).buffer(9.15,quad_segs=10).boundary,
        sh.LineString([(fx-fw/2,fy),(fx+fw/2,fy)])]).buffer(.541)
    paint={k:simple(combined(b for b in buildings if b['kind']==k),.38)
           for k in sorted({b['kind'] for b in buildings})}
    paint.update(line=simple(touchlines,.145),turf=simple(oval(8),.29),
                 lane=simple(sh.union_all([oval(k).boundary.buffer(.35) for k in (2,4,6)]),.16),
                 track=simple(oval(0),.32),court=simple(combined(layers['pitch'])),
                 water=simple(combined(layers['water'])),
                 road=simple(combined(layers['asphalt'])),
                 plaza=simple(combined(layers['squares'])),land=mask)
    # Partition the printed layer as a single level. Adjacent inks have
    # exactly matching edges, including holes within courtyards.
    paint={k:v.intersection(mask)for k,v in paint.items()}
    # A road clipped at the boundary can contain both line contacts
    # and polygons. Take each area component before requesting its outline.
    cuts=sh.union_all([p.boundary for geom in paint.values()
                       for p in sh.get_parts(geom) if p.area],grid_size=.25)
    cells=sh.get_parts(sh.polygonize(sh.get_parts(cuts)))
    centre=sh.point_on_surface(sh.set_precision(cells,0))
    active=sh.contains(mask,centre)
    outline=sh.coverage_union_all(cells[active])
    assert outline.is_valid and outline.hausdorff_distance(mask)<.25
    out={};area=0.
    for key,shape in paint.items():
        used=active & sh.contains(shape,centre)
        active&=~used
        if not np.any(used):continue
        triangles=sh.get_parts(sh.constrained_delaunay_triangles(cells[used]))
        v=sh.get_coordinates(triangles).reshape(-1,4,2)[:,:3,:]
        ax,ay=(v[:,1]-v[:,0]).T
        bx,by=(v[:,2]-v[:,0]).T
        rev=ax*by-ay*bx<0
        v[rev]=v[rev,::-1,:]
        area+=float(sum(sh.area(triangles)))
        if key=='road':assert abs(sum(sh.area(triangles))-shape.area)<shape.area*.001
        out[key]=v.tolist()
    assert not active.any() and abs(area-outline.area)<1.e-7
    assert all(k in out for k in ('track','road','water','academic'))
    printed=dict(比例=SCALE,原始楼栋数=len(buildings),图版=out)
    TABLE.write_text(json.dumps(printed,separators=(',',':'),ensure_ascii=False),'utf8')
    print('CAMPUS SIGN',len(out),'inks',sum(map(len,out.values())),'triangles')


def point(u,v,h=0):
    return (X-u,Y-cos(ANGLE)*v+sin(ANGLE)*h,1.32+sin(ANGLE)*v+cos(ANGLE)*h)


def build():
    from kit import group,geo,beam,label,box,quads,addmat,B,flush,Vector
    printed=json.loads(TABLE.read_text('utf8'))
    ink=printed['图版']
    group(NAME,'校园设施',{'依据':'校方 zhiguang.jpg。按可见蓝框、斜面和跑道方位补绘，图面和校名为工程示意，不复原不可辨字迹。',
                         '制图要素':'工程校界、道路、体育场、湖岸与楼栋','印色数':len(ink),
                         '图面三角片':sum(map(len,ink.values()))})
    addmat('lecternRim','#505961',.329,.57)
    addmat('lecternSky','#9DCBD9',.412,.023)
    addmat('lecternTitle','#2F4749',.446,.067)
    # Base just outside the raised pebble strip, on the same deck as
    # the bollards. The top of the stem is cut to the back of the sign.
    box(X,Y,.151,1.043,.536,.11,'lecternRim')
    base=[(dx,dy) for dx,dy in [(-.392,-.124),(.392,-.124),(.392,.124),(-.392,.124)]]
    geo([(X+x,Y+y,.206 if side==0 else 1.32-SLOPE*y-.091/cos(ANGLE))
         for side in (0,1) for x,y in base],quads,'steel')
    def panel(u0,v0,u1,v1,lo,hi,m):
        geo([point(u,v,h)for h in (lo,hi) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]],quads,m)
    panel(-.864,-.612,.864,.612,-.091,-.018,'lecternRim')
    panel(-.807,-.561,.807,.561,-.018,0.,'lecternSky')
    for s in (-1,1):
        panel(.807*s if s>0 else -.864,-.612,.864 if s>0 else -.807,.612,-.018,.009,'lecternRim')
        panel(-.807,.561 if s>0 else -.612,.807,.612 if s>0 else -.561,-.018,.009,'lecternRim')
        for t in (-1,1):
            beam(point(s*.783,t*.537,0),point(s*.783,t*.537,.005),.009,'brushed',12)
    for key,triangles in ink.items():
        name='signInk_'+key
        addmat(name,COLORS[key],.59)
        ids={};vertices=[];faces=[]
        for tri in triangles:
            f=[]
            for x,y in tri:
                if (x,y) not in ids:
                    ids[x,y]=len(vertices)
                    vertices.append(point(x*SCALE,y*SCALE-.061,.001))
                f.append(ids[x,y])
            faces.append(f)
        geo(vertices,faces,name)
    for text,v,size in (('湖南生物机电职业技术学院',.492,.040),('东湖校区',.415,.052)):
        obj=label(text,*point(0,v,.0017),size,'lecternTitle',pi,.00056)
        obj.name='TXT_致广楼导览图_'+text
        obj.rotation_euler.x=ANGLE
    geo([point(u,v,.0012)for u,v in ((.66,.508),(.618,.373),(.66,.401),(.702,.373))],
        [(0,1,2),(0,2,3)],'lecternTitle')
    label('湖南生物机电职业技术学院',X,Y+.1247,.784,.043,'white',pi,.0005).name='TXT_致广楼导览台_校名'
    # Keep submillimetre ink edges in sign-local coordinates when Blender
    # converts Python doubles to the mesh's single precision buffer.
    B.verts[:]=[(x-X,y-Y,z)for x,y,z in B.verts]
    ob=flush()
    ob.location+=Vector((X,Y,0))
