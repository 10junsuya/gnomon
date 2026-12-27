#!/usr/bin/env python3
"""Desk 산업 화면의 조선 자료(public/ind/ship.js)를 만든다. AI 없음, 원문에 있는 숫자만.

- 계약: 조선사가 사업보고서와 분기보고서에 적은 '단일판매·공급계약 진행상황' 표(계약금액, 매출로 잡은 돈, 받은 돈)와 수주 공시(tools/deal.json.gz)
- 선가: 수주 공시의 계약금액 ÷ 그 공시에 적힌 계약일 환율 ÷ 척수. 조사기관 값은 쓰지 않는다
- 손으로 옮긴 숫자(FIX)는 모두 원문 줄을 같이 적고, 그 줄이 원문에 그대로 있는지 만들 때마다 확인한다. 없으면 멈춘다
쓰는 법: python3 -I tools/proindship.py <filings-kr 폴더> <events-doc-kr 폴더> <business-kr 폴더> [corpus/kr 폴더]. 그 뒤 같은 폴더로 tools/shipcheck.py 를 돌린다 (원문과 못 맞춘 계약 표시)
"""
import collections, gzip, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIL, EVD, BIZ = sys.argv[1:4]; COR = sys.argv[4] if len(sys.argv) > 4 else ''   # COR: 회사마다의 앞선 보고서 글 (corpus/kr). 보고서 폴더에 3분기 것만 있는 회사의 매출 몫을 찾을 때만 쓴다
YARD = {'329180': 'hhi', '010140': 'shi', '042660': 'hwo', '439260': 'dhs'}
REP = {}


def text(t):
    """회사 한 곳의 글을 보고서(분기, 사업)별로 나눈다"""
    if t not in REP:
        L = gzip.open(f'{FIL}/{t}.txt.gz', 'rt').read().split('\n'); P = {}; k = None
        for l in L:
            m = re.match(r'=== (.*?) \((\d{4}\.\d\d)\) .*rcpNo=(\d+)', l)
            if m: k = {'2026.09': 'q', '2025.12': 'y'}[m[2]]; P[k] = {'no': m[3], 'L': []}
            elif k: P[k]['L'].append(l)
        REP[t] = P
    return REP[t]


num = lambda s: (lambda d, n: None if not d else (-int(d) if n else int(d)))(re.sub(r'[^\d]', '', s or ''), '(' in (s or '') or (s or '').strip().startswith('-') and len((s or '').strip()) > 1)
day = lambda s: (lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else '')(re.search(r'(20\d\d)\D(\d{1,2})\D(\d{1,2})', s or ''))
sq = lambda s: re.sub(r'\s', '', s or '').upper()

# 배 종류. 이름에 적힌 것만으로 정한다. 크기를 적지 않은 배(유조선, P/C선, 컨테이너선)는 선가 견줌에 넣지 않는다
def kind(n):
    s = sq(n)
    if re.search(r'함정|수상함|잠수함|호위함|구축함|광개토|KSS|창정비|함\(|번함|경비함|고속정|상륙|군수지원|소해|기뢰', s): return 'nav'
    if re.search(r'FLNG|FPSO|FPU|FSRU|FCS|해양생산|플랫폼|필드제어|해상구조물|WTIV|풍력발전기설치선|시추|드릴|FP1기', s): return 'off'
    if re.search(r'엔진|마감공사|EPC|풍력|PLANT|플랜트|성능개량|정비|공장|인증서|공사|보증|발전|MRO|부품|서비스', s): return 'x'
    if re.search(r'LNGBV|벙커링', s): return 'gas'
    if re.search(r'LNG', s) and not re.search(r'LPG', s): return 'lng'
    if re.search(r'LPG|VLGC|VLAC|VLEC|MGC|암모니아|AMMONIA|에탄|LCO2|가스', s): return 'gas'
    if re.search(r'컨테이너|TEU|CONTAINER', s): return 'con'
    if re.search(r'VLCC|원유|유조선|P/C|셔틀|SHUTTLE|석유|정유|COT|PC선|탱커|제품운반', s): return 'tnk'
    if re.search(r'PCTC|RORO|RO-RO|쇄빙|여객|벌크|BULK|자동차|연구선|실습선|다목적|선박|척', s): return 'etc'
    return 'x'


def size(n):
    """선가를 견줄 수 있게 크기가 정해진 배만"""
    s = sq(n)
    if ',' in n and len(re.findall(r'\d+척', s)) > 1: return ''
    if re.search(r'벙커링|BV|추진|셔틀|FSRU|쇄빙', s): return ''
    if kind(n) == 'lng': return 'LNG'
    if re.search(r'VLCC|초대형원유', s): return 'VLCC'
    if re.search(r'157,?000DWT|157K|수에즈막스|SUEZMAX|158,?000', s) and '115' not in s: return 'SMAX'
    if re.search(r'VLGC|VLAC|초대형(LPG|암모니아)', s): return 'VLGC'
    if re.search(r'VLEC|에탄', s): return 'VLEC'
    return ''


ships = lambda n: sum(int(x) for x in re.findall(r'(\d+) ?척', n))


