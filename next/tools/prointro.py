#!/usr/bin/env python3
"""회사 소개 한두 문장의 재료: 사업보고서 '2. 주요 제품 및 서비스'와 '4. 매출'의 표에서 제품 이름과 매출 비중을 읽는다 → public/one/<종목코드>.js
문장은 화면(src/prodelta.js)이 만든다. 회사가 쓴 문장은 옮기지 않는다. 표를 믿는 조건은 introtab.py. python3 prointro.py [회사 글 폴더]"""
import gzip, json, os, re, sys, glob, collections
import introtab
SAY = {'008770': {'TR': '면세점(TR)'}, '005930': {'DX': '가전과 스마트폰(DX)', 'DS': '반도체(DS)', 'SDC': '디스플레이(SDC)'}, '004430': {'Industrial Chemicals산업용 화학제품': '산업용 화학제품', 'Performance Chemicals기능성 화학제품': '기능성 화학제품'}, '278470': {'메디큐브에이프릴스킨포맨트글램디바이오': '메디큐브·에이프릴스킨 등 뷰티', '널디포토그레이': '널디·포토그레이'}, '016100': {'양면골판지이중양면골판지편면골판지': '골판지'}}   # 약자를 풀어 쓴 이름. 같은 보고서가 TR 을 면세로 풀어 적었다
# 지난해 비중에는 있지만 올해 떼어 냈거나 그만두기로 한 사업. 분기보고서의 문장을 읽고 옮겼다 (2026-12-26). gs 는 점유율 표에 붙일 말
GONE = {'036420': ('극장(공간)은 메가박스중앙이 2026년 6월 30일 회생절차에 들어가 연결에서 빠졌어요.', '올해 연결에서 빠진 메가박스'), '101330': ('재봉기와 자수기 사업은 올해 팔았어요.', ''), '051980': ('건축자재 사업은 2026년 12월 31일에 그만두기로 했어요.', ''), '000990': ('합금철 사업은 2026년 5월에 그만두기로 했어요.', ''), '002820': ('인테리어 자회사는 2026년 9월에 팔기로 하고 추진하고 있어요.', '')}
H = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai-j13/corpus/kr'; OUT = H + '/../public/one'
P = json.loads((lambda s: s[s.index('{'):s.rindex('}') + 1])(open(H + '/../public/prokr.js').read()))['co']; NO = json.load(open(H + '/bizno.json'))
N = lambda s: (lambda m: float(m[1].replace(',', '')) if m else None)(re.fullmatch(r'\(?\s*(\d[\d,]*(?:\.\d+)?)\s*%?\s*\)?', s.strip()))
TOT = re.compile(r'^(총|합|소|누)?\s*(계|합계|총계|소계|매출액|매출|전체|합 계|총 계|소 계|총매출액?|매출 ?합계)$|합\s*계|총\s*계|소\s*계|^계$'); BAD = re.compile(r'내부거래|연결 ?조정|조정|제거|제외|차감|^기\s*타|^-$|^상\s*품$|^제\s*품$|^용\s*역$|매출$|^수출$|^내수$|^수 출$|^내 수$|^국내|^해외|^내수|^수출|직접 ?판매|대리점|파트너|직판|직영 판매|→|접수|네고|결제 ?방|수금|^현금|소\s*계|합\s*계|^판매$|^투자$|^제조$|^임대$|^사업$|^매출|^매입|^직매입|^서비스$|손익|예치금|유가증권|이자수익|품목명|참조|종속 ?회사|지배 ?회사|^상품/제품|^제품/상품|^제품, ?상품|^상품, ?제품|^자사|^본사|^한국$|^외주|^원재료$|고객사?$|^주요 ?소모품$|^없음|^계열회사$|^전사$|^에어$|^스프링$|^비중|^비율|^구\s*분|기타$')
WHAT = re.compile(r'품\s*목|제\s*품|품\s*명|서비스|구체적|용도|상표|사업|부문|구\s*분|유\s*형|항\s*목|내\s*용|종\s*류|영\s*업|회\s*사|법인')
def clean(s):
    s = re.sub(r'㈜|\(주\)|주식회사|\(\*?\d*\)|\(주\d+\)|\*+\d*|※', '', s); s = re.sub(r'\s+', ' ', s).strip(' -·,.'); s = s.replace(' ', '') if re.fullmatch(r'[가-힣]( [가-힣])+', s) else s
    s = re.sub(r'^\(?[\d가-하①-⑳A-Z]\)?[.)] ?', '', s); s = re.sub(r'\([^()]{14,}\)', '', s); s = re.sub(r'[(（][^)）]*$', '', s); s = re.sub(r' ?(등|외)( ?\d+ ?(종|건|개))?$', '', s.strip()).strip(' ,·')
    return s
