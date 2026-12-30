#!/usr/bin/env python3
"""비교 화면의 '왜 이 회사와 견주나'(public/near) 말을 다듬는다. pronear.py 를 다시 돌린 날에도 뒤에 한 번. AI 없음
① 같은 고객에 자기나 상대의 (옛) 이름이 나오던 것을 뺀다(LIG디펜스앤에어로스페이스의 'LIG넥스원'). 옛 이름은 지금 이름으로 ② 보험사끼리의 까닭이 '자산운용'이던 것은 보험으로 ③ 제품이 아닌 낱말(결성, 제작, 보수와)은 뺀다
python3 -B tools/whytidy.py [--dry]"""
import collections, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import custname as N
PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode; s = open(PUB + '/prokr.js', encoding='utf8').read(); P = dec(s[s.index('{'):])[0]['co']; NAME = {N.nk(v[0]): t for t, v in P.items()}; C = collections.Counter(); dry = '--dry' in sys.argv; W = set()
VOID = {'결성', '제작', '보수와', '공업', '기초', '구매품', '도매', '제품', '상품', '기타', '사업', '판매', '제조', '용역', '투자매매'} - {'투자매매'}
def ins(a, b):
    n = lambda t: P[t][0]; big = lambda t: '보험' in P[t][2]
    if not (big(a) and big(b)): return ''
    f = lambda t: '손해보험' if re.search('손해|화재|해상|손보', n(t)) else '재보험' if '재보험' in n(t) or '코리안리' in n(t) else '생명보험' if re.search('생명|라이프', n(t)) else '보험'
    return f(a) if f(a) == f(b) else '보험'
for p in sorted(glob.glob(PUB + '/near/*.js')):
    t = os.path.basename(p)[:-3]; z = open(p, encoding='utf8').read(); a = z.index(']=') + 2; o, e = dec(z[a:]); old = json.dumps(o)
    if t not in P: continue
    for x in o:
        if x[0] not in P: continue
        R = []
        for r in x[1] or []:
            if r[0] == 'c':
                L = []
                for n in r[1:]:
                    k = N.A.get(N.nk(n)); c = (k and k[0]) or NAME.get(N.nk(n)) or ''
                    if c in (t, x[0]): C['① 자기 이름'] += 1; W.add(t); continue
                    n2 = n if N.nk(n) not in N.OLD else P[c][0] if c in P else k[1] if k else n
                    if n2 != n: C['① 옛 이름'] += 1
                    if n2 not in L: L.append(n2)
                if L: R.append(['c', *L])
            elif r[0] == 'p':
                w = ins(t, x[0]) if '자산운용' in r[1:] else ''; L = [q for q in r[1:] if q not in VOID and not (w and q == '자산운용')]
                if w: L = [w] + [q for q in L if q != w]; C['② 보험'] += 1; W.add(t)
                if len(L) < len(r) - 1 and not w: C['③ 제품이 아닌 낱말'] += 1
                if L: R.append(['p', *L])
            else: R.append(r)
        x[1] = R
    if json.dumps(o) != old and not dry: open(p, 'w', encoding='utf8').write(z[:a] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + z[a + e:])
print(dict(C), '회사', len(W))
