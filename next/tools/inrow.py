#!/usr/bin/env python3
"""순이익을 가장 크게 바꾼 것이 '기타손익, 금융손익'이라는 묶음까지만 알려진 회사에서, 그 속의 가장 큰 줄을 주석의 표에서 찾는다. AI 없음. public/jb/<종목>.js 의 niw.inr = [보고서 이름, 이번 억, 1년 전 억, '3' 석 달 또는 '9' 1~9월, [원문 줄]], niw.wy = [[줄 이름, 쉬운 말, 근거]] (tools/niwhy.txt)
proof.py 다음, 화면 글 묶음을 만든 뒤에 돈다
석 달: 표의 모든 줄을 더한 것이 그 묶음의 이번과 1년 전 둘 다와 맞을 때만. 1~9월: 석 달 칸이 없는 표에서 포괄손익계산서의 1~9월 묶음과 맞을 때만. 이익과 손실은 같은 것끼리 먼저 더한다(외환차익과 외환차손)
python3 -B tools/inrow.py <화면 글 묶음.gz> <보고서 폴더> [--count]"""
import gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); UN = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.}
def num(c):
    c = c.strip(); m = re.fullmatch(r'([(△▲\-－−]?)\s*(\d[\d,]*)\s*\)?', c)
    return 0. if re.fullmatch(r'[-－–]?', c) else None if not m else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
POS = re.compile(r'영업권|이익|수익|차익|환입|수입'); NEG = re.compile(r'손실|비용|차손|원가|전입|기부금|수수료|과징금|벌금|과태료|상각비|보상|추징'); TOT = re.compile(r'^(?:합 ?계|소 ?계|계|총계|순 ?금융.*|(?:기타|금융)(?:영업외)? ?(?:수익|비용|원가|손익|이익|손실)(?:\(.*)?(?: ?(?:합 ?계|소 ?계|계))?|.*(?:합 ?계|소 ?계))$')
BADT = re.compile(r'법인세비용|감가상각비$|급여|매출원가|범주|이자의 ?수취|퇴직')
def stem(n):
    z = re.sub(r'\((?:금융|기타)[^)]*\)|\(\*?\d*\)|\(주\d*\)|\s', '', n)
    if re.search('외환|외화|환산', z): return '환율'
    if re.search('파생|선도|스왑|선물|옵션|확정계약', z): return '파생상품'
    return re.sub(r'이익|손실|수익|비용|차익|차손|환입|전입액?', '', z)
def clusters(L):
    """(묶음 종류, 표) 를 절마다 모은다"""
    u = None; sec = ''; out = {}; i = 0
    while i < len(L):
        x = L[i]
        if x.startswith('#') or '|' not in x and re.match(r'\s*(?:\d+[.)]|\(\d+\)|[가-하][.)])', x): sec = x[:120]; u = None if x.startswith('#') else u
        g = re.findall(r'단위\s*[:：]?\s*[^)\n|]{0,6}?(백만원|천원|억원|원)', x); u = UN[g[-1]] if g else u
        if '|' not in x: 
            if len(x) < 60 and re.search('기타|금융|영업외', x): last = x
            i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]:
            g = re.findall(r'단위\s*[:：]?\s*[^)\n|]{0,6}?(백만원|천원|억원|원)', L[j]); u = UN[g[-1]] if g else u; j += 1
        C = [i] + [k for k in range(i + 1, j) if re.match(r'(?:당|전)(?:분기|기|반기)\S* ?\| ?\(단위', L[k])] + [j]
        for a, b in zip(C, C[1:]): out.setdefault(sec, []).append((a, [[c.strip() for c in l.split('|')] for l in L[a:b]], u))
        i = j
    return out
