import asyncio,mimetypes,os
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
        await pg.click('nav >> text="Chi phí cố định"'); await pg.wait_for_selector('[data-fx-tpl]')
        t0=await pg.evaluate("today()"); m=t0[:7]; print('today',t0)
        await pg.click('[data-fx-tpl="0"]'); await pg.fill('#f_a','5000000'); await pg.fill('#f_d',m+'-01'); await pg.click('#fsave')
        await pg.click('[data-fx-tpl="2"]'); await pg.fill('#f_a','3000000'); await pg.fill('#f_d',m+'-28'); await pg.click('#fsave')
        print('rows',await pg.evaluate("[...document.querySelectorAll('main tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' '))"))
        print('late in forecast',await pg.evaluate("forecast(56).list.filter(i=>i.late&&/Tiền nhà/.test(i.n)).length"))
        await pg.click('[data-fx-pay]'); await pg.click('#fsave')
        print('after pay',await pg.evaluate("[...document.querySelectorAll('main tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').slice(0,90))"))
        print('late after',await pg.evaluate("forecast(56).list.filter(i=>/Tiền nhà/.test(i.n)&&i.d<=today()).length"))
        # tự khớp: thêm giao dịch lương đóng gói 3tr trong tháng
        await pg.evaluate("S.tx.push({id:'zz',t:'chi',d:today(),c:'LƯƠNG ĐÓNG GÓI',a:3000000,n:'x',g:''});render()")
        print('auto',await pg.evaluate("Object.keys(fixedStatus(today().slice(0,7))).length"))
        await pg.screenshot(path='/tmp/fixed1.png')
        await pg.click('[data-fx-undo]'); await pg.click('#cy'); print('undo',await pg.evaluate("Object.keys(fixedStatus(today().slice(0,7))).length"))
        await pg.click('nav >> text="Tổng quan"'); print('dash alert',await pg.evaluate("[...document.querySelectorAll('.alert')].map(a=>a.innerText).filter(x=>/cố định/.test(x))"))
        print('ERRS',errs); await b.close()
asyncio.run(main())
