#!/usr/bin/env python3
"""3분기보고서 원문에서 더 뽑는 지표 (AI 없음) → public/facd.js 와 근거 줄(지표근거.json). 읽기만 하고 앱 폴더는 바꾸지 않는다
python3 tools/facd.py <보고서 폴더> <prokr.js> <debttab.json> <나갈 facd.js> <근거.json>   (억 원)
{종목: {b [빌린 돈 전부 2026년 9월 말, 2025년 말], q [현금과 단기 금융자산, 지난해 말], i [이자비용 1~9월, 1년 전], d [감가상각비 1~9월, 1년 전], p [매입채무, 지난해 말], k [자본금, 지난해 말], v [2025년 현금배당 총액, 2024년, 배당성향, 주당 배당금, 이어 준 결산배당 횟수], o [수주잔고]}}
믿는 조건: b 재무상태표의 비유동부채 줄을 나무로 세워 합이 맞고 속을 모르는 금융부채가 없을 때. i, d 현금흐름표나 주석 두 곳의 값이 같을 때. p 재무상태표의 매입채무 한 줄이거나, 묶인 줄의 속을 주석이 나눠 합이 맞을 때. k 재무상태표의 자본금 줄. o 합계 줄의 셈(총액 - 납품 = 잔고)이 맞는 원화 표가 하나일 때"""
import sys; sys.dont_write_bytecode = True
import collections, glob, gzip, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import debttab as T, prioryear as Y
IN, PK, DT, OUT, EV = sys.argv[1:6]; t = open(PK, encoding='utf8').read(); P = json.loads(t[t.index('{'):t.rindex('}') + 1]); C = P['cols']; QI = P['Q'].index('2026Q3'); DT = json.load(open(DT, encoding='utf8'))
nm, num = T.nm, Y.num; sq = lambda s: re.sub(r'\s', '', s); r2 = lambda v: None if v is None else round(v, 2)
def val(code, k, q=QI):
    c = P['co'][code]; i = q - c[6]; r = c[7][i] if 0 <= i < len(c[7]) else None; return r[C.index(k)] if r else None
near = lambda a, b, r=.003, f=.6: a is not None and b is not None and abs(a - b) <= max(f, abs(b) * r)
def sheet(b, con, code):
    """자산총계가 우리 값과 맞는 재무상태표"""
    A = val(code, 'assets')
    for m in T.sheets(b, con):
        for off in (0, 1):
            R, u = T.table(m, off)
            if R and u and any(re.fullmatch('자산(?:총계|합계|총액|계)', r[0]) and near((r[1] or 0) * u, A) for r in R): return R, u
    return None, None
LEASE = re.compile('리스'); LONG = re.compile(r'(?:장기|비유동)(?:성)?금융부채|금융부채|비유동(?:성)?(?:기타)?금융부채')
def noncur(b, R, u, code):
    """비유동부채의 나무에서 빌린 돈. {n 지금, n1 지난해 말, L 줄} 또는 {x}"""
    liab, cl = val(code, 'liab'), val(code, 'cl')
    if liab is None or cl is None: return {'x': '유동부채가 없음'}
    want = (liab - cl) / u; J = [i for i, r in enumerate(R) if re.fullmatch(r'(?:총)?비유동(?:성)?부채(?:합계|총계|계|소계)?', r[0]) and r[1] is not None and abs(r[1] - want) <= max(2, abs(want) * .01)]
    if not J: return {'n': 0., 'n1': 0., 'L': [], 'Q': []} if abs(want) * u < 1 else {'x': '비유동부채 줄이 없음'}
    END = re.compile(r'부채(?:총계|합계|와|총액)|자본|(?:총)?유동부채|부채$'); S = None
    for i in J:
        j = i + 1
        while j < len(R) and not END.match(R[j][0]): j += 1
        for e in (j, j - 1): S = S or (T.tree(R[i + 1:e], R[i][1]) if e > i + 1 else None)
        if S: break
        j = i - 1
        while j >= 0 and not re.match(r'(?:총)?유동부채|비유동부채|자산', R[j][0]) and not END.match(R[j][0]): j -= 1
        S = T.tree(R[j + 1:i], R[i][1]) if i - j > 1 else None
        if S: break
    if not S: return {'x': '비유동부채 줄의 합이 안 맞음'}
    D, Q = T.pick(S, T.isdebt, T.NOT, T.VAGUE); return {'n': sum(r[1] for r in D) * u, 'n1': sum(r[2] or 0 for r in D) * u, 'L': [r[3] for r in D], 'Q': [r for r in Q if r[1] or r[2]], 'D': D}
