#!/usr/bin/env python3
"""감사기 A: 숫자의 불변식을 모든 회사, 모든 분기에서 봐요. python3 -B tools/audit/a.py   (A1~A7. 걸린 것은 OUT/a.json, 센 것은 화면에)"""
from base import *
F = Fin(); P = F.P; Q = F.Q; HIT = collections.defaultdict(list)
Y5 = json.load(open(N + '/tools/prior-year.json')); BEL = js(N + '/public/below.js')['co']
nm = lambda t: F.co[t][0]; fin = lambda t: any(w in F.co[t][2] for w in FINW)
near = lambda a, b, r, f: abs(a - b) <= max(f, abs(b) * r)
W51 = f'{OUT}/src.pkl'
def source():   # 보고서 260MB 를 한 번만 읽고 남겨 둔다
    if os.path.exists(W51): return pickle.load(open(W51, 'rb'))
    S = {}
    for t in F.co:
        x = text(t); con = F.co[t][3] == '연결'; S[t] = dict(inc=income(x, con), sum=summary(x, con), pre=prelim(t), no=(re.search(r'rcpNo=(\d{14})', x[:400]) or [0, ''])[1])
    os.makedirs(OUT, exist_ok=True); pickle.dump(S, open(W51, 'wb')); return S
S = source()
for t, v in F.co.items():
    con = '연결' if v[3] == '연결' else '별도'; re_ = P['re'].get(t, {}); L = [(Q[v[6] + i], r) for i, r in enumerate(v[7]) if r]; g = lambda q, k: F.g(t, q, k)
    # A1 영업이익 칸에 매출
    for q, r in L:
        a, o = r[F.C['rev']], r[F.C['op']]
        if a and o is not None and a > 0 and (abs(a - o) < 1e-9 and a > 1 or o / a > .9 and not fin(t)): HIT['A1 영업이익이 매출과 같거나 90% 넘음'].append([t, nm(t), q, a, o])
    # A2 분기 넷의 합 = 연간(사업보고서)
    for y in ('2023', '2024', '2025'):
        for k in ('rev', 'op', 'ni'):
            z = [g(f'{y}Q{i}', k) for i in (1, 2, 3, 4)]; w = Y5.get(t, {}).get(y, {}).get(k)
            if w and None not in z and t not in P['fy'] and not near(sum(z), w[0], .01, 2): HIT['A2 분기 넷의 합이 연간과 다름'].append([t, nm(t), y, k, round(sum(z), 1), w[0], '화면에 새 기준이라고 말함' if (P['was'].get(t) or {}).get('y') or k in re_.get('y', {}).get(y, {}) or k in re_.get('a', {}).get(y, {}) else ''])
    # A3 4분기 = 연간 - 9개월에서 기준이 섞임. 자는 셋: 잠정실적의 4분기, 잠정실적의 (한 해 - 4분기)로 본 9개월, 이번 요약재무정보가 다시 적은 2025년
    pre = {q: x.get(con) or {} for q, x in S[t]['pre'].items()}; q3 = Y5.get(t, {}).get('q3', {}); y5 = Y5.get(t, {}).get('2025', {}); x4 = pre.get('2025Q4', {}); m4 = {}
    for k in ('rev', 'op', 'ni'):
        n = [g(f'2025Q{i}', k) for i in (1, 2, 3)]; q4 = g('2025Q4', k)
        if k not in y5 or q4 is None or None in n or t in P['fy']: continue
        tr = x4.get(k); cum = x4.get('cum', {}).get(k); im = cum - tr[0] if tr and tr[2] == '당기실적' and cum is not None else None; n9 = q3[k][3] if len(q3.get(k) or []) > 3 else None; s4 = S[t]['sum'].get(k); s4 = s4[1] - n9 if s4 and n9 is not None and near(s4[0], q3[k][1], .005, 1) else None
        c4 = {'옛': y5[k][0] - sum(n), '새': None if n9 is None else y5[k][0] - n9, '공시9개월': None if im is None else y5[k][0] - im, '요약': s4, '잠정': tr[0] if tr else None}; row = [t, nm(t), k, dict(앱=q4, **{a: b if b is None else round(b, 1) for a, b in c4.items()})]; tol = max(3, .03 * abs(q4))
        if im is not None and abs(cum - y5[k][0]) <= max(3, .01 * abs(cum)) and abs(q4 - c4['공시9개월']) > tol and (s4 is None or abs(q4 - s4) > tol): HIT['A3a 4분기가 잠정실적의 기준과 다름'].append(row)
        elif n9 is not None and abs(n9 - sum(n)) > max(3, .03 * abs(sum(n))):
            HIT['A3 9개월을 3% 넘게 다시 적음(참고)'].append(row)
            if im is None and s4 is not None and abs(q4 - s4) > tol and abs(q4 - c4['옛']) > tol: HIT['A3b 옛 연간에서 새 9개월을 뺌(요약재무정보로 봄)'].append(row)
        m4[k] = c4
    # A4 잠정실적과 어긋남. 4분기는 A3 에서 봄. 2026년 분기는 확정 보고서가 자라서, 분기보고서와도 다를 때만
    for q, x in pre.items():
        for k in ('rev', 'op', 'ni'):
            if k not in x or q == '2025Q4' or t in P['fy']: continue
            val, no, how, wd = x[k]; m, w = g(q, k), F.was(t, q, k); f3 = q3.get(k) if q == '2026Q3' else None
            if m is None or near(m, val, .02, max(1, wd)) or w is not None and near(w, val, .02, max(1, wd)) or f3 and near(f3[0], m, .01, 1): continue
            HIT['A4 잠정실적과 어긋남' if how == '당기실적' else 'A4b 옛 분기: 뒤에 다시 적힌 값(참고)'].append([t, nm(t), q, k, m, w, round(val, 2), no])
    # A9 1~9월 = 세 분기의 합. 다르면 화면이 n9(보고서의 누적)를 써야 함
    for y, j in (('2026', 1), ('2025', 3)):
        for k in ('rev', 'op', 'ni'):
            n = [g(f'{y}Q{i}', k) for i in (1, 2, 3)]; v_ = q3.get(k) or []
            if None in n or len(v_) < 4 or near(sum(n), v_[j], .01, 1): continue
            z = P['n9'].get(t, {}).get(k); ok = z and near(z[0 if y == '2026' else 1], v_[j], .005, 1); HIT['A9 1~9월이 세 분기의 합과 다름, 보고서 값도 안 씀' if not ok else 'A9b 1~9월이 달라 보고서 값을 씀(참고)'].append([t, nm(t), y, k, round(sum(n), 1), v_[j]])
    # A8 부호: 총이익 - 판관비와 영업이익, 세전이익 - 세금과 순이익의 부호가 거꾸로
    I0 = {}
    for n_, a in S[t]['inc']: I0.setdefault(re.sub(r'\s|\(.*?\)|^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\.', '', n_), a)
    pre_, tax = I0.get('법인세비용차감전순이익'), I0.get('법인세비용'); m = g('2026Q3', 'ni')
    if pre_ and tax and m is not None and '중단' not in ''.join(I0) and abs(m) > 1 and near(pre_[0] - tax[0], -m, .01, .1) and not near(pre_[0] - tax[0], m, .01, .1): HIT['A8 순이익의 부호가 거꾸로'].append([t, nm(t), m, pre_[0], tax[0]])
    m, r = g('2026Q3', 'op'), F.row(t, '2026Q3')
    if '영업손실' in I0 and I0['영업손실'][0] > .5 and '영업이익' not in I0 and m is not None and m > .5 and not (g('2026Q3', 'gp') is not None and r[F.C['sga']] is not None and near(r[F.C['gp']] - r[F.C['sga']], m, .01, .1)): HIT['A8b 영업이익의 부호가 거꾸로(영업손실이라고만 적은 곳)'].append([t, nm(t), m])
    # A5 원가의 뜻이 분기마다 바뀜: 어떤 분기는 영업비용 전부(매출 - 영업이익)가 원가 칸에, 어떤 분기는 일부만
    z = [(q, abs(r[F.C['rev']] - r[F.C['cogs']] - r[F.C['op']]) <= max(.3, .005 * r[F.C['rev']]) and not r[F.C['sga']], 1 - r[F.C['cogs']] / r[F.C['rev']]) for q, r in L[-9:] if r[F.C['rev']] and r[F.C['rev']] > 1 and None not in (r[F.C['cogs']], r[F.C['op']])]
    if len({x[1] for x in z}) > 1: HIT['A5 원가 칸이 어떤 분기만 영업비용 전부'].append([t, nm(t), ' '.join(f"{q}{'전부' if a else ''}:{b:.2f}" for q, a, b in z)])
    # A6 1년 전 값이 반올림된 채 비율을 셈
    inc = {}
    for n_, a in S[t]['inc']:
        import prioryear as Yp
        for k in ('rev', 'op', 'ni'):
            if k not in inc and Yp.PAT[k].match(Yp.name(n_)): inc[k] = a
    for k, a in inc.items():
        m, w = g('2026Q3', k), F.was(t, '2025Q3', k); w = g('2025Q3', k) if w is None else w
        if m is None or w is None or not near(m, a[0], .01, .11) or not w or a[2] <= 0 or w <= 0: continue
        r0, r1 = (m / w - 1) * 100, (a[0] / a[2] - 1) * 100
        if abs(r0 - r1) > max(1, .02 * abs(r1)): HIT['A6 증감률이 원문과 1%p, 2% 넘게 다름'].append([t, nm(t), k, m, w, round(a[0], 3), round(a[2], 3), round(r0, 1), round(r1, 1)])
    # A7 영업이익 아래 다리: 기타손익, 금융손익 줄이 원문에 따로 있으면 그것과, 없으면 수익 - 비용과
    b = {x[0]: x for x in BEL.get(t, {}).get('b', [])}; I = [(re.sub(r'\s|\(주.*|\(손실\)|^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\.', '', n_), a) for n_, a in S[t]['inc']]; D = {}
    for n_, a in I: D.setdefault(n_, a)
    for k, one, two in (('금융손익', ('금융손익', '순금융손익', '순금융수익'), ('금융수익', '금융비용')), ('기타손익', ('기타손익', '순기타손익'), ('기타수익', '기타비용'))):
        if k not in b: continue
        z = next((D[n_] for n_ in one if n_ in D and any(D[n_])), None); Z = [z] if z else [[x + s_ * y for x, y in zip(D[two[0]], D[two[1]])] for s_ in (1, -1)] if two[0] in D and two[1] in D else []; Z = [z for z in Z if z]
        ok = lambda z: all(abs(b[k][1 + i] - z[j]) <= max(2, .1 * abs(z[j])) for i, j in ((0, 0), (1, 2)))
        sub = [sum(x[i] for x in b.values() if x[0] in (k, '지분법과 관계기업')) for i in (1, 2)]; more = [sum(x[i] for x in b.values() if x[0] in (k, '지분법과 관계기업', '금융손익')) for i in (1, 2)]   # 회사의 '기타손익' 소계가 지분법이나 금융손익까지 담은 곳은 화면이 더 잘게 나눈 것
        if z and any(abs(y[0] - z[0]) <= 2 and abs(y[1] - z[2]) <= 2 for y in (sub, more)): continue
        if Z and not any(map(ok, Z)): HIT['A7 손익 다리의 묶음이 원문의 소계와 다름' if len(Z) == 1 else 'A7b 손익 다리의 묶음에 다른 줄이 섞임'].append([t, nm(t), k, b[k][1:4], [[round(z[0], 1), round(z[2], 1)] for z in Z]])
for k in sorted(HIT): print(k, len(HIT[k]), '칸', len({x[0] for x in HIT[k]}), '곳')
dump('a', HIT)
