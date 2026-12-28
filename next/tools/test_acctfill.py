#!/usr/bin/env python3
"""acctfill.json 으로 채운 칸(prokr.js 의 acct)을 보고서 원문과 다시 맞춘다: 원문에 그 줄이 있나, 단위를 곱한 숫자가 화면의 값과 같나, 재무 표의 셈이 맞나.  python3 tools/test_acctfill.py [보고서 원문 폴더]"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.loads(s[s.index('{'):]); A = json.load(open(H + '/acctfill.json', encoding='utf8'))
for c_, L_ in json.load(open(H + '/colfill.json', encoding='utf8')).items(): A[c_] = A.get(c_, []) + [e for e in L_ if not e.get('q4')]
C, Q = P['cols'], P['Q']; U = {'원': 1e-8, '천 원': 1e-5, '백만 원': 1e-2, '억 원': 1}; st, bad = collections.Counter(), []; near = lambda a, b, f=.051: abs(a - b) <= max(f, .5 if abs(b) >= 1000 else 0)
for c, L in P.get('acct', {}).items():
    v = P['co'][c]; f = f'{FL}/{c}.txt.gz'; t = gzip.open(f, 'rt', errors='replace').read() if os.path.exists(f) else None
    for i, j, nm, w in L:
        e = next(x for x in A[c] if x['q'] == Q[i] and x['k'] == C[j]); r = v[7][i - v[6]] if 0 <= i - v[6] < len(v[7]) else None; a = r[j] if r else P['was'][c]['v'][j]; m = re.fullmatch(r'(−?)([\d,.]+)(.*원)', w); x = float(m[2].replace(',', '')) * U[m[3]] * (-1 if m[1] else 1); st[f'{C[j]} {Q[i]}'] += 1
        if t is not None and (e['row'] not in t or m[2] not in e['row']): bad.append((c, v[0], C[j], Q[i], '원문에 줄이 없음'))
        if e.get('less'): x -= sum(e['less'].values()); ok = near(x, a, .051 * (len(e['less']) + 1))
        else: ok = near(x, a)
        if not ok: bad.append((c, v[0], C[j], Q[i], a, round(x, 2)))
        if r:
            z = dict(zip(C, r)); d = lambda *k: None not in [z[y] for y in k]; tol = lambda y: max(2, .01 * abs(y or 0))
            if d('gp', 'sga', 'op') and C[j] in ('sga', 'op') and abs(z['gp'] - z['sga'] - z['op']) > tol(z['gp']): bad.append((c, v[0], Q[i], '총이익 - 판관비 ≠ 영업이익', z['gp'], z['sga'], z['op']))
            if d('assets', 'liab', 'eq') and abs(z['assets'] - z['liab'] - z['eq']) > tol(z['assets']): bad.append((c, v[0], Q[i], '자산 ≠ 부채 + 자본'))
            if d('ca') and sum(z[y] or 0 for y in ('cash', 'ar', 'inv')) > z['ca'] + tol(z['ca']): bad.append((c, v[0], Q[i], '유동자산보다 큼'))
print('채운 칸', sum(st.values()), dict(st), '떨어짐', len(bad)); [print(*b) for b in bad]; sys.exit(bool(bad))
