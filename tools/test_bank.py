import asyncio,mimetypes,os,json,sys
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/tmp/saoke.json'))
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
        n0=await pg.evaluate("S.tx.length")
        await pg.click('nav >> text="Thu / Chi"'); await pg.wait_for_selector('[data-act=impbank]')
        await pg.evaluate("rows=>{window.__P=bankPrepare(parseBank(rows));bankModal(window.__P)}",ROWS)
        info=await pg.evaluate("({n:__P.rows.length,ok:__P.ok,open:__P.opening,close:__P.closing,t:__P.sumT,c:__P.sumC,dup:__P.rows.filter(r=>r.dup).length,maybe:__P.rows.filter(r=>r.maybe).length})")
        print(info)
        for r in await pg.evaluate("__P.rows.map(r=>[r.d,r.t,r.a,r.c,r.src,r.maybe?'MAYBE':''].join(' | ')+' | '+r.n.slice(0,40))"): print(r)
        await pg.screenshot(path='/tmp/bank1.png')
        await pg.click('#bkall'); await pg.click('#bkgo')
        print('tx',n0,'->',await pg.evaluate("S.tx.length"))
        # nhập lần 2 -> toàn bộ là trùng
        await pg.evaluate("rows=>{window.__P=bankPrepare(parseBank(rows))}",ROWS)
        print('lần 2 dup',await pg.evaluate("__P.rows.filter(r=>r.dup).length"))
        await pg.wait_for_selector('#rfix'); await pg.screenshot(path='/tmp/bank2.png')
        print('ref',await pg.evaluate("S.cfg.bankRef"),'gap',await pg.evaluate("bankGap().gap"))
        await pg.click('#rfix'); print('after fix gap',await pg.evaluate("bankGap().gap"),'adj',await pg.evaluate("S.cfg.adj"))
        await pg.screenshot(path='/tmp/bank3.png')
        print('ERRS',errs); await b.close()
asyncio.run(main())
