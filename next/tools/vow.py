#!/usr/bin/env python3
"""처음 공시와 지금: 공급계약과 시설투자가 처음 공시에서 지금까지 무엇이 달라졌나. 규칙과 원문만 쓴다 (AI 없음).

- 묶음은 tools/deal.json.gz (tools/prodeal.py), 글은 공시 원문. 정정사유와 '정정전 | 정정후' 표를 읽는다.
- 착오를 고친 정정은 변화가 아니다: 잘못 적었던 값을 고친 값으로 바꿔 놓고 견준다. 유보기한만 바꾼 정정도 변화가 아니다.
- 까닭은 원문 문장 그대로. 아무 말도 아닌 정정사유(계약금액 변경)는 쓰지 않는다. 못 찾으면 빈칸.
쓰는 법: python3 vow.py <events-doc-kr 폴더> <public/vow 폴더> [종목 ...]
한 건의 모양은 아래 item() 끝에 적었다. 시험: python3 test_vow.py
"""
import collections, datetime, glob, gzip, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import prodeal as P
sq, nk, day = P.sq, P.nk, P.day
MIN = .01   # 금액이 이만큼은 달라져야 달라진 것으로 센다. 그 아래는 '조금 달라짐'

D = lambda s: datetime.date(int(s[:4]), int(s[4:6]), min(int(s[6:]), 28) if s[4:6] == '02' else int(s[6:]))
def gapd(a, b):
    try: return (D(b) - D(a)).days
    except ValueError: return 0
mon = lambda a, b: round(gapd(a, b) / 30.4375)

# ---------- 글 자르기
CUT = re.compile(r'(?:(?<=[다음임함됨])\.\s+|(?<=[다음임함됨])\.(?=[-*※(\d])|\s+[-–*※▶●○■□◦·ㆍ•]\s*(?=\S)|\s+(?=\(?\d{1,2}[.)]\s*[^\d\s])|\s+(?=[①-⑳])|\s+(?=[가-하][.)]\s)|\n)')
LEAD = re.compile(r"^(?:[-–*※▶●○■□◦·ㆍ•\s]+|\(?\d{1,2}[.)]\s*(?=\D)|[①-⑳]\s*|[가-하][.)]\s+|\(주\d*\)\s*)+")
def sents(t):
    out = []
    for s in CUT.split(re.sub(r'[ \t\xa0]+', ' ', t or '')):
        s = LEAD.sub('', s).strip().rstrip('.').strip()
        if len(s) > 3: out.append(s)
    return out
bone = lambda s: re.sub(r'[^가-힣a-z]', '', s.lower())

# ---------- 까닭 고르기
GEN = re.compile(r"단일판매|공급|판매|계약|금액|기간|종료일?|시작일?|만료일?|완료일?|변경|변동|정정|체결|도급|수정|공사비?|공시|납기일?|납품|투자|시설|일정|일자|연장|증액|감액|증가|감소|단축|내용|내역|사항|추가|확정|기재|조정|개정|갱신|수령|공문|합의서?|협의|통보|완료|상대방?|사유|제출|신고|보고|이사회|결의|결정|재공시|안내|신규|신청|유보|기한|만료|경과|해제|비밀유지|경영상|계속적?|도래|관련|기존|당초|최초|일부|규모|총액|잔여|해지|확대|축소|연기|지연|반영|발생|예정|현재|추후|시점|날짜|원화|해당|주요|투자판단|중요|기타|기준|구분|매출액|대비|비율|상기|본건?|차수|각각|따른|따라|의한|의해|인한|인해|위한|대한|경우|하여|하는|그에|이에|및|최종|실제|정산|이행|공개|결과|계획|준공|완공|착공|품목|항목|추진|금번|이번|당사|수주|재체결|재계약|종결|만기|통지|실적|결산|진행|현황|정보|처리|시점|사업|용역")
JO = re.compile(r'(?:으로|에서|부터|까지|에게|이며|으며|하고|되어|됨|함|임|건|시|중|원|일|등|의|을|를|이|가|은|는|과|와|에|로|도|한|된|할)+$')
def says(t):
    """정정사유가 까닭을 말하나. '계약금액 변경에 따른 정정'은 아무 말도 아니다. 낱말마다 토씨와 흔한 말을 떼고 두 글자가 남으면 말한 것"""
    t = re.sub(r'\([^)]*\)', lambda m: m[0] if len(m[0]) > 14 else ' ', t or '')
    return any(len(re.sub(r'[^가-힣A-Za-z]', '', JO.sub('', GEN.sub(' ', JO.sub('', w))).strip().split(' ')[0] if GEN.sub(' ', JO.sub('', w)).strip() else '')) >= 2 for w in re.split(r"[\s,./·ㆍ()\[\]'\"“”‘’:]+", t))
