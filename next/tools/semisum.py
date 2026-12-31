"""반도체 지도의 합계를 노몬에 있는 회사 실적으로 셈한다. python3 tools/semisum.py
이익의 나눔은 본업 이익으로 한다. 매출은 사슬 안에서 두 번 세어지기 때문이다."""
import json, re, pathlib
P = pathlib.Path(__file__).resolve().parents[1] / 'maps/semi.html'
s = P.read_text(); j = s.index('window.DATA=') + 12; D, _ = json.JSONDecoder().raw_decode(s[j:]); C, G = D['c'], D['g']
Q8 = ['2024Q4', '2025Q1', '2025Q2', '2025Q3', '2025Q4', '2026Q1', '2026Q2', '2026Q3']
# 삼성전자 반도체(DS) 부문, 조 원. 회사 분기 실적 발표
DS = {'2024Q4': (30.1, 2.9), '2025Q1': (25.1, 1.1), '2025Q2': (27.9, .4), '2025Q3': (33.1, 7.0), '2025Q4': (44.0, 16.4), '2026Q1': (81.7, 53.7), '2026Q2': (127.5, 89.2), '2026Q3': (147.1, 106.5)}
FX = {'ASML': 1720, 'TSM': 42.8, 'UMC': 42.8, 'ASX': 42.8, 'TOELY': 9.4, 'ATEYY': 9.4, 'SKHY': 1, 'IFNNY': 1720, 'ASMIY': 1720, 'BESIY': 1720, 'RNECY': 9.4, 'KXIAY': 9.4, 'DSCSY': 9.4, 'SHECY': 9.4, '2454': 42.8}
OUT = {'SHECY': '신에쓰화학은 염화비닐', '000150': '두산은 건설기계와 발전 설비', '011070': 'LG이노텍은 카메라', '009150': '삼성전기는 콘덴서', '166090': '하나머티리얼즈는 하나마이크론 숫자에 들어 있음'}
won = lambda t: 1 if C[t].get('k') else FX.get(t, 1341.06)
idx = lambda q: int(q[:4]) * 4 + int(q[5])
def num(t):  # 회사마다 가장 최근 네 분기와 그 앞 네 분기. (매출, 이익) 조 원. 분기가 이어지지 않으면 비운다
    L = [(q, a, b) for q, (a, b) in DS.items()] if t == '005930' else [(q, r * won(t) / 1e12, o * won(t) / 1e12) for q, r, o in C[t]['q'] if r is not None and o is not None]
    def four(x): return x if len(x) == 4 and idx(x[-1][0]) - idx(x[0][0]) == 3 else None
    b = four(L[-4:]); a = four(L[-8:-4]) if b and len(L) >= 8 and idx(b[0][0]) - idx(L[-5][0]) == 1 else None
    return a, b
def shown(x):
    m = re.match(r'([\d,.]+)(조|억)', x); return float(m[1].replace(',', '')) / (1 if m[2] == '조' else 1e4)
N, short, S8 = {}, [], {}
sm = lambda x, k: sum(v[k] for v in x)
for t in C:
    if t in OUT: continue
    a, b = num(t)
    if not b:   # 분기가 비면 화면에 적힌 한 해 값으로 셈한다
        w = shown(C[t]['F'][0]); m = float(C[t]['F'][1].replace('−', '-').rstrip('%')) / 100; short.append((t, C[t]['n'], C[t]['F'])); N[t] = [None, (w, w * m)]; continue
    N[t] = [(sm(a, 1), sm(a, 2)) if a else None, (sm(b, 1), sm(b, 2))]; S8[t] = (a or []) + b
    if t != '005930': assert abs(N[t][1][0] / shown(C[t]['F'][0]) - 1) < .05, (t, N[t], C[t]['F'])   # 화면에 적힌 매출과 맞아야 한다
print('한 해 값으로 셈한 곳', short)
keys = list(G); g = lambda *n: [t for k in n for t in G[k] if t in N]
ACT = [('eda', '설계 도구와 설계도', 'd', ['설계 도구와 설계도']), ('logic', '계산과 통신 칩', 'd', ['AI와 서버 칩', '휴대폰, 통신, 화면 칩']), ('dao', '아날로그와 전력 칩', 'd', ['아날로그와 전력 칩']), ('mem', '메모리', 'm', ['메모리']),
       ('fab', '위탁 생산', 'm', ['위탁 생산']), ('eq', '장비와 검사', 'e', ['칩 만드는 장비', '장비 속 부품', '검사와 시험']), ('mat', '소재', 'e', ['소재와 마스크']), ('atp', '포장과 기판', 'm', ['칩 포장', '기판'])]
