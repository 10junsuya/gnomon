#!/usr/bin/env python3
"""제품별 매출 표를 읽은 뒤에 고치는 것 (AI 없음). prosaleq, prosale 이 끝에서 부른다      python3 prosfix.py --test
tidy(Z, 낱말)     이름: '기타' 줄이 앞 묶음 이름을 단 것(에스와이), 갈래만 남은 줄(코스맥스엔비티 '상품'), 파는 길이 이름이 된 줄(스피어), 부문이 빠진 줄(미스토홀딩스 FootJoy), 칸 안에서 줄이 바뀌어 붙은 이름(파커스), 회사가 적은 비중
words(글)         보고서의 표 칸에 홀로 적힌 말들. 붙은 이름을 가를 때만 쓴다
note(글, 매출)    주석의 '고객과의 계약에서 생긴 수익'을 무엇으로 나눈 표. 합계가 누적 매출과 같은 것만 (HS애드 제작매출액 81.9%)
ago(Z, 글, 해)    같은 표의 앞 해 칸 → [[줄마다 억 원], 합계]"""
import re, sys
n_ = lambda s: re.sub(r'\s+', ' ', s or '').strip(); s_ = lambda s: re.sub(r'\s', '', s or '')
GENK = re.compile(r'(?:제 ?품|상 ?품|용 ?역|기 ?타|서 ?비 ?스|제 ?· ?상 ?품|반제품|임 ?대)(?: ?매 ?출)?(?: ?등| ?외)?'); PATH = re.compile(r'->|→|⇒|➔|=>'); GEO = re.compile(r'(?:내 ?수|수 ?출|국 ?내|해 ?외|로컬.*|직수출|간접수출)(?: ?매출)?')
NUMC = re.compile(r'\(?[-△▲]?\s*[\d,]+(?:\.\d+)?\s*%?\)?|-|\d[\d,]*\s?\(\s?[\d.,]+\s?%\s?\)')
ENTN = re.compile(r'㈜|\(주\)|주식회사|유한공사|Co\., ?Ltd|\bInc\b|\bLLC\b|GmbH')
def cut(q): return [n_(c) for c in str(q).split('|')]
def words(texts):
    W = {}
    for t in texts:
        for l in t.split('\n'):
            if '|' not in l: continue
            for c in l.split('|'):
                c = n_(c); 
                if 2 <= len(c) <= 24 and re.search('[A-Za-z가-힣]', c) and not re.search(r'\d,\d{3}', c): W[s_(c).lower()] = c
    return W
def unglue(x, W, own=()):
    """'현상기 조립ROLLERBLADE' → '현상기 조립, ROLLER, BLADE'. 가른 조각이 모두 같은 보고서의 표에 홀로(또는 그 말로 시작해) 적혀 있고, 가른 자리의 글자 갈래가 바뀔 때만"""
    if not x or len(x) > 60 or len(x) < 6: return x
    K = [k for k in W if k not in own]; T = sorted(K, key=len, reverse=True); low = x.lower()
    has = lambda p: (lambda k: len(k) >= 2 and (k in W and k not in own or len(k) >= 4 and any(q.startswith(k) and q != k and k not in own for q in T)))(s_(p).lower())
    def go(i, d):
        if i >= len(x): return []
        if d > 5: return None
        for j in range(len(x), i + 1, -1):
            if j < len(x):
                a, b = x[j - 1], x[j]
                edge = re.match(r'[A-Za-z]', a) and re.match('[가-힣]', b) or re.match('[가-힣)]', a) and re.match(r'[A-Z]', b) or re.match(r'[a-z)]', a) and re.match(r'[A-Z]', b) or re.match('[A-Z]', a) and re.match('[A-Z]', b) or a == ')' and b not in ' ,/·)'
                if not edge or a == ' ' or b == ' ': continue
            if not has(x[i:j]) and not (i > 0 and j == len(x) and has(x[i:j])): continue
            r = go(j, d + 1)
            if r is not None: return [x[i:j].strip()] + r
        return None
    if has(x): return x
    if not re.search('[A-Z][A-Z]', x): return x
    r = go(0, 0); up = r and any(re.search('[A-Z]$', p) and re.match('[A-Z]', q) for p, q in zip(r, r[1:]))   # '건설중장비HARNESS', 'OLED디스플레이'처럼 한 낱말인 것은 가르지 않는다. 큰 글자끼리 붙은 자리가 있을 때만
    return (' ' if any('/' in p for p in r) else ', ').join(r) if r and len(r) > 1 and up and all(len(s_(p)) >= 3 for p in r) else x
