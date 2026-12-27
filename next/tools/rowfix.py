#!/usr/bin/env python3
"""매입 줄과 큰 고객 줄을 원문 표의 머리줄, 위아래 줄과 다시 맞춰 고쳐요 (AI 없음, 회사 이름으로 고치지 않아요). 정답지 없이 찾은 틀린 꼴에서 나온 규칙이에요 (/tmp/ai30/표검사, 고침-읽기21.md)
buy(B, L)  profact.py 가 매입 줄을 다 읽은 뒤. L 은 사업의 내용의 줄. 고칠 수 있으면 고치고, 모르면 그 말만 비워요 → 바뀐 것 [(꼴, 줄 번호, 앞, 뒤)]
top(L, z, rev)  prochsay.py 가 3분기보고서의 큰 고객을 정한 뒤. 앞 해 칸을 올해로 읽은 것, 외화를 원으로 적은 것"""
import collections, re
sp = lambda s: re.sub(r'\s', '', s or ''); n_ = lambda s: re.sub(r'\s+', ' ', s).strip(); cells = lambda l: [n_(x) for x in l.split('|')]
val = lambda c: bool(re.match(r'^[△▲(\-–]*[$₩]?\d[\d,]*(?:\.\d+)?(?:원|천원|백만원)?\)?(?:\s*[(\[].*)?$', c)) or bool(re.match(r'^\(?\d+(?:\.\d+)?\s*%\)?$', c))
dash = lambda c: c in ('', '-', '－', '−', '–', '--')
def num(c): m = re.search(r'\d[\d,]*(?:\.\d+)?', c); return float(m[0].replace(',', '')) if m else None
txt = lambda c: not dash(c) and not val(c)
KIND = re.compile(r'^(?:주요)?(?:원재료|부재료|원부재료|원부자재|부자재|원자재|원재료등|외주가공비|외주가공|외주비|외주|외주용역비|용역비|상품|제품|반제품|저장품|상품매입)$')
SVC = re.compile(r'^(?:외주가공비|외주가공|외주비|외주|외주용역비|상품|제품|반제품|저장품|상품매입)$')
LAW = re.compile(r'㈜|\(주\)|주식회사|유한회사|(?i:\b(?:co|ltd|inc|corp|gmbh|llc)\b)')
ORG = re.compile(r'^(?:국내|수입|해외|내수|외자|국외|원화|외화|달러|수출)$')
TOT = re.compile(r'^\(?(?:총|합|소|누)?(?:합|소|총)?계(?:액)?\)?$|(?:합계|소계|총계|총합)$|^(?:합계|소계|총계)')
def istot(c): return bool(TOT.search(sp(c))) or bool(re.search(r'(?:\S{2,}|\))\s계$', c.strip()))
HEAD = re.compile(r'품 ?목|품 ?명|매입|구입|구매|금 ?액|비 ?[율중]|용 ?도|부 ?문|유 ?형|구 ?분|거래 ?처|공급|원 ?재 ?료|비 ?고|20\d\d|\d ?기|회 ?사|재료명|단위')
def head(l):
    c = [x for x in cells(l) if x]
    return bool(c) and not any(val(x) and not re.fullmatch(r'20\d\d', x) for x in c) and '-' not in c and max(map(len, c)) <= 40 and sum(bool(HEAD.search(x)) for x in c) >= max(1, .5 * len(c)) and not istot(c[0])
class Tab:
    """줄 i 가 든 표: 머리(h), 머리의 첫 줄(a)과 몸의 첫 줄(b). 머리가 한 줄이고 가장 긴 줄과 칸 수가 같을 때만 solid"""
    def __init__(s, L, i):
        s.L = L; a = i
        gap = lambda j: j > 0 and '|' not in L[j] and re.fullmatch(r'\s*\(?제? ?\d{1,3} ?\(?[당전]*\)? ?기 ?\)?\s*', L[j]) and '|' in L[j - 1]   # 칸 안의 줄바꿈으로 따로 떨어진 '(제13기)'
        while a > 0 and i - a < 150 and ('|' in L[a - 1] or gap(a - 1)) and not (re.search(r'단위', L[a - 1]) and len(cells(L[a - 1])) <= 3): a -= 1
        H = [j for j in range(a, i) if '|' not in L[j] or head(L[j])]; s.b = a; s.h = []; s.two = False
        if H:
            e = H[-1]; k = e
            while k - 1 in H: k -= 1
            s.b = e + 1; s.h = cells(L[k]); s.two = e > k; s.h2 = cells(L[e]) if e > k else []
        z = i + 1
        while z < len(L) and '|' in L[z] and not head(L[z]) and not (re.search('단위', L[z]) and len(cells(L[z])) <= 3) and z - i < 80: z += 1
        s.rows = list(range(s.b, z)); W = max([len(cells(L[j])) for j in s.rows] or [0]); s.W = len(s.h) + (len(s.h2) - sum(1 for x in s.h if re.search(r'20\d\d|\d ?기|기$|매입 ?액', x)) if s.two else 0); s.solid = bool(s.h) and not s.two and W <= len(s.h)
    def col(s, rx, no=None): return next((k for k, x in enumerate(s.h) if re.search(rx, sp(x)) and not (no and re.search(no, sp(x)))), None)
