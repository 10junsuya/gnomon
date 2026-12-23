#!/usr/bin/env python3
"""Pro 숫자 화면의 업종 줄: 사업별, 업종별 숫자를 분기마다. 지난 보고서 15개의 같은 줄에서 뽑는다 (AI 없음).
보고서는 1월부터 쌓인 숫자를 적으므로, 같은 해 앞 보고서를 빼서 석 달치를 만든다. 근거로 두 줄을 같이 남긴다."""
import gzip, json, os, re
from collections import OrderedDict as OD
HIST = '/tmp/hist/history-kr'; OUT = OD()
def num(s):
    s = s.strip(); m = re.match(r'^[(△-]?\s*△?\s*([\d,]+(?:\.\d+)?)', s.replace('△ ', '△'))
    return None if not m else (-1 if s[0] in '(△-' else 1) * float(m[1].replace(',', ''))
Q = lambda p: f"{p[:4]}Q{int(p[5:]) // 3}"
def names(x, i, n):   # 바로 위 머리줄: 칸 수가 같고 숫자가 없는 줄
    for j in range(i - 1, max(-1, i - 45), -1):
        h = re.split(r' ?\| ?', x[j])
        if len(h) >= n > 3 and len(h) - n <= 1 and not any(re.match(r'^[(△-]?\s*\d', w) and not re.search('[가-힣]', w) for w in h) and sum(bool(w) for w in h[1:]) >= n - 2: return [re.sub(r'\(주\)|㈜|부문$', '', w)[:18] for w in h[1:n]]
        if x[j].startswith('#'): return None
class Co:
    def __init__(s, code): s.c, s.d, s.rows = code, json.load(gzip.open(f'{HIST}/{code}.json.gz')), []; s.x = {p: v[2].split('\n') for p, v in s.d.items()}; OUT[code] = s
    def find(s, p, pat, idx, after=None, nth=0):   # 그 기간 보고서에서 첫 줄. idx 는 칸 번호, 함수면 (줄 번호, 칸들) → 칸 번호
        x = s.x[p]; i0 = next((i for i, l in enumerate(x) if re.search(after, l)), None) if after else 0
        if i0 is None: return None
        for i in range(i0, len(x)):
            if re.search(pat, x[i]):
                c = re.split(r' ?\| ?', x[i]); j = idx(x, i, c) if callable(idx) else idx
                if j is not None and j < len(c) and (num(c[j]) is not None or c[j].strip() == '-'):
                    if nth: nth -= 1; continue
                    return num(c[j]) or 0, [s.d[p][0], c[0], c[1:], j - 1, '', None, names(x, i, len(c))]
    def add(s, k, t, g, pat, idx, scale=1, u='', cum=True, after=None, note='', sub='', of='', lo=None, hi=None, ev='', nx=None, yrs=(), since='', ab=0, alt=None, skip=()):
        # nx: 이듬해 같은 기간 보고서에 비교로 적힌 지난해 숫자 (칸 번호 또는 몇 번째 줄). 회사가 지난 숫자를 고쳐 적은 해에 네 분기 기준을 맞춘다
        v, src, raw = OD(), {}, {p: s.find(p, pat, idx, after) for p in s.d}
        for y in yrs:
            for m in (['03', '06', '09']):
                n = f'{y + 1}.{m}'
                if n not in s.d: continue
                r = s.find(n, nx[2] if len(nx) > 2 else pat, nx[3] if len(nx) > 2 else idx if nx[0] == 'row' else nx[1], after, nx[1] if nx[0] == 'row' else 0)
                if r: raw[f'{y}.{m}'] = (r[0], r[1][:4] + ['next'] + r[1][5:])
        if alt: raw[alt[0]] = s.find(*alt) if alt[1] else (lambda r: (r[0] / 1000, r[1][:4] + ['next'] + r[1][5:]))(s.find('2026.09', r'^고객과의 계약에서 생기는 수익 \| 353,930,867', 8))
        if ab: raw = {p: r and (abs(r[0]), r[1]) for p, r in raw.items()}
        raw = {p: raw.get(p) for p in sorted(raw) if p >= since}
        for p, r in raw.items():
            if not r: continue
            q = Q(p); m = int(p[5:]); z = r[0]; L = [r[1]]
            if cum and m > 3:
                b = raw.get(f'{p[:4]}.{m - 3:02d}')
                if not b: continue
                z -= b[0]; L.append(b[1])
            z *= scale
            if q in skip: continue
            if (lo is not None and z < lo) or (hi is not None and z > hi): print('범위 밖', s.c, t, q, z); continue
            v[q] = round(z, 4); src[q] = L
        s.rows.append(dict(k=k, t=t, g=g, u=u, v=v, src=src, cum=cum, won={.01: '백만 원', 1e-5: '천 원', 1: ''}[abs(scale)], note=note, sub=sub, of=of, ev=ev)); return v
    def calc(s, k, t, g, f, of, how, u='pct', note=''):   # 셈한 줄
        R = {r['k']: r['v'] for r in s.rows}; a = [R[o] for o in of]; v = OD((q, round(f(*[x[q] for x in a]), 4)) for q in a[0] if all(q in x for x in a))
        s.rows.append(dict(k=k, t=t, g=g, u=u, v=v, src={}, cum=False, note=note, sub=1, of=of[0], parts=of, how=how)); return v
