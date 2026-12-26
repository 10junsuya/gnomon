"""3분기보고서 주석의 부문별 매출 (AI 없음). 제품 탭에서 사업보고서 표가 회사의 일부만 담을 때 빈 곳을 채워요.
부문 이름 줄과 매출 줄을 짝지어, 부문을 모두 더한 값(또는 외부 고객에게 판 값)이 그 회사의 같은 기간 매출과 1% 안에서 맞을 때만 써요. 맞지 않으면 아무것도 안 줘요"""
import re
from probig import unit, val, n_, NOW, OLD, LAB
SEG = re.compile(r'부문|사업 ?(?:부|군|본부)|영업 ?의 ?종류|보고 ?단위'); ROW = re.compile(r'^(?:\W*(?:[ⅠI1]\s*[.)])?\s*)(?:(?:외부 ?고객|외부)(?:으로부터의?|에 ?대한|과의|의)? ?)?(?:매출액?|수익|영업 ?수익|매출 ?및 ?지분법.{0,6}|외부 ?(?:매출액?|수익|고객))(?: ?\(?(?:외부|외부 ?고객.{0,8}|매출액|순액)\)?)?(?: ?합계)?$|외부 ?(?:고객)?.{0,8}(?:매출|수익)')
OUT = re.compile(r'합 ?계|총 ?계|^계$|소 ?계|조정|제거|내부 ?거래|연결 ?후|상계|차감|부문 ?간'); GEO = re.compile(r'국내|해외|한국|대한민국|미국|중국|일본|유럽|아시아|미주|북미|남미|베트남|인도|지역|국가|외국|내수|수출|아메리카|싱가포르|대만|태국|홍콩|인도네시아|독일|영국|캐나다|호주|멕시코|브라질|중동|오세아니아|동남아|러시아|폴란드|^EU$|말레이|필리핀|본사'); BADN = re.compile(r'개월|누 ?적|단위|^\d|당 ?(?:분|반)?기|전 ?(?:분|반)?기|20\d\d|^(?:보고 ?부문|영업 ?부문|부문|금액|비율|구분|매출|수익|공시 ?금액|재무제표.*|중요한.*|기업 ?전체.*|제품과 ?용역.*|고객.*|한 ?시점.*|기간에.*|.*[인이]식.*|재화.*|용역.*|총 ?매출.*|이자|이자 ?(?:수익|비용)|감가상각.*|매출 ?원가|판매비.*|급여|.*손익|.*이익|수행의무.*|특정 ?시점.*|.*이전.*)$')
KIND = re.compile(r'(?:제품|상품|용역|기타|임대료?|수수료|로열티|서비스|공사|운송|원재료|부산물|임가공|제품 ?및 ?상품|상품 ?및 ?제품)(?: ?(?:매출|수익|판매|제공|등|수입|의|매출액))*'); CUST = re.compile(r'고객 ?\(?[\dA-Z가-하]|[A-Z]\W? ?사$|거래처|㈜|\(주\)|주식회사|공사$|투자조합|펀드')
def tidy(n): n = re.sub(r'(?<![가-힣])((?:[가-힣] ){1,4}[가-힣])(?![가-힣])', lambda m: m[1].replace(' ', ''), n); return re.sub(r'\s*\((?:\*|주)\s?\d*\)$|\s*\*+\d*$|\s*(?:매출|수익)$', '', n).strip()
def land(N): Q = [n for n in N if not re.fullmatch(r'기타.*|그 ?외.*', n)]; return sum(bool(GEO.search(n)) for n in Q) >= .5 * len(Q)
def good(N, A):
    P = [(tidy(n), a) for n, a in zip(N, A) if n and not OUT.search(n)]
    if all(KIND.fullmatch(n) or KIND.fullmatch(n + ' 매출') for n, _ in P) or any(CUST.search(n) for n, _ in P): return None
    return P if len(P) > 1 and len({n for n, _ in P}) == len(P) and not any(BADN.search(n) for n, _ in P) and not land([n for n, _ in P]) else None
