"""Plot like-for-like mesh sections and actual support footprints from the seam records."""
from html import escape
import json
import math
import numpy as np
import shapely as sh
from check_wings import R, BASE, sha, unpack, canopy_shapes

DEST=R/'楼翼与支座修正对照.svg'
HOSTS=('1318424885','1327434388')
ROOF=('677620783','1318424858')
Z=3.91
DARK='#163746'
GRAY='#4b6370'
MAIN='#155b86'
SIDE='#af5c10'
ERR='#bd3c33'
GOOD='#007365'


def section(t,z,roi):
    """An exact horizontal cut of the archived triangles, limited to the frame."""
    test=t[:,:,2]>z
    part=t[test.any(1)&~test.all(1)]
    nxt=np.roll(part,-1,axis=1)
    keep=(part[:,:,2]>z)!=(nxt[:,:,2]>z)
    p=part[keep]
    delta=nxt[keep]-p
    xy=p[:,:2]+(z-p[:,2:])/delta[:,2:]*delta[:,:2]
    lines=sh.linestrings(xy.reshape(-1,2,2))
    return sh.union_all(sh.intersection(lines,roi))


def path(shape,xy):
    def trace(curve):
        return 'M'+' '.join('%.2f,%.2f'%xy(*p) for p in curve.coords)
    if shape.is_empty:return ''
    if shape.geom_type=='Polygon':
        return trace(shape.exterior)+'Z'+''.join(trace(k)+'Z' for k in shape.interiors)
    if shape.geom_type=='LineString':return trace(shape)
    if shape.geom_type=='Point':return ''
    return ''.join(path(s,xy) for s in shape.geoms)


