#!/usr/bin/env python3
"""올해 새로 연결에 들어온 회사와 나간 회사 표 하나 → src/newco.json. 읽는 말은 src/newco.js (개요, 질문, 대본이 같이 쓴다)
{asof, co: {종목: {in: [{n 이름, k 'buy' 남의 회사를 삼 'more' 이미 자회사인 곳에 돈을 더 넣거나 지분을 더 삼 'new' 새로 세움, p 뒤 지분율, b 앞 지분율, a 값(억), r 자기자본의 %, d 처음 공시한 날, e 거래가 끝난(끝날) 날, no 접수번호, sub 산 자회사, w 하는 일, y [산 회사의 지난해 자산, 매출](억),
                  c 1이면 분기보고서에서 연결에 들어온 것을 확인, f 연결된 날, rv 연결된 뒤 9월까지 보탠 매출(억), np 같은 기간 순이익, iv 같이 들어온 재고(억), as 같이 들어온 자산(억), z 근거 글, m 1이면 큰 것(자기자본의 5%, 한 해 매출의 5%, 자산의 5% 따위), y1 1이면 k 가 more 지만 올해 처음 연결에 든 곳(그룹이 올해 세웠거나 옮겨 온 회사), own 1이면 산 것이 아니라 지배하게 된 것, mo 뒤에 더 산 것, an 1이면 a 는 주석의 이전대가(전부터 가진 지분의 값이 들었을 수 있다)}],
             out: [[이름, 갈래 'sell' 팔거나 지배력을 잃음 'merge' 합침 'close' 문 닫음 '' 모름, 까닭 원문]]}}}
공시(지분 취득, 영업 양수. 정정한 끝난 날)와 분기보고서의 '연결대상회사의 변동내용', '사업결합' 주석을 함께 읽는다. 못 읽은 칸은 비운다. python3 -B tools/newco.py <보고서 폴더> <events-doc-kr>   시험: node tools/test_newco.mjs"""
import collections, functools, gzip, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import proevx as V
sq = lambda t: re.sub(r'\s+', '', t or ''); num = V.num; YR = '2026'; QS = '20260701'; QE = '20260930'
D1 = re.compile(r"(?:'|’|‘)?(20\d\d|2\d)\s*[년.\-/]\s*0?(1[0-2]|[1-9])\s*[월.\-/]\s*0?(3[01]|[12]\d|[1-9])(?!\d)\s*일?"); iso = lambda m: f"{'20' if len(m[1]) == 2 else ''}{m[1]}{int(m[2]):02d}{int(m[3]):02d}"
def tidy(n):
    n = re.sub(r'\s*\((?:\*|주)\s*\d*\)|\s*\[(?:\*|주)\s*\d*\]|\*+\d*$', '', n or ''); return re.sub(r'\s+', ' ', n).strip(' ,.-')
def short(n):
    """보여 줄 이름: 옛 이름과 회사 꼴을 뗀다"""
    m = re.sub(r'\s*\((?:구|舊|옛|전|현|가칭|이하|\(구)[^()]*(?:\([^()]*\)[^()]*)*\)?|\((?:주|유|재|사)\)|㈜|주식회사|유한책임회사|유한회사|농업회사법인', ' ', tidy(n)); m = re.sub(r'\s*구[ .]\s*\S+$', '', m); return re.sub(r'\s+', ' ', m).strip(' ,.-') or tidy(n)
SAME = [('에이치엘비', 'HLB'), ('오씨아이', 'OCI'), ('케이지', 'KG'), ('에스엔티', 'SNT'), ('에스앤티', 'SNT'), ('케이비아이', 'KBI')]   # 한글로도 영문으로도 적는 이름
def key(n):
    n = re.sub(r'\b(?:co|ltd|inc|llc|corp|corporation|limited|company|gmbh|pte|pty|s\.?a|b\.?v)\b\.?', '', short(n), flags=re.I); n = re.sub(r'[^가-힣A-Za-z0-9]', '', n).upper()
    for a, b in SAME: n = n.replace(a, b)
    return n
def keys(n):
    """새 이름과 옛 이름. '케이지모빌리티플랫폼㈜(구, 케이카(주))' → 둘"""
    K = {key(n)}
    for m in re.finditer(r'\(?(?:구|舊|옛|전|현)[ .,:)]{1,3}\s*([^()]*(?:\((?:주|유)\)[^()]*)?)\)?', n or ''): K.add(key(m[1]))
    K = {re.sub('^케이지', 'KG', k) for k in K} | K; return {k for k in K if len(k) > 1}
SPC = re.compile(r'투자신탁|투자조합|신기술조합|펀드|fund|제\s?\S{1,5}차|유동화|금전신탁|사모|pef\b|리츠|랩어카운트|mmf|특수목적|합자회사|\bspc\b|파트너스제|부동산투자|투자회사|자산신탁|\bETF|수익증권|조합|제\s?\d+호', re.I)
BUY = re.compile(r'취득|인수|매입|양수|지배력|취 득|편입|매수|추가'); NEW = re.compile(r'설\s*립|신\s*설|출자(?!증권)|창업|투자 ?확대'); SPL = re.compile(r'분할|합병')
OUTK = [('merge', r'합병'), ('close', r'청산|해산|소멸|폐업|파산|종결|회생'), ('sell', r'매각|처분|양도|지배력|상실|지분|매도|제외|감소')]
NIL = re.compile(r'^(?:[-–―\s.]*|해당 ?사항 ?(?:이 ?)?없음\.?|없음|해당없음|N/?A|\(?주\d?\)?|자회사)$')
HEAD = re.compile(r'(?:연결 ?대상 ?회사|종속 ?(?:회사|기업)|연결 ?(?:대상 ?)?(?:종속)?(?:회사|기업)?)의? ?변동 ?(?:내용|현황|내역)')
def table(L):
    """연결대상회사의 변동내용 표 → [(new|out, 이름, 까닭)]"""
    for i, l in enumerate(L):
        if not (HEAD.search(l) and len(l) < 120): continue
        mode, out, seen = '', [], 0
        for t in L[i + 1:i + 400]:
            if t.startswith('## '): break
            p = [x.strip() for x in t.split('|')]
            if len(p) < 2:
                if t.strip() and seen and not re.match(r'\s*(?:\(|※|\*|주|단위|구|\[|-)', t): break
                continue
            h = sq(p[0])
            if re.fullmatch(r'신규(?:연결|편입)?|연결편입|편입', h): mode, p, seen = 'new', p[1:], 1
            elif re.fullmatch(r'(?:연결)?제외', h): mode, p, seen = 'out', p[1:], 1
            elif seen and len(p) > 2 and p[2]: break
            if mode and len(p) > 1 and not NIL.match(p[0]): out.append((mode, tidy(p[0]), p[1]))
        if seen: return out
    return []
def conn(L):
    """연결 주석의 줄 번호들"""
    on = False; out = []
    for i, l in enumerate(L):
        if l.startswith('## '): h = l; on = '연결' in l and not re.search(r'감사|현금흐름|자본변동|재무상태표|손익계산서', l) or (on and not re.search(r'재무제표|별도|\(별도\)|\d+-\d', l) and '연결' in l)
        if on: out.append(i)
    return out
UN = re.compile(r'단위 ?[:;]? ?\(?([^)|,]{0,12}?원)'); UNIT = {'원': 1e-8, '천원': 1e-5, '백만원': 1e-2, '억원': 1.0, '만원': 1e-4}
def unit(L, i, back=70):
    for j in range(i, max(-1, i - back), -1):
        m = UN.search(L[j])
        if m and sq(m[1]) in UNIT: return UNIT[sq(m[1])]
    return None
def val(t):
    t = (t or '').strip(); m = re.fullmatch(r'(\(?[-△▲]?\)?)\s*\(?([\d,]+(?:\.\d+)?)\)?', t); 
    if not m: return None
    v = float(m[2].replace(',', '')); return -v if re.search(r'[-△▲(]', t[:3]) else v
