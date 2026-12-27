#!/usr/bin/env python3
"""점유율을 화면에 내기 전에 거르고 이름을 붙여요 (AI 없음). profact.py 가 comp(사업보고서)와 comp3(3분기보고서)를 만든 뒤에 불러요.
빼는 것: 판매량이나 업계 전체처럼 이 회사의 몫이 아닌 줄, 우리 회사도 자회사도 없는 표, 투자 실적 순위, 합이 100을 넘거나 '기타'까지 있는데 100이 안 되는 표, 2023년보다 오래된 것, 시장 이름을 모르는 것
붙이는 것: mk 시장 이름(줄마다는 mr), yl 해 이름, vs 문장에 적힌 그대로의 꼴('50% 이상')
규칙으로 시장 이름을 못 찾는 것은 원문을 보고 tools/점유율-손.json 에 적어 둬요. {종목코드: {원문 앞부분: 시장 이름, 또는 null(빼기)}}"""
import collections, json, os, re
from procust import norm, clean, LAW
H = os.path.dirname(os.path.abspath(__file__)); HAND = {}
sq = lambda s: re.sub(r'\s', '', s or '')
def hand():
    if not HAND: p = os.path.join(H, '점유율-손.json'); HAND.update(json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'_': 0})
    return HAND
NOTR = re.compile(r'판매량|생산량|매출액$|규모|수량|전체\(|^전체$|타사|경쟁사|^총|합계|수의계약|^지상파|^지역민방|방송광고전체|생산\(조강|제조사$')
ANON = re.compile(r'^[A-Z] ?(?:사|社)$')
SELF = re.compile(r'당 ?사|당행|당 ?회사|^회사$|자사|^당$')
def mine(n, me):
    a, b = norm(re.sub(r'\([^)]*\)|\*.*$', '', n)), norm(me)
    return bool(SELF.search(n)) or len(a) >= 2 and (a == b or len(a) >= 3 and (b.startswith(a) or a.startswith(b)))
def years(z, fy, q, dec):
    """해 이름. '제56기'는 12월 결산일 때만 해로 바꿔요. 모르면 빈 목록"""
    O = []
    for k, h in enumerate(z.get('y') or []):
        m = re.search(r"20(\d\d)|(?<!\d)['’]?(\d\d)(?: ?년|[.] ?\d|년도)|FY ?(\d\d)(?!\d)", h); rg = re.search(r'1 ?[~∼-] ?(\d{1,2}) ?월|누계', h); p = re.search(r'([1-4]) ?분기|(?<!\d)([1-9]) ?월(?!~)|반기', h)
        w = '' if not p else f' {p[1]}분기' if p[1] and p[1] != '4' else f' {p[2]}월' if p[2] else ' 상반기' if '반기' in p[0] else ''
        r6 = re.search(r'\.0?1(?:\.0?1)? ?[~∼-] ?[\'’]?(?:20)?\d\d\.(\d\d)', h)
        if r6 and int(r6[1]) < 12: w = f' 1~{int(r6[1])}월'
        if p and p[1] == '4' and sum('분기' in x for x in z['y']) > 1: w = ' 4분기'
        if q and re.search('당 ?분기', h) and not p: w = ' 3분기'
        if rg and rg[1]: w = f' 1~{rg[1]}월'
        if m: O.append(f'{next(g for g in m.groups() if g)}년{w}'); continue
        g = re.search(r'제? ?(\d+) ?\(?(?:당|전|전전)?\)? ?기', h)
        if not g or not dec: return []
        g0 = int(re.search(r'제? ?(\d+) ?\(?(?:당|전|전전)?\)? ?기', z['y'][0])[1]); top = fy + 1 if q and re.search('분기', z['y'][0]) else fy - 1 if not q and re.search(r'\(전\)', z['y'][0]) else fy
        O.append(f'{(top - (g0 - int(g[1]))) % 100}년{w}')
    if len(O) > 2 and O[0] in O[1:]:   # 같은 해가 두 번 되풀이되는 표(HMM: 가는 배와 오는 배): 앞의 묶음만
        k = O.index(O[0], 1); O = O[:k]; z['y'] = z['y'][:k]; [r.__setitem__(3, r[3][:k]) for r in z['r']]
    return O if len(set(O)) == len(O) else []
