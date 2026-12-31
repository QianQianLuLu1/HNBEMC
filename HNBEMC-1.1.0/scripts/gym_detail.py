"""Recessed corner fenestration, folded stairs, eaves and the water tower."""
from kit import *
from random import Random
from east import between,pane,block
from forecourt import trim
from gym_geometry import (CX,CY,WALL_W,WALL_E,WALL_N,WALL_S,HALF_WIDTH,BAY,PROJECTION,
    WING_WIDTH,DECK_X,DECK_Y,STAIR_WIDTH,BAL_TOP,RUN,LOWER_RUN,SIGN_HALF,SIGN_TOP,ISLAND,NW_GARDEN,NW_HYDRANT,soffit)

def eave_finish():
    from finishes import reset,noise,ramp,bump,times
    from surface_detail import remap,mask
    from gym_geometry import panel_pitch
    spacing=panel_pitch()
    m,node,sh,link,g=reset('gymSoffit','#8F8F8F',.522,.074)
    m['按面米制']='檐底'
    m['檐底排板节距_m']=spacing
    m['排板依据']='按校方 gym.jpg 近侧檐底的重复间距估算。U 沿檐宽，V 沿弧长。'
    channel=node('UVMap',-1810,465)
    channel.uv_map='米制展开'
    channel.label='铺板坐标 · 米'
    joint=node('TexBrick',-1496,465)
    joint.label='通长吊顶板 · 暗缝'
    joint.offset=0
    link(channel.outputs['UV'],joint.inputs['Vector'])
    for k,v in [('Color1',linear('#8C8C8B')),('Color2',linear('#929190')),('Mortar',linear('#646363')),
                ('Scale',1.),('Mortar Size',.0078),('Mortar Smooth',.685),('Brick Width',spacing),('Row Height',100.)]:
        joint.inputs[k].default_value=v
    assert joint.inputs['Row Height'].default_value>=98.
    cam=node('CameraData',-1481,-174)
    fade=remap(node,link,cam.outputs['View Distance'],-1216,-176,24.,94.,1.,.045)
    tone=node('MixRGB',-922,463)
    tone.label='远处过渡至整板平均反射'
    link(fade,tone.inputs[0]);tone.inputs[1].default_value=linear('#8B8B8A')
    link(joint.outputs['Color'],tone.inputs[2])
    # Weathered shade near the curtain wall, bright, washed outer lips.
    dec=node('SeparateXYZ',-1481,756)
    link(channel.outputs['UV'],dec.inputs[0])
    v=mask(node,link,dec.outputs['Y'],50.,-1204,774,'SUBTRACT')
    mag=mask(node,link,v,0.,-992,774,'ABSOLUTE')
    shade=remap(node,link,mag,-758,830,39.,47.98,.743,.998)
    dust=noise(node,link,g.outputs['Position'],-1253,-512,4.857,2.45)
    grain=ramp(node,link,dust,-933,-431,.954,1.043)
    final=times(node,link,-549,483,tone.outputs[0],shade)
    link(times(node,link,-201,368,final,grain),sh.inputs['Base Color'])
    rib=bump(node,link,sh,joint.outputs['Fac'],.0026,.298)
    rib.invert=True
    link(mask(node,link,fade,.28,-453,-293),rib.inputs['Strength'])
    link(ramp(node,link,dust,-480,-646,.42,.58),sh.inputs['Roughness'])
    addmat('gymFold','#E5E5E3',.387,.42)
    m,node,sh,link,g=reset('gymFascia','#FAF9F9',.447,.122)
    sh.inputs['Coat Weight'].default_value=.336
    sh.inputs['Coat Roughness'].default_value=.23
    # A subtler distinction between top flashing and weathered lower rib.
    height=node('SeparateXYZ',-1161,407)
    link(g.outputs['Position'],height.inputs[0])
    factor=remap(node,link,height.outputs['Z'],-885,435,20.55,23.68,.862,1.026)
    color=node('MixRGB',-563,457);color.blend_type='MULTIPLY'
    color.inputs[0].default_value=1.
    color.inputs[1].default_value=linear('#F5F2FD')
    link(factor,color.inputs[2]);link(color.outputs[0],sh.inputs['Base Color'])

