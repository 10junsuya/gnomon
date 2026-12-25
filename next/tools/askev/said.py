"""지난 분기 질문의 낱말을 찾을 글. 분기보고서 '사업의 내용'에서 문장만 뽑고, 앞 사업보고서에 없던 문장에 표시한다.
python3 said.py → public/asktxt/<코드>.js  {n:접수번호, s:[[줄, 문장, 새것]]}. 질문을 붙여 넣은 때에만 부른다"""
from kr import *
import glob,sys
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/../../public/asktxt'
SEC=re.compile(r'^\d\. ?(사업의 개요|주요 ?제품|원재료|매출 및 수주|위험관리|주요계약|기타 참고)|사업의 개요|기타 참고사항|연구개발')
key=lambda s:re.sub(r'분기|반기|누적|연간|전년|동기|현재|년도|[년월일말기\d\s,.()%\'"‘’“”-]','',s)
def sents(L):
    on=False; out=[]
    for i,l in enumerate(L):
        if l.startswith('## '):
            on=bool(SEC.search(l[3:].strip())) and '주석' not in l; continue
        if not on or l.count('|')>1: continue
        for z in l.split('|'):
            for s in re.split(r'(?<=[다함음됨임]\.) ?(?=[^\s\d)])',z.strip()):
                s=re.sub(r'\s+',' ',s).strip(' -·○◦▶※*')
                if 25<=len(s)<=420 and len(re.findall('[가-힣]',s))>12 and not re.search(r'단위|기준일|^주?\s?\d?\)|^\(?주\d|jpg',s[:40]) and not re.search('산출 ?기준|배출권|온실가스|폐수|수질|대기오염|참조 ?(바랍|하시)',s): out.append((i+1,s[:260]))
    return out
def one(c,cap=20000):
    L=read(c).split('\n'); st=[i for i,l in enumerate(L) if l.startswith('=== ')]+[len(L)]
    m=re.search(r'rcpNo=(\d{14})',L[st[0]]); A=sents(L[:st[1]]); B={key(s) for _,s in sents(L[st[1]:st[2]])} if len(st)>2 else None
    seen=set(); R=[]
    for i,s in A:
        k=key(s)
        if k in seen: continue
        seen.add(k); R.append([i,s,int(B is not None and k not in B)])
    n=0; K=set()
    for j in sorted(range(len(R)),key=lambda j:(-R[j][2],j)): # 넘치면 새로 적힌 문장을 먼저 남긴다
        b=len(R[j][1].encode()); 
        if n+b>cap: continue
        n+=b; K.add(j)
    return dict(n=m[1] if m else '',s=[r for j,r in enumerate(R) if j in K])
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); z=n=new=0
    for c in sys.argv[1:] or sorted(os.path.basename(p)[:6] for p in glob.glob(H+'/../../public/ask/*.js')):
        o=one(c); s=f'(window.PROASKT=window.PROASKT||{{}})["{c}"]={json.dumps(o,ensure_ascii=False,separators=(",",":"))};'
        open(f'{OUT}/{c}.js','w',encoding='utf8').write(s); z+=len(s.encode()); n+=len(o['s']); new+=sum(r[2] for r in o['s'])
    print(n,'문장, 새로 적힌',new,f'{z/1e6:.1f}MB')
