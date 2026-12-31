"""West entrance. Panel joints, lamp yokes, compressed gates, control booths.
The school VR records the frontage before the park works. Street stalls,
temporary advertisements and crossing overhead utility lines are omitted.
"""
from kit import *
from gate_stations import *
from forecourt import trim
from east import between

COL='西门｜旧门楼细部'
def soffit():
    from finishes import plain
    plain('oldPillar','#361E20','#60312C',2.2,77,.003,.247)
    plain('oldMirror','#261721','#4C2A21',3.344,67,.0021,.207)
    plain('oldLintel','#754938','#8F5841',2.919,108,.0035,.423)
    # The paler sheets have the same joints, grain and finish as the
    # neighbouring facing, independent of the backing stone.
    plain('oldLintelLight','#754938','#8F5841',2.919,108,.0035,.423)
    plain('oldTrim','#715446','#C49F7D',2.5,141,.003,.27)
    addmat('stainlessOld','#9B9C99',.31,.764)
    group('西门｜覆面石板、暗缝和檐底线脚',COL,{'参考':'旧全景 56_r、56_b。门额和灯位按两面共站反推，南侧墙端为估计'})
    L=GATE_NORTH-GATE_SOUTH
    x=-357.65
    grid=22
    for j in range(grid):
        y=GATE_SOUTH+(j+.5)*L/grid
        # Cladding stops on either side of the mirror strip.
        lo=y-L/grid/2+.005
        hi=y+L/grid/2-.005
        for u,v in ((lo,min(hi,FACE_Y-.608)),(max(lo,FACE_Y+.608),hi)):
            if v<=u+.003:continue
            for i in range(3):
                mat='oldLintel' if (j*3+i)%11 else 'oldLintelLight'
                box(x-1.642,(u+v)/2,5.315+(i+.5)*.79,.034,v-u,.778,mat)
        box(x,y,5.206,3.234,L/grid-.014,.066,'ivoryPanels')
        # Keep the recessed downlights off the two solid end walls and columns.
        for k in (-1,1):
            if j%3==1 and 57<y<71 and min(abs(y-q)for q in (SOUTH_PYLON,NORTH_PYLON))>.68:
                cyl(x+.99*k,y,5.156,.129,.034,'oldTrim',18)
                cyl(x+.99*k,y,5.1295,.108,.019,'frost',18)
    for s in (-1,1):
        box(x+s*1.666,63.23,5.139,.048,L,.2,'oldTrim')
        box(x+s*1.694,63.23,5.225,.008,L,.052,'steel')
        box(x+s*1.69,63.23,7.7175,.010,L,.065,'oldTrim')
    trim('檐口压边',.003)
    for name,y in [('南',SOUTH_PYLON),('北',NORTH_PYLON)]:
        group('西门｜'+name+'侧细柱与石座',COL)
        for bottom,top,w,d,m in ((GROUND,.232,2.53,.958,'granite'),(.232,.512,2.461,.903,'oldMirror'),
            (.512,.597,2.51,.918,'oldTrim'),(.597,5.015,2.361,.787,'oldPillar'),
            (5.015,5.173,2.466,.861,'oldMirror')):
            box(x,y,(bottom+top)/2,w,d,top-bottom,m)
        for side in (-1,1):
            for i in range(6):
                box(x+side*1.1945,y,.597+(i+.5)*4.418/6,.028,.606,4.418/6-.011,'oldMirror')
            for k in (-1,1):
                box(x+side*1.203,y+k*.351,2.806,.045,.085,4.418,'oldPillar')
        trim('收边圆角',.005)
    group('西门｜六座挑臂投光灯、线管与安装座',COL)
    for i,y in enumerate(SPOTS):
        # Luminaires are pitched towards the plaque and fixed with side trunnions.
        x=LAMP_X; z=LAMP_Z+.029*cos(i*1.21)
        box(x+1.296,y,7.76325,.249,.261,.0265,'steel')
        for s in (-1,1):
            cyl(x+1.297,y+.088*s,7.791,.017,.029,'brushed',6)
        beam((x+1.306,y,7.782),(x+.02,y,z-.165),.038,'metal',10)
        beam((x+.02,y-.266,z-.164),(x+.02,y+.266,z-.164),.031,'metal',8)
        for s in (-1,1):
            bar((x+.02,y+s*.241,z-.171),(x,y+s*.241,z+.011),.04,.054,'metal')
            beam((x,y+s*.211,z),(x,y+s*.273,z),.042,'brushed',10)
        # Tilt lens, frame and cooling fins on a common axis.
        from mathutils import Matrix
        before=len(B.verts)
        box(x,y,z,.184,.441,.322,'#4C4D47')
        box(x+.096,y,z,.044,.469,.355,'brushed')
        box(x+.121,y,z,.013,.415,.302,'frost')
        for j in range(6):
            box(x-.121,y+(j-2.5)*.068,z,.096,.029,.272,'metal')
        a=Vector((x,y,z));R=Matrix.Rotation(.819,3,'Y')
        for j in range(before,len(B.verts)):
            B.verts[j]=tuple(a+R@(Vector(B.verts[j])-a))
        beam((x-.081,y,z-.112),(x+.247,y+.054,z-.204),.013,'#2D2C27',6)
    flush()

