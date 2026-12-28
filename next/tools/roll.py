#!/usr/bin/env python3
"""까닭을 못 찾은 잔액(public/bm 의 r 없는 줄)에 주석의 표로 증명되는 까닭을 붙인다. bigmove.py 다음에 돈다. AI 없음
['roll', [[쉬운 말, 표의 이름, 억]…]]  변동표: 기초(작년 말)와 기말(9월 말)이 그 줄과 같고, 사이의 칸을 모두 더하면 꼭 바뀐 금액일 때만
['part', 이름, 작년 말 억, 9월 말 억]  내역표: 줄을 모두 더하면 작년 말과 9월 말이 둘 다 그 줄과 같을 때만, 바뀐 폭의 절반이 넘는 한 줄
python3 -B tools/roll.py <보고서 폴더> [--count|--show N]"""
import glob, gzip, json, os, random, re, sys
H = os.path.dirname(os.path.abspath(__file__)); BM = H + '/../public/bm'; UN = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.}
def num(c):
    c = c.strip()
    if re.fullmatch(r'[-－–]?', c): return 0.
    m = re.fullmatch(r'([(△▲\-－−]?)\s*(\d[\d,]*(?:\.\d+)?)\s*\)?', c); return None if not m else (-1 if m[1] else 1) * float(m[2].replace(',', ''))
