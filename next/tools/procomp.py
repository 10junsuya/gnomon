#!/usr/bin/env python3
"""사업보고서에서 경쟁 회사와 점유율을 규칙으로 읽어요 (AI 없음).
쓰기: python3 procomp.py <보고서 폴더> <deal.json.gz> <cust.json.gz> <나갈 파일.json.gz>
k: share 회사별 점유율 표, own 우리 점유율만 적은 표, rev 경쟁사 매출을 견준 표, say 경쟁사를 적은 문장, me 우리 점유율을 적은 문장
who: org 바깥 기관, own 회사 스스로, calc 공시된 매출로 셈, none 출처를 안 적음"""
import collections, gzip, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prochk
from proshare import yearfill
from procust import LAW, Known, clean, good, norm, pieces, list_after, END
SHR = re.compile(r'점유[율률]|M ?/ ?S\b|시장 ?점유|점유 ?비율'); COMP = re.compile(r'경쟁 ?(?:사|업체|회사|기업|자|관계)|동종 ?업체|동업(?:사|체)|주요 ?업체|업체별|회사별|업계 ?현황|주요 ?(?:상장)?.{0,6}사 ?매출')
YR = re.compile(r"20\d\d|['’]?\d\d년|제? ?\d+ ?\(?(?:당|전)?\)? ?기|FY ?\d\d|당기|전기|전전기"); SUM = re.compile(r'^(?:총|소|합|누)? ?계$|^합 ?계|^총 ?|^전 ?체|^소 ?계|^시장 ?(?:규모|전체)|^업계 ?(?:전체|계)|Total$|^\\d+개사', re.I)
ETC = re.compile(r'^(?:기 ?타|그 ?외|나머지|Others?|기타 ?.{0,6})$', re.I); ME = re.compile(r'^(?:당 ?사|회사|자사|연결회사|당행|당 ?회사)(?:\(.*\))?$')
CUST = re.compile(r'매출 ?처|거래 ?처|고객|납품|판매 ?경로|수주|부문별|제품별 ?매출|품목별 ?매출|사업별|지역별|매입|주주|임원|연구|특허|종속|연결 ?대상|계열|유형 ?자산|요약|재무 ?(?:정보|현황)|제품 등|비율은|차지하는 비율')
SRC = re.compile(r'출 ?처|자 ?료|기준|통계|협회|조사|집계|공시|추정|근거|참고|발표|리서치|닐슨|IQVIA|아이큐비아|UBIST|유비스트|Gartner|IDC|Nielsen', re.I)
ORG = re.compile(r'협회|연합회|포털|검역본부|KOSIS|Airportal|Clarkson|항공정보|금융투자|예탁|심평원|평가원|조합|통계청|통계|공사|공단|금융감독원|금감원|진흥원|연구원|연구소|거래소|위원회|관세청|식약처|식품의약품안전처|국토교통부|산업통상자원부|과학기술정보통신부|농림|환경부|닐슨|Nielsen|아이큐비아|IQVIA|IMS|UBIST|유비스트|Gartner|가트너|IDC|Counterpoint|카운터포인트|Omdia|옴디아|TrendForce|트렌드포스|SNE|Frost|Euromonitor|유로모니터|Statista|Clarkson|클락슨|칸타|Kantar|GfK|Mordor|Yole|Techcet|TechInsights|링크아즈텍|마켓링크|마켓포인트|리서치|Research|Markets|코리안클릭|와이즈앱|한국신용평가|NICE|나이스|KDI|KOTRA|무역협회|KAMA|KAIDA|신문|일보|저널|뉴스|더벨|Bloomberg|블룸버그|에프앤가이드|Automotive News', re.I)
CALC = re.compile(r'전자 ?공시|DART|사업 ?보고서|감사 ?보고서|공시된|공시 ?자료|공시시스템|재무제표|각 ?사 ?공시|분기 ?보고서|매출액 ?기준'); OWN = re.compile(r'자체|내부|당사 ?(?:의 ?)?(?:추정|추산|집계|제시|자료|조사|분석|산정|기준|파악)|회사 ?(?:추정|자료|내부|제시)|추정|추산|당사자료|자사|당사에서')
n_ = lambda s: re.sub(r'\s+', ' ', s).strip()
def num(s):
    s = re.sub(r'\s', '', s); m = re.fullmatch(r'(?:약)?\(?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(%|％)?\)?(?:내외|수준|이상|미만)?', s); return float(m[1].replace(',', '')) if m else None
