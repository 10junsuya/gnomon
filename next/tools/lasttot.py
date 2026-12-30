#!/usr/bin/env python3
"""올해 제품 표에 나란히 적힌 지난 한 해 칸의 '합계' → public/fact/<종목>.js 의 now.lt = {해: 억}. 지난해 비중은 이 합계로 나눈다(src/pronow.js lastCol)
지난해 사업보고서의 합계로 나누면 그 뒤에 떼어 낸 사업까지 바탕에 들어가 비중이 반토막 난다 (솔루스첨단소재 전지박 59.3% → 29.8%)
칸의 자리는 이미 읽은 줄(now.l)의 금액이 적힌 자리로 정하고, 합계가 줄들의 합보다 작으면 쓰지 않는다
python3 -B tools/lasttot.py <보고서 폴더> [--dry]"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); F = H + '/../public/fact'
num = lambda z: (lambda t: float(t) * (-1 if re.match(r'[(△▲−-]', z.strip()) else 1) if re.fullmatch(r'\d+(?:\.\d+)?', t) else 0. if z.strip() in ('-', '−', '–') else None)(re.sub(r'[,\s()△▲−-]', '', z))
TOT = re.compile(r'^(?:합\s*계|총\s*계|계|매\s*출\s*총\s*계|총\s*매\s*출\s*(?:액)?|매\s*출\s*(?:액)?\s*(?:합\s*)?계|합\s*계\s*\(?.*\)?)$')
def right(l): return [num(c) for c in l.split('|')][::-1]
def total(T, r, v):
    """줄 원문 r('수출 | 1 | 2 // 내수 | 3 | 4'), 지난해 값 v(억) → 지난해 칸의 합계(억)"""
    P = [p.strip() for p in r.split(' // ')]; R = [right(p) for p in P]; w = min(map(len, R)); hit = None
    for u in (1e-8, 1e-5, 1e-2, 1.):
        for k in range(w):
            z = [q[k] for q in R]
            if None not in z and abs(sum(z) * u - v) <= max(.006, u * len(z)): hit = hit or (k, u)
    if not hit: return None
    k, u = hit; pc = sum(q[k - 1] for q in R) if k and all(q[k - 1] is not None and 0 <= q[k - 1] <= 100 and q[k - 1] != int(q[k - 1]) for q in R) else 0; a = next((i for i, l in enumerate(T) if P[-1][-60:] in l), None)
    if a is None: return None
    out = []
    for i in range(a, min(len(T), a + 60)):
        c = [z.strip() for z in T[i].split('|')]
        if '|' not in T[i] and i > a and out: break
        if len(c) > 1 and (TOT.match(c[0]) or out and re.match(r'(?:수\s*출|내\s*수|국내|해외|합계|소계|계)$', c[0]) or not c[0] and TOT.match(c[1])):
            q = right(T[i])
            if len(q) > k and q[k] is not None: out.append(q[k])
        elif out: break
    if not out: return None
    s = out[-1] if len(out) > 1 and abs(sum(out[:-1]) - out[-1]) <= max(2, abs(out[-1]) * 1e-4) else sum(out) if len(out) < 4 else None
    s = s and s * u
    return v / pc * 100 if pc >= 3 and s and abs(v / s * 100 - pc) > .3 else s   # 줄 옆에 회사가 적은 비중과 어긋나면 소계를 읽은 것이다 (영보화학)
def capout(T, m):
    """'일간 생산수량 | 연간생산수량 | 생산수량'에서 '연간생산수량'은 한 해 만들 수 있는 수(하루치 × 일수)이고 맨 끝이 실제로 만든 수다 → (능력, 실적) 또는 None (AP위성 위성휴대폰 276,000대, 실제 108,994대)"""
    q = (m.get('q') or [''])[0]; a = next((i for i, l in enumerate(T) if q and q[:70] in l), None)
    if a is None or not m.get('out') or m.get('cap'): return None
    for i in range(a - 1, max(-1, a - 4), -1):
        h = [re.sub(r'\s', '', z) for z in T[i].split('|')]; c = [z.strip() for z in T[a].split('|')]
        if len(h) != len(c) or not re.search(r'^(?:일간|1일|일일|월간)생산', ' '.join(h).replace('  ', ' ')) and not any(re.match('(?:일간|1일|일일|월간)생산', z) for z in h): continue
        k = next((j for j, z in enumerate(h) if re.fullmatch(r'(?:연간|최대)생산(?:수량|량|대수)', z)), None); r = next((j for j, z in enumerate(h) if re.fullmatch(r'(?:실제)?생산(?:수량|량|대수|실적)', z)), None)
        if k is not None and r is not None and num(c[k]) and num(c[r]) is not None and list(m['out'].values())[0] == num(c[k]): return num(c[k]), num(c[r])
    return None
def main(fl, dry):
    n = collections.Counter(); E = []
    for f in sorted(glob.glob(F + '/*.js')):
        s = open(f, encoding='utf8').read(); i = s.index(']=') + 2; d, e = json.JSONDecoder().raw_decode(s[i:]); N = d.get('now') or {}; L = N.get('l') or []; p = f'{fl}/{os.path.basename(f)[:-3]}.txt.gz'; o = {}
        T = None; mk = 0
        for m in d.get('make') or []:
            if m.get('out') and not m.get('cap') and os.path.exists(p):
                T = T or gzip.open(p, 'rt', errors='replace').read().split('\n'); z = capout(T, m)
                if z: y = max(m['out']); m['cap'], m['out'] = {y: z[0]}, {y: z[1]}; mk = 1; n['능력을 실적으로 적은 줄'] += 1
        if L and os.path.exists(p):
            T = T or gzip.open(p, 'rt', errors='replace').read().split('\n')
            for y, a, t, *_ in L:
                pos = sum(max(0, v) for v in a if v); net = sum(v for v in a if v); g = [z for r, v in sorted(zip(N['r'], a), key=lambda z: -(z[1] or 0)) if v and r[6] for z in [total(T, r[6], v)] if z][:1]
                if g and g[0] >= net * .985 and g[0] >= pos * .8 and g[0] <= 1.25 * max(net, pos, (d.get('sold') or {}).get('t') or 0): o[str(y)] = round(g[0], 2); n['합계를 읽음'] += 1; n['줄의 합과 3% 넘게 다름'] += abs(g[0] / net - 1) > .03 if net > 0 else 0
                else: n['못 읽음'] += 1
        if mk or o != (N.get('lt') or {}):
            n['고침'] += 1; N.pop('lt', 0)
            if o: N['lt'] = o
            if not dry: open(f + '.n', 'w', encoding='utf8').write(s[:i] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[i + e:]); os.replace(f + '.n', f)
    print('지난해 칸의 합계', dict(n))
if __name__ == '__main__': main(sys.argv[1], '--dry' in sys.argv)
