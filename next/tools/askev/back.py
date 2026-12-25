"""수주잔고: 분기보고서의 수주상황 표에서 합계 줄을 읽는다 → public/askback.js  {회사: [이번 잔고(억 원), 지난해 말, 접수번호, 원문 줄]}
python3 back.py    (FILINGS=원문 폴더)
믿는 조건을 모두 채운 것만 넣는다: 머리 마지막 칸이 수주잔고이고, 합계 줄에서 수주총액 − 기납품액 = 잔고(또는 이월 + 새로 받은 것 − 넘긴 것 = 잔고)이고, 단위가 원화이고, 그런 표가 보고서에 하나뿐일 것."""
import glob,sys
from kr import *
H=os.path.dirname(os.path.abspath(__file__)); UN={'원':1e-8,'천원':1e-5,'백만원':1e-2,'억원':1.0,'십억원':10.0}
cells=lambda l:[z.strip() for z in l.split('|')]
flat=lambda s:re.sub(r'\s','',s)
def won(L,i):
    """머리 위 여섯 줄 안의 단위. 외화가 섞이면 None"""
    for l in reversed(L[max(0,i-6):i+1]):
        m=re.search(r'단위[:：]?([^)|]*)',flat(l))
        if m:
            if re.search('USD|달러|불|천$|EUR|외화|유로|위안|엔',m[1]): return None
            u=re.findall('십억원|백만원|천원|억원|원',m[1]); return UN[u[-1]] if u else None
    return None
def read_back(L):
    out=[]
    for i,l in enumerate(L):
        h=[flat(z) for z in cells(l)]
        if len(h)<3 or not re.search('수주(잔고|잔액)(액|금액)?$',h[-1]) or not re.search('기납품|납품액|완성공사|매출액',' '.join(h)): continue
        u=won(L,i); qty=False; j=i+1
        if j<len(L) and '수량' in L[j] and '금액' in L[j]: qty=flat(L[j]).count('수량')==flat(L[j]).count('금액'); j+=1
        elif j<len(L) and '수량' in L[j]: continue
        rows=[]
        while j<len(L) and '|' in L[j] and j-i<120:
            c=cells(L[j]); v=[]
            while c and num(c[-1]) is not None: v.insert(0,num(c.pop()))
            rows.append((j,[flat(z) for z in c if z],v)); j+=1
        if not rows or not u: continue
        T=[r for r in rows if r[1] and re.fullmatch(r'(총)?(합계|계|총계)',r[1][0])] or (rows if len(rows)==1 else [])
        if not T: continue
        k,_,v=T[-1]; raw=v; full=qty and len(raw)==flat(L[i+1]).count('수량')+flat(L[i+1]).count('금액')
        same=len(rows)>1 and abs(sum(r[2][-1] for r in rows if r[2] and r[0]!=k and not re.fullmatch('소계|합계|계|총계',(r[1] or [''])[0]))-raw[-1])<=max(2,abs(raw[-1])*2e-4) if raw else False
        if qty: v=v[1::2] if len(v)%2==0 else []
        if len(v)<3 or v[-1]<=0: continue
        tol=max(2,abs(v[-1])*2e-4); ok=abs(v[-3]-v[-2]-v[-1])<=tol or len(v)>=4 and abs(v[-4]+v[-3]-v[-2]-v[-1])<=tol
        ok=ok or (full and same) # 이월 잔액이 따로 있어 셋의 뺄셈이 안 맞는 표: 칸 수가 머리와 같고 줄들의 잔고를 더하면 합계일 때
        if ok: out.append((round(v[-1]*u,1),k+1,L[k].strip()[:200]))
    return out
def docs(c):
    L=read(c).split('\n'); st=[i for i,l in enumerate(L) if l.startswith('=== ')]+[len(L)]; return [(L[a],L[a:b]) for a,b in zip(st,st[1:])]
if __name__=='__main__':
    O={}; many=0
    for p in sorted(glob.glob(F.replace('%s','*'))):
        c=os.path.basename(p)[:6]; D=docs(c)
        if not D or '분기' not in D[0][0]: continue
        a=read_back(D[0][1]); A={x[0] for x in a}
        if len(A)!=1: many+=len(A)>1; continue
        no=re.search(r'rcpNo=(\d{14})',D[0][0]); b=next((read_back(z) for h,z in D[1:] if '사업' in h and '2025' in h),[]); B={x[0] for x in b}
        O[c]=[a[0][0],list(B)[0] if len(B)==1 else None,no[1] if no else '',a[0][2]]
    s0=open(H+'/../../public/prokr.js',encoding='utf8').read(); PK=json.loads(s0[s0.index('{'):s0.rindex('}')+1]); r=PK['cols'].index('rev')
    for c in list(O): # 한 해 매출의 2%도 안 되거나 서른 배가 넘으면 단위를 잘못 읽은 것으로 본다
        v=[q[r] for q in PK['co'].get(c,[0]*8)[7][-4:] if q and q[r]] if PK['co'].get(c) else []; y=sum(v)*4/len(v) if v else 0
        if not y or not .02<O[c][0]/y<30: print('뺌',c,O[c][0],y); del O[c]
    s='window.PROBACK='+json.dumps(O,ensure_ascii=False,separators=(',',':'))+';'; open(H+'/../../public/askback.js','w',encoding='utf8').write(s); print(len(O),'곳, 표가 둘 넘어 비운 곳',many,len(s.encode())//1024,'KB')
