#!/usr/bin/env python3
"""매출총이익과 영업이익 사이에 판관비 말고 따로 적은 줄(물류비, 연구개발비, 대손상각비, 기타영업수익 …)을 분기보고서 손익계산서에서 그대로 읽는다 → tools/opcost.json. prokr.py 가 P.etc 로 싣는다.
{종목코드: [접수번호, [[줄 이름, 이번 석 달, 1년 전 석 달], …]]}  억 원. 비용은 +, 영업에 넣은 수익은 − (영업이익을 늘리는 쪽)
믿는 조건: 고른 줄을 더한 값이 화면 표의 '매출총이익 − 판관비 − 영업이익'과 이번, 1년 전 모두 맞고, 원문의 누적 두 칸에서도 맞을 때만. 안 맞으면 싣지 않고 화면은 '그 밖의 영업비용'이라고만 말한다.
python3 tools/opcost.py <보고서 원문 폴더>[:다른 폴더]   시험: python3 tools/opcost.py --test"""
import sys, os, re, json, gzip, itertools, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import prioryear as Y
SG = re.compile(r'^(?:판매비와(?:일반)?관리비|판매비및(?:일반)?관리비|판매(?:일반)?관리비|판관비|판매비와관리비등?)$'); GP = re.compile(r'^매출총(?:이익|손익|손실)|^영업총이익'); OP = re.compile(r'^영업(?:이익|손익|손실|순손익|순이익)')
INC = re.compile(r'수익|이익|환입'); COST = re.compile(r'비용|비$|상각|손실|차손|손상')
def label(n):
    """화면에 쓸 이름: 주석 번호와 앞 번호만 뗀다. '매출채권손상차손(환입)' 의 괄호는 뜻이 반대인 쪽이라 뗀다"""
    n = re.sub(r'\s*\((?:주|주석)[^)]*\)', '', n); n = re.sub(r'^[\sⅠ-Ⅻ\dIVX]+[.)]\s*', '', n); n = re.sub(r'\s+', ' ', n).strip(); n = re.sub(r',\s*판관비$', '', n); return re.sub(r'\s*\((?:이익|손실|환입|수익|비용|[가-힣]*상각비(?:환입)?|[가-힣]*환입|손상차손)\)$', '', n).strip()
def statement(t, con):
    """손익계산서의 [[이름, [석 달 이번, 누적, 석 달 앞 해, 누적]]] (억 원)"""
    for x in re.finditer(rf'(?m)^## {"2" if con else "4"}-\d+\. .*손익계산서.*$', t):
        s = t[x.end():].split('\n## ', 1)[0]; u = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s[:600]); sc = Y.U.get(u[1] if u else '원')
        if sc is None: continue
        R = []
        for l in s.split('\n'):
            c = [z.strip() for z in l.split(' | ')]; v = [0 if z == '-' else Y.num(z) for z in c[1:]]
            if len(v) >= 4 and None not in v[:4]: R.append([c[0], [z * sc for z in v[:4]]])
        if len(R) > 5: return R
    return []
def pick(R, x1, x0):
    """x1, x0: 화면 표에서 남는 비용(이번, 1년 전). 줄을 고른다"""
    k = lambda n: re.sub(r'\s', '', label(n)); i = next((n for n, r in enumerate(R) if GP.match(k(r[0]))), None)
    if i is None:   # 매출총이익 줄이 없는 표(일동홀딩스): 매출 − 매출원가
        a, b = (next((n for n, r in enumerate(R) if re.match(q, k(r[0]))), None) for q in (r'매출액$|매출$|영업수익$|수익$|매출및', r'매출원가$'))
        if a is None or b is None or a > b: return None
        R = R[:b] + [['매출총이익', [x - abs(z) for x, z in zip(R[a][1], R[b][1])]]] + R[b + 1:]; i = b
    j = next((n for n, r in enumerate(R) if i is not None and n > i and OP.match(k(r[0]))), None)
    if j is None or not 1 <= j - i - 1 <= 16: return None
    M = R[i + 1:j]; sg = next((r for r in M if SG.match(k(r[0]))), None); L = [r for r in M if r is not sg]
    if not L: return None
    def side(r):   # 비용으로 바꾼 네 칸의 후보
        n = r[0]; v = r[1]; inc = bool(INC.search(re.sub(r'\([^)]*\)', '', n))) and not re.search('비용|비$|상각비$|손상차손', re.sub(r'\s|\([^)]*\)', '', n)); return [v, [-z for z in v]] if not inc else [[-z for z in v], v]
    # 화면 표는 억 원에서 반올림한 값이라 2.6억까지 어긋난다. 판관비 줄이 원문에 있으면 원문끼리 정확히 맞춘다 (판관비를 마이너스로 적은 표도)
    D = next((d for q in (1, -1) for d in [[R[i][1][w] - q * sg[1][w] - R[j][1][w] for w in range(4)]] if abs(d[0] - x1) <= 2.6 and abs(d[2] - x0) <= 2.6), None) if sg else None
    if sg and not D: return None
    ok = (lambda T, m: all(abs(T[w] - D[w]) <= .03 * (m + 2) for w in range(4))) if D else (lambda T, m: abs(T[0] - x1) <= 2.6 and abs(T[2] - x0) <= 2.6)
    for m in range(1, min(5, len(L)) + 1):
        hit = []
        for S in itertools.combinations(range(len(L)), m):
            for sg_ in itertools.product((0, 1), repeat=m):
                C = [side(L[q])[z] for q, z in zip(S, sg_)]; T = [sum(c[w] for c in C) for w in range(4)]
                if not ok(T, m): continue
                hit.append((sum(sg_), S, C))
        if hit:
            hit.sort(key=lambda h: h[0]); best = [h for h in hit if h[0] == hit[0][0]]
            if len({h[1] for h in best}) > 1: return None   # 어느 줄인지 하나로 안 정해짐
            _, S, C = best[0]; return [[label(L[q][0])[:30], round(c[0], 2), round(c[2], 2)] for q, c in zip(S, C)]
    return None
