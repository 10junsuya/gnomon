#!/usr/bin/env python3
"""1년 안에 갚을 빌린 돈과 바로 쓸 수 있는 돈 → shortdebt.json (prokr.py 가 public/prokr.js 의 owe 로 싣는다)
{종목: [바로 쓸 돈, 갚을 돈, 지난해 말 갚을 돈, no, [원문 줄], [이름]]} 억 원. 갚을 돈이 바로 쓸 돈의 두 배가 넘고 30억이 넘는 곳만
재무상태표의 유동자산·유동부채 묶음에서 읽는다. '유동금융부채' 한 줄뿐이면 차입금 주석에서 단기차입금, 유동성사채, 유동성장기차입금을 찾아 합이 그 줄과 맞거나 그 줄보다 작을 때만 쓴다 (지역난방공사 1조 2,137억). python3 shortdebt.py [보고서 글 폴더] [-v]"""
import gzip, json, os, re, sys
import prioryear as Y
H = os.path.dirname(os.path.abspath(__file__)); IN = next((a for a in sys.argv[1:] if a[0] != '-'), '/tmp/qkr/quarter-kr')
nm = lambda s: re.sub(r'\([^)]*\)|\s|^\W*(?:(?:[IVX]+|\d+|[가-하]|[ⅠⅡⅢⅣⅤ])[.)])?', '', s)
CASH = re.compile(r'현금및현금성자산|현금및예치금|(?:기타)?(?:유동|단기)(?:성)?(?:당기손익.*|상각후원가.*|기타)?금융(?:상품|자산)|단기투자자산|단기금융기관예치금|(?:유동)?당기손익.{0,14}금융자산|(?:유동)?상각후원가.{0,8}금융자산|기타금융자산|단기예금|정기예금|단기상각후원가.*')
OWE = re.compile(r'(?!.*(?:리스|매입|파생|이자|비유동|할인|공사채무|계약))(?:.*(?:차입|사채|기업어음).*|유동성?장기부채|(?:유동성?)?상환전환우선주부채)')
WRAP = re.compile(r'(?:기타)?유동(?:성)?금융부채|단기금융부채|기타금융부채|금융부채')
NOTE = re.compile(r'단기차입금|단기사채|유동성(?:장기)?(?:사채|차입금|장기부채|회사채)|유동성장기차입금|기업어음|유동(?:성)?전환사채')
def body(t): a = re.split(r'(?m)^=== (.*?) ===$', t); return next(((a[i], a[i + 1]) for i in range(1, len(a), 2) if '2026.09' in a[i]), ('', ''))
def read(b, con, cl, ca):
    X = list(re.finditer(r'(?m)^## (.*)$', b)); s = u = None
    for i, x in enumerate(X):
        if re.match(rf"{'2' if con else '4'}-\d+\. .*재무상태표", x[1]): s = b[x.end():X[i + 1].start() if i + 1 < len(X) else len(b)]; break
    if s is None: return None
    m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', s); u = Y.U.get(m[1] if m else '원'); R = []
    if not u: return None
    for l in s.split('\n'):
        c = [z.strip() for z in l.split(' | ')]
        if len(c) < 2: continue
        v = [0.0 if z == '-' else Y.num(z) for z in c[1:]]; v = [z for z in v if z is not None]; R.append((nm(c[0]), [z * u for z in v[:2]], l.strip()[:200]))
    def block(w, tot):
        """유동자산·유동부채 줄에서 앞뒤로 더해 합계와 맞는 데까지"""
        t = next((i for i, r in enumerate(R) if re.fullmatch(rf'(?:총)?유동{w}(?:합계|총계|계)?', r[0]) and r[1] and tot and abs(r[1][0] - tot) <= max(1, tot * .01)), None)
        if t is None: return []
        for st in (1, -1):
            a, o, i = 0, [], t + st
            while 0 <= i < len(R) and len(o) < 45:
                a += R[i][1][0] if R[i][1] else 0; o.append(R[i]); i += st
                if len(o) > 1 and abs(a - R[t][1][0]) <= max(.05, 1e-5 * a): return o
        o = []; i = t + 1   # 속줄까지 적은 표: 다음 묶음 머리까지
        while i < len(R) and not re.match(r'비유동|자산총계|부채총계|자산합계|부채합계|\[?비유동', R[i][0]): o.append(R[i]); i += 1
        return o
    A, L = block('자산', ca), block('부채', cl)
    if not A or not L: return None
    def pick(B, rx):
        out = []; [out.append(r) for r in B if rx.fullmatch(r[0]) and r[1] and r[2] not in [z[2] for z in out]]; return out
    C, D = pick(A, CASH), pick(L, OWE)
    if not C or not any(r[0].startswith('현금') for r in C): return None
    if not D:
        W = pick(L, WRAP)
        if not W: return None
        lim = sum(r[1][0] for r in W); f = {}; uu = u
        for l in b.split('\n'):
            m = re.search(r'단위\s*[:：]?\s*([가-힣]+)', l); uu = Y.U.get(m[1], uu) if m else uu; c = [z.strip() for z in l.split(' | ')]; n = nm(c[0]); v = [z for z in (Y.num(z) for z in c[1:]) if z]
            if len(c) > 1 and NOTE.fullmatch(n) and v and n not in f: f[n] = (n, [v[-1] * uu, 0.0], l.strip()[:200])
        if not f: return None
        t = sum(r[1][0] for r in f.values())
        if not (.9 * lim <= t <= 1.005 * lim): return None
        D = list(f.values())
    d = sum(r[1][0] for r in D); d1 = sum(r[1][1] if len(r[1]) > 1 else 0 for r in D); c = sum(r[1][0] for r in C)
    return [round(c, 1), round(d, 1), round(d1, 1), [r[2] for r in D[:3] + C[:2]], [r[0] for r in D]] if d <= cl * 1.01 and c <= ca * 1.01 else None
