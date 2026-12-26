"""사업보고서 매입 표를 한 번 더 읽어요 (AI 없음). probuy.py 가 아무것도 못 읽은 회사에만 써요: 머리 칸 안에서 줄이 바뀐 표, 해마다 '매입액 | 비율'이 있는 표, 칸이 합쳐진 줄이 많은 표
값이 있는 칸의 자리를 온전한 줄에서 먼저 정하고, 짧은 줄은 그 자리에 맞춰 이름 칸을 윗줄에서 채워요. 합계 줄이 있으면 더해서 맞을 때만 써요"""
import collections, re
import prochk
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
YH = re.compile(r'(20\d\d)|제? ?(\d{1,3}) ?\(? ?[당전]* ?\)? ?기|(당 ?기)|(전전 ?기)|(전 ?기)')
GAP = re.compile(r'((?:제? ?\d+ ?\(?[당전]*\)? ?기|20\d\d ?(?:년도?|연도|사업연도|FY)?)[^\n|]{0,8})\n(?!\([^|\n]+\)(?: *\| *\([^|\n]+\))+ *(?:\n|$))(\( ?[^|\n]{2,22}\)(?= *(?:\||\n|$)))')
BUY = re.compile(r'매 ?입|구 ?입|구 ?매|조 ?달|사 ?용|투 ?입|원 ?재 ?료|원 ?부 ?자? ?재|외주'); PRICE = re.compile(r'가격 ?(?:변동|추이|동향|현황)|단가|시세|변동 ?추이|환율'); BADT = re.compile(r'생산 ?(?:능력|실적|설비|량)|가동|설비|판매 ?(?:실적|현황)|매출|수주|재고|투자|자산|장부|토지|시설|임차|연구|파생|금융|예금|차입|여신|인원|면적|수량|편성|보험|가입|준비금|거래 ?조건')
UNW = re.compile(r'단 ?위[^|\n]{0,12}?(백만 ?원|천 ?원|억 ?원|만 ?원|원)(?! ?/)'); MON = {'백만원': 1e6, '천원': 1e3, '억원': 1e8, '만원': 1e4, '원': 1.0}
SUM = re.compile(r'^(?:합 ?계|총 ?계|총 ?합 ?계|계|총 ?매입 ?액?|매입 ?합계|원재료 ?(?:매입액 ?)?합 ?계|전체 ?합계|누계)(?: ?\(.*\))?$'); SUB = re.compile(r'소 ?계|.*(?<!설)(?:합 ?계|총 ?계)$|^부문 ?계$|^계$')
ORI = re.compile(r'^(?:국 ?내(?:산)?|수 ?입|해 ?외|내 ?수|외 ?자|내 ?자|국 ?산|외 ?산|수출|국내/수입|국내외)(?: ?\(.*\))?$'); KIND = re.compile(r'^(?:원 ?재 ?료(?:비)?|부 ?재 ?료(?:비)?|부 ?자 ?재|원 ?부 ?재 ?료|원 ?자 ?재|원 ?부 ?자 ?재|상 ?품|제 ?품|반 ?제 ?품|저 ?장 ?품|외주 ?(?:가공)? ?(?:비)?|매입 ?상품|원재료 ?등)$')
ETC = re.compile(r'^기 ?타(?: ?\(.*\))?$'); AREA = re.compile(r'^(?:한 ?국|대한민국|중 ?국|미 ?국|일 ?본|유 ?럽|아시아|북 ?미|남 ?미|미 ?주|베트남|인 ?도|멕시코|브라질|기타 ?(?:지역|국가)|본사|해외 ?법인|국내 ?법인)$')
def num(c):
    c = c.strip(); m = re.match(r'^\(?\s*[△▲-]?\s*(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(?:원|백만원|천원)?\s*\)?(?:\s*\([^()]*\))?$', c)
    if not m or '%' in c.split('(')[0]: return None
    v = float((m[1] + (m[2] or '')).replace(',', '')); return -v if re.match(r'^[(△▲-]', c) and not re.match(r'^\(\d+(?:\.\d+)?%', c) else v