def col(name, stop=60):   # 위쪽 머리줄에서 이름이 있는 칸 번호
    def f(x, i, c):
        for j in range(i - 1, max(0, i - stop), -1):
            h = re.split(r' ?\| ?', x[j])
            if len(h) > 4 and any(re.search(name, w) for w in h) and re.search('두산밥캣|컴포넌트', x[j]): return next(n for n, w in enumerate(h) if re.search(name, w))
    return f
# ---- KB금융
N = dict(nx=('col', 2), yrs=(2023, 2024, 2025)); R1 = dict(nx=('row', 1), yrs=(2023, 2024, 2025))
b = Co('105560'); g = '이자와 수수료 (그룹)'
b.add('ii', '이자로 번 돈', g, r'^순이자손익 \| [\d,]+ \|', 1, .01, **N); b.add('fee', '수수료로 번 돈', g, r'^순수수료손익 \| [\d,]+ \|', 1, .01, **N)
b.add('nim', '순이자마진 (NIM), 은행', g, r'^명목순이자마진', 2, u='pct2', cum=False, sub=1, of='ii', note='1월부터 그때까지의 평균이에요. 석 달만 떼어 낸 숫자는 보고서에 없어요.', lo=1, hi=3)
b.add('sga2', '사람과 사무실에 쓴 돈', g, r'^일반관리비 \| \(', 1, -.01, **N); g = '손실에 대비한 힘'
b.add('prov', '떼일 것에 대비해 쌓은 돈', g, r'^신용손실충당금전입액 \| \(', 1, -.01, **N)
b.add('npl', '떼일 듯한 대출, 그룹', g, r'^고정이하여신비율 \| \d', lambda x, i, c: 4 if i < 100 and len(c) > 4 else 1, u='pct2', cum=False, sub=1, of='prov', lo=.3, hi=3)
b.add('ovd', '한 달 넘게 밀린 대출, 은행', g, r'^연체율 \| 총대출채권기준', 2, u='pct2', cum=False, sub=1, of='prov', lo=.05, hi=2)
b.add('cet', '보통주자본비율 (CET1), 그룹', g, r'^보통주자본비율\(c/f\)', 1, u='pct2', cum=False, sub=1, of='eq', lo=10, hi=20); g = '부문마다 번 순이익'
for n, (k, t) in enumerate([('bk', '은행'), ('sec', '증권'), ('ins', '손해보험'), ('card', '카드'), ('life', '생명보험')]): b.add(k, t, g, r'^(당기|분기|반기)순이익 \| 금액', n + 2, .01, **R1)
# ---- 알테오젠
a = Co('196170'); g = '매출 갈래'
a.add('tech', 'ALT-B4 기술료', g, r'^기술용역수익 \| ALT-B4', 2, 1e-5, note='권리를 넘기거나 단계를 넘긴 날 한꺼번에 적어서 분기마다 크게 달라요.')
a.add('prodt', 'ALT-B4 물건 값', g, r'^제품 매출 \| 제품 매출 \|', 2, 1e-5, since='2024.03', note='키트루다 큐렉스에 들어가는 물질을 만들어 넘긴 값이에요.')
a.add('good', '자회사가 판 약', g, r'^상품 ?매출 \| 상품 ?매출 \|', 2, 1e-5)
# ---- 크래프톤
k = Co('259960'); g = '어디서 하는 게임인가'
k.add('mob', '모바일', g, r'^게임 \| 모바일 \|', 3, .01); k.add('pc', 'PC', g, r'^게임 \| PC \|', 3, .01); k.add('con', '콘솔', g, r'^게임 \| 콘솔 \|', 3, .01); k.add('ad', '광고와 콘텐츠', g, r'^광고\(주1\) \| 광고\(주1\) \| 광고 및 콘텐츠', 3, .01, alt=('2025.09', None, None), note='2025년 3분기까지는 다른 매출에 섞여 있었어요. 3분기 숫자는 2026년 3분기 보고서에 비교로 적힌 것이에요.'); g = '어디에 돈을 썼나'
kk = lambda x, i, c: len(c) - 1 if len(c) == 3 else 1 if len(c) == 2 else None
def cost(key, t, pat):   # 3월과 12월은 한 칸, 6월과 9월은 (석 달, 쌓인 것) 두 칸
    def f(x, i, c, p=[None]): return None
    v, src, raw = OD(), {}, {}
    for p in k.d:
        i = next((i for i, l in enumerate(k.x[p]) if re.match(pat + r' \| [\d,]+', l)), None)
        if i is None: continue
        c = k.x[p][i].split(' | '); j = 2 if p[5:] in ('06', '09') and len(c) > 2 else 1; raw[p] = (num(c[j]), [k.d[p][0], c[0], c[1:], j - 1])
    for p, r in raw.items():
        m = int(p[5:]); z = r[0]; L = [r[1]]
        if m > 3:
            o = raw.get(f'{p[:4]}.{m - 3:02d}')
            if not o: continue
            z -= o[0]; L.append(o[1])
        v[Q(p)] = round(z * 1e-5, 4); src[Q(p)] = L
    k.rows.append(dict(k=key, t=t, g=g, u='', v=v, src=src, cum=True, won='천 원', note='', sub='', of='', ev=''))
