#!/usr/bin/env python3
"""금액이 없어서 까닭 읽기(whyai)에서 빠진 '회사가 적은 말'. 분기보고서 'II. 사업의 내용'에서 이번 분기 실적을 두고 쓴 문장을 규칙으로 뽑아(후보 281개) 읽어 보고 고른 것 (2026-12-26).
문장은 여기 적지 않고 앞머리만 적는다. 보고서에서 그 문장을 그대로 찾아 옮기고, 없으면 싣지 않는다. 까닭이라고 단정하지 않아 '회사가 적은 말' 묶음에 나온다.
python3 ownsay.py [보고서 폴더]   → public/whyai/<코드>.js 에 더하고 src/ai9idx.js 의 WHYAI 에 코드를 넣는다. 여러 번 돌려도 같다."""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); N = H + '/..'; FIL = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr:/tmp/qkr/quarter-kr').split(':')
SEC = '1. 사업의 개요'
PICK = {  # 코드: [(문장 앞머리, 누구 이야기, 언제: y 1년 전과 견준 3분기, 9 1~9월, q 앞 분기, 빈칸 모름, 방향)]
 '004430': [('전년 동분기 대비 재무성과는 우수하였으나', '', 'y', -1), ('고객사들의 선제적 구매와 시장 공급 부족에', '', 'q', 1), ('변화하는 시장역학과 지속되는 거시경제의', '산업용화학제품부문', '', 1), ('주석중간체는 주석잉곳의 가격상승에', '주석중간체', '', 1)],
 '014440': [('2026년 3분기 당사 매출액은 전분기 대비 증가하였으나', '', 'q', -1)],
 '0175C0': [('2026년 3분기 실적을 살펴보면, 기존 LTE', '', '', 1)],
 '096770': [('2026년 3분기 누적 당사는 유가 상승', '', '9', 1)],
 '141000': [('2026년 당분기 실적은 연결재무제표 기준으로', '', '', -1)],
 '159010': [('다만 신규 고객 및 제품의 확대에도', '', '', -1)],
 '000520': [('영업손실의 주요 원인은 삼일제약 베트남법인의', '연결 (자회사를 더한 숫자)', '9', -1), ('영업손실의 주요 원인은 설글리코타이드', '별도 (회사만)', '9', -1)],
 '081660': [('Acushnet 부문은 견조한 수요', 'Acushnet 부문', '', 1)],
}
def main():
    p = N + '/src/ai9idx.js'; s = open(p, encoding='utf-8').read(); m = re.search(r"(WHYAI = new Set\(')([^']*)(')", s); assert m, 'WHYAI 를 못 찾음'
    add, miss = [], []
    for c, L in PICK.items():
        f = next((x for x in (f'{d}/{c}.txt.gz' for d in FIL) if os.path.exists(x)), None)
        if not f: miss.append(c); continue
        t = gzip.open(f, 'rt', errors='replace').read(); k = t.find('\n=== ', 10); t = t[:k] if k > 0 else t; o = f'{N}/public/whyai/{c}.js'
        J = json.loads(open(o, encoding='utf-8').read().split('=', 2)[2]) if os.path.exists(o) else None
        if not J:
            jb = f'{N}/public/jb/{c}.js'; R = json.loads(open(jb, encoding='utf-8').read().split('=', 2)[2])['doc']['R'] if os.path.exists(jb) else None
            if not R: miss.append(c); continue
            J = {'q': '2026Q3', 'no': R['no'], 't': R['t'], 'a': []}
        J['a'] = [x for x in J['a'] if not x.get('own')]
        for h, who, cmp_, d in L:
            x = re.search(re.escape(h) + r'[^\n]*?[다]\s?\.', t)
            if not x or len(x[0]) > 400: miss.append(c + ' ' + h); continue
            z = {'q': x[0].replace(' .', '.'), 'd': d, 'h': SEC, 'own': 1}
            if cmp_: z['cmp'] = cmp_
            if who: z['who'] = who
            J['a'].append(z)
        open(o, 'w', encoding='utf-8').write(f'(window.WHYAI9=window.WHYAI9||{{}})["{c}"]=' + json.dumps(J, ensure_ascii=False, separators=(',', ':'))); add.append(c)
    new = [c for c in add if c not in m[2].split()]
    if new: open(p + '.new', 'w', encoding='utf-8').write(s[:m.start(2)] + ' '.join(sorted(m[2].split() + new)) + s[m.end(2):]); os.replace(p + '.new', p)
    print('회사가 적은 말', len(add), '새 코드', new, '못 찾음', miss); return 1 if len(add) < .8 * len(PICK) else 0
if __name__ == '__main__': sys.exit(main())
