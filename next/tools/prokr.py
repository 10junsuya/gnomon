# Pro 회사 찾기 · 회사 화면이 쓰는 한국 회사 분기 재무 (단위 억 원). public/prokr.js 로 내보낸다.
import collections, json, glob, gzip, os
D = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'kr')
ix = json.load(open(f'{D}/index.json'))['co']
K = {'2611':'반도체','2612':'반도체','2927':'반도체·디스플레이 장비','2621':'디스플레이','262':'전자부품','263':'컴퓨터·주변장치','264':'통신·방송 장비','265':'영상·음향기기','271':'의료기기','272':'측정·시험 기기','273':'광학기기','281':'전동기·변압기','282':'이차전지','283':'전선·케이블','284':'조명','285':'가전','289':'기타 전기장비','291':'일반 기계','292':'특수 기계','303':'자동차 부품','301':'자동차','302':'자동차','311':'조선','312':'철도','313':'항공우주·부품','319':'기타 운송장비','211':'제약 원료·바이오','212':'의약품','213':'의료용품·진단','201':'기초 화학','202':'합성수지·고무','203':'농약·비료','204':'화장품·기타 화학','205':'화학섬유','241':'철강','242':'비철금속','243':'주물','582':'소프트웨어·게임','620':'IT 서비스','631':'인터넷·데이터','639':'인터넷·정보','591':'영화·방송 제작','592':'음악·오디오','602':'방송','612':'통신','411':'건설','412':'건설','681':'부동산','701':'연구개발(바이오 등)','649':'지주·투자','641':'은행','642':'투자·신탁','651':'보험','661':'증권','713':'광고','721':'엔지니어링','352':'가스','351':'전력','471':'종합 소매','479':'온라인 쇼핑','511':'항공 운송','501':'해운','25':'금속 가공','23':'유리·시멘트','22':'고무·플라스틱','10':'식품','11':'음료·주류','12':'담배','13':'섬유','14':'의류','15':'가죽·신발','17':'종이','19':'정유','32':'가구','33':'기타 제조','42':'전문 건설','46':'도매·상사','47':'소매','49':'육상 운송','50':'해운','51':'항공 운송','52':'물류','55':'숙박','56':'음식점','58':'출판·콘텐츠','85':'교육','73':'디자인·전문 서비스','71':'전문 서비스','75':'사업 지원','90':'공연·예술','91':'스포츠·여가','76':'렌털','18':'인쇄','16':'목재','74':'사업 지원','64':'금융','66':'금융 서비스','26':'전자부품','28':'기타 전기장비','30':'자동차 부품','31':'기타 운송장비','60':'방송','59':'영화·방송 제작','62':'IT 서비스','63':'인터넷·정보','35':'전력·가스','20':'기초 화학','21':'의약품','24':'철강','29':'일반 기계','27':'의료기기','68':'부동산','70':'연구개발(바이오 등)','72':'엔지니어링','41':'건설','61':'통신'}
def ind(k):
    for n in (4, 3, 2):
        if k[:n] in K: return K[k[:n]]
    return '기타'
Q = [f'{y}Q{q}' for y in range(2021, 2027) for q in range(1, 5)]
rcp = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bizno.json')))   # 사업보고서 접수번호. 새 사업보고서를 받은 폴더가 있으면 그것으로 덮는다
for f in glob.glob('/tmp/bizkr/*.gz'):
    d = json.loads(gzip.open(f).read()); rcp[d['code']] = [d['no'], d['name']]
co, cols, names, asof = {}, None, None, ''
import proguard as guard, fiscal, consol
CS, BAS = consol.load(), {}   # 별도로 받았지만 이번 보고서에는 연결이 있는 곳 (consol.py). BAS: 연결로 바뀐 첫 분기
L3 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'last3.json')))   # 원문에서 채운 2026년 3분기, 원이 아닌 돈으로 적는 회사 (last3.py)
FY = fiscal.load()   # 결산 달이 12월이 아닌 곳. 분기를 달력에 맞춘다 (fiscal.py)
src = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prosrc.json')))   # 보고서 원문에서 읽은 설비투자와 잔액 (prosrc.py)
two, mend = {}, {}   # two: DART 주요 계정에서 받은 다른 갈래(여섯 칸). mend: 고친 칸
for f in glob.glob(f'{D}/q-*.json'):
    d = json.load(open(f))
    for c, r in d['co'].items(): two[c] = {x[0]: dict(zip(d['cols'], x[1:])) for x in r}