WHY = re.compile(r'여건|상황|조정 ?중|인해|인한|인하여|따른|따라|때문|영향|사유|위해|위하여|요청|반영|합의|미달|둔화|하락|상승|급락|급등|지연|중단|취소|철회|부족|인허가|민원|설계 ?변경|물가|감소|증가|추가|전환|축소|확대|종료|미이행|불이행|변경')
HARD = re.compile(r'여건으로|상황 ?변화|인해|인한|인하여|따른|따라|때문|영향|요청|반영|미달|둔화|급락|급등|위해|위하여|사유|부족|로 (?:계약금액|투자금액|금액|기간|종료일|물량|공급|투자비)[^.]{0,20}(?:감소|증가|변경|연장|조정)|(?:하여|되어|면서) ?[^.]{0,24}(?:감소|증가|연장|변경|조정|지연)')
JUNK = re.compile(r"최근 ?매출|자기자본(?!.*(?:인해|때문))|부가(?:가치)?세|VAT|변동(?:될|이 있을|할) ?수|변경(?:될|이 있을|할) ?수|달라질 ?수|조정될 ?수|가감될|적용 ?환율|환율 ?(?:기준|적용)|기준 ?환율|환율은|환산|최초 ?고시|매매기준율|관련 ?공시|유보|이사회 ?(?:결의일|의결)|공동수급|지분율|당사 ?(?:지분|분)|재무제표|정정 ?공시(?:할|하|를|토록| 예정)|재공시|지체 ?없이|예정(?:임|입니다|이며)?$|계약(?:체결)?일(?:자)?[은는]|수주일|대금 ?지급|지급 ?조건|선급금|계약금은|구성(?:됨|되)|계약기간[은의]? ?(?:종료일|시작일)?[은는은]? ?(?:최초|납품|계약|공사|상기|발주|착공|실착공|기준)|투자 ?목적|참석|하자 ?보증|착공일?(?:로)?부터|(?:하시기|참고|유의)|발주처와의 계약|기재 ?(?:하였|함|했)|일반관리|시행사|시공사|계약상대(?:방)?['\"’”]?[은는]|수 ?있(?:습니다|음|으며|는|다)|사유$|수 있$|미정으로|정정하(?:며|였|고)|정정(?:합니다|함|됨)$")
TAIL = re.compile(r"^(?:본|금번|이번|상기|동|당) ?(?:정정 ?공시|공시|정정|정정 ?신고)[은는]\s*")
LATER = re.compile(r"(?:[,，]|(?<=며)|(?<=고)|(?<=나))\s*(?:추후|향후|구체적|확정|변경|이후|관련)[^,]{0,60}(?:정정|재|추가)? ?공시(?:를)? ?(?:할|하|예정|토록|드리)[^,]*$")
def trim(s, n=150):
    """뜻이 바뀌지 않게: 앞머리(본 정정공시는)만 떼고, 길면 이어지는 말 앞에서 자르고 …을 붙인다"""
    s = LEAD.sub('', re.sub(r'\s+', ' ', s)).strip().strip('.: ')
    s = LEAD.sub('', re.sub(r'^[\[(<]?(?:주요 ?)?(?:계약 ?)?(?:금액|기간|종료일|투자기간|투자금액)? ?(?:정정|변경|해지|연장|지연|감액|증액)?의? ?(?:사유|이유)[\])>]? ?[:：)\]]\s*', '', s)); s = re.sub(r'(하였|했|있|되었|됐|합|입|됩)습?니$', lambda m: m[0] + '다', s)
    t = LATER.sub('', s); s = t.rstrip(' ,') + ' …' if t != s and len(t) > 12 else s   # '확정되면 정정공시 하겠습니다' 는 까닭이 아니다
    s = re.sub(r"^상기\s+", '', re.sub(r"^(?:상기\s*)?['\"‘“]?\d{1,2}\s?[.)]?\s?(?:항의?|번의?)?\s?(?:계약|투자|해지) ?내[역용]['\"’”]?(?:의|중|상)?\s*(?=['\"‘“]?(?:계약|투자|해지))", '', s)); s = re.sub(r"^['\"‘“]([^'\"’”]{2,14})['\"’”](?=[은는이의])", r'\1', s).replace('(원)', '', 1) if s[:14].count('(원)') or s[:1] in "'\"‘“" else s
    if len(s) <= n: return s
    k = [m.end() for m in re.finditer(r'(?:하였으며|했으며|되었으며|이며|으며|하며|되며|였고|었고|했고|하고|[다음함됨임][.,])\s', s[:n])]
    k = k[-1] if k and k[-1] > 40 else s[:n].rfind(' ')
    return s[:k].rstrip(' ,') + ' …'
def score(s):
    s = LATER.sub('', re.sub(r'(?:사유|이유) ?[:：]', '', s))
    if JUNK.search(s) or not WHY.search(s) or not says(s): return 0
    return 1 + 2 * bool(HARD.search(s)) + bool(re.search(r'감소하였|증가하였|감소함|증가함|감소했|증가했|연장|변경하|변경됨|줄|늘|낮|높|하락|미달', s)) + (len(s) > 24)

# ---------- 공시 한 장
ERR = re.compile(r'착오|오기|오류|오타|오기재|누락|단순 ?(?:기재|정정)|잘못|단위 ?(?:정정|수정)')
FIN = re.compile(r'(?:계약|공사|납품|공급|계약기간|용역|사업)(?:의|이|기간)? ?(?:조기 ?|중도 ?)?(?:만료|완료|종료|종결|만기|이행 ?완료)(?!일| ?예정| ?시점)|실제 ?(?:공급|이행|납품|매출|판매|수주|발주|거래|계약금액|투자|집행)|정산|준공 ?(?:금액|완료|에 따|으로)|최종 ?(?:공급|납품|매출|이행|발주|준공|투자|계약금액|금액|확정)|이행 ?금액|(?:공급|납품|이행|발주|매출|투자|집행) ?실적|실적 ?(?:반영|확정|금액)|투자 ?(?:완료|종료)(?!일)|공급 ?금액 ?확정|이행[률율]')
CUR = r'USD|US ?\$|U\$|\$|달러|불|EUR|€|유로|JPY|¥|엔화?|CNY|RMB|위안화?|GBP|파운드|SAR|AED|INR|VND|THB|SGD|HKD|KWD|QAR|OMR|MYR|IDR|PLN|AUD|CAD|TWD|NTD'
def money_f(t):
    """글 속의 외화 금액. {(통화, 숫자)}"""
    out = set()
    for m in re.finditer(rf'(?:({CUR})\s*([\d,]+(?:\.\d+)?)\s*(백만|만|억|천|million|mil|M|B)?|([\d,]+(?:\.\d+)?)\s*(백만|만|억|천|million|M)?\s*({CUR}))', t or '', re.I):
        v = float((m[2] or m[4]).replace(',', '') or 0) if re.search(r'\d', m[2] or m[4]) else 0; v *= {'백만': 1e6, 'million': 1e6, 'mil': 1e6, 'm': 1e6, 'b': 1e9, '만': 1e4, '억': 1e8, '천': 1e3}.get((m[3] or m[5] or '').lower(), 1)
        c = (m[1] or m[6]).upper().replace(' ', ''); c = 'USD' if c in ('USD', 'US$', 'U$', '$', '달러', '불') else 'EUR' if c in ('EUR', '€', '유로') else 'JPY' if c in ('JPY', '¥', '엔', '엔화') else 'CNY' if c in ('CNY', 'RMB', '위안', '위안화') else c
        if v >= 1e4: out.add((c, round(v)))
    return out
