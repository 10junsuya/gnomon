"""손익의 달라진 몫을 위에서 아래로 쪼개요. 부호와 위아래는 이름이 아니라 '네 숫자가 모두 맞는 등식'으로 풀어요."""
from is_ import *
import itertools
def V(r, u): return tuple(None if r[k] is None else r[k] * u for k in ('c3', 'p3', 'c9', 'p9'))
def solve(target, cand, tol, mx=8):
    """target = Σ ±cand 인 가장 짧은 등식. 네 숫자를 한꺼번에 맞춰요"""
    D = [i for i in range(4) if target[i] is not None]
    if not D: return None
    cand = [c for c in cand if any(c[1][i] for i in D)][:14]
    def sums(C):
        out = [((), tuple(0.0 for _ in D))]
        for k, v in C: out += [(ks + ((k, g),), tuple(a + g * (v[i] or 0) for a, i in zip(s, D))) for ks, s in out if len(ks) < 6 for g in (1, -1)]
        return out
    h = len(cand) // 2; A, B = sums(cand[:h]), sums(cand[h:]); q = tol * (mx + 2); idx = {}
    for ks, s in B: idx.setdefault(round(s[0] / q), []).append((ks, s))
    best = None; t = tuple(target[i] for i in D)
    for ks, s in A:
        need = tuple(a - b for a, b in zip(t, s)); b0 = round(need[0] / q)
        for o in (-1, 0, 1):
            for k2, s2 in idx.get(b0 + o, ()):
                n = len(ks) + len(k2)
                if 2 <= n <= mx and (best is None or n <= best[0][0]) and all(abs(a - b) <= tol * (n + 1) for a, b in zip(need, s2)):
                    sc = (n, sum(1 for _, g in ks + k2 if g < 0))
                    if best is None or sc < best[0]: best = (sc, ks + k2)
    return best and best[1]
class N:
    def __init__(s, name, v, sign, src, per=None, how='', chk=()): s.name, s.v, s.sign, s.src, s.per, s.how, s.chk, s.kids, s.ax = name, v, sign, src, per, how, list(chk), [], []
    def d(s, i): a, b = s.v[i], s.v[i + 1]; return None if a is None or b is None else s.sign * (a - b)
HEADS = ('매출총', '영업이익', '영업손실', '세전', '차감전', '순이익', '순손익', '순손실')
isH = lambda n: any(h in n.replace(' ', '') for h in HEADS)
def tree(IS, u):
    n = len(IS); vals = [V(r, u) for r in IS]; tol = u * 1.01; kid = {}; used = set()
    def dn(i):
        out = []
        for j in range(i + 1, min(n, i + 15)):
            if isH(IS[j]['n']): break
            if j not in used: out.append((j, vals[j]))
        return out
    head = [i for i in range(n) if isH(IS[i]['n'])]; first = head[0] if head else n
    for i in range(n):   # 합계가 먼저 오는 줄. 부호는 그 줄 안에서만
        if isH(IS[i]['n']) and i != first: pass
        if i in used and False: continue
        D = dn(i); run = None
        for k in range(2, len(D) + 1):   # 이어진 줄을 모두 더한 것
            for g in (1, -1):
                if all(vals[i][z] is None or abs(sum(g * (v[z] or 0) for _, v in D[:k]) - vals[i][z]) <= tol * (k + 1) for z in range(4)): run = [(j, g) for j, _ in D[:k]]; break
            if run: break
        if run and not isH(IS[i]['n']): kid[i] = run; used.update(j for j, _ in run); continue
        for k in range(2, min(len(D), 13) + 1):
            s2 = solve(vals[i], D[:k], tol)
            if s2 and max(j for j, _ in s2) - i <= 14 and (not isH(IS[i]['n']) or min(j for j, _ in s2) == i + 1):
                kid[i] = sorted(s2); used.update(j for j, _ in s2); break
    low = set(used)
    for i in head:   # 위의 줄들로 만들어지는 합계
        if i in kid and not isH(IS[i]['n']): continue
        up = [(j, vals[j]) for j in range(i) if j not in low and not any(j == m for h in head if h < i for m, _ in kid.get(h, ()))][::-1]; up.sort(key=lambda x: x[0] not in kid)
        same = next((j for j, v in up if re.search('계속영업', IS[j]['n']) and all(a is None or b is None or abs(a - b) <= tol for a, b in zip(v, vals[i]))), None)   # 접은 사업이 0이면 계속영업이익과 같은 줄
        s2 = ((same, 1),) if same is not None else solve(vals[i], up, tol)
        if s2 and (i not in kid or len(s2) <= len(kid[i])): kid[i] = sorted(s2)
    def mk(i, sign, dep=0):
        nd = N(IS[i]['n'], vals[i], sign, ('IS', IS[i]['l']), chk=['등식']); 
        if dep < 9: nd.kids = [mk(j, sign * g, dep + 1) for j, g in kid.get(i, ())]
        return nd
    return mk(n - 1, 1)
