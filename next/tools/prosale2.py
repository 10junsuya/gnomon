"""제품별 매출을 한 번 더 (AI 없음). prosale.py 가 못 읽은 회사에만 써요. 칸을 짚는 법을 따지지 않고,
줄을 모두 더해 회사의 한 해 매출과 꼭 맞는 칸(오차 0.6%)을 찾아요. 맞는 칸이 없으면 안 써요. 이름은 머리의 '품목' 칸에서 가져와요"""
import collections, re
import prochk, protidy
from prosale import U, UN, GENK, GEO, TOT, SUBT, LAND, DASH, HEAD_, cells, num, pct, per, n_, s_
ADJ = re.compile(r'조정|제거|상계|차감|내부 ?거래|연결 ?효과'); ITEM = re.compile(r'품 ?목|제 ?품(?! ?명| ?매출)|제품 ?명|서비스|주요 ?제품|상 ?품|세부|내 ?용|구 ?분|계정|종 ?류|매출 ?유 ?형|유 ?형|부 ?문|사 ?업')
OFF = re.compile(r'용 ?도|상 ?표|브랜드|특 ?징|설 ?명|비 ?고|거래처|고객|경 ?로|개시|시작|법 ?인|회 ?사')
NOT = re.compile(r'수주|가격|원재료|매입|생산|경로|조직|점유|시장|손익|이익|자산|부채|지역별|매출처|거래처|고객|연구|설비')
geo = lambda c: bool(GEO.fullmatch(c) or re.fullmatch(r'(?:한 ?국|해 ?외|국 ?내)(?:\(.*\))?', c)); tot = lambda c: bool(TOT.fullmatch(c) or SUBT.fullmatch(c) or re.fullmatch(r'단순 ?합계|.*매출 ?총 ?계|(?:총 ?)?합 ?계 ?.{0,6}', c))
FIRMN = re.compile(r'㈜|\(주\)|주식회사|Ltd|Inc\b')
def val(c):
    c = re.sub(r'\s*\([$€¥][^)]*\)|\s*\((?:USD|EUR|US\$)[^)]*\)', '', c); q = num(c); return q[0] if q and '%' not in c.split('(')[0] else None
isv = lambda c: val(c) is not None or pct(c) is not None or not c
def tables(sec):
    sec = re.sub(r'((?:제? ?\d+ ?\(?[당전]*\)? ?기|20\d\d ?(?:년도?|연도)?)[^\n|]{0,8})\n(\([^|\n]{2,22}\)(?= *(?:\| *[^(|\s]|\n|$)))', r'\1 \2', sec); L = prochk.join(protidy.halves(sec)); i = 0; pre = []; unit = None
    while i < len(L):
        if '|' not in L[i]: m = UN.search(L[i].replace(' ', '')); unit = m[1] if m else unit if len(L[i]) < 60 else None; pre = (pre + [L[i]])[-3:]; i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        a = i; u = unit
        while a < j and re.search(r'단 ?위|기준일|기준 ?:', L[a]) and not re.search(r'\d,\d{3}', L[a]): m = UN.search(L[a].replace(' ', '')); u = m[1] if m else u; a += 1
        ti = next((x for x in reversed(pre) if x.strip() and not re.match(r'^\W*(?:단 ?위|기준)', x)), '')[-50:]
        if j - a > 2 and not NOT.search(re.sub(r'매출 ?(?:및|과) ?(?:주요 ?)?매출처', '', ti)): yield L[a:j], u, ti
        pre = []; unit = None; i = j
