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

def bench(x,y,side=1):
    for dx in (-.73,.73):
        for off in (-.17,.17):box(x+dx,y+off,.26,.1,.075,.43,'steel')
        box(x+dx,y,.442,.11,.61,.077,'metal')
        beam((x+dx,y+side*.225,.4),(x+dx,y+side*.34,1.02),.039,'metal')
    for j in range(6):box(x,y-.237+j*.095,.504,2,.085,.065,'wood')
    for j in range(3):box(x,y+side*(.24+.027*j),.68+.128*j,2,.07,.108,'wood')
def car(x,y,paint,flip=False):
    from mobility import sedan
    sedan(x,y,paint,flip)

def lines(g):
    import avenue_paint,road_fittings
    avenue_paint.build()
    road_fittings.build(g['road_fittings'])
    for i,x in enumerate((-295,-266.993,-248.423,-235.85,-199.54,-193.38,-187.22)):
        y=63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
        group('校内停车 %02d'%i,'道路细节',{'停车位':'修业大道'});car(x,y-3.41,['#812024','#69141B','#212A34','white','glass3','#4A5457','white'][i],True)
    import streetscape
    streetscape.build()
    import street_units
    street_units.build()

def fences(site):
    group('滨湖围墙｜铁艺与红柱','校园设施',{'设计图':'2023年7月学校后勤基建处围墙施工方案'})
    pts=site['boundary']['points']
    for a,b in zip(pts,pts[1:]+pts[:1]):
        if max(a[0],b[0])<-340:
            # The end piers may not enter the longer guard-house roof or
            # the return wall. Clip the actual segment before spacing bays.
            def on_line(h):
                return (a[0]+(h-a[1])*(b[0]-a[0])/(b[1]-a[1]),h)
            if a[1]>83.68 and b[1]<83.68:b=on_line(83.68)
            if b[1]<48.04 and a[1]>48.04:a=on_line(48.04)
        x,y=a;dx,dy=b[0]-x,b[1]-y;length=hypot(dx,dy);angle=atan2(dy,dx)
        n=max(1,round(length/11));span=length/n
        for j in range(n):
            cx=x+dx*(j+.5)/n;cy=y+dy*(j+.5)/n
            if (cx<-340 and 48.04<cy<83.68) or (cx>250 and 18<cy<110):continue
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
