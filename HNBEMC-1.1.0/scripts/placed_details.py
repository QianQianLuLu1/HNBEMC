"""Inspect the saved entrance details using mesh connectivity and support rays."""
from collections import defaultdict
from math import pi
import numpy as np
from mathutils.bvhtree import BVHTree
from mesh_health import array,component_ids
from structural_seams import closed_fan,volume
import dressed_stone as stone
import stepped_shell as steps
import xin_court
import campus_lectern
import gate_sheet
from site_sections import BED_RADII,GATE_FLOOR,XIN_PORTAL,GATE_X,GATE_END,GATE_SOUTH,GATE_NORTH


class Saved:
    def __init__(self,sc,name):
        self.name=name
        ob=sc.objects['SM_'+name]
        self.ob=ob
        me=ob.data
        t=np.array(ob.matrix_world,dtype=float)
        self.v=array(me.vertices,'co',np.float32,3).astype(float)@t[:3,:3].T+t[:3,3]
        self.f=[tuple(p.vertices)for p in me.polygons]
        self.root=component_ids(len(self.v),array(me.edges,'vertices',np.int32,2))
        self.parts=defaultdict(list)
        self.keys=defaultdict(set)
        for i,p in enumerate(me.polygons):
            key=me.materials[p.material_index].name.removeprefix('MAT_')
            slot=int(self.root[self.f[i][0]])
            self.keys[key].add(slot)
            self.parts[slot].append(self.f[i])

    def one(self,m):
        idx,=self.keys[m]
        return self.parts[idx]

    def body(self,faces):
        assert closed_fan(faces),self.name
        ids=sorted({i for f in faces for i in f})
        e=sum(len(f)for f in faces)//2
        assert len(ids)-e+len(faces)==2,self.name
        value=volume(faces,self.v)
        assert value>0,self.name
        pos=self.v[ids]
        return {'面':len(faces),'顶点':len(ids),'共边':e,'闭合':True,
                '体积_m3':round(value,7),
                '最低与最高Z_m':np.round([pos[:,2].min(),pos[:,2].max()],6).tolist()}

    def floor(self,z):
        # Use actual horizontal support surfaces. For overlaid seams and
        # joint markers this checks the load-bearing plane underneath.
        faces=[q for q in self.f if all(abs(self.v[i,2]-z)<.00002 for i in q)]
        assert faces,(self.name,z)
        return BVHTree.FromPolygons(self.v,faces)


def bottom(v,faces):
    ids=sorted({i for f in faces for i in f})
    points=v[ids]
    return points[np.abs(points[:,2]-points[:,2].min())<.00001]


def supported(p,tree,z):
    assert len(p)>=4
    mid=p.mean(axis=0);errors=[]
    for x,y,h in np.vstack([mid,p]):
        hit,_,_,_=tree.ray_cast((x,y,z+.13),(0,0,-1),.25)
        assert hit is not None,(x,y,z)
        errors.append(abs(h-hit.z))
    assert max(errors)<.00002,(mid,max(errors))
    lo,hi=p.min(axis=0)[:2],p.max(axis=0)[:2]
    return {'底座XY及跨度_m':np.round(np.r_[(lo+hi)/2,hi-lo],6).tolist(),
            '接触点数':len(errors),'最大承托差_mm':round(float(max(errors))*1000,6),
            '底标高_m':round(float(mid[2]),6)}


def gate(sc):
    body=Saved(sc,steps.GATE)
    assert len(body.parts)==1
    faces=body.one('roundelTurf')
    result=body.body(faces)
    # Independent analytical volumes for circular sectors. Chords are
    # slightly shorter than the true arcs.
    r,R=BED_RADII
    V=sum((pi*a*a+8*.293*(R*R-a*a))*h for a,h in (
        (R-.32,.329-GATE_FLOOR),(R-.24,.451-.329),(r+.28,.722-.451),
        (r+.41,.838-.722),(r+.083,steps.GROUND-.838)))
    V+=8*(.293*(R*R-r*r)*(.99-steps.GROUND)+
          .30*((R+.05)**2-(r-.06)**2)*.087+
          .266*((R-.18)**2-(r+.17)**2)*.028)
    assert abs(result['体积_m3']/V-1)<.00025 and result['最低与最高Z_m']==[GATE_FLOOR,1.105]
    result['圆弧解析体积_m3']=round(V,6)
    result['弦代弧相对体积差%']=round(100*(result['体积_m3']/V-1),6)
    plaque=Saved(sc,'东门｜校名石、灯槽和花境')
    part=plaque.one('gateGranite')
    result['题名石']=plaque.body(part)
    result['题名石'].update(supported(bottom(plaque.v,part),body.floor(steps.GROUND),steps.GROUND))
    apron=Saved(sc,gate_sheet.NAME)
    assert len(apron.parts)==1
    record=apron.body(apron.one('redInlay'))
    assert abs(record['体积_m3']-GATE_FLOOR*(GATE_END-GATE_X)*(GATE_NORTH-GATE_SOUTH))<.001
    assert record['最低与最高Z_m']==[0.,GATE_FLOOR]
    t=[q for q in apron.f if all(abs(apron.v[i,2]-GATE_FLOOR)<.00002 for i in q)]
    a,b,c=apron.v[np.array(t)].transpose((1,0,2))
    altitude=np.linalg.norm(np.cross(b-a,c-a),axis=1)/np.maximum.reduce(
        [np.linalg.norm(d,axis=1) for d in (b-a,c-a,c-b)])
    record.update({'顶面三角片':len(t),'最短三角高_mm':round(float(altitude.min())*1000,6)})
    assert record['最短三角高_mm']>=2.
    result['四色铺装']=record
    return result


