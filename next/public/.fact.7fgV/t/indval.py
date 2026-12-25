#!/usr/bin/env python3
"""반도체 밸류체인의 나눔을 노몬에 있는 세계 회사의 실적으로 셈한다. 조사기관 숫자를 쓰지 않는다.
쓰기: python3 tools/indval.py <메인 next 폴더>  → tools/indval-semi.json (proindx.py 가 읽는다)
셈법은 메인 지도의 tools/semisum.py 를 그대로 쓴다(최근 네 분기, 환율 고정, 삼성전자는 DS 부문)."""
import json, sys
src = open(sys.argv[1] + '/tools/semisum.py').read().replace('pathlib.Path(__file__).resolve().parents[1]', f'pathlib.Path({sys.argv[1]!r})'); src = src[:src.index("s = re.sub(r'<script>window")]
g = {}; exec(src, g); N, C, hq, ACT, pick, RG = g['N'], g['C'], g['hq'], {a[0]: a for a in g['ACT']}, g['g'], g['RG']
MAP = {'des': ['eda', 'logic', 'dao'], 'tool': ['eq'], 'mat': ['mat'], 'mem': ['mem'], 'fdy': ['fab'], 'pack': ['atp']}
rev, op = (lambda t: N[t][1][0]), (lambda t: N[t][1][1]); T = sum(op(t) for t in N); O = {'step': {}, 'n': len(N), 'op': round(T, 1), 'fx': 1341.06}
nm = lambda t: '삼성전자 DS' if t == '005930' else C[t]['n']
for k, A in MAP.items():
    L = [t for a in A for t in pick(*ACT[a][3])]; R, P = sum(map(rev, L)), sum(map(op, L)); pos = {r: sum(max(0, op(t)) for t in L if hq(t) == r) for r in RG}; S = sum(pos.values())
    O['step'][k] = {'n': len(L), 'rev': round(R, 1), 'op': round(P, 1), 'share': round(P / T * 100, 1), 'opm': round(P / R * 100, 1), 'nat': [round(pos[r] / S * 100, 1) for r in RG], 'top': [[t, nm(t), round(rev(t), 1), round(op(t) / rev(t) * 100, 1)] for t in sorted(L, key=lambda t: -op(t))[:6]], 'part': [[{'eda': 'EDA·IP', 'logic': '로직 칩', 'dao': '아날로그·전력 칩'}.get(a, ACT[a][1]), round(sum(op(t) for t in pick(*ACT[a][3])) / T * 100, 1)] for a in A] if len(A) > 1 else []}
O['sale'], O['nk'] = g['sale'], len(g['allk'])
top = lambda L: [[t, nm(t), round(rev(t), 1)] for t in sorted(L, key=lambda t: -rev(t))]
O['big'] = [['AI·로직 칩', '팹리스와 CPU', top(['NVDA', 'AVGO', 'INTC', 'AMD', 'QCOM']), '엔비디아 매출에는 시스템 판매가, 브로드컴에는 소프트웨어가 들어 있어요'], ['메모리', 'D램, 낸드', top(['005930', 'SKHY', 'MU', 'SNDK']), '삼성전자는 DS 부문 전체라 파운드리와 시스템LSI가 들어 있어요. 키옥시아와 중국 회사는 없어요'],
            ['파운드리', '위탁 생산', top(['TSM', 'UMC', 'GFS', 'TSEM', '000990']), '삼성전자 파운드리는 매출을 따로 밝히지 않아 없어요. SMIC도 없어요'], ['전공정 장비', '노광, 증착, 식각, 검사', top(['ASML', 'AMAT', 'LRCX', 'TOELY', 'KLAC']), ''],
            ['OSAT', '패키징, 테스트 대행', top(['ASX', 'AMKR', '067310', '036540']), 'ASE 매출에는 전자제품 조립(EMS)이 들어 있어요. JCET는 없어요'], ['EDA·IP', '설계 소프트웨어, 설계 자산', top(['SNPS', 'CDNS', 'ARM', 'RMBS']), '지멘스 EDA는 매출을 따로 밝히지 않아 없어요']]
O['own'] = [['EUV 노광 장비', 'ASML', 100, '만드는 곳이 한 곳뿐이에요', '2026년'], ['ABF 필름', '아지노모토', 95, '회사 발표, 95% 넘게', '2026년'], ['SoC 테스터', '어드반테스트', 66, '회사가 스스로 어림한 값', '2025년']]
O['use'] = {'n': 'TSMC 용도별 매출, 2026년 3분기', 'r': [['HPC', 68], ['스마트폰', 21], ['IoT', 4], ['자동차', 4], ['소비자 가전', 1], ['기타', 2]], 'u': 'https://investor.tsmc.com/english/quarterly-results/2026/q3'}
assert sum(x[1] for x in O['use']['r']) == 100 and abs(sum(v['share'] for v in O['step'].values()) - 100) < .3
json.dump(O, open('tools/indval-semi.json', 'w'), ensure_ascii=False, indent=0)
for k, v in O['step'].items(): print(k, v['n'], v['share'], v['opm'], v['nat'], v['part'])
print(O['sale'], O['nk']); [print(b[0], b[2]) for b in O['big']]