AFTER = re.compile(r'(?:취득일?|획득(?:일|시점)?(?: ?시점)?|지배력[^|.]{0,14}|편입(?:일|된 시점)?|인수일?|사업결합일?) ?(?:이후|부터)')
MONEY = re.compile(r'([△▲(\-]{0,2}\s*[\d,]{3,}(?:\.\d+)?\)?)\s*(백만 ?원|천 ?원|억 ?원|원)')
def said(l):
    """'취득일 이후 … 매출과 순이익은 각각 140,314백만원 및 8,138백만원' """
    m = AFTER.search(l)
    if not m: return None
    z = l[m.start():m.start() + 330]; z = re.split(r'(?:만일|만약|가정|기초)', z)[0]
    if not re.search(r'매출|수익', z): return None
    if re.search(r'(?:매출|수익)(?:액)?(?:은|이|과 순이익은|과 순이익이)? ?없', z): return (0, None)
    M = [val(re.sub(r'\s', '', a)) * UNIT[sq(u)] for a, u in MONEY.findall(z) if val(re.sub(r'\s', '', a)) is not None]
    a, b = re.search(r'매출|수익', z), re.search(r'순이익|순손|당기손익|분기손익|순손익', z)
    return (M[0], M[1] if len(M) > 1 and b and a.start() < b.start() else None) if M else None
def cells(l): return [c.strip() for c in l.split('|')]
def blocks(L, C):
    """이번 기간의 사업결합 주석. 앞 해 것은 뺀다"""
    S = set(C); out = []; i = 0; HD = re.compile(r'^(?:## )?\s*(?:\d{1,2}(?:[-.]\d+)*[.)]?|\(\d+\)|[①-⑳]|[가-하]\.)\s*(?:당[분반]?기[^|]{0,14}?|동일지배[^|]{0,12}|종속기업[^|]{0,8}|중요한 )?\s*(?:사업의? ?결합|기업 ?결합|영업양수|종속기업의? ?(?:취득|인수)|지배력 ?획득)')
    while i < len(L):
        if i in S and HD.match(L[i]) and not re.search(r'정책|기준서|회계처리 ?기준', L[i][:80]) and re.search(r'20\d\d|이전대가|취득일|피취득', ' '.join(L[i:i + 25])):
            m = re.match(r'(?:## )?\s*(\d{1,2})\s*\.', L[i]); j = i + 1
            while j < min(len(L), i + 260):
                m2 = re.match(r'(?:## )?\s*(\d{1,2})\s*\.\s*[가-힣]', L[j])
                if L[j].startswith('## ') and '사업결합' not in L[j] or m and m2 and int(m2[1]) == int(m[1]) + 1: break
                j += 1
            out.append((i, j)); i = j; continue
        i += 1
    return out
def prior(L, a, b):
    """이 사이에 '전분기', '전기' 표가 시작되는 줄. 없으면 b"""
    for j in range(a + 1, b):
        if re.match(r'\s*(?:[(①-⑳\d.) ]{0,5})?전 ?(?:분기|기|반기)(?:말)?\s*(?:\||$|\)|중)', L[j]): return j
    return b
ANC = re.compile(r'(?:의|에 대한|,? ?Inc\.의?|,? ?LLC의?|,? ?Ltd\.의?|[㈜)가-힣]) ?(?:의결권 ?(?:있는|이 있는|을 가진) ?)?(?:보통주|지분|주식|발행 ?주식|경영권|구주)')
def before(z):
    """'…의 지분' 바로 앞의 이름들"""
    for m in ANC.finditer(z):
        t = z[max(0, m.start() - 70):m.start() + 1]; t = re.sub(r'(?:의|에)$', '', t) if m[0][0] in '의에' else t; t = re.sub(r'\s*및 그 종속기업(?:에)?$', '', t); t = re.sub(r'\s*\([^()]{0,40}\)$', lambda q: q[0] if '주)' in q[0] or '유)' in q[0] else '', t).rstrip(' ,')
        k = re.search(r'(?:(?:주식회사|유한회사|㈜|\(주\)) ?[가-힣A-Za-z0-9&·]{2,20}|[가-힣A-Za-z0-9&·]{2,20} ?(?:㈜|\(주\)|주식회사|유한회사)|[A-Z][A-Za-z&.,\- ]{3,50}|[가-힣A-Za-z0-9&·]{3,20})$', t)
        if k and not re.search(r'(?:구|舊|옛)[ ,.]*$', t[:k.start()]) and (re.search(r'㈜|\(주\)|주식회사|유한회사|[A-Z]', k[0])): yield k[0].strip()
def named(L, C, B):
    '''변동 표에 없는 곳: 사업결합 주석과 종속기업 주석이 올해 샀다고 적은 이름'''
    inb = {i for a, b in B for i in range(a, prior(L, a, b))}; N = []
    for i in C:
        l = L[i]; c = cells(l)
        if i in inb and len(c) > 1 and re.match(r'(?:피취득자에대한명칭|피취득(?:자|기업|회사)(?:명|의명칭)?|대상회사|회사명)$', sq(c[0])) and re.search('[가-힣A-Za-z]{2}', c[1]): N += [(x, i) for x in dict.fromkeys(c[1:]) if len(x) < 60 and not re.search(r'합계|주요|구분', x)]
        for z in re.split(r'(?<=[가-힣])\.\s*|\(\*?\d*\)|\(주\d\)', l):
            if len(z) > 600 or not re.search(r'2026|당 ?(?:3 ?)?(?:분기|반기|기)', z) or not re.search(r'지배력|종속기업|종속회사|사업결합|연결 ?(?:대상|범위)', z) or not re.search(r'취득|인수|양수', z) or re.search(r'예정|전기 ?중|관계기업으로|공동기업으로|처분|매각|상실|불균등|추가 ?출자', z): continue
            N += [(m, i) for m in before(z)]
    return N
@functools.lru_cache(maxsize=60000)
def norm(t):
    t = re.sub(r'[^가-힣A-Za-z0-9]', '', t).upper()
    for a, b in SAME: t = t.replace(a, b)
    return t
