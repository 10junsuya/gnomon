#!/usr/bin/env python3
"""고친 공시인데 처음 낸 글을 못 이어 둘로 남은 것을 하나로 → public/evx 를 고친다 (인바디 배당이 두 번, 전환사채가 두 번)
처음 글이 하나로 정해질 때만: 같은 갈래, 이름, 상대, 자회사, 끝나는 날이 같고 금액이 1원까지 같거나 정정표의 '고치기 전 금액'과 같다. 여럿이면 두지 않고 그대로 둔다
python3 -B tools/evlink.py   여러 번 돌려도 같다"""
import collections, glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); num = lambda z: int(re.sub(r'\D', '', str(z)) or 0); n = collections.Counter()
for f in sorted(glob.glob(H + '/../public/evx/*.js')):
    s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); I = X['i']; ch = 1; k = 0
    while ch:
        ch = 0
        for i in sorted(I, key=lambda i: i['no']):
            if not i.get('old') or not i.get('fix') or not i.get('amt') or i.get('off') or i['ty'] in ('pledge', 'law', 'own', 'guar'): continue
            B = {i['amt']} | {num(r[1]) for h in i['fix'] for r in (h[2] if len(h) > 2 and h[2] else []) if len(r) > 2 and re.search('금액|총액', r[0])}
            C = [j for j in I if j is not i and j['ty'] == i['ty'] and j['no'] < i['no'] and int(j['d']) > int(i['d']) - 10000 and j.get('amt') in B and j.get('end') == i.get('end') and j.get('who') == i.get('who') and (j.get('sub') or '') == (i.get('sub') or '') and j['t'] == i['t'] and not j.get('off')]
            if len(C) != 1: continue
            j = C[0]; i['fix'] = (j.get('fix') or []) + i['fix']; i['no0'] = j.get('no0') or j['no']; i['d'] = j['d']; i.pop('old', None)
            if j.get('old'): i['old'] = j['old']
            if j.get('a0') or j['amt'] != i['amt']: i['a0'] = j.get('a0') or j['amt']
            I.remove(j); ch = 1; k += 1; n[i['ty']] += 1; break
    if k: I.sort(key=lambda i: i['d'], reverse=True); open(f + '.n', 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:]); os.replace(f + '.n', f); n['회사'] += 1
print('두 줄이던 것을 하나로', dict(n))
