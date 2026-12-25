#!/usr/bin/env python3
"""산업 화면, 은행: 분기보고서와 사업보고서의 표에서 숫자를 규칙으로 읽는다. 숫자마다 원문 줄을 같이 남긴다.
쓰기: python3 tools/proindbank.py <공시 원문 폴더(filings-kr)> <사업보고서 글 폴더(corpus/kr)> <3분기보고서 폴더(quarter-kr)>  → public/ind/bank.js
기간: a 2026년 1~9월(9월 말), p 2025년 1~9월, b 2025년, c 2024년, d 2023년. 금액은 억 원, 비율은 %.
줄을 못 찾거나 칸 수가 다르면 멈춘다. 두 보고서가 같은 해를 다르게 적으면 나중 보고서를 쓰고 알린다."""
import gzip, json, re, sys
SRC, COR, QKR = sys.argv[1], sys.argv[2], sys.argv[3]   # QKR: 뒤에 받은 3분기보고서(iM금융지주, 케이뱅크, 제주은행)
NAME = {'105560': 'KB금융', '055550': '신한지주', '086790': '하나금융지주', '316140': '우리금융지주', '138930': 'BNK금융지주', '139130': 'iM금융지주', '175330': 'JB금융지주', '323410': '카카오뱅크', '279570': '케이뱅크', '024110': '기업은행', '006220': '제주은행'}
F, T, L, LX, WARN = [], {}, [], {}, []
def load():
    for t in ['105560', '055550', '086790', '316140', '138930', '175330', '323410', '024110']:
        s = gzip.open(f'{SRC}/{t}.txt.gz', 'rt').read(); H = list(re.finditer(r'^=== (\S*?)(분기보고서|사업보고서) \((\d{4})\.(\d\d)\) \| 접수 (\d+) \| \S+rcpNo=(\d+) ===$', s, re.M))
        for i, h in enumerate(H):
            k = t + ('q' if h[2] == '분기보고서' else 'y'); assert k not in T
            F.append([t, f'{h[3]}년 3분기보고서' if h[2] == '분기보고서' else f'{h[3]}년 사업보고서', h[6]]); T[k] = (len(F) - 1, s[h.end():H[i + 1].start() if i + 1 < len(H) else len(s)].split('\n'))
    for t in ['139130', '279570', '006220']:
        r = json.load(gzip.open(f'{COR}/{t}.json.gz'))['reports']['2025']; F.append([t, '2025년 사업보고서', r['r']]); T[t + 'y'] = (len(F) - 1, '\n'.join([*r['biz'].values(), r['mdna']]).split('\n'))
        q = gzip.open(f'{QKR}/{t}.txt.gz', 'rt').read(); h = re.match(r'^=== 분기보고서 \((\d{4})\.09\) \| 접수 \d+ \| \S+rcpNo=(\d+) ===', q); F.append([t, f'{h[1]}년 3분기보고서', h[2]]); T[t + 'q'] = (len(F) - 1, q.split('\n'))
num = lambda s: (lambda z: None if z in ('', '-', '–') else -float(re.sub(r'[^\d.]', '', z)) if re.match(r'^[(△\-−]', z) else float(z.replace(',', '')))(s.strip().replace('%', '').strip())
def isn(s):
    try: num(s); return True
    except ValueError: return False
sq = lambda s: re.sub(r'\s+', '', s)
PER = re.compile(r'20\d\d(\.|년|\. ?\d)|제 ?\d+\(?.{0,4}\)? ?기|FY ?\d{4}|분기')
def find(f, after, row, off=0):
    """after 의 줄을 차례로 지난 뒤 처음 나오는 row 줄"""
    X = T[f][1]; i = 0; past = bool(after) and after[-1][0] == '>'; after = [a.lstrip('>') for a in after]
    for a in after:
        n = next((j for j in range(i, len(X)) if (re.search(a[1:], sq(X[j])) if a[0] == '~' else re.search(a, X[j]))), None)
        if n is None: raise SystemExit(f'자리를 못 찾음 {f} {a}')
        i = n + 1
    j = next((j for j in range(i if past else max(i - 1, 0), len(X)) if re.search(row, sq(X[j]).lstrip('|'))), None)
    if j is None: raise SystemExit(f'줄을 못 찾음 {f} {after} {row}')
    return j
def head(f, j):
    X = T[f][1]
    for k in range(j - 1, max(-1, j - 90), -1):
        if '|' in X[k] and len(PER.findall(X[k])) >= 2: return re.sub(r'\s+', ' ', X[k]).strip(' |')
    return ''
def unit(f, j):
    X = T[f][1]
    for k in range(j - 1, max(-1, j - 90), -1):
        m = re.search(r'단위\s*[:;]\s*([^)]*)\)', X[k])
        if m: return m[1].strip()
    return ''
def line(f, j, text=None, h=None):
    k = (f, j, text, h)
    if k not in LX: LX[k] = len(L); L.append([T[f][0], unit(f, j) if h != '' else '', head(f, j) if h is None else h, re.sub(r'\s*\|\s*', ' | ', text or T[f][1][j]).strip(' |')])
    return LX[k]
def tail(s, n, j=''):
    c = [x.strip() for x in s.split('|')]; assert len(c) >= n and all(isn(x) or x == '' for x in c[-n:]), (j, n, s[:160]); return [num(x) for x in c[-n:]]
MUL = lambda u: 1 / 100 if u.startswith('백만') or '백만원' in u else 10 if '십억' in u else 1 if '억' in u else None
def put(m, k, per, v, l, calc=None):
    if v is None or (k == 'atotR' and v > 50): return   # 기업은행 3분기보고서는 이 칸에 100.00을 잘못 적었다
    o = m.setdefault(k, {}); v = round(v, 4)
    if per in o:
        if abs(o[per][0] - v) > max(.0051, abs(v) * .0006): WARN.append(f'{m["_"]} {k} {per}: {o[per][0]} (나중 보고서) ↔ {v}')
        return
    o[per] = [v, l] + ([calc] if calc else [])
def amt(m, f, k, after, row, cols, stride=1, pos=0, off=0, mul=None, raw=False, sign=1):
    """금액이나 비율 한 줄. cols 는 기간 차례, stride 는 기간마다 칸 수, pos 는 그중 몇 번째. pos 가 dict 면 여러 항목"""
    j = find(f, after, row) + off; v = tail(T[f][1][j], len(cols) * stride, (f, j)); t = None if not off else f'{T[f][1][j - off].strip()} | {T[f][1][j].strip()}'; l = line(f, j, t)
    for i, p in enumerate(cols):
        for kk, q in (pos.items() if isinstance(pos, dict) else [(k, pos)]):
            rate = kk.endswith('R') or raw; mu = 1 if rate else (mul or MUL(unit(f, j)))
            assert mu, (f, j, unit(f, j))
            x = v[i * stride + q]; put(m, kk, p, None if x is None else x * mu * sign, l)
def par(m, f, k, after, row, cols, inside):
    j = find(f, after, row); c = [x.strip() for x in T[f][1][j].split('|')][-len(cols):]; l = line(f, j)
    for p, x in zip(cols, c): z = re.match(r'^([\d.,]+) ?\(([\d.,]+)\)$', x); assert z, (f, j, x); put(m, k, p, num(z[2 if inside else 1]), l)
def prose(m, f, k, p, rx):
    """글로만 적힌 숫자: 정규식의 첫 묶음"""
    for j, s in enumerate(T[f][1]):
        z = re.search(rx, s)
        if z:
            a, b = s.rfind('다.', 0, z.start()), s.find('다.', z.end()); put(m, k, p, num(z[1]), line(f, j, s[a + 2 if a >= 0 else 0:b + 2 if b >= 0 else None].strip(), '')); return
    raise SystemExit(f'글을 못 찾음 {f} {rx}')
