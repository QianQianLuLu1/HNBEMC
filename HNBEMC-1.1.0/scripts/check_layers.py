"""Check all offline map geometries and exercise the file:// map without network."""
from pathlib import Path
import argparse,json,math,csv
from layer_map import ROOT,R,OUTPUT,build,encode,digest,VERSION
from geo_layers import sh,local,FROM_GEO,transform,shape
from check_site import SIZES
from playwright.sync_api import sync_playwright
import numpy as np

def validate():
    current=build()
    assert OUTPUT.read_bytes()==encode(current).encode('utf8'),'请重新生成分层地图'
    largest={}
    coords=0
    for code,layer in current['map'].items():
        features=json.loads((ROOT/layer['file']).read_bytes())['features']
        geos=[shape(f['geometry'])for f in features]
        original=sh.get_coordinates(transform(np.array(geos,dtype=object),lambda lon,lat:local(*FROM_GEO.transform(lon,lat))))
        drawn=[]
        for f,g in zip(layer['rows'],geos,strict=True):
            if g.geom_type=='Point':drawn.append(sh.Point(f['xy']))
            elif g.geom_type=='LineString':drawn.append(sh.LineString(f['path'][0]))
            else:drawn.append(sh.Polygon(f['path'][0],f['path'][1:]))
        points=sh.get_coordinates(sh.orient_polygons(drawn))
        assert points.shape==original.shape and all(sh.is_valid(drawn)),code
        err=float(np.linalg.norm(original-points,axis=1).max())
        assert err<(.0003 if code=='d' else .000001),(code,err)
        xy=np.array([r['xy']for r in layer['rows']])
        ll=np.array([r['ll']for r in layer['rows']])
        xy2=np.column_stack(local(*FROM_GEO.transform(ll[:,0],ll[:,1])))
        assert np.max(np.linalg.norm(xy-xy2,axis=1))<.0001,code
        coords+=len(points)
        largest[code]=round(err*1000,7)
    for a,b,key,length in [('m','u','最近部件号','部件净距_m'),('u','m','最近标线号','标线净距_m')]:
        def polygons(code):
            return [sh.Polygon(q['path'][0],q['path'][1:])for q in current['map'][code]['rows']]
        f=polygons(a);g=polygons(b)
        ds=sh.distance(np.array(f,dtype=object)[:,None],np.array(g,dtype=object)[None,:])
        for i,item in enumerate(current['map'][a]['rows']):
            q=item['p']
            idx=int(q[key][1:])-1
            x,y=q['净距端点XY_m']
            assert q[key][0]==b and abs(ds[i,idx]-ds[i].min())<1e-7 and abs(ds[i,idx]-q[length])<1e-6
            assert abs(math.dist(x,y)-q[length])<1e-6 and f[i].boundary.distance(sh.Point(x))<1e-7
            assert g[idx].boundary.distance(sh.Point(y))<1e-7
    return current,coords,largest