cost('pay', '월급과 상여', '급여 ?및 ?상여'); cost('out', '남에게 맡긴 일과 수수료', '지급수수료'); cost('app', '앱 장터 수수료와 원가', '앱수수료/매출원가'); cost('mkt', '광고와 홍보', '광고선전비')
# ---- 한화오션
h = Co('042660'); g = '받아 둔 일감'; T = r'^품목 \| 수주일자 \| 납기'; end = lambda x, i, c: len(c) - 1
TOT = lambda k: (lambda x, i, c: len(c) - k)
P = r'^합 ?계 \| 합 ?계 \| 합 ?계 \|'
h.add('bk', '남은 일감', g, P, TOT(1), .01, cum=False, after=T, note='기말에 받아 둔 일이에요. 새로 받으면 늘고 지은 만큼 줄어요. 환율로도 바뀌어요.', lo=1e5)
h.add('bks', '배 (상선)', g, r'^상선 \| ', TOT(1), .01, cum=False, after=T, sub=1, of='bk', alt=('2026.09', r'^기말 공사계약 \| ', 1)); h.add('bkn', '해양과 특수선', g, r'^(해양 및 ?특수선|EP 및 특수선) \| ', TOT(1), .01, cum=False, after=T, sub=1, of='bk', alt=('2026.09', r'^기말 공사계약 \| ', 2), note='2026년부터는 바다 위 설비와 공장 짓는 일(E&I)을 합친 EP 및 특수선이에요.')
h.add('done', '지어서 매출로 적은 일', g, P, lambda x, i, c: len(c) - 3, .01, after=T, ab=1)
V = h.rows[-1]['v']; ks = list(OUT['042660'].d); y4 = OD()
for q in V:
    n = int(q[:4]) * 4 + int(q[5]) - 1; L = [f'{(n - i) // 4}Q{(n - i) % 4 + 1}' for i in range(4)]
    if all(z in V for z in L): y4[q] = sum(V[z] for z in L)
