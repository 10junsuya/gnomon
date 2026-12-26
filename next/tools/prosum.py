"""매입 표를 셋째로 읽어요 (AI 없음). 줄마다 값 칸의 수를 세어 자리를 맞추고, 줄을 더해 표의 합계와 맞을 때(또는 비중을 더해 100%일 때)만 써요.
probuy, prostuff 와 달리 매입 표를 모두 읽어요. 앞의 둘이 못 읽었거나 큰 줄을 놓친 회사에서 probuy.py 가 불러요"""
import collections, re
import prochk, protidy
from prostuff import GAP, when
n_ = lambda s: re.sub(r'\s+', ' ', s).strip(); sq = lambda s: re.sub(r'\s+', '', s)
MON = {'백만원': 1e6, '천원': 1e3, '억원': 1e8, '만원': 1e4, '원': 1.0}
UN = re.compile(r'단 ?위[^|\n]{0,16}?(백만 ?원|천 ?원|억 ?원|만 ?원|원)(?! ?/)'); UH = re.compile(r'\((?:단위 ?:? ?)?(백만 ?원|천 ?원|억 ?원)\)')
NO = re.compile(r'Credit|\bCDS\b|JPY|만기|이자율|USD ?/|Swap|파생|명목|미결제|갤런|가격|단 ?가|시세|생산|가동|투자|장부|설비|면적|매출(?!원|유형)|판매|수주|기초|기말|재고|취득|채권|인원|연구|수량|토지|건물|임차|차입|보증')
TOT = re.compile(r'^[\[<(]*(?:합계|計|소계|총계|총합계|합|계|누계|전체합계|전체|총매입액?|매입총계|.*(?:합계|소계|총계)|단순 ?합|단순 ?합산)[\])>]*$|^.{2,20}계$'); ADJ = re.compile(r'내부 ?거래|연결 ?조정|상계|제거|조정')
ORI = re.compile(r'^(국 ?내|수 ?입|해 ?외|국 ?외|내 ?수|외 ?자|내 ?자|원화|외화)(?:산|매입|조달)?(?: ?\([^)]*\))?$'); LAND = re.compile(r'^(?:아시아|유럽|미주|북미|남미|중국|미국|한국|대한민국|일본|인도|베트남|홍콩|대만|싱가포르|프랑스|칠레|이탈리아|독일|스페인|호주|뉴질랜드|멕시코|폴란드|브라질|동남아|국내|해외)(?:지역|법인)?$')
OFF = re.compile(r'용 ?도|사용처|관계|여부|비 ?고|조건|단위|특이'); SUPH = re.compile(r'(?:매입|구입|구매|조달|공급|거래) ?(?:처|선|업체|사)|^상호')
FX = re.compile(r'^\(?\s*(?:US)?[$￥¥€]|^\(?(?:USD|EUR|CNY|JPY|GBP|CHF)')
MONEY = re.compile(r'^\(?\s*[△▲-]?\s*(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(?:원|백만원|천원)?\s*\)?(?:\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*\))?$'); PC = re.compile(r'^\(?\s*-?(\d{1,3}(?:\.\d+)?)\s*%\s*\)?$')
KIND_ = re.compile(r'^(?:주요)?(?:원[,/및]*부?재료(?:비|등)?|부재료(?:비)?|부자재|원자재|원[,/]*부자재|상품|제품|반제품|저장품|외주(?:가공)?(?:비|품)?|상품및기타|원재료및?부재료|상품및원재료|제품및상품)(?:\(.*\))?$')
class KIND:
    match = staticmethod(lambda x: KIND_.match(sq(x)))
DASH = ('-', '－', '–', '−', '--')
def val(c):
    m = MONEY.match(c); return (float((m[1] + (m[2] or '')).replace(',', '')) * (-1 if re.match(r'^[(△▲-]', c) else 1)) if m else None
