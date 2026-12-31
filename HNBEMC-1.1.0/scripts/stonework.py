"""Stone reliefs and public art in front of Lida, based on lida.jpg."""
from kit import *
from random import Random
from mathutils.noise import noise as noise3
from finishes import reset,noise,ramp,times,bump
from forecourt import brush

def rock_surface():
    m,n,sh,link,g=reset('scholarStone','#CDA577',.813)
    v=g.outputs['Position']
    c=noise(n,link,v,-1284,422,1.879,5.68,1.613)
    f=noise(n,link,v,-1298,55,18.37,3.59,1.11)
    gran=noise(n,link,v,-1298,-286,153.4,2.41)
    color=ramp(n,link,c,-957,447,'#88604B','#DBBDA1',.285,.68)
    q=n('ValToRGB',-914,143)
    a,b=q.color_ramp.elements
    a.position=.229;a.color=(.57,.451,.339,1)
    b.position=.72;b.color=(1.32,1.29,1.26,1)
    for h,col in [(.411,(.88,.81,.73,1)),(.461,(1.76,1.85,2.0,1)),(.505,(1.11,1.16,1.33,1)),(.57,(.88,.825,.77,1))]:
        q.color_ramp.elements.new(h).color=col
    link(c,q.inputs[0])
    light=ramp(n,link,f,-926,-172,.478,1.493,.309,.67)
    med=times(n,link,-515,296,color,q.outputs[0],.89)
    link(times(n,link,-217,157,med,light,.78),sh.inputs['Base Color'])
    b=bump(n,link,sh,c,.089,.489)
    micro=n('Bump',-71,-233);micro.inputs['Distance'].default_value=.006
    micro.inputs['Strength'].default_value=.467;link(gran,micro.inputs['Height'])
    link(micro.outputs[0],b.inputs['Normal'])

