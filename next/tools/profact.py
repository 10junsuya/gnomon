#!/usr/bin/env python3
"""사업보고서에서 읽은 생산, 매입, 고객을 Pro 화면이 쓰는 모양으로 묶어요. 회사마다 public/fact/<코드>.js 하나.
쓰기: python3 profact.py <보고서 폴더>   (make, buy, cust, deal.json.gz 는 이 폴더에 있어요)"""
from pronames import keys
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from procust import norm
import prorev
from promake import when, whens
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
def same(R, Y):
    """능력 표와 가동률 표에 똑같은 줄이 두 번 나오면 (이름만 짧게 적음) 더 자세한 줄 하나로"""
    Y_ = lambda r: any(r[m].get(Y) is not None for m in ('cap', 'out')); M = {}
    for k, a in R.items():   # 가동률만 따로 적은 표('원주공장(면류)')를 능력과 실적 줄('면류 > 원주공장')에 이어요. 낱말이 모두 들어 있는 줄이 딱 하나일 때만
        T = TK(a['t']) - {'모두'}
        if a['s'] or Y_(a) or a['rate'].get(Y) is None or not T: continue
        c = [j for j, b in R.items() if j != k and not b['s'] and Y_(b) and b['rate'].get(Y) is None and T <= TK(b['t'])]
        if len(c) == 1: M.setdefault(c[0], []).append(k)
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
            if not (T <= U or nn(a['t']) in nn(b['t']) or nn(b['t']) and nn(b['t']) in nn(a['t']) or a['t'] == '모두' or twin): continue
            if a['u'] and b['u'] and un_(a['u']) != un_(b['u']) and '%' not in a['u'] and sum(q[0] != 'rate' and B.get(q) == v for q, v in A.items()) < 3: continue
            both_ = [q for q in A if q in B]; ok = both_ and all(abs(A[q] - B[q]) <= (.55 if q[0] == 'rate' else 0) for q in both_)
            hard = [q for q in both_ if q[0] != 'rate']; only = all(q[0] == 'rate' for q in A)
            if not ok or not (len(hard) >= 1 and set(A) - set(B) <= {('rate', Y)} or only and len(both_) == len(A)): continue
            for q in set(A) - set(B): b[q[0]][q[1]] = A[q]
            if len(nn(a['t'])) > len(nn(b['t'])): b['t'] = a['t']
            b['q'] += [q for q in a['q'] if q not in b['q']]; del R[k]; break
JUNK = re.compile(r'\*[\d,]*|\(?[A-Z]\)?|주 ?\d+|\*\d*|%|내용 ?참조|일 ?생산량|해당 ?단위|(?:별도|연결) ?기준|.*참[조고]')
TG = re.compile(r'\s*([^,()/]+?)\s*\(([^()]+)\)\s*')
def tagged(u, t):
    """'천CGRT(조선), 천TON(해양)'이나 '튜브 (meter), 피팅 (EA)'처럼 물건마다 적은 단위에서 이 줄의 것"""
    u = re.sub(r',?\s*금액\s*\([^()]*\)', '', u or '').strip(); u = re.sub(r'^(?:생산)?\s*수량\s*:?\s*', '', u); m = re.fullmatch(r'\(([^()]{1,14})\)', u); u = m[1] if m else u
    P = [p for p in re.split(r',(?![^()]*\))', u) if p.strip()]; M = [TG.fullmatch(p) for p in P]
    if len(P) < 2 or not all(M): return u
    f = lambda s: re.sub(r'\W', '', s).lower(); n = {f(w) for w in re.split(r'[\s,/·()>]+', ' '.join(t))} | {f(w) for w in t}
    for a, b in ((1, 2), (2, 1)):   # 단위(물건) 또는 물건(단위)
        H = [q[a].strip() for q in M if f(q[b]) and any(f(w) in n for w in re.split(r'[,/·]', q[b]) if len(f(w)) > 1)]
        if len(set(H)) == 1: return H[0]
    return u
