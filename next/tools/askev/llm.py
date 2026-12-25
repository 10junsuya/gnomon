"""언어 모델이 쓴 질문을 앱에 넣기 전 거르는 곳. 모델은 숫자를 못 쓰고 자리표({e3.v})만 쓴다(5조 /tmp/ai30/e/llm 의 꼴).
python3 llm.py 장부.json 답.jsonl [나올곳]   장부: {열쇠:{code,name,slots,user}}, 답 한 줄: {key, out:{questions:[{q,ev,names,why}]}}
거른 까닭을 세어 보여 주고, 하나도 못 넘은 회사는 규칙 질문이 그대로 나간다."""
import json,re,sys,os,collections
SL=re.compile(r'\{(e\d+)\.(\w+)\}'); UP='늘|올랐|오른|커졌|높아|증가|상승|뛰'; DN='줄|내렸|내린|작아졌|낮아|감소|하락|떨어'
BAN=re.compile('주가|목표가|저평가|고평가|매수|매도|사야|팔아야|추천'); SURE=re.compile(r'(때문입니다|덕분입니다|탓입니다|영향입니다)'); OKNUM=re.compile(r'1년 전|1분기|2분기|3분기|4분기|한 번|1~9월|두 번')
def bat(s):
    c=ord(s[-1]); return (c-0xac00)%28 if 0xac00<=c<=0xd7a3 else 0 if s[-1] in '%2459' else 1 if s[-1] in '01368' else 8 if s[-1] in '7' else 0
def fill(q,V):
    """자리표를 숫자로 바꾸고 뒤의 조사를 받침에 맞춘다"""
    def f(m):
        v=V[m[1]][m[2]]; j=m[3] or ''; b=bat('트' if v.endswith('%') else '포' if v.endswith('%p') else v)
        P={'으로':('으로','로'),'로':('으로','로'),'이':('이','가'),'가':('이','가'),'은':('은','는'),'는':('은','는'),'을':('을','를'),'를':('을','를'),'과':('과','와'),'와':('과','와')}
        return v+((P[j][0] if b and not (b==8 and j in('으로','로')) else P[j][1]) if j else '')
    return re.sub(r'\{(e\d+)\.(\w+)\}(으로|로|이|가|은|는|을|를|과|와)?(?![가-힣])',f,re.sub(r'\{(e\d+)\.(\w+)\}(?=(?!으로|로|이|가|은|는|을|를|과|와)[가-힣])',lambda m:V[m[1]][m[2]],q))
core=lambda t:re.split(r' \((?:늘어남|줄어듦|손실에서|이익에서|올랐|내렸)|, 상대|, 지역',t.split(' | ')[2])[0].strip()
def bind(q,T):
    """숫자 앞에 적힌 이름이 그 숫자의 이름인가. 부채비율이라 적고 매출 숫자를 붙이는 것을 막는다"""
    L={e:core(t) for e,t in T.items()}
    for s in re.split(r'(?<=[.?]) ',q):
        seen=set()
        for m in SL.finditer(s):
            e=m[1]; pre=SL.sub(' ',s[:m.start()]) if e not in seen else ''
            if e in seen: continue
            cut=max([0]+[z.end() for z in SL.finditer(s) if z.end()<=m.start() and z[1]!=e]); win=s[cut:m.start()]; seen.add(e)
            hit=sorted(((win.rfind(l)+len(l),len(l),k) for k,l in L.items() if len(l)>1 and l in win),reverse=True); top=[k for a,b,k in hit if (a,b)==hit[0][:2]] if hit else []
            if top:
                if e not in top and L[e]!=L[top[0]] and not (L[e] and L[e] in win): return '이름과 숫자가 어긋남'
                if e not in top and L[top[0]]!=L[e] and len(L[top[0]])>len(L[e]) and L[e] in L[top[0]] and win.count(L[e])==win.count(L[top[0]]): return '이름과 숫자가 어긋남'
            elif not any(len(z)>1 and z in pre for z in re.split(r'[\s,()·/]+',L[e])): return '무엇의 숫자인지 안 적음'
    return ''