def same(a, b): a, b = sp(a).lower(), sp(b).lower(); return bool(a and b) and (a == b or len(b) > 2 and b in a or len(a) > 2 and a in b)
def buy(B, L, names=None, me=''):
    D = collections.defaultdict(list); [D[sp(l)].append(i) for i, l in enumerate(L) if '|' in l]; out = []; drop = set(); TB = {}
    def at(b):
        I = D.get(sp(b['q'])) or []
        if not I: return None
        if len(I) > 1 and len({tuple(cells(L[i])) for i in I}) > 1: return None
        return I
    def log(k, n, f, a, b): out.append((k, n, f, a, b, B[n]['q'][:400]))
    AT = [at(b) for b in B]
    def tab(i):
        if i not in TB: TB[i] = Tab(L, i)
        return TB[i]
    def unk(b, k):
        """매입유형을 비우거나 바꿀 때, 그 유형 안의 몫이라고 적은 말도 같이 비워요"""
        if b.get('pb') and sp(b['pb']) == sp(b.get('k')): b.pop('pb')
        if b.get('d') and sp(b['d']) == sp(b.get('k')): b.pop('d')
        b['k'] = k
    # ① 합계 줄과 합계 아래에 딸린 줄
    for n, (b, I) in enumerate(zip(B, AT)):
        if not I: continue
        def bad(i):
            c = cells(L[i]); t = tab(i); f = next((x for x in c if x), '')
            if istot(f) and not any(txt(x) and not istot(x) and not ORG.match(sp(x)) and not KIND.match(sp(x)) for x in c[1:]): return True
            if istot(f): return True
            u = cells(L[i - 1]) if i - 1 >= t.b else ['']
            if istot(u[0]) and len(u) > 1 and ORG.match(sp(u[1])) and ORG.match(sp(f)) and sp(f) != sp(u[1]) and len(u) > len(c) and not any(txt(x) for x in c[1:]): return True   # '합계 | 국내 | - | 1,583' 아래의 '수입 | 31'
            j = i - 1; m = len(c)
            while j >= t.b and len(cells(L[j])) == m and txt(cells(L[j])[0]) and not istot(cells(L[j])[0]): j -= 1   # 칸 수가 같은 줄이 이어지는 동안 위로
            if j < t.b or i - j > 6: return False
            p = cells(L[j])
            if not istot(p[0]) or len(p) != m + 1 or not txt(p[1]): return False
            lab = [sp(p[1])] + [sp(cells(L[q])[0]) for q in range(j + 1, i + 1)]
            kin = lambda x: bool(KIND.match(x) or ORG.match(x) or re.match(r'기타$|재료', x))
            return all(map(kin, lab)) and len(set(lab)) == len(lab) and bool(re.search(r'합계|총계|총합|^계$|소계', sp(p[0]))) and not (len(c) > 2 and any(txt(x) for x in c[1:2]) and '소계' in sp(p[0]))
        if all(bad(i) for i in I): drop.add(n); log('합계 줄을 품목으로', n, 'i', b['i'], None)
    if len(drop) == len(B): drop.clear(); out[:] = []   # 합계밖에 없는 표: 그대로 둬요
    for n, (b, I) in enumerate(zip(B, AT)):
        if n in drop: continue
        # ② 묶음에 '사업', '부문'만 남은 것: 칸 안의 줄바꿈으로 앞 글자가 윗줄 끝에 있어요
        g = sp(b.get('g'))
        if re.fullmatch(r'사업|부문|사업부|사업부문', g):
            k = next((j for i in I or [] for j in range(i, max(tab(i).b - 1, 0), -1) if sp(cells(L[j])[0]) == g), None); w = cells(L[k - 1])[-1] if k else ''
            v = w + b['g'] if w and re.fullmatch(r'[가-힣A-Za-z ]{1,14}', w) and not istot(w) else ''; log('묶음 글이 잘림', n, 'g', b['g'], v); b['g'] = v
        if b.get('k') and sp(b['k']) == g: log('묶음이 두 번', n, 'k', b['k'], ''); unk(b, '')
        if not I: continue
        i = I[0]; t = tab(i); c = cells(L[i]); T = [x for x in c if txt(x)]; base = re.sub(r' \((?:국내|수입|내수|해외|수출|원화|외화|달러)\)$', '', b['i']); tail = b['i'][len(base):]
        # ③ 수량 줄을 금액으로: 바로 아래 '금액(천원)' 줄의 같은 자리
        if any(re.match(r'수량', sp(x)) for x in c) and b.get('a') is not None:
            m2 = cells(L[i + 1]) if i + 1 < len(L) else []; f = next((x for x in m2 if re.match(r'금액', sp(x))), ''); u = {'원': 1e-8, '천원': 1e-5, '백만원': .01, '억원': 1}.get((re.search(r'\(([가-힣]+)\)', f) or ['', ''])[1])
            V = [x for x in c if val(x)]; ok = [r for r in range(1, len(V) + 1) if num(V[-r]) and any(abs(num(V[-r]) * s - b['a']) <= max(1e-4, .001 * b['a']) for s in (1e-8, 1e-5, .01, 1))]; V2 = [x for x in m2 if val(x) or dash(x)]
            if u and ok and len(V2) >= ok[-1] and num(V2[-ok[-1]]):
                v = round(num(V2[-ok[-1]]) * u, 4); log('수량을 금액으로', n, 'a', b['a'], v); b['a'] = v; b['q'] = L[i].strip() + ' // ' + L[i + 1].strip(); b.pop('a1', None)
            else: log('수량을 금액으로', n, 'a', b['a'], None); b['a'] = None
            continue
        if not t.h: continue
        kc = t.col(r'매입유형|^유형$|^구분$'); ic = t.col(r'품목|품명|원재료명|재료명|원부재료|원재료$|주요제품$', r'매입액|금액|비율|생산|적용'); wc = t.col(r'매입처|구입처|구매처|공급처|공급사|구매업체|공급업체|거래처', r'관계|여부|독과점'); sc = t.col(r'부문|^사업$'); uc = t.col(r'용도'); W = len(t.h)
        # ④ 윗줄의 이름이 앞에 붙은 것: '스위치, 마그네슘'
        if ', ' in base and t.solid and wc is not None and len(c) >= W - wc and not b['s'] and txt(c[wc - W]) and base.endswith(', ' + c[wc - W]) and not ORG.match(sp(c[wc - W])) and not KIND.match(sp(c[wc - W])) and not re.match(r'기타|[A-Z] ?(?:사|社)|다수|개인|.*[*○]', c[wc - W]) and not re.search(r'류$|품$', c[wc - W]) and not any(LAW.search(x) or re.search(r'(?:외|外|등)$', x) for k, x in enumerate(c) if k != len(c) + wc - W and txt(x)):   # 품목 뒤에 매입처 칸이 붙은 것
            w = c[wc - W]; a = base[:-len(w) - 2]; log('매입처를 이름에 붙임', n, 'i', b['i'], a + tail); b['i'] = a + tail; b['s'] = (names(w) if names else []) or ([] if re.search(r'[A-Z가-하]{1,2} ?(?:사|社)(?: |$)|업체', w) else [[re.sub(r'\s*(?:외|外|등)$', '', w), '']]); base = a   # 'BB사 외 12개 업체'처럼 가린 이름은 이름으로 싣지 않아요
            if re.search(r'(?:외|外|등)$', w): b['m'] = 1
        elif ', ' in base:
            a, z = base.rsplit(', ', 1)
            if any(sp(x) == sp(z) for x in c) and sp(a) not in sp(b['q']) and len(sp(a)) > 1 and any(sp(x) == sp(a) for j in range(t.b, i) for x in cells(L[j])) and not ORG.match(sp(z)) and not re.fullmatch(r'[A-Z가-하]\d?(?:사|社)?', z) and not (sc is not None and sp(a) in sp(b.get('g'))) and c and sp(c[0]) == sp(z) and not re.match(r'기타', sp(z)):
                S = names(z) if names else []; nx = c[1] if len(c) > 1 else ''
                if wc is not None and ic is not None and wc == ic + 1 and txt(nx) and not ORG.match(sp(nx)) or ORG.match(sp(nx)) and wc is not None and re.search(r'외$|등$|[a-z]{3}|IC', z) and not LAW.search(z): log('윗줄 이름이 붙음', n, 'i', b['i'], z + tail); b['i'] = z + tail; base = z
                elif S and LAW.search(z) and wc is not None and not b['s']: log('매입처를 이름에 붙임', n, 'i', b['i'], a + tail); b['i'] = a + tail; b['s'] = S; base = a   # 품목 칸이 합쳐지고 매입처만 새로 적힌 줄
        # ⑤ 매입처가 이름 뒤에 붙은 것: '수산물 > 지오알에스 외'
        if ' > ' in base and wc is not None and t.solid and len(c) >= W - wc:
            a, z = base.rsplit(' > ', 1); w = c[wc - W]
            if txt(w) and sp(w) == sp(z) and not KIND.match(sp(z)) and not ORG.match(sp(z)) and not re.search(r'류$|품$|재$', sp(z)):
                S = names(w) if names else []; log('매입처를 이름에 붙임', n, 'i', b['i'], a + tail); b['i'] = a + tail; base = a
                if S and not b['s']: b['s'] = S; b['m'] = 1 if re.search(r'(?:외|外|등)\s*$', w) else b.get('m', 0)
                if not b.get('m'): b.pop('m', None)
        # ⑥ 품목이 이름만 있는 유형 줄: '원재료 | 기타 | 146'에서 원재료를 품목으로, 기타를 쓰는 곳으로
        if kc is not None and ic == kc + 1 and KIND.match(sp(base)) and len(c) > 1 and sp(c[0]) == sp(base) and b.get('use') and sp(c[1]) == sp(b['use']) and txt(c[1]) and any(sp(cells(L[j])[0]) == sp(base) and len(cells(L[j])) == len(c) and j != i and any(o['i'] and sp(cells(L[j])[1]) == sp(o['i']) for o in B) for j in t.rows):
            log('유형을 품목으로', n, 'i', b['i'], c[1]); unk(b, c[0]); b['i'] = c[1] + tail; b['use'] = ''; base = c[1]
        # ⑦ 머리보다 칸이 하나 많은 줄: 품목이 두 칸인데 쓰는 곳을 이름으로
        if t.h and not t.two and len(c) == W + 1 and ic is not None and uc == ic + 1 and sp(base) == sp(c[uc + 1]) and txt(c[ic]) and txt(c[ic + 1]):
            v = f'{c[ic]}, {c[ic + 1]}'; log('쓰는 곳을 품목으로', n, 'i', b['i'], v); b['i'] = v; b['use'] = c[uc + 1]; base = v
        if sc == 0 and re.search(r'(?:사업|부문|사업부)$', sp(base)) and sp(c[0]) == sp(base) and len(T) == 3 and b.get('use') and sp(c[2]) == sp(b['use']) and re.match(r'(?:현금|외상|어음|국내|수입|원재료|부재료|상품|제품)', sp(c[1])) and not istot(c[2]):   # '광정보사업 | 외상 | IR 필터 소재': 부문을 품목으로, 품목을 쓰는 곳으로
            v = b['use']; log('딴 칸을 품목으로', n, 'i', b['i'], v); b['g'] = base; b['i'] = v; b['use'] = ''; base = v
        # ⑧ 칸이 다 있는 줄: 품목 칸에 글이 있는데 다른 칸(부문, 구분)을 이름으로 읽은 것
        lead = next((k for k, x in enumerate(c) if val(x) or dash(x)), len(c)); full = t.solid and len(c) == W or t.solid and len(c) == W - 1 and kc == 0 and sc == 1 and ic == 2 or not t.solid and len(c) == max(len(cells(L[j])) for j in t.rows) and len(c) >= W and ic is not None and ic < lead <= W
        if full and ic is not None:
            d = W - len(c) if t.solid else 0; w = c[ic - d]; other = [k for k in range(W) if 0 <= k - d < lead and k != ic and k not in (uc, wc) and re.search(r'부문|구분|유형|지역|국가', sp(t.h[k])) and sp(c[k - d]) == sp(base)]
            if other and txt(w) and not same(w, base) and not KIND.match(sp(w)) and not ORG.match(sp(w)) and len(w) <= 60 and not istot(w):
                gs = [sp(x) for x in (b.get('g') or '').split(', ')]
                if sp(w) in gs or sp(b.get('g')) == sp(w):
                    if not (re.search(r'국내|내수|해외|수입|수출|중국|미국|일본', base) or me and len(sp(me)) > 2 and sp(me) in sp(base)): continue   # '그리드 | 알루미늄'처럼 묶음과 품목으로 나눈 것은 옳아요   # 품목이 묶음 자리에 가 있는 표: 같은 묶음의 줄을 모두 바꿔요
                    for m, o9 in enumerate(B):
                        if m not in drop and AT[m] and AT[m][0] in t.rows and o9.get('g') == b['g'] and (m == n or m > n and AT[m][0] - i < 12) and not o9.get('_sw'):
                            tl = re.search(r' \((?:국내|수입|내수|해외)\)$', o9['i']); g9 = '' if sp(o9['g']) == sp(w) else ', '.join(x for x in o9['g'].split(', ') if sp(x) != sp(w)); v = f"{w} ({o9['i']})"; o9['_sw'] = (g9, v)
                    for m, o9 in enumerate(B):
                        if o9.get('_sw'): g9, v = o9.pop('_sw'); log('품목이 묶음 자리에', m, 'i', o9['i'], v); o9['i'] = v; o9['g'] = g9
                    continue
                o = other[0]; isg = o == sc; v = w + ('' if isg or KIND.match(sp(base)) else f' ({base})' if len(base) <= 24 else ''); log('딴 칸을 품목으로', n, 'i', b['i'], v); b['i'] = v
                if isg and not b.get('g'): b['g'] = base
                if b.get('use') and sp(b['use']) == sp(w): b['use'] = ''
                base = v
        # 품목 칸이 합쳐지고 쓰는 곳만 새로 적힌 줄: 윗줄의 쓰는 곳 글이 그대로 이름이 된 것
        if t.solid and ic is not None and uc == ic + 1 and i - 1 >= t.b and c and sp(c[0]) == sp(base) and (len(c) < 2 or val(c[1])):
            u = cells(L[i - 1]); q = uc - (W - len(u))
            if 0 < q < len(u) and sp(u[q]) == sp(base) and txt(u[q - 1]) and not istot(u[0]) and re.search(r'재료$|용$', sp(base)): v = u[q - 1]; log('쓰는 곳을 품목으로', n, 'i', b['i'], v); b['i'] = v; b['use'] = u[q]; base = v
        # ⑨ 유형이 윗줄에서 잘못 내려온 것
        k9 = sp(b.get('k')); f0 = sp(c[0]) if c else ''; f1 = sp(c[1]) if len(c) > 1 else ''
        if KIND.match(re.sub(r'등$', '', f0)) and k9 and f0 != k9 and same(k9, f0) is False:
            up = next((cells(L[j]) for j in range(i - 1, t.b - 1, -1) if not istot(cells(L[j])[0])), []); after = i - 1 >= t.b and istot(cells(L[i - 1])[0])
            if sp(base) == f0:
                alone = len(T) == 1 or ORG.match(f1)
                if alone and (SVC.match(f0) and f0 != '반제품' or after or f0 in ('부재료', '부자재') and k9.startswith('원재료')) and KIND.match(re.sub(r'등$', '', k9)) and k9 not in ('제품',): log('유형이 윗줄에서 내려옴', n, 'k', b['k'], ''); unk(b, '')
                elif alone and f0.startswith('외주'): log('유형이 윗줄에서 내려옴', n, 'k', b['k'], ''); unk(b, '')
            elif len(c) > 1 and txt(c[1]) and KIND.match(re.sub(r'등$', '', k9)) and (same(c[1], base) or len(c) > 2 and same(c[2], base)): log('유형이 윗줄에서 내려옴', n, 'k', b['k'], c[0]); unk(b, c[0])
        elif t.h and not t.two and kc == 0 and ic == 1 and len(c) == W and txt(c[0]) and k9 and sp(base) == f0 and KIND.match(f1):
            if k9 != f1: log('유형이 윗줄에서 내려옴', n, 'k', b['k'], c[1]); unk(b, c[1])   # '건기식 | 원재료 | 국내'
        elif t.solid and kc == 0 and ic == 1 and len(c) == W and txt(c[0]) and k9 and k9 != f0 and sp(base) == f0 and txt(c[1]) and not ORG.match(f1): v = c[1] + tail; log('유형이 윗줄에서 내려옴', n, 'k', b['k'], c[0]); log('유형을 품목으로', n, 'i', b['i'], v); unk(b, c[0]); b['i'] = v; base = c[1]
        # ⑩ 매입처
        if not b.get('s') and not b.get('mg') and ic is None and wc is not None and t.solid and len(c) >= W - wc and names and txt(c[wc - W]) and same(c[wc - W], base) and not re.search('산 것$', b['i']) and (LAW.search(c[wc - W]) or re.search(r'^[A-Z][A-Za-z ]{5,}$', c[wc - W])) and names(c[wc - W]): S = names(c[wc - W]); v = S[0][0] + '에서 산 것'; log('매입처를 품목으로', n, 'i', b['i'], v); b['i'] = v; b['s'] = S; base = v
        if b.get('s') and t.solid and ic is not None and wc == ic + 1 and not any(sp(base) == sp(x) or same(x, base) for x in c) and len(b['s']) == 1 and sp(c[0]) == sp(b['s'][0][0]) and len(T) >= 2 and b.get('use') and sp(c[1]) == sp(b['use']):   # '제너레이터 | AE 등': 품목과 매입처를 한 칸씩 밀어 읽음
            S = names(c[1]) if names else []; log('품목을 매입처로', n, 'i', b['i'], c[0]); log('품목을 매입처로', n, 's', [x[0] for x in b['s']], [x[0] for x in S]); b['i'] = c[0]; b['s'] = S; b['use'] = ''; base = c[0]
        who = [k for k, x in enumerate(t.h) if re.search(r'매입처|구입처|구매처|공급처|거래처', sp(x)) and not re.search(r'관계|여부|독과점|안정', sp(x))]
        if b.get('s') and len(who) == 2 and len(b['s']) == 1 and names and len(c) >= W - who[1] and txt(c[who[1] - W]):
            C1 = {sp(cells(L[j])[who[0] - W]) for j in t.rows if len(cells(L[j])) >= W - who[0] and not istot(cells(L[j])[0])}
            if sp(b['s'][0][0]) in C1 and all(re.search(r'류$|^국내$|^수입$|^기타$|품$|^-?$|^$', x) for x in C1):
                S = names(c[who[1] - W]); v = f"{base}, {b['s'][0][0]}"; log('품목을 매입처로', n, 's', [x[0] for x in b['s']], [x[0] for x in S]); b['i'] = v + tail; b['s'] = S
        if b.get('s') and not any(sp(x[0])[:5] in sp(b['q']) for x in b['s']) and t.solid and txt(c[-1]) and re.search(r'㈜|\(주\)|주식회사', c[-1]) and (wc == W - 1 or re.search('비고', sp(t.h[-1]))) and names:   # 제 줄에 매입처가 따로 적혔는데 윗줄 것을 이어받음
            S = names(re.sub(r'\((?!주\)|유\))[^)]*$', '', c[-1])); log('윗줄의 매입처를 이어받음', n, 's', [x[0] for x in b['s']], [x[0] for x in S]); b['s'] = S; b['m'] = 1; b.pop('mg', None)
    more(B, AT, L, tab, drop, log, unk, names)
    B[:] = [b for n, b in enumerate(B) if n not in drop]
    return out
