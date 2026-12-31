"""Photo observations. All values use upper-left image pixels and local metres.
Separate original fixed poses, calibrated poses and coordinates derived from the scene.
A check point is NEVER used to estimate the camera. Do not turn a bearing-only
observation into an extra 2-D point. Retain unfavourable residuals in the report.
"""
import json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
from math import sin,cos,radians,degrees,atan2,hypot,dist
from projection_audit import expected
from align_courts import solve
from site_sections import *
import gym_geometry as gym
ROOT=Path(__file__).resolve().parents[1]
def read(name):return json.loads((ROOT/name).read_text('utf8'))
def output(name,d):(ROOT/name).write_text(json.dumps(d,indent=1,ensure_ascii=False),'utf8')
def records():return {b['id']:b for b in read('data/buildings.json')}
class Wall:
    """Same clockwise outward distance convention as the Blender wall kit."""
    def __init__(self,b,i):
        pts=b['points']
        self.a=pts[i]
        x,y=pts[(i+1)%len(pts)]
        dx=x-self.a[0];dy=y-self.a[1]
        self.L=hypot(dx,dy);self.c=dx/self.L;self.s=dy/self.L
    def __call__(self,u,d,z):
        return (self.a[0]+self.c*u+self.s*d,self.a[1]+self.s*u-self.c*d,z)

def cube30(b):
    pts=gym.quadrilateral()
    def inner(x,y,z):return (*gym.mapped(pts,*gym.inner(x,y)),z)
    def ext(x,y,z):return (*gym.mapped(pts,x,y),z)
    rows=[]
    for s,side in ((-1,'b'),(1,'r')):
        c=gym.CX
        x=c+s*31.7
        y=gym.WALL_N
        edge=c+s*(gym.HALF_WIDTH+gym.PROJECTION)
        end=y+gym.DECK_Y
        t=c+s*gym.DECK_X
        def take(name,xyz,west,east,kind='fit'):rows.append((side,name,xyz,west if s<0 else east,kind))
        take('挑檐顶角',ext(x,13,20.94+gym.DEPTH),(487,135),(301,153))
        take('檐底角',ext(gym.lower_x(x),gym.lower_y(13),20.94),(462,170),(324,185),'check')
        take('玻璃上角',inner(c+s*gym.HALF_WIDTH,y+.14,gym.soffit(y+.14)),(364,217),(420,225))
        take('砖翼外角',inner(edge,y+gym.PROJECTION,15),(385,274),(401,282))
        take('砖翼内角',inner(edge-s*gym.WING_WIDTH,y+gym.PROJECTION,15),(253,240),(512,250))
        take('门廊石角',inner(t,end,gym.BAL_TOP),(300,332),(464,336))
        take('折梯外脚',inner(t+s*(gym.RUN+gym.STAIR_WIDTH),end+gym.LOWER_RUN,.065),(471,420),(316,417),'detail')
        take('首根石柱脚',inner(c+s*gym.PIER_HALF,end,.114),(282,423),(481,423))
        take('门额上方深色格栅转角',inner(c+s*gym.SIGN_HALF,y+.25,gym.SIGN_TOP+1.497),(218,218),(548,229),'detail')
    # The two other faces share the solution above. Their new points are
    # ground-detail observations only. No kerb or drainage point steers a lens.
    from plaza_stations import BAMBOO_EDGE,WEST_EDGE,GRATES
    for j,uvs in enumerate([[(647,632),(726,626),(763,657),(682,664)],
                            [(142,515),(181,511),(194,521),(158,528)]]):
        for i,(xy,uv) in enumerate(zip(GRATES[j],uvs)):
            rows.append(('f',('近' if j==0 else '远')+'篦框角 '+str(i+1),(*xy,.068),uv,'detail'))
    for i,uv in [(6,(625,598)),(7,(492,593)),(9,(331,561)),(10,(252,526)),(11,(188,501))]:
        rows.append(('f','竹丛花池路缘 '+str(i),(*BAMBOO_EDGE[i],.06),uv,'detail'))
    for i,uv in [(4,(85,539)),(3,(162,530)),(2,(275,505)),(1,(346,490)),(0,(439,462))]:
        rows.append(('l','西花池弧脚 '+str(i+1),(*WEST_EDGE[i],.06),uv,'detail'))
    return rows

