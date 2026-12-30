#!/usr/bin/env python3
"""감사기 E: 누구의 일인가, 맞물린 손익, 단위, 여러 번 고친 계약, 까닭, 끝난 일의 말. 온 회사에서 세고 0이 아니면 떨어진다(남겨 둔 것은 아래 KEEP 에 까닭과 함께). 읽기만 한다
python3 -B tools/audit/e.py <dump.gz>   (dump: bash tools/audit/dump.sh <dump.gz>)   걸린 것은 OUT/e.json"""
import gzip, json, os, re, subprocess, sys, collections
import base as B
F = B.Fin(); P = F.P; N = B.N; sys.path.insert(0, N + '/tools'); import whose as W  # noqa
HIT = collections.OrderedDict(); T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; Q9 = ('2026Q1', '2026Q2', '2026Q3')
def js(d, t):
    try: s = open(f'{N}/public/{d}/{t}.js', encoding='utf8').read(); return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0]
    except (OSError, ValueError): return {}
def add(k, *x): HIT.setdefault(k, []).append(list(x))
def sect(k): HIT.setdefault(k, [])
def says(o): return [('개요', z) for z in re.split(r'\n|(?<=요\.) ', o['ov'])] + [('질문', z[1]) for z in o['q']] + [('대본', x) for z in o['s'] for x in z[1]] + [('공시', str(x[-1])) for x in o['b3']]
def run(k, *a, rx):
    r = subprocess.run([sys.executable, '-B', *a], cwd=N, capture_output=True, text=True, env={**os.environ, 'OUT': ''}); s = r.stdout.split('\n')[0]; m = re.search(rx, s)
    if r.returncode or not m: add(k, '못 돌림', (r.stderr or s)[-200:])
    elif int(m[1]): add(k, s[:300])
# E1 누구의 일인가
K = 'E1a 연결에 안 드는 회사의 매출 구성, 공장, 재료, 고객'; sect(K); 'FAST' in os.environ or run(K, 'tools/whosefix.py', '--count', rx=r'줄 (\d+) ')
K = 'E1b 자회사 일의 비율이 누구 것인지 없음'; sect(K); WH = json.load(open(N + '/src/evwho.json'))
for o in T:
    X = {i['no']: i for i in js('evx', o['t']).get('i', []) if i.get('sub')}
    for z in o['b3'] + o['top']:
        if z[0] in X and re.search(r'(?:자기자본|자산|매출)의 [\d.,]+[%배]', z[-1]) and not re.search(r'그 자회사 (?:자기자본|자산|매출)의|연결 (?:자기자본|매출|자산)|그 자회사 매출의|이 회사 매출의', z[-1]): add(K, o['t'], o['n'], z[-1][:200])
    for z in o['q']:
        z[3] = z[3][1] if isinstance(z[3], list) and len(z[3]) > 1 else z[3]
        if isinstance(z[3], str) and z[3] in X and re.search(r'(?:자기자본|매출)의 [\d.,]+[%배]', z[1]) and not re.search('연결|그 자회사', z[1]): add(K, o['t'], o['n'], z[1][:200])
s = open(N + '/public/today.js', encoding='utf8').read()
for r in json.loads(s[s.index('{'):s.rindex('}') + 1])['r']:
    if r[4] & 1 and len(r) > 6 and r[6] and len(r[6]) > 9 and r[6][1] is not None and r[6][9] in ('자기자본', '자산', '최근 매출', '매출'): add(K, r[0], r[2], r[6][1], r[6][9])
K = 'E1c 고객이 자기 자신, 자회사 매출의 %만 있는 10% 고객'; sect(K); CM = json.load(open(N + '/src/chainmore.json')); CT = json.load(open(N + '/src/custtab.json'))['r']
for t in F.co:
    f = js('fact', t); me = W.key(F.co[t][0]); T9 = f.get('top') or CM['top'].get(t) or {}
    for n in [r[0] for r in T9.get('r') or []] + [r[1] for r in (CM['nm'].get(t) or {}).get('r') or []] + [r[0] for r in (CT.get(t) or {}).get('r') or []] + [r[0] for r in f.get('cust') or []]:
        z = W.key(n)
        if len(me) > 1 and (z == me or len(me) >= 4 and z.startswith(me) and re.match(r'와|과|및|그|외|등|연결', z[len(me):])): add(K, t, F.co[t][0], n)
