"""표의 줄을 고르게 펴요 (AI 없음). 사업보고서의 표는 칸이 합쳐지거나 여러 줄이 한 칸에 붙어 있어서, 읽기 전에 줄마다 칸 수를 맞춰요.
rows(줄들, 이름들) → (고른 줄들, 고른 줄마다 원문 줄 번호들). 원문에 없는 숫자는 만들지 않아요. 나눈 이름이 확실하지 않으면 한 줄로 묶어요"""
import collections, re
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
sq = lambda s: re.sub(r'\s+', '', s)
MONEY = r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?'
NUMC = re.compile(rf'^[(△▲-]?\s*(?:{MONEY})\s*\)?(?:\s*\(\s*\d{{1,3}}(?:\.\d+)?\s*%?\s*\))?$|^\(?\s*\d{{1,3}}(?:\.\d+)?\s*%\s*\)?$|^[-－–−]$')
isv = lambda c: bool(NUMC.match(c.strip()))
ISO = r'(?:US|A|C|S|HK|NT)?[$＄￥¥€]|(?:US|미)?달러|USD|EUR|JPY|CNY|RMB|GBP|CHF|유로|엔|위안'
FOR = re.compile(rf'^(-?[\d,]+(?:\.\d+)?)\s*(?:천원|백만원|원)?\s*\((?=[^()]*(?:{ISO}))[^()]*\)$', re.I)
SPH = {'매입액', '매입금액', '구입액', '금액', '비율', '비중', '품목', '품명', '구분', '비고', '매입유형', '사업부문', '구체적용도', '용도', '주요매입처', '매입처', '구입처', '원재료', '부재료', '원재료명', '구입금액', '구매금액', '국내', '수입', '기타', '합계', '소계', '총계', '계', '상품', '제품', '외주비', '저장품'}
METR = re.compile(r'^(?:매입 ?(?:금)?액|금 ?액|매입 ?금액)$'); METP = re.compile(r'^(?:비 ?중|비 ?율|구성비)(?: ?\(%\))?$')
YEAR = re.compile(r'20\d\d|제? ?\d{1,3} ?\(?[당전]*\)? ?기|[당전]+ ?기')
HD = re.compile(r'품 ?목|품 ?명|매입|구입|구매|비 ?[율중]|금 ?액|원 ?부? ?재 ?료|용 ?도|부 ?문|유 ?형|구 ?분|비 ?고|기 ?\)?$|년|회사|^상 ?호|특수 ?관계')
def cell(c):
    """한 칸을 고르게: 띄어 쓴 머리 말, 외화를 덧붙인 금액, 점 자리의 쉼표, 별표"""
    c = c.strip(); k = sq(c)
    if k in SPH: return k
    if re.fullmatch(r'(?:수입|국내|내수|해외)/(?:수입|국내|내수|해외)', k): return '-'
    m = re.fullmatch(r'(국내|수입|해외|국외|내수)\(?(?:\*\d?|주\d?)\)*', k)
    if m: return m[1]
    m = FOR.match(c)
    if m: return m[1]
    m = re.fullmatch(r'(\d{1,3}),(\d{2}) ?%', c)
    if m: return f'{m[1]}.{m[2]}%'
    m = re.fullmatch(r'\(([\d,]+) ?백만 ?원, ?([\d.]+) ?%\)', c)
    if m: return f'{m[1]}({m[2]}%)'
    m = re.fullmatch(r'[\[<(] ?(합 ?계|소 ?계|총 ?계) ?[\])>]', c)
    if m: return sq(m[1])
    return c
def parts(c):
    """붙은 숫자 칸을 나눔: '3,329(25.6%)3,347(25.8%)', '4,821,8241,083,082', '33.79%9.63%'. 하나뿐이면 []"""
    s = c.strip(); P = r'\(\s*\d{1,3}(?:[.,]\d+)?\s*%?\s*\)'
    for one in (rf'(?:\d{{1,3}}(?:,\d{{3}})+|\d{{1,3}})(?:\.\d{{1,2}})?\s*{P}', r'\d{1,3}(?:,\d{3})+', r'\d{1,3}(?:\.\d+)?\s*%'):
        if re.fullmatch(rf'(?:{one}\s*){{2,}}', s): return [re.sub(r'(\(\d{1,3}),(\d+ ?%)', r'\1.\2', x.strip()) for x in re.findall(one, s)]
    if re.fullmatch(r'[-－]{2,}', s): return list(s)
    one = rf'\d{{1,3}}(?:,\d{{3}})*(?:\.\d{{1,2}})?\s*{P}'
    if re.fullmatch(rf'(?:(?:{one}|-)\s*){{2,}}', s) and '-' in s[1:]: return [x.strip() for x in re.findall(rf'{one}|-', s)]   # 가운데 줄이 '-'
    return []
