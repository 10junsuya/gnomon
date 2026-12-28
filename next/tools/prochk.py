"""고객, 경쟁, 생산, 매입 읽기가 같이 쓰는 검사. AI 없음. 원문에 없는 글자는 만들지 않아요."""
import json, os, re
import prodenom
CHG = re.compile(r'증 ?감|증 ?가 ?[율률액]|성 ?장 ?[율률]|신 ?장 ?[율률]|대 ?비$|감 ?소 ?[율률]')   # 비중이 아니라 늘고 준 폭
MANY = re.compile(r'(?:\s|\)|(?<=[가-힣A-Za-z㈜]))(?:외|外|등)\s*(?:\d+\s*(?:개|곳|사|업체|명).{0,8}|다수)?\s*(?:\([^)]*\))?$')
def many(raw):
    """'한화시스템(주) 외', '삼성전자 등'처럼 뒤에 다른 회사가 더 있나"""
    raw = raw.strip(); return bool(MANY.search(raw)) and not re.search(r'(?:해외|국외|이외|제외|균등|평등|초등|고등|중등|신호등|유등|조명등|가로등)$', raw)
COLLAB = re.compile(r'협업|실증|공동 ?(?:개발|연구)|업무 ?협약|MOU'); SOLD = re.compile(r'납품|공급|판매|매출|수주|거래 ?처|고객|도입|구매|계약|수출')
def collab(z): return bool(COLLAB.search(z)) and not SOLD.search(z)
RIVAL = re.compile(r'^[^|]{0,8}경쟁 ?(?:제품|약물|품목|의약품)[^|]{0,6}\|')
GENERIC = re.compile(r'없음|검사$|경구제|진통제|유사제|의약품|항암제|미출시|출시|오리지널|주사제$|^제제$|^구|^현|이상|이하')
def rivals(row):
    """'경쟁제품 | 킴리아(노바티스), 예스카타(길리어드)' → [(제품, 회사)]. 회사인지는 부르는 쪽이 아는 이름으로 한 번 더 봐요"""
    if not RIVAL.search(row): return []
    out = []
    for m in re.finditer(r"([A-Za-z가-힣][A-Za-z가-힣0-9®™&.\- ]{0,40}?)\s*[®™]?\s*\(([^()]{2,40}(?:\([^()]*\))?[^()]{0,6})\)", row.split('|', 1)[1]):
        a, b = m[1].strip(' -'), re.sub(r'\s*(?:등|사)$', '', m[2].split(',')[0].strip())
        if GENERIC.search(a) or GENERIC.search(b) or re.search('[가-힣]', a) and not re.search('[가-힣]', b): continue   # 한글 이름(영문)은 같은 이름을 두 번 적은 것
        if len(a) > 40 or re.search(r'개발 ?중|^LOXO', a + b): continue
        out.append((a, b))
    return out
PHARM = re.compile(r'(?:제약|바이오|팜텍|약품|파마|연구소|메디칼|메디텍|테라퓨틱스|비앤피|애브비|릴리|노바티스|로슈|화이자|길리어드|비아트리스|인겔하임|디파마텍)㈜?$')
def firm(n, why):
    """괄호 안이 회사인가. GS(길리어드 사이언스)처럼 세 글자 아래 영문은 다른 상장사와 겹쳐 안 써요"""
    return not re.fullmatch(r'[A-Z]{1,3}|[A-Z]+-\d+', n) and bool(why or PHARM.search(n))
LANDROW = re.compile(r'중도금|잔금|계약금|지급 ?일|상환 ?일|차입|토지|매매 ?대금|양수도|합병')
SITE = re.compile(r'시공 ?(?:실적|계획)'); MACHINE = re.compile(r'설비 ?명|기계 ?명|장비 ?명|보유 ?대수|설비 ?대수')
def revenue(path):
    """prokr.js 에서 한 해 매출(원). 12월 결산이고 네 분기가 다 있을 때만"""
    t = open(path, encoding='utf-8').read()   # 없으면 멈춰요. 조용히 넘어가면 분모가 모두 '모름'이 되는데 아무도 모르게 돼요
    P = json.loads(re.sub(r';?\s*$', '', t.split('window.PROKR=', 1)[1].split('\n')[0]))
    if len(P['co']) < 2000: raise ValueError(f"재무 자료의 회사가 {len(P['co'])}곳뿐이에요")
    def f(c, y):
        v = P['co'].get(c)
        if not v or v[4] != '12': return None
        r = dict(zip(P['Q'][v[6]:], v[7])); q = [(r.get(f'{y}Q{i}') or [None])[0] for i in (1, 2, 3, 4)]
        return None if None in q else sum(q) * 1e8
    return f
