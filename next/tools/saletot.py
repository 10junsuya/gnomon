#!/usr/bin/env python3
"""올해 1~9월 제품별 매출 표를 합계 줄에서 거꾸로 읽는다. prosaleq.py 가 '매출과 맞는 표를 못 읽음'이라고 한 회사에만 쓴다 (한국타이어 8조 1,813억 + 8조 2,804억, 미원홀딩스 4,621억)
믿는 조건: 표 안의 줄을 더한 값이 그 표의 합계 줄과 같고, 합계 줄(또는 부문마다 따로 적은 표 몇 개의 합계를 더한 값)이 회사의 1~9월 연결 매출과 0.12% 안에서 같고, 올해 칸이고, 적힌 비중이 셈과 맞을 때만. 하나라도 어긋나면 None
시험: python3 tools/saletot.py --test"""
import itertools, re, sys
U = {'백만원': 1e-2, '천원': 1e-5, '원': 1e-8, '억원': 1.0}; sp = lambda s: re.sub(r'\s', '', s or '')
NUM = re.compile(r'^[(△▲−-]?\s*(\d[\d,]*(?:\.\d+)?)\s*\)?(?:\s*\(\s*([△▲−-]?[\d.]+)\s*%?\s*\))?$'); PCT = re.compile(r'^\(?[△▲−-]?\s*([\d.]+)\s*%\s*\)?$')
TOT = re.compile(r'^(?:[가-힣A-Za-z ]{0,14}(?:소|합|총|단순|연결)\s*(?:합\s*)?계|(?:제품|상품|기타|용역|부문)?\s*계|합\s*계.{0,14}|총\s*(?:매출액?|합계)|(?:연결|순)\s*매출액?|매출액?\s*(?:합\s*)?계)$'); ADJ = re.compile(r'내부\s*거래|내\s*부\s*거\s*래|연\s*결\s*조\s*정|조정|제거|상계|단순합산 ?차이')
CH = re.compile(r'^(?:내\s*수|수\s*출|로컬|국\s*내|해\s*외|내수/수출|수출/내수|계|소\s*계|합\s*계|-|"|〃|직수출|LOCAL|원화|외화|KRW|USD)$', re.I); LAND = re.compile(r'^(?:아시아.*|미주.*|유럽.*|북미.*|남미.*|중남미|중국|한국|대한민국|일본|미국|국내|해외|기타 ?(?:지역|국가)?|중동.*|아프리카.*|동남아.*|인도|베트남|오세아니아)$')
def num(c):
    c = c.strip().replace(' ', '')
    if c in ('-', '−', '–', '－'): return 0.0, None
    m = NUM.match(c)
    if not m or c.endswith('%'): return None
    v = float(m[1].replace(',', '')); return (-v if re.match(r'[(△▲−-]', c) else v), (float(re.sub(r'[△▲−]', '-', m[2])) if m[2] else None)
def split(l):
    """줄 → (이름 칸들, [(값, 괄호 안 비중) …], 비중 칸 {숫자 차례: 비중}, 원문)"""
    c = [z.strip() for z in l.split('|')]; i = len(c)
    while i > 0 and (c[i - 1] == '' or num(c[i - 1]) or PCT.match(c[i - 1])): i -= 1
    N, P = [], {}
    for z in c[i:]:
        p = PCT.match(z)
        if p: P[len(N) - 1] = float(p[1]) * (-1 if re.match(r'\(?[△▲−-]|\(', z) else 1); continue
        if z == '': continue
        v = num(z); N.append(v)
        if v[1] is not None: P[len(N) - 1] = v[1]
    nm = c[:i]
    while len(N) > 1 and nm and N[0][0] == 0 and N[0][1] is None and False: N = N[1:]
    return nm, N, P
