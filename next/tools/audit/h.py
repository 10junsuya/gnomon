#!/usr/bin/env python3
"""감사기 H: 공시의 지금 상태, 올해 큰일, 지난 기한, 한 번뿐인 돈, 이름과 뜻, 계약의 한 해 몫, 견줄 회사. 온 회사에서 센다. 읽기만 한다
python3 -B tools/audit/h.py <dump.gz>   0이어야 하는 것(H1~H3, H5, H6)이 0이 아니면 떨어진다. '셈만'이라고 적은 것은 수만 말한다. 걸린 것은 OUT/h.json
화면 글(o2, q)과 공시 자료(evx), 공시 원문의 정정표를 따로 읽어 견준다. 화면이 쓰는 live.json 은 답으로 쓰지 않는다(H1b, H1c 는 원문에서 다시 셈)"""
import collections, gzip, json, os, re, sys
import base as B
F = B.Fin(); P = F.P; N = B.N; T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; HIT = collections.OrderedDict(); SOFT = {}
ASOF = os.environ.get('ASOF') or json.load(open(N + '/src/live.json'))['asof']; Y0 = '20260101'
def js(d, t):
    try: s = open(f"{N}/public/{d}/{t}.js", encoding='utf8').read(); return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0]
    except (OSError, ValueError): return {}
def src(f): return json.load(open(f'{N}/src/{f}.json', encoding='utf8'))
def add(k, *x): HIT.setdefault(k, []).append(list(x))
def sect(k, soft=0): HIT.setdefault(k, []); SOFT[k] = soft; return k
sq = lambda s: re.sub(r'[^가-힣A-Za-z0-9]', '', s or ''); EVX = {o['t']: js('evx', o['t']).get('i', []) for o in T}
def part(o, h):
    """개요 글에서 한 묶음의 줄들"""
    m = re.search(rf'(?ms)^{h} ?\n(.*?)(?=^(?:다가오는 날|이 회사에 물을 것|올해 큰일) ?|\Z)', o['o2']); return [l.strip() for l in m[1].split('\n') if l.strip()] if m else []
def born(i): return min([z for z in (str(i.get('old') or ''), i['d'], str(i.get('no0') or '')[:8]) if re.fullmatch(r'20\d{6}', z)] or [i['d']])
last = lambda i: max((i.get('fix') or [[i['d']]])[-1][0], i['d'])
BIG = {o['t']: part(o, '올해 큰일') for o in T}; DAY = {o['t']: part(o, '다가오는 날') for o in T}
def won(v):
    e = round(v / 1e8); return (f'{e // 10000}조' + (f' {e % 10000:,}억' if e % 10000 else '')) if e >= 10000 else f'{e:,}억' if v >= 9.95e8 else None
def size(t):
    q = P['Q'].index('2026Q3'); e = F.g(t, '2026Q3', 'eq'); r = [F.g(t, P['Q'][q - n], 'rev') for n in range(4)]; return (e if e and e > 0 else None), (sum(r) if all(v and v > 0 for v in r) else None)
# ── H1 지금 상태
K = sect('H1a 같은 회차의 사채가 올해 큰일에 두 번')
for o in T:
    C = collections.Counter(m[0] for l in BIG[o['t']] if (m := re.search(r'(?:전환|교환|신주인수권부)사채 제\d+회', l)) and '되사기' not in l and '되팔기' not in l)
    for k, v in C.items():
        if v > 1 and len({i['no'] for i in EVX[o['t']] if i['ty'] == 'cb' and k in i['t'] and i['d'] >= Y0}) < 2 or v > 1 and any(b.get('old') not in (None, 1) and str(b['old']) in (a['d'], a['no'][:8], str(a.get('no0', ''))[:8]) for a in EVX[o['t']] for b in EVX[o['t']] if a is not b and a['ty'] == b['ty'] == 'cb' and k in a['t'] and k in b['t']): add(K, o['t'], o['n'], k)
K = sect('H1b 법원이 멈췄거나 취소한 처분을 말없이 큰일에 적음'); K2 = sect('H1b2 과징금 취소 판결이 큰일에 없음'); K3 = sect('H1d 풀린 보증, 부결된 감자를 큰일에 적음'); K9 = sect('H1e 고친 공시가 처음 것과 따로 두 줄로 남음')
DOC = {}
def doc(t): return DOC.setdefault(t, B.docs(t)) if len(DOC) < 1 or t in DOC else (DOC.clear(), DOC.setdefault(t, B.docs(t)))[1]
def why(x):
    top = re.split(r'\n## 주요사항보고서', x)[0].split('\n')[:80]; return re.sub(r'\s+', '', ' '.join([l for l in top if re.match(r'\W*\d*\.?\s*정정 ?사유', l)] + [l.split(' | ')[1] for l in top if l.count(' | ') == 3]))
