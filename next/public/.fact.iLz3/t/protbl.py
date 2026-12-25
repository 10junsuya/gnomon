"""표 한 개를 읽어 합계로 검산하고, 씨앗(AI가 뽑은 줄)과 같은 칸에서 빠진 줄을 채워요. 새 글자는 만들지 않아요.
solve(L, seeds) → 상태와 줄. 상태: 맞음(그대로 합이 맞음), 채움(빠진 줄을 채우니 맞음), 일부(안 맞음), 못잼(합계 줄 없음)"""
import re
SUMW = re.compile(r'^[(<\[〔]?\s*(?:(?:합|총|소|누|부문|부분|전체|매출|매입)\s*)*(?:계|합계|총계|소계|합산)\s*[)>\]〕]?(?:\s*\(.*\))?$|^(?:sub\s*)?total$|^총\s*(?:매출액?|매출|매입액?|합)$|^(?:매출액?|매입액?)\s*(?:합계|총계|계)$', re.I)
SIDE = re.compile(r'^[(\[]?(?:내\s*수|수\s*출|국\s*내|해\s*외|국\s*외|로컬|local|domestic|export|직수출|로컬수출)[)\]]?(?:\s*매출|\s*판매)?$', re.I)
ADJ = re.compile(r'내부\s*거래|연결\s*조정|조정|제거|상계|내부매출|부문간|매출\s*에누리|차감')
VAL = re.compile(r'^\s*[₩￦$]?\s*([△▲\-−–(]*)\s*(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(%?)\s*\)?\s*(?:원|백만원|천원)?\s*(?:\(\s*(\d+(?:\.\d+)?)\s*%?\s*\))?\s*$')
cells = lambda l: [c.strip() for c in l.strip().strip('|').split('|')] if l.count('|') else [l]
nn = lambda s: re.sub(r'\s+', '', s)
SUMQ = re.compile(r'^[(<\[〔]?.{0,12}(?:합계|소계|총계)[)>\]〕]?$|^(?:매출|매입|제품|상품|영업수익)?총?계$')
def issum(c): return bool(SUMW.match(c.strip()) or SUMQ.match(nn(c)))
def val(c):
    """칸 → (값, 괄호 속 비중, 소수 자리). 숫자가 아니면 None"""
    if c.strip() in ('-', '–', '−', ''): return (0.0, None, 0)
    m = VAL.match(c)
    if not m: return None
    v = float(m[2].replace(',', '') + (m[3] or '')); neg = bool(re.search(r'[△▲\-−–(]', m[1])); return (-v if neg else v, float(m[5]) if m[5] else None, len(m[3] or '.') - 1)
isv = lambda c: val(c) is not None and c.strip() not in ('-', '–', '−', '')
def span(L, i):
    """i 줄과 이어진 표. 단위만 적힌 줄은 건너뛰고, 칸 수가 바뀌며 새 머리글이 나오면 끊어요"""
    n = len(cells(L[i])); a = b = i
    while a > 0 and '|' in L[a - 1] and len(cells(L[a - 1])) == n: a -= 1
    while b + 1 < len(L) and '|' in L[b + 1] and len(cells(L[b + 1])) == n: b += 1
    return a, b
YEAR = re.compile(r'^(?:제?\s*\d+\s*기.*|(?:19|20)\d\d.*|\d{2}\.\d.*|\'\d\d.*)$')
def headn(R):
    """머리글 줄 수: 긴 숫자가 하나도 없는 앞줄들"""
    k = 0
    for r in R:
        if any(isv(c) and not YEAR.match(c) for c in r): break
        k += 1
    return k
def mk(i, lab, v, kids=()): return {'i': i, 'lab': lab, 'v': v, 'kid': list(kids)}
def side(k): return bool(k) and all(any(SIDE.match(c) for c in z['lab']) for z in k)
def tree(rows, tol):
    """합계 줄이 나오면 바로 앞 줄들의 합과 견줘 그 밑으로 접어요"""
    st = []
    for i, lab, v in rows:
        S = [k for k, c in enumerate(lab) if issum(c)]; node = mk(i, lab, v); node['sum'] = bool(S)
        if S:
            pre = [nn(c) for c in lab[:S[0]]]; s = 0; hit = None
            for k in range(len(st) - 1, -1, -1):
                s += st[k]['v']
                if abs(s - v) <= tol(len(st) - k, v): hit = k
                if hit is not None and (k == 0 or [nn(c) for c in st[k - 1]['lab'][:S[0]]] != pre): break
            if hit is not None: node['kid'] = st[hit:]; del st[hit:]
        st.append(node)
    return st
