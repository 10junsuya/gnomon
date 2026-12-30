#!/usr/bin/env python3
"""재무제표에서 자기자본의 10%가 넘게 움직인 줄은 하나도 그냥 지나가지 않게 하는 그물 → public/bm/<종목>.js (window.PROBM. 읽는 것 src/bigmove.js, 개요의 '자산과 빚'). AI 없음
{no 보고서, u 연결|별도, eq 9월 말 자기자본(억), m: [{k 줄 이름, z bs|oci|tax, a 작년 말(oci, tax 는 1년 전 1~9월), b 9월 말(oci, tax 는 올해 1~9월), p 자기자본의 %, l 보고서의 줄 번호, r 까닭}]}
 r: ['cf', 현금흐름표의 줄 이름, 억]  ['eq', 자본변동표의 줄 이름, 억]  ['eqt', 자본 안에서 옮긴 줄, 억]  ['oci', 포괄손익의 줄 이름, 억]  ['swap', 맞물려 움직인 줄, 억]  ['ni', '', 1~9월 순이익]  ['cash', 영업, 투자, 재무 현금흐름]  ['say', 보고서의 문장]  없으면 r 이 없다(화면은 '까닭을 찾지 못했어요')
합계 줄(자산총계, 유동자산 따위)은 뺀다. 원문에 적힌 금액만 쓰고 셈은 빼기뿐이다
python3 -B tools/bigmove.py <보고서 폴더>   시험: node tools/test_bigmove.mjs, python3 -B tools/bigmove.py --test <보고서 폴더> (줄마다 원문의 이름과 두 금액이 맞나)"""
import collections, glob, gzip, json, multiprocessing as mp, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1}
sq = lambda s: re.sub(r'\s|\(주\d*\)|\(\*\d*\)|주석.*$|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+\.?|^\(?\d+\)?[.)]|^[가-하]\.|\*', '', s or '')
def num(c):
    c = c.strip(); m = re.fullmatch(r'([(△\-－−]?)\s*([\d,]+(?:\.\d+)?)\s*\)?', c)
    return None if not m else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
TOT = re.compile(r'^(?!.*(?:차입|사채)).*(?:총계|합계)(?:\([^)]*\))?$|^(?!.*(?:차입|사채)).*총액$|^(?:유동|비유동)?(?:자산|부채)$|^(?:총|기말|분기말|당분기말)?자본(?:\([A-Z]\))?$|^부채와?자본|^자본(?:과|및)부채|^지배기업.*(?:지분|자본|귀속)|소유주(?:에게|지분|에)|^비지배지분$|^영업활동|^(?:매각예정)?제외|^금융자산$|^금융부채$|^기타(?:의)?자산$|^기타(?:의)?부채$')
def clean(n): return re.sub(r'\s+', ' ', re.sub(r'\((?:주|주석)?\s?[\d,\s*]+\)|\(\*\d*\)|주석.*$|^\s*(?:\(?\d+\)|\d+\.|[가-하]\.|[IVXⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+\.)\s*', '', n)).strip(' ,')
OCIN = re.compile(r'재평가|환산|공정가치|재측정|확정급여|보험수리|파생|위험회피|지분법|관계기업|보험계약|재보험|금융자산|지분상품|채무상품')
def table(L, a, b):
    """제목 아래 표 → (단위, [(줄 번호, 이름, [값])])"""
    u = None; R = []
    for i in range(a + 1, b):
        x = L[i]
        if x.startswith('#'): break
        if u is None and (m := re.search(r'단위 ?: ?(천원|백만원|억원|원)', x)): u = U[m[1]]
        c = [z.strip() for z in x.split('|')]
        if len(c) < 2: continue
        v = [num(z) if not re.fullmatch(r'[-－]?', z) else 0.0 for z in c[1:]]
        if any(z is None for z in v) or not any(re.search(r'\d', z) for z in c[1:]): continue
        R.append((i, c[0], v))
    return u, R
FAM = [(r'관계기업|공동기업|지분법', r'관계기업|공동기업|지분법'), (r'종속기업|종속회사', r'종속'), (r'전환사채|신주인수권부사채|교환사채', r'전환사채|신주인수권부사채|교환사채|사채'), (r'사채', r'사채'), (r'차입금|차입부채|유동성장기부채|유동성부채', r'차입금|유동성장기부채|차입부채'), (r'매각예정', r'매각예정'), (r'투자부동산', r'투자부동산'), (r'사용권자산|리스부채', r'리스'), (r'^유형자산|토지|건물|건설중', r'유형자산|토지|건물|건설중|기계'), (r'무형자산|영업권|개발비', r'무형자산|영업권|개발비'),
       (r'대여금', r'대여금'), (r'보증금', r'보증금'), (r'선수금|계약부채', r'선수금|계약부채'), (r'당기손익|공정가치|금융상품|금융자산|예금|유가증권|상각후원가', r'당기손익|공정가치|금융상품|금융자산|예금|예치금|유가증권|상각후원가'), (r'자기주식', r'자기주식'), (r'배당', r'배당')]
