#!/usr/bin/env python3
"""그 줄이 그 말을 하나: 화면에 나가는 숫자마다 원문 줄로 돌아가 줄 이름, 단위, 기간, 상대, 견주는 바탕이 같은지 봐요. AI 없음.
'숫자가 원문에 있나'만 보면 다른 표, 다른 계약, 다른 뜻의 맞는 숫자가 통과해요. 읽는 프로그램과 따로, 표의 제목과 머리 칸에서 다시 재요.
쓰기: python3 linecheck.py <보고서 폴더> <fact 폴더> <ask 폴더> <분기보고서 폴더> [공시 원문 폴더]   종류마다 3%를 넘으면 1로 끝나요
      python3 linecheck.py ... --read 100 [씨앗]   사람이 읽을 줄을 원문 둘레와 함께 뽑아요"""
import collections, gzip, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk, protbl, protidy
from prochk import PRICE
sq = lambda s: re.sub(r'[\s·ㆍ.,\-_/()\[\]*†※"\'〃″]|주\d?\)', '', s or '').lower()
num = lambda c: (lambda m: float(m[1].replace(',', '')) if m else None)(re.match(r'^\(?\s*(?:약 ?)?([\d,]*\d(?:\.\d+)?)', c.strip()))
W1 = {'원': 1e-8, '천원': 1e-5, '만원': 1e-4, '백만원': 1e-2, '억원': 1, '조원': 1e4}; YR = re.compile(r'(20\d\d)|제? ?(\d+) ?\(?당?\)? ?기')
cells = lambda l: [c.strip() for c in l.split('|')]
def evdoc():
    """공시 원문 폴더. EVDOC 이 없으면 가장 새것. 옛 폴더(12월 24일, 1,100곳)를 기본으로 쓰다가 정정 공시를 못 찾아 '계약 금액'이 9.7% 걸린 적이 있어요 (2026-12-27)"""
    e = os.environ.get('EVDOC') or next((d for d in ('/tmp/evk/src/events-doc-kr', '/tmp/ai30/t/raw/events-doc-kr') if os.path.isdir(d)), '')
    return e
class Doc:
    """장 하나의 글. 줄을 찾고 그 줄이 든 표의 제목, 단위, 머리를 줘요"""
    def __init__(s, text, join=True): text = prochk.foot(text); s.L = prochk.join(text) if join else text.split('\n'); s.at = collections.defaultdict(list); [s.at[l.strip()[:200]].append(i) for i, l in enumerate(s.L)]
    def find(s, q): return s.at.get(q.strip()[:200], []) or [i for i, l in enumerate(s.L) if q.strip()[:60] and l.strip().startswith(q.strip()[:60])] or (lambda k: [i for i, l in enumerate(s.L) if len(k) > 14 and re.sub(r'\s', '', l[:400]).startswith(k)])(re.sub(r'\s', '', q[:80]))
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
        un = next((m[1] for l in s.L[k - 1 if k > a else a:a - 1 if a else None:-1] + [s.L[x] for x in range(a, min(k + 1, len(s.L)))][::-1] + t[::-1] for m in [re.search(r'단 ?위\s*[:;]?\s*((?:[^()|\]]|\([^()|]*\))*)', l)] if m), '')
        return dict(a=k, b=b, head=[cells(l) for l in s.L[k:h]], title=t, unit=un)
    def col(s, c, i, right):
        """줄 끝에서 센 칸이 어느 머리 칸 아래인가"""
        W = max((len(cells(l)) for l in s.L[c['a']:c['b'] + 1]), default=0); out = []
        for h in c['head']:
            if len(h) == W == len(cells(s.L[i])) and -right <= len(h): out.append(h[right])
            elif len(h) < W and h: out.append('…' + ' '.join(h))
        return ' '.join(out)
def above(D, c, i, words, far=0):
    T = sq(' '.join(D.L[c['a']:i + 1]) + ' '.join(c['title']) + ' '.join(l for l in D.L[max(0, c['a'] - far):c['a']] if len(l) < 110 and ('|' not in l or l.count('|') < 2 and '단위' in l)))   # far: 회사나 부문 제목은 표보다 한참 위에 있기도 해요
    return [w for w in words if sq(w) and sq(w) not in T]