EMP = lambda s: s.strip() in ('-', '', '－', '–', 'N/A', '미공개', '미집계')
def source(near):
    """누가 조사한 숫자인지"""
    S = [l[:260] for l in near if SRC.search(l) and re.match(r'^\W*(?:※|\*|주|\(|\[|-|출 ?처|자 ?료|상기|위 |참고|근거|산출)', l) and (len(l) < 260 or re.match(r'^\W*(?:※|\*|주|출 ?처|자 ?료)', l)) and not re.match(r'^\W*[가-하\d]{1,2}\)?\s?\)', l) or re.search(r'출 ?처 ?[:：]|자료 ?[:：]', l)]; t = ' '.join(S)[:500]
    if not t: return 'none', ''
    q = next((l for l in S if re.search(r'출 ?처|자 ?료|근거|추정|통계|기준', l)), S[0])[:160]
    if re.search(r'공신력.{0,30}(?:없|어렵)|파악.{0,10}어렵', t): return 'own', q
    if OWN.search(t) and not ORG.search(re.sub(r'당사.{0,30}(?:추정|자료)', '', t)): return 'own', q
    if CALC.search(t): return 'calc', q
    if ORG.search(t): return 'org', q
    if OWN.search(t): return 'own', q
    return 'none', q
def grid(R):
    k = 0
    def yrow(r):   # 숫자만 있는 칸이 모두 연도인 줄. 두 자리 숫자는 잇따른 해일 때만 (44 | 43 | 43 은 점유율)
        q = [c.strip() for c in r if num(c) is not None]; t = [int(c) for c in q if re.fullmatch(r'\d\d', c)]
        return all(re.fullmatch(r'(?:20)?\d\d', c) for c in q) and (not t or len(t) > 1 and all(15 <= v <= 30 for v in t) and all(abs(u - v) == 1 for u, v in zip(t, t[1:])))
    while k < min(3, len(R)) and yrow(R[k]): k += 1
    if not k or k >= len(R): return None
    W = max(len(r) for r in R[k:]); h = [n_(c) for c in R[0]]
    if k >= 2:
        s = [n_(c) for c in R[1]]
        if len(s) == len(h): h = [a if a == b else a + ' ' + b for a, b in zip(h, s)]
        else:
            y = [i for i, c in enumerate(h) if YR.search(c)] or list(range(1, len(h)))
            if len(s) % len(y) == 0 and y == list(range(y[0], y[0] + len(y))): q = len(s) // len(y); h = h[:y[0]] + [h[y[a // q]] + ' ' + s[a] for a in range(len(s))] + h[y[-1] + 1:]
            elif len(s) + 1 == W: h = [h[0]] + s
            else: return None
    if len(h) != W: return None
    return h, [[n_(c) for c in r] for r in R[k:]], k, W
def who_is(c, K, me):
    if ME.match(re.sub(r'\s', '', c)): return 'me'
    c = clean(c)
    if ME.match(c): return 'me'
    k = norm(re.sub(r'\(.*?\)', '', c)) or norm(c)
    if k and (k == norm(me) or len(k) > 2 and norm(me).startswith(k)): return 'me'
    return K.why(c)
def yr(h):
    m = re.search(r"20(\d\d)|['’]?(\d\d)(?:년|\.\d)|FY ?(\d\d)|제? ?(\d+) ?\(?(?:당|전)?\)? ?기", h); return int(next(g for g in m.groups() if g)) if m else None
def newest(z):
    Y = [yr(h) for h in z['y']]
    if len(Y) > 1 and all(Y) and len(set(Y)) == len(Y) and Y[0] < Y[-1]:
        o = sorted(range(len(Y)), key=lambda i: -Y[i]); z['y'] = [z['y'][i] for i in o]
        for t in z['r']: t[3] = [t[3][i] if i < len(t[3]) else None for i in o]
    return z
