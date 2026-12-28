#!/usr/bin/env python3
"""매출의 10%를 넘는 고객(A사, 고객 1처럼 가린 이름)의 주석 표 → tools/cust9.json {종목: {no, r: [[이름, 올해 1~9월 억, %, 원문 줄]], y: [[몇째, 1년 전 억, %, 원문 줄]]}}. probig.py 와 손으로 읽은 것이 없는 회사를 메운다 (chainmore.py 와 bigev.mjs 가 읽음)
두 꼴을 읽는다: 고객이 옆으로 늘어선 표(솔브레인)와 고객이 줄마다 적힌 표. 석 달과 누적이 같이 있으면 누적, 부문과 부문 합계가 있으면 합계
믿는 조건: 금액 ÷ 1~9월 매출이 9.5%~100%, 표에 비중이 적혀 있으면 그것과 0.6%p 안. 비중이 없는 줄 표는 머리 줄에서 어느 칸이 올해 누적인지 알 때만. 이름이 없거나 단위를 모르면 버린다
python3 -B tools/bigcust9.py <보고서 폴더> [--show]"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); U = {'백만': 1e-2, '천': 1e-5, '억': 1, None: 1e-8}
NM = re.compile(r'^(?:주요 ?)?(?:고객사?|거래처|매출처)? ?(?:[A-Z]|[가나다라마바사]|\d{1,2}|#\d)? ?(?:사|업체|그룹|社)?(?: ?\(\*?\d*\))?$'); isname = lambda c: bool(NM.match(c)) and bool(re.search(r'[A-Z]|\d|[가나다라마바] ?사|\([가나다]\)', re.sub(r'\(\*\d*\)', '', c))) and len(c) < 16 and not re.fullmatch(r'[\d,.\- ]+', c)
HD = re.compile(r'주요 ?(?:고객|거래처|매출처)|10 ?% ?(?:이상|를|을)|단일 ?(?:외부 ?)?고객|외부 ?고객')
def num(c):
    c = c.strip(); m = re.fullmatch(r'\(?-?([\d,]+(?:\.\d+)?)\)?( ?%)?', c); return None if not m else float(m[1].replace(',', ''))
pcts = lambda c: (lambda v: None if v is None else v if '%' in c else v * 100 if v <= 1 else v)(num(c))
def read(x, con, R, need=0):
    """R = (올해 1~9월 매출, 1년 전)"""
    x = x.split('\n=== ')[0]; m = re.search(r'\n## 3\. 연결재무제표 주석' if con else r'\n## 5\. 재무제표 주석', x); x = x[m.start():] if m else ''
    if con and (m := re.search(r'\n## 4\. 재무제표\n', x)): x = x[:m.start()]
    L = x.split('\n'); best = {}
    for h in range(len(L)):
        if '|' in L[h] and L[h].count('|') > 2 or not HD.search(L[h]) or re.search(r'(?:금액|고객|매출|거래처|사항)[은는이가] ?없|해당 ?사항 ?없', L[h][-60:]): continue   # '10% 이상 고객은 없습니다' 바로 뒤의 표는 믿지 않는다 (휴마시스 C사)
        per, u, two, col, H_, sub, off, got = 0, None, 0, None, None, '', 0, {0: {}, 1: {}}; seen = 0
        for q in range(h, min(len(L), h + 45)):
            l = L[q]
            if q > h and l.startswith('## '): break
            m = re.search(r'단위 ?[:：]? ?(백만|천|억)? ?원', l); u = U[m[1]] if m else u
            c = [z.strip() for z in l.split('|')]
            if re.match(r'\W*(?:당분기|당기|제 ?\d+ ?\(당\))', l) and len([z for z in c if z]) <= 2 and not re.search('전분기|전기', l): per = 0; H_ = None; col = None; continue
            if re.match(r'\W*(?:전분기|전기)', l) and len([z for z in c if z]) <= 2: per = 1; H_ = None; col = None; continue
            if len(c) < 2: 
                if q > h + 1 and len(l) > 30 and seen: break
                continue
            v = [z for z in c if z]; dig = [num(z) for z in v]
            if not any(d is not None and not isname(z) for d, z in zip(dig, v)):   # 머리 줄
                nm = [z for z in v if isname(z)]
                if len(nm) >= 1 and len(nm) >= len([z for z in v if not re.search('합계|구 ?분|고객', z)]) and '|' in l and not (len(nm) == 1 and len(v) > 2):
                    h2 = len(nm) // 2; dup = len(set(nm)) < len(nm); off = 0   # 'A사 | B사 | A사 | B사': 앞이 석 달, 뒤가 누적일 때만 뒤를 쓴다 (271940: 누적 636억을 석 달 221억으로 읽던 곳)
                    if dup and len(nm) % 2 == 0 and nm[:h2] == nm[h2:] and re.search(r'3개월.*누적', sub): nm = nm[:h2]; off = h2
                    elif dup: H_ = None; sub = ''; continue
                    H_ = nm; sub = ''; tot = any(re.search('합계', z) for z in v); continue
                sub += ' ' + l
                if re.search('당분기|당기', l) and re.search('전분기|전기', l): col = 'both'
                if '3개월' in l or '누적' in l: two = 1
                continue
            # 옆으로 늘어선 표
            if H_ and re.match(r'(?:수익|매출|영업수익|고객과의|주요 ?고객|금액|기업전체|비율|비중)', c[0] or '-'):
                V = c[1 + off:]; k = len(V) / len(H_); rate = bool(re.search('비율|비중', c[0])) and max([num(z) or 0 for z in V], default=0) <= 100 or all(num(z) is None or num(z) <= 1 for z in V) and any(num(z) for z in V)
                if tot and len(V) in (len(H_) + 1,): V = V[:-1]; k = 1
                if k != int(k) or k < 1: continue
                k = int(k); w = k - 1 if k == 2 and '누적' in sub or k > 1 and '합계' in sub else 0 if k == 1 else None
                if w is None: continue
                for i, n in enumerate(H_):
                    z = V[i * k + w]; d = got[per].setdefault(n, [None, None, l])
                    if rate: d[1] = pcts(z) if d[1] is None else d[1]
                    elif d[0] is None and num(z) is not None: d[0] = num(z) * (u or 0); d[2] = l; seen = 1
                continue
            # 고객이 줄마다
            i = next((i for i, z in enumerate(c[:3]) if isname(z)), None)
            if i is None or not u: continue
            n = c[i]; V = [num(z) if num(z) is not None else 0.0 if z in ('-', '') else None for z in c[i + 1:]]; P_ = [z for z in c[i + 1:]]; V = [(a, z) for a, z in zip(V, P_) if a is not None]; am = [a * u for a, z in V if '%' not in z and not (0 < a <= 100 and '.' in z)]; pc = [pcts(z) for a, z in V if '%' in z or (0 < a <= 100 and '.' in z)]
            S = []
            if col == 'both' or re.search('당분기', sub) and re.search('전분기', sub): S = [(0, am[1], pc[1] if len(pc) == 4 else pc[0] if len(pc) == 2 else None), (1, am[3], pc[3] if len(pc) == 4 else pc[1] if len(pc) == 2 else None)] if len(am) == 4 and two else [(0, am[0], pc[0] if pc else None), (1, am[1], pc[1] if len(pc) > 1 else None)] if len(am) == 2 and not two else []
            elif len(am) == 2 and two: S = [(per, am[1], pc[-1] if pc else None)]
            elif len(am) == 1 and not two: S = [(per, am[0], pc[0] if pc else None)]
            for p, a, r in S: got[p].setdefault(n, [a, r, l]); seen = 1
        r = [(n, *z) for n, z in got[0].items() if z[0] and R[0] > 0 and .095 <= z[0] / R[0] <= 1.005 and (z[1] is None and not need or z[1] is not None and abs(z[0] / R[0] * 100 - z[1]) <= .6)]
        bad = [n for n, z in got[0].items() if z[0] and z[1] and abs(z[0] / R[0] * 100 - z[1]) > .6]
        if not r or bad or sum(z[1] for z in r) > R[0] * 1.01: continue
        r.sort(key=lambda z: -z[1]); o = {'r': [[n, round(a, 4), round(a / R[0] * 100, 2), q[:300]] for n, a, _, q in r], 'y': [[i, round(got[1][n][0], 4), round(got[1][n][0] / R[1] * 100, 2), got[1][n][2][:300]] for i, (n, *_) in enumerate(r) if R[1] and got[1].get(n) and got[1][n][0] and got[1][n][0] <= R[1]]}
        if len(o['r']) > len(best.get('r', [])): best = o
    return best
def sep(x):
    """별도 손익계산서의 1~9월 매출 (올해, 1년 전) 억 원"""
    m = re.search(r'\n## 4-\d+\. [^\n]*손익계산서[^\n]*\n(.*?)(?=\n## )', x.split('\n=== ')[0], re.S)
    if not m or '3개월' not in m[1][:900]: return None
    u = re.search(r'단위 ?[:：]? ?(백만|천|억)? ?원', m[1][:600]); u = U[u[1]] if u else 1e-8
    for l in m[1].split('\n'):
        c = [z.strip() for z in l.split('|')]
        if len(c) >= 5 and re.match(r'(?:[ⅠI1]+\.? ?)?(?:매출액?|영업수익|수익\(매출액\))$', re.sub(r'\s|\(주[^)]*\)', '', c[0])): v = [num(z) for z in c[1:5]]; return (v[1] * u, v[3] * u) if v[1] and v[3] is not None else None
def main(d, show):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; O = {}; j = P['cols'].index('rev'); CM = json.load(open(H + '/../src/chainmore.json')).get('top', {}); HD_ = json.load(open(H + '/chaintop.json')); w = 0; Y5 = json.load(open(H + '/prior-year.json'))
    for t, v in P['co'].items():
        if v[4] != '12' or t in HD_ or not os.path.exists(f'{d}/{t}.txt.gz'): continue
        try: z = open(f'{H}/../public/fact/{t}.js', encoding='utf8').read(); T = json.JSONDecoder().raw_decode(z[z.index(']=') + 2:])[0].get('top') or {}
        except OSError: T = {}
        if T.get('r') or t in CM and not CM[t].get('c9'): continue
        n9 = (P['n9'].get(t) or {}).get('rev'); g = lambda y: (lambda L: None if None in L else sum(L))([(lambda i: v[7][i][j] if 0 <= i < len(v[7]) and v[7][i] else None)(P['Q'].index(f'{y}Q{q}') - v[6]) for q in (1, 2, 3)]); R = (n9[0], n9[1]) if n9 else (g(2026), g(2025))
        if not R[0] or R[0] <= 0: continue
        x = gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read(); con = v[3] == '연결' and t not in (P.get('own') or []); o = read(x, con, (R[0], R[1] or 0))
        if not o and con and (R2 := sep(x)): o = read(x, con, R2, 1); o = o and {**o, 'sd': 1}   # 자회사를 뺀 매출로 셈한 표
        if not o and v[3] == '연결' and (m := re.search(r'\n=== 사업보고서 \(2025\.12\)[^\n]*rcpNo=(\d{14})', x)) and (y5 := Y5.get(t, {}).get('2025', {}).get('rev')):   # 3분기보고서에 없으면 지난해 사업보고서의 한 해 표 (한미반도체 거래처 A 43.96%)
            o = read(x[m.end():], True, (y5[0], (Y5[t].get('2024', {}).get('rev') or [0])[0]))
            if o: O[t] = {'no': m[1], **o, 'yr': 2025, 'c9': 1}; continue
        if o: O[t] = {'no': re.search(r'rcpNo=(\d{14})', x[:400])[1], **o, 'c9': 1}
    json.dump(O, open(H + '/cust9.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('가린 이름의 큰 고객을 새로 읽은 회사', len(O), '줄', sum(len(o['r']) for o in O.values()))
    if show: [print(t, P['co'][t][0], [(a[0], round(a[1]), a[2]) for a in o['r']], [(a[1], a[2]) for a in o['y']], '|', o['r'][0][3][:90]) for t, o in O.items()]
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil', '--show' in sys.argv)
