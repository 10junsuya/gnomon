#!/usr/bin/env python3
"""사업보고서의 매출 표에서 무엇을 얼마나 파는지 읽는다. prointro.py 가 부른다.
믿는 조건: ① 읽은 줄을 모두 더하면 그 표의 합계와 1% 안에서 같음 ② 그 합계가 회사의 한 해 매출의 90~103%(부분만 읽은 표, 고객 표, 자회사 표가 여기서 걸린다)
③ 가장 큰 줄에 이름이 있음 ④ 이름이 회사 이름이면(거래처 표) 버림 ⑤ 제품/상품 같은 매출의 꼴이나 상표는 이름으로 쓰지 않음. 하나라도 어긋나면 말하지 않는다."""
import collections, re
U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1, '십억원': 10}
TOT = re.compile(r'^(총|합|누)?(계|합계|총계|매출액|매출|매출액계|매출계|전체|총매출액?|매출합계|매출총계|전사|합산|연결합계|연결매출액?|총매출|매출액합계|연결기준매출액|연결후금액|연결금액)$')
SUB = re.compile(r'소계$|^소계|^계$|부문계$|사업계$|합계$|계$(?<!기계)(?<!시계)(?<!설계)(?<!세계)(?<!통계)(?<!회계)')
ADJ = re.compile(r'조정|제거|상계|내부|차감|공제|제외')
FORM = re.compile(r'^(제품|상품|용역|공사|임대|기타|서비스|수출|내수|국내|해외|국내외|수입|직접|위탁|로열티|수수료|제상품|제품상품|상품제품|제품및상품|상품및제품|상품및기타|제품등|상품등|용역등|기타등|기타매출|제조|판매|도매|소매|일반|본사|지배회사|종속회사|당사|자사|연결|별도|개별|지배기업|종속기업|매출|영업수익|합계|구분|부문|사업부문|품목|주요제품|OEM|ODM|B2B|B2C|온라인|오프라인|직영|가맹|대리점|한국|아시아|유럽|미주|북미|중국|일본|미국|로컬|원화|외화|LOCAL|민수|관수|민간|공공|관급|민간공사|관급공사|사급|도급|자체|국내도급|해외도급|기타수익|기타사업|기타부문|신규|기존|주력|비주력|재화|재화의판매|용역의제공|재화의판매로인한수익|상품판매|제품판매|상제품|제품과상품|상품과제품|제품용역|제품상품용역|상품전체|제품전체|사업수익|제조업|제조도매|재화판매|판매수익|매출수익)(매출)?(액)?(등|외)?$', re.I)
FIRM = re.compile(r'㈜|\(주\)|（주）|주식회사|\bCo\b|Co\.|Ltd|LTD|\bInc\b|INC\.|Corp|CORP|GmbH|FZE|LLC|L\.L\.C|Limited|LIMITED|PTE|Pte|B\.V|S\.A|PLC|Sdn|공사$|공단$|재단$|법인|유한공사|유한회사|전자$(?<=삼성전자)|현대자동차|기아$|현대모비스')
POISON = re.compile(r'^[A-Z] ?(?:사|업체)$|^직판$|^직접판매$|^위탁판매$|^도매$|^소매$|^판매점|^총판|고객사|매출 ?\d+위|직영|대리점|아울렛|홈쇼핑|할인매장|베트남|싱가포르|태국|인도네시아|말레이|러시아|대만|홍콩|독일|영국|프랑스|브라질|멕시코|터키|중동|아프리카|오세아니아|내구성|차입금|예수|^RP')   # 하나라도 있으면 파는 곳, 나라, 성질, 돈줄을 나눈 표다
tight = lambda s: re.sub(r'[\s·ㆍ・]', '', s)
NOT = re.compile(r'재화|고유상표|^및|\d년|판매업$(?<=품판매업)|빌딩|당사|자사|차입금|예수|^RP|사채|직영|대리점|홈쇼핑|할인매장|수출|내수|직접|간접|제작(?:판매)?$|납품|설치$|경로|국내|해외|자산|부채|채권|채무|잔고|평가이익|이자수익|배당|지분법|손익|원가|재고|고객|거래처|발주|^외|업체$|매출액|도매상|대금|결제|및$|종속회사|지배회사|주식회사')
CODE = re.compile(r'^(?=.*\d)(?=.*-)[A-Z0-9\- ()/]+$')   # HNT-4105 같은 모델 번호
def num(x):
    """'5,496,662(10.4%)' → 5496662. 괄호와 △ 는 빼기"""
    y = x.replace(' ', ''); m = re.fullmatch(r'([(\-−△▲]*)(\d[\d,]*(?:\.\d+)?)\)?(?:\(\d[\d.]*%?\))?', y)
    return None if not m or y.endswith('%') else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
