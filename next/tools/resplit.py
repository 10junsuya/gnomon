#!/usr/bin/env python3
"""tools/resplit.txt → src/resplit.json {종목: [무엇이 바뀌었나, 근거, 3분기보고서의 지난해 칸도 새 기준이면 1]}. 근거가 3분기보고서에 글자 그대로 있을 때만. 새 보고서가 오면 표를 다시 쓴다. python3 -B tools/resplit.py <보고서 폴더>"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); O = {}; bad = []; nb = lambda s: re.sub(r'\s', '', s)
for l in open(H + '/resplit.txt', encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    t, w, q = l.rstrip('\n').split('|', 2); r = int(t.endswith('+')); t = t[:6]; p = f'{sys.argv[1]}/{t}.txt.gz'
    if os.path.exists(p) and nb(q) in nb(gzip.open(p, 'rt', encoding='utf8', errors='ignore').read()): O[t] = [w, q, r]
    else: bad.append(t)
json.dump(O, open(H + '/../src/resplit.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('나누는 기준이 바뀐 회사', len(O), '근거를 못 찾아 뺌', bad)
