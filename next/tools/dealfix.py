#!/usr/bin/env python3
"""공시를 고쳐 낸 뒤의 값: public/fact 의 계약과 투자(deal)가 옛 공시의 금액이나 끝나는 날을 들고 있으면 새 값을 → src/dealfix.json {옛 접수번호: [새 접수번호, 고친 날, 금액(원) 또는 0, 끝나는 날 또는 '']}
공시 줄(public/evx)에서 같은 갈래, 같은 이름(그리고 계약은 같은 상대)이면서 고친 공시라고 표시된 것(old, fix)만 잇는다. 이름이 같은 줄이 여럿이라 어느 것인지 모르면 잇지 않는다. python3 -B tools/dealfix.py"""
import glob, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); out = {}; n = {'inv': 0, 'con': 0}
sq = lambda s: re.sub(r'[\s()㈜.,]|주식회사|\(주\)', '', str(s or ''))
for f in sorted(glob.glob(H + '/../public/fact/*.js')):
    c = os.path.basename(f)[:-3]; p = f'{H}/../public/evx/{c}.js'
    if not os.path.exists(p): continue
    s = open(f, encoding='utf8').read()
    if '"deal"' not in s: continue
    i = s.index(']={') + 2; F = json.JSONDecoder().raw_decode(s[i:])[0]; E = open(p, encoding='utf8').read(); L = json.JSONDecoder().raw_decode(E[E.index(']={') + 2:])[0]['i']
    for d in F.get('deal') or []:
        if d.get('k') not in n or not d.get('no') or not d.get('live'): continue
        me = [e for e in L if d['no'] in (e['no'], e.get('no0'))]
        same = [e for e in L if e['ty'] == d['k'] and not e.get('off') and e['no'] > d['no'] and sq(e['t']) == sq(me[0]['t'] if me else d.get('n')) and (d['k'] == 'inv' or sq(e.get('who')) == sq(me[0].get('who') if me else d.get('w')))]
        # 같은 이름의 새 줄: 스스로 고친 공시라고 적혔고, 금액이나 끝나는 날 가운데 하나는 옛것과 같아야 한다
        new = [e for e in same if (e.get('old') or e.get('fix')) and (e.get('amt') and abs(e['amt'] - (d.get('a') or 0)) <= 1e6 or e.get('end') and e.get('end') == d.get('e'))]
        if me and me[0]['no'] != d['no']: new = new or me[:1]
        if not new: continue
        z = max(new, key=lambda e: e['no']); a, e = z.get('amt') or 0, z.get('end') or ''
        if (a and d.get('a') and abs(a - d['a']) > 1e6) or (e and d.get('e') and e != d['e']): out[d['no']] = [z['no'], max([x[0] for x in z.get('fix') or []] + [z['d']]), a, e]; n[d['k']] += 1
# 7월 뒤에 맺은, 매출의 10%를 넘는 공급계약의 수와 합(억 원). fact 의 계약 표에는 빠진 줄이 있어 공시 줄에서 센다. 해지된 것(live.json)과 자회사 것은 뺀다. 둘 이상인 곳만
OVER = json.load(open(H + '/../src/live.json', encoding='utf8'))['over']; many = {}
for f in sorted(glob.glob(H + '/../public/evx/*.js')):
    E = open(f, encoding='utf8').read(); L = json.JSONDecoder().raw_decode(E[E.index(']={') + 2:])[0]['i']
    C = [e for e in L if e['ty'] == 'con' and e['d'] >= '20260701' and not e.get('off') and not e.get('sub') and (e.get('pct') or 0) >= 10 and e.get('amt') and not any(OVER.get(n) and OVER[n][0] != 'part' for n in (e['no'], e.get('no0')) if n)]
    K = {}
    for e in C: K.setdefault((sq(e['t']), sq(e.get('who')), e['amt'], e['d']), e)
    if len(K) > 1: many[os.path.basename(f)[:-3]] = [len(K), round(sum(e['amt'] for e in K.values()) / 1e8, 2)]
out = {'fix': out, 'many': many}
json.dump(out, open(H + '/../src/dealfix.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('고쳐진 계약과 투자', len(out['fix']), n, '큰 계약이 여럿인 곳', len(many))
