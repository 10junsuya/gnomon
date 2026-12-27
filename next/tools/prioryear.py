#!/usr/bin/env python3
"""회사가 보고서에 다시 적은 "앞 해" 값을 읽는다 → tools/prior-year.json. prokr.py 가 이것을 public/prokr.js 의 re 칸으로 바꾼다.
python3 prioryear.py [사업보고서 글 폴더] [분기보고서 글 폴더]
사업보고서 2023~2025년 '이사의 경영진단' 표와, 분기보고서 폴더(250곳)의 손익계산서와 재무상태표에서 올해 칸과 앞 해 칸을 함께 읽는다.
표를 믿는 조건: ① 올해 칸이 우리가 가진 그해 값(석 달 넷의 합, 분기 말)과 0.2% 안에서 같은 줄이 있음(연결인지 별도인지, 단위가 무엇인지를 이것으로 가림)
② 앞 해 칸은 같은 줄의 증감 칸과 셈이 맞거나, 머리줄이 두 해를 차례로 적었거나, 같은 표의 다른 줄 앞 해 칸이 우리 앞 해 값과 맞음
표끼리 서로 다르면 버린다. 까닭은 적지 않는다."""
import gzip, json, os, re, sys, glob, collections
H = os.path.dirname(os.path.abspath(__file__))
IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni']; BS = ['assets', 'ca', 'cash', 'ar', 'inv', 'ppe', 'liab', 'cl', 'eq']
PAT = {'rev': r'(매출액|매출|영업수익|수익\(매출액\)|매출액\(영업수익\)|영업수익\(매출액\)|매출및지분법손익|매출액및지분법손익|수익|매출및영업수익|매출\(영업수익\)|수익\(매출\)|매출액\(수익\)|총매출액|매출액합계)', 'cogs': r'(매출원가|영업원가)', 'gp': r'매출총(이익|손익|손실)(\(손실\))?', 'sga': r'(판매비와관리비|판매비및관리비|판매비와일반관리비|판매관리비|판관비)', 'op': r'영업(이익|손익|손실)(\(손실\)|\(손익\)|\(이익\)|\(영업손실\))?',
       'ni': r'(당기|분기|반기|당분기|연결당기|연결분기|당\(분\)기|분기\(당기\)|당기\(분기\)|연결)순(이익|손익|손실)(\(손실\)|\(손익\)|\(이익\)|\(순손실\)|\(당기순손실\))?',
       'assets': r'자산(총계|합계|총액)', 'ca': r'\[?유동자산(합계|계)?\]?', 'cash': r'현금(및|과)현금성자산', 'inv': r'(유동)?재고자산', 'liab': r'부채(총계|합계|총액)', 'cl': r'\[?유동부채(합계|계)?\]?', 'eq': r'자본(총계|합계|총액)', 'ar': r'매출채권', 'ppe': r'유형자산'}
PAT = {k: re.compile(v + '$') for k, v in PAT.items()}; U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1, '십억원': 10}
def num(s):
    s = s.strip().replace(',', ''); m = re.fullmatch(r'[(\-−△▲ ]*(\d+(?:\.\d+)?)\)?', s); return None if not m else -float(m[1]) if re.match(r'[(\-−△▲]', s) else float(m[1])
def pct(s): m = re.fullmatch(r'[(\-−△▲ ]*(\d[\d,]*(?:\.\d+)?) ?%?\)?', s.strip()); return float(m[1].replace(',', '')) if m else None
name = lambda s: re.sub(r'\s|^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+[.)]|\((?:주|주석|\*)[^)]*\)|\*+$', '', s)
near = lambda a, b, r=.002, f=.6: a is not None and b is not None and abs(a - b) <= max(f, abs(b) * r)
def two(h):
    """머리줄이 올해, 앞 해 차례인가"""
    c = [re.sub(r'\s', '', x) for x in h.split('|')][1:3]
    if len(c) < 2: return False
    a, b = c; n = lambda x: (lambda m: int(m[1]) if m else None)(re.search(r'제?(\d+)(?:\(?[당전]\)?)?기', x)); y = lambda x: (lambda m: int(m[1]) if m else None)(re.search(r'(20\d\d)', x))
    return (y(a) and y(b) and y(a) - y(b) == 1) or (n(a) and n(b) and n(a) - n(b) == 1) or (a.startswith('당') and b.startswith('전') and '전전' not in b)
def tables(m):
    T, cur = [], []
    for l in m.split('\n') + ['']:
        if ' | ' in l: cur.append(l)
        elif cur: T.append(cur); cur = []
    return T
