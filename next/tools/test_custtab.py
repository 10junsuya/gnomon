#!/usr/bin/env python3
"""매출처 표의 고객(custtab.json), 글로만 적힌 10% 고객(chainmore 의 top, sd), 이름 풀이(whatis.json)가 원문과 맞는지. python3 test_custtab.py <3분기보고서 폴더>"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); FI = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil'; sq = lambda s: re.sub(r'\s', '', s); D = json.load(open(H + '/../src/custtab.json')); M = json.load(open(H + '/../src/chainmore.json'))['top']; W = json.load(open(H + '/../src/whatis.json')); bad = []; n = 0
X = {}; text = lambda t: X.setdefault(t, sq(gzip.open(f'{FI}/{t}.txt.gz', 'rt', errors='ignore').read())) if len(X) < 40 else (X.clear(), text(t))[1]
for t, z in D['r'].items():
    x = text(t)
    for nm, c, a, p, who, q, al, *_ in z['r']:
        n += 1; v = [float(y.replace(',', '')) for y in re.findall(r'\d[\d,]*(?:\.\d+)?', q)]
        if sq(q) not in x or sq(nm) not in sq(q) or p is not None and not any(abs(y - p) < .005 for y in v) or a is not None and not any(abs(y / u / a - 1) < .02 for y in v for u in (1e8, 1e5, 100, 1) if a and y): bad.append((t, nm, a, p, q[:80]))
for t, z in M.items():
    if not z.get('sd'): continue
    x = text(t)
    for nm, a, p, q in z['r']: n += 1; (sq(q) in x and any(sq(w) in x for w in [nm, nm.split(' ')[0]] )) or re.match('거래처|고객 ?\\d|상토|산업용|외부', nm) or bad.append((t, nm, a, p))
for t, z in W['n'].items():
    x = text(t) if os.path.exists(f'{FI}/{t}.txt.gz') else ''
    for k, v in z.items():
        n += 1
        if x and not re.search(r'[가-힣A-Za-z]', v[0]): bad.append((t, k, v))
assert all(re.search(r'(?:요)\.$', s) and not re.search(r'전망|기대|추천|될 ?것|예상', s) for s in W['s'].values()), '하는 일 문장은 ~요로 끝나고 앞일을 말하지 않는다'
print('매출처 표, 글로 적힌 고객, 이름 풀이', n, '줄 가운데 원문과 다른 줄', len(bad), bad[:8]); sys.exit(len(bad) > 0)
