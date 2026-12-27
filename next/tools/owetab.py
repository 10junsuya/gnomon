#!/usr/bin/env python3
"""갚을 빚과 바로 쓸 돈을 재무와 비교 화면으로: tools/debttab.json → public/owe.js {asof, co: {종목: [바로 쓸 돈, 갚을 돈, 지난해 말 바로 쓸 돈, 지난해 말 갚을 돈, 접수번호, 갚을 돈의 줄, 바로 쓸 돈의 줄, 따로 부를 이름, 1이면 적어도]}} (억 원)
줄은 [이름, 이번, 지난해 말]. 못 믿는 회사(x)는 싣지 않는다. shortdebt.py 다음에 돌린다. cap, sga, lease 는 finextra.py
python3 owetab.py <3분기보고서 폴더>"""
import json, os, re, sys
import cf9, debttab, finextra
H = os.path.dirname(os.path.abspath(__file__)); T = debttab.load(); o = {}; bad = 0
r = lambda v: None if v is None else round(v, 2)
for t, z in T.items():
    if 'x' in z or z.get('c') is None or z.get('d') is None: continue
    D, C = ([[a, r(b), r(c)] for a, b, c, *_ in z.get(k) or [] if b or c] for k in 'DC'); f = lambda L, i: round(sum(x[i] or 0 for x in L), 2)
    if abs(f(C, 1) - z['c']) > .06 or abs(f(D, 1) - z['d']) > .06 or abs(f(D, 2) - (z.get('d1') or 0)) > .06: bad += 1; D, C = [], []   # 줄의 합이 다르면 줄은 말하지 않는다
    o[t] = [z['c'], z['d'], f(C, 2) if C else None, z.get('d1'), z.get('no'), D, C, z.get('w') or '', z.get('m') or 0]
IN = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; t = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(t[t.index('{'):])[0]; X = finextra.read(IN, P['co'], P['cols'], P['Q'].index('2026Q3')); X['cf9'] = cf9.read(IN, P['co'], P['cols'], P['Q'].index('2026Q3'))
s = 'window.PROOWE=' + json.dumps({'asof': '2026Q3', 'co': o, **X}, ensure_ascii=False, separators=(',', ':')); open(H + '/../public/owe.js', 'w', encoding='utf8').write(s)
print('갚는 힘', len(o), '곳, 줄의 합이 다른 곳', bad, f'{len(s.encode()) / 1e3:.0f}KB', {k: len(v) for k, v in X.items()})
