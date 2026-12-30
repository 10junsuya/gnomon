#!/usr/bin/env python3
"""질문과 대본이 쓰는 올해 가동률(public/ask 의 r 과 v:rate)을 제품 탭(public/fact)의 값과 맞춘다. askev/build.py 와 ratefix.py 뒤에 돌린다. AI 없음
뺀다: ① 3분기보고서에 지난해 표가 그대로 실린 회사(한국카본) ② 연결에 안 드는 회사의 공장(농심홀딩스의 농심) ③ 지난해 칸을 올해로 읽은 값(신흥에스이씨 각형 28.9%, 실제 26.9%) ④ 이름이 같은 줄의 제품 탭 값과 다른 값(KB오토시스 27%, 실제 3.1%)
넣는다: 제품 탭에 없는 줄은 질문의 원문 줄을 붙여 제품 탭에도 (한농화성). 그러면 화면마다 같은 값을 말한다
python3 -B tools/askrate.py [--dry]"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode; key = lambda s: re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'\([^)]*\)', '', s).lower()); C = collections.Counter(); dry = '--dry' in sys.argv; n9 = collections.defaultdict(set)
def rd(p): z = open(p, encoding='utf8').read(); a = z.index(']=') + 2; o, e = dec(z[a:]); return z, a, o, e
def wr(p, z, a, o, e): dry or open(p, 'w', encoding='utf8').write(z[:a] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + z[a + e:])
num = lambda s: (lambda m: float(m[0]) if m else None)(re.search(r'\d+(?:\.\d+)?', str(s or '').replace(',', '')))
for p in sorted(glob.glob(PUB + '/ask/*.js')):
    t = os.path.basename(p)[:-3]; fp = f'{PUB}/fact/{t}.js'
    if not os.path.exists(fp): continue
    z, a, o, e = rd(p); Q = [q for q in o['q'] if q['id'] == 'v:rate']
    if not Q and not o.get('r'): continue
    fz, fa, F, fe = rd(fp); M = F.get('make') or []; V = [m['q3'][0] for m in M if m.get('q3')]; L25 = [(m['rate'].get('2025'), m['q3'][0]) for m in M if m.get('q3') and m.get('rate')]; add = False
    def bad(n, v, b):
        if re.search(r'전전기|\(전기\)|2025년|2024년', n): return '⑤ 앞 해의 줄'
        if F.get('n9o'): return '① 지난해 표'
        if any(key(w) and key(w) in key(n) for w in F.get('ot') or []) or F.get('ot') and not M: return '② 연결에 안 드는 곳'
        if v is None or any(abs(v - x) < .6 for x in V): return ''
        if F.get('ot'): return '② 연결에 안 드는 곳'   # 연결에 안 드는 회사가 있는 곳은, 제품 탭에 없는 공장이면 그 회사의 것으로 본다 (콜마홀딩스)
        if any(x is not None and abs(x - v) < .06 and abs(y - v) >= .6 for x, y in L25): return '③ 지난해 칸'
        k = key(n); S = [m['q3'][0] for m in M if m.get('q3') and (w := key(m['t'].split(' > ')[-1])) and len(w) > 1 and k.endswith(w)]
        return '④ 같은 이름의 줄과 다름' if len(S) == 1 else ''
    R0 = o.get('r') or []; R1 = [r for r in R0 if not bad(r[0], r[1], r[2])]; drop = []
    for q in Q:
        E = [(re.sub(r' ?가동률.*$', '', x[0]), num(x[1]), num(x[2])) for x in q['ev'] if '가동률' in x[0]]; w = next((w for w in (bad(*x) for x in E) if w), '')
        if w: drop.append(q); C[w] += 1; n9[w].add(t); dry and print(w, t, q['q'][:80], V[:4]); continue
        for n, v, b in E:   # 제품 탭에 없는 값은 원문 줄과 함께 제품 탭에
            if v is None or any(abs(v - x) < .6 for x in V) or F.get('y') != 2025 or v > 160: continue
            l = next((s[2] for s in q['src'] if s[0] == 0 and re.search(rf'(?<![\d.]){re.escape(("%g" % v))}(?:\.0+|0*)(?![\d.])', s[2].replace(',', ''))), None)
            if not l or len(M) > 40: C['⑥ 원문 줄이 없어 뺌'] += 1; q in drop or drop.append(q); continue
            n = re.sub(r'\s*제 ?\d+ ?기(?: ?3 ?분기)?', '', n).strip() or '평균 가동률'; M.append({'t': n, 'u': '', 'cap': {}, 'out': {}, 'rate': {}, 'ok': 2, 'q': [], 's': 0, 'q3': [v, None, None, '', l], 'n9': 1}); V.append(v); F['make'] = M; add = True; C['제품 탭에 넣은 줄'] += 1; n9['제품 탭에 넣은 줄'].add(t); dry and print('넣음', t, n, v, '|', l[:80])
    if R1 != R0 or drop: C['가동률 목록에서 뺀 줄'] += len(R0) - len(R1); o['r'] = R1; o['q'] = [q for q in o['q'] if q not in drop]; wr(p, z, a, o, e)
    if add: wr(fp, fz, fa, F, fe)
print(dict(C), {k: len(v) for k, v in n9.items()})