K = 'E1d 부문의 합이 연결 매출과 안 맞는 제품표를 이 회사 비중으로 말함'; sect(K)
for t in F.co:
    f = js('fact', t); z = f.get('now')
    if z and any(re.search(r'매출 ?원가|매출 ?총이익|영업 ?비용', r[1]) for r in z['r']): add(K, t, F.co[t][0], [r[1] for r in z['r']][:4])
# E2 맞물린 손익: 서로 거꾸로 움직여 반 넘게 지우는 환율, 확정계약, 파생상품 가운데 한쪽 금액만 말한 문장
K = 'E2a 서로 지우는 손익의 한쪽만 말함'; sect(K); DER = re.compile('파생|선도|스왑|선물|옵션')
def won(v): a = round(abs(v)); return (f'{a // 10000}조' + (f' {a % 10000:,}억' if a % 10000 else '') if a >= 10000 else f'{a:,}억' if abs(v) >= 10 else f'{abs(v):.1f}억') + ' 원'
def der(z):
    V = [(bool(DER.search(q.split(' | ')[0])), max([int(re.sub(r'\D', '', c) or 0) for c in q.split(' | ')[1:]] or [0])) for q in z[5] or []]; t = sum(v for _, v in V); return sum(v for d, v in V if d) / t if t else 0
def grp(z): return '환율' if z[0] == 'fx' else '계약' if z[0] == 'firm' else '파생' if z[0] in ('dsell', 'dmix') or z[0] in ('val', 'fmix') and der(z) >= .5 else ''
def opp(u, v): return u * v < 0 and abs(u + v) < .5 * max(abs(u), abs(v))
for o in T:
    M = [z for z in (js('jb', o['t']).get('niw') or {}).get('th') or [] if len(z) > 5 and grp(z)]
    if not any(grp(x) != grp(y) and max(abs(x[2]), abs(x[3]), abs(y[2]), abs(y[3])) >= 1 and (opp(x[2] - x[3], y[2] - y[3]) or opp(x[2], y[2])) for i, x in enumerate(M) for y in M[i + 1:]): continue
    a = sum(z[2] for z in M); OV = o['ov']; full = '거꾸로 움직' in OV or '서로 메우는' in OV
    for k, x in says(o):
        for z in M:
            if abs(z[2]) >= max(3, 1.5 * abs(a)) and re.search(r'(?:환율|환율을 묶|파생|확정계약|금융상품|금융자산)[^.]{0,60}?(?<![\d,])' + re.escape(won(z[2])), x) and not re.search('거꾸로|서로|메우|더하면', x) and not (k == '개요' and full): add(K, o['t'], o['n'], k, grp(z), round(z[2], 1), round(a, 1), x[:220]); break
