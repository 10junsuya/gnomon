#!/usr/bin/env python3
"""결산을 1년에 두 번이나 네 번 하는 회사(대부분 리츠)의 매출과 이익을 보고서에 적힌 기간 그대로 → src/reit9.json {종목: {no, r: [['2026.07~2026.09', 매출, 영업이익, 순이익], ...]}} (억 원, AI 없음)
python3 reit9.py <3분기보고서 폴더>. fiscal.py 다음에. 화면은 재무 표 아래(ProNumx.jsx Gap)"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
PER = re.compile(r'제 ?\d+ ?기[^\n]*?(20\d\d)\.(\d\d)\.\d\d 부터 (20\d\d)\.(\d\d)\.\d\d 까지')
ROW = [re.compile(p) for p in (r'(?:영업수익|매출액?|수익\(매출액\))$', r'영업(?:이익|손실|손익)(?:\(손실\))?$', r'(?:연결)?(?:당기|반기|분기|당분기|당반기)순(?:이익|손실|손익)(?:\(손실\))?$')]
def one(s, con):
    for p in ('24' if con else '42'):
        for m in re.finditer(rf'(?ms)^## {p}-\d+\. [^\n]*손익[^\n]*\n(.*?)(?=^## |\Z)', s):
            b = m[1]; P = PER.findall(b[:900]); u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', b[:900]); u = Y.U.get(u[1] if u else '원'); two = '3개월' in b[:900]
            if not P or not u: continue
            V = [None] * 3
            for l in b.split('\n'):
                c = [x.strip() for x in l.split('|')]; n = re.sub(r'\s|\(주[^)]*\)|^[IVXⅠ-Ⅹ\d.]+', '', c[0]); v = [Y.num(x) for x in c[1:]]
                for i, r in enumerate(ROW):
                    if V[i] is None and r.match(n) and len(v) == len(P) * (2 if two else 1) and None not in v: V[i] = v[::2] if two and all(v[j] == v[j + 1] for j in range(0, len(v), 2)) else v if not two else None
            if V[0] and V[1]: return [[f'{a}.{b_}~{c_}.{d}', *(round(V[i][k] * u, 1) if V[i] else None for i in range(3))] for k, (a, b_, c_, d) in enumerate(P)]
        if con: return None
    return None
if __name__ == '__main__':
    FY = json.load(open(H + '/fy.json')); s0 = open(H + '/../public/prokr.js', encoding='utf8').read(); co = json.JSONDecoder().raw_decode(s0[s0.index('{'):])[0]['co']; O = {}
    for c, z in FY.items():
        f = f'{sys.argv[1]}/{c}.txt.gz'
        if 'off' not in z or c not in co or not os.path.exists(f): continue
        s = gzip.open(f, 'rt', errors='replace').read(); j = s.find('\n=== ', 5); s = s[:j] if j > 0 else s; r = one(s, co[c][3] == '연결'); m = re.search(r'rcpNo=(\d{14})', s[:400])
        if r and r[0][0].endswith('2026.09'): O[c] = {'no': m and m[1], 'r': r}
    json.dump(O, open(H + '/../src/reit9.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('적힌 기간 그대로 읽은 회사', len(O)); '--show' in sys.argv and [print(c, co[c][0], O[c]['r']) for c in O]
