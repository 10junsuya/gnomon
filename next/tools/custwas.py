#!/usr/bin/env python3
"""큰 고객의 두 가지 빠짐을 메운다. factall.sh 뒤, topcust.py 앞에 돌린다 (public/fact/*.js 를 고쳐 쓴다)
① '이를 제외하고, 이외에, 다른 고객은' 없다는 말을 '큰 고객이 없다'로 읽던 곳: 바로 앞 문장에서 그 큰 고객과 금액을 읽어 top.r 로 옮긴다. 금액을 못 읽으면 앞 문장까지 붙여 say 로 바꾼다 (없다고 말하지 않는다)
② 1년 전 표에는 있는데 올해 칸이 빈 고객: top.gone = [[이름, 1년 전 억, 1년 전 매출의 %, 원문 줄, 한 표면 1]]
③ 올해 값 바로 옆 칸에 1년 전 값이 적힌 줄(A사 | 147억 | 48.8 | 87억 | 42.6): top.y 에 넣는다. 비율이 있으면 1년 전 매출로 맞춰 보고, 없으면 머리글에 전분기·전반기가 적힌 때만
python3 -B tools/custwas.py <보고서 폴더> [--dry]"""
import glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'; U = {'백만': 1e-2, '천': 1e-5, '억': 1, None: 1e-8, '만': 1e-4}
dec = json.JSONDecoder().raw_decode; sq = lambda s: re.sub(r'\s+', '', s); cells = lambda l: [re.sub(r'\s+', ' ', z).strip() for z in l.split('|')]
ONLY = re.compile(r'다른 ?(?:단일 ?)?(?:외부 ?)?(?:고객|거래처|매출처)|(?:이|동 ?고객|상기 ?고객|해당 ?고객)(?:를|을)? ?(?:제외|이외|외에)|이외에')
def num(z):
    z = z.strip(); m = re.fullmatch(r'\(?-?([\d,]+(?:\.\d+)?)\)?', z); return float(m[1].replace(',', '')) if m else None
AMT = r'(?:약 ?)?([\d,]+(?:\.\d+)?) ?(백만|천|억|만)? ?원'
def revs(P, t):
    v = P['co'].get(t); j = P['cols'].index('rev')
    if not v: return None, None
    n9 = (P['n9'].get(t) or {}).get('rev')
    if n9: return n9[0], n9[1]
    g = lambda y: (lambda L: None if None in L else sum(L))([(lambda i: v[7][i][j] if 0 <= i < len(v[7]) and v[7][i] else None)(P['Q'].index(f'{y}Q{q}') - v[6]) for q in (1, 2, 3)]); return g(2026), g(2025)