def pickc(H, N):
    """칸 N개 가운데 올해 누적인 칸 번호들과 그 이름"""
    cu = next((h for h in H if len(h) and N % len(h) == 0 and any(re.search(r'누 ?적', x) for x in h) and any('개월' in x for x in h)), None); pr = next((h for h in H if len(h) and N % len(h) == 0 and any(OLD.search(x) for x in h) and any(NOW.search(x) for x in h)), None); ix = list(range(N))
    if pr: ix = [k for k in ix if NOW.search(pr[k // (N // len(pr))])]
    if cu:
        w = N // len(cu) if N % len(cu) == 0 else 1; ix = [k for k in ix if re.search(r'누 ?적', cu[k // w])]
    nm = None
    for h in H:   # 이름 줄: 칸 수가 꼭 맞거나 고른 칸 수와 같은 것 가운데 가장 아래 것
        if h is cu or h is pr or any(BADN.search(x) for x in h if x) and not any(OUT.search(x) for x in h): continue
        if len(h) == N: nm = [h[k] for k in ix]
        elif len(h) == len(ix): nm = h
        elif N % len(h) == 0 and cu and len(h) * 2 == N: nm = [h[k // 2] for k in ix]
    return ix, nm
def read(L, rev):
    """→ [[부문, 억, 원문 줄], …] 또는 None"""
    if not rev or rev <= 0: return None
    nt = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?(?:연결 ?)?재무제표 ?주석', l)), 0); best = None
    i = nt
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = [[n_(x) for x in l.split('|')] for l in L[a:i]]; pre = ' '.join(L[max(nt, a - 5):a]); u = unit(' '.join(L[max(nt, a - 2):a + 2])[-120:]) 
        if not (SEG.search(pre) or SEG.search(' '.join(L[a:a + 5]))) or re.search(r'고객|거래처|지역|국가', L[a - 1][-60:]) and not SEG.search(L[a - 1][-60:]) or re.search(r'^\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기', L[a - 1].strip()) and not NOW.search(L[a - 1]): continue
        old = False; H = []
        for q, c in enumerate(T):
            l = L[a + q]; un = unit(l)
            V = [(k, val(x)) for k, x in enumerate(c)]; b = next((k for k, v in V if v and k and (v[0] == 'n' and v[1] > 99 or v[0] == '-')), None)
            if b is None or un:
                if re.match(r'\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기', l): old = True
                elif re.match(r'\W*당 ?(?:3 ?)?(?:분 ?|반 ?)?기', l): old = False; H = []
                u = un or u
                h = [x for x in c]
                while h and (not h[0] or LAB.fullmatch(h[0])): h = h[1:]
                if h and not un and len(' '.join(h)) < 400: H.append(h)
                continue
            if old: continue
            lab = [x for x in c[:b] if x]; W = [v for _, v in V[b:]]
            if not lab: continue
            if ROW.search(lab[-1]) and all(v for v in W) and len(W) > 1:   # 부문이 가로로 선 표
                ix, nm = pickc(H, len(W))
                if nm and len(nm) == len(ix):
                    A = [W[k][1] if W[k][0] in 'n-' else 0 for k in ix]; r = fit(nm, A, u, rev, [l[:260]] * len(ix), good)
                    if r and (not best or '외부' in lab[-1]): best = r
        if best: return best
        # 부문이 세로로 선 표
        D = [(c, l) for c, l in zip(T, L[a:i]) if len(c) > 1 and val(c[0]) is None and any(v and v[0] == 'n' and v[1] > 99 for v in map(val, c[1:]))]
        if len(D) > 1:
            hd = [c for c in T[:3] if not any(val(x) and val(x)[0] == 'n' and val(x)[1] > 99 for x in c)]; W = max({len(c) for c, _ in D}, key=lambda w: sum(len(c) == w for c, _ in D)); D = [d for d in D if len(d[0]) == W]
            hh = [h[1:] if h and LAB.fullmatch(h[0]) else h for h in hd]
            if any(re.search(r'매출|수익', x) for h in hd for x in h) or re.search(r'매출|수익', pre[-120:]):
                for k in range(1, W):
                    t = ' '.join(h[k - 1] if len(h) == W - 1 else h[(k - 1) // ((W - 1) // len(h))] if h and (W - 1) % len(h) == 0 else '' for h in hh)
                    if OLD.search(t) and not NOW.search(t) or re.search(r'3 ?개월|이익|손익|자산|부채|비[율중]|상각', t): continue
                    A = [(val(c[k]) or ('-', 0))[1] for c, _ in D]; r = fit([c[0] for c, _ in D], A, u, rev, [l[:260] for _, l in D], good)
                    if r: return r
    return None
def fit(nm, A, u, rev, Q, good):
    P = good(nm, A)
    if not P: return None
    s = sum(a for _, a in P); nm = [tidy(n) for n in nm]
    for w in ([u] if u else []) + [x for x in (1e-8, 1e-5, 1e-2) if x != u]:
        if abs(s * w / rev - 1) < .01: q = {n: x for n, x in zip(nm, Q)}; return [[n, round(a * w, 1), q[n]] for n, a in P if a > 0] if sum(a > 0 for _, a in P) > 1 else None
    return None
def fromask(o, L, rev):
    """예상 질문이 읽어 둔 부문 매출(public/ask, seg_rev)도 같은 원문 줄이 그대로 있을 때 써요. 더해서 회사 매출보다 크면 부문끼리 사고판 것이 든 값이라 x 를 붙여요"""
    R = []
    for e in o.get('e', []):
        if e[0] == 'seg_rev' and e[4] == '억' and e[5] == '1~9월' and 0 < e[7] <= len(L) and e[1] and e[2] and e[2] > 0: R.append([tidy(re.sub(r' ?부문$', '', e[1]) if len(e[1]) > 4 else e[1]), float(e[2]), n_(L[e[7] - 1])[:260]])
    if len(R) < 2 or not rev or len({x[0] for x in R}) < len(R) or any(BADN.search(x[0]) for x in R) or land([x[0] for x in R]): return None
    k = sum(x[1] for x in R) / rev; return {'r': R, **({'x': 1} if k > 1.01 else {})} if .97 < k < 2.5 else None