def run(screens=False,write=True):
    data,coords,largest=validate()
    folder=R/'audit/分层页面'
    if screens:folder.mkdir(parents=True,exist_ok=True)
    url=(ROOT/'成果对照.html').as_uri()
    groups=data['map']
    rows={r['id']:r for part in groups.values()for r in part['rows']}
    atlas=json.loads((ROOT/'assets/atlas-data.js').read_text('utf8').strip().removeprefix('window.CAMPUS=').removesuffix(';'))
    assert atlas['version']==data['version']==VERSION and not atlas['draft']
    assert set(geo['编号']for geo in (r['p']for r in groups['b']['rows']))=={v['tag']for v in atlas['buildings']}
    assert all(len(v['origin'])==3 and all('trace'in q for q in v['points']) for v in atlas['revision']['rows'] if v['points'])
    badges=sum(len(x['points'])for x in atlas['revision']['rows'])
    assert badges==941
    from multiview import make,serialize
    series=make(lambda k:json.loads((ROOT/k).read_bytes()))
    assert data['cross']==series['逐处'] and series['同坐标读数']==201
    for k,content in serialize(series).items():assert (ROOT/k).read_bytes()==content,k
    import grade_sections as gs
    terrain,profiles,cad=gs.make(lambda k:json.loads((ROOT/k).read_bytes()))
    assert data['sections']==gs.atlas(terrain,profiles)
    for k,content in gs.files(profiles,cad).items():assert (ROOT/k).read_bytes()==content,k
    sections=data['sections']['options']
    def compare_profile(segment):
        with page.expect_download()as dl:
            loc('Detail').get_by_text('导出本段 CSV').click()
        with dl.value.path().open(encoding='utf-8-sig',newline='') as f:
            actual=list(csv.reader(f))[1:]
        assert len(actual)==len(segment['runs']),(segment['id'],len(actual),len(segment['runs']))
        worst=0.
        for raw,q in zip(actual,segment['runs'],strict=True):
            assert raw[0]==data['sections']['labels'][q[0]],(segment['id'],raw,q)
            err=max(abs(float(raw[i])-val)for i,val in zip((1,2,5,8),q[1:]))
            assert err<1.e-6,(segment['id'],err,raw,q)
            worst=max(worst,err)
        return worst
    bad=[];network=[];taps=[];ray_checks=[];filter_counts={}
    def wait():
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    def load(section):
        page.goto(url+'#'+section,wait_until='load');page.wait_for_function('s=>location.hash==="#"+s',arg=section);wait()
    def loc(q):return page.locator('#lm'+q)
    def snap(title,full=False):
        if screens:page.screenshot(path=str(folder/(title+'.png')),full_page=full,animations='disabled')
    def frame():
        wait()
        return json.loads(loc('View').get_attribute('data-frame'))
    def screen(xy):
        x,y,z,w,h=frame()
        box=loc('View').bounding_box()
        assert abs(w-box['width'])<.6 and abs(h-box['height'])<.6
        a=w/2+z*(xy[0]-x)
        b=h/2-z*(xy[1]-y)
        assert 0<a<w and 0<b<h,(xy,a,b,w,h)
        return (box['x']+a,box['y']+b)
    def choose(key):
        page.wait_for_function('k=>lmDetail.dataset.id===k',arg=key)
        assert loc('Focus').is_enabled()
    def test_pick(tag):
        load('layers/'+tag);choose(tag)
        page.mouse.click(*screen(rows[tag]['xy']));wait()
        if loc('Detail').get_attribute('data-id')!=tag:
            page.locator('#lmOverlap button').get_by_text(tag,exact=True).click()
        choose(tag);taps.append(tag)
        assert page.evaluate('location.hash')=='#layers/'+tag
        p=rows[tag]
        assert all(f"{v:.7f}" in loc('Detail').inner_text() for v in p['ll'])
    def check_width():
        result=page.evaluate("""()=>[...document.querySelectorAll('header,nav,nav a,#layers,#layers button,#layers a,#layers label,#layers select,#lmWrap,#lmView,#lmDetail,#lmFilters,#lmList')].filter(el=>{
         const b=el.getBoundingClientRect();return b.width&&(b.left< -1||b.right>innerWidth+1);
        }).map(el=>[el.id||el.tagName,el.getBoundingClientRect().right])""")
        assert not result and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(page.viewport_size,result)
    with sync_playwright()as pw:
        cfg={} if Path(pw.chromium.executable_path).is_file() else {'channel':'chrome'}
        browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],**cfg)
        page=browser.new_page(viewport={'width':1460,'height':938},offline=True,reduced_motion='reduce',has_touch=True)
        page.set_default_timeout(15000)
        page.on('pageerror',lambda e:bad.append([page.url.split('#')[-1],str(e),e.stack]))
        page.on('requestfailed',lambda r:bad.append(r.failure) if 'ERR_ABORTED' not in str(r.failure) else None)
        page.on('request',lambda r:network.append(r.url) if r.url.startswith(('https:','http:')) else None)
        load('layers')
        assert loc('Legend button').count()==len(groups)==10 and loc('Downloads a').count()==len(groups)
        assert loc('Total').inner_text()==f'匹配 {len(rows):,} / {len(rows):,} 项'
        assert page.locator('nav [aria-current]').get_attribute('data-page')=='map'
        page.evaluate('scrollTo(0,0)');check_width();snap('全校')
        for i,(k,g) in enumerate(groups.items()):
            a=loc('Downloads a').nth(i)
            assert a.get_attribute('href')==g['file'] and a.get_attribute('download')==Path(g['file']).name
            b=loc('Legend button').nth(i)
            was=k!='d'
            assert b.get_attribute('aria-pressed')==str(was).lower()
            b.click();assert b.get_attribute('aria-pressed')==str(not was).lower();b.click()
            loc('Kind').select_option(k)
            assert loc('Total').inner_text().startswith(f"匹配 {len(g['rows']):,} /")
        loc('Kind').select_option('')
        plants=[r['p']for r in groups['t']['rows']]
        for key,n in [('in',sum(p['校界内'] for p in plants)),('out',sum(not p['校界内'] for p in plants)),
                      ('move',data['moved']),('conflict',sum(p['调整前硬质接触对']>0 for p in plants)),
                      ('chosen',48),('other',102)]:
            loc('Limit').select_option(key)
            assert loc('Total').inner_text().startswith(f'匹配 {n:,} /'),key
            loc('Only').click();assert loc('Only').get_attribute('aria-pressed')=='true'
            loc('Only').click();filter_counts[key]=n
        loc('Reset').click()
        for term,k,n in [('图书馆','b66',None),('充电机',None,12),('修业大道','r1',None),('d127','D127',1),('t1263','t1263',1)]:
            loc('Find').fill(term);wait()
            if n:assert loc('Total').inner_text().startswith(f'匹配 {n} /'),(term,loc('Total').inner_text())
            if k:
                assert loc('List .lmLine').first.get_attribute('data-id')==k
                loc('Find').press('Enter');choose(k)
        snap('植株调整',True)
        loc('Reset').click()
        loc('Find').fill('找不到此对象xyz');assert loc('List .lmLine').count()==0
        loc('Reset').click();loc('More').click()
        assert loc('List .lmLine').count()==128
        page.evaluate('scrollTo(0,0)')
        for k in ['a2','b66','b67','p1','r5','f110','t1263','h1','D127']:test_pick(k)
        for k in ['u1','u15','u51','u74','u91','m1','m2','m37','m107','m142','m146']:
            test_pick(k)
            props=rows[k]['p']
            other=props.get('最近部件号')or props['最近标线号']
            selector='Detail button[data-gap="'+other+'"]'
            loc(selector).click();wait()
            assert loc(selector).get_attribute('aria-pressed')=='true'
            a,b=map(screen,props['净距端点XY_m'])
            if k in ('u1','u15'):assert math.dist(a,b)>10
            if k=='u15':snap('标线净距')
            loc(selector).click();wait()
            assert loc(selector).get_attribute('aria-pressed')=='false'
            loc('Detail').locator('a[href="#layers/'+other+'"]').click()
            choose(other)
        for k,plate in [('f263','M'),('f271','O'),('f291','N')]:
            load('layers/'+k);choose(k)
            assert '个支承点' in loc('Detail').inner_text()
            assert loc('Detail').locator('a[href="#precinct/'+plate+'"]').count()==1
        roadside={k:r['p']for k,r in rows.items()if k.startswith('f')and r['p']['位置']=='沿路'}
        assert len(roadside)==97 and sum(p['实模支脚数']for p in roadside.values())==148
        for k,p in roadside.items():
            if p['组内序号']!=1:continue
            load('layers/'+k);choose(k)
            detail=loc('Detail').inner_text()
            assert all(t in detail for t in (p['对象'],p['共享网格'],p['支承面'],f"实模支脚 {p['实模支脚数']} 处"))
            assert loc('Detail').locator('a[href="reports/沿路设施承托.json"]').count()==1
            plate='Z' if p['类型']=='五球环灯' else 'Y'
            assert loc('Detail').locator('a[href="#precinct/'+plate+'"]').count()==1
        ramp,=[k for k,row in rows.items() if k.startswith('p') and '铺装面最低Z_m' in row['p']]
        load('layers/'+ramp);choose(ramp)
        assert '0.042 至 0.072 m' in loc('Detail').inner_text()
        snap('知新楼顺坡')
        load('layers/b66');choose('b66')
        assert '图书馆' in loc('Detail').inner_text()
        snap('图书馆')
        loc('Plan').click();assert page.locator('#record h2 span').inner_text()=='66'
        page.locator('#toLayers').click();choose('b66')
        # The atrium is empty even though it lies inside the outer boundary.
        hole=rows['b66']['path'][1]
        xy=sh.Polygon(hole).representative_point()
        page.mouse.click(*screen([xy.x,xy.y]));wait()
        assert loc('Detail').get_attribute('data-id')!='b66'
        load('layers/b67');choose('b67')
        lo,hi=rows['b67']['path'][0][:2]
        assert abs(math.dist(lo,hi)-50.6)<1.e-5
        loc('Ruler').click();assert loc('Snap').is_checked()
        for q in (lo,hi):page.mouse.click(*screen(q))
        wait()
        first=json.loads(loc('MeasureTip').get_attribute('data-xy'))
        distance=float(loc('MeasureTip').get_attribute('data-distance'))
        assert first==[lo,hi] and abs(distance-50.6)<.00001
        snap('公寓测距')
        loc('Slice').click();wait()
        assert loc('Detail').get_attribute('data-id').startswith('section/draw/')
        slice_coords=loc('Detail').get_attribute('data-id').split('/')[-1]
        v=list(map(float,slice_coords.split(',')))
        custom=gs.runs(terrain,v[:2],v[2:])
        assert custom and '50.600 m' in loc('Detail').inner_text()
        custom_delta=compare_profile({'id':'draw','runs':custom})
        loc('Detail').get_by_text('另选两点').click();wait()
        load('layers/b67');choose('b67')
        loc('Ruler').click()
        for q in (lo,hi):page.mouse.click(*screen(q))
        wait()
        loc('Clear').click();wait()
        assert not loc('MeasureTip').get_attribute('data-distance')
        loc('Snap').uncheck()
        a=screen(lo);b=screen(hi);z=frame()[2]
        for q in (a,b):page.mouse.click(*q)
        wait()
        free=float(loc('MeasureTip').get_attribute('data-distance'))
        assert abs(free-math.dist(a,b)/z)<2/z
        loc('View').press('Escape');wait();assert loc('MeasureTip').is_hidden()
        loc('All').click();zoom0=frame()[2]
        loc('Fit').click();assert frame()[2]>zoom0
        loc('Plus').click();x,y,z0,w,h=frame()
        loc('View').hover();page.mouse.wheel(0,-120)
        page.wait_for_function('z=>JSON.parse(lmView.dataset.frame)[2]>z',arg=z0)
        x,y,z,w,h=frame()
        pos=screen([x,y]);page.mouse.move(*pos);page.mouse.down()
        page.mouse.move(pos[0]+82,pos[1]+52,steps=8);page.mouse.up()
        x1,y1,*_=frame()
        assert abs((x1-x)*z+82)<2 and abs((y1-y)*z-52)<2
        loc('View').press('ArrowRight');assert frame()[0]>x1
        loc('View').press('0');assert frame()[2]<z0
        for a,b in [('air_west','p6'),('lake','p22'),('stand_bays','p7'),('51_l','s43'),('shixin','p2')]:
            load(f'revision/{a}/{b}/photo');loc('View').wait_for(state='hidden')
            page.locator('#revRay').click()
            choose(f'ray/{a}/{b}')
            r=next(r for r in atlas['revision']['rows'] if r['id']==a)
            m=next(m for m in r['points'] if m['id']==b)
            assert f"{math.dist(m['xyz'][:2],r['origin'][:2]):.2f}" in loc('Detail').inner_text()
            if a=='air_west':snap('两处檐角',True)
            loc('Detail').get_by_text('返回原片对照').click()
            assert page.locator('#revPick').input_value()==b
            ray_checks.append([a,b])
        load('layers/ray/zhixin/p1')
        loc('Detail').get_by_text('同一位置的照片交会').click()
        choose('cross/C024/2')
        assert loc('Pair').input_value()=='1'
        snap('知新楼交会',True)
        loc('Detail').get_by_text('放大目标附近').click()
        detail=frame()[2]
        loc('Detail').get_by_text('查看两处机位').click()
        assert frame()[2]<detail
        loc('PairPhotos a').nth(1).click()
        assert page.locator('#revPick').input_value()=='s116'
        load('layers/cross/C006/4');choose('cross/C006/4')
        checked=page.evaluate("""async()=>{
          const search=(key,value)=>{const o=document.getElementById('lm'+key);
            o.value=value;o.dispatchEvent(new Event('change'));};
          const records=new Map(CAMPUS.revision.rows.map(q=>[q.id,q]));
          let count=0;
          for(const s of CAMPUS_MAP.cross){
            search('Match',s.号);
            for(const [i,p] of s.组合.entries()){
              if(s.组合.length>1)search('Pair',i);
              const id='cross/'+s.号+'/'+(i+1);
              if(lmDetail.dataset.id!==id||location.hash!=='#layers/'+id)throw Error(id);
              const info=lmDetail.innerText;
              if(!info.includes(p.交会锐角_deg.toFixed(2)+'°')||
                  (p.中点_m?!info.includes(p.中点至模型_m.toFixed(3)+' m'):!info.includes('不推算深度')))throw Error(id+' 说明');
              const pics=lmPairPhotos.querySelectorAll('img');
              if(pics.length!==2)throw Error(id+' 图数');
              await Promise.all(Array.from(pics,v=>v.decode()));
              for(const [n,idx] of p.序.entries()){
                const q=s.读数[idx],r=records.get(q.机位),pic=pics[n],t=r.points.find(u=>u.id===q.点号);
                if(pic.getAttribute('src')!==r.photo||pic.naturalWidth!==r.px[0]||pic.naturalHeight!==r.px[1]||
                    pic.parentElement.parentElement.getAttribute('href')!=='#revision/'+q.机位+'/'+t.id+'/photo')throw Error(id+' 原图');
                const box=pic.getBoundingClientRect();
                for(const [cls,pt]of [['.lmObserved',t.source],['.lmProjected',t.new]]){
                  const tag=pic.parentElement.querySelector(cls).getBoundingClientRect();
                  const dx=tag.x+tag.width/2-(box.x+box.width*pt[0]/r.px[0]);
                  const dy=tag.y+tag.height/2-(box.y+box.height*pt[1]/r.px[1]);
                  if(Math.hypot(dx,dy)>.09)throw Error(id+' 十字与圆圈 '+dx+'/'+dy);
                }
              }
              count++;
            }
          }
          return count;
        }""")
        assert checked==series['全部组合数']==124
        loc('Detail').get_by_text('下一处').click();choose('cross/C001/1')
        loc('Detail').get_by_text('上一处').click();choose('cross/C094/1')
        loc('Detail').get_by_text('放大目标附近').click()
        wait();snap('致广楼最近视线',True)
        loc('Stereo').click()
        assert loc('Find').is_visible() and loc('PairPhotos').is_hidden()
        loc('Sections').click();choose('section/G08')
        deltas={}
        for rec in sections:
            key=rec['id']
            loc('Preset').select_option(key);choose('section/'+key)
            screen(rec['a']);screen(rec['b'])
            if 'peak' in rec:assert f"{rec['peak']:.4f} m" in loc('Height').inner_text()
            deltas[key]=compare_profile(rec)
            if key in ('P01','G08'):
                snap('断面'+key,True)
            loc('Station').press('Home')
            assert '距 A 0.000 m' in loc('Height').inner_text()
            loc('Station').press('End')
            assert f"距 A {rec['length']:.3f} m" in loc('Height').inner_text()
        load('layers/section/draw/1800,1800,1810,1801')
        assert '超出所查顶面' in loc('Height').inner_text()
        assert loc('Detail').get_by_text('导出本段 CSV').count()==0
        assert len(deltas)==13
        for w,h in SIZES:
            page.set_viewport_size({'width':w,'height':h})
            load('layers/section/P02');check_width()
            if w==390:snap('手机断面',True)
            load('layers/cross/C006/4');check_width()
            load('layers/t1263');check_width()
            load('layers/b67');check_width()
            loc('Ruler').click();wait();check_width()
            loc('Ruler').click();loc('Fit').click();wait()
            if w==390:snap('手机',True)
        # Real touch events in a mobile-sized viewport, including pinch.
        page.set_viewport_size({'width':390,'height':844})
        load('layers/b67')
        point=screen(rows['b67']['xy'])
        page.touchscreen.tap(*point);choose('b67')
        cdp=page.context.new_cdp_session(page)
        def touch(kind,gap):
            items=[] if not gap else [{'id':i,'x':point[0]+side*gap,'y':point[1]}for i,side in enumerate([-1,1])]
            cdp.send('Input.dispatchTouchEvent',{'type':'touch'+kind,'touchPoints':items})
        before=frame()[2];touch('Start',20);touch('Move',47);touch('End',0)
        after=frame()[2]
        assert after/before>2,(before,after)
        version=browser.version;browser.close()
    assert not bad and not network,(bad,network)
    report={'版本':VERSION,'浏览器':'Chromium '+version,'协议':'file 离线','视口':SIZES,'要素数':len(rows),
            '图层':{o['title']:len(o['rows']) for o in groups.values()},'平面坐标对数':coords,
            '图层坐标最大回转差_mm':largest,'图上点选':taps,'筛选结果':filter_counts,
            '测距':{'吸附点':first,'已知跨度_m':50.60,'平面读数_m':round(distance,6),'未吸附读数_m':round(free,6)},
            '视线点号':badges,'平面视线与照片往返':ray_checks,'双向视线组合数':checked,
            '断面数':len(sections),'断面顶面数':profiles['CAD顶面数'],'自选断面最大差_m':custom_delta,
            '各断面平距及高度最大差_m':deltas,
            '检查':['对照存档与 GIS 的局部坐标','检索、点击和重叠选择','界内外及首轮移动筛选','图书馆内院','公寓南边跨度',
                  '滚轮、触屏、键盘缩放平移','图层开关及本地下载链接','图册和总图往返','页面宽度与联网检查'],
            '双指实测比例':round(after/before,4),'分层地图SHA256':digest(OUTPUT),
            '程序SHA256':{p:digest(ROOT/p)for p in ('成果对照.html','assets/layers.js','assets/sections.js','assets/layers.css','assets/atlas.js','assets/revision.js','assets/atlas-data.js')},
            '外部请求':network,'页面或读取错误':bad}
    if write:(R/'分层地图检查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print('分层地图',len(rows),coords,largest,taps,filter_counts,report['测距'],report['双指实测比例'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--screens',action='store_true')
    parser.add_argument('--no-write',action='store_true')
    args=parser.parse_args()
    run(args.screens,not args.no_write)