def prose(L, none, R):
    """없다는 문장 바로 앞에서 큰 고객 → ([이름, 억, %, 문장], 1년 전 억, 앞 문장)"""
    k = sq(none)[-40:]; i = next((i for i, l in enumerate(L) if k in sq(l)), None)
    if i is None: return None
    S = [s.strip() + '다.' for l in L[max(0, i - 5):i + 1] if '|' not in l for s in re.split(r'다\.', l) if s.strip()]; j = next((n for n, s in enumerate(S) if k in sq(s)), len(S) - 1)
    for s in ([S[j]] if ONLY.search(S[j]) and re.search(AMT, S[j]) else []) + S[max(0, j - 3):j][::-1]:
        if not re.search(r'고객|거래처|매출|수익', s) or re.search('없습니다', s) and s != S[j] and not (ONLY.search(s) and re.search(AMT, s)): continue
        full = re.sub(r'\s+', ' ', s)[-420:]; m = re.search(r'(?:매출액?|수익)(?:은|는)?[^%]{0,60}?(\d+(?:\.\d+)?) ?%와? ?(?:및 ?)?(\d+(?:\.\d+)?)? ?%?를? ?차지', s); n = re.search(r'(?:인|에는|은|는|중) ?((?:㈜|\(주\)|주식회사 )?[^\s,.]{1,30}(?:㈜|\(주\))?(?:과 그 종속기업)?|아주[^.]{4,40}펀드) ?에 ?대한', s)
        if m and n and R[0]: return [n[1].strip(), round(R[0] * float(m[1]) / 100, 4) if 0 else None, float(m[1]), full], float(m[2]) if m[2] else None, full
        W = [(a, x.start()) for x in re.finditer(AMT, s) for a in [float(x[1].replace(',', '')) * U[x[2]]]]
        z = next(((a, p) for a, p in W[1 if len(W) > 1 and R[0] and abs(W[0][0] / R[0] - 1) < .03 else 0:] if (R[0] and .095 <= a / R[0] <= 1) or not R[0] and len(W) == 1), None)
        if not z: continue
        # 전체 매출(1년 전 매출)이 앞에 적힌 문장: 전체 다음의 '에는' 뒤에서 고른다
        b = s.find('에는'); z = next(((a, p) for a, p in W if p > b >= 0 and .095 <= a / R[0] <= .97), z) if b >= 0 and R[0] else z
        q = re.search(r'전 ?(?:3 ?)?분?기 ?:? ?약? ?' + AMT, s[z[1]:z[1] + 90]); y = float(q[1].replace(',', '')) * U[q[2]] if q else None
        nm = re.search(r'(?:가장 큰 고객인|에는|은) ?((?:[^,.]|\d\.\d){2,45}?) ?에 ?대한', s[:z[1] + 5]); w = nm[1].strip() if nm else ''; w = re.sub(r'^.*(?:가장 큰 고객인|에는) ?', '', w)
        if not w or re.search(r'연결실체의 가장 큰 고객|주요 ?고객', w): w = '가장 큰 고객 (이름은 안 적음)'
        return [w, round(z[0], 4), round(z[0] / R[0] * 100, 1) if R[0] else None, full], y, full
    return None
