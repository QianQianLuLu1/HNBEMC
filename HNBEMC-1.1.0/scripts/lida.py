"""立达楼南立面与后排横窗楼翼。按旧全景 1、47、48 和校方图集估算。"""
from kit import *
from site_sections import LIDA_AXIS, LIDA_EAST, LIDA_TOP, LIDA_PORCH, LIDA_WIDTH, LIDA_FACE
from forecourt import brush
RED='oldVermilion'
WHITE='#EFEADF'
FRAME='#834037'

def entry(f,u):
    from campus_arch import lida_windows
    b=f.block
    from finishes import glazing,plain
    glazing('lidaMirror','#384145','#747768')
    plain('lidaStone','#372821','#967153',4.663,71,.003,.317)
    plain('lidaPatina','#394729','#667838',2.41,69,.004,.697)
    depth,top,col,half=LIDA_PORCH
    # Side lane crosses under the projecting roof. Only the doors are stepped.
    for j in range(3):
        h=.14*(3-j)
        b(u,1.395+.341*j,.078+h/2,4.29+.18*j,.366,h,'granite')
        b(u,1.529+.341*j,.086+h,4.22+.18*j,.044,.014,'#63554A')
    b(u,.72,.252,4.335,1.012,.498,'granite')
    b(u,.423,2.463,5.783,.313,4.11,'#CBBC9F')
    f.pane(u,.59,2.053,3.725,3.083,6,'#94876B','lidaMirror',.806)
    for j in (-1,1):
        b(u+j*.737,.791,1.979,.21,.096,2.896,'#C1B897')
        for k in range(6):
            b(u+j*.737,.846,.796+k*.463,.207,.016,.01,'#968B75')
        b(u+j*1.273,.827,.856,.851,.086,.486,'#877866')
        b(u+j*1.273,.872,1.285,.869,.02,.087,'#BDB18C')
    for z in (.615,1.738,2.991,3.447):
        b(u,.725,z,3.839,.098,.066,'#A9A087')
    for k in range(14):
        x=u+(k-6.5)*.386
        b(x,depth*.526,top-.83,.012,depth-.878,.007,'#A89B85')
    for k in range(9):
        b(u,1.431+k*.72,top-.832,5.408,.016,.009,'#BDB49B')
    for s in (-1,1):
        b(u+s*.164,.862,1.86,.032,.071,.747,'silver')
        b(u+s*.935,.811,1.45,1.833,.033,.065,'#A29A85')
        b(u+s*col,.858,2.46,.62,.65,4.42,WHITE)
        b(u+s*col,.86,.694,.645,.717,1.202,'#564639')
        b(u+s*col,depth-.445,top*.443,.65,.744,top*.888,WHITE)
        b(u+s*col,depth-.445,.801,.713,.814,1.426,'lidaStone')
        for z in (.257,.684,1.106,1.507):
            b(u+s*col,depth-.445,z,.721,.822,.012,'#BAAB9A')
        for z in (1.652,2.296,2.946,3.596,4.139):
            b(u+s*col,depth-.445,z,.652,.746,.01,'#C5BDAF')
        for d in (.572,depth-.094):
            b(u+s*col,d,1.478,.726,.132,.044,'lidaStone')
        b(u+s*col,depth-.445,.153,.842,.925,.177,'granite')
        b(u+s*col,depth-.445,1.552,.744,.844,.085,'granite')
        b(u+s*col,depth-.445,top-.934,.713,.822,.251,WHITE)
        # A pair of cream lintels above the glazed entrance, and recessed lamps.
        b(u,.903,3.827+(s+1)*.288,5.36,.65,.274,'sillSand')
        for j in range(3):
            cyl(*f.pos(u+s*1.686,2.182+2.17*j,top-.835),.132,.065,'brushed',16)
            cyl(*f.pos(u+s*1.686,2.182+2.17*j,top-.861),.117,.021,'frost',16)
    b(u,1.228,4.246,3.37,.075,.494,'darkBronze')
    b(u+2.18,.657,2.74,.523,.129,.3,'#244472')
    b(u-2.134,.67,2.23,.4,.131,.71,'cream')
    # Fascia, underside, narrow drip edge, sloping green top.
    for z,dw,dd,h,mat in [(top-.536,-.252,-.188,.586,'#E1D6BA'),(top-.221,-.124,-.087,.074,'#766654'),
                           (top-.105,0,0,.16,WHITE),(top+.018,.042,.03,.091,'stone')]:
        b(u,(depth+dd+.196)/2,z,2*half+dw,depth+dd-.196,h,mat)
    verts=[]
    for v,t in ((.296,.317),(depth-.152,.07)):
        for s in (-1,1):verts.append(f.pos(u+s*(half-.173),v,top+t))
    geo(verts,[(0,2,3,1)],'lidaPatina')
    for i in range(1,12):
        a=u+(i/12-.5)*(2*half-.366)
        bar(f.pos(a,.296,top+.322),f.pos(a,depth-.152,top+.074),.013,.015,'#50602F')
    for side in (-1,1):
        x=u+side*(half-.164)
        bar(f.pos(x,.293,top+.306),f.pos(x,depth-.139,top+.058),.089,.084,'#837263')
        face([f.pos(x,.293,top),f.pos(x,depth-.139,top),f.pos(x,depth-.139,top+.058),f.pos(x,.293,top+.306)][::side],'sillSand')
    lida_windows(f,u)