h.rows.append(dict(k='yrs', t='남은 일감은 몇 년 치', g=g, u='yr', v=OD((q, round(h.rows[0]['v'][q] / z, 4)) for q, z in y4.items()), src={}, cum=False, sub=1, of='bk', parts=['bk', 'done'], how='남은 일감 ÷ 최근 네 분기에 지은 일의 합', note='지난 1년과 같은 빠르기로 짓는다고 볼 때예요.'))
# ---- 두산
d = Co('000150'); g = '회사마다 번 이익'; O = r'^영업(손익|이익)[^|]* \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \|'
for key, t, nm in [('dbg', '전자BG', '전자BG'), ('dbc', '두산밥캣', '두산밥캣'), ('dee', '두산에너빌리티', '두산에너빌리티'), ('dfc', '두산퓨얼셀', '두산퓨얼셀'), ('det', '로보틱스, 테스나, 광고 등', '^기타')]: d.add(key, t, g, O, col(nm), .01, **R1)
# ---- 삼성전기
e = Co('009150'); g = '사업마다 판 돈'; SEG = []
for key, t, nm in [('cap', '콘덴서', '컴포넌트'), ('sub', '반도체 기판', '패키지솔루션'), ('camm', '카메라', '광학')]: SEG.append((key, t, nm))
g = '사업마다 번 이익'
def seg(nm):   # 주석 부문 표: 머리줄에서 세 사업의 차례를 읽는다
    def f(x, i, c):
        for j in range(i - 1, max(0, i - 14), -1):
            hh = [w for w in x[j].split(' | ') if re.search('컴포넌트|패키지|광학', w)]
            if len(hh) == 3: return next(q for q, w in enumerate(hh) if nm in w) + 1
    return f
R4 = r' \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)? \| \(?[\d,]+\)?$'
for key, t, nm in SEG: e.add(key, t, '사업마다 판 돈', rf'^{nm}[^|]* \| [^|]* \| [^|]* \| 합 ?계 \|', 4, .01, nx=('row', 1, r'^매출액[^|]*' + R4, seg(nm)), yrs=(2024, 2025))
for key, t, nm in [('capo', '콘덴서', '컴포넌트'), ('subo', '반도체 기판', '패키지'), ('camo', '카메라', '광학')]: e.add(key, t, g, r'^영업(이익|손익)[^|]*' + R4, seg(nm), .01, nx=('row', 1), yrs=(2024, 2025))
g = '사업 이익률'
for x, y, z, t in [('capm', 'capo', 'cap', '콘덴서'), ('subm', 'subo', 'sub', '반도체 기판'), ('camx', 'camo', 'camm', '카메라')]: e.calc(x, t, g, lambda p, q: p / q * 100, [y, z], '사업이 번 이익 ÷ 판 돈')
# ---- 견주기: 사업을 더한 값과 회사 전체 (재무제표)
KR = json.loads(re.search(r'\{.*\}', open('/home/claude/pro-sian/prokr.js').read(), re.S)[0]); 
def chk(code, keys, name, tol=.004):
    T = KR['co'][code][7]; R = {r['k']: r['v'] for r in OUT[code].rows}; ci = KR['cols'].index(name); out = []; o = KR['co'][code][6]
    for i, q in enumerate(KR['Q'][o:]):
        if i < len(T) and T[i] and T[i][ci] is not None and all(q in R[k] for k in keys): z = sum(R[k][q] for k in keys); w = T[i][ci]; out.append(f"{q[2:]}{'=' if abs(z - w) <= max(3, abs(w) * tol) else f'({z:,.0f}/{w:,.0f})'}")
    print('견주기', code, name, ' '.join(out))
if __name__ == '__main__' and os.environ.get('SHOW'): print({k: (type(v).__name__, str(v)[:200]) for k, v in KR.items()})
def util(o, key, t, g, rows, cap, prod, skip=(), of=''):   # 가동률: 생산실적 ÷ 생산능력. 둘 다 석 달치로 바꿔서 나눈다
    raw = {}
    for p in o.d:
        L = rows(p, o.x[p])
        if L: raw[p] = (sum(num(a.split(' | ')[cap[1]]) for a in L[0]), sum(num(a.split(' | ')[prod[1]]) for a in L[1]), [[o.d[p][0], *(lambda c: (c[0], c[1:], j - 1))(a.split(' | '))] for k_, j in ((0, cap[1]), (1, prod[1])) for a in L[k_]] if L[0] is not L[1] else [[o.d[p][0], *(lambda c: (c[0], c[1:], prod[1] - 1, '', cap[1] - 1))(a.split(' | '))] for a in L[0]])
    v, src = OD(), {}
    for p in sorted(raw):
        a, b, l = raw[p]; m = int(p[5:]); q = Q(p)
        if m > 3:
            z = raw.get(f'{p[:4]}.{m - 3:02d}')
            if not z: continue
            a -= z[0]; b -= z[1]; l = l + z[2]
        if q in skip or a <= 0: continue
        v[q] = round(b / a * 100, 4); src[q] = l
    o.rows.append(dict(k=key, t=t, g=g, u='pct', v=v, src=src, cum=True, util=1, how='석 달 생산실적 ÷ 석 달 생산능력', note='보고서의 평균가동률은 1월부터 쌓인 값이라, 석 달만 떼어 다시 셈했어요.' + (' 백만 개 단위로만 적혀 있어 1~2%포인트쯤 다를 수 있어요.' if key == 'mu' else ''), sub='', of=of, ev=''))
