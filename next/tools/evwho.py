#!/usr/bin/env python3
"""자회사가 한 일의 비율이 누구 것인가 → src/evwho.json, 그리고 public/evx 의 자회사 이름과 public/today.js 의 비율을 바로잡는다. evall.sh 맨 끝(todaysub 뒤)에 돈다. 몇 번을 돌려도 같다
지주회사가 대신 낸 공시의 '자기자본의 몇 %'는 그 자회사의 자기자본에 견준 값이다(온 회사 323건 가운데 이 회사 것과 맞는 14건도 두 회사의 크기가 우연히 같은 것). 그래서 9월 말 이 회사 연결 자기자본, 최근 1년 연결 매출, 연결 자산으로 다시 셈한 값을 같이 둔다
{접수번호: [한 자회사, 이 회사 연결로 셈한 % 또는 null, 1이면 연결에 안 드는 회사 2이면 못 가림, 1이면 공시의 %가 처음부터 이 회사 연결 기준('종속회사의 주요경영사항')]}. 공시 머리의 '자회사인 | ○○ | 의 주요경영사항신고'가 두 줄이면 마지막이 그 일을 한 회사다(현대홈쇼핑, 현대엘앤씨)
python3 -B tools/evwho.py <events-doc-kr 이 든 폴더>"""
import glob, gzip, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import whose as W, whosefix as X  # noqa
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/evk/src'; PUB = H + '/../public/'; BASE = {'자기자본': 'eq', '자산': 'assets', '최근 매출': 'rev', '매출': 'rev'}
s = open(PUB + 'prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; C = {k: i for i, k in enumerate(P['cols'])}; q3 = P['Q'].index('2026Q3'); HD = X.hand()
nice = lambda n: re.sub(r'\s*\([A-Za-z][^()]*\)$', '', re.sub(r'\s+', ' ', W.FORM.sub(' ', n))).strip(' ,')
def stand(t, n, K):
    """'A' 연결에 안 듦, 'S' 연결에 듦, '' 보고서의 표로 못 가림. 못 가리면 이 회사 연결 %를 말하지 않는다"""
    if any(not z[3] and z[1] == 'A' and z[2] != '-' and len(W.key(n)) > 1 and W.key(z[2]).startswith(W.key(n)) for z in HD.get(t, [])): return 'A'
    v = K.get(W.key(n)); c = CO.get(W.key(n)); a, b = (size(c)['rev'], size(t)['rev']) if c and c != t else (None, None)
    if not (v and v[2] >= 3 * v[3]) and a and b and a > b * 1.02: return 'A'   # 자회사 한 곳의 매출이 이 회사 연결 매출보다 크면 연결에 들 수 없다 (HL홀딩스의 HL D&I)
    return '' if not v else 'A' if v[3] >= 2 and v[3] >= 3 * v[2] else 'S' if v[2] >= 3 * v[3] else ''
def size(t):
    v = P['co'][t]; g = lambda i, k: (v[7][i - v[6]] or [None] * 99)[C[k]] if 0 <= i - v[6] < len(v[7]) else None; r = [g(i, 'rev') for i in range(q3 - 3, q3 + 1)]
    return {'eq': g(q3, 'eq'), 'assets': g(q3, 'assets'), 'rev': sum(r) if None not in r else None}
def bases(t, k):
    """이 회사 연결의 바탕이 될 수 있는 값들: 지난 결산과 요즘"""
    v = P['co'][t]; g = lambda i: (v[7][i - v[6]] or [None] * 99)[C[k]] if 0 <= i - v[6] < len(v[7]) else None
    if k != 'rev': return [x for x in (g(i) for i in (q3 - 3, q3, q3 - 1, q3 - 7)) if x]
    return [sum(r) for a in (q3, q3 - 3, q3 - 7) for r in [[g(i) for i in range(a - 3, a + 1)]] if None not in r]
CO = {W.key(v[0]): c for c, v in P['co'].items()}; O = {}; ren = 0; NM = {}; OUTS = {}; NOM = {}
for f in sorted(glob.glob(PUB + 'evx/*.js')):
    t = os.path.basename(f)[:-3]; s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; E, e = json.JSONDecoder().raw_decode(s[a:]); L = [i for i in E.get('i', []) if i.get('sub')]
    if not L or t not in P['co']: continue
    try: D = json.load(gzip.open(f'{SRC}/events-doc-kr/{t}.json.gz'))
    except OSError: D = {}
    Z = size(t); K = None; hit = 0
    for i in L:
        d = D.get(i['no']); ow = [nice(o) for o in re.findall(r'자회사인 \| ([^|\n]+) \|', d[2])] if d else []; n = ow[-1] if ow else (i['sub'] if i['sub'] != '자회사' else '')
        if ow and len(ow) > 1 and W.key(n) != W.key(i['sub']) or ow and i['sub'] == '자회사': i['sub'] = n; hit = 1; ren += 1; NM[i['no'] + t] = n
        k = BASE.get(i.get('of')); 
        rt = bool(k and i.get('amt') and i.get('pct'))
        if not rt and not (n and i['d'] >= '2026'): continue
        if K is None: x = X.quarter(t); K = W.kin(x) if x else {}
        st = OUTS[t, n] = stand(t, n, K); out = st == 'A'
        b = Z[k] if rt else None; O[i['no']] = [n, None if st != 'S' or not b or b <= 0 else float(f"{i['amt'] / 1e8 / b * 100:.3g}"), 1 if out else 0 if st == 'S' else 2]
        if rt and d and '종속회사' in d[1] and not ow:
            B9 = [x for x in bases(t, k) if x > 0]; r9 = [i['pct'] / (i['amt'] / 1e8 / x * 100) for x in B9]
            if r9 and all(x > 1.35 or x < 1 / 1.35 for x in r9): O[i['no']] = [n, float(f"{i['amt'] / 1e8 / (b if b and b > 0 else B9[0]) * 100:.3g}"), 0]; print('종속회사 공시인데 비율이 그 회사 기준', P['co'][t][0], n, i['pct'], O[i['no']][1])   # 삼성전기 베트남 103.4% → 14.7%
            else: O[i['no']] = [n, i['pct'], 0, 1]
            NOM[i['no']] = n   # '종속회사의 주요경영사항'은 처음부터 이 회사 연결 기준으로 적는다 (온 회사 66건 가운데 54건이 이 회사의 지난 연결 재무와 1% 안)
    if hit: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(E, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
json.dump(O, open(H + '/../src/evwho.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
s = open(PUB + 'today.js', encoding='utf8').read(); a = s.index('{'); T = json.loads(s[a:s.rindex('}') + 1]); nt = 0; BN = {'자기자본': '연결 자기자본', '자산': '연결 자산', '최근 매출': '연결 매출', '매출': '연결 매출'}
for r in T['r']:
    if not r[4] & 1: continue
    z = O.get(r[2]); k = r[2] + r[0]
    if k in NM and 'sub' in T: T['sub'][k] = NM[k]
    e = r[6] if len(r) > 6 else None
    if e and len(e) > 9 and e[1] is not None and str(e[9]).startswith('연결 ') and z and z[1] is None: e[1] = None; e[9] = ''; nt += 1   # 앞에서 바꿔 둔 줄인데 이제 못 셈하는 것
    if not e or len(e) < 10 or e[1] is None or e[9] not in BN: continue
    if not z or z[1] is None and z[2] != 1:   # 고쳐 낸 접수번호라 evx 에 따로 없는 줄: 그 공시의 금액으로 셈한다
        n = NM.get(k) or T.get('sub', {}).get(k) or ''; b = size(r[0])[BASE[e[9]]]
        if (r[0], n) not in OUTS: x = X.quarter(r[0]); OUTS[r[0], n] = stand(r[0], n, W.kin(x) if x else {})
        z = [n, None if OUTS[r[0], n] != 'S' or not b or b <= 0 or not e[0] else float(f"{e[0] / 1e8 / b * 100:.3g}"), int(OUTS[r[0], n] == 'A')]
    sz = lambda p: 1.25 * math.log1p(min(p or 0, 100) / 10) * (min(1, e[0] / 2e9) if e[0] else 1); d = sz(z[1]) - sz(e[1]); e[1] = z[1]; e[9] = BN[e[9]] if z[1] is not None else ''; nt += 1
    if len(r) > 7 and r[7] and not r[4] & 2:
        r[7][0] = round(r[7][0] + d, 2)
        if r[7][1] and r[7][1][0] == 'size' and (z[1] or 0) < 10: r[7][1] = 0
open(PUB + 'today.js', 'w', encoding='utf8').write(s[:a] + json.dumps(T, ensure_ascii=False, separators=(',', ':')) + s[s.rindex('}') + 1:])
print('자회사의 비율', len(O), '건, 연결에 안 드는 회사', sum(z[2] == 1 for z in O.values()), '건, 이름을 바로잡음', ren, '건, 오늘', nt, '줄')
