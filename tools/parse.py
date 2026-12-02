import csv,io,re,json,sys
txt=open('/mnt/user-data/uploads/0145d5c5-FILE_MASTER_GIA_D_NG',encoding='utf-8').read()
parts=re.split(r'^## Sheet name: ?(.*)$',txt,flags=re.M)
sheets={}
for i in range(1,len(parts),2):
    sheets[parts[i].strip()]=parts[i+1].strip('\n')
def rows(n): return list(csv.reader(io.StringIO(sheets[n])))
def money(s):
    s=(s or '').replace('₫','').replace('đ','').replace('.','').replace(' ','').replace(',','.')
    try: return float(s)
    except: return None
def date(s):
    m=re.match(r'(\d+)/(\d+)/(\d{4})',(s or '').strip())
    return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}" if m else None
if __name__=='__main__':
    for n in ['DÒNG THU','DÒNG CHI','DÒNG TIỀN VAY']:
        r=rows(n); print(n,len(r))
        bad=[x for x in r[1:] if x and not date(x[0])][:5]; print('bad dates',bad)
        print(r[-3:])
    r=rows('DÒNG CHI'); print([x for x in r if len(x)>5][:5])
    print(max(len(x) for x in r))
    r=rows('RAW_GIA_VON'); print(len(r)); 
    for x in r[:3]+r[-3:]: print(x)
    print(sorted(set(date(x[0])[:7] for x in rows('DÒNG CHI')[1:] if date(x[0])))[:40])
