#!/usr/bin/env python3
"""감사기 I: 아홉째 엄한 채점의 뿌리. 고친 공시의 처음 값, 상장에 걸린 일과 거둬들인 자금 계획, 석 달의 큰일, 대손 두 자리, 1년 넘게 남은 빚, 큰 지분, 지급여력비율. 온 회사에서 세고 0이 아니면 떨어진다
python3 -B tools/audit/i.py <dump.gz> [--old]   --old 는 세기만 한다. 걸린 것은 OUT/i.json"""
import collections, glob, gzip, json, os, re, sys
N = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); S = lambda f: json.load(open(f'{N}/src/{f}', encoding='utf8')); OUT = os.environ.get('OUT', '/tmp/ai30/w9e')
T = [json.loads(l) for l in gzip.open(sys.argv[1], 'rt')]; W = S('was.json')['c']; L = S('evlate.json'); D = S('longdebt.json'); K = S('stake.json'); OVER = S('live.json')['over']; HIT = collections.defaultdict(list)
def won(v): a = int(v + .5); return (f'{a // 10000}조' + (f' {a % 10000:,}억' if a % 10000 else '')) if a >= 10000 else f'{a:,}억' if v >= 10 else f'{v:.1f}억'
def evx(t):
    p = f'{N}/public/evx/{t}.js'
    if not os.path.exists(p): return []
    s = open(p, encoding='utf8').read(); return json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]['i']
