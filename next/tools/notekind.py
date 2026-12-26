#!/usr/bin/env python3
"""숫자의 속이 이름과 다른 두 가지를 보고서에서 읽는다 → notekind.json (prokr.py 가 public/prokr.js 의 kind 로 싣는다)
inv 재고의 절반 넘게가 땅이나 집인데 업종은 건설·부동산이 아닌 곳 [억 원, 재고, 이름들] (한화갤러리아: 재고 2,935억 가운데 2,495억이 용지)
rev 매출에 지분법이익이 5% 넘게 들어 있는 곳 [1~9월 억 원, 몫 %] (SK디앤디 442억, 15.0%)
주석의 합계가 우리 재고와, 몫이 우리 매출과 맞을 때만 적는다. python3 notekind.py [분기보고서 글 폴더]"""
import gzip, json, os, re, sys
import prioryear as Y
H = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'
LAND = re.compile(r'^(?:건설|개발|미착공|상품|재고)?(?:용지|토지)$|^(?:미완성|완성|미분양)(?:주택|건물|공사|상가)$|^(?:개발|분양)부동산$|^부동산$'); SUM = re.compile(r'합계|총계|소계|^계$|^재고자산$')
near = lambda a, b, r=.006: abs(a - b) <= max(.6, abs(b) * r)
def body(t): a = re.split(r'(?m)^=== (.*?) ===$', t); return next((a[i + 1] for i in range(1, len(a), 2) if '2026.09' in a[i]), '')
def stock(b, con, inv):
    for m in re.finditer(r'(?m)^## \d[\d-]*\. [^\n]*재고자산[^\n]*$', b):
        if con and '연결' not in m[0]: continue
        s = b[m.end():]; s = s[:(re.search(r'(?m)^## ', s) or re.search(r'$', s)).start()]
        L = [[z.strip() for z in l.split(' | ')] for l in s.split('\n') if ' | ' in l]; R = [(re.sub(r'\s|\(.*?\)', '', c[0]), [Y.num(z) for z in c[1:]]) for c in L]
        for u in (1e-8, 1e-5, 1e-2):
            for i, (n, v) in enumerate(R):   # 합계 줄에서 우리 재고와 같은 칸
                if not SUM.search(n): continue
                for j, x in enumerate(v):
                    if x is None or not near(x * u, inv): continue
                    k = max((q + 1 for q in range(i) if SUM.search(R[q][0])), default=0); P = [(a, w[j] * u) for a, w in R[k:i] if len(w) > j and w[j]]
                    g = [(a, w) for a, w in P if LAND.match(a) and w > 0]; t = sum(w for _, w in g)
                    if near(sum(w for _, w in P), inv, .02) and t >= inv * .5: return [round(t, 1), inv, [a for a, _ in sorted(g, key=lambda z: -z[1])]]
                    return None
def equity(b, r9):
    for l in b.split('\n'):
        if ' | ' not in l or '지분법' not in l: continue
        c = [z.strip() for z in l.split(' | ')]; i = next((i for i, z in enumerate(c[:4]) if '지분법' in z), None)
        if i is None or i + 2 >= len(c): continue
        m = re.fullmatch(r'(\d{1,2}(?:\.\d+)?) ?%?', c[i + 2]); v = Y.num(c[i + 1])
        if not m or not v or v < 0 or float(m[1]) < 5: continue
        for u in (1e-8, 1e-5, 1e-2, 1):
            if abs(v * u / r9 * 100 - float(m[1])) <= .15: return [round(v * u, 1), float(m[1])]
def main():
    s = open(H + '/../public/prokr.js').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; C = P['cols']; out = {}; i3 = P['Q'].index('2026Q3')
    for c, x in P['co'].items():
        f = f'{D}/{c}.txt.gz'; g = lambda k, n=0: (x[7][i3 - n - x[6]] or [None] * 17)[C.index(k)] if 0 <= i3 - n - x[6] < len(x[7]) else None
        if not os.path.exists(f): continue
        b = body(gzip.open(f, 'rt', errors='replace').read()); o = {}; con = x[3] == '연결'
        if g('inv') and g('inv') > 20 and not re.search('건설|부동산|리츠', x[2]): z = stock(b, con, g('inv')); o.update({'inv': z} if z else {})
        r = ((P['n9'].get(c) or {}).get('rev') or [None])[0] or (None if None in (v := [g('rev', n) for n in (0, 1, 2)]) else sum(v))
        if r and r > 10 and x[4] == '12': z = equity(b, r); o.update({'rev': z} if z else {})
        if o: out[c] = o
    json.dump(out, open(H + '/notekind.json', 'w'), ensure_ascii=False, separators=(',', ':')); return out, P
if __name__ == '__main__':
    o, P = main(); print('속이 다른 숫자', len(o))
    for c, v in o.items(): print(c, P['co'][c][0], P['co'][c][2], v)
