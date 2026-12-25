#!/usr/bin/env python3
"""비교 화면이 쓰는 분기마다의 보고서 번호. 정기보고서 목록에서 회사 x 분기로 묶는다. 고친 보고서가 있으면 마지막 것 → public/prorc.js"""
import collections, glob, gzip, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); R = collections.defaultdict(dict)
for f in glob.glob('/tmp/ev3/events-kr/list/A-*.gz'):
    for r in json.load(gzip.open(f)):
        m = re.search(r'\((\d{4})\.(\d\d)\)', r[3])
        if m and r[0] in P['co'] and P['co'][r[0]][4] == '12' and re.search('사업보고서|분기보고서|반기보고서', r[3]) and '첨부' not in r[3] and int(m[2]) % 3 == 0:
            q = f'{m[1]}Q{int(m[2]) // 3}'; R[r[0]][q] = max(R[r[0]].get(q, ''), r[2])
out = {c: ','.join(v.get(q, '') for q in P['Q']).rstrip(',') for c, v in R.items()}
open(H + '/../public/prorc.js', 'w').write('window.PRORC=' + json.dumps(out, separators=(',', ':')) + ';'); print(len(out), sum(len(v) for v in R.values()))