def name(s):
    s = re.sub(r'\(\*?\d*\)|\(주\s?\d+\)|\[[^\]]*\]|\*+\d*|※|주\d+\)', '', s); s = re.sub(r'^\s*(?:\(?(?:\d{1,2}|[가나다라마바사아자차카타파하]|[A-H]|[ivxⅰ-ⅹⅠ-Ⅹ]+|[IVX]+(?=\.)|[①-⑳])[.)]|[①-⑳■□●○▶◆\-ㆍ·]+)\s*', '', s); s = re.sub(r'\s+', ' ', s).strip(' -·,.:')
    if re.fullmatch(r'[가-힣A-Z]( [가-힣A-Z])+', s): s = s.replace(' ', '')
    if len(s) <= 10 and re.search(r'(^| )[가-힣]( |$)', s) and not re.search(r' (?:및|외|등)( |$)', s): s = s.replace(' ', '')   # '조 선부 문'
    s = re.sub(r'\([^()]{16,}\)|\([^)]*$', '', s).strip(); s = re.sub(r'\s*外', ' 외', s); s = re.sub(r'\s*\(?\s외\)', ')', s) if '(' in s else s; s = re.sub(r'\s*(?:매출액|매출|(?<!및 )판매)$', '', s).strip() or s
    return re.sub(r'\s*(?:부문|사업부문|사업부)$', '', s).strip() or s
def good(n):
    n = re.sub(r'\s*(?:외|등|外)$', '', n); t = tight(re.sub(r'\([^)]*\)', '', n)); return bool(t) and not NOT.search(t) and not CODE.match(n.strip()) and not FORM.match(re.sub(r'[/,&]|및', '', t)) and 1 < len(t) and len(n) <= 34 and not FORM.match(t) and not TOT.match(t) and not SUB.search(t) and not ADJ.search(t) and not re.search(r'20\d\d|^\d+$|기타$|^기타|^그외|^그밖|외부고객|이행|시점|기간에걸쳐|부문간|참조|해당 ?사항|제\d+기|비중|금액|상기|각종|단위', t) and not re.fullmatch(r'[\W\d]+', t)
def lead(s):
    """'페인트 외' → 페인트 등, 긴 목록은 앞의 둘까지"""
    more = bool(re.search(r'(?:\s|,|\))(?:외|등)(?:\s?\d+\s?(?:종|건|개|품목)?)?$', s)); s = re.sub(r'[\s,]*(?:외|등)(?:\s?\d+\s?(?:종|건|개|품목)?)?$', '', s).strip(' ,'); a = [x.strip() for x in re.split(r'\s*(?:,|、|/(?=[가-힣]))\s*', s) if x.strip()]
    if s.count('(') != s.count(')'): s = re.sub(r'\s*\([^)]*$', '', s) if s.count('(') > s.count(')') else s.replace(')', '')
    a = [x.strip() for x in re.split(r'\s*(?:,|、|/(?=[가-힣]))\s*', re.sub(r'\([^)]*,[^)]*\)', '', s)) if x.strip()] or a
    if len(s) > 20 and len(a) > 1: s = '·'.join(a[:2]); more = more or len(a) > 2
    else: s = '·'.join(a)
    return s + (' 등' if more and s else '')
def blocks(txt):
    cur, last, unit = [], '', None
    for l in txt.split('\n') + ['']:
        u = re.search(r'단위\s*[:：]?\s*([가-힣]*?원)', l.replace(' ', '')) if '단위' in l else None
        if ' | ' in l and not (u and len(l) < 60 and not re.search(r'\d{3}', l)): cur.append(l); unit = (U.get(u[1]) or unit) if u and not cur[:-1] else unit
        else:
            if cur: yield last, cur, unit; cur = []
            if u: unit = U.get(u[1])
            if l.strip() and not u: last = l.strip()