P = open(N + '/public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(P[P.index('{'):])[0]; i3 = P['Q'].index('2026Q3'); cell = lambda t, k: (lambda v: (v[7][i3 - v[6]] or [None] * 99)[P['cols'].index(k)] if v[7] and 0 <= i3 - v[6] < len(v[7]) and v[7][i3 - v[6]] else None)(P['co'][t])
FIN = re.compile('은행|증권|보험|카드'); KIC = set(re.findall(r"'(\d{6})': \[", open(N + '/src/prokics.js', encoding='utf8').read()))
K90 = {t: v[4] for t, s in re.findall(r"'(\d{6})': (\[[^\]]*\])", open(N + '/src/prokics.js', encoding='utf8').read()) if len(v := json.loads(s.replace("'", '"'))) > 4 and v[4]}
for o in T:
    t = o['t']; X = evx(t); big = o['o2'][o['o2'].find('올해 큰일'):] if '올해 큰일' in o['o2'] else ''; eq = cell(t, 'eq') or 0
    TX = {'개요': ' / '.join(' '.join(map(str, z)) for z in o['ye']), '공시': ' / '.join(z[2] for z in o['b3']), '질문': ' / '.join(z[1] for z in o['q'] if not z[0].startswith(('am:', 's'))), '대본': ' '.join(s for z in o['s'] for s in z[1])}
    # I1 금액이 10% 넘게 바뀐 올해 공시를 지금 금액으로만 말함. 같은 줄(개요, 공시)이나 글 어디에도 처음 금액이 없을 때
    for i in X:
        w = W.get(i['no'])
        if not w or not w[0] or w[6] or i.get('off') or abs(w[1] / w[0] - 1) < .1 or i['ty'] == 'guar' or i['no'] in OVER: continue
        a0, a1 = won(w[0]), won(w[1])
        for z in o['ye']:
            if z[0] == i['no'] and '올해' not in z[3] and a0.replace(' ', '') not in (z[4] + z[5]).replace(' ', '') and '바뀜' not in z[4]: HIT['I1 개요: 처음 금액 없이 지금 금액만'].append([t, i['no'], a0, a1, z[4]])
        for z in o['b3']:
            if z[0] == i['no'] and a1 in z[2] and a0 not in z[2] and f'에서 {a1}' not in z[2]: HIT['I1 공시: 처음 금액 없이 지금 금액만'].append([t, i['no'], a0, a1, z[2][:120]])
        for z in o['q']:
            if i['no'] in json.dumps(z, ensure_ascii=False) and re.search(rf'(?<![\d,조]){re.escape(a1)} ?원?', z[1]) and a0 not in z[1] and f'에서 {a1}' not in z[1] and not re.search(rf'{re.escape(a1)} 원에 샀습니다', z[1]): HIT['I1 질문: 처음 금액 없이 지금 금액만'].append([t, i['no'], a0, a1, z[1][:160]])
    # I2 10월 뒤의 불성실공시 지정이나 예고
    La = [i for i in X if i['ty'] == 'mkt' and re.match(r'불성실공시법인 ?지정(?! ?안 ?함)', i['t']) and i['d'] >= '20261001' and not i.get('off') and not i.get('sub') and not (i.get('nx') and '예고' in i['t'])]
    if La:
        for k in TX:
            if k != '공시' and '불성실' not in TX[k]: HIT[f'I2 {k}: 불성실공시 지정이나 예고가 없음'].append([t, La[0]['no'], La[0]['t']])
        if La[0]['no'] in L['no'] and L['no'][La[0]['no']][3] > S('live.json')['asof'] and not any('불성실' in z[2] for z in o['dy']) and len([z for z in o['dy'] if z[1] < f"{L['no'][La[0]['no']][3][2:4]}.{L['no'][La[0]['no']][3][4:6]}.{L['no'][La[0]['no']][3][6:]}"]) < 2: HIT['I2 다가오는 날에 정하는 날이 없음'].append([t, La[0]['no']])
    # I2b 자기자본의 10%를 넘는 유상증자나 사채를 거둬들임
    for i in X:
        l = max([i['d']] + [f[0] for f in i.get('fix') or []])
        if i.get('off') == '철회' and i['ty'] in ('paid', 'cb') and l >= '20260701' and i.get('amt') and not i.get('sub') and eq > 0 and i['amt'] / 1e8 / eq >= .1 and not re.search('거둬들|철회', o['o2']) and not re.search(r'이만큼 큰 일이 \d+건 더', o['o2']): HIT['I2b 개요: 거둬들인 큰 자금 계획이 없음'].append([t, i['no'], round(i['amt'] / 1e8)])
    # I4 다섯 건에서 끊겼는데 더 있다는 말이 없음 / 큰 것이 작은 것에 밀림
    if o['b3t'] and o['b3t'][0] > 5 and '--old' in sys.argv: HIT['I4 공시: 다섯 건에서 끊김'].append([t, o['b3t'][0]])
    # I5 아래쪽 대손만 말함
    n = o['ni'] or {}
    if n.get('k') == 'item' and re.search('대손|기대신용', n.get('raw', '')) and not re.search('둘을 더하면', o['o2']):
        p = f'{N}/public/jb/{t}.js'; s = open(p, encoding='utf8').read() if os.path.exists(p) else ''; m = re.search(r'"opw":\{.*?"i":(\[\[.*?\]\])', s); A = [z for z in json.loads(m[1]) if re.search('대손|기대신용|손실충당', z[0])] if m else []
        if A and abs(A[0][1] - A[0][2]) >= max(1, abs(n['d']) * .1): HIT['I5 영업이익 아래의 대손만 말함'].append([t, n['raw'], A[0][:3]])
    # I6 다른 보고서의 값
    # I7 1년 넘게 남은 빚
    if t in D and D[t][0] >= .1 * eq > 0 and '빚과 현금' in o['o2'] and '1년 넘게 남은 빚' not in o['o2']: HIT['I7 개요: 자기자본 10%를 넘는 1년 넘게 남은 빚이 없음'].append([t, D[t][0], bool(re.search('장기|비유동', o['o2'].split('3분기, 1년')[0].split('빚과 현금')[-1]))])
    # I8 지분
    if t in K and '지분' not in o['o2'].split('3분기, 1년')[0].split('빚')[-1]: HIT['I8 개요: 자기자본 20%를 넘는 지분이 없음'].append([t, K[t]['L'][0][0]])
    # I9 지급여력비율
    if t in K90:
        for k, s in (('개요', o['o2']), ('질문', TX['질문'])):
            if '적용 전' not in s and '경과조치를 빼고' not in s: HIT[f'I9 {k}: 경과조치 적용 전 값이 없음'].append([t])
    # I10 비용이 줄었는데 '어디에 더 썼고'
    r1, r0, p1, p0 = cell(t, 'rev'), None, cell(t, 'op'), None
    for z in o['q']:
        if z[0] == 'opz' and '어디에 더 썼고' in z[1] and '늘었습니다. 어디에 더 썼고' not in z[1]: HIT['I10 질문: 비용이 어느 쪽인지 안 보고 어디에 더 썼냐고 물음'].append([t])
for k in sorted(HIT): print(f'{k}: {len(HIT[k])}건 {len({z[0] for z in HIT[k]})}곳', HIT[k][:2])
json.dump(HIT, open(OUT + '/i.json', 'w'), ensure_ascii=False); bad = sum(map(len, HIT.values())); print('감사 I', bad); sys.exit(bool(bad) and '--old' not in sys.argv)
