"""글로 적은 큰 고객 (AI 없음): '2025년말 기준 매출 비중은 삼성전자 71%, 현대모비스 12%', '주요 매출처별 판매비중은 현대자동차그룹 27.6%, …', '제품 매출의 대부분을 한국전력공사에 납품'
'매출처', '고객', '매출 비중'이라는 말 뒤에 회사 이름과 비중이 나란히 있는 문장만 써요. 제품별, 지역별, 경로별 비중은 쓰지 않아요.
이름 여럿에 비중이 하나면 한 줄로 묶고(many), 한 부문이나 지배회사만의 비중이면 그 말을 같이 적어요. 기간은 문장에 있을 때만 적어요. prochsay.py 가 불러요.
told(text, K, me, year, q3) → [{'n': 이름, 'c': 종목코드, 'p': 비중 또는 None, 'd': 기간 말, 'b': 무엇의 비중('' 회사 매출), 'm': 여러 곳 합, 'w': 정도 말, 'q': 문장}]"""
import re
from procust import clean, good, norm, LAW
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
ANC = re.compile(r'매출 ?(?:거래)?처|판매 ?처|납품 ?처|주요 ?(?:국내 ?|해외 ?)?(?:고객|거래 ?(?:처|업체|선)|매출 ?업체)|고객사?(?:는|은|별|로는)|거래처(?:는|은|별)|매출 ?의?존도')
RAT = re.compile(r'(?:매출|판매) ?(?:액|의)? ?비[중율](?:은|는|이|:)')
WEAK = re.compile(r'(?:매출|판매) ?(?:액)?(?:은|에서|의 ?경우| 중| 가운데|의)(?= )')
NOT = re.compile(r'품목별|제품별|차종별|제품군|사업(?:부문)?별|부문별|지역별|경로|형태별|유형별|용도별|브랜드별|매출의 ?구성|판매비중 ?:|채널|연령|국가별|매입처|구매처|공급처|원재료|경쟁사')
OUT = re.compile(r'점유율|시장 ?규모|성장|증가|감소|지분|이자|금리|환율|관세|할인|단가|목표|전망|예상|보증|배당|원가율|가동률|특허|채권|신용 ?위험|대손|담보|잔고|선급|계약금|로열티|수수료율|경영자문|용역대가|가산|곱한|결제|어음|현금')
B_ANC = re.compile(r'(?:매입|구입|구매|공급|조달|납품받는) ?(?:거래)?(?:처|선|업체|사)(?![가-힣])|(?:매입|구입|구매|공급|조달) ?(?:거래)?(?:처|선|업체|사)(?=[는은로별의이가])')
B_RAT = re.compile(r'(?:매입|구매|구입|조달|공급) ?(?:액|의)? ?비[중율](?:은|는|이|:)'); B_WEAK = re.compile(r'(?:매입|구매|구입|조달) ?(?:액|량)?(?:은|에서|의 ?경우| 중| 가운데|의)(?= )')
B_NOT = re.compile(r'품목별|제품별|원재료별|부문별|지역별|경로|매출|판매처|고객|국가별|경쟁사|용도별')
PCT = re.compile(r'(?<![\d.,~])(\d{1,3}(?:\.\d+)?) ?(?:%|퍼센트|％)(?! ?~)')
HOLD = re.compile(r'홀딩스|지주|사이언스$|디스커버리|스퀘어|^(?:LG|SK|CJ|GS|LS|한화|두산|효성|HS효성|DL|HDC|코오롱|HD현대|동원산업|아모레G|롯데지주)$')
STOP = re.compile(r'^(?:당 ?분?기|전 ?분?기|며? ?기타|국내|해외|내수|수출|직접|간접|기타|그 ?외|제품|상품|용역|서비스|매출|당사|연결|종속|자회사|계열|관계|대리점|도매|소매|온라인|오프라인|병원|약국|의원|직판|직영|OEM|ODM|AS|A/S|B2B|B2C|B2G|Domestic|Local|Direct|USER|CVS|미국|중국|일본|유럽|한국|베트남|인도|글로벌|나머지|합계|전체|상위.*|주요.*|각각|총.*|약|외국|공공|민간|관급)$|업체|회사$|회사\b|부문|사업$|시장|지역|제품|고객|거래처|매출|판매|비중|비율|기준|공장$|장비$|부품$|소재$|수수료|원재료|연구(?!소|원)|개발|완성차|제조사|브랜드|기관$|정부$|^\d|습니다|하여|하는|되는|으로 |에서|에게|[가-힣]에 |까지|부터|채널|쇼핑몰$')
KNOWN = re.compile(r'(?:현대자동차|현대기아차|현대·기아차|현대기아자동차|현대/기아차|현대중공업|HD현대|삼성|LG|SK|대동|롯데|CJ|한화|포스코|두산|효성|GS|KT|신세계|르노닛산|GM|Ford|폭스바겐|BMW|스텔란티스|토요타) ?(?:그룹|Group)')
def per(s, year, q3):
    if re.search(r"(?:20)?26년? ?(?:도 ?)?(?:[13] ?분기|0?1 ?월? ?~ ?0?9월|0?9월)|당기? ?3 ?분기|당 ?분기|3분기 ?누적", s): return '올해 1~9월'
    if re.search(r'반기|회계연도|1 ?분기', s): return ''
    if q3 and re.search(r'제 ?\d+ ?\(?당?\)?기 ?\(?당?\)? ?3 ?분기', s): return '올해 1~9월'
    if re.search('20?26년|당기', s) and q3: return '올해 1~9월' if '26년' in s else ''
    m = re.search(r"(?<!\d)(?:20|')?(2[3-6])년(?! ?\d{1,2}월(?! ?31| ?말| ?~ ?12)| ?[1-3] ?분기)", s)
    if m and len(set(re.findall(r'20(2\d)년', s))) <= 1: return f'20{m[1]}년'
    return f'{year}년' if re.search(r'당기|당 ?사업연도|당해 ?(?:연도|년도)', s) and not q3 else ''