def cover(rows):
    """표마다 읽은 금액 ÷ 표에 적힌 합계. rows: [(표 번호, 금액, 합계)] → {표 번호: (비율 %, 꼬리표)}
    ok 98~102%, part 그 아래(일부만 읽음), over 그 위(윗줄과 아랫줄을 같이 셈), na 합계 줄 없음"""
    got, tot = {}, {}
    for t, a, v in rows: got[t] = got.get(t, 0) + (a or 0); tot[t] = tot.get(t) or v
    out = {}
    for t in got:
        if not tot[t]: out[t] = (None, 'na'); continue
        p = got[t] / tot[t] * 100; out[t] = (round(p, 1), 'ok' if 98 <= p <= 102 else 'part' if p < 98 else 'over')
    return out
BASE = {'회사 전체': '전체', '별도': '본사', '일부': '일부', '비중 아님': 'x', '연결보다 큼': '모름', '모름': '모름'}
def base(L, i, s, rev, name):
    """비중의 분모: 전체(연결이나 개별 매출), 본사(별도), 일부(부문이나 자회사), 모름, x(비중이 아님)"""
    g, why, _ = prodenom.denom(L, i, s, rev, '', name); return BASE[g], why
CAPNO = re.compile(r'단 ?위|현 ?황|원 ?재 ?료|매 ?입|사 ?항|추 ?이|기 ?준|내 ?역|변 ?동|가 ?격|등$|20\d\d|제? ?\d+ ?기|(?<![가-힣])당 ?기|(?<![가-힣])전 ?기|참조|주 ?\d|습니다|이하|주요|품목|합계|부재료|재료|내용$|분석|생산|능력|자산 ?항목|유형 ?자산|토지|수 ?량|금 ?액|가동|^(?:연 ?결|별 ?도|개 ?별)$')
def caption(L, i, a):
    """표 바로 위의 짧은 제목에서 (어느 회사나 사업의 표인가, 몇 년 표인가)"""
    C = [q for l in L[i:a] for q in l.split('|')]; b = i - 1
    while b >= 0 and i - b <= 4 and '|' not in L[b]: C.append(L[b]); b -= 1
    ent = yr = ''
    for c in C:
        c = c.strip()
        if not c or len(c) > 40: continue
        m = re.match(r'^(?:[■□▣◆◇●○▶▷-]\s*|[(<\[【]?[\d가-하①-⑨]{1,2}[)>\].】]?\s*)?[\[<(【〈]?\s*(?:제 ?\d+ ?기\s*\(?)?(20\d\d) ?년도?\s*[)\]>】〉]?.{0,10}$', c)
        if m and not yr: yr = m[1]
        m = re.match(r'^(?:[■□▣◆◇●○▶▷]\s*[\[<【〈]?|[\[<【〈])\s*([^|\[\]<>【】〈〉]{2,28}?)\s*[\]>】〉]?$', c)
        if not m: m = re.match(r'^((?:㈜|\(주\)|주식회사)?\s?[^|(]{2,24}?(?:유한공사|주식회사|㈜|\(주\)|Inc\.?|Ltd\.?|GmbH)|(?:㈜|\(주\)|주식회사 )[^ |(]{2,20}|PT\. [A-Za-z ]{3,30})$', c)
        if m and not ent and not CAPNO.search(m[1]): ent = re.sub(r'^(?:연결 ?대상 ?)?종속 ?회사 ?: ?|의 내용$|\s*\(\d\).*$', '', re.sub(r'^\(?(?:\d{1,2}|[가-하])[).]\s*', '', m[1].strip())).strip()
    return ent, yr

