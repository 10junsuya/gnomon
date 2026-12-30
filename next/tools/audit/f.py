#!/usr/bin/env python3
"""감사기 F: 공시의 큰일과 날짜, 서로 지우는 손익, 부호와 기준, 비중, 빈칸, 견줄 회사, 공급망. 온 회사에서 세고 0이 아니면 떨어진다. 읽기만 한다
python3 -B tools/audit/f.py <dump.gz>   걸린 것은 OUT/f.json"""
import collections, gzip, json, os, re, subprocess, sys
import base as B
F = B.Fin(); P = F.P; N = B.N; sys.path.insert(0, N + '/tools'); T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; HIT = collections.OrderedDict(); ASOF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/live.json')))['asof']; FROM = (lambda a: f'{int(a[:4]) - (int(a[4:6]) <= 3)}{(int(a[4:6]) - 4) % 12 + 1:02d}{a[6:]}')(ASOF)
def js(d, t):
    try: s = open(f"{os.environ.get('OLD_' + d.upper()) or N + '/public/' + d}/{t}.js", encoding='utf8').read(); return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0]
    except (OSError, ValueError): return {}
def src(f): return json.load(open(f'{N}/src/{f}.json', encoding='utf8'))
def add(k, *x): HIT.setdefault(k, []).append(list(x))
def sect(k): HIT.setdefault(k, []); return k
def last(i): return max((i.get('fix') or [[i['d']]])[-1][0], i['d'])
def md(s): return [f"{m[1] or '2026'}{int(m[2]):02d}{int(m[3]):02d}" for m in re.finditer(r'(?:(20\d\d)년 )?(\d{1,2})월 (\d{1,2})일', s)]
EA, PL, MG, EM = src('evamt')['no'], src('pledge')['co'], src('mergedate')['co'], src('evmore'); EVX = {o['t']: js('evx', o['t']).get('i', []) for o in T}
# F1 공시
K = sect('F1a 100억 넘는 공시가 석 달 안에 있는데 큰 공시가 없다고만 함')
for o in T:
    if o.get('b3t') and o['b3t'][0] == 0 and not o['b3t'][2]:
        L = [i for i in EVX[o['t']] if i['d'] >= FROM and i['no'] not in src('live')['over'] and not i.get('old') and not i.get('off') and not i.get('u') and i.get('ty') in ('con', 'inv', 'ma', 'sell', 'paid', 'cb', 'loan', 'guar', 'burn', 'buy', 'give', 'merge', 'cbback', 'coco') and ((i.get('amt') or 0) >= 1e10 or EA.get(i['no'], [0])[0] >= 100)]
        if L: add(K, o['t'], o['n'], [[i['no'], i['ty'], round((i.get('amt') or 0) / 1e8), i['t'][:30]] for i in L[:3]])
K = sect('F1b 본문에 이름 붙은 금액이 100억 넘는데 큰일의 문장에 금액이 없음')
for o in T:
    for z in o['b3'] + o['top']:
        if EA.get(z[0], [0])[0] >= 100 and not re.search(r'[\d,.]+[억조]', z[-1]): add(K, o['t'], o['n'], z[-1][:120])
K = sect('F1c 최대주주 담보가 석 달 안에 있거나 두 달 안에 끝나는데 큰일에 없음'); K2 = sect('F1d 담보가 끝나는 날이 다가올 날짜에 없음')
for o in T:
    r = PL.get(o['t'])
    if not r or r['z'] >= r['h']: continue
    e = [x[0] for x in r['e'] if x[0] >= ASOF]
    if r['l'] >= FROM and not any(z[0] == r['no'] for z in o['b3']) and len(o['b3']) < 5: add(K, o['t'], o['n'], r['no'], r['l'], r['h'], r['z'])
    if e and not any(c[0] == e[0] and c[2] == 'pledge' for c in o['come']): add(K2, o['t'], o['n'], e[0])
K = sect('F1e 개요의 다가오는 날보다 이른 날이 있는데 말하지 않음')
for o in T:
    d = md(o.get('fd') or ''); c = [x[0] for x in o['come'] if x[0] >= ASOF]
    if d and c and min(c) < min(d) and '정리매매' not in o.get('fd', ''): add(K, o['t'], o['n'], min(c), o['fd'][:90])
K = sect('F1f 땅이나 건물, 사업을 파는데 지분을 넘기는 날')
for o in T:
    for c in o['come']:
        if c[2] in ('sell', 'ma') and '지분을' in c[3] and re.search(r'토지|건물|필지|번지|부동산|사옥|유형자산|사업부', c[5]) and not re.search('지분|주식(?!회사)', c[5]): add(K, o['t'], o['n'], c[3], c[5][:50])
