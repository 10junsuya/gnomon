#!/usr/bin/env python3
"""개요의 매출 비중이 빈 회사를 제품 탭의 매출 표로 채워요 (AI 없음). 두 탭이 같은 자료를 말하게.
prointro.py 가 만든 비중은 건드리지 않아요. 여기서 채운 것에는 "t":2 가 붙고, 다시 돌리면 그것만 새로 써요.
쓰기: python3 onefill.py [fact 폴더] [one 폴더] [--dry]     factall.sh 끝에서 불러요. prointro.py 를 새로 돌린 날도 뒤에 한 번 돌려요"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
FIN = re.compile(r'은행|증권|보험|투자·신탁|금융 서비스|리츠'); sq = lambda s: re.sub(r'\s+', '', s or '')
CUT = re.compile(r'내부거래|연결조정|조정|제거|상계|차감|매출할인|에누리|반품|단순합')
GEN = re.compile(r'^(?:제품|상품|용역|매출|기타|제품매출|상품매출|기타매출|용역매출|상품등|제품등|제상품|제/상품|상품및제품|제품및상품|서비스|서비스매출|임대|수수료|공사|국내매출|해외매출|수출|내수|국내|해외|기타상품|기타제품|상품기타|제품기타|기타등|기타\(.*\)|.{0,6}기타|기타.{0,8}|그외.*|그밖.*|외|순매출액?|.{0,4}총매출액?|종속회사|종속기업|지배회사|지배기업|(?:제품|상품|용역|서비스|상제품|제상품)(?:총)?(?:매출액?|판매|전체)|제조업?|도매|도소매|제조/도매|전사|민간|관급|민수|관수|연결종속회사매출|종류)$')
KINDS = {'용역': '용역', '용역서비스': '용역', '상품': '상품', '제품': '제품', '제상품': '제품과 상품', '제/상품': '제품과 상품', '상제품': '제품과 상품', '상품및제품': '제품과 상품', '제품및상품': '제품과 상품', '상품판매': '상품 판매', '제품판매': '제품 판매', '상품전체': '상품', '제품전체': '제품', '임대': '임대', '수수료': '수수료', '공사': '공사', '서비스': '서비스', '종속회사': '자회사', '종속기업': '자회사', '연결종속회사': '자회사', '연결자회사': '자회사'}
def kind(i):
    """'용역매출', '상품매출액 등' → '용역', '상품'. '기타'와 섞인 이름은 빈 말"""
    k = re.sub(r'(?:총)?매출액?(?=등?$)|수익(?=등?$)', '', sq(i)); e = re.search(r'(?:등|외)$', k); k = KINDS.get(re.sub(r'(?:등|외)$', '', k), ''); return k + (' 등' if k and e else '')
KD = lambda n: bool(n) and re.sub(r' 등$', '', n) in KINDS.values()
REG = r'(?:아시아|유럽|미주|북미|남미|중국|미국|한국|일본|인도|베트남|국내|해외)'
LAND = re.compile(r'^(?:국내|해외|내수|수출|국내매출|해외매출|수출매출|내수매출)$')
def js(p): t = open(p, encoding='utf-8').read(); return json.loads(t[t.index(']=') + 2:].rstrip().rstrip(';'))
def short(s):
    """화면 한 문장에 넣을 짧은 이름"""
    s = re.sub(r'㈜|\(주\)|주식회사|\(유\)|\(\*?\d*\)|\(주\d+\)|\*+\d*|※|™|®', '', s); s = re.sub(r'\s+', ' ', s).strip(' -·,.'); s = re.sub(r'(?<![가-힣])((?:[가-힣] )+[가-힣])(?![가-힣])', lambda m: m[1].replace(' ', ''), s)
    s = re.sub(r'^\(?[\d가-하①-⑳]{1,2}\)?[.)] ?', '', s)
    if len(s) > 16: s = re.sub(r'\s*\([^()]*\)', '', s) or s
    s0 = re.sub(r'(?<=[가-힣A-Za-z]{2})\s*(?:및|와|과|,)\s*기 ?타(?: ?(?:제품|상품|매출|품목))?$', '', s)   # '아이스크림 및 기타'의 큰 몫은 아이스크림이에요 (빙그레)
    if s0 != s and len(s0) <= 24 and not GEN.match(sq(s0)): return s0 + ' 등'
    s = re.sub(r'\s*(?:등|외|外)(?: ?\d+ ?(?:종|건|개))?$', '', s).strip(' ,·')
    if len(s) > 24:
        a = [x.strip() for x in re.split(r',|、|/|·| 및 ', s) if x.strip()]; s = ', '.join(a[:2]) + ' 등' if len(a) > 2 else s
        if len(s) > 28 and len(a) > 1: s = a[0] + ' 등'
    return s.strip()
okn = lambda n: 1 < len(n) <= 28 and n.count('(') == n.count(')') and not (len(n) > 16 and not re.search(r'[A-Za-z,·ㆍ/()&]', n)) and not re.search(r'[가-힣]{14,}', n) and not re.search(r'20\d\d|\d{4,}|참조|당사|[|:]|습니다|^\W|^[A-Z]사$|하여|[을를] ', n)
def shares(z, own=''):
    """매출 표 → [[이름, 비중]], [원문 줄]. 못 쓰면 None"""
    R = (z or {}).get('r') or []; k = (z or {}).get('k')
    if not R or k is None or not .95 <= k <= 1.05 or any(r[4] is None for r in R): return None
    P = [r for r in R if r[3] and r[3] > 0 and not CUT.search(sq(r[1] or r[0]))]
    if not P: return None
    land = all(LAND.match(sq(r[1])) or re.fullmatch(REG + '(?:매출)?', sq(r[1])) for r in P); G = [short(r[0]) for r in P]; I = [short(r[1]) for r in P]
    home = collections.defaultdict(set); [home[sq(i)].add(g) for i, g in zip(I, G)]
    def roll(names):
        o = collections.OrderedDict(); q = {}
        for r, n in zip(P, names): o[n] = o.get(n, 0) + r[4]; q.setdefault(n, r[6])
        L = sorted(([n, round(p, 1), q[n]] for n, p in o.items() if n and (not GEN.match(sq(n)) or KD(n)) or land), key=lambda x: -x[1]); return L, o
    own = sq(short(own)); isown = lambda g: bool(own) and sq(g) == own
    G = [', '.join(x for x in (y.strip() for y in g.split(',')) if x and not GEN.match(sq(x))) or g for g in G]; G = ['본사' if isown(g) else g for g in G]; I = ['본사' if isown(i) else re.sub(rf'^({REG}) 매출$', r'\1', i) for i in I]
    byi = []
    for g, i in zip(G, I):   # 이름이 '상품', '기타'이거나 두 묶음에 같이 있으면 묶음 이름을 붙여요
        if land: byi.append({'국내매출': '국내', '내수매출': '국내', '내수': '국내', '해외매출': '해외', '수출매출': '수출'}.get(sq(i), sq(i))); continue
        if GEN.match(sq(i)): byi.append(f'{g} {i}' if g and okn(f'{g} {i}') and g != '본사' and not GEN.match(sq(g)) else g if g and g != '본사' and okn(g) and not GEN.match(sq(g)) and not re.search('기 ?타', i) else kind(i) or (kind(g) if not re.search('기 ?타', i) else '') or '기타')
        elif len(home[sq(i)]) > 1 and g and g != '본사' and sq(i) not in sq(g) and okn(f'{g} {i}'): byi.append(f'{g} {i}')
        else: byi.append(i)
    gs = {g for g in G if g and not GEN.match(sq(g))}; C = []
    if len(P) > 6 and 2 <= len(gs) <= 12 and all(G): C.append(G)   # 줄이 많고 묶음이 또렷하면 묶음으로
    if len(gs) == len({x for x in byi}) >= 2 and all(G) and sum(map(len, gs)) * 2 < sum(map(len, set(byi))): C.append(G)   # 묶음과 품목이 하나씩 짝이면 짧은 묶음 이름으로 ('강관', '판재')
    C.append(byi)
    if len(gs) >= 1 and all(G): C.append(G)
    for names in C:
        L, o = roll(names); L = [x for x in L if x[1] >= (5 if KD(x[0]) else 1)][:3]; D = [(n, p) for n, p in o.items() if GEN.match(sq(n)) and not KD(n)] if not land else []
        if L and all(KD(x[0]) for x in L) and len(o) > 1: continue   # 상품, 제품, 용역뿐이면 아래의 간단한 꼴로
        big = max((p for _, p in D), default=0)
        if L and big > L[0][1]:   # 가장 큰 줄이 이름 없는 줄이면: '기타'는 그대로 밝혀 적고, '상품매출' 같은 말뿐이면 쓰지 않아요
            if any(not re.search(r'기타|그외|그밖', sq(n)) and p > L[0][1] for n, p in D): continue
            L.append(['기타', round(sum(p for _, p in D), 1), ''])
        if not L or not all(okn(x[0]) for x in L) or L[0][1] > 160: continue
        if not land and (L[0][1] < 5 or sum(x[1] for x in L) < 25): continue
        note = ''
        if L[0][1] > 101:   # 부문끼리 판 것이 커서 한 줄이 100%를 넘으면, 빼기 전 합으로 나눠요
            t = sum(o.values()); L = [[x[0], round(x[1] / t * 100, 1), x[2]] for x in L]; note = '부문끼리 판 것을 빼기 전 합계로 나눈 비중이에요.'
        return [x[:2] for x in L], [str(x[2]).split(' // ')[0][:200] for x in L if x[2]], note
    pl = collections.OrderedDict()
    for r in P: n = sq(r[1]).replace('매출액', '').replace('매출', ''); pl[n] = pl.get(n, 0) + r[4]
    if len(pl) > 1 and all(re.fullmatch(r'제품|상품|용역|서비스|기타|공사|임대', n) for n in pl) and sum(pl.values()) < 101.5: return sorted(([n, round(p, 1)] for n, p in pl.items() if p >= 1), key=lambda x: -x[1])[:4], [str(r[6]).split(' // ')[0][:200] for r in P[:4]], ''
GLUE = {}
def main(a):
    global GLUE
    gf = H + '/붙은이름.json'; GLUE = json.load(open(gf, encoding='utf-8')) if os.path.exists(gf) else {}
    dry = '--dry' in a; a = [x for x in a if x != '--dry']; F = a[0] if a else PUB + 'fact'; ONE = a[1] if len(a) > 1 else PUB + 'one'
    J = open(PUB + 'prokr.js', encoding='utf-8').read(); J = json.loads(J[J.index('{'):J.rindex('}') + 1]); CO = J['co']; FY = J.get('fy', {}); NO = json.load(open(H + '/bizno.json')); n = collections.Counter(); out = []
    for c, x in CO.items():
        p = f'{ONE}/{c}.js'; o = js(p) if os.path.exists(p) else {}
        if o.get('s') and o.get('t') != 2 and any(re.fullmatch(r'(?:[A-Z○●*]{1,2}|[가나다라마바사아차카타파하]) ?(?:사|社|업체|고객사?|거래처)(?: ?[등외])?|연결|\d{1,2}|[\d,]{5,}', x[0]) for x in o['s']): o['t'] = 2; n['고객 칸을 제품 이름으로 읽은 곳'] += 1   # 코스메카코리아의 'D사 등 98.6%', 아톤의 '연결 51.7%'
        if o.get('s') and o.get('t') != 2 and c in GLUE:   # 붙어 버린 이름 (붙은이름.json)
            b0 = json.dumps(o['s'], ensure_ascii=False); o['s'] = [[next((g9 + (' 등' if re.search(r'(?:등|외)$', y9[0]) else '') for w9, g9 in GLUE[c].items() if re.sub(r'(?:등|외)$', '', sq(y9[0])) == w9), y9[0]), *y9[1:]] for y9 in o['s']]
            if json.dumps(o['s'], ensure_ascii=False) != b0 and not dry: n['붙은 이름'] += 1; open(p, 'w', encoding='utf-8').write(f'(window.PROONE=window.PROONE||{{}})["{c}"]={json.dumps(o, ensure_ascii=False, separators=(",", ":"))}')
        if o.get('s') and o.get('t') != 2 and any(re.search('기 ?타', x[0]) and x[1] >= 40 for x in o['s']): o['t'] = 2; n['큰 기타를 다시'] += 1
        if o.get('s') and o.get('t') != 2: n['그대로'] += 1; continue
        b = dict(o)
        for k in ('s', 'q', 't', 'y', 'g'):
            if o.get('t') == 2: o.pop(k, None)
        f = f'{F}/{c}.js'; f = js(f) if os.path.exists(f) else {}; r = None if FIN.search(x[2] or '') else shares(f.get('sold'), x[0])
        if r:
            z = f['sold']; o.update(s=r[0], q=r[1], t=2); o['r'] = o.get('r') or f.get('rc') or NO.get(c, [''])[0]; n['채움'] += 1; out.append((c, x[0], r[0], z['k']))
            if r[2]: o['g'] = r[2]
            y = z.get('y') or 2025
            if c in FY: o['y'] = f"{y}년 {FY[c].get('m', 12)}월까지 1년"
            elif y != 2025: o['y'] = f'{y}년'
        if o == b or dry: continue
        if not (o.get('s') or o.get('w')):
            if os.path.exists(p): os.remove(p)
            continue
        open(p, 'w', encoding='utf-8').write(f'(window.PROONE=window.PROONE||{{}})["{c}"]={json.dumps(o, ensure_ascii=False, separators=(",", ":"))}')
    print('개요 비중 채우기', dict(n)); return out
if __name__ == '__main__':
    r = main(sys.argv[1:])
    if '--dry' in sys.argv: [print(*z) for z in r]