DIV = re.compile(r'(?:사업|부문|사업부|사업부문|본부)$')
def more(B, AT, L, tab, drop, log, unk, names=None):
    """⑪ 새로 200줄을 재고 나온 꼴 (고침-읽기21.md)"""
    for n, (b, I) in enumerate(zip(B, AT)):
        if n in drop or not I: continue
        i = I[0]; t = tab(i); c = cells(L[i]); m9 = re.search(r' \((국내|수입|내수|해외|수출|국외)\)$', b['i']); tail = m9[0] if m9 else ''; base = b['i'][:-len(tail)] if tail else b['i']; W = len(t.h)
        # '- | 77,566 | 95.25%': 이름 칸이 '-'인 소계 줄. 위 줄들을 더한 값과 같을 때
        if c and dash(c[0]) and len(c) > 1 and val(c[1]) and num(c[1]):
            v, j, s, k = num(c[1]), i - 1, 0., 0
            while j >= t.b and not istot(cells(L[j])[0]) and not dash(cells(L[j])[0]):
                x = next((num(q) for q in cells(L[j]) if val(q) and '%' not in q), None); s += x or 0; k += 1; j -= 1
                if k > 1 and abs(s - v) <= max(1, .0005 * v): drop.add(n); log('합계 줄을 품목으로', n, 'i', b['i'], None); break
            if n in drop: continue
        if not t.h: continue
        kc = t.col(r'매입유형|^유형$|^구분$'); ic = t.col(r'품목|품명|원재료명|재료명|원부재료|원재료$', r'매입액|금액|비율|생산|적용'); uc = t.col(r'용도'); sc = t.col(r'부문|^사업$')
        # 같은 이름(기타)이 유형마다 있는 표: 말을 붙인 유형(d)이 맞고 k 는 윗줄에서 내려온 것
        if b.get('d') and b.get('k') and sp(b['d']) != sp(b['k']) and KIND.match(sp(b['d'])) and KIND.match(sp(b['k'])):
            v = b.pop('d'); log('유형이 윗줄에서 내려옴', n, 'k', b['k'], v)
            if b.get('pb') and sp(b['pb']) == sp(b['k']): b['pb'] = v
            b['k'] = v
        # '품목 | 구체적 용도'에서 품목이 합쳐지고 용도만 적힌 줄: 용도를 이름으로 읽고 품목을 뒤에 붙인 것
        elif b.get('d') and t.solid and uc is not None and ic is not None and uc == ic + 1 and len(c) == W - uc and sp(c[0]) == sp(base) and not KIND.match(sp(b['d'])) and not b.get('use'):
            v = b.pop('d'); log('쓰는 곳을 품목으로', n, 'i', b['i'], v); b['use'] = base; b['i'] = v + tail; base = v
        # '품목군 | 품목': 앞 칸을 이름으로 읽은 것
        g = t.col(r'품목군|품목구분|제품군|대분류')
        if g is not None and t.solid and len(c) == W and ic is not None:
            f = next((k for k in range(g + 1, W) if re.fullmatch(r'품목|품명|원재료명|재료명|원재료|세부품목|소분류', sp(t.h[k]))), None)
            if f is not None and sp(c[g]) == sp(base) and txt(c[f]) and sp(c[f]) != sp(base) and not KIND.match(sp(c[f])) and not ORG.match(sp(c[f])) and not istot(c[f]): log('딴 칸을 품목으로', n, 'i', b['i'], c[f]); b['g'] = b.get('g') or base; b['i'] = c[f] + tail; b['use'] = '' if sp(b.get('use')) == sp(c[f]) else b.get('use', ''); base = c[f]
        # 품목이 없고 매입처만 있는 표에서 매입처를 품목으로: 같은 표의 다른 줄은 그 칸을 매입처로 읽었을 때 (오리엔트바이오)
        wc = t.col(r'매입처|구입처|구매처|공급처|거래처', r'관계|여부|독과점')
        if ic is None and wc is not None and not b.get('s') and not b.get('own') and sp(c[0]) == sp(base) and (LAW.search(base) or re.fullmatch(r'[A-Z][A-Za-z&,. ]{7,}', base)) and any(m != n and AT[m] and AT[m][0] in t.rows and o.get('s') and len(cells(L[AT[m][0]])) > wc and sp(o['s'][0][0])[:6] in sp(cells(L[AT[m][0]])[wc]) for m, o in enumerate(B)):
            S = (names(base) if names else []) or [[base, '']]; log('매입처를 품목으로', n, 'i', b['i'], '품목이 안 적힌 매입'); b['i'] = '품목이 안 적힌 매입' + tail; b['s'] = S; continue
        # 품목이 없는 표에서 부문 이름을 품목으로
        if DIV.search(base) and not KIND.match(sp(base)) and not b.get('g') and any(sp(cells(L[j])[0]) == sp(base) for j in range(t.b, i + 1)) and not any(sp(x) == sp(base) for x in c[1:]):
            k = next((sp(x) for x in (b.get('d'), b.get('k')) if x and KIND.match(sp(x))), ''); lone = len([x for x in c if txt(x)]) <= 1 + bool(tail) + bool(k)
            own = next((x for x in c if txt(x)), '')
            if lone and own and sp(own) != sp(base) and LAW.search(own): log('부문을 품목으로', n, 'i', b['i'], own + '에서 산 것'); b['g'] = base; b['i'] = own + '에서 산 것'; b.pop('d', None); continue   # 부문 칸이 합쳐지고 매입처만 적힌 줄
            if lone:
                v = (k + tail) if k else {'국내': '국내에서 산 것', '내수': '국내에서 산 것', '수입': '수입한 것', '해외': '해외에서 산 것', '국외': '해외에서 산 것'}.get(m9[1] if m9 else '', '산 것 모두'); log('부문을 품목으로', n, 'i', b['i'], v); b['g'] = base; b['i'] = v
                if k: b.pop('d', None); unk(b, '') if b.get('k') else None
