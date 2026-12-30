#!/usr/bin/env python3
"""모든 한국 회사의 공시를 종류마다 정해진 칸으로 읽는다 (규칙만, 바깥 모델 없음).

읽는 곳 셋, 위에서부터:
  1. 원문 표      events-doc-kr  (공급계약과 시설투자는 모든 회사, 나머지 종류는 받은 회사만)
  2. 구조화 자료   events-kr/detail (주요사항보고서. 전자공시가 칸으로 주는 것, 고친 공시는 마지막 판만 있음)
  3. 목록         events-kr/list  (제목과 날짜뿐)
열쇠 칸이 비거나 검산이 틀리면 값을 버리고 u=1 (화면은 '원문 보기'). 추정해서 채우지 않는다.
고친 공시는 원문에 적힌 '정정관련 공시서류제출일'이나 구조화 자료의 이사회 날로만 처음 것에 잇는다.

쓰는 법: python3 proevx.py <events-kr 폴더> <events-doc-kr 폴더> <나올 폴더 public/evx>
설계: 이 파일 맨 아래 build() 가 회사마다 {i: 공시, n: 뺀 알림 수} 를 만든다.
"""
import collections, datetime, difflib, glob, gzip, json, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import proevx2

FROM = '2021'
sq = lambda t: re.sub(r'[\sㆍ·,]', '', t or '')
tidy = lambda s, n=0: (lambda z: z if not n or len(z) <= n else z[:n - 1].rstrip() + '…')(re.sub(r'\s+', ' ', re.sub(r'&cr;?', ' ', s or '')).strip(' -'))

# 투자라고 냈지만 빌리는 데 드는 돈인 것 (사옥 40년 임대료, 항공기와 컨테이너 리스, 영업장 임대차 갱신). 1 모두 빌리는 값, 2 공사비 따위와 섞임. '임차비용 절감'은 사는 것이라 아니다
def rent(d, goal, more):
    g = re.sub(r'(임차|임대)\s*(비용|료)[^,.]{0,6}절감', '', goal); t = d.get('t') or ''; m = re.search(r'투자금액[^.]{0,90}(?:임대료|리스료|임차료)[^.]{0,12}(?:총액|합계|선납)|임차하는 리스', more); w = re.search(r'투자금액[^.]{0,60}공사비[^.]{0,60}(?:임대료|임차료)', more)
    if w: d['rent'] = 2
    elif m or re.search(r'임차\s*\(리스\)|리스를 통한', g) or re.search(r'임차 ?계약 ?(?:연장|갱신|체결)|임대차 ?계약 ?(?:연장|갱신|체결)|\d+대 리스$', t):
        d['rent'] = 1
        if t and not re.search('임차|리스|임대차', t): d['t'] = t + ' 임차'

def corp(s, n=40):
    s = tidy(re.sub(r'주식회사|\(주\)|㈜|\(유\)', ' ', s or ''))
    s = re.sub(r'\s*\([^()]{0,40}에 대한 사항은.*$', '', s)
    if len(s) < 60 and re.search(r'(참조|참고)', s) and re.search(r'기타|아래|하단|\d\.', s): return ''   # '15. 기타 ... 참조'
    return tidy(re.sub(r'(?<=[가-힣])\s*\([^가-힣)]*[A-Za-z]{3}[^가-힣)]*(\([^)]*\))?[^가-힣)]*\)?$', '', s) or s, n)                                          # 한글 이름 뒤에 되풀이한 영문 이름은 뺀다
LAND = '대한민국|한국|중국|미국|일본|베트남|홍콩|싱가포르|인도네시아|인도|독일|영국|프랑스|스위스|네덜란드|캐나다|호주|태국|말레이시아|필리핀|대만|폴란드|헝가리|멕시코|브라질|룩셈부르크|케이만|버진|이스라엘|스페인|이탈리아'
NIL = {'', '-', '해당사항없음', '해당없음', '미정', '-원', '미해당', '해당사항없슴', '--', '추후확정', '미확정', '해당없슴', '－', '0원'}
nil = lambda s: sq(s) in NIL
D8 = lambda y, m, d: f'{y}{int(m):02d}{int(d):02d}' if 1 <= int(m) <= 12 and 1 <= int(d) <= 31 else ''


def day(s):
    m = re.search(r'((?:19|20)\d{2})\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})', s or '')
    return D8(*m.groups()) if m else ''


def num(s):
    m = re.fullmatch(r'[₩\\]?\s*(-?[\d,]+(?:\.\d+)?)\s*(?:원|주|%)?', (s or '').strip())
    return float(m[1].replace(',', '')) if m and re.search(r'\d', m[1]) else None


def days(a, b):
    f = lambda z: datetime.date(int(z[:4]), int(z[4:6]), int(z[6:8])); return (f(b) - f(a)).days


# ── 종류: (이름, 제목 규칙, 알맹이인가) 위에서부터 첫 번째 ───────────────────────────
MISS = [('stop', r'^(생산|영업)재개'), ('reorg', r'^대출원리금연체사실|^회생계획(인가|불인가)'), ('etc', r'해산사유(등)?발생|^자산재평가(결과|실시결정)'), ('mkt', r'^자본잠식50|매출액미달사실발생|^반기검토(\(감사\))?의견부적정'), ('mkt', r'^기타시장안내.*(개선기간|실질심사|정리매매|지정사유일부해제)|^주권매매거래정지(해제|기간변경).*(실질심사|상장폐지|개선기간|회생|파산|풍문)'), ('fraud', r'^회계처리기준위반'), ('own', r'최대주주변경을수반하는주식양수도계약해제')]   # 전에는 버리던 제목 (tools/evmiss.py 가 이미 만든 자료에 넣는다)
KIND = MISS + [('end', r'^단일판매공급계약해지'), ('con', r'^단일판매공급계약체결'), ('buy', r'자기주식취득(결정|신탁계약체결)'), ('unbuy', r'자기주식취득신탁계약해지'), ('give', r'자기주식처분결정'), ('burn', r'주식소각결정'),
        ('inv', r'신규시설투자|유형자산(취득|양수)결정'), ('merge', r'합병결정|회사분할|분할합병|주식교환|포괄적교환|포괄적이전'),
        ('sell', r'타법인주식및출자증권(처분|양도)결정|영업양도결정|유형자산(처분|양도)결정'), ('ma', r'타법인주식및출자증권(취득|양수)결정|영업양수결정'),
        ('own', r'^최대주주변경($|\()|최대주주변경을수반하는주식양수도|경영권변경등'), ('pledge', r'최대주주변경을수반하는주식담보'),
        ('coco', r'조건부자본증권|자본으로인정되는채무증권'), ('cbback', r'만기전(사채)?취득|자기전환사채매도'), ('cb', r'(전환사채권|신주인수권부사채권|교환사채권)발행결정'),
        ('free', r'^무상증자결정'), ('paid', r'유상증자결정|유무상증자결정'), ('red', r'^감자결정'), ('refix', r'(전환가액|행사가액|교환가액).*조정'),
        ('div', r'현금(현물)?배당결정|주식배당결정|금전배당결정'), ('guar', r'채무보증결정|담보제공결정|금전대여결정|채무인수결정'), ('loan', r'단기차입금증가'),
        ('law', r'소송등의|벌금등의부과'), ('stop', r'영업정지|생산중단|거래처와의거래중단|중대재해발생'), ('fraud', r'횡령|배임'), ('reorg', r'회생절차|파산신청|부도발생|채권은행등의관리|원리금미지급'),
        ('mkt', r'관리종목|상장폐지(?!승인)|상장적격성|불성실공시법인|주권매매거래정지(?!해제|기간)|투자유의안내'), ('ceo', r'대표이사.*변경'), ('loss', r'파생상품거래손실|재해발생|손상차손'),
        ('etc', r'^주식(분할|병합)결정|투자판단관련주요경영|기타주요경영|^기타경영사항|풍문또는보도에대한해명|^조회공시요구.*답변'), ('plan', r'장래사업|기업가치제고계획(?!예고)|영업실적등에대한전망'), ('perf', r'잠정\)?실적|매출액또는손익구조')]
KIND = [(k, re.compile(r)) for k, r in KIND]
base = lambda t: re.sub(r'\)$', '', re.sub(r'^주요사항보고서\(', '', re.sub(r'^(\[[^\]]*\])+', '', sq(t))))


def kind(title):
    b = base(title)
    if b.startswith('기타경영사항') and re.search(r'배당기준일|ESG|전자투표|지배구조|아카데미|양해각서|감사보고서|주주총회', b): return None
    if '주식양수도계약해제' in b: return 'own'
    if re.search(r'^주권매매거래정지(해제|기간변경).*(실질심사|상장폐지|개선기간|회생|파산|풍문)', b): return 'mkt'
    if re.search(r'해제|기간변경|배당을위한|발행결과|청약결과|예고\(|지정예고', b) and not b.startswith('단일판매공급계약해지'): return 'mkt' if '불성실공시법인지정예고' in b else None
    if b.startswith('주권매매거래정지'): return 'mkt'      # '주권매매거래정지(중요한영업정지)'
    return next((k for k, r in KIND if r.search(b)), None)


# ── 원문 표 읽기 ────────────────────────────────────────────────
lab = lambda c: sq(re.sub(r'&cr;?', '', re.sub(r'^[\s\-※]*(\d+(-\d+)?\.)?[\s\-]*', '', c)))
FORM = re.compile(r'(결정|체결|해지|투자등?|신고|중단|변경|공시|보고서|발생|정지|제기.*|부과|조정|사항|답변|해명)(\(.*\))?$')


def split(x):
    """원문 → (정정표 줄, 새 본문 줄, 정정 사유, 처음 낸 날들). 고친 공시가 아니면 정정표는 빈다"""
    R = [[c.strip() for c in l.split(' | ')] for l in (x or '').split('\n') if l.strip()]
    h = next((i for i, r in enumerate(R[:60]) if len(r) > 2 and any('정정전' in sq(c) for c in r) and any('정정후' in sq(c) for c in r)), None)
    head = R[:h] if h is not None else R[:14]
    why = next((r[-1] for r in head if len(r) > 1 and '정정사유' in sq(r[0])), ''); first = [z for r in head if '제출일' in sq(r[0]) for c in (r[1:] if len(r) > 1 else [r[0].split('제출일', 1)[-1]]) for z in [day(c)] if z]
    if h is None: return [], R, tidy(why, 60), first
    m = [i for i in range(h + 1, len(R)) if re.match(r'(##)?주요사항보고서/거래소신고의무사항', sq(R[i][0]))]
    if m and len(R) - m[-1] > 15: return R[h + 1:m[0]], R[m[-1]:], tidy(why, 60), first   # 주요사항보고서의 정정은 사이에 '정정 전' 표를 통째로 옮긴 것이 있어, 새 본문은 이 머리 뒤부터
    e = next((i for i in range(h + 1, len(R)) if len(R[i]) == 1 and (R[i][0] in ('-', '') or R[i][0].startswith('## ') or (FORM.search(sq(R[i][0])) and len(R[i][0]) < 60))), None)
    if e is None or len(R) - e < 5: return R[h + 1:], [], tidy(why, 60), first   # 새 본문을 못 찾으면 읽지 않는다
    return R[h + 1:e], R[e:], tidy(why, 60), first


def back_(x, put):
    """거둬들인 알림의 글에서 처음 정한 날, 거둬들인 금액, 까닭. 칸 이름이 또렷할 때만"""
    x = re.sub(r'\s+', ' ', x or ''); z = re.search(r'(20\d\d) ?[년.] ?0?(\d{1,2}) ?[월.] ?0?(\d{1,2}) ?[일.]?(?: ?자)?[^.]{0,30}이사회', x)
    if z: put('처음 정한 날', f'{z[1]}-{int(z[2]):02d}-{int(z[3]):02d}')
    m = re.findall(r'(?:발행 ?예정 ?금액|발행 ?금액|투자 ?금액|양수 ?금액|양도 ?금액|취득 ?금액|처분 ?금액|권면 ?총액|사채의 권면\(전자등록\)총액|합병 ?대가)(?: ?\(원\))? ?[:：] ?(?:금 ?)?([\d,]{9,}) ?원?', x)
    if len(set(m)) == 1: put('거둬들인 금액', m[0] + '원')
    w = re.search(r'(?:철회|취소) ?(?:결정 ?)?(?:사유|이유|배경) ?[:：.)]? ?(?:[-·*] ?|[가1][.)] ?)?(.{8,900})', x)
    if w:   # 처음 정한 이야기('…결의하고 증권신고서를 제출하였습니다')는 까닭이 아니다. 그다음 문장으로
        for q in re.split(r'(?<=[다함음임])\.\s*|\s(?=[2-9]\. ?[가-힣])', w[1])[:5]:
            q = re.sub(r'^(?:그러나|이에|다만|하지만)[, ]*', '', q.strip(' -·'))
            if len(q) > 7 and not re.search(r'(?:제출|공시|결의|결정|진행|체결)(?:하였습니다|했습니다|한 바)|추진하고자|아래|다음과', q): put('까닭', q, 140); break