Q3, Q4, Y3 = ['a', 'b', 'c'], ['a', 'p', 'b', 'c'], ['b', 'c', 'd']
# 자금조달·운용 표: [앞 줄들, 기간마다 칸 수, 평균잔액 칸, 이자율 칸]
AVG = {'kb': ('105560', [r'조달ㆍ운용 ?현황|조달ㆍ운용실적|KB국민은행', r'은행계정'], 3, 0, 2), 'sh': ('055550', [r'1\) 은행업 부문', r'자금조달ㆍ운용현황'], 4, 0, 3), 'jj': ('055550', [r'^\(1\) 영업개황.{0,6}제주은행', r'자금조달ㆍ운용현황'], 4, 0, 3),
 'hn': ('086790', [r'^원화자금 \| 예수금 및 부금'], 3, 0, 1), 'wr': ('316140', [r'^원화자금 \| 예 수 금'], 3, 0, 1), 'bs': ('138930', [r'^가\. 부산은행', r'자금 조달 내용', r'은행계정'], 3, 0, 1), 'kn': ('138930', [r'^나\. 경남은행', r'자금 조달 내용', r'은행계정'], 3, 0, 1),
 'jb': ('175330', [r'^원화자금 \| 예 수 금 \|'], 3, 0, 1), 'kk': ('323410', [r'^조달 \| 원화자금 \| 예 수 금'], 4, 0, 3), 'ib': ('024110', [r'^원화자금 \| 예수금 및 부금'], 3, 0, 1), 'ky': ('279570', [r'^조달 \| 원화자금 \| 예 수 금'], 4, 0, 3), 'im': ('139130', [r'^원화자금 \| 원화예수금'], 3, 0, 1)}
def avg(m, k):
    t, af, st, b, r = AVG[k]; two = k in ('kk',) ; G = lambda n: {n: b, n + 'R': r}
    for f, cols in ([(t + 'q', Q3)] if k == 'im' else [(t + 'q', Q3), (t + 'y', Y3)] if t + 'q' in T else [(t + 'y', Y3)]):
        D = [*af]; U = [*af, r'>~^(합계|조달합계|조달계)\|']; A = lambda n, row, a=D: amt(m, f, n, a, row, cols, st, G(n))
        A('dep', r'(^|\|)(예수금|예수금및부금|예수금주1\)|원화예수금)\|'); A('won', r'^소계\|'); A('fx', r'^소계\|', [*D, r'>^소 ?계 ?\|']); A('eq', r'\|?자본총계\|'); A('tot', r'^(합계|조달합계|조달계)\|')
        if k == 'ib': A('bond', r'^발행채권\|')
        A('loan', r'^(원화자금\|)?(원화)?대출금(주3\))?\|', U); A('sec', r'^(원화)?유가증권\|', U); V = [*D, U[-1][1:], r'~^\|?(운용\|)?(원화자금\|)?(원화)?대출금(주3\))?\|']; A('awon', r'^소계\|', V); A('afx', r'^소계\|', [*V, r'>^소 ?계 ?\|']); A('atot', r'^(합계|운용합계|운용계|운용 ?계)\|', V)
        if k not in ('hn', 'wr', 'im') and not (k == 'ib' and f.endswith('q')):
            if k == 'ib':
                amt(m, f, 'hh', [r'^운 용 \| 원화자금'], r'^\(가계대출금\)', ['b', 'c'], 3, {'hh': 0, 'hhR': 2}); amt(m, f, 'co', [r'^운 용 \| 원화자금'], r'^\(기업대출금\)', ['b', 'c'], 3, {'co': 0, 'coR': 2})
            elif k == 'bs' and f.endswith('y'): pass   # 사업보고서가 가계·기업 잔액을 잘못 적은 칸이 있어 3분기보고서만 쓴다
            else: A('hh', r'^\(가계대출금\)', U); A('co', r'^\(기업대출금\)', U)
def gwangju(m):
    """광주은행: 여러 줄이 한 칸에 붙어 있다. 이자율은 소수 둘째 자리, 잔액은 쉼표로 가르고 소계와 맞는지 본다"""
    for f, cols in (('175330q', Q3), ('175330y', Y3)):
        base = [r'광주은행 \(제|□ ?\(주\)광주은행|^□.*광주은행', r'자금조달실적']
        j = find(f, [r'원화자금 \| 예 수 금양도성'], r'^원화자금\|예수금양도성'); c = [x.strip() for x in T[f][1][j].split('|')][2:]; l = line(f, j)
        for i, p in enumerate(cols):
            a, r = c[i * 3], re.findall(r'\d+\.\d\d', c[i * 3 + 1]); put(m, 'dep', p, num(re.match(r'\d{1,3}(?:,\d{3})+?(?=\d)', a)[0]), l); put(m, 'depR', p, float(r[0]), l)
        for n, off, row in (('won', 0, r'^소계\|'), ('fx', 1, r'^소계\|')): amt(m, f, n, [r'원화자금 \| 예 수 금양도성'] + [r'>^소 계 \|'] * off, row, cols, 3, {n: 0, n + 'R': 1})
        amt(m, f, 'tot', [r'원화자금 \| 예 수 금양도성'], r'^합계\|', cols, 3, {'tot': 0, 'totR': 1})
        U = [r'원화자금 \| 예 치 금유']; j = find(f, U, r'^원화자금\|예치금유'); c = [x.strip() for x in T[f][1][j].split('|')][2:]; l = line(f, j)
        for n, off, row in (('awon', 0, r'^소계\|'), ('afx', 1, r'^소계\|')): amt(m, f, n, U + [r'>^소 계 \|'] * off, row, cols, 3, {n: 0, n + 'R': 1})
        amt(m, f, 'atot', U, r'^합계\|', cols, 3, {'atot': 0, 'atotR': 1})
        for i, p in enumerate(cols):
            a, r = c[i * 3], re.findall(r'\d+\.\d\d', c[i * 3 + 1]); s = re.findall(r'\d+\.\d\d', c[i * 3 + 2]); x = re.search(r'(\d*?),(\d{3})(\d{3}),(\d{3})', a); y = int(x[3] + x[4]); tot = m['atot'][p][0]
            sec = [int(x[1][q:] + x[2]) for q in range(len(x[1])) if x[1][q] != '0']; n = next(q for q, z in enumerate(s) if abs(y / tot * 100 - float(z)) < .006); sp, lp = float(s[n - 1]), float(s[n]); sv = [v for v in sec if abs(v / tot * 100 - sp) < .006]
            assert abs(y / tot * 100 - lp) < .006 and len(sv) == 1, (p, a, y, tot, lp, sec, sp); put(m, 'loan', p, y, l); put(m, 'loanR', p, float(r[2]), l); put(m, 'sec', p, sv[0], l); put(m, 'secR', p, float(r[1]), l)
