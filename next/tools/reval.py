#!/usr/bin/env python3
"""올해 1~9월에 토지나 건물 값을 다시 매겨(재평가) 자본이 늘어난 회사 → src/reval.json {종목: [억 원, 자기자본의 %, 원문 줄, 접수번호]} (AI 없음)
부채비율이 빚을 갚지 않고도 내려간 까닭 (흥국에프엔비 재평가잉여금 307억, 137.7% → 111.0%). 자기자본의 3%가 넘는 것만. 포괄손익계산서의 누적 칸, 세금을 뺀 줄이 있으면 그 줄
python3 reval.py <3분기보고서 폴더>       python3 reval.py --test"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
sp = lambda x: re.sub(r'\s|\((?:주|\*)[^)]*\)', '', x)
def one(s, con):
    """→ [억 원, 원문 줄]"""
    for m in re.finditer(rf'(?ms)^## {"2" if con else "4"}-\d+\. [^\n]*손익[^\n]*\n(.*?)(?=^## |\Z)', s):
        b = m[1]
        if '재평가' not in b: continue
        u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', b[:900]); u = Y.U.get(u[1] if u else '원'); L = b.split('\n'); two = any('3개월' in l and '누적' in l for l in L[:14]); G = []
        if not u: continue
        for l in L:
            c = [x.strip() for x in l.split('|')]; n = sp(c[0]); v = [Y.num(x) if x not in ('-', '') else 0 for x in c[1:]]
            if '재평가' not in n or re.search(r'확정급여|순확정|금융|파생|지분법|투자부동산평가|재분류|법인세|손상차손', n) or None in v or len(v) < (4 if two else 2): continue
            G.append((v[1] if two else v[0], l.strip()))
        G = [g for g in G if g[0]]
        if G: g = min(G, key=lambda g: abs(g[0])); return [round(g[0] * u, 2), g[1][:200]]
    return None
def test():
    a = one('## 2-2. 연결 포괄손익계산서\n(단위 : 원)\n | 제 1 기 | 제 0 기\n | 3개월 | 누적 | 3개월 | 누적\n재평가잉여금 | 0 | 30,737,045,277 | 0 | 0\n확정급여제도의 재평가요소 | 1 | 2 | 3 | 4\n', True); assert a and a[0] == 307.37, a; print('시험 통과')
def main(src):
    s0 = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s0[s0.index('{'):])[0]; O = {}; K = P['cols'].index('eq'); Q = P['Q'].index('2026Q3')
    for c, v in P['co'].items():
        f = f'{src}/{c}.txt.gz'; r = v[7][Q - v[6]] if v[7] and 0 <= Q - v[6] < len(v[7]) else None
        if not r or not r[K] or r[K] <= 0 or v[4] != '12' or not os.path.exists(f): continue
        s = gzip.open(f, 'rt', errors='replace').read(); j = s.find('\n=== ', 5); s = s[:j] if j > 0 else s; z = one(s, v[3] == '연결' and bool(re.search(r'(?m)^## 2-\d+\. ', s)))
        if z and .03 < z[0] / r[K] < .9: m = re.search(r'rcpNo=(\d{14})', s[:400]); O[c] = [z[0], round(z[0] / r[K] * 100, 1), z[1], m and m[1]]
    json.dump(O, open(H + '/../src/reval.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('올해 재평가로 자본이 3% 넘게 는 회사', len(O)); [print(c, P['co'][c][0], *O[c][:3]) for c in O]
if __name__ == '__main__': test() if '--test' in sys.argv else main(sys.argv[1])
