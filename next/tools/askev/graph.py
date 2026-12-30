"""증거 그래프: 회사 하나의 원문과 우리 자료 → 증거 마디 목록. 언어 모델 없음.
마디: {id,kind,s(주어),v(지금),p(앞),u(단위),src(문서,줄),raw(원문 줄)}"""
import sys
from kr import *
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1,H+'/..')
import promake, segtab
MISS=[]   # 부문 표인데 이름과 칸의 짝을 확인하지 못해 읽지 않은 줄 (시험용)
_s=open(H+'/../../public/prokr.js',encoding='utf8').read(); PK=json.loads(_s[_s.index('{'):_s.rindex('}')+1]); COL=PK['cols']; Q=PK['Q']
DEAL=json.load(gzip.open(H+'/../deal.json.gz')); NOW=json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../../src/live.json'))['asof']
RQ={c:z.get('q3',{}) for c,z in json.load(open(H+'/../prior-year.json')).items()}   # 이번 보고서 손익계산서의 [석 달, 1~9월, 1년 전 석 달, 1년 전 1~9월]
def fin(c,q):
    z=PK['co'].get(c,['']*6+[0,None]); r=z[7] or []; i=Q.index(q)-(z[6] or 0)
    return dict(zip(COL,r[i])) if 0<=i<len(r) and r[i] else {}
def ago(c,q):
    """견줄 1년 전 줄. 회사가 다시 적은 값이 있으면 그것(src/prowas.js 와 같은 규칙)"""
    p=back(q,4); y=fin(c,p); w=(PK.get('was') or {}).get(c)
    if not w: return y
    if w['q']==p:
        a={k:v for k,v in zip(COL,w['v']) if v is not None}; far=lambda k:a.get(k) is not None and y.get(k) and abs(a[k]/y[k]-1)>.05
        z={**y,**a}
        if far('rev') or far('cogs'): z['inv']=z['ar']=None
        return z
    return {} if w.get('say') and w['cut']<q and p<=w['cut'] else y
def back(q,n): k=int(q[:4])*4+int(q[5])-1-n; return f'{k//4}Q{k%4+1}'
def clean(n):
    n=re.sub(r' ?\(\*?주 ?[\d, ~]*\)|\(\*+\d*\)|㈜|\(주\)|,? ?주식회사|, ?(판관비|영업|투자|재무|금융수익|금융비용)$|\((금융수익|금융원가|금융비용)\)$','',n); n=re.sub(' ','',n) if re.fullmatch(r'([가-힣] )+[가-힣]',n) else n
    n=re.sub(r'(?<=[) ]) ?주 ?\d*\)$','',n)  # 괄호 없이 붙은 각주 '스킨케어사업장(대전) 주)'
    return re.sub(r'\s+',' ',n).strip(' -·,.▶/')
GEN=re.compile(r'합 ?계|총계|소계|순액|^계$|조정|제거|전체|부문의|합산|총 ?부문|계속영업|중단영업 포함|^판매비|^영업비용|^일반영업|^기타(영업외?|판매비와관리)?(비용|수익|비)$|^기타(비용|수익|이익|손실|손익)$|^금융(비용|수익|원가|손익)|금융순손익|순금융|^투자(비용|수익)|^재무(비용|수익)|^영업외|^종업원 ?급여|일반관리비$|공시금액|^총|파생상품평가(이익|손실)\(')
PAT={'sga':'판매비와|관리비|영업비용|일반영업','oth':'기타수익|기타이익|기타영업|기타영업외|영업외|기타비용|투자수익','fin':'금융수익|금융손익|재무수익|순금융|금융비용'}
def per(ls,i):
    A={};k=None
    for j,l in enumerate(ls):
        m=PER.match(l.strip())
        if m: k='c' if m[1].startswith('당') else 'p'
        if k: A.setdefault(k,[]).append((i+1+j+1,l))
    return A
RV=re.compile(r'^(총부문수익|외부매출액|순매출액|매출액|영업수익|수익|매출|총 ?매출액|부문수익|총 부문수익|수익\(매출액\)|외부고객으로부터의 (수익|매출액))$'); OP=re.compile(r'^(보고부문)?(계속영업|부문)?(영업)?(이익|손익)(\(손실\))?$')
def whole(c,q='2026Q3'):
    """회사 전체 매출 {c: 올해, p: 작년: [석 달, 1~9월]}. 합계 칸이 없는 부문 표는 이것과 맞을 때만 읽는다"""
    o={}
    for k,d in (('c',0),('p',4)):
        v=[fin(c,back(q,d+i)).get('rev') for i in range(3)]; o[k]=[v[0]]+([sum(v)] if None not in v else [])
        if d: o[k].append(ago(c,q).get('rev'))
    r=(RQ.get(c) or {}).get('rev') or []   # 이번 보고서의 표에 적힌 값: 앞 분기나 지난해를 다시 적은 회사
    if q=='2026Q3' and len(r)>3 and None not in r[:4] and o['c'][0] and abs(r[0]/o['c'][0]-1)<.01: o['c']=[o['c'][0],r[1]]; o['p']=[r[2],r[3]]
    m=((PK.get('fy') or {}).get(c) or {}).get('m'); o['t']=None if not m else '지난해 10월~올해 9월' if m==9 else f'{m%12+1}월~9월' if m<9 else f'지난해 {m%12+1}월~올해 9월'   # 12월 결산이 아닌 회사의 누적 기간
    return o
