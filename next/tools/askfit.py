#!/usr/bin/env python3
"""예상 질문이 보고서와 맞는지 미리 본다. python3 tools/askfit.py && node tools/askfit.mjs → public/askfit.js
분기보고서 원문의 재무제표와 사업의 내용에서: 올해 새로 자회사가 된 곳, 영업이익 아래 줄, 가장 많이 는 부채, 바로 쓸 돈, 1~9월 현금흐름, 외주 생산, 매출에 든 투자 이익, 주문을 안 받는 회사.
여기서는 읽기만 하고(/tmp/askfit.jsonl), 업종 말을 맞추고 줄이는 것은 askfit.mjs 가 한다. 원문 폴더는 FILINGS"""
import os, sys, json; from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/askev'); os.environ.setdefault('FILINGS', '/tmp/ai30/g/fil'); import rawfs as R, graph as G
def one(c):
    try: o = R.read(c)
    except Exception as e: return dict(c=c, err=repr(e)[:90])
    L = R.text(c).split('\n'); no = R.re.search(r'rcpNo=(\d{14})', L[0]); b = o.get('bs') or {}
    a = next((i for i, l in enumerate(L) if R.re.match(r'## (II|Ⅱ)\. ?사업의 내용', l)), None); z = next((i for i, l in enumerate(L) if i > (a or 0) and R.re.match(r'## (III|Ⅲ)\.', l)), None); biz = ' '.join(L[a:z]) if a is not None and z else ''
    mat = ' '.join(l for t, ls in R.parts(L) if R.re.search('원재료 및 생산|원재료', t) and '주석' not in t for l in ls)[:60000]
    # 순이익 아래 주석의 항목(석 달, 1년 전 석 달). 같은 뜻끼리 더하는 것은 askfit.mjs
    try: E = [[e['s'], round(e['v'], 2), round(e.get('p') or 0, 2)] for e in G.graph(c, '2026Q3')['E'] if e['kind'] in ('fin', 'oth') and e.get('v') is not None and e.get('u') == '억']
    except Exception: E = []
    return dict(c=c, E=E, no=no[1] if no and '분기보고서' in L[0] else '', biz=biz, mat=mat, **{k: o.get(k) for k in ('fs', 'three', 'below', 'chg', 'newsub', 'cfo9', 'capex9', 'outs', 'eqin', 'finsub', 'noord', 'buy', 'sep', 'is3', 'multi')}, **{k: b.get(k) for k in ('cash', 'debt', 'murk', 'arn', 'grow')})
if __name__ == '__main__':
    C = sys.argv[1:] or sorted(f[:6] for f in os.listdir(os.environ['FILINGS']))
    with ProcessPoolExecutor(3) as P, open('/tmp/askfit.jsonl', 'w') as f:
        for o in P.map(one, C, chunksize=20): f.write(json.dumps(o, ensure_ascii=False) + '\n')
    print('읽은 곳', len(C))