K = sect('F1g 빌린 돈이 아니라 한도인데 빌린 돈처럼')
for o in T:
    for w, z in [('공시', x) for x in o['b3'] + o['top']]:
        if EM['lim'].get(z[0]) == 1 and z[1] == 'loan' and '한도' not in z[-1]: add(K, o['t'], o['n'], z[-1][:100])
    for z in o['q']:
        if EM['lim'].get(str(z[3])) == 1 and '한도' not in z[1]: add(K, o['t'], o['n'], z[1][:120])
# F2 서로 지우는 것
SIDE = {'금융손익': re.compile('금융(?:손익|손실|이익|수익|비용|원가)'), '기타손익': re.compile('기타(?:영업외)?(?:손익|손실|이익|수익|비용)')}; JB = {}
def jb(t):
    if t not in JB: JB[t] = js('jb', t)
    return JB[t]
K = sect('F2a 금융손익과 기타손익이 반 넘게 지우는데 한쪽만 가장 크다고 함')
for o in T:
    g = {x[0]: x for x in (jb(o['t']).get('niw') or {}).get('g') or []}
    if '금융손익' not in g or '기타손익' not in g: continue
    A, C = g['금융손익'], g['기타손익']; opp = lambda a, b: a * b < 0 and abs(a + b) < .5 * max(abs(a), abs(b)) and min(abs(a), abs(b)) >= 1
    ch, lv = opp(A[1] - A[2], C[1] - C[2]), opp(A[1], C[1])
    for w, z in [('개요', o['ov'])] + [('질문', x[1]) for x in o['q']] + [('대본', ' '.join(x[1])) for x in o['s']]:
        for m in re.finditer(r'[^\n]*?(?:[가-힣][.?] |$)', z):
            s = m[0]
            if '가장' not in s or re.search('모두 더해 보면|그 안에서', s): continue   # 묶음 속에서 무엇이 가장 큰지 말한 것은 묶음을 견준 말이 아니다
            k = [k for k, r in SIDE.items() if r.search(s)]
            if len(k) != 1: continue
            other = SIDE['기타손익' if k[0] == '금융손익' else '금융손익']; L = '사이에서' in s or '깎은 것은' in s
            if (lv if L else ch) and not other.search(z): add(K, o['t'], o['n'], w, s[:160]); break
K = sect('F2b 이익 줄과 손실 줄이 짝인데 한쪽만 순이익을 바꾼 항목으로 셈')
for o in T:
    th = (jb(o['t']).get('niw') or {}).get('th') or []; S = collections.defaultdict(list)
    for z in th:
        m = re.match(r'(.*?)(이익|손실|수익|비용|차익|차손)(?:\([^)]*\))?$', re.sub(r'\s', '', str(z[0])))
        if m and m[1] and len(z) < 7: S[m[1]].append(z)
    for k, L in S.items():
        if len(L) > 1 and k not in ('이자', '수수료', '임대', '금융', '기타'): add(K, o['t'], o['n'], k, [[z[1], z[2], z[3]] for z in L])
K = sect('F2c 환율과 파생상품을 더했다는데 못 읽은 환율 줄이 있음'); FT = json.load(open(N + '/tools/fxtab.json'))
for o in T:
    for z in o['q']:
        if z[0] != 'v:fx': continue
        n = jb(o['t']).get('niw') or {}; M = [x for x in n.get('th') or [] if x[0] in ('fx', 'firm', 'dsell', 'dmix') or x[0] == 'val' and re.search('파생', ' '.join(map(str, x[5] or [])))]
        if not any(x[0] == 'fx' for x in M): add(K, o['t'], o['n'], z[1][:140]); continue
        m = re.search(r'환율과 파생상품이 ((?:[\d,.]+조 ?)?(?:[\d,.]+억)?) 원 (이익|손실)', z[1]); s = sum(x[2] for x in M)
        if m:
            v = sum(float(x[1].replace(',', '')) * u for x, u in ((re.search(r'([\d,.]+)조', m[1]), 1e4), (re.search(r'([\d,.]+)억', m[1]), 1)) if x)
            if (s < 0) != (m[2] == '손실') or abs(abs(s) - v) > max(1, abs(s) * .04): add(K, o['t'], o['n'], round(s, 1), z[1][:140])
