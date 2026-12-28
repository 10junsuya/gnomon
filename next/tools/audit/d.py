#!/usr/bin/env python3
"""감사기 D: 증명된 문장만 말하기로 한 뒤, 다시 돌아오면 안 되는 것들을 온 회사에서 센다. 모두 0이어야 한다 (0이 아니면 떨어짐). 읽기만 한다
python3 -B tools/audit/d.py <dump.gz>   (dump: bash tools/audit/dump.sh <dump.gz>)   걸린 것은 OUT/d.json"""
import gzip, json, os, re, subprocess, sys, collections
import base as B
F = B.Fin(); P = F.P; N = B.N; HIT = collections.OrderedDict(); T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; Q, Y = '2026Q3', '2025Q3'
def evx(t):
    try: s = open(f'{N}/public/evx/{t}.js', encoding='utf8').read(); return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0].get('i', [])
    except (OSError, ValueError): return []
def add(k, *x): HIT.setdefault(k, []).append(list(x))
for k in ('D1 빈칸을 0원으로 적음', 'D2 매출총이익이 매출과 같은데 말함', 'D3 원가가 든 판관비', 'D4 자본금으로 나눈 비율', 'D5 13달 넘는 계약에 기간이 없음', 'D6 현금을 줄인 것이 줄어든 CAPEX', 'D7 줄을 나누는 법이 바뀐 부문 비중을 이음', 'D8 다른 공장의 가동률을 이음', 'D9 별도인데 연결 기준', 'D10 장부의 부호가 재무와 거꾸로', 'D11 같은 사건이 여러 줄, 면제, 철회 금액', 'D12 이미 맺은 계약에 언제 맺는지 물음', 'D13 읽은 10% 고객이 화면에 없음', 'D14 숫자가 통째로 빈 상대', 'D15 달라진 묶음의 앞해 4분기를 견줌'): HIT[k] = []
def jb(t):
    try: s = open(f'{N}/public/jb/{t}.js', encoding='utf8').read(); return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0]
    except (OSError, ValueError): return {}