def brick_panel(horizontal,plane,s,lo,hi,windows):
    # A solid outer return with real aperture reveals, short projecting sills
    # and recessed glazing. All brick courses and the two cream bands terminate
    # at the reveals, without painting over the window faces.
    def part(a,b,z,h,depth,offset,m):
        t=plane+s*offset
        if horizontal:box((a+b)/2,t,z,b-a,depth,h,m)
        else:box(t,(a+b)/2,z,depth,b-a,h,m)
    cuts=[(u-w/2,u+w/2,v-h/2,v+h/2)for u,v,w,h in windows]
    strips=[(5.0,5.23,'sillSand'),(5.23,12.91,'gymBrick'),(12.91,13.215,'cream'),
            (13.215,13.984,'gymBrick'),(13.984,14.856,'cream'),(14.856,15.,'sillSand')]
    for z0,z1,m in strips:
        breaks=sorted({z0,z1,*[n for q in cuts for n in q[2:] if z0<n<z1]})
        for a,b in zip(breaks,breaks[1:]):
            start=lo
            for left,right,base,top in sorted(cuts)+[(hi,hi,0,16)]:
                if base>=(a+b)*.5 or top<=(a+b)*.5:continue
                if left>start+.001:part(start,left,(a+b)*.5,b-a,.33,-.165,m)
                start=right
    part(lo,hi,14.952,.096,.48,-.151,'cream')
    for u,v,w,h in windows:
        part(u-w*.5,u+w*.5,v,h,.056,-.176,'gymGlass' if h<1 else 'glass2')
        for d in (-1,1):
            part(u+d*(w-.036)/2-.019,u+d*(w-.036)/2+.019,v,h,.059,-.135,'darkBronze')
            part(u-w*.5,u+w*.5,v+d*(h-.038)*.5,.038,.059,-.135,'darkBronze')
        if h>1:
            part(u-w*.5,u+w*.5,v+.042,.033,.07,-.109,'rainPipe')
        else:
            part(u-.019,u+.019,v,h,.071,-.104,'silver')
        part(u-w/2-.04,u+w/2+.04,v-h*.5-.022,.046,.212,-.062,'#9F806A')

