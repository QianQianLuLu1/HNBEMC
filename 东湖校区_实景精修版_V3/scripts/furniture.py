"""Street furniture, lane markings and campus railings."""
from kit import *
import random

def lamp(x,y,tall=False,lift=0.):
    if tall:
        cyl(x,y,4.1,.126,8.2,'silver',10,.077)
        cyl(x,y,.58,.19,1.15,'metal')
        beam((x,y,7.8),(x+1.55,y,8.75),.058,'silver')
        box(x+1.6,y,8.8,1.13,.37,.13,'metal')
        box(x+1.6,y,8.73,.81,.32,.055,'frost')
    else:
        box(x,y,.13,.43,.43,.21,'steel')
        cyl(x,y,1.98+lift*.5,.082,3.85+lift,'metal',10,.047)
        cyl(x,y,.46,.094,.59,'silver')
        cyl(x,y,2.96+lift,.071,.54,'silver')
        for i in range(4):
            a=i*tau/4;xx=x+.38*cos(a);yy=y+.38*sin(a)
            beam((x,y,3.04+lift),(xx,yy,3.23+lift),.031,'silver')
            cyl(xx,yy,3.25+lift,.091,.07,'silver')
            sphere(xx,yy,3.41+lift,.17,.17,.164,'frost',12)
            old=(x,y,3.17+lift)
            for j in range(1,8):
                d=j*pi/7
                cur=(x+(.32+.275*sin(d))*cos(a),y+(.32+.275*sin(d))*sin(a),3.4+lift-.275*cos(d))
                beam(old,cur,.014,'silver',5);old=cur
            beam(old,(x,y,3.78+lift),.014,'silver',5)
        sphere(x,y,3.98+lift,.198,.198,.209,'frost',20)
        for z,r in ((.262,.135),(.313,.113),(.738,.097),(2.71,.077),(3.177,.105),(3.782,.091)):
            cyl(x,y,z+(lift if z>2 else 0),r,.032,'brushed',12)
        cyl(x,y,3.814+lift,.092,.08,'steel',12,.134)
        for side in (-1,1):
            for end in (-1,1):cyl(x+side*.154,y+end*.154,.247,.019,.039,'brushed',6)

def avenue_lamp(x,y,top=3.289):
    """The four side globes have their own circular guards in avenue.jpg."""
    from site_sections import AVENUE_BALL,AVENUE_ARM
    addmat('avenueOpal','#D5D8D8',.283)
    addmat('avenueChrome','#B7B3A6',.229,.874)
    steel='avenueChrome'
    # The square flange lies across the joint in the paving. The collar
    # is slightly larger than the shaft, with a short bevel where they meet.
    box(x,y,.097,.407,.409,.071,'#69665F')
    box(x,y,.147,.393,.402,.03,steel)
    for s in (-1,1):
        for d in (-1,1):
            cyl(x+s*.153,y+d*.153,.169,.016,.024,'brushed',6)
    cyl(x,y,.461,.082,.61,steel,20,.079)
    cyl(x,y,.79,.079,.058,steel,20,.053)
    z=top-.176
    cyl(x,y,(.8+z)/2,.052,z-.8,steel,20,.041)
    for z0 in (.186,.719,.816,top-.698,top-.477,top-.216):
        cyl(x,y,z0,.086 if z0<.79 else .057,.027,'brushed',18)
    def guard(a,b,h,angle):
        # Closed tubular guard. Build shared vertices around both axes so
        # the highlights run continuously through the top of the hoop.
        up=Vector((0,0,1));e=Vector((cos(angle),sin(angle),0))
        v=e.cross(up);o=Vector((a,b,h));pts=[];fs=[]
        n,m=36,8
        for i in range(n):
            radial=cos(tau*i/n)*e+sin(tau*i/n)*up
            for j in range(m):
                k=tau*j/m
                pts.append(o+radial*(.207+.0107*cos(k))+v*(.0107*sin(k)))
                l=i*m+j;r=((i+1)%n)*m+j
                fs.append((l,r,r-j+(j+1)%m,l-j+(j+1)%m))
        geo(pts,fs,steel,len(fs))
        cyl(a,b,h-.172,.042,.092,steel,14,.067)
        cyl(a,b,h-.134,.069,.022,'brushed',16)
        sphere(a,b,h,AVENUE_BALL,AVENUE_BALL,AVENUE_BALL,'avenueOpal',24)
    for i in range(4):
        a=i*tau/4
        u,v=x+AVENUE_ARM*cos(a),y+AVENUE_ARM*sin(a)
        h=top-.49
        beam((x,y,h-.205),(u,v,h-.205),.017,steel,10)
        cyl(u,v,h-.204,.032,.05,'brushed',10)
        guard(u,v,h,a)
    guard(x,y,top,pi/2 if y>63 else -.094)

