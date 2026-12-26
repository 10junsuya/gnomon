#!/usr/bin/env python3
"""분기보고서 원문에서 이익이 움직인 까닭이 되는 숫자를 더 읽는다 → public/whyq.js   (예상 질문과 대본이 쓴다)
python3 tools/whyq.py [보고서 글 폴더:다른 폴더 …]     시험: tools/test_whyq.mjs
  f  과징금 [억 원, '올해' 또는 '올해 1~9월', 원문 줄]            올해(2026년) 부과라고 적힌 것만
  m  손상 [[이름, 억 원, 그 앞 해 같은 기간], …], 기간 ('1~9월' | '한 해')   현금흐름표의 '…손상차손' 줄. 석 달이 아니라 쌓인 값
  s  은행, 보험, 증권의 석 달 손익 [[이름, 이번, 1년 전, 원문 이름들], …]   손익계산서에서 '번 것 − 쓴 것'. 둘 다 있을 때만
  n  접수번호
  c  큰 고객 [[이름, 1~9월 매출 억 원, 비중 %, 1년 전 매출, 1년 전 비중, 원문 줄], …]   public/fact 의 top 이 없는 회사만
  x  투자 여력 [바로 쓸 돈 말고 남은 단기 금융자산, 비유동 금융자산] 억 원           합이 현금의 절반과 100억 원을 넘을 때만
  (맨 위의 a 는 감사까지 끝난 사업보고서를 낸 회사들)
읽은 줄이 칸 수나 단위에서 어긋나면 넣지 않는다. 까닭을 지어내지 않고 줄 이름과 금액만 옮긴다."""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr:/tmp/filings-kr').split(':')
s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1])
UN = {'원': 1e8, '천원': 1e5, '백만원': 1e2, '억원': 1.0}
def num(z):
    z = z.strip(); t = re.sub(r'[,\s()△▲−-]', '', z)
    return 0.0 if z in ('-', '−') else ((-1 if re.match(r'[(△▲−-]', z) else 1) * float(t) if re.fullmatch(r'\d+(\.\d+)?', t) else None)
def unit(l):
    m = re.search(r'단위\s*[:：]?\s*(백만\s?원|천\s?원|억\s?원|원)', l); return UN[re.sub(r'\s', '', m[1])] if m else None
name = lambda x: re.sub(r'\s*\(\s*주(석)?\s*[\d,\s~.]*\)|^[\sⅠⅡⅢⅣⅤⅥⅦⅧIVX\d(){}가-하]{0,5}[.)]\s*', '', x).strip()
r2 = lambda v: round(v, 2)
def rows(t, a, b):
    u = None
    for l in t[a:b]:
        u = unit(l) or u
        if '|' in l:
            c = [z.strip() for z in l.split('|')]; yield name(c[0]), [num(z) for z in c[1:]], u, l
# 은행, 보험, 증권: (부르는 이름, 번 것, 쓴 것). 이미 뺀 줄('순이자손익')이 있으면 그것을 쓴다
NET = [('이자', r'순이자(손익|이익|수익)(\(비용\))?', r'(총 ?)?이자수익', r'이자비용'), ('수수료', r'순수수료(손익|이익|수익)(\(비용\))?', r'수수료수익', r'수수료비용'), ('보험', r'(순)?보험(서비스)?(손익|결과)', None, None), ('투자', r'투자(서비스)?손익', None, None),
       ('판관비', r'(일반관리비|판매비와 ?관리비|일반관리비및판매비)', None, None), ('떼일 돈에 쌓은 몫', r'신용손실충당금 ?전입액|신용손실에 대한 손상차손|대손상각비|금융자산 ?손상차손', None, None)]