def central(f,u,H):
    b=f.block
    top=LIDA_TOP
    # The upper storey continues across the roof, with a separate parapet.
    b(u,.127,(top-.2)*.5,LIDA_WIDTH,.304,top-.2,RED)
    b(u,-6.101,(H+top-.35)/2,LIDA_WIDTH-.002,12.194,top-H-.35,RED)
    b(u,-5.958,top-.355,LIDA_WIDTH,12.418,.112,'terrace')
    for s in (-1,1):
        b(u+s*(LIDA_WIDTH/2-.08),-5.967,top-.219,.161,12.487,.342,RED)
        b(u+s*(LIDA_WIDTH/2-.011),-5.974,top+.004,.247,12.58,.104,'stone')
    b(u,-12.129,top-.217,LIDA_WIDTH-.094,.152,.35,RED)
    b(u,-12.188,top+.001,LIDA_WIDTH+.205,.264,.117,'stone')
    for z,d,w,h,m in ((top-.303,.275,LIDA_WIDTH+.279,.321,'cream'),(top-.142,2.636,12.756,.224,WHITE),
                      (top+.036,2.703,12.797,.135,'#65514A')):
        b(u,-.019,z,w,d,h,m)
    for j in range(-3,4):
        x=u+j*1.323
        b(x,.307,13.147,.256,.071,.255,'inset')
        for k in (-1,1):
            bar(f.pos(x-.121,.364,13.147+k*.121),f.pos(x+.121,.364,13.147-k*.121),.018,.025,'silver')
    for j,c in enumerate('立达楼'):
        x=u+(j-1)*2.564
        for s in (-1,1):
            b(x+s*.482,.194,top+1.115,.041,.052,1.967,'silver')
            bar(f.pos(x+s*.482,.187,top+1.662),f.pos(x+s*.482,-.926,top-.307),.036,.047,'metal')
        brush(c,*f.pos(x,.286,top+1.337),1.866,'frost',f.rot,.061)
    b(u,.189,top+.69,7.37,.081,.084,'silver')
    for j in range(-6,7):b(u+j*1.019,1.177,top+.21,.027,.036,.234,'silver')
    b(u,1.177,top+.339,12.624,.049,.042,'silver')
    entry(f,u)

def strip(f,left,right,n,H,d,rng):
    # Brick webs frame uninterrupted chalk-white vertical window surrounds.
    b=f.block
    span=right-left
    mid=(right+left)*.5
    gap=span/n
    if d>0:
        b(mid,d*.49,H*.5,span,d*1.027,H,RED)
        b(mid,d*.49,H+.088,span,d*1.044,.163,'terrace')
        b(mid,d-.082,H+.257,span,.212,.527,RED)
        b(mid,d-.038,H+.523,span+.096,.394,.094,'stone')
        for edge in (left+.135,right-.135):
            b(edge,d*.51,H+.255,.23,d,.52,RED)
            b(edge,d*.54,H+.523,.286,d+.096,.098,'stone')
    ww=min(gap*.683,2.219)
    for z in (.638,4.318,7.26,9.61):
        b(mid,d+.134,z,span+.055,.371,.155,'#BB6652')
        b(mid,d+.146,z+.082,span+.08,.39,.062,'stone')
    for j in range(n):
        x=left+(j+.5)*gap
        b(x,d+.091,5.108,ww+.534,.189,8.937,WHITE)
        for s in (-1,1):
            b(x+s*(ww*.5+.131),d+.201,5.108,.122,.279,8.972,WHITE)
        for level,(lo,hi) in enumerate([(.785,3.216),(4.928,7.074),(7.416,9.477)]):
            z=(lo+hi)/2
            f.pane(x,d+.18,z,ww,hi-lo,2,FRAME,rng.choice(('glass','glass2','glass3')),.671)
            b(x,d+.253,lo-.077,ww+.097,.285,.084,WHITE)
            if level<2:
                for k in range(1,12):
                    b(x+(k/12-.5)*ww,d+.447,z,.017,.023,hi-lo-.022,'#838887')
                for k in range(5):
                    b(x,d+.457,lo+(.13+.183*k)*(hi-lo),ww,.034,.024,'#84887D')
        b(x,d+.213,4.067,ww,.104,1.471,RED)
        b(x,d+.11,H-.207,.271,.093,.202,'inset')
    for s in (-1,1):
        b(mid+s*(span*.5-.165),d+.138,H*.5,.327,.301,H-.059,WHITE)

