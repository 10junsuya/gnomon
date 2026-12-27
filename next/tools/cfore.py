#!/usr/bin/env python3
"""회사가 지난해 1~9월 영업현금흐름을 다시 적은 곳 → src/cfore.json {종목: [이번 보고서의 1년 전 값, 지난해 분기 셋의 합, 원문 줄, 접수번호]} (억 원, AI 없음)
파커스: 지난해 분기를 더하면 −3.4억(나감)인데 이번 보고서의 1년 전 칸은 2.9억(들어옴). 화면의 분기 칸은 그때 낸 보고서의 값이라, 다시 적었다는 말을 붙인다
1억 원과 2%보다 크게 다른 것만. 부호만 뒤집힌 것(회사가 괄호를 빠뜨린 것)과 이번에 연결 재무제표를 안 낸 회사는 뺀다.  python3 cfore.py <3분기보고서 폴더>"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import cf9
if __name__ == '__main__':
    s0 = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s0[s0.index('{'):])[0]; k = P['cols'].index('cfo'); O = {}; n = 0
    for c, v in P['co'].items():
        f = f'{sys.argv[1]}/{c}.txt.gz'
        if v[4] != '12' or not v[7] or not os.path.exists(f): continue
        g = lambda q: (lambda j: v[7][j][k] if 0 <= j < len(v[7]) and v[7][j] else None)(P['Q'].index(q) - v[6]); A, B = ([g(f'{y}Q{j}') for j in (1, 2, 3)] for y in (2025, 2026))
        if None in A: continue
        s = gzip.open(f, 'rt', errors='replace').read(); j = s.find('\n=== ', 5); s = s[:j] if j > 0 else s; con = v[3] == '연결'
        if con and not re.search(r'(?m)^## 2-\d+\. ', s): continue
        z = cf9.one(s, con); a = sum(A)
        if not z: continue
        n += 1
        if None not in B and abs(sum(B) - z[0]) > max(1, .02 * abs(z[0])): continue   # 올해 값부터 안 맞으면 다른 줄을 읽은 것
        if abs(a - z[1]) > max(1, .02 * abs(z[1])) and abs(a + z[1]) > max(.06, .003 * abs(z[1])): m = re.search(r'rcpNo=(\d{14})', s[:400]); O[c] = [z[1], round(a, 2), z[2], m and m[1]]
    json.dump(O, open(H + '/../src/cfore.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('본 회사', n, '지난해 영업현금흐름을 다시 적은 회사', len(O)); [print(c, P['co'][c][0], *O[c][:3]) for c in O]
