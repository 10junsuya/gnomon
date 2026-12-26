#!/usr/bin/env python3
"""예상 질문이 보고서와 맞는지 미리 본다. python3 tools/askfit.py && node tools/askfit.mjs → public/askfit.js
분기보고서 원문의 재무제표와 사업의 내용에서: 올해 새로 자회사가 된 곳, 가장 많이 는 부채, 바로 쓸 돈, 1~9월 현금흐름, 외주 생산, 매출에 든 투자 이익, 주문을 안 받는 회사.
여기서는 읽기만 하고(/tmp/askfit.jsonl), 업종 말을 맞추고 줄이는 것은 askfit.mjs 가 한다. 원문 폴더는 FILINGS"""
import os, sys, json; from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/askev'); os.environ.setdefault('FILINGS', '/tmp/ai30/g/fil'); import rawfs as R, graph as G
num = lambda z: (lambda t: None if not R.re.fullmatch(r'\d+(\.\d+)?', t) else (-1 if R.re.match(r'[(△▲−-]', z.strip()) else 1) * float(t))(R.re.sub(r'[,\s()△▲−-]', '', z))
def inside(L, pat=r'(기타|금융|영업외)[가-힣]{0,6}(수익|비용|원가|이익|손실)$', col=1):
    """금융수익, 금융비용, 기타수익, 기타비용의 석 달 합계와 똑같은 숫자가 주석 표의 '합계' 자리에 있고, 그 칸의 위 줄들을 더하면 합계가 될 때만 → {줄 이름: [[항목, 억 원] …]}. 셈으로 맞춘 것이라 어느 칸이 석 달인지 짐작하지 않는다"""
    con = any('연결' in l and '손익계산서' in l and l.startswith('## ') for l in L); on = -1; O = {}
    for i, l in enumerate(L):
        if l.startswith('## '):
            if on >= 0: break
            if '손익계산서' in l and ('연결' in l) == con: on = i
    if on < 0: return O
    end = next((i for i in range(on + 1, len(L)) if L[i].startswith('## ')), len(L)); head = ' '.join(L[on:on + 10]); u = 1e6 if '백만' in head else 1e3 if R.re.search('천 ?원', head) else 1; T = []
    if '3개월' not in head: return O
    for l in L[on:end]:
        z = l.split('|'); n = R.re.sub(r'\s*\(주.*?\)|^[\sIVXⅠ-Ⅻ\d]+\.\s*', '', z[0]).strip()
        if len(z) > max(2, col) and R.re.match(pat, n):
            v = num(z[col]) if z[col].strip() else None
            if v: T.append((n, v * u))
    rows = [(i, [x.strip() for x in L[i].split('|')]) for i in range(end, len(L)) if '|' in L[i] or L[i].startswith('## ')]
    for n, v in T:
        for k, (i, z) in enumerate(rows):
            if n in O: break
            for j in range(1, len(z)):
                x = num(z[j])
                if not x: continue
                m = next((m for m in (1, 1e3, 1e6) if abs(abs(x) * m - abs(v)) <= m * 1.01), None)
                if m is None or x < 100: continue
                A = []; k2 = k - 1
                while k2 >= 0 and k - k2 < 45 and rows[k2][0] == i - (k - k2) and len(rows[k2][1]) >= j:
                    w = rows[k2][1]
                    if len(w) > j and w[0] and num(w[0]) is None and num(w[j]) is not None: A.append([w[0], num(w[j]) * m / 1e8])
                    elif len(w) > j and w[0] and w[j] in ('', '-'): pass
                    else: break
                    k2 -= 1
                    if len(A) > 1 and abs(sum(a for _, a in A) - x * m / 1e8) <= max(.02, len(A) * m / 1e8): O[n] = [[R.re.sub(r'\s', '', a), round(b, 2)] for a, b in A]; break
                if n in O: break
    return O
def one(c):
    try: o = R.read(c)
    except Exception as e: return dict(c=c, err=repr(e)[:90])
    L = R.text(c).split('\n'); no = R.re.search(r'rcpNo=(\d{14})', L[0]); b = o.get('bs') or {}
    a = next((i for i, l in enumerate(L) if R.re.match(r'## (II|Ⅱ)\. ?사업의 내용', l)), None); z = next((i for i, l in enumerate(L) if i > (a or 0) and R.re.match(r'## (III|Ⅲ)\.', l)), None); biz = ' '.join(L[a:z]) if a is not None and z else ''
    mat = ' '.join(l for t, ls in R.parts(L) if R.re.search('원재료 및 생산|원재료', t) and '주석' not in t for l in ls)[:60000]
    # 순이익 아래 주석의 항목(석 달, 1년 전 석 달). 같은 뜻끼리 더하는 것은 askfit.mjs
    try: E = [[e['s'], round(e['v'], 2), round(e.get('p') or 0, 2)] for e in G.graph(c, '2026Q3')['E'] if e['kind'] in ('fin', 'oth') and e.get('v') is not None and e.get('u') == '억']
    except Exception: E = []
    try: D = inside(L[:next((i for i, l in enumerate(L) if i and l.startswith('=== ')), len(L))])
    except Exception: D = {}
    # 판매비와 관리비(또는 영업비용)의 항목: 올해 석 달과 1년 전 석 달의 합계가 둘 다 손익계산서와 똑같은 표만
    Q = r'(판매비와(일반)?관리비|판매비및(일반)?관리비|판매관리비|판매비와 관리비|영업비용)$'; M = L[:next((i for i, l in enumerate(L) if i and l.startswith('=== ')), len(L))]
    try: a, b = inside(M, Q), inside(M, Q, 3); n = next((n for n in a if n in b), None); Y = dict((x, y) for x, y in b[n]) if n else {}; V = [n, [[x, y, Y[x]] for x, y in a[n] if x in Y], sum(y for _, y in a[n]), sum(Y.values())] if n else None
    except Exception: V = None
    return dict(c=c, E=E, D=D, V=V, no=no[1] if no and '분기보고서' in L[0] else '', biz=biz, mat=mat, **{k: o.get(k) for k in ('fs', 'chg', 'newsub', 'cfo9', 'capex9', 'outs', 'eqin', 'finsub', 'noord', 'buy', 'sep')}, **{k: b.get(k) for k in ('cash', 'debt', 'murk', 'arn', 'grow')})
if __name__ == '__main__':
    C = sys.argv[1:] or sorted(f[:6] for f in os.listdir(os.environ['FILINGS']))
    with ProcessPoolExecutor(3) as P, open(os.environ.get('ASKJ', '/tmp/askfit.jsonl'), 'w') as f:
        for o in P.map(one, C, chunksize=20): f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('읽은 곳', len(C))
