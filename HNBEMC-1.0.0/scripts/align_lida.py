"""立达楼与修业大道绿岛。旧全景底面回投，地面相机与校方照片交叉检查。"""
from pathlib import Path
import json,math
from site_sections import LIDA_FACE,LIDA_WIDTH,LIDA_AXIS as X, LIDA_TOP, LIDA_GRID, LIDA_PORCH, HE_XY, MOTTO_XY, BOOK_XY, WELCOME
from align_courts import solve,project
from site_sections import MOTTO_FACE,MOTTO_RIDGE,MOTTO_SHOULDER,HE_FACE,HE_CREST,HE_END
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]

def back(c,uv,h):
    # At the bottom of the cube, increasing image Y points toward face b.
    x,y,z,az=c
    a=math.radians(az)
    side,along=(np.asarray(uv)-400)*(z-h)/400
    return (x+along*math.cos(a)-side*math.sin(a),y+along*math.sin(a)+side*math.cos(a))

def view(c,pt,size):
    # Focal length for a 36 mm horizontal frame. The camera has no vertical
    # convergence for the near-level front photograph. Store the framing shift.
    x,y,z,az,pitch,lens,roll,shift=c
    a,b,t=np.deg2rad([az,pitch,roll])
    dx,dy,dz=np.asarray(pt)-c[:3]
    f=dx*math.cos(a)+dy*math.sin(a)
    r=dx*math.sin(a)-dy*math.cos(a)
    down=f*math.sin(b)-dz*math.cos(b)
    focal=size[0]*lens/36
    u,v=np.array([r,down])*focal/(f*math.cos(b)+dz*math.sin(b))
    return np.array([u*math.cos(t)-v*math.sin(t),v*math.cos(t)+u*math.sin(t)+size[0]*shift])+np.asarray(size)/2