def foot(text):
    """칸 안에서 '(*1)' 앞에 줄이 바뀐 것: '58,283천M/H\\n(*1) | 61,767천M/H' (HD한국조선해양 조선 106.0%)"""
    return re.sub(r'\n(\((?:\*|주)\s?\d+\))(?= ?\|)', r' \1', text)
def join(text):
    """칸 안에서 줄이 바뀌어 두 줄로 쪼개진 표 줄을 다시 이어요"""
    HD = re.compile(r'^\s*(?!\(주\))(?:[(<\[【]?(?:\d{1,2}|[가-하])[).\]]|[①-⑳■□◆◇●○▶▷※▲*\[【<(ㅇ-]|주 ?\d*\)|단 ?위|합 ?계|소 ?계|총 ?계)|단 ?위\s*[:;]|현황|내역|추이|기준')
    def NEWROW(a, b):   # '… | 한화임팩트 삼남석유화학,' 다음이 'MEG | 원재료 | 101,234 | … | 매입처' 처럼 스스로 다 갖춘 줄
        A, B = a.split('|'), b.split('|'); return len(B) >= 3 and len(B) >= len(A) - 1 and re.search(r'\d,\d{3}', a) and re.search(r'\d,\d{3}', b) and not re.search(r'\d,\d{3}', B[0])
    T = text.split('\n'); L = []; i = 0
    while i < len(T):
        b = T[i]; a = L[-1] if L else ''; c = T[i + 1] if i + 1 < len(T) else ''; i += 1
        if '|' in a and b.strip() and re.search(r'[^|\s]\s*,\s*$', a) and not HD.search(b) and not NEWROW(a, b): L[-1] = a.rstrip() + ' ' + b.strip(); continue   # 쉼표로 끝난 칸은 다음 줄로 이어져요
        if '|' in a and re.search(r'\| ?20\d\d ?년도?\s*$', a) and re.match(r'제 ?\d+ ?기\s*(?:\| ?20\d\d ?년|$)', b): L[-1] = a.rstrip() + ' ' + b.strip(); continue   # '2025년' 다음 줄에 '제12기 | 2024년'
        if '|' in a and '|' in c and b.strip() and '|' not in b and len(b) <= 12 and not re.search(r'\d,\d{3}|\d ?%', a) and re.search(r'\d,\d{3}|\d ?%', c) and re.search(r'20\d\d|기\b|매입|금액', a) and re.search(r'조건|비 ?고|매입 ?처|비 ?율|여부|금액|용도|관계', b) and not HD.search(b): L[-1] = a.rstrip() + ' ' + b.strip(); continue   # 머리 칸이 두 줄로 쪼개진 것
        if '|' in a and '|' in c and b.strip() and '|' not in b and len(b) <= 40 and not HD.search(b) and re.search(r'\d', c) and re.search(r'\d', a) and abs(a.count('|') - c.count('|')) <= 3:
            if re.search(r'(?:[/·&(]|및)\s*$', a) or re.search(r'(?:등|외)\s*$', b): L[-1] = a.rstrip() + ' ' + b.strip()
            else: L.append(b.strip() + ' ' + c.lstrip()); i += 1
            continue
        L.append(b)
    return L
PRICE = re.compile(r'가격 ?변동|가격 ?추이|가격의? ?변화|단가 ?(?:변동|추이|현황)|변동 ?추이|평균 ?(?:단가|가격)'); BOUGHT = re.compile(r'매입 ?(?:현황|실적|내역|금액|액|비중|처)|구입 ?(?:현황|내역|금액)|구매 ?(?:현황|내역|금액)|원 ?재 ?료 ?(?:등)?(?:의|에)? ?(?:관한)? ?(?:현황|사항|내역)')
FACIL = re.compile(r'생산 ?능력|생산 ?실적|가동[률율]|설비(?:에 ?관한|의|현황| ?현황)|유형 ?자산')
def topic(line, last):
    """제목 줄이 산 금액 이야기인가 한 개 값 이야기인가. 'P' 값, 'A' 금액, 'F' 생산과 설비, 못 가리면 앞의 것"""
    if '|' in line and not re.search(r'단 ?위', line): return last
    P = [m.start() for m in PRICE.finditer(line)]; A = [m.start() for m in BOUGHT.finditer(line)] if len(line) <= 60 else [m.start(1) for m in re.finditer(r'(?:^|[.다)\s])(?:\(?\d{1,2}\)|\d{1,2}\.|[가-하]\.|[①-⑳■□])\s*[^.|]{0,30}?(' + BOUGHT.pattern + ')', line)] + [m.start() for m in re.finditer(r'(?:매입|구입|구매) ?(?:현황|내역|금액|실적)[은는이가]?[^.|]{0,14}(?:다음|아래)', line)]
    if not P and not A: return 'F' if len(line) <= 60 and FACIL.search(line) else '' if len(line) <= 40 and re.match(r'\s*(?:[가-하]\.|\(?\d{1,2}\)|\d{1,2}\.)\s*\S', line) else last
    if P and A and len(line) <= 60 and max(P) - min(A) < 25: return 'P' if '매입' not in line and '구입' not in line and '구매' not in line else ''   # '매입 현황 및 가격 변동'처럼 둘 다인 제목은 머리 칸을 봐요
    return 'P' if not A or P and max(P) > max(A) else 'A'