def rows(ts, per):
    """{이름: [이번, 1년 전]} 부호는 순이익에 준 몫. per '3' 이면 석 달 칸"""
    R = {}; prev = 0; side = 0
    for i, T, u in ts:
        if not u: return None
        head = ' '.join(' '.join(r) for r in T[:4] if sum(num(c) is not None and re.search(r'\d,\d', c) is not None for c in r) == 0); two = '누적' in head or '누계' in head
        if per == '3' and not two: return None
        if per == '9' and two: return None
        full = head.replace(' ', ''); only = '전분기' in full and '당분기' not in full; was = '당분기' in full and '전분기' not in full
        for r in T:
            v = [num(c) for c in r]; k = next((k for k in range(1, len(v)) if v[k] is not None and re.search(r'\d', r[k])), None); lab = re.sub(r'\s*:$|^\W+(?=[가-힣])|^[가-하\d][.)]\s*', '', next((c for c in reversed(r[:k or len(r)]) if re.search('[가-힣]', c)), ''))
            if re.search(r'(?:수익|이익)$', re.sub(r'\W', '', lab)) and TOT.match(lab): side = 1
            if re.search(r'(?:비용|원가|손실)$', re.sub(r'\W', '', lab)) and TOT.match(lab): side = -1
            if k is None or not lab or TOT.match(lab) or re.search('자본화|기술$', lab): continue
            w = [z for z in v[1:] if z is not None]; n = [z for z, c in zip(v[1:], r[1:]) if z is not None and c]
            if per == '3':
                if len(r) == 5 and len(w) == 4: a, b = w[0], w[2]
                elif len(n) == 4: a, b = n[0], n[2]
                elif len(n) == 2 and (only or was): a, b = (0, n[0]) if only else (n[0], 0)
                else: continue
            elif len(n) == 2 and not only and not was: a, b = n
            elif len(n) == 1 and (only or was): a, b = (0, n[0]) if only else (n[0], 0)
            else: continue
            s = -1 if NEG.search(lab) and not POS.search(re.sub('손실|비용', '', lab)) and not re.search('환입|환급', lab) else 1 if POS.search(lab) else side
            if re.search('손익', lab): s = 1
            if re.search('손실충당금환입|대손충당금환입|충당부채환입', re.sub(r'\s', '', lab)): s = 1
            if not s: return None
            z = R.setdefault((lab, s), [0, 0, [], 0]); q = ' | '.join(r)
            if q in z[2]: continue
            z[0] += s * a * u; z[1] += s * b * u; z[2].append(q)
    return R
def find(L, D, want, y9):
    out = None
    C = list(clusters(L).items()); C += [(x[0], x[1] + y[1]) for x, y in zip(C, C[1:]) if len(x[1]) + len(y[1]) < 9]
    for per in '39':
        A, B = D if per == '3' else y9 or (None, None)
        if A is None: continue
        for sec, ts in C:
            for g in ([ts] + [[t] for t in ts] if len(ts) < 14 else [[t] for t in ts] + [ts[k:k + 2] for k in range(len(ts) - 1)] + [ts[k:k + 4] for k in range(len(ts) - 3)]):
                if any(BADT.search(re.sub(r'\s', '', r[0])) for _, T, _ in g for r in T): continue
                R = rows(g, per)
                if not R or len(R) < 2: continue
                sa, sb = sum(z[0] for z in R.values()), sum(z[1] for z in R.values()); tol = max(.15, .02 * max(abs(A), abs(B)))
                if abs(sa - A) > tol or abs(sb - B) > tol: continue
                S = {}
                for (n, s), z in R.items(): q = S.setdefault(stem(n), [0, 0, [], []]); q[0] += z[0]; q[1] += z[1]; q[2] += z[2]; q[3].append((abs(z[0] - z[1]), n))
                if '환율' in S and '파생상품' in S and (S['환율'][0] - S['환율'][1]) * (S['파생상품'][0] - S['파생상품'][1]) < 0: x = S.pop('파생상품'); y = S.pop('환율'); S['환율과 파생상품'] = [x[0] + y[0], x[1] + y[1], x[2] + y[2], x[3] + y[3]]
                T = A - B; k, z = max(S.items(), key=lambda p: (p[1][0] - p[1][1]) * (1 if T > 0 else -1)); d = z[0] - z[1]
                if d * T <= 0 or abs(d) < .5 * abs(T): return ('작음', k, round(d, 1), round(T, 1))
                nm = k if k in ('환율', '파생상품', '환율과 파생상품') else max(z[3])[1] if len(z[3]) == 1 else re.sub(r'이익|수익', '손익', max(z[3])[1]) if not re.search('손실|비용', max(z[3])[1]) else re.sub('손실|비용', '손익', max(z[3])[1])
                return [re.sub(r'\((?:금융|기타)[^)]*\)|\(\*?\d*\)|\(주\d*\)', '', nm).strip(), round(z[0], 2), round(z[1], 2), per, z[2][:4]]
    return out
