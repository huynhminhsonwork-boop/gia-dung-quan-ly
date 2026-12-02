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
        ctx=await b.new_context(viewport={'width':1280,'height':900},permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html'); await pg.click('text=Nạp dữ liệu từ file Master cũ'); await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        await pg.click('nav >> text="Nhập hàng"'); await pg.click('text=Lịch giao / nhận hàng')
        await pg.click('text=+ Thêm lịch')
        await pg.select_option('#f_kind','nhan'); await pg.fill('#f_d','2026-12-02'); await pg.fill('#f_who','SHOPEE'); await pg.fill('#f_time','NGUYÊN NGÀY')
        await pg.fill('#f_pack','Lót bồn cầu NILON: 13 bao lớn\nỔ khoá 32mm: 230 cái'); await pg.fill('#f_note','ĐÓNG TRƯỚC 2 NGÀY GIAO HÀNG'); await pg.click('#fsave')
        await pg.click('text=+ Thêm lịch'); await pg.fill('#f_d','2026-12-01'); await pg.fill('#f_who','CHÚ QUANG XE TẢI'); await pg.fill('#f_time','SÁNG SAU 10H30'); await pg.click('#fsave')
        await pg.screenshot(path='/tmp/recv1.png')
        print('rows',await pg.evaluate("[...document.querySelectorAll('main tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').slice(0,70))"))
        await pg.click('[data-done-recv] >> nth=0'); print('open after done',await pg.evaluate("document.querySelectorAll('main tbody tr').length"))
        await pg.click('[data-rf=done]'); print('done',await pg.evaluate("document.querySelectorAll('main tbody tr').length"))
        await pg.click('[data-rf=open]'); await pg.click('text=Sao chép gửi Zalo'); await pg.wait_for_timeout(300)
        print(await pg.evaluate("recvText()"))
        await pg.reload(); await pg.wait_for_selector('nav'); await pg.click('nav >> text="Nhập hàng"'); await pg.click('text=Lịch giao / nhận hàng')
        print('after reload',await pg.evaluate("S.recv.length"))
        await pg.click('[data-del-recv] >> nth=0'); await pg.click('#cy'); print('after del',await pg.evaluate("S.recv.length"))
        print('ERRS',errs); await b.close()
asyncio.run(main())
