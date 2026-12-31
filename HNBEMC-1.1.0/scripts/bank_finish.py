"""Bank cross-sections and in-situ wetting of the littoral strip."""
from kit import *
from finishes import reset,plain,ramp,noise,times,bump

from site_sections import POND_LEVEL,LAKE_LEVEL

def tide_line(key,lo,hi,stone=False,level=LAKE_LEVEL):
    # Skyward faces dry first, broken damp band just above the water.
    # Reuse the same elevation for the bridge foundations and shore + pebbles.
    m,n,sh,link,g=reset(key,lo,.69 if stone else .91)
    p=g.outputs['Position']
    grain=noise(n,link,p,-1372,589,1.436 if stone else .681,5.18,.368)
    fine=noise(n,link,p,-1372,241,34.72 if stone else 51.4,3.816,.231)
    algae=noise(n,link,p,-1372,-200,3.056,4.15,.448)
    def mathop(op,a,b,x,y):
        opnode=n('Math',x,y);opnode.operation=op
        for j,v in enumerate((a,b)):
            if isinstance(v,(int,float)):opnode.inputs[j].default_value=v
            else:link(v,opnode.inputs[j])
        return opnode.outputs[0]
    def gradient(a,x,y,lo,hi,mn,mx):
        op=n('MapRange',x,y);op.clamp=True;op.interpolation_type='SMOOTHSTEP'
        op.inputs[1].default_value=lo;op.inputs[2].default_value=hi
        op.inputs[3].default_value=mn;op.inputs[4].default_value=mx
        link(a,op.inputs[0]);return op.outputs[0]
    xyz=n('SeparateXYZ',-1326,-718);link(p,xyz.inputs[0])
    off=mathop('MULTIPLY',algae,.34,-1031,-534)
    z=mathop('SUBTRACT',xyz.outputs[2],off,-808,-542)
    mask=gradient(z,-539,-513,level-.065,level+.092,1.,0.)
    natural=ramp(n,link,grain,-1107,530,lo,hi,.301,.695)
    grains=ramp(n,link,fine,-1105,187,.438,1.39,.282,.695)
    bloom=ramp(n,link,algae,-789,-201,'#2E341B','#737045',.427,.769)
    base=times(n,link,-770,525,natural,grains,.75)
    tone=n('MixRGB',-168,351);tone.blend_type='MULTIPLY'
    strength=mathop('MULTIPLY',mask,.717,-366,-657)
    link(strength,tone.inputs[0]);link(base,tone.inputs[1]);link(bloom,tone.inputs[2])
    link(tone.outputs[0],sh.inputs['Base Color'])
    rough=gradient(z,43,-573,level-.144,level+.063,.225,.753 if stone else .937)
    link(rough,sh.inputs['Roughness'])
    layer=bump(n,link,sh,fine,.014 if stone else .023,.456)
    old=n('Bump',-274,-153)
    old.inputs['Strength'].default_value=.623
    old.inputs['Distance'].default_value=.088 if stone else .071
    link(grain,old.inputs['Height']);link(old.outputs[0],layer.inputs['Normal'])

def silt_at(x,y):
    # Broad ochre patches from lake.jpg at (530,685), (510,740) and
    # (694,762), projected onto z=-1.16. Aerial colour only, no depth data.
    if not (-468<x<-368 and -57<y<47):return 0.
    seeds=((-403.1,-3.5,8.6,14.1,.45),(-410.9,-14.8,14.1,10.4,.721),
           (-394.1,-29.8,11.8,10.5,.881),(-405.4,10.2,5.6,7.8,.317),
           (-435.7,-2.63,13.2,19.5,.218),(-396.8,-45.8,9.1,10.1,.327))
    return max(w*exp(-((x-u)/r)**2-((y-v)/h)**2) for u,v,r,h,w in seeds)

def setup():
    tide_line('littoral','#503E2A','#A88156')
    tide_line('pondEdge','#473B2C','#8B7651',level=POND_LEVEL)
    for key,low,high in (('shoreRock','#6B6457','#AAA084'),('shoreChalk','#918574','#CCBDA0'),
            ('shoreSlate','#504C44','#868479'),('pierLime','#847E6F','#C7C3B6')):
        tide_line(key,low,high,True)
        if key.startswith('shore'):tide_line('pond_'+key,low,high,True,POND_LEVEL)
    from kit import MAT
    plain('railLacquer','#D7D7CD','#F1F2ED',3.482,37,.00042,.345)
    for node in MAT['railLacquer'].node_tree.nodes:
        if node.type=='MIX_RGB' and node.blend_type=='MULTIPLY':node.inputs[0].default_value=.184
    plain('bridgePlaster','#B9B8A6','#DFDED6',.363,34,.0086,.769)
    plain('bridgeJoint','#5B5953','#79766D',6.72,54,.0014,.664)
    plain('railBush','#3D3B35','#59534D',4.323,73,.0013,.458)
    addmat('railFix','#969995',.301,.646)

