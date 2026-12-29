"""Photo-visible differences between the older classrooms and residence blocks."""
from kit import *
from random import Random

def frames(f,u,d,z,w,h,cols,frame,glass,top):
    b=f.block
    # Behind the frame: a continuous deep gasket, then a rebated light.
    b(u,d+.029,z,w+.164,.10,h+.158,'inset')
    b(u,d+.079,z,w,.044,h,glass)
    for k in (-1,1):
        b(u+k*(w*.5+.025),d+.094,z,.083,.161,h+.143,frame)
        b(u,d+.09,z+k*(h*.5+.029),w+.125,.173,.079,frame)
    for i in range(1,cols):
        b(u+w*(i/cols-.5),d+.122,z,.052,.099,h+.013,frame)
    if top:
        b(u,d+.132,z+h*(top-.5),w+.024,.089,.052,frame)
    if 1.41<h<3.1 and w<5.1:
        b(u,d+.125,z-h*.5-.103,w+.217,.288,.076,'sillSand')
        # Some partly closed Venetian blinds are visible behind coats of glass.
        x,y,_=f.pos(u,0,z)
        seed=int((x*16.43+y*5.9+z*21.43)*100)
        if seed%11==1:
            drops=4+seed%6
            for j in range(drops):
                zz=z+h*.5-.05-j*.077
                b(u,d+.105,zz,w-.067,.009,.061,'#A4A39C')
        elif seed%13==3 and cols>1:
            x0=u-w/2+w/cols*.5
            for i in (-1,1):
                b(x0+i*(w/cols/2-.072),d+.205,z-.14*h,.043,.155,.69*h,'metal')
            b(x0,d+.265,z-.149*h,w/cols-.12,.04,h*.67,'glassSilver')
            b(x0,d+.278,z-.487*h,w/cols-.11,.078,.06,frame)

def condenser(f,u,z):
    b=f.block
    b(u,.259,z,.858,.411,.574,'#C9C7B7')
    b(u,.447,z,.808,.071,.481,'#DDDDD4')
    b(u+.294,.493,z+.096,.137,.017,.057,'#48677D')
    for sign in (-1,1):
        b(u+sign*.305,.26,z-.331,.061,.63,.069,'steel')
        b(u+sign*.305,.074,z-.133,.061,.067,.48,'steel')
        a=f.pos(u+sign*.305,.12,z-.11);c=f.pos(u+sign*.305,.43,z-.343)
        bar(a,c,.038,.039,'metal')
    beam(f.pos(u-.112,.487,z),f.pos(u-.112,.501,z),.212,'#4B5351',12)
    for j in range(-3,4):
        b(u-.112,.507,z+j*.054,2*sqrt(.047-(j*.054)**2),.016,.018,'#ADAFA8')
    b(u-.112,.519,z,.024,.019,.432,'silver')
    beam(f.pos(u+.44,.332,z-.116),f.pos(u+.511,.081,z-.312),.034,'rainPipe',6)

def lida_windows(f,u):
    # lida.jpg. Three window heights in five bays, with solid sections of
    # rendered brick between the lights. The steel grille sits outside the sash.
    from buildings import Wall
    from site_sections import LIDA_FACE
    f=Wall(f.pos(0,LIDA_FACE-1,0)[:2],f.pos(f.L,LIDA_FACE-1,0)[:2])
    b=f.block
    chalk='#F2EADB'; red='#843F3C';rail='#838887'
    for x,w in [(-3.694,1.488),(-1.253,.768),(0,1.284),(1.253,.768),(3.694,1.488)]:
        for s in (-1,1):
            b(u+x+s*(w*.5+.06),1.129,8.94,.14,.211,7.233,chalk)
        for z in (5.53,7.412,7.85,8.914,9.966,11.933,12.49):
            b(u+x,1.146,z,w+.173,.217,.099,chalk)
        for j,(lo,hi) in enumerate([(5.58,7.365),(7.899,8.864),(10.015,11.883)]):
            z=(lo+hi)*.5;h=hi-lo
            b(u+x,1.068,z,w,.053,h,'inset')
            b(u+x,1.097,z,w-.052,.036,h-.079,'glassSilver' if j==1 or x==0 else 'glass')
            # Muted fabric through the centre and side lights.
            if (j==1 and x!=1.253) or (j==2 and x in (-1.253,0,3.694)):
                for n in range(13):
                    dx=(n-6)*w/13.4
                    if j==2 and (n in (6,7) or x==3.694 and n>4):continue
                    b(u+x+dx,1.118+.003*(n%2),z-.068,w/13.2,.008,h-.214,
                      ['#ADAFA5','#A1A79C','#B8BAB2','#BDC0B5'][n%4])
            for s in (-1,1):
                b(u+x+s*(w/2-.014),1.141,z,.036,.069,h,red)
                b(u+x,1.142,z+s*(h/2-.023),w,.071,.045,red)
            if w>1.1:b(u+x,1.15,z,.044,.076,h,red)
            if j!=1:b(u+x,1.154,hi-.628,w,.072,.052,red)
            if j==0:
                n=round(w/.141)
                for k in range(n):
                    b(u+x+w*((k+.5)/n-.5),1.231,z,.02,.026,h-.032,rail)
                for k in range(5):
                    b(u+x,1.23,lo+.203+.346*k,w,.036,.027,rail)
    for dx in (-3.694,0,3.694):
        b(u+dx,1.127,12.506,4.02 if dx==0 else 2.096,.234,.071,chalk)
    b(u,1.114,12.716,10.976,.153,.066,chalk)
    # Split condenser and the service cable at the right of the centre lights.
    for dx in (2.08,2.87):
        b(u+dx,1.667,5.537,.075,.712,.202,'steel')
    b(u+2.48,1.624,5.955,1.031,.518,.901,'#DFE0D8')
    b(u+2.316,1.893,5.968,.644,.031,.791,'#535450')
    beam(f.pos(u+2.31,1.91,6.002),f.pos(u+2.31,1.929,6.002),.292,'#868784',18)
    for j in range(15):b(u+2.315,1.934,5.624+.049*j,.64,.022,.022,'white')
    for j in range(8):b(u+2.82,1.899,5.67+.067*j,.162,.026,.039,'#5A645E')
    b(u+2.79,1.899,6.299,.2,.026,.049,'#496178')
    path=[(1.92,1.19,10.47),(1.996,1.21,9.63),(1.95,1.29,7.064),(2.012,1.482,5.763)]
    for a,c in zip(path,path[1:]):
        bar(f.pos(u+a[0],*a[1:]),f.pos(u+c[0],*c[1:]),.039,.049,'steel')
    for j in range(4):b(u+1.986,1.244,6.218+j*1.226,.093,.157,.034,'silver')


