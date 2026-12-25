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
print('통과')