def table(t, rep):
    """'공시한 계약 진행상황' 표. 금액은 억 원으로 바꾼다"""
    P = text(t)[rep]; L = P['L']; i = max(k for k, l in enumerate(L) if '공시내용 진행 및 변경사항' in l and l.startswith('##')); R = []
    for l in L[i:i + 170]:
        if re.search(r'미수령 ?사유', l) and R: break
        c = [x.strip() for x in l.split(' | ')]
        if t == '329180' and len(c) == 7 and re.match(r'20\d\d\.', c[0]):
            m = re.search(r'계약명: ?(.*?) ?계약상대방: ?(.*?) ?계약기간: ?(\d{4}-\d\d-\d\d) ?~ ?(\d{4}-\d\d-\d\d)?', c[1]); r = dict(n=m[1], w=m[2], d=day(m[3]), e=day(m[4]), v=c[2:7])
        elif t in ('010140', '439260') and len(c) == 10 and re.match(r'20\d\d-', c[0]):
            r = dict(n=c[1], w=c[2], d=day(c[3]), e=day(c[4]), v=c[5:10])
        elif t == '042660' and len(c) == 12 and re.match(r'\d+', c[0]): r = dict(n=c[2], w=c[3], d=day(c[4]), e=day(c[5]), v=c[7:12])
        else: continue
        if t == '010140' and r['d'] == '20220131' and c[0] == '2023-02-01': r['d'] = '20230131'   # 사업보고서 표의 오타. 배마다 적은 표와 2023년 2월 1일 공시는 2023년 1월 31일
        a, y, s, p, ps = map(num, r.pop('v')); r.update(y=YARD[t], a=a / 100, rv=(y or 0) / 100, rs=(s or 0) / 100, pv=(p or 0) / 100, ps=(ps or 0) / 100, rf=c[0 if t != '042660' else 1][:10], na=int(y is None and s is None and p is None and ps is None or not s and (ps or 0) > a / 2))   # 돈은 받았는데 매출을 0으로 적은 계약은 진행을 알 수 없다
        R.append(r)
    return R, P['no']


DOC = {}
def docs(t):
    if t not in DOC: DOC[t] = json.load(gzip.open(f'{EVD}/{t}.json.gz'))
    return DOC[t]


def rate(x):
    """공시에 적힌 계약일 환율(1달러에 몇 원)"""
    m = re.search(r'환율[^|]{0,40}?(1,?[0-5]\d\d(?:\.\d+)?)', x) or re.search(r'매매기준율[^|]{0,30}?(1,?[0-5]\d\d(?:\.\d+)?)', x)
    return float(m[1].replace(',', '')) if m else None


def deals():
    """수주 공시. 같은 계약을 고친 공시는 prodeal.py 가 이미 한 줄로 묶었다. 009540 은 HD현대삼호 것만(나머지는 329180 과 겹친다)"""
    D = json.load(gzip.open(f'{HERE}/deal.json.gz')); R = []; end = 0
    for t, y in {**YARD, '009540': 'sam', '097230': 'hj'}.items():
        for x in D[t]:
            if t == '009540' and '삼호' not in (x.get('sub') or ''): continue
            if x['kind'] == 'end': continue
            if x['kind'] != 'order' or not x.get('amt'): continue
            k = kind(x['name'])
            if k == 'x' or t == '097230' and k not in ('con', 'tnk', 'lng', 'gas', 'nav', 'etc') or t == '097230' and not re.search('척|함|선', x['name']): continue
            hs = [h[1] for h in x.get('hist', [])]; no = hs[-1] if hs and hs[-1] in docs(t) else x['no']; d = docs(t).get(no); body = d[2] if d else ''   # 고친 계약은 마지막으로 고친 공시를 연다
            fx = rate(body) or next((rate(docs(t)[h][2]) for h in hs if h in docs(t) and rate(docs(t)[h][2])), None)
            R.append(dict(y=y, n=x['name'], w=x.get('who') or '', d=x.get('sign') or x['start'], e=x.get('end') or '', a=x['amt'] / 1e8, no=no, pub=x.get('first') or x['date'], fx=fx, k=k, c=ships(x['name']), z=size(x['name']), aff=x.get('rel') or '', ok=x.get('pct') is not None, dd={x.get('sign') or '', x.get('start') or ''} - {''}, pp={x.get('first') or x['date'], x['date'], *[h[0] for h in x.get('hist', [])]}, aa=[x['amt'] / 1e8] + [h[2] / 1e8 for h in x.get('hist', []) if len(h) > 2 and h[2]]))
    return R


def cell(t, rep, head, nth=0, has=''):
    """head 로 시작하는 nth 번째 줄. 없으면 멈춘다"""
    L = [l for l in text(t)[rep]['L'] if l.startswith(head) and has in l]
    if len(L) <= nth: raise SystemExit(f'원문에 없는 줄: {t} {rep} {head} {nth}')
    return [c.strip() for c in L[nth].split('|')], L[nth]


def n_(c, i, div=100):
    v = num(c[i]); assert v is not None, c; return round(v / div, 4)


HELD = {('shi', '20201218'), ('shi', '20201221'), ('shi', '20201223'), ('hwo', '20190412')}   # 원문에 '계약 발효 시점이 연기', '계약 발효 보류'라고 적힌 계약


def find(D, y, r):
    """보고서 표의 한 줄 r 이 어느 공시인가: 같은 조선사, 같은 배 종류와 척수, 같은 금액(고치기 앞 금액도)이고 계약일이나 공시일이 같은 것. 하나로 안 정해지면 None.
    날짜만 같은 공시를 붙이면 다른 배의 공시가 열린다 (2024-07-08 의 P/C선 2척에 VLGC 2척 공시)"""
    rf = re.sub(r'\D', '', r['rf']); L = [x for x in D if x['y'] == y and x['k'] == kind(r['n']) and x['c'] == ships(r['n']) and (r['d'] in x['dd'] or rf in x['pp']) and any(abs(a - r['a']) <= max(1, .002 * a) for a in x['aa'])]
    return L[0] if len({x['no'] for x in L}) == 1 else next((x for x in L if x['e'] == r['e']), None)


