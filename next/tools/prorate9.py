#!/usr/bin/env python3
"""가동률 표를 한 번 더 읽어요 (AI 없음). 앞의 읽는 법(promake, now9)이 가동률을 하나도 못 찾은 회사에만 (오리엔트바이오 64%, 3S 94%, 에이치피오 80.11%)
두 꼴만: ① 머리에 '가동가능시간 | 실제가동시간 | 평균가동률'(또는 능력, 실적, 가동률)이 있는 표 ② '생산능력, 생산실적, 가동률'이 세 줄로 이어진 표
싣는 조건: 원문에 적힌 가동률이 같은 줄(세 줄이면 같은 칸)의 실제 ÷ 가능과 맞을 때만. 안 맞으면 싣지 않아요
read(줄들, 올해 말 정규식) → [{t 이름, v 가동률, cap, out, u 단위, h 1이면 시간으로 잰 것, q 원문}]      python3 prorate9.py --test"""
import re, sys
sp = lambda s: re.sub(r'\s', '', s or ''); cells = lambda l: [re.sub(r'\s+', ' ', x).strip() for x in l.split('|')]
def num(c):
    m = re.fullmatch(r'\(?\s*(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(?:%|시간|h|hr|hrs|hr\.|시|개|톤|대)?\s*,?\s*(?:\(주?\d?\))?\)?', c or '', re.I); return float(m[1].replace(',', '') + (m[2] or '')) if m else None
RT = re.compile(r'가동[률율]'); CAN = re.compile(r'가동가능|가능시간|가동 ?능력|(?:연간|표준|기준|총|최대)?가동가능|생산능력|생산가능|표준시간|조업가능|CAPA', re.I); DID = re.compile(r'실제|실가동|생산실적|가동시간|투입|실적'); MONEY = re.compile(r'금액|백만원|천원')
BAD = re.compile(r'합 ?계|총 ?계|소 ?계|계|평균|전체'); LAB = re.compile(r'^[-－–\s]*$')
def ok(c, d, r): return c and d is not None and r is not None and 0 <= r <= 300 and abs(d / c * 100 - r) <= max(.6, .008 * r)
def read(L, now, old=None):
    """now: 이번 때를 말하는 칸(정규식), old: 앞 때의 칸"""
    out = []; i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        out += one(L[i:j], ' '.join(L[max(0, i - 3):i])[-160:], now, old); i = j
    S = set(); out = [r for r in out if not ((r['t'], r['v']) in S or S.add((r['t'], r['v'])))]; N = {}
    for r in out: N.setdefault(r['t'], set()).add(r['v'])
    out = [r for r in out if len(N[r['t']]) == 1]   # 이름이 같은데 값이 다른 줄: 무엇의 값인지 몰라요
    return [r for r in out if r['t'] != '모두' or not any(o is not r and o['v'] == r['v'] for o in out)]
def put(M, Z, y, q3):
    """읽은 줄을 생산 줄에: q3 면 올해 분기(q3 칸), 아니면 사업보고서의 가동률(rate[y]). 이름이 같은 줄이 하나면 거기에, 아니면 새 줄로 → 넣은 줄 수"""
    k = 0; key = lambda t: re.sub(r'[^0-9a-z가-힣]', '', t.lower()); has = list(M)
    for z in Z:
        T = [r for r in has if key(r['t']) == key(z['t']) or key(r['t'].split(' > ')[-1]) == key(z['t'].split(' > ')[-1]) and z['t'] != '모두']; k += 1
        if len(T) > 1: T = [r for r in T if key(r['t']) == key(z['t'])] or T; T = [r for r in T if r['rate']] or T   # 같은 이름이 능력 줄과 가동률 줄로 나뉜 곳(3S)
        if len(T) == 1 and not (T[0].get('q3') if q3 else T[0]['rate'].get(y) is not None):
            if q3: T[0]['q3'] = [z['v'], None, None, '', z['q'].split(' // ')[-1]]
            else: T[0]['rate'][y] = z['v']; T[0]['q'] = list(dict.fromkeys([*T[0]['q'], *z['q'].split(' // ')]))
            continue
        t = '공장 전체' if z['t'] == '모두' and q3 else z['t']; n = {'t': t, 'u': '', 'cap': {}, 'out': {}, 'rate': {} if q3 else {y: z['v']}, 'q': z['q'].split(' // '), 'ok': 1, **({'n9': 1} if q3 else {'r9': 1})}
        if z['h'] and not q3: n['h'] = [z['out'], z['cap']]
        M.append({**n, **({'q3': [z['v'], None, None, '', z['q'].split(' // ')[-1]]} if q3 else {})})
    return k
