# '신규시설투자등' 공시 가운데 bigafter.json 에 든 것의 접수번호 → src/newfac.json. 짓는 투자를 '사기로 했습니다'라고 말하지 않으려고 쓴다 (bigafter.js)
# 쓰는 법: python3 tools/newfac.py <공시 글 폴더(events-doc-kr)>. bigafter.py 뒤에 돌린다
import json, gzip, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); B = json.load(open(R + '/src/bigafter.json'))
co = next(v for v in B.values() if isinstance(v, dict) and any(isinstance(x, dict) and 'ev' in x for x in v.values()))
out, miss, n = [], 0, 0
for t, v in co.items():
    I = [e[3] for e in v.get('ev', []) if e[0] == 'inv']
    if not I: continue
    p = f'{sys.argv[1]}/{t}.json.gz'; D = json.load(gzip.open(p)) if os.path.exists(p) else {}
    for no in I:
        n += 1
        if no not in D: miss += 1; continue
        if re.search('신규시설투자', D[no][1].replace(' ', '')): out.append(no)
json.dump(sorted(out), open(R + '/src/newfac.json', 'w')); print('투자', n, '새 시설', len(out), '공시 글 없음', miss)
