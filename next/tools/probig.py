"""3분기보고서 주석의 큰 고객 표를 한 번 더 읽어요 (AI 없음). prochsay.py 의 읽는 법이 놓친 꼴: 옆으로 누운 표, 비율이 0.51인 표, 전망한 칸 이름, 이름 없이 한 줄만 있는 표
머리 줄을 오른쪽 끝에 맞춰 칸마다 펴서 올해, 누적, 금액인 칸을 고르고, 그 금액이 회사 매출의 10% 안팎일 때만 써요"""
import re
n_ = lambda s: re.sub(r'\s+', ' ', s).strip(); U = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1.0}
C10 = re.compile(r'(?<!\d)10 ?(?:%|퍼센트) ?(?:를|을)? ?(?:이상|초과|상회|넘)|100분의 ?10'); CU = re.compile(r'고 ?객|거래 ?처|매출 ?처|거래 ?상대방|주요 ?매출|(?:수익|매출)[^.|]{0,12}금액 ?정보|차지하는 ?(?:곳|업체|회사|기업)|단일 ?(?:외부|회사|기업)')
OUT = re.compile(r'종속 ?(?:회사|기업)[^.]{0,20}자산|의결권|신용 ?위험|매출 ?채권|수취 ?채권|시행 ?세칙|보통주|주주|지분율|원재료|매입액|개정|발행|부채총액|자산총[계액]')
def unit(l): m = re.search(r'단위\s*[:：;]?\s*(백만원|천원|만원|억원|원)', l.replace(' ', '')); return U[m[1]] if m else None
def val(c):
    """칸 → ('n', 값) ('p', 비중) ('-', 0) None"""
    c = c.replace(' ', '')
    if re.fullmatch(r'\(\*\d*\)', c): return '-', 0.0
    c = re.sub(r'\((?:\*|주|※)\d*\)$', '', c)
    if c in ('-', '－', '–', '―', '0') or re.fullmatch(r'\((?:\*|주)*\d*\)', c) and c != '()': return '-', 0.0
    if re.fullmatch(r'\([\d,]+\)', c): return '-', 0.0
    m = re.fullmatch(r'(\d{1,3}(?:\.\d*)?)%', c)
    if m: return 'p', float(m[1])
    m = re.fullmatch(r'(\d[\d,]*(?:\.\d+)?)(?:원|천원|백만원|억원|개사?|곳)?', c); return ('n', float(m[1].replace(',', ''))) if m else None
ROWT = re.compile(r'^(?:합 ?계|소 ?계|계|총 ?계|총 ?매출액?|매출액|기 ?타.*|그 ?외.*|연결.*매출.*|회사.*매출액|.*합 ?계|.*매출액? ?대비 ?비율|기업전체 수익에 대한 비율)$'); LAB = re.compile(r'^(?:구 ?분|(?:주요 ?)?(?:고 ?객|거래 ?처|매출 ?처)(?: ?(?:사|명|구분|정보))?|지 ?역|회 ?사 ?명?|품 ?목|부 ?문|(?:사업|보고|영업|매출) ?(?:부문|구분|유형)|성 ?명|내 ?역|)$')
AREA = re.compile(r'^(?:국 ?내|해 ?외|내 ?수|수 ?출|대한민국|한국|중국|미국|일본|유럽|아시아|북미|남미|미주|베트남|인도|대만|독일|기타 ?국가|기타 ?지역|제 ?품|상 ?품|용 ?역|제품 ?매출|상품 ?매출|용역 ?매출|임대.{0,4}|한 ?시점.*|기간에.*|유형자산|무형자산|비유동자산|자산|부채|영업이익.*|당기순.*|감가상각.*|부문 ?(?:수익|손익|이익).*|외국|건설공사|.*매출(?: ?등|액|원가)?|.*예수금|외부 ?매출액|영업수익)$')
NOW = re.compile(r'당 ?(?:3 ?)?(?:분 ?|반 ?)?기|당 ?(?:기|해)|2026|당누적|누적 ?당|\(당\)'); OLD = re.compile(r'전 ?(?:3 ?)?(?:분 ?|반 ?)?기|전 ?기|2025|2024|2023|전누적|전년|\(전\)')
def spread(H, N, tail, b0=0, w0=0):
    """머리 줄들을 N칸으로 펴요"""
    T = [''] * N
    for h in H:
        h = [x for x in h]
        if len(h) == w0 and w0 > N and b0 + N <= w0 and all(h[b0:b0 + N]): T = [T[z] + ' ' + h[b0 + z] for z in range(N)]; continue
        while tail and h and re.search(r'부문|비 ?고|관련|지역|구분|내용|관계|분류|국가|유형|품목|사업', h[-1]) and not re.search(r'매출액|금액|비[율중]|기$', h[-1]): h.pop()
        while h and LAB.fullmatch(h[0]): h = h[1:]
        if len(h) == N + 1: h = h[1:]
        if not h or N % len(h): continue
        k = N // len(h); T = [T[z] + ' ' + h[z // k] for z in range(N)]
    return T
