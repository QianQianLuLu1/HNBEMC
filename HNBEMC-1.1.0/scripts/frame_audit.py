"""Second image check on complete frames. Do not choose individual swatches here.
No registration, sky mask, exposure changes, camera optimisation or refitting.
"""
from pathlib import Path
from collections import defaultdict
import math, statistics, csv, json
from appearance import ROOT, Image, np, xyzlab, de00, selftest
from release_compare import data,table

R=ROOT/'reports'
CELLS=20

def pixels(path,size):
    with Image.open(ROOT/path) as im:
        if list(im.size)!=list(size):raise ValueError((path,im.size,size))
        return np.asarray(im.convert('RGB'))

def cells(image,x,y):
    # Average all encoded RGB samples, without interpolation at the edges.
    sums=np.add.reduceat(np.add.reduceat(image,y[:-1],axis=0,dtype=np.float64),x[:-1],axis=1)
    colors=sums/(np.diff(y)[:,None,None]*np.diff(x)[None,:,None])
    return [xyzlab(v) for v in colors.reshape(-1,3)]

def compare(row,boxes,tiles=None):
    x,y=[np.rint(np.linspace(0,n,CELLS+1)).astype(int)for n in row['幅面']]
    ref=pixels(row['原片'],row['幅面'])
    lab=cells(ref,x,y)
    mask=np.array([not any(x[j]<b[2] and x[j+1]>b[0] and y[i]<b[3] and y[i+1]>b[1] for b in boxes)
              for i in range(CELLS)for j in range(CELLS)])
    if tiles is not None:
        import hashlib
        entry=tiles[row['机位']]={'x':x.tolist(),'y':y.tolist(),
            'sha':{tag:hashlib.sha256((ROOT/row[key]).read_bytes()).hexdigest()
                   for tag,key in [('photo','原片'),('old','前版'),('new','本版')]}}
    row['取样框外整格']=int(mask.sum())
    assert row['取样框外整格']>0
    for k in ('前版','本版'):
        im=pixels(row[k],row['幅面'])
        value=np.array([de00(a,b)for a,b in zip(lab,cells(im,x,y))])
        if tiles is not None:
            entry['a' if k=='前版' else 'b']=np.rint(value*10000).astype('int64').tolist()
        row[k+'整图格均色差']=round(float(value.mean()),6)
        row[k+'框外格均色差']=round(float(value[mask].mean()),6)
        # Per-channel absolute error on all pixels, on the unscaled image.
        row[k+'RGB平均绝对差']=round(float(np.abs(np.subtract(im,ref,dtype=np.int16)).mean()),6)
    return row

def summary(rows):
    def mean(key):return round(statistics.fmean(r[key]for r in rows),5)
    out={'方向数':len(rows),'完整格数':len(rows)*CELLS*CELLS,'框外格数':sum(r['取样框外整格'] for r in rows)}
    for kind in ('整图格均色差','框外格均色差','RGB平均绝对差'):
        a,b=[mean(s+kind)for s in ('前版','本版')]
        n=sum(r['前版'+kind]>r['本版'+kind] for r in rows)
        m=sum(r['前版'+kind]<r['本版'+kind] for r in rows)
        out[kind]={'1.0.0':a,'1.1.0':b,'下降%':round((a-b)*100/a,3),'下降持平升高':[n,len(rows)-n-m,m]}
    return out