def cube55(b):
    from gate_stations import world
    g=Wall(b[677620789],-1)
    u,w,d,top=GUANG_PORCH
    o=Wall(b[645821111],0)
    z=o.L/2
    rows=[
        ('r','檐口东端',g(0,.20,21.17),(174,96),'fit'),
        ('r','三层白带东端',g(0,.04,11.392),(174,247),'fit'),
        ('r','二层白带东端',g(0,.04,7.559),(174,304),'check'),
        ('r','雨棚左上',g(u-w,d+.09,top),(281,301),'fit'),
        ('r','雨棚右上',g(u+w,d+.09,top),(550,282),'fit'),
        ('r','东柱柱头',g(u-w+.974,d-.584,4.61),(322,342),'check'),
        ('r','西柱柱头',g(u+w-.974,d-.584,4.61),(524,332),'check'),
        ('r','五层左连窗',g(6.58,.068,17.075),(265,143),'fit'),
        ('r','五层第四窗',g(23.69,.068,17.075),(570,84),'fit'),
        ('r','四层第五窗',g(28.09,.068,13.239),(673,143),'check'),
        ('l','博达楼门额中轴',o(z,3.123,4.632),(497,380),'fit'),
        ('l','博达楼门脚中轴',o(z,2.87,.488),(495,411),'check'),
        ('l','博达楼檐口西端',o(-.463,.827,11.463),(344,334),'fit'),
        ('l','西门背面北角',world((-356.024,75.67,7.686)),(231,357),'fit'),
        ('l','西门门楣下口',world((-356.024,75.67,5.315)),(231,376),'check')]
    from plaza_stations import GUANG_BOX,GUANG_LAWN,GUANG_SAGO,GUANG_PAVING,border
    rows.extend([
        ('r','苏铁新叶冠心',(*GUANG_SAGO[:2],2.204),(235,352),'detail'),
        ('b','草坪与西车道交点',(*GUANG_LAWN,.137),(485,544),'detail'),
        ('f','果皮箱底座',(*GUANG_BOX,.093),(542,454),'mobile'),
        ('f','果皮箱盖',(*GUANG_BOX,1.1025),(541,420),'mobile')])
    for i,(a,uv) in enumerate([(-1.9777,(33,765)),(-2.1142,(345,615)),(-2.2534,(493,557))]):
        rows.append(('b','深色卵石外弧 '+str(i+1),border(GUANG_PAVING[2]-.078,a,.112,1),uv,'detail'))
    for side,points in [('f',[(-1.3036,(445,501)),(-1.4841,(452,539)),(-1.5832,(437,574)),
                             (-1.7094,(391,654)),(-1.8087,(300,798))]),
                        ('l',[(-2.5224,(180,520)),(-2.118,(269,686)),(-2.0298,(372,785))])]:
        for i,(a,uv) in enumerate(points):
            rows.append((side,'石带压边 '+str(i+1),border(GUANG_PAVING[1]+.032,a),uv,'detail'))
    return rows

