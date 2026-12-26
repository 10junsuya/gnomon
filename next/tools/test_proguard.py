#!/usr/bin/env python3
"""proguard.py 시험. 답을 아는 장난감 회사로: 고치기, 비우기, 멀쩡한 것 안 건드리기, 두 번 돌려도 같음, 깨진 자료. python3 test_proguard.py"""
import copy, random, json, os
import proguard as G
E = 1e8; Q = [f'{y}Q{q}' for y in range(2023, 2027) for q in range(1, 5)][:15]
def co(rev=1000, grow=1.0, season=(1, 1, 1, 1), seed=1):
    R = random.Random(seed); out = {}
    for i, q in enumerate(Q):
        r = rev * grow ** i * season[int(q[5]) - 1] * R.uniform(.96, 1.04); c, s = r * .7, r * .2; a = max(r, rev) * 5 * R.uniform(.98, 1.02); l = a * .4
        v = dict(rev=r, cogs=c, gp=r - c, sga=s, op=r - c - s, ni=(r - c - s) * .8, cfo=r * .1, capex=r * .05, assets=a, ca=a * .5, cash=a * .1, ar=r * .6, inv=r * .5, ppe=a * .3, liab=l, cl=l * .6, eq=a - l)
        out[q] = {k: round(x * E) for k, x in v.items()}
    return out
two = lambda D: {q: {k: r[k] for k in ('rev', 'op', 'ni', 'assets', 'liab', 'eq')} for q, r in D.items()}
n = 0
def ok(x, w):
    global n; n += 1; assert x, w
def same(a, b, k, q): return abs(a[q][k] - b[q][k]) < 1e6
for s in range(40):   # 멀쩡한 회사, 계절이 큰 회사, 자라는 회사, 4분기가 늘 작은 회사
    for z in (dict(), dict(season=(.3, 1.9, 1.2, .2)), dict(grow=1.12), dict(grow=.9), dict(season=(1, 1, 1, .4)), dict(rev=20)):
        D = co(seed=s, **z); T = two(D); B = copy.deepcopy(D); ok(not G.clean(D, T, '의류') and D == B, ('멀쩡한데 건드림', z, s)); ok(not G.clean(D, {}, '의류'), '다른 갈래 없이')