def notes(node, K):
    """손익 줄에 주석의 아래 줄을 달아요: 두 숫자가 같고, 아래 줄 합도 두 해 모두 맞을 때만"""
    opt = []
    for per, x in K.get((node.name, node.src[1]), []):
        t, q, k, kq, j, un, S = x[2], x[3], x[4], x[5], x[6], x[8], spans(x[2])
        eq = lambda v, w: v is not None and abs(abs(v * un) - abs(w)) <= un * (2.6 if node.src[1] == -1 else 1.01)
        for nm, v, ch, ln in groups(t):
            if v is None or not eq(cell(v, j), x[0]) or len(ch) < 2 or not sumok(v, ch, j, un): continue
            g2 = next((g for g in groups(q) if g[0] == nm and g[1] is not None and eq(cell(g[1], j), x[1]) and sumok(g[1], g[2], j, un)), None)
            if not g2: continue
            Q = {}
            for a, vv, l in g2[2]: Q.setdefault(a, (cell(vv, j), l))
            names = {a for a, _, _ in ch}
            if any(re.match(r'(외부|내부)(거래|고객|매출)', a) for a in names): continue   # 나눈 것이 아니라 바깥과 안
            kids = [(a, cell(vv, j), l, *(Q.get(a) or (0, None))) for a, vv, l in ch] + [(a, 0, None, v2, l2) for a, (v2, l2) in Q.items() if a not in names]
            opt.append((per, '줄', kids, t, q, un, ln))
        if S and len(S) > 2:
            r1 = next(v for l, v, m in t.rows if m == k); r2 = next(v for l, v, m in q.rows if m == kq); p = S[j][1]
            C = [(S[m][0], cell(r1, m), k, cell(r2, m), kq) for m in range(min(len(S), len(r1))) if m != j and S[m][1] == p and '합계' not in S[m][0] and not S[m][0].startswith('칸')]
            C = [c for c in C if c[1] or c[3]]; fit = lambda C: all(abs(sum(c[z] or 0 for c in C) - w) <= len(C) + 1 for z, w in ((1, r1[j]), (3, r2[j])))
            if len(C) >= 2 and not fit(C):
                for m in range(min(len(S), len(r1))):
                    x_ = ('부문 사이 거래 제거', cell(r1, m), k, cell(r2, m), kq)
                    if m != j and S[m][1] == p and (r1[m] or r2[m]) and S[m][0] not in [c[0] for c in C] and fit(C + [x_]): C = C + [x_]; break
            if len(C) >= 2 and len({c[0] for c in C}) == len(C) and all(abs(sum(c[z] or 0 for c in C) - w) <= len(C) + 1 for z, w in ((1, r1[j]), (3, r2[j]))): opt.append((per, '칸', C, t, q, un, k))
    def rank(o): s = o[3].sec + o[3].title; return (o[0] == '3') * 3 + (o[1] == '칸') + ('부문' in s) + min(len(o[2]), 10) / 10 - 9 * bool(re.search('현금흐름|공정가치|범주|특수관계', s))
    opt = [o for o in opt if not {re.sub(r'[()\s]', '', k[0]) for k in o[2]} <= {'영업부문', '연결조정', '중요한조정사항', '부문간제거한금액'}]
    done = set()
    for o in sorted(opt, key=lambda o: -rank(o)):
        per, how, kids, t, q, un, ln = o; sig = frozenset(k[0] for k in kids)
        if rank(o) < 0 or sig in done or len(node.ax) >= 3: continue
        done.add(sig); i = 0 if per == '3' else 2; s_ = sum(k[1] or 0 for k in kids) * un
        g = -1 if (node.v[i] or 0) * s_ < 0 else 1
        ax = N(t.sec, node.v, node.sign, ('NT', ln, None), per, how, ['두 숫자 같음', '합계 맞음'])
        for a, v1, l1, v2, l2 in kids:
            v = [None] * 4; v[i], v[i + 1] = (v1 or 0) * un * g, (v2 or 0) * un * g; ax.kids.append(N(a, tuple(v), node.sign, ('NT', l1, l2), per, how, ['합계 맞음']))
        node.ax.append(ax)
    for k in node.kids: notes(k, K)