def segs(L,add,T=None):
    for i,t,ls in sec(L,'영업부문|부문 ?정보|부문별|^\\d+\\. 부문'):
        A=per(ls,i); R={}; CAND={}; good=None; OFF=set(); z0=False
        for q,l in enumerate(ls):
            if '|' not in l and len(l)<60 and not PER.match(l.strip()): z0=bool(re.search('지역|고객|제품과 용역|제품 및 용역|외부 ?고객',l))
            if z0: OFF.add(i+1+q+1)
        for k,b in A.items():
            three=False;u=1e-8;H=[];off=False;bad=None;only=False
            for ln,l in b:
                u=unit(l) or u; c=[z.strip() for z in l.split('|')]
                if PER.match(l.strip()): three=only=False; H=[] # 표가 바뀌면 앞 표의 머리를 쓰지 않는다
                if len(c)==1 and not unit(l): H=[]
                if len(c)==1: off=bool(re.search('지역|고객|제품과 용역|제품 및 용역|외부 ?고객',l)) if len(l)<60 else off
                if c[0]=='' and len(c)==2 and re.search('영업부문|조정사항|내부 ?매출',c[1]) and not any('영업부문' in z for h in H for z in h): only='영업부문' not in c[1]
                if off or ln in OFF or only: continue   # 조정만 따로 적은 표는 부문 값이 아니다
                if '3개월' in l: three=True; continue
                nums=[num(z) for z in c[1:]]
                if c[0]=='' and len(c)>2:
                    h=[clean(z) for z in c[1:]]; b=next((q for q,z in enumerate(h) if z),0); H.append(h[b:] if b else h) # 이름 칸이 두 칸이면 머리의 앞 빈칸도 이름 칸이다
                lab=clean(c[0]); typ='rev' if RV.match(lab) else 'op' if OP.match(lab) else 'nii' if re.match('순이자(손익|이익)',lab) else 'fee' if re.match('순수수료',lab) else 'prov' if re.match('신용손실충당금전입|대손',lab) else 'etc' if re.match('기타영업손익',lab) else None
                if not typ or sum(x is not None for x in nums)<2: continue
                w,l2=segtab.cells(H,c,num); st=1
                if l2!=c[0]: # 이름 칸이 둘이면 뒤의 것이 이 줄의 이름 ('수익 | 부문간 수익')
                    l2=clean(l2); typ='rev' if RV.match(l2) else 'op' if OP.match(l2) else None
                    if not typ: continue
                if three and len(w)%2==0: st=2; w=w[::2]
                r=segtab.read(H,w)
                if not r: MISS.append((ln,typ,lab)); continue   # 이름과 칸의 짝을 확인하지 못한 표는 읽지 않는다
                S,adj,tot,s_=r
                hit=typ!='rev' or any(x and abs((s_*u+adj*u if tot is None else tot*u)/x-1)<=.01 for x in (T or {}).get(k,[]))
                if typ=='rev':
                    if tot and tot-s_>abs(tot)*.3 and not any(re.match('기타',z) for h in H for z in h): bad=list(H)   # 이름을 붙이지 못한 칸이 합계의 30%를 넘게 더 있으면 부문을 다 읽은 것이 아니다
                    elif tot and bad==H: bad=None
                if bad is not None and bad==H: MISS.append((ln,typ,lab)); continue
                if typ=='rev' and hit: good=list(H)   # 올해 표가 맞으면 머리글이 같은 1년 전 표도 읽는다
                if tot is None:   # 합계 칸이 없다: 매출 줄이 회사 전체 매출과 맞아야 그 표를 읽는다
                    if good!=H: MISS.append((ln,typ,lab)); continue
                lab=clean(segtab.cells(H,c,num)[1])
                if typ!='rev' and any(y[0]==typ and k in R[y] for y in R): continue
                got={}
                for name,v,ix in S:
                    if GEN.search(name) or len(name)<2 and name!='열' or (re.fullmatch('제조|제품|상품|제품 ?제조|용역',name) and typ=='op') or re.search('거래처|고객|회사$|^[A-Z]사|본부$|본사|^외국$|^중단영업',name): continue
                    if v is not None and name not in got: got[name]=(v*u,ln,l.strip()[:240],'3분기' if st==2 else (T or {}).get('t') or '1~9월',s_*u,adj*u,None if tot is None else tot*u)
                if typ=='rev':   # 한 표에 총매출과 외부매출 줄이 다 있다. 줄마다 모아 두고, 올해와 1년 전을 같은 이름의 줄에서 고른다
                    z=CAND.setdefault(lab,{})
                    if got and (k not in z or hit and not z[k][0]): z[k]=(hit,got,sum(len(y) for y in CAND.values()))
                    continue
                for name,v in got.items(): R.setdefault((typ,name),{}).setdefault(k,v)
        # 부문 매출은 올해와 1년 전이 같은 자여야 한다: 두 때에 다 있는 줄 가운데 회사 전체 매출과 맞는 것, 없으면 먼저 나온 것. 올해는 총부문수익, 1년 전은 외부고객 줄을 읽던 것(LG화학)을 막는다
        both=[z for z in CAND.values() if 'c' in z and 'p' in z]
        if both: z=max(both,key=lambda z:(z['c'][0]+z['p'][0],z['c'][0],-z['c'][2]))
        else:
            z={k:max((y[k] for y in CAND.values() if k in y),key=lambda q:(q[0],-q[2]),default=None) for k in 'cp'}
            if not (z['c'] and z['p'] and z['c'][0] and z['p'][0]): z={}   # 줄 이름이 다르면 둘 다 회사 전체 매출과 맞을 때만
        if z and T:   # 1년 전 표가 다른 기간(한 해, 동원개발)이거나 그만둔 사업이 든 표(크리스에프앤씨)면 부문 매출과 이익 모두 견주지 않는다
            t_=lambda q:next(((v[4],v[3]) for v in q.values()),(None,'')); (a,pa),(b,_)=t_(z['c'][1]),t_(z['p'][1]); j=0 if pa=='3분기' else 1; x,y=[(T.get(k) or [None]) for k in 'cp']; x,y=[v[j] if len(v)>j else None for v in (x,y)]
            if a and b and x and y and x>0 and y>0 and abs((b/y)/(a/x)-1)>(.05 if abs(a/x-1)<.02 else .25): R={}; z={}; MISS.append((0,'rev','1년 전 표의 기준이 다름'))
        if z and re.fullmatch('중국|미국|베트남|일본|한국|국내|해외|유럽|인도','|'.join(z['c'][1])): z={}   # 본사를 뺀 나라 하나만 남은 표 (엘앤에프)
        for k in z:
            for name,v in z[k][1].items(): R.setdefault(('rev',name),{})[k]=v
        for (typ,name),z in R.items():
            if 'c' in z and 'p' in z and z['c'][0]!=0 and max(abs(z['c'][0]),abs(z['p'][0]))>1: add('seg_'+typ,name,z['c'][0],z['p'][0],'억',z['c'][1],z['c'][2],per=z['c'][3],was=(z['p'][1],z['p'][2]),chk=z['c'][4:7])
        if R: return
