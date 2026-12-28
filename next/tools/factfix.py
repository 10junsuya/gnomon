#!/usr/bin/env python3
"""이름은 같지만 다른 공장이 된 가동률을 떼어 놓는다 → public/fact/*.js. factall.sh 다음에 돈다. 돌릴 때마다 같은 결과가 나온다
지난해 한 해의 생산능력과 올해 1~9월의 생산능력(한 해 치로 적은 곳도 있어 그대로와 4분의 3을 둘 다 봄)이 두 배 넘게 다르면 같은 공장이 아니다. 올해 줄을 따로 세우고 지난해 비율과 견주지 않는다
(HD건설기계: 2025년 줄은 굴착기 공장 28,140대 34.4%, 올해 줄은 엔진 공장 110,948대 72.2%)
python3 -B tools/factfix.py [fact 폴더] [--count]"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = next((a for a in sys.argv[1:] if not a.startswith('-')), H + '/../public/fact'); n = 0; ex = []
def label(q, t):
    c = [z.strip() for z in q.split('|')]; k = [z for z in c if z and not re.search(r'\d', z.replace('㈜', '')) and len(z) < 60 and z not in ('계', '합계', '소계', '-')]; return ' > '.join(dict.fromkeys(k)) or t
for f in sorted(glob.glob(D + '/*.js')):
    s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); M = X.get('make') or []; add = []; hit = 0
    for m in M:
        q, r, c = m.get('q3'), (m.get('rate') or {}).get('2025'), (m.get('cap') or {}).get('2025')
        if not q or r is None or not c or not q[1] or q[3] != m.get('u'): continue
        if min(abs(x) for x in (q[1] / c, q[1] / c / .75)) <= 2 and max(q[1] / c, q[1] / c / .75) >= .5: continue
        if any(abs(q[1] / c - z) <= .02 for z in (.25, .5)): continue   # 석 달이나 여섯 달 치 능력으로 적은 같은 공장
        w = label(q[4], m['t'])
        if not q[3] or re.search('시간|일|hr|%', q[3], re.I) or re.match(r'\W*(?:가 ?동 ?[율률]|합 ?계|모두|설비 ?이용)', w): continue   # 시간으로 잰 비율은 능력의 크기가 아니라 비율끼리 견준다
        same = any(z is not m and z.get('q3') and z['q3'][:3] == q[:3] and z['q3'][4].split('|')[-4:] == q[4].split('|')[-4:] for z in M + add); m.pop('q3'); hit += 1; ex.append((os.path.basename(f)[:-3], m['t'][:30], c, r, '→', w[:40], q[1], q[0]))
        if not same: add.append({'t': w, 'u': q[3], 'cap': {}, 'out': {}, 'rate': {}, 'ok': 2, 'q': [q[4]], 's': m.get('s', 0), 'q3': q, 'n9': 1})
    if hit:
        for m in M:   # 공장이 바뀌었으면 모두 더한 줄도 견줄 수 없다
            if m.get('s') and m.get('q3') and (m.get('rate') or {}).get('2025') is not None and m['t'] in ('모두', '합계', '계'): q = m.pop('q3'); add.append({'t': '모두 (올해 묶음)', 'u': m.get('u', ''), 'cap': {}, 'out': {}, 'rate': {}, 'ok': 2, 'q': [q[4]], 's': 1, 'q3': q, 'n9': 1})
        n += hit; X['make'] = M + add
        if '--count' not in sys.argv: open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
print('다른 공장이 된 가동률', n, '줄', len({x[0] for x in ex}), '곳'); '--count' in sys.argv and [print(*x) for x in ex]
