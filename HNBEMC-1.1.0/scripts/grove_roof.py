"""Hexagonal pavilion. A closed, indexed sweep from the finial down to
the lower eaves and back to the ceiling. All dimensions are project estimates.
"""
from math import sin,cos,tau
from site_sections import PAVILION
from track_stations import PAVILION_PHASE,EAVE_SECTIONS

SHED='六角亭｜青石基座、柱础与朱漆柱'
ROOF='六角亭｜双重攒尖顶与绿琉璃瓦'
RED='arborRed'
OCHRE='arborGold'
IRON='arborTimber'
JADE='arborJade'
PALE='arborEmerald'
DARK='arborPan'
BOARD='arborTablet'
FLOOR=.4485
BELT=3.2315
TILES=(28,20)

def palette():
    from finishes import plain
    # The table pedestal and column shoulders are cut from stone, without
    # the 820 x 491 mm paving joints. A 3-D grain also closes around the
    # turned shaft without a discontinuity at the last meridian.
    plain('arborGranite','#989384','#C8C3B5',3.53,175,.0016,.612)
    for key,a,b,scale,micro,depth,rough,coat in [
      (RED,'#801E17','#B22C19',.881,156,.00063,.427,.103),
      (OCHRE,'#956D38','#DAA94B',4.16,259,.0005,.34,.163),
      (IRON,'#2D1C19','#663728',2.64,117,.0011,.582,.057),
      (JADE,'#10372D','#205241',1.991,267,.00054,.287,.365),
      (PALE,'#164034','#31614C',1.527,241,.00054,.254,.35),
      (DARK,'#0D261E','#1D4133',2.924,177,.0006,.374,.28),
      (BOARD,'#B7B09F','#D0C6B4',3.43,169,.00062,.641,.05)]:
        mat=plain(key,a,b,scale,micro,depth,rough)
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Coat Weight'].default_value=coat
        shader.inputs['Coat Roughness'].default_value=rough*.77

def xy(side,t,r):
    a=PAVILION_PHASE+tau*side/6
    b=a+tau/6
    return PAVILION[0]+r*((1-t)*cos(a)+t*cos(b)),PAVILION[1]+r*((1-t)*sin(a)+t*sin(b))