BIZN = re.compile(r'사업$|사업부$|사업부문$|영업부문$|사업장$|농장$'); BIZT = re.compile(r'(?:영업|사업(?!결합)(?:부문|부)?|자산)(?:을|를|의)?\s?(?:일체를?\s?)?(?:관련 자산\s?)?(?:일괄|포괄적?으?로?)?\s?(?:양수(?!인)|양도양수|양수도)|(?:수송|영업|제조|양돈|화장품|개발)\s?사업(?:부문|부)?(?:을|를|의)?\s?(?:인수|취득|양수)|수송사업')
SHARE = re.compile(r'(?:지분|주식|의결권)[^|.]{0,30}(?:취득|인수|매수|보유|\d ?%)|지분율|주식매매계약|자산운용')
def bizbuy(name, lines, col=0, alone=True):
    """사업결합 주석에서 산 것이 회사(지분)인가 사업(영업양수)인가. 사업이면 True. 여러 곳을 함께 적은 주석은 그 회사의 칸이나 그 이름이 든 문장만 봐요"""
    if BIZN.search(re.sub(r'\(.*?\)|\s', '', name or '')): return True
    key = max(re.findall(r'[A-Za-z가-힣]{2,}', re.sub(r'주식회사|유한회사|㈜|\(주\)', ' ', name or '')) or [''], key=len); T = []
    for l in lines:
        c = [x.strip() for x in l.split('|')]
        if alone: T.append(l)
        else:
            T += [s for x in c for s in re.split(r'(?<=다)\.', x) if len(key) > 2 and key in s and len(s) > len(name or '') + 8]
            if len(c) > col + 1 and re.search('이유|방법|기술', c[0]): T.append(c[col + 1])
    t = ' | '.join(T); return bool(BIZT.search(t)) and not SHARE.search(t)
TEN9 = re.compile(r'(?<!\d)10 ?(?:%|퍼센트) ?(?:를|을)? ?(?:이상|초과|상회|넘)|100분의 ?10'); CUS9 = re.compile(r'고 ?객|거래 ?처|매출 ?처|거래 ?상대방'); NOT9 = re.compile(r'종속 ?(?:회사|기업)[^.]{0,20}자산|의결권|신용 ?위험|매출 ?채권|수취 ?채권|시행 ?세칙|보통주|주주|지분율|원재료|매입|개정|발행|대출|성장|만기|펀드')
def tenmiss(text, top):
    """3분기보고서에 '매출의 10% 이상을 차지하는 고객'을 적은 줄이 있는데 화면 자료(top)가 비었으면 그 줄, 아니면 ''. 읽는 프로그램(prochsay, probig)과 따로, 낱말만 봐요"""
    if top and any(top.get(k) for k in ('r', 'say', 'none')): return ''
    L = text.split('\n'); e = next((i for i, l in enumerate(L[1:], 1) if l.startswith('=== ')), len(L))
    for i in range(e):
        for m in TEN9.finditer(L[i]):
            w = L[i][max(0, m.start() - 70):m.end() + 60]
            if CUS9.search(w) and re.search(r'매출|수익', w) and not NOT9.search(w): return re.sub(r'\s+', ' ', w).strip()
    return ''