def ends(s):
    y=WALL_N if s>0 else WALL_S
    # The upper ribbon stops exactly at the roof chord, covering the whole return.
    top=soffit(y+.14)
    addmat('gymStile','#505259',.351,.46)
    pane(CX,y+s*.14,(top+14.74)/2,2*HALF_WIDTH,top-14.74,True,28,5,'gymGlass','gymStile',.073)
    pane(CX,y+s*.10,10.04,33.74,10.16,True,17,7,'gymGlass','steel',.061)
    box(CX,y+s*.25,(SIGN_TOP+8.85)/2,2*SIGN_HALF,.17,SIGN_TOP-8.85,'gymBrick')
    # Shadow box over the name fascia. Its top edge is distinct from the
    # pale stripe visible half a mullion lower in the other reference.
    box(CX,y+s*.266,SIGN_TOP+.749,2*SIGN_HALF,.177,1.497,'gymGlass')
    for j in range(-7,8):
        box(CX+j*SIGN_HALF/7,y+s*.361,SIGN_TOP+.748,.075,.064,1.498,'#342E2F')
    for z in (SIGN_TOP+.725,SIGN_TOP+1.493):
        box(CX,y+s*.371,z,2*SIGN_HALF,.076,.063,'#362E30')
    for a in (-1,1):
        box(CX+a*(SIGN_HALF-.089),y+s*.385,SIGN_TOP+.674,.178,.096,1.613,'cream')
    # Recessed brick name fascia with a dark ledge and rolled drip edge.
    box(CX,y+s*.714,SIGN_TOP+1.537,2*SIGN_HALF+.146,.975,.128,'#303034')
    box(CX,y+s*1.188,SIGN_TOP+1.582,2*SIGN_HALF+.164,.078,.219,'gymStile')
    for j in range(-7,8):
        x=CX+j*SIGN_HALF/7
        bar((x,y+s*.413,SIGN_TOP+1.224),(x,y+s*.986,SIGN_TOP+1.451),.066,.068,'gymStile')
    box(CX,y+s*.343,SIGN_TOP-.144,2*SIGN_HALF,.048,.288,'cream')
    box(CX,y+s*.343,SIGN_TOP-1.06,2*SIGN_HALF,.042,.233,'cream')
    if s>0:
        from gym_geometry import GYM_TITLE,TITLE_NORTH
        from forecourt import brush
        addmat('gymLetters','#C19454',.383,.528)
        for i,(ch,(xx,yy,zz)) in enumerate(zip(GYM_TITLE,TITLE_NORTH),1):
            txt=brush(ch,xx,yy,zz,1.531,'gymLetters',pi,.037)
            txt.name=f'TXT_致美楼北门_{i}_{ch}'
            txt['字形依据']='全景30_r与30_b、gym.jpg。北门首字为繁体“體”，楷体近似字形。'
            for off in (-.24,.24):
                beam((xx+off,y+.319,zz),(xx+off,y+.418,zz),.016,'brushed')
    else:
        for i,ch in enumerate('体育中心'):
            label(ch,CX-3.93+i*2.62,y-.432,10.97,1.4,'#D2A664',0)
    for side in (-1,1):
        outer=CX+side*(HALF_WIDTH+PROJECTION)
        inner=outer-side*WING_WIDTH
        lo,hi=sorted([outer,inner])
        front=y+s*PROJECTION
        slots=[(inner+side*u,z,.665,2.423)for u in (3.17,4.46,6.23,7.52)for z in (9.38,12.22)]
        brick_panel(True,front,s,lo,hi,slots)
        box(inner+side*.124,y+s*.49,9.969,.245,1.,9.94,'gymBrick')
        # Two unequal pairs per half-storey. The WC/service ribbon turns the corner.
        a,b=sorted([y-s*BAY*2,front-s*.33])
        slots=[(y-s*t,z,2.315,.405)for t in (1.781,4.55)for z in (6.99,9.044,10.165,12.41)]
        brick_panel(False,outer,side,a,b,slots)
        box(outer-side*.607,y-s*(BAY*2-.11),9.968,1.17,.224,9.93,'gymBrick')
        box(outer-side*.607,y-s*(BAY*2-.11),14.401,1.17,.225,.828,'cream')
        box(outer-side*.607,y-s*(BAY*2-.11),13.062,1.17,.225,.302,'cream')
        if s>0 and side<0:
            for i,ch in enumerate('致美楼'):
                char=label(ch,outer-.091,y-8.28,11.84-i*2.24,1.341,'#F3E7D3',-pi/2,.046)
                char['依据']='校方 gym.jpg 西北折角竖排楼名'
    pane(CX,y+.09*s,2.34,42,4.2,True,30,2,'glass')
    for i in range(4):
        pane(CX-7.8+i*5.2,y+.24*s,1.8,3.88,3.45,True,4,1,'glass','silver',.1)
        x=CX-7.8+i*5.2
        for k in (-1,1):
            cyl(x+.116*k,y+s*.374,1.72,.025,.872,'brushed',8)
        box(x,y+s*.433,3.741,1.258,.118,.32,'#284239')
        box(x,y+s*.50,3.76,.716,.024,.046,'frost')
    for side in (-1,1):
        for i in range(3):
            x=CX+side*(22.24+2.72*i)
            pane(x,y+s*.111,2.59,1.714,2.694,True,2,2,'glass2','rainPipe',.057)
            box(x,y+s*.135,1.19,1.887,.326,.113,'stone')
        box(CX+side*25.03,y+s*.17,4.924,8.51,.475,.19,'granite')

