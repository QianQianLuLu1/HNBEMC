"""East Lake track. The occupied dais in 2026 photos is a permanent three-bay structure.
The large printed board, flags and podium disappear between events and are omitted.
"""
from kit import *
from site_sections import DAIS_X as X, DAIS_Y as Y, DAIS_HEIGHT as H, DAIS_SPAN, DAIS_WIDTH, DAIS_BAY as W, DAIS_SILL, DAIS_EAVES as E
from finishes import course,plain
COL='运动场'
L=DAIS_SPAN/2
T='daisTiles'
M='canopyWhite'
N='brushed'
def railing(x,a,b,z,n):
    for i in range(n+1):
        y=a+(b-a)*i/n
        cyl(x,y,z+.534,.028,1.08,N,10)
        cyl(x,y,z+.036,.069,.054,'silver',12)
        if i<n:
            cyl(x,a+(b-a)*(i+.5)/n,z+.373,.014,.738,N,7)
    for h,r in ((.335,.017),(.714,.018),(1.083,.037)):
        beam((x,a,z+h),(x,b,z+h),r,N,10)

def structure():
    course(T,'#62676A','#797D80','#B9BCB7',.218,.067,.006,True,.5,.84)
    plain('daisPlaster','#C8C9BF','#F4F0E5',1.57,48,.008,.79)
    plain('tensioned','#E1DBCF','#F9F8F6',1.45,101,.001,.41)
    addmat(M,'#D7DACA',.378,.14)
    group('西看台｜灰砖台基、内凹门洞与高窗',COL,{'依据':'学校第二十届田径运动会开幕，2026年11月。外侧通道后方布置为推估。','平台标高_m':H,'门洞净宽_m':DAIS_WIDTH})
    # True central passage, including a floor, deep jambs and shadows from a rear screen.
    box(X-1.81,Y,.055,3.69,2*L,.106,'oldSteps')
    roof=H-.518
    for side in (-1,1):
        a,b=DAIS_WIDTH/2,L-.18
        # Leave apertures by making the two front masonry strips out of five panels.
        pc=5.65
        f=pc-.68;g=pc+.68
        for left,right in [(a,f),(g,b)]:
            box(X-1.759,Y+side*(left+right)/2,(roof+.085)/2,3.135,right-left,roof-.085,T)
        for low,high in [(.085,DAIS_SILL),(DAIS_SILL+.739,roof)]:
            box(X-1.759,Y+side*pc,(low+high)/2,3.135,1.36,high-low,T)
        x=X-.198
        y=Y+side*pc;z=DAIS_SILL+.37
        box(x-.161,y,z,.078,1.36,.74,'glass3')
        for e in (-1,1):
            box(x-.021,y+e*.668,z,.12,.048,.781,'metal')
            box(x-.002,y,z+.37*e,.153,1.421,.049,'steel')
        for j in range(-5,6):cyl(x+.025,y+.113*j,z,.012,.725,'brushed',8)
        box(x+.038,y,z-.036,.03,1.31,.03,'brushed')
        box(x-.173,Y+side*(a+.022),1.138,.42,.079,2.11,'stepTops')
        box(X-1.882,Y+side*(a+.107),1.081,2.822,.27,2.12,'daisPlaster')
        for d in (3.71,10.16):
            box(X-.063,Y+side*d,roof-.066,.37,.257,.136,'stone')
        # rear service hatches
        for y0 in (4.97,9.66):
            q=Y+side*y0
            box(X-3.344,q,1.12,.127,2.45,2.1,'steel')
            for j in range(21):box(X-3.436,q,.154+j*.097,.08,2.326,.085,'#898D91')
            for d in (-1,1):box(X-3.485,q+1.22*d,1.11,.092,.071,2.144,N)
    # Panel recessed behind both jambs. The photo shows a deeply shaded
    # vestibule with a small right-side opening. The far side is estimated.
    box(X-3.514,Y-.366,1.18,.176,DAIS_WIDTH-.684,2.153,'#434443')
    box(X-3.468,Y+1.326,1.148,.124,.738,2.09,'#212120')
    for dy in (.973,1.692):box(X-3.38,Y+dy,1.122,.093,.045,2.12,'#454947')
    box(X-3.384,Y+1.319,2.168,.092,.778,.051,'#4E5250')
    box(X-3.348,Y+1.1,1.151,.08,.027,.323,'brushed')
    box(X-3.389,Y-.367,.232,.092,2.792,.25,'#343439')
    for i in range(6):box(X-3.39,Y-1.19,.455+i*.239,.134,.127,.217,'#393A3A')
    box(X-1.8,Y,2.288,3.37,DAIS_WIDTH,.138,T)
    for xx in (-1,-2.62):cyl(X+xx,Y,2.207,.136,.031,'frost',16)
    # Floor slab and thin white coping, bevelled plan corners like the aerial.
    edge=[(X-.29,Y-L),(X+.21,Y-L+.52),(X+.21,Y+L-.52),(X-.29,Y+L),(X-3.65,Y+L),(X-3.65,Y-L)]
    slab(edge,roof,H-.06,T)
    slab(edge,H-.06,H,'stepTops')
    for i in range(2):
        side=2*i-1
        box(X-3.06,Y+side*(L+1.275)/2,H+1.479,.175,L-1.255,2.96,'daisPlaster')
        box(X-3.066,Y+side*(L+1.275)/2,H+2.988,.216,L-1.187,.087,'white')
        for d in (.18,2.76):box(X-2.947,Y+side*(L+1.275)/2,H+d,.092,L-1.264,.097,'porcelain')
        for d in (1.26,L-.05):box(X-3.024,Y+side*d,H+1.489,.28,.144,2.98,M)
    box(X-3.065,Y,H+2.692,.174,2.55,.566,'daisPlaster')
    box(X-3.065,Y,H+2.986,.218,2.55,.09,'white')
    for side in (-1,1):
        box(X-3.055,Y+side*.64,H+1.204,.063,1.22,2.407,'lobby')
        for d in (0,1.229):box(X-3,Y+side*d,H+1.207,.072,.062,2.414,N)
        box(X-2.934,Y+side*.109,H+1.167,.063,.028,.56,'silver')
    railing(X+.129,Y-L+.614,Y+L-.614,H,21)
    for side in (-1,1):
        q=Y+side*(L-.112)
        for h in (.32,.73,1.08):beam((X-.34,q,H+h),(X-1.38,q,H+h),.026,N)
        for x in (-.34,-1.38):cyl(X+x,q,H+.534,.028,1.072,N)
        # Stairs meet the raised floor and the bleachers.
        for i in range(16):
            z=H-(H-.105)*(i+1)/17
            y=Y+side*(L+.149+.298*i)
            box(X-2.407,y,z/2,1.96,.30,z,'oldSteps')
            box(X-2.409,y,z-.015,1.969,.317,.041,'stepTops')
            for u in (-3.29,-1.498):
                if i%3==0:cyl(X+u,y,z+.488,.029,.976,N)
                if i==0:
                    for d in (.48,.98):
                        beam((X+u,Y+side*L,H+d),(X+u,Y+side*(L+4.77),.196+d),.033,N)
        a=Y+side*(L+4.91)
        b=-88.14 if side==-1 else -3.08
        for j in range(4):
            cy=a+(b-a)*(j+.5)/4
            span=abs(b-a)/4-.012
            for k in range(3):
                xx=X-.49-.732*k
                h=.353+.304*k
                box(xx,cy,h/2,.734,span,h,'#878782')
                box(xx+.013,cy,h+.014,.754,span,.043,'#BBBAB1')
                box(xx+.373,cy,h-.055,.023,span,.041,'#696F6E')
                for offset in (-.25,.25):
                    box(xx,cy+offset*span,h+.053,.457,span*.423,.04,'#848986')
            if j==1:
                for d in (-1.415,1.415):cyl(X-1.95,cy+d,1.385,.029,1.82,N)
                box(X-1.95,cy,2.063,.057,3.28,.531,'white')
                box(X-1.911,cy,2.063,.027,3.12,.398,'#3C7B93')