def make(P, y):
    """이름이 같은 능력, 실적, 가동률을 한 줄로"""
    for z in P: z['t'] = [sp(FOOT.sub('', a).strip()) for a in z['t']]; z['u'] = tagged(z['u'], z['t'] + [z.get('ent') or '']) if '(' in (z['u'] or '') else z['u']; z['u'] = '' if JUNK.fullmatch((z['u'] or '').strip(': ')) and z['m'] != 'rate' else (z['u'] or '').lstrip(': ')
    A = lambda s: re.match(r'^(?:제 ?(\d+) ?기|(20\d\d) ?년도?)(?: ?\(.*\))?$', s.strip()); N = {int(m[1] or m[2]) for z in P for a in z['t'] for m in [A(a)] if m}
    if N:   # 줄 이름에 '제18기, 제17기'가 있는 표: 가장 새 기만
        P = [{**z, 't': [a for a in z['t'] if not A(a)]} for z in P if all(int(A(a)[1] or A(a)[2]) == max(q for q in N if (q > 1900) == bool(A(a)[2])) for a in z['t'] if A(a))]
    P = [z for z in P if not re.search(r'인원(?:\(명\))?$|(?:설비|기계) ?(?:수량|대수)$|(?:작업|근무|소요) ?(?:기간|일수|시간)|면적당 ?매출|[Rr]evenue|^매출액', ''.join(z['t'][-1:]))]
    P = [z for z in P if not (z['m'] in ('cap', 'out') and re.search(r'시간(?:\(.*\))?$', ''.join(z['t'][-1:])))]
    P = [z for z in P if z['t'] or z['m'] in ('hp', 'ha') or z.get('all') or z.get('ent')]   # 이름 없는 줄은 정말 전체의 합계일 때만 '모두'
    for z in P:
        if not z['t'] and not z.get('all') and z['m'] not in ('hp', 'ha'): z['t'] = [re.sub(r'^[-\s]+', '', z['ent'])]
    P = [z for z in P if not (len(z['t']) == 1 and re.fullmatch(r'.*(?:×|\d ?(?:시간|개월|일) ?[xX*]).*|산출 ?근거|(?:주요 ?)?(?:종속|자|연결) ?회사|공장|본사|사업장|제품|상품|품목|기타', z['t'][0]) and z['t'][0] == re.sub(r'^[-\s]+', '', z.get('ent') or ''))]
    TW = collections.defaultdict(set)   # 한 표에 이름이 같고 값이 다른 줄이 둘: 어느 것인지 몰라 둘 다 빼요
    for z in P:
        if z['m'] in ('cap', 'out', 'rate') and z['v'] and z['v'][0] and not z['sum']: TW[z.get('tb', 0), z['s'], z['m'], z['u'], key(z)].add(z['v'][0])
    TT_ = {k[4] for k, v in TW.items() if len(v) > 1}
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
        z['u'] = re.sub(r'^(?:생산량|수량|단위) ?', '', z['u'] or '')
        z['u'] = re.sub(r'^([천만억백]+) (?=[개대톤매본장]$)', r'\1', z['u'])
        m = next((q for q in (re.search(r'\(([^()]{1,12})\)\s*$', a) for a in z['t']) if q and UN.fullmatch(q[1].strip())), None)
        if m and z['m'] != 'rate': z['u'] = m[1].strip()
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
        r = R.setdefault(ky, {'t': t, 'u': '', 'cap': {}, 'out': {}, 'rate': {}, 'ok': 0, 'q': [], 's': int(z['sum'])})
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
        r['u'] = (r['u'] or '').lstrip(': -')
        if JUNK.fullmatch(r['u'] or '') or re.search(r'[가-힣]{2,}\s*\([^)]*$', r['u'] or ''): r['u'] = ''   # 산식 기호(A ÷ B)나 주석 번호는 단위가 아님
        elif (r['u'] or '').startswith('(') and ')' not in r['u']: r['u'] = r['u'][1:]
        c, o = r['cap'].get(str(y)), r['out'].get(str(y))
        rt = r['rate'].get(str(y))
        if c and o and (o / c > 3 and rt is None or rt and not 1 / 20 < o / c * 100 / rt < 3): r['cap'] = {}   # 하루치 능력이나 단위가 다른 능력: 나란히 두면 오해해서 뺌
    L = [r for r in L if not re.fullmatch(r'(?:.* > )?(?:소|합|총) ?계', r['t']) and not any(len(q) > 70 for q in r['t'].split(' > '))]
    return [r for r in L if not r['s'] or len(L) > 2]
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
def buy(B):
    out = []; seen = set()
    for z in B:
        k = (z['tb'], z['g'], z['k'], z['i'], z.get('o'), z['u'], z['a'], z['p'], tuple(z['s']))
        if k in seen: continue   # 표에 똑같이 두 번 적힌 줄
        seen.add(k)
        if re.search(r'단 ?가|사용 ?량|환율|수량$|원/', z['i']): continue
        won = W1.get(z['un'].replace(' ', '')); a = z['a']
        r = {'g': ', '.join(sp(q) for q in z['g'].split(', ')) if z['g'] != z['i'] else '', 'k': sp(z['k']) if z['k'] != z['i'] and not re.fullmatch(r'국 ?내|수 ?입|해 ?외|내 ?수|외 ?자', z['k']) else '', 'i': sp(z['i']) + (f" ({z['o']})" if z.get('o') and z['o'] not in z['i'] else ''), 'use': z['u'], 'p': z['p'], 'ok': z['ok'], 'q': z['q'], 's': [[n, c] for n, c in zip(z['s'], z['c'])]}
        if z.get('m') and r['s']: r['m'] = 1
        if a is not None:
            if won: r['a'] = round(a * won, 4)
            elif z['un'] == '?': r['x'] = 1   # 단위를 믿을 수 없음
            else: r['a0'], r['u'] = a, z['un']
        if r.get('a') == 0 and not r['p'] and not r['s']: continue
        out.append(r)
    N = {(r['g'], r['i']) for r in out}
    for r in out:   # 'IC > 기구물'인데 IC 줄이 따로 있으면 나란한 품목, '원재료 > 강판'의 앞은 갈래, '센서 > 수입(원)'의 뒤는 산 곳
        a, _, b = r['i'].partition(' > ')
        if not b: continue
        m = re.match(r'(국 ?내|수 ?입|해 ?외)\s*\(', b)
        if m: r['i'] = f"{a} ({m[1].replace(' ', '')})"
        elif re.fullmatch(r'원 ?재 ?료|부 ?재 ?료|원 ?부 ?재 ?료|상 ?품|제 ?품|반제품|저장품|외주 ?가공비?|원자재|부자재', a): r['k'], r['i'] = a, b
        elif (r['g'], a) in N: r['i'] = b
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
def join(E):
    """이름만 다르게 적힌 같은 상대를 하나로"""
    out, at = [], {}
    for e in E:
        K = keys(e['n']); hit = next((at[k] for k in K if k in at), None)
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
def comp(L):
    out = []
    for z in L:
        if z['k'] == 'say': out.append({'k': 'say', 'n': z['n'][:10], 'q': z['z'], **({'pr': z['pr'][:10]} if z.get('pr') else {})})
        elif z['k'] == 'me': out.append({'k': 'me', 'v': z['v'], 'q': z['z'], 'who': z['who']})
        else: out.append({'k': z['k'], 't': z['t'], 'y': z['y'][:3], 'r': [[t[0], t[1], t[2], t[3][:3], t[4]] for t in z['r'][:16]], 'who': z['who'], 'src': z['src'][:160], 'ok': z['ok'], 'u': z.get('u', '')})
    return out