def table(R, pre, post, K, me, cust):
    g = grid(R)
    if not g: return []
    h, B, k0, W = g; near = pre[-3:]; head = ' '.join(near)[-260:]; T = ' '.join(h) + ' ' + head
    title = next((l for l in reversed(near) if len(l) > 3 and not re.match(r'^\W*단위|^\W*기준일', l)), '')[-90:]
    if CUST.search(title[-60:]) and not re.search(r'시장 ?점유|경쟁', title[-60:]): return []
    hs = SHR.search(T); hc = COMP.search(head)
    if not hs and not hc: return []
    out = []; w, q = source(near[-1:] + post[:4])
    # A. 줄마다 회사
    full, prev = [], [''] * W
    for x, r in enumerate(B):
        if len(r) > W or re.match(r'^\W*(?:출 ?처|자 ?료 ?[:：]|주 ?\d*\)|※)', r[0]): continue   # 표 안에 적힌 출처 줄
        r = prev[:W - len(r)] + r if W - len(r) <= 2 else None
        if not r: continue
        prev = r; full.append((x, r))
    def rows_of(j):
        nm = [(x, r, clean(r[j]) if not ME.match(re.sub(r'\s', '', r[j])) else '당사', who_is(r[j], K, me)) for x, r in full]; return nm
    best = None
    for j in range(min(3, W - 1)):
        nm = rows_of(j); kn = [z for z in nm if z[3] and z[3] != 'anon' and not SUM.match(z[2])]
        if len({z[2] for z in kn}) >= 2 and (best is None or len(kn) > best[1]): best = (j, len(kn), nm)
    if best:
        j, _, nm = best; val = [i for i in range(W) if i != j and sum(num(r[i]) is not None or EMP(r[i]) for _, r in full) >= len(full) * .7 and any(num(r[i]) is not None for _, r in full) and not re.search(r'순 ?위|Rank|번호|압력|bar|설립|결산|증감|성장|CAGR|비고|차이|지분', h[i])]
        if not any(z[3] == 'me' for z in nm) and not re.search(r'시장|경쟁|업계|국내|글로벌|세계|동종|주요', title): return []
        ci = {norm(z[2]) for z in nm if z[3]}
        if len(ci & cust) >= 2 and len(ci & cust) >= len(ci) * .5 and not any(z[3] == 'me' for z in nm): return []
        sh = [i for i in val if SHR.search(h[i]) or re.search(r'비 ?율|비 ?중|%', h[i])]
        if not sh and hs and not re.search(r'매출|금액|수량|대수|실적', ' '.join(h[i] for i in val)): sh = [i for i in val if all((num(r[i]) or 0) <= 100 for _, r in full)]
        use = sh or [i for i in val if re.search(r'매출|금액|실적|수량|판매|AUM|자산', h[i] + ' ' + title)]
        if not use: use = val if hc else []
        if use:
            kind = 'share' if sh and (hs or hc) else 'rev'; tab = []
            if kind == 'rev' and (sum(z[3][:2] in ('co', 'de', 'la') for z in nm) < 2 or not re.search(r'매출|실적|수주|판매|시장|자산|AUM', title + ' '.join(h[i] for i in use))): return []
            for x, r, c, y in nm:
                if not c or SUM.match(c.replace(' ', '')) or EMP(c): continue
                if len(c) > 40 or num(c) is not None or YR.match(c): continue
                v = [num(r[i]) for i in use]
                if all(a is None for a in v): continue
                tab.append([('me' if y == 'me' else 'etc' if ETC.match(c) else ''), c, ' '.join(dict.fromkeys(z for z in r[:j] if z and z != c and not re.fullmatch(r'\d{1,3} ?위?', z))), v[:6], k0 + x])
            seg = collections.defaultdict(float)
            for m, c, s, v, _ in tab: seg[s] += v[0] or 0
            ok = 0
            if kind == 'share':
                if any(a > 102 for a in seg.values()): return []
                if len(tab) < len([1 for z in nm if not SUM.match(z[2].replace(' ', ''))]) * .8: return []
                ok = 1 if all(abs(a - 100) <= 1.5 for a in seg.values()) else 0
            if len({t[1] for t in tab if t[0] != 'etc'}) >= 2: return [{'k': kind, 't': title, 'y': [h[i] for i in use][:6], 'r': tab, 'who': w, 'src': q, 'ok': ok, 'me': any(t[0] == 'me' for t in tab)}]
        return []
    # B. 칸마다 회사
    hc2 = [(i, clean(re.sub(r'(?:20\d\d년?|제? ?\d+기)', '', c)), who_is(c, K, me)) for i, c in enumerate(h) if i]
    if sum(bool(y) for _, _, y in hc2) >= 2 and hs:
        res = []
        for x, r in full:
            if not (SHR.search(r[0]) or SHR.search(title[-40:]) or YR.search(r[0])): continue
            v = [(c, y, num(r[i])) for i, c, y in hc2 if num(r[i]) is not None and not SUM.match(c.replace(' ', ''))]
            if len(v) >= 2 and all(a <= 100 for *_, a in v) and sum(a for *_, a in v) <= 102: res.append((x, r[0], v))
        if res:
            res = [z for z in res if SHR.search(z[1])] or res; res = sorted(res, key=lambda z: -(int(re.search(r'20\d\d', z[1])[0]) if re.search(r'20\d\d', z[1]) else 0))[:3]; N = [c for c, *_ in res[0][2]]
            tab = [[('me' if y == 'me' else 'etc' if ETC.match(c) else ''), c, '', [dict((a, b) for a, _, b in z[2]).get(c) for z in res], k0 + res[0][0]] for c, y, _ in res[0][2]]
            return [{'k': 'share', 't': title, 'y': [z[1] for z in res], 'r': tab, 'who': w, 'src': q, 'ok': 1 if abs(sum(t[3][0] or 0 for t in tab) - 100) <= 1.5 else 0, 'me': any(t[0] == 'me' for t in tab)}]
        return []
    # C. 우리 점유율만
    if not SHR.search(title[-60:] + ' '.join(h)): return []
    if re.search(r'목표|전망|예상|확대|향상', title[-40:]): return []
    sh = [i for i in range(1, W) if SHR.search(h[i])] or ([i for i in range(1, W) if YR.search(h[i])] if SHR.search(title[-60:]) else []); tab = []
    P = re.search(r'%', ' '.join(near[-2:]) + ' '.join(h)) or any('%' in c for _, r in full for c in r)
    for x, r in full:
        if sh and not SHR.search(' '.join(h[i] for i in sh)) and any(SHR.search(y[0]) for _, y in full) and not SHR.search(' '.join(r[:min(sh)])): continue
        v = [num(r[i]) for i in sh]; lab = [c for c in dict.fromkeys(r[:min(sh)] if sh else []) if c and not EMP(c)]
        if not v or all(a is None for a in v) or any(a is not None and a > 100 for a in v) or not P: continue
        if any(SUM.match(c.replace(' ', '')) for c in lab) or re.search(r'매출|규모|수량|금액|순위|업체 ?수|회사 ?수|인원|매장 ?수', ' '.join(lab)) or prochk.CHG.search(' '.join(lab)): continue
        if re.match(r'^\W*(?:출 ?처|자료|주 ?\d+\)|※|\*)', ' '.join(lab)): continue
        tab.append(['me', ' > '.join(lab), '', v[:6], k0 + x])
    sh0 = [i for i in sh if not re.search(r'경쟁사|타사|생산 ?비율|판매 ?비율|Rank|순위', h[i])]
    if len(sh0) < len(sh): tab = [t[:3] + [[a for a, i in zip(t[3], sh) if i in sh0], t[4]] for t in tab]; sh = sh0; tab = [t for t in tab if t[3] and any(a is not None for a in t[3])]
    ro = [who_is(t[1], K, me) for t in tab]
    if 'me' in ro and len(tab) >= 3 and (re.search(r'업체별|회사별|경쟁', title) or sum(bool(o) for o in ro) >= 2):   # 회사별 표인데 아는 이름이 적었던 것
        for t, o in zip(tab, ro): t[0] = 'me' if o == 'me' else 'etc' if ETC.match(t[1]) else ''
        a = sum(t[3][0] or 0 for t in tab); return [{'k': 'share', 't': title, 'y': [h[i] for i in sh][:6], 'r': tab, 'who': w, 'src': q, 'ok': 1 if abs(a - 100) <= 1.5 else 0, 'me': True}] if a <= 102 else []
    tab = [t for t in tab if not re.search(r'(?:^|> )기 ?타(?:$|\(| )|경쟁', t[1])]
    if len({c for c in (norm(re.sub(YR, '', h[i])) for i in sh) if c and K.why(c)[:2] == 'co'}) >= 2: return []
    if len(tab) > 1 and all(YR.match(t[1]) for t in tab): tab = [['me', '', '', [t[3][0] for t in tab][:6], tab[0][4]]]; hh = [YR.search(' '.join(r[:2]))[0] for _, r in full if YR.search(' '.join(r[:2]))][:6]; return [{'k': 'own', 't': title, 'y': hh, 'r': tab, 'who': w, 'src': q, 'ok': 0, 'me': True}] if len(hh) == len(tab[0][3]) else []
    for t in tab: t[1] = ' > '.join(c for c in t[1].split(' > ') if num(c) is None and not re.fullmatch(r'시장 ?점유[율률]?.{0,12}|점유[율률].{0,14}', c))
    if tab and not (len(tab) > 2 and abs(sum(t[3][0] or 0 for t in tab) - 100) < 1): return [{'k': 'own', 't': title, 'y': [h[i] for i in sh][:6], 'r': tab, 'who': w, 'src': q, 'ok': 0, 'me': True}]
    return []
