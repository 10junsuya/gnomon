#!/usr/bin/env python3
"""표가 어느 회사, 어느 부문의 것인지: 표 위의 소제목을 따라가며 정해요. promake 가 줄 이름에 붙일 때 써요 (AI 없음)
Scope(회사 이름).feed(줄) 을 차례로 부르고, 표를 만나면 .now() → (종류, 이름). 종류: co 다른 회사, self 이 회사, div 부문, '' 모름"""
import re
CO = re.compile(r'㈜|\(주\)|주식회사|유한공사|유한회사|\(유\)|\b(?:Co\.?,? ?Ltd|LTD|Ltd|Inc|INC|LLC|GmbH|Corp\w*|CORP\w*)\b|^PT\.? [A-Z]|S\.p\.A|S\.A\b|Sp\. ?z')
ENUM = re.compile(r'^\s*(?:(\d{1,2})-?(\d{0,2})\.(?!\d)|\((\d{1,2})(?:-\d+)?\)|(\d{1,2})\)|([가나다라마바사아자차카타파하])\.|\(([가나다라마바사아자차카타파하])\)|([가나다라마바사아자차카타파하])\)|([①-⑳])|([ㄱ-ㅎ])\.)\s*')
JUNK = re.compile(r'산출|산식|기준|현황|자산|토 ?지|건 ?물|구축물|장치|비품|생산|능력|실적|가동|설비|단위|원 ?재 ?료|매입|사업장|참고|내역|추이|계획|투자|목록|비고|주 ?\d|변동|제 ?\d+ ?기|20\d\d|평균|합계|방법|근거|분기|시간|매출|품목|해당|합병|시설|주소|소재지|취득|상각|가격')
GEN = re.compile(r'^(?:주요 ?|연결 ?(?:대상 ?)?)*(?:종속|자) ?(?:회사|기업)(?:들)?(?:의 ?(?:내용|현황|사항))?$'); ME = re.compile(r'^(?:지배 ?(?:회사|기업)(?:의 ?(?:내용|현황))?|당 ?사|별도 ?기준|별도|본사)$')
nz = lambda s: re.sub(r'㈜|\(주\)|주식회사|\(유\)|[\s·&,.()\-]|co|ltd|inc', '', s.lower()); KO = {'에스케이': 'sk', '엘에스': 'ls', '엘지': 'lg', '케이티': 'kt', '씨제이': 'cj', '지에스': 'gs', '에이치디': 'hd', '디엘': 'dl', '케이씨': 'kc', '오씨아이': 'oci', '에이치엘': 'hl', '디비': 'db', '케이지': 'kg'}
def ko(s):
    s = nz(s)
    for a, b in KO.items(): s = s.replace(a, b)
    return s
def clean(x):
    x = re.sub(r'의 ?주요 ?(?:종속|자) ?회사.*$', '', x); x = re.sub(r'\s*\((?:종속|지배|자) ?회사\)', '', x.strip(' []【】<>《》〈〉〔〕.,-_')); x = re.sub(r'^(?:주요 ?)?(?:종속|자) ?회사인 ?', '', x)
    x = re.sub(r'(?<=[가-힣)㈜])의 .*$', '', x) if CO.search(x) else x; P = re.split(r',\s*', x); C = [q for q in P if CO.search(q)]; x = C[0] if len(P) > 1 and len(C) == 1 and not re.match(r'(?:LTD|INC|Ltd|Inc|Co)', P[-1]) else x
    x = x.strip(); return x + ')' if x.count('(') == x.count(')') + 1 else x