def borrow(b, R, u, code):
    z = DT.get(code, {})
    if 'x' in z or z.get('d') is None: return {'x': '1년 안에 갚을 돈을 모름: ' + str(z.get('x'))}
    if z.get('m'): return {'x': "1년 안에 갚을 돈이 '적어도'임"}
    n = noncur(b, R, u, code)
    if 'x' in n: return n
    a, a1, L = n['n'], n['n1'], n['L'][:]; tot = z['d'] + a
    for r in n['Q']:
        v = abs(r[1] or 0) * u; big = v > max(1, .03 * max(tot, 1))
        if not big and abs(r[2] or 0) * u <= max(1, .03 * max(tot, 1)): continue
        if re.search('기타', r[0]) and v < .3 * tot and abs(r[2] or 0) * u < .3 * max(tot, 1): continue          # 빌린 돈 줄이 따로 있는 회사의 기타금융부채는 보증금과 리스
        return {'x': f'속을 모르는 줄 {r[0]}'}
    d1 = z.get('d1'); return {'b': [r2(z['d'] + a), r2(d1 + a1) if d1 is not None else None], 'L': [x[3] if len(x) > 3 else x[0] for x in z['D']] + L, 'w': 1 if z.get('w') else 0}
def lines(b):
    """줄마다 (단위, 머리 글, 칸들). 표가 바뀌면 머리도 바뀐다"""
    uu, head, prev, pre, sec = 1e-8, [], False, '', ''
    for l in b.split('\n'):
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l)
        if m: uu = Y.U.get(m[1])
        if l.startswith('## '): uu = 1e-8; pre = sec = l
        if '|' not in l: prev = False; pre = (pre + ' ' + l)[-200:]; continue
        if not prev: head = []
        prev = True
        if len(head) < 5 and not m: head.append(l)
        yield uu, ' '.join(head), [z.strip() for z in l.split('|')], l, sec + '§' + pre
def part(b, con):
    """연결 회사는 연결 재무제표와 주석, 별도 회사는 별도"""
    m = re.search(r'(?m)^## 4-1\.|^## 4\. ?재무제표', b); i = m.start() if m else len(b); a = re.search(r'(?m)^## 2-1\.|^## 2\. ?연결 ?재무제표', b); z = re.search(r'(?m)^## 6\. ?배당|^## 7\. ?증권의', b[i:])
    return b[a.start() if a else 0:i] if con and a else b[i:i + z.start()] if z else b[i:]
def flow(txt, ok, bad):
    """1~9월 쌓인 값. 현금흐름표의 줄과 주석의 줄에서 모아 두 곳이 같을 때만. [지금, 1년 전, 근거]"""
    cf, note = [], []; cur = None
    for uu, head, c, l, pre in lines(txt):
        if not uu: continue
        c = [z for z in c]; k = max([i for i, z in enumerate(c[:4]) if re.search('[가-힣]', z) and num(z) is None] or [0]); n = nm(c[k]); full = sq(' '.join(c[:k + 1]))
        if not ok.fullmatch(n) or bad.search(full) or re.search('특수관계자|부문|순확정|퇴직|리스|판관비|판매비', full + head[:0]): continue
        v = [0. if z in ('-', '−', '0') else num(z) for z in c[k + 1:] if z != '']
        if not v or None in v or len(v) not in (1, 2, 4): continue
        h = sq(head); stmt = bool(re.match(r'## [24]-\d+\. [^§]*현금 ?흐름표', pre)) or bool(re.search(r'현금흐름|창출된현금|영업에서창출|영업활동', sq(pre) + h)) and not re.search('리스|재무활동', sq(pre.split('§')[0]))
        if len(v) == 4 and '누적' in h: note.append((abs(v[1]) * uu, abs(v[3]) * uu, l))
        elif len(v) == 2 and '누적' in h and '3개월' in h: note.append((abs(v[1]) * uu, None, l))
        elif len(v) == 2 and '3개월' not in h: cf.append((abs(v[0]) * uu, abs(v[1]) * uu, l, stmt))
        elif len(v) == 1: note.append((abs(v[0]) * uu, None, l))
    A = cf + [(a, b, l, False) for a, b, l in note]
    for i, x in enumerate(cf):
        if x[0] < .05: continue
        if sum(near(y[0], x[0], .005, .06) for y in A) > 1 and (x[3] or not any(g[3] and not near(g[0], x[0], .005, .06) for g in cf)): return [r2(x[0]), r2(x[1])], [x[2], next(y[2] for j, y in enumerate(A) if y is not x and near(y[0], x[0], .005, .06))]
    g = [x for x in cf if x[3] and x[0] >= .05]
    if len({round(x[0], 1) for x in g}) == 1: return [r2(g[0][0]), r2(g[0][1])], [g[0][2], '현금흐름표의 줄 하나']      # 현금흐름표 자체에 적힌 줄이 하나
    # 당분기 표와 전분기 표를 따로 적은 주석: 금융원가 표의 누적과 현금흐름 조정 표의 값이 같은 것. 먼저 나온 것이 올해
    ok2 = []
    for i, x in enumerate(note):
        if x[0] >= .05 and x[1] is None and any(j != i and near(y[0], x[0], .003, .02) for j, y in enumerate(note)) and not any(near(x[0], q[0], .003, .02) for q in ok2): ok2.append(x)
    if 1 <= len(ok2) <= 2 and not g: return [r2(ok2[0][0]), r2(ok2[1][0]) if len(ok2) == 2 else None], [x[2] for x in ok2] + [next(y[2] for y in note if y is not ok2[0] and near(y[0], ok2[0][0], .003, .02))]
    return None, [y[2] for y in A[:4]]