def ev(t, rf, a):
    """배가 아닌 계약(해상풍력 등)의 공시: 그날 나온 계약 공시 가운데 금액(억 원)이 같은 것 하나"""
    s = open(f'{HERE}/../public/evx/{t}.js').read(); d = json.loads(s[s.index(']=') + 2:].rstrip().rstrip(';'))
    L = [x['no'] for x in d['i'] if x['ty'] == 'con' and x['d'] == rf and x['no'] in docs(t) and any(abs(int(z.replace(',', '')) / 1e8 - a) <= 1 for z in re.findall(r'\d{1,3}(?:,\d{3}){3,}', docs(t)[x['no']][2]))]
    return L[0] if len(L) == 1 else ''


def live(D, T, ALL):
    """2027년 이후에 끝나는 계약. 보고서의 진행상황 표에 그 뒤 나온 수주 공시를 더한다"""
    R = {}; used = set()
    for (t, rep, rows, no) in T:
        y = YARD[t]
        for r in rows:
            k = kind(r['n']); c = ships(r['n'])
            if k == 'x' or (y, r['d']) in HELD: continue
            m = find(ALL, y, r); used |= {m['no']} if m else set()   # 공시를 찾으면 가장 최근에 고친 금액과 끝나는 날을 쓴다. 여는 원문과 같은 숫자가 되게
            R[(y, r['d'], c, k, round(r['a']))] = dict(y=y, d=r['d'], e=(m and m['e'] or r['e']), n=r['n'], w=r['w'], a=m['a'] if m else r['a'], c=c, k=k, no=m['no'] if m else no, rep=0 if m else 1)
    for x in D:
        if x['y'] == 'hj' or x['no'] in used or '크레인' in x['n']: continue
        if x['y'] in ('hhi', 'shi', 'hwo') and x['d'] < '20260101': continue   # 끝난 계약이거나 표에 이미 있는 계약
        R[(x['y'], x['d'], x['c'], x['k'], round(x['a']))] = dict(y=x['y'], d=x['d'], e=x['e'], n=x['n'], w=x['w'], a=x['a'], c=x['c'], k=x['k'], no=x['no'], rep=0)
    return list(R.values())


# 배의 어느 자리를 만드는 곳인가. 매출 몫은 2025년 사업보고서(따로 적은 것 말고). 숫자 글자가 원문에 있는지 확인한다
PARTS = [
 ['ins', '화물창 보냉재', 'Cargo Containment Insulation', 'LNG를 영하 163도로 담는 화물창 안쪽에 붙이는 단열 패널과 2차 방벽이에요.', '탑재 뒤 화물창 공사', [['033500', '초저온보냉재 패널(R-PUF)', 'PU단열재 부문 96.0% (2026년 1~9월)', '575,149(96.0%)'], ['017960', 'LNG 화물창 판넬, 유리섬유 강화 우레탄폼', '보냉재가 든 산업재 부문 94.25%', '94.25']]],
 ['eng', '주기관 (저속엔진)', 'Main Engine, Two-stroke', '프로펠러를 돌리는 2행정 엔진이에요. LNG, 메탄올, 암모니아를 같이 태우는 이중연료 엔진이 늘고 있어요.', '도크 탑재', [['329180', '대형 저속엔진과 힘센(HiMSEN) 중속엔진', '엔진기계 부문 15.45% (2026년 1~9월)', '2,782,211(15.45%)'], ['082740', '저속엔진과 SCR', '선박엔진 88.44%', '88.44'], ['071970', '저속엔진, 터보차저, 크랭크샤프트', '선박엔진 78.94%', '78.94']]],
 ['gen', '발전기관 (중속엔진)', 'Auxiliary Engine, Four-stroke', '배 안에서 쓸 전기를 만드는 4행정 엔진이에요. 한 척에 여러 대가 들어가요.', '기관실 의장', [['077970', '선박용과 육상 발전용 디젤엔진. 함정용 특수엔진은 따로 45.93%', '민수사업 37.23%', '37.23']]],
 ['prt', '엔진 부품', 'Engine Components', '엔진 회사가 사서 조립하는 실린더, 밸브, 볼트예요. 배가 다니는 동안 갈아 끼우는 몫도 있어요.', '엔진 조립', [['073010', '배기밸브 스핀들과 시트', '엔진부품 69.0%', '69.0%'], ['101930', '실린더 커버, 프레임 박스, 베드 플레이트', '프레임 박스 21.7%', '21.7'], ['103230', '엔진 볼트, 밸브 시트링', '엔진 볼트 29.52%, 밸브 시트링 17.74%', '29.52'], ['064820', '실린더 라이너. 증권사(케이프투자증권)를 함께 합산하는 회사', '제조 부문 매출 674억 원', '67,433']]],
 ['hse', '선실 (데크하우스)', 'Deck House, Engine Casing', '선원이 지내고 배를 모는 상부 구조물이에요. 통째로 만들어 배 위에 얹어요.', '진수 앞뒤 탑재', [['075580', '데크하우스', '선실 59.0%', '59.0%'], ['014940', '데크하우스, 엔진룸 케이싱, 연돌', '구조물 55.3%', '55.3%']]],
 ['dck', '갑판기계·크레인', 'Deck Machinery, Marine Crane', '닻과 계류줄을 감는 윈치, 호스와 보급품을 옮기는 크레인이에요.', '갑판 의장', [['014940', '선박용 크레인, 윈들러스, 계류 윈치', '크레인 등 44.6%', '44.6%'], ['101000', '프로비전 크레인, 호스 핸들링 크레인, 데크 머시너리', '선박 구성품 64.4%', '64.4']]],
 ['blk', '선체 블록·형강', 'Hull Block, Inverted Angle', '선체를 나눠 만든 덩어리와, 후판 안쪽을 받치는 조선용 형강이에요.', '강재 절단부터 조립', [['460930', '선수, 선미, 중앙부, 기관실 블록과 LPG 탱크', '선박 구성품 98.08%', '98.08'], ['075580', '선체 구조물', '선체 40.2%', '40.2%'], ['054180', '선박 블록', '블록 제작 84.0%', '84.0'], ['133820', '인버티드 앵글 등 조선용 형강', '형강 제품 97.65% (조선 밖 포함)', '97.65%']]],
 ['pip', '배관 스풀', 'Pipe Spool', '기관실과 갑판의 배관을 미리 잘라 이어 붙인 토막이에요. 블록 단계에서 끼워 넣어요.', '선행 의장', [['099410', '배관 스풀 제작과 도장', '배관 스풀 74.4%', '74.4%'], ['333430', '배관 스풀, 환경장비', '배관 스풀 65.1%', '65.1%']]],
 ['ele', '전기·계측·제어', 'Switchboard, Gauging, Cable', '배전반, 탱크 수위 계측, 원격 제어, 조명과 선박용 케이블이에요.', '의장부터 시운전', [['0008Z0', '배전반, 평형수 처리, 선박 자동화', '파워솔루션 46.57%', '46.57%'], ['092460', '탱크 수위 계측, 밸브 원격 제어', '통합 제어 45.9%, 계측 27.3%', '45.9'], ['108380', '선박용 조명과 전자 시스템', 'LED 조명 22.8%, 방폭 조명 7.4%', '22.8'], ['217590', '선박용, 해양용 케이블', '선박용 케이블 제품 68%', '68%']]],
 ['fir', '소화·환경설비', 'Fire Fighting, Sewage Treatment', '화물과 기관실의 불을 끄는 고정식 장치, 오수 처리 장치예요.', '의장', [['085310', 'CO2, 포말, 분말 소화장치', 'CO2 34.2%, 포말 10.3%, 분말 9.3%', '34.2%'], ['333430', '오수 처리 등 환경장비', '환경장비 24.1%', '24.1%'], ['099410', '오수 처리 장치', '환경장비 21.2%', '21.2%']]],
 ['nav', '특수선·함정', 'Naval and Special Vessel', '해군 함정, 경비함, 잠수함이에요. 상선과 다른 야드에서 만들고, 정부 계약은 해마다 나눠 받는 연부액이 많아요.', '별도 특수선 야드', [['097230', '경비함, 고속정, 상륙정', '특수선 20.37%', '20.37%'], ['100090', '방산과 관공선 건조', '특수선 58.97%', '58.97'], ['382900', '잠수함용 연료전지', '연료전지 38.6% (건물용 포함)', '38.6']]],
 ['am', '사후 서비스·정비', 'Aftermarket, MRO', '인도한 배에 부품을 대고, 고치고, 연료 장치를 바꾸는 일이에요.', '인도 뒤', [['443060', '엔진과 배 부품 공급, 개조', 'AM솔루션 47%', '935,079'], ['092460', '광양 수리조선소', '선박 수리 9.5%', '9.5']]],
]