def tidy(Z, W=None):
    R = Z.get('r') or []; k = 0; out = []; prev = None; own = {s_(x).lower() for r in R for x in (r[0], r[1])}; kinds = {s_(r[2]) for r in R if r[2]} - {'기타'}
    for r in R:
        c = cut(str(r[6]).split(' // ')[0]); lab = []
        for x in c:
            if NUMC.fullmatch(x): break
            lab.append(x)
        a = r[:3]
        lab = [x for x in lab if not GEO.fullmatch(x)]
        if len(lab) > 1 and re.fullmatch(r'기 ?타', lab[0]) and '기타' not in s_(r[1]) and not s_(r[0]).startswith('기타') and s_(lab[1]) == s_(r[1]) and s_(lab[1]) in kinds: r[0], r[1], r[2] = '', '기타', r[1]
        elif len(lab) >= 3 and GENK.fullmatch(lab[0]) and GENK.fullmatch(lab[1]) and s_(r[1]) in (s_(lab[0]), s_(lab[1])) and not GENK.fullmatch(lab[2]) and not re.match('기 ?타', lab[0]) and len(lab[2]) <= 40 and re.search('[가-힣]', lab[2]): r[0], r[1], r[2] = '' if s_(lab[0]) == s_(lab[1]) else r[0], lab[2], lab[0]
        elif PATH.search(r[1]) and out and not PATH.search(out[-1][1]):   # 파는 길이 이름이 된 줄: 윗줄과 같은 물건
            p = out[-1]; p[3] = round(p[3] + r[3], 4); p[4] = round(p[4] + r[4], 2); p[5] = None if p[5] is None or r[5] is None else round(p[5] + r[5], 4); p[6] = p[6] + ' // ' + r[6]; k += 1; continue
        elif prev and not r[0] and re.search('부 ?문$', r[1]) and re.search('부 ?문$', prev[0][0]) and re.search('부 ?문$', prev[0][1]) and len(c) == prev[1] - 1: r[0] = prev[0][0]
        elif out and re.match(r'^기 ?타$', r[1]) and re.search('부 ?문$', out[-1][1]) and re.search('부 ?문$', out[-1][0]) and s_(r[0]) in ('', s_(out[-1][1])): r[0] = out[-1][0]
        if W:
            for j in (0, 1): r[j] = unglue(r[j], W, own)
        if len(str(r[6]).split(' // ')) == 1 and r[3] > 0:   # 회사가 적은 비중이 바로 옆에 있으면 그 숫자 (2.85%를 2.9%로 올리지 않게)
            i = next((i for i, x in enumerate(c) if re.sub(r'[^\d.]', '', x) and any(abs(float(re.sub(r'[^\d.]', '', x) or 0) * u / r[3] - 1) < 1e-4 for u in (1e-8, 1e-5, 1e-2, 1) if re.fullmatch(r'[\d,]+(?:\.\d+)?', x))), None)
            m = i is not None and i + 1 < len(c) and re.fullmatch(r'(\d{1,3}\.\d+) ?%', c[i + 1])
            if m and 1e-9 < abs(float(m[1]) - r[4]) <= .11: r[4] = float(m[1])
        k += a != r[:3]; out.append(r)
        if re.search('부 ?문$', r[1]) and r[0]: prev = (r, len(c) if re.search('부 ?문', c[1] if len(c) > 1 else '') else len(c) + 1)
    E = [r for r in out if ENTN.search(r[1]) and r[0] and not ENTN.search(r[0].split(', ')[-1])]
    if E and len(E) * 2 >= len([r for r in out if r[0]]):   # 물건 자리에 회사 이름을 적은 표: 부문 이름을 앞에 (대교 교육서비스사업, 지에스리테일 편의점)
        new = [[*(['', r[0].split(', ')[-1] if not GENK.fullmatch(r[0].split(', ')[-1]) else r[0], r[2]] if any(r is e for e in E) else r[:3]), *r[3:]] for r in out]
        if len({(x[0], x[1], x[2]) for x in new}) == len(new) and not any(GENK.fullmatch(x[1]) and any(x[6] == e[6] for e in E) for x in new): out = new; k += len(E)
    if len({(x[0], x[1], x[2]) for x in out}) == len(out): Z['r'] = out
    w = sum(abs(x[4]) for x in Z['r']) or 1
    if sum(abs(x[4]) for x in Z['r'] if PATH.search(x[1]) or re.match('직수출 ?:|직판 ?:', x[1])) / w > .5: Z['ch'] = 1   # 줄 이름이 모두 파는 길인 표 (대양전기공업)
    return k
