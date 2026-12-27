#!/usr/bin/env python3
"""상황 장부(public/jb)가 없는 회사의 순이익 줄. 영업이익과 순이익 사이의 줄을 분기보고서 손익계산서에서 읽는다(석 달과 1년 전 석 달, 억 원).
등식이 원문의 네 칸에서 모두 맞고(probelow.bridge), 영업이익과 순이익이 재무 화면의 숫자와 같을 때만 싣는다. 장부가 있는 회사는 장부가 말하므로 뺀다.
python3 proni.py [보고서 폴더:...]   → src/nibelow.js {코드: [[줄 이름, 이번, 1년 전] …]}  값은 순이익에 더해지는 쪽이 +"""
import json, os, re, sys
A = sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr:/tmp/qkr/quarter-kr'; FIL = A.split(':'); sys.argv = sys.argv[:1]
import probelow as B
H = B.H; JB = {f[:6] for f in os.listdir(H + '/../public/jb')}; R = {}; n = 0; P, I = B.P, B.I
for c, v in P['co'].items():
    if c in JB: continue
    f = next((x for x in (f'{d}/{c}.txt.gz' for d in FIL) if os.path.exists(x)), None); j = B.QI - v[6]; r = v[7][j] if 0 <= j < len(v[7]) else None; t = B.raw(f) if f and r else []
    if not t: continue
    n += 1; y = P.get('was', {}).get(c); end = next((i for i, l in enumerate(t) if i and l.startswith('=== ')), len(t)); lab = '2' if v[3] == '연결' else '4'; K = [i for i in range(end) if t[i].startswith('## ')] + [end]
    for a, b in zip(K, K[1:]):
        if not re.match(rf'## {lab}-\d+\. (연결 )?(포괄)?손익계산서', t[a]): continue
        head = ' '.join(t[a:a + 9]); u = B.unit(head); g = B.bridge([[x.strip() for x in l.split('|')] for l in t[a + 1:b]])
        if not g or not u or '3개월' not in head: continue
        L, op, ni = g
        if len(op) != 4 or any(r[I[k]] is None or abs(z / u - r[I[k]]) > max(1, abs(r[I[k]]) * .002) for k, z in (('op', op[0]), ('ni', ni[0]))): continue
        R[c] = {'p': [round(op[2] / u, 2), round(ni[2] / u, 2)], 'b': [[re.sub(r'\s*\((?:손실|이익|비용|수익)\)$', '', m), round(s * z[0] / u, 2), round(s * z[2] / u, 2)] for m, s, z, *_ in L]}; break
open(H + '/../src/nibelow.js', 'w').write('// tools/proni.py 가 만든다\nexport default ' + json.dumps(R, ensure_ascii=False, separators=(',', ':')) + ';\n'); print('장부 없는 회사', n, '줄까지 읽은 곳', len(R), [P['co'][c][0] for c in R][:30])
