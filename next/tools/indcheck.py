#!/usr/bin/env python3
"""산업 화면(은행 bank.js, 조선 ship.js)의 값을 두 번째 방법으로 다시 읽어 맞춘다. AI 없음. 만드는 도구(proindbank.py, proindship.py)의 읽는 법을 쓰지 않는다.
1 원문 줄: 화면에 보이는 줄이 그 접수번호의 보고서에 글자 그대로 있나 (넓은 표에서 몇 칸만 옮긴 줄은 숫자가 한 줄 안에 이어서 있나)
2 값: 적은 값이 그 줄의 숫자에 단위를 곱한 것과 같나   3 칸: 머리글의 기간 차례로 셈한 자리의 숫자와 같나
4 다른 자료: 그룹의 영업이익이 회사 화면 숫자(prokr.js, 분기를 더한 것)와 같나
쓰는 법: indcheck.py <보고서 폴더 filings-kr> <corpus/kr> <quarter-kr> [bank.js] [ship.js]. 하나라도 틀리면 1로 끝난다"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)) + '/..'; A = sys.argv[1:]; FIL, COR, QKR = A[:3]; BK = A[3] if len(A) > 3 else H + '/public/ind/bank.js'; SH = A[4] if len(A) > 4 else H + '/public/ind/ship.js'
load = lambda f: (lambda t: json.loads(t[re.search(r'\)\.\w+=', t).end():].rstrip().rstrip(';')))(open(f, encoding='utf8').read())
norm = lambda s: re.sub(r'\s+', '', s).strip('|')
def nums(s): return [(-1 if re.match(r'^[(△\-−]', m[0]) else 1) * float(m[0].strip('()△-−').replace(',', '')) for m in re.finditer(r'\([\d,]+(?:\.\d+)?\)|[△\-−]?\d[\d,]*(?:\.\d+)?', s)]
DOC = {}
def docs(t):
    if t in DOC: return DOC[t]
    o = DOC[t] = {}
    for d in (FIL, QKR):
        p = f'{d}/{t}.txt.gz'
        if os.path.exists(p):
            s = gzip.open(p, 'rt').read(); M = list(re.finditer(r'^=== .*?rcpNo=(\d+) ===$', s, re.M))
            for i, m in enumerate(M): o.setdefault(m[1], []).extend(s[m.end():M[i + 1].start() if i + 1 < len(M) else len(s)].split('\n'))
    p = f'{COR}/{t}.json.gz'
    if os.path.exists(p):
        for r in json.load(gzip.open(p))['reports'].values(): o.setdefault(r['r'], []).extend('\n'.join([*(r.get('biz') or {}).values(), r.get('mdna') or '']).split('\n'))
    for k, L in o.items(): o[k] = ('\n'.join(norm(x) for x in L), [re.sub(r'[^\d|]', '', x) for x in L if x.count('|') > 5])
    return o
def there(t, no, row):
    X = docs(t).get(no)
    if not X: return None
    if norm(row) in X[0]: return True
    P = [norm(x) for x in row.split(' | ')]; W = [x for x in P if x]
    if len(W) > 3:   # 두 줄을 이은 것이나 넓은 표의 몇 칸: 숫자가 한 줄에 차례로 있나
        d = [x for x in (re.sub(r'\D', '', x) for x in P) if len(x) > 3]
        for l in X[1]:
            c = l.split('|'); i = 0
            for y in c:
                if i < len(d) and y == d[i]: i += 1
            if d and i == len(d): return True
        a = norm(row); return any(a[:k] in X[0] and a[k:].strip('|') in X[0] for k in range(6, len(a) - 5) if a[k] == '|')
    return False
def per(s):
    y = re.search(r'(20)?(2[3-6])\s*(년|\.)', s)
    if not y or y[2] not in ('23', '24', '25', '26'): return None
    q = re.search(r'3\s*분기|9월|0?9\.\s*30|\.09', s); return {'26': 'a', '25': 'p' if q else 'b', '24': None if q else 'c', '23': None if q else 'd'}[y[2]] if (y[2] != '26' or q) else None
U = (1, .01, 10, 100, 1e-8, 1e-5)
def bank():
    D = load(BK); n = collections.Counter(); bad = []
    for i, (t, u, h, r) in enumerate(D['L']):
        k = there(D['F'][t][0], D['F'][t][2], r); n['원문 줄'] += 1
        if not k: bad.append(('줄', D['F'][t][:2], r[:120], k))
    def val(w, k, p, x):
        L = D['L'][x[1]]; v = nums(L[3]); n['값'] += 1; calc = len(x) > 2
        if calc: n['셈한 값'] += 1; return
        hit = [i for i, z in enumerate(v) if any(abs(abs(z) * m - abs(x[0])) <= max(.0051 if m <= 1 else .06, abs(x[0]) * 2e-7) for m in U)]
        if w == '광주은행' and k in ('dep', 'depR', 'loan', 'loanR', 'sec', 'secR'):   # 한 칸에 여러 줄이 붙어 적힌 표: 그 해의 칸 안에 숫자가 이어져 있나
            c = [z.strip() for z in L[3].split(' | ')][2:]; i = {'a': 0, 'b': 1, 'c': 2}[p] if '3분기' in D['F'][L[0]][1] else {'b': 0, 'c': 1, 'd': 2}[p]; n['칸까지 맞춘 값'] += 1; y = f'{x[0]:.2f}' if k[-1] == 'R' else f'{int(x[0]):,}'
            if y not in c[i * 3 + (k[-1] == 'R')]: bad.append(('붙은 칸', w, k, p, x[0], c[i * 3:i * 3 + 2]))
            return
        if not hit: return bad.append(('값', w, k, p, x[0], L[3][:140]))
        ps = [per(c) for c in L[2].split('|')]; ps = ps[next((i for i, z in enumerate(ps) if z), 0):]; c = L[3].split(' | '); cells = [z for z in c if re.fullmatch(r'[(△\-−]?[\d,]*\.?\d+\)?%?|-', z.strip())]
        if len(ps) > 1 and all(ps) and len(set(ps)) == len(ps) and cells and len(cells) % len(ps) == 0 and p in ps:
            st = len(cells) // len(ps); g = cells[ps.index(p) * st:(ps.index(p) + 1) * st] if k not in ('npl', 'nplC', 'nplH') or st != 2 else cells[ps.index(p)::len(ps)]; n['칸까지 맞춘 값'] += 1
            if not any(any(abs(abs(z) * m - abs(x[0])) <= max(.0051 if m <= 1 else .06, abs(x[0]) * 2e-7) for m in U) for y in g for z in nums(y)): bad.append(('칸', w, k, p, x[0], L[2][:80], L[3][:140]))
    for b in D['B']: [val(b['n'], k, p, x) for k, o in b['m'].items() for p, x in o.items()]
    for t, m in D['G'].items(): [val(t, k, p, x) for k, o in m.items() if k != '_' for p, x in o.items()]
    for t, m in D['IND'].items(): [val(t, k, p, x) for k, o in m.items() for p, x in o.items()]
    for t, m in D['S'].items(): [val(t, k, 'q', x) for k, o in m.items() for q, x in o.items()]
    for t, m in D['RET'].items(): [val(t, k, p, x) for k in ('dv', 'po', 'dps', 'ni') for p, x in m.get(k, {}).items()]
    for t, L in D['NB'].items(): [val(t, a, p, [v, l]) for a, x, y, l in L for p, v in (('a', x), ('p', y))]
    P = json.loads(re.search(r'=\s*(\{.*\})\s*;?\s*$', open(H + '/public/prokr.js', encoding='utf8').read(), re.S)[1]); ix = P['cols'].index
    for t, m in D['G'].items():
        c = P['co'].get(t)
        for k, col in (('op', 'op'),):
            for p, y in (('a', '2026'), ('p', '2025')):
                q = [(c[7][P['Q'].index(f'{y}Q{i}') - c[6]] or [None] * 99)[ix(col)] for i in (1, 2, 3)]
                if p not in m.get(k, {}) or None in q: continue
                n['회사 화면과 맞춘 값'] += 1
                if abs(sum(q) - m[k][p][0]) > max(5, abs(m[k][p][0]) * .002): bad.append(('다른 자료', m['_'], k, p, m[k][p][0], round(sum(q), 1)))
    return n, bad
def ship():
    D = load(SH); n = collections.Counter(); bad = []; T = {k: y['t'] for k, y in D['Y'].items()}
    for k, (no, r) in D['Q'].items():
        a, b = k.split('.'); t = b if a == 's' else T[a]; w = there(t, no, r); n['원문 줄'] += 1
        if not w: bad.append(('줄', k, no, r[:120], w))
    def near(k, v):
        q = D['Q'].get(k)
        if not q or v is None: return
        n['값'] += 1
        if not any(abs(abs(z) * m - abs(v)) <= max(.6 * m, abs(v) * 1e-6) for z in nums(q[1]) for m in (1, .01, 1e-5, 1e-8, .001, .1, 1e-4)): bad.append(('값', k, v, q[1][:140]))
    for k, y in D['Y'].items():
        for f in ('sch', 'sch1', 'sch0'): [near(f'{k}.{f}', v) for v in y.get(f, [])]
        for f in ('ca', 'cl'): [near(f'{k}.{f}', v) for v in y.get(f, [])]
        if len(y['bk']) == 3 and k in ('shi', 'hwo', 'dhs', 'hj'): near(f'{k}.bk', y['bk'][2])
    for x in D['U']: near(f'{x[0]}.ut', x[3][2])
    for k, y in D['Y'].items():
        if y.get('sch') and abs(sum(y['sch']) / y['bk'][2] - 1) > .3: bad.append(('합', k, sum(y['sch']), y['bk'][2]))
    return n, bad
if __name__ == '__main__':
    e = 0
    for w, f in (('은행', bank), ('조선', ship)):
        n, bad = f(); e += len(bad); print(w, dict(n), '틀림', len(bad)); [print('  ', *x) for x in bad[:40]]
    sys.exit(1 if e else 0)
