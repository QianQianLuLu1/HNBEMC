"""Track-east dining halls. West lobby from panorama 53, roof from track.jpg."""
from kit import *
from forecourt import trim
from finishes import course,plain,glazing
import dining_face as lobby_dims
def finishes():
    course('salmonTile','#C89076','#DCACA0','#94685D',.094,.096,.004)
    course('ivoryTile','#D4D0BD','#E2DECD','#9B9B8B',.118,.116,.004)
    course('entryGrid','#A76A58','#BA8669','#966552',.291,.295,.01,False)
    glazing('diningGlass','#0D1929','#243F56')
    glazing('lobbyReflection','#17232D','#344749')
    addmat('doorClad','#DAD6C9',.128,.81)
    addmat('hallEtching','#DFA619',.305,.28)
    addmat('hallBlueEnamel','#718CAB',.261,.31)
    addmat('hallLetter','#FFDC53',.211,.23)
    addmat('hallAluminium','#23313A',.33,.28)
    addmat('hallBanner','#991A18',.627,.03)
    course('hallWhiteTile','#CBD0CB','#E4E3D9','#7D847E',.099,.102,.005)
    course('entryCeladon','#719188','#9AB4AA','#617F78',.29,.29,.007,False)
    course('entryPorphyry','#975D55','#BE8177','#744944',.29,.29,.007,False)
    plain('standingSeam','#B8C2C2','#E0E2DF',.201,17,.002,.54)
    plain('hallPlinth','#39383B','#7A7974',2.4,32,.0015,.515)
    addmat('hallMortar','#ACA9A1',.77)


def west_signs(f,u):
    """Two piers break the fascia. Keep the soffit behind the lettering."""
    q=lobby_dims
    def panel(x0,x1,d0,d1,z0,z1,m):
        assert x1>x0 and d1>d0 and z1>z0
        f.block(u+(x0+x1)*.5,(d0+d1)*.5,(z0+z1)*.5,x1-x0,d1-d0,z1-z0,m)
    def character(role,i,ch,x,d,z,h,material,relief):
        ob=label(ch,*f.pos(u+x,d+relief+.001,z),h,material,f.rot,relief)
        ob.scale.x={'门额':1.24,'北侧横幅':1.045}.get(role,1.11)
        ob['食堂标识']=role
        ob['标识序号']=i+1
        ob['参照']='校方旧全景 53_l、53_b。历史门额按通称复原，食堂现行编号待核。'
    inner=q.PIER-q.PIER_HALF
    outer=q.PIER+q.PIER_HALF
    for sign,words in q.WORDS.items():
        x=sign*q.PIER
        left=x-q.PIER_HALF
        right=x+q.PIER_HALF
        # A single closed shaft with four stone courses and thin grout lines.
        low=q.GRADE
        for top in (.443,.649,.855,1.050):
            panel(left,right,q.PIER_BACK,q.FACE,low,top,'hallPlinth')
            panel(left,right,q.PIER_BACK,q.FACE,top,top+.010,'hallMortar')
            low=top+.010
        panel(left,right,q.PIER_BACK,q.FACE,low,q.PIER_TOP,'hallWhiteTile')
        panel(x-q.SIGN_HALF,x+q.SIGN_HALF,q.FACE,q.FRONT,q.SIGN_BOTTOM,q.SIGN_TOP,'hallBlueEnamel')
        for a,b in ((x-q.SIGN_HALF,left),(right,x+q.SIGN_HALF)):
            panel(a,b,q.FACE-.076,q.FACE,q.SIGN_BOTTOM,q.SIGN_TOP,'hallBlueEnamel')
        for i,ch in enumerate(words):
            character('南柱' if sign>0 else '北柱',i,ch,x,q.FRONT,3.683-.381*i,.304,'hallLetter',.006)
        panel(left,right,.0955,q.PIER_BACK,q.SOFFIT,q.HEAD_BOTTOM,'ivoryTile')
        panel(left,right,.673,q.PIER_BACK,3.561,q.SOFFIT,'ivoryTile')
    # Split the full-depth soffit and the thin fascia at both exposed piers.
    # The far corners stop in front of the two heavy side walls.
    bays=((-q.SOUTH,-outer-.010),(-inner+.010,inner-.010),(outer+.010,q.SOUTH))
    for lo,hi in bays:
        panel(max(lo,-11.625),min(hi,11.625),.0955,2.119,q.SOFFIT,q.HEAD_BOTTOM,'ivoryTile')
        panel(lo,hi,1.805,q.HEAD_FACE,q.HEAD_BOTTOM,q.HEAD_TOP,'salmonTile')
        panel(lo,hi,1.805,q.HEAD_FACE+.009,q.HEAD_TOP,4.951,'darkBronze')
    for a,b in ((-q.SOUTH,-11.625),(11.625,q.SOUTH)):
        panel(a,b,1.754,2.119,q.SOFFIT,q.HEAD_BOTTOM,'ivoryTile')
    for i,ch in enumerate(q.TITLE):
        x=(i-1.5)*1.54
        character('门额',i,ch,x,q.HEAD_FACE,4.414,.722,'hallEtching',.018)
    panel(-q.BANNER_END,-q.BANNER_START,2.198,q.BANNER_FACE,q.HEAD_BOTTOM,q.HEAD_TOP,'hallBanner')
    for z in (q.HEAD_BOTTOM+.028,q.HEAD_TOP-.028):
        panel(-q.BANNER_END,-q.BANNER_START,q.BANNER_FACE,q.BANNER_FACE+.003,z-.007,z+.007,'#BB3330')
    for x in (-13.165,-11.454,-8.796,-6.03,-4.389):
        panel(x-.024,x+.024,1.765 if x<-q.SOUTH else q.HEAD_FACE,2.198,4.026,4.853,'brushed')
    for i,ch in enumerate(q.BANNER):
        x=-(q.BANNER_END+q.BANNER_START)/2+(i-5.5)*.643+(-.204 if i<6 else .204)
        character('北侧横幅',i,ch,x,q.BANNER_FACE,4.412,.42,'white',.002)


