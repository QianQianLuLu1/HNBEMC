"""Track-east dining halls. West lobby from panorama 53, roof from track.jpg."""
from kit import *
from forecourt import trim
from finishes import course,plain,glazing
def finishes():
    course('salmonTile','#C89076','#DCACA0','#94685D',.094,.096,.004)
    course('ivoryTile','#D4D0BD','#E2DECD','#9B9B8B',.118,.116,.004)
    course('entryGrid','#A76A58','#BA8669','#966552',.291,.295,.01,False)
    glazing('diningGlass','#29425A','#577393')
    glazing('lobbyReflection','#273C46','#667976')
    addmat('doorClad','#BFC0B6',.155,.73)
    course('entryCeladon','#719188','#9AB4AA','#617F78',.29,.29,.007,False)
    course('entryPorphyry','#975D55','#BE8177','#744944',.29,.29,.007,False)
    plain('standingSeam','#B8C2C2','#E0E2DF',.201,17,.002,.54)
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
            b(u+(i-12.5)*.879,.777+j*.877,.246,.876,.876,.021,'entryCeladon' if (i+j)%2 else 'entryPorphyry')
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
        for d in (.44,1.97):
            b(u+k*3.96,d,4.91,.484,.44,9.49,'ivoryTile')
            b(u+k*3.96,d,.637,.53,.506,.823,'residenceBase')
            for z in (.428,.635,.842,1.049):
                b(u+k*3.96,d,z,.537,.513,.016,'#CEC6B4')
        for q in (6.66,10.04):
            b(u+k*q,1.194,2.112,.243,.33,3.701,'ivoryTile')
            b(u+k*q,1.194,.52,.317,.393,.573,'gateBase')
        f.pane(u+k*7.49,.135,1.987,7.15,3.327,6,'metal','diningGlass',.59)
        b(u+k*9.987,.248,1.54,1.631,.207,2.62,'#3C2A24')
        b(u+k*9.987,.407,2.99,1.658,.053,.22,'inset')
        b(u+k*9.987,.427,3.033,1.675,.041,.485,'cream')
        b(u+k*9.987,.453,3.183,1.462,.03,.069,'lacquer')
        for j in range(5):
            b(u+k*9.987+(j-2)*.297,.473,2.977,.252,.021,.177,
              ['#7F482A','#596F3D','#885D2D','#864035','#C68757'][j])
        for h in (.143,1.03,2.54):
            b(u+k*3.96,2.232,h,.493,.031,.021,'brushed')
    # Recessed stainless glass entrance. The historical number has changed in
    # campus notices, so the exterior carries the generic function only.
    b(u,1.114,3.665,23.96,2.477,.327,'ivoryTile')
    b(u,2.14,4.25,23.89,.34,1.066,'salmonTile')
    b(u,2.325,4.789,23.923,.136,.058,'darkBronze')
    for j,ch in enumerate('学生食堂'):f.text(ch,u+(j-1.5)*1.334,2.351,4.29,1.061,'#D9A021',.039)
    b(u-8.124,2.352,4.265,7.442,.068,.981,'lacquer')
    for j,ch in enumerate('立足绿色餐饮确保食品安全'):
        f.text(ch,u-8.124+(j-5.5)*.546+(-.096 if j<6 else .096),2.404,4.268,.45,'white',.016)
    # The door head in both panorama faces is a wide polished transom. The
    # narrow red safety stripe crosses the door leaves, not the whole lobby.
    b(u,.316,2.782,6.617,.222,.43,'doorClad')
    b(u,.333,3.232,6.672,.195,.447,'#442E1F')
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
        cyl(*f.pos(u+(i-6)*1.758,1.775,3.478),.116,.059,'brushed',20)
        cyl(*f.pos(u+(i-6)*1.758,1.775,3.446),.095,.018,'frost',20)
    # Soffit joints and narrow beams over the side arches.
    for x in (-7.84,-3.96,3.96,7.84):
        b(u+x,1.258,3.368,.398,1.974,.272,'ivoryTile')
    for i in range(-9,10):
        b(u+i*1.216,1.174,3.499,.019,2.255,.011,'#A4998B')
    for s in (-1,1):
        b(u+s*4.342,.704,1.712,.146,.129,.285,'#878880')
        b(u+s*4.342,.784,1.71,.122,.04,.234,'silver')
        for x in (6.66,10.04):
            b(u+s*x,1.19,.644,.302,.393,.811,'residenceBase')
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
    for j in range(3):
        c=u+(j-1)*7.637
        f.pane(c,1.85,7.139,7.61,4.817,5,'fenceFlat','diningGlass',.715)
        for l in range(1,4):b(c,1.989,4.791+l*1.162,7.68,.10,.059,'steel')
    for k in (-1,1):
        b(u+k*3.96,2.184,7.022,.484,.376,5.718,'ivoryTile')
        b(u+k*3.96,2.192,2.526,.492,.086,2.913,'#5476A2')
        b(u+k*3.96+.244*k,1.972,2.524,.05,.448,2.917,'#48627D')
        for z in (1.077,3.984):
            b(u+k*3.96,2.216,z,.524,.069,.023,'brushed')
        t='经营餐饮力争先' if k<0 else '服务师生真到位'
        for j,c in enumerate(t):f.text(c,u+k*3.96,2.254,3.69-j*.368,.309,'#F4C741',.015)
    for i in range(15):
        a=u+(i-7)*1.527
        if i in (1,4,9,11,13):
            b(a,1.981,6.561,1.442,.042,1.028,'lobbyReflection')
            b(a,2.017,6.033,1.465,.079,.05,'fenceFlat')
        if i%3==1:
            for s in (-1,1):
                bar(f.pos(a+s*.702,1.97,9.376),f.pos(a+s*.702,2.176,8.418),.042,.052,'metal')
            bar(f.pos(a,1.97,9.352),f.pos(a,2.17,8.438),1.385,.042,'diningGlass')
            b(a,2.171,8.415,1.444,.078,.061,'metal')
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
                face([p(i,k),p(i,k,-.442),p(i+1,k,-.442),p(i+1,k)],'standingSeam')
                bar(p(i,k,-.457),p(i+1,k,-.457),.111,.119,'#7E888F')
                bar(p(i,k,-.06),p(i+1,k,-.06),.125,.092,'silver')
                bar(p(i,k),p(i,k,-.458),.021,.024,'metal')
            if i in (0,63):
                k=0 if not i else 64
                face([p(k,j),p(k,j,-.442),p(k,j+1,-.442),p(k,j+1)],'standingSeam')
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
