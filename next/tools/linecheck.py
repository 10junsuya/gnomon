#!/usr/bin/env python3
"""그 줄이 그 말을 하나: 화면에 나가는 숫자마다 원문 줄로 돌아가 줄 이름, 단위, 기간, 상대, 견주는 바탕이 같은지 봐요. AI 없음.
'숫자가 원문에 있나'만 보면 다른 표, 다른 계약, 다른 뜻의 맞는 숫자가 통과해요. 읽는 프로그램과 따로, 표의 제목과 머리 칸에서 다시 재요.
쓰기: python3 linecheck.py <보고서 폴더> <fact 폴더> <ask 폴더> <분기보고서 폴더> [공시 원문 폴더]   종류마다 3%를 넘으면 1로 끝나요
      python3 linecheck.py ... --read 100 [씨앗]   사람이 읽을 줄을 원문 둘레와 함께 뽑아요"""
import collections, gzip, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk, protbl
from prochk import PRICE
sq = lambda s: re.sub(r'[\s·ㆍ.,\-_/()\[\]*†※"\'〃″]|주\d?\)', '', s or '').lower()
num = lambda c: (lambda m: float(m[1].replace(',', '')) if m else None)(re.match(r'^\(?\s*(?:약 ?)?([\d,]*\d(?:\.\d+)?)', c.strip()))
W1 = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1, '조원': 1e4}; YR = re.compile(r'(20\d\d)|제? ?(\d+) ?\(?당?\)? ?기')
cells = lambda l: [c.strip() for c in l.split('|')]
class Doc:
    """장 하나의 글. 줄을 찾고 그 줄이 든 표의 제목, 단위, 머리를 줘요"""
    def __init__(s, text, join=True): s.L = prochk.join(text) if join else text.split('\n'); s.at = collections.defaultdict(list); [s.at[l.strip()[:200]].append(i) for i, l in enumerate(s.L)]
    def find(s, q): return s.at.get(q.strip()[:200], []) or [i for i, l in enumerate(s.L) if q.strip()[:60] and l.strip().startswith(q.strip()[:60])]
    def ctx(s, i):
        a = i
        while a > 0 and '|' in s.L[a - 1]: a -= 1
        b = i
        while b + 1 < len(s.L) and '|' in s.L[b + 1]: b += 1
        k = a
        while k < i and re.search(r'기준일|단 ?위', s.L[k]) and not re.search(r'매입액|품 ?목', s.L[k]): k += 1
        h = k
        while h < i and not re.search(r'\d{1,3},\d{3}|\|\s*\d+(?:\.\d+)?\s*%?\s*(?:\||$)', s.L[h]): h += 1
        t = []; j = a - 1
        while j >= 0 and '|' not in s.L[j] and len(t) < 5:
            if s.L[j].strip(): t.insert(0, s.L[j].strip()[-160:])
            j -= 1
        un = next((m[1] for l in s.L[k - 1 if k > a else a:a - 1 if a else None:-1] + [s.L[x] for x in range(a, min(k + 1, len(s.L)))][::-1] + t[::-1] for m in [re.search(r'단 ?위\s*[:;]?\s*([^)|\]]*)', l)] if m), '')
        return dict(a=k, b=b, head=[cells(l) for l in s.L[k:h]], title=t, unit=un)
    def col(s, c, i, right):
        """줄 끝에서 센 칸이 어느 머리 칸 아래인가"""
        W = max((len(cells(l)) for l in s.L[c['a']:c['b'] + 1]), default=0); out = []
        for h in c['head']:
            if len(h) == W == len(cells(s.L[i])) and -right <= len(h): out.append(h[right])
            elif len(h) < W and h: out.append('…' + ' '.join(h))
        return ' '.join(out)
def above(D, c, i, words):
    T = sq(' '.join(D.L[c['a']:i + 1]) + ' '.join(c['title'])); return [w for w in words if sq(w) and sq(w) not in T]
def newest(h, c):
    """머리에 해가 여럿이면 가장 새 해의 칸인가"""
    ys = [int(m[1] or m[2]) for q in c['head'] for x in q for m in [YR.search(x)] if m]; m = YR.search(h)
    if '…' in h or not m or not ys: return True
    v = int(m[1] or m[2]); return v >= max(y for y in ys if (y > 1900) == (v > 1900))