def name(t, K, me, loose):
    """비중 바로 앞 토막 → (이름, 종목코드, 알려진 회사인가)"""
    t = re.sub(r'\((?:가나다|ㄱㄴㄷ|한글)순\) ?(?:으?로)?', '', n_(t)[-160:]); t = re.sub(r'[\s:：(\[\-–~=]+$', '', t); t = re.sub(r'\s*\d[\d,.]{0,20} ?(?:백만|천|억)? ?원$', '', t); t = re.sub(r'^(?:과|와|및) ', '', re.sub(r'.*(?:포함한|포함하는|통한) ', '', t)); t = re.sub(r'의 ?비[중율](?:이|은)?$', '', t)
    t = re.sub(r'(?:에 ?대한|향|으로의?|로의?|에의?|에게|로부터|으로부터|의) ?(?:당사 ?)?(?:매출|판매|공급|납품)(?:액|비중|의존도)?(?:이|가|은|는)?$', '', t); t = re.sub(r'(?<=[가-힣)㈜])(?:이|가|은|는|에|로|으로)?(?: (?:각각|약|총)| ?(?:전체|총) ?(?:매출|매입)(?:액)?의?(?: ?약)?)$', '', t)
    t = re.sub(r'\s*(?:등|외)$', '', t).strip(' ,·')
    c = []; e = []   # 끝에서부터 영어 낱말이 이어지는 만큼
    for x in reversed(re.split(r'\s+', t[-90:])):
        if re.fullmatch(r"\(?[A-Z][A-Za-z0-9&.'’\-]{0,30}\)?[,.]{0,2}|(?:e|de|du|d\.o\.o\.?|z|o\.o\.?|cv|and|of)", x) and not (e and x.endswith(',') and not re.match(r'(?i:ltd|inc|llc|co\b|s\.a)', e[0])): e.insert(0, x)
        else:
            y = re.search(r"(?<![A-Za-z])[A-Z][A-Za-z0-9&.'’\-]*[,.]?$", x)
            if y and (not e or not y[0].endswith(',') or re.match(r'(?i:ltd|inc|llc|co\b)', e[0])): e.insert(0, y[0])
            break
    if e: c.append(' '.join(e).strip(' ,'))
    for z in [t] + [t[x.end():] for x in re.finditer(r'(?:은|는|이며|으며|이고|중|처|사|비중|비율|기준|:|-|대비|\))\s+|[:;,>\]】]\s*|(?<=\S)-\s*|및\s+|(?<=[가-힣])(?:와|과)\s+', t)]: c.append(z)
    best = None
    for z in c:
        y = clean(re.sub(r'(?<=[가-힣]{2})(?:이|가|은|는)$', '', z) if K.why(clean(z))[:2] != 'co' else z); y = re.sub(r'(?<=[가-힣]) ?\((?:국내|해외|중국|미국)\)$', '', y)
        if not 2 <= len(y) <= 46 or STOP.search(y) or norm(y) == norm(me) or y.count('(') != y.count(')'): continue
        w = K.why(y); known = w[:2] in ('co', 'la', 'de', 'go', 'en') and good(y) == 1 or bool(KNOWN.fullmatch(y))
        if not known and not (loose and good(y) == 1 and re.fullmatch(r"[가-힣A-Za-z0-9&.\-’' ]{2,24}", y) and len(y.split()) <= 3 and not re.search(r'(?:은|는|을|를|의|에|로) ', y)): continue
        s = (known, w[:2] != 'en', len(y))
        if best is None or s > best[0]: best = (s, y, w[3:] if w[:3] == 'co:' else '', known, w[:2] == 'en')
    return best and best[1:]
