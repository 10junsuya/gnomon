#!/usr/bin/env python3
"""영업이익이 어디서 움직였나: 분기보고서 주석의 판매비와관리비(없으면 영업비용) 표에서 석 달 항목을 읽어 상황 장부(public/jb/<코드>.js)의 opw 칸에 넣는다
opw = {k: 'sga'|'cost', t: [이번 석 달, 1년 전 석 달], n: 접수번호, i: [[항목, 이번, 1년 전, 원문 줄, 원문 글, (1년 전 표가 따로면) 그 줄]]}  (억 원, 움직인 금액이 큰 차례로 여덟까지)
믿는 조건: 표의 항목을 모두 더한 값이 손익계산서의 석 달 숫자와 **이번과 1년 전 모두** 맞을 때만. 안 맞으면 넣지 않는다.
python3 proopw.py <보고서 원문 폴더>   상황 장부를 새로 만든 다음에 돌린다"""
import collections, functools, glob, gzip, itertools, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y, samenum, fxtab
TOT = re.compile(r'^(?:합 ?계|총 ?계|소 ?계|계|.*(?:합 ?계|총계|소계)|성격별 ?비용)$|^(?:판매비와?및? ?(?:일반)?관리비|영업비용|판매비 ?및 ?관리비)(?: ?합계)?$'); HEAD = re.compile(r'^(?:구 ?분|과 ?목|계 ?정|내 ?역|항 ?목|3개월|누적|당|전|제 ?\d|공시금액|장부금액)')
SGA = re.compile(r'^(?:판매비와(?:일반)?관리비|판매비및(?:일반)?관리비|판매관리비|판관비|일반관리비|판매비와관리비및연구개발비)$'); COST = re.compile(r'^(?:영업비용|영업비용합계)$')
@functools.lru_cache(100000)
def clean(s):
    s = re.sub(r'\((?:주|주석|\*)[^)]*\)|\(\*+\d*\)|\*+\d*|\[.*?\]', '', s); s = re.sub(r'^(?:기타)?(?:판매비와 ?관리비|판매비 ?및 ?관리비|판관비|관리비|판매비)\s*[,>:_-]\s*', '', s); s = re.sub(r'(?:,|\()\s*(?:판관비|판매비와 ?관리비|관리비|판매비)\)?$', '', s); return re.sub(r'\s+', ' ', s).strip(' .,-·')
def stmt(t, con):
    """손익계산서의 판관비 또는 영업비용 [석 달 이번, 석 달 앞 해] (원), 줄 번호"""
    p = '2' if con else '4'; o = {}
    for x in re.finditer(rf'(?m)^## {p}-\d+\. .*손익계산서.*$', t):
        s = t[x.end():].split('\n## ', 1)[0]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s[:600]); sc = Y.U.get(u[1] if u else '원')
        if sc is None: continue
        for l in s.split('\n'):
            c = [z.strip() for z in l.split(' | ')]; n = Y.name(c[0]); v = [Y.num(z) if z.strip() not in ('-', '') else (0 if z.strip() == '-' else None) for z in c[1:]]
            for k, r in (('sga', SGA), ('cost', COST)):
                if k not in o and r.match(n) and len(v) >= 4 and None not in v[:4]: o[k] = [abs(v[0]) * sc, abs(v[2]) * sc]
        if o: break
    return o
def blocks(L):
    cur, a = [], 0
    for i, l in enumerate(L + ['']):
        if cur and re.search(r'단위\s*[:：]', l): yield a, cur; cur = []   # 당분기 표와 전분기 표가 빈 줄 없이 이어진다
        if ' | ' in l: cur or (a := i); cur.append((i + 1, [z.strip() for z in l.split('|')]))
        elif cur:
            if len(cur) < 2 and re.search(r'^\S', l) and len(l) < 40 and not l.startswith('#'): continue   # 표 안의 묶음 이름 줄
            yield a, cur; cur = []
