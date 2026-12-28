#!/usr/bin/env python3
"""사업보고서 '3. 원재료'에서 무엇을, 얼마나, 어디서 사 오는지 규칙으로 읽어요 (AI 없음).
쓰기: python3 probuy.py <보고서 폴더> <deal.json.gz> <나갈 파일.json.gz>
합쳐진 칸 때문에 짧아진 줄은 오른쪽부터 맞추고, 칸의 모양(숫자, %)이 다르면 버려요. ok: 1 = 금액과 비중이 서로 맞음, 0 = 견줄 것이 없음, -1 = 서로 안 맞음"""
import collections, gzip, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk, protbl, proscope, prostuff, protidy, prosum
from procust import LAW, Known, clean, good, norm, pieces
SUP = re.compile(r'매입 ?처|구입 ?처|구매 ?처|조달 ?처|공급 ?처|공급 ?업체|공급 ?사|공급 ?선|매입 ?거래처|구입 ?업체|^거래 ?처 ?명?$'); SUPNO = re.compile(r'관계|여부|특이|안정|현황|비중|비율|금액')
ITEM = re.compile(r'품 ?목|원 ?재 ?료|원 ?부 ?재 ?료|품 ?명|자재|재료명|상품명|매입 ?품'); KIND = re.compile(r'매입 ?유형|^유 ?형|^구 ?분'); SEG = re.compile(r'부 ?문|부 ?분|사 ?업|회 ?사|법 ?인|제 ?품'); USE = re.compile(r'용 ?도|생산 ?(?:품 ?목|제 ?품)|적용 ?제 ?품'); PCT = re.compile(r'비 ?중|비 ?율|구성비|점유|\(%\)|^%$'); AMT = re.compile(r'매입 ?액|금 ?액|매입 ?금액|구입 ?액|투입 ?액|사용 ?액'); YR = re.compile(r'20\d\d|제? ?\d+ ?\(?당?\)? ?기|당 ?기|당기')
SUM = re.compile(r'^총 ?(?:매입|구입|구매)|^[\[<(]?(?:합|총|소) ?[계計]|^(?:合|總|小)?計$|^(?:총|소|합|누|중|부문)? ?계$|^합 ?계|^총 ?합|^총 ?계|^소 ?계|^계 ?\(|합계$|소계$|총 ?계$|(?:품|재료|자재|비|외|타|문|사업|공장|법인|팀) ?계$')
NOSUP = re.compile(r'^(?:국내외?|해외|수입|다수|업체|기타|자체|내부|직접|특수|관계|없음|해당|당사|협력|외주|대리점|상사|현지|국내 ?업체|농가|산지|시장|일반|개인|제조사|공개|비공개|미공개|거래처|주요|중국|일본|미국|독일|베트남|유럽|한국|대만|인도|호주|브라질|태국|영국|프랑스|스위스|이탈리아|인도네시아|말레이시아)(?:$|[\s,(/·]|산$|등|업체|외|현지|회사)|업체$|농가$|회사$|^주 ?\d|^\(?\*|^[-\d.,% ]+$|생산|제조$|원재료|부재료|상품|\d{4}')
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
ORG = re.compile(r'^(?:달러|외화|원화|USD|US\$|국 ?내|수 ?입|국 ?외|해 ?외|내 ?수|국내산|수입산|외산|국산)$'); OGEN = re.compile(r'류$|관계|공용품|(?-i:^[A-Z][가-힣]{2,3}$)|\(주\) (?=\S{3})|[A-Za-z]기$|\s\d$|^\w?\d사$|^B2B|^and\b|^(?:LED|LENS|SCREW|SPIRIT|POWER|IC|PCB|FET|CABLE|FILM|PANEL|LCD|MOTOR|SENSOR|TUBE|BOX|PET|PP|PE|ABS)$|^(?:카타르|사우디|오만|캐나다|칠레|페루|스페인|덴마크|네덜란드|벨기에|싱가폴|싱가포르|홍콩|터키|러시아|인도|멕시코|오스트리아|스웨덴|노르웨이|핀란드|뉴질랜드)$|\s계$|^etc|^건재$|[가-힣]O|O[가-힣]|\*|(?-i:[a-z]{3}[A-Z]{4})|법인.+법인|^(.{3,})\1$|\bIC\b|suppliers?$|traders?$|recycler|packline|수입품|직수입|직거래|(?:연료|원단|콘트롤러|베젤|기판|필름|강판|부품|자재|약품|장비|설비|포장재|용기)$|구매대행|내부조달|출판사|기공소', re.I)
def num(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'([\d,]+(?:\.\d+)?)(?:원|천원|백만원)?', s); return float(m[1].replace(',', '')) if m and re.search(r'\d', s) else None
def pct(s, bare=True):
    s = re.sub(r'^(\(?\s*\d{1,3}),(\d{1,2}\s*%?\s*\)?)$', r'\1.\2', s.strip())   # 84,46 처럼 점 자리에 쉼표
    m = re.fullmatch(r'\(?\s*(\d{1,3}(?:\.\d+)?)\s*(%?)\s*\)?', s.strip()); return float(m[1]) if m and (m[2] or bare) and float(m[1]) <= 100 else None
both = lambda s: re.fullmatch(r'([\d,]+(?:\.\d+)?)\s*[(\[/]\s*(\d{1,3}(?:\.\d+)?)\s*%?\s*[)\]]?', s.strip())
def when(h):   # 머리 칸의 해
    m = re.search(r'20\d\d', h)
    if m: return int(m[0])
    m = re.search(r'(\d+) ?\(?당?\)? ?기', h); return int(m[1]) if m else (9999 if '당' in h else None)
def heads(R):
    """머리 줄들을 한 줄로: 각 칸의 이름"""
    k = 0
    while k < min(len(R), 4) and not any(num(c) is not None and not re.fullmatch(r'20\d\d', c.strip()) or both(c) or re.fullmatch(r'[\d.]+ ?%', c.strip()) for c in R[k]) and any(ITEM.search(c) or PCT.search(c) or AMT.search(c) or SUP.search(c) or YR.search(c) or KIND.search(c) for c in R[k]):
        if k and not any(PCT.search(c) or AMT.search(c) or YR.search(c) for c in R[k]) : break
        k += 1
    if not k: return None, 0
    W = collections.Counter(len(r) for r in R[k:]).most_common(); top = max(len(r) for r in R[k:]) if R[k:] else 0; h = [n_(c) for c in R[0]]
    y0 = [i for i, c in enumerate(h) if YR.search(c)]
    if k >= 2 and (len(R[1]) != len(h) or y0 and y0[0] > 0 and len(R[1]) % len(y0) == 0 and top == y0[0] + len(R[1]) > len(h)):   # 둘째 줄은 해마다 (매입액, 비율)
        ty = any(re.search(r'당 ?기', c) for c in h); y = [i for i, c in enumerate(h) if YR.search(c) or ty and re.search(r'^전+ ?기', c)]
        if y and len(R[1]) % len(y) == 0 and y == list(range(y[0], y[0] + len(y))): q = len(R[1]) // len(y); sub = [n_(c) for c in R[1]]; h = h[:y[0]] + [h[y[a // q]] + ' ' + sub[a] for a in range(len(sub))] + h[y[-1] + 1:]
        elif y and len(R[1]) == len(y): h = [c if i not in y else c + ' ' + R[1][y.index(i)] for i, c in enumerate(h)]
        else: return None, 0
    elif k >= 2: h = [a if a == n_(b) else a + ' ' + n_(b) for a, b in zip(h, R[1])]
    return h, k
LAND = re.compile(r'^(?:카타르|아랍에미[리레]이?트|UAE|쿠웨이트|캐나다|사우디(?:아라비아)?|오만|이라크|이란|칠레|페루|스페인|덴마크|네덜란드|벨기에|싱가포르|홍콩|터키|튀르키예|러시아|멕시코|오스트리아|스웨덴|노르웨이|핀란드|뉴질랜드|남아공|나이지리아|앙골라|알제리|호주|미국|중국|일본|독일|베트남|인도|태국|브라질|동남아|유럽|기타 ?국가)(?:$|[\s,/·])')
KN = None
ORGN = re.compile(r'㈜|\(주\)|주식회사|Inc|Ltd|LLC|Sp\. ?[Zz] ?o\.? ?o|GmbH|S\.A\.|Corp\b'); DITTO = re.compile(r'[″"〃〞”\'′]+|상동|동상|위와 ?같음')
NUMY = lambda c: num(c) is not None or pct(c) is not None or bool(both(c))
def tell(I, skip, lead):
    """이름이 똑같은 줄(설비마다 '기타')은 안 쓴 칸 가운데 줄을 갈라 주는 칸을 찾아 묶음 이름으로 붙여요"""
    K = collections.defaultdict(list); [K[(z['g'], z['k'], z['i'], z['u'], z['o'], tuple(z['s']))].append(z) for z in I if z.get('row')]
    if not any(len(v) > 1 for v in K.values()): return
    W = min(len(z['row']) for v in K.values() for z in v); best = None
    for c in range(W):
        if c in skip: continue
        V = [z['row'][c] for v in K.values() for z in v]
        if any(NUMY(q) or len(q) > 40 or SUM.search(q) for q in V) or not any(V): continue
        gn = sum(len({z['row'][c] for z in v}) - 1 for v in K.values())
        if gn and (best is None or gn > best[0]): best = (gn, c)
    if not best: return
    for v in K.values():
        for z in v:
            q = z['row'][best[1]]
            if not q or q == '-' or q in (z['i'], z['k'], z['g'], z['u']) or ORG.match(q) or re.search(r'거래$|^특수 ?관계', q): continue
            if best[1] < lead: z['g'] = f"{z['g']}, {q}" if z['g'] else q
            elif len(v) > 1 and ORGN.search(q) and not z['s'] and good(clean(q)) == 1: z['s'] = [clean(q)]
            elif len(v) > 1: z['i'] = f"{z['i']}, {q}"   # 사 온 곳이 A사, B사처럼 가려진 줄