def fin(t, a, b):
    head = ' '.join(t[a:a + 9]); 
    if not re.search(r'3개월', head): return []
    R = {}
    for n, v, u, l in rows(t, a, b):
        if u and len(v) == 4 and v[0] is not None and v[2] is not None and n not in R: R[n] = (v[0] / u, v[2] / u)
    out = []
    for lab, net, up, dn in NET:
        z = next((n for n in R if net and re.fullmatch(net, n)), None)
        if z and lab == '이자' and any(re.fullmatch(r'투자(서비스)?손익', n) for n in R): continue          # 보험사의 이자는 투자손익 안에 들어 있다
        if z:
            k = -1 if lab.startswith(('떼일', '판관비')) else 1; x = R[z]
            if k < 0: x = (-abs(x[0]) if '환입' not in z else abs(x[0]), -abs(x[1]))
            if abs(x[0]) + abs(x[1]) > 0: out.append([lab, r2(x[0]), r2(x[1]), [z]]); continue
        if up and not (lab == '이자' and any(re.fullmatch(r'투자(서비스)?손익', n) for n in R)):
            p = next((n for n in R if re.fullmatch(up, n)), None); q = next((n for n in R if re.fullmatch(dn, n)), None)
            if p and q and R[p][0] > 0 and R[q][0] != 0: out.append([lab, r2(R[p][0] - abs(R[q][0])), r2(R[p][1] - abs(R[q][1])), [p, q]])
    return out
FINE = re.compile(r'과징금[^.|]{0,44}?(?<![\d,.])([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)')
def fine(t, a, b, nm):
    for l in t[a:b]:                                                       # 주석: "당분기 중 … 과징금 … 58,065,000천원"
        if '과징금' in l and re.search(r'당분기|당기', l) and re.search(r'부과받|부과된|납부|인식|계상', l) and not re.search(r'환급|환입|취소되|승소|전기 중|전분기 중|예상되는|추정하여|면제', l):
            for c in l.split('|'):
                if re.search(r'당분기|당기 ?중', c) and (m := FINE.search(c)) and not re.search(r'20(1\d|2[0-5])년', c[max(0, m.start() - 160):m.end()]): return [r2(num(m[1]) / UN[re.sub(r'\s', '', m[2])]), '올해 1~9월', re.sub(r'\s+', ' ', c).strip()[:220]]
    best = None
    for l in t[a:b]:                                                       # 제재 현황 표: 2026.06 | 공정거래위원회 | 회사 | 과징금 부과 | 57,473백만원
        if '과징금' in l and re.match(r'\s*(20)?26[.년\-/]', l) and nm[:2] in l and not re.search(r'면제|취소|유예|환급', l):
            m = next((x for c in l.split('|') if (x := re.fullmatch(r'\s*(?:약 ?)?([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)\s*(?:부과)?\s*', c))), None) or re.search(r'과징금[^\d|]{0,14}([\d,]+(?:\.\d+)?)\s*(천원|백만\s?원|억\s?원|원)', l)
            if m:
                v = r2(num(m[1]) / UN[re.sub(r'\s', '', m[2])])
                if best is None or v > best[0]: best = [v, '올해', re.sub(r'\s+', ' ', l).strip()[:220]]
    return best
OWE = re.compile(r'(단기 ?차입금|단기 ?사채|유동성?(장기)?(차입금|사채|회사채|차입부채)|유동성(장기)?부채|기업어음|유동금융부채|전환사채|신주인수권부사채)(\((유동|단기)\))?')
def owe(t, H2, lab, cl):
    """재무상태표: 바로 쓸 돈(현금과 단기 금융상품)과 1년 안에 갚을 차입금·사채"""
    for a, b in zip(H2, H2[1:]):
        if not re.match(rf'## {lab}-\d+\. .*재무상태표', t[a]): continue
        side, cash, debt, seen, w = '', 0, 0, set(), []
        for n, v, u, l in rows(t, a, b):
            n = re.sub(r'\(주.*?\)', '', n.replace(' ', '')); side = {'유동자산': 'a', '비유동자산': '', '유동부채': 'l', '비유동부채': '', '자본': ''}.get(n, side) if n in ('유동자산', '비유동자산', '유동부채', '비유동부채', '자본') else side
            if not u or not v or v[0] is None or (side, n) in seen: continue
            if side == 'a' and re.fullmatch(r'현금및현금성자산|단기금융(상품|자산)|기타유동금융자산|유동성?(당기손익-?공정가치측정)?금융자산|단기투자자산|당기손익-공정가치측정금융자산', n): cash += v[0] / u; seen.add((side, n))
            if side == 'l' and OWE.fullmatch(n): debt += v[0] / u; seen.add((side, n)); w.append(n)
        return [r2(cash), r2(debt), w] if debt > 0 and cash > 0 and cl and debt <= cl * 1.01 else None
