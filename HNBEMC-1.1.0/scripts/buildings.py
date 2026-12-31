"""东湖教学、生活与实训建筑。坐标为校区本地米制坐标。

立面通过逆时针外环的边定位。照片内可见的开间、层数与门廊优先，
其余窗格与设备按楼型及边长拟合，不构成对内部结构的测量。
"""
import random
from kit import *
import residences
import party_walls

BODA, FIRST, SECOND = 645821111, 645821113, 1318424885
LIDA, GUANG = 677620780, 677620789
XIN, XIN_S, XIN_E = 1318424869, 1318424868, 1318424867
SECOND_E, LAB = 1327434388, 1318424860
OLD = {BODA, FIRST, LIDA, 1318424853, 1462851202}
RED_ROOF = {FIRST, LAB, 1318424839, 1318424838}
BLUE_ROOF = {1318424887, 1318424886}
PINK = {1318424889, 1318424887, 1318424886, 1318424866, 1318424859, 1318424881}
EAST_HALLS = {1318426236, 1318426237, 1318426232}
SPECIAL = OLD | {SECOND, SECOND_E, GUANG, XIN, XIN_S, XIN_E, LAB}
ALU, SAND, SILL = '#D1D4CD', '#D2BC9B', '#EBE5D7'
RED, OCHRE, ROSE = 'oldVermilion', 'brick', 'roseBrick'
WINDOW_BLEND = ('glass', 'glass', 'glass2', 'glass3')


def _edges(points):
    return zip(points, points[1:] + points[:1])


def _inside(x, y, points):
    return sum((ay > y) != (by > y) and x < ax + (bx-ax)*(y-ay)/(by-ay)
               for (ax, ay), (bx, by) in _edges(points)) % 2


class Wall:
    """u increases to the right as seen from outside, d projects toward viewer."""
    def __init__(self, a, b):
        self.x, self.y = a
        dx, dy = b[0]-a[0], b[1]-a[1]
        self.L = math.hypot(dx, dy)
        self.rot = atan2(dy, dx)
        self.c, self.s = cos(self.rot), sin(self.rot)
        self.ends=party_walls.limits(a,b)

    def pos(self, u, d, z):
        return self.x+self.c*u+self.s*d, self.y+self.s*u-self.c*d, z

    def block(self, u, d, z, w, t, h, mat):
        if any(self.ends):
            ring=party_walls.profile(self.ends,self.L,u,d,w,t)
            if ring is not None:
                n=len(ring)
                faces=quads if n==4 else [tuple(reversed(range(n))),tuple(range(n,n+n)),
                    *((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))]
                geo([self.pos(x,y,k)for k in (z-abs(h)*.5,z+abs(h)*.5)
                     for x,y in ring],faces,mat)
                return
        box(*self.pos(u, d, z), w, t, h, mat, self.rot)

    def pipe(self,start,inset):
        end=self.ends[0 if start else 1]
        if end and end[0]>.1:inset=max(inset,.53)
        return inset if start else self.L-inset

    def text(self, txt, u, d, z, h, mat='silver', depth=.043):
        label(txt, *self.pos(u, d, z), h, mat, self.rot, depth)

    def band(self, z, depth, h, mat):
        self.block(self.L/2, .45*depth, z, self.L+.03, depth, h, mat)

    def pane(self, u, d, z, w, h, cols, frame=ALU, glass='glass', top=.68, *, sill=None, back=None):
        import campus_arch
        campus_arch.frames(self,u,d,z,w,h,cols,frame,glass,top,sill=sill,back=back)
    def condenser(self,u,z):
        import campus_arch
        campus_arch.condenser(self,u,z)


def _profile(ident, kind):
    if ident in residences.BLOCKS:return residences.PEACH
    if ident in OLD or ident==LAB: return RED
    if ident in (SECOND,SECOND_E): return 'porcelain'
    if ident in (XIN,XIN_S,XIN_E,677620783): return 'brick'
    if ident == GUANG: return ROSE
    if ident in PINK: return 'peachTile'
    if ident in (1318424831,-10): return '#AB4C3D'
    if ident in EAST_HALLS: return '#E6E0D1'
    if kind == 'academic': return OCHRE
    if kind == 'dorm': return 'peachTile' if ident%2 else 'roseBrick'
    if kind == 'canteen': return '#C27A62'
    return ['#C2AF9B','#CBC3B0','#D6CEBC','#D2ADA0'][ident%4]