def roof():
    xyz=[];faces=[];mats=[];rounded=[]
    def panel(f,material,smooth):
        if smooth:rounded.append(len(faces))
        faces.append(f);mats.append(material)
    def add(q):
        xyz.append(q)
        return len(xyz)-1
    previous=[]
    # For changes of resolution, compare integer angular stations. The
    # underside has no need for the top's six positions per tile. Leave no
    # hanging vertices on the back of the fascia or along the collar.
    def sweep(n,r,z,mat,smooth=False,round_section=False):
        nonlocal previous
        row=[]
        for j in range(6*n):
            i,k=divmod(j,n)
            u=k/n
            w=r(i,k,u) if callable(r) else r
            h=z(i,k,u) if callable(z) else z
            if round_section:
                a=PAVILION_PHASE+tau*j/(6*n)
                x,y=PAVILION[0]+w*cos(a),PAVILION[1]+w*sin(a)
            else:x,y=xy(i,u,w)
            row.append(add((x,y,h)))
        a=len(previous);b=len(row)
        if not a:
            centre=add((*PAVILION,xyz[row[0]][2]))
            for k,j in enumerate(row):panel((centre,row[k-1],j),mat,False)
        else:
            left=right=0
            while left<a or right<b:
                s=(left+1)*b;t=(right+1)*a
                loop=[previous[left%a],row[right%b]]
                if t<=s:
                    right+=1
                    loop.append(row[right%b])
                if s<=t:
                    left+=1
                    loop.append(previous[left%a])
                j=(right-1 if t<=s else right)%b
                i,k=divmod(j,n)
                panel(tuple(loop),mat(i,k,(k+.5)/n) if callable(mat) else mat,smooth)
        previous=row
    # Cast finial. The original top and the twelve wing points are kept
    # as surveyable vertices. Horizontal ledges have their own normals.
    for r,h,m in ((.010,7.368,IRON),(.044,7.27,IRON),(.084,7.186,IRON),
                  (.12,7.16,OCHRE),(.136,7.104,OCHRE),(.14,7.08,OCHRE),
                  (.174,7.05,OCHRE),(.171,7.018,IRON),(.131,6.981,OCHRE),
                  (.125,6.956,OCHRE),(.135,6.914,JADE),(.194,6.845,PALE),(.226,6.763,JADE)):
        sweep(4,r,h,m,True,True)

    def cover(tier):
        ri,ro,z,rise,curl=EAVE_SECTIONS[tier]
        count=TILES[tier]
        n=count*6
        def level(r,u):
            v=(r-ri)/(ro-ri)
            return z+rise*(1.-v)**1.82+curl*abs(2*u-1)**3*v*v
        # Extent of the rolls, stepped laps and swept hip, tapering
        # towards the apex of the upper roof.
        def section(r,lap=0.):
            v=(r-ri)/(ro-ri)
            gain=min(1.,r/1.74)
            def height(i,k,u):
                j=min(k,n-k)
                roll=(.037,.029,.001,-.006,.001,.029)[k%6]*gain
                hip=(.099+.136*v**12)*max(0,1.-j/3)**1.3
                return level(r,u)+lap+roll+hip
            return height
        def colour(i,k,u):
            if min(k,n-1-k)<2:return PALE
            slot=k//6
            if k%6 in (2,3):return DARK if (slot+i)%3 else JADE
            return PALE if (slot+2*i)%4==1 else JADE
        first=.338 if tier else 1.467
        sweep(count,first-.068,lambda i,k,u:level(first-.068,u)+.051,DARK)
        sweep(n,first,section(first),colour)
        for j in range(1,6):
            r=first+(ro-first)*j/5
            sweep(n,r-.064,section(r-.064,.009),colour,True)
            sweep(n,r-.022,section(r-.022,.018),colour,True)
            if j<5:sweep(n,r,section(r),DARK)
        sweep(n,ro,section(ro,.012),colour,True)
        # Each scallop shares its top edge with the glazed roll. The
        # crease at k=0 retains the measured corner level of the old eave.
        sweep(n,ro,lambda i,k,u:level(ro,u)-(0.,.006,.026,.033,.026,.006)[k%6],PALE)
        sweep(n,ro-.027,lambda i,k,u:level(ro,u)-.061,JADE)
        sweep(count,ro-.061,lambda i,k,u:level(ro,u)-.077,IRON)
        sweep(count,ro-.061,lambda i,k,u:level(ro,u)-.164,RED)
        sweep(count,ro-.094,lambda i,k,u:level(ro,u)-.175,IRON)
        sweep(count,ro-.094,lambda i,k,u:level(ro,u)-.221,RED)
        # Under the two tiers the red lining follows the same eave curve.
        for r in ([2.064,1.734,1.499] if tier else [2.958,2.662,2.369]):
            sweep(count,r,lambda i,k,u:level(r,u)-.211,
                  lambda i,k,u:IRON if k%2 else RED)
    cover(1)
    # Upper window lantern. Thirteen narrow gold uprights per bay are
    # relief on the panel. The returned sill meets the lower roof directly.
    for r,z,m in ((1.481,5.572,RED),(1.444,5.477,IRON),(1.389,5.46,OCHRE),
                  (1.389,5.4,RED)):
        sweep(28,r,z,m)
    def lantern(i,k,u):
        if k==0:return 1.454
        if k in (1,55):return 1.425
        return 1.339 if k%4 in (0,1) else 1.304
    def colour(i,k,u):
        if min(k,55-k)<3:return RED
        return OCHRE if k%4==0 else DARK
    sweep(56,lantern,5.368,IRON)
    sweep(56,lantern,4.823,colour)
    sweep(28,1.415,4.782,IRON)
    sweep(28,1.415,4.724,RED)
    cover(0)
    # Stepped bearing over the six column heads. Raised red corners and
    # recessed infill replace embedded girder boxes. The source does not
    # resolve the text of the small tablet, so the insert is unlettered.
    def bracket(r,off):
        return lambda i,k,u:r+off*max(0,1.-min(u,1-u)*9)
    for r,h,m in ((bracket(2.171,.109),3.949,IRON),(bracket(2.152,.106),3.865,RED),
                  (bracket(2.105,.101),3.814,IRON),(bracket(2.105,.101),3.76,RED),
                  (2.096,3.695,IRON),(2.083,3.678,RED),(2.083,3.625,IRON),
                  (2.062,3.609,IRON)):
        sweep(28,r,h,m)
    def frieze(i,k,u):
        return 2.078 if i==5 and .211<u<.789 else 2.034
    def relief(i,k,u):
        if (i==5 and .22<u<.78):return BOARD
        return RED if u<.098 or u>.902 else IRON
    sweep(28,frieze,3.589,IRON)
    sweep(28,frieze,3.289,relief)
    for r,h,m in ((2.144,3.273,IRON),(2.144,BELT,RED),(1.734,BELT,RED),
                  (1.734,3.295,IRON),(1.781,3.325,RED),(1.781,3.658,RED),
                  (1.738,3.716,IRON),(1.738,3.819,RED)):
        sweep(28,r,h,m)
    for r,h,m in ((1.525,4.076,IRON),(1.106,4.403,RED),(1.106,4.763,RED),
                  (1.175,4.835,IRON),(1.175,5.334,DARK),(1.123,5.409,IRON),
                  (1.123,5.74,RED),(.937,5.787,IRON),(.726,5.934,RED),
                  (.359,6.247,IRON),(.339,6.308,RED)):
        sweep(5,r,h,m)
    centre=add((*PAVILION,xyz[previous[0]][2]))
    for k,j in enumerate(previous):panel((centre,j,previous[k-1]),DARK,False)
    return (xyz,faces,mats),rounded

