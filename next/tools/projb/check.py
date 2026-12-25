"""나온 장부를 원문과 다시 맞춰요: 말에 든 금액이 근거 줄(과 재무 자료)에서 셈해지는가. 셈이 안 되면 그 줄을 알려요"""
import json, re, sys, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0]); from doc import num, UNIT, parse
A = re.compile(r'([−\-]?)([\d,]+(?:\.\d+)?)(조|억) 원')
def amounts(t): return [((-1 if m[1] else 1) * float(m[2].replace(',', '')) * (1e4 if m[3] == '조' else 1), m[3], '.' in m[2]) for m in A.finditer(t)]
def close(v, x, u, dec):   # 적힌 자릿수의 반올림 폭 안
    w = 50.5 if u == '조' else .055 if dec else .55; return abs(abs(v) - abs(x)) <= w
def pool(z, L, units, J):
    """근거에 있는 숫자를 억 원으로"""
    out = []
    if z.get('l'):
        c = z['q'] if z['q'][:200] in L[z['l'] - 1] else L[z['l'] - 1]; c = L[z['l'] - 1]; u = units.get(z['l'], None)
        for x in c.split('|'):
            v = num(x)
            if v is not None: out += [v * u] if u else [v * k for k in (1e-8, 1e-5, 1e-2, 1)]
        for m in re.finditer(r'(\d[\d,]*(?:\.\d+)?) ?(조|억|백만|천)? ?(\d[\d,]*)? ?(억)? ?원', c): out.append(float(m[1].replace(',', '')) * {'조': 1e4, '억': 1, '백만': 1e-2, '천': 1e-5, None: 1e-8}[m[2]] + (float(m[3].replace(',', '') or 0) if m[3] and m[4] else 0))
    else:
        out += [v for v, _, _ in amounts(z['q'])]
        for x in re.findall(r'[\d,]{4,}(?:\.\d+)?', z['q']): out += [float(x.replace(',', '')) * k for k in (1e-8, 1)]
        for m in re.finditer(r'([\d,.]+) ?억', z['q']): out.append(float(m[1].replace(',', '').strip('.') or 0))
    return out
def run(J, path):
    L, tabs, secs = parse(path); units = {}
    for t in tabs:
        for r in t.rows: units[r[2]] = t.unit
    bad = []; n = 0
    for box in ('move', 'where', 'tie', 'why', 'near'):
        for x in J[box]:
            txt = x.get('say') or ' '.join(x.get('pro', [])); P = [v for z in x.get('src', []) for v in pool(z, L, units, J)]   # 장부에 적힌 제 값(cur, prev, d)은 근거로 치지 않아요
            P += [v for i in x.get('it', []) for v in (*i[1:], i[1] - i[2])]; D = [a - b for z in x.get('src', []) for a, b in itertools.permutations(pool(z, L, units, J)[:40], 2)]; n0 = len(P)
            S = []
            for g in x.get('calc', []):   # 묶음: 줄마다 원문 값과 같은지 본 뒤 합을 셈해요
                for nm, a, b, sg, l1, l2 in g:
                    for l_, val in ((l1, a), (l2, b)):
                        if l_ and val and not any(abs(abs(p) - abs(val)) < .06 for p in pool({'l': l_, 'q': ''}, L, units, J)): bad.append((x['id'], '묶음의 줄이 원문과 다름', val, nm))
                    if l1 and not a and not b: P += pool({'l': l1, 'q': ''}, L, units, J)
                    P += [a, b]
                S.append((sum(t[1] * t[3] for t in g), sum(t[2] * t[3] for t in g)))
            P += [v for a, b in S for v in (a, b, a - b)]; P += [sum(a - b for a, b in S)] if len(S) > 1 else []
            if n0 <= 26: D += [abs(a) - abs(b) for a, b in itertools.permutations(P, 2)] + [a + b for a, b in itertools.combinations(P, 2)]
            for v, u, dec in amounts(txt):
                n += 1
                if not any(close(v, p, u, dec) for p in P) and not any(close(v, p, u, dec) for p in D): bad.append((x['id'], v, u, txt[:110]))
            for z in x.get('src', []):
                if z.get('l') and not any(q.strip()[:60] in L[z['l'] - 1] for q in (z['q'],)): bad.append((x['id'], '원문 줄이 다름', z['l'], z['q'][:60]))
            if not x.get('src'): bad.append((x['id'], '근거 없음', '', txt[:80]))
    return n, bad