def why_not(z,V,T,name):
    """넘으면 빈 글, 못 넘으면 까닭. V: 자리표 값, T: 증거 번호 → 증거 줄"""
    q=z.get('q') if isinstance(z,dict) else None
    if not isinstance(q,str) or not 15<=len(q)<=300: return '길이'
    S=SL.findall(q); rest=SL.sub(' ',q); txt=' '.join(T.values())
    if re.search(r'[{}]',rest): return '자리표 꼴'
    if any(e not in V or s not in V[e] for e,s in S): return '없는 자리표'
    if any(e not in T for e in z.get('ev',[])): return '없는 증거'
    if BAN.search(q): return '투자 말'
    if SURE.search(q): return '까닭 단정'
    if not q.rstrip().endswith('?'): return '물음 아님'
    r=OKNUM.sub(' ',rest); r=re.sub(r'[A-Za-z][A-Za-z0-9.&-]*|\d+[A-Za-z][A-Za-z0-9]*|\d+[가-힣]{2,}',lambda m:' ' if m[0].lower() in txt.lower() else m[0],r)
    if re.search(r'\d|[일이삼사오육칠팔구]십|조 원|억 원',r): return '숫자를 직접 씀'
    if re.search('[A-Za-z]{2,}',r) and any(w not in('ESS','AI') for w in re.findall('[A-Za-z]{2,}',r)): return '증거에 없는 이름'
    sq=lambda s:re.sub(r'[\s().,·㈜-]','',s).lower()
    if any(sq(n) and sq(n) not in sq(txt) for n in z.get('names',[])): return '증거에 없는 이름'
    if name and name in q: return '회사 이름'
    if not S and not z.get('names'): return '아무 회사나 되는 질문'
    w=bind(q,T)
    if w: return w
    for m in re.finditer(r'\{(e\d+)\.p\}[^{}.?]{0,12}\{\1\.v\}([^{}.?]{0,14})',q):
        w='늘어남' if '늘어남' in T[m[1]] or '이익으로' in T[m[1]] else '줄어듦' if '줄어듦' in T[m[1]] or '손실로' in T[m[1]] else ''
        if w=='늘어남' and re.search(DN,m[2]) or w=='줄어듦' and re.search(UP,m[2]): return '방향이 거꾸로'
    return ''
def take(j,out):
    """회사 하나: 넘은 질문과 못 넘은 까닭"""
    T={m[1]:m[0] for m in re.finditer(r'^(e\d+) \|.*$',j['user'],re.M)}; V=j['slots']; R=[]; bad=[]; used=[]
    for z in (out or {}).get('questions',[]) if isinstance(out,dict) else []:
        w=why_not(z,V,T,j.get('name'))
        k=frozenset(e for e,_ in SL.findall(z['q'])) if not w else None
        if not w and k and any(len(k&u)/len(k|u)>.5 for u in used): w='같은 일을 또 물음'
        if w: bad.append(w); continue
        used.append(k); lab=lambda e:[p.strip() for p in T[e].split(' | ')]; ev=[]
        for e in dict.fromkeys([e for e,_ in SL.findall(z['q'])]+z.get('ev',[])):
            v=V.get(e,{}); ev.append([re.sub(r' \((늘어남|줄어듦)\)','',lab(e)[2])[:40],v.get('v') or v.get('d') or '',v.get('p') or ''])
        R.append(dict(id=f'l:{len(R)}',sec='floor',g='모델',who='',w=round(5-len(R)*.35,2),q=fill(z['q'],V),ev=[x for x in ev if x[1]][:4],cand=[[y['c'],'',[lab(e)[2] for e in y.get('pro',[]) if e in T],[lab(e)[2] for e in y.get('con',[]) if e in T]] for y in z.get('why',[])[:2] if not SL.search(y.get('c','')) and not re.search(r'\d',y.get('c',''))],n=[],src=[]))
    return R,bad
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); C=collections.Counter(); n=k=empty=0; O={}
    for l in open(sys.argv[2]):
        try: o=json.loads(l)
        except ValueError: C['깨진 줄']+=1; continue
        j=J.get(o.get('key')); 
        if not j: continue
        x=o.get('out')
        if isinstance(x,str):
            try: x=json.loads(x)
            except ValueError: C['깨진 답']+=1; x=None
        R,b=take(j,x); C.update(b); n+=len(R)+len(b); k+=len(R); empty+=not R
        if o['key'].startswith('회사:'): O[j['code']]=R
    print(f'질문 {n}개 가운데 {k}개 넘음, 하나도 못 넘은 묶음 {empty}. 못 넘은 까닭',dict(C.most_common()))
    if len(sys.argv)>3: json.dump(O,open(sys.argv[3],'w'),ensure_ascii=False)
