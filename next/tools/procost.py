"""3분기보고서 주석의 '비용의 성격별 분류' (AI 없음). 공급망 탭에서 매입처도 산 금액도 없는 회사가 돈을 어디에 많이 쓰는지 보여요.
줄을 모두 더해 표의 합계와 맞거나, 합계가 없으면 매출에서 영업이익을 뺀 값과 맞을 때만 써요"""
import re
from probig import unit, n_, NOW, OLD, LAB
START = re.compile(r'비용 ?의 ?성격 ?별|성격 ?별 ?(?:비용|분류)|비용의 ?특성별'); SUM = re.compile(r'^비용$|합 ?계|총 ?계|^계$|^총 ?(?:영업)?비용|^영업 ?비용(?: ?합계)?$|성격별 ?(?:분류 ?)?비용$|^비용 ?총액|매출 ?원가.{0,12}(?:판매|관리|물류)|^매출원가$|^판매비와 ?(?:일반)?관리비$')
CHG = re.compile(r'재고|(?:제품|재공품|상품|반제품|저장품).{0,20}(?:변동|증감|증가|감소)|변동$|^자본화|타계정|대체'); USE = re.compile(r'사용|매입|투입|소비|원가'); ETC = re.compile(r'^기 ?타|^그 ?외|^그 ?밖|기타 ?(?:영업)?비용$')
def num(c):
    c = c.replace(' ', '')
    if c in ('-', '－', '–', ''): return 0.0
    m = re.fullmatch(r'(\(|△|-|\(-\))?(\d[\d,]*(?:\.\d+)?)\)?', c); return (-1 if m[1] else 1) * float(m[2].replace(',', '')) if m else None