def local56():
    from gate_stations import (GATE_SOUTH,GOLD_LINE,SOUTH_PYLON,WATCH_END,
                               SPOTS,LAMP_X,CREST_X,CREST_Y,CREST_Z,CREST_NORTH,CREST_SOUTH,RISE)
    CREST_LOW,CREST_HIGH,CREST_Z=10.186,11.39,CREST_Z-RISE
    LAMP_Z=8.155
    p=-359.275
    rows=[
       ('r','北端门楣上口',(p,75.67,7.686),(347,292),'fit'),
       ('r','北端门楣下口',(p,75.67,5.315),(347,334),'fit'),
       ('r','北门柱左下',(-358.85,68.96,.113),(482,429),'check'),
       ('r','北门柱轴顶',(-358.85,68.57,5.315),(491,322),'fit'),
       ('r','南门柱轴顶',(-358.85,SOUTH_PYLON,5.315),(733,307),'fit'),
       ('r','值班室檐口',(-361.07,WATCH_END,4.52),(405,341),'check'),
       ('b','校徽中心',(CREST_X-.135,CREST_Y,CREST_Z),(117,209),'fit'),
       ('b','徽墙顶部左侧',(CREST_X,CREST_NORTH,CREST_LOW),(80,180),'fit'),
       ('b','徽墙顶部右侧',(CREST_X,CREST_SOUTH,CREST_HIGH),(149,180),'check'),
       ('b','门楣南端顶',(p,GATE_SOUTH,7.686),(222,285),'fit'),
       ('b','门楣南端底',(p,GATE_SOUTH,5.315),(222,326),'check'),
       ('b','南端装饰带下口',(-359.346,53.98,.194),(148,429),'fit')]
    for i,(u,v) in enumerate([(406,306),(432,303),(457,300),(488,296),(526,292),(566,285),(604,281),(656,275),(709,268),(768,261)]):
        rows.append(('r','门额字心 '+str(i+1),(-359.378,GOLD_LINE[i],6.498),(u,v),'check' if i%2 else 'fit'))
    for i,uv in enumerate([(397,263),(448,257),(535,238),(627,224),(739,206),(75,223)]):
        rows.append(('r' if i<5 else 'b','门额灯具 '+str(i+1),
             (LAMP_X,SPOTS[i],LAMP_Z+.029*math.cos(i*1.21)),uv,'detail'))
    for i,uv in [(10,(33,265)),(11,(84,276))]:
        rows.append(('b','门额字心 '+str(i+1),(-359.378,GOLD_LINE[i],6.498),uv,'detail'))
    return rows

def cube56(b):
    from gate_stations import world,RISE,FACE_Y,LIFT,GROUND
    out=[]
    for side,name,(x,y,z),uv,mode in local56():
        if '徽' in name:z+=RISE
        if '装饰带' in name:y=FACE_Y
        if '灯具' in name:z+=LIFT
        if name=='北门柱左下':z=GROUND
        out.append((side,name,world((x,y,z)),uv,mode))
    return out

def photo(ident,name,path,c,az=None,kind='照片透视联合估计'):
    x,y,z,a,e,f,t,q=map(float,c)
    a=radians(a if az is None else az)
    with Image.open(ROOT/path) as im:w,h=im.size
    return dict(title=name,path=path,size=[w,h],pos=[x,y,z],
       target=[x+30*cos(a),y+30*sin(a),z+30*math.tan(radians(e))],
       lens=f,roll_degrees=t,shift_y=q,kind=kind)

def stand_front(b):
    a=[]
    for sign,i in [(-1,0),(1,1)]:
        x=DAIS_X-.192
        y=DAIS_Y+sign*DAIS_WIDTH/2
        z=DAIS_SILL
        def take(name,xyz,uv,role):a.append(('s',('南' if sign==-1 else '北')+name,xyz,uv[i],role))
        take('侧门洞上角',(x,y,2.219),[(478,437),(759,437)],'fit')
        take('侧门洞下角',(x,y,.108),[(478,609),(759,609)],'fit')
        take('高窗中心',(x+.026,DAIS_Y+sign*5.65,z+.37),[(160,468),(1083,466)],'check')
        take('高窗外缘上角',(x,DAIS_Y+sign*6.33,z+.739),[(105,439),(1137,437)],'fit')
        take('主平台正面下沿',(DAIS_X+.21,DAIS_Y+sign*5.65,DAIS_HEIGHT-.518),[(159,426),(1083,423)],'check')
    return a