D0 = co(); D = copy.deepcopy(D0)   # 백만 배, 그해 4분기도
nine = {k: sum(D[f'2024Q{i}'][k] for i in (1, 2, 3)) for k in G.IS}
for k in G.IS: D['2024Q4'][k] = D['2024Q4'][k] + nine[k] - nine[k] * 10 ** 6; D['2024Q3'][k] *= 10 ** 6
L = G.clean(D, two(D0)); ok(all(same(D, D0, k, q) for k in G.IS for q in Q), '단위'); ok({x[4] for x in L} == {1}, '단위 까닭')
D = copy.deepcopy(D0); cum = [sum(D0[f'2024Q{j}']['cfo'] for j in range(1, i + 1)) for i in (1, 2, 3, 4)]; D['2024Q3']['cfo'] = cum[2] * 10 ** 6 - cum[1]; D['2024Q4']['cfo'] = cum[3] - cum[2] * 10 ** 6
G.clean(D, two(D0)); ok(all(abs(D[q]['cfo'] - D0[q]['cfo']) < 1e4 for q in Q), '현금흐름 단위')
D = copy.deepcopy(D0); D['2024Q3']['ppe'] = 1e7; G.clean(D); ok(D['2024Q3']['ppe'] is None and D['2024Q2']['ppe'], '유형자산 꺼짐')
D = copy.deepcopy(D0); D['2024Q4']['capex'] += 2 * sum(D0[f'2024Q{i}']['capex'] for i in (1, 2, 3)); G.clean(D, two(D0)); ok(same(D, D0, 'capex', '2024Q4'), '설비투자 부호')
# 원문과 견주기: 부호가 분기마다 바뀐 누적, 누적이 줄어든 분기, 다른 줄이 들어온 잔액
c = [0]; [c.append(c[-1] + D0[f'2025Q{i}']['capex']) for i in (1, 2, 3, 4)]; sg = [1, 1, -1, 1, -1]; D = copy.deepcopy(D0)
for i in (1, 2, 3, 4): D[f'2025Q{i}']['capex'] = abs(sg[i] * c[i] - sg[i - 1] * c[i - 1]) if i > 1 else c[1]
A = {'capex': {'2025': c[4]}}; G.source(D, A); ok(all(same(D, D0, 'capex', f'2025Q{i}') for i in (1, 2, 3, 4)), '원문: 부호'); ok(not G.source(D, A), '원문: 두 번째')
D = copy.deepcopy(D0); L = G.source(D, {'capex': {'2025': c[4] - 2 * D0['2025Q3']['capex']}}); ok([(x[1], x[3]) for x in L] == [('capex', -D0['2025Q3']['capex'])] and L[0][0] == '2025Q3', '원문: 줄어든 누적')
D = copy.deepcopy(D0); D['2025Q4']['ar'] *= 5; G.source(D, {'ar': {'2025Q4': D0['2025Q4']['ar']}}); ok(D == D0, '원문: 매출채권'); ok(not G.source(D, {'ar': {'2025Q4': D0['2025Q4']['ar'] * 4}}), '원문 줄이 다른 줄이면 그대로')
D = copy.deepcopy(D0)
for q in ('2024Q1', '2024Q2', '2024Q3'): D[q]['ar'] = 3 * E
G.clean(D, two(D0)); ok([q for q in Q if D[q]['ar'] is None] == ['2024Q1', '2024Q2', '2024Q3'], '한동안 다른 줄')
D = copy.deepcopy(D0)   # 진짜로 늘고 준 매출채권: 유동자산과 자산도 함께 움직였다
for q in ('2024Q1', '2024Q2', '2024Q3'): z = D[q]['ar'] * 4; D[q]['ar'] += z; D[q]['ca'] += z; D[q]['assets'] += z; D[q]['liab'] += z
B = copy.deepcopy(D); G.clean(D); ok(D == B, '진짜로 는 매출채권')
D = copy.deepcopy(D0); D['2024Q3']['capex'] = D['2024Q3']['ppe'] * .8; G.clean(D); ok(D['2024Q3']['capex'] is None and D['2024Q2']['capex'], '설비투자만 튐')
D = copy.deepcopy(D0)   # 석 달 칸에 누적
for k in G.IS: D['2025Q3'][k] = sum(D0[f'2025Q{i}'][k] for i in (1, 2, 3))
D1 = copy.deepcopy(D); G.clean(D, two(D0)); ok(all(same(D, D0, k, '2025Q3') for k in G.IS), '누적(다른 갈래)'); G.clean(D1, {}); ok(all(same(D1, D0, k, '2025Q3') for k in G.IS), '누적(혼자)')
D = copy.deepcopy(D0)   # 비용 부호
for q in ('2025Q1', '2025Q2'): D[q]['cogs'] *= -1; D[q]['sga'] *= -1
G.clean(D); ok(all(same(D, D0, k, q) for k in G.IS for q in Q), '부호')
D = copy.deepcopy(D0)   # 중단 사업: 한 해가 다시 적혀 4분기가 틀림
D['2024Q4'].update(rev=-300 * E, cogs=-200 * E, gp=-100 * E, sga=-20 * E, op=-80 * E); G.clean(D, two(D0)); ok(D['2024Q4']['rev'] is None and D['2024Q4']['op'] is None and D['2024Q4']['ni'] is not None and D['2024Q3'] == D0['2024Q3'], '중단 사업')
D = copy.deepcopy(D0); D['2024Q2']['assets'] = 0; G.clean(D, two(D0)); ok(same(D, D0, 'assets', '2024Q2'), '자산 0')
D = copy.deepcopy(D0); D['2024Q2']['eq'] *= 1.1; G.clean(D); ok(D['2024Q2']['assets'] is None and D['2024Q2']['ca'] is not None, '재무상태표')
D = co(); D['2024Q4']['rev'] = -5 * E; D['2024Q4']['gp'] = -5 * E - D['2024Q4']['cogs']; B = copy.deepcopy(D); G.clean(D, {}, '증권'); ok(D['2024Q4']['rev'] == B['2024Q4']['rev'], '증권사는 매출이 음수일 수 있다')
R = random.Random(7)   # 깨진 자료: 빈 칸, 이상한 값, 빠진 분기. 죽지 않고, 두 번째에는 아무것도 바꾸지 않는다
for s in range(400):
    D = co(seed=s)
    for q in Q:
        for k in list(D[q]):
            x = R.random()
            if x < .06: D[q][k] = None
            elif x < .09: D[q][k] = R.choice([0, -D[q][k], D[q][k] * 10 ** 6, D[q][k] * 1000, D[q][k] // 1000, 1])
        if R.random() < .05: del D[q]
    G.clean(D, {}); B = copy.deepcopy(D); L = G.clean(D, {})
    ok(not L or len(L) < 25, '두 번째'); G.clean(D, {}); C = copy.deepcopy(D); G.clean(D, {}); ok(C == D, '세 번째에는 그대로')
    for r in D.values():
        for k, (a, b) in {'c': ('cl', 'liab'), 'd': ('ca', 'assets')}.items(): ok(r.get(a) is None or r.get(b) is None or r[a] <= r[b] + max(1.6 * E, .003 * abs(r[b])), '부분이 전체보다 큼')
ok(G.clean({}, {}) == [], '빈 회사')
print('시험', n, '개 모두 맞음')
