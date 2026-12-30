"""Test the offline 4-face viewer from the visible browser output.

Do not read a potentially tainted file:// canvas from JavaScript. The edge
checks use the original files; the ray checks use ordinary page screenshots.
Neither is a point accuracy statistic for the 3D model.
"""
from io import BytesIO
from math import radians, tan, atan, cos, hypot, pi, floor
from pathlib import Path
from statistics import mean
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]


def edges(images):
    """Compare the right edge to the next left, and to the opposite order."""
    def strip(im, left):
        x = 0 if left else im.width-1
        return im.crop((x, 0, x+1, im.height)).resize((1, 120))

    sides = [(strip(im, True), strip(im, False)) for im in images]

    def loss(i, inc):
        diff = ImageChops.difference(sides[i][1], sides[(i+inc) % 4][0])
        return round(mean(ImageStat.Stat(diff).mean), 3)

    return [[loss(i, inc) for i in range(4)] for inc in (1, -1)]


def read_face(path):
    with Image.open(ROOT/path) as src:
        assert src.width == src.height, path
        return src.convert('RGB')


def screen_check(page, panels):
    """Reproject sampled screenshot pixels through a separate angular formula."""
    field = page.locator('#panField')
    page.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
    width, height, yaw, pitch, scale, cut = field.evaluate("""el=>[
        el.clientWidth,el.clientHeight,+el.dataset.yaw,+el.dataset.pitch,+el.dataset.zoom,
        +document.getElementById('panShare').value]""")
    shot = Image.open(BytesIO(field.screenshot(animations='disabled'))).convert('RGB')
    assert width > 180 and height > 80 and abs(shot.width-width) < 3 and abs(shot.height-height) < 3
    focal = max(.433*width, .762*height)*scale
    cx, cy = width/2, height/2 + focal*tan(radians(pitch))
    errs = []
    for i in range(1, 30):
        col = int(width*i/30)
        if abs(col-width*cut/100) < 25:
            continue
        dx = col+.5-cx
        ray = atan(dx/focal) + radians(yaw)
        k = floor(ray/(pi/2)+.5)
        off = ray-k*pi/2
        depth = hypot(dx, focal)*cos(off)
        img = panels[0 if col < width*cut/100 else 1][k % 4]
        sx = min(img.width - 1, max(int(img.width*(.5+.5*tan(off))), 0))
        for j in range(1, 15):
            row = int(height*j/15)
            if row < 60:  # exclude the two corner captions
                continue
            sy = int(img.height*(.5+.5*(row+.5-cy)/depth))
            assert 0 <= sy < img.height
            actual = shot.getpixel((col, row))
            expected = img.getpixel((sx, sy))
            errs.append(mean(abs(v-u) for v, u in zip(actual, expected)))
    # Allow normal JPEG decoding, antialiasing and subpixel raster differences.
    assert len(errs) >= 140 and mean(errs) < 19, (yaw, scale, mean(errs))
    # Blank columns would be a rendering error even on a very dark site.
    region = shot.crop((2, 2, width-2, height-2))
    columns = region.resize((width-4, 1))
    assert all(max(columns.getpixel((j, 0))) > 0 for j in range(columns.width))
    grid = region.resize((180, 90))
    assert sum(n for n, v in grid.getcolors(180*90) if v==(23,56,49)) < 200
    return round(mean(errs), 3)