def has_(t, K): t = norm(t); return any(k in t for k in K)
def note(L, C, B, K, others, solo):
    """이 이름(K)의 연결된 날, 보탠 매출, 같이 들어온 재고와 자산"""
    o = {}; K2 = {id(K): {x.replace('케이지', 'KG') for x in K}}
    def has(t, KK=K): t = norm(t).replace('케이지', 'KG'); return any(k in t for k in ({x.replace('케이지', 'KG') for x in KK} if KK is not K else K2[id(K)]))
    CS = [i for i in C if has(L[i])]
    # 연결된 날: 이름과 날짜와 취득이 한 문장에 있는 것, 사업결합 표의 '취득일' 줄
    for i in CS:
        for z in re.split(r'(?<=[가-힣])\.\s*|\(\*?\d*\)', L[i]):
            if len(z) < 700 and not re.search('유동화', z) and has(z) and re.search(r'취득|지배력|편입|인수|양수|사업결합', z) and not re.search(r'예정|계획|전기 ?중', z):
                g = re.search(r'(?:간주 ?취득일|취득일(?:자)?(?:을|은|이|:)|지배력 ?획득일(?:은|을)?)[^.]{0,18}?' + D1.pattern, z); D = [iso(m) for m in D1.finditer(z) if not re.match(r'[^.,]{0,14}(?:이사회|결의|계약|체결|합의|공시)', z[m.end():])]
                D = [d for d in D if d[:4] == YR and d <= QE]
                if D: o.setdefault('f', D[0]); o.setdefault('z', re.sub(r'\s+', ' ', z).strip()[:240])
                if g and len(g.groups()) == 3:
                    q = iso([g[0], *g.groups()])
                    if q[:4] == YR and q <= QE: o['f'] = q
                    elif q[:4] < YR: o.pop('f', None); o['old'] = 1; break
        if 'f' in o or 'old' in o: break
    if 'f' not in o and any(re.search(r'(?:2025년|(?<!\d)25년|전(?:분|반)?기 ?중)[^.]{0,160}(?:취득|지배력|인수|편입)', L[i]) and not re.search('2026|당(?:분|반)?기 ?중', L[i]) for i in CS): o['old'] = 1
    mine = [(a, b) for a, b in B if any(a <= i < b for i in CS)] or ([x for x in B if YR in ' '.join(L[x[0]:x[1]][:40])] if solo and len(B) == 1 else [])
    for a, b in mine:
        e = prior(L, a, b); T = L[a:e]; multi = [n for n in others if any(has(t, n) for t in T)]
        # 여러 회사를 한 표에 적은 주석: 머리줄에서 제 칸을 찾는다
        def col(j, l):
            c = cells(l); v = [(q, val(x)) for q, x in enumerate(c) if val(x) is not None]
            if not v: return None
            if not multi:
                if len(v) > 1:
                    for h in range(j - 1, max(-1, j - 7), -1):
                        hc = cells(T[h]); q = [n for n, x in enumerate(hc) if has(x)]
                        if q and len(hc) >= len(v): w = q[0] - len(hc); return val(c[w]) if -w <= len(c) else None
                return v[0][1] if len(v) <= 2 or len(set(x for _, x in v)) == 1 else v[-1][1]
            for h in range(j - 1, max(-1, j - 60), -1):
                hc = cells(T[h]); q = [n for n, x in enumerate(hc) if has(x)]
                if q and len(hc) > 1 and not val(hc[-1]): w = q[0] - len(hc); return val(c[w]) if -w <= len(c) else None
                if len(hc) == 2 and any(has(hc[1], n) for n in others): return None
            return None
        for j, l in enumerate(T):
            c = cells(l); h = sq(c[0] if val(c[-1]) is not None and len(c) < 3 or len(c) < 2 else ' '.join(x for x in c[:-1] if val(x) is None)); u = None
            if 'f' not in o and re.match(r'(?:간주)?(?:취득|지배력획득|사업결합|인수)일(?:자)?(?:\(\*?\d*\))?$', sq(c[0])):
                D = [iso(m) for x in c[1:] for m in D1.finditer(x)]; D = [d for d in D if d[:4] == YR]
                if D and not multi: o['f'] = D[0]
                elif not D and not multi and re.search(r'2025', l): o['old'] = 1; break
            if 's' not in o and (z := said(l)) and (not multi or has(l)): o['s'], o['g'] = z; o['zs'] = l[:240]
            if 's' not in o and len(c) > 1 and AFTER.search(l) and re.search(r'수익|매출', h) and not re.search(r'이익\(손실\)|순손익|순이익', h.replace('수익(손실)', '')) and (v := col(j, l)) is not None and (u := unit(L, a + j)): o['s'] = v * u; o['zs'] = l[:240]
            elif 's' in o and 'g' not in o and len(c) > 1 and AFTER.search(l) and re.search(r'이익|손익', h) and (v := col(j, l)) is not None and (u := unit(L, a + j)): o['g'] = v * u
            if 's' not in o and AFTER.search(l) and re.search(r'다음과 ?같|매출|경영 ?성과|수익', l) and val(c[-1]) is None and not re.search(r'가정', l.split('이후')[0]):   # 머리글 아래 표
                for q in range(j + 1, min(len(T), j + 8)):
                    x = cells(T[q])
                    if q > j + 1 and re.search(r'가정|기초', T[q]): break
                    if re.match(r'(?:매출|영업수익|수익|피취득자의매출)', sq(x[0])) and len(x) > 1 and (v := col(q, T[q])) is not None and (u := unit(L, a + q)): o['s'] = v * u; o['zs'] = (l[:120] + ' ' + T[q])[:240]; break
                    hd = [n for n, y in enumerate(x) if re.match(r'매출|영업수익|수익', sq(y))]
                    if hd and len(x) > 2:
                        for r in T[q + 1:q + 5]:
                            y = cells(r)
                            if len(y) == len(x) and val(y[hd[0]]) is not None and (not multi or has(r)) and '가정' not in r:
                                if (u := unit(L, a + q)): o['s'] = val(y[hd[0]]) * u; o['zs'] = (l[:120] + ' ' + r)[:240]
                                break
                        break
            if 'iv' not in o and re.search(r'재고자산', h) and not re.search(r'평가|충당', h) and len(c) > 1 and (v := col(j, l)) and v > 0 and (u := unit(L, a + j)): o['iv'] = v * u
            if 'as' not in o and re.search(r'자산(?:의)?(?:합계|총계|계|총액)$|취득한자산합계|취득자산합계|자산총계', h) and not re.search(r'순자산|부채', h) and len(c) > 1 and (v := col(j, l)) and v > 0 and (u := unit(L, a + j)): o['as'] = v * u
            if 'pr' not in o and re.search(r'이전대가(?:합계|의합계|총액|계|,취득일의공정가치)?$|총이전대가$|이전대가합계', h) and len(c) > 1 and (v := col(j, l)) and v > 0 and (u := unit(L, a + j)): o['pr'] = v * u
            if 'np' not in o and len(l) < 700 and has(l) and (m := re.search(r'지분(?:율|의)?[^\d|]{0,14}(\d{1,3}(?:\.\d+)?) ?%|(\d{1,3}(?:\.\d+)?) ?%[^|]{0,14}(?:지분|취득)', l)): o['np'] = float(m[1] or m[2])
    # 요약재무정보 표의 줄: '취득 이후' 손익이라고 적은 것만 매출로 쓴다
    if 's' not in o or 'as' not in o:
        for i in CS:
            c = cells(L[i]); N = [q for q, x in enumerate(c) if val(x) is not None]
            if len(N) < 4 or not has(' '.join(x for x in c if val(x) is None)): continue
            hd = next((j for j in range(i - 1, max(-1, i - 60), -1) if re.search(r'매출|영업수익', L[j]) and re.search(r'자\s*산', L[j]) and '|' in L[j] and len([x for x in cells(L[j]) if val(x) is not None]) < 2), None)
            if hd is None: continue
            h = [sq(x) for x in cells(L[hd])]; w = len(h) - len(c); ix = lambda r: next((n - len(h) for n, x in enumerate(h) if re.match(r, x)), None); p = prior(L, hd - 4, i)
            if p < i and re.search('전', L[p][:12]): break
            u = unit(L, i, 90); s, as_ = ix(r'매출|영업수익|수익'), ix(r'자산')
            tail = ' '.join(x for x in L[i + 1:i + 45] if '|' not in x or re.match(r'\s*\(', x)); tail = re.split(r'전분기|전기말', tail)[0]; ft = ''.join(re.findall(r'\((?:\*|주)\s*\d*\)', c[0]))
            marks = [z for z in re.split(r'(?=\((?:\*|주)\s*\d*\))', tail) if re.search(r'이후', z[:170]) and re.search(r'손익|경영 ?성과|재무 ?성과|재무 ?정보|발생한 금액|매출', z[:170]) and re.search(r'취득|획득|편입|결합|인수|지배력', z[:170])]
            if re.search(r'취득 ?전 ?기간|1월 ?1일부터 ?9월', tail[:900]): marks = []
            okm = any((ft and any(m in z for m in re.findall(r'\((?:\*|주)\s*\d*\)', c[0]))) or has(z) for z in marks)
            if u and as_ is not None and 'as' not in o and -as_ <= len(c) and val(c[as_]): o['at'] = val(c[as_]) * u
            if u and s is not None and 's' not in o and okm and -s <= len(c) and val(c[s]) is not None: o['s'] = val(c[s]) * u; o['zs'] = L[i][:170] + ' ' + marks[0][:70]
            break
    return o