ACT = re.compile(r'취득|처분|차입|상환|발행|대여|회수|증가|감소|매각|유입|유출|전환|인수|순증감')
PAR = re.compile(r'^(?:기타|금융|영업외|기타영업외|순금융|금융순|기타의)*(?:수익|이익|비용|손실|손익|원가)(?:\(.*\))?$|법인세|순이익|순손실|순손익|포괄|주당|차감|계속영업|중단영업')
def nirow(R, u):
    """손익계산서의 석 달 칸에서 영업이익 줄과 세전이익 줄 사이의 줄(묶음 줄은 뺌) → [순이익 이번, 1년 전, [[이름, 이번, 1년 전, 순이익에 준 몫]]]"""
    v4 = [(i, sq(n), clean(n), [v[0] * u, v[2] * u]) for i, n, v in R if len(v) >= 4]; q = lambda r: next((k for k, x in enumerate(v4) if re.search(r, x[1])), None)
    a, b, c = q(r'^영업(?:이익|손실|손익)'), q(r'(?:법인세|세금).*차감전|세전|^법인세비용$|^법인세'), q(r'^(?:당기|분기|반기|당분기|연결분기|연결당기|분기연결|3분기)?순(?:이익|손익|손실)')
    if a is None or b is None or c is None or not a < b <= c: return None
    N = v4[c][3]; L = []
    for i, k, n, (x, y) in v4[a + 1:b]:
        g = 1 if re.search(r'(?:이익|수익|차익|환입)(?:\(.*\))?(?:,.*)?$', k) else -1 if re.search(r'(?:손실|비용|차손|손상|기부금|상각비)(?:\(.*\))?(?:,.*)?$', k) else 0
        if g < 0 and (x < 0 or y < 0): continue   # 손실이 마이너스로 적힌 줄은 손실인지 되돌린 것인지 알 수 없다
        if g and not PAR.search(k) and len(n) < 34 and abs(x - y) >= .5: L.append([re.sub(r'\(손실\)|\(이익\)|\(환입\)', '', n), round(x, 1), round(y, 1), round(g * (x - y), 1)])
    # 이익과 손실이 짝으로 있으면(외환차익과 외환차손, 보험금융수익과 비용) 둘을 더한 몫으로 잰다. 영업이익이 같은 쪽으로 더 크게 움직였으면 '가장 크게'가 아니다
    st = lambda n: re.sub(r'\(.*?\)|(?:순)?(?:이익|손실|차익|차손|수익|비용|손상|환입)$', '', re.sub(r'\s', '', n)); W = collections.Counter()
    for x in L: W[st(x[0])] += x[3]
    pr = collections.Counter(st(x[0]) for x in L); O = v4[a][3]; T = N[0] - N[1]
    L = [x for x in L if (pr[st(x[0])] < 2 or W[st(x[0])] * x[3] > 0 and abs(W[st(x[0])]) >= abs(x[3]) * .5) and not ((O[0] - O[1]) * x[3] > 0 and abs(O[0] - O[1]) >= abs(x[3]))]
    top = max((abs(x - y) for i, k, n, (x, y) in v4[a + 1:b] if not re.search('차감|^영업', k)), default=0); L = [x for x in L if abs(x[3]) >= top - .1]   # 부호를 모르거나 묶음인 줄이 더 크게 움직였으면 이 줄이 크다고 하지 않는다
    return [round(N[0], 2), round(N[1], 2), L] if L else None
KINDS = [('b', '전환사채'), ('b', '신주인수권부'), ('b', '교환사채'), ('a', '당기손익'), ('a', '기타포괄'), ('a', '상각후'), ('a', '단기금융상품'), ('a', '예금|예치'), ('a', '매도가능')]
def kin(k, n, q):
    """재무상태표의 줄 k 와 현금흐름표의 줄 n 이 같은 것인가. 사채는 종류가 다르면 남(성호전자), 금융자산은 이름이 달라도 금액이 거의 같을 때만"""
    A, B = ({(g, w) for g, w in KINDS if re.search(w, z)} for z in (k, n)); 
    return not A or not B or bool(A & B) or not any(g == 'b' for g, _ in A | B) and .9 <= q <= 1.1
cur_ = lambda k: bool(re.search('유동|1년 ?안|단기', re.sub('비유동(?!성? ?부분의)|유동성 ?대체', '', k)))
def bd_(k):
    """빌린 돈의 종류. 1년 뒤에 갚을 빚이 1년 안에 갚을 빚으로 옮겨 간 것은 종류가 같을 때만 말한다 (한선엔지니어링 전환사채와 차입금은 남)"""
    b = re.sub(r'\s|\(사채제외\)|사채제외', '', k); return {'사채'} & set(re.findall('사채', b)) | ({'차입'} if re.search('차입|장기부채', b) else set()) if re.search('사채|차입|장기부채', b) else {'차입'}
def contra(n, up):
    """줄 이름의 끝말이 움직인 쪽과 거꾸로인가: 늘어난 차입금의 까닭으로 '차입금의 상환'을 대지 않는다 (토니모리)"""
    if re.search('증가.{0,3}감소|감소.{0,3}증가|순증', n): return False
    v = re.findall('상환|감소|처분|회수|매각|차입(?!금|부채)|증가|발행|취득|대여(?!금)', n); return bool(v) and (v[-1] in ('상환', '감소', '처분', '회수', '매각')) == up