def stairs(sc):
    obj=Saved(sc,'老教学区_1318424868')
    f=obj.one('xinLanding')
    b=obj.body(f)
    u,w,d,_=XIN_PORTAL
    V=(w+.159)*(d+.05)*.654
    for j in range(5):
        length=(.346 if j==0 else .34)-(xin_court.JOINT if j==4 else 0.)
        V+=(w+.217+j*.08)*length*(.654-j*(.654-.072)/5)
    assert abs(b['体积_m3']-V)<.0015
    levels=sorted({round(float(obj.v[t[0],2]),5)for t in f
                   if np.ptp(obj.v[list(t),2])<.000001 and obj.v[t[0],2]>.001})
    assert len(levels)==5 and max(abs(np.diff([.072,*levels])-.1164))<.00001
    b['踏面标高_m']=levels
    b['解析体积_m3']=round(V,6)
    seal=obj.one('xinSeal')
    b['填缝']=obj.body(seal)
    assert b['填缝']['最低与最高Z_m']==[0.,.072]
    def footprint(ff):
        return [np.round(obj.v[list(q),:2],7).tolist() for q in ff
                if all(abs(obj.v[i,2])<.00001 for i in q)]
    b['填缝底面各片XY']=footprint(seal)
    b['台阶底面各片XY']=footprint(f)
    return b


def verify(sc,stage):
    final=stage=='final'
    result={'东门花池与踏步':gate(sc),'知新楼门廊台阶':stairs(sc),'石球':{},'短栏支脚':[]}
    def deck(name,z):return Saved(sc,name).floor(z)
    apron=deck('老教学区｜分区前坪',.072)
    gym=deck('致美楼｜广场分仓与伸缩缝',.065)
    guards=Saved(sc,xin_court.NAME)
    parts=[('知新楼',guards,apron,8)]
    for side in ('北','南'):
        parts.append(('致美楼',Saved(sc,'致美楼｜'+side+'入口石柱、门廊与转折楼梯'),gym,6))
    if final:
        plaza=deck('致广楼｜双环绿篱广场',.096)
        parts.append(('致广楼',Saved(sc,'致广楼｜广场两侧石球'),plaza,4))
    for tag,obj,ground,count in parts:
        m=stone.FINISHES[tag][0]
        floor,centre,r,rz,_,_=stone.SIZES[tag]
        ids=sorted(obj.keys[m])
        assert len(ids)==count,(tag,len(ids))
        mat=obj.ob.data.materials['MAT_'+m]
        assert not mat.get('按面米制') and any(q.type=='TEX_NOISE'for q in mat.node_tree.nodes)
        units=[]
        for idx in ids:
            f=obj.parts[idx]
            row=obj.body(f)
            assert abs(row['最低与最高Z_m'][1]-centre-rz)<.00001
            row.update(supported(bottom(obj.v,f),ground,floor))
            units.append(row)
        result['石球'][obj.name]=units
    for idx in sorted(guards.keys['xinRail']):
        p=bottom(guards.v,guards.parts[idx])
        if abs(p[0,2]-.072)>.00001:continue
        row=supported(p,apron,.072)
        row['支脚XY']=np.round(p[:,:2],7).tolist()
        result['短栏支脚'].append(row)
    assert len(result['短栏支脚'])==4
    if final:
        obj=Saved(sc,campus_lectern.NAME)
        p=bottom(obj.v,obj.f)
        record=supported(p,plaza,.096)
        colors=sorted(k for k in obj.keys if k.startswith('signInk_'))
        ink=[f for k in colors for idx in obj.keys[k]for f in obj.parts[idx]]
        assert len(ink)==obj.ob['图面三角片'] and len(colors)==obj.ob['印色数']
        a,b,c=obj.v[np.array(ink)].transpose(1,0,2)
        assert np.all(np.cross(b-a,c-a)[:,2]>0)
        record.update({'图面三角片':len(ink),'印色数':len(colors),'印面反向':0})
        result['致广楼导览台']=record
    result['落地说明']='重开存档，在石球底圈、短栏脚及导览台底角、题名石底面各点和均值位置竖直投射，核对目标铺装或草坪标高。闭合件检查边方向、单一顶点环、欧拉示性数及正体积。未验证真实安装点。'
    return result