def load2(c):
    L=read(c).split('\n'); st=[i for i,l in enumerate(L) if l.startswith('=== ')]
    if len(st)>1: return L[st[1]:st[2] if len(st)>2 else len(L)]
    y=year(c); return y[0].split('\n') if y else []
NOTMK=re.compile(r'운송|물류|화랑|갤러리|파운드리서울|호텔|골프|학원|병원|전시|지붕|임대|선박운항|여객')
def bag(t):
    """이름을 낱말 묶음으로. '면류 > 원주공장'과 '원주공장(면류)'은 같은 줄이에요"""
    w=re.split(r'[\s,()\[\]/·ㆍ&-]+|(?<=장)(?=[가-힣])',' '.join(clean(x) for x in t)); return frozenset(x for x in (re.sub(r'공장$|사업장$|사업소$|사업부문$|사업부$|부문$|사업$|생산본부$|[㈜*]|주식회사|주\d$|등$|외$','',z).lower() for z in w) if x)
def rates(L):
    """가동률 표를 promake(사업보고서와 같은 읽기)로 읽어요. 가동률 칸이거나 '가동률' 줄인 값만. → {낱말 묶음: (이름 칸들, 가동률, 줄 번호, 원문, 만들 수 있는 양, 합계인가)}"""
    O={}; gone=set()
    for i,t,ls in sec(L,'원재료 및 생산|생산설비|생산 ?설비',False)[:1]:
        Z,_=promake.read('\n'.join(ls)); capa={}
        for z in Z:
            if z['m'] in('cap','hp') and z['v'] and z['v'][0]: capa.setdefault((bag(z['t']),z['m']),z['v'][0])
        for z in Z:
            if z['m']!='rate' or not z['v'] or not z['v'][0]: continue
            k=bag(z['t']); t=' '.join(z['t'])
            if NOTMK.search(t) or re.search('^기 ?타',t): continue
            if k in O or k in gone:
                if k in O and abs(O[k][1]-z['v'][0])>.05: O.pop(k); gone.add(k) # 이름이 같은데 값이 다르면 어느 쪽인지 몰라요
                continue
            O[k]=(z['t'],z['v'][0],i+2+z['l'],ls[z['l']].strip()[:200],(capa.get((k,'cap')),capa.get((k,'hp'))),z['sum'])
    if len(O)>1: O={k:v for k,v in O.items() if k and not v[5]}
    return O
