"""Exercise the portable close-ups, georeferencing diagrams and field bookmarks offline."""
from pathlib import Path
import argparse
import json
import sys
from project_version import PLATE_IDS, VERSION

ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports'
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from playwright.sync_api import sync_playwright

SHEETS={'plan':'规划总图对照','surface':'地表采样示意','field':'复测布点建议'}
SIZES=[[1560,1030],[1366,768],[1191,800],[1024,760],[961,768],[960,810],
       [768,1024],[651,732],[650,750],[390,844],[320,640]]


def inspect(screens=False,write=True):
    import atlas
    data=json.loads((ROOT/'assets/atlas-data.js').read_text('utf8').strip().removeprefix('window.CAMPUS=').removesuffix(';'))
    site=data['site']
    assert data['draft'] is False and data['version']==VERSION
    assert site==json.loads(json.dumps(atlas.field_records(False,False,thumbnails=False)))
    keys=[p['id'] for p in site['plates']]
    assert keys==list(PLATE_IDS)
    marks={p['id']:p for p in site['points']}
    assert len(marks)==48 and sum(p['mode']!='仅平面' for p in marks.values())==34
    proof=json.loads((R/'成图检查.json').read_bytes())
    output=R/'audit/场地页面'
    if screens:output.mkdir(parents=True,exist_ok=True)
    url=(ROOT/'成果对照.html').as_uri()
    bad=[];net=[];links=set();shots={};taps=[];selects=[]
    def save(name):
        if screens:page.screenshot(path=str(output/(name+'.png')),animations='disabled',full_page=True)
    def visit(ref):
        page.goto(url+ref,wait_until='load')
        page.wait_for_function('k=>location.hash===k',arg=ref)
    def decode(q):
        return loc(q).evaluate('async img=>{await img.decode();return [img.naturalWidth,img.naturalHeight]}')
    def plate(p):
        k=p['id']
        assert page.url.endswith('#precinct/'+k) and loc('#precinct').is_visible(),k
        assert loc('#plateTitle').text_content()==p['name'] and loc('#plateNote').text_content()==p['note']
        assert loc('#plateImage').get_attribute('src')==loc('#plateFull').get_attribute('href')==p['file']
        assert decode('#plateImage')==proof['场地详图'][Path(p['file']).name]['尺寸']==p['px']
        assert loc('#plateStrip a[aria-current]').get_attribute('href')=='#precinct/'+k
        assert loc('#plateReset').text_content()=='适应'
        thumb='#plateStrip a[aria-current] img'
        assert loc(thumb).get_attribute('src')==p['thumb']
        size=decode(thumb)
        assert size==[362 if k=='H' else 579,362]
        shots[k]=size
    def sheet(k):
        title=SHEETS[k]
        assert loc('#survey').is_visible() and page.url.split('#')[-1].startswith('survey/'+k)
        file='reports/'+title+'.svg'
        assert loc('#sheetTitle').text_content()==title and loc('#sheetVector').get_attribute('href')==file
        assert loc('#sheetImage').get_attribute('src')==file and decode('#sheetImage')==proof['复核图纸'][title+'.svg']['尺寸']
        assert loc('#sheetTabs a[aria-current]').get_attribute('href')=='#survey/'+k
        assert loc('#fieldChoice').is_visible()==loc('#sheetCursor').is_visible()==(k=='field')
    def check_link(sel,ref):
        assert loc(sel).get_attribute('href')==ref
        if not ref.startswith('#'):
            q=(ROOT/ref).resolve(strict=True)
            assert q.is_relative_to(ROOT) and q.is_file()
        elif ref not in links:
            loc(sel).click()
            assert page.url.endswith(ref),ref
            route,*parts=ref[1:].split('/')
            if route=='revision':
                assert loc('#revSelect').input_value()==parts[0] and loc('#revPick').input_value()==parts[1],ref
                assert loc('#revSheet').is_visible()
            elif route=='map':
                assert loc('#record h2 span').text_content()==parts[0]
            elif route=='survey':
                sheet(parts[0])
            else:raise AssertionError(ref)
            page.go_back()
        links.add(ref)
    def point(p):
        k=p['id'];expected=p['xyz'][:2 if p['mode']=='仅平面' else 3]
        assert loc('#fieldSelect').input_value()==k and page.url.endswith('#survey/field/'+k),k
        assert loc('#fieldDetail h2').text_content()==k+'　'+p['name'] and loc('#fieldDetail p').first.text_content()==p['part']
        assert loc('#fieldDetail p').last.text_content()==p['basis']
        actual=[float(row.split()[-1]) for row in loc('#fieldDetail code').text_content().splitlines()]
        assert len(actual)==len(expected) and all(abs(x-y)<=.000501 for x,y in zip(actual,expected)),k
        assert loc('#fieldRef').get_attribute('href')==p['ref']
        rect=loc('#sheetDiagram').bounding_box();cur=loc('#sheetCursor').bounding_box()
        for j,(axis,dim,scale) in enumerate([('x','width',1770),('y','height',1460)]):
            target=rect[axis]+p['xy'][j]*rect[dim]/scale
            assert abs(cur[axis]+cur[dim]/2-target)<.1,k
    def hit(p):
        a,b,c,d=p['box']
        rect=loc('#sheetDiagram').bounding_box()
        loc('#sheetDiagram').click(position={'x':rect['width']*(a+c)/3540,'y':rect['height']*(b+d)/2920})
        point(p)
    def layout(width,route):
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        outside=page.evaluate("""() => [...document.querySelectorAll('nav,nav a,header,.plateGrid,.siteSurvey,#fieldSelect,#sheetDiagram,#plateBoard,#sheetTabs,.controls,.siteLinks a,#plateStrip a')].filter(e=>{
            const b=e.getBoundingClientRect();return b.width&&(b.left<-.5||b.right>innerWidth+1)
        }).map(e=>[e.id||e.textContent.slice(0,10),e.getBoundingClientRect().x,e.getBoundingClientRect().width])""")
        assert not outside and page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,route,outside)
    with sync_playwright() as pw:
        cfg={} if Path(pw.chromium.executable_path).is_file() else {'channel':'chrome'}
        browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],**cfg)
        page=browser.new_page(viewport={'width':1560,'height':1030},offline=True,reduced_motion='reduce')
        page.set_default_timeout(12000)
        loc=page.locator
        page.on('pageerror',lambda e:bad.append(str(e)))
        page.on('requestfailed',lambda r:bad.append((r.url,r.failure)) if 'ERR_ABORTED' not in str(r.failure) else None)
        page.on('request',lambda r:net.append(r.url) if r.url.startswith(('https:','http:')) else None)
        visit('#precinct/A')
        assert loc('#plateStrip a').count()==len(PLATE_IDS)
        assert loc('#plateTotal').text_content()==f'{len(PLATE_IDS)} 幅'
        assert loc('#plateIndexLink').text_content()==f'{len(PLATE_IDS)} 张场地详图'
        for p in site['plates']:
            loc('#plateStrip a[href="#precinct/'+p['id']+'"]').click()
            plate(p)
            if p['id'] in 'AHKMOR':save('场地详图'+p['id'])
            check_link('#plateLink',p['ref'])
        loc('#plateNext').click();plate(site['plates'][0])
        loc('#platePrev').click();plate(site['plates'][-1])
        page.keyboard.press('ArrowRight');plate(site['plates'][0])
        board=loc('#plateBoard')
        board.scroll_into_view_if_needed()
        r=board.bounding_box()
        x=r['x']+r['width']/2;y=r['y']+r['height']/2
        page.mouse.dblclick(x,y);assert loc('#plateReset').text_content()=='250%'
        before=loc('#plateImage').bounding_box()
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+67,y+31,steps=6);page.mouse.up()
        after=loc('#plateImage').bounding_box()
        assert abs(after['x']-before['x']-67)<1 and abs(after['y']-before['y']-31)<1,(r,before,after,loc('#plateImage').get_attribute('style'))
        loc('#plateReset').click();assert loc('#plateLess').is_disabled()
        for _ in range(5):loc('#plateMore').click()
        assert loc('#plateMore').is_disabled() and loc('#plateReset').text_content()=='600%'
        loc('#plateLess').click();assert loc('#plateReset').text_content()=='400%'
        page.keyboard.press('Escape');plate(site['plates'][0])
        loc('#plateLink').click()
        for k in SHEETS:
            loc('#sheetTabs a[href="#survey/'+k+'"]').click()
            sheet(k);save('图纸'+k)
            for ref in loc('#sheetFiles a').evaluate_all("items=>items.map(i=>i.getAttribute('href'))"):
                if not ref.startswith('#'):assert (ROOT/ref).is_file()
        assert loc('#fieldSelect option').count()==48
        for p in marks.values():
            hit(p);taps.append(p['id'])
        for p in reversed(list(marks.values())):
            loc('#fieldSelect').select_option(p['id']);point(p);selects.append(p['id'])
            check_link('#fieldRef',p['ref'])
        visit('#survey/field/D127');page.reload();sheet('field');point(marks['D127'])
        for w,h in SIZES:
            page.set_viewport_size({'width':w,'height':h})
            for route in ['#precinct/B','#survey/plan','#survey/surface','#survey/field/D127']:
                visit(route);layout(w,route)
                if route.startswith('#precinct'):
                    plate(site['plates'][1])
                else:
                    name=route.split('/')[1];sheet(name)
                    if name=='field':
                        point(marks['D127']);hit(marks['D001'])
                        for _ in range(3):loc('#sheetMore').click()
                        assert loc('#sheetReset').text_content()=='410%'
                        point(marks['D001']);hit(marks['D003'])
                        loc('#fieldSelect').select_option('D127');point(marks['D127'])
                        if w==390:save('390_放大与定位')
                        view=loc('#sheetViewport')
                        view.scroll_into_view_if_needed()
                        bounds=view.bounding_box()
                        tx=bounds['x']+bounds['width']/2;ty=bounds['y']+bounds['height']/2
                        before=loc('#sheetDiagram').bounding_box()
                        page.mouse.move(tx,ty);page.mouse.down();page.mouse.move(tx-49,ty+18,steps=5);page.mouse.up()
                        after=loc('#sheetDiagram').bounding_box()
                        assert abs(after['x']-before['x']+49)<1 and abs(after['y']-before['y']-18)<1,(w,before,after)
                        assert loc('#fieldSelect').input_value()=='D127'
                        loc('#sheetReset').click();hit(marks['D001'])
                if w in (390,1024):save(str(w)+'_'+route.split('/')[1])
        engine=browser.version;browser.close()
    assert not net and not bad,(bad,net)
    info={'版本':VERSION,'浏览器':'Chromium '+engine,'访问方式':'本地 file 协议，网络关闭',
          '视口':SIZES,'详图与缩略图':shots,'图纸':list(SHEETS.values()),'点击点号':taps,'下拉选点':selects,
          '不同关联目标':sorted(links),'交互':['前后切换与方向键','缩放至上限及复位','拖动平移','矢量图解码','书签重载','光标与坐标反算','点击后退','窄屏点选','图纸放大后跨区选点与拖动'],
          '外部请求':net,'页面或读取错误':bad}
    if write:(R/'场地图册检查.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n','utf8')
    print('详图',len(shots),'图纸',len(SHEETS),'点选与列表',len(taps),len(selects),'引用',len(links),'窗口',len(SIZES))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--screens',action='store_true')
    cli.add_argument('--read-only',action='store_true')
    args=cli.parse_args()
    inspect(args.screens,not args.read_only)
