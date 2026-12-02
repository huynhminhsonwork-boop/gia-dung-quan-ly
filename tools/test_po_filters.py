import asyncio,mimetypes,os
from playwright.async_api import async_playwright
ROOT='/home/claude/gia-dung-quan-ly'
async def handler(route):
    path=route.request.url.split('app.test/')[1].split('?')[0].split('#')[0] or 'index.html'
    fp=os.path.join(ROOT,path)
    await route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.exists(fp) else await route.fulfill(status=404,body='no')
async def rows(pg): return await pg.evaluate("[...document.querySelectorAll('main tbody tr')].map(r=>r.querySelector('td b')?.textContent)")
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1280,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html'); await pg.click('text=Nạp dữ liệu từ file Master cũ'); await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        await pg.click('nav >> text="Nhập hàng"')
        print('open',await rows(pg))
        await pg.click('.seg >> text=Đã hoàn thành'); print('done',await rows(pg))
        await pg.click('.seg >> text=Tất cả'); print('all',len(await rows(pg)))
        await pg.click('.seg >> text=Chưa hoàn thành'); await pg.select_option('select[data-pf=sup]','AKANO'); print('akano open',await rows(pg))
        await pg.fill('[data-pf=q]','LBC'); await pg.wait_for_timeout(500); print('search',await rows(pg))
        await pg.screenshot(path='/home/claude/po1.png')
        await pg.click('[data-pf=vcal]'); await pg.wait_for_selector('.cal'); 
        await pg.evaluate("PM='2026-12';render()"); 
        await pg.screenshot(path='/home/claude/po2.png',full_page=True)
        print('events',await pg.evaluate("document.querySelectorAll('.cal .ev').length"))
        print('ERRS',errs); await b.close()
asyncio.run(main())