NOTCO = re.compile(r'(?:미국|중국|일본|독일|캐나다|남미|북미|유럽|동남아시?아?|아시아|호주|브라질|인도|인도네시아|베트남|태국|대만|러시아|칠레|프랑스|영국|이탈리아|스페인|중동|말레이시아|필리핀|싱가포르|홍콩|뉴질랜드|스위스|벨기에|멕시코|페루|한국)(?:산|등|외)?|(?:국내|해외|수입|현지)?(?:매입|구매|조달)|(?:수입|국산|국내|해외)품?|약?\d+여?(?:개)?(?:제품|업체|개사|곳)(?:등|외)?')
def main_only(B, L):
    """'주요 매입처' 칸에 대표 한 곳만 적은 표: 금액은 그 품목을 모두 산 돈이지 그 한 곳에서 산 돈이 아니다 (F&F홀딩스 외주가공비 5,896억과 삼덕통상). 그런 줄에 mt 1 → 줄 수"""
    D = {}; [D.setdefault(sp(l), i) for i, l in enumerate(L) if '|' in l]; k = 0; nm = lambda b: re.sub(r' \((?:국내|수입|내수|해외|수출|국외)\)$', '', b['i'])
    for b in B:
        c9 = cells(b['q'].split(' // ')[0])
        if b.get('s') and any(NOTCO.fullmatch(sp(x[0])) for x in b['s']):   # '캐나다', '수입품', '국내매입'은 매입처 이름이 아니다 (무림페이퍼, 진양홀딩스, 삼진식품)
            b['s'] = [x for x in b['s'] if not NOTCO.fullmatch(sp(x[0]))]
            if not b['s']: b.pop('m', None)
        for s9 in list(b.get('s') or []):   # 'Titania(노르웨이)IRE(인도)': 나라를 붙여 이어 적은 두 이름
            w = re.findall(r'[^()]+\((?:노르웨이|인도|일본|미국|중국|독일|대만|영국|프랑스|이탈리아|스위스|네덜란드|벨기에|싱가포르|베트남|태국|호주|캐나다|국내|홍콩)\)', s9[0])
            if len(w) > 1 and ''.join(w) == s9[0]: i9 = b['s'].index(s9); b['s'][i9:i9 + 1] = [[x.strip(), ''] for x in w]
        if b.get('s') and not b.get('m') and any(sp(b['s'][-1][0])[:5] in sp(x) and re.search(r'(?:\s외|외|外|\s等|등)\s*(?:\d+ ?(?:개|개사|개社|곳|사|社))?$', x) and not sp(b['s'][-1][0]).endswith(sp(x)[-2:]) for x in c9 if txt(x)): b['m'] = 1   # '롯데케미칼 외'인데 표시를 놓친 줄 (인탑스)
        if not b.get('s') or b.get('a') is None or b.get('m') or re.search('에서 산 것$', nm(b)): continue
        i = D.get(sp(b['q'].split(' // ')[0])); w = ''
        if i is not None: t = Tab(L, i); w = ' '.join(x for x in t.h + (t.h2 if t.two else []) if re.search('매입처|구입처|구매처|공급|거래처', x))
        if any(o is not b and nm(o) == nm(b) and o.get('g') == b.get('g') and [x[0] for x in o.get('s') or []] != [x[0] for x in b['s']] and o.get('s') for o in B): continue   # 같은 품목을 매입처마다 나눠 적은 표
        if re.search('주 ?요|대표|주 ?(?=매입|구입|구매|거래|공급)', w) or re.search(r'외주|가공비|^(?:원|부|원부)재료|부자재|^상품$|^기 ?타|(?:외|등)$|류$', nm(b)): b['mt'] = 1; k += 1
    return k