def buy(D, r, y):
    I = D.find(r['q'])
    if not I: return '원문 줄 없음'
    bad = []
    for i in I[:6]:
        c = D.ctx(i); R = cells(D.L[i]); un = re.sub(r'\s', '', c['unit']); H = ' '.join(x for h in c['head'] for x in h); w = None
        if r.get('a') is not None:
            hit = [k for k, x in enumerate(R) if num(x) is not None and any(abs(num(x) * f - r['a']) <= max(.011, r['a'] * 1e-3) for u, f in W1.items() if (u in un + H + D.L[i] or un in ('', '원,%')) and (u != '원' or not re.search(r'[천만억조]원', un)))]
            if not hit: w = '금액과 단위가 안 맞음'
            else:
                hd = D.col(c, i, hit[0] - len(R)); pr = [m.end() for t in c['title'] for m in PRICE.finditer(t)]; last = c['title'][-1:] + c['title'][-2:-1]
                if '…' not in hd and re.search(r'단 ?가|가격', hd) and '금액' not in hd or not re.search(r'매입|구입|비 ?[중율]', H) and any(PRICE.search(t[-60:]) and not re.search(r'매입 ?(?:현황|실적|내역|액|처)|구[입매]', t[-60:]) for t in last): w = '한 개 값을 산 금액으로'
                elif not newest(hd, c): w = '지난해 칸'
        if not w:
            miss = above(D, c, i, [re.sub(r'^[\s(]+|[\s)]+$', '', p) for p in re.split(r' > |, |\s\(', r['i'])] + (re.split(r', ', r['g']) if r['g'] else []))
            if miss: w = f'이름이 표에 없음 {miss[:2]}'
            elif r.get('p') is not None and not any(num(x) is not None and abs(num(x) - r['p']) < .006 or re.search(r'(?<![\d.,])' + re.escape(f"{r['p']:g}").replace(r'\.', '[.,]') + r'0*(?!\d)', x) for x in R): w = '비중이 줄에 없음'
        if not w: return ''
        bad.append(w)
    return bad[0]
def heading(D, i, w):
    """그 줄이 든 표의 제목이 능력인지 실적인지. 줄이나 머리에 스스로 적었거나 그 값이 없는 줄이면 '' """
    if not w or not any(num(c) is not None and abs(num(c) - w) <= max(.006, w * 1e-6) for c in cells(D.L[i])): return ''
    j = i
    while j >= 0 and '|' in D.L[j]: j -= 1
    if re.search('능력|실적|생산 ?수?량|CAPA|가능|실제|가동', ' '.join(D.L[j + 1:j + 4] + [D.L[i]]), re.I): return ''
    while j >= 0:
        S = []
        while j >= 0 and '|' not in D.L[j]: S.append(re.sub(r'(?:산출|작성) ?(?:근거|기준|방법).*?(?=\(\d|[가-하]\.|$)', '', D.L[j])); j -= 1
        K = {'cap' if re.match('능력|CAPA', x, re.I) else 'out' for x in re.findall('능력|CAPA|실적|생산량', ' '.join(S), re.I)}
        if K: return K.pop() if len(K) == 1 else ''
        while j >= 0 and '|' in D.L[j]: j -= 1
    return ''
def make(D, r, y):
    if any(re.search(r'(?:설비|장비|기계) ?(?:대 ?)?수$|(?:가동|작업|조업) ?(?:시간|일수?)$|작업 ?기간', re.sub(r'\s', '', p)) for p in r['t'].split(' > ')): return '설비 대수나 시간을 만드는 양으로'
    a = list(r['cap'].values())
    if len(a) == 1 and a[0] and any(num(c) and abs(num(c) / a[0] / 12 - 1) < .001 for c in cells(r['q'][0])): return '한 달치를 한 해 능력으로'
    for m, w in (('cap', r['cap'].get(str(y))), ('out', r['out'].get(str(y)))):
        H = [heading(D, i, w) for q in r['q'] for i in D.find(q)[:4]]
        if w and not (r['cap'].get(str(y)) and r['out'].get(str(y))) and H and all(h and h != m for h in H if h != '') and any(h for h in H): return '생산능력과 생산실적이 바뀜'
    out = []
    V = [('cap', r['cap'].get(str(y))), ('out', r['out'].get(str(y))), ('rate', r['rate'].get(str(y)))]; Q = [(i, D.ctx(i)) for q in r['q'] for i in D.find(q)[:4]]
    if not Q: return '원문 줄 없음'
    for m, v in V:
        if not v: continue
        ok = None; got = False
        for i, c in Q:
            R = cells(D.L[i])
            for k, x in enumerate(R):
                if num(x) is None or abs(num(x) - v) > max(.006, v * 1e-6): continue
                got = True; hd = D.col(c, i, k - len(R)); near = ' '.join(l[-90:] for l in D.L[max(0, c['a'] - 14):c['a']] if '|' not in l) + ' ' + hd + ' ' + ' '.join(q for q in R if num(q) is None) + ' ' + ' '.join(cells(D.L[i - 1])[:3] if i else [])
                word = {'cap': r'능력|가능|CAPA|Capa|규모|목표|최대', 'out': r'실적|생산|수량|금액', 'rate': r'가동|조업|이용'}[m]
                if m == 'rate' and '%' in x or re.search(word, near + ' '.join(x for h in c['head'] for x in h)):
                    if newest(hd, c): ok = True
        if not got: return f'{m} 값이 줄에 없음'
        if not ok: out.append(f'{m} 지난해 칸이거나 다른 뜻')
    i, c = Q[0]; miss = [w for w in re.split(r' > |, ', r['t']) if w != '모두' and all(above(D, cc, ii, [w]) for ii, cc in Q)]
    if miss: out.append(f'이름이 표에 없음 {miss[:2]}')
    u = r['u'] or ''
    if u and not any(sq(u) in sq(c['unit'] + ' '.join(D.L[max(0, c['a'] - 1):c['b'] + 1]) + ' '.join(c['title'])) for _, c in Q): out.append('단위가 표에 없음')
    if u and any(len({x for x in re.split(r'[,/]', re.sub(r'\s', '', c['unit'])) if re.search(r'원$|RMB|USD|위안|엔$', x)}) > 1 for _, c in Q) and re.search(r'RMB|USD|위안|엔$', u) and not re.search('중국|상해|미국|일본|베트남|해외', r['t']): out.append('돈 단위가 둘인데 외화로')
    return out[0] if out else ''
