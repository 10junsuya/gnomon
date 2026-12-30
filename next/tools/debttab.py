#!/usr/bin/env python3
"""1년 안에 갚을 차입금과 사채, 바로 쓸 수 있는 돈: 표 하나 → tools/debttab.json. 개요(shortdebt.py → P.owe), 상황 장부(projb/ledger.py), 질문과 대본(whyq.py → WHYQ.d)이 모두 이것만 읽는다
{종목: {c 현금과 단기 금융자산, d 갚을 돈, d1 지난해 말, no 접수번호, w 차입금이 아니라 이 이름으로 말해야 하는 줄(단기금융부채: 미지급금이 섞였을 수 있음), m 1이면 '적어도'(속을 모르는 금융부채가 더 있음), D [[이름, 이번, 앞, 원문 줄]], C [같은 꼴]}} 또는 {종목: {x: 못 믿는 까닭}}  (억 원)
뜻: 재무상태표의 유동부채 안에 있는 차입금, 사채, 전환·교환·신주인수권부사채, 기업어음, 유동성장기부채, 비유동 차입금의 유동성 대체 부분. 리스부채, 상환전환우선주, 파생상품, 매입채무는 넣지 않는다
믿는 조건: 유동부채(유동자산) 줄을 나무로 세워 맨 위 줄의 합이 유동부채와 맞을 때만. 이름만으로 빚인지 모르는 줄(금융부채)이 크면 주석에서 나눈 합이 맞을 때만 쓰고, 아니면 금액을 말하지 않는다
python3 debttab.py <보고서 원문 폴더> [-v],  python3 debttab.py --test"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
PATH = H + '/debttab.json'; load = lambda: json.load(open(PATH, encoding='utf8')) if os.path.exists(PATH) else {}
SKIP = re.compile('은행|증권|보험|금융|신탁')   # 리츠는 재무상태표에 유동부채가 있어 읽는다 (신한알파리츠 1조 586억)
nm = lambda s: re.sub(r'\((?:주|주석|\*)[^)]*\)|\s|^\W*(?:(?:[IVX]+|\d+|[가-하]|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+)\s*[.)])?\W*|[.:,]+$', '', re.sub(r'^\s*\(\d+\)|[（]', lambda m: '(' if m[0] == '（' else '', s).replace('）', ')'))
NOT = re.compile(r'리스(?!크)|파생|매입채무|미지급|우선주|계약부채|충당|비금융|보증(?!사채)|예수|선수|이연|확정계약|차입원료|공사채무|초과청구|입회금|할부|전환권(?!조정)|조기상환권|거래일손익')
DEBT = re.compile(r'차입|사채|기업어음|유동성?장기(?:성)?(?:부채|채무)|유동장기부채|유동화채무|전환권조정|상환할증금|신주인수권조정|할인발행차금|장기부채의유동성')
MIX = re.compile(r'차입.*(?:리스|기타금융부채|미지급)|(?:리스|기타금융부채|미지급|매입채무).*(?:차입|유동성장기부채)')
VAGUE = re.compile(r'(?!.*(?:파생|비금융|매입채무|보증))(?:.*금융부채.*|유동성대체|유동성(?:기타)?채무|유동성부채|복합금융부채)')
CASH = re.compile(r'현금및현금성자산|현금및(?:단기)?예치금|현금및현금등가물|현금및단기.*|현금|(?!.*(?:파생|비금융|리스|채권|미수|보증))(?:기타)?(?:유동|단기)?(?:성)?(?:기타)?(?:.*금융(?:상품|자산).*|단기투자자산|단기투자증권|단기금융기관예치금|(?:단기)?금융(?:기관)?예치금(?:\(유동\))?|(?:단기|유동)예치금|단기예금|정기예금|장단기금융상품)')
def unit(s): m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); return Y.U.get(m[1] if m else '원')
def sheets(b, con):
    """재무상태표가 있는 글. 번호가 붙은 곳을 먼저, 그다음 '가. 연결 재무상태표'나 별도 표 (유동부채가 우리 값과 맞아야 쓰인다)"""
    A = [m[0] for m in re.finditer(r'(?ms)^## [^\n]*재무상태표[^\n]*\n.*?(?=^## |\Z)', b) if m[0].count('|') > 40]; p = '## 2-' if con else '## 4-'
    return sorted(A, key=lambda x: (not x.startswith(p), ('연결' in x[:60]) != con))[:4]
def table(m, off=0):
    """재무상태표의 줄 [[이름, 이번, 앞, 원문]] 과 단위"""
    R = []
    for l in m.split('\n')[1:]:
        c = [z.strip() for z in l.split('|')]
        if len(c) < 2 or not c[0]: continue
        w = [0. if z in ('-', '−', '') else Y.num(z) for z in c[1 + off:3 + off]]; w += [0.] * (2 - len(w))
        R.append([nm(c[0]), None if all(z == '' for z in c[1:]) else w[0], w[1] or 0., re.sub(r'\s*\|\s*$', '', l.strip())[:200]])
    return R, unit(m[:900])
class N:
    def __init__(s, r, k=()): s.r, s.k = r, list(k)
def tree(R, tot, lim=200000):
    """줄들을 나무로. 맨 위 줄의 합이 tot 와 맞는 것 하나. 부모 줄 뒤에 자식들이 이어지고 그 합이 부모와 같다"""
    R = [r for r in R if r[1] is not None]; n = len(R); V = [r[1] for r in R]; cnt = [0]; tol = lambda k: 1.01 + .6 * k
    memo = {}
    def kids(i, end):
        """i 를 부모로 볼 때 자식이 끝나는 자리들"""
        if (i, end) in memo: return memo[i, end]
        out = []
        if V[i]:
            s, j = 0., i + 1
            while j < end and j - i < 40:
                s += V[j]; j += 1
                if abs(s - V[i]) <= tol(j - i - 1) and (j - i > 2 or abs(s - V[i]) < .5): out.append(j)
        memo[i, end] = out; return out
    def go(i, end, need, k):
        cnt[0] += 1
        if cnt[0] > lim: return None
        if i == end: return [] if abs(need) <= tol(k) else None
        for j in kids(i, end):          # 자식이 있는 쪽을 먼저
            z = go(j, end, need - V[i], k + 1)
            if z is not None: return [N(R[i], [N(r) for r in R[i + 1:j]])] + z
        z = go(i + 1, end, need - V[i], k + 1); return None if z is None else [N(R[i])] + z
    return go(0, n, tot, 0)
def block(R, w, tot):
    """유동부채 또는 유동자산의 나무. tot 은 우리 재무 자료의 값(억 원 → 원문 단위)"""
    T = [i for i, r in enumerate(R) if re.fullmatch(rf'(?:총)?유동{w}(?:합계|총계|계|소계)?', r[0]) and r[1] is not None and abs(r[1] - tot) <= max(2, abs(tot) * .01)]
    H0 = [i for i, r in enumerate(R) if re.fullmatch(rf'유동{w}(?:\[.*)?', r[0])]; END = re.compile(rf'(?:총)?비유동(?:성)?(?:자산|부채)(?:합계|총계|계|소계)?$|부채(?:총계|합계|와)|자산(?:총계|합계)|자본|(?:총)?유동(?:자산|부채)(?:합계|총계|계|소계)?$|(?:총)?부채$')
    for i in dict.fromkeys(T + H0):
        val = R[T[0]][1] if T else None
        if val is None: continue
        j = i + 1
        while j < len(R) and not END.match(R[j][0]): j += 1
        for e in (j, *range(j - 1, max(i + 1, j - 4), -1)):
            z = tree(R[i + 1:e], val)
            if z and len([r for r in R[i + 1:e] if r[1]]) > 1: return z, val
    for i in T:      # 합계 줄이 끝에 오는 표
        j = i - 1
        while j >= 0 and not END.match(R[j][0]): j -= 1
        z = tree(R[j + 1:i], R[i][1])
        if z and i - j > 2: return z, R[i][1]
    return None, None
def pick(T, on, off, vague=None):
    """나무에서 고른 줄, 뜻을 모르는 줄"""
    A, Q = [], []
    for x in T:
        n = x.r[0]
        if x.k and (vague and (vague.fullmatch(n) or MIX.search(n)) or not on(n)): a, q = pick(x.k, on, off, vague); A += a; Q += q; continue
        if x.k and any(off.search(k.r[0]) for k in x.k): a, q = pick(x.k, on, off, vague); A += a; Q += q; continue
        if vague and MIX.search(n): Q.append(x.r)
        elif on(n) and not (off and off.search(n)): A.append(x.r)
        elif vague and vague.fullmatch(n): Q.append(x.r)
    return A, Q
isdebt = lambda n: bool(DEBT.search(n))
def split(b, r, u, D):
    """이름만으로 모르는 금융부채 줄의 속: 주석 표의 연달은 줄 가운데 합이 그 줄과 같은 묶음. [빌린 돈의 줄들] 또는 None"""
    want = r[1] * u; uu = u
    if abs(want) < .5: return []
    rows, got = [], None
    def test(rows):
        for w in range(1, 7):
            C = [(n, v[w - 1], l) for n, v, l in rows if len(v) >= w and n and not re.search(r'합계|총계|소계|^계$', n)]
            for i in range(len(C)):
                s = 0
                for j in range(i, min(len(C), i + 14)):
                    s += C[j][1]
                    if j > i and abs(s - want) <= max(.02, 2e-5 * abs(want)): return C[i:j + 1]
        return None
    tag = False
    for l in b.split('\n') + ['']:
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l)
        if ' | ' not in l or m:
            if len(rows) > 1 and any(DEBT.search(n) or re.search('금융부채|미지급|보증금', n) for n, _, _ in rows):
                z = test(rows)
                if z and all(re.search(r'차입|사채|부채|미지급|보증금|예수|어음|리스|장기|배당|채무|기타|우선주|할인|조정|비용|금융', n) for n, _, _ in z): got = z; break
            rows = []; uu = Y.U.get(m[1], uu) if m else uu
            if ' | ' not in l: continue
        c = [z.strip() for z in l.split(' | ')]; k = max([i for i, z in enumerate(c[:4]) if re.search('[가-힣]', z) and Y.num(z) is None] or [0]); v = [0. if z in ('-', '') else Y.num(z) for z in c[k + 1:]]
        if v and None not in v: rows.append((nm(c[k]), [z * uu for z in v], l.strip()[:200]))
    if not got: return None
    return [[n, v / u, 0., l] for n, v, l in got if DEBT.search(n) and not NOT.search(n)] if not any(re.match('장기|비유동', n) and '유동성' not in n[3:] or re.search('이익|손실|이자', n) or VAGUE.fullmatch(n) and abs(v) > .05 * abs(want) and not re.search('기타', n) for n, v, l in got) else None
NOTE = re.compile(r'단기차입금|단기사채|유동성(?:장기)?(?:사채|차입금|장기부채|회사채)|유동성장기차입금|기업어음|유동(?:성)?(?:전환|교환|신주인수권부)사채')
def byname(b, r, u):
    """주석에서 단기차입금, 유동성사채, 유동성장기차입금을 이름으로 찾아 합이 그 줄의 90%에서 100% 사이일 때만 (지역난방공사)"""
    f = {}; uu = u
    for l in b[b.find('재무상태표'):].split('\n'):
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); uu = Y.U.get(m[1], uu) if m else uu; c = [z.strip() for z in l.split('|')]; n = nm(c[0]); v = [z for z in (Y.num(z) for z in c[1:] if z) if z]
        if len(c) > 1 and v and n not in f and NOTE.fullmatch(n): f[n] = [n, v[-1] * uu / u, 0., l.strip()[:200]]
    t = sum(x[1] for x in f.values()); return list(f.values()) if f and .9 * r[1] <= t <= 1.0005 * r[1] else None
NOW, WAS = r'당\s*(?:3\s*)?분기|\(\s*당\s*\)|2026.{0,3}0?9|기\s*(?:3\s*)?분기|당기', r'전\s*(?:기|분기|3\s*분기)|\(\s*전\s*\)|2025'
def note0(b, con, cap):
    """재무상태표에 빚 줄이 없는데 주석에는 9월 말 빚이 있는 곳. {이름: 값(억)} 은 두 표가 같은 값일 때, 'x' 는 있는 것 같지만 값을 못 정할 때, None 은 없음 (에이치피오: 매입채무및기타채무에 묶임)"""
    i = b.find('재무상태표'); b = b[max(i, 0):]
    if con: m = re.search(r'(?m)^## (?:4-|4\. ?재무제표|5\. ?재무제표 ?주석)', b); b = b[:m.start()] if m else b
    A, S, Z, LN, uu, T, pre = collections.defaultdict(collections.Counter), set(), set(), {}, 1e-8, [], ''   # Z: 9월 말 칸이 0이라고 적힌 이름. 그러면 다른 표의 값은 지난해 것이다
    def flush():
        if not T: return
        head = ' '.join(T[:4]); top = pre + ' ' + T[0]
        if re.search('취득일|식별가능|인수한|요약|한도|약정|담보|매각예정', head + pre[-120:]): return
        old = re.search(WAS, top) and not re.search(NOW, top); hd = next((x for x in T[:4] if re.search(NOW, x)), ''); two = hd and re.search(WAS, hd) and re.search(NOW, hd).start() < re.search(WAS, hd).start(); mv = '기초' in head.replace(' ', '') and re.search(r'기\s*말', head)
        for l in T:
            q = [z.strip() for z in l.split('|')]; n = nm(q[0]).replace('합계', '')
            if n in ('기업어음', '단기사채') or not NOTE.fullmatch(n): continue
            w = [0. if z in ('-', '−', '', '0') else Y.num(z) for z in q[1:]]
            while len(w) > 1 and not q[len(w)]: w.pop()
            if not w or None in w: continue
            v = w[-1] if mv else w[0]
            if not v and not old and (any(w) or re.search('당분기말|당3분기말', pre[-60:])): Z.add(n)
            if old or v * uu < 1: continue
            if two and not mv and len(w) in (2, 4, 6): A[n][round(v * uu, 1)] += 1; LN.setdefault((n, round(v * uu, 1)), (round(v * uu, 2), l.strip()[:200]))
            elif len(w) > 1: S.add((n, round(v * uu, 1)))
    for l in b.split('\n') + ['']:
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l)
        if ' | ' in l and not m: T.append(l); continue
        flush(); T = []
        if m: uu = Y.U.get(m[1], uu)
        pre = (pre + ' ' + l)[-160:]
    A = {n: c for n, c in A.items() if n not in Z}; S = {x for x in S if x[0] not in Z}
    if not A and not S: return None
    f = {n: next(iter(c)) for n, c in A.items() if len(c) == 1 and (sum(c.values()) > 1 or any(m == n and abs(x - next(iter(c))) < .11 for m, x in S))}
    return {k: LN[k, v] for k, v in f.items()} if f and set(f) == set(A) and all(n in f for n, _ in S) and sum(f.values()) <= cap * 1.001 else 'x'
MATH = re.compile(r'1\s*년\s*(?:이내|이하|미만)|12\s*개월\s*(?:이내|이하|미만)|3\s*개월|6\s*개월')
PLAIN = re.compile(r'(?:단기)?차입금(?:등|및사채|\(사채포함\))?|차입부채|(?:전환|교환|신주인수권부)?사채|유동(?:성)?.*(?:차입금|사채)')
def sum0(b, con, u0=None):
    """요약재무정보에는 유동부채의 속을 나눠 적은 곳 (대호특수강: 차입금 599억, 사채 80억, 에너토크: 유동성전환사채 29억). 줄의 합이 유동부채와 맞을 때만 {이름: (값, 앞 해, 줄)}"""
    L = b[:40000000].split('\n'); e = next((i for i, l in enumerate(L) if re.match(r'## (?:2-|2\. ?연결 ?재무제표|3\. ?연결)', l)), 0); uu = 1e-8
    for i, l in enumerate(L[:e]):
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); uu = Y.U.get(m[1], uu) if m else uu; c = [z.strip() for z in l.split('|')]
        if len(c) < 3 or not re.fullmatch(r'(?:총)?유동부채', nm(re.sub(r'[\[\]\s]|^\W*(?:[IVXⅠ-Ⅹ]+|\d+)\s*[.)]', '', c[0]))): continue
        t = Y.num(c[1]); D, s, n = {}, 0, 0
        if not t: continue
        for q in L[i + 1:i + 26]:
            k = [z.strip() for z in q.split('|')]; nn = nm(re.sub(r'^\s*\(\d+\)|^\s*[ㆍ·-]', '', k[0]))
            if len(k) < 2 or re.match(r'\W*(?:[IVXⅠ-Ⅹ]+\s*[.)]?)?\s*\W*비\s*유\s*동', k[0]) or re.match('부채', nn): break
            v = 0. if k[1] in ('-', '−', '', '0') else Y.num(k[1])
            if v is None: break
            s += v; n += 1
            if v and isdebt(nn) and not NOT.search(nn): D[k[0].strip()] = (round(v * uu, 2), q.strip()[:200])
        if n > 1 and D and abs(s - t) <= max(3, t * 2e-4): return D
        return None
    return None
def mat0(b, con):
    """재무상태표에 빚 줄이 아예 없는데 만기 표의 9월 말 1년 안 칸에 차입금이 있는 곳 (선익시스템 510억, 에이에프더블류 71억: 매입채무및기타채무에 묶음). 있으면 True"""
    i = b.find('재무상태표'); b = b[max(i, 0):]
    if con: m = re.search(r'(?m)^## (?:4-|4\. ?재무제표|5\. ?재무제표 ?주석)', b); b = b[:m.start()] if m else b
    T, pre, uu, hit, old = [], '', 1e-8, False, False
    for l in b.split('\n') + ['']:
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l)
        if ' | ' in l and not m: T.append(l); continue
        head = ' '.join(T[:3]); tag = re.findall(f'{NOW}|{WAS}', (pre + ' ' + (T[0] if T else ''))[-120:]); old = bool(tag and re.search(WAS, tag[-1]) and not re.search(NOW, tag[-1])) if tag else old
        if T and MATH.search(head) and not old and not re.search('한도|약정|담보|취득일|자산', head + pre[-60:]):
            H = next(([z.strip() for z in x.split('|')] for x in T[:3] if MATH.search(x)), []); J = [j for j, z in enumerate(H) if MATH.search(z) and not re.search('초과|이상|~\\s*[2-9]', z)]
            for q in T:
                c = [z.strip() for z in q.split('|')]
                if not PLAIN.fullmatch(nm(c[0])): continue
                w = [0. if z in ('-', '−', '') else Y.num(z) for z in c]; off = len(c) - len(H)
                if any(0 < j + off < len(w) and (w[j + off] or 0) * uu > 3 for j in J): hit = True
        T = []
        if m: uu = Y.U.get(m[1], uu)
        pre = (pre + ' ' + l)[-160:]
    return hit
def read(b, con, cl, ca):
    w = {'x': '재무상태표를 못 찾음'}
    for m in sheets(b, con):
        for off in (0, 1):
            z = read0(b, m, cl, ca, off)
            if 'x' not in z: return z
            if '속을' not in w['x']: w = z
    return w
def read0(b, m, cl, ca, off):
    R, u = table(m, off)
    if not R or not u: return {'x': '재무상태표를 못 찾음'}
    if not cl or not ca: return {'x': '유동부채나 유동자산이 없음'}
    L, lt = block(R, '부채', cl / u); A, at = block(R, '자산', ca / u)
    if L is None: return {'x': '유동부채 줄의 합이 안 맞음'}
    if A is None: return {'x': '유동자산 줄의 합이 안 맞음'}
    D, Q = pick(L, isdebt, NOT, VAGUE); C, _ = pick(A, lambda n: bool(CASH.fullmatch(n)), re.compile('^$'))
    if not any(r[0].startswith('현금') for r in C): return {'x': '현금 줄이 없음'}
    d = sum(r[1] for r in D); more = []; least = 0; whole = None
    for r in Q:
        if r[1] * u < max(1, .03 * d * u): continue
        if re.search('^기타', r[0]) or re.match(r'\w*기타', r[0]):       # 기타금융부채: 빚 줄이 따로 있으면 미지급금과 보증금이라 보고 더하지 않는다. 빚 줄이 하나도 없을 때만 주석에서 속을 본다
            if D: continue
            z = split(b, r, u, D)
            if z: more += z
            elif z is None and r[1] > .1 * lt: return {'x': '금융부채의 속을 모름'}
            continue
        if re.fullmatch('(?:단기|유동)금융부채', r[0]) and any(re.match('(?:유동)?기타(?:유동|단기)?금융부채', q[0]) for q in Q) and any(re.search('유동성', x[0]) for x in D): z = [[r[0], r[1], r[2], r[3]]]   # 기타금융부채와 유동성장기부채를 따로 적은 표의 단기금융부채는 단기차입금이다 (조이시티)
        else: z = split(b, r, u, D)
        if z is None: z = byname(b, r, u) if not D else None
        if z is None and D and d * u >= 1: least = 1; continue     # 이름이 분명한 빚은 있으니 '적어도'라고 말한다
        if z is None and not any(x[1] for x in D) and re.fullmatch('(?:단기|유동)금융부채', r[0]) and r[1] > .1 * lt: whole = r; continue    # 빚 줄이 이것 하나뿐: 속을 못 나눠도 '단기금융부채'라는 이름 그대로 말한다 (코스맥스)
        if z is None: return {'x': '금융부채의 속을 모름'}
        more += z
    if whole and not more: D = [whole]
    d1 = None if more else sum(r[2] for r in D); D = D + more; d = sum(r[1] for r in D); c = sum(r[1] for r in C)
    if d > lt * 1.0001 + 2 or c > at * 1.0001 + 2 or d < 0: return {'x': '유동부채보다 큼'}
    f = lambda L: [[r[0], round(r[1] * u, 2), round((r[2] or 0) * u, 2), r[3]] for r in L if r[1] or r[2]]
    return {'c': round(c * u, 2), 'd': round(d * u, 2), **({'m': 1} if least else {}), **({'w': whole[0]} if whole and not more else {}), **({'d1': round(d1 * u, 2)} if d1 is not None else {}), 'D': f(D), 'C': f(C)}
def body(t): a = re.split(r'(?m)^=== (.*?) ===$', t); return next(((a[i], a[i + 1]) for i in range(1, len(a), 2) if '2026.09' in a[i]), ('', ''))
def main(IN):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; K = P['cols']; i3 = P['Q'].index('2026Q3'); out = {}; st = collections.Counter()
    for t, v in P['co'].items():
        f = f'{IN}/{t}.txt.gz'; r = v[7][i3 - v[6]] if v[7] and 0 <= i3 - v[6] < len(v[7]) else None
        if not r or not os.path.exists(f) or SKIP.search(v[2]): continue
        h, b = body(gzip.open(f, 'rt', errors='replace').read()); z = read(b, v[3] == '연결', r[K.index('cl')], r[K.index('ca')]); n = re.search(r'rcpNo=(\d{14})', h)
        if z.get('d') == 0 and not any(NOTE.fullmatch(nm(l.split('|')[0])) for m in sheets(b, v[3] == '연결')[:1] for l in m.split('\n') if '|' in l):   # 재무상태표에 빚 줄이 있고 0이면 정말 0
            q = note0(b, v[3] == '연결', r[K.index('cl')] or 0)
            if q == 'x': z = {'x': '주석에는 빌린 돈이 있는데 재무상태표에 줄이 없음'}
            elif q: z = {**z, 'd': round(sum(x for x, _ in q.values()), 2), 'D': [[f'{k} (주석)', x, 0., l] for k, (x, l) in q.items()]}; z.pop('d1', None)
            elif not any(isdebt(nm(l.split('|')[0])) for m in sheets(b, v[3] == '연결')[:1] for l in m.split('\n') if '|' in l):   # 재무상태표에 차입금이나 사채라는 줄이 하나도 없다
                q = sum0(b, v[3] == '연결')
                if q and sum(x for x, _ in q.values()) <= (r[K.index('cl')] or 0): z = {**z, 'd': round(sum(x for x, _ in q.values()), 2), 'D': [[f'{k} (요약표)', x, 0., l] for k, (x, l) in q.items()]}; z.pop('d1', None)
                elif mat0(b, v[3] == '연결'): z = {'x': '만기 표에는 1년 안에 갚을 차입금이 있는데 재무상태표에 줄이 없음'}
        if 'x' not in z: z['no'] = n and n[1]
        out[t] = z; st[z.get('x', '읽음')] += 1; st['빚 있음'] += z.get('d', 0) > 0
    json.dump(out, open(PATH, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('갚을 빚 표', dict(st)); return out
if __name__ == '__main__' and '--test' not in sys.argv: main(next((a for a in sys.argv[1:] if a[0] != '-'), '/tmp/qkr/quarter-kr'))
