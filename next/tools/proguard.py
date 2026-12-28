#!/usr/bin/env python3
"""한국 회사 분기 재무에서 셈으로 드러나는 틀린 칸을 고치거나 비운다. prokr.py 가 원 단위 그대로일 때 부른다.
원칙: ① 두 가지 근거(항등식, 다른 갈래 자료, 앞뒤 분기 크기)가 맞을 때만 고친다 ② 근거가 하나면 비운다 ③ 드문 값이라는 까닭만으로는 건드리지 않는다(목록에만)
④ 고친 것과 비운 것은 모두 [종목, 분기, 칸, 앞 값, 새 값, 까닭 번호]로 남긴다. 같은 자료를 두 번 넣어도 결과가 같다.
입력 rows = {분기: {칸: 원 또는 None}}, two = {분기: {rev, op, ni, assets, liab, eq}} (data/kr/q-*.json, DART 주요 계정). 두 걸음으로 나뉜다. fix = 고치기(원 단위 그대로, 1~3, 5, 9번), cut = 비우기(prior.py 로 4분기를 고친 다음, 4, 6, 7번). 시험: python3 test_proguard.py"""
import statistics as st
WHY = {
    1: '보고서 자료의 단위가 한 분기만 달라 앞뒤 분기와 셈이 맞는 단위로 되돌렸어요.',
    2: '보고서 자료에 1월부터 쌓인 숫자가 석 달 칸에 들어 있어 앞 분기를 뺐어요.',
    3: '비용이 음수로 적혀 있어 매출과 이익의 셈이 맞는 양수로 바꿨어요.',
    4: '한 해 숫자가 중단한 사업을 빼는 등 다시 적혀서, 앞 세 분기를 빼면 4분기가 맞지 않아 비웠어요.',
    5: '자산이 부채와 자본을 더한 값과 달라, 셈이 맞는 DART 주요 계정 숫자로 바꿨어요.',
    6: '더하거나 빼서 맞아야 하는 숫자가 서로 맞지 않아 비웠어요.',
    7: '부분이 전체보다 크거나 0보다 작아서 비웠어요.',
    12: '한 해와 앞 세 분기의 부호가 달라 4분기 설비투자에 앞 아홉 달이 두 번 더해져 있어, 다시 뺐어요.',
    13: '한동안 다른 줄의 숫자가 들어온 것으로 보여 비웠어요. 앞뒤 분기와 세 배 넘게 다른데 자산 합계는 그만큼 움직이지 않았어요.',
    14: '받은 자료에 다른 줄의 숫자가 들어 있어 보고서 원문의 숫자로 바꿨어요.',
    15: '받은 자료를 더하면 보고서 원문의 누적 설비투자와 달라, 원문과 맞게 고치거나 비웠어요.',
    19: '보고서에 1월부터 쌓인 설비투자가 앞 분기까지 쌓인 숫자보다 작아졌어요. 그래서 빼면 마이너스예요. 회사가 앞 분기 숫자를 고쳐 적은 것으로 보이고, 이 석 달에 쓴 돈은 따로 적혀 있지 않아요.',
    27: '받은 자료에는 이 석 달이 비어 있어, 보고서 원문의 1~9월 순이익에서 다른 두 분기를 뺐어요.',
    20: '받은 자료에는 이 칸이 비어 있어 보고서 원문의 숫자를 넣었어요.',
    21: '받은 자료에는 이 석 달이 비어 있어, 보고서 원문의 1~9월 설비투자에서 앞 두 분기를 뺐어요.',
    26: '받은 자료에는 이 석 달이 비어 있어, 보고서 원문의 1~9월 영업활동 현금흐름에서 앞 두 분기를 뺐어요.',
    16: '한 분기 설비투자가 유형자산의 절반을 넘는데 유형자산은 늘지 않아서, 다른 숫자가 들어온 것으로 보고 비웠어요.',
    22: '사업보고서의 한 해 숫자가 다시 적은 새 기준이라, 앞 세 분기를 더한 옛 숫자 대신 새 기준으로 다시 적은 1~9월을 뺐어요.',
    23: '한 해 숫자는 새 기준인데 앞 세 분기는 옛 기준이라, 빼면 4분기가 맞지 않아 비웠어요.',
    24: '회사가 이번 보고서에서 지난해 1~9월 현금흐름을 다시 적었는데 한 해 숫자가 어느 기준인지 알 수 없어, 빼서 셈하는 4분기를 비웠어요.',
    25: '보험사는 받은 자료에 매출이 없어, 3분기 보고서 손익계산서의 보험수익을 넣었어요.',
    11: '재무상태표가 앞 분기 말과 1원까지 똑같아, 앞 분기 것이 다시 들어온 것으로 보고 비웠어요.',
    10: '앞뒤 분기 말과 견줘 한 번만 20분의 1 아래로 꺼져, 다른 줄이 들어온 것으로 보고 비웠어요.',
    17: '보고서의 석 달 칸은 비어 있고 1월부터 쌓인 숫자만 있어, 이 석 달은 0으로 바로잡았어요.',
    18: '원가가 매출에서 영업이익을 뺀 것보다 커서 있을 수 없는 숫자라 비웠어요.',
    28: '받은 자료의 영업이익 칸과 매출 칸에 같은 숫자가 들어 있어, 틀린 쪽을 비웠어요.',
    29: '회사가 영업비용을 한 줄로 적는 분기와 나눠 적는 분기가 섞여 있어, 원가의 뜻이 같은 분기만 남겼어요.',
    30: '받은 자료의 부호가 손익계산서의 셈과 거꾸로라 바로잡았어요.',
    31: '회사가 뒤에 1~9월을 다시 적었지만 한 해 숫자는 처음 낸 기준이라, 처음 낸 1~9월을 빼서 셈했어요. 잠정실적 공시나 3분기 보고서의 요약재무정보로 확인했어요.',
    32: '회사가 매출원가를 따로 나누지 않고 영업비용 한 줄로 적어요. 매출총이익과 판관비는 다른 회사와 견줄 수 없어 비웠어요.',
    9: '매출총이익 칸에 다른 숫자가 들어 있어 매출에서 원가를 뺀 값으로 바꿨어요.',
}
IS = ('rev', 'cogs', 'gp', 'sga', 'op', 'ni'); BS = ('assets', 'ca', 'cash', 'ar', 'inv', 'ppe', 'liab', 'cl', 'eq')
FIN = ('은행', '증권', '보험', '금융', '금융지주', '금융지원', '투자·신탁', '지주·투자', '금융 서비스')   # 매출이 손실로 음수가 될 수 있는 업종