HAND = {sq(''.join(v)): v for v in (   # 빈칸 없이 붙어 있어 기계로는 못 나누는 이름. 같은 보고서의 가격 표나 용도 칸에 따로 적힌 이름을 보고 사람이 나눔
    ['원소맥', '옥수수 外', '정제유지外'], ['맥분', '정백', '유지류', '계란'], ['과일원과류', '과일농축액', '돈육', '야채류', '수산물', '기타'],
    ['염산테라조신', '유정란', '일라프라졸 설파이드', '기타'], ['하이트린', '백신', '놀텍', '원부자재'], ['POLYESTER FILM', 'POLYPROPYLENE FILM', 'Al-WIRE외 기타 자재'],
    ['SUMITHION 93% T.G', 'BROFLANILIDE T.G', 'OXOLINIC 90% T.G', 'METCONAZOLE T.G', 'SULFOXAFLOR', '기타'],
    ['스미토모화학아그로서울(주)', 'MITSUI CHEMICALS CROP&LIFE SOLUTIONS.,INC.', '스미토모화학아그로서울(주)', 'SUMMIT AGRO INTERNATION LTD.', 'CORTEVA AGRISCIENCE INTERNATIONAL SARL', '-'])}
def cut(c, k, V):
    """붙은 이름 칸을 k 개로. 빈칸, 되풀이, '외', 아는 이름의 차례로 해 보고 못 나누면 None"""
    s = n_(c); q = sq(s)
    if not s or s == '-': return [''] * k
    if len(HAND.get(q, [])) == k: return HAND[q]
    if re.fullmatch(r'[〃"″]+', q): return ['〃'] * k
    w = s.split(' ')
    if len(q) % k == 0 and q == q[:len(q) // k] * k: return [q[:len(q) // k]] * k   # 원 재 료원 재 료
    X = [x.strip(' ,/') for x in re.split(r'(?<=[외등])(?![부주장화급유])', s) if x.strip(' ,/')]
    if len(X) == k and all(len(x) > 1 for x in X): return X
    if len(w) == k and all(len(x) > 1 for x in w): return w
    memo = {}
    def go(i, n):   # (점수, 나눈 것). 아는 이름만, 모르는 조각은 하나까지
        if n == 0: return (0, []) if i == len(q) else None
        if (i, n) in memo: return memo[i, n]
        best = None
        for j in range(i + 1, min(len(q), i + 24) + 1):
            x = q[i:j]; v = V.get(x, 0)
            if not v and len(x) < 2: continue
            z = go(j, n - 1)
            if z is None: continue
            t = (min(v, 9) * len(x) if v else -20) + z[0]
            if best is None or t > best[0]: best = (t, [x] + z[1])
        memo[i, n] = best; return best
    if len(q) > 160 or k > 12: return None
    z = go(0, k)
    return z[1] if z and sum(not V.get(x) for x in z[1]) <= 1 and z[0] > 0 else None
def halves(text):
    """숫자 없이 끝난 표 줄과 숫자로 끝난 짧은 줄을 이어요: 칸 안에서 줄이 바뀌어 둘로 갈린 줄. 두 줄을 이은 칸 수가 표의 칸 수와 꼭 맞을 때만"""
    L = text.split('\n'); O = []; i = 0
    while i < len(L):
        if '|' not in L[i]: O.append(L[i]); i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = L[a:i]; n = lambda l: l.count('|') + 1; F = [n(l) for l in T if re.search(r'\d,\d{3}|\d ?%', l)]; W = max(F or [0]); k = 0
        while k < len(T):
            c = [x.strip() for x in T[k].split('|')]; d = [x.strip() for x in T[k + 1].split('|')] if k + 1 < len(T) else []
            if k and len(c) >= 3 and d and len(c) + len(d) - 1 >= W > 3 and len(c) + len(d) - 1 in F + [n(T[0]), n(T[0]) + n(T[1]) - 1] and not any(isv(x) and x not in '-－' for x in c) and any(isv(x) and re.search(r'\d', x) for x in d[1:]) and not isv(d[0]) and len(c[-1]) > 12 and not HD.search(d[0]) and not re.search(r'합 ?계|소 ?계', d[0]): O.append(T[k].rstrip() + ' ' + T[k + 1].lstrip()); k += 2; continue
            O.append(T[k]); k += 1
    return '\n'.join(O)
def vocab(texts):
    """품목 이름의 낱말: 표에서 이름 칸에 저 혼자 적힌 말"""
    V = collections.Counter()
    for s in texts:
        W = set()
        for l in s.split('\n'):
            if '|' not in l: continue
            c = [x.strip() for x in l.split('|')]
            if not any(isv(x) and x not in '-－' for x in c): continue
            for x in c[:4]:
                x = sq(re.sub(r'\(.*?\)', '', x))
                if 2 <= len(x) <= 14 and not re.search(r'\d,\d|%|^[\d.\-]+$', x): W.add(x)
        for x in W: V[x] += 1
    for x in ('기타', '원재료', '부재료', '상품'): V[x] += 9
    return V
def table(T, V):
    """T: [(칸들, 원문 줄 번호)] → 같은 꼴. 매입 표에만"""
    T = [([cell(x) for x in c], s) for c, s in T]
    # 1. '매입액 / 비중'이 번갈아 나오는 줄: 한 줄로
    j = next((j for j in range(1, 5) if sum(len(c) > j and bool(METR.match(c[j])) for c, _ in T) >= 2 and sum(bool(METP.match(x)) for c, _ in T for x in c[:2]) >= 2), None)
    if j is not None:
        O = []; i = 0; W = max(len(c) for c, _ in T)
        while i < len(T):
            c, s = T[i]; k = next((q for q in range(min(5, len(c))) if METR.match(c[q])), None)
            if k is not None and i + 1 < len(T) and len(T[i + 1][0]) == len(c) - k and METP.match(T[i + 1][0][0]):
                a, b = c[k + 1:], T[i + 1][0][1:]; pad = [''] * max(0, W - len(c)) if len(c) < W else []
                O.append((c[:k] + [f"{x}({y})" if re.search(r'\d', x) and re.search(r'\d', y) else x for x, y in zip(a, b)], s + T[i + 1][1])); i += 2; continue
            q = next((q for q in range(len(c)) if '매입액' in sq(c[q]) and re.search(r'비[중율]', c[q]) and any(YEAR.search(x) for x in c[q + 1:])), None)
            if not O and q is not None: c = c[:q] + c[q + 1:]
            O.append((c, s)); i += 1
        T = O
    h = 0
    while h < min(3, len(T) - 1) and not any(isv(x) and re.search(r'\d', x) and not re.fullmatch(r'20\d\d', x) or parts(x) for x in T[h][0]) and any(HD.search(x) for x in T[h][0]): h += 1
    if not h: return T
    # 품목 칸에는 '원재료'만 적히고 이름은 용도 칸에 있는 표
    c0 = T[0][0]; a = [i for i, x in enumerate(c0) if re.fullmatch(r'품목|품명', sq(x))]; u = [i for i, x in enumerate(c0) if re.search(r'용도', x)]
    if h == 1 and len(a) == 1 and u == [a[0] + 1]:
        F = [c for c, _ in T[1:] if len(c) >= 3 and not re.match(r'합|소|총|계', sq(c[0]))]; W = len(c0); K = [c[len(c) - W + a[0]] for c in F if len(c) - W + a[0] >= 0]; U = [c[len(c) - W + u[0]] for c in F if len(c) - W + u[0] >= 0]
        if len(K) > 1 and all(re.fullmatch(r'원재료|부재료|원부재료|상품|저장품|제품|외주비|외주가공비', sq(x)) for x in K) and len(set(U)) == len(U) and all(1 < len(x) < 60 for x in U): T[0] = ([('부문' if re.fullmatch(r'품목구분', sq(x)) else '품목' if i == u[0] else '매입유형' if i == a[0] else '결제' if x == '매입유형' else x) for i, x in enumerate(c0)], T[0][1])
    # 2. 머리가 '금액' 하나이고 그 아래에 해가 여럿
    H = [c for c, _ in T[:h]]; D = T[h:]; W = max(len(c) for c, _ in D)
    if h == 2 and not any(YEAR.search(x) for x in H[0]) and len(H[1]) > 1 and all(YEAR.search(x) for x in H[1]) and len(H[0]) - 1 + len(H[1]) == W:
        a = [i for i, x in enumerate(H[0]) if re.fullmatch(r'매입액|금액|매입금액|매입액\(.*\)', sq(x))]
        if len(a) == 1: H = [H[0][:a[0]] + [x + ' 매입액' for x in H[1]] + H[0][a[0] + 1:]]; T = [(H[0], T[0][1] + T[1][1])] + D; h = 1
    elif h == 2 and len(H[1]) == 2 and len(H[0]) + 1 == W and not any(YEAR.search(x) for x in H[0]):   # '매입액 및 비율' 아래 '매입액 | 비율', '주요매입처' 아래 '상호 | 관계'
        k = [i for i, x in enumerate(H[0]) if (re.search(r'매입액.*비[율중]', sq(x)) and METP.match(H[1][1]) or re.search(r'매입처|구입처', x) and re.match(r'상호|회사명|업체명|매입처', H[1][0]))]
        if len(k) == 1: H = [H[0][:k[0]] + (['매입액', '비율'] if METP.match(H[1][1]) else ['매입처', '관계']) + H[0][k[0] + 1:]]; T = [(H[0], T[0][1] + T[1][1])] + D; h = 1
    # 3. 한 칸에 여러 줄이 붙은 줄
    out = []; am = next((i for i, x in enumerate(H[0]) if re.search(r'매입액|금액', x)), None); it = next((i for i, x in enumerate(H[0]) if re.search(r'품목|품명|원재료', sq(x)) and (am is None or i < am)), None)
    for c, s in D:
        P = {i: parts(x) for i, x in enumerate(c)}; ks = {len(p) for i, p in P.items() if p and re.search(r'\d', c[i])}
        if len(ks) != 1 or any(isv(x) and re.search(r'\d', x) and not P[i] for i, x in enumerate(c)): out.append((c, s)); continue
        k = ks.pop(); f = min(i for i, p in P.items() if len(p) == k); sh = len(H[0]) - len(c); X = {i: cut(x, k, V) for i, x in enumerate(c) if not P[i]}
        ix = it - sh if it is not None and 0 <= it - sh < f else None
        good = [i for i in range(f) if X.get(i) and all(X[i]) and len(set(X[i])) == k]
        good.sort(key=lambda i: (all(re.fullmatch(r'원재료|부재료|상품|외주비|저장품|국내|수입', y) for y in X[i]), i != ix, not all(V.get(y) or y.endswith(('외', '등')) for y in X[i]), i))
        if good: ix = good[0]
        else: ix = ix if ix is not None and len(sq(c[ix])) > 6 else max((i for i in range(f)), key=lambda i: len(sq(c[i])), default=None)
        if ix is None: out.append((c, s)); continue
        nm = X.get(ix)
        if not nm or not all(nm) or len(set(nm)) < k and not any(X.get(i) and len(set(X[i])) == k for i in range(f)):   # 이름을 못 나눔: 더한 한 줄로
            r = [*c]
            for i, p in P.items():
                if len(p) != k: continue
                v = [m_ for m_ in (re.match(rf'({MONEY})', x) for x in p) if m_]; pc = [re.search(r'\((\d{1,3}(?:\.\d+)?)', x) for x in p]; S = sum(float(m[1].replace(',', '')) for m in v if m)
                r[i] = f'{S:.2f}%' if '%' in p[0] and not pc[0] else (f'{S:,.0f}' if S == int(S) else f'{S:,.2f}') + (f'({sum(float(m[1]) for m in pc):.2f}%)' if all(pc) else '')
            r[ix] = re.sub(r'\s*외?$', '', n_(c[ix]))[:60] + ' (여러 품목을 더한 금액)'; out.append((r, s)); continue
        for n in range(k): out.append(([p[n] if len(p := P[i]) == k else (X[i][n] if i in X and X[i] and (i == ix or i > f or len(set(X[i])) == 1 or all(re.fullmatch(r'원재료|부재료|상품|외주비|저장품|국내|수입', y) for y in X[i])) else x if i < ix and not P[i] else '') for i, x in enumerate(c)], s))
    D = out; W = max(len(c) for c, _ in D); h0 = H[0]
    # 4. 줄이 짧아진 까닭이 오른쪽에 있을 때(비고, 매입처가 빠지거나 합쳐짐): 값 칸을 맞추고 뒤를 채움
    F = [c for c, _ in D if len(c) == W]; val = [sum(isv(c[i]) and bool(re.search(r'\d', c[i])) for c in F) * 2 > len(F) or bool(F) and all(isv(c[i]) for c in F) and i < W - 1 for i in range(W)]
    if F and any(val):
        vl = max(i for i in range(W) if val[i]); vf = vl
        while vf > 0 and val[vf - 1]: vf -= 1
        nv = vl - vf + 1; tr = W - 1 - vl
        if tr and W <= len(h0) + 1:
            Q = []
            for c, s in D:
                if len(c) < W:
                    e = len(c)
                    while e > 0 and not isv(c[e - 1]): e -= 1
                    b = e
                    while b > 0 and isv(c[b - 1]): b -= 1
                    q = len(c) - e; ok = e - b == nv and b >= 1 and q < tr and any(re.search(r'\d', x) for x in c[b:e])
                    if not ok and q == 0 and e - b > nv and all(x in '-－' for x in c[b + nv:e]): ok = False
                    if ok: c = c + ['-'] * (tr - q)
                Q.append((c, s))
            D = Q
        # 5. 머리보다 칸이 많은 표: 품목 칸이 여럿으로 갈라짐
        x = W - len(h0)
        if h == 1 and 0 < x <= 2 and sum(len(c) == W for c, _ in D) >= 1 and len(D[0][0]) == W and not any(re.fullmatch(r'국내|수입|해외|국외|내수|내자|외자', y) for c in F for y in c):
            hv = [i for i, y in enumerate(h0) if re.search(r'매입액|금액|비율|비중', y) or YEAR.search(y)]; ii = next((i for rx in (r'품목|품명', r'원부?재료', r'^구분$') for i, y in enumerate(h0) if re.search(rx, sq(y))), None)
            if hv and ii is not None and ii < hv[0] and hv[-1] + x == vl and hv[0] + x == vf: 
                nm = ['매입유형' if sum(bool(re.fullmatch(r'원재료|부재료|상품|부자재|원자재|외주비|외주가공비|저장품', sq(c[i]))) for c in F) * 2 > len(F) else '회사명' if any(re.search(r'회사|법인|㈜|\(주\)', c[i]) for c in F) else '부문' for i in range(ii, ii + x)]; h0 = h0[:ii] + nm + ['품목'] + h0[ii + 1:]; T[0] = (h0, T[0][1])
    return T[:h] + D
UNL = re.compile(r'기준일|단 ?위\s*[:;]|현재\]')
def rows(L, V):
    """본문 전체. 매입 표가 아니면 그대로 둬요"""
    O = []; S = []; i = 0; pre = ''
    while i < len(L):
        if '|' not in L[i]:
            O.append(L[i]); S.append([i]); pre = (pre + ' ' + L[i])[-90:] if L[i].strip() else pre; i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        b = a
        while b < i and UNL.search(L[b]): O.append(L[b]); S.append([b]); b += 1
        T = [([x.strip() for x in L[j].split('|')], [j]) for j in range(b, i)]; hd = ' '.join(' '.join(c) for c, _ in T[:2]); hs = sq(hd)
        if len(T) >= 2 and (re.search(r'매입|구입|구매|조달', hs + sq(pre[-60:])) or re.search(r'원부?재료', hs + sq(pre[-60:])) and re.search(r'금액|비[율중]', hs)) and not re.search(r'가격|단가|시세|장부|상각|면적|취득|가동|생산능력|생산실적|수주|차입', hs + sq(pre[-24:])):
            R = table(T, V)
            if [c for c, _ in R] != [c for c, _ in T]:
                for c, s in R:
                    O.append(' | '.join(c)); S.append(s)
                pre = ''; continue
        for j in range(b, i): O.append(L[j]); S.append([j])
        pre = ''
    return O, S
def words(V, text):
    """그 보고서에 적힌 이름을 앞세운 낱말"""
    D = collections.Counter({k: v for k, v in V.items() if v > 2}); [D.update({k: 6 * v}) for k, v in vocab([text]).items()]; return D
