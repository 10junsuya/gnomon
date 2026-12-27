#!/usr/bin/env python3
"""매출에서 원가와 판매비와관리비가 차지하는 몫이 1년 전보다 몇 %포인트 바뀌었나를 보고서의 원 단위 값으로 → src/share.json {종목: [원가, 판매비와관리비]}
앱 자료는 억 원 소수 한 자리라 매출이 작은 회사는 0.1~0.3%포인트 어긋난다. 앱 값과 1%포인트 넘게 다르면 화면은 앱 값을 쓴다. 읽는 곳은 src/proscript.js
python3 -B tools/share.py <3분기보고서 폴더>   시험: tools/test_say.mjs"""
import gzip, json, os, re, sys
UN = {'원': 1e8, '천원': 1e5, '백만원': 100, '억원': 1}
def nums(l):
    o = []
    for c in l.split('|')[1:]:
        c = c.strip()
        if re.fullmatch(r'[-−△(]*\s*[\d,]+(?:\.\d+)?\s*\)?', c) and re.search(r'\d', c): v = float(re.sub(r'[^\d.]', '', c)); o.append(-v if re.match(r'[-−△(]', c) else v)
        elif c in ('-', '－'): o.append(0.0)
    return o
def unit(L, i):
    for k in range(min(i, len(L) - 1), max(-1, i - 60), -1):
        m = re.search(r'단위\s*[:;]?\s*(백만원|천원|억원|원)', L[k])
        if m: return UN[m[1]]
def read(L):
    for i in [i for i, l in enumerate(L) if re.match(r'##.*손익계산서', l)]:
        seg = L[i:i + 60]; u = unit(L, i + 8) or unit(L, i + 5)
        if not u or not any('3개월' in l for l in seg[:16]): continue
        o = {}
        for l in seg:
            v = nums(l); n = re.sub(r'\(.*?\)|[\sIVXⅠ-Ⅻ.\d]', '', l.split('|')[0])
            if len(v) < 4: continue
            k = 'rev' if re.match(r'(매출액|매출|수익|영업수익|고객과의계약에서생기는수익|수익매출액)$', n) else 'cogs' if n == '매출원가' else 'sga' if re.match(r'판매비(와|및)(일반)?관리비$', n) else 'op' if re.match(r'영업(이익|손익|손실)', n) else None
            if k and k not in o: o[k] = (v[0] / u, v[2] / u)
        if len(o) == 4: return o
def main(d):
    O = {}
    for f in sorted(os.listdir(d)):
        p = read(gzip.open(f'{d}/{f}', 'rt', errors='ignore').read().split('\n')); t = f.split('.')[0]
        if not p or min(p['rev']) <= 0: continue
        O[t] = [round((abs(p[k][0]) / p['rev'][0] - abs(p[k][1]) / p['rev'][1]) * 100, 4) for k in ('cogs', 'sga')]
    json.dump(O, open(os.path.dirname(os.path.abspath(__file__)) + '/../src/share.json', 'w'), separators=(',', ':')); print(len(O))
if __name__ == '__main__': main(sys.argv[1].rstrip('/'))