YEAR = 2025
AC = re.compile(r'(?:주요 ?|국내 ?|해외 ?|글로벌 ?|직접 ?)*(?:경쟁 ?(?:사|업체|회사|기업|자)|동종 ?업체)(?:로는|로서는|으로는|는|은|로|으로|에는)[ :]+')
AB = re.compile(r'(?:와|과|이|가|등이|등과|등의|들과) ?(?:서로 |치열하게 |직접적으로 |주로 |함께 )*(?:경쟁을 |경쟁 ?(?:하고|중|관계|구도|체제|을 하|업체|사)|과점|시장을 (?:양분|분할|주도|점유|과점))')
NOC = re.compile(r'고객|매출 ?처|납품|공급 ?받|대비|보다|비해|달리|차별|없습니다|없으며|어렵|목표|벤치마킹|공급하|협력|제휴')
LAND = re.compile(r'^(?:현재 |주로 )?(?:미국|일본|독일|중국|대만|프랑스|영국|스위스|이탈리아|네덜란드|스웨덴|덴마크|핀란드|노르웨이|이스라엘|국내|해외|한국|오스트리아)(?:에서|에)?(?:의|에는|는|:| 업체인|기업인|계| 기업)?\s')
GENC = re.compile(r'제품|업체|기업|회사|대기업|중소|브랜드|시장|외산|수입|다국적|글로벌|메이커|기술|방식|제조|업계|다수|소수|국가|국내|해외|개사|총 ?\d|경우|분야|부문')
def names(t, i, K, me):
    t = re.sub(r'^.{1,20}(?:을|를) (?:비롯|포함)(?:하여|해|한) ', '', t)
    N = []; kn = 0
    for y in list_after(t, i, 'say'):
        n = LAND.sub('', y['n']); n = re.sub(r'\s?\((?:미국|일본|독일|중국|대만|프랑스|영국|한국|스위스)\)$', '', n); wy = K.why(n)
        if norm(n) == norm(me) or ME.match(n) or not n: continue
        if wy: kn += 1; N.append(n)
        elif good(n) == 1 and len(n) <= 14 and n.count(' ') <= 1 and not GENC.search(n) and not re.search(r'(?:은|는|을|를|의|에|며|고|다)$', n): N.append(n)
    return N if kn else []
