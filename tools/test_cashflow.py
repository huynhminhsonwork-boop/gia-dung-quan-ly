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
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html'); await pg.click('text=Nạp dữ liệu từ file Master cũ'); await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        await pg.click('nav >> text="Dòng tiền"'); await pg.wait_for_selector('text=Quản lý dòng tiền')
        await pg.screenshot(path='/home/claude/c1.png',full_page=True)
        # thêm kế hoạch chi hằng tháng và 1 lần thu
        await pg.click('text=+ Kế hoạch thu / chi'); await pg.select_option('#f_rep','m'); await pg.fill('#f_a','2600000'); await pg.fill('#f_n','Tiền nhà'); await pg.click('#fsave'); await pg.wait_for_timeout(200)
        await pg.click('text=+ Kế hoạch thu / chi'); await pg.select_option('#f_t','thu'); await pg.fill('#f_a','30000000'); await pg.fill('#f_n','Rút Shopee dự kiến'); await pg.click('#fsave'); await pg.wait_for_timeout(200)
        print('plans',await pg.evaluate('S.plans.length'),'items',await pg.evaluate('forecast(56).list.length'),'min',await pg.evaluate('JSON.stringify(forecast(56).min)'))
        # đã thực hiện -> ghi sổ
        n0=await pg.evaluate('S.tx.length'); await pg.click('[data-done-plan]'); await pg.fill('#f_a','30000000'); await pg.click('#fsave'); await pg.wait_for_timeout(200)
        print('tx +',await pg.evaluate('S.tx.length')-n0,'plan done',await pg.evaluate('S.plans.some(p=>p.done)'))
        await pg.fill('[data-cashmin]','5000000'); await pg.press('[data-cashmin]','Tab'); await pg.wait_for_timeout(200)
        await pg.screenshot(path='/home/claude/c2.png',full_page=True)
        await pg.click('[data-cashm]:first-child'); print('drill',await pg.evaluate('VIEW'))
        await pg.click('nav >> text="Tổng quan"'); print('dash alert', 'Dự báo dòng tiền' in await pg.inner_text('main'))
        print('ERRS',errs); await b.close()
asyncio.run(main())