caption = prochk.caption
BIZ_ = re.compile(r'(?:사업|부문|사업부|본부)$')
MIB = re.compile(r'^(?:당기 ?|\d+년 ?|(?:주요 ?)?원 ?재 ?료 ?)?(?:매 ?입 ?(?:금 ?)?액|구 ?입 ?(?:금 ?)?액)(?: ?\(.*\))?$')
def widen(R):
    """'매입액(비율)' 한 칸 아래에 금액과 비율이 두 칸인 표, 둘째 머리가 '금액 | 비율' 뿐인 표를 두 칸으로 펴요"""
    h = [n_(c) for c in R[0]]; a = next((i for i, c in enumerate(h) if MIB.match(c)), None)
    if a is None or len(R) < 3 or any(PCT.search(c) for i, c in enumerate(h) if i != a): return R
    two = [n_(c) for c in R[1]]; wide = h[:a] + ['매입액', '비율'] + h[a + 1:]
    if len(two) == 2 and (AMT.search(two[0]) or re.fullmatch(r'(?:제? ?\d{1,3} ?기|20\d\d ?년?도?)(?: ?\(.*\))?', two[0])) and PCT.search(two[1]): return [wide, wide] + R[2:]
    if len(two) == 1 and re.search(r'20\d\d|\d{2}\.|기', two[0]) and num(two[0]) is None: return [R[0], R[0]] + R[2:]
    B = [r for r in R[1:] if len(r) == len(h) + 1]
    if B and sum(num(r[a]) is not None and bool(re.fullmatch(r'\(?[\d.]+ ?%?\)?', r[a + 1].strip())) for r in B) >= max(1, len(B) * .6) and max(len(r) for r in R) == len(h) + 1: return [wide] + R[1:]
    return R