def lobby(f,H):
    """The western wall faces the track and the pedestrian queueing area."""
    b=f.block;w=f.L;u=w*.5
    b(w/2,.047,H/2,w,.097,H,'salmonTile')
    b(w/2,.12,.485,w,.169,.912,'gateBase')
    b(w/2,1.28,.112,w,2.84,.204,'granite')
    b(w/2,1.16,.225,w,2.32,.035,'entryGrid')
    b(u,2.794,.106,22.47,.941,.216,'westPaver')
    b(u,3.248,.133,22.47,.133,.166,'stone')
    b(u,3.331,.105,22.49,.074,.021,'#775049')
    for i in range(26):
        for j in range(2):
            x=(i-12.5)*.879
            m='entryCeladon' if (i+j)%2 else 'entryPorphyry'
            if j and abs(abs(x)-lobby_dims.PIER)<.42:
                end=lobby_dims.PIER_BACK-.006
                b(u+x,(end+1.216)/2,.246,.876,end-1.216,.021,m)
                for side in (-1,1):
                    edge=x+side*.438
                    cut=copysign(lobby_dims.PIER,x)+side*(lobby_dims.PIER_HALF+.006)
                    b(u+(edge+cut)/2,(end+2.092)/2,.246,abs(edge-cut),2.092-end,.021,m)
            else:b(u+x,.777+j*.877,.246,.876,.876,.021,m)
    b(u,2.286,.231,22.875,.071,.053,'darkBronze')
    for i in range(32):
        b(u+(i-15.5)*.702,2.799,.216,.694,.881,.034,'granite')
    b(u,3.277,.195,22.445,.067,.061,'#784D41')
    for s in (-1,1):
        for i in range(3):
            x=u+s*(8.455+i*1.143)
            b(x,3.358,.065,.742,.283,.04,'steel')
            for j in range(13):b(x+(j-6)*.052,3.369,.086,.028,.192,.009,'inset')
    for k in (-1,1):
        b(u+12.84*k,.75,H/2,2.43,1.56,H,'salmonTile')
        b(u+12.84*k,1.51,.497,2.46,.287,.892,'gateBase')
        b(u+14.01*k,1.10,H/2,.53,1.33,H+.35,'ivoryTile')
        for d in (3.75,4.98,6.24,7.41):
            for du in (-.43,.43):
                f.pane(u+12.87*k+du,1.546,d,.44,.49,1,'metal','glass3',0)
        for j in (1,2):
            a=u+(14.45+j*2.49)*k
            f.pane(a,.109,2.23,2.143,2.951,2,'metal','diningGlass',.75)
            f.pane(a,.109,6.652,2.143,3.065,2,'metal','diningGlass',.75)
        b(u+k*17.92,.151,4.52,6.7,.163,.729,'ivoryTile')
        for c in (-2,2):b(u+k*17.92+c,.133,5.45,.223,.35,9.1,'ivoryTile')
        # Cream columns and grey granite bases. Small recessed doors flank the entrance.
        b(u+k*3.96,.44,2.011,.506,.463,3.51,'hallWhiteTile')
        # The smaller service-door recess is separate from the window field.
        b(u+k*6.66,.497,2.008,.387,.47,3.5,'hallWhiteTile')
        b(u+k*6.66,.497,.575,.421,.486,.637,'gateBase')
        for offset in (5.337,7.934):
            f.pane(u+k*offset,.123,1.991,2.061,2.958,3,'hallAluminium','diningGlass',.765)
        b(u+k*9.987,.207,1.964,1.986,.209,3.407,'salmonTile')
        b(u+k*9.987,.328,1.437,1.543,.032,2.331,'#382B27')
        b(u+k*9.987,.346,2.988,1.658,.057,.494,'inset')
        b(u+k*9.987,.378,2.99,1.631,.023,.466,'cream')
        b(u+k*9.987,.396,3.152,1.579,.012,.081,'lacquer')
        for j in range(5):
            c=u+k*9.987+(j-2)*.309
            b(c,.399,2.967,.275,.012,.188,('#7F482A','#596F3D','#885D2D','#864035','#C68757')[j])
            b(c,.402,2.838,.242,.015,.027,'#6A2D21')
        b(u+k*11.292,.179,1.936,.71,.101,3.355,'salmonTile')
    # Recessed stainless glass entrance. The historical number has changed in
    # campus notices, so the exterior carries the generic function only.
    west_signs(f,u)
    # The door head in both panorama faces is a wide polished transom. The
    # narrow red safety stripe crosses the door leaves, not the whole lobby.
    b(u,.316,2.782,6.617,.222,.43,'doorClad')
    b(u,.333,3.232,6.672,.195,.447,'#442E1F')
    b(u,.326,3.601,6.713,.236,.293,'#30241F')
    for j in range(44):
        b(u+(j-21.5)*.149,.449,3.443,.025,.025,.566,'#906547')
    for z in (2.536,3.011,3.423):
        b(u,.461,z,6.682,.105,.051,'brushed')
    for i in range(6):
        c=u+(i-2.5)*1.093
        f.pane(c,.292,1.407,1.046,2.202,1,'brushed','lobbyReflection',0)
        b(c,.462,1.402,1.063,.022,.095,'lacquer')
        b(c,.45,.401,1.066,.073,.154,'doorClad')
        b(c,.457,.732,1.069,.031,.074,'silver')
        a=c+(-1 if i%2 else 1)*.413
        for z in (1.024,1.719):b(a,.557,z,.036,.196,.041,'brushed')
        cyl(*f.pos(a,.627,1.376),.022,.843,'doorClad',12)
        for j in range(2):
            b(c+(j-.5)*.441,.482,1.411,.286,.009,.018,'#EFCCA8')
        if i not in (0,5):
            beam(f.pos(a,.464,1.589),f.pos(a,.487,1.589),.071,'#B9381A',18)
            b(a,.492,1.593,.081,.012,.034,'#FFCC65')
        for j in (-1,1):
            x=c+.461*j
            b(x,.429,1.416,.014,.019,2.108,'#63625F')
    b(u,.684,.252,6.711,.111,.04,'#5F5B57')
    for i in range(13):
        cyl(*f.pos(u+(i-6)*1.758,1.562,3.743),.116,.028,'brushed',20)
        cyl(*f.pos(u+(i-6)*1.758,1.562,3.72),.095,.018,'frost',20)
    # Soffit joints and narrow beams over the side arches.
    for x in (-7.84,7.84):
        b(u+x,1.055,3.651,.295,1.732,.212,'ivoryTile')
    for i in range(-9,10):
        if i and i%3:
            b(u+i*1.216,1.046,3.753,.012,1.883,.008,'#A4998B')
    for s in (-1,1):
        b(u+s*4.342,.704,1.712,.146,.129,.285,'#878880')
        b(u+s*4.342,.784,1.71,.122,.04,.234,'silver')
        # Dark back plates, red push strips and a small metal closer.
        a=u+s*9.987
        for d in (-1,1):
            b(a+d*.35,.396,1.431,.682,.092,2.238,'lobbyReflection')
            b(a+d*.061,.456,1.44,.038,.115,.479,'brushed')
            b(a+d*.356,.455,1.361,.674,.027,.078,'lacquer')
        b(a,.427,2.56,1.486,.159,.112,'darkBronze')
        b(a-s*1.041,.335,2.526,.332,.085,.217,'#286A72')
        for x in (11.87,13.74):
            cyl(*f.pos(u+s*x,1.668,4.807),.052,9.485,'rainPipe',10)
            for h in (.426,3.11,5.097,7.221,9.189):
                cyl(*f.pos(u+s*x,1.668,h),.071,.077,'steel',10)
                b(u+s*x,1.539,h,.089,.254,.039,'steel')
    for left,right in [(-11.634,-4.278),(-3.642,3.642),(4.278,11.634)]:
        c=u+(left+right)/2
        width=right-left
        b(c,1.815,7.246,width,.154,4.59,'inset')
        b(c,1.912,7.246,width,.04,4.586,'diningGlass')
        for j in range(6):
            b(u+left+.022+j*(width-.044)/5,1.951,7.246,.044,.138,4.59,'hallAluminium')
        for z in (4.978,5.783,6.958,8.159,9.491):
            for j in range(5):
                bay=(width-.044)/5
                b(u+left+.022+(j+.5)*bay,1.967,z,bay-.044,.07,.048,'hallAluminium')
        for j in ((3,) if left>0 else ()):
            a=u+left+.022+(j+.5)*(width-.044)/5
            for s in (-1,1):
                bar(f.pos(a+s*.646,2.011,9.376),f.pos(a+s*.646,2.212,8.275),.042,.052,'metal')
            bar(f.pos(a,2.011,9.359),f.pos(a,2.212,8.283),1.25,.032,'diningGlass')
            b(a,2.213,8.271,1.328,.059,.047,'metal')
    b(u,2.045,9.651,24,.48,.224,'ivoryTile')
    b(u,1.107,9.886,24.89,2.203,.328,'standingSeam')
    b(u,2.031,9.871,24.76,.532,.435,'standingSeam')