def table(L, head):
    """표 하나 → {줄 [(이름 칸들, 값, 비중, 원문)], 조정, 합계, 자리} 또는 None. 합계 줄이 스스로 맞을 때만. 여러 해가 나란하면 첫 숫자 칸(올해)"""
    R = [(split(l), l) for l in L]; R = [(a, b) for a, b in R if a[1]]
    if len(R) < 2: return None
    w = max(len(a[0]) for a, _ in R); prev = []; items = []; adj = []; tot = None
    for (nm, N, P), l in R:
        v = N[0][0]; p = P.get(0); n0 = next((z for z in nm if z and z not in ('-', '"', '〃')), '')
        full = nm if len(nm) >= w or not prev else prev[:max(0, len(prev) - len(nm))] + nm
        head_ = full[0] if full else ''
        if TOT.match(n0) or TOT.match(sp(n0)) or TOT.match(sp(head_)) and not ADJ.search(n0) or not n0:
            G = sum(x[1] for x in items); A = sum(x[1] for x in adj); e = lambda a, b: abs(a - b) <= max(3, .0004 * abs(b))
            if items and (e(G + A, v) or e(G - abs(A), v) if adj else e(G, v)) and v > 0: tot = (v, G, l, len(items), p)
            elif len(nm) >= w: prev = full
            continue
        if ADJ.search(n0): adj.append((n0, v, p, l)); continue
        if len(nm) >= w or not prev: prev = full
        items.append((full, v, p, l))
    if not tot or tot[3] != len(items) or len(items) < 1: return None
    return {'r': items, 'adj': adj, 'v': tot[0], 'g': tot[1], 'q': tot[2]}
def blocks(x):
    """절의 글 → [(앞 세 줄, 표의 줄들)]"""
    L = x.split('\n'); i = 0; out = []
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        out.append((L[max(0, i - 3):i], L[i:j])); i = j
    return out
YR = re.compile(r'20[12]\d ?년|제 ?\d+ ?\(?(?:당|전|전전)?\)? ?기|(?:당|전|전전) ?(?:3?분)?기|2\d년')
def year(P, L, when, N):
    """첫 숫자 칸이 올해 1~9월 칸인가. 머리에 때가 없으면 그 앞 글까지 보고, 그래도 없으면 True(칸 하나짜리 표)"""
    H = [l for l in L[:4] if not any(num(c) and num(c)[0] > 999 for c in l.split('|'))]
    for l in H:
        K = [c for c in l.split('|') if YR.search(c)]; W = [when(c.strip(), N) for c in K]
        if K and re.search(r'3 ?분기|9월|3Q', K[0]) and not any(re.search(r'3 ?분기|9월|3Q', c) for c in K[1:]) and not re.search(r'3개월|석 ?달', K[0]): return True   # 회사마다 기수가 달라도(한온시스템 제41기) 3분기는 하나뿐
        W = [z for z in W if z]
        if W: return W[0][0] == 0 and W[0][1] != 'm'
    k = max((sum(abs(v[0]) > 0 for v in split(l)[1]) for l in L), default=0); return True if k <= 1 else None
def name(full):
    c = [re.sub(r'\s+', ' ', z).strip() for z in full if z and not CH.match(z.strip())]; T = re.compile(r'^(?:제\s*\(?상?\)?\s*품|상\s*품|제품매출|상품매출|용역|기타\s*매출|기\s*타|용\s*역|임대|제조|매출|서비스)$')
    typ = next((z for z in c if T.match(z)), ''); d = [z for z in c if not T.match(z)]
    if len(d) == 1 and re.match(r'기\s*타', typ) and c[0] == d[0]: return d[0], '기타', typ
    return (d[0] if len(d) > 1 else '', d[1] if len(d) > 1 else d[0] if d else typ or '', typ)
def read(B, R, when, N):
    """B {절 제목: 글}, R 회사의 1~9월 연결 매출(억) → prosaleq 의 한 회사 꼴 또는 None"""
    S9 = [t for t in B if t[:2] in ('2.', '4.')]; near = lambda v: abs(v / R - 1) <= .0012
    for u in U.values():
        for t in S9:
            C = []
            for P, L in blocks(B[t]):
                if re.search(r'원재료|매입|수주|잔고|생산 ?(?:실적|능력)|가동률|판매 ?경로별|가격 ?변동', ' '.join(z[-60:] for z in P[-2:]) + ' '.join(L[:2])) or re.search(r'매출처|고객|거래처|발주처', ' '.join(z for z in P[-2:] if len(z) < 60) + L[0]) or len(L) > 70: continue
                T = table(L, P)
                if not T or T['v'] * u < .002 * R or T['v'] * u > 1.01 * R or not year(P, L, when, N): continue
                T['lab'] = next((m[1] for z in reversed(P) for m in [re.search(r'\[\s*(?:[^\]\-]*-\s*)?([^\]]{2,20}?)\s*(?:부문|사업)?\s*\]', z)] if m), ''); C.append(T)
            for T in C:
                if near(T['v'] * u): 
                    z = make([T], R, u)
                    if z: return z
            C = [T for i, T in enumerate(C) if not any(abs(T['v'] - o['v']) < 1 for o in C[:i])][:7]
            for n in (2, 3, 4):
                H = [q for q in itertools.combinations(C, n) if near(sum(T['v'] for T in q) * u)]
                if len(H) == 1:
                    z = make(H[0], R, u)
                    if z: return z
    return None
