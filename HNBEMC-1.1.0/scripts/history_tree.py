"""The low fork in the near left of the motto photograph.

Centre lines are in local metres. Branches sweep forward of the drip line,
with the first fork rising back to the west. Only the visible trunk silhouette
constrains them. The crown and root spread are estimates.
"""
from math import sin,cos,tau
from mathutils import Vector as V
from trees import _Plant,_tone,_az,SPIRAL,Z

def forked():
    tree=_Plant(138613,'avenue')
    u=tree.u
    grain=[]
    def limb(nodes,sides):
        start=len(tree.points)
        path=[V(t[:3])for t in nodes]
        distance=0.
        tree.wood(path,[n[3]for n in nodes],sides)
        for j,p in enumerate(path):
            if j:distance+=(p-path[j-1]).length
            for k in range(sides):
                i=start+j*sides+k
                a=k*tau/sides
                peak=.041*cos(7*a+.192*j)+.055*sin(5*a-.112*j)+.021*cos(12*a+.16*j)
                tree.points[i]+=(tree.points[i]-p)*peak
                # Continuous around each fork, with the transverse
                # coordinate following the transported section, not world Z.
                grain.append((.386*cos(a),.386*sin(a),distance*.169))
        return path
    # Main leader comes out towards the viewer at the top of the stone.
    trunk=limb([(0,0,-.082,.529),(0.,0.,.053,.513),(.006,.002,.145,.49),
                (.032,.014,.36,.443),(.069,.017,.61,.408),(.099,.015,.919,.402),
                (.148,-.008,1.418,.42),(.229,-.081,1.94,.419),(.251,-.111,2.33,.468),
                (.299,-.204,2.612,.482),(.492,-.412,2.923,.448),(.696,-.69,3.198,.438),
                (1.166,-.977,3.584,.393),(1.485,-1.162,3.934,.365),
                (1.712,-1.264,4.266,.361),(1.87,-1.334,4.627,.354),
                (1.922,-1.388,4.966,.367),(1.935,-1.415,5.316,.354),
                (1.969,-1.449,5.802,.317),(2.035,-1.47,6.861,.262),
                (1.877,-1.628,7.955,.185),(2.258,-1.823,9.61,.116),
                (2.005,-2.165,11.143,.054),(2.266,-2.488,12.175,.027)],40)
    west=limb([(.216,-.086,2.032,.313),(.163,-.09,2.422,.343),
               (.041,-.021,2.762,.321),(-.04,-.016,3.28,.303),
               (-.244,-.051,3.76,.301),(-.284,-.077,4.17,.287),
               (-.247,.02,4.62,.267),(-.343,.09,5.027,.225),
               (-.382,.167,5.423,.21),(-.481,.213,6.234,.182),
               (-.888,.142,7.48,.148),(-1.166,.174,8.651,.121),
               (-1.105,.026,10.098,.068),(-1.335,.455,11.66,.023)],32)
    for j in range(8):
        a=j*tau/8+u(-.196,.196)
        d=_az(a);v=_az(a+tau/4)
        # The stone edging checks the roots on the eastern side.
        r=.724 if d.x>.32 else u(.913,1.235)
        root=[(.23,.623,.116),(.366,.356,.158),(.462,.221,.126),(.581,.106,.09),
              (.74,.044,.053),(.891,.006,.044),(1.,-.052,.023)]
        tree.wood([d*(.34*(1-k)+r*k)+v*k*u(-.076,.076)+Z*h for k,h,_ in root],
                  [t for _,_,t in root],10)
    tree.canopy=True
    tips=[trunk[19:],west[9:]]
    for i,(root,phi) in enumerate(((trunk[18],-.07),(west[8],1.615),(west[6],3.736))):
        ray=_az(phi)
        top=root+ray*u(2.494,3.546)+Z*u(4.325,5.654)
        path=[root.lerp(top,t)+sin(t*tau/2)*(.726*ray+u(-.307,.322)*_az(phi+tau/4))
              for t in (0,.182,.43,.744,1)]
        tree.wood(path,(.168,.161,.097,.061,.028),9)
        tips.append(path)
    for i,points in enumerate(tips):
        for j,p in enumerate(points):
            a=i*1.26+j*SPIRAL+u(-.265,.217)
            q=p+_az(a)*u(1.376,2.502)+Z*u(.511,1.717)
            bend=tree.branch(p,q,.074,.022,6)
            for k in range(6):
                b=a+k*SPIRAL
                start=bend.lerp(q,k*.2)
                tip=start+_az(b)*u(.44,1.426)+Z*u(.387,1.101)
                mid=tree.branch(start,tip,.031,.009)
                for e in range(4):
                    theta=b+e*SPIRAL
                    pivot=mid.lerp(tip,e/3)
                    end=pivot+_az(theta)*u(.376,.772)+Z*u(.093,.497)
                    tree.wood((pivot,end),(.013,.004),3)
                    for l in range(12):
                        ang=theta+l*SPIRAL+u(-.33,.33)
                        loc=pivot.lerp(end,.12+.08*l)
                        color=_tone('avenue',u(-.18,.48)+.077*(loc.z-6.))
                        f=u(.123,.229)
                        tree.leaf(loc,(_az(ang)+Z*u(-.562,.787))*f,
                                  (_az(ang+tau/4)+Z*u(-.349,.382))*.315*f,color)
    # Match the shared plant units so the bark uses the same frequency.
    height=max(p.z for p in tree.points)
    from array import array
    for p in tree.points[len(grain):]:grain.append((p.x,p.y,p.z*.185))
    for p in tree.points:p.x/=height;p.y/=height
    mesh=tree.mesh('BOT_题词碑｜低分干老樟',False)
    field=mesh.attributes.new('干纹','FLOAT_VECTOR','POINT')
    field.data.foreach_set('vector',array('f',(q for p in grain for q in p)))
    mesh.materials[0]=bark()
    return mesh,height