CASH = re.compile(r'증감$|감소 ?\(증가\)|증가 ?\(감소\)|영업(?:활동)?(?:에서|으로|으로부터)? ?(?:창출|발생)[가-힣]* ?현금|순이익 ?조정|현금의 ?(?:유입|유출)|현금흐름')
def inis(t, con):
    """판관비의 속을 주석이 아니라 손익계산서 안에 적은 회사(KCC건설, 매출채권손상차손 되돌림): '판매비와관리비' 바로 아래 줄들의 합이 이번과 1년 전 모두 맞을 때"""
    p = '2' if con else '4'
    for x in re.finditer(rf'(?m)^## {p}-\d+\. .*손익계산서.*$', t):
        L = t[x.end():].split('\n## ', 1)[0].split('\n'); n0 = t[:x.end()].count('\n'); u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', '\n'.join(L)[:600]); sc = Y.U.get(u[1] if u else '원'); R = fxtab.table(L)
        for i, r in enumerate(R):
            if not r or sc is None or not SGA.match(Y.name(r[0])) or len(r[1]) < 4: continue
            g, h = fxtab.run(R, i, 2, 0), fxtab.run(R, i, 0, 0)
            if not g or not h: continue
            G = [(n, j) for n, _, j in (g[0] if len(g[0]) >= len(h[0]) else h[0])]; K = [[clean(n), round(R[j][1][0] * sc, 2), round(R[j][1][2] * sc, 2), n0 + j + 1, L[j][:160]] for n, j in G]
            if len(K) < 3 or any(re.search('영업(?:이익|손실)', k[0]) for k in K): continue
            K.sort(key=lambda z: -abs(z[1] - z[2])); return {'k': 'sga', 't': [round(abs(r[1][0]) * sc, 2), round(abs(r[1][2]) * sc, 2)], 'i': [z for z in K if abs(z[1] - z[2]) >= .05][:8]}
    return None
def cashflow(L):
    """현금흐름표와 그 주석이 차지하는 줄 번호. 그 표의 재고자산의 증감, 감가상각비는 현금을 셈하려고 더하고 뺀 값이라 이익의 까닭이 아니다 (한솔제지, 풍전약품)"""
    on, S = False, set()
    for i, l in enumerate(L):
        if l.startswith('## '): on = '현금흐름' in l or '영업활동' in l
        if on: S.add(i)
    return S
def nocash(q, B, S): return q not in S and not any(CASH.search(re.sub(r'\s*\([^)]*주[^)]*\)', '', z)) for _, c in B for z in c[:2])
def rows(B):
    out = []
    for i, c in B:
        if len(c) < 2 or HEAD.match(c[0]) and not any(Y.num(z) is not None for z in c[1:] if z): continue
        while len(c) > 2 and re.search('[가-힣A-Za-z]', c[1]) and Y.num(c[1]) is None: c = c[1:]   # 묶음 이름 칸이 앞에 붙은 줄
        v = [0 if z in ('-', '−', '') else Y.num(z) for z in c[1:]]
        if not c[0] or all(z in ('-', '', '−') for z in c[1:]) or None in v: continue
        out.append((i, c[0], v))
    return out
def same(a, b, n, u): return abs(a - b) <= max(.004, .6 * u * (n + 1), abs(b) * 1e-5)
def pick(R, j, T):
    """표의 j째 칸을 더해 T(억 원)가 되는 단위. 합계 줄과 작은 합계 줄은 뺀다"""
    I = [(r[0], r[1], r[2][j]) for r in R if j < len(r[2]) and not TOT.match(clean(r[1]))]
    for u in (1e-8, 1e-5, 1e-2):
        I = [x for x in I if not same(abs(x[2]) * u, T, 0, u)]; s = sum(x[2] for x in I) * u
        if len(I) > 3 and T > 0 and same(s, T, len(I), u): return u, {re.sub(r'\s', '', clean(n)): (clean(n), v * u, i) for i, n, v in I} if len({re.sub(r'\s', '', clean(n)) for _, n, _ in I}) == len(I) else None
        if T > 0 and same(-s, T, len(I), u) and len(I) > 3: return u, None
    return None, None
