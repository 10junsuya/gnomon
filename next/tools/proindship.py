#!/usr/bin/env python3
"""Desk 산업 화면의 조선 자료(public/ind/ship.js)를 만든다. AI 없음, 원문에 있는 숫자만.

- 계약: 조선사가 사업보고서와 분기보고서에 적은 '단일판매·공급계약 진행상황' 표(계약금액, 매출로 잡은 돈, 받은 돈)와 수주 공시(tools/deal.json.gz)
- 선가: 수주 공시의 계약금액 ÷ 그 공시에 적힌 계약일 환율 ÷ 척수. 조사기관 값은 쓰지 않는다
- 손으로 옮긴 숫자(FIX)는 모두 원문 줄을 같이 적고, 그 줄이 원문에 그대로 있는지 만들 때마다 확인한다. 없으면 멈춘다
쓰는 법: python3 -I tools/proindship.py <filings-kr 폴더> <events-doc-kr 폴더>
"""
import collections, gzip, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIL, EVD = sys.argv[1], sys.argv[2]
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
        elif t in ('010140', '439260') and len(c) == 10 or t in ('010140', '439260') and len(c) == 9 and re.match(r'20\d\d-', c[0]):
            r = dict(n=c[1], w=c[2], d=day(c[3]), e=day(c[4]), v=c[5 - (len(c) == 9 and 0):][:5]) if len(c) == 10 else dict(n=c[1], w=c[2], d=day(c[3]), e=day(c[4]), v=[c[5 - 0]] + c[6:9] + ['']) if False else dict(n=c[1], w=c[2], d=day(c[3]), e=day(c[4]), v=c[-5:])
        elif t == '042660' and len(c) == 12 and re.match(r'\d+', c[0]): r = dict(n=c[2], w=c[3], d=day(c[4]), e=day(c[5]), v=c[7:12])
        else: continue
        a, y, s, p, ps = map(num, r.pop('v')); r.update(y=YARD[t], a=a / 100, rv=(y or 0) / 100, rs=(s or 0) / 100, pv=(p or 0) / 100, ps=(ps or 0) / 100, rf=c[0 if t != '042660' else 1][:10], na=int(y is None and s is None and p is None and ps is None)); R.append(r)
    return R, P['no']


DOC = {}
def docs(t):
    if t not in DOC: DOC[t] = json.load(gzip.open(f'{EVD}/{t}.json.gz'))
    return DOC[t]


def rate(x):
    """공시에 적힌 계약일 환율(1달러에 몇 원)"""
    m = re.search(r'환율[^|]{0,40}?(1,[0-5]\d\d(?:\.\d+)?)', x) or re.search(r'매매기준율[^|]{0,30}?(1,[0-5]\d\d(?:\.\d+)?)', x)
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
            d = docs(t).get(x['no']); body = d[2] if d else ''; hs = [h[1] for h in x.get('hist', [])]
            fx = rate(body) or next((rate(docs(t)[h][2]) for h in hs if h in docs(t) and rate(docs(t)[h][2])), None)
            R.append(dict(y=y, n=x['name'], w=x.get('who') or '', d=x.get('sign') or x['start'], e=x.get('end') or '', a=x['amt'] / 1e8, no=x['no'], pub=x.get('first') or x['date'], fx=fx, k=k, c=ships(x['name']), z=size(x['name']), aff=x.get('rel') or '', ok=x.get('pct') is not None))
    return R


if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[3] == 'peek':
    for t, r in (('329180', 'q'), ('329180', 'y'), ('010140', 'y'), ('042660', 'y'), ('439260', 'y')):
        T, no = table(t, r); print('##', t, r, no, len(T), '계약', round(sum(x['a'] for x in T)), '당기매출', round(sum(x['rv'] for x in T)), '남은', round(sum(max(0, x['a'] - x['rs']) for x in T if not x['na'])), 'na', sum(x['na'] for x in T))
        C = collections.defaultdict(lambda: [0, 0, 0, 0])
        for x in T: k = C[x['d'][:4]]; k[0] += x['rv']; k[1] += max(0, x['a'] - x['rs']); k[2] += x['a']; k[3] += ships(x['n'])
        for k in sorted(C): print('  ', k, [round(z) for z in C[k]])
        print('   ', collections.Counter(kind(x['n']) for x in T), [x['n'] for x in T if kind(x['n']) in 'x etc nav off'.split()])
    D = deals(); print(len(D), collections.Counter((x['y'], bool(x['fx'])) for x in D))
    print([(x['y'], x['n'], x['no']) for x in D if not x['fx']][:60])
    for z in ('LNG', 'VLCC', 'SMAX', 'VLGC', 'VLEC'):
        print('##', z)
        for x in sorted((x for x in D if x['z'] == z), key=lambda x: x['d']): print(' ', x['d'], x['y'], x['n'], round(x['a'] / x['c']), x['fx'], round(x['a'] / x['c'] / x['fx'] * 100, 1) if x['fx'] else None, x['e'], x['w'], x['aff'])
    print([(x['y'], x['n']) for x in D if not x['c']])
