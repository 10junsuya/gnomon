#!/usr/bin/env python3
"""재무 옆 칸의 '올해 1~9월, 지난해 1~9월'이 3분기보고서의 누적 칸에 그대로 있나 → src/ninebad.json {종목: {항목: [올해 못 찾음, 지난해 못 찾음]}}. 거기 든 값은 화면에 안 적는다
회사가 지난해 값을 다시 나눠 적으면(이자를 영업활동에서 빼는 것 따위) 분기를 더한 값이 이번 보고서의 1년 전 칸과 다르다
쓰기: node 로 뽑은 줄({t, nine:{항목:[올해, 지난해]}} JSON, 한 줄에 한 곳)을 받는다: python3 ninechk.py <줄 파일.gz> <보고서 폴더>"""
import gzip, json, os, re, sys
RX = {'rev': '매출|수익', 'op': '영업 ?(?:이익|손실|손익)', 'ni': '순 ?(?:이익|손실|손익)', 'cfo': '영업 ?활동', 'capex': '취득|증가|구입|매입', 'sga': '판매비|관리비|합 ?계|비용', 'cogs': '원가|비용', 'gp': '총 ?(?:이익|손실|손익)'}
CELL = re.compile(r'[-−△(]{0,2}\s*[\d,]{2,}\s*\)?'); O = {}; n = [0, 0]
for l0 in gzip.open(sys.argv[1], 'rt'):
    d = json.loads(l0); f = f"{sys.argv[2]}/{d['t']}.txt.gz"
    if not d.get('nine') or not os.path.exists(f): continue
    V = {k: [] for k in RX}
    for l in gzip.open(f, 'rt', errors='replace').read().split('\n'):
        if '|' not in l: continue
        h, *c = l.split('|')
        for k, r in RX.items():
            if k in d['nine'] and re.search(r, h): V[k] += [int(re.sub(r'\D', '', x)) for x in c if CELL.fullmatch(x.strip())]
    for k, w in d['nine'].items():
        b = [int(v is not None and not any(abs(x / u - abs(v)) <= max(.35, abs(v) * .0015) for x in set(V[k]) for u in (1e8, 1e5, 100, 1))) for v in w]; n[0] += sum(v is not None for v in w); n[1] += sum(b)
        if any(b): O.setdefault(d['t'], {})[k] = b
json.dump(O, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/ninebad.json'), 'w'), separators=(',', ':')); print('본 값', n[0], '못 찾아 비운 값', n[1], '회사', len(O))