OP = re.compile(r'^(?:당기|당분기|분기|기|전기말?|연)?\s?초(?:\s?(?:잔액|장부|금액|순장부|가액)\S*)?$|^기초\S*|^전기말\S*$|^(?:Ⅰ|I)?\.? ?기초|기초 ?(?:금액|장부|잔액|순장부)|^20\d\d[.\-년 ]+0?1[.\-월 ]+0?1'); CL = re.compile(r'(?:분기|반기|기)\s?말|기말|^20\d\d[.\-년 ]+0?9[.\-월 ]+30'); NOP = re.compile(r'취득원가|누계|상각후|정부보조|합 ?계$|소 ?계$|기초|기말|^계$|총 ?계$')
BADN = re.compile(r'^(?:기타(?: ?(?:증감|변동|금융자산|비용|의? ?변동|증가|감소))?|합 ?계|소 ?계|계|총계|차감|\W*|현재가치할인차금|대손충당금|손실충당금|구 ?분|금 ?액|장부금액|유동|비유동)$|합계|소계|총장부|순장부|장부 ?금액|^\d')
clean = lambda n: re.sub(r'\s+', ' ', re.sub(r'\((?:\*|주)[^)]*\)|\[[^\]]*\]|\*+\d*|^\W*(?:\d{1,2}[.)]|[가-하][.)]|[①-⑳])\s*', '', n)).strip(' :,·-')
# 까닭이 되지 못하는 내역 이름(같은 말, 빌린 곳 이름, 나라, 줄여 적는 줄)
DROP = re.compile(r'미처분|미처리|이월이익|처분전|^이익잉여금|순이익|순손실|액면|권면|명목|총 ?액|총금액|금액\)?$|가액$|취득원가|발행총|^발행|발행$|^(?:취득|상환|증가|전환|당기|기초|원화|KRW|EUR|USD)(?!사채|상환)|현재가치|유동성? ?대체|유동성 ?분류|차감|조정$|가산|채권액|금리|금융채|SOFR|MOR|%|은행|자금|비금융|일시상환|유동항목|^변동|현금흐름|차입(?:금|급)?(?:\(.*\))? ?(?:합 ?)?계?$|일반차입|대손|충당금$|누계액|누적|특수관계|^개인$|^한국$|대한민국|^국내|^미국|^인도|소비자|업$|업\(|부문|^당기손익-공정가치 측정$|만기|인식|^채권$|원가대체|수익확보|손익|전입|보전')
# 변동표의 칸 이름 → 쉬운 말 (늘 때, 줄 때). 여기에 없는 이름은 까닭으로 쓰지 않는다
SAY = [(r'^발행, 공정', '새로 발행한 것', None), (r'상환전환우선주 상환|^(?:전환사채의 )?상환\(매도청구권', None, '갚거나 돌려준 것'), (r'금융자산처분$', None, '판 것'), (r'^대체, 차입금', None, '다른 칸으로 옮긴 것'), (r'전환권 대가|재평가잉여금의 변동', None, None), (r'^(?!.*처분).*(?:순이익|순손익|순손실)', '순이익', '순손실'), (r'^(?:자본잉여금|주식발행초과금).*(?:전입|이입|대체|보전)', '자본잉여금이나 주식발행초과금에서 옮긴 것', '이익잉여금으로 옮기거나 쌓인 손실을 메운 것'), (r'확정급여|재측정|보험수리', '퇴직금 빚을 다시 셈한 것', 0), (r'연결 ?(?:대상)? ?범위|종속기업 ?변동', '연결로 묶는 회사가 바뀐 것', 0), (r'사업결합을 통한 취득 이외의', '새로 산 것', None), (r'사업 ?결합|사업양수', '다른 회사나 사업을 사들인 것', '다른 회사나 사업을 사들인 것'), (r'사업양도', None, '사업을 넘긴 것'), (r'매각예정', '팔려고 따로 떼어 둔 것', 0),
  (r'결손금.*(?:보전|처리)', '쌓인 손실을 메운 것', 0), (r'이익잉여금.*(?:전입|대체)', '이익잉여금으로 옮긴 것', 0), (r'무상감자', '무상감자', 0), (r'유상증자', '새 주식을 판 것(유상증자)', None), (r'무상증자', '무상증자', 0), (r'자기주식 ?의? ?소각', '자기주식을 없앤 것', 0), (r'배당', None, '배당'), (r'주식(?:매수)?선택권.*행사', '스톡옵션이 쓰인 것', 0),
  (r'유동성 ?대체', '1년 안에 갚을 빚이라 자리를 옮긴 것', 0), (r'(?:전환|교환)사채의? ?(?:발행)', '새로 발행한 것', None), (r'(?:전환|교환)사채의? ?상환$', None, '갚거나 돌려준 것'), (r'잉여금 ?처분|비현금', None, None), (r'(?:의|및) ?매입$', '새로 산 것', None), (r'전환|교환|행사', '빚이나 우선주가 주식으로 바뀐 것', 0), (r'^재평가', '땅이나 건물의 값을 다시 매긴 것', 0), (r'손상', None, '값어치가 떨어져 깎은 것'), (r'상각', None, '해마다 나눠 비용으로 적는 돈(상각)'), (r'지분법', '투자한 회사 이익에서 이 회사 몫', '투자한 회사 손실에서 이 회사 몫'),
  (r'환율|외환|외화환산', '환율이 바뀐 것', 0), (r'평가|공정가치', '값을 다시 매긴 것(평가)', 0), (r'리스|사용권자산의? ?추가|신규 ?계약|계약발생', '새로 빌려 쓰기로 한 것(리스)', None), (r'취득.*처분', None, None), (r'취득|매입|자본적지출', '새로 산 것', None), (r'처분 및 상환|상환|중도상환', None, '갚거나 돌려준 것'), (r'처분', None, '판 것'),
  (r'재무|현금 ?(?:흐름|유입)|차입', '돈을 새로 빌린 것', '빌린 돈을 갚은 것'), (r'^(?!.*발행초과).*발행', '새로 발행한 것', None), (r'대체|재분류', '다른 칸에서 옮겨 온 것', '다른 칸으로 옮긴 것')]
