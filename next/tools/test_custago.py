#!/usr/bin/env python3
"""큰 고객의 1년 전 값(public/fact 의 top.y)을 원문으로 다시 봐요. 셋 다 0이어야 통과.
① 1년 전 값이 같은 표의 다른 고객의 올해 값과 글자까지 같은 곳  ② 그 값의 머리줄이 한 해('2025년', '전기', '전기말')인 곳  ③ 질문과 대본이 쓰는 bigev.js 의 1년 전 값이 top.y 와 다른 곳
python3 tools/test_custago.py [fact 폴더] [--ask]     ③은 --ask 를 붙였을 때만(bigev.mjs 를 다시 돌린 뒤). FILINGS 의 3분기보고서를 읽어요"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); PUB = H + '/../public/'; ARG = [a for a in sys.argv[1:] if a != '--ask']; F = ARG[0] if ARG else PUB + 'fact'; FI = os.environ.get('FILINGS', '/tmp/filings-kr')
import proago
n_ = proago.n_; num = lambda s: re.findall(r'\d[\d,]{3,}(?:\.\d+)?', s)
def js(p): t = open(p, encoding='utf-8').read(); return json.loads(t[t.index(']=') + 2:].rstrip().rstrip(';'))
def raw(q, a):   # 그 줄에서 a 억에 맞는 숫자 글자
    return {x for x in num(q) if any(abs(float(x.replace(',', '')) * u - a) <= max(.051, a * 2e-4) for u in proago.U)}
def main():
    n = 0; one = []; two = []; three = []; gone = []; Y = {}
    for f in sorted(os.listdir(F)):
        c = f[:-3]; T = js(f'{F}/{f}').get('top') or {}
        if not T.get('y'): continue
        q = f'{FI}/{c}.txt.gz'; L = gzip.open(q, 'rt', encoding='utf-8').read().split('\n') if os.path.exists(q) else []; e = next((i for i, l in enumerate(L[1:], 1) if l.startswith('=== ')), len(L)); L = L[:e]; S = {}
        for i, l in enumerate(L): S.setdefault(n_(l)[:200], []).append(i)
        for k, v, p, w in T['y']:
            n += 1; r = T['r'][k]; Y[c, r[0]] = v; mine = raw(w, v)
            for j, o in enumerate(T['r']):
                if j != k and o[1] and '|' in o[3] and mine & raw(o[3].split(' / ')[0] if ' / ' not in w else o[3], o[1]) and n_(w)[:60] in n_(o[3]): one.append((c, r[0], v, w[:80]))
            if '|' not in w: continue
            I = S.get(n_(w)[:200]) or []
            if not I: gone.append((c, r[0], w[:60])); continue
            ok = False
            for i in I:   # 바로 위의 기간 머리줄
                for j in range(i, max(-1, i - 40), -1):
                    x = L[j]; C = [z for z in proago.cells(x) if len(z) <= 34]; D_ = [z for z in C if proago.OLD.search(z)]
                    if not D_ or re.search(r'\d,\d{3}', x) and j != i or re.search('습니다', x) and '|' not in x or re.match('주요 ?고객에 ?대한', proago.cells(x)[0]) and '정보' in proago.cells(x)[0]: continue
                    h = proago.per(' '.join(D_))
                    if j == i and h != -1 and re.search(r'\d,\d{3}', x): continue   # 값 줄 안의 말
                    ok |= h == -1; break
            if not ok and p is None: two.append((c, r[0], v, w[:80]))
    try: B = json.loads(re.search(r'\.co=(\{.*\});BIGEV', open(PUB + 'bigev.js', encoding='utf-8').read(), re.S)[1])
    except (OSError, TypeError): B = {}
    for c, o in B.items() if '--ask' in sys.argv else []:
        for z in (o.get('c'), o.get('v')):
            if z and z[3] and (c, z[0]) in Y and abs(z[3] - Y[c, z[0]]) > max(.06, z[3] * 2e-3): three.append((c, z[0], z[3], Y[c, z[0]]))
    print(f'1년 전 값 {n}개. ① 다른 고객의 올해 값 {len(one)}  ② 머리줄이 한 해 {len(two)}  ③ 질문 자료와 다름 {len(three)}  (원문 줄을 못 찾음 {len(gone)})'); [print(' ', *x) for x in (one + two + three)[:30]]
    return 1 if one or two or three else 0
if __name__ == '__main__': sys.exit(main())
