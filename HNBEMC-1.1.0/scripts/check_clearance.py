"""Check the saved planting and the generated context against site geometry."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
import shapely as sh
import numpy as np

def read(path):return json.loads((ROOT/path).read_text(encoding='utf8'))
def poly(r):return sh.Polygon(r['points'],r.get('holes',[]))
def group(rings):return sh.union_all([poly(p) for p in rings])
def main():
    check=read('reports/check_final.json')
    caps=read('reports/几何记录/caps_final.json')
    placed=read('reports/几何记录/placements.json')
    ground=read('data/grounds.json')['layers']
    shore=read('data/bank.json')
    district=read('data/district.json')
    site=poly(read('data/site.json')['boundary'])
    building=group([v for k,v in caps.items() if k!='403839815']+[{'points':check['致美楼首层墙角_m']}])
    lots=district['osm']+district['estimates']
    ext=group(lots)
    water=group(ground['water']+district['water']+[read('data/detail_site.json')['pool']])
    roads=group(ground['asphalt']+district['roads'])
    paths=group(shore['promenade']+shore['blue']+shore['decks'])
    from site_sections import HISTORY_BOUNDS,oval_geometry,SERVICE_SLAB,SERVICE_STEPS,LAB_ACCESS
    from bend_strip import shapes,steps,pavilion_outline
    cx,cy,r,t,_=oval_geometry(read('data/site.json')['track']['points'])
    bend=sh.union_all([sh.Polygon(p)for p in shapes(cx,cy+t,r)])
    plinth=sh.box(*HISTORY_BOUNDS)
    service=sh.LineString(SERVICE_STEPS).buffer(SERVICE_SLAB[0]/2)
    result={'模型':check['reopened'],'数量':{k:len(v)for k,v in placed.items()},
            '校外轮廓':{'底图':len(district['osm']),'示意':len(district['estimates'])},
            '空间核验范围':'按重开模型的种植原点、建筑轮廓与输入铺装面、水面判定。致美楼取首层墙角，致广楼取五层连续外墙，其他采用轮廓复核表基准。允许树冠挑出。校外建筑只核对 district.json 近郊体量投影，不含远山前的天际线。',
            '交叠面积_m2':{},'中心点冲突':{},'复核样本':[]}
    def area(key,val):result['交叠面积_m2'][key]=round(max(0,val),5)
    area('校外体量之间',sum(poly(o).area for o in lots)-ext.area)
    for key,g in [('校园用地',site),('水面',water),('车道',roads),('校内建筑',building)]:
        area('校外体量与'+key,ext.intersection(g).area)
    for key,g in [('主体轮廓',building),('周边建筑',ext),('车道',roads),('滨水步道与观景台',paths),
                  ('北弯道步道',bend),('亭基',sh.Polygon(pavilion_outline())),
                  ('林下汀步',sh.union_all([sh.Polygon(p)for p,z in steps()])),('实验楼南口步道',sh.Polygon(LAB_ACCESS)),('题词碑台基及台阶',plinth),('服务大厅汀步',service),('水域',water)]:
        sh.prepare(g)
        for name,objs in placed.items():
            if '滨水植物' in name and key=='水域':continue
            x,y=np.array([v[1:3] for v in objs]).T
            ids=np.flatnonzero(sh.contains_xy(g,x,y))
            result['中心点冲突'][name+' / '+key]=int(len(ids))
            result['复核样本'].extend([objs[i] for i in ids[:6]])
    stems=placed['COL_植被_乔木']
    pts=sh.points([t[1:3]for t in stems])
    idx=sh.STRtree(pts)
    i,j=idx.query(pts,predicate='dwithin',distance=1.49)
    pairs=[(stems[a],stems[b])for a,b in zip(i,j)if a<b]
    from site_sections import GUANG_COURT,GUANG_PAVING
    from math import dist
    nearest=min(dist(q[1:3],GUANG_COURT) for q in stems)-GUANG_PAVING[-1]
    result['致广楼庭院乔木根部至圆形铺装外沿最小水平距离_m']=round(nearest,4)
    result['中心点冲突']['致广楼庭院环形铺装 / 乔木']=sum(
        dist(q[1:3],GUANG_COURT)<GUANG_PAVING[-1]+.205 for q in stems)
    result['近距乔木对数_小于等于1.49m']=len(pairs)
    result['复核样本'].extend(pairs[:6])
    # Signed distance to the outside lane, including its straight sides.
    from math import hypot
    for name,rows in placed.items():
        if not name.startswith('COL_植被_'):continue
        gaps=[hypot(x-cx,max(0.,abs(y-cy)-t))-r for _,x,y,_ in rows]
        result['中心点冲突'][name+' / 田径跑道及内场']=sum(d<=0 for d in gaps)
        result.setdefault('田径场外道净距_m',{})[name]=round(min(gaps),5)
    lots=read('reports/几何记录/cars.json')
    vehicles=group([dict(points=v) for v in lots.values()])
    result['校内停车数量']=len(lots)
    area('车位车辆之间',sum(sh.Polygon(v).area for v in lots.values())-vehicles.area)
    area('车辆与首层',vehicles.intersection(building).area)
    result['中心点冲突']['乔灌木 / 车辆']=sum(vehicles.buffer(.19).contains(sh.Point(a,b)) for k,data in placed.items() if k.startswith('COL_植被') for _,a,b,_ in data)
    bases=read('reports/实体尺寸复核.json')['落地构件_中心及截面_m']
    path=group(ground['walkFinal'])
    result['实模柱脚复查']={}
    for label,rects in bases.items():
        # Bases are axis-aligned rectangles. Enclose the whole intervening
        # rail, not just the piers. Each straight section has a distinct Y.
        pads=sh.union_all([sh.box(x-w/2,y-h/2,x+w/2,y+h/2)for x,y,w,h in rects])
        if label=='东门墙柱':
            # Include caps and posts. Keep the south road gap open.
            sections={}
            for x,y,*_ in rects:sections.setdefault(round(y,3),[]).append(x)
            if len(sections)!=3:raise ValueError('东门三段铁艺墙轴线不符')
            pads=sh.union_all([sh.box(min(xs)-.411,y-.411,max(xs)+.411,y+.411)
                               for y,xs in sections.items()])
        area(label+'与车道',pads.intersection(roads).area)
        area(label+'与停放车辆',pads.intersection(vehicles).area)
        area(label+'与建筑首层',pads.intersection(building).area)
        if label!='侧路路灯':area(label+'与人行道',pads.intersection(path).area)
        result['中心点冲突'][label+' / 乔木']=sum(pads.buffer(.28).contains(p)for p in pts)
        result['实模柱脚复查'][label]={'数量':len(rects),'距车道最小水平距离_m':round(pads.distance(roads),4),
            '距人行道最小水平距离_m':round(pads.distance(path),4),
            '距最近乔木原点_m':round(min(pads.distance(p) for p in pts),4)}
    pits=read('data/detail_site.json')['trees']
    xy={(x,y) for name,x,y,z in stems if '银杏' in name}
    fit=read('reports/东广场银杏复核.json')
    assert len(pits)==fit['树池总数']==fit['底图树位']+fit['估计延伸']==52
    assert fit['树位底图_本版']['唯一对应数']==52
    result['东广场树池']=len(pits)
    result['树池未对位']=sum(tuple(p) not in xy for p in pits)
    from site_clearances import verify
    result['实模铺装与设施']=verify(ground,building,stems,water,roads,vehicles)
    result['通过']=bool(result['实模铺装与设施'] and not any(result['交叠面积_m2'].values()) and not any(result['中心点冲突'].values())
        and not pairs and not result['树池未对位'] and result['东广场树池']==fit['树池总数'])
    out=ROOT/'reports/空间核验.json'
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print('空间核验',result['通过'],result['数量'],result['复核样本'][:8])
    if not result['通过']:raise ValueError(str(out))
if __name__=='__main__':main()
