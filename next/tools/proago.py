"""큰 고객의 1년 전 값 (AI 없음). 올해 값을 읽은 바로 그 표의 머리줄로 '전분기' 칸(또는 바로 아래 '전분기' 표의 같은 고객 칸)을 찾을 때만 적어요.
옆 칸이 다른 고객의 올해 값인지, 한 해 전체 값인지 모르면 비워 둬요. prochsay.py 가 큰 고객(top)을 정한 뒤 불러요.
ago(L, R, r8) → {줄 번호: [억, 원문에 적힌 비중 또는 None, 원문 줄, 꼴]}"""
import re
import probig
n_ = lambda s: re.sub(r'\s+', ' ', s).strip(); sq = lambda s: re.sub(r'[\s().,㈜*]|주식회사|\d(?=\))', '', s); U = (1e-8, 1e-5, 1e-2, 1.0, 1e-4)
NOW = re.compile(r'당 ?(?:3 ?)?(?:분 ?|반 ?)?기|2026|당누적|누적 ?당|\(당\)|당 ?해|당 ?기간'); OLD = re.compile(r'전 ?(?:3 ?)?(?:분 ?|반 ?)?기|2025|전누적|전년|\(전\)')
WHOLE = re.compile(r'기말|연간|온기|12월|12 ?개월|전기(?!.{0,6}(?:3분기|누적))|2025 ?년?도?(?!.{0,12}(?:분기|9월|누적|1~9|9개월|\.0?9|\.0?1))'); NINE = re.compile(r'분 ?기|누 ?적|9 ?월|9 ?개월|동기|\.0?9')
def val(c):
    v = probig.val(c); return v
def per(t):
    """칸 이름 → 1 올해, -1 지난해 같은 때, -2 지난해 한 해이거나 모름, 0 말이 없음"""
    a, b = NOW.search(t), OLD.search(t)
    if a and b: return 0
    if a: return 1
    if not b: return 0
    if re.search(r'2024|2023|전전', t): return -3
    return -1 if NINE.search(t) and not re.search('(?<!분)기말|연간|온기', t) else -2
def cells(l): return [n_(x) for x in l.split('|')]
def table(L, i):
    """i 줄이 든 표의 (첫 줄, 끝 줄 다음). 표가 아닌 글을 만나면 멈춰요"""
    a = i
    while a > 0 and i - a < 26 and '|' in L[a - 1] and not L[a - 1].startswith('## '): a -= 1
    b = i + 1
    while b < len(L) and '|' in L[b] and b - i < 40: b += 1
    return a, b
def split(c):
    """줄 → (이름 칸들, 값 칸들의 자리)"""
    ix = [k for k, x in enumerate(c) if val(x) is not None and k]; f = ix[0] if ix else len(c); e = ix[-1] + 1 if ix else len(c)
    while e < len(c) and c[e] == '' and ix: e += 1   # 값이 빈 칸('| |')도 칸이에요
    return c[:f], list(range(f, e))
def heads(L, a, i, w0, N):
    """i 줄 위의 머리줄을 값 칸 N 개로 펴요. 값 줄이 나온 뒤의 머리줄은 새 표의 것"""
    H = []
    for j in range(i - 1, a - 1, -1):
        c = cells(L[j]); v = [x for x in c if (val(x) or ('', 0))[0] in ('n', 'p') and not re.fullmatch(r'20\d\d', x)]
        if v:
            if H: break
            continue
        if re.match(r'주요 ?고객에 대한 ?(?:정보|기술)', c[0]) or any(len(x) > 60 for x in c): continue
        if any(c): H.insert(0, c)
        if len(H) > 1 and any('단위' in x for x in c) and len([x for x in c if x]) <= 2: break   # 이 표의 첫 줄('당분기 | (단위 : 천원)'). 그 위는 앞 표예요
    T = [''] * N; O = []
    for h in H:
        h = [re.sub(r'\s*\((?:\*|주)\d*\)$', '', x) for x in h]
        if any('단위' in x for x in h) and len([x for x in h if x]) <= 2: O.append(' '.join(h)); continue
        while len(h) > 1 and re.search(r'부문|비고|관련|지역|구분|내용|관계|국가|유형|품목|사업', sq(h[-1])) and not re.search(r'고객|거래처|매출처|[A-Z] ?사|기업$|㈜|\(주\)', h[-1]) and not re.search(r'매출액|금액|비[율중]|기$', h[-1]): h = h[:-1]
        b = next((q for q, x in enumerate(h) if x), 0)
        if b and len(h) - b == N: h = h[b:]   # '| | | | | 수익 | 비율': 앞의 빈칸은 이름 칸의 자리
        z = h; e = len(h)
        while e and (per(h[e - 1]) or re.fullmatch(r'(?:당기|전기)?[\s(]*(?:3 ?개월|9 ?개월|누 ?적|(?:매출|수익)? ?금 ?액|매 ?출 ?액?|수 ?익|(?:매출|매출액|수익)? ?비 ?[율중]|구성비|%)[\s)%]*(?:\(.*\))?', h[e - 1])): e -= 1
        if 0 < e < len(h) and N % (len(h) - e) == 0 and not any(per(x) for x in h[:e]) and len(h) != w0 + N: z = h[e:]
        elif len(z) == w0 + N: z = z[w0:]
        elif len(z) > N and not any(per(x) or probig.val(x) for x in z[:-N]) and all(per(x) or re.search('개월|누 ?적|금 ?액|매출|비 ?[율중]', x) for x in z[-N:]): z = z[-N:]
        elif len(z) > 1 and (probig.LAB.fullmatch(z[0]) or not z[0]) and N % (len(z) - 1) == 0: z = z[1:]
        elif N % len(z): z = None
        if z is None or not z: O.append(' '.join(h)); continue
        k = N // len(z); T = [T[q] + ' ' + z[q // k] for q in range(N)]
    return T, H, ' '.join(O)