def tour_test(page, url, data, captures, folder):
    photos = {p['id']: p for p in data['photos']}
    tours = data['tours']
    assert {s['station'] for s in tours} == {1, 30, 45, 46, 50, 52, 53, 55}
    assert len(tours) == 8 and len({k for s in tours for k in s['faces']}) == 32
    page.set_viewport_size({'width': 1280, 'height': 800})
    page.goto(url+'#photos/guang_porch/pan')
    page.wait_for_selector('#panField[data-ready="55"]')
    assert page.locator('.panModes [data-cut="0"]').inner_text() == data['version']
    assert page.locator('.panR').inner_text() == data['version']+' 模型'
    assert page.locator('#panPlace option').count() == len(tours)
    assert page.locator('#panPhoto').get_attribute('href') == '#photos/guang_porch'
    field = page.locator('#panField')
    out = []
    for s in tours:
        sid = str(s['station'])
        ids = s['faces']
        assert [photos[t]['photo'] for t in ids] == [
            'references/panoramas/'+sid+'_'+suffix+'.jpg' for suffix in 'blfr']
        page.select_option('#panPlace', sid)
        page.wait_for_selector('#panField[data-ready="'+sid+'"]')
        files = [[photos[t][k] for t in ids] for k in ('photo', 'preview')]
        panels = [[read_face(p) for p in paths] for paths in files]
        results = {'站点': s['station'], '地点': s['title'], '顺时针方向': ids}
        for paths, pictures, sel, name in zip(files, panels, ['.panSource', '.panRender'], ['实拍', '当前版']):
            nodes = page.locator(sel+' .panCube img')
            assert nodes.evaluate_all("els=>els.map(el=>el.getAttribute('src'))") == paths
            assert nodes.evaluate_all("els=>els.every(el=>el.complete&&el.naturalWidth>0)")
            good, reverse = edges(pictures)
            assert mean(good)<mean(reverse), (sid, name, good, reverse)
            if not data['draft']:
                assert max(good) < 20 and all(u < v for u, v in zip(good, reverse)), (sid, name, good, reverse)
            results[name+'接缝RGB平均绝对差'] = good
        first = ids.index(s['start'])
        results['画面抽查RGB平均绝对差'] = []
        for j in range(4):
            key = ids[(first+j) % 4]
            assert page.locator('#panPhoto').inner_text() == photos[key]['title']
            assert page.locator('#panPhoto').get_attribute('href') == '#photos/'+key
            # Start on a face then inspect near the join with the following face.
            if j == 0:
                results['画面抽查RGB平均绝对差'].append(screen_check(page, panels))
            field.focus()
            for _ in range(5):
                page.keyboard.press('ArrowRight')
            results['画面抽查RGB平均绝对差'].append(screen_check(page, panels))
            if j == 0 and captures:
                page.screenshot(path=str(folder/('环看_'+sid+'.png')), animations='disabled')
            page.locator('#panNext').click()
        assert page.locator('#panPhoto').get_attribute('href') == '#photos/'+s['start']
        page.locator('#panPrev').click()
        assert page.locator('#panPhoto').get_attribute('href') == '#photos/'+ids[(first-1) % 4]
        page.locator('#panReset').click()
        out.append(results)

    # Test the physical pointer, keyboard controls, single-source display and
    # direction link on the last station. Keep the image files on local disk.
    box = field.bounding_box()
    cx, cy = box['x']+.5*box['width'], box['y']+.5*box['height']
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx+.18*box['width'], cy, steps=4)
    page.mouse.up()
    assert 66 <= float(page.locator('#panShare').input_value()) <= 70
    before = float(field.get_attribute('data-yaw'))
    page.mouse.move(cx, cy)
    page.mouse.down()
    page.mouse.move(cx-126, cy+30, steps=5)
    page.mouse.up()
    assert float(field.get_attribute('data-yaw')) > before + 5
    page.locator('#panPlus').click()
    assert float(field.get_attribute('data-zoom')) > 1
    field.press('ArrowUp')
    assert float(field.get_attribute('data-pitch')) > 0
    for cut in (100, 0, 50):
        page.locator('[data-cut="'+str(cut)+'"]').click()
        assert page.locator('#panShare').input_value() == str(cut)
        assert page.locator('.panDivider').is_visible() == (cut == 50)
        screen_check(page, panels)
    page.locator('#panMinus').click()
    field.press('Home')
    assert float(field.get_attribute('data-zoom')) == 1
    assert float(field.get_attribute('data-pitch')) == 0
    assert float(field.get_attribute('data-yaw')) == before
    page.locator('#panNext').click()
    target = ids[(first+1) % 4]
    page.locator('#panPhoto').click()
    page.wait_for_selector('dialog[open]', state='hidden')
    assert page.locator('#photoSelect').input_value() == target
    page.locator('#panoOpen').click()
    page.wait_for_selector('#panField[data-ready="'+sid+'"]')
    assert page.locator('#panPhoto').get_attribute('href') == '#photos/'+target
    page.keyboard.press('Escape')
    page.wait_for_selector('dialog[open]', state='hidden')
    page.locator('nav [data-page="compare"]').click()
    page.locator('#galleryHint a').click()
    page.wait_for_selector('#panField[data-ready="55"]')
    ids = next(s['faces'] for s in tours if s['station'] == 55)
    panels = [[read_face(photos[t][key]) for t in ids] for key in ['photo', 'preview']]
    sizes = [(1560, 910), (1280, 800), (1024, 768), (800, 1024), (390, 844), (320, 640), (800, 360)]
    for w, h in sizes:
        page.set_viewport_size({'width': w, 'height': h})
        field.press('Home')
        for _ in range(6):
            field.press('ArrowRight')
        screen_check(page, panels)
        for selector in ('#panPlace', '#panField', '#panNext', '#panShare', '#dismiss'):
            r = page.locator(selector).bounding_box()
            assert r['x']>=0 and r['x']+r['width']<=w+1 and r['y']>=0 and r['y']+r['height']<=h+1, (selector,w,h,r)
        if captures and w in (390, 320, 1560, 800):
            page.screenshot(path=str(folder/(f'环看_{w}x{h}.png')), animations='disabled')
    page.locator('#dismiss').click()
    page.wait_for_selector('dialog[open]', state='hidden')
    page.wait_for_function("!location.hash.endsWith('/pan')")
    assert page.locator('#photoSelect').input_value() == 'guang_porch'
    return {'站点数': len(out), '水平方向数': sum(len(s['顺时针方向']) for s in out), '视口': sizes,
            '检测说明': '相邻面边缘的 RGB 平均差检查顺序与亮度跳变。画面抽查对比浏览器截图与原始文件的取样结果，检验画布投影与转向。范围 0 至 255，这两项均不表示建模误差。',
            '分站检查': out}