# E3 단위
K = 'E3 원재료 금액의 단위가 원문 표와 다름, 가동률 칸에 생산실적'; sect(K); 'FAST' in os.environ or (run(K, 'tools/unitfix.py', '--count', rx=r'줄 (\d+) 줄'), run(K, 'tools/unitfix.py', '--count', rx=r'생산실적 (\d+) '))
# E4 고친 공시: 10% 넘는 일의 금액이 20%, 끝나는 날이 90일 넘게 석 달 안에 바뀌었는데 큰일에 없음. 여러 번 고친 계약을 마지막 날짜 하나로 적음
import datetime
def dd(x): return datetime.date(int(x[:4]), int(x[4:6]), int(x[6:]))
K, K2 = 'E4a 크게 고친 공시가 큰일에 없음', 'E4b 여러 번 고친 계약을 한 날짜로'; sect(K); sect(K2); OV9 = {k for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['over'].items() if v[0] == 'con'}   # 해지된 계약은 해지 공시가 큰일에 있다
for o in T:
    seen = {x[0] for x in o['b3'] + o['top']}; X = js('evx', o['t']).get('i', []); LV = {x[0]: x[-1] for x in o['b3'] + o['top']}
    for i in X:
        L = [f for f in i.get('fix') or [] if (lambda a: f'{int(a[:4]) - (int(a[4:6]) <= 3)}{(int(a[4:6]) - 4) % 12 + 1:02d}{a[6:]}')((json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof'])) <= f[0] <= json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof']]; z = WH.get(i['no']); p = (z[1] or 0) if z and i.get('sub') else i.get('pct') or 0
        if i.get('ty') == 'con' and i['no'] in LV and '계약 금액이' in LV[i['no']]:
            A = [f[0] for f in i.get('fix') or [] if f[0] >= '20260701' and any('금액' in r[0] and '매출' not in r[0] and re.sub(r'\D', '', str(r[1])) != re.sub(r'\D', '', str(r[2])) and len(re.sub(r'\D', '', str(r[1]))) > 7 for r in f[2] or [])] if all(len(f) > 2 for f in i.get('fix') or []) else []
            if len(set(A)) > 1 and '번 고쳐' not in LV[i['no']] and '공시를 고쳤어요' not in LV[i['no']]: add(K2, o['t'], o['n'], i['no'], A, LV[i['no']][:160])
        if not L or i.get('off') or i.get('u') or p < 10 or i['no'] in OV9 or i['no'] in seen or i['ty'] in ('ceo', 'etc', 'mkt', 'perf', 'plan') or i.get('end') and i['end'] <= json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof'] and i['ty'] in ('guar', 'loan', 'lend', 'pledge'): continue
        R = [r for f in L for r in (f[2] if len(f) > 2 and isinstance(f[2], list) else [])]; n1 = lambda x: (lambda m: int(m[0].replace(',', '')) if m else 0)(re.search(r'\d[\d,]*', str(x))); d9 = lambda x: (lambda m: datetime.date(int(m[-1][0]), min(12, max(1, int(m[-1][1]))), min(28, max(1, int(m[-1][2])))) if m else None)(re.findall(r'(20\d\d)\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})', str(x)))
        A = [(n1(r[1]), n1(r[2])) for r in R if re.search('금액|총액', r[0]) and not re.search('매출|자기자본|자산|발행가|주가|전환가|행사가|잔액', re.sub(r'금액 ?(?:총액)? ?(?:\(원\))? ?매출액 ?대비', '', r[0]))]; A = [x for x in A if min(x) > 1e8]; big = bool(A) and i.get('amt') and A[-1][1] == i['amt'] and abs(A[-1][1] / A[0][0] - 1) >= .2
        E = [(d9(r[1]), d9(r[2])) for r in R if re.search('종료일|기일', r[0])]; E = [x for x in E if None not in x]; far = i['ty'] not in ('cb', 'paid') and bool(E) and abs((E[-1][1] - E[0][0]).days) >= 93
        if big or far: add(K, o['t'], o['n'], i['no'], i['ty'], round(p, 1), i.get('a0'), i.get('amt'), i.get('e0'), i.get('end'), i.get('t', '')[:40])
# E5 끝난 일의 '사기로, 팔기로'  E6 이름이 잘린 물음 제목  E7 쉬운 말로 옮기지 않은 원문 따옴표(개요)
K, K2, K3 = 'E5 이미 끝난 일을 사기로, 팔기로 했다고 함', 'E6 이름이 잘린 물음 제목', 'E7 개요의 어려운 원문 따옴표'; sect(K); sect(K2); sect(K3)
for o in T:
    for x in o.get('tn') or []: add(K, o['t'], o['n'], x)
    for i, a, L in o.get('hd') or []:
        h = L or a
        if re.match(r"(?:INC|Inc|LTD|Ltd|LLC|Corp|S\.A|GmbH|PTE|Pte)\b|[.,)\]·]|주\)|(?:은|는|을|를|의|와|과|에) ", h) or a.count('(') != a.count(')') or a.count('‘') != a.count('’'): add(K2, o['t'], o['n'], i, a[:120])
    for q in re.findall(r'“([^”]{12,})”', o['ov']): add(K3, o['t'], o['n'], q)
# E8 화면 말에 사람 이름 (people.json 에 있는 세 자 이름이 그 회사의 말에 나옴)
K = 'E8 사람 이름'; sect(K); PN = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/../../src/people.json", encoding='utf8'))
for o in T:
    X = {n for no in set(re.findall(r'20\d{12}', json.dumps(js('evx', o['t'])))) for n in PN.get(no, []) if len(n) == 3}
    for k, x in (says(o) if X else []):
        for n in X:
            if re.search(rf'(?<![가-힣]){n}', x): add(K, o['t'], o['n'], k, n, x[:120])
def end():
    for k in HIT: print(k, len(HIT[k]), '건', len({x[0] for x in HIT[k]}), '곳')
    B.dump('e', HIT); sys.exit(any(HIT.values()))
if __name__ == '__main__': end()
