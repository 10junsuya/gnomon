#!/usr/bin/env python3
"""감사기 L: 공급망, 제품, 재무, 비교, 회사 찾기의 뿌리(아홉째 채점)가 다시 생겼나. 고치는 도구를 '--dry' 로 한 번 더 돌려 새로 고칠 것이 0인지 보고, 화면끼리 맞는지 센다. 0이 아니면 떨어짐
python3 -B tools/audit/l.py [보고서 폴더]"""
import collections, glob, json, os, re, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.realpath(H + '/../..'); FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/all'; dec = json.JSONDecoder().raw_decode; HIT = collections.OrderedDict()
def js(p, w=']='): s = open(p, encoding='utf8').read(); i = s.find(w); return dec(s[s.index('{', i if i >= 0 else 0):])[0]
def dry(t, *a): return subprocess.run([sys.executable, '-B', f'{N}/tools/{t}', *a, '--dry'], capture_output=True, text=True).stdout.strip().split('\n')
F = {os.path.basename(f)[:-3]: js(f) for f in glob.glob(N + '/public/fact/*.js')}; P = js(N + '/public/prokr.js', '='); co = P['co']
only = re.compile(r'다른 ?(?:단일 ?)?(?:외부 ?)?(?:고객|거래처)|(?:를|을) ?제외하고|이외에'); num = r'\d{1,3}(?:,\d{3})+ ?(?:백만|천)?원'
HIT['L1 앞에 큰 고객을 적고 다른 고객은 없다는 말을 없다고 함'] = [t for t, f in F.items() if (f.get('top') or {}).get('none') and only.search(f['top']['none']) and not re.search('특수 ?관계', f['top']['none']) and re.search(num, f['top']['none'])]
o = dry('custwas.py', FL); old = {t: f['top'].get('gone') for t, f in F.items() if f.get('top')}; HIT['L2 1년 전 큰 고객이 올해 칸에 없는데 말 안 함'] = [l.split(' ')[1] for l in o if l.startswith('② ') and not old.get(l.split(' ')[1])]
o = dry('supcol.py', FL); HIT['L3 매입처 칸에 이름이 있는데 이름 없다고 함'] = [l.split(' ')[1] for l in o if l.startswith('이름')]
o = dry('custname.py'); HIT['L4 같은 고객이 두 줄이거나 자기 이름'] = [l.split(' ')[1] for l in o if re.match('자기|합침', l)]
o = dry('ratefix.py', FL); st = {l.split(' ')[4] for l in o if l.startswith('지난해 표라 뺌')} | {l.split(' ')[3] for l in o if l.startswith('지난해 표라 뺌')}; HIT['L5 적힌 가동률이 있는데 비었거나 셈한 값을 씀'] = [m[0] for l in o if re.match('[①②③⑤]', l) and (m := re.search(r'\b\d{5}[0-9A-Z]\b', l)) and m[0] not in st]
bad = []
for p in glob.glob(N + '/public/ask/*.js'):
    t = os.path.basename(p)[:-3]; a = js(p); V = [m['q3'][0] for m in F.get(t, {}).get('make') or [] if m.get('q3')]
    for q in a['q']:
        if q['id'] != 'v:rate': continue
        w = [float(re.search(r'[\d.]+', x[1])[0]) for x in q['ev'] if '가동률' in x[0] and re.search(r'\d', str(x[1]))]
        if F.get(t, {}).get('n9o') or any(not any(abs(v - x) < .6 for x in V) for v in w): bad.append(t)
HIT['L6 질문과 제품 탭의 가동률이 다름'] = bad
core = lambda k: re.sub(r'^(?:1년이내(?:만기도래|상환)?|비유동성|유동성|비유동|유동)+|\((?:1년|비?유동).*?\)|\s', '', re.sub(r'\s', '', k)); L7 = []
for p in glob.glob(N + '/public/bm/*.js'):
    M = js(p)['m']; z = [m for m in M if m['z'] == 'bs' and abs(m['b']) < .05 and re.search('사채|차입', m['k']) and not m.get('tw')]
    if any(any(core(n['k']) == core(m['k']) and n is not m and n['b'] > .05 for n in M if n['z'] == 'bs') for m in z): L7.append(os.path.basename(p)[:-3])
HIT['L7 유동으로 옮긴 사채를 없어졌다고 함'] = L7
C = P['cols']; q = P['Q'].index('2026Q3'); SO = json.load(open(N + '/src/sgaout.json')); L8 = []
for t, v in co.items():
    r = v[7][q - v[6]] if 0 <= q - v[6] < len(v[7]) else None; g = lambda k: r[C.index(k)] if r else None
    if r and None not in (g('rev'), g('cogs'), g('op'), g('sga')) and g('rev') > 0 and t not in SO and '금융' not in v[2] and t != '012700' and v[4] == '12' and g('rev') - g('cogs') - g('op') - g('sga') > .05 * g('rev') + 1: L8.append([t, v[0], round(g('rev') - g('cogs') - g('op') - g('sga'), 1)])
HIT['L8 판관비의 일부가 빠졌는데 말 안 함'] = L8
fd = js(N + '/public/find.js', '='); L9 = []; nk = lambda s: re.sub(r'\(주\)|㈜|주식회사|\s', '', s)
for k, a in fd['cu'].items():
    for c, w in zip(a, fd['ck'][k]):
        if w != 'd': continue
        f = F.get(c, {}); live = {d['no'] for d in f.get('deal') or [] if d['k'] == 'con' and d.get('live')}; name = co[k][0] if k in co else k
        if not live and not any(d[3] >= '20261201' for e in f.get('cust') or [] for d in e[3] if d[3]): L9.append([c, name])
HIT['L9 끝난 계약뿐인데 납품한다고 함'] = L9
bad = 0
for k, v in HIT.items(): bad += len(v); print(f'{k}: {len(v)}', v[:6] if v else '')
sys.exit(1 if bad else 0)
