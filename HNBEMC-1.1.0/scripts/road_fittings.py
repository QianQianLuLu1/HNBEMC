"""Hardware on or immediately beside the lanes. All locations are estimates.
Keep surface cuts, stud positions and car-side grates in a single layout.
"""
from math import cos,sin,tau

DRAIN='修业大道｜停车侧雨水口'
GRILLE='修业大道｜沿线排水篦子'
STUD='修业大道｜车位警示道钉'
EAST='东直道｜路侧排水篦子'
WEST='西看台外｜路侧排水篦子'
COVER='场地细节｜道路与铺装井盖'
UNITS=(DRAIN,GRILLE,STUD,EAST,WEST,COVER)
WIDTHS={DRAIN:(.7,.37),GRILLE:(.773,.291),EAST:(.296,.695),WEST:(.304,.714)}
def near_west(y):
    # 677620778. The modelled east kerb follows the three OSM spans.
    for x0,y0,x1,y1 in [(-276.136,-150.711,-276.369,-39.133),
                         (-276.369,-39.133,-275.907,-6.78),(-275.907,-6.78,-276.073,47.895)]:
        if y0<=y<=y1:return x0+(x1-x0)*(y-y0)/(y1-y0)+2.85
    raise ValueError(y)
def parking():
    for x,n in [(-336.,9),(-269.992,14)]:
        for i in range(n):
            p=x+6.16*i
            if not -282<p<-270.1:yield p

def design(coords,asphalt,walks,arrows):
    import shapely as sh
    rows={k:[]for k in UNITS}
    busy=[]
    def seat(k,x,y,z=.042,surface='沥青'):
        x,y=round(x,4),round(y,4)
        if k in WIDTHS:
            w,h=WIDTHS[k]
            pad=sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
        else:
            pad=sh.Point(x,y).buffer(.053 if k==STUD else .349)
        if surface=='沥青':
            if not asphalt.covers(pad) or pad.distance(asphalt.boundary)<.016:return False
            if walks.distance(pad)<.065 or arrows.distance(pad)<.055:return False
        if any(p.distance(pad)<.073 for p in busy):return False
        busy.append(pad)
        rows[k].append([x,y,z,surface])
        return True
    for x in parking():
        assert seat(STUD,x,coords(x)[1]-4.612)
    # Keep the six photographed arrow tips. Only the estimated manhole
    # changes its offset at the arrow head opposite the parking bays.
    for x in (-311.8,-274.,-253.3,-216.34,-184.71):
        assert seat(COVER,x,coords(x)[1]+(1.252 if x==-253.3 else 1.71))
    assert seat(COVER,-354,64.94)
    for x,y,z,label in ((-338,85.86,0.,'草地'),(-205.33,75.56,0.,'草地'),(-37.42,22.54,.06,'混凝土'),
        (238.51,39,.079,'东广场'),(254.28,81,.079,'东广场'),(170.96,37.59,.079,'东广场'),
        (155.54,82.72,.079,'南北通道'),(308.72,48.35,.079,'东门石铺')):
        assert seat(COVER,x,y,z,label)
    # Fit the nearest free station on the same side. Keep at least 73 mm
    # between castings, with no pressure on the measured lamp positions.
    def fit(k,x,dy):
        for i in range(33):
            for side in (-1,1):
                u=x+side*i*.125
                if seat(k,u,coords(u)[1]+dy):return
        raise ValueError((k,x,dy))
    for x in range(-349,-170):
        if x%12==0 and not -278<x<-268:fit(DRAIN,x,-4.37)
    for x in range(-341,-170,9):
        if abs(x+273)>=5:
            for sign in (-1,1):fit(GRILLE,x,sign*4.545)
    for y in range(-95,6,8):
        assert seat(EAST,-171.43324+.0170728*y+.235,y),y
    for i in (1,5,9,13):
        y=-110.04+7.7*i
        assert seat(WEST,near_west(y)-.226,y),y
    return rows,sh.union_all(busy)

def build(units):
    from kit import box,group,flush
    from street_units import turned
    for k,items in units.items():
        group(k,'道路细节',{'数量':len(items),'说明':'按承托面落位。排水孔、材质、尺寸及位置均为展示推估，未核地下管线。'})
        for x,y,z,_ in items:
            if k==STUD:
                turned(x,y,[(z,.053),(z+.010,.053),(z+.014,.048),(z+.018,.048,'#D49C37'),
                    (z+.024,.042,'#D49C37'),(z+.026,.036,'#D49C37')],'steel',12)
            elif k==COVER:
                # Single, closed casting. Raised treads start exactly at
                # the lid and leave the centre boss and outer bolts clear.
                turned(x,y,[(z,.349),(z+.004,.349),(z+.006,.345),
                       (z+.006,.326,'metal'),(z+.0066,.323,'metal'),
                       (z+.008,.301,'steel'),(z+.009,.294,'steel'),
                       (z+.009,.088,'metal'),(z+.012,.083,'metal'),(z+.012,.061,'steel'),
                       (z+.013,.056,'steel')],'dark',32)
                for i in range(-4,5):
                    for j in range(-4,5):
                        if 4<=i*i+j*j<=21:box(x+i*.058,y+j*.058,z+.0105,.032,.015,.003,'metal',.78)
                for i in range(6):
                    a=tau*i/6
                    turned(x+.282*cos(a),y+.282*sin(a),[(z+.009,.008),(z+.012,.008)],'dark',6)
            else:
                w,h=WIDTHS[k]
                # Lowered tray with a closed rim and individual metal ribs.
                # The dark recess is visible between, never above, the ribs.
                box(x,y,z+.0015,w,h,.003,'dark')
                for s in (-1,1):
                    box(x+s*(w-.024)/2,y,z+.0065,.024,h,.007,'metal')
                    box(x,y+s*(h-.024)/2,z+.0065,w-.048,.024,.007,'metal')
                n={DRAIN:8,GRILLE:11,EAST:9,WEST:9}[k]
                for i in range(n):
                    d=(i+.5)/n-.5
                    if w>h:box(x+d*(w-.048),y,z+.0065,(w-.048)*.54/n,h-.048,.007,'steel')
                    else:box(x,y+d*(h-.048),z+.0065,w-.048,(h-.048)*.54/n,.007,'steel')
        flush(origin=(0.,0.,0.))