def repetition(row):
    """Dominant periods in two unobstructed sections of the dais fascia."""
    import hashlib
    def peak(q):
        # Remove each line's mean separately to suppress the broad lighting
        # gradient, window in space, then average power across parallel lines.
        values=q-q.mean(axis=1,keepdims=True)
        width=values.shape[1]
        n=max(2048,4*width)
        power=(abs(np.fft.rfft(values*np.hanning(width),n=n))**2).mean(axis=0)
        freq=np.fft.rfftfreq(n)
        idx=np.flatnonzero((freq>=1/20)&(freq<=1/3)&(power>np.roll(power,1))&(power>=np.roll(power,-1)))
        if len(idx)<2 or not power[idx].max()>0:raise ValueError('西看台纹理频谱不足')
        peaks=idx[np.argsort(-power[idx])[:3]]
        return [{'周期_px':round(float(1/freq[k]),4),'相对能量':round(float(power[k]/power[peaks[0]]),5)}
                for k in peaks]
    boxes=[[8,386,475,419],[773,388,1234,416]]
    details={}
    for key in ('原片','前版','本版'):
        band=pixels(row[key],row['幅面']).mean(axis=2)
        pairs=[]
        for x,y,a,b in boxes:
            tile=band[y:b,x:a]
            pairs.append({'横向':peak(tile),'竖向':peak(tile.T)})
        details[key]={'来源':row[key],'SHA256':hashlib.sha256((ROOT/row[key]).read_bytes()).hexdigest(),
                      '左及右':pairs}
    for key in ('前版','本版'):
        details[key]['四处主峰周期平均绝对差_px']=round(statistics.fmean(
           abs(x[d][0]['周期_px']-y[d][0]['周期_px']) for d in ('横向','竖向')
           for x,y in zip(details['原片']['左及右'],details[key]['左及右'],strict=True)),5)
    return {'机位':row['机位'],'原幅面':row['幅面'],'两框左上及右下_px':boxes,'频谱':details,
            '方法':'台口左、右两段按原像素取 RGB 均值，矩形不含右及下边界。逐行或逐列去均值、加 Hann 窗，对平行扫描线的频谱功率取均值。列出 3 至 20 像素内能量最大的至多三个局部峰，第一峰用于差值。',
            '限制':'同一原片用于选材与复查。灰缝亮度、压缩、透视和倍频均可改变主峰，频谱只估计可见重复周期，不能据此确定实际砖规格。取样不计入照片定位或色差点数。'}


def run(save=True):
    selftest()
    crops=defaultdict(list)
    for x in table('材质照片色差.csv'):crops[x['机位']].append(json.loads(x['取样矩形_px']))
    from appearance import PATCHES
    assert {k:len(v)for k,v in crops.items()}=={k:len(v[1])for k,v in PATCHES.items()}
    shots=data('data/photo_poses.json')
    extra=data('reports/补充视角/机位.json')
    moves=data('reports/版本精度对比.json')['分方向']
    rows=[];tiles={}
    for k,p in shots.items():
        row={'机位':k,'名称':p['title'],'组别':'校色原片' if k in crops else '其他原片',
             '机位改动':moves[k]['机位改动'],'幅面':p['size'],'原片':p['path'],
             '前版':'assets/v100/REF_'+k+'.png','本版':'reports/实拍复核/REF_'+k+'.png'}
        rows.append(compare(row,crops.get(k,[]),tiles))
    for v in extra:
        k=v['key']
        row={'机位':k,'名称':v['title'],'组别':'同站补充','机位改动':False,
             '幅面':[800,800],'原片':v['path'],'前版':'assets/v100/EX_'+k+'.png','本版':'reports/补充视角/EX_'+k+'.png'}
        rows.append(compare(row,[],tiles))
    assert len(rows)==len(set(r['原片'] for r in rows))==77
    group={k:summary([r for r in rows if r['组别']==k]) for k in ('校色原片','其他原片','同站补充')}
    group['未设取色区']=summary([r for r in rows if r['组别']!='校色原片'])
    group['未设取色区且同机位']=summary([r for r in rows if r['组别']!='校色原片' and not r['机位改动']])
    group['全部']=summary(rows)
    out={'口径':'不同于固定取色区。每一幅按宽和高各等分 20 格，边界取最近整数。格内 sRGB 各通道取均值，按 D65 转 CIELAB 计算 ΔE₀₀。框外统计剔除与取色区有交集的整格。另对原分辨率全部像素计算 RGB 三通道绝对差的均值（0 至 255）。先按图平均，再按方向等权，无配准、调色、遮罩或离群剔除。',
         '限制':'大面积天空、车辆、人物、遮挡、植被、构件错位及季节和光照均进入统计。未设取色区的方向仍可能用于建模、形态或相机调整。方向之间可同站。指标只描述画面颜色对应，不能单独检验材质或实地准确率。',
         '分组':group,'整图格均色差增加方向':[r['机位']for r in rows if r['本版整图格均色差']>r['前版整图格均色差']]}
    out['西看台台口纹理']=repetition(next(r for r in rows if r['机位']=='stand_front'))
    out['逐格说明']='每图沿纵横各分 20 格，按行从左至右、由上而下记录。x 和 y 为原图像素边界，右边与下边不计入。a、b 为前后两版相对原片的 ΔE₀₀ 乘 10000 四舍六入五取偶后的整数。逐图表和全幅均值使用取整前的数值。'
    out['逐格数据']=tiles
    if save:
        (R/'全幅颜色复查.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n','utf8')
        with (R/'全幅颜色逐图.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    return out

if __name__=='__main__':
    result=run()
    print('FRAMES',len(result['逐格数据']),json.dumps(result['分组']['全部'],ensure_ascii=False))