def back(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f'{i // 4}Q{i % 4 + 1}'


def source(rows, src, E8=1e8):
    """보고서 원문(prosrc.json 의 한 회사, 원 단위)과 견준다. ① 설비투자: 누적의 부호가 분기마다 달라 빼기가 더하기가 된 곳, 다시 적어 누적이 줄어든 곳. 더하면 원문과 1억 안에서 맞는 풀이가 하나일 때만
    ② 매출채권, 재고, 유형자산: 받은 숫자가 원문의 0.4배 아래나 2.5배 위일 때만 원문으로"""
    log = []; g = lambda q, k: (rows.get(q) or {}).get(k)
    def put(q, k, v, w): o = g(q, k); rows[q][k] = v; log.append((q, k, o, v, w))
    for p, A in sorted((src.get('capex') or {}).items(), key=lambda x: (x[0][:4], len(x[0]) < 5)):   # 아홉 달을 먼저 맞추고 한 해를
        y = p[:4]; L = [f'{y}Q{i}' for i in ((1, 2, 3) if p[4:] else (1, 2, 3, 4))]; d = [g(q, 'capex') for q in L]
        if p == '2026N' and d[2] is None and None not in d[:2] and L[2] in rows and min(d[:2]) >= 0: v = A - d[0] - d[1]; put(L[2], 'capex', round(v), 21 if v >= 0 else 19); continue   # 석 달 칸만 비었다: 원문의 1~9월에서 앞 두 분기를 뺀다
        off = abs(sum(d) - A) if None not in d else 0
        if not off or min(d) < 0 or off <= max(.06 * E8, .002 * A): continue
        big = off > max(2 * E8, .01 * A); tol = E8 if big else max(.03 * E8, .0005 * A)   # 작은 어긋남은 1원 가까이 맞는 풀이만
        S = {}   # c = 누적, s = 적은 부호. 받은 값 d = |s·c - s'·c'|
        def go(i, c, s, z):
            if i == len(d): abs(c - A) <= tol and S.setdefault(tuple(round(x / E8, 1) for x in z), z); return
            for s2 in (1, -1):
                for t in (s * c + d[i], s * c - d[i]):
                    if t * s2 >= 0: go(i + 1, abs(t), s2, z + [abs(t) - c])
        go(1, d[0], 1, [d[0]]); up = [z for z in S.values() if min(z) >= 0]; dn = [z for z in S.values() if sum(x < 0 for x in z) == 1 and all(abs(abs(x) - w) < 1 for x, w in zip(z, d))]
        if not big and len(up) + len(dn) != 1: up = dn = []
        if len(up) == 1 and A > 0:
            for q, v, o in zip(L, up[0], d):
                if abs(v - o) >= 1: put(q, 'capex', round(v), 15)
        elif len(dn) == 1: i = next(i for i, x in enumerate(dn[0]) if x < 0); put(L[i], 'capex', -d[i], 19)   # 원문의 누적이 앞 분기보다 줄었다: 빼면 마이너스. 부호를 원문대로 둔다
        elif p == '2026N' and off > max(E8, .02 * A) or y >= '2025' and big and off > .1 * A: put(L[-1], 'capex', None, 15)   # 앞 해는 다시 적은 숫자일 수 있다
    for k in ('ar', 'inv', 'ppe'):
        for q, v in (src.get(k) or {}).items():
            x = g(q, k); a = g(q, 'assets')
            if x is None and q in rows and a and 0 < v <= a:   # 받은 자료에 이 줄이 없다. 여태 쓰던 줄과 크기가 이어질 때만 원문으로 채운다
                z = [abs(g(y, k)) for y in rows if g(y, k)]; m = st.median(z) if z else v
                if .4 * m <= v <= 2.5 * m: put(q, k, v, 20)
                continue
            if x is None or v <= 0 or not a or v > a or .4 * v <= x <= 2.5 * v or abs(x - v) < .01 * a: continue
            z = [abs(g(y, k)) for y in rows if g(y, k)]; m = st.median(z) if z else v; far = lambda y: max(y / m, m / y) if y else 1e9
            if far(v) >= far(abs(x)): continue   # 원문 줄이 이 회사가 여태 쓰던 줄과 다른 것이다
            put(q, k, v, 14)
    return log


def switched(rows, E8=1):
    """한동안 다른 줄이 들어온 칸: 매출채권, 재고, 유형자산이 뚝 바뀌었다가 돌아온다. 유동자산(또는 비유동자산)도 함께 움직였으면 진짜로 보고 둔다. 돌려주는 것: [(분기, 칸)]"""
    Q = sorted(rows); out = []; g = lambda q, k: (rows.get(q) or {}).get(k)
    for k, J in (('ar', 3.5), ('ppe', 4), ('inv', 5)):
        a = [q for q in Q if g(q, k) is not None]
        if len(a) < 8: continue
        flat = lambda n, p, x: (lambda u, v: max(u / v, v / u) if u and v and u > 0 and v > 0 else 1)(g(p, n), g(x, n))
        def box(q): t, c = g(q, 'assets'), g(q, 'ca'); return None if t is None else c if k != 'ppe' else None if c is None else t - c
        def jump(p, x):
            u, v = g(p, k), g(x, k); hi, lo = max(u, v), max(min(u, v), .01 * E8)
            return hi > 50 * E8 and hi >= J * lo and hi - lo > .02 * (g(x, 'assets') or 0) and hi / lo > 1.8 * flat('assets', p, x) * (1 if k == 'ppe' else flat('rev', p, x))
        def real(p, x):   # 묶음(유동자산, 비유동자산)이 같은 쪽으로 절반 넘게 따라 움직였나
            u, v = box(p), box(x); d = g(x, k) - g(p, k); return u is None or v is None or (v - u) * d > 0 and abs(v - u) >= .5 * abs(d)
        S = [[a[0]]]
        for p, x in zip(a, a[1:]): S.append([x]) if jump(p, x) else S[-1].append(x)
        if len(S) < 2: continue
        md = [st.median(max(g(q, k), .01 * E8) for q in s) for s in S]; near = lambda x, y: max(x / y, y / x) < 2.8
        i = max(range(len(S)), key=lambda i: sum(len(s) for s, m in zip(S, md) if near(m, md[i]))); ref = md[i]; base = [near(m, ref) for m in md]
        if sum(len(s) for s, b in zip(S, base) if b) < .55 * len(a): continue
        odd = [j for j, b in enumerate(base) if not b]
        if len(odd) > 2 and len({q[5] for j in odd for q in S[j]}) == 1: continue   # 해마다 같은 분기면 계절
        step = [max(g(p, k) / g(x, k), g(x, k) / g(p, k)) for s in S for p, x in zip(s, s[1:]) if g(p, k) > 0 and g(x, k) > 0]; calm = st.median(step) if step else 9
        if calm > 1.45: continue   # 본디 분기마다 크게 오르내리는 회사
        hit = []
        for j in odd:
            L, R = any(base[:j]), any(base[j + 1:]); ends = [(S[i][-1], S[i + 1][0]) for i in (j - 1, j) if 0 <= i < len(S) - 1]
            edge = max(md[j] / ref, ref / md[j]) >= 15 and len(S[j]) <= 4 and (R is False or k != 'ppe')
            if (L and R or edge) and not (all if len(S[j]) >= 3 and calm < 1.3 else any)(real(*e) for e in ends): hit.append(j)
        hit += [j for j in odd if j not in hit and any(near(md[j], md[i]) for i in hit)]   # 비운 토막과 같은 크기면 같은 줄이다
        out += [(q, k) for j in hit for q in S[j]]
    return out


def oneline(rows, put, E8=1):
    Q = sorted(rows); g = lambda q, k: (rows.get(q) or {}).get(k)
    # 29 원가 칸이 어떤 분기만 영업비용 전부(매출 - 영업이익): 뜻이 다른 분기끼리 원가율을 견주게 된다 (글로벌텍스프리). 최근 아홉 분기
    R9 = [q for q in Q[-9:] if None not in (g(q, 'rev'), g(q, 'cogs'), g(q, 'op')) and g(q, 'rev') > E8]; al = [q for q in R9 if not g(q, 'sga') and abs(g(q, 'rev') - g(q, 'cogs') - g(q, 'op')) <= max(.3 * E8, .005 * g(q, 'rev'))]; no = [q for q in R9 if q not in al]
    if al and no:
        if len(no) == 1 and len(al) >= 4: q = no[0]; put(q, 'cogs', g(q, 'rev') - g(q, 'op'), 29); g(q, 'gp') is not None and put(q, 'gp', g(q, 'op'), 29); put(q, 'sga', None, 29)
        else: [put(q, k, None, 29) for q in Q if q <= al[-1] and not g(q, 'sga') for k in ('cogs', 'gp')]


def clean(rows, two=None, ind='', step='all', E8=1e8):
    """rows 를 그 자리에서 고친다. E8 = 1억을 적는 수(원이면 1e8, 억 원이면 1). 돌려주는 것: [(분기, 칸, 앞 값, 새 값, 까닭)]"""
    two, log, Q = two or {}, [], sorted(rows)
    near = lambda a, b, t=.005, floor=1.5 * E8: a is not None and b is not None and abs(a - b) <= max(floor, t * abs(b))
    g = lambda q, k: (rows.get(q) or {}).get(k)
    def put(q, k, v, w):
        o = g(q, k)
        if o is None and v is None or o == v: return
        rows[q][k] = v; log.append((q, k, o, v, w))
    def around(q, k, n=4):   # 가까운 앞뒤 분기의 가운데 크기
        i = Q.index(q); a = [abs(g(x, k)) for x in Q[max(0, i - n):i] + Q[i + 1:i + 1 + n] if g(x, k)]
        return st.median(a) if len(a) >= 2 else None

    if step != 'cut':
        # 1 단위: 매출이나 자산이 앞뒤의 100배를 넘고, 천이나 백만으로 나누면 제자리로 온다
        for part, key in ((IS, 'rev'), (BS, 'assets')):
            for q in Q:
                v, m = g(q, key), around(q, key)
                if v is None or not m or m < 5 * E8 or v < 100 * m: continue
                s = next((u for u in (1e3, 1e6, 1e8) if m / 3 < v / u < m * 3), None)
                if not s: continue
                for k in part:
                    if g(q, k) is not None: put(q, k, g(q, k) / s, 1)
                nx = q
                if part is IS and q[5] in '123':   # 누적도 같은 단위였다면 그해 4분기에서 되돌린다
                    y = q[:4]; q4 = f'{y}Q4'; r4 = g(q4, 'rev')
                    if q[5] == '3' and r4 is not None and r4 < -20 * m:
                        for k in IS:
                            c = [g(f'{y}Q{i}', k) for i in (1, 2, 3)]; x = g(q4, k)
                            if x is None: continue
                            if None in c: put(q4, k, None, 1); continue
                            put(q4, k, x + s * sum(c) - sum(c), 1)
                        a = {k: g(q4, k) for k in IS}
                        if not (a['rev'] is not None and m / 3 < a['rev'] < m * 3 and (None in (a['cogs'], a['gp']) or near(a['rev'] - a['cogs'], a['gp'], .01))):
                            for k in IS: put(q4, k, None, 1)

        # 1 현금흐름은 보고서에 누적으로만 있다. 누적으로 되돌려 단위를 맞춘 뒤 다시 뺀다
        size = [abs(g(q, 'rev')) for q in Q if g(q, 'rev')]; size = 4 * st.median(size) if size else 0
        for y in sorted({q[:4] for q in Q}):
            for k in ('cfo', 'capex'):
                raw = [g(f'{y}Q{i}', k) for i in (1, 2, 3, 4)]
                if size < 20 * E8 or not any(x is not None and abs(x) > 1000 * size for x in raw): continue
                pre = new = 0
                for i, x in enumerate(raw):
                    q = f'{y}Q{i + 1}'
                    if x is None or pre is None: pre = None; x is None or put(q, k, None, 1); continue
                    c = min((pre + x, pre - x), key=abs) if k == 'capex' and abs(x) > 1000 * size and abs(pre) > 1000 * size else pre + x   # 설비투자는 뺀 다음 부호를 떼어 담는다
                    v = next((c / u for u in (1, 1e3, 1e6, 1e8) if abs(c / u) < 5 * size), None)
                    if v is None: put(q, k, None, 1); pre = None; continue
                    put(q, k, round(v - new), 1); pre, new = c, v
        # 12 설비투자의 부호: 앞 세 분기는 양수로, 한 해는 음수로 적은(또는 거꾸로) 회사는 빼기가 더하기가 되어 4분기에 앞 아홉 달이 두 번 들어간다. 유형자산이 그만큼 안 늘었을 때만
        for q in [x for x in Q if x[5] == '4']:
            a = [g(back(q, i), 'capex') for i in (1, 2, 3)]; x = g(q, 'capex')
            if x is None or None in a or min(a) < 0: continue
            T = sum(a); v = x - 2 * T; p, p0 = g(q, 'ppe'), g(back(q, 1), 'ppe')
            if x > 3 * max(a) and x > 30 * E8 and .1 * T < v < T and None not in (p, p0) and p - p0 < .45 * x: put(q, 'capex', v, 12)
        # 11 앞 분기 재무상태표가 그대로 다시 들어온 것
        if E8 > 1:
            for a, q in list(zip(Q, Q[1:]))[::-1]:
                z = [k for k in BS if g(q, k) is not None and g(a, k) is not None]
                if len(z) >= 6 and all(g(q, k) == g(a, k) for k in z) and abs(g(q, 'assets') or 0) > 20 * E8: [put(q, k, None, 11) for k in BS]
        # 17 석 달 칸이 빈 보고서: 받은 석 달 값이 그해 앞 분기를 더한 값과 1원까지 같으면 누적이 들어온 것이다
        if E8 > 1:
            for y in sorted({q[:4] for q in Q}):
                for k in IS:
                    pre = g(f'{y}Q1', k)
                    for n in (2, 3):
                        v = g(f'{y}Q{n}', k)
                        if v is None or pre is None: break
                        if v == pre and abs(v) >= 1000: put(f'{y}Q{n}', k, 0, 17); v = 0
                        pre += v
        # 2 석 달 칸에 든 누적
        for q in Q:
            n = int(q[5])
            if n not in (2, 3): continue
            P = [back(q, i) for i in range(1, n)]
            if any(g(p, 'rev') is None for p in P) or g(q, 'rev') is None: continue
            r, pr = g(q, 'rev'), sum(g(p, 'rev') for p in P)
            if pr <= 5 * E8: continue
            hit = False; z = [two.get(x, {}).get('rev') for x in [q] + P]
            if None not in z and z[0] > 0 and near(r, sum(z), .02) and not near(r, z[0], .1): hit = True
            elif n == 3 and None in z:   # 다른 갈래가 없으면 세 숫자가 함께 그럴 때만
                m = around(q, 'rev', 3); hit = bool(m) and all(g(q, k) is not None and None not in [g(p, k) for p in P] and around(q, k, 3) and g(q, k) > 2.3 * around(q, k, 3) and .7 < (g(q, k) - sum(g(p, k) for p in P)) / around(q, k, 3) < 1.4 for k in ('rev', 'cogs', 'sga'))
            if hit:
                for k in IS:
                    v, p = g(q, k), [g(x, k) for x in P]
                    if v is not None: put(q, k, None if None in p else v - sum(p), 2)

        # 3 비용의 부호: 매출과 이익의 셈이 양수일 때만 맞는다
        for q in Q:
            r, c, p, s, o = (g(q, k) for k in ('rev', 'cogs', 'gp', 'sga', 'op'))
            if c is not None and c < 0 and r is not None and r > 0:
                if (near(r + c, p) and not near(r - c, p)) or (p is None and s is not None and o is not None and near(r + c - abs(s), o, .01)): put(q, 'cogs', -c, 3)
                elif p is None and s is None and -c < 1.6 * r and -c > .2 * r and o is not None and r + c - o > -.05 * r: put(q, 'cogs', -c, 3)
            c = g(q, 'cogs')
            if s is not None and s < 0 and o is not None:
                base = p if p is not None else (r - c if None not in (r, c) else None)
                if base is not None and near(base + s, o, .01) and not near(base - s, o, .01): put(q, 'sga', -s, 3)
        for q in [x for x in Q if x[5] == '4']:   # 앞 세 분기 누적과 한 해의 부호가 달라 4분기가 두 번 더해지거나 빼진 것. 셈이 맞을 때만
            for k in ('cogs', 'sga'):
                x, a = g(q, k), [g(back(q, i), k) for i in (1, 2, 3)]; r, c, p, o = (g(q, z) for z in ('rev', 'cogs', 'gp', 'op'))
                if x is None or None in a: continue
                fit = (lambda v: near(r - v, p)) if k == 'cogs' and None not in (r, p) else (lambda v: near((p if p is not None else r - (c or 0)) - v, o)) if o is not None and (p is not None or None not in (r, c)) else None
                if not fit or fit(x): continue
                T = sum(abs(z) for z in a); v = next((v for v in (-x, x - 2 * T, -x - 2 * T, x + 2 * T) if v > 0 and .3 * T / 3 < v < 3 * T / 3 and fit(v)), None)
                if v is not None: put(q, k, v, 3)
        for k in ('cogs', 'sga'):   # 늘 음수로 적거나, 셈으로 확인된 분기가 있는 회사: 크기가 앞뒤와 같은 나머지 분기도 같은 까닭이다
            v = [(q, g(q, k)) for q in Q if g(q, k) is not None]; neg = [q for q, x in v if x < 0]
            if not neg or not (len(neg) >= 4 and len(neg) >= .6 * len(v) or any(x[1] == k and x[4] == 3 for x in log)): continue
            for q in neg:
                m = around(q, k)
                if m and .6 * m < -g(q, k) < 1.6 * m: put(q, k, -g(q, k), 3)
        for q in Q:   # 총이익 칸에 매출이 그대로 들어간 것
            r, c, p, s, o = (g(q, k) for k in ('rev', 'cogs', 'gp', 'sga', 'op'))
            if None not in (r, c, p, s, o) and not near(r - c, p) and near(r - c - s, o, .01): put(q, 'gp', r - c, 9)

        # 28 영업이익 칸에 매출(또는 매출 칸에 영업이익)이 1원까지 같게 들어간 것 (롯데렌탈, 현대차증권). 앞뒤와 크기가 안 맞는 쪽을 비운다. 그해 4분기는 그것을 빼서 만든 값이라 함께 비운다
        eqs = [q for q in Q if g(q, 'rev') and g(q, 'rev') == g(q, 'op') and abs(g(q, 'rev')) > 5 * E8]
        for q in eqs:
            m = [abs(g(x, 'rev')) for x in Q if x not in eqs and g(x, 'rev')]; k = 'rev' if m and g(q, 'rev') < .3 * st.median(m) else 'op'
            if q[5] != '4' and f'{q[:4]}Q4' in rows and f'{q[:4]}Q4' not in eqs: put(f'{q[:4]}Q4', k, None, 28)
            put(q, k, None, 28)
        # 30 부호만 거꾸로인 칸: DART 주요 계정에는 크기가 같고 부호가 반대이고, 손익계산서의 셈도 그쪽일 때만 (아이톡시 영업손실, 다보링크 순손실)
        for q in Q:
            z = two.get(q) or {}; p, s, o, n = (g(q, k) for k in ('gp', 'sga', 'op', 'ni')); a, b = z.get('op'), z.get('ni'); flip = lambda x, y: x is not None and y is not None and x * y < 0 and abs(x + y) <= max(.1 * E8, .01 * abs(y))
            if flip(o, a) and None not in (p, s) and near(p - s, a, .01, .2 * E8): put(q, 'op', a, 30); o = a
            if flip(n, b) and o is not None and o * b > 0 and abs(b) > .5 * E8: put(q, 'ni', b, 30)
        # 5 재무상태표: 셈이 어긋나면 다른 갈래에서 셈이 맞는 세 숫자로
        for q in Q:
            a, l, e = g(q, 'assets'), g(q, 'liab'), g(q, 'eq')
            if None in (a, l, e): continue
            if near(l + e, a, .002) and a > 0: continue
            z = two.get(q) or {}; A, L, E = z.get('assets'), z.get('liab'), z.get('eq')
            if None not in (A, L, E) and A > 0 and near(L + E, A, .002) and sum(near(x, y, .01) for x, y in ((a, A), (l, L), (e, E))) >= (2 if a > 0 else 1):
                for k, v in (('assets', A), ('liab', L), ('eq', E)):
                    if not near(g(q, k), v, .0001, 1): put(q, k, v, 5)

    oneline(rows, put, E8)

    if step != 'fix':
        # 4 한 해에서 뺀 4분기의 기준이 앞 세 분기와 다르다
        for q in [x for x in Q if x[5] == '4']:
            P = [back(q, i) for i in (1, 2, 3)]; r = g(q, 'rev'); pr = [g(p, 'rev') for p in P]; N = [g(back(q, -i), 'rev') for i in (1, 2, 3)]
            bad = False; c, s, o, p = (g(q, k) for k in ('cogs', 'sga', 'op', 'gp'))
            if r is not None and None not in pr and min(pr) > 0:
                m = sum(pr) / 3; year = (r + sum(pr)) / 4; nx = [x for x in N if x and x > 0]
                if r <= 0 and ind not in FIN: bad = True
                elif r < .5 * m and m > 1.3 * year and len(nx) >= 2 and abs(sum(nx) / len(nx) / year - 1) < .3 and ind not in FIN:   # 이듬해가 다시 적은 한 해의 4분의 1과 같다
                    old = [(g(f'{y}Q4', 'rev'), [g(f'{y}Q{i}', 'rev') for i in (1, 2, 3)]) for y in range(2021, 2027) if f'{y}Q4' != q]
                    old = [a / (sum(b) / 3) for a, b in old if a is not None and None not in b and sum(b) > 0 and a > 0]
                    bad = not (old and st.median(old) < .6)   # 해마다 4분기가 작은 회사는 그대로
                elif ind not in FIN and any((g(q, k) or 0) < 0 for k in ('cogs', 'sga')):   # 비용이 음수가 됐다면 매출도 기준이 다르다. 여느 해의 4분기만 한지 본다
                    old = [g(f'{y}Q4', 'rev') / (sum(b) / 3) for y in range(2021, 2027) for b in [[g(f'{y}Q{i}', 'rev') for i in (1, 2, 3)]] if f'{y}Q4' != q and g(f'{y}Q4', 'rev') and None not in b and min(b) > 0]
                    again = sum((g(x, 'sga') or 0) < 0 for x in Q if x[5] == '4') > 1   # 해마다 판관비만 음수면 비용 나누는 법이 다른 회사라 매출은 두고 본다
                    bad = not (.5 if again else .72) < r / m / (min(max(st.median(old), .5), 2) if old else 1) < 1.5
                if not bad and r is not None and 0 < r < .5 * m and m > 20 * E8 and len(nx) == 3 and max(pr) < 1.3 * min(pr) and max(nx) < 1.3 * min(nx) and min(nx) > 1.5 * r and ind not in FIN:   # 앞뒤 여섯 분기가 고른데 4분기만 절반 아래. 다른 해의 4분기는 멀쩡할 때만
                    old = [g(f'{y}Q4', 'rev') / (sum(b) / 3) for y in range(2021, 2027) for b in [[g(f'{y}Q{i}', 'rev') for i in (1, 2, 3)]] if f'{y}Q4' != q and g(f'{y}Q4', 'rev') and None not in b and min(b) > 0]
                    bad = bool(old) and st.median(old) > .8
            if bad:
                for k in ('rev', 'cogs', 'gp', 'sga', 'op'): put(q, k, None, 4)
                z = two.get(q, {}).get('ni')
                if g(q, 'ni') is not None and not near(g(q, 'ni'), z, .02): put(q, 'ni', None, 4)   # 순이익은 중단한 사업까지 든 숫자라 남길 수 있다. 다른 갈래와 같을 때만
            else:   # 매출은 멀쩡한데 비용의 나누는 법만 바뀐 해
                pc = [g(x, 'cogs') for x in P]
                low = c is not None and None not in pc and min(pc) > 5 * E8 and r and c < .15 * sum(pc) / 3 and r > .4 * sum(pr) / 3 if None not in pr else False
                if c is not None and (c < 0 or low): [put(q, k, None, 4) for k in ('cogs', 'gp', 'sga')]
                elif s is not None and s < 0 and not (None not in (p, o) and near(p - s, o, .01) and -s < .5 * abs(p or 1)): put(q, 'sga', None, 4); (g(q, 'gp') is not None and o is not None and g(q, 'gp') < o) and [put(q, k, None, 4) for k in ('cogs', 'gp')]

        # 6 재무상태표가 끝내 안 맞으면 어느 것이 틀린지 모르니 셋 다 비운다
        for q in Q:
            a, l, e = g(q, 'assets'), g(q, 'liab'), g(q, 'eq')
            if None not in (a, l, e) and not near(l + e, a, .002): [put(q, k, None, 6) for k in ('assets', 'liab', 'eq')]

        for q in Q:   # 16 설비투자가 앞 세 분기의 다섯 배를 넘고 유형자산의 절반을 넘는데 유형자산은 그대로
            a = [g(back(q, i), 'capex') for i in (1, 2, 3)]; x = g(q, 'capex'); u, w = g(q, 'ppe'), g(back(q, 1), 'ppe')
            if None not in (x, u, w, *a) and x > 5 * max(a) and x > 30 * E8 and x - (u - w) > .5 * max(u, w) and u - w < .3 * x: put(q, 'capex', None, 16)
        for q, k in switched(rows, E8): put(q, k, None, 13)   # 13 한동안 다른 줄이 들어온 칸

        # 6, 7 남은 모순
        for q in Q:
            r, c, p, s, o = (g(q, k) for k in ('rev', 'cogs', 'gp', 'sga', 'op'))
            if p is None and None not in (r, c, o) and (ind not in FIN or c > 1.5 * abs(r)) and c > r - o + max(3 * E8, .03 * abs(r)): put(q, 'cogs', None, 18); c = None   # 총이익 칸이 없으면 아래 셈이 못 본다
            if r is not None and r < 0 and ind not in FIN: [put(q, k, None, 7) for k in ('rev', 'cogs', 'gp', 'sga', 'op')]
            elif None not in (r, c, p) and not near(r - c, p): [put(q, k, None, 6) for k in ('cogs', 'gp')]
            elif c is not None and c < 0: [put(q, k, None, 7) for k in ('cogs', 'gp')]
            elif p is not None and r is not None and p > r + 1.5 * E8: [put(q, k, None, 7) for k in ('cogs', 'gp')]
            i = Q.index(q); z = [g(Q[j], 'ppe') for j in (i - 1, i + 1) if 0 <= j < len(Q)]; x = g(q, 'ppe')
            if x is not None and len(z) == 2 and None not in z and min(z) > 10 * E8 and max(z) < 2 * min(z) and 20 * x < min(z): put(q, 'ppe', None, 10)
            c, p, s = g(q, 'cogs'), g(q, 'gp'), g(q, 'sga')
            if s is not None and s < 0 and not (o is not None and p is not None and near(p - s, o, .01)): put(q, 'sga', None, 7)
            if g(q, 'assets') is not None and g(q, 'assets') <= 0: [put(q, k, None, 7) for k in ('assets', 'liab')]
            for a, b in (('cl', 'liab'), ('ca', 'assets'), ('ppe', 'assets'), ('cash', 'ca'), ('inv', 'ca'), ('ar', 'ca')):
                x, y = g(q, a), g(q, b)
                if x is not None and (x < 0 or (y is not None and x > y + max(1.5 * E8, .002 * abs(y)))): put(q, a, None, 7)
            if g(q, 'capex') is not None and g(q, 'capex') < 0 and q[5] != '1': pass   # 앞 누적을 다시 적으면 음수가 될 수 있다. 목록에만(audit)
            # 1 뒤에 남은 튐
            for k, part in (('rev', IS), ('assets', ('assets', 'liab', 'eq'))):
                v, m = g(q, k), around(q, k)
                if v is not None and m and m > 5 * E8 and abs(v) > 100 * m: [put(q, x, None, 1) for x in part]
        hold = [None not in (g(q, 'gp'), g(q, 'sga'), g(q, 'op')) and near(g(q, 'gp') - g(q, 'sga'), g(q, 'op'), .01) for q in Q]
        if sum(hold) >= .6 * max(6, len(Q)):   # 늘 맞던 셈이 4분기에만 판관비의 절반 가까이 어긋나면 한 해와 앞 분기의 나누는 법이 다른 것이다
            for q, h in zip(Q, hold):
                p, s, o = g(q, 'gp'), g(q, 'sga'), g(q, 'op')
                if q[5] == '4' and not h and None not in (p, s, o) and p - s - o < -.4 * abs(s) and abs(s) > 20 * E8: put(q, 'sga', None, 4)
    return log
