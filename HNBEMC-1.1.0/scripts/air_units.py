"""Façade equipment, registered in wall coordinates then linked after the hosts exist."""
import math
from collections import defaultdict

QUEUE=defaultdict(list)

def place(f,u,z,offset=0.,stack=1):
    import kit
    for j in range(stack):
        p=f.pos(u,offset,z+.653*j)
        q=f.pos(u+1,offset,z+.653*j)
        QUEUE['SM_'+kit.B.name].append((p,math.atan2(q[1]-p[1],q[0]-p[0]),stack,j))


NAME='外墙设备｜分体式外机'
GROUP='建筑附属｜空调外机'


def assembly():
    """One chamfered cabinet, stamped outlet and two folded, padded brackets."""
    from kit import group,geo,box,beam,flush,addmat
    group(NAME,GROUP)
    case='外机粉末涂层'
    grate='外机护栅'
    rubber='外机减振垫'
    wall='外机背板'
    addmat(case,'#D6D6CA',.53,.15)
    addmat(grate,'#ADAFA8',.54,.24)
    addmat(rubber,'#4A514F',.82)
    addmat(wall,'#949A99',.45,.52)

    def sides(n):
        return [tuple(reversed(range(n))),tuple(range(n,n*2)),
                *((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))]

    # Clockwise viewed from the wall. Flat underside is the reference for
    # the four isolators. The case and faceplate share one perimeter loop.
    def perimeter(d,x,z,r):
        return [(a,-d,b) for a,b in ((r-x,-z),(x-r,-z),(x,r-z),(x,z-r),
            (x-r,z),(r-x,z),(-x,z-r),(-x,r-z))]
    loops=[perimeter(.089,.393,.243,.011),perimeter(.096,.400,.250,.014),
           perimeter(.411,.400,.250,.014),perimeter(.420,.391,.241,.009)]
    faces=[tuple(range(7,-1,-1)),tuple(range(24,32))]
    for start in (0,8,16):
        for j in range(8):
            a=start+j
            b=start+(j+1)%8
            faces.append((a,b,b+8,a+8))
    geo(sum(loops,[]),faces,case)
    # Fix the service sleeve against the back of the casing, away from
    # the back plates. The return path moves with the condenser.
    beam((.184,0.,-.114),(.184,-.089,-.114),.025,'rainPipe',10)
    # All sections in d,z. On the positive-x end cap use reversed winding.
    section=[(0.,-.304),(.432,-.304),(.444,-.292),(.444,-.267),
             (.043,-.267),(.024,-.248),(.024,.060),(0.,.060)]
    for x in (-.285,.285):
        geo([(u,-d,z) for u in (x+.028,x-.028) for d,z in section],sides(len(section)),wall)
        for d in (.148,.368):
            box(x,-d,-.2585,.048,.072,.017,rubber)
    beam((-.116,-.420,0),(-.116,-.436,0),.208,'#4B5351',32)
    for j in range(-5,6):
        z=.035*j
        box(-.116,-.441,z,2*math.sqrt(.201**2-z*z),.010,.011,grate)
    box(-.116,-.450,0,.015,.008,.365,'silver')
    box(.253,-.422,.135,.169,.004,.046,'#48677D')
    for j in range(6):
        box(.255,-.423,-.161+.028*j,.151,.006,.009,grate)
    return flush((0.,0.,0.))


def build():
    from kit import bpy,collection
    from air_fit import locations
    import numpy as np
    if not QUEUE:return
    bpy.context.view_layer.update()
    first=assembly()
    mesh=first.data
    col=collection(GROUP)
    count=0
    for name,requests in sorted(QUEUE.items()):
        host=bpy.context.scene.objects[name]
        assert not host.parent and all(s==1 for s in host.scale) and not any(host.rotation_euler)
        for i,p,angle,scale,surface,delta,n,j in locations(host,requests):
            key=f"AC_{host['osm_id']}_{i:03d}"
            if not count:
                obj=first
                obj.name=key
            else:
                obj=bpy.data.objects.new(key,mesh)
                col.objects.link(obj)
            obj.parent=host
            obj.location=p-np.asarray(host.location)
            obj.rotation_euler.z=angle
            obj.scale=(scale,)*3
            obj['楼内外机编号']=i
            obj['分组与层序']=[n,j+1]
            obj['支承材质代号']=surface
            obj['横向外向竖向修正_m']=delta
            obj['布置依据']='延用原模型数量与立面，按窗间、管线和可用实面推排，设备型号与位置待核。'
            count+=1
    assert count==sum(map(len,QUEUE.values()))
    print('FACADE UNITS',count,len(QUEUE),len(mesh.polygons),flush=True)
    QUEUE.clear()
    bpy.context.view_layer.update()