def one(f):
    t = os.path.basename(f)[:6]; L = gzip.open(f, 'rt', encoding='utf8', errors='ignore').read().split('\n'); e = next((i for i, x in enumerate(L) if i > 5 and x.startswith('=== ')), len(L)); no = (re.search(r'rcpNo=(\d{14})', L[0]) or [0, ''])[1]; L = L[:e]
    H1 = [(i, x) for i, x in enumerate(L) if x.startswith('#')]; find = lambda r, con: next((i for i, x in H1 if re.search(r, x.replace(' ', '')) and ('연결' in x) == con), None)
    con = find('재무상태표$', True) is not None and bool(table(L, find('재무상태표$', True), e)[1]); S = {}
    for k, r in (('bs', '재무상태표$'), ('is', r'(?<!포괄)손익계산서$'), ('ci', '포괄손익계산서$'), ('eq', '자본변동표$'), ('cf', '현금흐름표$')):
        i = find(r, con); S[k] = table(L, i, e) if i is not None else (None, [])
    if not S['bs'][0]: return t, None
    S = {k: (u or S['bs'][0], R) for k, (u, R) in S.items()}; u, B = S['bs']; B = [(i, n, [z * u for z in v]) for i, n, v in B if len(v) >= 2]
    if not B: return t, None
    eq = next((v[0] for i, n, v in B if re.fullmatch(r'자본총계|자본의총계|자본총액|자본합계', sq(n))), None); eq = eq or next((v[0] for i, n, v in B if re.fullmatch(r'(?:총|기말|분기말|당분기말)?자본(?:\([A-Z]\))?', sq(n)) and PEQ.get(t) and abs(v[0] - PEQ[t]) <= abs(PEQ[t]) * .005 + .1), None) or PEQ.get(t); ta = next((v[0] for i, n, v in B if re.fullmatch(r'자산총계|자산의총계|자산총액', sq(n))), None)
    if not eq or PEQ.get(t) is not None and abs(eq - PEQ[t]) > abs(PEQ[t]) * .03 + .2: return t, None   # 재무 표의 자기자본과 다르면(외국 돈, 기준이 다름) 읽지 않는다
    q = next((v for i, n, v in S['cf'][1] if re.search('영업활동', sq(n)) and len(v) >= 2), None); nr = nirow(S['is'][1] or S['ci'][1], S['is'][0] if S['is'][1] else S['ci'][0]); W0 = {'c': [round(q[0] * S['cf'][0], 1), round(q[1] * S['cf'][0], 1)]} if q else {}
    if nr: W0['nr'] = nr
    base = eq if eq > 0 else (ta or 0) * .5
    if base <= 0: return t, None
    lim = base * .1; big = []
    CI = [(i, n, [z * w for z in v]) for w, R in ((S['ci'][0], S['ci'][1]), (S['is'][0], S['is'][1])) for i, n, v in R]; cum = lambda v: (v[1], v[3]) if len(v) >= 4 else (v[0], v[1]) if len(v) == 2 else None
    pick = lambda r: next((cum(v) for i, n, v in CI if re.search(r, sq(n)) and cum(v)), None); ni = pick(r'^(?:당기|분기|반기|당분기|연결분기|연결당기|분기연결|3분기)?순(?:이익|손익|손실)(?:\((?:손실|이익)\))?$|^(?:당기|분기)순이익') 
    pre = pick(r'(?:법인세|세금).*차감전|세전')
    # 1) 재무상태표. 이름이 같은 줄이 유동과 비유동에 하나씩 있으면(DYP 사채) 어느 쪽인지 이름에 붙인다
    CN = collections.Counter(sq(n) for i, n, v in B); SC = {}; KN = [sq(n) for i, n, v in B]; mk = [(q, m[1]) for q, k in enumerate(KN) if (m := re.fullmatch(r'(비?유동)(?:자산|부채)(?:합계|총계|계)?', k))]
    qa, ql = next((q for q, k in enumerate(KN) if re.fullmatch('자산총계|자산의총계|자산총액', k)), None), next((q for q, k in enumerate(KN) if re.fullmatch('유동부채(?:합계|총계|계)?', k)), None)
    top = qa is not None and ql is not None and all(re.search('부채|자본', KN[q]) and re.fullmatch('부채|자본|부채와자본|자본과부채|자본및부채|부채및자본', KN[q]) for q in range(qa + 1, ql)); qd = next((q for q, k in enumerate(KN) if re.fullmatch('부채총계|부채의총계|부채총액|부채합계', k)), None)   # 묶음 이름이 속보다 앞에 적힌 표
    def secof(q): z = [w for w in mk if (w[0] < q if top else w[0] > q)]; return '' if qd is not None and q > qd else (z[-1] if top else z[0])[1] if z and (qa is None or ql is None or (q < qa) == (z[-1 if top else 0][0] < qa)) else ''
    for q, (i, n, v) in enumerate(B):
        k = KN[q]; a, b = v[1], v[0]; z = [w for w in mk if (w[0] < q if top else w[0] > q)]; sec = (z[-1] if top else z[0])[1] if z and (qa is None or ql is None or (q < qa) == (z[-1 if top else 0][0] < qa)) else ''
        if qd is not None and q > qd: sec = ''
        SC[i] = (' (1년 안에 갚을 것)' if re.search('사채|차입|부채|충당|채무', k) else ' (유동)') if sec == '유동' and CN[k] > 1 else (' (1년 뒤에 갚을 것)' if re.search('사채|차입|부채|충당|채무', k) else ' (비유동)') if sec == '비유동' and CN[k] > 1 else ''
        if TOT.search(k) or abs(b - a) < lim or not k or i > 0 and re.fullmatch(r'자본금', k) and 0: continue
        big.append(dict(k=clean(n) + SC[i], z='bs', a=a, b=b, l=i))
    # 2) 포괄손익: 누적
    on = 0
    for i, n, v in [(i, n, [z * S['ci'][0] for z in v]) for i, n, v in S['ci'][1]]:
        k = sq(n); on = on or bool(re.match(r'(?:연결)?(?:당기|분기|반기|당분기|연결분기|연결당기|분기연결|3분기)?(?:연결)?순(?:이익|손실|손익)', k) and not re.search('차감', k)); c = cum(v)
        if not OCIN.search(k) or not on or not c or re.search(r'총포괄|기타포괄|합계|재분류|지배|비지배|귀속|주당|후속|당기손익으로|관련(?:이익|손실|손익)|^(?:법인세|영업)', k) or abs(c[0]) < lim: continue
        big.append(dict(k=clean(n), z='oci', a=c[1], b=c[0], l=i))
    # 3) 법인세가 이익이 된 것
    tx = next(((i, n, cum(v)) for i, n, v in CI if re.search(r'법인세(?:비용|수익|이익|효과)', sq(n)) and not re.search('차감전|차감후|기타포괄', sq(n)) and cum(v)), None)
    if tx and pre and ni and abs(abs(ni[0] - pre[0]) - abs(tx[2][0])) <= max(1, abs(tx[2][0]) * .02) and ni[0] - pre[0] >= lim: big.append(dict(k='법인세', z='tax', a=ni[1] - pre[1] if abs(abs(ni[1] - pre[1]) - abs(tx[2][1])) <= max(1, abs(tx[2][1]) * .02) else None, b=ni[0] - pre[0], l=tx[0]))
    if not big: return t, {'no': no, 'u': '연결' if con else '별도', **W0, 'eq': round(eq, 1)}
    # 같은 폭으로 움직인 줄은 하나(더 자세한 뒤의 줄)
    big.sort(key=lambda x: -abs(x['b'] - (x['a'] if x['z'] == 'bs' else 0))); out = []
    for x in big:
        d = x['b'] - (x['a'] if x['z'] == 'bs' else 0)
        if any(y['z'] == x['z'] and abs(y['l'] - x['l']) <= 4 and abs(abs(y['_']) - abs(d)) < abs(d) * .002 and (y['_'] > 0) == (d > 0) for y in out): continue
        x['_'] = d; out.append(x)
    CF = [(i, clean(n), v[0] * S['cf'][0]) for i, n, v in S['cf'][1] if len(v) >= 2]; cq = lambda n: sq(n)
    # 자본변동표: 줄마다 가장 큰 값(합계 칸)
    ix = next((q for q, (i, n, v) in reversed(list(enumerate(S['eq'][1]))) if re.search(r'2026\.0?1\.0?1|2026\.1\.1|당기초|당분기초', n)), None); EQ = [(clean(n), [z * S['eq'][0] for z in v]) for i, n, v in (S['eq'][1][ix + 1:] if ix is not None else []) if v and not re.search(r'2026|기말|기초|총포괄|합계|순이익|순손실|순손익', n)]
    # 자본변동표의 칸 이름: 그 줄이 든 칸의 값만 본다 (라온로보틱스: 기타자본의 자기주식 거래를 자본잉여금의 까닭으로 대던 것)
    qh = find('자본변동표$', con); hd = next((x for x in reversed(L[qh + 1:qh + 14]) if '|' in x and re.search('자본금|납입자본', x) and not re.search(r'\d{3}', x)), '') if qh is not None else ''; COLS = [sq(c) for c in hd.split('|')]
    while COLS and not COLS[0]: COLS.pop(0)
    GR = lambda z: next((g for g, r in (('e', '이익잉여금|결손금'), ('o', '기타포괄'), ('s', '자본잉여금|초과금'), ('c', '^(?:보통주)?자본금|납입자본'), ('m', '기타자본|기타불입|구성요소|자본조정|기타의자본|자기주식')) if re.search(r, z)), z)
    OC = [x for x in out if x['z'] == 'oci']; used = set()
    for x in out:
        k = sq(x['k']); d = x['_']; r = None; ok = lambda v, lo=.5, hi=2.0: v and lo <= abs(v) / abs(d) <= hi
        if x['z'] == 'bs':
            fam = '차입금|차입부채|유동성장기부채|사채' if re.search('차입', k) and re.search('사채(?!제외|포함)', k) else next((b for a, b in FAM if re.search(a, k)), None)
            if re.search(r'이익잉여금|결손금', k) and ni and ok(ni[0], .85, 1.18) and (ni[0] > 0) == ((d > 0) if '결손' not in k or x['b'] < 0 or x['a'] < 0 else d < 0): r = ['ni', '', ni[0]]
            elif not re.search('자산|부채|금융상품', k) and re.search(r'자본금|잉여금|자본요소|구성요소|기타자본|기타포괄|자본조정|신종자본|자기주식|초과금', k):
                jc = [q for q, c in enumerate(COLS) if c == k] or [q for q, c in enumerate(COLS) if GR(c) == GR(k)]; val = lambda vv: next((vv[q] for q in jc if q < len(vv) and vv[q] * d > 0), 0) if jc else max((q for q in vv if q * d > 0), key=abs, default=0)
                z = [(n, val(vv), abs(vv[-1]) < 1 and sum(1 for q in vv if abs(q) > .5) > 1) for n, vv in EQ if not re.fullmatch('자본금|자본잉여금|주식발행초과금|이익잉여금|기타자본(?:항목|구성요소)?|기타포괄손익누계액', sq(n))]; z = [y for y in z if not re.search('소계|합계|총계|총액|거래(?:등)?$|변동액?$|^자본의?증가', sq(y[0]))]; y1 = [y for y in z if ok(y[1], .9, 1.1)]
                # 한 줄이 폭의 거의 전부이거나, 큰 줄 셋까지를 더해 폭이 되는 것만. 아니면 말하지 않는다
                y1 = min(y1, key=lambda q: abs(abs(q[1]) - abs(d))) if y1 else None; r = ['eqt' if y1[2] else 'eq', re.sub(r'\s+', ' ', y1[0]).strip(), y1[1]] if y1 else None
                if not r:
                    sv = lambda vv: next((vv[q] for q in jc if q < len(vv) and abs(vv[q]) > .05), 0); W = [(re.sub(r'\s+', ' ', n).strip(), sv(vv)) for n, vv in EQ if not re.search('소계|합계|총계|총액|거래(?:등)?$|변동액?$', sq(n))] + ([('올해 1~9월 순이익' if ni[0] > 0 else '올해 1~9월 순손실', ni[0])] if ni and re.search('이익잉여금|결손금', k) and con is False else []); W = sorted(((n, v) for n, v in W if abs(v) >= .1 * abs(d)), key=lambda q: -abs(q[1]))
                    if jc and 2 <= len(W) <= 4 and len({n for n, _ in W}) == len(W) and abs(sum(v for _, v in W) - d) <= .1 * abs(d): W.sort(key=lambda q: q[1] * d < 0); r = ['eq', W[0][0], W[0][1], [[n, round(v, 1)] for n, v in W[1:]]]
            elif re.search(r'토지|유형자산', k) and d > 0 and (z := next((y for y in OC if '재평가' in y['k'] and ok(y['b'], .7, 1.4)), None)): r = ['oci', z['k'], z['b']]
            if not r and fam:
                asset = not re.search(r'차입금|차입부채|사채|부채|선수금', k); up = d > 0
                W = [(n, v) for i, n, v in CF if re.search(fam, cq(n)) and ACT.search(cq(n)) and abs(v) > .05 and not (re.search('단기|유동성|1년안', k) and re.search('장기', n) and '유동성' not in n or re.search('장기|1년뒤', k) and '유동성' not in k and re.search('단기|유동성', n) or re.search('당기손익', k) and re.search('기타포괄|상각후', n) or re.search('기타포괄', k) and re.search('당기손익|상각후', n)) and not re.search(r'평가|손실|이익|이자|상각|환산|손상|비용|미지급', cq(n))]
                W = [(n, v) for n, v in W if not re.search('부채' if asset else '자산', n) and kin(k, n, 1) and not (re.search('유동성장기|유동성사채', k) and '단기차입' in n)]; NU = lambda z: 'n' if '비유동' in z else 'c' if '유동' in z and '유동성' not in z else ''; W = [(n, v) for n, v in W if not (NU(k) and NU(cq(n)) and NU(k) != NU(cq(n)))]
                KD = {w for g, w in KINDS if re.search(w, k)}; W = [(n, v) for n, v in W if KD & {w for g, w in KINDS if re.search(w, cq(n))}] if KD else [(n, v) for n, v in W if '금융' not in k and '파생' not in k or (lambda z: len(z) > 3 and z in cq(n).replace('비유동', '').replace('유동', ''))(re.sub('비유동|유동|\\(.*?\\)|기타', '', k)) and ('파생' in k) == ('파생' in n)]   # 종류가 적힌 줄은 같은 종류끼리만, 종류를 모르는 금융자산은 이름이 같을 때만
                sg = -1 if asset else 1; net = sum(v for n, v in W) * sg
                if re.search('^유형자산|^무형자산', k) and W and not (net * d > 0 and .8 <= net / d <= 1.25):   # 산 돈에서 그동안 상각한 몫을 뺀 값이 폭과 맞는지
                    dp = max((abs(v) for i, n, v in CF if re.search('감가상각비' if k[0] == '유' else '무형자산.{0,3}상각비', cq(n)) and not re.search('사용권|투자부동산' + ('|무형' if k[0] == '유' else ''), cq(n))), default=0); n2 = net - dp
                    if dp and n2 * d > 0 and .85 <= n2 / d <= 1.18: net = n2; W.append(('감가상각비' if k[0] == '유' else '무형자산상각비', dp))
                # 들고 난 돈을 모두 더한 값이 잔액이 움직인 폭과 비슷할 때만 까닭이라고 한다. 갚은 돈만 적으면 새로 빌린 돈이 빠진다 (디에이피 상환 2,102억, 새로 빌린 돈 2,040억)
                if W and net * d > 0 and .8 <= net / d <= 1.25: W.sort(key=lambda q: -abs(q[1])); W = [q for q in W if abs(q[1]) >= .1 * abs(W[0][1])]; W.sort(key=lambda q: q[1] * sg * d < 0); r = ['cf', W[0][0], W[0][1], *([[[n, round(v, 1)] for n, v in W[1:4]]] if len(W) > 1 else [])] if W[0][1] * sg * d > 0 and len(W) < 5 else None
            if not r and '미지급' not in k and (m := next((y for y in out if y is not x and '미지급' not in y['k'] and y['z'] == 'bs' and y['_'] * d < 0 and ok(y['_'], .9, 1.12) and re.search(r'차입금|차입부채|사채|유동성', sq(y['k'])) and re.search(r'차입금|차입부채|사채|유동성', k) and cur_(y['k']) != cur_(k) and bd_(y['k']) & bd_(k)), None)): r = ['swap', m['k'], m['_']]
        if x['z'] == 'bs' and re.search(r'^현금', k):
            Z = [next((v for i, n, v in CF if re.search(w, sq(n)) and not re.search(r'^(?:이자|배당|법인세)', sq(n))), None) for w in (r'영업활동', r'투자활동', r'재무활동')]
            if all(z is not None for z in Z) and abs(sum(Z) - d) <= max(abs(d) * .25, 3): r = ['cash', *Z]
        if x['z'] == 'oci' and re.search('재평가', k) or x['z'] == 'tax':
            q = r'재평가' if x['z'] == 'oci' else r'이연법인세'; w = r'(?:재평가에 따른|재평가를? ?(?:실시|수행|하였|진행)|재평가모형(?:을|으로)|평가기관|감정평가)' if x['z'] == 'oci' else r'(?:실현 ?가능성|미래 ?과세소득|이월결손금)[^.]{0,90}(?:인식하였|인식했|재검토|판단하여|판단하였|예상되)'
            for y in L:
                z = next((z.strip() for z in re.split(r'(?<=다\.)', y) if re.search(q, z) and re.search(w, z) and re.search(r'당분기|당기|2026|보고기간|(?:연결실체|연결회사|회사|당사|지배기업)는', z) and 20 < len(z) < 170 and '|' not in z and not re.search('순확정|퇴직|확정급여|예상됩|전환하면서', z) and not re.search(r'기준서|경우에|할 수 있', z)), None)
                if z: r = ['say', re.sub(r'\s+', ' ', re.sub(r'^\(?[①-⑩\d]+[).]?\s*|^\(\*\d*\)\s*', '', z))]; break
        # 이름이 똑같은 줄 하나로는 폭이 안 맞는 빚: 빌린 돈과 갚은 돈을 함께 (넥스틴 차입금의 차입 874억, 상환 373억). 이익잉여금: 재무 표의 1~9월 순이익. 이연법인세부채: 재평가
        if not r and x['z'] == 'bs' and re.search(r'차입금|차입부채', k) and '사채' not in k:
            short = bool(re.search(r'단기|유동|1년안', k)); W = [(cq(n), v) for i, n, v in CF if re.search('차입금|차입부채', cq(n)) and ACT.search(cq(n)) and not re.search('이자|손익|환산|비용|상각|자산', cq(n))]; W = [(n, v) for n, v in W if not (short and '장기' in n and '유동성' not in n or not short and '장기' in k and re.search('단기', n) or '유동성' in k and re.search('단기', n))]
            O_ = sum(abs(v) for n, v in W if re.search('상환|감소|유출', n) and not re.search('증가', n)); I_ = sum(abs(v) for n, v in W if not re.search('상환|감소|유출', n) and re.search('차입$|차입에|증가|유입|차입금의차입', n))
            if (I_ or O_) and (I_ - O_) * d > 0 and .8 <= abs(I_ - O_) / abs(d) <= 1.25: r = ['net', '', I_, O_]
        if not r and x['z'] == 'bs' and re.search(r'이익잉여금|결손금', k) and NI9.get(t) is not None and ok(NI9[t], .85, 1.18) and (NI9[t] > 0) == ((d > 0) if '결손' not in k or x['b'] < 0 or x['a'] < 0 else d < 0): r = ['ni', '', NI9[t]]
        if not r and x['z'] == 'bs' and re.search('이연법인세부채', k) and d > 0 and (z := next((y for y in OC if '재평가' in y['k'] and y['b'] > 0 and .1 <= d / y['b'] <= .45), None)): r = ['dt', '', z['b']]
        if not r and x['z'] == 'bs' and re.search(r'유형자산|무형자산|영업권|투자부동산|사용권자산|관계기업|공동기업', k):   # 그 자산의 주석 표에서 폭의 절반 넘게를 말해 주는 줄 하나
            w = next(q for q in ('투자부동산', '사용권자산', '무형자산', '영업권', '유형자산', '관계기업', '공동기업') if q in k); w = '무형자산|영업권' if w in ('무형자산', '영업권') else w; best = None
            for hi, hx in H1:
                hn = hx.replace(' ', '')
                if not re.search(rf'^#+\d*[\d.\-]*(?:{w})(?!.*손상차손만)', hn) or ('연결' in hn) != con and re.search('연결|별도', hn): continue
                old, un, he = False, None, next((i for i, _ in H1 if i > hi), len(L))
                for q in range(hi, min(he, hi + 160)):
                    m = re.search(r'단위\s*[:：]?\s*(백만|천)?\s*원', L[q]); un = {'백만': .01, '천': 1e-5, None: 1e-8}[m[1]] if m else un
                    if re.match(r'\W*(?:\(?\d*\)?\s*)?(?:전분기|전기|전반기|2025)', L[q]) and len(L[q]) < 60: old = True
                    elif re.match(r'\W*(?:\(?\d*\)?\s*)?(?:당분기|당기|당반기|2026)', L[q]) and len(L[q]) < 60: old = False
                    if old: continue   # 지난해 표는 보지 않는다
                    c = [z.strip() for z in L[q].split('|')]
                    if len(c) < 2 or not re.search(r'사업결합|연결범위|종속기업.*(?:취득|처분|변동)|재평가|매각예정|투자부동산.*(?:대체|재분류|전환)|유형자산.*(?:대체|재분류|전환)|대체|재분류|취득|처분|손상차손|신규', c[0]) or len(c[0]) > 40 or re.search('원가|장부|기말|기초|누계', c[0]): continue
                    N_ = [num(z) for z in c[1:]]; N_ = [z for z in N_ if z]
                    if not N_ or not un: continue
                    vv = N_[-1] * un
                    if vv * d > 0 and .8 <= abs(vv) / abs(d) <= 1.25 and (len(N_) < 2 or abs(vv) >= .6 * max(abs(z * un) for z in N_)) and (best is None or abs(abs(vv) - abs(d)) < abs(abs(best[1]) - abs(d))): best = (re.sub(r'\s+', ' ', re.sub(r'\((?:주|\*)[^)]*\)|^\(?\d+[).]\s*|,\s*(?:유형|무형)자산.*$', '', c[0])).strip(), vv)
                if best: break
            if best: r = ['note', best[0], best[1]]
        if not r and x['z'] == 'bs':
            key = re.sub(r'\((?:유동|비유동)\)|^유동|^비유동|^단기|^장기', '', k)
            if len(key) >= 3:
                for y in L:
                    if '|' in y or key not in y.replace(' ', ''): continue
                    z = next((z.strip() for z in re.split(r'(?<=다\.)', y) if key in z.replace(' ', '') and re.search(r'증가|감소' if 1 else '', z) and re.search(r'인하여|인해|인한|따라|따른|영향|기인|때문', z) and re.search(r'증가' if d > 0 else r'감소', z) and 20 < len(z) < 150 and not re.search(r'기준서|경우|할 ?수|위험|변동성|가정|예상|전년 ?동기|매출은|판매|공정가치 ?서열|이자율', z)), None)
                    if z and (re.match(r'(?:\(\*\d*\)|\[?주\d\]?\)?)?\s*당(?:분)?기 중', z) and not re.search('포함|각각', z) or not re.search('전기말.{0,40}당(?:분)?기말.{0,40}(?:증가|감소)', z) and any(abs(float(a.replace(',', '')) * {'억': 1, '백만': .01, '천': 1e-5, '': 1e-8}[w] - abs(d)) <= abs(d) * .1 for a, w in re.findall(r'(\d[\d,]*(?:\.\d+)?)\s?(억|백만|천|)(?=\s?원|\s)', z))): r = ['say', re.sub(r'\s+', ' ', re.sub(r'^(?:\(\*\d*\)|\[?주\d\]?\)?)\s*', '', z))]; break
        if r: x['r'] = [z if not isinstance(z, (int, float)) else round(z, 1) for z in r]
    # 한쪽 칸이 빈 줄의 짝: 비유동의 전환사채가 0이 되고 유동의 유동성전환사채로 옮긴 것 (제노코). 이름의 속이 같고 유동·비유동만 다른 줄 하나
    core = lambda k: re.sub(r'^(?:1년이내(?:만기도래|상환)?|비유동성|유동성|비유동|유동|단기|장기)+|\((?:1년|비?유동|총액|순액).*?\)|[,\s]|순액$|총액$|\(\*?\d*\)$', '', re.sub(r'\((?:주석?|\*)[\d,.\s]*\)', '', sq(k))); FIN = re.compile('사채|차입|금융|파생|리스|대여금|매각예정|충당|보증금|미수금|채권|예금|상품')
    for x in out:
        if x['z'] != 'bs' or not (abs(x['b']) < .05) ^ (abs(x['a']) < .05) or not FIN.search(x['k']): continue
        me = next((q for q, (i, n, v) in enumerate(B) if i == x['l']), None); side = lambda q: (lambda k, z: 'c' if re.search('유동성|^유동|^단기|1년이내', k) and '비유동' not in k else 'n' if re.search('비유동|^장기', k) else z)(KN[q], {'유동': 'c', '비유동': 'n'}.get(secof(q), '')); debt = lambda q: bool(re.search('사채|차입|부채|채무|충당', KN[q]))
        c0 = core(KN[me]) if me is not None else ''
        if len(c0) < 2: continue
        T_ = [(q, i, n, v) for q, (i, n, v) in enumerate(B) if q != me and core(n) == c0 and (side(q) or side(me)) and side(q) != side(me) and debt(q) == debt(me) and ('단기차입' in KN[q]) + ('단기차입' in KN[me]) == 0]
        if len(T_) == 1 and max(abs(T_[0][3][0]), abs(T_[0][3][1])) > .05: q, i, n, v = T_[0]; x['tw'] = [clean(n), round(v[1], 1), round(v[0], 1), side(q) or ('n' if side(me) == 'c' else 'c')]
    for x in out:   # 주식으로 바뀐 사채: 자본변동표의 '전환사채의 전환' 줄 합계
        if x['z'] == 'bs' and 'r' not in x and re.search('전환사채|신주인수권부사채|교환사채', x['k']) and x['_'] < 0:
            z = [(re.sub(r'\s+', ' ', n).strip(), vv[-1]) for n, vv in EQ if re.search('전환|교환|신주인수권', n) and re.search('사채', n) and not re.search('발행|상환|취득|재매입|전환권(?!.*행사)', n) and vv[-1] > .05]
            if len(z) == 1 and z[0][1] <= abs(x['_']) * 1.5: x['r'] = ['conv', z[0][0], round(z[0][1], 1)]
    sc = next(((n, v) for i, n, v in sorted(CF, key=lambda q: -abs(q[2])) if re.search('연결범위|연결대상|사업결합|합병|종속기업.{0,12}(?:취득|처분)|(?:취득|처분).{0,12}종속기업|지배력|사업(?:의)?양[수도]|중단영업', sq(n)) and not re.search('이익|손실|손익|비용', sq(n)) and abs(v) >= .03 * base), None)
    M = [{'k': x['k'], 'z': x['z'], 'a': None if x['a'] is None else round(x['a'], 1), 'b': round(x['b'], 1), 'p': round(abs(x['_']) / base * 100, 1), 'l': x['l'], **({'r': x['r']} if 'r' in x else {}), **({'tw': x['tw']} if 'tw' in x else {})} for x in out]
    return t, {'no': no, 'u': '연결' if con else '별도', **W0, 'eq': round(eq, 1), **({'sc': [sc[0], round(sc[1], 1)]} if sc else {}), 'm': M}
