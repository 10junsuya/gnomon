#!/usr/bin/env python3
"""누구의 일인가: 3분기보고서의 종속기업 표와 관계기업 표에서 회사 이름을 갈라 두고, 사업의 내용에 적힌 줄이 어느 회사의 것인지 찾는다 (AI 없음)
kin(글) → {이름 열쇠: ['S' 종속 또는 'A' 관계, 적힌 이름]}, Owner(글, kin) .at(줄 차례) → 그 줄이 든 절의 회사 (없으면 None)"""
import re, collections
ORG = re.compile(r'㈜|\(주\)|주식회사|\(유\)|유한회사|유한공사|법인|조합|펀드|투자|Ltd|LTD|Inc\b|INC\b|Corp|CORP|Co\.|CO\.|COMPANY|Company|LLC|GmbH|B\.?V|S\.?A|Pte|PTE|Pty|S\.r\.l|Holding|HOLDING|LP\b|L\.P|JSC|PT\.? |Limited|LIMITED|有限公司|\(중국\)|\(베트남\)')
FN = re.compile(r'\s*(?:\((?:\*|주|注)[^()]*\)|\[(?:\*|주)[^\]]*\]|\*+\d*|(?:주|注) ?\d+\)?|\(\d{1,2}\)|\([가-힣]*(?:구|舊|전)[.:, ]*[^()]*\))+\s*$')
FORM = re.compile(r'\(주\)|㈜|주식회사|\(유\)|유한회사|\(재\)|\(사\)')
AL = [('에이치디', 'hd'), ('에이치에스', 'hs'), ('에이치엘', 'hl'), ('에스케이', 'sk'), ('엘엑스', 'lx'), ('엘지', 'lg'), ('엘에스', 'ls'), ('지에스', 'gs'), ('씨제이', 'cj'), ('디엘', 'dl'), ('케이비', 'kb'), ('케이지', 'kg'), ('비지에프', 'bgf'), ('엠엠에이', 'mma'), ('에스비에스', 'sbs')]
def key(s):
    z = re.sub(r'[^0-9a-z가-힣]', '', FORM.sub('', FN.sub('', s)).lower())
    for a, b in AL: z = z.replace(a, b)   # 한글로 적은 영어 이름 (엘엑스엠엠에이, LX MMA)
    return z
clean = lambda s: re.sub(r'\s+', ' ', FN.sub('', s)).strip()
BAD = re.compile(r'^(?:합 ?계|소 ?계|계$|기타|\(\+|사업|매출|자산|투자$|조합|원재료|순자산|비상장|상장$|신규|제외|연결|당사$|기초|기말|당기|전기|당분기|전분기|회사명|기업명|구 ?분|종속|관계|공동|대한민국|한국|미국|중국|일본|베트남|지분|소유|취득|장부|제조|판매|\d)|(?:기업|회사|기업명|합계|소계|손익|금액|자산|부채|자본|매출|이익|손실|비용|업종)$')
def kin(x, con=True):
    """표마다 앞의 글과 머리에 종속만 있으면 S, 관계나 공동만 있으면 A. 칸에 '종속기업', '관계기업'이라 적은 표는 그 줄부터"""
    V = collections.defaultdict(collections.Counter); NM = {}
    st = [m.start() for m in re.finditer(r'(?m)^=== ', x)]; x = x[st[0] if st else 0:st[1] if len(st) > 1 else len(x)]; sec = ''; pre = []; L = x.split('\n'); i = 0
    def put(c, k, w):
        c = clean(c); q = key(c)
        if len(q) >= 2 and len(c) <= 90 and not BAD.search(c) and re.search('[가-힣A-Za-z]{2}', c): V[q][k] += w; NM.setdefault(q, c)
    while i < len(L):
        l = L[i]
        if '|' not in l:
            if l.startswith('#'): sec = l; pre = []
            elif l.strip(): pre = (pre + [l.strip()[-160:]])[-2:]
            i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        T = [[c.strip() for c in z.split('|')] for z in L[i:j]]; hd = ' '.join(' '.join(r) for r in T[:2] if not any(re.search(r'\d,\d{3}', c) for c in r)); cx = (pre[-1] if pre else '') + ' ' + hd; note = '주석' in sec or re.match(r'## \d+\. ', sec)
        s9 = bool(re.search('종속', cx + sec)); a9 = bool(re.search('관계 ?(?:기업|회사)|공동 ?기업', cx + sec)); body = T[1:]; lab = None
        if re.search('지분율|소재지|업종|영업 ?활동|주요 ?사업|자산|장부|매출|취득|기초', hd + ' '.join(' '.join(r) for r in T[1:3])) and s9 != a9 and not re.search('특수 ?관계', cx + sec):
            for r in T:
                for a, c in enumerate(r):
                    if ORG.search(c) and len(c) < 60 or a == 0 and len(r) >= 3 and not re.search(r'^\(?[\d,.%()-]+\)?$', c): put(c, 'S' if s9 else 'A', 3 if note else 1)
        for r in T:   # 줄 머리에 갈래를 적은 표
            m = next((c for c in r[:2] if re.fullmatch(r'\W*(?:(?:종속|관계|공동)(?:기업|회사)|관계기업 ?(?:및|,|·) ?공동기업|공동기업 ?(?:및|,|·) ?관계기업|지배기업|기타.*|최상위.*|.*특수 ?관계자.*|대규모.*|유의적.*|주요 ?경영진.*)(?:\([^)]*\)|\W)*', c)), None)
            if m: lab = 'S' if '종속' in m else 'A' if re.search('관계 ?기업|관계 ?회사|공동', m) and '특수' not in m else None
            if lab:
                for c in r[:3]:
                    if ORG.search(c): put(c, lab, 2)
        i = j
    return {q: ['S' if v['S'] >= v['A'] else 'A', NM[q], v['S'], v['A']] for q, v in V.items()}
