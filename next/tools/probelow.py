#!/usr/bin/env python3
"""영업이익과 순이익 사이의 줄, 그리고 주석에 적힌 처분, 손상, 보험, 소송 같은 줄을 분기보고서 원문에서 읽는다 → public/below.js (2026년 3분기 석 달과 지난해 같은 석 달, 억 원)
python3 probelow.py [보고서 글 폴더:다른 폴더 …]   같은 회사가 두 곳에 있으면 앞 폴더의 것, 거기서 못 읽으면 뒤 폴더의 것
믿는 조건: 영업이익에 줄들을 더하고 뺀 값이 순이익과 **원문에 있는 모든 기간 칸**(석 달, 누적, 지난해 석 달, 지난해 누적)에서 맞을 때만. 더하는지 빼는지는 이름으로 먼저 정하고, 안 맞으면 셋까지 바꿔 본다. 끝내 안 맞으면 버린다.
주석 줄은 '한 번뿐'이라고 단정하지 않는다. 이름과 금액, 그 줄이 든 표 제목을 그대로 옮긴다."""
import glob, itertools, json, os, re, sys, zlib
H = os.path.dirname(os.path.abspath(__file__)); SRC = (sys.argv[1] if len(sys.argv) > 1 else '/tmp/qkr/quarter-kr:/tmp/filings-kr').split(':')
s = open(H + '/../public/prokr.js').read(); P = json.loads(s[s.index('{'):s.rindex('}') + 1]); I = {k: i for i, k in enumerate(P['cols'])}; QI = P['Q'].index('2026Q3')
def raw(f):
    b = open(f, 'rb').read(); return zlib.decompressobj(31).decompress(b).decode('utf8', 'ignore').split('\n') if b[:2] == b'\x1f\x8b' else []
def num(z):
    z = z.strip(); t = re.sub(r'[,\s()△▲−-]', '', z); return (0 if z in ('-', '−') else (-1 if re.match(r'[(△▲−-]', z) else 1) * float(t) if re.fullmatch(r'\d+(\.\d+)?', t) else None)
def unit(h): return 1e2 if '백만' in h else 1e5 if re.search(r'천\s?원', h) else 1 if re.search(r'억\s?원', h) else 1e8 if re.search(r'단위\s*:\s*원', h) else None
name = lambda x: re.sub(r'\s*\(주?석?\s*[\d,\s~]+\)|^[\sⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\.\s*', '', x).strip()
def sign(n):
    if re.search(r'손익|이익\s*\(손실\)|손실\s*\(이익\)|수익\s*\(비용\)', n): return 1
    if re.search(r'\(수익\)|비용|원가|손실|법인세', n): return -1
    return 1
GRP = [('법인세', r'법인세'), ('지분법과 관계기업', r'지분법|관계기업|공동기업|종속기업'), ('중단영업', r'중단'), ('금융손익', r'금융|이자|외환|외화|파생'), ('기타손익', r'.')]
def bridge(rows):
    return tree(rows) or strict(rows) or bridge1(rows, True)   # 먼저 표를 그대로 읽고, 안 맞으면 빈칸을 0 으로, 귀속 줄과 다시 적은 아래 줄을 빼고 다시 맞춘다. 믿는 조건은 같다
