#!/usr/bin/env python3
"""감사기 M: 열째 엄한 채점의 뿌리가 다시 생겼나. 온 회사에서 세고 0이 아니면 떨어진다(--old 는 세기만)
python3 -B tools/audit/m.py <dump.gz> [--old]
M1 깨진 최대주주 계약을 맺은 것으로   M2 부동산·지분·설비 줄에 샀는지 팔았는지 없음   M3 사채의 만기를 '돈이 들어오는 날'로, 마일스톤 날을 넘기는 날로   M4 환율 손익의 반쪽(수익 줄에 손실이, 한쪽 이름만)   M5 판관비의 대손 되돌림을 말 안 함   M6 순이익 까닭에 기타포괄 줄   M7 1년 전에도 비슷한 돈을 한 번뿐이라고, 큰 매각이익이 빠짐   M8 본문에 금액이 있는데 빈 계약   M9 지난해 비중의 합이 100에서 8 넘게 벗어남"""
import collections, gzip, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.realpath(H + '/../..'); T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; SRC = os.environ.get('EVSRC', '/tmp/evk/src'); HIT = collections.OrderedDict(); sys.path.insert(0, N + '/tools')
import proevx as V, evright as E
def js(d, c):
    try: s = open(f'{N}/public/{d}/{c}.js', encoding='utf8').read()
    except OSError: return {}
    return json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]