def leftover(B, L, inv):
    """산 돈이 아니라 연말에 남은 재고를 적은 표 (케이옥션 '21기(2025년말)' 미술품 312억): 머리의 때가 '말'이고 산다는 말이 없고 합이나 가장 큰 줄이 재무상태표의 재고자산과 같을 때 금액을 비운다 → 비운 줄 수"""
    A = [b for b in B if b.get('a')]; k = 0
    if not A or not inv or inv < 1: return 0
    if min(abs(sum(b['a'] for b in A) / inv - 1), abs(max(b['a'] for b in A) / inv - 1)) > .003: return 0
    D = {}; [D.setdefault(sp(l), i) for i, l in enumerate(L) if '|' in l]
    for b in A:
        i = D.get(sp(b['q'].split(' // ')[0]))
        if i is None: continue
        t = Tab(L, i); h = ' '.join(t.h + (t.h2 if t.two else []))
        if re.search(r'(?:년|월|기)\s*말|잔액|재고', h) and not re.search('매입 ?(?:액|금액|현황|비)|구입|구매|투입|사용', h + ' ' + ' '.join(L[max(0, t.b - 4):t.b])[-120:]):
            b['a'] = None; b['bal'] = 1; k += 1; [b.pop(x, None) for x in ('a1', 'p', 'pb')]; b['p'] = None
    return k