MINE1 = re.compile(r'(?:당사|당 회사|자사|당행|연결회사)(?:의|는|가)[^%.]{0,60}?점유[율률](?:은|는|이|을)?[^%\d]{0,18}(\d{1,3}(?:\.\d+)?) ?%'); MINE2 = re.compile(r'(?:당사|당 회사|자사|당행|연결회사)(?:의|는|가)[^%.]{0,60}?(?<![\d.])(\d{1,3}(?:\.\d+)?) ?%[^%\d,]{0,16}점유[율률]')
def says(l, i, K, me):
    out = []
    for z in re.split(r'(?<=다)\.\s*|(?<=음)\.\s*|\s?[①-⑳•▶■□○●◆※]\s?', l):
        if len(z) < 8 or len(z) > 500: continue
        for m in AC.finditer(z):
            t = z[m.end():m.end() + 260]; e = END.search(t, 2); t = t[:e.start()] if e else t
            if NOC.search(t): continue
            N = names(t, i, K, me)
            if N: out.append((N, z))
        for m in AB.finditer(z):   # A, B 등이 시장을 주도 / A, B 등과 경쟁
            t = re.sub(r'\s*등$', '', z[max(0, m.start() - 200):m.start()]).strip(); P = []
            if NOC.search(z[max(0, m.start() - 60):m.end() + 10]): continue
            for p in reversed(pieces(re.sub(r'(?<=[가-힣A-Za-z)])(?:와|과) (?=[가-힣A-Z(㈜])| 및 ', ', ', t))):
                q = LAND.sub('', clean(p)); w = q.split(' ')
                hit = next((' '.join(w[x:]) for x in reversed(range(len(w))) if K.why(' '.join(w[x:]))[:2] in ('co', 'de', 'la') or x == 0 and K.why(q) == 'en'), None)
                if not hit or good(hit) != 1: break
                if norm(hit) != norm(me): P.append(hit)
                if hit != q: break
            if len(P) >= 2: out.append((P[::-1], z))
        if SHR.search(z) and not re.search(r'목표|전망|예상|확대할|달성할|계획|합산|상대 비율|수출하고', z):
            m = MINE1.search(z) or MINE2.search(z)
            if m and re.match(r'.{0,8}(?:을|를)? ?(?:기록한|가지고 있는|가진|보유한|차지하는|차지하였던|점유한) ?(?!것)[A-Z가-힣(㈜]', z[m.end():]): m = None   # 뒤에 오는 다른 회사의 점유율
            if m and re.search(r'\(점유[율률]|업종은|전체 시장의', m[0]): m = None
            if m and not re.search(r'업체|대기업|상위|경쟁사|타사|합계|고객사|기업들', m[0]) and float(m[1]) <= 100: out.append((float(m[1]), z))
    return out