PEQ, CFO, CON, NI, NI9 = {}, {}, {}, {}, {}; FINC = set()   # 은행, 보험, 증권: 수익과 비용을 따로 떼어 까닭이라고 하지 않는다
def peq():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; q = P['Q'].index('2026Q3'); e = P['cols'].index('eq')
    for t, c in P['co'].items():
        if re.search('은행|보험|증권|금융|캐피탈|저축', str(c[2] or '') + c[0]): FINC.add(t)
        n = q - c[6]
        k = P['cols'].index('cfo'); g = lambda y: (lambda L: sum(L) if None not in L else None)([c[7][z][k] if 0 <= z < len(c[7]) and c[7][z] else None for z in (P['Q'].index(y + x) - c[6] for x in ('Q1', 'Q2', 'Q3'))]); CFO[t] = (g('2026'), g('2025')); CON[t] = c[3]; w = P['cols'].index('ni'); h = lambda y: (lambda z: c[7][z][w] if 0 <= z < len(c[7]) and c[7][z] else None)(P['Q'].index(y + 'Q3') - c[6]); NI[t] = (h('2026'), (P.get('was') or {}).get(t, {}).get('ni', h('2025')) if isinstance((P.get('was') or {}).get(t, {}), dict) else h('2025'))
        L9 = [c[7][z][w] if 0 <= z < len(c[7]) and c[7][z] else None for z in (P['Q'].index('2026' + x) - c[6] for x in ('Q1', 'Q2', 'Q3'))]; v9 = (P.get('n9') or {}).get(t, {}).get('ni'); NI9[t] = v9[0] if v9 else None if None in L9 or c[4] != '12' else sum(L9)
        if 0 <= n < len(c[7]) and c[7][n] and c[7][n][e] is not None: PEQ[t] = c[7][n][e]
