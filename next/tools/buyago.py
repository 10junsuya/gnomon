#!/usr/bin/env python3
"""원재료 표와 매출 표의 앞 해 금액. 같은 줄에 '2025년 | 2024년 | 2023년'이 나란히 있을 때만 읽는다. profact.py 가 부른다
믿는 조건: 원문에서 그 줄을 찾고, 그 위 다섯 줄 안에 올해와 앞 해가 차례로 적힌 머리가 있고, 줄의 숫자 칸 수가 해의 수로 나누어떨어지고, 올해 금액이 첫 묶음에 있을 때
python3 buyago.py --test"""
import re, sys
U = (1e-8, 1e-5, 1e-2, 1, 1e-4, 1e-6)   # 원, 천원, 백만원, 억원, 만원, 백원
sp = lambda s: re.sub(r'\s', '', s)
def num(c):
    c = sp(c).rstrip('%'); m = re.fullmatch(r'(\(|[-△▲−])?(\d[\d,]*(?:\.\d+)?)\)?', c)
    if c in ('-', '−', '–', '―'): return 0.
    return None if not m else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
def tail(cells):
    """줄 끝의 숫자 칸들. 끝에 붙은 글(매입처, 비고)은 버려요"""
    v = [num(c) for c in cells]
    while v and v[-1] is None: v.pop()
    k = len(v)
    while k and v[k - 1] is not None: k -= 1
    return v[k:]
def heads(L, i, y):
    """그 줄 위의 머리에서 해가 몇 개인지. 올해가 첫째이고 앞 해가 둘째일 때만"""
    for j in range(i - 1, max(-1, i - 60), -1):
        if '|' not in L[j]: return 0
        c = [sp(x) for x in L[j].split('|')]; Y = [m[1] for x in c for m in [re.match(r"^(?:제?\d+\(?당?기?\)?\(?)?[‘']?(20\d\d(?=년|\.|\)|$)|\d\d(?=년|\)))(?!.*[~∼-].*분기)", x)] if m and 15 < int(m[1]) % 100 < 40]
        G = [int(m[1]) for x in c for m in [re.match(r'^제?(\d{1,2})(?:\(당\))?기', x)] if m]
        if len(set(Y)) > 1: Y = list(dict.fromkeys(Y)); return len(Y) if int(Y[0]) % 100 == y % 100 and all(int(a) - int(b) == 1 for a, b in zip(Y, Y[1:])) else 0
        if len(set(G)) > 1: G = list(dict.fromkeys(G)); return len(G) if all(a - b == 1 for a, b in zip(G, G[1:])) else 0
    return 0
def index(text):
    L = text.split('\n'); D = {}
    for i, l in enumerate(L):
        if '|' in l: D.setdefault(sp(l), []).append(i)
    return L, D
def ago(ix, q, a, y):
    """원문 줄 q (여럿이면 ' // ')의 올해 금액이 a(억)일 때 앞 해 금액(억)"""
    L, D = ix
    if not a or a <= 0: return None
    S = q.split(' // '); R = []
    for s in S:
        k = sp(s); I = D.get(k) or ([D[z][0] for z in D if len(k) > 25 and (z.endswith(k) or z.startswith(k))][:2])
        if not I: return None
        i = I[0]; n = heads(L, i, y); v = tail(s.split('|')) or []
        if not n or len(v) < 2 or len(v) % n: return None
        R.append((n, v))
    if len({(n, len(v)) for n, v in R}) != 1: return None
    n, w = R[0][0], len(R[0][1]) // R[0][0]
    for j in range(w):
        t = sum(v[j] for _, v in R)
        if t > 0 and any(abs(t * u / a - 1) < .0006 or abs(t * u - a) < .006 for u in U):
            z = next(u for u in U if abs(t * u / a - 1) < .0006 or abs(t * u - a) < .006); b = sum(v[w + j] for _, v in R)
            return round(b * z, 2) if b >= 0 else None
    return None
def fill(o, biz, y, rev1):
    """buy 줄에 a1, sold 줄의 빈 앞 해와 합계. rev1 앞 해 매출(억, 모르면 None). → (매입 줄 수, 매출 표를 채웠나)"""
    ix = None; k = 0; done = 0; B = [b for b in o.get('buy') or [] if (b.get('a') or 0) > 0 and b.get('q')]; Z = o.get('sold')
    if B or Z: ix = index('\n'.join(biz.values()))
    for b in B:
        v = ago(ix, b['q'], b['a'], y)
        if v is not None: b['a1'] = v; k += 1
    if Z and Z.get('t1') is None and not Z.get('gp') and Z.get('k') and rev1:
        W = [ago(ix, r[6], r[3], y) for r in Z['r']]
        if all(v is not None for v in W) and abs(sum(W) / (rev1 * Z['k']) - 1) < .03:
            for r, v in zip(Z['r'], W): r[5] = v
            Z['t1'] = round(sum(W), 2); done = 1
    return k, done
def test():
    T = '품 목 | 2025년 | 2024년 | 2023년\n매입액 | 비율 | 매입액 | 비율 | 매입액 | 비율\n원재료 | 동박 | 24,900 | 3.4 | 19,620 | 3.6 | 16,195 | 4.3\n끝'
    ix = index(T); q = '원재료 | 동박 | 24,900 | 3.4 | 19,620 | 3.6 | 16,195 | 4.3'
    assert ago(ix, q, 249.0, 2025) == 196.2 and ago(ix, q, 196.2, 2025) is None and ago(ix, q, 249.0, 2024) is None
    T = '품목 | 매입액 | 비율 | 비고\n철판 | 450,001 | 34.6% | 현대'; assert ago(index(T), '철판 | 450,001 | 34.6% | 현대', 4500.01, 2025) is None
    T = '구분 | 제10기 | 제9기\n갑 | 내수 | 100,000 | 50,000\n수출 | 200,000 | 70,000'; assert ago(index(T), '갑 | 내수 | 100,000 | 50,000 // 수출 | 200,000 | 70,000', 3000., 2025) == 1200.
    T = '구분 | 2025년 | 2024년\n갑 | 100 | 5 | 200'; assert ago(index(T), '갑 | 100 | 5 | 200', 1., 2025) is None
    T = '품 목 | 2025년 | 2024년\n동박 | 24,900 | 20.2 | 19,620 | 19.5\n은 | 1,000 | 18.8 | 900 | 17.1'; assert ago(index(T), '은 | 1,000 | 18.8 | 900 | 17.1', 10., 2025) == 9.   # 윗줄의 20.2%를 해로 읽지 않게
    print('앞 해 읽기 시험 통과')
if __name__ == '__main__': test()
