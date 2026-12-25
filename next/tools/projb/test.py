"""장부 시험. python3 tools/projb/test.py  (외부 라이브러리 없음, 원문은 git 에서 꺼내 쓰고 지움)"""
import sys, os, random, json, hashlib, subprocess, time, re; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ledger import *; import ev, check, make, tempfile
TMP = tempfile.mkdtemp()
def BK(c, year=None): q = f'{TMP}/{c}{year or ""}.txt'; os.path.exists(q) or make.filing(c, q, 1 if year else 0); return B(c, q, year)
ok = bad = 0
def T(name, cond):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print('떨어짐:', name)
# --- 낱낱
T('괄호는 음수', num('(1,234)') == -1234 and num('−') is None and num('12.5%') == 12.5 and num('') is None)
T('날짜', ev.dt('2026년 8월 5일') == '20260805' and ev.dt('-') == '' and ev.nm('99,500,000,000 1.3') == 99.5e9)
T('반올림 구간', sumok([100], [('a', [33], 1), ('b', [33], 2), ('c', [33], 3)], 0, 0) and not sumok([100], [('a', [33], 1), ('b', [33], 2), ('c', [30], 3)], 0, 0))
class X: pass
def tb(rows): t = X(); t.rows = [(l, v, i + 1) for i, (l, v) in enumerate(rows)]; t.cols = []; return t
G = groups(tb([(['수익 합계'], [30.]), (['수익 합계', '가'], [10.]), (['나'], [20.]), (['비용 합계'], [9.]), (['비용 합계', '다'], [4.]), (['라'], [5.])]))
T('묶음 둘', [(g[0], [c[0] for c in g[2]]) for g in G] == [('수익 합계', ['가', '나']), ('비용 합계', ['다', '라'])])
G = groups(tb([(['총'], [60.]), (['총', '가'], [30.]), (['가', '가1'], [10.]), (['가2'], [20.]), (['나'], [30.])])); T('묶음 속 묶음: 합이 차면 부모로', [c[0] for c in G[0][2]] == ['가', '나'] and [c[0] for c in G[1][2]] == ['가1', '가2'])
T('합계가 끝에', groups(tb([(['가'], [10.]), (['나'], [20.]), (['영업비용'], [30.])]))[0][0] == '영업비용')
T('머리 되살리기', leaves([['부문의 합계', '부문의 합계 합계'], ['영업부문', '부문간 제거한 금액'], ['가', '나']], 4) == ['가', '나', '부문간 제거한 금액', '부문의 합계 합계'])
T('사이에 다른 칸이 낀 머리 (팬오션)', leaves([['부문', '부문 합계'], ['보고부문', '기타사업 / 미배분', '중요한 조정사항'], ['벌크', '컨테이너', '유조선', 'LNG', '곡물사업', '부문간 제거한 금액']], 8) == ['벌크', '컨테이너', '유조선', 'LNG', '곡물사업', '기타사업 / 미배분', '부문간 제거한 금액', '부문 합계'])
# --- 등식 풀기: 답을 아는 자료
R = random.Random(1); hit = miss = fake = 0
for _ in range(300):
    n = R.randint(3, 8); C_ = [(i, tuple(round(R.uniform(-5000, 5000), 2) for _ in range(4))) for i in range(n)]; S = [(i, R.choice((1, -1))) for i in sorted(R.sample(range(n), R.randint(2, min(5, n))))]
    t = tuple(round(sum(g * C_[i][1][z] for i, g in S), 2) for z in range(4)); r = solve(t, C_, .01); hit += r is not None and sorted(r) == S; miss += r is None
    fake += solve(tuple(R.uniform(-9000, 9000) for _ in range(4)), C_, .01) is not None
