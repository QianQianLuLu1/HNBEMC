"""Register the north-west exterior using the eave, curtain wall and stair returns.
Pixel readings are manual on the institution's 1499 by 1000 photograph.
This is single-view modelling, not a survey or a check against withheld data.
"""
import sys
from gym_geometry import *
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from PIL import Image
import numpy as np

def points():
    x,y=WALL_W,WALL_N
    nw=x-PROJECTION;front=y+PROJECTION
    dx=CX-DECK_X;dy=y+DECK_Y
    ht=soffit(y+.14)
    return [
      ('西北檐底',(lower_x(-14.2),lower_y(13),20.94),(718,81),1.8),
      ('东北檐底',(lower_x(49.2),lower_y(13),20.94),(261,554),1),
      ('西南檐底',(lower_x(-14.2),lower_y(-86),20.94),(1301,662),1),
      ('幕墙西北顶角',(x,y+.14,ht),(878,311),1.6),
      ('幕墙东北顶角',(WALL_E,y+.14,ht),(388,595),1.25),
      ('西翼压顶外角',(nw,front,15),(915,407),1.5),
      ('西翼压顶内角',(nw+WING_WIDTH,front,15),(669,511),1.3),
      ('东翼压顶外角',(2*CX-nw,front,15),(357,653),1.1),
      ('东翼压顶内角',(2*CX-nw-WING_WIDTH,front,15),(415,628),1),
      ('门额东端',(CX+SIGN_HALF,y+.25,SIGN_TOP),(449,630),.8),
      ('门额西端',(CX-SIGN_HALF,y+.25,SIGN_TOP),(653,548),.8),
      ('门廊西端',(dx,dy,BAL_TOP),(493,676),1.2),
      ('门廊东端',(2*CX-dx,dy,BAL_TOP),(248,730),.9),
      ('西梯转角',(dx-RUN,dy,BAL_TOP-2.64),(546,738),.8),
      ('西梯下口内侧',(dx-RUN,dy+LOWER_RUN,.065),(355,866),1.1),
      ('西梯下口外侧',(dx-RUN-STAIR_WIDTH,dy+LOWER_RUN,.065),(470,894),1.1),
      ('东梯下口外侧',(2*CX-dx+RUN+STAIR_WIDTH,dy+LOWER_RUN,.065),(144,822),.7),
      ('花坛切角',(*NW_GARDEN[4],.07),(973,955),.9),
      ('花坛北缘',(*NW_GARDEN[1],.07),(640,940),.6),
      ('消防栓底座',(*NW_HYDRANT,.27),(1012,925),.8)]

def project(c,xyz):
    a,b,roll=np.deg2rad([c[3],c[4],c[6]])
    fwd=np.array([cos(a),np.sin(a),0]);up=np.array([0,0,1])
    R=np.array([np.cross(fwd,up),fwd*np.sin(b)-up*cos(b),fwd*cos(b)+up*np.sin(b)])
    q=(xyz-c[:3])@R.T
    pix=q[:,:2]/q[:,2:]*1499*c[5]/36
    return pix@np.array([[cos(roll),np.sin(roll)],[-np.sin(roll),cos(roll)]])+[749.5,500]

