#!/usr/bin/env python3
"""전에는 갈래가 없어 버리던 공시(출자한 회사의 해산, 자산재평가, 대출 원리금 연체, 자본잠식)를 public/evx 에 제목과 날짜로 넣는다. 본문은 받아 두지 않아 금액은 모른다(u: 1)
python3 -B tools/evmiss.py <공시 폴더(events-kr/list 가 있는 곳)>   여러 번 돌려도 같다"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
R = [(k, re.compile(r)) for k, r in V.MISS]; N = [(r'^출자법인의해산', '출자한 회사의 해산'), (r'해산사유', '해산 사유 발생'), (r'^자산재평가결과', '자산재평가 결과'), (r'^자산재평가실시', '자산재평가를 하기로 함'), (r'^대출원리금연체', '대출 원리금 연체'), (r'^자본잠식', '자본잠식 50% 이상 또는 매출액 50억 원 미만')]; A = collections.defaultdict(list)
for f in glob.glob(sys.argv[1] + '/events-kr/list/*.json.gz'):
    for r in json.load(gzip.open(f)):
        b = V.base(r[3]); k = next((k for k, z in R if z.search(b)), None)
        if k: A[r[0]].append((k, r, next((t for z, t in N if re.search(z, b)), V.plain(r[3])), V.issub(r[3]), '정정' in r[3]))
n = collections.Counter()
for c, L in A.items():
    f = H + f'/../public/evx/{c}.js'
    if not os.path.exists(f): continue
    s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); lo = min((i['d'] for i in X['i']), default='99999999'); have = {i['no'] for i in X['i']} | {h[1] for i in X['i'] for h in i.get('fix', []) if len(h) > 1} | {i.get('no0') for i in X['i']}; k = 0
    for ty, r, t, sub, fx in sorted(L, key=lambda z: z[1][2]):
        if r[2] in have or r[1] < lo or r[1] > X['d']: continue
        old = next((i for i in X['i'] if fx and i['ty'] == ty and i['t'] == t and i['d'] <= r[1]), None)
        if old: old.setdefault('fix', []).append([r[1], r[2]]); old.setdefault('no0', old['no']); old['no'] = r[2]
        else: X['i'].append(dict(d=r[1], no=r[2], ty=ty, u=1, t=t, **({'sub': '자회사'} if sub else {}), **({'old': 1} if fx else {}))); n[t] += 1
        k += 1
    if k: X['i'].sort(key=lambda i: i['d'], reverse=True); open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f); n['회사'] += 1
print('넣은 공시', dict(n))