S = lambda f: json.load(open(f'{N}/src/{f}', encoding='utf8')); OV = S('live.json')['over']; O9 = S('once9.json')
def add(k, *x): HIT.setdefault(k, []).append(x)
for k in 'M1 깨진 최대주주 계약을 맺은 것으로|M2 샀는지 팔았는지 없음|M3 날짜의 이름이 다름|M4 환율의 반쪽|M5 대손 되돌림을 말 안 함|M6 순이익 까닭에 기타포괄 줄|M7 해마다 나는 돈을 한 번뿐이라고|M7b 글로 적은 큰 매각이익이 빠짐|M8 본문에 금액이 있는데 빈 계약|M9 지난해 비중의 합'.split('|'): HIT[k] = []
KY = list(HIT)
for o in T:
    c = o['t']; X = {i['no']: i for i in js('evx', c).get('i', [])}; D = None; qs = json.dumps([o.get('q'), o.get('s')], ensure_ascii=False)
    for i in X.values():
        if i['ty'] == 'own' or i['ty'] == 'con' and not i.get('amt') and not i.get('off'):
            D = V.docs(SRC + '/events-doc-kr', c) if D is None else D; v = D.get(i['no'])
            if v and i['ty'] == 'own' and '양수도계약해제' in V.sq(v[1]) and not i['t'].endswith('해제'): add(KY[0], c, i['no'], i['t'])
            if v and i['ty'] == 'con' and len(v[2]) > 100 and E.amount(v[2]): add(KY[8], c, i['no'], i['t'][:40])
    br = [i for i in X.values() if i['ty'] == 'own' and i['t'].endswith('해제') and i['d'] >= '20260701']
    if br and re.search('바뀌는 (?:주식 )?계약을? ?(?:을 )?공시했습니다', qs) and not any(i['ty'] == 'own' and re.search('주식 계약$', i['t']) and i['no'] not in OV and i['d'] >= br[0]['d'] for i in X.values()): add(KY[0], c, '질문·대본', br[0]['no'])
    for r in o.get('ye') or []:
        i = X.get(r[0])
        if i and i['ty'] in ('ma', 'sell', 'inv') and not re.search('취득|처분|양수|양도|매각|매입|인수|투자|신축|증축|신설|증설|건립|건설|공사|구축|리뉴얼|사기로|팔기로|빌리기로|들여놓는|나눠 받음', r[3] + ' ' + r[4]): add(KY[1], c, r[0], r[3][:50], r[4][:60])
        if i and i['ty'] == 'cb' and (m := re.search(r'돈이 들어오는 날 (\d\d)\.(\d\d)\.(\d\d)에서 (\d\d)', r[4])) and int(m[4]) >= 29: add(KY[2], c, r[0], r[4][:80])
    for m in re.finditer(r'돈이 들어오는 날을 20\d\d년[^.]{0,30}에서 (20\d\d)년', qs):
        if int(m[1]) >= 2029: add(KY[2], c, m[0])
    J = js('jb', c); w = J.get('opw') or {}; z = next((x for x in w.get('i', []) if re.search('대손|기대신용|채권.*손상', x[0]) and '기타의' not in x[0] and x[1] < -.95 and x[2] > 0), None); h = (J.get('head') or {}).get('op') or [0, 0]
    if z and w.get('k') == 'sga' and h[0] and h[1] and z[2] - z[1] >= abs(h[0] - h[1]) * .3 and (z[2] - z[1]) * (h[0] - h[1]) > 0 and w['t'][1] - w['t'][0] > 0 and z[2] - z[1] >= (w['t'][1] - w['t'][0]) * .3 and '늘린 것은 줄어든 판관비' in (o.get('ov') or '') and not re.search('대손|되돌', o['ov'][:900] + qs): add(KY[4], c, z[:3])
    for x in ((J.get('niw') or {}).get('i') or []) + [[y[1], *y[2:4]] for y in (J.get('niw') or {}).get('th') or []]:
        if re.search('포괄손익(?!-)|귀속되는|주당', x[0]) and not re.search('공정가치|인식 ?금융자산', x[0]) and '재분류' not in x[0]: add(KY[5], c, x[0][:40])
    on = (o.get('once') or ['', ''])
    for n, a, b in (O9.get(c) or {}).get('s', []):
        if on[0] == '있음' and abs(a) >= 5 and re.search(rf'판 (?:이익|손실) {abs(a):,.0f}억', on[1]): add(KY[6], c, n, a, b)
    for z in (O9.get(c) or {}).get('t', []):
        if f'{z[1]:,.0f}억' not in on[1]: add(KY[7], c, z[:2])
    s = o.get('sr') or []; a, b = [x[1] for x in s if x[1] is not None], [x[2] for x in s if len(x) > 2 and x[2] is not None]; f = js('fact', c)
    if a and len(a) == len(b) and abs(sum(a) - 100) < 3 and abs(sum(b) - 100) > 8:
        L = next((l for l in (f.get('now') or {}).get('l', []) if l[0] == f.get('y')), None); lt = ((f.get('now') or {}).get('lt') or {}).get(str(f.get('y')))
        if L is None or not lt and 60 <= sum(b) < 100: continue   # 빠진 줄은 화면이 '올해 표에 없는 줄'로 따로 말한다(gone)
        if L is None: continue   # 이름으로 이은 지난해 보고서의 비중. 올해 없어진 줄만큼 모자란다
        if not (lt and L and abs(sum(b) - sum(L[1]) / lt * 100) < 1): add(KY[8 + 1], c, round(sum(b), 1))   # 표가 스스로 적은 합계로 나눴으면 줄이 빠진 만큼 100에 못 미치는 것이 맞다
F = json.load(open(N + '/tools/fxtab.json', encoding='utf8')); K = lambda n: re.sub(r'\([^)]*\)', '', n)
for c, z in F.items():
    for g, v in z['g'].items():
        for x in v[2]:
            q = re.findall(r'\((금융수익|금융원가|금융비용|기타수익|기타비용|영업외수익|영업외비용)\)', x[0])
            if q and (re.search('수익', q[0]) and re.search('차손$|환산손실$', K(x[0])) or re.search('원가|비용', q[0]) and re.search('차익$|환산이익$', K(x[0]))): add(KY[3], c, g, x[:3])
        N9 = [x[0] for x in v[2]]
        if len(N9) != len(set(N9)) and any(N9.count(n) > 1 for n in N9 if re.search(r'\((?:금융|기타)', n)): add(KY[3], c, g, '같은 이름이 두 번')
bad = 0; out = os.environ.get('OUT', '/tmp/ai30/M'); os.makedirs(out, exist_ok=True); json.dump(HIT, open(out + '/m.json', 'w'), ensure_ascii=False)
for k, L in HIT.items(): print(k, len(L), '건', len({x[0] for x in L}), '곳'); [print('   ', *map(str, x)) for x in L[:3]]; bad += len(L)
print('감사 M', bad); sys.exit(bool(bad) and '--old' not in sys.argv)
