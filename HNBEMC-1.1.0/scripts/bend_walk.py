"""Physical strips of granite, edge flags, drain covers and covered seat pads."""
import numpy as np
from kit import group, flush
from stepped_shell import emit
from finishes import plain, course, reset, noise, ramp, times, bump
import bend_strip as plan

COL='弯道林荫与重檐亭'
LINES=('石板短边甲','石板短边乙','石板长边甲','石板长边乙')
PALE='northFlags'
DARK='northBands'
GRATE='northSlots'

def flags(name,a,b,joint,rough=.73):
    """Stone grain uses metric UV. Seams use four actual edge distances.
    On either triangle of a convex flag these are affine in world space.
    Thus the seams follow the curve without stretching a bitmap around it.
    """
    m,node,sh,link,g=reset(name,a,rough)
    m['按面米制']='地面'
    m['分缝依据']='四边形面角至四条预制边的平面垂距，单位米'
    m['灰缝宽_m']=joint
    channel=node('UVMap',-1450,420)
    channel.uv_map='米制展开'
    channel.label='石粒 · 1 UV = 1 m'
    coarse=noise(node,link,channel.outputs['UV'],-1240,445,1.42,4.2,.18)
    fine=noise(node,link,channel.outputs['UV'],-1240,95,218,2.55)
    base=ramp(node,link,coarse,-925,430,a,b,.188,.831)
    speck=ramp(node,link,fine,-912,78,.38,1.335,.31,.7)
    tone=times(node,link,-530,420,base,speck,.875)
    def attr(key,k):
        d=node('Attribute',-1460,-257-209*k)
        d.attribute_name=key
        return d.outputs['Fac']
    def math(op,u,v,x,y):
        n=node('Math',x,y);n.operation=op
        for a,i in [(u,0),(v,1)]:
            if isinstance(a,float):n.inputs[i].default_value=a
            else:link(a,n.inputs[i])
        return n.outputs[0]
    dx,dy,left,right=[attr(key,k)for k,key in enumerate(LINES)]
    # Five transverse slots per grate, kept short of the two solid sides.
    if name==GRATE:
        dist=math('ADD',dx,dy,-1166,-175)
        fraction=math('DIVIDE',dx,dist,-953,-175)
        clock=math('MULTIPLY',fraction,5.,-744,-175)
        phase=math('PINGPONG',clock,.5,-535,-175)
        end=math('MINIMUM',left,right,-941,-782)
        outer=math('LESS_THAN',end,.018,-740,-782)
        space=math('MAXIMUM',outer,phase,-322,-595)
        edge=ramp(node,link,space,-92,-573,.083,1.,.17,.224)
    else:
        a0=math('MINIMUM',dx,dy,-1174,-323)
        a1=math('MINIMUM',left,right,-1174,-750)
        d=math('MINIMUM',a0,a1,-926,-563)
        scaled=math('MULTIPLY',d,1./joint,-692,-565)
        edge=ramp(node,link,scaled,-449,-536,.136,1.,.32,.72)
    link(times(node,link,43,385,tone,edge),sh.inputs['Base Color'])
    link(ramp(node,link,fine,-495,76,rough-.14,min(.97,rough+.143)),sh.inputs['Roughness'])
    b=bump(node,link,sh,edge,.007 if name==GRATE else .0027,.56)
    grain=node('Bump',44,-28)
    grain.inputs['Distance'].default_value=.0018
    grain.inputs['Strength'].default_value=.35
    link(fine,grain.inputs['Height']);link(grain.outputs[0],b.inputs['Normal'])
    return m

def finish():
    from grove_surface import soil
    soil()
    plain('northBed','#493E31','#847261',1.329,151,.008,.87)
    plain('northKerb','#65615A','#A89F91',1.823,208,.0033,.725)
    course('trackBorder','#383B36','#655F59','#312F2D',1.091,.294,.007,False,.5)
    flags(PALE,'#79776D','#B2B0A7',.0058,.786)
    flags(DARK,'#393633','#615F5A',.0052,.745)
    flags(GRATE,'#41372B','#787163',.007,.792)

def panel_edges(ob):
    """Corner attributes, no changes to the mesh or metre UV channel."""
    me=ob.data
    ids={i for i,m in enumerate(me.materials)if m.name[4:] in (PALE,DARK,GRATE)}
    patches=[p for p in me.polygons if p.material_index in ids]
    assert all(p.loop_total==4 and p.normal.z>.99999 for p in patches)
    n=len(patches)
    last=np.array([p.loop_start for p in patches],dtype=np.int32)
    loops=last[:,None]+np.arange(4)
    coords=np.array([v.co.xy[:]for v in me.vertices])
    points=coords[np.array([p.vertices[:] for p in patches])]
    for key,start in zip(LINES,[0,2,1,3]):
        edge=points[:,(start+1)%4]-points[:,start]
        w=points-points[:,start,None,:]
        dist=(edge[:,0,None]*w[:,:,1]-edge[:,1,None]*w[:,:,0])/np.linalg.norm(edge,axis=1)[:,None]
        assert dist.min()>-1e-7 and (dist>.005).sum()==2*n
        d=me.attributes.new(key,'FLOAT','CORNER')
        values=np.zeros(len(me.loops),np.float32)
        values[loops]=dist
        d.data.foreach_set('value',values)
    me['按板定位数']=n
    me.update()