def mdna(m, S, P0):
    """{칸: (올해, 앞 해)}. S 우리 그해 값, P0 우리 앞 해 값"""
    got = collections.defaultdict(list)
    for t in tables(m):
        R, hd, best = [], False, None
        for l in t:
            p = [x.strip() for x in l.split(' | ')]; n = name(p[0]); k = next((k for k, r in PAT.items() if r.match(n)), None); hd = hd or bool(two(l))
            if k and len(p) > 2 and k not in [r[0] for r in R]:
                v = [num(x) for x in p[1:3]]
                if None not in v: R.append((k, v, [num(x) for x in p[3:]], [pct(x) for x in p[3:]], any(re.fullmatch(r'\d{1,3}(\.\d+)?%?', x.strip()) and '%' in x for x in p[1:3])))
        for sc in U.values():
            hit = [r for r in R if S.get(r[0]) is not None and abs(S[r[0]]) > 5 and near(r[1][0] * sc, S[r[0]], .002, .06)]
            if hit and (best is None or len(hit) > len(best[1])): best = (sc, hit)
        if not best: continue
        sc, hit = best; ok1 = [r for r in R if P0.get(r[0]) is not None and abs(P0[r[0]]) > 5 and near(r[1][1] * sc, P0[r[0]], .002, .06)]
        for r in R:
            k, (a, b), nx, px, sh = r
            if sh or (b == 0 and a) or a == b and a: continue
            d = a - b; row = any(x is not None and d and abs(abs(x) - abs(d)) <= max(1.5, abs(d) * 1e-4) for x in nx) or (b and d and any(x is not None and x >= 1 and abs(x - abs(d / b * 100)) <= .11 for x in px))
            if not (row or hd or [z for z in ok1 if z[0] != k]): continue
            if r in hit: got[k].append((a * sc, b * sc, 1, bool(row)))
            elif k in ('rev', 'cogs', 'gp', 'op', 'ni') and [h for h in hit if h[0] in IS] and S.get(k) and .5 < a * sc / S[k] < 1.6 and (row or hd): got[k].append((a * sc, b * sc, 0, bool(row)))
    out = {}
    for k, L in got.items():
        L = [x for x in L if x[2]] or L; B = [x[1] for x in L]
        if any(near(b, P0.get(k), .002, .06) for b in B) and P0.get(k) is not None: out[k] = [round(L[0][0], 2), round(P0[k], 2)]; continue   # 한 표라도 우리 앞 해 값과 같으면 다시 적은 것이 아니다
        if max(B) - min(B) <= max(.6, abs(B[0]) * .003): out[k] = [round(L[0][0], 2), round(B[0], 2)]
    return out
def filing(t, con):
    """분기보고서 글: {'Q3': {칸: [석 달, 누적, 앞 석 달, 앞 누적] 또는 [이번 말, 지난해 말]}, 'FY': …}"""
    R, no = {}, {}; p = '2' if con else '4'; a = re.split(r'(?m)^=== (.*?) ===$', t)
    for h, b in [(a[i], a[i + 1]) for i in range(1, len(a), 2)]:
        q = 'Q3' if '2026.09' in h else 'FY' if '2025.12' in h else None
        if not q or q in R: continue
        o = R[q] = {}; m = re.search(r'rcpNo=(\d{14})', h); no[q] = m and m[1]; X = list(re.finditer(r'(?m)^## (.*)$', b))
        for i, x in enumerate(X):
            KS = BS if re.search(rf'^{p}-\d+\. .*재무상태표', x[1]) else IS if re.search(rf'^{p}-\d+\. .*손익계산서', x[1]) else None
            if not KS: continue
            s = b[x.end():X[i + 1].start() if i + 1 < len(X) else len(b)]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); sc = U.get(u[1] if u else '원')
            if sc is None: continue
            for l in s.split('\n'):
                c = [z.strip() for z in l.split(' | ')]; n = name(c[0]); v = [num(z) for z in c[1:]]
                if len(c) < 2 or all(z is None for z in v) or any(re.fullmatch(r'\d{1,2}(,\d{1,2})+', z) for z in c[1:2]): continue
                for k in KS:
                    if k not in o and PAT[k].match(n): o[k] = [None if z is None else round(z * sc, 2) for z in v]; break
    return R, no