def main():
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; C = P['cols']; i3 = P['Q'].index('2026Q3'); out = {}; al = {}; no = 0
    for t, v in P['co'].items():
        f = f'{IN}/{t}.txt.gz'; r = v[7][i3 - v[6]] if 0 <= i3 - v[6] < len(v[7]) else None
        if not r or not os.path.exists(f) or re.search('은행|증권|보험|금융|리츠|신탁', v[2]) or r[C.index('cl')] is None or r[C.index('ca')] is None: continue
        h, b = body(gzip.open(f, 'rt', errors='replace').read()); z = read(b, v[3] == '연결', r[C.index('cl')], r[C.index('ca')])
        if not z: no += 1; continue
        al[t] = z
        if z[1] > 30 and z[1] > 2 * z[0]: n = re.search(r'rcpNo=(\d{14})', h); out[t] = [*z[:3], n and n[1], z[3], z[4]]
    json.dump(out, open(H + '/shortdebt.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print('1년 안에 갚을 빚: 읽은 곳', len(al), '빌린 돈이 없거나 못 읽은 곳', no, '두 배 넘는 곳', len(out)); return out, al, P
if __name__ == '__main__':
    o, al, P = main()
    if '-v' in sys.argv:
        import glob
        tie = {}
        for f in glob.glob(H + '/../public/jb/*.js'):
            m = re.search(r'현금과 단기 금융자산은 ([\d조억, .]+)원인데 1년 안에 갚을 차입금과 사채는 ([\d조억, .]+)원', open(f, encoding='utf8').read())
            if m: tie[os.path.basename(f)[:-3]] = m
        W = lambda x: (lambda m: (float(m[1].replace(',', '')) * 1e4 if m[1] else 0) + (float(m[2].replace(',', '')) if m[2] else 0))(re.match(r'(?:([\d,.]+)조 ?)?(?:([\d,.]+)억)? ?', x))
        both = [t for t in tie if t in al]; bad = [t for t in both if abs(W(tie[t][2]) - al[t][1]) > max(2, al[t][1] * .02)]; print('장부 경고', len(tie), '둘 다', len(both), '갚을 돈이 다른 곳', len(bad)); [print('  ', t, P['co'][t][0], tie[t][2], al[t][:3], al[t][4], al[t][3][:3]) for t in bad[:16]]
        print('장부에 있는데 여기 없는 곳', len([t for t in tie if t not in al]), '새로 걸린 곳', len([t for t in o if t not in tie])); [print('  새', t, P['co'][t][0], o[t][:3], o[t][5]) for t in [t for t in o if t not in tie][:25]]
