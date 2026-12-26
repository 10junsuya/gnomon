#!/usr/bin/env python3
"""분기보고서의 '최대주주 및 특수관계인의 주식소유 현황' 첫 줄에서, 최대주주가 상장회사인 곳 → tools/parent.json {종목: [최대주주 종목, 이름, 지분율 %, 접수번호]}
최대주주가 회생이나 부도에 들어갔을 때 그 자회사의 질문과 대본에서도 말하려고 쓴다 (tools/bigev.mjs). python3 tools/parent.py [보고서 글 폴더:다른 폴더 …]"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr:/tmp/filings-kr').split(':')
s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1])['co']
norm = lambda z: re.sub(r'\(주\)|㈜|주식회사|\s|\(.*?\)', '', z); N = {}
for t, v in P.items(): N.setdefault(norm(v[0]), []).append(t)
R, n = {}, 0
for f in sorted((f for d in SRC for f in glob.glob(d + '/*.txt.gz')), key=lambda f: os.path.basename(f)):
    t = os.path.basename(f)[:-7]
    if t in R or t not in P: continue
    L = gzip.open(f, 'rt', errors='ignore').read().split('\n')
    if '2026.09' not in L[0]: continue
    i = next((i for i, l in enumerate(L) if '최대주주 및 특수관계인' in l and '소유' in l and len(l) < 120), None)
    if i is None: continue
    for l in L[i:i + 14]:
        c = [z.strip() for z in l.split('|')]
        if len(c) >= 6 and re.search(r'^(최대 ?주주|본인|최대 ?주주 ?\(?본인\)?|본인\(최대주주\))', c[1]) and re.search('보통', c[2]):
            n += 1; k = N.get(norm(c[0]))
            if k and len(k) == 1 and k[0] != t:
                p = [float(z) for z in c[3:] if re.fullmatch(r'\d{1,2}(\.\d+)?|100(\.0+)?', z)]; R[t] = [k[0], P[k[0]][0], p[-1] if p else None, re.search(r'rcpNo=(\d{14})', L[0])[1]]
            break
json.dump(R, open(H + '/parent.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('읽은 곳', n, '상장회사가 최대주주', len(R))