def cut(s):
    a = [x.strip() for x in re.split(r',|、|/(?=[가-힣])', s) if x.strip()]; return ', '.join(a[:2]) if len(s) > 18 and len(a) > 1 else s
def table(L):
    """머리줄에서 비중 칸을 찾고, 앞칸을 아래로 이어 붙이며 읽는다"""
    hi = next((i for i, l in enumerate(L[:4]) if re.search(r'비\s*[중율]|구\s*성\s*비|점유|%', l) and '|' in l and not re.search(r'단위', l)), None)
    R = []; tot = None
    for l in L[(hi + 1 if hi is not None else 0):]:
        c = [x.strip() for x in l.split(' | ')]; v = [(i, N(x), '%' in x) for i, x in enumerate(c)]; words = [x for x, (i, n, p) in zip(c, v) if n is None and x not in ('', '-')]
        nums = [(i, n, p) for i, n, p in v if n is not None]
        if not nums: continue
        # 첫 번째 (금액, 비중) 짝: 비중은 금액 바로 뒤의 100 이하 숫자, 또는 % 가 붙은 첫 숫자
        p = next((n for i, n, z in nums if z and n <= 100), None)
        if p is None and hi is not None:
            for (i, a, _), (j, b, _) in zip(nums, nums[1:]):
                if j == i + 1 and a > 100 and b <= 100 and ('.' in c[j] or b in (100, 0) or b == int(b)): p = b; break
        if p is None: continue
        amt = next((n for i, n, z in nums if not z and n > 100), None); f = [w for w, i in ((x, i) for i, x in enumerate(c) if i < nums[0][0])]; f = [w for w in f if w and w != '-']
        name = f if f else words[:1]
        if not name: continue
        if any(TOT.search(re.sub(r'\s', '', w)) or TOT.search(w) for w in name): tot = p if re.search(r'합|총|^계$', re.sub(r'\s', '', ''.join(name))) and '소' not in ''.join(name) else tot; continue
        R.append((name, p, amt, l, len(c)))
    return R, tot, L[hi] if hi is not None else ''