IOK = re.compile(r'이자비용(?:\(금융원가\)|\(금융비용\)|합계|에대한조정|조정)?|이자비용의조정|금융원가-?이자비용'); IBAD = re.compile(r'수익|환급|예수')
DOK = re.compile(r'(?:유형자산)?(?:의)?감가상각비(?:에대한조정|조정|\(유형자산\))?|유형자산상각비|유형자산의?감가상각비?'); DBAD = re.compile(r'무형|투자부동산|사용권|누계|매출원가|관리비')
def split(b, want, u, ok):
    """묶인 줄의 속: 주석 표의 연달은 줄 가운데 합이 want 와 같은 묶음에서 ok 줄. [값, 줄]"""
    rows, W = [], want * u
    def test(rows):
        for w in range(2):
            S = [(n, v[w], l) for n, v, l in rows if len(v) > w and not re.search('합계|총계|소계|^계$', n)]
            for i in range(len(S)):
                s = 0
                for j in range(i, min(len(S), i + 16)):
                    s += S[j][1]
                    if j > i and abs(s - W) <= max(.02, 2e-5 * abs(W)):
                        g = [x for x in S[i:j + 1] if ok.fullmatch(x[0])]
                        if g: return [sum(x[1] for x in g), ' / '.join(x[2] for x in g)]
        return None
    last = None
    for uu, head, c, l, pre in lines(b):
        if not uu: continue
        if head != last and rows and not head.startswith(last or '\0'):
            z = test(rows)
            if z: return z
            rows = []
        last = head; k = max([i for i, z in enumerate(c[:4]) if re.search('[가-힣]', z) and num(z) is None] or [0]); v = [0. if z in ('-', '') else num(z) for z in c[k + 1:]]
        if v and None not in v: rows.append((nm(c[k]), [z * uu for z in v], l.strip()[:200]))
    return test(rows) if rows else None
PAY = re.compile(r'(?:유동|단기)?(?:성)?매입채무(?:\(유동\)|합계)?'); PMIX = re.compile(r'(?:유동|단기)?(?:성)?매입채무(?:및|와)?.*(?:기타|채무|미지급).*')
def payable(txt, R, u):
    E = next((i for i, r in enumerate(R) if re.match('비유동(?:성)?부채|부채총계', r[0]) and i > 5), len(R)); g = [r for r in R[:E] if PAY.fullmatch(r[0]) and r[1] is not None]
    if g: return [r2(g[0][1] * u), r2((g[0][2] or 0) * u)], [g[0][3]]
    m = [r for r in R[:E] if PMIX.fullmatch(r[0]) and r[1]]
    if len(m) != 1: return None, []
    a = split(txt, m[0][1], u, PAY); b = split(txt, m[0][2], u, PAY) if m[0][2] else None
    return ([r2(a[0]), r2(b[0]) if b else None], [m[0][3], a[1]]) if a else (None, [m[0][3]])
def capital(R, u):
    i = next((i for i, r in enumerate(R) if re.match('부채(?:총계|합계|총액)', r[0])), 0); S = R[i:]; g = [r for r in S if r[0] == '자본금' and r[1]]
    if g: return [r2(g[0][1] * u), r2((g[0][2] or 0) * u)], [g[0][3]]
    g = [r for r in S if re.fullmatch(r'(?:보통주|우선주)(?:자본금|의?자본금)|(?:보통|우선)주?자본금', r[0]) and r[1]]
    return ([r2(sum(r[1] for r in g) * u), r2(sum(r[2] or 0 for r in g) * u)], [r[3] for r in g]) if g and g[0][0].startswith('보통') else (None, [])