USD = {**{c: '2021Q1' for c in L3['cur']}, '241560': '2023Q4'}   # 두산밥캣: 2024년부터 천 달러로 적는다. 2023년 4분기는 두 통화를 뺀 값이라 함께 비운다
r1 = lambda v: None if v is None else (lambda z: z if abs(z * 10) % 10 != 5 else round(v / 1e8, 3))(round(v / 1e8, 1 if abs(v) >= 1e9 else 3)) if abs(v) < 1e11 else round(v / 1e8)   # 10억이 안 되는 값은 백만 원 밑까지 남긴다: 0.3 으로 줄인 값으로 나누면 증감률이 틀린다(HLB제약 영업이익 2,384%가 2,723%로)
#   # 580.45 를 580.5 로 적으면 화면이 581 로 올린다. 반올림을 두 번 하지 않게 이 꼴만 자세히
for g in sorted(glob.glob(f'{D}/detail-*.json')):
    d = json.load(open(g)); asof = max(asof, d.get('asof', ''))
    if d.get('cols'): cols, names = d['cols'], d['names']
    for c, v in d.get('co', d).items():
        i = ix.get(c)
        if not isinstance(v, dict) or 'q' not in v or not i or i['m'] == '기타' or i['q'] < '2026Q2' and c not in L3['co']: continue
        z = FY.get(c); by = {x[0]: x for x in v['q'] if x[0] in Q} if not z else {}
        if z:   # 사업연도 분기로 바로 빼고, 셈을 맞춘 다음 달력 분기로 옮긴다
            L = [] ; m = z['m']
            if 'off' in z: F = {'2026Q3': fiscal.once(z, cols)}
            else:
                F = fiscal.align({x[0]: x[1:] for x in v['q']}, cols, m); fiscal.fill(F, m, z); F = {q: {k: r.get(k) for k in cols} for q, r in F.items() if any(x is not None for x in r.values())}
                if two.get(c): two[c] = {fiscal.fis(fiscal.name(int(q[:4]) * 4 + (fiscal.end(m, int(q[5])) + 2) // 3 - 1), m): {k: None if k in fiscal.IS and q[5] == '4' and m <= 3 else x for k, x in r.items()} for q, r in two[c].items()}
                L = guard.clean(F, two.get(c), ind(i['k'] or ''), 'fix'); F = {fiscal.cal(q, m): r for q, r in F.items()}; two[c] = {fiscal.cal(q, m): r for q, r in two.get(c, {}).items()}
            mend[c] = [(fiscal.cal(q, m), *x) for q, *x in L]; by = {q: [q, *(r[k] for k in cols), 0] for q, r in F.items() if q in Q}
        if c in L3['co'] and '2026Q3' not in by: by['2026Q3'] = ['2026Q3', *(None if L3['co'][c]['v'].get(k) is None else L3['co'][c]['v'][k] * 1e8 for k in cols), 0]
        if not by: continue
        s = Q.index(min(by)); e = Q.index(max(by))
        raw = {q: dict(zip(cols, r[1:18])) for q, r in by.items()}
        x3 = [('2026Q3', k, raw['2026Q3'][k], x * 1e8, 2) for k, x in L3['fx'].get(c, {}).items()]
        for q3, k, o3, n3, _ in x3: raw[q3][k] = n3
        if not z: mend[c] = x3 + guard.clean(raw, two.get(c), ind(i['k'] or ''), 'fix') + guard.source(raw, src.get(c, {}).get(v.get('fs') or i['f'], {})) if c not in USD else []   # 셈이 맞는 값으로 고치기. 까닭은 proguard.py
        if c in CS:
            raw, BAS[c] = consol.merge(raw, two.get(c, {}), CS[c], z['m'] if z else 12, cols); by = {q: [q, *(None,) * 17, 0] for q in raw if q in Q}; s, e = Q.index(min(by)), Q.index(max(by))
            mend[c] = [x for x in mend.get(c, []) if x[0] < BAS[c]]; mend[c] += [] if z else guard.clean(raw, two.get(c), ind(i['k'] or ''), 'fix') + (guard.source(raw, {'capex': {k: x for k, x in src.get(c, {}).get('연결', {}).get('capex', {}).items() if k == '2026N'}}) if BAS[c] <= '2026Q1' else [])
        by = {q: [q, *(raw[q][k] for k in cols), *r[18:]] for q, r in by.items()}
        rows = [[r1(x) for x in by[q][1:18]] + [by[q][18] if len(by[q]) > 18 else 0] if q in by else None for q in Q[s:e + 1]]
        co[c] = [i['n'], {'유가증권': '코스피'}.get(i['m'], i['m']), ind(i['k'] or ''), '연결' if c in CS else v.get('fs') or i['f'], f"{z['m']:02d}" if z else i['fy'], rcp.get(c), s, rows]
# 내보내기 전 검사: 셈으로 모순이 드러난 칸은 비운다. 외화로 적는 회사는 통화를 알기 전까지 넣지 않는다
C = {k: i for i, k in enumerate(cols)}; bad = []
def drop(c, q, r, ks, why):
    for k in ks:
        if r[C[k]] is not None: bad.append([c, co[c][0], q, k, r[C[k]], why]); r[C[k]] = None
for c in [c for c in co if c[0] == '9']: bad.append([c, co[c][0], '', '모두', None, '외화 회사']); del co[c]
for c, v in co.items():
    for i, r in enumerate(v[7]):
        if r and c in USD and Q[v[6] + i] >= USD[c]: drop(c, Q[v[6] + i], r, cols, '외화')
# 회사가 다시 적은 지난해 값 (prior.py 가 읽은 것). 흐름의 옛 칸은 두고 견줄 값만 was 에 따로 담는다
# was[종목코드] = {q: 다시 적은 분기, v: 석 달 값(cols 차례, 손익 여섯만), no: 그 숫자가 적힌 보고서, say: 화면에 알릴 만큼 다른가, cut: 이 분기 다음부터 새 기준, y: 새 기준 1년 값}
def prior(co, path):
    was, fix = {}, []; IS = ['rev', 'cogs', 'gp', 'sga', 'op', 'ni']
    if not os.path.exists(path): return was, fix
    for c, r in json.load(open(path)).items():
        if c not in co: continue
        R = co[c][7]; at = lambda q: (lambda i: R[i] if 0 <= i < len(R) else None)(Q.index(q) - co[c][6]); y = r['q'][:4]; o3, o4 = at(r['q']), at(y + 'Q4'); n1 = at(f'{int(y) + 1}Q1')
        if not o3 and n1 is not None:   # 올해 상장해 지난해 3분기 보고서가 없는 곳: 이번 보고서에 적힌 1년 전 석 달을 그대로 쓴다 (리센스메디컬 순손실 24.98억)
            was[c] = {'q': r['q'], 'v': [round(r['v'][k][0], 3 if abs(r['v'][k][0]) < 10 else 1) if k in r['v'] and k in IS else None for k in cols], 'no': r['no'], 'say': 0, 'cut': y + 'Q4'}
        if not o3: continue
        dif = {k: (v[0], o3[C[k]]) for k, v in r['v'].items() if o3[C[k]] is not None and abs(v[0] - o3[C[k]]) > max(.3, abs(o3[C[k]]) * .002)}
        if not dif: continue
        w = {'q': r['q'], 'v': [r['v'][k][0] if k in r['v'] and k in IS else None for k in cols], 'no': r['no']}; w['v'] = [None if x is None else round(x, 3) if abs(x) < 10 else round(x, 1) if abs(x) < 1000 else round(x) for x in w['v']]
        if c in FY: w['cut'] = r['q']
        w['say'] = int(any(k in ('rev', 'op', 'ni') and abs(a - b) >= max(1, abs(b) * .01) for k, (a, b) in dif.items())); w['cut'] = y + 'Q4'
        # 4분기 = 1년 - 9개월. 1년 보고서가 이미 새 기준이면 옛 9개월을 빼서 틀린 값이 된다 (삼성바이오로직스 3,086억). 새 9개월을 빼면 앞뒤 분기와 훨씬 잘 이어질 때만 고친다
        nine = [at(f'{y}Q{i}') for i in (1, 2, 3)]; k = 'rev'
        if c not in FY and o4 and n1 and all(nine) and k in r['v'] and None not in [x[C[k]] for x in nine + [o4, n1]]:
            old9, new9 = sum(x[C[k]] for x in nine), r['v'][k][1]; ref = (r['v'][k][0] + n1[C[k]]) / 2; e0, e1 = abs(o4[C[k]] / ref - 1), abs((old9 + o4[C[k]] - new9) / ref - 1)
            b = QB.get(c, {}).get('rev', {}).get('b')   # 원문으로 정한 곳은 그대로 (q4basis.py). 정하지 못한 곳만 앞뒤로 짐작하되, 다시 적은 1년 전 석 달 하나와 견줘도 그쪽일 때만
            if b == '새' or not b and ref > 0 and abs(new9 / old9 - 1) > .005 and e1 < e0 / 2 and (QB.get(c, {}).get('same') or abs((old9 + o4[C[k]] - new9) / r['v'][k][0] - 1) < abs(o4[C[k]] / r['v'][k][0] - 1)):
                w['cut'] = r['q']; w['y'] = [None] * len(cols)
                for k in IS:
                    if k in r['v'] and None not in [x[C[k]] for x in nine + [o4]]:
                        year = sum(x[C[k]] for x in nine) + o4[C[k]]; v = year - r['v'][k][1]; w['y'][C[k]] = round(year, 1); fix.append([c, co[c][0], y + 'Q4', k, o4[C[k]], round(v, 1)]); o4[C[k]] = round(v, 1) if abs(v) < 1000 else round(v)
                    elif k != 'ni' and o4[C[k]] is not None: fix.append([c, co[c][0], y + 'Q4', k, o4[C[k]], None]); o4[C[k]] = None   # 9개월 값을 못 읽은 칸은 비운다
        was[c] = w
    return was, fix
HERE = os.path.dirname(os.path.abspath(__file__)); QB = json.load(open(HERE + '/q4basis.json')) if os.path.exists(HERE + '/q4basis.json') else {}; ORG4 = {c: list(v[7][Q.index('2025Q4') - v[6]] or []) for c, v in co.items() if 0 <= Q.index('2025Q4') - v[6] < len(v[7])}
was, fix = prior(co, HERE + '/prior.json'); json.dump(fix, open(HERE + '/prior-고친4분기.json', 'w'), ensure_ascii=False, indent=0)
print('지난해 값을 다시 적은 곳', len(was), '화면에 알릴 곳', sum(w['say'] for w in was.values()), '4분기를 고친 칸', len(fix), sorted({f[1] for f in fix}))
# 사업보고서와 이번 분기보고서의 앞 해 칸 (prioryear.py): 연간 증감의 바탕, 견줄 수 없는 분기, 다시 적은 지난해 말 잔액
import prioryear
redo, rst = prioryear.effects(co, Q, cols, HERE + '/prior-year.json', was); print('앞 해를 다시 적은 곳', len(redo), dict(rst))
# 끝내 셈이 안 맞는 칸 비우기 (다시 적은 지난해 값으로 4분기를 고친 다음). 고친 것과 비운 것의 까닭을 mark 에 담아 화면이 말해 준다: mark[종목코드] = [[분기 번호, 까닭 번호, 고친 칸들, 비운 칸들]]
mark = {}
for c, v in co.items():
    rows = {Q[v[6] + i]: dict(zip(cols, r)) for i, r in enumerate(v[7]) if r}
    m_ = FY.get(c, {}).get('m', 12); off = lambda q: fiscal.fis(q, m_); rows = {off(q): r for q, r in rows.items()}
    L = guard.clean(rows, {off(q): {k: None if x is None else x / 1e8 for k, x in r.items()} for q, r in two.get(c, {}).items()}, v[2], 'cut', 1); L = [(fiscal.cal(q, m_), *x) for q, *x in L]
    for q, k, o, n, w in L: v[7][Q.index(q) - v[6]][C[k]] = n; bad.append([c, v[0], q, k, o, guard.WHY[w]])
    if redo.get(c, {}).get('m'):   # 비운 4분기로 되살린 최근 1년도 못 믿는다
        [redo[c]['m'].pop(k, 0) for q, k, o, n, w in L if q == '2025Q4' and n is None]
        if not redo[c]['m']: del redo[c]['m']
    m = {}
    for q, k, o, n, w in mend.get(c, []) + L:
        if q in Q: m.setdefault((Q.index(q), w), {})[k] = n is None
    if m: mark[c] = [[q, w, [C[k] for k in x if not x[k]], [C[k] for k in x if x[k]]] for (q, w), x in sorted(m.items())]
prioryear.fill(co, Q, cols, HERE + '/prior-year.json', redo)
got4 = prioryear.fill4(co, Q, cols, HERE + '/prior-year.json', redo, was); print('보고서로 채운 최근 1년', len(got4), '까닭', [sum(w in x.values() for x in got4.values()) for w in (1, 2, 3)]); json.dump({c: [co[c][0], x, redo[c]['m']] for c, x in got4.items()}, open(HERE + '/ltm-채움.json', 'w'), ensure_ascii=False, indent=0)
Q4 = prioryear.quart4(co, Q, cols, HERE + '/prior-year.json', redo, got4, src, was); print('4분기의 기준을 맞춘 칸', len(Q4), '회사', len({x[0] for x in Q4}), {w: sum(x[5] == w for x in Q4) for w in (22, 23, 24)})
for c, q, k, o, n, w in Q4:
    L = mark.setdefault(c, []); e = next((x for x in L if x[0] == Q.index(q) and x[1] == w), None)
    if not e: L.append(e := [Q.index(q), w, [], []]); L.sort(key=lambda x: x[:2])
    e[2 if n is not None else 3].append(C[k]); (bad if n is None else mend.setdefault(c, [])).append([c, co[c][0], q, k, o, guard.WHY[w]] if n is None else (q, k, None if o is None else o * 1e8, n * 1e8, w))
def basis(co, redo, was):
    """원문으로 정한 4분기(q4basis.py)를 넣고, 어디부터 새 기준인지와 최근 1년을 맞춘다"""
    n = 0; r0 = lambda v: round(v, 3) if abs(v) < 10 else round(v, 1) if abs(v) < 1000 else round(v)
    for c, K in QB.items():
        if c not in co or not ORG4.get(c) or not set(K) - {'same'}: continue
        r = co[c][7][Q.index('2025Q4') - co[c][6]]; z = redo.setdefault(c, {}); w = was.get(c); K = {k: e for k, e in K.items() if k != 'same'}; old = lambda k: K.get(k, {}).get('b') not in (None, '새'); moved = []
        for k, e in K.items():
            o = r[C[k]]
            if o is None or abs(o - e['q4']) > max(.6, .003 * abs(e['q4'])): r[C[k]] = r0(e['q4']); moved.append(k)
            tot = [(co[c][7][Q.index(f'2025Q{i}') - co[c][6]] or [None] * 18)[C[k]] for i in (1, 2, 3, 4)]; yy = json_y[c]['2025'][k][0]; fits = None not in tot and abs(sum(tot) - yy) <= max(1, .005 * abs(yy))   # '사이': 한 해와 넷의 합이 다르면 한 해 값은 사업보고서의 것 (카카오)
            z.get('y', {}).get('2025', {}).pop(k, 0) if old(k) and fits else z.setdefault('y', {}).setdefault('2025', {}).setdefault(k, r0(json_y[c]['2025'][k][0])); z['q4'] = [x for x in z.get('q4', []) if x != k] + ([] if old(k) else [k])
            z['l'] = [x for x in z.get('l', []) if x != k] + ([k] if 'm' not in e and old(k) else []); z.get('m', {}).pop(k, 0)
            if 'm' in e: z.setdefault('m', {})[k] = r0(e['m'])
        if 'rev' in moved:
            for k in ('cogs', 'gp', 'sga'): r[C[k]] = ORG4[c][C[k]] if old('rev') else None
            if old('rev'): [z.get(x, {}).get('2025', {}).pop(k, 0) for x in ('y',) for k in ('cogs', 'gp', 'sga')]
        if w and w['q'] == '2025Q3' and ('rev' in K or 'op' in K) and w['cut'] in ('2025Q3', '2025Q4'): w['cut'] = '2025Q4' if old('rev' if 'rev' in K else 'op') else '2025Q3'; old('rev') and w.pop('y', 0)
        if moved: n += len(moved); mark.setdefault(c, []).append([Q.index('2025Q4'), 31 if all(old(k) for k in moved) else 22, [C[k] for k in moved], []]); mark[c].sort(key=lambda x: x[:2])
        for x in ('y', 'm', 'l', 'q4'):
            if x == 'y' and not z.get('y', {}).get('2025', 1): z['y'].pop('2025')
            if x in z and not z[x]: del z[x]
        if not z: del redo[c]
    return n
json_y = json.load(open(HERE + '/prior-year.json')); print('원문으로 정한 4분기 칸', basis(co, redo, was))
for c, v in co.items():   # 4분기의 기준을 맞춘 뒤 원가의 뜻을 한 번 더
    rows = {Q[v[6] + i]: dict(zip(cols, r)) for i, r in enumerate(v[7]) if r}; L = []
    guard.oneline(rows, lambda q, k, x, w: x != rows[q][k] and (L.append((q, k, x, w)), rows[q].__setitem__(k, x)))
    for q, k, x, w in L:
        v[7][Q.index(q) - v[6]][C[k]] = x if x is None else round(x, 1); M = mark.setdefault(c, []); m = next((m for m in M if m[0] == Q.index(q) and m[1] == w), None)
        if not m: M.append(m := [Q.index(q), w, [], []]); M.sort(key=lambda m: m[:2])
        m[3 if x is None else 2].append(C[k])
n9, n_ = prioryear.nine(co, Q, cols, HERE + '/prior-year.json', redo, was); print('1~9월을 보고서 값으로', len(n9), '1년 전 석 달을 보고서 값으로', n_)
# 받은 자료에 없던 영업이익과 매출(증권사 따위)은 손익계산서에서, 보험사의 매출 자리에는 보험수익을 (finop.py, insrev.py). 까닭 20, 25
for c, z in [*json.load(open(HERE + '/finop.json')).items(), *((c, {'rev': [*o['r'][1:], None], 'ins': 1}) for c, o in json.load(open(HERE + '/insrev.json')).items() if 'r' in o)]:
    if c not in co: continue
    v = co[c]
    for k in ('op', 'rev', 'ni'):
        if k not in z: continue
        a, a9, b, b9, y = z[k]; w = 25 if z.get('ins') else 20
        h_ = [(v[7][Q.index(q) - v[6]] or [None] * 18)[C[k]] if k == 'ni' and 0 <= Q.index(q) - v[6] < len(v[7]) else None for q in ('2026Q1', '2026Q2')]; one = [('2026Q1', '2026Q2')[h_.index(None)]] if h_.count(None) == 1 else []   # 상반기 가운데 한 분기만 비었으면 1~9월에서 나머지를 빼요
        for q, x in (('2026Q3', a), ('2025Q3', b), ('2025Q4', None if y is None else round(y - b9, 1)), *((q, round(a9 - a - next(t for t in h_ if t is not None), 1)) for q in one)):
            r = v[7][Q.index(q) - v[6]] if 0 <= Q.index(q) - v[6] < len(v[7]) else None
            if r is None or x is None or r[C[k]] is not None: continue
            r[C[k]] = x; w_ = 27 if q in one else w; L = mark.setdefault(c, []); e = next((m for m in L if m[0] == Q.index(q) and m[1] == w_), None)
            if not e: L.append(e := [Q.index(q), w_, [], []]); L.sort(key=lambda m: m[:2])
            e[2].append(C[k])
        n9.setdefault(c, {}).setdefault(k, [a9, b9])
# 두뇌가 줄 이름을 읽고 표의 합으로 검산한 원문 숫자로, 아직도 빈칸인 곳만 (acctfill.json. 만드는 법은 고침-빈칸.md). 있는 값은 건드리지 않는다. 현금흐름은 빼는 데 쓴 앞 분기 값이 그대로일 때만
acct, skip = {}, collections.Counter()
for c, L in (json.load(open(HERE + '/acctfill.json')) if os.path.exists(HERE + '/acctfill.json') else {}).items():
    if c not in co: skip['회사 없음'] += len(L); continue
    v = co[c]; at = lambda q: v[7][Q.index(q) - v[6]] if 0 <= Q.index(q) - v[6] < len(v[7]) else None
    for e in L:
        r, k, i = at(e['q']), e['k'], Q.index(e['q'])
        if r is None and e['q'] == '2025Q3' and k in fiscal.IS:   # 받은 자료에 1년 전 분기가 통째로 없는 새 회사: 견줄 값 자리(was)에
            w = was.setdefault(c, {'q': '2025Q3', 'v': [None] * len(cols), 'no': e['no'], 'say': 0, 'cut': '2025Q4'})
            if w['q'] == '2025Q3' and w['v'][C[k]] is None: w['v'][C[k]] = r1(e['v'] * 1e8); acct.setdefault(c, []).append([i, C[k], e['nm'], e['t']]); continue
        if r is None or r[C[k]] is not None: skip['이미 있음' if r else '분기 없음'] += 1; continue
        if any(i == m[0] and C[k] in m[3] for m in mark.get(c, [])): skip['까닭이 있어 비운 칸'] += 1; continue
        if any((lambda y: y is None or x is None or abs(y - x) > .06)((at(q) or [None] * 18)[C[k]]) for q, x in e.get('less', {}).items()): skip['앞 분기 값이 바뀜'] += 1; continue
        r[C[k]] = r1(e['v'] * 1e8) + 0; w = {'capex': 21, 'cfo': 26}[k] if e.get('less') else 20; M = mark.setdefault(c, []); m = next((m for m in M if m[0] == i and m[1] == w), None)
        if not m: M.append(m := [i, w, [], []]); M.sort(key=lambda m: m[:2])
        m[2].append(C[k]); acct.setdefault(c, []).append([i, C[k], e['nm'], e['t']])
        if e.get('n9'): n9.setdefault(c, {}).setdefault(k, [r1(x * 1e8) for x in e['n9']])
# 같은 줄의 다른 칸이나 한 해 − 1~9월로 셈할 수 있는데 빈 칸 (colfill.json, 만드는 것 tools/colfill.py). 빈칸에만, 까닭이 있어 비운 칸은 colfill 이 다시 증명한 4분기만
nf = 0
for c, L in (json.load(open(HERE + '/colfill.json')) if os.path.exists(HERE + '/colfill.json') and 'NOCOL' not in os.environ else {}).items():
    if c not in co: continue
    v = co[c]
    for e in L:
        i, k = Q.index(e['q']), e['k']; r = v[7][i - v[6]] if 0 <= i - v[6] < len(v[7]) else None
        if r is None or r[C[k]] is not None: continue
        r[C[k]] = r1(e['v'] * 1e8) + 0; nf += 1; bad[:] = [b for b in bad if not (b[0] == c and b[2] == e['q'] and b[3] == k)]
        for m in mark.get(c, []):
            if m[0] == i and C[k] in m[3]: m[3].remove(C[k])
        if not e.get('q4'): acct.setdefault(c, []).append([i, C[k], e['nm'], e['t']])
        if e.get('n9'): n9.setdefault(c, {}).setdefault(k, [r1(x * 1e8) for x in e['n9']])
print('같은 줄이나 한 해 − 1~9월로 채운 칸', nf)
# 판관비를 판매비, 관리비, 연구개발비로 나눠 적은 회사: 매출 − 원가 − 영업이익 (sgasum.json, 만드는 것 tools/sgasum.py). 한 줄만 읽어 작게 든 칸도 바꾼다
ns = 0
for c, L in (json.load(open(HERE + '/sgasum.json')) if os.path.exists(HERE + '/sgasum.json') and 'NOSGA' not in os.environ else {}).items():
    v = co.get(c); k = C['sga']
    for q, x in (L.items() if v else ()):
        i = Q.index(q); r = v[7][i - v[6]] if 0 <= i - v[6] < len(v[7]) else None
        if r is None or None in (r[C['rev']], r[C['op']]) or r[C['cogs']] is None or r[k] is not None and abs(r[k] - x) <= max(.15, .0015 * abs(x)): continue
        r[k] = x; ns += 1; bad[:] = [b for b in bad if not (b[0] == c and b[2] == q and b[3] == 'sga')]
        for m in mark.get(c, []):
            if m[0] == i and k in m[3]: m[3].remove(k)
print('나눠 적은 판관비를 더해 채운 칸', ns)
print('두뇌가 읽은 원문 줄로 채운 칸', sum(map(len, acct.values())), '회사', len(acct), dict(collections.Counter(f"{cols[x[1]]} {Q[x[0]]}" for L in acct.values() for x in L)), '안 채움', dict(skip))
json.dump(bad, open(HERE + '/prokr-비운칸.json', 'w'), ensure_ascii=False, indent=0)
# 개별 재무제표로 받은 회사 가운데, 같은 분기의 DART 주요 계정(연결이 있으면 연결)이 5% 넘게 다른 곳. 숫자는 섞지 않고 화면에 알리기만 한다: sep[종목코드] = [[분기 번호, 매출, 영업이익, 자산총계]]
sep = {}
for c, v in co.items():
    if v[3] != '개별': continue
    for i, r in enumerate(v[7]):
        z = two.get(c, {}).get(Q[v[6] + i]) if r else None
        if z and any(z[k] is not None and r[C[k]] and z[k] / 1e8 > r[C[k]] * 1.05 for k in ('rev', 'assets')) and (z['assets'] or 0) / 1e8 >= (r[C['assets']] or 0) * .98: sep.setdefault(c, []).append([v[6] + i, *[r1(z[k]) for k in ('rev', 'op', 'assets')]])
print('연결 숫자가 따로 있는 개별 회사', len(sep), '최근 분기', sum(x[-1][0] == Q.index('2026Q3') for x in sep.values()))
json.dump([[c, co[c][0], q, k, None if o is None else round(o / 1e8, 1), None if n is None else round(n / 1e8, 1), guard.WHY[w]] for c, L in mend.items() if c in co for q, k, o, n, w in L], open(HERE + '/prokr-고친칸.json', 'w'), ensure_ascii=False, indent=0)
print('고친 칸', sum(len(m) for c, m in mend.items() if c in co), '비운 칸', len(bad), '회사', len({b[0] for b in bad}))
# 매출원가를 나눠 적지 않은 분기: 매출총이익 칸에 매출이, 판관비 칸에 영업비용이 들어 있다. '원가 0'으로 읽히고 판관비율이 부풀어 비운다 (미트박스 상품매출원가 411억이 든 영업비용 535억)
one_ = lambda r: r and r[C['cogs']] is None and r[C['rev']] and r[C['rev']] > 1 and r[C['gp']] is not None and abs(r[C['gp']] - r[C['rev']]) <= .02 * r[C['rev']]; n1 = 0
for c, v in co.items():
    for i, r in enumerate(v[7]):
        if not one_(r): continue
        cut = [k for k in ('gp', 'sga') if r[C[k]] is not None and (k == 'gp' or r[C['op']] is not None and abs(r[C['rev']] - r[C['sga']] - r[C['op']]) <= max(.3, .02 * r[C['rev']]))]; n1 += 1
        y, q9 = Q[v[6] + i][:4], int(Q[v[6] + i][5])
        if y == '2026' and q9 < 3 and not one_(v[7][-1]):   # 1~9월 누적은 보고서가 원가를 나눠 적었으므로 비우기 앞의 합을 남긴다 (빅텐츠)
            cell = lambda z, k: (lambda j: v[7][j][C[k]] if 0 <= j < len(v[7]) and v[7][j] else None)(Q.index(z) - v[6]); tot = lambda y, k: (lambda a: None if None in a else round(sum(a), 3))([cell(f'{y}Q{n}', k) for n in (1, 2, 3)])
            for k in cut:
                if tot('2026', k) is not None: n9.setdefault(c, {}).setdefault(k, [tot('2026', k), tot('2025', k)])
        for k in cut: r[C[k]] = None
        mark.setdefault(c, []).append([v[6] + i, 32, [], [C[k] for k in cut]]); mark[c].sort(key=lambda x: x[:2])
    costly = (lambda r: bool(r) and (r[C['rev']] or 0) > 5 and (r[C['cogs']] or 0) > .3 * r[C['rev']])(v[7][-1])   # 총이익 칸은 비었지만 판관비 칸에 영업비용이 통째로 든 분기 (티움바이오 2024년 4분기 66.9억)
    for i, r in enumerate(v[7]):
        if costly and i >= len(v[7]) - 9 and r and r[C['cogs']] is None and r[C['gp']] is None and None not in (r[C['rev']], r[C['op']], r[C['sga']]) and r[C['rev']] > 5 and r[C['sga']] > .5 * r[C['rev']] and r[C['rev']] > 0 and abs(r[C['rev']] - r[C['op']] - r[C['sga']]) <= max(.1, .002 * r[C['rev']]):
            r[C['sga']] = None; n1 += 1; mark.setdefault(c, []).append([v[6] + i, 32, [], [C['sga']]]); mark[c].sort(key=lambda x: x[:2])
    w = was.get(c)
    if w and one_(w['v']): w['v'][C['gp']] = w['v'][C['sga']] = None
    if one_(next((r for r in reversed(v[7]) if r), None)) or any(m[1] == 32 and m[0] == Q.index('2026Q3') for m in mark.get(c, [])): [n9.get(c, {}).pop(k, 0) for k in ('gp', 'sga')]
for c in list(acct):   # 비운 칸은 채운 칸 목록에서도 뺀다 (한국경제TV 영업비용 226억)
    acct[c] = [x for x in acct[c] if not (0 <= x[0] - co[c][6] < len(co[c][7])) or co[c][7][x[0] - co[c][6]][x[1]] is not None]
    if not acct[c]: del acct[c]
print('원가를 나눠 적지 않아 비운 분기', n1)
out = {'asof': asof, 'why': guard.WHY, 'mark': mark, 'sep': sep, 'cols': cols, 'names': names, 'Q': Q, 'was': was, 're': redo, 'n9': n9, 'acct': acct, 'cur': {c: x for c, x in L3['cur'].items() if c in co}, **{k: {c: x for c, x in json.load(open(f)).items() if c in co} for k, f in (('ins', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'insrev.json')), ('kind', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'notekind.json')), ('spl', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'split.json')), ('big', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bigitem.json')), ('owe', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shortdebt.json'))) if os.path.exists(f)}, 'bas': {c: q for c, q in BAS.items() if c in co}, 'own': [c for c, z in L3['co'].items() if c in co and z['fs'] != z['was']], 'fy': {c: {'m': z['m'], **({'off': z['off']} if 'off' in z else {}), **({'cf': {k: round(z['now'][k][0], 1) for k in ('cfo', 'capex') if z['now'].get(k)}} if z.get('full') else {})} for c, z in FY.items() if c in co}, 'etc': {c: z for c, z in (json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opcost.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opcost.json')) else {}).items() if c in co}, 'co': co}
s = 'window.PROKR=' + json.dumps(out, ensure_ascii=False, separators=(',', ':'))
p = os.path.join(os.path.dirname(__file__), '..', 'public', 'prokr.js'); open(p, 'w').write(s)
print(len(co), '곳', len(s.encode()) // 1000, 'KB', '원문 번호', sum(1 for v in co.values() if v[5]))
import collections; print(collections.Counter(v[2] for v in co.values()).most_common(12)); print(names)

import subprocess, sys; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'proind.py')], check=True)   # 업종 이름 바로잡기
