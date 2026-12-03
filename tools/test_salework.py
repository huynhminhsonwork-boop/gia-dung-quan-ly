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
        ctx=await b.new_context(viewport={'width':1280,'height':900},accept_downloads=True)
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html'); await pg.click('text=Nạp dữ liệu từ file Master cũ'); await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        await pg.click('nav >> text="Thu / Chi"'); await pg.click('[data-act=swexp]'); await pg.wait_for_selector('[data-sw="t:chi"]')
        await pg.select_option('[data-swv=m]','2026-10')
        D=await pg.evaluate("swTable(swData())")
        for r in D: print(r[0],'|',r[2],'|',r[3],'|',str(r[7])[:110])
        await pg.evaluate("S.cfg.swMap={'TIỀN ĐIỆN':'Tiền điện','THUÊ MẶT BẰNG':'Tiền điện'};render();swDraw()")
        print('map rows',await pg.evaluate("swData().rows.map(r=>r.c+':'+r.a)"))
        await pg.evaluate("S.cfg.swMap={};swDraw()")
        await pg.screenshot(path='/tmp/sw1.png')
        async with pg.expect_download() as dl: await pg.click('[data-sw=csv]')
        d=await dl.value; print('file',d.suggested_filename)
        await pg.click('[data-swd="0"]'); print('done',await pg.evaluate("Object.keys(S.cfg.swDone).length"))
        await pg.click('[data-sw="per:day"]'); await pg.fill('[data-swv=from]','2026-10-01'); await pg.fill('[data-swv=to]','2026-10-05'); await pg.dispatch_event('[data-swv=to]','change')
        print('day rows',await pg.evaluate("swData().rows.length"),await pg.evaluate("swData().rows[0]&&swData().rows[0].date"))
        await pg.click('[data-sw="t:thu"]'); print('thu rows',await pg.evaluate("swData().rows.length"))
        print('ERRS',errs); await b.close()
asyncio.run(main())
