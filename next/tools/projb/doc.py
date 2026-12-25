"""공시 원문 글(filings-kr)을 표와 문장으로 나눠요. 모든 표와 줄은 줄 번호를 들고 다녀요."""
import re
NUM = re.compile(r'^\(?-?[\d,]+(?:\.\d+)?\)?%?$')
UNIT = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0, '십억원': 10.0}   # 억 원으로
PER = re.compile(r'^(당분기말|당분기|전분기말|전분기|당기말|당기|전기말|전기)\s*(?:\||$)')
def num(s):
    s = s.strip()
    if not NUM.match(s): return None
    neg = s.startswith('(') or s.startswith('-'); v = float(re.sub(r'[(),%\-]', '', s) or 0); return -v if neg else v
class T:   # 표 하나: 같은 기간, 같은 단위
    __slots__ = ('sec', 'title', 'per', 'unit', 'cols', 'rows', 'line', 'cons')
def leaves(H, n):
    """머리 여러 줄에서 칸 이름을 되살려요. 못 살리면 None. 살린 것은 뒤에서 합으로 다시 확인해요"""
    H = [h for h in H if h]
    if not H: return None
    hit = [i for i, h in enumerate(H) if len(h) == n]
    if hit: return H[hit[-1]]
    GR = re.compile(r'^(영업부문|보고부문|부문|외국|해외|지역|제품과 용역|중요한 조정사항|부문의 합계|보험계약의 세분|발행한 보험계약|계약 유형|자산과 부채|재화나 용역의 이전 시기|사업결합)$')
    def build(i):
        """i번째 줄부터 아래를 편 이름 목록"""
        h = H[i]
        if i == len(H) - 1: return h
        low = build(i + 1); g = [j for j, c in enumerate(h) if GR.match(c.strip())]
        if not g: return low if len(low) >= len(h) else h
        if len(low) % len(g): 
            if len(g) > 1: g = g[:1]   # 뒤쪽 무리는 아래가 없는 것
        ad = re.compile('제거|조정|상계|내부거래'); q = len(low)
        if len(g) == 2 and '조정' in h[g[1]] and any(ad.search(z) for z in low) and not ad.search(low[0]):   # [보고부문 | 중요한 조정사항] 아래 [벌크 | 컨테이너 | … | 부문간 제거한 금액]: 조정 이름만 조정 쪽 (팬오션)
            q = next(j for j, z in enumerate(low) if ad.search(z))
            if all(ad.search(z) for z in low[q:]):
                out = []
                for j, c in enumerate(h): out += low[:q] if j == g[0] else low[q:] if j == g[1] else [c]
                return out
        if len(g) > 1 and g[-1] - g[0] >= len(g) and len(low) > len(g) and low != low[:len(low) // len(g)] * len(g): return ['칸?'] * 99   # 아래 줄이 되풀이가 아니면 무리 사이에 낀 칸이 어디인지 몰라 이름을 붙이지 않는다
        k = len(low) // len(g); out = []; a = 0
        for j, c in enumerate(h):
            if j in g: out += low[a:a + k]; a += k
            else: out.append(c)
        return out
    L = build(0)
    if len(L) == n + 1:
        for j, c in enumerate(L[:-1]):
            if c.endswith('합계'): L = L[:j] + L[j + 1:]; break
    return L if len(L) == n else None
def parse(path):
    L = open(path, encoding='utf-8').read().split('\n'); secs = [(0, '')]; tabs = []; top = ''
    sec, cons, title, i = '', False, '', 0
    while i < len(L):
        s = L[i]
        if s.startswith('## '): sec = s[3:].strip(); cons = '(연결)' in sec or sec.startswith(('2-', '2. 연결')); title = ''; secs.append((i, sec)); i += 1; continue
        m = PER.match(s); u = re.search(r'\(단위 ?: ?([^)]+)\)', s)
        if (m or (s.startswith('|') and u)) and not NUM.match(s.split('|')[-1].strip() or 'x'):
            t = T(); t.sec, t.title, t.per, t.cons, t.line = sec, title, m[1] if m else '', cons, i + 1
            t.unit = UNIT.get(re.sub(r'\s', '', u[1]) if u else '', None); H = []; R = []; i += 1
            while i < len(L) and L[i].startswith('|') and not re.search(r'\(단위', L[i]):
                c = [x.strip() for x in L[i].split('|')][1:]
                if any(num(x) is not None for x in c): break
                H.append(c[1:] if c and c[0] == '' and len(c) > 1 else c); i += 1
            while i < len(L) and not L[i].startswith('## ') and not PER.match(L[i]) and not re.search(r'^\|[^|]*\(단위', L[i]):
                c = [x.strip() for x in L[i].split('|')]
                if len(c) < 2: break
                k = next((j for j, x in enumerate(c) if num(x) is not None), None)
                if k is None:
                    k = next((j for j, x in enumerate(c) if x == ''), None)
                    if k is None or k == 0: i += 1; continue
                # 앞쪽 빈 칸은 숫자 칸일 수 있어요(값 없음)
                a = 1 if len(c) > 1 and (c[1] == '' or num(c[1]) is not None) else 2 if len(c) > 2 and (c[2] == '' or num(c[2]) is not None) else k
                if c[:a]: R.append(([x for x in c[:a]], [num(x) for x in c[a:]], i + 1))
                i += 1
            t.rows = R; n = max((len(r[1]) for r in R), default=0); t.cols = H; tabs.append(t) if R else None
            # 3개월과 누적이 번갈아 오는 표
            continue
        if s and '|' not in s and len(s) < 90: title = s.strip()
        i += 1
    return L, tabs, secs
def spans(t):
    """표의 칸을 (이름, 기간) 목록으로. 기간: '3' 석 달, '9' 누적, '' 하나뿐"""
    n = max(len(r[1]) for r in t.rows); H = [h for h in t.cols if h]
    if H and set(H[-1]) <= {'3개월', '누적'} and H[-1]:
        p = ['3' if x == '3개월' else '9' for x in H[-1]]
        if len(p) != n: return None
        k = n // 2
        if k == 1: return [('', '3'), ('', '9')]
        nm = leaves(H[:-1], k) or [f'칸{j + 1}' for j in range(k)]
        if len(nm) != k or n != 2 * k: return None
        return [(nm[j // 2], p[j]) for j in range(n)]
    if n == 1: return [('', '')]
    nm = leaves(H, n)
    return [(x, '') for x in nm] if nm else [(f'칸{j + 1}', '') for j in range(n)]
def groups(t):
    """합계 줄과 그 아래 줄. [(합계 이름, 합계 줄 값, [(이름, 값, 줄)], 줄)]
    [부모 | 아이] 꼴 줄이 오면 바로 앞 부모의 첫 아이. 다음 줄이 그 부모의 아이인지는 합이 이미 찼는지로 정해요"""
    R = t.rows; out = []; st = []; top = []; last = {}
    def full(g, extra=None):
        ch = g[2] + ([extra] if extra else []); js = [j for j in range(len(g[1] or [])) if g[1][j]]
        return bool(js) and any(sumok(g[1], ch, j, 0) for j in js) and sum(sumok(g[1], ch, j, 0) for j in js) * 2 >= len(js)
    for lab, v, ln in R:
        c = (lab[-1], v, ln)
        if len(lab) >= 2:
            while st and last.get('n') != lab[-2] and st[-1][0] != lab[-2]: st.pop()
            if last.get('n') == lab[-2]: g = [lab[-2], last['v'], [c], last['l']]; out.append(g); st.append(g)
            elif st: st[-1][2].append(c)
            else: g = [lab[-2], None, [c], ln]; out.append(g); st.append(g)
        else:
            while st and full(st[-1]) and not full(st[-1], c): st.pop()
            if st: st[-1][2].append(c)
            else: top.append(c)
        last = {'n': lab[-1], 'v': v, 'l': ln}
    # 합계가 맨 끝(또는 가운데)에 오는 표: 앞줄들의 합이 되는 줄
    ch = []
    for c in top:
        if len(ch) > 1:
            js = [j for j in range(len(c[1])) if c[1][j]]
            if js and all(sumok(c[1], ch, j, 0) for j in js): out.append([c[0], c[1], ch, c[2]]); ch = []; continue
            if len(ch) == 2 and js:   # 수익 − 비용
                m = [ch[0], (ch[1][0], [None if x is None else -x for x in ch[1][1]], ch[1][2])]
                if all(sumok(c[1], m, j, 0) for j in js): out.append([c[0], c[1], m, c[2]]); ch = []; continue
        ch.append(c)
    if not out and len(R) > 1: out.append(['', None, [(l[-1], v, n) for l, v, n in R], R[0][2]])
    return [tuple(g) for g in out]
def sumok(tot, ch, j, unit):
    """j번째 칸에서 아래 줄의 합이 합계와 같은가 (단위 끝자리 차이만 허락)"""
    if tot is None or j >= len(tot) or tot[j] is None: return False
    a = [c[1][j] if j < len(c[1]) and c[1][j] is not None else 0 for c in ch]; T_ = tot[j]; tol = (len(ch) + 1) * .5 + .01   # 반올림한 숫자마다 ±0.5단위 (XBRL Calculations 1.1 의 구간 셈)
    if abs(sum(a) - T_) <= tol: return True
    b = [-x if re.search('차감|누계|충당금$', c[0]) and x > 0 else x for x, c in zip(a, ch)]
    return abs(sum(b) - T_) <= tol
