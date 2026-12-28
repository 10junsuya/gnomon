#!/usr/bin/env python3
"""사업보고서에서 읽은 생산, 매입, 고객을 Pro 화면이 쓰는 모양으로 묶어요. 회사마다 public/fact/<코드>.js 하나.
쓰기: python3 profact.py <보고서 폴더>   (make, buy, cust, deal.json.gz 는 이 폴더에 있어요)"""
from pronames import keys
import collections, difflib, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from procust import norm
import prorev
import promake, prothin, buyago, rowfix, prorate9, partyear
SUPDIV = re.compile(r'^(?:[가-힣A-Za-z]{1,8} ?)?(?:사업|사업부|사업부문|부문)$'); LEADP = re.compile(r'^\(?\d{1,3}(?:\.\d+)? ?%\)? ?(?=[가-힣A-Za-z])')   # 매입처 칸의 자기 부문 이름, 이름 앞에 붙은 앞 줄의 비율
def typo(B):
    """금액 ÷ 비중이 다른 줄들보다 꼭 열 배인 줄: 원문의 자릿수 오타(KG에코솔루션 CNSL 109,085). 금액은 비우고 비중만 둬요"""
    n = 0; G = collections.defaultdict(list)
    for b in B:
        if (b.get('a') or 0) > 0 and (b.get('p') or 0) > .5: G[b['g'], b.get('co') or ''].append(b)
    for v in G.values():
        for b in v:
            w = sorted(x['a'] / x['p'] for x in v if x is not b and x.get('a'))
            if not w: continue
            if not b.get('a'): continue
            k = b['a'] / b['p'] / w[len(w) // 2]; near = lambda t: abs(k / t - 1) < .04
            if (near(10) or near(.1)) and (len(v) > 2 or near(10) and abs(sum(x['p'] for x in v) - 100) < 1.5): b['a'] = None; b['x'] = 1; n += 1
    return n
from promake import when, whens, PLACE
PL = lambda s: s.replace('+', '플러스')
key = lambda z: re.sub(r'\W|공장|사업장|사업소|사업부문?|부문', '', re.sub(r'\((?:\*+\d*|주 ?\d*\)?|대수|수량|금액|단위[^)]*|천?톤|천?개|백만개|억개|천?대|EA|㎡|천㎡)\)', '', ''.join(re.sub(r'(?<=\S) ?등$', '', PL(a)) for a in z['t']))).lower()
FOOT = re.compile(r'\s?\((?:\*+\d*|주 ?\d*|대수)\)|\*+$')
G = lambda n: json.load(gzip.open(os.path.join(H, n + '.json.gz'), 'rt', encoding='utf-8'))
OUT = os.environ.get('FACT') or os.path.join(H, '..', 'public', 'fact')
def years(z, y):
    """칸 이름이 해마다 하나씩 줄어드는지 보고 해로 바꿔요. 아니면 첫 칸만"""
    H_ = [re.sub(r'\d{1,2}\.\d.*|~.*', '', h) for h in z['y']]; W = whens([a if when(a) else h for a, h in zip(H_, z['y'])]); v = z['v']
    if len(v) == 1: return {y: v[0]}
    out = {y: v[0]}
    for i in range(1, len(v)):
        if i >= len(W) or not W[i] or not W[0] or W[0] - W[i] != i: break
        out[y - i] = v[i]
    return out
UN = re.compile(r'(?:수량|금액)?[ :]*((?:천|백만|억|조|만|십억)? ?(?:개|대|원|톤|시트|미터|SQM|K ?ea|㎏|㎡|㎥|매|본|장|벌|켤레|병|캔|식|셋트|SET|EA|PCS|KG|kg|TON|ton|Ton|MT|M/T|M|m2?|㎞|KM|km|MWh|GWh|Wh|시간|HR|배치|정|L|ℓ|㎘|KL|kl))')
nn = lambda s: re.sub(r'\W|공장|사업장|사업부문?|부문|등|모두|^(?:제조업|전체|평균|총계|전사)$', '', PL(s)).lower()
TK = lambda s: {q for q in re.split(r'[^\w]+|(?<=장)(?=[가-힣])', re.sub(r'공장|사업장|부문|\(ton\)|\(ea\)', ' ', PL(s))) if q}
un_ = lambda s: re.sub(r'\W|(?<=백만)원$', '', s).lower()
def clashno(a, b):
    """'인천1공장'의 가동률을 '인천1,3공장'에 붙이지 않게: 공장 번호가 다르면 다른 줄"""
    f = lambda s: set(re.findall(r'\d+', ' '.join(re.findall(r'(?:\d+ ?[,/·~&] ?)*\d+ ?(?:공장|사업장|라인|호기)|제 ?\d+', s)))); return f(a) != f(b) and bool(f(a) and f(b))
def same(R, Y):
    """능력 표와 가동률 표에 똑같은 줄이 두 번 나오면 (이름만 짧게 적음) 더 자세한 줄 하나로"""
    Y_ = lambda r: any(r[m].get(Y) is not None for m in ('cap', 'out')); M = {}
    for k, a in R.items():   # 가동률만 따로 적은 표('원주공장(면류)')를 능력과 실적 줄('면류 > 원주공장')에 이어요. 낱말이 모두 들어 있는 줄이 딱 하나일 때만
        T = TK(a['t']) - {'모두'}
        if a['s'] or Y_(a) or a['rate'].get(Y) is None or not T: continue
        c = [j for j, b in R.items() if j != k and not b['s'] and Y_(b) and b['rate'].get(Y) is None and T <= TK(b['t']) and not clashno(a['t'], b['t'])]
        if len(c) == 1:   # 공장 이름만 적은 가동률은, 우리 셈과 맞거나 그 공장의 품목이 하나뿐일 때만
            b = R[c[0]]; cp, ou = b['cap'].get(Y), b['out'].get(Y); X = TK(b['t']) - T; top = b['t'].split(' > ')[0]
            fit = cp and ou is not None and abs(ou / cp * 100 - a['rate'][Y]) < 1.5; bare = lambda q: q is not b and Y_(q) and q['t'] != '모두' and q['t'].split(' > ')[0] == top and not PLACE.search(q['t'])
            if X and not fit and all(PLACE.search(w) or w.isdigit() for w in TK(a['t']) - {'모두'}) and (re.search(r'(?:^| > )기 ?타', b['t']) or any(bare(q) for q in R.values())): continue   # 공장 전체의 가동률을 그 공장의 한 품목에 붙이지 않게
            M.setdefault(c[0], []).append(k)
    for j, ks in M.items():
        if len(ks) == 1: a = R.pop(ks[0]); R[j]['rate'].update({y: v for y, v in a['rate'].items() if y not in R[j]['rate']}); R[j]['q'] += [q for q in a['q'] if q not in R[j]['q']]; R[j]['ok'] = max(R[j]['ok'], a['ok']); R[j].update({'h': a['h']} if a.get('h') else {}); R[j].pop('nr', 0)
    V = lambda r: {(m, a): v for m in ('cap', 'out', 'rate') for a, v in r[m].items() if v}
    ks = sorted(R, key=lambda k: len(V(R[k])))
    for i, k in enumerate(ks):
        a = R[k]; A = V(a); T = TK(a['t']) - {'모두'}
        if not A or a['s'] and not T and len(R) == 1: continue
        for j in ks[i + 1:]:
            b = R[j]; B = V(b); U = TK(b['t'])
            twin = set(A) <= set(B) and len({v for q, v in A.items() if q[0] != 'rate' and B[q] == v}) >= 3 and all(B[q] == v for q, v in A.items())
            if clashno(a['t'], b['t']): continue
            if not (T <= U or nn(a['t']) in nn(b['t']) or nn(b['t']) and nn(b['t']) in nn(a['t']) or a['t'] == '모두' or twin): continue
            if a['u'] and b['u'] and un_(a['u']) != un_(b['u']) and '%' not in a['u'] and sum(q[0] != 'rate' and B.get(q) == v for q, v in A.items()) < 3: continue
            both_ = [q for q in A if q in B]; ok = both_ and all(abs(A[q] - B[q]) <= (0 if q[0] != 'rate' else .55 if any(p[0] != 'rate' for p in both_) or T == U else .06) for q in both_)
            hard = [q for q in both_ if q[0] != 'rate']; only = all(q[0] == 'rate' for q in A)
            if not ok or not (len(hard) >= 1 and set(A) - set(B) <= {('rate', Y)} or only and len(both_) == len(A)): continue
            for q in set(A) - set(B): b[q[0]][q[1]] = A[q]
            if len(nn(a['t'])) > len(nn(b['t'])): b['t'] = a['t']
            b['q'] += [q for q in a['q'] if q not in b['q']]; del R[k]; break
JUNK = re.compile(r'\*[\d,]*|천|백만|[년연월]간|\(?[A-KN-Z]\)?|주 ?\d+|\*\d*|%|내용 ?참조|일 ?생산량|해당 ?단위|(?:별도|연결) ?기준|.*참[조고]')
TG = re.compile(r'\s*([^,()/]+?)\s*\(([^()]+)\)\s*')
def tagged(u, t):
    """'천CGRT(조선), 천TON(해양)'이나 '튜브 (meter), 피팅 (EA)'처럼 물건마다 적은 단위에서 이 줄의 것"""
    t = t + ['여객'] if re.search('국내선|국제선', ' '.join(t)) and '화물' not in ' '.join(t) else t
    u = re.sub(r',?\s*금액\s*\([^()]*\)', '', u or '').strip(); u = re.sub(r'^(?:생산)?\s*수량\s*:?\s*', '', u); m = re.fullmatch(r'\(([^()]{1,14})\)', u); u = m[1] if m else u
    W = [re.fullmatch(r'\s*([가-힣A-Za-z]{2,10}) +([^\s(]\S{0,7})\s*', p) for p in u.split(',')]   # '탱커 M/T, 기타 백만원'
    V = [re.fullmatch(r'\s*([^,]{2,24}?)\s*[-:]\s*([^\s\-(]{1,12}(?:\(%\))?)\s*', p) for p in u.split(',')]
    if len(V) > 1 and any(V) and V[-1] and all(v or re.fullmatch(r'\s*[가-힣A-Za-z]{2,10}\s*', p) for v, p in zip(V, u.split(','))):   # '지오그린/투수 - 장, PC - ㎥'
        nx = None; Q = []
        for v, p in reversed(list(zip(V, u.split(',')))): nx = v[2] if v else nx; Q.append((0, v[1] if v else p.strip(), nx))
        V = Q[::-1]
    F_ = [p.strip() for p in u.split(',')]
    if len(F_) in (4, 6) and all(re.fullmatch(r'[가-힣]{2,}', p) and not re.fullmatch(promake.U1, p) for p in F_[::2]) and all(re.fullmatch(promake.U1 + '|미터', p) for p in F_[1::2]): V = [(0, a, b) for a, b in zip(F_[::2], F_[1::2])]   # '필름/미터, 흡음재/개'
    if len(V) > 1 and all(V): W = V   # '인조대리석 - 장, 합성왁스 - ton'
    if len(W) > 1 and all(W) and not any(q[1] in ('백만', '천만', '십만') for q in W):
        T_ = ' '.join(t); hit = [q[2] for q in W if q[1] in T_]; return hit[0] if len(hit) == 1 else ''
    P = [p for p in re.split(r',(?![^()]*\))', u) if p.strip()]; M = [TG.fullmatch(p) for p in P]
    if len(P) < 2 or not all(M): return u
    f = lambda s: re.sub(r'\W', '', s).lower(); n = {f(w) for w in re.split(r'[\s,/·()>]+', ' '.join(t))} | {f(w) for w in t}
    for a, b in ((1, 2), (2, 1)):   # 단위(물건) 또는 물건(단위)
        H = [q[a].strip() for q in M if f(q[b]) and any(f(w) in n for w in re.split(r'[,/·]', q[b]) if len(f(w)) > 1)]
        if len(set(H)) == 1: return H[0]
    return u
HID = []   # 못 믿어 뺀 줄: [이름, 까닭]
def make(P, y, me=''):
    """이름이 같은 능력, 실적, 가동률을 한 줄로"""
    for z in P:
        if z.get('dbt') and any(v is not None for v in z['v']): HID.append([' > '.join(z['t']) or '모두', z['dbt']])
    P = [z for z in P if not z.get('dbt')]   # 어느 칸의 이름인지, 어느 설비의 값인지 모르는 줄은 안 써요
    for z in P: z['t'] = [sp(FOOT.sub('', a).strip()) for a in z['t']]; z['u'] = tagged(z['u'], z['t'] + [z.get('ent') or '']) if '(' in (z['u'] or '') or ', ' in (z['u'] or '') else z['u']; z['u'] = '' if JUNK.fullmatch((z['u'] or '').strip(': ')) and z['m'] != 'rate' else (z['u'] or '').lstrip(': ')
    A = lambda s: re.match(r'^(?:제 ?(\d+) ?기|(20\d\d) ?년도?)(?: ?\(.*\))?$', s.strip()); N = {int(m[1] or m[2]) for z in P for a in z['t'] for m in [A(a)] if m}
    if N:   # 줄 이름에 '제18기, 제17기'가 있는 표: 가장 새 기만
        P = [{**z, 't': [a for a in z['t'] if not A(a)]} for z in P if all(int(A(a)[1] or A(a)[2]) == max(q for q in N if (q > 1900) == bool(A(a)[2])) for a in z['t'] if A(a))]
    P = [z for z in P if not re.search(r'인원(?:\(명\))?$|(?:설비|기계) ?(?:수량|대수)$|(?:작업|근무|소요) ?(?:기간|일수|시간)|면적당 ?매출|[Rr]evenue|^매출액', ''.join(z['t'][-1:]))]
    P = [z for z in P if not (z['m'] in ('cap', 'out') and re.search(r'시간(?:\(.*\))?$', ''.join(z['t'][-1:])))]
    P = [z for z in P if z['t'] or z['m'] in ('hp', 'ha') or z.get('all') or z.get('ent')]   # 이름 없는 줄은 정말 전체의 합계일 때만 '모두'
    G_ = collections.defaultdict(set); [G_[z['ent'], z['m'], z['s']].add(z['v'][0]) for z in P if not z['t'] and not z.get('all') and z.get('ent') and z['m'] not in ('hp', 'ha')]
    P = [z for z in P if z['t'] or z.get('all') or z['m'] in ('hp', 'ha') or not (re.search(r'\d ?시간|산출 ?근거|지배 ?회사|종속 ?회사', z['ent']) or z['sum'] and (len(G_[z['ent'], z['m'], z['s']]) > 1 or re.fullmatch(r'\W*소 ?계\W*', z['lb'])))]   # 소제목 아래 합계가 여럿이면 그 가운데 하나를 회사나 부문의 것이라고 하지 않아요
    for z in P:
        if not z['t'] and not z.get('all') and z['m'] not in ('hp', 'ha'): z['t'] = [re.sub(r'^[-\s]+', '', z['ent'])]
    P = [z for z in P if not (len(z['t']) == 1 and re.fullmatch(r'.*(?:×|\d ?(?:시간|개월|일) ?[xX*]).*|산출 ?근거|(?:주요 ?)?(?:종속|자|연결) ?회사|공장|본사|사업장|제품|상품|품목|기타', z['t'][0]) and z['t'][0] == re.sub(r'^[-\s]+', '', z.get('ent') or ''))]
    TW = collections.defaultdict(set)   # 한 표에 이름이 같고 값이 다른 줄이 둘: 어느 것인지 몰라 둘 다 빼요
    for z in P:
        if z['m'] in ('cap', 'out', 'rate') and z['v'] and z['v'][0] and not z['sum']: TW[z.get('tb', 0), z['s'], z['m'], z['u'] + '/' + un_(z.get('ur') or ''), key(z)].add(z['v'][0])
    TT_ = {k[4] for k, v in TW.items() if len(v) > 1}
    HID.extend([k, '한 표에 이름이 같고 값이 다름'] for k in TT_)
    P = [z for z in P if key(z) not in TT_]
    V = collections.defaultdict(lambda: collections.defaultdict(set))   # 이름과 단위가 같은데 값이 다른 줄: 다른 회사나 다른 표의 것
    for z in P:
        if z['v'] and z['v'][0] and z['m'] in ('cap', 'out', 'rate') and key(z): V[key(z), z['m'], un_(z['u'])][z.get('ent') or '', z.get('tb', 0)].add(z['v'][0])
    clash = {}
    for (k, m, u), g in V.items():
        if m == 'rate' or len({v for q in g.values() for v in q}) < 2: continue
        e = collections.defaultdict(set); [e[a].update(v) for (a, _), v in g.items()]; clash[k] = max(clash.get(k, ''), 'tb' if any(len(v) > 1 for v in e.values()) else 'ent')
    for z in P:
        k0 = key(z); key0 = lambda _: k0; w = clash.get(k0)
        if w and z.get('ent') and z['ent'] not in ' '.join(z['t']): z['t'] = [z['ent']] + z['t']
        if w == 'tb':   # 회사 이름으로도 못 가르면 첫째 능력 표는 첫째 실적 표와, 둘째는 둘째와. 표 수가 다르면 짝짓지 않음
            TT = {m: sorted({t for (k, m2, u), g in V.items() if k == key0(z) and m2 == m for _, t in g}) for m in ('cap', 'out', 'rate')}; TT = {m: q for m, q in TT.items() if q}
            z['split'] = TT[z['m']].index(z['tb']) if z['m'] in TT and z.get('tb') in TT[z['m']] and len({len(q) for q in TT.values()}) == 1 else 1000 + z.get('tb', 0)
    WT = {}; has = {(key(z), z['m']) for z in P if z['s'] != '금액'}; R = collections.OrderedDict(); T = collections.OrderedDict()
    US = {b.strip() for z in P if ',' in (z['u'] or '') and z['m'] != 'rate' for b in z['u'].split(',') if UN.fullmatch(b.strip()) or re.fullmatch(r'[천백만억]*(?:CNY|USD|HUF|CGT|EUR|JPY|봉)', b.strip())}
    for z in P:
        if z['t'] and UN.fullmatch(z['t'][-1].strip()) and len(z['t']) > 1: z['u'] = z['t'][-1].strip() if z['m'] != 'rate' else z['u']; z['t'] = z['t'][:-1]   # 이름 끝에 붙은 단위 칸
        if len(z['t']) > 1 and UN.fullmatch(z['t'][0].strip()):   # 이름 앞에 붙은 단위 칸
            z['u'] = z['t'][0].strip() if z['m'] != 'rate' else z['u']; z['t'] = z['t'][1:]
        if len(z['t']) > 1 and re.fullmatch(r'[A-Zg]', z['t'][-1]) and (not z['u'] or z['m'] == 'rate'): z['u'] = z['t'][-1] if z['m'] != 'rate' else z['u']; z['t'] = z['t'][:-1]   # 정(T), 캡슐(C), 그램
        z['u'] = re.sub(r'^(?:생산량|수량|단위|금액|공급) ?-? ?', '', z['u'] or '')
        z['u'] = re.sub(r'^([천만억백]+) (?=[개대톤매본장]$)', r'\1', z['u'])
        m = next((q for q in (re.search(r'\(([^()]{1,12})\)\s*$', a) for a in z['t']) if q and UN.fullmatch(q[1].strip())), None)
        if m and z['m'] != 'rate': z['u'] = promake.thousand(m[1].strip(), z['u'] or '')
        q = [a for a in z['t'] if a.strip() in US]   # 단위를 여럿 적은 표: 이름에 붙은 단위가 이 줄의 단위
        if q and len(z['t']) > 1:
            z['t'] = [a for a in z['t'] if a not in q]
            if z['m'] != 'rate': z['u'] = q[0].strip()
        if z['s'] == '금액' and (key(z), z['m']) in has: continue
        t = ' > '.join(sp(FOOT.sub('', a).strip()) for a in z['t']) or '모두'
        if z['m'] in ('hp', 'ha'):
            r = T.setdefault(key(z), {'t': t, 'u': '', 'q': []}); r[z['m']] = z['v'][0]; r['u'] = z['u'] if z['u'] not in ('%',) else ''
            if z['q'] not in r['q']: r['q'].append(z['q'])
            continue
        ky = key(z) + (f"#{z['split']}" if z.get('split') is not None else '')
        if z['m'] != 'rate' and ky in R and z['u'] and R[ky]['u'] and ',' not in z['u'] + R[ky]['u'] and un_(z['u']) != un_(R[ky]['u']) and (R[ky]['cap'] or R[ky]['out']): ky += '|' + un_(z['u'])   # 이름은 같지만 단위가 다른 표
        if z['m'] == 'rate' and z.get('ur') and R.get(ky, {}).get('u') and un_(R[ky]['u']) != un_(z['ur']) and ky + '|' + un_(z['ur']) in R: ky += '|' + un_(z['ur'])
        r = R.setdefault(ky, {'t': t, 'u': '', 'cap': {}, 'out': {}, 'rate': {}, 'ok': 0, 'q': [], 's': int(z['sum'])})
        r['sc'] = (z.get('co') or ['', '']); r['own'] = int(r['sc'][0] == 'co')
        if len(t) > len(r['t']) and key(z): r['t'] = t
        for a, b in years(z, y).items():
            if b is not None:   # 여러 해를 나란히 적은 표가 산출 방법을 적은 한 해짜리 표보다 먼저
                k0 = (ky, z['m'], str(a)); w0 = sum(v is not None for v in z['v'])
                if str(a) not in r[z['m']] or w0 > WT.get(k0, 0) and WT.get(k0, 9) == 1: r[z['m']][str(a)] = b; WT[k0] = w0
        if z['m'] != 'rate' and z['u'] and not r['u']: r['u'] = z['u']
        r['ok'] = max(r['ok'], z['ok'])
        if z['q'] not in r['q']: r['q'].append(z['q'])
    for k, h in T.items():   # 시간으로 잰 가동률
        if h.get('hp') and h.get('ha'):
            r = R.get(k); rt = r and r['rate'].get(str(y))
            if r and rt and abs(h['ha'] / h['hp'] * 100 - rt) < 1: r['h'] = [h['ha'], h['hp']]; r['q'] += [q for q in h['q'] if q not in r['q']]
    if '' in R:   # 이름 없는 합계 줄: 다른 표의 합계가 한 줄에 섞였으면 못 믿어요
        N = [z for z in P if not key(z) and z['m'] in ('cap', 'out') and z['v'] and z['v'][0]]; v = collections.defaultdict(set); [v[z['m']].add(z['v'][0]) for z in N]
        if any(len(q) > 1 for q in v.values()) or len({re.sub(r'\W', '', z['u']).lower() for z in N if z['u']}) > 1: del R['']
    for r in R.values():   # 회사가 따로 적은 가동률과 우리 셈이 어긋나면 우리 셈은 안 보여 줘요
        Y = str(y); a = nn(r['t'])
        if r['cap'] or r['out'] or r['rate'].get(Y) is None: continue
        S = [q for k, q in R.items() if q is not r and not q['rate'] and q['cap'].get(Y) and q['out'].get(Y) is not None and (a == nn(q['t']) or a and nn(q['t']) and (a in nn(q['t']) or nn(q['t']) in a))]
        for u in {q['u'] for q in S}:
            g = [q for q in S if q['u'] == u]; v = sum(q['out'][Y] for q in g) / sum(q['cap'][Y] for q in g) * 100
            if abs(v - r['rate'][Y]) > 3:
                for q in g: q['nr'] = 1
    same(R, str(y))
    L = [r for r in R.values() if any((v or m == 'rate' and v is not None) and int(a) > (y - 1 if m == 'cap' else y - 3) for m in ('cap', 'out', 'rate') for a, v in r[m].items())]
    for r in L:
        r['u'] = re.sub(r'\s*[,/]\s*금액\s*$', '', (r['u'] or '').lstrip(':;=,/ -'))
        if JUNK.fullmatch(r['u'] or '') or re.search(r'[가-힣]{2,}\s*\([^)]*$', r['u'] or ''): r['u'] = ''   # 산식 기호(A ÷ B)나 주석 번호는 단위가 아님
        elif (r['u'] or '').startswith('(') and ')' not in r['u']: r['u'] = r['u'][1:]
        c, o = r['cap'].get(str(y)), r['out'].get(str(y))
        rt = r['rate'].get(str(y))
        if c and o and (o / c > 3 and rt is None or rt and not 1 / 20 < o / c * 100 / rt < 3): r['cap'] = {}   # 하루치 능력이나 단위가 다른 능력: 나란히 두면 오해해서 뺌
    for r in L:   # 항공사의 '실적 ÷ 공급'은 가동률이 아니라 탑승률이에요
        if re.search(r'[석톤] ?(?:km|㎞)|인 ?(?:km|㎞)|항공 ?운송', (r['u'] or '') + r['t']): r['nr'] = 1
    L = same2(tidy(L), str(y))
    L = whose(L, str(y), me)
    L = halves(L)
    for r in L: r['t'] = ' > '.join(short(q) for q in r['t'].split(' > '))
    L = [r for r in L if not re.fullmatch(r'(?:.* > )?(?:소|합|총) ?계', r['t']) and not any(len(q) > 70 for q in r['t'].split(' > '))]
    for r in L: r.pop('sc', 0); r.pop('own', 0)
    return [r for r in L if not r['s'] or len(L) != 2 or all(q['s'] for q in L)]   # 줄이 하나뿐이고 합계도 같은 값이면 그 줄
BULLET = re.compile(r'^(?:[-·ㆍ○●◦□■*]+\s*|\(?\d{1,2}[.,)]\s*(?=[가-힣A-Za-z])|[①-⑳]\s*)')
def short(q):
    """회사나 품목을 쉼표로 길게 늘어놓은 이름은 앞의 것과 '외 N'으로 줄여요. 예전에는 70자를 넘으면 줄을 통째로 버려 가장 큰 사업(코오롱인더 산업자재군)이 말없이 빠졌어요"""
    if len(q) <= 70: return q
    P = [w.strip() for w in re.split(r'[,/](?![^()]*\))(?!\s*(?:LTD|Ltd|INC|Inc|LLC)\b)', q) if w.strip()]
    if len(P) < 3 or re.search(r'습니다|[가-힣]다\.', q): return q
    k = 1
    while k < len(P) and len(', '.join(P[:k + 1])) <= 34: k += 1
    return ', '.join(P[:k]) + (f' 외 {len(P) - k}' if k < len(P) else '')
def tidy(L):
    """줄 이름의 '1. 여객', '- 국내선' 의 번호와 줄표를 떼고, 나란한 품목인데 윗줄 품목이 부모로 붙은 이름을 풀어요"""
    for r in L: r['t'] = ' > '.join(BULLET.sub('', p.strip()) or p for p in r['t'].split(' > '))
    z = lambda v: BULLET.sub('', re.sub(r'\s+', ' ', v).strip()); far = lambda q, w: (lambda c: [len(c) - i for i, v in enumerate(c) if z(v) == w])([v for v in q.split('|')])
    N = {r['t']: r for r in L}
    for r in L:
        p = r['t'].split(' > ')
        if len(p) < 2: continue
        A = N.get(' > '.join(p[:-1]))
        if not A or A is r or A['s'] or p[-2] == '기타' or re.search(r'공장|국내|해외|한국|중국|베트남|미국|인도|본사|캠퍼스', p[-1]): continue
        # 원문 줄에서 두 이름이 오른쪽 끝에서 같은 거리에 있으면 같은 칸의 나란한 품목이에요. 부문 이름이 품목 이름과 같은 줄(임플란트 | 임플란트)은 빼요
        if any(len(x) == 1 and x == y for qa in A['q'] for qr in r['q'] for x, y in [(far(qa, p[-2]), far(qr, p[-1]))]) and not any(len(far(q, p[-2])) for q in r['q']): r['t0'] = ' > '.join(p[:-2] + p[-1:])
    for r in L:
        if r.get('t0'): r['t'] = r.pop('t0')
    return L
def same2(L, Y):
    """이름과 단위가 같은데 값이 다른 줄: 보는 사람이 가를 수 없어요. 가동률 검산이 맞는 줄이 하나면 그것만, 아니면 어긋나는 값을 모두 빼요"""
    g = collections.defaultdict(list); [g[re.sub(r'\s', '', r['t'].lower()), un_(r['u'] or '')].append(r) for r in L]
    for v in g.values():
        if len(v) < 2: continue
        for m in ('cap', 'out', 'rate'):
            w = [r for r in v if r[m].get(Y) is not None]
            if len({r[m][Y] for r in w}) < 2: continue
            good = [r for r in w if r['cap'].get(Y) and r['out'].get(Y) is not None and r['rate'].get(Y) and abs(r['out'][Y] / r['cap'][Y] * 100 - r['rate'][Y]) < .6]
            for r in w:
                if len(good) != 1 or r is not good[0]: r[m] = {}; r['bad'] = 1; HID.append([r['t'], '이름이 같은데 값이 다른 줄이 둘'])
    return [r for r in L if not r.pop('bad', 0) or any(r[m].get(Y) for m in ('cap', 'out', 'rate'))]
def whose(L, Y, me):
    """자회사 표에 같은 이름이 있고 값이 다른데 어느 회사 것인지 안 적힌 줄: 이 회사 표인 줄 알면 이 회사 이름을 붙이고, 모르면 빼요"""
    f = lambda s: re.sub(r'\s', '', s).lower(); out = []
    for b in L:
        sc = b.pop('sc', ['', '']); hit = [a for a in L if a is not b and f(a['t']).endswith('>' + f(b['t'])) and any(a[m].get(Y) is not None and b[m].get(Y) is not None and a[m][Y] != b[m][Y] for m in ('cap', 'out', 'rate'))]
        if hit and any(re.search(r'㈜|\(주\)|주식회사|유한공사|Ltd|Inc|LLC', q['t'].split(' > ')[0]) or q.get('own') for q in hit):
            if sc[0] == 'self': b['t'] = (sc[1] or me) + ' > ' + b['t']
            else: HID.append([b['t'], '어느 회사의 줄인지 모름']); continue
        out.append(b)
    return out
def halves(L):
    """능력만 있는 줄과 실적만 있는 줄이 이름이 같거나 앞에 회사나 부문만 더 붙었으면 한 줄로. 짝이 딱 하나이고 겹치는 값이 없을 때만"""
    f = lambda s: re.sub(r'\s', '', s).lower(); has = lambda r: {m for m in ('cap', 'out', 'rate') if r[m]}
    ok = lambda a, b: a is not b and a['t'] != '모두' and b['t'] != '모두' and (f(a['t']) == f(b['t']) or b['t'].count(' > ') and f(a['t']).endswith(f('>' + b['t']))) and (not a['u'] or not b['u'] or un_(a['u']) == un_(b['u']))
    for b in list(L):
        c = [a for a in L if ok(a, b)]
        if len(c) != 1 or has(c[0]) & has(b) or sum(ok(c[0], q) for q in L) != 1: continue
        a = c[0]; cp, ou = ((a[m] or b[m]) for m in ('cap', 'out')); Y = max([*cp, *ou], default=''); rt = (a['rate'] or b['rate']).get(Y)
        if cp.get(Y) and ou.get(Y) and (ou[Y] / cp[Y] > 3 or rt and abs(ou[Y] / cp[Y] * 100 - rt) > 15): continue
        for m in has(b): a[m] = b[m]
        a['u'] = a['u'] or b['u']; a['q'] += [q for q in b['q'] if q not in a['q']]; a['ok'] = max(a['ok'], b['ok']); a.update({'h': b['h']} if b.get('h') and not a.get('h') else {}); L.remove(b)
    return L
FIXED = collections.Counter()
def once(D):
    """이름, 금액, 날짜가 모두 같은 계약을 두 번 공시한 것은 한 번만"""
    S = set(); return [d for d in D if not d[1] or not ((d[0], d[1], d[2], d[3]) in S or S.add((d[0], d[1], d[2], d[3])))]
def older(L):
    """고친 공시를 새 계약으로 또 세지 않게: 같은 계약의 앞 공시 번호들. 이름이 같고 ① 체결일이 같고 시작일이 같거나 한쪽이 빈 것
    ② 체결일은 달라도 시작일이 같고 한 해 넘게 전인 것(해마다 늘려 온 계약). 상대가 다르면 금액까지 같을 때만. 같은 날 나온 공시는 서로 다른 계약이에요"""
    z = lambda s: re.sub(r'\W', '', s or '').lower(); day = lambda s: int(s[:4]) * 365 + int(s[4:6]) * 30 + int(s[6:8]); last = lambda d: max([h[0] for h in d.get('hist') or []] + [d['date']])
    W = lambda d: keys(re.sub(r'\([^)]*\)', '', d.get('who') or '')) if d.get('who') else set(); D = sorted([d for d in L if d['kind'] == 'order' and not d.get('cut') and d.get('name')], key=lambda d: (last(d), d['date'], d['no'])); out = {}
    def one(a, b):
        if z(a['name']) != z(b['name']) or a['date'] == b['date'] or a.get('amt') and b.get('amt') and not .4 < a['amt'] / b['amt'] < 2.5: return False
        g, t = (a.get(k) and a.get(k) == b.get(k) for k in ('sign', 'start')); eq = a.get('amt') and a['amt'] == b.get('amt')
        if not (set(W(a)) & set(W(b)) or not a.get('who') and not b.get('who') and eq or eq and g): return False
        return bool(g and (t or not a.get('start') or not b.get('start') or eq) or t and b.get('sign') and day(b['sign']) - day(b['start']) > 365)
    for i, a in enumerate(D):
        c = [b for b in D[i + 1:] if one(a, b)]
        if not c: continue
        m = [b for b in c if b.get('end') == a.get('end')]; T = [d for d in D if d is not a and d['date'] == a['date'] and z(d['name']) == z(a['name']) and any(one(d, b) for b in c)]
        if T and not m: continue   # 한날 맺은 쌍둥이 계약이면 끝나는 날까지 같은 것끼리만
        out[a['no']] = (m or c)[-1]['no']
    return out
def byhand(R, E, key):
    """사람이 원문을 읽고 고친 줄(생산-고침.json). 원문 줄(q)이 글자 그대로 있을 때만 걸려서, 새 보고서가 오면 저절로 꺼져요. → 감춘 줄 이름"""
    w = lambda v: re.sub(r'\s+', ' ', v).strip(); out = []
    for i, e in enumerate(E):
        for r in [r for r in R if r[key] == e.get('t', r[key]) and any(w(q) == w(e['q']) for q in (r['q'] if isinstance(r['q'], list) else [r['q']])) and e.get('u', r.get('u')) == r.get('u')]:
            FIXED[id(e)] += 1
            if e.get('hide'): R.remove(r); out.append(r[key]); continue
            for m in e.get('del', []): r[m] = {} if isinstance(r.get(m), dict) else None
            r.update(e.get('to', {})); r['fx'] = 1
    return out
def part(B, name):
    """합계를 다 못 채운 표: [이름, 읽은 비율 %]. 화면은 '일부만 읽었어요'라고 적어요. 5% 아래는 단위가 섞인 표일 때가 많아 비율은 None"""
    out = {}
    for z in B:
        if z.get('cs') == 'part': out.setdefault((z['tb'], z.get('m', '')), [name(z), z['cv'] if z['cv'] >= 5 else None])
    return list(out.values())[:8]
def partbuy(b):
    """매입 표에서 놓친 것. → (딱지, 가장 큰 재료를 말해도 되나). 못 읽은 줄이 있으면 딱지를 붙이고, 그 줄이 읽은 것보다 클 수 있으면 '가장 큰'이라고 말하지 않아요"""
    B = b['b']; P = part(B, lambda z: z['g'] or z['i']); T = {}; big = 0; top = max([z['a'] * W1.get(z['un'], 0) for z in B if z['a']] or [0])
    for z in B:
        if z.get('lost') and z['tb'] not in T:
            T[z['tb']] = 1; A = [a * W1.get(z['un'], 0) if a else None for _, a in z['lost']]
            if not any(q[0] == (z['g'] or z['i']) for q in P): P.append([z['g'] or z['i'], z['cv'] if z.get('cs') == 'part' and z['cv'] >= 5 else None])
            big |= any(a is None or a > top * .8 for a in A)
    big |= any(q[1] is not None and q[1] < 60 for q in P)   # 적힌 합계의 절반 남짓만 읽은 표
    for l, _ in b.get('lost') or []: P.append([l[-40:], None]); big = 1
    return P[:8], int(big)
W1 = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1, '조원': 1e4}
sp = lambda s: re.sub(r'^[가-힣](?: [가-힣])+$', lambda m: m[0].replace(' ', ''), s or '')   # '기 타' → '기타'
def within(R):
    """비중이 어디 안의 몫인가. 표를 다 더해 100%면 '전체', 100%를 넘으면 묶음(g)이나 갈래(k)마다 100%가 되는 쪽. 못 가리면 안 적어요"""
    T = collections.defaultdict(list); [T[r['tb']].append(r) for r in R if r['p'] is not None]
    for v in T.values():
        s = sum(r['p'] for r in v); ok = lambda q: sum(r['p'] for r in q) <= 101.6
        if s <= 101.6:
            if s >= 98.4:
                g = {r['g'] for r in v}; one = len(T) == 1 and all(r['p'] is not None for r in R)
                for r in v: r['pb'] = '전체' if one else r['g'] if len(g) == 1 and r['g'] else r.get('co', '') if len({q.get('co', '') for q in v}) == 1 else ''
            continue
        for key, name in ((lambda r: r['g'], lambda r: r['g']), (lambda r: (r['g'], r['k']), lambda r: r['k']), (lambda r: r['k'], lambda r: r['k']), (lambda r: r.get('co', ''), lambda r: r.get('co', ''))):
            G = collections.defaultdict(list); [G[key(r)].append(r) for r in v]
            if len(G) > 1 and all(ok(q) for q in G.values()) and all(name(r) for r in v) and sum(sum(r['p'] for r in q) >= 98.4 for q in G.values()) * 2 >= len(G):
                for r in v: r['pb'] = name(r)
                break
    for r in R:
        if not r.get('pb'): r.pop('pb', 0)