def riprap(rng):
    """Shingle clusters. Their concave footprint leaves gaps between the stones."""
    u=rng.uniform
    for k in range(14):
        t=k*2.4;d=.112*k**.548
        x,y=d*cos(t),d*sin(t)
        r=u(.068,.158) if k else .18
        pts=[];segments=rng.randint(5,8)
        stretch=u(.536,.921)
        for dz,w in ((-.527,.737),(.115,1),(.561,.529)):
            for j in range(segments):
                a=t+j*tau/segments+u(-.177,.177)
                s=w*r*u(.86,1.146)
                pts.append((x+s*cos(a),y+s*sin(a)*stretch,r*(dz+u(-.098,.084))))
        faces=[(i,i-i%segments+(i+1)%segments,i-i%segments+(i+1)%segments+segments,i+segments) for i in range(2*segments)]
        faces.extend((tuple(reversed(range(segments))),tuple(range(2*segments,3*segments))))
        geo(pts,faces,rng.choice(['shoreSlate','shoreRock','shoreRock','shoreChalk']))

def sedge(rng):
    # Narrow two-sided blades in tufts, with bending tips.
    u=rng.uniform
    for i in range(87):
        t=i*2.3966
        r=u(.019,.264);a=t+u(-.716,.716);ca,sa=cos(a),sin(a)
        x,y=r*cos(t),r*sin(t)
        h=u(.169,.492);w=u(.0052,.014)
        reach=u(.06,.306)
        v=[]
        for j in range(5):
            f=j/4;dx=reach*f*f
            c=x+dx*ca;d=y+dx*sa
            q=w*(1.12-.982*f)
            v.extend([(c+q*sa,d-q*ca,h*f*(1.614-.873*f)-.028),(c-q*sa,d+q*ca,h*f*(1.614-.873*f)-.028)])
        geo(v,[(j,j+1,j+3,j+2)for j in range(0,8,2)],rng.choice(('#5E732B','#6B762F','#52682F','#899538','#A49B49','#88703B')))

class Grade:
    """Intersect with the same triangular mesh that Blender saves."""
    def __init__(self,section):
        from mathutils.bvhtree import BVHTree
        self.surface=BVHTree.FromPolygons(section['vertices'],section['faces'],all_triangles=True)
    def __call__(self,x,y):
        p,*_=self.surface.ray_cast((x,y,4.),(0.,0.,-1.),10.)
        return p.z if p is not None else None

def pond_fringe(data,place,grade,tuft):
    """Irregular belts on the actual inclined bank. Avoid the deck supports."""
    import random
    rng=random.Random(37419)
    u=rng.uniform
    for x,y,a,i,_ in data['drifts']['pool']:
        # The gaps remain exposed stone and earth. Tufts stay below the path.
        for j in range(rng.randint(6,19)):
            d=u(.04,2.43)
            v=u(-2.36,2.36)
            xx=x+sin(a)*d+cos(a)*v;yy=y-cos(a)*d+sin(a)*v
            z=grade(xx,yy)
            if z is None or z>POND_LEVEL+.347 or z<POND_LEVEL-.03:continue
            if z<POND_LEVEL+.106 and rng.random()<.63:
                r=u(.57,1.294)
                place('卵石',rng.randrange(5),riprap,xx,yy,z-.021,a+u(-1,1),(r,r*.89,r*.91))
            else:
                r=u(.48,1.193)
                if i%4==1 and j%3==1:
                    place('芦苇',rng.randrange(6),tuft,xx,yy,z-.029,u(0,tau),(r,r,r*.839))
                else:
                    place('莎草',rng.randrange(6),sedge,xx,yy,z-.015,u(0,tau),(r,r,r*u(.91,1.243)))

def fringe(data,place,grade,tuft):
    import random
    rng=random.Random(64998);u=rng.uniform
    # Observer at CAM_13 sees both shores, down to the footings of the bridge.
    for x,y,a,i,focus in data['drifts']['lake']:
        if not (focus or (-472<x<-410 and 6<y<57)):continue
        close=-475<x<-368 and 17<y<57
        n=rng.randrange(13,26) if close else rng.randrange(4,9)
        for j in range(n):
            d=u(-.218,2.13) if j%4==0 else u(.221,2.845)
            v=u(-2.391,2.391)
            xx=x+sin(a)*d+v*cos(a);yy=y-cos(a)*d+v*sin(a)
            z=grade(xx,yy)
            if z is None:continue
            # Leave uncovered patches of earth between moist beds.
            if z< -1.064 or (z<-.719 and rng.random()<.342):
                k=rng.randrange(5);r=u(.541,1.416)
                place('卵石',k,riprap,xx,yy,z-.017,a+u(-1.44,1.44),(r,r*.854,r))
            elif z<-.126:
                r=u(.562,1.173);t=u(-pi,pi)
                if i%4==3 and j%3==1 and z<-.587:
                    place('芦苇',rng.randrange(6),tuft,xx,yy,z-.025,t,(r,r,r*1.295))
                elif sin(a*4.62+v*1.73)+cos(y*1.744+d*.721)<.892:
                    place('莎草',rng.randrange(6),sedge,xx,yy,z-.017,t,(r,r,r*u(.783,1.267)))
