"""Convert the school's published emblem and logotype to editable path outlines."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import numpy as np
from PIL import Image
import shapely as sh
def outlines(mask,cx,cy,span):
    # Run-length polygonisation preserves counters and enclosed islands. No
    # bitmap is used as a shader or camera overlay in the Blender scene.
    y,x=np.nonzero(np.diff(np.pad(mask,((0,0),(1,1)))))
    x=x.reshape(-1,2);y=y[::2]
    rects=sh.box(x[:,0],y,x[:,1],y+1)
    g=sh.union_all(rects).buffer(.56,quad_segs=1).buffer(-.56,quad_segs=1).simplify(.71)
    result=[]
    for poly in sh.get_parts(g):
        if poly.area<2.21:continue
        poly=sh.orient_polygons(poly)
        for ring in [poly.exterior,*poly.interiors]:
            if abs(sh.Polygon(ring).area)<1.77:continue
            result.append([[round((x-cx)/span,6),round((cy-y)/span,6)] for x,y in list(ring.coords)[:-1]])
    return result
def tablet():
    # Extract the visible gold strokes from the close-up, skipping the
    # foreground figures, the flag and the right-hand title. The grid seen
    # on the tablet lets us rectify the gold contours onto the oblique face.
    im=np.asarray(Image.open(ROOT/'references/campus_photos/inscription.jpg').convert('RGB'))
    r,g,b=im[450:860,:1615].astype('int16').transpose(2,0,1)
    yy,xx=np.indices(r.shape)
    clear=(xx<589)|((xx>880)&(xx<1074))|((xx>1183)&(xx<1310))|(xx>1516)
    mask=(r>165)&(r-b>39)&(g>156)&(g-b>24)&clear&(yy>20)&(yy<394)&(xx<1529+.21*yy)
    # 3 horizontal tile courses, 3 narrow columns to a tile. Perspective
    # correction uses top and bottom intersections at the right-hand seam.
    loops=outlines(mask,0,0,1)
    parts=[]
    for ring in loops:
        def uv(x,y):
            y=-y
            v=(y-.011*x-2)/(398-.006*x)
            u=.9063+(x-1516-96*v)/(2509+124*v)
            return [round(u-.5,6),round(.5-v,6)]
        coords=[uv(x,y)for x,y in ring]
        if all(-.485<y<.485 for x,y in coords):parts.append(coords)
    assert len(parts)>185
    return parts

def school_history(out):
    # Use the panel joints to rectify the three readable red inscriptions.
    # Exclude the spectators below the dedicatory line, and do not fill in
    # the obscured remaining characters or interpret the square seal.
    path='references/campus_photos/motto.jpg'
    im=np.asarray(Image.open(ROOT/path).convert('RGB'))
    assert im.shape[:2]==(1500,2000)
    r,g,b=im.astype('int16').transpose(2,0,1)
    colour=np.minimum(r-g,r-b)
    from site_sections import HISTORY_PANEL
    a,b=HISTORY_PANEL[:2]
    for key,left,top,right,bottom,threshold in (
            ('historyTitle',555,526,1357,602,12),('historyText',480,676,1669,877,16),
            ('historySign',1345,920,1554,991,17),('historySeal',1556,930,1614,991,14)):
        mask=colour[top:bottom,left:right]>threshold
        if key=='historyText':mask[838-top:,1183-left:1269-left]=False
        loops=outlines(mask,0,0,1)
        def rectify(x,y):
            u=x+left;v=top-y
            s=(u-451)/1227
            t=(v-496-5*s)/(622-20*s)
            s=(u-451-8*t)/(1227+8*t)
            return [round(s-.5,6),round((.5-t)*b/a,6)]
        out[key]=[[rectify(x,y)for x,y in ring] for ring in loops]
        assert len(out[key])>0
    out['lettering']['wall']=path

def harmony(out):
    from math import sin,cos
    from site_sections import HE_FACE,HE_ANGLE as a,HE_TILT as b
    from projection_audit import expected
    from align_courts import solve
    pose=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))['lida']
    with Image.open(ROOT/pose['path']) as im:
        assert im.size==(2000,1499)
        r,g,blue=np.asarray(im.convert('RGB'))[1305:1364,363:440].astype('int16').transpose(2,0,1)
    ink=(r>65)&(r>g*1.52)&(r>blue*1.26)&(r-g>43)
    # Invert the oblique view on the dressed stone plane. The measured
    # centre of the brushwork is constrained by three more camera angles.
    axis=np.array([[cos(a),sin(a),0],[-sin(a)*sin(b),cos(a)*sin(b),cos(b)]])
    centre=np.asarray(HE_FACE)
    uv=np.asarray(expected(pose,centre))
    def rectify(px,py):
        def residual(q):return expected(pose,centre+q@axis)-uv-[px,-py]
        return solve(residual,[px/72,py/72],8)
    loops=outlines(ink,39.5,31.5,1)
    result=[]
    for ring in loops:
        pts=np.array([rectify(x,y)for x,y in ring])
        if sh.Polygon(pts).area<.005:continue
        # Sub-pixel rounding of the stepped silhouette without replacing
        # the brush stroke with a computer font.
        result.append((.15*np.roll(pts,1,axis=0)+.70*pts+.15*np.roll(pts,-1,axis=0)).round(6).tolist())
    assert len(result)==1 and len(result[0])>16
    out['he']=result
    out['lettering']['he']=pose['path']

def create():
    path='references/maps/school_identity.png'
    im=np.asarray(Image.open(ROOT/path).convert('RGBA'))
    assert im.shape[:2]==(1200,1860)
    r,g,b,a=im.astype('int16').transpose(2,0,1)
    yy,xx=np.indices(r.shape)
    crest=(yy<902)&(a>127)&(np.minimum(g,r)<165)
    orange=crest&(r>g+39)
    out={'source':path,'出处':'https://www.hnbemc.edu.cn/channel/1540/2017/1017/detail-31818.html',
         '说明':'校徽校名图样按原图提取转为曲线。仅用于校园实景展示，未授权替代校方标准标识。',
         'title':outlines((a>128)&(yy>924),946,1020,1760),
         'orange':outlines(orange,922,514.5,743),
         'green':outlines(crest&~orange,922,514.5,743)}
    import lettering
    out.update(lettering.create())
    from align_title import fit as align_title
    align_title(out)
    out['lettering']={'west':lettering.LIBRARY,'motto':lettering.STONE}
    harmony(out)
    from align_book import create as red_pages
    red_pages(out)
    # Sample only the gold strokes on the front of the stele, below the
    # heading. Do not supply guessed characters in place of blurred text.
    out['lettering']['plaque']='references/campus_photos/bust.jpg'
    im=np.asarray(Image.open(ROOT/out['lettering']['plaque']).convert('RGB'))
    r,g,b=im[761:882,477:592].astype('int16').transpose(2,0,1)
    mask=(r>103)&(r-b>22)&(g>94)
    out['plaque']=outlines(mask,57.5,60,115)
    assert len(out['plaque'])>12
    out['lettering']['tablet']='references/campus_photos/inscription.jpg'
    out['tablet']=tablet()
    school_history(out)
    (ROOT/'data/identity.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('Identity splines',[(k,len(out[k]))for k in ('title','green','orange')])
if __name__=='__main__':create()