def side_wall(sign):
    x=CX+sign*HALF_WIDTH
    low=WALL_S
    addmat('gymColumn','#FFF8EE',.73)
    for i,y in enumerate(between(WALL_S,WALL_N,15)):
        h=soffit(y)
        if 2<=i<=13:
            box(x+.354*sign,y,h*.5,.753,.782,h,'gymColumn')
        elif i in (1,14):
            box(x+.331*sign,y,(h+14.94)/2,.674,.734,h-14.94,'gymColumn')
        box(x+.414*sign,y,2.53,.917,1.14,4.94,'stoneCourse')
        for j in range(10):box(x+.462*sign,y,.4+j*.47,.893,1.153,.023,'#77756D')
        if i in (3,6,9,12):
            cyl(x+sign*.779,y,9.32,.068,18.64,'rainPipe',12)
            for z in range(1,18,3):cyl(x+sign*.779,y,z,.09,.044,'steel',10)
    for i in range(15):
        a=low+BAY*i;y=a+BAY*.5
        pane(x+.09*sign,y,2.63,3.55,2.82,False,4,2,'glass2','rainPipe',.05)
        if 2<=i<13:
            pane(x+.061*sign,y,12.65,4.315,4.61,False,3,3,'gymGlass','steel',.044)
            box(x+.15*sign,y,9.95,.45,4.422,.76,'cream')
            for u in (-1.373,1.373):
                pane(x+.082*sign,y+u,7.24,.486,3.62,False,1,3,'glass2','darkBronze',.037)
                box(x+.179*sign,y+u,5.388,.447,.667,.095,'sillSand')
            for z,h,m in [(5.08,.18,'cream'),(5.49,.289,'cream'),(9.49,.169,'cream'),(14.82,.21,'white')]:
                box(x+.13*sign,y,z,.373,BAY,h,m)
        # The last two side bays have continuous corner glazing above the brick.
        for j in range(3):
            ya=a+j*BAY/3;yb=ya+BAY/3
            ta,tb=soffit(ya),soffit(yb)
            pane_corners=[(x,ya,14.86),(x,yb,14.86),(x,yb,tb),(x,ya,ta)]
            face(pane_corners if sign>0 else [pane_corners[0],*pane_corners[:0:-1]],'gymGlass')
            box(x+sign*.03,ya,(14.86+ta)*.5,.072,.072,ta-14.86,'gymStile')
            for row in range(1,6):
                za=14.86+row*(ta-14.86)/5;zb=14.86+row*(tb-14.86)/5
                bar((x+sign*.025,ya,za),(x+sign*.025,yb,zb),.062,.064,'gymStile')
    for s in (-1,1):
        y=WALL_N if s>0 else WALL_S
        box(x+sign*.017,y,(soffit(y)+14.86)*.5,.145,.298,soffit(y)-14.86,'silver')

def facades():
    group('致美楼｜红砖转角、内凹窗与通长幕墙','重点建筑',{'依据':'校方近景 gym.jpg 与全景 30','尺寸':'未实测，背面按可见做法补绘'})
    for sign in (-1,1):
        side_wall(sign);ends(sign)

