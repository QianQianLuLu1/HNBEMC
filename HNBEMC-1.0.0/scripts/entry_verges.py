"""东门沿侧路的砖柱、铁艺与路灯。以近照朝校园内的方向为准。
南侧保留底图上的支路开口。柱距和遮挡段为推估，未向市政道路外推。
"""
from kit import *
from site_sections import GATE_RAILS as RAILS,GATE_ROAD_LIGHTS as LAMPS

def panels(x,y,sign,length,n):
    # Capstones, narrow fluted inset and a light open iron fence.
    pitch=length/n
    m='#2D3029'
    for i in range(n+1):
        xx=x+i*pitch
        box(xx,y,1.245,.621,.619,2.482,'gateRed')
        box(xx,y,.259,.76,.759,.587,'gateBase')
        box(xx,y,.562,.787,.82,.093,'#955743')
        for k,col in [(-1,'#BC7661'),(0,'#CB8968'),(1,'#BD7E60')]:
            box(xx+.135*k,y-sign*.313,1.529,.037,.039,1.66,col)
        for z,d,h in [(2.267,.685,.099),(2.358,.766,.092),(2.438,.715,.088)]:
            box(xx,y,z+.17,d,d,h,'gateRed')
        cyl(xx,y,2.721,.187,.152,'gateBase',16,.128)
        sphere(xx,y,2.945,.17,.17,.184,'frost',16)
    for i in range(n):
        mid=x+pitch*(i+.5)
        w=pitch-.598
        box(mid,y,.217,w,.361,.487,'gateRed')
        box(mid,y,.47,w,.41,.095,'#6B5144')
        for z in (.571,.841,1.976,2.103):
            box(mid,y,z,w,.069,.063,m)
        count=round(w/.141)
        for k in range(count):
            u=mid+((k+.5)/count-.5)*w
            top=2.166+.211*sin((k+.5)*pi/count)
            box(u,y,(.507+top)/2,.034,.032,top-.507,m)
            cyl(u,y,top+.065,.047,.156,m,5,.003)
            if k%2 or k==count-1:continue
            v=u+w/count
            beam((u,y,.601),(v,y,.812),.011,m,4)
            beam((v,y,.601),(u,y,.812),.011,m,4)

def light(i,x,y,s):
    mat='#B1B5B5'
    box(x,y,.153,.298,.31,.353,'#85817A')
    if x>280:
        # Nearer lamps on either side have a recurved brace and a shorter mast.
        # The braced end points toward the road. A small finial extends above.
        cyl(x,y,2.496,.071,4.912,'#D6D9D9',16,.047)
        cyl(x,y,.813,.094,1.272,'brushed',14,.079)
        for z,r in ((.317,.126),(.401,.119),(1.436,.087),(4.276,.064),(4.933,.063)):
            cyl(x,y,z,r,.046,'brushed',14)
        cap='#DCE2DF'
        def arm(t):
            return (x,y+s*(1.657*t-.458),4.386+.749*t-.166*t*t)
        for j in range(12):beam(arm(j/12),arm((j+1)/12),.027,cap,8)
        beam(arm(0),(x,y,4.121),.018,cap,8)
        beam((x,y,4.279),arm(.859),.023,cap,8)
        beam(arm(.93),(x,y+s*1.512,5.065),.04,cap,10)
        sphere(x,y+s*1.418,5.024,.102,.301,.044,cap,16)
        sphere(x,y+s*1.434,4.995,.084,.259,.036,'frost',16)
        return
    cyl(x,y,3.988,.076,7.864,mat,12,.043)
    cyl(x,y,.897,.119,1.471,'brushed',12,.097)
    for z in (.346,.456,1.595,5.497,7.026):
        cyl(x,y,z,.113 if z<2 else .079,.069,'metal',10)
    def curve(v):
        return x,y+s*(1.865*v+.031),7.147+.993*v-.241*v*v
    for k in range(9):beam(curve(k/9),curve((k+1)/9),.037,mat,8)
    beam((x,y,7.711),curve(.821),.017,mat)
    box(x,y+s*1.935,7.913,.272,.707,.092,'metal')
    box(x,y+s*1.935,7.86,.214,.612,.031,'frost')
    # A few red pole panels appear along the southern verge. Their inscriptions
    # are below the source resolution and have deliberately been left blank.
    if i in (3,4,9):
        for a in (1,-1):
            for z in (5.127,6.435):
                beam((x,y,z),(x,y+a*.598,z),.022,'metal',8)
            box(x,y+a*.319,5.774,.035,.472,1.258,'lacquer')
            for z in (5.234,6.317):
                box(x+.027,y+a*.319,z,.016,.461,.019,'#CC7340')

def build():
    group('东门｜两侧红砖短墙和铁艺栏片','校园设施',{'依据':'校方东门近照两侧沿路砖柱与栏片。南侧分段保留支路开口。照片和路口位置存在差异，遮挡段、白球高度与柱距推估。'})
    for q in RAILS:panels(*q)
    group('东门｜侧路挑臂灯与红色挂板','校园设施',{'依据':'东门校方近照可见两侧低挑臂灯，后方高杆挂红板。高度、遮挡和远端间距估计。'})
    for i,q in enumerate(LAMPS):light(i,*q)
    flush()
