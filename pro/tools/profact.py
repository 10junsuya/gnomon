#!/usr/bin/env python3
"""사업보고서에서 읽은 생산, 매입, 고객을 Pro 화면이 쓰는 모양으로 묶어요. 회사마다 public/fact/<코드>.js 하나.
쓰기: python3 profact.py <보고서 폴더>   (make, buy, cust, deal.json.gz 는 이 폴더에 있어요)"""
from pronames import keys
import collections, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from procust import norm
from promake import when
key = lambda z: re.sub(r'\W|공장|사업장|사업소|사업부문?|부문', '', re.sub(r'\((?:\*+\d*|주 ?\d*\)?|대수|수량|금액|단위[^)]*|천?톤|천?개|백만개|억개|천?대|EA|㎡|천㎡)\)', '', ''.join(z['t']))).lower()
FOOT = re.compile(r'\s?\((?:\*+\d*|주 ?\d*|대수)\)|\*+$')
G = lambda n: json.load(gzip.open(os.path.join(H, n + '.json.gz'), 'rt', encoding='utf-8'))
OUT = os.path.join(H, '..', 'public', 'fact')
def years(z, y):
    """칸 이름이 해마다 하나씩 줄어드는지 보고 해로 바꿔요. 아니면 첫 칸만"""
    W = [when(re.sub(r'\d{1,2}\.\d.*|~.*', '', h)) or when(h) for h in z['y']]; v = z['v']
    if len(v) == 1: return {y: v[0]}
    out = {y: v[0]}
    for i in range(1, len(v)):
        if i >= len(W) or not W[i] or not W[0] or W[0] - W[i] != i: break
        out[y - i] = v[i]
    return out
UN = re.compile(r'(?:수량|금액)?[ :]*((?:천|백만|억|조|만|십억)? ?(?:개|대|원|톤|시트|미터|㎡|㎥|매|본|장|벌|켤레|병|캔|식|셋트|SET|EA|PCS|KG|kg|TON|ton|Ton|MT|M/T|M|m2?|㎞|KM|km|MWh|GWh|Wh|시간|HR|배치|정|L|ℓ|㎘|KL|kl))')
def make(P, y):
    """이름이 같은 능력, 실적, 가동률을 한 줄로"""
    has = {(key(z), z['m']) for z in P if z['s'] != '금액'}; R = collections.OrderedDict(); T = collections.OrderedDict()
    for z in P:
        if z['t'] and UN.fullmatch(z['t'][-1].strip()) and len(z['t']) > 1: z['u'] = z['t'][-1].strip() if z['m'] != 'rate' else z['u']; z['t'] = z['t'][:-1]   # 이름 끝에 붙은 단위 칸
        m = next((q for q in (re.search(r'\(([^()]{1,12})\)\s*$', a) for a in z['t']) if q and UN.fullmatch(q[1].strip())), None)
        if m and z['m'] != 'rate': z['u'] = m[1].strip()
        if z['s'] == '금액' and (key(z), z['m']) in has: continue
        t = ' > '.join(FOOT.sub('', a).strip() for a in z['t']) or '모두'
        if z['m'] in ('hp', 'ha'):
            r = T.setdefault(key(z), {'t': t, 'u': '', 'q': []}); r[z['m']] = z['v'][0]; r['u'] = z['u'] if z['u'] not in ('%',) else ''
            if z['q'] not in r['q']: r['q'].append(z['q'])
            continue
        r = R.setdefault(key(z), {'t': t, 'u': '', 'cap': {}, 'out': {}, 'rate': {}, 'ok': 0, 'q': [], 's': int(z['sum'])})
        if len(t) > len(r['t']) and key(z): r['t'] = t
        for a, b in years(z, y).items():
            if b is not None: r[z['m']].setdefault(str(a), b)
        if z['m'] != 'rate' and z['u'] and not r['u']: r['u'] = z['u']
        r['ok'] = max(r['ok'], z['ok'])
        if z['q'] not in r['q']: r['q'].append(z['q'])
    for k, h in T.items():   # 시간으로 잰 가동률
        if h.get('hp') and h.get('ha'):
            r = R.get(k); rt = r and r['rate'].get(str(y))
            if r and rt and abs(h['ha'] / h['hp'] * 100 - rt) < 1: r['h'] = [h['ha'], h['hp']]; r['q'] += [q for q in h['q'] if q not in r['q']]
    L = [r for r in R.values() if r['cap'] or r['out'] or r['rate']]
    return [r for r in L if not r['s'] or len(L) > 2]
W1 = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1, '조원': 1e4}
def buy(B):
    out = []
    for z in B:
        if re.search(r'단 ?가|사용 ?량|환율|수량$|원/', z['i']): continue
        won = W1.get(z['un'].replace(' ', '')); a = z['a']
        r = {'g': z['g'] if z['g'] != z['i'] else '', 'k': z['k'] if z['k'] != z['i'] else '', 'i': z['i'] + (f" ({z['o']})" if z.get('o') and z['o'] not in z['i'] else ''), 'use': z['u'], 'p': z['p'], 'ok': z['ok'], 'q': z['q'], 's': [[n, c] for n, c in zip(z['s'], z['c'])]}
        if a is not None:
            if won: r['a'] = round(a * won, 4)
            elif z['un'] == '?': r['x'] = 1   # 단위를 믿을 수 없음
            else: r['a0'], r['u'] = a, z['un']
        if r.get('a') == 0 and not r['p'] and not r['s']: continue
        out.append(r)
    return out