def main(d):
    peq()
    with mp.Pool(4) as p: R = dict(p.imap_unordered(one, sorted(glob.glob(d + '/*.txt.gz')), chunksize=20))
    # 이번 보고서가 고쳐 적은 1년 전 1~9월 영업현금흐름: 재무 표(앞 보고서의 값)와 다르고, 올해 값은 같을 때만 → src/cfo0.json
    C0 = {}
    for t, o in R.items():
        a, b = CFO.get(t, (None, None))
        if o and o.get('c') and a is not None and b is not None and o['u'] == CON[t] and abs(a - o['c'][0]) <= max(1, abs(a) * .03) and abs(b - o['c'][1]) > max(1, abs(b) * .03): C0[t] = o['c'][1]
    json.dump(C0, open(H + '/../src/cfo0.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True); print('고쳐 적은 1년 전 영업현금', len(C0))
    # 순이익을 가장 크게 움직인 손익계산서의 줄 → src/nirow.json {종목: [이름, 이번 석 달, 1년 전 석 달]}. 순이익이 재무 표와 같고, 그 줄의 몫이 순이익이 바뀐 폭의 35%를 넘을 때만
    NR = {}
    for t, o in R.items():
        z = (o or {}).pop('nr', None); p = NI.get(t)
        if not z or not p or None in p or t in FINC or o['u'] != CON[t] or any(abs(z[k] - p[k]) > max(.2, abs(p[k]) * .01) for k in (0, 1)): continue
        T = z[0] - z[1]; B = sorted((x for x in z[2] if x[3] * T > 0 and abs(x[3]) >= abs(T) * .35), key=lambda x: -abs(x[3]))
        B = [x for x in B if not re.match('보험|이자수익|수수료', x[0])]
        if B and abs(T) >= max(1, abs(z[1]) * .05): NR[t] = B[0][:3]
    json.dump(NR, open(H + '/../src/nirow.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True); print('순이익을 움직인 줄', len(NR))
    for o in R.values():
        if o: o.pop('c', None)
    n = collections.Counter((x['z'], x.get('r', ['없음'])[0]) for o in R.values() if o for x in o.get('m', [])); bad = [t for t, o in R.items() if not o]; O = os.environ.get('BM') or H + '/../public/bm'; os.makedirs(O, exist_ok=True); keep = set()
    for t, o in R.items():
        if o and o.get('m'): keep.add(t); s = f'(window.PROBM=window.PROBM||{{}})["{t}"]=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';'; f = f'{O}/{t}.js'; open(f, 'w', encoding='utf8').write(s) if not os.path.exists(f) or open(f, encoding='utf8').read() != s else None
    for f in glob.glob(O + '/*.js'):
        if os.path.basename(f)[:6] not in keep: os.remove(f)
    print('보고서', len(R), '못 읽음(자기자본이 재무 표와 다름)', len(bad), bad[:12], '움직인 줄이 있는 곳', len(keep), '줄', sum(n.values()), dict(n))
def test(d):
    n = b = 0
    for f in sorted(glob.glob((os.environ.get('BM') or H + '/../public/bm') + '/*.js')):
        t = os.path.basename(f)[:6]; s = open(f, encoding='utf8').read(); o = json.loads(s[s.index(']=') + 2:-1]); L = gzip.open(f'{d}/{t}.txt.gz', 'rt', encoding='utf8', errors='ignore').read().split('\n')
        if o['no'] not in L[0]: print(t, '다른 보고서'); b += 1; continue
        for m in o['m']:
            n += 1; x = L[m['l']]; V = [abs(num(z) or 0) for z in x.split('|')[1:]]; near = lambda v: v is None or abs(v) < .05 or any(abs(z * u - abs(v)) <= .051 + abs(v) * 1e-6 for z in V for u in U.values())
            if m['k'].split(' (')[0][:4] not in re.sub(r'\s+', ' ', x) and m['k'] != '법인세' or not near(m['a']) or not near(m['b']): b += 1; print(t, m, x[:120]) if b < 12 else None
    print('크게 움직인 줄', n, '떨어짐', b); sys.exit(1 if b else 0)
if __name__ == '__main__': test(sys.argv[2].rstrip('/')) if sys.argv[1] == '--test' else main(sys.argv[1].rstrip('/'))
