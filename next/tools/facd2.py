#!/usr/bin/env python3
"""3분기보고서와 2025년 사업보고서 원문에서 더 뽑는 지표 둘째 묶음 (AI 없음) → facd.js 에 칸을 더한다. 읽기만 한다
python3 tools/facd2.py <보고서 폴더> <prokr.js> <debttab.json> <facd.js> <근거2.json> [종목들]
t [법인세 빼기 전 이익 1~9월, 1년 전], w [지배주주 몫 순이익 1~9월, 1년 전], e [이익잉여금, 지난해 말], a [상각비 모두 1~9월, 1년 전], r [연구개발비율 %, 2025년], x [수출 비중 %, 2025년], m [2025년 말 직원 수, 1인 평균 급여(만 원), 이어 다닌 햇수]
믿는 조건: t 손익계산서에서 영업이익 줄이 우리 값과 같은 칸. w 지배와 비지배를 더해 우리 순이익이 될 때. e 재무상태표 줄. a 현금흐름표(나 그 주석)의 상각비 합이 비용의 성격별 표의 합과 같거나 현금흐름표 자체에 다 적혔을 때. r 회사가 적은 비율. x 내수와 수출을 더해 합계가 되고 합계가 우리 매출과 2% 안일 때. m 갈래의 합이 합계이고 급여 총액과 맞을 때"""
import sys
src = open(__file__.replace('facd2.py', 'facd.py'), encoding='utf8').read(); exec(src[:src.index('out, ev, why =')])
only = set(sys.argv[6:]); FT = open(OUT, encoding='utf8').read(); FD = json.loads(FT[FT.index('{'):]); N9 = P.get('n9') or {}
def nine(c, k, y):
    z = (N9.get(c) or {}).get(k)
    if z: return z[0 if y == 2026 else 1]
    v = [val(c, k, P['Q'].index(f'{y}Q{i}')) for i in (1, 2, 3)]; return None if None in v else sum(v)
def tables(txt):
    """[(단위, 바로 앞 글, 줄들)]"""
    uu, pre, sec, rows, o = 1e-8, '', '', [], []
    for l in txt.split('\n') + ['']:
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); bar = '|' in l
        if (m or not bar) and rows: o.append((uu, sec, pre, rows)); rows = []; pre = ''
        if m: uu = Y.U.get(m[1], uu if m[1] in ('원', '천원') else None)
        if l.startswith('## '): sec, pre = l, ''; uu = 1e-8
        if not bar: pre = (pre + ' ' + l)[-160:]
        elif not m: rows.append([z.strip() for z in l.split('|')])
        else: pre = (pre + ' ' + l)[-160:]
    return o
Z = lambda z: 0. if z in ('-', '−', '–') else num(z)
def row(c):
    k = max([i for i, z in enumerate(c[:4]) if re.search('[가-힣]', z) and num(z) is None] or [0]); return sq(' '.join(c[:k + 1])), c[k], [Z(z) for z in c[k + 1:] if z != '']