def leaf(code, no, doc):
    dt, title, x = doc; d = P.read(code, no, dt, title, x); R, b = P.body(x); d['fix'] = '정정' in P.sq(title)
    d['why0'] = next((r[1] for r in b if len(r) > 1 and re.match(r'^\d?\.?정정사유', sq(r[0]))), '') if b else ''
    i = next((k for k, r in enumerate(b) if sq(r[0]).startswith('정정항목')), None); T = []
    if i is not None:
        for r in b[i + 1:]:
            if len(r) >= 3: T.append([' '.join(dict.fromkeys(r[:-2])), r[-2], r[-1]])
            elif T and len(r) == 1 and r[0] not in ('-', ''): T[-1][2] += '\n' + r[0]
    d['tab'] = T; k = next((k for k, r in enumerate(R) if '투자판단과관련한' in sq(r[0]) or '투자판단에참고할' in sq(r[0])), None); N = []
    for r in R[k:] if k is not None else []:
        if '관련공시' in sq(' '.join(r))[:60]: continue
        if r[-1] and '투자판단과관련한' not in sq(r[-1]) and r[-1] not in N: N.append(r[-1])
    d['note'] = '\n'.join(N)
    if d['kind'] == 'end' and not d.get('why'): d['why'] = P.clean(P.field(R, '주요해지사유', '해지사유'))
    return d

capw = r'(?:톤|t(?:on)?s?(?:/년|/월)?|GWh|MWh|GW|MW|kW|K/월|천매|만매|매/월|장/월|대|천대|만대|본|KL|㎘|리터|L|㎡|평|MT|kg|Kg|억개|만개|개|Nm3|㎥|세대|실|배럴|BPD|KTA|kta)'
CAPN = re.compile(rf'(?:약\s*)?((?:연간?|월|일)?\s*(?:산|생산)?\s*[\d,]+(?:\.\d+)?\s*(?:만|천|억|백만|K|k)?\s*{capw}(?:\s*/\s*(?:년|월|일|yr|day))?)(?![가-힣A-Za-z]{{3}})')
CAPQ = re.compile(r'생산 ?능력|투자 ?규모|생산 ?규모|생산 ?량|CAPA|Capa|capa|증설 ?규모|생산 ?설비|생산 ?시설|시설 ?규모|설비 ?규모|제조 ?시설|공장|발전|건축 ?규모|연면적')
def caps(A, B):
    """만들 양이 달라졌나. 정정 앞뒤에서 숫자만 다른 문장을 찾는다"""
    sb = [s for s in sents(B) if CAPQ.search(s)]
    for a in sents(A):
        if not CAPQ.search(a) or not CAPN.search(a): continue
        for b in sb:
            m, n = CAPN.findall(a), CAPN.findall(b)
            if len(m) == 1 == len(n) and sq(m[0]) != sq(n[0]) and re.sub(r'[\d,.\s]', '', m[0]) == re.sub(r'[\d,.\s]', '', n[0]) and bone(CAPN.sub('', a))[:8] == bone(CAPN.sub('', b))[:8]: return [re.sub(r'\s+', ' ', m[0]).strip(), re.sub(r'\s+', ' ', n[0]).strip()]
    return None

# ---------- 이름, 상대, 곳
def short(s):
    s = re.sub(r'\s+', ' ', s or '').strip(); s = re.sub(r'\s*(?:중장기)?\s*(?:단일판매\s*[ㆍ·,]?\s*)?(?:공급|판매|도급|구매|납품)?\s*계약\s*(?:의?\s*체결)?$|\s*체결(?:의 건)?$|\s*의 ?건$', '', s) or s
    return s.strip(' -')
def who(s):
    s = re.sub(r'\s+', ' ', s or '').strip(); return re.sub(r'\s*\(?\s*(?:주식회사|㈜|\(주\)|\(유\))\s*\)?\s*', ' ', s).strip() or s
def place(t):
    m = re.search(r'(?:투자 ?)?(?:소재지|투자 ?장소|투자 ?지역|투자 ?위치|설치 ?장소|건설 ?위치|위치|주소|사업장 ?위치)\s*[:：은는]\s*([^\n]{2,60})', t or '')
    if not m: return ''
    s = re.split(r'\s[-*※]|\s\d{1,2}[.)]\s|[;]|(?<=[다음임])\.', m[1])[0]; s = re.sub(r'\(.*', '', s).strip()
    w = s.split(); return ' '.join(w[:3]) if w and re.search(r'[가-힣A-Za-z]', s) else ''