def abutments():
    # Split-faced corner stonework beneath the two brick returns. The first
    # storey remains inset behind the masonry screens and the individual reveals.
    from finishes import plain
    from finishes import noise,bump,reset,times,ramp
    from surface_detail import axis
    # Coarse cleaved beds with a fine, non-directional crystalline grain.
    m,node,sh,link,g=reset('splitFace','#8F8C83',.803)
    p=g.outputs['Position']
    vec=axis(node,link,p,-1256,555,(1.,1.,1.74))
    facets=noise(node,link,vec,-992,568,4.15,2.4,.412)
    stone=ramp(node,link,facets,-749,531,'#736D68','#C6C1BA',.257,.752)
    fine=noise(node,link,p,-1017,73,38.1,3.74,.368)
    link(times(node,link,-319,412,stone,ramp(node,link,fine,-709,48,.627,1.284),.793),sh.inputs['Base Color'])
    low=bump(node,link,sh,facets,.068,.625)
    high=node('Bump',-209,-215)
    high.inputs['Strength'].default_value=.512
    high.inputs['Distance'].default_value=.018
    link(fine,high.inputs['Height']);link(high.outputs[0],low.inputs['Normal'])
    link(ramp(node,link,fine,-652,-298,.641,.934),sh.inputs['Roughness'])
    plain('gymJoint','#4C4840','#786D5B',9.617,33.6,.009,.825)
    plain('gymSteps','#B6B09F','#EEE9DC',4.3,76.5,.006,.759)
    plain('gymInnerStone','#857A76','#C9BFB2',3.71,25.4,.008,.771)
    plain('gymRiser','#AA9A89','#D9CBB9',2.8,41.65,.009,.794)
    plain('gymCoping','#CFCAC2','#F9F8F4',2.26,56.18,.005,.676)
    rng=Random(842)
    group('致美楼｜转角石基与竖窗石框','重点建筑')
    def course_wall(across,plane,d,lo,hi,centres):
        def block_at(a,b,z,h,depth,offset,ma):
            n=plane+offset*d
            if across:box((a+b)*.5,n,z,b-a,depth,h,ma)
            else:box(n,(a+b)*.5,z,depth,b-a,h,ma)
        for j in range(11):
            a=lo
            z=.28+j*.448
            cuts=[(v-w*.5,v+w*.5)for v,w in centres] if 2<=j<9 else []
            for left,right in sorted(cuts)+[(hi,hi)]:
                while a<left-.001:
                    b=min(left,a+(.512 if j%2 and a==lo else 1.02))
                    if left-b<.28:b=left
                    if b-a>.017:
                        block_at(a+.006,b-.006,z,.438,.337+rng.uniform(-.013,.04),-.163,'splitFace')
                    a=b
                a=right
        for u,w in centres:
            block_at(u-w*.5,u+w*.5,2.52,3.176,.052,-.229,'glass2')
            for t in (-.485,0,.485):
                block_at(u+w*t-.023,u+w*t+.023,2.52,3.14,.075,-.184,'rainPipe')
            for t in (.97,3.216,4.079):block_at(u-w*.5,u+w*.5,t,.054,.065,-.179,'rainPipe')
            block_at(u-w*.5-.07,u+w*.5+.07,.912,.101,.322,-.097,'granite')
        block_at(lo,hi,4.943,.143,.473,-.171,'granite')
    for x,d in ((WALL_W,-1),(WALL_E,1)):
        xx=x+d*PROJECTION
        for y,s in ((WALL_N,1),(WALL_S,-1)):
            yy=y+s*PROJECTION
            a,b=sorted([xx,xx-d*9.381])
            course_wall(True,yy,s,a,b,[(xx-d*t,w)for t,w in [(1.45,1.656),(4.32,1.93),(7.25,1.838)]])
            a,b=sorted([yy-s*.333,y-s*2*BAY])
            course_wall(False,xx,d,a,b,[(y-s*t,.848)for t in (1.367,3.02,4.672,6.313,7.955)])
            box(xx-d*.61,y-s*(BAY*2-.085),2.539,1.194,.184,4.934,'stoneCourse')
            box(xx-d*9.264,y+s*.53,2.539,.237,.986,4.929,'stoneCourse')
    trim('凿面石框边缘',.008)

def slope(a,b,w,h,mat):
    # The ends of an inclined cheek are cut plumb. A rotated box otherwise
    # leaves a conspicuous triangular gap at the corner of the half-landing.
    a,b,u,v=vectors(a,b)
    z=Vector((0,0,1))
    geo([tuple(p+u*(i*w*.5)+z*(j*h*.5))for p in (a,b) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],quads,mat)