LIST = {v[0] for v in P.values()} | {'현대자동차', '기아자동차', '엘지전자', 'LG전자', '한국전력공사'}
def pick(txt, own):
    T, cur, last = [], [], ''
    for l in txt.split('\n') + ['']:
        if ' | ' in l: cur.append(l)
        else:
            if cur: T.append((last, cur)); cur = []
            if l.strip(): last = l.strip()
    best = None
    for h, t in T:
        if re.search(r'판매 ?경로|판매 ?방법|판매 ?조건|가격|단가|생산|가동|원재료|매입|점유율|시장', h[-60:]) and not re.search(r'매출', h[-60:]): continue
        R, tot, hd = table(t); S = sum(r[1] for r in R)
        if len(R) < 1 or S > 101.5 or tot is not None and not 99 <= tot <= 101 or tot is None and S < 97: continue
        if re.search(r'판매경로|경\s*로|점유|생산|매입|원가|주주|지분|이자', hd): continue
        # 사업부문 이름이 첫 줄에만 있고 다음 줄은 품목부터 시작하는 표: 짧은 줄은 오른쪽으로 맞춰 머리줄 이름을 찾는다
        HD = [re.sub(r'\s', '', x) for x in hd.split(' | ')] if hd else []; w = max(r[4] for r in R); out = collections.OrderedDict(); top = ''
        rank = lambda h: 0 if re.search(r'품목|주요제품|제품명|품명|제품및|서비스|제품군|제품류|주요상품', h) and not re.search(r'용도|상표', h) else 1 if re.search(r'사업부문|부문|사업|구분|업종|영업', h) else 5 if re.search(r'상표|용도|비고|내용|설명|특성|기능|거래|회사|법인|매출유형|유형|국가|지역|년|기$', h) else 2
        for name, p, a, l, n in R:
            c = [x.strip() for x in l.split(' | ')][:len([1 for _ in name]) + 1]; cs = []
            for i, x in enumerate([x.strip() for x in l.split(' | ')]):
                if N(x) is not None: break
                j = i + (len(HD) - n); cs.append((rank(HD[j]) if HD and 0 <= j < len(HD) else 2, i, x))
            cs = [z for z in cs if z[2] not in ('', '-')]
            if n == w and cs: top = clean(cs[0][2])
            itc = [z for z in cs if z[0] < 5] or cs
            if any(re.fullmatch(r'기\s*타.{0,8}|그\s*외.{0,6}', z[2]) for z in cs[-2:]): out.setdefault('기타', [0, []])[0] += p; continue
            nm = None
            for z in sorted(itc, key=lambda z: (z[0], -z[1])):
                x = clean(z[2])
                if x and not BAD.search(x) and not any(y.strip() in LIST for y in x.split(',')) and re.sub(r'\s', '', x) not in own and 1 < len(x) < 46 and not (len(cut(x)) > 24 and ' ' not in cut(x)) and not re.search(r'20\d\d|^\d|별첨|참조|자사|당사|각종$|없음|상기', x): nm = x; break
            nm = nm or (top if top and not BAD.search(top) else '기타'); o = out.setdefault(nm, [0, []]); o[0] += p; o[1].append(l)
        it = [(k, round(v[0], 1), v[1]) for k, v in out.items() if k != '기타']; it.sort(key=lambda x: -x[1]); cov = sum(x[1] for x in it)
        if not it or it[0][1] < 5 or len(it) == 1 and it[0][1] >= 99 and len(it[0][2]) > 1: continue
        sc = (cov >= 50, min(cov, 95) + min(len(it), 4) * 2)
        if best is None or sc > best[0]: best = (sc, it, h, S)
    return best
def same(L):
    o = collections.OrderedDict()
    for n, p in L: o[n] = round(o.get(n, 0) + p, 1)
    return [[n, p] for n, p in o.items()]
def said(m, G):
    """이사의 경영진단에서 회사가 적은 지난해 까닭 한 문장씩. G {칸: 한 해 증감률(%) 또는 +1, -1}. 방향이 맞고, 문장 안에 %가 있으면 그 숫자도 맞아야 한다"""
    o = {}
    for l in m.split('\n'):
        if ' | ' in l or len(l) < 20: continue
        for z in re.split(r'(?<=[다음임함])[.](?=\s|[가-힣①-⑳\-(]|$)|(?<=[음임함됨])(?=[①-⑳\-※])', l):
            z = re.sub(r'^[\s①-⑳\-·ㆍ○●■□▶*※]+|^\(?[\d가-하]{1,2}[.)] ?', '', z).strip()
            if not 24 <= len(z) <= 150 or not re.search(r'(니다|[음함됨임]|입니다)$', z) or not re.search(r'기인|때문|영향|따라|따른|인하여|인해|인한|힘입어|효과|덕분|으로 ?(매출|영업)', z) or re.search(r'예상|전망|예측|계획|시장은|시장 ?규모|업계|산업은|경제|제한적|당사는? .*(할|될) ', z): continue
            for k, w in (('op', r'^(?:[^은는이가,]{0,22}[ ,])?영업(이익|손실|손익)(은|이|의 경우)(?= |,)'), ('rev', r'^(?:[^은는이가,]{0,22}[ ,])?(매출액?|영업수익)(은|이|의 경우)(?= |,)')):
                g = G.get(k)
                if k in o or g is None or not re.search(w, z) or re.search(r'자산|매출채권|차입금|부채|현금성|^이|^특히|부문의 매출|사업의? 매출|별도|개별|분기', z[:40]) or not re.search(r'(기인|때문|영향|힘입|덕분|효과|인하여|인해|인한|으로 ?(매출|영업|전년|전기)|(증가|감소|확대|축소|부진|상승|하락|개선|둔화|침체|성장|호조)[가-힣]{0,6} ?(에|으로|로)? ?(따라|따른|의해))', z): continue
                up, dn = [bool(re.search(x, z[-60:])) for x in (r'증가|늘|개선|성장|상승|확대|흑자', r'감소|줄|악화|하락|축소|적자')]
                if up == dn or up != (g > 0): continue
                P_ = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?) ?%', z)]
                if P_ and not any(abs(x - abs(g)) <= 1 for x in P_): continue
                A = [sum(float(a.replace(',', '')) * u for a, u in ((m[1], 1e4), (m[2], 1), (m[3], .01), (m[4], 1e-5)) if a) for m in re.finditer(r'(?:([\d,.]+) ?조 ?)?(?:([\d,]*\d(?:\.\d+)?) ?억|([\d,]*\d) ?백만|([\d,]*\d) ?천)? ?(?:여 ?)?원', z) if re.search(r'\d', m[0])]
                Y, D = G['y' + k]
                if A and not any(abs(a - abs(t)) <= max(1, abs(t) * .02) for a in A for t in (Y, D, Y - D)): continue   # 부문 이야기: 금액이 회사 전체와 안 맞음
                o[k] = z
    return o
