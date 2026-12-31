"""博达楼。全景 1_f 中可见平屋顶、相连的东翼、服务大厅外廊与门前草地。"""
from kit import *
from forecourt import brush
from finishes import course
from random import Random
RED='oldVermilion'
WHITE='#F2EFDD'

def parapet(f,H):
    # The red edge in the new photographs belongs to a flat parapet.
    # Scene 54 shows the middle characters 实、修、德 on separate metal frames.
    b,L=f.block,f.L
    b(L/2,.293,H-.023,L+.987,1.572,.174,'sillSand')
    b(L/2,.739,H+.298,L+.926,.175,.546,'#B44233')
    b(L/2,.677,H+.611,L+1.03,.272,.104,'#824036')
    H+=.354
    b(L/2,-12.972,H-.04,L+.46,.378,.801,RED)
    b(L/2-.062,-12.976,H+.385,L+.446,.417,.086,'stone')
    for side in (-1,1):
        x=L/2+side*(L/2-(.108 if side>0 else .061))
        b(x,-6.127,H-.023,.275,13.67,.761,RED)
        b(x,-6.131,H+.385,.359,13.798,.098,'stone')
    H-=.354
    # Roof membrane patches in the old panorama.
    for j in range(29):
        x=1.214+j*(L-2.381)/28
        b(x,-6.386,H+.061,.024,12.21,.018,'#706C68')
    for t in (2.934,6.13,10.06):
        b(L/2,-t,H+.067,L-1.082,.027,.017,'#756E69')
    H+=.354
    for j,c in enumerate('务本崇实修德精业'):
        x=L*.5+(j-3.5)*5.822
        for side in (-1,1):
            xu=x+.663*side
            b(xu,.217,H+1.01,.052,.058,2.18,'metal')
            b(x,.22,H+1.206+.865*side,1.388,.058,.045,'metal')
            bar(f.pos(xu,.178,H+1.969),f.pos(xu,-1.16,H+.117),.041,.046,'metal')
        b(x,.236,H+1.189,1.399,.036,.035,'steel')
        brush(c,*f.pos(x,.321,H+1.212),1.907,'gold',f.rot,.045)
        b(x+.985,.44,H+.399,.033,.043,.412,'steel')
        b(x+.985,.471,H+.61,.227,.094,.174,'frost')

def office_windows(f,u):
    b=f.block
    for j,z in enumerate((6.042,9.311)):
        for shift,width in [(-3.809,1.407),(0,3.239),(3.809,1.429)]:
            x=u+shift
            f.pane(x,.022,z,width,2.06,2 if shift else 4,WHITE,'glass2',.766)
            if j==0:
                for i in range(round(width/.174)):
                    b(x-width/2+.107+i*.174,.327,z,.024,.041,2.083,'silver')
                for i in (-.68,0,.68):
                    b(x,.329,z+i,width,.035,.026,'silver')
            else:
                for i in range(19):
                    if i in (7,11,12):continue
                    b(x+(i-9)*width/19.27,.127,z-.238,width/19.79,.007,1.476,
                      ['#D3CBC1','#CDC6B9','#C2B9A7','#B7AA94'][i%4])
            b(x,.166,z-1.104,width+.267,.311,.109,'stone')
            if j==0 and shift:
                for n in range(16):
                    a=n*pi/16
                    bar(f.pos(x+.48*cos(a),.354,z+.433+.48*sin(a)),
                        f.pos(x+.48*cos(a+pi/16),.354,z+.433+.48*sin(a+pi/16)),.019,.021,'silver')
                for k in range(-2,3):
                    bar(f.pos(x,.35,z+.446),f.pos(x+.462*sin(.48*k),.35,z+.438+.462*cos(.48*k)),.021,.023,'silver')
    for s in (-1,1):
        for z in (2.113,8.013):
            f.condenser(u+s*5.08,z-.421)
        if s<0:
            for z in (8.551,9.371):f.condenser(u+s*2.291,z)
        elif s>0:f.condenser(u+s*2.291,8.94)
        cyl(*f.pos(u+s*5.624,.146,5.431),.061,10.862,'rainPipe',9)
        b(u+s*4.457,.191,4.078,2.367,.08,.085,'rainPipe')

def rail(f,x1,x2,z1,z2,d):
    # Vertical balusters trace the short stair flights between landings.
    # Pairs of stiff standards separate panels of slender rods on 51_r.
    # Set the rods between the rails so they stop against the underside.
    def p(a,h):
        return f.pos(x1+(x2-x1)*a,d,z1+(z2-z1)*a+h)
    for h,r in ((.044,.026),(.500,.028),(.664,.048)):
        bar(p(0,h),p(1,h),.048,r,'brushed')
    modules=max(1,round(abs(x2-x1)/1.73))
    for k in range(modules+1):
        a=k/modules
        f.block(x1+(x2-x1)*a,d,z1+(z2-z1)*a+.345,.046,.05,.596,'brushed')
    for k in range(modules):
        for j in range(1,12):
            a=(k+j/12)/modules
            f.block(x1+(x2-x1)*a,d,z1+(z2-z1)*a+.2715,.019,.026,.429,'silver')