def read(t, con):
    S = stmt(t, con)
    if not S: return None
    L = t.split('\n')
    for k, (T1, T2) in S.items():
        if T1 < .5 or T2 < .5 or abs(T1 - T2) < 1e-6: continue
        S_ = cashflow(L); B = [(a, rows(b)) for a, b in blocks(L) if a not in S_]; B = [(a, r) for a, r in B if len(r) > 3]
        for n, (a, R) in enumerate(B):
            w = collections.Counter(len(r[2]) for r in R).most_common(1)[0][0]; R = [r for r in R if len(r[2]) == w]
            if len(R) < 4: continue
            now = next(((j, x) for j in range(min(w, 6)) for u, x in [pick(R, j, T1)] if x), None)
            if not now: continue
            old = next((x for j in range(min(w, 6)) if j != now[0] for u, x in [pick(R, j, T2)] if x), None)
            if not old:
                for a2, R2 in B[n + 1:n + 4]:
                    w2 = collections.Counter(len(r[2]) for r in R2).most_common(1)[0][0]; R2 = [r for r in R2 if len(r[2]) == w2]; old = next((x for j in range(min(w2, 6)) for u, x in [pick(R2, j, T2)] if x), None)
                    if old: break
            if not old: continue
            x, K = now[1], []
            for q in dict.fromkeys([*x, *old]):
                p, o = x.get(q), old.get(q); nm, li = (p or o)[0], (p or o)[2]; K.append([nm, round(p[1] if p else 0, 2), round(o[1] if o else 0, 2), li, L[li - 1][:160], *([L[o[2] - 1][:160]] if p and o and p[2] != o[2] else [])])
            if sum(q in old for q in x) < .6 * len(x): continue
            K.sort(key=lambda z: -abs(z[1] - z[2])); return {'k': k, 't': [round(T1, 2), round(T2, 2)], 'i': [z for z in K if abs(z[1] - z[2]) >= .05][:8]}
    return None
ITEM = re.compile(r'외환|환산|이자|처분|평가|손상|잡|배당|파생|임대|수수료|기부|폐기|보조금|환입|소송|보험')
def isrows(t, con):
    """손익계산서의 줄 {이름: (석 달 이번, 석 달 1년 전)} 억 원"""
    p = '2' if con else '4'; IS = {}
    for x in re.finditer(rf'(?m)^## {p}-\d+\. .*손익계산서.*$', t):
        s = t[x.end():].split('\n## ', 1)[0]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s[:600]); sc = Y.U.get(u[1] if u else '원')
        if sc is None: continue
        for l in s.split('\n'):
            c = [z.strip() for z in l.split(' | ')]; v = [Y.num(z) if z not in ('-', '') else (0 if z == '-' else None) for z in c[1:]]
            if len(v) >= 4 and None not in v[:4]: IS.setdefault(re.sub(r'\s', '', re.sub(r'\s*\(주[^)]*\)', '', c[0])), (v[0] * sc, v[2] * sc))
        if IS: break
    return IS