def one(T0, unit, R0, y, part=0): return one_(T0, unit, R0, y, part, 0) or one_(T0, unit, R0, y, part, 1)
def one_(T0, unit, R0, y, part, cut):
    """part: 본사만 적은 표처럼 회사 매출의 반을 넘지만 꼭 같지는 않은 표. 표의 합계와 맞고 올해 금액 칸이 분명할 때만"""
    T = [cells(l) for l in T0]; h = 0
    while h < len(T) and h < 5 and not any((val(c) and not per(c) and re.search(r'\d', c)) or pct(c) is not None for c in T[h][1:]): h += 1
    if not h or h >= len(T): return None
    if cut and not re.fullmatch(r'비 ?고', T[0][-1]): return None
    if cut:   # 끝의 비고 칸
        W = max(len(r) for r in T[h:]); T = [r[:-1] if i == 0 or i >= h and len(r) == W and val(r[-1]) in (None, 0.0) else r for i, r in enumerate(T)]
    H, B = T[:h], T[h:]; Q = T0[h:]; ht = ' '.join(c for r in H for c in r)
    if re.search(r'수주|단 ?가|이익|자산|부채|원재료|매입|생산 ?능력|점유율|잔액|판매 ?경로', ht): return None
    if h > 1 and not any(per(c) is not None or HEAD_.search(c) or re.search(r'액|율|중|량', c) for c in H[-1]): return None   # 숫자 없이 토막 난 첫 줄이 머리로 보인 표
    if len({c for r in B for c in r[:2] if re.match(r'제? ?\d{1,3} ?기|20\d\d', c)}) > 1: return None   # 해마다 줄이 따로인 표
    def tail(r):
        k = len(r)
        while k > 1 and isv(r[k - 1]): k -= 1
        return len(r) - k
    n = collections.Counter(tail(r) for r in B if any(val(c) for c in r[1:])).most_common(1)
    if not n or not n[0][0]: return None
    N = n[0][0]; La = max((len(r) - N for r in B if tail(r) >= N), default=0)
    if La < 1 or La > 7: return None
    lh = next((r for r in H if len(r) >= La + 1), H[0]); lh = lh[:La] if len(lh) > La else lh + [''] * (La - len(lh)); h0 = max(H, key=len) if len(max(H, key=len)) > La else H[0]; vl = lambda c: per(c) is not None or bool(re.search(r'매 ?출 ?액|금 ?액|비 ?[율중]|수 ?량|수익$|%|^매 ?출$', c)); shift = next((k for k, c in enumerate(h0) if vl(c)), len(h0)) < La
    use = [k for k in range(La) if not OFF.search(lh[k])]
    if not use or shift and any(OFF.search(c) for c in lh): return None   # 머리와 줄의 이름 칸 수가 달라 어디가 품목인지 모름
    ik = next((k for k in reversed(use) if re.search(r'품 ?목|제 ?품|서비스|상 ?품', lh[k])), use[-1])
    if shift: ik = La - 1
    R = []; prev = [''] * La; intot = False
    for r, q in zip(B, Q):
        t = tail(r)
        if t < N:
            if any(val(c) for c in r[1:]): return None
            continue
        k = len(r) - N; l = r[:k]; v = r[k:]
        if not any(l): return None
        T_ = any(tot(c) for c in l if c); G = all(geo(c) or DASH.fullmatch(c) or not c for c in l)
        if len(l) < La:
            if len(l) == 1 and ik == La - 2 and re.search(r'매 ?출 ?처|^구 ?분$', lh[-1]) and any(tot(c) for r_ in B[:-1] for c in r_[:1]) and not T_: full = prev[:-1] + l   # 품목마다 '주택용, 업무용 … 소계'
            elif len(l) == 1 and ik < La - 1 and not geo(l[0]) and not T_: full = prev[:ik] + l + [''] * (La - 1 - ik)
            else:
                if not R: return None   # 첫 줄부터 이름 칸이 모자라요
                full = [l[0]] + [''] * (La - len(l)) + l[1:] if len(l) > 1 and GENK.fullmatch(prev[La - len(l)]) and not GENK.fullmatch(l[0]) else prev[:La - len(l)] + l   # 갈래 칸이 윗줄과 합쳐진 새 부문
        else: full = [c if c not in ('"', '〃', '″') else p for c, p in zip(l, prev)]
        full = [p if c in ('"', '〃', '″') else c for c, p in zip(full, prev)]
        adj = bool(ADJ.search(' '.join(l)))
        if T_ and not adj: intot = True; R.append(('t', prev, v, q)); continue
        if intot and G: R.append(('t', prev, v, q)); continue
        intot = False; R.append(('a' if adj else 'g' if any(geo(c) for c in l if c) else 'v', full, v, q)); prev = full
    if part:
        hp = next((r for r in H if len([1 for c in r if per(c) is not None]) > 1), None); P = [per(c) for c in hp if per(c) is not None] if hp else [1]
        if N % len(P) or P != sorted(P, reverse=True) or len(P) > 1 and P[0] > 1900 and P[0] < int(y): return None
        m_ = N // len(P); sub = [c for c in H[-1]][-(N + (len(max(B, key=len)) - La - N)):][:m_] if m_ > 1 else ['금액']; w = [k for k, c in enumerate(sub) if re.search(r'금 ?액|매 ?출 ?액|매출$', c)]
        if len(w) != 1: return None
    for c in ([w[0]] if part else range(N)):
        A = []; k = 0
        for m, (kd, l, v, q) in enumerate(R):
            x = val(v[c]); 
            if x is None and not DASH.fullmatch(v[c]) and v[c]: A = None; break
            if kd == 't':   # 내수, 수출이 비고 합계만 적힌 묶음
                z = [e for e in A[-2:] if e[0] == l[:La] or e[3] == 'g']
                if z and x and R[m - 1][0] == 'g' and all(not e[1] for e in A[-2:] if e[3] == 'g'): A.append([l, x, q, 'v'])
                continue
            A.append([l, x or 0, q, kd])
        if not A or not any(e[1] > 0 for e in A): continue
        s = sum(e[1] for e in A)
        if not R0: continue
        if part:
            tt = [val(v[c]) for kd, l, v, q in R if kd == 't' and val(v[c])]; u = U.get(unit)
            if not u or not tt or abs(s / max(tt) - 1) > .002 or not .5 <= s * u / R0 <= 1.05: continue
        else: u = next((w for w in ([U[unit]] if unit in U else []) + sorted(U.values()) if abs(s * w / R0 - 1) < (.006 if U.get(unit, w) == w else .0012)), None)   # 적힌 단위와 다르게 읽으려면 거의 꼭 맞아야 한다
        if not u: continue
        O = collections.OrderedDict()
        for l, x, q, kd in A:
            if not x: continue
            nm = l[ik] if l[ik] and not geo(l[ik]) and not DASH.fullmatch(l[ik]) else next((w for w in reversed(l[:ik]) if w and not geo(w) and not DASH.fullmatch(w)), next((w for w in l if w and not geo(w)), ''))
            if kd == 'a': nm = next((w for w in l if ADJ.search(w)), nm)
            g = next((w for w in l[:ik] if w and w != nm and not geo(w) and kd != 'a'), '')
            if g and FIRMN.search(nm) and not FIRMN.search(g): g, nm = '', g   # 회사 이름보다 사업 이름
            nm, g = (re.sub(r'^[-ㆍ·•○●▶]\s*', '', w) for w in (nm, g)); e = O.setdefault((g, nm), [0, []]); e[0] += x; e[1].append(q)
        rows = [[g if len(g) <= 60 else g[:57] + '…', nm if len(nm) <= 60 else nm[:57] + '…', '', round(e[0] * u, 4), round(e[0] / s * 100, 2), None, ' // '.join(e[1])[:400]] for (g, nm), e in O.items() if e[0]]
        if any(not r[1] or re.fullmatch(r'매 ?출 ?액?|금 ?액|부 ?문|사 ?업|\(.*\)|\d.*|소 ?계|계|비 ?율|영업 ?비용|영업 ?이익|구성비|-', r[1]) and not ADJ.search(r[1]) or re.search(r'\d,\d{3}', r[0] + r[1]) for r in rows) or sum(bool(LAND.search(r[1])) for r in rows) >= .4 * len(rows) or len(rows) > 60: return None
        if any('환율' in r[1] for r in rows) or sum(bool(GENK.fullmatch(r[1])) for r in rows) > max(2, .5 * len(rows)) or sum(bool(re.fullmatch(r'[A-Z] ?사', r[1])) for r in rows) > 1 or len({w for r in rows for w in r[:2] if FIRMN.search(w)}) > 2: return None   # 누구에게 팔았나를 적은 표
        if sum(bool(re.match(r'현대자동차|현대차|기아|GM|한국지엠|삼성전자|LG전자|현대모비스|SK하이닉스', r[1])) for r in rows) > 1: return None
        return {'y': int(y), 'k': round(s * u / R0, 4), 't': round(s * u, 2), 't1': None, 'r': rows}
    return None