def quarter(c):
    """('22.4Q), 2022년 4분기, 2025.07.01~2025.09.30 → '2022년 4분기'. 모르면 빈칸"""
    c = c.strip('() '); m = re.search(r"(?:20)?(\d\d)\s*[년.\-/'’]?\s*\.?\s*([1-4])\s*(?:Q|분기|/4)", c, re.I)
    if m: return f'20{m[1]}년 {m[2]}분기'
    m = re.search(r'20(\d\d)[.\-년]\s*0?(\d+)[.\-월]\s*0?1일?\.?\s*[~\-]\s*(?:20)?(\d\d)[.\-년]\s*0?(\d+)', c)
    return f'20{m[1]}년 {(int(m[2]) + 2) // 3}분기' if m and m[1] == m[3] and int(m[4]) - int(m[2]) == 2 and int(m[2]) % 3 == 1 else ''


class Form:
    """정해진 표. get('4.채무보증내역','자기자본대비(%)') 처럼 줄 이름의 길로 값을 찾는다"""
    def __init__(s, R):
        s.r = []
        for r in R:   # 합쳐진 칸 때문에 값이 오른쪽에 되풀이된 것을 하나로
            while len(r) > 1 and r[-1] == r[-2]: r = r[:-1]
            if len(r) > 1: s.r.append(([lab(c) for c in r[:-1]], r))
    def all(s, *path):
        for L, r in s.r:
            if all(any(l == p or l.startswith(p) and not (p.endswith('목적') and l.startswith(p + '물')) for l in L) for p in path) and lab(r[-1]) not in L: yield r[-1]
    def get(s, *path): return next((v for v in s.all(*path) if not nil(v)), '')
    def any(s, *names): return next((v for n in names for v in [s.get(*(n if isinstance(n, tuple) else (n,)))] if v), '')
    def n(s, *names): return next((v for n in names for q in [s.any(n)] for v in [num(q)] if v), None)
    def side(s, name):   # '1. 발행회사 | 자본금 | 값 | 회사와 관계 | 값' 처럼 한 줄에 둘이 든 것
        for L, r in s.r:
            for i, c in enumerate(r[:-1]):
                if lab(c) == name and lab(r[i + 1]) != name and not nil(r[i + 1]): return r[i + 1]
        return ''


def check(a, b, p):
    """검산: 금액 ÷ 분모가 공시에 적힌 비율과 맞나. 셈할 수 없으면 None"""
    if not a or not b or p is None: return None
    q = a / b * 100; return abs(q - p) <= max(.06, abs(p) * .012)


won = lambda v: '' if v is None else f'{int(v):,}원'
def eok(v):   # 실적 두 값을 말할 때. 빼기표는 − (tidy 가 - 를 지운다)
    a = abs(v) / 1e8; m = '−' if v < 0 else ''; return m + (f'{a / 1e4:.2f}조' if a >= 1e4 else f'{a:,.0f}억' if a >= 10 else f'{a:.1f}억' if a >= .05 else f'{abs(v) / 1e4:,.0f}만')
PURP = [('시설자금', 'fclt'), ('영업양수자금', 'bsninh'), ('운영자금', 'op'), ('채무상환자금', 'dtrp'), ('타법인 증권 취득자금', 'ocsa'), ('기타자금', 'etc')]


