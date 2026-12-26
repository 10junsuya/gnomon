#!/usr/bin/env python3
"""영업이익이 어디서 움직였나: 분기보고서 주석의 판매비와관리비(없으면 영업비용) 표에서 석 달 항목을 읽어 상황 장부(public/jb/<코드>.js)의 opw 칸에 넣는다
opw = {k: 'sga'|'cost', t: [이번 석 달, 1년 전 석 달], n: 접수번호, i: [[항목, 이번, 1년 전, 원문 줄, 원문 글, (1년 전 표가 따로면) 그 줄]]}  (억 원, 움직인 금액이 큰 차례로 여덟까지)
믿는 조건: 표의 항목을 모두 더한 값이 손익계산서의 석 달 숫자와 **이번과 1년 전 모두** 맞을 때만. 안 맞으면 넣지 않는다.
python3 proopw.py <보고서 원문 폴더>   상황 장부를 새로 만든 다음에 돌린다"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
TOT = re.compile(r'^(?:합 ?계|총 ?계|소 ?계|계|.*(?:합 ?계|총계|소계)|성격별 ?비용)$|^(?:판매비와?및? ?(?:일반)?관리비|영업비용|판매비 ?및 ?관리비)(?: ?합계)?$'); HEAD = re.compile(r'^(?:구 ?분|과 ?목|계 ?정|내 ?역|항 ?목|3개월|누적|당|전|제 ?\d|공시금액|장부금액)')
SGA = re.compile(r'^(?:판매비와(?:일반)?관리비|판매비및(?:일반)?관리비|판매관리비|판관비|일반관리비|판매비와관리비및연구개발비)$'); COST = re.compile(r'^(?:영업비용|영업비용합계)$')
def clean(s):
    s = re.sub(r'\((?:주|주석|\*)[^)]*\)|\(\*+\d*\)|\*+\d*|\[.*?\]', '', s); s = re.sub(r'^(?:기타)?(?:판매비와 ?관리비|판매비 ?및 ?관리비|판관비|관리비|판매비)\s*[,>:_-]\s*', '', s); s = re.sub(r'(?:,|\()\s*(?:판관비|판매비와 ?관리비|관리비|판매비)\)?$', '', s); return re.sub(r'\s+', ' ', s).strip(' .,-·')
def stmt(t, con):
    """손익계산서의 판관비 또는 영업비용 [석 달 이번, 석 달 앞 해] (원), 줄 번호"""
    p = '2' if con else '4'; o = {}
    for x in re.finditer(rf'(?m)^## {p}-\d+\. .*손익계산서.*$', t):
        s = t[x.end():].split('\n## ', 1)[0]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s[:600]); sc = Y.U.get(u[1] if u else '원')
        if sc is None: continue
        for l in s.split('\n'):
            c = [z.strip() for z in l.split(' | ')]; n = Y.name(c[0]); v = [Y.num(z) if z.strip() not in ('-', '') else (0 if z.strip() == '-' else None) for z in c[1:]]
            for k, r in (('sga', SGA), ('cost', COST)):
                if k not in o and r.match(n) and len(v) >= 4 and None not in v[:4]: o[k] = [abs(v[0]) * sc, abs(v[2]) * sc]
        if o: break
    return o
def blocks(L):
    cur, a = [], 0
    for i, l in enumerate(L + ['']):
        if cur and re.search(r'단위\s*[:：]', l): yield a, cur; cur = []   # 당분기 표와 전분기 표가 빈 줄 없이 이어진다
        if ' | ' in l: cur or (a := i); cur.append((i + 1, [z.strip() for z in l.split(' | ')]))
        elif cur:
            if len(cur) < 2 and re.search(r'^\S', l) and len(l) < 40 and not l.startswith('#'): continue   # 표 안의 묶음 이름 줄
            yield a, cur; cur = []
def rows(B):
    out = []
    for i, c in B:
        if len(c) < 2 or HEAD.match(c[0]) and not any(re.search(r'\d,\d', z) for z in c[1:]): continue
        while len(c) > 2 and re.search('[가-힣A-Za-z]', c[1]) and Y.num(c[1]) is None: c = c[1:]   # 묶음 이름 칸이 앞에 붙은 줄
        v = [0 if z in ('-', '−', '') else Y.num(z) for z in c[1:]]
        if not c[0] or all(z in ('-', '', '−') for z in c[1:]) or None in v: continue
        out.append((i, c[0], v))
    return out
def same(a, b, n, u): return abs(a - b) <= max(.004, .6 * u * (n + 1), abs(b) * 1e-5)
def pick(R, j, T):
    """표의 j째 칸을 더해 T(억 원)가 되는 단위. 합계 줄과 작은 합계 줄은 뺀다"""
    I = [(r[0], r[1], r[2][j]) for r in R if j < len(r[2]) and not TOT.match(clean(r[1]))]
    for u in (1e-8, 1e-5, 1e-2):
        I = [x for x in I if not same(abs(x[2]) * u, T, 0, u)]; s = sum(x[2] for x in I) * u
        if len(I) > 3 and T > 0 and same(s, T, len(I), u): return u, {re.sub(r'\s', '', clean(n)): (clean(n), v * u, i) for i, n, v in I} if len({re.sub(r'\s', '', clean(n)) for _, n, _ in I}) == len(I) else None
        if T > 0 and same(-s, T, len(I), u) and len(I) > 3: return u, None
    return None, None
def read(t, con):
    S = stmt(t, con)
    if not S: return None
    L = t.split('\n')
    for k, (T1, T2) in S.items():
        if T1 < .5 or T2 < .5 or abs(T1 - T2) < 1e-6: continue
        B = [(a, rows(b)) for a, b in blocks(L)]; B = [(a, r) for a, r in B if len(r) > 3]
        for n, (a, R) in enumerate(B):
            w = collections.Counter(len(r[2]) for r in R).most_common(1)[0][0]; R = [r for r in R if len(r[2]) == w]
            if len(R) < 4: continue
            now = next(((j, x) for j in range(min(w, 6)) for u, x in [pick(R, j, T1)] if x), None)
            if not now: continue
            old = next((x for j in range(min(w, 6)) if j != now[0] for u, x in [pick(R, j, T2)] if x), None)
            if not old:
                for a2, R2 in B[n + 1:n + 4]:
                    w2 = collections.Counter(len(r[2]) for r in R2).most_common(1)[0][0]; R2 = [r for r in R2 if len(r[2]) == w2]; old = next((x for j in range(min(w2, 6)) for u, x in [pick(R2, j, T2)] if x), None)
                    if old: break
            if not old: continue
            x, K = now[1], []
            for q in dict.fromkeys([*x, *old]):
                p, o = x.get(q), old.get(q); nm, li = (p or o)[0], (p or o)[2]; K.append([nm, round(p[1] if p else 0, 2), round(o[1] if o else 0, 2), li, L[li - 1][:160], *([L[o[2] - 1][:160]] if p and o and p[2] != o[2] else [])])
            if sum(q in old for q in x) < .6 * len(x): continue
            K.sort(key=lambda z: -abs(z[1] - z[2])); return {'k': k, 't': [round(T1, 2), round(T2, 2)], 'i': [z for z in K if abs(z[1] - z[2]) >= .05][:8]}
    return None
if __name__ == '__main__':
    FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr'; st = collections.Counter()
    for f in sorted(glob.glob(os.environ.get('JBOUT', H + '/../public/jb') + '/*.js')):
        s = open(f, encoding='utf8').read(); c = os.path.basename(f)[:-3]
        if ']={' not in s: st['빈 장부'] += 1; continue
        i = s.index(']={') + 2; J, e = json.JSONDecoder().raw_decode(s[i:]); st['장부'] += 1; J.pop('opw', 0); p = f'{FL}/{c}.txt.gz'
        if os.path.exists(p) and 'head' in J and J['head'].get('op'):
            t = gzip.open(p, 'rt', errors='replace').read(); st['영업이익 있음'] += 1; r = read(t, J.get('fs') == '연결')
            if r and r['i']: r['n'] = (re.search(r'rcpNo=(\d{14})', t) or ['', ''])[1]; J['opw'] = r; st[r['k']] += 1
        n = s[:i] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[i + e:]
        if n != s: open(f, 'w', encoding='utf8').write(n)
    print('어디서 움직였나', dict(st))