def income(b, con, code):
    m = [z for z in re.findall(r'(?ms)^## ' + ('2' if con else '4') + r'-\d+\. [^\n]*손익계산서.*?(?=^## )', b)]; O = {2026: nine(code, 'op', 2026), 2025: nine(code, 'op', 2025)}; NI = {y: nine(code, 'ni', y) for y in O}; res = {}
    for s in m:
        for uu, sec, pre, rows in tables(s):
            if not uu: continue
            R = [row(c) for c in rows]; j = {}
            for y in O:
                for key, g in (('영업', O), ('순', NI)):
                    if y in j or g[y] is None or abs(g[y]) < .5: continue
                    for full, n, v in R:
                        if not (re.match(r'(?:[IVXⅠ-Ⅹ\d]+\.?)?영업(?:이익|손실|손익)', full) if key == '영업' else re.match(r'(?:[IVXⅠ-Ⅹ\d]+\.?)?(?:연결)?(?:당기|분기|\d분기)?(?:연결)?(?:당기|분기)?순(?:이익|손실|손익)', full)): continue
                        h = [i for i, x in enumerate(v) if x is not None and near(x * uu, g[y], .002, .11)]
                        if h: j[y] = h[-1] if y == 2025 else h[0] if len(h) == 1 or len(v) < 3 else h[-1] if h[-1] < 2 else h[0]; break
            if 2026 not in j or j[2026] == j.get(2025): continue
            get = lambda v, y: v[j[y]] * uu if y in j and len(v) > j[y] and v[j[y]] is not None else None
            if 't' not in res:
                g = [(full, v) for full, n, v in R if re.search(r'법인세(?:비용)?(?:\(수익\)|\(이익\)|수익|등)?(?:\(?효과\)?)?(?:반영|차감|공제)?전', full) and not re.search('중단', full.replace('계속영업', '')) and v]
                if len(g) >= 1 and len({get(v, 2026) for _, v in g}) == 1 and get(g[0][1], 2026) is not None: res['t'] = [r2(get(g[0][1], 2026)), r2(get(g[0][1], 2025))]; res['T'] = [g[0][0] + ' | ' + ' | '.join(str(x) for x in g[0][1])]
            if con and 'w' not in res:
                for i, (full, n, v) in enumerate(R):
                    if not re.search('지배', full) or re.search('비지배|주당', full) or get(v, 2026) is None: continue
                    q = next((x for x in R[i + 1:i + 3] + R[max(0, i - 2):i] if re.search('비지배|소수주주', x[0]) and len(x[2]) > j[2026] and x[2][j[2026]] is not None), None)
                    if NI[2026] is not None and not q and near(get(v, 2026), NI[2026], .003, .02):      # 다른 주주 칸이 비었고 지배 몫이 순이익과 같음
                        a1 = get(v, 2025); res['w'] = [r2(get(v, 2026)), r2(a1) if a1 is not None and NI[2025] is not None and near(a1, NI[2025], .003, .02) else None]; res['W'] = [full + ' | ' + ' | '.join(str(x) for x in v), '비지배 칸이 빔']; break
                    if not q or NI[2026] is None: continue
                    a = get(v, 2026); z = get(q[2], 2026)
                    if near(a + z, NI[2026], .003, .11):
                        a1, z1 = get(v, 2025), get(q[2], 2025); ok1 = a1 is not None and z1 is not None and NI[2025] is not None and near(a1 + z1, NI[2025], .003, .11); res['w'] = [r2(a), r2(a1) if ok1 else None]; res['W'] = [full + ' | ' + ' | '.join(str(x) for x in v), q[0] + ' | ' + ' | '.join(str(x) for x in q[2])]; break
        if 't' in res: break
    if con and m and 'w' not in res and NI[2026] is not None and not re.search('비지배|소수주주', ' '.join(m)): res['w'] = [r2(NI[2026]), r2(NI[2025])]; res['W'] = ['비지배지분 줄이 없음']
    return res
def retained(R, u):
    i = next((i for i, r in enumerate(R) if re.match('부채(?:총계|합계|총액)', r[0])), 0); g = [r for r in R[i:] if re.search(r'이익잉여금|결손금', r[0]) and r[1] is not None and not re.search('기타|적립', r[0])]
    return ([r2(g[0][1] * u), r2((g[0][2] or 0) * u)], [g[0][3]]) if len(g) == 1 else (None, [x[3] for x in g[:3]])