def se(nm): return lambda p, x: (lambda r: ([r[0]], [r[1]]) if len(r) >= 2 else None)([l for l in x if re.match(rf'^{nm}[^|]*\(.*\|.*국내 및 ?해외사업장', l)])
for key, t, nm, of in [('cu', '콘덴서', '컴포넌트', 'cap'), ('su', '반도체 기판', '패키지솔루션', 'sub'), ('mu', '카메라', '광학', 'camm')]: util(e, key, t, '가동률', se(nm), (0, 3), (0, 3), ('2024Q3',) if key == 'mu' else (), of)
def ccl(p, x):
    i = next(i for i, l in enumerate(x) if re.search(r'^\(3\) 가동률', l)); r = [l for l in x[i:i + 9] if '동박적층판' in l]; assert len(r) == 4, (p, r); return r, r
util(d, 'cclu', '동박적층판 공장 넷', '전자BG', ccl, (0, 3), (0, 4), of='dbg')
RD = r'^연구개발비용 (합계|계)'
e.add('rd', '연구개발비', '연구개발', RD, 1, .01, skip=('2024Q3',), note='2024년 3분기는 회사가 기준을 바꿔 적어서 비웠어요.'); k.add('rd', '연구개발비', '연구개발', RD, 1, .01); a.add('rd', '연구개발비', '연구개발', RD, 2, 1e-5)
# ---- 큰 고객: 회사가 보고서에 적은 만큼만. 이름을 숨긴 곳은 숨긴 대로
KP = json.loads(re.search(r'\{.*\}', open('/home/claude/pro-sian/prokr.js').read(), re.S)[0])
def revcum(code, p):   # 1월부터 그 분기까지 매출, 억 원
    T = KP['co'][code]; y, m = p.split('.'); n = 0
    for i in range(1, int(m) // 3 + 1):
        r = T[7][KP['Q'].index(f'{y}Q{i}') - T[6]]
        if not r or r[0] is None: return None
        n += r[0]
    return n
def big(o, t, rows, note, name='큰 고객'):   # rows(p, x) → (억 원 또는 None, 비율 또는 None, 근거 줄)
    v, src, amt = OD(), {}, OD()
    for p in sorted(o.d):
        r = rows(p, o.x[p])
        if not r: print('큰 고객 없음', o.c, p); continue
        a, pc, l = r; q = Q(p)
        if pc is None:
            c = revcum(o.c, p)
            if not c: continue
            pc = a / c * 100
        v[q] = round(pc, 4); src[q] = [[o.d[p][0], *l]]
    o.rows.append(dict(k='big', t=t, g=name, u='pct', v=v, src=src, cum=True, won='', note=note, sub='', of='rev', ev='', how='' if o.c == '009150' else '그 고객에게 판 돈 ÷ 전체 매출'))
def r_sem(p, x):
    m = next(m for m in (re.search(r'매출 ?비중은 ?전체 ?매출액 ?대비 ?(약 ?([\d.]+) ?%)', l) for l in x if '주요 매출처는 삼성전자' in l) if m); return None, float(m[2]), ['주요 매출처', ['삼성전자와 그 종속회사', m[1]], 1]
big(e, '삼성전자 비중', r_sem, '삼성전자와 그 자회사에 판 몫이에요. 1월부터 쌓인 매출로 회사가 적은 값이에요.')
def r_kra(p, x):
    l = next((l for l in x if l.startswith('주요고객(A) | ')), None)
    if not l:
        i = next((i for i, l in enumerate(x) if re.search(r'연결회사 ?(?:매출액|영업수익)의 ?10% ?이상', l)), None); l = i is not None and next((l for l in x[i:i + 14] if re.match(r'수익 \| [\d,]+', l)), None)
    if not l:   # 한 줄로 붙은 표
        m = next((m for m in (re.search(r'주요고객\(A\) \| ([\d,]+)', z) for z in x) if m), None)
        if not m: print('   찾기', p, [z[:200] for z in x if '10% 이상' in z or '주요고객' in z or '주요 고객' in z][:6]); return None
        l = f'주요고객(A) | {m[1]}'
    c = l.split(' | '); return num(c[1]) * 1e-5, None, ['주요고객(A)', c[1:3], 0]
big(k, '가장 큰 고객 비중', r_kra, '고객 한 곳이 낸 몫이에요. 회사는 누구인지 적지 않았어요. 1월부터 쌓인 매출이에요. 2025년 4분기부터는 광고 회사 ADK 매출이 더해져 몫이 낮아졌어요.')
def r_han(p, x):
    l = next(l for l in x if re.search(r'10% ?이상.*주요 고객[은이]', l)); 
    if re.search(r'주요 고객은 없', l): return 0, None, ['매출 10%를 넘는 고객', ['없음'], 0]
    n = re.search(r'(\d)개', l)[1]; a = re.search(r'매출액은 ?(?:총 ?)?([\d ,]+)백만', l)[1]; return num(a.replace(' ', '')) * .01, None, ['매출 10%를 넘는 고객', [f'{n}곳', a + '백만원'], 1]
big(h, '매출 10% 넘는 고객 비중', r_han, '매출의 10%를 넘게 차지한 고객을 모두 더한 몫이에요. 몇 곳인지는 아래 원문에 있어요. 회사는 이름을 적지 않았어요.')
def r_alt(p, x):
    i = next((i for i, l in enumerate(x) if re.search(r'연결실체 ?수익의 10% ?이상|^\| 주요거래처 A', l)), None)
    if i is None: return None
    j = next((j for j in range(i, i + 14) if re.match(r'수익[^|]* \| [\d,]+', x[j])), None)
    if j: c = x[j].split(' | '); a = [num(z) or 0 for z in c[1:]]; n = a.index(max(a)); return a[n] * 1e-8, None, [f"주요거래처 {'ABCDEFG'[n]}", c[1:7], n]
    L = [l.split(' | ') for l in x[i:i + 9] if l.startswith('주요거래처')]; a = [num(c[1]) or 0 for c in L]; c = L[a.index(max(a))]; return max(a) * 1e-8, None, [c[0], c[1:3], 0]
big(a, '가장 큰 고객 비중', r_alt, '고객 한 곳이 낸 몫이에요. 회사는 이름 대신 A, B로 적었고, 분기마다 다른 곳일 수 있어요. 1월부터 쌓인 매출이에요.')
def r_doo(p, x):
    i = next((i for i, l in enumerate(x) if re.search(r'매출액?의 10% ?이상을 차지하는', l)), None)
    if i is None: return None
    l = next((l for l in x[i:i + 6] if re.match(r'(그룹사 A|수익|고객과의 계약에서 생기는 수익) \| [\d,]+', l)), None)
    if not l: return None
    c = l.split(' | '); return num(c[1]) * .01, None, ['그룹사 A', c[1:3], 0]
big(d, '가장 큰 고객 비중', r_doo, '두산 전체에서 고객 그룹 한 곳이 낸 몫이에요. 회사는 그룹사 A라고만 적었어요. 1월부터 쌓인 매출이에요.')
# ---- 이름: Pro 는 정식 용어, 쉬운 설명은 오른쪽 칸에
NAME = {'105560': dict(ii=('순이자이익', '빌려주고 받은 이자에서 예금에 준 이자를 뺀 돈'), fee=('순수수료이익', '카드, 증권, 펀드 같은 일에서 받은 수수료'), nim=('순이자마진, 은행', '굴린 돈에 견준 이자 이익 (NIM). 1월부터 그때까지의 평균이라 석 달치만은 보고서에 없음'), sga2=('일반관리비', '사람과 사무실에 쓴 돈'), prov=('충당금 전입액', '떼일 것에 대비해 이익에서 미리 뺀 돈'), npl=('고정이하여신비율', '돌려받기 어렵다고 본 대출의 몫. 그룹 전체, 분기 말'), ovd=('연체율, 은행', '한 달 넘게 밀린 대출의 몫. 분기 말'), cet=('보통주자본비율', '위험을 견준 자산에 대한 보통주 자본의 몫 (CET1). 2023년 3분기까지는 다른 방식으로 적어 비웠음')),
  '196170': dict(tech=('ALT-B4 기술료', '권리를 넘기거나 개발 단계를 넘긴 날 한꺼번에 적어서 분기마다 크게 다름'), prodt=('ALT-B4 제품', '파는 약에 들어가는 ALT-B4를 만들어 넘긴 값'), good=('상품', '자회사가 사 와서 파는 약')),
  '259960': dict(pay=('급여와 상여', ''), out=('지급수수료', '남에게 맡긴 개발과 일에 준 돈'), app=('앱수수료와 매출원가', '앱 장터에 준 수수료와 물건 원가'), mkt=('광고선전비', '')),
  '042660': dict(bk=('수주잔고', '받아 두고 아직 짓지 않은 일. 새로 받으면 늘고 지은 만큼 줄며 환율로도 바뀜'), bks=('상선', ''), bkn=('특수선과 해양', '잠수함, 군함과 바다 위 설비. 2026년부터는 공장 짓는 일(E&I)을 합친 이름'), done=('공사 매출', '지은 만큼 매출로 적은 돈'), yrs=('수주잔고, 몇 년 치', '지난 1년과 같은 빠르기로 지을 때 남은 햇수')),
  '000150': {x: (y, '회사끼리 사고판 것을 빼기 전 숫자라, 더해도 전체 영업이익과 조금 다름') for x, y in dict(dbg='전자BG', dbc='두산밥캣', dee='두산에너빌리티', dfc='두산퓨얼셀', det='기타부문').items()}, '009150': {}}
GR = {'이자와 수수료 (그룹)': '이자와 수수료', '손실에 대비한 힘': '건전성과 자본', '부문마다 번 순이익': '부문별 순이익', '매출 갈래': '매출 종류', '어디서 하는 게임인가': '기기별 매출', '어디에 돈을 썼나': '비용', '받아 둔 일감': '수주', '회사마다 번 이익': '부문별 영업이익', '사업마다 판 돈': '사업별 매출', '사업마다 번 이익': '사업별 영업이익', '사업 이익률': '사업별 이익률'}
ORD = {'009150': ['사업별 매출', '사업별 영업이익', '사업별 이익률', '가동률', '연구개발', '큰 고객'], '000150': ['부문별 영업이익', '전자BG', '큰 고객']}
for c_, o in OUT.items():
    for r in o.rows:
        r['g'] = GR.get(r['g'], r['g'])
        if r['k'] in NAME[c_]: r['t'], r['note'] = NAME[c_][r['k']]; r['note'] = r['note'] and r['note'] + '.'
        elif r['note'].endswith('요.'): pass
        if r['k'] == 'det': r['note'] = '전자BG 같은 다섯 부문에 들지 않는 나머지 회사들. ' + r['note']
        for q, L in r['src'].items():   # 긴 줄은 짚은 칸 둘레만
            for l in L:
                if len(l) > 6 and l[6]: l[6] = l[6][:max(l[3] + 3, 4)] if l[3] < 8 else None
                while len(l) > 4 and not l[-1]: l.pop()
                l[1] = l[1][:46]; l[2] = [w[:26] for w in l[2]][:max(l[3] + 3, 4)] if l[3] < 8 else ['…'] + [w[:26] for w in l[2][l[3] - 3:l[3] + 2]]; l[3] = l[3] if l[3] < 8 else 4
    if c_ in ORD: o.rows.sort(key=lambda r: ORD[c_].index(r['g']))
for a_ in [('009150', ['cap', 'sub', 'camm'], 'rev'), ('009150', ['capo', 'subo', 'camo'], 'op'), ('259960', ['mob', 'pc', 'con'], 'rev'), ('259960', ['mob', 'pc', 'con', 'ad'], 'rev'), ('196170', ['tech', 'prodt', 'good'], 'rev'), ('042660', ['done'], 'rev', .02), ('000150', ['dbg', 'dbc', 'dee', 'dfc', 'det'], 'op')]: chk(*a_)
J, F = {}, {}
for c, o in OUT.items():
    J[c] = o.rows; F.update({v[0]: p for p, v in o.d.items()}); print('==', c)
    for r in o.rows: print(f"{r['t'][:18]:20}", ' '.join(f'{q[2:]}:{v:,.2f}' if r['u'] else f'{q[2:]}:{v:,.0f}' for q, v in r['v'].items()))
J['F'] = F
json.dump(J, open(os.path.join(os.path.dirname(__file__), '..', 'src', 'proqx.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