def plain(n, x, name):
    n = re.sub(r'(?<=^[가-힣]) (?=[가-힣]$)', '', n)
    for p, up, dn in SAY:
        if re.search(p, n):
            z = up if x > 0 or dn == 0 else dn
            if z == '이익잉여금으로 옮긴 것' and x > 0 and '이익잉여금' in name: return '다른 자본에서 옮겨 온 것'
            if z and '주식으로 바뀐' in z and x > 0 and re.search('부채|차입|사채', name): return None
            if z and '빌린' in z and '돈' in z and not re.search('차입|사채|부채', name): return None
            if z and '새로 산' in z and re.search('부채|차입|사채|잉여금|자본', name): return None
            return z
    return None
core = lambda n: re.sub(r'비?유동성?|[단장]기|금융|상품|기타의?|\W', '', n)  # 줄 이름과 같은 말이면 까닭이 아님(지니너스 유동파생상품부채 = 유동파생금융부채)
KIN = '관계기업|종속기업|공동기업|지분법'
def which(c, name):
    """이름 칸이 여럿인 줄에서 무엇의 이름을 부를지: 관계기업은 회사 이름(첫 칸, 뒤 칸은 나라와 하는 일), 청구권과 옵션은 권리 이름(첫 칸), 나머지는 숫자에 가장 가까운 칸"""
    c = [re.sub(r'(?<=[가-힣]) (?=[가-힣](?: |$|\())', '', z) if re.match(r'[가-힣](?: [가-힣])+(?: |$|\()', z) else z for z in c]  # '상 품'처럼 띄어 쓴 이름. 못 알아보면 앞 칸의 사업부문을 부른다(미래반도체 '전사')
    T = [z for z in c if re.search('[가-힣A-Za-z]{2}', z)]
    return '' if not T else T[0] if re.search(KIN, name) or re.search('청구권|옵션', T[0]) else T[-1]
def tables(L):
    i = 0; u = None
    while i < len(L):
        if L[i].startswith('#'): u = None
        m = re.findall(r'단위\s*[:：]?\s*[^)\n|]{0,8}?(백만원|천원|억원|원)', L[i])
        if m: u = UN[m[-1]]
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]:
            m = re.findall(r'단위\s*[:：]?\s*[^)\n|]{0,8}?(백만원|천원|억원|원)', L[j])
            if m: u = UN[m[-1]]
            j += 1
        yield i, [[c.strip() for c in l.split('|')] for l in L[i:j]], u; i = j
