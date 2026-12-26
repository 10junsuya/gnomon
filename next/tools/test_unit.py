#!/usr/bin/env python3
"""화면의 2026년 3분기 숫자를 모든 회사에서 보고서 원문과 견준다: 단위(천, 백만), 돈(달러), 석 달과 누적, 연결과 개별(연결이 있는데 별도를 쓰는 곳), 결산 달. 아주 작은 값도.
python3 tools/test_unit.py <보고서 원문 폴더>   목록은 test-unit.json. 자산이나 매출이 다르면 끝 값 1"""
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr'; s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); I = {k: i for i, k in enumerate(P['cols'])}; e = P['Q'].index('2026Q3'); st = collections.Counter(); bad = []
for c, v in P['co'].items():
    f = f'{FL}/{c}.txt.gz'; r = v[7][e - v[6]] if 0 <= e - v[6] < len(v[7]) else None
    if not os.path.exists(f): st['원문 없음'] += 1; continue
    if not r or all(x is None for x in r[:17]): st['화면이 빔'] += 1; continue
    t = gzip.open(f, 'rt', errors='replace').read(); fs = P.get('own', []); R, _ = Y.filing(t, v[3] == '연결' and c not in fs); q = R.get('Q3', {}); con = Y.filing(t, True)[0].get('Q3', {}) if v[3] != '연결' or c in fs else {}; full = re.search(r'제 ?\d+ ?기 (20\d\d\.\d\d)\.\d\d 부터 2026\.09', t); st['회사'] += 1
    u = re.search(r'(?m)^## [24]-1\. .*재무상태표.*$', t); u = u and re.search(r'단위\s*[:：]?\s*([^)\n|]{1,12})', t[u.end():u.end() + 600])
    if u and not re.search('원', u[1]): bad.append(['돈', c, v[0], u[1], r[I['assets']], '']); continue
    if 'off' not in P.get('fy', {}).get(c, {}) and con.get('assets') and any(len(con.get(k) or []) >= 4 for k in ('rev', 'op', 'ni')): bad.append(['연결이 있는데 별도를 씀', c, v[0], r[I['rev']], (con.get('rev') or [''])[0], '']); continue
    for k in ('assets', 'eq', 'rev', 'op', 'ni'):
        z = q.get(k) or []; a = r[I[k]]
        if k in Y.IS: b = None if full or len(z) < 4 else z[0] if z[0] is not None else 0 if z[1] is not None else None
        else: b = z[0] if z else None
        if a is None or b is None: st[k + ' 못 견줌'] += 1; continue
        st[k] += 1
        if abs(a - b) > max(.06, abs(b) * .002, .6 if abs(b) >= 1000 else 0): bad.append([k, c, v[0], a, b, round(a / b, 5) if b else ''])
# 설비투자: 올해 세 분기를 더하면 원문 현금흐름표의 1~9월 누적과 같아야 한다(부호까지). 원문의 누적이 앞 분기보다 줄면 그 분기는 마이너스다 (종근당)
CX = re.compile(r'(?:\(\d+\)|[\dⅠⅡⅢⅣ.]*)?(?:투자활동으로분류된)?유형자산의?(?:취득|증가)(?:\(주.*)?$')
for c, v in P['co'].items():
    f = f'{FL}/{c}.txt.gz'; k = e - v[6]
    if c in P.get('fy', {}) or c in P.get('cur', {}) or k < 2 or len(v[7]) <= k or not os.path.exists(f): st['capex 안 견줌'] += 1; continue
    d = [(r or [None] * 18)[I['capex']] for r in v[7][k - 2:k + 1]]; t = gzip.open(f, 'rt', errors='replace').read(); own = c in P.get('own', []); m = re.search(rf'(?m)^## {"2" if v[3] == "연결" and not own else "4"}-\d+\. .*현금흐름표', t)
    if None in d or not m: st['capex 못 견줌'] += 1; continue
    b = t[m.end():].split('\n## ', 1)[0]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', b[:600]); sc = Y.U.get(u[1] if u else '원'); w = next((Y.num(l.split(' | ')[1]) for l in b.split('\n') if ' | ' in l and CX.match(re.sub(r'\s', '', l.split(' | ')[0])) and Y.num(l.split(' | ')[1]) is not None), None)
    if w is None or sc is None: st['capex 못 견줌'] += 1; continue
    st['capex'] += 1
    if abs(sum(d) - abs(w * sc)) > max(.3, .003 * abs(w * sc)): bad.append(['capex', c, v[0], d, round(abs(w * sc), 1), ''])
json.dump(bad, open(H + '/test-unit.json', 'w'), ensure_ascii=False, indent=0); n = collections.Counter(b[0] for b in bad); print(dict(st)); [print('다름', *b) for b in bad[:40]]; print('다른 칸', dict(n)); sys.exit(1 if n['돈'] or n['연결이 있는데 별도를 씀'] or n['assets'] or n['rev'] or n['capex'] else 0)
