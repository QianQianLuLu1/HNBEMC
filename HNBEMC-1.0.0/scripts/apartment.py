"""East residence. The two photographs constrain a likely red tower only.
No readable building number is visible. Keep the entire candidate in the
existing osm_id -10 group and retain the ability to move it as a unit.
"""
from kit import *
from random import Random
from finishes import course,plain
from campus_arch import balcony

R='eastResidenceRed'
T='eastResidenceWhite'
P='eastResidenceBase'
S='#395362'

def balconies(f,H,n,north,rng):
    L=f.L;step=H/n
    block=f.block
    tower=7.155
    gap=(L-tower-1.47)/12
    m=L*.5
    # Two wings with six room bays on either side of the central service core.
    for s in (-1,1):
        mid=m+s*(tower*.5+3*gap)
        for j in range(n):
            z=step*j
            tone=T if j==n-1 else R
            block(mid,.514,z+.079,6*gap+.279,1.465,.212,'paleWall')
            if j:
                block(mid,1.12,z+.474,6*gap+.08,.148,.826,tone)
                block(mid,1.128,z+.898,6*gap+.188,.18,.057,'creamParapet')
                block(mid,1.109,z+1.184,6*gap+.073,.061,.063,'silver')
            for k in range(6):
                u=m+s*(tower*.5+(k+.5)*gap)
                block(u-gap*.474*s,.622,z+step*.5,.131,1.247,step,tone)
                f.pane(u-.473*s,.041,z+1.444,1.357,2.32,2,S,rng.choice(('glass','glass3','glass2')))
                f.pane(u+.903*s,.041,z+1.779,1.215,1.55,2,S,'glass2')
                balcony(f,u,j,z+step*.5,step,gap,rng)
                block(u+1.422*s,.39,z+step-.538,.038,.816,.04,'steel')
                if j:
                    block(u+.976*s,1.126,z+1.038,.026,.035,.264,'brushed')
                    block(u-.832*s,1.126,z+1.038,.026,.035,.264,'brushed')
                if j and (k%2 or j%3):
                    f.condenser(u-.892*s,z+2.743)
                if j and rng.random()<.274:
                    block(u+rng.uniform(-.83,.83),1.223,z+.94,.679,.024,.493,
                        rng.choice(('#C8DBDD','#637698','#9E674F','#F4EDD5','#2C414F')))
        block(mid,1.18,H+.102,6*gap+.743,2.824,.29,'creamParapet')
        block(mid,1.292,H+.539,6*gap+.556,2.638,.606,S)
        block(mid,1.312,H+.981,6*gap+.855,2.749,.278,T)
        block(mid,1.467,H+1.135,6*gap+.899,2.783,.061,'brushed')
        block(mid+s*3.017*gap,.633,H*.5,.481,1.37,H,R)
        block(mid+s*3.017*gap,.633,H-step*.49,.5,1.388,step*1.023,T)
        for k in (1,3,5):
            u=m+s*(tower*.5+gap*k)
            cyl(*f.pos(u+.09,1.22,H*.5),.045,H,'rainPipe',8)
    # Central red pier with a pale top, narrow stair windows and rooftop fan room.
    outward=1.69 if north else 1.338
    edge=outward-.039
    block(m,outward/2-.039,H*.5,tower,outward,H,R)
    block(m,outward/2-.027,H-.381,tower+.025,outward+.026,6.835,T)
    block(m,outward/2,H+3.136,tower+.354,outward+.241,.261,'creamParapet')
    block(m,outward/2,H+3.294,tower+.394,outward+.329,.071,'brushed')
    block(m,-1.856,H+1.56,tower,3.866,3.072,T)
    block(m,-1.877,H+3.145,tower+.29,3.924,.229,'terrace')
    block(m,-1.643,H+3.816,4.856,2.777,1.196,T)
    block(m,-1.646,H+4.46,5.024,3.017,.123,'creamParapet')
    for i in range(9):
        block(m,-.217,H+3.381+i*.103,2.934,.067,.063,S)
    for j in range(1,n+1):
        z=(j-.181)*step
        if north and j==1:continue
        f.pane(m,edge,z,1.481,1.365,2,S,'glass2')
        block(m,edge+.047,z-.751,1.678,.254,.097,'paleWall')
    if north:
        block(m,edge+.121,1.624,5.888,.312,3.118,P)
        f.pane(m,edge+.269,1.535,4.924,2.834,6,'brushed','glass3')
        for u in (m-2.728,m+2.728):
            block(u,edge+1.751,1.806,.253,.289,3.354,P)
        block(m,edge+.958,3.463,6.528,2.38,.399,S)
        block(m,edge+.969,3.718,6.59,2.41,.119,T)
        block(m,edge+1.341,.142,6.168,2.951,.202,'stoneCourse')
        block(m,edge+2.991,.093,6.353,.393,.091,'stoneCourse')

