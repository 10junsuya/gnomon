#!/usr/bin/env python3
"""분기보고서의 '최대주주 및 특수관계인의 주식소유 현황' 첫 줄에서, 최대주주가 상장회사인 곳 → tools/parent.json {종목: [최대주주 종목, 이름, 지분율 %, 접수번호]}
최대주주가 회생이나 부도에 들어갔을 때 그 자회사의 질문과 대본에서도 말하려고 쓴다 (tools/bigev.mjs). python3 tools/parent.py [보고서 글 폴더:다른 폴더 …]"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr:/tmp/filings-kr').split(':')
s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1])['co']
norm = lambda z: re.sub(r'\(주\)|㈜|주식회사|\s|\(.*?\)', '', z); N = {}
for t, v in P.items(): N.setdefault(norm(v[0]), []).append(t)
LT = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', '에이 비 씨 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 제트'.split())); spell = lambda z: re.sub('[A-Z&]', lambda m: LT.get(m[0], '앤'), z)
for t, v in P.items():   # 보고서에는 한글로 적은 이름 (SFA 는 '에스에프에이')
    z = spell(norm(v[0]).upper())
    if z != norm(v[0]) and z not in N: N[z] = [t]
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
# 분기보고서에 주주 표가 없는 곳: 특수관계자 주석의 '지배기업' 아래 '이름 | 지분율' 줄 (SFA반도체 → SFA 54.95%)
for f in sorted((f for d in SRC for f in glob.glob(d + '/*.txt.gz')), key=lambda f: os.path.basename(f)):
    t = os.path.basename(f)[:-7]
    if t in R or t not in P: continue
    x = gzip.open(f, 'rt', errors='ignore').read()
    if '2026.09' not in x[:200]: continue
    x = x[:(x.find('\n=== ', 10) + 1) or len(x)]
    for m in re.finditer(r'(?m)^([^|\n]{2,30}) \| (\d{2,3}\.\d+) ?%? \|', x):
        k = N.get(norm(m[1])); h = x[max(0, m.start() - 160):m.start()]
        if k and len(k) == 1 and k[0] != t and re.search(r'\d\) ?지배 ?(?:기업|회사)[^\n]{0,60}\n', h) and not re.search('종속|관계 ?기업|공동 ?기업', h) and 30 <= float(m[2]) <= 100: R[t] = [k[0], P[k[0]][0], float(m[2]), re.search(r'rcpNo=(\d{14})', x[:400])[1]]; break
json.dump(R, open(H + '/parent.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('읽은 곳', n, '상장회사가 최대주주', len(R))
