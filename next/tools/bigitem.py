#!/usr/bin/env python3
"""이익을 크게 흔든 한 번짜리 일을 원문에 적힌 이름과 금액으로 읽는다 → bigitem.json (prokr.py 가 public/prokr.js 의 big 으로 싣는다)
{종목: [{n 이름, d 1 이익 -1 손실, q 석 달, c 1~9월(9월 결산이면 한 해), q0·c0 1년 전, y 한 해면 1, no, s [원문 줄]}]}. 억 원, 크기만
① 기타손익 주석의 당분기 묶음(3개월 | 누적) ② 현금흐름표의 조정 줄(누적) ③ 과징금: 주석의 '과징금 관련 금액 N천원', 제재 표의 올해 과징금. 과징금은 비용으로 적었다는 말이 주석에 있을 때만 ex=1
1~9월(한 해) 영업이익이나 순이익 크기의 15%가 넘고 10억이 넘는 것만. python3 bigitem.py [분기보고서 글 폴더] [-v]"""
import finetab, collections, gzip, json, os, re, sys
import prioryear as Y
H = os.path.dirname(os.path.abspath(__file__)); IN = next((a for a in sys.argv[1:] if a[0] != '-'), '/tmp/qkr/quarter-kr')
LOSS = re.compile(r'^(?:유형자산|무형자산|영업권|사용권자산|투자부동산|(?:관계|종속|공동)기업(?:등|및공동기업|/공동기업|/종속기업)?(?:투자)?(?:주식|투자)?|매각예정(?:비유동)?자산|비금융자산|기타비유동자산|선급금|유무형자산|유형자산및무형자산|유ㆍ무형자산)손상차손(?:\(환입\))?$|^(?:재해손실|재해로인한손실|소송충당부채전입액?|소송손실|손해배상(?:금|손실|비)?|해고급여|명예퇴직금|희망퇴직금|유형자산처분손실|유형자산폐기손실|(?:관계|종속|공동)기업(?:투자)?(?:주식)?처분손실|위약금|과징금|벌과금)$')
GAIN = re.compile(r'^(?:유형자산|무형자산|투자부동산|매각예정(?:비유동)?자산|(?:관계|종속|공동)기업(?:투자)?(?:주식|투자)?|사업(?:부|부문)?|사용권자산|영업)(?:처분|양도|매각)이익$|^(?:염가매수차익|채무면제이익|채무조정이익|보험금수익|보험차익|손해배상금수익|손상차손환입|유형자산손상차손환입|소송충당부채환입액?)$')
nm = lambda s: re.sub(r'\(주\d*\)|\(\*\d*\)|\s|㈜', '', s).replace('손상차손(손상차손환입)', '손상차손')
def body(t): a = re.split(r'(?m)^=== (.*?) ===$', t); return next(((a[i], a[i + 1]) for i in range(1, len(a), 2) if '2026.09' in a[i]), ('', ''))
def nums(c): return [z for z in (Y.num(x) if x not in ('-', '') else 0.0 for x in c) if z is not None]
def read(b, con, year):
    got = {}; X = list(re.finditer(r'(?m)^## (.*)$', b))
    for i, x in enumerate(X):
        h = x[1]; s = b[x.end():X[i + 1].start() if i + 1 < len(X) else len(b)]
        cf = re.match(rf"{'2' if con else '4'}-\d+\. .*현금흐름표", h); nt = re.search(r'기타.{0,3}(?:영업외)?.{0,2}(?:수익|이익|손익|비용)|영업외|기타손익', h) and not re.search('포괄|영업활동|수수료', h) and (('연결' in h) == con)
        if not (cf or nt): continue
        u = Y.U['원']; L = s.split('\n'); m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); u = Y.U.get(m[1], None) if m else u; side = 'now'; q3 = None
        if u is None: continue
        for l in L:
            if ' | ' not in l:
                if re.match(r'\s*[\W\d가-하]{0,4}\s*(?:전분기|전기)', l): side = 'was'
                continue
            m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); u = Y.U.get(m[1], u) if m else u; c = [z.strip() for z in l.split(' | ')]
            if re.match(r'(?:전분기|전기)\b', c[0].strip()) and not nums(c[1:]): side = 'was'; continue
            if re.match(r'(?:당분기|당기)\b', c[0].strip()) and not nums(c[1:]): side = 'now'
            if '3개월' in l or '누적' in l: q3 = '3개월' in l; continue
            k = next((j for j, z in enumerate(c[:3]) if LOSS.match(nm(z)) or GAIN.match(nm(z))), None)
            if k is None: continue
            n = nm(c[k]); v = nums(c[k + 1:]); d = 1 if GAIN.match(n) and not LOSS.match(n) else -1; o = got.setdefault(n, {'n': n, 'd': d, 's': []})
            if cf:
                if 'c' in o or not v or len(v) < 2: continue
                w = v[0] * d * -1   # 조정은 비용이면 더하고 이익이면 뺀다
                if w <= 0: continue
                o['c'], o['c0'] = round(w * u, 1), round(max(0, v[1] * d * -1) * u, 1); o['s'].append(l.strip()[:200])
            elif side == 'now' and len(v) == 2 and q3 and not year and 'q' not in o: o['q'], o['c'] = round(abs(v[0]) * u, 1) * (1 if v[0] >= 0 else -1), round(abs(v[1]) * u, 1); o['s'].insert(0, l.strip()[:200])
            elif side == 'was' and len(v) == 2 and q3 and not year and 'q0' not in o: o['q0'], o['c0'] = round(abs(v[0]) * u, 1) * (1 if v[0] >= 0 else -1), round(abs(v[1]) * u, 1)
            elif len(v) == 4 and q3 and not year and 'q' not in o: o.update(q=round(v[0] * u, 1), c=round(abs(v[1]) * u, 1), q0=round(v[2] * u, 1), c0=round(abs(v[3]) * u, 1)); o['s'].insert(0, l.strip()[:200])
    return got