def cust(n, r, raw):
    if r[1] is None: return None
    q = r[2]; p = f'{r[1]:g}'
    m = re.search(r'(?<![\d.])' + re.escape(p) + r'0*(?!\d)', q)
    if not m: return '비중이 줄에 없음'
    parts = [w for w in re.split(r'[\s,()㈜.&]+', n) if len(w) > 1 and not re.fullmatch('주|유|주식회사|Ltd|Inc|Co|등', w)]
    if parts and not any(sq(w) in sq(q) for w in parts):
        k = next((i for i, l in enumerate(raw) if q[:60] in l), None)   # 이름 칸이 위와 합쳐진 줄
        if k is None or not any(sq(w) in sq(' '.join(raw[max(0, k - 12):k + 1])) for w in parts): return '이름이 줄에 없음'
    if prochk.CHG.search(q) and '비중' not in q: return '늘고 준 폭'
    return ''
def share(z, t):
    """해마다 회사 이름이 따로 적힌 순위표면 그 해의 값이 그 회사 이름 옆에 있나"""
    P = []; f = cells(t[4])[0]
    if re.match(r'^\W*(?:출 ?처|자 ?료 ?[:：]|※)', f): return '출처를 적은 줄'
    if re.fullmatch(r'\d{1,3} ?위?', t[2] or ''): return '순위 번호가 이름에 붙음'
    if any(re.search(r'(?:기|년|\)) \d{1,3}(?:\.\d+)? ?%?$', h) for h in z['y']): return '첫 줄의 값이 머리글에 붙음'
    for u in z['r']:
        c = cells(u[4]); S = [k for k, x in enumerate(c) if num(x) is None and re.search('[가-힣A-Za-z]{2}', x)]; P.append([(sq(c[a]), [num(x) for x in c[a + 1:b] if num(x) is not None]) for a, b in zip(S, S[1:] + [len(c)])])
    if not any(len({a for a, b in q if b}) > 1 and len([1 for a, b in q if b]) > 1 for q in P): return ''
    for k, v in enumerate(t[3]):
        if v is None: continue
        if not any(a == sq(t[1]) and any(abs(v - x) < .06 for x in b) for q in P for a, b in [[y for y in q if y[1]][m] for m in (k, -1 - k) if m < len([y for y in q if y[1]])]): return '다른 회사의 점유율'
    return ''