def lida_stone():
    rock_surface()
    from site_sections import HE_XY,HE_FACE,HE_ANGLE,HE_TILT
    from identity import inscription
    group('立达楼｜和字景石与草坪','景观',{'参考':'立达楼和校训石照片、全景 47_r、48_b。天然石脊、右脚和题字四向复核，背面估计。'})
    x,y=HE_XY
    rng=Random(638)
    angle=.389
    def turn(u,v,z):return (x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z)
    # Horizontal contours measured in the principal frame of the stone.
    # The high point sits on the left, forward of the broad heel.
    elev=[(.047,-1.133,1.014,.501,-.173),(.184,-1.18,1.16,.592,-.177),
          (.278,-1.151,1.209,.677,-.229),(.483,-1.137,1.113,.663,-.166),
          (.816,-1.111,.936,.658,-.092),(.954,-1.082,.755,.666,-.108),
          (1.113,-1.064,.702,.628,-.113),(1.302,-1.038,.673,.611,-.087),
          (1.478,-.917,.621,.593,-.049),(1.704,-.915,.559,.552,-.062),
          (1.925,-.917,.524,.507,-.086),(2.091,-.873,.408,.441,-.083),
          (2.218,-.798,.19,.334,-.156),(2.325,-.723,-.349,.194,-.26),
          (2.384,-.683,-.633,.035,-.466)]
    def signed(x,p):return copysign(abs(x)**p,x)
    def peak(t):return exp(-t*t)
    # Express the south-east facing lettering plane in the oblique frame.
    ca,sa=cos(angle),sin(angle)
    u0=(HE_FACE[0]-x)*ca+(HE_FACE[1]-y)*sa
    v0=(HE_FACE[1]-y)*ca-(HE_FACE[0]-x)*sa
    alpha=HE_ANGLE-angle
    vs=[];fs=[];n=144
    for i in range(len(elev)-1):
        for k in range(11 if i==len(elev)-2 else 10):
            t=k/10
            z,lo,hi,d,off=[a*(1-t)+b*t for a,b in zip(elev[i],elev[i+1])]
            for j in range(n):
                theta=tau*j/n
                a=(lo+hi)/2+(hi-lo)*.5*signed(cos(theta),.624)
                b=signed(sin(theta),.66)*d+off
                q=Vector((a,b,z))
                ripple=noise3(2.14*q)*.081+noise3(6.6*q)*.044+noise3(24*q)*.011
                ripple*=min(1,(2.384-z)*5,.48+5*abs(z-.278))
                front=max(0,-sin(theta))
                sharp=peak((z-1.853-.289*a-.041*sin(5.2*a))/.05)
                split=peak((z-.737-.419*a+.016*cos(8.3*a))/.072)
                side=peak((a+.556-.23*(z-1.45))/.071)*peak((z-1.374)/.733)
                lower=peak((z-1.123+.218*a)/.048)*peak((a+.901)/.351)
                reentrant=peak((a-.574+.143*(z-1.2))/.165)*peak((z-1.395)/.45)
                cut=(.179*sharp+.11*split+.139*side+.122*lower+.142*reentrant)
                u=a+ripple*cos(theta)
                v=b+ripple*sin(theta)+front*cut
                # Flat area is confined to the visible calligraphy. Its 3-D
                # normal matches the correction used for the red strokes.
                h=z+.659*ripple+.052*(a+.634)*cos(3.17*b-z)*min(1,(2.384-z)*4)
                flat=max(0,min(1,(.557-abs(u-u0))/.183,(.476-abs(h-HE_FACE[2]))/.142,(front-.38)*3.7))
                plane=v0+tan(alpha)*(u-u0)+tan(HE_TILT)*(h-HE_FACE[2])/cos(alpha)
                v=v*(1-flat)+flat*(plane+.005+.0018*sin(11.5*u+3*z))
                m=len(vs);vs.append(turn(u,v,h))
                if i or k:
                    inc=1 if j+1<n else 1-n
                    fs.append((m-n,m-n+inc,m+inc,m))
    count=len(fs)
    fs.extend((tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))))
    geo(vs,fs,'scholarStone',count)
    title=brush('和',*HE_FACE,.938,'#9E1020',HE_ANGLE,.014)
    mark=inscription('立达楼_和字石','he',title,1.,.015)
    title.rotation_euler=mark.rotation_euler=(pi/2-HE_TILT,0,HE_ANGLE)
    mark['说明']='取自校方立达楼图集的红字笔画，校正题刻面透视，字形细节有所简化。'
    # Small grassy rise around the stone, with a few exposed pale chips.
    sphere(x,y,.052,1.807,1.182,.183,'medianLawn',26)
    for j in range(12):
        phi=rng.uniform(-2.56,-.23)
        r=rng.uniform(.042,.125)
        sphere(*turn(1.461*cos(phi),1.074*sin(phi),.137),r*1.29,r,r*.66,'scholarStone',8)
    grass=Random(27407)
    for i in range(3698):
        phi=grass.uniform(0,tau)
        radius=grass.uniform(.71,1.247)
        dx,dy=1.78*radius*cos(phi),1.16*radius*sin(phi)
        z=max(.104,.047+.183*sqrt(max(0.,1-radius**2)))
        for k in range(4):
            a=phi+2.4*k
            w=grass.uniform(.003,.009)
            u=w*sin(a);v=w*cos(a)
            face([(x+dx-u,y+dy+v,z),(x+dx+u,y+dy-v,z),
                  (x+dx+.035*cos(a),y+dy+.035*sin(a),z+grass.uniform(.032,.089))],
                  grass.choice(['#4B6921','#6B7E27','#859535','#466224']))
    flush()