GENS = r'(?:사업)?부문|사업부?|공장|부품|제품|류|등|외|㈜|주식회사|유한공사|유한회사'
def stale(M, y):
    """분기보고서가 지난해 줄을 그대로 다시 실은 것(능력, 실적, 가동률이 모두 같은 숫자): 올해 값이 아니다 (KG케미칼 염화칼슘, 성우테크론) → 뺀 수"""
    N = lambda s: re.findall(r'\d[\d,]*(?:\.\d+)?', re.sub(r'^[^|]*\|', '', str(s))); k = 0
    for r in list(M):
        if not r.get('q3') or r['rate'].get(y) is None: continue   # 올해 줄뿐인 것은 q 가 그 줄 자신이다
        z = N(r['q3'][4])
        if 3 <= len(z) <= 4 and any(N(q) == z for q in r.get('q') or []) and (lambda a, b, c: a > 0 and abs(b / a * 100 - c) < 1.1)(*[float(v.replace(',', '')) for v in z[:3]]):   # 능력 | 실적 | 가동률인 줄만. '39.8% | 53.2% | 65.5%'처럼 해를 늘어놓은 줄은 올해 줄이다
            r.pop('q3'); r.pop('n9', None); k += 1
            if not r['rate'] and not r['cap'] and not r['out']: M.remove(r)
    return k
def same(M, y):
    """지난해 가동률만 있는 줄과 올해 것만 있는 줄이 같은 공장이면 한 줄로 (아세아제지 골판지부문 > 화성, 양산… 89%와 판지 > 화성, 양산… 84%). 마지막 이름이 같거나 '부문, 공장' 같은 말만 다르고, 양쪽에 하나씩일 때만 → 합친 수"""
    norm = lambda t: re.sub(r'[^0-9a-z가-힣]', '', t.lower()); last = lambda r: norm(re.sub(r'^(?:모두|공장 ?전체)$', '모두', r['t'].split(' > ')[-1])); bare = lambda x: re.sub(rf'^(?:{GENS})+|(?:{GENS})+$', '', x)
    A = [r for r in M if not r.get('q3') and r['rate'].get(y) is not None]; B = [r for r in M if r.get('q3') and r['rate'].get(y) is None and not r['cap'] and not r['out']]; k = 0
    def fit(a, b):
        x, z = last(a), last(b)
        if x == z: return True
        x, z = bare(x), bare(z); return len(x) > 1 and x == z or min(len(x), len(z)) >= 4 and (x.endswith(z) or z.endswith(x))
    mid = lambda r: [norm(z) for z in r['t'].split(' > ')[1:-1]]; PLACE = re.compile(r'(?:한국|국내|중국|베트남|미국|헝가리|인도|멕시코|본사|제?\d)?(?:공장|법인)?|국내|해외|공장전체|모두')
    def fit2(a, b):   # 끝 이름이 '한국공장'처럼 어디에나 있는 말이면 가운데 이름(품목)도 이어져야 한다 (한화솔루션 태양광모듈과 태양광셀)
        if not fit(a, b): return False
        x, z = mid(a), mid(b); head = lambda r: norm(r['q3'][4] if r.get('q3') else r['q'][-1]); return not (PLACE.fullmatch(last(b)) or len(last(b)) <= 6 and bool(x) != bool(z)) or x == z or bool(x and z) and (x[-1] in z[-1] or z[-1] in x[-1])
    for b in B:
        F = [a for a in A if fit2(a, b)]
        if len(F) != 1 or sum(fit2(F[0], z) for z in B) != 1: continue
        ha, hb = (norm(r['t'].split(' > ')[0]) if ' > ' in r['t'] else '' for r in (F[0], b))
        if ha and hb and len(set(ha) & set(hb)) < 2: continue   # 앞의 묶음이 아예 다른 이름
        F[0]['q3'] = b['q3']; M.remove(b); A.remove(F[0]); k += 1
    return k