MKT = re.compile(r"((?:[가-힣A-Za-z0-9/·&,'()\-]+ ){0,4}?[가-힣A-Za-z0-9/·&'()\-]+?) ?시장(?: ?내)?(?:에서|의|은|에| |$|점유)")
def market(t):
    """제목이나 문장에서 '국내 용접강관 시장' 같은 이름"""
    t = re.sub(r'시장 ?점유[율률]', '시장 점유율', re.sub(r'\s+', ' ', t)); best = ''
    for m in MKT.finditer(t):
        x = re.sub(r'^.*(?:은|는|이|가|을|를|며|고|서|의|로|한|인|된|중|따라|다\.|\)) (?=\S)', '', m[1]).strip(' -·,()[]')
        x = re.sub(r'^.*(?:당사|회사)(?:의|는|가)? ?|^(?:최근|현재|주요|전체|해당|동|이|그|본|각|시장|3개년|\d+개년)(?: |$)', '', x).strip()
        if 2 <= len(x) <= 34 and not re.search(r'^(?:국내|세계|글로벌|내수|해외|국내외|전세계)$|규모|성장|경쟁|안정', x) and x.count('(') == x.count(')'): best = x
    return best
GEO = re.compile(r'국내|내수|세계|글로벌|전국|중국|필리핀')
YL = re.compile(r"20\d\d|(?<!\d)['’]?2\d ?년|제 ?\d+ ?\(?(?:당|전|전전)?\)? ?기|당기|전기|전전기")
def yearfill(Z, text):
    """칸 이름이 '시장점유율'뿐이고 해는 그 윗줄에 있는 표(녹십자웰빙, 클리오): 원문에서 해를 찾아 붙여요"""
    L = None; w = lambda s: re.sub(r'[\s|]', '', s)
    for z in Z:
        if z.get('k') not in ('own', 'share') or not z.get('r') or any(YL.search(y) for y in z['y']): continue
        if L is None: L = [l.strip() for l in text.split('\n')]; LW_ = [w(l) for l in L]
        q = w(z['r'][0][4])[:70]; i = next((i for i, l in enumerate(LW_) if len(q) > 5 and l.startswith(q[:len(l)]) and len(l) > 5), -1); j = i
        while j > 0 and i - j < 14 and '|' in L[j - 1]:
            j -= 1; Y = [c.strip() for c in L[j].split('|') if YL.search(c) and len(c) < 34]
            if len(Y) == len(z['y']) and len(set(Y)) == len(Y): z['y'] = Y; break
    return Z