HCO = re.compile(r'^\W*(?:\d+|[가-하])?\W*(?:주요 ?)?(?:지배|종속|연결 ?종속|자) ?(?:회사|기업)\s*[:：]?\s*\(?((?:\(주\)|㈜|주식회사)? ?[가-힣A-Za-z0-9&. ]{2,30}?(?:\(주\)|㈜)?)\)?$')
FIRMC = re.compile(r'^(?!.*(?:매입|관계|구매|거래)).*(?:회사|법인)')
def table(R, pre, unit, tp=''):
    R = widen(R); h, k = heads(R)
    if not h or len(h) < 2 or k >= len(R): return []
    big = [r for r in R[k:] if len(r) == len(h) + 1]; o = next((i for r in big for i, c in enumerate(r) if ORG.match(n_(c))), None)
    if o: h = h[:o] + ['국내수입'] + h[o:]   # 머리에 없는 국내/수입 칸
    H = ' '.join(h)
    if re.search(r'단 ?가|가격|시세|예상|미결제|약정|파생|집행|계약 ?금액|생산 ?능력|가동|취득|투자|면적|장부|인원|판매|매출(?!원)|재고|기초|기말|수량|톤\)|kg|KG|제조 ?원가 ?대비', H + ('' if tp == 'A' and AMT.search(H) else ' ' + pre[-60:])) and not (any(SUP.search(c) for c in h) and AMT.search(H)): return []
    if re.search(r'생산 ?실적|생산 ?능력|수송 ?실적|매출 ?실적|판매 ?실적|공급 ?실적|여객|화물', pre[-60:] + ' ' + ' '.join(c for q in R[k:k + 6] for c in q[:3])) and not re.search(r'매입|구입|구매|원 ?재 ?료', H + ' ' + pre[-60:]): return []   # 생산실적이나 수송 표
    one = tp == 'P' and not AMT.search(H) and not PCT.search(H)   # 한 개 값을 적은 표: 산 금액이 아니에요. 매입처 이름만 읽어요
    if tp == 'F' and not re.search(r'매입|구입|구매|비 ?[중율]|원 ?재 ?료', H): return []
    if one and not any(SUP.search(c) for c in h): return []
    nb = next((i for i, c in enumerate(h) if re.search(r'^비 ?고$', c) and i >= len(h) - 2), None)
    if nb is not None and KN and not any(SUP.search(c) and not SUPNO.search(c) for c in h) and re.search(r'매입|구입|구매|원 ?재 ?료', H + ' ' + pre[-160:]):   # '비고' 칸에 매입처를 적은 표: 'GS칼텍스, SK인천석유화학 외'
        V = [n_(r[nb - len(h)]) for r in R[k:] if len(r) >= len(h) - nb]; V = [c for c in V if c not in ('', '-') and not NUMY(c)]; w = [any(KN.why(clean(q))[:2] in ('co', 'la', 'de') and good(clean(q)) == 1 for q in pieces(c)) and not re.search(r'습니다|기준|관계(?!인|자)|합계|거래|매출', c) or bool(re.fullmatch(r'[^\d%]{2,40}?\s*(?:외|外)(?: ?\d+ ?(?:개 ?)?(?:사|社|곳)?)?', c)) and not NOSUP.search(c) and good(clean(c.split(',')[0])) == 1 or bool(re.fullmatch(r'[^\d%]{3,60}?(?:금속|산업|전자|화학|상사|물산|제지|정밀|테크|메탈|시스템|전기|제강|스틸|철강)(?: ?등)?', c)) for c in V]
        w_ = re.search(r'(?:매 ?입|구 ?입|구매) ?처', pre[-160:]) and V and sum(good(clean(pieces(c)[0])) == 1 and not NOSUP.search(c) for c in V) >= len(V) * .8   # 바로 위 글이 '주요 구입처는 다음과 같습니다' 라고 한 표
        if V and (sum(w) * 2 >= len(V) or w_): h = [*h]; h[nb] = '매입처'
    W = len(h); F = lambda rx, no=None: [i for i, c in enumerate(h) if rx.search(c) and not (no and no.search(c))]
    sup = F(SUP, SUPNO)[:1]; am = [i for i in F(AMT) if i not in sup and not (PCT.search(h[i]) and not AMT.search(re.sub(r'\(.*?\)', '', h[i])))]; pc = [i for i in F(PCT, prochk.CHG) if i not in am and i not in sup]
    if not am: am = [i for i in F(YR) if i not in pc] if re.search(r'매입|구입|구매', pre[-80:] + H) and unit else []
    if one: am = []
    def newest(I):
        w = [(when(h[i]) or 0, -i) for i in I]; return -max(w)[1] if I else None
    a, p = newest(am), newest(pc)
    if p is not None and a is not None and when(h[a]) and when(h[p]) and when(h[a]) != when(h[p]): p = None
    use = F(USE); it = [i for i in F(ITEM, USE) if i not in sup and i not in am and i not in pc and not KIND.search(h[i])]; raw = [i for i in it if re.fullmatch(r'(?:주요 ?)?원 ?재 ?료 ?(?:명|품목)?', h[i])]; it = it[-1:] if len(it) == 2 and h[it[0]] == h[it[1]] else raw[:1] if raw and sup and len(it) > 1 and re.search(r'^(?:제 ?품 ?)?품 ?목', h[it[0]]) and raw[0] > sup[0] else it[-1:] if len(it) > 1 and re.search(r'제품|부문', h[it[0]]) else it[:1]
    two = [i for i in F(ITEM, USE) if i not in sup and i not in am and i not in pc]
    KD0 = None
    if len(two) > 1 and it == two[:1] and two[1] == two[0] + 1 and re.fullmatch(r'원 ?부? ?재 ?료|부 ?재 ?료|상 ?품|제 ?품', n_(R[k][it[0]]) if len(R[k]) == W else ''): it, KD0 = two[1:2], two[:1]   # '품목 | 품명'에서 품목 칸에는 갈래만 적힘
    kd = F(KIND)[:1] or KD0 or []; it = it or kd
    if not it or (a is None and p is None and not sup): return []
    dup = [i for i in F(ITEM, USE) if i < it[0] and h[i] == h[it[0]]]; seg = dup[:1] or [i for i in F(SEG, re.compile(r'년 ?도|기 ?간|연 ?도')) if i < it[0] and i not in kd][:1]; yc = [i for i in F(re.compile(r'년 ?도|기 ?간|연 ?도')) if i < it[0]][:1]; left = min([x for x in am + pc] or [W]); out, prev = [], [''] * W
    YC = [i for i in F(YR) if i not in sup and i not in pc and i not in it]
    was = kin = big_ = False; rest, skip, cuts = [], 0, []   # 못 읽은 줄, 일부러 뺀 줄(인건비 따위)의 금액
    def amt(r):
        """합쳐진 칸 때문에 짧은 줄도 오른쪽 끝에서 세면 금액 칸이 어디인지 알아요"""
        if a is None or len(r) < W - a: return None
        c = r[a - W]; m = both(c) or re.match(r'([\d,]+(?:\.\d+)?)\s*\((?:US)?[$A-Z]', c); return float(m[1].replace(',', '')) if m else num(c)
    for x, r in enumerate(R[k:]):
        r = [n_(c) for c in r]; tot = any(SUM.search(c.replace(' ', '')) for c in r[:3]) or bool(was and len(r) > 1 and ORG.match(r[0]) and (NUMY(r[1]) or r[1] in ('', '-') or re.match(r'[\d,]+ ?\(', r[1]))) or bool(was and kin and len(r) == kin - 1 and r[0] and not NUMY(r[0]) and NUMY(r[1])); kin = kin if not tot else len(r) if len(r) > 2 and not NUMY(r[1]) and r[1] not in ('', '-') and not SUM.search(r[1].replace(' ', '')) else 0; big_ = (bool(re.search(r'(?:합|총) ?계', ' '.join(r[:2]))) if tot else big_ and len(r) < W); was = tot   # 합계 줄 아래 딸린 '수입'도 합계
        if len(r) == W + 1 and seg and seg[0] == 0 and re.fullmatch(r'기 ?타', r[0]) and not NUMY(r[1]): r = [r[1]] + r[2:]   # '기타 | 제약 | ...'처럼 묶음 이름이 두 칸인 줄
        if len(r) > W: rest.append((x, r)); continue   # 머리보다 칸이 많은 줄: 합계가 맞을 때만 살려요
        r0 = r; d = W - len(r); r = [prev[d + j] if d + j < left and DITTO.fullmatch(c) else c for j, c in enumerate(r)]; row = prev[:d] + r
        fc = next((c for c in range(1, it[0]) if re.search(r'회사|법인', h[c])), None) if d else None
        if fc and fc < len(r) and d <= fc and ORGN.search(r[fc]) and not ORGN.search(r[fc - d]): row = r[:fc + 1] + prev[fc + 1:fc + 1 + d] + r[fc + 1:]   # 가운데 칸(매입유형)이 합쳐진 줄
        elif fc and d > fc and d <= it[0] and ORGN.search(r[0]) and ORGN.search(prev[fc]) and it[0] - d + 1 >= 1 and len(r) > it[0] - d + 1 and not NUMY(r[1]) and not ORG.match(r[1]) and sum(bool(ORGN.search(c)) for c in r[:it[0] - d + 1]) == 1: row = prev[:fc] + [r[0]] + prev[fc + 1:d + 1] + r[1:]   # 회사 앞의 부문 칸과 뒤의 매입유형 칸이 함께 합쳐진 줄
        elif d and it[0] > 1 and seg and seg[0] == 0 and kd and kd[0] < it[0] and BIZ_.search(r[0]) and (BIZ_.search(prev[0]) or '사업' in r[0]) and r[1] and not NUMY(r[1]) and not ORG.match(r[1]) and (len(r) - (W - left) == 2 or d == it[0] - 1):   # 새 부문이 왔는데 매입유형(과 용도)은 위와 합쳐진 줄
            row = r[:1] + prev[1:it[0]] + [r[1]] + [''] * (left - it[0] - 1) + r[2:] if len(r) - (W - left) == 2 else r[:1] + prev[1:1 + d] + r[1:]
        # ″ 는 윗줄과 같다는 표시
        if d and a is not None and a < W - 1 and p is not None and num(row[a]) is None and row[a] not in ('-', '', '－') and not both(row[a]) and len(r) >= 3 and not tot:   # 맨 오른쪽 칸(매입처, 비고)이 빠진 줄
            r2 = [prev[d - 1 + j] if DITTO.fullmatch(c) else c for j, c in enumerate(r0)] + ['']; w2 = prev[:d - 1] + r2
            if num(w2[a]) is not None and not NUMY(w2[a - 1]) and (p is None or pct(w2[p]) is not None): r, d, row = r2, d - 1, w2
        if tot: V = [num(c) if num(c) is not None else float(both(c)[1].replace(',', '')) if both(c) else None for c in r]; out.append({'nums': [v for v in ([V[a - W]] if a is not None and len(r) >= W - a and V[a - W] else [v for v in V if v and v > 100][:1])], 'tot': num(row[a]) if a is not None and d < W and a >= d else None, 'l': k + x, 'sub': bool(re.search(r'소 ?계|부문', ' '.join(r[:3])))}); continue
        rest.append((x, r)); n0 = len(out)
        if d and d > (it[0] + 1 if read.src and it[0] > 2 and a is not None and a >= it[0] + 1 and len(r) - (W - left) == 1 and not NUMY(r[0]) and not ORG.match(r[0]) else min(it[0] + 1, 3)):
            nl = len(r) - (W - left); lab = [c for c in r[:max(nl, 0)] if c and c != '-']; v = amt(r); q = pct(r[p - W]) if p is not None and len(r) >= W - p else None
            if v and q and lab and nl <= 3 and not any(NUMY(c) or ORG.match(c) for c in lab) and not NOSUP.match(lab[0]) and not LAND.match(lab[0]) and not ORGN.search(lab[0]) and not re.match(r'기 ?타', lab[0]) and len(lab[0]) <= 60:   # 가운데 칸들이 위와 합쳐진 줄: 금액과 비중이 서로 맞을 때만 살려요
                out.append({'n': len(out), 'row': prev[:W], 'yr': '', 'i': lab[0], 'k': '', 'g': ', '.join(dict.fromkeys(q for q in ([prev[seg[0]]] if seg else []) + [prev[c] for c in range(left) if re.search(r'회사|법인', h[c]) and not re.search(r'매입|관계', h[c]) and c not in seg and good(clean(prev[c]))] if q)), 'u': '', 'o': '', 'a': v, 'p': q, 's': [], 'm': 0, 'l': k + x, 'h': h[a], 'cand': 1})
            continue
        if d > it[0] and len(set(R[k + y][0] for y in range(min(3, len(R) - k)))) and row[it[0]] == '': continue
        A = P = None; bad = False
        if a is not None:
            m = both(row[a])
            if m: A, P = float(m[1].replace(',', '')), float(m[2])
            else: A = num(row[a]); bad |= A is None and row[a] not in ('-', '', '－')
        if p is not None and P is None: P = pct(row[p]); bad |= P is None and row[p] not in ('-', '', '－')
        for i in it + use + kd + seg + sup: bad |= num(row[i]) is not None or pct(row[i]) is not None or bool(both(row[i]))
        if bad: continue
        prev = row; S = []
        if sup and sup[0] >= d and not (d and sup[0] == d and len(r) > 1 and re.search(r'외$|外|\(주\)|㈜', r[1])):
            for q in (e for q0 in pieces(re.sub(r'(?<=[가-힣A-Za-z)])(?:와|과) (?=[가-힣A-Z(㈜])| 및 |(?<=[가-힣]㈜) (?=[가-힣]{2,}㈜|㈜[가-힣])', ', ', re.sub(r'\(\*+\d*\)(?=\s*\S)', ', ', row[sup[0]]))) for e in (q0.split('/') if re.fullmatch(r'[^/]{5,}/[^/]{5,}', q0) else [q0])):
                q = clean(q); m = re.match(r'(?:국내|중국|일본|미국|독일|베트남|인도|태국|유럽|대만)(?=[가-힣A-Z(㈜])(.{3,})$', q)
                if m and KN and KN.why(q)[:2] != 'co' and KN.why(m[1])[:3] == 'co:': q = m[1]   # '중국사조동아원'처럼 나라와 회사가 붙은 것
                if q and (good(q) == 1 or KN and (KN.why(q)[:3] == 'co:' or KN.why(q) == 'law' and re.fullmatch(r'[가-힣]{2,10}(?:주식회사|㈜|\(주\))|(?:주식회사|㈜|\(주\)) ?[가-힣]{2,10}', q)) or re.fullmatch(r'[A-Z][A-Z&]{1,7} ?(?:주식회사|㈜|\(주\))|(?:주식회사|㈜|\(주\)) ?[A-Z][A-Z&]{1,7}', q) or re.fullmatch(r'[가-힣]{2,10}(?:\([가-힣]{2,4}\))? ?[가-힣]{0,12} ?유한(?:책임)?(?:회사|공사)', q)) and (LAW.search(q) or not NOSUP.search(q)) and not OGEN.search(q):
                    w = q.split(' ')
                    if len(w) == 1 and KN and KN.why(q)[:2] != 'co': w = next(([q[:j], q[j:]] for j in range(3, len(q) - 2) if KN.why(q[:j])[:3] == KN.why(q[j:])[:3] == 'co:'), w)   # 줄바꿈이 사라져 붙은 두 이름
                    m = re.fullmatch(r'(.*[a-z]{3})([가-힣]{2,}(?:정밀|산업|상사|전자|화학|금속|물산|공업))', q)
                    if m: w = [m[1], m[2]]; S += w; continue
                    kn = [KN and KN.why(v)[:2] in ('co', 'de') for v in w]
                    S += w if len(w) == 2 and (all(kn) or any(kn) and all(k or re.search(r'..(?:화학|산업|전자|정밀|상사|금속|물산|제지|공업)$', v) for k, v in zip(kn, w))) else [q]
        if S and a is None and YC and all(row[i] in ('-', '－', '−', '--') for i in YC): rest.pop(); continue   # 해마다의 칸이 모두 '-': 산 것이 없는 곳
        mo = int(bool(S) and (len(pieces(row[sup[0]])) > len(S) or bool(re.search(r'(?:^|[,\s])[A-Z]{1,2} ?사(?![가-힣])|[*○●]{2}', row[sup[0]])) or any(prochk.many(q) for q in re.split(r'[,/·]', row[sup[0]]))))   # 이름 말고도 산 곳이 더 있음
        if a is not None and A is None and (P == 0 or P is None and (row[a] in ('-', '－', '−') or any(num(row[q]) for q in am if q != a))): rest.pop(); continue   # 올해는 안 사고 지난해에만 산 것
        if kd and d <= kd[0]: big_ = False   # 갈래를 새로 적은 줄
        if d and kd and kd[0] < d and big_: row = row[:kd[0]] + [''] + row[kd[0] + 1:]   # '나종자 총계' 다음 줄은 나종자가 아님
        name = row[it[0]]; org = next((c.replace(' ', '') for c in row[:left] if ORG.match(c)), '')
        if ORG.match(name): name = next((c for c in row[:it[0]][::-1] + [row[q] for q in range(it[0] + 1, min(left, W))] if c and not (sup and c == row[sup[0]]) and not ORG.match(c) and num(c) is None and not re.fullmatch(r'원재료|부재료|상품|저장품|기타|외주가공비|재료비', c.replace(' ', ''))), '')
        if re.fullmatch(r'(?:일반|기타) ?거래(?:처)?|특수 ?관계(?:자|인)?', next((c for c in r if c), '')): r = [''] + r[1:]
        cut = use and d == use[0] and d > it[0]   # 용도 칸이 합쳐진 줄: 첫 칸이 품목이에요
        own = next((c for c in r[:max(0, left - d)] if c and c != '-' and not ORG.match(c) and num(c) is None), '')
        if cut and own: name = own
        elif own and kd and kd != it and kd[0] == it[0] + 1 and d == it[0] + 1 and not ORG.match(own) and not NOSUP.match(own) and not re.match(r'(?:캐나다|칠레|페루|동남아|북미|남미|러시아|말련|싱가포르)(?:$|[\s,/])', own) and not re.fullmatch(r'매 ?입|원 ?재 ?료|부 ?재 ?료|상 ?품|제 ?품|저장품', own): name = own; row = row[:it[0]] + [own, prev[kd[0]]] + row[kd[0] + 1:]   # 품목 뒤의 구분 칸(매입)이 아래로 합쳐진 줄
        elif d > it[0] and own and ORGN.search(own) and not S and good(clean(own)) == 1: S = [clean(own)]   # 품목 아래에 산 곳만 적은 줄
        elif d > it[0] and own and own != name and not (sup and own == row[sup[0]]) and not (use and own == row[use[0]] and d <= use[0]): name = f'{name} > {own}' if name else own   # 합쳐진 품목 아래의 세부 이름
        if d > it[0] and not own and P is not None and P >= 99.9: continue   # 이름 없이 합계만 적힌 줄
        if prochk.LANDROW.search(name + ' ' + ' '.join(r[:max(1, left - d)])): continue   # 땅값, 빚 갚는 표
        if re.search(r'인건비|판매 ?관리비|매출 ?원가|내 ?부 ?거 ?래|기타 ?매출|연결 ?조정|경비|노무비|감가상각|임차료|(?<!외주생산 )(?<!외주가공 )(?<!생산)(?<!가공)수수료$|^원가|연구비|시험비|실험비|임상 ?비용|(?:설비|기기|장비) ?매입', name + ' ' + ' '.join(r[:2])):
            v = amt(r) or 0; skip += v; rest.pop(); cuts.append([name, v]); continue
        if re.search(r'\S{2} 계$|^(?:국 ?내|수 ?입) ?계$', name) or re.fullmatch(r'건 ?물|토 ?지|구 ?축 ?물|기계 ?장치|수도 ?광열비|광고비 ?등?', name): continue   # 묶음의 합계, 자산, 관리비
        if '$' in name or re.match(r'[\d,.]+ ?\(', name) or re.fullmatch(r'[A-Z]{1,2}\d{0,2} ?사|\(?(?:주|\*|※) ?\d*\)?', name) or re.match(r'(?:주 ?\d*\)|※|\*\d?\))', n_(r[0])): continue
        if not name or name == '-' or len(name) > 80 or SUM.search(name) or re.fullmatch(r'등|현금 ?매입|(?:내수|국내)/수입|수입/(?:내수|국내)|별도|연결', name): continue
        if A is None and P is None and not S: continue
        out.append({'n': len(out), 'row': row, 'yr': row[yc[0]] if yc else '', 'i': name, 'k': row[kd[0]] if kd and kd != it else '', 'g': row[seg[0]] if seg else '', 'fs': row[seg[0]] if seg and FIRMC.search(h[seg[0]]) else '', 'fm': next((row[c] for c in range(left if a is not None else it[0]) if FIRMC.search(h[c]) and c not in seg and row[c] and not re.match(r'\d{4}|[-－]?$', row[c]) and row[c] != name), ''), 'u': row[use[0]] if use and not cut and not ORG.match(row[use[0]]) else '', 'o': org, 'a': A, 'p': P, 's': S, 'm': mo, 'l': k + x, 'h': h[a] if a is not None else h[p] if p is not None else ''}); rest.pop()
    T = [z['tot'] for z in out if z.get('tot') and not z['sub']] or [z['tot'] for z in out if z.get('tot')]
    I = [z for z in out if 'tot' not in z]; tell([z for z in I if not z.get('cand')], set(it + kd + use + am + pc + seg + yc) | set(range(left, W)), it[0])
    for z in I: z.pop('row', None)
    rest = [(x, r) for x, r in rest if k + x not in {z['l'] for z in I if z.get('cand')}]
    if T and rest:   # 못 읽은 줄을 모두 더했을 때 표의 합계와 딱 맞으면 그 줄들도 제대로 가리킨 것이에요
        A = [(x, r, amt(r)) for x, r in rest]; A = [(x, r, v) for x, r, v in A if v]; t = max(T)
        if A and I and abs(sum(z['a'] or 0 for z in I) + skip + sum(v for *_, v in A) - t) <= max(2, t * .0005):
            who = lambda c: bool(re.fullmatch(r'[A-Z]사', c) or KN and KN.why(clean(c))[:2] in ('co', 'la', 'de'))
            if any(who(c) for _, r, _ in A for c in r[:len(r) - (W - a)][:2]): A = []   # 매입처 이름이 재료 자리에 있는 표
            for x, r, v in A:
                lab = [c for c in r[:len(r) - (W - a)] if c and c != '-' and num(c) is None and not ORG.match(c)]; w = [c for c in lab if not re.fullmatch(r'원 ?재 ?료|부 ?재 ?료|상 ?품|제 ?품|저 ?장 ?품|원부자재', c)] or lab
                nm = r[it[0]] if len(r) == W and r[it[0]] not in ('', '-') and not ORG.match(r[it[0]]) else next((q for q in w[::-1] if not re.search(r'제조용?$|^본국|^제품|부문$', q)), w[-1]) if len(r) > W and w else w[0] if w else ''
                if not nm or len(nm) > 80 or re.match(r'[\d,.]+ ?\(', nm) or re.search(r'㈜|\(주\)|주식회사', nm) or re.search(r'인건비|노무비|경비', ' '.join(lab)) or prochk.LANDROW.search(nm) or re.fullmatch(r'매 ?입|수 ?입|본 ?사|중국|한국|미국|일본|베트남|인도|유럽|[A-Z]{1,2}\d{0,2} ?사', nm): continue
                q = r[p - W] if p is not None and len(r) >= W - p else ''; m = both(r[a - W])
                out.append({'n': len(out), 'i': nm, 'k': '', 'g': '', 'u': '', 'o': next((c.replace(' ', '') for c in r[:len(r) - (W - a)] if ORG.match(c)), ''), 'a': v, 'p': float(m[2]) if m else pct(q) if q else None, 's': [], 'l': k + x, 'h': h[a], 'add': 1})
    if any(len(r) == W + 1 for r in R[k:]) and not o:   # 머리에 이름이 없는 첫 칸(부문)이 있는 표
        g = ''; G = {}
        for x, r in enumerate(R[k:]):
            c = n_(r[0])
            if len(r) == W + 1: g = '' if SUM.search(c.replace(' ', '')) or NUMY(c) or len(c) > 30 else c
            elif SUM.search(c.replace(' ', '')): g = ''
            G[k + x] = g
        for z in out:
            if 'tot' not in z and not z['g'] and G.get(z['l']) and G[z['l']] not in (z['i'], z['k']) and not re.fullmatch(r'원 ?재 ?료|부 ?재 ?료|상 ?품|저 ?장 ?품', G[z['l']]): z['g'] = G[z['l']]
    top_ = {z['i']: z for z in out if 'tot' not in z and ' > ' not in z['i']}
    for z in out:   # 'A > B' 인데 A 가 제 금액을 가진 나란한 품목이면 B 만
        a_, _, b_ = z.get('i', '').partition(' > ')
        if b_ and a_ in top_ and top_[a_]['a'] and not re.search(r'원 ?재 ?료|부 ?재 ?료|부 ?자 ?재|원 ?자 ?재|저장품|상 ?품|제 ?품|부문|외주|수수료|경비|식기|매입', a_):
            K_ = [q for q in out if q.get('i', '').startswith(a_ + ' > ')]
            if abs(sum(q['a'] or 0 for q in K_) - top_[a_]['a']) > max(2, top_[a_]['a'] * .02): z['b1'] = b_
    for z in out:
        if z.get('b1'): z['i'] = z.pop('b1')
    for z in out: z['T'] = max(T) - skip if T else None
    got = {z['l'] for z in out}; lost = []; big = 0
    for x, r in rest:
        if k + x in got or not any(num(c) is not None and num(c) > 0 or both(c) for c in r): continue
        lab = [c for c in r if c and c != '-' and not NUMY(c)]
        if not lab or ORG.match(lab[-1]) and len(lab) == 1: continue
        if any(re.match(r'^기 ?타|^그 ?외|^其他', c) for c in lab[:3]) or prochk.LANDROW.search(' '.join(lab)) or any(SUM.search(c.replace(' ', '')) for c in lab[:3]): continue
        lost.append([' '.join(lab[:2])[:40], amt(r)])
    if any(re.search(r'인건비|노무비', q[0]) for q in cuts):   # 제조원가 표의 외주비
        out = [z for z in out if 'tot' in z or not re.search(r'외주', z['i'])]
    I = check(out)
    for z in out:
        if 'tot' not in z and z not in I: lost.append([z['i'][:40], z['a']])
    for z in I: z['lost'] = lost; z['cuts'] = cuts
    return I