def one(T, pre, now, old):
    out = []; C = [cells(l) for l in T]
    # ① 머리에 가동률 칸
    for k, c in enumerate(C[:-1]):
        R = [n for n, x in enumerate(c) if RT.search(sp(x))]
        if not R or any(num(x) is not None for x in c): continue
        n = R[0]   # 이번 때가 앞에 오는 표. 여러 때면 머리에 때가 적혀 있을 때만
        if len(R) > 1:
            z = [m for m in R if any(re.search(now, x) for x in c[max(0, m - 2):m + 1])]
            if len(z) != 1:   # '가동가능(69기) … 가동가능(68기)': 가장 큰 기수
                G = {m: max([int(g) for x in c[max(0, m - 2):m + 1] for g in re.findall(r'(\d{1,3}) ?기', x)] or [0]) for m in R}; z = [m for m in R if G[m] and G[m] == max(G.values())]
                if len(z) != 1: continue
            n = z[0]
        can = [m for m in range(max(0, n - 4), n) if CAN.search(sp(c[m]))]; did = [m for m in range(max(0, n - 4), n) if DID.search(sp(c[m])) and not re.search('가능|능력', sp(c[m])) or re.search(now, c[m]) and not CAN.search(sp(c[m]))]
        if not can or not did: continue
        a, d = can[-1], did[-1]; hd = ' '.join(c) + ' ' + pre
        if old and re.search(old, hd) and not re.search(now, hd): continue
        lead = min([m for m, x in enumerate(c) if CAN.search(sp(x)) or DID.search(sp(x)) or RT.search(sp(x))]); last = [''] * lead
        for l, q in zip(T[k + 1:], C[k + 1:]):
            s = len(c) - len(q)
            if s < 0 or s > lead or any(RT.search(sp(x)) for x in q): break
            v = [num(x) for x in q]; A, D, V = (v[m - s] if m - s >= 0 else None for m in (a, d, n))
            nm = [x for x in q[:lead - s]]
            if nm: last = last[:s] + nm
            if not ok(A, D, V) or not re.search(r'%|\.\d', q[n - s]) and V == int(V) and V > 100.6: continue
            w = [re.sub(r'\s*주\s?\d*\)$', '', x) for x in last if x and not LAB.match(x) and num(x) is None]
            if w and re.fullmatch(r'제? ?\d{1,3} ?\(?[당전]*\)? ?기(?: ?\d ?분기)?|20\d\d ?년?', w[-1]):   # 해마다 한 줄인 표: 이번 때의 줄만
                g = [int(x) for l2 in C[k + 1:] for x in re.findall(r'^제? ?(\d{1,3}) ?\(?[당전]*\)? ?기|^(20\d\d) ?년?$', l2[0]) for x in x if x]; h = re.search(r'\d+', w[-1])
                if not g or int(h[0]) != max(g): continue
                w = w[:-1]
            t = ' > '.join(dict.fromkeys(w))
            out.append({'t': t if not (w and BAD.fullmatch(sp(w[-1])) or not w) else '모두', 'v': V, 'cap': A, 'out': D, 'h': int(bool(re.search('시간|hr', sp(c[a]) + sp(q[a - s]), re.I))), 'q': l.strip()[:300], 'u': ''})
        if out: return out
    # ② 세 줄: 능력, 실적, 가동률
    per9 = lambda c: sum(bool(re.search(r'20\d\d ?년|\d ?기(?!계|타|구)|3 ?분기', x)) for x in c)   # 머리: 때 칸이 둘 넘으면 '공장/가동율' 칸이 있어도 머리다 (신화콘텍). '(기준일: 2026년 …)' 줄은 머리가 아니다 (아로마티카)
    H = next((c for c in C[:4] if any(re.search(now, x) for x in c) and (per9(c) > 1 or not re.search(r'단 ?위|기준 ?일', ''.join(c))) and (not any(RT.search(sp(x)) for x in c) or per9(c) > 1 and not any(num(x) is not None for x in c)) and not re.search(r'능력|실적', ''.join(c))), None)
    if not H: return out
    P = [n for n, x in enumerate(H) if re.search(r'20\d\d|\d+ ?기|당|전|[1-4] ?분기', x)]; m0 = next((n for n, x in enumerate(H) if re.search(now, x)), None)
    if m0 not in P: return out
    r0 = P.index(m0); last = []
    for k in range(2, len(C)):
        q = C[k]; g = next((n for n, x in enumerate(q[:4]) if RT.search(sp(x))), None)
        if g is None: continue
        b, a = C[k - 1], C[k - 2]; gb, ga = next((n for n, x in enumerate(b[:4]) if re.search('실적|실제|투입', x)), None), next((n for n, x in enumerate(a[:6]) if re.search('능력|가능', x)), None)
        if gb is None or ga is None: continue
        V, D, A = q[g + 1:], b[gb + 1:], a[ga + 1:]
        while V and V[-1] == '' : V = V[:-1]
        if len(V) != len(P) or len(D) != len(A) or not A or len(A) % len(P): continue
        w = len(A) // len(P); v = num(V[r0]); hit = next((x for x in range(r0 * w, (r0 + 1) * w) if v is not None and ok(num(A[x]), num(D[x]), v)), None)
        nm = [x for x in a[:ga] if x and not LAB.match(x)]
        if len(a[:ga]) < len(last): nm = last[:len(last) - len(a[:ga])] + nm
        last = nm
        if hit is None: continue
        nm = [re.sub(r'\s*주\s?\d*\)$', '', x) for x in nm]; t = ' > '.join(dict.fromkeys(nm)); out.append({'t': '모두' if not nm or BAD.fullmatch(sp(nm[-1])) else t, 'v': v, 'cap': num(A[hit]), 'out': num(D[hit]), 'h': 0, 'q': (T[k - 2].strip() + ' // ' + T[k - 1].strip() + ' // ' + T[k].strip())[:420], 'u': ''})
    return out
