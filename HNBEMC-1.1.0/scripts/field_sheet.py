"""A draft field index. This is a spatial shortlist, not a statutory sample."""
from survey_check import candidates,OBS,R
from terrain_sheet import Sheet,overview,context,BLUE,PINE,RUST,INK,MID,RICE
from terrain_reference import save
import csv,math

from field_corners import SHORT,HIGH

TYPES={'地表及近地构件':PINE,'檐口及上部构件':RUST,'首层墙线，仅平面':BLUE}

def kind(row):
    if row['可比维度']=='仅平面':return list(TYPES)[2]
    return list(TYPES)[1 if int(row['点位ID'][1:]) in HIGH else 0]

def choose():
    allpts=candidates()
    pts=[r for r in allpts if int(r['点位ID'][1:])in SHORT]
    assert len(pts)==len(set(SHORT))==48
    assert all(r['可比维度']!='仅高程' for r in pts)
    counts={k:sum(kind(r)==k for r in pts)for k in TYPES}
    assert list(counts.values())==[29,5,14],counts
    return pts,counts

def draw(pts,counts):
    s=Sheet(1770,1460,(56,190,1658,1118),(-444,-278,444,308),
        '东湖校区复测布点建议','点号对应现场复测清单。按校园整体作为一个候选单元预排，正式单元、抽样方案与检测等级须由技术设计确认。',3)
    site,b=context()
    overview(s,site,b)
    centers={r['点位ID']:s.p(r['模型X_m'],r['模型Y_m'])for r in pts}
    taken=[(x-9,y-9,x+9,y+9)for x,y in centers.values()]
    label_boxes={}
    taken.extend([(56,1245,285,1308),(56,190,134,300)])
    def overlap(a,b):
        return a[2]>=b[0]and a[3]>=b[1]and a[0]<=b[2]and a[1]<=b[3]
    def place(uid):
        x,y=centers[uid]
        for rad in (1.,1.4,2.1,3.1,4.):
            for u,v in ((42,0),(-42,0),(0,-26),(0,26),(39,-22),(-39,-22),(39,22),(-39,22)):
                tx,ty=x+u*rad,y+v*rad
                rect=(tx-29,ty-14,tx+29,ty+14)
                if rect[0]<60 or rect[1]<195 or rect[2]>1710 or rect[3]>1301:continue
                if not any(overlap(rect,t) for t in taken):
                    taken.append(rect)
                    label_boxes[uid]={'标签':list(map(lambda x:round(x,3),rect)),
                                      '点心':[round(x,3),round(y,3)]}
                    return tx,ty
        raise ValueError(uid)
    for r in pts:
        k=r['点位ID']
        x,y=centers[k]
        u,v=place(k)
        c=TYPES[kind(r)]
        s.line(x,y,u,v,c,1.3)
        s.dot(x,y,8.2,c,'white',2.1)
        s.rect(u-27,v-12,54,24,'#fffefa')
        s.text(u,v+6,k,17,c,700,'middle')
    for u,v,n in [(-119,226,'东湖'),(-66,-47,'球场'),(-222,-48,'田径场'),
          (16,-42,'致美楼'),(92,62,'图书馆'),(204,-44,'景观湖'),(138,-107,'新 10 号'),(-236,104,'教学区'),
          (-179,-156,'生活区'),(209,65,'和实广场')]:
        x,y=s.p(u,v)
        if not any(overlap((x-37,y-17,x+37,y+5),w) for w in taken):s.label(u,v,n,16,MID,700)
    s.end_map(100)
    for x,(k,col) in zip((68,413,792),TYPES.items()):
        s.dot(x,1355,8,col)
        s.text(x+20,1361,f'{k}   {counts[k]} 处',19,col,600)
    s.text(1700,1361,'平面 48 处    /    可核对高程 34 处',19,INK,700,'end')
    s.line(54,1390,1710,1390)
    s.text(57,1428,'按实物可辨性、通视及现场时相复核点位。上部构件从安全位置观测。朱红色轮廓为新 10 号公寓。底图 © OpenStreetMap contributors（ODbL）',17,MID)
    s.save('复测布点建议')
    return label_boxes

def run():
    pts,counts=choose()
    labels=draw(pts,counts)
    form=R/'复测建议点.csv'
    if form.is_file():
        with form.open(encoding='utf-8-sig',newline='') as f:
            if any((r.get(k)or '').strip()for r in csv.DictReader(f)for k in OBS):
                raise ValueError('保留已有填写内容，请先另存实测记录再更新建议点表。')
    with form.open('w',encoding='utf-8-sig',newline='')as f:
        wr=csv.DictWriter(f,fieldnames=['选点类别',*pts[0]])
        wr.writeheader()
        wr.writerows(dict(选点类别=kind(r),**r)for r in pts)
    save(R/'复测布点建议.json',{'位置数':len(pts),'分类':counts,'图内位置':labels,'可核对平面':len(pts),
          '可核对高程':len(pts)-list(counts.values())[2],'点号':[r['点位ID'] for r in pts],
          '说明':'分散覆盖校园的复测建议，依据 DB43/T 3008—2024 5.5.1、5.5.2 预排。草坡和树根等不确定点留作备选。未执行独立抽样或现场测量。',
          '待核':'D005 对应原西门，位于底图用地外侧约 1.4 m。D027 为时新楼候选。外围编号沿用开源底图。须先确认身份和检测范围。'})
    print('SHORTLIST',counts)

if __name__=='__main__':run()