T(f'등식 300개 되찾기 {hit}, 못 풂 {miss}', hit >= 298); T(f'아무 숫자에 거짓 등식 {fake}', fake == 0)
# --- 사건의 때
period(); E = lambda **k: {'k': 'order', 'd': '20260520', 'amt': 100e8, **k}
T('내년에 시작', ev.reach(E(a='20270101', b='20271231'))[0] == '아님'); T('1년 전에도 있던', ev.reach(E(a='20240101', b='20281231'))[0] == '아님'); T('새로 시작', ev.reach(E(a='20260701', b='20260930'))[0] == '가능' and abs(ev.reach(E(a='20260701', b='20260930'))[2] - 100) < 1e-6); T('기간 없음', ev.reach(E(a='', b=''))[0] == '모름')
T('지분 10%', ev.reach({'k': 'acq', 'd': '20260616', 'a': '20260708', 'own': 9.97})[0] == '아님'); T('다시 맺은 계약은 앞뒤가 지워짐', abs(ev.net(E(a='20241001', b='20250930')) + ev.net(E(a='20251001', b='20260930'))) < 1e-6)
# --- 글: 앞서 틀렸던 문장들이 다시 들어오지 않는가
def SN(x, sec='4. 매출 및 수주상황', yr=None): period(yr); return sent([sec, x], [(0, sec)], 0, 2)
P_ = [('기아', '영업이익은 해외시장 중심의 인센티브 증가 영향, 원재료비 상승 영향 등으로 전년 동기 대비 8.1% 감소한 6조 6,519억원을 기록하였습니다', 'op', -1), ('제룡전기', '3분기(7~9월) 영업이익은 미국 관세 환입 효과로 전년동기 대비 3.6% 증가한 233억원을 기록하였습니다', 'op', 1), ('현대모비스', '모듈 및 부품제조사업 매출은 2025년 3분기 대비 환율효과 및 해외법인 신공장 운영 등에 따라 증가 하였으며, 당기에 이어졌습니다', 'rev', 1)]
for n, x, k, g in P_: r = [z for z in SN(x) if z['self']]; T('받아야 할 문장 ' + n, any(z['k'] == k and z['g'] == g for z in r))
N_ = [('SK하이닉스(까닭 말 없음)', '당사의 3분기 매출은 104.6조원으로 전 분기 대비 32%, 전년 동기 대비 328% 증가, 사상 처음으로 분기 매출 100조원을 돌파하며 최대 매출 실적을 경신하였습니다'), ('POSCO(한국 전체 수출)', '한국전체의 수출실적은 전년 대비 56.8% 증가하였으며, 한국전체 실적 대비 회사의 실적 비중은 0.7%입니다'), ('LG유플러스(시장)', '종합유선방송시장의 방송사업수익은 1조 6,399억원으로 치열한 디지털 가입자 영입으로 인한 매출 둔화로 인해 전년 대비 2.6% 감소하였습니다'),
      ('IPARK(순이익의 까닭)', '당기순이익은 영업이익 증가 등으로 전기 대비 24억원 증가한 1,581억원 입니다'), ('하나(일반영업이익)', '이는 이자이익의 성장으로 일반영업이익이 전년대비 7,913억 증가한 영향이 컸습니다'), ('와이씨(주어 없음)', 'AI 디바이스와 고대역폭 메모리 확대로 성능요구와 테스트 강도가 높아지면서 테스트 장비 매출은 전년 대비 55% 급증했습니다'), ('앞일', '4분기 매출은 신제품 효과로 전년 대비 증가할 것으로 예상됩니다'), ('E1(금융수익)', '금융비용이 188억원 증가하고 금융수익은 15억원 감소함에 따라, 법인세 차감전순이익은 전년 대비 44.9% 감소한 349억원을 달성하였습니다')]
for n, x in N_: T('버려야 할 문장 ' + n, not [z for z in SN(x) if z['self']])
T('고철값은 파는 값이 아님', not [z for z in SN('고철 단가가 전년 대비 큰폭으로 상승하였습니다. 2026년 3분기에도 이어졌습니다', '2. 주요 제품 및 서비스') if z['k'] == 'price']); T('풀이말의 방향', [z['g'] for z in SN('아연정광은 제련비의 하락 및 국제 금속 가격의 급등으로 전기 대비 큰 폭으로 상승하였으며, 당사의 매입 추이는 다음과 같습니다', '3. 원재료 및 생산설비')] == [1])
# --- 계정 이름
C1 = lambda n: next((k for k, p in CAT if re.search(p, n.replace(' ', ''))), None)
for n, k in (('외화자산ㆍ부채 관련 실현손실', '환율'), ('통화스왑평가손실', '파생상품과 확정계약'), ('기타의대손상각비', None), ('유형자산손상차손', '자산을 다시 매긴 값'), ('외환차익', '환율'), ('확정계약평가손실', '파생상품과 확정계약'), ('외화평가손실', '환율')): T('갈래 ' + n, C1(n) == k)
# --- 깨진 입력
src = (make.filing('003230', TMP + '/003230.txt'), open(TMP + '/003230.txt', encoding='utf-8').read())[1]; L0 = src.split('\n'); p = TMP + '/t.txt'; crash = []; fine = 0; wrong = 0
def attempt(txt, tag):
    global fine, wrong
    open(p, 'w', encoding='utf-8').write(txt)
    try: J = B('003230', p).run(); fine += 1; json.dumps(J); return J
    except ValueError as e: fine += '손익계산서' in str(e) or crash.append((tag, 'ValueError', str(e)[:80])) or 0
    except Exception as e: crash.append((tag, type(e).__name__, str(e)[:80]))