def show(node, dep=0):
    f = lambda v: '-' if v is None else f'{v:,.0f}'; j = 0 if node.v[0] is not None and node.v[1] is not None else 2
    print('  ' * dep + f"{node.name[:30]} {f(node.v[j])} ← {f(node.v[j+1])}  몫 {f(node.d(j))}")
    for ax in node.ax:
        k = 0 if ax.per == '3' else 2; print('  ' * dep + f"   · [{ax.name[:20]}|{'석달' if k == 0 else '누적'}|{len(ax.kids)}] " + ' / '.join(f"{c.name[:18]} {f(c.d(k))}" for c in sorted(ax.kids, key=lambda c: -abs(c.d(k) or 0))[:6]) + "".join("\n" + "  " * dep + "        > " + c.name[:20] + " [" + a.name[:20] + "] " + " / ".join(f"{z.name[:16]} {f(z.d(k))}" for z in sorted(a.kids, key=lambda z: -abs(z.d(k) or 0))[:5]) for c in ax.kids for a in c.ax))
    for k in node.kids: show(k, dep + 1)
def cost(IS, u, K0, prs):
    """영업비용 전체(매출원가 + 판관비 …)와 같은 두 숫자를 가진 '비용의 성격별 분류'"""
    pick = lambda p: next((r for r in IS if re.search(p, r['n'].replace(' ', ''))), None)
    A = [pick(r'^(?:[ⅠⅡⅢⅣⅤIV]+\.)?매출원가'), pick(r'판매비(?:와|및)?(?:일반)?관리비'), pick('연구개발비')]; S = lambda r, k: abs(r[k]) if r and r[k] is not None and k != '' else 0
    for use in ([0, 1], [0, 1, 2]):
        if any(A[i] is None for i in use): continue
        r = {'n': '영업비용 전체', 'l': -1, **{k: sum(A[i][k] and abs(A[i][k]) or 0 for i in use) if A[0][k] is not None else None for k in ('c3', 'c9', 'p3', 'p9')}}
        h = link([r], u, prs)
        if h: nd = N(r['n'], V(r, u), -1, ('IS', -1)); nd.of = [A[i]['l'] for i in use]; notes(nd, h); return nd if nd.ax else None
def second(node, prs, X=None):
    """주석의 작은 줄이 다른 주석의 합계이면 그 표를 달아요"""
    for ax in node.ax:
        for c in ax.kids:
            k = 0 if ax.per == '3' else 2; d = c.d(k)
            if d is None or abs(d) < .15 * abs(node.d(k) or 1) or c.src[2] is None: continue
            r = {'n': c.name, 'l': c.src[1], 'c3': None, 'c9': None, 'p3': None, 'p9': None}; r['c' + ax.per], r['p' + ax.per] = c.v[k], c.v[k + 1]
            h = link([r], 1.0, [(t, q) for t, q in prs if t.sec != '']) if False else hop(r, prs, ax.per)
            if h: c2 = N(c.name, c.v, c.sign, c.src); notes(c2, {(c.name, c.src[1]): h}); c.ax = [a for a in c2.ax if a.name != ax.name or a.src != ax.src and {z.name for z in a.kids} != {z.name for z in ax.kids}][:1]
    for k in node.kids: second(k, prs)
_X = {}
def flat(prs):
    key = id(prs)
    if key not in _X or _X[key][0] is not prs:
        X = []
        for t, q in prs:
            if not t.unit or t.unit != q.unit or re.search('현금흐름|공정가치|범주|특수관계', t.sec): continue
            S = spans(t)
            if not S: continue
            Q = {}
            for n, v, k, p in rows(q): Q.setdefault((p, n), (v, k))
            for n, v, k, p in rows(t):
                w = Q.get((p, n))
                if w: X += [(v[j] * t.unit, w[0][j] * t.unit, t, q, k, w[1], j, S[j] if j < len(S) else ('', ''), t.unit, n) for j in range(min(len(v), len(w[0]))) if v[j] is not None and w[0][j] is not None and v[j] and w[0][j]]
        _X.clear(); _X[key] = (prs, X)
    return _X[key][1]
def hop(r, prs, per): a, b = r['c' + per], r['p' + per]; return [(per, x) for x in flat(prs) if a and b and abs(a) > 1 and abs(abs(x[0]) - abs(a)) <= x[8] * 1.5 and abs(abs(x[1]) - abs(b)) <= x[8] * 1.5 and x[7][1] in ('', per)]
def load(c, path=None):
    L, tabs, secs = parse(path); r_ = income(L, secs)
    if not r_ or len(r_[1]) < 3: raise ValueError('연결 손익계산서를 찾지 못했어요')
    u, IS, ln = r_; prs = pair(tabs); K = link(IS, u, prs); t = tree(IS, u); notes(t, K); second(t, prs); return L, tabs, secs, u, IS, K, t, cost(IS, u, K, prs), prs
