"""Independent measures on reopened window, tree and lamp meshes.
All coordinates below come from mesh vertices and the saved transforms.
"""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib, json, sys
import numpy as np
import bpy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from mesh_health import array,component_ids
from canopy import TALL,OLD,indices,avenue_sun,POSES,COURT

ARCHIVE=ROOT/'reports/1.1.0_外装修改前.json'
def stamp():
    with Path(bpy.data.filepath).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def xyz(ob):
    T=np.asarray(ob.matrix_world,dtype=float)
    return array(ob.data.vertices,'co',np.float32,3)@T[:3,:3].T+T[:3,3]

def prior(scene):
    """Recognise the six-box core strictly by dimensions and orientations.
    The first six solids exclude all intermediate stiles, transoms and sills.
    """
    out={}
    for ob in sorted(scene.objects,key=lambda x:x.name):
        if ob.type!='MESH':continue
        me=ob.data
        i=me.materials.find('MAT_inset')
        if i<0:continue
        slots=array(me.polygons,'material_index')
        starts=array(me.polygons,'loop_start')
        counts=array(me.polygons,'loop_total')
        vi=array(me.loops,'vertex_index')
        v=xyz(ob)
        record=[]
        for a in np.flatnonzero((slots==i)&np.r_[True,slots[1:]!=slots[:-1]]):
            if (a+36>len(slots) or not np.all(slots[a:a+6]==i)
                    or not np.all(counts[a:a+36]==4)):continue
            # Strictly the same six rectangular solids stored in their own
            # vertex sets, with the two return pairs made from one material.
            gi=vi[starts[a]:starts[a]+144].reshape(6,24)
            q=np.min(gi,axis=1)
            if not np.all(np.max(gi,axis=1)==q+7):continue
            pt=v[q[:,None]+np.arange(8)]
            r=pt[0,1]-pt[0,0];w=np.linalg.norm(r)
            if w<.25 or abs(r[2])>.00006:continue
            r=r/w
            centre=pt[0].mean(axis=0)
            local=(pt-centre)@np.stack([r,[r[1],-r[0],0],[0,0,1]]).T
            lo=local.min(1);hi=local.max(1)
            h=hi[0,2]-lo[0,2]
            sizes=hi-lo
            expect=np.array([[w,.10,h],[w-.164,.044,h-.158],
                            *[[.083,.161,h-.015],[w-.039,.173,.079]]*2])
            if np.max(abs(sizes-expect))>.00021:continue
            assert np.all(slots[a+12:a+36]==slots[a+12])
            assert len(np.unique(gi))==48 and np.max(np.minimum(abs(local-lo[:,None]),abs(local-hi[:,None])))<.00018
            cross=np.minimum(hi[:,None],hi[None,:])-np.maximum(lo[:,None],lo[None,:])
            overlaps=int(np.triu((cross>.0001).all(2),1).sum())
            record.append([int(a),*[round(float(x),6) for x in centre],round(float(w),6),round(float(h),6),overlaps])
        if record:out[ob.name]=record
    return {'对象':len(out),'窗组':sum(map(len,out.values())),
            '六件间穿入对数':sum(r[-1]for a in out.values()for r in a),
            '逐组字段':['起始面','后衬中心X_m','后衬中心Y_m','后衬中心Z_m','后衬宽_m','后衬高_m','穿入对数'],
            '逐组':out,'说明':'由本版修改前存档逐件读回。每组只比较后衬、整片玻璃和四根外框共 15 对盒体，沿窗宽、窗厚、竖向三个方向均交叠超过 0.1 毫米计一对。未计中梃、横档、百叶、窗台及周边墙体。'}

def foliage(scene):
    out={}
    for prefix in (TALL,OLD):
        lengths=[];widths=[];layers=defaultdict(list)
        for ob in scene.objects:
            if ob.type=='MESH' and ob.data.name.startswith(prefix):
                layers[ob.data].append(ob)
        assert len(layers)==(3 if prefix==TALL else 4)
        deviation=0.
        for me,users in sorted(layers.items(),key=lambda q:q[0].name):
            pts=array(me.vertices,'co',np.float32,3)[indices(me)].astype(float)
            dl=pts[:,3]-pts[:,0]
            dw=pts[:,5]-pts[:,1]
            for ob in sorted(users,key=lambda o:o.name):
                b=np.array(ob.matrix_world)[:3,:3].T*1000.
                def size(t):return np.linalg.norm(t@b,axis=1)
                lengths.append(size(dl))
                widths.append(np.maximum(size(dw),size(pts[:,4]-pts[:,2])))
            for side in ([0,1,2,3],[0,5,4,3]):
                a,b,c,d=pts[:,side,:].transpose(1,0,2)
                normal=np.cross(b-a,d-a)
                diff=np.abs(np.einsum('ij,ij->i',normal,c-a))/np.linalg.norm(normal,axis=1)
                deviation=max(deviation,float(diff.max())*1000.*max(max(ob.scale)for ob in users))
        axes=np.concatenate(lengths)
        wings=np.concatenate(widths)
        valid=(axes>=76.2)&(axes<=152.4)&(wings>=25.4)&(wings<=76.2)
        def series(values):return [round(float(x),4)for x in np.percentile(values,[0,5,50,95,100])]
        out[prefix[4:-1]]={'株数':len(lengths),'网格数':len(layers),'展开叶片数':len(axes),
            '叶长_mm':series(axes),'叶宽_mm':series(wings),'长宽均在参考区间的叶片数':int(valid.sum()),
            '叶半面离平面上界_mm':round(deviation,6)}
    return {'两组':out,'顺序':['最小','5%','中位数','95%','最大'],
            '依据':'https://plants.ces.ncsu.edu/plants/cinnamomum-camphora/',
            '说明':'对高干香樟与古樟七套原型的全部实例，按存档变换测量叶根至尖端、两处横向折线端点的最大弦长。参考北卡州立大学推广资料中的叶长 3–6 英寸、叶宽 1–3 英寸。叶半面第四点离前三点平面的距离按原型最大缩放估上界。树种和修剪未经鉴定，单叶未实测，种类资料只作造型参考。'}