def head(line):
    """소제목이면 (종류, 이름), 아니면 None. 종류: co, sub(이름 없는 종속회사), me, div"""
    c = [x.strip() for x in line.split('|') if x.strip()]
    if not c or len(c) > 1 and not (len(c) == 2 and re.search(r'단 ?위', c[1])): return None
    m = re.match(r'\s*(?:\(?\d{1,2}\)|\(?[가-하]\)|[①-⑳]|[-·])\s*(한국|중국|미국|일본|베트남|인도|국내|국외|해외|[가-힣]{2,6} ?(?:제? ?\d)?(?:공장|사업장|생산본부|캠퍼스))\s*(?:\(?단 ?위.*)?$', c[0])
    if m: return 'site', m[1]
    m = re.search(r'(?:[①-⑳]|\([가-하]\)|\(\d\))\s*(한국|중국|미국|일본|베트남|인도|국내|국외|해외)\s*$', c[0])
    if m and len(c[0]) < 60: return 'site', m[1]
    s = re.sub(r'\(?\s*단 ?위\s*[:;].*$', '', c[0]).strip(); m = re.search(r'(?:대상 ?회사|(?:종속|자) ?회사)(?:의 ?내용)?\s*[:_-]\s*(.+?)\s*[)\]】]?\s*(?:$|\(?\d\)|[가-하]\.)', s)
    if m and len(m[1]) < 45 and len(s) < 110 and not JUNK.search(m[1]) and not re.search(r'아래|별도 ?표기|참조|「', s): return 'co', clean(m[1])
    m = re.search(r'(?:종속|자) ?회사인 ?(.+?)\)?\s*[\]】]?$', s)
    if m and len(m[1]) < 30 and CO.search(m[1]) and not re.search(r'기준|습니다', s): return 'co', clean(m[1])
    m = re.search(r'\S\s*(?:\(\d{1,2}\)|\d{1,2}\)|[가나다라마바사아자차카타파하]\.|[①-⑳]|■|□)\s*((?:㈜|\(주\)) ?[가-힣A-Za-z&]{2,20}|[가-힣A-Za-z&]{2,20} ?(?:㈜|\(주\)))\s*$', s)
    if m and re.search(r'(?:다|요|음|임)\.|주 ?\d?\)|※|기준', s): return 'co', clean(m[1])   # 각주 끝에 이어 붙은 '(2) 에어부산㈜'
    if len(s) > 64 or re.search(r'(?:다|요|음|임)\.|습니다|※|^\s*\(?주 ?\)\s|^주\)|^\W*주 ?\d|^\(?\*|기준임', s): return None
    s = re.sub(r'[\(\[]\s*(?:기준일|20\d\d).*?[)\]]', '', s).strip(); B = re.findall(r'[\[【<《〈〔]\s*([^\[\]【】<>《》〈〉〔〕]{2,44}?)\s*[\]】>》〉〕]', s); out = None
    t = re.sub(r'^\s*[■□▣◆◇●○▶▷·ㆍ*-]+\.?\s*', '', s); bullet = t != s; t0 = t; t = ENUM.sub('', t); t = re.sub(r'^\s*[■□◆●○▶·*-]+\s*', '', t)
    t = re.split(r'\s*(?:\(\d{1,2}\)|(?<=[^\d.])\d\)|(?<![가-힣])[가-하]\. ?|\(가\))\s*(?=[가-힣])', t)[0].strip()
    r_ = re.sub(r'^\s*[\[【<《〈〔][^\]】>》〉〕]*[\]】>》〉〕]\s*[■□◆●○▶·*-]*\s*', '', t0).strip(); r_ = '' if r_ == t0.strip() else r_; sub = None
    for x in (([r_] if r_ and r_ != t0 and not JUNK.search(r_) and len(r_) < 30 else []) + B + [t] if B and re.match(r'\W*[\[【<《〈〔]', t0) else [t, *B]):
        x = x.strip(' []【】<>《》〈〉〔〕').strip() if x is t else x; x0 = x
        x = re.sub(r'\s*(?:및 ?그|및|과 그|와 그) ?(?:연결 ?)?(?:대상 ?)?(?:종속|자) ?(?:회사|기업).*$', '', x); x = re.sub(r'^(?:\[?주요 ?)?(?:종속|자) ?(?:회사|기업)[_\s:]*(?=\S)|^지배 ?(?:회사|기업)[_\s:]+(?=\S)', '', x).strip() if not GEN.match(x) and not ME.match(x) else x
        x = re.sub(r'\s*(?:사업장|공장)$', '', x) if CO.search(x) else x
        q = re.search(r'(?:부문|사업부?)\s*[_:-]+\s*(.{2,40})$|\S\s*[〔\[(]\s*(.{2,40}?(?:㈜|\(주\)|주식회사)|(?:㈜|\(주\)|주식회사)[^〕\]]{2,30}?)[〕\])]*$', x) if not re.match(r'\W*(?:㈜|\(주\))', x) else None
        if q and (CO.search(q[1] or q[2] or '') or q[1]): x = (q[1] or q[2]).strip()
        if ME.match(x): out = 'me', ''
        elif GEN.match(x): sub = 'sub', '종속회사'; continue
        elif JUNK.search(re.sub(r'\([^)]*\)', '', x)) or not re.search(r'[가-힣A-Za-z]{2}', x): continue
        elif CO.search(x) and len(x) <= 46: out = 'co', x
        elif (x in B or bullet and len(x) <= 24) and re.search(r'부문|사업|부$', x): out = 'div', x
        elif ((x0 in B or r_ and x0 == r_) and len(x) <= 30 or bullet and len(x) <= 18) and x not in ('부문', '사업') and not re.search(r'[×÷=]|[*:\d]{2}|시간|/|제형|내용|제품|상품|^및|연결|별도|합계|결산|jpg', x): out = 'lab', x
        if out: return out[0], clean(out[1])
    return sub