def tidy(z, c, me, fy, q, dec, subs, K):
    """→ None(뺌, 까닭은 z['why']) 또는 고친 z"""
    def no(w): z['why'] = w; return None
    T = z.get('t') or ''; J = hand().get(c, {}); key = sq(z.get('q') or (z['r'][0][4] if z.get('r') else '')); h = next((v for k, v in J.items() if k != '*' and (sq(k) in key or T and sq(k) in sq(T))), J.get('*', 0))
    if h is None and z['k'] in ('share', 'own', 'me'): return no('손으로 뺌')   # 경쟁사 이름은 그대로 둬요
    if z.get('mk'): z['hand'] = 1; h = z['mk']   # 점유율-손.json 의 '+': 원문을 보고 적은 것
    if z['k'] == 'me':
        m = re.search(rf"(?:약 ?|평균 ?)?(?:\d+(?:\.\d+)? ?[~∼-] ?)?{re.escape('%g' % z['v'])}(?:\.0)? ?%(?: ?(?:이상|내외|수준|정도|대(?=[ 를의로])|에 가까운|미만))?", z['q'])
        z['vs'] = z.get('vs') or (m[0].strip() if m else '')
        if re.search(r'고객사 내|미만', z['q'][max(0, (m or [0]) and m.start() - 30) if m else 0:(m.end() + 12) if m else 0]): return no('고객 안의 몫이거나 미만')
        Y = [int(y) for y in re.findall(r'20(\d\d)년', z['q'][:m.start()] if m else z['q'])][-1:] or [int(y) for y in re.findall(r'20(\d\d)년', z['q'])]   # 숫자 바로 앞의 해
        if Y and max(Y) < 23: return no('오래됨')
        z['yl'] = [f'{max(Y)}년'] if Y else []; z['mk'] = h or market(z['q']); z['auto'] = not h; return z if z['mk'] else no('시장 이름 모름')
    if z['k'] == 'say' and not z.get('pr'): siblings(z, me, K, z.pop('all', None) or {norm(n) for n in z['n']})
    if z['k'] not in ('share', 'own'): return z
    if re.search(r'투자 ?실적|상위 \d+개 (?:창업|투자)|MVNO 가입자 및 시장|시공 ?능력 ?평가순위|매출액 현황', T): return no('점유율이 아닌 표')
    z['r'] = [r for r in z['r'] if '미만' not in r[4]]
    R = [r for r in z['r'] if r[3] and any(v for v in r[3]) and not NOTR.search(sq(r[1])) and not any(v is not None and v > 100 for v in r[3])]
    if z['k'] == 'share' and len(R) < len(z['r']): R = [r for r in z['r'] if r[3] and any(v for v in r[3])]
    if z['k'] == 'share' and any(re.search(r'판매량|생산량|출하량|수량$', sq(r[1])) for r in R): R = [r for r in R if not re.search(r'판매량|생산량|출하량|수량$', sq(r[1]))]; [r.__setitem__(1, me) or r.__setitem__(0, 'me') for r in R if re.fullmatch(r'점유율', sq(r[1]))]; z['k'] = 'own' if len(R) == 1 else 'share'   # 금강공업: 한 줄은 판매량, 한 줄은 점유율
    if z['k'] == 'own':   # '아스콘 > 2025 (제17기)': 해가 줄마다 있는 표는 가장 새 해만
        ym = [re.search(r'^(.*?)(?: > )?(20\d\d)년? ?(?:\([^)]*\))?(?: > \d+위)?$', r[1]) for r in R]
        if R and all(ym): y1 = max(m[2] for m in ym); R = [[r[0], m[1].strip(' >'), *r[2:]] for r, m in zip(R, ym) if m[2] == y1]; z['y'] = [y1 + '년'] if len(R[0][3]) == 1 else z['y']
        last = lambda n: n.split(' > ')[-1]; F = [r for r in R if ANON.match(last(r[1])) or not mine(last(r[1]), me) and (K.why(last(r[1]))[:2] in ('co', 'la', 'de') or re.search(r'계열$|축협|㈜|\(주\)', last(r[1])))]; U = [r for r in R if mine(last(r[1]), me)]
        if F:
            Sb = [r for r in R if norm(last(r[1])) in subs or norm(last(r[1]))[:2] == norm(me)[:2]]
            if not U and not Sb: return no('다른 회사의 몫')
            if len(R) > 1:
                z['k'] = 'share'
                for r in R:
                    if ' > ' in r[1]: a = r[1].rsplit(' > ', 1); r[2], r[1] = a[0], a[1]
                    r[0] = 'me' if r in U else 'etc' if re.match('기 ?타', r[1]) else ''
        else:
            for r in R:
                if mine(last(r[1]), me) or re.fullmatch(r'(?:국내|당사|신세계|유효시장|SBS)?(?:시장)?점유율', sq(r[1])): r[1] = ' > '.join(r[1].split(' > ')[:-1])
    if z['k'] == 'own' and h and sum(not r[1] for r in R) == 1 and len(R) > 2 and not any(' > ' in r[1] for r in R):   # 정다운: 우리 회사 이름만 비고 나머지는 모두 다른 회사
        z['k'] = 'share'
        for r in R: r[0], r[1] = ('me', me) if not r[1] else ('etc' if re.match('기 ?타', r[1]) else '', r[1])
    if not R: return no('우리 몫이 아닌 줄뿐')
    if z['k'] == 'share':
        if not any(r[0] == 'me' for r in R):
            for r in R:
                if mine(r[1], me): r[0] = 'me'
        if not any(r[0] == 'me' for r in R) and not any(norm(r[1]) in subs or norm(r[1])[:2] == norm(me)[:2] for r in R): return no('우리 회사도 자회사도 없음')
        S = collections.defaultdict(float); E = set()
        for r in R: r[1] = me if re.fullmatch(r'당(?:사|행)?', r[1].strip()) else r[1]
        for r in R: S[r[2]] += r[3][0] or 0; E |= {r[2]} if r[0] == 'etc' or re.match('기 ?타', r[1]) else set()
        bad = {s for s, v in S.items() if v > 102 or s in E and v < 97.5}; R = [r for r in R if r[2] not in bad]
        if len(R) < 2: return no('합이 100이 아님')
    z['r'] = R; z['yl'] = years(z, fy, q, dec); Y = [int(m[1]) for y in z['yl'] for m in [re.match(r'(\d\d)년', y)] if m] or [int(y) for y in re.findall(r'20(\d\d)', T)]
    if Y and max(Y) < 23: return no('오래됨')
    if not z['yl'] and Y and len({len(r[3]) for r in R}) and len(z.get('y') or []) == 1: z['yl'] = [f'{max(Y)}년']
    if len(z['yl']) > 1:   # 해가 거꾸로 적힌 표
        o = sorted(range(len(z['yl'])), key=lambda i: (int(z['yl'][i][:2]), int((re.search(r' (\d+)', z['yl'][i]) or [0, 99])[1])), reverse=True)
        if o != list(range(len(o))) and all(len(r[3]) == len(o) for r in R):
            z['yl'] = [z['yl'][i] for i in o]; z['y'] = [z['y'][i] for i in o]
            for r in R: r[3] = [r[3][i] for i in o]
    while len(z['yl']) > 1 and all(r[3] and r[3][0] is None for r in R):   # 아직 오지 않은 칸
        z['yl'].pop(0); z['y'].pop(0); [r[3].pop(0) for r in R]
    z['y'], z['yl'] = z['y'][:3], z['yl'][:3]
    for r in R: r[3] = r[3][:3]
    full = all(r[2] for r in R) if z['k'] == 'share' else all(r[1] for r in R)   # 줄마다 품목 이름이 있으면 시장 이름을 따로 안 찾아요
    if h or h == '' or full: z['mk'] = h or ''
    else:
        lab = {r[2] for r in R} if z['k'] == 'share' else {r[1] for r in R}; g = GEO.search(T); z['mk'] = market(T); z['auto'] = True
        if not z['mk']: return no('시장 이름 모름')
    return z