def stand_wide(b):
    c=DAIS_Y
    return [
      ('w','膜前左端',(DAIS_X+DAIS_FRONT,c-1.5*DAIS_BAY,DAIS_EAVES),(582,222),'fit'),
      ('w','膜前第二跨接缝',(DAIS_X+DAIS_FRONT,c-.5*DAIS_BAY,DAIS_EAVES),(781,220),'fit'),
      ('w','膜前第三跨接缝',(DAIS_X+DAIS_FRONT,c+.5*DAIS_BAY,DAIS_EAVES),(982,221),'check'),
      ('w','膜前右端',(DAIS_X+DAIS_FRONT,c+1.5*DAIS_BAY,DAIS_EAVES),(1187,221),'fit'),
      ('w','左侧斜拉角',wing_end(-1),(497,276),'check'),
      ('w','平台南侧上缘',(DAIS_X-.29,c-DAIS_SPAN/2,DAIS_HEIGHT),(510,396),'fit'),
      ('w','台口中轴上缘',(DAIS_X+.21,c,DAIS_HEIGHT),(836,395),'fit'),
      ('w','第二根膜柱顶部',(DAIS_X+DAIS_MAST,c-.5*DAIS_BAY,DAIS_TIP),(751,154),'check'),
      ('w','一栋北侧檐角',(*b[1318424889]['points'][7],b[1318424889]['height']+.658),(884,94),'fit'),
      ('w','二栋蓝瓦山尖',blue_peak(b[1318424887]),(161,165),'fit')]

CUBES={
  30:([18.,25.,1.703,-135.],cube30,{'b':('gym_return_w','致美楼北门 · 西端折梯'),'r':('gym_return_e','致美楼北门 · 东端折梯'),
      'f':('gym_bamboo','致美楼北广场 · 竹丛与排水口'),'l':('gym_trees','致美楼北广场 · 西侧弧形花池')}),
  55:([-324,35,1.70,-180.],cube55,{'r':('guang_porch','致广楼北入口 · 旧门廊'),'l':('guang_look','致广楼庭院 · 回望博达楼与西门'),
      'f':('guang_ring','致广楼庭院 · 浅色卵石与南环花台'),'b':('guang_drive','致广楼庭院 · 西车道与深色卵石')}),
  56:([-373.,64.,1.695,-61.],cube56,{'r':('gate_west','西校门 · 门楣及门卫室'),'b':('gate_crest','西校门 · 校徽侧翼')})}
FLAT={
 'stand_front':('田径场西看台 · 台基','stand_front.jpeg',stand_front,[-240.,-48.3,1.67,180.,0.,68.,0.,0.]),
 'stand_bays':('田径场西看台 · 三跨膜顶','stand_bays.png',stand_wide,[-238.,-59.,2.63,178.,0.,24.,0.,0.])}

def new_directions(b,poses):
    samples={}
    for n,(initial,fn,views) in CUBES.items():
        rows=fn(b)
        from align_courts import project
        def residual(c):
            er=np.concatenate([project(c,face,point)-uv for face,title,point,uv,mode in rows if mode=='fit'])
            return np.r_[er,(c[2]-1.71)*61]
        if n==56:
            from west_fit import solve_gate
            c=solve_gate(local56(),rows,poses)
        elif n==55:
            # Freeze the existing station. Only the distant west-gate
            # targets move, never the four adjacent panorama faces.
            old=read('data/v100_poses.json')['guang_drive']
            pos=old['pos']
            diff=np.subtract(old['target'],pos)
            c=np.array([*pos,degrees(atan2(diff[1],diff[0]))])
        else:c=solve(residual,initial,9)
        for side,(key,title) in views.items():
            az=c[3]+{'b':0,'r':90,'l':-90,'f':180}[side]
            poses[key]=photo(key,title,f'references/panoramas/{n}_{side}.jpg',[*c,0,18,0,0],az,
                    f'校方旧全景 {n}_{side}，水平视角 90°。同一站点共用一个机位中心，使用有立面依据的两面拟合朝向。旧标牌及临时构筑物不作现状依据。')
            if n==55:poses[key]=read('data/v100_poses.json')[key]
            if n==56:poses[key]['kind']=f'旧全景 56_{side}。门线中心和方位固定，参考 54、55 站，联合估计 56 两面的共站机位、门楼平面比例和徽墙标高。'
            samples[key]=[q[1:] for q in rows if q[0]==side]
    for key,(title,name,fn,guess) in FLAT.items():
        rows=fn(b)
        path='references/campus_photos/'+name
        q=photo(key,title,path,guess)
        prior=np.array(guess)
        # The team portrait is elevated. Keep the shaft centre (partly
        # obscured, picked at the banner centre) at its original reading,
        # with lower horizontal weight. No check/verify mark enters the fit.
        wide=key=='stand_bays'
        def diff(c):
            x,y,z,a,e,lens,roll,shift=c
            a=radians(a)
            cam=dict(q,pos=c[:3],target=[x+30*cos(a),y+30*sin(a),z+30*math.tan(radians(e))],
                     lens=lens,roll_degrees=roll,shift_y=shift)
            w=[.61,.65,13.,1.2,2.,.44,5.,360.] if wide else [.55,.61,32,.87,1.56,.43,3.,332.]
            return np.r_[[val for side,t,pt,uv,mode in rows if mode=='fit'
                        for val in np.subtract(expected(cam,pt),uv)*([.35,1] if t=='台口中轴上缘' else [1,1])],
                        (c-prior)*w]
        c=solve(diff,guess,7.)
        poses[key]=photo(key,title,path,c,kind='2026年11月校方运动会照片，按台基、屋盖或相邻山墙估计。拍摄高度和焦距有不确定性。')
        samples[key]=[q[1:] for q in rows]
    return samples

