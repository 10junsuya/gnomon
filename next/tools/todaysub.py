#!/usr/bin/env python3
"""오늘 화면에서 자회사가 한 일에 그 자회사 이름을 단다 → public/today.js 의 sub {번호+종목: 이름}, ups {번호+종목: 이름}
python3 tools/todaysub.py <deal.json.gz>. protoday.py 가 today.js 를 쓴 바로 뒤에 돌린다.
이름을 찾는 차례: 같은 날 같은 일을 스스로 낸 상장 자회사(sub.json) → 공시 본문의 자회사 이름 칸(evx) → 없으면 '자회사'라고만."""
import json, gzip, re, os, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
rd = lambda f: (lambda s: json.loads(s[s.index('{'):s.rindex('}') + 1]))(open(PUB + f, encoding='utf8').read())
T = rd('today.js'); CO = rd('prokr.js')['co']; SUB = json.load(open(H + '/sub.json')); DEAL = json.load(gzip.open(sys.argv[1] if len(sys.argv) > 1 else H + '/deal.json.gz'))
cl = lambda n: re.sub(r'\(주\)|㈜|주식회사|\(株\)', '', n or '').strip()
def evx(c, memo={}):
    if c not in memo:
        f = PUB + f'evx/{c}.js'; m = memo[c] = {}
        if os.path.exists(f):
            s = open(f, encoding='utf8').read(); E = json.loads(s[s.index(']=') + 2:].rstrip().rstrip(';'))
            for i in E['i']:
                if i.get('sub') and i['sub'] != '자회사':
                    for n in [i['no'], i.get('no0')] + [x[1] for x in i.get('fix', [])]:
                        if n: m[n] = cl(i['sub'])
    return memo[c]
own = collections.defaultdict(list)
for r in T['r']:
    if not r[4] & 1: own[r[1], r[3], r[5]].append(r)
S = {}; n = collections.Counter(); R = [r for r in T['r'] if r[4] & 1]
for r in R:
    a = r[6][0] if len(r) > 6 and r[6] else None
    tw = [x for x in own[r[1], r[3], r[5]] if x[0] in SUB.get(r[0], []) and (a is None or len(x) > 6 and x[6] and x[6][0] in (a, None))]
    k = r[2] + r[0]; tw = sorted({x[0] for x in tw})
    if len(tw) == 1: S[k] = CO[tw[0]][0]; n['스스로 낸 자회사'] += 1
    elif evx(r[0]).get(r[2]): S[k] = evx(r[0])[r[2]]; n['본문'] += 1
    else: S[k] = ''; n['이름 모름'] += 1
T['sub'] = S
D = {x['no'] + c: cl(x['sub']) for c, v in DEAL.items() for x in v if x.get('sub')}; T['ups'] = {u[7] + u[0]: D[u[7] + u[0]] for u in T['up'] if u[7] + u[0] in D}
bad = [r for r in R if r[2] + r[0] not in S]
if bad: raise SystemExit(f'자회사 표시가 빠진 줄 {len(bad)}')
open(PUB + 'today.js', 'w', encoding='utf8').write('window.PROTODAY=' + json.dumps(T, ensure_ascii=False, separators=(',', ':')))
print('자회사 줄', len(R), dict(n), '다가오는 날의 자회사 계약', len(T['ups']))