GEN = re.compile(r'^(?:연결|별도|본사|제품|상품|용역|서비스|기타|그 ?외|제품 ?매출|상품 ?매출|용역 ?매출|서비스 ?매출|기타 ?매출|매출|공사|임대|수수료|제상품|제품 ?[및/·,] ?상품|상품 ?[및/·,] ?제품|완제품|수출|내수|국내|해외|순?매출액?|.{0,4}매출액|(?:제품|상품) ?판매|임대수익|투자수익)(?: ?(?:등|외))?$'); OUTN = re.compile(r'내부|연결 ?조정|조정|제거|상계(?!좌)|차감|합계|소계|총계')
def etc_(n, L):
    """원문이 '희석식소주외'처럼 '외, 등'을 붙였으면 이름에 '등'을 남긴다. 그것 하나만 판다는 말이 되지 않게"""
    if re.search(r' 등$|기타', n): return n
    k = r'\s*'.join(map(re.escape, re.sub(r'\s', '', n))); return n + ' 등' if any(re.search(r'(?:^|\| |[,/·] ?)' + k + r'\s*(?:\([^)]*\))?\s*(?:외|등)(?: ?\d+ ?[종건개]?)?\s*(?:\||$)', q) for q in L) else n
def sold(z, own=''):
    """제품 탭의 매출 표(prosale.py)가 회사 한 해 매출과 맞으면 그 표로 (introtab 이 못 읽은 곳). [[이름, 비중]], [원문 줄]"""
    z = (z or {}).get('sold') or {}; R = z.get('r') or []
    if not R or not .985 <= (z.get('k') or 0) <= 1.015 or any(r[4] is None for r in R): return None
    pos = [r for r in R if not OUTN.search(re.sub(r'\s', '', r[1] or r[0])) and r[4] > 0]
    if not pos or sum(r[4] for r in pos) > (160 if len(pos) < len(R) else 101.5): return None
    tidy1 = lambda n: re.sub(r'(?<=[가-힣]) (?=[가-힣]$)', '', re.sub(r'(?<![가-힣])((?:[가-힣] )+[가-힣])(?![가-힣])', lambda m: m[1].replace(' ', ''), n)); it = [tidy1(clean(r[1])) for r in pos]; top = [r[0] or '' for r in pos]; o = collections.OrderedDict(); q = []
    named = [bool(n) and not GEN.match(n) and not re.fullmatch(r'기타.{0,8}|그 ?[외밖].*', n) for n in it]
    for k, (r, n) in enumerate(zip(pos, it)):   # 이름이 '상품'이거나 다른 묶음에도 있으면 묶음 이름으로. 그 묶음에 이름 있는 다른 줄이 있으면 '기타'
        g = '기타' if ',' in top[k] else tidy1(clean(top[k])); far = any(m == n and top[j] != top[k] for j, m in enumerate(it))
        if not named[k] or far: n = g if g and not GEN.match(g) and not re.fullmatch('기타.*', n) and not any(j != k and top[j] == top[k] and named[j] for j in range(len(pos))) else n if far and named[k] else '기타'
        o[n] = o.get(n, 0) + r[4]; q.append((r[4], str(r[6]).split(' // ')[0]))
    L = sorted(([n, round(p, 1)] for n, p in o.items() if n != '기타'), key=lambda x: -x[1])
    if not L or L[0][1] < max(10, o.get('기타', 0)) or any(len(n) > 34 or BAD.search(n) or re.search('^(?:민간|관급|민수|관수|공공)|^[A-Z] ?사$', n) or re.search(r'20\d\d|\d{3,}|참조|당사|^\W|[|]', n) for n, _ in L[:3]): return None
    if L[0][1] > 100 or sum(x[1] for x in L) < 50: return None
    for n, _ in L[:4]:   # 줄바꿈이 지워져 이름 둘이 붙은 것, 괄호가 깨진 것, 회사 이름
        if n.count('(') != n.count(')') or len(n) > 20 and not re.search(r'[,·/&]|\(', n) or len(n) > 13 and ' ' not in n and not re.search(r'[A-Za-z,·/()]', n) or len(re.findall('류', n)) > 1 or n in LIST or own and own in n: return None
    L = [x for x in L if x[1] >= 1][:4]; return L, [x[1] for x in sorted(q, key=lambda x: -x[0])[:4]]