def bench(x,y,side=1):
    for dx in (-.73,.73):
        for off in (-.17,.17):box(x+dx,y+off,.26,.1,.075,.43,'steel')
        box(x+dx,y,.442,.11,.61,.077,'metal')
        beam((x+dx,y+side*.225,.4),(x+dx,y+side*.34,1.02),.039,'metal')
    for j in range(6):box(x,y-.237+j*.095,.504,2,.085,.065,'wood')
    for j in range(3):box(x,y+side*(.24+.027*j),.68+.128*j,2,.07,.108,'wood')
def binpair(x,y):
    for dx,col in ((-.24,'#335D85'),(.24,'#38674E')):
        box(x+dx,y,.445,.44,.46,.79,'metal')
        box(x+dx,y,.032+.81,.45,.42,.1,col)
        box(x+dx,y,.92,.39,.38,.15,'dark')
    box(x,y,1.02,1.04,.6,.08,'silver')
    for a in [-.48,0,.48]:box(x+a,y,.54,.046,.51,1,'silver')
    for j in (-1,1):
        for k in (-1,1):
            xx=x+.236*k;yy=y+j*.235
            box(xx,yy,.572,.337,.015,.254,'#245E7D' if k<0 else '#407255')
            box(xx,yy+j*.011,.537,.218,.006,.025,'white')
            for z in (.363,.415):box(xx,yy+j*.008,z,.21,.014,.009,'dark')
            for i in range(3):
                t=tau*i/3;u=t+tau/3
                bar((xx+.054*sin(t),yy+j*.014,.61+.046*cos(t)),(xx+.054*sin(u),yy+j*.014,.61+.046*cos(u)),.012,.01,'cream')

def car(x,y,paint,flip=False):
    from mobility import sedan
    sedan(x,y,paint,flip)