def roof_point(i,j,d=0):
    t=i/64;v=j/28
    z=11.76+.63*cos(2*pi*t)+1.083*sin(pi*v)+.24*sin(pi*t)
    return (-165.81+43.4*v,-103.49+46.73*t,z+d)

def curved_roof():
    group('南侧食堂｜起伏金属屋盖与西檐吊顶','食堂及配套',{'依据':'track.jpg、校方全景 1 和 53','尺寸':'位置按底图，屋面曲率与高度按照片估算'})
    x0,x1=-165.81,-122.41
    y0,y1=-103.49,-56.76
    p=roof_point
    for i in range(64):
        for j in range(28):
            face([p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j)],'standingSeam')
            face([p(i,j,-.442),p(i+1,j,-.442),p(i+1,j+1,-.442),p(i,j+1,-.442)],'paleWall')
            if j in (0,27):
                k=0 if not j else 28
                side=[p(i,k),p(i,k,-.442),p(i+1,k,-.442),p(i+1,k)]
                # The west return faces -X. Preserve the starting corner.
                face(side if k else [side[0],*side[:0:-1]],'standingSeam')
                bar(p(i,k,-.457),p(i+1,k,-.457),.111,.119,'#7E888F')
                bar(p(i,k,-.06),p(i+1,k,-.06),.125,.092,'silver')
                bar(p(i,k),p(i,k,-.458),.021,.024,'metal')
            if i in (0,63):
                k=0 if not i else 64
                side=[p(k,j),p(k,j,-.442),p(k,j+1,-.442),p(k,j+1)]
                # The north return faces +Y.
                face([side[0],*side[:0:-1]] if k else side,'standingSeam')
                bar(p(k,j,-.426),p(k,j+1,-.426),.095,.083,'#87959B')
            if j%3==1:
                bar(p(i,j,.018),p(i+1,j,.018),.059,.037,'#ADBAC0')
            bar(p(i,j,.014),p(i,j+1,.014),.015,.022,'#B3BDBB')
    for x in (-163.2,-124.42):
        for i in range(24):
            y=-100.876+i*1.793
            h=p((y-y0)/(y1-y0)*64,(x-x0)/(x1-x0)*28,-.39)[2]
            box(x,y,(9.12+h)/2,.132,1.816,h-9.12,'glassSilver')
            box(x,y-.878,(9.2+h)/2,.262,.063,h-9.2,'brushed')
    for y in (-58.58,-101.74):
        for j in range(24):
            x=-162.38+j*1.614
            box(x,y,10.55,1.639,.201,2.28,'ivoryTile')
            box(x,y,11.10,1.554,.247,.974,'glass2')
            h=p((y-y0)/(y1-y0)*64,(x-x0)/(x1-x0)*28,-.39)[2]
            box(x,y,(h+11.58)/2,1.64,.18,max(.07,h-11.58),'ivoryTile')
    flush()
def north_roof():
    # The downward VR face shows the narrow raised rectangular roof area.
    group('一食堂｜矩形采光顶、通风道和机组','食堂及配套',{'依据':'学校全景 1 向下视图，尺寸估算'})
    x=-144.1;y=-29.77
    box(x,y,8.854,21.84,13.39,.94,'porcelain')
    for i in range(18):
        yy=y+(i-8.5)*.763
        box(x,yy,9.365,21.72,.741,.059,'#9CA3A1' if i%3 else '#7E8C8F')
        box(x,yy-.371,9.416,21.9,.047,.097,'brushed')
    for i in range(13):
        for s in (-1,1):
            a=x+(i-6)*1.625
            box(a,y+s*6.853,8.921,1.16,.616,.781,'steel')
            box(a,y+s*7.146,8.958,1.073,.116,.56,'inset')
            for j in range(6):box(a,y+s*7.224,8.738+j*.093,1.067,.089,.034,'silver')
    for k in (-1,1):
        box(x+11.09*k,y,8.72,.522,15.89,.449,'silver')
        box(x+k*11.86,y+5.55,8.942,1.334,3.178,1.06,'steel')
    flush()