def apart(R):
    """이름, 묶음, 쓰는 곳이 모두 같은데 금액이 다른 줄에 가려 주는 말(d)을 붙여요: 매입유형, 표 위의 소제목(사업부, 자회사), 윗줄 칸, 줄 끝의 말 차례. 못 가리면 몇째 줄인지"""
    G = collections.defaultdict(list); s_ = lambda t: re.sub(r'\s', '', t or ''); Y = lambda t: (lambda m: int(m[1]) if m else 0)(re.search(r'(20\d\d) ?(?:년|연도|\()', t or '')); bad = set(); n = 0
    for b in R:   # 품목 이름 자리에 '금액(천원)', '수입(원)'이 온 줄: 품목은 윗줄에서 이어진 칸
        m = re.fullmatch(r'(금액|수입|국내|내수) ?\((?:천|백만)?원\)', b['i']); u = [q for q in (b.get('ar') or ['', []])[1] if not re.fullmatch(r'(?:원|부|부자|원자)?재료|상품|제품', re.sub(r'\s', '', q))]
        if m and u: b['i'] = u[-1] + ('' if m[1] == '금액' else f' ({m[1]})')
    for b in R: G[s_(b['i']), s_(b['g']), s_(b.get('use')).strip('-')].append(b)
    for v in G.values():
        if len(v) < 2 or len({(b.get('a'), b.get('a0'), b.get('p')) for b in v}) < 2: continue
        for b in v:   # 같은 것을 비중만, 또는 외화로 한 번 더 적은 표
            if b.get('a') is None and b.get('p') is not None and not b['s'] and any(c is not b and c.get('a') is not None and c.get('p') is not None and abs(c['p'] - b['p']) < .15 for c in v): bad.add(id(b))
        v = [b for b in v if id(b) not in bad]; A = [b.get('ar') or ['', [], []] for b in v]; ys = [Y(' '.join(a[1] + a[2])) for a in A]
        if all(ys) and len(set(ys)) > 1: bad.update(id(b) for b, y in zip(v, ys) if y < max(ys)); v = [b for b, y in zip(v, ys) if y == max(ys)]; A = [b['ar'] for b in v]   # 지난해 줄
        if len(v) < 2: continue
        C = [[b.get('k') or '' for b in v], [a[0] for a in A], *[[a[1][k] if k < len(a[1]) else '' for a in A] for k in range(3)], *[[(lambda W: W[min(k, 0)] if W else '')([q for q in a[2] if s_(q) and s_(q) not in s_(b['i'] + b['g'] + (b.get('use') or '') + (b.get('k') or '')) and not any(s_(n) in s_(q) or s_(q) in s_(n) for n, _ in b['s'])]) for a, b in zip(A, v)] for k in (1, -1)]]; C = [[re.sub(r'\s+', ' ', q).strip() for q in c] for c in C]
        num_ = lambda c: len(set(c)); C = [c for c in C if num_(c) > 1]; best = next((c for c in C if num_(c) == len(v)), None)
        if not best and len(C) > 1: best = next((z for z in ([', '.join(q for q in w if q) for w in zip(a, b)] for i, a in enumerate(C) for b in C[i + 1:]) if num_(z) == len(v)), None)
        if not best:   # 매입처 칸이 따로 있어 그 이름으로 가려지면 말을 붙이지 않아요. 매입처로 못 알아본 이름이 원문 줄에 있으면 그 글을 붙이고, 그래도 없으면 비워 둬요 ('같은 이름 4번째'는 아무것도 말해 주지 않아요)
            f_ = lambda b: next((q for q in (re.sub(r'\s+', ' ', z).strip() for z in b['q'].split(' // ')[0].split(' | ')) if 2 <= len(q) <= 34 and re.search(r'[가-힣A-Za-z一-龥]{2}', q) and not re.search(r'\d,\d{3}|결제|현금|어음|외상|^(?:국 ?내|수 ?입|해외|내수|없음|부|무|기 ?타|NO|YES)$|\d+일', q) and s_(q) not in s_(b['i'] + b['g'] + (b.get('use') or '') + (b.get('k') or '') + (b.get('co') or '')) and s_(b['i'].split(' (')[0]) not in s_(q)), '')
            F_ = [f_(b) for b in v]; best = [''] * len(v) if len({tuple(x[0] for x in b['s']) for b in v}) == len(v) else [x if x and F_.count(x) == 1 and not any(s_(x) in s_(y[0]) or s_(y[0]) in s_(x) for y in b['s']) else '' for x, b in zip(F_, v)]
        for b, d in zip(v, best):
            if d and s_(d) not in s_(b['i']): b['d'] = d; n += 1
    R[:] = [b for b in R if id(b) not in bad]
    for b in R: b.pop('ar', 0)
    return n