for o in T:
    t = o['t']; L = BIG[t]; txt = ' '.join(L); E = size(t)[0]
    for i in EVX[t]:
        if i['ty'] not in ('stop', 'law', 'guar', 'red') or not i.get('fix') or last(i) < Y0 or i.get('sub'): continue
        x = doc(t).get(i['fix'][-1][1], ['', '', ''])[2]; w = why(x) if x else ''
        hit = [l for l in L if sq(i['t'])[:9] and sq(i['t'])[:9] in sq(l) and (l[:8].replace('.', '') in (i['d'][2:], born(i)[2:], last(i)[2:]))]
        if i['ty'] == 'stop' and re.search(r'(?:집행정지|효력정지)[^/]{0,14}(?:인용|에따른)', w) and hit and not re.search('법원이|멈춰 둠|멈춰 두', ' '.join(hit)): add(K, t, o['n'], hit[0][:90])
        if i['ty'] == 'law' and re.match('벌금', i['t']) and re.search('판결.*취소', w) and last(i) >= Y0:
            a = max([B.num(z[1]) or 0 for h in i['fix'] for z in (h[2] if len(h) > 2 and h[2] else []) if '금액' in z[0] and len(z) > 2 and not re.search(r'\d', z[2])] or [0]) / 1e8
            if a and E and a / E >= .1 and '취소 판결' not in txt: add(K2, t, o['n'], round(a), round(a / E * 100))
        if hit and (i['ty'] == 'red' and '부결' in w or i['ty'] == 'guar' and re.search('해소|전액상환|채무면제', w) and re.search(r'보증금액[^|]*\| [\d,]+ \| -', x)) and not re.search('풀림|부결|거둬', ' '.join(hit)): add(K3, t, o['n'], hit[0][:90])
    S = collections.defaultdict(list)
    for i in EVX[t]:
        if i['ty'] in ('cb', 'paid', 'red') and i['d'] >= Y0 and not i.get('sub') and not i.get('off'): S[i['ty'], i['t']].append(i)
    for k, a in S.items():
        for b in a:
            if b.get('fix') and not b.get('no0') and any(z is not b and str(b.get('old')) in (z['d'], z['no'][:8], str(z.get('no0', ''))[:8]) and (k[0] != 'paid' or z.get('amt') == b.get('amt')) for z in a): add(K9, t, o['n'], k[1][:40], b['no'])
K = sect('H1c 9월 뒤에 주식으로 바뀐 사채의 만기를 처음 금액 그대로')
sys.path.insert(0, N + '/tools'); import proevx as V
BY, _ = V.load(B.EV + '/events-kr', B.EV + '/events-doc-kr')
for o in T:
    R = [r for r in BY.get(o['t'], []) if r[1] > '20260930' and re.search('전환청구권.*행사|교환청구권.*행사', re.sub(r'\s', '', r[3]))]; 
    for l in DAY[o['t']]:
        m = re.search(r'사채 만기.*?제(\d+)회.*?([\d,조 ]+억)', l)
        if m and any(re.search(rf'제?{m[1]}회', r[3]) for r in R): add(K, o['t'], o['n'], l[:90])
# ── H2 올해 큰일
K = sect('H2a 10%를 넘는 올해 공시가 큰일에 없고 더 있다는 말도 없음'); K1 = sect('H2b 지난해나 그 앞에 맺은 것을 올해 일처럼 적고 처음 해를 말하지 않음'); K2 = sect('H2c 같은 일이 두 줄'); K3 = sect('H2d 비율이 더 큰 일이 밀렸는데 작은 일이 앞에 있음')
MON = ('con', 'inv', 'ma', 'sell', 'paid', 'cb', 'coco', 'loan', 'guar', 'loss', 'cbback', 'give')
OV = src('live')['over']; gone = lambda i: i.get('off') or OV.get(i['no'], ['part'])[0] not in ('part', 'held', 'rid', 'trust', 'trust?')
def shown(i, L):
    a = won(i['amt']) if i.get('amt') else None; k = sq(re.sub(r' ?제\d+회', '', i['t']) if i['ty'] == 'coco' else i['t'])[:7 if i['ty'] == 'coco' else 10]; return any((a and a in l) or (re.search(r'올해 \d+건', l) and k and k in sq(l)) or (k and k in sq(l) and l[:8].replace('.', '') in (i['d'][2:], born(i)[2:], last(i)[2:])) for l in L)
