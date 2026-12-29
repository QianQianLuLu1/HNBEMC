"""Road edges, die-cast covers, small joint details and leaf fall."""
from kit import *
from random import Random
from trees import bush,tree
def avenue_y(x):
    return 63.95-.012*(x+357) if x<-273 else 62.948+.01166*(x+273)
def manhole(x,y,z):
    cyl(x,y,z+.002,.349,.012,'dark',28)
    cyl(x,y,z+.01,.326,.014,'metal',32)
    cyl(x,y,z+.019,.298,.008,'steel',32)
    for i in range(-4,5):
        for j in range(-4,5):
            if i*i+j*j>21 or i*i+j*j<3:continue
            box(x+i*.058,y+j*.058,z+.025,.032,.015,.008,'metal',.78)
    for i in range(6):
        a=tau*i/6
        cyl(x+.31*cos(a),y+.31*sin(a),z+.019,.012,.011,'dark',6)
    cyl(x,y,z+.026,.084,.01,'metal')
    cyl(x,y,z+.032,.061,.009,'steel')

def leaf(x,y,z,a,r,col):
    def v(u,d,h):
        return (x+(u*cos(a)-d*sin(a))*r,y+(u*sin(a)+d*cos(a))*r,z+h*r)
    geo([v(-.52,0,0),v(-.12,-.23,.042),v(.23,-.159,.106),v(.62,.018,.022),
         v(.22,.193,.084),v(-.13,.17,.081),v(.094,0,.134)],
        [(i,(i+1)%6,6)for i in range(6)],col)
def build():
    rng=Random(991);u=rng.uniform
    group('修业大道｜停车位、警示端点和井盖','道路细节')
    for xx,n in [(-336,9),(-269.992,14)]:
        for i in range(n):
            x=xx+6.16*i
            if -282<x<-270.1:continue
            yy=avenue_y(x)
            box(x,yy-3.382,.055,.086,2.118,.006,'streetPaint')
            for side in (-1,1):
                box(x+side*.223,yy-4.44,.055,.439,.078,.008,'roadline')
            cyl(x,yy-4.56,.077,.053,.062,'steel',8)
            cyl(x,yy-4.56,.111,.041,.014,'#D49C37',8)
    # Two small straight arrows visible just beyond the nearest parking bay.
    for sign,x,dy in [(1,-252.23,-1.303),(-1,-254.25,2.121)]:
        def paint(u,v):
            a=x-sign*u
            return a,avenue_y(a)+dy+v,.056
        face([paint(0,0),paint(1.223,-.351),paint(1.223,.351)][::-sign],'streetPaint')
        face([paint(1.223,-.093),paint(3.428,-.093),paint(3.428,.093),paint(1.223,.093)][::-sign],'streetPaint')
    for x in (-311.8,-274,-253.3,-216.34,-184.71):
        manhole(x,avenue_y(x)+1.71,.043)
    for x,y,z in ((-354,64.94,.043),(-338,85.86,.031),(-205.33,75.56,.032),
                  (-37.42,22.54,.043),(238.51,39,.079),(254.28,81,.079),(170.96,37.59,.079),
                  (155.54,82.72,.079),(308.72,48.35,.08)):
        manhole(x,y,z)
    for x in range(-341,-170,9):
        if abs(x+273)<5:continue
        y=avenue_y(x)
        for s in (-1,1):
            yy=y+s*4.55
            box(x,yy,.048,.773,.291,.008,'dark')
            box(x,yy,.056,.724,.248,.009,'metal')
            for d in range(-5,6):
                box(x+d*.061,yy,.065,.029,.212,.013,'dark')
    group('西门｜校门两侧花池与道钉','校园设施')
    for side in (-1,1):
        px,yy,w,d,n=(-375,46,3.26,6,5) if side<0 else (-364.76,85.55,4.05,10.51,9)
        box(px,yy,.113,w,d,.269,'stoneCourse')
        box(px,yy,.28,w-.3,d-.3,.16,'soil')
        for j in range(n):
            for k in (-1,0,1):
                bush(px+k*.886,yy+(j-(n-1)/2)*1.16,.812,u(.463,.867),.31,'red' if k==-1 else 'flower' if j%3==2 else 'green')
        for i in range(5):
            x=-369.1+i*1.61;y=64+side*6.62
            cyl(x,y,.442,.083,.754,'brushed')
            cyl(x,y,.107,.146,.125,'steel')
            cyl(x,y,.717,.086,.091,'lacquer')
    for i in range(24):
        x=-350.21+i*1.12
        for y in (53.64,73.33):
            if min(abs(x-w) for w in (-347,-340,-323.5))>3.85:bush(x,y,.728,u(.692,1.072),.07)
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
            a=u(0,tau);r=u(.34,1.207) if i<17 else u(1.539,3.69)
            leaf(x+r*cos(a),y+r*sin(a),.412 if i<17 else .086,u(0,tau),u(.055,.137),
                 rng.choice(['#C48B25','#D3A137','#D7B944','#AF803A']))
    for i in range(160):
        xx=u(-97.61,-62.04);yy=u(33,39.74)
        if yy<37.4:continue
        from site_sections import COURT_DATUM
        leaf(xx,yy,COURT_DATUM+.101,u(0,tau),u(.052,.134),rng.choice(['#876037','#9E7926','#BB7C2F']))
    flush()