def rate(L, e, name, v):
    """새 분기 가동률: 줄에 능력과 실적이 있으면 나눠 보고, 없으면 그 칸이 가동률 칸이거나 %가 붙었나"""
    if not 0 < e[7] <= len(L): return '원문 줄 없음'
    l = L[e[7] - 1]; R = cells(l); k = next((k for k in range(len(R) - 1, -1, -1) if num(R[k]) is not None and abs(num(R[k]) - v) <= .051), None)
    if k is None: return '가동률이 줄에 없음'
    N = [num(x) for x in R[:k] if num(x)]
    if any(a and abs(b / a * 100 - v) < 1.6 for a, b in zip(N, N[1:])) or '%' in R[k] or re.search(r'가 ?동 ?[률율]', ' '.join(q for q in R if num(q) is None)): pass
    else:
        D = Doc('\n'.join(L), False); c = D.ctx(e[7] - 1); hd = D.col(c, e[7] - 1, k - len(R))
        if not re.search(r'가 ?동 ?[률율]|이용률|조업', hd + ' '.join(c['title'][-2:])): return '가동률 칸이 아님'
    T = sq(' '.join(L[max(0, e[7] - 30):e[7]])); w = [x for x in re.split(r'[\s,]+', name) if len(x) > 1 and x not in ('공장', '등')]
    return '' if not w or sum(sq(x) in T for x in w) >= len(w) * .6 else f'이름이 표에 없음 {name}'
