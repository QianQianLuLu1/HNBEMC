"""Cross the original two station-50 frames with the saved stone edges.
Each of the 40 x coordinates is an additional construction reading. None
is a new survey checkpoint or part of the frozen 820-point score.
"""
from pathlib import Path
import json,hashlib
from statistics import fmean
ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/'reports/1.0.0_北弯道石铺.json'
READINGS={
 'pavilion':('50_l',[(798,92,461),(740,127,434),(680,144,390),(610,176,341),(560,195,324),
                     (522,216,295),(500,225,279),(480,221,258),(460,224,250),(445,212,233)]),
 'north_path':('50_r',[(798,144,488),(740,178,446),(680,208,425),(610,234,400),(560,251,380),
                      (522,258,365),(500,260,348),(480,258,330),(460,235,305),(445,204,267)])
}

def sha(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()

def extract(part,material):
    """Clip all stone faces to rays of constant image ordinate in camera space."""
    import bpy
    import numpy as np
    slots=part.ob.data.materials
    slot=slots.find('MAT_'+material)
    assert slot>=0
    faces=np.array([p.vertices[:] for p in part.ob.data.polygons if p.material_index==slot])
    points=np.array(part.points,dtype=float)[faces]
    assert len(faces)>0 and faces.shape[1]==4 and abs(points[:,:,2]-.084).max()<.00005
    result={'对象':part.ob.name,'浅色石铺面数':len(faces),'机位':{}}
    for key,(image,rows)in READINGS.items():
        cam=bpy.data.objects['REF_'+key];props=cam.data
        assert props.type=='PERSP' and abs(props.lens/props.sensor_width-.5)<1e-7
        assert not props.shift_x and not props.shift_y
        matrix=np.array(cam.matrix_world.normalized().inverted(),dtype=float)
        coords=points@matrix[:3,:3].T+matrix[:3,3]
        ends=np.roll(coords,-1,axis=1)
        crossing=[]
        for v,_,_ in rows:
            # y = (v-400)*z/400 for a square 90 degree camera.
            da=400*coords[:,:,1]-(v-400)*coords[:,:,2]
            db=400*ends[:,:,1]-(v-400)*ends[:,:,2]
            mask=(da>=0)!=(db>=0)
            t=da[mask]/(da[mask]-db[mask])
            cut=coords[mask]+(ends[mask]-coords[mask])*t[:,None]
            cut=cut[cut[:,2]<-.1]
            xx=400-400*cut[:,0]/cut[:,2]
            assert len(xx)>=2 and xx.min()>0 and xx.max()<800
            crossing.append([v,round(float(min(xx)),5),round(float(max(xx)),5)])
        result['机位'][key]={'原片':'references/panoramas/'+image+'.jpg','视图矩阵':matrix.tolist(),'截线':crossing}
    return result

def previous():
    """Optional, only for maintainers with the retained 1.0.0 project."""
    import bpy
    from check_landmarks import Part
    path=Path(bpy.data.filepath)
    digest=json.loads((ROOT/'reports/1.0.0_拓扑与贴图.json').read_bytes())['文件SHA256']
    assert path.name=='HNBEMC-1.0.0.blend' and sha(path)==digest
    record=extract(Part('北弯道｜石铺步道、路缘与双人石凳'),'trackWalk')
    record['前版存档SHA256']=digest
    OLD.write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n','utf8',newline='\n')
    print('Retained old strips',record['浅色石铺面数'])

def differences(before,now):
    assert len(now)==len(before)==20
    def stats(group):
        a,b=zip(*group,strict=True)
        return {'左右边读数':len(group),'两版平均绝对横差_px':[round(fmean(values),5)for values in (a,b)],
                '两版最大绝对横差_px':[round(max(values),5)for values in (a,b)],
                '改善持平升高':[sum((x>y)-(x<y)==t for x,y in group)for t in (1,0,-1)]}
    pairs=list(zip(before,now,strict=True))
    return {'全部':stats(pairs),'近段_480行及以下':stats(pairs[:16]),'远段_445与460行':stats(pairs[16:])}

def compare_frames(current,prior,check):
    check(current['浅色石铺面数']==1140 and prior['浅色石铺面数']==190,'浅色铺装板数')
    output={}
    for key,(tag,rows) in READINGS.items():
        values=[]
        for rec in (prior,current):
            group=rec['机位'][key]
            check(group['原片']=='references/panoramas/'+tag+'.jpg','弯道原片 '+key)
            check([v[0]for v in group['截线']]==[v[0]for v in rows],'弯道截线行 '+key)
            values.append([abs(m-r)for p,q in zip(group['截线'],rows,strict=True)for m,r in zip(p[1:],q[1:],strict=True)])
        check(max(abs(x-y)for a,b in zip(prior['机位'][key]['视图矩阵'],current['机位'][key]['视图矩阵'],strict=True)
                  for x,y in zip(a,b,strict=True))<1e-6,'弯道相机固定 '+key)
        output[key]={'另读左右边_px':[list(row)for row in rows],**differences(*values)}
    return output

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(ROOT/'scripts'))
    previous()