SUMH = {'s': re.compile(r'(?:총)?(?:매출|영업수익|수익)(?:액|합계)?(?:\(.*\))?$'), 'a': re.compile(r'(?:총)?자산(?:총액|총계|합계)?$'), 'g': re.compile(r'(?:당|분|반)?(?:기|분기|반기|당분기|당기)?(?:순이익|순손익|순손실|손익|이익)')}
def summ(L, C, K, self_=frozenset()):
    """종속기업 요약 재무정보 표에서 이 회사의 줄: (올해 9월까지 매출, 순이익, 자산, 원문 줄). 표의 매출 칸이 '-' 이면 0. 1년 전 표, 관계기업 표, 비지배지분 표는 쓰지 않는다. 연결 주석에 없으면 별도 주석의 종속기업 표"""
    S = set(C)
    def scan(idx):
        for i in idx:
            c = cells(L[i])
            if len(c) < 4 or '%' in L[i]: continue
            nm = [q for q, x in enumerate(c) if re.search(r'[가-힣A-Za-z]{2}', x)]; hit = next((q for q in nm[:3] if (kk := keys(re.sub(r'\((?:\*|주)[^)]*\)', '', c[q]))) & K or any(k in y and len(y) <= len(k) * 1.6 for k in K if len(k) > 5 for y in kk)), None)
            if hit is None or any(q > hit for q in nm): continue
            v = c[hit + 1:]
            if any(not re.fullmatch(r'[-–―]|\s*', x) and val(x) is None for x in v): continue
            hd = None
            for j in range(i - 1, max(-1, i - 80), -1):
                if L[j].startswith('## '): break
                h = [sq(x) for x in cells(L[j])]
                if len(h) > 2 and any(SUMH['s'].match(x) for x in h) and any(SUMH['a'].match(x) for x in h) and sum(val(x) is not None for x in h) == 0: hd = j; break
            if hd is None: continue
            h = [sq(x) for x in cells(L[hd])]; h = h[next((q for q, x in enumerate(h) if SUMH['a'].match(x)), 0):]
            if len(h) != len(v): continue
            top = ' '.join(L[max(0, hd - 14):hd]); near = [m for m in re.finditer(r'전 ?(?:분기|기|반기)말?|당 ?(?:분기|기|반기)말?|2025년|2026년', ' '.join(L[max(0, hd - 5):i]))]
            if re.search(r'관계기업|공동기업|피투자', ' '.join(L[max(0, hd - 4):hd])) and not re.search(r'종속', ' '.join(L[max(0, hd - 4):hd])): continue
            j = next((j for j in range(i - 1, max(-1, hd - 14), -1) if re.match(r'\s*(?:[(\[<①-⑳\d.) ]{0,5})?(?:당|전) ?(?:분기|기|반기)', L[j]) and '|' not in L[j][:8]), None)
            if j is not None and re.match(r'[^가-힣]*전', L[j]): continue
            u = unit(L, i, 90)
            if not u: continue
            g = lambda k: next((q for q, x in enumerate(h) if SUMH[k].match(x)), None); a, s_, n_ = g('a'), g('s'), g('g'); z = lambda q: None if q is None else 0.0 if re.fullmatch(r'[-–―]|\s*', v[q]) else round(val(v[q]) * u, 2)
            if not z(a) or z(s_) is None or z(s_) < 0: continue
            return z(s_), z(n_), z(a), L[i][:140]
        return None
    def turned():
        """회사 이름이 머리줄에 옆으로 놓이고 자산, 매출이 아래로 놓인 표 (구영테크). 당기 표가 먼저 나온다"""
        for i in C:
            h = cells(L[i])
            if not 2 <= len(h) <= 14 or any(val(x) is not None for x in h) or re.search(r'합계|주요', h[0]): continue
            q = next((q for q, x in enumerate(h[1:], 1) if (kk := keys(re.sub(r'\((?:\*|주)[^)]*\)', '', x))) & K or any(k in y and len(y) <= len(k) * 1.6 for k in K if len(k) > 5 for y in kk)), None)
            if q is None or re.search(r'(?:^|[^가-힣])전 ?(?:분기|기|반기)|2025년', ' '.join(L[max(0, i - 4):i])) or re.search(r'관계기업|공동기업', ' '.join(L[max(0, i - 4):i])) and not re.search('종속', ' '.join(L[max(0, i - 4):i])): continue
            o = {}
            for j in range(i + 1, min(len(L), i + 22)):
                c = cells(L[j])
                if len(c) != len(h) or any(keys(x) & K for x in c): break
                x = sq(c[0]); k = 's' if SUMH['s'].fullmatch(x) else 'a' if re.fullmatch(r'(?:총)?자산(?:총액|총계|합계)?', x) else 'g' if re.fullmatch(r'(?:당기|분기|당분기|반기)?순?(?:이익|손익|손실)(?:\(손실\))?', x) and '순' in x else None
                if k and k not in o: o[k] = 0.0 if re.fullmatch(r'[-–―]|\s*', c[q]) else val(c[q]); o['l' + k] = L[j][:140]
            u = unit(L, i + 1, 90)
            if u and o.get('a') and o.get('s') is not None and o['s'] >= 0: return round(o['s'] * u, 2), None if o.get('g') is None else round(o['g'] * u, 2), round(o['a'] * u, 2), o['ls']
        return None
    r = scan([i for i in C]) or turned()
    return r or scan([i for i in range(len(L)) if i not in S and has_(L[i][:120], K)])