def check(out):
    """금액과 비중이 서로 맞는지. 비중의 바탕은 부문마다 다를 수 있어서 합계 줄로 나뉜 묶음마다 따로 봐요.
    바탕 후보: 그 묶음을 닫는 합계 줄, 표 전체의 합계, 그리고 묶음 안에서 둘 넘는 줄이 함께 가리키는 합계"""
    I = [z for z in out if 'tot' not in z]; sec = 0; S = {}; TOT = collections.defaultdict(list); T = [v for z in out if 'tot' in z for v in z.get('nums') or []] + [z['tot'] for z in out if z.get('tot')]
    for z in out:
        if 'tot' in z: TOT[sec] += (z.get('nums') or []) + ([z['tot']] if z.get('tot') else []); sec += 1
        else: S[id(z)] = sec
    def span(z):   # 이 줄의 금액과 비중이 가리키는 합계의 범위
        t = f"{z['p']:.10g}"; e = .51 * 10 ** -(len(t.split('.')[1]) if '.' in t else 0); e = max(e, z['p'] * .004); return z['a'] / (z['p'] + e) * 100, z['a'] / max(z['p'] - e, 1e-9) * 100
    V = [z for z in I if z['a'] and z['p']]; sp = {id(z): span(z) for z in V}
    hit = lambda z, t: bool(t) and sp[id(z)][0] <= t <= sp[id(z)][1]
    RUN = set()   # 잇달은 줄의 비중을 더하면 100%이고 금액 합과도 맞는 묶음
    for i in range(len(V)):
        q = b = 0
        for j in range(i, len(V)):
            q += V[j]['p']; b += V[j]['a']
            if q > 101: break
            if j > i and abs(q - 100) <= .11 + .05 * (j - i) and all(hit(y, b) for y in V[i:j + 1]): RUN |= {id(y) for y in V[i:j + 1]}
    for z in I:
        z['ok'] = 0
        if not (z['a'] and z['p']): continue
        me = S[id(z)]; grp = [y for y in V if y is not z and z['g'] and y['g'] == z['g']]; peer = grp or [y for y in V if y is not z and S[id(y)] == me]; lo, hi = sp[id(z)]
        if id(z) in RUN or any(hit(z, t) for t in TOT[me] + T): z['ok'] = 1; continue
        if z['p'] >= 99.5: continue   # 저 혼자 100%인 줄: 견줄 것이 없음
        if any(hit(z, sum(y['a'] or 0 for y in A)) for A in ([y for y in I if S[id(y)] == me], I) if len(A) > 1): z['ok'] = 1; continue
        near = [y for y in peer if max(y['p'], z['p']) >= 2 and min(sp[id(y)][1], hi) >= max(sp[id(y)][0], lo)]
        if len(near) >= max(1, len(peer) / 2): z['ok'] = 1
        elif peer or TOT[me] or T: z['ok'] = -1
    bad = [z for z in I if z['ok'] < 0]
    if bad and T and len(I) > 1:   # 줄을 다 더하면 합계와 딱 맞음: 금액은 맞고 비중만 어긋난 줄
        for me in {S[id(z)] for z in bad}:
            A = [z for z in I if S[id(z)] == me]
            if any(abs(sum(z['a'] or 0 for z in B) - t) <= max(3, t * .001) for B, Q in ((A, TOT[me]), (I, T)) for t in Q if len(B) > 1):
                for z in A:
                    if z['ok'] < 0: z['ok'], z['px'], z['p'] = 1, z['p'], None
    if not any(z['p'] for z in I) and T:   # 비중이 없으면 줄의 합이 합계와 같은지
        run, grp = 0, []
        for z in out:
            if 'tot' in z:
                if z['tot'] and grp and (abs(run - z['tot']) <= max(3, z['tot'] * .001) or abs(sum(y['a'] or 0 for y in I[:I.index(grp[-1]) + 1]) - z['tot']) <= max(3, z['tot'] * .001)):
                    for y in grp: y['ok'] = 1
                run, grp = 0, []
            else: run += z['a'] or 0; grp.append(z)
    return [z for z in I if z['ok'] >= 0 and not (z.get('cand') and z['ok'] < 1)]