UNITW=re.compile(r'[\d,.]*\s*(?:천|백만|억|만|십억|백)?\s*(?:개|대|톤|매|장|본|갑|병|포|정|캡슐|미터|시트|박스|배치|시간|척|원|㎡|㎥|ton|Ton|TON|MT|M/T|kg|KG|EA|ea|SET|Set|set|PCS|pcs|Box|box|BOX|m|km|KM|L|kL|KL|T|C|V|M|MW|MWh|GWh|Kpcs|K)(?: 기준)?')
def rname(k,O):
    """화면에 쓸 이름. 길면 다른 줄과 갈라 주는 가장 짧은 칸. 못 줄이면 버려요 (잘린 이름은 안 써요)"""
    t=[re.sub(r'\((?:단위 ?:? ?)?[^()가-힣]{0,8}\)|\((?:천|백만|억)?(?:개|대|톤|매|장|㎡|대수|시간)\)|\(단위[^)]*\)','',clean(re.sub(r'\(?주 ?\d+\)|\*+\)?$','',x))).strip() for x in O[k][0] if x]; t=[re.sub(r'[\s(*]+$','',x) for x in t if x and not UNITW.fullmatch(x)]
    if not t and any(O[k][0]): return ''
    if not t: return '공장'
    t=[re.sub(r'\s+',' ',x) for x in t]
    full=' '.join(dict.fromkeys(t))
    if len(full)<=24: return full
    for x in sorted(t[::-1],key=len):
        if 2<=len(x)<=24 and sum(x in [clean(q) for q in v[0]] for v in O.values())==1 and not re.fullmatch(r'(제조|생산|제품|상품|기타|원재료|수입|국내|해외|공장)',x): return x
    return ''
def gate(E,f,y,c,LQ):
    """두 자료 맞춤: 주석에서 읽은 값이 따로 받은 재무 숫자와 어긋나면 그 종류를 통째로 버린다"""
    cut=[]; q9=[fin(c,back(LQ,i)) for i in range(3)]; s9=lambda k:sum(x[k] for x in q9) if all(x.get(k) is not None for x in q9) else None
    inv=[e for e in E if e['kind']=='inv']
    if inv:
        T=[e for e in inv if e['tot'] and f.get('inv') and abs(e['v']/f['inv']-1)<.03]
        if not T: cut.append('재고'); E=[e for e in E if e['kind']!='inv']
        else:
            for e in inv: e['tot']=e is T[0]
            E=[e for e in E if e['kind']!='inv' or e is T[0] or not re.search('합계|재고자산$',e['s']) and e['v']<=T[0]['v']*1.01]
    sg=f.get('sga')
    if sg:
        bad=[e for e in E if e['kind']=='sga' and e['v']>sg*1.02]
        if bad or sum(e['v'] for e in E if e['kind']=='sga')<sg*.3: 
            if any(e['kind']=='sga' for e in E): cut.append('판관비')
            E=[e for e in E if e['kind']!='sga']
    for k,r in(('seg_rev','rev'),('seg_op','op')):
        X=[e for e in E if e['kind']==k]
        if X:
            t=(f.get(r) if X[0]['per']=='3분기' else s9(r)); S=sum(e['v'] for e in X)
            if t is None or not t: continue
            lim=.35 if k=='seg_rev' else .6
            if k=='seg_rev' and max(e['v'] for e in X)>t*1.02: cut.append(k); E=[e for e in E if e['kind'] not in('seg_rev','seg_op')]; continue
            if abs(S-t)>abs(t)*lim+(50 if k=='seg_op' else 0): cut.append(k); E=[e for e in E if e['kind']!=k]
    return E,cut