SHORT = [('에이치디씨', 'HDC'), ('에이치디', 'HD'), ('에이치엘', 'HL'), ('디엘', 'DL'), ('엘에스', 'LS'), ('에스케이', 'SK'), ('케이씨', 'KC'), ('엘지', 'LG'), ('씨제이', 'CJ'), ('지에스', 'GS')]
def sub(n, me=''):
    """자회사가 맺은 계약이면 그 자회사 이름. 법인 표시를 떼고 한글로 적은 영문은 흔히 쓰는 꼴로"""
    n = re.sub(r'\s+', ' ', re.sub(r'\(주\)|㈜|주식회사|\(유\)|유한회사', ' ', n or '')).strip(' ,')
    for a, b in SHORT:
        if n.startswith(a): n = b + n[len(a):]; break
    return '' if n in ('', '-') or n.replace(' ', '') == me.replace(' ', '') else n[:40]
def join(E):
    """이름만 다르게 적힌 같은 상대를 하나로"""
    out, at = [], {}
    for e in E:
        K = keys(e['n']); hit = next((at[k] for k in K if k in at), None)
        if hit is None: hit = {**e, 'r': list(e['r']), 'd': list(e['d']), 'b': list(e['b'])}; out.append(hit)
        else:
            for f in 'rdb': hit[f] += [z for z in e[f] if z not in hit[f]]
            hit['c'] = hit['c'] or e['c']
            if len(e['n']) < len(hit['n']): hit['n'] = e['n']
        for k in K: at.setdefault(k, hit)
    return out
def deals(L, me=''):
    """아직 끝나지 않은 계약과 투자, 그리고 9월 30일 뒤에 나온 것"""
    out = []
    for d in L:
        live = d['kind'] in ('order', 'invest') and not d.get('cut') and (d.get('end') or '') > NOW
        if not live and not (d['date'] > '20260930' and d.get('amt')): continue
        out.append({'k': {'order': 'con', 'invest': 'inv', 'end': 'end'}[d['kind']], 'n': (d.get('name') or '')[:70], 'w': d.get('who') or '', 'a': d.get('amt'), 'd': d['date'], 's': d.get('start') or d.get('sign') or d['date'], 'e': d.get('end') or '', 'no': d['no'], 'p': d.get('pct'), 'live': int(live), 'fix': int(bool(d.get('fix'))), 'sub': sub(d.get('sub'), me)})
    return sorted(out, key=lambda d: -(d['a'] or 0))[:60]
NOW = '20261224'
def comp(L):
    out = []
    for z in L:
        if z['k'] == 'say': out.append({'k': 'say', 'n': z['n'][:10], 'q': z['z']})
        elif z['k'] == 'me': out.append({'k': 'me', 'v': z['v'], 'q': z['z'], 'who': z['who']})
        else: out.append({'k': z['k'], 't': z['t'], 'y': z['y'][:3], 'r': [[t[0], t[1], t[2], t[3][:3], t[4]] for t in z['r'][:16]], 'who': z['who'], 'src': z['src'][:160], 'ok': z['ok'], 'u': z.get('u', '')})
    return out
def main(src):
    M, B, C, V, L = G('make'), G('buy'), G('cust')['cust'], G('comp'), G('deal'); os.makedirs(OUT, exist_ok=True); n = collections.Counter(); size = 0
    for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
    for f in sorted(os.listdir(src)):
        c = f[:6]
        if all(c not in q for q in (M, B, C, V, L)): continue
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); me = x['name']; SB = {d['no']: sub(d.get('sub'), me) for d in L.get(c, []) if d.get('sub')}; ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); r = x['reports'][y]; o = {'y': int(y[:4]), 'r': r['r'], 'd': r['d']}
        if c in M: o['make'] = make(M[c]['p'], int(y[:4]))
        if c in B: o['buy'] = buy(B[c]['b'])
        if c in C:
            o['cust'] = [[e['n'], e['c'], [[a[0], a[1], a[3]] for a in e['r']][:3], [[d[0], d[1], d[2], d[3], d[4]] + ([SB[d[4]]] if SB.get(d[4]) else []) for d in sorted(e['d'], key=lambda d: d[2], reverse=True)][:60], [[b[0], b[2]] for b in e['b']][:3]] for e in join(C[c].values())]
        if c in V: o['comp'] = comp(V[c]['c'])
        if c in L: o['deal'] = deals(L[c], me)
        for k in ('make', 'buy', 'cust', 'comp', 'deal'): n[k] += bool(o.get(k))
        s = f'(window.PROFACT=window.PROFACT||{{}})["{c}"]=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')); size += len(s.encode()); open(os.path.join(OUT, c + '.js'), 'w', encoding='utf-8').write(s); n['회사'] += 1
    print(dict(n), f'{size / 1e6:.1f}MB')
if __name__ == '__main__': main(sys.argv[1])