bi = lambda s: {s[i:i + 2] for i in range(len(s) - 1)}
def dice(a, b):
    a, b = bi(re.sub(r'\d', '', nk(a))), bi(re.sub(r'\d', '', nk(b))); return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0
near = lambda a, b: bool(a and b) and abs(a - b) <= max(2, abs(b) * 1e-6)


# ---------- 한 건
def pre(l):
    """정정표가 말하는 고치기 전의 금액과 끝나는 날. '정정후'가 새 본문과 같을 때만 믿는다. (금액 또는 None, 끝나는 날 또는 None). 없었다고 적었으면 0, '-' """
    a = e = None; num = lambda s: [int(q.replace(',', '')) for q in re.findall(r'\d{1,3}(?:,\d{3}){2,}|\d{7,}', s or '')]; dd = lambda s: [f'{y}{int(m):02d}{int(q):02d}' for y, m, q in re.findall(r'(\d{4})\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})', s or '')]
    for n, A, B in l['tab']:
        k = sq(n)
        if a is None and re.search('(계약|투자|공사|해지)금액|(계약|투자)내[역용]|금액', k + sq(A)[:14]) and not re.search('조건부|선급|공시유보|투자판단', k) and not re.match(r'^[\d.\s-]*(?:매출액|자기자본|최근)', k):
            x, y = num(A), num(B)
            if y and near(y[0], l.get('amt')): a = x[0] if x else 0 if P.sq(A) in P.EMPTY or '유보' in A else None
        if e is None and re.search('기간|종료|만료|납기|완료|완공|준공', k + sq(A)[:14]) and not re.search('유보|투자판단|결의', k):
            x, y = dd(A), dd(B)
            if (y and y[-1] == l.get('end')) or (not y and not l.get('end') and x and P.sq(B)[:6] in P.EMPTY | {'미정', '추후확정'}):
                if '시작' in k and '종료' not in k: continue
                e = x[-1] if x and (len(x) > 1 or '종료' in k + A or not re.search('시작', k + A)) else '-' if not x else None
    return a, e
RATE = {'USD': (1000, 1650), 'EUR': (1150, 1850), 'JPY': (8, 13), 'CNY': (155, 230), 'GBP': (1400, 2100)}
def fx(l):
    """계약금액에 맞는 외화 금액 (통화, 숫자). 글의 숫자에 그 통화의 환율을 곱해 계약금액이 되는 것"""
    a = l.get('amt') or 0
    C = [(c, v) for c, v in sorted(money_f(l['note'])) if c in RATE and v and RATE[c][0] <= a / v <= RATE[c][1]]; return max(C, key=lambda z: z[1]) if C else None
def fresh(l, old):
    """이번 정정에서 새로 생긴 설명 문장. 숫자만 달라진 문장은 새 문장이 아니다"""
    o = {bone(s) for s in sents(old['note'] if old else '')} | {bone(s) for t in l['tab'] for s in sents(t[1])}
    return [s for s in dict.fromkeys(sents('\n'.join(t[2] for t in l['tab'] if re.search('투자판단|기타|참고', t[0]))) + sents(l['note'])) if bone(s) not in o and bone(s)]
AQ, EQ = re.compile(r'금액|단가|물량|투자비|투자금|공사비|수량|판가|가격|규모|감소|증가|증액|감액|미달|실적|환율|설계|물가'), re.compile(r'기간|일정|납기|준공|완공|종료|연기|지연|조정|여건|연장|공기|착공|지체|상황|늦')
def because(l, old, what):
    """[문장, 접수번호] 많아야 둘. what: a 금액, e 끝나는 날"""
    out = []; Q = AQ if what == 'a' else EQ; w = trim(l['why0'], 120)
    N = [(score(s), -i, s) for i, s in enumerate(fresh(l, old))]; N = [z for z in N if z[0] >= 3 and (Q.search(z[2]))]
    if N: out.append(trim(max(N)[2]))
    if says(w) and not ERR.search(w) and '유보' not in w and not re.search('협의 ?중|추후', w) and not (out and (dice(out[0], w) > .6 or nk(w) in nk(out[0]))): out.append(w)
    return [[t, l['no']] for t in out]
CUTQ = re.compile(r'해지')
VATIN, VATEX = re.compile(r'(?:부가(?:가치)?세|VAT|V\.A\.T)[^.]{0,6}포함', re.I), re.compile(r'(?:부가(?:가치)?세|VAT|V\.A\.T)[^.]{0,8}(?:제외|별도|미포함)', re.I)
def endwhy(l):
    w = trim(l.get('why') or '', 150); out = [w] if w and (says(w) or re.search('상대|발주|고객|거래처|통보|합의|요청|불이행|미이행|미지급|만료|종료|당사', w)) else []
    if not out or len(out[0]) < 14:
        N = [(score(s) + bool(CUTQ.search(s)), -i, s) for i, s in enumerate(sents(l['note'])) if CUTQ.search(s) and not re.search(r'해지 ?금액|해지일|해지내역|예정|대한 해지 ?공시', s)]; N = [z for z in N if z[0] >= 4]
        if N and not (out and dice(out[0], N[0][2]) > .7): out.insert(0, trim(max(N)[2]))
    return [[t, l['no']] for t in out[:2]]
