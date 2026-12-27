"""소개의 제품 비중 시험.  python3 tools/test_intro.py [사업보고서 글 폴더]
① 꼴마다 손으로 만든 표 ② 앞서 틀렸던 회사 ③ 모든 회사: 비율의 꼴과 순서, 품목이 아닌 이름"""
import glob, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import introtab as I
bad = []; ok = lambda x, m: x or bad.append(m)
def S(txt, rev): r = I.read(txt, rev); return dict(r[1]) if r else {}
H = '(단위 : 백만원)\n사업부문 | 매출유형 | 품목 | 상표 | 매출액 | 비율\n'
r = S(H + '의약품 | 제품 | 항생제 | 가나 | 6,000 | 6.0%\n점안제 | 다라 | 14,000 | 14.0%\n기 타 | 80,000 | 80.0%\n합계 | 100,000 | 100.0%', 1000); ok('항생제' not in r or r['항생제'] < 7, ('기타를 앞 품목에 더함', r))
r = S('(단위 : 백만원)\n사업부문 | 품 목 | 용도 | 상표 | 매출액 | 비율\n가나기 | A 등 | 검사 | 없음 | 50,000 | 50.0%\n다라기 | B 등 | 50,000 | 50.0%\n합 계 | 100,000 | 100.0%', 1000); ok(r.get('가나기', 0) < 51, ('뒤 칸이 빠진 줄을 앞 부문에 더함', r))
r = S('(단위 : 백만원)\n품목 | 구분 | 2025년 | 2024년\n가나약 | 내수 | 60,000 | 1,000\n수출 | 10,000 | 1,000\n다라약 | 내수 | 30,000 | 1,000\n합 계 | 내수 | 90,000 | 2,000\n수출 | 10,000 | 1,000\n합계 | 100,000 | 3,000', 1000); ok(abs(r.get('가나약', 0) - 70) < .2, ('합계 뒤의 수출을 품목에 더함', r))
ok(not S('(단위 : 백만원)\n품목 | 2025년\n수량 | 금액\n비육돈 | 99,000 | 50,000\n비육우 | 1,000 | 50,000\n합계 | 100,000 | 100,000', 1000), '수량을 금액으로 읽음')
ok(not S('품목 | 매출유형 | 2025년\n수량 | 금액\n건과 | 수출 | 4,080 | 95,380\n내수 | 376 | 8,791\n합 계 | 4,456 | 104,171', 45801), '자회사 표를 십억 원으로 읽음 (롯데웰푸드)'); ok(not S('품목 | 2025년\n건과 | 95,380\n빙과 | 8,791\n합계 | 104,171', 45801), '회사 매출의 2.3%인 표')
O = os.path.dirname(os.path.abspath(__file__)) + '/../public/one'; n = m = 0
def J(p): t = open(p, encoding='utf8').read(); return json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]
ONE = {os.path.basename(f)[:-3]: J(f) for f in glob.glob(O + '/*.js')}
for c, (w, hi) in {'067290': ('항생제', 1), '001540': ('레보살탄', 5), '000520': ('액티피드', 3), '001060': ('프렌즈', 3), '044960': ('Dog', 6), '102460': ('소화기', 7), '258830': ('LapSingle', 15), '098460': ('3D AOI', 52), '005180': ('냉장', 41), '298690': ('화물', 1), '306200': ('강관', 93), '443060': ('벙커링', 40)}.items():
    for k, p in ONE.get(c, {}).get('s') or []: ok(w not in k or p <= hi, (c, k, p, '원문보다 큼'))
hand = set(json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/introhand.json')))
for c, o in ONE.items():
    s = o.get('s') or []
    if not s or c in hand: continue
    n += 1; ok(all(0 < p <= (100 if c != '020560' else 101) for _, p in s) and len({k for k, _ in s}) == len(s), (c, '비율이 이상함', s)); ok(all(a[1] >= b[1] for a, b in zip(s, [z for z in s[1:] if z[0] != '기타'])), (c, '큰 순서가 아님', s))   # 아시아나는 회사 사이 거래를 빼기 앞이라 합이 100을 넘는다
    ok(not any(re.search(r'고객사|^[A-Z] ?사$|고유상표|매출 ?\\d위|^직판|^직접 ?판매|^대리점', k) for k, _ in s), (c, '품목이 아닌 이름', s))
print(f'소개 {n}곳', '통과' if not bad else f'{len(bad)}가지 떨어짐'); [print('틀림', b) for b in bad[:30]]; sys.exit(bool(bad))
