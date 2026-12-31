"""Side views of the teaching forecourts. Tie tree pits to the carrying kerb."""
from kit import *
from random import Random
from approach_plan import ACADEMICS,READOUT,BEDS,BOARDS,GLOBE_Z
def rim(x,y,w,d,b,z,cap):
    # Continuous rectangular wall with an open planting centre.
    v=[];fs=[]
    for t,h in ((0,b),(0,z),(.029,z+.026),(cap,z+.026),(cap,b)):
        v.extend((x+a*(w/2-t),y+c*(d/2-t),h) for a,c in ((-1,-1),(1,-1),(1,1),(-1,1)))
    for j in range(5):
        for k in range(4):
            a,b,c,d=j*4+k,j*4+(k+1)%4,(j+1)%5*4+(k+1)%4,(j+1)%5*4+k
            fs.append((a,b,c,d))
    geo(v,fs,'westPaver')
def plaque(ends):
    # Two small steel-framed information boards. No transcription is
    # supportable at this pixel size. Use the page divisions and colours.
    (x1,y1),(x2,y2)=ends
    x,y=(x1+x2)/2,(y1+y2)/2
    angle=atan2(y2-y1,x2-x1)
    half=dist(*ends)/2
    ca,sa=cos(angle),sin(angle)
    def p(u,v,z):return x+u*ca-v*sa,y+u*sa+v*ca,z
    def panel(u,v,z,w,d,h,m):box(*p(u,v,z),w,d,h,m,angle)
    for t in (-half,0,half):
        cyl(*p(t,0,.133),.085,.122,'brushed',14)
        cyl(*p(t,0,.895),.052,1.615,'brushed',12)
        sphere(*p(t,0,1.737),.075,.075,.072,'silver',10)
    for t in (-half/2,half/2):
        panel(t,0,1.121,half-.068,.083,1.081,'brushed')
        for v in (-1,1):
            panel(t,v*.046,1.121,half-.17,.013,.971,'#D6DBD9')
            panel(t,v*.054,1.498,half-.2,.009,.19,'#436B91' if t<0 else '#8F3A2B')
            for i in (-1,0,1):
                panel(t+i*(half-.19)/3,v*.055,1.232,(half-.34)/3,.012,.262,('#466F84','#8C9C83','#AD7662')[i+1])
                for j in range(8):
                    panel(t+i*(half-.19)/3,v*.056,1.021-j*.047,(half-.36)/(3 if j%4 else 5.31),.011,.015,'#656E71')
def cluster_lamp(x,y):
    # Three opaline globes and small collar bolts below the head.
    box(x,y,.095,.311,.305,.046,'steel')
    cyl(x,y,.26,.081,.294,'brushed',12,.053)
    cyl(x,y,1.95,.048,3.117,'brushed',16,.036)
    for s in (-1,1):
        beam((x,y,2.928),(x+.229*s,y,3.056),.023,'brushed')
        cyl(x+.229*s,y,3.099,.056,.121,'brushed',10)
        sphere(x+.229*s,y,3.248,.165,.165,.171,'frost',14)
    sphere(x,y,GLOBE_Z,.176,.176,.178,'frost',16)
    for z in (.422,3.415):cyl(x,y,z,.059,.048,'silver',12)
def build():
    from trees import tree,bush
    rng=Random(6241)
    group('一教｜行道树根圈、三球灯和双幅展板','校园设施',
          {'来源':'校方全景 49_f 与 49_b。近角树根回投与原有车道冲突，池缘退在车道外。展板内容用色块简化。'})
    for j,(x,y) in enumerate(ACADEMICS):
        rim(x,y,1.36,1.58,.072,.077,.055)
        box(x,y,.081,1.25,1.47,.018,'soil')
        for i in range(39):
            t=i*2.399;r=rng.uniform(.348,.57)
            from streetscape import leaf
            leaf(x+r*cos(t),y+r*sin(t),.091,t,rng.uniform(.058,.105),rng.choice(['#805538','#997539','#61431D']))
        if j==0:
            o=tree(x,y,14.39,'avenue',.09)
            o.scale.x*=1.036;o.scale.y*=1.16
        cluster_lamp(*READOUT[j])
    for ends in BOARDS:plaque(ends)
    group('博达楼｜石砌长树池和修剪下木','景观',{'依据':'全景 54_f、54_b。截面高度与树种推估。'})
    for x,y,w,d in BEDS:
        rim(x,y,w,d,.072,.27,.157)
        box(x,y,.151,w-.314,d-.314,.158,'soil')
        t=tree(x,y,10.875,'green',.231,sparse=True)
        t.scale.x*=1.17*.807;t.scale.y*=1.096*.851
        for i in range(round(w/.49)-1):
            for j in (-1.33,-.45,.45,1.33):
                a=x-w/2+.56+i*(w-1.12)/(round(w/.49)-2)
                b=y+.597*j
                if hypot(a-x,b-y)<.41:continue
                bush(a,b,.421,rng.uniform(.294,.435),.227)
    flush()