MASK = re.compile(r'(?:, | \(| > )((?:[A-Z]{1,2} ?사|[A-Z]\d{1,2})(?: ?[외등])?)(?: ?\(주 ?\d+\))?\)?$')
def masked(out):
    """매입처를 'A1', 'B사'처럼 가리고 매입처마다 한 줄씩 적은 표: 품목마다 한 줄로 더해요. 가린 이름은 품목 이름이 아니에요"""
    G = collections.OrderedDict(); O = []
    for r in out:
        m = MASK.search(r['i']) if not r['s'] else None; whole = re.fullmatch(r'([A-Z] ?사)(?: ?[외등])?', r['i']) if not r['s'] and not m else None; o = re.search(r' \((?:국내|수입|내수|해외)\)$', r['i'])
        if not m and not whole and o: m = MASK.search(r['i'][:o.start()]) if not r['s'] else None
        if not m and not whole: O.append(r); continue
        i = (r['i'][:m.start()].strip() if m else re.sub(r'\s', '', r['k']) or '원재료') + (o[0] if o and m else ''); k = (r['tb'], r['g'], r['k'], i, r['use'], r.get('u'), 'a' in r)
        if k not in G: G[k] = {**r, 'i': i, 'mk': 0, '_p': [], '_c': []}; O.append(G[k])
        e = G[k]; e['_c'].append((m or whole)[1]); e['_p'].append(r); e['mk'] += 1
    for e in G.values():
        P = e.pop('_p'); C = e.pop('_c')
        if len(C) < 3 and all(re.fullmatch(r'[A-Z]\d{1,2}', c) for c in C):   # 'M01' 처럼 재료 이름일 수 있음
            j = O.index(e); O[j:j + 1] = P; continue
        for f in ('a', 'a0', 'w'):
            if f in e: e[f] = round(sum(r.get(f) or 0 for r in P), 4)
        e['p'] = round(sum(r['p'] for r in P), 2) if all(r['p'] is not None for r in P) else None; e['mk'] = [len(set(C)), C[0]]; e['q'] = ' // '.join(r['q'] for r in P)[:1800]; e['ok'] = min(r['ok'] for r in P)
    return O
