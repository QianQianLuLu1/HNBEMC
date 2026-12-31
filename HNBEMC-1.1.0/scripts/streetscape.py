"""Road edges, die-cast covers, small joint details and leaf fall."""
from kit import *
from random import Random
from trees import bush,tree
def avenue_y(x):
    return 63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
def leaf(x,y,z,a,r,col):
    def v(u,d,h):
        return (x+(u*cos(a)-d*sin(a))*r,y+(u*sin(a)+d*cos(a))*r,z+h*r)
    geo([v(-.52,0,0),v(-.12,-.23,.042),v(.23,-.159,.106),v(.62,.018,.022),
         v(.22,.193,.084),v(-.13,.17,.081),v(.094,0,.134)],
        [(i,(i+1)%6,6)for i in range(6)],col)
def build():
    rng=Random(991);u=rng.uniform
    group('西门｜校门两侧花池与道钉','校园设施')
    for side in (-1,1):
        px,yy,w,d,n=(-375,46,3.26,6,5) if side<0 else (-364.76,85.55,4.05,10.51,9)
        box(px,yy,.113,w,d,.269,'stoneCourse')
        box(px,yy,.28,w-.3,d-.3,.16,'soil')
        for j in range(n):
            for k in (-1,0,1):
                bush(px+k*.886,yy+(j-(n-1)/2)*1.16,.812,u(.463,.867),.31,'red' if k==-1 else 'flower' if j%3==2 else 'green')
    from gate_stations import BOLLARDS,WALK
    group('西门｜车道外侧警示短柱','校园设施',{'说明':'两列各五根，靠步行侧设置，数量和式样待核。'})
    for x,y in BOLLARDS:
        cyl(x,y,WALK+.046,.146,.092,'steel',16)
        cyl(x,y,WALK+.361,.083,.538,'brushed',16)
        cyl(x,y,WALK+.6755,.083,.091,'lacquer',16)
        cyl(x,y,WALK+.752,.083,.062,'brushed',16)
        cyl(x,y,WALK+.788,.084,.010,'steel',16)
    for i in range(24):
        x=-350.21+i*1.12
        for y in (53.64,73.33):
            if min(abs(x-w) for w in (-347,-340,-323.5))>3.85:
                height=u(.692,1.072)
                if y<70:bush(x,y,.666,height*.68,.07)
    group('秋季｜零星落叶、树池覆盖物','景观')
    for i in range(1991):
        x=u(-347,-173)
        if -280<x<-268:continue
        sign=rng.choice((-1,1));y=avenue_y(x)
        d=(4.49-min(4.26,abs(rng.gauss(.0,.712)))) if i%6 else u(4.97,8.79)
        leaf(x,y+d*sign,.057 if d<4.75 else .102,u(0,tau),u(.051,.134),
             rng.choice(['#9B762F','#8B652F','#908034','#664F34','#838132','#BD882D']))
    from forecourt import D
    for x,y in D['trees']:
        for i in range(29):
            a=u(0,tau);r=u(.34,1.38) if i<17 else u(1.94,3.69)
            leaf(x+r*cos(a),y+r*sin(a),.412 if i<17 else .086,u(0,tau),u(.055,.137),
                 rng.choice(['#C48B25','#D3A137','#D7B944','#AF803A']))
    for i in range(160):
        xx=u(-97.61,-62.04);yy=u(33,39.74)
        if yy<37.4:continue
        from site_sections import COURT_DATUM
        leaf(xx,yy,COURT_DATUM+.101,u(0,tau),u(.052,.134),rng.choice(['#876037','#9E7926','#BB7C2F']))
    flush()
