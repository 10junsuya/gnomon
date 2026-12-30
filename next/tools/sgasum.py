#!/usr/bin/env python3
"""판관비를 여러 줄로 나눠 적은 회사(판매비, 관리비, 연구개발비 …) → tools/sgasum.json (prokr.py 가 colfill 다음에 읽는다). AI 없음
3분기보고서 손익계산서에서 매출총이익과 영업이익 사이의 줄을 모두 더한 것이 매출총이익 − 영업이익과 같고, 그 줄이 모두 비용이면
 판관비 = 매출 − 원가 − 영업이익. 같은 회사의 다른 분기도 같은 셈으로 채운다(한 줄만 읽어 작게 든 칸도 바로잡는다). LG이노텍처럼 '매출원가를 제외한 영업비용'으로 적은 곳도 같다
사이에 수익 줄(기타영업수익, 지분법이익)이 섞인 회사는 이번 석 달과 1년 전 석 달만, 비용 줄을 더해 채운다
python3 -B tools/sgasum.py <보고서 폴더>"""
import collections, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/audit'); os.environ['FILINGS'] = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil'; import base as B
sq = lambda n: re.sub(r'\s|^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\.|\((?:주석?|\*)[^)]*\)|,?주석?[\d,]+$', '', n)
COST = re.compile(r'판매|판관|관리비|관리원가|연구|개발|물류|대손|손상차손$|손상차손(?:과)?\(?환입\)?$|재산관리|매출원가를제외한영업비용|광고|인건비|상각비|영업비용|보증'); INC = re.compile(r'수익|이익'); near = lambda a, b, r: abs(a - b) <= max(.15, .005 * abs(r))
def main():
    F = B.Fin(); O, n = {}, collections.Counter(); Q = F.Q; OUT = {}
    for t, v in F.co.items():
        r = F.row(t, '2026Q3')
        if not r or v[4] != '12': continue
        g = lambda q, k: F.g(t, q, k); gap = lambda q: None if None in (g(q, 'rev'), g(q, 'cogs'), g(q, 'op')) else g(q, 'rev') - g(q, 'cogs') - g(q, 'op')
        z = gap('2026Q3')
        if z is None or z <= 0 or abs(z) < .002 * abs(g('2026Q3', 'rev') or 1): continue
        s = g('2026Q3', 'sga')
        if s is not None and near(s, z, z): continue
        I = B.income(B.text(t), v[3] == '연결'); a = next((i for i, x in enumerate(I) if re.match('매출총', sq(x[0]))), None); b = next((i for i, x in enumerate(I) if re.match('영업(?:이익|손실|순?손익)', sq(x[0]))), None)
        if s is None and a is None and b is not None:   # '판매비와 관리비' 한 줄이 그대로 있는데 매출총이익 줄이 없거나(이녹스) 원가 밖에 이자비용과 대손이 더 있는 곳(리드코프)
            c = next((i for i, x in enumerate(I) if re.match('매출원가', sq(x[0]))), None); M = I[c + 1:b] if c is not None and c < b else []; M = [(sq(k), w) for k, w in M if not re.match('매출총', sq(k))]; S = [w for k, w in M if re.search('판매.*관리비|^일반관리비', k)]
            if len(S) == 1 and abs(sum(abs(w[0]) for _, w in M) - z) <= max(.6, .015 * z): O[t] = {'2026Q3': round(abs(S[0][0]), 3), **({'2025Q3': round(abs(S[0][2]), 3)} if gap('2025Q3') and abs(sum(abs(w[2]) for _, w in M) - gap('2025Q3')) <= max(.6, .015 * gap('2025Q3')) else {})}; n['한 줄 그대로'] += 1; continue
        if a is None and b is not None and s is not None and (c0 := next((i for i, x in enumerate(I) if re.match('매출원가', sq(x[0]))), None)) is not None and c0 < b:   # 매출총이익 줄이 없는 표 (일동홀딩스, 리가켐바이오)
            E = [(re.sub(r'\s*\((?:주석?|\*)?[\d,]*[^)]*\)', '', k0).strip(), w) for k0, w in I[c0 + 1:b] if COST.search(sq(k0)) and not re.search(r'판매.*관리비|판관비|일반관리비', sq(k0)) and abs(w[0]) >= .003 * abs(g('2026Q3', 'rev') or 1) and w[0] > 0]
            if E and abs(sum(w[0] for _, w in E) + s - z) <= max(1, .05 * abs(z)): OUT[t] = [[k0, round(w[0], 2), round(w[2], 2)] for k0, w in E]
        if a is None or b is None or b <= a: continue
        M = [(sq(k), w) for k, w in I[a + 1:b]]; got = {}
        if s is not None and any(re.search(r'판매.*관리비|판관비|판매관리비', k) and near(abs(w[0]), s, s) for k, w in M): n['판관비 줄이 따로 있음'] += 1; E = [(re.sub(r'\s*\((?:주석?|\*)[^)]*\)', '', k0).strip(), w) for k0, w in I[a + 1:b] if COST.search(sq(k0)) and not re.search(r'판매.*관리비|판관비|판매관리비', sq(k0)) and abs(w[0]) >= .003 * abs(g('2026Q3', 'rev') or 1)]; E and abs(sum(abs(w[0]) for _, w in E) + s - z) <= max(1, .03 * abs(z)) and OUT.update({t: [[k0, round(abs(w[0]), 2), round(abs(w[2]), 2)] for k0, w in E]}); continue   # 연구개발비를 판관비 밖에 적은 회사는 회사가 적은 판관비 그대로
        for j, q in ((0, '2026Q3'), (2, '2025Q3')):
            GP, OP = I[a][1][j], I[b][1][j]; G = GP - OP; neg = sum(w[j] < 0 for k, w in M) > len(M) / 2; sg = -1 if neg else 1; L = [(k, sg * w[j] if not INC.search(k) or '환입' in k else -w[j]) for k, w in M]   # 비용을 모두 음수로 적은 표면 부호를 뒤집는다
            if '손실' in sq(I[b][0]) and '이익' not in sq(I[b][0]) and OP > 0: G = GP + OP
            # 합계 줄 밑에 속을 다시 적은 표: 첫 줄이 이미 전부다
            if L and near(L[0][1], G, G) and COST.search(L[0][0]): got[q] = ('all', L[0][1], G); continue
            S = sum(w if COST.search(k) else 0 for k, w in L); T = sum(w for _, w in L)
            if near(T, G, G) and L and all(COST.search(k) or INC.search(k) for k, _ in L): got[q] = ('all' if all(COST.search(k) for k, _ in L) else 'mix', S, G)
        k = got.get('2026Q3')
        if not k: n['못 맞춤'] += 1; continue
        if k[0] == 'all' and abs(k[2] - z) <= max(.7, .015 * abs(z)): O[t] = {q: round(gap(q), 3) for q in Q if q >= '2021' and gap(q) is not None and gap(q) > 0}; n['모든 분기'] += 1
        elif k[0] == 'mix' and abs(k[2] - z) <= max(.7, .015 * abs(z)): O[t] = {q: round(x[1], 3) for q, x in got.items() if x[0] == 'mix'}; n['석 달만'] += 1
        else: n['다름'] += 1
    json.dump(O, open(H + '/sgasum.json', 'w'), separators=(',', ':')); json.dump(OUT, open(H + '/../src/sgaout.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True); print('판관비 밖에 연구개발비 따위를 따로 적은 회사', len(OUT)); print('여러 줄로 나눠 적은 판관비', len(O), dict(n)); return O
if __name__ == '__main__':
    O = main()
    if '-v' in sys.argv:
        for t, v in O.items(): print(t, v.get('2026Q3'), v.get('2026Q2'), v.get('2025Q3'))
