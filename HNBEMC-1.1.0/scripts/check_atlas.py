"""Open the atlas from disk with no network, test each view and its controls."""
from pathlib import Path
import argparse,json,sys,hashlib,csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from playwright.sync_api import sync_playwright
from PIL import Image
from check_panorama import tour_test
from check_trio import check as trio_test
from project_version import VERSION, BLENDS
from siteplan import OX,OY,S as PLAN_SCALE
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote

class LinkedFiles(HTMLParser):
    def __init__(self):
        super().__init__();self.links=set()
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name not in ['href','src'] or not value or value.startswith('#'):continue
            url=urlsplit(value)
            if not url.scheme:self.links.add(unquote(url.path))

def inspect(draft=False,captures=False):
    pagefile=ROOT/'成果对照.html'
    raw=(ROOT/'assets/atlas-data.js').read_text(encoding='utf8').strip()
    data=json.loads(raw.removeprefix('window.CAMPUS=').removesuffix(';'))
    assert data['draft']==draft,'先运行 scripts/atlas.py 生成正式图册'
    poses=json.loads((ROOT/'data/photo_poses.json').read_text('utf8'))
    assert (len(data['views']),len(data['photos']),len(data['buildings']))==(13,len(poses),67)
    stats=json.loads((ROOT/'reports/实景精度对比.json').read_text('utf8'))
    old=json.loads((ROOT/'data/baseline_poses.json').read_text('utf8'))
    baseline=json.loads((ROOT/'reports/对照版_文件基线.json').read_text('utf8'))['对照版文件']
    proxies=json.loads((ROOT/'reports/对照版_对照图来源.json').read_text('utf8'))
    assert len(poses)==stats['方向数']>=60 and {p['id'] for p in data['photos']}==set(poses)
    assert data['version']==VERSION and data['model']=='blender/'+BLENDS[-1]
    assert len(old)==47 and set(poses)-set(old)==set(stats['新增方向'])
    review=json.loads((ROOT/'reports/照片特征复投.json').read_text('utf8'))
    markers=json.loads((ROOT/'reports/检验点与存档构件.json').read_text('utf8'))
    attached={(v['机位'],v['点号']):v for v in markers['逐项']}
    assert len(attached)==markers['读数']==stats['独立检验']['点数']
    assert data['pointLocations']==markers['不同空间坐标数']==len({tuple(v['坐标_m']) for v in attached.values()})
    assert {p['id'] for p in data['photos'] if p.get('points')}==review['机位'].keys()==poses.keys()
    with (ROOT/'reports/实景精度逐点.csv').open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    assert data['planAxes']==[OX,OY,PLAN_SCALE]
    for p in data['photos']:
        assert p['camera']==poses[p['id']]['pos'] and p['oldCamera']==old.get(p['id'],{}).get('pos')
        assert p['added']==(p['id'] not in old)
        stored=[r for r in rows if r['机位']==p['id']]
        assert len(stored)==len(p['points'])==review['机位'][p['id']]['点数']
        for i,r in enumerate(p['points']):
            ref=review['机位'][p['id']]['特征'][i]
            assert [r[f] for f in ('name','kind','xyz','measured','projected','delta')]==[
                  ref[f] for f in ('地物','类别','工程坐标_m','照片_px','复投_px','图像偏差_px')]
            assert r['role']==stored[i]['用途'] and r['name']==stored[i]['地物'] and int(stored[i]['点号'])==i+1
            link=attached.get((p['id'],i+1))
            assert ('part' in r)==(link is not None)==(r['role']=='verify')
            if link:
                assert link['地物']==r['name'] and link['坐标_m']==r['xyz']
                assert r['part']==dict(name=link['对象'],face=link.get('面序号'),kind=link['取点部位'],char=link.get('字符'))
            if p['added']:assert r['prevPixel'] is None and r['old'] is None
            else:
                assert r['prevPixel']==json.loads(stored[i]['对照版像素']) and r['prevXYZ']==json.loads(stored[i]['对照版坐标'])
                assert r['old']==float(stored[i]['旧偏差px'])
    assert sum(len(p['points']) for p in data['photos'])==review['特征点数']==len(rows)>=820
    assert data['measure']['overall']['drop']==stats['独立检验']['等权方向下降%']
    assert all(set(row['references'])<=poses.keys() and row['basis'] for row in data['buildings'])
    tags=LinkedFiles();tags.feed(pagefile.read_text('utf8'));tags.close()
    def digest(rel):
        with (ROOT/rel).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
    for v in data['views']:
        tags.links.update([v['img'],v['full'],v['old'],'assets/views/s'+v['id']+'.webp'])
        assert proxies[v['id']]['预览SHA256']==digest(v['old'])
        assert baseline[v['full']]==proxies[v['id']]['对照版成图SHA256']
    for p in data['photos']:
        tags.links.update([p['photo'],p['preview'],p['report']])
        if p['prior']:
            assert p['prior']=='assets/baseline/REF_'+p['id']+'.png'
            tags.links.add(p['prior'])
            assert baseline['reports/实拍复核/REF_'+p['id']+'.png']==digest(p['prior'])
        if not draft:
            for prop in ('photo','preview'):
                with Image.open(ROOT/p[prop]) as im:assert list(im.size)==p['px'],p['id']
    assert len(data['stages'])==2 and len(data['recent'])>=8
    for s in data['stages']:
        assert len(s['parts'])==3
        tags.links.update(r['img'] for r in s['parts'])
    for pic in data['recent']:tags.links.add(pic['img'])
    for item in data['buildings']:
        if not urlsplit(item['src']).scheme:tags.links.add(item['src'])
    tags.links.update(['data/baseline_poses.json',data['model']])
    for prefix in ('renders/09_校园总平面','reports/白模编号对照'):
        for ext in ('.png','.svg'):tags.links.add(prefix+ext)
    for k in tags.links:
        file=(ROOT/k).resolve()
        assert file.is_relative_to(ROOT),k
        if draft and (not file.exists() or k.startswith('renders/')):continue
        assert file.is_file() and file.stat().st_size>48,k
        if k.endswith('.webp'):
            with Image.open(file) as im:
                if not draft:
                    expected=(960,540) if file.stem.startswith(('white','detail','final')) else (320,180) if file.stem.startswith('s') else (2560,1440)
                    assert im.size==expected,(k,im.size)
                im.load()
    problems=[];remote=[];tested=[];counts={}
    folder=ROOT/'reports/audit/浏览检查'
    if captures:folder.mkdir(parents=True,exist_ok=True)
    def save(name):
        if captures:page.screenshot(path=str(folder/(name+'.png')),animations='disabled',full_page=True)
    def images(selector):
        page.wait_for_function('''sel=>{ const a=Array.from(document.querySelectorAll(sel));
         return a.length>0 && a.every(im=>im.complete && im.naturalWidth>0); }''',arg=selector)
    def check_positions(photo,version):
        # Read back both marker transforms, their local coordinates and the
        # active viewBox. Do not rely on option changes alone as a UI test.
        checked=page.evaluate("""([id,version])=>{
          const rec=window.CAMPUS.photos.find(p=>p.id===id);
          const q=s=>document.querySelector(s),el=q('#pointSelect');
          const old=version==='baseline',pos=old?rec.oldCamera:rec.camera;
          const [ox,oy,scale]=window.CAMPUS.planAxes;
          const coords=a=>a.map(x=>x.toFixed(3)).join(' , ');
          return Array.from(el.options).every((opt,k)=>{
            el.selectedIndex=k;el.dispatchEvent(new Event('change'));
            const ref=rec.points[k],xyz=old?ref.prevXYZ:ref.xyz;
            const map=q('#pointPlan'),bounds=map.viewBox.baseVal;
            const marker=(sel,p)=>{
              const t=q(sel).transform.baseVal.getItem(0).matrix;
              return Math.abs(t.e-ox-scale*p[0])<.002&&Math.abs(t.f-oy+scale*p[1])<.002&&
                t.e>bounds.x&&t.e<bounds.x+bounds.width&&t.f>bounds.y&&t.f<bounds.y+bounds.height;
            };
            const cursor=!old&&rec.projection==='PERSP',part=cursor&&ref.part;
            const association=(q('#modelInspect').hidden===!cursor&&q('#storedRelation').hidden===!part&&
               q('#storedCamera').textContent===(cursor?'REF_'+id+' · '+String(k+1).padStart(2,'0')+' 号点':'')&&
               q('#storedObject').textContent===(part?part.name:'')&&(!part||
               (q('#storedMember').textContent.includes(part.kind)&&
                q('#storedMember').textContent.includes(part.face==null?part.char:String(part.face)))));
            const delta=q('#pointDelta').innerText;
            const covered=[q('#pointA'),q('#pointB'),map].every(c=>
               c.dataset.version===version&&c.dataset.point===id+'-'+k);
            return association&&covered&&[q('#pointA'),q('#pointB')].every(c=>c.width>0&&c.height>0)&&
              q('#pointA').dataset.scale===q('#pointB').dataset.scale&&delta.includes('px')&&
              marker('#siteEye',pos)&&marker('#siteTarget',xyz)&&
              q('#siteCamera').textContent===coords(pos)&&q('#sitePoint').textContent===coords(xyz)&&
              q('#siteSpan').textContent.includes(Math.hypot(pos[0]-xyz[0],pos[1]-xyz[1]).toFixed(2));
          });
        }""",[photo['id'],version])
        assert checked,(photo['id'],version)
        return len(photo['points'])
    def same_width(w,area):
        extent=page.evaluate('Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)')
        assert extent<=w+1,(area,'水平溢出',w,extent)
    def go(where):
        page.locator(f'nav [data-page="{where}"]').click()
        page.wait_for_selector('nav a[aria-current][data-page="'+where+'"]')
    with sync_playwright() as pw:
        cfg={} if Path(pw.chromium.executable_path).is_file() else {'channel':'chrome'}
        browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],**cfg)
        page=browser.new_page(viewport={'width':1440,'height':925},offline=True,reduced_motion='reduce')
        page.set_default_timeout(16000)
        page.on('pageerror',lambda e:problems.append(str(e)))
        page.on('requestfailed',lambda r:problems.append(r.url+' '+str(r.failure)) if 'ERR_ABORTED' not in str(r.failure) else None)
        page.on('request',lambda r:remote.append(r.url) if r.url.startswith(('https:','http:')) else None)
        page.goto(pagefile.as_uri()+'#compare/01',wait_until='load')
        page.evaluate('document.fonts.ready')
        page.wait_for_selector('.thumb[aria-current]')
        assert VERSION in page.title()
        assert page.locator('#modelDownload').get_attribute('href')==data['model']
        assert page.locator('#modeControls [data-mode="current"]').inner_text()==VERSION
        assert page.locator('#mainStage .rightFlag').inner_text()==VERSION
        assert VERSION in page.locator('#mainStage .scrubber').get_attribute('aria-label')
        images('#mainStage img, .thumb img')
        save('01_版本')
        assert page.locator('.thumb').count()==len(data['views'])==13
        for i,scene in enumerate(data['views']):
            page.locator('.thumb').nth(i).click()
            images('#mainStage img')
            assert page.locator('#galleryTitle').inner_text()==scene['title']
            assert page.locator('#fullArt').get_attribute('href')==scene['full']
            assert page.locator('#mainStage .old').get_attribute('src')==scene['old']
            assert page.locator('#mainStage .new').get_attribute('src')==scene['img']
            assert page.locator('#mainStage .scrubber').is_visible()
            page.locator('#mainStage .scrubber').press('Home')
            assert page.locator('#mainStage input').input_value()=='0'
            page.locator('#mainStage .scrubber').press('End')
            assert page.locator('#mainStage input').input_value()=='100'
        counts['同机位对照']=len(data['views'])
        page.locator('#modeControls [data-mode="baseline"]').click()
        assert page.locator('#mainStage').get_attribute('data-mode')=='baseline'
        page.locator('#modeControls [data-mode="current"]').click()
        assert not page.locator('#mainStage .old').is_visible()
        page.locator('#modeControls [data-mode="both"]').click()
        box=page.locator('#mainStage').bounding_box()
        x,y,w,h=[box[k]for k in ('x','y','width','height')]
        page.mouse.move(x+.35*w,y+.52*h);page.mouse.down()
        page.mouse.move(x+.61*w,y+.52*h,steps=10);page.mouse.up()
        assert 58<=float(page.locator('#mainStage input').input_value())<=64
        page.locator('#widen').click();page.wait_for_selector('dialog[open]')
        page.locator('dialog .scrubber').focus()
        page.keyboard.press('Home')
        assert page.locator('#mainStage input').input_value()=='0'
        page.keyboard.press('Escape');page.wait_for_selector('dialog[open]',state='hidden')
        page.locator('body').evaluate('()=>document.activeElement.blur()')
        page.keyboard.press('ArrowRight')
        assert page.locator('#galleryTitle').inner_text()==data['views'][0]['title']
        page.locator('#linkPhoto').click()
        assert page.locator('#photoSelect').input_value()=='gate_east'
        assert page.locator('#versionControls [data-version="current"]').inner_text()==VERSION
        assert page.locator('.reference').count()==len(data['photos'])
        count_old=0
        counts['当前版特征点定位']=counts['对照版特征点定位']=0
        for i,p in enumerate(data['photos']):
            page.select_option('#photoSelect',p['id'])
            images('#pair img')
            assert page.locator('#photoTitle').inner_text()==p['title']
            assert page.locator('#photoA').get_attribute('src')==p['photo']
            assert page.locator('#photoB').get_attribute('src')==p['preview']
            assert (page.locator('#panoOpen').count()==1)==any(p['id'] in s['faces'] for s in data['tours'])
            assert page.locator('#trioOpen').count()==int(bool(p['prior']))
            if p['prior']:assert page.locator('#trioOpen').get_attribute('href')=='#photos/'+p['id']+'/trio'
            if p['id']=='lake':assert '中心柱面投影' in page.locator('#photoMeta').inner_text()
            if p.get('report'):assert page.locator('#photoMeta a').get_attribute('href')==p['report']
            page.locator('#photoCompare').click()
            images('dialog img')
            assert page.locator('dialog .old').get_attribute('src')==p['photo']
            assert page.locator('dialog .new').get_attribute('src')==p['preview']
            area=page.locator('dialog .samePhoto').bounding_box()
            assert abs(area['width']-area['height']*p['px'][0]/p['px'][1])<1,p['id']
            if p['id']=='track':
                page.keyboard.press('Home')
                assert page.locator('dialog .scrubber').input_value()=='0'
                page.keyboard.press('End')
                assert page.locator('dialog .scrubber').input_value()=='100'
            if p['id']=='lake':save('02_东湖叠放')
            page.keyboard.press('Escape')
            page.wait_for_selector('dialog[open]',state='hidden')
            if p['id']=='library_west':save('02_照片')
            visible=page.locator('#pointReview').is_visible()
            assert visible==bool(p.get('points')),p['id']
            if visible:
                page.locator('#pointReview summary').click()
                page.wait_for_selector('#pointB[data-point="'+p['id']+'-0"]')
                n=len(p['points'])
                assert page.locator('#pointSelect option').count()==n
                page.locator('#pointLocate').click()
                page.wait_for_selector('#pointPlan[data-point="'+p['id']+'-0"]')
                assert page.locator('#sitePaper').get_attribute('href')=='renders/09_校园总平面.svg'
                counts['当前版特征点定位']+=check_positions(p,'current')
                page.locator('#nextPoint').click()
                assert page.locator('#pointSelect').input_value()=='0'
                page.locator('#prevPoint').click()
                assert page.locator('#pointSelect').input_value()==str(n-1)
                if p['prior']:
                    page.locator('#versionControls [data-version="baseline"]').click()
                    images('#pair img')
                    assert page.locator('#photoB').get_attribute('src')==p['prior']
                    assert page.locator('#previewFull').get_attribute('href')==p['prior']
                    assert page.locator('#photoMeta a').get_attribute('href')=='data/baseline_poses.json'
                    page.wait_for_selector('#pointA[data-version="baseline"]')
                    assert '对照版' in page.locator('#pointXYZ').inner_text()
                    counts['对照版特征点定位']+=check_positions(p,'baseline')
                    page.locator('#photoCompare').click()
                    images('dialog img')
                    assert page.locator('dialog .new').get_attribute('src')==p['prior']
                    page.keyboard.press('Escape');page.wait_for_selector('dialog[open]',state='hidden')
                    page.locator('#versionControls [data-version="current"]').click()
                    images('#pair img')
                    page.wait_for_selector('#pointB[data-version="current"]')
                    count_old+=1
                else:
                    assert page.locator('#versionControls [data-version="baseline"]').is_disabled()
                    assert not page.locator('#pointSwap').is_visible()
                    assert '早期对照版未收录此机位' in page.locator('#photoStats').inner_text()
                page.select_option('#pointScale','4')
                if p['id']=='gym':
                    page.locator('#pointSwap').click()
                    page.wait_for_selector('#pointB[data-version="baseline"]')
                    page.locator('#pointSwap').click()
                    page.wait_for_selector('#pointB[data-version="current"]')
                    page.locator('[data-extent="all"]').click()
                    assert page.locator('#pointPlan').get_attribute('viewBox')=='957 68 3295 2384'
                    page.locator('[data-extent="near"]').click()
                    assert page.locator('#pointPlan').get_attribute('viewBox')!='957 68 3295 2384'
                    page.locator('#pointReview').scroll_into_view_if_needed()
                    if captures:page.locator('#pointReview').screenshot(path=str(folder/'02_特征点.png'))
                    k=next(i for i,r in enumerate(p['points']) if r['role']=='verify')
                    page.select_option('#pointSelect',str(k))
                    page.wait_for_selector('#storedObject')
                    assert page.locator('#storedObject').text_content()==attached[(p['id'],k+1)]['对象']
                    if captures:page.locator('#pointReview').screenshot(path=str(folder/'02_构件定位.png'))
                page.select_option('#pointScale','2')
                page.locator('#pointLocate').click()
                assert not page.locator('#pointSite').is_visible()
                page.locator('#pointReview summary').click()
        for sel in ['#photoZoom','#modelZoom']:
            page.locator(sel).click();images('dialog img');page.locator('#dismiss').click()
        page.locator('.reference').nth(1).click()
        assert page.locator('#photoSelect').input_value()=='library_east'
        counts['实拍对照']=len(data['photos'])
        assert count_old==len(old)
        counts['对照版实拍切换']=count_old
        counts['实拍滑动叠放']=len(data['photos'])
        counts['局部放大机位']=review['机位数']
        counts['照片特征点']=review['特征点数']
        counts['Blender面板点号']=sum(len(p['points']) for p in data['photos'] if p['projection']=='PERSP')
        counts['检验点构件定位']=len(attached)
        assert counts['当前版特征点定位']==review['特征点数']
        assert counts['对照版特征点定位']==stats['共同方向全部点']['点数']
        for group,howmany in [('added',len(stats['新增方向'])),('test',stats['独立检验']['方向数']),('all',len(poses))]:
            page.locator('[data-group="'+group+'"]').click()
            assert page.locator('.reference:visible').count()==howmany
        go('measure')
        directions=data['measure']['directions']
        testedPoints=0
        assert page.locator('.compareRow').count()==len(directions)==stats['独立检验']['方向数']
        assert str(stats['独立检验']['等权方向下降%']) in page.locator('#measureValue').inner_text()
        assert str(stats['去除球场横向机位的检验']['等权方向下降%']) in page.locator('#withoutCourt').inner_text()
        assert str(markers['不同空间坐标数']) in page.locator('#sampleNote').inner_text()
        save('03_核验')
        for i,r in enumerate(directions):
            row=page.locator('.compareRow').nth(i)
            assert f"{r['b']:.3f}" in row.inner_text()
            row.click()
            page.wait_for_selector('#pointB[data-point="'+r['id']+'-'+str(r['indices'][0])+'"]')
            assert page.locator('#photoSelect').input_value()==r['id']
            for k in r['indices']:
                page.select_option('#pointSelect',str(k))
                assert '独立检验' in page.locator('#pointUse').inner_text()
                assert page.locator('#pointLink').get_attribute('href')=='#photos/'+r['id']+'/p'+str(k+1)
                testedPoints+=1
            go('measure')
        assert testedPoints==stats['用途计数']['verify']
        counts['独立检验点']=testedPoints
        growth=page.locator('.regression')
        assert growth.count()==len(stats['全部退步检验点'])
        for i in range(growth.count()):
            title=growth.nth(i).inner_text()
            growth.nth(i).click()
            page.wait_for_selector('#pointB[data-version="current"]')
            assert '独立检验' in page.locator('#pointUse').inner_text()
            assert page.locator('#photoTitle').inner_text() in title
            assert page.evaluate("document.querySelector('#pointSelect').selectedOptions[0].text.split('　')[1].split(' · ')[0]") in title
            go('measure')
        counts['退步点链接']=growth.count()
        # Resolve every row against the source observations and the numerical
        # report. In these two views the default target is the largest current model error.
        by_id={p['id']:p for p in data['photos']}
        for group,key,source,totals,summary,label in [
            ('legacy','baseline','沿用读数','沿用读数','#originalReadings','沿用读数'),
            ('common','shared','同点比较','共同方向全部点','#commonReadings','共同方向')]:
            target='#measure/'+group
            page.select_option('#measureGroup',group)
            page.wait_for_selector(f'#measureRows[data-group="{group}"]')
            assert page.evaluate('location.hash')==target
            total=stats[totals]
            assert f"{abs(total['等权方向下降%']):.2f}%" in page.locator(summary).inner_text()
            assert f"{total['方向数']} 个方向，{total['点数']} 个点" in page.locator('#measureHint').inner_text()
            assert page.locator('.compareRow').count()==len(data['measure'][key])==total['方向数']
            rendered=page.locator('.compareRow').evaluate_all("""rows=>rows.map(r=>[
               r.hash,...['strong','small','.barOld','.barNew'].map(s=>r.querySelector(s).textContent)])""")
            seen=set()
            last=float('inf')
            count=0
            for i,r in enumerate(data['measure'][key]):
                k=r['id']
                assert k not in seen and k in old
                seen.add(k)
                rec=stats['逐方向'][k][source]
                assert r['a']==rec['等权方向对照版均值‰'] and r['b']==rec['等权方向当前版均值‰']<=last
                last=r['b']
                points=by_id[k]['points']
                indices=[j for j,p in enumerate(points) if group=='common' or p['role']=='legacy']
                indices.sort(key=lambda j:-points[j]['delta'])
                assert indices==r['indices'] and len(indices)==r['n']==rec['点数']
                count+=len(indices)
                href=f'#photos/{k}/p{indices[0]+1}'
                assert rendered[i]==[href,poses[k]['title'],f"{len(indices)} 点",f"{r['a']:.3f}",f"{r['b']:.3f}"],k
            assert count==total['点数']
            counts[label+'表行数']=len(seen)
            counts[label+'表点数']=count
            if group=='common':save('03_共同方向')
            first=data['measure'][key][0]
            page.locator('.compareRow').first.click()
            page.wait_for_selector('#pointB[data-version="current"][data-point="'+first['id']+'-'+str(first['indices'][0])+'"]')
            assert page.evaluate('location.hash')==rendered[0][0]
            page.go_back()
            page.wait_for_selector(f'#measureRows[data-group="{group}"]')
            assert page.locator('#measureGroup').input_value()==group and page.evaluate('location.hash')==target
        go('measure')
        assert page.locator('#measureGroup').input_value()=='verify' and page.locator('.compareRow').count()==len(directions)
        assert growth.count()==counts['退步点链接']
        go('map')
        page.wait_for_function('document.querySelectorAll("#outlines path").length===67')
        assert '图书馆' in page.locator('#record h2').inner_text()
        save('04_地图')
        page.locator('#record .related a').first.click()
        assert page.locator('#photoSelect').input_value()=='library_east'
        go('map')
        for row in data['buildings']:
            page.locator('#query').fill(str(row['id']))
            page.locator('#query').press('Enter')
            assert row['obj']==page.locator('#record code').inner_text(),row['tag']
            assert row['tag']==page.locator('#outlines path.active').get_attribute('data-tag')
            assert row['basis']==page.locator('#record .basis').inner_text()
            assert page.locator('#record .related a').evaluate_all('els=>els.map(a=>a.hash.split("/")[1])')==row['references']
        counts['总图要素']=67
        counts['楼栋与照片链接']=sum(len(row['references'])for row in data['buildings'])
        page.locator('#query').fill('时新楼')
        page.locator('#query').press('Enter')
        assert '1318426240' in page.locator('#record code').inner_text()
        page.locator('#query').fill('52')
        page.locator('#query').press('Enter')
        assert '1318426232' in page.locator('#record code').inner_text()
        page.locator('#query').fill('没有此楼')
        assert page.locator('#buildList button').count()==0
        page.locator('#resetFilter').click()
        assert page.locator('#buildList button').count()==67
        page.locator('[data-layer=mono]').click()
        assert page.locator('#mapSvg').get_attribute('href').endswith('白模编号对照.svg')
        page.locator('#outlines path[data-tag="01"]').click()
        assert '致美楼' in page.locator('#record h2').inner_text()
        page.locator('[data-zoom="1"]').click()
        plan=page.locator('#plan')
        before=plan.get_attribute('viewBox')
        rect=plan.bounding_box()
        px=rect['x']+rect['width']*.6;py=rect['y']+rect['height']*.55
        page.mouse.move(px,py);page.mouse.down();page.mouse.move(px-90,py-35,steps=6);page.mouse.up()
        assert before!=plan.get_attribute('viewBox')
        page.locator('#fitMap').click()
        assert plan.get_attribute('viewBox')=='957 68 3295 2384'
        page.locator('[data-layer=site]').click()
        go('notes')
        images('.outlineFig img')
        for item in data['stages']:
            page.locator(f'[data-shot="{item["shot"]}"]').click()
            images('#studyStrip img')
            assert page.locator('#studyStrip img').evaluate_all('els=>els.map(e=>e.getAttribute("src"))')==[r['img'] for r in item['parts']]
        counts['三阶段对照']=len(data['stages'])
        pics=page.locator('#recentStrip img')
        assert pics.count()==len(data['recent'])
        pics.last.scroll_into_view_if_needed()
        images('#recentStrip img')
        counts['近期外景']=pics.count()
        save('05_说明')
        page.locator('.outlineFig a[href="#photos/guang_porch/pan"]').click()
        page.wait_for_selector('#panField[data-ready="55"]')
        page.keyboard.press('Escape')
        page.wait_for_selector('dialog[open]',state='hidden')
        go('notes')
        page.locator('.outlineFig a[href="#map/66"]').click()
        assert '图书馆' in page.locator('#record h2').inner_text()
        for w,h in [(1560,910),(1280,800),(1024,768),(800,1024),(390,844),(320,640)]:
            page.set_viewport_size({'width':w,'height':h})
            for where in ('compare','photos','measure','map','notes'):
                go(where);same_width(w,where)
                if where=='compare':images('#mainStage img')
                if where=='measure':
                    for group in ('common','legacy','verify'):
                        page.select_option('#measureGroup',group)
                        page.wait_for_selector(f'#measureRows[data-group="{group}"]')
                        same_width(w,where+'/'+group)
                        assert page.locator('#measureRows').evaluate('(r)=>r.scrollWidth<=r.clientWidth+1')
                        if w==390 and group=='common':save('390_共同方向')
                if where=='photos':
                    images('#pair img')
                    page.select_option('#photoSelect','library_front')
                    images('#pair img')
                    if not page.locator('#pointReview').evaluate('(d)=>d.open'):page.locator('#pointReview summary').click()
                    page.select_option('#pointScale','8')
                    page.wait_for_selector('#pointB[data-point^="library_front-"]')
                    page.locator('#pointLocate').click()
                    page.wait_for_selector('#pointPlan[data-point^="library_front-"]')
                    same_width(w,'特征复核')
                    if w==390 and captures:page.locator('#pointReview').screenshot(path=str(folder/'390_特征点.png'))
                    page.locator('#pointLocate').click()
                    page.locator('#pointReview summary').click()
                    page.locator('#photoCompare').click()
                    images('dialog img')
                    area=page.locator('dialog .samePhoto').bounding_box()
                    assert area['x']>=0 and area['x']+area['width']<=w and area['y']+area['height']<=h+1
                    page.keyboard.press('Escape')
                if w==390 or (w==1280 and where=='compare'):save(str(w)+'_'+where)
            tested.append([w,h])
        # Shared links may predate the role-based suffix. Copying either link
        # from the viewer must produce the same canonical baseline address.
        prior=next(p for p in data['photos'] if p['prior'])
        point='#photos/'+prior['id']+'/p1'
        for suffix in ('/baseline','/v2',''):
            page.goto(pagefile.as_uri()+point+suffix)
            page.reload()
            role='baseline' if suffix else 'current'
            page.wait_for_selector(f'#pointB[data-version="{role}"][data-point="{prior["id"]}-0"]')
            assert page.locator('#photoB').get_attribute('src')==prior['prior' if suffix else 'preview']
            assert page.locator('#pointLink').get_attribute('href')==point+('/baseline' if suffix else '')
        page.goto(pagefile.as_uri()+'#map/67')
        page.reload()
        page.wait_for_selector('#record h2')
        assert '公寓' in page.locator('#record h2').inner_text()
        trio=trio_test(page,pagefile.as_uri(),data,captures,folder)
        counts['三图同看']=trio['方向数']
        pano=tour_test(page,pagefile.as_uri(),data,captures,folder)
        counts['同步环看站点']=pano['站点数']
        counts['同步环看方向']=pano['水平方向数']
        engine=browser.version
        browser.close()
    result={'访问方式':'本地 file 协议，网络关闭','浏览器':'Chromium '+engine,'视口':tested,'测试':counts,
            '同步环看':pano,'三图同看':trio,
            '功能':['八处全景四向转动、投影抽查、接缝及分屏控制','原片与两版画面同步平移缩放','分界线拖动和键盘','版本选择','放大及退出','照片切换','特征点复核与同步放大','两版机位和特征点总图定位','当前版透视机位点号及留出点存档物件','总图定位','楼栋名、编号和 ID 查询','对照版与当前版同幅切换','分方向检验与退步点跳转','分方向查看沿用读数与全部共同方向','阶段预览和近期资料','缩放平移','白模切换','离线跳转和深层链接'],
            '本地链接':len(tags.links),'外部请求':remote,'载入或脚本异常':problems,'预稿':draft}
    print(json.dumps(result,ensure_ascii=False))
    assert not problems and not remote
    if not draft:(ROOT/'reports/图册检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--draft',action='store_true')
    cli.add_argument('--screens',action='store_true')
    args=cli.parse_args();inspect(args.draft,args.screens)