def fold(a,b,side):
    group('西门｜'+side+'侧不锈钢伸缩门',COL)
    end=-358.943
    d=b if side=='南' else a
    # Neither the scissor frame nor its wheels should pass through the motor.
    aa,bb=(a,b-.184) if side=='南' else (a+.184,b)
    n=max(3,round((bb-aa)/.166))
    for i in range(n+1):
        y=aa+(bb-aa)*i/n
        x=end+(i%2)*.028
        for s in (-1,1):
            cyl(x+.21*s,y,1.01,.034,1.452,'stainlessOld',10)
            cyl(x+.207*s,y,.247,.049,.164,'metal',8)
            cyl(x+.207*s,y,1.59,.043,.134,'brushed',10)
            if i<n:
                dy=(bb-aa)/n
                for j in range(2):
                    z0=.435+.547*j
                    beam((x+.164*s,y,z0),(x+.164*s,y+dy,z0+.546),.016,'stainlessOld',8)
                    beam((x+.127*s,y,z0+.546),(x+.127*s,y+dy,z0),.016,'brushed',8)
            if i%3==0 and (i<n or (bb-aa)>.86):
                beam((x+s*.153,y,.145),(x+s*.252,y,.145),.103,'#333230',16)
                beam((x+s*.252,y,.145),(x+s*.279,y,.145),.042,'brushed',10)
        for k in range(8):
            def p(t):
                return x+.21*cos(pi*t),y,1.736+.221*sin(pi*t)
            beam(p(k/8),p((k+1)/8),.035,'stainlessOld',8)
    box(end,d,1.065,.593,.258,1.716,'brushed')
    for s in (-1,1):
        beam((end+s*.147,d,.146),(end+s*.227,d,.146),.104,'#333230',16)
    box(end-.312,d,1.41,.031,.228,.761,'#222D37')
    for j in range(4):
        box(end-.336,d,1.154+.149*j,.017,.142,.036,'steel')
    bar((end,a,GROUND+.012),(end,b,GROUND+.012),.067,.024,'metal')
    flush()