TOT = re.compile(r'^(?:합 ?계|총 ?계|소 ?계|기 ?타.*|그 ?외.*|기업 ?전체.*|.*합계|매출액?|수익|구 ?분|전체.*|계|.*10 ?% ?(?:이상|초과|미만).*)$|부문|지역|국내|해외|내수|수출'); EMP = lambda z: z in ('-', '', '–', '―') or num(z) == 0
GEN = re.compile(r'(?:주요|단일|외부)? ?(?:고객|거래처|매출처|회사)(?:사|명)?(?: ?(?:매출액?|유형))?|.*(?:매출액?|수익|사업)(?: ?\(.*\))?|/.*|.*(?:/|합계|총 ?합|소계|이상).*|-?')
MASK = re.compile(r'(?:주요 ?|외부 ?|단일 ?)?(?:고객|거래처|매출처|업체|회사)?(?:사|매출)? ?[(\'"‘“]*(?:[A-Z]{1,3}|[가-하]|\d{1,2})[)\'"’”]* ?(?:사|社|\(社\)|사\(社\)|업체|회사|기업|고객|고객사|거래처|투자조합|그룹)?(?: ?\([\d*주]+\))?'); CORP = re.compile(r'\(주\)|㈜|주식회사|유한|(?:Co|Ltd|Inc|LLC|Corp|Company|GmbH|JV)\b|투자조합|펀드')
def gone(L, r, y, R):
    if not R[1] or R[1] <= 0: return []
    O = {}; Y = {i: a for i, a, *_ in y}; now = {sq(x[0]) for x in r}
    def put(n, a, l, one):
        c0 = cells(l)
        if not one and not (MASK.fullmatch(n.strip()) or CORP.search(n)) or GEN.fullmatch(n.strip()): n = next((z for z in c0[1:4] if num(z) is None and MASK.fullmatch(z) and re.search('[A-Z가-하]|고객', z)), '')
        if re.search(r'의무|자산|부채|기간에|현금', n): return
        n = re.sub(r'\s*\(?\*+\d*\)?$|\s*\(주 ?\d+\)$', '', n).strip(); p = a / R[1] * 100
        if n and len(n) < 41 and not TOT.search(n) and num(n) is None and 9.95 <= p <= 100.5 and sq(n) not in now and not any(sq(n) in w or w in sq(n) for w in now if len(w) > 3): O.setdefault(sq(n), [n, round(a, 4), None if (h := [float(x) for x in re.findall(r'(\d+(?:\.\d+)?) ?%', l) if float(x) > 0]) and min(abs(x - p) for x in h) > .7 else round(p, 2), re.sub(r'\s+', ' ', l)[:300], one])
    for x, (n0, a0, p0, q0, *_) in enumerate(r):
        if not a0: continue
        k = sq(q0)[:180]
        for i, l in enumerate(L):
            if '|' not in l or sq(l)[:180] != k: continue
            c = cells(l); u = next((u for u in (1e-8, 1e-5, 1e-2, 1) for z in c if num(z) and abs(num(z) * u / a0 - 1) < 2e-3 and num(z) > 20), None)
            if not u: continue
            ci = next(j for j, z in enumerate(c) if num(z) and abs(num(z) * u / a0 - 1) < 2e-3); a = i
            while a > 0 and i - a < 22 and '|' in L[a - 1]: a -= 1
            b = i
            while b + 1 < len(L) and b - i < 22 and '|' in L[b + 1]: b += 1
            head = ' '.join(L[max(0, a - 1):i]); hn = [L[j] for j in range(a, i) if not any((num(z) or 0) > 20 and not re.fullmatch('20\\d\\d', z) for z in cells(L[j])[1:])]; pn = re.search(r'당 ?(?:3 ?)?분?기|2026', ' '.join(hn)); pw = re.search(r'전 ?(?:3 ?)?분기|2025년? ?(?:3 ?분기|1~9월)|전기 ?3 ?분기', ' '.join(hn)); half = None; v = c[1:]
            if x in Y: half = next((j for j, z in enumerate(c) if j != ci and Y[x] and num(z) and abs(num(z) * u / Y[x] - 1) < 2e-3), None)
            elif pn and pw and pn.start() < pw.start() and len(v) % 2 == 0 and ci <= len(v) // 2: half = ci + len(v) // 2
            if half and pw and not re.match(r'(?:당|전)', c[0]):   # 고객이 줄마다, 한 표에 올해와 1년 전
                for j in range(a, b + 1):
                    d = cells(L[j])
                    if len(d) == len(c) and EMP(d[ci]) and num(d[half]): put(d[0], num(d[half]) * u, L[j], 1)
            # 옆으로 누운 표: 머리 줄에 고객 이름, 올해 줄과 1년 전 줄
            hd = next((cells(L[j]) for j in range(i - 1, max(a - 1, i - 6), -1) if any(sq(n0)[-4:] in sq(z) for z in cells(L[j])[1:])), None)
            if hd and re.match(r'(?:당 ?(?:3 ?)?분기|2026)', c[0]):
                for j in range(a, b + 1):
                    d = cells(L[j])
                    if re.match(r'전 ?(?:3 ?)?분기|2025년? ?3 ?분기', d[0]) and len(d) == len(c) and len(hd) in (len(c), len(c) - 1):
                        o = len(c) - len(hd)
                        for z, w in enumerate(d[1:], 1):
                            if num(w) and EMP(c[z]): put(hd[z - o], num(w) * u, ' | '.join(hd) + ' / ' + L[j], 1)
            # 당분기 표와 전분기 표가 따로
            lab = next((j for j in range(b + 1 if b + 1 < len(L) else b, min(len(L), b + 6)) if re.match(r'\W*(?:\(?\d\) ?)?(?:<|\[|〈)?전 ?(?:3 ?)?분기', L[j]) and len(sq(L[j])) < 60), None)
            lab = lab if lab is not None else next((j for j in range(i + 1, min(b + 1, len(L))) if re.fullmatch(r'\W*전 ?(?:3 ?)?분기(?:\(.*\))?\W*(?:\| ?(?:\(?단위.*)?)?', L[j].strip()) ), None)
            if lab is not None:
                seen = [];
                for j in range(lab + 1, min(len(L), lab + 16)):
                    if L[j].startswith('## ') or seen and '|' not in L[j]: break
                    d = cells(L[j])
                    if len(d) == len(c) and num(d[ci]) is not None: seen.append((d, L[j]))
                um = re.search(r'단위 ?[:：]? ?(백만|천|억)? ?원', ' '.join(L[lab:lab + 4])); u2 = U[um[1]] if um else u
                if hd and re.match(r'수익|매출|영업수익|고객과의|금액', c[0]):   # 이름이 머리 줄
                    h2 = next((cells(L[j]) for j in range(lab + 1, min(len(L), lab + 8)) if '|' in L[j] and len(cells(L[j])) > 1 and not any(num(z) for z in cells(L[j])[1:]) and any(re.search(r'[A-Z가-하] ?사|고객|\(주\)|㈜', z) for z in cells(L[j])[1:])), None)
                    d, l2 = next(((d, l) for d, l in seen if sq(d[0]) == sq(c[0])), (None, ''))
                    if h2 and d and len(h2) in (len(d), len(d) - 1) and abs(u2 / u - 1) < 1e-9:
                        o = len(d) - len(h2)
                        for z, w in enumerate(d[1:], 1):
                            if num(w) and sq(h2[z - o]) not in {sq(q) for q in hd}: put(h2[z - o], num(w) * u2, ' | '.join(h2) + ' / ' + l2, 0)
                elif abs(u2 / u - 1) < 1e-9:
                    for d, l in seen: put(d[0], num(d[ci]) * u2, l, 0) if num(d[ci]) else None
            break
    return sorted(O.values(), key=lambda z: -z[1])[:4]