UNIT = re.compile(r'단위\s*[:;]?\s*([^)|\]]*)')
def whole(R, top, pre, unit):
    """매입액이라고 적힌 표인데 한 줄도 못 읽었으면 그 표의 이름을 남겨요"""
    H = ' '.join(c for r in R[:2] for c in r); near = H + ' ' + ' '.join(top) + ' ' + pre[-60:]
    if re.search(r'면적|장부|상각|생산 ?능력|가동|매출(?!원)|판매|재고|기초|기말|수량|단 ?가|가격|임차|투자|계약|수주', H) or not (re.search(r'매입 ?(?:액|금액)|구입 ?(?:액|금액)|구매 ?(?:액|금액)', H) or re.search(r'매입 ?(?:현황|실적|내역)|원 ?재 ?료.{0,6}현황', near) and re.search(r'금 ?액|비 ?[중율]', H)): return []
    return [[n_(pre[-40:]) or n_(R[1][0]), None]] if sum(any((num(c) or 0) >= 100 for c in r) for r in R) >= 2 else []
def read(text, me='', V=None):
    L = prochk.join(text); read.src = None
    if V is not None:
        raw = L; L, S_ = protidy.rows(L, V)
        if L == raw: return None, L
        read.src = [' // '.join(raw[j] for j in s) for s in S_]
    SC = proscope.Scope(me, L); out = []; i = 0; pre = ''; unit = ''; tp = ''; LOST = []
    BS = {}
    while i < len(L):
        if '|' not in L[i]:
            SC.feed(L[i]); tp = prochk.topic(L[i], tp); m = UNIT.search(L[i]); unit = m[1] if m else unit if len(L[i]) < 5 else ''; pre = (pre + ' ' + L[i])[-160:]; i += 1; continue
        j = i
        while j < len(L) and '|' in L[j] and not (j > i + 3 and L[j].count('|') < 2 and re.search(r'단 ?위\s*[:;]', L[j])): j += 1   # 표 두 개가 붙어 있으면 단위 줄에서 끊어요
        a = i
        while a < j and re.search(r'기준일|단 ?위\s*[:;]|현재\]', L[a]): m = UNIT.search(L[a]); unit = m[1] if m else unit; tp = prochk.topic(L[a], tp); a += 1
        R = [[c.strip() for c in l.split('|')] for l in L[a:j]]
        if len(R) >= 2:
            tb = i; ent, cy = caption(L, i, a); [SC.feed(q) for q in L[i:i + 3]]; w_ = SC.now(); ent = w_[1] or me if w_[0] in ('co', 'self') and w_[1] != '종속회사' else ent   # 자회사마다 표가 따로 있으면 회사 이름
            if not ent:   # '(2) 주요 종속회사 DB글로벌칩' 처럼 제목에 회사 이름을 적은 표
                q = next((HCO.match(l.strip()) for l in L[max(0, i - 2):i][::-1] if HCO.match(l.strip())), None)
                if q and not re.search(r'현황|관련|사항|기준|부문|이며|매입|원 ?재', q[1]): ent = q[1].strip()
            near = ' '.join(l[-60:] for l in L[max(0, i - 2):a]); BS[tb] = '별' if re.search(r'별도 ?(?:재무제표)? ?기준', near) else '연' if re.search(r'연결 ?(?:재무제표)? ?기준', near) else ''
            Z = table(R, pre, unit, tp)
            if not Z and len(R) > 2 and len(R[0]) > 3 and re.match(r'비 ?고$', R[0][-1]) and max(len(r) for r in R[1:]) == len(R[0]) - 1: Z = table([R[0][:-1]] + R[1:], pre, unit, tp)   # 비고 칸이 머리에만 있는 표
            if not Z and tp != 'P': LOST += whole(R, L[i:a], pre, unit)
            fm = {z.get('fm') for z in Z if 'fm' in z}; f1 = lambda v: re.sub(r'\s|㈜|\(주\)|주식회사', '', v or '').lower()
            fs = {z.get('fs') for z in Z if 'fs' in z}
            for z in Z:
                c = z.pop('fs', '')
                if c and len(c) <= 45 and len(fs) > 1: z['co'] = c
            for z in Z:   # 회사 칸: 표에 회사가 둘 이상이거나 이 회사가 아닐 때만 묶음 이름에 붙여요
                c = z.pop('fm', '')
                if c and len(c) <= 45 and (len(fm) > 1 or f1(c) != f1(me)) and f1(c) not in f1(z['g']): z['co'] = c; z['g'] = f"{z['g']}, {c}" if z['g'] else c
            un0 = re.sub(r'(?i)thousand ?(?=USD)|USD ?천 ?(?=달러)|1,000 ?(?=USD|US\$)', '천', re.sub(r'(?i)million ?(?=USD)|USD ?백만 ?(?=달러)', '백만', re.sub(r'(?<!US)\$', 'US$', unit)))
            won = re.search(r'조원|억원|백만원|천원|만원|(?<![가-힣])원', un0.replace(' ', '')) if re.search(r'USD|\$|달러', un0) and not re.search(r'USD|\$|달러|외화', ' '.join(' '.join(q) for q in R[:2])) else None
            for z in Z: u = won or re.search(r'조원|억원|백만 ?원|천 ?원|만원|원|(?:천|백만|만|억)?(?:US\$|USD|미?달러|유로|EUR|엔|JPY)', un0.replace(' ', '')); z['l'] += a; z['tb'] = tb; z['ent'], z['cy'] = ent, cy; z['un'] = u[0] if u else ''; out.append(z)
        i = j; pre = ''; 
    if {'별', '연'} <= {BS.get(z['tb']) for z in out}: out = [z for z in out if BS.get(z['tb']) != '별']   # 같은 것을 연결과 별도로 두 번 적은 표: 연결만
    read.lost = LOST; return out, L