def _steps(f, center, start, width, count, top=.51):
    for j in range(count):
        height = top*(1-j/count)
        f.block(center,start+.18+j*.35,height/2,width+j*.22,.38,height,'stone')


def _old_front(f, ident, levels, height, rng):
    """Historic teaching blocks with handmade pilasters and steel window grilles."""
    b, L, pitch = f.block, f.L, height/levels
    u = L/2
    first_center = ident == FIRST and 10 < L < 13 and f.s > -.03
    if ident in (LIDA,1318424853):
        from lida import south
        south(f,height,ident==1318424853,rng)
        return
    boda = ident == BODA and L > 45
    if first_center or boda:
        kind_width = 10.3 if first_center else 10.714
        if first_center:
            from heritage import entry,high_lights
            high_lights(f,height)
            entry(f,True)
            return
        span = (L-kind_width)/2
        ranges = [(0,span),(L-span,L)]
    else:
        ranges = [(0,L)]
    for left,right in ranges:
        length = right-left
        count = max(1,round(length/3.23))
        gap = length/count
        width = min(gap*.69, 1.66)
        for i in range(count):
            uc = left+gap*(i+.5)
            if ident==FIRST:
                if i%2==0 and i+1<count:f.condenser(uc+gap/2,height-1.682)
                for sign in (-1,1):
                    b(uc+sign*(width/2+.11),.124,height/2+.16,.16,.26,height-.04,SILL)
            for j in range(levels):
                z = (j+.512)*pitch
                if ident==FIRST:z=(2.229,5.835,9.52)[j]
                if boda:z=(2.173,6.042,9.311)[j]
                f.pane(uc,0,z,width,.584*pitch,2,SILL,rng.choice(WINDOW_BLEND),.65)
                b(uc,.163,z-.292*pitch-.04,width+.35,.32,.11,SILL)
                if j == 0 or (j == 1 and (boda or i%3 == 1)):
                    for k in range(1,9):
                        b(uc+(k/9-.5)*width,.217,z,.024,.028,.583*pitch,'steel')
                    for q in (-.168,.168):
                        b(uc,.232,z+q*pitch,width,.028,.029,'steel')
                if gap-width>1.03 and i%4==1 and j>0:
                    f.condenser(uc+gap/2,z-.59)
        b((left+right)/2,.13,height-.28,length,.48,.19,'cream')
        for k in range(int(length/.93)):
            b(left+.48+k*.93,.035,height-.56,.32,.086,.18,'dark')
    if ident==FIRST or boda:
        from heritage import entry,wall_services
        wall_services(f,height,ident==FIRST)
        if boda:entry(f,False)