SUP = re.compile(r'이행|기성|공급|납품|수금|수행|정산|매출|완료|판매|선적|출고|집행|진행')
def sold(l, a):
    """해지까지 공급한 몫. (원, 글에서 확인했나). a = 해지 전 계약금액"""
    c = l.get('amt') or 0; rest = a - c if a and c and c < a * .995 else 0
    for s in sents(l['note']):
        if not SUP.search(s): continue
        for m in re.finditer(r'\d{1,3}(?:,\d{3}){2,}|\d{7,}', s):
            v = int(m[0].replace(',', '')); left = s[max(0, m.start() - 26):m.start()]
            if rest and abs(v - rest) <= rest * .03: return v, 1
            if a and .001 * a < v < a * .999 and re.search(r'(?:기 ?)?(?:이행|기성|공급|납품|수행|판매|매출)[^\d]{0,16}$', left) and not re.search(r'미 ?(?:이행|공급|납품|수행|집행)|잔여|해지|외환|환율|총 ?계약|계약 ?금액|매출액', left) and '원' in s[m.end():m.end() + 2]: return v, 1
    if rest and re.search(r'(?:이행|기성|공급|납품|수행|판매|매출|완료|수금|집행)[^.]{0,30}(?:제외|차감|뺀|공제)|잔여|미이행|미공급|미납품|남은|잔액|잔금', l['note'] + (l.get('why') or '')): return rest, 1
    return rest, 0