KEY = lambda h: -1 if re.search(r'상표|용도|비고|내용|설명|특성|특징|효능|장점|기능|유형|형태|내외|국가|지역|경로|방법|판로|조직|거래처|매출처|고객|회사|법인|업체|상호', h) else 3 if re.search(r'품목|주요제품|제품명|품명|제품|서비스|상품', h) else 2 if re.search(r'부문|사업|업종|영업|구분', h) else 1
def rows(t):
    """[(글 칸들, 첫 숫자, 줄)]. 앞칸이 합쳐진 줄은 위 줄의 앞칸을 이어받는다"""
    R = []; many = set(); cut = set()
    if any('수량' in l for l in t[:4]): return [], []   # 수량 칸을 금액으로 읽는다 (우리손에프앤지)
    for l in t:
        if R and not re.search(r'\d{3}|단위|%|주\)|※', l) and 1 <= l.count(' | ') < R[-1][3] - 2 and len(l) < 80 and not TOT.match(tight(l.split(' | ')[0])) and re.search('[가-힣]', l) and not any(x.strip() in ('-', '−', '', 'N/A') for x in l.split(' | ')): many.add(R[-1][2])
        if R and num(l.split(' | ')[-1]) is None and not re.search(r'\d[\d,]{3,}|\d%|단위|주\)|※', l) and l.count(' | ') and re.search('[가-힣]', l) and not any(x.strip() in ('-', '−', '', 'N/A') for x in l.split(' | ')): cut.add(len(R))   # 금액 칸이 합쳐진 줄: 바로 위 금액에 이 품목도 들어 있다 (아모레퍼시픽 '메이크업')
        c = [x.strip() for x in l.split(' | ')]; i = next((i for i, x in enumerate(c) if num(x) is not None or x in ('-', '−') and i and all(y in ('-', '−', '') or num(y) is not None or '%' in y for y in c[i:])), None)
        if i and not any(num(x) is not None and re.search(r'제|20\d\d', x) for x in c): R.append((c[:i], num(c[i]) or 0., l, len(c)))
    wm = max((len(r[0]) for r in R), default=0)
    if any(0 < i < len(R) and len(R[i][0]) < wm and not TOT.match(tight(R[i][0][0])) for i in cut): return [], []   # 글만 있는 줄 바로 뒤의 짧은 줄: 한 칸의 글이 두 줄로 끊겨 그 금액이 누구 것인지 모른다 (SM C&C '여행', HD현대마린솔루션 '친환경솔루션')
    if not R: return [], []
    W0 = max(len(r[0]) for r in R); R = [((x := [y.strip() for y in l.split(' | ')])[:W0], num(x[W0]) or 0., l, k) if len(c) < W0 and v == 0 and k == max(z[3] for z in R) and '-' in l.split(' | ')[len(c)].strip() and num(l.split(' | ')[W0]) is not None else (c, v, l, k) for c, v, l, k in R]   # '기타 | - | 4,387': '-' 는 글 칸의 빈칸
    w = max(len(r[0]) for r in R); hd = next(([tight(x) for x in l.split(' | ')] for l in t[:3] if len(l.split(' | ')) >= w and num(l.split(' | ')[-1]) is None), [])[:w]; seg = lambda j: j < len(hd) and KEY(hd[j]) == 2; n = collections.Counter(r[3] for r in R if len(r[0]) == w).most_common(1)[0][0]; out, up = [], [''] * w
    sib = {len(c) for c, *_ in R if len(c) < w and not re.match(r'기타|그외|그밖|其他', tight(c[0])) and not TOT.match(tight(c[0])) and not SUB.search(tight(c[0])) and good(name(c[0]))}   # 부문을 물려받는 품목 줄의 칸 수. '기타' 줄도 칸 수가 같으면 그 부문의 기타다
    etc = [i for i, (c, v, l, k) in enumerate(R) if len(c) < w and re.match(r'기타|그외|그밖', tight(c[0]))]; real = [i for i, (c, v, l, k) in enumerate(R) if not TOT.match(tight(c[0])) and not SUB.search(tight(c[0]))]; T0 = sum(abs(R[i][1]) for i in real) or 1
    lone = len(etc) == 1 and etc[0] == real[-1] and abs(R[etc[0]][1]) > .003 * T0 and R[etc[0]][2]   # 표 끝에 하나뿐인 앞칸 빈 '기타': 마지막 부문의 기타인지 표 전체의 기타인지 모른다 (에어부산 '화물')
    full = [c for c, v, l, k in R if len(c) == w and not TOT.match(tight(c[0]))]; frm = {j for j in range(1, w) if full and all(FORM.match(re.sub(r'[/,&·]|및', '', tight(c[j]))) or not c[j] for c in full)}
    grp = 0.; shut = False   # 지금 부문이 시작한 뒤의 합, '소계'가 그 합과 같아 부문이 끝났을 수 있는가
    for c, v, l, k in R:
        if k == n: a = [x.strip() for x in l.split(' | ')]; c = ['' if x in ('-', '−') else x for x in a[:w]]; v = num(a[w]) or 0.   # 칸 수가 다 찬 줄: '-' 는 빈칸이지 위 줄과 같다는 뜻이 아니다
        if not c[0] and not any(c): continue
        tot = TOT.match(tight(c[0])) or SUB.search(tight(c[-1])) or SUB.search(tight(c[0])); d = w - len(c)
        left = d > 0 and up[0] and (len(c) > 1 and tight(c[1]) == tight(up[1]) != '' and not re.match('기타', tight(c[1])) or re.search(r'(부문|사업부|사업)$', tight(c[0])) and re.search(r'(부문|사업부|사업)$', tight(up[0])) and not (len(up) > 1 and re.search(r'(부문|사업부|사업)$', tight(up[1]))))   # 빠진 칸이 앞이 아니라 뒤(상표, 비고)인 줄
        z = c if tot else c + [''] * d if left else up[:d] + c
        amb = False
        if d > 0 and not tot and not left and c:
            if re.match(r'기타|그외|그밖|其他', tight(c[0])):   # 앞칸이 빈 '기타' 줄은 바로 위 품목의 것이 아니다. 부문의 기타인지 표 전체의 기타인지는 글만으로 모른다 (JW신약 '기 타 80.6%')
                z = [up[j] if seg(j) else '기타' for j in range(d)] + c; amb = (len(c) not in sib or l == lone) and any(up[j] for j in range(d) if seg(j))
            elif len(c) in sib and re.search(r'^(?:상품|제품|용역|임대료?|수수료)(?:매출)?(?:등|외)?$|^기타|기타$', tight(c[0])) : amb = any(up[j] for j in range(d) if seg(j))   # 품목 이름 줄에 섞인 '상품' (제일일렉트릭)
            elif good(name(c[0])) and d in frm and any(up[j] for j in range(d) if seg(j)): amb = True   # '제품/상품' 칸 자리에 온 제 이름: 새 부문일 수 있다 (빙그레 '냉동 및 기타품목군')
            elif good(name(c[0])) and any(up[j] and not seg(j) and not re.search('유형|구분', hd[j]) for j in range(min(d, len(hd)))) : amb = True   # 품목까지 물려받는데 제 이름이 앞에 있는 줄: 빠진 칸이 앞이 아니라 뒤다 (고영 '3D SPI')
        if d > 0 and not tot and not left and c and shut and any(up[j] for j in range(d) if seg(j)): amb = True   # 소계로 닫힌 부문 뒤의 앞칸 빈 줄 (세아제강 '상품 등')
        if tot: shut = shut or SUB.search(tight(c[-1])) and grp > 0 and abs(v - grp) <= max(2, .001 * grp)
        elif d <= 0 or left: grp = v; shut = False
        else: grp += v
        if not tot: tot = TOT.match(tight(z[0]))   # '합계 | 수출' 다음의 '내수'
        if not tot or len(c) == w and TOT.match(tight(c[0])): up = z
        elif TOT.match(tight(c[0])) and len(c) > 1: up = [c[0]] * (w - len(c) + 1) + c[1:]   # '합 계 | 내수' 다음의 '수출' 도 합계다 (휴온스)
        if l in many: z = [name(x) + ' 외' if x and not seg(j) and good(name(x)) and not re.search('(?:외|등|外)$', x) else x for j, x in enumerate(z)]
        own = [bool(c) and any(name(y) == x.removesuffix(' 외') for y in c) or x in c for x in z]; out.append((z, v, l, bool(tot), own, c, amb))
    return out, hd