def _generic(f, i, kind, levels, height, rng, entry):
    b,L,step=f.block,f.L,height/levels
    dorm = kind=='dorm'
    canteen = kind=='canteen'
    balcony = dorm and L>=10 and abs(f.c)>.8
    from campus_arch import window_caps,balcony as detail_balcony
    if dorm:window_caps(f,levels,height,i)
    accessories=random.Random(int(f.x*1107+f.y*237))
    refined = i in SPECIAL or canteen
    use_ac = (i in (GUANG,SECOND,XIN,XIN_E) or dorm)
    if L<2.26:return
    nominal = 3.72 if dorm else (4.81 if canteen else 3.61)
    n=max(1,round((L-.83)/nominal))
    if entry and n%2==0:n+=1
    gap=(L-.72)/n
    ww=min(3.82 if canteen else 2.88, gap*(.78 if balcony or canteen else .65))
    wh=step*(.6 if canteen or balcony else .51)
    if dorm and not balcony and L>9:
        n=2 if L<17 else 3
        gap=(L-.8)/n
        ww=1.24
    if L>5.2:
        if levels>=8 and dorm:
            # Red and white upper stories visible next to the east entrance.
            b(L/2,.71,height+.3,L+1.27,1.58,.86,'cream')
            b(L/2,.72,height+.88,L+1.32,1.66,.27,'#526675')
            b(L/2,.74,height-2.32,L+1.17,1.47,.30,'cream')
            for u in (.01,L-.01):
                b(u,.49,height-2.0,.75,1.19,6.02,'#E9E6D9')
            if L>24 and not entry:
                b(L/2,.81,height*.5,3.31,1.59,height,'#933F32')
                b(L/2,.81,height-.62,3.37,1.64,4.24,'cream')
                for j in range(1,levels-1):
                    f.pane(L/2,1.60,step*(j+.51),1.41,1.82,2,ALU,'glass')
        for j in range(levels):
            if j:
                b(L/2,.061,j*step,L,.148,.25 if dorm else .23,SILL)
            if balcony:
                b(L/2,.55,(j+1)*step,L+.26,1.25,.21,'#D0C4AC')
                if j:
                    b(L/2,1.07,step*j+.41,L,.17,.72,'#D09F90' if i in PINK else '#A34534')
                    b(L/2,1.1,step*j+1.09,L,.08,.085,'silver')
                    b(L/2,1.11,step*j+.92,L,.044,.03,'silver')
    for k in range(n):
        u=.36+(k+.5)*gap
        if balcony:
            b(u-gap*.5,.55,height*.5,.148,1.13,height,'#D9C3B0' if i in PINK else '#94392D')
            if k==n-1:b(u+gap*.5,.55,height*.5,.148,1.13,height,'cream')
        elif i in (XIN,XIN_E,677620783) and L>18:
            b(u-gap*.5,.11,height*.5,.41,.29,height,'brick')
        for j in range(levels):
            z=(j+.519)*step
            if entry and j==0 and k==n//2:
                continue
            frame=ALU if kind!='service' else SILL
            pane=rng.choice(WINDOW_BLEND)
            f.pane(u,.0,z,ww,wh,3 if ww>=2.02 else 2,frame,pane,.71 if refined else 0,
                   sill=True if refined else None)
            if balcony and j:
                detail_balcony(f,u,j,z,step,gap,accessories)
                for sign in (-.42,0,.42):
                    b(u+gap*sign,1.1,step*j+.905,.035,.05,.42,'steel')
                if rng.random()<.34:
                    b(u+.21,1.192,j*step+.79,.73,.044,.64,rng.choice(('#89989E','#CF9868','#D5BBA1','#657C90','#DEE0D9')))
            if use_ac and rng.random()<.24 and j:
                f.condenser(u-.39,z-wh*.5-.41)
    if entry:
        width=min(gap,3.24)
        f.pane(L/2,.087,1.64,width,2.54,4,'steel','glass3',.79)
        b(L/2,.68,.155,width+1.01,1.51,.31,'stone')
        _steps(f,L/2,1.36,width+1.01,2,.31)
        b(L/2,.72,2.98,width+1.5,1.69,.21,'stone')
        for sign in (-1,1):
            b(L/2+sign*(width/2+.24),1.19,1.61,.22,.22,2.63,'steel')
        if i==LAB:
            f.text('实 验 楼',L/2,1.29,3.542,.81,'silver')
        if i==677620785:
            f.text('一 食 堂',L/2,1.31,3.595,.93,'gold')


def _roof_frame(points):
    base=max((Wall(a,b) for a,b in _edges(points)),key=lambda f:f.L)
    cx,cy=base.c,base.s
    u=[x*cx+y*cy for x,y in points]
    v=[x*cy-y*cx for x,y in points]
    p,r=(min(u),min(v))
    x,y = p*cx+r*cy,p*cy-r*cx
    return Wall((x,y),(x+(max(u)-p)*cx,y+(max(u)-p)*cy)),max(v)-r