# ── 큰 고객
FX = re.compile(r'단위\s*[:：;]?\s*((?:천|백만|만)?\s*(?:USD|US\$|미국? ?달러|달러|\$|CNY|RMB|위안|인민폐|JPY|엔|EUR|유로|HKD|SGD|GBP))', re.I)
def unitat(L, i):
    for k in range(i, max(-1, i - 10), -1):
        if '단위' in L[k]: m = FX.search(L[k]); return n_(m[1]).upper().replace('RMB', 'CNY') if m and not re.search(r'원', L[k][m.start():m.end() + 8]) else None
    return None
NOW = re.compile(r'당 ?(?:3 ?)?(?:분 ?|반 ?)?기|당 ?해|2026'); OLD = re.compile(r'전 ?(?:3 ?)?(?:분 ?|반 ?)?기|전 ?해|전년|2025'); AMT = re.compile(r'금 ?액|매 ?출 ?액|매 ?출$|수 ?익$'); PCT = re.compile(r'비 ?[율중]|%|의존')
near = lambda a, v, S=(1e-8, 1e-5, .01, 1): v is not None and any(abs(a - v * s) <= max(.0002, min(.051, .02 * a), .002 * a) for s in S)
def wonat(L, i):
    return next((v for k in range(i, max(-1, i - 10), -1) for m in [re.search(r'단위[^)|]*?(백만원|천원|억원|원)', L[k])] if m for v in [{'원': 1e-8, '천원': 1e-5, '백만원': .01, '억원': 1}[m[1]]]), None)