def membrane():
    # Three saddle-shaped strips span four inclined tapered supports. At the back,
    # a triangular tension panel reaches a lower corner at each side.
    group('西看台｜三跨白色张拉膜与弧肋',COL,{'实拍':'stand_bays.png / stand_front.jpeg / track.jpg','膜顶开间数':3,'单跨估长_m':W})
    from site_sections import sail
    def lowered(pt,a):return (*pt[:2],pt[2]-a)
    for j in range(3):
        for v in range(10):
            for k in range(18):
                f=[sail(j,(k+r)/18,(v+s)/10) for r,s in ((0,0),(0,1),(1,1),(1,0))]
                face(f,'tensioned')
                if not k or k==17:
                    a,b=(f[:2] if k==0 else f[2:][::-1])
                    beam(a,b,.062,M,8)
                if v in (0,3,6,9):
                    a,b=(f[0],f[3]) if v!=9 else (f[1],f[2])
                    beam(lowered(a,.049),lowered(b,.049),.059 if v!=9 else .094,M,8)
        for t in (.25,.5,.75):
            for v in range(10):beam(lowered(sail(j,t,v/10),.014),lowered(sail(j,t,(v+1)/10),.014),.014,'#BAAEA0',5)
    for j in range(4):
        y=Y+(j-1.5)*W
        cyl(X-2.559,y,H+.104,.267,.207,'stoneCourse',16)
        cyl(X-2.559,y,(H+6.643)/2,.159,6.643-H,M,16,.094)
        beam((X-2.56,y,5.283),(X+1.143,y,E-.146),.108,M,12)
        beam((X-2.56,y,5.283),(X-4.215,y,E-1.77),.074,M,10)
        beam((X-2.56,y,6.106),(X-.03,y,E-.57),.062,M)
        beam((X+.684,y,E-.214),(X+.684,y,E+1.986),.059,M)
        for s in (-1,1):
            beam((X+.684,y,E+1.38),(X+.684,y+.422*s,E+.993),.031,M,7)
            if 0<=j+.5*s<=3:
                beam((X+.684,y,E+1.347),(X+1.15,y+s*W*.498,E+.099),.014,N,6)
            beam((X-2.59,y,5.71),(X-2.75,y+.704*s,6.94),.053,M,8)
        beam((X+.684,y,E+1.954),(X-4.193,y,E-1.696),.016,N,7)
        for z in (H+.215,5.298,6.089):
            cyl(X-2.559,y,z,.164,.054,'silver',12)
        if j in (0,3):
            d=-1 if j==0 else 1
            q=(X-4.166,y+d*3.161,6.126)
            a=j if not j else 2
            t=0 if not j else 1
            for k in range(10):
                p=sail(a,t,k/10);r=sail(a,t,(k+1)/10)
                face([q,r,p] if d==1 else [q,p,r],'tensioned')
            for p in (sail(a,t,0),sail(a,t,1),(X-2.56,y,5.28),(X+.684,y,E+1.943)):
                beam(q,p,.04 if p[2]<8.5 else .017,M,8)
    flush()

