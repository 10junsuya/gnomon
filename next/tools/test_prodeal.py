"""해지가 맞는 계약에 붙는지. python3 test_prodeal.py"""
import prodeal as P
o = lambda no, who, start, amt, end='20321231', date='20240101', name='전기차 배터리 공급계약', **k: dict(kind='order', no=no, date=date, name=name, who=who, start=start, amt=amt, end=end, **k)
e = lambda no, who, start, amt, end='20321231', date='20251217', name='전기차 배터리 공급계약', **k: dict(kind='end', no=no, date=date, name=name, who=who, start=start, amt=amt, end=end, why='상대가 해지를 알림', **k)
cut = lambda L: {x['no']: x['cut'][1] for x in L if x.get('cut')}
F, M = o('1', 'Ford Motor Company', '20270101', 96), o('2', 'Mercedes-Benz AG', '20280301', 20, '20350630', '20251208')
assert cut(P.link([dict(F), dict(M), e('9', 'Ford Motor Company', '20270101', 96)])) == {'1': '9'}                       # 이름이 같은 두 계약
assert cut(P.link([dict(M), e('9', 'Ford Motor Company', '20270101', 96)])) == {}                                           # 원래 계약이 없으면 따로 둔다
assert cut(P.link([o('1', '가', '20240101', 100), e('9', '가', '20240101', 30)])) == {'1': '9'}                            # 일부 해지
assert cut(P.link([o('1', '국내 배터리 회사', '20230414', 31), e('9', 'Our Next Energy', '20230216', 40)])) == {}          # 시작일, 상대, 금액이 다 다름
assert cut(P.link([o('1', '', '20240522', 1166, name='믹싱시스템'), o('2', 'RENERA', '20230421', 124, name='믹싱시스템', date='20250407'), e('9', 'LG Energy Solution Arizona', '20240522', 1154, name='믹싱시스템')])) == {'1': '9'}   # 상대를 숨긴 계약
L = P.link([dict(F), dict(F, no='3', date='20250101', fix=1, amt=90, first='20240101'), e('9', 'Ford Motor Company', '20270101', 90)]); assert len(L) == 1 and L[0]['hist'] and L[0]['cut'][1] == '9'   # 고친 뒤의 금액으로 해지
assert len(P.link([dict(F), dict(F, no='3')])) == 2 and P.link([]) == []
assert P.link([dict(F), e('9', 'Ford Motor Company', '20270101', 96)]) == P.link([dict(F), e('9', 'Ford Motor Company', '20270101', 96)])
# 상대와 이름이 같은 계약이 여럿일 때: 정정표의 '정정 전' 금액과 끝나는 날이 맞는 것만 고친 앞판이다 (삼성바이오로직스와 로슈, 일성건설 5001과 5005, 삼성E&A P4와 P5, 동성화인텍과 삼성중공업)
R1, R2 = o('1', '로슈', '20230101', 6053, name='의약품 위탁생산계약', date='20231201'), o('2', '로슈', '20230601', 2344, name='의약품 위탁생산계약', date='20230901')
L = P.link([dict(R1), dict(R2), o('3', '로슈', '20230601', 2414, name='의약품 위탁생산계약', date='20241118', fix=1, wa=2344, first='20230901')]); assert {x['no']: [h[2] for h in x.get('hist', [])] for x in L} == {'1': [], '2': [2344, 2414]}
L = P.link([o('1', '육군', '20240101', 263, name='시설공사(5001)'), o('3', '육군', '20240101', 800, name='시설공사(5005)', date='20250101', fix=1, wa=783, first='20240101')]); assert len(L) == 2 and not any(x.get('hist') for x in L)   # 앞판이 없으면 아무 데도 붙이지 않는다
L = P.link([o('1', '가', '20240101', 100), o('3', '가', '20240101', 100, end='20330101', date='20250101', fix=1, we='20321231', first='20250101')]); assert len(L) == 1 and [h[3] for h in L[0]['hist']] == ['20321231', '20330101']   # 제출일을 잘못 적은 정정
L = P.link([o('1', '', '20240101', None, name='상품공급'), o('3', 'BAE', '20240101', 175, name='장약 공급', date='20250101', fix=1, wa='-', wn='상품공급', ww='', first='20240101')]); assert len(L) == 1 and [h[2] for h in L[0]['hist']] == [None, 175]   # 숨겼던 금액을 처음 밝힌 것
print('통과')