SIB = re.compile(r'^.*(?:경우|분야에서는|계열사인|제조하는|생산하는|업체(?:로는|인|는)?|회사(?:로는|인|는)?|기업(?:으로는|인|은)?|경쟁사(?:로는|는|인)?|국내(?:에는|에서는)?) ')
def siblings(z, me, K, ALL):
    """경쟁사를 적은 마디에 이름 아는 상장사가 있는데 빠졌으면 채워요. 납품하는 곳을 적은 마디는 안 봐요"""
    N = ALL
    for m in re.split(r'(?<=며),? |(?<=고), ', re.sub(r'\([^)]*\)', '', z['q'])):
        if not re.search(r'경쟁 ?(?:사|업체|회사|기업|자|관계|하고|상대)', m) or re.search(r'납품|공급|고객|매출처|협력|매입|거래|인수|합병|자회사|비롯', m): continue
        for w in re.split(r', ?| 및 |·|/| ?와 | ?과 (?!경쟁)| 등[ 이의을과]', m):
            w = clean(SIB.sub('', re.sub(r'(?:과|와) 경쟁.*$| ?(?:이|가) ?있.*$| ?입니다.*$| 순으로.*$', '', w)).strip()); k = norm(w)
            if len(k) < 3 or k in N or norm(me).startswith(k) or k.startswith(norm(me)) or len(z['n']) >= 10 or K.why(w)[:3] != 'co:': continue
            z['n'].append(w); N.add(k)
def run(o, c, me, dec, subs, K, log=None):
    fy = int(str(o.get('y') or 2025)[:4]) - 2000
    for k in ('comp', 'comp3'):
        if not o.get(k): continue
        out = []; ALL = {norm(n) for z in o[k] if z['k'] == 'say' for n in z['n']}
        for z in o[k]:
            if z['k'] == 'say': z['all'] = ALL
            w = tidy(z, c, me, fy, k == 'comp3', dec, subs, K)
            z.pop('all', None)
            if w: out.append(w)
            elif log is not None: log.append((c, me, k, z))
        ky = lambda z: json.dumps([z['mk'], z.get('v')] if z['k'] == 'me' else [z['mk'], [r[1:4] for r in z['r'] if r[0] == 'me']], ensure_ascii=False)
        out = [z for i, z in enumerate(out) if z['k'] not in ('own', 'share', 'me') or ky(z) not in [ky(y) for y in out[:i] if y['k'] == z['k']]]   # 같은 말을 두 번 적은 것
        if out: o[k] = out
        else: del o[k]
    return o