def make(TS, R, u):
    O, gross, n, bad = {}, 0, 0, 0
    for T in TS:
        G = T['g']; one = len(TS) > 1 and (T['adj'] or all(LAND.match(name(x[0])[1]) for x in T['r'] if x[1]))
        if one:
            f = next((name(x[0])[0] for x in T['r'] if name(x[0])[0]), '') or T['lab']
            if not f: return None
            O[('', f, '')] = [T['v'] * u, T['q']]; gross += T['v']; continue
        gross += G
        for full, v, p, l in T['r']:
            if v < 0: return None
            if p is not None and v:
                n += 1; bad += min(abs(abs(p) - v / b * 100) for b in (G, T['v'])) > .16
            if not v: continue
            k = name(full)
            if not k[1] or not re.search('[가-힣A-Za-z]{2}', k[1]): return None
            k = (k[0], k[1], ''); q = O.setdefault(k, [0, l]); q[0] += v * u
            if q[1] != l and len(q[1]) < 330: q[1] += ' // ' + l
    for k0 in [k for k in O if k[1] == '기타' and k[0]]:   # '커피 | 기타'는 커피로 (커피 | 제품, 커피 | 상품이 따로 있을 때)
        t0 = next((k for k in O if k[1] == k0[0]), None)
        if t0: O[t0][0] += O.pop(k0)[0]
    if n and bad > .1 * n or len(O) < 2: return None
    k = gross * u / R
    if sum(bool(LAND.match(x[1])) for x in O) >= 2 or sum(bool(re.search(r'\(주\)|㈜|주식회사|LTD|GMBH|INC', x[1], re.I)) for x in O) > .4 * len(O) and not k > 1.012 or sum(bool(re.search(r'수익$|수수료|손익', x[1])) for x in O) * 2 > len(O) or len({x[1] for x in O}) < len(O): return None
    if not .9975 <= k <= 1.6 or all(LAND.match(x[1]) for x in O) or all(re.fullmatch(r'(?:제|상)\s*품|기\s*타.*|종속회사|용역|매출', x[1]) for x in O): return None
    r = [[a, b, c, round(v, 4), round(v / (gross * u) * 100, 2), None, q[:400]] for (a, b, c), (v, q) in O.items()]
    return {'sep': 0, 'k': round(k, 4) if k > 1.012 else 1.0, 't': round(gross * u, 2), 't1': None, 'r': r, 'pn': n, **({'up': 1} if k > 1.012 else {}), 'tt': 1}
def test():
    w = lambda c, N: (0, 'q') if '64' in c or '2026' in c or '15기' in c else (1, 'q')
    a = "(단위 : 백만원)\n사업부문 | 품 목 | 제 64 기 3분기 | 제 63 기 3분기\n발포 | PU FOAM | 내수/수출 | 69,362 | 70,181\n기타매출 | 임대매출 외 | 내 수 | 172 | 170\n합 계 | 내수/수출 | 69,534 | 70,351"
    z = read({'4. 매출': a}, 695.34, w, 64); assert z and [x[1] for x in z['r']] == ['PU FOAM', '임대매출 외'] and z['r'][0][4] == 99.75, z
    b = "부품 | 엔진 | 매출액 | 비율\n부품 | 엔진 부품 | 700 | 70.0%\n차체 | 300 | 30.0%\n단순합계 | 1,000 | 100.0%\n내부거래제거 | 100 | -\n합계 | 900 | -"
    z = read({'2. 주요': b.replace('700', '70,000').replace('300', '30,000').replace('1,000', '100,000').replace(' 100 |', ' 10,000 |').replace('900', '90,000')}, 900, w, 1); assert z and z.get('up') and z['k'] == 1.1111, z
    assert read({'4. 매출': a}, 703.51, w, 64) is None; print('합계에서 읽기 시험 3/3')
if __name__ == '__main__': test()
