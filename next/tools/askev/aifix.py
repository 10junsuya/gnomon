"""Gemma 가 쓴 예상 질문(public/askai)을 앱에 넣기 전에 다듬는다.  python3 aifix.py <들어올 폴더> [나올 폴더]
 ① 말: '29%만큼' → '29%', '영업손실이 −1.2억 원' → '1.2억 원', 비율은 높아지고 낮아짐, '것인지 아니면 … 것입니까' → 두 물음
 ② 증거 줄: 잘린 문장을 지우고, 두 숫자를 한 문장에 넣은 줄은 '이름 값' 두 줄로. 보고서 문장은 온전하게 원문 칸(txt)으로
 ③ 견줌: 가동률과 부문 숫자의 앞 값을 지금 증거 파일(public/ask)과 다시 맞춘다
 ⑥ 왜 묻나(why)는 물은 일에 맞춘 정해진 문장
 ⑤ 노몬이 이미 답을 써 둔 일(pg: 답의 제목)은 화면에서 질문 하나로 합친다
 ④ 한 회사 안 되풀이: 사람이 아니라 Claude 가 61곳을 읽고 정한 표(aifix.json: 지울 번호, 고친 글). 표에 없는 회사는 증거가 앞 질문에 모두 든 것만 뺀다
새 숫자는 넣지 않는다. 고친 글의 숫자는 모두 그 질문의 값(s)이나 증거에 있어야 하고, 아니면 멈춘다."""
import sys,os,re,json,glob,gzip
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kr
RAW={}
H=os.path.dirname(os.path.abspath(__file__)); PUB=H+'/../../public'
def load(f):
    s=open(f,encoding='utf8').read(); i=s.index(']='); return json.loads(s[i+2:].rstrip().rstrip(';'))
AMT=r'(?:[\d,]+조(?: [\d,]+억)?|[\d,.]+억|[\d,.]+조) ?원'; TOK=re.compile(r'(?:\d[\d,]*조 ?)?\d[\d,]*(?:\.\d+)?(?:억|조|만)? ?(?:원|%p|%|달러)')
flat=lambda s:re.sub(r'\s','',s)
def word(t):
    t=t.replace('-','−') if re.search(r'(?<![\w가-힣])-\d',t) else t
    t=re.sub(r'(%p?|원|배)만큼(?=\s|[가-힣])',lambda m:m[1],t)
    t=re.sub(r'(영업손실|순손실|손실|적자)(이|은|을) −',r'\1\2 ',t)
    R=r'((?:영업이익률|이익률|매출원가율|원가율|가동률|부채비율|비중|몫)(?:이|은|도)? (?:\S+에서 )?[\d.]+%(?:로|까지)) (?:크게 |소폭 )?'
    t=re.sub(R+r'(늘어났|늘었)',r'\1 높아졌',t); t=re.sub(R+r'(줄어들었|줄었)',r'\1 낮아졌',t); t=re.sub(R+r'(늘어난|늘은)',r'\1 높아진',t); t=re.sub(R+r'줄어든',r'\1 낮아진',t); t=re.sub(R+r'줄어들며',r'\1 낮아지며',t)
    t=t.replace('매출에서 판매비와 관리비의 몫','매출에서 판매비와 관리비가 차지하는 비율').replace('판매비와 관리비의 몫','판매비와 관리비의 비율').replace('매출 몫','매출 비중')
    t=re.sub(r'것인지,? 아니면 (.+?)입니까',r'것입니까, 아니면 \1입니까',t); t=re.sub(r'(?<=것입니까) 아니면',', 아니면',t).replace('것입니까, , ','것입니까, ')
    t=t.replace('영업 외적인','영업 밖').replace('영업외','영업 밖').replace('영업 외','영업 밖')
    return re.sub(r'\s+',' ',t).strip()