def divi(b):
    m = re.search(r'현금 ?배당금 ?총액\s*\(([^)]*)\)[^\n]*', b)
    if not m: return None, []
    u = {'백만원': .01, '원': 1e-8, '천원': 1e-5, '억원': 1}.get(sq(m[1])); top = b[max(0, m.start() - 900):m.start()]; tail = b[m.start():m.start() + 6000]
    f = lambda l: [0. if z in ('-', '−', '') else num(z) for z in [x.strip() for x in l.split('|')][-3:]]
    v = f(m[0]); hd = next((l for l in reversed(top.split('\n')) if re.search(r'제?\s*\d+\s*기|20\d\d', l) and l.count('|') >= 2), '')
    if not u or len(v) != 3 or None in v or not re.search(r'당기[^\n]*전기[^\n]*전전기', top): return None, [m[0]]
    s = re.search(r'(?:\(연결\)|\(별도\)|\(개별\))?\s*현금배당성향[^\n]*', tail); w = f(s[0]) if s else [None] * 3; d = re.search(r'주당 ?현금배당금\(원\)[^\n]*(?:\n(?:보통|우선|의결|종류|1종|2종|-)[^\n]*){0,3}', tail); g = [y for y in ((f(q) + [q]) for q in d[0].split('\n') if q.count('|') >= 3) if None not in y] if d else []; x = next((y for y in g if '보통' in y[3] and y[1]), next((y for y in g if y[1]), [None] * 3)) if v[1] else [0, 0, 0]
    y = re.search(r'연속 ?배당 ?횟수[^\n]*\n[^\n]*결산 ?배당[^\n]*\n([^\n]*)', b); q = [z.strip() for z in y[1].split('|')] if y else []; n = None if len(q) < 4 else 0 if q[1] in ('-', '') else int(q[1]) if q[1].isdigit() else None
    if n and not v[1]: n = None      # 지난해 배당이 없는데 이어 준 횟수가 있으면 어긋난 표
    if v[1] and not w[1]: w = [None] * 3
    return [r2(v[1] * u), r2(v[2] * u), w[1], x[1], n], [hd, m[0], s[0] if s else '', d[0] if d else '', y[1] if y else '']
def backlog(b):
    """수주상황 표의 합계 줄. 원화이고 셈이 맞는 표가 하나뿐일 때"""
    i = b.find('수주상황'); H = []; tb, u, unit = [], None, ''
    def done(tb, u):
        h = sq(' '.join(tb[:3]))
        if not u or not re.search('수주잔고|수주잔액|계약잔액|기말잔고|수주총잔고', h): return
        g = [l for l in tb[1:] if re.match(r'\s*(?:합|총)\s*계|\s*계\s*\|', l)]
        if len(g) != 1: return
        v = [x for x in ((num(z) if z.strip() not in ('-', '') else None) for z in g[0].split('|')[1:]) if x is not None]
        z = [y.strip() for y in g[0].split('|')[1:] if y.strip()]
        if len(z) in (6, 7) and all(num(z[j]) is not None and z[j + 1] == '-' for j in (0, 2, 4)): return    # 수량만 있고 금액은 없음
        if len(v) < 3 or v[-1] <= 0: return
        if len(z) > 1 and z[-1] in ('-', '−') and z[-2] in ('-', '−'): return    # 다 납품해 잔고 칸이 '- | -' (대동기어, S-Oil)
        for a in range(len(v) - 1):
            for c in range(a + 1, len(v) - 1):
                if abs(v[a] - abs(v[c]) - v[-1]) <= max(3, 2e-4 * abs(v[a])) and v[c]: H.append((v[-1] * u, tb[0][:120], g[0])); return
                for d in range(c + 1, len(v) - 1):
                    if abs(v[a] + v[c] - abs(v[d]) - v[-1]) <= max(3, 2e-4 * abs(v[a])): H.append((v[-1] * u, tb[0][:120], g[0])); return
    for m in re.finditer(r'(?ms)^## 4\. ?매출 및 수주상황.*?(?=^## 5\.)', b[:3000000]):
        for l in m[0].split('\n') + ['']:
            k = re.search(r'단위\s*[:：]?\s*([^|)\n]*)', l)
            if k: done(tb, u); tb = []; unit = sq(k[1]); w = re.search('백만원|천원|억원|십억원|원', unit); u = None if re.search('달러|USD|불|EUR|엔|위안|US', unit) or not w else Y.U.get(w[0]); continue
            if '|' in l: tb.append(l)
            else: done(tb, u); tb = []
    return ([r2(H[0][0])], [H[0][1], H[0][2]]) if len(H) == 1 else (None, [h[2] for h in H[:3]])