def broker(biz, y):
    """증권사: 수익원마다 표가 하나씩('위탁영업 | 지난해 | 1Q … 4Q | 합계')인 곳. 표 넷이 넘을 때만"""
    s = next((s for t, s in biz.items() if t[:2] == '2.' and '영업' in t), ''); L = s.split('\n'); R = []
    for i, l in enumerate(L[:-1]):
        if not re.fullmatch(r'1Q \| 2Q \| 3Q \| 4Q \| 합 ?계', l.strip()) or not re.search(r'FY(20\d\d)\s*$', L[i - 1]) or L[i - 1].strip()[-4:] != y or '억원' not in ' '.join(L[max(0, i - 3):i]): continue
        c = cells(L[i + 1]); v = re.match(r'-?[\d,]+', c[-1]) if len(c) == 7 else None
        if not v: return None
        R.append(['', c[0], '', float(v[0].replace(',', '')), 0, None, L[i + 1]])
    t = sum(r[3] for r in R)
    if len(R) < 4 or t <= 0: return None
    for r in R: r[4] = round(r[3] / t * 100, 2)
    return {'y': int(y), 'k': None, 't': round(t, 2), 't1': None, 'r': R}
def read(biz, y, R0):
    C = []
    for t, s in biz.items():
        if t[:2] in ('2.', '4.') and R0:
            for T, u, ti in tables(s):
                r = one(T, u, R0, y)
                if r: C.append(r)
    if not C and R0:
        for t, s in biz.items():
            if t[:2] in ('2.', '4.'):
                C += [r for T, u, ti in tables(s) for r in [one(T, u, R0, y, 1)] if r and len(r['r']) > 1]
        if C: C = [r for r in C if r['k'] > max(q['k'] for q in C) - .01]
    return max(C, key=lambda r: (min(len(r['r']), 12) - 20 * (len(r['r']) > 40) + 3 * bool(sum(bool(x[0]) for x in r['r'])), )) if C else None