def read(txt, rev, own=''):
    """[이름, 비중] 큰 순서, 근거 줄. rev 회사의 한 해 매출(억)"""
    best = None
    for h, t, u in blocks(txt):
        if re.search(r'매입|원재료|생산|가동|단가|가격 ?변동|점유|수주|연구|특수관계|주요 ?(?:매출처|고객|거래처)|투자|조달|자금|운용', h[-50:]) and not re.search(r'매출 ?(?:실적|현황|에 관한|비중)|제품 등의 현황', h[-50:]): continue
        for f in (down, across):
            for it, q, T in f(t):
                for s in [u] if u else (1e-8, 1e-5, 1e-2):   # 단위가 적혀 있으면 그 단위로만. 안 적혔으면 원, 천원, 백만원으로 1% 안에서 맞을 때만 (롯데웰푸드: 자회사 표의 수량 4,456을 십억 원으로 읽어 회사 매출과 맞다고 봤다)
                    if (.9 if u else .99) * rev - .02 <= T * s <= (1.03 if u else 1.01) * rev + .02: break
                else: continue
                if f is down and T < f.M <= 1.2 * T and abs(f.M * s - rev) < abs(T * s - rev): T = f.M   # 맞아떨어진 합계 줄 밑에 진짜 총계가 더 있다 (영화금속)
                pc = [pct(l, v) for v, l in zip([v for _, v in it], f.L)] if f is down else []; has = pc and all(x is not None or not v for x, (_, v) in zip(pc, it)) and 96 <= sum(x or 0 for x in pc) <= 103.5 and all(abs(abs(x or 0) - abs(v or 0) * s / rev * 100) <= max(1.1, .08 * abs(x or 0)) for x, (_, v) in zip(pc, it))
                if has: it, T = [(n, (x or 0) * (-1 if v < 0 and x > 0 else 1)) for x, (n, v) in zip(pc, it)], 100.   # 표에 적힌 비율이 있으면 셈하지 않고 그 비율을 쓴다
                elif f is down and abs(T * s / rev - 1) > .005 and not 99 <= T <= 101 and not (len(q) and re.search('계|총|매출액', q[-1].split(' | ')[0])): T = rev / s   # 합계 줄이 없는 표는 회사의 한 해 매출로 나눈다
                r = judge(it, T, own)
                if r and (best is None or r[0] > best[0]): best = (r[0], r[1], q, h)
    return best