out, ev, why = {}, {}, collections.defaultdict(collections.Counter)
for n, code in enumerate(sorted(P['co'])):
    f = f'{IN}/{code}.txt.gz'
    if not os.path.exists(f): why['b']['보고서 없음'] += 1; continue
    s = gzip.open(f, 'rt', encoding='utf8').read(); j = s.find('\n=== ', 5); b = s[:j] if j > 0 else s; con = P['co'][code][3] == '연결'; m = re.match(r'=== (\S+) \((\d{4}\.\d\d)\)', b); no = re.search(r'rcpNo=(\d+)', b[:300])
    if not m or m[2] != '2026.09' or 'QQ' in code: why['b']['3분기보고서가 아님'] += 1; continue
    z, e = {}, {'no': no[1] if no else ''}; R, u = sheet(b, con, code); txt = part(b, con); fin = bool(T.SKIP.search(P['co'][code][2]))
    if R:
        if not fin:
            x = borrow(b, R, u, code)
            if 'x' in x: why['b'][x['x'][:24]] += 1
            else: z['b'] = x['b']; e['b'] = x['L']; dt = DT[code]; z['q'] = [dt['c'], r2(sum(k[2] or 0 for k in dt['C']))] if abs(sum(k[1] for k in dt['C']) - dt['c']) < .1 else [dt['c'], None]
            v, l = payable(txt, R, u); e['p'] = l; z.update({'p': v} if v else {}); why['p'][bool(v)] += 1
        v, l = capital(R, u); e['k'] = l; z.update({'k': v} if v else {}); why['k'][bool(v)] += 1
    else: why['b']['재무상태표가 안 맞음'] += 1
    if not fin:
        v, l = flow(txt, IOK, IBAD); e['i'] = l; z.update({'i': v} if v else {}); why['i'][bool(v)] += 1
        v, l = flow(txt, DOK, DBAD); e['d'] = l; z.update({'d': v} if v else {}); why['d'][bool(v)] += 1
        v, l = backlog(b); e['o'] = l; z.update({'o': v} if v else {}); why['o'][bool(v) if v or not l else '표가 여럿'] += 1
    v, l = divi(b) if P['co'][code][4] == '12' else (None, []); e['v'] = l; z.update({'v': v} if v else {}); why['v'][bool(v)] += 1
    # 셈이 어긋나면 버린다: 이자가 빌린 돈의 0.4%가 안 되거나 60%를 넘음(단위를 잘못 읽었을 수 있음), 감가상각비가 유형자산의 0.3%가 안 되거나 유형자산보다 큼, 매입채무가 유동부채보다 큼, 수주잔고가 매출의 30배 넘음
    if z.get('i') and z.get('b') and max(z['b'][0], z['b'][1] or 0) > 20 and z['i'][0] / max(z['b'][0], z['b'][1] or 0) < .003: why['i']['빌린 돈에 견줘 너무 작음'] += 1; e['i0'] = z.pop('i')
    pp = val(code, 'ppe'); rv = sum(val(code, 'rev', QI - x) or 0 for x in range(4))
    if z.get('d') and pp and pp > 20 and not .002 < z['d'][0] / pp < 1.2: why['d']['유형자산에 견줘 어긋남'] += 1; e['d0'] = z.pop('d')
    if z.get('p') and (val(code, 'cl') or 0) * 1.01 + 1 < z['p'][0]: why['p']['유동부채보다 큼'] += 1; z.pop('p')
    if z.get('o') and rv and not .0005 < z['o'][0] / rv < 30: why['o']['매출에 견줘 어긋남'] += 1; e['o0'] = z.pop('o')
    if z.get('i') and z['i'][1] is not None and z['i'][1] == 0: z['i'][1] = None
    if z: out[code] = z
    ev[code] = e
    if n % 400 == 0: print(n, flush=True)
json.dump(ev, open(EV, 'w', encoding='utf8'), ensure_ascii=False); open(OUT, 'w', encoding='utf8').write('window.PROFACD=' + json.dumps({'asof': '2026Q3', 'co': out}, ensure_ascii=False, separators=(',', ':')))
cnt = collections.Counter(k for z in out.values() for k in z); print(len(out), dict(cnt), os.path.getsize(OUT)); print({k: v.most_common(12) for k, v in why.items()})
