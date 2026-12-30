"""Exercise all same-size three-way photo comparisons in the offline viewer."""


def check(page, base, data, captures, folder):
    rows=[p for p in data['photos'] if p['prior']]
    assert len(rows)==47
    by_id={p['id']:p for p in rows}
    panels=page.locator('.trioImage')
    views=page.locator('.trioViews')
    select=page.locator('#trioSelect')

    def ready(key):
        page.wait_for_selector('.trioViews[data-photo="'+key+'"]')
        page.wait_for_function("""()=> {
          const images=Array.from(document.querySelectorAll('.trioImage img'));
          return images.length===3&&images.every(i=>i.complete&&i.naturalWidth>0);
        }""")
        p=by_id[key]
        assert page.evaluate('location.hash')=='#photos/'+key+'/trio'
        assert select.input_value()==page.locator('#photoSelect').input_value()==key
        assert views.locator('img').evaluate_all(
            'els=>els.map(i=>[i.getAttribute("src"),i.naturalWidth,i.naturalHeight])')==[
                [p[field],*p['px']] for field in ('photo','prior','preview')]

    def choose(key):
        select.select_option(key)
        ready(key)

    def check_crop(scale):
        page.wait_for_function("""()=>[...document.querySelectorAll('.trioImage')].every(f=>{
          const a=f.getBoundingClientRect(), b=f.parentElement.getBoundingClientRect();
          return a.width>0&&a.height>0&&a.x>=b.x-1&&a.y>=b.y-1&&a.right<=b.right+1&&a.bottom<=b.bottom+1;
        })""")
        # Use actual DOM rectangles to detect stretching as well as crop drift.
        rec=by_id[select.input_value()]
        w,h=rec['px']
        rectangles=panels.evaluate_all("""boxes=>boxes.map(f=>{
          const box=f.getBoundingClientRect(),pic=f.firstElementChild.getBoundingClientRect();
          return [(box.x-pic.x)/pic.width,(box.y-pic.y)/pic.height,box.width/pic.width,box.height/pic.height,
             pic.width/pic.height,box.x,box.y,box.right,box.bottom];
        })""")
        assert len(rectangles)==3
        crop=list(map(float,views.get_attribute('data-crop').split(',')))
        assert abs(float(views.get_attribute('data-zoom'))-scale)<1e-5
        if scale==1:
            assert all(abs(u-v)<.0001 for u,v in zip(crop,(0,0,1,1))),crop
        else:
            assert min(crop[2:])<.991,crop
        for r in rectangles:
            assert max(abs(r[i]-crop[i]) for i in range(4))<.002,(r,crop)
            assert abs(r[4]-w/h)<.002,(r,w,h)
            assert min(r[5:7])>=-1 and r[-2]<=page.viewport_size['width']+1 and r[-1]<=page.viewport_size['height']+1
        assert page.locator('#viewer').evaluate('d=>d.scrollWidth<=d.clientWidth+1&&d.scrollHeight<=d.clientHeight+1')
        return crop

    def capture(name):
        if captures:page.screenshot(path=str(folder/(name+'.png')),animations='disabled')

    sizes=[(1500,920),(1280,800),(1024,768),(800,1024),(390,844),(320,640),(844,390),(640,320)]
    page.set_viewport_size(dict(width=sizes[0][0],height=sizes[0][1]))
    page.goto(base+'#photos/court_cross/trio')
    page.reload()
    ready('court_cross')
    assert views.locator('figcaption').all_text_contents()==['校方实拍','对照版模型',data['version']+' 模型']
    check_crop(1)
    assert select.locator('option').count()==len(rows)
    capture('06_球场三图')
    for p in rows:
        choose(p['id'])
        check_crop(1)
    page.locator('button[data-move="1"]').click()
    ready(rows[0]['id'])
    page.locator('button[data-move="-1"]').click()
    ready(rows[-1]['id'])
    choose('gym')
    check_crop(1)
    capture('06_致美楼三图')
    area=panels.first.bounding_box()
    page.mouse.click(area['x']+.39*area['width'],area['y']+.55*area['height'])
    before=check_crop(2)
    area=panels.nth(1).bounding_box()
    x=area['x']+area['width']*.5
    y=area['y']+area['height']*.5
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x-.21*area['width'],y,steps=8)
    page.mouse.up()
    after=check_crop(2)
    assert max(abs(a-b) for a,b in zip(before,after))>.03
    capture('06_致美楼同步放大')
    page.mouse.wheel(0,-180)
    page.wait_for_selector('.trioViews[data-zoom="2.5"]')
    check_crop(2.5)
    views.press('0')
    check_crop(1)
    views.press('+')
    check_crop(2)
    views.press('-')
    check_crop(1)
    views.press('PageDown')
    ready(rows[(next(i for i,q in enumerate(rows) if q['id']=='gym')+1)%len(rows)]['id'])
    for width,height in sizes:
        page.set_viewport_size(dict(width=width,height=height))
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))")
        for key in ('lake','court_cross','academic1'):
            choose(key)
            check_crop(1)
            if width==390 and key=='court_cross':capture('390_球场三图')
            if width==844 and key=='academic1':capture('844_教学楼三图')
            page.locator('.trioZoom [data-by="1"]').click()
            check_crop(2)
            page.locator('#trioReset').click()
            check_crop(1)
    page.keyboard.press('Escape')
    page.wait_for_function("!document.querySelector('dialog').open && location.hash==='#photos/academic1'")
    page.locator('#trioOpen').click()
    ready('academic1')
    page.locator('#dismiss').click()
    # Native dialogs dispatch close on a subsequent animation frame.
    page.wait_for_function("""!document.querySelector('dialog').open &&
        !document.querySelector('.trioViews') && location.hash==='#photos/academic1'""")
    return {'方向数':len(rows),'视口':sizes,'检查':['深层链接','原片和两版尺寸','全部方向切换','首尾循环',
            '三图像素范围一致','定位放大','拖动','键盘和滚轮','横竖屏缩放与复位','退出后回到当前方向']}
