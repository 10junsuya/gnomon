#!/usr/bin/env python3
"""채무인수결정 공시를 셋으로 나눈다 → src/take.json {접수번호: 1 이미 떠안음(맡은 공사를 약속한 날까지 못 지어서), 2 제때 못 지으면 떠안는 조건, 0 그 밖(떠안기로 함)}
이미 떠안은 빚에 '약속한 날까지 다 지을 수 있습니까'라고 묻지 않게 (효성중공업 잠원동 3,463억). python3 -B tools/take.py <events-doc-kr 이 든 폴더>"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/evk/src'; O = {}
for f in glob.glob(SRC + '/events-doc-kr/*.json.gz'):
    for no, (d, t, x) in json.load(gzip.open(f)).items():
        if '채무인수' not in t.replace(' ', '') or d < '20250101': continue
        z = re.sub(r'\s', '', x); IF = re.search(r'책임준공[^|\n]{0,60}(?:못하는경우|불이행하는경우|않는경우|미이행시|조건부)|조건부채무인수', z)
        O[no] = 2 if IF else 1 if re.search(r'책임준공(?:의무)?(?:를|을)?(?:미이행|불이행|미준수|위반)|책임준공[^|\n]{0,30}(?:이행하지못|도과|경과)', z) else 0
json.dump(dict(sorted(O.items())), open(H + '/../src/take.json', 'w'), separators=(',', ':')); print('채무인수', len(O), {k: sum(v == k for v in O.values()) for k in (0, 1, 2)})
