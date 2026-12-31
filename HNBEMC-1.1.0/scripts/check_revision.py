"""Offline file:// smoke, pixel and control tests for the 1.0.0/1.1.0 workbench."""
from pathlib import Path
import argparse, csv, hashlib, json, sys
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'reports'
sys.path.insert(0,str(ROOT/'.deps' if (ROOT/'.deps').is_dir() else ROOT.parent/'.deps'))
from playwright.sync_api import sync_playwright
from project_version import VERSION
from release_compare import data,table


def validate_source():
    raw=(ROOT/'assets/atlas-data.js').read_text('utf8')
    atlas=json.loads(raw.strip().removeprefix('window.CAMPUS=').removesuffix(';'))
    assert atlas['draft'] is False and atlas['version']==VERSION
    import edition,atlas as book
    rows=atlas['revision']
    # Recompute from the underlying tables, without updating the recorded hashes.
    assert rows==edition.generate(book.VIEWS,book.NOTES,record=False)
    ledger=data('reports/版本对照图校验.json')['SHA256']
    assert len(ledger)==257 and set(ledger)=={r[s] for r in rows['rows'] for s in ('old','photo','new') if r[s]}
    return rows


def inspect(screens=False):
    dataset=validate_source()
    url=(ROOT/'成果对照.html').as_uri()
    images={r['id']:r for r in dataset['rows']}
    mode_pairs={'old':('old','new'),'prior':('photo','old'),'photo':('photo','new')}
    pairs=0
    stats={'方向':0,'特征点':0,'补读':0,'取色框':0,'退步直达':0,'原片':0,'定位链接':0,'视线':0,'部位对读':0,'整图色格':0,'色格逐图定位':0,'色格局部图':0,'色差增幅定位':0}
    stats['取色区表面格心']=0
    bad=[]; net=[]
    folder=R/'audit/精修对照检查'
    if screens:folder.mkdir(exist_ok=True,parents=True)
    def save(key,full=False):
        if screens:page.screenshot(path=str(folder/(key+'.png')),animations='disabled',full_page=full)
    def loc(sel):return page.locator(sel)
    def check_images(row,mode):
        nonlocal pairs
        a,b=mode_pairs[mode]
        page.wait_for_function("""([a,b,w,h])=>[[revLeft,a],[revRight,b]].every(([im,src])=>
          im.getAttribute('src')===src && im.complete && im.naturalWidth===w && im.naturalHeight===h)""",
          arg=[row[a],row[b],*row['px']])
        assert loc('[data-pair="'+mode+'"]').get_attribute('aria-pressed')=='true'
        pairs+=1
    def size(width,where):
        extent=page.evaluate('Math.max(document.body.scrollWidth,document.documentElement.scrollWidth)')
        assert extent<=width+1,(where,'页面水平溢出',width,extent)
        assert page.evaluate("""()=>['#revSelect','#revFrame','#revTools','#revSheet','#revBar','#revMode',
            'nav','header','#revPick','#revResult'].every(s=>{
              const q=document.querySelector(s)||document.querySelector('.'+s.slice(1));
              if(!q||!q.getBoundingClientRect().width)return true;
              const b=q.getBoundingClientRect();return b.left>=-.1&&b.right<=innerWidth+1;
            })"""),(width,where)
    def drag(start,end):
        rect=loc('#revSheet').bounding_box()
        x,y,w,h=(rect[k] for k in ('x','y','width','height'))
        page.mouse.move(x+start*w,y+.5*h);page.mouse.down()
        page.mouse.move(x+end*w,y+.5*h,steps=8);page.mouse.up()
    def click(pair):
        loc('[data-pair="'+pair+'"]').click()
    with sync_playwright() as pw:
        cfg={} if Path(pw.chromium.executable_path).is_file() else {'channel':'chrome'}
        browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],**cfg)
        page=browser.new_page(viewport={'width':1440,'height':925},offline=True,reduced_motion='reduce')
        page.set_default_timeout(16000)
        page.on('pageerror',lambda e:bad.append(str(e)))
        page.on('requestfailed',lambda r:bad.append((r.url,r.failure)) if 'ERR_ABORTED' not in str(r.failure) else None)
        page.on('request',lambda r:net.append(r.url) if r.url.startswith(('https:','http:')) else None)
        page.goto(url,wait_until='load')
        page.wait_for_selector('#revSheet')
        assert loc('#revSelect').input_value()=='library_west'
        assert loc('#revSelect option').count()==len(images)==90
        assert loc('#revTotals .revMetric').count()==4 and loc('#revRows a').count()==dataset['counts'][2]
        check_images(images['library_west'],'old');save('首页',True)
        loc('#revBack').click();assert loc('#revSelect').input_value()=='14'
        loc('#revNext').click();assert loc('#revSelect').input_value()=='library_west'
        drag(.43,.74)
        assert abs(float(loc('#revSplit').input_value())-74)<.5
        for key,value in [('Home','0'),('End','100')]:
            loc('#revSplit').press(key)
            assert loc('#revSplit').input_value()==value
        loc('#revReset').click()
        loc('#revPlus').click()
        assert loc('#revFactor').inner_text()=='1.6×'
        before=loc('#revCanvas').bounding_box()['x'];drag(.68,.82)
        assert loc('#revCanvas').bounding_box()['x']>before+25
        loc('#revSheet').press('ArrowRight')
        loc('#revSheet').press('0')
        assert loc('#revFactor').inner_text()=='1×'
        loc('#revSheet').hover()
        page.mouse.wheel(0,-120)
        page.wait_for_function("revFactor.textContent==='1.25×'")
        loc('#revSolo').click();assert loc('#revLeft').is_hidden() and loc('#revSplit').is_hidden()
        loc('#revReset').click();assert loc('#revLeft').is_visible()
        for k,row in images.items():
            page.select_option('#revSelect',k)
            assert loc('#revTitle').inner_text()==row['name']
            assert loc('#revOld').get_attribute('href')==row['old'] and loc('#revNew').get_attribute('href')==row['new']
            if row['photo']:
                assert loc('#revPhoto').get_attribute('href')==row['photo']
                for mode in ['photo','prior','old']:
                    click(mode);check_images(row,mode)
                stats['原片']+=1
            else:
                assert loc('#revPhoto').is_hidden() and loc('[data-pair="photo"]').is_disabled()
                check_images(row,'old')
            stats['方向']+=1
            assert loc('#revMarks').is_visible()==bool(row['points'] or row.get('grid')),k
            if row['photo']:
                # Check all 400 displayed cell colours and select one by
                # position in every frame. Recover the resulting rectangle in
                # source pixels even when the comparison has zoomed and panned.
                test=page.evaluate("""([k,n])=>{
                  const r=CAMPUS.revision.rows.find(a=>a.id===k),g=r.grid;
                  const [w,h]=r.px;
                  if(r.points.length)document.querySelector('[data-check=grid]').click();
                  if(revCells.hidden||!revHeat.clientWidth||!revPick.hidden)return '可见度';
                  const cx=revHeat.width,cy=revHeat.height;
                  const pixels=revHeat.getContext('2d').getImageData(0,0,cx,cy).data;
                  for(let i=0;i<400;i++){
                    const col=i%20,rw=Math.floor(i/20);
                    const x=Math.floor((g.x[col]+g.x[col+1])*.5*cx/w),y=Math.floor((g.y[rw]+g.y[rw+1])*.5*cy/h);
                    const t=(g.b[i]-g.a[i])/120000;
                    const dest=t>0?[186,68,36]:[16,107,96],mix=Math.min(1,Math.abs(t));
                    const expected=[244,241,232].map((v,m)=>v+(dest[m]-v)*mix);
                    if(!expected.every((v,m)=>Math.abs(v-pixels[(y*cx+x)*4+m])<=.501))return '颜色 '+i;
                  }
                  const area=revHeat.getBoundingClientRect();
                  const u=n%20,v=Math.floor(n/20);
                  revHeat.dispatchEvent(new MouseEvent('click',{bubbles:true,
                    clientX:area.x+area.width*(u+.5)/20,clientY:area.y+area.height*(v+.5)/20}));
                  const frame=revCanvas.getBoundingClientRect(),mark=revPatch.getBoundingClientRect();
                  const rgb=[...revResult.querySelectorAll('.revMeasure strong')].map(z=>z.textContent);
                  const rect=[(mark.left-frame.left)*w/frame.width,(mark.top-frame.top)*h/frame.height,
                              (mark.right-frame.left)*w/frame.width,(mark.bottom-frame.top)*h/frame.height];
                  const box=[g.x[u],g.y[v],g.x[u+1],g.y[v+1]];
                  if(revPatch.hidden||!revActual.hidden||!revRay.hidden||!rect.every((x,i)=>Math.abs(x-box[i])<.18)||
                     location.hash.split('/')[2]!=='g'+(n+1)||rgb.length!==2||
                     !rgb.every((val,i)=>val===([g.a,g.b][i][n]/10000).toFixed(2)))return '色格回读 '+n;
                  const crops=[...revResult.querySelectorAll('.revMask img')];
                  if(crops.length!==3||!crops.every((im,j)=>{
                    const q=im.parentElement.getBoundingClientRect(),raw=im.getBoundingClientRect();
                    const restored=[(q.left-raw.left)*w/raw.width,(q.top-raw.top)*h/raw.height,
                      (q.right-raw.left)*w/raw.width,(q.bottom-raw.top)*h/raw.height];
                    return im.getAttribute('src')===r[['photo','old','new'][j]]&&
                      restored.every((x,i)=>Math.abs(x-box[i])<.18);
                  }))return '色格局部图 '+n;
                  revAverage.click();
                  if(!revPatch.hidden||revFactor.textContent!=='1×')return '返回全图';
                  if(r.points.length)document.querySelector('[data-check=point]').click();
                  return '';
                }""",[k,(stats['方向']*31)%400])
                assert not test,(k,test)
                stats['整图色格']+=400
                stats['色格逐图定位']+=1
                stats['色格局部图']+=3
            else:
                assert 'grid' not in row and loc('#revCells').is_hidden()
            if not row['points']:continue
            # Original pixel positions and scales computed back from the DOM,
            # including the before marker's 45 degree transform.
            result=page.evaluate("""k=>{
              const row=CAMPUS.revision.rows.find(r=>r.id===k),[w,h]=row.px;
              const select=id=>{revPick.value=id;revPick.dispatchEvent(new Event('change'));};
              const fail=[];
              const point=(el,p)=>{
                if(!p)return el.hidden;
                if(el.hidden)return false;
                const box=el.getBoundingClientRect(),f=revCanvas.getBoundingClientRect();
                const x=(box.x+box.width/2-f.left)*w/f.width;
                const y=(box.y+box.height/2-f.top)*h/f.height;
                return Math.max(Math.abs(x-p[0]),Math.abs(y-p[1]))<.18;
              };
              for(const q of row.points){
                select(q.id);
                if(!point(revActual,q.source)||!point(revBefore,q.old)||!point(revAfter,q.new)||
                   revPick.value!==q.id||!revResult.textContent.includes(q.b.toFixed(2))||
                   !point(revCorner,q.trace.alternate?.point)||!revResult.querySelector('.revTrace')||
                   !revResult.textContent.includes(q.id+' · 本版 XYZ')||
                   revRay.hidden||revRay.getAttribute('href')!=='#layers/ray/'+k+'/'+q.id||
                   (q.trace.near&&!revResult.textContent.includes(q.trace.near[1]))||
                   (q.trace.alternate&&!revResult.textContent.includes(q.trace.alternate.name))||
                   (q.id.startsWith('p')&&revPeer.getAttribute('href')!=='#photos/'+k+'/'+q.id))fail.push(q.id);
              }
              if(row.areas.length){
                document.querySelector('[data-check=tone]').click();
                for(const q of row.areas){
                  select(q.id);
                  const a=revPatch.getBoundingClientRect(),b=revCanvas.getBoundingClientRect();
                  const coords=[(a.left-b.left)*w/b.width,(a.top-b.top)*h/b.height,
                        (a.right-b.left)*w/b.width,(a.bottom-b.top)*h/b.height];
                  if(revPatch.hidden||!revActual.hidden||revPick.value!==q.id||
                     !coords.every((c,i)=>Math.abs(c-q.box[i])<.18)||
                     document.querySelectorAll('.revTints i').length!==3||
                     !revResult.textContent.includes(q.b.toFixed(2)))fail.push(q.id);
                  const panel=revResult.querySelector('.faceProbe');
                  const cells=panel.querySelectorAll('.probeCells button');
                  const views=Array.from(panel.querySelectorAll('.probePair .revMask'));
                  if(views.length!==2||views.some((el,i)=>el.querySelector('img').getAttribute('src')!==(i?row.new:row.photo)))
                      fail.push(q.id+' 取色局部图');
                  if(cells.length!==49||!revProbe.hidden)fail.push(q.id+' 表面');
                  panel.open=true;
                  cells.forEach((el,j)=>{
                    el.click();
                    const [g,face,distance]=q.surface.hits[j],name=q.surface.groups[g][0];
                    const [x,y,s,t]=q.box;
                    const dx=parseFloat(revProbe.style.left)*w/100-(x+(j%7+.5)*(s-x)/7);
                    const dy=parseFloat(revProbe.style.top)*h/100-(y+(Math.floor(j/7)+.5)*(t-y)/7);
                    for(const view of views){
                      const pin=view.querySelector('.probePin').style,im=view.querySelector('img').style;
                      const px=(parseFloat(pin.left)-parseFloat(im.left))/parseFloat(im.width)*w;
                      const py=(parseFloat(pin.top)-parseFloat(im.top))/parseFloat(im.height)*h;
                      if(Math.abs(px-x-(j%7+.5)*(s-x)/7)>.025||
                         Math.abs(py-y-(Math.floor(j/7)+.5)*(t-y)/7)>.025||
                         [pin.left,pin.top].some(v=>!(parseFloat(v)>=0&&parseFloat(v)<=100)))
                            fail.push(q.id+' 局部图格心 '+j);
                    }
                    if(revProbe.hidden||Math.hypot(dx,dy)>.01||el.getAttribute('aria-pressed')!=='true'||
                       Number(el.dataset.group)!==g||!panel.textContent.includes(name)||
                       (name&&(!panel.textContent.includes('面 '+face)||!panel.textContent.includes(distance.toFixed(3)+' m'))))
                      fail.push(q.id+' 格心 '+j);
                  });
                }
                document.querySelector('[data-check=point]').click();
              }
              select('all');return fail;
            }""",k)
            assert not result,(k,result)
            stats['特征点']+=sum(q['id'].startswith('p')for q in row['points'])
            stats['补读']+=sum(q['id'].startswith('s')for q in row['points'])
            stats['取色框']+=len(row['areas'])
            stats['取色区表面格心']+=sum(len(q['surface']['hits']) for q in row['areas'])
            stats['视线']+=len(row['points'])
            stats['部位对读']+=sum('alternate' in q['trace']for q in row['points'])
        assert (stats['视线'],stats['部位对读'])==(941,6)
        assert [stats[k]for k in ['特征点','补读','取色框','原片']]==[820,121,56,77]
        frames=data('reports/全幅颜色复查.json')
        worse=frames['整图格均色差增加方向']
        loc('#revFrameIssues summary').click()
        assert loc('#revFrameRows a').count()==len(worse)==dataset['whole']['下降持平升高'][2]
        def change(frame):
            r=frames['逐格数据'][frame]
            return [b-a for a,b in zip(r['a'],r['b'],strict=True)]
        for i,key in enumerate(sorted(worse,key=lambda k:sum(change(k)),reverse=True)):
            values=change(key)
            target='g'+str(values.index(max(values))+1)
            link=loc('#revFrameRows a').nth(i)
            assert link.get_attribute('href')==f'#revision/{key}/{target}/photo'
            link.click()
            assert loc('#revSelect').input_value()==key and loc('#revPatch').is_visible()
            check_images(images[key],'photo')
            page.wait_for_function("""()=>[...document.querySelectorAll('.revMask img')].length===3&&
               [...document.querySelectorAll('.revMask img')].every(im=>im.complete&&im.naturalWidth>0)""")
            stats['色差增幅定位']+=1
        loc('#revFrameIssues summary').click()
        loc('#revIssues summary').click()
        expected=data('reports/版本精度对比.json')['偏差增大']
        assert len(expected)==dataset['counts'][2] and sum(dataset['counts'])==820
        for i,v in enumerate(expected):
            link=loc('#revRows a').nth(i)
            point='p'+str(v['点号'])
            assert link.get_attribute('href')=='#revision/'+v['机位']+'/'+point+'/old'
            link.click()
            assert loc('#revSelect').input_value()==v['机位'] and loc('#revPick').input_value()==point
            check_images(images[v['机位']],'old')
            stats['退步直达']+=1
            if not i:save('球场偏差')
        for k,part,pair in [('library_west','c1','photo'),('54_f','all','old'),('court_cross','p10','prior'),
                            ('01','all','old'),('air_north','p12','photo'),('air_west','p6','photo'),('lake','p22','photo')]:
            page.goto(url+f'#revision/{k}/{part}/{pair}')
            page.reload();check_images(images[k],pair)
            assert loc('#revSelect').input_value()==k and loc('#revPick').input_value()==part
            stats['定位链接']+=1
            if part=='c1':save('西侧面砖')
            if part in ('p6','p22'):
                loc('.revTrace summary').click()
                assert loc('#revCorner').is_visible() and loc('.revTrace').get_attribute('open') is not None
                save('部位对读_'+k,True)
            if part=='p10':
                loc('#revPeer').click()
                page.wait_for_selector('#pointB[data-point="court_cross-9"]')
                page.go_back()
                assert loc('#revSelect').input_value()==k and loc('#revPick').input_value()==part
        assert stats['色格逐图定位']==77 and stats['整图色格']==30800
        page.goto(url+'#revision/stand_front/cells/photo');page.reload()
        check_images(images['stand_front'],'photo')
        loc('#revHeat').press('Home')
        assert '/g1/photo' in page.url
        loc('#revHeat').press('ArrowDown')
        loc('#revHeat').press('ArrowRight')
        assert '/g22/photo' in page.url
        loc('#revHeat').press('End')
        assert '/g400/photo' in page.url
        click('prior')
        assert '/g400/prior' in page.url
        page.reload()
        check_images(images['stand_front'],'prior')
        assert loc('#revPatch').is_visible() and '第 20 行 · 第 20 列' in loc('#revResult').inner_text()
        loc('#revHeat').press('0')
        assert '/cells/prior' in page.url
        click('photo')
        grid=images['stand_front']['grid']
        diff=[b-a for a,b in zip(grid['a'],grid['b'],strict=True)]
        for name,extreme in (('Lower',min(diff)),('Higher',max(diff))):
            loc('#rev'+name).click()
            assert '/g'+str(diff.index(extreme)+1)+'/photo' in page.url
            assert loc('#revPatch').is_visible()
        page.evaluate('window.scrollTo(0,0)')
        save('看台局部三图',True)
        loc('#revAverage').click()
        page.select_option('#revSelect','dining')
        assert loc('#revCells').is_visible() and '/dining/cells/photo' in page.url
        page.select_option('#revSelect','stand_front')
        page.evaluate('window.scrollTo(0,0)')
        save('看台整幅色差',True)
        viewports=[[1440,925],[1280,768],[1024,768],[960,810],[768,1024],[596,830],[390,844],[320,640]]
        for w,h in viewports:
            page.set_viewport_size({'width':w,'height':h})
            page.evaluate("window.scrollTo(0,0)")
            for k in ['library_west','gate_east','49_b','01','court_cross']:
                page.select_option('#revSelect',k)
                if k=='library_west':
                    loc('[data-check="tone"]').click();page.select_option('#revPick','c1')
                if k=='court_cross':page.select_option('#revPick','p10')
                page.evaluate('()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
                size(w,k)
                if w==390 and k=='library_west':save('手机取色',True)
                if k=='library_west':
                    loc('.faceProbe summary').click()
                    loc('.probeCells button').nth(24).press('ArrowRight')
                    assert loc('.probeCells button').nth(25).get_attribute('aria-pressed')=='true'
                    size(w,'取色区对应表面')
                    if w==390:save('手机表面定位',True)
                    loc('[data-check="grid"]').click()
                    loc('#revHigher').click()
                    assert loc('#revPatch').is_visible()
                    size(w,'整幅色差')
                    if w==390:save('手机整幅色差',True)
            loc('#revReset').click();loc('#revSheet').scroll_into_view_if_needed()
            drag(.43,.68)
            assert abs(float(loc('#revSplit').input_value())-68)<.75
        engine=browser.version;browser.close()
    assert not bad and not net,(bad,net)
    summary={'检查方式':'file 协议，关闭网络，逐机位解码与 DOM 坐标回读','浏览器':'Chromium '+engine,
             '版本':VERSION,'视口':viewports,'实测':stats,'图像组合载入次数':pairs,
             '操作':['原片与前后版双向切换','鼠标拖动与键盘分界','滚轮缩放和平移','单图与复位',
                   '像素坐标反算','取样区范围与色样','取色区逐格表面和面号定位','逐格显示色和逐图选格定位','局部三图边界','整幅色差增加方向直达','色格升降极值与键盘导航','上一张与下一张','书签重载','进入总图复核再后退'],
             '页面或读取错误':bad,'外部请求':net}
    print(json.dumps(summary,ensure_ascii=False))
    (R/'本次对照检查.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),'utf8')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--screens',action='store_true')
    inspect(cli.parse_args().screens)