if __name__ == '__main__' and '--test' in sys.argv:
    N = r'2026.{0,6}(?:3 ?분기|9)|3 ?분기|당 ?분기|반기'
    z = read('사업부문 | 가동가능(70기 반기) | 실제가동(70기 반기) | 평균가동률 | 가동가능(69기) | 실제가동(69기) | 평균가동률\n생물소재 | 9,918 | 6,347 | 64% | 11,729 | 9,500 | 81%'.split('\n'), N); assert z and z[0]['v'] == 64 and z[0]['t'] == '생물소재', z
    z = read('품목 | 구분 | 2024년 | 2025년 | 2026년 3분기\n식품 | 화성 | 생산능력 | 100 | 200 | 1,000\n생산실적 | 50 | 100 | 801\n가동률 | 50% | 50% | 80.1%'.split('\n'), N); assert z and z[0]['v'] == 80.1 and z[0]['t'] == '식품 > 화성', z
    z = read('구분 | 가동가능시간 | 실제가동시간 | 평균가동률\n갑 | 1,000 | 500 | 80%'.split('\n'), N); assert z == [], z
    z = read('사업부문 | 가동가능(69기) | 실제가동(69기) | 평균가동률 | 가동가능(68기) | 실제가동(68기) | 평균가동률\n생물소재 | 11,729 | 9,500 | 81% | 9,000 | 4,500 | 50%'.split('\n'), '2026|당기'); assert z[0]['v'] == 81, z
    print('prorate9 시험 4개 통과')
