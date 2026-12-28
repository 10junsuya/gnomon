#!/usr/bin/env python3
"""원재료 금액의 단위를 원문 표의 단위와 다시 맞춘다 → public/fact/*.js 의 buy, bq. whosefix.py 다음에 돈다. 몇 번을 돌려도 같다
줄의 금액이 원문 숫자 × 표 바로 위의 단위와 다르고(천 배, 백만 배), 다시 셈한 표의 합이 그 기간 회사 매출의 1.2배를 넘지 않을 때만 고친다(동원산업의 동원에프앤비 843억을 0.84억으로).
넘으면 회사가 단위를 잘못 적은 것(제일약품 '천원' 표에 원 단위 숫자)이라 그대로 둔다.   python3 -B tools/unitfix.py [--count]"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import whosefix as X  # noqa
U = {'': 1e-8, '천': 1e-5, '백만': 1e-2, '억': 1., '십억': 10., '만': 1e-4}
def unit(L, i):
    for j in range(i, max(-1, i - 60), -1):
        m = re.findall(r'단위\s*[:：]?\s*[^)\n|]{0,14}?(십\s?억|백\s?만|천|억|만)?\s?원', L[j])
        if m: return U[m[-1].replace(' ', '')]
        if L[j].startswith('## '): break
    return None
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; I = P['cols'].index('rev'); q3 = P['Q'].index('2026Q3'); cnt = '--count' in sys.argv; n = 0; C = []; no = []; K = []
    for f in sorted(glob.glob(X.D + '/*.js')):
        t = os.path.basename(f)[:-3]; s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; F, e = json.JSONDecoder().raw_decode(s[a:]); c = None; hit = 0
        if t not in P['co']: continue
        v = P['co'][t]; g = lambda i: v[7][i - v[6]][I] if 0 <= i - v[6] < len(v[7]) and v[7][i - v[6]] else None
        for rows, w, Q in ((F.get('buy') or [], 'y', range(q3 - 6, q3 - 2)), ((F.get('bq') or {}).get('r') or [], 'q', range(q3 - 2, q3 + 1))):
            R = [g(i) for i in Q]; R = sum(R) if None not in R else None; B = {}
            for r in rows:
                if not r.get('a') or not r.get('q'): continue
                N = [float(z.replace(',', '')) for z in re.findall(r'\d[\d,]*(?:\.\d+)?', r['q'])]; V = [(u, m) for u in U.values() for m in N if m > 0 and abs(m * u / r['a'] - 1) < .002]
                if not V: continue
                c = c or X.Co(t, v[0], {}); d = c.doc(w); S = {unit(d.L, h) for h in d.find(r['q'])} - {None}
                if S and not any(abs(x / u - 1) < 1e-6 for x in S for u, _ in V): B.setdefault(r.get('co') or '', []).append((r, V[0][1] * min(S)))
            for k, L in B.items():
                T = sum(z for _, z in L)
                if not R or T > 1.2 * R: no.append((t, v[0], w, k, len(L), round(T), R and round(R))); continue
                n += len(L); hit = 1; C.append((t, v[0], w, k, len(L), round(sum(r['a'] for r, _ in L), 2), round(T, 1)))
                for r, z in L: r['a'] = round(z, 4)
        for m in F.get('make') or []:
            z = re.sub(r'\s*(?:주\d*\)|\(주\d*\)|\*\d*\)?)$', '', m['t']) if not re.search(r'\(주\)$|\(주$', m['t']) else m['t']
            if z and z != m['t']: m['t'] = z; hit = 1
        for m in F.get('make') or []:   # 가동률 칸에 생산실적이 들어간 것 (KB오토시스 Brake Lining 47%: 실적이 47천 개, 가동률은 4.2%)
            for y, x in list((m.get('rate') or {}).items()):
                p, o = m['cap'].get(y), m['out'].get(y)
                if o is not None and p and abs(x - o) < 1e-6 and abs(o / p * 100 - x) > 3: m['rate'][y] = round(o / p * 100, 1); hit = 1; K.append((t, v[0], m['t'], y, x, m['rate'][y]))
            q = m.get('q3')
            if q and q[1] and q[2] and abs(q[0] - q[2]) < 1e-6 and abs(q[2] / q[1] * 100 - q[0]) > 3: K.append((t, v[0], m['t'], 'q3', q[0], round(q[2] / q[1] * 100, 1))); q[0] = round(q[2] / q[1] * 100, 1); hit = 1
        if hit and not cnt: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
    print('단위가 다른 원재료 줄', n, '줄, 가동률 칸의 생산실적', len(K), K, '칸', len({x[0] for x in C}), '곳', *C); print('회사가 단위를 잘못 적은 표라 둔 것', no)
if __name__ == '__main__': main()