DROP = re.compile(r'철회|취소|백지화|중단|포기'); PART = re.compile(r'잔여|일부|잠정|해제|재개|일시|품목|물량|수량')
ENDS = re.compile(r'계약 ?(?:을 ?)?해지|계약 ?취소|계약 ?철회|에 따른 철회|합의 ?해지|해지를 통보|해지 요청')
def item(d, LF):
    """한 묶음(d: deal.json 한 줄)에서 처음과 지금. LF(접수번호) → leaf"""
    N = [h[1] for h in d['hist']] if d.get('hist') else [d['no']]; L = [LF(n) for n in N]; L = [l for l in L if l]
    if not L: return None
    f, z = L[0], L[-1]; kind = 'i' if d['kind'] == 'invest' else 'o'; V = [[l['date'], l['no'], l.get('amt'), l.get('end', ''), l] for l in L]; lost = f['fix'] and f['kind'] != 'end'
    if lost:
        a, e = pre(f)
        if a is not None or e is not None: V.insert(0, [f.get('first', ''), '', f.get('amt') if a is None else a or None, f.get('end', '') if e is None else '' if e == '-' else e, None])
    # 착오를 고친 정정: 그 앞의 같은 값들을 고친 값으로 바꾼다
    err = set()
    for i in range(1, len(V)):
        l = V[i][4]; w = l['why0']
        if not (ERR.search(w) and not re.search(r'(?:변경|연장|증액|감액|지연)(?!.{0,6}(?:오기|착오|오류|누락))', ERR.sub('', w) if '및' in w or ',' in w else '')): continue
        err.add(i)
        for c in (2, 3):
            o, n = V[i - 1][c], V[i][c]
            if o != n:
                j = i - 1
                while j >= 0 and V[j][c] == o: V[j][c] = n; j -= 1
    H, prev = [], None
    for i, v in enumerate(V):
        tag = 'e' if i in err else 'x' if not v[4] else '' if i == 0 or (v[2] or 0) != (prev[2] or 0) or v[3] != prev[3] else 'h'
        H.append([v[0], v[1], v[2] or 0, v[3], tag]); prev = v
    A = [v for v in V if v[2]]; E = [v for v in V if v[3]]; a0, a1 = (A[0][2], A[-1][2]) if A else (0, 0); e0, e1 = (E[0][3], V[-1][3]) if E else ('', '')
    o = {'t': kind, 'd': V[0][0] if lost and V[0][0] else f['date'], 'no': N[0], 'n': short(z.get('name') or d.get('name') or f.get('name') or ''), 'a0': a0, 'e0': e0}
    w = next((x for x in (z.get('who'), d.get('who'), *[l.get('who') for l in L]) if x), '')
    if w: o['w'] = who(w)
    st = z.get('start') or f.get('start') or ''; pl = place(z['note']) or place(f['note'])
    if st: o['b'] = st
    if kind == 'i' and pl: o['p'] = pl
    if z.get('sub') or f.get('sub'): o['s'] = who(z.get('sub') or f.get('sub'))
    if lost: o['l'] = 1
    if d.get('rel'): o['r'] = d['rel']
    # 품목이 바뀜
    for l in L:
        for n, x, y in l['tab']:
            k = sq(n)
            if re.search('계약명|투자대상|공급계약내용|공급계약구분$', k) and '금액' not in k and sq(x) not in P.EMPTY and sq(y) not in P.EMPTY and '유보' not in x and not re.search('유보|공개|해제|비밀', l['why0']) and not re.match(r'^[\d\s-]+$|단일판매|상품 ?공급$|용역 ?제공$|공사 ?수주$|제품$|체결계약명', x.strip()) and len(x) < 90 and len(y) < 90 and dice(x, y) < .72 and not ERR.search(l['why0']) and bi(nk(short(x))) != bi(nk(short(y))):
                o.setdefault('n0', short(x)); o['nd'] = l['date']
            if re.search('계약상대', k) and '관계' not in k and sq(x) not in P.EMPTY and sq(y) not in P.EMPTY and '유보' not in x and len(x) < 70 and re.search('[가-힣A-Za-z]', x) and not re.search('공개|비공개|비밀|업체|제약사|회사$|기업$|기업 |- -', x) and not re.search('유보|공개|해제|비밀', l['why0']) and dice(x, y) < .3 and not ERR.search(l['why0']) and not nk(who(x)) in nk(who(y)) and not nk(who(y)) in nk(who(x)): o.setdefault('w0', who(x.split(' - ')[0]))
    if len(H) > 1: o['h'] = H
    stepA = [(V[i][2] - V[i - 1][2], i) for i in range(1, len(V)) if V[i][2] and V[i - 1][2] and V[i][2] != V[i - 1][2] and i not in err]
    stepE = [(gapd(V[i - 1][3], V[i][3]) if V[i][3] and V[i - 1][3] else 9e4 if not V[i][3] and V[i - 1][3] else 0, i) for i in range(1, len(V)) if V[i][3] != V[i - 1][3] and i not in err]
    old = lambda i: V[i - 1][4] if i else None
    def why(S, up, what):
        """가장 크게 달라진 정정부터 까닭이 있는 것을 찾는다"""
        for _, i in sorted(S, key=lambda z: (-(z[0] if up else -z[0]), -z[1])):
            y = because(V[i][4], old(i), what)
            if y: return y
        return []
    c = d.get('cut'); hid = z.get('hold') or re.search(r'유보', z['note']) and not z.get('end')
    if d['kind'] == 'end': c = [z['date'], z['no'], z.get('amt'), z.get('why', '')]; o['a0'] = 0; o['h0'] = 1; o.pop('l', 0)
    if a1 and a0 and a1 != a0: o['a1'] = a1
    if e1 != e0 and (e1 or not hid): o['e1'] = e1
    y = []
    if c:
        l = LF(c[1]) if c[1] != z['no'] else z; s, sure = sold(l, a1) if d['kind'] != 'end' else (0, 0); s, sure = (0, 0) if s and (VATIN.search(l['note']) and VATEX.search(z['note']) or VATEX.search(l['note']) and VATIN.search(z['note'])) else (s, sure); o['k'] = 'cut'; o['c'] = [c[0], c[1], l.get('amt') or 0, s, sure]
        if re.search(r'(?:일부|부분) ?해지', (l.get('name') or '') + (l.get('why') or '') + l['note']) and not sure and s: o['c'].append(1)   # 계약의 일부만 해지
        y = endwhy(l); q = l.get('who')
        if q and not o.get('w'): o['w'] = who(q)
    else:
        R = (a1 / a0 - 1) if a0 and a1 else 0; big = abs(R) >= MIN; m = mon(e0, e1) if e0 and e1 else 0; tbd = bool(e0 and not e1 and 'e1' in o)
        wt = lambda i: V[i][4]['why0'] + '\n' + '\n'.join(s for s in fresh(V[i][4], old(i)) if not re.search('예정|수 있|할 계획', s))
        last = stepA[-1][1] if stepA else 0; fin = 0
        if stepA and big:
            t = V[last][4]; w0 = t['why0']; past = (V[last - 1][3] or V[last][3] or '99999999'); done = t['date'] >= past or gapd(t['date'], past) <= 100
            fin = bool(FIN.search(w0) and (done or re.search('실제|정산|이행|실적|최종', w0))) or bool(done and re.search(r'실제 ?(?:공급|이행|납품|매출|판매|발주|집행|투자)|이행 ?(?:완료|금액)|(?:계약|공사|공급|납품)(?:이|기간)? ?(?:종료|완료|만료)(?!일)[^.]{0,30}(?:금액|정산|확정|반영|종료)|정산 ?(?:금액|합의|결과)|이행[률율][^.]{0,20}(?:종결|종료|완료)', wt(last))) or bool(R < 0 and re.search(r'계약[^.]{0,8}(?:조기|중도) ?종료', wt(last)))
        v0, v1 = (fx(A[0][4]) if A and A[0][4] else None), (fx(A[-1][4]) if A else None)
        if v0 and v1 and v0[0] == v1[0]: o['f'] = [v0[0], v0[1], v1[1]]
        w1 = V[last][4]['why0'] if last else ''
        same_f = 'f' in o and near(v0[1], v1[1]); fxo = big and abs(R) < .4 and (same_f or bool(re.search('환율', w1)) and not re.search('물량|수량|단가|추가|설계', w1) and 'f' not in o)
        o['k'] = 'fin' if fin else 'fx' if fxo else 'amt' if big else 'tbd' if tbd else 'day' if abs(m) >= 1 else 'tiny' if (R or 'e1' in o) else 'same'
        if kind == 'i' and z['fix'] and DROP.search(z['why0']) and not PART.search(z['why0']): o['k'] = 'drop'; o['dd'], o['dn'] = z['date'], z['no']
        if kind == 'o' and z['fix'] and ENDS.search(z['why0']) and not PART.search(z['why0']) and not re.search('유보|비밀|분리|조건', z['why0']): o['k'] = 'cut'; o['c'] = [z['date'], z['no'], a1 if a1 == a0 else 0, 0, 0]
        if tbd: o['u'] = 1
        elif abs(m) >= 1: o['m'] = m
        if big: y += why(stepA if not fin else [z for z in stepA if z[1] == last], R > 0, 'a')
        if tbd or abs(m) >= 1:
            for t in why([z for z in stepE if (z[0] > 0) == (m > 0 or tbd) and (z[0] != 9e4 or tbd or True)], m > 0 or tbd, 'e'):
                if all(dice(t[0], x[0]) < .8 for x in y): y.append(t)
        if o['k'] in ('drop', 'cut') and says(z['why0']): y = [[trim(z['why0']), z['no']]]
        for i in range(1, len(V)):   # 만들 양
            if i in err: continue
            A_ = '\n'.join(t[1] for t in V[i][4]['tab'] if re.search('투자|기타|규모', t[0])); B_ = '\n'.join(t[2] for t in V[i][4]['tab'] if re.search('투자|기타|규모', t[0])); q = caps(A_, B_) if kind == 'i' else None
            if q: o['q'] = [o['q'][0] if 'q' in o else q[0], q[1]]
        if 'q' in o and sq(o['q'][0]) == sq(o['q'][1]): del o['q']
    # 화면에 적을 날: 달라진 마지막 공시
    ch = [i for _, i in stepA + stepE]; k = max(ch) if ch else 0
    if not c and k and 'dd' not in o: o['dd'], o['dn'] = V[k][0], V[k][1]
    if y: o['y'] = y[:2]
    return {k: v for k, v in o.items() if k in ('a0', 'e0', 'n') or v not in ('', None, 0)}


