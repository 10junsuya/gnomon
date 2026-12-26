#!/usr/bin/env python3
"""상장이 끝났거나 재무 자료(prokr.js)에 없는 회사의 이름표 → src/oldco.js (AI 없음). 고객이나 매입처로 나올 때 여섯 자리 번호 대신 이름을 보여 주려고요.
쓰기: python3 oldco.py <보고서 폴더(corpus/kr)>   factall.sh 끝에서 불러요"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); t = open(H + '/../public/prokr.js', encoding='utf-8').read(); P = json.loads(re.sub(r';?\s*$', '', t.split('window.PROKR=', 1)[1].split('\n')[0]))['co']; O = {}
for f in sorted(os.listdir(sys.argv[1])):
    c = f[:6]
    if c not in P: O[c] = re.sub(r'^\(주\)|\(주\)$|주식회사', '', json.load(gzip.open(os.path.join(sys.argv[1], f), 'rt', encoding='utf-8'))['name']).strip()
s = '// 이름만 아는 회사: 상장이 끝났거나 재무 자료가 없는 곳 (tools/oldco.py 가 만들어요)\nexport const OLDCO = ' + json.dumps(O, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(H + '/../src/oldco.js', 'w', encoding='utf-8').write(s); print('이름만 아는 회사', len(O))