isv = lambda c: c in DASH or bool(MONEY.match(c) or PC.match(c))
ENT = ['']   # 표 바로 위에 저 혼자 적힌 회사 이름
def blocks(text):
    L = prochk.join(GAP.sub(r'\1 \2', GAP.sub(r'\1 \2', text))); i = 0; pre = []; unit = ''
    while i < len(L):
        if '|' not in L[i]:
            m = UN.search(L[i]); unit = sq(m[1]) if m else unit if len(L[i]) < 6 or re.search('기준', L[i]) else ''
            if L[i].strip(): pre = (pre + [L[i].strip()])[-3:]
            i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        b = a
        while b < i and re.search(r'기준일|단 ?위\s*[:;]|현재\]', L[b]) and not re.search(r'품 ?목|매 ?입 ?유 ?형|원재료', L[b]):
            m = UN.search(L[b]); unit = sq(m[1]) if m else unit; b += 1
        ENT[0] = next((x.strip(' []<>()') for x in reversed(pre) if len(x) < 40 and re.search(r'㈜|\(주\)|주식회사|Ltd|LTD|Inc|INC', x) and not re.search(r'단위|다\.$|주요|원재료|매입|현황|[:_\]]', x)), ''); yield L, b, i, unit, ' '.join(x[-70:] for x in pre); pre = []; unit = ''