def tree(rows):
    """소계가 있는 표: 아래 줄들을 더하고 뺀 것이 윗줄과 모든 칸에서 같으면 윗줄로 접고(여러 겹), 접힌 줄만으로 순이익까지 맞을 때만. '금융수익' 아래의 '2. 기타'가 기타손익으로 가던 것을 막는다(롯데렌탈)
    갈래는 윗줄의 이름을 따르고, 윗줄이 바로 아래의 수익과 비용 둘을 더한 것이면 그 둘의 이름을 남긴다"""
    a = [(name(r[0]), [0 if z in ('', '-', '−') else num(z) for z in r[1:]]) for r in rows if r and r[0]]; a = [(n, z) for n, z in a if len(z) == 4 and None not in z]
    i = next((j for j, (n, z) in enumerate(a) if re.fullmatch(r'영업이익\s*(\(손실\))?|영업손익|영업손실\s*(\(이익\))?', n) and any(z)), None)
    e = next((j for j in range((i or 0) + 1, len(a)) if re.fullmatch(r'(연결)?\s*(당기|분기|반기|당분기)?\s*순(이익|손익|손실)\s*(\((손실|이익)\))?', a[j][0])), None)
    if i is None or not e or e - i > 40: return None
    op, ni, L = a[i][1], a[e][1], [(n, z) for n, z in a[i + 1:e] if any(z) and not re.search(r'차감전|계속영업\s*(당기|분기)?\s*순?(이익|손익)|계속사업', n)]; out, hit = [], 0
    for n, z in reversed(L):
        for k in range(min(5, len(out)), 1, -1):
            kid = out[:k]; same = lambda S: all(abs(z[c] - sum(s_ * o[1][c] for s_, o in zip(S, kid))) <= max(3, 1e-6 * abs(z[c])) for c in range(4))
            S = [sign(o[0]) for o in kid]; S = next((S_ for S_ in (S, [1] * k, *itertools.product((1, -1), repeat=k)) if same(S_)), None)
            if S and max(abs(x) for x in z) > 3:
                hit += 1; g_ = lambda x: next(q for q, p in GRP if re.search(p, x))
                if g_(n) == '기타손익' and any(g_(o[0]) != '기타손익' for o in kid) or re.search('및.*손익', n): break   # '영업외손익'처럼 갈래가 섞인 윗줄은 버리고 아래 줄을 그대로 쓴다
                out = [(n, z, [x for o in kid for x in o[2]] if k == 2 and re.search('손익|이익', n) and len({g_(o[0]) for o in kid} | {g_(n)}) == 1 else [n])] + out[k:]; break
        else: out.insert(0, (n, z, [n]))
    if not hit or len(out) > 12: return None
    r = solve([(n, z) for n, z, _ in out], op, ni, 4)
    if not r: return None
    nm = {(n, tuple(z)): q for n, z, q in out}; return [(n, t, z, nm[(n, tuple(z))]) for n, t, z in r[0]], op, ni
def strict(rows):
    """'영업외손익' 은 줄 하나일 때도, 아래 줄들을 더한 소계일 때도 있다. 넣고 안 맞으면 빼고 다시 맞춘다"""
    z = bridge1(rows); return z or bridge1([r for r in rows if not (r and re.fullmatch(r'영업외\s*손익(\s*합계)?', name(r[0] or '')))]) if any(r and re.fullmatch(r'영업외\s*손익(\s*합계)?', name(r[0] or '')) for r in rows) else z
def bridge1(rows, loose=False):
    """[[줄 이름, 부호, [값들]]] 또는 None"""
    a = [(name(r[0]), [0 if loose and z == '' and len(r) == 5 and any(r[1:]) else num(z) for z in r[1:]]) for r in rows if r and r[0]]; a = [(n, [v for v in z if v is not None]) for n, z in a]
    i = next((j for j, (n, z) in enumerate(a) if re.fullmatch(r'영업이익\s*(\(손실\))?|영업손익|영업손실\s*(\(이익\))?', n) and len(z) >= 2), None)
    if i is None: return None
    w = len(a[i][1]); op = a[i][1]; L = []
    for n, z in a[i + 1:]:
        if len(z) != w: continue
        if re.fullmatch(r'(연결)?\s*(당기|분기|반기|당분기)?\s*순(이익|손익|손실)\s*(\((손실|이익)\))?', n): ni = z; break
        if re.search(r'차감전|계속영업\s*(당기|분기)?\s*순?(이익|손익)|계속사업', n) or loose and re.search(r'계속영업|귀속|비지배|지배기업', n): continue
        if loose and not any(z): continue
        L.append((n, z))
        if len(L) > 14: return None
    else: return None
    return solve(L, op, ni, w) or (solve(kids(L, w), op, ni, w) if loose else None)
def kids(L, w):
    """'금융손익' 바로 아래에 '금융수익', '금융비용' 을 다시 적은 표: 아래 한두 줄을 더하고 뺀 것이 윗줄과 모든 칸에서 같으면 아래 줄을 뺀다"""
    out, j = [], 0
    while j < len(L):
        out.append(L[j]); z = L[j][1]; k = next((k for k in (3, 2, 1) if j + k < len(L) and any(z) and any(all(abs(z[c] - sum(s * L[j + 1 + i][1][c] for i, s in enumerate(S))) <= max(3, 1e-6 * abs(z[c])) for c in range(w)) for S in itertools.product((1, -1), repeat=k))), 0); j += k + 1
    return out
