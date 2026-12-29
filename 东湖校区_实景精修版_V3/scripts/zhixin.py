"""South elevation seen from the lawn. See align_zhixin.py for image control."""
from kit import *
from forecourt import brush
from finishes import glazing,course
from site_sections import XIN_MARGIN,XIN_COPING,XIN_BAYS,XIN_EAST,XIN_PORTAL

FRAME='#4C5961'
TRIM='#E1DFCF'
WALL='xinFaience'

def materials():
    if WALL in MAT:return
    course(WALL,'#BC6046','#CB7257','#9C523F',.193,.066,.005,True,.5)
    course('xinLanding','#A6A59B','#B7B4AC','#757067',1.023,.335,.008,False,.5)
    glazing('xinSky','#516E80','#95B4BE')
    glazing('xinGrey','#4D646E','#78969C')
    glazing('xinSmoked','#385361','#65838C')
    addmat('xinLetters','#E1E3DD',.319,.322)

def east_stair(f,H):
    """Stair head rises above the four-storey frontage and sits behind it."""
    materials()
    b=f.block
    L,top=XIN_EAST
    w=L-2.72
    b(L/2,.077,top/2,L,.506,top,WALL)
    b(L/2,-4.451,(H+top)/2,L,8.623,top-H,'brick')
    b(L*.5,-4.21,top-.044,L+.026,9.101,.095,'terrace')
    b(L+(f.L-L)/2,.064,H/2,f.L-L,.162,H,'brick')
    b(L+(f.L-L)/2,.064,H+.31,f.L-L,.221,.653,WALL)
    u=L*.504
    f.pane(u,.345,10.649,w,20.287,16,FRAME,'xinSky',0)
    for k in range(6):
        z=.543+k*4.017
        b(u,.519,z,w+.253,.405,.279,TRIM)
        b(u,.664,z-.164,w+.223,.085,.062,'#757876')
        if k==5:continue
        for v in (1.28,2.345):
            b(u,.502,z+v,w+.085,.103,.044,FRAME)
        if k in (1,2,3):
            for s in (-1,1):
                a=u+s*w*.338
                b(a,.528,z+1.015,.713,.073,.607,'inset')
                for side in (-1,1):
                    bar(f.pos(a+side*.358,.561,z+1.337),f.pos(a+side*.358,.765,z+.757),.044,.036,'silver')
                bar(f.pos(a,.56,z+1.331),f.pos(a,.752,z+.763),.688,.031,'xinSmoked')
                b(a,.752,z+.755,.739,.051,.043,'silver')
    for side in (-1,1):
        y=u+side*(w/2+.094)
        b(y,.411,10.601,.174,.218,20.413,'#974B38')
        b(y,.434,20.911,.198,.242,.157,'#BA6346')
    # Lightning terminals and their returns to the roof.
    for a in (.329,L-.476):
        cyl(*f.pos(a,-.475,top+.288),.036,.886,'brushed',8,.019)
        beam(f.pos(a,-.475,top+.159),f.pos(a,-2.41,top+.149),.019,'brushed',7)
        for v in (.475,2.41):cyl(*f.pos(a,-v,top+.065),.045,.192,'steel',8)

def portal(f):
    b=f.block
    u,W,D,T=XIN_PORTAL
    floor=.654;soffit=T-2.112
    b(u,D*.5,floor/2,W+.159,D+.101,floor,'xinLanding')
    for j in range(5):
        d=D+.223+.34*j
        z=floor-j*(floor-.061)/5
        b(u,d,z/2,W+.217+.08*j,.346,z,'xinLanding')
        b(u,d+.172,z-.028,W+.23+.08*j,.026,.051,'#8A8A7E')
        for offset in (.095,.126):
            b(u,d+offset,z+.001,W+.2,.01,.004,'#686862')
    for s in (-1,1):
        # Deep orange brick returns on either side, with narrow reveals and
        # two pairs of ivory supports just inside the line of the soffit.
        b(u+s*(W/2-1.12),D*.5,(T+floor)/2,2.24,D,T-floor,WALL)
        for dx in (5.847,9.297):
            a=u+s*dx
            cyl(*f.pos(a,D-1.09,(soffit+floor)/2),.417,soffit-floor,TRIM,26)
            cyl(*f.pos(a,D-1.09,floor+.131),.434,.262,'stoneCourse',26)
        a=u+s*(W/2+.116)
        cyl(*f.pos(a,.286,(T-.886)/2),.078,T-.886,'rainPipe',10)
        for z in (1.234,4.634,8.174):
            cyl(*f.pos(a,.286,z),.092,.076,'brushed',10)
            b(a,.15,z,.074,.26,.033,'metal')
    b(u,D/2,T-1.058,W-4.464,D,2.116,WALL)
    b(u,D/2,soffit-.123,W-4.46,D-.099,.253,TRIM)
    for j in range(9):
        a=u+(j-4)*2.162
        for d in (1.183,3.672):
            cyl(*f.pos(a,d,soffit-.261),.123,.022,'brushed',14)
            cyl(*f.pos(a,d,soffit-.278),.104,.015,'frost',14)
    for i,ch in enumerate('知新楼'):
        brush(ch,*f.pos(u+(i-1)*4.139,D+.074,T-1.026),1.312,'xinLetters',f.rot,.047)
    curtain=W-4.38
    f.pane(u,.151,(soffit+floor)/2,curtain,soffit-floor-.277,18,FRAME,'xinSmoked',0)
    for z in (3.711,4.578,5.962,7.393,8.483):
        b(u,.32,z,curtain,.1,.057,'steel')
    b(u,.289,4.022,curtain,.066,.589,'xinGrey')
    for i in range(19):
        x=u+(i/18-.5)*curtain
        b(x,.396,6.535,.073,.177,4.192,'#869695')
        if i in (0,18):
            b(x,.411,4.864,.151,.225,8.212,'#6B7C7E')
    for i in range(2):
        b(u,.391,4.317-i*.616,curtain,.25,.083,'#B2BCB6')
        b(u,.412,3.56-i*2.743,curtain*.32,.277,.109,'silver')
    for dx in (-7.72,-5.43,5.43,7.72):
        b(u+dx,.271,6.65,.138,.078,4.608,'#AAC1BC')
    for j in range(6):
        a=u+(j-2.5)*1.09
        f.pane(a,.424,2.181,1.038,2.944,1,'brushed','xinSmoked',0)
        b(a,.552,1.449,1.029,.033,.057,'#B4B9B6')
        b(a,.571,.774,1.035,.041,.182,'steel')
        sign=1 if not j%2 else -1
        cyl(*f.pos(a+sign*.431,.661,2.036),.021,.806,'brushed',9)
        for z in (1.655,2.417):b(a+sign*.431,.591,z,.038,.145,.04,'brushed')
    # Low spheres delineate the landing and leave the entrance unobstructed.
    for sign in (-1,1):
        for i in range(4):
            a=u+sign*(5.191+1.91*i)
            cyl(*f.pos(a,D+2.37,.123),.189,.161,'stoneCourse',14)
            sphere(*f.pos(a,D+2.37,.317),.263,.263,.26,'granite',13)