def last(name, ev, L, D):
    """지난해 10~12월에 새로 합친 회사: 1년 전 3분기에는 없고 올해 3분기에는 있다. 매출은 종속기업 요약표의 1~9월 값(한 해 내내 합쳐 있었으니 그대로 이 회사의 매출이다). 그 표에서 매출을 읽은 곳만"""
    if not L: return []
    C = conn(L); G = []; self_ = keys(name); lo, hi = str(int(YR) - 1) + '1001', str(int(YR) - 1) + '1231'
    for i in ev:
        e = i.get('end') or ''
        if i.get('off') or i['ty'] != 'ma' or not lo <= e <= hi: continue
        n = re.sub(r' (?:외 ?)?(?:지분|영업|주식|사업) ?(?:취득|양수).*$', '', i['t']).strip(); K = keys(n) - self_; x = D.get(i['no'], ['', '', ''])[2]; F = form(x, i) if x else {}
        raw = dict(r[:2] for r in i.get('raw', []) if len(r) > 1); pp = F.get('p') if F.get('p') is not None else num(re.sub('%', '', raw.get('거래 뒤 지분율', '')) or '')
        if not K or not re.search(r'지분|주식', i['t'][len(n):]) or (pp or 0) < 50 or (F.get('b') or 0) >= 50 or re.search(r'종속|자회사|계열', sq(F.get('rel') or '')) or SPC.search(n) or re.search(r'신규 ?설립|법인 ?설립|설립 ?자본|설립 ?출자', (raw.get('취득 목적') or '') + F.get('T', '')[:300]): continue
        G.append(dict(n=short(n), K=K, p=pp, a=round(i['amt'] / 1e8, 3) if i.get('amt') else None, e=e, no=i['no'], z='', y=F.get('y')))
    PD = re.compile(r"(?:" + str(int(YR) - 1) + r"|'" + str(int(YR) - 1)[2:] + r")\s*[년.\-/]\s*(1[0-2])\s*[월.\-/]\s*(\d{1,2})")
    for i in C:
        for z in re.split(r'(?<=[가-힣])\.\s*', L[i]):
            m = PD.search(z)
            if len(z) > 500 or not m or not re.search(r'지배력|종속기업|종속회사|지분', z) or not re.search(r'취득|인수|양수|편입', z) or re.search(r'처분|매각|상실|설립|잔여|비지배|계약을 체결|합병|발생한 매출|말 ?기준|현재|예정', z): continue
            for n in before(z):
                K = keys(n)
                if K & self_ or SPC.search(n) or any(K & o['K'] for o in G): continue
                G.append(dict(n=short(n), K=K, e=f"{int(YR) - 1}{int(m[1]):02d}{int(m[2]):02d}", z=re.sub(r'\s+', ' ', z).strip()[:140]))
    for i in C:   # 사업결합 표의 줄: 이름 | 하는 일 | 2025.10.31 | 100 | 이전대가
        c = cells(L[i])
        if not 3 <= len(c) <= 9: continue
        q = next((q for q, x in enumerate(c) if q and (m := D1.fullmatch(x)) and lo <= iso(m) <= hi), None)
        if q is None: continue
        hd = next((cells(L[j]) for j in range(i - 1, max(-1, i - 6), -1) if len(cells(L[j])) == len(c) and re.search(r'취득일|사업결합일|지배력 ?획득일|인수일', L[j])), None)   # 바로 그 칸의 이름이 취득일인 표만. 결산일 2025.12.31 을 산 날로 읽지 않는다
        if not hd or not re.search(r'취득일|사업결합일|지배력획득일|인수일', sq(hd[q])) or re.search(r'관계기업|공동기업|처분|매각', ' '.join(L[max(0, i - 5):i])): continue
        d = iso(D1.fullmatch(c[q]))
        n = tidy(c[0]); K = keys(n) - self_
        if not K or SPC.search(n) or any(K & o['K'] for o in G) or not re.search(r'[가-힣A-Za-z]{2}', n): continue
        pp = next((num(x) for x in c[1:] if re.fullmatch(r'\d{1,3}(?:\.\d+)? ?%?', x) and 20 <= (num(x.replace('%', '')) or 0) <= 100), None)
        G.append(dict(n=short(n), K=K, p=pp, e=d, z=L[i][:140]))
    out = []
    for o in G:
        q = summ(L, C, o['K'], self_)
        if not q and o.get('y') and o['y'][1] > 0 and any(has_(L[j][:160], o['K']) and '|' in L[j] for j in C) and not any(y['n'] == o['n'] for y in out):   # 연결 주석에 이름은 있는데 매출 줄이 없는 곳. 크기는 공시에 적힌 산 회사의 지난해 매출로 잰다
            out.append({k: v for k, v in dict(n=o['n'], p=o.get('p'), a=o.get('a'), f=o['e'], no=o.get('no'), y=o['y'], z=o['z']).items() if v not in (None, '')}); continue
        if q and q[0] > 0 and not any(y['n'] == o['n'] for y in out): out.append({k: v for k, v in dict(n=o['n'], p=o.get('p'), a=o.get('a'), f=o['e'], no=o.get('no'), tv=q[0], tn=q[1], tz=q[3], z=o['z']).items() if v not in (None, '')})
    return out
def form(x, i):
    """취득결정 공시의 칸: 뒤 지분율, 앞 지분율, 회사와 관계, 산 회사의 지난해 자산과 매출"""
    R = V.split(x)[1]; o = {}; g = lambda r_, k: next((r for r in R if any(re.match(k, sq(z)) for z in r[:-1]) and re.search(r_, sq(r[0]))), None)
    def v(r, k): 
        if not r: return None
        n = next((q for q, z in enumerate(r) if re.match(k, sq(z))), None); return next((num(z) for z in r[n + 1:] if num(z) is not None), None) if n is not None else None
    got, aft = v(g(r'^2\.', r'(?:취득|양수)주식수'), r'(?:취득|양수)주식수'), v(g(r'^3\.', r'소유주식수'), r'소유주식수'); p = v(g(r'^3\.', r'지분비율'), r'지분비율')
    if p is not None and p <= 100.5: o['p'] = p
    if got and aft and p and got <= aft * 1.001: o['b'] = round(p * (1 - got / aft), 2) if got < aft * .999 else 0
    r = next((r for r in R if any(sq(z) == '회사와관계' for z in r)), None); o['rel'] = r[[sq(z) for z in r].index('회사와관계') + 1] if r and [sq(z) for z in r].index('회사와관계') + 1 < len(r) else ''
    TX = re.sub(r'최근 ?6월 ?이내[^|]{0,14}제3자 ?배정에 ?의한 ?신주 ?취득 ?여부|제3자 ?배정 ?증자 등 ?계획', '', ' '.join(' '.join(dict.fromkeys(r)) for r in R)); way = ' '.join(' '.join(r[1:]) for r in R if re.search(r'^\d+\.(?:취득|양수)방법', sq(r[0])))
    if o.get('b'):   # 뒤 주식수에서 이번 주식수를 뺀 것이 '전부터 가진 것'이 아닐 때: 구주와 신주를 함께 사면서 한쪽만 적었다 (DN오토모티브의 Heller, 에이피알의 브랜드501)
        if re.search(r'구주[^.]{0,60}(?:같은 ?날|별도로)[^.]{0,80}(?:신주|유상증자)|(?:신주|유상증자)[^.]{0,60}(?:같은 ?날|별도로)[^.]{0,80}구주', TX): o['b'] = 0; o['half'] = 1
        elif re.search(r'신주|유상증자|출자전환|신규출자', way + TX[:0]) or re.search(r'주식수는[^.]{0,80}신주', TX): o['bn'] = 1   # 새 주식을 받으면 앞 지분율은 셈으로 알 수 없다
        elif o['b'] < 5 and not re.search(r'기존 ?(?:보유|지분|주식)|기보유|보유하고 ?있|추가 ?취득|관계기업', TX): o['b'] = None
    j = next((j for j, r in enumerate(R) if '자산총계' in map(sq, r) and '매출액' in map(sq, r)), None)
    if j is not None:
        h = [sq(z) for z in R[j]]; un = next((UNIT.get(sq(m[1])) for q in range(j, max(0, j - 4), -1) for m in [UN.search(' '.join(R[q]))] if m), None)
        for r in R[j + 1:j + 5]:
            if len(r) == len(h) and re.match(r'당해|전년도|최근|직전|20\d\d', sq(r[0])) and un and (num(r[h.index('자산총계')]) or 0) > 0:
                o['y'] = [round(num(r[h.index('자산총계')]) * un, 1), round((num(r[h.index('매출액')]) or 0) * un, 1)]; break
    o['T'] = ' '.join(' '.join(r) for r in R if re.search(r'^\d+\.(?:취득|양수)(?:방법|목적)|투자판단|참고할', sq(r[0])))[:3000]; return o