C9 = json.load(open(N + '/tools/cust9.json'))
for o in T:
    t, n = o['t'], o['n']; say = [o['ov'], *[z[1] + ' ' + str(z[2]) for z in o['q']], *[x for z in o['s'] for x in z[1]]]; g = lambda q, k: F.g(t, q, k); X = {i['no']: i for i in evx(t)}
    for s in say:
        for m in re.finditer(r'(?:^|[ ,(])(매출|영업이익|순이익|매출원가|매출총이익|판관비|영업현금흐름|재고자산|매출채권)(?:은|는|이|가)(?: 1년 전)?(?: 거의)? ([^,.]{0,24}?)(?<![\d,.])0원', s):   # 재무 표의 칸이 빈 것을 0원으로 읽었나 (주석 표의 없는 줄은 합이 맞을 때만 말하므로 0이 맞다)
            k = {'매출': 'rev', '영업이익': 'op', '순이익': 'ni', '매출원가': 'cogs', '매출총이익': 'gp', '판관비': 'sga', '영업현금흐름': 'cfo', '재고자산': 'inv', '매출채권': 'ar'}[m[1]]
            if not any(abs(F.g(t, q, k) if F.g(t, q, k) is not None else F.was(t, q, k) if F.was(t, q, k) is not None else 9) < .051 for q in F.Q[-9:]): add('D1 빈칸을 0원으로 적음', t, n, s[max(0, m.start() - 20):m.end() + 40])
        if '0원에서 0원' in s or '매출은 비슷한 적자' in s: add('D1 빈칸을 0원으로 적음', t, n, s[:160])
        if g(Q, 'gp') is not None and g(Q, 'gp') == g(Q, 'rev') and not (g(Q, 'cogs') or 0) > 0 and '매출총이익' in s: add('D2 매출총이익이 매출과 같은데 말함', t, n, s[:120])
    for q in F.Q[-9:]:   # 지금은 원가를 나눠 적는데 이 분기에는 매출 - 영업이익이 모두 판관비로 적힌 곳
        r, s, op, c = (F.g(t, q, k) for k in ('rev', 'sga', 'op', 'cogs'))
        if r and r > 5 and s and op is not None and not c and abs(r - op - s) <= max(.1, .002 * r) and s > .5 * r and (F.g(t, Q, 'cogs') or 0) > .3 * (F.g(t, Q, 'rev') or 1e9): add('D3 원가가 든 판관비', t, n, q, r, s)
    for x in o['lg']: add('D5 13달 넘는 계약에 기간이 없음', t, n, x)
    if re.search(r'(?:줄인|늘린) 것은 (?:줄어든|늘어난) (?:설비투자|CAPEX)', o['c1'] + ' '.join(say)): 
        m = re.search(r'현금[^.]{0,40}(?:줄인 것은 줄어든|늘린 것은 늘어난) (?:설비투자|CAPEX)[^.]*', o['c1'] + ' '.join(say)); m and add('D6 현금을 줄인 것이 줄어든 CAPEX', t, n, m[0])
    if any(v is None and p >= 10 for _, p, v in o['sr']):
        for w, p, v in o['sr']: v is not None and abs(v - p) >= 15 and add('D7 줄을 나누는 법이 바뀐 부문 비중을 이음', t, n, w, p, v)
    if F.co[t][3] == '별도' or t in P.get('own', []):
        if re.search('연결 기준', o['vr'].split('까지 1년')[0]) and '별도 기준' not in o['vr']: add('D9 별도인데 연결 기준', t, n, re.search('.{0,40}연결 기준', o['vr'])[0])
    J = jb(t); H = J.get('head') or {}
    for k in ('op', 'ni'):
        for i, v in enumerate(H.get(k) or []):
            z = J.get('q') and g([J['q'], f"{int(J['q'][:4]) - 1}{J['q'][4:]}"][i], k)
            if v and z and v * z < 0 and abs(v + z) <= .051 and abs(v) > .06: add('D10 장부의 부호가 재무와 거꾸로', t, n, k, v, z)
    for z in o['q']:
        i = X.get(z[3] if isinstance(z[3], str) else '')
        if i and i['ty'] == 'con' and re.search('언제 (?:맺|체결)', z[1]) and not re.search('본계약|본 계약', z[1]): add('D12 이미 맺은 계약에 언제 맺는지 물음', t, n, z[1][:120])
    if t in C9 and not re.search('10%를 넘는 고객', json.dumps(o['ch'] or '', ensure_ascii=False)): add('D13 읽은 10% 고객이 화면에 없음', t, n)
    for c in o['vs'][1:]:
        r = F.row(c, Q)
        if not r or all(v is None for v in r[:17]): add('D14 숫자가 통째로 빈 상대', t, n, c, F.co[c][0])
def run(k, *a, rx): 
    r = subprocess.run([sys.executable, '-B', *a], cwd=N, capture_output=True, text=True, env={**os.environ, 'OUT': ''}); s = r.stdout.split('\n')[0]; m = re.search(rx, s)
    if r.returncode or not m: add(k, '못 돌림', (r.stderr or s)[-200:])
    elif int(m[1]): add(k, s[:300])
run('D4 자본금으로 나눈 비율', 'tools/capeq.py', B.EV, '--count', rx=r'비율 (\d+) 건'); run('D8 다른 공장의 가동률을 이음', 'tools/factfix.py', '--count', rx=r'가동률 (\d+) 줄')
r = subprocess.run([sys.executable, '-B', 'tools/evfix4.py', B.EV, '--count'], cwd=N, capture_output=True, text=True).stdout.split('\n')[0]; re.search(r'\{\}', r) or add('D11 같은 사건이 여러 줄, 면제, 철회 금액', r[:300])
for o in T:   # 옛 묶음의 4분기: 까닭 문장이 있는 회사는 내 숫자 칸에서 비워야 한다 (검사는 tools/test_scope.mjs). 여기서는 문장이 다시 적은 분기와 맞는지만
    if o['o4'] and not re.search('2025년 4분기', o['o4']): add('D15 달라진 묶음의 앞해 4분기를 견줌', o['t'], o['n'], o['o4'][:100])
for k in HIT: print(k, len(HIT[k]), '건', len({x[0] for x in HIT[k]}), '곳')
B.dump('d', HIT); sys.exit(any(HIT.values()))