# ---------- 회사 하나
KIN = re.compile(r'최대주주|계열|특수관계|종속|자회사|관계기업|관계회사|모회사|지배')
def years(A):
    """최대주주나 계열사와 해마다 새로 맺는 계약을 따로 모은다. 기간이 열세 달 안쪽이고 이름과 상대가 같고 시작한 해가 둘 이상"""
    K = [o for o in A if o['t'] == 'o' and not re.search(r'공사|신축|건설|PJT|프로젝트|Project|구축|턴키|설계', o['n'], re.I) and gapd(o['b'] if o.get('b') else o['d'], o.get('e1') or o['e0'] or o['d']) <= 550 and o.get('w') and o.get('k') != 'cut' and (not o.get('b') or not o.get('e0') or 0 < gapd(o['b'], o['e0']) <= 400)]; kin = {nk(o['w']) for o in A if KIN.search(o.get('r') or '')}; used, G = set(), []
    for o in K:
        if id(o) in used or nk(o['w']) not in kin: continue
        g = [x for x in K if id(x) not in used and nk(x['w']) == nk(o['w']) and dice(x['n'], o['n']) >= .55]
        if len({(x.get('b') or x['d'])[:4] for x in g}) >= 2: G.append(g); used |= {id(x) for x in g}
    for x in K:   # 이름이 조금 다른 것도 같은 상대의 같은 일이면 함께
        if id(x) not in used:
            for g in G:
                if nk(g[0]['w']) == nk(x['w']) and any(dice(x['n'], y['n']) >= .5 for y in g): g.append(x); used.add(id(x)); break
    for i, g in enumerate(G):
        for x in g: x['g'] = i + 1
def merge(A):
    """해지 공시를 고친 공시(상대 이름을 뒤늦게 밝힘)를 이미 해지된 계약에 합친다"""
    out = []
    for o in A:
        if o.get('h0'):
            m = next((x for x in out if x.get('k') == 'cut' and x.get('b') == o.get('b') and (near(x['c'][2], o['c'][2]) or dice(x['n'], o['n']) > .7 and x.get('e0') == o.get('e0')) and x is not o), None)
            if m:
                if o.get('w') and not m.get('w'): m['w'] = o['w']
                m.setdefault('h2', []).append([o['c'][0], o['c'][1]]); continue
        out.append(o)
    return out
DONE = re.compile(r'(?:준공|완공|증설|신축|투자|설치|구축)(?:을|를|이|가)? ?(?:완료|마치|마쳤|마무리)|(?:준공|완공)(?:하였|했|되었|됐|하여|함$|됨$|식)|상업 ?(?:가동|생산)(?:을|를)? ?(?:개시|시작)|가동(?:을|를)? ?(?:개시|시작)(?:하였|했|함|하여)|양산(?:을|를)? ?(?:개시|시작)(?:하였|했|함|하여)')
NOT = re.compile(r'예정|계획|목표|추진 ?중|건설 ?중|진행 ?중|위해|전망|할 것|하고자|하려|못')
def reports(web, c):
    """앱에 이미 있는 보고서 문장 (public/asktxt, public/txd)"""
    out = []
    for d in ('asktxt', 'txd'):
        p = f'{web}/{d}/{c}.js'
        if os.path.exists(p):
            t = open(p).read()
            try: j = json.loads(t[t.index('=', t.index('[')) + 1:].rstrip().rstrip(';'))
            except ValueError: continue
            out += [(s[1], '사업보고서') for s in j['s']] if d == 'asktxt' else [(s[2], '사업보고서') for s in j['L'] if len(s) > 2 and isinstance(s[2], str)]
    return [z for z in out if DONE.search(z[0])]
STOP = set('제조 설비 생산 시설 공장 투자 신규 증설 신설 건설 구축 확대 확보 능력 사업 제품 대응 위한 설립 신축 라인 취득 및'.split())
def done(o, rep, now, L):
    """끝나는 날이 지난 시설투자: 다 지었다는 글을 찾는다. 곳(시, 군) 이름과 품목이 함께 있고 시작한 해 뒤의 일일 때만"""
    for l in reversed(L):
        for s in sents(l['why0'] + '\n' + l['note']) if l['fix'] else []:
            if DONE.search(s) and not NOT.search(s) and not re.search(r'완료 ?(?:일자|일정|시기)|\d ?공장[^.]{0,12}완료로|기존 ?설비', s) and (gapd(o.get('e1') or o['e0'], l['date']) > -120 or re.search('시점|완료일', s)): return [trim(s, 120), l['no']]
    pl = [re.sub(r'(?:특별자치시|광역시|특별시|시|군|도|구|읍|면)$', '', w) for w in re.findall(r'[가-힣]{2,}(?:시|군|읍|면|동|구)?', o.get('p') or '')]; pl = [w for w in pl if len(w) >= 2 and w not in ('경기', '충청북', '충청남', '전라북', '전라남', '경상북', '경상남', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '국가산업단지', '산업단지', '일반산업단지', '대한민국')]; it = [w for w in re.findall(r'[가-힣A-Za-z]{2,}', o['n'] + ' ' + (o.get('v') or '')) if w not in STOP]
    for s, src in rep:
        for q in sents(s):
            if not DONE.search(q) or NOT.search(q) or len(q) > 260: continue
            y = [int(v) for v in re.findall(r'(20\d\d)년', q)]; b = int((o.get('b') or o['d'])[:4])
            if y and max(y) >= max(b, int((o.get('e1') or o['e0'])[:4]) - 1) and any(w in q for w in pl) and any(w in q for w in it): return [trim(q, 140), src]
    return None