DA = re.compile(r'(?:부문)?(?:유형자산|사용권자산|무형자산|투자부동산|유무형자산|리스자산|생산용식물|생물자산|기타무형자산|기타의?무형자산|유,?무형자산)?(?:의|및사용권자산)?(?:감가|무형자산)?(?:상각비?)(?:\((?:유형자산|사용권자산|무형자산|투자부동산|비용)\))?(?:등)?(?:에대한조정|의조정|조정|등)?|감가상각비(?:,|및|와|-)?(?:무형자산상각비?|사용권자산(?:감가)?상각비?|기타상각비?|유형자산|사용권자산|투자부동산|무형자산)(?:에대한조정|의조정|조정|등)?|무형자산상각비?,?.{0,6}|감가상각비.{0,4}무형자산.{0,8}상각비?')
DN = re.compile('대손|사채|할인|할증|현재가치|이자|손상|누계|계약|정부|이연|선급|금융|채무|발행|관리비|원가|기타의|체결|주식|보조금|환입|합계|재고')
def depre(txt, d):
    cf, nat = [], []
    for uu, sec, pre, rows in tables(txt):
        if not uu: continue
        R = [row(c) for c in rows]; g = [(re.sub(r'^.*?(?:조정|가산|비용)(?=.*상각)', '', full) if not DA.fullmatch(sq(n)) else sq(n), v) for full, n, v in R if v and re.search('상각', n) and not DN.search(sq(n))]; g = [x for x in g if DA.fullmatch(x[0])]
        if not g: continue
        odd = [n for full, n, v in R if v and re.search('상각', n) and sq(n) not in {x[0] for x in g} and not DA.fullmatch(re.sub(r'^.*?(?:조정|가산|비용)(?=.*상각)', '', full)) and not re.search('대손|사채|할인|할증|현재가치|이자|손상|이연|금융|차입|환입|상각후|채권|합계|주식|계약|발행|부채', sq(n))]
        al = ' '.join(x[0] for x in R); W = min(len(v) for _, v in g); S = []
        for i in range(W):
            z = [abs(v[i]) for _, v in g if v[i] is not None]; S.append(sum(z) * uu if len(z) == len(g) else None)
        face = bool(re.match(r'## [24]-\d+\. [^\n]*현금 ?흐름표', sec)); iscf = face or bool(re.search('법인세', al)) and bool(re.search('처분|손상|평가|퇴직', al)) and bool(re.search(r'현금|조정|영업활동|영업에서', sq(sec + pre) + al)) and not re.search('부문|판매비와관리비|판관비', sq(sec + pre)); L = [f'{n} {v}' for n, v in g]
        if len({n for n, _ in g}) < len(g): 
            if not iscf: continue
            return None, ['같은 이름의 줄이 둘']
        if iscf: cf.append((S, face, L, len(rows), odd))
        elif re.search('급여|종업원|인건비', al) and re.search('원재료|재고|상품|지급수수료|외주|매입', al) and re.search('성격|영업비용', sq(sec + pre) + al): nat.append((S, L, odd, len(rows), sq(sec + pre) + ' '.join(sq(' '.join(c)) for c in rows[:3])))
    if not cf:
        g = [x for x in nat if not x[2]]
        if not g: return None, ['현금흐름의 상각비가 없음'] + [str(x[1]) for x in nat[:1]]
        S, L, _, _, hd = g[0]; cum = '누적' in hd or '3개월' in hd
        if len(S) == 4 and S[0] and S[1] and S[1] > S[0] * 1.5: now, prev = S[1], S[3]
        elif len(S) == 2 and not cum: now, prev = S
        elif len(S) == 2 and cum and S[0] and S[1] and S[1] > S[0] * 1.5: now, prev = S[1], next((x[0][1] for x in g[1:] if len(x[0]) == 2 and x[0][1] and not near(x[0][1], S[1], .0001, .01)), None)
        elif len(S) == 1 and not cum: now, prev = S[0], next((x[0][0] for x in g[1:] if len(x[0]) == 1 and x[0][0] and not near(x[0][0], S[0], .0001, .01)), None)
        else: return None, ['성격별 표의 칸을 모름'] + L
        if not now or d and now < d * .98: return None, ['유형자산 감가상각비보다 작음'] + L
        return [r2(now), r2(prev) if prev else None], L + ['성격별 표만']
    f = next((x for x in cf if x[1]), cf[0]); now = f[0][0]
    if not now: return None, f[2]
    prev = f[0][1] if len(f[0]) > 1 else next((x[0][0] for x in cf if x is not f and x[3] >= f[3] * .5 and x[1] == f[1]), None)
    if f[4] and not f[1]: return None, ['모르는 상각 줄'] + f[4] + f[2]
    N = [s for x in nat for s in x[0] if s]; ok = any(near(now, s, .005, .06) for s in N)
    if f[1] or ok or True or any(x is not f and x[0] and x[0][0] and near(x[0][0], now, .0005, .01) for x in cf):
        M = 0
        if nat: S, hd = nat[0][0], nat[0][4]; M = (S[1] if len(S) in (2, 4) and (len(S) == 4 or '누적' in hd or '3개월' in hd) else S[0]) or 0
        if not ok and M > now * 1.02: return None, ['성격별 표가 더 큼'] + f[2] + [str(x[1]) for x in nat[:1]]      # 상각비를 하나 빠뜨렸을 수 있음
        if d and now < d * .98: return None, ['유형자산 감가상각비보다 작음'] + f[2]
        return [r2(now), r2(prev) if prev else None], f[2] + (['성격별 표와 같음'] if ok else ['현금흐름표'] if f[1] else ['현금흐름 주석'])
    return None, ['맞춰 볼 곳이 없음'] + f[2] + [str(x[1]) for x in nat[:1]]