def cols(H, N):
    T = [''] * N
    for h in H:
        while h and (not h[0] or LAB.fullmatch(h[0]) or re.fullmatch(r'구 ?분|계정 ?과목|과 ?목|내 ?역|비용', h[0])): h = h[1:]
        if h and N % len(h) == 0: T = [T[k] + ' ' + h[k // (N // len(h))] for k in range(N)]
    c = [k for k in range(N) if not OLD.search(T[k]) or NOW.search(T[k])]; now = [k for k in c if NOW.search(T[k])]; c = now or c
    for rx in (r'누 ?적|누 ?계|9 ?개월|6 ?개월|12 ?개월', r'합 ?계|기능별 ?배분 ?합|전체'):
        q = [k for k in c if re.search(rx, T[k])]; c = q or c
    if any(re.search(r'3 ?개월', T[k]) and not re.search(r'누', T[k]) for k in c): return None
    F = [bool(re.search(r'매출 ?원가', T[k])) + 2 * bool(re.search(r'판(?:매|관)|관리비|물류비|연구', T[k])) for k in c]
    return c if len(c) == 1 or len(c) in (2, 3) and F.count(1) == 1 and 0 not in F else None   # 매출원가와 판관비로 나눈 표는 둘을 더해요
OPX = re.compile(r'^\W*(?:#+ ?)?\W*(?:\(?\d+[-.\d]*\)?[.)]?)?\s*영업 ?비용(?:의 ?(?:내역|구성|공시))?.{0,40}$'); SGA = re.compile(r'판매 ?비 ?(?:와|및) ?(?:일반 ?)?관리 ?비')
def read(L, cost, rev=None, sga=None):
    """L: 주석 줄들, cost: 매출 − 영업이익(억, 없으면 None) → {'t': 합계(억), 'r': [[이름, 억, 원문 줄], …]} 또는 None"""
    for rx, goal, by in ((START, cost, ''), (OPX, cost, ''), (SGA, sga, 'sga')):   # 성격별 분류가 없으면 영업비용, 그다음 판매비와관리비
        if rx is not START and not goal: continue
        for i, l in enumerate(L):
            if '|' in l or not rx.search(l[-260:]) or rx is SGA and re.search(r'매출원가|성격', l[-60:]): continue
            r = one(L, i, goal, rev, rx is SGA)
            if r: return {**r, **({'by': by} if by else {})}
    return None
def one(L, i, cost, rev, strict=False):
    u = unit(L[i][-90:]); H = []; R = []; tot = None; j = i + 1; k = None; N = None; old = False
    while j < len(L) and j < i + 75:
        l = L[j]; t = l.strip(); j += 1
        if l.startswith('## '): break
        if not t: continue
        un = unit(t)
        if '|' not in t:
            if un and len(t) < 60: u = un; continue
            if R and (len(t) > 25 or re.match(r'^\W*(?:\d+|[가-하])\s*[.)]', t)): break
            if re.match(r'^\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기', t): 
                if R: break
                old = True
            if re.match(r'^\W*당 ?(?:3 ?)?(?:분 ?|반 ?)?기', t): old = False
            continue
        c = [n_(x) for x in l.split('|')]
        if re.match(r'^\W*전 ?(?:3 ?)?(?:분 ?|반 ?)?기\W*(?:\||$)', t) and (un or len([x for x in c if x]) == 1):
            if R: break
            old = True; continue
        if re.match(r'^\W*당 ?(?:3 ?)?(?:분 ?|반 ?)?기\W*(?:\||$)', t) and un: old = False; H = []; u = un; continue
        if un and not any((num(x) or 0) > 999 for x in c): u = un; continue
        V = [num(x) for x in c]; b = next((q for q in range(1, len(c)) if all(v is not None for v in V[q:]) and any(c[q:])), None)
        if b is None:
            if not R and len(' '.join(c)) < 300: H.append(c)
            elif R and any(c[1:]): break
            continue
        if old: continue
        lab = [x for x in c[:b] if x]; W = V[b:]
        if not lab: continue
        if N is None:
            N = len(W); k = cols(H, N)
            if k is None: return None
        if len(W) != N: return None
        nm = re.sub(r',? ?(?:판관비|성격별 ?비용)$', '', lab[-1]) if len(lab[-1]) > 6 else lab[-1]; nm = re.sub(r'\s*\(?(?:\*|주)\s?\d*\)?\)?$|\s*\(\*.*$', '', nm).strip(); v = sum(W[q] for q in k)
        if SUM.search(nm) or len(lab) > 1 and SUM.search(lab[0]) and SUM.search(lab[-1]):
            if tot is None or abs(v) > abs(tot): tot = v
            if len(R) > 2 and abs(sum(r[1] for r in R) - v) <= .006 * abs(v): tot = v; break
            continue
        if re.search(r'소 ?계', nm): continue
        R.append((nm, v, l))
    if len(R) < 4 or not u: return None
    s = sum(r[1] for r in R)
    if s <= 0: return None
    for w in (u, *[x for x in (1e-8, 1e-5, 1e-2) if x != u]):
        a = s * w; fit = cost and cost > 0 and abs(a / cost - 1) < .025; same = tot and abs(s / tot - 1) < .006
        if fit or not strict and same and w == u and (not cost or .75 < a / cost < 1.33) and (not rev or a < 20 * rev): break
    else: return None
    X = max([r for r in R if ETC.search(r[0])], key=lambda r: r[1], default=None)
    P = sorted([r for r in R if r[1] > 0 and (USE.search(r[0]) or not CHG.search(r[0]) or r[1] > .25 * s) and not ETC.search(r[0]) and not re.search(r'평가 ?손|처분 ?손', r[0])], key=lambda r: -r[1])[:5]
    if len(P) < 3 or len({p[0] for p in P}) < len(P) or any(len(p[0]) > 45 or not re.search('[가-힣A-Za-z]', p[0]) for p in P): return None
    if P and sum(bool(re.search(r'임금|급여|복리|퇴직', p[0])) for p in P) == len(P) and len(P) > 2: return None   # 비용 모두가 아니라 월급만 나눈 표(NH투자증권)
    return {'t': round(s * w, 1), 'r': [[p[0], round(p[1] * w, 2), p[2].strip()[:260]] for p in P], **({'big': [X[0], round(X[1] * w, 1)]} if X and X[1] > P[0][1] else {})}
def income(L):
    """은행, 증권, 보험처럼 성격별 표가 없는 회사: 손익계산서의 '영업비용' 아래 줄들. 더해서 영업비용과 맞을 때만"""
    a = next((i for i, l in enumerate(L) if re.match(r'## \d+-\d+\. ?(?:연결 ?)?(?:포괄 ?)?손익 ?계산서', l)), None)
    if a is None: return None
    u = None; H = []; k = N = None; tot = None; R = []
    for l in L[a + 1:a + 140]:
        if l.startswith('## '): break
        u = unit(l) or u; c = [n_(x) for x in l.split('|')]
        if len(c) < 2: continue
        V = [num(x) for x in c[1:]]; nm = re.sub(r'^\W*(?:[ⅠⅡⅢⅣⅤIVX]+\s*\.|\(?\d+\)?[.)]?|[가-하][.)])\s*', '', c[0]).strip(); nm = re.sub(r'\s*\((?:주석?|\*)[^)]*\)$', '', nm)
        if not any((v or 0) for v in V): H.append(c); continue
        if N is None:
            N = len(V); hh = [h[1:] if h and not h[0] else h for h in H[-3:]]; T = [' '.join(h[q // (N // len(h))] for h in hh if h and N % len(h) == 0) for q in range(N)]; k = next((q for q in range(N) if re.search(r'누 ?적', T[q])), None)
            if k is None: k = 0 if not any('개월' in t for t in T) else None
            if k is None: return None
        if len(V) != N or V[k] is None: continue
        v = abs(V[k])
        if tot is None:
            if re.fullmatch(r'영업 ?비용|(?:총 ?)?영업 ?비용 ?(?:합계|총계)?', nm): tot = v
            continue
        if re.search(r'영업 ?(?:이익|손익|손실)', nm): break
        R.append((nm, v, l)); s = sum(x[1] for x in R)
        if abs(s / tot - 1) < .002: break
        if s > tot * 1.01: return None
    if not tot or not u or len(R) < 4 or abs(sum(x[1] for x in R) / tot - 1) > .002: return None
    # 손실도 뺀 척하지 않는다: 증권사에서 가장 큰 비용은 증권 평가와 처분의 손실이다 (코리아에셋투자증권 614억, 52.6%). 이익을 빼기 전 금액이라는 말(gl)을 같이 싣는다
    P = [r for r in sorted(R, key=lambda r: -r[1]) if not ETC.search(r[0])][:5]; gl = any(re.search(r'손실|차손', p[0]) for p in P) and any(re.search(r'(?:평가|처분|거래|매매)[^|]{0,8}이익|차익', l.split('|')[0]) for l in L[a:a + 60])
    return {'t': round(tot * u, 1), 'r': [[p[0], round(p[1] * u, 2), p[2].strip()[:260]] for p in P], 'by': 'pl', **({'gl': 1} if gl else {})} if len(P) > 2 else None