def nib(t, con, B, FT=None):
    """영업이익과 순이익 사이. B 는 below.js 의 한 회사(모든 기간에서 셈이 맞은 것만). [[묶음, 이번, 1년 전]] 과, 손익계산서 줄마다 주석 표의 합이 이번과 1년 전 모두 맞을 때 그 속의 항목 [[이름, 순이익에 준 몫 이번, 1년 전, 줄, 글…]]"""
    IS = isrows(t, con)
    G = [[g[0], g[1], g[2]] for g in B['b']]; items = []; seen = [0, 0]; L = t.split('\n'); T_ = None; CF_ = cashflow(L) | fxtab.ban(L)
    for nm, now, was, lines in B['b']:
        V = [(n, IS[re.sub(r'\s', '', n)]) for n in lines if re.sub(r'\s', '', n) in IS]
        if nm in ('법인세',) or not V or len(V) != len(lines) or len(V) > 5: continue
        sg = next((z for z in itertools.product((1, -1), repeat=len(V)) if all(abs(sum(q * v[1][j] for q, v in zip(z, V)) - (now, was)[j]) <= .05 for j in (0, 1))), None)
        if not sg: continue
        own = []; s0 = list(seen); lack = 0
        for s_, (n, (a, b)) in zip(sg, V):
            if abs(a - b) < 1: continue
            seen[0] += 1
            if T_ is None: T_ = [(q, [r for r in r_ if len(r[2]) == collections.Counter(len(x[2]) for x in r_).most_common(1)[0][0]]) for q, r_ in ((q, rows(z)) for q, z in blocks(L) if len(z) < 90 and nocash(q, z, CF_) and re.search('기타|영업외|금융|재무|외환|이자', ' '.join(L[max(0, q - 4):q]) + ' '.join(c[0] + (c[1] if len(c) > 1 else '') for _, c in z))) if 1 < len(r_) < 60 and any(ITEM.search(r[1]) for r in r_)]
            z9 = fxtab.straight(L, a, b, 1); hit = [[clean(q[0]) or q[0], q[1], q[2], q[3] + 1, L[q[3]][:160], *([L[q[4]][:160]] if q[4] != q[3] else [])] for q in z9 if not TOT.match(clean(q[0]))] if z9 else None   # 합계 줄에 바로 이어진 줄이 먼저. 없을 때만 흩어진 줄을 모은다
            hit = hit or deep(T_, a, b, L)
            if not hit or wrong(hit, s_, L) or any(re.search(r'귀속|포괄손익|당기순|분기순|주당', q[0]) for q in hit): lack = 1; continue
            seen[1] += 1; own += [[re.sub(r'^(?:\d+|[가-하])[.)] ?', '', q[0]), round(s_ * q[1], 2), round(s_ * q[2], 2), q[3], *q[4:]] for q in hit]
        z = ((FT or {}).get('g') or {}).get(nm); fd = 0 if z else abs(sum(x[1] - x[2] for x in own if fxtab.isfx(x[0]))); own = [x for x in own if not fxtab.isfx(x[0])]
        # 짝(평가이익과 평가손실)의 한쪽 줄만 읽었으면 그 항목이 얼마나 움직였는지 모른다. 말하지 않기로 한 환율이 더 크게 움직였으면 '크게 움직인 항목'이 아니다 (펄어비스 환율 +78억 → −423억)
        st = lambda n: re.sub(r'\([^)]*\)|\s|(?:이익|손실|차익|차손|손익)$', '', re.sub(r'\([^)]*\)$', '', n)); two_ = collections.Counter(st(x[0]) for x in own)   # 이익 줄과 손실 줄을 다 읽은 것은 그대로 쓴다
        own = [x for x in own if not (lack and two_[st(x[0])] < 2 and re.search('평가|처분|거래|환산|정산|파생', x[0])) and abs(x[1] - x[2]) > fd]
        # 환율은 표 하나(fxtab.py)에서. 속을 못 읽은 묶음이면 말하지 않는다
        if z: own.append([f'{nm} 안의 환율 이익과 손실', z[0], z[1], 0, *[q[3] for q in sorted(z[2], key=lambda q: -abs(q[1] - q[2]))[:4]]])
        items += own
    two = (FT or {}).get('g') or {}; both = {}
    if len(two) == 2 and max(abs(v) for z in two.values() for v in z[:2]) >= 1:   # 기타손익과 금융손익 양쪽에 다 있으면 한쪽만 보이지 않게 따로 한 문장으로 (대동, 대상, GS건설, 오로라)
        items = [x for x in items if '안의 환율 이익과 손실' not in x[0]]; both = {'fx': {k: z[:2] for k, z in two.items()}}
    return {**both, 'g': G, 'i': items, 'all': int(seen[0] == seen[1] and seen[0] > 0)}
SGN = re.compile(r'(?:지급 ?수수료|(?<!수입)(?<!수입 )수수료|보험료|개발비|급여|상각비|임차료|세금과 ?공과금?|여비 ?교통비|접대비|복리 ?후생비|선전비|소모품비|운반비|전력비|통신비|수선비|교육 ?훈련비)$')
OPC = re.compile(r'^(?:급여|퇴직급여|감가상각비|(?:무형|사용권)자산상각비|복리후생비|소모품비|외주가공비|(?:지급)?임차료|세금과공과금?|경상(?:연구)?개발비|판매(?:수수료|장려금|촉진비)|광고선전비|여비교통비|매출(?:원가|총손익|총이익|액)|영업이익|일반관리비|법인세비용|미지급.*|선급.*|이연대출.*|배당금지급|.* ?조정)$')
def wrong(hit, s_, L=()):
    """판관비 표의 이어진 몇 줄이 우연히 기타수익과 같은 금액일 때(한신공영 수수료 '181억 원 이익'), 석 달과 누적 칸을 이번과 1년 전으로 읽었을 때: 통째로 버린다. 수익 쪽 줄에 판관비 이름이 나오면 그렇다. 비용 쪽의 '대손상각비'가 +인 것은 되돌린 것이라 괜찮다"""
    hd = next((L[i] for i in range(min(hit[0][3], len(L)) - 1, -1, -1) if L[i].startswith('## ')), '') if L else ''
    if not re.search(r'(?:기타|영업외|금융).{0,12}(?:수익|비용|손익|이익|손실|원가)', hd) and any(OPC.match(re.sub(r'\([^)]*\)|\s', '', q[0])) and max(abs(q[1]), abs(q[2])) > .5 for q in hit): return True   # 영업이익 위의 비용이나 현금 셈의 줄이 든 표는 기타손익의 속이 아니다
    return s_ > 0 and any(SGN.search(n) and '대손' not in n and max(q[1], q[2]) > .5 for q in hit for n in [re.sub(r'\([^)]*\)', '', q[0]).strip()])
