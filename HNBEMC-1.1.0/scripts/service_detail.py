"""Side faces 51_f and 51_b of the service hall panorama.
Cabinet functions, canopy depth, entries behind the first bank and all
poster content are approximate. No text inferred from the small print.
"""
CASE_X=-286.44
CASE_Y=90.45
CASE_WIDTH=1.56
CASE_PITCH=1.961
CASE_DEPTH=.84
CASE_HEIGHT=1.81
BOARD_X=-315.12
BOARDS=[(84.522,87.04),(90.109,92.735)]
TREES=[(-309.846,81.737,6.394,'round'),(-286.539,78.472,10.824,'round')]
# Tree and board visible in both 54_b and 51_f. One single opening,
# avoiding the duplicated transverse display and bed on the walk.
AVENUE_HEIGHTS={(-295.39,69.84):11.26,(-302.87,70.21):10.76,(-311.50,70.34):11.34,
                (-310.46,76.96):12.16,(-295.37,76.83):10.98,(-302.95,77.17):12.75,
                (-278.71,77.30):13.23,(-302.,82.):10.34}
BODA_PIT=(-316.48,83.206)
BODA_BEDS=((-329.574,85.16),(-317.984,86.627),(-333.071,79.347))
FACADE_TREES=[(-310.105,92.245,5.411),(-306.105,93.11,5.678),(-302.784,92.618,4.239)]
def equipment():
    from kit import box,bar,cyl,addmat,group,flush,geo,quads
    from math import pi
    group('服务大厅｜浅色箱体、雨帽和基座','校园设施',
          {'依据':'全景 51_b，箱体裙部角点、深度和顶高。外形重建，远端数量与内部设备未核。'})
    addmat('cabinetPale','#BDC6B8',.454,.086)
    addmat('cabinetFlap','#9DA799',.525,.198)
    addmat('cabinetRib','#798474',.482,.358)
    w,d=CASE_WIDTH,CASE_DEPTH
    for i in range(3):
        x=CASE_X+i*CASE_PITCH+w/2;y=CASE_Y+d/2
        h=CASE_HEIGHT-.038*i
        from site_sections import SERVICE_GRADE
        box(x,y,(.102+SERVICE_GRADE)/2,w+.093,d+.074,.102-SERVICE_GRADE,'stone')
        box(x,y,.1385,w+.042,d+.043,.073,'cabinetFlap')
        box(x,y,(.175+h-.093)/2,w,d,h-.268,'cabinetPale')
        for s in (-1,1):
            box(x+s*(w/2-.053),y-d/2-.007,h*.514,.05,.036,h-.311,'cabinetRib')
            box(x+s*(w/2+.012),y,.514*h,.024,d-.045,h-.356,'cabinetFlap')
            for k in (-1,1):
                box(x+s*(w/2+.03),y+k*.338,h*.51,.012,.017,h-.32,'cabinetPale')
        for side in (-1,1):
            a=x+(w/4-.04)*side
            box(a,CASE_Y-.012,.514*h,w/2-.114,.03,h-.367,'cabinetFlap')
            for k in range(19):
                box(a-.29+k*.032,CASE_Y-.029,h*.536,.009,.006,h-.557,'cabinetPale')
            for k in range(4):
                box(a,CASE_Y-.033,h*.246-.039*k,w/2-.228,.021,.017,'cabinetRib',0)
            for z in (.559,h-.539):
                cyl(a+side*.309,CASE_Y-.041,z,.015,.112,'steel',8)
            a=x+side*.078
            box(a,CASE_Y-.046,h*.524,.041,.041,.238,'brushed')
            bar((a,CASE_Y-.074,h*.57),(a,CASE_Y-.104,h*.493),.021,.026,'metal')
        # Slight overhang and shallow fold. One continuous sloping cap.
        geo([(x+a*(w/2+.041),y+b*(d/2+.048),h+dz-(.021 if b<0 else 0))
             for dz in (-.083,0.) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],quads,'silver')
    flush()
def board():
    from kit import box,bar,cyl,face,group,flush,addmat,beam,sphere
    from math import sin,cos,pi
    group('服务大厅｜双橱窗和弧形雨棚','校园设施',
          {'依据':'全景 51_f 背面，按柱脚与雨罩改正。面板以不带文字的分栏表示。'})
    x=BOARD_X
    addmat('noticeBack','#84905A',.171,.465)
    for j,(a,b) in enumerate(BOARDS):
        y=(a+b)*.5;w=b-a
        for t in (a,b):
            box(x,t,.111,.236,.241,.078,'metal')
            cyl(x,t,1.231,.045,2.192,'brushed',12)
            cyl(x,t,.261,.076,.243,'steel',12)
            for k in (-1,1):
                beam((x,t,2.045),(x+k*.393,t,2.29),.021,'brushed',8)
        box(x,y,1.288,.113,w-.086,1.296,'brushed')
        box(x+.065,y,1.281,.017,w-.155,1.212,'noticeBack')
        for t in (.727,1.85):box(x+.084,y,t,.016,w-.133,.029,'steel')
        box(x-.069,y,1.273,.027,w-.191,1.166,'#9B3E2D' if j else '#7B2016')
        if j:
            for t in range(5):
                box(x-.093,y+(t-2)*.426,1.285,.014,.364,.913,'#DFDACC')
        else:
            # Red and muted gold on 54_b, without inferred printed copy.
            for dx,sz in ((-.36,.967),(.36,.882)):
                box(x-.091,y+dx,1.421,.017,sz*.71,.064,'#CB9F56')
                box(x-.091,y+dx,1.323,.017,sz*.48,.028,'#DFD2BE')
        for i in range(12):
            def p(k,u):
                r=(k-6)*.13
                return x+.803*sin(r),u,1.633+.804*cos(r)
            face([p(i,a-.203),p(i+1,a-.203),p(i+1,b+.203),p(i,b+.203)],'silver')
            for u in (a,b):bar(p(i,u),p(i+1,u),.041,.04,'brushed')
        for i in (0,12):bar(p(i,a-.203),p(i,b+.203),.034,.054,'brushed')
    flush()
def planting():
    from trees import tree
    from site_sections import SERVICE_GRADE
    for x,y,h in FACADE_TREES:
        t=tree(x,y,h,'green',SERVICE_GRADE)
        # The row is on the narrow side strip. Keep the canopies clear
        # of the return wall behind them.
        t.scale.x*=.741 if x==-306.105 else 1.152
        t.scale.y*=.392 if x==-306.105 else .522
        t.scale.z*=1.103 if x==-306.105 else 1.348
        t['来源']='服务大厅同站 51_f，墙根树干位置按图估计。'
