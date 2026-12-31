"""Read the saved ceiling layout, then compare visible panel rhythms at the registered viewpoint."""
import hashlib
import json
from pathlib import Path
from math import dist
import sys
import gym_geometry as g

ROOT=Path(__file__).resolve().parents[1]


def saved_panels(scene):
    from mesh_health import array
    import numpy as np
    ob=scene.objects['SM_致美楼｜白色波浪挑檐与屋面肋']
    mesh=ob.data
    i=mesh.materials.find('MAT_gymSoffit')
    assert i>=0
    m=mesh.materials[i]
    node,=[a for a in m.node_tree.nodes if a.type=='TEX_BRICK']
    link,=node.inputs['Vector'].links
    assert link.from_node.type=='UVMAP' and link.from_node.uv_map=='米制展开'
    width=node.inputs['Brick Width'].default_value/node.inputs['Scale'].default_value
    assert abs(width-g.panel_pitch())<1.e-7 and ob['横向分格数']==g.PANEL_COUNT and ob['纵向分格数']==g.SIDE_COUNT
    pick=array(mesh.polygons,'material_index')==i
    lengths=array(mesh.polygons,'loop_total')
    assert pick.sum()==56 and np.all(lengths[pick]==4)
    ids=np.repeat(pick,lengths)
    coords=array(mesh.vertices,'co','f4',3).astype(float)@np.asarray(ob.matrix_world)[:3,:3].T
    xyz=coords[array(mesh.loops,'vertex_index')[ids]].reshape(-1,4,3)
    uv=array(mesh.uv_layers['米制展开'].uv,'vector','f4',2)[ids].reshape(-1,4,2).astype(float)
    assert np.all(xyz[:-1,1:3]==xyz[1:,[0,3]])
    jump=float(np.linalg.norm(uv[:-1,1:3]-uv[1:,[0,3]],axis=-1).max())
    pitch=dist(xyz[-1,1],xyz[-1,2])/g.PANEL_COUNT
    assert jump<.001 and abs(pitch-width)<.00001 and uv[:,:,1].min()>0 and uv[:,:,1].max()<node.inputs['Row Height'].default_value
    assert not any(o.name.startswith('SM_致美楼｜挑檐底面平行金属板缝') for o in scene.objects)
    return {'檐底面':int(pick.sum()),'横向分格':ob['横向分格数'],'侧翼分格':ob['纵向分格数'],
            '北檐底面净宽_m':round(pitch*g.PANEL_COUNT,6),'北端折算_mm':round(pitch*1000,4),
            '材质周期_mm':round(width*1000,4),'连续边':len(xyz)-1,'UV最大断差_mm':round(jump*1000,6)}


def analyze(save=True,new='reports/实拍复核/REF_gym.png'):
    sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
    import numpy as np
    from PIL import Image
    from projection_audit import expected
    from project_version import VERSION
    ca=json.loads((ROOT/'data/photo_poses.json').read_bytes())['gym']
    corners=g.quadrilateral()
    source={'校方近照':ca['path'],'1.0.0':'assets/v100/REF_gym.png',VERSION:new}
    bases={};images={}
    for k,name in source.items():
        p=ROOT/name
        with Image.open(p) as im:
            assert list(im.size)==ca['size']
            images[k]=np.asarray(im.convert('RGB'))@[.2126,.7152,.0722]
        bases[name]=hashlib.sha256(p.read_bytes()).hexdigest()
    def spectrum(f,ds):
        v=np.fft.rfftfreq(8192,ds)
        window=np.hanning(len(f))
        mag=np.abs(np.fft.rfft((f-f.mean())*window,8192))*2/window.sum()
        mag[(v<2.)|(v>11.)]=0
        i=int(mag.argmax())
        return {'主周期_mm':round(1000/v[i],2),'幅值_8位亮度':round(float(mag[i]),3)}
    def sample(points):
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        step=length[-1]/(len(points)-1)
        path=np.linspace(0,length[-1],len(points))
        pix=np.asarray([expected(ca,p) for p in points])
        x,y=(np.interp(path,length,xy) for xy in pix.T)
        a,b=x.astype(int),y.astype(int)
        u,v=x-a,y-b
        assert min(a)>=0 and min(b)>=0 and max(a)+1<ca['size'][0] and max(b)+1<ca['size'][1]
        row={'首尾像素':pix[[0,-1]].round(2).tolist(),'样长_m':round(length[-1],4),'等距样数':len(points)}
        for key,im in images.items():
            s=(1-u)*(1-v)*im[b,a]+u*(1-v)*im[b,a+1]+(1-u)*v*im[b+1,a]+u*v*im[b+1,a+1]
            row[key]=spectrum(s,step)
        return row
    rows=[]
    def surface(x,y,d=0.):
        t=(y+86)*56/99
        i=min(int(t),55)
        a=-86+i*99/56
        z=g.eave(a)+(t-i)*(g.eave(a+99/56)-g.eave(a))
        return (*g.mapped(corners,d*x+(1-d)*g.lower_x(x),d*y+(1-d)*g.lower_y(y)),z+d*g.DEPTH)
    for y in (12.47,11.32,10.,8.7,6.4,4.9):
        rows.append({'区域':'檐底','局部Y参数':y,**sample([surface(x,y) for x in np.arange(-12,1,.01)])})
    for side in ('北包边','西包边'):
        for d in (.18,.50,.75):
            line=[surface(-14.2+t,13.,d) if side=='北包边' else surface(-14.2,13.-t,d) for t in np.arange(2.,13.,.006)]
            rows.append({'区域':side,'离下缘比例':d,**sample(line)})
    measures={}
    for side in ('檐底','北包边','西包边'):
        rr=[r for r in rows if r['区域']==side]
        values={k:np.asarray([q[k]['主周期_mm'] for q in rr]) for k in source}
        measures[side]={'样线':len(rr),'主周期中位数_mm':{k:round(float(np.median(t)),2)for k,t in values.items()},
                        '与原片周期差的中位数_mm':{k:round(float(np.median(abs(v-values['校方近照']))),2) for k,v in values.items() if k!='校方近照'}}
    record={'版本':VERSION,'输入SHA256':bases,'各部位':measures,'样线':rows,
            '读法':'按工程局部几何在 gym 原机位上投影，沿檐底横向和包边取 12 条线。各线按三维长度等距采样，对 8 位亮度作双线性插值，去均值，加 Hann 窗，在每米 2 至 11 个重复周期内取最大谱峰。统计包括全部样线。',
            '限制':'模型比例尺、透视配准和读图误差共同影响换算，无法确定真实板宽、生产规格与精确总数。阴影、图像压缩和欠采样会造成弱峰或倍频。幅值低的内侧一线也保留。近照用于调整排板与材质，不是独立检验。'}
    if save:
        sc=json.loads((ROOT/'reports/check_final.json').read_bytes())
        record['存档SHA256']=sc['重开存档SHA256']
        record['重开存档']=sc['致美楼排板']
        assert sc['致美楼排板']==json.loads((ROOT/'reports/check_detail.json').read_bytes())['致美楼排板']
        (ROOT/'reports/致美楼排板复核.json').write_text(json.dumps(record,indent=1,ensure_ascii=False,allow_nan=False),'utf8')
    return record


if __name__=='__main__':print(analyze()['各部位'])