h0 = L0[0]
attempt(h0 + '\n', '머리만'); 
for k in range(12): attempt('\n'.join(L0[:R.randint(300, len(L0))]), f'잘림 {k}')
for k in range(12): attempt('\n'.join(l for i, l in enumerate(L0) if i == 0 or R.random() > .03), f'줄 빠짐 {k}')
for k in range(8): attempt('\n'.join(l if i == 0 or R.random() > .05 else l.replace(' | ', ' ', 1) for i, l in enumerate(L0)), f'칸 빠짐 {k}')
_y = BK('015760', 2025).run(); _o = [x for x in _y['why'] if x['of'] == 'op' and x['t'].startswith('회사가 적은')]
T('한전 영업이익: 이로 인해만 있는 문장과 한수원 이야기는 까닭이 아님', not _o)
_s = '2025년 매출은 LNG 거래 확대 영향 등으로 0.35% 증가하였으며, 영업이익은 0.65% 증가한 1조 1,653억원입니다'; T('매출의 까닭을 영업이익에 붙이지 않음', told(_s, 'rev') and not told(_s, 'op') and told('업황 부진 영향으로 매출은 3% 감소하고 영업이익은 5% 감소하였습니다', 'op') and not told('이로 인해 영업이익은 전년보다 5조원 증가하였습니다', 'op'))
_z = BK('086280').run(); T('속을 다 못 나눈 환율은 합을 말하지 않음 (현대글로비스)', not any(x.get('k') == '환율' for x in _z['where']) and not any(x['t'] == '환율' for x in _z['why']) and any(x['t'] == 'half' for x in _z['unk']))
_z = BK('161390').run(); T('줄여 적은 줄의 부호를 지키기 (한국타이어)', any(x['t'] == '잡이익' and '−350억' in x['pro'][0] for x in _z['why']))
_z = BK('013580').run(); T('손실이 커졌는데 이익이라 부르지 않음 (계룡건설산업)', any(x['k'] == '지분법' and '손실 42억' in x['say'] and '손실 89억' in x['say'] for x in _z['where']))
_z = BK('010130').run(); T('매출채권과 기타채권이 한 줄이면 매출채권이라 하지 않음 (고려아연)', not any(x['of'] == 'ar' for x in _z['why']))
_g = [x for x in BK('078930', 2025).run()['near'] if x['of'] == 'op' and x['t'].startswith('회사가 적은')][0]; T('GS 자회사 문장은 다른 기준으로', _g['fit'] == -1)
T(f'깨진 입력에서 멈추지 않음 {crash[:4]}', not crash)
# 주석의 숫자 하나가 틀리면 그 표를 쓰지 않는가
i = next(i for i, l in enumerate(L0) if l.startswith('종업원급여 | 101,490,698')); L1 = list(L0); L1[i] = L1[i].replace('101,490,698', '171,490,698'); J1 = attempt('\n'.join(L1), '숫자 바뀜'); T('합이 안 맞는 표는 버림', J1 and not any(x.get('k') == '비용의 성격' for x in J1['where']) and any(x.get('k') == '비용의 성격' for x in BK('003230').run()['where']))
os.remove(p)
# --- 언제나 같은 결과 (씨앗이 다른 프로세스 셋)
hs = set()
for s_ in ('0', '1', '7'): hs.add(subprocess.run([sys.executable, '-c', f"import sys, json, hashlib; sys.path.insert(0, {H!r}); from ledger import B; import make, tempfile; t = tempfile.mkdtemp(); BK = lambda c: (make.filing(c, t + '/' + c), B(c, t + '/' + c))[1]; print(hashlib.sha256(json.dumps([BK(c).run() for c in ('010130', '105560', '012450')], ensure_ascii=False).encode()).hexdigest())"], capture_output=True, text=True, env={**os.environ, 'PYTHONHASHSEED': s_}).stdout.strip())
T(f'같은 결과 {len(hs)}', len(hs) == 1 and '' not in hs)
# --- 근거: 모든 줄에 원문 자리
miss = [(c, x['id']) for c in ('009150', '012450', '196170') for J in [BK(c).run()] for b in ('move', 'where', 'tie', 'why', 'near', 'event') for x in J[b] if not x.get('src')]; T(f'근거 없는 줄 {miss[:3]}', not miss)
# --- 끈 종류가 까닭 칸에 없는가, 금액을 바꾸면 거르는가
J = BK('010130').run(); T('끈 종류 없음', all(x['grade'] in ON and x.get('fit', 1) == 1 for x in J['why']) and any(x['grade'] not in ON for x in J['near']))
w = J['where'][0]; w['say'] = re.sub(r'[\d,]+(?=억|조)', '7,777', w['say'], count=1); T('틀린 금액을 찾음', w['id'] in {b[0] for b in check.run(J, TMP + '/010130.txt')[1]})
import shutil; shutil.rmtree(TMP)
print(f'시험 {ok + bad}개 가운데 {ok}개 통과')
sys.exit(bool(bad))