def fresh(c, m):
    """9월 결산 회사의 새 사업보고서: (접수번호, {절 이름: 글})"""
    f = next((f for f in (f'{d}/{c}.txt.gz' for d in (os.environ.get('FILINGS') or '/tmp/filings-kr', '/tmp/qkr/quarter-kr')) if os.path.exists(f)), None)
    if m != 9 or not f: return None
    a = re.split(r'(?m)^=== (.*?) ===$', gzip.open(f, 'rt', errors='replace').read()); t = next((a[i:i + 2] for i in range(1, len(a), 2) if a[i].startswith('사업보고서 (2026.09')), None)
    if not t: return None
    x = re.split(r'(?m)^## (.*)$', t[1]); return re.search(r'rcpNo=(\d{14})', t[0])[1], {x[i]: x[i + 1].strip() for i in range(1, len(x), 2) if re.match(r'[24]\. ', x[i])}
def main():
    os.makedirs(OUT, exist_ok=True); [os.remove(f) for f in glob.glob(OUT + '/*.js')]; st = collections.Counter(); W = {}
    rt = {}; f = '/tmp/ai-j13/train/compare/data/companies.jsonl'
    if os.path.exists(f):
        for l in open(f):
            if '"KR:' in l[:20]: r = json.loads(l); rt[r['id'][3:]] = r.get('rtext') or r['text']
    J = json.loads((lambda s: s[s.index('{'):s.rindex('}') + 1])(open(H + '/../public/prokr.js').read())); C = {k: i for i, k in enumerate(J['cols'])}
    def G(c):
        z = {}; x = P[c]; a = J['re'].get(c, {}).get('a', {}).get('2025', {}); y = J['re'].get(c, {}).get('y', {}).get('2025', {})
        for k in ('rev', 'op'):
            v = [[(lambda i: x[7][i][C[k]] if 0 <= i < len(x[7]) and x[7][i] else None)(J['Q'].index(f'{Y}Q{q}') - x[6]) for q in (1, 2, 3, 4)] for Y in (2024, 2025)]
            b, n = a.get(k, None if None in v[0] else sum(v[0])), y.get(k, None if None in v[1] else sum(v[1]))
            z['y' + k] = (n or 0, b or 0)
            if b is not None and n is not None and abs(n - b) > max(1, abs(b) * .02): z[k] = (n / b - 1) * 100 if b > 0 and n > 0 else 1e9 * (1 if n > b else -1)
        return z
    PY = json.load(open(H + '/prior-year.json')); SL = json.load(gzip.open(H + '/sale.json.gz')) if os.path.exists(H + '/sale.json.gz') else {}; FY = J.get('fy', {}); NOW = J['Q'].index('2026Q3')
    def full(c):
        """(사업보고서의 해, 그 한 해 매출). 결산 달이 다르면 그 달에 끝나는 네 분기"""
        x = P[c]; m = FY.get(c, {}).get('m', 12); e = (m + 2) // 3
        if 'off' in FY.get(c, {}): return '2025', None
        y = '2026' if m < 9 else '2025'; v = J['re'].get(c, {}).get('y', {}).get('2025', {}).get('rev') if m == 12 else None
        if v: return y, v
        z = [(lambda i: x[7][i][C['rev']] if 0 <= i < len(x[7]) and x[7][i] else None)(J['Q'].index(f'{y}Q{e}') - n - x[6]) for n in range(4)]; return y, None if None in z else sum(z)
    for c in P:
        f = f'{SRC}/{c}.json.gz'; r5 = json.load(gzip.open(f))['reports'].get('2025', {}) if os.path.exists(f) else {}; b = r5.get('biz'); o = {}
        FIN = re.search(r'은행|증권|보험|투자·신탁|금융 서비스|리츠', P[c][2])
        y, R = full(c); b = (json.load(gzip.open(f))['reports'].get(y, {}) if os.path.exists(f) else {}).get('biz')
        nw = fresh(c, FY.get(c, {}).get('m', 12))   # 9월 결산: 12월에 낸 새 사업보고서가 분기보고서 폴더에 있다
        if nw: v = [(lambda i: P[c][7][i][C['rev']] if 0 <= i < len(P[c][7]) and P[c][7][i] else None)(NOW - n - P[c][6]) for n in range(4)]; y, R, b = '2026', None if None in v else sum(v), nw[1]
        if b and R and not FIN:   # 읽은 표의 합이 회사의 한 해 매출과 맞는 곳만. 이름만 나열하거나 일부만 읽은 것은 말하지 않는다 (introtab.py)
            g = [(introtab.read(b[k], R, P[c][0]), k) for k in b if k[0] in '24']; g = [x for x in g if x[0]]
            if not g and c not in FY and (PY.get(c, {}).get('2025', {}).get('rev') or [0])[0] > R * 1.02: g = [(introtab.read(b[k], PY[c]['2025']['rev'][0], P[c][0]), k) for k in b if k[0] in '24']; g = [x for x in g if x[0]]   # 부문끼리 판 것을 빼기 전 합과 맞는 표 (롯데웰푸드)
            if g: g, k = max(g, key=lambda z: z[0][0]); o = {'k': k, 's': [[SAY.get(c, {}).get(n, n), p] for n, p in g[1]], 'q': list(dict.fromkeys(g[2]))[:4]}; st['비중 ' + k[0]] += 1
            if not o and sold(SL.get(c), P[c][0]): L, q = sold(SL[c], P[c][0]); o = {'k': '2', 's': L, 'q': q, 't': 1}; st['제품 탭 표로'] += 1
            if o.get('s'): o['s'] = [[etc_(n, o['q']), p] for n, p in o['s']]
            if o and c in FY: o['y'] = f"{y}년 {FY[c]['m']}월까지 1년"
        w = said(r5['mdna'], G(c)) if r5.get('mdna') else {}
        if w: o['w'] = w; st['지난해 까닭'] += 1; [st.__setitem__('까닭 ' + k, st['까닭 ' + k] + 1) for k in w]
        if not o: st['없음'] += 1; continue
        o['r'] = nw[0] if nw and o.get('s') else NO.get(c, [''])[0]; W[c] = o
    W.update({c: o for c, o in json.load(open(H + '/introhand.json')).items() if c not in W})   # 금융 회사처럼 규칙이 못 읽는 곳. 사업보고서의 표에서 손으로 옮긴 줄
    for c, (g, gs) in GONE.items():
        if W.get(c, {}).get('s'): W[c]['g'] = g; W[c].update({'gs': gs} if gs else {})
    for c, o in W.items(): open(f'{OUT}/{c}.js', 'w').write(f'(window.PROONE=window.PROONE||{{}})["{c}"]={json.dumps(o, ensure_ascii=False, separators=(",", ":"))}')
    json.dump(W, open('/tmp/ai30/fin/one.json', 'w'), ensure_ascii=False) if os.path.isdir('/tmp/ai30/fin') else 0; print(len(W), dict(st))
if __name__ == '__main__': main()