def rowof(c):
    """줄 → (이름 칸들, 값들, 끝의 글 칸 수)"""
    f = next((i for i, x in enumerate(c) if val(x) and i), None)
    while f and f > 1 and c[f - 1] == '' and c[0]: f -= 1
    c = [x if x or f is None or i < f else '-' for i, x in enumerate(c)]; e = len(c)
    while e > 1 and val(c[e - 1]) is None: e -= 1
    b = e
    while b > 0 and val(c[b - 1]) is not None: b -= 1
    if b == 0 and e > 1 and re.fullmatch(r'\d{1,2}', c[0]): c = ['고객 ' + c[0]] + c[1:]; b = 1   # 이름 자리에 번호만 있는 표
    return c[:b], [val(x) for x in c[b:e]], len(c) - e
def block(L, i):
    """i 줄 아래, 이 이야기의 표 줄들. 다음 문단이나 '전분기'에서 멈춰요 → (줄 번호, 칸들) 과 단위"""
    u = unit(L[i][-60:]); B = []; got = False; sub = ''
    pc = bool(re.search(r'단위\s*[:：]?\s*%\s*\)', ' '.join(L[i:i + 3]))) and not u
    if '|' in L[i] and len(L[i].split('|')) > 2 and any(val(n_(x)) and val(n_(x))[0] == 'n' and val(n_(x))[1] > 1000 for x in L[i].split('|')):   # 10%라는 말이 표의 칸 안에 있는 곳: 위의 머리 줄부터
        j = i
        while j > max(0, i - 7) and '|' in L[j - 1] and not L[j - 1].startswith('## ') and not (val(n_(L[j - 1].split('|')[-1])) and i - j > 4): j -= 1
    else: j = i + 1
    while j < len(L) and j < i + 34:
        l = L[j]; t = l.strip()
        if l.startswith('## '): break
        if not t: j += 1; continue
        if re.match(r'\s*(?:\(?\s*)?(?:전 ?(?:3 ?)?(?:분|반)?기|② ?전|2\) ?전|전기)\b', t) and len(re.sub(r'\(?단위.*', '', t)) < 22 and not re.search(r'당', t): break
        if '|' not in t:
            un = unit(t)
            if un and len(t) < 40: u = un if not got else u
            elif got and (len(t) > 24 or re.search(r'에 대한 ?(?:공시|정보|기술)$', t) or re.match(r'[(<\[]?\s*(?:\d+|[가-하])\s*[).\]>]|\d+[-.]\d', t)) and not re.match(r'\(?\*|\(?주', t): break
            elif not got and (len(t) > 160 or C10.search(t) and j > i + 1): break
            elif len(t) <= 24: sub = t
            j += 1; continue
        c = [n_(x) for x in l.split('|')]; un = unit(t)
        if un and not any(val(x) and val(x)[0] == 'n' for x in c): u = un if not got else u; per = [x for x in c if not unit(x) and x]
        if un and not any(val(x) and val(x)[0] == 'n' for x in c) and len([x for x in c if x]) <= 2:
            if any(OLD.search(x) and not NOW.search(x) for x in c): break
            j += 1; continue
        lab, V, tl = rowof(c); V = [('p', v[1]) if pc and v[0] == 'n' and v[1] <= 100 else v for v in V]; B.append((j, c, lab, V, tl, sub))
        got |= any(v and v[0] == 'n' and v[1] > 999 or v and v[0] == 'p' for v in V); j += 1
    def two(c): h = len(c) // 2; return len(c) % 2 == 0 and h > 1 and val(c[0]) is None and (val(c[h]) is None or val(c[h])[0] == '-') and c[h] and any(val(x) for x in c[1:h]) and any(val(x) for x in c[h + 1:])
    D = [b for b in B if b[3]]
    if D and all(two(b[1]) or not any(b[1][:len(b[1]) // 2]) or b[2] and ROWT.fullmatch(b[2][0]) for b in D) and two(D[0][1]):   # 왼쪽은 올해, 오른쪽은 지난해로 나란한 표
        X = []
        for j, c, lab, V, tl, sub in B:
            c = c[:len(c) // 2] if len(c) % 2 == 0 else c; l2, V2, t2 = rowof(c); X.append((j, c, l2, V2, t2, sub))
        B = X
    return B, u
def pick(T, V):
    """칸 이름과 값으로 (금액 칸, 비중 칸)"""
    N = len(T); dead = [k for k in range(N) if all(r[k][0] == '-' for r in V) and not (NOW.search(T[k]) or OLD.search(T[k]) or re.search(r'누 ?적|개월', T[k]))]
    isp = [bool(re.search(r'비 ?[율중]|%|비례|율$|의존|구성', t)) or all(r[k][0] != 'n' or r[k][1] <= 1 for r in V) and any(r[k][0] == 'p' or 0 < r[k][1] <= 1 for r in V) for k, t in enumerate(T)]
    cur = [k for k in range(N) if k not in dead and NOW.search(T[k]) and not re.search(r'전 ?(?:3 ?)?(?:분 ?|반 ?)?기', T[k])]; old = [k for k in range(N) if OLD.search(T[k]) and k not in cur]
    if not cur:
        g = [re.search(r'제? ?(\d{1,3})(?:\(당\))? ?기', t) for t in T]; mx = max([int(m[1]) for m in g if m] or [0]); cur = [k for k in range(N) if g[k] and int(g[k][1]) == mx] if mx else [k for k in range(N) if k not in old and k not in dead]
    if not cur: return None
    if any(re.search(r'누 ?적|9 ?개월|6 ?개월', T[k]) for k in cur): cur = [k for k in cur if re.search(r'누 ?적|9 ?개월|6 ?개월', T[k])]
    elif any(re.search(r'3 ?개월', T[k]) for k in cur): return None
    a = [k for k in cur if not isp[k]]; p = [k for k in cur if isp[k]]; tot = [k for k in a if re.search(r'합 ?계|(?:^| )계$', T[k])]; own = [k for k in a if not re.search(r'총 ?(?:매출|수익)|전체|연결.*매출', T[k])]
    if len(a) > 1 and len(tot) == 1: a = tot
    elif len(a) > 1 and len(own) >= 1: a = own
    if len(a) > 1 or len(p) > 1 or not a and not p: return None
    return a[0] if a else None, p[0] if p else None
NAME = lambda s: re.sub(r'\s*\((?:\*|주 ?\d)[^)]*\)$|\s*\*+\d*$|\s*[,:]$', '', re.sub(r'^\(?\d\)\s*', '', s)).strip()
FIN = re.compile(r'현금|예금|예치금|금융상품|금융자산|계약(?:자산|부채)|유형자산|법인세|충당|매출 ?채권|채권$')
def tall(L, i, ten):
    """줄마다 고객 하나"""
    if back(L, i): return None
    B, u = block(L, i); H = [b for b in B if not b[3]]; D = [b for b in B if b[3]]; D = D if any(v[1] > 0 for b in D for v in b[3]) else []
    if not D: return None
    cut = next((b[0] for b in H if b[0] > D[0][0] and len(b[1]) > 1), 1e9); D = [b for b in D if b[0] < cut]; hd = [b[1] for b in B if b[0] < D[0][0] and b in H]; W = collections_mode([len(b[3]) for b in D]); R = []
    for b in D:
        if len(b[3]) != W: break
        lab = [x for x in b[2] if x]
        if FIN.search(' '.join(lab)): break
        nm = next((x for x in reversed(lab) if not LAB.fullmatch(x) and not (len(lab) > 1 and (AREA.fullmatch(x) or re.search(r'(?:사업|사업부|부문|매출)$', x))) and not C10.search(x)), '')
        if len(lab) > 1 and C10.search(' '.join(lab)) and not nm: nm = ''
        if R and (not lab or len(lab) == 1 and len([x for x in R[0][1][2] if x]) == 2 and re.search(r'(?:수익|매출)$', lab[0])):   # 이름 칸이 위 줄과 합쳐진 줄: 같은 고객의 다른 사업
            o = R[-1][1]; R[-1] = (R[-1][0], (*o[:3], [(x[0] if x[0] != '-' else y[0], x[1] + y[1]) for x, y in zip(o[3], b[3])], *o[4:]), R[-1][2]); continue
        R.append((nm, b, b[5]))
    if not R: return None
    T = spread(hd, W, R[0][1][4], len(R[0][1][2]), len(R[0][1][1])); V = [r[1][3] for r in R]; k = pick(T, V)
    if not k: return None
    out = []
    for nm, b, sub in R:
        v = b[3]; a = v[k[0]][1] if k[0] is not None and v[k[0]][0] == 'n' else 0.0 if k[0] is not None else None; p = v[k[1]] if k[1] is not None else None; p = p and (p[1] if p[0] == 'p' else p[1])
        if ROWT.fullmatch(nm.replace('(', ' (')): continue
        out.append([NAME(nm), a, p, L[b[0]][:260]])
    if not out or any(AREA.fullmatch(o[0]) for o in out) or len({o[0] for o in out}) < len(out): return None
    if len(out) == 1 and (not out[0][0] or re.match(r'(?:주요 ?)?고객(?:과의|에 대한|으로부터)|수익|매출|공시', out[0][0])): out[0][0] = '10%를 넘는 고객'
    if any(not o[0] or len(o[0]) > 60 or re.fullmatch(r'[\d,.]{4,}', o[0]) for o in out): return None
    return out, u, any(OLD.search(t) for t in T)
def collections_mode(a): return max(set(a), key=lambda x: (a.count(x), x))
def back(L, i):
    """'전분기' 표 안에 있는 줄"""
    if '|' not in L[i]: return False
    for j in range(i - 1, max(-1, i - 14), -1):
        if '|' not in L[j] and L[j].strip() and not unit(L[j]): return False
        if re.match(r'\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기\s*(?:\||$)', L[j]): return True
        if re.match(r'\W*당 ?(?:3 ?)?(?:분 ?|반 ?)?기\s*(?:\||$)', L[j]): return False
    return False
GEN = re.compile(r'(?:주요 ?|단일 ?|외부 ?)*고객.{0,6}|공시금액|.*부문(?: ?등)?|제품과 ?용역|지역|외국|본사.*|범위.*|하위 ?범위|건설공사|발전|건설|제3자.*'); WHO = re.compile(r'그 종속|고객 ?\(?(?:[\dA-Z]|[가나다라마바사아자차카타파하](?![가-힣]))|(?:거래처|매출처|고객사) ?\(?[\dA-Z가-하]|^\W*(?:[A-Z]{1,3}|[가나다라마바사아자차카타파하])(?:\W|$|사|社|업체|고객|그룹|기업)|㈜|\(주\)|주식회사|계열|종속|그룹|Inc|Ltd|LLC|Corp')
def MANY(t): m = re.search(r'(\d+) ?(?:곳|개사|개)', C10.sub('', t)); return f'10%를 넘는 고객 {m[1]}곳 합' if m and m[1] != '1' else '10%를 넘는 고객'
def side(L, i, ten):
    """옆으로 누운 표: 이름은 위 줄, 금액은 '수익' 줄. 3개월과 누적이 번갈아 있으면 누적"""
    B, u = block(L, i)
    if back(L, i): return None
    for z, (j, c, lab, V, tl, sub) in enumerate(B):
        if not re.match(r'(?:주요 ?고객들?(?:에 대한|과의|으로부터의?)? ?|외부 ?|제품 ?)?(?:수익|매출액|매출|영업수익|금액|공시금액|고객과의 계약에서|기업의 수익)', lab[-1] if lab else '') or not any(v[0] == 'n' and v[1] > 0 for v in V): continue
        N = len(V); up = [b[1] for b in B[:z] if not any(v[0] == 'n' for v in b[3])]; up = [[x for x in h[1:]] if h and (not h[0] or LAB.fullmatch(h[0])) else h for h in up]; cu = next((h for h in up if any(re.search('누 ?적', x) for x in h) and any('3개월' in x.replace(' ', '') for x in h)), None)
        ix = list(range(N))
        if cu and len(cu) == N: ix = [k for k in range(N) if re.search('누 ?적', cu[k])]
        if any(OLD.search(x) for h in up for x in h if len(x) < 20):
            pr = next((h for h in up if any(OLD.search(x) for x in h) and any(NOW.search(x) for x in h)), None)
            if not pr or N % len(pr): return None
            ix = [k for k in ix if NOW.search(pr[k // (N // len(pr))])]
        if cu and N % 2 == 0 and any(re.search('합 ?계', h[-1]) for h in up if h) and not any(len(h) == len(ix) for h in up) and any(len(h) == len(ix) - 1 > 1 for h in up): ix = ix[:-1]
        cand = [h for h in reversed(up) if len(h) in (N, len(ix)) and not any(re.search(r'개월|누 ?적|단위', x) or OLD.search(x) for x in h) and all(h)]
        names = next((h for h in cand if all(WHO.search(x) or ROWT.fullmatch(x) for x in h)), None) or next((h for h in cand if not any(GEN.fullmatch(x) for x in h)), None)
        if names is None:
            if len(ix) != 1: return None
            names = ['10%를 넘는 고객'] * N if len(ix) == 1 else None
        nm = names if len(names) == N else {k: names[q] for q, k in enumerate(ix)}
        out = [[NAME(nm[k]) if not C10.search(nm[k]) and not GEN.fullmatch(nm[k]) or re.search(r'고객 ?\(?(?:[\dA-Z]|[가나다라마바사아자차카타파하](?![가-힣]))', nm[k]) else MANY(nm[k]), V[k][1], None, (' | '.join(x[:30] for x in names) + ' / ' if 1 < len(set(names)) and len(names) < 9 else '') + L[j][:240]] for k in ix if V[k][0] == 'n' and V[k][1] > 0 and not ROWT.fullmatch(nm[k])]
        if not out or any(AREA.fullmatch(o[0]) or re.search('부문$', o[0]) for o in out) or len({o[0] for o in out}) < len(out): return None
        pr = next((b for b in B[z + 1:z + 4] if b[2] and re.search(r'비 ?[율중]', b[2][-1]) and len(b[3]) == N), None); on = [k for k in ix if V[k][0] == 'n' and V[k][1] > 0 and not ROWT.fullmatch(nm[k])]
        if pr and len(on) == len(out) and all(pr[3][k][0] in 'np' and 0 < pr[3][k][1] <= 100 for k in on):   # 원문에 적힌 비율이 먼저
            for o, k in zip(out, on): o[2] = pr[3][k][1]
        return out, u, False
    return None
def starts(L):
    for i, l in enumerate(L):
        t = l.strip(); m = C10.search(t)
        if '|' not in t and re.fullmatch(r'(?:기업의 ?)?(?:매출액의 10 ?% ?이상을 차지하는 ?)?(?:주요 ?|외부 ?|단일 ?)*고객(?:에 대한|별)? ?(?:공시|정보|기술|현황|의존도|매출)?.{0,8}', re.sub(r'^\W*(?:\(?[\d가-하]+[).]\s*)*', '', t)) and len(t) < 50: yield i, bool(m); continue
        if not m: continue
        z = t[max(0, m.start() - 110):m.end() + 90]
        if not CU.search(z) and not CU.search(' '.join(L[max(0, i - 2):i])): continue
        if OUT.search(t[max(0, m.start() - 45):m.end() + 45]): continue
        yield i, True
NO = re.compile(r'없(?:습|으|음|다|는)|존재하지|발생하지 ?(?:않|아니)|해당 ?사항'); NEXT = re.compile(r'(?:다음|아래|하기)(?:와|과| )|현황$|내역$|같습니다')
def piece(l):
    """10%를 말한 문장만"""
    m = C10.search(l); a = l.rfind('|', 0, m.start()) + 1; z = l.find('|', m.end()); t = l[a:z if z > 0 else len(l)]; p = C10.search(t).start()
    c = max([x.end() for x in re.finditer(r'(?:다|음|함)\.\s*|(?:정보|공시|의존도|현황|매출처|고객)\s*(?=당|연결|회사|보고기간)|^\W*(?:\d+[-.)]?)+\s*', t[:p])] or [0]); e = re.search(r'(?:다|음|함)\.', t[p:]); return n_(t[c:p + e.end() if e else len(t)])
def big(L, rev, last=None, own=None):
    """→ {'r': [[이름, 억, 비중, 원문], …]} 또는 {'none': 문장} {'say': 문장} 또는 None. rev, last: 올해와 지난해 누적 매출(억)"""
    none = say = pct = sep = None; nt = next((i for i, l in enumerate(L) if re.match(r'## \d+\. ?(?:연결 ?)?재무제표 ?주석', l)), 0); S = list(starts(L))
    for i, ten in [x for x in S if x[0] >= nt] + [x for x in S if x[0] < nt]:   # 주석을 먼저, 사업의 내용은 나중
        if back(L, i): continue
        s = piece(L[i]) if ten else ''; t = L[i][L[i].rfind('|', 0, C10.search(L[i]).start()) + 1:] if ten else ''; m = re.search(r'당 ?(?:3 ?)?(?:분 ?|반 ?)?기(?: 중|에|에는)?[^.|]{0,60}10 ?%[^.|]{0,50}(?:없습니다|존재하지)', t)
        if m and not OLD.search(m[0]) and m.start() > 20 and none is None: none = n_(m[0]) + ('' if m[0].endswith('다') else ' 않습니다')
        if none and i >= nt: return {'none': none}
        no = NO.search(s[C10.search(s).start():]) if ten and C10.search(s) else None
        if no and not re.search(r'당[^.|]{0,90}(?:다음|아래)[^.|]{0,40}전 ?(?:3 ?)?(?:분 ?|반 ?)?기', s):   # 올해 없다고 적은 문장. 아래 표가 있어도 지난해 것이에요
            if not re.match(r'\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기', s) and not re.search(r'제외하[면고]', s): none = none or s[:300]
            if none and i >= nt: return {'none': none}
            continue
        told = ten and CU.search(s) and not re.search(r'표시하였|주요 고객입니다', s) and not NEXT.search(s) and not (re.search(r'^[^당]{0,40}전 ?(?:3 ?)?(?:분 ?|반 ?)?기', s)) and len(s) < 300 and 25 < len(s) and re.search(r'(?:다|음|함)\.?$|이며|로서|차지하고', s) and re.search(r'로서|있습니다|있으며|입니다|차지하|발생', s)
        z = table(L, i, ten, rev, last)
        if told and isinstance(z, list) and not all(WHO.search(x[0]) for x in z): z = None   # 글로 다 적은 곳. 아래 표는 다른 이야기일 수 있어요
        if isinstance(z, list) and all(x[1] is None for x in z): pct = pct or z; continue
        if isinstance(z, list):
            for x in z: x[3] = (s[:200] + ' … ' + x[3])[:360] if ten and x[0].startswith('10%를 넘는') and s and '|' not in L[i] else x[3]
            return {'r': z}
        if z and not none: none = z
        if not z and i < nt and own and own != rev:   # 사업의 내용에는 별도 매출로 나눈 표가 있어요. 비중이 원문에 적혀 있을 때만
            z = table(L, i, ten, own, None, 1)
            if isinstance(z, list): sep = sep or z
        if told and not say: say = s[:300]
    return {'r': pct} if pct else {'r': sep, 'sep': 1} if sep else {'say': say} if say else {'none': none} if none else None
def table(L, i, ten, rev, last, need=0):
    """목록이면 읽은 고객, 글이면 '올해는 없어요'의 근거, 없으면 None"""
    if ten:
        B, u = block(L, i); D = [b for b in B if b[3]]; H = [b for b in B if not b[3]]
        if D and len(D) <= 8 and not any(FIN.search(' '.join(b[2])) for b in D):
            W = len(D[0][3]); T = spread([b[1] for b in H if b[0] < D[0][0]], W, D[0][4], len(D[0][2]), len(D[0][1])); cur = [k for k in range(W) if NOW.search(T[k]) and not OLD.search(T[k])]; old = [k for k in range(W) if OLD.search(T[k]) and k not in cur]
            if all(v[0] == '-' for b in D for v in b[3]) and re.search(r'당 ?(?:3 ?)?(?:분 ?|반 ?)?기', ' '.join(L[i:D[0][0]])): return n_(piece(L[i])[:180] + ' ' + L[D[0][0]])[:300]
            if cur and old and all(len(b[3]) == W for b in D):
                if re.search(r'전 ?(?:3 ?)?(?:분 ?|반 ?)?기[^.]{0,80}(?:없|존재하지)', piece(L[i])): return None   # 글은 올해 있다는데 표는 올해가 빈 곳(폴라리스AI): 어느 쪽도 말하지 않아요
                if all(b[3][k][0] == '-' or b[3][k][1] == 0 for b in D for k in cur) and any(b[3][k][1] > 0 for b in D for k in old): return n_(piece(L[i])[:180] + ' ' + L[D[0][0]])[:300]
                cn = next((b for b in D if re.search(r'(?:수|개수|개사)$', ' '.join(b[2]).strip())), None); am = next((b for b in D if b is not cn and re.search(r'매 ?출|금액|수익', ' '.join(b[2]))), None); k = cur[-1]
                if cn and am and u and rev and 1 <= cn[3][k][1] <= 9 and am[3][k][0] == 'n':
                    a = am[3][k][1] * u; q = a / rev * 100
                    if 9.4 <= q <= 100.5: return [['10%를 넘는 고객' + (f' {int(cn[3][k][1])}곳 합' if cn[3][k][1] > 1 else ''), round(a, 1), round(q, 1), L[am[0]][:260]]]
    for f in (side, tall):
            z = f(L, i, ten)
            if not z: continue
            R, u, two = z; R = [r for r in R if r[1] or r[1] is None and r[2]]
            if not R or len(R) > 15 or len(R) == 1 and R[0][0].startswith('10%를') and R[0][1] and rev and abs(R[0][1] * (u or 0) / rev - 1) < .003 or any(re.search(r'(?:거래 ?처|고객|매출 ?처) ?(?:수|개수)$', r[0]) for r in R): continue
            P = [r[2] for r in R]
            if need and not all(P): continue
            k = 100 if all(p is not None for p in P) and max(P) <= 1 else 1
            if all(r[1] is None for r in R):
                if ten and 9.4 <= max(P) * k <= 100.5 and sum(P) * k <= 104: return [[r[0], None, round(r[2] * k, 1), r[3]] for r in R]
                continue
            if not rev or rev <= 0: continue
            us = [u] if u else []
            for w in us + [x for x in (1e-8, 1e-5, 1e-2) if x != u]:
                q = [r[1] * w / rev * 100 for r in R]
                ok = 9.4 <= max(q) <= 100.5 and sum(q) <= 104 or w == u and ten and 1 <= max(q) < 9.4 and (all(P) or two)
                if w != u and any(P): ok = ok and all(p is None or abs(p * k - x) < 1.5 for p, x in zip(P, q))
                if ok and all(p is None or not p or .4 < p * k / x < 2.5 for p, x in zip(P, q) if x > 1): return [[r[0], round(r[1] * w, 1), round(x if p is None or not p or last and abs(r[1] * w / last * 100 - p * k) < .06 < 1 < abs(p * k - x) else p * k, 1), r[3]] for r, p, x in zip(R, P, q)]
                if u: break   # 단위가 적힌 표: 백 배를 넘게 어긋날 때만 다른 단위를 봐요
            if u and max(r[1] for r in R) * u / rev * 100 > 300:
                for w in (1e-8, 1e-5):
                    q = [r[1] * w / rev * 100 for r in R]
                    if ten and 9.4 <= max(q) <= 100.5 and sum(q) <= 104: return [[r[0], round(r[1] * w, 1), round(x, 1), r[3]] for r, x in zip(R, q)]
    return None
WHOIS = re.compile(r'(?:고객|거래처|매출처|주요거래처)(?:은|는) ?(?:카드부문의 ?)?["“]?((?:주식회사 |㈜|\(주\)|\(사\))?[A-Za-z가-힣][^"”|,]{1,42}?)["”]? ?(?:\(社\) ?)?(?:이며|가 있으며|이 있으며|로서|으로서|로 매출|으로 매출|로 [\d,]|으로[ 당]|가 있고|입니다|사이며|\d곳으로)')
def said(z, rev):
    """글로만 적은 큰 고객: '외부 고객은 2개사이며 매출액은 12,780백만원입니다' → 숫자로. 올해 이야기만, 매출의 10% 안팎일 때만"""
    t = re.sub(r'\([^()]*전 ?(?:3 ?)?(?:분|반)?기[^()]*\)|\(전년[^()]*\)', '', z['say']); c = [m.start() for m in re.finditer(r'(?:및|,|며|고) ?전 ?(?:3 ?)?(?:분|반)?기', t)]
    if re.search(r'^[^\d]*(?:10 ?%[^\d]*)?전 ?(?:3 ?)?(?:분|반)?기에', t) or re.search(r'당 ?(?:분|반)?기 ?및 ?전 ?(?:분|반)?기의|종속회사 중|상위 ?\d|당 ?(?:분|반)?기 ?및 ?전 ?(?:분|반)?기 ?매출(?:액)?은 각각|고객은 전 ?(?:분|반)?기에', t): return z
    f = re.search(r'\d[\d,]{3,} ?(?:백만원|천원|억원|원)|\d+(?:\.\d+)? ?%(?! ?(?:를|을)? ?(?:이상|초과|넘))', t)
    if not f: return z
    t = t[:next((x for x in c if x > f.end()), len(t))]; k = re.search(r'(\d) ?(?:개사|곳|개의? ?(?:의약품|업체|회사|고객|거래처|업체)|개(?= ?거래처))', t); k = int(k[1]) if k else 0; q = z['say'][:260]; o = {a: b for a, b in z.items() if a != 'say'}; ok = lambda R: {**o, 'r': R} if R and all(8 <= r[2] <= 100.5 for r in R) and max(r[2] for r in R) >= 9.4 and sum(r[2] for r in R) <= 104 else z
    A = [(float(a.replace(',', '')) * U[u]) for a, u in re.findall(r'(?<![\d,])(\d[\d,]{3,}) ?(백만원|천원|억원|원)', t)]; N = re.findall(r'([A-Z]) ?(?:사|고객)(?:는|은)? ?(?=\d)', t); P = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?) ?%(?! ?(?:를|을)? ?(?:이상|초과|넘))', t.split('이상', 1)[-1])]
    W = WHOIS.search(t.split('이상', 1)[-1] if '이상' in t else t); W = W and re.sub(r'^(?:특수관계자인|독일소재|대한민국의|국내) ?', '', W[1].strip()); W = W if W and 2 <= len(W) <= 44 and not re.search(r'\d개|^한 곳|고객$|거래처$|업체|단일|^주요|다음|부문$|관련', W) else ''
    pn = re.search(r'업체 ?\(([^()\d]{4,60})\)', t); pn = [x.strip() for x in pn[1].split(',')] if pn else []
    nm = lambda n: [f'{x}사' for x in N] if len(N) == n else pn if len(pn) == n else [f'고객 {x + 1}' for x in range(n)] if n > 1 else [W] if W and k < 2 else ['10%를 넘는 고객' + (f' {k}곳 합' if k > 1 else '')]
    if A:
        if len(A) == 1 or len(A) == k: return ok([[n, round(a, 1), round(P[0] if len(A) == len(P) == 1 and P[0] >= 9.4 else a / rev * 100, 1), q] for n, a in zip(nm(len(A)), A)])
        return z
    return ok([[n, None, round(p, 1), q] for n, p in zip(nm(len(P)), P)]) if len(P) == 1 or len(P) == k else z
KRS = re.compile(r'(?:주요 ?고객|거래 ?처|고객)[은는이가] ?((?:주식회사|㈜|\(주\)) ?[가-힣A-Za-z&]{2,20}|[가-힣A-Za-z&]{2,20}(?:㈜|\(주\)| ?주식회사))(?=[^가-힣A-Za-z&]| 및| 그| 등|이며|입니다|이고)')
def polish(z, L, rev):
    """이름 없이 '10%를 넘는 고객'이라고만 읽은 줄: 표 옆의 글에 이름, 회사마다의 금액, 몇 곳인지, 올해는 없다는 말이 있으면 그것을 써요"""
    if z and z.get('say') and 'r' not in z and rev: return said(z, rev)
    if not z or 'r' not in z or len(z['r']) != 1: return z
    r = z['r'][0]
    if re.fullmatch(r'[\d.]+ ?%', r[0]): c = [n_(x) for x in r[3].split('|')]; r[0] = c[0] if not val(c[0]) else '10%를 넘는 고객'
    if not r[0].startswith('10%를'): return z
    key = r[3].split(' … ')[-1].split(' / ')[-1][:60]; i = next((k for k, l in enumerate(L) if n_(l).startswith(n_(key)[:50]) or l.strip().startswith(key[:50])), None)
    if i is None: return z
    dn = []
    for l in L[i + 1:i + 4]:
        if OLD.search(l[:12]) or l.startswith('## '): break
        dn.append(l)
    up = []
    for l in L[i - 1:max(0, i - 6):-1]:
        if l.startswith('## '): break
        up.append(l)
    D = ' '.join(dn); T = ' '.join(up[::-1] + dn)
    m = re.search(r'당 ?(?:3 ?)?분?기[^.|]{0,60}10 ?%[^.|]{0,50}(?:없습니다|존재하지 ?않습니다)', D)
    if m: return {**{k: v for k, v in z.items() if k != 'r'}, 'none': n_(m[0])}   # 숫자는 지난해 것
    P = re.findall(r'([A-Z가-하](?:사|社)|고객 ?[A-Z]) ?([\d,]{5,}) ?(백만원|천원|원|억원)', D)
    if len(P) > 1 and r[1] and abs(sum(float(a.replace(',', '')) * U[u] for _, a, u in P) / r[1] - 1) < .02:
        q = n_(next(l for l in dn if P[0][0] in l))[:260]; return {**z, 'r': [[n, round(float(a.replace(',', '')) * U[u], 1), round(float(a.replace(',', '')) * U[u] / rev * 100, 1) if rev else None, q] for n, a, u in P]}
    X = [(m[1], n_(l)) for l in L[i:i + 4] for m in [re.search(r'(?:외부 ?고객|고객|거래처) ?([A-Z])(?= \|)', l)] if m]
    if len(X) > 1 and n_(L[i]) == X[0][1] and rev and r[1]:
        v = [val(n_(q.split('|')[-1])) for _, q in X]; k = r[1] / v[0][1] if v[0] and v[0][1] else 0
        if k and all(v): return {**z, 'r': [[f'고객 {a}', round(b[1] * k, 1), round(b[1] * k / rev * 100, 1), q[:260]] for (a, q), b in zip(X, v)]}
    m = KRS.search(T)
    if m: r[0] = m[1].strip() + ('와 그 계열' if re.search(r'지배력|계열|종속|그룹', T[m.end():m.end() + 40]) else ''); return z
    m = re.search(r'(?:거래 ?처 ?수|고객 ?수|거래처수)[^|]{0,12}\| *(\d) ?(?:개|곳|\|)|10 ?%[^.|]{0,40}(?:고객|거래처)[은는이가]? ?(\d) ?(?:개|곳)', T)
    if m and '곳 합' not in r[0]: k = int(m[1] or m[2]); r[0] = f'10%를 넘는 고객 {k}곳 합' if k > 1 else '10%를 넘는 고객'
    return z