ORIS = re.compile(r'^(국 ?내|수 ?입|수 ?출|해 ?외|국 ?외|내 ?수)(?:분|판매|매출)?(?: ?\([^)]*\))?$')
NOS = re.compile(r'수주|가격|단 ?가|생산|매 ?입(?!매출)|원 ?재 ?료|경로|조직|거래 ?처|매출 ?처|고객|이익|손익|비용|자산|부채|채권|인원|연구|투자(?!부문)|차입|계획|달성|시장|점유|수량|시세|시가|설비|지분|건수')
def table(L, a, e, unit, title, V, names, sale=0):   # sale: 매출 표로 읽기 (prosale.third)
    ori = ORIS if sale else ORI; offx = re.compile(OFF.pattern + r'|상표|브랜드|비고') if sale else OFF
    T = protidy.table([([n_(x) for x in L[j].split('|')], [j]) for j in range(a, e)], V); T = [(c, s) for c, s in T if not all(FX.match(x) or not x or x in DASH for x in c)]   # 외화만 적은 줄
    h = 0
    while h < min(4, len(T)) and not any(val(x) is not None and not re.fullmatch(r'20\d\d', x) or PC.match(x) or x in DASH for x in T[h][0]): h += 1
    if unit not in MON and h and re.search(r'단 ?위', T[0][0][0]):   # '풍산특수금속㈜ (백만원)', 'Poongsan Japan (천JPY)' 처럼 회사마다 단위가 다른 표: 백만원인 줄만
        K = []; on = False; w0 = max(len(c) for c, _ in T)
        for c, s in T[h:]:
            m = re.search(r'\((백만원|천원|[^()]{0,4}(?:[$€￥]|[A-Z]{3}|Baht|달러|위안|엔|유로))\)$', c[0])
            if m: on = m[1] == '백만원'; c = [re.sub(r'\s*\([^)]*\)$', '', c[0])] + c[1:]
            if on: K.append((c, s))
        T = T[:h] + K; unit = '백만원' if K else ''; T[0][0][0] = '회사명'
    H = [c for c, _ in T[:h]]; B = T[h:]; k = next((k for k in reversed(range(1, len(H))) if len(H[k]) >= 4 and re.search(r'매입액|매입금액', ' '.join(H[k])) and re.search(r'품 ?목|품 ?명', ' '.join(H[k]))), None)
    if k and not re.search(r'매입액|매입금액|품 ?목', ' '.join(H[0])): m = UN.search(' '.join(' '.join(c) for c in H[:k])); unit = unit or (sq(m[1]) if m else ''); H = H[k:]   # 앞에 다른 작은 표가 붙은 것: 진짜 머리부터
    hd = ' '.join(' '.join(c) for c in H); m = UH.search(hd) or UN.search(hd); unit = unit or (sq(m[1]) if m else '')
    if not H or not B or unit not in MON: return None
    near = re.sub(r'생산 ?설비|생산 ?품목|생산 ?제품|매출 ?유형|판매관리비', '', title[-60:])
    pr = max([m_.end() for m_ in re.finditer(r'생산 ?능력|생산 ?실적|생산 ?금액|가동률|매출 ?실적|가격 ?변동|수주', title)] or [0]); bu = max([m_.end() for m_ in re.finditer(r'매 ?입|구 ?입|구 ?매|조 ?달|원 ?부? ?재 ?료', title)] or [0])
    if not sale and pr > bu and not re.search(r'매 ?입|구 ?입|구 ?매|조 ?달', hd): return None   # 바로 위 제목이 생산능력, 생산실적인 표
    if sale and (not re.search(r'매 ?출|수 ?익|실 ?적|금 ?액', title[-60:] + hd) or NOS.search(re.sub(r'생산 ?\(? ?판매 ?\)? ?개시일|생산 ?개시일|(?:개시일 ?)?생산 ?\(판매\)|수 ?량(?: ?\([^)]*\))? (?=금 ?액|매 ?출 ?액)', '', hd) + re.split(r'(?:^|\s)(?:[가-하]\.|\(?\d{1,2}[.)])\s?', title)[-1][-40:])): return None
    if not sale and (not re.search(r'매 ?입|구 ?입|구 ?매|조 ?달', near + hd) and not (re.search(r'원 ?부? ?재 ?료', near + hd) and re.search(r'금 ?액|비 ?[율중]', hd)) or NO.search(re.sub(r'생산 ?품목|매출 ?유형|특수 ?관계[^|]*', '', hd)) or re.search(r'가격|단가|시세|설비 ?현황|차입|파생', near[-35:])): return None
    # 해가 몇이고 값 칸이 몇인가
    py = max(H, key=lambda c: sum(when(x) is not None for x in c)); Y = [when(x) for x in py if when(x) is not None]
    vh = [i for i, x in enumerate(H[0]) if when(x) is not None or re.search(r'매 ?입 ?금?액|금 ?액|구성비|비 ?[율중]|정산|투입액|재료비$|^매 ?출 ?액?$', x) and not offx.search(x)]; nt = len(H[0]) - 1 - vh[-1] if vh else 0; W = max(len(c) for c, _ in B)   # 머리에서 값 뒤에 오는 칸(비고, 매입처)의 수
    trim = lambda c, k: c[:len(c) - k] + ['' if x in DASH else x for x in c[len(c) - k:]] if k else c
    B = [(trim(c, nt), s) if len(c) == W else (c, s) for c, s in B]; m_ = collections.Counter(sum(isv(x) for x in c) for c, _ in B if len(c) == W and any(val(x) for x in c)).most_common(1)
    if nt and m_:
        for q, (c, s) in enumerate(B):
            k = 0
            while len(c) < W and k < nt and c[-1 - k] in DASH and sum(isv(x) for x in c) - k > m_[0][0]: k += 1
            B[q] = (trim(c, k), s)
    nv = m_[0][0] if m_ else collections.Counter(sum(isv(x) for x in c) for c, _ in B if any(val(x) for x in c)).most_common(1)[0][0] if any(val(x) for c, _ in B for x in c) else 0
    if not nv or nv > 14: return None
    qa = 0
    if len(Y) >= 2:
        if len(set(Y)) != len(Y) or max(Y) < 2025 and max(Y) > 1990: return None
        per, ex = divmod(nv, len(Y))
        if not per or ex > 1: return None
        ca = Y.index(max(Y)) * per
    else: per, ca = nv, 0
    if len(Y) == 1 and 1990 < Y[0] < 2025: return None
    cb = Y.index(max(Y) - 1) * per if len(Y) >= 2 and max(Y) - 1 in Y else None
    if per > 1 and re.search(r'수 ?량', hd):
        q_ = next((c for c in reversed(H) if sum(bool(re.match(r'^수 ?량', x)) for x in c) == max(len(Y), 1)), None)   # '수량 | 금액 | 수량 | 금액'
        if not sale or per != 2 or len(Y) < 2 or not q_ or not all(re.match(r'^수 ?량', a_) and re.match(r'^(?:매 ?출 ?액|금 ?액)', b_) for a_, b_ in zip(q_[-nv::2], q_[1 - nv::2])): return None
        qa = 1
    cp = ca + 1 if per > 1 and len(Y) >= 2 or len(Y) < 2 and nv == 2 else nv - 1 if len(Y) >= 2 and nv == len(Y) + 1 else None
    if qa: ca += 1; cb = cb + 1 if cb is not None else None; cp = None
    if len(Y) < 2 and nv > 2: return None
    R = []; prev = []; tot = []; after = 0; lost = 0; ev = []; may = []
    def runof(c):   # 값이 시작하는 자리. '-' 만 있는 용도 칸은 넘겨요
        run = None; two = None
        for b in range(1 if not isv(c[0]) or c[0] in DASH else 0, len(c) - nv + 1):
            if all(isv(x) for x in c[b:b + nv]) and any(val(x) is not None or PC.match(x) for x in c[b:b + nv]):
                run = b
                if len(c) - b - nv == nt: two = b
        return run if two is None else two
    dashed = lambda c: len(c) > nv + 1 and all(x in DASH for x in c[-nv:]) and not any(isv(x) for x in c[:-nv])
    La = max([runof(c) or 0 for c, _ in B if any(val(x) for x in c)] or [0]); La = max([La] + [len(c) - nv for c, _ in B if dashed(c) and La < len(c) - nv <= max(len(h) for h in H)])
    h0 = H[0]; hl = h0[:next((k for k, x in enumerate(h0) if when(x) is not None or re.search(r'매입 ?금?액|금 ?액|구성비|비 ?[율중]|정산|투입액|재료비$|^매 ?출 ?액?$', x)), len(h0))]; xs = next((i for i, x in enumerate(hl) if SUPH.search(x)), None); hl = hl[:xs] + [hl[xs]] * (La - len(hl) + 1) + hl[xs + 1:] if xs is not None and 0 < La - len(hl) == len(H[1] if len(H) > 1 else []) - 1 else hl; hl = hl[len(hl) - La:] if len(hl) >= La > 0 else [hl[0]] * (La - len(hl)) + hl if hl else [''] * La; ht = h0[len(h0) - nt:] if nt > 0 else []
    fullr = [c[:runof(c)] for c, _ in B if runof(c) == La] + [c[:-nv] for c, _ in B if dashed(c) and runof(c) is None and len(c) - nv == La]; most = lambda f, i: sum(bool(f(x[i])) for x in fullr) * 2 > len(fullr)
    kc = next((i for i in reversed(range(La)) if fullr and most(KIND.match, i)), None); oc = next((i for i in range(La) if fullr and most(ori.match, i)), None)
    OFFC = lambda x: bool(offx.search(x)) and not re.search(r'품 ?목|품 ?명', x)
    off = [i for i in range(La) if OFFC(hl[i]) or SUPH.search(hl[i])]; ic = max([i for i in range(La) if i not in off and i not in (oc, kc)] or [La - 1])
    for c, s in B:
        if re.match(r'^(?:\(?주 ?\d+\)|주\)|※|\*)', c[0]) : break
        run = runof(c)
        if run is None and dashed(c) and len(c) - nv <= La: prev = ([*c[:-nv]] + [''] * La)[:La] if len(c) - nv == La else (prev + [''] * La)[:La - len(c) + nv] + c[:-nv]; continue   # 'A원재료 | 국내 | - | -': 이름만 기억해요
        if run is None:
            lost += any((val(x) or 0) > 99 for x in c); continue
        if any((val(x) or 0) > 99 for x in c[:run] + c[run + nv:]): lost += 1; continue
        lab = c[:run]; v = val(c[run + ca]); v = 0.0 if v is None and c[run + ca] in DASH else v; m = MONEY.match(c[run + ca]); p = float(m[3]) if m and m[3] else None
        if p is None and cp is not None: q = PC.match(c[run + cp]) or re.match(r'^(\d{1,3}(?:\.\d+)?)$', c[run + cp]); p = float(q[1]) if q else None
        if v is None: return None
        t = any(TOT.match(re.sub(r'\(주\d?\)$', '', sq(x))) for x in lab[:3] if x) or bool(sale and lab and re.match(r'^총매출(?:실적|액)?$', sq(lab[0]))); one = len(lab) == 1 and ori.match(lab[0]) if lab else True
        if t: tot.append(v); ev.append(('t', v)); after = len([x for x in lab if x]); continue
        if not lab or not any(lab): tot.append(v); continue
        same = len(lab) == 1 and ori.match(lab[0]) and La > 1 and oc is not None and len(prev) > oc and sq(prev[oc]) == sq(lab[0])   # '기타 | 국내' 바로 아래 또 '국내': 합계 줄
        if after > 1 and len(lab) < after and not all(ori.match(x) for x in lab if x): tot.append(v); continue   # '합계 | 원재료' 아래의 '부재료'
        mb = bool(after and all(ori.match(x) for x in lab if x) or same)   # 합계 아래에 딸린 국내, 수입으로 보이는 줄
        after = after if mb else 0; n = len(lab); prev = (prev + [''] * La)[:La]; k = next((j for j, x in enumerate(lab) if KIND.match(x)), None)
        if n >= La: full = lab
        elif n == 1 and oc is not None and (ori.match(lab[0]) or sale and LAND.match(sq(lab[0]))): full = prev[:oc] + lab + prev[oc + 1:]
        elif k is not None and kc is not None and 0 <= kc - k and kc - k + n <= La: full = prev[:kc - k] + lab + [''] * (La - kc + k - n)
        elif n == 1 or n == 2 and oc == ic + 1 and ori.match(lab[1]): full = prev[:ic] + lab + [''] * (La - ic - n)
        elif La - n > ic and not KIND.match(lab[0]) and not ori.match(lab[0]): full = prev[:ic] + lab + [''] * (La - ic - n)   # 품목 뒤의 칸(용도, 관계)이 윗줄과 합쳐진 줄
        else: full = prev[:La - n] + lab
        full = [prev[i] if x in ('"', '〃', '″', '″') and i < len(prev) else x for i, x in enumerate(full)]; prev = full + [''] * (La - len(full))
        (may if mb else R).append((full, v, p, c[run + nv:], s, lab, val(c[run + cb]) if cb is not None else None)); ev.append(('m' if mb else 'v', v))
    if not R: return None
    def fit(kinds):   # 합계 줄마다 그 앞의 줄들이 더해 맞나. 모든 줄이 어느 합계엔가 들어 있어야 해요
        run = 0; cum = 0; done = 0; k = 0
        for a_, v_ in ev:
            if a_ in kinds: run += v_; cum += v_; k += 1; continue
            if a_ != 't': continue
            tl = max(2, .006 * abs(v_))
            if abs(run - v_) <= tl or abs(cum - v_) <= tl: done = k; run = 0
        return k > 0 and done == k
    full_ok = fit('v')
    if not full_ok and may and fit('vm'): R += may; full_ok = True
    if sale and not full_ok:   # '단순합' 아래의 내부거래를 더하기로 적은 표: 빼면 맞을 때만
        E0 = ev[:]; ix = [q for q, (r_, e_) in enumerate(zip([None] * len(ev), ev)) if e_[0] == 'v']; m_ = [k for k, r_ in enumerate(R) if ADJ.search(' '.join(r_[0])) and r_[1] > 0]
        for k in m_: ev[ix[k]] = ('v', -R[k][1]); R[k] = (R[k][0], -R[k][1], *R[k][2:])
        full_ok = bool(m_) and fit('v')
        if not full_ok:   # 전체 합계까지는 맞는데 그 아래에 다른 줄(연결제거, 중단영업 포함)이 더 있는 표: 전체 합계까지만
            ev[:] = E0; b_ = max((v_ for t_, v_ in E0 if t_ == 't'), default=0)
            for q in [q for q, (t_, v_) in enumerate(E0) if t_ == 't' and v_ > .7 * b_]:
                n1 = sum(t_ == 'v' for t_, _ in E0[:q]); ev[:] = E0[:q + 1]
                if n1 > 1 and not any(t_ == 'v' and v_ > .02 * b_ and k_ > q + 3 for k_, (t_, v_) in enumerate(E0)) and fit('v'): R = [(r_[0], abs(r_[1]) * (1 if E0[ix[k]][1] > 0 else -1), *r_[2:]) for k, r_ in enumerate(R[:n1])]; full_ok = True; tot = [v_ for t_, v_ in ev if t_ == 't']; break
        if not full_ok: return None
    S = sum(r[1] for r in R); P = [r[2] for r in R if r[2] is not None]; g = max(tot, default=0)
    full_ok = full_ok and g <= 1.05 * (S if not sale else sum(r[1] for r in R if r[1] > 0)) + 2   # 전체 합계가 더 크면 놓친 줄이 있는 것
    ok = full_ok or bool(g) and abs(S - g) <= max(2, .006 * g) or not lost and len(P) == len([r for r in R if r[1]]) and 98 < sum(P) < 102
    if not ok:
        if lost: return None
        if g and not (len(P) >= 2 and all(abs(r[1] / g * 100 - r[2]) <= .6 for r in R if r[2] is not None and r[1] > 0)): return None
        if not g and len({len(r[5]) for r in R}) > 2: return None
    if S * MON[unit] < 5e7 or any(re.search(r'외화|\$', x) for f_, *_ in R for x in f_): return None
    q = [r[1] / r[2] for r in R if r[2] and r[1] > 0]; odd = not sale and len(q) > 2 and sorted(q)[-1] > 20 * sorted(q)[0]   # 줄마다 단위가 섞인 표: 비중만 써요
    if not sale and not ok and not re.search(r'품 ?목|원 ?부? ?재 ?료|매 ?입', hd): return None
    keep = [i for i in range(La) if not OFFC(hl[i] if i < len(hl) else '') and not SUPH.search(hl[i] if i < len(hl) else '')]; si = next((i for i in range(La) if SUPH.search(hl[i] if i < len(hl) else '') and '관계' not in hl[i]), None); O = []
    for full, v, p, tail, s, lab, a1 in R:
        if v == 0 and not p or not sale and (v < 0 or ADJ.search(' '.join(full))): continue
        A = [full[i] for i in keep if i < len(full) and full[i] and full[i] not in DASH]; o = next((ori.match(x)[1] for x in reversed(A) if ori.match(x)), ''); o = o or (full[oc] if sale and oc is not None and oc < len(full) and LAND.match(sq(full[oc])) else ''); A = [x for x in A if not ori.match(x) and not (sale and (o and x == o or re.match(r'^(?:19|20)\d\d ?[년.\-/]', x)))]; kind = next((sq(x) for x in A if KIND.match(x)), ''); Z = [x for x in A if not KIND.match(x)]
        su = full[si] if si is not None and si < len(full) else next((tail[i] for i, x in enumerate(ht) if i < len(tail) and SUPH.search(x) and '관계' not in x), ''); su, o = ('', o or sq(su)) if ori.match(su or '') else (su, o); u = next((full[i] for i in range(La) if i < len(full) and re.search(r'용 ?도', hl[i] if i < len(hl) else '')), '')
        i = Z[-1] if Z else kind or (u if u not in DASH else '') or ('매입' if not sale else '매출'); i = re.sub(r'\s*(?:외|등)$', '', su) + '에서 산 것' if i == '매입' and su and su not in DASH and len(su) < 40 else i; g_ = ', '.join(dict.fromkeys(x for x in Z[:-1] if x != i))
        if not sale and not su and SUPH.search(near[-40:]) and '품' not in hd and '원재료명' not in hd and (not g_ and not o or re.search(r'^[A-Z] ?(?:사|社|업체)$|㈜|\(주\)|주식회사|(?i:\bCo\b|Ltd|Inc\b|Corp)', i)) and not re.fullmatch(r'기 ?타.*|.*(?:재료|외주.*|상품|매입|부품|비용|가공비)', i): su = i; i = i + '에서 산 것'   # '주요 매입처' 표
        if LAND.match(sq(i)): i = i + ('에서 산 것' if not sale else ' 매출')
        if re.search(r'㈜|\(주\)|주식회사', i) and not su and names(i): su = i; i = re.sub(r'\s*외$', '', i) + '에서 산 것'
        if not sale and re.search(r'노무비|직원 ?급여|인건비|제조경비|재공품|매출원가|생산 ?실적', i + g_ + kind): continue
        if len(i) > 90 or len(i) > 25 and re.search(r'하여 |되어 |되며', i) or re.search(r'습니다|^\d[\d,.]*$|시간|노무비|인건비|감가상각|토지|건물' if not sale else r'습니다|^\d[\d,.]*$', i): return None
        O.append({'i': i, 'k': kind if kind != i else '', 'g': g_[:60], 'u': '' if u == i or u in DASH else u, 'o': sq(o) if o and i != o else '', 'a': None if odd else v, 'p': p if p and p <= 100 else None, 's': names(su) if su and su not in DASH and '관계' not in su else [], 'un': unit, 'l': s[0], 'src': s, 'ok': int(ok), 'S': S, 'a1': a1})
    if any(z['i'].endswith('에서 산 것') and LAND.match(sq(z['i'][:-6])) for z in O):
        for z in O:
            if z['i'] == '매입' and z['o']: z['i'], z['o'] = z['o'] + '에서 산 것', ''
    C = collections.Counter((z['g'], z['i'], z['k'], z['o'], z['u'], tuple(z['s'])) for z in O)
    return O if O and (sale or max(C.values()) == 1) and len(O) <= 60 else None
def sales(text, V):
    """매출 표를 같은 법으로. 줄을 더해 합계와 맞는 표만"""
    out = []
    for L, a, e, u, t in blocks(text):
        try: r = table(L, a, e, u, t, V, lambda x: [], 1)
        except (IndexError, ValueError, TypeError): r = None
        if r and r[0]['ok']:
            d_ = len({(z['g'], z['i'], z['k'], z['o'], z['u']) for z in r}) < len(r)
            for z in r: z['dup'] = d_; z['ent'] = ENT[0]; z['q'] = ' // '.join(L[j] for j in z['src'])
            out.append(r)
    return out
def read(text, V, names):
    """→ [표마다 줄들], 줄들의 원문"""
    out = []; L = None
    for L, a, e, u, t in blocks(text):
        try: r = table(L, a, e, u, t, V, names)
        except (IndexError, ValueError, TypeError): r = None
        if r:
            for z in r: z['q'] = ' // '.join(L[j] for j in z.pop('src')); z['tb'] = 80000 + a; z['ent'] = ENT[0]
            out.append(r)
    return out, L