def plaque():
    import json
    from site_sections import page_point
    doc=json.loads((ROOT/'data/identity.json').read_text('utf8'))['book']
    p=doc['params']
    angle,width,left,depth=p[3:7]
    group('立达楼｜红色书页景观与镀金图案','景观',{
        '依据':'lida.jpg。按四个外角及书脊两端校正，按照片中可见的金色边缘做浮雕。小字未转录。',
        '校正记录':'reports/立达楼书页与题刻复核.json','左页宽_m':left,'右页宽_m':width-left})
    # One closed red panel. Align the samples on either side of the ridge,
    # with a shared column on the hinge so there is no gap in the surface.
    xs=[left*i/106 for i in range(106)]+[left+(width-left)*i/54 for i in range(55)]
    vertices=[page_point(p,u,v,z) for u in xs for v,z in
              ((-depth,0),(depth,0),(depth,-.104),(-depth,-.104))]
    faces=[]
    for j in range(0,len(vertices)-4,4):
        for a,b in ((0,1),(1,2),(2,3),(3,0)):
            faces.append((j+a,j+4+a,j+4+b,j+b))
    faces.extend([(0,1,2,3),tuple(range(len(vertices)-1,len(vertices)-5,-1))])
    addmat('bookRed','#BA071B',.39,.19)
    geo(vertices,faces,'bookRed')
    for u in (.368,left-.316,width-.274):
        for v in (-depth*.71,depth*.71):
            x,y,z=page_point(p,u,v,-.086)
            box(x,y,z*.5,.068,.079,z,'#482E2B',angle)
    # Extrude the disconnected contours with their counters in the flat
    # parameter domain, then bend all the relief vertices onto the same leaf.
    addmat('pageGold','#FFD457',.32,.36)
    n=len(B.verts)
    for patch in doc['gold']:
        slab(patch[0],-.002,.016,'pageGold',patch[1:])
    B.verts[n:]=[page_point(p,u,v,lift) for u,v,lift in B.verts[n:]]
    flush()


