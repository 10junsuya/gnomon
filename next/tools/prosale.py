#!/usr/bin/env python3
"""제품, 서비스별 매출 (AI 없음). 사업보고서의 '주요 제품 및 서비스'와 '매출실적' 표에서 이름, 금액, 비중, 앞 해를 읽어요.
쓰기: python3 prosale.py <보고서 폴더> <나갈 파일.json.gz>
줄을 모두 더해 표의 합계나 회사의 한 해 매출과 맞는 표만 써요. 안 맞으면 버려요 (못 읽은 줄이 있거나 칸을 잘못 짚은 것)
{회사: {'sold': {'y': 해, 'k': 회사 매출에서 이 표가 차지하는 몫, 't': 합계(억), 't1': 앞 해 합계, 'r': [[묶음, 이름, 유형, 억, 비중, 앞 해 억, 원문], ...]}, 'way': 판매경로 글}}"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk
n_ = lambda s: re.sub(r'\s+', ' ', s).strip(); s_ = lambda s: re.sub(r'\s', '', s or '')
U = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '십만원': 1e-3, '백만원': 1e-2, '천만원': .1, '억원': 1.0, '십억원': 10.0, '조원': 1e4}
UN = re.compile(r'단위\s*[:：;/]?\s*[^)\]|]{0,14}?(십억원|백만원|천만원|십만원|천원|만원|억원|조원|원)')
DASH = re.compile(r'[-－–―ー‐−]+|N/?A|해당 ?사항 ?없음')
NUM = re.compile(r'(?:[△▲▽(-]|\(-\)|\(△)?\s*[₩\\]?\s*(\d{1,3}(?:,\s?\d{3})+|\d+)(\.\d+)?\s*\)?\s*(?:원|천원|백만원|억원)?\s*(?:[(\[/]\s*([△▲(-]?\s*\d{1,3}(?:\.\d+)?)\s*%?\s*[)\]]?\s*%?)?')
def num(c):
    """칸 → (값, 괄호 안 비중) 또는 None. '-'는 0"""
    c = c.strip().strip('"\'')
    if DASH.fullmatch(c): return (0.0, None)
    m = NUM.fullmatch(c)
    if not m: return None
    v = float(m[1].replace(',', '').replace(' ', '') + (m[2] or '')); neg = bool(re.match(r'[△▲▽-]|\(-\)|\(△|\([\d,.]+\)$', c)); p = m[3] and float(re.sub(r'[△▲(\s]', '', m[3]).replace('--', '-'))
    return (-v if neg else v, p)
def pct(c): m = re.fullmatch(r'([△▲(-]?)\s*(\d{1,3}(?:[.,]\d+)?)\s*\)?\s*%\s*\)?', c.strip()); return (-1 if m[1] else 1) * float(m[2].replace(',', '.')) if m else None
isn = lambda c: num(c) is not None or pct(c) is not None or c.strip() == ''
TOT = re.compile(r'[\[<(【]?(?:(?:총|합|소|누|중|전체|연결|매출|부문|사업)? ?(?:합 ?계|총 ?계|소 ?계|누 ?계|총 ?합)|계|총 ?액|총 ?매출 ?액?|매출 ?(?:액 ?)?(?:총 ?액|총 ?계|합 ?계|계)|전 ?체|연결 ?(?:기준 ?)?매출액?|단순 ?합산|단순 ?합 ?계(?: ?금액)?|영업수익 ?(?:합계|계|총계)?|매출액|Total|TOTAL|total)[\]>)】]?\s*(?:\(.*\))?')
SUBT = re.compile(r'.*\S\s*(?:합 ?계|소 ?계|총 ?계|총 ?합)\s*(?:\(.*\))?|.{2,20} 계')
GEO = re.compile(r'(?:내 ?수|수 ?출|국 ?내|해 ?외|로컬 ?수출|직수출|간접수출|LOCAL|Local|내수 ?매출|수출 ?매출|국내 ?매출|해외 ?매출|수출\(로컬\)|(?:내 ?수|수 ?출|국 ?내|해 ?외)\s*\(.*\)|매출)')
BADH = re.compile(r'수주|단 ?가|가격|이익|손익|영업비용|원 ?재 ?료|매 ?입|생산|가동|수량만|점유율|잔고|자산|부채|판매비|임직원|인원|시장 ?규모|증감|연구|차입|이자율|평균 ?잔액|잔액|수납|예상|목표|계획')
PER = re.compile(r'(20\d\d)|제? ?(\d{1,3}) ?(?:\((?:당|전|전전)\) ?)?기(?!타|준|말 ?현재 ?기준)|(?<![가-힣])((?:전전|전|당) ?(?:기|년|년도|해|사업연도))(?![가-힣]*잔)|(?:FY|\')(\d\d)(?!\d)')
def per(c):
    m = PER.search(c)
    if not m: return None
    if m[1]: return int(m[1])
    if m[2]: return int(m[2])
    if m[3]: return {'전전': -2, '전': -1, '당': 0}[re.match('전전|전|당', m[3])[0]]
    return 2000 + int(m[4])
PART = re.compile(r'[1-4] ?분기|반기|상반기|하반기|[1-4]Q|\d{1,2}월|누적|개월')
HEAD_ = re.compile(r'^(?:구 ?분|품 ?목|.*유 ?형|사업 ?부 ?문|부 ?문|사 ?업|.*제 ?품 ?명?|비 ?고|회 ?사 ?명?|매출.*|금 ?액|비 ?[율중]|.*상 ?표.*|.*용 ?도)$')
def cells(l): return [n_(re.sub(r'\((?:주 ?\d+(?: ?, ?\d+)*|\*+ ?\d*|※ ?\d*)\)|(?<=\S)\s*(?:주\d?\)|\*+\d?\)?)$|(?<=[가-힣])주\d\)$', '', c)) for c in l.split('|')]
GENK = re.compile(r'제 ?품|상 ?품|용 ?역|기 ?타|서 ?비 ?스|공 ?사|임 ?대|로열티|기타 ?매출|제품 ?매출|상품 ?매출|용역 ?매출|서비스 ?매출|제 ?상 ?품|제품/상품|상품/제품|제품 및 상품|상품 및 제품|제품, ?상품|수수료')
TOP = re.compile(r'(?:부 ?문|사업|사업부|본부)$|^\(주\)|^㈜|^주식회사|\(주\)$|㈜$')
LAND = re.compile(r'^(?:국 ?내|해 ?외|한 ?국|대한민국|아메리카|미주|미 ?국|중 ?국|일 ?본|대 ?만|독 ?일|유 ?럽|아시아|북 ?미|남 ?미|미 ?주|베 ?트 ?남|인도|말레이시아|태 ?국|카자흐스탄|카타르|사우디|싱가포르|홍콩|필리핀|멕시코|브라질|러시아|터키|튀르키예|캐나다|영 ?국|프랑스|이탈리아|스페인|폴란드|호 ?주|몽골|UAE|기타 ?(?:지역|국가|아시아)|아프리카|오세아니아|중 ?동|동남아|내 ?수|수 ?출)')
GENT = re.compile(r'(?:제 ?품|상 ?품|용 ?역|설 ?비|임 ?대|로열티|서비스|원재료|반제품|부산물|스크랩)(?: ?(?:매출|수입|수익|판매))?(?: ?등| ?외)?|기타 ?매출')
def grid(T, W, hd='', m=1):
    """표의 줄들을 오른쪽 끝에 맞춰 세우고, 숫자 칸이 어디부터 어디까지인지"""
    F = [r for r in T if len(r) == W and any(num(c) and num(c)[0] for c in r[1:])] or [r for r in T if len(r) == W and num(r[-1])]
    if not F: return None
    void = lambda k: all(DASH.fullmatch(r[k]) or not r[k] for r in F)
    hot = [sum(isn(r[k]) and r[k] != '' for r in F) >= .7 * len(F) for k in range(W)]; b = W
    while b > 0 and not hot[b - 1]: b -= 1   # 끝의 비고, 상표 칸
    if b == W and hd and re.fullmatch(r'비 ?고.*|기 ?타|주요 ?상표.*|주요 ?고객.*', hd) and all(DASH.fullmatch(r[b - 1]) or not r[b - 1] for r in F): b -= 1   # 모두 '-' 인 비고 칸
    a = b
    while a > 1 and hot[a - 1]: a -= 1
    while m > 1 and (b - a) % m and b - a > m and void(a): a += 1   # '-'만 든 상표 칸
    return (a, b) if b > a else None
def table(L, i, j, unit, title, y, R0):
    """L[i:j] 한 표 → 결과 또는 None"""
    T = [cells(l) for l in L[i:j]]; T0 = [n_(l) for l in L[i:j]]; h = 0; W0 = max(len(r) for r in T); z = 0; nonum = lambda r: not any(num(c) or pct(c) is not None for c in r)
    while z + 1 < len(T):   # 칸 안에서 줄이 바뀐 것: '포털사업 | 광' 다음 줄 '고 | 검색 광고 | 958'. 숫자가 나올 때까지 이어서 칸 수가 표와 꼭 맞을 때만
        p = T[z]
        if len(p) < W0 and nonum(p) and not any(HEAD_.search(c) or per(c) for c in p):
            q = p; m = z + 1
            odd = lambda c: c.startswith('(') or len(c) <= 2 or re.fullmatch(r'부 ?문|매출|사업|시약|제품|서비스|용역', c)
            while m < min(len(T), z + 4) and len(q) + len(T[m]) - 1 <= W0 + bool(odd(T[m][0]) or len(q[-1]) <= 1) and not DASH.fullmatch(T[m][0]) and num(T[m][0]) is None:
                q = q[:-1] + [n_(q[-1] + ' ' + T[m][0]) if len(q[-1]) > 2 else q[-1] + T[m][0]] + T[m][1:]; m += 1
                if not nonum(T[m - 1]): break
            if (len(q) in (W0, W0 + 1) or len(p) > 1 and len(q) == W0 - 1 and len(p[-1]) > 15) and not nonum(q): T[z:m] = [q]; T0[z:m] = [' '.join(T0[z:m])]
        z += 1
    while h < len(T) and not any((num(c) and num(c)[0] and not per(c) and re.search(r'\d', c)) or pct(c) is not None or DASH.fullmatch(c) for c in T[h][1:]): h += 1
    if h == 0 and len(T) > 1 and any(per(c) for c in T[0]): h = 1
    if h == 0 or h > 4 or h >= len(T): return None
    H = T[:h]; B = T[h:]; B0 = T0[h:]
    ht = ' '.join(c for r in H for c in r)
    while B and not any(num(c) or pct(c) is not None for c in B[-1][1:]): B.pop(); B0.pop()
    if not B or len(B) > 90: return None
    W = max(len(r) for r in B)
    for r in H:   # 머리에만 있는 비고 칸
        if len(r) == W + 1 and re.fullmatch(r'비 ?고.*|주요 ?상표.*|기 ?타', r[-1]): r.pop()
    g = grid(B, W, next((r[-1] for r in H if len(r) > 1 and re.match(r'비 ?고|기 ?타|주요', r[-1])), ''), max([sum(per(c) is not None for c in r) for r in H] + [1]))
    if not g: return None
    a, b = g; N = b - a; tail = W - b
    # 칸마다 해와 갈래
    hr = next((r for r in H if sum(per(c) is not None for c in r) >= 1 and not (len(r) == 1)), None); P = [c for c in hr if per(c) is not None] if hr else []
    cum = [c for c in P if re.search('누적|연간', c)] if len(P) > 1 else []
    if any(re.search(r'분기|반기|[1-4]Q|\d{1,2}월|개월', c) and not (c in cum and '4분기' in s_(c)) for c in P) and not (cum and len({per(c) for c in cum}) == len(cum) and all('4분기' in s_(c) for c in cum)): return None
    if not any(PART.search(c) and c not in cum for c in P): cum = []
    PN = [per(c) for c in P]
    if any(v > 0 for v in PN) and any(v <= 0 for v in PN): PN = [v if v > 0 else max(PN) + 1 + v for v in PN]   # '당기 | 제8기 | 제7기'
    if len(P) > 1 and any(v <= 0 for v in PN) and len(set(PN)) < len(PN): return None
    kinds = [''] * N; yr = [0] * N
    if len(P) > 1 and N % len(P) == 0:
        m = N // len(P); v = [PN[k] if not cum or c in cum else -100 - k for k, c in enumerate(P)]   # '2025년 4분기'와 '2025년 4분기 누적'이 나란하면 누적만
        if len(set(v)) < len(v):   # '2025년 매출액 | 2025년 비중 | 2024년 매출액 …'
            if m != 1: return None
            yr = v; kinds = P[:]
        else:
            yr = [v[k // m] for k in range(N)]
            sub = next((r for r in H[H.index(hr) + 1:] if len(r) >= N and len(r) <= W), None); sub = sub or next((r for r in H[H.index(hr) + 1:] if len(r) == N), None)
            if sub: kinds = sub[len(sub) - N - (tail if len(sub) >= N + tail and len(sub) > N else 0):][:N] if len(sub) > N else sub
            elif m == 1: kinds = P[:]
            elif m > 2: return None
    elif len(P) > 1: return None
    else:   # 해가 하나뿐이거나 안 적힌 표: 칸 이름으로
        full = next((r for r in H[::-1] if len(r) == W), None); sub = next((r for r in H[::-1] if len(r) == N), None)
        if full: kinds = full[a:b]
        elif sub: kinds = sub
        elif len(H[-1]) > N and any(re.search(r'매 ?출|금 ?액|수익', c) for c in H[-1][-N - tail:][:N]): kinds = H[-1][-N - tail:][:N]   # 이름 칸이 머리보다 하나 더 있는 표
        else: return None
        if N == 2 and re.search(r'(?:매출 ?액?|금 ?액)\s*\(\s*비 ?[율중]', H[-1][-1]): kinds = ['매출액', '비율']
        if P and per(P[0]) and per(P[0]) > 1900 and per(P[0]) < int(y): return None
    if len(kinds) != N: return None
    if re.search(r'(?<!\d)(?:0?[2-9]|1[0-2])\. ?\d{1,2}\.? ?~', ' '.join(P[:1])) and R0 is None and int(y) < 2026: return None   # 한 해가 안 되는 기간
    if not unit: m = next((m for k in kinds for m in [UN.search('단위' + re.sub(r'.*[(,]', '', k.replace(' ', '')))] if m), None); unit = m[1] if m else unit
    vs = [v for v in yr if v]; top = max(yr) if len(P) > 1 else 0
    if top > 1900 and top < int(y) - ('FY' in ht and R0 is None): return None
    A = [k for k in range(N) if yr[k] == top]; A1 = [k for k in range(N) if len(P) > 1 and yr[k] == top - 1]
    big = lambda k: sum(bool(num(r[k - N - tail]) and abs(num(r[k - N - tail])[0]) > 101) for r in B if len(r) >= N + tail) * 2 > len(B)
    isp = lambda k: bool(re.search(r'비 ?[율중]|구성|%|점유|율$', kinds[k])) and not (re.search(r'매출|금액|수익', kinds[k]) and big(k)) or sum(pct(r[k - N - tail if tail or True else k]) is not None for r in B if len(r) >= N + tail) > .5 * len(B)
    bad = lambda k: bool(re.search(r'수 ?량|이익|손익|단 ?가|증 ?감|건 ?수|대수|톤|물량|원가|비용|손실|계획|목표|예산|A/B|달성|성장|재보험|손해율', kinds[k]))
    am = [k for k in A if not isp(k) and not bad(k)]; pr = [k for k in A if isp(k) and not re.search(r'원가|이익|성장|증감|달성|A/B', kinds[k])]; am1 = [k for k in A1 if not isp(k) and not bad(k)]
    if not am: return None
    if len(am) > 1:   # 금액 칸이 여럿(내수, 수출, 계 / 금액, 비중(이름 없음)): 끝 칸이 합이면 그것
        q = [k for k in am if re.search(r'^(?:합 ?계|계|총 ?계|소 ?계)$|매출 ?액|금 ?액|매출$|영업 ?수익|^보험 ?수익', kinds[k])]
        z = [k for k in am if re.search(r'^(?:합 ?계|계|총 ?계|소 ?계)$', kinds[k])]
        if len(z) == 1 and not any(re.search(r'^매출 ?액|^금 ?액', kinds[k]) for k in am if k not in z): am = z; am1 = [k for k in am1 if re.search(r'^(?:합 ?계|계|총 ?계|소 ?계)$', kinds[k])]
        elif len(q) == 1: am = q; am1 = [k for k in am1 if kinds[k] == kinds[q[0]]]
        elif len(am) == 2 and not any(kinds): pr = pr or [am[1]]; am = am[:1]; am1 = am1[:1]
        else: return None
    ka = am[0]; kp = pr[0] if len(pr) == 1 else next((k for k in pr if k > ka), None); k1 = am1[0] if len(am1) == 1 else None
    # 줄
    R = []; prev = []; La = a; lh = next((r for r in H if len(r) > La), [])[:La]; skip = {k for k, c in enumerate(lh) if re.search(r'용 ?도|상 ?표|상 ?품 ?명|브랜드|개 ?시|특 ?징|설 ?명|내 ?용|거래처|고객|영 ?역|기 ?능|파 ?트 ?너|경 ?로|종속|법 ?인|^회 ?사', c)}; ts = 0
    hl = next((k for k, c in enumerate(H[0]) if per(c) is not None or re.fullmatch(r'(?:매 ?출 ?액?|금 ?액|영업 ?수익|수 ?익|비 ?[율중])\s*(?:\(.*)?', c)), len(H[0]))
    if re.fullmatch(r'(?:주 ?요 ?)?(?:매 ?출 ?처|거 ?래 ?처|고 ?객(?: ?사)?(?: ?명)?|발 ?주 ?처|임 ?차 ?인)(?: ?명)?', (H[0][hl - 1] if hl else '')) and hl > 1 and len(H[0]) > hl: return None   # 누구에게 팔았나를 적은 표
    if skip and hl < La and not any(len(r) == W and GEO.fullmatch(r[La - 1]) for r in B): return None   # 머리보다 이름 칸이 하나 더 많아 용도 칸이 어디인지 알 수 없는 표
    tcol = next((k for k, c in enumerate(lh) if re.search(r'유 ?형', c)), None)
    while ts < La - 1 and La - 1 - ts in skip: ts += 1   # 끝에 붙은 용도, 상표 칸의 수
    intot = False; shut = 99   # shut: 앞의 소계가 닫은 묶음의 깊이
    for r, q in zip(B, B0):
        lo = len(r) - tail - N
        nn = next((k for k in range(1, len(r)) if all(isn(c) and c for c in r[k:])), None); np_ = max(len(P), 1)
        if nn and len(r) - nn == np_ and N == 2 * np_ and len(r) < W and nn <= a and kp is not None and num(r[nn]) and pct(r[-1]) is None: r = r[:nn] + [x for c in r[nn:] for x in ((c, '-') if ka % 2 == 0 else ('-', c))] + [''] * tail; lo = len(r) - tail - N   # 비중 칸 없이 금액만 적은 줄(연결 조정, 총합계)
        if lo <= 0 and a == 1 and len(r) > 2 and num(r[0]) is None and all(isn(c) for c in r[1:]): r = r + ['-'] * (W - len(r)); lo = 1   # 오른쪽 칸이 빠진 줄. 이름 칸이 하나뿐이라 왼쪽에 맞출 수 있어요
        if lo < 0 or lo == 0 and tail or len(r) > W or not all(isn(c) for c in r[lo:lo + N]):   # 오른쪽 비고 칸이 합쳐져 빠진 줄
            lo = len(r) - N
            if tail and lo >= 0 and all(isn(c) for c in r[lo:]) and any(num(c) for c in r[lo:]): pass
            elif not any(num(c) and num(c)[0] for c in r[1:]): 
                t_ = next((k for k, c in enumerate(r) if c and isn(c)), None)
                if len([c for c in r if c]) == 1: prev = [c for c in r if c][:1]   # 묶음 제목만 있는 줄
                elif t_ and len(prev) == La and t_ <= La: prev = prev[:La - t_] + r[:t_] if La - t_ < shut else [''] * (La - t_) + r[:t_]   # '통신 | 수출 | - | -': 값이 없고 칸도 모자란 줄. 이름은 다음 줄이 이어받아요
                continue
            else: return None
        l = [c for c in r[:lo]]; v = r[lo:lo + N]; x = num(v[ka])
        if x is None and pct(v[ka]) is not None: return None
        if not l: return None
        own = l; ok = True
        if len(l) < La:
            if any(TOT.fullmatch(c) or SUBT.fullmatch(c) for c in l): full = l
            elif tcol is not None and len(prev) == La and tcol < shut and ts and len(l) <= La - tcol and re.search(r'^(?:제 ?품|상 ?품|용 ?역|기 ?타|서비스|임대|로열티)|(?:매출|수입|수익|수수료)$', l[0]) and re.search(r'제 ?품|상 ?품|용 ?역|기 ?타|서비스|매출|수입|수익|수수료', prev[tcol]): full = prev[:tcol] + l + [''] * (La - tcol - len(l))   # '상품 | 기자재 등': 매출유형 칸부터 새로 시작한 줄
            elif TOP.search(l[0]) and prev and TOP.search(prev[0]): full = [l[0]] + [''] * (La - len(l)) + l[1:]   # 새 부문이 시작하는데 가운데 칸이 합쳐진 줄
            elif ts and len(l) <= ts and len(prev) == La: full = (prev[:La - ts - 1] if La - ts - 1 < shut else [''] * (La - ts - 1)) + l + [''] * (ts + 1 - len(l))   # 용도 칸이 윗줄과 합쳐져 품목만 적힌 줄
            elif len(l) - bool(GEO.fullmatch(l[-1])) == 1 and len(prev) == La and GENT.fullmatch(l[0]) and not GENT.fullmatch(prev[La - len(l)]) or len(l) - bool(GEO.fullmatch(l[-1])) == 1 and len(prev) == La and La - len(l) > 0 and prev[La - len(l)] == prev[La - len(l) - 1]:
                k_ = next((k for k in range(La - len(l)) if GENT.fullmatch(prev[k]) or k and prev[k] == prev[k + 1]), 0)   # '제품 | 가, 나, 다' 다음의 '상품', '용역매출': 앞 묶음의 물건이 아니라 새 갈래
                full = (prev[:k_] if k_ < shut else [''] * k_) + [''] * (La - len(l) - k_) + l
            elif prev and len(prev) > len(l):
                sh = len(prev) == La and GEO.fullmatch(prev[-1]) and not GEO.fullmatch(l[-1]) and len(l) < len(prev) - 1; d = len(prev) - len(l) - bool(sh)   # 내수, 수출 칸이 없는 줄은 한 칸 왼쪽
                full = prev[:d] + l if d < shut else [''] * (len(prev) - len(l)) + l   # 소계로 닫힌 묶음은 다음 줄에 잇지 않아요
            else: full = [''] * (La - len(l)) + l
        else: full = l
        amount = x[0] if x else None; p = (pct(v[kp]) if pct(v[kp]) is not None else (num(v[kp]) or [None])[0]) if kp is not None else x and x[1]
        a1 = (num(v[k1]) or [None])[0] if k1 is not None else None
        istot = any(TOT.fullmatch(c) or SUBT.fullmatch(c) for c in l)
        if not istot and intot and all(GEO.fullmatch(c) or not c for c in l): istot = True   # '합계 | 수출' 다음 줄의 '내수'
        intot = istot and (intot or any(GEO.fullmatch(c) for c in l))
        R.append({'l': full, 'own': own, 'a': amount, 'p': p, 'a1': a1, 't': istot, 'q': q, 'w': len(l)})
        if not istot:
            if len(full) == La: shut = 99
            prev = full
        else:
            shut = 0; V_ = [z for z in R if not z['t']]
            geo_ = prev and GEO.fullmatch(prev[-1]) and not (len(R) > 1 and R[-2]['t']) and La > 1   # '수출, 내수, 소계'의 소계는 그 품목의 것
            for d in ([La - 1] if geo_ else []) + list(range(1, La + 1)):   # 이 소계가 어느 깊이의 묶음을 더한 것인가
                g_ = []
                for z in V_[::-1]:
                    if z['l'][:d] != prev[:d]: break
                    g_.append(z)
                if g_ and amount and abs(sum(z['a'] or 0 for z in g_) - amount) <= len(g_) * 1.01: shut = d; break
    if any('수량' in s_(' '.join(r['own'])) for r in R) and any('금액' in s_(' '.join(r['own'])) for r in R):
        # 줄마다 수량과 금액이 번갈아
        R = [{**r, 'l': [c for c in r['l'] if not re.fullmatch(r'금 ?액.*|매출 ?액', c)], 'own': r['own']} for r in R if not re.search('수량', s_(' '.join(r['own'])))]
        for r in R: r['t'] = r['t'] or not r['l']
    R = [r for r in R if r['a'] is not None]
    if not R: return None
    # 합계
    TT = [r for r in R if r['t']]; V = [r for r in R if not r['t']]; u = U.get(unit); T_ = None; how = ''
    if not V: return None
    near = lambda s, t, n: t and abs(s - t) <= max(n * 1.01, abs(t) * 2e-4)
    def fits(V):
        s = sum(r['a'] for r in V)
        for r in TT[::-1]:
            if r['a'] > 0 and near(s, r['a'], len(V)) and (r is TT[-1] or r['a'] >= max(q['a'] for q in TT) * .999): return r['a'], '합'
        if R0:
            for w in ([u] if u else []) + [z for z in U.values() if z != u]:
                if abs(s * w / R0 - 1) < (.006 if w == u or not u else .0012) and (len(V) > 1 or not TT): return s, '매출'
        return None
    f = fits(V)
    if not f and R0:   # 합계 줄 아래에 '중단영업'처럼 합계 밖의 줄이 더 있는 표: 합계가 회사 매출과 맞고, 그 위의 줄을 더하면 합계일 때
        for r in TT:
            V2 = [q for q in R[:R.index(r)] if not q['t']]
            if len(V2) > 1 and near(sum(q['a'] for q in V2), r['a'], len(V2)) and any(abs(r['a'] * w / R0 - 1) < .006 for w in U.values()): V = V2; f = (r['a'], '합'); break
    if not f:   # 이름 없이 끼어 있는 소계를 덜어 보기
        D = set()
        for k in range(len(V)):
            for m in range(2, 16):
                if k - m >= 0 and V[k]['a'] and near(sum(V[z]['a'] for z in range(k - m, k) if z not in D), V[k]['a'], m) and not any(z in D for z in range(k - m, k)): D.add(k); break
                if k + m < len(V) + 0 and V[k]['a'] and near(sum(q['a'] for q in V[k + 1:k + 1 + m]), V[k]['a'], m) and len(V[k]['l']) <= len(V[k + 1]['l']): D.add(k); break
        if D: V2 = [r for k, r in enumerate(V) if k not in D]; f = fits(V2); V = V2 if f else V
    if not f: return None
    t, how = f
    if t <= 0: return None
    k = None
    if R0:
        if not u or abs(t * u / R0 - 1) > .02:   # 단위를 안 적었거나 잘못 적은 표: 회사 매출과 맞는 단위
            w = next((z for z in U.values() if abs(t * z / R0 - 1) < (.0012 if u else .006)), None)   # 단위를 적은 표를 다르게 읽으려면 거의 꼭 맞아야 한다 (콜마홀딩스 3,824억을 382억으로, KPX홀딩스는 앞 해 칸이 열 배로 맞았다)
            if w and w != u: u = w
        if not u: return None
        k = t * u / R0
        if k > 1.6 or k < .004: return None
    elif not u: return None
    if any(r['p'] is not None and abs(r['p']) > 100.5 for r in V): kp = None
    # 원문 비중과 우리 셈이 크게 다르면 칸을 잘못 짚은 것
    X = [(r['p'], r['a'] / t * 100) for r in V if r['p'] is not None and r['a']]
    hun = 100 if X and max(abs(q[0]) for q in X) <= 1.01 else 1
    if kp is not None and X and all(sum(abs(p * hun - q * t / z) > 1.2 for p, q in X) > max(1, .25 * len(X)) for z in {t} | {r['a'] for r in TT if r['a'] > .5 * t}): return None
    t1 = None
    if k1 is not None and all(r['a1'] is not None for r in V):
        s1 = sum(r['a1'] for r in V); t1 = next((r['a1'] for r in TT[::-1] if r['a1'] and near(s1, r['a1'], len(V))), None)
        if t1 is None and how == '매출': t1 = s1
    # 내수, 수출로 나눈 줄은 한 물건으로 모으기
    last = V[-1]; z = R.index(last) + 1; last = None if z + 1 < len(R) and R[z]['t'] and R[z + 1]['t'] and R[z]['a'] != R[z + 1]['a'] and not any(GEO.fullmatch(x) for x in R[z]['own'] + R[z + 1]['own']) else last   # 소계와 합계가 잇달아 나오면 끝줄은 앞 묶음의 것
      # 끝줄의 '기타', '내부거래 제거'는 앞 묶음의 것인지 칸이 합쳐진 것인지 알 수 없어요. 묶음을 안 붙여요
    fst = {r['l'][0] for r in V if len(r['own']) == La}; tops = sum(bool(TOP.search(x)) for x in fst) * 2 >= max(len(fst), 1)
    for r in V:
        c = [x for x in r['own'] if x and not GEO.fullmatch(x)]
        if len(r['own']) < La and c and (re.search(r'조정|제거|내부 ?거래|상계|자체 ?공사|분양 ?공사|중단 ?(?:영업|사업)', c[0]) or tops and re.search(r'부문$|사업부?$|본부$', c[0]) or r is last and re.match(r'기 ?타', c[0])): r['l'] = [''] * (La - ts - 1) + r['own'] + [''] * ts if len(r['own']) == 1 else [''] * (La - len(r['own'])) + r['own']
    ng = sum(any(GEO.fullmatch(c) for c in r['own']) for r in V)   # '해외'가 한 줄뿐이면 그 자체가 품목
    def build(skip):
      out = collections.OrderedDict()
      for r in V:
        r = {**r, 'l': [c for k, c in enumerate(r['l']) if k not in skip or len(r['l']) != La]}; r['l'] = r['l'] if any(r['l']) else r['own']; l = [c for c in r['l'] if c and not DASH.fullmatch(c) and c not in ('"', '〃', '″', '\'\'')]; g = [c for k, c in enumerate(l) if ng < 2 and k == len(l) - 1 or not GEO.fullmatch(c)]; key = tuple(g) or tuple(l)
        if key in out and not (len(g) < len(l) or not g): key = key + (len(out),)
        o = out.setdefault(key, {'l': list(g or l), 'a': 0, 'a1': 0, 'q': []}); o['a'] += r['a']; o['a1'] = None if o['a1'] is None or r['a1'] is None else o['a1'] + r['a1']; o['q'].append(r['q'])
      rows = []
      for o in out.values():
        l = [re.sub(r'^\[([^\[\]]+)\]$', r'\1', re.sub(r'^(?:[-ㆍ·•○●▶]+|\(?\d{1,2}[.)](?!\d))\s*', '', c)) or c for c in o['l']]; l = [c for k_, c in enumerate(l) if k_ == 0 or s_(c) != s_(l[k_ - 1])]; kd = ''
        if len(l) > 1: l = [c for c in l if not re.fullmatch(r'\d{1,2}', c)] or l
        if len(l) > 2:   # 가운데 칸의 '제품', '용역'은 갈래
            ks = [c for c in l[1:-1] if GENK.fullmatch(c)]
            if ks: kd = ks[0]; l = [l[0]] + [c for c in l[1:-1] if c != kd] + l[-1:]
        if not o['a'] and not o['a1']: continue   # 올해도 지난해도 없는 줄
        if not l: return None
        rows.append([', '.join(l[:-1]), l[-1], kd, round(o['a'] * u, 4), round(o['a'] / t * 100, 2), round(o['a1'] * u, 4) if t1 and o['a1'] is not None else None, ' // '.join(o['q'])[:400]])
      if not rows: return None
      if len(rows) > 2 and any(GEO.fullmatch(r[1]) for r in rows) and not all(LAND.match(r[1]) for r in rows) and ng > 1: return None   # 품목 자리에 '내수'만 남은 줄
      if sum(bool(re.match(r'현대자동차|현대차|기아|GM|한국지엠|삼성전자|LG전자|현대모비스|SK하이닉스', r[1])) for r in rows) > 1: return None   # 물건이 아니라 사 간 회사의 이름
      if any(re.fullmatch(r'\(.*\)', x) and not re.search('조정|제거', x) for r in rows for x in (r[0], r[1])) or any(re.fullmatch(r'부 ?문|매 ?출|사 ?업|공 ?통|금 ?액|주 ?\d\)?', r[1]) for r in rows): return None   # 이름이 토막 난 줄
      for r in rows: r[0], r[1] = (c if len(c) <= 60 else c[:57].rstrip(' ,') + '…' for c in r[:2])
      return rows if len({(r[0], r[1], r[2]) for r in rows}) == len(rows) else None
    rows = next((z for q in ([skip] + [skip - {k} for k in sorted(skip, reverse=True)] + [set()] if skip else [set()]) if len(q) < La for z in [build(q)] if z), None)
    if not rows: return None
    return {'y': int(y), 'k': None if k is None else round(k, 4), 't': round(t * u, 2), 't1': round(t1 * u, 2) if t1 else None, 'r': rows, 'how': how, 'h': n_(title)[-80:], 'top': top if 0 < top < 1900 else 0}
def wide(L, i, j, unit, y, R0):
    """사업부가 옆으로 늘어선 표: '구분 | WM | IB | … | 합계' 아래 '영업수익 | …'. 합이 맞고 회사 매출과도 맞을 때만"""
    T = [cells(l) for l in L[i:j]]; h = T[0]; t = next((k for k, c in enumerate(h) if k > 2 and re.fullmatch(r'합 ?계|총 ?계|계|연결|총 ?합계|연결 ?합계', c)), None)
    if not t or any(per(c) for c in h[1:]) or len(set(h)) < len(h) or len(h) - t not in (1, 3): return None
    for r, q in zip(T[1:4], L[i + 1:j]):
        if not re.fullmatch(r'영업 ?수익|매출 ?액|매출|총 ?매출 ?액|수익\(매출액\)|외부 ?매출 ?액', r[0]) or len(r) != len(h) or any(num(c) is None for c in r[1:]): continue
        v = [0] + [num(c)[0] for c in r[1:]]
        if abs(sum(v[1:t]) - v[t]) > len(v) or v[t] <= 0: continue
        S = list(zip(h[1:t], v[1:t])); tot = v[t]
        fit = lambda x: next((z for z in U.values() if R0 and abs(x * z / R0 - 1) < (.006 if U.get(unit, z) == z else .0012)), None if R0 else U.get(unit)); w = fit(tot)
        if not w and len(h) - t == 3 and abs(v[t] + v[t + 1] - v[t + 2]) <= 2: S.append((h[t + 1], v[t + 1])); tot = v[t + 2]; w = fit(tot)   # 합계 | 내부거래조정 | 조정후금액
        if not w or any(re.fullmatch(r'소 ?계|계', c) or LAND.match(c) for c, _ in S): continue
        return {'y': int(y), 'k': round(tot * w / R0, 4) if R0 else None, 't': round(tot * w, 2), 't1': None, 'r': [['', a, '', round(b * w, 4), round(b / tot * 100, 2), None, n_(q)[:400]] for a, b in S if b], 'how': '합', 'h': ''}
SALE_T = re.compile(r'매 ?출|영업 ?수익|판매 ?실적|수익 ?(?:현황|구성|내역)|제품|서비스|영업 ?실적|상품')
NOT_T = re.compile(r'수주|가격|원재료|생산|매입처|시장|점유|매출처|거래처|고객|지역별|채널별|경로|판매 ?조직|손익|재무|경쟁|수출입|연구|인력|설비|소송|계열|종속회사의? ?요약|요약 ?재무')
def scan(sec, y, R0, rank):
    sec = re.sub(r'\n([^|\n\d]{2,20}) \| \1\n(매출|수익) \|', r'\n\1 | \1 \2 |', sec)   # '아이게이밍 | 아이게이밍 / 매출 | 수출': 칸 안에서 줄이 바뀌어 갈래 이름이 떨어진 줄(더블유게임즈)
    sec = re.sub(r'((?:제? ?\d+ ?\(?[당전]*\)? ?기|20\d\d ?(?:년도?|연도)?)[^\n|]{0,8})\n(\([^|\n]{2,22}\)(?= *(?:\| *[^(|\s]|\n|$)))', r'\1 \2', sec)   # 칸 안에서 줄이 바뀐 '2025년 / (제16기)'
    sec = re.sub(r'\n([^|\n]{1,24})\n(\( ?[^|\n]{2,70}\) *\|)', r'\n\1 \2', sec); L = prochk.join(sec); out = []; i = 0; pre = []; unit = None
    while i < len(L):
        if '|' not in L[i]:
            m = UN.search(L[i].replace(' ', '')); unit = m[1] if m else unit if len(L[i]) < 60 and not re.match(r'\s*(?:[가-하]|\(?\d+\)?)[.)]', L[i]) else None
            pre = (pre + [L[i]])[-4:]; i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        a = i; un = unit
        while a < j and re.search(r'단 ?위|기준일|기준 ?:', L[a]) and not re.search(r'\d,\d{3}', L[a]):
            m = UN.search(L[a].replace(' ', '')); un = m[1] if m else un; a += 1
        title = ' '.join(x for x in pre if not re.search(r'단 ?위', x) or len(x) > 40)[-160:]; last = next((x for x in reversed(pre) if x.strip() and not re.match(r'^\W*(?:단 ?위|기준)', x)), '')[-70:]
        hd = ' '.join(L[a:a + 2])
        if j - a >= 2 and not re.search(r'USD|달러|천\$|엔\)|위안|RMB|EUR|유로|CNY|JPY', ' '.join(L[max(0, i - 1):a + 1])):
            if re.search(r'원가|비용', last) and '매출총이익' not in last: i = j; pre = []; unit = None; continue
            hb = re.search(r'매 ?출|금 ?액|영업 ?수익|수익', hd + last)
            if hb and not re.search(r'(?:매출|거래|판매|고객|임차)[처인사](?!업)|지역 ?별|국가 ?별|수출입|고객 ?별', last[-45:]) and not (NOT_T.search(last) and not re.search(r'매 ?출 ?(?:실적|액|현황|유형|에 관한)|제품|서비스|품목', last)):
                r = table(L, a, j, un, title, y, R0) or wide(L, a, j, un, y, R0)
                if r and not (r['k'] and abs(r['k'] - 1) < .012) and (not re.search(r'매 ?출|수 ?익|영업 ?실적|수입', ' '.join(L[a:j]) + last) or re.search(r'자금|조달|운용 ?(?:내역|현황)|유가 ?증권|잔액|투자 ?현황', last)): r = None
                if r: r['s'] = rank; r['sub'] = bool(re.search(r'수주|거래처|매출처|고객명', hd)); r['geo'] = bool(NOT_T.search(last)); out.append(r)
        i = j; pre = []; unit = None
    return out
CHAN = re.compile(r'(?:국내|해외|기타|일반|직접|자체|자사|외부|종합|전문|대형|온 ?/ ?오프라인|의약품|주요)?\s*(?:도 ?매(?:상|업체)?|소 ?매(?:점)?|도[·/, ]?소매|병 ?[·/, ]?의?원|의원|약 ?국|직 ?판|직 ?영 ?점?|직접 ?판매|직접 ?영업|대리점|가맹점|총판|특판|온라인|오프라인|홈 ?쇼핑|T ?V ?홈쇼핑|인터넷 ?쇼핑몰?|쇼핑몰|자사몰|자사 ?몰|백화점|면세점?|할인점|아울렛|복합쇼핑몰|(?:대형 ?)?마트|편의점|이커머스|e-?커머스|방문 ?판매|방판|통신 ?판매|위탁 ?판매|수탁 ?판매|간접 ?판매|B2B|B2C|B2G|B2G2C|고객센터|유통 ?(?:점|밴더|벤더|업체)|의료기상|채널 ?사업|법인 ?영업|팝업|로드 ?샵|로드 ?점|OEM|ODM|Global|Online|Offline)(?: ?(?:영업|판매|매출|채널|경로|외|등|기타))*(?: ?\(.*\))?', re.I)
def chan(R):
    """파는 물건이 아니라 파는 곳(도매, 약국, 온라인)으로 나눈 표인가: 이름이 그런 줄이 물건 이름 줄보다 많고 매출의 절반을 넘을 때 (명인제약, 에이치피오)"""
    G = re.compile(r'기 ?타.*|.*(?:조정|제거|상계|내부).*|수 ?출|해 ?외|국 ?내|내 ?수|임 ?대.*|의약품|합계|환불.*'); Z = [x for x in R if (x[3] or 0) > 0]; nm = lambda x: [q.strip() for q in re.split(r' ?/ ?|, ?', x[1]) if q.strip()]
    hit = [x for x in Z if nm(x) and all(CHAN.fullmatch(q) for q in nm(x)) or G.fullmatch(x[1]) and any(CHAN.fullmatch(c.strip()) for c in str(x[6]).split(' // ')[0].split('|')[1:4])]; own = [x for x in Z if x not in hit and not G.fullmatch(x[1])]
    if len({x[0] for x in Z if x[0]}) > 1: return False   # 사업마다 나눈 표
    return len(hit) > 1 and sum(x[3] for x in hit) > .45 * sum(x[3] for x in Z) and sum(x[3] for x in own) < .25 * sum(x[3] for x in Z)
def lands(R):
    """나라나 지역으로만 나눈 표 (서연이화): 무엇을 파는지가 아니다"""
    Z = [x for x in R if (x[3] or 0) > 0]; hit = [x for x in Z if x[1].endswith(' 매출') and (LAND.match(x[1]) or GEO.fullmatch(x[1][:-3].strip())) or GEO.fullmatch(x[1]) or LAND.fullmatch(x[1])]; return len(hit) > 1 and sum(x[3] for x in hit) > .6 * sum(x[3] for x in Z)
def neat(R):
    """fold 로 읽은 표를 실어도 되나: 이름이 숫자이거나, 묶음과 이름이 같은 줄이 있거나, 물건 대신 법인만 적은 표는 싣지 않는다"""
    return not any(re.fullmatch(r'[\d,.\s%-]+', x[1]) or GEO.fullmatch(x[1]) or re.search(r'차익|평가이익|^\(?\d\d\.\d\d', x[0] + ' ' + x[1]) for x in R) and len({(x[0], x[1], x[2]) for x in R}) == len(R) and sum(bool(re.search(r'\(주\)|㈜|주식회사|\b[A-Z]{4,} [A-Z]{4,}\b|Co\.|Ltd', x[1])) for x in R) < 2 and sum(bool(re.search(r'[가-힣A-Za-z]{2}', x[1])) for x in R) == len(R)
def fold(sec):
    """품목마다 '수출, 내수, 합계' 세 줄로 적은 표를 품목 한 줄로 (동화약품). 앞의 읽는 법이 모두 못 읽은 표에만"""
    L = sec.split('\n'); O = []; i = 0; T3 = re.compile(r'합 ?계|소 ?계|계|총 ?계'); k = 0
    c_ = lambda l: [z.strip() for z in l.split('|')]
    while i < len(L):
        c = c_(L[i]); g = next((j for j, z in enumerate(c[:5]) if GEO.fullmatch(z) and j), None)
        if '|' in L[i] and g is not None and i + 2 < len(L):
            a, b = c_(L[i + 1]), c_(L[i + 2]); m = len(c) - g
            if GEO.fullmatch(a[0] or '-') and T3.fullmatch(b[0] or '-') and len(a) == len(b) == m: O.append(' | '.join(c[:g] + b[1:])); i += 3; k += 1; continue
        j = next((j for j, z in enumerate(c[1:4], 1) if T3.fullmatch(z)), None)
        if '|' in L[i] and k and j and num(c[j + 1] if j + 1 < len(c) else ''): c.pop(j); O.append(' | '.join(c)); i += 1; continue
        O.append(L[i]); i += 1
    return '\n'.join(O) if k > 2 else None
def score(r):
    n = len(r['r']); k = r['k']; full = k is not None and abs(k - 1) < .012; nm = [x[1] for x in r['r']]
    gen = sum(bool(GENK.fullmatch(x) or GEO.fullmatch(x)) for x in nm) / n; land = sum(bool(re.search(r'^(?:국내|해외|한국|미국|중국|일본|유럽|아시아|북미|남미|미주|베트남|기타지역|내수|수출)', x)) for x in nm) / n
    return (full, not r['sub'] and not chan(r['r']), land < .5, gen < .7, r['t1'] is not None, n > 1, -n if n > 25 else 0, round(k or 0, 2), min(n, 12), r['s'])
WAY = re.compile(r'^\W*(?:\(?[\dA-Z가-하]{1,2}[.)]?\)?\s*)?(?:주요 ?)?판매 ?(?:경로|채널|조직 ?및 ?판매 ?경로)(?! ?별)[^|.]{0,24}$'); HEAD = re.compile(r'^\s*(?:\(?\d{1,2}[.)]|[가-하][.)]|[①-⑳]|\([가-하]\)|[■□◆◇]|\[)\s*\S')
def way(sec):
    """'판매경로' 소제목 아래의 글이나 표 (다섯 줄까지). 소제목, 조직 인원 줄은 빼요"""
    L = [n_(l) for q in sec.split('\n') for l in (q if '|' in q else re.sub(r'(?<=[가-힣.)])(?=\[[^\]|\n]{2,20}\])', '\n', q)).split('\n')]   # '소비자[면세점 부문]협력사'처럼 붙은 글은 부문마다 끊어요
    for i, l in enumerate(L):
        if not WAY.match(l) or len(l) > 45: continue
        out = []; org = False
        for q in L[i + 1:i + 18]:
            if re.search(r'수주 ?(?:상황|현황|총액)|단 ?위 ?[:：]|판매 ?(?:방법|전략|조건)(?! ?별)|결제 ?조건|주요 ?매출처', q) and len(q) < 45 and out: break
            if WAY.match(q) and len(q) <= 45: org = False; continue
            if re.search(r'판매 ?조직|조직 ?도|인원|조직 ?구', q[:40]) : org = True
            if org or not q or re.search(r'\.(?:jpg|png|gif)', q) or '|' not in q and len(q) < 14: continue
            if '|' in q and (any(len(c.strip()) > 80 and len(re.findall(r'(?<=[가-힣)\]])- ?(?=[가-힣\[])', c)) > 1 or len(re.findall(r'\d%\)(?=[가-힣A-Z㈜(])', c)) > 1 for c in q.split('|'))):   # 여러 줄이 한 칸에 붙은 표는 읽기 어려워요. 그 앞까지만
                if sum('|' not in o or len(o) > 60 for o in out): break
                return None
            q = re.sub(r'^(?:\(?[\dA-Z가-하]{1,2}[.)]\)?|[-ㆍ·•○●▶])\s*', '', q); out.append(q if len(q) <= 170 else q[:q.rfind(' ', 0, 168)] + ' …')
            if len(out) >= 14 or sum(map(len, out)) > 1100 or '|' not in q and sum('|' not in x for x in out) >= 5: break
        t = ' '.join(out)
        if len(re.findall('[가-힣]', t)) >= 14 and not re.search(r'해당 ?사항 ?(?:이 ?)?없|기재할 ?사항|참고하', t[:120]): return waytidy(out)
    return None
PATH = re.compile(r'판매 ?경로|판 매 경 로|유통 ?경로|^경로$|판매 ?방법|판매 ?방식|수익 ?구조'); AMT_ = re.compile(r'매 ?출 ?액|금 ?액|경로별|품목별 ?매출|부문별 ?매출'); SHR_ = re.compile(r'비 ?[중율]|구성비')
def wayrows(T, unit):
    """판매 경로 표를 '제품 장기재생플랫폼: 대리점/병원 (매출의 23%)' 같은 문장으로. 칸이 안 맞는 표는 버려요"""
    T = [[n_(x) for x in l.split('|')] for l in T]; h = next((i for i, c in enumerate(T[:3]) if any(PATH.search(x) and len(x) < 20 for x in c)), None)
    if h is None: return []
    H = T[h]; pi = next(i for i, x in enumerate(H) if PATH.search(x) and len(x) < 20 and not AMT_.search(x)) if any(PATH.search(x) and len(x) < 20 and not AMT_.search(x) for x in H) else None
    if pi is None: return []
    two = sum(PATH.search(x) is not None and not AMT_.search(x) for x in H) > 1; W = len(H); prev = [''] * pi; out = []; bad = 0
    if len({x for x in H if re.search(r'20\d\d|제 ?\d+ ?기', x)}) > 1: vals = False
    else: vals = True
    for c in T[h + 1:]:
        if re.search(r'환율|^\(?주 ?\d*\)|^※|^\*', c[0]) or not c[0] and len(c) > 1 and re.search('환율', c[1]): break
        if re.fullmatch(r'[\[(<]?(?:합|소|총|누)? ?계[\])>]?|총 ?합 ?계', c[0]) or any(re.fullmatch(r'(?:합|소|총) ?계|계', x) for x in c[:pi]) or re.search(r'매출 ?\(비중', c[0]): continue
        if len(c) > W: return []
        if len(c) < W:   # 앞 칸이 윗줄과 합쳐진 줄
            k = W - len(c)
            if k > pi: continue
            if any(re.match(r'^[\d,.]+(?: ?\(|%|$)', x) and len(x) > 1 for x in c[:pi - k + 1]): continue
            c = prev[:k] + c
        prev = c[:pi]; path = c[pi]
        if len(path) < 2 or not re.search(r'[가-힣A-Za-z]', path) or re.match(r'^[\d,.]+(?:%|\(|$)', path) or re.search(r'매출유형|판매경로|참고|참조', path): continue
        if re.fullmatch(r'(?:국내|해외|내수|수출|수입|국외|국 내|수 출|내 수|제품|상품)(?:[/ㆍ·,및 ]*(?:국내|해외|내수|수출|외|국외))?', path): bad += 1; continue
        lab = [x for x in dict.fromkeys(c[:pi]) if x and x not in ('-', '"', '〃', '″') and len(x) <= 46 and x != path]; sh = ''
        if vals:
            i = next((i for i in range(pi + 1, W) if SHR_.search(H[i]) and not AMT_.search(H[i])), None); m = i is not None and re.fullmatch(r'\(?(\d{1,3}(?:\.\d+)?) ?%?\)?', c[i])
            a = next((i for i in range(pi + 1, W) if AMT_.search(H[i])), None)
            if not m and a is not None: m = re.search(r'\((\d{1,3}(?:\.\d+)?) ?%\)', c[a])
            if m and 0 < float(m[1]) <= 100: sh = f' (매출의 {m[1]}%)'
            elif a is not None and unit and re.fullmatch(r'\d{1,3}(?:,\d{3})+', c[a]): v = float(c[a].replace(',', '')) * unit; sh = f' (매출 {v:,.0f}억 원)' if v >= 10 else f' (매출 {v:.1f}억 원)' if v >= .1 else ''
        path = re.sub(r'\s*(?:→|▷|▶|⇒|->|=>|➔|➡)\s*', ' → ', path); path = path.strip(' →'); path = re.sub(r'(?<=[가-힣)])(?=(?:당사|본사) → )', ' / ', path); out.append((', '.join(lab), path[:110] + ('…' if len(path) > 110 else ''), sh))
    if bad * 3 > len(out) + bad: return []
    if sum(float(m[1]) for *_, x in out for m in [re.search(r'매출의 ([\d.]+)%', x)] if m) > 102: out = [(l, w, x.replace('매출의', '그 묶음 안에서')) for l, w, x in out]   # 수출 안에서, 내수 안에서 따로 100%인 표
    J = collections.OrderedDict()
    for l, w, sh in out: J.setdefault(w if not sh else (l, w), []).append((l, w, sh))
    R = []
    for g in J.values():   # 경로가 같은 줄은 묶어요
        ls = [x[0] for x in g if x[0]]; R.append((' / '.join(dict.fromkeys(ls)) if len(ls) < 4 else ' / '.join(list(dict.fromkeys(ls))[:3]) + ' 등') + (': ' if ls else '') + g[0][1] + g[0][2])
    return R
def waytidy(out):
    """표는 문장으로 바꾸고 단위 줄은 빼요. 남는 것이 없으면 None"""
    if not out: return None
    R = []; T = []; u = None
    for q in [*out, '']:
        if q and re.search(r'단 ?위|기준일', q) and len(q) < 60 and not PATH.search(q): m = re.search(r'(백만 ?원|천 ?원|억 ?원|원)', q); u = {'백만원': 1e-2, '천원': 1e-5, '억원': 1, '원': 1e-8}[m[1].replace(' ', '')] if m else u; continue
        if '|' in q: T.append(q); continue
        if T: R += wayrows(T, u); T = []
        if q and not re.match(r'^(?:판매 ?(?:전략|방법|조건|조직)|첫째|둘째|셋째|넷째|다섯째|※|\(?주 ?\d*\)|\*)', q): R.append(q)
    R = [x for x in dict.fromkeys(R) if len(x) > 5 and not re.fullmatch(r'\[.*\].{0,24}', x)]; n = 0; Z = []
    for x in R[:8]:
        if n + len(x) > 620 and Z: break
        Z.append(x); n += len(x)
    return Z if len(re.findall('[가-힣A-Za-z]', ' '.join(Z))) >= 14 else None
def proof(o):
    """읽은 것과 따로 한 번 더: 줄마다 금액이 그 원문 줄(내수와 수출로 나뉘었으면 같은 칸끼리의 합)에 있나, 모두 더하면 합계인가"""
    if abs(sum(r[3] for r in o['r']) - o['t']) > max(.02 * len(o['r']), o['t'] * 1.5e-3): return False
    for r in o['r']:
        N = [[float(re.sub(r'[^\d.]', '', x)) * (-1 if re.match(r'\s*[(△▲▼▽-]', x) else 1) for x in re.findall(r'(?:^|\|)\s*((?:[△▲▽(-]|\(-\))?\s*[\d,]+(?:\.\d+)?)(?=[^|]*)', re.sub(r'\|\s*[-－–]\s*(?=\||$)', '| 0 ', re.sub(r'\|\s*[-－–]\s*(?=\||$)', '| 0 ', q))) if re.search(r'\d', x)] for q in r[6].split(' // ')]
        if not N or len(r[6]) >= 395 or not all(N): continue
        S = [sum(n[-k] for n in N) for k in range(1, min(map(len, N)) + 1)]
        if not any(abs(v * u - r[3]) <= max(.006, abs(r[3]) * 2e-3) for v in S for u in U.values()): return False
    return True
def read(biz, y, R0):
    C = []
    for t, s in biz.items():
        if t[:2] in ('2.', '4.') and not re.search('위험|파생|영업설비', t): C += scan(s, y, R0, 1 if t[:2] == '4.' else 0)
    G_ = [int(m) for t, s in biz.items() if t[:2] in ('2.', '4.') for l in s.split('\n') if '|' in l and len(re.findall(r'제 ?\d{1,3} ?기', l)) > 1 for m in re.findall(r'제 ?(\d{1,3}) ?기', l)]; now = max(collections.Counter(G_) or [0]) if G_ else 0
    C = [r for r in C if not r.get('top') or not now or r['top'] >= now]   # 지난해만 적은 표(제64기 보고서의 '제63기 | 제62기')
    if not C or not any(r['k'] and abs(r['k'] - 1) < .012 for r in C):
        for t, s in biz.items():
            if t[:2] in ('1.', '7.'): C += [r for r in scan(s, y, R0, -1) if r['k'] and abs(r['k'] - 1) < .006]
    C = [r for r in C if sum(bool(LAND.search(x[1])) for x in r['r']) < .4 * len(r['r'])]   # 나라별로만 나눈 표는 무엇을 파는지 말해 주지 않아요
    if not C: return None
    import prosfix; return prosfix.pick(C, score)
HP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '매출-손.json'); HAND = json.load(open(HP, encoding='utf-8')) if os.path.exists(HP) else {}
def hand(e, biz, y, R0):
    """사람이 원문을 보고 옮긴 표(매출-손.json). 원문 조각이 보고서에 모두 글자 그대로 있고 더해서 합계와 맞을 때만"""
    if not e: return None
    w = lambda v: re.sub(r'\s+', ' ', v); T = w('\n'.join(s for t, s in biz.items() if t[:2] in ('2.', '4.'))); u = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1}[e['un']]
    if not all(w(r[0]) in T for r in e['rows']) or abs(sum(r[4] for r in e['rows']) - e['t']) > 1e-4 * abs(e['t']): return None
    m = lambda v: None if v is None else round(v * u, 2)
    return {'y': int(y), **({'gp': e['gp']} if e.get('gp') else {}), 'k': round(m(e['t']) / R0, 4) if R0 and not e.get('gp') else None, 't': m(e['t']), 't1': m(e['t1']), 'r': [[r[1], r[2], r[3], m(r[4]), round(r[4] / e['t'] * 100, 2), m(r[5]), r[0]] for r in e['rows']]}
FN = re.compile(r'\s*\((?:주|\*)(?: ?\d|,)*\)(?=$|,)')
MON = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1}
def third(biz, y, R0, V, k0):
    """앞의 둘이 못 읽은 표를 prosum 으로. 회사 매출과 맞는 것을 먼저, 없으면 절반 넘게 담은 것 (별도 기준인 표)"""
    if not R0: return None
    C = []
    for t, s in biz.items():
        if t[:2] not in ('2.', '4.'): continue
        for r in prosum.sales(s, protidy.words(V, s)):
            if any(re.search(r'자본금|예수금|차입금|이익잉여금|현금 ?및|유가증권|대출채권', z['q']) for z in r): continue
            J = collections.OrderedDict()
            for z in r:   # 수출과 내수로 나눈 줄은 한 줄로
                y_ = J.setdefault((z['g'], z['i'], z['k'], z['u']), {**z, 'a': 0, 'a1': None, 'q': '', 'os': []}); y_['a'] += z['a']; y_['q'] += ' // ' * bool(y_['q']) + z['q']; y_['os'].append(z['o'])
                if z['a1'] is not None: y_['a1'] = (y_['a1'] or 0) + z['a1']
            if len(r) > 1 and all(z['i'] in ('매출', '제품', '상품') and not z['g'] and not z['o'] for z in r) or any(re.match(r'^\((?!주\)|유\)|재\))|^(?:현지)?내수', z['i']) or re.search(r'[을를] (?:조정|사용|공급)하', z['i']) for z in r): continue
            q_ = list(J.values()); alone = len({(z['g'], z['i'], z['k']) for z in q_}) == 1
            if alone and q_[0]['i'] in ('매출', '상품', '제품'): r = [{**z, 'i': {'내수': '국내 매출', '국내': '국내 매출', '수출': '수출', '해외': '해외 매출', '국외': '해외 매출'}.get(z['o'], z['i']), 'o': ''} for z in r]
            else: r = [{**z, 'o': z['os'][0] if len(z['os']) == 1 and z['i'] == '매출' else ''} for z in q_]
            if len(r) < 2 and r[0]['i'] in ('매출', '상품', '제품'): continue
            u = MON[r[0]['un']]; S = sum(z['a'] for z in r); k = S * u / R0
            if S <= 0 or len(r) < 2 and k < .97 or not (.5 <= k <= 1.35) or k <= k0 + .1 or sum(z['i'].endswith(' 매출') for z in r) * 2 > len(r) and k < .97: continue
            P1 = [z['a1'] for z in r if z['a1'] is not None]; m = lambda v: None if v is None else round(v * u, 2)
            if r[0]['ent'] and abs(k - 1) > .05: continue   # '[자회사㈜]' 아래의 표: 그 회사만의 매출
            C.append((abs(k - 1) < .012, not r[0]['dup'] and not any(re.match(r'^매출', z['i']) for z in r), sum(not z['i'].endswith(' 매출') for z in r) > 0, -abs(k - 1), min(len(r), 14), {'y': int(y), 'k': round(k, 4), 't': m(S), 't1': m(sum(P1)) if len(P1) >= .7 * len(r) else None, 'r': [[FN.sub('', z['g']), FN.sub('', z['i']) + (f" ({z['o']})" if z['o'] else ''), z['k'], m(z['a']), round(z['a'] / S * 100, 2), m(z['a1']), z['q'][:300]] for z in r]}))
    return max(C, key=lambda c: c[:5])[5] if C else None
CUSTN = re.compile(r'[A-Z] ?(?:사|社)(?: ?등)?')
def gross(Z):
    """회사끼리 사고판 것을 빼는 줄이 있는 표: 회사는 빼기 전 합계로 비중을 적는데 앱은 뺀 뒤 합계로 나눠 28.9%를 36.9%라고 말했다(지엠비코리아, 동국홀딩스 31.0%를 97.1%). 빼기 전 합계로 나눈 값이 원문 줄에 적힌 비중과 맞으면(금액의 80%) 그 바탕으로 바꾸고 gr 1"""
    R = Z.get('r') or []
    if Z.get('gp') or not any((x[3] or 0) < 0 for x in R): return 0
    G = sum(x[3] for x in R if (x[3] or 0) > 0); N = [round((x[3] or 0) / G * 100, 2) for x in R]; hit = 0
    def seen(x, p):
        t = 0; Q = str(x[6]).split(' // ')
        for q in Q:
            c = [z.strip() for z in q.split('|')]; v = []
            for z in c:
                m = re.fullmatch(r'\(?(\d{1,3}(?:\.\d+)?) ?(%?)\)?|.*\((\d{1,3}(?:\.\d+)?) ?%\).*', z)
                if m and (m[2] or m[3] or '.' in (m[1] or '')): v.append(float(m[1] or m[3]))
            if len(Q) == 1: return any(abs(a - p) <= (.15 if a % 1 else .75) for a in v)
            if not v: return False
            t += v[0]
        return abs(t - p) <= .3
    for x, p in zip(R, N):
        if x[3] > 0 and seen(x, p): hit += x[3]
    if hit < .8 * G or max(abs(p - x[4]) for p, x in zip(N, R) if x[3] > 0) <= .5: return 0
    for p, x in zip(N, R): x[4] = p
    Z['gr'] = 1; return 1
def stopped(Z, R0=None):
    """'중단사업부문' 묶음의 줄은 계속하는 사업이 아니다 (아이톡시 픽업 트럭): 빼고 다시 나눈다"""
    R = [x for x in Z['r'] if (x[3] or 0) <= 0 or re.search('조정|제거|차감|상계', x[0] + x[1]) or not re.search(r'중단 ?(?:사업|영업|부문)', x[0] + x[1])]
    if len(R) == len(Z['r']): return 0
    if not R or sum(x[3] for x in R) <= 0: Z['r'] = []; return 1
    t = sum(x[3] for x in R)
    if R0 and t / R0 < .9 and abs((Z.get('t') or 0) / R0 - 1) < .05: return 0   # 받은 매출이 중단 사업을 넣은 숫자면 그대로 둔다 (동진쎄미켐)
    Z['r'] = R; Z['t'] = round(t, 2); Z['t1'] = round(sum(x[5] or 0 for x in R), 2) if Z.get('t1') is not None else None; Z['k'] = round(t / R0, 4) if R0 else Z.get('k')
    for x in R: x[4] = round(x[3] / t * 100, 2)
    return 1
def whole(R, b):
    """fold 로 만든 줄의 원문을 보고서에 있는 줄로 되돌린다: 금액이 든 '합 계' 줄과 품목 이름이 든 윗줄"""
    L = [l for t, s in b.items() if t[:2] in ('2.', '4.') for l in s.split('\n')]; D = {}
    for i, l in enumerate(L):
        if i > 1 and re.match(r'(?:합 ?계|소 ?계|계) *\|', l): D.setdefault(re.sub(r'\s', '', l.split('|', 1)[1]), []).append(L[i - 2].strip() + ' // ' + l.strip())
    out = []
    for x in R:
        c = [z.strip() for z in x[6].split('|')]; q = next((D[k][0] for j in range(1, len(c)) for k in [re.sub(r'\s', '', '|'.join(c[j:]))] if k in D and re.sub(r'\s', '', c[j - 1]) in re.sub(r'\s', '', D[k][0])), None); out.append([*x[:6], q or x[6]])
    return out
def uncust(r):
    """품목 자리에 고객을 가린 이름('D사 등')만 든 줄: 같은 줄의 다른 글 칸으로 바꾼다 (코스메카코리아). 바꾸면 이름이 겹치는 표는 그대로 둔다"""
    R = r.get('r') or []; new = []
    for x in R:
        c = [z.strip() for z in str(x[6] or '').split(' // ')[0].split('|')] if CUSTN.fullmatch(x[1] or '') else []; t = next((z for z in c if len(z) > 2 and re.search('[가-힣]', z) and not CUSTN.fullmatch(z) and not re.search(r'\d{2}|^(?:제 ?품|상 ?품|용 ?역|기 ?타|국 ?내|해 ?외|내 ?수|수 ?출|임 ?대)$', z) and z != x[0]), None); new.append(t or x[1])
    if any(CUSTN.fullmatch(x[1] or '') for x in R) and len({(x[0], n, x[2]) for x, n in zip(R, new)}) == len(R):
        for x, n in zip(R, new): x[1] = n
def oldcol(Z, biz):
    """고른 칸의 머리가 앞 해면 참. 다보링크는 2024년 625억이 2025년 매출과 우연히 맞아 2025년으로 실렸다. 머리와 칸 수가 딱 나뉠 때만 말한다"""
    if not Z or not Z.get('r'): return False
    x = max(Z['r'], key=lambda z: z[3] or 0); Q = str(x[6]).split(' // '); cut = lambda q: [c.strip() for c in q.split('|')]; R = [cut(q) for q in Q[:-1] if len(str(x[6])) >= 400] or [cut(q) for q in Q]
    v = lambda c: (lambda m: float(m[0].replace(',', '')) if m else 0)(re.match(r'\d[\d,]*(?:\.\d+)?', re.sub(r'^\W+', '', c)))
    if not x[3]: return False
    hit = [a for a in range(max(map(len, R))) if any(abs(sum(v(c[-1 - a]) for c in R if len(c) > a) * u / x[3] - 1) < .0015 for u in U.values())]
    key = lambda z: next((int(m[1]) for g in (r'20(\d\d)', r'제 ?(\d{1,2}) ?(?:\(.{0,2}\))? ?기') for m in [re.search(g, z)] if m), None); got = set()
    for t, s in biz.items():
        L = s.split('\n'); i = next((i for i, l in enumerate(L) if s_(l) == s_(Q[0])), None)
        if i is None or not hit: continue
        j = i
        while j > 0 and '|' in L[j - 1] and i - j < 80: j -= 1
        if re.search(r'외부 ?고객과의 거래|10 ?% ?이상을? ?차지하는 (?:외부 ?)?고객', ' '.join(L[max(0, j - 3):j])[-220:]): return True   # 물건이 아니라 큰 고객의 표 (네이처셀)
        for l in L[j:i]:
            c = cut(l); w = [(k, key(z)) for k, z in enumerate(c) if len(z) < 40 and key(z) is not None]
            if any(re.search(r'\d,\d{3}', z) for z in c): break
            if len(w) < 2: continue
            K = [b for _, b in w]; first = next((k for k, z in enumerate(R[0]) if re.fullmatch(r'\W*[\d,.]*\d[\d,.]*\s*%?\W*(?:\([^)]*\))?|-', z) and not re.fullmatch(r'(?:19|20)\d\d ?\. ?\d{1,2}(?: ?\. ?\d{1,2})?\.?', z)), None)
            if len({bool(re.search(r'20\d\d', c[k])) for k, _ in w}) > 1: return False
            if len(set(K)) < len(K) or K not in (sorted(K), sorted(K, reverse=True)) or [k for k, _ in w] != list(range(w[0][0], w[0][0] + len(w))) or first is None or R[0][first] == '-': return False
            n = len(R[0]) - first - (len(c) - 1 - w[-1][0])
            if n <= 0 or n % len(w): return False
            got |= {K[(len(R[0]) - 1 - a - first) // (n // len(w))] == max(K) for a in hit if 0 <= len(R[0]) - 1 - a - first < n}; break
    return bool(got) and True not in got
def main(src, dst):
    import prosale2, prosfix; global prosum, protidy
    import prosum, protidy; V = protidy.vocab([s for f in sorted(os.listdir(src))[::4] for x in [json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8'))] for y in [max([k for k, r in x['reports'].items() if r.get('biz')] or [''])] if y for t, s in x['reports'][y]['biz'].items() if t[:2] in ('2.', '4.')])
    H = os.path.dirname(os.path.abspath(__file__)); REV = prochk.revenue(os.path.join(H, os.environ.get('PROKR', '../public/prokr.js'))); O = {}; OLD = []; n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); b = x['reports'][y]['biz']; R0 = REV(f[:6], y[:4]); R0 = R0 and R0 / 1e8; o = {}; n['보고서'] += 1
        r = read(b, y[:4], R0)
        if r and not proof(r): n['다시 재서 버린 표'] += 1; r = None
        if not r or (r['k'] or 1) < .5:   # 못 읽었거나 회사 매출의 절반이 안 되는 표뿐이면, 회사 매출과 꼭 맞는 칸을 한 번 더 찾아요
            r2 = prosale2.read(b, y[:4], R0) or (not r and prosale2.broker(b, y[:4]) or None); n['두 번째 읽는 법'] += bool(r2); r = r2 or r
        if r and chan(r['r']):   # 파는 곳으로 나눈 표: 물건으로 나눈 표가 있으면 그것을
            for g in (lambda: prosale2.read(b, y[:4], R0), lambda: third(b, y[:4], R0, V, 0)):
                r2 = g()
                if r2 and r2.get('k') and abs(r2['k'] - 1) < .012 and not chan(r2['r']) and proof(r2) and sum(bool(GENK.fullmatch(x[1]) or GEO.fullmatch(x[1]) or LAND.search(x[1]) or x[1].endswith(' 매출')) for x in r2['r']) < .5 * len(r2['r']): r = r2; n['파는 곳 대신 물건으로 나눈 표'] += 1; break
        if r: o['sold'] = {k: r[k] for k in ('y', 'k', 't', 't1', 'r', 'gp') if k in r}; n['표'] += 1; n['회사 매출과 같은 표'] += bool(r['k'] and abs(r['k'] - 1) < .012); n['앞 해도'] += bool(r['t1'])
        if not r or (r['k'] or 1) < .5:
            r3 = third(b, y[:4], R0, V, (r or {}).get('k') or 0)
            if r3: o['sold'] = r3; n['셋째 읽는 법'] += 1
        z9 = o.get('sold')
        if not z9 or z9.get('k') is None or z9['k'] < .97 and not z9.get('gp'):   # 품목마다 수출, 내수, 합계 세 줄인 표
            b3 = {t: (t[:2] in ('2.', '4.') and fold(s)) or s for t, s in b.items()}
            if b3 != b:
                r2 = next((q for q in (read(b3, y[:4], R0), prosale2.read(b3, y[:4], R0)) if q and q.get('k') and abs(q['k'] - 1) < .012 and not chan(q['r']) and neat(q['r'])), None)
                if r2: o['sold'] = {**{k: r2[k] for k in ('y', 'k', 't', 't1') if k in r2}, 'r': whole(r2['r'], b)}; n['세 줄을 한 줄로 읽은 표'] += 1
        h = hand(HAND.get(f[:6]), b, y[:4], R0)
        if h: o['sold'] = h; n['손으로 옮긴 표'] += 1
        w = next((w for t, s in b.items() if t[:2] == '4.' for w in [way(s)] if w), None)
        if w: o['way'] = w; n['판매경로'] += 1
        if o.get('sold') and not h and oldcol(o['sold'], b): n['앞 해 칸이나 고객 표라 버린 표'] += 1; OLD.append(f[:6]); del o['sold']
        if o.get('sold'): uncust(o['sold'])
        if o.get('sold'):
            n['중단한 사업을 뺀 표'] += stopped(o['sold'], R0); n['회사가 적은 비중을 쓴 표'] += gross(o['sold'])
            if not o['sold']['r']: del o['sold']
        if o.get('sold') and not o['sold'].get('gp'): n['이름을 고친 줄'] += prosfix.tidy(o['sold'], prosfix.words([s for t, s in b.items() if t[:2] in ('2.', '3.', '4.')]))
        if o.get('sold') and chan(o['sold']['r']): o['sold']['ch'] = 1; n['파는 곳으로 나눈 표'] += 1
        elif o.get('sold') and lands(o['sold']['r']): o['sold']['ch'] = 2; n['지역으로 나눈 표'] += 1
        if o: O[f[:6]] = o
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n), '버린 표', *OLD[:30])
if __name__ == '__main__': main(*sys.argv[1:3])
