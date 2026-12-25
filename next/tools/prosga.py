#!/usr/bin/env python3
"""비용을 적은 줄이 1년 전과 달라 판관비와 판관비율을 견줄 수 없는 때를 찾아요 → public/sgam.js. 재무 화면이 그 칸에 한 줄로 알려요.
python3 prosga.py [prokr.js] [나갈 파일]
매출 − 매출원가 − 판관비 − 영업이익이 매출의 몇 %인지를 두 때에 재요. 한쪽은 0 가까이(0.5% 안) 맞는데 다른 쪽은 1%p 넘게 비면, 판관비에 드는 비용(연구개발비, 대손 등)을 한쪽에서 다른 줄에 적은 것이에요.
꼴: window.PROSGA={say: 한 줄, co: {종목코드: {q: [1년 전과 견줄 수 없는 분기], y: [앞 해와 견줄 수 없는 해]}}}. 1년 전 값은 회사가 다시 적은 것(was, re)을 먼저 써요"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public/'
SAY = '영업이익을 셈하는 줄이 1년 전과 달라요. 판관비와 판관비율만 견주면 어긋날 수 있어요.'
K = ('rev', 'cogs', 'sga', 'op')
def gap(r):
    if not r or any(r.get(k) is None for k in K) or r['rev'] <= 5: return None
    return (r['rev'] - r['cogs'] - r['sga'] - r['op']) / r['rev'] * 100
def differ(a, b):
    x, y = gap(a), gap(b); return x is not None and y is not None and abs(x - y) > 1 and min(abs(x), abs(y)) <= .5   # 두 해 다 다른 줄이 있으면(연구개발비를 늘 따로 적는 회사) 판관비끼리는 견줄 수 있어요
def build(P):
    Q, C, O = P['Q'], {k: P['cols'].index(k) for k in K}, {}
    for c, x in P['co'].items():
        D = {Q[x[6] + i]: {k: r[j] for k, j in C.items()} for i, r in enumerate(x[7]) if r}; w = P['was'].get(c); re_ = P['re'].get(c, {}); q_, y_ = [], []
        for q in D:
            p = f'{int(q[:4]) - 1}{q[4:]}'; b = dict(D.get(p) or {})
            if w and w['q'] == p:   # 다시 적은 칸만 새 값이고 나머지는 모르면 섞이므로 재지 않아요
                n = {k: w['v'][j] for k, j in C.items() if w['v'][j] is not None}; moved = any(b.get(k) is None or abs(v - b[k]) > max(1, abs(b[k]) * .01) for k, v in n.items()); b = n if moved else {**b, **n}
            if differ(D[q], b): q_.append(q)
        Y = {}
        for y in range(2021, 2026):
            A = [D.get(f'{y}Q{i}') for i in (1, 2, 3, 4)]
            if None not in A: Y[y] = {k: None if any(a[k] is None for a in A) else sum(a[k] for a in A) for k in K}
        for y in Y:
            if y - 1 not in Y: continue
            now = {**Y[y], **{k: v for k, v in re_.get('y', {}).get(str(y), {}).items() if k in K}}; ago = {**Y[y - 1], **{k: v for k, v in re_.get('a', {}).get(str(y), {}).items() if k in K}}
            r_ = re_.get('a', {}).get(str(y), {})
            if r_ and not all(k in r_ for k in K) and any(k in r_ and Y[y - 1].get(k) and abs(r_[k] / Y[y - 1][k] - 1) > .01 for k in K): continue   # 앞 해를 일부만 다시 읽은 해
            if differ(now, ago): y_.append(str(y))
        if q_ or y_: O[c] = {**({'q': q_} if q_ else {}), **({'y': y_} if y_ else {})}
    return O
if __name__ == '__main__':
    s = open(sys.argv[1] if len(sys.argv) > 1 else PUB + 'prokr.js', encoding='utf-8').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); O = build(P); LQ = P['Q'][-1] if any(len(x[7]) + x[6] >= len(P['Q']) for x in P['co'].values()) else '2026Q3'
    LQ = max(q for o in O.values() for q in o.get('q', ['2021Q1'])); t = 'window.PROSGA=' + json.dumps({'say': SAY, 'co': O}, ensure_ascii=False, separators=(',', ':')) + ';'
    open(sys.argv[2] if len(sys.argv) > 2 else PUB + 'sgam.js', 'w', encoding='utf-8').write(t); print('회사', len(O), f'{LQ} 에 걸린 곳', sum(LQ in o.get('q', []) for o in O.values()), '2025년에 걸린 곳', sum('2025' in o.get('y', []) for o in O.values()), len(t.encode()) // 1024, 'KB')