def newest(h, c):
    """머리에 해가 여럿이면 가장 새 해의 칸인가"""
    ys = [int(m[1] or m[2]) for q in c['head'] for x in q for m in [YR.search(x)] if m]; m = YR.search(h)
    if '…' in h or not m or not ys: return True
    v = int(m[1] or m[2]); return v >= max(y for y in ys if (y > 1900) == (v > 1900))
def buy(D, r, y):
    I = D.find(r['q'].split(' // ')[0])
    if not I: return '원문 줄 없음'
    bad = []
    for i in I[:6]:
        c = D.ctx(i); R = cells(D.L[i]); more = r['q'].split(' // ')[1:]; glued = [v for y in R for x in protidy.parts(y) for v in [num(x)] if v is not None]
        if r.get('mk') or glued: extra = [glued, [sum(glued)], [sum(v) for v in zip(*[[num(x) or 0 for x in cells(q) if num(x) is not None or x in ('-', '－')] for q in r['q'].split(' // ')])] if r.get('mk') else []]
        else: extra = []
        for q in more: R = R + cells(q) if not r.get('mk') else R
        un = re.sub(r'\s', '', c['unit']); H = ' '.join(x for h in c['head'] for x in h); w = None
        if r.get('a') is not None:
            hit = [k for k, x in enumerate(R) if num(x) is not None and any(abs(num(x) * f - r['a']) <= max(.011, r['a'] * 1e-3) for u, f in W1.items() if (u in un + H + D.L[i] or un in ('', '원,%')) and (u != '원' or not re.search(r'[천만억조]원', un)))]
            if not hit and r.get('fu') and '천원' in un and any(num(x) is not None and abs(num(x) / 1e8 - r['a']) <= .011 for x in R): pass   # 천원이라고 적고 원으로 쓴 표
            elif not hit and any(abs(v * f - r['a']) <= max(.011, r['a'] * 1e-3) for E_ in extra for v in E_ for u, f in W1.items() if u in un + H + D.L[i]): pass   # 한 칸에 붙은 금액이나 가린 매입처를 더한 금액
            elif not hit: w = '금액과 단위가 안 맞음'
            else:
                hd = D.col(c, i, hit[0] - len(R)); pr = [m.end() for t in c['title'] for m in PRICE.finditer(t)]; last = c['title'][-1:] + c['title'][-2:-1]
                if '…' not in hd and re.search(r'단 ?가|가격', hd) and '금액' not in hd or not re.search(r'매입|구입|비 ?[중율]', H) and any(PRICE.search(t[-60:]) and not re.search(r'매입 ?(?:현황|실적|내역|액|처)|구[입매]', t[-60:]) for t in last): w = '한 개 값을 산 금액으로'
                elif not newest(hd, c): w = '지난해 칸'
        if not w:
            miss = above(D, c, i, [re.sub(r'^[\s(]+|[\s)]+$', '', p) for p in re.split(r' > |, |\s\(', re.sub(r'\((?:주|OEM)\)', ' ', r['i']).replace(' (여러 품목을 더한 금액)', '').replace('에서 산 것', ''))] + (re.split(r', ', r['g']) if r['g'] else []))
            if miss: w = f'이름이 표에 없음 {miss[:2]}'
            elif r.get('p') is not None and not extra and not any(num(x) is not None and abs(num(x) - r['p']) < .006 or re.search(r'(?<![\d.,])' + re.escape(f"{r['p']:g}").replace(r'\.', '[.,]') + r'0*(?!\d)', x) for x in R): w = '비중이 줄에 없음'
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
def period(x):
    """머리 칸의 때: (숫자, 숫자로 적었나). '당기'는 0, '전기'는 -1, '전전기'는 -2"""
    x = re.sub(r'\s', '', x); m = re.search(r'(20\d\d)', x) or re.search(r'(\d+)\(?(?:당|전|전전)?\)?기', x)
    if m: return int(m[1]), True
    m = re.search(r'(전전|전|당)(?:기|기말|년도|해)', x); return ({'당': 0, '전': -1, '전전': -2}[m[1]], False) if m else None