def panels():
    # The west face is polished stone with a full-height inlay. Inside
    # the campus the sill interrupts it. There is a shallow door and side
    # service window in the north return. Use actual reveals.
    x=LOCAL_X
    w,e=x-1.5225,x+1.5225
    s,n=51.003,56.759
    out=-359.346
    group('西门｜南侧门房、门洞与内墙',COL,{'取形依据':'全景 54_f 见内窗、侧门及转角窗。窗台、洞深及门扇为推估。'})
    # Interior backing and continuous plinth. The north return is set
    # behind a 14 cm reveal, including at floor level.
    box(x,53.811,(5.173+WALK)*.5,3.045,5.616,5.173-WALK,'westStone')
    for a,b in [(w,w+.067),(w+.067,w+1.572),(w+1.572,w+1.838),(w+1.838,w+2.827),(w+2.827,e)]:
        limits=[(WALK,5.173)]
        if a==w+.067:limits=[(WALK,1.1),(2.842,5.173)]
        elif a==w+1.838:limits=[(2.592,5.173)]
        for z0,z1 in limits:box((a+b)/2,n-.07,(z0+z1)/2,b-a,.14,z1-z0,'westStone')
    box(w+.8195,n-.099,1.971,1.505,.082,1.742,'westEntrance')
    for xx in [w+.1,w+.8195,w+1.539]:box(xx,n-.035,1.971,.058,.046,1.742,'stainlessOld')
    for h in (1.131,2.436,2.811):
        for xx in (w+.45975,w+1.17925):box(xx,n-.035,h,.6615,.046,.062,'stainlessOld')
    box(w+.8195,n+.016,1.057,1.593,.246,.086,'granite')
    box(w+2.3325,n-.105,1.3105,.989,.07,2.563,'oldPillar')
    box(w+2.3325,n-.064,1.833,.816,.012,1.309,'westEntrance')
    for xx in (w+1.871,w+2.794):box(xx,n-.035,1.3105,.066,.070,2.563,'darkBronze')
    box(w+2.3325,n-.035,2.561,.857,.07,.062,'darkBronze')
    bar((w+2.015,n+.024,1.045),(w+2.015,n+.024,1.479),.032,.036,'oldTrim')
    for h in (1.061,1.463):beam((w+2.015,n-.069,h),(w+2.015,n+.024,h),.017,'oldTrim',10)
    box(x,s-.015,.1895,3.045,.03,.321,'#563931')
    box(e+.041,(s+n)/2,.1895,.082,n-s,.321,'#563931')
    # Shiny panel system. The backing has a return rather than extending
    # through the low window on the campus side.
    group('西门｜徽墙挂板与竖向镜面饰带',COL)
    addmat('crestBand','#D0C7D0',.289,.808)['参照']='旧全景 56，饰带顶端泛冷白色。背面门窗仍使用原有拉丝金属。'
    for j in range(7):
        lo=s+j*(n-s)/7+.005
        hi=s+(j+1)*(n-s)/7-.005
        for a,b in ((lo,min(hi,FACE_Y-.608)),(max(lo,FACE_Y+.608),hi)):
            if b<a+.005:continue
            for i in range(6):
                box(w-.062,(a+b)/2,.194+(i+.5)*.829,.124,b-a,.819,'oldMirror')
    box(w-.062,(s+n)/2,(WALK+.194)/2,.124,n-s,.194-WALK,'#563931')
    box(w-.065,FACE_Y,(.194+5.173)/2,.13,1.216,5.173-.194,'oldPillar')
    for j in range(9):
        mat='westReflection' if j<6 else 'crestBand'
        box(out,FACE_Y,.194+(j+.5)*.82,.084,1.16,.809,mat)
    for sign in (-1,1):
        box(out-.051,FACE_Y+sign*.594,3.884,.036,.028,7.38,'stainlessOld')
    # Pale reveal and a blue-black two-leaf casement in the reverse photo.
    addmat('oldSash','#191D2B',.156,.483)
    u=INNER_Y
    box(e+.115,u,1.149,.23,1.734,.062,'granite')
    box(e+.029,u,1.90,.058,1.608,1.44,'oldMirror')
    for sign in (-1,1):
        box(e+.072,u+sign*.389,1.90,.028,.714,1.33,'oldSash')
        box(e+.091,u+sign*.77,1.90,.066,.065,1.44,'brushed')
    box(e+.091,u,1.90,.066,.062,1.44,'brushed')
    for z in (1.2075,2.5925):
        for sign in (-1,1):
            box(e+.091,u+sign*.38425,z,.066,.7065,.055,'brushed')
    for k in range(6):
        # Narrow horizontal gaskets separate the dark upper sheets.
        z=2.62+(7.568-2.62)*(k+.5)/6
        box(-355.99,u,z,.059,1.53,(7.568-2.62)/6-.008,'westReflection')
    for sign in (-1,1):box(-355.98,u+sign*.784,5.094,.078,.038,4.948,'stainlessOld')
    box(e+.054,u,3.8965,.108,1.609,2.553,'oldPillar')
    trim('墙面压缝',.004)
    for a,b,side in FOLDS:fold(a,b,side)
    group('西门｜门旁护栏和地面导向',COL)
    for y in (59.176,60.026,68.977,70.18):
        box(-359.716,y,.128,.362,.344,.172,'#62645D')
        cyl(-359.716,y,.682,.044,.936,'silver',10)
        for h in (.532,.815):cyl(-359.716,y,h,.046,.104,'#3161A4',10)
        sphere(-359.716,y,1.171,.061,.061,.061,'steel',10)
    for y in (62.342,66.225):
        for i in range(3):
            x=-360.733+1.652*i
            box(x,y,.074,.426,.439,.064,'#514F39')
            cyl(x,y,.292,.189,.372,'#E7A732',16,.105)
            cyl(x,y,.531,.105,.106,'white',16,.081)
            cyl(x,y,.655,.081,.142,'#E7A732',16,.049)
        for a in range(4):
            bar((-358.723+a*.766,y-.75,.0445),(-358.723+a*.766,y+.75,.0445),.087,.005,'roadline')
    flush()