def repair(z, R):
    """해마다 1위, 2위, 3위의 회사 이름이 따로 적힌 순위표. 줄이 아니라 이름으로 해를 이어요 (대한조선: 2025년 15.7%의 앞은 10.3%가 아니라 12.8%)"""
    if z['k'] not in ('share', 'own', 'rev') or len(z['y']) < 2: return
    P = {}
    for t in z['r']:
        c = R[t[4]]; q = []
        while c:   # 이름 | (금액) | 점유율 | (순위) 가 해마다 되풀이
            k = len(c) - 1
            while k >= 0 and (num(c[k]) is not None or EMP(c[k])): k -= 1
            if k < 0 or k == len(c) - 1 or not c[k]: break
            v = c[k + 1:]; pc = next((x for x in v if '%' in x), v[0] if len(v) == 1 else None)
            if pc is None or num(pc) is None: break
            q.insert(0, (clean(c[k]), num(pc))); c = c[:k]
        P[t[4]] = q
    m = min(map(len, P.values())) if P else 0
    if m < 2 or m > len(z['y']) + 2: return
    if all(len({norm(c) for c, _ in q[-m:]}) == 1 for q in P.values()): return   # 한 줄의 이름이 해마다 같으면 그대로가 맞아요
    Y = collections.defaultdict(dict)
    for t in z['r']:
        for k, (c, v) in enumerate(P[t[4]][-m:]): Y[t[2], k].setdefault(norm(c), v)
    for t in z['r']: t[3] = [Y[t[2], k].get(norm(t[1])) for k in range(min(m, len(z['y'])))]