def gallery(f,j,H):
    """One folded stair slab and one continuous fascia per floor.
    All three runs share levels with the rails and the raised east door.
    """
    from surface_mesh import extrude
    z=.212+j*4.003
    a,b,c,e=2.208,10.769,12.882,f.L
    rise=.172
    end=7*rise
    def piece(profile,d0,d1,mat):
        v,faces=extrude(profile,d0,d1,())
        geo([f.pos(x,d,z+h)for x,h,d in v],faces,mat)
    def strip(low,high,d0,d1,mat):
        lower=[(a,low),(b,low),(c,low+end),(e,low+end)]
        upper=[(x,h+high-low)for x,h in reversed(lower)]
        piece(lower+upper,d0,d1,mat)
    upper=[(a,0),(b,0)]
    for k in range(7):
        x=b+(k+1)*(c-b)/7
        upper.extend([(x,rise*k),(x,rise*(k+1))])
    upper.append((e, end))
    # The main plinth already supports the ground floor. Only the
    # sloped portion and the 155 mm front return remain above it.
    inside=e-.452
    if not j:
        piece([(a,-.243),(b,-.243),(c,end-.243),(inside,end-.243),
               (inside,end),*reversed(upper[:-1])],.0,.155,'sillSand')
        piece([*upper[2:-1],(inside,end),(inside,0)],-2.073,0,'sillSand')
    else:
        piece([(a,-.243),(b,-.243),(c,end-.243),(inside,end-.243),
               (inside,end),*reversed(upper[:-1])],-2.073,.155,'sillSand')
    strip(-.288,.718,.155,.411,'officeApron' if not j else 'officeBand')
    # Continuous rails avoid coincident end posts at the two mitres.
    for q,r,w in ((.041,.026,.038),(.501,.026,.038),(.655,.048,.052)):
        strip(.718+q-r*.5,.718+q+r*.5,.316-w*.5,.316+w*.5,'brushed')
    for i,(x1,x2,m) in enumerate([(a,b,5),(b,c,1),(c,e,3)]):
        def stem(x,width,t,lo,hi,material):
            l=max(a,x-width/2);r=min(e,x+width/2)
            def at(u):return .718+(0 if u<=b else end if u>=c else end*(u-b)/(c-b))
            piece([(l,at(l)+lo),(r,at(r)+lo),(r,at(r)+hi),(l,at(l)+hi)],.316-t/2,.316+t/2,material)
        for k in range(m+(i==2)):
            x=x1+(x2-x1)*k/m
            stem(x,.052,.048,0,.631,'brushed')
            if k==m:continue
            for n in range(1,12):
                stem(x+(x2-x1)*n/(12*m),.019,.026,.054,.488,'silver')
    for x in (4.28,8.922,14.46):
        ceiling=(H-.2485) if j==2 else (z+4.003-.243+(end if x>c else 0))
        cyl(*f.pos(x,-.783,ceiling-.042),.099,.084,'frost',12)