def top(L, z, cumfx=None):
    """→ (고친 z 또는 None, [(꼴, 이름, 앞, 뒤)])"""
    if not z or 'r' not in z: return z, []
    D = collections.defaultdict(list); [D[sp(l)].append(i) for i, l in enumerate(L) if '|' in l]; out = []; R = z['r']
    def at(r):
        for p in sorted(r[3].split(' / '), key=lambda x: -len(re.findall(r'\d', x))):
            if D.get(sp(p)): return D[sp(p)][0]
            if len(p) >= 250: return next((i for q, v in D.items() if q.startswith(sp(p)) for i in v), None)
    P = [at(r) for r in R]
    # ① 앞 해 칸을 올해로: 화면의 금액이 줄의 뒤쪽(전분기) 칸과 같고 앞쪽 칸과는 다를 때만
    fix = None
    for r, i in zip(R, P):
        if i is None or r[1] is None or fix: continue
        c = cells(L[i]); j = i
        while j > 0 and '|' in L[j - 1] and not '단위' in L[j - 1] and i - j < 20: j -= 1
        H = [cells(L[k]) for k in range(j, i) if any(NOW.search(x) or OLD.search(x) or AMT.search(x) or PCT.search(x) for x in cells(L[k])) and not any(re.search(r'\d,\d{3}', x) for x in cells(L[k]))]; pk = next((h for h in H if any(NOW.search(x) for x in h) and any(OLD.search(x) or re.fullmatch('전 ?기', x) for x in h)), None)
        if not pk or any(re.search(r'개월|누 ?적', x) for h in H for x in h): continue
        a, b = next(k for k, x in enumerate(pk) if NOW.search(x)), next(k for k, x in enumerate(pk) if OLD.search(x) or re.fullmatch('전 ?기', x)); sub = H[-1] if H[-1] is not pk else None
        if a > b or not sub: continue
        S = [x for x in sub if AMT.search(x) or PCT.search(x) or re.search(r'비 ?고|유형|내용', x)]
        two = len(c) % 2 == 0 and len(c) >= 4 and (any(re.search(r'구 ?분|거래 ?처|고객|회사', x) for x in pk[a + 1:b + 1] + sub[len(sub) // 2:len(sub) // 2 + 1])) and not val(c[len(c) // 2])
        if two: h = len(c) // 2; l, q = c[1:h], c[h + 1:]
        elif len(S) % 2 == 0 and len(c) > len(S) and len(sub) == len(S): h = len(S) // 2; l, q = c[len(c) - 2 * h:len(c) - h], c[len(c) - h:]
        else: continue
        big = lambda v: next((num(x) for x in v if val(x) and '%' not in x and num(x) >= 1), None); x1, x2 = big(l), big(q)
        S9 = [wonat(L, i)] if wonat(L, i) else (1e-8, 1e-5, .01, 1)
        if r[1] >= .5 and x2 and near(r[1], x2, S9) and not (x1 and near(r[1], x1, S9)): fix = (i, j, two, h, len(S))
    if fix:
        i, j, two, h, ns = fix; u = wonat(L, i)
        if not u:   # 단위를 안 적은 표(인트로메딕 같은 꼴): 지금 금액이 뒤 칸과 맞던 단위
            q = [num(x) for x in cells(L[i])[-h:] if val(x) and '%' not in x]; a = next(r[1] for r, p in zip(R, P) if p == i); u = next((s for s in (1e-8, 1e-5, .01, 1) for v in q if v and abs(a - v * s) <= max(.051, .002 * a)), None)
        N = []; Y = {}; k = i
        while k > j and any(val(x) for x in cells(L[k - 1])) and not istot(cells(L[k - 1])[0]): k -= 1
        while u and k < len(L) and '|' in L[k] and k < i + 14:
            c = cells(L[k]); k += 1
            if istot(next((x for x in c if x), '')) or not any(val(x) for x in c): continue
            if two and len(c) == 2 * h or not two and len(c) > ns:
                nm, v, w = (c[0], c[1:h], c[h + 1:]) if two else (c[0], c[len(c) - ns:len(c) - ns // 2], c[len(c) - ns // 2:])
                g = lambda v: (next((num(x) for x in v if val(x) and '%' not in x and num(x) >= 1), None), next((num(x) for x in v if re.search(r'\d ?%', x)), None)); a, p = g(v)
                if txt(nm) and a: N.append([re.sub(r'\s*\((?:\*|주)\s?\d*\)$', '', nm), round(a * u, 4), p, L[k - 1].strip()[:260]])
        if N and all(x[2] is None or x[2] <= 100 for x in N):
            nmof = {sp(r[0])[-6:]: r[0] for r in R}
            for x in N: x[0] = nmof.get(sp(x[0])[-6:], x[0])
            out += [('앞 해 칸을 올해로', x[0], next((r[1:3] for r in R if r[0] == x[0]), None), x[1:3]) for x in N] + [('앞 해 칸을 올해로', r[0], r[1:3], None) for r in R if r[0] not in {x[0] for x in N}]; z = {**z, 'r': N}; z.pop('y', None); return z, out
        out += [('앞 해 칸을 올해로', r[0], r[1:3], None) for r in R]; return {'no': z['no'], 'say': L[j - 1].strip()[-300:]}, out
    # ⓪ 회사가 적은 비중이 있는데 앱이 다시 셈한 값을 실은 것 (바탕이 별도 매출이거나 앞 분기 매출)
    for r, i in zip(R, P):
        if i is None or r[1] is None or r[2] is None: continue
        c = cells(L[i]); k = next((k for k, x in enumerate(c) if val(x) and '%' not in x and any(abs(r[1] - num(x) * s) <= max(1e-4, .001 * r[1]) for s in (1e-8, 1e-5, .01, 1))), None)
        if k is None or k + 1 >= len(c) or not re.match(r'^\(?\d+(?:\.\d+)?\s*%?\)?$', c[k + 1]): continue
        q = num(c[k + 1]); h = ' '.join(L[max(0, i - 4):i])
        if any(abs(num(x) - r[2]) <= .11 for m, x in enumerate(c) if m != k and m != k + 1 and num(x) is not None and re.match(r'^\(?\d+(?:\.\d+)?\s*%?\)?$', x)): continue   # '비율 | 금액 | 비율 | 금액': 앞의 비율이 이 금액의 것이다
        if q and r[2] > 0 and 5 <= q <= 100 and (('%' in c[k + 1]) or re.search(r'비 ?[율중]|%|의존', h)) and .3 < abs(q - r[2]) and .5 < q / r[2] < 2: out.append(('회사가 적은 비중으로', r[0], r[2], q)); r[2] = q
    # ② 외화를 원으로
    i = next((p for p in P if p is not None), None); fx = unitat(L, i) if i is not None else None
    if fx and any(r[1] is not None for r in R):
        rv = cumfx(L, fx, i) if cumfx else None; N = []; F = []
        for r, p in zip(R, P):
            v = next((num(x) for x in cells(L[p]) if val(x) and '%' not in x and near(r[1], num(x))), None) if p is not None and r[1] is not None else None; pc = next((num(x) for x in cells(L[p]) if re.search(r'\d ?%', x)), None) if p is not None else None
            q = pc if pc is not None else round(v / rv * 100, 1) if v and rv else None; N.append([r[0], None, q, r[3]]); F.append(v)
        out += [('외화를 원으로', r[0], r[1:3], [f'{v} {fx}', x[2]]) for r, x, v in zip(R, N, F)]
        if all(x[2] is not None and x[2] <= 100 for x in N) and sum(x[2] for x in N) <= 101: z = {**z, 'r': N, 'fx': [fx, F]}; z.pop('y', None); z.pop('nm', None); return z, out
        return {'no': z['no'], 'say': next((l.strip()[-300:] for l in L[i:max(-1, i - 10):-1] if '10' in l and len(l) > 20), '회사가 매출의 10%를 넘는 고객을 외화로 적었어요.')}, out
    return z, out