def around(L, i):
    """이 줄을 가려 줄 말: (표 위의 소제목, 윗줄에서 이어지는 칸들, 그 줄의 말들). 이름이 겹칠 때만 써요 (profact.apart)"""
    c = [x.strip() for x in L[i].split('|')]; a = i; txt = lambda x: x and num(x) is None and pct(x) is None and not re.fullmatch(r'[\d.,%()\- ]*|(?:소|합|총) ?계', x)
    while a > 0 and '|' in L[a - 1]: a -= 1
    W = max(len(l.split('|')) for l in L[a:i + 1]); up = []; k = W - len(c); j = i
    while k > 0 and j > a:   # 합쳐진 왼쪽 칸: 칸이 더 많은 윗줄에서
        j -= 1; r = [x.strip() for x in L[j].split('|')]; w = W - len(r)
        if w < k: up = [x for x in r[:k - w] if txt(x)] + up; k = w
    h = ''; b = a - 1
    while b >= 0 and a - b <= 3 and '|' not in L[b]:
        t = re.sub(r'^\W*(?:\(?[\d가-하]{1,2}(?:-\d+)?[).]|[①-⑳])?\s*', '', re.split(r'(?<=[가-힣\]])\s*\d\)', L[b].strip())[0]).strip()
        if t and len(L[b].strip()) <= 70 and not re.search(r'단 ?위|기준일|습니다', t):
            t = re.sub(r'\s*(?:주요 ?)?(?:원 ?재 ?료|매입|품목)[^()]{0,14}(?:현황|사항|내역)?$|\s*\(?\d?\)? ?주요 ?원재료 ?등의 ?현황$|\s*매입$', '', t).strip(' -:[]')
            m = re.fullmatch(r'(?:종속 ?회사 ?)?.*?\(([^()]{3,30})\)', t); h = h or (m[1] if m else t)
            if h: break
        b -= 1
    return [h[:40], [u[:40] for u in up][-3:], [x[:30] for x in c if txt(x) and x not in ('-', '－')][:6]]
rank = lambda v: (len({z['i'] for z in v if not z['i'].endswith('에서 산 것') and not re.match(r'기 ?타|매 ?입|원 ?재 ?료|부 ?재 ?료|상 ?품|.{0,3}[A-Z] ?(?:사|社|업체)?에서 산 것', z['i'])}), sum(len(z['s']) for z in v))   # 품목이 더 자세하고 파는 곳이 더 적힌 표
def supn(K, me, code):
    def names(c, strict=0):
        if re.search(r'습니다|개사|다수|업체$|등록|공급사$|산지', c): return []
        out = [clean(q) for q in pieces(re.sub(r'(?<=[가-힣])\.(?=[가-힣])', ', ', c))]
        return [w for w in out if w and good(w) == 1 and not NOSUP.search(w.replace(' ', '')) and not re.search(r'중매인|^안동$|^[A-Z]\d?\d?$|^[A-Z] ?사$', w) and norm(w) != norm(me) and K.co.get(norm(w)) != code and (not strict or K.why(w)[:2] in ('co', 'la', 'de', 'go'))]
    return names
def again(biz, K, me, code, V=None):
    """아무 줄도 못 읽은 회사만 prostuff 로 한 번 더. 결과의 꼴은 read() 와 같게"""
    names = supn(K, me, code)
    for t, s in biz.items():
        if not t.startswith('3.'): continue
        back = {}
        if V is not None:   # 줄을 고르게 편 글로. 원문 줄은 back 으로 찾아가요
            raw = prochk.join(prostuff.GAP.sub(r'\1 \2', prostuff.GAP.sub(r'\1 \2', s))); O, S_ = protidy.rows(raw, protidy.words(V, s))
            if O == raw: continue
            back = {o: ' // '.join(raw[j] for j in q) for o, q in zip(O, S_)}; s = '\n'.join(O)
        R, L = prostuff.read(s, names)
        if R:
            T = sum(z['a'] or 0 for z in R) if R[0]['ok'] else None
            return [{'n': 0, 'i': z['i'], 'k': z['k'], 'g': z['g'], 'u': z['u'], 'o': z['o'], 'a': z['a'], 'p': z['p'], 's': z['s'], 'm': 0, 'l': z['l'], 'h': '', 'T': T, 'ok': z['ok'], 'lost': [], 'cuts': [], 'tb': 90000, 'ent': '', 'cy': '', 'un': z['un'], 'q': back.get(L[z['l']], L[z['l']])[:300], 'ar': around(L, z['l']), 'c': [K.co.get(norm(q), '') for q in z['s']]} for z in R]
    return []
def more(A, B):
    """A 가 B 보다 더 읽었나: 가장 큰 금액, 금액 있는 줄 수, 매입처 수. 하나라도 크게 줄면 아니요"""
    U = {'원': 1, '천원': 1e3, '만원': 1e4, '백만원': 1e6, '억원': 1e8, '조원': 1e12}; f = lambda R: (max([(z['a'] or 0) * U.get(z['un'], 0) for z in R] or [0]), sum(z['a'] is not None and z['un'] in U for z in R), sum(len(z['s']) for z in R)); a, b = f(A), f(B)
    return a[2] >= b[2] * .7 - .5 and (a[0] >= b[0] * .999 and a[1] >= b[1] and (a[1:] != b[1:] or a[0] > b[0] * 1.001) or a[0] > b[0] * 1.3 and a[1] >= b[1] * .5)
BADS = re.compile(r'\S\(주\)\S|^\(주\)?$|^자체|공급사$|제조$|매출$|자재대$|사급$|중개상|곡물대|코리아(?=[가-힣]{5,}코리아)|^계약 ?농가|^카자흐|^(?:페인트|도료|강판|철판|부싱|Bushing|수지|부품|가스|유류|볼트|너트|베어링|포장재|박스|잉크)$|^(?:사우디|모로코|남아공|나우루|이스라엘|말레이시아|요르단|이집트|튀니지)')
def strict(A, B):
    """prostuff 는 표 하나만 읽으니, 가장 큰 금액이 훌쩍 커지고 앞의 금액을 거의 다 품을 때만"""
    if not B: return True
    if any(re.search(r'계\W*$|합계|^매입액$', z['i']) or re.search(r'노무비|인건비|경비|급여|감가상각|기기|설비', z['i'] + z['g'] + z['k']) for z in A) or len({(z['g'], z['i'], z['o'], z['k']) for z in A}) < len(A): return False
    nm = lambda z: re.sub(r'[\W_]|원재료|기타', '', z['i'].split(' > ')[-1]).lower(); v = [z for z in A if z['a']]; b = [z for z in B if z['a']]; un = {z['un'] for z in A if z['a']}
    if not b: return bool(v) and len(A) >= len(B) * .6 and '?' not in un
    if {z['un'] for z in b} != un or not v or max(z['a'] for z in v) <= max(z['a'] for z in b) * 1.2: return False
    M = [(x, y) for y in b for x in v if abs(x['a'] - y['a']) <= .002 * y['a']]
    return len({id(y) for _, y in M}) >= .6 * len(b) and sum(nm(x) in nm(y) or nm(y) in nm(x) for x, y in M) >= .8 * len(M)
def third(biz, K, me, code, V, cur):
    """prosum 이 읽은 표들. 지금 것(cur)을 거의 다 품고 더 큰 줄이 있으면 통째로 바꾸고, 지금 것에 없는 큰 표는 덧붙여요"""
    E = []; U = {'원': 1, '천원': 1e3, '만원': 1e4, '백만원': 1e6, '억원': 1e8, '조원': 1e12}
    for t, s in biz.items():
        if t.startswith('3.'):
            R, L = prosum.read(s, protidy.words(V, s), supn(K, me, code))
            for r in R: E.append([{'n': 0, 'i': z['i'], 'k': z['k'], 'g': z['g'], 'u': z['u'], 'o': z['o'], 'a': z['a'], 'p': z['p'], 's': z['s'], 'm': 0, 'l': z['l'], 'h': '', 'T': z['S'] if z['ok'] and z['a'] is not None else None, 'ok': z['ok'], 'lost': [], 'cuts': [], 'tb': z['tb'], 'ent': z['ent'], 'cy': '', 'un': z['un'], 'q': z['q'][:300], 'ar': around(L, z['l']), 'c': [K.co.get(norm(q), '') for q in z['s']]} for z in r])
    w = lambda z: (z['a'] or 0) * U.get(z['un'], 0); near = lambda x, y: abs(x - y) <= .002 * max(x, y)
    Z = []
    for r in E:   # 같은 표를 두 번 적은 것
        if not any(len(q) == len(r) and all(near(w(x), w(y)) for x, y in zip(q, r)) for q in Z): Z.append(r)
    C = [w(z) for z in cur if w(z)]; A = [z for r in Z for z in r]; a = [w(z) for z in A if w(z)]
    for z in A:   # 매입처 이름은 같은 금액의 줄에서 이어받아요
        q = next((c for c in cur if c['s'] and w(c) and near(w(c), w(z))), None) if not z['s'] and w(z) else None
        if q: z['s'], z['c'] = q['s'], q['c']
    if not Z: return None
    if not C: return A if a or not cur else None
    got = lambda P, Q: sum(any(near(x, y) for y in Q) for x in P) / len(P)
    if a and sum(z['i'].endswith('에서 산 것') for z in A) * 2 > len(A) and any(not z['i'].endswith('에서 산 것') and not re.fullmatch(r'원재료|매입|기타|상품', z['i']) for z in cur) and abs(sum(a) / sum(C) - 1) < .03: return None   # 품목으로 다 읽은 것을 매입처로만 나눈 표로 바꾸지 않아요
    if a and got(C, a) >= .95 and (max(a) > 1.2 * max(C) or len(a) >= 1.3 * len(C) or len(a) > len(C) and sum(a) > 1.05 * sum(C)) and sum(len(z['s']) for z in A) >= .7 * sum(len(z['s']) for z in cur) - .5:
        used = set(); O = []; dull = lambda z: re.fullmatch(r'(?:원 ?재 ?료|부 ?재 ?료|매 ?입|상 ?품|기 ?타|제 ?품)(?: .*)?', z['i'])
        for z in A:   # 이미 읽은 줄은 그 이름을 그대로 두고, 빠졌던 줄만 채워요
            q = next((c for c in cur if id(c) not in used and w(c) and near(w(c), w(z))), None)
            if q is not None: used.add(id(q))
            O.append(z if q is None or dull(q) and not dull(z) and re.sub(r'\s', '', z['i']) not in re.sub(r'\s', '', q['g']) or '여러 품목을 더한' in q['i'] else {**q, **{k: z[k] for k in ('tb', 'T', 'ok')}, 'p': z['p'] if q['p'] is None else q['p'], 'ent': q['ent'] or z['ent']})
        return O
    add = [r for r in Z if any(w(z) for z in r) and got([w(z) for z in r if w(z)], C) == 0 and max(w(z) for z in r) > 1.2 * max(C) and abs(sum(map(w, r)) / sum(C) - 1) > .05 and not {re.sub(r'\W', '', z['i']) for z in r} & {re.sub(r'\W', '', z['i']) for z in cur if not re.match(r'기 ?타', z['i'])}]
    return cur + [z for r in add for z in r] if add else None