def fine(b, name, year):
    """과징금: finetab 의 표 그대로. 면제된 것은 없다. ex: 비용으로 적었다는 주석, k: [몇 번에 나눠, 끝나는 날]"""
    L = b.split('\n'); x = finetab.fine(L, 0, len(L), name)
    if not x: return None
    k = finetab.pay(L, 0, len(L), x[0]); return {'n': '과징금', 'd': -1, 'c': round(x[0], 2), 's': [x[2][:200]], **({'ex': 1} if x[1] == '올해 1~9월' else {}), **({'k': k} if k else {})}
def three(b, o):
    """누적만 읽은 줄의 석 달 몫: 주석 어디든 '3개월 | 누적'이 나란히 적힌 표에서 이름이 같고 누적이 우리 값과 같은 줄 (KSS해운 91만 원)"""
    L = b.split('\n'); sec = ''; u = Y.U['원']; hd = -99
    for i, l in enumerate(L):
        if l.startswith('## '): sec = l
        m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); u = Y.U.get(m[1], u) if m else u
        if '3개월' in l and '누적' in l: hd = i
        if '|' not in l or '현금흐름' in sec or i - hd > 45: continue
        c = [z.strip() for z in l.split('|')]; k = next((j for j, z in enumerate(c[:3]) if nm(z) == o['n']), None)
        if k is None: continue
        v = [0. if z in ('-', '') else Y.num(z) for z in c[k + 1:]]
        if len(v) >= 2 and None not in v[:2] and abs(abs(v[1]) * u - o['c']) <= max(.06, 1e-4 * o['c']):
            return dict(q=round(abs(v[0]) * u, 3) * (1 if v[0] * v[1] >= 0 else -1), **({'q0': round(abs(v[2]) * u, 3)} if len(v) >= 4 and v[2] is not None else {}), l=l.strip()[:200])
    return None
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; C = P['cols']; i3 = P['Q'].index('2026Q3'); out = {}; st = collections.Counter()
    for t, v in P['co'].items():
        f = f'{IN}/{t}.txt.gz'
        if not os.path.exists(f) or re.search('은행|증권|보험|금융|리츠', v[2]): continue
        h, b = body(gzip.open(f, 'rt', errors='replace').read()); year = h.startswith('사업보고서')
        if not b or v[4] not in ('12', '09'): continue
        k = 4 if year else 3; R = [v[7][i3 - n - v[6]] if 0 <= i3 - n - v[6] < len(v[7]) else None for n in range(k)]
        S = lambda c: (lambda z: None if None in z else sum(z))([r and r[C.index(c)] for r in R]); n9 = P['n9'].get(t) or {}; op, ni, rev = ((n9.get(c) or [None])[0] if not year and n9.get(c) else S(c) for c in ('op', 'ni', 'rev'))
        if op is None and ni is None: continue
        g = read(b, v[3] == '연결', year); x = fine(b, v[0], year)
        if x: g['과징금'] = x
        else: g.pop('과징금', 0)
        lim = max(10, .15 * min([abs(z) for z in (op, ni) if z is not None and abs(z) > 1] or [1e9]), .003 * abs(rev or 0)); L = []
        for o in g.values():
            big = max(o.get('c') or 0, abs(o.get('q') or 0))
            if big < lim or big > 3 * max(abs(op or 0), abs(ni or 0), .3 * abs(rev or 0)): continue
            if year: o['y'] = 1
            if not year and 'q' not in o and o['n'] != '과징금' and o.get('c') and (z := three(b, o)): o['s'].insert(0, z.pop('l')); o.update(z)
            o['s'] = list(dict.fromkeys(o['s']))[:3]; L.append(o)
        if L: out[t] = sorted(L, key=lambda o: -max(o.get('c') or 0, abs(o.get('q') or 0)))[:3]; no = re.search(r'rcpNo=(\d{14})', h); [o.update(no=no and no[1]) for o in out[t]]; [st.update([o['n']]) for o in out[t]]
    json.dump(out, open(H + '/bigitem.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('이익을 흔든 일', len(out), '곳', dict(st.most_common(14))); return out, P['co']
if __name__ == '__main__':
    o, CO = main()
    if '-v' in sys.argv:
        import random; random.seed(4)
        for t in ['009580', '008870', '006280'] + random.sample(list(o), 22): print(t, CO[t][0], [{k: v for k, v in z.items() if k != 'no'} for z in o.get(t, [])])
