#!/usr/bin/env python3
"""올해 1~9월 제품별 매출 (AI 없음). 3분기보고서 II. 사업의 내용의 '2. 주요 제품'과 '4. 매출' 표를 사업보고서와 같은 법(prosale.py)으로 읽어요
머리의 때를 먼저 가려요: 올해 1~9월 → 2026년, 지난해 같은 때 → 2025년, 지난해 한 해처럼 견줄 수 없는 칸 → 먼 해, 석 달 칸 → 안 씀
싣는 조건: 줄을 더해 표의 합계나 회사의 1~9월 매출과 맞고(연결 또는 별도), 원문에 비중이 있으면 줄마다 맞을 때만. 나머지는 까닭을 세어 둬요
쓰기: python3 prosaleq.py <3분기보고서 폴더> <나갈 json.gz> [-v]      python3 prosaleq.py --test
{회사: {no, how(머리나 합계), sep(1이면 별도 매출과 맞는 표), k, t, t1, r: [[묶음, 이름, 유형, 억, 비중, 1년 전 억, 원문]]}}"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prosale as S, prochk, prosale2, prosfix, saletot
Y = 2026; sp = lambda s: re.sub(r'\s', '', s or '')
Q3 = r'3 ?/ ?4 ?분기|(?:제 ?)?3 ?[분쿼] ?기|3 ?Q|Q ?3'; CUM = r'누 ?적|누 ?계|1 ?월? ?[~∼-] ?9 ?월|9 ?개월|(?:20\d\d[.년] ?)?0?1[.월] ?0?1[.일]? ?부?터? ?[~∼-] ?(?:20\d\d[.년] ?)?0?9[.월] ?30[.일]? ?까?지?'
MON3 = re.compile(r'3 ?개월|7 ?월? ?[~∼-] ?9 ?월|당 ?분기 ?\(3개월\)')
TOK = re.compile(rf"\(?(?:{CUM}|{Q3}|20\d\d ?[.년] ?0?9 ?[.월](?: ?30 ?[.일]?)?(?: ?현재| ?말)?|(?:20)\d\d ?(?:년도|연도|년|사업연도)?|['’‘]?2\d ?년도?|제? ?\d{{1,3}} ?\(?(?:당|전|전전)?\)? ?기|(?:당|전전|전) ?(?:기|년도?|분기|3분기|반기)|전년 ?동기|전년 ?동 ?분기|0?9 ?월 ?(?:말|30 ?일)?|분 ?기 ?말?|말)\)?")
def when(c, N):
    """머리 칸 → (해의 차이 0 올해, 1 지난해 …, 때 'c' 누계, 'q' 분기라고만, 'm' 석 달, '' 한 해) 또는 None. N 은 올해의 기수"""
    s = sp(c); rest = TOK.sub('', c); d = None
    if len(sp(rest)) > 12 or re.search(r'\d,\d{3}|%.*\d', c): return None
    m = re.search(r'(20[12]\d)', s); g = re.search(r'제?(\d{1,3})\(?(?:당|전|전전)?\)?기', s); h = re.search(r"['’‘](\d\d)", s) or re.match(r'(2\d)년', s)
    if m: d = Y - int(m[1])
    elif g and N and 0 <= N - int(g[1]) < 6: d = N - int(g[1])
    elif h: d = Y - 2000 - int(h[1])
    elif re.search(r'전년동기|전년동분기', s): d = 1
    elif re.match(r'\(?(?:당|전전|전)(?:기|년|분기|3분기)', s): d = {'당': 0, '전전': 2, '전': 1}[re.match(r'\(?(당|전전|전)', s)[1]]
    elif re.fullmatch(rf'\(?(?:{CUM}|{Q3})+\)?'.replace(' ?', ''), s): d = 0
    if d is None or d < 0 or d > 6: return None
    return d, 'm' if MON3.search(c) else 'c' if re.search(CUM, c) else 'q' if re.search(rf'{Q3}|분 ?기|전년 ?동기|\.0?9\b|9 ?월', c) else ''
def heads(sec, N):
    """표마다 머리의 때를 바꿔 적어요. → (바꾼 글, 올해 칸이 있던 표의 수)"""
    L = sec.split('\n'); i = 0; n = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        for k in range(i, min(j, i + 6)):
            c = [x.strip() for x in L[k].split('|')]
            if any(re.search(r'\d,\d{3}', x) or re.fullmatch(r'\(?\d+(?:\.\d+)? ?%\)?', x) for x in c): break
            if re.search(r'단 ?위|기준 ?일', L[k]): continue
            w = [when(x, N) for x in c]; now = [z for z in w if z and z[0] == 0]
            if not any(w): 
                if any(MON3.fullmatch(x) for x in c): c = ['수량' if MON3.fullmatch(x) else x for x in c]; L[k] = ' | '.join(c)   # '3개월 | 누적'
                continue
            two = len(now) > 1 and any(z[1] == 'c' for z in now); out = []; mute = not re.search(r'매 ?출|금 ?액|수 ?익', ' '.join(L[i:min(j, i + 3)]))   # 표 이름이 없는 표: 회사 매출과 맞을 때만 실리니 매출 표로 읽어 봐요
            for x, z in zip(c, w):
                if not z: out.append(x); continue
                rest = sp(re.sub(r'[()]', '', TOK.sub('', x))); d, p = z
                if p == 'm' or two and d == 0 and p != 'c': out.append('수량'); continue
                y = Y if d == 0 else Y - 1 if d == 1 and p in ('c', 'q') else Y - 8 - d
                out.append(f'{y}년' + (f' {rest}' if rest else ' 매출액' if mute and d == 0 else ''))
            n += bool(now); L[k] = ' | '.join(out)
        i = j
    return '\n'.join(L), n
CO9 = re.compile(r'㈜|\(주\)|주식회사|종속 ?(?:회사|기업|법인)|지배 ?(?:회사|기업)|자회사|법인$|Co\.|Ltd|Inc\b|LLC|GmbH|S\.R\.O|(?:유한|유한책임)(?:회사|공사)', re.I); base_score = S.score
def score(r):
    """사업보고서의 고르는 법에, 물건 대신 법인 이름을 적은 표와 '제품, 상품'만 적은 표를 뒤로"""
    b = base_score(r); nm = [x[1] for x in r['r']]; ent = sum(bool(CO9.search(x)) for x in nm) / len(nm); w = sum(abs(x[4]) for x in r['r']) or 1
    dull = sum(abs(x[4]) for x in r['r'] if DULL.fullmatch(x[1]) or S.LAND.match(x[1]) or re.search(r'조정|제거|상계|내부', x[1])) / w; return (b[0], b[1], ent < .3, b[2], -round(dull * 4), *b[3:])
DULL = re.compile(r'(?:제 ?품|상 ?품|용 ?역|기 ?타|매 ?출|서비스|반제품|임대|수출|내수|국내|해외)(?: ?(?:매 ?출|수입|수익|판매))?(?:[/, ]*(?:및|등|외)?[/, ]*(?:제 ?품|상 ?품|용 ?역|기 ?타)(?: ?매출)?)*(?: ?[등외])?')
S.score = score
SPACED = re.compile(r'(?<![가-힣])(?:[가-힣] ){1,}[가-힣](?![가-힣])')
def tidyname(x):
    x = re.sub(r'\s*\(?\*?주 ?\d+(?: ?, ?\d+)*\)', '', x); x = SPACED.sub(lambda m: m[0].replace(' ', ''), x); return re.sub(r'\s+', ' ', x).strip(' ,') or x
def nowno(s):
    m = re.search(r'제 ?(\d{1,3}) ?기', re.sub(r'\s+', ' ', s[:2500])); return int(m[1]) if m else 0
def body(s):
    i, j = s.find('## II. '), s.find('## III. '); b = s[i:j] if 0 <= i < j else ''; return {m[1]: m[2] for m in re.finditer(r'(?ms)^## (\d+(?:-\d+)?\. [^\n]*)\n(.*?)(?=^## |\Z)', b)}
def income(s):
    """손익계산서의 매출 줄: {연결: [석 달, 아홉 달, 지난 석 달, 지난 아홉 달], 별도: …} (억)"""
    o = {}
    for key, pat in (('연결', r'^## 2-\d\. (?:연결 ?)?(?:포괄)?(?: ?손익)'), ('별도', r'^## 4-\d\. (?:포괄)?(?: ?손익)')):
        m = re.search(pat + r'[^\n]*\n(.*?)(?=^## |\Z)', s, re.M | re.S)
        if not m: continue
        u = S.UN.search(m[1][:900].replace(' ', '')); u = S.U.get(u[1], 1e-8) if u else 1e-8
        for l in m[1].split('\n'):
            c = [x.strip() for x in l.split('|')]
            if len(c) < 5 or not re.match(r'^[\WⅠ-Ⅻ\dIVX.]*(?:매 ?출 ?액?|영업 ?수익|수 ?익 ?\(매출액\)|매출 ?\(?영업수익\)?|수익)\s*(?:\(.*\))?$', re.sub(r'\((?:주석?|주)[^)]*\)', '', c[0])): continue
            v = [S.num(x) for x in c[1:] if x]; v = [x[0] for x in v if x]
            if len(v) >= 4 and v[-4] > 0 and v[-3] >= v[-4]: o[key] = [round(x * u, 4) for x in v[-4:]]; break
    return o
def pcts(r):
    """원문 줄에 비중이 있으면 우리 셈과 맞나. → (견준 줄, 어긋난 줄)"""
    n = bad = 0
    for x in r['r']:
        if ' // ' in x[6]: continue
        P = [float(re.sub(r'[^\d.]', '', z)) * (-1 if re.match(r'\s*[(△▲-]+\s*\d', z) and x[4] < 0 else 1) for z in re.findall(r'[(△▲-]{0,2} ?\d{1,3}(?:\.\d+)? ?%', x[6])]
        if P: n += 1; bad += not any(abs(p - abs(x[4])) <= .65 or abs(p - x[4]) <= .65 for p in P)
    return n, bad
NEW = re.compile(r'(?:사업|부문|사업부|본부)(?: ?\(.*\))?$|^(?:부동산|임대|중개)(?: ?(?:업|사업|수익|수입|매출))?$')
def ungroup(R):
    """줄의 맨 앞 칸이 스스로 새 부문인데 앞 묶음을 이어받은 줄: 앞 묶음을 떼요. 줄에 없는 갈래(제품, 임대)도 이름 칸이 둘 넘게 있으면 떼요"""
    n = 0
    for x in R:
        c = [tidyname(z.strip()) for z in x[6].split(' // ')[0].split('|')]; own = []
        for z in c:
            if S.num(z) or S.pct(z) is not None or S.DASH.fullmatch(z): break
            own.append(z)
        own = [z for z in own if z and not S.GEO.fullmatch(z)]
        if not own or sp(x[0]).startswith(sp(own[0])): continue
        if x[0] and NEW.search(own[0]): x[0] = '' if sp(x[1]) == sp(own[0]) else own[0]; x[2] = x[2] if x[2] and any(sp(x[2]) == sp(z) for z in own) else ''; n += 1
        elif x[2] and len(own) > 1 and not any(sp(x[2]) in sp(z) for z in own) and sp(x[1]) == sp(own[0]): x[2] = ''; n += 1
    lone = {sp(x[1]) for x in R if not x[0]}
    for x in R:   # '원료사업 | 수출' 다음의 'ODM/OEM': 앞 줄은 묶음이 아니라 그 자체가 품목
        if x[0] and sp(x[0]) in lone: x[0] = ''; n += 1
    return n
def nowof(s, B):
    """올해의 기수: 표지에 없으면 '제57기 3분기', '제57기 당분기' 처럼 적힌 것 가운데 가장 큰 수"""
    a = [int(x) for x in re.findall(r'제 ?(\d{1,3}) ?\(?(?:당)?\)? ?기 ?\(?(?:당 ?)?(?:3 ?분기|분기|3Q)', ' '.join(B.values()))]; n = nowno(s); return n or (max(a) if a else 0)
def when_ok(B, r, y):
    """고른 칸이 올해 칸인지 머리로 다시 본다. True, False, 모르면 None. 합이 매출과 우연히 맞은 앞 해 칸을 막는다 (KBI메탈, LG, 씨피시스템)"""
    x = max(r['r'], key=lambda z: z[3] or 0); Q = str(x[6]).split(' // '); cut = lambda q: [c.strip() for c in q.split('|')]; R = [cut(q) for q in Q]; num = lambda c: (lambda m: float(m[0].replace(',', '')) if m else 0)(re.match(r'\W*[\d,]*\d(?:\.\d+)?', re.sub(r'^\W+', '', c)))
    if len(str(x[6])) >= 400 and len(R) > 1: R = R[:-1]
    if not x[3]: return None
    hit = [a for a in range(max(map(len, R))) if any(abs(sum(num(c[-1 - a]) for c in R if len(c) > a) * u / x[3] - 1) < .0015 for u in S.U.values())]
    if not hit: return None
    got = set(); seen = 0
    for t, s in B.items():
        L = s.split('\n'); i = next((i for i, l in enumerate(L) if sp(l) == sp(Q[0])), None)
        if i is None: continue
        j = i
        while j > 0 and '|' in L[j - 1] and i - j < 80: j -= 1
        for l in L[j:i]:
            c = cut(l); w = [(k, int(m[1])) for k, z in enumerate(c) for m in [re.match(r'(20[012]\d)년', z)] if m]
            if any(re.search(r'\d,\d{3}', z) for z in c) or not w: continue
            seen = 1
            if y not in [z for _, z in w]: return None   # 올해 칸 이름을 못 읽은 머리
            if [k for k, _ in w] != list(range(w[0][0], w[0][0] + len(w))): return None
            first = next((k for k, z in enumerate(R[0]) if re.fullmatch(r'\W*[\d,.]*\d[\d,.]*\s*%?\W*(?:\([^)]*\))?|-', z) and not re.fullmatch(r'(?:19|20)\d\d ?\. ?\d{1,2}(?: ?\. ?\d{1,2})?\.?', z)), None); tail = len(c) - 1 - w[-1][0]
            if first is None: return None
            n = len(R[0]) - first - tail
            if n <= 0 or n % len(w): return None
            for a in hit:
                p = len(R[0]) - 1 - a - first
                if 0 <= p < n: got.add(w[p // (n // len(w))][1] == y)
            break
    return True in got if got else None if seen else True   # 머리에 때가 없는 표(칸 하나)는 그대로
def one(s, V, P9=None, deep=None):
    """한 회사 → (결과 또는 None, 까닭)"""
    B = body(s); N = nowof(s, B); I = income(s); R = I.get('연결') or I.get('별도')
    if P9 and (not R or abs(R[1] / P9 - 1) > .02): R = [None, P9, None, None]
    if not R: return None, '매출 줄을 못 읽음'
    b = {}; had = 0; cells = 0; B = {t: re.sub(r'(?m)^(?:[^\n|]{0,22}(?:판매 ?방법|결제 ?조건)[^\n|]{0,14}\n(?:[^\n]*\|[^\n]*\n){1,40}|[^\n]*\|[^\n]*(?:회수 ?기[일간]|결제 ?조건)[^\n]*\n(?:[^\n]*\|[^\n]*\n){0,40})', '\n', x) if t[:2] in ('2.', '4.') else x for t, x in B.items()}
    for t, x in B.items():
        if t[:2] in ('1.', '2.', '4.', '7.'): b[t], k = heads(x, N); had += k * (t[:2] in ('2.', '4.')); cells += x.count('|') * (t[:2] in ('2.', '4.'))
    if cells < 12: return None, '표가 없음'
    if deep: b = deep
    hold = None; best = None; why = '합이 매출과 안 맞음'
    for sep, R0 in ((0, R[1]), (1, (I.get('별도') or [None] * 4)[1] if I.get('연결') else None)):
        if not R0: continue
        for f in (lambda: S.read(b, str(Y), R0), lambda: prosale2.read(b, str(Y), R0), lambda: S.third(b, str(Y), R0, V, 0)):
            try: r = f()
            except (IndexError, ValueError, TypeError, KeyError, ZeroDivisionError): r = None
            if not r or not r.get('k'): continue
            if not S.proof(r): why = '줄의 금액을 원문에서 다시 못 찾음'; continue
            if when_ok(b, r, Y) is False or abs(r['k'] - 1) > .0025 and when_ok(b, r, Y) is None: why = '올해 칸이 아님'; continue
            n, bad = pcts(r)
            if n and bad > max(0, .1 * n): why = '원문 비중과 어긋남'; continue
            if abs(r['k'] - 1) > .012:
                if best is None: why = '합이 매출과 안 맞음 (%s)' % ('석 달 매출과 같음' if R[0] and not sep and abs(r['k'] * R0 / R[0] - 1) < .01 else '회사의 일부나 내부거래를 빼기 전')
                continue
            q = {'sep': sep, **{k: r[k] for k in ('k', 't', 't1', 'r')}, 'pn': n}
            prev = (R if not sep else I['별도'])[3]
            if q['t1'] is not None and not (prev and abs(q['t1'] / prev - 1) < .012): q['t1'] = None   # 지난해 1~9월 매출과 맞을 때만
            if q['t1'] is None: q['r'] = [[*x[:5], None, x[6]] for x in q['r']]
            for x in q['r']: x[0], x[1], x[2] = map(tidyname, x[:3])
            for x in q['r']:
                if re.search(r'(?:참조|참고|상동|위와 ?같음)$', x[1]): x[1] = x[2] or '제품'; x[2] = ''   # '주요제품현황 참조'는 이름이 아니다 (조흥)
            S.uncust(q); q['un'] = ungroup(q['r'])
            if len({(x[0], x[1], x[2]) for x in q['r']}) < len(q['r']): why = '이름이 겹치는 줄'; continue
            if S.chan(q['r']):   # 파는 곳으로 나눈 표: 물건으로 나눈 표가 뒤에 있으면 그것을
                q['ch'] = 1; hold = hold or q; continue
            return q, '읽음'
    if hold: return hold, '읽음'
    b3 = {t: (t[:2] in ('2.', '4.') and S.fold(x)) or x for t, x in b.items()} if not deep else b
    if b3 != b:
        q, w = one(s, V, P9, b3)
        if q and not q.get('ch') and S.neat(q['r']): q['r'] = S.whole(q['r'], b); return q, '읽음'
    return None, why
TOTL = re.compile(r'^(?:총 ?)?(?:합 ?계|총 ?계|계|단순 ?합계|총 ?매출액?)$'); GROSS = (1.012, 1.6)
def upper(s, V, P9):
    """회사끼리 사고판 것을 빼기 전 합계로 적은 올해 표 (디와이파워, LS에코에너지). 그런 표는 회사 매출과 안 맞아 버리고 지난해 표를 보여 줬다. 표가 스스로 적은 합계와 줄의 합이 같고, 원문 비중이 하나도 안 어긋나고, 합계가 회사 매출의 1.01~1.6배일 때만 → k 는 회사 매출의 몇 배인지"""
    B = body(s); N = nowof(s, B); I = income(s); R = P9 or ((I.get('연결') or I.get('별도') or [None] * 2)[1])
    if not R: return None
    b = {t: heads(x, N)[0] for t, x in B.items() if t[:2] in ('2.', '4.')}; C = set()
    for x in b.values():
        for l in x.split('\n'):
            c = [z.strip() for z in l.split('|')]
            if len(c) < 2 or not any(TOTL.match(sp(z)) or TOTL.match(z) for z in c[:3]): continue
            for z in c:
                m = re.fullmatch(r'([\d,]{4,})(?: ?\([\d.]+ ?%\))?', z)
                if m:
                    for u in S.U.values():
                        v = float(m[1].replace(',', '')) * u
                        if GROSS[0] < v / R < GROSS[1]: C.add(round(v, 4))
    for T in sorted(C, reverse=True)[:6]:
        for f in (lambda: S.read(b, str(Y), T), lambda: prosale2.read(b, str(Y), T), lambda: S.third(b, str(Y), T, V, 0)):
            try: r = f()
            except (IndexError, ValueError, TypeError, KeyError, ZeroDivisionError): r = None
            if not r or not r.get('k') or abs(r['k'] - 1) > .0025 or not S.proof(r) or when_ok(b, r, Y) is not True: continue
            n, bad = pcts(r)
            if n < 2 or bad or n < .6 * len(r['r']) or any((x[3] or 0) < 0 for x in r['r']): continue
            q = {'sep': 0, 'k': round(T / R, 4), 't': r['t'], 't1': None, 'r': [[*x[:5], None, x[6]] for x in r['r']], 'pn': n, 'up': 1}
            for x in q['r']: x[0], x[1], x[2] = map(tidyname, x[:3])
            for x in q['r']:   # 앞 줄의 묶음이 내려온 짧은 줄: '전자재료 | EMC 등'의 첫 칸이 제 묶음 (삼성SDI)
                c = str(x[6]).split('|')[0].strip()
                if re.search('[가-힣]{2}', c) and sp(c) not in sp(' '.join(x[:3])) and not re.search(r'\d{3}', c): x[0] = c
            S.uncust(q); q['un'] = ungroup(q['r'])
            if len({(x[0], x[1], x[2]) for x in q['r']}) < len(q['r']) or S.chan(q['r']): continue
            return q
def test():
    N = 54
    for c, w in (('제54기 3분기', (0, 'q')), ('2026년 3분기 (제19기)', (0, 'q')), ('2025년 (제18기)', (1, '')), ('제53기', (1, '')), ('전년 동기', (1, 'q')), ('2026년도 (제22기)3분기', (0, 'q')), ('2026년3분기 누적', (0, 'c')), ('당3분기', (0, 'q')), ('3개월', None), ('매출액', None), ('자동차용 커넥터', None), ('2025년 3분기', (1, 'q')), ('2026.09', (0, 'q')), ("'26년 3분기", (0, 'q'))): assert when(c, N) == w, (c, when(c, N))
    a, n = heads('품목 | 제54기 3분기 | 제53기 3분기 | 제53기\n갑 | 1,000 | 900 | 1,200', N); assert a.split('\n')[0] == '품목 | 2026년 매출액 | 2025년 | 2017년' and n == 1, a
    a, n = heads('품목 | 2026년 3분기 | 2026년 3분기 누적\n갑 | 1,000 | 9,000', N); assert a.split('\n')[0] == '품목 | 수량 | 2026년 매출액', a
    print('때 가리기 시험 통과')
def main(src, dst):
    import prosum, protidy; S.prosum, S.protidy = prosum, protidy; H = os.path.dirname(os.path.abspath(__file__))
    P = json.loads(re.sub(r';?\s*$', '', open(os.environ.get('PROKR') or H + '/../public/prokr.js', encoding='utf-8').read().split('window.PROKR=', 1)[1].split('\n')[0])); C = P['co']; F = sorted(f for f in os.listdir(src) if f.endswith('.txt.gz')); rd = lambda f: gzip.open(os.path.join(src, f), 'rt', errors='replace').read()
    V = protidy.vocab([x for f in F[::4] for t, x in body(rd(f)).items() if t[:2] in ('2.', '4.')]); O = {}; W = {}; n = collections.Counter()
    for f in F:
        c = f[:6]
        if c not in C: continue
        if C[c][4] != '12':   # 3월, 6월, 9월에 끝나는 회사: 1~9월이 아니라 그 회사의 누적 기간. 화면은 m, rp 로 기간을 말해요 (fact 의 nowf). 새 보고서가 사업보고서면 한 해 표가 같은 것이라 넣지 않아요
            import prochsay
            s = rd(f); L = s.split('\n'); h = [i for i, l in enumerate(L) if l.startswith('=== ')]; L = L[h[0] if h else 0:h[1] if len(h) > 1 else len(L)]; s = '\n'.join(L); w = prochsay.when(L) if h and re.search(r'(분기|반기)보고서', L[0]) else {}
            r, why = one(s, V) if w.get('m') else (None, '결산월이 12월이 아님'); W[c] = why; n['12월에 끝나지 않는 회사: ' + why] += 1
            if r: r.pop('un', 0); m = re.search(r'rcpNo=(\d{14})', s[:400]); r['no'] = m and m[1]; O[c] = {**r, **w}
            continue
        s = rd(f); z = P.get('n9', {}).get(c, {}).get('rev'); q = [((C[c][7][P['Q'].index(f'{Y}Q{i}') - C[c][6]]) or [None])[0] if 0 <= P['Q'].index(f'{Y}Q{i}') - C[c][6] < len(C[c][7]) else None for i in (1, 2, 3)]; p9 = z[0] if z else sum(q) if None not in q else None
        r, why = one(s, V, p9)
        if not r:
            r = upper(s, V, p9); why = '빼기 전 합계로 읽음' if r else why
        if p9 and (not r or not r.get('up') and abs(r['k'] - 1) > .004):   # 합계 줄에서 거꾸로 (saletot.py)
            B9 = body(s); z9 = saletot.read(B9, p9, when, nowof(s, B9))
            if z9 and (not r or z9['k'] == 1): r = z9; why = '합계 줄에서 읽음'
        W[c] = why; n[why] += 1
        if r: n['묶음을 뗀 줄'] += r.pop('un', 0); n['회사가 적은 비중을 쓴 표'] += S.gross(r)
        D_ = body(s); N_ = nowof(s, D_)
        if r:
            n['이름을 고친 줄'] += prosfix.tidy(r, prosfix.words([x for t, x in D_.items() if t[:2] in ('2.', '3.', '4.')])); g_ = prosfix.ago(r, {t: heads(x, N_)[0] for t, x in D_.items() if t[:2] in ('1.', '2.', '4.', '7.')}, r'(20[012]\d)년')
            for y_, k_ in ((Y - 1, '2017'), (Y - 2, '2016')):   # heads 가 지난 한 해를 2017년, 그 앞을 2016년으로 바꿔 적는다 (Y - 8 - 몇 해 앞)
                if k_ in g_ and not (y_ == Y - 2 and not r.get('l')): r.setdefault('l', []).append([y_, *g_[k_]])
            n['같은 표의 지난 한 해 칸'] += bool(r.get('l'))
        if r and not r.get('ch') and S.lands(r['r']): r['ch'] = 2; n['지역으로 나눈 표'] += 1
        if p9 and (not r or prosfix.dull(r)):   # 무엇을 파는지 모르는 표뿐이면 주석의 수익을 나눈 표에서 (HS애드)
            z9 = prosfix.note(s, p9)
            if z9: r = {'sep': 0, **z9, 'pn': 0}; n['주석의 수익 표'] += 1
        if r: m = re.search(r'rcpNo=(\d{14})', s[:400]); r['no'] = m and m[1]; O[c] = r; n['별도와 맞음'] += r['sep']; n['1년 전도'] += r['t1'] is not None
    json.dump({'r': O, 'why': W}, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('올해 1~9월 제품별 매출', dict(n.most_common()))
if __name__ == '__main__': test() if '--test' in sys.argv else main(*[a for a in sys.argv[1:] if a[0] != '-'][:2])