def rnd(b):
    g = [l for l in b.split('\n') if re.search(r'연구 ?개발 ?비(?:용)?.{0,14}매출액?.{0,4}(?:비율|대비)|매출액? ?대비 ?연구 ?개발', l) and '|' in l]; 
    for l in g:
        c = [z.strip() for z in l.split('|')]; v = [z.replace(' ', '') for z in c[1:] if z]; w = [0. if z in ('-', '−') else float(z.rstrip('%').replace(',', '')) if re.fullmatch(r'\d[\d,]*(?:\.\d+)?%?', z) else None for z in v]
        if len(w) >= 2 and None not in w[:2]:
            if any('%' in x for x in v[:3]) or '%' in c[0] or '100' in c[0]: 
                if w[0] > 0 or w[1] > 0: return [r2(w[0]), r2(w[1])], [l[:200]]
            return None, [l[:200]]
    return None, [g[0][:160]] if g else []
def export(b, code):
    m = re.search(r'(?ms)^## 4\. ?매출 및 수주상황.*?(?=^## 5\.)', b); R9, R25 = nine(code, 'rev', 2026), sum(val(code, 'rev', P['Q'].index(f'2025Q{i}')) or 0 for i in (1, 2, 3, 4)); H = []
    if not m or not R9: return None, []
    for uu, sec, pre, rows in tables(m[0][:200000]):
        if not uu: continue
        last = None; T9 = [row(c) for c in rows]
        for i in range(len(T9)):
            a = T9[i]; na = sq(a[1])
            if not re.fullmatch(r'내수(?:합계|계|소계)?|국내(?:매출|합계|계)?', na): continue
            q = next((x for x in T9[i + 1:i + 3] + T9[max(0, i - 1):i] if re.fullmatch(r'수출(?:합계|계|소계)?|해외(?:매출|합계|계)?|국외', sq(x[1]))), None)
            if not q or len(q[2]) != len(a[2]) or None in a[2][:1] + q[2][:1]: continue
            for z in range(min(2, len(a[2]))):
                if a[2][z] is None or q[2][z] is None: continue
                s = (a[2][z] + q[2][z]) * uu
                if z == 0 and abs(s - R9) <= .02 * R9: H.append((q[2][0] / (a[2][0] + q[2][0]) * 100, None if len(a[2]) < 2 else next((q[2][y] / (a[2][y] + q[2][y]) * 100 for y in range(1, len(a[2])) if a[2][y] is not None and q[2][y] is not None and a[2][y] + q[2][y] > 0 and R25 and abs((a[2][y] + q[2][y]) * uu - R25) <= .02 * R25), None), ' | '.join(rows[i])[:120] + ' // ' + ' | '.join(str(x) for x in q[2])))
    if not H or max(h[0] for h in H) - min(h[0] for h in H) > .5: return None, [h[2] for h in H]
    return [r2(H[0][0]), r2(next((h[1] for h in H if h[1] is not None), None))], [H[0][2]]