def pct(t, i):
    e, r = size(t); b = r if i['ty'] in ('con', 'end') else e; c = (i.get('amt') or 0) / 1e8 / b * 100 if b else 0; q = i.get('pct') or 0; return max(c, q if not i.get('sub') and q < 5000 and re.search('자기자본|매출|자산', i.get('of') or '') else 0)
for o in T:
    t = o['t']; L = BIG[t]; more = any('건 더 있어요' in l for l in L); A = []
    for i in EVX[t]:
        if i['ty'] not in MON or gone(i) or i.get('u') or born(i) < Y0 or i.get('old') == 1 or not i.get('amt') or i.get('x'): continue
        if i['ty'] in ('guar', 'loan') and i.get('end') and i['end'] <= ASOF: continue   # 이미 끝난 보증
        p = pct(t, i)
        if p >= 10: A.append((round(p, 1), i))
    amt9 = {(i.get('amt'), i['d']) for i in EVX[t] if i['ty'] == 'ma'}; A = [(p, i) for p, i in A if not (i.get('sub') and i['ty'] in ('paid', 'cb') and (i['amt'], i['d']) in amt9)]   # 자회사의 증자를 모회사가 모두 받은 것은 한 일
    rd9 = lambda i: (re.search(r'제(\d+)회', i['t']) or [0, ''])[1]; co9 = {(i.get('amt'), rd9(i)) for i in EVX[t] if i['ty'] == 'coco'}; A = [(p, i) for p, i in A if not (i['ty'] == 'cb' and (i['amt'], rd9(i)) in co9)]   # 한 사채를 두 양식으로 알린 것 (JW신약 제10회)
    miss = [(p, i) for p, i in A if not shown(i, L) and not (i['ty'] == 'loan' and any('단기 차입' in l and '올해' in l for l in L)) and not (i['ty'] == 'cb' and any('전환사채, 사모, 올해' in l for l in L))]
    if miss and not more: p, i = max(miss, key=lambda z: z[0]); add(K, t, o['n'], p, i['ty'], won(i['amt']), i['t'][:40], i['no'])
    for z in o.get('ye') or []:
        i = next((i for i in EVX[t] if i['no'] == z[0]), None)
        if i and born(i) < Y0 and i['ty'] in ('con', 'inv', 'ma', 'sell', 'cb', 'paid') and not re.search(r'20\d\d년', z[4]): add(K1, t, o['n'], z[2], z[3][:40], born(i))
    if not o.get('ye'):
        for l in L:
            for i in EVX[t]:
                if i['ty'] in ('con', 'inv', 'ma', 'sell') and i.get('amt') and born(i) < Y0 and sq(i['t'])[:10] and sq(i['t'])[:10] in sq(l) and won(i['amt']) and won(i['amt']) in l and not re.search(r'20\d\d년|바뀜', l): add(K1, t, o['n'], l[:70], born(i)); break
    C = collections.Counter(re.sub(r'^\d\d\.\d\d(?:\.\d\d)? ', '', l) for l in L)
    for k, v in C.items():
        if v > 1: add(K2, t, o['n'], k[:80])
    if o.get('ye') and miss:
        low = [z for z in o['ye'] if (i := next((i for i in EVX[t] if i['no'] == z[0]), None)) and i['ty'] in MON and 0 < z[1] < max(p for p, _ in miss) * .45]
        top = max(miss, key=lambda z: z[0])
        if low and top[1]['ty'] not in ('guar', 'loan'): add(K3, t, o['n'], low[0][1], low[0][3][:30], top[0], top[1]['t'][:30], top[1]['no'])