def watch_room():
    x=LOCAL_X
    group('西门｜北侧门柱与石座',COL)
    box(x,72.81,(WALK+.869)/2,2.97,2.35,.869-WALK,'#563931')
    box(x,72.81,3.021,2.75,2.04,5.173-.869,'westStone')
    for z in between(.891,5.099,6):
        for i in (-1,1):
            box(x+i*1.381,72.81,z,.012,2.04,.016,'#724A3D')
            box(x,72.81+i*1.026,z,2.75,.012,.016,'#724A3D')
    group('西门｜北门房和道闸', '重点建筑',{'参照':'全景 56_r 的门房檐口，54_f 宿舍一侧。柱旁留出凹口，门房外形及窗格按近照推估。'})
    # Keep the southern edge behind the full granite plinth and notch
    # both roof courses around the north stone post.
    box(x,77.393,(WALK+.998)/2,5.8,6.768,.998-WALK,'stone')
    box(x,77.473,2.296,5.56,6.544,2.596,'westStone')
    for dx,south,back,z0,z1,col in ((3.38,WATCH_END+.06,81.291,3.594,4.38,'westStone'),
                                     (3.42,WATCH_END,81.36,4.38,4.52,'metal')):
        slab([(x-dx,south),(x-1.412,south),(x-1.412,73.874),(x+1.412,73.874),
               (x+1.412,south),(x+dx,south),(x+dx,back),(x-dx,back)],z0,z1,col)
    box(x-3.421,76.625,3.655,.082,9.353,.122,'oldTrim')
    for side in (-1,1):
        # Actual mullions, separated glass panels and projecting sill.
        for i in range(6):
            y=77.42+(i-2.5)*.91
            for z,h in ((1.922,1.586),(2.972,.414)):
                box(x+side*2.827,y,z,.094,.87,h,'westReflection')
            for z in (1.107,2.74,3.201):
                box(x+side*2.874,y,z,.188,.87,.044,'stainlessOld')
        for i in range(7):
            box(x+side*2.874,77.42+(i-3)*.91,2.154,.188,.04,2.138,'oldMirror')
        for sign in (-1,1):
            box(x+side*2.991,77.42,2.154+sign*1.125,.422,5.648,.112,'oldPillar')
        for k in (-1,1):
            cyl(x+side*2.87,77.42+k*3.128,1.819,.044,3.55,'rainPipe',12)
            for h in (.352,1.37,2.54,3.48):cyl(x+side*2.87,77.42+k*3.128,h,.053,.043,'brushed',12)
    for sign in (-1,1):
        for j in (-1,1):
            box(x+sign*2.12+j*.263,74.153,2.1,.482,.096,2.062,'oldSash')
        for j in (-1,0,1):box(x+sign*2.12+j*.526,74.109,2.1,.044,.184,2.146,'brushed')
        for j in (-1,1):box(x+sign*2.12,74.109,2.1+j*1.052,1.008,.184,.042,'brushed')
    flush()

def machines():
    for i,y in enumerate(CHECKPOINTS,1):
        x=BOX_X
        group('西门｜闸机 '+str(i),COL,{'说明':'历史门禁外观推估，保持中央通道开放。'})
        box(x,y,.107,1.97,.39,.13,'steel')
        box(x,y,.638,1.936,.362,.802,'silver')
        box(x,y,.2045,1.951,.375,.065,'brushed')
        box(x,y,1.103,2.09,.43,.128,'metal')
        box(x-.856,y,1.257,.265,.346,.18,'oldPillar')
        box(x-.856,y,1.363,.265,.346,.032,'glass2')
        for du in (-.638,.852):
            box(x+du,y,1.171,.092,.179,.008,'#34724D' if du>0 else '#984330')
        for sign in (-1,1):
            for t in (-.47,.47):
                box(x+t,y+sign*.184,.669,.024,.006,.654,'brushed')
            for j in range(7):
                box(x-.256+j*.086,y+sign*.185,.407,.04,.008,.121,'steel')
        trim('不锈钢圆角',.011)
    group('西门｜道闸立杆',COL)
    x=-358.05;y=66.947
    cyl(x,y,.109,.179,.134,'brushed',16)
    cyl(x,y,.693,.158,1.034,'steel',16)
    for i in range(7):
        box(x,y,1.322+i*.224,.102,.125,.224,'white' if i%2==0 else 'red')
    flush()

def paint():
    from avenue_paint import build
    build(west=True)