def deep(T_, a, b, L):
    """손익계산서 한 줄(이번 a, 1년 전 b)의 속을 나눈 주석 표. 부호가 뒤집힌 표(비용을 +로 적음)도 두 때가 같이 뒤집혔을 때만"""
    def pk(R, j, T, sig):
        I = [(r[0], clean(r[1]), r[2][j]) for r in R if j < len(r[2]) and not TOT.match(clean(r[1]))]; A = sum(abs(x[2]) for x in I)
        for u in (1e-8, 1e-5, 1e-2):
            if A * u < .99 * abs(T): continue
            # 합계 줄을 뺀다. 원 단위까지 같은 줄만 합계로 보고 한 번 더 (신원 외화환산손실 −20.8605억이 합계 20.8641억과 어림으로 같아 빠졌다)
            J1, J2 = [x for x in I if not same(abs(x[2]) * u, abs(T), 0, u)], [x for x in I if abs(abs(x[2]) * u - abs(T)) > 1.1 * u]
            for J in (J1, J2)[:1 + (len(J2) > len(J1))]:
              if len(J) < 2: continue
              for lo in range(len(J)):   # 수익과 비용이 한 표에 이어진 것: 연달은 줄의 합
                  s = 0
                  for hi in range(lo, len(J)):
                      s += J[hi][2] * u
                      if hi - lo >= 1 and same(s * sig, T, hi - lo + 1, u) and abs(T) > 20 * u:
                          K = J[lo:hi + 1]; N = [re.sub(r'\s', '', n) for _, n, _ in K]
                          if len(set(N)) == len(N): return {q: (n, v * u * sig, i) for q, (i, n, v) in zip(N, K)}
        return None
    for n, (q, R) in enumerate(T_):
        w = len(R[0][2]) if R else 0
        for sig in (1, -1):
            for j in range(min(w, 5)):
                x = pk(R, j, a, sig)
                if not x: continue
                y = next((z for j2 in range(min(w, 5)) if j2 != j for z in [pk(R, j2, b, sig)] if z), None) if w > 1 and not (w == 2 and re.search('누 ?적', ' '.join(L[max(0, q - 3):q + 5]))) else None
                if not y:
                    for q2, R2 in T_[n + 1:n + 4]:
                        y = next((z for j2 in range(min(len(R2[0][2]) if R2 else 0, 5)) for z in [pk(R2, j2, b, sig)] if z), None)
                        if y: break
                if not y or sum(k in y for k in x) < .5 * min(len(x), len(y)): continue
                o = []
                for k in dict.fromkeys([*x, *y]):
                    p1, p0 = x.get(k), y.get(k); li = (p1 or p0)[2]; o.append([(p1 or p0)[0], p1[1] if p1 else 0, p0[1] if p0 else 0, li, L[li - 1][:160], *([L[p0[2] - 1][:160]] if p1 and p0 and p1[2] != p0[2] else [])])
                return o
    return None
def signok(x):
    """소계 줄(기타손실, 금융원가)과, 석 달과 누적이 같은 쪽인데 이름과 부호가 반대인 줄은 쓰지 않는다. 석 달만 반대면 앞 분기에 적은 것을 되돌린 것이라 쓴다"""
    n = re.sub(r'\([^)]*\)', '', x[0]).strip()
    if '이익과 손실' in n: return True
    if re.fullmatch(r'(?:기타|금융|영업외|순금융)(?:영업외|금융)?(?:손익|이익|손실|수익|비용|원가)|.*(?:당기|분기|차감전)순(?:이익|손실|손익)|중단영업의 .*', n): return False
    if not (re.search('(손실|차손|비용)$', n) and x[1] > .5 or re.search('(이익|차익|수익)$', n) and x[1] < -.5): return True
    v = [(-1 if z.strip()[0] in '(-' else 1) * float(re.sub(r'[^\d.]', '', z)) for z in x[4].split(' | ')[1:] if re.fullmatch(r'\(?-?[\d,]+(?:\.\d+)?\)?', z.strip())]
    return len(v) > 1 and v[0] * v[1] <= 0