HP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '매입-손.json'); HAND = json.load(open(HP, encoding='utf-8')) if os.path.exists(HP) else {}
def hand(e, biz, a, K):
    """사람이 원문을 보고 옮긴 줄(매입-손.json). 원문 조각이 보고서에 글자 그대로 있을 때만"""
    w = lambda v: re.sub(r'\s+', ' ', v).strip(); T = w('\n'.join(s for t, s in biz.items() if t.startswith('3.'))); R = [r for r in e['rows'] if w(r[0]) in T]
    if len(R) < len(e['rows']): return a
    U = {'원': 1, '천원': 1e3, '백만원': 1e6, '억원': 1e8}; o = [{'n': 0, 'i': r[3], 'k': r[2], 'g': r[1], 'u': r[5], 'o': r[4], 'a': r[6], 'p': r[7], 's': r[8], 'm': r[10] if len(r) > 10 else 0, 'l': -1, 'h': '', 'T': None, 'ok': 1, 'lost': [], 'cuts': [], 'tb': 90000, 'ent': '', 'cy': '', 'un': r[9] if len(r) > 9 else e['un'], 'q': r[0], 'ar': ['', [], []], 'c': [K.co.get(norm(q), '') for q in r[8]], 'hd': 1} for r in R]
    new = {(re.sub(r'\s', '', z['i']), round(z['a'] * U[z['un']])) for z in o if z['a'] is not None}
    return o if e.get('all') else o + [z for z in a if (re.sub(r'\s', '', z['i']), round((z['a'] or 0) * U.get(z['un'], 0))) not in new]
LW = re.compile(r'㈜|\(주\)|주식회사|유한회사|(?i:(?<![a-z])(?:co|ltd|inc|corp|gmbh|llc|corporation|limited|b\.v|pte)(?![a-z]))')
def unglue(q):
    """'한솔제지홍원제지무림제지' → 셋. 같은 끝말이 되풀이되며 남김없이 나뉠 때만"""
    for t in ('제지', '특수강', '철강', '금속', '화학', '산업', '상사', '전자', '물산', '제강'):
        w = re.findall(rf'[가-힣A-Z]{{2,6}}?{t}', q)
        if len(w) > 1 and ''.join(w) == q: return w
    return [q]
def late(z, me):
    """줄의 끝쪽 칸에 법인 표시가 붙은 이름이 있는데 옮기지 못한 줄: '강남화성(주) 외', '흥국산업주식회사, 우림레미콘주식회사 등' → (이름들, 다른 곳도 있나)"""
    c = [re.sub(r'\s+', ' ', x).strip() for x in z['q'].split(' // ')[0].split('|')]; own = norm(z['g']) + '|' + norm(z.get('co') or '') + '|' + norm(z['i']); last = max([k for k, x in enumerate(c) if re.fullmatch(r'\(?[\d,.]+\)?%?', x)] or [0])
    for k in range(len(c) - 1, 0, -1):
        t = c[k]
        if not LW.search(t) or len(t) > 130 or re.search(r'습니다|합니다|\d{4}|^\(?[\d,.]+', t) or k < last - 6: continue
        m = int(bool(re.search(r'(?:외|外|등)\s*$', t))); t = re.sub(r'\s*(?:외|外|등)\s*$', '', re.sub(r'^\W*-\s*|^수입, ', '', t))
        if re.match(r'(?:\(주\)|㈜)', t): P = re.split(r',\s*|\s*(?=\(주\)|㈜)', t)
        else: P = [y for x in re.split(r',\s*(?!\s*(?i:ltd|inc|llc|co\b|corp))', t) for y in re.split(r'(?<=[가-힣]\(주\))\s*(?=[가-힣A-Z]{2}(?!지점|공장))|(?<=[가-힣]㈜)\s*(?=[가-힣A-Z]{2})|(?<=Ltd\.)\s+(?=[A-Z])|(?<=Ltd)(?=[A-Z])|(?<=주식회사)(?=[가-힣]{3})', x)]
        W = [re.sub(r'\s+(?:여수|울산|인천|양산)?공장$|\s*\(\*\)$', '', y).strip(' .,') for y in P if y.strip(' .,')]
        if not W or len(W) > 8 or any(len(y) > 45 or len(y) < 2 or y.count('(') != y.count(')') or re.search(r'\*\*|지원|제조$|수입$', y) or good(y) != 1 for y in W): continue
        if len(W) > 1 and ',' not in t and any(not LW.search(y) or re.search(r'지점$|(?:㈜|\(주\))\S+ \S', y) for y in W): continue   # '에이치엘비(주)헬스케어', '(주)드림텍 인탑스(주)수원지점': 어디서 끊을지 모름
        if any(norm(y) == norm(me) or norm(y) in own.split('|') or norm(y) and norm(y) in own for y in W): continue
        return W, m
    e = re.fullmatch(r"([A-Z][A-Za-z.&\-' ]{2,44}?) ?(?:외|外|등)", c[-1])   # 'INVISTA 외': 법인 표시가 없는 영어 이름이 끝 칸에
    if e and last < len(c) - 1 and good(e[1]) == 1 and not re.search(r'^(?:Bushing|OEM|ODM)', e[1]): return [e[1]], 1
    return [], 0
def blankcell(a):
    """표 글에는 합쳐진 칸과 빈 칸이 똑같이 '없는 칸'으로 나와요. 가르는 법: 앞뒤의 품목이 모두 제 매입처를 따로 적었는데 '기타' 줄에만 없으면 빈 칸이에요(금호건설).
    같은 묶음에 이름 없는 품목이 '기타' 말고도 있으면 칸이 합쳐진 표예요(HD현대중공업의 강재와 의장재)."""
    k = 0; own = lambda z: any(norm(re.sub(r'\(주\)|㈜|주식회사', '', s))[:4] in norm(z['q']) for s in z['s']); G = collections.defaultdict(list)
    for z in a:
        if z.get('q'): G[z['tb']].append(z)
    for v in G.values():
        v = sorted(v, key=lambda z: z['l']); i = 0
        while i < len(v):
            if not v[i]['s'] or not own(v[i]): i += 1; continue
            j = i + 1
            while j < len(v) and v[j]['s'] == v[i]['s'] and not own(v[j]): j += 1
            w = v[i + 1:j]
            if w and all(re.match(r'기 ?타|그 ?외|그 ?밖', z['i']) for z in w) and sum(bool(z['s']) and own(z) for z in v) >= 3 and not any(z['s'] and not own(z) and z not in w for z in v):
                for z in w: z['s'], z['c'], z['m'] = [], [], 0; k += 1
            i = j
    return k
