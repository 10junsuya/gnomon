#!/usr/bin/env python3
"""public/prokr.js 를 내보내기 전 검사. 막는 검사(하나라도 있으면 끝 값 1)와 목록만 적는 검사(드문 값, 사람이 볼 것)를 나눈다.
python3 prokr_check.py [prokr.js]   목록은 prokr-살펴볼칸.json. 드물다는 까닭만으로 칸을 비우지 않는다(대부분 진짜 값이다)"""
import collections, json, os, statistics as st, sys
H = os.path.dirname(os.path.abspath(__file__)); s = open(sys.argv[1] if len(sys.argv) > 1 else H + '/../public/prokr.js').read()
P = json.loads(s[s.index('{'):s.rindex('}') + 1]); Q, C = P['Q'], P['co']; I = {k: i for i, k in enumerate(P['cols'])}; HARD, SOFT = collections.defaultdict(list), collections.defaultdict(list)
FIN = ('은행', '증권', '보험', '금융', '금융지주', '금융지원', '투자·신탁', '지주·투자', '금융 서비스'); n = 0
for c, v in C.items():
    ind = P.get('ind', {}).get(c, v[2]); R = {Q[v[6] + i]: r for i, r in enumerate(v[7]) if r}; ks = sorted(R)
    for i, q in enumerate(ks):
        r = R[q]; g = lambda k: r[I[k]]; n += sum(x is not None for x in r[:17]); far = lambda a, b, t=.01: abs(a - b) > max(2, t * abs(b))
        A = lambda T, t, k, w='': T[t].append([c, v[0], q, k, g(k), w])
        if None not in (g('assets'), g('liab'), g('eq')) and far(g('liab') + g('eq'), g('assets')): A(HARD, '자산≠부채+자본', 'assets')
        if None not in (g('rev'), g('cogs'), g('gp')) and far(g('rev') - g('cogs'), g('gp')): A(HARD, '매출−원가≠총이익', 'gp')
        if g('rev') is not None and g('rev') < 0: A(SOFT if ind in FIN or v[2] in FIN else HARD, '매출이 음수', 'rev')
        for k in ('cogs', 'assets', 'ca', 'cash', 'ar', 'inv', 'ppe', 'cl', 'liab', 'capex'):
            if g(k) is not None and g(k) < 0 and not (k == 'capex' and any(m[0] == Q.index(q) and m[1] == 19 and I[k] in m[2] for m in P['mark'].get(c, []))): A(HARD, '음수일 수 없는 칸', k)   # 19: 원문의 누적이 줄어든 설비투자는 마이너스가 맞다
        if g('sga') is not None and g('sga') < 0: A(SOFT if None not in (g('gp'), g('op')) and not far(g('gp') - g('sga'), g('op')) else HARD, '판관비가 음수', 'sga')
        for a, b in (('ca', 'assets'), ('cl', 'liab'), ('cash', 'ca'), ('inv', 'ca'), ('ar', 'ca'), ('ppe', 'assets')):
            if None not in (g(a), g(b)) and g(a) > g(b) + max(2, .003 * abs(g(b))): A(HARD, '부분이 전체보다 큼', a, g(b))
        for k in I:
            x = g(k); z = [abs(R[y][I[k]]) for y in ks[max(0, i - 4):i] + ks[i + 1:i + 5] if R[y][I[k]]]
            if x is None or len(z) < 3: continue
            m = max(st.median(z), 5)
            if abs(x) > 1.5e7 or abs(x) > 100 * m and k in ('rev', 'cogs', 'assets'): A(HARD, '단위 튐', k, m)
            elif abs(x) > 20 * m: A(SOFT, '앞뒤의 20배', k, m)
        if q[5] == '4' and i > 2 and None not in (g('rev'), *(R[y][I['rev']] for y in ks[i - 3:i])):
            m = sum(R[y][I['rev']] for y in ks[i - 3:i]) / 3
            if m > 20 and g('rev') < .4 * m: A(SOFT, '4분기 매출이 앞 세 분기의 40% 아래', 'rev', round(m))
print('회사', len(C), '칸', n)
for w, T in (('막음', HARD), ('목록만', SOFT)):
    for t, a in sorted(T.items()): print(f'  {w} {t} {len(a)}칸 {len({x[0] for x in a})}곳', a[:3])
json.dump({'막음': HARD, '목록만': SOFT}, open(H + '/prokr-살펴볼칸.json', 'w'), ensure_ascii=False, indent=0); k = sum(map(len, HARD.values())); print('막는 검사', k); sys.exit(1 if k else 0)