class Scope:
    def __init__(s, me, lines):
        s.me = ko(me); s.k = s.n = s.div = ''; s.outer = s.just = False; s.base = s.enum = None; s.sub = set(); s.names = {ko(h[1]) for l in lines for h in [head(l)] if h and h[0] == 'co'}
    def rank(s, line):
        m = ENUM.match(line)
        if not m: return None, False
        i, g = next((i, g) for i, g in enumerate(m.groups()) if g is not None and i != 1); return i, g in ('1', '가', '①', 'ㄱ')
    def feed(s, line):
        x = line.strip()
        if not x: return
        h = head(line); r, first = s.rank(re.sub(r'^\s*[■□◆●○▶·*-]+\s*', '', x))
        if h:
            k, n = h
            if k == 'div':
                if s.k and (s.k == 'lab' or not s.outer and not s.just or re.search(r'[가-힣)]\s*(?:\(1\)|1\)|가\.)', x)): s.k = s.n = ''
                s.div = n; s.just = True
            elif k == 'site' and s.k == 'co': pass   # 회사 이름이 공장 이름보다 먼저
            else:
                s.div = ''; s.k = 'self' if k == 'me' or ko(n) == s.me else 'co' if k in ('co', 'sub') or ko(n) in s.names else 'lab'; s.n = n; s.just = '|' not in x; s.base = r if r is not None else s.enum; s.outer = False; s.sub = set()
            if re.search(r'[\]】)㈜>]\s*(?:\(\d\)|[가-하]\.|\d\)|\([가-하]\))', x): s.outer = True; s.just = False
            if r is not None: s.enum = r
            s.inner(x); return
        if s.k == 'lab' and re.match(r'\s*[\[【《〈■□●◆]', x): s.k = s.n = ''; return   # 이름을 못 읽은 새 소제목
        if '|' in x and not re.search(r'단 ?위', x): s.just = False; return   # 표
        if r is None: s.inner(x); return
        if s.k:
            if s.just and first: s.outer = True   # 회사 이름 바로 아래에 1부터 번호 매긴 제목: 그 회사의 장이 이어져요
            elif not s.outer or not first and r not in s.sub: s.k = s.n = s.div = ''   # 앞 목록의 다음 번호: 그 회사 이야기가 끝남
        s.inner(x)
        if first: s.sub.add(r)
        s.just = False; s.enum = r
    def inner(s, x):   # 한 줄 안에 이어 쓴 '(나) 생산능력의 산출근거1) 산출방법' 의 1)
        s.sub |= {i for i, p in ((0, r'(?<![\d.])1\. ?[가-힣]'), (2, r'\(1\)'), (3, r'(?<![\d(])1\)'), (4, r'(?<![가-힣(])가\.'), (5, r'\(가\)'), (6, r'(?<![가-힣(])가\)'), (7, '①'), (8, 'ㄱ\\.')) if re.search(p, x)}
    def now(s): return ('co', s.n) if s.k == 'co' else ('self', s.n) if s.k == 'self' else ('lab', s.n) if s.k == 'lab' else ('div', s.div) if s.div else ('', '')
def glue(text):
    """'에어부산' 다음 줄에 '㈜' 만 있는 것을 이어요 (줄 수는 그대로)"""
    L = text.split('\n')
    for i in range(1, len(L)):
        if L[i].strip() in ('㈜', '(주)') and '|' not in L[i - 1] and 0 < len(L[i - 1].strip()) < 40: L[i - 1] = L[i - 1].rstrip() + '㈜'; L[i] = ''
        elif re.match(r'\([^()|]{1,12}\) \|', L[i]) and 0 < L[i - 1].count('|') < L[i].count('|') and not re.search(r'\d', L[i - 1]) and re.search(r'\d', L[i]): L[i] = L[i - 1].rstrip() + L[i]   # '작물보호 | 작물보호제' 다음 줄의 '(농약) | 구미 | …'
    return '\n'.join(L)