def buy(B):
    out = []; seen = set()
    WH = re.compile(r'(?:국내|해외|수입|국외) ?매입'); IT = {z['tb'] for z in B if not WH.fullmatch(z['i'])}   # 같은 매입을 산 곳(국내매입, 수입)으로만 다시 나눈 표는 품목 표가 따로 있으면 빼요
    if any(z['a'] for z in B if z['tb'] in IT and not re.match(r'기 ?타|전체', z['i'])): B = [z for z in B if z['tb'] in IT]
    for z in B:
        k = (z['tb'], z['g'], z['k'], z['i'], z.get('o'), z['u'], z['a'], z['p'], tuple(z['s']))
        if k in seen: continue   # 표에 똑같이 두 번 적힌 줄
        seen.add(k)
        if re.search(r'단 ?가|사용 ?량|환율|수량$|원/', z['i']) or z['i'].strip() == '등': continue
        z['i'] = re.sub(r'^제 ?\d+ ?기 ?(?:\(\d{4}년?\))?, ?(?=\S)', '', z['i']); z['g'] = re.sub(r'^\d{4}년 ?\(제? ?\d+ ?기\),? ?', '', z['g'])
        won = W1.get(z['un'].replace(' ', '')); a = z['a']
        r = {'g': ', '.join(sp(q) for q in z['g'].split(', ')) if z['g'] != z['i'] else '', 'k': sp(z['k']) if z['k'] != z['i'] and not re.fullmatch(r'국 ?내|수 ?입|해 ?외|내 ?수|외 ?자', z['k']) else '', 'i': sp(z['i']) + (f" ({z['o']})" if z.get('o') and z['o'] not in z['i'] else ''), 'use': z['u'], 'p': z['p'], 'ok': z['ok'], 'q': z['q'], 's': [[n, c] for n, c in zip(z['s'], z['c'])], 'tb': z['tb'], 'ar': z.get('ar'), **({'co': z['co']} if z.get('co') else {})}
        if z.get('m') and r['s']: r['m'] = 1
        if z.get('fu') and won: r['fu'] = 1   # 천원이라고 적고 원으로 쓴 표
        if a is not None:
            if won: r['a'] = round(a * won, 4)
            elif z['un'] == '?': r['x'] = 1   # 단위를 믿을 수 없음
            else:
                r['a0'], r['u'] = a, z['un']; q = re.fullmatch(r'(천|백만|만|억)?(?:US\$|USD|미?달러|(유로|EUR)|(엔|JPY))', z['un'])
                if q: r['w'] = round(a * {'천': 1e3, '백만': 1e6, '만': 1e4, '억': 1e8}.get(q[1], 1) * (1600 if q[2] else 9 if q[3] else 1400) / 1e8, 1)   # 큰 차례로 세울 때만 쓰는 어림. 화면에는 안 보여요
        if r.get('a') == 0 and not r['p'] and not r['s']: continue
        out.append(r)
    for r in out:   # '부재료 | 약품 외 | 222,075': 품목 칸 자리에 갈래가 온 줄. 품목은 그 옆 칸
        m = re.fullmatch(r'(원 ?재 ?료|부 ?재 ?료|부 ?자 ?재|원 ?부 ?재 ?료|원 ?자 ?재|원 ?부 ?자 ?재|상 ?품|제 ?품|반제품|저장품)((?: \((?:국내|수입|내수|해외)\))?)', r['i'])
        if m and r['use'].strip('- ') and re.sub(r'\s', '', r['k']) != re.sub(r'\s', '', m[1]) and re.search(re.escape(m[1]) + r'\s*\|\s*' + re.escape(r['use']), r['q'].replace('  ', ' ')) and not re.search(r'(?:용|생산|제작|제조|판매|가공|조립|유통|매출|소재|장비|LAY UP|기타)(?: ?등)?$|절단|^매 ?출|부품$', r['use']): r['k'], r['i'], r['use'] = re.sub(r'\s', '', m[1]), sp(r['use']) + m[2], ''
    for r in out:   # 묶음에 이미 있는 회사 이름이 품목 뒤에도 붙은 것
        for q in r['g'].split(', '):
            if q and r['i'].endswith(', ' + q): r['i'] = r['i'][:-len(q) - 2]
    N = {(r['g'], r['i']) for r in out}
    for r in out:   # 'IC > 기구물'인데 IC 줄이 따로 있으면 나란한 품목, '원재료 > 강판'의 앞은 갈래, '센서 > 수입(원)'의 뒤는 산 곳
        a, _, b = r['i'].partition(' > ')
        if not b: continue
        m = re.match(r'(국 ?내|수 ?입|해 ?외)\s*\(', b)
        if m: r['i'] = f"{a} ({m[1].replace(' ', '')})"
        elif re.fullmatch(r'원 ?재 ?료|부 ?재 ?료|원 ?부 ?재 ?료|상 ?품|제 ?품|반제품|저장품|외주 ?가공비?|원자재|부자재', a): r['k'], r['i'] = a, b
        elif (r['g'], a) in N: r['i'] = b
    out = masked(out); within(out)
    for r in out: r.pop('tb')
    D = collections.defaultdict(list); [D[(r['g'], r['i'], r['use'])].append(r) for r in out]
    for v in D.values():   # 이름과 용도가 같고 갈래(원재료, 부재료)만 다르면 갈래를 붙여요
        if len({r['k'] for r in v}) > 1 and v[0]['use']:
            for r in v: r['i'] += f" ({r['k']})" if r['k'] and r['k'] not in r['i'] else ''
    return out
SHORT = [('에이치디씨', 'HDC'), ('에이치디', 'HD'), ('에이치엘', 'HL'), ('디엘', 'DL'), ('엘에스', 'LS'), ('에스케이', 'SK'), ('케이씨', 'KC'), ('엘지', 'LG'), ('씨제이', 'CJ'), ('지에스', 'GS')]
def sub(n, me=''):
    """자회사가 맺은 계약이면 그 자회사 이름. 법인 표시를 떼고 한글로 적은 영문은 흔히 쓰는 꼴로"""
    n = re.sub(r'\s+', ' ', re.sub(r'\(주\)|㈜|주식회사|\(유\)|유한회사', ' ', n or '')).strip(' ,')
    for a, b in SHORT:
        if n.startswith(a): n = b + n[len(a):]; break
    return '' if n in ('', '-') or n.replace(' ', '') == me.replace(' ', '') else n[:40]
def known(R):
    """같은 비중이 두 자리에 적혔고 한쪽만 분모를 알면 그쪽 것을 써요"""
    K = {a[1]: a[4] for a in R if a[1] is not None and a[4] != '모름'}
    return [[a[0], a[1], a[3]] + ([K.get(a[1], a[4]), a[5]] if a[1] is not None else []) for a in R]
def akey(n):
    """같은 상대를 다르게 적은 이름을 하나로: '대한민국 방위사업청'과 '방위사업청', '에스케이하이닉스㈜'와 'SK하이닉스' """
    k = re.sub(r'\([^)]*\)|㈜|주식회사|유한회사|^대한민국 ', '', n); k = re.sub(r"[\s.,·\-&']", '', k).lower()
    k = k.replace('에프앤비', 'fb')
    for a, b in (('에스케이', 'sk'), ('엘지', 'lg'), ('지에스', 'gs'), ('에이치디', 'hd'), ('씨제이', 'cj'), ('현대기아자동차그룹', '현대자동차그룹'), ('현대기아차그룹', '현대자동차그룹')): k = re.sub('^' + a, b, k)
    return {'현대차': '현대자동차', '기아자동차': '기아'}.get(k, k) or n
WHOM = re.compile(r'(?:[A-Z○●*]{1,2}|[가나다라마바사아차카타파하]) ?(?:사|社|업체|고객사?|거래처)(?: ?[등외])?|(?:고객사?|거래처|매출처) ?[A-Z\d]')
def whom(R):
    """고객 칸('D사 등')을 품목 이름으로 읽은 매출 줄: 같은 줄의 다른 칸에 품목 글이 있으면 그것을, 없으면 묶음의 마지막 이름을 쓰고 고객은 괄호에 적어요"""
    k = 0; s_ = lambda t: re.sub(r'\s', '', t or '')
    for r in R:
        if not WHOM.fullmatch(r[1]): continue
        C = [c.strip() for c in r[6].split(' // ')[0].split(' | ')]; g = [x.strip() for x in r[0].split(',')]
        c = next((c for c in C if 2 <= len(c) <= 40 and re.search(r'[가-힣A-Za-z]{2}', c) and not re.search(r'\d,\d{3}|\d %|^(?:국 ?내|수 ?출|내 ?수|해외|제 ?품|상 ?품|용역|기타|합 ?계)$', c) and not WHOM.fullmatch(c) and s_(c) not in s_(r[0]) and s_(c) != s_(r[2])), '')
        if c: r[1] = re.sub(r'(?<=[가-힣]),(?=[가-힣])', ', ', c)
        elif g[-1]: r[1] = f'{g[-1]} (고객 {r[1]})'; r[0] = ', '.join(g[:-1])
        else: continue
        k += 1
    return k
def join(E):
    """이름만 다르게 적힌 같은 상대를 하나로"""
    out, at = [], {}
    for e in E:
        K = keys(re.sub(r'^대한민국 (?=\S)', '', e['n'])); hit = next((at[k] for k in K if k in at), None)
        if hit is None: hit = {**e, 'r': list(e['r']), 'd': list(e['d']), 'b': list(e['b'])}; out.append(hit)
        else:
            for f in 'rdb': hit[f] += [z for z in e[f] if z not in hit[f]]
            hit['c'] = hit['c'] or e['c']
            if len(e['n']) < len(hit['n']): hit['n'] = e['n']
        for k in K: at.setdefault(k, hit)
    return out
def deals(L, me=''):
    """아직 끝나지 않은 계약과 투자, 그리고 9월 30일 뒤에 나온 것"""
    out = []
    for d in L:
        live = d['kind'] in ('order', 'invest') and not d.get('cut') and (d.get('end') or '') > NOW
        if not live and not (d['date'] > '20260930' and d.get('amt')): continue
        out.append({'k': {'order': 'con', 'invest': 'inv', 'end': 'end'}[d['kind']], 'n': (d.get('name') or '')[:70], 'w': d.get('who') or '', 'a': d.get('amt'), 'd': d['date'], 's': d.get('start') or d.get('sign') or d['date'], 'e': d.get('end') or '', 'no': d['no'], 'p': d.get('pct'), 'live': int(live), 'fix': int(bool(d.get('fix'))), 'sub': sub(d.get('sub'), me)})
    return sorted(out, key=lambda d: -(d['a'] or 0))[:60]
NOW = '20261224'   # 받은 계약 공시 가운데 가장 새 날짜로 main 에서 바꿔요
KIND = re.compile(r'원 ?재 ?료|원 ?부 ?재 ?료|상 ?품|부 ?재 ?료|부 ?자 ?재|제 ?품|저 ?장 ?품|소 ?모 ?품')
def samename(B):
    """이름이 같은 매입 품목 여럿: 위 칸의 이름이 잘못 내려온 줄은 제 이름으로 고치고, 원재료와 상품으로 갈린 것은 그 말을 d 에 붙여요. → 고친 줄 수"""
    G = collections.defaultdict(list); k = 0; q0 = lambda b: [x.strip() for x in str(b['q'][0] if isinstance(b['q'], list) else b['q']).split(' // ')[0].split('|')]; f = lambda s: re.sub(r'\W', '', s or '')
    for b in B: G[b['i'], b.get('g') or '', b.get('d') or '', b.get('co') or ''].append(b)
    for K_, a in G.items():
        if len(a) < 2: continue
        for b in a:
            c = q0(b)
            if b.get('use') and f(b['use']) == f(c[0]) and f(b['i']) not in f(' '.join(c)): b['i'], b['use'] = c[0], ''; k += 1
        a = [b for b in a if b['i'] == K_[0]]; D = [next((x for x in q0(b)[:3] if KIND.fullmatch(x) and x != b['i']), '') for b in a]
        if len(a) > 1 and not K_[2] and len(set(D)) == len(D) and all(D): [b.__setitem__('d', re.sub(r'\s', '', d)) for b, d in zip(a, D)]
    return k
def comp(L):
    out = []
    for z in L:
        if z['k'] == 'say': out.append({'k': 'say', 'n': z['n'][:10], 'q': z['z'], **({'pr': z['pr'][:10]} if z.get('pr') else {})})
        elif z['k'] == 'me': out.append({'k': 'me', 'v': z['v'], 'q': z['z'], 'who': z['who'], **{k: z[k] for k in ('mk', 'vs') if k in z}})
        else: out.append({'k': z['k'], 't': z['t'], 'y': z['y'][:8], 'r': [[t[0], t[1], t[2], t[3][:8], t[4]] for t in z['r'][:16]], 'who': z['who'], 'src': z['src'][:160], 'ok': z['ok'], 'u': z.get('u', ''), **{k: z[k] for k in ('mk', 'vs') if k in z}})
    return out
def addrate(M, R2, y):
    """tools/prorate2.py 가 읽은 가동률 줄: 이름이 같은 줄이 있으면 빈 가동률만 채우고, 없으면 새 줄로"""
    f = lambda t: re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'㈜|\(주\)|\(주 ?\d\)', '', t).lower()); Q = {q[:200] for r in M if r['rate'] for q in r['q']}; N = [f(r['t']) for r in M if r['rate']]; k = 0
    for z in R2:
        t = ' > '.join(sp(x) for x in z['t']); e = f(z['t'][-1]); full = f(t)
        if z['q'][:200] in Q or len(e) < 2 and N: continue
        s = [r for r in M if f(r['t']) == full and not r['rate']]
        if len(s) == 1: s[0]['rate'] = {y: z['r']}; s[0]['q'] = s[0]['q'] + [z['q']]; k += 1; continue
        if t == '모두' and N or any(e in q or q in full for q in N) or any(f(r['t']) == full for r in M): continue
        r = {'t': t, 'u': z['u'] if z['a'] and not z['h'] else '', 'cap': {}, 'out': {}, 'rate': {y: z['r']}, 'ok': 2 if z['a'] else 0, 'q': [z['q']], 's': 0}
        if z['a'] and z['h']: r['h'] = [z['a'], z['b']]
        elif z['a'] and z['u']: r['out'] = {y: z['a']}; r['cap'] = {y: z['b']}
        M.append(r); k += 1
    return k
GENP = re.compile(r'제조|제품|상품|사업|부문|산업|업$|생산|운영|판매')
def parts(t): return [x for x in (re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'\(?주 ?\d*\)|㈜|\(주\)|주식회사', '', p).lower()) for p in t.split(' > ')) if x]
def samespot(a, b, tight=False, own=''):
    """이름의 갈래만 다른 같은 공장인가: '알루미늄 휠 제조 > 알루미늄 휠 > 핸즈식스'와 '핸즈코퍼레이션 > 핸즈식스'. 서로 다른 공장이나 품목 이름이 하나씩 남으면 아니에요"""
    A, B = parts(a), parts(b); near = lambda x, Y: any(x == y or min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x) or difflib.SequenceMatcher(None, x, y).ratio() >= .8 and re.sub(r'\D', '', x) == re.sub(r'\D', '', y)) for y in Y)
    if not any(near(x, B) for x in A): return False
    la, lb = [x for x in A if not near(x, B) and not GENP.search(x)], [x for x in B if not near(x, A) and not GENP.search(x)]
    if tight: return not la and not lb and near(A[-1], B) and near(B[-1], A) if A[-1] != B[-1] else not la and not lb
    if A[-1] == B[-1]: la, lb = [x for x in la if x != own], [x for x in lb if x != own]   # 묶음 자리에 온 이 회사 이름
    return not (la and lb)
def loose(t): return ' > '.join(re.sub(r'\([^()]*\)', '', p).strip() or p for p in t.split(' > '))
def merge2(M, p, q, y, w):
    """두 줄을 하나로. 이름은 갈래가 더 자세한 쪽, w 는 가동률이나 실적을 준 줄"""
    d = p if len(p['t'].split(' > ')) >= len(q['t'].split(' > ')) else q; e = q if d is p else p; n = {**e, **{k: v for k, v in d.items() if v not in (None, '', [])}, 's': min(p.get('s') or 0, q.get('s') or 0), 'ok': w['ok'], 'q': list(dict.fromkeys(p['q'] + q['q'])), 'al': w['t'] if w is not d else e['t']}
    for f in ('cap', 'out', 'rate'): n[f] = {**e[f], **d[f]}
    i = min(next(i for i, r in enumerate(M) if r is x) for x in (p, q)); M[:] = [r for r in M if r is not p and r is not q]; M.insert(i, n); return n