def pct(c):
    m = re.match(r'^\(?\s*(\d{1,3}(?:\.\d*)?)\s*%\s*\)?$', c.strip()) or re.search(r'\d\s*\(\s*(\d{1,3}(?:\.\d+)?)\s*%\s*\)\s*$', c); return float(m[1]) if m else None
VAL = lambda c: num(c) is not None or pct(c) is not None or c.strip() in ('-', '－', '–', '')
def when(h):
    m = re.match(r"\s*['’‘`](\d\d) ?년", h)
    if m: return 2000 + int(m[1])
    m = YH.search(h)
    if not m: return None
    return int(m[1]) if m[1] else int(m[2]) + 0 if m[2] else 3000 if m[3] else 1 if m[4] else 2
def widen(H, W, lab, tail):
    """머리 줄들을 값 칸 W개의 이름으로"""
    T = [''] * W
    for h in H:
        h = h[:-1] if len(h) == 2 and h[1] == '' else h
        if len(h) == lab + W + tail: q = h[lab:lab + W]
        elif len(h) == W and h is not H[0]: q = h
        elif W % max(1, len(h)) == 0 and not any(when(x) is None and not re.search(r'액|율|비중|%|금액|수량|단가', x) for x in h): q = [h[k // (W // len(h))] for k in range(W)]
        else:   # 합쳐진 칸: 해 이름이 이어진 자리만
            Y = [i for i, x in enumerate(h) if when(x) is not None or re.search(r'매 ?입 ?(?:금)?액|금 ?액', x)]
            if not Y or Y != list(range(Y[0], Y[0] + len(Y))) or W % len(Y): continue
            q = [h[Y[k // (W // len(Y))]] for k in range(W)]
        T = [n_(a + ' ' + b) for a, b in zip(T, q)]
    return T
def mend(L):
    """표 가운데 끼어든 '|' 없는 짧은 줄: 머리에서는 해 이름 한 칸, 줄에서는 칸 안에서 바뀐 줄이라 다음 줄 앞에 붙여요"""
    O = []; i = 0; data = False
    while i < len(L):
        l = L[i]; t = l.strip()
        if l.startswith('(') and '|' in l and len(O) > 1 and '|' in O[-1] and not re.search(r'\d', O[-1]):   # '코스관리 / (농약,비료) | 국내': 칸 안에서 바뀐 줄
            k = len(O) - 1
            while k > 0 and '|' in O[k - 1]: k -= 1
            if k < len(O) - 1 and O[-1].count('|') + l.count('|') == O[k].count('|') and re.search(r'\| *\d', l): O[-1] += ' ' + l; data = True; i += 1; continue
        if '|' in l: data |= bool(re.search(r'\d,\d{3}|\| *\d+(?:\.\d+)? *%', l)); O.append(l); i += 1; continue
        if O and '|' in O[-1] and i + 1 < len(L) and '|' in L[i + 1] and 0 < len(t) <= 40 and not re.search(r'단 ?위|기준|습니다|현황|추이', t) and not re.match(r'^\W*(?:\(?\d+\)|[가-하]\.|\d+\.|주\)|※|<|\[|■|○)', t):
            n = lambda x: x.count('|') + 1
            if not data and re.fullmatch(r'\([^()]*\)', t) and when(t) is None: i += 1; continue   # 머리 칸 둘째 줄 '(비율%)'
            k = len(O) - 1
            while k > 0 and '|' in O[k - 1]: k -= 1
            e = i
            while e < len(L) and e < i + 4 and '|' not in L[e] and 0 < len(L[e].strip()) <= 40: e += 1
            if k < len(O) - 1 and e < len(L) and '|' in L[e] and not re.search(r'\d,\d{3}', O[-1]) and re.search(r'\| *\d{1,3}(?:,\d{3})* *(?:\||$)', L[e]) and n(O[-1]) + n(L[e]) - 1 in (n(O[k]), n(O[k + 1])): O[-1] += ', ' + ', '.join(x.strip() for x in L[i:e + 1]); data = True; i = e + 1; continue   # 품목 한 칸이 여러 줄
            if data or when(t) is None and not re.search(r'연간|금액', t): L[i + 1] = t + L[i + 1].lstrip() if len(t) <= 20 else L[i + 1]
            else: O.append(t + ' |')   # 머리의 한 칸짜리 해 이름
            i += 1; continue
        data = False; O.append(l); i += 1
    return O
def read(text, good=None):
    """→ [{'i','k','g','u','o','a','p','s','un','l','ok'}, …]  금액은 원문 단위 그대로"""
    L = mend(prochk.join(GAP.sub(r'\1 \2', GAP.sub(r'\1 \2', text)))); i = 0; pre = []; unit = ''; best = []; last = ''
    while i < len(L):
        if '|' not in L[i]:
            t = L[i].strip(); m = UNW.search(t); unit = m[1].replace(' ', '') if m else unit if len(t) < 6 or unit and re.search(r'기준', t) else ''
            if t: pre = (pre + [t])[-4:]; last = t if not re.match(r'^[(\[]?\s*(?:단 ?위|기준)', t) else last
            i += 1; continue
        a = i
        while i < len(L) and '|' in L[i]: i += 1
        T = [[n_(x) for x in l.split('|')] for l in L[a:i]]; b = a
        while T and any(re.search(r'단 ?위|기준일', x) for x in T[0]) and not re.search(r'품 ?목|매입 ?유형', ' '.join(T[0])) and not any(num(x) and num(x) > 999 for x in T[0]):
            m = UNW.search(' '.join(T[0])); unit = m[1].replace(' ', '') if m else unit; T = T[1:]; b += 1
        title = ' '.join(pre)[-220:]; z = table(T, title, last[-80:], unit, b, good) if T else None; pre = []
        if z: best.append(z)
    if not best: return [], L
    best.sort(key=lambda z: (z[1], sum(bool(r['s']) for r in z[0]), len(z[0])), reverse=True); return best[0][0], L
def table(T, title, last, unit, at, good=None):
    H = []; q = 0
    while q < len(T) and q < 4 and not any(num(x) is not None and num(x) > 0 and not re.fullmatch(r'20\d\d', x) or pct(x) is not None for x in T[q]) and (q == 0 or sum(x in ('-', '－', '–') for x in T[q]) < 2): H.append(T[q]); q += 1
    D = T[q:]; hd = ' '.join(' '.join(h) for h in H)
    if not H or not D or len(H) > 3: return None
    near = last + ' ' + hd
    if not re.search(r'매 ?입|구 ?입|구 ?매|조 ?달|원 ?재 ?료|원 ?부 ?자? ?재', near) or PRICE.search(last) and not re.search(r'매 ?입 ?(?:금 ?)?액|매입 ?현황', near) or PRICE.search(hd) and not re.search(r'매 ?입 ?(?:금 ?)?액|금 ?액', hd) or BADT.search(hd if not re.search(r'매 ?입 ?(?:금 ?)?액', hd) else re.sub(r'매출|판매', '', hd)) or BADT.search(re.sub(r'원 ?재 ?료 ?및 ?생산 ?설비', '', last[-40:])) and not re.search(r'매 ?입', last[-40:]): return None
    m = re.search(r'(백만 ?원|천 ?원|억 ?원)', hd); unit = unit or (m[1].replace(' ', '') if m else '')
    if unit not in MON or re.search(r'원 ?/ ?(?!부)|/ ?(?:kg|톤|EA|ton|개|장|m)|USD|\$', hd, re.I): return None
    W = max(len(r) for r in D); full = [r for r in D if len(r) == W and any(num(x) is not None and num(x) for x in r)]
    if not full: return None
    if len(H) == 2 and len(H[0]) < W and len(H[0]) + len(H[1]) - 1 == W and re.match(r'(?:원|부)? ?재 ?료 ?명?$|품 ?목 ?명?$|부 ?문$|유 ?형$', H[1][0]) and any(when(x) for x in H[1]) and not any(when(x) for x in H[0]): H = [H[0][:-1] + [n_(H[0][-1] + H[1][0])] + H[1][1:]]   # 머리 칸 하나가 두 줄
    r0 = max(full, key=lambda r: sum(VAL(x) for x in r)); e = W
    while e > 0 and not (num(r0[e - 1]) is not None or pct(r0[e - 1]) is not None or r0[e - 1] in ('-', '－') and any(num(x) is not None for x in r0[max(0, e - 3):e - 1])): e -= 1
    k0 = 0; TX = re.compile(r'비 ?고|(?:매 ?입|구 ?입|구 ?매|조 ?달|공 ?급|거 ?래) ?(?:처|선|업 ?체|사)|특수|관계|여부|용 ?도')
    while k0 < len(H[0]) - 1 and TX.search(H[0][-1 - k0]): k0 += 1
    if k0 and not any((num(x) or 0) > 99 or pct(x) is not None for x in r0[W - k0:]): e = min(e, W - k0)
    s = e
    while s > 0 and VAL(r0[s - 1]) and r0[s - 1] != '': s -= 1
    sm = next((k for k, x in enumerate(H[0]) if when(x) is not None or re.search(r'매 ?입 ?(?:금 ?)?액|금 ?액|비 ?율', x)), 0)   # 머리에서 값이 시작하는 자리. 이름 칸의 '-' 를 값으로 세지 않게
    s = max(s, sm) if sm < e else s; N = e - s; tail = W - e
    if N < 1 or s < 1: return None
    hv = widen(H, N, s, tail); full_h = next((h for h in H if len(h) == W), None); h0 = H[0]
    hp = [re.sub(r'\( ?비 ?율? ?%? ?\)|\( ?% ?\)', '', x) for x in hv]
    P = [k for k in range(N) if re.search(r'비 ?[율중]|%|구성', hp[k]) and not any(num(r[s + k]) is not None and pct(r[s + k]) is not None for r in full) or all(pct(r[s + k]) is not None or r[s + k] in ('-', '') for r in full) and any(pct(r[s + k]) is not None and num(r[s + k]) is None for r in full)]; A = [k for k in range(N) if k not in P and not re.search(r'수량|사용량|단가|물량|중량|증감|증가|비 ?고', hv[k])]
    if not A: return None
    w = [when(hv[k]) for k in A]
    if any(w):
        if max(x or 0 for x in w) < 2025 and any(x and 1990 < x for x in w): return None
        A = [k for k, x in zip(A, w) if x == max(y or 0 for y in w)]
    if len(A) != 1: return None
    c = A[0]; p = next((k for k in P if when(hv[k]) == when(hv[c]) and k > c), None) if P else None
    if len(D) < 1: return None
    hb = h0 if len(h0) > s else next((h for h in H if len(h) > s and not any(when(x) for x in h[:s])), h0)
    th = hb[:s] if hb is not h0 and not full_h else (full_h or h0)[:sm] if sm else (full_h or h0)[:s]; lab_h = ([''] * (s - len(th)) + th)[-s:] if th else []; sup_c = None; use_c = next((k for k, x in enumerate(lab_h) if re.search(r'용 ?도', x)), None)
    allh = full_h or (h0 if len(h0) >= s else []); tl = (full_h[e:] if full_h else h0[-tail:] if tail else [])
    SUPH = re.compile(r'(?:매 ?입|구 ?입|구 ?매|조 ?달|공 ?급) ?(?:처|선|업 ?체|사)|^(?:주요 ?)?거래 ?처'); NOSH = re.compile(r'관계|여부|특수')
    sl = next((k for k, x in enumerate(lab_h) if SUPH.search(x) and not NOSH.search(x)), None); st = next((k for k, x in enumerate(tl) if SUPH.search(x) and not NOSH.search(x)), None)
    if hb is not h0 and tail and not full_h and SUPH.search(h0[-1]) and st is None: st = tail - 1
    if sl is not None and tail and not full_h and SUPH.search(h0[-1]): sl, st = None, tail - 1   # 머리 첫 줄 맨 끝이 매입처
    noise = {k for k, x in enumerate(lab_h) if NOSH.search(x) or re.search(r'비 ?고|단위|번호|No', x)}
    if st is None and sl is None and good and tail:   # '비고' 칸에 매입처를 적은 표
        for k, x in enumerate(tl):
            V = [r[e + k] for r in full if r[e + k] not in ('', '-', '－')]
            if re.search(r'비 ?고', x) and V and sum(bool(good(v, 1) or re.search(r'(?:외|등|㈜|\(주\)|Inc|Ltd|GmbH|S\.A)\W*$', v) and good(v)) for v in V) >= .6 * len(V): st = k
    oc = s > 1 and sum(bool(ORI.match(r[s - 1])) for r in full) > .6 * len(full)
    kc = next((k for k in range(s) if sum(bool(KIND.match(r[k])) for r in full) > .6 * len(full)), None); co = [k for k in range(s) if sum(bool(ORI.match(r[k])) for r in full) > .6 * len(full)]; co = co[0] if len(co) == 1 else None
    SH = [r for r in D if len(r) < N + s and not any(SUM.match(x) or SUB.match(x) for x in r if x)]
    one = sl is not None and sl == s - 1 and s > 2 and len(full) == 1 and len(SH) > 1 and all(len(r) == N + 1 and not re.fullmatch(r'[A-Z]\d?\d?|[A-Z] ?사.*', r[0]) and not (good and good(r[0], 1)) for r in SH)   # 매입처 칸 하나로 묶고 품목만 바뀌는 표
    snap = None; R = []; prev = [''] * s; tot = None; subs = []; ptl = [''] * tail
    for j, r in enumerate(D):
        if len(r) > W: return None
        if re.match(r'^(?:\(?주 ?\d+\)|주\)|※|\*)', r[0]): break
        if SUM.match(r[0]) and len(r) < N + 1 + tail and any(num(x) for x in r[1:]): tot = max(tot or 0, next(num(x) for x in r[1:] if num(x))); continue
        F = [x for x in range(0 if s == 0 else 1, len(r) - N + 1) if all(VAL(y) and y != '' for y in r[x:x + N]) and x <= s and len(r) - x - N <= tail]
        f = next((x for want in (tail, 0) for x in F if len(r) - x - N == want and any(num(y) or pct(y) for y in r[x:x + N])), F[0] if F else None)
        if f is None:
            if any(when(x) for x in r) and not any((num(x) or 0) > 999 for x in r): break   # 다음 표의 머리
            if any((num(x) or 0) > 99 for x in r): return None   # 칸을 못 맞춘 줄이 있으면 표를 안 써요
            continue
        vals = r[f:f + N]
        L_ = r[:f]; tls = r[f + N:]
        if len(L_) > s or len(tls) > tail: return None
        if tails := (tls + ptl[len(tls):] if tls else ptl): ptl = tails if any(tls) else ptl
        txt = next((x for x in L_ if x), '')
        v = num(vals[c]); pp = (pct(vals[p]) if pct(vals[p]) is not None else num(vals[p])) if p is not None else pct(vals[c])
        if L_ and SUM.match(txt) and len([x for x in L_ if x]) == 1:
            if v and R and abs(sum(z['v'] or 0 for z in R) - v) < .005 * v: snap = list(R), v
            if any(SUM.match(next((x for x in q_ if x), '')) and max([num(x) or 0 for x in q_[1:]] or [0]) > (v or 0) * 1.0005 for q_ in D[j + 1:]): continue   # 묶음마다 '합계', 맨 끝에 총합계
            if tot is None or (v or 0) > tot: tot = v
            if len([1 for q_ in D[j + 1:] if any(num(x) for x in q_)]) > 0 and v and R and abs(sum(z['v'] or 0 for z in R) - v) < .005 * v: break
            continue
        if any(SUB.match(x) for x in L_ if x): 
            prev = prev[:s - len(L_)] + L_; continue
        if oc and L_ and len(L_) < s and not ORI.match(L_[-1]): L_ = L_ + [prev[-1]]   # 국내 칸이 윗줄과 합쳐진 줄
        ic = max([k for k in range(s) if k not in noise and k not in (sl, use_c) and not (oc and k == s - 1)] or [s - 1])
        if len(L_) < s and len(L_) == 1 and ic < s - 1 and (ETC.match(L_[0]) or KIND.match(L_[0])): lab = prev[:ic] + L_ + [''] * (s - 1 - ic)
        elif one and len(L_) == 1: lab = prev[:sl - 1] + L_ + ['']
        elif len(L_) < s and co is not None and co < s - 1 and (j_ := next((k for k, x in enumerate(L_) if ORI.match(x)), None)) is not None and 0 < j_ <= co and co - j_ + len(L_) < s: lab = prev[:co - j_] + L_ + [''] * (s - co + j_ - len(L_))
        elif len(L_) < s and kc is not None and KIND.match(L_[0]) and kc + len(L_) < s: lab = prev[:kc] + L_ + [''] * (s - kc - len(L_))   # 쓰임 칸이 빠진 줄
        else: lab = prev[:s - len(L_)] + L_ if len(L_) < s else [x if x else prev[q] if q < s - 1 else '' for q, x in enumerate(L_)]; lab = [prev[q] if x in ('"', '〃', '″', "''") and prev[q] else x for q, x in enumerate(lab)]; prev = lab
        if any(SUB.match(x) or re.fullmatch(r'총? ?합 ?계.*|소 ?계', x) for x in lab if x): continue
        R.append({'lab': lab, 'v': v, 'p': pp, 'tl': tails, 'l': at + q + j, 'sh': len(L_) < s})
    if tot and snap and abs(sum(z['v'] or 0 for z in R) - tot) > .006 * abs(tot): R, tot = snap   # 회사가 총합계를 잘못 더한 표
    yr = lambda z: max([when(x) or 0 for x in z['lab'] if re.match(r'^\(?(?:제? ?\d{1,3} ?\(?[당전]*\)? ?기|20\d\d ?(?:년|연도))', x)] or [0]); ys = {yr(z) for z in R}
    if len(ys) > 1 and 0 not in ys:   # 해마다 줄을 따로 적은 표: 마지막 해만
        R = [z for z in R if yr(z) == max(ys)]; tot = None
        for z in R: z['lab'] = ['' if re.match(r'^\(?(?:제? ?\d{1,3} ?\(?[당전]*\)? ?기|20\d\d ?(?:년|연도))', x) else x for x in z['lab']]
    R = [z for z in R if z['v'] or z['p']]
    if not R or len(R) > 60 or any(re.search(r'\d,\d{3}', x) for z in R for x in z['lab']) or any('충당금' in ' '.join(r) for r in D): return None
    if unit == '원' and max(abs(z['v'] or 0) for z in R) < 5e7 or any(re.search(r'부채|자본|현금|이익|매출액|차입금|영업비용', ' '.join(z['lab'])) for z in R): return None   # 1kg 값이나 재무 숫자
    if any((z['p'] or 0) > 100 for z in R) or not tot and all(z['p'] for z in R) and not 96 < sum(z['p'] for z in R) < 104:
        for z in R: z['p'] = None
    S = sum(z['v'] or 0 for z in R); ok = 0
    if S * MON[unit] < 5e7: return None   # 다 더해 5천만 원도 안 되면 1개 값 표
    for z in R if sum(q['p'] or 0 for q in R) < 102 else []:
        if z['v'] and z['p'] and S and z['v'] / S * 100 < z['p'] / 20: z['v'] = None   # '8.240(14.37%)' 처럼 쉼표를 점으로 적은 줄
    if tot:
        by = [z for z in R if z['p'] and z['v']]
        if abs(S - tot) > .006 * abs(tot) and not (len(by) >= max(2, .7 * len(R)) and S < tot and all(abs(z['v'] / tot * 100 - z['p']) <= .11 for z in by)): return None   # 합계와 달라도 줄마다 비중이 합계와 맞으면 (연결 조정이 낀 표) 써요
        ok = 1
    elif p is not None and all(z['p'] is not None for z in R) and 98 < sum(z['p'] for z in R) < 102: ok = 1
    if len({tuple(z['lab']) for z in R}) < len(R) and sl is None: return None
    out = []
    for z in R:
        lab = [(k, x) for k, x in enumerate(z['lab']) if x and x not in ('-', '－') and k not in noise and k not in (sl, use_c)]; o = next((x for k, x in reversed(lab) if ORI.match(x)), ''); lab = [(k, x) for k, x in lab if not ORI.match(x)]; kind = next((re.sub(r'(?<=[가-힣]) (?=[가-힣])', '', x) for k, x in lab if KIND.match(x)), ''); rest = [x for k, x in lab if not KIND.match(x)]
        o = o or next((x for x in reversed(z['lab']) if ORI.match(x)), '')
        if z['sh'] and lab and KIND.match(lab[-1][1]) and not re.fullmatch(r'반? ?제 ?품', lab[-1][1]) and len(lab) > 1: i0 = lab[-1][1]; kind = ''; rest = [x for x in rest if x != i0] + [i0]   # '외주가공비 | 8,902': 윗줄 이름이 아니라 이 줄 이름
        i = rest[-1] if rest else kind or (o and '매입 ' + o)
        su = z['lab'][sl] if sl is not None else z['tl'][st] if st is not None and st < len(z['tl']) else ''; su = '' if su in ('-', '－') else su
        if ORI.match(su): o, su = o or su, ''
        if su and re.fullmatch(r'[A-Z]\d?|[A-Z] ?(?:사|社)(?: ?외)?', su): i = f'{i} ({su})'   # 매입처를 A1, A사로 가린 줄
        if re.fullmatch(r'외상|현금|직접 ?매입|국내외', i) and len(rest) > 1: i = rest[-2]; rest = rest[:-1]
        if re.fullmatch(r'(?:총 ?)?매입 ?(?:금 ?)?액', i): i = '전체 매입'
        if re.fullmatch(r'[A-Z] ?사(?: ?[등외])?', i) and len(rest) > 1: i = f'{rest[-2]} ({i})'; rest = rest[:-2] + [i]
        if not i or AREA.match(i) or len(i) > 80 or re.search(r'습니다|단가|환율|^\d+$|시간|가동', i): return None
        g = ', '.join(dict.fromkeys(x for x in rest[:-1] if x != i))
        w = good(su) if good and su else []
        if good and not w and not su and len(rest) and good(i, 1): w = good(i, 1); i = i + '에서 산 것'   # 매입처마다 한 줄인 표
        out.append({'i': i, 'k': kind if kind != i else '', 'g': g[:60], 'u': z['lab'][use_c] if use_c is not None else '', 'o': re.sub(r'\s', '', o) if o and rest + [kind] != [''] and i != '매입 ' + o else '', 'a': z['v'], 'p': z['p'] if z['p'] and z['p'] <= 100 else None, 's': w, 'un': unit, 'l': z['l'], 'ok': ok, 'raw': su})
    if any(x['a'] and x['a'] < 0 for x in out) and (not ok or -sum(min(0, x['a'] or 0) for x in out) > .2 * S): return None
    out = [x for x in out if not (x['a'] and x['a'] < 0)]; ky = lambda x: (x['i'], x['g'], x['o'], x['k'], tuple(x['s']), x['raw']); C = collections.Counter(map(ky, out)); U = collections.defaultdict(set)
    for x in out: U[ky(x)].add(x['u'])
    for x in [x for x in out if C[ky(x)] > 1 and len(U[ky(x)]) == C[ky(x)] and x['u'] not in ('', '-')]: x['i'] = f"{x['i']} ({x['u']})"[:80]   # 이름이 같고 쓰임만 다른 줄
    return out, ok