def solve(L, op, ni, w):
    m = len(L); S = [sign(n) for n, _ in L]; fit = lambda S: all(abs(op[c] + sum(s * z[c] for s, (_, z) in zip(S, L)) - ni[c]) <= max(3, 1e-6 * abs(ni[c])) for c in range(w))
    if m and fit([1] * m) and any(z[0] < 0 for n, z in L if re.search('비용|원가', n)): return [(n, 1, z) for n, z in L], op, ni   # 비용을 처음부터 마이너스로 적은 회사
    for r in range(4):
        for ix in itertools.combinations(range(m), r):
            for v in itertools.product((-1, 0, 1), repeat=r):
                T = list(S)
                for j, x in zip(ix, v): T[j] = x
                if fit(T): return [(n, t, z) for (n, z), t in zip(L, T) if t], op, ni
    return None
ONE = re.compile(r'(유형자산|무형자산|투자부동산|영업권|사용권자산|매각예정|종속기업|관계기업|공동기업|사업)[^|]{0,14}(처분|손상|매각|염가)|염가매수|보험금?(차|수)익|소송[^|]{0,8}(손실|비용|전입|충당)|구조조정|희망퇴직|중단영업|재해손실|손해배상|위약금|채무(면제|조정)이익')
COSTN = re.compile(r'(?:손실|차손|비용|기부금|수수료)$'); SURE = re.compile(r'처분손실|폐기손실|기부금|이자비용|외환차손|외화환산손실|잡손실|수수료|거래손실')
def ones(t, a, b):
    """주석의 '3개월 | 누적' 표에서 처분, 손상 같은 줄. {이름: [이번, 지난해, 표 제목]}. 비용은 +, 되돌린 것은 −.
    비용을 처음부터 괄호로 적은 표(이니텍 무형자산처분손실 (4.2억) | 누적 (4.5억))는 부호를 바로 한다. 한 표에서 누적까지 마이너스인 처분손실, 이자비용 따위가 있으면 그런 표다. 손상차손만 마이너스라 가릴 수 없으면 그 줄을 버린다"""
    now, ttl, per, col, u, R, bk = {}, '', None, False, None, [], 0; both = False
    for l in t[a:b]:
        if l.startswith('## '): ttl = re.sub(r'^## [\d.\-\s]*', '', l).strip(); per = None; col = False; bk += 1; continue
        m = re.match(r'\s*(당분기|전분기|당기|전기)\s*(\||$)', l)
        if m: per = 0 if m[1][0] == '당' else 1; col = False; u = unit(l) or u; bk += 1; continue
        if '단위' in l: u = unit(l) or u
        if re.search(r'3개월\s*\|\s*누적', l): col = True; both = len(re.findall('3개월', l)) == 2; bk += 1; continue
        if not col or u is None: continue
        r = [x.strip() for x in l.split('|')]; v = [num(x) for x in r]; k = next((j for j, x in enumerate(v) if x is not None), None)
        if not k: col = col and bool(r and r[0]); continue
        n = name(r[k - 1]); z = [x for x in v[k:] if x is not None]
        if not n: continue
        if both and len(z) == 4: R.append((bk, n, 0, z[0] / u, z[1], ttl)); R.append((bk, n, 1, z[2] / u, z[3], ttl))
        elif not both and len(z) == 2 and per is not None: R.append((bk, n, per, z[0] / u, z[1], ttl))
    flip = {k for k, n, p, a3, c9, _ in R if c9 < 0 and SURE.search(n) and not re.search('환입|손익|이익', n)}; out, bad = {}, set()
    for k, n, p, a3, c9, tt in R:
        if not ONE.search(n) or re.search('누계|매출채권|금융자산|파생|자기주식|잔액|기말|충당부채$', n): continue
        if COSTN.search(n) and not re.search('손익|환입', n):
            if k in flip: a3, c9 = -a3, -c9
            elif c9 < 0: bad.add(n)
        elif re.search('환입|이익$', n) and not re.search('손익', n) and a3 < 0 and c9 < 0: bad.add(n)   # 비용 표 안의 환입인지 되돌린 것인지 가릴 수 없다
        a3 = a3 + 0.0 if abs(a3) > 1e-9 else 0.0
        o = out.setdefault(n, [None, None, tt])
        if o[p] is None: o[p] = a3
    return {n: o for n, o in out.items() if n not in bad and o[0] is not None and o[1] is not None}