def south(f,H,west,rng):
    if west:
        strip(f,.014,f.L,5,H,0,rng)
        return
    x=(LIDA_AXIS-f.x)/f.c
    east=(LIDA_EAST-f.x)/f.c
    central(f,x,H)
    strip(f,x+LIDA_WIDTH*.5+.003,east,4,H,0,rng)
    strip(f,east,f.L,7,H,1.192,rng)
    # Narrow final light between the west return and the entrance block.
    strip(f,.001,x-LIDA_WIDTH*.5-.001,1,H,0,rng)
    f.block(east-1.357,.32,H+.283,2.79,1.208,.198,'stone')
    for step in range(3):
        f.block(east-.27,.792,3.24+3.097*step,.426,1.37,.21,RED)


def ribbon(f,H,levels,low):
    # Two adjoining wings north of Lida. On the south side the window bands
    # are continuous behind three stout piers, with a set-back, shaded terrace.
    b,L=f.block,f.L
    n=1 if low else 4
    gap=L/n
    h=H/levels
    for j in range(levels):
        b(L*.5,.114,(j+.107)*h,L,.373,.128,'#B16553')
        for i in range(n):
            x=(i+.5)*gap
            w=gap-.89
            f.pane(x,.01,h*(j+.526),w,h*.489,7,'#566471','glassSilver' if j==levels-1 else 'glass',.35)
            b(x,.102,h*(j+.268),w+.317,.27,.159,'#D2AC92')
            if i and j<levels-1:b(x-gap*.5,.134,h*(j+.5),.73,.3,h,'brick')
    if low:
        for z in (H+.174,H+.257):b(L/2,-.182,z,L-.42,.037,.041,'brushed')
    else:
        # Connection to the lower wing, visible above the right eave in lida.jpg.
        for d in (1.713,-1.64,-5.274):
            for z in (H+.127,H-.362):
                b(-3.901,d,z,7.79,.127,.099,'steel')
            for i in range(8):
                bar(f.pos(-i*.971,d,H+.112-.477*(i%2)),f.pos(-(i+1)*.971,d,H+.112-.477*((i+1)%2)),.058,.054,'steel')
        b(-3.883,-1.776,H+.241,7.76,7.331,.129,'metal')
        # The fascia projects beyond the low wing. Both feet must bear on
        # the terrace, behind the parapet. The projecting end is supported
        # by the continuous girder, not by a post hanging over the walk.
        from party_walls import CANOPY
        x,deck,base,seat,girder,rows=CANOPY
        soffit=H-.362-.099/2
        b(x,-1.776,soffit-girder/2,.193,7.331,girder,'steel')
        for d in rows:
            b(x,d,deck+base/2,.364,.382,base,'stone')
            b(x,d,deck+base+seat/2,.284,.292,seat,'steel')
            lo=deck+base+seat
            hi=soffit-girder
            b(x,d,(lo+hi)*.5,.161,.163,hi-lo,'steel')

def xin_return(f,H):
    w=f.L-2.51
    # Five lights and the horizontal white transoms distinguish the higher
    # corner of Zhixin from the much lower projecting wing on the south side.
    b=f.block
    b(f.L/2,.018,H+1.125,f.L,.518,2.32,'brick')
    b(f.L/2,.017,H+2.312,f.L+.13,.64,.081,'stone')
    f.pane(f.L/2,.289,H*.517,w,H-1.26,10,'#424B53','glass',0)
    for i in range(1,5):
        z=i*H/5
        b(f.L/2,.46,z,w+.175,.313,.291,WHITE)
        b(f.L/2,.457,z+1.141,w+.102,.093,.082,'steel')
    for s in (-1,1):
        b(f.L*.5+s*(f.L/2-.482),.304,H*.51,.901,.518,H*1.023,'brick')
    b(f.L/2,-8.067,H+1.021,f.L-.002,15.956,2.053,'brick')
    b(f.L/2,-8.087,H+2.113,f.L-.091,15.815,.124,'terrace')