def read(text, K, me, cust):
    L = [re.sub(r'[ \t]+', ' ', x.strip()) for x in text.split('\n')]; out = []; i = 0; pre = []
    for i, l in enumerate(L):
        P = [(p, clean(c)) for p, c in prochk.rivals(l)]; P = [(p, c) for p, c in P if prochk.firm(c, K.why(c)) and norm(c) != norm(me)]
        if P: out.append({'k': 'say', 'l': i, 'z': l[:300], 'n': list(dict.fromkeys(c for _, c in P)), 'pr': [list(x) for x in P]})
    i = 0
    while i < len(L):
        if '|' not in L[i]:
            pre.append(L[i])
            for a, z in says(L[i], i, K, me):
                s = {'l': i, 'z': z[:300]}
                if isinstance(a, float):
                    o = [int(v) for v in re.findall(r'20\d\d', z)]
                    if o and max(o) < YEAR - 1: continue   # 두 해 넘게 지난 숫자
                    w = 'org' if re.search(r'출 ?처', z) and ORG.search(z) else 'own' if OWN.search(z) else 'org' if ORG.search(z) and re.search(r'자료|조사|통계|기준|산정', z) else 'none'; out.append(dict(s, k='me', v=a, who=w, src=''))
                else: out.append(dict(s, k='say', n=a))
            i += 1; continue
        j = i
        while j < len(L) and '|' in L[j]: j += 1
        a = i; un = []
        while a < j and re.search(r'기준일|단 ?위\s*[:;]', L[a]): un.append(L[a]); a += 1
        post = []; q = j
        while q < len(L) and q < j + 4 and '|' not in L[q] and not re.match(r'^\(?[가-하\d]{1,2}[).]', L[q]): post.append(L[q]); q += 1
        R = [[c.strip() for c in l.split('|')] for l in L[a:j]]
        if len(R) >= 2:
            for z in table(R, pre + un, post, K, me, cust):
                repair(z, R)
                newest(z); FU = [k for k, h in enumerate(z['y']) if re.search(r'\(E\)|예상|전망|목표|추정', h)]
                if FU:   # 앞날의 값은 안 써요
                    z['y'] = [h for k, h in enumerate(z['y']) if k not in FU]
                    for t in z['r']: t[3] = [v for k, v in enumerate(t[3]) if k not in FU]
                if sum(bool(re.fullmatch(r'(?:미국|중국|일본|홍콩|대만|베트남|태국|러시아(?: ?연방)?|인도(?:네시아)?|독일|프랑스|영국|싱가포르|말레이시아|필리핀|캐나다|호주|이탈리아|스페인|폴란드|멕시코|브라질|한국|유럽|미얀마|카자흐스탄|우크라이나|네덜란드|스위스)', t[1].strip())) for t in z['r']) >= 3: continue   # 나라별 수출 비중은 회사 점유율이 아님
                if not z['y'] or z['k'] in ('share', 'own') and not SHR.search(' '.join([z['t']] + z['y'] + [c for t in z['r'] for c in R[t[4]]])): continue   # 점유율이라는 말이 없는 표 (매출 비중 따위)
                if z['k'] == 'rev': m = re.search(r'단 ?위\s*[:;]?\s*([^)|\]/,]*)', ' '.join(un + pre[-2:]) + ' ' + ' '.join(z['y'])); z['u'] = m[1].strip() if m else ''
                for t in z['r']: t[4] = L[a + t[4]][:200]
                z['l'] = a; out.append(z)
        i = j; pre = pre[-1:] if j < len(L) else []
    return out
def main(src, deals, cu, dst):
    K = Known(src, deals); C = json.load(gzip.open(cu))['cust']; O = {}; n = collections.Counter()
    for f in sorted(os.listdir(src)):
        x = json.load(gzip.open(os.path.join(src, f), 'rt', encoding='utf-8')); ys = [k for k, r in x['reports'].items() if r.get('biz')]
        if not ys: continue
        y = max(ys); a = []; cust = {norm(e['n']) for e in C.get(f[:6], {}).values()}
        for t, s in x['reports'][y]['biz'].items():
            only = t.startswith(('3.', '5.', '6.')) and '금융' not in t
            for z in yearfill(read(s, K, x['name'], cust), s):
                if not only or z.get('pr'): z['sec'] = t; a.append(z)   # 연구개발 장에서는 '경쟁제품' 줄만
        N = {}
        for z in a:
            for c in [t[1] for t in z['r'] if not t[0]] if 'r' in z else z.get('n', []): N.setdefault(norm(c), [c, K.co.get(norm(re.sub(r'\(.*?\)', '', c)), ''), []])[2].append(z['k'])
        if a: O[f[:6]] = {'name': x['name'], 'year': y, 'no': x['reports'][y].get('no'), 'c': a, 'n': [v for k, v in N.items() if k]}
        n['회사'] += bool(a); n['경쟁사 이름 있는 회사'] += bool(N); n['경쟁사 이름'] += len(N); n['상장사 경쟁사'] += sum(bool(v[1]) for v in N.values())
        for k in ('share', 'own', 'rev', 'say', 'me'): n[k] += sum(z['k'] == k for z in a); n['회사 ' + k] += any(z['k'] == k for z in a)
        for z in a:
            if z['k'] in ('share', 'own', 'me'): n['출처 ' + z['who']] += 1
            if z['k'] == 'share': n['합 100'] += z['ok']
    json.dump(O, gzip.open(dst, 'wt', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(dict(n))
if __name__ == '__main__': main(*sys.argv[1:5])
