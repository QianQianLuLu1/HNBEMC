"""Visible silhouettes on both fronts of the library. Independent of the
fixed 820-point series. Roof depth is constrained to the capping beam."""
# column centre on the header, upper extent, width, length, tilt, source pixel
WEST=[(91.38,31.58,.54,1.08,.032,164,201),(90.53,32.11,.468,1.901,.098,183,191),
      (89.59,31.24,.381,1.32,.026,200,207),(86.39,30.68,.169,.486,0,264,217),
      (85.29,31.42,.138,1.158,.063,288,203),(82.27,30.97,.396,.873,-.064,349,211),
      (81.45,31.18,.39,.78,.07,366,207),(40.49,30.90,.189,.71,-.11,1220,206),
      (39.12,31.42,.54,1.573,-.097,1248,196),(33.77,31.64,.201,1.527,.114,1361,191),
      (32.28,31.57,.13,1.31,-.018,1393,192),(31.846,31.46,.146,1.137,.026,1408,194)]
EAST=[(87.475,31.16,.426,.868,.052,1220,525),(89.57,31.26,.244,.983,-.111,1240,524),
      (91.136,32.09,.384,1.662,.048,1255,516)]
def roof():
    from kit import group,flush,box,bar,beam,cyl,sphere,addmat,geo,quads
    from math import sin,cos
    addmat('mastCase','#D2CEC3',.41,.131)
    addmat('mastLead','#4C4F4E',.53,.255)
    for side,x,base,items in (('西',68.86,29.478,WEST),('东',118.974,29.972,EAST)):
        group('图书馆｜'+side+'檐设备、支座和线槽','重点建筑',
            {'来源':'校方两侧参考正片。按檐口平面和附件顶端像素复原外形，功能和后部走线为推估。',
             '标高基准_m':base})
        sign=-1 if side=='西' else 1
        for i,(y,z,w,h,t,u,v) in enumerate(items):
            pole=x-.153*sign
            a=y-.452*h*sin(t)
            box(pole,a,base+.055,.288,.331,.11,'steel')
            for d in (-.119,.119):
                for k in (-1,1):cyl(pole+.092*k,a+d,base+.122,.016,.024,'silver',6)
            cyl(pole,a,(base+.11+z-.179)/2,.046,z-base-.289,'brushed',12)
            cyl(pole,a,z-.167,.05,.024,'steel',12)
            # Offset struts hold the thin case off the mounting pole.
            def mid(d):return (x+.044*sign,y-sin(t)*d,z-d*cos(t))
            p,q=mid(h),mid(0.)
            # Tilt about the cross-section's X axis. A generic vertical
            # bar swaps its axes at the pole, changing the apparent width.
            geo([(xx+u*.0835,yy+v*w*.5*cos(t),zz-v*w*.5*sin(t))
                 for xx,yy,zz in (p,q) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],
                 quads,'mastCase')
            for j in (.186,.768):
                b=mid(j*h)
                bar((pole,a,b[2]),(x,b[1],b[2]),.063,.069,'brushed')
                cyl(pole,a,b[2],.064,.082,'metal',12)
            path=[(x,p[1],p[2]+.021),(x-.04*sign,p[1],p[2]-.087),
                  (pole,a,base+.233),(pole-.107*sign,a,base+.081)]
            for aa,bb in zip(path,path[1:]):beam(aa,bb,.016,'mastLead',7)
        if side=='西':
            for yy in (62.084,48.94):
                box(x,yy,base+.056,.25,.25,.112,'metal')
                h=31.061 if yy>60 else 31.128
                cyl(x,yy,(h+base+.109)/2,.036,h-base-.109,'brushed',10)
                if yy>60:
                    cyl(x,yy,h-.166,.081,.382,'silver',12)
                    sphere(x,yy,h+.046,.083,.083,.093,'mastCase',10)
                else:
                    beam((x,yy,h),(x-.138,yy-.477,h+.074),.031,'metal',10)
                    cyl(x-.138,yy-.477,h+.014,.142,.094,'steel',12,.077)
                    sphere(x-.138,yy-.477,h-.058,.11,.11,.072,'frost',10)
        for a,b in ([(31.803,40.944),(81.01,91.663)] if side=='西' else [(87.143,91.421)]):
            box(x-.302*sign,(a+b)/2,base+.041,.089,b-a,.082,'brushed')
            for j in range(int(b-a)):box(x-.302*sign,a+j+.263,base+.086,.111,.036,.012,'metal')
        flush()