def spare(t, H2, lab):
    """재무상태표의 금융자산: 현금 말고 단기, 그리고 비유동. 이름에 관계기업, 파생, 보증금, 리스가 든 줄은 빼고"""
    for a, b in zip(H2, H2[1:]):
        if not re.match(rf'## {lab}-\d+\. .*재무상태표', t[a]): continue
        side, A, B, seen = '', 0, 0, set()
        for n, v, u, l in rows(t, a, b):
            n = re.sub(r'\(주.*?\)', '', n.replace(' ', '')); side = {'유동자산': 'a', '비유동자산': 'n'}.get(n, '') if n in ('유동자산', '비유동자산', '유동부채', '비유동부채', '자본', '부채') else side
            if not u or not v or v[0] is None or (side, n) in seen or not re.search(r'금융자산|금융상품', n) or re.search(r'비금융|파생|기타금융자산|기타유동금융|기타비유동금융|리스|보증금', n): continue
            seen.add((side, n))
            if side == 'a': A += v[0] / u
            if side == 'n': B += v[0] / u
        return [r2(A), r2(B)]
def imp(t, H2, lab, year):
    for a, b in zip(H2, H2[1:]):
        if '현금흐름표' not in t[a] or not re.match(rf'## {lab}-', t[a]): continue
        L = [[re.sub(r'\s*\(.*?\)|조정$', '', n).strip(), r2(abs(v[0]) / u), r2(abs(v[1] or 0) / u)] for n, v, u, l in rows(t, a, b) if u and '손상차손' in n and '환입' not in n and '누계' not in n and not re.search('신용|대출|상각후|채권', n) and len(n) <= 26 and len(v) in (2, 3) and v[0]]
        return sorted(L, key=lambda z: -z[1])[:3]
    return []
# 큰 고객 표를 큰 고객 자료(public/fact 의 top)가 못 읽은 회사: 매출의 10% 넘는 고객 줄. 금액 ÷ 비중이 올해 1~9월 매출과 맞을 때만
CTX=re.compile(r'주요 ?고객|외부 ?고객|단일 ?고객|10% ?이상|매 ?출 ?처|거 ?래 ?처|판매처|고 ?객'); BADN=re.compile(r'합 ?계|소 ?계|^계$|기 ?타|총|매출|수익|수출|내수|이상|국내|해외|부문|제품|상품|용역|지역|^-?$|^\d|매입|미만|외 ?부|주요 ?고객$|\d+ ?(개|곳)|외 \d|^자사|^당사|=>')
OKN=re.compile(r'^[A-Z가-하] ?(사|社|고객|업체|거래처|보험사|은행|그룹)|(고객|거래처|매출처) ?\(?[A-Z\d]|㈜|\(주\)|주식회사|(INC|Inc|LTD|Ltd|CORP|Corp|LLC|GmbH)\.?$')
NUM=re.compile(r'\(?[\d,]+(\.\d+)?\)?%?')
def cnum(z): return float(re.sub(r'[,%()\s]','',z))
def buyers(L, end, R9):
    seen={}
    last=-99; cols=''
    for i in range(end):
        l=L[i]
        if len(l)>400: continue
        if CTX.search(l): last=i
        if '|' not in l or i-last>14: continue
        c=[z.strip() for z in l.split('|')]; k=0
        while k<len(c) and not NUM.fullmatch(c[k]) and c[k]!='-': k+=1
        v=c[k:]
        if k<1 or len(v) not in(2,4) or not all(NUM.fullmatch(z) or z=='-' for z in v): continue
        n=re.sub(r'\s*\((주\d*[\d,]*|\*+\d*)\)|\*+\d*$','',c[k-1]).strip()
        if BADN.search(n) or len(n)>30 or not n: continue
        if any(re.search(r'매입|구매|채권|채무',L[j]) and not re.search('매출',L[j]) for j in range(max(0,i-6),i) if len(L[j])<200): continue
        try: a,p=cnum(v[0]),cnum(v[1])
        except ValueError: continue
        if not('.' in v[1] or '%' in v[1]) or not 10<=p<=100 or a<=p: continue
        for u in(1,1e2,1e5,1e8):
            if abs(a/u/p*100/R9-1)<=(.05 if last>i-8 and re.search(r'주요 ?고객에 대한 정보|외부 ?고객',L[last]) else .03) and OKN.search(c[k-1]):
                b=pb=None
                if len(v)==4 and v[2]!='-' and v[3]!='-':
                    b,pb=cnum(v[2])/u,cnum(v[3])
                    if not 0<pb<=100: b=pb=None
                if n not in seen: seen[n]=[n,round(a/u,2),p,b and round(b,2),pb,re.sub(r'\s+',' ',l).strip()[:160]]
                break
    r=sorted(seen.values(),key=lambda z:-z[2])
    return r if r and sum(z[2] for z in r)<=100.5 else []
