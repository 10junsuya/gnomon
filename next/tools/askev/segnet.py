#!/usr/bin/env python3
"""AI 가 쓴 질문(public/askai)의 부문 매출을 부문 표(public/ask 의 seg_rev, 부문끼리 판 것을 뺀 값)와 같은 값으로 맞춘다. python3 tools/askev/segnet.py [보기만]
같은 부문을 개요와 대본은 5,583억, 질문은 6,637억으로 말하던 것(씨에스윈드). 이름과 기간이 같고 두 해 값이 모두 다를 때만 바꾸고, 늘고 준 방향이 뒤집히면 그 질문을 뺀다. 두 번 돌려도 같다"""
import glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)) + '/../../public/'; dry = len(sys.argv) > 1
def load(f): s = open(f, encoding='utf8').read(); i = s.index(']=') + 2; return s[:i], json.loads(s[i:].rstrip().rstrip(';'))
key = lambda n: re.sub(r'\s|부문|사업부?|\(.*?\)', '', n)
def won(v):
    v = abs(v)
    if v >= 1e4 - .5: r = round(v); return f'{r // 10000:,}조' + (f' {r % 10000:,}억' if r % 10000 else '') + ' 원'
    return (f'{round(v):,}억 원' if v >= 9.95 else f'{v:.1f}'.replace('.0', '') + '억 원')
def val(s):
    m = re.fullmatch(r'(?:([\d,]+)조)? ?(?:([\d,.]+)억)? ?원', s.strip())
    return ((float(m[1].replace(',', '')) * 1e4 if m[1] else 0) + (float(m[2].replace(',', '')) if m[2] else 0)) if m else None
JO = {'은': '는', '이': '가', '을': '를', '과': '와'}
C = D = 0
for f in sorted(glob.glob(H + 'askai/*.js')):
    c = f[-9:-3]; g = f'{H}ask/{c}.js'
    if not os.path.exists(g): continue
    head, o = load(f); E = {(key(e[1]), e[5]): e for e in load(g)[1].get('e', []) if e[0] == 'seg_rev'}; Q = []; ch = 0
    for q in o['q']:
        sub = {}; drop = 0
        for e in q.get('ev', []):
            m = re.match(r'(.+?)(?: 부문| 사업)?,? 매출(?: \((.+?)\))?$', e[0].replace('부문 매출', ' 매출'))
            if not m: continue
            per = m[2] or ('1~9월' if '1~9월' in q['q'] else '3분기'); per = '3분기' if '3분기' in per else per; z = E.get((key(m[1]), per)); a, b = val(e[1]), val(e[2]) if len(e) > 2 and e[2] else None
            if not z or a is None or b is None or z[3] is None or abs(a - z[2]) <= max(1, z[2] * .003): continue
            if a < z[2] * .5 or a > z[2] * 3: continue
            if (a - b) * (z[2] - z[3]) <= 0 or abs(z[2] / z[3] - 1) < .02 <= abs(a / b - 1) - .01: drop = 1; print('뺌', c, e, z[1:4]); break
            sub[e[1]] = won(z[2]); sub[e[2]] = won(z[3])
        if drop: D += 1; ch = 1; continue
        if sub:
            C += 1; ch = 1; print('바꿈', c, sub)
            pat = re.compile('|'.join(re.escape(k) for k in sorted(sub, key=len, reverse=True))); q['q'] = pat.sub(lambda m: sub[m[0]], q['q']); q['ev'] = [[x[0], *[sub.get(v, v) for v in x[1:]]] if '매출' in x[0] else x for x in q['ev']]; q['s'] = sorted({*q.get('s', []), *sub.values(), *[v.replace('억 원', '억원') for v in sub.values()]})
            if re.search(r'매출의|배로|%', q['q']): print('   눈으로 볼 것:', q['q'])
        Q.append(q)
    if ch and not dry: o['q'] = Q; open(f, 'w', encoding='utf8').write(head + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + ';')
print('AI 질문의 부문 매출: 맞춤', C, '뺌', D)