def split(l):
    return re.split(r'(?<=[다음함임됨]\.)\s*|(?<=니다)\s+(?=[가-힣(\d\-])|(?<=[가-힣)%.])\s*(?=\(\d{1,2}\) ?[가-힣])|(?<=[가-힣)])(?=[①-⑳■□○●▶※])', l)
def part(z):
    """'- SSD사업 : 삼성전자(31.7%)', '한국지역 매출은', '석회제조판매업 부문의 경우' → 그 부문"""
    m = None
    for m in re.finditer(r'(?:^|[-,.%)] ?|\s)((?!주요)[가-힣A-Za-z&]{1,12} ?(?:사업|사업부|부문|지역|화장품))(?: ?매출(?:은|의|에서)?| ?: ?|에서|의 (?=국내|해외|주요)|의 ?경우| ?부문은|은|는)', z): pass
    m = m or re.search(r'(?:매출처|거래처)([가-힣]{2,8}부문)의', z)
    return re.sub(r'^현재 |\s+(?=부문)', '', re.sub(r'\s+', ' ', re.sub(r'^매출처(?=.)', '', m[1]))).strip() if m and not re.search(r'^(?:당사|전체|주요|각|동|해당|단일|본|전)', m[1]) else ''
_N = r'((?:㈜|\(주\))?[가-힣A-Za-z&]{2,24}(?:㈜|\(주\))?)'
MOST = re.compile(r'(?:매출|판매|생산량|생산품|제품|물량)(?:액|량)?의? ?(?:거의 )?(대부분|전량|전부)(?:을|를|이|은)? ?' + _N + r'(?:에|에서|로부터|으로부터|에게)\s*(?:거래|납품|공급|판매|의존|발생)|' + _N + r'(?: 등)?에 (전량|대부분)(?:을)? ?(?:납품|공급|판매)')
MOSTB = re.compile(r'(대부분|전량|전부|모든 물량)(?:을|를|이|은)? ?' + _N + r'(?:에서|로부터|으로부터)\s*(?:구매|매입|구입|조달|수입|공급 ?받)|' + _N + r'(?:에서|로부터|으로부터) (전량|대부분)(?:을)? ?(?:구매|매입|구입|조달|수입|공급 ?받)')
def told(text, K, me, year='2025', q3=False, buy=False):
    ANC, RAT, WEAK, NOT = (B_ANC, B_RAT, B_WEAK, B_NOT) if buy else (globals()['ANC'], globals()['RAT'], globals()['WEAK'], globals()['NOT']); A = {}; X = [n_(x) for x in text.split('\n')]; Z = []
    for x in X:
        if Z and '|' not in x and '|' not in Z[-1] and Z[-1].endswith((',', '%')) and len(Z[-1]) > 12: Z[-1] += ' ' + x
        else: Z.append(x)
    for l in Z:
        if '|' in l or not PCT.search(l) and not re.search('대부분|전량|전부|모든 물량', l): continue
        l = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', l)
        for s in split(l):
            if len(s) > 1500 or not (ANC.search(s) or RAT.search(s) or WEAK.search(s) or (MOSTB if buy else MOST).search(s)): continue
            if re.search(r'종속 ?회사 ?중|(?:Ltd|Inc)\.?(?:는|은) |(?:㈜|\(주\)|Ltd\.?)의 ?(?:주요|매출)', s): continue
            if re.match(r'(?:\(?[가-힣\d]*[).]?\s*)?전(?:분기|기|3분기)', s): continue
            row = []; last = 0; mb = re.search(r'([가-힣]{2,12}) ?매출 ?(?:액 ?)?기준', s); base = '지배회사만' if re.search(r'지배 ?회사|별도', s) else mb[1] if mb and not re.search(r'전체|연결|누적|총|기말|분기|당기|년|연간|주요|기준', mb[1]) else ''
            for m in PCT.finditer(s):
                p = float(m[1]); a = s[last:m.start()]; b = s[m.end():m.end() + 14]; end = last; last = m.end()
                pre = s[:m.start()]; L1 = [x for x in ANC.finditer(pre)]; L2 = [x for x in RAT.finditer(pre)] + [x for x in WEAK.finditer(pre) if not (L1 and len(pre) - x.end() < 5)]; L3 = [x for x in NOT.finditer(pre)]
                e = max([x.end() for x in L1] + [0]); r = max([x.end() for x in L2] + [0]); no = max([x.end() for x in L3] + [0])
                if not (e or r) or no > max(e, 0) and not (r > no and not re.search(NOT.pattern + r'.{0,14}$', pre[:r])) or not 1 <= p <= 100: continue
                if no and no > e and r and s[no:r].strip(' ').__len__() < 16: continue   # '제품별 매출비중은'
                if OUT.search(a[-40:]) or OUT.search(b[:12]) or re.match(r'\s*(?:이상|이하|초과|미만)', b): continue
                seg = re.sub(r'^[\s)\],.을를이가은는로]*(?:으로|이며|이고|있으며|및|그리고|순으로)?[\s,]*', '', a); k = max(0, max(e, r) - end)
                seg = a[k:] if k else seg; seg = re.sub(r'^(?:별 ?(?:매출|판매)? ?비[중율])?(?:에 ?대한|의)?\s*(?:매출|판매)? ?(?:비[중율])?\s*(?:은|는|로는|으로는|이|가|인|:|-|및|에)*\s+|^(?:은|는|인|:)\s*', '', seg)
                seg = re.sub(r'.*(?:포함한|포함하는|통한) ', '', seg); w = name(seg, K, me, e > 0 and e >= no)
                if not w: continue
                if w[3] and not e: continue   # 영어 이름은 '매출처', '고객'이라는 말이 있을 때만. 아니면 제품 이름일 수 있어요
                W = [y for x in re.split(r',(?! ?(?:Ltd|LTD|Inc|INC|LLC|Co\b))|、| 및 |(?<=[가-힣㈜)])(?:와|과) |·', re.sub(r'\((?:가나다|ㄱㄴㄷ)순\)', '', seg)) for y in [name(x, K, me, e > 0)] if y and y[2]]
                P_ = [x for x in re.split(r', ?|、| 및 ', seg) if x.strip(' .등')]; many = len({norm(y[0]) for y in W}) > 1; etc = bool(re.search(r'[가-힣㈜)A-Za-z] ?등\s*$', a)) or many and (len(W) < len(P_) or len(W) > 4);   # '㈜포스코 등 14.5%': 여러 곳을 더한 비중
                nm = ', '.join(dict.fromkeys(y[0] for y in W)) if many else w[0]
                if many and re.search('각각', a): row = []; break   # '각각 40.4%, 27.0%': 아래에서 따로
                row.append({'n': (', '.join(list(dict.fromkeys(y[0] for y in W))[:4]) if many else nm) + (' 등' if etc else ''), 'c': '' if many or etc else w[1], 'p': p, 'd': per(s, year, q3), 'b': part(pre[max(0, end - 0):] if part(pre[max(0, end - 0):]) else pre) or base, 'm': int(many or etc), 'w': '', 'q': '', '_k': w[2]})
            L = (lambda z: [x for x in re.split(r', ?(?!(?:Ltd|LTD|Inc|INC|LLC|Co\\b))|(?<=[가-힣㈜)]) ?(?:와|과) |(?<=㈜)(?:와|과) ?| 및 |、', re.sub(r'\([^()]*(?:포함|제외)[^()]*\)| ?(?:와|과|및) ?(?:그|삼성전자의|동사의)? ?종속 ?(?:회사|기업)(?:들)?', '', z)) if x.strip(' .')])
            kid = bool(re.search(r'(?:와|과|및) ?(?:그|삼성전자의|동사의)? ?종속 ?(?:회사|기업)', s))
            sg = re.search(r'([가-힣A-Z/·]{2,10} ?(?:사업 ?)?부문)의 (?:국내 |해외 )?주요 ?(?:매출처|고객|거래처)', s); sg = '' if not sg or re.search('연결 ?기준|전체 ?매출', s) else re.sub(r'.*사업부문(?=.)|^매출처', '', sg[1])
            who = r'(?:매입처|구입처|구매처|공급처|거래처|공급업체|조달처)' if buy else r'(?:매출처|판매처|납품처|고객사?|거래처)'
            g = re.search(who + r'(?:는|은|로는|으로는) ([^%]{4,300}?)(?:이며|로|으로|이고|이 있으며|등이며|입니다)[^%]{0,70}?(?:각각|각 ?(?:매출|매입)처)[^%]{0,24}? ?(?:약 ?)?((?:\d{1,3}(?:\.\d+)? ?%+[, 와과및]*){2,8})', s)
            if g:
                N = [name(x, K, me, True) for x in L(g[1])]; Q = [float(x) for x in re.findall(r'(\d{1,3}(?:\.\d+)?) ?%', g[2])]
                if len(N) == len(Q) and all(N): row = [{'n': y[0], 'c': y[1], 'p': p, 'd': per(s, year, q3), 'b': sg or base, 'm': 0, 'w': '', 'q': '', '_k': y[2]} for y, p in zip(N, Q)]
            old = row; g = len(row) < 2 and '각각' not in s and not re.search(r'국내 ?매출 ?비|수출 ?비|생산 ?비율|㈜[가-힣]{2,12}의 ?주요 ?(?:매출처|고객)', s) and not NOT.search(re.sub(r'.*?' + who, '', s, count=1)[:60]) and not re.search(r'\d ?(?:곳|개|위|사) ', s) and re.search(who + r'(?:는|은|인|로는) ([^%]{2,160}?)(?:이며|으로서|로서|이고|이 있으며|으로|로|에 ?대한|및 그 종속기업이),? ([^%]{0,70}?)(?:약 ?)?\(?(\d{1,3}(?:\.\d+)?) ?%(?! ?(?:이상|이하|초과|미만))', s)
            if g and not (len(old) == 1 and name(g[2], K, me, False)) and re.search(r'비[중율]|차지|매출|매입|의존|구성', g[2]) and not OUT.search(g[2]) and not NOT.search(g[2]):
                N = [name(x, K, me, True) for x in L(g[1])]; e = bool(re.search(r'등(?:이|$| )', g[1])) or None in N or len(N) > 4; N = [y for y in N if y]
                dn = re.search(r'(\d) ?대 ', s)
                if dn and len(N) != int(dn[1]): N = []
                b = re.search(r'((?:국내|해외|제품|상품|수출|내수)(?: ?(?:제품|상품))?) (?:매출|판매)(?:액)? ?(?:중|의)', g[2]); b = b[1] + ' 매출' if b else base or (re.search(r'(?:전체 )?(비금융사업부|[가-힣]{2,8} ?(?:사업부|부문)) ?매출의', g[2]) or ['', ''])[1] or sg or ('' if re.search('전체', g[2]) else part(s[:g.start(1)]))
                if N and any(y[2] for y in N) and not (len(old) == 1 and len(PCT.findall(s[g.start():g.end()])) != 1): row = [{'n': ', '.join(list(dict.fromkeys(y[0] for y in N))[:4]) + (' 등' if e else '') + ('(종속회사 포함)' if kid and len(N) == 1 and not e else ''), 'c': N[0][1] if len(N) == 1 and not e else '', 'p': float(g[3]), 'd': per(s, year, q3), 'b': b, 'm': int(len(N) > 1 or e), 'w': '', 'q': '', '_k': True}]
                for x in re.finditer(r', ?([가-힣A-Za-z]{2,20}(?:\([A-Za-z]+\))?)(?:은|는) 약? ?(\d{1,3}(?:\.\d+)?) ?%', s[g.end():]) if row and not e and len(N) == 1 else []:
                    y = name(x[1], K, me, True)
                    if y and y[2]: row.append(dict(row[0], n=y[0], c=y[1], p=float(x[2])))
            if row and all(x['b'] == '' for x in row) and re.search(r'해외 ?고객사? ?(?:중|가운데)', s): row = [dict(x, b='모름') for x in row]
            g = row and '각각' not in s and re.search(who + r'는 ([가-힣, ]{2,24}?)이며 ?전체 ?매출액에서 차지하는 비중이 (\d{1,3}(?:\.\d+)?) ?%', s)
            if g and float(g[2]) not in [x['p'] for x in row]: row.insert(0, dict(row[0], n=g[1], c='', p=float(g[2]), m=int(',' in g[1])))
            if row and (any(r['_k'] for r in row) or len(row) > 1 and ANC.search(s)):
                B = {}
                for r in row: B[r['b']] = B.get(r['b'], 0) + r['p']
                if any(v > 101.5 for v in B.values()): continue
                i = s.find(row[0]['n'][:6]); q = s if len(s) <= 420 else ('…' if i > 120 else '') + s[max(0, i - 120):max(0, i - 120) + 400]
                for r in row:
                    r.pop('_k'); r['q'] = q; k = (norm(r['n']), r['b']); o = A.get(k)
                    if not o or (r['d'] == '올해 1~9월') > (o['d'] == '올해 1~9월'): A[k] = r
                continue
            for m in (MOSTB if buy else MOST).finditer(s):
                z = s[max(0, m.start() - 60):m.end() + 20]
                if re.search('과거|초기|점유율|경쟁|국산화|자체 ?기술|개발|경로|채널|현금|결제|어음|판매장려' + ('|매출[액처]|판매(?!업)' if buy else '|고객사|매입|구매|조달|외주|원재료'), z): continue
                w = name(m[2] or m[3], K, me, False)
                if w and not w[3] and (norm(w[0]), '') not in A: A[norm(w[0]), ''] = {'n': w[0], 'c': w[1], 'p': None, 'd': '', 'b': '', 'm': 0, 'w': m[1] or m[4], 'q': ('…' if m.start() > 150 else '') + s[max(0, m.start() - 150):m.end() + 150]}
    if HOLD.search(me): A = {k: r for k, r in A.items() if r['b'] == '지배회사만' or re.search('연결실체의 주요 ?고객', r['q'])}   # 지주회사 보고서에는 자회사마다 '당사의 주요 매출처'가 따로 있어요
    for k in {(r['d'], r['b']) for r in A.values()}:   # 문장 둘을 더해 100%가 넘으면 서로 다른 회사 이야기예요
        o = [r for r in A.values() if (r['d'], r['b']) == k and r['p']]
        if sum(r['p'] for r in o) > 101.5 and len({r['q'] for r in o}) > 1: A = {i: r for i, r in A.items() if r not in o}
    A = {k: r for k, r in A.items() if not (not r['b'] and any(o['b'] == '지배회사만' and norm(o['n']) == norm(r['n']) for o in A.values()))}
    B = {}
    for r in A.values(): r['n'] = re.sub(r'(?<=[)㈜]) ?(?:으로|로)(?= 등|$|,)', '', r['n']); B.setdefault((r['p'], r['d'], r['b'], '그룹') if r['p'] and r['n'].endswith('그룹') else (r['n'], r['b']), r)
    return list(B.values())