def order(D, c, i, k):
    """줄 i 의 k 째 칸이 머리글로 보아 몇 해 전 것인가 (가장 새 때가 0). 못 가리면 None. promake 와 따로, 오른쪽 끝에서부터 세요"""
    n = len(cells(D.L[i])); H = [h for h in c['head'] if sum(period(x) is not None for x in h) > 1]
    if not H: return None
    h = H[0]; P = [q for q, x in enumerate(h) if period(x) is not None]
    if P != list(range(P[0], P[-1] + 1)): return None
    T = [period(h[q]) for q in P]; N = [t for t, w in T if w]; top = max(N) + (any(t == 0 and not w for t, w in T)) if N else 0; Y = [t if w else top + t for t, w in T] if N else [t for t, _ in T]
    if len(set(Y)) != len(Y): return None
    m = 1; g = c['head'].index(h); sub_ = c['head'][g + 1] if g + 1 < len(c['head']) else None; W = max(len(cells(l)) for l in D.L[c['a'] + g:c['b'] + 1])
    if len(h) != W or n != W and n < len(P):
        if not sub_ or len(sub_) % len(P) or W != P[0] + len(sub_) + len(h) - 1 - P[-1]: return None
        m = len(sub_) // len(P)
    tail = len(h) - 1 - P[-1]; tail -= tail > 0 and n == len(h) - 1 and bool(re.search(r'비 ?고', h[-1])); R = cells(D.L[i]); e = len(R) - tail; b = e
    while b > 0 and (num(R[b - 1]) is not None or R[b - 1] in ('-', '', '–')) and not (R[b - 1] == '-' and e - b == m * len(P)): b -= 1
    if m > 1 and e - b == len(P): m = 1   # 수량과 금액이 한 칸으로 합쳐진 가동률 줄
    j = n - 1 - k - tail
    return max(Y) - Y[len(P) - 1 - j // m] if 0 <= j < m * len(P) else None
CORP = re.compile(r'(?:\bCo\.?,? ?Ltd|\bLtd|\bInc|S\.A|C\.V|LLC|GmbH|S\.p\.A|Corp)\.?\)?$|㈜|\(주\)|유한공사$', re.I)
TOT = re.compile(r'^[\[<(]?(?:총|합|총합|소|누)?계[\])>]?$|^(?:합계|총계|소계|총합계|전체합계)(?:\(.*\))?$|^평균$|^평균가동[률율]$')
def total(D, r, y):
    """'모두'라고 적은 줄이 정말 전체의 합인가"""
    if r['t'] != '모두': return ''
    for m in ('cap', 'out', 'rate'):
        v = r[m].get(str(y))
        if not v: continue
        why = []
        for i in [i for q in r['q'] for i in D.find(q)[:4]]:
            R = cells(D.L[i])
            if not any(num(x) is not None and abs(num(x) - v) <= max(.006, v * 1e-6) for x in R): continue
            c = D.ctx(i); A = [re.sub(r'\s', '', x) for x in R if num(x) is None and re.search('[가-힣A-Za-z]', x)]; t = [x for x in A if TOT.search(x)]; B = [cells(l) for l in D.L[max(c['a'], i - 60):c['b'] + 1]]; after = [cells(l) for l in D.L[i + 1:c['b'] + 1]]
            if t: why.append('' if not any(any(TOT.search(re.sub(r'\s', '', x)) for x in z[:3]) and sum(num(x) is not None for x in z) > 1 for z in after) else '일부의 소계를 모두로')
            elif any(re.search(r'\S계$', x) and not TOT.search(x) for x in A[:2]): why.append('한 갈래의 계를 모두로')
            else:   # 합계라는 말이 없는 줄: 같은 갈래(능력, 실적, 가동률)의 줄이 표에 또 있으면 모두가 아님
                w = {'cap': '능력|CAPA|가능수량|규모', 'out': '실적|생산량|생산대수|생산수량|실생산', 'rate': '가동[률율]|조업[률율]|이용[률율]'}[m]; K = [z for z in B if any(re.search(w, re.sub(r'\s', '', x)) for x in z[:4] if num(x) is None) and any(num(x) is not None for x in z)]
                why.append('' if len(K) <= 1 else '여러 줄 가운데 하나를 모두로')
        if why and all(why): return why[0]
    return ''
def incell(D, r):
    """칸 안이나 표 위에 물건마다 따로 적은 단위와 화면의 단위가 같은가"""
    u = re.sub(r'\s', '', r['u'] or '').lower()
    if not u: return ''
    for m in ('cap', 'out'):
        for v in list(r[m].values())[:1]:
            for q in r['q']:
                for x in cells(q):
                    if v and num(x) is not None and abs(num(x) - v) <= max(.006, v * 1e-6):
                        w = re.sub(r'^\(?[\d,.\s]+', '', x); w = re.sub(r'\(.*', '', w).strip().lower().replace(' ', '')
                        if re.fullmatch(r'천?톤|천?대|(?:천|백만|만)?개|(?:백만|억|천)?원|척|kg|ea|kl|㎘|mt', w) and w not in u and u not in w: return f'칸 안의 단위 {w} 와 다름'
            for q in r['q'][:1]:
                for i in D.find(q)[:1]:
                    c = D.ctx(i)
                    if re.search(r'\S+ ?외 ?단위 ?[:;]', c['unit'] + ' '.join(c['title'][-1:])): return '물건마다 단위가 다른 표'
    return ''
def twin(D, r, y):
    """글자 하나만 다른 이웃 물건(HiCardi, HiCardi+)의 값을 가져왔나. 이름이 똑같은 줄이 둘인데 값이 다른가"""
    w = r['t'].split(' > ')[-1]; f = lambda z: re.sub(r'\s', '', z); b = lambda z: re.sub(r'\W', '', z)
    if r['t'] == '모두' or '+' not in ' '.join(D.L) or not b(w): return ''
    for q in r['q']:
        for i in D.find(q)[:2]:
            c = D.ctx(i); near = [x for l in reversed(D.L[c['a']:i + 1]) for x in cells(l)[:3] if num(x) is None and b(x) == b(w) and ('+' in x or '+' in w)]
            if near and f(near[0]) != f(w): return '이름이 비슷한 다른 물건의 값'
    return ''
def make(D, r, y):
    T_ = r['t'].split(' > ')
    if any(CORP.search(p) and CORP.search(q) for p, q in zip(T_, T_[1:])): return '회사 이름 아래 다른 회사'
    if re.search(r'목표시간|가동시간|작업시간|Hr/', r['t'] if 't' in r else ''): return '시간을 수량으로 읽음'
    w = total(D, r, y) or not r.get("fx") and incell(D, r) or twin(D, r, y)
    if w: return w
    if any(re.search(r'(?:설비|장비|기계) ?(?:대 ?)?수$|(?:가동|작업|조업) ?(?:시간|일수?)$|작업 ?기간', re.sub(r'\s', '', p)) for p in r['t'].split(' > ')): return '설비 대수나 시간을 만드는 양으로'
    a = list(r['cap'].values())
    if len(a) == 1 and a[0] and any(num(c) and abs(num(c) / a[0] / 12 - 1) < .001 for c in cells(r['q'][0])): return '한 달치를 한 해 능력으로'
    for m, w in (('cap', r['cap'].get(str(y))), ('out', r['out'].get(str(y)))):
        H = [heading(D, i, w) for q in r['q'] for i in D.find(q)[:4]]
        if w and not (r['cap'].get(str(y)) and r['out'].get(str(y))) and H and all(h and h != m for h in H if h != '') and any(h for h in H): return '생산능력과 생산실적이 바뀜'
    out = []; late = 0
    V = [('cap', r['cap'].get(str(y))), ('out', r['out'].get(str(y))), ('rate', r['rate'].get(str(y)))]; Q = [(i, D.ctx(i)) for q in r['q'] for i in D.find(q)[:4]]
    if not Q: return '원문 줄 없음'
    for m, v in V:
        if not v: continue
        ok = None; got = False; late = 0
        for i, c in Q:
            R = cells(D.L[i])
            for k, x in enumerate(R):
                if num(x) is None or abs(num(x) - v) > max(.006, v * 1e-6): continue
                got = True; hd = D.col(c, i, k - len(R)); near = ' '.join(l[-90:] for l in D.L[max(0, c['a'] - 14):c['a']] if '|' not in l) + ' ' + hd + ' ' + ' '.join(q for q in R if num(q) is None) + ' ' + ' '.join(cells(D.L[i - 1])[:3] if i else [])
                word = {'cap': r'능력|가능|CAPA|Capa|규모|목표|최대', 'out': r'실적|생산|수량|금액', 'rate': r'가동|조업|이용'}[m]
                if m == 'rate' and '%' in x or re.search(word, near + ' '.join(x for h in c['head'] for x in h)):
                    o = order(D, c, i, k)
                    late += bool(o)
                    if o is None and newest(hd, c) or o == 0: ok = True
        if not got: return f'{m} 값이 줄에 없음'
        if not ok: out.append(f'{m} 지난해 칸' if late else f'{m} 제목에 그 말이 없음')
    if r.get('fx'): return out[0] if out else ''   # 이름과 단위를 사람이 원문과 맞춰 고친 줄(생산-고침.json): 값만 봐요
    i, c = Q[0]; miss = [w for w in re.split(r' > |, ', re.sub(r' 외 \d+(?= > |$)', '', r['t'])) if w != '모두' and all(above(D, cc, ii, [w], 80) for ii, cc in Q)]
    if miss: out.append(f'이름이 표에 없음 {miss[:2]}')
    u = r['u'] or ''
    if u and not any(sq(u) in sq(c['unit'] + ' '.join(D.L[max(0, c['a'] - 1):c['b'] + 6]) + ' '.join(c['title'])) for _, c in Q): out.append('단위가 표에 없음')
    if u and any(len({x for x in re.split(r'[,/]', re.sub(r'\s', '', c['unit'])) if re.search(r'원$|RMB|USD|위안|엔$', x)}) > 1 for _, c in Q) and re.search(r'RMB|USD|위안|엔$', u) and not re.search('중국|상해|미국|일본|베트남|해외', r['t']): out.append('돈 단위가 둘인데 외화로')
    return out[0] if out else ''
def make9(D, r):
    """3분기보고서에만 있는 가동률 줄(n9): 사업보고서가 아니라 그 3분기보고서의 줄과 맞춰요. 줄이 그대로 있고, 값이 가장 새 칸이고, 이름이 표에 있나"""
    T_ = r['t'].split(' > '); v, q = r['q3'][0], r['q3'][4]; I = D.find(q)
    if any(CORP.search(p) and CORP.search(z) for p, z in zip(T_, T_[1:])): return '회사 이름 아래 다른 회사'
    if not I: return '원문 줄 없음'
    bad = []
    for i in I[:6]:
        c = D.ctx(i); R = cells(D.L[i]); K = [k for k, x in enumerate(R) if num(x) is not None and abs(num(x) - v) < .051]; O = [order(D, c, i, k) for k in K]
        if not K: bad.append('rate 값이 줄에 없음'); continue
        if all(o not in (None, 0) for o in O): bad.append('rate 지난해 칸'); continue
        miss = above(D, c, i, [p for p in T_ if p not in ('모두', '공장 전체')], 60)
        bad.append(f'이름이 표에 없음 {miss[:2]}' if miss else '')
        if not miss: return ''
    return bad[0]
def hide(src, fact):
    """생산: 시험에 걸린 줄은 화면 자료에서 빼요. 걸린 비율이 3%를 넘으면 읽는 프로그램이 망가진 것이라 멈춰요"""
    n = k = n9 = k9 = 0; why = collections.Counter(); lp = fact.rstrip('/') + '-감춘줄.json'; LOG = json.load(open(lp)) if os.path.exists(lp) else {}
    for f in sorted(os.listdir(fact)):
        s = open(f'{fact}/{f}', encoding='utf-8').read(); a, b = s.split(']=', 1); o = json.loads(b.rstrip().rstrip(';')); p = f'{src}/{f[:6]}.json.gz'
        if not o.get('make') or not os.path.exists(p): continue
        x = json.load(gzip.open(p, 'rt', encoding='utf-8'))
        if not any(r.get('biz') for r in x['reports'].values()): continue   # 사업보고서가 없는 새 상장사: 올해 가동률은 prorate9 가 줄마다 셈으로 맞춘 것만
        y = max(q for q, r in x['reports'].items() if r.get('biz')); D = Doc('\n'.join(s for t, s in x['reports'][y]['biz'].items() if t.startswith('3.')), False); keep = []; ub = False; D9 = None
        for r in o['make']:
            if r.get('n9') and D9 is None: q9 = f"{os.environ.get('FILINGS', '/tmp/filings-kr')}/{f[:6]}.txt.gz"; D9 = Doc(gzip.open(q9, 'rt', encoding='utf-8').read() if os.path.exists(q9) else '', False)
            w = make9(D9, r) if r.get('n9') else make(D, r, o['y'])
            if w == '단위가 표에 없음' and not make(D, {**r, 'u': ''}, o['y']): r['u'] = ''; w = ''; ub = True   # 단위만 못 맞춘 줄(풀무원 'ea, 시간, 만 병')은 단위를 비우고 남겨요
            n += 1; k += bool(w); n9 += bool(r.get('n9')); k9 += bool(r.get('n9') and w); why[re.sub(r' \[.*', '', w)] += bool(w)
            if not w: keep.append(r)
            else: LOG.setdefault(f[:6], [x['name']]).append([r['t'], w])
        if len(keep) < len(o['make']): o['make'] = keep; o.setdefault('part', {}).setdefault('make', [['', None]]); ub = True
        if ub: open(f'{fact}/{f}', 'w', encoding='utf-8').write(a + ']=' + json.dumps(o, ensure_ascii=False, separators=(',', ':')))
    json.dump(LOG, open(lp, 'w'), ensure_ascii=False, indent=0)
    print('3분기보고서에만 있는 줄', n9, '가운데 감춘 줄', k9); print(f'생산 {n}줄 가운데 {k}줄을 감췄어요 ({k / max(1, n) * 100:.1f}%)', dict(why.most_common())); return k / max(1, n) * 100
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
    """부문 숫자: 값이 든 칸의 머리가 그 부문 이름인가. 조정을 부문마다 적은 표면 이름 아래 칸 + 뒤쪽의 조정 칸 = 값"""
    if not 0 < e[7] <= len(L): return '원문 줄 없음'
    R = cells(L[e[7] - 1]); V = [num(x) for x in R]; k = [i for i, v in enumerate(V) if v and any(abs(v * f - abs(e[2])) <= max(.06, abs(e[2]) * 1e-3) for f in W1.values())]
    fit = lambda x: any(abs(x * f - e[2]) <= max(.06, abs(e[2]) * 1e-3) for f in W1.values()); G = [v and (-v if re.match(r'^[(△▲−-]', x) else v) for x, v in zip(R, V)]; pair = [i for i, v in enumerate(G) if v is not None and any(z and fit(v + z) for z in G[i + 2:])]
    if not k and not pair: return '값이 줄에 없음'
    f0 = next(i for i, v in enumerate(V) if v is not None); far = False
    for j in range(e[7] - 2, max(-1, e[7] - 60), -1):
        H = cells(L[j]); h = [i for i, x in enumerate(H) if sq(x) and (sq(e[1])[:8] == sq(re.sub(r'\(\*?주.*?\)', '', x))[:8] or sq(e[1]) in sq(x) and len(sq(x)) < 30)]
        if not h or sum(num(x) is not None for x in H) > 1: continue
        b0 = next(i for i, x in enumerate(H) if x and x not in ('구분', '부문', '구 분')); far = True
        if any(a - f0 == b - q or (a - f0) // 2 == b - q for a in k for b in h for q in {b0, b0 + 1, 1, 2} if b - q >= 0): return ''
        if any((a - f0 + 1) == (b - q + 1) * w for a in k for b in h for q in {b0, b0 + 1} for w in (3, 4) if b - q >= 0): return ''   # 부문마다 [밖에 판 것 | 조정 | 합계]
        if any(a - f0 in (b - q, 2 * (b - q)) for a in pair for b in h[:1] for q in {b0, b0 + 1} if b - q >= 0): return ''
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
    near = lambda a, b: abs(a - b) <= max(.6, b * 6e-4); F = [s for s in seen if near(s[0], old)]; n = sq(re.sub(r' ?공급 ?계약$', '', name[1]))[:10] if name else ''
    at = [s for s in F if n in sq(s[2])] or F
    if not at: return "앞 금액이 어느 정정표의 '정정 전'에도 없음"
    v = at[0][1]
    for _ in range(80):
        if near(v, new): return ''
        nx = next((s[1] for s in seen if near(s[0], v) and (not n or n in sq(s[2]))), None)
        if nx is None: break
        v = nx
    return '정정 전에서 정정 후로 이어지지 않음'
NUMW = ['', '한', '두', '세', '네', '다섯', '여섯']; DAY = re.compile(r'(20\d\d)\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})'); day = lambda s: (lambda m: f'{m[1]}{int(m[2]):02d}{int(m[3]):02d}' if m else '')(DAY.search(s or ''))
def late(q, docs, nos):
    """'끝나는 때가 N 번 바뀌어': 처음 공시부터 정정 공시를 하나하나 세어 봐요. 정정표의 '정정 전 | 정정 후' 끝나는 날이 다른 것이 N 번이고, 처음 공시가 받은 자료에 있어야 해요"""
    m = re.search(r'끝나는 때가 (?:(\S+) 번 바뀌어 )?(\d{4})년 (\d+)월에서 (\d{4})년 (\d+)월', q['q'])
    if not m or not m[1]: return None
    n = NUMW.index(m[1]) if m[1] in NUMW else int(m[1]); last = max((x for x in nos if x in docs), default=None)
    if not last: return '공시를 찾지 못함'
    def read_(d):   # → (시작일들, 끝나는 날, 정정표에 끝나는 날이 있으면 정정 전 것(없음은 '-'), 정정 공시인가, 이름과 상대)
        L = [l.split(' | ') for l in d[2].split('\n')]; end = ''; start = set(); was = None; who = set()
        for c in L:
            if len(c[0]) > 60: continue   # 풀어 쓴 글
            t = ' '.join(c[:-1]); al = ' '.join(c)
            if '계약기간' in c[0] and '종료일' in t and '시작일' not in t and '유보' not in t and len(c) <= 4: end = day(c[-1])
            if '시작일' in al and '종료일' not in al: start |= {day(x) for x in c} - {''}
            if '종료일' in al and len(c) >= 3 and '유보' not in al and was is None and '사유' not in c[0] and not ('계약기간' in c[0] and sq(c[1]) == '종료일'):
                a, b = ([day(x.split('종료일')[-1]) for x in c[-2:]] if '종료일' in c[-1] else [day(c[-2]), day(c[-1])])
                if a != b: was = a or '-'
            if len(c) >= 2 and re.match(r'1\. ?판매|3\. ?계약상대|- ?체결계약명', c[0]): who.add(sq(c[-1]))
        return start, end, was, '정정' in d[1][:8], who - {'', '-'}
    R = {k: read_(d) for k, d in docs.items() if '공급계약' in sq(d[1]) and '거래정지' not in d[1]}; seen = set()
    todo, been = [(last, 0, '')] if last in R else [], set()
    while todo:   # 정정 공시에서 그 앞판으로. 길이 여럿이면(같은 날 맺은 다른 계약) 모두 가 봐요. (공시, 바뀐 횟수, 바로 뒤 판의 끝나는 날)
        k = todo.pop(); cur, ch, nx = k
        if k in been: continue
        been.add(k); s_, e_, w_, fix, who = R[cur]; ch += bool(e_ and nx and e_ != nx); nx = e_ or nx
        if not fix: seen.add(ch); continue
        need = None if w_ in (None, '-') else w_   # 정정표에 앞의 날이 없으면 같은 날 같은 상대와 맺은 것만
        todo += [(x, ch, nx) for x, r in R.items() if x < cur and r[0] & s_ and (need is None or r[1] == need) and r[4] & who]
    if not seen: return '처음 공시를 못 받았는데 횟수를 말함'
    return '' if n in seen else f'바뀐 횟수가 다름 셈 {sorted(seen)}'
def main(src, fact, ask, fil, ev=None, read=0, seed=1):
    J = lambda p: json.loads(open(p, encoding='utf-8').read().split(']=', 1)[1].rstrip().rstrip(';')); n = collections.Counter(); B = collections.defaultdict(list); S = collections.defaultdict(list)
    def put(k, w, c, what, q, near=''):
        if w is None: return
        n[k] += 1; S[k].append((c, what, q, near))
        if w: B[k].append((c, w, what, q[:110]))
    for f in sorted(os.listdir(fact)):
        c = f[:6]; o = J(f'{fact}/{f}'); p = f'{src}/{c}.json.gz'
        if not os.path.exists(p): continue
        x = json.load(gzip.open(p, 'rt', encoding='utf-8')); y = max((k for k, r in x['reports'].items() if r.get('biz')), default=None); biz = x['reports'][y]['biz'] if y else {}; sec = '\n'.join(s for t, s in biz.items() if t.startswith('3.')); D, D0 = Doc(sec), Doc(sec, False); raw = '\n'.join(biz.values()).split('\n')
        def near(D, q):
            i = (D.find(q) or [None])[0]
            if i is None: return ''
            d = D.ctx(i); return '\n'.join(['   제목 ' + ' / '.join(d['title'][-2:])[-150:], '   단위 ' + d['unit']] + ['   머리 ' + ' | '.join(h)[:200] for h in d['head'][:2]] + ['   위   ' + l[:160] for l in D.L[max(d['a'] + len(d['head']), i - 3):i]] + ['   줄   ' + D.L[i][:230]])
        for r in o.get('buy') or []: put('매입', buy(D, r, o['y']), c, f"[{r['g']}] {r['i']} | {r.get('a')}억 {r['p']}% | {[z[0] for z in r['s']]}", r['q'], read and near(D, r['q']))
        for r in o.get('make') or []:
            z = r.get('q3')
            if z: put('올해 가동률', '만든 양까지 지난해와 똑같음 (지난해 표)' if z[2] and z[2] == r['out'].get(str(o['y'])) and z[0] == r['rate'].get(str(o['y'])) else '', c, f"{r['t']} 올해 {z[0]} 지난해 {r['rate'].get(str(o['y']))}", z[4])
        for r in [r for r in o.get('make') or [] if not r.get('n9')]: put('생산', make(D0, r, o['y']), c, f"{r['t']} | 단위 {r['u']} | 능력 {r['cap']} 실적 {r['out']} 가동률 {r['rate']}", r['q'][0], read and '\n'.join(near(D0, q) for q in r['q'][:3]))
        for e in o.get('cust') or []:
            for r in e[2]: put('고객', cust(e[0], r, raw), c, f'{e[0]} | {r[1]}% | 기준 {r[3:]}', r[2])
        for z in o.get('comp') or []:
            for t in z.get('r', []): put('점유율', share(z, t), c, f"{z['t'][:50]} | {t[1]} {t[2]} {t[3]} | {z['y']}", t[4])
    for f in sorted(os.listdir(fact)):   # 원문에 '매출의 10% 이상 고객'이 있는데 화면이 비었나
        c = f[:6]; p = f'{fil}/{c}.txt.gz'
        if not os.path.exists(p): continue
        t = gzip.open(p, 'rt', encoding='utf-8').read(); q = prochk.tenmiss(t, None)
        if q: w = prochk.tenmiss(t, J(f'{fact}/{f}').get('top')); put('큰 고객', '원문에는 있는데 화면에 없음' if w else '', c, '고객사', w or q)
    for f in sorted(os.listdir(ask)):
        c = f[:6]; o = J(f'{ask}/{f}'); p = f'{fil}/{c}.txt.gz'
        if not os.path.exists(p): continue
        L = gzip.open(p, 'rt', encoding='utf-8').read().split('\n')
        for e in o['e']:
            if e[0] == 'rate': put('새 분기 가동률', rate(L, e, e[1], e[2]), c, f'{e[1]} 올해 {e[2]} 지난해 {e[3]}', L[e[7] - 1], '\n'.join('   ' + l[:170] for l in L[max(0, e[7] - 7):e[7]]))
            if e[0] in ('seg_rev', 'seg_op'): put('부문', seg(L, e), c, f'{e[0]} {e[1]} {e[2]} 앞 {e[3]} {e[5]}', L[e[7] - 1], '\n'.join('   ' + l[:210] for l in L[max(0, e[7] - 8):e[7]]))
        d = f'{ev}/{c}.json.gz' if ev else ''; A = [q for q in o['q'] if q['id'].startswith('v:amt')]
        A2 = [q for q in o['q'] if q['id'].startswith('v:late')]
        if (A or A2) and d and os.path.exists(d):
            X = json.load(gzip.open(d))
            for q in A2: put('계약 때', late(q, X, [o['d'][z[0]][1] for z in q['src']]), c, q['q'][:150], str(q['src'][0][2]))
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
    if '--hide' in a: sys.exit(hide(*a[:2]) > 3)
    if '--read' in a: i = a.index('--read'); rd = int(a[i + 1]); sd = int(a[i + 2]) if len(a) > i + 2 else 1; a = a[:i]
    w = main(*a, read=rd, seed=sd); print('통과' if w <= 3 else '막음: 3%를 넘는 종류가 있어요'); sys.exit(w > 3)