def nine(L, want):
    """포괄손익계산서의 1~9월 기타손익, 금융손익 (수익 − 비용)"""
    s = [0, 0]; n = 0; i0 = next((i for i, x in enumerate(L) if re.match(r'##.*손익계산서', x)), None)
    if i0 is None: return None
    u = None
    for x in L[i0:i0 + 60]:
        g = re.search(r'단위\s*[:：]?\s*(백만원|천원|억원|원)', x); u = UN[g[1]] if g else u
        if '|' not in x: continue
        c = x.split('|'); a = re.sub(r'^[^가-힣]*|\(.*|\s', '', c[0]); v = [num(z) for z in c[1:]]; m = re.fullmatch(('기타' if want == '기타손익' else '금융') + r'(?:영업외)?(수익|이익|비용|원가|손실)', a)
        if m and len(v) >= 4 and None not in v[:4] and u: q = 1 if m[1] in ('수익', '이익') else -1; s[0] += q * v[1] * u; s[1] += q * v[3] * u; n += 1
    return s if n == 2 else None
RARE = re.compile(r'처분|손상|소송|염가매수|영업권|채무면제|채무조정|보험차익|보험금|위약|배상|합의|과징|추징|사채상환|상환손실|상환이익|지배력')
def norare(L, A, B, v):
    """기타손익 표의 줄을 모두 더해 이번과 1년 전이 맞고, 그 표와 금융손익 표에 어쩌다 한 번 있는 항목이 순이익의 5%(적어도 1억) 넘는 것이 없으면 1. 표를 못 맞추면 0"""
    top = max(1., v * .05); hit = 0; C = list(clusters(L).items()); C += [(x[0], x[1] + y[1]) for x, y in zip(C, C[1:]) if len(x[1]) + len(y[1]) < 9]
    for sec, ts in C:
        for g in ([ts] + [[t] for t in ts] if len(ts) < 14 else [[t] for t in ts] + [ts[k:k + 2] for k in range(len(ts) - 1)] + [ts[k:k + 4] for k in range(len(ts) - 3)]):
            if any(BADT.search(re.sub(r'\s', '', r[0])) for _, T, _ in g for r in T): continue
            R = rows(g, '3')
            if not R or len(R) < 2: continue
            sa, sb = sum(z[0] for z in R.values()), sum(z[1] for z in R.values()); tol = max(.15, .02 * max(abs(A), abs(B)))
            if abs(sa - A) <= tol and abs(sb - B) <= tol and (abs(A) > .3 or abs(B) > .3): hit = 1
            if (hit or re.search('사채상환', ' '.join(n for n, _ in R))) and any(RARE.search(re.sub(r'\s', '', n)) and abs(z[0]) >= top for (n, _), z in R.items()): return 0
            if hit and abs(sa - A) <= tol and any(re.fullmatch(r'기타.{0,8}', re.sub(r'\s', '', n)) and abs(z[0]) >= top for (n, _), z in R.items()): return 0
    return hit