def register(poses):
    b=records()
    samples=new_directions(b,poses)
    import sightings
    samples.update(sightings.register(b,poses))
    # The fourth face shares the pose fitted by align_courts. These line
    # intersections are visible on a source already used for construction.
    x,y=BADMINTON[1]
    samples['court_lines']=[(f'北场{code}与{side}',(x+dx,y+dy,SPORT_FLOOR),uv,'detail')
        for code,dy,marks in [
          ('南发球线',-1.98,[(3.05,'外线',(34,529)),(2.59,'内线',(75,519)),(0,'中线',(223,483)),(-3.05,'西线',(316,461))]),
          ('北发球线',1.98,[(3.05,'外线',(305,590)),(2.59,'内线',(335,568)),(0,'中线',(426,504)),(-2.59,'西内线',(467,476)),(-3.05,'西线',(472,472))]),
          ('双打后发球线',5.94,[(-3.05,'西线',(683,487)),(0,'中线',(749,537))]),
          ('北底线',6.7,[(-3.05,'西线',(736,490))])]
        for dx,side,uv in marks]
    # Keep the disparity of a nominal point and a reloaded camera separate
    # from discrepancies visible in the reference photographs.
    report={}
    for key,rows in samples.items():
        q=poses[key]
        tags={'fit':'相机拟合','check':'未参与本次机位拟合','outline':'固定轮廓核对','mobile':'可移动构件','detail':'构件定位','verify':'独立检验点'}
        pts=[]
        for label,xyz,uv,role in rows:
            pred=expected(q,xyz)
            pts.append(dict(地物=label,类别=tags[role],用途=role,工程XYZ_m=[round(float(z),6) for z in xyz],
               读图_px=uv,投影_px=[round(float(z),6) for z in pred],差值_px=round(dist(pred,uv),4)))
        report[key]=dict(图像=q['path'],标题=q['title'],记录=pts,平均差_px=round(sum(p['差值_px'] for p in pts)/len(pts),3))
    output('reports/新增视角与外景校核.json',dict(说明='在原始像素尺寸读图。55 站沿用 1.0.0 原机位。56 站使用原 fit 和 54 面增读点，详见西门多向复核。机位拟合外的数据仍可能参与地物推定。摄影距离和高程均为估计。',机位=report))
    print('Additional matches',len(report),sum(len(r['记录'])for r in report.values()))

def assess(poses,groups):
    for k,rows in groups.items():
        q=poses[k]
        print(k,'pos',np.round(q['pos'],2),'lens',round(q['lens'],2),'heading',round(degrees(atan2(q['target'][1]-q['pos'][1],q['target'][0]-q['pos'][0])),2))
        for tag,xyz,uv,role in rows:
            err=np.array(expected(q,xyz))-uv
            print(' ' if role=='fit' else '·',tag,tuple(uv),*(round(x,1) for x in err),'px')
if __name__=='__main__':
    ps={}
    a=new_directions(records(),ps)
    assess(ps,a)