def bark():
    from finishes import reset,noise,ramp,times,bump
    mat,node,sh,link,g=reset('historyBark','#62574E',.868)
    attr=node('Attribute',-1580,720)
    attr.attribute_name='干纹'
    p=attr.outputs['Vector']
    ridges=noise(node,link,p,-1235,777,13.71,5.35,.536)
    cells=node('TexVoronoi',-1226,417)
    cells.feature='DISTANCE_TO_EDGE'
    link(p,cells.inputs['Vector'])
    cells.inputs['Scale'].default_value=14.72
    value=ramp(node,link,cells.outputs['Distance'],-927,449,.183,1.,.006,.106)
    a=ramp(node,link,ridges,-888,807,'#3E352F','#90877F',.298,.67)
    pitted=times(node,link,-516,617,a,value,.628)
    flecks=noise(node,link,g.outputs['Position'],-1245,-162,86.,4.28,.175)
    colour=ramp(node,link,flecks,-818,-133,.56,1.27)
    layer=times(node,link,-254,381,pitted,colour,.884)
    moss=noise(node,link,g.outputs['Position'],-1298,-572,4.73,5.41,.428)
    film=ramp(node,link,moss,-913,-534,.0,.448,.576,.667)
    tint=node('MixRGB',136,339)
    tint.inputs[2].default_value=(.095,.112,.062,1.)
    link(film,tint.inputs[0]);link(layer,tint.inputs[1]);link(tint.outputs[0],sh.inputs['Base Color'])
    large=times(node,link,-357,-165,ridges,value,.586)
    grain=times(node,link,-74,-221,large,colour,.491)
    bump(node,link,sh,grain,.027,.741)
    return mat

def adapt(ob):
    mesh,h=forked()
    ob.data=mesh
    ob.scale=(h,)*3
    ob.rotation_euler=(0.,0.,0.)
    ob['枝干依据']='motto.jpg 左侧近树。树干向南弯出挑檐前方，分叉参考影像。树径、冠幅、位置待核。'