HQ = {**{t: 'EU' for t in 'ARM ASML STM NXPI IFNNY ASMIY BESIY'.split()}, **{t: 'TW' for t in 'TSM UMC ASX SIMO 2454'.split()}, **{t: 'JP' for t in 'TOELY ATEYY RNECY KXIAY DSCSY SHECY'.split()}, 'SIUIF': 'CN', **{t: 'RW' for t in 'TSEM NVMI CAMT'.split()}, 'SKHY': 'KR'}
hq = lambda t: HQ.get(t) or ('KR' if C[t].get('k') else 'US'); RG = ['US', 'EU', 'JP', 'KR', 'TW', 'CN', 'RW']
yr = lambda t, i, k: N[t][1 if i else 0][k]
seen = [t for a in ACT for t in g(*a[3])]; assert len(seen) == len(set(seen)) == len(N)
op = {a[0]: sum(yr(t, 4, 1) for t in g(*a[3])) for a in ACT}; T = sum(op.values())
def split(tot, w):  # 큰 나머지 순서로 나눠 합을 맞춘다
    S = sum(w); f = [tot * x / S for x in w]; r = [int(x) for x in f]
    for i in sorted(range(len(w)), key=lambda i: r[i] - f[i])[:tot - sum(r)]: r[i] += 1
    return r
cell = split(100, [op[a[0]] for a in ACT]); VAL = []
for a, n in zip(ACT, cell):
    L = g(*a[3]); w = [max(0, sum(yr(t, 4, 1) for t in L if hq(t) == r)) for r in RG]
    rev = sum(yr(t, 4, 0) for t in L); VAL.append([a[0], a[1], n, round(op[a[0]] / rev * 100), a[2], split(n, w) if n else [0] * 7, len(L), round(op[a[0]], 1)])
nat = {}
for r in RG:
    L = [t for t in N if hq(t) == r]
    if not L: continue
    o = sum(yr(t, 4, 1) for t in L); by = sorted(((a[1], sum(yr(t, 4, 1) for t in g(*a[3]) if hq(t) == r)) for a in ACT), key=lambda x: -x[1])[:3]
    nat[r] = [round(o / T * 100, 1), len(L), round(o, 1), [[n, round(x, 1)] for n, x in by if x > .05]]
KD = {'mem': G['메모리'], 'logic': ['NVDA', 'AVGO', '2454', 'MRVL', 'CRDO', 'ALAB', 'QCOM', 'SWKS', 'CRUS', 'SIMO', 'SYNA', '108320', 'LSCC', 'MXL', 'PI', '440110'], 'cpu': ['INTC', 'AMD'],
      'ana': ['TXN', 'ADI', 'IFNNY', 'NXPI', 'STM', 'MCHP', 'MPWR', 'SMTC', 'SITM', 'POWI', 'ALGM'], 'pow': ['ON', 'VSH', 'DIOD', 'AOSL', 'WOLF', 'VICR', 'NVTS']}
kind = {}
for k, L in KD.items():
    for t in L: assert N[t][0], t
    kind[k] = [round(sum(yr(t, 0, 0) for t in L), 1), round(sum(yr(t, 4, 0) for t in L), 1), len(L)]
allk = [t for L in KD.values() for t in L]
sale = [round(sum(S8[t][i][1] for t in allk), 1) for i in range(8)]   # 여덟 분기, 회사마다 가장 최근 분기가 맨 끝
for n, L in G.items():   # 제목 옆 '매출 ○조, 이익률 ○%'
    if any(t in OUT for t in L) and n != '장비 속 부품': D['t'][n] = ''; continue
    a, b = (sum(yr(t, 4, k) for t in L if t in N) for k in (0, 1)); D['t'][n] = f'매출 {round(a)}조, 이익률 {round(b / a * 100)}%'
print(D['t']); k = json.JSONDecoder().raw_decode(s[j:])[1]; s = s[:j] + json.dumps(D, ensure_ascii=False) + s[j + k:]
R = {'val': VAL, 'n': len(N), 'op': round(T, 1), 'nat': nat, 'kind': kind, 'sale': sale, 'nk': len(allk)}
s = re.sub(r'<script>window\.SEMI=.*?;</script>', '', s, flags=re.S)
i = s.index('<script>window.VAL100=') if 'window.VAL100=' in s else s.index('<script>window.FAB=')
s = s[:i] + '<script>window.SEMI=' + json.dumps(R, ensure_ascii=False) + ';</script>' + s[i:]
s = re.sub(r'window\.VAL100=\[\[.*?\]\]\];', '', s, flags=re.S); P.write_text(s); print(json.dumps(R, ensure_ascii=False, indent=0))