def frontage(f,H):
    materials()
    b,L=f.block,f.L
    B.props.update({'立面依据':'zhixin.jpg，顶排连续 16 个开间，门前草坪机位见 REF_zhixin',
                    '顶层南窗开间数':XIN_BAYS,'门框参考尺寸_m':XIN_PORTAL})
    gap=(L-2*XIN_MARGIN)/XIN_BAYS
    b(L*.5,.009,XIN_COPING*.5,L,.091,XIN_COPING,WALL)
    b(L*.5,-.096,H+(XIN_COPING-H)/2,L,.285,XIN_COPING-H,WALL)
    b(L*.5,-.101,XIN_COPING-.018,L+.061,.37,.054,'#B86D51')
    b(L/2,.06,.175,L,.186,.346,'stoneCourse')
    for i in range(XIN_BAYS):
        u=XIN_MARGIN+gap*(i+.5)
        # The brick ventilation slots are two recessed rows per bay, not an
        # arbitrary line of roof fixtures.
        for j in range(8):
            for z in (H-.033,H+.461):
                a=u+(j-3.5)*.377
                b(a,.068,z,.152,.026,.126,'#833D2C')
                b(a,.086,z+.011,.114,.023,.081,'#381D19')
        width=gap*.718
        for j in range(4):
            if 4<=i<=9 and j<2:continue
            top=(3.79,8.06,12.53,H-.964)[j]
            bot=(.41,5.399,9.905,14.363)[j]
            h=top-bot-.23;z=bot+h/2
            glass='xinSmoked' if j==0 else ('xinGrey' if (j+i)%4==1 else 'xinSky')
            f.pane(u,.077,z,width,h,4,FRAME,glass,.803)
            b(u,.216,top,width+.225,.33,.32,TRIM)
            b(u,.172,bot-.117,width+.208,.307,.222,TRIM)
            b(u,.223,bot+h*.192,width,.073,.049,FRAME)
            if j>=2 and not (j==2 and 4<=i<=9):
                b(u,.099,bot-.812,width+.172,.083,1.122,'inset')
                for k in range(8):
                    b(u,.188,bot-.317-k*.129,width+.101,.188,.082,'#A7AAA0')
            if j==1:
                b(u,.079,4.568,width,.109,1.14,'#CF8C69')
                if i in (0,2,10,12,13,15):
                    f.condenser(u+(-.58 if i%3 else .448),4.563)
            if j==0:
                # Narrow folded curtains behind the lower transom.
                for k in range(18):
                    a=u+width*((k+.5)/18-.5)
                    b(a,.185,z-.389,width/18-.006,.008,h-.825,
                      ('#555A58','#64625C','#77736A')[(i*7+k)%3])
            if j and (i+j)%3:
                a=u+width*(.367 if (i+j)%2 else -.36)
                bar(f.pos(a,.205,bot+.528),f.pos(a,.376,bot+.04),width*.222,.032,'xinSmoked')
                b(a,.383,bot+.041,width*.235,.045,.064,'silver')
    for i in range(XIN_BAYS+1):
        a=XIN_MARGIN+gap*i
        low=XIN_PORTAL[-1] if 4<=i<=10 else .117
        b(a,.126,(XIN_COPING+low)/2,.719 if i in (0,XIN_BAYS) else gap*.242,.269,XIN_COPING-low,WALL)
    portal(f)
    # The white roof characters and the diagonal supports have separate
    # heights from the brick coping. Their spacing comes from the photograph.
    for ch,x in zip('务本崇实修德精业',(12.6,17.16,21.83,26.39,32.48,37.16,41.97,46.64)):
        for sign in (-1,1):
            a=x+sign*.758
            b(a,-.274,20.466,.075,.091,3.224,'steel')
            beam(f.pos(a,-.274,21.341),f.pos(a,-2.43,H+.151),.053,'steel',7)
            b(a,-2.43,H+.138,.379,.317,.182,'granite')
        f.text(ch,x,-.016,20.842,2.81,'xinLetters',.087)
    for x in (62.524,67.21):
        cyl(*f.pos(x,-.76,21.123),.025,6.37,'brushed',8,.014)
        b(x,-.76,H+.21,.456,.489,.394,'stone')
