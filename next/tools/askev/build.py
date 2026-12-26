"""분기보고서가 있는 회사마다 질문의 증거 파일을 만든다.  python3 build.py [회사코드 ...]  (FILINGS=원문 폴더)
나오는 것: public/ask/<코드>.js 와 src/askidx.js(있는 회사 목록).
꼴: {d:[[문서 이름, 접수번호, 날짜]], q:[질문], e:[[종류, 이름, 지금, 앞, 단위, 기간, 문서, 줄]], r:[[이름, 새 가동률, 지난해]], s:대본에 넣을 사실, x:버린 종류}
질문의 원문은 src:[[문서 번호, 줄, 원문]]"""
from frames import *
import glob, gzip, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import linecheck as LC, samenum
OUT=os.environ.get('ASKOUT') or H+'/../../public/ask'
def docs(c):
    R=[]
    for l in read(c).split('\n'):
        m=l.startswith('=== ') and re.match(r'=== (.+?) \| 접수 (\d{8}).*?rcpNo=(\d{14})',l)
        if m: R.append([m[1],m[3],m[2]])
    y=year(c) if len(R)==1 else None
    if y: R.append(['사업보고서 (2025.12)',y[1],y[2]])
    return R
def src(D,e,L=None):
    """증거 하나를 [문서 번호, 줄, 원문]으로. 투자나 계약 공시는 그 공시를 문서로 넣는다"""
    if isinstance(e,tuple): return [0,e[0],e[1][:220]]
    m=re.match(r'(.+?) (\d+)줄$',e['src'])
    if m:
        i=next((i for i,d in enumerate(D) if d[0]==m[1]),None); return None if i is None else [i,int(m[2]),(L[int(m[2])-1].strip()[:220] if e['kind']=='acq' and L else e['raw'][:90]+' … '+e['raw'][-125:] if e['kind']=='prog' and len(e['raw'])>220 else e['raw'][:220])]
    no=e['src'].split()[-1]
    if not re.fullmatch(r'\d{14}',no): return None
    no=e.get('no') if re.fullmatch(r'\d{14}',str(e.get('no'))) else no
    i=next((i for i,d in enumerate(D) if d[1]==no),None)
    if i is None:
        D.append([{'d_order':'공급계약 공시','d_end':'계약 해지 공시','d_invest':'시설투자 공시','first':'처음 공시'}.get(e['kind'],'공시'),no,no[:8]]); i=len(D)-1
    w=' | '.join(z for z in [e['s'][:90],e['who'],won(e['v']) if e['v'] else '',f"{ym(e['e'])}까지" if re.fullmatch(r'\d{8}',e.get('e') or '') else ''] if z); return [i,0,w]
def prior(D,e,n2):
    """견준 앞의 값이 적힌 줄. 지난해 가동률은 사업보고서(둘째 문서)에 있다"""
    w=e.get('was') if isinstance(e,dict) else None
    if not w: return None
    k=1 if len(w)>2 else 0
    return [k,w[0]+(n2 if k else 0),w[1][:220]] if k<len(D) else None
def r1(v): return None if v is None else round(v,1) if abs(v)<1e4 else round(v)
def one(c):
    G=graph(c); x,R,err=questions(G)
    if err: raise RuntimeError(f'{c} {err}')
    D=docs(c); Qs=[]; n2=sum(1 for _ in G['L']) # 둘째 문서는 첫 문서 바로 뒤에서 시작한다
    for q in R:
        S=[s for e in q['src'] for s in (src(D,e,G['L']),prior(D,e,n2)) if s]; seen=[]
        for s in S:
            if s not in seen: seen.append(s)
        if not seen: continue
        Qs.append(dict(id=q['id'],sec=q['sec'],g=q['g'],who=q['who'],w=q['w'],q=q['q'],ev=q['ev'],cand=q['cand'],n=q['n'],src=seen[:8]))
    E=[]; f=G['f']; cnt={}
    lim={'seg_rev':8,'seg_op':8,'mix':8,'asp':6,'rate':6,'cust':5,'geo':8,'inv':6,'chan':2,'sub':1,'acq':3,'sga':6,'back':5}
    for e in sorted([e for e in G['E'] if e['kind'] in lim and e['v'] is not None],key=lambda e:-abs((e['v'] or 0)-(e['p'] or 0)) if e['kind']=='sga' else 0):
        k=e['kind']; cnt[k]=cnt.get(k,0)+1
        if cnt[k]>lim[k]: continue
        s=src(D,e)
        if s: E.append([k,seg(e['s'])[:40],r1(e['v']),r1(e['p']),e['u'],e.get('per') or e.get('b') or (e.get('date') or ''),s[0],s[1]])
    S=[]; so={e['s']:e for e in G['E'] if e['kind']=='seg_op'}; fi=isf(x)
    for e in sorted([e for e in G['E'] if e['kind']=='seg_rev' and e['p'] and e['p']>0 and e['v']>0 and not re.search('^기타',e['s'])],key=lambda e:-e['v'])[:4] if not fi else []:
        g=(e['v']/e['p']-1)*100; o=so.get(e['s']); per=e['per'].replace('3분기','3분기').replace('1~9월','1월부터 9월까지')
        S.append(f"{seg(e['s'])} 부문의 {per} 매출은 {won(e['v'])}입니다. 1년 전보다 {abs(g):.1f}% {'늘었' if g>0 else '줄었'}습니다.".replace('사업 부문','사업').replace('부문 부문','부문')+(f" {'영업이익' if o['v']>=0 else '영업손실'}은 {won(abs(o['v']))}입니다." if o else ''))
    if fi:
        for e in sorted(so.values(),key=lambda e:-abs(e['v']))[:4]: S.append(f"{re.sub(' ?부문$','',seg(e['s']))} 부문의 {e['per'].replace('1~9월','1월부터 9월까지')} {'영업이익' if e['v']>=0 else '영업손실'}은 {won(abs(e['v']))}입니다.")
    for e in [e for e in G['E'] if e['kind']=='asp'][:3]: S.append(f"{e['s']} 평균 판매가격은 {e['b']} {abs(e['v']):g}% {'올랐' if e['v']>0 else '내렸'}습니다.")
    RT=[[e['s'],r1(e['v']),r1(e['p'])] for e in G['E'] if e['kind']=='rate' and 0<e['v']<=130 and not re.search('^기 ?타',e['s'])][:6]
    return dict(v=1,d=D,q=Qs,e=E,r=RT,s=S,x=G['cut'])
