#!/usr/bin/env python3
"""3분기보고서의 수주 상황 표에서 큰 계약의 상대 → src/orders.json {종목: {no, r: [[품목, 거래처, 수주일, 납기, 총액 억, 남은 금액 억, 원문 줄], …]}}. 공급망 화면이 공시(단일판매 공급계약)에 없는 큰 계약을 보일 때 쓴다 (동국제강 조달청 이형철근 8,323억)
믿는 조건: 머리에 거래처(발주처)와 수주총액, 잔고가 있고 줄마다 총액 − 넘긴 금액 = 남은 금액이 맞을 것. 수량과 금액이 나란한 표는 금액이라고 적힌 칸. 총액이 지난해 매출의 5%를 넘는 것만. 이름을 밝히지 않은 상대, 합계 줄은 빼고, 공시한 계약(public/fact 의 deal)과 금액이 3% 안이면 뺀다
python3 -B tools/orders.py <보고서 폴더> [--show]"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); U = {'백만': 1e-2, '천': 1e-5, '억': 1, '십억': 10, '조': 1e4, None: 1e-8}
def num(c): c = c.strip(); m = re.fullmatch(r'\(?([\d,]+(?:\.\d+)?)\)?', c); return 0.0 if c in ('-', '') else None if not m else float(m[1].replace(',', ''))
DAY = re.compile(r"(?:20)?\d\d[.\-/년 ]+\d{1,2}(?:[.\-/월 ]+\d{1,2}일?)?|20\d\d년"); DUL = re.compile(r'합 ?계|소 ?계|총 ?계|^계$|^기 ?타|외 ?\d|^-?$|다수|여러|각 ?사|비공개|^국내|^해외|^[A-Z] ?사$')
def main(d, show):
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; Y = json.load(open(H + '/prior-year.json')); O = {}
    for t, v in P['co'].items():
        rv = (Y.get(t, {}).get('2025', {}).get('rev') or [0])[0]; f = f'{d}/{t}.txt.gz'
        if not rv or rv < 50 or not os.path.exists(f): continue
        x = gzip.open(f, 'rt', errors='ignore').read().split('\n=== ')[0]; no = re.search(r'rcpNo=(\d{14})', x[:400]); i = x.find('\n## 2. '); j = x.find('\n## III.'); L = x[:j if j > 0 else len(x)].split('\n'); u = None; R = []
        try: z = open(f'{H}/../public/fact/{t}.js', encoding='utf8').read(); D = [q['a'] / 1e8 for q in json.JSONDecoder().raw_decode(z[z.index(']=') + 2:])[0].get('deal') or [] if q.get('a')]
        except OSError: D = []
        k = 0
        while k < len(L):
            l = L[k]; m = re.search(r'단위 ?[:：]? ?[^)\n|]*?(십억|백만|천|억|조)? ?원', l); u = (U[m[1]], k) if m else u
            c = [z.strip() for z in l.split('|')]; hd = ' '.join(c)
            if not (len(c) >= 5 and re.search('잔고|잔액', hd) and re.search('수주 ?총액|계약 ?금액|도급액|수주 ?금액|총 ?액', hd)): k += 1; continue
            C = next((q for q, z in enumerate(c) if re.search('거래처|발주처|발주자|계약 ?상대|고객|수요처', z)), None); N = next((q for q, z in enumerate(c) if re.search('품목|공사명|프로젝트|계약명|품명|내용|구분', z)), None); dc = [q for q, z in enumerate(c) if re.search('일자|납기|기간|일$|완공|종료', z)]; pair = k + 1 < len(L) and '수량' in L[k + 1] and '금액' in L[k + 1]; k += 1
            if C is None or not u or k - u[1] > 12: continue
            while k < len(L) and '|' in L[k]:
                a = [z.strip() for z in L[k].split('|')]; k += 1; first = next((q for q, z in enumerate(a) if q > C and not DAY.fullmatch(z) and num(z) is not None and num(z) > 0 and re.search(r'\d{3}', z)), None)
                if len(a) < 5 or C >= len(a) or DUL.search(a[C]) or DAY.match(a[C]) or re.search(r'자체 ?분양|분양 ?사업|^공공(?:기관)?$|(?: 외| 등)$|건설공사|조경공사|사업$|용역$|현장$|자이$|아파트|^분양', a[C]) or not re.search('[가-힣A-Za-z]{2}', a[C]) or first is None: continue
                V = [num(z) for z in a[first:]]; V = V[:next((q for q, z in enumerate(V) if z is None), len(V))]; T = V[1::2][:3] if pair and len(V) >= 6 else V[:3] if not pair else []
                if len(T) < 3 or not T[0] or abs(T[0] - T[1] - T[2]) > max(2, T[0] * .002): continue
                A, B_ = T[0] * u[0], T[2] * u[0]
                if A < rv * .05 or B_ < A * .05 or A > rv * 30 or any(abs(A / q - 1) <= .03 for q in D if q): continue
                dd = [z for z in a[:first] if DAY.fullmatch(z)]; R.append(['' if N is not None and N < len(a) and re.fullmatch(r'[\d.\- ]+', a[N]) else a[N] if N is not None and N < len(a) else '', a[C], dd[0] if dd else '', dd[1] if len(dd) > 1 else '', round(A, 1), round(B_, 1), L[k - 1][:300]])
        if R: R = sorted({(r[1], r[4]): r for r in R}.values(), key=lambda r: -r[4])[:6]; O[t] = {'no': no and no[1], 'r': R}
    json.dump(O, open(H + '/../src/orders.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('공시에 없는 큰 수주', len(O), '곳', sum(len(o['r']) for o in O.values()), '줄')
    if show: [print(t, P['co'][t][0], [r[:6] for r in o['r']][:3]) for t, o in O.items()]
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/ai30/g/fil', '--show' in sys.argv)