KA = '가나다라마바사아자차카타파하'; CI = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳'; RO = 'ⅠⅡⅢⅣⅤ'
MKR = [('A', re.compile(r'\s*()(?:■|□|◆|◈|▣)')), ('B', re.compile(r'\s*()(?:○|●|◎|◇|▷|▶|☞|o |ㅇ)')), ('C', re.compile(r'\s*()(?:\[|【|<|≪|《|〔)(?!단위|표)')), ('a', re.compile(r'\s*([ⅠⅡⅢⅣⅤ])')), ('b', re.compile(r'\s*([가나다라마바사아자차카타파하])\. ?')), ('c', re.compile(r'\s*(\d{1,2})\. ?(?!\d)')), ('d', re.compile(r'\s*\(?([가나다라마바사아자차카타파하])\)')), ('e', re.compile(r'\s*\((\d{1,2})\)')), ('f', re.compile(r'\s*(\d{1,2})\)')), ('g', re.compile(r'\s*([①-⑳])'))]
def nth(z): return KA.find(z) + 1 if z in KA else CI.find(z) + 1 if z in CI else RO.find(z) + 1 if z in RO else int(z)
def mark(z):
    for k, r in MKR:
        m = r.match(z)
        if m: return k, nth(m[1]) if m[1] else 0, z[m.end():]
    return None
