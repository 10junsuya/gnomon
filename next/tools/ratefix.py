#!/usr/bin/env python3
"""올해 1~9월 가동률의 빠짐과 틀림을 3분기보고서 원문의 '가동률' 줄로 바로잡는다 (public/fact/*.js 를 고쳐 쓴다). AI 없음
① 회사가 가동률을 적었는데 실적 ÷ 능력으로 셈한 값을 쓰던 줄(이엔셀 25.9% → 적힌 30%) ② 올해 칸이 빈 줄(어보브반도체 테스트 32.1%) ③ 사업보고서에서 생산 표를 못 읽은 회사(신흥에스이씨)
④ 가동률은 안 적고 능력과 실적만 적은 줄: r.q9 = [능력, 실적, 능력 줄, 실적 줄]. 올해 능력이 지난해의 50~85%면 아홉 달치라서 셈하고(q3 의 여섯째 칸 1), 아니면(에프에스티) 두 숫자만 보인다
읽는 꼴은 둘: 능력·실적·가동률이 세 줄로 서 있고 칸이 해인 표, 한 줄에 능력 | 실적 | 가동률이 나란한 올해 표(셈이 맞을 때만). 지난해 숫자를 그대로 실은 표는 올해 것으로 쓰지 않는다
python3 -B tools/ratefix.py <보고서 폴더> [--dry]"""
import collections, glob, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); PUB = H + '/../public'; dec = json.JSONDecoder().raw_decode; sq = lambda s: re.sub(r'\s+', '', s); cells = lambda l: [re.sub(r'\s+', ' ', z).strip() for z in l.split('|')]
RT = re.compile(r'(?:\(?주?\d*\)?)?(?:평균)?(?:설비)?가동[률율](?:\(?%\)?)?(?:\(?(?:주|\*)\d*\)?)?'); CP = re.compile(r'(?:연간|최대)?생산(?:가능)?(?:능력|량|수량|CAPA)|생산능력.*|CAPA|가동가능시간|능력'); OT = re.compile(r'(?:실제)?생산(?:실적|량|수량)|생산실적.*|실제가동시간|실적')
key = lambda t: re.sub(r'[^0-9a-z가-힣]', '', re.sub(r'\(?주 ?\d*\)|\(\*?\d*\)|㈜|\(주\)', '', t).lower())
def num(z):
    m = re.fullmatch(r'(\d[\d,]*(?:\.\d+)?)\s*(?:%|시간|개|대|EA|톤|천개|kg|H|h|hr)?', re.sub(r'^(\d\d),(\d\d%?)$', r'\1.\2', z.strip())); return float(m[1].replace(',', '')) if m else None
def period(h):
    """머리 칸들 → [(칸 번호, 해)]. 올해가 어느 칸인지 뚜렷할 때만"""
    P = [(i, z) for i, z in enumerate(h) if re.search(r'20\d\d|제 ?\d+ ?\(?당?\)? ?기|분기|당기|전기', z) and not re.search('구분|품목', z)]
    if len(P) < 2: return None
    Y = []
    for i, z in P:
        m = re.search(r'20\d\d', z); Y.append(int(m[0]) if m else None)
    if None in Y:
        g = [re.search(r'제 ?(\d+)', z) for _, z in P]
        if all(g): top = max(int(x[1]) for x in g); Y = [2026 - (top - int(x[1])) for x in g]
        elif re.search(r'3 ?분기|최근 ?분기|당 ?분기', P[0][1]) and all(y is not None for y in Y[1:]): Y[0] = 2026
        else: return None
    if len(set(Y)) != len(Y) or max(Y) != 2026: return None
    c = P[Y.index(2026)][1]
    return list(zip([i for i, _ in P], Y)) if re.search(r'분기|9월|09|당기|당분기|2026', c) else None
def pick(v, P):
    """값 칸들을 해에 맞춘다: 칸 수가 같거나 정확히 두 배(수량·금액)일 때"""
    k = len(v) / len(P)
    if k == 1: return {y: v[i] for i, (_, y) in enumerate(P)}
    if k == 2: return {y: v[2 * i] for i, (_, y) in enumerate(P)}
    return None