def ribbon(cx,cy,r,first,last,section,surfaces,caps,*,setback=False):
    """One manifold, including the underside and both section caps."""
    rows=[]
    for i in range(first,last+1):
        q=section(i)
        k=i
        if setback and i in (first,last):
            # Withdraw the trough from the edge of a wider seating pad.
            # Interpolate the same chord as the kerb at this junction.
            j=i+(1 if i==first else -1)
            other=section(j)
            t=.016
            def v(p):
                (d,z),(s,_) = q[p],other[p]
                a,b=plan.point(cx,cy,r,k,d),plan.point(cx,cy,r,j,s)
                return a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),z
            rows.append([v(p)for p in range(len(q))])
        else:
            rows.append([(*plan.point(cx,cy,r,i,d),z) for d,z in q])
    n=len(rows[0]);m=len(rows)-1
    assert len(surfaces)==n
    faces=[];mats=[]
    for j in range(m):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
            mats.append(surfaces[k])
    for p in caps:
        faces.extend((tuple(reversed(p)),tuple(n*m+k for k in p)))
        mats.extend([surfaces[0]]*2)
    emit(([v for row in rows for v in row],faces,mats))
    return [row[-2] for row in rows]

def hexagon():
    """One stepped, six-sided plinth under the garden pavilion."""
    rows=[(2.91,0.),(2.91,.158),(2.7,.158),(2.7,.309),(2.49,.309),(2.49,.4485)]
    xyz=[(x,y,z)for radius,z in rows for x,y in plan.pavilion_outline(radius)]
    faces=[];mats=[]
    for j,k in enumerate(('stoneCourse','stoneCourse','granite','granite','westPaver')):
        for i in range(6):
            a=j*6+i;b=j*6+(i+1)%6
            faces.append((a,b,b+6,a+6))
            mats.append(k)
    faces+=[tuple(range(5,-1,-1)),tuple(range(30,36))]
    mats+=['stoneCourse','westPaver']
    emit((xyz,faces,mats))

def benches(cx,cy,r):
    from math import cos,sin
    from stepped_shell import envelope
    from kit import slab
    group(plan.CHAIRS,COL,{'依据':'校方全景 50_l 和 50_r，石板和支脚尺寸估计。座面相对标高 0.5145 米。'})
    plain('benchGranite','#89857C','#C7C5BB',2.16,147,.0026,.64)
    # The base is a single darker stone strip. Its 34 mm underside has
    # no brick coursing. Follow the whole slab with continuous stone grain.
    plain('benchBase','#756F68','#B1AAA2',3.852,177,.0019,.718)
    half=[.5375,.5475,.562,.622,.6365,.6465,.759,.763,.793]
    uu=[-v for v in half[::-1]]+half
    dd=[3.886,3.903,3.943,3.954,4.273,4.325,4.343,4.361,4.381,4.398]
    zz=[.1085,.1635,.4415,.4755,.5145,.675,.9,.951]
    def material(u,d,z):
        side=abs(abs(u)-.592)
        if z<.1635:
            if side<.0545 and 3.943<d<4.361:return 'benchBase'
        elif z<.4415:
            if side<.0445 and 3.954<d<4.343:return 'benchGranite'
        elif z<.4755:
            if abs(u)<.763 and 3.903<d<4.381:return 'benchBase'
        elif z<.5145:return 'benchGranite'
        elif z<.90 and side<.030 and 4.325<d<4.381:return 'brushed'
        elif z>.675 and abs(u)<.759 and 4.273<d<4.325:return 'benchGranite'
    for a in plan.SEATS:
        def seat(u,d,z):
            d+=r+max(z-.5145,0)*.256
            return cx+d*cos(a)-u*sin(a),cy+d*sin(a)+u*cos(a),z
        emit(envelope((uu,dd,zz),material,seat,reverse=True))
    group(plan.STEPS,COL,{'依据':'50_l 和 50_f 局部可见。石板沿路肩收口，数量、宽度和曲折处均按模型推排。'})
    for shape,base in plan.steps():slab(shape,base,.0805,'stepTops')
    flush()

def build(cx,cy,r):
    finish()
    group(plan.FOUNDATION,COL,{'范围':'承托弯道石铺、座凳平台和题词碑，林下微地形与高程估计。'})
    ribbon(cx,cy,r,0,plan.N,plan.base,['groveSoil']*5,
           [(0,1,2),(0,2,3),(0,3,4)])
    flush()
    group(plan.WALK,COL,{'依据':'校方旧全景 50_l 和 50_r，按近处浅色石铺的两侧边线推排。遮挡区只接至座凳和碑前。未实测。'})
    caps=[(0,k,k+1)for k in range(1,7)]+[(0,7,10),(10,7,8),(10,8,9)]
    rim='northKerb'
    profile=[rim,'northBed',DARK,PALE,PALE,PALE,DARK,rim,rim,rim,'northBed']
    outer=ribbon(cx,cy,r,0,plan.N,plan.course,profile,caps)
    panel_edges(flush())
    group(plan.EDGE,COL,{'依据':'石凳下留独立台座，按照片估计沟盖和横向排水孔。题词碑前改用过沟石板。'})
    for a,b in plan.BAYS:
        n=len(plan.apron(a))
        ribbon(cx,cy,r,a,b,plan.apron,[rim]+[PALE]*(n-3)+[rim,'northBed'],
               [(0,k,k+1) for k in range(1,n-1)])
    for a,b in plan.runs(cx,cy,r):
        ribbon(cx,cy,r,a,b,plan.drain,[rim,rim,rim,GRATE,rim,rim,rim,'northBed'],
               [(0,1,2),(0,2,3),(0,3,4),(0,4,7),(7,4,5),(7,5,6)],setback=True)
    panel_edges(flush())
    return outer
