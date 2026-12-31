"""Connected profiled window inserts, in facade (u, outward, z) coordinates.

The lower profiles of weather sills and the front faces of opening sashes
belong to the same skin. None of the lights is backed with an overlapping
box. The perimeter of the original gasket remains the positioning datum.
"""
BACK='窗组后衬'
SLAT='窗组百叶'
RIM='窗组斜边'
PANEL='窗组开启扇'

def geometry(width,height,cols,top,frame,glass,*,rear=0.,sill=True,drops=0,open_leaf=False):
    if width/cols<=.18 or height<.25 or rear>=.078 or (drops and open_leaf):
        raise ValueError((width,height,cols,top,rear))
    w=width*.5; h=height*.5
    faces=[];positions={};materials=[]
    def vertex(p):
        return positions.setdefault(p,len(positions))
    def add(mat,points):
        faces.append(tuple(vertex(p)for p in points));materials.append(mat)
    def rect(a,b,c,d,t):
        return [(a,t,c),(b,t,c),(b,t,d),(a,t,d)]
    def ring(x,y,t):
        return rect(-x,x,-y,y,t)
    def join(a,b,key):
        for j in range(4):add(key,[a[j-1],a[j],b[j],b[j-1]])
    x=w+.082;y=h+.079
    rear_ring=ring(x,y,rear)
    base=ring(x,y,.079)
    add(BACK,rear_ring[::-1])
    for j in (0,2,3):
        add('inset',[rear_ring[j-1],rear_ring[j],base[j],base[j-1]])
    if sill:
        # Rendered sloping return, drip edge and lower chamfer. The two
        # profile caps also close the jambs, without double internal faces.
        path=[(rear,-y),(rear,-y-.062),(.247,-y-.062),(.269,-y-.048),
              (.269,-y-.012),(.079,-y)]
        rims=[[(k,t,z)for t,z in path]for k in (-x,x)]
        for j in range(1,len(path)):
            add('sillSand',[rims[0][j-1],rims[1][j-1],rims[1][j],rims[0][j]])
        add('sillSand',rims[0]);add('sillSand',rims[1][::-1])
    else:add('inset',[rear_ring[0],rear_ring[1],base[1],base[0]])
    rim=ring(w+.0665,h+.0685,.093)
    join(base,rim,RIM)
    xs=[-w-.061,-w+.0165]
    for i in range(1,cols):
        m=width*(i/cols-.5)
        xs.extend((m-.026,m+.026))
    xs.extend((w-.0165,w+.061))
    zs=[-h-.063,-h+.0105]
    if top:
        mid=height*(top-.5)
        zs.extend([mid-.026,mid+.026])
    zs.extend((h-.0105,h+.063))
    if min(b-a for p in (xs,zs)for a,b in zip(p,p[1:]))<.01:raise ValueError((xs,zs))
    front=.1765
    rows=[[(u,front,z)for u in xs]for z in zs]
    def fan(a,b,inside):
        # One outer edge and a walk in the opposite direction. Keep the
        # middle quad, and split the two fans explicitly. Leaving the
        # near-collinear row to an n-gon tessellator yields tiny triangles
        # after quantisation, especially on oblique facades.
        mid=(len(inside)-1)//2
        add(frame,[a,b,inside[mid],inside[mid+1]])
        for j in range(len(inside)-1):
            if j==mid:continue
            add(frame,[b if j<mid else a,inside[j],inside[j+1]])
    def rail(a,b,inside):
        # A wide curtain wall needs a transition from the close pairs of
        # mullion corners to the unbroken edge of the flange. Add one
        # internal vertex opposite each intermediate stile.
        axis=max(range(3),key=lambda i:abs(b[i]-a[i]))
        if abs(b[axis]-a[axis])<(2.42 if axis==2 else 3.54) or len(inside)<6:
            fan(a,b,inside)
            return
        middle=[]
        for j in range(2,len(inside)-2,2):
            q=[(u+v)*.5 for u,v in zip(inside[j],inside[j+1])]
            q=[t if i==axis else (t+a[i])*.5 for i,t in enumerate(q)]
            middle.append(tuple(q))
        line=[b,*middle,a]
        for j,k in enumerate(line):
            add(frame,[k,inside[j*2],inside[j*2+1]])
            if j+1<len(line):add(frame,[line[j+1],k,inside[j*2+1],inside[j*2+2]])
        if len(middle)==1:add(frame,[a,b,*middle])
        else:fan(a,b,middle)
    # The bevel and the continuous rails share each end of each mullion.
    add(frame,[rim[0],rim[1],rows[0][-1],rows[0][0]])
    add(frame,[rim[2],rim[3],rows[-1][0],rows[-1][-1]])
    rail(rim[1],rim[2],[r[-1]for r in reversed(rows)])
    rail(rim[3],rim[0],[r[0]for r in rows])
    def opening(a,b,c,d,tilt):
        outer=rect(a,b,c,d,front)
        if tilt:
            # Top-hung, side and head returns to the rim. The panel proper
            # is set behind a narrow aluminium retaining bead.
            leaf=rect(a+.006,b-.006,c+.006,d-.006,.197)
            for j in (0,1):leaf[j]=(leaf[j][0],.298,leaf[j][2])
            join(outer,leaf,'metal')
            def inset(lip,depth):
                p=rect(a+lip,b-lip,c+lip,d-lip,.197)
                return [(u,.197+.101*(d-.006-z)/(d-c-.012)-depth,z)for u,t,z in p]
            groove=inset(.04,0.)
            light=inset(.045,.018)
            join(leaf,groove,frame);join(groove,light,RIM)
            add(PANEL,light)
            return
        left,right=a+.008,b-.008
        low,high=c+.008,d-.008
        # Each folded blind is clipped to this light. Never cross a bar.
        folds=[]
        for j in range(drops-1,-1,-1):
            mid=h-.05-j*.077
            lo=mid-.0305;hi=min(high,mid+.0305)
            if lo>=low+.025 and hi-lo>.025:folds.append((lo,hi))
        if not folds:
            light=rect(left,right,low,high,.101)
            join(outer,light,frame);add(glass,light)
            return
        profile=[(low,.101)]
        finish=[]
        for lo,hi in folds:
            if lo-profile[-1][0]>.004:
                profile.append((lo,.128))
                finish.append(glass if len(profile)==2 else 'inset')
            else:profile[-1]=(profile[-1][0],.128)
            profile.append((hi,.108))
            finish.append(SLAT)
        if high-profile[-1][0]>.048:
            profile.append((high,.122));finish.append('inset')
        else:profile[-1]=(high,.108)
        v=[[(x,t,z)for z,t in profile]for x in (left,right)]
        for j,key in enumerate(finish):
            add(key,[v[0][j],v[1][j],v[1][j+1],v[0][j+1]])
        add(frame,[outer[0],outer[1],v[1][0],v[0][0]])
        add(frame,[outer[1],outer[2],*v[1][::-1]])
        add(frame,[outer[2],outer[3],v[0][-1],v[1][-1]])
        add(frame,[outer[3],outer[0],*v[0]])
    for k,(bottom,upper) in enumerate(zip(rows,rows[1:])):
        if k%2==0:
            if k==0:rail(bottom[0],bottom[-1],upper[::-1])
            elif k+2==len(rows):rail(upper[-1],upper[0],bottom)
            else:
                for j in range(len(xs)-1):
                    add(frame,[bottom[j],bottom[j+1],upper[j+1],upper[j]])
        else:
            for j in range(len(xs)-1):
                if j%2==0:add(frame,[bottom[j],bottom[j+1],upper[j+1],upper[j]])
                else:opening(xs[j],xs[j+1],zs[k],zs[k+1],open_leaf and j==1 and k==1)
    return list(positions),faces,materials

def build(f,u,d,z,w,h,cols,frame,glass,top,*,sill=None,back=None):
    from kit import MAT,addmat,B,geo
    if BACK not in MAT:
        addmat(BACK,'#29292D',.62)
        addmat(RIM,'#414147',.492,.21)
        addmat(SLAT,'#A4A39C',.542,.126)
        pane=MAT['glassSilver'].copy()
        pane.name='MAT_'+PANEL;MAT[PANEL]=pane
    regular=1.41<h<3.1 and w<5.1
    x,y,_=f.pos(u,0,z)
    seed=int((x*16.43+y*5.9+z*21.43)*100)
    drops=4+seed%6 if regular and seed%11==1 else 0
    tilt=regular and not drops and seed%13==3 and cols>1
    if back is None:back=0. if 0<=d<=.19 else d-.021
    v,faces,keys=geometry(w,h,cols,top,frame,glass,rear=back-d,
                    sill=regular if sill is None else sill,drops=drops,open_leaf=tilt)
    n=len(B.faces)
    geo([f.pos(u+a,d+b,z+c)for a,b,c in v],faces,BACK)
    B.indices[n:]=[B.mats.setdefault(m,len(B.mats))for m in keys]