def balustrade(a,b,z1,z2,w=.312,rail=1.196):
    # Masonry cheeks with a continuous incline and a thin granite coping.
    n=ceil(hypot(b[0]-a[0],b[1]-a[1])/.853)
    low=Vector((*a,z1));high=Vector((*b,z2))
    slope(low+Vector((0,0,.5*rail-.085)),high+Vector((0,0,.5*rail-.085)),w,rail+.171,'stoneCourse')
    for j in range(n):
        up=Vector((0,0,rail+.058))
        slope(low.lerp(high,j/n)+up,low.lerp(high,(j+.988)/n)+up,w+.071,.109,'granite')

def entry(s):
    from gym_geometry import PIER_COLS,PIER_BELT
    rng=Random(252)
    y=WALL_N if s==1 else WALL_S
    end=y+s*DECK_Y
    group('致美楼｜'+('北' if s>0 else '南')+'入口石柱、门廊与转折楼梯','重点建筑',
          {'依据':'gym.jpg 近景可见三处连续柱腰和折梯中间平台。西端柱被棕榈遮挡，按三开间估计，南入口相同构造补绘'})
    box(CX,(y+end)/2,4.927,2*DECK_X,DECK_Y,.585,'granite')
    box(CX,end-s*.115,(BAL_TOP+4.756)/2,2*DECK_X,.311,BAL_TOP-4.756,'stone')
    box(CX,end,BAL_TOP-.077,2*DECK_X+.164,.476,.154,'granite')
    for x in PIER_COLS:
        for j in range(10):
            z=.296+.474*j
            depth=rng.uniform(1.435,1.509)
            box(x,end-s*.783,z,1.484+.072*(j==0),depth,.465,'splitFace' if j%2 else 'stoneCourse')
            for side in (-1,1):
                box(x+side*.64,end+s*(depth/2-.783),z,.151,.032,.423,'stone')
        box(x,end-s*.783,4.59,1.688,1.61,.24,'granite')
        box(x,end-s*.783,.223,1.743,1.69,.347,'stoneCourse')
        box(x,end-s*.783,PIER_BELT,1.683,1.592,.173,'granite')
    for j in range(4):
        z=4.877+.37*j;u=CX-DECK_X
        while u<CX+DECK_X-.01:
            w=min(.632 if j%2 and u==CX-DECK_X else 1.276,CX+DECK_X-u)
            if w<.04:break
            box(u+w*.5,end+s*.079,z,w-.016,rng.uniform(.127,.169),.356,'splitFace')
            u+=w
    for p,q in zip(PIER_COLS,PIER_COLS[1:]):
        x=(p+q)/2
        for t in (2.36,5.965):
            box(x,y+s*t,4.593,1.17,.412,.085,'silver')
            box(x,y+s*t,4.541,1.022,.354,.042,'frost')
    for d in (-1,1):
        x=CX+DECK_X*d
        turn=x+RUN*d
        wing=turn+STAIR_WIDTH*d
        foot=end+LOWER_RUN*s
        inner=end-STAIR_WIDTH*s
        z0,z1,z2=.065,2.64,5.22
        midx=.5*(turn+wing);midy=.5*(end+inner)
        from entry_stone import stair,return_wall
        stair((midx,foot),(midx,end),STAIR_WIDTH,z0,z1,15,.312)
        stair((turn,midy),(x,midy),STAIR_WIDTH,z1,z2,15,.35)
        # Set back the landing to the inside face of the continuous cheek.
        for z,h,m in [((z1-.064+.055)/2,z1-.064-.055,'stoneCourse'),
                      (z1-.032,.064,'gymSteps')]:
            box(midx-d*.078,midy,z,STAIR_WIDTH-.156,STAIR_WIDTH,h,m)
        return_wall(wing,foot,s,d,z0,z1,True)
        return_wall(turn,foot,s,-d,z0,z1,False)
        for yy in (inner,end):balustrade((turn,yy),(x,yy),z1,z2,.35,BAL_TOP-z2-.098)
        balustrade((wing,inner),(turn,inner),z1,z1)
        balustrade((x,inner),(x,y+s*1.08),z2,z2,.344,BAL_TOP-z2-.098)
        # Two lamps and a pair of low bollards stand just outside each pier line.
        for xx in (CX+d*12.85,CX+d*13.32):
            cyl(xx,end+.193*s,5.21,.053,.963,'brushed',10)
        for i in range(3):
            xx=CX+d*(10.544+i*1.131)
            from dressed_stone import bollard
            bollard(xx,end+s*.514,'致美楼')
    if s>0:
        # The foreground stair encloses a stone-edged bed. The legible
        # photograph shows a short palm with a trimmed crown here.
        x,y=CX-DECK_X,end+2.44
        box(x,y,.323,4.25,2.172,.519,'stoneCourse')
        box(x,y,.589,4.354,2.234,.109,'granite')
        box(x,y,.65,4.046,1.914,.037,'lawn')
        cyl(x,y,2.745,.324,4.17,'oak',18,.428)
        for i in range(236):
            a=i*2.39996;z=.719+.01691*i
            r=.321+.102*i/236
            unit=Vector((cos(a),sin(a),0))
            side=Vector((-sin(a),cos(a),0))
            low=Vector((x,y,z))+unit*r
            tip=low+unit*rng.uniform(.092,.198)+Vector((0,0,rng.uniform(.224,.452)))
            face([low-.12*side,low+.12*side,tip+.054*side,tip-.054*side],rng.choice(('#5D4433','#936C45','#735239','#9F744B')))
        for i in range(33):
            t=i*2.4
            beam((x+.321*cos(t),y+.321*sin(t),4.53),
                 (x+.713*cos(t),y+.713*sin(t),rng.uniform(4.85,5.21)),.054,'oak',5)
    trim('石料磨边',.012)
    if s>0:
        from court_planting import palms
        palms(CX-DECK_X,CX+DECK_X,end+2.44)
    from court_planting import colonnade
    colonnade(s,end,y if s<0 else WALL_N,PIER_COLS)