def staff(s, j):
    y = s[j:] if j > 0 else ''; h = re.match(r'\n=== (\S+) \((\d{4}\.\d\d)\)', y)
    if not h or h[1][-5:] != '사업보고서' or h[2] != '2025.12': return None, []
    for m in re.finditer(r'1인 ?평균 ?급여', y):
        t = y[max(0, m.start() - 600):m.start() + 6000]; un = re.findall(r'단위\s*[:：]?\s*([가-힣]+)', t[:700]); g = [l for l in t.split('\n') if re.match(r'\s*(?:합|총)\s*계\s*\|', l)]
        if not g: continue
        yr = lambda z: (lambda m: str(round(int(m[1]) + int(m[2] or 0) / 12, 1)) if m else z)(re.fullmatch(r'(\d+) ?년 ?(?:(\d+) ?(?:개월|월))?', z)); v = [Z(yr(z.strip())) for z in g[0].split('|')[1:] if z.strip() != '']
        if len(v) < 6 or None in v[:4]: return None, [g[0]]
        q = next((i for i in range(2, 6) if i < len(v) and v[i] and abs(v[0] + v[2] - v[i]) < .5 and i > 2), None)
        if q is None: return None, [g[0]]
        n, w = v[q], v[q + 1:]; u = {'백만원': 100, '천원': .1, '원': 1e-4, '억원': 1e4}.get(un[-1] if un else '', None)
        if len(w) < 3 or not u or None in w[:3] or not n: return None, [g[0]]
        pay, avg = w[1] * u, w[2] * u
        if not avg or not .6 < pay / n / avg < 1.6 or not 1500 < avg < 60000: return None, [g[0], '급여가 어긋남']
        return [round(n), round(avg), w[0]], [g[0][:160], un[-1]]
    return None, []
ev, why, CN = {}, collections.defaultdict(collections.Counter), collections.Counter()
for n, code in enumerate(sorted(P['co'])):
    if only and code not in only: continue
    f = f'{IN}/{code}.txt.gz'
    if not os.path.exists(f): continue
    s = gzip.open(f, 'rt', encoding='utf8').read(); j = s.find('\n=== ', 5); b = s[:j] if j > 0 else s; con = P['co'][code][3] == '연결'; m = re.match(r'=== (\S+) \((\d{4}\.\d\d)\)', b)
    if not m or m[2] != '2026.09': continue
    z, e = FD['co'].setdefault(code, {}), {}; fin = bool(T.SKIP.search(P['co'][code][2])); [z.pop(k, None) for k in 'tweaxrm']
    def put(k, v, l): e[k] = l; why[k][bool(v)] += 1; z.update({k: v} if v else {}); CN[k] += bool(v)
    r = income(b, con, code); put('t', r.get('t'), r.get('T')); put('w', r.get('w'), r.get('W')) if con else None
    R, u = sheet(b, con, code)
    if R: put('e', *retained(R, u))
    if not fin: put('a', *depre(part(b, con), (z.get('d') or [None])[0])); put('x', *export(b, code))
    put('r', *rnd(b))
    # 직원 수와 평균 급여(staff)는 2025년 사업보고서가 있는 곳이 252곳뿐이라 넣지 않는다
    
    if not z: FD['co'].pop(code)
    ev[code] = e
    if n % 400 == 0: print(n, flush=True)
json.dump(ev, open(EV, 'w', encoding='utf8'), ensure_ascii=False)
if not only: open(OUT, 'w', encoding='utf8').write('window.PROFACD=' + json.dumps(FD, ensure_ascii=False, separators=(',', ':')))
else: [print(c, P['co'][c][0], {k: v for k, v in FD['co'][c].items() if k in 'tweaxrm'}, '\n   ', {k: v for k, v in ev[c].items()}) for c in ev]
print(dict(CN), {k: dict(v) for k, v in why.items()})