HAND = json.load(open(H + '/newcohand.json', encoding='utf8'))
def hand(c, K): return [h for h in HAND.get(c, []) if any(k in x or x in k for k in keys(h['n']) | keys(h.get('also', '')) if k for x in K)]
def one(a):
    c, name, ev, src, dc = a; p = f'{src}/{c}.txt.gz'; L = gzip.open(p, 'rt', encoding='utf8', errors='replace').read().split('\n') if os.path.exists(p) else []; T = table(L); D = V.docs(dc, c) if ev else {}; G = []
    self_ = keys(name)
    # 1) 공시
    for i in sorted(ev, key=lambda i: (i.get('fix') or [[i['d']]])[0][0]):
        d0 = (i.get('fix') or [[i['d']]])[0][0]; e = i.get('end') or ''; old = i.get('old') if isinstance(i.get('old'), str) else ''
        if i.get('off') or max(e, d0) < YR + '0101' or i['ty'] != 'ma': continue
        n = re.sub(r' (?:외 ?)?(?:지분|영업|주식|사업) ?(?:취득|양수).*$', '', i['t']).strip(); K = keys(n); K = K - self_ or K
        if not K or re.search(r'지분 취득$', n) or not re.search(r'지분|주식', i['t'][len(n):]): continue
        x = D.get(i['no'], ['', '', ''])[2]; F = form(x, i) if x else {'T': '', 'rel': ''}; raw = dict(r[:2] for r in i.get('raw', []) if len(r) > 1)
        pp = F.get('p') if F.get('p') is not None else num(re.sub('%', '', raw.get('거래 뒤 지분율', '')) or ''); aim = raw.get('취득 목적') or raw.get('목적') or ''; goal = aim + ' ' + F['T']
        o = dict(n=short(n), K=K, p=pp, b=F.get('b'), bn=F.get('bn'), half=F.get('half'), a=round(i['amt'] / 1e8, 3) if i.get('amt') else None, r=i.get('pct') if i.get('of') == '자기자본' else None, d=d0, e=e, no=i['no'], sub=i.get('sub', ''), w=raw.get('하는 일') or raw.get('대상 회사가 하는 일') or '', y=F.get('y'), rel=F['rel'], goal=goal[:400], aim=aim, spc=bool(SPC.search(n)))
        G.append(o)
    for o in G:
        for h in hand(c, o['K']): o['K'] |= {k for k in keys(h.get('also', '')) if k}
        for l in L:   # '에스엠엘메디트리(現 유투엑스랩)'
            if re.search(r'\((?:현|現)', l) and has_(l, o['K']):
                for m in re.finditer(r'([가-힣A-Za-z0-9&]{2,20}(?:\(주\)|㈜)?)\s*\((?:현|現)[ ,.:]*(?:주식회사 |㈜|\(주\))?([가-힣A-Za-z0-9& ]{2,20})', l):
                    if keys(m[1]) & o['K']: o['K'] = o['K'] | keys(m[2])
    # 2) 분기보고서의 변동 표
    tabN = [(n, w, keys(n)) for m, n, w in T if m == 'new']; out = []
    hit = lambda A, B: any(x == y or len(min(x, y, key=len)) > 2 and (x in y or y in x) for x in A for y in B)
    for o in G:
        z = next(((n, w, k) for n, w, k in tabN if hit(o['K'], k)), None)
        if z: o['tab'] = z[1]; o['K'] = o['K'] | z[2]; o['n2'] = short(z[0])
    for n, w, k in tabN:
        if SPC.search(n) or any(hit(o['K'], k) for o in G): continue
        if BUY.search(w) and not NEW.search(w) and not SPL.search(w): G.append(dict(n=short(n), K=k, tab=w, spc=False, rel='', goal='', only=1))
    if L:
        C = conn(L); B = blocks(L, C); bad = re.compile(r'^(?:당사|회사|연결.{0,4}|지배.{0,4}|종속.{0,4}|동사?|해당|잔여|보유|발행|기존|비지배|상장|비상장|대한민국|구주|신주|주주|상환전환우선|전환|추가|나머지|일부|전체|총|의결권|주요|당기|당분기|피취득.{0,4}|취득.{0,4}|소유|종류|우선|유의적.*|자회사.{0,3})$')
        for n, i in named(L, C, B):
            n = short(n); K = keys(n)
            if not K or bad.match(key(n)) or bad.match(n) or SPC.search(n) or K & self_ or any(hit(o['K'], K) for o in G) or any(hit(k, K) for _, _, k in tabN) or len(key(n)) < 3: continue
            G.append(dict(n=n, K=K, spc=False, rel='', goal='', only=2))
    if any(not o['spc'] for o in G) and L:
        live = [o for o in G if not o['spc']]; uniq = {tuple(sorted(o['K'])) for o in live if o.get('tab') is not None or o.get('only') or (o.get('p') or 0) >= 50 and (o.get('b') or 0) < 50}
        J = None
        for o in live:   # 이름을 바꿨으면 새 이름으로도 찾는다 ('윌테크놀러지(주)에서 한솔윌텍(주)으로 사명이 변경')
            for l in L:
                if '에서' not in l or not re.search('사명|상호', l) or not has_(l, o['K']): continue
                for m in re.finditer(r'([^\s|.,]{2,30}(?: ?\(주\))?)에서 ([^\s|.,]{2,30}(?: ?\(주\))?)(?:으)?로 (?:사명|상호)', l):
                    if keys(m[1]) & o['K']: o['K'] = o['K'] | {key(re.sub('으$', '', m[2]))}; o['n2'] = short(re.sub('으$', '', m[2]))
        for o in live:
            o['nt'] = note(L, C, B, o['K'], [set(u) for u in uniq if not (set(u) & o['K'])], len(uniq) == 1 and tuple(sorted(o['K'])) in uniq)
            if J is None: J = re.sub(r'[^가-힣A-Za-z0-9]', '', ' '.join(L[i] for i in C if '종속' in L[i] or '|' in L[i])).upper()
            o['seen'] = any(k in J for k in o['K'])
            for i in C:
                c_ = cells(L[i])
                if len(c_) < 3 or not has_(c_[0] + ' ' + c_[1], o['K']): continue
                q = [x.replace('%', '').strip() for x in c_[1:]]; z = next(([x, y] for x, y in zip(q, q[1:]) if re.fullmatch(r'\d{1,3}(?:\.\d+)?|[-–]', x) and re.fullmatch(r'\d{1,3}(?:\.\d+)?|[-–]', y) and {x, y} - {'-', '–'}), None)
                w = [float(x) for x in q if re.fullmatch(r'\d{1,3}(?:\.\d+)?', x) and 20 <= float(x) <= 100] if '%' in L[i] else []
                if len(w) >= 2 and len([x for x in q if x in '-–']) >= 2 and o.get('tab') is None: o['two'] = 'old'; break
                if not z or any(x not in '-–' and not 20 <= float(x) <= 100 for x in z) or not ('%' in L[i] or any('.' in x or x == '100' for x in z)): continue
                o['two'] = 'in' if any(x in '-–' for x in z) else 'old'; break
    for m, n, w in T:
        if m == 'out' and not SPC.search(n): out.append([short(n), next((k for k, r in OUTK if re.search(r, w)), ''), re.sub(r'\s+', ' ', w)[:90]])
    if L:
        C = conn(L)
        for o in G:
            if not o['spc'] and (q := summ(L, C, o['K'], self_)): o['sm'] = q
    was = last(name, ev, L, D or (V.docs(dc, c) if ev else {}))
    return c, G, out, len(T), was
def judge(o):
    """남의 회사를 산 것인가, 이미 자회사인 곳인가, 새로 세운 것인가"""
    if o.get('only') == 2: return 'buy'
    rel = sq(o.get('rel')); g = o.get('goal') or ''; tab = o.get('tab'); b, p = o.get('b'), o.get('p')
    if tab is not None and NEW.search(tab) and '설립' not in sq(tab) and '신설' not in sq(tab) and (o.get('y') or [0, 0])[1] > 1 and b == 0: return 'buy'   # '신규출자'라고 적었지만 이미 장사하던 회사 (진시스템의 경보전기)
    if tab is not None and NEW.search(tab) and not re.search(r'지분 ?(?:인수|매입|취득)|구주', tab) and not re.search(r'인수|경영권', g): return 'new'
    if (b or 0) >= 50 and o.get('d'): return 'more'
    if tab is not None and BUY.search(tab): return 'buy'
    if tab is None and o.get('two') == 'in' and (o.get('nt') or {}).get('f') and (p or 0) >= 50 and not (b or 0) >= 50 and not re.search(r'계열|종속|자회사', rel): return 'buy'   # 원문을 못 받은 앞선 공시라도 보고서가 올해 지배했다고 적은 곳 (페스카로의 모트랩)
    kin = bool(re.search(r'계열|종속|자회사', rel)) or (b is None or b >= 20 and o.get('two') == 'old') and re.search(r'재무 ?구조|원소재|종속 ?(?:회사|기업)|출자 ?전환|증설|운영 ?자금|설비 ?투자|시설 ?투자|투자 ?재원', o.get('aim') or '')
    kin = kin or bool('종속회사' in sq(g) and re.search(r'재무 ?구조|증설|설비 ?투자|시설 ?투자|투자 ?재원', o.get('aim') or '') and (b is None or b > 0))
    if tab is None and re.search(r'계열|종속|자회사', rel) and (p or 0) >= 50 and not (o.get('nt') or {}).get('f') and not re.search(r'경영권 ?(?:확보|인수)', o.get('aim') or ''): return 'more'
    if o.get('two') == 'old' and kin and (o.get('b') or 0) < 50 and tab is None and not re.search(r'신규 ?편입', g): return 'more'
    if re.search(r'종속|자회사', rel) and not re.search(r'예정|편입 ?후', rel) or (b or 0) >= 50: return 'more'
    if re.search(r'(?:신규|현지) ?(?:법인|회사)[^.]{0,20}(?:설립|신설)|신규 ?설립|법인 ?설립|설립 ?자본|설립 ?출자|가칭', g + o['n']) and not (b or 0): return 'new'
    if re.search(r'종속 ?(?:회사|기업)(?:인|의|에|로서|,| )(?!.{0,6}(?:편입|전환|로 ?편입))|자회사(?:인|의|에 ?대한) |출자 ?전환|완전 ?자회사|지배력 ?강화', o.get('aim') or g) and not re.search(r'경영권 ?(?:확보|인수)|신규 ?편입', g) and (p or 0) >= 50: return 'more'
    if o.get('b') is None and not (not kin and re.search(r'인수|경영권|지배지분|최대주주', o.get('aim') or '') or rel == '-' and not re.search(r'현지|법인|생산 ?거점|공장', o.get('aim') or '')): return 'more' if kin and (p or 0) >= 50 else ''
    if (p or 0) >= 50: return 'buy'
    nt = o.get('nt') or {}; return 'buy' if (p or 0) >= 15 and nt.get('f') and (nt.get('s') is not None or o.get('two') == 'in') and not (b or 0) >= 50 else ''   # 절반이 안 돼도 지배한다고 적은 곳 (태광산업의 애경산업)