WEAK = re.compile(r'^(?:제\d)?공장$|^본사$|^국내$|^해외$|^한국$|시스템$|^의약품등?$|^제품$|^기타.{0,3}$|^전체$'); ONEOF = re.compile(r'^(?:캡슐|정제|기타.*|.{1,5}제)$')
def sameline(a, b, own, raw=0):
    """samespot 보다 깐깐하게. 겹친 말이 '의약품', '본사'처럼 어디에나 있는 말뿐이거나, 갈래 말끼리 뜻이 다르거나(LED 제조 / LED용 부품 제조), 한쪽이 여러 품목을 붙여 적은 이름이면 아니에요"""
    if not raw: a, b = loose(a), loose(b)
    A, B = parts(a), parts(b); site = bool(A and B) and A[-1] == B[-1] and (bool(re.search(r'.(?:캠퍼스|공장|센터)$', A[-1])) or raw and any(len(z) == 2 and re.search(r'(?:업|부문|사업)$', z[0]) for z in (A, B)))   # 맨 끝의 공장 이름이 같으면 앞의 갈래 말이 달라도 돼요 (DB하이텍, 무학)
    if not site and not samespot(a, b, own=own): return False
    near = lambda x, y: x == y or min(len(x), len(y)) * 2 >= max(len(x), len(y)) and (x.startswith(y) or y.startswith(x) or difflib.SequenceMatcher(None, x, y).ratio() >= .8 and re.sub(r'\D', '', x) == re.sub(r'\D', '', y))
    hit = [x for x in A if any(near(x, y) for y in B)]
    if A == B: return True
    if not site and not any(not WEAK.search(x) for x in hit): return False
    la, lb = [x for x in A if x not in hit and x != own], [x for x in B if not any(near(x, y) for y in A) and x != own]; core = lambda L: [w for w in (re.sub(r'제조외?|제품|상품|사업|부문|산업|생산|운영|판매|업$|부$|등$|외$|및', '', x) for x in L) if len(w) > 1]
    if core(la) and core(lb) and not site: return False
    BR = re.compile(r'시스템$|^의약품등?$|^제품$|^전체$')
    if (la and BR.search(B[-1]) or lb and BR.search(A[-1])) and not site: return False   # '시스템' 전체의 가동률을 한 품목에 붙이지 않게
    return not any(ONEOF.match(x) for x in la + lb)
def splitrows(M, y, me):
    """능력, 실적, 가동률 표가 따로라 같은 것이 두세 줄로 갈린 것(영보화학, 진양폴리우레탄). 서로 하나씩만 맞을 때만 합쳐요. → 합친 수"""
    own = (parts(me) or [''])[0]; k = 0; has = lambda r, f: r[f].get(y) is not None; ex = lambda r: r['t'] == '모두' or r.get('gl') or r.get('s')
    opn = lambda t: re.sub(r' ?\(([^()]{2,})\)', r' > \1', t); fit = lambda a, b, raw=0: (sameline(opn(a['t']), opn(b['t']), own, 1) if raw else sameline(a['t'], b['t'], own)) and not (re.findall(r'\d+(?=라인|공장|호기|캠)', a['t']) != re.findall(r'\d+(?=라인|공장|호기|캠)', b['t']))
    def pairs(A, B, ok):
        nonlocal k
        for a in [r for r in M if A(r)]:
            if not any(r is a for r in M): continue
            only = lambda r: has(r, 'rate') and not has(r, 'cap') and not has(r, 'out')
            near = lambda raw: [r for r in M if r is not a and not ex(r) and not only(r) and fit(a, r, raw)]; c = near(0); raw = not c; c = c or near(1)   # 느슨한 견주기는 깐깐한 것으로 하나도 안 맞을 때만 (영보화학의 두 품목이 같은 청주공장)
            if len(c) != 1 or not B(c[0]) or not ok(a, c[0]) or sum(r is not c[0] and not ex(r) and (A(r) or not only(r)) and fit(c[0], r, raw) for r in M) != 1: continue
            merge2(M, a, c[0], y, a); k += 1
    same = lambda a, b: bool(a['u']) and un_(a['u']) == un_(b['u'])
    pairs(lambda r: not ex(r) and has(r, 'out') and not has(r, 'cap') and not has(r, 'rate'), lambda r: has(r, 'cap') and not has(r, 'out') and not has(r, 'rate'), lambda a, b: same(a, b) and b['cap'][y] and .02 < a['out'][y] / b['cap'][y] < 2)
    pairs(lambda r: not ex(r) and has(r, 'rate') and not has(r, 'cap') and not has(r, 'out'), lambda r: not has(r, 'rate') and not r.get('h') and (has(r, 'cap') or has(r, 'out')), lambda a, b: True)
    return k
def twice(M, y, me):
    """생산능력 표와 가동률 표의 갈래 이름이 달라 같은 공장이 두 줄이 된 것을 하나로. 능력이 똑같은 줄이 딱 둘이고, 한쪽에 없는 것을 다른 쪽이 가지고 있고, 값이 어긋나지 않을 때만"""
    own = (parts(me) or [''])[0]; G = collections.defaultdict(list); k = 0
    for r in M:
        if r['cap'].get(y) and not r.get('h') and r['t'] != '모두': G[r['cap'][y], un_(r['u'])].append(r)
    for a in G.values():
        v = lambda r, w: r[w].get(y)
        if len(a) == 3:   # 능력, 실적과 가동률, 설비마다의 능력 표까지 셋(태경산업): 가동률이 있는 한 줄에 셋 다 어긋나지 않을 때 능력만 있는 줄은 접어요
            w = [r for r in a if v(r, 'rate') is not None]; z = [r for r in a if v(r, 'rate') is None and v(r, 'out') is None and len(r['cap']) == 1 and not r['out']]
            if len(w) == 1 and len(z) == 1 and all(samespot(r['t'], x['t'], own=own) for r in a for x in a if r is not x): w[0]['q'] = list(dict.fromkeys(w[0]['q'] + z[0]['q'])); M.remove(z[0]); a = [r for r in a if r is not z[0]]; k += 1
        if len(a) != 2: continue
        p, q = a
        if v(p, 'out') and v(q, 'out') and v(p, 'out') != v(q, 'out'): continue
        g = 'out' if v(p, 'rate') is None and v(q, 'rate') is None else 'rate'
        eq2 = v(p, 'out') and v(p, 'out') == v(q, 'out') and v(p, 'out') > 99   # 능력도 실적도 똑같은 두 줄
        if not ((v(p, g) is None) ^ (v(q, g) is None) or eq2) or not samespot(loose(p['t']), loose(q['t']), own=own) and not (eq2 and set(parts(loose(p['t']))) & set(parts(loose(q['t'])))): continue
        if v(p, 'rate') and v(q, 'rate') and abs(v(p, 'rate') - v(q, 'rate')) > .15: continue
        d = p if len(p['t'].split(' > ')) >= len(q['t'].split(' > ')) else q; e = q if d is p else p; w = p if v(p, g) is not None else q
        n = {**d, 's': min(p.get('s') or 0, q.get('s') or 0), 'ok': w['ok'], 'q': list(dict.fromkeys(p['q'] + q['q'])), 'al': e['t']}
        for f in ('cap', 'out', 'rate'): n[f] = {**e[f], **d[f]}
        M[min(M.index(p), M.index(q))] = n; M.remove(q if M.count(q) else p); k += 1
    return k
def only9(M, R, UQ):
    """3분기보고서에만 가동률이 있거나 이름이 달라 못 붙은 줄. 이름이 사업보고서의 한 줄 안에 통째로 들어 있으면 거기에, 아니면 새 줄로 (n9 1)"""
    k = 0; seen = {(r['q3'][0], re.sub(r'\s', '', r['q3'][4])) for r in M if r.get('q3')}; P = [q for q in R if id(q) not in UQ and q['rate'].get('2026') is not None and 0 <= q['rate']['2026'] <= 300 and not q.get('h9')]
    if len(P) > 24: return 0
    sq = lambda t: re.sub(r'[^0-9A-Za-z가-힣]', '', t); LB = {sq(w.split('|')[0]) for q in P for w in q['q']} - {''}   # 줄 첫머리에 나온 이름들
    for q in P:
        v = q['rate']['2026']; w = next((w for w in q['q'] if any(abs(float(x) - v) < .051 for x in re.findall(r'\d+(?:\.\d+)?', w.replace(',', '')))), '')
        if not w or (v, re.sub(r'\s', '', w)) in seen or re.search(r'전 ?기|2025|2024', w.split('|')[0]): continue
        F = [x for x in re.findall(r'\d+(?:\.\d+)?', w.replace(',', ''))] if re.match(r'가 ?동 ?[률율]', w) else []
        if len(F) > 1 and all(abs(float(x) - v) > .051 for x in (F[0], F[-1])): continue   # 가운데 칸을 읽은 줄은 올해인지 알 수 없어요 (육일씨엔에쓰)
        if len(set(F)) > 1 and q['rate'].get('2025') is None: continue   # 해를 못 알아본 가동률 줄 (미래생명자원: 맨 앞이 2023년)
        if len({sq(x) for x in q['t'].split(' > ')} & LB) > 1: continue   # 옆 줄 이름이 갈래처럼 붙은 줄 (위례발전소 > 여주발전소)
        a = parts(q['t']); T = [r for r in M if not r.get('q3') and a and (set(a) <= set(parts(r['t'])) or len(parts(r['t'])) > 1 and set(parts(r['t'])) <= set(a)) and r['rate'].get('2025') is not None]; q3 = [v, q['cap'].get('2026'), q['out'].get('2026'), q['u'], w]
        if len(T) == 1 and sum(set(parts(x['t'])) <= set(parts(T[0]['t'])) or set(parts(T[0]['t'])) <= set(parts(x['t'])) for x in P) == 1: T[0]['q3'] = q3
        elif q['t'] == '모두' and any(r.get('q3') or r['t'] == '모두' for r in M): continue
        else: M.append({**q, 'cap': {y: x for y, x in q['cap'].items() if y != '2026'}, 'out': {y: x for y, x in q['out'].items() if y != '2026'}, 'rate': {y: x for y, x in q['rate'].items() if y != '2026'}, 'q3': q3, 'n9': 1, 't': '공장 전체' if q['t'] == '모두' else q['t']})
        k += 1
    return k
def loose9(M, T):
    """이름으로 못 이은 올해 1~9월 가동률을 수로 이어요. 둘 가운데 하나가 맞을 때만: ① 지난해 줄 [a, b, c]가 올해 줄에 [새 값, a, b]로 한 칸 밀려 있음 ② 이름 칸이 똑같은 줄이 하나뿐이고, 실적 ÷ 능력이 적힌 가동률과 맞고, 지난해 수가 아님"""
    nv = lambda c: (lambda m: float(m[1].replace(',', '')) if m else None)(re.fullmatch(r'(\d[\d,]*(?:\.\d+)?)\s*(?:%|시간|개|대|EA|톤|천개|kg|H|h|hr)?', re.sub(r'^(\d\d),(\d\d%)$', r'\1.\2', c)))
    def cut(l): c = [x.strip() for x in l.split('|')]; v = [nv(x) for x in c]; return [re.sub(r'[^0-9a-z가-힣]', '', x.lower()) for x, y in zip(c, v) if y is None and x not in ('', '-')], [y for y in v if y is not None], len(c)
    T = [(l, *cut(l)) for l in T]; k = 0
    for r in M:
        a = r['rate'].get('2025')
        if a is None or r.get('q3') or not r['q']: continue
        for q in reversed(r['q']):
            w, v, n = cut(q)
            if len(v) < 3 or a not in v: continue
            A = [(l, x[0], None, None) for l, z, x, m in T if v[0] == a and len(x) == len(v) and x[1:] == v[:-1] and v[0] != v[1] and x[0] <= 300 and re.search('가 ?동|%', l)]
            if not A:
                C = [(l, x) for l, z, x, m in T if z == w and m == n and len(x) == len(v) and x != v]
                if len(C) == 1 and w:
                    l, x = C[0]; i = next((i for i in range(2, len(x)) if x[i - 2] > 0 and abs(x[i - 1] / x[i - 2] * 100 - x[i]) < .6 and v[i] == a), None)
                    if i is not None and x[i] <= 300: A = [(l, x[i], x[i - 2], x[i - 1])]
            if len({z[1] for z in A}) == 1: l, x, c, o = A[0]; r['q3'] = [x, c, o, r['u'], l]; k += 1; break
    return k
def now9(M, Z, me):
    """올해 1~9월 가동률을 이름과 단위가 똑같은 줄에만 붙여요. 회사가 가동률을 적은 줄만"""
    f = lambda t: re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'\(?주 ?\d*\)|\(\*?\d*\)|㈜|\(주\)', '', t).lower()); keep = list(HID); R = make([dict(z) for z in Z['p'] if not z.get('old')], 2026, me); HID[:] = keep; D = collections.defaultdict(list); [D[f(r['t'])].append(r) for r in R]; K = collections.Counter(f(r['t']) for r in M); k = 0
    def one(r, q):
        nonlocal k
        v = q['rate']['2026']; w = next((w for w in q['q'] if any(abs(float(x) - v) < .051 for x in re.findall(r'\d+(?:\.\d+)?', w.replace(',', '')))), '')
        P = [float(x) for x in re.findall(r'(\d+(?:\.\d+)?) ?%', w)]
        if re.search(r'전 ?기\)?(?: ?\||$)|지난해', w.split('|')[0] + '|') and not re.search('당', w.split('|')[0]): return   # 해마다 줄이 따로인 표의 지난해 줄
        F = [float(x) for x in re.findall(r'\d+(?:\.\d+)?', w.replace(',', ''))] if re.match(r'가 ?동 ?[률율]', w) else []; two = 0
        if len(F) == 3 and v == F[1] == r['rate'].get('2025') and F[0] != v and F[0] <= 300: v = F[0]; two = 1   # '가동률 | 60.19 | 60.43 | 51.80': 맨 앞이 올해
        if len(P) > 1 and v == r['rate'].get('2025') and P[0] != v: return   # 올해 칸이 아니라 지난해 칸을 읽었을 때
        if w and 0 <= v <= 300: r['q3'] = [v, None if two else q['cap'].get('2026'), None if two else q['out'].get('2026'), q['u'], w]; k += 1
    UQ = set()
    for r in M:
        a = [q for t in dict.fromkeys([r['t'], r.pop('al', r['t'])]) for q in D.get(f(t), []) if q['rate'].get('2026') is not None and (not q['u'] or not r['u'] or un_(q['u']) == un_(r['u']))]
        if len(a) != 1 or K[f(r['t'])] > 1 and not (a[0]['u'] and r['u']): continue
        UQ.add(id(a[0])); one(r, a[0])
    X = [r for r in M if not r.get('q3') and r['rate'].get('2025') is not None]; Y = [q for q in R if id(q) not in UQ and q['rate'].get('2026') is not None and q['t'] != '모두']   # 표마다 갈래 이름이 달라 못 붙인 줄: 서로 하나씩만 맞을 때
    for r in X:
        fit = lambda r, q: bool(q['u']) and un_(q['u']) == un_(r['u']) and samespot(r['t'], q['t'], True); a = [q for q in Y if fit(r, q)]
        if len(a) == 1 and sum(fit(x, a[0]) for x in X) == 1: one(r, a[0])
    N_ = lambda q: [x for x in re.findall(r'\d[\d,.]*', q)]
    A = [r for r in M if r.get('q3')]; S = [r for r in A if r['q3'][0] == r['rate'].get('2025') and (r['q3'][2] and r['q3'][2] == r['out'].get('2025') or len(set(N_(r['q3'][4]))) > 1 and len(N_(r['q3'][4])) > 2 and any(N_(r['q3'][4]) == N_(q) for q in r['q']))]   # 가동률도 양도(또는 줄의 숫자 모두) 지난해와 똑같은 줄: 지난해 표를 그대로 실은 것
    for r in A:
        if r not in S and r['q3'][2] and r['q3'][2] == r['out'].get('2025'): r['q3'][1] = r['q3'][2] = None   # 가동률은 올해 것인데 양은 옆 칸(지난해)을 읽은 줄
    drop = A if S and 2 * len(S) >= len([r for r in A if r['rate'].get('2025') is not None]) else S
    for r in drop: del r['q3']
    if not drop: k += only9(M, R, UQ)
    if not drop: k += loose9(M, Z.get('tx') or [])
    return k - len(drop), bool(drop) or not k and any(z.get('old') and z['m'] == 'rate' and any(N_(z['q']) == N_(q) for r in M for q in r['q']) for z in Z['p'])