def company(c, items, docs, web, now):
    memo = {}
    def LF(n):
        if n not in memo: memo[n] = leaf(c, n, docs[n]) if n in docs else None
        return memo[n]
    A = []
    for d in items:
        o = item(d, LF)
        if not o or not o['n'] and not o['a0'] or not o['a0'] and o['k'] in ('same', 'tiny') and not o['e0']: continue   # 이름도 금액도 날도 숨긴 것
        if o['t'] == 'i' and (o.get('e1') if 'e1' in o or 'u' in o else o['e0']) and (o.get('e1') or o['e0']) < now and o['k'] not in ('drop',): 
            z = done(o, reports(web, c), now, [LF(h[1]) for h in d.get('hist', [[0, d['no']]]) if h[1] in docs]); o['z'] = z or 0
        A.append(o)
    A = merge(sorted(A, key=lambda o: (o['d'], o['no']))); years(A); return A
CH = ('cut', 'drop', 'fin', 'fx', 'amt', 'tbd', 'day')
def total(A):
    """회사 요약. 되풀이 계약과 처음 계약을 못 본 해지는 합에서 뺀다"""
    B = [o for o in A if 'g' not in o]; f = lambda t: [len(L := [o for o in B if o['t'] == t]), sum(o['k'] in CH for o in L)]; a = b = n = 0
    for o in B:
        if o['t'] == 'o' and o['a0'] and o['k'] in ('cut', 'fin', 'fx', 'amt'): n += 1; a += o['a0']; b += o['c'][3] if o['k'] == 'cut' else o.get('a1', o['a0'])
    return {'o': f('o'), 'i': f('i'), 'n': n, 'a': a, 'b': b}
def main(src, dst, only=()):
    deal = json.load(gzip.open(HERE + '/deal.json.gz')); web = HERE + '/../public'; now = json.load(open(HERE + '/../src/live.json'))['asof']; ALL, name = {}, {}
    for f in sorted(glob.glob(src + '/*.json.gz')):
        c = os.path.basename(f)[:-8]; docs = json.load(gzip.open(f)); h = [re.match(r'## ([^/\n]+)/', x[2]) for _, x in sorted(docs.items())[-3:]]; h = [m[1] for m in h if m]
        if h: name[c] = h[-1].strip()
        if c in deal and (not only or c in only): ALL[c] = company(c, deal[c], docs, web, now)
    code = {nk(who(n)): c for c, n in name.items()}
    for c, A in ALL.items():   # 지주회사와 자회사가 같은 일을 둘 다 낸 것
        for o in A:
            t = code.get(nk(o.get('s') or '')); 
            if not t or t == c: continue
            o['sc'] = t
            for x in ALL.get(t, []):
                if x['t'] == o['t'] and x.get('b') == o.get('b') and (near(x['a0'], o['a0']) or near(x.get('a1', x['a0']), o.get('a1', o['a0']))) and (x['a0'] or x['n'] == o['n']): o['tw'] = 1; x.setdefault('up', c); break
    os.makedirs(dst, exist_ok=True); size = 0
    for c, A in ALL.items():
        p = f'{dst}/{c}.js'
        if not A:
            if os.path.exists(p): os.remove(p)
            continue
        t = f'(window.PROVOW=window.PROVOW||{{}})["{c}"]=' + json.dumps({'d': now, 's': total(A), 'i': A}, ensure_ascii=False, separators=(',', ':')) + '\n'; size += len(t.encode())
        if not os.path.exists(p) or open(p).read() != t: open(p, 'w').write(t)
    if not only:
        for p in glob.glob(dst + '/*.js'):
            if not ALL.get(os.path.basename(p)[:-3]): os.remove(p)
    X = [o for A in ALL.values() for o in A]; W = [o for o in X if o['k'] in CH]
    print('회사', sum(bool(A) for A in ALL.values()), '건', len(X), '갈래', dict(collections.Counter((o['t'], o['k']) for o in X)), f'{size / 1e6:.1f}MB')
    print('달라진 건', len(W), '까닭 찾음', sum('y' in o for o in W), {k: f"{sum('y' in o for o in W if o['k'] == k)}/{sum(o['k'] == k for o in W)}" for k in CH}, '달라진 것 있는 회사', sum(any(o['k'] in CH for o in A) for A in ALL.values()))
    print('되풀이', sum('g' in o for o in X), '자회사 일', sum('s' in o for o in X), '둘 다 낸 것', sum('tw' in o for o in X), '처음을 못 봄', sum('l' in o for o in X), '처음 계약 없는 해지', sum('h0' in o for o in X), '품목 바뀜', sum('n0' in o for o in X), '만들 양 바뀜', sum('q' in o for o in X), '날이 지난 시설', sum('z' in o for o in X), '다 지었다는 글', sum(bool(o.get('z')) for o in X))
    return ALL

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