def lone(t, pr):
    """이전대가 줄에 금액이 하나뿐이고 그것이 pr 인가. 여러 회사를 나란히 적은 표에서는 어느 회사 것인지 모른다 (엔씨 JustPlay 1,411억은 딴 회사의 칸)"""
    for l in re.findall(r'(?m)^[^\n]*이전 ?대가[^\n]*\|[^\n]*$', t):
        v = [float(re.sub(r'[^\d.]', '', c)) for c in l.split('|')[1:] if re.fullmatch(r'\s*\(?[\d,]+(?:\.\d+)?\)?\s*', c)]
        if len(v) == 1 and any(abs(v[0] * u - pr) <= max(.6, pr * .001) for u in (1e-2, 1e-5, 1e-8)): return True
    return False
def main(src, dc):
    import multiprocessing as mp
    s = open(H + '/../public/prokr.js', encoding='utf8').read(); P = json.JSONDecoder().raw_decode(s[s.index('{'):])[0]; A = []; asof = ''
    for c, v in P['co'].items():
        f = H + f'/../public/evx/{c}.js'; X = {'i': []}
        if os.path.exists(f): t = open(f, encoding='utf8').read(); X = json.JSONDecoder().raw_decode(t[t.index(']=') + 2:])[0]; asof = max(asof, X['d'])
        A.append((c, v[0], [i for i in X['i'] if i['ty'] == 'ma'], src, dc))
    with mp.Pool(6) as pool: R = pool.map(one, A, chunksize=20)
    O = {}; n = collections.Counter(); dbg = []
    for c, G, out, t, was in R:
        n['표 있는 곳'] += t > 0; M = []
        for o in G:
            if o['spc']: continue
            k = judge(o); nt = o.get('nt') or {}; tab = o.get('tab')
            if not k or k == 'buy' and tab is None and (o.get('p') or 100) <= 50 and o.get('only') != 2 and not (nt.get('f') and (nt.get('s') is not None or o.get('two') == 'in')) or o.get('only') == 2 and o.get('two') == 'old': continue
            if not o.get('d') and (nt.get('old') and not nt.get('f') or o.get('only') and not nt.get('f') and nt.get('s') is None and o.get('two') != 'in') or False and not (nt.get('f') or '')[:4] == YR and not (nt.get('s') is not None): k = 'maybe'
            f = nt.get('f') or ''; e = o.get('e') or ''
            if e and e < YR + '0101' and not f or o.get('p') is not None and o['p'] < 20 and k == 'buy': continue
            if o.get('p') == 0: o['p'] = None
            if k == 'buy' and nt.get('old') and not nt.get('f') and o.get('two') == 'old' and o.get('d'): k = 'more'
            if k == 'buy' and o.get('d') and o['d'] < YR + '0101' and e > '20290000' and not nt.get('f'): continue   # 몇 해 앞에 낸 옛 공시의 먼 끝 날 (아모레퍼시픽의 코스알엑스)
            if k == 'buy' and o.get('d') and o['d'] < '20250101' and o.get('two') == 'old': k = 'more'
            if k == 'buy' and o.get('b') == 0 and (o.get('p') or 0) >= 99 and not (o.get('y') or [0, 0])[1] and o.get('a') and (tab is None or not BUY.search(tab)) and (q := nt.get('as') or nt.get('at')) and .97 < q / o['a'] < 1.03: k = 'new'
            c1 = tab is not None or o.get('only') == 2 or o.get('two') == 'in' and (not e or e <= QE) or k == 'buy' and bool(f) and o.get('seen') and (not e or e <= QE)
            z = dict(n=o.get('n2') or o['n'], k=k, p=o.get('p') if o.get('p') is not None else nt.get('np'), b=o.get('b'), bn=o.get('bn'), half=o.get('half'), a=o.get('a') or (round(nt['pr'], 1) if nt.get('pr') else None), an=int(not o.get('a') and bool(nt.get('pr'))), r=o.get('r'), d=o.get('d'), e=e, no=o.get('no'), sub=o.get('sub'), w=(o.get('w') or '')[:60], y=o.get('y'), c=int(c1))
            if k == 'buy' and c1: z.update(f=f if f <= QE else '', s=nt.get('s'), g=nt.get('g'), iv=nt.get('iv'), **{'as': nt.get('as') or nt.get('at')}, z=nt.get('zs') or nt.get('z') or tab, zf=nt.get('z') if os.environ.get('NEWCO') else None)
            if k == 'buy' and c1 and (q := o.get('sm')) and not (o.get('y') and o['y'][0] and not .15 < q[2] / o['y'][0] < 6) and not (o.get('y') and o['y'][1] > 1 and q[0] > o['y'][1] * 2.5): z.update(tv=q[0], tn=q[1], tz=q[3])
            if nt.get('f') and o.get('d') and o.get('b') and o['d'] > nt['f'] and (o['d'][:6] > nt['f'][:6]) and tab is not None and o['b'] >= 20 and nt.get('pr'): z['an'] = 1; z['a'], z['r'], z['mo'] = round(nt['pr'], 1), None, [[o['d'], o['a'], o['p'], o['e']]]; z['d'] = z['no'] = None; z['e'] = ''
            if z.get('as') and z.get('a') and z['as'] < z['a'] * .05: z['as'] = None
            if k == 'buy' and c1 and o.get('a') and nt.get('pr') and not o.get('b') and abs(nt['pr'] / o['a'] - 1) > .05: z['pr'] = round(nt['pr'], 1)   # 공시한 금액과 3분기보고서의 이전대가가 다른 것
            for q in ('s', 'g', 'iv', 'as'):
                if z.get(q) is not None: z[q] = round(z[q], 2)
            z['y1'] = int(k == 'more' and o.get('two') == 'in')
            z['K'] = o['K']; z['why_'] = f"{o.get('rel')}|{o.get('two')}|{tab}|{(o.get('goal') or '')[:70]}"; M.append(z)
        # 같은 회사를 여러 번에 산 것: 처음 지배하게 된 줄에 모은다
        F = []; sen = set()
        for z in sorted(M, key=lambda z: (z['d'] or '9', z['no'] or '')):
            if not z['d'] and z['k'] == 'buy' and z.get('a') and (w := next((y for y in F if y['k'] == 'buy' and y['d'] and y['a'] and abs(y['a'] / z['a'] - 1) < .006), None)):
                for q in ('f', 's', 'g', 'iv', 'as', 'z', 'tv', 'tn', 'tz'): w[q] = w.get(q) if w.get(q) is not None else z.get(q)
                w['c'] = max(w['c'], z['c']); w['n'] = z['n']; w['K'] |= z['K']; continue
            if not z['d'] and z['k'] == 'buy' and z.get('z') and len(z['z']) > 60 and z['z'][:200] in sen: continue
            sen.add((z.get('z') or '')[:200])
            w = next((y for y in F if y['K'] & z['K'] and (y.get('sub') or '') == (z.get('sub') or '')), None)
            if w and z['a'] and w['a'] and z['b'] == w['b'] and z['p'] != w['p'] and w['k'] == z['k'] == 'buy' and max(z['a'], w['a']) / min(z['a'], w['a']) < 1.6: w.update({q: z[q] for q in ('p', 'a', 'r', 'e', 'no')}); continue   # 같은 거래를 다시 낸 것 (KG스틸)
            if w and w['k'] in ('buy', 'new') and z['k'] in ('buy', 'more', 'new') and z['a'] and w['a'] and not (w['r'] == z['r'] and w['a'] == z['a']): w.setdefault('mo', []).append([z['d'], z['a'], z['p'], z['e']]); w['c'] = max(w['c'], z['c']); continue
            if w and w['a'] == z['a']: continue
            F.append(z)
            if z.get('y') and z['y'][0] > 3e6: z['y'] = None   # 단위를 잘못 적은 공시
        for z in list(F):
            for h in hand(c, z['K']):
                if h.get('drop'): F = [y for y in F if y is not z]
                for q, x in h.get('set', {}).items(): z[q] = x; z['an'] = 0 if q == 'a' else z.get('an', 0)
        OK_ = [keys(x[0]) for x in out if x[1] == 'sell']
        for z in F: z['gone'] = int(z['k'] == 'buy' and bool(z['c']) and any(z['K'] & q for q in OK_))
        F = [z for z in F if z['a'] or not any(y is not z and y['K'] & z['K'] and y['a'] for y in F)]
        for z in F:
            if z.get('y') and z['y'][0]:
                if z.get('as') and not z['y'][0] * .2 < z['as'] < z['y'][0] * 4: z['as'] = None
                if z.get('iv') and z['iv'] > z['y'][0] * 1.5: z['iv'] = None
            if z.get('iv') and z.get('as') and z['iv'] > z['as']: z['iv'] = None
            n[z['k']] += 1; n['연결 확인'] += z['k'] == 'buy' and z['c']; n['보탠 매출'] += z.get('s') is not None; n['재고'] += z.get('iv') is not None; z.pop('K')
            if z.get('a') and z.get('as') and z.get('an') and not z['as'] * .02 < z['a'] < z['as'] * 20: z['a'] = None   # 달러로 적은 값을 잘못 읽은 것 (대한광통신)
            for q in [q for q in z if z[q] in ('', None, [])]: z.pop(q)
        F = [z for z in F if z['k'] != 'maybe']; v = P['co'][c]; q0 = P['Q'].index('2026Q3') - v[6]; q4 = [(v[7][q0 - b] or [None] * 20) if 0 <= q0 - b < len(v[7]) else [None] * 20 for b in range(4)]; jr, ja = P['cols'].index('rev'), P['cols'].index('assets'); R4 = sum(q[jr] for q in q4) if all(q[jr] for q in q4) else None; AS = q4[0][ja]
        for z in F:
            if (z.get('r') or 0) >= 5 or R4 and ((z.get('s') or 0) >= R4 * .02 or (z.get('y') or [0, 0])[1] >= R4 * .05) or AS and max(z.get('a') or 0, z.get('as') or 0) >= AS * .05: z['m'] = 1; n['큰 것 ' + z['k']] += 1
        for z in F:
            if z.get('m') and z['k'] == 'buy' and not z.get('d') and not any(z.get(q) for q in ('a', 's', 'p')) and any(y is not z and y.get('m') and y.get('d') for y in F): z.pop('m')   # 산 회사에 딸려 온 회사들 (텔콘RF제약)
        for z in F:   # 싣는 꼴: 가볍게
            if not z.get('an'): z.pop('an', None)
            if not z.get('y1'): z.pop('y1', None)
            if not z.get('gone'): z.pop('gone', None)
            if z.pop('half', None) and not any(z['n'] == h['n'] for h in HAND.get(c, [])):   # 값도 한쪽 것뿐이다: 다른 쪽 공시가 있으면 더하고 없으면 비운다
                y = next((y for y in F if y is not z and y['n'] == z['n'] and y.get('a')), None)
                if y and z.get('a'): z['a'] = round(z['a'] + y['a'], 1); z['r'] = round(z['r'] + y['r'], 2) if z.get('r') and y.get('r') else None
                else: z.pop('a', None); z.pop('r', None)
                if z.get('r') is None: z.pop('r', None)
            if 's' in z: z['rv'] = z.pop('s')
            if 'g' in z: z['np'] = z.pop('g')
            if not os.environ.get('NEWCO'): z.pop('zf', None); z.pop('why_', None)
            if not z.get('m'): [z.pop(q, None) for q in ('z', 'y', 'w', 'mo', 'zf', 'tv', 'tn', 'tz')]
            elif z.get('z'): z['z'] = z['z'][:140]
            if z['k'] != 'buy': [z.pop(q, None) for q in ('y', 'w', 'mo', 'c', 'b', 'bn', 'half')]
        out = [[a, k_, '' if k_ else w_[:50]] for a, k_, w_ in out[:15]]
        S9 = sum((q[jr] or 0) for q in q4[:3]) if all(q[jr] for q in q4[:3]) else None; was += [dict(h['was']) for h in HAND.get(c, []) if h.get('was')] if c != '_' else []   # 산 달만 적힌 곳(날은 00)
        was = [z for z in was if not any(y['k'] == 'buy' and keys(z['n']) & keys(y['n']) for y in F)]   # 이미 자회사라 돈을 더 넣은 줄(more)은 막지 않는다 (구영테크의 Car Tech)
        for z in was: n['지난해 끝에 합친 곳'] += 1; v9 = z['tv'] if 'tv' in z else z['y'][1] * .75; z['m'] = 1 if S9 and .05 * S9 <= v9 <= S9 * 1.3 else 0
        was = [z for z in was if z['m']]; n['그 가운데 매출의 5% 넘는 곳'] += len(was)
        if F or out or was: O[c] = {**({'in': F} if F else {}), **({'out': out} if out else {}), **({'was': was} if was else {})}
    same = {}   # 산 회사가 같으면(어미와 자회사가 함께 상장) 들어온 재고도 같다: KG케미칼 주석의 재고를 KG스틸에도
    for o in O.values():
        for z in o.get('in', []):
            if z['k'] == 'buy' and z.get('iv') and z.get('no'): same.setdefault((z['n'], z['no'][:4]), z['iv'])
    for o in O.values():
        for z in o.get('in', []):
            if z['k'] == 'buy' and z.get('m') and not z.get('iv') and (q := same.get((z['n'], (z.get('no') or '')[:4]))): z['iv'] = q
    for c, o in O.items():
        L9 = [z for z in o.get('in', []) if z.get('pr')]
        if L9:
            t9 = gzip.open(f'{src}/{c}.txt.gz', 'rt', errors='replace').read(); [z.pop('pr') for z in L9 if not lone(t9, z['pr']) or not .5 < z['pr'] / z['a'] < 2]
    json.dump({'asof': asof, 'co': O}, open(os.environ.get('NEWCO') or H + '/../src/newco.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); print(len(O), '곳', dict(n), asof)
if __name__ == '__main__': main(*sys.argv[1:3])