def gable(f,H,n,east):
    L=f.L;b=f.block;step=H/n
    # The north end of the east wall is blind in the entrance photograph.
    b(L*.5,.042,H-step*.523,L+.207,.135,step*1.114,T)
    b(L*.5,.287,H+.083,L+3.523,.843,.305,'creamParapet')
    b(L*.5,.297,H+.525,L+3.638,.813,.591,S)
    b(L*.5,.272,H+.966,L+3.727,.903,.287,T)
    b(L*.5,.243,H+1.145,L+3.793,.951,.066,'silver')
    for s in (-1,1):
        u=L/2+s*(L*.5-.165)
        b(u,.246,H*.5,.478,.663,H,R)
        b(u,.222,H-step*.439,.516,.691,step*1.138,T)
    u=L*(.557 if east else .397)
    b(u,.053,H*.5,4.081,.206,H,'#863936')
    b(u,.069,H-step*.479,4.111,.23,step*1.056,T)
    for i in range(n):
        z=i*step
        f.pane(u,.195,z+1.819,1.264,1.562,2,S,'glass')
        if east:
            b(u-4.378,.057,z+step-.031,6.069,.385,.213,'creamParapet')
            f.pane(u-4.115,.101,z+1.81,2.143,1.62,3,S,'glass2')
            f.condenser(u-6.087,z+1.382)
        else:
            b(u,.198,z+.974,1.538,.315,.099,'cream')
    for v in (u-1.893,u+1.893):
        cyl(*f.pos(v,.196,H*.5),.064,H,'rainPipe',9)

def build(rec):
    from buildings import Wall
    pts=rec['points']
    H=rec['height'];n=rec['floors']
    rng=Random(971)
    addmat('inlay','#655D55',.59)
    course(R,'#9D3530','#AB4540','#8B3431',.231,.075,.005,True,.5)
    course(T,'#DFDFD2','#EEEBDE','#C0C0B9',.241,.081,.004)
    plain(P,'#403A39','#676767',3.331,41,.005,.546)
    B.props.update({'参考照片':'gate_east.jpg、lake.jpg。楼号不可辨认，作为外观和方位参考。',
        '估计标准层开间':'按 237 间及十层估计两翼各六开间。入口、后立面、设备等为推测。'})
    slab(pts,-.14,H-.06,R)
    slab(pts,H-.06,H+.05,'terrace')
    for p,q in zip(pts,pts[1:]+pts[:1]):
        f=Wall(p,q)
        f.band(.456,.203,.798,P)
        if f.L>38:balconies(f,H,n,f.c<0,rng)
        else:gable(f,H,n,f.s>0)
        f.band(H+.402,.194,.812,T)
    g=Wall(pts[0],pts[1])
    for i in range(1,18):
        g.block(i*g.L/18,-10.385,H+.058,.035,20.45,.017,'inlay')
    for j in range(1,7):
        g.block(g.L/2,-j*2.962,H+.061,g.L-.376,.035,.014,'inlay')
    for s in (-1,1):
        for k in range(2):
            u=g.L*.5+s*(18.869+k*2.742)
            g.block(u,-10.185,H+1.232,2.379,3.932,2.351,T)
            g.block(u,-10.185,H+2.445,2.604,4.162,.204,'creamParapet')
            for j in range(11):
                g.block(u,-8.21,H+.818+.098*j,1.845,.051,.056,S)
    for v in (-.49,-20.294):
        for k in range(8):
            u=(k+.5)*g.L/8
            cyl(*g.pos(u,v,H+.263),.057,.42,'brushed',10)
        g.block(g.L/2,v,H+.492,g.L,.042,.046,'brushed')