K = sect('F2d 장기와 유동성 빚이 거꾸로 움직였는데 한쪽만 말함'); DEBT = re.compile('차입금|차입부채|사채|유동성.*(?:부채|채무)'); NEAR = lambda k: re.search('유동성|단기|^유동|1년안', k) and not re.search('비유동|1년뒤', k)
for o in T:
    M = [m for m in js('bm', o['t']).get('m') or [] if m['z'] == 'bs' and DEBT.search(re.sub(r'\s', '', m['k'])) and min(m['a'], m['b']) >= 0]
    for i, x in enumerate(M):
        for y in M[i + 1:]:
            a, b = x['b'] - x['a'], y['b'] - y['a']
            if bool(NEAR(re.sub(r'\s', '', x['k']))) != bool(NEAR(re.sub(r'\s', '', y['k']))) and a * b < 0 and abs(a + b) < .5 * max(abs(a), abs(b)):
                for m in (x, y):
                    l = next((l for l in o['ov'].split('\n') if re.match(r'\W*' + re.escape(re.sub(r'^\d+[.)]\s*', '', m['k'])[:12]) + r'[^\n]*작년 말', l)), '')
                    if l and not re.search('둘을 더하면', l): add(K, o['t'], o['n'], l[:160])
K = sect('F2e 둘을 더하면 줄었는데(늘었는데) 다른 빚 줄까지 더하면 거꾸로인 것을 말하지 않음')
for o in T:
    M = [m for m in js('bm', o['t']).get('m') or [] if m['z'] == 'bs' and DEBT.search(re.sub(r'\s', '', m['k'])) and min(m['a'], m['b']) >= 0]; A, Z = sum(m['a'] for m in M), sum(m['b'] for m in M)
    for l in o['ov'].split('\n'):
        q = re.search(r'작년 말.*둘을 더하면 .*?(늘었어요|줄었어요)', l)
        if q and len(M) > 2 and abs(Z - A) >= max(1, A * .005) and (Z > A) != (q[1] == '늘었어요') and '까지 더하면' not in l: add(K, o['t'], o['n'], l[:200], round(A, 1), round(Z, 1))
# F3 거꾸로와 기준
def below():
    s = open(os.environ.get('OLD_BELOW') or N + '/public/below.js', encoding='utf8').read(); return json.JSONDecoder().raw_decode(s[s.index('{', s.index('=')):])[0]['co']
BL = below(); K = sect('F3a 비용을 괄호로 적은 표의 처분손실을 되돌렸다고 함'); K2 = sect('F3b 연결 화면에 별도 숫자, 별도 화면에 연결 숫자')
for t, x in BL.items():
    if t not in F.co or not x.get('o'): continue
    con = F.co[t][3] == '연결'; tx = None
    for r in x['o']:
        if con and re.fullmatch(r'재무제표 주석', r[3]) or not con and '연결' in r[3]: add(K2, t, F.co[t][0], r)
        if r[1] < 0 and re.search('(?:처분손실|폐기손실|염가)', r[0]):
            tx = tx or B.text(t); q = re.escape(r[0]).replace(r'\ ', ' ?')
            for l in re.findall(rf'(?m)^[^\n]*{q}[^\n]*$', tx):
                v = [B.num(z) for z in l.split('|')[1:]]; v = [z for z in v if z is not None]
                if len(v) in (2, 4) and v[0] < 0 and v[1] < 0: add(K, t, F.co[t][0], l[:120]); break
K = sect('F3c 1년 전 칸이 없는 새 회사에서 누적을 1년 전으로')
for t, v in F.co.items():
    if not os.path.exists(f'{N}/public/jb/{t}.js'): continue
    s = B.sect(B.text(t), rf"{'2' if v[3] == '연결' else '4'}-\d+\. [^\n]*손익계산서")[:1500]; i = s.find('3개월')
    if i >= 0 and '누적' in s and s[s.rfind('\n', 0, i) + 1:s.find('\n', i)].count('3개월') == 1: add(K, t, v[0])
K = sect('F3d 까닭이라는 금액의 방향이 석 달의 방향과 거꾸로')
for o in T:
    j = jb(o['t'])
    for w in j.get('why') or []:
        h = (j.get('head') or {}).get(w.get('of'))
        if h and None not in h and w.get('amt') and (h[0] - h[1]) * w['amt'] < 0 and w['pro'] and w['pro'][0][:40] in o['ov'] and '닿은 것' in o['ov']: add(K, o['t'], o['n'], w['of'], w['t'], w['pro'][0][:100])