def why(F):
    """tools/niwhy.txt: 근거가 보고서에 글자 그대로 있고, 문장의 억 원이 근거의 숫자를 반올림한 것일 때만"""
    out = {}; bad = 0
    for l in open(H + '/niwhy.txt', encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        t, k, say, q = l.rstrip('\n').split('|', 3); z = re.sub(r'\s', '', gzip.open(f'{F}/{t}.txt.gz', 'rt', encoding='utf8', errors='ignore').read()); V = [int(re.sub(r'\D', '', x)) * u for x, m in re.findall(r'(\d[\d,]*)\s*(백만원|천원)?', q) for u in ([UN[m]] if m else [1e-5])]
        if re.sub(r'\s', '', q) not in z or any(not any(round(v) == int(x.replace(',', '')) for v in V) for x in re.findall(r'([\d,]+)억', say)): bad += 1; print('근거가 안 맞음', t, say); continue
        out.setdefault(t, []).append([k, say, q])
    return out, bad
def main():
    W, F = [a for a in sys.argv[1:] if not a.startswith('-')][:2]; WY, bad = why(F); n = [0, 0, 0, 0]
    for l in gzip.open(W, 'rt', encoding='utf8'):
        o = json.loads(l); N = o.get('ni') or {}; t = o['t']; p = f'{H}/../public/jb/{t}.js'
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); i = s.find(']='); J, e = json.JSONDecoder().raw_decode(s[i + 2:]) if i > 0 else (None, 0); w = (J or {}).get('niw')
        if not w: continue
        old = (w.pop('inr', None), w.pop('wy', None), w.pop('n1', None)); r = None; G = {g[0]: g for g in w.get('g') or []}.get('기타손익'); v = abs(o.get('n9') or 0)
        if N.get('k') == 'grp' and N['raw'] in ('기타손익', '금융손익'):
            if '어느 줄 때문인지는' in o['ov'] or old[0] or '그 속에서는' in o['ov']:
                L = gzip.open(f'{F}/{t}.txt.gz', 'rt', encoding='utf8', errors='ignore').read().split('\n')
                a0 = next((i for i, z in enumerate(L) if re.match(r'## [35]\. .*주석', z)), 0); e0 = next((i for i, z in enumerate(L) if i > a0 + 5 and re.match(r'## 4\. ?재무제표|## 4-1', z)), len(L)); r = find(L[a0:e0], (N['a'], N['b']), N['raw'], nine(L, N['raw']))
                if isinstance(r, list) and r[3] == '9' and ((r[1] - r[2]) * N['d'] <= 0 or abs(r[1] - r[2]) < .35 * abs(N['d'])): r = None
                n[0 if isinstance(r, list) else 1] += 1
        if isinstance(r, list): w['inr'] = r
        if G and v >= 3 and G[1] is not None and G[2] is not None:
            L = gzip.open(f'{F}/{t}.txt.gz', 'rt', encoding='utf8', errors='ignore').read().split('\n'); a0 = next((i for i, z in enumerate(L) if re.match(r'## [35]\. .*주석', z)), 0); e0 = next((i for i, z in enumerate(L) if i > a0 + 5 and re.match(r'## 4\. ?재무제표|## 4-1', z)), len(L))
            if norare(L[a0:e0], G[1], G[2], v): w['n1'] = 1; n[3] += 1
        if t in WY: w['wy'] = WY[t]; n[2] += 1
        if (w.get('inr'), w.get('wy'), w.get('n1')) != old and '--count' not in sys.argv: open(p, 'w', encoding='utf8').write(s[:i + 2] + json.dumps(J, ensure_ascii=False, separators=(',', ':')) + s[i + 2 + e:])
    print('묶음 속의 가장 큰 줄을 찾음', n[0], '못 찾음', n[1], '다른 주석의 까닭', n[2], '한 번뿐인 큰 항목이 없음', n[3], '근거가 안 맞음', bad)
if __name__ == '__main__': main()