def label(L, a, j0):
    """표 위의 글에서 당분기 표인지 전분기 표인지"""
    for j in range(j0, max(-1, a - 6), -1):
        t = L[j].strip()
        if not t: continue
        if '|' in t and any((val(x) or ('',))[0] == 'n' for x in cells(t)): return 0
        if len(t) < 60 or '|' in t: p = per(t)
        else: return 0
        if p: return p
    return 0
def amt(c, a, us=U):
    """칸의 값이 a 억 원인 단위"""
    v = val(c)
    if not v or v[0] != 'n' or not v[1]: return None
    return next((u for u in us if abs(v[1] * u - a) <= max(.051, a * 2e-4) and v[1] * u > 0), None)
LB = lambda x: sq(' '.join(z for z in x if len(z) <= 25))
def one(L, i, r, r8):
    c = cells(L[i]); lab, ix = split(c); N = len(ix)
    if not N: return None
    a, b = table(L, i); hit = [(q, amt(c[k], r[1])) for q, k in enumerate(ix) if amt(c[k], r[1])]
    if not hit: return None
    h = len(c) // 2
    if len(c) > 3 and len(c) % 2 == 0 and val(c[h]) is None and sq(c[h]) == sq(c[0]) and hit[0][0] + 1 < h:   # 'A사 | 올해 | 비율 | A사 | 1년 전 | 비율'
        for j in range(i - 1, a - 1, -1):
            p = [per(x) for x in cells(L[j]) if per(x)]
            if p == [1, -1]:
                w = val(c[h + hit[0][0] + 1]); return [round(w[1] * hit[0][1], 2), None, L[i][:260], '칸'] if w and w[0] == 'n' and w[1] > 0 and not (r8 and w[1] * hit[0][1] > r8 * 1.005) else None
        return None
    T, H, O = heads(L, a, i, len(lab), N); q, u = hit[0] if len(hit) == 1 else next(((q, u) for q, u in hit if per(T[q]) == 1 and re.search('누 ?적', T[q])), hit[0])
    P = [per(t) for t in T]; sub = lambda t: (bool(re.search(r'누 ?적', t)), bool(re.search(r'3 ?개월', t)), bool(re.search(r'비 ?[율중]|%|의존', t))); bare = lambda t: sq(re.sub(r'누 ?적|3 ?개월|9 ?개월|금 ?액|매출액|제? ?\d+ ?기|3 ?분기|분 ?기말?|제 ?\d+|20\d\d ?년?|[()]|\d', '', OLD.sub('', NOW.sub('', t))))
    G = [int(m[1]) if (m := re.search(r'제? ?(\d{1,3})(?:\([당전]\))? ?기', t)) else None for t in T]
    if not any(P) and G[q] and any(g == G[q] - 1 for g in G if g): P = [1 if g == G[q] else (-1 if NINE.search(t) or NINE.search(O) else -2) if g == G[q] - 1 else -3 for g, t in zip(G, T)]
    def fine(v, p, k):   # 한 해 값인지 모르는 칸: 적힌 비중으로 되짚은 매출이 지난해 1~9월과 맞을 때만
        if not v: return None
        pp = None
        if p is not None and v / p * 100 and r8: pp = abs(v / p * 100 / r8 - 1)
        if k == -2 and (pp is None or pp > .03): return None
        if r8 and v > r8 * 1.005: return None
        return v
    def pct(cc, jx, z, kk):   # 같은 기간의 비중 칸
        for y in range(z + 1, len(jx)):
            if len(P) == len(jx) and P[y] != P[z]: break
            w = val(cc[jx[y]])
            if w and (w[0] == 'p' or w[1] <= 100 and re.search(r'비 ?[율중]|%|의존', T[y] if y < len(T) else '')): return w[1] if w[1] > 1 or w[0] == 'p' else w[1] * 100
        return None
    if P[q] == 1:   # 한 줄 안에 올해 칸과 지난해 칸
        C = [z for z in range(N) if P[z] in (-1, -2) and sub(T[z]) == sub(T[q]) and bare(T[z]) == bare(T[q])]
        if len(C) == 1 or len(C) > 1 and all(P[z] == -1 for z in C[:1]) and N % 2 == 0 and C[0] == q + N // 2: z = C[0]
        elif not any(p < 0 for p in P): z = None
        else: return None
        if z is not None:
            w = val(c[ix[z]]); w = w and w[1] * u if w and w[0] == 'n' else None; p = pct(c, ix, z, 0); w = fine(w, p, P[z]); return [round(w, 2), p, L[i][:260], '칸'] if w else None
    if not any(p for p in P):   # 고객이 옆으로 놓인 표, 또는 줄 이름이 기간인 표
        l0 = ' '.join(lab)
        if per(l0) == 1:
            for j in range(i + 1, min(b, i + 6)):
                c2 = cells(L[j]); l2, jx = split(c2); k = per(' '.join(l2))
                if k in (-1, -2) and len(jx) == N and bare(' '.join(l2)) == bare(l0): w = val(c2[jx[q]]); w = w[1] * u if w and w[0] == 'n' else None; w = fine(w, None, k); return [round(w, 2), None, L[j][:260], '줄'] if w else None
            return None
    # 올해 표 아래에 같은 꼴의 '전분기' 표
    here = label(L, a, i - 1)
    if here < 0: return None
    nm = [sq(re.sub(r'\s*\((?:\*|주)[^)]*\)$', '', x)) for x in T]; k = 0
    for j in range(i + 1, min(len(L), i + 40)):
        t = L[j].strip()
        if t.startswith('## ') or re.match(r'\(?\d{1,2}\)?[.)] ?[가-힣]', t) and '|' not in t and not OLD.search(t): break
        c2 = cells(L[j]); l2, jx = split(c2) if '|' in L[j] else ([t], [])
        if not any((val(x) or ('',))[0] == 'n' and val(x)[1] > 0 for x in (c2[z] for z in jx)):
            p = per(t) if len(t) < 80 and not re.match(r'주요 ?고객에 ?대한 ?(?:정보|기술|설명)', c2[0]) else 0   # '전분기에는 10%를 넘지 않았습니다' 같은 설명 줄은 머리줄이 아니에요
            if p: k = p
            continue
        if k not in (-1, -2) or LB(l2) != LB(lab): continue
        T2, H2, O2 = heads(L, table(L, j)[0], j, len(l2), max(len(jx), len(c2) - len(l2) if len(c2) - len(l2) == N else 0)); n2 = [sq(re.sub(r'\s*\((?:\*|주)[^)]*\)$', '', x)) for x in T2]
        n2 = [OLD.sub('', x) for x in n2]; n1 = [NOW.sub('', x) for x in nm]
        if N == 1 and len(jx) == 1 and n1[0] == n2[0]: z = 0
        elif not n1[q] and len(jx) == N and not n2[q]: z = q
        elif n1[q] and n2.count(n1[q]) == 1: z = n2.index(n1[q])
        else: return None
        w = val(c2[len(l2) + z]) if len(l2) + z < len(c2) else None; uu = u; w = w[1] * uu if w and w[0] == 'n' else None; w = fine(w, None, k); return [round(w, 2), None, L[j][:260], '아래 표'] if w else None
    return None
