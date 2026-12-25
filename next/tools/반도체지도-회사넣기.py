"""반도체 지도에 새 회사를 넣는다. (2026-12-25 아홉 곳) python3 tools/반도체지도-회사넣기.py → semisum.py → maps.py
회사 숫자와 거래는 public/co/<기호>.js 에서만 가져온다. 다른 회사 줄에 이름만 있던 곳은 기호로 잇는다."""
import json, re, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; P = R / 'maps/semi.html'; s = P.read_text(); i = s.index('window.DATA=') + 12; D, n = json.JSONDecoder().raw_decode(s[i:])
FX = {'EUR': 1720, 'JPY': 9.4, 'TWD': 42.8, 'USD': 1341.06}
NEW = {'IFNNY': ('아날로그와 전력 칩', 'EUR', '차와 AI 서버의 전기를 다루는 칩'), 'RNECY': ('아날로그와 전력 칩', 'JPY', '차와 공장 기계를 움직이는 제어 칩'), '2454': ('휴대폰, 통신, 화면 칩', 'TWD', '휴대폰 두뇌 칩, 와이파이와 TV 칩'),
       'KXIAY': ('메모리', 'JPY', '전원을 꺼도 남는 낸드 메모리'), 'SIUIF': ('위탁 생산', 'USD', '중국에서 남의 설계대로 칩 생산'), 'DSCSY': ('칩 포장', 'JPY', '원판을 얇게 갈고 낱개로 자르는 장비'),
       'SHECY': ('소재와 마스크', 'JPY', '실리콘 원판과 감광액. 염화비닐도 만듦'), 'ASMIY': ('칩 만드는 장비', 'EUR', '원자 한 층씩 막을 쌓는 장비'), 'BESIY': ('칩 포장', 'EUR', '칩을 구리로 바로 맞붙이는 장비')}
AKA = {'IFNNY': '인피니언', 'RNECY': '르네사스', '2454': '미디어텍', 'KXIAY': '키옥시아', 'SIUIF': 'SMIC', 'DSCSY': '디스코', 'SHECY': '신에쓰', 'ASMIY': 'ASM인터내셔널', 'BESIY': '베시'}
co = lambda t: (lambda x: json.loads(x[x.index('"]=') + 3:].rstrip().rstrip(';')))((R / f'public/co/{t}.js').read_text())
def rev(t):
    m = re.match(r'([\d,.]+)(조|억)', D['c'][t]['F'][0]); return float(m[1].replace(',', '')) * (1 if m[2] == '조' else 1e-4)
full = lambda a: f'{a:.1f}조 원' if a < 10 else f'{round(a)}조 원'
for t, (g, cur, d) in NEW.items():
    o = co(t); q = [r[:4] for r in o['q']['q'] if r[2] is not None][-8:]; q = [[a, b, c] for a, b, c, *_ in q]; L = q[-4:]; assert len(L) == 4
    a = sum(x[1] for x in L) * FX[cur] / 1e12; m = f'{round(sum(x[2] for x in L) / sum(x[1] for x in L) * 100)}%'
    D['c'][t] = {'n': o['n'], 's': 'L' if a >= 12 else 'M' if a >= 3 else 'S', 'k': 0, 'd': d, 'f': m, 'q': q, 'g': o['tag'], 'F': [full(a) if a >= 1 else f'{round(a * 1e4):,}억 원', m]}
    G = [x for x in D['g'][g] if x != t]; at = next((k for k, x in enumerate(G) if x != '005930' and rev(x) < rev(t)), len(G)); G.insert(at, t); D['g'][g] = G
    D['r'][t] = [[k or nm, nm, side, tx, 1] for side, A in ((0, o['up']), (1, o['down'])) for nm, k, tx, _ in A if tx]
for t in list(D['r']):   # 이름만 있던 줄을 기호로
    for v in D['r'][t]:
        for k, nm in AKA.items():
            if v[0] == v[1] and v[0] not in D['c'] and re.fullmatch(re.escape(nm) + r'(?: \(.*\))?', v[1]): v[0], v[1] = k, nm
for t in NEW:   # 맞은편 회사에도 같은 거래를 적는다
    for v in D['r'][t]:
        if v[0] in D['c'] and not any(z[0] == t for z in D['r'].get(v[0], [])): D['r'].setdefault(v[0], []).append([t, D['c'][t]['n'], 1 - v[2], v[3], 0])
    for k in D['r']:
        for v in D['r'][k]:
            if v[0] == t and k in D['c'] and not any(z[0] == k for z in D['r'][t]): D['r'][t].append([k, D['c'][k]['n'], 1 - v[2], v[3], 0])
for v in D['r']['AMAT']:
    if v[0] == 'BESIY': v[3] = '칩을 맞붙이는 본딩 기술, 어플라이드가 지분 약 20%를 가진 곳'
s = s[:i] + json.dumps(D, ensure_ascii=False) + s[i + n:]
P.write_text(s); print({t: (D['c'][t]['F'], D['g'][NEW[t][0]].index(t), len(D['r'][t])) for t in NEW})