B = []
def bank(k, n, ty, t, note): m = {'_': n}; B.append({'k': k, 'n': n, 'ty': ty, 't': t, 'note': note, 'm': m}); return m
YQ = lambda t: [(t + 'q', Q3), (t + 'y', Y3)]
def banks():
    m = bank('kb', '국민은행', 'si', '105560', '이자율·건전성은 은행 별도, 대출금 용도는 은행 연결'); avg(m, 'kb')
    for f, cols in (('105560q', Q4), ('105560y', Y3)):
        for x, r in (('nim', r'^명목순이자마진'), ('sprd', r'^원화예대금리차')): amt(m, f, x, [r'※ 주요 수익성 지표'], r, cols, raw=True)
    for f, cols in YQ('105560'):
        S = [r'^\[KB국민은행\]', r'자산건전성 현황']; amt(m, f, 'tl', S, r'^총여신\|합계', cols)
        for i, x in enumerate(['npl', 'nplC', 'nplH']): amt(m, f, x, S, [r'^고정이하여신고정이하여신비율\|합계', r'^\|?기업\|', r'^\|?가계\|'][i], cols, off=1, raw=True) if i == 0 else amt(m, f, x, [*S, r'^고정이하여신 고정이하여신비율 \| 합계'], [0, r'^\|?기업\|', r'^\|?가계\|'][i], cols, off=1, raw=True)
        for x, r in (('cov', r'^대손충당금적립률'), ('dq', r'^연체율\|총대출'), ('dqC', r'^기업대출기준'), ('dqH', r'^가계대출기준')): amt(m, f, x, S, r, cols, raw=True)
        C = [r'^1\) 고정이하여신비율', r'BIS기준 자기자본비율']; amt(m, f, 'rwa', C, r'^위험가중자산\(B', cols); amt(m, f, 'cet', C, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', C, r'^총자본비율', cols, raw=True); amt(m, f, 'lcr', C, r'^유동성커버리지비율', cols, raw=True)
        O = [r'용도별 대출금 ?(현황)?$']; amt(m, f, 'eC', O, r'^기업자금대출', cols, 2, 0); amt(m, f, 'eH', O, r'^가계자금대출', cols, 2, 0); amt(m, f, 'eP', O, r'^공공및기타', cols, 2, 0); amt(m, f, 'eT', O, r'^합계', cols, 2, 0)
    for k, n, t, r in (('sh', '신한은행', 'si', '신한은행'), ('jj', '제주은행', 'ji', '제주은행')):
        m = bank(k, n, t, '055550' if k == 'sh' else '006220', '이자율·건전성은 은행 별도'); avg(m, k)
        for f, cols in YQ('055550'):
            amt(m, f, 'npl', [r'지주회사 및 자회사 등'], rf'^{r}\|', cols, 3, 0, raw=True) if k == 'jj' else amt(m, f, 'npl', [r'지주회사 및 자회사 등'], rf'^자회사\|{r}\|', cols, 3, 0, raw=True)
            amt(m, f, 'cov', [r'지주회사 및 자회사 등'], rf'^(자회사\|)?{r}\|', cols, 3, 2, raw=True); amt(m, f, 'bis', [r'자회사 자본적정성 현황'], rf'^{r}\|', cols, raw=True); amt(m, f, 'lcr', [r'^\(2\) 유동성커버리지비율'], rf'^{r}\|', cols, 3, 2, raw=True)
        if k == 'sh':
            prose(m, '055550q', 'dq', 'a', r'2026년 9월말 연체율은 ([\d.]+)%, 고정이하'); prose(m, '055550y', 'dq', 'b', r'2025년 12월 말 은행 연체율은 ([\d.]+)%'); prose(m, '055550y', 'nim', 'b', r'은행 NIM\(마진\).{0,80}?하락한 ([\d.]+)%를')
        else:
            for x, r in (('nim', r'\|NIM\(기중\)'), ('dq', r'^연체율\|')): amt(m, '006220y', x, [r'주요 경영지표'], r, ['b', 'c', 'd', '_'], raw=True)
            m['nim'].pop('_'); m['dq'].pop('_'); [amt(m, f, 'rwa', [r'^가\. BIS 비율'], r'^위험가중자산', cols) for f, cols in YQ('006220')]; amt(m, '006220q', 'dq', [r'관련 지표의 변동현황'], r'^연체율\|', Q3, raw=True); amt(m, '006220q', 'cet', [r'관련 지표의 변동현황'], r'^보통주자본비율\|', Q3, raw=True)
    m = bank('hn', '하나은행', 'si', '086790', '이자율·건전성은 은행 별도'); avg(m, 'hn')
    for f, cols in YQ('086790'): S = [r'^\(2\) 지주회사 및 주요 자회사']; amt(m, f, 'npl', S, r'^하나은행\|', cols, 3, 0, raw=True); amt(m, f, 'cov', S, r'^하나은행\|', cols, 3, 2, raw=True); amt(m, f, 'bis', [r'주요 자회사 등'], r'^하나은행\|BIS', cols, raw=True); amt(m, f, 'lcr', [r'고유동성자산 \| 순현금유출'], r'^하나은행\|', cols, 3, 2, raw=True)
    j = find('086790y', [r'^구분 \| 2025년 \| 2024년 \| 증감'], r'^보통주자본비율\(하나은행\)'); c = [x.strip() for x in T['086790y'][1][j].split('|')]
    for p, i in (('b', 1), ('c', 2), ('d', 5)): put(m, 'cet', p, num(c[i]), line('086790y', j))
    m = bank('wr', '우리은행', 'si', '316140', '이자율·건전성은 은행 별도'); avg(m, 'wr')
    for f, cols in YQ('316140'):
        S = [r'건전성 지표|건전성에 관한|^라\. 건전성', r'^【 ?우리은행 ?】', r'^총 여 신 \|']; amt(m, f, 'tl', S, r'^총여신\|', cols); amt(m, f, 'tlC', S, r'^기업\|', cols); amt(m, f, 'tlH', S, r'^가계\|', cols); amt(m, f, 'npl', S, r'고정이하여신비율', cols, raw=True); amt(m, f, 'nplC', [*S, r'고정이하여신비율'], r'^\|?기업\|', cols, off=1, raw=True); amt(m, f, 'nplH', [*S, r'고정이하여신비율'], r'^\|?가계\|', cols, off=1, raw=True); amt(m, f, 'cov', S, r'^대손충당금적립률', cols, raw=True)
        C = [r'자본적정성 현황', r'^【 ?우리은행 ?】']; amt(m, f, 'rwa', C, r'^위험가중자산', cols); amt(m, f, 'bis', C, r'^BIS자기자본비율\(A/B', cols, raw=True)
    j = find('316140y', [r'^구 분 \| 2025년\(제192기\)', r'^지표 \| 증감'], r'^연체율\|'); v = tail(T['316140y'][1][j], 5)
    for p, i in (('b', 0), ('c', 2), ('d', 4)): put(m, 'dq', p, v[i], line('316140y', j))
    m = bank('im', 'iM뱅크', 'si', '139130', '이자율·건전성은 은행 별도, 이자율은 2026년 3분기보고서에서'); avg(m, 'im'); f = '139130y'; S = [r'자산 건전성 현황']
    amt(m, f, 'nim', [r'주요경영지표 \| ROA'], r'^순이자마진\(은행\)', ['b', 'c', '_', 'd'], raw=True); m['nim'].pop('_')
    for f, cols in YQ('139130'):
        amt(m, f, 'tl', S, r'^합계\|', cols); amt(m, f, 'tlC', S, r'^총여신\|기업', cols); amt(m, f, 'tlH', S, r'^가계\|', cols); amt(m, f, 'npl', [*S, r'^고정이하여신고정이하여신비율', r'^신용카드'], r'^합계\|', cols, off=1, raw=True); amt(m, f, 'nplC', S, r'^고정이하여신고정이하여신비율\|기업', cols, off=1, raw=True); amt(m, f, 'nplH', [*S, r'^고정이하여신고정이하여신비율'], r'^\|?가계\|', cols, off=1, raw=True)
        for x, r in (('cov', r'^대손충당금적립률'), ('dq', r'^연체율\|총대출'), ('dqC', r'^기업대출기준'), ('dqH', r'^가계대출기준')): amt(m, f, x, S, r, cols, raw=True)
        C = [r'주요 자회사 지표', r'BIS기준']; amt(m, f, 'rwa', C, r'^위험가중자산', cols); amt(m, f, 'cet', C, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', C, r'^자기자본비율', cols, raw=True); amt(m, f, 'lcr', C, r'^유동성커버리지비율', cols, raw=True)
    O = [r'^다\) 자금용도별 대출현황']; f = '139130q'; amt(m, f, 'eC', O, r'^소계\|', Q3); amt(m, f, 'eH', [*O, r'^가계자금대출'], r'^소계\|', Q3); amt(m, f, 'eP', [*O, r'^공공 및 기타'], r'^소계\|', Q3); amt(m, f, 'eT', O, r'^합계\|', Q3)
    m = bank('bs', '부산은행', 'ji', '138930', '이자율·건전성은 은행 별도'); avg(m, 'bs'); A0 = [r'^2\. 주요 자회사 재무지표|주요 자회사 재무지표', r'가\. 부산은행']
    for f, cols in (('138930q', Q4), ('138930y', Y3)):
        for x, r in (('nim', r'^명목순이자마진'), ('sprd', r'^원화예대금리차')): amt(m, f, x, [r'^※ 수익성 지표'], r, cols, raw=True)
    for f, cols in YQ('138930'):
        amt(m, f, 'rwa', A0, r'^위험가중자산', cols); amt(m, f, 'cet', A0, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', A0, r'^자기자본비율\(A', cols, raw=True); amt(m, f, 'lcr', A0, r'^유동성커버리지비율', cols, raw=True); amt(m, f, 'cov', A0, r'^대손충당금적립률', cols, raw=True); amt(m, f, 'nplA', A0, r'^고정이하여신\(B', cols); amt(m, f, 'tl', A0, r'^총여신\|', cols)
        O = [r'^가\. 부산은행', r'자금용도별 대출 현황']; Z = ['w', 's', 'H', 'pw', 'ps']
        R = [r'^기업자금대출\|운전', r'^시설자금대출', r'^가계자금대출', r'^공공및기타자금대출\|운전', r'^시설자금대출', r'^주택자금대출', r'^은행간대여금', r'^합계']
        W = [find(f, O, R[0])]; X = T[f][1]
        for r in R[1:]: W.append(next(q for q in range(W[-1] + 1, W[-1] + 9) if re.search(r, sq(X[q]))))
        V = [tail(X[q], 3) for q in W]
        for i, p in enumerate(cols):
            g = [v[i] or 0 for v in V]; assert abs(sum(g[:7]) - g[7]) < 3, (f, p, g)
            put(m, 'eC', p, (g[0] + g[1]) / 100, line(f, W[0]), '운전자금 + 시설자금'); put(m, 'eH', p, (g[2] + g[5]) / 100, line(f, W[2]), '가계자금 + 주택자금'); put(m, 'eP', p, (g[3] + g[4] + g[6]) / 100, line(f, W[3]), '공공·기타 + 은행간 대여금'); put(m, 'eT', p, g[7] / 100, line(f, W[7]))
    for p in 'abcd': put(m, 'npl', p, round(m['nplA'][p][0] / m['tl'][p][0] * 100, 2), m['nplA'][p][1], '고정이하여신 ÷ 총여신')
    j = find('138930y', [r'^구분 \| 부산은행 \| 경남은행'], r'^연체비율'); v = tail(T['138930y'][1][j], 4); put(m, 'dq', 'b', v[0], line('138930y', j)); put(m, 'dq', 'c', v[1], line('138930y', j))
    m = bank('kn', '경남은행', 'ji', '138930', '이자율·건전성은 은행 별도'); avg(m, 'kn'); A0 = [r'주요 자회사 재무지표', r'^나\. 경남은행']
    for f, cols in YQ('138930'):
        amt(m, f, 'rwa', A0, r'^위험가중자산', cols); amt(m, f, 'cet', A0, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', A0, r'^자기자본비율\(A', cols, raw=True); amt(m, f, 'lcr', A0, r'^통합유동성커버리지비율|^유동성커버리지비율', cols, raw=True); S = [*A0, r'~^고정이하여신\(B']
        amt(m, f, 'tl', S, r'^총여신\|', cols); N = [*S, r'^고정이하여신고정이하여신비율']; amt(m, f, 'nplA', A0, r'^고정이하여신\(B', cols); amt(m, f, 'cov', A0, r'^대손충당금적립률', cols, raw=True)
        if f.endswith('y'):   # 사업보고서에는 건전성 표가 없다: 금액으로 셈한다
            put(m, 'npl', 'd', round(m['nplA']['d'][0] / m['tl']['d'][0] * 100, 2), m['nplA']['d'][1], '고정이하여신 ÷ 총여신'); v = None
        if f.endswith('q'): amt(m, f, 'npl', S, r'^고정이하여신고정이하여신비율', cols, off=1, raw=True); amt(m, f, 'nplC', N, r'^\|?기업\|', cols, off=1, raw=True); amt(m, f, 'nplH', N, r'^\|?가계\|', cols, off=1, raw=True)
        if f.endswith('q'): amt(m, f, 'cov', S, r'^대손충당금적립률', cols, raw=True); amt(m, f, 'dq', S, r'^연체율주?3?\)?\|', cols, raw=True); amt(m, f, 'dqC', S, r'^기업대출기준', cols, raw=True); amt(m, f, 'dqH', S, r'^가계대출기준', cols, raw=True)
        O = [r'^나\. 경남은행', r'자금용도별 대출 현황']; amt(m, f, 'eC', O, r'^소계', cols); amt(m, f, 'eH', O, r'^가계자금대출', cols); amt(m, f, 'eP', [*O, r'^공공 및 기타'], r'^소계', cols); amt(m, f, 'eT', O, r'^합계', cols)
    m = bank('kj', '광주은행', 'ji', '175330', '이자율·건전성은 은행 별도'); gwangju(m)
    n = bank('jb', '전북은행', 'ji', '175330', '이자율·건전성은 은행 별도'); avg(n, 'jb')
    for f, cols in YQ('175330'):
        for z, A0, nr in ((n, [r'주요 종속회사 지표'], r'^유동성커버리지비율'), (m, [r'주요 종속회사 지표', r'^NIM \('], r'^유동성커버리지')):
            amt(z, f, 'rwa', A0, r'^위험가중자산', cols, mul=1); amt(z, f, 'cet', A0, r'^보통주자본비율', cols, raw=True); amt(z, f, 'bis', A0, r'자기자본비율\(A/B', cols, raw=True); amt(z, f, 'lcr', A0, nr, cols, raw=True); S = [*A0, r'건전성( 비율)?$']
            amt(z, f, 'tl', S, r'^총여신\|합계', cols); par(z, f, 'npl', S, r'^고정이하여신\(비율\)\|합계', cols, 1); par(z, f, 'nplC', [*S, r'^고정이하여신 ?\(비율\)'], r'^\|?기업\|', cols, 1); par(z, f, 'nplH', [*S, r'^고정이하여신 ?\(비율\)'], r'^\|?가계\|', cols, 1); amt(z, f, 'cov', S, r'^대손충당금적립률', cols, raw=True)
            par(z, f, 'dq', S, r'^연체율\(계절조정후\)\|', cols, 0); par(z, f, 'dqC', S, r'^기업대출기준', cols, 0); par(z, f, 'dqH', S, r'^가계대출기준', cols, 0)
        amt(n, f, 'nim', [r'주요 종속회사 지표'], r'^NIM', cols, raw=True)
        O = [r'자금용도별 대출현황']; amt(n, f, 'eC', O, r'^계\|', cols); par(n, f, 'eH', O, r'^가계자금대출', cols, 0) if '(' in T[f][1][find(f, O, r'^가계자금대출')].split('|')[1] else amt(n, f, 'eH', O, r'^가계자금대출', cols); amt(n, f, 'eP', [*O, r'^공공 및'], r'^계\|', cols); amt(n, f, 'eT', O, r'^합계', cols)
        O = [*O, r'자금용도별 대출현황']; X = T[f][1]
        for x, r in (('eC', r'^\(?기업자금대출'), ('eH', r'^\(?가계자금대출'), ('eP', r'^\(?공공')):
            j = find(f, O, r); c = [y.strip() for y in X[j].split('|')][-6:]; j2 = find(f, O, r'^합계\|'); tot = tail(X[j2], 6)
            for i, p in enumerate(cols): v = num(re.match(r'\d{1,3}(,\d{3})*', c[i * 2])[0]); assert abs(v / tot[i * 2] * 100 - float(re.match(r'\d+\.\d\d', c[i * 2 + 1])[0])) < .011, (f, c); put(m, x, p, v, line(f, j)); put(m, 'eT', p, tot[i * 2], line(f, j2))
    m = bank('kk', '카카오뱅크', 'in', '323410', '은행 별도(자회사 연결 없음)'); avg(m, 'kk')
    for f, cols in (('323410q', Q4), ('323410y', Y3)):
        for x, r in (('nim', r'^명목순이자마진'), ('sprd', r'^원화예대금리차')): amt(m, f, x, [r'^\(2\) 수익성 지표'], r, cols, raw=True)
    for f, cols in YQ('323410'):
        S = [r'자산건전성 현황']; N = [*S, r'^고정이하여신고정이하여신비율']; amt(m, f, 'tl', S, r'^총여신\|합계', cols); amt(m, f, 'npl', S, r'^고정이하여신고정이하여신비율', cols, off=1, raw=True); amt(m, f, 'nplC', N, r'^\|?기업\|', cols, off=1, raw=True); amt(m, f, 'nplH', N, r'^\|?가계\|', cols, off=1, raw=True)
        for x, r in (('cov', r'^대손충당금적립률'), ('dq', r'^연체율\|총대출'), ('dqC', r'^기업대출기준'), ('dqH', r'^가계대출기준')): amt(m, f, x, S, r, cols, raw=True)
        for x, r in (('cet', r'^보통주자본비율\(Aa1'), ('bis', r'^총자본비율'), ('lcr', r'^유동성커버리지비율')): amt(m, f, x, [r'^## 5\. 재무건전성'], r, cols, raw=True)
        amt(m, f, 'rwa', [r'^## 5\. 재무건전성'], r'^위험가중자산\(B', cols); O = [r'용도별 대출금 ?(현황)?$']
        for x, r in (('eC', r'^기업자금대출'), ('eH', r'^가계자금대출'), ('eP', r'^공공'), ('eT', r'^합계')): amt(m, f, x, O, r, cols, 2, 0)
    m = bank('ky', '케이뱅크', 'in', '279570', '은행 별도(자회사 연결 없음)'); avg(m, 'ky')
    for f, cols in (('279570q', Q4), ('279570y', Y3)):
        for x, r in (('nim', r'^명목순이자마진'), ('sprd', r'^원화예대금리차')): amt(m, f, x, [r'^\(2\) 수익성지표'], r, cols, raw=True)
    for f, cols in YQ('279570'):
        S = [r'자산건전성 현황']; N = [*S, r'^고정이하여신고정이하여신비율']; amt(m, f, 'tl', S, r'^총여신주2\)\|합계', cols); amt(m, f, 'tlC', S, r'^기업\|', cols); amt(m, f, 'tlH', S, r'^가계\|', cols); amt(m, f, 'npl', S, r'^고정이하여신고정이하여신비율', cols, off=1, raw=True); amt(m, f, 'nplC', N, r'^\|?기업\|', cols, off=1, raw=True); amt(m, f, 'nplH', N, r'^\|?가계\|', cols, off=1, raw=True)
        D = [*S, r'^연체율']
        for x, a, r in (('cov', S, r'^대손충당금적립률'), ('dq', S, r'^연체율주3\)\|합계'), ('dqC', D, r'^\|?기업\|'), ('dqH', D, r'^\|?가계\|'), ('cet', [r'자본적정성\(BIS비율\)'], r'^보통주자본비율\(Aa1'), ('bis', [r'자본적정성\(BIS비율\)'], r'^총자본비율'), ('lcr', [r'^\(2\) 유동성 비율'], r'^유동성커버리지비율')): amt(m, f, x, a, r, cols, raw=True)
        amt(m, f, 'rwa', [r'자본적정성\(BIS비율\)'], r'^위험가중자산\(B', cols)
    m = bank('ib', '기업은행', 'sp', '024110', '이자율·건전성은 은행 별도, 자본비율은 연결'); avg(m, 'ib')
    for f, cols in YQ('024110'):
        S = [r'^## 5\. 재무건전성']; amt(m, f, 'rwa', S, r'^위험가중자산', cols); amt(m, f, 'cet', S, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', S, r'^BIS자기자본비율', cols, raw=True); amt(m, f, 'lcr', S, r'^유동성커버리지비율', cols, raw=True); par(m, f, 'cov', S, r'^대손충당금적립률', cols, 0); amt(m, f, 'nplA', S, r'^고정이하여신\(B', cols)
        W = [find(f, [r'자금용도별 대출현황'], r'^기업자금대출\|운전')]; X = T[f][1]
        for r in (r'시설자금대출\|', r'^가계자금대출', r'주택자금대출\|', r'^공공', r'시설자금대출\|', r'^합계'): W.append(next(q for q in range(W[-1] + 1, W[-1] + 9) if re.search(r, sq(X[q]))))
        V = [tail(X[q], 3) for q in W]
        for i, p in enumerate(cols): g = [v[i] or 0 for v in V]; assert abs(sum(g[:6]) - g[6]) < 3, (f, p, g); put(m, 'eC', p, g[0] + g[1], line(f, W[0]), '운전자금 + 시설자금'); put(m, 'eH', p, g[2] + g[3], line(f, W[2]), '주택자금 + 주택자금 외'); put(m, 'eP', p, g[4] + g[5], line(f, W[4]), '운전자금 + 시설자금'); put(m, 'eT', p, g[6], line(f, W[6]))
    prose(m, '024110q', 'npl', 'a', r'고정이하여신비율은 ([\d.]+)%로'); assert abs(m['npl']['a'][0] - 1.31) < .001
    f = '024110y'
    for x, r in (('nim', r'\|?순이자마진\(NIM\)'), ('npl', r'\|고정이하여신비율'), ('dq', r'^연체율\|')):
        j = find(f, [r'은행 주요경영지표'], r); v = tail(T[f][1][j], 4)
        for p, i in (('b', 0), ('c', 2), ('d', 3)): put(m, x, p, v[i], line(f, j))
# 그룹 손익: 연결 포괄손익계산서의 누계 칸. [줄 이름, 앞 줄들]
G = {}
def grp():
    IS = {'105560': (Q4, [r'^마\. 그룹 영업실적|그룹 영업실적'], {'nii': r'^순이자손익', 'fee': r'^순수수료손익', 'sga': r'^일반관리비', 'prov': r'^신용손실충당금전입액', 'op': r'^영업이익'}, 1),
     '055550': (['x', 'a', 'y', 'p'], [r'^\(1\)순이자손익 \|'], {'nii': r'^\(1\)순이자손익', 'fee': r'^\(2\)순수수료손익', 'sga': r'일반관리비', 'prov': r'신용손실충당금전입액', }, 1),
     '086790': (['x', 'a', 'y', 'p'], [r'^순이자이익 \| 2,674,944'], {'nii': r'^순이자이익', 'fee': r'^순수수료이익', 'sga': r'^일반관리비', 'prov': r'^신용손실충당금전입액', 'op': r'^영업이익'}, 1),
     '316140': (['x', 'a', 'y', 'p'], [r'^순이자이익 \| 2,376,284'], {'nii': r'^순이자이익', 'fee': r'^순수수료이익', 'sga': r'^일반관리비', 'prov': r'^신용손실에대한손상차손'}, 1),
     '138930': (Q4, [r'^Ⅰ\. 순이자손익'], {'nii': r'^Ⅰ\.순이자손익', 'fee': r'^Ⅱ\.순수수료손익', 'sga': r'^Ⅶ\.일반관리비', 'op': r'^Ⅸ\.영업이익'}, 0),
     '175330': (['x', 'a', 'y', 'p'], [r'^Ⅰ\.영업이익\(손실\) \| 290,950'], {'op': r'^Ⅰ\.영업이익', 'nii': r'^Ⅱ\.순이자손익', 'fee': r'^Ⅲ\.순수수료손익', 'prov': r'^Ⅶ\.신용손실', 'sga': r'^Ⅷ\.판매비와관리비'}, 1),
     '323410': (['x', 'a', 'y', 'p'], [r'^1\. 이자수익 \| 739,586'], {'op': r'^IV\.영업이익', 'prov': r'금융자산신용손실충당금전입액', 'sga': r'판매비와관리비'}, 1),
     '139130': (['x', 'a', 'y', 'p'], [r'^순이자이익 \| 452,668'], {'nii': r'^순이자이익', 'fee': r'^순수수료이익', 'prov': r'^신용손실충당금전입액', 'sga': r'^일반관리비', 'op': r'^영업이익', 'nic': r'^지배주주지분순이익'}, 1),
     '279570': (Q4, [r'^Ⅰ\. 순이자손익 \| 383,148'], {'nii': r'^Ⅰ\.순이자손익', 'fee': r'^Ⅱ\.순수수료손익', 'prov': r'^Ⅳ\.신용손실', 'sga': r'^Ⅴ\.일반관리비', 'op': r'^Ⅶ\.영업이익', 'nic': r'^XI\.당기순이익'}, 1),
     '024110': (['x', 'a', 'y', 'p'], [r'^순이자손익 \| 2,089,017'], {'nii': r'^순이자손익', 'fee': r'^순수수료손익', 'prov': r'^금융자산손상차손', 'sga': r'^일반관리비', 'op': r'^영업이익'}, 1)}
    for t, (cols, af, R, _) in IS.items():
        m = G[t] = {'_': NAME[t]}; f = t + 'q'
        for k, r in R.items():
            j = find(f, af, r); X = T[f][1]; v = tail(X[j], 4, (t, k)); u = 1e-8 if t == '138930' else .01; l = line(f, j)
            for p, x in zip(cols, v):
                if p in 'apbc': put(m, k, p, (abs(x) if k in ('sga', 'prov') else x) * u, l)
        if t == '323410':
            for k, r1, r2 in (('nii', r'^1\.이자수익', r'^1\.이자비용'), ('fee', r'^2\.수수료수익', r'^2\.수수료비용')):
                a, b = find(f, af, r1), find(f, af, r2); va, vb = tail(X[a], 4), tail(X[b], 4)
                for i, p in ((1, 'a'), (3, 'p')): put(m, k, p, (va[i] - vb[i]) * .01, line(f, a), '수익 − 비용')
        if t == '138930':
            j = find(f, [r'^신용손실충당금 전입액|신용손실충당금 전입액 \| 595'], r'^신용손실충당금전입액'); v = tail(X[j], 2)
            for p, x in zip('ap', v): put(m, 'prov', p, x * 1e-8, line(f, j))
    N = ['x', 'a', 'y', 'p']
    for t, k, af, r, cols, mu in (('055550', 'op', [r'^Ⅰ\.영업이익 \| 6,540,605'], r'^Ⅰ\.영업이익', Q4, .01), ('055550', 'nic', [r'^Ⅸ\.당기순이익의 귀속'], r'^\(1\)지배기업소유주지분', Q4, .01), ('316140', 'op', [r'^I\. 영업이익 \| 3,542,764'], r'^I\.영업이익', Q4, .01), ('316140', 'nic', [r'^V\. 당기순이익 \| 2,745,876'], r'^1\.지배기업지분이익', Q4, .01), ('086790', 'nic', [r'^연결당기순이익 \| 3,697,693 \| 3,459,007'], r'^지배주주지분당기순이익', Q4, .01), ('138930', 'nic', [r'^XIII\. 분기순이익'], r'^1\.지배기업지분순이익', Q4, 1e-8), ('175330', 'nic', [r'^XⅢ\.당기순이익\(손실\) \| 216,926'], r'^\(1\)지배기업의소유주에게귀속되는당기순이익', N, .01), ('323410', 'nic', [r'^IX\. 분기순이익'], r'^IX\.분기순이익', N, .01), ('024110', 'nic', [r'^지배기업주주지분 분기순이익 \| 767,814'], r'^지배기업주주지분분기순이익', N, .01)): amt(G[t], t + 'q', k, af, r, cols, mul=mu); [G[t][k].pop(z, None) for z in 'xy']
    X = T['105560q'][1]; j = [i for i, s in enumerate(X) if re.match(r'분기순이익 \| 금액', s)]
    for p, i in zip('ap', j): put(G['105560'], 'nic', p, tail(X[i], 8)[-1] * .01, line('105560q', i))
    # 대출채권(장부금액)과 자본비율
    for t, r, af in (('105560', r'^상각후원가측정대출채권', [r'그룹 영업규모']), ('055550', r'^Ⅵ\.상각후원가측정대출채권', []), ('086790', r'^상각후원가측정대출채권\|428', []), ('138930', r'^V\.대출채권및수취채권', []), ('175330', r'^7\.상각후원가측정대출채권', []), ('323410', r'^Ⅶ\.상각후원가측정대출채권', []), ('024110', r'^V\.상각후원가대출채권', [])): amt(G[t], t + 'q', 'ln', af, r, Q3, mul=1e-8 if t == '138930' else .01)
    amt(G['316140'], '316140q', 'ln', [r'^대출채권 \| 대출채권 \|'], r'^대출채권\|대출채권', Q3, mul=.01)
    C = lambda t, k, af, r, **o: [amt(G[t], f, k, af, r, cols, raw=k in ('cet', 'bis', 'npl', 'cov'), **o) for f, cols in YQ(t)]
    C('105560', 'cet', [r'^\[KB금융지주\]|BIS기준 자기자본비율'], r'^보통주자본비율\(c'); C('105560', 'bis', [r'BIS기준 자기자본비율'], r'^총자본비율'); C('105560', 'rwa', [r'BIS기준 자기자본비율'], r'^위험가중자산', mul=10); C('105560', 'npl', [r'^1\) 고정이하여신비율'], r'^고정이하여신비율')
    C('055550', 'rwa', [r'그룹 BIS기준'], r'^위험가중자산', mul=10); C('055550', 'bis', [r'그룹 BIS기준'], r'^BIS기준자기자본비율'); C('055550', 'npl', [r'^다\. 건전성'], r'^고정이하여신비율'); C('055550', 'cov', [r'^다\. 건전성'], r'^대손충당금적립률'); prose(G['055550'], '055550q', 'cet', 'a', r'3분기말 CET1비율은 전분기말 대비 \d+bp 개선된 ([\d.]+)%')
    C('086790', 'rwa', [r'자본적정성 현황 \(1\)|하나금융그룹\(연결기준\)'], r'^위험가중자산', mul=.01); C('086790', 'bis', [r'자본적정성 현황 \(1\)|하나금융그룹\(연결기준\)'], r'^BIS기준자기자본비율'); C('086790', 'npl', [r'건전성 현황\(1\)'], r'^고정이하여신비율'); C('086790', 'cov', [r'건전성 현황\(1\)'], r'^대손충당금적립률')
    C('316140', 'rwa', [r'자본적정성 현황', r'우리금융지주 ?】'], r'^위험가중자산', mul=10); C('316140', 'bis', [r'자본적정성 현황', r'우리금융지주 ?】'], r'^BIS자기자본비율\(A/B'); C('316140', 'npl', [r'^라\. 건전성 지표|건전성 지표'], r'^고정이하여신비율'); C('316140', 'cov', [r'^라\. 건전성 지표|건전성 지표'], r'^대손충당금적립률')
    for t, k, af, r, mu in (('138930', 'rwa', [r'^가\. BIS기준 자기자본비율'], r'^위험가중자산', .01), ('138930', 'cet', [r'^가\. BIS기준 자기자본비율'], r'^보통주자본비율', None), ('175330', 'rwa', [r'그룹 주요지표'], r'^위험가중자산', .01), ('175330', 'cet', [r'그룹 주요지표'], r'^보통주자본비율', None), ('175330', 'bis', [r'그룹 주요지표'], r'^자기자본비율', None)): C(t, k, af, r, mul=mu)
    # BNK 자기자본비율 2025년 칸은 '13,65'로 쉼표를 찍어 적었다: 사업보고서 칸을 쓴다
    j = find('138930q', [r'^가\. BIS기준 자기자본비율'], r'^자기자본비율\(A/B'); assert '13,65' in T['138930q'][1][j]; c = [x.strip() for x in T['138930q'][1][j].split('|')]; put(G['138930'], 'bis', 'a', float(c[1]), line('138930q', j)); put(G['138930'], 'bis', 'c', float(c[3]), line('138930q', j)); amt(G['138930'], '138930y', 'bis', [r'BIS비율 측면'], r'^총자본비율', ['b', 'c', 'd', '_'], raw=True); G['138930']['bis'].pop('_')
    for x, r in (('npl', r'^고정이하여신비율'), ('cov', r'^대손충당금적립률')): j = find('138930y', [r'주요 재무성과 및 경영지표 추이'], r'^(자산건전성\|)?' + r[1:]); v = tail(T['138930y'][1][j].replace('+', ''), 3); [put(G['138930'], x, p, v[i], line('138930y', j)) for i, p in enumerate('bc')]
    X = T['175330y'][1]
    for x, w in (('npl', '고정이하여신비율'), ('cov', '대손충당금적립비율')):
        j = [i for i, s in enumerate(X) if sq(s).startswith(w + '|') and len(s.split('|')) == 6]; assert len(j) == 3, j
        for p, i in zip('bcd', j): put(G['175330'], x, p, num(X[i].split('|')[1]), line('175330y', i, None, '연결기준 | 전북은행 | 광주은행 | JB우리캐피탈 | JB자산운용'))
    for t, k in (('323410', 'kk'), ('024110', 'ib')):
        s = next(b for b in B if b['k'] == k)['m']
        for x in ('cet', 'bis', 'rwa', 'npl', 'cov'):
            if x in s: G[t][x] = s[x]
    m = G['139130']; A0 = [r'그룹 주요지표']
    for f, cols in YQ('139130'): amt(m, f, 'rwa', A0, r'^위험가중자산', cols); amt(m, f, 'cet', A0, r'^보통주자본비율', cols, raw=True); amt(m, f, 'bis', A0, r'^자기자본비율\(A', cols, raw=True)
    for x, r in (('npl', r'^고정이하여신비율'), ('cov', r'^대손충당금적립률')): amt(m, '139130y', x, [r'^라\. 건전성', r'^그룹'], r, ['b', 'c', '_', 'd'], raw=True); m[x].pop('_')
    amt(m, '139130q', 'ln', [r'^가\. 요약연결재무정보'], r'^Ⅵ\.상각후원가측정대출채권', Q3); amt(G['279570'], '279570q', 'ln', [r'^가\. 재 무 상 태 표'], r'^Ⅴ\.상각후원가측정대출채권', Q3)
    s = next(b for b in B if b['k'] == 'ky')['m']; G['279570'].update({x: s[x] for x in ('cet', 'bis', 'rwa', 'npl', 'cov')})
    # ROE: 보고서에 적힌 값만. 회사마다 셈하는 법이 조금 다르다(지배주주 몫인지, 대손준비금을 빼는지)
    R = lambda t, f, af, row, cols: amt(G[t], f, 'roe', af, row, cols, raw=True)
    for t, ro, af in (('105560', r'^자기자본순이익률\(ROE\)', [r'^※ 주요 수익성 지표']), ('138930', r'^자기자본순이익률\(ROE\)', [r'^※ 수익성 지표']), ('323410', r'^자기자본순이익률\(ROE\)', [r'^\(2\) 수익성 지표']), ('279570', r'^자기자본순이익율\(R', [r'^\(2\) 수익성지표'])): R(t, t + 'q', af, ro, Q4); R(t, t + 'y', [], ro, Y3)
    j = find('316140q', [r'^다\. 그룹 수익성 지표'], r'^비지배지분순이익제외'); v = tail(T['316140q'][1][j], 6)
    for p, i in zip('abc', (1, 3, 5)): put(G['316140'], 'roe', p, v[i], line('316140q', j, None, 'ROA, ROE (2026년 3분기 | 2025년 | 2024년)'))
    for t, ix in (('055550', (1, 4, 7)), ('086790', (1, 2, 5)), ('316140', (1, 4, 5)), ('024110', (1, 3, 4))):
        ro = {'316140': r'^ROE\(비지배지분순이익제외', '024110': r'^자기자본순이익율\(ROE'}.get(t, r'^ROE\|'); j = next(j for j, x in enumerate(T[t + 'y'][1]) if re.search(ro, sq(x))); c = [x.strip() for x in T[t + 'y'][1][j].split('|')]
        for p, i in zip('bcd', ix): put(G[t], 'roe', p, num(c[i]), line(t + 'y', j, None, '2025년, 2024년, 2023년과 그 차이'))
    j = [j for j, x in enumerate(T['175330y'][1]) if sq(x).startswith('ROE(지배기업지분)|')]; assert len(j) == 3
    for p, i in zip('bcd', j): put(G['175330'], 'roe', p, num(T['175330y'][1][i].split('|')[1].split('(')[0]), line('175330y', i, None, '연결기준 | 전북은행 | 광주은행 | JB우리캐피탈 | JB자산운용'))
    f = '139130y'; amt(m, f, 'roe', [r'주요경영지표 \| ROA'], r'^ROE\|', ['b', 'c', '_', 'd'], raw=True); m['roe'].pop('_')
SER = {}
def series():
    """네 지주가 사업보고서의 '관련 지표의 변동현황'에 적은 분기 말 값"""
    for t, rs in (('105560', None), ('055550', None), ('086790', None)):
        f = t + 'y'; X = T[f][1]; o = SER[t] = {}
        for j, s in enumerate(X):
            if s.startswith('관련지표 |') and re.search(r'(20)?\d\d년', s):
                qs = []
                for c in s.split('|')[1:]:
                    z = re.match(r"\s*(20)?(\d\d)년 ?(\d+)?(분기|월말)?( ?말)?", c); n = int(z[3]) if z[3] else 12; qs.append(f'20{z[2]}Q{n if z[4] == "분기" else n // 3}')
                for q in range(j + 1, j + 10):
                    c = [x.strip() for x in X[q].split('|')]; k = {'보통주자본비율': 'cet', '고정이하여신비율': 'npl', '위험가중자산': 'rwa', '총자본비율': 'bis'}.get(sq(c[0])) or ('cov' if '적립' in c[0] else None)
                    if k:
                        assert len(c) - 1 == len(qs), (t, q)
                        for y, v in zip(qs, c[1:]):
                            if y >= '2021Q1': o.setdefault(k, {})[y] = [num(v) * (10 if k == 'rwa' else 1), line(f, q)]
    f = '316140y'; X = T[f][1]; o = SER['316140'] = {}; j0 = find(f, [], r'^구분\|총자본합계\|기본자본합계'); h = re.sub(r'\s+', ' ', X[j0])
    for j in range(j0 + 1, j0 + 40):
        z = re.match(r'(20\d\d)년 (\d)분기 \|', X[j])
        if not z: break
        q = f'{z[1]}Q{z[2]}'; v = tail(X[j], 9)
        if q >= '2021Q1':
            for k, i, mu in (('rwa', 3, 10), ('bis', 4, 1), ('cet', 6, 1), ('npl', 7, 1), ('cov', 8, 1)): o.setdefault(k, {})[q] = [v[i] * mu, line(f, j)]
    assert all(len(o['cet']) == 20 for o in SER.values()), {t: len(o['cet']) for t, o in SER.items()}
    for t, o in SER.items():   # 연말 값은 자본적정성 표와 맞는지 보고, 2025년 말까지 없던 보통주자본비율을 채운다
        for k in ('cet', 'npl', 'cov'):
            for p, q in (('b', '2025Q4'), ('c', '2024Q4'), ('d', '2023Q4')): put(G[t], k, p, o[k][q][0], o[k][q][1])
SEG = {}
def segs():
    """부문별 순이익(지배주주 몫이나 부문 순이익). 9월 누계 두 해"""
    X = T['105560q'][1]; K = ['bank', 'sec', 'ins', 'card', 'ins2', 'etc', 'adj', 'tot']
    def at(t, f, p, j, keys, u): v = tail(T[f][1][j], len(keys), (t, p)); SEG.setdefault(t, {})[p] = {k: round(x * u, 1) for k, x in zip(keys, v)} | {'l': line(f, j, None, ' | '.join(HD[t]))}
    HD = {'105560': ['은행', '증권', '손해보험', '신용카드', '생명보험', '기타', '연결조정', '합계'], '055550': ['은행', '신용카드', '증권', '보험', '여신전문', '기타', '연결조정', '합계'], '086790': ['은행', '증권', '신용카드', '캐피탈', '기타', '소계', '조정', '합계'], '138930': ['은행업', '금융투자', '여신전문업', '저축은행', '기타', '연결조정', '합계'], '175330': ['지주(연결)', '지주(별도)', '전북은행', '광주은행', 'JB우리캐피탈', 'JB자산운용', 'JB인베스트먼트', '기타 및 조정']}
    j = [i for i, s in enumerate(X) if re.match(r'분기순이익 \| 금액', s)]; assert len(j) == 2
    for p, i in zip('ap', j): at('105560', '105560q', p, i, K, .01)
    X = T['055550q'][1]; j = [i for i, s in enumerate(X) if re.match(r'당기순이익 \| 금액', s)][1:4]
    for p, i in zip('abc', j): at('055550', '055550q', p, i, ['bank', 'card', 'sec', 'ins', 'cap', 'etc', 'adj', 'tot'], 10)
    X = T['086790q'][1]; j = [i for i, s in enumerate(X) if re.match(r'당기순이익 \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| \(', s)][:4]
    for p, i in zip('apbc', j): at('086790', '086790q', p, i, ['bank', 'sec', 'card', 'cap', 'etc', 'sub', 'adj', 'tot'], .01)
    X = T['138930q'][1]; j = [i for i, s in enumerate(X) if re.match(r'당기순이익 \| 금액', s)][:3]
    for p, i in zip('abc', j): at('138930', '138930q', p, i, ['bank', 'sec', 'cap', 'sav', 'etc', 'adj', 'tot'], .01)
    X = T['175330q'][1]; j = [i for i, s in enumerate(X) if re.match(r'당기순이익 \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \|', s)][:3]
    for p, i in zip('abc', j): at('175330', '175330q', p, i, ['tot', 'own', 'jb', 'kj', 'cap', 'am', 'vc', 'adj'], .01); o = SEG['175330'][p]; o['bank'] = round(o['jb'] + o['kj'], 1); o['etc'] = round(o['own'] + o['am'] + o['vc'], 1)
    X = T['139130q'][1]; j = [i for i, s in enumerate(X) if re.match(r'총당기순이익 \| 금액', s)][:3]; assert len(j) == 3; HD['139130'] = ['은행업', '증권업', '생명보험업', '여신전문업', '자산운용업', '기타', '연결조정', '합계']
    for p, i in zip('abc', j): at('139130', '139130q', p, i, ['bank', 'sec', 'ins', 'cap', 'am', 'e0', 'adj', 'tot'], .01); o = SEG['139130'][p]; o['etc'] = round(o['am'] + o['e0'], 1)
    X = T['316140q'][1]; j = [i for i, s in enumerate(X) if re.match(r'분기순이익 \| 2,392,504|분기순이익 \| 2,287,943', s)]; j2 = [i for i, s in enumerate(X) if re.match(r'분기순이익 \| [\d,]+ \| 0 \| \([\d,]+\) \| (2,745,876|2,885,803)', s)]
    for p, i, i2 in zip('ap', j, j2):
        v, w = tail(X[i], 7), tail(X[i2], 4); assert abs(sum(v) - w[0]) < 5, (v, w); SEG.setdefault('316140', {})[p] = {**{k: round(x * .01, 1) for k, x in zip(['bank', 'ins', 'card', 'cap', 'sec', 'o1', 'o2'], v)}, 'adj': round((w[1] + w[2]) * .01, 1), 'tot': round(w[3] * .01, 1), 'l': line('316140q', i, None, '은행 | 보험 | 카드 | 캐피탈 | 투자증권 | 그 밖의 보고부문 | 기타부문')}; o = SEG['316140'][p]; o['etc'] = round(o['o1'] + o['o2'], 1)
    for t, o in SEG.items():
        for p, x in o.items():
            s = sum(x.get(k, 0) for k in ('bank', 'sec', 'ins', 'ins2', 'card', 'cap', 'sav', 'etc', 'adj')); assert abs(s - x['tot']) < 6, (t, p, s, x)
RET = {}
def rets():
    for t in ['105560', '055550', '086790', '316140', '139130', '138930', '175330', '323410', '024110']:
        m = RET[t] = {'_': NAME[t]}
        for f, cols in ([(t + 'q', Q3)] if t == '139130' else YQ(t)):
            if t == '024110' and f.endswith('q'): continue   # 3분기보고서에는 주요배당지표 표가 없다
            for k, r, raw, mu in (('dv', r'^현금배당금총액', 0, .01), ('po', r'^\(연결\)현금배당성향', 1, 1), ('dps', r'^주당현금배당금\(원\)\|보통주', 1, 1), ('ni', r'^\(연결\)당기순이익', 0, .01)): amt(m, f, k, [r'주당액면가액'], r, cols, raw=bool(raw), mul=mu)
        E = json.loads(re.search(r'=(\{.*\});?\s*$', open(f'public/evx/{t}.js').read(), re.S)[1]); m['ev'] = [[x['d'], x['no'], x['ty'], round(x['amt'] / 1e8, 1) if x.get('amt') else None, x['t'], x.get('end', '')] for x in E['i'] if x['ty'] in ('buy', 'burn', 'plan') and not x.get('sub') and not x.get('old') and x['d'] >= '20230101']; m['evd'] = E['d']
    # 회사가 적은 주주환원 계획 한 대목을 그대로
    P = {'105560': ('q', r'1차 주주환원 결정 : .*?재원으로 활용'), '055550': ('q', r'2026년 주주환원율 50% 이상 수준을 목표로.*?결정할 예정'), '086790': ('q', r'연간 주주환원율은 ROE와.*?목표로 합니다\.'), '138930': ('q', r'자기자본이익률\(ROE\) 10\.5% 이상 시현을.*?주주환원율 50% 이상'), '175330': ('q', r'당사는 지속가능한 범위 내에서.*?검토하고 있습니다\.'), '323410': ('q', r'① BIS비율이 직전연도.*?\(FY2024~2026\)'), '024110': ('y', r'당행은 안정적인 수익 창출을.*?정하고 있습니다\.')}
    for t, (f, r) in P.items():
        for x in T[t + f][1]:
            z = re.search(r, x)
            if z: RET[t]['pol'] = [re.sub(r'(?<=\S)- ', ' - ', z[0]), T[t + f][0]]; break
        else: raise SystemExit(f'계획을 못 찾음 {t}')
def main():
    load(); banks(); grp(); series(); segs(); rets()
    A = json.loads(re.search(r'=\s*(\{.*\});?\s*$', open('public/prokr.js').read(), re.S)[1]) if False else None
    for b in B: b['m'].pop('_')
    out = {'at': '2026-12-26', 'F': F, 'L': L, 'B': B, 'G': G, 'S': SER, 'SEG': SEG, 'RET': RET}
    open('public/ind/bank.js', 'w').write('(window.PROIND=window.PROIND||{}).bank=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
    print('은행', len(B), '그룹', len(G), '원문 줄', len(L)); print('\n'.join('  다름 ' + w for w in WARN))
if __name__ == '__main__': main()