def main(src):
    global NOW
    M, B, C, V, L = G('make'), G('buy'), G('cust')['cust'], G('comp'), G('deal'); NOW = max([d['date'] for l in L.values() for d in l if d.get('date')] + [NOW]); os.makedirs(OUT, exist_ok=True); n = collections.Counter(); size = 0
    SALE = prorev.load()   # 꺼 두면 빈 것
    for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
    for f in sorted(os.listdir(src)):
        c = f[:6]
        if all(c not in q for q in (M, B, C, V, L, SALE)): continue
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); me = x['name']; SB = {d['no']: sub(d.get('sub'), me) for d in L.get(c, []) if d.get('sub')}; ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); r = x['reports'][y]; o = {'y': int(y[:4]), 'r': r['r'], 'd': r['d']}
        if c in M: o['make'] = make(M[c]['p'], int(y[:4]))
        if c in B: o['buy'] = buy(B[c]['b'])
        if c in C:
            o['cust'] = [[e['n'], e['c'], known(e['r'])[:3], [[d[0], d[1], d[2], d[3], d[4]] + ([SB[d[4]]] if SB.get(d[4]) else []) for d in sorted(e['d'], key=lambda d: d[2], reverse=True)][:60], [[b[0], b[2]] for b in e['b']][:3]] for e in join(C[c].values())]
        if c in V: o['comp'] = comp(V[c]['c'])
        if c in L: o['deal'] = deals(L[c], me)
        pt = {'make': part(M[c]['p'], lambda z: {'cap': '생산능력', 'out': '생산실적'}[z['m']]) if c in M else [], 'buy': []}
        if c in B:
            pt['buy'], big = partbuy(B[c])
            if big: o['nobig'] = 1; n['가장 큰 재료를 말하지 않는 곳'] += 1
        if c in SALE and SALE[c]['y'] == o['y']: o['sale'] = SALE[c]['tab']; n['제품별 매출'] += 1
        if any(pt.values()): o['part'] = {k: v for k, v in pt.items() if v}; n['일부만 딱지'] += 1
        for k in ('make', 'buy', 'cust', 'comp', 'deal'): n[k] += bool(o.get(k))
        s = f'(window.PROFACT=window.PROFACT||{{}})["{c}"]=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')); size += len(s.encode()); open(os.path.join(OUT, c + '.js'), 'w', encoding='utf-8').write(s); n['회사'] += 1
    print(dict(n), f'{size / 1e6:.1f}MB')
if __name__ == '__main__': main(sys.argv[1])