def pct(l, v):
    """그 줄에 적힌 비율(%). 금액 칸 안의 '(12.3%)' 이거나 바로 다음 칸"""
    c = [x.strip() for x in l.split(' | ')]; i = next((i for i, x in enumerate(c) if num(x) is not None and num(x) == v), None)
    if i is None: return None
    m = re.search(r'\(\s*([△\-−]?\d{1,3}(?:\.\d+)?)\s*%?\s*\)$', c[i]) if abs(v) > 0 and not c[i].startswith('(') else None
    if not m and i + 1 < len(c): m = re.fullmatch(r'\(?\s*([△\-−]?\d{1,3}(?:\.\d+)?)\s*%?\s*\)?', c[i + 1]) if '%' in c[i + 1] or '.' in c[i + 1] else None
    return None if not m else (lambda x: x if abs(x) <= 100 else None)(float(re.sub('[△−]', '-', m[1])))
def judge(it, T, own):
    P = collections.OrderedDict(); other = 0.; hid = 0.
    for ks, v in it:
        if v is None: continue
        n = next((k for k in ks if good(k)), None)
        if n is None or len(own) > 1 and tight(own) in tight(n) or v < 0:
            other += v; hid = max(hid, v if ks and not re.match('기타|그외|그밖', tight(ks[0])) and not re.match('(?:제품|상품|용역|서비스|제상품|매출)', tight(ks[0])) and not ADJ.search(ks[0]) else 0); continue
        n = next((x for x in P if tight(x).lower() == tight(n).lower()), n); P[n] = P.get(n, 0) + v
    if not P: return None
    if any(POISON.search(tight(n)) for ks, v in it for n in ks if v and v > 0): return None
    if sum(bool(FIRM.search(n)) for n in P) * 2 >= len(P): return None
    if any(re.search(r'\s*(?:외|外)$', a) and re.sub(r'\s*(?:외|外)$', '', a) == b for a in P for b in P): return None   # 'Statin 계열' 과 'Statin 계열 외'
    M = collections.OrderedDict()
    for n, v in P.items(): b = re.sub(r' 등$', '', lead(n)).strip('/ '); k = next((x for x in M if re.sub(r' 등$', '', x) == b), lead(n).strip('/ ')); M[k] = M.get(k, 0) + v
    S = sorted(((n, v / T * 100) for n, v in M.items()), key=lambda z: -z[1]); O = other / T * 100
    if sum(bool(FIRM.search(n)) for n, _ in S) * 2 >= len(S) or S[0][1] < max(8, O) or sum(p for _, p in S) < 60 or S[0][1] > 103: return None
    if len(S) == 1 and S[0][1] < 50: return None
    C = min(100, sum(p for _, p in S)); S = [[n, round(min(p, 100), 1)] for n, p in S if p >= 1 and p >= hid / T * 100][:3]   # 이름이 너무 길거나 섞여 못 쓴 줄보다 작은 것은 말하지 않는다. 순서가 틀려 보인다 (케이씨)
    return ((C >= 85, len(S) > 1, min(len(S), 3) * 5 + C), S) if S and all(1 < len(n) for n, _ in S) else None