def beside(L, T, R, half):
    out = []; had = {z[0] for z in T.get('y') or []}
    for i, r in enumerate(T.get('r') or []):
        if i in had or r[1] is None or '|' not in str(r[3]): continue
        c = [re.sub(r'(?<=\d) ?%$', '', z) for z in cells(r[3])]; f0 = next((k for k, z in enumerate(c) if k and num(z) is not None), 0)
        if not f0 or re.fullmatch(r'[-–−]?', c[f0 - 1]) or re.match(r'(?:수익|매출액?|금액)(?:\(|$)', c[0]) or any(num(z) is None for z in c[f0:]): continue   # 빈 칸이나 다른 이름이 낀 줄은 어느 때의 값인지 모른다
        V = [(k, num(z)) for k, z in enumerate(c) if k >= f0]; hit = [(p, u) for p, (k, v) in enumerate(V) for u in (1e-8, 1e-5, 1e-2, 1) if abs(v * u - r[1]) <= max(.006, u * 1.01) and v > 100 * (u < 1)]
        if not hit: continue
        p, u = hit[0]; W = [v for _, v in V]; k = next((k for k, l in enumerate(L) if r[3][:80] in l), None)
        if k is None: continue
        H_ = ' '.join(L[max(0, k - 7):k]); pct = lambda q: q < len(W) and 0 < W[q] <= 100 and (W[q] != int(W[q]) or r[2] and abs(W[q] - r[2]) < .11); b = q = None
        if len(W) - p == 4 and pct(p + 1) and pct(p + 3): b, q = W[p + 2], W[p + 3]
        elif len(W) - p == 2 and not pct(p + 1): b = W[p + 1]
        elif len(W) == 4 and re.search('3 ?개월.*누적.*3 ?개월.*누적', H_) and p in (0, 1) and not pct(p + 1): b = W[p + 2]
        if not b: continue
        b *= u; ref = R[1] if not half else None
        if q is not None and ref and abs(b / ref * 100 - q) > max(.4, q * .03): continue   # 한 해 치이거나 다른 때의 값이다
        if (q is None or not ref) and not re.search(r'전 ?(?:3|반|당)?분기|전 ?반기|전년 ?동', H_): continue
        if b > r[1] * 60 or ref and b > ref: continue
        out.append([i, round(b, 4), q if q is not None else round(b / ref * 100, 2) if ref else None, r[3]])
    return out
