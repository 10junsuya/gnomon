#!/usr/bin/env python3
"""감사기 C: 화면끼리의 어긋남과 이상한 글.  python3 -B tools/audit/c.py <화면 글.gz>"""
from base import *
import b as B
F = Fin(); HIT = collections.defaultdict(list)
def fact(t):
    try: s = open(f'{N}/public/fact/{t}.js', encoding='utf8').read(); return json.JSONDecoder().raw_decode(s[s.index(']=') + 2:])[0]
    except OSError: return {}
FRAG = re.compile(r'(?:이며|하며|이고|하고|이다|입니다|합니다|됩니다|있음|없음|으로|에서|에게|부터|까지|에 ?대한|관련하여|따라|및|등의|또는)$|^[.,)\]·/]|[;:]$|^\(?주\d|(?:익월|당월|익월 ?말 ?현금|현금|어음|말일|정산)(?: ?조건)?$|^(?:내수|수출|국내|해외|합계|소계|기타|비고|구분|단위|주요 ?매입처|매입처)$')
OKF = re.compile(r'(?:카드|페이|크)어음|상품권|기프트|간편현금')
def names(t, f):
    for k, L, j in (('매입처', f.get('buy') or [], None), ('고객', (f.get('top') or {}).get('r') or [], 0), ('올해 제품', (f.get('now') or {}).get('r') or [], 1), ('지난해 제품', (f.get('sold') or {}).get('r') or [], 1)):
        for r in L:
            if j is None:
                yield '원재료', r.get('i') or '', r.get('q') or ''
                for z in r.get('s') or []: yield '매입처', z if isinstance(z, str) else str(z[0]), r.get('q') or ''
            else: yield k, str(r[j] or r[0] or ''), str(r[-1])
S = B.screens(sys.argv[1]); KNOW = json.dumps(json.load(open(N + '/tools/intro.json')), ensure_ascii=False) if 0 else ''
AB = re.compile(r'^[A-Z][A-Z0-9&·,/\-. ]{1,14}$')
for t in F.co:
    f = fact(t); o = S.get(t) or {}
    for k, n, q in names(t, f):
        n = n.strip()
        if n and FRAG.search(n) and not OKF.search(n) and not (k != '매입처' and re.fullmatch(r'기타|수출|내수|국내|해외', n)): HIT[f'C2 이름에 조사나 문장 조각이 듦({k})'].append([t, F.co[t][0], n[:60], q[:90]])
        if n.count('(') != n.count(')'): HIT['C2b 이름의 괄호가 안 맞음'].append([t, F.co[t][0], k, n[:60], q[:90]])
    # C3 뜻 모를 줄임말만 있는 큰 제품(매출의 20% 넘음)이고 화면의 첫 줄에 그대로 나옴
    L0 = (o.get('ov') or '').split('\n')[0]
    for r in (f.get('now') or f.get('sold') or {}).get('r') or []:
        n = str(r[1] or r[0])
        if r[4] and r[4] >= 20 and AB.match(n) and n in L0 and not re.search(rf'{re.escape(n)} ?[(（]|\w\({re.escape(n)}', L0): HIT['C3 뜻 모를 줄임말이 첫 줄에 풀이 없이 나옴'].append([t, F.co[t][0], n, r[4], L0[:120]])
        P_ = [x.strip() for x in re.split(r',(?![^(]*\))', n)]
        if r[4] and r[4] >= 10 and len(P_) >= 2 and len(P_[0]) >= 4 and re.search(rf'{re.escape(P_[0])}(?:\([^)]*\))? [\d.]+%', L0): HIT['C4 여러 가지를 묶은 줄을 그 하나의 이름으로 부름'].append([t, F.co[t][0], r[0], n[:80], r[4], L0[:140]])
    # C5 가동률 안내
    for x in f.get('rc') or []:
        m = next((m for m in f.get('make') or [] if m.get('q3') and abs((m['q3'][0] or 0) - x) < .06 and m['q3'][1] and m['q3'][2]), None)
        if m and abs(m['q3'][2] / m['q3'][1] * 100 - x) > 1.5: HIT['C5 가동률 안내 글이 틀림'].append([t, F.co[t][0], x, round(m['q3'][2] / m['q3'][1] * 100, 1)])
    # C7 같은 공시의 금액과 날이 화면마다 다름
    X = {}
    for i in B.evx(t):
        for z in [i['no'], i.get('no0')] + [y[1] for y in i.get('fix', [])]: z and X.setdefault(z, i)
    AM = re.compile(r'(?:([\d,]+)조 ?)?(?:([\d,.]+)억)? ?원'); amt = lambda s: [(float((m[0] or '0').replace(',', '')) * 1e4 + float((m[1] or '0').replace(',', ''))) for m in AM.findall(s) if m[0] or m[1]]
    for qid, q, ev, no in o.get('q', []):
        no = no if isinstance(no, str) else (no or ['', ''])[1] if len(no or []) > 1 else ''; i = X.get(no)
        if not i or not i.get('amt') or i['ty'] in ('cb', 'div', 'perf', 'law', 'cbback', 'pledge'): continue
        A = amt(q.replace('천억', '000억')); a = i['amt'] / 1e8
        if A and not any(abs(x - a) <= max(1, .01 * a) for x in A): HIT['C7 질문의 금액이 공시의 마지막 금액과 다름'].append([t, F.co[t][0], qid, round(a, 1), i['t'][:30], q[:120]])
    # C8 지주회사를 제 자회사와 견줌
if os.path.exists(N + '/public/propeer.js'):
    PE = js(N + '/public/propeer.js').get('co', {}); VS = json.load(open(N + '/src/vsmore.json'))
for k in sorted(HIT): print(k, len(HIT[k]), '건', len({x[0] for x in HIT[k]}), '곳')
dump('c', HIT)