TOT = re.compile(r'총 ?포괄|합 ?계|총계|총액|거래 ?총|자본 ?(?:의)? ?(?:증가|증감|변동)|소유주와의|소 ?계|^기타포괄손익$|^포괄손익$')
def solve(A, a, b, name, eq=0):
    """A: 표들. a 작년 말, b 9월 말 (억)"""
    D = b - a; best = alt = None
    for i, T, u in A:
        if not u: continue
        q = lambda x, y: abs(x * u - y) <= max(1.6 * u, 1e-6)
        R = []
        for r in T:
            v = [num(c) for c in r]; f = next((k for k, x in enumerate(v) if x is not None and re.search(r'\d', r[k])), None); R.append((r, v, f))
        # 가로: 기초 | 취득 | … | 기말 이 머리에 있고 한 줄이 그 줄과 같음
        for h, (r, v, f) in enumerate(R):
            if f is not None and any(re.search(r'\d,\d', c) for c in r): continue
            o = next((k for k, c in enumerate(r) if OP.search(c)), None); e = next((k for k in range(len(r) - 1, -1, -1) if CL.search(r[k]) and not OP.search(r[k])), None)
            if o is None or e is None or e - o < 2: continue
            lab = r[o:e + 1]; w = len(lab)
            for r2, v2, f2 in R[h + 1:h + 60]:
                if len(v2) < w: continue
                z = v2[-(len(r) - o):] if len(r) - o <= len(v2) else v2; z = z[:w]
                if None in z or not q(z[0], a) or not q(z[-1], b): continue
                if abs(sum(z[1:-1]) - (z[-1] - z[0])) <= 2.1 * w: 
                    P = [(clean(n), x * u) for n, x in zip(lab[1:-1], z[1:-1])]; best = best or ('roll', P)
        # 세로: 기초 줄부터 기말 줄까지 한 칸을 따라 내려감
        for h, (r, v, f) in enumerate(R):
            if f is None or not OP.search(clean(r[0])): continue
            for k in range(1, len(v)):
                if v[k] is None or not q(v[k], a): continue
                s = v[k]; P = []
                for r2, v2, f2 in R[h + 1:h + 40]:
                    kk = k - len(r) + len(r2)
                    if not 0 < kk < len(v2) or v2[kk] is None: 
                        if f2 is None: continue
                        break
                    if CL.search(r2[0]) and q(v2[kk], b):
                        if abs(s - v2[kk]) <= 2.1 * (len(P) + 2) and P: best = best or ('roll', P)
                        break
                    if eq and TOT.search(r2[0]): continue
                    s += v2[kk]; P.append((clean(next((c for c in r2[:kk] if re.search('[가-힣A-Za-z]{2}', c)), '')), v2[kk] * u))
        # 내역: 합계 줄의 두 칸이 9월 말, 작년 말
        for h, (r, v, f) in enumerate(R):
            if f is None: continue
            C = [k for k in range(len(v)) if v[k] is not None and q(v[k], b)]; E = [k for k in range(len(v)) if v[k] is not None and q(v[k], a)]
            for k in C:
                for m in E:
                    if k == m or m < k: continue
                    sb = sa = 0; P = []
                    for g in range(h - 1, max(-1, h - 30), -1):
                        r2, v2, f2 = R[g]; kk, mm = k - len(r) + len(r2), m - len(r) + len(r2)
                        if f2 is None or not (0 < kk < len(v2) and 0 < mm < len(v2)) or v2[kk] is None or v2[mm] is None or OP.search(clean(r2[0])): break  # 기초 줄이 있으면 내역표가 아니라 변동표(테라젠이텍스 매각예정: 평가손실을 '줄어든 항목'으로 말하던 것)
                        sb += v2[kk]; sa += v2[mm]; P.append((clean(which(r2[:min(kk, mm)], name)), v2[mm] * u, v2[kk] * u))
                        if len(P) >= 2 and abs(sb - v[k]) <= 1.1 * len(P) + 1 and abs(sa - v[m]) <= 1.1 * len(P) + 1:
                            U9 = g - 1  # 더한 줄 바로 위에 기초 줄이 있으면(기초가 0) 역시 변동표(그래피 '사업결합')
                            if U9 >= 0 and (OP.search(clean(R[U9][0][0])) or R[U9][2] is not None and OP.search(clean(which(R[U9][0], name)))): break
                            X = max(P, key=lambda p: (p[2] - p[1]) * (1 if D > 0 else -1))
                            if (X[2] - X[1]) * D > 0 and abs(X[2] - X[1]) >= .5 * abs(D) and max(abs(X[1]), abs(X[2])) <= 1.1 * max(abs(a), abs(b)) and not BADN.search(X[0]) and not DROP.search(X[0]) and 2 <= len(X[0]) <= 30 and re.sub(r'\W', '', X[0]) not in re.sub(r'\W', '', name) and core(X[0]) != core(name) and not (re.fullmatch('(?:일반 ?)?(?:수취)?채권|외상매출금|고객과의 계약에서 생긴 매출채권', X[0]) and re.fullmatch(r'\W*(?:유동 ?|단기)?매출채권', name)):
                                if re.search(KIN, name) or any(re.fullmatch('(?:합|총|소) ?계|전체', clean(R[y][0][0])) for y in range(g, h)): alt = alt or ['part', X[0], round(X[1], 2), round(X[2], 2)]; break  # 관계기업은 '판 것, 산 것'이 회사 이름보다 까닭에 가까워 변동표를 먼저 본다. 사업부문별 표의 '합계' 묶음도 더 잘게 나눈 표가 뒤에 있으면 그것을(한화갤러리아 '용지')
                                return ['part', X[0], round(X[1], 2), round(X[2], 2)]
                            break
        if best: break
    if best:
        W = {}
        for n, x in best[1]: W[n] = W.get(n, 0) + x
        S = sorted(((n, x) for n, x in W.items() if x * D > 0 and not BADN.search(n) and not NOP.search(n) and 2 <= len(n) <= 24 and abs(x) >= .2 * abs(D)), key=lambda z: -abs(z[1])); G = [(n, x) for n, x in W.items() if x * D > 0]
        if S and abs(S[0][1]) >= .5 * abs(D) and abs(S[0][1]) >= max(abs(x) for _, x in G) - 1e-9:
            Z = [(plain(n, x, name), n, round(x, 2)) for n, x in S[:2]]
            if Z[0][0]: return ['roll', [list(z) for z in Z if z[0] and (z is Z[0] or z[0] != Z[0][0])]]
    return alt