def globes(scene):
    from site_sections import AVENUE_BALL as r,AVENUE_ARM as a
    results=[]
    for ob in sorted(scene.objects,key=lambda ob:ob.name):
        if ob.type!='MESH' or not ob.name.startswith('SM_沿路设施｜五球环灯_'):continue
        me=ob.data
        i=me.materials.find('MAT_avenueOpal')
        assert i>=0
        me.calc_loop_triangles()
        ids=array(me.loop_triangles,'vertices',np.int32,3)[array(me.loop_triangles,'material_index')==i]
        q=array(me.vertices,'co',np.float32,3).astype(float)[ids]
        assert abs(np.asarray(ob.scale)-1.).max()<1e-6
        top=3.289 if ob.location.x>-280 else 3.98
        centres=np.array([[0,0,top]]+[[x,y,top-.49] for x,y in ((a,0),(-a,0),(0,a),(0,-a))])
        centres[:,2]-=ob.location.z
        owner=np.linalg.norm(q.mean(1)[:,None]-centres[None],axis=2).argmin(1)
        assert len(set(np.bincount(owner,minlength=5)))==1
        v=q-centres[owner,None]
        d=abs(np.linalg.norm(v,axis=2)-r).max()
        assert d<.000002
        normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
        radius=np.sum(normal*v[:,0],axis=1)/np.linalg.norm(normal,axis=1)
        assert min(radius)>0
        results.append((len(ids)//5,float(d),float(r-radius.min())))
    n,dev,loss=map(max,zip(*results))
    return {'灯杆':len(results),'球罩':5*len(results),'设计半径_m':r,'每球三角形':n,
            '顶点半径最大差_mm':round(dev*1000,6),'弦面内缩上界_mm':round(loss*1000,6),
            '说明':'检查修业大道及其西段的五球环灯。按球心至每个玻璃三角面的支承平面距离，取半径减距离的最大值。仅表示离散曲面逼近理想球的误差上界，不含金属压圈、护弧及其支座，不代表现场尺寸精度。'}

def capture(scene):
    record={'存档SHA256':stamp(),'窗组':prior(scene),'球罩':globes(scene),'叶片':foliage(scene)}
    print('WINDOW',record['窗组']['对象'],record['窗组']['窗组'],record['窗组']['六件间穿入对数'],flush=True)
    print('GLOBE',record['球罩'],flush=True)
    print('LEAF',record['叶片']['两组'],flush=True)
    if ARCHIVE.exists():assert json.loads(ARCHIVE.read_bytes())==record
    else:ARCHIVE.write_bytes((json.dumps(record,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n').encode())

def audit(scene,stage):
    from pane_checks import readback
    from air_checks import inspect as air_checks
    old=json.loads(ARCHIVE.read_bytes())
    windows=readback(scene)
    data={'阶段':stage,'修改前记录SHA256':hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
          '修改前存档SHA256':old['存档SHA256'],'窗组':windows,'外机':air_checks(scene)}
    if stage=='final':
        g=globes(scene);leaf=foliage(scene)
        assert g['球罩']==80 and g['弦面内缩上界_mm']<1.
        data.update({'球罩':g,'叶片':leaf,'修业大道太阳方向':avenue_sun()})
        for k,q in leaf['两组'].items():
            earlier=old['叶片']['两组'][k]
            assert q['株数']==earlier['株数'] and q['展开叶片数']==earlier['展开叶片数']
            assert q['长宽均在参考区间的叶片数']>earlier['长宽均在参考区间的叶片数']
            assert q['叶半面离平面上界_mm']<.02
        changed={}
        for name,(a,k,h) in {**POSES,**COURT}.items():
            ob=scene.objects['SM_'+name]
            x,y,z,r=ob['枝冠修整前尺度及方位']
            current=[*ob.scale,ob.rotation_euler.z]
            assert np.allclose(current,[x*k,y*k,h or z,r+np.deg2rad(a)],rtol=0,atol=.000003)
            changed[ob.name]={'原尺度及方位_rad':[x,y,z,r],'现尺度及方位_rad':current,'依据':ob['枝冠说明']}
        data['枝冠调整']=changed
    buf=(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
    path=ROOT/'reports'/('窗组与曲面复核_'+stage+'.json')
    path.write_bytes(buf)
    return {'SHA256':hashlib.sha256(buf).hexdigest(),'窗组':windows['闭合窗组'],'外机':data['外机']['台数'],
            '内部非邻面相交三角对':windows['内部非邻面相交三角对']}

if __name__=='__main__' and 'prior' in sys.argv:
    capture(bpy.context.scene)