def down(t):
    R, hd = rows(t)
    if len(R) < 2: return
    lab = [i for i, r in enumerate(R) if any(re.fullmatch(r'매출(?:액)?|영업수익|순매출액|외부매출액?', tight(x)) for x in r[0][1:])]
    if lab and any(re.search(r'영업(?:손익|이익)|자산', tight(' '.join(r[0][1:]))) for r in R):   # 부문마다 매출, 이익, 자산이 줄로 있는 표
        R = [R[i] for i in lab]; R = [([x for x in z if not re.fullmatch(r'매출(?:액)?|영업수익|순매출액|외부매출액?', tight(x))], v, l, bool(TOT.match(tight(z[0]))), [1] * len(z), [], x_[-1]) for z, v, l, *x_ in R]
    K = [i for i, r in enumerate(R) if i > 0 and r[3] and r[1] > 0 and TOT.match(tight(r[0][0])) and abs(sum(x[1] for x in R[:i] if not x[3]) - r[1]) <= max(2, .01 * r[1])]; k = max(K, key=lambda i: (R[i][1], -i), default=None)
    yr = re.findall(r'20(\d\d)', ' '.join(t[:2]))
    if yr and yr[0] != max(yr): return   # 옛 해가 먼저 적힌 표
    down.M = max((r[1] for r in R if r[3] and TOT.match(tight(r[0][0]))), default=0)
    A = [r for r in (R if k is None else R[:k]) if not r[3]]; T = sum(r[1] for r in A) if k is None else R[k][1]   # 합계 줄이 없으면 더한 값이 회사 매출과 맞을 때만
    if T <= 0 or len(A) < 1: return
    if any(re.search(r'거래처|매출처|고객|업체|상호|경로|방법|조건', x) for x in hd) and not any(re.search('품목|부문|제품', x) for x in hd) or any(re.search('경로|방법|조건', x) for x in hd): return
    w = max(len(r[0]) for r in A); order = sorted(range(w), key=lambda j: -(KEY(hd[j]) if j < len(hd) else 1)); order = [j for j in order if (KEY(hd[j]) if j < len(hd) else 1) >= 0]
    seg = lambda j: j < len(hd) and KEY(hd[j]) == 2
    vague = lambda j: any(j < len(r[0]) and not r[4][j] and any(good(name(x)) for x in r[5]) for r in A)   # 위 줄의 품목을 물려받았는데 제 이름도 있는 줄: 어느 칸인지 모른다
    amb = lambda j: any(r[6] and j < len(r[0]) and not r[4][j] for r in A)
    for j in [j for j in order if (seg(j) or not vague(j)) and not (amb(j) and seg(j)) and not (any(amb(k) for k in range(len(hd)) if seg(k)) and KEY(hd[j]) < 3 and not seg(j))]:   # 이름은 한 칸에서만. 칸을 섞으면 부문과 품목이 한 줄에 나란히 놓인다
        down.L = [r[2] for r in A]
        yield [([name(r[0][j])] if j < len(r[0]) else [], r[1]) for r in A], [r[2][:300] for r in sorted(A, key=lambda r: -r[1])[:4]] + ([] if k is None else [R[k][2][:300]]), T
def across(t):
    """품목이 칸이고 때가 줄인 표"""
    for i, l in enumerate(t[:3]):
        h = [x.strip() for x in l.split(' | ')]
        if len(h) < 3 or not TOT.match(tight(h[-1])) or any(num(x) is not None for x in h): continue
        for r in t[i + 1:i + 3]:
            c = [x.strip() for x in r.split(' | ')]; v = [num(x) for x in c[1:]]
            if len(c) != len(h) or None in v or not re.search(r'당기|2025|제\d+기|매출', tight(c[0])): continue
            if v[-1] > 0 and abs(sum(v[:-1]) - v[-1]) <= max(2, .01 * v[-1]): yield [([name(x)], y) for x, y in zip(h[1:-1], v)], [l[:300], r[:300]], v[-1]
            break