def hall(pts,H):
    from buildings import Wall
    course('officeApron','#B57260','#C8816E','#9E5A49',.421,.249,.005,True,.5)
    course('officeBand','#770419','#9B1020','#560D1B',1.483,.066,.004,True,0)
    f=Wall(pts[1],pts[2])
    # The door's jamb and steps butt against the return, without a miter.
    f.ends=((0.,f.ends[0][1]),None)
    b,L=f.block,f.L
    p=lambda u,d:f.pos(u,d,0)[:2]
    slab(pts,-.154,.212,'granite')
    # Ground-level opening where the stepping path meets the building.
    for a,c in [(0,.217),(1.693,2.213)]:
        b((a+c)/2,.122,1.978,c-a,.521,3.615,RED)
    b(1.108,.135,3.586,2.206,.511,1.072,RED)
    b(1.103,-.941,7.939,2.201,2.581,7.805,RED)
    for a in (.125,1.865):
        b(a,-1.433,1.82,.201,2.844,3.224,'sillSand')
    b(1.052,-1.413,.196,1.743,3.247,.13,'stone')
    for k in range(2):
        b(.953,.467+k*.298,.159-.069*k,1.624,.329,.141,'stone')
    b(1.054,-1.969,1.566,1.852,.138,2.646,'inset')
    b(1.035,-1.846,1.482,1.255,.124,2.467,'darkBronze')
    for side in (-1,1):
        b(.987+side*.329,-1.761,1.642,.608,.059,1.64,'glass3')
        b(.987+side*.084,-1.691,1.406,.038,.101,.531,'silver')
    # White rear wall recesses into the original footprint.
    slab([p(2.073*f.ends[0][1],-2.073),p(L-.452,-2.073),p(L-.452,.006),pts[2],pts[3],pts[0]],.21,H-.13,WHITE)
    slab(pts,H-.128,H+.067,'terrace')
    b(L*.5,.152,H-.113,L+.669,1.247,.271,WHITE)
    b(L*.5,.672,H+.228,L+.765,.212,.508,RED)
    for side in (-1,1):
        b(L/2+side*(L/2-.096),-5.546,H+.236,.256,12.438,.491,RED)
        b(L/2+side*(L/2-.101),-5.538,H+.511,.315,12.463,.081,'stone')
    b(L*.5,-11.403,H+.21,L,.296,.414,RED)
    for i in range(16):b(.741+i*1.07,-5.646,H+.079,.024,10.754,.014,'#847C76')
    for j in range(3):
        z=.212+j*4.003
        if j:
            f.pane(1.067,.389,z+1.681,1.786,2.846,2,'#483631','glass3',.78)
            if j==2:rail(f,.147,2.074,z+.036,z+.036,.601)
        gallery(f,j,H)
        for x in (2.417,5.572,9.218,15.769):
            rise=1.204 if x>12.882 else 0.
            lo=z+rise
            hi=H-.649 if j==2 else z+4.003-.243+rise
            b(x,-1.8815,(hi+lo)*.5,.321,.383,hi-lo,'cream')
        for x,w in [(4.272,1.653),(7.412,2.991),(11.331,1.519)]:
            f.pane(x,-2.045,z+1.66,w,2.357,2 if w<2 else 4,'#51473D','glass3',.714)
            for i in range(int(w/.135)):
                b(x+.089+i*.135-w/2,-1.827,z+1.673,.024,.024,2.472,'steel')
            for s in (-1,1):b(x,-1.811,z+1.676+.676*s,w,.029,.029,'steel')
        for x in (2.894,10.017,14.952):
            base=z+(1.204 if x>12.882 else 0)
            b(x,-1.966,base+1.215,.891,.214,2.43,'darkBronze')
            b(x,-1.8435,base+2.009,.52,.031,.163,'#533D37')
            b(x+.302,-1.828,base+1.1,.095,.062,.038,'silver')
    from site_sections import HALL_LETTERS
    middle,pitch,h=HALL_LETTERS
    for j,c in enumerate('阳光服务大厅'):
        u=middle+(j-2.5)*pitch
        for sign in (-1,1):
            b(u+sign*.154,.435,h,.038,.048,.428,'#78161B')
        f.text(c,u,.462,h,.742,'white',.019)
    from campus_arch import wire_bundle
    wire_bundle(f,6.946,.727,6,5.791,.076)
    for x in (2.179,5.64,9.582,13.057,L-.36):
        b(x,-.803,H-.331,.234,2.462,.636,'cream')
    b(L-.226,.0805,(H-.2485+.212)/2,.452,.149,H-.2485-.212,'#B65142')