def wire_bundle(f,z,d,count,period):
    """Sag between the façade cleats, from the 49/51/54 street views."""
    n=ceil(f.L/period);step=f.L/n
    for i in range(n+1):
        p=step*i
        f.block(p,d-.04,z+.083,.035,.165,.338,'steel')
        # Recessed galleries use the cross beam above to carry the cable.
        if f.L<19:
            bar(f.pos(p,d-.08,z+.197),f.pos(p,-.12,7.981),.035,.035,'steel')
        else:
            f.block(p,d*.492,z+.143,.05,d+.022,.05,'steel')
    for k in range(count):
        def at(i):
            x=step*i/10
            sag=(.074+.023*k)*sin(i%10*pi*.1)
            return f.pos(x,d+.042*cos(i*.246+k*2.3),z+.055*k-sag)
        for i in range(n*10):
            beam(at(i),at(i+1),.013 if k else .026,'#302C2D',6)

def window_caps(f,levels,height,ident):
    # Sunshades over the service cores on the ends of the residence wings.
    from buildings import PINK
    if f.L<9 or f.L>25 or abs(f.c)>.35: return
    b=f.block
    for k in range(1,levels+1):
        z=k*height/levels
        b(f.L*.5,.22,z-.031,f.L+.13,.49,.161,'sillSand')
        for side in (-1,1):
            b(f.L/2+side*(f.L*.5-.43),.152,z-height/levels*.5,.39,.301,height/levels,
              'peachTile' if ident in PINK else 'brick')
    for side in (-1,1):
        u=f.L/2+side*(f.L*.32)
        cyl(*f.pos(u,.352,height/2),.046,height,'rainPipe',8)
        for k in range(levels):cyl(*f.pos(u,.352,height/levels*(k+.5)),.06,.042,'steel',8)

def balcony(f,u,j,z,step,gap,rng):
    b=f.block;ground=step*j
    if not j:return
    # Drying poles and rails on the long dormitory façades.
    b(u,.869,ground+step-.384,gap-.24,.041,.044,'brushed')
    for side in (-1,1):
        b(u+.394*gap*side,.869,ground+step-.231,.034,.039,.404,'metal')
    for k in (-.34,-.25,-.16,.16,.25,.34):
        b(u+k*gap,1.106,ground+.904,.017,.04,.382,'silver')
    if rng.random()<.275:
        u0=u+gap*rng.uniform(-.25,.25)
        b(u0,.868,ground+step-.555,.021,.027,.321,'darkBronze')
        for side in (-1,1):
            beam(f.pos(u0,.867,ground+step-.599),f.pos(u0+.264*side,.867,ground+step-.761),.013,'metal',5)
        mat=rng.choice(['#B6C4CC','#9599A0','#DDDAD5','#BA9786','#E8D9AD','#797F84'])
        for i in range(5):
            b(u0+(i-2)*.086,.884+(i%2)*.021,ground+step-1.164,.096,.039,.84-.018*(i%2),mat)

def roof_details(f,depth,H,pts,ident,holes):
    from buildings import _inside
    L=f.L
    if depth<8 or L<20:return
    def safe(u,v):return _inside(*f.pos(u,v,0)[:2],pts) and all(not _inside(*f.pos(u,v,0)[:2],h) for h in holes)
    rng=Random(ident*13+97)
    for v in [1.55,depth-1.55]:
        if not all(safe(u,v) for u in [1.68+i*(L-3.36)/20 for i in range(21)]):continue
        for off in (0,.184):
            f.block(L/2,v+off,H+.344,L-3.63,.105,.09,'silver')
        for i in range(2,int(L)-2,4):
            f.block(i,v+.072,H+.201,.173,.426,.254,'stone')
    if L>38:
        u=L*.52;v=depth*.77
        if all(safe(u+a,v+d) for a in (-4,4) for d in (-1.3,1.3)):
            for i in range(rng.randrange(2,5)):
                x=u+(i-1.55)*1.81
                f.block(x,v,H+.22,1.69,1.35,.36,'stone')
                f.block(x,v,H+.708,1.47,1.037,.682,'silver')
                for j in range(5):f.block(x,v+.526,H+.489+.106*j,1.397,.073,.049,'metal')
                cyl(*f.pos(x,v,H+1.061),.424,.073,'screen',14)
                for j in range(6):
                    box(*f.pos(x,v,H+1.105),.772,.032,.016,'brushed',pi*j/6)
            for j in range(2):
                f.block(u,v-.761-j*.26,H+.268,7.24,.153,.173,'rainPipe')