def inside(B, me):
    """자회사가 본사나 다른 자회사에서 산 것: 바깥의 매입처가 아니라 따로 적어요 (own). 표에 산 회사로 나온 이름이거나 이 회사 자신"""
    G = {norm(q) for b in B for q in [b.get('co') or '', *(b['g'].split(', ') if b['g'] else [])] if LAWISH.search(q)} - {''}; m = norm(me); k = 0
    for b in B:
        w = [x for x in b['s'] if len(norm(x[0])) > 2 and (norm(x[0]) == m or norm(x[0]) in G or len(norm(x[0])) >= 6 and any(g.startswith(norm(x[0])) for g in G))]
        if w: b['s'] = [x for x in b['s'] if x not in w]; b['own'] = [x[0] for x in w]; k += len(w)
    return k
LAWISH = re.compile(r'\(주\)|㈜|주식회사|Ltd|LTD|Inc|INC|Corp|Co\b|CO\b|LLC|GmbH|인더스트리|지오센트릭|에너지|ELECTRIC')
STEM = lambda t: [w for w in re.findall(r'[가-힣A-Za-z]{2,}', re.sub(r'(?:사업)?(?:부문|부|군|본부)\b|사업|제조업?|판매|제품|기타|서비스|및|등', ' ', t))]
def unseen(R, M):
    """가장 큰 부문의 이름이 생산 표에 없나. 다른 부문은 이름이 보이는데 이 부문만 안 보일 때만 말해요 (코오롱인더: 화학은 있고 산업자재는 없음)"""
    if not M: return ''
    T = re.sub(r'\s', '', ' '.join(r['t'] + ' ' + ' '.join(r.get('q') or []) for r in M)); hit = lambda n: any(w[:2] in T for w in STEM(n)); top = max(R, key=lambda r: r[1])[0]
    return top if STEM(top) and not hit(top) and any(hit(r[0]) for r in R if r[0] != top) else ''
# 사업계획이나 목표를 '생산능력'으로 적은 회사: 나온 %는 공장 가동률이 아니라 계획을 채운 정도예요
GOAL = re.compile(r'(?:사업|영업|운영|매출|판매) ?(?:계획|목표)[^.|\n]{0,24}생산 ?능력(?:으로|을)|생산 ?능력(?:은|을|은 연간)?[^.|\n]{0,24}(?:사업 ?계획|매출 ?목표|목표 ?매출|영업 ?목표|초 생산 ?계획|판매 ?계획에 따른|목표 ?D/T)|사업 ?계획을 기재|사업 ?계획 ?대비|가동[률율](?:은|는)? ?(?:연간|생산|매출) ?계획 ?대비|매출 ?계획\)')
GOALS = {'001230': '운송', '000880': '모멘텀|글로벌부문|보은|온산|여수사업', '010820': '전자자동', '180640': '한진(?!칼)|물류|택배|글로벌|에너지'}   # 한 부문만 그런 곳
NOTGOAL = {'147830', '090080'}   # 시간으로 잰 가동률이 따로 있거나 실제 가장 많이 만든 양인 곳
BASE = lambda s: norm(re.sub(r'(?:와|과|및)? ?그 ?(?:종속|계열|자회사).*$|(?:와|과) ?(?:종속|계열).*$', '', s))
def onerow(R):
    """같은 매입 줄이 표 둘에 되풀이되면(휴림에이텍) 한 줄로. 매입처 이름과 비중은 있는 쪽 것을 써요"""
    O = []; S = {}
    for r in R:
        r['g'] = r['g'].strip(' ,')
        if r.get('a') == 0: r['a'] = None   # 금액 칸이 0이나 '-'인 줄: '0만'이라고 적지 않아요
        k = (re.sub(r'\s', '', r['i']), r.get('a'), r['g']); q = S.get(k) if r.get('a') and r['a'] > 1 else None
        if q is None: S[k] = r; O.append(r); continue
        if not q['s'] and r['s']: q['s'] = r['s']; q['q'] = r['q']; q.update({'m': r['m']} if r.get('m') else {})
        if q.get('p') is None and r.get('p') is not None: q['p'] = r['p']; q.update({'pb': r['pb']} if r.get('pb') else {})
    return O
# 줄바꿈이 사라져 붙은 회사 이름 (원문을 보고 적은 것)
GLUECO = {'KATAMAN METAL엘에스전선': ['KATAMAN METAL', '엘에스전선'], 'INDORAMA도레이첨단소재': ['INDORAMA', '도레이첨단소재'], 'SCIENTEX. 대정화학공업': ['SCIENTEX', '대정화학공업'], '연암테크Hitachi Energy': ['연암테크', 'Hitachi Energy'], 'GEELYStellantis': ['GEELY', 'Stellantis'], '(주)국일INNTOT': ['(주)국일', 'INNTOT'], '(주)서울스탠다드Qorvo대흥사': ['(주)서울스탠다드', 'Qorvo', '대흥사']}
SHORTCO = re.compile(r'(?:GM|BMW|AUDI|Audi|FCA|VW|PSA|GE|HP|IBM|AMD|TSMC|BYD|FORD|Ford|VOLVO|Volvo|TESLA|Tesla|HONDA|Honda|NISSAN|Nissan|TOYOTA|Toyota|BOE|AUO|KT|KCC|SKF|ZF)')
def split9(L, KW): return [[m, KW.co.get(norm(m), '')] for a, t in L for m in GLUECO.get(a, [None]) if m] if any(a in GLUECO for a, t in L) else L
def custfix(C, KW):
    """붙은 고객 이름을 가르고, 같은 칸에 쉼표로 적힌 짧은 이름(GM, AUDI)을 더해요 (DYP)"""
    k = 0
    for e in list(C):
        if e[0] in GLUECO:
            i = C.index(e); have = {norm(x[0]) for x in C if x is not e}; C[i:i + 1] = [[m, KW.co.get(norm(m), ''), *json.loads(json.dumps(e[2:]))] for m in GLUECO[e[0]] if norm(m) not in have]; k += 1
    for e in list(C):
        for r in e[2]:
            if r[1] is not None: continue
            for cell in r[2].split(' | '):
                T = [re.sub(r' ?(?:등|외)$', '', t.strip()) for t in re.split(r'[,/]', cell)]
                if len(T) < 3 or e[0] not in cell: continue
                for t in T:
                    if SHORTCO.fullmatch(t) and norm(t) not in {norm(x[0]) for x in C}: C.append([t, KW.co.get(norm(t), ''), [list(r)], [], []]); k += 1
    return k
VOLN = re.compile(r'(?:공급처|납 ?품 ?처|계약 ?상대(?:방|자|처)?|고객사|발주처|수요처)\s*[:：]\s*([^:：]{2,60}?)(?=\s*(?:[(]?\d{1,2}[).]|[-ㆍ·※○①-⑩]|계약 ?기간|[가나다라]\.|$))')
def volun(c, cust, KW, since='20250701'):
    """거래소에 스스로 알린 공급계약(자율공시, 표가 없어 deal.json 에 안 든 것) → 고객에. 금액은 적히지 않은 것이 많아 비워요 (DYP 포드 스페인)"""
    p = os.path.join(os.path.dirname(os.environ.get('PROKR') or os.path.join(H, '../public/prokr.js')), 'evx', c + '.js'); k = 0
    if not os.path.exists(p): return 0
    s = open(p, encoding='utf-8').read(); m = re.search(r'\]\s*=\s*', s); L = json.JSONDecoder().raw_decode(s[m.end():])[0] if m else []
    if isinstance(L, dict): L = next((v for v in L.values() if isinstance(v, list)), [])
    for e in L:
        t = e.get('t', '')
        if e.get('ty') != 'etc' or e['d'] < since or not re.search('공급|수주|납품|판매 ?계약', t) or re.search('해지|해명|종속|자회사|변경|변동|우선협상|유지', t): continue
        q = ' '.join(r[1] for r in e.get('raw', []) if r[0] == '내용'); m = VOLN.search(q); w = m and re.sub(r'\s+', ' ', m[1]).strip(' .,-')
        if not w or len(w) < 2: continue
        b = re.sub(r'\s*\([^)]*\)$', '', w).strip() or w; y = re.findall(r'(20\d\d) ?년 ?(?:(\d{1,2}) ?월)?', q[m.end():]); a = max(y) if y else None; end = f"{a[0]}{int(a[1] or 12):02d}{30 if int(a[1] or 12) != 2 else 28}" if a and f"{a[0]}{int(a[1] or 12):02d}" > e['d'][:6] else ''
        d = [t[:60], None, e['d'], end, e['no']]; x = next((z for z in cust if norm(z[0]) == norm(b) or z[1] and z[1] == KW.co.get(norm(b))), None)
        if x is None: x = [b, KW.co.get(norm(b), ''), [], [], []]; cust.append(x)
        if all(z[4] != e['no'] for z in x[3]): x[3].append(d); x[3].sort(key=lambda z: z[2], reverse=True); k += 1
    return k
def thisyear(B):
    """'2026년(제22기) | …, 2025년(제21기) | …': 여러 해를 아래로 이어 적은 표에서 올해 줄만 (AK홀딩스)"""
    old = lambda z: bool(re.search(r'(?<!\d)20(?:2[0-5]|1\d) ?년', z['g'] + z['k'] + z['i'])); return [z for z in B if not old(z)] if any(old(z) for z in B) else B
def put_bq(o, e, W, P, Q, J, n):
    """올해 1~9월 매입 (buyq.py) → o['bq'] = {r, no, big}. 지난해 표를 그대로 다시 실은 곳, 회사 매출보다 큰 합은 버리거나 금액을 비워요"""
    W = [b for b in W if b.get('a') or b.get('a0') or b.get('p') or b['s']]
    if not W or any(re.search('설비 ?투자|공장 ?증축|확장 ?공사', b['i'] + b['q']) for b in W): return   # 산 재료가 아니라 설비투자 표 (지엘팜텍)
    Y0 = o.get('buy') or []; a0, a1 = (sum(b.get('a') or 0 for b in w) for w in (Y0, W))
    if len(W) < len(Y0) and (a0 and a1 and a1 < .15 * a0 or len(W) == 1 and W[0].get('p') == 100): n['올해 매입 표를 일부만 읽어 버린 곳'] += 1; return   # 여러 부문 가운데 하나만 읽은 표 (한미사이언스, 삼부토건)
    old = {round(b['a'], 2) for b in o.get('buy') or [] if (b.get('a') or 0) > 1}; now = [round(b['a'], 2) for b in W if (b.get('a') or 0) > 1]
    if now and sum(a in old for a in now) * 2 > len(now): n['분기보고서에 지난해 매입 표를 그대로 실은 곳'] += 1; return
    R = J['cols'].index('rev'); i = [Q.index(f'2026Q{k}') - P[6] for k in (1, 2, 3)] if P else []; v = [P[7][k][R] if 0 <= k < len(P[7]) and P[7][k] else None for k in i]; rev = sum(v) if v and None not in v else None
    t = {}
    for b in W: t[b.get('k') or ''] = t.get(b.get('k') or '', 0) + (b.get('a') or 0)
    if rev and max(t.values()) > rev * 1.5: n['올해 매입 합이 매출보다 훨씬 커서 버린 곳'] += 1; FIXLOG.append([o['n'] if 'n' in o else '', 'bq', '매출보다 큼', round(max(t.values())), round(rev)]); return
    pt, big = partbuy(e); o['bq'] = {'r': W, 'no': e.get('no') or '', **({'pt': pt} if pt else {}), **({'big': 1} if big else {})}; n['올해 1~9월 매입'] += 1