def turned(x,y,n,sections):
    """An ordered section, from bottom to top, including annular shoulders."""
    xyz=[];faces=[];mats=[];smooth=[]
    for j,(r,z,m)in enumerate(sections):
        xyz.extend((x+r*cos(i*tau/n),y+r*sin(i*tau/n),z)for i in range(n))
        if not j:continue
        for i in range(n):
            a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
            if z!=sections[j-1][1]:smooth.append(len(faces))
            faces.append((a,b,b+n,a+n));mats.append(m)
    faces.extend((tuple(reversed(range(n))),tuple(range(len(xyz)-n,len(xyz)))))
    mats.extend((sections[0][2],sections[-1][2]))
    return (xyz,faces,mats),smooth

def column(i):
    x,y=xy(i,0,1.939)
    return turned(x,y,18,[
        (.246,FLOOR,'stone'),(.246,.6055,'stone'),(.213,.6055,'stone'),
        (.213,.681,'arborGranite'),(.172,.681,'arborGranite'),(.172,.8015,'stone'),
        (.123,.8015,'stone'),(.123,.8415,RED),(.132,.8415,OCHRE),
        (.132,.8885,OCHRE),(.123,.8885,OCHRE),(.123,3.018,RED),
        (.132,3.018,OCHRE),(.132,3.069,OCHRE),(.123,3.069,OCHRE),
        (.123,3.105,RED),(.144,3.105,IRON),(.144,3.154,IRON),
        (.155,3.154,RED),(.155,BELT,RED)])

def rail(side):
    from stepped_shell import envelope
    # Nine posts and two returned rails share boundary vertices with
    # the seat and bottom stretcher. Leave both opposite entrances open.
    uprights=[k*.166 for k in range(-4,5)]
    xs=sorted([-.832,-.808,-.789,.789,.808,.832]+[u+t for u in uprights for t in (-.0235,.0235)])
    ys=[-.2335,-.2055,.113,.1345,.1755,.197,.2055,.2335]
    zs=[FLOOR,.856,.966,.9775,1.0425,1.2955,1.3745]
    def member(x,y,z):
        d=min(abs(x-v)for v in uprights)
        if z>1.2955:
            if .113<y<.197:return IRON
        elif z>.9775:
            if z<1.0425 and abs(x)<.808:return 'oak'
        elif .856<z<.966 and abs(x)<.789 and abs(y)<.2055:return IRON
        if d<.0235 and .1345<y<.1755:return IRON
    def point(u,d,z):
        a=PAVILION_PHASE+(side+.5)*tau/6
        x,y=xy(side,.5,1.939)
        return x+d*cos(a)-u*sin(a),y+d*sin(a)+u*cos(a),z
    return envelope((xs,ys,zs),member,point,reverse=True,split_top=True)

def table_set():
    x,y=PAVILION
    yield turned(x,y,32,[(.239,FLOOR,'arborGranite'),(.239,.9685,'arborGranite'),
                         (.642,.9685,'stone'),(.665,.993,'stone'),(.665,1.081,'stone'),
                         (.649,1.0955,'stone')])
    for i in range(4):
        a=tau*i/4+PAVILION_PHASE
        yield turned(x+1.07*cos(a),y+1.07*sin(a),16,
                     [(.156,FLOOR,'stone'),(.156,.781,'stone'),(.212,.781,'stone'),
                      (.223,.794,'stone'),(.223,.853,'stone'),(.212,.865,'stone')])

def assemble():
    from bend_walk import hexagon,COL
    from stepped_shell import emit
    from kit import group,flush,B
    def smooth(part):
        mesh,ids=part
        B.smooth.extend([i+len(B.faces)for i in ids])
        emit(mesh)
    palette()
    group(SHED,COL,{'依据':'校方旧全景 50 左侧，亭形和位置估计，石桌、坐凳和栏杆细部为推排。','位置参考_m':PAVILION})
    hexagon()
    for i in range(6):
        smooth(column(i))
        if i not in (0,3):emit(rail(i))
    for part in table_set():smooth(part)
    flush()
    group(ROOF,COL,{'依据':'保留 50_l 定位的六角亭上、下檐翼角与顶尖。瓦垄、垂脊、槛窗与梁枋细部为推测。匾额不可读，留白。'})
    smooth(roof())
    flush()