def blocks(T):
    O = []; L = T.split('\n'); i = 0
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        cap = [l for l in L[max(0, i - 3):i] if '|' not in l and not re.match(r'\W*단위', l)]; ct = re.sub(r'^\W*(?:\d+|[가-하])?[.)]?\s*', '', cap[-1][-60:]) if cap else ''; um = re.search(r'단위 ?[:：]? ?([^)|]{1,20})', ' '.join(L[max(0, i - 2):i + 1])); u = re.sub(r',? ?%.*$|^%,? ?', '', um[1]).strip() if um else ''; per = None; name = []; st = {}; hz = None; g0 = ''
        for l in L[i:j]:
            c = cells(l); v = [num(z) for z in c]
            p = period(c) if sum(x is not None and not re.fullmatch(r'20\d\d', z) for x, z in zip(v, c)) < 2 else None
            if p: per = p; name = []; st = {}
            rl = next((n for n, z in enumerate(c) if RT.fullmatch(sq(z))), None)
            if rl is not None and rl >= 2 and not any(x is not None for x in v): hz = (len(c), c); continue
            if hz and len(c) <= 4 and any(CP.fullmatch(sq(z)) for z in c) and any(OT.fullmatch(sq(z)) for z in c) and not any(x is not None for x in v): hz = (hz[0], hz[1], 1); continue
            if hz and v[-1] is not None and v[-2:].count(None) == 0 and len(v) >= 4 and v[-3] and (sum(x is not None for x in v) == 3) and v[-3] > 0 and abs(v[-2] / v[-3] * 100 - v[-1]) < .6 and v[-1] <= 300:
                n = [z for z in c[:-3] if z]
                if len(n) + 3 >= hz[0] - (0 if len(hz) < 3 else -1) and len(n) > 1: g0 = n[0]
                elif g0 and g0 not in n: n = [g0] + n
                cur = re.search(r'2026|3 ?분기|당기|당해|당분기', ' '.join(hz[1]) + ct)
                if cur and not re.search(r'20(?:1\d|2[0-5])', ' '.join(hz[1]) + ct): O.append({'n': n, 'u': u, 'c': {2026: v[-3]}, 'o': {2026: v[-2]}, 'r': {2026: v[-1]}, 'q': l, 'h': 1})
                continue
            a = next((n for n, z in enumerate(c[:4]) if CP.fullmatch(sq(z))), None); b = next((n for n, z in enumerate(c[:4]) if OT.fullmatch(sq(z))), None)
            for k, w in (('c', a), ('o', b), ('r', rl)):
                if w is None or not per: continue
                nm = [z for z in c[:w] if z]; 
                if nm: name = nm if len(nm) > 1 or len(name) < 2 else [name[0], *nm]
                if k == 'c' or nm and k != 'r': st = {}
                x = [z for z in c[w + 1:] if not re.fullmatch(r'%|[가-힣A-Za-z㎡,/ ]{1,8}', z)] ; x = [num(z) for z in x]
                while k != 'r' and len(x) > len(per) and x[-1] is None: x.pop()
                if k == 'r' and 0 < sum('%' in z for z in c[w + 1:]) < sum(q is not None for q in x): st[k] = None; continue   # %가 붙은 칸과 안 붙은 칸이 섞인 줄은 칸을 믿지 않는다
                st[k] = pick(x, per); st[k + 'q'] = l
                if k == 'r' and st.get('r') and st['r'].get(2026) is not None and st['r'][2026] <= 300 and '%' in l + sq(c[w]) + ' '.join(L[max(0, i - 2):i + 1]): O.append({'n': name[:] or ([ct] if re.search(r'공장|회사|부문|사업부', ct) and len(ct) < 30 else []), 'u': u, 'c': st.get('c') or {}, 'o': st.get('o') or {}, 'r': st['r'], 'q': l, 'cq': st.get('cq'), 'oq': st.get('oq')}); st = {}
                break
        i = j
    return O
