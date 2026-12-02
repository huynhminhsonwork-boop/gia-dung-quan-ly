from parse import *
import json,re,collections
def num(s):
    v=money(s); return v if v is not None else 0
seed={'version':1}
# Giao dịch
tx=[]
for kind,name,cols in (('thu','DÒNG THU',None),('chi','DÒNG CHI',None)):
    for x in rows(name)[1:]:
        x=x+['']*6
        a=num(x[2])
        if not a and not x[1].strip(): continue
        d=date(x[0]) or ''
        if d.startswith('1899'): d=''
        cat=x[1].strip() or 'CHƯA PHÂN LOẠI'
        tx.append({'t':kind,'d':d,'c':cat,'a':a,'n':x[3].strip(),'g':x[4].strip()})
tx.sort(key=lambda r:(r['d'] or '9999'))
for i,r in enumerate(tx): r['id']='t%d'%(i+1)
seed['tx']=tx
# vay
loans=[]
for i,x in enumerate(rows('DÒNG TIỀN VAY')[1:]):
    x=x+['']*8
    if not num(x[3]): continue
    loans.append({'id':'l%d'%(i+1),'d':date(x[0]) or '','from':x[1].strip(),'to':x[2].strip(),'a':num(x[3]),'n':x[4].strip(),'g':x[5].strip(),'due':date(x[6]) or '','paid':x[7].strip()=='ĐÃ TRẢ'})
seed['loans']=loans
# PO
pos=[]
for x in rows('THEO DÕI LỊCH NHẬP HÀNG')[2:]:
    x=x+['']*16
    if not x[0].strip(): continue
    qty=num(x[4]); price=num(x[11]); total=num(x[13]) or qty*price
    st='Đã nhận' if x[15].strip()=='Hoàn Thành' else 'Chờ hàng'
    pos.append({'id':'p%d'%(len(pos)+1),'code':x[0].strip(),'sku':x[1].strip(),'sup':x[2].strip(),'packer':x[3].strip(),'qty':qty,'d':date(x[5]) or '','eta':date(x[7]) or '','price':price,'dep':num(x[12]),'st':st,'ship':0,'tax':0})
seed['pos']=pos
# dues (công nợ)
dues=[]
for x in rows('CÔNG NỢ')[1:]:
    x=x+['']*7
    if not x[0].strip() or not num(x[5]): continue
    dues.append({'id':'d%d'%(len(dues)+1),'sup':x[0].strip(),'po':x[1].strip(),'recv':date(x[2]) or date(x[3]) or '','due':date(x[4]) or '','a':num(x[5]),'n':x[6].strip().replace('\n',' / '),'paid':False})
seed['dues']=dues
# SKU
cost={}
for x in rows('RAW_GIA_VON')[1:]:
    x=x+['']*7
    if x[0].strip():
        cost[x[0].strip()]=(x[1].strip(),float(x[6].replace(',','.')) if re.fullmatch(r'[\d.,]+',x[6].strip() or 'x') else None)
ads={}
for x in rows('CHI_PHI_QUANG_CAO')[1:]:
    x=x+['']*9
    if x[6].strip(): ads[x[6].strip()]=(num(x[7]),num(x[8]))
pack={}
for x in rows('DINH_MUC_DONG_GOI')[1:]:
    x=x+['']*6
    if x[4].strip(): pack[x[4].strip()]=num(x[5])
skus={}
for x in rows('RAW_GIA_BAN')[1:]:
    x=x+['']*9
    sku=x[5].strip()
    if not sku: sku='THIẾU-'+x[3].strip()
    price=num(x[7]) or num(x[6])
    key=sku
    if key in skus: continue
    c=cost.get(sku.split('_')[0] if sku not in cost else sku)
    skus[key]={'sku':sku,'pid':x[0].strip(),'vid':x[3].strip(),'name':x[1].strip()[:110],'var':x[4].strip(),'price':price,'cost':(cost.get(sku) or (None,None))[1],'ads':0,'pack':pack.get(sku,0),'dis':0,'disv':0}
    if sku in ads and ads[sku][1]: skus[key]['ads']=round(ads[sku][0]/ads[sku][1])
seed['skus']=list(skus.values())
# Cost-only products not in price list
seed['costOnly']=[{'sku':k,'name':v[0][:110],'cost':v[1]} for k,v in cost.items() if k not in skus]
seed['shopee']={'2025-11':25525624,'2025-12':14683281,'2026-01':22871339,'2026-02':21481310,'2026-03':51412569}
seed['cfg']={'opening':-16692104,'fixPct':13.5,'txPct':6,'taxPct':1.5,'vcPct':5.5,'vcCap':50000,'vcOn':1,'infra':3000,'labor':2900,
 'budget':{'_thuLN':17000000,'BIẾN PHÍ PHÁT SINH KHO (KHÁC)':0,'CHI PHÍ MARKETING':1800000,'ĐẦU TƯ THIẾT BỊ & DỤNG CỤ':0,'NGUYÊN VẬT LIỆU ĐÓNG GÓI':1700000,'TIỀN ĐIỆN':600000,'LƯƠNG ĐÓNG GÓI':5000000,'SEEDING':100000,'LƯƠNG VẬN HÀNH':2000000,'Phần mềm':509000,'PHÍ ĐƠN THHT':100000,'THUÊ MẶT BẰNG':2600000,'PHÍ RÚT TIỀN SHOPEE':160000}}
json.dump(seed,open('seed.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:len(v) for k,v in seed.items() if isinstance(v,list)}, sum(1 for s in seed['skus'] if s['cost'] is None),'sku thiếu giá vốn')
print(collections.Counter(r['c'] for r in tx if r['t']=='chi').most_common(30))
print(collections.Counter(r['c'] for r in tx if r['t']=='thu'))
import os;print(os.path.getsize('seed.json'))
print(pos[:2],dues[:1])
