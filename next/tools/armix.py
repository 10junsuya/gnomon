#!/usr/bin/env python3
"""매출채권 칸에 다른 받을 돈까지 든 회사: 재무상태표의 줄 이름이 '매출채권 및 기타채권'인 곳. 화면의 3분기 매출채권 값과 그 줄의 값이 같을 때만 → src/armix.json {종목: 줄 이름}. python3 -B tools/armix.py <보고서 폴더>"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; j = P['cols'].index('ar'); O = {}; n = collections.Counter(); SC = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1}
for c, v in P['co'].items():
    i = P['Q'].index('2026Q3') - v[6]; r = v[7][i] if 0 <= i < len(v[7]) else None; f = f'{sys.argv[1]}/{c}.txt.gz'
    if not r or not r[j] or not os.path.exists(f): continue
    t = gzip.open(f, 'rt', encoding='utf8', errors='replace').read(); n['봄'] += 1; hit = ''
    for k in (('2', '4') if v[3] == '연결' else ('4', '2')):
        m = re.search(rf'(?m)^## {k}-1\. .*재무상태표.*$', t)
        if not m: continue
        b = t[m.end():].split('\n## ', 1)[0]; u = SC.get(re.sub(r'\s', '', (re.search(r'단위\s*[:：]?\s*([가-힣 ]+원|원)', b) or ['', '원'])[1]), 1e-8)
        for l in b.split('\n'):
            z = [x.strip() for x in l.split('|')]; nm = re.sub(r'\([^)]*\)|^[\s\dⅠ-Ⅹ.]+', '', z[0]).strip()
            if len(z) > 1 and '채권' in nm and re.match(r'^\(?[\d,]+\)?$', z[1]) and abs(int(re.sub(r'\D', '', z[1])) * u - r[j]) <= max(.06, .5 if r[j] >= 1000 else 0):
                hit = nm; break
        if hit: break
    if not hit: n['줄을 못 찾음'] += 1; continue
    if re.search(r'기타|미수|그 ?밖', hit) and '매출' in hit: O[c] = hit; n['섞임'] += 1
    else: n['매출채권만'] += 1
json.dump(O, open(H + '/../src/armix.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(dict(n), collections.Counter(O.values()).most_common(8))
