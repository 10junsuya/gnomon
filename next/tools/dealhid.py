#!/usr/bin/env python3
"""끝나는 날과 상대를 숨겨 공급망의 계약 목록에서 빠진 큰 공급계약을 넣는다 → public/fact 의 deal. AI 없음. factall 뒤에 한 번
이 회사 공시이고 최근 매출의 10%가 넘고, 회사가 공개를 미룬 날을 적었고 그날이 아직 안 왔고, 해지나 철회가 없는 2022년 뒤의 것만 (엘앤에프 2025년 3월 11일 3조 5,184억)
python3 -B tools/dealhid.py"""
import glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(H + '/../src/live.json', encoding='utf8')); n = []
def rd(p):
    s = open(p, encoding='utf8').read(); m = re.search(r'\]\s*=\s*\{', s); d, e = json.JSONDecoder().raw_decode(s, m.end() - 1); return s, m.end() - 1, d, e
for p in sorted(glob.glob(H + '/../public/fact/*.js')):
    t = os.path.basename(p)[:-3]; q = f'{H}/../public/evx/{t}.js'
    if not os.path.exists(q): continue
    I = rd(q)[2]['i']; C = []
    for i in I:
        h = re.sub(r'\D', '', dict(r[:2] for r in i.get('raw', []) if len(r) > 1).get('공개를 미룬 날', ''))[:8]
        if i['ty'] == 'con' and i.get('amt') and not i.get('end') and not i.get('off') and not i.get('sub') and (i.get('pct') or 0) >= 10 and i['d'] >= '20220101' and i.get('old') != 1 and h > L['asof'] and i['no'] not in L['over']: C.append(i)
    if not C: continue
    s, a, d, e = rd(p); D = d.get('deal') or []; had = {x.get('no') for x in D} | {x.get('a') for x in D}; N = [dict(k='con', n=i['t'], w=i.get('who') or '', a=i['amt'], d=i['d'], s='', e='', no=i['no'], p=i['pct'], live=1, fix=0, sub='') for i in C if i['no'] not in had and i['amt'] not in had]
    if N: d['deal'] = D + N; n += [(t, x['n'][:24], round(x['a'] / 1e8)) for x in N]; open(p, 'w', encoding='utf8').write(s[:a] + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + s[e:])
print('기간을 숨긴 큰 계약을 공급망에', len(n), '건', n[:4])