WORDS = re.compile(r'제품|상품|재화|용역|서비스|기타|임대|매출액?|수익|수입|판매|제공|공급|(?:으로|로)인한|에서생긴|금액|[제ㆍ·,/()&의등및외]')
bare = lambda x: not WORDS.sub('', s_(x))
def dull(Z, DULL=re.compile(r'(?:제\s?품|상\s?품|용\s?역|기\s?타|매\s?출|서비스|반제품|임대|수출|내수|국내|해외|재화의|용역의|제품의|상품의)(?:\s?(?:매\s?출\s?액?|수입|수익|판매|제공|공급)(?:로 ?인한 ?수익)?)?(?:[/, ·]*(?:및|등|외)?[/, ·]*(?:제\s?품|상\s?품|용\s?역|기\s?타)(?:\s?매출)?)*(?:\s?[등외])?')):
    """이름만으로는 무엇을 파는지 모르는 표인가: 뜻 없는 이름이 60% 넘거나, 같은 이름이 회사 이름만 바꿔 셋 넘게 되풀이되거나"""
    R = Z['r']; w = sum(abs(x[4]) for x in R) or 1; nm = {}; ent = re.compile(r'㈜|\(주\)|주식회사|Ltd|Inc\b|LLC|GmbH|본사|지배|종속|법인|Corp|Co\.', re.I)
    for x in R: nm.setdefault(s_(x[1]), []).append(x)
    big = max(nm.values(), key=len); D = [x for x in R if DULL.fullmatch(x[1]) or bare(x[1])]; good = [x for x in D if x[0] and not bare(x[0]) and not ent.search(x[0])]   # 이름은 '제품'이어도 묶음이 무엇인지 말하면(DISPLAY 소재, 금융자동화) 뜻이 있다
    return bool(Z.get('ch')) or sum(abs(x[4]) for x in D if x not in good) / w > .6 or len(big) > 2 and len(big) >= .6 * len(R) and sum(bool(ent.search(x[0])) for x in big) > .6 * len(big)
def weak(r):
    """무엇을 파는지 거의 말해 주지 않는 표: 뜻 없는 이름뿐이거나 한 줄이 85%를 넘는다"""
    w = sum(abs(x[4]) for x in r['r']) or 1; return dull(r) or max(abs(x[4]) for x in r['r']) / w > .85
def pick(C, score):
    """고른 표가 약하면(과일농축액 등 93.5%) 같은 보고서에서 회사 매출과 같은, 품목으로 나눈 표를 (흥국에프엔비 음료베이스 34.7%, 푸룬 29.5%)"""
    b = max(C, key=score)
    if not b.get('k') or abs(b['k'] - 1) > .012 or not weak(b): return b
    D = [r for r in C if r.get('k') and abs(r['k'] - 1) < .002 and not weak(r) and len(r['r']) > 1 and sum(abs(x[4]) for x in r['r'] if re.match('기 ?타', x[1])) < 50 and not any(re.search(r'시점|기간에 ?걸쳐|직 ?판|대리점|도 ?매|온라인|오프라인', x[1]) for x in r['r'])]
    top = lambda r: max(abs(x[4]) for x in r['r']) / (sum(abs(x[4]) for x in r['r']) or 1); own = [s_(x[1]) for x in b['r'] if len(s_(x[1])) > 3]
    D = [r for r in D if not any(x[3] < 0 or ENTN.search(x[1]) or re.search(r'종속 ?회사|내부 ?거래|연결 ?조정|^본사', x[1]) for x in r['r']) and sum(len(x[1]) for x in r['r']) <= 28 * len(r['r']) and not any(sum(o in s_(x[1]) for o in own) > 1 for x in r['r']) and (dull(b) or top(r) < top(b) - .1)]   # 회사 이름으로 나눈 표, 빼는 줄이 있는 표, 이름이 붙은 표로는 바꾸지 않는다 (도이치모터스, 와이지-원, 주성엔지니어링)
    return max(D, key=score) if D else b