def align():
    report=ROOT/'reports'
    c=json.loads((report/'球场与水塔方位复核.json').read_text('utf8'))['航拍拟合']['机位_XYZ_方位角']
    a,b,w=LIDA_GRID
    d,h,col,half=LIDA_PORCH
    x,y=HE_XY
    inscribed=HE_FACE
    # Pixel centres of the visible red brushwork in the full-resolution files.
    # The two oblique views obscure the loop on the right in some directions.
    def original(u,v):return u*860/2000,v*645/1499
    sx,sy=MOTTO_XY
    top=LIDA_TOP
    wall=96.65-LIDA_FACE
    aerial=[]
    for label,obs,level,point in [
        ('立达楼前禁停网格中心',(730,387),.05,(X,(a+b)/2)),
        ('和字景石上部',(707,365),1.67,(x-.316,y)),
        ('校训石靠西石脊',(625,404),2.12,(sx-.31,sy+.36))]:
        loc=back(c,obs,level)
        aerial.append(dict(地物=label,读图_px=obs,假设高程_m=level,反投影_m=np.round(loc,3).tolist(),
                           对照位置_m=np.round(point,3).tolist(),模型减反投影_XY_m=np.round(np.array(point)-loc,3).tolist()))
    # Front wall, grille, lettering, forward pillars and landscape features.
    front=[('字架中心',(X,wall-.035,top+1.337),(438,241)),('门额下方',(X,wall-.146,5.53),(438,418)),
           ('和字',inscribed,original(402.5,1336.5)),('红书页',(*BOOK_XY,.86),(631,590)),
           ('景石顶',HE_CREST,original(348,1257)),('景石右缘',HE_END,original(484,1387))]
    for s,k in [(-1,'左'),(1,'右')]:
        front.extend([(k+'檐角',(X+s*6.399,95.317,top+.104),(436.5+s*120.5,264)),
          (k+'门厅边',(X+s*LIDA_WIDTH/2,wall,12.716),(437.5+s*100.5,286)),
          (k+'上窗顶',(X+s*3.694,wall-.146,11.933),(438.5+s*67.5,301)),
          (k+'上窗台',(X+s*3.694,wall-.146,9.966),(438.5+s*67.5,336)),
          (k+'雨棚',(X+s*half,96.65-d,h),(434+s*67,438)),
          (k+'柱脚',(X+s*col,97.095-d,.127),(433.5+s*55.5,556)),
          (k+'近侧黄线',(X+s*w/2,a,.05),(423.5+s*87.5,637)),
          (k+'远侧黄线',(X+s*w/2,b,.05),(434+s*63,563))])
    marks=[
      ('校训石题字',MOTTO_FACE,(324,495)),
      ('石脊',MOTTO_RIDGE,(350,418)),
      ('右肩',MOTTO_SHOULDER,(459,469)),
      ('立字中心',(*WELCOME[:2],.674),(593,586)),
      ('立达楼字架中心',(X,wall-.035,top+1.337),(82,179)),
      ('右檐角',(X+6.399,95.317,top+.104),(169,212)),
      ('雨棚右缘',(X+half,96.65-d,h),(194,324)),
      ('和字',inscribed,(203*.43,945*.43)),
      ('景石顶',HE_CREST,(165*.43,893*.43)),('景石右缘',HE_END,(226*.43,982*.43)),
      ('知新楼转角',(-91.297,98.94,21.85),(422,196)),
      ('知新楼南翼西缘',(-83.5,95.24,19.09),(468,232)),
      ('知新楼南翼东缘',(-15.58,95.34,19.09),(1377*.43,611*.43))]
    side=[('石刻中点',MOTTO_FACE,(570,408)),('左肩',(sx-.61,sy+2.364,.61),(464,436)),
        ('右肩',MOTTO_SHOULDER,(755,384)),('石脊',MOTTO_RIDGE,(554,351)),
        ('石基左缘',(sx-.753,sy+2.397,.114),(463,461)),('石基右缘',(sx,sy-1.491,.168),(668,464)),
        ('导流线转角',(-161.34,67.393,.047),(200,573)),('右檐角',(X+6.399,95.317,top+.104),(169,273)),
        ('雨棚',(X+half,96.65-d,h),(198,354)),('立柱',(X+col,97.095-d,.127),(190,418)),
        ('和字',inscribed,(130.5,404)),('景石顶',HE_CREST,(115,382)),('景石右缘',HE_END,(138,418)),
        ('旗杆灯',(X+10.11,77.907,7.09),(360,333))]
    gate=[('左檐角',(X-6.399,95.317,top+.104),(500,154)),('门厅西边',(X-LIDA_WIDTH/2,wall,12.716),(525,182)),
          ('上窗',(X-3.694,wall-.146,11.933),(564,181)),('上窗台',(X-3.694,wall-.146,9.966),(564,222)),
          ('雨棚西角',(X-half,96.65-d,h),(536,274)),
          ('左柱脚',(X-col,97.095-d,.127),(556,455)),('右柱脚',(X+col,97.095-d,.127),(786,470)),
          ('左柱顶',(X-col,97.095-d,h-.826),(556,305)),('右柱顶',(X+col,97.095-d,h-.826),(787,283)),
          ('玻璃门左',(X-1.83,96.02,.49),(612,424)),('玻璃门右',(X+1.83,96.02,.49),(702,424)),
          ('和字',inscribed,(153.5,414)),('景石顶',HE_CREST,(127,360)),
          ('景石右缘',HE_END,(224,457)),('近侧黄线',(X-w/2,a,.05),(245,627))]
    rec={'说明':'旧全景 1_d 按篮球场中圈拟合的 90° 机位，将所选像素投至各自的假定高度。'
        '地面使用 47_r、48_b 方向及 2025 年校方照片。入口中心线取网格横向坐标与航拍初值，'
        '两者只用于估算。拼接、透视、近远地面高差、立面推估均会影响结果。列出的像面距离用于反复建模对照，无地面实测精度含义。',
        '入口X_m':X,'原入口X_m':-125.27,'网格与景石回投':aerial,'机位复核':{}}
    result={};views={}
    for key,title,obs,src,dims,init,weights in [
      ('lida','立达楼',front,'campus_photos/lida',(860,645),[X,60.79,7.75,90.7,0,24,0,.077],[5,5,10,1,3,5,10,48]),
      ('stone','校训石',marks,'campus_photos/stone',(860,645),[-165.17,55.61,4.81,30.002,.072,24.27,-.085,0],[18,16,44,10,15,13,17,2600]),
      ('stone_front','校训石西侧',side,'panoramas/47_r',(800,800),[-163.95,64.9,1.46,15.65,0,18,0,0],[10,11,68,5]),
      ('lida_gate','立达楼门廊与和字石',gate,'panoramas/48_b',(800,800),[-142.145,76.896,1.706,121.6,0,18,0,0],[21,25,77,5])]:
        with Image.open(ROOT/('references/'+src+'.jpg')) as img:size=img.size
        def pose(p):return np.r_[p,init[len(p):]]
        def resid(p):
            return np.r_[np.ravel([view(pose(p),pt,dims)-uv for name,pt,uv in obs]),(p-init[:len(p)])*weights]
        cc=pose(solve(resid,init[:len(weights)],7))
        views[key]=(cc,size)
        diffs=[]
        for name,pt,uv in obs:
            seen=np.array(uv)*np.asarray(size)/dims
            predicted=view(cc,pt,size)
            diffs.append(dict(地物=name,位置_m=np.round(pt,4).tolist(),读图_px=seen.round(2).tolist(),
                       投影_px=predicted.round(2).tolist(),偏差_px=round(float(np.linalg.norm(predicted-seen)),2)))
        rec['机位复核'][key]={'参考':'references/'+src+'.jpg','原图像素':size,'拟合点':diffs,
               '平均像面偏差_px':round(float(np.mean([e['偏差_px'] for e in diffs])),3)}
        t,r=np.deg2rad(cc[3:5])
        target=cc[:3]+np.array([40*math.cos(t),40*math.sin(t),40*math.tan(r)])
        result[key]=((title,cc[:3].round(6).tolist(),target.round(6).tolist(),float(cc[5])),
            dict(roll_degrees=float(cc[6]),shift_y=float(cc[7]),
                 kind='旧全景地面视角，按校训石、檐角和门柱估算' if len(weights)==4 else '按校方照片与建筑地物估算，航拍记录只作初值'))
        print('Lida',key,cc.round(4),rec['机位复核'][key]['平均像面偏差_px'])
    pairs=[]
    for label,old,pt in [('石脊',(sx,sy+.647,2.319),MOTTO_RIDGE),
                         ('右肩',(sx-.22,sy-2.531,1.655),MOTTO_SHOULDER)]:
        for key in ('stone','stone_front'):
            cc,size=views[key]
            r=next(n for n in rec['机位复核'][key]['拟合点']if n['地物']==label)
            pairs.append({'地物':label,'机位':key,'读图_px':r['读图_px'],'前一轮控制点_m':old,'本轮控制点_m':pt,
                '同机位前一轮偏差_px':round(math.dist(view(cc,old,size),r['读图_px']),3),'本轮偏差_px':r['偏差_px']})
    rec['校训石两照']={'特征':pairs,'说明':'依据正面全景 47_r 和校方近照估计石脊、右肩的位置。对比两组工程坐标在此次机位下的投影。不同角度下，轮廓切点随视线变化。石面起伏以手工放样为准。'}
    rock=[]
    for label,pt in [('和字',HE_FACE),('景石顶',HE_CREST),('景石右缘',HE_END)]:
        def error(q):
            return np.concatenate([view(cc,q,size)-next(t['读图_px'] for t in rec['机位复核'][key]['拟合点'] if t['地物']==label)
                             for key,(cc,size) in views.items()])
        v=solve(error,pt,4.7)
        rock.append(dict(特征=label,四向交会_m=v.round(4).tolist(),采用坐标_m=pt,
                         各图投影偏差_px=dict(zip(views,np.linalg.norm(error(pt).reshape(-1,2),axis=1).round(2).tolist()))))
    rec['和字石四向复核']={'特征':rock,'说明':'重新读取四张照片中红色题字的外接框中心，结合石脊和右端点检查可见石面。'
             '47_r 字迹局部被遮，右缘会随角度变化。按立达楼照片提取笔画，48_b 核对轮廓。'
             '48_b 上窗改读顶框和窗台横条。stone.jpg 的知新楼南翼东缘读取女儿墙与楼梯间交接处，原先误取了更高的楼梯间檐口。'}
    (report/'立达楼与校训石方位复核.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding='utf8')
    return result
if __name__=='__main__':align()