def paint(x,y,outer,length,lane):
    # Short triangular exchange marks and run-in dashes, kept off the white dividers.
    group('田径场｜接力黄标、弯道虚线与排水箅',COL,{'实拍':'track_south.jpeg / track_north.jpg','注':'按照片分段设置，非比赛放线图。'})
    for s in (-1,1):
        def arc(r,phi):
            return (x+r*cos(phi),y+s*(length+r*sin(phi)),.102)
        for i in range(8):
            r=outer-lane*(i+.5)
            phi=(.33+i*.086 if s<0 else pi-.32-i*.087)
            a,b=arc(r-.343,phi),arc(r+.346,phi)
            bar(a,b,.047,.006,'#F3C148')
            bar(a,arc(r-.217,phi+.003),.042,.007,'#F6BF35')
            for k in range(8):
                t=.421+.022*k+i*.067
                if s>0:t=pi-t
                bar(arc(r+.27,t),arc(r+.27,t+.011),.044,.006,'#EEECDD')
        for i in range(14):
            theta=pi*(.5+i)/14
            r=outer-8*lane-.14
            for j in range(7):
                mid=theta+(j-3)*.00112
                bar((*arc(r-.047,mid)[:2],.127),(*arc(r+.048,mid)[:2],.127),.021,.006,'#505251')
    flush()