def ago(Z, B, y, U=(1e-8, 1e-5, 1e-2, 1.0, 1e-4)):
    """같은 표의 앞 해 칸: Z 는 읽은 표, B 는 머리의 해를 바꿔 적은 글({제목: 글}, prosaleq.heads). y 는 찾는 칸의 머리말(정규식) → {해: [[억 원 …], 합계]}. 칸 수가 머리와 딱 나뉠 때만"""
    R = Z['r']; v = lambda c: (lambda m: (-1 if re.match(r'\s*[(△▲-]\s*\d', c) else 1) * float(m[0].replace(',', '')) if m else 0.0)(re.search(r'\d[\d,]*(?:\.\d+)?', c)); out = {}
    if any(len(str(r[6])) >= 390 for r in R): return {}
    big = max(R, key=lambda r: r[3]); Q = [cut(q) for q in str(big[6]).split(' // ')]; u = None; hit = None
    for w in U:
        for a in range(max(map(len, Q))):
            if abs(sum(v(q[-1 - a]) for q in Q if len(q) > a) * w / big[3] - 1) < .0006: u, hit = w, a if hit is None or u != w else hit
        if u: break
    if not u: return {}
    A = [a for a in range(max(map(len, Q))) if abs(sum(v(q[-1 - a]) for q in Q if len(q) > a) * u / big[3] - 1) < .0006]
    for t, s in B.items():
        L = s.split('\n'); i = next((i for i, l in enumerate(L) if s_(l) == s_(str(big[6]).split(' // ')[0])), None)
        if i is None: continue
        j = i
        while j > 0 and '|' in L[j - 1] and i - j < 80: j -= 1
        for l in L[j:i]:
            c = cut(l); w = [(k, m[1]) for k, z in enumerate(c) for m in [re.match(y, z)] if m]
            if any(re.search(r'\d,\d{3}', z) for z in c): break
            if len(w) < 2: continue
            if [k for k, _ in w] != list(range(w[0][0], w[0][0] + len(w))) or len({z for _, z in w}) < len(w): return {}
            tail = len(c) - 1 - w[-1][0]; first = next((k for k, z in enumerate(Q[0]) if NUMC.fullmatch(z)), None)
            if first is None: return {}
            n = len(Q[0]) - first - tail
            if n <= 0 or n % len(w): return {}
            m = n // len(w); p = next((len(Q[0]) - 1 - a - first for a in A if 0 <= len(Q[0]) - 1 - a - first < n), None)
            if p is None: return {}
            now, sub = p // m, p % m; back = lambda k: n - 1 - (k * m + sub) + tail
            for k, (_, name) in enumerate(w):
                if k == now: continue
                V = []
                for r in R:
                    q = [cut(z) for z in str(r[6]).split(' // ')]
                    if any(len(z) <= back(k) for z in q): V = None; break
                    if abs(sum(v(z[-1 - back(now)]) for z in q) * u - r[3]) > max(.02, abs(r[3]) * 1e-3): V = None; break
                    V.append(round(sum(v(z[-1 - back(k)]) for z in q) * u, 4))
                if V and sum(V) > 0: out[name] = [V, round(sum(V), 2)]
            return out
    return out
