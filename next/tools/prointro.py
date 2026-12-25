#!/usr/bin/env python3
"""회사 소개 한두 문장의 재료: 사업보고서 '2. 주요 제품 및 서비스'(없으면 4. 매출, 1. 개요)의 표에서 제품 이름과 매출 비중을 읽는다 → public/one/<종목코드>.js
문장은 화면(src/prodelta.js)이 만든다. 회사가 쓴 문장은 옮기지 않는다. 비중은 그 줄에 있는 숫자만 쓰고, 머리줄이 '비중, 비율, 구성비, %'인 칸이거나 % 가 붙은 칸이라야 한다.
한 표의 비중 합이 101을 넘거나 합계 줄이 100 이 아니면 버린다. python3 prointro.py [회사 글 폴더]"""
import gzip, json, os, re, sys, glob, collections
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
    for c in P:
        f = f'{SRC}/{c}.json.gz'; r5 = json.load(gzip.open(f))['reports'].get('2025', {}) if os.path.exists(f) else {}; b = r5.get('biz'); o = {}
        FIN = re.search(r'은행|증권|보험|투자·신탁|금융 서비스|리츠', P[c][2])
        if b:
            for k in sorted(b, key=lambda k: '24137'.find(k[0]) if k[0] in '24137' else 9):
                if k[0] not in '241' or FIN: continue
                g = pick(b[k], P[c][0])
                if g and (g[0][0] or k[0] == '1'): o = {'k': k, 's': same([[cut(n), p] for n, p, _ in g[1][:4]])[:3], 'q': list(dict.fromkeys(z for _, _, L in g[1][:3] for z in L))[:4]}; st['비중 ' + k[0]] += 1; break
            if not o:   # 비중이 없으면 이름만: 앞선 정리에서 뽑은 제품 이름 가운데 보고서에 그대로 있는 것
                m = re.match(r'주력 (?:사업|제품)[^:]*: (.*?)(?: / |$)', rt.get(c, '')); T = '\n'.join(b.values()); z = []
                for x in re.split(r' · (?![^(]*\))|, (?![^(]*\))', m[1]) if m else []:
                    x = clean(re.sub(r' ?[\d.]+%$', '', x))
                    if x and 1 < len(x) < 30 and not BAD.search(x) and T.count(x) > 1 and x not in z and '[' not in x and not FIN and not (x in ('기아', '현대자동차', '삼성전자', '화장품 산업', '전자', '기계', '건설', '제조', '금융지주')) and x not in P[c][0]: z.append(x)
                if z: q = [next(l for l in T.split('\n') if x in l)[:200] for x in z[:3]]; o = {'n': z[:3], 'q': list(dict.fromkeys(q))}; st['이름만'] += 1
        if not o and not FIN and os.path.exists(f'{H}/../public/fact/{c}.js'):   # 공장과 생산 표에 적힌 품목
            fa = open(f'{H}/../public/fact/{c}.js').read(); mk = json.JSONDecoder().raw_decode(fa[fa.index(']=') + 2:])[0].get('make') or []; z = []; q = []; TT = '\n'.join(v for k, v in (b or {}).items() if k[0] in '12')
            for r in mk:
                g = [clean(x) for x in r['t'].split(' > ')]; g = [x for x in g if x and 1 < len(x) < 24 and not BAD.search(x) and not re.search(r'공장|사업장|본사|법인|라인|제조$|부문$|사업$|센터|생산|\d{3}|합계|㎡|톤$', x) and x not in LIST and P[c][0][:2] not in x and x in TT and not re.search(r'모두|계$|^기기$|^소모품$', x)]
                if g and g[-1] not in z and r.get('q'): z.append(g[0] if len(g) == 1 else g[-1] if len(g) == 2 else g[1]); q.append(r['q'][0][:200])
            z = list(dict.fromkeys(z))[:3]
            if z: o = {'m': z, 'q': list(dict.fromkeys(q))[:3]}; st['생산 표'] += 1
        w = said(r5['mdna'], G(c)) if r5.get('mdna') else {}
        if w: o['w'] = w; st['지난해 까닭'] += 1; [st.__setitem__('까닭 ' + k, st['까닭 ' + k] + 1) for k in w]
        if not o: st['없음'] += 1; continue
        o['r'] = NO.get(c, [''])[0]; W[c] = o
    W.update({c: o for c, o in json.load(open(H + '/introhand.json')).items() if c not in W})   # 금융 회사처럼 규칙이 못 읽는 곳. 사업보고서의 표에서 손으로 옮긴 줄
    for c, o in W.items(): open(f'{OUT}/{c}.js', 'w').write(f'(window.PROONE=window.PROONE||{{}})["{c}"]={json.dumps(o, ensure_ascii=False, separators=(",", ":"))}')
    json.dump(W, open('/tmp/ai30/fin/one.json', 'w'), ensure_ascii=False) if os.path.isdir('/tmp/ai30/fin') else 0; print(len(W), dict(st))
if __name__ == '__main__': main()
