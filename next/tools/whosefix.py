#!/usr/bin/env python3
"""연결에 들지 않는 회사(관계기업, 공동기업)의 매출 구성, 공장, 원재료, 고객, 점유율을 이 회사 것에서 뺀다 → public/fact/*.js. factfix.py 다음에 돈다. 몇 번을 돌려도 같다
가리는 법은 whose.py(종속기업 표와 관계기업 표, 묶음 이름, 줄이 든 절의 제목)와 손으로 확인한 whosehand.txt. 뺀 회사 이름은 fact 의 ot 에 적어 화면이 '연결에 안 드는 회사라 싣지 않았다'고 말한다
연결 매출 표가 통째로 빠지면 주석의 부문별 매출(prodiv.py)로 채운다.   python3 -B tools/whosefix.py [--count] [종목…]"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import whose as W, prodiv  # noqa
D = os.environ.get('FACT') or H + '/../public/fact'; FIL = os.environ.get('FILINGS', '/tmp/ai30/g/fil'); COR = os.environ.get('CORPUS', '/tmp/ai-j13/corpus/kr')
def hand():
    O = {}
    for l in open(H + '/whosehand.txt', encoding='utf8'):
        m = re.match(r'(\w{6})\|(.+)\|([SAD])\|([^|]*)\|(.*)$', l.strip())
        if m: O.setdefault(m[1], []).append((re.compile(m[2].removeprefix('q:')), m[3], m[4], m[2].startswith('q:')))
    return O
def quarter(t):
    try: return gzip.open(f'{FIL}/{t}.txt.gz', 'rt', encoding='utf8', errors='replace').read()
    except OSError: return ''
def annual(t):
    try: r = json.load(gzip.open(f'{COR}/{t}.json.gz', 'rt', encoding='utf8'))['reports']; b = r[max(r)].get('biz') or {}; return '\n'.join('## ' + k + '\n' + v for k, v in b.items())
    except OSError: return ''
class Co:
    def __init__(s, t, me, HD):
        x = quarter(t); s.x = x; s.me = me; s.K = W.kin(x) if x else {}; s.h = HD.get(t, []); s.t = t; s._d = {}
    def doc(s, w):
        if w not in s._d: s._d[w] = W.Doc(s.x if w == 'q' else annual(s.t), s.K, s.me)
        return s._d[w]
    def own(s, g, q, w):
        """(S|A|'', 회사 이름)"""
        g = re.sub(r'^[ ,]+|[ ,]+$', '', g); q0 = re.sub(r'\s+', ' ', q).strip()
        for r, k, n, z in s.h:
            if r.search(q0 if z else g): return (k, n)
        o = W.inname(g, s.K, s.me)
        if not o and q: o = s.doc(w).own(q)[0]
        v = s.K.get(o); return (v[0], W.FORM.sub('', W.clean(v[1])).strip()) if v and v[2] * v[3] == 0 else ('S', '') if v else ('', '')
def secdiv(x, T):
    """사업의 내용에 있는 부문별 매출 표: 부문을 더하고 조정을 빼면 꼭 회사 매출일 때만 → [[부문, 억, 원문 줄]], 빼는 줄이 있으면 1"""
    a, b = x.find('## II. '), x.find('## III. '); L = x[a:b].split('\n'); u = None; i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        m = re.search(r'단위\s*[:：]?\s*(백만|천|억)?\s*원', ' '.join(L[max(0, i - 2):i + 1])); u = {'백만': 1e-2, '천': 1e-5, '억': 1, None: 1e-8}[m[1]] if m else u; R = []; cut = 0
        for l in L[i:j]:
            c = [z.strip() for z in l.split('|')]; v = re.sub(r'[,()\s△-]', '', c[1]) if len(c) > 1 else ''
            if not v.isdigit() or not re.search('[가-힣]{2}', c[0]) or not u: continue
            v = int(v) * u * (-1 if re.match(r'[(△-]', c[1]) else 1); n = re.sub(r'\s*\(\*?\d*\*?\)$|\*+$', '', c[0]).strip()
            if re.fullmatch(r'합\s?계|총\s?계', n):
                if len(R) > 1 and abs(v / T - 1) < .001 and abs(sum(r[1] for r in R) + cut - v) < .002 * T and re.search('부문', ' '.join(L[max(0, i - 3):i + 2])): return [[re.sub(r'부문$', '', r[0]).strip() + (' 부문' if r[0] == '기타부문' else ''), round(r[1], 1), r[2]] for r in R], int(cut < 0)
                R = []; cut = 0; break
            if re.search('조정|제거|내부', n): cut += v
            elif not re.search(r'소\s?계|^계$', n): R.append([n, v, l.strip()])
        i = j
    return None, 0
def rows(X):
    """fact 안의 줄: (칸, 보고서, 묶음 이름, 원문, 줄)"""
    for r in (X.get('now') or {}).get('r') or []: yield 'now', 'q', r[0] + ', ' + r[1], r[6], r
    for r in (X.get('sold') or {}).get('r') or []: yield 'sold', 'q' if X['sold'].get('q3') else 'y', r[0] + ', ' + r[1], r[6], r
    for r in X.get('make') or []: yield 'make', 'q' if r.get('n9') else 'y', r['t'], (r.get('q') or [''])[-1], r
    for r in X.get('buy') or []: yield 'buy', 'y', (r.get('g') or '') + ', ' + (r.get('co') or ''), r.get('q') or '', r
    for r in (X.get('bq') or {}).get('r') or []: yield 'bq', 'q', (r.get('g') or '') + ', ' + (r.get('co') or ''), r.get('q') or '', r
    for r in (X.get('top') or {}).get('r') or []: yield 'top', 'q', '', r[3], r
    for r in X.get('cust') or []:
        if r[2] and len(r[2][0]) > 2 and r[2][0][2]: yield 'cust', 'y', '', r[2][0][2], r
    for c in X.get('comp3') or []:
        for r in c.get('r') or []: yield 'comp3', 'q', '', r[4] if len(r) > 4 else '', r
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; I = P['cols'].index('rev'); q3 = P['Q'].index('2026Q3'); HD = hand(); cnt = '--count' in sys.argv; only = [a for a in sys.argv[1:] if not a.startswith('-')]; n = {}; C = []
    for f in sorted(glob.glob(D + '/*.js')):
        t = os.path.basename(f)[:-3]
        if t not in P['co'] or P['co'][t][3] != '연결' and t not in HD or only and t not in only: continue
        s = open(f, encoding='utf8').read(); a = s.index(']=') + 2; X, e = json.JSONDecoder().raw_decode(s[a:]); c = Co(t, P['co'][t][0], HD)
        if not any(v[0] == 'A' for v in c.K.values()) and t not in HD and not (X.get('top') or {}).get('sep'): continue
        bad = {}; who = {}
        for k, w, g, q, r in rows(X):
            o, nm = c.own(g, q, w)
            if o == "D": bad.setdefault(k, set()).add(id(r))
            elif o == "A": bad.setdefault(k, set()).add(id(r)); who[nm] = who.get(nm, 0) + 1
            elif k == 'top' and o == 'S' and r[1] is None: bad.setdefault(k, set()).add(id(r))   # 자회사 매출의 %만 있는 고객은 이 회사의 10% 고객이 아니다 (동원산업의 동원에프앤비 12.5%)
        kids = [r for r in (X.get('top') or {}).get('r') or [] if len(r) < 5 and X['top'].get('sep') and (lambda v: v and v[0] == 'S' and v[2] >= 4 and not v[3])(c.K.get(W.key(r[0])))]   # 별도 매출의 고객이 연결에 든 자회사인 것
        if kids and not cnt:
            for r in kids: r.append(1)
            n['자회사 고객 표시'] = n.get('자회사 고객 표시', 0) + len(kids)
        if not bad and not kids and not (X.get('ot') and not X.get('now') and not X.get('div') and not cnt): continue
        for k in bad: n[k] = n.get(k, 0) + len(bad[k])
        if bad: C.append((t, P['co'][t][0], {k: len(v) for k, v in bad.items()}, sorted(who)))
        if cnt: continue
        for k in ('now', 'sold'):
            if k in bad: X.pop(k)
        for k in ('make', 'buy', 'cust'):
            if k in bad: X[k] = [r for r in X[k] if id(r) not in bad[k]]
        for k in ('bq', 'top'):
            if k in bad:
                if k == 'top' and X[k].get('y'): ix = {i: j for j, i in enumerate(i for i, r in enumerate(X[k]['r']) if id(r) not in bad[k])}; X[k]['y'] = [[ix[z[0]], *z[1:]] for z in X[k]['y'] if z[0] in ix]
                X[k]['r'] = [r for r in X[k]['r'] if id(r) not in bad[k]]; X[k]['r'] or X.pop(k)
        if 'comp3' in bad: X['comp3'] = [z for z in ({**z, 'r': [r for r in z.get('r') or [] if id(r) not in bad['comp3']]} for z in X['comp3']) if z['r']]
        v = P['co'][t]; R = [v[7][j][I] if 0 <= j < len(v[7]) and v[7][j] else None for j in range(q3 - 2 - v[6], q3 + 1 - v[6])]
        if not X.get('now') and not X.get('div') and None not in R:
            T = round(sum(R), 1); z = prodiv.read(c.x.split('\n'), T)
            z, xx = (z, 0) if z else secdiv(c.x, T)
            if z: X['div'] = {'no': re.search(r'rcpNo=(\d{14})', c.x[:400])[1], 't': T, 'r': z, **({'x': 1} if xx else {})}
        O = {*X.get('ot', []), *(x for x in who if x)}; X['ot'] = O and sorted(x for x in O if not any(y != x and (y.startswith(x) or y == x + '과 그 종속회사' or y == x + '와 그 종속회사') for y in O)); X['ot'] or X.pop('ot'); X['part'] = {k: v for k, v in (X.get('part') or {}).items() if k not in bad or k not in ('make', 'buy')}; X['part'] or X.pop('part')
        open(f, 'w', encoding='utf8').write(s[:a] + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + s[a + e:])
    print('연결에 안 드는 회사의 줄', sum(n.values()), n, len(C), '곳')
    if cnt: [print(*x) for x in C]
if __name__ == '__main__': main()