NOCO = re.compile(r'부문|사업부?$|업$|^ㆍ|^-|[?]|니다|경로')
class Owner:
    """제목 줄을 차례로 쌓아 어느 회사의 절인지 본다. ■ ○ [ ] 는 같은 기호가 다시 나오면, 번호는 앞 번호의 다음 번호가 나오면 앞 제목이 끝난다. '1'로 시작하는 번호는 안으로 들어간 것"""
    def __init__(s, lines, K, me):
        s.o = []; st = []; me = key(me); s.K = K; s.me = me; names = {q for q, v in K.items() if (len(q) >= 3 or ORG.search(v[1])) and not NOCO.search(v[1])}
        def who(h):
            z = key(h)
            for n in range(min(len(z), 60), 1, -1):
                q = z[:n]
                if q == me: return me
                if q in names and (n >= 4 or z == q or ORG.search(h[:n + 8])): return q
            return None
        def push(k, n, w):
            nonlocal st
            if n == 0: i = next((i for i, a in enumerate(st) if a[0] == k), None)
            elif n == 1: i = next((i for i, a in enumerate(st) if a[0] == k and i == len(st) - 1), None)
            else: i = next((i for i in range(len(st) - 1, -1, -1) if st[i][0] == k and st[i][1] in (n - 1, n)), None)
            if i is not None: st = st[:i]
            st.append((k, n, w))
        for li, l in enumerate(lines):
            z = l.strip(); m0 = mark(z) if len(z) < 9 and '|' not in z else None
            if m0 and len(m0[2].strip()) <= 3 and li + 1 < len(lines) and '|' not in lines[li + 1] and len(lines[li + 1]) < 30 and not mark(lines[li + 1]): z += lines[li + 1].strip()   # 이름이 두 줄로 갈린 제목 ('○ 동 / 국제강(주)')
            if z.startswith('## '): st = []
            elif z and ('|' not in z or z.count('|') == 1 and '단위' in z):
                z = z.split('|')[0]; h = z; c = 0
                while c < 3 and len(h) > 1:
                    m = mark(h)
                    if not m: break
                    k, n, r = m; w = who(r[:60]); push(k, n, w); c += 1; h = r
                    q = re.search(r'(?:■|○) ?(?=\S)|(?<=[)\]가-힣]) (?=(?:가|1)\. |\(1\)|1\))', r[:70]); h = r[q.start():].strip() if q else ''
                if not c and len(z) < 34 and ORG.search(z) and not re.search(r'니다|습니|단위|기준|출처|\.$', z):
                    w = who(z)
                    if w and len(key(z)) - len(w) < 8: push('Z', 0, w)
            s.o.append(next((w for _, _, w in reversed(st) if w), None))
    def at(s, i): w = s.o[i]; return None if w is None or w == s.me else w
def fact(t, d=None):
    import json, os
    d = d or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'fact')
    try: s = open(f'{d}/{t}.js', encoding='utf8').read()
    except OSError: return {}
    return json.JSONDecoder().raw_decode(s, s.index(']=') + 2)[0]
nrm = lambda s: re.sub(r'[\s|]+', '', s)
class Doc:
    """글 하나에서 원문 줄을 찾아 그 줄의 회사를 말한다"""
    def __init__(s, x, K, me, biz=True):
        a, b = x.find('## II. '), x.find('## III. '); s.L = (x[a:b] if biz and 0 <= a < b else x).split('\n'); s.O = Owner(s.L, K, me); s.N = [nrm(l) for l in s.L]; s.K = K
        s.big = ''; s.at = []; 
        for i, n in enumerate(s.N): s.at.append(len(s.big)); s.big += n + '\n'
    def find(s, q):
        import bisect
        P = [nrm(p) for p in re.split(r' // |…', q)]; P = [p for p in P if len(p) >= 8] or [p for p in P if len(p) >= 4]
        for p in sorted(P, key=len, reverse=True):
            for w in (p, p[:60], p[-40:]):
                H = []; i = s.big.find(w)
                while i >= 0 and len(H) < 6: H.append(bisect.bisect_right(s.at, i) - 1); i = s.big.find(w, i + 1)
                if H: return H
        return []
    def own(s, q):
        H = s.find(q); W = {s.O.at(i) for i in H}; return (W.pop() if len(W) == 1 else None), H
def inname(g, K, me):
    """묶음 이름에 적힌 회사. 가장 긴 이름. 이 회사 이름이면 None"""
    P = [p for p in re.split(r', | > |/', g or '') if p]; mk = key(me)
    for p in reversed(P):
        z = key(p)
        if z == mk: return None
        for c in (z, key(re.sub(r'\(.*?\)|부문|사업부?$', '', p))):
            if c in K and len(c) >= 2 and not NOCO.search(K[c][1]): return c
        if ORG.search(p):
            for n in range(len(z) - 1, 2, -1):
                if z[:n] == mk: return None
                if z[:n] in K and not NOCO.search(K[z[:n]][1]) and re.match(r'및|와|연결|방산|항공|케미칼|큐셀|부문|외|[a-z]|그', z[n:]): return z[:n]
    return None