WHY=[(r'해지','끊긴 계약은 이미 들인 돈을 잃게 할 수 있어요.'),(r'인수하기로|인수했|넘겨받|지분투자|투자할 법인|사들이는','산 값만큼 이익이 따라오는지 투자자가 가장 먼저 셈해요.'),(r'팔기로|팔았|팔아|팔고','판 돈을 어디에 쓰는지에 따라 앞으로의 이익과 빚이 달라져요.'),
(r'증설|짓|공장에 .*투자|시설투자|시설이|유형자산|공장은 언제|완공','돈은 지금 나가고 매출은 나중에 와요. 그 사이를 어떻게 버티는지 물어요.'),(r'갚을 빚|부채비율|전환사채|유상증자','새로 빌릴 때의 이자와 주식 수가 달라질 수 있어요.'),
(r'순이익|순손실|환율|파생|지분법|금융자산|중단한|영업 밖|평가손실|실현손실|투자에서|외환','영업 밖에서 난 손익은 다음 분기에 되풀이되지 않을 수 있어서, 무엇인지 가려 보려고 해요.'),(r'매출채권','팔고도 돈을 못 받으면 이익이 현금이 되지 않아요.'),(r'재고|재공품|저장품|미착품|원재료 재고','미리 만들어 둔 재고면 다음 매출이 되고, 덜 팔린 재고면 값을 깎아야 해요.'),
(r'현금','이익과 현금이 다르게 움직이면 돈이 어디에 묶였는지 물어요.'),(r'가동률','가동률은 고정비를 나누는 양이라 이익률을 바로 움직여요.'),(r'공급계약|계약|수주','계약 금액이 언제 매출이 되는지 알아야 다음 실적을 셈할 수 있어요.'),
(r'이익률|원가율|비율|영업이익|영업손실|적자|흑자|비용|광고|급여|연구개발비|판매가격|사용액','이번에 바뀐 이익이 다음 분기에도 이어지는지 가려 보려고 해요.'),(r'고객|에서 나온 매출|갑사','한 고객의 주문이 줄면 매출이 함께 흔들려요.'),(r'비중|매출','어느 사업이 매출을 움직였는지 알아야 다음 분기를 읽을 수 있어요.')]
def reason(q):
    """왜 묻나: Gemma 의 말은 고친 질문과 어긋날 수 있어, 물은 일에 맞춘 한 문장으로 바꾼다"""
    f=''.join(re.split(r'(?<=다\.) ',q)[:-1]) or q; return next((w for r,w in WHY if re.search(r,f)),next((w for r,w in WHY if re.search(r,q)),'보고서에 적은 계획이 언제 숫자로 나타나는지 물어요.'))