def main(BK, FL):
    s = open(H + '/../public/prokr.js').read(); J = json.loads(s[s.index('{'):s.rindex('}') + 1]); P, Q, C = J['co'], J['Q'], {k: i for i, k in enumerate(J['cols'])}; old = J.get('re', {})
    out, st = {}, collections.Counter(); FY = J.get('fy', {})
    for c, x in P.items():
        if c in FY or c in J.get('cur', {}): continue   # 결산 달이 다르면 한 해와 아홉 달의 뜻이 달라요. 이 표는 12월 결산만 (fiscal.py)
        at = lambda q: (lambda i: x[7][i] if 0 <= i < len(x[7]) else None)(Q.index(q) - x[6]) if q in Q else None; raw = old.get(c, {}).get('e', {})   # 앞서 바꾼 잔액은 처음 값으로 되돌려 견준다(다시 돌려도 같은 답)
        def year(y):
            o = {}
            for k in IS:
                v = [(at(f'{y}Q{i}') or [None] * 18)[C[k]] for i in (1, 2, 3, 4)]; o[k] = old.get(c, {}).get('y', {}).get(str(y), {}).get(k) or (None if None in v else sum(v))
            r = at(f'{y}Q4'); [o.__setitem__(k, raw.get(f'{y}Q4', {}).get(k, r[C[k]]) if r else None) for k in BS]; return o
        z = {}
        f = f'{BK}/{c}.json.gz'
        if os.path.exists(f):
            d = json.load(gzip.open(f))['reports']
            for y in (2023, 2024, 2025):
                m = d.get(str(y), {}).get('mdna')
                if m:
                    r = mdna(m, year(y), year(y - 1))
                    if r: z[str(y)] = r; st[y] += 1
        f = f'{FL}/{c}.txt.gz'
        if os.path.exists(f):
            R, no = filing(gzip.open(f, 'rt', errors='replace').read(), x[3] == '연결'); w = {k: v for k, v in R.get('Q3', {}).items() if (len(v) >= 4 if k in IS else len(v) >= 2) and None not in v[:4 if k in IS else 2]}
            r3 = at('2026Q3')
            for k in ('cogs', 'sga'):   # 비용을 괄호로 적은 회사: 우리 값과 부호를 맞춰요
                if k in w and r3 and (r3[C[k]] or 0) > 0 > w[k][0]: w[k] = [-z_ for z_ in w[k]]
            for k, v in R.get('FY', {}).items():
                if len(v) >= 2 and v[0] is not None and v[1] is not None: z.setdefault('2025', {})[k] = v[:2]
            if w: z['q3'] = {k: v[:4 if k in IS else 2] for k, v in w.items()}; z['no'] = no['Q3']; st['q3'] += 1
        if z: out[c] = z
    json.dump(out, open(H + '/prior-year.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('회사', len(out), dict(st), '칸', {y: collections.Counter(k for z in out.values() for k in z.get(y, {}) if y in z).most_common(6) for y in ('2023', '2024', '2025')})
def sure4(z, g):
    """최근 1년 = 올해 아홉 달(새로 적은 누계) + 지난해 4분기. 지난해 1년에서 이번 보고서의 지난해 아홉 달을 뺀 것이 우리 4분기와 같을 때만: 두 기준이 섞이지 않은 것이 확인된 곳. re 의 m"""
    o = {}
    for k, v in z.get('q3', {}).items():
        if k not in IS or len(v) < 4: continue
        q4, Y = g('2025Q4', k), z.get('2025', {}).get(k); a3, a9, b3, b9 = v[:4]; n5 = [g(f'2025Q{i}', k) for i in (1, 2, 3)]; m3 = g('2026Q3', k)
        if q4 is None or m3 is None or abs(a3 - m3) > max(1, abs(m3) * .005): continue
        full5 = Y[0] if Y else None if None in n5 else sum(n5) + q4
        if full5 is not None and abs(full5 - b9 - q4) <= max(1, abs(q4) * .01): o[k] = round(a9 + q4, 1)
    return o
def gross(Y, S1, S0, q3, n9):
    """사업보고서 글의 매출이 부문끼리 판 것을 빼기 전 합인가: 두 해 모두 같은 비율로 크고, 이번 보고서의 지난해 아홉 달은 우리 값과 같다 (롯데웰푸드)"""
    if not Y or None in (S1, S0) or None in n9 or not q3 or len(q3) < 4 or min(S1, S0) <= 0: return False
    a, b = Y[0] / S1, Y[1] / S0; return a > 1.02 and b > 1.02 and abs(a / b - 1) < .03 and abs(q3[3] - sum(n9)) <= .005 * sum(n9)
def fill4(co, Q, cols, path, re_, was):
    """비어 있는 최근 1년(손익)을 보고서 숫자로 채운다: 지난해 한 해 - 지난해 1~9월(이번 보고서의 앞 해 칸) + 올해 1~9월. 답은 re 의 m.
    지난해 한 해가 이번 보고서와 같은 기준임을 확인한 곳만. ① 지난해 4분기가 (한 해 - 아홉 달)과 같다 ② 아홉 달을 다시 적지 않았다
    ③ 사업보고서가 이미 그 앞 해(2024년)를 같은 쪽으로 같은 만큼 다시 적었다: 새 기준이 사업보고서 때 들어왔다. 올해 들어 다시 적은 곳(한화, 카카오)은 한 해가 옛 기준이라 채우지 않는다"""
    if not os.path.exists(path): return {}
    C = {k: i for i, k in enumerate(cols)}; got = {}
    for c, z in json.load(open(path)).items():
        if c not in co or 'q3' not in z: continue
        R, s0 = co[c][7], co[c][6]; g = lambda q, k: (lambda i: R[i][C[k]] if 0 <= i < len(R) and R[i] else None)(Q.index(q) - s0); r = re_.get(c, {}); W = was.get(c) or {}; T = z['q3']; Y = z.get('2025', {})
        S = lambda y, k, n=4: (lambda v: None if None in v else sum(v))([g(f'{y}Q{i}', k) for i in range(1, n + 1)])
        def dif(k):   # (사업보고서가 2024년을 바꾼 비율, 이번 보고서가 지난해 아홉 달을 바꾼 비율)
            a, b = S(2024, k), S(2025, k, 3); return None if not a or not b or len(T.get(k) or []) < 4 or k not in Y else ((Y[k][1] - a) / abs(a), (T[k][3] - b) / abs(b))
        D = {k: dif(k) for k in ('rev', 'op')}; same = lambda d: d and min(abs(d[0]), abs(d[1])) > .005 and .5 <= d[1] / d[0] <= 2; still = lambda d: not d or max(abs(d[0]), abs(d[1])) <= .01
        rev = Y.get('rev') and T.get('rev'); lone = lambda k: S(2024, k) is not None and S(2025, k, 3) is not None
        proof = same(D['rev']) or still(D['rev']) and same(D['op'])
        if gross(Y.get('rev'), S(2025, 'rev'), S(2024, 'rev'), T.get('rev'), [g(f'2025Q{i}', 'rev') for i in (1, 2, 3)]): Y = {k: v for k, v in Y.items() if k != 'rev'}
        for k in IS:
            if k in r.get('m', {}) or len(T.get(k) or []) < 4: continue
            a3, a9, b3, b9 = T[k][:4]; m3 = g('2026Q3', k); q4 = g('2025Q4', k); n9 = S(2025, k, 3); last = [g(q, k) for q in ('2025Q4', '2026Q1', '2026Q2', '2026Q3')]
            blank = None in last or k in r.get('h', []) or k in r.get('l', []) or r.get('y', {}).get('2025', {}).get(k) is not None and not (W.get('y') or k in r.get('q4', []))
            if not blank or m3 is None or abs(a3 - m3) > max(1, abs(m3) * .005): continue
            y = Y.get(k); n4 = y[0] - b9 if y else None; v = why = None; tol = max(1, .005 * abs(b9))
            if n4 is not None and q4 is not None and abs(n4 - q4) <= max(1, abs(q4) * .01): v, why = n4, 1
            elif n4 is not None and n9 is not None and abs(b9 - n9) <= tol and (S(2024, k) is None or abs(y[1] - S(2024, k)) <= max(1, .005 * abs(y[1]))) and (q4 is None or abs(n4 - q4) <= max(1, .15 * abs(q4))): v, why = n4, 2
            elif n4 is None and q4 is not None and n9 is not None and abs(b9 - n9) <= tol and None in last: v, why = q4, 2
            elif n4 is not None and proof: v, why = n4, 3
            if v is None or k == 'rev' and not .4 < v / (b9 / 3 or 1) < 2.5 or k in ('cogs', 'sga') and v < 0: continue
            re_.setdefault(c, {}).setdefault('m', {})[k] = round(a9 + v, 1); got.setdefault(c, {})[k] = why
        m = re_.get(c, {}).get('m', {}); ok = lambda a, b, d: None in (m.get(a), m.get(b), m.get(d)) or abs(m[a] - m[b] - m[d]) <= max(2, .003 * abs(m[a]))   # 셈이 안 맞으면 새로 채운 것을 거둔다
        for tr in (('rev', 'cogs', 'gp'), ('gp', 'sga', 'op')):
            if c in got and not ok(*tr): [(m.pop(k), got[c].pop(k)) for k in tr if k in got[c]]
        if c in got and not got[c]: del got[c]
        if c in re_ and not m: re_[c].pop('m', 0)
        if c in re_ and not re_[c]: del re_[c]
    return got
def quart4(co, Q, cols, path, re_, got, src, was):
    """4분기는 한 해에서 앞 아홉 달을 뺀 값이라 둘의 기준이 같아야 한다. 고친 것 [(종목, 분기, 칸, 앞 값, 새 값, 까닭)]
    ① 사업보고서가 새 기준임을 확인한 곳(fill4 의 ③): 새 기준의 아홉 달을 뺀다 ② 총이익 - 판관비 - 영업이익이 앞 세 분기에서 어긋난 만큼 4분기에서 거꾸로 어긋나면 판관비의 기준이 바뀐 것(대웅제약): 새 기준 아홉 달을 알면 그것으로, 모르면 비운다
    ③ 지난해 아홉 달 영업현금흐름을 다시 적은 곳은 4분기 현금흐름을 비운다"""
    C = {k: i for i, k in enumerate(cols)}; Z = json.load(open(path)) if os.path.exists(path) else {}; log = []; r1 = lambda v: round(v, 1) if abs(v) < 1000 else round(v)
    for c, v in co.items():
        at = lambda q: (lambda i: v[7][i] if 0 <= i < len(v[7]) else None)(Q.index(q) - v[6]); z = Z.get(c, {}); Y, T = z.get('2025', {}), z.get('q3', {})
        def put(q, k, x, w):
            r = at(q); o = r[C[k]]; x = None if x is None else r1(x)
            if o != x: r[C[k]] = x; log.append((c, q, k, o, x, w))
        def new(k):   # 새 기준의 4분기
            return Y[k][0] - T[k][3] if k in Y and len(T.get(k) or []) > 3 else None
        r = at('2025Q4'); K = [k for k, w in got.get(c, {}).items() if w == 3]
        if r and K:
            for k in K:
                if new(k) is not None and r[C[k]] is not None: put('2025Q4', k, new(k), 22); re_.setdefault(c, {}).setdefault('y', {}).setdefault('2025', {})[k] = r1(Y[k][0])
            if {'rev', 'op'} & set(K) and was.get(c, {}).get('cut') == '2025Q4': was[c]['cut'] = '2025Q3'   # 4분기부터 새 기준
            a, b, g, s, o = (r[C[k]] for k in ('rev', 'cogs', 'gp', 'sga', 'op')); far = lambda x, y: abs(x - y) > max(2, .004 * abs(x))
            if None not in (a, b, g) and far(a - b, g): put('2025Q4', 'cogs' if 'cogs' not in K else 'gp', a - g if 'cogs' not in K else a - b, 22); g = r[C['gp']]
        for y in range(2021, 2026):
            R4 = [at(f'{y}Q{i}') for i in (1, 2, 3, 4)]
            if not all(R4): continue
            d = [None if None in (x[C['gp']], x[C['sga']], x[C['op']]) else x[C['gp']] - x[C['sga']] - x[C['op']] for x in R4]
            if None in d: continue
            a = sum(d[:3]); q = f'{y}Q4'; g = R4[3][C['gp']]
            if a * d[3] < 0 and abs(d[3]) > max(5, .02 * abs(g)) and abs(a + d[3]) < .15 * abs(d[3]):
                x = new('sga') if y == 2025 else None; ok = x is not None and abs(g - x - R4[3][C['op']]) <= max(3, .01 * abs(g)); put(q, 'sga', x if ok else None, 22 if ok else 23)
                if ok: re_.setdefault(c, {}).setdefault('y', {}).setdefault('2025', {})['sga'] = r1(Y['sga'][0])
        N = ((src.get(c) or {}).get(v[3]) or {}).get('cfo') or {}; n9 = [None if not at(f'2025Q{i}') else at(f'2025Q{i}')[C['cfo']] for i in (1, 2, 3)]; h9 = [None if not at(f'2026Q{i}') else at(f'2026Q{i}')[C['cfo']] for i in (1, 2, 3)]
        if r and r[C['cfo']] is not None and None not in n9 + h9 and '2025N' in N and '2026N' in N and abs(N['2026N'] / 1e8 - sum(h9)) <= max(1, .01 * abs(sum(h9))):
            e = abs(N['2025N'] / 1e8 - sum(n9))
            if e > max(10, .1 * abs(r[C['cfo']])): put('2025Q4', 'cfo', None, 24)
    return log
def nine(co, Q, cols, path, re_, was):
    """1년 전과 견주는 값은 이번 보고서의 앞 해 칸이 자다. ① 1년 전 석 달이 화면의 견줄 값과 다르면 was 를 보고서 값으로 ② 1~9월 누적(올해, 지난해)이 분기 셋을 더한 값과 다르면 n9[종목] = {칸: [올해, 지난해]}
    ③ 올해 상반기도 옛 기준이면 새 기준은 3분기부터라, 표시(cut)를 2분기 뒤로 옮긴다"""
    if not os.path.exists(path): return {}, 0
    C = {k: i for i, k in enumerate(cols)}; out, fixed = {}, 0; r1 = lambda v: round(v, 3) if abs(v) < 10 else (lambda z: z if abs(z * 10) % 10 != 5 else round(v, 3))(round(v, 1)) if abs(v) < 1000 else int(v + (.5 if v > 0 else -.5)); see = lambda x: round(x, 1) if abs(x) < 10 else int(x + (.5 if x > 0 else -.5))
    for c, z in json.load(open(path)).items():
        if c not in co or 'q3' not in z: continue
        R, s0 = co[c][7], co[c][6]; g = lambda q, k: (lambda i: R[i][C[k]] if 0 <= i < len(R) and R[i] else None)(Q.index(q) - s0); w = was.get(c); b = re_.get(c, {})
        for k in IS:
            v = z['q3'].get(k)
            if not v or len(v) < 4 or g('2026Q3', k) is None or abs(g('2026Q3', k) - v[0]) > max(1, abs(v[0]) * .005): continue
            a3, a9, b3, b9 = v[:4]; hid = k in b.get('b', {}).get('2026', []) and k not in b.get('t3', []) and not (w and w['v'][C[k]] is not None); y = w['v'][C[k]] if w and w['q'] == '2025Q3' and w['v'][C[k]] is not None else g('2025Q3', k)
            i5 = Q.index('2025Q3') - s0
            if not hid and y is not None and .06 < abs(y - b3) <= max(.6, abs(b3) * .005) and see(y) != see(b3) and not (w and (w['say'] or w['v'][C[k]] is not None)) and 0 <= i5 < len(R): R[i5][C[k]] = r1(b3); fixed += 1; y = R[i5][C[k]]   # 조금만 고쳐 적어 화면의 숫자만 1 다른 칸은 표의 칸을 이번 보고서 값으로
            if hid or y is None or abs(y - b3) > max(.6, abs(b3) * .005) or abs(y - b3) > .06 and see(y) != see(b3):   # 뒤: 차이는 작아도 화면에 다른 숫자로 보이는 칸 (대산F&B 35억과 36억)
                if not w: w = was[c] = {'q': '2025Q3', 'v': [None] * len(cols), 'no': z.get('no'), 'say': 0, 'cut': '2025Q4'}
                if w['q'] == '2025Q3': w['v'][C[k]] = r1(b3); fixed += 1; w['say'] = int(w['say'] or k in ('rev', 'op', 'ni') and y is not None and abs(b3 - y) >= max(1, abs(y) * .01))
            far = lambda y, t: (lambda L: None in L or round(sum(L)) != round(t) or abs(sum(L) - t) > .06 and abs(t) < 10)([g(f'{y}Q{i}', k) for i in (1, 2, 3)])
            if far(2026, a9) or far(2025, b9): out.setdefault(c, {})[k] = [r1(a9), r1(b9)]
        if w and w['say'] and w['q'] == '2025Q3':   # 다시 적은 회사는 빈 칸을 '모름'으로 읽으므로, 처음 낸 값과 같은 칸도 보고서 값으로 적어 둔다
            for k in IS:
                v = z['q3'].get(k)
                if v and len(v) > 3 and w['v'][C[k]] is None and g('2026Q3', k) is not None and abs(g('2026Q3', k) - v[0]) <= max(1, abs(v[0]) * .005): w['v'][C[k]] = r1(v[2])
        if w and w['say'] and {'rev', 'op'} & set(b.get('h', [])) and w['cut'] == '2025Q4': w['cut'] = '2026Q2'
    return out, fixed
def effects(co, Q, cols, path, was):
    """읽은 값을 화면이 쓸 모양으로. co 를 고친다(깨진 4분기를 비우고, 지난해 말 잔액을 다시 적은 값으로). 돌려주는 것 re[종목코드] =
    a: {해: {칸: 앞 해 값}} 연간 증감이 견줄 값, y: {해: {칸: 1년 값}} 분기를 더한 값과 다른 해의 보고서 값, b: {해: [칸]} 그해 분기를 1년 전과 견줄 수 없는 칸,
    h: [칸] 올해 상반기를 다시 적어 2분기와 3분기, 최근 1년의 합이 이어지지 않는 칸, l: [칸] 지난해 아홉 달을 다시 적어 지난해 4분기의 기준을 모르는 칸(최근 1년을 비움), q4: [칸] 지난해 4분기가 새 기준임을 확인한 칸, t3: [칸] 우리가 가진 지난해 3분기가 다시 적은 값과 같음을 확인한 칸, e: {분기: {칸: 옛 값}} 바꾼 잔액"""
    if not os.path.exists(path): return {}, collections.Counter()
    Z = json.load(open(path)); C = {k: i for i, k in enumerate(cols)}; re_, st = {}, collections.Counter(); far = lambda a, b, r=.003: abs(a - b) > max(1, abs(b) * r); r1 = lambda v: round(v, 3) if abs(v) < 10 else round(v, 1) if abs(v) < 1000 else round(v)
    for c, z in Z.items():
        if c not in co: continue
        R, s0 = co[c][7], co[c][6]; at = lambda q: (lambda i: R[i] if 0 <= i < len(R) else None)(Q.index(q) - s0) if q in Q else None; g = lambda q, k: (at(q) or [None] * 18)[C[k]]
        full = lambda y, k: (lambda v: None if None in v else sum(v))([g(f'{y}Q{i}', k) for i in (1, 2, 3, 4)]); o = {'a': {}, 'y': {}, 'b': {}, 'h': [], 'l': [], 'q4': [], 't3': [], 'e': {}}; W = was.get(c)
        for y in ('2023', '2024', '2025'):
            t = {k: v for k, v in z.get(y, {}).items() if k in IS}; p = str(int(y) - 1); a, b = {}, []
            if gross(t.get('rev'), full(y, 'rev'), full(p, 'rev'), z.get('q3', {}).get('rev'), [g(f'2025Q{i}', 'rev') for i in (1, 2, 3)]): t = {k: v for k, v in t.items() if k != 'rev'}; z['2025'].pop('rev', 0); st['부문끼리 판 것이 든 매출이라 버림'] += 1
            for k, (v, w) in t.items():
                S0, S1 = full(p, k), full(y, k); old = o['y'].get(p, {}).get(k)
                if S1 is not None and far(v, S1, .005) or W and W.get('y') and W['q'][:4] == y: o['y'].setdefault(y, {})[k] = r1(v)
                if S0 is None: a[k] = r1(w); continue
                if k in ('rev', 'cogs', 'gp', 'sga') and S0 > 0 and not .1 < w / S0 < 4: continue
                if far(w, old if old is not None else S0): a[k] = r1(w)
                elif W and W['say'] and W['q'][:4] == y: a[k] = r1(w)
                if far(w, S0, .01): b.append(k)
            if 'rev' in b or 'cogs' in b: b += [k for k in ('rev', 'cogs', 'gp', 'sga', 'op') if k not in b and (k not in t or k in ('cogs', 'gp', 'sga') and k not in a)]
            if o['y'].get(y): b += [k for k in o['y'][y] if k not in b and (full(y, k) is None or far(o['y'][y][k], full(y, k), .01))]
            # 4분기 = 1년(새 기준) - 9개월(옛 기준) 으로 깨진 곳: 옛 기준의 몫을 되돌리면 앞뒤 분기와 훨씬 잘 이어질 때만 비운다
            q4, n9 = at(y + 'Q4'), [g(f'{y}Q{i}', 'rev') for i in (1, 2, 3)]; q1 = g(f'{int(y) + 1}Q1', 'rev')
            if 'rev' in a and 'rev' in t and q4 and q4[C['rev']] is not None and None not in n9 and full(p, 'rev') and not (W and W.get('y') and W['q'][:4] == y):
                d = sum(n9) * (1 - a['rev'] / full(p, 'rev')); ref = (n9[2] + q1) / 2 if q1 else n9[2]
                if ref > 0:
                    e0, e1 = abs(q4[C['rev']] / ref - 1), abs((q4[C['rev']] + d) / ref - 1)
                    if e0 > .1 and e1 < e0 / 2:
                        for k in ('rev', 'cogs', 'gp', 'sga', 'op'):
                            S = full(y, k)
                            if q4[C[k]] is None: continue
                            if k in t or S is not None: o['y'].setdefault(y, {}).setdefault(k, r1(t[k][0] if k in t else S))
                            q4[C[k]] = None; st['비운 4분기 칸'] += 1
                        o['b'].setdefault(str(int(y) + 1), []).extend(['rev', 'cogs', 'gp', 'sga', 'op']); st['깨진 4분기'] += 1
            if a: o['a'][y] = a
            if b: o['b'][y] = sorted(set(o['b'].get(y, []) + b), key=IS.index)
        def ends(q, t, i, tol=.002):
            r = at(q)
            if not r: return
            new = {k: r1(v[i]) for k, v in t.items() if k in BS and (r[C[k]] is None or far(v[i], r[C[k]], tol))}
            if {'assets', 'liab', 'eq'} & set(new): new.update({k: r1(t[k][i]) for k in ('assets', 'liab', 'eq', 'ca', 'cl') if k in t and r[C[k]] is not None and abs(t[k][i] - r[C[k]]) > .6})   # 총계는 함께 바꿔 등식이 맞게
            if not new: return
            s = {k: new.get(k, r[C[k]]) for k in BS}
            if any(k in new for k in ('assets', 'liab', 'eq')) and (None in (s['assets'], s['liab'], s['eq']) or abs(s['assets'] - s['liab'] - s['eq']) > max(3, abs(s['assets']) * .002)): [new.pop(k, None) for k in ('assets', 'liab', 'eq', 'ca', 'cl')]
            for k, v in list(new.items()):
                if r[C[k]] and k not in ('cash',) and not .2 < v / r[C[k]] < 5 or s['assets'] and k != 'eq' and v > s['assets'] * 1.001: del new[k]
            if new: o['e'][q] = {k: r[C[k]] for k in new}; st['바꾼 잔액 칸'] += len(new); [r.__setitem__(C[k], v) for k, v in new.items()]
        for y in ('2023', '2024', '2025'): ends(f'{int(y) - 1}Q4', {k: v for k, v in z.get(y, {}).items() if k in BS and k not in ('ar', 'ppe')}, 1)
        q3 = z.get('q3', {}); ends('2025Q4', {k: v for k, v in q3.items() if k in BS and (k != 'ar') and (k != 'ppe' or g('2025Q4', 'ppe') and .8 < v[1] / g('2025Q4', 'ppe') < 1.25)}, 1, .0006)
        for k, v in q3.items():
            if k not in IS or len(v) < 4: continue
            a3, a9, b3, b9 = v[:4]; h5, h6 = [[g(f'{y}Q{i}', k) for i in (1, 2)] for y in ('2025', '2026')]; m3 = g('2026Q3', k)
            if m3 is not None and not far(a3, m3, .005) and g('2025Q3', k) is not None and not far(b3, g('2025Q3', k), .01): o['t3'].append(k)
            if m3 is None or far(a3, m3, .005): continue   # 다른 표를 읽은 것
            same = W and W['q'] == '2025Q3'; o3 = g('2025Q3', k); off = o3 is not None and abs(b3 - o3) > max(3, abs(b3) * .012)
            if same and W['v'][C[k]] is None and (W['say'] or o3 is None or abs(b3 - o3) > 1): W['v'][C[k]] = r1(b3); st['다시 적은 석 달 채움'] += 1   # prior.json 이 못 읽은 칸
            elif off and not (same and W['v'][C[k]] is not None): o['b'].setdefault('2026', []).append(k)
            if None not in h5 and abs(sum(h5) - (b9 - b3)) > max(5, abs(b9 - b3) * .012): o['b'].setdefault('2026', []).append(k)
            if None not in h6 and far(a9 - a3, sum(h6), .01): o['h'].append(k)
            if None in h5 + h6: continue
            if far(b9 - b3, sum(h5), .01) and k not in o['b'].get('2026', []): o['b'].setdefault('2026', []).append(k)
            Y = z.get('2025', {}).get(k); S = full('2025', k); n5 = [*h5, g('2025Q3', k)]
            # 최근 1년 = 올해 누적 + 지난해 4분기. 지난해 4분기가 (1년 - 다시 적은 누적) 과 같으면 믿고, 누적을 다시 적었는데 4분기는 그대로라 기준을 알 수 없으면 비운다
            q4 = g('2025Q4', k)
            if q4 is None or k in o['h'] or W and W.get('y'): pass
            elif Y and not far(Y[0] - b9, q4, .01): o['q4'].append(k)
            elif None not in n5 and abs(sum(n5) - b9) > max(3, .01 * abs(a9 + q4)): o['l'].append(k); st['최근 1년 비움'] += 1
        if o['b'].get('2026'):
            b = o['b']['2026']
            if 'rev' in b or 'cogs' in b: b += [k for k in ('cogs', 'gp', 'sga') if k not in b]
            o['b']['2026'] = sorted(set(b), key=IS.index)
        for x in ('l', 'q4'):
            if 'rev' in o[x]: o[x] += [k for k in ('cogs', 'gp', 'sga') if k not in o[x]]
        if '2026' not in o['b']: o['t3'] = []
        elif {'rev', 'op'} <= set(o['t3']) and {'cogs', 'gp'} & set(o['t3']): o['t3'] = [k for k in IS if k != 'ni' or k in o['t3']]
        if o['h']: o['h'] = sorted(set(o['h'] + (['cogs', 'gp', 'sga'] if 'rev' in o['h'] else [])), key=IS.index)
        m = sure4(z, g); m = {k: v for k, v in m.items() if k in o['h'] and k not in o['l'] or k in o['y'].get('2025', {})}
        if m: o['m'] = m; st['최근 1년 되살림'] += len(m)
        o = {k: v for k, v in o.items() if v}
        if o: re_[c] = o; [st.__setitem__(k, st[k] + 1) for k in o]
    return re_, st
def fill(co, Q, cols, path, re_):
    """셈이 안 맞아 비운 칸 때문에 앞 해 합을 못 내는 곳: 보고서의 앞 해 값을 채워 연간 증감을 살린다. 빈 1년 값도 보고서 것으로"""
    if not os.path.exists(path): return
    C = {k: i for i, k in enumerate(cols)}
    for c, z in json.load(open(path)).items():
        if c not in co: continue
        R, s0 = co[c][7], co[c][6]
        def none(y, k): i = Q.index(f'{y}Q1') - s0; v = [R[i + j] for j in range(4) if 0 <= i + j < len(R)]; return any(r is None or r[C[k]] is None for r in v) or len(v) < 4
        for y in ('2023', '2024', '2025'):
            for k, v in z.get(y, {}).items():
                if k not in IS or k == 'sga' and v[0] < 0: continue
                p = str(int(y) - 1); o = re_.setdefault(c, {})
                n9 = [(lambda i: R[i][C[k]] if 0 <= i < len(R) and R[i] else None)(Q.index(f'{p}Q{j}') - s0) for j in (1, 2, 3)]
                if k == 'rev' and none(p, k) and None not in n9 and sum(n9) > 0 and not .5 < (v[1] - sum(n9)) / (sum(n9) / 3) < 2.5: b = o.setdefault('b', {}); b[y] = sorted(set(b.get(y, []) + ['rev', 'cogs', 'gp', 'sga', 'op']), key=IS.index)   # 1년 값에서 9개월을 빼면 말이 안 되는 4분기가 나온다: 9개월이 옛 기준
                if none(p, k): o.setdefault('a', {}).setdefault(y, {}).setdefault(k, round(v[1], 1))
                if none(y, k): o.setdefault('y', {}).setdefault(y, {}).setdefault(k, round(v[0], 1))
        if not re_.get(c, 1): del re_[c]
if __name__ == '__main__': main(*(sys.argv[1:] + ['/tmp/ai-j13/corpus/kr', '/tmp/filings-kr'][len(sys.argv) - 1:]))
