"""Shared ring walk, paving openings and reference levels in site metres.
The approved drawing identifies features in plan only. Planting, boardwalk
heights and finishes remain estimates. No external API access at build time.
"""
from math import cos,sin,pi
RIM=.82
SOIL=.097
NE_RIM=1.487
DECK=.172
WALK=.029

def plaza_polygons(data):
    g=data['garden']
    return {k:g[k] for k in ('东北角','北岸木台','东台横桥')}

def square(p,r=RIM):
    x,y=p
    return (round(x-r,4),round(y-r,4),round(x+r,4),round(y+r,4))

def steps(data):
    """Each strip travels in order of ascending elevation from the walk."""
    g=data['garden'];d=data['decks']
    # Near railings and benches the entire rise must fit inside the path.
    x,y,u,v=g['东北角']
    return (
        ('北台北口',(207.821,d['北台接引'][3]),-pi/2,5.68,.621),
        ('北台东口',(g['北岸木台'][0],6.34),0.,3.07,.741),
        ('北台侧口',(229.22,g['北岸木台'][3]),-pi/2,5.66,.72),
        ('东北角北口',(237.904,v),-pi/2,4.43,.82),
        ('东北角西口',(x,6.234),0.,2.977,.756),
        ('东台西口',(g['东台横桥'][0],-29.657),0.,4.834,.82),
        ('南台西口',(d['南平台'][0],-92.59),0.,2.95,.70),
        ('南台东口',(d['南平台'][2],-92.58),pi,2.95,.70),
        ('西台东口',(d['西平台'][2],-52.147),pi,4.551,.81),
        ('西台南口',(167.41,d['西平台'][1]),pi/2,2.624,.729))

def build(data,stage):
    from kit import group,slab,box,flush
    from east_amenities import rectangle,plank,bench,site,COL,SRC
    g=data['garden']
    for k,r in plaza_polygons(data).items():
        x,y,u,v=r
        pits=g['东北平台树池中心'] if k=='东北角' else []
        group(site(k+'面层'),COL,SRC)
        slab(rectangle(r),-.021,DECK,'clay' if stage=='white' else ('pondBoard' if k!='东北角' else 'courtPaver'),
            [rectangle(square(q,NE_RIM)) for q in pits])
        if stage=='white':continue
        group(site(k+'休息设施'),COL,SRC)
        if k=='东北角':
            for a,b in pits:
                slab(rectangle(square((a,b),NE_RIM)),0.,.434,'stoneCourse',
                    [rectangle(square((a,b),1.215))])
                plank(a,b,0.,2.43,2.43,.311,'dirt')
                for sg in (-1,1):
                    plank(a,b+sg*1.351,.434,2.974,.272,.078,'granite')
                    plank(a+sg*1.351,b,.434,.272,2.43,.078,'granite')
            for a in (239.54,245.52):bench(a,v-.76,DECK,0)
        elif k=='北岸木台':
            for a in (220.91,224.012):bench(a,v-.667,DECK,0)
    if stage=='white':return flush()
    group(site('平台踏步与防滑条'),COL,SRC)
    for name,(x,y),angle,width,length in steps(data):
        along=(cos(angle),sin(angle))
        def part(d,w,t,z,h,m):
            box(x-along[0]*d,y-along[1]*d,z,t,w,h,m,angle)
        rise=(DECK-WALK)/2
        part(length/2,width,length,WALK+rise/2,rise,'stoneCourse')
        for d in (length-.075,length-.117):
            part(d,width-.072,.025,WALK+rise+.002,.004,'brushed')
    group(site('环路树池与石材压顶'),COL,{**SRC,'处数':len(g['环路树池'])})
    for x,y in g['环路树池']:
        slab(rectangle(square((x,y))),-.02,.154,'stoneCourse',[rectangle(square((x,y),.646))])
        plank(x,y,-.002,1.292,1.292,SOIL+.002,'dirt')
        for s in (-1,1):
            plank(x,y+s*.733,.154,1.64,.174,.048,'granite')
            plank(x+s*.733,y,.154,.174,1.292,.048,'granite')
    flush()

def grove(data):
    from trees import tree,bush
    for i,(x,y) in enumerate(data['garden']['环路树池']):
        h=6.11+(2.359*i+.763)%2.832
        kind='gold' if i in (2,5,10,16,30) else 'green'
        obj=tree(x,y,h,kind,SOIL)
        obj.scale.x*=.816;obj.scale.y*=.794
        obj['依据']='批后总图环路方框中心，局部让开路缘。树种、冠幅、种植和标高估计。'
        for j in range(4):
            a=(j+.5)*pi/2
            bush(x+.503*cos(a),y+.503*sin(a),.223,.232+(i%5)*.021,SOIL,'green' if i%7 else 'red')
    for i,(x,y) in enumerate(data['garden']['东北平台树池中心']):
        obj=tree(x,y,7.79+(i*1.267)%1.71,'green',.311)
        obj['依据']='批后总图东北平台四处方形树池，树种和规格估计。'
        obj.scale.x*=.79;obj.scale.y*=.77
        for j in range(9):
            a=(j+.25)*2*pi/9
            bush(x+.86*cos(a),y+.86*sin(a),.39,.549,.311,'green')