def from_doc(ty, title, x):
    """원문 하나 → 칸. 돌려주는 것: dict, 열쇠 칸이 비면 None"""
    fix, R, why, first = split(x); F = Form(R); s = base(title); d = {}; raw = []; ok = None
    sub = re.search(r'(?:자회사|종속회사)인 \| ([^|\n]+)', x or '')
    def put(k, v, n=80):
        v = tidy(v, n)
        if v and not nil(v): raw.append([k, v])
    def money(names, basis, of):
        nonlocal ok
        d['amt'] = F.n(*names); b, p = F.n(*basis[0]), num(F.any(*basis[1])); ok = check(d['amt'], b, p)
        if p and ok is not False: d['pct'], d['of'] = p, of
    row = lambda *a: next((r for r in R if len(r) > 1 and all(any(lab(c).startswith(sq(z)) for c in r[:-1]) for z in a)), None)   # 한 줄을 통째로 (값이 여럿인 줄)
    one = lambda r: [c for i, c in enumerate(r) if not i or c != r[i - 1]]
    if '기타주요경영사항' in s or '기타경영사항' in s:   # 철회 알림처럼 제목과 글만 있는 꼴. 무슨 일인지는 제목, 자세한 것은 글
        d['t'] = tidy(F.any('제출사유', '제목'), 90); put('내용', F.any('주요내용'), 200); put('정한 날', F.any('결정(발생)일자', '결정(확인)일자', '이사회결의일(결정일)또는사실확인일')); back_(F.any('주요내용'), put); key = d['t']
    elif ty == 'perf' and '손익구조' in s:
        u = {'천원': 1e3, '백만원': 1e6, '억원': 1e8, '원': 1}.get((re.search(r'단위\s*:?\s*(천원|백만원|억원|원)', x or '') or [0, ''])[1]); n1 = lambda c: None if nil(c) else num(c.replace('△', '-'))
        ds = [day(c) for c in one(row('종료일') or [''])[1:]]; bas = F.any('재무제표의종류'); d['t'] = '실적이 크게 달라짐' + (f', {ds[0][:4]}년 {int(ds[0][4:6])}월 결산' if ds and ds[0] else '') + (f' ({bas})' if bas in ('연결', '별도', '개별') else '')
        got = 0
        for k, nm in (('매출액', '매출'), ('영업이익', '영업이익'), ('당기순이익', '순이익')):
            r = next((one(r) for r in R if len(r) > 3 and lab(r[0]).split('(')[0] == k), None); v = [n1(c) for c in r[1:4]] if r else []
            if u and len(v) == 3 and None not in v and abs(v[0] - v[1] - v[2]) <= max(2, abs(v[0]) * 1e-6): put(nm, f'{eok(v[1] * u)} → {eok(v[0] * u)} 원'); got += 1   # 검산: 올해 − 지난해 = 적힌 증감
        put('까닭', F.any('매출액또는손익구조변동주요원인'), 200); key = got
    elif ty == 'perf':
        u = {'천원': 1e3, '백만원': 1e6, '억원': 1e8, '십억원': 1e9, '조원': 1e12, '원': 1}.get((re.search(r'단위\s*:?\s*(천원|백만원|십억원|억원|조원|원)', (x or '').replace('백만 원', '백만원').replace('억 원', '억원')) or [0, ''])[1]); n1 = lambda c: None if nil(c) else num(re.sub(r'^\((.+)\)$', r'-\1', c.replace('△', '-').replace('+', '')))
        h = next((r for r in R if len(r) > 5 and lab(r[0]).startswith('구분') and re.search(r'\d\d', ' '.join(r[2:]))), None); per = (quarter(h[2]) if h else '') or next((quarter(f'{day(r[1])[:4]}.{day(r[1])[4:6]}.01~{day(r[3])[:4]}.{day(r[3])[4:6]}') for r in R if lab(r[0]) == '당기실적' and len(r) > 3 and day(r[1]) and day(r[3])), ''); got = 0
        d['t'] = ('연결 ' if '연결' in s else '') + '잠정 실적' + (f', {per}' if per else '')
        for k, nm in (('매출액', '매출'), ('영업이익', '영업이익'), ('당기순이익', '순이익')):
            r = next((r for r in R if len(r) in (7, 9) and lab(r[0]) == k and lab(r[1]) == '당해실적'), None)
            if not (r and u and per): continue
            a, b, g, w = (r[2], r[5], r[6], r[6]) if len(r) == 7 else (r[2], r[6], r[7], r[8]); a, b, g = n1(a), n1(b), n1(g.replace('%', ''))
            if a is None or b is None: continue
            if (b > 0 and g is not None and abs((a / b - 1) * 100 - g) <= max(.6, abs(g) * .02)) or (re.search('전환', w) and a * b < 0 and (a < 0) == ('적자' in w)) or (a < 0 and b < 0 and (re.search('적자지속', sq(w)) or g is not None and abs(abs((a / b - 1) * 100) - abs(g)) <= max(.6, abs(g) * .02))): put(nm, f'{eok(b * u)} → {eok(a * u)} 원'); got += 1   # 검산: 적힌 증감률이나 흑자, 적자 전환과 맞는 것만
        key = got
    elif ty == 'pledge':
        i0 = next((i for i, r in enumerate(R) if '개별담보제공계약에관한사항' in sq(r[0]) and len(r) == 1), None); who, q = [], []
        for r in R[i0 + 1:] if i0 is not None else []:
            if len(r) == 1 and r[0].startswith('['): break
            if re.fullmatch(r'\d+', r[0]) and len(r) >= 6: q.append(r); who.append(corp(r[1], 30))
        me = F.any('명칭(성명,법인명,조합명,단체명)', '명칭(성명', '성명(명칭)'); a, b = F.n('담보설정금액총액(원)'), F.n('채무(차입)금액총액(원)'); who = [w for w in dict.fromkeys(who) if w and not nil(w)]
        d.update(amt=a, t='최대주주 주식 담보' + (f', {corp(me, 30)}' if me else ''), who=(re.sub(r'\s*외( \d+[인곳명])?$', '', who[0]) + (f' 외 {len(who) - 1}곳' if len(who) > 1 else '')) if who else '')
        c, e = F.any('누적담보제공주식총수(주)', ('담보제공내역', '누적담보제공주식총수(주)')), F.any(('공시일현재', '소유주식수(주)')); put('담보로 맡긴 주식', c + '주' if num(c) else ''); put('빌린 돈', won(b) if b else ''); g = F.any(('공시일현재', '지분율(%)')); put('지금 지분율', g + '%' if num(g) is not None else ''); g = F.any(('담보권전부실행시', '지분율(%)')) or next((r[-1] for r in R if len(r) > 2 and lab(r[0]).startswith('담보권전부실행시') and lab(r[1]) == '지분율(%)'), ''); put('담보를 다 잃으면 지분율', g + '%' if num(g) is not None else ''); put('가장 최근 계약한 날', F.any('담보권설정계약체결일'))
        key = me and num(c) and (num(e) is None or num(c) <= num(e) * 1.0001 or len(q) > 1)
    elif ty == 'own' and '양수도계약해제' in s:   # 맺은 것이 아니라 깨진 것 (케이쓰리아이 2026년 11월 27일). 표의 칸이 체결 공시와 거의 같아 제목으로 먼저 가른다
        sd = lambda w: next((r[i + 1] for r in R for i, c in enumerate(r[:-1]) if lab(c) == w and lab(r[i + 1]) != w), ''); w = F.any('계약해소사유'); f_ = F.n('양수도대금(원)'); d.update(amt=f_, t='최대주주가 바뀌는 주식 계약 해제', who=corp(sd('양수인'))); put('사유', w, 160); put('파는 쪽', corp(sd('양도인'))); put('사는 쪽', corp(sd('양수인'))); put('계약한 날', F.any('양수도계약체결일')); put('깨진 날', F.any('양수도계약해소일')); key = w or sd('양수인')
    elif ty == 'own' and '양수도' in s:
        sd = lambda w: next((r[i + 1] for r in R for i, c in enumerate(r[:-1]) if lab(c) == w and lab(r[i + 1]) != w), ''); a, b, c, e, f_ = sd('양도인'), sd('양수인'), F.n('양수도주식수(주)'), F.n('1주당가액(원)'), F.n('양수도대금(원)'); ok = None if not (c and e and f_) else abs(c * e / f_ - 1) < .02
        d.update(amt=f_, t='최대주주가 바뀌는 주식 계약', who=corp(b), end=day(F.any('변경예정일자'))); put('파는 쪽', corp(a)); put('사는 쪽', corp(b)); put('주식 수', f'{int(c):,}주' if c else ''); put('바뀔 최대주주', corp(F.any('변경예정최대주주'))); g = F.any('예정소유비율(%)'); put('바뀐 뒤 지분율', g + '%' if num(g) is not None else ''); put('계약한 날', F.any('계약일자')); key = a and b and (c or f_) and not nil(a) and not nil(b)
    elif ty == 'mkt' and s.startswith('주권매매거래정지'):
        w = F.any('정지사유'); r = next((r for r in R if any('정지일시' in sq(c) for c in r[:-1])), []); q = [c for c in one(r)[1:] if '정지일시' not in sq(c)]; d['t'] = '주식 거래정지' + (f', {tidy(w, 40)}' if w else ''); put('까닭', w); put('멈춘 때', ' '.join(q[-2:])); put('풀리는 때', F.any('나.만료일시', '만료일시')); key = w and q
    elif ty == 'mkt' and '불성실' in s: d['t'] = plain(title); put('어긴 것', F.any('불성실공시유형', '유형')); put('내용', F.any('내용', '불성실공시내용'), 160); put('예고한 날', F.any('지정예고일', '예고일자')); key = len(raw) > 1
    elif ty == 'merge' and '분할합병' not in s and re.search('합병결정', s):
        q = F.any(('합병상대회사', '회사명')) or F.any('합병상대회사'); d.update(t='합병' + (f', {corp(q, 40)}' if q else ''), who=corp(q), end=day(F.any(('합병일정', '합병기일')) or F.any('합병기일'))); put('방식', F.any('합병방법'), 120); put('합병 비율', F.any('합병비율'), 100); put('목적', F.any('합병목적'), 120); put('상대와의 관계', F.any(('합병상대회사', '회사와의관계'))); put('하는 일', F.any(('합병상대회사', '주요사업'))); key = q and F.any('합병방법', '합병목적')
    elif ty == 'merge' and '주식교환' in s:
        q = F.side('가.회사명') or F.any(('교환이전대상법인', '회사명')) or F.any(('교환이전대상법인', '가.회사명')); w = F.any('구분'); w = w if w in ('주식교환', '주식이전') else '주식교환'; d.update(t=f'{w}' + (f', {corp(q, 40)}' if q else ''), who=corp(q), end=day(F.any(('교환이전일정', '교환이전일자'), '교환이전일자'))); put('비율', F.any('교환이전비율'), 100); put('목적', F.any('교환이전목적'), 120); put('완전 모회사', corp(F.any('교환이전후완전모회사명'))); key = q
    elif ty == 'merge' and '분할결정' in s:
        q = F.any(('분할설립회사', '회사명')) or F.any(('분할설립회사', '분할설립회사명')); d.update(t='회사 분할' + (f', {corp(q, 40)}' if q else ''), end=day(F.any('분할기일', ('분할일정', '분할기일')))); put('방식', F.any('분할방법'), 120); put('목적', F.any('분할목적'), 120); put('비율', F.any('분할비율'), 100); put('새 회사가 할 일', F.any(('분할설립회사', '주요사업'))); key = q and F.any('분할방법')
    elif ty == 'unbuy':
        a = next((num(r[-1]) for r in R if lab(r[0]).startswith('계약금액') and any('해지전' in lab(c) for c in r[:-1])), None); d.update(amt=a, t='자기주식 신탁 해지', who=corp(F.any('해지기관'))); put('사유', F.any('해지목적'), 120); put('해지하는 날', F.any('해지예정일자')); put('돌려받는 것', F.any('해지후신탁재산의반환방법')); key = a
    elif ty == 'etc' and ('풍문' in s or '조회공시' in s):
        q = F.any('풍문또는보도의내용', '조회공시요구내용', '풍문또는보도의제목', '제목'); i0 = next((i for i, r in enumerate(R) if re.search('해명내용|답변내용', sq(r[0]))), None); w = '' if i0 is None else next((c for r in [R[i0][1:]] + R[i0 + 1:i0 + 3] for c in r if len(c) > 25), '')
        d['t'] = ('거래소 물음에 대한 답' if '조회' in s else '보도에 대한 해명') + (f', {tidy(q, 70)}' if q else ''); put('보도한 곳', F.any('풍문또는보도의매체')); put('보도한 날', F.any('풍문또는보도의발생일자')); put('회사의 답', w, 220); put('다시 알리는 날', F.any('재공시예정일', '기한', ('재공시기한', '기한'))); key = q and w
    elif ty == 'etc' and re.search('주식(분할|병합)결정', s):
        w = '분할' if '분할' in s else '병합'; r = one(row('1주당가액') or []); q = [num(c) for c in r[-2:]]; d.update(t=f'주식 {w}' + (f', 액면 {q[0]:g}원 → {q[1]:g}원' if len(q) == 2 and None not in q else ''), end=day(F.any('신주권상장예정일'))); put('목적', F.any(f'주식{w}목적'), 120); r = one(row('발행주식총수', '보통주식(주)') or []); q2 = [num(c) for c in r[-2:]]; put('주식 수', f'{int(q2[0]):,}주 → {int(q2[1]):,}주' if len(q2) == 2 and None not in q2 else ''); put('새 주식 상장', F.any('신주권상장예정일')); key = len(q) == 2 and None not in q and (q[0] > q[1]) == (w == '분할')
    elif ty == 'plan' and '제고계획' in s: d['t'] = '기업가치 제고 계획'; put('내용', F.any('주요내용'), 220); put('정한 날', F.any('결정일자')); key = F.any('주요내용')
    elif ty == 'plan' and '장래사업' in s: d['t'] = '회사가 밝힌 계획, ' + tidy(F.any('장래계획사항'), 60); put('목적', F.any(('주요내용및추진일정', '목적')), 140); put('내용', F.any(('주요내용및추진일정', '세부내용')), 200); put('쓸 돈', F.any(('주요내용및추진일정', '예상투자금액')), 80); key = F.any('장래계획사항')
    elif ty == 'red':
        g = F.any(('감자비율', '보통주식(%)')); d.update(t='감자', end=day(F.any(('감자일정', '신주상장예정일'), '신주상장예정일', '신주권상장예정일', '신주의상장예정일'))); 
        if num(g): d['pct'], d['of'] = num(g), '보통주'
        put('방법', F.any('감자방법'), 120); put('사유', F.any('감자사유'), 120); put('감자 기준일', F.any('감자기준일')); key = F.any('감자방법') or num(g)
    elif ty == 'free':
        c, n = [next((r[-1] for L, r in F.r if L[0].startswith(k) and any('보통' in l for l in L)), '') for k in ('신주의종류와수', '증자전발행주식총수')]; q = next((r[-1] for L, r in F.r if L[0].startswith('1주당신주배정') and any('보통' in l for l in L)), ''); d.update(t='무상증자', end=day(F.any('신주의상장예정일')))
        if num(c) and num(n): d['pct'], d['of'] = round(num(c) / num(n) * 100, 2), '증자 전 주식'
        put('새 보통주', c + '주' if num(c) else ''); put('배정 (한 주에)', q + '주' if num(q) else ''); put('배정 기준일', F.any('신주배정기준일')); put('상장 예정일', F.any('신주의상장예정일')); key = num(c)
    elif ty == 'div' and s.startswith('주식배당'):
        q = next((r[-1] for L, r in F.r if L[0].startswith('1주당배당주식수') and any('보통' in l for l in L)), ''); c = next((r[-1] for L, r in F.r if L[0].startswith('배당주식총수') and any('보통' in l for l in L)), ''); d.update(t='주식 배당' + (f', 보통주 한 주에 {q}주' if num(q) else '')); put('나눠 줄 보통주', c + '주' if num(c) else ''); put('배당 기준일', F.any('배당기준일')); key = num(q)
    elif ty == 'con' or ty == 'end':
        money([('계약금액총액(원)',), '계약금액(원)', '확정계약금액', '해지금액(원)', '해지금액', '계약금액'], ([('최근매출액(원)',), '최근매출액'], ['매출액대비(%)', '매출액대비']), '최근 매출')
        d.update(t=tidy(F.any('체결계약명', '해지계약명', '세부내용', '세부물건') or F.any('판매공급계약내용', '판매공급계약구분', '판매공급계약해지내용'), 70), who=corp(F.any('계약상대방', '계약상대')), s=day(F.any(('계약기간', '시작일'), '시작일')), end=day(F.any(('계약기간', '종료일'), '종료일')))
        put('판매·공급지역', F.any('판매공급지역')); put('회사와의 관계', F.any('회사와의관계')); put('해지 사유', F.any('해지주요사유', '해지사유', '주요해지사유'), 120); put('공개를 미룬 날', F.any('유보기한')); put('조건', F.any('계약조건')) 
        key = d['t']
        if ty == 'end': d['end'] = ''
    elif ty == 'inv' and '시설투자' in s:
        money(['투자금액(원)', '투자금액'], (['자기자본(원)', '자기자본'], ['자기자본대비(%)', '자기자본대비']), '자기자본'); d.update(t=tidy(F.any('투자대상') or F.any('투자구분'), 70), s=day(F.any(('투자기간', '시작일'))), end=day(F.any(('투자기간', '종료일')))); put('투자 구분', F.any('투자구분')); put('투자 목적', F.any('투자목적'), 120); key = d['t']; rent(d, F.any('투자목적'), next((' '.join(r) for r in R if '기타투자판단' in sq(r[0])), ''))
    elif ty == 'inv' or (ty == 'sell' and '유형자산' in s):
        w = '취득' if ty == 'inv' else '처분'; money([w + '금액(원)', w + '가액(원)', w + '금액', '양수금액(원)', '양도금액(원)', '양수금액', '양도금액'], (['자산총액(원)', '자산총액', '지배회사의연결자산총액(원)', '연결자산총액(원)'], ['자산총액대비(%)', '자산총액대비', '지배회사의연결자산총액대비(%)', '연결자산총액대비(%)']), '자산'); d.update(t=tidy(F.any(w + '물건명', w + '목적물', '물건명', '취득대상', '자산명'), 60), who=corp(F.any('거래상대방', '거래상대', '거래상대방명') if '양수결정' not in s and '양도결정' not in s else F.side('회사명(성명)')), end=day(F.any(w + '예정일자', ('양수예정일자', '양수기준일'), ('양도예정일자', '양도기준일'), '등기예정일자'))); put(w + ' 목적', F.any(w + '목적', '양수목적', '양도목적'), 120); put('거래 상대와의 관계', F.any('회사와의관계')); key = d['t']
    elif ty in ('ma', 'sell'):
        w = '취득' if ty == 'ma' else '처분'; nm = F.side('회사명') or F.side('회사명(국적)') or F.any(('발행회사', '회사명')); nm = re.sub(r'^1\.\s*(.+?)\s*2\..*$', r'\1 외', nm); nm = re.sub(rf'\s*\((?:{LAND})[^()]*\)$', '', nm); nm = '' if re.fullmatch(rf'(?:{LAND})(\s*\([^()]*\))?', nm.strip()) else nm; money([w + '금액(원)', '양수금액(원)', '양도금액(원)'], (['자기자본(원)', '자기자본(원)(C)'], ['자기자본대비(%)']), '자기자본'); w2 = '양수' if '양수결정' in s else '양도' if '양도결정' in s else w; tr = next((r[i + 1] for r in R if '거래상대' in sq(r[0]) for i, c in enumerate(r[:-1]) if lab(c) == '회사명(성명)' and lab(r[i + 1]) != '회사명(성명)' and not nil(r[i + 1])), ''); d.update(who=corp(tr), t=(corp(nm, 50) + f' 지분 {w}').strip(), end=day(F.any(w + '예정일자', ('양수예정일자', '양수기준일'), ('양도예정일자', '양도기준일'), '양수예정일자', '양도예정일자')))
        p = F.any((w + '후소유주식수및지분비율', '지분비율(%)'), (w2 + '후소유주식수및지분비율', '지분비율(%)')); put('거래 뒤 지분율', p + '%' if num(p) is not None else ''); put(w + ' 방법', F.any(w + '방법')); put(w + ' 목적', F.any(w + '목적', w2 + '목적'), 120); put('하는 일', F.side('주요사업')); put('회사와의 관계', F.side('회사와관계')); key = nm
    elif ty == 'div':
        p = next((v for L, r in F.r for v in [r[-1]] if L and L[0].startswith('1주당배당금') and any('보통' in l for l in L)), ''); y = next((v for L, r in F.r for v in [r[-1]] if L and L[0].startswith('시가배당') and any('보통' in l for l in L)), '')
        d.update(amt=F.n('배당금총액(원)', '배당금총액'), t=f"{F.any('배당구분') or '배당'}, 보통주 한 주에 {p}원" if num(p) else F.any('배당구분') or '배당', end=day(F.any('배당금지급예정일자'))); put('한 주에 (보통주)', p + '원' if num(p) else ''); put('시가배당률', y + '%' if num(y) else ''); put('배당 기준일', F.any('배당기준일')); key = d['amt'] or num(p)
    elif ty == 'burn':
        c = next((r[-1] for L, r in F.r if L[0].startswith('소각할주식의종류와수') and any('보통' in l for l in L)), ''); n = next((r[-1] for L, r in F.r if L[0].startswith('발행주식총수') and any('보통' in l for l in L)), ''); a, b = num(c), num(n)
        d.update(amt=F.n('소각예정금액(원)', '소각예정금액'), t='자기주식 소각', end=day(F.any('소각예정일'))); put('소각할 보통주', c + '주' if a else '')
        if a and b and a < b: d['pct'], d['of'] = round(a / b * 100, 2), '발행주식'
        put('취득 방법', F.any('소각할주식의취득방법')); key = a or d['amt']
    elif ty == 'paid':
        P = {k: sum(num(v) or 0 for L, r in F.r for v in [r[-1]] if L[0].startswith('자금조달의목적') and any(l.startswith(sq(k)) for l in L)) for k, _ in PURP}; a = sum(P.values()); c = next((r[-1] for L, r in F.r if L[0].startswith('신주의종류와수') and any('보통' in l for l in L)), ''); n = next((r[-1] for L, r in F.r if L[0].startswith('증자전발행주식총수') and any('보통' in l for l in L)), '')
        d.update(amt=a or None, t='유상증자' + (f", {F.any('증자방식')}" if F.any('증자방식') else ''), end=day(F.any('납입일')))
        put('새 보통주', c + '주' if num(c) else ''); put('자금 용도', ', '.join(f'{k} {won(v)}' for k, v in P.items() if v), 140); pr = F.any(('신주발행가액', '보통주식(원)'), '신주발행가액'); put('발행가', pr + '원' if num(pr) else '')
        if num(c) and num(n): d['pct'], d['of'] = round(num(c) / num(n) * 100, 2), '증자 전 주식'
        key = a or num(c)
    elif ty in ('cb', 'coco'):
        k = '전환' if '전환사채' in s else '교환' if '교환사채' in s else '행사'; d.update(amt=F.n('사채의권면(전자등록)총액(원)', '권면(전자등록)총액(원)', '사채의권면총액', '권면총액'), t={'전환': '전환사채', '교환': '교환사채', '행사': '신주인수권부사채'}[k] if ty == 'cb' else '조건부자본증권', end=day(F.any('사채만기일')))
        n0 = F.side('회차'); d['t'] += (f' 제{n0}회' if n0.isdigit() else '') + (f", {F.any('사채발행방법')}" if F.any('사채발행방법') in ('사모', '공모') else ''); g = F.any(k + '가액(원/주)', k + '가액'); put(k + '가액', g + '원' if num(g) else ''); q = num(F.any('주식총수대비비율(%)', '주식총수대비비율')); 
        if q: d['pct'], d['of'] = q, '주식 총수'
        g = F.any('만기이자율(%)'); put('만기이자율', g + '%' if num(g) is not None else ''); put('납입일', F.any('납입일')); P = {a: sum(num(r[-1]) or 0 for L, r in F.r if L[0].startswith('자금조달의목적') and any(l.startswith(sq(a)) for l in L)) for a, _ in PURP}; put('자금 용도', ', '.join(f'{a} {won(v)}' for a, v in P.items() if v), 140); key = d['amt']
    elif ty == 'guar':
        w, who = ('채무보증금액(원)', '채무자') if '채무보증' in s else ('담보설정금액(원)', '채무자') if '담보' in s else ('대여금액(원)', '대여상대') if '대여' in s else ('채무인수금액(원)', '채무자'); money([w], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본')
        d.update(t={'채무보': '채무보증', '담보': '담보 제공', '대여': '금전 대여', '채무인': '채무 인수'}[re.search('채무보|담보|대여|채무인', s)[0]], who=corp(F.side(who) or F.side('성명(법인명)') or F.any(who)), s=day(F.any('시작일')), end=day(F.any('종료일'))); put('회사와의 관계', F.any('회사와의관계')); put('채권자', F.any('채권자')); t = F.any('채무보증총잔액(원)', '담보제공총잔액(원)', '금전대여총잔액(원)'); put('총잔액', t + '원' if num(t) else ''); put('대여 목적', F.any('금전대여목적')); key = d['amt'] and d['who']
    elif ty == 'loan':
        money(['차입금액(원)', '단기차입금증가금액(원)', '차입금액'], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본'); d['t'] = '단기차입금 증가'; put('차입 목적', F.any('차입목적')); put('차입 형태', F.any('차입형태')); key = d['amt']
    elif ty == 'law':
        nm = next((c for L, r in F.r if '사건의명칭' in L[0] for c in r[1:] if lab(c) != '사건의명칭'), ''); money(['청구금액(원)', '판결결정금액(원)', '부과금액(원)', '청구금액'], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본')
        d.update(t=('벌금·과징금' if '벌금' in s else '소송 제기' if s.startswith('소송등의제기') else '판결' if '판결' in s else '소송 제기') + (' (경영권 분쟁)' if '경영권분쟁' in s else '') + (', ' + tidy(nm, 50) if nm else ''), who=corp(F.any('원고(신청인)', '원고', '부과기관', '처벌부과기관'))); put('판결 내용', F.any('판결결정내용'), 160); cut_ = re.search(r'((?:손해배상|기존|원심|1심|제1심|항소심|2심)[^.|]{0,14}?판결)[을이]? ?(?:전부 ?|모두 ?)?(취소|파기)', nm + ' ' + F.any('판결결정내용')); put('법원이 한 일', f'법원이 {cut_[1]}을 {cut_[2]}' if cut_ and '판결' in s else ''); am_ = re.search(r'판결 ?결정 ?금액은 ([^.|]{8,110}?) ?(?:의 ?)?합계', re.sub(r'\([^()]*\)', '', x)); put('적힌 금액에 든 것', am_[1].strip() if am_ and '판결' in s else '', 110); put('청구 내용', F.any('청구내용'), 160); put('관할 법원', F.any('관할법원')); put('확인한 날', F.any('확인일자')); key = nm or d['amt']
    elif ty == 'stop' and '중대재해' in s: d.update(t='중대재해 발생'); put('무슨 일', F.any('재해발생내용', '중대재해개요', '재해내용', '발생재해내용', ('중대재해내용', '발생재해내용')), 140); put('다치거나 숨진 사람', ', '.join(f'{b} {v}명' for a, b in (('사망자수', '사망'), ('부상자수', '부상')) for v in [F.any(a, ('중대재해내용', a))] if num(v))); put('일어난 곳', F.any('발생장소', ('중대재해내용', '발생장소'))); put('일어난 날', F.any('재해발생일자', '중대재해발생일자', '발생일자')); key = raw
    elif ty == 'stop':
        money(['생산중단분야의매출액(원)', '영업정지금액(원)', '영업정지분야의매출액(원)', '거래중단금액(원)', '거래중단금액', '해당거래처에대한매출액(원)'], (['최근매출액(원)', '최근매출총액(원)', '최근매출총액'], ['매출액대비(%)', '매출액대비']), '최근 매출')
        w = '생산중단' if '생산' in s else '영업정지' if '영업정지' in s else '거래중단'; d.update(t=w + (f", {tidy(F.any(w + '분야', '거래상대방', '거래상대'), 40)}" if F.any(w + '분야', '거래상대방', '거래상대') else ''), end=day(F.any('생산재개예정일자', '영업재개예정일자'))); d['t'] = ('취소된 ' if re.search('취소 ?확정|처분 ?취소$|처분이? ?취소(되|됨)', F.any(w + '내용')) else '') + d['t']; put('내용', F.any(w + '내용'), 120); put('사유', F.any(w + '사유', '중단사유'), 140); put('중단한 날', F.any(w + '일자', '중단일자')); key = F.any(w + '사유', '중단사유') or d['amt']
    elif ty == 'own':
        g = lambda a, b: next((r[-1] for L, r in F.r if a in L and any(l.startswith(b) for l in L) and not nil(r[-1])), ''); a, b = g('변경전', '최대주주등') or g('변경전', '최대주주'), g('변경후', '최대주주등') or g('변경후', '최대주주')
        q = [num(g(z, '소유비율')) for z in ('변경전', '변경후')]; d.update(t='최대주주 변경', who=corp(b)); put('바뀌기 전', corp(a) + (f' {q[0]:g}%' if q[0] is not None else '')); put('바뀐 뒤', corp(b) + (f' {q[1]:g}%' if q[1] is not None else '')); put('사유', F.any('변경사유'), 120); put('인수 목적', F.any('지분인수목적')); put('바뀐 날', F.any('변경일자'))
        key = a and (b or F.any('변경사유')) and all(v is None or 0 <= v <= 100 for v in q)
    elif ty == 'cbback':   # 두 양식: 거래소의 '만기전 사채 취득'(취득한 뒤), 주요사항보고서의 취득 결정과 매도 결정
        kd = next((k for k in ('신주인수권부사채', '교환사채', '전환사채') if k in s), '사채'); sell = '매도결정' in s or '매도' in s and '취득' not in s; no = next((num(c) for r in R for i, c in enumerate(r[1:], 1) if re.fullmatch(r'제? ?\d{1,3} ?회?차?', c.strip()) and any('회차' in sq(z) or '사채(' in sq(z) or sq(z).startswith(kd) for z in r)), None)
        if '만기전사채취득' in s or '만기전취득' in s and '결정' not in s:
            r = row('사채취득금액'); g = row('취득한사채의권면'); u = ' '.join((r or []) + (g or [])); val = lambda q: next((num(c) for c in (q or [])[1:] if num(c) is not None and re.search(r'\d', c) and '금액' not in c), None); a, b = val(r), val(g); ok = None if not (a and b) else .2 < a / b < 5
            if 'USD' in u or 'EUR' in u or 'JPY' in u: a = b = None
            left = val(row('3.취득후사채의권면') or row('취득후사채의권면')); put('취득한 사채의 액면', won(b)); put('남은 사채의 액면', won(left) if left is not None else ''); put('취득한 날', F.any('-취득일자', '취득일자')); put('사유', F.any('4.만기전취득사유및향후처리방법', '만기전취득사유'), 140); put('돈의 출처', F.any('취득자금의원천'))
        else:
            w = '매도' if sell else '취득'; a = F.n((w + '금액', '금액(원)')); b = F.n(f'{w}대상사채의권면(전자등록)금액(원)', f'{w}대상사채의권면', (f'{w}대상사채의만기전취득내역', f'{w}대상사채의권면(전자등록)금액(원)')); ok = None if not (a and b) else .2 < a / b < 5
            put('사채의 액면', won(b)); put(w + ' 목적', F.any(w + '목적', '만기전취득사유및향후처리방법', '취득사유'), 140); put('상대', F.any('매수인', '거래상대방')) if sell else None; d['end'] = day(F.any('매도대금수령(예정)일', '취득예정일자', '취득예정일'))
        d.update(amt=a, t=(f'제{int(no)}회 ' if no else '') + kd + (' 되팔기' if sell else ' 만기 전에 되사기')); key = a and b and ok is not False
    elif ty == 'refix':
        h = next((i for i, r in enumerate(R) if any(re.match('조정전.*가액', sq(c)) for c in r) and any(re.match('조정후.*가액', sq(c)) for c in r)), None); got = []
        for r in R[h + 1:h + 6] if h is not None else []:
            if sq(r[0]) != sq(R[h][0]) or len(r) != len(R[h]): break
            i, j = (next(k for k, c in enumerate(R[h]) if re.match(w + '.*가액', sq(c))) for w in ('조정전', '조정후')); a, b = num(r[i]), num(r[j]); no = next((num(r[k]) for k, c in enumerate(R[h]) if sq(c) == '회차'), None)
            if a and b: got.append((no, a, b))
        w = {'신': '행사가액', '교': '교환가액'}.get(re.sub(r'\W', '', s)[:1], '전환가액'); w = '주식으로 바꾸는 값' if s.startswith('전환주식') else w
        if got: d['t'] = f'{w} 조정' + (f' (제{int(got[0][0])}회차)' if got[0][0] else '') + f', {got[0][1]:,.0f}원에서 {got[0][2]:,.0f}원으로'
        i = next((i for i, r in enumerate(R) if any(re.match('조정전.*주식수', sq(c)) for c in r)), None); q = R[i + 1] if i is not None and i + 1 < len(R) and len(R[i + 1]) == len(R[i]) else []; z = [num(q[k]) for w2 in ('조정전', '조정후') for k, c in enumerate(R[i]) if re.match(w2 + '.*주식수', sq(c))][:4] if q else []
        if len(z) >= 2 and z[0] and z[-1]: put('바꿀 수 있는 주식', f'{z[0]:,.0f}주에서 {z[-1]:,.0f}주로'); ok = abs(z[0] * got[0][1] / (z[-1] * got[0][2]) - 1) < .02 if got and len(got) == 1 else None   # 사채 금액이 그대로니 가액 × 주식 수가 같아야 한다
        put('사유', F.any('3.조정사유', '조정사유'), 100); key = got and all(.05 < b / a < 20 for _, a, b in got)
    elif ty == 'loss':
        money(['손실누계잔액(원)(기신고분제외)', '손실누계잔액(원)', '손실누계잔액', '손실금액(원)', '손실발생금액(원)(기신고분제외)', '손실발생금액(원)'], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본'); d['t'] = '파생상품 거래 손실' if '파생' in s else '손실 발생'; put('무엇에서', F.any('1.파생상품거래계약의종류및내용', '파생상품거래계약의종류', '파생상품거래종류'), 80); put('까닭', F.any('3.손실발생주요원인', '손실발생주요원인'), 160); key = d['amt'] and ok
    elif ty == 'reorg' and '원리금미지급' in s:
        money([('미지급금액', '합계(원)'), '합계(원)'], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본'); d['t'] = '사채 원리금 미지급'; w = F.any('3.미지급사유및대책', '미지급사유및대책'); put('사유', re.sub(r'^\W*(?:1 ?[.)] ?)?(?:미지급 ?)?사유 ?[:：]? ?', '', w), 140); put('못 준 날', F.any('미지급발생일자')); key = d['amt'] and ok is not False
    elif ty == 'mkt' and '주요개선계획' in s: d['t'] = plain(title); put('내용', re.sub(r"(?<!\d)'(\d\d)\.(\d\d)\.(\d\d)", r'20\1.\2.\3', F.any('2.내용', '내용')), 200); key = raw
    elif ty == 'reorg' and s.startswith('피보증'):
        money(['보증ㆍ담보총액(원)', '보증담보총액(원)'], (['자기자본(원)'], ['자기자본대비(%)']), '자기자본'); w = F.any('3.신청구분', '신청구분') or F.any('결정내용'); d.update(t='보증을 서 준 회사의 ' + (tidy(w, 40) if w else '회생이나 파산'), who=corp(F.side('회사명'))); put('사유', F.any('신청사유', '-신청사유'), 120); put('회사와의 관계', F.any('회사와의관계')); key = d['amt'] and ok is not False and d['who']
    elif ty == 'reorg' and re.match('회생절차|파산', s):
        d['t'] = plain(title); put('사유', F.any('종결사유', '신청사유', '기각사유', '결정사유', '취하사유'), 150); put('신청한 쪽', F.any('신청인', '1.신청인(회사와의관계)', '신청인(회사와의관계)')); put('법원', F.any('관할법원')); put('관리인', F.any('관리인성명', '관리인')); put('정한 날', F.any('결정일자')); put('신청한 날', F.any('신청일자')); key = len(raw) > 1
    elif ty == 'mkt' and (s.startswith('기타시장안내') or s.startswith('투자유의안내')):
        w = max((l.strip(' |') for l in (x or '').split('\n') if not l.startswith('#') and not l.startswith('상장')), key=len, default=''); w = re.sub(r'^\s*제목 ?[:：] ?', '', w.split(' | ')[-1]); m = re.match(r'(.{8,90}?(?:안내|결정|개최|결과|공시|접수|지정|예고|통보|해제|발생)(?: ?\([^)]{2,40}\))?)\s+((?:코스닥|유가|동사|당사|상기|위|한국|거래소|\d|\().*)$', w, re.S)
        d['t'] = plain(title); put('내용', re.sub(r"(?<!\d)'(\d\d)\.(\d\d)\.(\d\d)", r'20\1.\2.\3', m[2] if m else w), 220); key = len(w) > 60
    elif ty == 'fraud' and '조회공시' not in s:   # 금액 ÷ 자기자본이 적힌 비율과 맞을 때만 금액을 쓴다. 금액이 없는 판결 알림(남양유업)은 내용만
        money(['발생금액(원)', '횡령금액(원)', '배임금액(원)', '횡령배임금액(원)', '확인금액(원)', '사실확인금액(원)', '사고금액(원)', '발생금액', '횡령등금액(원)', '횡령ㆍ배임금액(원)'], (['자기자본(원)', '자기자본'], ['자기자본대비(%)', '자기자본대비']), '자기자본'); w = '사실 확인' if '사실확인' in s else '진행 사항' if '진행' in s else '혐의 발생'
        if ok is not True: [d.pop(k, 0) for k in ('amt', 'pct', 'of')]
        d['t'] = '횡령·배임 ' + w; put('내용', re.sub(r'^\W*(?:가|1)[.)]\s*', '', F.any('사고발생내용', '횡령배임내용', '혐의내용', '발생내용', '사실확인내용', '1.사실확인내용', '진행사항', '진행내용', '1.진행사항', '1.혐의내용')), 160); key = d.get('amt') or raw
    elif ty == 'etc': d['t'] = tidy(F.any('제목'), 90); put('내용', F.any('주요내용'), 200); put('확인한 날', F.any('이사회결의일(결정일)또는사실확인일')); key = d['t']
    elif ty == 'ceo':
        g = lambda a: next((r[-1] for L, r in F.r if any(l == a or l == a + '대표이사' for l in L) and not nil(r[-1])), ''); d.update(t='대표이사 변경', who=tidy(g('변경후'), 40)); put('바뀌기 전', g('변경전')); put('바뀐 뒤', g('변경후')); put('사유', F.any('변경사유')); put('바뀐 날', F.any('변경일자', '변경일')); key = g('변경후')
    elif ty == 'buy':
        a = sum(num(r[-1]) or 0 for L, r in F.r if L[0].startswith('취득예정금액')); d.update(amt=F.n('계약금액(원)', '계약금액') if '신탁' in s else a or None, t='자기주식 취득 신탁' if '신탁' in s else '자기주식 취득', s=day(F.any('시작일')), end=day(F.any('종료일'))); c = next((r[-1] for L, r in F.r if L[0].startswith('취득예정주식') and any('보통' in l for l in L)), ''); put('살 보통주', c + '주' if num(c) else ''); put('목적', F.any('취득목적', '계약목적'), 120); key = d['amt'] or num(c)
    elif ty == 'give': a = sum(num(r[-1]) or 0 for L, r in F.r if L[0].startswith('처분예정금액')); d.update(amt=a or None, t='자기주식 처분', end=day(F.any('종료일'))); c = next((r[-1] for L, r in F.r if L[0].startswith('처분예정주식') and any('보통' in l for l in L)), ''); put('팔거나 줄 보통주', c + '주' if num(c) else ''); put('목적', F.any('처분목적'), 120); q = F.any('처분상대방'); put('누구에게', '' if re.search('참조|참고|하단', q) else q); key = d['amt']
    else: return None
    if not key: return None
    slip = next((v for f, _, b in fixes(fix) if b and d.get('amt') and re.search('금액|총액', f) and not re.search('해지|기준', f) for v in [num(b)] if v and round(d['amt'] / v, 3) in (10, 100, 1000, .1, .01, .001)), None)
    b0, b1, _ = before(fixes(fix)); slip = slip or (b0 and b1 and d.get('amt') and abs(d['amt'] - b0) < 2 and abs(b0 - b1) > 2)   # 정정표는 고쳤는데 본문은 옛 금액 그대로
    if ok is False or slip: d.pop('amt', 0); d['bad'] = 1   # 검산이 틀린 금액은 쓰지 않는다
    if sub: d['sub'] = corp(re.sub(r'\(.*?\)', '', sub[1]), 30)
    d.update(raw=raw[:8], ok=ok, src='doc'); return d


def from_det(api, x):
    """전자공시가 칸으로 주는 자료 하나 → 칸"""
    g = lambda k: x.get(k) or ''; n = lambda *k: next((v for q in k for v in [num(x.get(q))] if v), None); d = {}; raw = []; ok = None
    def put(k, v, m=80):
        v = tidy(v, m)
        if v and not nil(v): raw.append([k, v])
    dot = lambda k: (lambda z: f'{z[:4]}-{z[4:6]}-{z[6:]}' if z else '')(day(g(k)))
    purp = lambda pre='fdpp_': (sum(n(pre + k) or 0 for _, k in PURP) or None, ', '.join(f'{a} {won(n(pre + k))}' for a, k in PURP if n(pre + k)))
    if api in ('cvbdIsDecsn', 'bdwtIsDecsn', 'exbdIsDecsn'):
        nm, pr, sh, vs, lo, b0, b1 = {'cvbdIsDecsn': ('전환사채', 'cv_prc', 'cvisstk_cnt', 'cvisstk_tisstk_vs', 'act_mktprcfl_cvprc_lwtrsprc', 'cvrqpd_bgd', 'cvrqpd_edd'), 'bdwtIsDecsn': ('신주인수권부사채', 'ex_prc', 'nstk_isstk_cnt', 'nstk_isstk_tisstk_vs', 'act_mktprcfl_cvprc_lwtrsprc', 'expd_bgd', 'expd_edd'), 'exbdIsDecsn': ('교환사채', 'ex_prc', 'extg_stkcnt', 'extg_tisstk_vs', '', 'exrqpd_bgd', 'exrqpd_edd')}[api]
        d.update(amt=n('bd_fta'), t=f"{nm}{' 제' + g('bd_tm') + '회' if g('bd_tm').isdigit() else ''}, {g('bdis_mthn')}".strip(', '), pct=n(vs), of='주식 총수', end=day(g('bd_mtd'))); w = nm[:2] if nm != '신주인수권부사채' else '행사'
        put(w + '가액', won(n(pr))); put('최저 조정가액', won(n(lo)) if lo else ''); put('표면·만기이자율', f"{g('bd_intr_ex') or '-'}% · {g('bd_intr_sf') or '-'}%" if g('bd_intr_ex') or g('bd_intr_sf') else ''); put('사채 만기일', dot('bd_mtd')); put('납입일', dot('pymd')); put(w + ' 청구 기간', f"{dot(b0)} ~ {dot(b1)}" if day(g(b0)) else ''); put('자금 용도', purp()[1], 140); key = d['amt']
    elif api == 'wdCocobdIsDecsn': d.update(amt=n('bd_fta'), t='상각형 조건부자본증권', end=''); put('자금 용도', purp()[1]); put('납입일', dot('pymd')); key = d['amt']
    elif api in ('piicDecsn', 'pifricDecsn'):
        p = 'piic_' if api[1] == 'i' and api.startswith('pif') else ''; a, u = purp(p + 'fdpp_'); c, b = n(p + 'nstk_ostk_cnt'), n(p + 'bfic_tisstk_ostk'); e = n(p + 'nstk_estk_cnt')
        d.update(amt=a, t='유무상증자' if p else '유상증자', ); d['t'] += f", {g(p + 'ic_mthn')}" if g(p + 'ic_mthn') else ''; put('새 보통주', f'{int(c):,}주' if c else ''); put('새 기타주식', f'{int(e):,}주' if e else '')
        if c and b: d['pct'], d['of'] = round(c / b * 100, 2), '증자 전 주식'
        put('자금 용도', u, 140); put('무상 배정 (한 주에)', g('fric_nstk_ascnt_ps_ostk') + '주' if p and g('fric_nstk_ascnt_ps_ostk') else ''); key = a or c or e
    elif api == 'fricDecsn': c = n('nstk_ostk_cnt'); b = n('bfic_tisstk_ostk'); d.update(t='무상증자', end=day(g('nstk_lstprd'))); put('새 보통주', f'{int(c):,}주' if c else ''); put('배정 (한 주에)', g('nstk_ascnt_ps_ostk') + '주' if g('nstk_ascnt_ps_ostk') else ''); put('배정 기준일', dot('nstk_asstd')); put('상장 예정일', dot('nstk_lstprd')); d.update(pct=round(c / b * 100, 2), of='증자 전 주식') if c and b else 0; key = c
    elif api == 'crDecsn': d.update(t='감자', pct=n('cr_rt_ostk'), of='보통주'); put('방법', g('cr_mth')); put('사유', g('cr_rs'), 120); put('자본금', f"{won(n('bfcr_cpt'))}에서 {won(n('atcr_cpt'))}" if n('bfcr_cpt') and n('atcr_cpt') else ''); put('감자 기준일', dot('cr_std')); d['end'] = day(g('crsc_nstklstprd')); key = g('cr_mth') or d['pct']
    elif api == 'tsstkAqDecsn': d.update(amt=(n('aqpln_prc_ostk') or 0) + (n('aqpln_prc_estk') or 0) or None, t='자기주식 취득', s=day(g('aqexpd_bgd')), end=day(g('aqexpd_edd'))); put('살 보통주', f"{int(n('aqpln_stk_ostk')):,}주" if n('aqpln_stk_ostk') else ''); put('목적', g('aq_pp'), 120); put('방법', g('aq_mth')); key = d['amt']
    elif api == 'tsstkAqTrctrCnsDecsn': d.update(amt=n('ctr_prc'), t='자기주식 취득 신탁', s=day(g('ctr_pd_bgd')), end=day(g('ctr_pd_edd')), who=corp(g('ctr_cns_int'))); put('목적', g('ctr_pp'), 120); key = d['amt']
    elif api == 'tsstkAqTrctrCcDecsn': d.update(amt=n('ctr_prc_bfcc'), t='자기주식 신탁 해지', who=corp(g('cc_int'))); put('사유', g('cc_pp'), 120); put('해지한 날', dot('cc_prd')); put('돌려받는 것', g('tp_rm_atcc')); key = d['amt']
    elif api == 'tsstkDpDecsn': d.update(amt=(n('dppln_prc_ostk') or 0) + (n('dppln_prc_estk') or 0) or None, t='자기주식 처분', s=day(g('dpprpd_bgd')), end=day(g('dpprpd_edd'))); put('팔거나 줄 보통주', f"{int(n('dppln_stk_ostk')):,}주" if n('dppln_stk_ostk') else ''); put('목적', g('dp_pp'), 120); key = d['amt']
    elif api in ('otcprStkInvscrInhDecsn', 'otcprStkInvscrTrfDecsn'):
        a = 'inhdtl_' if 'Inh' in api else 'trfdtl_'; w = '취득' if 'Inh' in api else '처분'; am, eq, q = n(a + ('inhprc' if w == '취득' else 'trfprc')), n(a + 'ecpt'), n(a + 'ecpt_vs'); ok = check(am, eq, q)
        d.update(amt=am, t=corp(g('iscmp_cmpnm'), 50) + f' 지분 {w}', who=corp(g('dlptn_cmpnm')), end=day(g('inh_prd') or g('trf_prd')), **({'pct': q, 'of': '자기자본'} if q and ok is not False else {})); put('거래 뒤 지분율', (g('atinh_eqrt') or g('attrf_eqrt')) and (g('atinh_eqrt') or g('attrf_eqrt')) + '%'); put('목적', g('inh_pp') or g('trf_pp'), 120); put('대상 회사가 하는 일', g('iscmp_mbsn')); put('거래 상대와의 관계', g('dlptn_rl_cmpn')); key = g('iscmp_cmpnm') and am
    elif api in ('tgastInhDecsn', 'tgastTrfDecsn'):
        i = 'Inh' in api; a = 'inhdtl_' if i else 'trfdtl_'; am, b, q = n(a + ('inhprc' if i else 'trfprc')), n(a + 'tast'), n(a + 'tast_vs'); ok = check(am, b, q)
        d.update(amt=am, t=f"{tidy(g('ast_sen'), 30)} {'취득' if i else '처분'}", who=corp(g('dlptn_cmpnm')), end=day(g('inh_prd_inh_std') or g('trf_prd_trf_std')), **({'pct': q, 'of': '자산'} if q and ok is not False else {})); put('무엇을', g('ast_nm')); put('목적', g('inh_pp') or g('trf_pp'), 120); put('거래 상대와의 관계', g('dlptn_rl_cmpn')); key = am
    elif api in ('bsnInhDecsn', 'bsnTrfDecsn'): i = 'Inh' in api; d.update(amt=n('inh_prc', 'trf_prc'), t=(lambda n, w: n if n.endswith(w) else f'{n} {w}')(tidy(g('inh_bsn') or g('trf_bsn'), 50), '양수' if i else '양도'), who=corp(g('dlptn_cmpnm')), end=day(g('inh_prd_inh_std') or g('trf_prd_trf_std')), pct=n('sl_rt'), of='매출'); put('목적', g('inh_pp') or g('trf_pp'), 120); key = d['amt']
    elif api == 'cmpMgDecsn': d.update(t='합병, ' + corp(g('mgptncmp_cmpnm'), 40), who=corp(g('mgptncmp_cmpnm')), end=day(g('mgsc_mgdt'))); put('방식', g('mg_mth'), 120); put('합병 비율', g('mg_rt'), 100); put('목적', g('mg_pp'), 120); put('상대와의 관계', g('mgptncmp_rl_cmpn')); put('상대 회사 매출', won(n('rbsnfdtl_sl'))); put('합병 기일', dot('mgsc_mgdt')); key = g('mgptncmp_cmpnm') and g('mg_mth')
    elif api == 'cmpDvDecsn': d.update(t='회사 분할, ' + corp(g('dvfcmp_cmpnm'), 40), end=day(g('dvdt'))); put('새 회사가 할 일', g('dvfcmp_mbsn')); put('나뉘는 부문 매출', won(n('dvfcmp_nbsn_rsl'))); put('분할 비율', g('dv_rt'), 100); put('새 회사 재상장', g('dvfcmp_rlst_atn')); put('분할 기일', dot('dvdt')); key = g('dvfcmp_cmpnm')
    elif api == 'cmpDvmgDecsn': d.update(t='분할합병, ' + corp(g('mgptncmp_cmpnm'), 40), who=corp(g('mgptncmp_cmpnm')), end=day(g('dvmgsc_dvmgdt'))); put('비율', g('dvmg_rt'), 100); key = g('mgptncmp_cmpnm')
    elif api == 'stkExtrDecsn': d.update(t=f"{g('extr_sen') or '주식교환'}, " + corp(g('extr_tgcmp_cmpnm'), 40), who=corp(g('extr_tgcmp_cmpnm')), end=day(g('extrsc_extrdt'))); put('비율', g('extr_rt'), 100); put('목적', g('extr_pp'), 120); put('교환하는 날', dot('extrsc_extrdt')); key = g('extr_tgcmp_cmpnm')
    elif api == 'bsnSp': am, b, q = n('bsnsp_amt'), n('rsl'), n('sl_vs'); ok = check(am, b, q); d.update(amt=am, t='영업정지, ' + tidy(g('bsnsp_rm'), 50), **({'pct': q, 'of': '최근 매출'} if q and ok is not False else {})); put('무슨 정지', g('bsnsp_cn'), 120); put('사유', g('bsnsp_rs'), 140); put('영향', g('bsnsp_af'), 120); put('정지한 날', dot('bsnspd')); key = g('bsnsp_rm') or g('bsnsp_cn')
    elif api == 'lwstLg': d.update(t='소송, ' + tidy(re.sub(r'^\d{4}\s*[가-힣]{1,3}\s*\d+\s*', '', g('icnm')), 50), who=corp(g('ac_ap'))); put('청구 내용', g('rq_cn'), 160); put('관할 법원', g('cpct')); put('제기한 날', dot('lgd')); put('회사 대응', g('ft_ctp'), 120); key = g('icnm')
    elif api == 'dfOcr': d.update(amt=n('df_amt'), t='부도 발생'); put('내용', g('df_cn'), 120); put('사유', g('df_rs'), 120); key = g('df_cn')
    elif api == 'ctrcvsBgrq': d.update(t='회생절차 개시 신청', who=corp(g('apcnt'))); put('사유', g('rq_rs'), 120); put('법원', g('cpct')); key = g('rq_rs') or g('apcnt')
    elif api in ('bnkMngtPcbg', 'bnkMngtPcsp'): d.update(t='채권은행 관리 절차 ' + ('개시' if api.endswith('bg') else '중단')); put('기관', g('mngt_int')); put('사유', g('mngt_rs') or g('sp_rs'), 120); put('기간', g('mngt_pd')); key = raw
    else: return None
    if not key: return None
    d['t'] = d['t'].strip(' ,')   # 상대 이름이 비면 '합병, ' 처럼 끝나지 않게
    if ok is False: d.pop('amt', 0); d['bad'] = 1
    d.update(raw=raw[:8], ok=ok, src='det', bd=day(g('bddd') or g('fric_bddd') or g('aq_dd') or g('dp_dd'))); return d


# ── 정정표 ─────────────────────────────────────────────────────
ISAMT = lambda f: bool(re.search(r'금액|총액|가액|배당금|자금|잔액|단가|발행가', f)) and not re.search(r'%|비율|대비|주식수|자기자본|최근매출|자본금', f)
SKIPF = re.compile(r'기타투자|관련공시|참석|자기자본|최근매출|발행주식총수|자본금|대규모법인|이사회결의|외부평가|정정사유')


PART = re.compile(r'(?:^|(?<=[\s\-]))([가-힣][가-힣()%/·ㆍ ]{1,24}?)\s*:\s*')
def parts(s):
    """'투자금액(원) : 28,480,000,000 - 자기자본대비(%) : 5.3' → {이름: 값}. 한 칸에 여럿을 적은 정정표"""
    p = PART.split(s or ''); return {tidy(k): tidy(v) for k, v in zip(p[1::2], p[2::2]) if tidy(v)} if len(p) > 2 and not tidy(p[0]) else {}


DATE = re.compile(r"(20\d\d|'?\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})\s*일?")
def moved(a, b):
    """긴 글에서 날짜 하나만 바뀌었으면 [무슨 날, 앞, 뒤]. 예: 지급 조건 글의 잔금 날만 한 해 미룬 것 (젠큐릭스)"""
    A, B = list(DATE.finditer(a)), list(DATE.finditer(b))
    if len(A) != len(B) or not A or pure(DATE.sub('', a)) != pure(DATE.sub('', b)): return None
    D = [(x, y) for x, y in zip(A, B) if day(x[0]) != day(y[0])]
    if len(D) != 1 or not day(D[0][0][0]) or not day(D[0][1][0]): return None
    x, y = D[0]; w = sq(a[max(0, x.start() - 16):x.start()]); f = next((n for q, n in ((r'잔금일?[:(]?$', '잔금 날'), (r'중도금[^:]*[:(]?$', '중도금 날'), (r'계약금[^:]*[:(]?$', '계약금 날'), (r'지급일?[:(]?$', '돈 주는 날'), (r'납입일?[:(]?$', '돈 넣는 날')) if re.search(q, w)), '')
    iso = lambda d: f'{d[:4]}-{d[4:6]}-{d[6:]}'; return (f, iso(day(x[0])), iso(day(y[0]))) if f else None


def fixes(rs):
    """정정표 줄 → [이름, 앞, 뒤]. 긴 글은 [이름, '', ''] (글이 바뀜)"""
    out, seen, path = [], set(), ''
    more = []
    for r in rs:
        p, q = (parts(r[-2]), parts(r[-1])) if len(r) > 2 else ({}, {})
        more += [[k, p.get(k, '-'), q.get(k, '-')] for k in dict.fromkeys([*p, *q])] if p and q and set(p) & set(q) else [r]
    for r in more:
        if len(r) < 3: continue
        L = [tidy(re.sub(r'^\s*[\-※]?\s*\d+(-\d+)?\s*[.)]\s*', '', c)) for c in r[:-2]]; L = [l for l in dict.fromkeys(L) if l]; f = re.sub(r'\s*[/>]\s*|\s+-\s*(?=[가-힣])|(?<=간)-(?=[종시])', ' ', re.sub(r'^\s*(계약|투자)\s?내역\s*(?:中|중|[-/>:])?\s*(?=[가-힣])', '', ' '.join(L)))[:44].strip(); a, b = [(lambda v, d: f'{d[:4]}-{d[4:6]}-{d[6:]}' if d and re.fullmatch(r'[\d\s년월일.\-/]+', v) and len(v) < 16 else v)(tidy(v), day(v)) for v in r[-2:]]
        if not f or sq(a) == sq(b) or SKIPF.search(sq(f)): continue
        if max(len(a), len(b)) > 64 and (z := moved(a, b)): f, a, b = z
        long = max(len(a), len(b)) > 64; row = [f, '', ''] if long else [f, a or '-', b or '-']
        if (k := json.dumps(row)) in seen or (row[2] and ISAMT(f) and ('금액', a, b) in seen): continue
        seen.add(('금액', a, b))
        seen.add(k); out.append(row)
    rank = lambda r: 0 if ISAMT(r[0]) and r[2] else 1 if day(r[1]) or day(r[2]) else 2 if re.search('상대|거래처|채무자', r[0]) else 4 if not r[2] else 3
    if any(rank(r) == 0 for r in out): out = [r for r in out if not re.search('(매출액|자기자본|자산총액)대비', sq(r[0]))]   # 금액이 있으면 비율은 되풀이
    return sorted(out, key=rank)[:7]


pure = lambda s: re.sub(r'[^가-힣a-z0-9]', '', (s or '').lower())
HIDE = re.compile(r'비공개|기업|회사|업체|제조사|고객|국내|해외|글로벌|유보|발주처|선주')
def alike(a, b):
    x, y = pure(a), pure(b); return x == y or x in y or y in x or bool(HIDE.search(a)) or bool(HIDE.search(b)) or difflib.SequenceMatcher(None, x, y).ratio() > .7


def before(fx):
    """정정표가 말하는 고치기 전 금액과 끝나는 날, 고친 뒤 금액. 앞판을 찾는 열쇠"""
    A = [(num(a), num(b)) for f, a, b in fx if re.search('계약금액|투자금액|취득금액|처분금액|권면|보증금액|대여금액', sq(f)) and not re.search('해지|조건|최초|기존', f)]; A = [z for z in A if z[0] or z[1]]
    E_ = [day(a) for f, a, _ in fx if re.search('종료일', f)]; return (A[0] if len({z for z in A}) == 1 else (None, None)) + (E_[0] if len(E_) == 1 else '',)


NUMS = re.compile(r'\d[\d,.]{5,}\d')
def olds(rs):
    """정정표의 '정정 전' 칸에 적힌 큰 수들과 글. 앞판을 가려내는 열쇠 (금액의 점과 쉼표를 섞어 쓴 표도 있다)"""
    L = [str(r[-2]) for r in rs if len(r) > 2]; return {int(re.sub(r'\D', '', z)) for c in L for z in NUMS.findall(re.sub(r'(?<=\d)\s*([,.])\s*(?=\d)', r'\1', c))}, pure(' '.join(L))


VAGUE = re.compile(r'^(기타)?(판매|상품|제품|용역|물품)?(공급|판매공급)(계약)?(체결)?$')
def heir(j, i, old):
    """고친 공시 i의 앞판이 j일 수 있나. 같은 날 여러 계약을 한꺼번에 고치면 날짜와 상대만으로는 남의 계약에 붙는다 (하나기술 124억 ← 227억).
    금액이 같거나, 정정표의 정정 전 칸에 j의 금액이 적혔거나, 이름과 시작한 날이 모두 같아야 한다. 이름이 다르면 정정표에 옛 이름이 있거나 금액이 맞아야 한다"""
    if i.get('u') or j.get('u'): return True
    a, b, x, y = j.get('amt') or 0, i.get('amt') or 0, pure(j['t']), pure(i['t']); nm = x == y; like = nm or x in y or y in x or difflib.SequenceMatcher(None, x, y).ratio() > .6
    was = len(x) > 3 and x[:14] in old[1]; s = bool(j.get('s')) and j.get('s') == i.get('s')
    if a and a in old[0]: return True
    if a and b and abs(a - b) <= max(2, b * 1e-6): return like or was or s or VAGUE.match(x) is not None
    if not a: return like or was or s or VAGUE.match(x) is not None      # 숨겼던 금액을 밝힌 것
    if not b: return nm or was
    return nm and s


# ── 한 회사: 처음 공시와 고친 공시 잇기 ─────────────────────────────────
APIS = {'con': (), 'cb': ('cvbdIsDecsn', 'bdwtIsDecsn', 'exbdIsDecsn'), 'paid': ('piicDecsn', 'pifricDecsn'), 'free': ('fricDecsn',), 'red': ('crDecsn',), 'buy': ('tsstkAqDecsn', 'tsstkAqTrctrCnsDecsn'), 'unbuy': ('tsstkAqTrctrCcDecsn',), 'give': ('tsstkDpDecsn',)}
NAME = {'con': '공급계약', 'end': '공급계약 해지', 'inv': '시설투자나 유형자산 취득', 'ma': '지분이나 영업 취득', 'sell': '지분이나 자산 처분', 'merge': '합병·분할', 'own': '최대주주 변경', 'pledge': '최대주주 주식 담보', 'coco': '조건부자본증권', 'cbback': '사채 만기 전 취득이나 매도', 'cb': '사채 발행', 'free': '무상증자', 'paid': '유상증자', 'red': '감자', 'refix': '전환가액 조정', 'div': '배당', 'guar': '보증·담보·대여', 'loan': '단기차입금 증가', 'law': '소송', 'stop': '영업정지·생산중단', 'fraud': '횡령·배임', 'reorg': '회생·부도', 'mkt': '시장 조치', 'ceo': '대표이사 변경', 'loss': '손실 발생', 'etc': '그 밖의 경영사항', 'plan': '회사가 밝힌 계획', 'perf': '실적', 'buy': '자기주식 취득', 'unbuy': '자기주식 신탁 해지', 'give': '자기주식 처분', 'burn': '자기주식 소각'}
isfix = lambda t: bool(re.match(r'^(\[[^\]]*(정정|추가|연장|변경)[^\]]*\])', sq(t)))
issub = lambda t: bool(re.search(r'(?<!투)자회사|종속회사', t))   # '부동산투자회사 금전배당결정'은 리츠 자신의 배당이다


NICE = {'단일판매공급계약체결': '공급계약 체결', '단일판매공급계약해지': '공급계약 해지', '현금현물배당결정': '현금·현물 배당 결정', '연결재무제표기준영업(잠정)실적': '연결 잠정 실적', '영업(잠정)실적': '별도 잠정 실적', '타인에대한채무보증결정': '타인에 대한 채무보증 결정', '타인에대한담보제공결정': '타인에 대한 담보 제공 결정', '영업정지': '영업정지',
        '타법인주식및출자증권취득결정': '다른 회사 지분 취득 결정', '타법인주식및출자증권양수결정': '다른 회사 지분 양수 결정', '타법인주식및출자증권처분결정': '다른 회사 지분 처분 결정', '타법인주식및출자증권양도결정': '다른 회사 지분 양도 결정', '투자판단관련주요경영사항': '투자 판단 관련 주요 경영사항', '기타경영사항': '그 밖의 경영사항',
        '대표이사(대표집행임원)변경': '대표이사 변경', '대표이사변경': '대표이사 변경', '투자판단관련주요경영사항': '투자 판단 관련 주요 경영사항', '기타주요경영사항': '그 밖의 주요 경영사항', '자기주식취득신탁계약해지결정': '자기주식 취득 신탁 해지 결정', '자기주식취득신탁계약체결결정': '자기주식 취득 신탁 체결 결정', '전환사채(해외전환사채포함)발행후만기전사채취득': '전환사채 만기 전 취득', '신주인수권부사채(해외신주인수권부사채포함)발행후만기전사채취득': '신주인수권부사채 만기 전 취득', '교환사채(해외교환사채포함)발행후만기전사채취득': '교환사채 만기 전 취득', '자기전환사채만기전취득결정': '자기 전환사채 만기 전 취득 결정', '자기전환사채매도결정': '자기 전환사채 매도 결정',
        '최대주주변경을수반하는주식담보제공계약체결': '최대주주 주식 담보 제공 계약', '최대주주변경을수반하는주식양수도계약체결': '최대주주 주식 양수도 계약', '최대주주변경': '최대주주 변경', '경영권변경등에관한계약체결': '경영권 변경 계약', '전환가액·신주인수권행사가액·교환가액의조정': '전환·행사·교환가액 조정', '전환가액신주인수권행사가액교환가액의조정': '전환·행사·교환가액 조정', '전환가액의조정': '전환가액 조정', '신주인수권행사가액의조정': '신주인수권 행사가액 조정',
        '자본으로인정되는채무증권발행결정': '자본으로 인정되는 채무증권 발행 결정', '풍문또는보도에대한해명': '풍문이나 보도에 대한 해명', '파생상품거래손실발생': '파생상품 거래 손실 발생', '거래처와의거래중단': '거래처와의 거래 중단', '소송등의제기신청': '소송 제기·신청', '소송등의판결결정': '소송 판결·결정', '벌금등의부과': '벌금 등 부과', '장래사업경영계획': '장래 사업·경영 계획', '기업가치제고계획': '기업가치 제고 계획',
        '부동산투자회사금전배당결정': '리츠 금전 배당 결정', '불성실공시법인지정예고': '불성실공시법인 지정 예고', '불성실공시법인미지정': '불성실공시법인 지정 안 함', '불성실공시법인지정': '불성실공시법인 지정', '횡령배임혐의발생': '횡령·배임 혐의 발생', '횡령배임혐의진행사항': '횡령·배임 혐의 진행 사항', '횡령배임사실확인': '횡령·배임 사실 확인', '주권매매거래정지': '주식 매매거래 정지', '신규시설투자등': '신규 시설투자', '감자결정': '감자 결정', '연결재무제표기준영업실적등에대한전망': '연결 실적 전망', '영업실적등에대한전망': '실적 전망', '상각형조건부자본증권발행결정': '상각형 조건부자본증권 발행 결정', '내부결산시점관리종목지정형식적상장폐지상장적격성실질심사사유발생': '내부 결산에서 관리종목 지정이나 상장폐지 사유 발생', '채권은행등의관리절차개시신청': '채권은행 관리 절차 신청', '채권은행등의관리절차개시': '채권은행 관리 절차 개시', '상장적격성실질심사관련주요개선계획': '상장적격성 실질심사 개선 계획',
        '전환주식의전환가액조정': '전환주식의 전환가액 조정', '자기교환사채만기전취득결정': '자기 교환사채 만기 전 취득 결정', '자기신주인수권부사채만기전취득결정': '자기 신주인수권부사채 만기 전 취득 결정', '해외증권시장주권등상장폐지결정': '해외 시장 상장폐지 결정', '해외증권시장주권등상장폐지': '해외 시장 상장폐지', '수시공시의무관련사항': '수시공시 의무 관련 사항', '출자법인의회생절차및파산절차관련사실등발생': '출자 법인의 회생·파산 절차', '출자법인회생절차및파산관련결정': '출자 법인의 회생·파산 관련 결정', '출자법인회생절차및파산관련신청': '출자 법인의 회생·파산 관련 신청',
        '타인을위한채무보증결정': '타인을 위한 채무보증 결정', '타인을위한담보제공결정': '타인을 위한 담보 제공 결정', '매출채권이외의채권에서발생한손상차손': '매출채권 밖의 채권 손상차손', '신탁계약에의한자기주식처분결정': '신탁 계약에 의한 자기주식 처분 결정', '기타시장안내': '기타 시장 안내'}
def nice(n):
    """붙여 쓴 공시 제목을 읽기 쉽게. 뒤에 붙은 괄호 설명은 남긴다"""
    m = re.match(r'^(조회공시요구)\(([^)]*)\)에대한답변(.*)$', re.sub(r'\s', '', n))
    if m: return '조회공시 답변, ' + {'풍문또는보도': '풍문이나 보도', '현저한시황변동': '주가 급변'}.get(m[2], m[2]) + re.sub(r'^\((.*)\)$', r' (\1)', m[3]).replace('중요정보없음', '중요 정보 없음').replace('중요공시대상없음', '중요 공시 대상 없음')
    k = re.sub(r'[\sㆍ·]', '', n)
    if re.match('매출액또는손익구조', k): return '매출이나 손익 30% (큰 회사 15%) 넘게 변동' if '이상' in k else '매출이나 손익 변동'
    q = max((q for q in NICE if k.startswith(q)), key=len, default='')
    if not q: return re.sub(r'(?<=[가-힣])(결정|발생)(?=$|[ (])', r' \1', re.sub(r'^(유상증자|무상증자|유무상증자|전환사채권|교환사채권|신주인수권부사채권|자기주식|주식|회사|유형자산|영업|단기차입금|채무|금전|회생절차)(?=[가-힣])', r'\1 ', n))
    i = c = 0
    while c < len(q) and i < len(n): c += not re.match(r'[\sㆍ·]', n[i]); i += 1
    return NICE[q] + (' ' + n[i:].strip() if n[i:].strip() else '')


def plain(title):
    n = re.sub(r'\s+', ' ', re.sub(r'^(\[[^\]]*\])+', '', title)).strip(); n = re.sub(r'^주요사항보고서\((.+)\)$', r'\1', n); n = re.sub(r'\)\s*\((자회사|종속회사)[^)]*\)?$', '', n); n = re.sub(r'\((자율공시|자회사의|종속회사의)[^)]*\)?$', '', n).strip()
    if n.count(')') > n.count('('): n = re.sub(r'\)+$', ')' * max(0, n.count('(') - n.count(')') + len(re.search(r'\)*$', n)[0])), n)
    return nice(tidy(re.sub(r'\((자회사|종속회사)[^)]*\)|\((자율공시|안내공시|공정공시)\)|\(일정금액[^)]*\)', '', n).replace('ㆍ', '·'), 70))


def gone(ty, title, why='', fx=()):
    """거둬들인 공시인가 → '' 또는 '철회' 또는 '해지·취소'(맺은 계약이 끊김). 모르면 '' (철회라고 하지 않는다)
    제목에 적혔으면 그것, 아니면 정정사유와 정정표의 뒤 칸. 숨겼던 이름을 밝히는 '공시유보 해제'(필에너지, LS)와 '비밀유지 약정 해제'는 계약이 끝까지 간 것이라 먼저 지운다.
    일부 품목이나 남은 수량만 없앤 것, 상대가 해지를 요청했다는 것만으로는 말하지 않는다. 소송의 '취소'는 법원이 판결을 없앤 것이지 회사가 거둬들인 것이 아니다 (이오플로우)"""
    t, w = sq(title), sq(why)
    if ty == 'law': return '철회' if re.search(r'소송등의제기.*철회', t) else ''
    if ty != 'con' and re.search('철회|결정취소', t) or ty == 'con' and re.search('계약(?:체결)?(?:결정)?(?:철회|취소)', t): return '철회'
    if not isfix(title): return ''
    w = re.sub(r'(?:공시)?유보(?:사유|기간|기한|관련|내용|사항|신청|만료|종료|[에로의인따른한및을를])*해[제지]|비밀유지[가-힣]{0,14}해[제지]', '', w)
    if re.search(r'일부|잔여|수량|물량|품목|분리해지|중단해지|척에대|가능|일정취소|감액|요청', w): return ''
    if ty == 'stop': return '철회' if re.search('직권취소', w) else ''   # '처분 취소 소송'은 다투는 중이고 '작업중지 명령 해제'는 다시 일하는 것이다. 거래나 생산을 멈춘 일을 거둬들인 것이 아니다 (영풍, 제이에스링크)
    if ty == 'pledge' and '상환' in w or '가처분' in w: return ''   # 빚을 갚아 담보가 풀린 것, 법원의 가처분이 취소된 것 (대구백화점)
    if ty == 'con': return '해지·취소' if re.search(r'계약(?:의|을|를)?(?:전부|전체)?(?:철회|취소|해지|해제|파기|무산)|합의해[지제]', w) else ''
    if ty in ('sell', 'ma', 'inv', 'own') and (re.search(r'계약(?:의)?해[제지](?:로|에|합의|통보|$)', w) and not re.search('해제권|해제사유|사유발생|유보|공급계약', w) or any(re.search(r'(?:결정|체결)?계약(?:의)?해제$', sq(q[2])) for q in fx)): return '철회'   # 다 팔거나 사기 전에 계약이 깨진 것 (SK가스, 더바이오메드)
    if ty in ('end', 'guar') and re.search('해[제지]', w) and not re.search('철회|취소', w): return ''   # 갚아서 끝난 보증은 거둬들인 것이 아니다
    return '철회' if re.search('철회|취소|해제(합의|$)|무산', w) or any(re.search('(취소|철회)$', q[2]) for q in fx) else ''


# 대표이사 16건, 주식배당 9건, 회사가 밝힌 계획 14건, 단기차입 3건은 원문과 모두 맞아 켰다 (2026-12-26). 주식배당은 비율 × 주식 수까지 원문 칸 그대로다
# 원문과 견준 표본이 모자라 아직 켜지 않은 종류. 원문을 읽어도 '원문 보기'로 두고, 전자공시가 칸으로 준 자료(from_det)만 쓴다. 표본 20건을 읽어 틀림이 없으면 여기서 지운다
# 감자 22건(무작위)과 무상증자 5건(전부)을 원문 칸과 맞춰 틀림이 없어 켰다 (2026-12-30)
HOLD = ()
def company(L, doc, det, per=None):
    """L: 목록 줄 [종목, 날, 번호, 제목], doc: 번호 → [날, 제목, 글], det: 번호 → (주소, 칸)"""
    out, drop, st = [], 0, collections.Counter()
    for _, d, no, title, *_ in sorted(L, key=lambda r: (r[1], r[2])):
        ty = kind(title)
        if not ty: drop += 1; continue
        x = doc.get(no, ['', '', ''])[2]; r = None
        try:
            if len(x) > 100: r = from_doc(ty, title, x)
            if not r and len(x) > 100: r = proevx2.extra(sys.modules[__name__], ty, title, x)
            if r and ty in HOLD: r = None; st['표본이 모자라 안 켬 ' + ty] += 1
            if not r and no in det: r = from_det(*det[no])
        except (IndexError, KeyError, TypeError, ValueError): st['깨진 자료'] += 1; r = None
        rs, _, why, first = split(x) if len(x) > 100 else ([], [], '', [])
        i = dict(d=d, no=no, ty=ty, **(r or {'u': 1})); i['t'] = i.get('t') or plain(title); i['b'] = re.sub(r'\(.*', '', base(title)); fx = isfix(title); i['off'] = gone(ty, title, why, fixes(rs) if fx else ())
        if fx and not i['off'] and (q := proevx2.quit_(ty, title, x)): i['off'] = '철회'; why = why or tidy(q, 60)
        if fx and not i['off'] and not r and ty in ('red', 'merge', 'paid', 'ma', 'sell') and len(x) > 100 and '부결' in x.split('## 주요사항보고서')[0][:4000]: i['off'] = '부결'   # 주주총회에서 부결돼 칸이 모두 '-'가 된 것 (광명전기 감자)
        if issub(title): i.setdefault('sub', '자회사')
        if fx:
            first = [z for z in first if z < d or z == d]; bd = i.get('bd'); same = [j for j in out if j['ty'] == ty and j['b'] == i['b'] and bool(j.get('sub')) == bool(i.get('sub'))]
            seen = lambda j: [j['d'], j['no'][:8], j.get('no0', j['no'])[:8]] + [y for h in j.get('fix', []) for y in (h[0], h[1][:8])]   # 저녁에 낸 공시는 목록의 날이 이튿날이고, 고친 공시는 접수한 날을 적는다 (엘앤에프 제13회 12월 1일과 2일)
            hoe = lambda z: (re.search(r'제\s?(\d{1,3})\s?회', z.get('t') or '') or [0, ''])[1]
            if ty in ('cb', 'cbback') and hoe(i) and not any('회차' in q[0] for q in fixes(rs)): same = [j for j in same if hoe(j) in ('', hoe(i))]   # 회차가 다르면 다른 사채. 회차를 잘못 적어 고친 것은 잇는다 (넥스틸 1회 → 7회)
            c = [j for j in same if set(first) & set(seen(j))] if first else [j for j in same if bd and -1 <= days(bd, j['d']) <= 5] if bd else []
            if i.get('who') and not any('상대' in f[0] or '채무자' in f[0] for f in fixes(rs)): c = [j for j in c if not j.get('who') or alike(j['who'], i['who']) or (ty in ('con', 'inv') and pure(j['t']) == pure(i['t']))]   # 정정표에 상대가 바뀌었다는 말이 없으면 상대가 같아야 한다
            b0, _, e_ = before(fixes(rs)); near = lambda x, y: abs(x - y) <= max(2, abs(y) * 1e-6)
            if b0:                                                               # 정정표의 '정정 전 금액'이 앞판의 금액과 달라야 할 까닭이 없다: 맞는 것이 있으면 그것만, 다 다르면 잇지 않는다
                hit = [j for j in c if j.get('amt') and near(j['amt'], b0)]; c = hit or [j for j in c if not j.get('amt')]
            near9 = lambda j: bool(i.get('amt') and j.get('amt') and abs(i['amt'] / j['amt'] - 1) <= .35 or i.get('pct') and i.get('pct') == j.get('pct') or i.get('u') and not j.get('u') and any(z and abs(z / (j.get('amt') or 1) - 1) < 1e-5 for z in olds(rs)[0]) or i.get('amt') and j.get('u'))
            if not c and ty in ('paid', 'cb', 'red', 'free', 'burn', 'buy', 'merge'):   # 처음 것과 못 이은 앞의 정정(old 가 같음), 이사회 날을 적은 것(하루이틀 앞), 같은 날 고친 것. 금액이나 비율이 맞을 때만 (리가켐바이오 6월 25일과 26일, 엑셀세라퓨틱스)
                c = [j for j in same if near9(j) and j['d'] <= d and (first and (str(j.get('old')) in first or any(0 <= days(z, j.get('no0', j['no'])[:8]) <= 3 for z in first)) or not first and j['d'] == d)]
                if len(c) > 1: k9 = lambda j: (round(abs((i.get('amt') or 0) / (j.get('amt') or 1e18) - 1), 2), abs((i.get('pct') or 0) - (j.get('pct') or 0)) > .5); m9 = min(map(k9, c)); c = [max((j for j in c if k9(j) == m9), key=lambda j: j['no'])]   # 가장 가까운 것 가운데 마지막 것
            old = olds(rs)
            if ty in ('con', 'inv', 'ma', 'sell') and rs:
                c = [j for j in c if heir(j, i, old)]; tie = lambda j: not e_ or not j.get('end') or j['end'] == e_
                if ty == 'con' and any(tie(j) for j in c): c = [j for j in c if tie(j)]
                if not c and i.get('amt'):                                       # 적힌 날짜가 이번 날짜뿐이면 이름, 정정 전 금액, 정정 전 끝나는 날로 찾는다
                    c = [j for j in same if j.get('amt') and pure(j['t']) == pure(i['t']) and tie(j) and (j['amt'] in old[0] or near(j['amt'], i['amt'])) and (not j.get('s') or not i.get('s') or j['s'] == i['s'])]
            if e_ and len(c) > 1: c = [j for j in c if j.get('end') == e_] or c
            if len(c) > 1 or (c and ty in ('con', 'inv')):
                nk = lambda s: re.sub(r'[^가-힣a-z0-9]', '', (s or '').lower()); sc = lambda j: 4 * (nk(j['t']) == nk(i['t'])) + 2 * (j.get('end') == i.get('end')) + 2 * (bool(i.get('amt')) and j.get('amt') == i.get('amt')) + 2 * (nk(j.get('who')) == nk(i.get('who'))) + (j.get('s') == i.get('s')) + 2 * (ty in ('paid', 'cb') and bool(j.get('amt')) and j['amt'] in old[0]) + 3 * (ty in ('red', 'paid') and bool(i.get('pct')) and abs((j.get('pct') or 0) / i['pct'] - 1) < .02)
                q = sorted(c, key=lambda j: (sc(j), j['no']), reverse=True); tie9 = [j for j in q if sc(j) == sc(q[0])]
                c = q[:1] if len(tie9) == 1 or ty in ('paid', 'cb', 'red') and i.get('amt') and len({(j.get('amt'), j.get('pct')) for j in tie9}) == 1 and tie9[0].get('amt') == i['amt'] else []   # 앞의 정정이 따로 남아 똑같은 줄이 여럿이면 마지막 것에 (애드바이오텍)
            st['고친 공시'] += 1
            if c:
                j = c[0]; st['이음'] += 1; keep = {k: j[k] for k in ('d', 'old') if k in j}; h = j.get('fix', []) + [[d, no, fixes(rs), why]]
                if not h[-1][2] and r and r['src'] == 'doc': h[-1][2] = []
                val = lambda k: j.get(k + '0', j.get(k)); a0, e0 = val('a'), val('e'); a0 = j.get('a0', j.get('amt')); e0 = j.get('e0', j.get('end'))
                n = {**({} if r else {k: v for k, v in j.items() if k not in ('no', 'fix')}), **i, **keep, 'no0': j.get('no0', j['no']), 'fix': h}
                if not r and not j.get('u'): n.pop('u', 0); n['t'] = j['t']; n['late'] = 1   # 고친 판을 못 읽음: 앞판 값이라고 밝힌다
                if per is not None: per[no] = dict(r=r, off=i['off'], root=n['no0'], a=j.get('amt'), e=j.get('end'), w=j.get('who'), fix=h[-1][2], why=why)
                said = j.get('amt') in old[0] or (any(ISAMT(sq(f[0])) and (num(f[1]) or 0) > 0 for f in fixes(rs)) and ty not in ('con', 'inv', 'ma', 'sell'))   # 정정표가 금액을 고쳤다고 말한 때에만 금액이 달라졌다고 한다
                if not said and j.get('amt') != n.get('amt'): a0 = None; n.pop('a0', 0)
                if per is not None and not said: per[no]['a'] = None
                if a0 and n.get('amt') and a0 != n['amt']: n['a0'] = a0
                if e0 and n.get('end') and e0 != n['end']: n['e0'] = e0
                out.remove(j); out.append(n); continue
            if per is not None: per[no] = dict(r=r, off=i['off'], root=no, fix=fixes(rs), why=why)
            i['old'] = min(first) if first and min(first) < d else 1; i['fix'] = [[d, no, fixes(rs), why]]
        elif per is not None: per[no] = dict(r=r, off=i['off'], root=no)
        out.append(i)
    for i in out:
        st['공시'] += 1; st['읽음' if not i.get('u') else '원문 보기'] += 1; st['검산 맞음'] += i.get('ok') is True; st['검산 틀려 버림'] += bool(i.get('bad'))
        i['amt'] = int(i['amt']) if i.get('amt') else 0
        if re.match(r'\s*1\)', i.get('who') or ''): i['who'] = re.sub(r'(^|,)\s*\d+\)\s*', lambda m: (m[1] and ', '), i['who']).strip()   # '1) 허경, 2) 허웅'
        for k in ('ok', 'src', 'bd', 'b', 'bad', 's'): i.pop(k, 0) if k != 's' or i['ty'] not in ('con', 'inv', 'guar') else 0
        for h in i.get('fix') or []:   # 빈 칸은 싣지 않는다
            while len(h) > 2 and not h[-1]: h.pop()
        for k in [k for k in i if i[k] in ('', None, [], 0, False)]: i.pop(k)
        i.setdefault('t', NAME[i['ty']])
        if i.get('pct') and not i.get('of'): i.pop('pct')
    proevx2.follow(out, L); out.sort(key=lambda i: (i['d'], i['no']), reverse=True); return out, drop, st


def load(ev, dc):
    by = collections.defaultdict(list); seen = set()
    for f in sorted(glob.glob(ev + '/list/[BI]-*.json.gz')):
        if re.search(r'-(\d{4})', os.path.basename(f))[1] < FROM: continue
        for r in json.load(gzip.open(f)):
            if r[0] and (r[0], r[2]) not in seen: seen.add((r[0], r[2])); by[r[0]].append(r)
    det = collections.defaultdict(dict)
    for f in glob.glob(ev + '/detail/*.json.gz'):
        a = os.path.basename(f)[:-8]
        for c, v in json.load(gzip.open(f)).items():
            for x in v.get('list') or []: det[c][x['rcept_no']] = (a, x)
    return by, det


def docs(dc, c):
    p = f'{dc}/{c}.json.gz'
    try: return json.load(gzip.open(p)) if os.path.exists(p) else {}
    except (OSError, ValueError, EOFError): return {}


def trouble(by, p, asof):
    """최대주주인 상장회사가 여섯 달 안에 회생, 파산, 부도, 원리금 미지급을 공시했으면 [종목, 이름, 지분율, 날, 번호, 제목] (대동금속과 대동)"""
    L = [r for r in by.get(p[0], []) if days(r[1], asof) <= 183 and kind(r[3]) == 'reorg' and not isfix(r[3]) and not re.search('피보증|기각|종결|취하|해제|출자법인|자회사|종속회사', sq(r[3]))] if p else []
    if not L: return None
    r = max(L, key=lambda r: (r[1], r[2])); return [p[0], p[1], p[2], r[1], r[2], plain(r[3])]


def build(ev, dc, dst, only=None):
    by, det = load(ev, dc); tot = collections.Counter(); size = 0; os.makedirs(dst, exist_ok=True)
    codes = only or sorted(by); asof = max(r[1] for L in by.values() for r in L)
    here = os.path.dirname(os.path.abspath(__file__)); J = lambda n: json.load(open(f'{here}/{n}.json', encoding='utf8')) if os.path.exists(f'{here}/{n}.json') else {}
    gk, par = J('guar'), J('parent')   # 보증이 누구의 무엇에 선 것인지(guar.py), 최대주주가 상장회사인 곳(parent.py)
    for c in codes:
        it, drop, st = company(by.get(c, []), docs(dc, c), det.get(c, {})); tot += st
        for i in it:
            if i['ty'] == 'guar' and (g := gk.get(i['no']) or gk.get(i.get('no0', ''))) and g.get('k'): i['gk'] = g['k']
        s = f'(window.PROEVX=window.PROEVX||{{}})["{c}"]=' + json.dumps({'d': asof, 'i': it, 'n': drop, **({'p': p} if (p := trouble(by, par.get(c), asof)) else {})}, ensure_ascii=False, separators=(',', ':')); size += len(s.encode())
        with open(f'{dst}/{c}.js', 'w') as f: f.write(s)
    print('회사', len(codes), dict(tot), f'{size / 1e6:.1f}MB'); return tot


if __name__ == '__main__':
    build(*sys.argv[1:4], only=sys.argv[4].split(',') if len(sys.argv) > 4 else None)
