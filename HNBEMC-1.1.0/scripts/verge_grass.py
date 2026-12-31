"""Understorey immediately around scene 43, clipped to the actual lawn edge."""
from kit import *
from random import Random
def planted():
    import lawn_grade
    from forecourt import inside
    from trees import bush,tree
    from finishes import plain
    level=lawn_grade.surface()
    group('时新楼候选｜坡面草叶、疏丛和树下地被','景观',
          {'依据':'43_f、43_r 草坪与林带，按可见树带补植，种类及背面分布推估'})
    rng=Random(5841);u=rng.uniform
    # A broken backdrop across the drive, including openings to the slope.
    woods=[(96.25,155.35,10.4),(96.,163.,12.6),(95.78,170.8,13.2),
      (95.,177.,10.9),(96.12,184.93,11.6),(96.17,192.22,14.7),
      (107.68,193.4,11.3),(110.35,198.9,12.8),(114.69,195.64,12.3),
      (112.91,190.84,10.72),(89.18,168.77,13.84),(88.45,179.3,14.35)]
    for j,(x,y,h) in enumerate(woods):
        o=tree(x,y,h,'avenue' if j%3==0 else 'green')
        o.scale.x*=1.13;o.scale.y*=1.2
        for i in range(3):
            t=i*2.4+j
            bush(x+.78*cos(t),y+.91*sin(t),u(.88,1.65),u(.68,1.14),0,'green')
    for x,y,r,h in [(108.61,182.71,.81,.31),(109.87,183.28,1.,.28),(107.47,184.51,.58,.38),
                    (113.73,191.15,.86,.54),(110.19,165.2,.71,.43),(109.145,164.75,.53,.24)]:
        bush(x,y,r,h)
    plain('grassWeft','#354413','#ADC342',1.38,35,.008,.865)
    v=[];fs=[]
    for patch in lawn_grade.read()['grass']:
        ring=patch['points'];holes=patch['holes']
        x,y=map(min,zip(*ring));a,b=map(max,zip(*ring))
        for i in range(round((a-x)*(b-y)*91)):
            xx=u(x,a);yy=u(y,b)
            if not inside(xx,yy,ring) or any(inside(xx,yy,r)for r in holes):continue
            # Softer than an unbroken lawn. The blade coverage follows height
            # and the yellowed patches. Edge strokes lean towards the bed.
            strength=.55+.15*sin(xx*1.92+sin(yy*1.64))+.125*cos(.87*yy-.45*xx)+.087*sin(6.28*xx-3.09*yy)
            if rng.random()>strength+.066:continue
            z=level(xx,yy)
            t=u(0,tau)
            for j in range(3):
                phi=t+2.39*j
                run=u(.024,.081)*strength;h=u(.049,.179)*strength
                dx,dy=cos(phi),sin(phi)
                r=u(.003,.011);k=len(v)
                v.extend([(xx-dy*r,yy+dx*r,z-.004),(xx+dy*r,yy-dx*r,z-.004),
                          (xx+dx*run,yy+dy*run,z+h)])
                fs.append((k,k+1,k+2))
    geo(v,fs,'grassWeft')
    flush()