def solve(rows, places=0):
    """→ (맨 윗줄들, 총합, 맞았나). 못 재면 총합이 None"""
    tol = lambda n, v: max((n + 1) * .505 * 10 ** -places, 2e-5 * abs(v))
    if not rows: return None
    G = {}
    for r in rows:   # 합계 | 수출, 소계 | 내수: 전체나 묶음의 한쪽. 진짜 합계 줄이 따로 있으면 빼고, 없으면 둘을 더해요
        S = [k for k, c in enumerate(r[1]) if issum(c)]
        if S and any(SIDE.match(c) for c in r[1][S[0] + 1:]): G.setdefault(tuple(nn(c) for c in r[1][:S[0] + 1]), []).append(r)
    for key, half in G.items():
        full = [r for r in rows if r not in half and tuple(nn(c) for c in r[1][:len(key)]) == key and issum(r[1][-1])]
        if full or len(half) < 2: rows = [r for r in rows if r not in half]
        else: k = rows.index(half[-1]); rows = rows[:k + 1] + [(half[-1][0], list(half[-1][1][:len(key)]) + ['합계'] * (len(half[-1][1]) - len(key)), sum(r[2] for r in half))] + rows[k + 1:]; rows = [r for r in rows if r not in half]
    st = tree(rows, tol)
    if len(st) == 1 and st[0]['kid']: return st[0]['kid'], st[0]['v'], True, st[0]
    tot = next((z for z in reversed(st) if z['sum'] and issum(z['lab'][0])), None)
    if not tot: return st, None, False, None
    if tot['kid'] and len(tot['kid']) > 1:   # 합계에 못 들어간 줄이 앞에 남아 있으면 못 믿어요
        left = [z for z in st[:st.index(tot)] if z['v'] and not z['sum']]; return tot['kid'], tot['v'], not left, tot
    b = [z for z in st if z is not tot]; out = []; k = 0
    while k < len(b):   # 윗줄이 아래 줄들의 합인 표(여객 / 국제선 / 국내선)
        s = 0; m = None
        for j in range(k + 1, min(len(b), k + 15)):
            s += b[j]['v']
            if j - k >= 2 and b[k]['v'] and abs(s - b[k]['v']) <= tol(j - k, s): m = j; break
        if m: out.append(dict(b[k], kid=b[k + 1:m + 1])); k = m + 1
        else: out.append(b[k]); k += 1
    for B in (out, b):
        if abs(sum(z['v'] for z in B) - tot['v']) <= tol(len(B), tot['v']): return B, tot['v'], True, tot
    return b, tot['v'], False, tot
def ids(z): return {z['i']} | {i for k in z['kid'] for i in ids(k)}
def cut(top, seeds, tot=None):
    if tot and tot['i'] in seeds: return [tot]   # 품목이 하나뿐이라 합계 줄이 곧 그 품목
    return cut_(top, seeds)
ANON = re.compile(r'^(?:[A-Za-z]|[가-하])\s*(?:사|社|업체|고객사?|거래처|은행)?$|^(?:거래처|고객사?|매출처)\s*[A-Za-z\d]+$')
def anon(z): return any(ANON.match(c.strip()) for k in z['kid'] for c in k['lab'])
def cut_(top, seeds):
    """합계 나무를 씨앗이 고른 높이에서 잘라요: 씨앗 줄은 그대로, 씨앗이 없는 가지는 이웃과 같은 높이로. → 줄들, 씨앗이 모두 들어갔나"""
    def go(z, up):
        if z['i'] in seeds or not z['kid']: return [z]
        if ids(z) & seeds: return many(z['kid'])
        return [z] if side(z['kid']) or up or anon(z) else many(z['kid'])
    def many(Z):
        up = any(z['i'] in seeds and sum(bool(k['v']) for k in z['kid']) > 1 and not side(z['kid']) for z in Z); return [x for z in Z for x in go(z, up)]
    return many(top)
def table(L, i, amt):
    """근거 줄 i 와 금액 글자 → 표의 줄들, 금액 칸, 이름 칸들"""
    if '|' not in L[i]: return None
    a, b = span(L, i); R = [cells(x) for x in L[a:b + 1]]; me = R[i - a]
    c = [k for k, x in enumerate(me) if nn(x) == nn(amt) or (val(x) and val(x)[1] is not None and nn(x).startswith(nn(amt)))]
    if not c: return None
    return a, b, R, c
def labels(R, h, col):
    """이름 칸: 금액 칸 앞에서 숫자가 거의 없는 칸"""
    out = []
    for k in range(col):
        v = [r[k] for r in R[h:]]
        if sum(isv(x) for x in v) <= .2 * len(v): out.append(k)
    return out
def block(L, a, b, i, col):
    """같은 칸 수의 표 안에서 다시 나오는 머리글로 끊어, i 가 든 조각만"""
    R = [cells(x) for x in L[a:b + 1]]; cut = [0]
    for k in range(1, len(R)):
        if not any(isv(c) and not YEAR.match(c) for c in R[k]) and any(isv(c) for c in R[k - 1]) and not re.fullmatch(r'[-\s]*', R[k][col]) and not issum(R[k][0]): cut.append(k)
    cut.append(len(R)); s = next(x for x, y in zip(cut, cut[1:]) if x <= i - a < y); e = next(y for x, y in zip(cut, cut[1:]) if x <= i - a < y)
    return a + s, a + e - 1
def read(L, i, amt, col=None):
    """→ dict(leaf=[(줄 번호, 이름 칸들, 값)], total, ok, col, labs, h)"""
    t = table(L, i, amt)
    if not t: return None
    a, b, R, cs = t; best = None
    for c in ([col] if col is not None else cs):
        a2, b2 = block(L, a, b, i, c); Q = [cells(x) for x in L[a2:b2 + 1]]; h = headn(Q); lab = labels(Q, h, c)
        if not lab: lab = [0] if c > 0 else []
        if not lab: continue
        rows = []; places = 0; d = [bool(re.search(r'\$|USD', q[c])) for q in Q[h:]]; fx = any(d) and not all(d)
        for k in range(h, len(Q)):
            v = val(Q[k][c])
            if v is None or fx and re.search(r'\$|USD', Q[k][c]): continue
            places = max(places, v[2]); rows.append((a2 + k, [Q[k][x] for x in lab], v[0]))
        s = solve(rows, places); z = dict(a=a2, b=b2, h=h, col=c, lab=lab, Q=Q, rows=rows, top=s[0] if s else [], total=s[1] if s else None, ok=bool(s and s[2]), tot=s[3] if s else None)
        if best is None or (z['ok'], z['total'] is not None) > (best['ok'], best['total'] is not None): best = z
    return best