def main(d, dry):
    s = open(PUB + '/prokr.js', encoding='utf8').read(); P = dec(s[s.index('{'):])[0]['co']; C = collections.Counter(); N = collections.defaultdict(set)
    for t in P:
        f = f'{PUB}/fact/{t}.js'
        if not os.path.exists(f) or not os.path.exists(f'{d}/{t}.txt.gz') or P[t][4] != '12': continue
        x = open(f, encoding='utf8').read(); a = x.index(']=') + 2; F, e = dec(x[a:]); M = F.get('make') or []
        if F.get('ot') or F.get('n9o') or F.get('y') != 2025: continue
        T = gzip.open(f'{d}/{t}.txt.gz', 'rt', errors='ignore').read(); m = re.search(r'\n## 3\. [^\n]*(?:원재료|생산).*?(?=\n## 4\.)', T[:T.find('\n=== ', 9)] if T.find('\n=== ', 9) > 0 else T, re.S)
        if not m or '분기보고서' not in T[:300]: continue
        no = re.search(r'rcpNo=(\d{14})', T[:400]); B = blocks(m[0]); did = 0; used = set()
        stale = lambda b: b['r'].get(2025) is not None and b['r'][2026] == b['r'][2025] and (b['o'].get(2026) is None or b['o'].get(2026) == b['o'].get(2025))
        B = [b for b in B if not stale(b)]
        for b in B:
            c9, o9 = b['c'].get(2026), b['o'].get(2026)
            if c9 and o9 is not None and abs(o9 / c9 * 100 - b['r'][2026]) > 3: b['c'] = {k: w for k, w in b['c'].items() if k != 2026}; b['o'] = {k: w for k, w in b['o'].items() if k != 2026}   # 시간으로 잰 가동률이거나 칸이 어긋난 것: 비율만 쓴다
            b['n'] = [re.sub(r'^.*(?=[①-⑳])|^[①-⑳]\s*|\s*가동[률율]$', '', re.sub(r'^.*(?=[①-⑳])', '', z)).strip() for z in b['n']]
        hh = []; same = diff = 0
        for r in M:
            y = lambda k, q: (r[k] or {}).get(q); H1 = []
            for i, b in enumerate(B):
                if i in used: continue
                w = [(k, q) for k, bk in (('rate', 'r'), ('cap', 'c'), ('out', 'o')) for q in (2025, 2024) if y(k, str(q)) is not None and b[bk] and b[bk].get(q) is not None and abs(y(k, str(q)) - b[bk][q]) < .06]; no2 = [(k, q) for k, bk in (('rate', 'r'), ('out', 'o')) for q in (2025, 2024) if y(k, str(q)) is not None and b[bk] and b[bk].get(q) is not None and abs(y(k, str(q)) - b[bk][q]) >= .6]
                if len(w) >= 2 and not no2: H1.append(i)
                elif b.get('h') and b['n'] and not re.search('합계|소계|^계$', sq(b['n'][-1])) and (key(b['n'][-1]) == key(r['t'].split(' > ')[-1]) or key(' '.join(b['n'])) == key(r['t'])) and (not r.get('u') or not b['u'] or key(r['u']) == key(b['u'])) and (y('cap', '2025') or y('rate', '2025')) and (y('cap', '2025') is None or .3 < b['c'][2026] / y('cap', '2025') < 3): H1.append(i)
            if len(H1) != 1: continue
            b = B[H1[0]]
            if b.get('h') and sum(key(q['t'].split(' > ')[-1]) == key(r['t'].split(' > ')[-1]) for q in M) > 1 and key(' '.join(b['n'])) != key(r['t']): continue
            if b.get('h') and b['c'][2026] == y('cap', '2025') and b['o'][2026] == y('out', '2025'): used.add(H1[0]); continue   # 지난해 표를 그대로 실은 것 (한국카본)
            used.add(H1[0]); v = b['r'][2026]; new = [v, b['c'].get(2026), b['o'].get(2026), r.get('u') or b['u'], b['q'][:300]]
            if r.get('gl'): continue
            if b.get('h') and v == y('rate', '2025'): same += 1
            elif b.get('h'): diff += 1
            if not r.get('q3'): r['q3'] = new; hh += [r] * bool(b.get('h')); k = '② 빈 올해 칸을 채운 줄'
            elif abs(r['q3'][0] - v) > .06 and not re.match(r'\s*\S{0,4}가\s*동', r['q3'][4]): r['q3'] = new; k = '① 적힌 값으로 바꾼 줄'
            else: continue
            C[k] += 1; N[k].add(t); did = 1
            if dry: print(k, t, P[t][0], r['t'], '→', v, '|', b['q'][:90])
        if same and not diff:   # 한 줄도 달라지지 않은 표: 지난해 표를 그대로 실은 것 (한국카본)
            for r in hh: r.pop('q3', None); C['② 빈 올해 칸을 채운 줄'] -= 1; dry and print('지난해 표라 뺌', t, r['t'])
            N['② 빈 올해 칸을 채운 줄'] -= {t} if hh else set()
        if not any(r.get('q3') or r.get('rate') for r in M) and B:
            K = [b for i, b in enumerate(B) if i not in used and not (b['n'] and re.search('합계|소계|^계$|총계', sq(b['n'][-1])))]; seen = set()
            if 0 < len(K) <= 14 and sum(not b['n'] for b in K) < 2 and not any(b.get('h') and any(b['c'][2026] == (r.get('cap') or {}).get('2025') for r in M) for b in K):
                for b in K:
                    t9 = ' > '.join(dict.fromkeys(b['n'])) or '공장 전체'
                    if t9 in seen: t9 = f'{t9} ({len(seen) + 1})'
                    seen.add(t9); yr = lambda z: {str(q): w for q, w in (z or {}).items() if q != 2026 and w is not None}
                    M.append({'t': t9, 'u': b['u'], 'cap': yr(b['c']), 'out': yr(b['o']), 'rate': yr(b['r']), 'ok': 2, 'q': [z[:300] for z in (b.get('cq'), b.get('oq'), b['q']) if z], 's': 0, 'q3': [b['r'][2026], b['c'].get(2026), b['o'].get(2026), b['u'], b['q'][:300]], 'n9': 1, 'q3s': 1}); C['③ 새로 읽은 줄'] += 1; N['③ 새로 읽은 줄'].add(t); did = 1
                    if dry: print('③', t, P[t][0], t9, b['u'], M[-1]['q3'][:3], M[-1]['rate'], '|', b['q'][:80])
                F['make'] = M
        if not any(r.get('q3') or r.get('rate') for r in M):   # ⑤ 글로만 적은 가동률 (코나아이: 김포공장 79.1%, 진천공장 59.5%)
            seen = set(); sec3 = m[0]
            for z in re.split(r'(?<=다)\.|\n', sec3):
                w = re.search(r'가 ?동 ?[률율](?:은|이)?[^%\d]{0,14}(\d{1,3}(?:\.\d+)?) ?%', z)
                if not w or not re.search(r'2026|당기|당분기|3 ?분기', z) or re.search(r'최대|가정|목표|기준은|여유|2025년 가|[-+]\d', z[max(0, w.start() - 30):w.end() + 12]) or z.count('%') > 1 or z.count('|') > 1: continue
                n = re.findall(r'(?:당사의 ?)?([가-힣A-Za-z]{1,12}(?: ?[가-힣]{1,6})? ?(?:공장|사업부문?|사업장|라인|캠퍼스)(?:\(종속법인\))?)', z[:w.start()]); t9 = re.sub(r'^(?:자체 ?생산 ?시설인|당사의|당사) ?', '', n[0]).strip() if n else ''
                if not t9 or re.match('개 |및 |총 ', t9): c0 = z.split('|')[0].strip() if '|' in z else ''; w0 = re.search(r'(?:ㆍ|[·)]|종속회사인 )([가-힣A-Za-z&]{2,14}(?:\([^)]*\))?)의 (?:제련소|20)', z); t9 = c0 if 1 < len(c0) < 20 else w0[1] if w0 and not re.search('당사|회사', w0[1]) else '평균 가동률'
                if '〔' in z or t9 in seen or float(w[1]) > 160: continue
                seen.add(t9); q9 = re.sub(r'\s+', ' ', z).strip()[:300]; M.append({'t': t9, 'u': '', 'cap': {}, 'out': {}, 'rate': {}, 'ok': 2, 'q': [], 's': 0, 'q3': [float(w[1]), None, None, '', q9], 'n9': 1}); F['make'] = M; C['⑤ 글에서 읽은 줄'] += 1; N['⑤'].add(t); did = 1
                if dry: print('⑤', t, P[t][0], t9, w[1], '|', q9[-120:])
        # ④ 능력과 실적만 있는 줄: 지난해 줄의 [2025, 2024] 가 한 칸 밀린 줄을 찾는다
        LN = None
        for r in M:
            if r.get('q3') or r.get('q9') or r.get('gl') or r.get('s') or r.get('rate') or not (r['cap'].get('2025') and r['out'].get('2025') is not None): continue
            LN = LN or [(l, [q for q in map(num, cells(l)) if q is not None]) for l in m[0].split('\n') if '|' in l]
            def sh(D): w = [D.get('2025'), D.get('2024')]; Z = {tuple(v): l for l, v in LN if len(v) == 3 and None not in w and v[1:] == w}; return next(iter(Z.items())) if len(Z) == 1 else None
            p, q = sh(r['cap']), sh(r['out'])
            if p and q and p[0] != q[0] and not (q[0][0] == q[0][1]): r['q9'] = [p[0][0], q[0][0], p[1][:300], q[1][:300]]; k9 = p[0][0] / r['cap']['2025']; v9 = q[0][0] / p[0][0] * 100 if p[0][0] else 0; .5 <= k9 <= .85 and 1 <= v9 <= 160 and r.update(q3=[round(v9, 1), p[0][0], q[0][0], r.get('u') or '', p[1][:300] + ' // ' + q[1][:300], 1]) or C.update({'그 가운데 아홉 달치 능력이라 셈한 줄': bool(.5 <= k9 <= .85 and 1 <= v9 <= 160)}); C['④ 능력과 실적만 있는 줄'] += 1; N['④'].add(t); did = 1; dry and print('④', t, P[t][0], r['t'], r['q9'][:2], r['cap'], r['out'])
        if did:
            if no: F['n9'] = no[1]
            if not dry: open(f, 'w', encoding='utf8').write(x[:a] + json.dumps(F, ensure_ascii=False, separators=(',', ':')) + x[a + e:])
    print(dict(C), {k: len(v) for k, v in N.items()})
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '/tmp/qkr/all', '--dry' in sys.argv)
