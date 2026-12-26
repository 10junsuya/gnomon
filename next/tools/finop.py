#!/usr/bin/env python3
"""받은 자료에 최근 네 분기 내내 비어 있는 영업이익(증권사, 은행 따위)과 매출을 3분기보고서의 손익계산서에서 읽는다 → finop.json. prokr.py 가 2026Q3, 2025Q3, 그리고 요약표의 2025년 한 해가 있으면 2025Q4(한 해 - 1~9월)를 채운다
{종목: {op|rev: [석 달, 1~9월, 1년 전 석 달, 1년 전 1~9월, 2025년 한 해 또는 null], no}} 억 원. python3 finop.py [분기보고서 글 폴더]"""
import gzip, json, os, re, sys
import prioryear as Y
H = os.path.dirname(os.path.abspath(__file__)); IN = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'
def year(t, k, c9):
    """요약재무정보의 [올해 1~9월, 2025년, 2024년] 에서 2025년. 첫 칸이 손익계산서의 1~9월과 맞을 때만"""
    a = re.split(r'(?m)^=== (.*?) ===$', t); b = next((a[i + 1] for i in range(1, len(a), 2) if '2026.09' in a[i]), ''); m = re.search(r'(?ms)^## \d+\. 요약재무정보(.*?)(?=^## )', b); u = None
    for l in (m[1] if m else '').split('\n'):
        z = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); u = Y.U.get(z[1], u) if z else u; c = [x.strip() for x in l.split(' | ')]
        if len(c) == 4 and u and Y.PAT[k].match(Y.name(c[0])):
            v = [Y.num(x) for x in c[1:]]
            if None not in v and Y.near(v[0] * u, c9, .003, .6): return round(v[1] * u, 1)
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; C = P['cols']; i3 = P['Q'].index('2026Q3'); old = json.load(open(H + '/finop.json')) if os.path.exists(H + '/finop.json') else {}; out = {}
    for t, v in P['co'].items():
        f = f'{IN}/{t}.txt.gz'; g = lambda k, n: (v[7][i3 - n - v[6]] or [None] * 17)[C.index(k)] if 0 <= i3 - n - v[6] < len(v[7]) else None
        if v[4] != '12' or not os.path.exists(f): continue
        K = [k for k in ('op', 'rev') if k in old.get(t, {}) or g(k, 0) is None]
        if v[2] == '보험': K = [k for k in K if k != 'rev']
        if not K or g('ni', 0) is None: continue
        x = gzip.open(f, 'rt', errors='replace').read(); R, no = Y.filing(x.replace(' | 반기보고서', ''), v[3] == '연결'); R = R.get('Q3', {}); o = {}
        for k in K:
            z = [a for a in R.get(k, []) if a is not None]
            if len(z) == 4 and abs(z[1]) >= abs(z[0]) * .05 and (k != 'rev' or 0 < z[0] < z[1] and 0 < z[2] < z[3]): o[k] = [round(a, 1) for a in z] + [year(x, k, z[1])]
        if o: o['no'] = no.get('Q3'); out[t] = o
    json.dump(out, open(H + '/finop.json', 'w'), ensure_ascii=False, separators=(',', ':')); return out, P['co']
if __name__ == '__main__':
    o, CO = main(); print('손익계산서에서 읽은 영업이익, 매출', len(o)); [print(t, CO[t][0], CO[t][2], v) for t, v in o.items()]