def seg(L, e):
    """부문 숫자: 값이 든 칸의 머리가 그 부문 이름인가"""
    if not 0 < e[7] <= len(L): return '원문 줄 없음'
    R = cells(L[e[7] - 1]); V = [num(x) for x in R]; k = [i for i, v in enumerate(V) if v and any(abs(v * f - abs(e[2])) <= max(.06, abs(e[2]) * 1e-3) for f in W1.values())]
    if not k: return '값이 줄에 없음'
    f0 = next(i for i, v in enumerate(V) if v is not None); far = False
    for j in range(e[7] - 2, max(-1, e[7] - 60), -1):
        H = cells(L[j]); h = [i for i, x in enumerate(H) if sq(x) and (sq(e[1])[:8] == sq(re.sub(r'\(\*?주.*?\)', '', x))[:8] or sq(e[1]) in sq(x) and len(sq(x)) < 30)]
        if not h or sum(num(x) is not None for x in H) > 1: continue
        b0 = next(i for i, x in enumerate(H) if x and x not in ('구분', '부문', '구 분')); far = True
        if any(a - f0 == b - q or (a - f0) // 2 == b - q for a in k for b in h for q in {b0, b0 + 1, 1, 2} if b - q >= 0): return ''
    return '다른 부문의 칸' if far else '부문 이름이 머리에 없음'
def deal(q, docs):
    """계약 금액이 바뀌었다는 말: 앞 금액과 새 금액이 같은 계약의 '정정 전 | 정정 후'에 있나"""
    a = [num(z.replace('조', '')) for z in re.findall(r'\d[\d,.]*', q['ev'][0][2])]; P = lambda s: (lambda m: float((m[1] or '0').replace(',', '')) * 1e4 + float((m[2] or '0').replace(',', '')))(re.match(r'−?(?:([\d,]+)조 ?)?(?:([\d.,]+)억)?', s)); new, old = P(q['ev'][0][1]), P(q['ev'][0][2]); name = re.search(r'맺은 (.+?) (?:계약 )?금액이', q['q'])
    seen = []
    for no, x in docs.items():
        for l in x[2].split('\n'):
            c = l.split(' | ')
            if len(c) < 3 or not re.search('금액', ' '.join(c[:-2]) + c[-2][:14]): continue
            v = [int(m[0].replace(',', '')) / 1e8 if m else None for m in (re.search(r'\d{1,3}(?:,\d{3}){2,}', y) for y in c[-2:])]
            if v[0] and v[1] and v[0] != v[1]: seen.append((v[0], v[1], x[2]))
    near = lambda a, b: abs(a - b) <= max(.6, b * 6e-4); F = [s for s in seen if near(s[0], old)]; n = sq(name[1])[:10] if name else ''
    at = [s for s in F if n in sq(s[2])] or F
    if not at: return "앞 금액이 어느 정정표의 '정정 전'에도 없음"
    v = at[0][1]
    for _ in range(80):
        if near(v, new): return ''
        nx = next((s[1] for s in seen if near(s[0], v) and (not n or n in sq(s[2]))), None)
        if nx is None: break
        v = nx
    return '정정 전에서 정정 후로 이어지지 않음'
def main(src, fact, ask, fil, ev=None, read=0, seed=1):
    J = lambda p: json.loads(open(p, encoding='utf-8').read().split(']=', 1)[1].rstrip().rstrip(';')); n = collections.Counter(); B = collections.defaultdict(list); S = collections.defaultdict(list)
    def put(k, w, c, what, q, near=''):
        if w is None: return
        n[k] += 1; S[k].append((c, what, q, near))
        if w: B[k].append((c, w, what, q[:110]))
    for f in sorted(os.listdir(fact)):
        c = f[:6]; o = J(f'{fact}/{f}'); p = f'{src}/{c}.json.gz'
        if not os.path.exists(p): continue
        x = json.load(gzip.open(p, 'rt', encoding='utf-8')); y = max(k for k, r in x['reports'].items() if r.get('biz')); biz = x['reports'][y]['biz']; sec = '\n'.join(s for t, s in biz.items() if t.startswith('3.')); D, D0 = Doc(sec), Doc(sec, False); raw = '\n'.join(biz.values()).split('\n')
        def near(D, q):
            i = (D.find(q) or [None])[0]
            if i is None: return ''
            d = D.ctx(i); return '\n'.join(['   제목 ' + ' / '.join(d['title'][-2:])[-150:], '   단위 ' + d['unit']] + ['   머리 ' + ' | '.join(h)[:200] for h in d['head'][:2]] + ['   위   ' + l[:160] for l in D.L[max(d['a'] + len(d['head']), i - 3):i]] + ['   줄   ' + D.L[i][:230]])
        for r in o.get('buy') or []: put('매입', buy(D, r, o['y']), c, f"[{r['g']}] {r['i']} | {r.get('a')}억 {r['p']}% | {[z[0] for z in r['s']]}", r['q'], read and near(D, r['q']))
        for r in o.get('make') or []: put('생산', make(D0, r, o['y']), c, f"{r['t']} | 단위 {r['u']} | 능력 {r['cap']} 실적 {r['out']} 가동률 {r['rate']}", r['q'][0], read and '\n'.join(near(D0, q) for q in r['q'][:3]))
        for e in o.get('cust') or []:
            for r in e[2]: put('고객', cust(e[0], r, raw), c, f'{e[0]} | {r[1]}% | 기준 {r[3:]}', r[2])
        for z in o.get('comp') or []:
            for t in z.get('r', []): put('점유율', share(z, t), c, f"{z['t'][:50]} | {t[1]} {t[2]} {t[3]} | {z['y']}", t[4])
    for f in sorted(os.listdir(ask)):
        c = f[:6]; o = J(f'{ask}/{f}'); p = f'{fil}/{c}.txt.gz'
        if not os.path.exists(p): continue
        L = gzip.open(p, 'rt', encoding='utf-8').read().split('\n')
        for e in o['e']:
            if e[0] == 'rate': put('새 분기 가동률', rate(L, e, e[1], e[2]), c, f'{e[1]} 올해 {e[2]} 지난해 {e[3]}', L[e[7] - 1], '\n'.join('   ' + l[:170] for l in L[max(0, e[7] - 7):e[7]]))
            if e[0] in ('seg_rev', 'seg_op'): put('부문', seg(L, e), c, f'{e[0]} {e[1]} {e[2]} 앞 {e[3]} {e[5]}', L[e[7] - 1], '\n'.join('   ' + l[:210] for l in L[max(0, e[7] - 8):e[7]]))
        d = f'{ev}/{c}.json.gz' if ev else ''; A = [q for q in o['q'] if q['id'].startswith('v:amt')]
        if A and d and os.path.exists(d):
            X = json.load(gzip.open(d))
            for q in A: put('계약 금액', deal(q, X), c, q['q'][:150], str(q['src'][0][2]))
    print(f"{'종류':<12} 본 것  걸린 것   비율"); worst = 0
    for k in n: r = len(B[k]) / n[k] * 100; worst = max(worst, r if n[k] >= 20 else 0); print(f'{k:<12} {n[k]:>6} {len(B[k]):>6} {r:6.2f}%', dict(collections.Counter(re.sub(r' \[.*| [가-힣A-Z].{0,60}$', '', b[1]) if '이름이 표' in b[1] else b[1] for b in B[k]).most_common(5)))
    if read:
        random.seed(seed); K = list(S)
        for k in K:
            for c, what, q, nr in random.sample(S[k], min(len(S[k]), max(1, read // len(K)))): print(f'\n## {k} {c}\n   앱: {what}\n   원문: {q[:300]}\n{nr}')
    elif os.environ.get('SHOW'):
        random.seed(seed)
        for k in B: print('\n##', k); [print('  ', *b) for b in random.sample(B[k], min(len(B[k]), int(os.environ['SHOW'])))]
    return worst
if __name__ == '__main__':
    a = sys.argv[1:]; rd, sd = 0, 1
    if '--read' in a: i = a.index('--read'); rd = int(a[i + 1]); sd = int(a[i + 2]) if len(a) > i + 2 else 1; a = a[:i]
    w = main(*a, read=rd, seed=sd); print('통과' if w <= 3 else '막음: 3%를 넘는 종류가 있어요'); sys.exit(w > 3)