YR = []; R, T = {}, dict(회사=0, 과징금=0, 손상=0, 금융=0)
for f in sorted((f for d in SRC for f in glob.glob(d + '/*.txt.gz')), key=lambda f: os.path.basename(f)):
    c = os.path.basename(f)[:-7]; v = P['co'].get(c)
    if c in R or not v or not v[7]: continue
    try: t = gzip.open(f, 'rt', errors='ignore').read().split('\n')
    except (OSError, EOFError): continue
    if '2026.09' not in t[0]: continue
    T['회사'] += 1; end = next((i for i, l in enumerate(t) if i and l.startswith('=== ')), len(t)); H2 = [i for i in range(end) if t[i].startswith('## ')] + [end]; lab = '2' if v[3] == '연결' else '4'; year = '사업보고서' in t[0]; o = {}
    if year: YR.append(c)
    rev = max((v[7][P['Q'].index('2026Q3') - v[6]] or [0])[0] or 0, 1) if 0 <= P['Q'].index('2026Q3') - v[6] < len(v[7]) else 1
    x = fine(t, 0, end, v[0])
    if x and x[0] >= max(5, rev * .005) and x[0] < rev * 10: o['f'] = x; T['과징금'] += 1
    x = [z for z in imp(t, H2, lab, year) if z[1] >= max(5, rev * .01)]
    if x: o['m'] = x; o['p'] = '한 해' if year else '1~9월'; T['손상'] += 1
    row = v[7][P['Q'].index('2026Q3') - v[6]] if 0 <= P['Q'].index('2026Q3') - v[6] < len(v[7]) else None; cl = row[P['cols'].index('cl')] if row and 'cl' in P['cols'] else None
    x = owe(t, H2, lab, cl)
    if x and x[0] < (row[P['cols'].index('cash')] or 0) * .98: x = None                      # 현금을 덜 읽은 표
    if x and x[1] >= x[0] * 3 and x[1] - x[0] >= max(20, rev * .4): o['d'] = x; T['빚'] = T.get('빚', 0) + 1
    x = spare(t, H2, lab); cs = row[P['cols'].index('cash')] or 0 if row else 0
    if x and sum(x) >= max(100, cs * .5): o['x'] = x; T['금융자산'] = T.get('금융자산', 0) + 1
    fp = f'{H}/../public/fact/{c}.js'; Q3 = [v[7][P['Q'].index(q) - v[6]] if 0 <= P['Q'].index(q) - v[6] < len(v[7]) else None for q in ('2026Q1', '2026Q2', '2026Q3')]
    if v[4] == '12' and all(z and z[0] for z in Q3) and sum(z[0] for z in Q3) >= 20 and not (os.path.exists(fp) and '"top":{' in open(fp).read()):
        x = buyers(t, end, sum(z[0] for z in Q3))
        if x: o['c'] = x[:4]; T['고객'] = T.get('고객', 0) + 1
    if re.search(r'은행|증권|보험|카드|캐피탈|금융지주|저축', v[2] + v[0]):
        for a, b in zip(H2, H2[1:]):
            if re.match(rf'## {lab}-\d+\. .*손익계산서', t[a]):
                x = fin(t, a, b)
                if x: o['s'] = x; T['금융'] += 1; break
    if o: o['n'] = re.search(r'rcpNo=(\d{14})', t[0])[1]; R[c] = o
out = 'window.WHYQ=' + json.dumps({'q': '2026Q3', 'a': YR, 'co': R}, ensure_ascii=False, separators=(',', ':')); open(H + '/../public/whyq.js', 'w').write(out); print(T, len(out) // 1000, 'KB')