def rows(ev,q):
    """증거 줄을 짧고 온전하게. (줄들, 보고서 문장의 머리)"""
    out=[];line=''
    def put(l,a,b=''):
        a=re.sub(r'^-','−',str(a)); b=re.sub(r'^-','−',str(b or '')); a='없음' if a=='0억 원' else a; l=l+' 재고' if l in ('제품','상품','원재료','부재료') else l
        if '평균 판매가격' in q and re.fullmatch(r'[\d.]+%',a) and not b and '비중' not in l and '이익률' not in l: l+=' 평균 판매가격, 지난해보다'; a+=' 내림' if '내렸' in q else ' 오름'
        b='' if re.fullmatch(r'−?0(\.0)?억 원',b or '') else b
        l=l.replace('매출에서 판매비와 관리비의 몫','판매비와 관리비 ÷ 매출').replace('최근 1년 공급계약 공시 모두 더한 것','최근 1년에 공시한 공급계약, 더한 값')
        if l and a and not any(z[0]==l for z in out): out.append([l,a,b])
    names={e[0] for e in ev}
    for e in ev:
        l,a,b=(list(e)+['',''])[:3]
        m=re.match(r'최근 1년 영업이익은 (.+?)인데 영업으로',l) or re.match(r'최근 1년 영업이익은 (.+?)인데',l)
        if m:
            put('영업이익, 최근 1년',m[1]); z=re.search('현금(?:흐름)?은 (−?'+AMT+')',q)
            if z: put('영업으로 들어온 현금, 최근 1년',z[1])
            continue
        m=re.match(r'현금과 단기 금융자산은 (.+?)인데',l)
        if m:
            put('현금과 단기 금융자산',m[1]); z=re.search('갚을 (?:빚|차입금과 사채)[은는] (?:적어도 )?('+AMT+')',q)
            if z: put('1년 안에 갚을 빚',z[1])
            continue
        m=re.match(r'(\S+(?: 및 \S+)?)[은는] (\d+)% (늘|줄)\S* (.+?)[은는] (\d+)% (늘|줄)',l)
        if m:
            for n,p,d in ((m[1],m[2],m[3]),(m[4],m[5],m[6])):
                if n not in names: put(n+', 1년 전보다',f"{p}% {'늘어남' if d=='늘' else '줄어듦'}")
            continue
        if re.match(r'영업이익은 .+ 순이익은 ',l):
            m=re.match(r'영업이익은 (.+?) (늘|줄)\S* 순이익은 (.+?) (늘|줄)',l)
            if m and not {'영업이익','순이익'}&names: put('영업이익, 1년 전보다',f"{m[1]} {'늘어남' if m[2]=='늘' else '줄어듦'}"); put('순이익, 1년 전보다',f"{m[3]} {'늘어남' if m[4]=='늘' else '줄어듦'}")
            continue
        if '…' in l or len(l)>40 and re.search(r'다\.?$|며|하여|으로 ',l): line=line or l.rstrip('…').strip(); continue
        put(re.sub(r'\s*\((?:제조 및|STAINLESS|1공구)[^)]*\)?','',l),a,b)
    # 질문에 나오지 않는 줄은 뺀다: 값이나 이름의 낱말이 질문에 없으면 곁가지
    W=lambda l:[w for w in re.split(r'[\s,·()/]+',l) if len(w)>1 and w not in ('매출','비중','1~9월','영업이익','공급','계약','공급계약')]
    near=[r for r in out if r[0].split(',')[0] in ('매출','영업이익','순이익') and re.search(r'(?<![가-힣])'+r[0].split(',')[0]+r'[은이도과]',q) or flat(re.sub(' (늘어남|줄어듦|오름|내림)$','',r[1])).strip('−') in flat(q) or r[2] and flat(r[2]).strip('−') in flat(q) or any(w[:4] in q for w in W(r[0]))]
    return (near or ([] if line else out))[:3],line
def sentence(c,head):
    """머리말로 이번 분기보고서에서 온전한 문장을 찾는다(원문 폴더: kr.F). 없거나 너무 길면 None"""
    if not head: return None
    if c not in RAW:
        try: z=kr.F%c; r=gzip.open(z,'rt',encoding='utf8',errors='ignore').read()
        except OSError: r=''
        m=re.match(r'=== 분기보고서.*?rcpNo=(\d+)',r); j=r.find('\n=== ',5); RAW[c]=(m[1],[(flat(p),p.strip()) for l in r[:j if j>0 else None].split('\n') for p in re.split(r' \| |(?<=다\.) ?',l) if len(p)>12]) if m else (None,[])
    n,S=RAW[c]; k=re.sub(r'^(?:\(?\d\)|[-○|])*','',flat(head))
    if '=' not in k and len(k)>=12:
        for w in (30,18): 
            for f,p in S:
                if k[:w] in f:
                    t=re.sub(r'^(?:\(?\d\)|[가-하]\.|[-○)]|또한,|\s)+','',p).strip()
                    if len(t)<=420: return dict(t=t,n=n)
    return None
def num(v):
    m=re.search(r'(−?)(?:([\d,]+)조 ?)?(?:([\d,.]+)(억|조|만|%)?)?',v); g=lambda z:float(z.replace(',','')) if z else 0
    return (-1 if m[1] else 1)*(g(m[2])*1e4+g(m[3])*(1e4 if m[4]=='조' else 1))
V=r'(−?(?:'+AMT+r'|[\d.]+%))'
def ways(t):
    """'앞 값에서 뒤 값으로 늘었' 의 방향과, '매출은 뒤 값으로 늘고' 의 방향을 증거와 맞춘다. 틀린 말을 돌려준다"""
    return [m[0] for m in re.finditer(V+r'에서 '+V+r'(?:으로|로)(?:,)? ?(늘|줄|높|낮|올|내|커|작)',t) if (num(m[2])>num(m[1]))!=(m[3] in '늘높올커')]
