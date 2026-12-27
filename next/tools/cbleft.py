#!/usr/bin/env python3
"""만기 전에 되산 사채의 남은 금액을 src/live.json 의 left 에 넣는다 (livefil.py, live.py 뒤에). 되산 공시에 '남은 사채의 액면'이 적혀 있으면 그 값(원), 없으면 0(일부는 갚았고 남은 금액은 모름)
9월 말 보고서로 읽은 값이 있고 그 뒤에 되산 적이 없으면 그대로 둔다.  python3 tools/cbleft.py"""
import glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); P = H + '/../src/live.json'; L = json.load(open(P)); left = L['left']; n = [0, 0]
no_ = lambda i: {i['no'], i.get('no0')} | {x[1] for x in i.get('fix', [])}
for f in glob.glob(H + '/../public/evx/*.js'):
    s = open(f, encoding='utf8').read()
    if ']={' not in s: continue
    X = json.JSONDecoder().raw_decode(s[s.index(']={') + 2:])[0]['i']; bk = [i for i in X if i['ty'] == 'cbback' and '되팔' not in i['t'] and not i.get('off') and i.get('amt')]
    if not bk: continue
    for i in X:
        k = re.search(r'제 ?(\d+)회', i['t']) if i['ty'] == 'cb' and i.get('amt') and not i.get('off') and not i.get('sub') else None
        if not k: continue
        B = sorted((j for j in bk if re.match(rf'제?{k[1]}회', j['t']) and j['d'] >= i['d']), key=lambda j: (j['d'], j['no']))
        if not B or sum(j['amt'] for j in B) < .02 * i['amt']: continue
        had = next((left[x] for x in no_(i) if x in left), None)
        if had is not None and B[-1]['d'] <= '20260930' or any(x in L['over'] for x in no_(i)): continue
        v = next((int(re.sub(r'\D', '', r[1]) or 0) for r in B[-1].get('raw', []) if r[0] == '남은 사채의 액면' and re.sub(r'\D', '', r[1])), 0); v = v if 0 < v < i['amt'] else 0
        for x in no_(i):
            if x: left[x] = v
        L['unk'] = [u for u in L['unk'] if u not in no_(i)]; n[v == 0] += 1
json.dump(L, open(P, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('되산 사채: 남은 금액을 아는 것', n[0], '일부 갚았고 모르는 것', n[1])