FR = re.compile(r"(?<![A-Za-z\-가-힣])((?:㈜|\(주\))?[가-힣A-Za-z][가-힣A-Za-z&.,、() ]{1,90}?)(?: ?등(?:의 [가-힣 ]{2,14})?)?(?:으로부터|로부터)(?: [^.|]{0,60}?)? ?(?:구매|구입|매입|조달|공급 ?받)")
WH = re.compile(r'(?:공급 ?사|공급 ?업체|공급 ?처|매입 ?처|구매 ?처|구입 ?처|거래 ?처)(?:는|은|로는|으로는|로|:) ?([^.|%:]{3,140}?)(?:입니다| 등(?:이|으로|에서|입니다|$)|이며|으로 |가 있|이 있)')
def bought(text, K, me):
    """원재료 장의 글에서 사 오는 곳: '강재류의 공급사는 POSCO, 현대제철입니다', 'Saudi Aramco로부터 … 구매'. 아는 회사 이름만. → [(이름, 종목코드, 문장)]"""
    O = {}; me_ = norm(me)
    for l in text.split('\n'):
        if '|' in l: continue
        for s in split(n_(l)):
            if len(s) > 900 or re.search(r'과거|경쟁|점유율|차입|임차|취득하|지분|특허|라이선스|수주|매출처|판매처|종속회사인|자회사인', s): continue
            for m in [*WH.finditer(s), *FR.finditer(s)]:
              T = []
              for q in re.split(r',|、| 및 |(?<=[가-힣A-Za-z)])(?:와|과) ', m[1]):
                q = re.sub(r'^.*(?:인|은|는|이자|중|의|위해|통해|주로) (?=\S)', '', q.strip()); q = re.sub(r'\((?!주\)|유\))[^)]*\)?$', '', q); y = re.sub(r'\s*(?:등|외)$', '', clean(q)); w = K.why(y)
                if not 2 <= len(y) <= 40 or STOP.search(y) or norm(y) == me_ or good(y) != 1: continue
                T.append((y, w[3:] if w[:3] == 'co:' else '', w[:2] in ('co', 'la', 'de') or w[:2] == 'en' and bool(re.search(r'[A-Z][a-z]+ [A-Z]|^[A-Z]{4,}$', y))))
              if any(t[2] for t in T):   # 아는 회사와 나란히 적힌 짧은 이름도
                for y, c, k in T:
                    if k or re.fullmatch(r'[가-힣A-Za-z&. ]{2,22}', y) and len(y.split()) <= 2 and not re.search(r'[을를은는의]$|이며$|하며$|^Trader$|생산|업체|국내|해외|원재료', y): O.setdefault(norm(y), (y, c, s[:420]))
    return list(O.values())[:10]