FIXLOG = []   # rowfix 가 바꾼 것 (살펴보기용)
def main(src):
    import probuy
    CO_ = json.loads(re.sub(r';?\s*$', '', open(os.environ.get('PROKR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/prokr.js'), encoding='utf-8').read().split('window.PROKR=', 1)[1].split('\n')[0]))['co']
    global NOW
    PJ = json.loads(re.sub(r';?\s*$', '', open(os.environ.get('PROKR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/prokr.js'), encoding='utf-8').read().split('window.PROKR=', 1)[1].split('\n')[0])); PRC, PRQ = PJ['co'], PJ['Q']; gf = os.path.join(H, '붙은이름.json'); GLUE = json.load(open(gf, encoding='utf-8')) if os.path.exists(gf) else {}
    nf = os.path.join(H, '다른회사.json'); NOTCO = {(a, b) for a, b, *_ in json.load(open(nf, encoding='utf-8'))['p']} if os.path.exists(nf) else set()   # 이름만 같은 다른 회사
    fx = os.path.join(H, '생산-고침.json'); FX = json.load(open(fx, encoding='utf-8')) if os.path.exists(fx) else {}
    LOG = {}; M, B, C, V, L = G('make'), G('buy'), (CU_ := G('cust'))['cust'], G('comp'), G('deal'); KC = G('key') if os.path.exists(os.path.join(H, 'key.json.gz')) else {}; BQ = G('buyq') if os.path.exists(os.path.join(H, 'buyq.json.gz')) else {}; NOW = max([d['date'] for l in L.values() for d in l if d.get('date')] + [NOW]); os.makedirs(OUT, exist_ok=True); n = collections.Counter(); size = 0
    V3 = G('comp3') if os.path.exists(os.path.join(H, 'comp3.json.gz')) else {}
    CH, Q3 = ((G(k) if os.path.exists(os.path.join(H, k + '.json.gz')) else {}) for k in ('chsay', 'q3')); SQ = G('saleq')['r'] if os.path.exists(os.path.join(H, 'saleq.json.gz')) else {}; cf = os.path.join(H, '매입-이어.json'); CARRY = json.load(open(cf, encoding='utf-8')) if os.path.exists(cf) else {}; SOLD = G('sale') if os.path.exists(os.path.join(H, 'sale.json.gz')) else {}; CR = CU_['raw']; SALE = prorev.load()   # 꺼 두면 빈 것
    for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
    rcp = os.path.join(H, '../src/ratecap.json'); rcp = rcp if os.path.exists(rcp) else '/tmp/wtpro/next/src/ratecap.json'; RCAP = json.load(open(rcp, encoding='utf-8')) if os.path.exists(rcp) else {}
    def fromq(o, yr):
        """한 해 표를 못 읽은 회사: 올해 표의 같은 줄에 적힌 지난해와 그 앞 해 칸으로 (와토스코리아). q3 1"""
        W9 = o.get('now') or {}; l9 = {x[0]: x for x in W9.get('l') or []}; a = l9.get(yr); b = l9.get(yr - 1)
        if o.get('sold') or not a or W9.get('ch'): return
        g = sum(v for v in a[1] if v > 0) if W9.get('gr') else a[2]
        R9 = [[r[0], r[1], r[2], v, round(v / g * 100, 2), b[1][i] if b else None, r[6]] for i, (r, v) in enumerate(zip(W9['r'], a[1])) if v or b and b[1][i]]
        if R9 and g > 0: o['sold'] = {'y': yr, 'k': None if W9.get('sep') else 1.0, 't': a[2], 't1': b[2] if b else None, 'r': R9, 'q3': 1, **({'gr': 1} if W9.get('gr') else {})}; n['올해 표의 지난해 칸으로 채운 한 해 표'] += 1
    def again9(o, c, yr, FIXLOG):
        """올해 1~9월 가동률을 하나도 못 읽은 회사: 분기보고서의 시간 표와 세 줄 표를 한 번 더 (prorate9.py). 사업보고서가 없는 새 상장사도 (이에스티 45%)"""
        f9 = f"{os.environ.get('FILINGS', '/tmp/filings-kr')}/{c}.txt.gz"
        had = any(z.get('q3') for z in o.get('make') or [])
        if had: n['같은 공장의 지난해 줄과 올해 줄을 하나로'] += prorate9.same(o['make'], yr)
        if not o.get('n9o') and os.path.exists(f9) and (not had or any(not z.get('q3') and z['rate'].get(yr) is not None for z in o['make'])):
            t9_ = gzip.open(f9, 'rt', encoding='utf-8', errors='replace').read(); m9_ = re.search(r'rcpNo=(\d{14})', t9_[:400]); Z9 = prorate9.read(t9_[t9_.find('## II. '):t9_.find('## III. ')].split('\n'), r'2026|3 ?분기|당 ?(?:3 ?)?분기|반기|당기', r'2025|전 ?기') if m9_ else []
            Q9_ = {re.sub(r'\s', '', q) for z in o.get('make') or [] for q in z['q']}
            if had:   # 올해 줄이 일부만 있는 회사: 아직 안 쓴 줄이 지난해만 있는 공장과 이어질 때만 (아세아제지 제지 86%)
                U9 = {re.sub(r'\s', '', str(z['q3'][4])) for z in o['make'] if z.get('q3')}; T9 = []; prorate9.put(T9, [z for z in Z9 if re.sub(r'\s', '', z['q'].split(' // ')[-1]) not in U9], yr, 1)
                M9 = o['make'] + T9; k9 = prorate9.same(M9, yr); o['make'] = [z for z in M9 if not any(z is x for x in T9)]; n['남은 공장의 올해 가동률'] += k9
                return
            if Z9 and not all(re.sub(r'\s', '', z['q'].split(' // ')[-1]) in Q9_ for z in Z9):
                n['올해 가동률을 다시 찾아 읽은 줄'] += prorate9.put(o.setdefault('make', []), Z9, yr, 1); o['n9'] = m9_[1]; FIXLOG.append([c, 'q3', [[z['t'], z['v'], z['q']] for z in Z9]])
    import proshare, procust; KW, OFF = procust.Known(src, os.path.join(H, 'deal.json.gz')), []
    for f in sorted(os.listdir(src)):
        c = f[:6]
        if all(c not in q for q in (M, B, C, V, L, SALE, CH, SOLD, SQ)): continue
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); me = x['name']; SB = {d['no']: sub(d.get('sub'), me) for d in L.get(c, []) if d.get('sub')}; ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys:   # 받아 둔 사업보고서가 없는 회사(새로 상장): 3분기보고서에서 읽은 것만
            ch = CH.get(c, {}); o = {'y': 2025, 'nb': 1, **{k: ch[k] for k in ('top', 'tc', 'tu', 'div') if ch.get(k)}, **({'tu': ch['u3']} if ch.get('u3') and not ch.get('tu') else {}), **({'nowf' if SQ[c].get('m') else 'now': SQ[c]} if c in SQ else {}), **({'deal': deals(L[c], me)} if c in L else {})}
            again9(o, c, '2025', FIXLOG)
            fromq(o, 2025)
            if len(o) > 2: s = f'(window.PROFACT=window.PROFACT||{{}})["{c}"]=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')); open(os.path.join(OUT, c + '.js'), 'w', encoding='utf-8').write(s); n['사업보고서 없이 분기보고서만'] += 1
            continue
        y = max(ys); r = x['reports'][y]; o = {'y': int(y[:4]), 'r': r['r'], 'd': r['d']}
        HID.clear()
        if c in M: o['make'] = make(M[c]['p'], int(y[:4]), me); n['가동률을 한 번 더 읽어 넣은 줄'] += addrate(o['make'], M[c].get('r2') or [], y[:4]); o = {k: v for k, v in o.items() if k != 'make' or v}
        for z8 in o.get('make') or []:   # '168 | 61,320 | 168×365일 = 61,320': 실적이 아니라 능력을 셈한 식이에요 (태경비케이)
            if any(re.search(r'\d ?[×xX*] ?36[56] ?일 ?=', q) for q in z8['q']) and z8['out'].get(y[:4]) is not None and not z8['rate'].get(y[:4]):
                z8['cap'].setdefault(y[:4], z8['out'].pop(y[:4])); n['능력을 셈한 식을 실적으로 읽은 줄'] += 1; z8['out'].pop(y[:4], None)
        if o.get('make'): n['같은 공장 두 줄을 하나로'] += twice(o['make'], y[:4], me); n['능력과 가동률이 딴 줄이던 것'] += splitrows(o['make'], y[:4], me)
        cr = {re.sub(r'\s', '', a): re.sub(r'\s', '', b) for a, b in CARRY.get(c, {}).items()}
        def buyfix(W, L9, yq):
            """probuy 의 줄을 원문 표와 다시 맞춰요. 사업보고서(yq 2025Q4)와 올해 분기보고서(2026Q3)가 같이 써요"""
            W = onerow(buy(W))
            for b in W if cr else []:   # 합쳐진 매입처 칸을 아래 줄까지 (buycarry.py)
                z8 = next((q for q in W if q['s'] and re.sub(r'\s', '', q['q']) == cr.get(re.sub(r'\s', '', b['q']))), None) if not b['s'] else None
                if z8: b['s'] = [list(q) for q in z8['s']]; b['mg'] = 1; b.update({'m': z8['m']} if z8.get('m') else {}); n['합친 칸의 매입처를 이어 읽은 줄'] += 1
            for b in W:
                w8 = [q for q in b['s'] if SUPDIV.match(q[0])]
                if w8: b['s'] = [q for q in b['s'] if q not in w8]; b['own'] = (b.get('own') or []) + [q[0] for q in w8]; n['자기 부문을 매입처로 읽은 줄'] += 1
            n['자릿수가 틀린 매입 금액'] += typo(W)
            if W:   # 합계 줄, 윗줄에서 내려온 유형, 딴 칸의 이름, 매입처 칸을 원문 표와 다시 맞춰요 (rowfix.py)
                sn = probuy.supn(KW, me, c)
                for f9 in rowfix.buy(W, L9, lambda t: [[w, KW.co.get(norm(w), '')] for w in sn(t)], me): n['다시 맞춘 매입 줄: ' + f9[0]] += 1; FIXLOG.append([c, 'buy', *f9])
                n['주요 매입처 한 곳만 적은 품목 전체 금액'] += rowfix.main_only(W, L9)
                q9 = PRQ.index(yq) - PRC[c][6] if c in PRC and yq in PRQ else -1; r9 = PRC[c][7][q9] if c in PRC and 0 <= q9 < len(PRC[c][7]) else None; k = rowfix.leftover(W, L9, r9[PJ['cols'].index('inv')] if r9 else None)
                if k: n['산 돈이 아니라 남은 재고를 적은 줄'] += k; FIXLOG.append([c, 'buy', '재고를 산 금액으로', k])
            return W
        if c in B: o['buy'] = buyfix(B[c]['b'], '\n'.join(r['biz'].values()).split('\n'), f'{y[:4]}Q4')
        if c in BQ and int(y[:4]) == 2025: put_bq(o, BQ[c], buyfix(thisyear(BQ[c]['b']), BQ[c]['t'].split('\n'), '2026Q3'), PRC.get(c), PRQ, PJ, n)
        py = partyear.years(json.dumps(x['reports'][y], ensure_ascii=False), int(y[:4])) or partyear.born('\n'.join(r['biz'].values()), int(y[:4]), PRQ[PRC[c][6]] if c in PRC else None)
        if py: o['py'] = {k: v[:2] for k, v in py.items()}; n['한 해가 아닌 해가 있는 회사'] += 1; FIXLOG.append([c, 'py', py])
        OLD = older(L.get(c, [])); n['고쳐서 다시 낸 계약 공시'] += len(OLD)
        BB = [*o.get('buy', []), *(o.get('bq') or {}).get('r', [])]
        for b in BB: b['s'] = split9(b['s'], KW)
        for b in BB: b['s'] = [[n_, '' if (t, c) in NOTCO else t] for n_, t in b['s']]
        k = inside(o.get('buy', []), me) + inside((o.get('bq') or {}).get('r', []), me); n['같은 그룹 안에서 산 매입처 이름'] += k
        if c in C:
            for e in C[c].values(): e['d'] = [d for d in e['d'] if d[4] not in OLD]
            for e in C[c].values(): e['b'] = [] if (c, e['c']) in NOTCO else e['b']
            C[c] = {k: e for k, e in C[c].items() if e['r'] or e['d'] or e['b']}
            o['cust'] = [[e['n'], e['c'], known(e['r'])[:3], [[d[0], d[1], d[2], d[3], d[4]] + ([SB[d[4]]] if SB.get(d[4]) else []) for d in sorted(once(e['d']), key=lambda d: d[2], reverse=True)][:60], [[b[0], b[2]] for b in e['b']][:3]] for e in join(C[c].values())]
        n['스스로 알린 공급계약'] += volun(c, o.setdefault('cust', []), KW)
        if not o['cust']: del o['cust']
        if o.get('cust'): n['고객 이름을 가르고 더한 줄'] += custfix(o['cust'], KW)
        if c in KC and int(y[:4]) == 2025: o['kc'] = {'no': KC[c]['no'], 'r': [[a, KW.co.get(norm(re.sub(r'\s*\(.*?\)|\s외\s?\d*(?:개사)?$', '', a)), ''), *z] for a, *z in KC[c]['r']]}; n['주요 계약의 상대'] += 1
        SU = {proshare.norm(q) for q in (CH.get(c) or {}).get('subs') or []}; tid = lambda Z, k: proshare.run({'y': o['y'], k: Z}, c, me, CO_.get(c, [''] * 5)[4] == '12', SU, KW, OFF).get(k, [])   # 남의 몫과 이름 모를 점유율은 빼요
        Z1 = tid(comp(V[c]['c']), 'comp') if c in V else []
        if c in V3:   # 3분기보고서에서 읽은 점유율과 경쟁사 (procomp3.py). 같은 시장을 두 보고서가 다 적었으면 새것으로, 아니면 사업보고서에 없는 갈래만
            Z3 = tid([{**z, 'no': V3[c]['no']} for z in comp(V3[c]['c'])], 'comp3'); hd = [z for z in Z3 if z.get('hand')]; same = lambda a, b: a['k'] == b['k'] in ('own', 'share', 'me') and a.get('mk') == b.get('mk') and [q[1:3] for q in a.get('r', []) if q[0] == 'me'] == [q[1:3] for q in b.get('r', []) if q[0] == 'me']
            nw = [z for z in Z3 if any(same(a, z) for a in Z1) and (z.get('yl') or z['k'] == 'me')]; k_ = [a for a in Z1 if not any(same(a, z) for z in nw) and not (hd and a['k'] in ('own', 'share', 'me'))]; n['점유율을 새 분기 값으로'] += len(Z1) - len(k_); Z1 = k_; H3 = {z['k'] for z in Z1}
            Z3 = [z for z in Z3 if z in nw or z in hd or z['k'] not in H3 and not ('share' in H3 and z['k'] in ('own', 'me')) and not ('own' in H3 and z['k'] == 'me')]
            SM = {z['mk'] for z in Z3 if z['k'] == 'share' and z.get('mk')}; Z1 = [z for z in Z1 if not (z['k'] == 'own' and z.get('mk') in SM and len(z['r']) == 1 and not z['r'][0][1])]   # 회사별 표가 있으면 우리 것만 적은 줄은 필요 없어요
            if Z3: o['comp3'] = Z3; n['3분기보고서의 점유율'] += 1
        if Z1: o['comp'] = Z1
        g = GOAL.search('\n'.join(s for t, s in r['biz'].items() if t.startswith('3.'))) if o.get('make') else None
        if g:
            for m in o['make']:
                if re.search(GOALS.get(c, ''), m['t']) and c not in NOTGOAL and not m.get('h'): m['gl'] = 1; n['계획을 능력으로 적은 줄'] += 1
        if c in L: o['deal'] = deals([d for d in L[c] if d['no'] not in OLD], me)
        if c in Q3: o.setdefault('make', [])
        if c in Q3: k, st = now9(o['make'], Q3[c], me); n['1~9월 가동률 줄'] += k; n['올해 표에만 있던 가동률 줄'] += sum(bool(z.get('n9')) for z in o['make']); n['지난해 표를 그대로 실은 곳'] += st; o.update({'n9': Q3[c]['no']} if k else {}); o.update({'n9o': Q3[c]['no']} if st and not k else {})
        if (yr := y[:4]) and not any(z['rate'].get(yr) is not None for z in o.get('make') or []):   # 회사가 적은 가동률을 하나도 못 읽은 곳: 시간 표와 세 줄 표를 한 번 더 (prorate9.py)
            Z9 = prorate9.read('\n'.join(r['biz'].values()).split('\n'), rf'{yr}|당 ?기', rf'{int(yr) - 1}|전 ?기')
            if Z9:
                for z in o.setdefault('make', []): z['nr'] = 1   # 회사가 시간 따위로 재서 적은 값이 있으면 양으로 셈한 값은 말하지 않아요 (오리엔트바이오 81%와 47.9%)
                n['가동률을 다시 찾아 읽은 줄'] += prorate9.put(o['make'], Z9, yr, 0); FIXLOG.append([c, 'rate', [[z['t'], z['v'], z['q']] for z in Z9]])
        again9(o, c, y[:4], FIXLOG)
        if o.get('make') == []: del o['make']
        for k, key in (('make', 't'), ('buy', 'i')):
            for t in byhand(o.get(k) or [], [e for e in FX.get(c, []) if e['k'] == k], key):
                if k == 'make': HID.append((t, '원문과 맞춰 보고 감춘 줄'))
        BB = [*(o.get('buy') or []), *(o.get('bq') or {}).get('r', [])]; n['위 칸 이름이 잘못 내려온 매입 품목'] += samename(o.get('buy') or []) + samename((o.get('bq') or {}).get('r', []))
        TS_ = [z['t'] for z in o.get('make') or []]
        for z in o.get('make') or []:   # '제품 > 정수기 외 > 시흥사업장': 앞의 '제품'은 아무것도 말해 주지 않아요
            t = re.sub(r'^(?:제 ?품|품 ?목|생산 ?품목) > (?=\S)', '', z['t'])
            if t != z['t'] and t not in TS_: z['t'] = t; n['앞의 제품을 뗀 이름'] += 1
        TM = re.compile(r'^제? ?\d{1,3} ?기 ?(?:\(20\d\d ?년?\))?(?:, ?|$)|^20\d\d ?년(?: ?\d ?분기)?(?:, ?|$)')   # 해나 단위를 이름으로 읽은 줄
        for z in BB: z['g'] = re.sub(r'^매입액 (?=\S)', '', z['g']); z['i'] = re.sub(r'(?<=\S)\s*\(?주 ?\d\)(?=$| \()', '', z['i']).strip() or z['i']   # 머리 글과 각주 표시
        for z in BB: z['g'] = TM.sub('', z['g']); z['i'] = TM.sub('', z['i']).strip() or '매입'
        if o.get('make'):
            for z in o['make']:
                if re.fullmatch(r'[A-Za-z㎡㎥가-힣]{1,8} ?기준', z['t']): z['t'] = f"모든 제품 ({z['t']})"
            o['make'] = [z for z in o['make'] if not TM.fullmatch(z['t'].split(' > ')[-1])]
        for z in BB:   # '매입 (국내)', '매입액': 품목 이름이 아니라 표의 머리 말이에요
            m = re.fullmatch(r'(원재료|상품)? ?매입 ?(?:액|비용|금액)?(?: ?\(?(국 ?내|내 ?수|수 ?입|해 ?외|국 ?외)\)?)?', z['i'])
            if m: a9 = '' if not m[2] else '국내' if '내' in m[2] else '해외'; z['i'] = (m[1] + (f' ({a9})' if a9 else '')) if m[1] else f'{a9}에서 산 것' if a9 else '품목이 안 적힌 매입' if z['s'] else '산 것 모두'; n['매입이라고만 적힌 줄'] += 1
        n['이름이 겹쳐 말을 붙인 매입 줄'] += apart(o.get('buy', [])) + apart((o.get('bq') or {}).get('r', []))
        ch = CH.get(c, {})
        if ch.get('top'): o['top'] = ch['top']
        SU = set(ch.get('subs') or [])   # 종속기업 표에 있는 이름: 고객이지만 자회사라고 적어요
        AF = set(ch.get('affs') or []) - SU
        for e in o.get('cust', []) if AF else []:
            if norm(e[0]) in AF: e.append(2); n['관계기업인 고객'] += 1
        for x in (o.get('top') or {}).get('r', []) if AF else []:
            if BASE(x[0]) in AF: x.append(2); n['관계기업인 고객'] += 1
        if SU:
            for x in (o.get('top') or {}).get('r', []):
                if BASE(x[0]) in SU: x.append(1); n['자회사인 고객'] += 1
        for k9, H9 in (('tc', 'cust'), ('tu', 'buy')):   # 글로 적은 몫. 표에 같은 이름의 몫이 있으면 표가 먼저예요
            t9 = ch.get(k9)
            if not t9: continue
            N9 = {z for e in o.get('cust') or [] if any(r[1] is not None for r in e[2]) for z in (akey(e[0]), e[1]) if z} | {akey(x[0]) for x in (o.get('top') or {}).get('r', [])} if k9 == 'tc' else {z for b in o.get('buy') or [] for s in b['s'] for z in (akey(s[0]), s[1]) if z}
            P9 = [(akey(re.sub(r'(?:와|과|및) ?그 ?종속.*$', '', x[0])), x[2]) for x in (o.get('top') or {}).get('r', []) if x[2] is not None] if k9 == 'tc' else []; in9 = lambda n, p=None: any(len(a) > 2 and (a in akey(n) or akey(n) in a) and (p is None or abs(p - q) < 1) for a, q in P9)
            R9 = [r for r in t9['r'] if not (r[2] is not None and (in9(r[0], r[2]) if not r[5] else all(in9(x) for x in re.sub(' 등$', '', r[0]).split(', '))) or akey(r[0]) in N9 or r[1] and r[1] in N9 or r[5] and ',' in r[0] and all(akey(x) in N9 for x in re.sub(' 등$', '', r[0]).split(', ')))]
            Q9 = {r[7] for r in t9['r'] if r not in R9}; R9 = [r for r in R9 if not (r[7] in Q9 and r[2] is not None and r[2] < 5)]   # 큰 곳은 표에 있고 작은 곳만 남으면 보탤 것이 없어요
            if R9: o[k9] = {**t9, 'r': R9}; n['글로 적은 몫' if k9 == 'tc' else '글로 적은 매입처'] += 1
        if o.get('tc'): TN = {akey(x) for r in o['tc']['r'] for x in re.sub(' 등$', '', r[0]).split(', ')}; ch = {**ch, 'c': [w for w in ch.get('c') or [] if akey(w[0]) not in TN]}   # 글에 몫까지 적힌 이름은 한 번만
        if ch.get('c'):   # 표로는 못 읽고 '주요 매출처' 글에서 찾은 고객
            K = {norm(e[0]) for e in o.get('cust', [])} | {e[1] for e in o.get('cust', []) if e[1]}; W = [[a, b, [['', None, q, '', 0]], [], []] for a, b, q in ch['c'] if norm(a) not in K and (not b or b not in K)]
            if W: o['cust'] = (o.get('cust') or []) + W; n['글에서 찾은 고객'] += len(W)
        for e in o.get('cust') or []:
            if len(e) == 5 and (BASE(e[0]) in SU or BASE(e[0]) in AF): e.append(1 if BASE(e[0]) in SU else 2); n['자회사인 고객' if e[5] == 1 else '관계기업인 고객'] += 1
        if not any(b['s'] for b in o.get('buy', [])):
            if ch.get('u'): o['xu'] = ch['u']; n['글에서 찾은 매입처'] += 1
            elif ch.get('u3') and not o.get('tu'): o['tu'] = ch['u3']; n['3분기보고서 표의 매입처'] += 1
            elif ch.get('nou'): o['nou'] = ch['nou']
            elif ch.get('mku'): o['mku'] = ch['mku']
        if not any(b['s'] for b in o.get('buy', [])) and not o.get('xu') and not o.get('tu'):   # 매입처 이름을 못 읽은 회사
            if ch.get('rel'): o['rel'] = ch['rel']; n['특수관계자 매입처'] += 1
            if ch.get('cost') and not any((b.get('a') or 0) > 0 or (b.get('a0') or 0) > 0 or (b.get('p') or 0) > 0 for b in o.get('buy', []) if not re.match(r'기 ?타', b['i'])): o['cost'] = ch['cost']; n['많이 쓴 돈'] += 1
        if not o.get('cust') and ch.get('noc'): o['noc'] = ch['noc']
        if not o.get('cust') and not (ch.get('top') or {}).get('r'):   # 이름은 A사로 가렸지만 비중은 적은 고객
            W = [z for z in CR.get(c, {}).get('c', []) if z.get('why') == 'anon' and z.get('s') is not None and 0 < z['s'] <= 100]
            if W and sum(z['s'] for z in W) <= 101: o['xa'] = [[z['s'], z['q'][:260], z.get('b', '')] for z in sorted(W, key=lambda z: -z['s'])[:10]]; n['가린 고객의 비중'] += 1
        pt = {'make': part(M[c]['p'], lambda z: {'cap': '생산능력', 'out': '생산실적'}[z['m']]) if c in M else [], 'buy': []}
        if HID: LOG[c] = [me, *[list(q) for q in dict.fromkeys(map(tuple, HID))]]; pt['make'] = pt['make'] or [['', None]]   # 뺀 줄이 있으면 화면이 '일부만 읽었어요. 전체는 보고서에서' 라고 말해요
        if c in B:
            pt['buy'], big = partbuy(B[c])
            Z = prothin.biggest(r['biz']); top = max([b.get('a') or b.get('w') or 0 for b in o['buy']] or [0]); su = sum(b.get('a') or b.get('w') or 0 for b in o['buy']); cg = prothin.cogs(CO_.get(c))
            if Z[0] > max(1, 1.3 * top) and (top or any(b['p'] for b in o['buy'])): big = 1; pt['buy'] = pt['buy'] or [['', None]]; n['큰 매입 줄을 놓친 곳'] += 1
            if su and cg and su < .02 * cg and not big: big = 1; n['매입액이 매출원가의 2% 아래'] += 1   # 물류처럼 정말 작은 곳. 딱지는 없이 개요에서만 빼요
            if big: o['nobig'] = 1; n['가장 큰 재료를 말하지 않는 곳'] += 1
        if c in SALE and SALE[c]['y'] == o['y']: o['sale'] = SALE[c]['tab']; n['제품별 매출'] += 1
        so = SOLD.get(c, {})   # 공장이 없는 회사: 생산 대신 무엇을 팔아 버나 (tools/prosale.py)
        if so.get('sold') and so['sold']['y'] == o['y']: o['sold'] = {k: v for k, v in so['sold'].items() if k != 'y'}; o['sold']['r'] = [[*r[:6], r[6][:260]] for r in o['sold']['r']]; n['매출 구성'] += 1
        if o.get('sold'): n['고객 이름을 품목으로 읽은 매출 줄'] += whom(o['sold']['r'])
        for z in (o.get('sold') or {}).get('r', []):
            for j9 in (0, 1):
                if LEADP.match(z[j9]): z[j9] = LEADP.sub('', z[j9]); n['이름 앞의 비율을 뗀 줄'] += 1
        if c in SQ: o['nowf' if SQ[c].get('m') else 'now'] = SQ[c]; n['올해 1~9월 제품 표' if not SQ[c].get('m') else '12월에 끝나지 않는 회사의 올해 제품 표'] += 1   # nowf 는 기간이 1~9월이 아니라 다른 화면이 읽지 않게 따로 둬요
        if o.get('sold'):   # '연결'은 자회사 매출, 숫자뿐인 이름은 순위나 금액이 품목 칸에 들어온 것
            for z in o['sold']['r']:
                for w9, g9 in GLUE.get(c, {}).items():
                    for j9 in (0, 1):
                        if re.sub(r'\s', '', z[j9]).startswith(w9) and re.fullmatch(r'(?:등|외)?', re.sub(r'\s', '', z[j9])[len(w9):]): z[j9] = g9 + (' 등' if re.search(r'(?:등|외)$', z[j9]) else ''); n['붙은 품목 이름을 나눈 줄'] += 1
            sd = o['sold']; Q_ = PRC.get(c, [''] * 8)[7] or []; IX = {q: i for i, q in enumerate(PRQ)}; o6 = PRC[c][6] if c in PRC else 0; rv = lambda q: (Q_[IX[q] - o6] or [None])[0] if q in IX and 0 <= IX[q] - o6 < len(Q_) and Q_[IX[q] - o6] else None
            if sd.get('k') is None and not sd.get('gp') and sd.get('t') and abs(sum(r9[4] or 0 for r9 in sd['r']) - 100) < 1.5:   # 4분기 매출이 비어 회사 전체와 못 견준 표: 앞 해 합계가 앞 해 매출과 같거나, 석 분기 매출을 빼면 남는 넉 달째가 그럴듯할 때
                p4 = [rv(f'{y9}Q{i}') for y9 in (int(y[:4]) - 1,) for i in (1, 2, 3, 4)]; c3 = [rv(f'{y[:4]}Q{i}') for i in (1, 2, 3)]
                ok9 = bool(all(p4) and sd.get('t1') and abs(sd['t1'] / sum(p4) - 1) < .015); ok9 |= all(c3) and .5 < (sd['t'] - sum(c3)) / (sum(c3) / 3) < 1.8
                if ok9: sd['k'] = 1.0; n['4분기가 비어도 매출과 맞춘 표'] += 1
            for z in o['sold']['r']:
                if re.fullmatch(r'연 ?결', z[1]): z[1] = '연결 자회사'
                elif re.fullmatch(r'[\d,]{5,}', z[1]): z[1] = z[0] or '제품'; z[0] = ''
            if sum(bool(re.fullmatch(r'\d{1,2}', z[1])) for z in o['sold']['r']) >= 3: del o['sold']; n['순위 표라 뺀 매출 표'] += 1
        if so.get('way') and not o.get('make'): o['way'] = so['way']; n['판매 경로'] += 1
        dv = ch.get('div')   # 부문별 매출(3분기보고서 주석). 사업보고서 표가 회사 매출을 다 담으면 full 1: 화면에서 그 표 다음에 보여요
        if dv:
            o['div'] = dict(dv); o['div'].update({'full': 1} if not o.get('make') and o.get('sold') and abs((o['sold']['k'] or 0) - 1) < .012 else {}); w = unseen(dv['r'], o.get('make') or []); n['부문 매출'] += 1
            if w: o['div']['miss'] = w; n['가장 큰 부문이 생산 표에 없는 곳'] += 1
        p4 = [(PRC.get(c, [''] * 8)[7] or [])[PRQ.index(q) - PRC[c][6]:][:1] if c in PRC and q in PRQ and PRQ.index(q) >= PRC[c][6] else [] for q in (f'{int(y[:4]) - 1}Q{i}' for i in (1, 2, 3, 4))]; p4 = [z[0][0] if z and z[0] else None for z in p4]
        k, st = buyago.fill(o, r['biz'], int(y[:4]), sum(p4) if all(z is not None for z in p4) else None); n['앞 해 금액을 붙인 매입 줄'] += k; n['앞 해를 채운 매출 표'] += st
        if any(pt.values()): o['part'] = {k: v for k, v in pt.items() if v}; n['일부만 딱지'] += 1
        for k in ('make', 'buy', 'cust', 'comp', 'deal'): n[k] += bool(o.get(k))
        fromq(o, int(y[:4]))
        if o.get('make'): n['지난해 줄을 그대로 다시 실은 가동률'] += prorate9.stale(o['make'], str(o['y']))
        if RCAP.get(c) and o.get('make'): o['rc'] = [x[0] for x in RCAP[c]]   # 아홉 달 실적을 한 해 능력으로 나눈 가동률 (tools/ratecap.py)
        s = f'(window.PROFACT=window.PROFACT||{{}})["{c}"]=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')); size += len(s.encode()); open(os.path.join(OUT, c + '.js'), 'w', encoding='utf-8').write(s); n['회사'] += 1
    dead = [(c, e['q'][:50]) for c, v in FX.items() if c != '_' for e in v if not FIXED[id(e)]]; n['손으로 고친 줄'] = sum(FIXED.values())
    if dead: print('쓰이지 않은 고침', len(dead), dead[:200])   # 원문이 바뀌었거나 규칙이 이미 고친 줄
    json.dump(LOG, open(OUT.rstrip('/') + '-감춘줄.json', 'w'), ensure_ascii=False, indent=0)
    if os.environ.get('FIXLOG'): json.dump(FIXLOG, open(os.environ['FIXLOG'], 'w'), ensure_ascii=False)
    print('뺀 점유율', dict(collections.Counter(z[3]['why'] for z in OFF)))
    print(dict(n), f'{size / 1e6:.1f}MB')
if __name__ == '__main__': main(sys.argv[1])
