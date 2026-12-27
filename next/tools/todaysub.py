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
# 쓸 곳은 큰 돈부터 억으로. 표의 차례대로 적으면 가장 큰 것이 뒤에서 잘린다 (비트맥스 다른 회사 주식 317억)
def eok(v): return f'{round(v / 1e8):,}억 원' if v >= 9.5e8 else f'{v / 1e8:.1f}억 원' if v >= 1e7 else f'{round(v / 1e4):,}만 원'
def uses(c, no):
    f = PUB + f'evx/{c}.js'
    if not os.path.exists(f): return ''
    s = open(f, encoding='utf8').read(); i = next((i for i in json.loads(s[s.index(']=') + 2:].rstrip().rstrip(';'))['i'] if i['no'] == no), None)
    q = next((x[1] for x in (i or {}).get('raw', []) if x[0] == '자금 용도'), ''); L = [(m[1].strip(), int(m[2].replace(',', ''))) for m in re.finditer(r'([가-힣 ]+?) ([\d,]{6,})원', q)]
    return '' if '…' in q or len(L) < 2 else ', '.join(f'{a} {eok(v)}' for a, v in sorted(L, key=lambda z: -z[1]))
for r in T['r']:
    if r[3] in ('paid', 'cb', 'bw', 'eb') and r[6] and re.search(r'자금 [\d,]{6,}', str(r[6][2])):
        u = uses(r[0], r[2]); h = re.split(r'(?:^|(?<=[.,] ))(?=[가-힣 ]*자금 [\d,]{6,})', r[6][2], maxsplit=1)[0]
        if u: r[6][2] = h + u; n['쓸 곳'] += 1
bad = [r for r in R if r[2] + r[0] not in S]
if bad: raise SystemExit(f'자회사 표시가 빠진 줄 {len(bad)}')
open(PUB + 'today.js', 'w', encoding='utf8').write('window.PROTODAY=' + json.dumps(T, ensure_ascii=False, separators=(',', ':')))
print('자회사 줄', len(R), dict(n), '다가오는 날의 자회사 계약', len(T['ups']))
