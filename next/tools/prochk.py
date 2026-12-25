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
CAPNO = re.compile(r'단 ?위|현 ?황|원 ?재 ?료|매 ?입|사 ?항|추 ?이|기 ?준|내 ?역|변 ?동|가 ?격|등$|20\d\d|제? ?\d+ ?기|당 ?기|전 ?기|참조|주 ?\d|습니다|이하|주요|품목|합계|부재료|재료|내용$|분석|생산|능력|수 ?량|금 ?액|가동|^(?:연 ?결|별 ?도|개 ?별)$')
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