BADL = re.compile(r'^매 ?출$|대한민국|국외|비금융업|한 ?시점|기간에 ?걸쳐|일정 ?기간|시점|시기|이행|국 ?내|해 ?외|내 ?수|수 ?출|한국|중국|미국|일본|유럽|아시아|미주|베트남|기타 ?지역|고객|거래처|매출 ?원가|영업|이익|비용|조정|제거|합 ?계|소 ?계|총|부 ?문$|㈜|\(주\)|주식회사|Ltd|Inc|Co\.|법인|계약에서|수익 ?인식|이자|배당|월|년|특수관계')
def note(text, R0, y=''):
    """R0: 누적 매출(억). → prosale 꼴의 줄들 또는 None"""
    L = text.split('\n'); a = next((i for i, l in enumerate(L) if l.startswith('## III.')), len(L)); best = None; i = a
    U = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0}
    while i < len(L):
        if '|' not in L[i]: i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        T = [cut(l) for l in L[i:j]]; v = lambda c: (lambda m: (-1 if re.match(r'\s*[(△▲-]', c) else 1) * float(m[0].replace(',', '')) if m else 0.0 if c in ('-', '') else None)(re.search(r'\d[\d,]*(?:\.\d+)?', c)) if c in ('-', '') or re.fullmatch(r'[(△▲-]?\s*\d[\d,]*(?:\.\d+)?\s*\)?', c) else None
        for t, r in enumerate(T):
            if not re.fullmatch(r'(?:합 ?계|소 ?계|총 ?계|계|매출 ?합계|매출액 ?합계|총 ?매출액?|수익\(매출액\)|고객과의 ?계약에서 ?생기는 ?수익(?: ?합계)?)', r[0]): continue
            for col in range(1, len(r)):
                x = v(r[col])
                if not x or x <= 0: continue
                u = next((u for u in U.values() if abs(x * u / R0 - 1) < 2e-4), None)
                if u is None: continue
                g = []; s = 0
                for q in T[:t][::-1]:
                    w = v(q[col - len(r)]) if len(q) >= len(r) - col + 1 else None; name = next((z for z in q if re.search('[가-힣A-Za-z]', z)), '') if len(q) == len(r) else q[0]
                    if w is None or not name or v(q[0]) is not None and q[0] not in ('', '-'): break
                    g.append((name, w, q)); s += w
                    if abs(s - x) <= len(g) * 1.01 + 1e-9: break
                g = [z for z in g[::-1] if z[1]]
                if abs(s - x) > (len(g) + 1) * 1.01 or len(g) < 2 or len(g) > 14 or len({z[0] for z in g}) < len(g): continue
                if any(z[1] < 0 for z in g) or any(BADL.search(z[0]) or len(z[0]) > 40 for z in g): continue
                eff = 1 / sum((z[1] / x) ** 2 for z in g); 
                Z = {'k': round(x * u / R0, 4), 't': round(x * u, 2), 't1': None, 'nt': 1, 'r': [['', re.sub(r'\s*\((?:주|\*)\s?\d*\)$', '', z[0]), '', round(z[1] * u, 4), round(z[1] / x * 100, 2), None, ' | '.join(z[2])[:390]] for z in g]}
                if not dull(Z) and (best is None or eff > best[0]): best = (eff, Z)
        i = j
    return best and best[1]
if __name__ == '__main__' and '--test' in sys.argv:
    W = words(["현상기 조립 | 1\nROLLER | 2\nBLADE A'SSY | 3\nLED PKG | 4\nLED 조명등 | 3"]); assert unglue('현상기 조립ROLLERBLADE', W) == '현상기 조립, ROLLER, BLADE', unglue('현상기 조립ROLLERBLADE', W)
    assert unglue('반도체장비', words(['반도체 | 1\n장비 | 2'])) == '반도체장비'
    Z = {'r': [['데크 플레이트', '데크플레이트', '제품, 상품', 932.81, 21.81, None, '데크 플레이트 | 제품, 상품 | 데크플레이트 | 수 출 | - // 내 수 | 93,281'], ['데크 플레이트', '제품, 상품', '기타', 1642.23, 38.39, None, '기타 | 제품, 상품 | 수 출 | 44,092 // 내 수 | 120,131']]}; tidy(Z); assert Z['r'][1][:3] == ['', '기타', '제품, 상품'], Z
    Z = {'r': [['', '플랫폼', '', 1.0, 90, None, '플랫폼 | 당사->수요기업(B2B) | 100'], ['', '당사->개인(B2C)', '', .1, 10, None, '당사->개인(B2C) | 10']]}; tidy(Z); assert len(Z['r']) == 1 and Z['r'][0][4] == 100
    z = note('## III. 재무\n구분 | 당분기 | 전분기\n3개월 | 누적 | 3개월 | 누적\n매출 범주: | | | |\n제작매출액 | 68,613,322 | 214,845,250 | 73,469,101 | 219,490,227\n수입광고대행료 | 18,870,933 | 47,525,309 | 18,725,508 | 52,470,114\n합계 | 87,484,255 | 262,370,559 | 92,194,609 | 271,960,341', 2623.7); assert z and z['r'][0][1] == '제작매출액' and z['r'][0][4] == 81.89, z
    print('prosfix 시험 6개 통과')