def lines(g):
    group('交通标线与斑马线','道路细节')
    from site_sections import LIDA_AXIS
    # The two service loops meet the western node. Their old transverse edges
    # would cut through the hatched nose and continue across the Lida entrance.
    for ps,w in g['marks']:
        if w==6 and any(-160<x<-60 and 46<y<78 for x,y in ps):continue
        main=w==9.5
        for a,b in zip(ps,ps[1:]):
            x,y=a;dx,dy=b[0]-x,b[1]-y;ll=hypot(dx,dy)
            if ll<.05:continue
            co,si=dx/ll,dy/ll
            def seg(t,r,off,z,col,width=.105):
                u=x+t*co-off*si;v=y+t*si+off*co
                box(u,v,z,r,width,.008,col,atan2(dy,dx))
            for sign in (-1,1):seg(ll/2,ll,sign*(w/2-.29),.051,'streetPaint' if main else 'roadline')
            if main:
                seg(ll/2,ll,0,.052,'warningPaint',.107)
                seg(ll/2,ll,-2.32,.051,'streetPaint',.086)
                # The recent avenue view shows uninterrupted centre and parking lines.
                for j in range(10,int(ll)-8,31):
                    if -268 < x+j*co < -181:continue
                    for k in [1,-1]:
                        offset=2.21 if k<0 else -1.15
                        seg(j,1.94,offset,.053,'roadline',.14)
                        face([(x+(j+k*1.64)*co-offset*si,y+(j+k*1.64)*si+offset*co,.057),(x+(j+k*.7)*co-(offset+.34)*si,y+(j+k*.7)*si+(offset+.34)*co,.057),(x+(j+k*.7)*co-(offset-.34)*si,y+(j+k*.7)*si+(offset-.34)*co,.057)],'roadline')
            elif w>=8:
                for j in range(2,int(ll)-2,7):
                    for sign in (-1,1):seg(j,3.4,sign*w/6,.05,'roadline',.14)
        if w==9.5:
            for x in (-346,-281,-181):
                for i in range(10):box(x,59.63+i*.91,.059,3.62,.41,.012,'roadline')
    for x1,x2 in [(-157.64,LIDA_AXIS-3.78),(LIDA_AXIS+3.78,-79.75),(-77.48,-60.37)]:
        for i in range(round((x2-x1)/3)):
            a=x1+3*i;b=min(x2,a+3)
            if b<=a:continue
            def edge(x):return (x,76.931-.00375*(x+147),.047)
            bar(edge(a),edge(b),.113,.008,'roadline')
    for i in range(19):
        x=-155.734+4.927*i
        box(x,73.602-.0087*(x+156),.047,2.733,.112,.008,'roadline',-.0087)
        if 3<i<16:
            box(x,51.277+.038*(x+156),.047,2.23,.111,.008,'roadline',.038)
    group('修业大道｜停车与行道砖','道路细节')
    for x in range(-349,-170):
        y=63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
        if -278<x<-268:continue
        for sign in (-1,1):
            box(x,y+sign*6.91,.056,1.003,3.91,.054,'sidewalk')
            box(x,y+sign*6.91,.086,.026,3.88,.009,'#7B7974')
            for z in (5.46,6.12,6.78,7.44,8.1,8.76):box(x,y+sign*z,.086,1.003,.014,.008,'#85837E')
        if x%12==0:
            box(x,y-4.37,.056,.7,.37,.012,'steel')
            for j in range(8):box(x-.31+j*.09,y-4.37,.064,.036,.37,.012,'dark')
    for i,x in enumerate((-295,-266.993,-248.423,-235.85,-199.54,-193.38,-187.22)):
        y=63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
        group('校内停车 %02d'%i,'道路细节',{'停车位':'修业大道'});car(x,y-3.41,['#812024','#69141B','#212A34','white','glass3','#4A5457','white'][i],True)
    import streetscape
    streetscape.build()
    group('修业大道｜路灯 座椅 分类桶','校园设施',
          {'灯具依据':'校方修业大道照片，每杆一顶球、四侧球和独立环箍。西段采用相同式样，保留原估算杆高。'})
    from site_sections import AVENUE_LAMPS,lamp_station
    for x in AVENUE_LAMPS:
        for sign in (-1,1):
            xx,yy=lamp_station(x,sign)
            avenue_lamp(xx,yy)
        if x in AVENUE_LAMPS[1:]:
            bench(x+1.643,lamp_station(x,1)[1]+2.541,1)
        if x in AVENUE_LAMPS[:2]:
            binpair(x-3.262,lamp_station(x,1)[1]+.613)
            binpair(x-3.262,lamp_station(x,-1)[1]-.613)
    for x in range(-343,-275,18):
        if abs(x+273)<5:continue
        for sign in [1,-1]:
            avenue_lamp(x,63.5+sign*5.53,3.98)
            if x%3:bench(x+1.6,63.5+sign*8.18,sign)
        binpair(x+3.2,71.43)
    binpair(-155.43,78.244)
    for x,y in [(-124,68.808),(-105,68.416),(-86,67.916),(-67,67.752)]:lamp(x,y)
    for y in range(-124,41,16):
        for x in (-279.5,-174.6,-25.45):
            if x==-174.6 and -99<y<5:continue
            if x==-279.5:
                if y==-124 or y in (4,20):continue
                lamp(x,-76.94 if y==-76 else y);continue
            if x!=-25.45 or y<0:lamp(x,y)
    for y in range(-112,212,23):
        x=342-(y-62)*.302
        if not 21<y<109:lamp(x-10,y,True)
    # Gate approach lighting is built from the closer view in entry_verges.
    # In particular, the old pole at 293,20.5 stood in the branch road.
    for x in range(73,267,22):
        lamp(x,20.5);lamp(x,105)
    for x in (-307,-197,-246):
        box(x,73.95,1.81,5.5,.324,1.67,'red')
        box(x,73.76,1.8,5.22,.09,1.46,'cream')
        box(x,73.94,2.72,5.94,.86,.14,'brick')
        for u in (-2.5,2.5):box(x+u,73.94,1.34,.16,.21,2.68,'red')
        for i in range(4):
            c=x+1.28*(i-1.5)
            box(c,73.692,2.29,1.12,.026,.22,'#A33523')
            box(c-.33,73.692,1.9,.465,.03,.42,'#7B939B')
            for j in range(11):box(c+.26*(j<5),73.68,2.14-j*.089,.51 if j<5 else 1.1,.03,.017,'metal')
    for x in (-336,-207):
        box(x,69.24,1.62,.13,.13,3.23,'steel')
        for i,txt in enumerate(['图书馆  →','体育中心  →','←  西门']):
            box(x,69.145,3.07-i*.45,2.09,.075,.412,'#294B43')
            label(txt,x,69.095,3.08-i*.45,.232,'white',0,.006)
    flush()

def fences(site):
    group('滨湖围墙｜铁艺与红柱','校园设施',{'设计图':'2023年7月学校后勤基建处围墙施工方案'})
    pts=site['boundary']['points']
    for a,b in zip(pts,pts[1:]+pts[:1]):
        x,y=a;dx,dy=b[0]-x,b[1]-y;length=hypot(dx,dy);angle=atan2(dy,dx)
        n=max(1,round(length/11));span=length/n
        for j in range(n):
            cx=x+dx*(j+.5)/n;cy=y+dy*(j+.5)/n
            if (cx<-340 and 48<cy<80) or (cx>250 and 18<cy<110):continue
            w=min(1.5,span*.25)
            px=x+j*dx/n;py=y+j*dy/n
            if span>.71:
                box(px,py,1.05,w,.45,2.1,'brick',angle)
                box(px,py,2.114,w+.07,.5,.069,'red',angle)
            box(cx,cy,.17,span,.285,.34,'brick',angle)
            for z in (.53,1.79):box(cx,cy,z,span,.05,.042,'steel',angle)
            count=max(2,round((span-w)/.18))
            for k in range(count):
                along=w*.5+(k+.5)*(span-w)/count
                box(px+along*cos(angle),py+along*sin(angle),1.13,.032,.032,1.66,'steel',angle)
    flush()
