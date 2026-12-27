#!/usr/bin/env python3
"""지분 취득 공시 가운데 있던 회사를 사는 것이 아니라 새로 세우는 회사에 돈을 넣는 것 → src/setup.json {접수번호: 1 새로 세움, 2 올해 세워진 회사}
1 은 표의 칸(취득방법, 회사와의 관계, 회사 이름의 '가칭')에 설립이라고 적힌 것만, 2 는 '발행회사는 2026년 … 설립된 신설법인'이라고 적힌 것만.   python3 tools/setup.py <events-doc-kr>"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); Y = '2026'
def kind(b):
    i = b.rfind('\n-\n'); b = b[i:] if i > 0 and len(b) - i > 800 else b; L = [[c.strip() for c in l.split(' | ')] for l in b.split('\n') if ' | ' in l]
    how = next((r[-1] for r in L if re.search(r'취득방법', re.sub(r'\s', '', r[0]))), ''); rel = ' '.join(r[-1] for r in L if '회사와관계' in re.sub(r'\s|의', '', ' '.join(r[:-1]))); nm = next((r[-1] for r in L if re.search(r'^1\.발행회사', re.sub(r'\s', '', r[0])) and '회사명' in ' '.join(r)), '') or next((' '.join(r) for r in L if '발행회사' in r[0] and '회사명' in ' '.join(r)), '')
    if re.search(r'설립', how) or re.search(r'신규 ?설립|설립 ?예정', rel) or '가칭' in nm: return 1
    t = b.replace('\n', ' ')
    if re.search(r'신규 ?설립 ?진행|법인 ?설립 ?시 ?선임|법인 ?설립 ?완료 ?시', t): return 1
    if re.search(rf'발행회사(?:인|는|의|가)[^.]{{0,60}}(?:{Y}년[^.]{{0,30}}(?:설립|신설)|당해 ?신설 ?법인)', t): return 2
    return 0
if __name__ == '__main__':
    o, bz = {}, {}   # bz: 영업양수도에서 넘기는 사업의 매출 [억 원, 이 회사 매출의 %] → src/bizrev.json (HLB제약: 값은 5억이지만 매출은 503억)
    for f in glob.glob(sys.argv[1] + '/*.json.gz'):
        for no, (d, t, b) in json.load(gzip.open(f)).items():
            if d >= Y + '0101' and re.search(r'영업양[수도]결정', re.sub(r'\s', '', t)):
                m = re.findall(r'재무내용\(원\) \| 매출액 \| ([\d,]+) \| [\d,]+ \| ([\d.]+)', b)
                if m: bz[no] = [round(float(m[-1][0].replace(',', '')) / 1e8, 1), float(m[-1][1])]
            if d >= Y + '0101' and re.search(r'출자증권취득결정|출자증권양수', re.sub(r'\s', '', t)):
                k = kind(b)
                if k: o[no] = k
    json.dump(o, open(H + '/../src/setup.json', 'w'), separators=(',', ':'), sort_keys=True); json.dump(bz, open(H + '/../src/bizrev.json', 'w'), separators=(',', ':'), sort_keys=True); print('넘기는 사업의 매출', len(bz), '새로 세우는 회사', sum(v == 1 for v in o.values()), '올해 세워진 회사', sum(v == 2 for v in o.values()))