def parts():
    P = json.loads((lambda s: s[s.index('{'):s.rindex('}') + 1])(open(f'{HERE}/../public/prokr.js').read()))['co']; miss = []
    for k in PARTS:
        for c in k[5]:
            assert c[0] in P, c; z = ''
            f = f'{BIZ}/{c[0]}.json.gz'
            if os.path.exists(f): d = json.load(gzip.open(f)); z = d.get('F') or ''; c.append(d.get('no', ''))
            else: c.append('')
            o = f'{HERE}/../public/one/{c[0]}.js'
            if os.path.exists(o): z += open(o).read()
            if os.path.exists(f'{FIL}/{c[0]}.txt.gz'): z += gzip.open(f'{FIL}/{c[0]}.txt.gz', 'rt').read()
            if c[3] not in z and COR and os.path.exists(f'{COR}/{c[0]}.json.gz'): z = gzip.open(f'{COR}/{c[0]}.json.gz', 'rt').read()
            if c[3] not in z: miss.append((k[0], c))
    if miss: raise SystemExit(f'원문에 없는 몫: {miss}')
    return PARTS


def build():
    ALL = deals(); D = [x for x in ALL if x['y'] == 'hwo' or max(x['pp']) >= '20240701']   # 화면에 싣는 공시는 2024년 7월 뒤에 나오거나 고친 것 (한화오션은 앞 것도). 보고서 표와 맞출 때는 모두 본다
    TT = {(t, r): table(t, r) for t, r in (('329180', 'q'), ('329180', 'y'), ('010140', 'y'), ('042660', 'y'))}
    T = [(t, r, *TT[(t, r)]) for t, r in (('329180', 'q'), ('010140', 'y'), ('042660', 'y'))]
    # 대한조선은 공시 표가 상장한 뒤 것만 있어서, 3분기 보고서의 배 한 척씩 적은 표를 쓴다
    dh = []
    for l in text('439260')['q']['L']:
        c = [x.strip() for x in l.split(' | ')]
        if c[0] == '대한조선㈜' and len(c) >= 11 and re.match(r'20\d\d\.', c[3]): dh.append(dict(n=c[1], w=f'{c[2]} 지역 선주', d=day(c[3]), e=day(c[4]), a=num(c[5]) / 100, p=float(c[6]) if re.match(r'[\d.]+$', c[6]) else 0.0))
    V = live(D, T, ALL); no = text('439260')['q']['no']; seen = collections.Counter()
    V = [x for x in V if x['y'] != 'dhs' or not any(z['d'] == x['d'] for z in dh)]
    for z in dh:
        if z['p'] < 100: V.append(dict(y='dhs', d=z['d'], e=z['e'], n=z['n'], w=z['w'], a=z['a'], c=1, k='con' if 'TEU' in z['n'] else 'tnk', no=no, rep=1))
    L = [[x['y'], x['d'], x['e'], re.sub(r'\s+', ' ', x['n']), x['w'], round(x['a']), x['c'], x['k'], x['no'], x['rep']] for x in V if x['e'] >= '20270101']
    L.sort(key=lambda x: (x[2], x[1]))
    # 선가: 크기를 밝힌 배만. 같은 날 다른 공시에 적힌 환율은 쓰지 않는다
    P = sorted([[x['z'], x['d'], x['y'], x['n'], x['w'], round(x['a']), x['c'], x['fx'], x['no'], x['e']] for x in D if x['z'] and x['c'] and x['d'] >= '20210101' and 'BARGE' not in sq(x['n'])], key=lambda x: x[1])
    FX = sorted({(x['d'], x['fx']) for x in D if x['fx'] and x['d'] >= '20210101'}); byday = collections.defaultdict(set)
    for d, v in FX: byday[d].add(v)
    fx = [[d, sorted(v)[0]] for d, v in sorted(byday.items()) if max(v) - min(v) < 1]
    # 수주 연도별: 매출로 잡은 돈과 남은 돈
    def vint(t, r):
        A = collections.defaultdict(lambda: [0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        for x in TT[(t, r)][0]:
            if x['na'] or kind(x['n']) == 'x' and '공사' in x['n'] or (YARD[t], x['d']) in HELD or not x['d'] or '인증서' in x['n']: continue
            k = A[x['d'][:4]]; k[0] += 1; k[1] += x['a']; k[2] += x['rv']; k[3] += x['rs']; k[4] += x['pv']; k[5] += x['ps']; k[6] += max(0, x['a'] - x['rs'])
        return {k: [v[0]] + [round(z) for z in v[1:]] for k, v in sorted(A.items())}
    def tail(t, r):
        """인도까지 남은 기간별로 매출로 잡은 비율과 받은 비율. 배(상선)만"""
        f = lambda s: int(s[:4]) * 12 + int(s[4:6]) + int(s[6:]) / 31; b0 = f('20260930' if r == 'q' else '20251231'); B = [[0, 0.0, 0.0, 0.0] for _ in range(6)]
        for x in TT[(t, r)][0]:
            if kind(x['n']) not in ('lng', 'tnk', 'con', 'gas', 'etc') or x['na'] or (YARD[t], x['d']) in HELD or not x['e']: continue
            m = f(x['e']) - b0; k = B[0 if m <= 6 else 1 if m <= 12 else 2 if m <= 18 else 3 if m <= 24 else 4 if m <= 36 else 5]; k[0] += 1; k[1] += x['a']; k[2] += x['rs']; k[3] += x['ps']
        return [[k[0]] + [round(z) for z in k[1:]] for k in B]
    def prog(t, r):
        R = []
        for x in TT[(t, r)][0]:
            if '인증서' in x['n'] or not x['d']: continue
            m = find(ALL, YARD[t], x)
            R.append([x['d'], x['e'], x['n'], x['w'], round(x['a']), round(x['rv']), round(x['rs']), round(x['pv']), round(x['ps']), ships(x['n']), kind(x['n']), m['no'] if m else ev(t, re.sub(r'\D', '', x['rf'])[:8], x['a']), x['na'], int((YARD[t], x['d']) in HELD)])
        return R
    # 수주에서 인도까지(달). 같은 계약은 한 번만
    f = lambda s: int(s[:4]) * 12 + int(s[4:6]) + int(s[6:]) / 31; U = {}
    for x in V + D:
        if x['k'] in ('lng', 'tnk', 'con', 'gas') and x['e'] and x['d'] >= '20220101' and x['y'] != 'hj' and not (x['y'] == 'dhs' and x['c'] == 1 and x.get('rep')): U[(x['y'], x['d'], x['c'], x['k'], x['e'])] = f(x['e']) - f(x['d'])
    G = collections.defaultdict(list)
    for (y, d, c, k, e), m in U.items(): G[(k, d[:4])].append(m)
    med = lambda a: (lambda s: (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2)(sorted(a)); lead = {k: {y: [len(G[(k, y)]), round(med(G[(k, y)]), 1)] for y in ('2022', '2023', '2024', '2025', '2026') if len(G[(k, y)]) >= 4} for k in ('lng', 'gas', 'tnk', 'con')}
    # 손으로 고른 줄. cell() 이 원문에 없으면 멈춘다. 단위는 억 원
    Q = {}
    def g(key, t, rep, head, i, div=100, nth=0, has=''):
        c, l = cell(t, rep, head, nth, has); Q[key] = [t, rep, l[:400]]; return n_(c, i, div)
    Y = {}
    a = [g('hhi.bk', '329180', 'q', '기말 계약잔액', i) for i in (1, 2)]; a1 = [g('hhi.bk1', '329180', 'q', '기초 계약잔액', i) for i in (1, 2)]; a0 = [g('hhi.bk0', '329180', 'y', '기초 계약잔액', i) for i in (1, 2)]; ad = [g('hhi.add', '329180', 'q', '증감 등', i) for i in (1, 2)]; rv = [-g('hhi.rev', '329180', 'q', '매출액 | (13,936,946)', i) for i in (1, 2)]
    Y['hhi'] = dict(n='HD현대중공업', t='329180', bk=[sum(a0), sum(a1), sum(a)], add=sum(ad), rev=sum(rv), sch=[g('hhi.sch', '329180', 'q', '예상금액', i) for i in (1, 2, 3)], sch1=[g('hhi.sch1', '329180', 'y', '예상금액', i) for i in (1, 2, 3)], ca=[g('hhi.ca', '329180', 'q', '계약자산 (주', i) for i in (2, 1)], cl=[g('hhi.cl', '329180', 'q', '계약부채 (주', i) for i in (2, 1)], loss=[g('hhi.loss1', '329180', 'q', '공사손실충당부채(유동)', 1, nth=1), g('hhi.loss', '329180', 'q', '공사손실충당부채(유동)', 1)], hd=[[g('hhi.hd1', '329180', 'y', '공정가치위험회피 | 통화선도 | USD', 3, 1e5), g('hhi.hd1', '329180', 'y', '공정가치위험회피 | 통화선도 | USD', 5)], [g('hhi.hd', '329180', 'q', '공정가치위험회피 | 통화선도 | USD', 3, 1e5), g('hhi.hd', '329180', 'q', '공정가치위험회피 | 통화선도 | USD', 5)]], rg=[g('hhi.rg', '329180', 'q', '금융기관으로부터 제공받고 있는 보증금액 한도, USD', 2, 1e5), '선박선수금 지급보증 한도'])
    a = [g('kso.bk', '009540', 'q', '기말계약잔액', i) for i in (1, 2)]; a1 = [g('kso.bk1', '009540', 'q', '기초계약잔액', i) for i in (1, 2)]; ad = [g('kso.add', '009540', 'q', '증감 등', i) for i in (1, 2)]; rv = [-g('kso.rev', '009540', 'q', '매출액 | (20,986,616)', i) for i in (1, 2)]
    a0 = [g('kso.bk0', '009540', 'y', "조 선 | '25.12.31 까지", 4), g('kso.bk0', '009540', 'y', "해양플랜트 | '25.12.31 까지", 4)]
    Y['kso'] = dict(n='HD한국조선해양', t='009540', bk=[sum(a0), sum(a1), sum(a)], add=sum(ad), rev=sum(rv), sch=[g('kso.sch', '009540', 'q', '예상금액', i) for i in (1, 2, 3)], sch1=[g('kso.sch1', '009540', 'y', '예상금액', i) for i in (1, 2, 3)], ca=[g('kso.ca', '009540', 'q', '계약자산 (주', i) for i in (2, 1)], cl=[g('kso.cl', '009540', 'q', '계약부채 (주', i) for i in (2, 1)], loss=[g('kso.loss1', '009540', 'q', '유동공사손실충당부채 |', 1, nth=1), g('kso.loss', '009540', 'q', '유동공사손실충당부채 |', 1)], hd=[None, [g('kso.hd', '009540', 'q', '공정가치위험회피 | 통화선도 | USD', 3, 1e5), g('kso.hd', '009540', 'q', '공정가치위험회피 | 통화선도 | USD', 5)]])
    H = '재화나 용역의 이전 시기 | 기간에 걸쳐 이전하는 재화나 서비스 | 부문 | 조선해양'
    Y['shi'] = dict(n='삼성중공업', t='010140', bk=[g('shi.bk0', '010140', 'y', '부문 | 보고부문 | 조선해양', 3, 1e5), g('shi.bk1', '010140', 'q', H, 4, 1e5), g('shi.bk', '010140', 'q', H, 7, 1e5)], add=g('shi.add', '010140', 'q', H, 5, 1e5), rev=g('shi.rev', '010140', 'q', H, 6, 1e5), ca=[g('shi.ca', '010140', 'q', '계약자산 |', i, 1e8) for i in (2, 1)], cl=[g('shi.cl', '010140', 'q', '계약부채 |', i, 1e8) for i in (2, 1)], loss=[g('shi.loss', '010140', 'q', '공사손실충당부채 |', i, 1e8) for i in (2, 1)],
        hd=[[round(sum(num(cell('010140', 'y', h)[0][1]) for h in ('USD | 18,142,800 | KRW', 'USD | 4,123,060 | KRW')) / 1e5, 2), round(sum(num(cell('010140', 'y', h)[0][3]) for h in ('USD | 18,142,800 | KRW', 'USD | 4,123,060 | KRW')) / 1e5, 2)], [round(sum(num(cell('010140', 'q', h)[0][1]) for h in ('USD | 8,265,243 | KRW', 'USD | 14,026,089 | KRW')) / 1e5, 2), round(sum(num(cell('010140', 'q', h)[0][3]) for h in ('USD | 8,265,243 | KRW', 'USD | 14,026,089 | KRW')) / 1e5, 2)]], rg=[g('shi.rg', '010140', 'q', '외화금융부채 [USD, 백만]', 1), '선수금환급보증보험 보증총액'])
    Q['shi.hd'] = ['010140', 'q', cell('010140', 'q', 'USD | 14,026,089 | KRW')[1][:200]]
    tot = '보고기간말 현재 전부 또는 부분적으로 이행되지 않은 건설계약에 배분된 거래가격의 합계'
    b1 = g('hwo.bk1', '042660', 'y', tot, 1); b = g('hwo.bk', '042660', 'q', '합 계 | - | 43,728,837', 6); r_ = g('hwo.rev', '042660', 'q', '합 계 | - | 43,728,837', 4)
    Y['hwo'] = dict(n='한화오션', t='042660', bk=[g('hwo.bk0', '042660', 'y', tot, 1, nth=1), b1, b], add=round(b + r_ - b1, 2), rev=r_, ca=[g('hwo.ca', '042660', 'q', '계약자산 |', i, 1e8) for i in (2, 1)], cl=[g('hwo.cl', '042660', 'q', '계약부채 |', i, 1e8) for i in (2, 1)], loss=[g('hwo.loss1', '042660', 'q', '공사손실충당부채 | 18,434', 4), g('hwo.loss', '042660', 'q', '공사손실충당부채 | 13,927', 4)], hd=[[g('hwo.hd1', '042660', 'y', 'USD 매도 | 1,408.54', 3, 1e4), g('hwo.hd1', '042660', 'y', 'USD 매도 | 1,408.54', 5)], [g('hwo.hd', '042660', 'q', 'USD 매도 | 1,471.09', 3, 1e4), g('hwo.hd', '042660', 'q', 'USD 매도 | 1,471.09', 5)]], rg=[round(sum(num(x) for x in cell('042660', 'q', '실보증잔액, USD')[0][1:4]) / 1e4, 2), '이행보증 실보증잔액'])
    Q['hwo.rg'] = ['042660', 'q', cell('042660', 'q', '실보증잔액, USD')[1]]
    Y['dhs'] = dict(n='대한조선', t='439260', bk=[g('dhs.bk0', '439260', 'y', '선박 | 25년 12월 31일까지', 4), g('dhs.bk1', '439260', 'q', '선박 | 26년 9월 30일까지', 4), g('dhs.bk', '439260', 'q', '선박 | 26년 9월 30일까지', 10)], add=g('dhs.add', '439260', 'q', '선박 | 26년 9월 30일까지', 6), rev=g('dhs.rev', '439260', 'q', '선박 | 26년 9월 30일까지', 8), norg=g('dhs.norg', '439260', 'q', '나머지 수행의무에 배분된 거래가격(R/G미발급)', 4, 1e5), ca=[g('dhs.ca', '439260', 'q', '유동 계약자산', i, 1e8) for i in (2, 1)], cl=[g('dhs.cl', '439260', 'q', '계약부채 |', i, 1e8) for i in (2, 1)], hd=[[g('dhs.hd1', '439260', 'y', '계약금액(USD)', 1, 1e5), 0], [g('dhs.hd', '439260', 'q', '계약금액(USD)', 1, 1e5), 0]])
    Y['dhs']['sch0'] = [g('dhs.sch0', '439260', 'y', '수익인식 | 1,247,686,183', i, 1e5) for i in (1, 2, 3)]; assert abs(sum(Y['dhs']['sch0']) - Y['dhs']['bk'][1]) < 1   # 2025년 말 잔고가 언제 매출이 되나: 1년 이내, 1~2년, 3년 초과. 3분기보고서에는 이 표가 없다
    Y['dhs']['hr'] = [float(cell('439260', 'q', '만기시점 가중평균 선도환율(USD)')[0][i].replace(',', '')) for i in (2, 1)]
    Y['hwo']['hr'] = [float(cell('042660', 'y', 'USD 매도 | 1,408.54')[0][1].replace(',', '')), float(cell('042660', 'q', 'USD 매도 | 1,471.09')[0][1].replace(',', ''))]
    for k in ('hhi', 'shi', 'kso'): Y[k]['hr'] = [round(h[1] / h[0], 1) if h else None for h in Y[k]['hd']]
    hj = '합 계 | 41 | 41,009'
    Y['hj'] = dict(n='HJ중공업 조선부문', t='097230', bk=[None, g('hj.bk1', '097230', 'y', '합 계 | 42 | 40,856', 6, 1), g('hj.bk', '097230', 'q', hj, 6, 1)], rev=sum(g('hj.rev', '097230', 'q', h, 1) for h in ('합 계 | 801,480', '합 계 | 274,265', '합 계 | 48,270')))
    # 야드: 생산능력과 가동률. 재는 단위가 회사마다 다르다
    pc = lambda t, r, h, i: float(re.search(r'[\d.]+', cell(t, r, h)[0][i])[0])
    U2 = [['hhi', '천 GT', [10000, 12467, g('hhi.cap', '329180', 'q', '조 선 | 선 박 | HD현대중공업㈜ | 9,350천 GT | 12,467천 GT(*1) | 10,000천 GT', 3, 1)], [None, pc('329180', 'y', '조 선 | 선 박(*1) | HD현대중공업㈜ | 27,981', 5), pc('329180', 'q', '조 선 | 선박 | HD현대중공업㈜ | 27,566', 5)], '도크 최대 건조 용량', '정상조업도 투입 시수 대비'],
          ['shi', '천 CGRT', [g('shi.cap', '010140', 'q', '조 선 | 선박 등 | 거제 | 3,097', i, 1) for i in (5, 4, 3)], [None, pc('010140', 'y', '조 선 | 23,778', 3), pc('010140', 'q', '조 선 | 18,200.8', 3)], '총조업시간으로 환산', '목표 시수 대비'],
          ['hwo', '천 CGT', [g('hwo.cap', '042660', 'q', '해양 | 상선 | 천CGT', i, 1) for i in (5, 4, 3)], [None, 100.5, 100.0], '생산 실적 기준', '목표 시수 대비'],
          ['dhs', '천 GT', [g('dhs.cap', '439260', 'q', '선박 | 698,148GT', i, 1000) for i in (3, 2, 1)], [None, pc('439260', 'y', '선박 | 3,363', 3), pc('439260', 'q', '선박 | 2,541', 3)], '도크 1기, 수에즈막스 11척 연속 건조', '정상조업도 투입 시수 대비']]
    Q['hhi.ut'] = ['329180', 'q', cell('329180', 'q', '조 선 | 선박 | HD현대중공업㈜ | 27,566')[1]]; Q['shi.ut'] = ['010140', 'q', cell('010140', 'q', '조 선 | 18,200.8')[1]]; Q['dhs.ut'] = ['439260', 'q', cell('439260', 'q', '선박 | 2,541')[1]]
    Q['hwo.ut'] = ['042660', 'q', next(l for l in text('042660')['q']['L'] if '평균가동률 = 100.0%' in l)[:60]]; assert any('평균가동률 = 100.5%' in l for l in text('042660')['y']['L'])
    # 원가: 후판 값(동국제강이 스스로 셈한 판매 단가)과 조선 매출에서 원재료 매입
    st = [[num(x) for x in cell('460860', r, '후판 | 수출')[0][2:5]] for r in 'qy']; dm = []
    for r in 'qy': L_ = text('460860')[r]['L']; dm.append([num(x) for x in L_[next(i for i, l in enumerate(L_) if l.startswith('후판 | 수출')) + 1].split(' | ')[1:4]])
    steel = dict(yr=['2023', '2024', '2025', '2026.1~9'], dom=[dm[1][2], dm[1][1], dm[0][1], dm[0][0]], exp=[st[1][2], st[1][1], st[0][1], st[0][0]], no=text('460860')['q']['no'], no1=text('460860')['y']['no']); assert dm[1][0] == dm[0][1] and dm[1][1] == dm[0][2]
    mat = [['hhi', [num('6,067,774') / 100, num('12,463,099') / 100], [num('6,266,272') / 100, num('13,936,946') / 100]], ['shi', [48560, 104363], [38676, 88135]], ['dhs', [num('597,639') / 100, num('1,228,128') / 100], [num('485,870') / 100, num('990,383') / 100]]]
    for t, r, s_ in (('329180', 'y', '6,067,774('), ('329180', 'y', '| 12,463,099'), ('329180', 'q', '6,266,272('), ('010140', 'y', '48,560(99.5)'), ('010140', 'y', '104,363'), ('010140', 'q', '38,676(98.4)'), ('010140', 'q', '합 계 | 88,135'), ('439260', 'y', '합계 | 597,639'), ('439260', 'y', '합 계 | 1,228,128'), ('439260', 'q', '합계 | 485,870'), ('439260', 'q', '합 계 | 990,383')): assert any(s_ in l for l in text(t)[r]['L']), (t, r, s_)
    assert any('1,358.40원/USD' in l for l in text('042660')['q']['L'])
    # 한국 수주량: 한국조선해양플랜트협회 자료를 HD한국조선해양이 보고서에 옮긴 것
    kr = []
    for h in ('HD현대중공업 | 6,461', 'HD현대삼호 | 2,011', 'HD현대미포 | - | - | - | - | 1,777', '한화오션 | 4,868', '삼성중공업 | 4,461', '기 타 | 1,433', '계 | 19,234'):
        c, l = cell('009540', 'q', h); kr.append([c[0].replace('기 타', '그 밖').replace('계', '한국 합계') if c[0] in ('기 타', '계') else c[0], *[num(c[i]) if c[i] != '-' else 0 for i in (5, 3, 1)], *[float(c[i].strip('%')) if c[i] != '-' else 0 for i in (6, 4, 2)]])
    sup = {'082740': [g('s.082740', '082740', 'q', '합계 | - | - | 41,427', i, 1) for i in (3, 6)], '071970': [g('s.071970', '071970', 'q', '합 계 | - | 1,127,743', i) for i in (2,)] + [g('s.071970', '071970', 'q', '합 계 | - | 1,127,743', 8)], '033500': [None, g('s.033500', '033500', 'q', '합 계 | - | 2,237,699', 6)]}
    Q = {k: [text(v[0])[v[1]]['no'], re.sub(r'^재화나 용역의 이전 시기 \| 기간에 걸쳐 이전하는 재화나 서비스 \| 부문 \| ', '', v[2])] for k, v in Q.items()}
    # 한화오션은 분기보고서에 큰 계약을 배 한 척씩 적는다. 2022년 이전에 받은 LNG선이 얼마나 남았나
    hw = [(c[3], num(c[5]) / 100, float(c[6].strip('%'))) for c in ([z.strip() for z in l.split(' | ')] for l in text('042660')['q']['L']) if c[0] == '한화오션㈜' and len(c) > 8 and c[1] == 'LNGC' and re.match(r'20\d\d-', c[3])]; old = [z for z in hw if z[0] < '2023']; hwo_old = [len(old), sum(z[2] < 100 for z in old), round(sum(z[1] * (1 - z[2] / 100) for z in old))]
    O = dict(asof='2026-12-22', V=L, P=P, fx=fx, spot=[['20260930', 1358.4]], vint={'hhi.q': vint('329180', 'q'), 'hhi.y': vint('329180', 'y'), 'shi.y': vint('010140', 'y'), 'hwo.y': vint('042660', 'y')}, tail={'hhi.q': tail('329180', 'q'), 'shi.y': tail('010140', 'y'), 'hwo.y': tail('042660', 'y')}, prog={'hhi.q': prog('329180', 'q'), 'hhi.y': prog('329180', 'y'), 'shi.y': prog('010140', 'y'), 'hwo.y': prog('042660', 'y')}, lead=lead, Y=Y, U=U2, steel=steel, mat=mat, kr=kr, hwo_old=hwo_old, sup=sup, Q=Q,
        N=sorted([[x['y'], x['d'], x['pub'], x['n'], x['w'], round(x['a']), x['c'], x['k'], x['fx'], x['no'], x['e']] for x in D if x['d'] >= '20240701' and '크레인' not in x['n']], key=lambda x: (x[2], x[1]), reverse=True), rep={YARD.get(t, {'009540': 'kso', '097230': 'hj'}.get(t, t)): [text(t)['q']['no'], text(t)['y']['no']] for t in (*YARD, '009540', '097230', '082740', '071970', '033500')})
    O['parts'] = parts()
    return O


if __name__ == '__main__':
    O = build(); F = os.environ.get('SHIPOUT') or f'{HERE}/../public/ind/ship.js'
    open(F, 'w').write('(window.PROIND=window.PROIND||{}).ship=' + json.dumps(O, ensure_ascii=False, separators=(',', ':')))
    print(os.path.getsize(F), {k: len(v) for k, v in O.items() if hasattr(v, '__len__')})
    for k in ('vint', 'tail', 'lead', 'steel', 'mat', 'kr', 'sup', 'U'): print(k, O[k])
    for k, v in O['Y'].items(): print(k, v)