SAY = re.compile(r'\(? ?전 ?(?:3 ?)?(?:분 ?|반 ?)?기 ?(?:매출액?|에는|는|:)? ?:? ?([\d,]{5,}) ?(천원|백만원|억원|원)'); SU = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0}
def said(r, r8):
    """글로 적은 고객: '… 매출액은 65,023백만원(전분기: 41,085백만원)입니다'. 두 기간의 고객 수가 다르면 견줄 수 없어 비워요"""
    q = r[3]
    if '|' in q or re.search(r'전 ?(?:분 ?|반 ?)?기[ :에]*(?:\d ?(?:개|곳|명)|해당)', q) or not r[1]: return None
    m = SAY.search(q); a = re.search(r'([\d,]{5,}) ?(천원|백만원|억원|원)', q)
    if not m or not a or a.start() >= m.start() or abs(float(a[1].replace(',', '')) * SU[a[2]] - r[1]) > max(.06, r[1] * 1e-3): return None
    v = float(m[1].replace(',', '')) * SU[m[2]]; return [round(v, 2), None, q[:260], '글'] if v > 0 and not (r8 and v > r8 * 1.005) else None
NMROW = re.compile(r'^(?:주요 ?고객에 대한 ?(?:정보|기술|설명)|회사 ?명|고객 ?명|거래처 ?명|고객사 ?명?|상 ?호)$'); CO = re.compile(r'㈜|\(주\)|\(사\)|주식회사|그 ?종속|그 ?계열|공사$|공단$|협회$|그룹$|(?i:\binc\b|ltd|corp|llc|gmbh)'); GEN = re.compile(r'^(?:주요 ?)?(?:고객사?|거래처|매출처)? ?\(?[A-Z\d가-하]{1,2}\)? ?(?:사|社|고객|업체|거래처|기업|그룹)?(?:와.*|및.*)?$|^주요 ?고객|^10%를 넘는 고객$')
SN = [re.compile(x) for x in (r'외부 ?고객(?:은|인)? ?["“]?((?:\(사\)|\(주\)|㈜|주식회사 )?[가-힣A-Za-z&]{2,24}(?:㈜|\(주\))?)["”]?(?:으로부터|로부터)', r'매출액은 ((?:\(주\)|㈜)[가-힣A-Za-z&]{2,20}|[가-힣A-Za-z&]{2,20}(?:\(주\)|㈜))(?:으로부터|로부터)')]; SX = re.compile(r'고객은 ["“]?([A-Z가-하])["”]? ?(?:사|고객)?["”]? ?(?:\(社\))?["”]? ?이며|주요 ?고객 ?([A-Z])(?:으로부터|로부터)')
def names(L, R):
    """'주요고객1', '10%를 넘는 고객'이라고만 읽은 줄: 같은 표의 '주요 고객에 대한 정보'나 '회사명' 줄, 또는 그 문장에 이름이 적혀 있으면 그 이름으로 → {줄 번호: (이름, 근거 줄)}"""
    S = {}; out = {}
    for i, l in enumerate(L): S.setdefault(n_(l)[:80], []).append(i)
    for k, r in enumerate(R):
        if not GEN.search(r[0]): continue
        if '|' not in r[3]:
            if r[0] != '10%를 넘는 고객': continue
            m = next((m for x in SN for m in [x.search(r[3])] if m and not re.search(r'고객|거래|수익|매출|단일|연결', m[1])), None)
            if m: out[k] = (m[1], ''); continue
            m = re.search(r'([A-Z]) ?사 외 ?(\d) ?(?:개사|곳)', r[3])
            if m: out[k] = (f'10%를 넘는 고객 {int(m[2]) + 1}곳 합', ''); continue
            m = SX.search(r[3])
            if m: out[k] = (f'고객 {m[1] or m[2]}', '')
            continue
        for i in S.get(n_(r[3].split(' … ')[-1].split(' / ')[-1])[:80], []):
            c = cells(L[i]); lab, ix = split(c); hit = [q for q, z in enumerate(ix) if amt(c[z], r[1] or 0)] if r[1] else []
            if len(hit) != 1 or len(ix) < 1: continue
            for way in (range(i - 1, max(-1, i - 6), -1), range(i + 1, min(len(L), i + 6))):   # 위와 아래의 같은 표 안
                for j in way:
                    if '|' not in L[j] or '단위' in L[j] or per(' '.join(cells(L[j])[:1])): break
                    d = cells(L[j])
                    if not NMROW.match(d[0]) or len(d) - 1 != len(ix): continue
                    v = d[1 + hit[0]]
                    if CO.search(v) and 2 < len(v) <= 40 and d.count(v) == 1 and not re.search(r'10 ?%|매출|차지|수익|, | 등$', v): out[k] = (v, L[j][:200])
            if k in out: break
    return out
def ago(L, R, r8):
    out = {}; S = {}
    for i, l in enumerate(L): S.setdefault(n_(l)[:80], []).append(i)
    for k, r in enumerate(R):
        if not r[1]: continue
        w = said(r, r8)
        if w: out[k] = w; continue
        q = n_(r[3].split(' … ')[-1].split(' / ')[-1])
        for i in S.get(q[:80], []):
            z = one(L, i, r, r8)
            if z: out[k] = z; break
    return bad(out, R)
def bad(out, R):
    """한 번 더: 1년 전이라고 읽은 값이 같은 표의 다른 고객의 올해 값이면 버려요"""
    for k in list(out):
        if any(j != k and r[1] and abs(out[k][0] - r[1]) <= .051 for j, r in enumerate(R)) and out[k][3] != '칸': del out[k]
    return out