def side_steps(sign):
    x=CX+sign*HALF_WIDTH
    group('致美楼｜'+('西' if sign<0 else '东')+'侧楼梯与平台','重点建筑')
    for idx,d in ((2,-1),(12,1)):
        y=WALL_S+(idx+.5)*BAY
        # Stairs descend away from the nearest corner.
        hc=5.0;u=x+sign*2.331;v=y-d*BAY/2
        outer=x+sign*4.627
        box(u,y,4.79,4.66,BAY,.42,'cream')
        box(outer,y,5.541,.236,BAY,1.483,'porcelain')
        box(u,y+d*(BAY*.5-.1),5.499,4.734,.226,1.421,'porcelain')
        box(outer+sign*.059,y,6.291,.315,BAY,.138,'sillSand')
        for off in (-1.824,1.824):
            box(u+sign*1.701,y+off,2.38,.563,.615,4.7,'porcelain')
        pane(x+.213*sign,y,6.543,2.916,3.022,False,3,2,'glass2','silver')
        extent=9.821
        # A thin inclined slab supports each tread. The space under the ramp stays open.
        for j in range(30):
            sy=v-d*(j+.5)*extent/30;sz=hc-(hc-.065)*j/30
            box(u,sy,sz-.116,4.58,.341,.235,'stone')
            box(u,sy+d*.131,sz+.004,4.383,.033,.013,'#8B8881')
        bar((u,v,4.668),(u,v-d*extent,-.243),4.589,.334,'cream')
        for xx in (x+sign*.169,outer):
            slope((xx,v,5.36),(xx,v-d*extent,.425),.229,1.666,'porcelain')
            slope((xx,v,6.219),(xx,v-d*extent,1.284),.284,.073,'cream')
        for yy in (y-1.648,y+1.648):
            box(x+sign*1.06,yy,4.524,2.08,.72,.14,'white')
    trim('侧门踏步收边',.009)