def garden():
    """The service entrance, lawn stepping path and roofed display boards."""
    from trees import tree,bush
    from ornamental import hedge
    rng=Random(581)
    group('博达楼｜东翼草坪与服务大厅汀步','景观',
          {'参照':'1_f、51_r、51_f。博达楼东翼为推估位置，院内装置按旧全景推定。'})
    from site_sections import SERVICE_LAWN,SERVICE_SLAB,SERVICE_ANGLE,SERVICE_STEPS
    from site_sections import SERVICE_GRADE
    import service_grass
    service_grass.materials()
    slab(SERVICE_LAWN,-.003,SERVICE_GRADE,'dryLawn')
    w,d,h=SERVICE_SLAB
    a=SERVICE_ANGLE
    from site_sections import service_threshold,nearest_slab
    cap=service_threshold()
    # A flush transition to the higher brick walk. Split the sloping face
    # on a known diagonal rather than relying on automatic n-gon tessellation.
    geo([(x,y,SERVICE_GRADE)for x,y,z in cap]+cap,
        [quads[0],(4,5,6),(6,7,4),*quads[2:]],'stone')
    for x,y in SERVICE_STEPS:
        box(x,y,(h+SERVICE_GRADE)/2,w,d,h-SERVICE_GRADE,'stepTops',a)
        for side in (-1,1):
            off=side*(d/2-.017)
            box(x-sin(a)*off,y+cos(a)*off,h+.0008,w-.03,.007,.0016,'stone',a)
    box(-296.609,93.011,.031,1.279,1.238,.062,'stepTops',a)
    # The north walk is already a continuous slab in the road partition.
    # Only the raised threshold is local to the stepping path.
    import service_detail
    for x,y,h,k in [(-299.274,92.187,5.622,'green'),*service_detail.TREES,(-291.18,74.13,5.81,'round')]:
        obj=tree(x,y,h,k,SERVICE_GRADE)
        obj.scale.x*=1.21;obj.scale.y*=1.234
        if k=='round' and (x,y,h,k)in service_detail.TREES:
            target=5.36 if x<-300 else 9.912
            obj.scale.x=target
            obj.scale.y=target*(.944 if x<-300 else 1.023)
            obj['依据']='校方全景 51_f 与 51_b。树干按原读数，冠幅和高度由轮廓推估。'
        if x==-299.274:
            obj['依据']='51_r 距门廊最近的树根。按相机回投到草面，冠幅沿墙展开。'
            obj.scale.z=6.423
    for x,y in ((-301.94,90.46),(-302.822,89.212)):
        for j in range(5):
            a=tau*j/5
            bush(x+cos(a)*.801,y+sin(a)*.703,.653,rng.uniform(.493,.83),.035,'green')
    service_grass.edge()
    flush(origin=(0,0,0))
    service_grass.scatter()
    service_detail.equipment()
    service_detail.board()
    service_detail.planting()
    group('老教学区｜拱棚橱窗与树池','校园设施',{'参照':'54_r、49_l 与 51_f 的立柱、台阶与橱窗，展示内容简化'})
    for cx,cy,angle in [(-330.764,82.282,.099),(-230.785,74.953,0),(-207.975,75.346,0)]:
        def pt(u,d,z):return (cx+u*cos(angle)+d*sin(angle),cy+u*sin(angle)-d*cos(angle),z)
        for q in (-1,1):
            cyl(*pt(1.796*q,0,1.113),.064,2.18,'brushed',10)
            cyl(*pt(1.796*q,0,.36),.121,.613,'steel')
        box(cx,cy,1.451,3.669,.114,1.494,'brushed',angle)
        box(*pt(0,.073,1.451),3.492,.031,1.32,'lacquer',angle)
        box(*pt(0,.096,1.769),1.317,.019,.059,'gold',angle)
        for i in range(4):
            for side in (-1,1):
                box(*pt(side*.809,.096,1.541-.102*i),1.394 if i!=3 else .997,.016,.031,'#DDA481',angle)
        # The shallow barrel-shaped canopy protects each display case.
        for i in range(12):
            a,b=(i-6)*.126,(i-5)*.126
            def edge(t):return (.878*sin(t),1.529+.877*cos(t))
            face([pt(u,*edge(t))for u,t in [(-2.,a),(-2.,b),(2.,b),(2.,a)]],'#CBBC8C')
            for t in (-1.991,0,1.991):
                bar(pt(t,*edge(a)),pt(t,*edge(b)),.043,.052,'brushed')
    for x,y in service_detail.BODA_BEDS:
        from site_beds import stone_frame
        stone_frame(x,y,3.689,3.685,0,.2215,.109,'curb')
        box(x,y,.138,3.471,3.467,.276,'soil')
        pts=[(x-1.427,y-1.421),(x+1.427,y-1.421),(x+1.433,y+1.418),(x-1.436,y+1.418)]
        for j in range(4):hedge([pts[j],pts[(j+1)%4]],.657,.202,.561,rng,False)
    for xx,yy,h in ((-333.071,79.347,8.864),(-313.449,79.462,9.131),(-228.296,81.84,13.131),(-211.552,81.62,12.864)):
        if xx==-313.449:
            t=tree(-280.925,87.102,7.172,'round',SERVICE_GRADE,seed_xy=(xx,yy))
            t.scale.x*=.672;t.scale.y*=.711
            t['依据']='51_b 箱体以东的成片乔木。沿用旧前坪重复树池的配景实例，单株身份与位置待核。'
            continue
        t=tree(xx,yy,h,'avenue' if xx>-245 else 'round',.264 if xx<-245 else .038)
        if xx>-245:
            t.scale.x*=1.06;t.scale.y*=1.209
            for d in (-.82,.82):
                box(xx+d,yy,.112,.134,1.706,.143,'stone')
                box(xx,yy+d,.112,1.542,.134,.143,'stone')
            box(xx,yy,.076,1.54,1.54,.069,'soil')
    for side in (-1,1):
        for x,y,span in [(-219.773,85.284,6.281),(-323.768,90.213,4.303)]:
            near=x+side*4.594
            outer=near+side*span
            box((near+outer)/2,y,.118,span+.52,1.146,.151,'stoneCourse')
            box((near+outer)/2,y,.201,span+.352,.948,.038,'soil')
            hedge([(near,y),(outer,y)],.841,.201,.678 if x<-300 else .507,rng,x>-300)
    flush()