def main():
    F = next((a for a in sys.argv[1:] if not a.startswith('-') and not a.isdigit()), '/tmp/ai30/g/fil'); cnt = '--count' in sys.argv; n = {'roll': 0, 'part': 0}; none = 0; ex = []
    for p in sorted(glob.glob(BM + '/*.js')):
        t = os.path.basename(p)[:6]; s = open(p, encoding='utf8').read(); x = s.index(']=') + 2; o, e = json.JSONDecoder().raw_decode(s[x:]); M = [m for m in o['m'] if m['z'] == 'bs' and (not m.get('r') or m['r'][0] in ('roll', 'part')) and m.get('a') is not None]
        if not M: continue
        try: L = gzip.open(f'{F}/{t}.txt.gz', 'rt', encoding='utf8', errors='ignore').read().split('\n')
        except OSError: continue
        A = EQ = None; hit = 0; u0 = None
        for m in M:
            m.pop('r', 0); c = [z.strip() for z in L[m['l']].split('|')]; V = [num(z) for z in c[1:]]; V = [z for z in V if z is not None]
            for j in range(m['l'], 0, -1):
                g = re.search(r'단위 ?: ?(천원|백만원|억원|원)', L[j])
                if g: u0 = UN[g[1]]; break
                if L[j].startswith('#'): break
            u0 = u0 or next((k for k in UN.values() if V and abs(V[0] * k - m['b']) <= .06), None)
            if len(V) < 2 or not u0 or abs(V[0] * u0 - m['b']) > .11: none += 1; continue
            if A is None:
                a0 = next((i for i, z in enumerate(L) if re.match(r'## [35]\. .*주석', z)), 0); e0 = next((i for i, z in enumerate(L) if i > 5 and z.startswith('=== ')), len(L)); A = list(tables(L[a0:e0]))
            r = solve(A, V[1] * u0, V[0] * u0, m['k'])
            if not r and re.search('잉여금|결손금|자본', m['k']):
                if EQ is None: h = [i for i, z in enumerate(L[:a0 + 1]) if re.match(r'#.*자본변동표', z)]; EQ = [x for i in h for x in tables(L[i:min(i + 90, len(L))]) if x[0] < 90]; EQ = [(i, T, w) for i, T, _ in EQ for w in UN.values()]
                r = solve(EQ, V[1] * u0, V[0] * u0, m['k'], 1)
            if r: m['r'] = r; n[r[0]] += 1; ex.append((t, m['k'], m['a'], m['b'], r)); hit = 1
            else: none += 1
        if not cnt: open(p, 'w', encoding='utf8').write(s[:x] + json.dumps(o, ensure_ascii=False, separators=(',', ':')) + s[x + e:])
    print('주석의 표로 증명한 까닭', n, '못 찾음', none)
    if '--show' in sys.argv: random.seed(int(sys.argv[-1])); [print(*z) for z in random.sample(ex, min(int(os.environ.get('N', 40)), len(ex)))]
if __name__ == '__main__': main()
