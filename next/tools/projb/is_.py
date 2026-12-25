"""손익계산서와 재무상태표를 읽고, 주석 표를 '두 숫자 맞대기'로 이어요 (이번 값과 1년 전 값이 둘 다 같아야 그 표)"""
from doc import *
def strip(n): return re.sub(r'\s*\((?:주|\*)[^)]*\)', '', n).strip()
def stmt(L, secs, pat):
    for i, (a, s) in enumerate(secs):
        if re.search(pat, s): b = secs[i + 1][0] if i + 1 < len(secs) else len(L); break
    else: return None
    u = 1e-8; R = []; H = None
    for k in range(a, b):
        s = L[k]; m = re.search(r'\(단위 ?: ?([^)]+)\)', s)
        if m and '|' not in s: u = UNIT.get(re.sub(r'\s', '', m[1]), u); continue
        if '|' not in s: continue
        c = [x.strip() for x in s.split('|')]
        if not H and any(x in ('3개월', '누적') for x in c): H = [x for x in c if x]; continue
        v = [num(x) for x in c[1:]]
        if c[0] and any(x is not None for x in v): R.append((strip(c[0]), v, k + 1))
    return u, H, R, a + 1
def income(L, secs):
    r = stmt(L, secs, r'^2-\d\. 연결 (?:포괄)?손익계산서') or stmt(L, secs, r'^4-\d\. (?:포괄)?손익계산서')
    if not r: return None
    u, H, R, ln = r; per = H and len(H) == 4; out = []
    for n, v, k in R:
        if re.search('주당', n): break
        v = v + [None] * (4 - len(v)); out.append({'n': n, 'c3': v[0] if per else None, 'c9': v[1] if per else v[0], 'p3': v[2] if per else None, 'p9': v[3] if per else v[1], 'l': k})
    nm = lambda r: re.sub(r'^(?:[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩXVI]+|\d+)\.', '', r['n'].replace(' ', ''))
    hit = [i for i, r in enumerate(out) if re.match(r'(?:연결|분기|반기|당기|지배)*순(?:이익|손실|손익)', nm(r))]
    end = hit[0] if hit else next((i for i, r in enumerate(out) if re.search('포괄', r['n'])), len(out)) - 1; out = out[:end + 1]
    if not per:   # 한 해 자료: 한 칸뿐이라 석 달 자리에 한 해 숫자를 넣어요
        for r in out: r['c3'], r['p3'], r['c9'], r['p9'] = r['c9'], r['p9'], None, None
    return u, out, ln
def pair(tabs):
    if not any(t.cons and t.per for t in tabs):   # 연결을 내지 않는 회사는 별도 주석을 봐요
        for t in tabs: t.cons = True
    """같은 자리의 이번 표와 1년 전 표를 짝지어요"""
    out = []
    for i, t in enumerate(tabs):
        if t.per not in ('당분기', '당분기말', '당기', '당기말') or not t.cons: continue
        for q in tabs[i + 1:i + 6]:
            if q.sec != t.sec: break
            if q.per in ('전분기', '전기말', '전분기말', '전기') and q.title == t.title and q.per.endswith('말') == t.per.endswith('말'): out.append((t, q)); break
    return out
def cell(v, j): return v[j] if v is not None and j < len(v) else None
def rows(t):
    """[(이름, 값, 줄, 부모)] 합계 포함"""
    P = {}; 
    for nm, v, ch, ln in groups(t):
        for c in ch: P[c[2]] = nm
    return [(l[-1], v, n, P.get(n, '')) for l, v, n in t.rows]
def link(IS, u, prs):
    """손익 줄마다 같은 두 숫자를 가진 주석 줄을 찾아요. → {줄이름: [(이번 표, 옛 표, 줄 번호, 칸, 기간, 배)]}"""
    out = {}
    X = []
    for t, q in prs:
        if not t.unit or t.unit != q.unit: continue
        S = spans(t)
        if not S or len(t.rows) == 0: continue
        Q = {}
        for n, v, k, p in rows(q): Q.setdefault((p, n), []).append((v, k))
        for n, v, k, p in rows(t):
            w = Q.get((p, n))
            if not w: continue
            for j in range(len(v)):
                a, b = v[j], cell(w[0][0], j)
                if a is not None and b is not None and (a or b): X.append((a * t.unit, b * t.unit, t, q, k, w[0][1], j, S[j] if j < len(S) else ('', ''), t.unit, n))
    for r in IS:
        for per in ('3', '9'):
            a, b = r['c' + per], r['p' + per]
            if a is None or b is None or abs(a * u) < .5: continue
            a, b = a * u, b * u
            for x in X:
                tol = max(x[8] * (2.6 if r["l"] == -1 else 1.01), u)
                if abs(abs(x[0]) - abs(a)) <= tol and abs(abs(x[1]) - abs(b)) <= tol and (x[7][1] in ('', per)): out.setdefault((r['n'], r['l']), []).append((per, x))
    return out
