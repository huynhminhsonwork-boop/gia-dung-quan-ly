import asyncio,mimetypes,os,json,time,urllib.parse
from playwright.async_api import async_playwright
ROOT='/home/claude/gia-dung-quan-ly'
DB={'v':0,'data':None}
KEY='k123'
async def app(route):
    path=route.request.url.split('app.test/')[1].split('?')[0].split('#')[0] or 'index.html'
    fp=os.path.join(ROOT,path)
    await route.fulfill(path=fp,content_type=mimetypes.guess_type(fp)[0] or 'text/plain') if os.path.exists(fp) else await route.fulfill(status=404,body='no')
async def gas(route):
    req=route.request
    h={'access-control-allow-origin':'*'}
    if req.method=='GET':
        q=urllib.parse.parse_qs(urllib.parse.urlparse(req.url).query)
        if q.get('key',[''])[0]!=KEY: return await route.fulfill(body=json.dumps({'error':'auth'}),headers=h,content_type='application/json')
        return await route.fulfill(body=json.dumps({'v':DB['v'],'data':DB['data']}),headers=h,content_type='application/json')
    if req.method=='OPTIONS': return await route.fulfill(status=204,headers=h)
    b=json.loads(req.post_data)
    if b['key']!=KEY: return await route.fulfill(body=json.dumps({'error':'auth'}),headers=h,content_type='application/json')
    if DB['v'] and b['base']!=DB['v']: return await route.fulfill(body=json.dumps({'conflict':True,'v':DB['v']}),headers=h,content_type='application/json')
    DB['v']=int(time.time()*1000); DB['data']=b['data']
    await route.fulfill(body=json.dumps({'ok':True,'v':DB['v']}),headers=h,content_type='application/json')
async def mk(b):
    ctx=await b.new_context(viewport={'width':1100,'height':800}); pg=await ctx.new_page()
    errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('http://app.test/**',app); await pg.route('https://script.google.com/**',gas)
    return pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        A,ea=await mk(b); B,eb=await mk(b)
        await A.goto('http://app.test/index.html'); await A.click('text=Nạp dữ liệu từ file Master cũ'); await A.wait_for_selector('text=Lợi nhuận ròng tháng')
        await A.click('nav >> text="Cài đặt"')
        await A.fill('#sy_url','https://script.google.com/macros/s/AKtest/exec'); await A.fill('#sy_key',KEY); await A.click('text=Lưu & kết nối'); await A.wait_for_timeout(1500)
        print('A pushed', len(DB['data']['tx']) if DB['data'] else None)
        link='http://app.test/index.html#sync='+urllib.parse.quote('https://script.google.com/macros/s/AKtest/exec',safe='')+'|'+KEY
        await B.goto(link); await B.wait_for_selector('main h1',timeout=8000); await B.wait_for_timeout(1000)
        print('B tx',await B.evaluate('S?S.tx.length:null'))
        # B thêm giao dịch, xóa một giao dịch
        await B.evaluate('(()=>{S.tx.push({id:"tB1",t:"chi",d:"2026-12-02",c:"TIỀN ĐIỆN",a:123000,n:"từ B",g:""});tomb("t5");S.tx=S.tx.filter(x=>x.id!=="t5");markDirty()})()')
        await B.wait_for_timeout(2500)
        print('server tx',len(DB['data']['tx']),'has tB1',any(x['id']=='tB1' for x in DB['data']['tx']),'t5 gone',not any(x['id']=='t5' for x in DB['data']['tx']))
        # A có thay đổi chưa đồng bộ, rồi sync -> hợp nhất
        await A.evaluate('(()=>{S.tx.push({id:"tA1",t:"thu",d:"2026-12-02",c:"KHÁC",a:5000,n:"từ A",g:""});markDirty()})()')
        await A.wait_for_timeout(3500)
        print('A has tB1',await A.evaluate('S.tx.some(x=>x.id==="tB1")'),'A t5 gone',await A.evaluate('!S.tx.some(x=>x.id==="t5")'))
        print('server has tA1',any(x['id']=='tA1' for x in DB['data']['tx']),'tB1',any(x['id']=='tB1' for x in DB['data']['tx']))
        await B.evaluate('syncNow()'); await B.wait_for_timeout(800)
        print('B has tA1',await B.evaluate('S.tx.some(x=>x.id==="tA1")'))
        print('errs',ea,eb)
        await b.close()
asyncio.run(main())