def mend(J):
    """장부의 줄 바로잡기. ① 비용인데 이익 쪽으로 적힌 것(되돌아온 비용)에 빼기 표시 (체리부로 기타비용 −0.8억 → −12억) ② 비용 줄을 사업 부문으로 읽은 것은 버린다 (한화투자증권 판매비와관리비)"""
    W = J.get('where') or []; bad = lambda w: w.get('k') == '부문' and any(re.search('판매비|관리비|영업비용|순영업수익|매출원가', str(x[0])) for x in w.get('it') or [])
    if any(bad(w) for w in W): J['where'] = [w for w in W if not bad(w)]
    won = lambda v: ('−' if v < 0 else '') + (f'{abs(v) / 1e4:,.2f}조' if abs(v) >= 1e4 else f'{abs(v):,.0f}억' if abs(v) >= 10 or abs(v) < .05 else f'{abs(v):,.1f}억') + ' 원'
    for w in J.get('where') or []:
        c, p = w.get('cur'), w.get('prev')
        if w.get('of') != 'ni' or not re.search('(?:비용|원가|손실)$', w.get('k', '')) or c is None or p is None or max(c, p) < .05 or '되돌' in w.get('say', ''): continue
        w['say'] = re.sub(r'^(.+?[은는]) (?:1년 전 )?[−\d.,조억]+ 원에서 (?:이번 )?[−\d.,조억]+ 원으로 바뀌어 (.*?)(?=어요\.)', lambda m: f"{m[1]} {won(-p)}에서 {won(-c)}으로 바뀌어 {m[2]}", w['say'], count=1)
        if '−' in w['say']: w['say'] += ' 비용 앞의 빼기는 앞서 적은 비용을 되돌렸다는 뜻이에요.'
    return J
if __name__ == '__main__':
    _b = open(H + '/../public/below.js', encoding='utf8').read(); BL = json.JSONDecoder().raw_decode(_b[_b.index('{', _b.index('=')):])[0]['co']
    FXT = fxtab.main(sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr'); FL = sys.argv[1] if len(sys.argv) > 1 else '/tmp/filings-kr'; st = collections.Counter()
    for f in sorted(glob.glob(os.environ.get('JBOUT', H + '/../public/jb') + '/*.js')):
        s = open(f, encoding='utf8').read(); c = os.path.basename(f)[:-3]
        if ']={' not in s: st['빈 장부'] += 1; continue
        i = s.index(']={') + 2; J, e = json.JSONDecoder().raw_decode(s[i:]); st['장부'] += 1; J.pop('opw', 0); J.pop('niw', 0); p = f'{FL}/{c}.txt.gz'
        if os.path.exists(p) and 'head' in J and J['head'].get('op'):
            t = gzip.open(p, 'rt', errors='replace').read(); st['영업이익 있음'] += 1; r = read(t, J.get('fs') == '연결') or inis(t, J.get('fs') == '연결')
            if r and r['i']: r['n'] = (re.search(r'rcpNo=(\d{14})', t) or ['', ''])[1]; J['opw'] = r; st[r['k']] += 1
            B = BL.get(c, {}); d = None if not J['head'].get('ni') else J['head']['ni'][0] - J['head']['ni'][1]
            if B.get('b') and d is not None and B.get('p') and abs(d) >= 1:
                w = nib(t, J.get('fs') == '연결', B, FXT.get(c)); st['순이익 묶음'] += 1;
                w['i'] = sorted((x for x in w['i'] if abs(x[1] - x[2]) >= max(1, .1 * abs(d)) and signok(x)), key=lambda x: -abs(x[1] - x[2]))[:5]; st['순이익 항목'] += bool(w['i']); w['n'] = B.get('no'); w['p'] = B['p']; w.pop('all'); J['niw'] = w
        J = mend(J)
        J = samenum.walk(J)   # 보이는 값이 같은데 늘었다고 하는 말
        n = s[:i] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[i + e:]
        if n != s: open(f, 'w', encoding='utf8').write(n)
    print('어디서 움직였나', dict(st))
