"""Like-for-like image patches. D65 sRGB and CIEDE2000, kL=kC=kH=1.
No per-image histogram or white-balance fitting. Rectangles are manually
chosen on the published photographs and held fixed for both file versions.
"""
from pathlib import Path
import csv,json,sys,math
from math import cos,sin,atan2,sqrt,hypot,radians as rad,degrees as deg,exp
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
from PIL import Image

from sample_areas import PATCHES

def xyzlab(rgb):
    a=np.asarray(rgb,dtype=float)/255
    c=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    x,y,z=(np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],
                  [.0193339,.119192,.9503041]])@c)/[.95047,1.,1.08883]
    def f(x):return x**(1/3) if x>(6/29)**3 else (29/6)**2*x/3+4/29
    return (116*f(y)-16,500*(f(x)-f(y)),200*(f(y)-f(z)))

def de00(a,b):
    L1,a1,b1=a;L2,a2,b2=b
    def term(c):return sqrt(c**7/(c**7+25.**7))
    g=(1-term((hypot(a1,b1)+hypot(a2,b2))*.5))*.5
    x1=a1*(1+g);x2=a2*(1+g)
    c1,c2=hypot(x1,b1),hypot(x2,b2)
    h1,h2=deg(atan2(b1,x1))%360,deg(atan2(b2,x2))%360
    d=h2-h1
    if c1*c2==0:dh=0.;h=h1+h2
    elif abs(d)<=180:dh=d;h=(h1+h2)/2
    else:
        dh=d-360 if d>0 else d+360
        h=(h1+h2+360 if h1+h2<360 else h1+h2-360)/2
    C=(c1+c2)/2
    T=1-.17*cos(rad(h-30))+.24*cos(rad(2*h))+.32*cos(rad(3*h+6))-.20*cos(rad(4*h-63))
    l=((L1+L2)/2-50)**2
    lterm=(L2-L1)/(1+.015*l/sqrt(20+l))
    cterm=(c2-c1)/(1+.045*C)
    hterm=2*sqrt(c1*c2)*sin(rad(dh/2))/(1+.015*C*T)
    rt=-2*term(C)*sin(rad(60*exp(-((h-275)/25)**2)))
    return float(sqrt(lterm*lterm+cterm*cterm+hterm*hterm+rt*cterm*hterm))

def selftest():
    for x,y,d in [([50,2.6772,-79.7751],[50,0,-82.7485],2.0425),
                  ([50,3.1571,-77.2803],[50,0,-82.7485],2.8615),
                  ([50,0,0],[50,-1,2],2.3669),
                  ([50,2.49,-.001],[50,-2.49,.0011],7.2195),
                  ([50,2.5,0],[73,25,-18],27.1492)]:
        assert abs(de00(x,y)-d)<.00008,(x,y,d,de00(x,y))
        assert abs(de00(y,x)-d)<.00008
    assert math.dist(xyzlab([255,255,255]),[100,0,0])<.0001
def med(p):
    y=p.astype(float)@[.2126,.7152,.0722]
    dy,dx=np.gradient(y)
    return np.median(p.reshape(-1,3),axis=0).tolist(),float(np.std(y)),float(np.mean(np.hypot(dx,dy)))
def measure(new='实拍复核',save=False,keys=None):
    selftest()
    source=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
    rows=[]
    for key,(size,patches) in PATCHES.items():
        if keys and key not in keys:continue
        files=[ROOT/source[key]['path'],ROOT/'assets/v100'/('REF_'+key+'.png'),ROOT/'reports'/new/('REF_'+key+'.png')]
        if not files[2].exists() and not save:files[2]=files[1]
        ims=[]
        for f in files:
            with Image.open(f)as im:
                if save:assert list(im.size)==source[key]['size'],(f,im.size)
                ims.append(np.asarray(im.convert('RGB')))
        for label,*xy in patches:
            samples=[]
            for v in ims:
                a,b,c,d=[round(val*v.shape[1]/size)for val in xy]
                assert a>=0 and b>=0 and c<=v.shape[1] and d<=v.shape[0]
                samples.append(med(v[b:d,a:c,:]))
            labs=[xyzlab(q[0])for q in samples]
            old,cur=(de00(labs[0],p)for p in labs[1:])
            row={'机位':key,'区域':label,'原片':source[key]['path'],'取样矩形_px':json.dumps([a,b,c,d]),
                 '前版色差':round(old,4),'本版色差':round(cur,4),'减少':round(old-cur,4)}
            for k,(rgb,contrast,hf)in zip(('实拍','前版','本版'),samples):
                row[k+'中位RGB']=json.dumps(rgb)
                row[k+'亮度标准差']=round(contrast,3);row[k+'平均亮度梯度']=round(hf,3)
            rows.append(row)
    def group(samples):
        info={'区域数':len(samples),'色差下降':sum(s['减少']>0 for s in samples),'升高':sum(s['减少']<0 for s in samples)}
        mean=lambda seq:round(float(np.mean(seq)),4)
        for label in ('前版','本版'):
            info[label+'CIEDE2000均值']=mean([s[label+'色差']for s in samples])
            info[label+'明暗对比偏差']=mean([abs(s[label+'亮度标准差']-s['实拍亮度标准差'])for s in samples])
            info[label+'梯度偏差']=mean([abs(s[label+'平均亮度梯度']-s['实拍平均亮度梯度'])for s in samples])
        return info
    info={'全部':group(rows),'分组':{k:group([s for s in rows if s['机位']==k]) for k in PATCHES if any(s['机位']==k for s in rows)},
        '定义':'按 6 张图集照片和 2 个西门全景面的固定矩形，取每通道中位 sRGB，转换至 D65 的 CIELAB，计算 CIEDE2000，三项权重均为 1。等权平均。另列 0–255 编码亮度标准差及每像素亮度梯度均值相对原图的绝对差。使用 5 对 Sharma 等人公开检验色样核对色差公式。',
        '限制':'取样区用于材质校正与内部观感复查。矩形区域名指照片中的主要内容，局部可能包含相邻构件。成图包含光照、遮挡、照片曝光、景深和不同时期植被差异。结果不能推断现场反射率或证明测绘与纹理验收合格。照片只作对照，未将画面中的人物和车辆烘焙在模型上。'}
    for group_name,picks in [('原六处',False),('西门双面',True)]:
        part=[r for r in rows if (r['机位']in ('gate_crest','gate_west'))==picks]
        if part:info[group_name]=group(part)
    if save:
        with (ROOT/'reports/材质照片色差.csv').open('w',encoding='utf-8-sig',newline='')as fp:
            w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
        (ROOT/'reports/材质照片色差.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
    return info,rows
if __name__=='__main__':print(measure(save=True)[0])