def sheet():
    proof=json.loads((R/'楼翼接缝复核_final.json').read_bytes())
    final=R/proof['几何记录']
    if proof['历史几何SHA256']!=sha(BASE) or proof['几何SHA256']!=sha(final):
        raise ValueError('楼翼邻面记录与接缝复核不符')
    text=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1150" viewBox="0 0 1440 1150" role="img" aria-labelledby="t d">',
          '<title id="t">东湖校区 · 楼翼与顶棚支座修正对照</title>',
          '<desc id="d">左列为本版修整前，右列为正式存档。二教东转角为水平截线。下图为屋顶和两张支座底面的平面投影。</desc>',
          '<rect width="1440" height="1150" fill="#f7f8f5"/>',
          '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="'+DARK+'">']
    add=text.append
    def label(x,y,s,size=18,col=DARK,bold=False,align='start'):
        add(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{650 if bold else 400}" fill="{col}">{escape(str(s))}</text>')
    def line(x,y,x1,y1,col,width=1):
        add(f'<path d="M{x:.2f} {y:.2f}L{x1:.2f} {y1:.2f}" stroke="{col}" stroke-width="{width}"/>')
    def diagram(x,y,w,h,scale,grid):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="#b9ccd0"/>')
        for i in range(1,math.ceil(w/(grid*scale))):
            line(x+i*grid*scale,y,x+i*grid*scale,y+h,'#e9eef0')
        for i in range(1,math.ceil(h/(grid*scale))):
            line(x,y+i*grid*scale,x+w,y+i*grid*scale,'#e9eef0')
    def scale_bar(x,y,n,s):
        line(x,y,x+n,y,DARK,2)
        for a in (x,x+n):line(a,y-4,a,y+4,DARK,2)
        label(x+n/2,y-10,s,15,DARK,False,'middle')
    add('<rect x="57" y="35" width="6" height="59" fill="'+GOOD+'"/>')
    label(82,52,'东湖校区   /   构件复核',18,GOOD,True)
    label(80,97,'楼翼与顶棚支座修正对照',36,DARK,True)
    label(1382,57,'HNBEMC   1.1.0',21,DARK,True,'end')
    label(1382,89,'同一局部米制坐标  ·  同行等比例',17,GRAY,False,'end')
    line(56,123,1384,123,'#bacbce')
    label(56,170,'A    二教学楼东转角',25,DARK,True)
    label(373,169,'水平截线    Z = 3.910 m    ·    上北    ·    方格 0.20 m',18,GRAY)
    for x,col,title in ((1006,MAIN,'二教学楼'),(1179,SIDE,'二教东翼')):
        line(x,163,x+33,163,col,4)
        label(x+45,169,title,18,col,True)
    label(56,652,'B    立达楼以北连窗楼体',25,DARK,True)
    label(423,651,'西侧低翼与格构顶棚    ·    北向右    ·    方格 1 m',18,GRAY)
    for x,col,title in ((1006,'#93b3bd','低翼屋面'),(1179,DARK,'支座底面')):
        add(f'<rect x="{x+5}" y="635" width="21" height="17" fill="{col}"/>')
        label(x+45,651,title,18,GRAY,True)
    for j,src in enumerate((BASE,final)):
        left=56+688*j
        before=not j
        rec=proof['当前' if j else '调整前']
        pair=next(q for q in rec['逐对'] if tuple(q['编号'])==HOSTS)
        raw=json.loads(src.read_bytes())['邻面']
        patches={k:unpack(raw[k])for k in HOSTS+ROOF}
        status='修整前' if before else '修整后'
        tone=ERR if before else GOOD
        label(left,218,status,21,tone,True)
        label(left+640,217,'两主体横穿候选  %s 对    /    同向近共面交叠  %s 对'%(pair['横穿三角对'],pair['同向近共面交叠三角对']),17,GRAY,False,'end')
        w,h=640,296
        scale=360.
        diagram(left,236,w,h,scale,.2)
        west,north=-298.42,145.087
        bounds=sh.box(west,north-h/scale,west+w/scale,north)
        def xy(u,v):return left+scale*(u-west),236+scale*(north-v)
        a,b=[section(patches[q][0],Z,bounds)for q in HOSTS]
        for geo,color in ((a,MAIN),(b,SIDE)):
            add(f'<path d="{path(geo,xy)}" fill="none" stroke="{color}" stroke-linejoin="round" stroke-width="3.6"/>')
        # The inset crop excludes the common wall end and its drain tube.
        marks=[p for p in sh.get_parts(a.intersection(b))
               if p.geom_type=='Point' and p.x<-297.55 and p.y<144.8]
        assert len(marks)==(3 if before else 0)
        for p in marks:
            x,y=xy(p.x,p.y)
            add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="none" stroke="{ERR}" stroke-width="2.2"/>')
        scale_bar(left+534,510,72,'0.20 m')
        label(left,566,'红圈标出饰带与翼墙的局部相交。' if before else '端部按转角斜接，保留原共墙线。',18,tone,True)
        label(left,595,'编号 1318424885 及 1327434388    ·    数量统计覆盖整对楼体' if before else '复测点 D018 位于上方压顶，此图只截取下部饰带。',16,GRAY)
        roof,pads,level,z0,*_=canopy_shapes(patches,before)
        summary=rec['顶棚支座']
        assert all(abs(z-s)<.00001 for z,s in ((level,summary['低翼屋顶_m']),(z0,summary['柱脚底_m'])))
        label(left,705,status,21,tone,True)
        label(left+640,704,'脚底 %.3f m    /    屋面 %.3f m'%(z0,level),17,GRAY,False,'end')
        w,h=640,232
        scale=72.
        diagram(left,723,w,h,scale,1.)
        xmin,ymin=-137.75,113.54
        clip=sh.box(xmin,ymin,xmin+h/scale,ymin+w/scale)
        def local(u,v):return left+(v-ymin)*scale,723+(u-xmin)*scale
        add(f'<path d="{path(roof.intersection(clip),local)}" fill="#c9dfe4" stroke="#799fab" fill-opacity=".82" stroke-width="1.6" fill-rule="evenodd"/>')
        for i,pad in enumerate(pads):
            record=summary['柱脚'][i]
            x,y=local(pad.centroid.x,pad.centroid.y)
            ink=GOOD if record['完全承托'] else ERR
            add(f'<path d="{path(pad,local)}" fill="{ink}" stroke="{DARK}" stroke-width="1.5"/>')
            line(x,y-18,x,752,ink,1.4)
            label(x,746,'南脚' if i==0 else '北脚',16,ink,True,'middle')
        label(left+585,929,'北 →',17,DARK,True)
        scale_bar(left+29,930,72,'1 m')
        if before:
            label(left,991,'南脚投影在屋面以外，北脚底低于屋面 %.0f mm。'%((level-z0)*1000),18,ERR,True)
            label(left,1020,'南脚距最近板边 %.3f m。'%(summary['柱脚'][0]['板边最近间隔_m']),16,GRAY)
        else:
            label(left,991,'两个柱脚底面均在低翼屋面内，脚底与屋面等高。',18,GOOD,True)
            label(left,1020,'底面外缘距板边最小 %.1f mm。'%(1000*min(r['板边最近间隔_m']for r in summary['柱脚'])),16,GRAY)
    line(56,1055,1384,1055,'#bacbce')
    label(56,1091,'数据取自本版楼翼修整前后两次 Blender 存档。A 图为受检邻面截线，B 图为编号 677620783 和 1318424858 的水平面投影。',17,GRAY)
    label(56,1122,'横穿检查采用 0.1 mm 阈值，同向近共面单对交叠阈值为 1 mm²。图面只说明模型几何关系，现场尺寸和结构安全须另行核实。',17,GRAY)
    add('</g></svg>')
    return '\n'.join(text)+'\n'


if __name__=='__main__':
    DEST.write_bytes(sheet().encode())
    print(DEST.name,DEST.stat().st_size)
