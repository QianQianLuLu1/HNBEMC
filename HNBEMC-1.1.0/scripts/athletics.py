"""Details for the Donghu playfields. Dimensions estimated from the photo series.
All court components are made relative to the depressed finish before placement.
"""
from kit import *
from site_sections import COURTS,COURT_DATUM
from trees import tree,bush
from random import Random

TEAL='hoopEnamel'
WHITE='#F4F3DF'
POST='#4D5960'
BLUE='#215F97'
COL='运动场'
def hoop(x,by,s,mobile=True):
    """Centreboard and court datum are shared with the panoramic registration."""
    base=.094
    from site_sections import BOARD_SETBACK,RIM_SETBACK
    # The back-to-back ballasted tails must clear the next court. Shorten
    # only the rear chassis, leaving upright and basket dimensions intact.
    def p(dx,off,z):
        if mobile and off>.861:off=.861+(off-.861)*.8
        return (x+dx,by+s*off,z+base)
    board=-BOARD_SETBACK
    rim=-RIM_SETBACK
    if mobile:
        # Ballasted chassis with inset wheels, folded side panels and towing holes.
        ends=[(.08,.104),(.08,.329),(.447,.574),(.861,.524),
              (1.561,.323),(2.247,.289),(2.247,.104)]
        side=[p(t*.523,v,z)for t in (-1,1)for v,z in ends]
        n=len(ends)
        # Clockwise outline in the local depth/height plane. Both end caps
        # must oppose the wrap at shared edges, including on the mirrored goal.
        hull=[(i+n,(i+1)%n+n,(i+1)%n,i) for i in range(n)]
        hull.extend((tuple(range(n)),tuple(reversed(range(n,2*n)))))
        geo(side,hull if s>0 else [face[::-1] for face in hull],TEAL)
        box(x,by+s*1.019,base+.109,1.08,1.90,.083,'#699F83')
        for t in (-1,1):
            bar(p(t*.521,.11,.15),p(t*.521,2.205,.151),.032,.029,'#86BE9D')
            for u in (.344,1.985):
                beam(p(t*.428,u,.094),p(t*.537,u,.094),.094,'steel',12)
                beam(p(t*.537,u,.094),p(t*.548,u,.094),.048,'brushed',10)
            for j in range(3):
                box(*p(t*.524,1.006+j*.317,.249),.005,.205,.084,'#4A876E')
            for d in (-.27,0,.27):
                box(*p(t*.18+d*.81,.078,.236),.082,.013,.077,'#477C64')
        for t in (-1,1):
            # Forward swept upright. Pair of long braces down to the ballast.
            q=t*.059
            path=[(.533,.43),(.532,2.617),(.492,2.779),(.365,2.939),(.168,3.071),
                  (-.084,3.133),(-1.125,3.133)]
            for (v,w),(a,b) in zip(path,path[1:]):
                d=Vector(p(q,a,b))-Vector(p(q,v,w));m=d.normalized()*.022
                bar(Vector(p(q,v,w))-m,Vector(p(q,a,b))+m,.113,.19,TEAL)
            box(*p(q,.533,.553),.124,.214,.096,'#638E78')
            beam(p(t*.385,2.06,.295),p(t*.102,.564,2.637),.032,TEAL)
            beam(p(t*.388,2.052,.302),p(t*.391,1.92,.338),.047,'metal')
            beam(p(t*.405,2.04,.32),p(-t*.305,1.626,.982),.018,TEAL,6)
            beam(p(t*.104,.546,2.69),p(t*.788,-.727,3.965),.027,TEAL)
            beam(p(t*.788,-.727,3.965),p(t*.788,board+.02,3.965),.027,TEAL)
            box(*p(t*.788,board+.051,3.962),.105,.077,.097,'#93BE9D')
            bar(p(t*.07,-.519,3.114),p(t*.439,board+.032,2.976),.034,.038,TEAL)
        box(*p(0,.423,1.59),.229,.048,1.21,'#8AC4B5')
        box(*p(0,.391,1.64),.178,.026,.99,'#67ACA4')
        for j in range(3):box(*p(0,.374,1.902+j*.064),.12,.009,.011,'#F1D387')
    else:
        # Shorter west courts have the older, single fixed upright (46_f).
        box(*p(0,.454,.042),.424,.395,.084,TEAL)
        box(*p(0,.454,2.025),.162,.178,3.959,TEAL)
        box(*p(0,.454,4.02),.214,.192,.048,'#89B7AC')
        for t in (-1,1):
            bar(p(t*.041,.45,3.104),p(t*.041,board+.03,3.104),.075,.15,TEAL)
            bar(p(t*.041,.395,3.86),p(t*.041,-.94,3.115),.049,.058,TEAL)
            beam(p(t*.04,.46,3.1),p(t*.738,-.659,3.96),.025,TEAL)
            beam(p(t*.738,-.659,3.96),p(t*.738,board+.028,3.96),.025,TEAL)
    box(*p(0,board,3.48),1.764,.022,1.014,'clearBoard')
    for t in (-1,1):
        box(*p(t*.882,board,3.48),.036,.051,1.05,WHITE)
        box(*p(t*.29,board-.018,3.284),.038,.009,.465,WHITE)
        box(*p(0,board-.018,3.284+t*.21),.554,.009,.043,WHITE)
        box(*p(0,board,3.48+t*.507),1.728,.058,.036,WHITE)
        for z in (3.028,3.947):
            beam(p(t*.798,board-.021,z),p(t*.798,board+.044,z),.016,'brushed')
        beam(p(t*.072,board-.048,2.974),p(t*.072,board-.23,3.046),.014,'#A6371C')
    box(*p(0,board-.079,3.017),.186,.172,.093,'#BA381C')
    for j in range(40):
        a=tau*j/40;b=tau*(j+1)/40
        beam(p(.235*cos(a),rim+.235*sin(a),3.05),p(.235*cos(b),rim+.235*sin(b),3.05),.011,'#D44B1D',8)
    # Alternating half-pitch knots with an open, tapered hem.
    def net(i,j):
        f=j/7;a=(i+.5*(j%2))*tau/12
        r=.13+.097*(1-f)**2
        return p(r*cos(a)+.012*f,rim+r*sin(a)-.029*f,3.043-.408*f+.012*f*sin(3*a))
    for j in range(7):
        for i in range(12):
            for n in (i,i-1+2*(j%2)):
                beam(net(i,j),net(n,j+1),.0037,'net' if j<4 else '#B84B2E',4)
            if j==6:beam(net(i,7),net(i+1,7),.0038,'#A5452F',4)

