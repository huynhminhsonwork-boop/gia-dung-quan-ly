import asyncio,mimetypes,os
from playwright.async_api import async_playwright
ROOT='/home/claude/gia-dung-quan-ly'
async def handler(route):
    path=route.request.url.split('app.test/')[1].split('?')[0] or 'index.html'
    fp=os.path.join(ROOT,path)
    if os.path.exists(fp): await route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain')
    else: await route.fulfill(status=404,body='no')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':844})
        pg=await ctx.new_page()
        errs=[]
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
        await pg.route('http://app.test/**',handler)
        await pg.goto('http://app.test/index.html')
        await pg.click('text=Nạp dữ liệu từ file Master cũ')
        await pg.wait_for_selector('text=Lợi nhuận ròng tháng')
        # thêm giao dịch qua FAB
        await pg.click('#fab')
        await pg.fill('#f_a','1500000')
        await pg.select_option('#f_c','CHI PHÍ MARKETING')
        await pg.fill('#f_n','Test quảng cáo')
        await pg.click('#fsave')
        await pg.wait_for_timeout(300)
        n=await pg.evaluate('S.tx.length'); print('tx count',n, await pg.evaluate('S.tx.filter(r=>r.n==="Test quảng cáo").length'))
        # tổng quan sau khi thêm
        await pg.screenshot(path='/home/claude/m_dash.png')
        # thu
        await pg.click('#fab'); await pg.click('[data-seg=thu]'); await pg.fill('#f_a','5000000')
        print('thu cats',await pg.evaluate('[...document.querySelectorAll("#f_c option")].map(o=>o.value).slice(0,4)'))
        await pg.click('#fsave'); await pg.wait_for_timeout(200)
        # trả công nợ
        await pg.click('nav >> text="Công nợ NCC"'); await pg.click('[data-pay-due=d2]'); await pg.click('#fsave'); await pg.wait_for_timeout(200)
        print('due d2 paid',await pg.evaluate('S.dues[1].paid'),'tx linked',await pg.evaluate('S.tx.some(r=>r.id===S.dues[1].txId)'),'PO remain', await pg.evaluate('poRemain(S.pos.find(p=>p.code==="201126-ATOAN-01"))'))
        await pg.click('[data-undo-due=d2]'); await pg.wait_for_timeout(200)
        print('undo ok',await pg.evaluate('!S.dues[1].paid&&!S.tx.some(r=>r.id==="x")'))
        # PO mới
        await pg.click('nav >> text="Nhập hàng"'); await pg.click('text=+ Đơn nhập mới')
        await pg.fill('#f_sup','AKANO'); await pg.fill('#f_sku','BTT_BIEN'); await pg.fill('#f_qty','1000'); await pg.fill('#f_price','9700'); await pg.click('#fsave'); await pg.wait_for_timeout(200)
        print('po',await pg.evaluate('S.pos[S.pos.length-1].code'))
        # SKU inline
        await pg.click('nav >> text="Lời / Lỗ SKU"')
        inp=pg.locator('[data-sk="UNGDIMUA002_2PCS|ads"]'); await inp.fill('0'); await inp.press('Tab'); await pg.wait_for_timeout(200)
        print('status after ads=0',await pg.evaluate('skuCalc(S.skus.find(s=>s.sku==="UNGDIMUA002_2PCS")).status'))
        await pg.screenshot(path='/home/claude/m_sku.png')
        # báo cáo, drill
        await pg.click('nav >> text="Báo cáo LNR"'); await pg.click('[data-drill="chi|CHI PHÍ MARKETING"] td:first-child'); await pg.wait_for_timeout(200)
        print('drill tab',await pg.evaluate('VIEW'),await pg.evaluate('TXF.c'))
        await pg.screenshot(path='/home/claude/m_tx.png')
        # reload persistence qua localStorage
        await pg.reload(); await pg.wait_for_selector('main h1')
        print('after reload tx',await pg.evaluate('S.tx.length'))
        # backup / restore
        await pg.evaluate('(()=>{window.__bk=JSON.stringify(backupObj())})()')
        print('backup size',await pg.evaluate('window.__bk.length'))
        print('ERRS',errs)
        await b.close()
asyncio.run(main())
