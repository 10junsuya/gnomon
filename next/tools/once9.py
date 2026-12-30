#!/usr/bin/env python3
"""한 번뿐인 돈: 3분기보고서의 기타수익·기타비용 주석(3개월 칸)과 현금흐름표의 조정 줄(1~9월)에서 직접 읽는다 → src/once9.json. 개요가 다른 자료로 답하지 못할 때 쓴다(src/over2.js onceSay). AI 없음
{종목: {q: [[줄 이름, 석 달 값(억, 이익 +, 손실 −)]], y: [[줄 이름, 1~9월 값]], m: 1 (석 달 기타수익과 기타비용 표가 모두 합계와 맞고 그런 줄이 없음), n: 1 (1~9월 조정 줄을 모두 더해 합계와 맞고 그런 줄이 0.5억이 안 됨), l: [줄 번호…]}}
- 연결 재무제표가 있는 회사는 연결 주석만. 단위는 같은 묶음 안에 적힌 것만. 단위가 없으면 읽지 않는다
- 석 달 값은 머리글에 '3개월'과 '누적'이 적힌 표에서만. 없으면 1~9월 값만 말하고 석 달이라고 하지 않는다
- 해마다 있는 것(재고 평가, 매출채권 대손, 금융자산 평가와 처분, 사용권자산 해지, 퇴직급여)은 세지 않는다
python3 -B tools/once9.py <보고서 폴더>   시험: python3 -B tools/once9.py --test"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sq = lambda s: re.sub(r'\s+', '', s or '')
U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0}; UN = re.compile(r'단위\s*[:：]?\s*(백만|천|억)?\s*원')
RARE = re.compile(r'(?:유형|무형|투자부동산|매각예정|종속|관계|공동|지분법|사업|영업권|비유동|리스|생물|토지|건물).*(?:처분|매각|손상)|(?:처분|손상차손).*(?:유형|무형|투자부동산|종속|관계기업|영업권)|채무(?:면제|조정|재조정)|출자전환|염가매수|소송|배상|과징금|벌금|재해|화재|보험(?:차익|금수익|금수입)|위약|해약|구조조정|희망퇴직|명예퇴직|사업양도')
SIDE = re.compile(r'이익|손실|손상|차익|차손|면제|조정|배상|환입|전입|과징금|벌금|위약|퇴직금|염가|손실|재해|보험금')
NOT = re.compile(r'중단영업|이익\(손실\)|손실\(이익\)|손익|성격별|사용권|미처분|이익잉여금|기타포괄|자기주식|재고|대손|매출채권|금융자산|현금의|유입|유출|상각비|취득|수취|지급|증가|감소|자산부채|채권의|부채의|미지급|미수|세액|법인세|주당|평가')
LOSS = re.compile(r'손실|손상|비용|배상|과징금|벌금|전입|차손|명예퇴직|희망퇴직|위약금$'); GAIN = re.compile(r'이익|환입|수익|차익')
def num(z):
    z = z.strip().replace('원', ''); t = re.sub(r'[,\s()△▲−-]', '', z)
    if t == '' and re.fullmatch(r'[-−\s]*', z): return 0.0 if z else None
    return (-1 if re.match(r'\(|△|▲|−|-', z) else 1) * float(t) if re.fullmatch(r'\d+(?:\.\d+)?', t) else None
def nm(s): return re.sub(r'\s*(?:조정|의 조정|에 대한 조정|\(주\s?\d*\)|\(\*?\d*\)|\*\d*)\s*$', '', re.sub(r'^\s*(?:[-·ㆍ]|\(?\d+\)?[.)]|[가-하][.)])\s*', '', s)).strip()
def tables(x):
    """[(줄 번호, 묶음 이름, 연결인가, 단위, 머리글, [[이름, 값…]], 앞 글)]"""
    out, h, con, u, T, head, pre, start, seen = [], '', 0, None, [], [], '', 0, 0
    def flush():
        nonlocal T, head
        if len(T) >= 2 and u: out.append((start, h, con, u, ' '.join(head), T, pre))
        T, head = [], []
    for k, l in enumerate(x.split('\n')):
        if l.startswith('## '): flush(); h = l; con = 1 if '연결' in l else 0; u = None; pre = ''; continue
        if '단위' in l and (m := UN.search(l)): flush() if T else 0; u = U[(m[1] or '') + '원']
        if ' | ' not in l:
            flush(); pre = (pre + ' ' + l)[-160:]; continue
        c = [z.strip() for z in l.split('|')]; v = [num(z) for z in c[1:]]; name = c[0]
        if any(z is None and w for z, w in zip(v, c[1:])):   # 앞에 이름 칸이 둘인 줄 (기타이익 | 임대료수익 | 166,199)
            q = next((q for q in range(len(c)) if all(num(z) is not None or not z for z in c[q + 1:]) and any(num(z) is not None for z in c[q + 1:])), None)
            if q is None or not c[q] or q > 3: 
                if T and not re.search(r'3개월|누적|당분기|전분기|당기|전기|장부금액|공시금액|구\s*분', l): continue
                if T: flush()
                head.append(l); head = head[-6:]; continue
            name, v = c[q], [num(z) for z in c[q + 1:]]
        if not any(z is not None for z in v) and re.search(r'구\s*분|당분기|전분기|3개월|누적|제\s?\d+', l): 
            if T: flush()
            head.append(l); head = head[-6:]; continue
        if not T: start = k
        T.append([nm(name), [z for z in v], k])
    flush(); return out
def sign(n): return -1 if re.search('손상차손', n) and '환입' in n and not re.search('손상차손 ?환입', n) else -1 if LOSS.search(sq(n)) and not re.search('환입', n) and not (GAIN.search(sq(n)) and not re.search('손실', n)) else 1
SON = re.compile(r'손익|이익\(손실\)|손실\(이익\)')
def rare2(n):
    """'유형자산처분손익'처럼 이름만으로 부호를 모르는 줄. 현금흐름표에서는 이익을 빼므로 거기 적힌 부호의 반대가 손익이다"""
    s = sq(re.sub(r'\(주[^)]*\)', '', n)); return bool(SON.search(s)) and bool(RARE.search(s)) and not re.search(NOT.pattern.replace(r'중단영업|이익\(손실\)|손실\(이익\)|손익|', '중단영업|'), s)
def rare(n): s = sq(re.sub(r'\([^)]*\)', '', n)); return bool(RARE.search(s)) and bool(SIDE.search(s)) and not NOT.search(sq(n))
def summed(R, o):
    """표의 석 달 칸을 더하면 합계 줄과 맞나 → 맞은 구간의 줄 번호들"""
    ok, a = set(), 0
    for i, (n, v, k) in enumerate(R):
        if len(v) not in (2, 4) or all(z is None for z in v): a = i + 1; continue
        if re.search(r'^(?:합계|계|소계|총계|총합계)$|합계$|소계$', sq(n)) and v[o] is not None:
            if i > a and abs(sum((r[1][o] or 0) for r in R[a:i]) - v[o]) <= max(2, abs(v[o]) * 1e-4): ok |= {r[2] for r in R[a:i]}
            a = i + 1
    for i, (n, v, k) in enumerate(R):   # 합계가 맨 앞에 오는 표 (현대글로비스 기타이익)
        if v and len(v) in (2, 4) and v[o]:
            t = 0
            for j in range(i + 1, len(R)):
                w = R[j][1]; t += (w[o] if len(w) in (2, 4) and w[o] is not None else 0)
                if j - i >= 3 and abs(t - v[o]) <= max(2, abs(v[o]) * 1e-6): ok |= {r[2] for r in R[i + 1:j + 1]}; break
    return ok
def order(head):
    """머리글이 '3개월 | 누적 | 3개월 | 누적'인가 → 석 달 칸의 자리"""
    z = re.findall(r'3개월|누적', head)[-4:]; return 0 if z[:2] == ['3개월', '누적'] and len(z) in (2, 4) else 1 if z[:2] == ['누적', '3개월'] else None
def adds(R, need):
    """조정 줄들을 모두 더한 것이 합계와 맞는 구간 안에 need 줄이 다 들어 있나"""
    V = [r[1][0] or 0 for r in R]; n = len(V); D = next((k for k, r in enumerate(R) if re.search('감가상각', sq(r[0]))), None)
    if D is None: return False
    for i in range(n):
        for step in (1, -1):
            s = 0; k = i + step; c = 0
            while 0 <= k < n:
                s += V[k]; c += 1
                if c >= 5 and abs(V[i]) > 0 and abs(s - V[i]) <= max(2, abs(V[i]) * 1e-6) and min(i, k) <= D <= max(i, k): return all(min(i, k) <= z <= max(i, k) for z in need)
                k += step
    return False
MIX = re.compile(r'손상차손(?:및|과|\(|,|/)+환입')   # '손상차손및환입': 이름만으로는 손실인지 되돌린 것인지 모른다. 현금흐름표의 더하고 빼는 부호로만 정한다 (NAVER)
def one(x):
    x = re.split(r'\n(?==== )', x)[0]   # 한 파일 뒤에 붙은 다른 보고서(2025년 사업보고서)는 읽지 않는다 (NAVER 4,241억, 412억)
    T = tables(x); con = any(t[2] and re.search('손익계산서|재무상태표', t[1]) for t in T) or '연결재무제표 주석' in x
    q2, y2, side = {}, {}, [0, 0]; T = [t for t in T if (t[2] if con else not t[2]) and not re.search(r'요약|배당|주식|감사|계열|부문', t[1])]; q, y, L, none = {}, {}, [], 0; ago = {}
    for st, h, _, u, head, R, pre in T:   # 1년 전 같은 석 달 (따로 적힌 전분기 표)
        o = order(head)
        if o is None or not (re.search(r'전분기|전기|전반기', pre[-60:]) and not re.search(r'당분기|당기|당반기', pre[-60:]) or re.match(r'\s*전(?:분기|기)\b', head) and '당' not in head): continue
        for n, v, k in R:
            if len(v) in (2, 4) and v[o] is not None: ago.setdefault(sq(n), abs(v[o]) * u)
    for st, h, _, u, head, R, pre in T:
        if re.search(r'전분기|전기|전반기', pre[-60:]) and not re.search(r'당분기|당기|당반기', pre[-60:]) or re.match(r'\s*전(?:분기|기)\b', head) and '당' not in head: continue
        o = order(head)
        if o is not None:
            S = summed(R, o)
            if S and any(k in S and re.search('잡이익|잡수익|기타(?:의)?(?:영업외)?(?:수익|이익)', sq(n)) for n, v, k in R): side[0] = 1
            if S and any(k in S and re.search('잡손실|기부금|기타(?:의)?(?:영업외)?(?:비용|손실)', sq(n)) for n, v, k in R): side[1] = 1
            for n, v, k in R:
                if len(v) == 4 and v[o + 2 if o < 2 else o] is not None and v[o] is not None and sq(n) not in ago and v[o + 2] != v[o]: ago[sq(n)] = abs(v[o + 2]) * u
                if rare2(n) and len(v) in (2, 4) and v[o] is not None and n not in q2: q2[n] = [v[o] * u, (v[1 - o] or 0) * u]; L.append(k)
                if rare(n) and not MIX.search(sq(n)) and len(v) in (2, 4) and v[o] is not None and n not in q: q[n] = [round(sign(n) * v[o] * u, 3), round(sign(n) * (v[1 - o] or 0) * u, 3), k in S]; L.append(k)
        elif any(re.search('감가상각비', sq(r[0])) for r in R) and any(re.search('이자(?:비용|수익)', sq(r[0])) for r in R) and len(R) >= 6 and not re.search('성격', h + pre) and all(len(r[1]) in (1, 2) for r in R if any(z is not None for z in r[1])) and (len(R[0][1]) == 2 or re.search('당분기|당기|현금흐름표', head + pre + h)):
            if none or y: continue
            hit = [(i, r) for i, r in enumerate(R) if (rare(r[0]) or rare2(r[0])) and r[1] and r[1][0]]
            for _, (n, v, k) in hit:
                if rare2(n): y2[n] = -v[0] * u; L.append(k)
            for _, (n, v, k) in hit:
                if not rare2(n): y[n] = [round((-v[0] if MIX.search(sq(n)) else sign(n) * abs(v[0])) * u, 3)]; L.append(k)
            if all(abs(r[1][0] * u) < .5 for _, r in hit) and adds(R, [i for i, _ in hit]): none = 1; L.append(st)
    # 석 달 값은 증명된 것만: 누적이 현금흐름표의 같은 줄과 같거나, 표를 더하면 합계와 맞을 때. 현금흐름표와 다르면 버린다(여러 표 가운데 다른 것을 읽었을 수 있다)
    Y9 = {sq(n): v[0] for n, v in y.items()}; q = {n: v for n, v in q.items() if (abs(abs(Y9[sq(n)]) - abs(v[1])) <= max(.02, abs(v[1]) * .01) if sq(n) in Y9 else v[2])}
    # 손익 이름: 현금흐름표의 부호로 이익인지 손실인지 정한다. 주석의 누적과 크기가 같을 때만 석 달 값을 쓴다
    for n, v in y2.items():
        y[n] = [round(v, 3)]; k = next((k for k in q2 if sq(k) == sq(n)), None)
        if k and abs(abs(q2[k][1]) - abs(v)) <= max(.02, abs(v) * .01) and abs(v) >= .02: g = 1 if q2[k][1] * v > 0 else -1; q[n] = [round(g * q2[k][0], 3), round(v, 3), True]
    o = {}
    # 1년 전 같은 석 달에도 비슷하게(절반에서 두 배) 난 것은 한 번뿐인 돈이 아니다 (웅진 상조 해약이익 58억, 1년 전 56억)
    same = {n: ago[sq(n)] for n, v in q.items() if abs(v[0]) >= .5 and .5 <= ago.get(sq(n), 0) / abs(v[0]) <= 2}
    kin = {re.sub(r'이익|손실', '', sq(n)) for n in same}; same.update({n: ago.get(sq(n), 0) for n in q if n not in same and ago.get(sq(n), 0) >= .5 and re.sub(r'이익|손실', '', sq(n)) in kin})
    if same: o['s'] = [[n, q[n][0], round(b, 3)] for n, b in same.items()]; y = {n: v for n, v in y.items() if sq(n) not in {sq(z) for z in same}}; q = {n: v for n, v in q.items() if n not in same}
    # 글로 적은 매각 이익: '…에 매각하였습니다. 총 매각이익은 274,089백만원이며' (GC녹십자 Curevo)
    for m in re.finditer(r'(?:매각|처분)(?:을 완료)?하(?:였|고|여)[^.|\n]{0,60}[.,]?[^.|\n]{0,40}?총 ?(?:매각|처분) ?(이익|손실)[은이] ?([\d,]+) ?(백만|천)? ?원', x):
        a = x.rfind('\n', 0, m.start()) + 1; l = x[a:x.find('\n', m.end())]; v = float(m[2].replace(',', '')) * {'백만': 1e-2, '천': 1e-5, None: 1e-8}[m[3]]
        if '전기' in l[:m.end() - a] and '당' not in l[:m.end() - a] or v < 5: continue
        o.setdefault('t', []).append([m[1], round(v, 2), x[:a].count('\n') + 1, re.sub(r'\s+', ' ', l)[:260]]); break
    if side == [1, 1] and not any(max(abs(v[0]), abs(v[1])) >= .5 for v in q.values()) and not any(abs(v[0]) >= .5 for v in q2.values()): o['m'] = 1
    if any(max(abs(v[0]), abs(v[1])) >= .5 for v in q.values()): o['q'] = [[n, v[0], v[1]] for n, v in q.items() if max(abs(v[0]), abs(v[1])) >= .5]
    if any(abs(v[0]) >= .5 for v in y.values()): o['y'] = [[n, v[0]] for n, v in y.items() if abs(v[0]) >= .5]
    if none and not any(abs(v[1]) >= .5 or abs(v[0]) >= .5 for v in q.values()): o['n'] = 1
    if o: o['l'] = sorted(set(z + 1 for z in L))[:6]
    return o
def test():
    a = '## 2-2. 연결 포괄손익계산서\n(단위 : 원)\n매출 | 1 | 2\n원가 | 1 | 2\n## 3. 연결재무제표 주석\n(단위 : 천원)\n구 분 | 당분기 | 전분기\n3개월 | 누적 | 3개월 | 누적\n기타수익 | | | |\n유형자산처분이익 | 344,780 | 2,203,368 | 1 | 2\n사용권자산처분이익 | 900,000 | 1 | 1 | 1\n'
    b = '## 4-4. 현금흐름표\n(단위 : 원)\n조정 | 2,100,000,000 | 5\n감가상각비 | 1,000,000,000 | 1\n이자비용 | 500,000,000 | 1\n유형자산처분이익 | (300,000,000) | 1\n퇴직급여 | 400,000,000 | 1\n주식보상비용 | 500,000,000 | 1\n'
    c = b.replace('(300,000,000)', '(3,000,000)').replace('2,100,000,000', '2,397,000,000'); r = [one(a).get('q'), one(b).get('y'), one(c).get('n'), one(b).get('n')]
    a2 = a + '합계 | 1,244,780 | 2 | 2 | 3\n'; r[0] = one(a2).get('q'); ok = one(a).get('q') is None and r == [[['유형자산처분이익', 3.448, 22.034]], [['유형자산처분이익', 3.0]], 1, None]; print('시험', '통과' if ok else f'떨어짐 {r}'); return ok
def main(d):
    O = {}
    for f in sorted(glob.glob(d + '/*.txt.gz')):
        t = os.path.basename(f)[:6]
        try: z = one(gzip.open(f, 'rt', errors='ignore').read())
        except (OSError, EOFError): continue
        if z: O[t] = z
    json.dump(O, open(H + '/../src/once9.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('한 번뿐인 돈', len(O), '석 달', sum('q' in z for z in O.values()), '1~9월', sum('y' in z for z in O.values()), '없음', sum('n' in z for z in O.values()), os.path.getsize(H + '/../src/once9.json') // 1024, 'KB')
if __name__ == '__main__': sys.exit(not test()) if '--test' in sys.argv else main(sys.argv[1])