# F4 제품
def fact(t): return js('fact', t)
K = sect('F4a 올해 표에 없는 줄을 빼고 100으로 다시 나눈 지난해 비중')
for o in T:
    f = fact(o['t']); Z, S = f.get('now') or {}, f.get('sold') or {}
    if not o.get('sr') or not S.get('t') or not (.98 < (S.get('k') or 0) < 1.02) or Z.get('up') or Z.get('gr') or S.get('gr') or (Z.get('lt') or {}).get(str(f.get('y'))): continue   # 표가 스스로 적은 지난해 합계로 나눈 것(lasttot.py)은 바탕이 옳다
    c = next((x for x in Z.get('l') or [] if str(x[0]) == str(f.get('y'))), None)
    if not c: continue
    for (n, a, b), v in zip(o['sr'], c[1]):
        s = [r for r in S['r'] if r[3] and v > 0 and abs(r[3] / v - 1) < .003]
        if b is not None and s and abs(b - s[0][4]) > 3 and sum(max(0, x) for x in c[1]) < .985 * S['t']: add(K, o['t'], o['n'], n, a, round(b, 1), s[0][4]); break
K = sect('F4b 올해 표가 회사 매출과 맞는데 못 읽었다고 함'); import gzip as _g, prosaleq as _Q, saletot as _X
J = json.load(_g.open(N + '/tools/saleq.json.gz'))
for t in F.co:
    f = fact(t)
    if not f or f.get('now') or f.get('nowf') or t in J['r'] or F.co[t][4] != '12' or f.get('ot') or str(f.get('y')) >= '2026': continue
    z = (F.P.get('n9') or {}).get(t, {}).get('rev'); q = [F.g(t, x, 'rev') for x in ('2026Q1', '2026Q2', '2026Q3')]; R = z[0] if z else sum(q) if None not in q else None
    if not R: continue
    s = B.text(t); D9 = _Q.body(s)
    if _X.read(D9, R, _Q.when, _Q.nowof(s, D9)): add(K, t, F.co[t][0])
K = sect('F4c 가동률 칸에 만든 개수 같은 다른 숫자')
for t in F.co:
    for m in fact(t).get('make') or []:
        z = m.get('q3')
        if z and z[0] is not None and '%' not in z[4]:
            v = [x.strip() for x in z[4].split('|')]; v = [x for x in v if re.search(r'\d', x) and not re.search('[가-힣A-Za-z]', x)]
            if len(v) == 3 and not any('.' in x for x in v):
                a, b, r = (float(re.sub(r'[^\d.]', '', x) or 0) for x in v)
                if a and b and min(abs(b / a * 100 - r), abs(a / b * 100 - r)) > 3 and r == z[0]: add(K, t, F.co[t][0], z[4][:90])
# F5 빈칸
K = sect('F5a 같은 줄이나 한 해에서 9달을 빼면 셈할 수 있는데 빈 손익 칸'); r = subprocess.run([sys.executable, '-B', N + '/tools/colfill.py', B.FIL, '--count'], capture_output=True, text=True); m = re.search(r'빈 칸 (\d+) (.*)', r.stdout); (add(K, '못 돌림', r.stderr[-150:]) if not m else [add(K, x[0], x[1]) for x in eval(m[2])])
# F6 비교 (은행의 업종 묶음에는 은행 지주회사가 손으로 들어 있어 뺀다)
PA = json.load(open(N + '/tools/parent.json')); K = sect('F6a 견줄 회사에 제 자회사나 모회사가 듦'); K2 = sect('F6b 견줄 회사의 업종이 업종 묶음과 다른데 말하지 않음')
for o in T:
    v = [c for c in o.get('vs') or [] if c != o['t'] and c in F.co]
    for c in v:
        if (PA.get(c) or [0])[0] == o['t'] or (PA.get(o['t']) or [0])[0] == c: add(K, o['t'], o['n'], F.co[c][0])
    if len(v) > 1 and F.co[o['t']][2] != '은행' and sum(F.co[c][2] != F.co[o['t']][2] for c in v) * 2 > len(v) and '다른 업종이에요' not in o.get('vr', '') and F.co[o['t']][2] in o.get('vr', ''): add(K2, o['t'], o['n'], F.co[o['t']][2], [F.co[c][2] for c in v][:4])
K = sect('F6c 화면에 찌꺼기 숫자')
for o in T:
    if re.search(r'(?m)^\s*0\s*$', o.get('vr', '')): add(K, o['t'], o['n'])