def balusters(a,b,z,ht,step,finish=POST,picket='#7B8381',div=.133,extension=0,joints=None):
    x,y=a;u,v=b
    count=max(1,round(dist(a,b)/step))
    if joints is None:joints=[j/count for j in range(count+1)]
    else:count=len(joints)-1
    for k in range(count+1):
        f=joints[k];xx=x+f*(u-x);yy=y+f*(v-y)
        cyl(xx,yy,z+ht*.51,.045,ht*1.045,finish,8)
        cyl(xx,yy,z+.056,.076,.12,finish,8)
        if k==count:continue
        span=joints[k+1]-joints[k]
        num=round(dist(a,b)*span/div)
        for j in range(1,num):
            f=joints[k]+span*j/num
            xx=x+f*(u-x);yy=y+f*(v-y)
            bar((xx,yy,z+(.021 if extension else .13)),(xx,yy,z+ht-.034+extension),.021,.018,picket)
    for h in (.13,ht-.035):
        bar((*a,z+h),(*b,z+h),.052,.054,finish)

def stair_bank(planting=True):
    from site_sections import WEST_COURTS,COURT_DRAIN,NORTH_STAIR,SIDE_ACCESS,TOWER
    group('篮球场｜东湖连片球场基层与周缘挡墙',COL,
          {'球场完成面_m':COURT_DATUM+.094,'依据':'旧全景 1_b、1_d 和 46，结合东湖招聘会及篮球赛照片，石阶高度待核'})
    x0,y0,x1,y1=COURTS
    a,b,c,d=WEST_COURTS
    ztop=.043-COURT_DATUM
    from site_sections import BADMINTON_PAD
    ex,ey,_,_=BADMINTON_PAD
    for lo,bot,hi,top in (COURTS,WEST_COURTS,BADMINTON_PAD):
        box((lo+hi)/2,(bot+top)/2,-.067,hi-lo,top-bot,.316,'courtGreen')
    # Four low risers extend behind both the basketball and volleyball areas.
    # Individual staggered, slightly weathered granite treads.
    def bank(lo,hi,inner,outer,n,normal):
        sx,sy=normal
        def block(l,r,t,u,z,h,m):
            if sx:box(sx*(t+u)*.5,(l+r)*.5,z,u-t,r-l,h,m)
            else:box((l+r)*.5,sy*(t+u)*.5,z,r-l,u-t,h,m)
        tile=1.226
        for i in range(n):
            t=inner+(outer-inner)*i/n;u=inner+(outer-inner)*(i+1)/n
            z=.094+(ztop-.094)*(i+1)/n
            block(lo,hi,t,u,(z+.012)/2,z-.012,'oldSteps')
            start=lo
            while start<hi-.005:
                end=min(start+(tile*.5 if start==lo and i%2 else tile),hi)
                if end-start>.009:
                    block(start+.003,end-.003,t-.021,u,z-.027,.054,'stepTops')
                    block(start+.003,end-.003,t-.009,t,z-.106,.112,'oldSteps')
                start=end
    top,n=NORTH_STAIR
    group('篮球场｜北缘四级石阶与树池',COL,{'级数':n,'参考':'全景 46_r','高差估计_m':ztop-.094})
    bank(a,x1,top,y1,n,(0,1))
    import court_beds as beds
    if planting:
        beds.landing(box,a,x1,y1,y1+1.369,ztop,.034,'sidewalk')
    else:
        box((a+x1)*.5,y1+.68,ztop-.017,x1-a,1.378,.034,'sidewalk')
    group('篮球场｜东侧步道与分段入口',COL)
    start=y0+.083
    def wall(p,q):
        if q<=p:return
        box(x1-.071,(p+q)/2,ztop/2,.146,q-p,ztop,'oldSteps')
        box(x1-.072,(p+q)/2,ztop+.016,.216,q-p,.064,'stepTops')
    for p,q in SIDE_ACCESS:
        wall(start,p)
        bank(p,q,x1-1.806,x1,n,(1,0))
        for yy in (p+.036,q-.036):
            box(x1-.94,yy,.325,1.7,.067,.47,'oldSteps')
        start=q
    wall(start,top)
    box(-57.11,-53.54,ztop-.023,2.05,153.43,.046,'sidewalk')
    box(-57.07,24.14,ztop-.023,2.115,1.944,.046,'sidewalk')
    # Low curb returns around the two wings, with two open entries on the west.
    for lo,hi in ((y0,-54.32),(-51.34,ey-2.887),(ey-.242,ey)):
        box(x0+.061,(lo+hi)/2,ztop/2,.125,hi-lo,ztop,'oldSteps')
        box(x0+.063,(lo+hi)/2,ztop+.007,.193,hi-lo,.048,'stepTops')
    for lo,hi in ((-54.32,-51.34),(ey-2.887,ey-.242)):bank(lo,hi,-x0-1.392,-x0,n,(-1,0))
    box((x0+x1)/2,y0+.066,ztop/2,x1-x0,.145,ztop,'oldSteps')
    box(a+.079,(b+top)*.5,ztop/2,.167,top-b,ztop,'oldSteps')
    box((a+ex)/2,b+.072,ztop/2,ex-a,.15,ztop,'oldSteps')
    box(ex+.075,(ey+b)/2,ztop/2,.15,b-ey,ztop,'oldSteps')
    box((ex+c)/2,ey+.074,ztop/2,c-ex,.149,ztop,'oldSteps')
    box((ex+c)/2,ey+.074,ztop+.019,c-ex,.201,.056,'stepTops')
    box(a+.08,(b+top)*.5,ztop+.01,.209,top-b,.045,'stepTops')
    box((a+ex)*.5,b+.072,ztop+.01,ex-a,.192,.045,'stepTops')
    group('球场｜纵向排水沟与铸铁篦子',COL)
    import grates
    grates.build(COL)
    for y in (9.219,24.517,39.851):
        box(COURT_DRAIN,y,.106,.283,.379,.008,'#23312B')
        for side in (-1,1):
            box(COURT_DRAIN+side*.133,y,.117,.019,.382,.014,'#667063')
        for j in range(6):box(COURT_DRAIN,y-.155+.062*j,.118,.247,.014,.016,'#3B493C')
    if not planting:
        flush()
        return
    group('球场｜边线树列和入口花坛',COL)
    rng=Random(348)
    # Broadleaf trees by the apron and tall narrow trees behind the shorter west pitches.
    for i in range(15):
        y=-86.11+7.4*i
        for x in (-55.15,-50.14):
            if x<-54 and -16<y<14:continue
            if dist((x,y),TOWER)<5.26:continue
            if x>-53 and (y>0 or i in (1,4,11)):continue
            t=tree(x,y,rng.uniform(11.51,15.35),'avenue')
            t.scale.x*=1.183;t.scale.y*=1.322
            for s in (-1,1):bush(x,y+s*.76,.68,.51)
    for i in range(18):
        yy=-85.2+i*6.31
        if yy>-1 or abs(yy+53)<2:continue
        if abs(yy+25)<2 or abs(yy+8)<1.2:continue
        t=tree(-99.33,yy,rng.uniform(7.3,10.8),'green')
        t.scale.x*=1.173;t.scale.y*=1.29
        for m in (-.58,.58):
            if yy+m<-3.104:bush(-99.37,yy+m,.63,.48)
    group('球场｜北缘十九处树池开口与土面',COL,{'种植面_m':beds.TOP,'依据':'沿用原树行，树池构造按净空估计'})
    beds.north_soil(box)
    for i in range(9):
        xx=-95.07+4.29*i
        t=tree(xx,44.879,rng.uniform(7.14,10.63),'round' if i in (0,2,4,7,8) else 'green',beds.TOP)
        t.scale.x*=1.428 if i==0 else 1.221;t.scale.y*=1.312
    for x,y in ((-47.8,15.1),(-46.1,18.8),(-44.5,32.7),(-48.6,35.5),(-44.3,38.1),(-48.2,41.1)):
        tree(x,y,rng.uniform(8.85,12.28),'round')
    for x in (-131.55,-122.06,-115.519,-105.411,-101.032):
        t=tree(x,44.65,rng.uniform(8.86,10.89),'round',beds.TOP)
        t.scale.x*=1.287
    group('球场｜西侧十三处雪松植床与石砌收边',COL,{'种植面_m':beds.WEST_TOP,'依据':'避让挡墙和篮架，树列沿短场端线推估'})
    for i,x in enumerate(beds.WEST_X):
        o=tree(x,beds.WEST_Y,rng.uniform(11.14,14.49),'pine',beds.WEST_TOP,seed_xy=(-160.41+i*4.31,2.816))
        o.scale.x*=.73;o.scale.y*=.73
        beds.western_soil(box,x)
        for j in (-1,1):
            b=bush(x+.413*j,beds.WEST_Y,.207,.453,beds.WEST_TOP)
            b.rotation_euler.z=0.;b.scale.y=.404
    flush()