if __name__ == '__main__':
    R, T = {}, dict(회사=0, 아래=0, 주석=0); r1 = lambda v: round(v, 1) if abs(v) < 1000 else round(v)
    for f in sorted((f for d in SRC for f in glob.glob(d + '/*.txt.gz')), key=lambda f: os.path.basename(f)):
        c = os.path.basename(f)[:-7]
        if 'b' in R.get(c, {}): continue
        v = P['co'].get(c); j = QI - v[6] if v else -1; r = v[7][j] if v and 0 <= j < len(v[7]) else None
        t = raw(f) if r else []
        if not t or '2026.09' not in t[0]: continue
        T['회사'] += 1; no = re.search(r'rcpNo=(\d{14})', t[0])[1]; end = next((i for i, l in enumerate(t) if i and l.startswith('=== ')), len(t)); lab = '2' if v[3] == '연결' else '4'; H2 = [i for i in range(end) if t[i].startswith('## ')] + [end]; o = {'no': no}
        for a, b in zip(H2, H2[1:]):
            if not re.match(rf'## {lab}-\d+\. (연결 )?(포괄)?손익계산서', t[a]) or 'b' in o: continue
            head = ' '.join(t[a:a + 9]); u = unit(head); g = bridge([[x.strip() for x in l.split('|')] for l in t[a + 1:b]])
            if not g or not u or not re.search(r'3개월', head): continue
            L, op, ni = g
            if len(op) != 4 or r[I['op']] is None or r[I['ni']] is None or abs(op[0] / u - r[I['op']]) > max(1, abs(r[I['op']]) * .002) or abs(ni[0] / u - r[I['ni']]) > max(1, abs(r[I['ni']]) * .002): continue
            m = {}
            for n, s0, z, *kid in L:
                k = next(x for x, p in GRP if re.search(p, n)); e = m.setdefault(k, [0, 0, []]); e[0] += s0 * z[0] / u; e[1] += s0 * z[2] / u; e[2] += kid[0] if kid else [n]
            o['b'] = [[k, round(x[0], 2), round(x[1], 2), x[2]] for k, x in m.items()]; o['p'] = [round(op[2] / u, 2), round(ni[2] / u, 2)]; T['아래'] += 1
        note = [i for i in H2[:-1] if re.match(rf'## (3|5)\. (연결)?재무제표 주석', t[i])]; a, b = (0, end)
        sec = [i for i in H2[:-1] if re.search(r'\(연결\)$' if lab == '2' else r'\(별도\)$', t[i])] or None
        if sec: a, b = sec[0], next((x for x in H2 if x > sec[-1]), end)
        else:   # 연결 화면에는 연결 주석만, 별도 화면에는 별도 주석만 (이니텍: 회사만의 종속기업투자주식처분손실 6.2억이 연결 칸에 섞였다)
            N9 = [i for i in H2[:-1] if re.search(r'재무제표 ?주석', t[i])]; C9 = [i for i in N9 if re.search(r'연결 ?재무제표 ?주석', t[i])]; S9 = [i for i in N9 if i not in C9]
            if lab == '2': a, b = (next((i for i in H2[:-1] if re.match(r'## 2(?:-\d+)?\. ?연결 ?(?:재무|포괄|손익)', t[i])), C9[0]), next((x for x in H2 if x > C9[0] and re.match(r'## [45]\. ', t[x])), end)) if C9 else (0, 0)
            elif C9: a, b = (next((i for i in H2[:-1] if i > C9[0] and re.match(r'## 4(?:-\d+)?\. ?(?:재무|포괄|손익)', t[i])), S9[0]), next((x for x in H2 if x > S9[0] and re.match(r'## 6\. ', t[x])), end)) if S9 else (0, 0)
        rv = max(abs(r[I['rev']] or 0), 100); x = ones(t, a, b); x = sorted(((n, r1(z[0]), r1(z[1]), z[2]) for n, z in x.items() if abs(z[0]) >= max(1, rv * .003) or abs(z[1]) >= max(1, rv * .003)), key=lambda z: -max(abs(z[1]), abs(z[2])))[:6]
        if x: o['o'] = x; T['주석'] += 1
        if 'b' in o or 'o' in o: R[c] = o
    out = 'window.BELOW=' + json.dumps({'q': '2026Q3', 'co': R}, ensure_ascii=False, separators=(',', ':')); open(os.environ.get('BELOWOUT', H + '/../public/below.js'), 'w').write(out); print(T, len(out) // 1000, 'KB')
    if 'BELOWOUT' not in os.environ: json.dump(sorted(c for c, x in R.items() if any(b[0] == '중단영업' and max(abs(b[1] or 0), abs(b[2] or 0)) >= 1 for b in x.get('b', []))), open(H + '/../src/stopped.json', 'w'))   # 그만두기로 한 사업이 있는 회사 (scope.js)