def bad(o):
    """내보내기 전에 거르는 잣대. 걸리면 그 질문을 버리고 이름을 남긴다"""
    B=[]
    for q in o['q']:
        t=q['q']; w=None
        if re.search(r'None|nan|\bTrue|\{|\}|undefined',t) or '  ' in t: w='깨진 글자'
        elif not 1<=t.count('?')<=3: w='물음 개수'
        elif len(t)>330: w='너무 김'
        elif re.search(r'([가-힣])\(?을\)?를|은는|이가 이가',t): w='조사'
        elif re.search(r'(?<![\d,.])0(\.0)?억 원에서 0',t): w='빈 숫자'
        if w: B.append((q['id'],w))
    o['q']=[q for q in o['q'] if q['id'] not in {b[0] for b in B}]; return B
def sure_late(c,o):
    """'세 번 바뀌어'는 처음 공시부터 정정 공시를 원문에서 하나하나 세어 같을 때만 말한다 (linecheck.late). 아니면 횟수만 빼고 앞뒤 때는 남긴다"""
    A=[q for q in o['q'] if q['id'].startswith('v:late') and re.search(r'끝나는 때가 \S+ 번 바뀌어 ',q['q'])]; p=os.path.join(os.environ.get('EVDOC','/tmp/ai30/t/raw/events-doc-kr'),f'{c}.json.gz')
    if not A: return
    X=json.load(gzip.open(p)) if os.path.exists(p) else {}
    for q in A:
        if LC.late(q,X,[o['d'][z[0]][1] for z in q['src']]): q['q']=re.sub(r'(끝나는 때가 )\S+ 번 바뀌어 ',r'\1',q['q'])
LLM=json.load(open(os.environ['LLMQ'])) if os.environ.get('LLMQ') else {} # llm.py 가 거른 것. 없으면 규칙 질문만
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); codes=sys.argv[1:] or sorted(os.path.basename(p)[:6] for p in glob.glob(F.replace('%s','*'))); n=k=z=0; ok=[]; drop=[]
    for c in codes:
        if not PK['co'].get(c): print('넘김, 숫자 자료 없음',c); continue
        try: o=one(c)
        except Exception as e: print('못 만듦',c,type(e).__name__,e); continue
        if not o['d'] or '분기' not in o['d'][0][0]: print('넘김, 분기보고서 없음',c); continue
        o['q']=LLM.get(c,[])+o['q']
        for b in bad(o): drop.append((c,)+b)
        sure_late(c,o)
        o=json.loads(samenum.flat(json.dumps(o,ensure_ascii=False)))   # 12%에서 12%로 바뀌었다는 말
        s=f'(window.PROASK=window.PROASK||{{}})["{c}"]={json.dumps(o,ensure_ascii=False,separators=(",",":"))};'
        open(f'{OUT}/{c}.js','w',encoding='utf8').write(s); ok.append(c); n+=1; k+=len(o['q']); z+=len(s.encode())
    if not sys.argv[1:] and not os.environ.get('ASKOUT'): open(H+'/../../src/askidx.js','w').write('// tools/askev/build.py 가 만든다. 분기보고서까지 읽은 회사\nexport const ASKED = new Set((\''+' '.join(ok)+'\').split(\' \'));\n')
    print(f'{n}곳, 질문 {k}개, {z/1024:.0f}KB, 버린 질문 {drop}')