def check_bay_layout(cam,ground):
    """Independently recompute the common-pitch layout; no extra points in the fit."""
    observed=np.array([uv for _,_,uv in ground[:8]],float)
    initial=np.array([-9.36,7.48,17.617,0,.668,14.96])
    def residual(t):
        start,pitch,y,dy,dx,y1=t
        world=np.array([(start+pitch*(i//2)+(dx if i%2 else 0),
                        (y if i%2==0 else y1)+dy*(i//2),.073) for i in range(8)])
        prior=(t-[-9.45,7.38,17.64,.0,.6,14.95])*[.78,.78,.27,17,.74,.31]
        return np.r_[(project(cam,world)-observed).ravel(),prior]
    t=initial.copy()
    for i in range(28):
        err=residual(t)
        jac=np.column_stack([(residual(t+d*1e-5)-err)/1.e-5 for d in np.eye(6)])
        w=(1+(err/3.5)**2)**(-.25)
        step=np.linalg.lstsq(jac*w[:,None],err*w,rcond=None)[0]
        t-=step
        if np.linalg.norm(step)<1.e-8:break
    (x,y),(a,b)=NORTH_BAYS[1:3]
    u,v=front_mark(x)
    actual=np.array([x,a-x,y,b-y,u-x,v])
    dev=float(np.max(np.abs(actual-t)))
    if dev>.001:
        raise ValueError('北侧白线几何与相机不符。请复核 gym_geometry.py 的起点、节距和两条平行线。')
    return {'参数顺序':'起点X、节距X、北线起点Y、每格Y增量、两行X错距、南线起点Y，单位米',
            '八点重算参数':t.round(6).tolist(),'工程参数':actual.round(6).tolist(),
            '最大参数差_m':round(dev,6),
            '白线八点平均差_px':round(float(np.linalg.norm(residual(actual)[:16].reshape(-1,2),axis=1).mean()),4)}

def align():
    with Image.open(ROOT/'references/campus_photos/gym.jpg') as photo:
        assert photo.size==(1499,1000)
        exif=photo.getexif().get_ifd(34665)
        focal=exif.get(41989,16)
    corners=quadrilateral()
    rows=points()
    xyz=np.array([[*mapped(corners,*(inner(x,y) if i>=3 else (x,y))),z]for i,(_,(x,y,z),_,_) in enumerate(rows)])
    upper=np.array([[*mapped(corners,x,y),20.94+DEPTH]for x,y in [(-14.2,13),(49.2,13),(-14.2,-86)]])
    weights=np.array([q[3] for q in rows])[:,None]
    uv=np.array([q[2] for q in rows])
    def residual(c):
        # Penalise implausible eye level, focal length and sensor roll.
        hi=project(c,upper)
        direction=hi[1:]-hi[0]
        frame=hi[0,0]-hi[0,1]*direction[:,0]/direction[:,1]
        return np.r_[((project(c,xyz)-uv)*weights).ravel(),(c[2]-1.57)*36,(c[5]-focal)*18,c[6]*5,
                     frame-[677,764],(hi[1:]-[[249,523],[1310,646]]).ravel()]
    c=np.array([-21.71,18.56,1.657,-44.22,25.8,15.85,1.78])
    for i in range(45):
        err=residual(c)
        jac=np.column_stack([(residual(c+d*1e-5)-err)/1e-5 for d in np.eye(7)])
        weight=(1+(err/10)**2)**(-.25)
        step=np.linalg.lstsq(jac*weight[:,None],err*weight,rcond=None)[0]
        c-=step
        if np.linalg.norm(step)<1e-8:break
    fit=project(c,xyz)
    error=np.linalg.norm(uv-fit,axis=1)
    assert 14.8<c[5]<17.3 and 1.1<c[2]<2.25 and error.mean()<18
    az,pitch=np.deg2rad(c[3:5])
    target=c[:3]+30*np.array([cos(az),np.sin(az),np.tan(pitch)])
    hi=project(c,upper);dv=hi[1:]-hi[0]
    intercepts=hi[0,0]-hi[0,1]*dv[:,0]/dv[:,1]
    record={'照片':'references/campus_photos/gym.jpg','原图像素':[1499,1000],'等效焦距_mm':focal,
       '方法':'读出三个檐角、幕墙、砖翼、门额、折梯、花坛与消防栓。屋面按底图四角映射，参考照片推估墙面退距与台阶尺寸，'
           '补充全景30东、西侧梯段轮廓推定构件尺寸，再以稳健加权最小二乘拟合位置、偏航、仰角、焦距和横滚。相机方位自工程 X 轴向 Y 轴为正。',
       '假设_米':{'北面檐底至幕墙':round(lower_y(13)-inner(WALL_W,WALL_N)[1],3),
                '西面檐底至幕墙':round(inner(WALL_W,WALL_N)[0]-lower_x(-14.2),3),
                '斜檐水平挑出':FLARE,'檐带垂高':DEPTH,'入口平台进深':round(DECK_Y*SCALE_Y,3),
                '折梯上段水平长度':round(RUN*SCALE_X,3),'折梯下段水平长度':round(LOWER_RUN*SCALE_Y,3),'楼梯宽度':round(STAIR_WIDTH*SCALE_X,3),'门廊顶面':BAL_TOP},
       '屋面辅助约束':{'远端上檐读图点_px':[[249,523],[1310,646]],'远端上檐投影_px':hi[1:].round(2).tolist(),
                      '照片上边框与左右檐线交点_x_px':[677,764],'拟合两端上角连线的交点_x_px':intercepts.round(2).tolist(),
                      '说明':'按上檐直线近似，波浪长边略有弯曲。只作辅助，不计入 20 点误差统计。'},
       '相机_XYZ_方位角_仰角_焦距_横滚角':c.round(6).tolist(),
       '点数':len(rows),'平均像面偏差_px':round(float(error.mean()),3),'最大像面偏差_px':round(float(error.max()),3),
       '同图拟合记录':[{'位置':v[0],'工程XYZ_m':x.round(4).tolist(),'读图点_px':list(v[2]),
                 '投影点_px':p.round(2).tolist(),'偏差_px':round(float(e),2)}for v,x,p,e in zip(rows,xyz,fit,error)],
       '限制':'同一张照片同时用于建筑推定和相机拟合，点位存在遮挡和读数误差。未校正镜头畸变，不能作为独立检验或现场精度证据。'
            '另一端入口与被遮挡的立面按同类构件补全。仅调整 REF_gym，对照用 CAM_04 保持原工程设置。'}
    ground=[]
    for (x,y),left,right in zip(NORTH_BAYS[1:5],[(24,950),(24,891),(24,866),(24,850)],
                                [(284,928),(200,883),(160,863),(126,849)]):
        for name,xy,uv in [('北线交点',(x,y),left),('南线交点',front_mark(x),right)]:
            ground.append((name+str(len(ground)//2+1),(*xy,.073),uv))
    ground.append(('绿岛外井盖',(*NORTH_COVER,.08),(807,954)))
    projected=project(c,np.array([pt for name,pt,uv in ground]))
    extra=[(*NORTH_BAYS[-1],.073),(*front_mark(NORTH_BAYS[-1][0]),.073)]
    obs=np.array([[24,841],[114,841]])
    pre=project(c,np.array(extra))
    record['北广场铺装']={'用途':'依据 20 点机位解算及前四对白线交点估计铺装。两行平行，采用统一节距，断口后按相同节距推定。井盖按中心回投。角部绿岛仅更新照片所见的西北侧。',
         '铺装拟合':'将 8 个白线交点换算为投影像素，按约 3.5 px 的稳健权重调整起点、节距、斜率、两行纵向位置和横向错距。断口远端按原片回投估计。',
         '白线参数复算':check_bay_layout(c,ground),
         '白线间距_X_m':NORTH_PITCH,'白线断口_X范围_m':[NORTH_BAYS[-1][0],FAR_BAYS[0][0]],
         '近端断口外推复核':{'说明':'把前四对交点的节距向东延伸一格，与近端两处白线收头另行比较。不计入实景精度统计。',
            '读图点_px':obs.tolist(),'投影点_px':pre.round(3).tolist(),
            '各点偏差_px':np.linalg.norm(pre-obs,axis=1).round(3).tolist()},
         '对照点':[dict(目标=name,位置_m=pt,读图_px=uv,投影_px=q.round(2).tolist(),类别='另取地面细部，参与铺装定位')
                 for (name,pt,uv),q in zip(ground,projected)]}
    # The first three base mouldings at the east end are visible in order.
    # Compare consecutive supports across one fixed span and camera.
    marks=np.array([(255,805),(294,808),(348,812)])
    options={}
    for n in (4,5,6,7):
        piers=np.array([[*mapped(corners,*inner(CX+PIER_HALF*(1-2*i/(n-1)),WALL_N+DECK_Y+.013)),PIER_BELT] for i in range(3)])
        uv=project(c,piers)
        options[n]=round(float(np.linalg.norm(uv-marks,axis=1).mean()),3)
        if n==4:
            row=[dict(目标='东起第'+str(i+1)+'根石柱腰线',位置_m=p.round(5).tolist(),读图_px=obs.tolist(),
                      投影_px=q.round(2).tolist(),类别='另取柱腰，参与柱距估计')
                 for i,(p,q,obs)in enumerate(zip(piers,uv,marks))]
    assert min(options,key=options.get)==4
    record['门廊柱距']={'依据':'gym.jpg 从东侧起连续可见三根石柱的腰线。固定机位、柱列总跨度与腰线高度，比较四至七柱等间距假设。'
              '采用四柱三开间，西端柱被棕榈遮挡，南门柱列、柱宽和腰线标高为推定。全景 45_b 局部被树遮挡，仅辅助判断开间疏密。',
          '假设柱数与平均偏差_px':options,'对照点':row}
    (ROOT/'reports/致美楼照片拟合.json').write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf8')
    print('Gym camera',c.round(4),round(error.mean(),2),'px')
    return c[:3].round(6).tolist(),target.round(6).tolist(),round(float(c[5]),6),round(float(c[6]),6)
if __name__=='__main__':align()
