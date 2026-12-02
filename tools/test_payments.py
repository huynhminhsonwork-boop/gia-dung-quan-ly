import asyncio,mimetypes,os
from playwright.async_api import async_playwright
ROOT='/home/claude/gia-dung-quan-ly'
async def handler(route):
    path=route.request.url.split('app.test/')[1].split('?')[0].split('#')[0] or 'index.html'
    fp=os.path.join(ROOT,path)
    await route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.exists(fp) else await route.fulfill(status=404,body='no')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1280,'height':900}); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html'); await pg.click('text=Nạp dữ liệu từ file Master cũ'); await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        await pg.click('nav >> text="Nhập hàng"')
        pid=await pg.evaluate('S.pos.find(p=>p.code==="181126-AKA-01").id')
        n0=await pg.evaluate('S.tx.length')
        for _ in range(2):
            await pg.click(f'[data-pay-po="{pid}"]'); await pg.fill('#f_a','10000000'); await pg.click('#fsave'); await pg.wait_for_timeout(150)
            if await pg.locator('#fsave').count(): await pg.click('#fsave'); await pg.wait_for_timeout(150)
        print('paid',await pg.evaluate(f'poPaid(S.pos.find(p=>p.id==="{pid}"))'),'tx +',await pg.evaluate('S.tx.length')-n0)
        await pg.click(f'[data-pay-list="{pid}"]'); await pg.wait_for_selector('text=Các khoản đã trả')
        await pg.screenshot(path='/home/claude/p1.png')
        await pg.click('[data-pay-del] >> nth=0'); await pg.click('#cy'); await pg.wait_for_timeout(300)
        print('after del paid',await pg.evaluate(f'poPaid(S.pos.find(p=>p.id==="{pid}"))'),'tx +',await pg.evaluate('S.tx.length')-n0, 'modal open', await pg.locator('text=Các khoản đã trả').count())
        await pg.click('[data-pay-edit] >> nth=0'); await pg.fill('#f_a','5000000'); await pg.click('#fsave'); await pg.wait_for_timeout(300)
        print('after edit paid',await pg.evaluate(f'poPaid(S.pos.find(p=>p.id==="{pid}"))'),'tx amount',await pg.evaluate('S.tx[S.tx.length-1].a'))
        print('ERRS',errs); await b.close()
asyncio.run(main())
