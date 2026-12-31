"""Finished sections of the inscription plinth and north bend approach, in metres."""
from bisect import bisect_right
from site_sections import HISTORY_XY,HISTORY_PANEL,HISTORY_FOOT,HISTORY_BOUNDS
from stepped_shell import envelope

BASE='王首道题词碑｜铺装、台基和石材边框'
ROOF='王首道题词碑｜琉璃筒瓦、滴水与起翘屋脊'
LINK='北弯道｜过沟石板与题词碑收口'
STEP=.335
FRONT=HISTORY_BOUNDS[1]-HISTORY_XY[1]
DEPTHS=[FRONT+i*STEP for i in range(3)]
HALF=[4.058-i*.108 for i in range(3)]
LEVELS=[.084+(i+1)*(HISTORY_FOOT-.084)/3 for i in range(3)]
RIM=4.11
BED=4.192
BACK=HISTORY_PANEL[3]-.048
JOINT=.006

def masonry():
    """Skin a single solid. The tread nosings and antislip strips are flush."""
    x,y=HISTORY_XY
    inner=[3.6865,3.766,3.807,3.87]
    half=sorted(inner+HALF)
    widths=[-u for u in reversed(half)]+half
    depths=sorted([-.924,-.867,-.5485,-BACK,.451,.5485,.867,.924,1.062]+
                  [a+b for a in DEPTHS for b in (0,.066,.095,.108,.131,.144)])
    levels=sorted([.032,*LEVELS]+[z-.046 for z in LEVELS]+[.598,RIM,4.169,BED])
    def stone(u,v,z):
        if z>4.169:
            if abs(u)<3.807 and abs(v)<.867:return 'historyBorder'
        elif z>RIM:
            if abs(u)<3.87 and abs(v)<.924:return 'historyCap'
        elif z>.598:
            if abs(u)<3.6865 and -BACK<v<.451:return 'historyBorder'
        elif z>HISTORY_FOOT:
            if abs(u)<3.766 and abs(v)<.5485:return 'historyCap'
        else:
            i=next(k for k,h in enumerate(LEVELS)if z<h)
            if abs(u)<HALF[i] and v>DEPTHS[i]:return 'terraceClay'
    def surface(index,k,s,m):
        if m!='terraceClay':return m
        _,j,l=index
        b=depths[j];z=levels[l+1]
        for v,h in zip(DEPTHS,LEVELS):
            if z!=h:continue
            if k==1 and s<0 and b==v:return 'historyCap'
            if k==2 and s>0:
                if b==v:return 'historyCap'
                if b in (v+.095,v+.131):return 'metal'
        return m
    return envelope((widths,depths,levels),stone,lambda u,v,z:(x+u,y+v,z),surface=surface,split_top=True)

def crossing(edge):
    """Sixteen transverse stones cut to the actual chordal kerb with open joints."""
    a,b,c,_=HISTORY_BOUNDS
    for i in range(16):
        lo=a+i*(c-a)/16+JOINT/2;hi=a+(i+1)*(c-a)/16-JOINT/2
        yield [*cut(edge,lo,hi,JOINT),(hi,b-JOINT),(lo,b-JOINT)]

def cut(edge,lo,hi,offset=0.):
    line=sorted((p[0],p[1])for p in edge)
    def at(x):
        j=bisect_right(line,(x,float('inf')))
        a,b=line[j-1];c,d=line[j]
        return x,b+(d-b)*(x-a)/(c-a)+offset
    inside=[(x,y+offset)for x,y in line if lo<x<hi]
    return [at(lo),*inside,at(hi)]

def link_slab(outline):
    """Fan across the depth of the slab, never between three kerb points."""
    n=len(outline)
    xyz=[(x,y,z)for z in (.032,.1045)for x,y in outline]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)]
    for j in range(n-2):
        faces.extend([(j+1,j,n-1),(n+j,n+j+1,2*n-1)])
    return xyz,faces,['trackBorder']*len(faces)