def ways1(t,ev): return [m[0] for m in re.finditer(V+r'(?:으로|로) (늘|줄|높|낮|올|내|커|작)',t) for r in ev if r[2] and flat(r[1]).lstrip('−')==flat(m[1]).lstrip('−') and '−' not in r[1]+r[2] and (num(r[1])>num(r[2]))!=(m[2] in '늘높올커')]
def audit(c,ev):
    f=f'{PUB}/ask/{c}.js'
    if not os.path.exists(f): return 0
    E=load(f)['e']; n=0
    for r in ev:
        m=re.fullmatch(r'(.+?) 가동률',r[0])
        if m:
            Z=[e for e in E if e[0]=='rate' and flat(e[1]).startswith(flat(m[1])[:6])]; v=lambda x:re.sub(r'\.0$','',f'{x:.1f}')+'%'
            same=[e for e in Z if e[2] is not None and abs(e[2]-float(r[1].rstrip('%')))<.06]
            if not same and Z: raise SystemExit(f'{c} {r}: 가동률이 지금 증거와 다름 {Z}')
            if same and r[2] and (same[0][3] is None or abs(same[0][3]-float(r[2].rstrip('%')))>.06): r[2]='' if same[0][3] is None else v(same[0][3]); n+=1
    return n
if __name__=='__main__':
    src=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else PUB+'/askai'; T=json.load(open(H+'/aifix.json')); os.makedirs(out,exist_ok=True); bad=[]; bare=[]; cnt=dict(회사=0,질문=0,뺌=0,고친글=0,문장원문=0,앞값고침=0)
    for f in sorted(glob.glob(src+'/*.js')):
        c=os.path.basename(f)[:6]; o=load(f); fx=T.get(c,{}); q=[]; seen=[]; cut=0
        for i,x in enumerate(o['q']):
            if str(i) in fx and fx[str(i)] is None: cnt['뺌']+=1; cut+=1; continue
            t=word(fx[str(i)] if str(i) in fx else x['q']); cnt['고친글']+=str(i) in fx; ev,line=rows(x['ev'],t); ok=flat(' '.join(x.get('s',[]))+' '+' '.join(' '.join(map(str,e)) for e in x['ev'])+' '+x['q']+json.dumps(fx.get('ev',{}).get(str(i),''),ensure_ascii=False))
            for n in TOK.findall(t):
                if flat(n) not in ok: bad.append(f'{c} {i}: 없는 숫자 {n} | {t}')
            if str(i) in fx.get('noev',{}): ev,line=[],''
            
            if str(i) in fx.get('ev',{}): ev=fx['ev'][str(i)]
            if str(i) in fx.get('noprev',{}): ev=[[l,a,''] for l,a,b in ev]
            if str(i) in fx.get('notx',{}): line=''
            cnt['앞값고침']+=audit(c,ev); k={e[0] for e in ev}
            if c not in T and k and any(k<=z for z in seen) and len(o['q'])-cut>5: cnt['뺌']+=1; cut+=1; continue
            seen.append(k); y=dict(k=x['k'],q=t,why=reason(t),ev=ev,s=sorted(set(x.get('s',[]))|set(TOK.findall(t))))
            bad.extend(f'{c} {i}: 방향이 다름 {z}' for z in ways(t)+ways1(t,ev)); cnt['방향']=cnt.get('방향',0)+len(re.findall(V+r'(?:으로|로),? ?(?:늘|줄|높|낮|올|내|커|작)',t))
            tx=sentence(c,fx.get('src',{}).get(str(i)) or line)
            if not ev and not tx: bare.append(f'{c} {i}: {t}')
            if tx: y['txt']=tx; cnt['문장원문']+=1
            if str(i) in fx.get('pg',{}): y['pg']=fx['pg'][str(i)]
            q.append(y)
        o['q']=q; cnt['회사']+=1; cnt['질문']+=len(q); open(f'{out}/{c}.js','w',encoding='utf8').write(f'(window.PROASKAI=window.PROASKAI||{{}})["{c}"]='+json.dumps(o,ensure_ascii=False,separators=(',',':'))+';')
    print(cnt); print('증거 줄도 원문도 없는 질문',len(bare),*bare,sep='\n  ')
    if bad: raise SystemExit('\n'.join(bad))