def boulder():
    """校训石西面。右肩外探，腰部顺层风化，刻字处留出略平的石面。"""
    from site_sections import MOTTO_XY,MOTTO_RIDGE,MOTTO_SHOULDER,MOTTO_FACE,WELCOME
    x,y=MOTTO_XY
    group("校训石｜务本崇实","景观",{"位置":"修业大道中央绿岛，旧全景 1_d 和 47_r 估算","参照":"stone.jpg"})
    # Position-driven mineral bands and fine grain continue round the edges.
    m,node,sh,link,g=reset('ochreRock','#BA977B',.864)
    p=g.outputs['Position']
    bands=noise(node,link,p,-1215,364,1.341,6.82,1.728)
    fine=noise(node,link,p,-1215,59,15.234,4.6,.796)
    grain=noise(node,link,p,-1215,-252,137.5,3.37)
    base=ramp(node,link,bands,-911,346,'#654634','#E0BC90',.244,.655)
    veins=node('ValToRGB',-863,41)
    for pos,val in [(.324,.643),(.399,1.26),(.462,.943),(.522,1.055),(.544,1.746),(.575,1.153),(.618,.874)]:
        veins.color_ramp.elements.new(pos).color=(val,val,val*1.017,1)
    link(bands,veins.inputs[0])
    base=times(node,link,-559,438,base,veins.outputs[0],.768)
    tint=ramp(node,link,fine,-578,-96,.536,1.409,.332,.682)
    # The pale, exposed ridge and the mossy foot have different weathering.
    # Vertical mineral stains follow short runoff lines on the inscription face.
    vec=node('VectorMath',-1430,-594);vec.operation='MULTIPLY'
    link(p,vec.inputs[0]);vec.inputs[1].default_value=(1.65,1.73,.19)
    streak=noise(node,link,vec.outputs[0],-1141,-611,3.24,4.76,.294)
    weather=ramp(node,link,streak,-872,-551,'#63533E','#FCF5ED',.338,.614)
    xyz=node('SeparateXYZ',-972,712);link(p,xyz.inputs[0])
    grade=node('MapRange',-713,715)
    link(xyz.outputs[2],grade.inputs[0]);grade.inputs[1].default_value=.07;grade.inputs[2].default_value=2.398
    damp=ramp(node,link,grade.outputs[0],-447,709,'#5D5939','#FFFAF2',.026,.341)
    var=times(node,link,-213,393,base,tint,.844)
    striped=times(node,link,54,451,var,weather,.67)
    link(times(node,link,312,519,striped,damp,.873),sh.inputs['Base Color'])
    large=bump(node,link,sh,bands,.14,.63)
    for i,f in enumerate((fine,grain)):
        micro=node('Bump',39-i*238,-214-i*99)
        micro.inputs['Distance'].default_value=.02 if not i else .005
        micro.inputs['Strength'].default_value=.547
        link(f,micro.inputs['Height']);link(micro.outputs[0],large.inputs['Normal']);large=micro
    # Each ring describes height, both ends in the inscription plane and the
    # front and rear shoulder depths. Tight stations define the eroded shelves.
    tip=y-MOTTO_SHOULDER[1]
    sections=[
      (-.062,-2.321,1.127,.862,.71),(.123,-2.414,1.483,.966,.815),
      (.243,-2.435,1.682,.988,.961),(.38,-2.451,1.833,1.037,1.026),
      (.526,-2.418,1.904,1.013,1.061),(.674,-2.351,1.981,1.046,1.08),
      (.757,-2.24,2.052,1.069,1.05),(.841,-2.353,2.195,1.093,1.063),
      (1.068,-2.29,2.368,1.079,1.065),(1.316,-2.214,2.523,1.063,1.027),
      (1.486,-2.109,2.648,1.044,1.007),(1.638,-2.007,2.704,1.034,.977),
      (MOTTO_SHOULDER[2],-1.875,tip,.971,.95),(1.933,-1.69,2.662,.927,.918),
      (2.008,-1.54,2.48,.884,.878),(2.062,-1.44,2.147,.781,.827),
      (2.12,-1.362,1.424,.664,.766),(2.199,-1.253,.658,.559,.728),
      (2.296,-1.194,.146,.417,.622),(2.409,-1.017,.013,.31,.474),
      (2.492,-.808,-.248,.146,.219),(MOTTO_RIDGE[2],-.674,-.435,.079,.078)]
    def sgn(v,exponent):return copysign(abs(v)**exponent,v)
    def bell(u):return exp(-u*u)
    v=[];faces=[];n=252
    for i,(low,hi) in enumerate(zip(sections,sections[1:])):
        for k in range(5 if i==len(sections)-2 else 4):
            t=k*.25
            z,left,right,front,rear=[a+(b-a)*t for a,b in zip(low,hi)]
            for j in range(n):
                a=tau*j/n
                u=(right+left)*.5+(right-left)*.5*sgn(cos(a),.653)
                q=sgn(sin(a),.517)
                b=q*(front if q<0 else rear)
                pos=Vector((u,b,z))
                ripple=noise3(pos*1.59)*.098+noise3(pos*3.67)*.066+noise3(pos*9.3)*.024+noise3(pos*22.8)*.012
                ripple*=1-min(1,max(0,(z-2.383)/.149))
                u+=ripple*cos(a)
                # Weathering below the fourth character, including a deeper
                # channel near the end of the overhang. Windward fissure at left.
                under=.418+.162*(u-.361)+.035*sin(5*u+.15)
                cavity=.584*bell((u-.214)/.433)*bell((z-under)/.198)
                cavity+=.497*bell((u-1.191)/.416)*bell((z-under-.025)/.152)
                split=.267*bell((z-.756-.018*sin(7*u))/.041)*bell((u+2.14)/.482)
                ridge=.078*bell((u-1.567+.197*z)/.072)*bell((z-1.44)/.597)
                bias=cavity+split+ridge+.017*sin(9*u+2*z)
                depth=b+ripple*1.461*sin(a)+max(0,-q)*bias
                # Both shoulders project towards the photographed face. The
                # ridge, visible from above, is set back from the carved plane.
                depth+=(MOTTO_SHOULDER[0]-x)*bell((u-tip)/.46)
                depth-=.614*bell((u+2.47)/.493)*max(0,1-z*.46)
                depth+=(MOTTO_RIDGE[0]-x)*min(1,max(0,(z-2.126)/.387))
                flat=max(0,min(1,(1.618-abs(u+.273))/.429,(.484-abs(z-1.189))/.153,(-q-.44)*3.38))
                depth=depth*(1-flat)+flat*(MOTTO_FACE[0]-x+.009+.017*ripple+.0036*sin(4.5*u+z))
                dip=.139*bell((u-.21-.163*b)/.188)*bell((z-2.16)/.211)
                ridge_cut=.106*bell((u-1.683+.31*b)/.36)*bell((z-2.094)/.273)
                h=z+(ripple*.681-dip-ridge_cut)*(1-flat)
                h+=.046*bell((z-2.045)/.225)*sin(6.843*b+2.48*u)
                m=len(v)
                v.append((x+depth,y-u,h))
                if i or k:
                    offset=1 if j<n-1 else 1-n
                    faces.append((m-n,m-n+offset,m+offset,m))
    count=len(faces)
    faces.extend((tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))))
    geo(v,faces,'ochreRock',count)
    from identity import inscription
    alternate=brush("實崇本務",*MOTTO_FACE,.629,'#87261A',-pi/2,.013)
    mark=inscription('校训石_务本崇实','motto',alternate,2.124,.014)
    mark.scale.y=1.17
    mark['读法']='西面按原石由右至左，務本崇實'
    for xx,yy,w,d,h in ((-.037,-3.61,.463,.523,.26),(-.518,-3.138,.283,.302,.195),
                        (-.957,2.627,.221,.221,.111),(-.151,2.839,.362,.371,.147)):
        sphere(x+xx,y+yy,.123+h*.29,w,d,h,'ochreRock',10)
    # A small ground spotlight at the overhanging end in scene 47.
    for sign in (-1,1):
        a=x-.897;d=y+sign*2.818
        for t in (-1,1):
            bar((a-.211,d+t*.134,.096),(a+.046,d+t*.134,.35),.031,.034,'steel')
        beam((a-.059,d,.242),(a+.079,d,.377),.122,'metal',16)
        beam((a+.081,d,.377),(a+.097,d,.391),.103,'frost',16)
    group("修业大道｜生机欢迎你立字","景观",{"来源":"stone.jpg · 2025 秋季临时布置"})
    xx,yy,r=WELCOME
    def coord(d,u,h):return (xx+d*cos(r)-u*sin(r),yy+d*sin(r)+u*cos(r),h)
    box(xx,yy,.229,.462,4.651,.244,'lacquer',r)
    box(*coord(-.234,0,.228),.017,1.91,.194,'white',r)
    box(*coord(-.242,0,.321),.017,4.609,.028,'#F13B2D',r)
    for i,c in enumerate('生机欢迎你'):
        obj=label(c,*coord(-.013,(2-i)*.898,.676),.783,'white',-pi/2+r,.057)
        obj.data.offset=.0036
        obj.data.bevel_depth=.005;obj.data.bevel_resolution=2
    for u,t in [(1.488,'1903'),(-1.492,'2025'),(0,'务本崇实   修德精业')]:
        label(t,*coord(-.253,u,.216),.207 if u else .155,'white' if u else 'lacquer',-pi/2+r,.012)
    # Heart anchored between 欢 and 迎. Two contours joined by a shallow edge.
    def heart(j,depth):
        t=j*tau/40
        u=-.453+.146*sin(t)**3
        z=1.026+.0091*(13*cos(t)-5*cos(t*2)-2*cos(3*t)-cos(4*t))
        return coord(depth,u,z)
    for j in range(40):
        for d,orient in [(-.087,1),(.021,-1)]:
            face([coord(d,-.453,1.018),heart(j,d),heart(j+1,d)][::orient],'lacquer')
        face([heart(j,-.087),heart(j,.021),heart(j+1,.021),heart(j+1,-.087)],'lacquer')
    bar(coord(.012,-.453,.497),coord(.012,-.453,.943),.024,.025,'silver')

