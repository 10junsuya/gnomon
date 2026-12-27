#!/usr/bin/env python3
"""public/evx 에서 '부동산투자회사'를 '자회사'로 잘못 읽은 표시를 지운다(리츠 자신의 배당). proevx.py 는 고쳤고, 이것은 이미 만든 자료를 다시 만들지 않고 바로잡는 데만 쓴다. '취득목적물'을 '취득목적'으로 읽어 사고파는 까닭이 '토지 및 건물'이 된 것도 다시 읽는다
python3 -B tools/subfix.py <공시 폴더(events-kr, events-doc-kr 가 있는 곳)>"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); T = {}; sys.path.insert(0, H); import proevx as V
for f in glob.glob(sys.argv[1] + '/events-kr/list/*.json.gz'):
    for r in json.load(gzip.open(f)):
        if '투자회사' in r[3] and not re.search(r'(?<!투)자회사|종속회사', r[3]): T[r[2]] = 1
n = 0; C = set()
for f in glob.glob(H + '/../public/evx/*.js'):
    s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); k = 0
    for i in X['i']:
        if i.get('sub') == '자회사' and (i['no'] in T or i.get('no0') in T): del i['sub']; k += 1
    D = None
    for i in X['i']:
        for r in i.get('raw', []):
            if len(r) > 1 and r[0] in ('취득 목적', '처분 목적') and i['ty'] in ('inv', 'sell') and (r[1] == i['t'].replace(' 양도', '').replace(' 양수', '') or re.fullmatch(r'(?:토지|건물|부동산|기계장치|유형자산)[가-힣, ]{0,9}', r[1]) and len(r[1]) < 10):
                D = V.docs(sys.argv[1] + '/events-doc-kr', os.path.basename(f)[:-3]) if D is None else D; z = D.get(i['no'])
                if not z: continue
                q = next((y[1] for y in (V.from_doc(i['ty'], z[1], z[2]) or {}).get('raw', []) if len(y) > 1 and y[0] == r[0]), '')
                if q and q != r[1]: print('  까닭', i['no'], r[1], '→', q[:50]); r[1] = q; k += 1
    if k: open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f); n += k; C.add(f)
print('리츠 자신의 일로 바로잡음', n, '회사', len(C))
f = H + '/../public/today.js'; s = open(f, encoding='utf8').read(); a = s.index('=') + 1; X, e = json.JSONDecoder().raw_decode(s[a:]); k = 0
for r in X['r']:
    if r[2] in T and r[4] & 1: r[4] -= 1; k += 1; X['sub'].pop(r[2] + r[0], None); X['ups'].pop(r[2] + r[0], None)
if k: open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f)
print('오늘 줄', k)
