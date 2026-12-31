"""Single-piece granite bollards and exposed cut edges, in scene metres."""
from math import acos,cos,sin,tau,pi

# Deck level, centre, XY and Z radii, foot radius, shoulder level.
# The surveyed scale of these accessories is unknown. The centre and top
# are unchanged from the photo model. The lower cap joins the plinth.
SIZES={
    '致广楼':(.096,.511,.286,.286,.310,.263),
    '知新楼':(.072,.317,.263,.260,.189,.113),
    '致美楼':(.065,.392,.327,.332,.206,.106),
}
FINISHES={
    '致广楼':('wholeGranite','#54575A','#A6A6A3',.306),
    '知新楼':('lightGranite','#A6A599','#D2D0C4',.357),
    '致美楼':('silverGranite','#777775','#B0ADA7',.351),
}

def stone(location):
    from kit import MAT
    from finishes import reset,noise,ramp,bump,times
    name,low,high,rough=FINISHES[location]
    if name in MAT:return name
    m,node,sh,link,g=reset(name,low,rough)
    # No paving courses on a turned, solid stone. World-space mineral
    # grain is continuous across the meridian, foot and crown.
    p=g.outputs['Position']
    mottling=noise(node,link,p,-1220,323,5.77,3.4,.19)
    grain=noise(node,link,p,-1210,-97,228.,2.2,.27)
    salt=ramp(node,link,grain,-856,-126,.24,1.78,.371,.659)
    base=ramp(node,link,mottling,-856,331,low,high,.17,.86)
    link(times(node,link,-206,202,base,salt,.56),sh.inputs['Base Color'])
    link(ramp(node,link,grain,-357,-137,rough-.102,rough+.149),sh.inputs['Roughness'])
    sh.inputs['Coat Weight'].default_value=.115
    sh.inputs['Coat Roughness'].default_value=.21
    bump(node,link,sh,grain,.00073,.14)
    m['做法']='整体车制石材，三维晶粒、抛光面。颜色和座型参考校方照片估绘。'
    return name


def profile(location,n=24):
    floor,centre,r,rz,foot,seat=SIZES[location]
    # At theta=0 the top pole is shared by all meridians.
    theta=acos((seat-centre)/rz)
    collar=r*sin(theta)
    assert 0 < collar < foot and floor<seat<centre
    h=seat-floor
    section=[(foot-.012,floor),(foot,floor+min(.013,h*.18)),
             (foot,floor+h*.57),(foot-.014,floor+h*.70),
             (collar+.006,seat-h*.11),(collar,seat)]
    # Include the equator as an exact row so the silhouette stays at full radius.
    lower=max(2,round((theta-pi/2)*n/tau))
    angles=[theta+(pi/2-theta)*i/lower for i in range(1,lower+1)]
    angles.extend(pi/2-i*tau/n for i in range(1,n//4))
    rings=section+[(r*sin(t),centre+rz*cos(t))for t in angles]
    v=[(rad*cos(j*tau/n),rad*sin(j*tau/n),z) for rad,z in rings for j in range(n)]
    tip=len(v)
    v.append((0,0,centre+rz))
    side=[];body=[]
    for row in range(len(rings)-1):
        faces=body if row>=len(section)-1 else side
        for j in range(n):
            a=row*n+j;b=row*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    body.extend((tip-n+j,tip-n+(j+1)%n,tip)for j in range(n))
    side.append(tuple(reversed(range(n))))
    return v,body+side,len(body)


def bollard(x,y,location):
    from kit import geo
    v,f,smooth=profile(location)
    geo([(x+u,y+w,z)for u,w,z in v],f,stone(location),smooth)


def finish(key):
    from kit import MAT
    from finishes import plain
    if key not in MAT:
        base,lit,scale,fine,relief={
            'slabSection':('#827E74','#B2AC9F',3.27,89,.0031),
            'lampSeat':('#918773','#C8BCA6',2.27,153,.0022),
            'towerPlinth':('#887F71','#AEA99C',.95,59,.0039),
            'kerbBlock':('#716E66','#ADA89E',3.6,116,.0025),
        }[key]
        m=plain(key,base,lit,scale,fine,relief)
        m['做法']='三维毛面，与铺装砖面分材质'
    return key


def mark_faces(first,count,material):
    from kit import B
    assert first>=0 and first+count<=len(B.indices)
    B.indices[first:first+count]=[B.mats.setdefault(material,len(B.mats))]*count