def test():
    a = lambda *v: list(v); R = [['매출총이익', a(2156, 6462, 2255, 6223)], ['물류비', a(776, 2140, 625, 1808)], ['판매관리비', a(1250, 3591, 1169, 3489)], ['연구개발비', a(76, 237, 76, 228)], ['매출채권손상차손(환입)', a(15, 18, 4, 9)], ['영업이익(손실)', a(39, 476, 381, 689)]]
    assert pick(R, 867, 705) == [['물류비', 776, 625], ['연구개발비', 76, 76], ['매출채권손상차손', 15, 4]], pick(R, 867, 705)
    R = [['매출총이익', a(500, 1461, 571, 1288)], ['기타영업수익 (주10)', a(26, 64, 78, 140)], ['기타영업비용', a(15, 27, 2, 12)], ['판매비와관리비', a(377, 1059, 336, 926)], ['영업이익', a(134, 439, 311, 490)]]
    assert pick(R, -11, -76) == [['기타영업수익', -26, -78], ['기타영업비용', 15, 2]], pick(R, -11, -76)
    assert pick(R, 50, 60) is None; assert label('대손상각비환입(대손상각비) (주5,6,22)') == '대손상각비환입'; print('opcost 시험 통과')
def main(FL):
    s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); ix = {k: i for i, k in enumerate(P['cols'])}; out = {}; st = collections.Counter(); lost = []
    for c, o in P['co'].items():
        i = P['Q'].index('2026Q3') - o[6]; r = o[7][i] if 0 <= i < len(o[7]) else None; y = o[7][i - 4] if i >= 4 else None
        if not r or not y: continue
        w = P['was'].get(c, {}); w = w.get('v') if w.get('q') == '2025Q3' else None; g = lambda q, k: r[ix[k]] if q else (w[ix[k]] if w and w[ix[k]] is not None else y[ix[k]])
        V = [[g(q, k) for k in ('rev', 'cogs', 'sga', 'op')] for q in (1, 0)]
        if any(v is None for z in V for v in z): continue
        x1, x0 = (z[0] - z[1] - z[2] - z[3] for z in V)
        if max(abs(x1), abs(x0)) <= max(1.5, abs(V[0][0] - V[0][1]) * .004): continue
        st['남는 비용이 있는 곳'] += 1; f = next((f'{d}/{c}.txt.gz' for d in FL if os.path.exists(f'{d}/{c}.txt.gz')), None)
        if not f: st['원문 없음'] += 1; continue
        t = gzip.open(f, 'rt', errors='replace').read(); k = t.find('\n=== ', 10); t = t[:k] if k > 0 else t; no = re.search(r'rcpNo=(\d{14})', t[:400]); R = statement(t, o[3] == '연결'); z = pick(R, x1, x0) if R else None
        if z and no: out[c] = [no[1], z]; st['읽음'] += 1
        else: lost.append((c, o[0], round(x1), round(x0)))
    json.dump(out, open(H + '/opcost.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('따로 적은 영업비용', dict(st), '못 읽음', len(lost), sorted(lost, key=lambda z: -abs(z[2] - z[3]))[:14])
if __name__ == '__main__': test(); '--test' in sys.argv or main(sys.argv[1].split(':'))