def _pitched_roof(f, depth, height, mat, hip=False, abutment=False):
    """Standing seams on hipped and gabled roofs in an oriented bounding box."""
    width=f.L
    z=height+.095
    inset=min(width*.23,depth*.37) if hip else 0
    rise=min(depth*.166,3.25) if hip else 2.07
    f.block(width/2,depth/2,height-.045,width+.86,depth+.86,.27,SILL)
    p=f.pos
    v=[p(-.48,-.48,z),p(-.48,depth+.48,z),
       p(width+.48,depth+.48,z),p(width+.48,-.48,z),
       p(inset-.48,depth*.5,z+rise),p(width+.48-inset,depth*.5,z+rise)]
    # In local coordinates d increases towards -Y, so this winding faces up.
    # Share the ridge and eave vertices at both ends. Previously the end
    # triangles had their own points, leaving an open perimeter inside the mesh.
    geo(v,[(1,2,5,4),(3,0,4,5),(3,2,1,0),(0,1,4),(2,3,5)],mat)
    if not hip:
        B.indices[-2:]=[B.mats.setdefault(residences.PEACH,len(B.mats))]*2
    bar(v[4],v[5],.235,.19,mat)
    for a,b in ((0,4),(1,4),(3,5),(2,5)):
        bar(v[a],v[b],.15,.153,mat)
    for edge in ((depth+.45,) if abutment else (-.45,depth+.45)):
        f.block(width/2,edge,height-.201,width+1.11,.21,.20,'rainPipe')
        for j in range(1,int(width)-1,3):
            f.block(j,edge,height-.271,.112,.315,.135,'darkBronze')
    count=max(3,round(width/(.38 if hip else .52)))
    if hip:
        rows=round(depth/.68)
        for i in range(1,rows):
            t=i/rows
            for side in (-1,1):
                f.block(width*.5, depth/2+side*(depth/2+.48)*(1-t),z+rise*t+.009,width+.92-2*inset*t,.038,.014,'#7D3929')
    for i in range(1,count):
        x=width*i/count
        r=min(1,(x+.42)/max(inset,.1),(width+.42-x)/max(inset,.1))
        for side in (-1,1):
            delta=side*(depth/2+.48)
            bar(p(x,depth/2+delta,z+.017),p(x,depth/2+delta*(1-r),z+rise*r+.017),.053,.042,mat)


def _equipment(f, depth, height, points, rng, dorm):
    """Keep roof plant off courtyards, voids and very narrow projections."""
    L=f.L
    if L<14 or depth<6:return
    for u in ((.2,.79) if L>47 else (.36,)):
        u*=L
        d=depth*.54
        if not all(_inside(*f.pos(u+s*3,d+r*2.26,0)[:2],points) for s in (-1,1) for r in (-1,1)):
            continue
        b=f.block
        b(u,d,height+1.41,5.28,4.02,2.82, '#CFB9AE' if dorm else '#C6BDAC')
        b(u,d,height+2.81,5.82,4.6,.21,'roof')
        b(u,d+2.018,height+1.1,1.13,.099,2.2,'steel')
        b(u+1.48,d+2.026,height+1.85,1.54,.089,.68,'dark')
        for k in range(6):b(u+1.48,d+2.08,height+1.59+k*.094,1.51,.094,.028,'silver')
        if not dorm:
            x,y,z=f.pos(u+1,d-.40,height+3.37)
            cyl(x,y,z,.93,.92,'silver')
            cyl(x,y,z+.46,.95,.12,'steel')
    for j in range(max(2,round(L/8))):
        x,y,z=f.pos(rng.uniform(2,L-2),depth*.29,height)
        if _inside(x,y,points):
            cyl(x,y,z+.4,.157,.8,'steel',8)
            cyl(x,y,z+.81,.229,.068,ALU,8)