def garden():
    group('致美楼｜转角绿岛、排水槽和消防栓','景观')
    for sx in (-1,1):
        for sy in (-1,1):
            def mirror(x,y):return CX+sx*(CX-x),CY+sy*(y-CY)
            northwest=sx==-1 and sy==1
            pts=[mirror(*p)for p in (NW_GARDEN if northwest else ISLAND)]
            slab(pts,.06,.277,'lawn')
            for a,b in zip(pts,pts[1:]+pts[:1]):
                bar((*a,.177),(*b,.177),.164,.24,'curb')
            x,y=mirror(*(NW_HYDRANT if northwest else (-16.51,7.21)))
            cyl(x,y,.649,.105,.798,'lacquer',16)
            cyl(x,y,1.049,.137,.062,'lacquer',16)
            sphere(x,y,1.112,.135,.135,.097,'lacquer',12)
            beam((x-.252,y,.904),(x+.252,y,.904),.101,'lacquer',12)
            for k in (-1,1):beam((x+k*.213,y,.904),(x+k*.272,y,.904),.118,'metal',12)
    for s,y in ((1,WALL_N),(-1,WALL_S)):
        end=y+s*(DECK_Y+1.63)
        for x in between(1.9,33.1,7):
            box(x,end,.075,1.37,.313,.022,'steel')
            for i in range(14):box(x-.623+i*.096,end,.091,.053,.262,.012,'screen')

def build():
    abutments()
    for s in (-1,1):
        entry(s);side_steps(s)
    garden()
    flush()
    water_tower()

def water_tower():
    from site_sections import TOWER,TOWER_RIM
    x,y=TOWER
    dh=TOWER_RIM-28.74
    group('致美楼西侧｜倒锥形水塔','校园设施',{'位置和高度':'以全景 1 和 46 的塔沿中点交会估算','锥体上缘标高_m':TOWER_RIM,'用途':'校园天际线参照'})
    from dressed_stone import finish
    cyl(x,y,.257,3.24,.501,finish('towerPlinth'),36)
    cyl(x,y,.93,2.38,1.37,'stone',36)
    cyl(x,y,11.57+dh/2,1.82,21.67+dh,'#A3977F',36,1.49)
    for i in range(14):
        a=tau*i/14
        beam((x+1.83*cos(a),y+1.83*sin(a),1.5),(x+1.48*cos(a),y+1.48*sin(a),22.35+dh),.071,'#B1A991',7)
    for z,r in [(1.54,1.99),(8,1.85),(15,1.76),(22,1.69),(21.47+dh,1.84),(22.57+dh,2.21)]:
        cyl(x,y,z,r,.256,'stone',36)
    cyl(x,y,25.64+dh,1.745,6.215,'#877E69',48,6.82)
    cyl(x,y,28.74+dh,6.903,.39,'stone',48)
    cyl(x,y,29.15+dh,6.794,.572,'#B2A384',48,5.62)
    cyl(x,y,29.708+dh,5.61,.607,'#918B7C',48,2.15)
    cyl(x,y,30.424+dh,1.73,.946,'#716B5E',32)
    cyl(x,y,30.921+dh,1.93,.122,'stone',32)
    cyl(x,y,31.85+dh,.045,1.89,'silver',8)
    for i in range(32):
        a=tau*i/32;b=tau*(i+1)/32
        xx=x+6.29*cos(a);yy=y+6.29*sin(a)
        cyl(xx,yy,29.56+dh,.022,.938,'steel',6)
        for z in (29.71+dh,30.04+dh):
            beam((xx,yy,z),(x+6.29*cos(b),y+6.29*sin(b),z),.023,'metal',6)
    for z in range(4,29,4):box(x+1.799-.0115*z,y,z,.172,.532,1.25,'glass3')
    box(x+1.93,y,1.57,.25,1.13,2.16,'steel')
    flush()
