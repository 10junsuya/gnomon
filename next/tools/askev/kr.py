"""분기보고서 글에서 증거를 뽑는 연장통. 언어 모델 없음."""
import gzip,re,json,os
F=os.environ.get('FILINGS','/tmp/filings-kr')+'/%s.txt.gz'
BK=os.environ.get('CORPUS','/tmp/ai-j13/corpus/kr')+'/%s.json.gz'
def year(c):
    """분기보고서만 받은 회사: 사업보고서의 '3. 원재료 및 생산설비' 장을 보고서 글 모음에서. → (글, 접수번호, 접수한 날) 또는 None"""
    if not os.path.exists(BK%c): return None
    R=json.load(gzip.open(BK%c,'rt',encoding='utf8'))['reports']; r=R.get('2025') or {}
    if not r.get('biz') or not r.get('r'): return None
    return '\n'.join(['=== 사업보고서 (2025.12) ===']+[l for t,s in r['biz'].items() if t.startswith('3.') for l in ['## '+t]+s.split('\n')]),r['r'],r.get('d') or r['r'][:8]
def read(c):
    with gzip.open(F%c,'rt',encoding='utf8') as f: return f.read()
def load(c):
    s=read(c)
    L=s.split('\n'); st=[i for i,l in enumerate(L) if l.startswith('=== ')]
    a=st[0] if st else 0; b=st[1] if len(st)>1 else len(L)
    return L[a:b],[L[i] for i in st]
def heads(L): return [(i,l[3:].strip()) for i,l in enumerate(L) if l.startswith('## ')]
def sec(L,pat,cons=True):
    """제목이 맞는 장들 [(시작줄,제목,줄들)]"""
    H=heads(L); out=[]
    for k,(i,t) in enumerate(H):
        if re.search(pat,t) and (not cons or '(연결)' in t):
            out.append((i,t,L[i+1:H[k+1][0] if k+1<len(H) else len(L)]))
    return out
N=re.compile(r'^[\(\-△▲−]?\s*\d[\d,]*(\.\d+)?\s*%?\)?$')
def num(s):
    s=s.strip()
    if s in('-','－','0'): return 0.0
    if not N.match(s): return None
    v=float(re.sub(r'[^\d.]','',s)); return -v if s[0] in '(-△▲−' else v
U={'원':1e-8,'천원':1e-5,'백만원':1e-2,'억원':1.0}
def unit(s):
    m=re.search(r'단위\s*[:：]?\s*(백만원|천원|억원|원)',s.replace(' ','')); return U[m[1]] if m else None
PER=re.compile(r'^(당분기말|당분기|전분기말|전분기|당기말|전기말|당기|전기|당반기|전반기)\s*(\||$)')
def rows(ls,base):
    """표 줄을 [기간, 칸이름, 부모, 숫자들(억원), 줄번호, 원문, 석달칸인가]로"""
    per='';u=None;three=False;out=[];par=''
    for j,l in enumerate(ls):
        m=PER.match(l.strip())
        if m: per=m[1];three=False;par=''
        x=unit(l)
        if x: u=x
        if '3개월' in l: three=True
        c=[z.strip() for z in l.split('|')]
        if len(c)<2: continue
        k=len(c)
        while k>0 and num(c[k-1]) is not None: k-=1
        v=[num(z) for z in c[k:]]
        if not v or k==0: continue
        lab=[z for z in c[:k] if z]
        if not lab: continue
        if len(lab)>1: par=lab[0]
        out.append(dict(per=per,lab=lab[-1],par=par,v=[x*(u or 1e-8) for x in v],raw_v=v,ln=base+1+j+1,raw=l.strip()[:200],three=three,unit=u))
    return out