# ── H3 지난 기한
K = sect('H3a 기한이 지난 거래소 안내를 앞일처럼')
sys.path.insert(0, N + '/tools'); from evpast import ahead, y8
for o in T:
    S = {(m[1], m[2], m[3]) for s in [o['o2'], *(' '.join(map(str, z[1:2])) for z in o['q']), *(z[1] for z in o['s'] if isinstance(z[1], str))] for m in re.finditer(r'(\d+)월 (\d+)일부터 (\d+)거래일 더 이어지면', s)}
    for m, d, n in S:
        if ahead(y8(m, d, ASOF + '000000'), int(n)) < ASOF: add(K, o['t'], o['n'], f'{m}월 {d}일부터 {n}거래일'); break
K = sect('H3b 이미 거래가 멈춘 회사에 언제 멈추냐고 물음')
ST = src('prostate')['co']
for o in T:
    if any('언제 멈춥니까' in z and '거래' in z for z in (o.get('fw') or [])) and re.search(r'매매거래가 [^.]*멈춰 있|거래가 멈춰 있', ' '.join([o['ov'], o['o2']] + [str(z[1]) for z in o['q']])): add(K, o['t'], o['n'])
# ── H4 한 번뿐인 돈
K = sect('H4 한 번뿐인 돈을 확인하지 못함', 1)
for o in T:
    if re.search(r'한 번뿐인 돈 ?\n확인 못 함', o['o2']): add(K, o['t'], o['n'])
K = sect('H4b 자산을 판 값이 손익계산서의 기타수익보다 큰데 이익이라고 함')
for o in T:
    m = re.search(r'한 번뿐인 돈 ?\n있음 (.*)', o['o2'])
    if m and re.search(r'(?:유형자산|토지|건물|투자부동산) ?매각 [\d,.]+억', m[1]): add(K, o['t'], o['n'], m[1][:90])
# ── H5 이름과 뜻
K = sect('H5a 빌려준 돈을 보증이라고 함'); K2 = sect('H5b 괄호가 깨진 제목')
for o in T:
    for l in DAY[o['t']]:
        if '보증이 끝나는 날' in l and '대여' in l: add(K, o['t'], o['n'], l[:80])
    for l in BIG[o['t']] + DAY[o['t']]:
        if re.search(r'\) \((?![^()]*\))|^[^()]*\)', l): add(K2, o['t'], o['n'], l[:80])
K = sect('H5c 매출 − 원가가 영업이익과 다른데 판관비가 빔')
for o in T:
    r = F.row(o['t'], '2026Q3')
    if r and all(r[F.C[k]] is not None for k in ('rev', 'cogs', 'op')) and r[F.C['sga']] is None and abs(r[F.C['rev']] - r[F.C['cogs']] - r[F.C['op']]) > max(.3, .002 * abs(r[F.C['rev']])): add(K, o['t'], o['n'])
K = sect('H5e 화면마다 끝자리가 다름(두 번 반올림)')
import math
r0 = lambda z: math.floor(z + .5); f0 = lambda e: (f'{e // 10000}조' + (f' {e % 10000:,}억' if e % 10000 else '')) if e >= 10000 else f'{e:,}억'
for o in T:
    X = ' '.join([str(z[1]) for z in o['q']] + [str(z[1]) for z in o['s']])
    for i in EVX[o['t']]:
        v = (i.get('amt') or 0) / 1e8
        if v < 10 or last(i) < Y0 or r0(round(v, 1)) == r0(v): continue
        bad, good = f0(r0(round(v, 1))), f0(r0(v))
        ti = re.sub(r'\s*(?:지분 (?:취득|처분)|,.*)$', '', i['t'])[:8]; X9 = ' '.join(z for z in re.split(r'(?<=[다까])[.?] ', X) if ti in z or i['ty'] in ('paid', 'cb', 'div') and re.search('증자|새 주식|사채|배당', z))
        if re.search(rf'(?<![\d,조] )(?<![\d,]){re.escape(bad)}', X9) and re.search(rf'(?<![\d,]){re.escape(good)}', X) is None and not any(r0((k.get('amt') or 0) / 1e8) == r0(round(v, 1)) for k in EVX[o['t']]): add(K, o['t'], o['n'], i['t'][:30], bad, good)
#--
if __name__ == '__main__':
    os.makedirs(B.OUT, exist_ok=True); json.dump(HIT, open(B.OUT + '/h.json', 'w'), ensure_ascii=False, indent=0)
    for k, v in HIT.items(): print(k + (' (셈만)' if SOFT[k] else ''), len(v), '건', len({x[0] for x in v}), '곳')
    sys.exit(any(v for k, v in HIT.items() if not SOFT[k]))