def main(d, dry):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); P = dec(s[s.index('{'):])[0]; n1 = n2 = n3 = 0; n4 = []
    for f in sorted(glob.glob(PUB + '/fact/*.js')):
        t = os.path.basename(f)[:-3]; x = open(f, encoding='utf8').read(); a = x.index(']=') + 2; F, e = dec(x[a:]); T = F.get('top')
        if not T or not os.path.exists(f'{d}/{t}.txt.gz') or T.get('yr'): continue
        old = json.dumps(T); L = None; R = revs(P, t); T.pop('gone', None)
        if T.get('none') and ONLY.search(T['none']) and not re.search('특수 ?관계', T['none']):
            L = gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read().split('\n'); z = prose(L, T['none'], R)
            if z:
                T['r'] = [z[0]]; T['x9'] = T.pop('none'); n1 += 1
                if z[1]: T['y'] = [[0, z[1] if z[0][1] else None, (round(z[1] / R[1] * 100, 2) if z[0][1] else z[1]) if R[1] else None, z[0][3]]]
                if dry: print('①', t, P['co'].get(t, ['?'])[0], json.dumps(z[0][:3], ensure_ascii=False), z[1], '|', z[0][3][-200:])
            elif dry: print('①?', t, P['co'].get(t, ['?'])[0], T['none'][-120:])
        if T.get('r') and R[1]:
            L = L or gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read().split('\n'); g = gone(L, T['r'], T.get('y') or [], R)
            if g:
                T['gone'] = g; n2 += 1; n3 += len(g)
                if dry: print('②', t, P['co'].get(t, ['?'])[0], [(z[0], round(z[1]), z[2]) for z in g], '|', g[0][3][:110])
        if T.get('r'):
            L = L or gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read().split('\n'); g = beside(L, T, R, T.get('rp') == '반기보고서' or P['co'].get(t, [''] * 5)[4] != '12')
            if g:
                T['y'] = sorted((T.get('y') or []) + g, key=lambda z: z[0]); n4.append(t)
                if dry: print('③', t, P['co'].get(t, ['?'])[0], g[0])
        if not dry and json.dumps(T) != old: open(f, 'w', encoding='utf8').write(x[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + x[a + e:])
    # 프로그램이 따로 읽은 고객 표(chainmore.json 의 top)도 같은 식으로
    c = H + '/../src/chainmore.json'; CM = json.load(open(c, encoding='utf8'))
    for t, T in CM['top'].items():
        T.pop('gone', None); R = revs(P, t)
        if not T.get('r') or T.get('yr') or not R[1] or not os.path.exists(f'{d}/{t}.txt.gz'): continue
        g = gone(gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read().split('\n'), T['r'], T.get('y') or [], R)
        if g:
            T['gone'] = g; n2 += 1; n3 += len(g)
            if dry: print('②c', t, P['co'].get(t, ['?'])[0], [(z[0], round(z[1]), z[2]) for z in g], '|', g[0][3][:110])
    if not dry: json.dump(CM, open(c, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('없다는 말 앞의 큰 고객을 되찾은 회사', n1, '| 1년 전에는 있던 큰 고객이 올해 칸에 없는 회사', n2, '줄', n3, '| 옆 칸의 1년 전 값을 넣은 회사', len(n4))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/qkr/all', '--dry' in sys.argv)