def main(src, deals, dst):
    REV = prochk.revenue(os.path.join(os.path.dirname(os.path.abspath(__file__)), os.environ.get('PROKR', '../public/prokr.js')))
    global KN; KN = K = Known(src, deals); O = {}; ODD = []; DL = json.load(gzip.open(deals)); n = collections.Counter(); two = False
    VO = protidy.vocab(s for f in sorted(os.listdir(src)) for x in [json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8'))] for y in [max([k for k, r in x['reports'].items() if r.get('biz')] or [''])] if y for t, s in x['reports'][y]['biz'].items() if t.startswith('3.'))
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); LS = []; C = []
        for tidy in (0, 1):   # 그대로 한 번, 줄을 고르게 편 뒤 한 번. 고르게 편 쪽은 금액을 더 많이 읽었을 때만 써요
            a = []; ls = []
            for t, s in x['reports'][y]['biz'].items():
                if t.startswith('3.'):
                    r, L = read(s, x['name'], protidy.words(VO, s) if tidy else None); src_ = read.src or L
                    if r is None: r, L = read(s, x['name']); src_ = L
                    ls += read.lost
                    for z in r:
                        old = [int(v) for v in re.findall(r'20\d\d', z['h'] + ' ' + z['g'] + ' ' + z['k'] + ' ' + z.pop('yr', ''))]
                        if not old and z['cy']: old = [int(z['cy'])]
                        if old and max(old) < int(y[:4]): n['지난해 줄'] += not tidy; continue
                        if re.fullmatch(r'아시아|미주|유럽|중국|북미|미국|내수|수출|한국|인도|일본|베트남|멕시코|브라질|동남아|중동', z['i']): n['지역 이름뿐인 줄'] += not tidy; continue
                        if not z['un']: u = re.search(r'(백만|천|억)? ?원(?=\)|,|$)', z['h'] + ' ' + L[z['l']]); z['un'] = u[0].replace(' ', '') if u and (u[1] or '(원)' in z['h']) else '?'   # 표 위에 단위가 없으면 머리 칸에서
                        z['s'] = [q for q in (re.sub(r' 매입$', '', q) for q in z['s']) if not BADS.search(q) and not NOSUP.search(re.sub(r'(?:(?<=.........)|(?<=[A-Z&]{2}))주식회사$', '', q.replace(' ', ''))) and not ORG.match(q) and norm(q) != norm(x['name']) and K.co.get(norm(q)) != f[:6]]; z['q'] = src_[z['l']][:300]; z['ar'] = around(L, z['l']); z['c'] = [K.co.get(norm(q), '') for q in z['s']]; a.append(z)
            if not a and not tidy: a = again(x['reports'][y]['biz'], K, x['name'], f[:6]); two = bool(a)
            if tidy:   # 나라 이름이 줄줄이 있는 표는 같은 것을 산 나라로 다시 나눈 것이에요
                cn = collections.Counter(z['tb'] for z in a if LAND.match(z['i']) or z['i'] in ('영국', '프랑스', '대만', '이탈리아', '스위스')); al = collections.Counter(z['tb'] for z in a); a = [z for z in a if cn[z['tb']] * 3 < al[z['tb']]]
                D2 = collections.defaultdict(list); [D2[re.sub(r'\s', '', z['i']), z['a'], z['un']].append(z) for z in a if z['a']]
                bye = {id(z) for v in D2.values() if len({z['tb'] for z in v}) > 1 for z in sorted(v, key=lambda z: (-len(z['s']), z['tb']))[1:] if z['tb'] != max(v, key=lambda z: len(z['s']))['tb']}; a = [z for z in a if id(z) not in bye]   # 표 둘에 똑같이 적힌 줄은 매입처가 적힌 쪽만
            C.append((a, ls))
        P = again(x['reports'][y]['biz'], K, x['name'], f[:6]); Q = again(x['reports'][y]['biz'], K, x['name'], f[:6], VO); w = 0
        C += [(q, []) for q in (P, Q)]
        for k in (1, 2, 3):
            if C[k][0] and more(C[k][0], C[w][0]) and (k == 1 or strict(C[k][0], C[w][0])): w = k
        a, LS = C[w]; n['고른 읽는 법 %d' % w] += bool(a); e = third(x['reports'][y]['biz'], K, x['name'], f[:6], VO, a)
        own_ = [z for z in e or () if norm(z['i']) == norm(re.sub(r'\(.*사업\)$', '', x['name']))]; [z.update(i=z['k'] or '매입') for z in own_]   # 품목 자리에 이 회사 이름만 온 줄
        SN = {z['i']: (z['s'], z['c']) for z in a if z['s']} if len({z['i'] for z in a}) == len(a) else {}
        if e: a = e; n['셋째 읽는 법을 쓴 회사'] += 1
        n['두 번째 읽는 법으로 읽은 회사'] += two and not w; n['줄을 고르게 펴서 더 읽은 회사'] += w % 2; two = False
        for z in a if e else ():   # 셋째로 읽으며 매입처 이름을 잃지 않게
            if not z['s'] and z['i'] in SN and sum(q['i'] == z['i'] for q in a) == 1: z['s'], z['c'] = SN[z['i']]   # 국내와 수입 두 줄로 갈린 품목(BGF에코머티리얼즈)은 어느 줄의 것인지 몰라요
        if f[:6] in HAND: a = hand(HAND[f[:6]], x['reports'][y]['biz'], a, K); n['손으로 옮긴 회사'] += any(z['tb'] == 90000 for z in a)
        W1 = {'원': 1, '천원': 1e3, '만원': 1e4, '백만원': 1e6, '억원': 1e8, '조원': 1e12}; rev = REV(f[:6], y[:4]) or max([d.get('base') or 0 for d in DL.get(f[:6], [])] or [0]); m = {}
        TS = collections.defaultdict(float); us = {}
        for z in a:
            if z['a'] and z['un'] in W1: TS[z['tb'], z['un']] += z['a'] * W1[z['un']]
        for (t, u), v in TS.items():   # 같은 매입을 다르게 나눠 다시 적은 표는 한 번만 세요
            if not any(abs(v - q) <= 5e-4 * v for q in us.setdefault(u, [])): us[u].append(v); m[u] = m.get(u, 0) + v
        for u, v in m.items():
            if f[:6] in ('005380', '005490', '015760', '006260', '267250'): break   # 원문과 매출을 보고 맞다고 확인한 큰 회사
            if v > (3 * rev if rev else 2e13) and v > 1e12 and not (re.search(r'홀딩스|지주|스퀘어', x['name']) and v < 3e13):   # 회사가 단위를 잘못 적었거나 우리가 잘못 읽음: 금액은 쓰지 않아요
                n['단위 이상 회사'] += 1; ODD.append((x['name'], u, round(v / 1e12, 1), round(rev / 1e12, 1)))
                for z in a:
                    if z['un'] == u: z['un'] = '원' if u == '천원' and .003 < v / 1e3 / (rev or 1) < 1.2 else '?'; z['fu'] = int(z['un'] == '원')   # 천원이라고 적고 원으로 쓴 표
        TR = collections.defaultdict(float); ONE = collections.defaultdict(float)
        for z in a:
            if z['a'] and z['un'] in W1: TR[z['tb'], z['un']] += z['a'] * W1[z['un']]; ONE[z['tb'], z['un']] = max(ONE[z['tb'], z['un']], z['a'] * W1[z['un']])
        for t, v in TR.items():   # 견줄 것 없이 한 줄이 한 해 매출을 훌쩍 넘거나, 표 전체가 500만 원도 안 됨: 단위가 틀렸거나 한 개 값
            if rev and rev > 1e11 and ONE[t] > 1.25 * rev and not re.search(r'홀딩스|지주|스퀘어', x['name']) and not any(z['ok'] == 1 for z in a if (z['tb'], z['un']) == t) or 0 < v < 5e6 and (rev or 0) > 1e10:
                n['금액이 이상한 표'] += 1; ODD.append((x['name'], t[1], round(v / 1e8, 2), round((rev or 0) / 1e8)))
                for z in a:
                    if (z['tb'], z['un']) == t: z['un'] = '?'
        X = collections.OrderedDict(); [X.setdefault((z['tb'], z['un']), []).append(z) for z in a]; seen = []; drop = set()
        for t, v in X.items():   # 같은 매입을 다르게 나눠 다시 적은 표
            q = sum(z['a'] or 0 for z in v)
            if len(v) < 2 or q <= 0: continue
            e = next((e for e in seen if e[0] == t[1] and abs(e[1] - q) <= q * 5e-4), None)
            if not e: seen.append([t[1], q, t, rank(v)]); continue
            w = rank(v); lose = t
            if w > e[3]: lose, e[2], e[3] = e[2], t, w
            drop.add(lose); n['다시 적은 표'] += 1
        X2 = [(t, [z for z in v if z['a']]) for t, v in X.items() if t not in drop and t[0] != 90000]   # 매입처를 적으려고 같은 품목을 다시 적은 표: 금액이 거의 다 겹치면 더 자세한 쪽만
        for i, (t, v) in enumerate(X2):
            for t2, v2 in X2[i + 1:]:
                if t in drop or t2 in drop or t[1] != t2[1]: continue
                S1, S2 = {z['a'] for z in v}, {z['a'] for z in v2}; m_ = min(len(S1), len(S2))
                if m_ < 4 or len(S1 & S2) < .8 * m_: continue
                lo, hi = (t2, v) if len(S1) >= len(S2) else (t, v2); drop.add(lo); n['품목이 겹치는 표'] += 1
                for z in hi:
                    q = [y for y in X[lo] if y['a'] == z['a'] and y['s']]
                    if len(q) == 1 and not z['s']: z['s'], z['c'] = q[0]['s'], q[0]['c']
        a = [z for z in a if (z['tb'], z['un']) not in drop]
        for z in a:   # 금액도 비중도 없이 산 회사의 이름만 품목 자리에 온 줄
            if z['a'] is None and z['p'] is None and z['s'] and re.search(r'㈜|\(주\)|주식회사|Ltd|LTD|^(?:종속|지배)회사$', z['i']): z['g'] = z['g'] or z['i']; z['i'] = '매입'
        E = {z['ent'] for z in a}
        for z in a:
            e = z.pop('ent'); z.pop('cy')
            if z['g'] and norm(z['g']) in norm(e): z['g'] = ''
            if len(E) > 1 and e and norm(e) != norm(z['g']): z['co'] = z.get('co') or e; z['g'] = f"{e}, {z['g']}" if z['g'] else e; n['표 제목 붙인 줄'] += 1
        cv = prochk.cover([(z['tb'], z['a'], z['T']) for z in a])
        for z in a: z['cv'], z['cs'] = cv[z['tb']]; z.pop('T'); z.pop('n')
        for t, (p, w) in cv.items(): n['표 ' + w] += 1
        n['빈 칸에 붙은 윗줄 매입처를 뗀 줄'] += blankcell(a)
        for z in a:   # 매입처 칸이 있는데 이름을 못 옮긴 줄, 이름이 붙어 버린 줄
            c0 = z['q'].split('|')[0].strip()
            if not z['s'] and re.search(r'사업부문?$', z['i']) and LW.search(c0) and good(c0) == 1 and norm(c0) != norm(x['name']): z['g'] = z['g'] or z['i']; z['i'] = '매입'; z['s'], z['c'] = [c0], [K.co.get(norm(c0), '')]   # 품목 칸이 없이 매입처만 적은 표(뉴온)
            if not z['s']:
                W, m_ = late(z, x['name'])
                if W: z['s'], z['c'], z['m'] = W, [K.co.get(norm(q), '') for q in W], m_; n['끝 칸에서 옮긴 매입처'] += 1
            elif any(len(unglue(q)) > 1 for q in z['s']): W = [y_ for q in z['s'] for y_ in unglue(q)]; z['s'], z['c'] = W, [K.co.get(norm(q), '') for q in W]; n['붙은 이름을 뗀 줄'] += 1
        if a: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'b': a, 'lost': LS}
        n['회사'] += bool(a); n['줄'] += len(a); n['금액 있는 줄'] += sum(z['a'] is not None for z in a); n['검산 맞은 줄'] += sum(z['ok'] == 1 for z in a); n['검산된 회사'] += any(z['ok'] == 1 for z in a); n['사 오는 곳 있는 줄'] += sum(bool(z['s']) for z in a); n['사 오는 곳 아는 회사'] += any(z['s'] for z in a); n['사 오는 곳'] += sum(len(z['s']) for z in a); n['상장사 상대'] += sum(bool(c) for z in a for c in z['c'])
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n)); print('단위 이상', ODD)
if __name__ == '__main__': main(*sys.argv[1:4])