def graph(c,LQ='2026Q3'):
    L,h=load(c); f=fin(c,LQ);y=ago(c,LQ); E=[];doc=h[0].split('|')[0].strip('= ') if h else ''
    def add(kind,s_,v,p,u,ln,raw,**k): E.append(dict(id=f'e{len(E)}',kind=kind,s=s_,v=v,p=p,u=u,src=f'{doc} {ln}줄',raw=raw,**k))
    seen=set()
    for k,p in PAT.items():
        for i,t,ls in sec(L,p):
            if k=='sga' and re.search('기타영업|영업외',t) : continue
            if k=='oth' and re.search('판매비|성격',t): continue
            cur={};pre={}
            for r in rows(ls,i):
                if not r['three']: continue
                d=cur if r['per'].startswith('당') else pre if r['per'].startswith('전') else None
                if d is not None:
                    pa=clean(r['par']); sd='비용' if re.search('비용|원가|손실',pa) else '수익' if re.search('수익|이익',pa) else ''
                    d.setdefault((clean(r['lab']),sd),r)
            for (n,sd),a in cur.items():
                if (n,sd) in pre and not GEN.search(n) and (n,sd,a['v'][0],pre[(n,sd)]['v'][0]) not in seen: # 금융손익과 기타손익에 같은 이름(외화환산이익)이 따로 있다. 값까지 같을 때만 같은 줄
                    if re.search('^금융부채|^리스부채$|차입금 이자|^현금및현금성|^기타금융|상각후원가 측정|^대여금',n): continue
                    seen.add((n,sd,a['v'][0],pre[(n,sd)]['v'][0])); add(k,n,a['v'][0],pre[(n,sd)]['v'][0],'억',a['ln'],a['raw'],par=clean(a['par']),t=t,sd=sd,was=(pre[(n,sd)]['ln'],pre[(n,sd)]['raw']))
    segs(L,add,whole(c,LQ))
    for i,t,ls in sec(L,'주요 제품|주요 서비스|제품 및 서비스',False)[:1]:
        C=[]; rev=None; day=re.compile(r'(?:(?:19|20)\d\d ?[.\-년] ?\d{1,2}(?: ?[.\-월] ?\d{0,2})?일?\.?[ ,/~]*)+$')   # rev: 해가 오래된 것부터 적힌 표(2024, 2025, 2026 3분기)
        for j,l in enumerate(ls):
            if '|' not in l: rev=None
            elif rev is None:
                g=[[int(x[1]) for x in (re.search(q,w) for w in l.split('|')) if x] for q in (r'(20\d\d) ?년',r'제 ?(\d{1,3})\)? ?(?:\([당전]+\) ?)?기')]; g=next((v for v in g if len(set(v))>=2),None)
                if g: rev=g[-1]>g[0]
            z=[x.strip() for x in l.split('|')]; m2=[re.match(r'^([\d,]+) ?\(([\d.]+)%\)$',x) for x in z]
            if sum(bool(m) for m in m2)>=2:
                C.append(([x for x,m in zip(z,m2) if x and not m],[float(m[2]) for m in m2 if m][::-1 if rev else 1],i+1+j+1,l)); continue
            v=[num(x) for x in z if num(x) is not None and x]; nm=[x for x in z if x and num(x) is None]
            if len(v)>=4 and 0<=v[1]<=100 and 0<=v[3]<=100 and v[0]>v[1] and nm: C.append((nm,[v[-1],v[-3]] if rev and len(v)%2==0 and 0<=v[-1]<=100 and 0<=v[-3]<=100 else [v[1],v[3]],i+1+j+1,l))
        C=[x for x in C if not GEN.search(clean(x[0][0]))]
        if not 85<=sum(x[1][0] for x in C)<=112: C=[] # 비중을 더해 100이 안 되면 부문 안 비율이거나 잘못 읽은 표
        C=[([w for w in x[0] if not day.match(w)] or x[0],*x[1:]) for x in C]; nn=[clean(x[0][-1]) for x in C]
        if C:
            mn=min(len(x[0]) for x in C)
            for nm,v,ln,l in C:
                n=clean(re.split('[:]',nm[len(nm)-mn])[0]); n=re.sub(' ?등$','',n)
                if len(n)>1 and not day.match(n) and not re.search('^((?:제품|상품) ?(?:및|,|/) ?(?:제품|상품)|제품|상품|용역|서비스|기타|제조|제품 ?제조|매출|매출액|수출|내수)$|손익|이익|비용',n): add('mix',n[:30],v[0],v[1],'%',ln,l.strip()[:240])
    for i,t,ls in sec(L,'재고자산')[:1]:
        A=per(ls,i); T={}
        for k,b in A.items():
            u=1e-8
            for ln,l in b:
                u=unit(l) or u; z=[x.strip() for x in l.split('|')]; v=[num(x) for x in z]; nn=[x for x in v if x is not None]
                lab=[x for x,w in zip(z,v) if x and w is None]
                if len(nn)>=3 and lab: T.setdefault(clean(re.sub('^(유동|총 유동|총)','',lab[-1]).strip()),{}).setdefault(k,(nn[0]*u,nn[1]*u,nn[2]*u,ln,l.strip()[:200]))
        for n,z in T.items():
            if 'c' in z and 'p' in z: add('inv',n,z['c'][2],z['p'][2],'억',z['c'][3],z['c'][4],was=(z['p'][3],z['p'][4]),res=(z['c'][1],z['p'][1]),gross=(z['c'][0],z['p'][0]),tot=bool(re.search('합계|재고자산',n)))
    L2=load2(c)
    for j,l in enumerate(L[:1500]):
        for m in re.finditer(r'([가-힣A-Za-z()/ ]{2,24}?)[의은는]* ?평균 ?판매 ?(?:가격|단가)[^|]{0,40}?대비 ?약? ?([\d.]+) ?% ?[^.|]{0,8}(상승|하락|증가|감소)',l):
            if re.search(r'20\d\d년은 20\d\d년',m[0]) : continue
            n=clean(re.sub('^.*(및|그리고|한편|변동추이|분기) ','',m[1])); v=float(m[2])*(1 if m[3] in('상승','증가') else -1)
            if n and re.search('연간 ?평균|연평균|전년|동기|동분기|직전|전 ?분기|지난해',m[0]) and not any(e['kind']=='asp' and e['s']==n for e in E): add('asp',n,v,0,'%',j+1,l[max(0,m.start()):m.end()+10][:200],b='지난해 연간 평균보다' if re.search('연간 ?평균|연평균|전년 ?평균',m[0]) else '1년 전 같은 때보다' if re.search('동기|동분기',m[0]) else '앞 분기보다' if re.search('직전|전 ?분기',m[0]) else '지난해보다' if re.search('전년|지난해',m[0]) else '')
    R1,R2=rates(L),rates(L2)
    for k,(t,v,ln,raw,ca,_) in R1.items():
        n=rname(k,R1); b=R2.get(k)
        if not n or not 3<v<=150: continue
        if b and re.findall(r'\d[\d,.]*',raw)==re.findall(r'\d[\d,.]*',b[3]): continue # 지난해 사업보고서의 줄을 그대로 옮겨 적은 표: 새 값이 아니에요
        same=b and 3<b[1]<=150
        if same: # 만들 수 있는 양을 다시 잡았으면 두 가동률은 바탕이 달라 견줄 수 없어요 (아홉 달과 열두 달)
            for a,z in zip(ca,b[4]):
                if a and z and not .55<=a/z<=1.45: same=False
        if same: add('rate',n,v,b[1],'%',ln,raw,was=(b[2],b[3],1))
        else: add('rate',n,v,None,'%',ln,raw)
    for i,t,ls in sec(L,'사업결합|합병')[:1]:
        if re.search('동일지배',t): continue
        nm=[];date='';D={};u=1e-8;ln0=i;blk=[]
        for j,l in enumerate(ls):
            blk.append((i+1+j+1,l))
        for ln,l in blk:
            u=unit(l) or u; z=[x.strip() for x in l.split('|')]
            if z[0].startswith('피취득자에 대한 명칭') and not nm: nm=[clean(x) for x in z[1:] if x]; ln0=ln
            q=re.search(r'(20\d\d)년 ?(\d+)월 ?\d*일?(?:에|자로|을 취득일로)? ?(?:주식회사 |㈜|\(주\))?([A-Z][A-Za-z.,& ]{3,40}?|[가-힣A-Za-z]{2,20})(?:의 (?:지분|주식)[^.]{0,20})?(?:을|를) ?(?:취득|인수)하',l)
            if q and not nm: nm=[clean(q[3])]; ln0=ln; date=f'{q[1]}-{int(q[2]):02d}'
            if re.match('기준일자|취득일$|합병기일|취득일자|취득일 ',z[0]) and len(z)>1 and re.match(r'20\d\d',z[1]): date=date or z[1]
            v=[num(x) for x in z]; w=[x for x in v if x is not None]
            if not w: continue
            if len(w)>2 and abs(w[-1]-sum(w[:-1]))<=1: w=w[-1:] # 마지막 칸이 합계인 표
            sm=sum(w)*u; key=z[0]+' '+(z[1] if len(z)>1 and v[1] is None else '')
            for a,r in(('inv','재고자산'),('ar','매출채권'),('pay','이전대가'),('gw','영업권')):
                if re.search(r,key) and a not in D and sm: D[a]=(sm,ln,l.strip()[:200])
        yr=re.search(r'(20\d\d)[-.년 ]+(\d+)',date)
        if nm and yr and f'{yr[1]}{int(yr[2]):02d}'>='202510': add('acq',nm[0],D.get('pay',(None,))[0],None,'억',ln0,' / '.join(nm)+' '+date,date=yr and f'{yr[1]}{int(yr[2]):02d}' or '',D=D,all=nm,self=any('100%를 보유' in l or '흡수합병' in l for _,l in blk),biz=promake.prochk.bizbuy(nm[0],[l for _,l in blk],0,len(nm)==1))
    for i,t,ls in sec(L,'보고기간 ?후')[:1]:
        for j,l in enumerate(ls):
            for z in l.split('|'):
                if re.search(r'\d{4}년 ?\d+월',z) and len(z)>25: add('after',re.sub(r'\s+',' ',z.strip())[:200],None,None,'',i+1+j+1,z.strip()[:260])
    for i,t,ls in sec(L,'영업부문|부문 ?정보|부문별|매출|수익|고객'):
        k=[j for j,l in enumerate(ls) if l.strip().startswith('주요 고객에 대한 공시')]
        if not k: continue
        got={};p='';hd=[];u=1e-8
        for j,l in enumerate(ls[k[-1]:k[-1]+30]):
            m=PER.match(l.strip())
            if m: p=m[1][0]; hd=[]
            u=unit(l) or u; z=[x.strip() for x in l.split('|')]
            if z[0]=='' and len(z)>1 and not re.search('3개월|누적|단위',l) and any(z): hd=[clean(x) for x in z[1:]]
            if re.match('수익|매출',z[0]) and p:
                v=[num(x) for x in z[1:]]; st=2 if hd and len(v)>=2*len(hd) else 1
                for a,n in enumerate(hd):
                    if a*st+st-1<len(v) and v[a*st+st-1] is not None: got.setdefault(n,{}).setdefault(p,(v[a*st+st-1]*u,i+1+k[-1]+j+1,l.strip()[:200]))
        for n,z in got.items():
            if '당' in z and n and not GEN.search(n) and not re.search('부문|고객 합|본부|사업$|국가|지역|기타|^(한국|미국|중국|일본|유럽|국내|해외|미주|아시아|베트남|내수|수출)$',n) and n not in {e['s'] for e in E if e['kind'] in('seg_rev','mix')} and not any(e['kind']=='seg_rev' and abs((e['v'] or 0)-z['당'][0])<1 for e in E): add('cust',n,z['당'][0],z.get('전',(None,))[0],'억',z['당'][1],z['당'][2],per='1~9월',was=z['전'][1:3] if '전' in z else None)
        if got: break
    for i,t,ls in sec(L,'영업부문|부문 ?정보|부문별|매출|수익|고객'):
        k=[j for j,l in enumerate(ls) if re.match('지역(별 매출)?에 대한 공시|지역별 매출에 대한',l.strip())]
        if not k: continue
        R={}
        stop=next((q for q in range(k[0]+2,min(len(ls),k[0]+60)) if re.search('자산',ls[q][:40]) and not re.search('매출|수익',ls[q])),k[0]+60)   # 지역별 매출 다음에 오는 지역별 자산 표
        for r in rows(ls[k[0]:stop],i+k[0]):
            d='c' if r['per'].startswith('당') else 'p'; n=clean(r['lab'])
            if not GEN.search(n) and re.search('한국|국내|해외|미국|미주|북미|유럽|중국|아시아|일본|대한민국|중동|베트남|남미|중남미|브라질|아메리카',n) and len(n)<14: R.setdefault(n,{}).setdefault(d,r)
        for n,z in R.items():
            if 'c' in z and 'p' in z: add('geo',n,z['c']['v'][0],z['p']['v'][0],'억',z['c']['ln'],z['c']['raw'],per='3분기' if z['c']['three'] else '1~9월')
        if R: break
    for j,l in enumerate(L[:1500]):
        z=[x.strip() for x in l.split('|')]
        if len(z)>=3 and z[0] in('온라인','오프라인') and num(z[1]) is not None and num(z[2]) is not None and 0<num(z[1])<=100: add('chan',z[0],num(z[1]),num(z[2]),'%',j+1,l.strip()[:120])
    sub={}
    for i,t,ls in sec(L,'영업이익|수익|비용|기타|보조금'):
        for r in rows(ls,i):
            if re.search('정부보조금 ?수익|첨단제조|생산세액공제',r['lab']) and r['per'][:1] in '당전' and r['per']: sub.setdefault(r['per'][0],r)
        if len(sub)==2: break
    if len(sub)==2 and sub['당']['three']: add('sub',clean(sub['당']['lab']),sub['당']['v'][0],sub['전']['v'][0],'억',sub['당']['ln'],sub['당']['raw'],was=(sub['전']['ln'],sub['전']['raw']))
    for i,t,ls in sec(L,'위험'):
        for j,l in enumerate(ls):
            m=re.search(r'환율[^|]{0,40}?(10|5) ?%',l)
            if not m: continue
            u=next((unit(x) for x in ls[max(0,j-14):j+1][::-1] if unit(x)),1e-8); hd=[clean(x) for x in next((x for x in ls[max(0,j-6):j][::-1] if re.search('USD|달러|미국',x)),'').split('|')[1:]]
            r=next((x for x in ls[j:j+8] if re.search('하락|절상',x.split('|')[0]) and re.search('손익|이익',x.split('|')[0]) and any(num(z) for z in x.split('|')[1:])),None)
            if r and hd and re.search('USD|달러|미국',hd[0]) :
                v=[num(z) for z in r.split('|')[1:]]
                if v and v[0]: add('fx','달러',(abs(v[0])*(-1 if re.search('감소',r.split('|')[0]) or v[0]<0 else 1))*u,float(m[1]),'억',i+1+j+1,r.strip()[:200])
            break
        if any(e['kind']=='fx' for e in E): break
    raw=read(c).split('\n')
    st=[k for k,l in enumerate(raw) if re.search('계약금액 ?총액|계약총액',l)]
    if st:
        a=st[0]; doc2=[l for l in raw[:a] if l.startswith('=== ')][-1].split('|')[0].strip('= '); asof='20260930' if '분기' in doc2 else '20251231'
        u=next((unit(l) for l in raw[max(0,a-6):a+1][::-1] if unit(l)),1e-8); J=[]
        for k in range(a,min(a+120,len(raw))):
            l=raw[k]
            if l.startswith('## '): break
            m=re.search(r'계약명 ?: ?(.+?)(?= ?- ?계약|\||$)',l)
            if m: J.append(dict(n=clean(re.split(' ?계약상대',re.sub(r'\(주\d+\)','',m[1]))[0]),v=[x for x in (num(x) for x in l.split('|')) if x is not None],ln=k+1,raw=l[:300],t=l))
            elif J: J[-1]['t']+=' '+l
        for x in J:
            w=re.search(r'계약상대(?:방)? ?: ?(.+?)(?= ?- ?(?:계약|주요|체결)|\||$| ?계약기간|\(\d\)| 계약)',x['t']); d=re.search(r'(20\d\d)[-.](\d\d)[-.](\d\d) ?~ ?(20\d\d)[-.](\d\d)[-.](\d\d)',x['t'])
            if d and len(x['v'])>=3 and x['v'][0]>0 and 0<x['v'][2]<=x['v'][0]*1.3:
                s_=''.join(d.groups()[:3]);e_=''.join(d.groups()[3:]); dy=lambda q:int(q[:4])*365+int(q[4:6])*30.4+int(q[6:])
                am=[z['amt'] for z in DEAL.get(c,[]) if z.get('end')==e_ and z.get('amt')]
                if am and not any(.3<x['v'][0]*u*1e8/z<3.4 for z in am) or (not am and u>.5): continue # 단위를 잘못 읽은 줄
                el=(dy(asof)-dy(s_))/max(dy(e_)-dy(s_),1)
                E.append(dict(id=f'e{len(E)}',kind='prog',s=x['n'][:60],v=x['v'][2]*u,p=x['v'][0]*u,u='억',src=f'{doc2} {x["ln"]}줄',raw=raw[x['ln']-1].strip(),who=clean(w[1])[:40] if w else '',st=s_,e=e_,el=max(0,min(1,el)),asof=asof,fix=len(re.findall('정정',x['raw']))))
    for x in DEAL.get(c,[]):
        E.append(dict(id=f'e{len(E)}',kind='d_'+x['kind'],s=clean(x.get('name') or ''),v=(x.get('amt') or 0)/1e8,p=None,u='억',src=f"공시 {x['no']}",no=(x.get('hist') or [[0,x['no']]])[-1][1],sub=x.get('sub') or '',rel=x.get('rel') or '',raw=(x.get('why') or '')[:200],who=clean(x.get('who') or ''),d=x['date'],sign=x.get('sign') or '',first0=1 if x.get('first') and x.get('hist') and x['first']<x['hist'][0][0] else 0,e=x.get('end') or '',pct=x.get('pct'),lost=x.get('lost'),hist=x.get('hist') or [],where=x.get('where') or '',cut=x.get('cut'),full=int(not x.get('lost') and not x.get('gap') and not x.get('cont'))))
    for x in DEAL.get(c,[]):
        if x.get('cut') and x['cut'][2]:
            d_,no,am,why=(x['cut']+[''])[:4]; E.append(dict(id=f'e{len(E)}',kind='d_end',s=clean(x.get('name') or ''),v=am/1e8,p=(x.get('amt') or am)/1e8,u='억',src=f'공시 {no}',raw=why or '',who=clean(x.get('who') or ''),d=d_,sign=d_,e=x.get('end') or '',pct=None,lost=None,hist=[],where='',cut=None,no=no))
    for t in [x for x in sec(L,'손익계산서',False) if '연결' in x[1]][:1] or sec(L,'손익계산서',False)[:1]:
        i,_,ls=t; u=1e-8; three=any('3개월' in l for l in ls[:10])
        for j_,l in enumerate(ls):
            u=unit(l) if unit(l) and j_<9 else u; z=[x.strip() for x in l.split('|')]; v=[num(x) for x in z[1:]]; v=[x for x in v if x is not None]
            st=2 if three else 1
            if len(v)>=st+1 and re.search('[가-힣]{2}',z[0]) and not re.search('주당|귀속',z[0]): add('is',clean(re.sub(r'\(손실\)|\(이익\)|^[IVXⅠ-Ⅹ0-9. ]+','',z[0])),v[0]*u,v[st]*u,'억',i+1+j_+1,l.strip()[:200],three=three)
    for i,t,ls in sec(L,'수주상황|매출 및 수주',False)[:1]:
        k=[j for j,l in enumerate(ls) if re.search('수주 ?잔고',l) and '|' in l]
        if k:
            u=1e-8
            for l in ls[max(0,k[0]-5):k[0]+1]: u=unit(l) or u
            for j,l in enumerate(ls[k[0]+1:k[0]+30]):
                z=[x.strip() for x in l.split('|')]; v=[num(x) for x in z]; nn=[x for x in v if x is not None]
                lab=[x for x,w in zip(z,v) if x and w is None and not re.search(r'\d{2}',x)]
                if len(nn)>=3 and lab and abs(nn[0]-nn[1]-nn[2])<max(3,nn[0]*.01) : add('back',clean(lab[0])[:30],nn[2]*u,nn[0]*u,'억',i+1+k[0]+j+2,l.strip()[:200])
    E,cut=gate(E,f,y,c,LQ)
    z=PK['co'].get(c) or ['','','']
    return dict(cut=cut,c=c,n=z[0],ind=z[2],q=LQ,f=f,y=y,E=E,L=L)
if __name__=='__main__':
    for c in sys.argv[1:]:
        G=graph(c);print('=====',c,G['n'],G['ind'],len(G['E']))
        for e in G['E']:
            if e['kind'] in('sga','oth','fin') and abs(e['v']-e['p'])<max(5,abs(G['f'].get('op') or 100)*.05): continue
            if e['kind'].startswith('d_') and e['d']<'20260601':continue
            if e['kind']=='after': print(e['id'],'after',e['s'][:110]);continue
            x={k:(round(v,1) if isinstance(v,float) else v) for k,v in e.items() if k in('v','p','per','res','date','who','e','el','fix','self')}
            if 'res' in x: x['res']=[round(q,1) for q in x['res']]
            if 'D' in e: x['D']={k:round(v[0],1) for k,v in e['D'].items()}
            print(e['id'],e['kind'],e['s'][:50],str(x)[:190])