def _building(record, others, parts):
    ident, name, kind = record['id'], record['name'], record['kind']
    if kind in ('gym','library'): return
    H, levels = record['height'],record['floors']
    pts, holes = record['points'], record.get('holes',[])
    rng=random.Random(ident)
    material=_profile(ident,kind)
    cat = '老教学区' if ident in SPECIAL else {'dorm':'学生公寓','canteen':'食堂及配套','service':'附属建筑'}.get(kind,'教学与实训')
    group((name or cat)+'_'+str(ident),cat,
          {'osm_id':str(ident),'主体层数':levels,'主体高度_m':H,'参考':record.get('source','')})
    if ident in (-10,1318424831):
        import apartment
        B.props.update({'资料定位':'data/plan_readings.json','平面及标高':'reports/规划总图配准.json'})
        if ident==-10:
            B.props.update({'设计地上面积_m2':11335.82,'用途':'批后方案外观对照，竣工状态待核'})
            apartment.build(record)
        else:apartment.existing(record)
        return
    if ident==1318426240:
        from shixin import build
        build(record)
        return
    if ident==1318426236:material='trainingTile'
    if ident==GUANG:
        import zhiguang
        zhiguang.shell(pts,H)
    elif ident==residences.WEST:
        residences.west_shell(pts,H)
    elif ident==residences.ROW[1]:
        residences.gallery_shell(pts,H)
    elif ident==1462851202:
        from offices import hall
        hall(pts,H)
    elif ident in (SECOND,SECOND_E):
        import second
        (second.base if ident==SECOND else second.wing_base)(pts,H)
    else:slab(pts,-.14,H-.06,material,holes)
    if ident not in (SECOND,SECOND_E,1462851202,GUANG,residences.WEST,residences.ROW[1]):
        slab(pts,H-.06,H+.05,'terrace',holes)
    fs=[Wall(a,b) for a,b in _edges(pts)]
    doorwall=max(fs,key=lambda f:f.L*(1.0+.65*f.c))
    pitched=ident in BLUE_ROOF | RED_ROOF
    for edge_no,f in enumerate(fs):
        # No repeated window units or free-standing doors on internal party walls.
        x,y,_=f.pos(f.L/2,.191,1)
        if any(_inside(x,y,adj) for adj in others): continue
        if f.L<.2:continue
        if ident==LAB:
            import laboratory
            laboratory.front(f,H,edge_no)
            continue
        if ident==FIRST and edge_no==12:
            from laboratory import rear_landing
            rear_landing(f,H)
            continue
        if ident in residences.BLOCKS:
            residences.wall(f,ident,H,levels)
            continue
        if ident==1462851202 and f.c>.99:continue
        if ident==1462851202 and f.s>.99:
            f.band(H+.173,.26,.291,RED)
            continue
        if ident==SECOND and f.c>.99 and f.L>42:
            second.front(f,H)
            continue
        if ident==SECOND_E and f.s<-.99 and f.L>6:
            second.west_return(f,H)
            continue
        if ident==SECOND_E and f.c>.99 and f.L>11:
            second.east_front(f,H)
            continue
        if ident==XIN_S and f.L>62 and f.c>.99:
            from zhixin import frontage
            frontage(f,H)
            continue
        if ident==XIN_E and f.c>.999 and 9.5<f.L<9.7:
            from zhixin import east_stair
            east_stair(f,H)
            continue
        if ident==GUANG and (f.c>.99 or abs(f.s)>.99):
            zhiguang.stadium_side(f,H,rng)
            continue
        if ident==BODA and f.L<2.:
            # Turn the short plinth back before the service entrance jamb.
            f.block((f.L-.398)/2,.047,.28,f.L-.398,.110,.54,'#877968')
            continue
        f.band(.28,.17,.54,'#877968' if ident in OLD else 'stone')
        if not pitched and ident not in (BODA,1462851202):
            f.band(H+.27,.21,.59,material)
            f.band(H+.569,.31,.11,'stone')
            f.band(H-.2,.42,.175,SILL)
        if f.L>12:
            for u in (f.pipe(True,.22),f.pipe(False,.22)):
                cyl(*f.pos(u,.106,H*.5),.076,H,ALU,8)
                for z in range(1,levels):
                    cyl(*f.pos(u,.106,H*z/levels),.099,.071,'steel',8)
        if ident==1318426236 and f.c<-.98 and f.L>31:
            from shixin import wing
            wing(f,H)
        elif ident==677620786 and f.s<-.995 and f.L>39:
            from dining import lobby,finishes
            finishes()
            lobby(f,H)
        elif ident in (677620783,1318424858) and f.c>.99:
            from lida import ribbon
            ribbon(f,H,levels,ident==1318424858)
        elif ident in (677620783,1318424858) and f.s<-.99:
            continue
        elif ident==XIN and f.c>.999 and 7.7<f.L<7.9:
            from lida import xin_return
            xin_return(f,H)
        elif f.c>.92 and f.L>8 and ident in (BODA,FIRST,LIDA,1318424853):
            _old_front(f,ident,levels,H,rng)
        elif ident==GUANG and f.c<-.98 and f.L>34:
            zhiguang.front(f,H,rng)
        elif ident==GUANG and .695<f.c<.75 and 14.7<f.L<15.:
            zhiguang.diagonal(f,H)
        else:
            _generic(f,ident,kind,levels,H,rng,
                     f is doorwall and f.L>6 and ident not in {677620786,XIN_S,XIN_E,XIN,GUANG,FIRST,SECOND,SECOND_E,LIDA,BODA,1462851202,1318424853,1318424858,677620783})
    roof_frame,depth = _roof_frame(pts)
    if ident in BLUE_ROOF:
        residences.folded_roof(record)
    elif ident==FIRST:
        from heritage import separate_roof
        separate_roof(pts,H)
    elif ident==LAB:
        import laboratory
        laboratory.roof(record)
        laboratory.gallery()
    elif ident in (1318424838,1318424839):
        from laboratory import abutting_roof
        abutting_roof(pts,H,2 if ident==1318424838 else 0)
    elif pitched:
        _pitched_roof(roof_frame,depth,H,'oldRoof',True)
    elif ident in residences.BLOCKS:
        residences.crown(record)
    elif ident==677620786:
        from dining import curved_roof
        curved_roof()
    elif ident==677620785:
        from dining import north_roof
        north_roof()
    elif ident not in (GUANG,SECOND,BODA,1462851202,XIN_S,XIN_E,LIDA,SECOND_E,1318424853,1318424858,677620783):
        _equipment(roof_frame,depth,H+.05,pts,rng,kind=='dorm')
    if not pitched and ident not in residences.BLOCKS and kind in ('dorm','canteen','academic') and ident not in (GUANG,SECOND,SECOND_E,BODA,1462851202,677620785,677620786,1318424853,1318424858,677620783,LIDA):
        from campus_arch import roof_details
        roof_details(roof_frame,depth,H,pts,ident,holes)
    if ident==BODA:
        from offices import parapet
        parapet(doorwall,H)
    # Roof overhangs and secondary volumes are parts of the parent buildings.
    if ident==GUANG:
        zhiguang.sixth(parts[1324888709],H,rng)
    if ident==1318426232:
        cap=parts[1318426231]
        slab(cap,H+.05,H+.54,'roof')
    if ident in (1318426236,1318426237):
        panel=parts[1318426233 if ident==1318426236 else 1318426230]
        canopy=max((Wall(a,b) for a,b in _edges(panel)),key=lambda f:f.L+f.c)
        for j in range(1,levels+1):
            z=j*H/levels
            slab(panel,z-.08,z+.103,'stone')
            if j<levels:canopy.band(z+.61,.163,1.03,'cream')
        n=round(canopy.L/5)
        for j in range(n+1):
            canopy.block(j*canopy.L/n,-.2,H/2,.36,.38,H,'cream')
            beam(canopy.pos(j*canopy.L/n+.19,0,H+.16),
                 canopy.pos(j*canopy.L/n+.19,-5,H+1.52),.09,'steel')


def build(buildings):
    import json
    parts={p['id']:p['points'] for p in json.loads((ROOT/'data'/'site.json').read_text(encoding='utf-8'))['parts']}
    for r in buildings:
        others=[other['points'] for other in buildings if other['id']!=r['id']]
        _building(r,others,parts)
    flush()