# F7 공급망
K = sect('F7a 연결에 안 드는 회사의 매출처를 고객으로')
for t in F.co:
    f = fact(t)
    if not f.get('ot'): continue
    s = B.text(t); ot = [re.sub(r'\s|와 그 종속회사', '', x) for x in f['ot']]
    for c in f.get('cust') or []:
        for x in c[2] or []:
            q = next((y for y in x if isinstance(y, str) and len(y) > 25), '')
            i = s.find(q[-60:]) if q else -1
            if i < 0: continue
            H = re.findall(r'(?m)^(?:[■◆▶○●]|\[[^\]]{2,20}\]) ?([^\n]{2,30})$', s[max(0, i - 9000):i])
            if H and any(re.sub(r'\s|\(주\)|㈜|주식회사', '', H[-1]).startswith(z) for z in ot): add(K, t, F.co[t][0], c[0], H[-1]); break
K = sect('F7b 매입처 이름의 맨 앞이 빠짐')
for t in F.co:
    f = fact(t)
    for z in (f.get('buy') or []) + ((f.get('bq') or {}).get('r') or []):
        if not z.get('s') or len(z['s']) < 2 or not z.get('q'): continue
        l = next((c for c in reversed(z['q'].split('|')) if c.count(',') >= 1 and re.search(r'㈜|\(주\)|주식회사', c)), ''); a = re.sub(r'\s|㈜|\(주\)|주식회사', '', l.split(',')[0])
        if l and re.fullmatch(r'[A-Z][A-Z&]{1,7}|[가-힣]{2,10}', a) and re.search(r'㈜|\(주\)|주식회사', l.split(',')[0]) and not any(a in re.sub(r'\s|㈜|\(주\)|주식회사', '', s[0]) for s in z['s']) and all(re.sub(r'\s|㈜|\(주\)|주식회사', '', s[0]) in re.sub(r'\s|㈜|\(주\)|주식회사', '', l) for s in z['s']): add(K, t, F.co[t][0], l[:90], [s[0] for s in z['s']][:3])
K = sect("F7c 이름을 가린 주요 매출처 표가 매출과 맞는데 안 보임"); CT = src('custtab')['r']; import custtab as _C
for t in F.co:
    if F.co[t][4] != '12' or t in CT: continue
    q = [F.g(t, x, 'rev') for x in ('2026Q1', '2026Q2', '2026Q3')]
    if None in q or not sum(q): continue
    if _C.masked(B.text(t), sum(q)): add(K, t, F.co[t][0])
# F8 비율의 바탕, 나중에 바뀐 금액, 한 번뿐인 돈
WH = src('evwho'); BS = {'자기자본': 'eq', '자산': 'assets', '최근 매출': 'rev', '매출': 'rev'}; K = sect('F8a 자회사 기준 비율을 이 회사 연결의 비율이라고 함')
def bases(t, k):
    if k != 'rev': return [x for x in (F.g(t, q, k) for q in ('2025Q4', '2026Q3', '2026Q2', '2024Q4')) if x and x > 0]
    return [sum(r) for a in (['2025Q4', '2026Q1', '2026Q2', '2026Q3'], [f'2025Q{i}' for i in range(1, 5)], [f'2024Q{i}' for i in range(1, 5)]) for r in [[F.g(t, q, k) for q in a]] if None not in r]
for o in T:
    for i in EVX[o['t']]:
        z = WH.get(i['no']); k = BS.get(i.get('of'))
        if not i.get('sub') or not z or len(z) < 4 or not k or not i.get('amt') or not i.get('pct'): continue
        r = [i['pct'] / (i['amt'] / 1e8 / b * 100) for b in bases(o['t'], k)]
        if r and all(x > 1.35 or x < 1 / 1.35 for x in r): add(K, o['t'], o['n'], i['sub'], i['of'], i['pct'])
K = sect('F8b 한 번뿐인 돈이 없다고 말할 수 있는 표시(n1)가 사라짐'); n1 = sum(bool((jb(o['t']).get('niw') or {}).get('n1')) for o in T); n1 < 250 and add(K, '모두', n1)
#--
if __name__ == '__main__':
    os.makedirs(B.OUT, exist_ok=True); json.dump(HIT, open(B.OUT + '/f.json', 'w'), ensure_ascii=False, indent=0)
    for k, v in HIT.items(): print(k, len(v), '건', len({x[0] for x in v}), '곳')
    sys.exit(any(HIT.values()))