def track_wall(x,y,r,straight):
    from trackside import east,west
    from track_stations import BEND_CAP,BEND_RADII
    from site_sections import FENCE_X,TRACK_TREES,TRACK_INNER,TRACK_LANE
    from finishes import plain,course
    plain('trackCap','#59574E','#979688',1.697,183,.0046,.79)
    course('bendStone','#686456','#8B8778','#4F4C43',.678,.232,.009,True,.5)
    drainage=TRACK_INNER-.134
    east(x,y,r,straight)
    west()
    group('田径场｜内道排水、弯道矮墙及入口',COL,{'来源':'运动会照片、全景 50、52、53'})
    rng=Random(912)
    # Arc stations, including gaps at the service entrances.
    for s in (-1,1):
        def v(rad,t):return (x+rad*cos(t),y+s*(straight+rad*sin(t)))
        for i in range(88):
            t0=i*pi/88;t1=(i+1)*pi/88
            a=v(r+.78,t0);b=v(r+.78,t1)
            if (s==1 and i in range(29,32)) or (s==-1 and i in range(47,50)):continue
            if s==-1 and 41<=i<=80:
                bar((*a,.232),(*b,.232),.28,.477,'residenceBase')
                bar((*a,.491),(*b,.491),.302,.057,'curb')
                balusters(a,b,.509,1.498,2.41,'fenceFlat','fenceFlat',.144)
            else:
                # The lower north wall leaves a seated view of the lanes.
                # In 50_b the top edge crosses the centreline near row 720.
                ht=BEND_CAP-.0395 if s>0 else 1.076
                bar((*a,ht*.5),(*b,ht*.5),.27,ht,'bendStone' if s>0 else 'paleWall')
                if s>0:
                    # Closely fitted granite coping. Split along the tangent,
                    # close the inner edge while keeping a thin mortar seam.
                    bar((*a,ht-.043),(*b,ht-.043),.295,.036,'bendStone')
                    for j in range(2):
                        u=t0+(t1-t0)*j/2;w=u+(t1-t0)*.5
                        slab([v(d,k)for d,k in ((r+BEND_RADII[0],u+.000042),(r+BEND_RADII[1],u+.000042),
                             (r+BEND_RADII[1],w-.000042),(r+BEND_RADII[0],w-.000042))],ht-.031,ht+.0395,'trackCap')
                else:bar((*a,ht),(*b,ht),.323,.079,'curb')
            if s==1 and 55<=i<86 and i%10!=0:
                aa=v(r+.631,t0);bb=v(r+.631,t1)
                bar((*aa,.289),(*bb,.289),.032,.311,'#DDAA36')
            if (i//9)%3==1 and i%9<8 and s==-1 and i<41:
                aa=v(r+.634,t0);bb=v(r+.634,t1)
                bar((*aa,.57),(*bb,.57),.029,.67,'#CB982F' if i<43 else '#769397')
            if i%4==1 and s==-1:
                a=v(r+2.19,t0)
                if i<36 and i!=29 and (a[1]>-136 or a[0]>-252):bush(*a,1.18,rng.uniform(.83,1.62))
            if i%5==2 and s==-1:
                # Meet the same planting line as south_yard at the return
                # where the driveway curves in towards the outer wall.
                u,w=v(r+({2:3.32,7:4.48,27:3.94,32:2.71,87:3.32}.get(i,5.15)),t0)
                if w>-139 and i!=2 and i<35:
                    h=rng.uniform(9.3,13.8) if w>-128 else rng.uniform(16.71,20.62)
                    t=tree(u,w,h,'gold' if i%10==2 or i==37 else 'avenue')
                    if w<-128:t.scale.x*=1.47;t.scale.y*=1.27
        for i in range(112):
            a=v(drainage,i*pi/112);b=v(drainage,(i+1)*pi/112)
            bar((*a,.105),(*b,.105),.112,.039,'#D3CEC1')
        box(x+s*drainage,y,.104,.106,straight*2,.037,'#D3CEC1')
    group('田径场｜东侧铁艺及西侧蓝白护栏',COL)
    xx=FENCE_X
    # The brick fence is outside the mapped track edge. The two short
    # returns bridge the apron to the tangent of the oval at either end.
    box((x+r+xx)*.5,y,.047,xx-x-r,straight*2,.086,'rubberEnd')
    for sign in (-1,1):
        a=(x+r+.78,y+sign*straight);b=(xx,a[1])
        bar((*a,.242),(*b,.242),.25,.47,'residenceBase')
        balusters(a,b,.446,1.676,2.31,'fenceFlat','fenceFlat',.15)
    # 53_r shows continuous brick and projecting pickets between the two
    # nearest ball-topped piers. The opening is beyond the second pier.
    for start,end in ((-straight,-24.91),(-20.91,23),(27,straight)):
        a=(xx,y+start);b=(xx,y+end)
        bar((*a,.195),(*b,.195),.25,.37,'trackBrick')
        bar((*a,.385),(*b,.385),.27,.043,'residenceBase')
        from track_stations import POST_OFFSETS
        bays=round(dist(a,b)/3.304)
        cuts=[t/dist(a,b) for t in POST_OFFSETS]+[1.] if start==-straight else [k/bays for k in range(bays+1)]
        balusters(a,b,.405,1.572,3.304,'trackIron','trackIron',.151,.238,cuts)
        # Solid clips and post caps visible where iron panels meet on 53_f.
        for t in cuts[1:-1]:
            ys=a[1]+(b[1]-a[1])*t
            box(xx,ys,1.206,.079,.086,1.608,'trackIron')
            box(xx,ys,2.014,.104,.11,.046,'steel')
            for z in (.533,1.942):
                box(xx+.03,ys,z,.059,.202,.085,'trackIron')
                for sg in (-1,1):beam((xx+.058,ys+sg*.074,z),(xx+.075,ys+sg*.074,z),.012,'brushed',6)
            box(xx,ys,.408,.164,.171,.032,'metal')
    for i,(u,yy) in enumerate(TRACK_TREES):
        ht=rng.uniform(15.12,18.98)
        variety='gold' if i in (5,11,14) else ('green' if i in (0,6,10) else 'grove')
        if i==3:
            # 53_r: a nearly straight stem through the full photograph. Keep
            # the measured root in the centre of the pit, fork above the lens.
            t=tree(u,yy,16.693,'boulevard',.102)
            t.scale.x=15.337;t.scale.y=15.206
            t.rotation_euler.z=.259
            t['树形']='场门直干，首分叉高出全景 53_r'
            continue
        t=tree(u,yy,ht*(.677 if i<4 else .892),variety,.102)
        # Keep both trunk centres measured on 53_r and 53_f. Their crowns
        # were broader than the trunks, which occupy only ~35 px on 53_r.
        factor=1.425 if i==2 else (1.34 if i in (0,1,4) else 1.212)
        t.scale.x*=factor;t.scale.y*=factor
        if i in (4,7):
            from landscape import whitewash
            t.material_slots[0].link='OBJECT';t.material_slots[0].material=whitewash()
    for sign in (-1,1):
        from site_sections import DAIS_Y, DAIS_SPAN
        a=DAIS_Y+sign*(DAIS_SPAN/2+4.89);b=y+sign*straight;u=x-r-2.619
        bar((u,a,.536),(u,b,.536),.245,1.09,'paleWall')
        bar((u,a,1.093),(u,b,1.093),.275,.061,'curb')
        balusters((u,a),(u,b),1.132,.941,2.74,BLUE,'white')
    # Dais stair and rail positions are tied to its image-based span.
    from grandstand import paint
    paint(x,y,r,straight,TRACK_LANE)
    from south_yard import build
    build(x,y-straight,r)
    group('田径场｜西看台背面与路旁树荫',COL)
    for v in (-86.22,-79.04,-72.23,-67.46,-29.58,-21.07,-14.9,-8.01,-1.31):
        pos=-272.591 if v<-18 else -272.456
        ht=rng.uniform(7.89,10.62)
        # The two school meet photographs show the northern gable and the
        # recessed alley to its right; keep the service point's one small tree.
        if v in (-79.04,-72.23,-67.46):continue
        t=tree(pos,v,ht if v!=-86.22 else 5.618,'green',.062)
        if v==-86.22:
            t.scale.x*=.707;t.scale.y*=.707
        from site_beds import stone_frame
        stone_frame(pos,v,.999,1.375,0,.136,.067,'curb')
        box(pos,v,.053,.865,1.241,.106,'soil')
    # Rear storage shutters are built together with the passage in grandstand.
    # Lane numbers face runners as they approach the line.
    for i in range(8):
        u=x-r+(7.5-i)*TRACK_LANE
        label_obj=label(str(i+1),u,y+straight-2.36,.102,.66,WHITE,0,.0015)
        label_obj.rotation_euler=(0,0,pi)
        label_obj.scale.y=1.43
        for n in range(7):
            box(u,y+straight-1.43-n*.32,.101,.045,.15,.004,'#F2D074')
    for i in range(18):
        yy=y-36+i*4.38
        for s in (-1,1):box(x+s*(r-4*TRACK_LANE),yy,.098,.138,.041,.006,'#74B1CD')
    flush()
